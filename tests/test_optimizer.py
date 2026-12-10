"""
Unit tests for Strategy Parameter Optimizer.
"""

import pandas as pd

from src.backtest.optimizer import StrategyOptimizer
from src.strategies.sma_cross import SMACrossStrategy


def test_optimizer_grid_search():
    data = {
        "timestamp": pd.date_range(start="2026-01-01", periods=100, freq="h"),
        "open": [100.0] * 100,
        "high": [105.0] * 100,
        "low": [95.0] * 100,
        "close": list(range(100, 200)),
        "volume": [1000.0] * 100,
    }
    df = pd.DataFrame(data)

    param_grid = {
        "fast_window": [5, 10],
        "slow_window": [20, 30],
    }

    optimizer = StrategyOptimizer(
        strategy_cls=SMACrossStrategy,
        param_grid=param_grid,
        initial_cash=10000.0,
    )

    results_df = optimizer.optimize(df, target_metric="sharpe_ratio")

    assert not results_df.empty
    assert "fast_window" in results_df.columns
    assert "slow_window" in results_df.columns
    assert "sharpe_ratio" in results_df.columns
    assert "final_equity" in results_df.columns

    # Verify sorting: top row should have highest sharpe_ratio
    sharpes = results_df["sharpe_ratio"].tolist()
    assert sharpes == sorted(sharpes, reverse=True)


def test_optimizer_ranking_by_final_equity():
    data = {
        "timestamp": pd.date_range(start="2026-01-01", periods=100, freq="h"),
        "open": [100.0] * 100,
        "high": [105.0] * 100,
        "low": [95.0] * 100,
        "close": [100.0 + (i * 0.5) for i in range(100)],
        "volume": [1000.0] * 100,
    }
    df = pd.DataFrame(data)

    param_grid = {
        "fast_window": [3, 5],
        "slow_window": [10, 20],
    }

    optimizer = StrategyOptimizer(
        strategy_cls=SMACrossStrategy,
        param_grid=param_grid,
        initial_cash=10000.0,
    )

    results_df = optimizer.optimize(df, target_metric="final_equity")

    assert not results_df.empty
    equities = results_df["final_equity"].tolist()
    assert equities == sorted(equities, reverse=True)
