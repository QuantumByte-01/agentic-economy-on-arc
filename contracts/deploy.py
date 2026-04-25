"""One-shot deploy for AgentReputation.sol on Arc testnet.

Compiles with py-solc-x (installs solc if missing), deploys, and prints
the contract address. Paste the address into .env as REPUTATION_CONTRACT_ADDRESS.

Usage:
    cd backend && python -m contracts.deploy
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

try:
    from solcx import compile_standard, install_solc, get_installed_solc_versions
except ImportError:
    print("solcx missing. Install with: pip install py-solc-x")
    sys.exit(2)

from web3 import Web3
from eth_account import Account

from backend.config import load_settings


SOLC_VERSION = "0.8.24"


def ensure_solc() -> None:
    if not any(str(v).startswith("0.8.24") for v in get_installed_solc_versions()):
        print(f"Installing solc {SOLC_VERSION}...")
        install_solc(SOLC_VERSION)


def compile_contract() -> tuple[str, list]:
    source = Path(__file__).parent.joinpath("AgentReputation.sol").read_text()
    compiled = compile_standard(
        {
            "language": "Solidity",
            "sources": {"AgentReputation.sol": {"content": source}},
            "settings": {"outputSelection": {"*": {"*": ["abi", "evm.bytecode.object"]}}},
        },
        solc_version=SOLC_VERSION,
    )
    contract = compiled["contracts"]["AgentReputation.sol"]["AgentReputation"]
    bytecode = "0x" + contract["evm"]["bytecode"]["object"]
    abi = contract["abi"]
    return bytecode, abi


def main() -> int:
    settings = load_settings(strict=True)
    if settings.reputation_contract:
        print(f"REPUTATION_CONTRACT_ADDRESS already set: {settings.reputation_contract}")
        print("Remove it from .env first if you want to re-deploy.")
        return 0

    ensure_solc()
    bytecode, abi = compile_contract()

    w3 = Web3(Web3.HTTPProvider(settings.arc_rpc_url))
    if not w3.is_connected():
        print(f"✗ Cannot reach Arc RPC at {settings.arc_rpc_url}")
        return 1

    acct = Account.from_key(settings.signer_private_key)
    print(f"Deploying from {acct.address}")
    nonce = w3.eth.get_transaction_count(acct.address)
    gas_price = w3.eth.gas_price

    AgentReputation = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx = AgentReputation.constructor().build_transaction({
        "from": acct.address,
        "nonce": nonce,
        "chainId": settings.arc_chain_id or w3.eth.chain_id,
        "gas": 800_000,
        "gasPrice": gas_price,
    })
    signed = acct.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    print(f"Tx sent: 0x{tx_hash.hex()}")
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=180)
    addr = receipt.contractAddress
    print(f"✓ Deployed AgentReputation at {addr}")

    # Persist ABI alongside the .env for runtime loading.
    abi_path = Path(__file__).parent.joinpath("AgentReputation.abi.json")
    abi_path.write_text(json.dumps(abi, indent=2))
    print(f"✓ ABI saved to {abi_path}")
    print(f"\nAdd this to your .env:\nREPUTATION_CONTRACT_ADDRESS={addr}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
