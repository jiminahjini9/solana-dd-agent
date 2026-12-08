# Due-Diligence Memo — Risky Example (synthetic) (RISK)

> Generated autonomously by the Solana Token Due-Diligence Agent. Mode: **MOCK/FIXTURE data (no API key set — set COINGECKO_API_KEY for live data)**. Every figure below cites its source endpoint. Data by CoinGecko (attribution: CoinGecko API) and Solana mainnet RPC (read-only). Not financial advice.

- **Query:** `risk` → resolved via ticker (fixture map) `[CG:/search | /coins/solana/contract/{address}]`
- **CoinGecko ID:** `risky-example` `[CG:/coins/{id}]`
- **Solana mint:** `RISK111111111111111111111111111111111111111` `[SOL:getAccountInfo]`
- **Categories:** Meme `[CG:/coins/{id}.categories]`

## Verdict: Risk 96/100 — CRITICAL

**Red flags:**
- ⚠️ Near-zero DEX liquidity — exit may be impossible
- ⚠️ Top-10 wallets hold >=80% of supply
- ⚠️ Mint authority LIVE — supply can be inflated
- ⚠️ Freeze authority LIVE — accounts can be frozen
- ⚠️ Micro-cap (<$1M)
- ⚠️ Down >=90% from ATH

| Rule | Points | Evidence |
|---|---:|---|
| liquidity | +25 | DEX liquidity $4,200 < $10k |
| concentration | +25 | Top-10 holders 86.4% >= 80% |
| mint_authority | +15 | Mint authority still active |
| freeze_authority | +10 | Freeze authority still active |
| market_cap | +10 | Market cap $180,000 < $1M |
| activity | +4 | 24h volume/mcap 1.167% < 2% |
| drawdown | +4 | 98.0% below ATH >= 90% |
| volatility | +3 | 30d price range 1022% >= 120% |

## Market snapshot
- Price: $0.00042000 `[CG:/coins/{id}.market_data.current_price]`
- Market cap: $180,000 `[CG:/coins/{id}.market_data.market_cap]`
- 24h volume: $2,100 `[CG:/coins/{id}.market_data.total_volume]`
- Change 24h / 7d / 30d: -38.0% / -71.0% / -92.0% `[CG:/coins/{id}.market_data.price_change_percentage_*]`
- Distance from ATH: -98.0% (ATH $0.0210) `[CG:/coins/{id}.market_data.ath*]`
- 30d chart move (first→last point): -91.1% over 30 points `[CG:/coins/{id}/market_chart]`

## Liquidity & pools (onchain)
- Total DEX reserve: $4,200 `[CG:/onchain/networks/solana/tokens/{address}.total_reserve_in_usd]`
- Pool RISK / SOL (raydium): reserve $4,200, 24h vol $2,100 `[CG:/onchain/networks/solana/tokens/{address}/pools]`

## Solana on-chain security (RPC, read-only)
- Mint authority: **LIVE** `RISK111111111111111111111111111111111111111` `[SOL:getAccountInfo.parsed.info.mintAuthority]`
- Freeze authority: **LIVE** `RISK111111111111111111111111111111111111111` `[SOL:getAccountInfo.parsed.info.freezeAuthority]`
- Decimals: 6 · Supply (base units): 1000000000000000 `[SOL:getAccountInfo]`
- Top-10 holder concentration: 86.4% of supply `[SOL:getTokenLargestAccounts]`
- Top holders (%): 62.0%, 11.0%, 6.0%, 3.0%, 2.0%, 1.0%, 0.5%, 0.4%, 0.3%, 0.2% `[SOL:getTokenLargestAccounts]`

## Same-category comparables
| Token | Price | Market cap | 30d |
|---|---:|---:|---:|
| Bonk (BONK) | $0.00003120 | $2.45B | +18.9% |
`[CG:/coins/markets?category=...]`

## Sources & method
- CoinGecko REST v3: `/coins/{id}`, `/coins/{id}/market_chart`, `/coins/markets`, `/onchain/networks/solana/tokens/{address}`, `/onchain/networks/solana/tokens/{address}/pools`.
- Solana RPC (read-only, keyless): `getAccountInfo`, `getTokenLargestAccounts`. No transactions are ever signed or sent.
- Risk score: deterministic rules in `src/dd_agent/risk.py` — re-derive it from the table above.
- Data attribution: CoinGecko API. This memo is research tooling, not financial advice.
