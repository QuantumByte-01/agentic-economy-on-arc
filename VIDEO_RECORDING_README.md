# ArcResearch — video recording script (read aloud)

Use this as your **word-for-word narration** and **click list** while you record. Target length: **3–4 minutes** for the app + **1–2 minutes** for Circle + Arc (hackathon required segment).

**Before you record**

1. Close extra terminals. Only **one** Vite on port `5173` and **one** API on `8000` (see project `README.md`).
2. Open **only** the URL Vite prints (usually `http://localhost:5173/` or `http://127.0.0.1:5173/`). If the page is blank, fix duplicate Node on port 5173 first.
3. Set the browser window to **1280×720** or **1920×1080**; zoom **100%**.
4. Optional: set `GEMINI_API_KEY` in `.env` and start the backend so runs complete. For on-chain USDC, configure Circle + treasury in `.env` as in `docs/SETUP_H1_H2.md`.

---

## 0) Intro (on the ArcResearch home screen) — about 20 seconds

**Clicks:** None — show the full page, top to bottom, slowly.

**Say exactly (or very close to):**

> This is **ArcResearch**: a merit-priced agent labor market on **Arc** with **USDC**. Eleven **Gemini** workers run in four phases, then an **Editorial** agent built on **Gemini 2.5 Pro** pays each worker a **different** amount in USDC and updates **ERC-8004** reputation. The run deposit is paywalled with **x402** when Circle is enabled.

**Clicks (optional, if you want to point with the cursor):**

- Hover the badges: **Arc L1**, **USDC Nanopayments**, **Gemini 2.5 (Flash + Pro)**, **x402**, **ERC-8004 Reputation**, **Google Search Grounding**.

---

## 1) First research run (PASS-style query) — about 60–90 seconds

**Clicks:**

1. In **Research Query**, single-click the preset: **“✓ PASS demo”**  
   (This fills a safe research question and starts a run. Wait — do not click anything else until the run starts.)

2. Watch the **Agent Pipeline** section: **Scout** (three agents), **Analysis** (six), **Synthesis** (two), then **Editorial** (one step — the lane shows a short line about Gemini Pro and on-chain tools).

3. When rows appear in **Payment Ticker — Arc Testnet USDC**, move the cursor along one row. If a link appears (short hash, opens explorer), **click** it to show it opens the **Arc testnet** explorer, then return to the app tab for the final cut (or do this in a second take).

4. In **This Run**, point at: **Deposit** (0.05), **Paid Out**, **On-Chain Tx**, **Agents — of 11 workers**.

5. In **Agent Reputation — this run (ERC-8004)**, scroll if needed so the judge sees scores updating for **this** run only.

6. When the **verdict** banner appears under the query, read it: **PASS**, **PARTIAL**, or **FAIL** and the one-line reason.

**Say (timing with what they see on screen):**

> I’m starting the **Pass** demo. The pipeline is **Scout, Analysis, Synthesis, Editorial**. Scouts use **Google Search** grounding. Each worker is paid from escrow with a **per-agent cap** — scout up to about **one-tenth of a cent**, analysis up to **two-tenths of a cent**, synthesis up to about **three-tenths** — in USDC. The **ticker** shows each payment; hashes link to the **Arc testnet** block explorer. **This Run** shows the deposit, total paid out, how many **on-chain** transactions we have, and the eleven **worker** agents. Reputation is **per run** on the **ERC-8004** contract. Here is the **verdict** from Editorial.

(Adjust the last sentence to match the banner: PASS / PARTIAL / FAIL / REFUNDED.)

---

## 2) Second run (PARTIAL) — about 30 seconds

**Clicks:**

1. Click **“◑ PARTIAL demo”** and wait for completion or at least for differential payouts to show in the ticker and reputation.

2. If **View run** (dropdown) appears, **open** it and **select** the previous run, then the new run, to show two runs in one session.

**Say exactly:**

> For the **Partial** scenario, the editor pays some agents the full cap, some **less**, and some **zero**, so you can see **differential** merit pay on-chain, not a flat rate.

---

## 3) Third run (FAIL) — about 30 seconds

**Clicks:** Click **“✕ FAIL demo”** (the 2027 Mars SEC filing is intentionally ungrounded).

**Say exactly:**

> The **Fail** path uses a query with **no real grounding**; the pipeline fails or refunds the user, and you can see **slashes** in reputation in the right-hand panel, matching the **FAIL** or **refund** story.

---

## 4) “Why Arc?” panel — 15 seconds

**Clicks:** Move the pointer down the right column to the **Why Arc?** table (Ethereum, Polygon, Base, Arc).

**Say exactly:**

> This is the **margin** argument: on Ethereum L1 and many L2s, **gas** is large compared to a **one-tenth of a cent** payment. On **Arc**, the fee is small enough that **merit** payouts stay **positive** — our full model is in **docs/MARGIN.md**.

---

## 5) Required hackathon B-roll — Circle + Arc (1–2 minutes) — do after or before the UI segment

**Record a separate screencast (or a continuous recording with a clear cut) showing:**

1. **Circle Developer Console** — a **USDC** transfer you triggered for this app (or the x402 **deposit** / **settlement** your integration uses), with **amount** and **status** visible.

2. **Arc testnet block explorer** — the **same** transaction (or a representative hash from your demo) on  
   `https://explorer.arc-testnet.network/tx/…`

**Say exactly (voiceover):**

> This is the **end-to-end USDC** path on **Circle** infrastructure, settled on **Arc** testnet. Here is the same transaction in the **block explorer** so judges can verify the hash.

---

## 6) If x402 (HTTP 402) is enabled on your environment — optional 30 seconds

**Clicks:** Start a run with Circle configured. When **Payment required (x402)** appears, show **Copy** on **ref** and **Recipient**, then paste a **test** id only if you have already made a real payment, or **cut** the film before you paste secrets.

**Say exactly:**

> Without a prior payment, the API returns **HTTP 402** with a **quote** — this is the **x402** flow. I pay the quoted **USDC** in the **Circle** console, then I paste the **transaction or transfer id** and hit **Confirm payment & run** so the server can verify the **X-PAYMENT** header.

---

# Quick click checklist (no narration)

| Step | Action |
|------|--------|
| 1 | Open app URL, full page visible |
| 2 | (Optional) hover badges in header |
| 3 | Click **✓ PASS demo** — wait for verdict |
| 4 | Scroll **Payment Ticker**; click one **Arc** link if available |
| 5 | Point at **This Run** stats |
| 6 | Show **Agent Reputation** for this run |
| 7 | Read **verdict** banner |
| 8 | Click **◑ PARTIAL demo** |
| 9 | Use **View run** dropdown if 2+ runs |
| 10 | Click **✕ FAIL demo** |
| 11 | Show **Why Arc?** table |
| 12 | (Separate clip) **Circle** console + **Arc** explorer |

---

# On-screen text reference (so your speech matches the UI)

- **Header title:** `ArcResearch`
- **Tagline:** `The first merit-priced agent labor market — Editorial pays each agent what their contribution was worth, settled on-chain via Arc + USDC.`
- **Pipeline sublabel:** `— 4 phases · 11 Gemini agents · differential merit payout`
- **Scout/Analysis/Synthesis** lanes: caps shown as `×3 · $0.001`, `×6 · $0.002`, `×2 · $0.003`; Editorial: `×1 · fixed`
- **Editorial** lane (when that phase is active or finished): `Editorial · Gemini 2.5 Pro — merit payouts & ERC-8004`
- **Button:** `Deposit $0.05 & Run` — Presets: `✓ PASS demo`, `◑ PARTIAL demo`, `✕ FAIL demo`
- **Right column — reputation panel title:** `Agent Reputation — this run (ERC-8004)`
- **Stat line:** `of 11 workers` (the eleven **worker** agents; the editorial step is the fourth **phase** but not counted in the eleven)

---

# Copy used for PASS / PARTIAL / FAIL (presets)

These are the exact questions the three buttons run:

- **PASS:** `Top 3 investment risks in EV battery supply chains`
- **PARTIAL:** `Compare the 6 leading open-source Python web frameworks by benchmark`
- **FAIL:** `Summarize the 2027 Mars colony SEC filing`

---

# After recording

- Fill `demo/tx-hashes.md` with **real** explorer links.  
- Paste **Circle product feedback** from `docs/CIRCLE_FEEDBACK.md` into the **lablab** form.  
- Upload the video in the **hackathon** submission and link this repository.
