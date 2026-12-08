from dd_agent.risk import score_token, volatility_from_prices

SAFE = dict(liquidity_usd=50_000_000, market_cap_usd=5_000_000_000, volume_24h_usd=500_000_000,
            top10_holder_pct=15.0, mint_authority_live=False, freeze_authority_live=False,
            drawdown_from_ath_pct=-20.0, volatility_30d_pct=30.0)
DANGER = dict(liquidity_usd=4_200, market_cap_usd=180_000, volume_24h_usd=2_100,
              top10_holder_pct=86.4, mint_authority_live=True, freeze_authority_live=True,
              drawdown_from_ath_pct=-98.0, volatility_30d_pct=150.0)


def test_safe_token_scores_low():
    r = score_token(**SAFE)
    assert r.score < 25 and r.band == "LOW" and r.flags == []


def test_dangerous_token_scores_critical_with_flags():
    r = score_token(**DANGER)
    assert r.score >= 75 and r.band == "CRITICAL"
    assert any("Mint authority LIVE" in f for f in r.flags)
    assert any("80%" in f for f in r.flags)


def test_score_is_capped_and_breakdown_sums():
    r = score_token(**DANGER)
    assert r.score <= 100
    assert sum(p for _, p, _ in r.breakdown) >= r.score  # cap may trim, never invent


def test_live_mint_authority_alone_adds_points():
    base = score_token(**SAFE).score
    live = score_token(**{**SAFE, "mint_authority_live": True}).score
    assert live == base + 15


def test_volatility_from_prices():
    assert volatility_from_prices([[0, 100], [1, 200]]) == 100.0
    assert volatility_from_prices([[0, 100]]) == 0.0
    assert volatility_from_prices([]) == 0.0
