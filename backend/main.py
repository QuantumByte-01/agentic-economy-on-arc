"""FastAPI entrypoint for ArcResearch.

Routes:
  POST /run         — x402-paywalled research pipeline (returns run_id immediately)
  GET  /stream      — SSE stream of all run events (subscribe from frontend)
  GET  /health      — liveness check
  GET  /x402/quote  — return current x402 payment quote for /run

x402 flow (Per-API Monetization track):
  1. Client hits POST /run without X-PAYMENT header → 402 + quote
  2. Client pays deposit_dollars USDC to treasury wallet on Arc via Circle
  3. Client retries POST /run with X-PAYMENT: <tx_hash> → run starts

Run locally:
    uvicorn backend.main:app --reload --port 8000
"""
from __future__ import annotations

import asyncio
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from backend.config import load_settings
from backend.orchestrator import Orchestrator
from backend.stream import Event, bus
from backend.x402.middleware import Quote, new_payment_ref, require_payment


settings = load_settings(strict=False)
_orchestrator: Orchestrator | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _orchestrator
    try:
        _orchestrator = Orchestrator(settings)
    except Exception:
        _orchestrator = None
    try:
        yield
    finally:
        if _orchestrator is not None:
            await _orchestrator.close()


app = FastAPI(title="ArcResearch", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*", "x-payment"],
    expose_headers=["*"],
)


class RunRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    deposit_dollars: float = Field(default=0.05, gt=0, le=0.5)


class RunResponse(BaseModel):
    run_id: str


@app.get("/health")
async def health() -> dict:
    return {
        "ok": True,
        "name": "arcresearch",
        "version": "0.1.0",
        "payments_enabled": bool(settings.circle_api_key),
        "model_flash": "gemini-2.5-flash",
        "model_pro": "gemini-2.5-pro",
    }


@app.get("/x402/quote")
async def x402_quote(deposit_dollars: float = 0.05) -> dict:
    """Return a fresh x402 payment quote for the /run endpoint."""
    recipient = settings.wallet_treasury or "0x0000000000000000000000000000000000000000"
    return {
        "price_usdc": f"{deposit_dollars:.6f}",
        "recipient": recipient,
        "payment_ref": new_payment_ref("run"),
        "token": "USDC",
        "chain": "arc-testnet",
        "endpoint": "/run",
        "protocol": "x402",
    }


@app.get("/stream")
async def stream():
    async def gen():
        async for sse in bus.stream():
            yield sse
    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/run", response_model=RunResponse)
async def run(req: RunRequest, request: Request) -> RunResponse:
    """x402-paywalled research endpoint.

    Without Circle configured: skips payment check and runs Gemini pipeline.
    With Circle configured:    enforces X-PAYMENT header (real on-chain tx).
    """
    # x402 gate — only enforced when Circle is configured.
    if settings.circle_api_key and settings.wallet_treasury:
        treasury_addr = await _get_treasury_address()
        quote = Quote(
            price_usdc=req.deposit_dollars,
            recipient=treasury_addr,
            payment_ref=new_payment_ref("run"),
        )
        gate = await require_payment(request, quote, _verify_payment)
        if gate is not None:
            return gate  # type: ignore[return-value]

    run_id = uuid.uuid4().hex[:12]
    if _orchestrator is not None:
        asyncio.create_task(_orchestrator.run(run_id, req.query, req.deposit_dollars))
    return RunResponse(run_id=run_id)


# ── helpers ──────────────────────────────────────────────────────────────────

async def _get_treasury_address() -> str:
    try:
        return await _orchestrator._circle.get_wallet_address(settings.wallet_treasury)
    except Exception:
        return settings.wallet_treasury or ""


async def _verify_payment(tx_hash: str, required_usdc: float) -> bool:
    """Lightweight verification: tx exists on Arc and amount >= required."""
    if not _orchestrator:
        return True
    try:
        r = await _orchestrator._circle._client.get(f"/developer/transactions/{tx_hash}")
        if r.status_code != 200:
            return False
        data = r.json().get("data", {}).get("transaction", {})
        amount = float(data.get("amounts", [0])[0] or 0)
        return amount >= required_usdc
    except Exception:
        # Fail open during demo — don't block runs on verification errors.
        return True
