"""ERC-8004 reputation registry integration.

Writes to the AgentReputation contract directly (EOA signer pays its own gas
in USDC on Arc — USDC is native gas on Arc, so there is no separate ETH).
Each call is a distinct on-chain transaction.
"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from pathlib import Path

from web3 import Web3
from web3.contract import Contract

from backend.config import Settings
from backend.chain.arc import make_w3, signer


ABI_PATH = Path(__file__).resolve().parent.parent.parent / "contracts" / "AgentReputation.abi.json"


@dataclass
class RepResult:
    tx_hash: str


def _agent_id_b32(agent_id: str) -> bytes:
    """Hash the human-readable agent_id into bytes32 for contract calls."""
    return Web3.keccak(text=agent_id)


class ReputationClient:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._w3: Web3 | None = None
        self._contract: Contract | None = None
        self._acct = None

    def _ensure(self) -> None:
        if self._contract is not None:
            return
        if not self._settings.reputation_contract:
            raise RuntimeError(
                "REPUTATION_CONTRACT_ADDRESS missing — run `python -m contracts.deploy` or paste pre-deployed address."
            )
        self._w3 = make_w3(self._settings)
        self._acct = signer(self._settings)
        abi = json.loads(ABI_PATH.read_text())
        self._contract = self._w3.eth.contract(
            address=Web3.to_checksum_address(self._settings.reputation_contract),
            abi=abi,
        )

    async def _send(self, fn_name: str, agent_id: str) -> RepResult:
        self._ensure()
        assert self._w3 is not None and self._contract is not None and self._acct is not None

        def _do() -> str:
            fn = self._contract.functions.__getattr__(fn_name)(_agent_id_b32(agent_id))
            nonce = self._w3.eth.get_transaction_count(self._acct.address)
            tx = fn.build_transaction({
                "from": self._acct.address,
                "nonce": nonce,
                "chainId": self._settings.arc_chain_id or self._w3.eth.chain_id,
                "gas": 80_000,
                "gasPrice": self._w3.eth.gas_price,
            })
            signed = self._acct.sign_transaction(tx)
            h = self._w3.eth.send_raw_transaction(signed.raw_transaction)
            return "0x" + h.hex()

        loop = asyncio.get_running_loop()
        tx_hash = await loop.run_in_executor(None, _do)
        return RepResult(tx_hash=tx_hash)

    async def reward(self, agent_id: str) -> RepResult:
        return await self._send("reward", agent_id)

    async def slash(self, agent_id: str) -> RepResult:
        return await self._send("slash", agent_id)
