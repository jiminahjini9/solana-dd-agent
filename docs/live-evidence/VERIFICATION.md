# Live memo verification (8 Dec 2026)

Each live memo was generated with `--evidence-dir`, which saves the raw
CoinGecko endpoint responses used for that run (JSON, one file per call,
under `bonk/` and `sol/`). A verification script then re-derived the
memo's figures from those saved responses and string-matched them
against the memo text:

- BONK (`examples/live-bonk.md`, Risk 9/100 LOW): price, market cap,
  DEX liquidity, ATH drawdown, 30d chart move, 30d volatility and
  volume/mcap ratio all PASS.
- SOL (`examples/live-sol.md`, Risk 3/100 LOW): same seven checks PASS.

Solana RPC: `getAccountInfo` answered live for both mints (mint and
freeze authority revoked/none for BONK and wrapped SOL).
`getTokenLargestAccounts` was throttled (HTTP 429) by every keyless
public endpoint tried from this network, so holder concentration is
marked unavailable/unscored in both memos rather than estimated.
