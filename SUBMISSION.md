# SUBMISSION CHECKLIST — Long Tail: AI Agents with CoinGecko Data

Listing: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
**Deadline: 15 Dec 2026, 23:59 UTC = 16 Dec 2026, 06:59 WIB.** Results 22 Dec 2026.
Prizes (this track): 1st $3,000 USDC + 1-yr CoinGecko Lite · 2nd $2,000 USDC + Lite · 3rd $1,250 USDC + Lite · 4th–5th Analyst plan only (no cash).

## Exact requirements (from the listing, verified 8 Dec 2026)

- [ ] Working product built during the hackathon; CoinGecko API data is a **core** part; uses **Solana** meaningfully (onchain data). ✅ this repo
- [x] **Public GitHub repo** (link submitted) — https://github.com/jiminahjini9/solana-dd-agent (pushed 8 Dec 2026, commit 3357c5d)
- [x] **Live app/demo link** — repo URL above (agent with no UI; listing explicitly allows this)
- [ ] **Demo video ≤ 3 minutes**, YouTube/Loom/X, viewable by anyone with the link
- [x] **README** with: setup steps + `.env.example` (no real keys) ✅ · "How CoinGecko API is used" ✅ · "How Solana is used" ✅ · **3 screenshots** ✅ (`docs/screenshots/`: live BONK run, risk summary, tests passing) · (existing-project note N/A — built fresh 8 Dec)
- [ ] CoinGecko attribution wherever data is shown ✅ (in README + every memo)
- [ ] **Never commit API keys** — leaked keys or fabricated results = disqualified. `.env` is gitignored; double-check before pushing.
- [ ] One project, one track (this project → AI Agents only)
- [ ] Team name on X + build-in-public post tagging @coingecko_api and @superteam (listing "How to get started" step 4)

## Superteam Earn submission fields (fill on the listing page)

1. Project name: **Solana Token Due-Diligence Agent**
2. Track: AI Agents with CoinGecko Data (this listing)
3. Description: paste the draft below
4. GitHub repo URL (public): https://github.com/jiminahjini9/solana-dd-agent
5. Demo/app link: repo URL (agent, no UI) — or a hosted memo demo if added
6. Demo video URL (≤3 min, public/unlisted-but-viewable)
7. Team members / X handles (team name on X)
8. Payout wallet: ali's Phantom wallet (Superteam pays USDC via Earn — confirm the wallet field on the form; never share seed phrase/private key with anyone)

## Draft submission description (paste-ready)

> **Solana Token Due-Diligence Agent** — an autonomous agent that turns a ticker or Solana mint address into a grounded due-diligence memo in seconds.
>
> Paste `bonk` or a mint address and the agent resolves the token, then gathers price history, market data, DEX liquidity and top pools, and same-category comparables from the CoinGecko API — and reads mint authority, freeze authority, supply, and top-10 holder concentration directly from Solana mainnet RPC. Eight transparent rules produce a 0–100 risk score with named red flags (live mint authority, thin liquidity, whale concentration…), and the final Markdown memo cites the exact source endpoint behind every single figure, so nothing is invented and every number can be checked.
>
> It runs end-to-end with zero setup (fixture mode, clearly labelled) and switches to live CoinGecko data with one env var. Read-only by design: it never signs transactions. Built during the hackathon (8 Dec 2026). Data by CoinGecko. Not financial advice — research tooling for people who want evidence before they ape.

## Demo video script (≤3:00 — aim 2:30)

| Time | On screen | Say |
|---|---|---|
| 0:00–0:20 | Title + terminal | "Solana Token Due-Diligence Agent. One input — a ticker or a mint address — and it writes a due-diligence memo where every number cites its source." |
| 0:20–0:50 | Run `python3 -m dd_agent bonk` | Show memo appearing: verdict, risk table. "Eight transparent rules. You can re-derive this score yourself." |
| 0:50–1:20 | Scroll memo: `[CG:...]` / `[SOL:...]` tags | "Every figure names its endpoint — CoinGecko for market + onchain DEX data, Solana RPC for mint authority and holder concentration. Nothing invented." |
| 1:20–1:50 | Run `python3 -m dd_agent risk` | "Now a dangerous token: CRITICAL — live mint authority, 86% in ten wallets, $4k liquidity. The agent flags it before you lose money." |
| 1:50–2:15 | Run by mint address + `pytest -v` | "Mint-address input works too. 11 tests pass. Zero dependencies, runs anywhere." |
| 2:15–2:30 | README + closing | "Live mode is one env var with the hackathon Analyst key. Read-only, never signs. Repo is public — link below." |

Record with screen capture (OBS/Loom), 1080p, terminal font large. Upload unlisted/public to YouTube or Loom; test the link in a private window.

## X build-in-public post (draft — ali posts from his own account)

> Building for the Long Tail hackathon (Superteam × @coingecko_api) 🛠️
>
> Solana Token Due-Diligence Agent: paste a ticker or mint address → it pulls CoinGecko market + onchain data and Solana RPC security checks (mint authority, holder concentration), scores the risk with transparent rules, and writes a memo where every number cites its source.
>
> No vibes. Just evidence. Repo + demo coming before the deadline. @superteam

Team name suggestion: **ali** solo, or a team name like "LongTail DD" — the Earn form asks for team/X identity; keep it consistent across Earn + X post.

## Pre-submit final checks

- [x] Repo is **public**; README renders; `.env.example` present; **no real key anywhere** — verified 8 Dec 2026: secret scan clean (only header names + placeholder), remote tree matches local source 43/43 files, README screenshots render on the public page
- [x] Clone the public repo fresh and run mock mode + tests from the README alone (judge test) — done locally 8 Dec: mock bonk/risk/mint + 19 tests pass from README commands
- [x] 3 screenshots added to README (live BONK run, risk summary with CRITICAL flag, tests passing)
- [ ] Video link opens in incognito; length ≤ 3:00
- [ ] Submit **at least 2 hours before** 16 Dec 06:59 WIB (aim: evening of 15 Dec WIB)
- [ ] Screenshot the submission confirmation


## Status update — 8 Dec 2026 evening (live mode verified)

- [x] CoinGecko Analyst API access form submitted; key connected via Secure Vault (never in chat/repo)
- [x] Agent live mode wired to the connector helper; env-key mode kept for judges
- [x] Live memos generated: BONK Risk 9/100 LOW, SOL Risk 3/100 LOW (`examples/live-bonk.md`, `examples/live-sol.md`); every figure re-verified against saved endpoint responses (`docs/live-evidence/VERIFICATION.md`)
- [x] Solana RPC `getAccountInfo` live (authorities revoked/none for both); `getTokenLargestAccounts` throttled by keyless public RPCs from this network → concentration marked unavailable/unscored in memos
- [x] 19 tests passing; fresh-clone judge simulation passed from README commands
- [x] 3 README screenshots rendered (`docs/screenshots/`)
- [x] Public GitHub repo created and code pushed: https://github.com/jiminahjini9/solana-dd-agent (43 files, head commit 3357c5d91b76b13a4f5f910dd0e873a8b8a7f646; empty-repo bootstrap put README in commit 967bfee, full tree in the head commit). Remote tree verified identical to local source; public page renders README + screenshots.

**Remaining — ali only:**
1. ~~Create the public GitHub repo~~ — done 8 Dec 2026 (above); ali reviews the repo
2. Post the X build-in-public post (draft above)
3. Record/upload the ≤3 min demo video (script above)
4. Final submit click on Superteam Earn before 15 Dec 23:59 UTC
