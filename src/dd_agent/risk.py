"""Transparent rule-based risk scoring. No black box: every point is a named
rule with a threshold, so a judge can re-derive the score from the memo.

Score 0-100, higher = riskier. Bands: <25 Low, 25-49 Moderate, 50-74 High, >=75 Critical.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RiskResult:
    score: int
    band: str
    flags: list = field(default_factory=list)      # human-readable red flags
    breakdown: list = field(default_factory=list)  # (rule, points, detail)


def _band(score: int) -> str:
    if score >= 75:
        return "CRITICAL"
    if score >= 50:
        return "HIGH"
    if score >= 25:
        return "MODERATE"
    return "LOW"


def score_token(*, liquidity_usd: float, market_cap_usd: float, volume_24h_usd: float,
                top10_holder_pct: float, mint_authority_live: bool, freeze_authority_live: bool,
                drawdown_from_ath_pct: float, volatility_30d_pct: float,
                liquidity_known: bool = True, rpc_known: bool = True,
                concentration_known: bool = True) -> RiskResult:
    """All inputs are plain numbers extracted from cited sources by the agent.

    When a data source failed (liquidity_known / rpc_known False), the
    affected rules are recorded as unscored instead of silently scoring 0 —
    the total is then a lower bound, and the memo says so."""
    r = RiskResult(score=0, band="LOW")

    def add(rule: str, points: int, detail: str, flag: str | None = None):
        r.score += points
        r.breakdown.append((rule, points, detail))
        if flag:
            r.flags.append(flag)

    # Liquidity (DEX reserve) — can you exit?
    if not liquidity_known:
        add("liquidity", 0, "DEX liquidity unavailable (CoinGecko onchain endpoint failed) — rule unscored",
            "Liquidity data unavailable — risk score is a lower bound")
    elif liquidity_usd < 10_000:
        add("liquidity", 25, f"DEX liquidity ${liquidity_usd:,.0f} < $10k", "Near-zero DEX liquidity — exit may be impossible")
    elif liquidity_usd < 100_000:
        add("liquidity", 18, f"DEX liquidity ${liquidity_usd:,.0f} < $100k", "Thin DEX liquidity (<$100k)")
    elif liquidity_usd < 1_000_000:
        add("liquidity", 10, f"DEX liquidity ${liquidity_usd:,.0f} < $1M")
    elif liquidity_usd < 10_000_000:
        add("liquidity", 4, f"DEX liquidity ${liquidity_usd:,.0f} < $10M")
    else:
        add("liquidity", 0, f"DEX liquidity ${liquidity_usd:,.0f} >= $10M")

    # Holder concentration (Solana RPC top-10)
    if not concentration_known:
        add("concentration", 0, "Holder concentration unavailable (getTokenLargestAccounts throttled) — rule unscored",
            "Holder concentration unavailable — risk score is a lower bound")
    elif top10_holder_pct >= 80:
        add("concentration", 25, f"Top-10 holders {top10_holder_pct:.1f}% >= 80%", "Top-10 wallets hold >=80% of supply")
    elif top10_holder_pct >= 50:
        add("concentration", 16, f"Top-10 holders {top10_holder_pct:.1f}% >= 50%", "Top-10 wallets hold >=50% of supply")
    elif top10_holder_pct >= 30:
        add("concentration", 8, f"Top-10 holders {top10_holder_pct:.1f}% >= 30%")
    else:
        add("concentration", 0, f"Top-10 holders {top10_holder_pct:.1f}% < 30%")

    # Security: live authorities (Solana RPC mint account)
    if not rpc_known:
        add("mint_authority", 0, "Mint authority unknown (Solana RPC failed) — rule unscored")
        add("freeze_authority", 0, "Freeze authority unknown (Solana RPC failed) — rule unscored")
    else:
        if mint_authority_live:
            add("mint_authority", 15, "Mint authority still active", "Mint authority LIVE — supply can be inflated")
        else:
            add("mint_authority", 0, "Mint authority revoked/none")
        if freeze_authority_live:
            add("freeze_authority", 10, "Freeze authority still active", "Freeze authority LIVE — accounts can be frozen")
        else:
            add("freeze_authority", 0, "Freeze authority revoked/none")

    # Market cap size
    if market_cap_usd < 1_000_000:
        add("market_cap", 10, f"Market cap ${market_cap_usd:,.0f} < $1M", "Micro-cap (<$1M)")
    elif market_cap_usd < 10_000_000:
        add("market_cap", 5, f"Market cap ${market_cap_usd:,.0f} < $10M")
    else:
        add("market_cap", 0, f"Market cap ${market_cap_usd:,.0f} >= $10M")

    # Trading activity: volume / market cap
    ratio = (volume_24h_usd / market_cap_usd) if market_cap_usd else 0.0
    if ratio < 0.005:
        add("activity", 8, f"24h volume/mcap {ratio:.3%} < 0.5%", "Near-zero trading activity")
    elif ratio < 0.02:
        add("activity", 4, f"24h volume/mcap {ratio:.3%} < 2%")
    else:
        add("activity", 0, f"24h volume/mcap {ratio:.3%} >= 2%")

    # Drawdown from ATH + 30d volatility (price history)
    dd = abs(drawdown_from_ath_pct)
    if dd >= 90:
        add("drawdown", 4, f"{dd:.1f}% below ATH >= 90%", "Down >=90% from ATH")
    elif dd >= 70:
        add("drawdown", 2, f"{dd:.1f}% below ATH >= 70%")
    else:
        add("drawdown", 0, f"{dd:.1f}% below ATH < 70%")
    if volatility_30d_pct >= 120:
        add("volatility", 3, f"30d price range {volatility_30d_pct:.0f}% >= 120%")
    elif volatility_30d_pct >= 60:
        add("volatility", 1, f"30d price range {volatility_30d_pct:.0f}% >= 60%")
    else:
        add("volatility", 0, f"30d price range {volatility_30d_pct:.0f}% < 60%")

    r.score = min(100, r.score)
    r.band = _band(r.score)
    return r


def volatility_from_prices(prices: list) -> float:
    """30d range volatility: (max-min)/min * 100 from [[ts, price], ...]."""
    vals = [p[1] for p in prices if p and p[1]]
    if len(vals) < 2:
        return 0.0
    lo = min(vals)
    return (max(vals) - lo) / lo * 100 if lo else 0.0
