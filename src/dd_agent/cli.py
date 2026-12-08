"""CLI: python -m dd_agent <ticker|mint> [--out memo.md] [--live]

Examples:
  python -m dd_agent bonk                 # mock mode (no key needed)
  python -m dd_agent DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
  COINGECKO_API_KEY=... python -m dd_agent sol --live --out sol-memo.md
"""
from __future__ import annotations

import argparse
import sys

from .agent import DueDiligenceAgent
from .coingecko import CoinGeckoClient, CoinGeckoError


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="dd-agent", description="Solana Token Due-Diligence Agent (CoinGecko + Solana RPC)")
    p.add_argument("query", help="Ticker (e.g. bonk), CoinGecko id, or Solana mint address")
    p.add_argument("--out", help="Write memo to this file instead of stdout")
    p.add_argument("--live", action="store_true",
                   help="Force live mode (CoinGecko key via COINGECKO_API_KEY or connector helper)")
    p.add_argument("--mock", action="store_true", help="Force fixture/mock mode")
    p.add_argument("--evidence-dir", help="Save raw CoinGecko endpoint responses (JSON) to this directory")
    args = p.parse_args(argv)
    cg = CoinGeckoClient(mock=True if args.mock else (False if args.live else None),
                         evidence_dir=args.evidence_dir)
    try:
        memo = DueDiligenceAgent(cg=cg).run(args.query)
    except (CoinGeckoError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(memo)
        print(f"Memo written to {args.out} ({'mock' if cg.mock else 'live'} mode)")
    else:
        print(memo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
