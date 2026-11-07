# ArcResearch: Merit-Priced Agent Labor on Arc

**Agentic Economy on Arc** (lablab.ai) · April 2026  

ArcResearch is a multi-agent research pipeline: **eleven Gemini “worker” agents** (Scout ×3, Analysis ×6, Synthesis ×2) plus **one Editorial** agent (Gemini Pro) that pays each worker a **different USDC amount** (full / half / zero) and updates **ERC-8004** reputation. It is designed for **Circle Nanopayments** and **Arc** testnet, with an **x402** paywall on `POST /run`.

---

## How it maps to the hackathon requirements

| Requirement | How this repo addresses it |
|-------------|----------------------------|
| **Arc** + **USDC** settlement | Payments and reputation on Arc; USDC via Circle. |
| **Circle Nanopayments** | `backend/payments/`: `circle_client`, escrow, ledger. |
| **x402** | `POST /api/run` can return **402** + quote when Circle is configured; the UI shows the quote and accepts **X-PAYMENT** (tx / transfer id) after you pay in the **Circle Developer Console** (`docs/SETUP_H1_H2.md`). |
| **Per-action price ≤ $0.01** | Per-agent caps in orchestration; deposit default **$0.05**; micro-fees in pipeline. |
| **≥ 50 on-chain transactions** in the demo | Designed for **75+** across three scripted runs (PASS / PARTIAL / FAIL). Transaction hashes from a recorded demo are not included in this repo. |
| **Margin explanation** | `docs/MARGIN.md` (gas on L1 vs Arc for sub-cent unit economics). |
| **Gemini + function calling** | Editorial and workers use **Gemini 2.5** with tools that settle pay + reputation. |
| **Circle product feedback** | `docs/CIRCLE_FEEDBACK.md` |

**Tracks:** *Usage-based compute billing* (per-call / per-agent), *Agent-to-agent payment loop*, *Per-API monetization* (x402 on `/run`).

---

## Quick start

```bash
git clone https://github.com/QuantumByte-01/agentic-economy-on-arc.git
cd agentic-economy-on-arc

cp .env.example .env
# Fill .env (Gemini, optional Circle) — see docs/SETUP_H1_H2.md
```

**Backend**

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --port 8000
```

**Frontend** (Vite proxies `/api` → `http://localhost:8000`)

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Open [http://localhost:5173](http://localhost:5173)

- **No Circle API key:** the Gemini pipeline and SSE dashboard still work; on-chain fields show as pending / `tx_hash: null` where applicable.  
- **With Circle + treasury wallet:** the first `POST /run` without payment returns **HTTP 402**; use the in-app x402 card to copy the quote, pay in the Circle console, paste the id into **X-PAYMENT**, then **Confirm payment & run**.

---

## Architecture (short)

```
User → POST /run (x402 when Circle enabled) → Orchestrator
     → Phases: Scout(3) · Analysis(6) · Synthesis(2) · Editorial(1)
     → Editorial tool calls → Circle USDC + ERC-8004
Frontend → GET /stream (SSE) → live phase board, payments, per-run reputation
```

---

## Repository layout

```
backend/
  main.py                 FastAPI — /run, /stream, /health, /x402/quote
  orchestrator.py         Four-phase agent pipeline
  stream.py               SSE event bus
  config.py
  requirements.txt
  agents/
    base.py scout.py analysis.py synthesis.py editorial.py
  payments/
    circle_client.py ledger.py escrow.py
  x402/
    middleware.py client.py
  chain/
    arc.py reputation.py
  scripts/
    smoke_test_transfer.py

contracts/
  AgentReputation.sol
  deploy.py
  AgentReputation.abi.json

frontend/
  src/
    main.jsx
    App.jsx
    styles.css
    hooks/useSSE.js
    components/
      QueryInput.jsx PhaseBoard.jsx PaymentTicker.jsx
      ReputationPanel.jsx StatBar.jsx VerdictBanner.jsx EconBox.jsx
  package.json
  vite.config.js

docs/
  MARGIN.md               Unit economics: L1 gas vs Arc for sub-cent payments
  CIRCLE_FEEDBACK.md
  SETUP_H1_H2.md          Circle + Arc setup
  DEMO_SCRIPT.md          Three scripted demo runs (PASS / PARTIAL / FAIL)

.env.example
LICENSE                   MIT
```

---

## License

MIT. See [LICENSE](LICENSE).
