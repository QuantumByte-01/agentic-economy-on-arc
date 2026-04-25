# Demo Script (H17 — 3-minute video)

## Before recording
1. Backend + frontend running, reputations reset
2. Treasury wallet has ≥ $0.30 USDC testnet
3. Circle Developer Console open in a second tab
4. Arc Block Explorer open in a third tab
5. Screen recording at 1080p, mic on

## Recording order: BACKUP first, then live runs

### Backup take (safety)
Full pipeline with the PASS query. Save as `demo/backup-run.mp4`.
This is insurance — every subsequent take is upside.

### Final take structure (~3:00)

**0:00–0:20 — The pitch**
> "40+ projects in this hackathon are building agent marketplaces that pay agents flat rates. ArcResearch is different: our Editorial agent pays each worker a *different* amount, based on the specific quality of its contribution — the first **merit-priced agent labor market**, enforced entirely on-chain."

**0:20–0:40 — Architecture in one breath**
> "Three Scouts, six Analysts, two Synthesizers. The Editorial agent reads everything and issues Gemini function calls — `pay_agent`, `reward_reputation`, `slash_reputation`, `refund_user`. Every call becomes a real USDC transaction on Arc."

**0:40–1:30 — PASS run**
- Click PASS preset
- Narrate: phase lanes light up, 11 varied amounts appear in the ticker
- Switch to Arc explorer — show live transactions
- Switch to Circle console — show the transfers listed

**1:30–2:15 — PARTIAL run (the differentiator)**
- Click PARTIAL preset
- Narrate: "Two analysis agents produced thin, unsourced work. Watch what Editorial does."
- Ticker shows $0.001, $0.001, then $0.000 for the weak agents
- Open the reputation panel — weak agents have ✗1
> "That's the point. Every team here can send payments on-chain. Only ArcResearch makes Editorial pay what the work was actually worth — variably — and records the reputation consequence atomically."

**2:15–2:45 — FAIL run**
- Click FAIL preset ("2027 Mars SEC filing")
- Narrate: "Gemini grounding finds nothing real. Editorial detects the hallucination risk and refunds the user."
- Show `refund_user` tx on Arc explorer
- All worker reputations ✗1

**2:45–3:00 — Margin close**
> "On Ethereum L1, gas alone would cost 250 times the payout we just made. On Arc, it's 5 percent. That's what makes merit-priced agent labor economically real — for the first time."

## Post-recording checklist
- [ ] Export 1080p, under 3:00
- [ ] Capture 3 representative tx hashes → paste into `demo/tx-hashes.md`
- [ ] Upload to YouTube/Loom, unlisted, get link for submission form
