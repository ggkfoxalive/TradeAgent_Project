"""
Unit tests for Backtest Simulation Engine.
"""

import pandas as pd

from src.backtest.engine import BacktestEngine
from src.risk.manager import RiskManager
from src.strategies.base import BaseStrategy
from src.strategies.sma_cross import SMACrossStrategy


class MockStrategy(BaseStrategy):
    def __init__(self, signals):
        self.signals = signals

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["signal"] = self.signals
        return df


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


def test_stop_loss_trigger():
    timestamps = pd.date_range(start="2026-01-01", periods=5, freq="h")
    data = {
        "timestamp": timestamps,
        "open": [100.0, 100.0, 95.0, 90.0, 90.0],
        "high": [100.0, 100.0, 96.0, 91.0, 91.0],
        "low": [100.0, 99.0, 90.0, 85.0, 85.0],
        "close": [100.0, 100.0, 92.0, 88.0, 88.0],
        "volume": [1000.0] * 5,
    }
    df = pd.DataFrame(data)
    strategy = MockStrategy([0, 1, 1, 1, 1])
    risk_manager = RiskManager(starting_equity=10000.0)
    engine = BacktestEngine(
        strategy=strategy, risk_manager=risk_manager, initial_cash=10000.0
    )

    result = engine.run(df)
    trades = result["trades"]
    actions = trades["action"].tolist() if not trades.empty else []
    assert "BUY" in actions
    assert "STOP_LOSS" in actions


def test_daily_brake_reset_on_new_utc_day():
    timestamps = [
        pd.Timestamp("2026-01-01 10:00:00", tz="UTC"),
        pd.Timestamp("2026-01-01 15:00:00", tz="UTC"),
        pd.Timestamp("2026-01-02 10:00:00", tz="UTC"),  # New UTC day
        pd.Timestamp("2026-01-02 15:00:00", tz="UTC"),
    ]
    data = {
        "timestamp": timestamps,
        "open": [100.0, 97.0, 97.0, 98.0],
        "high": [101.0, 98.0, 98.0, 99.0],
        "low": [99.0, 96.0, 96.0, 97.0],
        "close": [100.0, 96.0, 97.0, 98.0],
        "volume": [1000.0] * 4,
    }
    df = pd.DataFrame(data)
    strategy = MockStrategy([0, 1, 1, 1])
    risk_manager = RiskManager(starting_equity=10000.0, daily_brake_pct=0.01)
    engine = BacktestEngine(
        strategy=strategy, risk_manager=risk_manager, initial_cash=10000.0
    )

    result = engine.run(df)
    assert (
        risk_manager.daily_braked is False
        or risk_manager.daily_start_equity == result["equity_curve"].iloc[2]["equity"]
    )
