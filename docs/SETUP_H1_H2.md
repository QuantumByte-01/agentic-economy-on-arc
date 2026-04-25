# H1–H2 Manual Setup Checklist

**Goal:** Have all external accounts, keys, wallets, and funding ready by end of Hour 2. If any of these break, pivot at Hour 2, not Hour 12.

## 1. Gemini (Google AI Studio) — ~5 min

- [ ] Open https://aistudio.google.com/app/apikey
- [ ] Sign in with Google account
- [ ] Click **"Create API key"** → pick/create a Google Cloud project
- [ ] Copy the key → paste into `.env` as `GEMINI_API_KEY=...`
- [ ] Verify free tier includes Gemini 3 Flash and Gemini 3 Pro (if not, use 2.5 variants — code is model-agnostic)

**Gotcha:** If your Google account is managed by an org, API key creation may be blocked. Use a personal Gmail.

## 2. Circle Developer Account — ~15 min

- [ ] Sign up: https://console.circle.com/signup (use the **same email** as lablab.ai registration — hackathon recommends this)
- [ ] Switch environment to **TESTNET** (top-right toggle, critical)
- [ ] **Configure Entity Secret** (this is the biggest trap — do it carefully):
  - Generate a 32-byte entity secret: `openssl rand -hex 32` (bash) or use the Circle dashboard's built-in generator
  - Download Circle's RSA public key from the dashboard
  - Encrypt the entity secret with that public key → produces "entity secret ciphertext"
  - Upload the ciphertext to Circle
  - Store the raw entity secret in `.env` as `CIRCLE_ENTITY_SECRET=...`
- [ ] **Create an API key** → paste as `CIRCLE_API_KEY=...`
- [ ] **Create a Wallet Set** → copy the ID as `CIRCLE_WALLET_SET_ID=...`

## 3. Provision 3 Circle Wallets — ~10 min

Create 3 SCA (Smart Contract Account) wallets on Arc testnet, one each for:

- [ ] **Treasury** — holds user deposits. Label: `arcresearch-treasury`
- [ ] **Escrow** — holds funds during a research run. Label: `arcresearch-escrow`
- [ ] **Agent Pool** — receives merit-based payouts, attributed by internal ledger. Label: `arcresearch-agent-pool`

Paste the wallet IDs into `.env`:
```
CIRCLE_WALLET_TREASURY=...
CIRCLE_WALLET_ESCROW=...
CIRCLE_WALLET_AGENT_POOL=...
```

**Gotcha:** Circle wallet provisioning is async — the wallet appears in the dashboard a few seconds later. Don't refresh-spam.

## 4. Fund Wallets from Circle Faucet — ~5 min

- [ ] Open https://faucet.circle.com/
- [ ] Request testnet USDC to **Treasury wallet address** (not wallet ID — copy the 0x... address)
- [ ] Target balance: at least **$1 USDC** (enough for ~40 research runs at $0.022 each)
- [ ] Confirm arrival by checking Circle console wallet balance

**Gotcha:** Faucet rate-limits at ~1 request per address per 24h. Ask once, ask for max.

## 5. Arc Testnet Details — ~5 min

Pull these from https://docs.arc.network/arc/references :

- [ ] RPC URL → `.env: ARC_RPC_URL=...`
- [ ] Chain ID → `.env: ARC_CHAIN_ID=...`
- [ ] USDC contract address on Arc testnet → `.env: USDC_CONTRACT_ADDRESS=...`
- [ ] Arc Block Explorer URL (for README links) — bookmark it

## 6. Signer Private Key — ~2 min

For direct on-chain calls to the ERC-8004 reputation contract (bypassing Circle for reads/writes that don't need custody):

- [ ] Generate a fresh EOA private key:
  ```bash
  python -c "from eth_account import Account; a=Account.create(); print(a.address); print(a.key.hex())"
  ```
- [ ] Paste the key as `SIGNER_PRIVATE_KEY=0x...`
- [ ] Send ~0.01 USDC from Treasury to the EOA address so it can pay for reputation tx gas

**Gotcha:** On Arc, USDC *is* the gas token. You don't need ETH. Fund this EOA in USDC.

## 7. ERC-8004 Reputation Registry Lookup — ~10 min

Per the senior review: find this at H2, not H13.

- [ ] Check https://docs.arc.network/ for a pre-deployed reputation registry
- [ ] Search Circle Discord (https://discord.com/invite/buildoncircle) for "ERC-8004" or "reputation registry"
- [ ] Search Arc Discord (https://discord.com/invite/buildonarc) for the same
- [ ] If a pre-deployed contract exists → paste its address as `REPUTATION_CONTRACT_ADDRESS=...`, skip contract deploy at H13
- [ ] If no pre-deployed option exists → mark for H13 custom deploy, note chosen approach in this checklist

## 8. Smoke Test (H3 gate) — ~15 min

Ready to proceed only after this passes:

- [ ] Run `backend/scripts/smoke_test_transfer.py` (created in H3)
- [ ] Transfer $0.001 USDC from Treasury → Agent Pool via Circle Wallets API
- [ ] Confirm the transaction appears in the **Circle Developer Console** transactions list
- [ ] Confirm the same tx hash appears in **Arc Block Explorer** with exactly 1000 USDC units ($0.001) transferred
- [ ] Screenshot both for the demo video

**If smoke test fails → pivot at H3.** Do not proceed to agent code with broken payment rails.

---

## Final .env checklist before leaving H2

```
✓ GEMINI_API_KEY
✓ CIRCLE_API_KEY
✓ CIRCLE_ENTITY_SECRET
✓ CIRCLE_WALLET_SET_ID
✓ CIRCLE_WALLET_TREASURY
✓ CIRCLE_WALLET_ESCROW
✓ CIRCLE_WALLET_AGENT_POOL
✓ ARC_RPC_URL
✓ ARC_CHAIN_ID
✓ USDC_CONTRACT_ADDRESS
✓ SIGNER_PRIVATE_KEY
✓ REPUTATION_CONTRACT_ADDRESS  (or marked as H13-deploy)
```

Once these are all filled and the H3 smoke test passes, you are clear to build the agent pipeline.
