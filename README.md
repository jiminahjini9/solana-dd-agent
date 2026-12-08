# Solana Token Due-Diligence Agent

**Long Tail hackathon — AI Agents track (Superteam × CoinGecko).** Give the agent a ticker or a Solana mint address; it autonomously gathers price history, DEX liquidity, holder concentration, and security flags, scores the risk with transparent rules, and writes a short due-diligence memo **where every figure cites the exact endpoint it came from**. Built 8 Dec 2026 during the hackathon window.

> Judging lens for this track: *does it act reliably on its own, and are its answers grounded in data?* This agent is deterministic (no LLM hallucination surface), fails loudly instead of inventing numbers, and a judge can re-derive the risk score from the table in every memo.

## What it does

```
input: "bonk"  or  DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
  → resolve token (CoinGecko /search or mint → /coins/solana/contract/{address})
  → gather: coin + market data, 30d market chart, onchain token + top pools,
    same-category comparables (CoinGecko)  +  mint/freeze authority,
    supply, top-10 holder concentration (Solana RPC, read-only)
  → score: 8 named rules → Risk 0–100 (LOW / MODERATE / HIGH / CRITICAL) + red flags
  → memo: Markdown, every number tagged [CG:...] or [SOL:...]
```

## How CoinGecko API is used

CoinGecko data **drives** the product — resolution, price/market data, history, liquidity, pools, and comparables all come from it:

| Endpoint | Used for |
|---|---|
| `GET /search?query=` | ticker → coin ID resolution |
| `GET /coins/solana/contract/{address}` | Solana mint → listed coin |
| `GET /coins/{id}` | name, categories, price, mcap, volume, ATH, supply |
| `GET /coins/{id}/market_chart` | 30-day price history → volatility + chart move |
| `GET /onchain/networks/solana/tokens/{address}` | DEX liquidity (`total_reserve_in_usd`), onchain volume |
| `GET /onchain/networks/solana/tokens/{address}/pools` | top pools (Raydium/Orca…) with reserves |
| `GET /coins/markets?category=` | same-category comparables |

Attribution: memos credit "Data by CoinGecko". Live mode reads the key only from the `COINGECKO_API_KEY` env var — never committed (see `.env.example`) — or, on the author's machine, through a local connector helper that holds the key outside this process (`COINGECKO_HELPER`).

## How Solana is used

Solana is a genuine data core, not a logo: the agent reads the token's **mint account directly from Solana mainnet** via keyless public RPC (read-only, no signing, no transactions):

- `getAccountInfo` (jsonParsed) → **mint authority** & **freeze authority** (live authority = supply can be inflated / accounts frozen — classic rug vectors), decimals, supply.
- `getTokenLargestAccounts` → **top-10 holder concentration** % of supply.

Mint-address input is a first-class entry point, and the Solana mint is cross-checked against CoinGecko's `platforms.solana`. Set `SOLANA_RPC_URL` to use your own RPC.

## Run it (60 seconds, no key needed)

Requires Python ≥ 3.9. Zero runtime dependencies (stdlib only).

```bash
git clone <this-repo> && cd solana-dd-agent
PYTHONPATH=src python3 -m dd_agent bonk --mock     # fixture mode — works today, no key
PYTHONPATH=src python3 -m dd_agent risk --mock     # synthetic dangerous token → CRITICAL
PYTHONPATH=src python3 -m dd_agent DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --mock --out memo.md
```

Mock mode uses fixture data shaped exactly like real CoinGecko/RPC responses and is **labelled `MOCK/FIXTURE` in every memo** — nothing is passed off as live. Without `--mock`, the agent auto-selects live mode when a key/helper is present and mock mode otherwise.

### Live mode (real CoinGecko key)

```bash
export COINGECKO_API_KEY=<your-key>     # hackathon Analyst key → plan "pro" (default)
export COINGECKO_PLAN=pro               # or "demo" for a Demo key
PYTHONPATH=src python3 -m dd_agent bonk --live
PYTHONPATH=src python3 -m dd_agent sol --live --evidence-dir docs/live-evidence/sol
```

`--evidence-dir` saves the raw endpoint responses behind a memo as JSON, so every figure can be re-derived from the exact payloads used (see `docs/live-evidence/VERIFICATION.md`). Live example memos generated with the hackathon Analyst key: [`examples/live-bonk.md`](examples/live-bonk.md) (Risk 9/100 LOW) and [`examples/live-sol.md`](examples/live-sol.md) (Risk 3/100 LOW). Note: keyless public Solana RPCs throttle `getTokenLargestAccounts` hard; when that happens the memo marks holder concentration unavailable/unscored instead of estimating it.

Solana RPC stays keyless (public mainnet-beta, with public fallbacks) unless you set `SOLANA_RPC_URL`.

### Tests

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python -m pytest -v   # 19 tests: risk rules, mock client, helper transport, memo grounding
```

## Architecture

```
src/dd_agent/
  cli.py        argparse entry: python -m dd_agent <ticker|mint> [--out] [--live|--mock]
  agent.py      pipeline: resolve → gather → score → memo (autonomous, fail-loud)
  coingecko.py  CoinGecko REST client (mock fixtures + real-key pro/demo hosts)
  solana_rpc.py Solana read-only RPC (getAccountInfo, getTokenLargestAccounts)
  risk.py       8 transparent scoring rules + bands; volatility helper
  memo.py       Markdown memo; every figure carries a [CG:...]/[SOL:...] source tag
  fixtures.py   fixture snapshots (SOL, BONK, synthetic risky token)
tests/          pytest: test_risk.py, test_agent.py
examples/       generated sample memos
```

Risk rules (points add up; see `risk.py`): DEX liquidity tiers (≤25), top-10 concentration (≤25), live mint authority (+15), live freeze authority (+10), micro-cap (≤10), low volume/mcap activity (≤8), ATH drawdown (≤4), 30d volatility (≤3). Bands: <25 LOW, 25–49 MODERATE, 50–74 HIGH, ≥75 CRITICAL.

## Example output (abridged, mock mode)

See [`examples/memo-bonk.md`](examples/memo-bonk.md), [`examples/memo-risky.md`](examples/memo-risky.md), [`examples/memo-sol.md`](examples/memo-sol.md). Excerpt:

```markdown
# Due-Diligence Memo — Bonk (BONK)
## Verdict: Risk 8/100 — LOW
| liquidity | +0 | DEX liquidity $18,500,000 >= $10M |
| concentration | +8 | Top-10 holders 31.5% >= 30% |
- Price: $0.00003120 `[CG:/coins/{id}.market_data.current_price]`
- Top-10 holder concentration: 31.5% of supply `[SOL:getTokenLargestAccounts]`
```

## Screenshots

![Live BONK memo run](docs/screenshots/live-bonk-run.png)

![Risk score summary](docs/screenshots/risk-summary.png)

![Test suite passing](docs/screenshots/tests-passing.png)

## Safety & honesty

- Read-only everywhere: never signs transactions, never touches wallets/keys.
- No fabricated data: mock mode is labelled; live-mode failures raise errors, not guesses.
- Research tooling, **not financial advice**.

## License

MIT.
