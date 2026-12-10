"""
Unit tests for advanced order types (Limit, Stop-Loss, Take-Profit) in PaperExecutionSimulator
and enforcement of RiskManager & KillSwitch constraints.
"""

import pytest

from src.execution.simulator import PaperExecutionSimulator
from src.portfolio.manager import PortfolioManager
from src.risk.kill_switch import KillSwitch, KillSwitchActiveError
from src.risk.manager import RiskManager


def test_limit_order_immediate_execution():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    # Buy Limit order where current market price (49000) <= limit_price (50000) -> executes immediately
    trade = simulator.execute_order(
        "BTCUSDT",
        "BUY",
        quantity=0.1,
        price=49000.0,
        order_type="LIMIT",
        limit_price=50000.0,
    )
    assert trade["status"] == "FILLED"
    assert trade["price"] == 50000.0
    assert portfolio.get_position("BTCUSDT") == 0.1


def test_limit_order_pending_and_triggered():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    # Buy Limit order at 48000 when market price is 50000 -> queues as PENDING
    order = simulator.execute_order(
        "BTCUSDT",
        "BUY",
        quantity=0.1,
        price=50000.0,
        order_type="LIMIT",
        limit_price=48000.0,
    )
    assert order["status"] == "PENDING"
    assert len(simulator.pending_orders) == 1
    assert portfolio.get_position("BTCUSDT") == 0.0

    # Price update to 51000 does not trigger Buy Limit at 48000
    trades = simulator.process_price_update("BTCUSDT", 51000.0)
    assert len(trades) == 0
    assert len(simulator.pending_orders) == 1

    # Price drop to 47500 triggers Buy Limit at 48000
    trades = simulator.process_price_update("BTCUSDT", 47500.0)
    assert len(trades) == 1
    assert trades[0]["status"] == "FILLED"
    assert trades[0]["price"] == 48000.0
    assert portfolio.get_position("BTCUSDT") == 0.1
    assert len(simulator.pending_orders) == 0


def test_stop_loss_order_pending_and_triggered():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    # First open a long position
    simulator.execute_order("BTCUSDT", "BUY", quantity=0.1, price=50000.0)

    # Place Stop-Loss Sell order at 45000 when price is 50000 -> PENDING
    order = simulator.execute_order(
        "BTCUSDT",
        "SELL",
        quantity=0.1,
        price=50000.0,
        order_type="STOP_LOSS",
        stop_loss_price=45000.0,
    )
    assert order["status"] == "PENDING"

    # Price drops to 44000 -> triggers Stop Loss
    trades = simulator.process_price_update("BTCUSDT", 44000.0)
    assert len(trades) == 1
    assert trades[0]["status"] == "FILLED"
    assert trades[0]["price"] == 45000.0
    assert portfolio.get_position("BTCUSDT") == 0.0


def test_take_profit_order_pending_and_triggered():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    # First open a long position
    simulator.execute_order("BTCUSDT", "BUY", quantity=0.1, price=50000.0)

    # Place Take-Profit Sell order at 55000 when price is 50000 -> PENDING
    order = simulator.execute_order(
        "BTCUSDT",
        "SELL",
        quantity=0.1,
        price=50000.0,
        order_type="TAKE_PROFIT",
        take_profit_price=55000.0,
    )
    assert order["status"] == "PENDING"

    # Price rises to 56000 -> triggers Take Profit
    trades = simulator.process_price_update("BTCUSDT", 56000.0)
    assert len(trades) == 1
    assert trades[0]["status"] == "FILLED"
    assert trades[0]["price"] == 55000.0
    assert portfolio.get_position("BTCUSDT") == 0.0


def test_advanced_orders_risk_and_kill_switch():
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    risk_manager.halted = True
    simulator = PaperExecutionSimulator(portfolio, risk_manager)

    # Limit order blocked when risk manager is halted
    with pytest.raises(RuntimeError):
        simulator.execute_order(
            "BTCUSDT",
            "BUY",
            quantity=0.1,
            price=49000.0,
            order_type="LIMIT",
            limit_price=50000.0,
        )


def test_advanced_orders_kill_switch_active(tmp_path):
    kill_file = tmp_path / "KILL"
    kill_file.write_text("HALT")
    portfolio = PortfolioManager(initial_cash=10000.0, fee_pct=0.002)
    risk_manager = RiskManager(starting_equity=10000.0)
    simulator = PaperExecutionSimulator(portfolio, risk_manager)
    simulator.kill_switch = KillSwitch(kill_file_path=kill_file)

    with pytest.raises(KillSwitchActiveError):
        simulator.execute_order(
            "BTCUSDT",
            "BUY",
            quantity=0.1,
            price=49000.0,
            order_type="LIMIT",
            limit_price=50000.0,
        )
