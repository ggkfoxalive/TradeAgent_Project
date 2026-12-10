"""
Unit tests for SQLiteStorage (OHLCV bars and trade logs).
"""

from datetime import UTC, datetime, timedelta

import pandas as pd

from src.data.normalizer import OHLCVBar
from src.data.storage import SQLiteStorage


def test_storage_init(tmp_path):
    db_file = tmp_path / "test.db"
    SQLiteStorage(db_file)
    assert db_file.exists()


def test_store_and_get_bars_objects(tmp_path):
    db_file = tmp_path / "test.db"
    storage = SQLiteStorage(db_file)

    base_time = datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
    bars = [
        OHLCVBar(
            timestamp=base_time + timedelta(hours=i),
            open=100.0 + i,
            high=105.0 + i,
            low=95.0 + i,
            close=102.0 + i,
            volume=1000.0 + i * 10,
            source="binance",
        )
        for i in range(5)
    ]

    count = storage.store_bars("BTCUSDT", "1h", bars)
    assert count == 5

    df = storage.get_bars("BTCUSDT", "1h")
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 5
    assert list(df.columns) == [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "source",
    ]
    assert df.iloc[0]["open"] == 100.0
    assert df.iloc[4]["close"] == 106.0


def test_store_and_get_bars_dataframe(tmp_path):
    db_file = tmp_path / "test.db"
    storage = SQLiteStorage(db_file)

    timestamps = pd.date_range(start="2024-01-01", periods=3, freq="h", tz=UTC)
    df_in = pd.DataFrame(
        {
            "timestamp": timestamps,
            "open": [40000.0, 40100.0, 40200.0],
            "high": [40500.0, 40600.0, 40700.0],
            "low": [39800.0, 39900.0, 40000.0],
            "close": [40100.0, 40200.0, 40300.0],
            "volume": [12.3, 14.5, 16.7],
            "source": ["binance", "binance", "binance"],
        }
    )

    count = storage.store_bars("ETHUSDT", "1h", df_in)
    assert count == 3

    df_out = storage.get_bars("ETHUSDT", "1h")
    assert len(df_out) == 3
    assert df_out.iloc[1]["close"] == 40200.0


def test_get_bars_filtering_and_limits(tmp_path):
    db_file = tmp_path / "test.db"
    storage = SQLiteStorage(db_file)

    base_time = datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
    bars = [
        OHLCVBar(
            timestamp=base_time + timedelta(hours=i),
            open=float(i),
            high=float(i + 1),
            low=float(i - 1),
            close=float(i),
            volume=100.0,
        )
        for i in range(10)
    ]
    storage.store_bars("BTCUSDT", "1h", bars)

    # Test limit
    df_limit = storage.get_bars("BTCUSDT", "1h", limit=3)
    assert len(df_limit) == 3

    # Test time range filtering
    start = base_time + timedelta(hours=2)
    end = base_time + timedelta(hours=5)
    df_filtered = storage.get_bars("BTCUSDT", "1h", start_time=start, end_time=end)
    assert len(df_filtered) == 4  # hours 2, 3, 4, 5


def test_store_and_get_trades(tmp_path):
    db_file = tmp_path / "test.db"
    storage = SQLiteStorage(db_file)

    t1 = {
        "timestamp": datetime(2024, 1, 1, 12, 0, tzinfo=UTC),
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 1.5,
        "price": 42000.0,
        "fee": 1.26,
        "notional": 63000.0,
    }
    t2 = {
        "timestamp": datetime(2024, 1, 1, 13, 0, tzinfo=UTC),
        "symbol": "ETHUSDT",
        "side": "SELL",
        "quantity": 10.0,
        "price": 2200.0,
        "fee": 0.5,
        "notional": 22000.0,
    }

    id1 = storage.store_trade(t1)
    id2 = storage.store_trade(t2)
    assert id1 > 0
    assert id2 > id1

    # Get all trades
    all_trades = storage.get_trades()
    assert len(all_trades) == 2

    # Filter by symbol
    btc_trades = storage.get_trades(symbol="BTCUSDT")
    assert len(btc_trades) == 1
    assert btc_trades[0]["symbol"] == "BTCUSDT"
    assert btc_trades[0]["side"] == "BUY"


def test_empty_inputs(tmp_path):
    db_file = tmp_path / "test.db"
    storage = SQLiteStorage(db_file)

    assert storage.store_bars("BTCUSDT", "1h", []) == 0
    assert storage.store_bars("BTCUSDT", "1h", pd.DataFrame()) == 0

    df = storage.get_bars("BTCUSDT", "1h")
    assert df.empty

    trades = storage.get_trades()
    assert len(trades) == 0
