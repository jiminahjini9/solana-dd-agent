# Due-Diligence Memo — Solana (SOL)

> Generated autonomously by the Solana Token Due-Diligence Agent. Mode: **MOCK/FIXTURE data (no API key set — set COINGECKO_API_KEY for live data)**. Every figure below cites its source endpoint. Data by CoinGecko (attribution: CoinGecko API) and Solana mainnet RPC (read-only). Not financial advice.

- **Query:** `sol` → resolved via ticker (fixture map) `[CG:/search | /coins/solana/contract/{address}]`
- **CoinGecko ID:** `solana` `[CG:/coins/{id}]`
- **Solana mint:** `So11111111111111111111111111111111111111112` `[SOL:getAccountInfo]`
- **Categories:** Layer 1 (L1), Smart Contract Platform `[CG:/coins/{id}.categories]`

## Verdict: Risk 0/100 — LOW

**Red flags:** none triggered by the rule set below.

| Rule | Points | Evidence |
|---|---:|---|
| liquidity | +0 | DEX liquidity $285,000,000 >= $10M |
| concentration | +0 | Top-10 holders 17.6% < 30% |
| mint_authority | +0 | Mint authority revoked/none |
| freeze_authority | +0 | Freeze authority revoked/none |
| market_cap | +0 | Market cap $108,500,000,000 >= $10M |
| activity | +0 | 24h volume/mcap 3.594% >= 2% |
| drawdown | +0 | 27.6% below ATH < 70% |
| volatility | +0 | 30d price range 18% < 60% |

## Market snapshot
- Price: $212.4000 `[CG:/coins/{id}.market_data.current_price]`
- Market cap: $108.50B `[CG:/coins/{id}.market_data.market_cap]`
- 24h volume: $3.90B `[CG:/coins/{id}.market_data.total_volume]`
- Change 24h / 7d / 30d: +2.4% / +6.1% / -4.2% `[CG:/coins/{id}.market_data.price_change_percentage_*]`
- Distance from ATH: -27.6% (ATH $293.3100) `[CG:/coins/{id}.market_data.ath*]`
- 30d chart move (first→last point): +17.7% over 30 points `[CG:/coins/{id}/market_chart]`

## Liquidity & pools (onchain)
- Total DEX reserve: $285.00M `[CG:/onchain/networks/solana/tokens/{address}.total_reserve_in_usd]`
- Pool SOL / USDC (raydium): reserve $142.00M, 24h vol $180.00M `[CG:/onchain/networks/solana/tokens/{address}/pools]`
- Pool SOL / USDT (orca): reserve $96.00M, 24h vol $120.00M `[CG:/onchain/networks/solana/tokens/{address}/pools]`

## Solana on-chain security (RPC, read-only)
- Mint authority: revoked / none `[SOL:getAccountInfo.parsed.info.mintAuthority]`
- Freeze authority: revoked / none `[SOL:getAccountInfo.parsed.info.freezeAuthority]`
- Decimals: 9 · Supply (base units): 598000000000000000 `[SOL:getAccountInfo]`
- Top-10 holder concentration: 17.6% of supply `[SOL:getTokenLargestAccounts]`
- Top holders (%): 4.2%, 3.1%, 2.4%, 1.8%, 1.5%, 1.2%, 1.0%, 0.9%, 0.8%, 0.7% `[SOL:getTokenLargestAccounts]`

## Same-category comparables
| Token | Price | Market cap | 30d |
|---|---:|---:|---:|
| Ethereum (ETH) | $3,400.0000 | $410.00B | -2.1% |
| Cardano (ADA) | $0.9800 | $34.50B | +3.4% |
`[CG:/coins/markets?category=...]`

## Sources & method
- CoinGecko REST v3: `/coins/{id}`, `/coins/{id}/market_chart`, `/coins/markets`, `/onchain/networks/solana/tokens/{address}`, `/onchain/networks/solana/tokens/{address}/pools`.
- Solana RPC (read-only, keyless): `getAccountInfo`, `getTokenLargestAccounts`. No transactions are ever signed or sent.
- Risk score: deterministic rules in `src/dd_agent/risk.py` — re-derive it from the table above.
- Data attribution: CoinGecko API. This memo is research tooling, not financial advice.
