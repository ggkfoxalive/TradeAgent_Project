"""
Unit tests for PerformanceMetrics analytics.
"""

import pandas as pd

from src.analysis.metrics import PerformanceMetrics


def test_performance_metrics():
    equity = pd.Series([10000, 10200, 10100, 10500, 10300, 10800])
    mdd = PerformanceMetrics.calculate_max_drawdown(equity)
    assert mdd < 0.0

    returns = equity.pct_change().dropna()
    sharpe = PerformanceMetrics.calculate_sharpe_ratio(returns)
    sortino = PerformanceMetrics.calculate_sortino_ratio(returns)
    assert isinstance(sharpe, float)
    assert isinstance(sortino, float)

    trades = [
        {"pnl": 150.0},
        {"pnl": -50.0},
        {"pnl": 200.0},
        {"pnl": -30.0},
    ]
    metrics = PerformanceMetrics.calculate_trade_metrics(trades)
    assert metrics["total_trades"] == 4
    assert metrics["win_rate"] == 0.5
    assert metrics["profit_factor"] > 1.0
