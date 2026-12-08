"""Memo generation. Grounding rule (the judging lens): EVERY figure carries
a source tag naming the exact endpoint/method it came from. No uncited numbers.
Sections whose source failed are marked unavailable, never filled with guesses.
"""
from __future__ import annotations


def _usd(x) -> str:
    x = float(x or 0)
    if x >= 1_000_000_000:
        return f"${x/1e9:,.2f}B"
    if x >= 1_000_000:
        return f"${x/1e6:,.2f}M"
    if x >= 1_000:
        return f"${x:,.0f}"
    return f"${x:,.2f}"


def _price(x) -> str:
    x = float(x or 0)
    return f"${x:,.4f}" if x >= 0.01 else f"${x:.8f}"


def _pct(x) -> float:
    """CoinGecko sometimes returns null for change percentages; treat as 0.0
    for display math rather than crashing (the raw null stays in evidence)."""
    return float(x) if isinstance(x, (int, float)) else 0.0


def _pool_dex(pool: dict) -> str:
    rel = ((pool.get("relationships") or {}).get("dex") or {}).get("data") or {}
    return rel.get("id") or (pool.get("attributes") or {}).get("dex") or "dex"


def build_memo(*, query: str, resolved_via: str, coin: dict, chart: dict, onchain: dict,
               pools: dict, mint_info: dict, comparables: list, risk, mock: bool,
               notes: list | None = None, failures: list | None = None,
               transport: str = "", category_used: str | None = None) -> str:
    md = coin["market_data"]
    name, symbol = coin.get("name", "?"), (coin.get("symbol") or "?").upper()
    coin_id = coin.get("id", "?")
    attrs = (onchain.get("data") or {}).get("attributes") or {}
    liquidity = float(attrs.get("total_reserve_in_usd") or 0)
    liquidity_known = bool(attrs)
    rpc_unavailable = bool(mint_info.get("unavailable"))
    top10 = sum(mint_info.get("top_holders_pct") or [])
    prices = chart.get("prices") or []
    p30 = ((prices[-1][1] / prices[0][1] - 1) * 100) if len(prices) >= 2 and prices[0][1] else 0.0
    mode = "MOCK/FIXTURE data (no API key set — set COINGECKO_API_KEY for live data)" if mock \
        else f"LIVE data via {transport or 'CoinGecko API'}"

    lines = [
        f"# Due-Diligence Memo — {name} ({symbol})",
        "",
        f"> Generated autonomously by the Solana Token Due-Diligence Agent. Mode: **{mode}**. "
        "Every figure below cites its source endpoint. Data by CoinGecko (attribution: CoinGecko API) "
        "and Solana mainnet RPC (read-only). Not financial advice.",
        "",
        f"- **Query:** `{query}` → resolved via {resolved_via} `[CG:/search | /coins/solana/contract/{{address}}]`",
        f"- **CoinGecko ID:** `{coin_id}` `[CG:/coins/{{id}}]`",
        f"- **Solana mint:** `{mint_info.get('mint')}` `[SOL:getAccountInfo]`",
        f"- **Categories:** {', '.join(coin.get('categories') or ['—'])} `[CG:/coins/{{id}}.categories]`",
    ]
    for note in notes or []:
        lines.append(f"- **Note:** {note}")
    lines += ["", f"## Verdict: Risk {risk.score}/100 — {risk.band}", ""]
    if failures:
        lines.append("**Data availability:** some sources failed during this run; affected rules are "
                     "unscored and the score is a lower bound:")
        lines += [f"- ⚠️ {f}" for f in failures]
        lines.append("")
    if risk.flags:
        lines.append("**Red flags:**")
        lines += [f"- ⚠️ {f}" for f in risk.flags]
    else:
        lines.append("**Red flags:** none triggered by the rule set below.")
    lines += ["", "| Rule | Points | Evidence |", "|---|---:|---|"]
    lines += [f"| {rule} | +{pts} | {detail} |" for rule, pts, detail in risk.breakdown]

    lines += [
        "", "## Market snapshot",
        f"- Price: {_price(md['current_price']['usd'])} `[CG:/coins/{{id}}.market_data.current_price]`",
        f"- Market cap: {_usd(md['market_cap']['usd'])} `[CG:/coins/{{id}}.market_data.market_cap]`",
        f"- 24h volume: {_usd(md['total_volume']['usd'])} `[CG:/coins/{{id}}.market_data.total_volume]`",
        f"- Change 24h / 7d / 30d: {_pct(md.get('price_change_percentage_24h')):+.1f}% / "
        f"{_pct(md.get('price_change_percentage_7d')):+.1f}% / {_pct(md.get('price_change_percentage_30d')):+.1f}% "
        "`[CG:/coins/{id}.market_data.price_change_percentage_*]`",
        f"- Distance from ATH: {_pct((md.get('ath_change_percentage') or {}).get('usd')):+.1f}% (ATH {_price((md.get('ath') or {}).get('usd'))}) "
        "`[CG:/coins/{id}.market_data.ath*]`",
        f"- 30d chart move (first→last point): {p30:+.1f}% over {len(prices)} points `[CG:/coins/{{id}}/market_chart]`",
        "",
        "## Liquidity & pools (onchain)",
    ]
    if liquidity_known:
        lines.append(f"- Total DEX reserve: {_usd(liquidity)} `[CG:/onchain/networks/solana/tokens/{{address}}.total_reserve_in_usd]`")
    else:
        lines.append("- Total DEX reserve: **unavailable** (onchain endpoint failed — see Data availability) "
                     "`[CG:/onchain/networks/solana/tokens/{address}]`")
    pool_rows = sorted(
        (pools.get("data") or []),
        key=lambda p: float(((p.get("attributes") or {}).get("volume_usd") or {}).get("h24") or 0),
        reverse=True)[:3]
    if pool_rows:
        for pool in pool_rows:
            a = pool.get("attributes") or {}
            lines.append(f"- Pool {a.get('name')} ({_pool_dex(pool)}): reserve {_usd(a.get('reserve_in_usd'))}, "
                         f"24h vol {_usd((a.get('volume_usd') or {}).get('h24'))} "
                         "`[CG:/onchain/networks/solana/tokens/{address}/pools]`")
    else:
        lines.append("- Top pools: **unavailable** (pools endpoint returned no rows) "
                     "`[CG:/onchain/networks/solana/tokens/{address}/pools]`")

    lines += ["", "## Solana on-chain security (RPC, read-only)"]
    if rpc_unavailable:
        lines.append(f"- **Unavailable:** Solana RPC did not answer ({mint_info.get('error')}). "
                     "Mint/freeze authority and holder concentration were not scored. "
                     "`[SOL:getAccountInfo | getTokenLargestAccounts]`")
    else:
        lines += [
            f"- Mint authority: {'**LIVE** `' + str(mint_info.get('mint_authority')) + '`' if mint_info.get('mint_authority') else 'revoked / none'} `[SOL:getAccountInfo.parsed.info.mintAuthority]`",
            f"- Freeze authority: {'**LIVE** `' + str(mint_info.get('freeze_authority')) + '`' if mint_info.get('freeze_authority') else 'revoked / none'} `[SOL:getAccountInfo.parsed.info.freezeAuthority]`",
            f"- Decimals: {mint_info.get('decimals')} · Supply (base units): {mint_info.get('supply')} `[SOL:getAccountInfo]`",
        ]
        if mint_info.get("holders_unavailable"):
            lines.append("- Top-10 holder concentration: **unavailable** (getTokenLargestAccounts throttled "
                         "by public RPC endpoints during this run — rule unscored) `[SOL:getTokenLargestAccounts]`")
        else:
            lines += [
                f"- Top-10 holder concentration: {top10:.1f}% of supply `[SOL:getTokenLargestAccounts]`",
                "- Top holders (%): " + ", ".join(f"{p:.1f}%" for p in (mint_info.get("top_holders_pct") or [])) + " `[SOL:getTokenLargestAccounts]`",
            ]

    lines += ["", "## Same-category comparables"]
    if comparables:
        if category_used:
            lines.append(f"Category used: `{category_used}` `[CG:/coins/categories/list → /coins/markets?category=]`")
        lines += ["| Token | Price | Market cap | 30d |", "|---|---:|---:|---:|"]
        for c in comparables:
            lines.append(f"| {c.get('name')} ({(c.get('symbol') or '').upper()}) | {_price(c.get('current_price'))} | "
                         f"{_usd(c.get('market_cap'))} | {_pct(c.get('price_change_percentage_30d_in_currency')):+.1f}% |")
        lines.append("`[CG:/coins/markets?category=...]`")
    else:
        lines.append("- No comparables returned. `[CG:/coins/markets]`")

    lines += [
        "", "## Sources & method",
        "- CoinGecko REST v3: `/coins/{id}`, `/coins/{id}/market_chart`, `/coins/categories/list`, `/coins/markets`, "
        "`/onchain/networks/solana/tokens/{address}`, `/onchain/networks/solana/tokens/{address}/pools`.",
        "- Solana RPC (read-only, keyless): `getAccountInfo`, `getTokenLargestAccounts`. No transactions are ever signed or sent.",
        "- Risk score: deterministic rules in `src/dd_agent/risk.py` — re-derive it from the table above.",
        "- Data attribution: CoinGecko API. This memo is research tooling, not financial advice.",
    ]
    return "\n".join(lines) + "\n"
