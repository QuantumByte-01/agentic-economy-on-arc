"""Per-agent attribution ledger.

We use 3 Circle wallets (treasury / escrow / agent-pool) and attribute
individual agent payments via this in-memory ledger + on-chain memo/refId.
The refId we send to Circle encodes run_id + agent_id, which is also
surfaced in the Arc explorer transaction as the `ref`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class LedgerEntry:
    run_id: str
    agent_id: str
    amount_dollars: float
    reason: str
    transfer_id: Optional[str] = None
    tx_hash: Optional[str] = None


@dataclass
class RunLedger:
    run_id: str
    deposit_dollars: float
    entries: list[LedgerEntry] = field(default_factory=list)
    refunded_dollars: float = 0.0

    def record(self, entry: LedgerEntry) -> None:
        self.entries.append(entry)

    @property
    def paid_out(self) -> float:
        return sum(e.amount_dollars for e in self.entries) - self.refunded_dollars


class LedgerStore:
    def __init__(self) -> None:
        self._runs: dict[str, RunLedger] = {}

    def open_run(self, run_id: str, deposit_dollars: float) -> RunLedger:
        rl = RunLedger(run_id=run_id, deposit_dollars=deposit_dollars)
        self._runs[run_id] = rl
        return rl

    def get(self, run_id: str) -> RunLedger | None:
        return self._runs.get(run_id)

    def ref_id(self, run_id: str, agent_id: str, kind: str) -> str:
        """Stable short reference for Circle refId / on-chain memo."""
        # Circle refId has a length limit; keep it compact.
        return f"{run_id}:{agent_id}:{kind}"


# Module-level singleton.
store = LedgerStore()
