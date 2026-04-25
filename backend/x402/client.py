"""x402 client: hit a paywalled endpoint, pay, retry with X-PAYMENT header.

Used by the orchestrator to call agent endpoints — each call produces a real
on-chain transaction (Escrow -> AgentPool) attributed by the payment_ref.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from backend.payments.circle_client import CircleClient
from backend.payments.escrow import EscrowService


@dataclass
class X402Result:
    body: Any
    tx_hash: str
    price_usdc: float


async def call_paywalled_agent(
    *,
    url: str,
    payload: dict,
    escrow: EscrowService,
    run_id: str,
    agent_id: str,
) -> X402Result:
    """Pay an agent endpoint by value, then retry with proof.

    Note: for the demo we don't pre-pay the agent's 'work' via x402 — the
    Editorial agent's per-agent `pay_agent` tool call is what actually settles
    merit-based pay. This x402 flow is used for the *compute-fee* side: every
    agent endpoint charges a micro compute fee (e.g. $0.0001) before running.
    That lets us frame "Per-API Monetization" cleanly and bumps tx count.
    """
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(url, json=payload)
        if r.status_code != 402:
            # Server didn't paywall — unusual in this demo, but honor it.
            return X402Result(body=r.json(), tx_hash="", price_usdc=0.0)
        quote = r.json()
        price = float(quote["price_usdc"])
        recipient = quote["recipient"]
        ref = quote["payment_ref"]

        # Pay the micro compute fee directly Escrow -> recipient.
        tx = await escrow._client.transfer_usdc(  # use raw client for flexible destination
            source_wallet_id=escrow._settings.wallet_escrow,
            destination_address=recipient,
            dollars=price,
            ref=ref,
        )
        try:
            tx_hash = await escrow._client.wait_for_tx_hash(tx.transfer_id, timeout_s=45.0)
        except TimeoutError:
            tx_hash = ""

        # Retry with proof.
        r2 = await client.post(url, json=payload, headers={"X-PAYMENT": tx_hash or tx.transfer_id})
        r2.raise_for_status()
        return X402Result(body=r2.json(), tx_hash=tx_hash, price_usdc=price)
