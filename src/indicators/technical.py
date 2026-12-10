"""
Technical Analysis Indicators Library.
Provides vectorized implementations of RSI, EMA, MACD, and Bollinger Bands with robust input validation and edge case handling.
"""

import numpy as np
import pandas as pd


def _validate_series(series: pd.Series, min_length: int = 1) -> pd.Series:
    """Validate input series."""
    if not isinstance(series, pd.Series):
        try:
            series = pd.Series(series)
        except Exception as e:
            raise TypeError(f"Input must be a pandas Series or convertible to one: {e}")

    if series.empty:
        raise ValueError("Input series cannot be empty.")

    if len(series) < min_length:
        raise ValueError(
            f"Input series length ({len(series)}) is less than required minimum length ({min_length})."
        )

    if not np.issubdtype(series.dtype, np.number):
        try:
            series = pd.to_numeric(series)
        except Exception as e:
            raise TypeError(f"Input series must contain numeric data: {e}")

    return series


def calculate_ema(series: pd.Series, span: int = 20) -> pd.Series:
    """
    Calculate Exponential Moving Average (EMA).

    Args:
        series (pd.Series): Price series.
        span (int): Span for EMA calculation.

    Returns:
        pd.Series: EMA values.
    """
    series = _validate_series(series, min_length=1)
    if span < 1:
        raise ValueError("Span must be a positive integer >= 1.")

    return series.ewm(span=span, adjust=False).mean()


def calculate_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI) using Wilder's smoothing method.

    Args:
        series (pd.Series): Price series.
        period (int): Period for RSI calculation (default 14).

    Returns:
        pd.Series: RSI values (0-100).
    """
    series = _validate_series(series, min_length=period + 1)
    if period < 1:
        raise ValueError("Period must be a positive integer >= 1.")

    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    # Wilder's smoothing (alpha = 1 / period)
    avg_gain = gain.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()

    # Handle division by zero / flat prices
    rs = avg_gain / avg_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))

    # Edge cases:
    # 1. If avg_loss is 0 and avg_gain is 0 (flat prices), RSI is 50.0.
    # 2. If avg_loss is 0 and avg_gain > 0, RSI = 100.0.
    # 3. If avg_gain is 0 and avg_loss > 0, RSI = 0.0.
    rsi = rsi.mask((avg_loss == 0) & (avg_gain == 0), 50.0)
    rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100.0)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0.0)

    return rsi


def calculate_macd(
    series: pd.Series,
    fast_period: int = 12,
    slow_period: int = 26,
    signal_period: int = 9,
) -> pd.DataFrame:
    """
    Calculate Moving Average Convergence Divergence (MACD).

    Args:
        series (pd.Series): Price series.
        fast_period (int): Fast EMA period (default 12).
        slow_period (int): Slow EMA period (default 26).
        signal_period (int): Signal line EMA period (default 9).

    Returns:
        pd.DataFrame: DataFrame containing 'macd', 'signal', and 'histogram'.
    """
    if fast_period >= slow_period:
        raise ValueError("fast_period must be less than slow_period.")

    series = _validate_series(series, min_length=slow_period)

    ema_fast = calculate_ema(series, span=fast_period)
    ema_slow = calculate_ema(series, span=slow_period)

    macd_line = ema_fast - ema_slow
    signal_line = calculate_ema(macd_line, span=signal_period)
    histogram = macd_line - signal_line

    result = pd.DataFrame(
        {
            "macd": macd_line,
            "signal": signal_line,
            "histogram": histogram,
        },
        index=series.index,
    )
    return result


def calculate_bollinger_bands(
    series: pd.Series, window: int = 20, num_std: float = 2.0
) -> pd.DataFrame:
    """
    Calculate Bollinger Bands.

    Args:
        series (pd.Series): Price series.
        window (int): Moving average window (default 20).
        num_std (float): Number of standard deviations for bands (default 2.0).

    Returns:
        pd.DataFrame: DataFrame containing 'upper', 'middle', and 'lower'.
    """
    series = _validate_series(series, min_length=window)
    if window < 1:
        raise ValueError("Window must be a positive integer >= 1.")
    if num_std < 0:
        raise ValueError("Number of standard deviations must be non-negative.")

    middle = series.rolling(window=window).mean()
    std = series.rolling(window=window).std(ddof=0)

    upper = middle + (num_std * std)
    lower = middle - (num_std * std)

    result = pd.DataFrame(
        {
            "upper": upper,
            "middle": middle,
            "lower": lower,
        },
        index=series.index,
    )
    return result
