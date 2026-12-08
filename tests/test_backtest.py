"""
Unit tests for Backtest Simulation Engine.
"""

import pandas as pd

from src.backtest.engine import BacktestEngine
from src.risk.manager import RiskManager
from src.strategies.sma_cross import SMACrossStrategy


def test_backtest_execution():
    data = {
        "timestamp": pd.date_range(start="2026-01-01", periods=100, freq="h"),
        "open": [100.0] * 100,
        "high": [105.0] * 100,
        "low": [95.0] * 100,
        "close": list(range(100, 200)),
        "volume": [1000.0] * 100,
    }
    df = pd.DataFrame(data)
    strategy = SMACrossStrategy(fast_window=5, slow_window=10)
    risk_manager = RiskManager(starting_equity=10000.0)
    engine = BacktestEngine(
        strategy=strategy, risk_manager=risk_manager, initial_cash=10000.0
    )

    result = engine.run(df)
    assert "metrics" in result
    assert "equity_curve" in result
    assert "trades" in result
    assert "sharpe_ratio" in result["metrics"]
    assert "max_drawdown_pct" in result["metrics"]
