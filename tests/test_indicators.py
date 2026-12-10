"""
Unit tests for Technical Analysis Indicators (RSI, EMA, MACD, Bollinger Bands).
"""

import numpy as np
import pandas as pd
import pytest

from src.indicators.technical import (
    calculate_bollinger_bands,
    calculate_ema,
    calculate_macd,
    calculate_rsi,
)


def test_ema_basic():
    s = pd.Series([10.0, 11.0, 12.0, 13.0, 14.0])
    ema = calculate_ema(s, span=3)
    assert isinstance(ema, pd.Series)
    assert len(ema) == len(s)
    assert not ema.isna().any()
    # First value should equal first price with adjust=False
    assert ema.iloc[0] == 10.0


def test_ema_validation():
    with pytest.raises(ValueError):
        calculate_ema(pd.Series([]), span=3)
    with pytest.raises(ValueError):
        calculate_ema(pd.Series([1, 2, 3]), span=0)
    with pytest.raises(TypeError):
        calculate_ema("not a series", span=3)


def test_rsi_basic():
    # Construct a series with alternating up/down moves to test RSI calculation
    prices = pd.Series(
        [100, 102, 101, 104, 103, 106, 105, 108, 107, 110, 109, 112, 111, 114, 113, 116]
    )
    rsi = calculate_rsi(prices, period=5)
    assert isinstance(rsi, pd.Series)
    assert len(rsi) == len(prices)
    # Valid RSI values should be between 0 and 100 after warmup
    valid_rsi = rsi.dropna()
    assert (valid_rsi >= 0).all()
    assert (valid_rsi <= 100).all()


def test_rsi_edge_cases():
    # Flat prices (zero change)
    flat_prices = pd.Series([100.0] * 20)
    rsi_flat = calculate_rsi(flat_prices, period=5)
    assert (rsi_flat.dropna() == 50.0).all()

    # Strictly increasing prices (all gains)
    rising_prices = pd.Series(range(100, 130))
    rsi_rising = calculate_rsi(rising_prices, period=5)
    assert (rsi_rising.dropna() == 100.0).all()

    # Strictly decreasing prices (all losses)
    falling_prices = pd.Series(range(130, 100, -1))
    rsi_falling = calculate_rsi(falling_prices, period=5)
    assert (rsi_falling.dropna() == 0.0).all()


def test_rsi_insufficient_history():
    prices = pd.Series([100, 101, 102])
    with pytest.raises(ValueError, match="less than required minimum length"):
        calculate_rsi(prices, period=14)


def test_macd_basic():
    prices = pd.Series(range(100, 150))
    macd_df = calculate_macd(prices, fast_period=5, slow_period=10, signal_period=3)
    assert isinstance(macd_df, pd.DataFrame)
    assert set(macd_df.columns) == {"macd", "signal", "histogram"}
    assert len(macd_df) == len(prices)


def test_macd_validation():
    prices = pd.Series(range(100, 120))
    with pytest.raises(ValueError, match="fast_period must be less than slow_period"):
        calculate_macd(prices, fast_period=15, slow_period=10)
    with pytest.raises(ValueError):
        calculate_macd(
            prices, fast_period=5, slow_period=30
        )  # insufficient length (20 < 30)


def test_bollinger_bands_basic():
    prices = pd.Series(range(100, 130))
    bb = calculate_bollinger_bands(prices, window=10, num_std=2.0)
    assert isinstance(bb, pd.DataFrame)
    assert set(bb.columns) == {"upper", "middle", "lower"}
    assert len(bb) == len(prices)

    # Check relationships: upper >= middle >= lower
    valid_bb = bb.dropna()
    assert (valid_bb["upper"] >= valid_bb["middle"]).all()
    assert (valid_bb["middle"] >= valid_bb["lower"]).all()


def test_bollinger_bands_flat():
    prices = pd.Series([50.0] * 25)
    bb = calculate_bollinger_bands(prices, window=10, num_std=2.0)
    valid_bb = bb.dropna()
    # For flat prices, std = 0, so upper == middle == lower == 50.0
    assert (valid_bb["upper"] == 50.0).all()
    assert (valid_bb["middle"] == 50.0).all()
    assert (valid_bb["lower"] == 50.0).all()


def test_nan_handling():
    s = pd.Series(
        [10.0, 11.0, np.nan, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0]
    )
    ema = calculate_ema(s, span=3)
    assert isinstance(ema, pd.Series)
    assert len(ema) == len(s)
