import pytest

from src.portfolio.manager import PortfolioManager


def test_portfolio_initialization():
    pm = PortfolioManager(initial_cash=10000.0, fee_pct=0.001)
    assert pm.cash == 10000.0
    assert pm.get_position("BTCUSDT") == 0.0
    assert pm.get_total_equity({"BTCUSDT": 50000.0}) == 10000.0


def test_portfolio_buy_and_sell():
    pm = PortfolioManager(initial_cash=10000.0, fee_pct=0.001)

    # Buy 0.1 BTC at $50,000 -> notional $5,000, fee $5, total cost $5,005
    fee = pm.execute_trade("BTCUSDT", 0.1, 50000.0)
    assert fee == 5.0
    assert pm.cash == 4995.0
    assert pm.get_position("BTCUSDT") == 0.1
    # Equity at price 50,000: 4995 + 0.1 * 50000 = 9995
    assert pm.get_total_equity({"BTCUSDT": 50000.0}) == 9995.0

    # Sell 0.1 BTC at $60,000 -> notional $6,000, fee $6, proceeds $5,994
    fee = pm.execute_trade("BTCUSDT", -0.1, 60000.0)
    assert fee == 6.0
    # Cash: 4995 + 5994 = 10989
    assert pm.cash == 10989.0
    assert pm.get_position("BTCUSDT") == 0.0
    assert pm.get_total_equity({"BTCUSDT": 60000.0}) == 10989.0


def test_portfolio_insufficient_cash_or_position():
    pm = PortfolioManager(initial_cash=1000.0, fee_pct=0.001)
    with pytest.raises(ValueError):
        pm.execute_trade("BTCUSDT", 1.0, 50000.0)  # Needs $50k+

    with pytest.raises(ValueError):
        pm.execute_trade("BTCUSDT", -1.0, 50000.0)  # No position to sell
