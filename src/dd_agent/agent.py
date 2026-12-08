"""Agent pipeline: resolve -> gather (CoinGecko + Solana RPC) -> score -> memo.
Runs autonomously end-to-end from a single input; fails loudly on core data,
and marks optional sections unavailable (never invents numbers) when an
endpoint or the RPC is unreachable.
"""
from __future__ import annotations

from .coingecko import CoinGeckoClient, CoinGeckoError
from .memo import build_memo
from .risk import score_token, volatility_from_prices
from .solana_rpc import SolanaRPC

WSOL_MINT = "So11111111111111111111111111111111111111112"


class DueDiligenceAgent:
    def __init__(self, cg: CoinGeckoClient | None = None, sol: SolanaRPC | None = None):
        self.cg = cg or CoinGeckoClient()
        self.sol = sol or SolanaRPC(mock=self.cg.mock)

    def run(self, query: str) -> str:
        coin_id, how = self.cg.resolve(query)
        coin = self.cg.coin(coin_id)
        chart = self.cg.market_chart(coin_id, days=30)
        notes: list[str] = []
        failures: list[str] = []

        # Solana mint: from CoinGecko platforms (real) or fixture (mock)
        mint = (coin.get("platforms") or {}).get("solana") or None
        if self.cg.mock:
            from .fixtures import FIXTURES
            mint = FIXTURES[coin_id]["solana_mint"]["mint"]
        elif not mint and coin_id == "solana":
            mint = WSOL_MINT
            notes.append("Native SOL has no SPL mint of its own; onchain/RPC checks use the "
                         "wrapped-SOL mint (So111...1112), the canonical SPL representation of SOL. "
                         "Its largest holders are program/vault accounts, so holder concentration "
                         "for SOL is not comparable to a normal token's.")
        if not mint:
            raise ValueError(f"No Solana mint found for {coin_id!r} — this agent covers Solana tokens.")

        try:
            onchain = self.cg.onchain_token(mint, coin_id)
            liquidity_known = True
        except CoinGeckoError as exc:
            onchain, liquidity_known = {}, False
            failures.append(f"CoinGecko onchain token endpoint failed: {exc}")
        try:
            pools = self.cg.token_pools(mint, coin_id)
        except CoinGeckoError as exc:
            pools = {}
            failures.append(f"CoinGecko pools endpoint failed: {exc}")
        try:
            mint_info = self.sol.mint_info(mint, coin_id)
            rpc_known = True
            concentration_known = not mint_info.get("holders_unavailable")
            if not concentration_known:
                failures.append(
                    f"Solana getTokenLargestAccounts unavailable: {mint_info['holders_unavailable']}")
        except Exception as exc:  # RPC timeout / error -> mark unavailable, never guess
            mint_info = {"mint": mint, "unavailable": True, "error": str(exc)}
            rpc_known = False
            concentration_known = False
            failures.append(f"Solana RPC unavailable: {exc}")
        cats = coin.get("categories") or []
        try:
            comparables = self.cg.comparables(coin_id, category=None if self.cg.mock else cats)
        except CoinGeckoError as exc:
            comparables = []
            failures.append(f"CoinGecko comparables failed: {exc}")

        md = coin["market_data"]
        attrs = (onchain.get("data") or {}).get("attributes") or {}
        risk = score_token(
            liquidity_usd=float(attrs.get("total_reserve_in_usd") or 0),
            market_cap_usd=float((md.get("market_cap") or {}).get("usd") or 0),
            volume_24h_usd=float((md.get("total_volume") or {}).get("usd") or 0),
            top10_holder_pct=sum(mint_info.get("top_holders_pct") or []),
            mint_authority_live=bool(mint_info.get("mint_authority")),
            freeze_authority_live=bool(mint_info.get("freeze_authority")),
            drawdown_from_ath_pct=float((md.get("ath_change_percentage") or {}).get("usd") or 0),
            volatility_30d_pct=volatility_from_prices(chart.get("prices") or []),
            liquidity_known=liquidity_known,
            rpc_known=rpc_known,
            concentration_known=concentration_known,
        )
        return build_memo(query=query, resolved_via=how, coin=coin, chart=chart, onchain=onchain,
                          pools=pools, mint_info=mint_info, comparables=comparables,
                          risk=risk, mock=self.cg.mock, notes=notes, failures=failures,
                          transport=self.cg.transport,
                          category_used=getattr(self.cg, "last_category", None))
