"""
End-to-End Integration Tests for Market Data Pipeline, Normalization, Risk, and Backtest Engine.
"""

from datetime import UTC

import pandas as pd

from src.backtest.engine import BacktestEngine
from src.data.collector import BinanceSpotCollector
from src.data.normalizer import DataNormalizer
from src.risk.manager import RiskManager
from src.strategies.sma_cross import SMACrossStrategy


def test_pipeline_integration(tmp_path):
    # 1. Simulate raw klines & test normalizer
    raw_kline = [
        1704067200000,
        "42000.0",
        "42500.0",
        "41800.0",
        "42300.0",
        "10.5",
        1704070799999,
        "442000.0",
        100,
        "5.0",
        "210000.0",
        "0",
    ]
    bar = DataNormalizer.normalize_binance_kline(raw_kline)
    assert bar.close == 42300.0
    assert bar.source == "binance"

    # 2. Test collector caching with tmp_path
    collector = BinanceSpotCollector(
        symbol="BTCUSDT", interval="1h", cache_dir=str(tmp_path)
    )

    # Create mock dataframe of 60 bars for SMA cross (needs slow_window=50)
    timestamps = pd.date_range(start="2024-01-01", periods=60, freq="h", tz=UTC)
    prices = [40000.0 + i * 10.0 for i in range(60)]
    mock_df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "open": prices,
            "high": [p + 5 for p in prices],
            "low": [p - 5 for p in prices],
            "close": prices,
            "volume": [10.0] * 60,
        }
    )

    collector.save_cache(mock_df)
    cached_df = collector.load_cache()
    assert cached_df is not None
    assert len(cached_df) == 60

    # 3. Run backtest end-to-end
    strategy = SMACrossStrategy(fast_window=5, slow_window=10)
    risk_manager = RiskManager(starting_equity=10000.0)
    engine = BacktestEngine(
        strategy=strategy, risk_manager=risk_manager, initial_cash=10000.0
    )

    results = engine.run(cached_df)
    assert "metrics" in results
    assert "equity_curve" in results
    assert "trades" in results
    assert len(results["equity_curve"]) == 59
