"""
Unit tests for institutional performance analytics and metrics module (src/analysis/metrics.py).
"""

import pandas as pd
import pytest

from src.analysis.metrics import (
    calculate_performance_metrics,
    calculate_returns_metrics,
    calculate_trade_metrics,
)


def test_empty_metrics():
    empty_eq = pd.DataFrame(columns=["timestamp", "equity"])
    empty_trades = pd.DataFrame(columns=["timestamp", "action", "price", "units"])

    metrics = calculate_performance_metrics(empty_eq, empty_trades)
    assert metrics["total_return_pct"] == 0.0
    assert metrics["sharpe_ratio"] == 0.0
    assert metrics["sortino_ratio"] == 0.0
    assert metrics["max_drawdown_pct"] == 0.0
    assert metrics["max_drawdown_duration"] == 0
    assert metrics["total_trades"] == 0
    assert metrics["win_rate_pct"] == 0.0
    assert metrics["profit_factor"] == 0.0


def test_returns_and_sharpe_sortino():
    timestamps = pd.date_range(start="2026-01-01", periods=10, freq="h")
    # Equity curve with both gains and losses
    equity_values = [
        10000.0,
        10200.0,
        10100.0,
        10400.0,
        10300.0,
        10600.0,
        10500.0,
        10800.0,
        10700.0,
        11000.0,
    ]
    eq_df = pd.DataFrame({"timestamp": timestamps, "equity": equity_values})

    metrics = calculate_returns_metrics(
        eq_df, initial_cash=10000.0, periods_per_year=8760
    )
    assert metrics["total_return_pct"] > 0
    assert metrics["sharpe_ratio"] > 0
    assert metrics["sortino_ratio"] > 0
    assert metrics["max_drawdown_pct"] < 0
    assert metrics["max_drawdown_duration"] > 0


def test_max_drawdown_and_duration():
    timestamps = pd.date_range(start="2026-01-01", periods=6, freq="h")
    # Peak at 11000, drop through 9500, 9000, 8500, recover to 11000 at index 5
    equity_values = [10000.0, 11000.0, 9500.0, 9000.0, 8500.0, 11000.0]
    eq_df = pd.DataFrame({"timestamp": timestamps, "equity": equity_values})

    metrics = calculate_returns_metrics(eq_df, initial_cash=10000.0)
    # Peak = 11000, trough = 8500 -> drawdown = (8500 - 11000) / 11000 = -2500 / 11000 ≈ -22.73%
    assert metrics["max_drawdown_pct"] < 0
    assert -23.0 <= metrics["max_drawdown_pct"] <= -22.0
    # Drawdown duration: indices 2, 3, 4 are below running max (11000) -> duration = 3 periods
    assert metrics["max_drawdown_duration"] == 3


def test_trade_metrics_win_loss_profit_factor():
    trades_data = [
        {"action": "BUY", "price": 100.0, "units": 10.0},
        {"action": "SELL", "price": 110.0, "units": 10.0},  # Win: +100
        {"action": "BUY", "price": 105.0, "units": 10.0},
        {"action": "STOP_LOSS", "price": 100.0, "units": 10.0},  # Loss: -50
        {"action": "BUY", "price": 100.0, "units": 10.0},
        {"action": "FORCE_CLOSE", "price": 120.0, "units": 10.0},  # Win: +200
    ]
    trades_df = pd.DataFrame(trades_data)

    trade_metrics = calculate_trade_metrics(trades_df)
    assert trade_metrics["total_trades"] == 3
    assert trade_metrics["winning_trades"] == 2
    assert trade_metrics["losing_trades"] == 1
    assert trade_metrics["win_rate_pct"] == pytest.approx(66.666, rel=1e-2)
    assert trade_metrics["loss_rate_pct"] == pytest.approx(33.333, rel=1e-2)
    # Gross profit = 100 + 200 = 300, Gross loss = 50 -> Profit factor = 300 / 50 = 6.0
    assert trade_metrics["gross_profit"] == 300.0
    assert trade_metrics["gross_loss"] == 50.0
    assert trade_metrics["profit_factor"] == 6.0


def test_profit_factor_no_losses():
    trades_data = [
        {"action": "BUY", "price": 100.0, "units": 10.0},
        {"action": "SELL", "price": 110.0, "units": 10.0},
    ]
    trades_df = pd.DataFrame(trades_data)
    trade_metrics = calculate_trade_metrics(trades_df)
    assert trade_metrics["profit_factor"] == float("inf")


def test_comprehensive_performance_integration():
    timestamps = pd.date_range(start="2026-01-01", periods=5, freq="h")
    eq_df = pd.DataFrame(
        {"timestamp": timestamps, "equity": [10000, 10200, 10100, 10300, 10500]}
    )
    trades_df = pd.DataFrame(
        [
            {"action": "BUY", "price": 100, "units": 10},
            {"action": "SELL", "price": 105, "units": 10},
        ]
    )

    perf = calculate_performance_metrics(eq_df, trades_df, initial_cash=10000.0)
    assert "total_return_pct" in perf
    assert "sharpe_ratio" in perf
    assert "sortino_ratio" in perf
    assert "max_drawdown_pct" in perf
    assert "win_rate_pct" in perf
    assert "profit_factor" in perf
    assert perf["total_trades"] == 1
    assert perf["win_rate_pct"] == 100.0
