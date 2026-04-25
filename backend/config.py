"""Central configuration loaded from environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _req(name: str) -> str:
    val = os.getenv(name, "").strip()
    if not val:
        raise RuntimeError(f"Missing required env var: {name}")
    return val


def _opt(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    circle_api_key: str
    circle_entity_secret: str
    circle_wallet_set_id: str
    wallet_treasury: str
    wallet_escrow: str
    wallet_agent_pool: str
    arc_rpc_url: str
    arc_chain_id: int
    usdc_contract: str
    reputation_contract: str
    signer_private_key: str
    x402_facilitator: str
    backend_host: str
    backend_port: int
    frontend_origin: str


def load_settings(strict: bool = False) -> Settings:
    """Load settings. When strict=False, missing secrets become empty strings
    so the app can still boot for scaffolding/tests."""
    getter = _req if strict else _opt
    chain_id = _opt("ARC_CHAIN_ID", "0")
    port = _opt("BACKEND_PORT", "8000")
    return Settings(
        gemini_api_key=getter("GEMINI_API_KEY"),
        circle_api_key=getter("CIRCLE_API_KEY"),
        circle_entity_secret=getter("CIRCLE_ENTITY_SECRET"),
        circle_wallet_set_id=getter("CIRCLE_WALLET_SET_ID"),
        wallet_treasury=getter("CIRCLE_WALLET_TREASURY"),
        wallet_escrow=getter("CIRCLE_WALLET_ESCROW"),
        wallet_agent_pool=getter("CIRCLE_WALLET_AGENT_POOL"),
        arc_rpc_url=_opt("ARC_RPC_URL", "https://rpc.arc-testnet.network"),
        arc_chain_id=int(chain_id) if chain_id.isdigit() else 0,
        usdc_contract=getter("USDC_CONTRACT_ADDRESS"),
        reputation_contract=_opt("REPUTATION_CONTRACT_ADDRESS"),
        signer_private_key=getter("SIGNER_PRIVATE_KEY"),
        x402_facilitator=_opt("X402_FACILITATOR_URL", "https://x402.thirdweb.com"),
        backend_host=_opt("BACKEND_HOST", "0.0.0.0"),
        backend_port=int(port) if port.isdigit() else 8000,
        frontend_origin=_opt("FRONTEND_ORIGIN", "http://localhost:5173"),
    )


# USDC has 6 decimals on Arc (same as every other EVM chain).
# Centralize conversion so no one accidentally uses 1e18 anywhere.
USDC_DECIMALS = 6


def usdc_units(dollars: float) -> int:
    """Convert a dollar amount to USDC base units (6 decimals).
    Example: 0.001 -> 1000 units."""
    return int(round(dollars * (10 ** USDC_DECIMALS)))


def usdc_dollars(units: int) -> float:
    """Convert USDC base units to dollars."""
    return units / (10 ** USDC_DECIMALS)
