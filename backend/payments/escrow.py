"""Escrow state machine.

Flow:
  1. User 'deposits' into Treasury (in this demo: simulated by backend moving
     USDC from Treasury -> Escrow at run start).
  2. During a run, Editorial's tool calls trigger pay_agent / refund_user.
     - pay_agent → Escrow -> AgentPool (refId tags the agent_id)
     - refund_user → Escrow -> Treasury
  3. After finalize, residual Escrow balance (should be ~0) is returned.

Every transfer is a real on-chain USDC transaction on Arc.
"""
from __future__ import annotations

from dataclasses import dataclass

from backend.config import Settings
from backend.payments.circle_client import CircleClient, assert_sub_cent
from backend.payments.ledger import LedgerEntry, RunLedger, store


@dataclass
class EscrowResult:
    transfer_id: str
    tx_hash: str | None


class EscrowService:
    """Uses Circle Wallets for all real USDC movements on Arc."""

    def __init__(self, client: CircleClient, settings: Settings):
        self._client = client
        self._settings = settings

    async def open_escrow(self, run_id: str, deposit_dollars: float) -> EscrowResult:
        """Treasury -> Escrow deposit at run start."""
        dest = await self._client.get_wallet_address(self._settings.wallet_escrow)
        ref = store.ref_id(run_id, "user", "deposit")
        tx = await self._client.transfer_usdc(
            source_wallet_id=self._settings.wallet_treasury,
            destination_address=dest,
            dollars=deposit_dollars,
            ref=ref,
        )
        try:
            tx_hash = await self._client.wait_for_tx_hash(tx.transfer_id, timeout_s=45.0)
        except TimeoutError:
            tx_hash = None
        store.open_run(run_id, deposit_dollars)
        return EscrowResult(transfer_id=tx.transfer_id, tx_hash=tx_hash)

    async def pay_agent(
        self, run_id: str, agent_id: str, dollars: float, reason: str,
    ) -> EscrowResult:
        """Escrow -> AgentPool, tagged with refId=run_id:agent_id:pay."""
        assert_sub_cent(dollars)
        ledger = store.get(run_id)
        if ledger is None:
            raise RuntimeError(f"Unknown run_id {run_id}")
        dest = await self._client.get_wallet_address(self._settings.wallet_agent_pool)
        ref = store.ref_id(run_id, agent_id, "pay")
        if dollars <= 0:
            # Zero-dollar entry: log only, no on-chain tx needed (Circle rejects 0 amounts).
            ledger.record(LedgerEntry(
                run_id=run_id, agent_id=agent_id, amount_dollars=0.0,
                reason=reason, transfer_id=None, tx_hash=None,
            ))
            return EscrowResult(transfer_id="", tx_hash=None)
        tx = await self._client.transfer_usdc(
            source_wallet_id=self._settings.wallet_escrow,
            destination_address=dest,
            dollars=dollars,
            ref=ref,
        )
        try:
            tx_hash = await self._client.wait_for_tx_hash(tx.transfer_id, timeout_s=45.0)
        except TimeoutError:
            tx_hash = None
        ledger.record(LedgerEntry(
            run_id=run_id, agent_id=agent_id, amount_dollars=dollars,
            reason=reason, transfer_id=tx.transfer_id, tx_hash=tx_hash,
        ))
        return EscrowResult(transfer_id=tx.transfer_id, tx_hash=tx_hash)

    async def refund_user(
        self, run_id: str, dollars: float, reason: str,
    ) -> EscrowResult:
        """Escrow -> Treasury. Logged in ledger as negative flow."""
        ledger = store.get(run_id)
        if ledger is None:
            raise RuntimeError(f"Unknown run_id {run_id}")
        if dollars <= 0:
            return EscrowResult(transfer_id="", tx_hash=None)
        dest = await self._client.get_wallet_address(self._settings.wallet_treasury)
        ref = store.ref_id(run_id, "user", "refund")
        tx = await self._client.transfer_usdc(
            source_wallet_id=self._settings.wallet_escrow,
            destination_address=dest,
            dollars=dollars,
            ref=ref,
        )
        try:
            tx_hash = await self._client.wait_for_tx_hash(tx.transfer_id, timeout_s=45.0)
        except TimeoutError:
            tx_hash = None
        ledger.refunded_dollars += dollars
        ledger.record(LedgerEntry(
            run_id=run_id, agent_id="user", amount_dollars=-dollars,
            reason=f"refund: {reason}", transfer_id=tx.transfer_id, tx_hash=tx_hash,
        ))
        return EscrowResult(transfer_id=tx.transfer_id, tx_hash=tx_hash)
