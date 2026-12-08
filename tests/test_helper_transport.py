"""Live-transport tests: connector-helper subprocess + category mapping.

The helper is faked with a tiny script that prints JSON, so no network or
real API key is involved. Also covers the RPC-unavailable scoring path.
"""
import json
import os
import stat

import pytest

from dd_agent.coingecko import CoinGeckoClient, CoinGeckoError
from dd_agent.risk import score_token


def _write_helper(tmp_path, body: str) -> str:
    path = tmp_path / "fake_helper.py"
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return str(path)


def test_helper_transport_parses_json(tmp_path):
    helper = _write_helper(tmp_path, """
import json, sys
print(json.dumps({"path": sys.argv[1], "query": sys.argv[2], "gecko_says": "ok"}))
""")
    cg = CoinGeckoClient(api_key="", mock=False, helper=helper)
    assert cg.mock is False
    assert "helper" in cg.transport
    data = cg._get("/ping", {"x": "1"})
    assert data == {"path": "/ping", "query": "x=1", "gecko_says": "ok"}


def test_helper_http_error_raises(tmp_path):
    helper = _write_helper(tmp_path, """
import json, sys
print(json.dumps({"http_error": 429, "body": "rate limited"}))
sys.exit(1)
""")
    cg = CoinGeckoClient(api_key="", mock=False, helper=helper)
    with pytest.raises(CoinGeckoError, match="429"):
        cg._get("/coins/bonk")


def test_helper_preferred_over_env_key(tmp_path):
    helper = _write_helper(tmp_path, """
import json
print(json.dumps({"via": "helper"}))
""")
    cg = CoinGeckoClient(api_key="not-a-real-key", mock=False, helper=helper)
    assert cg._get("/ping") == {"via": "helper"}


def test_no_key_no_helper_is_mock(tmp_path, monkeypatch):
    monkeypatch.setenv("COINGECKO_HELPER", str(tmp_path / "missing.py"))
    cg = CoinGeckoClient(api_key="", mock=None, helper=str(tmp_path / "missing.py"))
    assert cg.mock is True


def test_category_name_mapping(tmp_path):
    helper = _write_helper(tmp_path, """
import json, sys
path, query = sys.argv[1], sys.argv[2]
if path == "/coins/categories/list":
    print(json.dumps([{"category_id": "meme-token", "name": "Meme"}]))
elif path == "/coins/markets":
    assert "category=meme-token" in query, query
    print(json.dumps([
        {"id": "bonk", "name": "Bonk", "symbol": "bonk", "current_price": 1.0, "market_cap": 10},
        {"id": "pepe", "name": "Pepe", "symbol": "pepe", "current_price": 2.0, "market_cap": 20},
    ]))
else:
    print(json.dumps({}))
""")
    cg = CoinGeckoClient(api_key="", mock=False, helper=helper)
    rows = cg.comparables("bonk", category=["Meme"], limit=3)
    assert [r["id"] for r in rows] == ["pepe"]
    assert cg.last_category == "meme-token"


def test_unscored_rules_when_sources_fail():
    r = score_token(
        liquidity_usd=0, market_cap_usd=50_000_000, volume_24h_usd=5_000_000,
        top10_holder_pct=0, mint_authority_live=False, freeze_authority_live=False,
        drawdown_from_ath_pct=-10, volatility_30d_pct=5,
        liquidity_known=False, rpc_known=False, concentration_known=False)
    details = {rule: detail for rule, _, detail in r.breakdown}
    assert "unscored" in details["liquidity"]
    assert "unscored" in details["concentration"]
    assert "unscored" in details["mint_authority"]
    assert any("lower bound" in f for f in r.flags)


def test_evidence_dir_saves_responses(tmp_path):
    helper = _write_helper(tmp_path, """
import json
print(json.dumps({"gecko_says": "ok"}))
""")
    ev = tmp_path / "evidence"
    cg = CoinGeckoClient(api_key="", mock=False, helper=helper, evidence_dir=str(ev))
    cg._get("/ping")
    files = list(ev.glob("*.json"))
    assert len(files) == 1
    saved = json.loads(files[0].read_text(encoding="utf-8"))
    assert saved["path"] == "/ping"
    assert saved["response"] == {"gecko_says": "ok"}


def test_memo_tolerates_null_percentages():
    """Live CoinGecko payloads sometimes carry null change percentages;
    the memo must render instead of crashing (found in fresh-clone sim)."""
    from dd_agent.memo import build_memo
    from dd_agent.risk import score_token

    coin = {
        "id": "x", "name": "X", "symbol": "x", "categories": [],
        "market_data": {
            "current_price": {"usd": 1.0}, "market_cap": {"usd": 20_000_000},
            "total_volume": {"usd": 1_000_000},
            "price_change_percentage_24h": None,
            "price_change_percentage_7d": None,
            "price_change_percentage_30d": None,
            "ath_change_percentage": {"usd": None}, "ath": {"usd": None},
        },
    }
    risk = score_token(liquidity_usd=20_000_000, market_cap_usd=20_000_000,
                       volume_24h_usd=1_000_000, top10_holder_pct=10,
                       mint_authority_live=False, freeze_authority_live=False,
                       drawdown_from_ath_pct=0, volatility_30d_pct=0)
    memo = build_memo(query="x", resolved_via="test", coin=coin,
                      chart={"prices": [[1, 1.0], [2, 1.1]]}, onchain={}, pools={},
                      mint_info={"mint": "M", "top_holders_pct": [10.0]},
                      comparables=[{"name": "Y", "symbol": "y", "current_price": 1,
                                    "market_cap": 5, "price_change_percentage_30d_in_currency": None}],
                      risk=risk, mock=False)
    assert "Due-Diligence Memo" in memo
    assert "+0.0%" in memo
