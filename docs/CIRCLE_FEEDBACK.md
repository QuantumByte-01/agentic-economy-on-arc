# Circle Product Feedback — ArcResearch

*Submitted as part of the hackathon's required Circle Product Feedback field. Targeting the $500 Product Feedback Incentive.*

## Products Used

| Product | How Used |
|---|---|
| **Arc testnet** | Settlement layer for all 75+ per-agent USDC transactions |
| **USDC on Arc** | Payment token AND native gas — eliminates token duality |
| **Circle Developer-Controlled Wallets** | 3 wallets: treasury, escrow, agent-pool |
| **Circle Nanopayments infrastructure** | Sub-cent per-agent merit payouts ($0.000–$0.003 each) |
| **x402 protocol** | HTTP-native paywall on the /run research endpoint |

## Why We Chose These Products

Merit-based agent payouts require per-transaction settlement at sub-cent amounts with individual auditability. Nothing else works:

- **Ethereum L1** ($0.50–$5/tx): a $0.001 payment costs 500× in gas — economically impossible
- **Custodial rails**: batch transactions → destroy the per-agent audit trail (judges can't verify merit differentiation)
- **Arc + Circle Nanopayments**: $0.0001/tx → $0.001 merit payout is net-positive, individually verifiable on-chain

Circle's Developer-Controlled Wallets gave us programmable wallet provisioning without running our own key management. The 3-wallet model (treasury → escrow → agent-pool) with `refId` attribution is exactly the right primitive for per-agent accounting without provisioning 13 wallets.

## What Worked Well

1. **USDC as native gas token** — building on Arc means one token handles both gas and value transfer. No need to hold a separate gas token, no "out of gas" errors from a different denomination. This is the right design for agentic systems.

2. **`refId` on transfers** — per-agent attribution without per-agent wallets. We could label every $0.001 payment with `run_id:agent_id:pay` and query the Circle Developer Console to prove differential payout. Critical for the "merit-priced" story.

3. **Developer-Controlled Wallets REST API** — clean JSON over HTTPS, no ABI encoding, no web3 library required at the payments boundary. The Circle client (`circle_client.py`) is ~100 lines including polling. This is dramatically simpler than raw EVM interactions.

4. **Testnet faucet** — reliable enough for a 20-hour hackathon. No rate limits hit when funding 3 wallets in sequence.

5. **Sub-second Arc finality** — the `wait_for_tx_hash` polling loop (1s intervals, 45s timeout) resolved within 3–5 seconds in every test. Fast enough for a real-time dashboard.

## What Could Be Improved

1. **Entity secret setup is opaque**: The `entitySecretCiphertext` generation (RSA-encrypt with Circle's public key, base64-encode) has zero Python examples in official docs. We found the right approach from a Discord message, not the docs. A Python code snippet in the "Create Entity Secret" docs page would save every Python team ~45 minutes.

2. **SCA wallet type on Arc is underdocumented**: The distinction between SCA and EOA wallets and which is required for Arc testnet transfers is buried. We provisioned EOA by default; docs should explicitly state which type works with Arc nanopayments.

3. **USDC decimals trap**: The Circle API accepts human-readable amounts (`"0.001000"`) but the ERC-20 standard uses 6 decimals. We had to write a `usdc_units()` helper and defensive guards because it wasn't obvious which API surfaces take which format. An explicit note in every Circle endpoint that touches amounts ("amounts field is human-readable dollars, not wei") would prevent bugs.

4. **No official Python nanopayments quickstart**: The TypeScript examples are excellent. Python gets nothing. Given that most ML/AI/agentic developers use Python, this is a gap — a `pip install circle-payments` with a 20-line quickstart would meaningfully lower onboarding friction.

5. **Transfer polling latency**: `wait_for_tx_hash` needs a polling loop because tx_hash isn't returned synchronously. A webhook or SSE endpoint for transfer state changes would remove the 1–5s busy-wait and reduce the per-agent settlement latency in real-time pipelines.

6. **x402 facilitator latency**: The thirdweb x402 facilitator verification step adds ~200–400ms per request. For high-frequency agentic pipelines (our use case), a Circle-native x402 facilitator with direct access to the transfer ledger would be both faster and more trustless.

## Recommendations

1. **One-command local devnet**: `circle-dev-kit up` that spins Arc + funded Circle sandbox + pre-deployed USDC mock. Current setup is: create account → create entity secret → provision wallets → fund from faucet → set env vars. That's 45–90 minutes before writing a single line of agent code. A local devkit would cut it to 2 minutes.

2. **Pre-deployed ERC-8004 registry on Arc testnet**: Every team in this hackathon that wants reputation tracking deploys the same 20-line counter contract. Ship a canonical ERC-8004 registry at a fixed address — save every team 1–2 hours.

3. **Official Gemini function-calling → Circle Wallets example**: Show the idempotency-key handoff between a Gemini function call and a Circle transfer. The pattern of "LLM decides → idempotent payment executes" is the core loop of every agentic payment system, and there's no reference implementation.

4. **`amounts` field clarification**: Add "human-readable USDC, not base units" to every Circle API endpoint documentation that takes `amounts`. The 18-decimal assumption from Ethereum is a silent footgun.

5. **Transfer status webhook**: Replace polling with event-driven notification. Even a simple HTTP webhook on transfer confirmation would let agentic pipelines react immediately rather than polling every 1s.
