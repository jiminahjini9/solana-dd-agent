"""Fixture data for mock/keyless mode. Shapes mirror real CoinGecko + Solana RPC responses.

Values are illustrative snapshots (labelled FIXTURE in every memo) so the agent
runs end-to-end today with no API key. Real mode replaces these via env key.
"""

FIXTURES = {
    "solana": {
        "coin": {
            "id": "solana", "symbol": "sol", "name": "Solana",
            "categories": ["Layer 1 (L1)", "Smart Contract Platform"],
            "market_data": {
                "current_price": {"usd": 212.40},
                "market_cap": {"usd": 108_500_000_000},
                "total_volume": {"usd": 3_900_000_000},
                "price_change_percentage_24h": 2.4,
                "price_change_percentage_7d": 6.1,
                "price_change_percentage_30d": -4.2,
                "ath": {"usd": 293.31}, "ath_change_percentage": {"usd": -27.6},
                "circulating_supply": 510_800_000, "total_supply": 598_000_000,
            },
        },
        "market_chart": {"prices": [[1733000000000 + i * 86400000, 180 + i * 1.1] for i in range(30)]},
        "onchain_token": {
            "data": {"attributes": {
                "name": "Wrapped SOL", "symbol": "SOL", "decimals": 9,
                "total_reserve_in_usd": "285000000", "volume_usd": {"h24": "410000000"},
                "market_cap_usd": "108500000000",
            }},
        },
        "pools": {"data": [
            {"attributes": {"name": "SOL / USDC", "reserve_in_usd": "142000000",
                            "volume_usd": {"h24": "180000000"}, "dex": "raydium"}},
            {"attributes": {"name": "SOL / USDT", "reserve_in_usd": "96000000",
                            "volume_usd": {"h24": "120000000"}, "dex": "orca"}},
        ]},
        "comparables": [
            {"id": "ethereum", "symbol": "eth", "name": "Ethereum", "current_price": 3400.0,
             "market_cap": 410_000_000_000, "price_change_percentage_30d_in_currency": -2.1},
            {"id": "cardano", "symbol": "ada", "name": "Cardano", "current_price": 0.98,
             "market_cap": 34_500_000_000, "price_change_percentage_30d_in_currency": 3.4},
        ],
        "solana_mint": {
            "mint": "So11111111111111111111111111111111111111112",
            "mint_authority": None, "freeze_authority": None, "decimals": 9,
            "supply": "598000000000000000",
            "top_holders_pct": [4.2, 3.1, 2.4, 1.8, 1.5, 1.2, 1.0, 0.9, 0.8, 0.7],
        },
    },
    "bonk": {
        "coin": {
            "id": "bonk", "symbol": "bonk", "name": "Bonk",
            "categories": ["Meme", "Solana Ecosystem"],
            "market_data": {
                "current_price": {"usd": 0.0000312},
                "market_cap": {"usd": 2_450_000_000},
                "total_volume": {"usd": 310_000_000},
                "price_change_percentage_24h": -5.8,
                "price_change_percentage_7d": -12.3,
                "price_change_percentage_30d": 18.9,
                "ath": {"usd": 0.000059}, "ath_change_percentage": {"usd": -47.1},
                "circulating_supply": 78_500_000_000_000, "total_supply": 88_000_000_000_000,
            },
        },
        "market_chart": {"prices": [[1733000000000 + i * 86400000, 0.000025 + i * 0.0000002] for i in range(30)]},
        "onchain_token": {
            "data": {"attributes": {
                "name": "Bonk", "symbol": "BONK", "decimals": 5,
                "total_reserve_in_usd": "18500000", "volume_usd": {"h24": "95000000"},
                "market_cap_usd": "2450000000",
            }},
        },
        "pools": {"data": [
            {"attributes": {"name": "BONK / SOL", "reserve_in_usd": "11200000",
                            "volume_usd": {"h24": "61000000"}, "dex": "raydium"}},
            {"attributes": {"name": "BONK / USDC", "reserve_in_usd": "4800000",
                            "volume_usd": {"h24": "24000000"}, "dex": "orca"}},
        ]},
        "comparables": [
            {"id": "dogwifcoin", "symbol": "wif", "name": "dogwifhat", "current_price": 2.41,
             "market_cap": 2_400_000_000, "price_change_percentage_30d_in_currency": 9.2},
            {"id": "popcat", "symbol": "popcat", "name": "Popcat", "current_price": 1.18,
             "market_cap": 1_150_000_000, "price_change_percentage_30d_in_currency": -6.7},
        ],
        "solana_mint": {
            "mint": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
            "mint_authority": None, "freeze_authority": None, "decimals": 5,
            "supply": "88000000000000000",
            "top_holders_pct": [8.9, 5.4, 4.1, 3.2, 2.6, 2.0, 1.7, 1.4, 1.2, 1.0],
        },
    },
    # Deliberately risky synthetic token: proves the scorer flags danger.
    "risky-example": {
        "coin": {
            "id": "risky-example", "symbol": "risk", "name": "Risky Example (synthetic)",
            "categories": ["Meme"],
            "market_data": {
                "current_price": {"usd": 0.00042},
                "market_cap": {"usd": 180_000},
                "total_volume": {"usd": 2_100},
                "price_change_percentage_24h": -38.0,
                "price_change_percentage_7d": -71.0,
                "price_change_percentage_30d": -92.0,
                "ath": {"usd": 0.021}, "ath_change_percentage": {"usd": -98.0},
                "circulating_supply": 428_000_000, "total_supply": 1_000_000_000,
            },
        },
        "market_chart": {"prices": [[1733000000000 + i * 86400000, 0.005 * (0.92 ** i)] for i in range(30)]},
        "onchain_token": {
            "data": {"attributes": {
                "name": "Risky Example", "symbol": "RISK", "decimals": 6,
                "total_reserve_in_usd": "4200", "volume_usd": {"h24": "2100"},
                "market_cap_usd": "180000",
            }},
        },
        "pools": {"data": [
            {"attributes": {"name": "RISK / SOL", "reserve_in_usd": "4200",
                            "volume_usd": {"h24": "2100"}, "dex": "raydium"}},
        ]},
        "comparables": [
            {"id": "bonk", "symbol": "bonk", "name": "Bonk", "current_price": 0.0000312,
             "market_cap": 2_450_000_000, "price_change_percentage_30d_in_currency": 18.9},
        ],
        "solana_mint": {
            "mint": "RISK111111111111111111111111111111111111111",
            "mint_authority": "RISK111111111111111111111111111111111111111",
            "freeze_authority": "RISK111111111111111111111111111111111111111",
            "decimals": 6, "supply": "1000000000000000",
            "top_holders_pct": [62.0, 11.0, 6.0, 3.0, 2.0, 1.0, 0.5, 0.4, 0.3, 0.2],
        },
    },
}

# ticker -> coin id, mint -> coin id (mock resolution table; real mode uses /search + contract lookup)
TICKER_TO_ID = {"sol": "solana", "bonk": "bonk", "risk": "risky-example"}
MINT_TO_ID = {v["solana_mint"]["mint"]: k for k, v in FIXTURES.items()}
