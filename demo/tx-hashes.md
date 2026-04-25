# Demo Transaction Hashes

Fill these in after recording (H18). Judges skim this file — keep it clean.

## Arc Block Explorer base
`https://explorer.arc-testnet.network/tx/`

## PASS run (representative)
- Deposit: `0x...`
- Scout-1 payment ($0.001): `0x...`
- Editorial `reward_reputation(scout-1)`: `0x...`

## PARTIAL run (the differentiator)
- Analysis-3 paid $0.002 (full): `0x...`
- Analysis-4 paid $0.000 (zero — weak work): `0x...`  ← the merit-pricing proof
- Editorial `slash_reputation(analysis-4, minor)`: `0x...`

## FAIL run
- Editorial `refund_user(0.05, "no grounding")`: `0x...`
- Scout-1 `slash_reputation(major)`: `0x...`

## Tx count
- Total unique on-chain transactions across the 3 demo runs: **__ / 75 target**
- Unique non-zero amounts observed: **__**
- Reputation updates: **__**
