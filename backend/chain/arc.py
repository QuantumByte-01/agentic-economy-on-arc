"""Arc testnet Web3 client. Used only for direct contract calls
(ERC-8004 reputation). USDC movements go through Circle — not this."""
from __future__ import annotations

from web3 import Web3
from eth_account import Account

from backend.config import Settings


def make_w3(settings: Settings) -> Web3:
    return Web3(Web3.HTTPProvider(settings.arc_rpc_url))


def signer(settings: Settings) -> Account:
    return Account.from_key(settings.signer_private_key)
