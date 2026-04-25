# Margin Explanation — Why This Fails on Traditional Gas

**The product:** ArcResearch pays each agent a different amount (typically $0.001–$0.003) based on the quality of its individual contribution, as judged by an Editorial agent.

**The hard requirement:** Per-agent payouts of $0.001 must be economically viable. That means transaction overhead must be an order of magnitude below the payout itself.

## The math

| Network | Typical gas per USDC transfer | Cost to pay one agent $0.001 | Net to agent after gas |
|---|---|---|---|
| Ethereum L1 | $0.50 – $5.00 | $0.001 payment + $0.50 gas = $0.501 total | −$0.499 (system loses money) |
| Polygon / Arbitrum | $0.01 – $0.05 | $0.001 + $0.03 = $0.031 total | −$0.029 (system loses money) |
| Base | $0.005 – $0.02 | $0.001 + $0.01 = $0.011 total | −$0.010 (system loses money) |
| **Arc + Circle Nanopayments** | **~$0.0001** | **$0.001 + $0.0001 = $0.0011** | **+$0.0009 (viable)** |

**On Ethereum L1, a single Editorial decision across 11 agents costs ~$5.50 in gas to deliver ~$0.02 of payout.** You would spend 250× more on gas than on wages. The business model cannot exist.

**On Arc, the same Editorial decision costs ~$0.0011 in gas to deliver ~$0.022 of payout.** Gas is ~5% of payout, not 25,000%. That is the difference between a thought experiment and a functioning labor market.

## Why this matters beyond cost

Merit-priced agent labor requires *variable* payout amounts — $0.001, $0.0005, $0.0 — all visible on-chain as distinct transactions. Batching kills the visibility. Subscriptions kill the per-action economics. Only per-transaction settlement at sub-cent gas makes this auditable *and* viable.

Arc + Circle Nanopayments is the first stack where both conditions hold.
