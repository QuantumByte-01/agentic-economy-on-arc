"""x402 server-side: each agent endpoint is paywalled.

Protocol (simplified, hackathon scope):
  1. Client requests an agent endpoint without X-PAYMENT header
     → server returns HTTP 402 with JSON body:
        { "price_usdc": "0.001", "recipient": "0x...", "payment_ref": "..." }
  2. Client pays via Circle → gets tx_hash
  3. Client retries with header X-PAYMENT: <tx_hash>
     → server verifies via Circle (tx exists + amount >= quote) → 200 + content

This satisfies the Per-API Monetization track's "HTTP-native payments" framing.
Verification below is intentionally lightweight — we trust our own Circle
client's view since the same backend is processing both sides in-demo.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Callable, Awaitable

from fastapi import Request
from fastapi.responses import JSONResponse


@dataclass
class Quote:
    price_usdc: float
    recipient: str
    payment_ref: str


async def require_payment(
    request: Request,
    quote: Quote,
    verify: Callable[[str, float], Awaitable[bool]],
) -> JSONResponse | None:
    """Return a 402 if X-PAYMENT missing or invalid; else None to proceed."""
    tx_hash = request.headers.get("x-payment")
    if not tx_hash:
        return JSONResponse(
            status_code=402,
            content={
                "price_usdc": f"{quote.price_usdc:.6f}",
                "recipient": quote.recipient,
                "payment_ref": quote.payment_ref,
                "token": "USDC",
                "chain": "arc-testnet",
            },
            headers={"WWW-Authenticate": 'x402 realm="arcresearch"'},
        )
    ok = await verify(tx_hash, quote.price_usdc)
    if not ok:
        return JSONResponse(
            status_code=402,
            content={"error": "payment_invalid", "tx_hash": tx_hash},
        )
    return None


def new_payment_ref(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"
