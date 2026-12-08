# Due-Diligence Memo — Bonk (BONK)

> Generated autonomously by the Solana Token Due-Diligence Agent. Mode: **MOCK/FIXTURE data (no API key set — set COINGECKO_API_KEY for live data)**. Every figure below cites its source endpoint. Data by CoinGecko (attribution: CoinGecko API) and Solana mainnet RPC (read-only). Not financial advice.

- **Query:** `bonk` → resolved via ticker (fixture map) `[CG:/search | /coins/solana/contract/{address}]`
- **CoinGecko ID:** `bonk` `[CG:/coins/{id}]`
- **Solana mint:** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` `[SOL:getAccountInfo]`
- **Categories:** Meme, Solana Ecosystem `[CG:/coins/{id}.categories]`

## Verdict: Risk 8/100 — LOW

**Red flags:** none triggered by the rule set below.

| Rule | Points | Evidence |
|---|---:|---|
| liquidity | +0 | DEX liquidity $18,500,000 >= $10M |
| concentration | +8 | Top-10 holders 31.5% >= 30% |
| mint_authority | +0 | Mint authority revoked/none |
| freeze_authority | +0 | Freeze authority revoked/none |
| market_cap | +0 | Market cap $2,450,000,000 >= $10M |
| activity | +0 | 24h volume/mcap 12.653% >= 2% |
| drawdown | +0 | 47.1% below ATH < 70% |
| volatility | +0 | 30d price range 23% < 60% |

## Market snapshot
- Price: $0.00003120 `[CG:/coins/{id}.market_data.current_price]`
- Market cap: $2.45B `[CG:/coins/{id}.market_data.market_cap]`
- 24h volume: $310.00M `[CG:/coins/{id}.market_data.total_volume]`
- Change 24h / 7d / 30d: -5.8% / -12.3% / +18.9% `[CG:/coins/{id}.market_data.price_change_percentage_*]`
- Distance from ATH: -47.1% (ATH $0.00005900) `[CG:/coins/{id}.market_data.ath*]`
- 30d chart move (first→last point): +23.2% over 30 points `[CG:/coins/{id}/market_chart]`

## Liquidity & pools (onchain)
- Total DEX reserve: $18.50M `[CG:/onchain/networks/solana/tokens/{address}.total_reserve_in_usd]`
- Pool BONK / SOL (raydium): reserve $11.20M, 24h vol $61.00M `[CG:/onchain/networks/solana/tokens/{address}/pools]`
- Pool BONK / USDC (orca): reserve $4.80M, 24h vol $24.00M `[CG:/onchain/networks/solana/tokens/{address}/pools]`

## Solana on-chain security (RPC, read-only)
- Mint authority: revoked / none `[SOL:getAccountInfo.parsed.info.mintAuthority]`
- Freeze authority: revoked / none `[SOL:getAccountInfo.parsed.info.freezeAuthority]`
- Decimals: 5 · Supply (base units): 88000000000000000 `[SOL:getAccountInfo]`
- Top-10 holder concentration: 31.5% of supply `[SOL:getTokenLargestAccounts]`
- Top holders (%): 8.9%, 5.4%, 4.1%, 3.2%, 2.6%, 2.0%, 1.7%, 1.4%, 1.2%, 1.0% `[SOL:getTokenLargestAccounts]`

## Same-category comparables
| Token | Price | Market cap | 30d |
|---|---:|---:|---:|
| dogwifhat (WIF) | $2.4100 | $2.40B | +9.2% |
| Popcat (POPCAT) | $1.1800 | $1.15B | -6.7% |
`[CG:/coins/markets?category=...]`

## Sources & method
- CoinGecko REST v3: `/coins/{id}`, `/coins/{id}/market_chart`, `/coins/markets`, `/onchain/networks/solana/tokens/{address}`, `/onchain/networks/solana/tokens/{address}/pools`.
- Solana RPC (read-only, keyless): `getAccountInfo`, `getTokenLargestAccounts`. No transactions are ever signed or sent.
- Risk score: deterministic rules in `src/dd_agent/risk.py` — re-derive it from the table above.
- Data attribution: CoinGecko API. This memo is research tooling, not financial advice.
