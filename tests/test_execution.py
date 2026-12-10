import pytest

from src.execution.simulator import PaperExecutionSimulator
from src.portfolio.manager import PortfolioManager
from src.risk.manager import RiskManager


def test_paper_execution_simulator():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0, fee_pct=0.002)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    # Execute buy order with risk-based sizing adjustment (0.5% risk restricts notional)
    trade = simulator.execute_order(
        "BTCUSDT", "BUY", 0.1, 50000.0, stop_loss_price=48000.0
    )
    assert trade["symbol"] == "BTCUSDT"
    assert trade["side"] == "BUY"
    assert trade["quantity"] == 0.02  # Adjusted by RiskManager 0.5% risk rule
    assert portfolio.get_position("BTCUSDT") == 0.02
    assert len(simulator.trade_history) == 1

    # Execute valid sell order to close position
    trade_sell = simulator.execute_order("BTCUSDT", "SELL", 0.02, 52000.0)
    assert trade_sell["side"] == "SELL"
    assert portfolio.get_position("BTCUSDT") == 0.0


def test_paper_execution_blocked_by_risk():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    risk_manager.halted = True  # Trigger hard halt
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    with pytest.raises(RuntimeError):
        simulator.execute_order("BTCUSDT", "BUY", 0.1, 50000.0, 48000.0)
