"""Circle Developer-Controlled Wallets client.

Minimal async wrapper over Circle's REST API. We use 3 wallets total
(treasury, escrow, agent-pool) per the plan's wallet-economy decision —
per-agent attribution is handled in ledger.py, not by provisioning 13 wallets.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Optional

import httpx

from backend.config import Settings, usdc_units


CIRCLE_API_BASE = "https://api.circle.com/v1/w3s"


@dataclass
class TransferResult:
    transfer_id: str
    tx_hash: Optional[str]
    state: str


class CircleClient:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=CIRCLE_API_BASE,
            headers={
                "Authorization": f"Bearer {settings.circle_api_key}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def get_wallet_address(self, wallet_id: str) -> str:
        """Return the 0x address for a Circle wallet ID."""
        r = await self._client.get(f"/wallets/{wallet_id}")
        r.raise_for_status()
        data = r.json()["data"]["wallet"]
        return data["address"]

    async def get_usdc_balance(self, wallet_id: str) -> int:
        """Return USDC balance in base units (6 decimals)."""
        r = await self._client.get(f"/wallets/{wallet_id}/balances")
        r.raise_for_status()
        for token in r.json()["data"]["tokenBalances"]:
            if token.get("token", {}).get("symbol", "").upper() == "USDC":
                amount = float(token["amount"])
                return int(round(amount * 1_000_000))
        return 0

    async def transfer_usdc(
        self,
        source_wallet_id: str,
        destination_address: str,
        dollars: float,
        ref: str,
    ) -> TransferResult:
        """Transfer USDC from a Circle wallet to any 0x address.

        `dollars` is a human-readable amount (e.g. 0.001).
        `ref` is a short reference string included as idempotency key; we also
        surface it in the ledger for per-agent attribution since we share one
        agent-pool wallet across all agents.
        """
        body = {
            "idempotencyKey": str(uuid.uuid4()),
            "amounts": [f"{dollars:.6f}"],
            "destinationAddress": destination_address,
            "entitySecretCiphertext": self._settings.circle_entity_secret,
            "feeLevel": "MEDIUM",
            "tokenId": self._settings.usdc_contract,
            "walletId": source_wallet_id,
            "refId": ref,
        }
        r = await self._client.post("/developer/transactions/transfer", json=body)
        r.raise_for_status()
        data = r.json()["data"]
        return TransferResult(
            transfer_id=data["id"],
            tx_hash=data.get("txHash"),
            state=data.get("state", "PENDING"),
        )

    async def wait_for_tx_hash(self, transfer_id: str, timeout_s: float = 30.0) -> str:
        """Poll until a tx_hash is attached to the transfer."""
        import asyncio
        elapsed = 0.0
        while elapsed < timeout_s:
            r = await self._client.get(f"/developer/transactions/{transfer_id}")
            r.raise_for_status()
            data = r.json()["data"]["transaction"]
            if data.get("txHash"):
                return data["txHash"]
            await asyncio.sleep(1.0)
            elapsed += 1.0
        raise TimeoutError(f"No tx hash for transfer {transfer_id} after {timeout_s}s")


# Convenience: tiny helper to ensure we never accidentally pass wei-style amounts.
def assert_sub_cent(dollars: float) -> None:
    """Hackathon compliance: every nanopayment must be ≤ $0.01."""
    if dollars > 0.01 + 1e-9:
        raise ValueError(f"Payment of ${dollars:.6f} exceeds $0.01 per-action cap")
    if usdc_units(dollars) < 0:
        raise ValueError(f"Negative payment amount: ${dollars}")
