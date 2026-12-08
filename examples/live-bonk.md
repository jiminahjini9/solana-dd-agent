# Due-Diligence Memo — Bonk (BONK)

> Generated autonomously by the Solana Token Due-Diligence Agent. Mode: **LIVE data via connector helper (key held outside this process)**. Every figure below cites its source endpoint. Data by CoinGecko (attribution: CoinGecko API) and Solana mainnet RPC (read-only). Not financial advice.

- **Query:** `bonk` → resolved via /search top match `[CG:/search | /coins/solana/contract/{address}]`
- **CoinGecko ID:** `bonk` `[CG:/coins/{id}]`
- **Solana mint:** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` `[SOL:getAccountInfo]`
- **Categories:** BNB Chain Ecosystem, Solana Ecosystem, Polygon Ecosystem, Meme, Arbitrum Ecosystem, Ethereum Ecosystem, Aptos Ecosystem, Dog-Themed, Solana Meme, Neon Ecosystem, GMCI Meme Index, GMCI Index, Made in USA, Unichain Ecosystem, Coinbase 50 Index, 4chan-Themed `[CG:/coins/{id}.categories]`

## Verdict: Risk 9/100 — LOW

**Data availability:** some sources failed during this run; affected rules are unscored and the score is a lower bound:
- ⚠️ Solana getTokenLargestAccounts unavailable: Solana RPC getTokenLargestAccounts failed on all endpoints: HTTP Error 429: Too Many Requests

**Red flags:**
- ⚠️ Holder concentration unavailable — risk score is a lower bound
- ⚠️ Down >=90% from ATH

| Rule | Points | Evidence |
|---|---:|---|
| liquidity | +4 | DEX liquidity $1,301,490 < $10M |
| concentration | +0 | Holder concentration unavailable (getTokenLargestAccounts throttled) — rule unscored |
| mint_authority | +0 | Mint authority revoked/none |
| freeze_authority | +0 | Freeze authority revoked/none |
| market_cap | +0 | Market cap $169,475,629 >= $10M |
| activity | +0 | 24h volume/mcap 10.390% >= 2% |
| drawdown | +4 | 96.7% below ATH >= 90% |
| volatility | +1 | 30d price range 77% >= 60% |

## Market snapshot
- Price: $0.00000192 `[CG:/coins/{id}.market_data.current_price]`
- Market cap: $169.48M `[CG:/coins/{id}.market_data.market_cap]`
- 24h volume: $17.61M `[CG:/coins/{id}.market_data.total_volume]`
- Change 24h / 7d / 30d: -0.5% / -11.9% / -31.2% `[CG:/coins/{id}.market_data.price_change_percentage_*]`
- Distance from ATH: -96.7% (ATH $0.00005825) `[CG:/coins/{id}.market_data.ath*]`
- 30d chart move (first→last point): -31.1% over 721 points `[CG:/coins/{id}/market_chart]`

## Liquidity & pools (onchain)
- Total DEX reserve: $1.30M `[CG:/onchain/networks/solana/tokens/{address}.total_reserve_in_usd]`
- Pool Bonk / SOL (orca): reserve $186,965, 24h vol $415,402 `[CG:/onchain/networks/solana/tokens/{address}/pools]`
- Pool Bonk / USDC (meteora): reserve $185,340, 24h vol $236,689 `[CG:/onchain/networks/solana/tokens/{address}/pools]`
- Pool Bonk / USDC (zerofi): reserve $62,430, 24h vol $92,843 `[CG:/onchain/networks/solana/tokens/{address}/pools]`

## Solana on-chain security (RPC, read-only)
- Mint authority: revoked / none `[SOL:getAccountInfo.parsed.info.mintAuthority]`
- Freeze authority: revoked / none `[SOL:getAccountInfo.parsed.info.freezeAuthority]`
- Decimals: 5 · Supply (base units): 8799426217692512990 `[SOL:getAccountInfo]`
- Top-10 holder concentration: **unavailable** (getTokenLargestAccounts throttled by public RPC endpoints during this run — rule unscored) `[SOL:getTokenLargestAccounts]`

## Same-category comparables
Category used: `meme-token` `[CG:/coins/categories/list → /coins/markets?category=]`
| Token | Price | Market cap | 30d |
|---|---:|---:|---:|
| Dogecoin (DOGE) | $0.0491 | $7.71B | -30.8% |
| Shiba Inu (SHIB) | $0.00000332 | $1.95B | -25.4% |
| Pepe (PEPE) | $0.00000371 | $1.56B | -24.7% |
`[CG:/coins/markets?category=...]`

## Sources & method
- CoinGecko REST v3: `/coins/{id}`, `/coins/{id}/market_chart`, `/coins/categories/list`, `/coins/markets`, `/onchain/networks/solana/tokens/{address}`, `/onchain/networks/solana/tokens/{address}/pools`.
- Solana RPC (read-only, keyless): `getAccountInfo`, `getTokenLargestAccounts`. No transactions are ever signed or sent.
- Risk score: deterministic rules in `src/dd_agent/risk.py` — re-derive it from the table above.
- Data attribution: CoinGecko API. This memo is research tooling, not financial advice.
