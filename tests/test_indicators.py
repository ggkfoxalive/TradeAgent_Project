"""
Unit tests for TechnicalIndicators library.
"""

import pandas as pd

from src.indicators.technical import TechnicalIndicators


def test_indicators_basic():
    data = pd.Series(
        [100, 102, 101, 105, 107, 106, 108, 110, 112, 111, 115, 118, 120, 119, 122, 125]
    )

    sma = TechnicalIndicators.calculate_sma(data, period=5)
    assert len(sma) == len(data)

    ema = TechnicalIndicators.calculate_ema(data, period=5)
    assert len(ema) == len(data)

    rsi = TechnicalIndicators.calculate_rsi(data, period=5)
    assert len(rsi) == len(data)
    assert not rsi.isna().all()

    macd = TechnicalIndicators.calculate_macd(
        data, fast_period=3, slow_period=6, signal_period=2
    )
    assert "macd" in macd.columns
    assert "signal" in macd.columns
    assert "histogram" in macd.columns

    bb = TechnicalIndicators.calculate_bollinger_bands(data, period=5, num_std=2.0)
    assert "upper" in bb.columns
    assert "middle" in bb.columns
    assert "lower" in bb.columns
