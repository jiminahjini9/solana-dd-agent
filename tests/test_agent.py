import pytest

from dd_agent.agent import DueDiligenceAgent
from dd_agent.coingecko import CoinGeckoClient, CoinGeckoError
from dd_agent.solana_rpc import SolanaRPC


@pytest.fixture()
def agent():
    return DueDiligenceAgent(cg=CoinGeckoClient(mock=True), sol=SolanaRPC(mock=True))


def test_client_mock_resolution():
    cg = CoinGeckoClient(mock=True)
    assert cg.resolve("bonk")[0] == "bonk"
    assert cg.resolve("DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263")[0] == "bonk"
    with pytest.raises(CoinGeckoError):
        cg.resolve("not-a-token")


def test_client_mock_data_shapes():
    cg = CoinGeckoClient(mock=True)
    coin = cg.coin("solana")
    assert coin["market_data"]["current_price"]["usd"] > 0
    assert len(cg.market_chart("solana")["prices"]) == 30


def test_memo_generation_on_fixture(agent):
    memo = agent.run("bonk")
    assert "# Due-Diligence Memo — Bonk (BONK)" in memo
    assert "Risk" in memo and "/100" in memo
    # Grounding: figures cite endpoints
    assert "[CG:/coins/{id}.market_data.current_price]" in memo
    assert "[SOL:getTokenLargestAccounts]" in memo
    assert "MOCK/FIXTURE" in memo  # honesty label in mock mode
    assert "CoinGecko" in memo     # attribution


def test_memo_by_mint_address(agent):
    memo = agent.run("So11111111111111111111111111111111111111112")
    assert "Solana (SOL)" in memo


def test_risky_fixture_is_flagged_critical(agent):
    memo = agent.run("risk")
    assert "CRITICAL" in memo
    assert "Mint authority LIVE" in memo


def test_unknown_token_fails_loudly(agent):
    with pytest.raises(CoinGeckoError):
        agent.run("definitely-not-real")
