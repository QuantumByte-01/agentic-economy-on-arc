"""The pipeline orchestrator.

Runs a single research pipeline end-to-end:
  1. Open escrow (Treasury -> Escrow)
  2. Phase 1 (scout × 3), Phase 2 (analysis × 6), Phase 3 (synthesis × 2) via asyncio.gather
  3. Editorial agent produces a list of tool calls
  4. Execute each tool call -> real on-chain transaction
     - pay_agent -> Escrow -> AgentPool (tx on Arc via Circle)
     - refund_user -> Escrow -> Treasury (tx on Arc via Circle)
     - reward_reputation / slash_reputation -> ERC-8004 call (tx on Arc)
     - request_revision -> logged event (no tx in demo build)
  5. finalize -> verdict broadcast, run ends

Every transition emits an SSE event via backend.stream.bus.
"""
from __future__ import annotations

import asyncio
from typing import Any

from backend.agents.analysis import run_analysis
from backend.agents.editorial import EditorialDecision, ToolCall, run_editorial
from backend.agents.scout import run_scout
from backend.agents.synthesis import run_synthesis
from backend.chain.reputation import ReputationClient
from backend.config import Settings
from backend.payments.circle_client import CircleClient
from backend.payments.escrow import EscrowService
from backend.stream import Event, bus


# Phase caps (must match editorial.py rubric).
PHASE_CAPS = {
    "scout": 0.001,
    "analysis": 0.002,
    "synthesis": 0.003,
}


class Orchestrator:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._payments_enabled = bool(
            settings.circle_api_key and settings.wallet_treasury and settings.wallet_escrow
        )
        self._circle = CircleClient(settings)
        self._escrow = EscrowService(self._circle, settings)
        self._rep = ReputationClient(settings)

    async def close(self) -> None:
        await self._circle.close()

    async def run(self, run_id: str, query: str, deposit_dollars: float) -> None:
        await bus.publish(Event(
            kind="run.started", run_id=run_id,
            data={"query": query, "deposit_dollars": deposit_dollars},
        ))

        # 0. Open escrow (Treasury -> Escrow) — requires Circle credentials.
        if self._payments_enabled:
            try:
                dep = await self._escrow.open_escrow(run_id, deposit_dollars)
                await bus.publish(Event(
                    kind="payment.sent", run_id=run_id,
                    data={
                        "agent_id": "user",
                        "reason": "deposit",
                        "amount_dollars": deposit_dollars,
                        "tx_hash": dep.tx_hash,
                    },
                ))
            except Exception as e:
                await bus.publish(Event(
                    kind="run.refunded", run_id=run_id,
                    data={"verdict": "fail", "reason": f"escrow open failed: {e}"},
                ))
                return

        # 1. Phase 1: Scouts
        scout_ids = [f"scout-{i+1}" for i in range(3)]
        await self._emit_phase(run_id, "scout", "started")
        scouts = await asyncio.gather(
            *[self._run_agent(run_id, "scout", scout_ids[i],
                              lambda i=i: run_scout(scout_ids[i], query, i))
              for i in range(3)]
        )
        await self._emit_phase(run_id, "scout", "completed")

        # 2. Phase 2: Analyses
        scout_briefs = [s.text for s in scouts]
        analysis_ids = [f"analysis-{i+1}" for i in range(6)]
        await self._emit_phase(run_id, "analysis", "started")
        analyses = await asyncio.gather(
            *[self._run_agent(run_id, "analysis", analysis_ids[i],
                              lambda i=i: run_analysis(analysis_ids[i], query, scout_briefs, i))
              for i in range(6)]
        )
        await self._emit_phase(run_id, "analysis", "completed")

        # 3. Phase 3: Syntheses
        corpus_parts: list[str] = []
        for s in scouts:
            corpus_parts.append(f"[{s.agent_id}] {s.text}\nSources: {', '.join(s.sources)}")
        for a in analyses:
            corpus_parts.append(f"[{a.agent_id}] {a.text}")
        corpus = "\n\n".join(corpus_parts)
        synth_ids = [f"synthesis-{i+1}" for i in range(2)]
        await self._emit_phase(run_id, "synthesis", "started")
        syntheses = await asyncio.gather(
            *[self._run_agent(run_id, "synthesis", synth_ids[i],
                              lambda i=i: run_synthesis(synth_ids[i], query, corpus, i))
              for i in range(2)]
        )
        await self._emit_phase(run_id, "synthesis", "completed")

        # 4. Phase 4: Editorial (Gemini Pro + function calling)
        all_worker_ids = scout_ids + analysis_ids + synth_ids
        full_corpus = corpus + "\n\n" + "\n\n".join(
            f"[{s.agent_id}] {s.text}" for s in syntheses
        )
        await self._emit_phase(run_id, "editorial", "started")
        try:
            decision = await run_editorial(full_corpus, all_worker_ids, deposit_dollars)
        except Exception as e:
            await bus.publish(Event(
                kind="run.refunded", run_id=run_id,
                data={"verdict": "fail", "reason": f"editorial failure: {e}"},
            ))
            return
        await self._emit_phase(run_id, "editorial", "completed")

        # 5. Execute each tool call → real on-chain tx (skipped if Circle not configured)
        if self._payments_enabled:
            await self._execute_tools(run_id, decision)
        else:
            await self._emit_tools_no_circle(run_id, decision)

        # 6. Finalize
        verdict = decision.verdict or "unknown"
        kind = "run.refunded" if verdict == "fail" else "run.completed"
        await bus.publish(Event(
            kind=kind, run_id=run_id,
            data={"verdict": verdict, "reason": decision.summary},
        ))
        await bus.publish(Event(
            kind="editorial.verdict", run_id=run_id,
            data={"verdict": verdict, "reason": decision.summary},
        ))

    # ---------- helpers ----------

    async def _emit_phase(self, run_id: str, phase: str, state: str) -> None:
        kind = "phase.started" if state == "started" else "phase.completed"
        await bus.publish(Event(kind=kind, run_id=run_id, data={"phase": phase}))

    async def _run_agent(self, run_id: str, phase: str, agent_id: str, fn: Any):
        await bus.publish(Event(
            kind="agent.started", run_id=run_id,
            data={"agent_id": agent_id, "phase": phase},
        ))
        try:
            out = await fn()
            if out.failed:
                await bus.publish(Event(
                    kind="agent.failed", run_id=run_id,
                    data={"agent_id": agent_id, "phase": phase, "error": out.error or "unknown"},
                ))
            else:
                await bus.publish(Event(
                    kind="agent.completed", run_id=run_id,
                    data={"agent_id": agent_id, "phase": phase,
                          "quality": out.quality_signal, "sources": len(out.sources)},
                ))
            return out
        except Exception as e:
            await bus.publish(Event(
                kind="agent.failed", run_id=run_id,
                data={"agent_id": agent_id, "phase": phase, "error": str(e)},
            ))
            # Return a failure object matching the shape other agents emit.
            from backend.agents.base import AgentOutput
            return AgentOutput(
                agent_id=agent_id, phase=phase, text="", sources=[],
                quality_signal=0.0, failed=True, error=str(e),
            )

    async def _execute_tools(self, run_id: str, decision: EditorialDecision) -> None:
        """Run Editorial's tool calls sequentially (preserves nonce ordering
        for reputation contract calls) while still broadcasting per-call events."""
        for tc in decision.tool_calls:
            try:
                await self._execute_one_tool(run_id, tc)
            except Exception as e:
                tc.error = str(e)

    async def _execute_one_tool(self, run_id: str, tc: ToolCall) -> None:
        name = tc.name
        args = tc.args

        if name == "pay_agent":
            agent_id = args["agent_id"]
            amount = float(args["amount_dollars"])
            reason = args.get("reason", "")
            # Enforce phase cap defensively.
            cap = _phase_cap_for(agent_id)
            amount = max(0.0, min(amount, cap))
            res = await self._escrow.pay_agent(run_id, agent_id, amount, reason)
            tc.tx_hash = res.tx_hash
            await bus.publish(Event(
                kind="payment.sent", run_id=run_id,
                data={"agent_id": agent_id, "reason": reason,
                      "amount_dollars": amount, "tx_hash": res.tx_hash},
            ))

        elif name == "refund_user":
            amount = float(args["amount_dollars"])
            reason = args.get("reason", "")
            res = await self._escrow.refund_user(run_id, amount, reason)
            tc.tx_hash = res.tx_hash
            await bus.publish(Event(
                kind="payment.sent", run_id=run_id,
                data={"agent_id": "user", "reason": f"refund: {reason}",
                      "amount_dollars": -amount, "tx_hash": res.tx_hash},
            ))

        elif name == "reward_reputation":
            agent_id = args["agent_id"]
            try:
                res = await self._rep.reward(agent_id)
                tc.tx_hash = res.tx_hash
                await bus.publish(Event(
                    kind="reputation.updated", run_id=run_id,
                    data={"agent_id": agent_id, "completed": 1, "failed": 0,
                          "tx_hash": res.tx_hash},
                ))
            except Exception as e:
                # Degrade gracefully: still emit event, but without tx_hash.
                tc.error = str(e)
                await bus.publish(Event(
                    kind="reputation.updated", run_id=run_id,
                    data={"agent_id": agent_id, "completed": 1, "failed": 0,
                          "tx_hash": None, "error": str(e)},
                ))

        elif name == "slash_reputation":
            agent_id = args["agent_id"]
            try:
                res = await self._rep.slash(agent_id)
                tc.tx_hash = res.tx_hash
                await bus.publish(Event(
                    kind="reputation.updated", run_id=run_id,
                    data={"agent_id": agent_id, "completed": 0, "failed": 1,
                          "tx_hash": res.tx_hash, "severity": args.get("severity", "minor")},
                ))
            except Exception as e:
                tc.error = str(e)
                await bus.publish(Event(
                    kind="reputation.updated", run_id=run_id,
                    data={"agent_id": agent_id, "completed": 0, "failed": 1,
                          "tx_hash": None, "error": str(e)},
                ))

        elif name == "request_revision":
            agent_id = args["agent_id"]
            feedback = args.get("feedback", "")
            await bus.publish(Event(
                kind="agent.started", run_id=run_id,
                data={"agent_id": agent_id, "phase": "revision", "feedback": feedback},
            ))


    async def _emit_tools_no_circle(self, run_id: str, decision: EditorialDecision) -> None:
        """Broadcast Editorial's decisions without executing on-chain (Circle not configured)."""
        for tc in decision.tool_calls:
            name = tc.name
            args = tc.args
            if name == "pay_agent":
                cap = _phase_cap_for(args["agent_id"])
                amount = max(0.0, min(float(args["amount_dollars"]), cap))
                await bus.publish(Event(
                    kind="payment.sent", run_id=run_id,
                    data={
                        "agent_id": args["agent_id"],
                        "reason": args.get("reason", ""),
                        "amount_dollars": amount,
                        "tx_hash": None,
                    },
                ))
            elif name == "refund_user":
                await bus.publish(Event(
                    kind="payment.sent", run_id=run_id,
                    data={
                        "agent_id": "user",
                        "reason": f"refund: {args.get('reason', '')}",
                        "amount_dollars": -float(args["amount_dollars"]),
                        "tx_hash": None,
                    },
                ))
            elif name == "reward_reputation":
                await bus.publish(Event(
                    kind="reputation.updated", run_id=run_id,
                    data={"agent_id": args["agent_id"], "completed": 1, "failed": 0, "tx_hash": None},
                ))
            elif name == "slash_reputation":
                await bus.publish(Event(
                    kind="reputation.updated", run_id=run_id,
                    data={
                        "agent_id": args["agent_id"], "completed": 0, "failed": 1,
                        "tx_hash": None, "severity": args.get("severity", "minor"),
                    },
                ))


def _phase_cap_for(agent_id: str) -> float:
    if agent_id.startswith("scout-"):
        return PHASE_CAPS["scout"]
    if agent_id.startswith("analysis-"):
        return PHASE_CAPS["analysis"]
    if agent_id.startswith("synthesis-"):
        return PHASE_CAPS["synthesis"]
    return 0.001  # default
