"""CoinGecko REST client — mock (fixture) mode + live mode.

Live transports (first available wins):
  1. Connector helper: a local script that performs authenticated GETs and
     prints JSON (used when COINGECKO_HELPER points at it, or when the
     default Muse connector helper exists on this machine). The API key
     never enters this process — the helper handles auth.
  2. Env-key HTTP: set COINGECKO_API_KEY. Analyst/Pro keys use the pro-api
     host + x-cg-pro-api-key header; Demo keys use api.coingecko.com +
     x-cg-demo-api-key (set COINGECKO_PLAN=demo).

No key and no helper -> mock mode automatically (fixture data), so the
agent works today; the mock path is deterministic for judges/tests.

Endpoints used (CoinGecko API v3):
  GET /search?query=                                  resolve ticker -> coin id
  GET /coins/{id}                                     metadata + market_data + categories
  GET /coins/{id}/market_chart?vs_currency=usd&days=30  price history
  GET /coins/categories/list                          category name -> category id
  GET /coins/markets?category=...                     same-category comparables
  GET /onchain/networks/solana/tokens/{address}       onchain token (liquidity, volume)
  GET /onchain/networks/solana/tokens/{address}/pools top DEX pools
  GET /coins/solana/contract/{address}                mint -> listed coin (when listed)
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

from .fixtures import FIXTURES, MINT_TO_ID, TICKER_TO_ID

DEFAULT_HELPER = os.path.expanduser(
    "~/workspace/custom-connectors/custom.coingecko/bin/coingecko.py")


class CoinGeckoError(RuntimeError):
    pass


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None, plan: str | None = None,
                 mock: bool | None = None, helper: str | None = None,
                 evidence_dir: str | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.plan = (plan or os.environ.get("COINGECKO_PLAN", "pro")).lower()
        env_helper = os.environ.get("COINGECKO_HELPER", "")
        candidate = helper if helper is not None else (env_helper or DEFAULT_HELPER)
        self.helper = candidate if candidate and os.path.isfile(candidate) else ""
        self.mock = mock if mock is not None else not (self.api_key or self.helper)
        self.base = "https://pro-api.coingecko.com/api/v3" if self.plan == "pro" else "https://api.coingecko.com/api/v3"
        self.calls: list[str] = []  # endpoint log -> memo citations
        self.evidence_dir = evidence_dir or os.environ.get("DD_EVIDENCE_DIR", "")
        self._category_ids: dict | None = None
        self.last_category: str | None = None

    @property
    def transport(self) -> str:
        if self.mock:
            return "mock/fixtures"
        return "connector helper (key held outside this process)" if self.helper else "env-key HTTPS"

    # --- transport -----------------------------------------------------
    def _get(self, path: str, params: dict | None = None) -> dict:
        self.calls.append(path)
        if self.helper:
            data = self._get_via_helper(path, params)
        elif self.api_key:
            data = self._get_via_http(path, params)
        else:
            raise CoinGeckoError(
                "Live mode needs COINGECKO_API_KEY or a connector helper "
                "(COINGECKO_HELPER); neither is available.")
        self._save_evidence(path, params, data)
        return data

    def _get_via_helper(self, path: str, params: dict | None = None) -> dict:
        query = urllib.parse.urlencode(params or {})
        try:
            proc = subprocess.run(
                [sys.executable, self.helper, path, query],
                capture_output=True, text=True, timeout=60)
        except Exception as exc:
            raise CoinGeckoError(f"CoinGecko helper GET {path} failed to run: {exc}") from exc
        try:
            data = json.loads(proc.stdout)
        except Exception as exc:
            raise CoinGeckoError(
                f"CoinGecko helper GET {path} returned non-JSON output "
                f"(exit {proc.returncode}): {proc.stdout[:200]!r} {proc.stderr[:200]!r}") from exc
        if proc.returncode != 0 or (isinstance(data, dict) and "http_error" in data):
            raise CoinGeckoError(
                f"CoinGecko GET {path} failed: HTTP {data.get('http_error')} {str(data.get('body'))[:300]}")
        return data

    def _get_via_http(self, path: str, params: dict | None = None) -> dict:
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"accept": "application/json"}
        headers["x-cg-pro-api-key" if self.plan == "pro" else "x-cg-demo-api-key"] = self.api_key
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode())
        except Exception as exc:  # network / HTTP / rate-limit -> loud, never fabricated
            raise CoinGeckoError(f"CoinGecko GET {path} failed: {exc}") from exc

    def _save_evidence(self, path: str, params: dict | None, data) -> None:
        if not self.evidence_dir:
            return
        os.makedirs(self.evidence_dir, exist_ok=True)
        slug = path.strip("/").replace("/", "_") or "root"
        digest = hashlib.sha1((path + "?" + urllib.parse.urlencode(params or {})).encode()).hexdigest()[:8]
        with open(os.path.join(self.evidence_dir, f"{slug}-{digest}.json"), "w", encoding="utf-8") as f:
            json.dump({"path": path, "params": params or {}, "response": data}, f, indent=1)

    # --- resolution ----------------------------------------------------
    def resolve(self, query: str) -> tuple[str, str]:
        """Return (coin_id, how). Accepts ticker, coin id, or Solana mint address."""
        q = query.strip()
        if self.mock:
            if q in MINT_TO_ID:
                return MINT_TO_ID[q], "mint address (fixture map)"
            if q.lower() in TICKER_TO_ID:
                return TICKER_TO_ID[q.lower()], "ticker (fixture map)"
            if q.lower() in FIXTURES:
                return q.lower(), "coin id (fixture)"
            raise CoinGeckoError(f"Unknown token in mock mode: {query!r}. Try: sol, bonk, risk, or a fixture mint.")
        # Real mode
        if len(q) >= 32 and all(c in "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz" for c in q):
            try:
                data = self._get(f"/coins/solana/contract/{q}")
                return data["id"], "Solana mint -> /coins/solana/contract/{address}"
            except CoinGeckoError:
                return q, "Solana mint (unlisted on CoinGecko; onchain endpoints used)"
        data = self._get("/search", {"query": q})
        coins = data.get("coins") or []
        if not coins:
            raise CoinGeckoError(f"No CoinGecko coin found for {query!r}")
        return coins[0]["id"], "/search top match"

    # --- data ----------------------------------------------------------
    def coin(self, coin_id: str) -> dict:
        if self.mock:
            return FIXTURES[coin_id]["coin"]
        return self._get(f"/coins/{coin_id}", {"localization": "false", "tickers": "false",
                                                "community_data": "false", "developer_data": "false"})

    def market_chart(self, coin_id: str, days: int = 30) -> dict:
        if self.mock:
            return FIXTURES[coin_id]["market_chart"]
        return self._get(f"/coins/{coin_id}/market_chart", {"vs_currency": "usd", "days": days})

    def onchain_token(self, mint: str, coin_id: str | None = None) -> dict:
        if self.mock:
            return FIXTURES[coin_id or MINT_TO_ID[mint]]["onchain_token"]
        return self._get(f"/onchain/networks/solana/tokens/{mint}")

    def token_pools(self, mint: str, coin_id: str | None = None) -> dict:
        if self.mock:
            return FIXTURES[coin_id or MINT_TO_ID[mint]]["pools"]
        return self._get(f"/onchain/networks/solana/tokens/{mint}/pools")

    def _category_id_map(self) -> dict:
        if self._category_ids is None:
            data = self._get("/coins/categories/list")
            self._category_ids = {c["name"]: c["category_id"] for c in data if isinstance(c, dict)}
        return self._category_ids

    # Thematic categories make meaningful comparables; ecosystem/portfolio/
    # index buckets (which CoinGecko lists first) do not. Rank accordingly.
    _THEMATIC = ("meme", "dog", "cat", "layer 1", "layer 2", "smart contract",
                 "defi", "gaming", "ai", "oracle", "privacy", "stablecoin",
                 "exchange", "liquid staking", "restaking", "depin", "nft")
    _DEPRIORITIZE = ("ecosystem", "portfolio", "index", "holdings", "themed")

    @classmethod
    def _rank_categories(cls, names: list) -> list:
        def rank(name: str) -> int:
            low = name.lower()
            if any(k in low for k in cls._DEPRIORITIZE):
                return 2
            if any(k in low for k in cls._THEMATIC):
                return 0
            return 1
        return sorted(names, key=rank)

    def comparables(self, coin_id: str, category=None, limit: int = 3) -> list:
        """Same-category comparables. `category` may be one name/id or a list
        of category names (as returned by /coins/{id}); names are mapped to
        category ids via /coins/categories/list, ranked thematically, and
        tried in order."""
        if self.mock:
            return FIXTURES[coin_id]["comparables"][:limit]
        names = [category] if isinstance(category, str) else list(category or [])
        if not names:
            return []
        names = self._rank_categories(names)
        id_map = self._category_id_map()
        for name in names:
            cat_id = id_map.get(name, name)
            try:
                data = self._get("/coins/markets", {"vs_currency": "usd", "category": cat_id,
                                                     "order": "market_cap_desc", "per_page": limit + 1,
                                                     "price_change_percentage": "30d"})
            except CoinGeckoError:
                continue
            rows = [c for c in data if isinstance(c, dict) and c.get("id") != coin_id][:limit] \
                if isinstance(data, list) else []
            if rows:
                self.last_category = cat_id
                return rows
        return []
