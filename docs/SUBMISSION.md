# lablab.ai Submission Fields — ArcResearch

Copy-paste ready. Fill in live links before submitting.

## Project Title
ArcResearch — The First Merit-Priced Agent Labor Market

## Short Description (≤200 chars)
12 Gemini agents research a query in 4 phases. An Editorial agent uses Gemini function calling to pay each worker a *different* USDC amount based on specific contribution quality — all settled on Arc.

## Long Description
ArcResearch is a quality-gated autonomous research pipeline that introduces **per-agent differential payout** to the agentic economy. Three Scout agents (Gemini Flash + Google Search grounding), six Analysis agents, and two Synthesis agents produce a research report in parallel. A Gemini Pro Editorial agent then judges each worker's contribution individually and issues function calls to pay them different amounts — $0.001 full, $0.0005 partial, or $0.000 for failing work — with on-chain reputation adjustments via ERC-8004.

Unlike the agent-to-agent marketplaces that dominate this hackathon, ArcResearch's Editorial doesn't approve or reject. It *prices* merit. Each agent's Circle Nanopayment is a distinct sub-cent USDC transaction on Arc, attributed via refId. The x402 protocol gatekeeps every agent's compute endpoint — pay first, then retry with proof.

The economic model is impossible on any traditional chain. At $0.001 payouts, Ethereum gas ($0.50/tx) costs 500× the payout. Arc at ~$0.0001/tx makes it viable. This is the first stack where merit-priced agent labor is both individually auditable on-chain *and* economically real.

## Tracks
- Usage-Based Compute Billing (primary)
- Agent-to-Agent Payment Loop
- Per-API Monetization Engine (via x402)

## Technology & Category Tags
Arc, Circle Wallets, Circle Nanopayments, USDC, x402, ERC-8004, Gemini 2.5/3 Flash, Gemini 2.5/3 Pro, Gemini function calling, Google Search grounding, FastAPI, React

## Application URL
[fill in Vercel/Render URL after H16]

## Public GitHub Repository
https://github.com/QuantumByte-01/agentic-economy-on-arc

## Demo Video
[fill in YouTube/Loom URL at H18]

## Circle Product Feedback
See [`docs/CIRCLE_FEEDBACK.md`](CIRCLE_FEEDBACK.md). Paste the full contents of that file into the submission form's feedback field.

## Transaction flow demonstration (required)
The demo video shows:
1. Circle Developer Console — transfer history with refId-tagged per-agent payments
2. Arc Block Explorer — 75+ on-chain USDC transactions with varied amounts
3. ERC-8004 `reward`/`slash` contract calls
4. A deliberate FAIL run triggering `refund_user()`

## Margin explanation (required)
See [`docs/MARGIN.md`](MARGIN.md) — Ethereum gas ~$0.50/tx, Base ~$0.01/tx, Arc ~$0.0001/tx. At $0.001 merit payouts, only Arc is net-positive.
