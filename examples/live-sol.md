# Due-Diligence Memo — Solana (SOL)

> Generated autonomously by the Solana Token Due-Diligence Agent. Mode: **LIVE data via connector helper (key held outside this process)**. Every figure below cites its source endpoint. Data by CoinGecko (attribution: CoinGecko API) and Solana mainnet RPC (read-only). Not financial advice.

- **Query:** `sol` → resolved via /search top match `[CG:/search | /coins/solana/contract/{address}]`
- **CoinGecko ID:** `solana` `[CG:/coins/{id}]`
- **Solana mint:** `So11111111111111111111111111111111111111112` `[SOL:getAccountInfo]`
- **Categories:** Smart Contract Platform, Solana Ecosystem, Layer 1 (L1), FTX Holdings, Multicoin Capital Portfolio, Proof of Stake (PoS), Alameda Research Portfolio, Andreessen Horowitz (a16z) Portfolio, GMCI Layer 1 Index, GMCI 30 Index, Delphi Ventures Portfolio, GMCI Index, Polychain Capital Portfolio, Made in USA, Coinbase 50 Index, CoinList Launchpad `[CG:/coins/{id}.categories]`
- **Note:** Native SOL has no SPL mint of its own; onchain/RPC checks use the wrapped-SOL mint (So111...1112), the canonical SPL representation of SOL. Its largest holders are program/vault accounts, so holder concentration for SOL is not comparable to a normal token's.

## Verdict: Risk 3/100 — LOW

**Data availability:** some sources failed during this run; affected rules are unscored and the score is a lower bound:
- ⚠️ Solana getTokenLargestAccounts unavailable: Solana RPC getTokenLargestAccounts failed on all endpoints: HTTP Error 429: Too Many Requests

**Red flags:**
- ⚠️ Holder concentration unavailable — risk score is a lower bound

| Rule | Points | Evidence |
|---|---:|---|
| liquidity | +0 | DEX liquidity $16,055,095,560 >= $10M |
| concentration | +0 | Holder concentration unavailable (getTokenLargestAccounts throttled) — rule unscored |
| mint_authority | +0 | Mint authority revoked/none |
| freeze_authority | +0 | Freeze authority revoked/none |
| market_cap | +0 | Market cap $35,632,638,331 >= $10M |
| activity | +0 | 24h volume/mcap 9.102% >= 2% |
| drawdown | +2 | 79.5% below ATH >= 70% |
| volatility | +1 | 30d price range 66% >= 60% |

## Market snapshot
- Price: $60.0300 `[CG:/coins/{id}.market_data.current_price]`
- Market cap: $35.63B `[CG:/coins/{id}.market_data.market_cap]`
- 24h volume: $3.24B `[CG:/coins/{id}.market_data.total_volume]`
- Change 24h / 7d / 30d: -2.5% / -18.4% / -33.0% `[CG:/coins/{id}.market_data.price_change_percentage_*]`
- Distance from ATH: -79.5% (ATH $293.3100) `[CG:/coins/{id}.market_data.ath*]`
- 30d chart move (first→last point): -32.9% over 721 points `[CG:/coins/{id}/market_chart]`

## Liquidity & pools (onchain)
- Total DEX reserve: $16.06B `[CG:/onchain/networks/solana/tokens/{address}.total_reserve_in_usd]`
- Pool SOL / USDC (orca): reserve $14.33M, 24h vol $74.73M `[CG:/onchain/networks/solana/tokens/{address}/pools]`
- Pool SOL / USDC (meteora): reserve $3.69M, 24h vol $34.57M `[CG:/onchain/networks/solana/tokens/{address}/pools]`
- Pool SOL / USDC (raydium-clmm): reserve $5.10M, 24h vol $16.22M `[CG:/onchain/networks/solana/tokens/{address}/pools]`

## Solana on-chain security (RPC, read-only)
- Mint authority: revoked / none `[SOL:getAccountInfo.parsed.info.mintAuthority]`
- Freeze authority: revoked / none `[SOL:getAccountInfo.parsed.info.freezeAuthority]`
- Decimals: 9 · Supply (base units): 0 `[SOL:getAccountInfo]`
- Top-10 holder concentration: **unavailable** (getTokenLargestAccounts throttled by public RPC endpoints during this run — rule unscored) `[SOL:getTokenLargestAccounts]`

## Same-category comparables
Category used: `smart-contract-platform` `[CG:/coins/categories/list → /coins/markets?category=]`
| Token | Price | Market cap | 30d |
|---|---:|---:|---:|
| Bitcoin (BTC) | $47,716.0000 | $960.00B | -36.9% |
| Ethereum (ETH) | $1,452.9500 | $177.65B | -34.7% |
| BNB (BNB) | $448.1800 | $58.93B | -35.4% |
`[CG:/coins/markets?category=...]`

## Sources & method
- CoinGecko REST v3: `/coins/{id}`, `/coins/{id}/market_chart`, `/coins/categories/list`, `/coins/markets`, `/onchain/networks/solana/tokens/{address}`, `/onchain/networks/solana/tokens/{address}/pools`.
- Solana RPC (read-only, keyless): `getAccountInfo`, `getTokenLargestAccounts`. No transactions are ever signed or sent.
- Risk score: deterministic rules in `src/dd_agent/risk.py` — re-derive it from the table above.
- Data attribution: CoinGecko API. This memo is research tooling, not financial advice.
