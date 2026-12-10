"""
Unit tests for Market Data Normalizer.
"""

from datetime import UTC, datetime

from src.data.normalizer import DataNormalizer, OHLCVBar


def test_normalize_binance_kline():
    # Simulated Binance kline format
    raw = [
        1704067200000,  # open_time (2024-01-01 00:00:00)
        "42000.50",
        "42500.00",
        "41800.00",
        "42300.25",
        "123.456",
        1704070799999,
        "5187654.32",
        1500,
        "60.123",
        "2543210.12",
        "0",
    ]
    bar = DataNormalizer.normalize_binance_kline(raw)
    assert isinstance(bar, OHLCVBar)
    assert bar.open == 42000.50
    assert bar.high == 42500.00
    assert bar.low == 41800.00
    assert bar.close == 42300.25
    assert bar.volume == 123.456
    assert bar.source == "binance"
    assert bar.timestamp == datetime(2024, 1, 1, 0, 0, tzinfo=UTC)


def test_normalize_coingecko_market_chart():
    point = [1704067200000, 42300.25]
    ts, price = DataNormalizer.normalize_coingecko_market_chart(point)
    assert price == 42300.25
    assert ts == datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
