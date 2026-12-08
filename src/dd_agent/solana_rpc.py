"""Solana read-only RPC client (keyless public endpoint). This is the Solana core:
mint authority / freeze authority / supply / holder concentration come straight
from chain, not from a price API. Read-only only — never signs, never sends txs.

RPC methods used:
  getAccountInfo (jsonParsed)      -> mint authority, freeze authority, decimals, supply
  getTokenLargestAccounts          -> top-20 holder balances -> concentration %
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

from .fixtures import FIXTURES, MINT_TO_ID

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"
# Keyless public fallbacks: the primary endpoint rate-limits (HTTP 429)
# under bursty use, so read-only calls fail over instead of failing the memo.
FALLBACK_RPCS = [
    "https://api.mainnet-beta.solana.com",
    "https://solana-rpc.publicnode.com",
    "https://solana.api.onfinality.io/public",
]


class SolanaRPC:
    def __init__(self, url: str | None = None, mock: bool = False):
        env_url = os.environ.get("SOLANA_RPC_URL")
        self.urls = [url] if url else ([env_url] if env_url else list(FALLBACK_RPCS))
        self.url = self.urls[0]
        self.mock = mock
        self.calls: list[str] = []
        self.endpoint_used: str | None = None

    def _rpc(self, method: str, params: list) -> dict:
        self.calls.append(method)
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        last_exc: Exception | None = None
        for url in self.urls:
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=20) as resp:
                    data = json.loads(resp.read().decode())
            except Exception as exc:  # 429 / timeout / DNS -> try next public endpoint
                last_exc = exc
                continue
            if "error" in data:
                raise RuntimeError(f"Solana RPC {method} error: {data['error']}")
            self.endpoint_used = url
            return data["result"]
        raise RuntimeError(f"Solana RPC {method} failed on all endpoints: {last_exc}")

    def mint_info(self, mint: str, coin_id: str | None = None) -> dict:
        """Return {mint, mint_authority, freeze_authority, decimals, supply,
        top_holders_pct}. If only getTokenLargestAccounts fails (public RPCs
        throttle that method hard), authority data is still returned with
        holders_unavailable set — partial truth beats no truth."""
        if self.mock:
            return dict(FIXTURES[coin_id or MINT_TO_ID[mint]]["solana_mint"])
        info = self._rpc("getAccountInfo", [mint, {"encoding": "jsonParsed"}])
        parsed = info["value"]["data"]["parsed"]["info"]
        supply = int(parsed["supply"])
        result = {
            "mint": mint,
            "mint_authority": parsed.get("mintAuthority"),
            "freeze_authority": parsed.get("freezeAuthority"),
            "decimals": parsed.get("decimals"),
            "supply": parsed.get("supply"),
            "top_holders_pct": [],
        }
        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                largest = self._rpc("getTokenLargestAccounts", [mint])
                result["top_holders_pct"] = [
                    round(int(a["amount"]) / supply * 100, 2)
                    for a in largest["value"][:10]] if supply else []
                return result
            except Exception as exc:
                last_exc = exc
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
        result["holders_unavailable"] = str(last_exc)
        return result
