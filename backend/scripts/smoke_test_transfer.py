"""H3 gate: verify end-to-end $0.001 USDC transfer on Arc testnet.

If this fails, pivot at H3 — do not proceed to agent code with broken rails.

Usage:
    cd backend && python -m scripts.smoke_test_transfer

Expected output on success:
    ✓ Treasury balance: $N.NNN USDC
    ✓ Transferring $0.001 (1000 units) Treasury → Agent Pool
    ✓ Transfer submitted: <transfer_id>
    ✓ On-chain tx hash: 0x...
    ✓ View on Arc Explorer: https://explorer.arc-testnet.network/tx/0x...
    ✓ SMOKE TEST PASSED — proceed to H4
"""
from __future__ import annotations

import asyncio
import sys

from backend.config import load_settings, usdc_dollars
from backend.payments.circle_client import CircleClient, assert_sub_cent


ARC_EXPLORER = "https://explorer.arc-testnet.network/tx/"


async def main() -> int:
    try:
        settings = load_settings(strict=True)
    except RuntimeError as e:
        print(f"✗ Environment not configured: {e}")
        print("  Fix .env (copy from .env.example) before running smoke test.")
        return 2

    client = CircleClient(settings)
    try:
        # 1. Check Treasury balance
        tre_bal = await client.get_usdc_balance(settings.wallet_treasury)
        print(f"✓ Treasury balance: ${usdc_dollars(tre_bal):.6f} USDC")
        if tre_bal < 1000:  # less than $0.001
            print("✗ Treasury is empty. Fund from https://faucet.circle.com/ and retry.")
            return 1

        # 2. Resolve agent-pool address
        dest = await client.get_wallet_address(settings.wallet_agent_pool)
        print(f"✓ Agent-pool address: {dest}")

        # 3. Transfer $0.001
        amount = 0.001
        assert_sub_cent(amount)
        print(f"✓ Transferring ${amount:.6f} (1000 units) Treasury → Agent Pool")

        result = await client.transfer_usdc(
            source_wallet_id=settings.wallet_treasury,
            destination_address=dest,
            dollars=amount,
            ref="smoke-test",
        )
        print(f"✓ Transfer submitted: {result.transfer_id} (state={result.state})")

        # 4. Wait for tx hash
        tx_hash = await client.wait_for_tx_hash(result.transfer_id, timeout_s=60.0)
        print(f"✓ On-chain tx hash: {tx_hash}")
        print(f"✓ View on Arc Explorer: {ARC_EXPLORER}{tx_hash}")
        print("\n✓ SMOKE TEST PASSED — proceed to H4")
        return 0
    except Exception as e:
        print(f"✗ Smoke test FAILED: {e}")
        print("  Do NOT proceed to H4. Diagnose this first.")
        return 1
    finally:
        await client.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
