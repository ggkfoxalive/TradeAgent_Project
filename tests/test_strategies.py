"""
Unit tests for SMA Crossover Strategy.
"""

import pandas as pd

from src.strategies.sma_cross import SMACrossStrategy


def test_sma_cross_signals():
    data = {
        "timestamp": pd.date_range(start="2026-01-01", periods=60, freq="h"),
        "open": [100.0] * 60,
        "high": [105.0] * 60,
        "low": [95.0] * 60,
        "close": list(range(100, 160)),  # rising prices
        "volume": [1000.0] * 60,
    }
    df = pd.DataFrame(data)
    strategy = SMACrossStrategy(fast_window=5, slow_window=10)
    result_df = strategy.generate_signals(df)

    assert "signal" in result_df.columns
    assert "sma_fast" in result_df.columns
    assert "sma_slow" in result_df.columns
    # With strictly rising prices, fast SMA should be > slow SMA towards the end, giving signal = 1
    assert result_df["signal"].iloc[-1] == 1
