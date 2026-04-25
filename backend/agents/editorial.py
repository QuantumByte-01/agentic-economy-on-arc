"""Phase 4 — Editorial agent (the Google prize moment).

Uses Gemini with 5 function-calling tools. The agent reads every other
agent's output and issues a series of tool calls that determine:
  - how much each agent gets paid ($0, partial, or full)
  - which agents' reputations go up or down
  - whether the user gets fully/partially refunded
  - whether any agent is asked to revise (demo-only stub)

This is where the "merit-priced agent labor market" actually becomes real:
a single Editorial run typically fires 10-15 tool calls, each resulting in an
on-chain transaction. That is also how we meet the 75+ tx/run count.
"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from typing import Any

from google.genai import types

from backend.agents.base import MODEL_PRO, _get_client


# ---------- Tool schemas (google-genai 1.x function_declarations) ----------

_FUNCTION_DECLARATIONS = [
    types.FunctionDeclaration(
        name="pay_agent",
        description=(
            "Pay a worker agent the specified USDC amount (≤ phase cap). "
            "Use full phase cap for excellent work, half for partial quality, 0 for failing work."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "agent_id": types.Schema(type=types.Type.STRING, description="Agent ID (e.g. scout-1)"),
                "amount_dollars": types.Schema(type=types.Type.NUMBER, description="USDC amount in dollars (e.g. 0.001)"),
                "reason": types.Schema(type=types.Type.STRING, description="Short justification"),
            },
            required=["agent_id", "amount_dollars", "reason"],
        ),
    ),
    types.FunctionDeclaration(
        name="refund_user",
        description=(
            "Return remaining escrow to the user. Call this when the report cannot meet "
            "minimum quality OR when total paid_out < deposit and residual should return."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "amount_dollars": types.Schema(type=types.Type.NUMBER, description="Amount to refund in dollars"),
                "reason": types.Schema(type=types.Type.STRING, description="Why refund"),
            },
            required=["amount_dollars", "reason"],
        ),
    ),
    types.FunctionDeclaration(
        name="reward_reputation",
        description="Increment an agent's on-chain completed counter (ERC-8004).",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "agent_id": types.Schema(type=types.Type.STRING),
            },
            required=["agent_id"],
        ),
    ),
    types.FunctionDeclaration(
        name="slash_reputation",
        description=(
            "Increment an agent's on-chain failed counter (ERC-8004). "
            "Severity is informational — the counter increments by 1 regardless."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "agent_id": types.Schema(type=types.Type.STRING),
                "severity": types.Schema(
                    type=types.Type.STRING,
                    enum=["minor", "major"],
                ),
            },
            required=["agent_id", "severity"],
        ),
    ),
    types.FunctionDeclaration(
        name="request_revision",
        description=(
            "Ask an agent to revise their output. Demo stub — does not pay or slash, "
            "but is logged on-chain as a memo-tagged zero-value transfer."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "agent_id": types.Schema(type=types.Type.STRING),
                "feedback": types.Schema(type=types.Type.STRING),
            },
            required=["agent_id", "feedback"],
        ),
    ),
    types.FunctionDeclaration(
        name="finalize",
        description=(
            "Call exactly ONCE as the final action. Returns the overall verdict "
            "(pass | partial | fail) and a short summary."
        ),
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "verdict": types.Schema(
                    type=types.Type.STRING,
                    enum=["pass", "partial", "fail"],
                ),
                "summary": types.Schema(type=types.Type.STRING),
            },
            required=["verdict", "summary"],
        ),
    ),
]

TOOLS = [types.Tool(function_declarations=_FUNCTION_DECLARATIONS)]


SYSTEM = """You are the Editorial agent in a merit-priced agent labor market on Arc.
You must judge every worker agent's contribution and settle the payment pool fairly.

Phase caps (maximum per-agent payment):
  - scout-* : $0.001
  - analysis-* : $0.002
  - synthesis-* : $0.003

Decision rubric:
  - Excellent work (grounded, specific, non-trivial) → full cap, reward_reputation
  - Partial work (useful but incomplete or thin evidence) → half cap, no reputation change
  - Failing work (unsourced, hallucinated, or off-topic) → $0, slash_reputation(minor)
  - NO_GROUNDING scout output → $0, slash_reputation(major), and strongly consider FAIL verdict
  - If all scouts fail (no grounding) → refund the user fully and issue a FAIL finalize

Operating rules:
  - You MUST call pay_agent for every worker agent (even if amount is 0).
  - You MUST call reward_reputation or slash_reputation for every worker agent.
  - If total paid_out < deposit, you MUST call refund_user for the residual.
  - Call finalize EXACTLY ONCE as the last action.
  - Variable per-agent amounts are expected — do not pay all agents the same unless all are genuinely equal.
"""


@dataclass
class ToolCall:
    name: str
    args: dict
    # Will be filled in by orchestrator after execution.
    tx_hash: str | None = None
    error: str | None = None


@dataclass
class EditorialDecision:
    tool_calls: list[ToolCall] = field(default_factory=list)
    verdict: str = "unknown"
    summary: str = ""


async def run_editorial(
    corpus: str,
    agent_ids: list[str],
    deposit_dollars: float,
) -> EditorialDecision:
    """Ask Gemini to judge the corpus and emit tool calls.

    We do NOT execute the tool calls here — the orchestrator executes them so
    it can attribute each call to an on-chain transaction and stream events.
    """
    client = _get_client()
    user = (
        f"Deposit: ${deposit_dollars:.4f}\n"
        f"Worker agents to judge: {', '.join(agent_ids)}\n\n"
        f"Corpus:\n{corpus}\n\n"
        "Issue your tool calls now. Remember: call pay_agent and a reputation tool for every worker agent, "
        "then refund_user if there is residual, then finalize exactly once."
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        tools=TOOLS,
    )

    loop = asyncio.get_running_loop()
    resp = await loop.run_in_executor(
        None,
        lambda: client.models.generate_content(
            model=MODEL_PRO,
            contents=user,
            config=config,
        ),
    )

    decision = EditorialDecision()
    try:
        parts = resp.candidates[0].content.parts
    except Exception:
        return decision

    for part in parts:
        fn = getattr(part, "function_call", None)
        if not fn:
            continue
        name = fn.name
        try:
            args = dict(fn.args)
        except Exception:
            args = json.loads(json.dumps(dict(fn.args)))
        if name == "finalize":
            decision.verdict = args.get("verdict", "unknown")
            decision.summary = args.get("summary", "")
            continue
        decision.tool_calls.append(ToolCall(name=name, args=args))

    return decision
