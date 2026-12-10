"""
SQLite Storage Engine for Market Data and Trade Execution Logs.
Provides persistent local storage for OHLCV bars and trade history.
"""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.data.normalizer import OHLCVBar


class SQLiteStorage:
    def __init__(self, db_path: str | Path = "data/trade_agent.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Initialize database schema for OHLCV bars and trade logs."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ohlcv_bars (
                    symbol TEXT NOT NULL,
                    interval TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    open REAL NOT NULL,
                    high REAL NOT NULL,
                    low REAL NOT NULL,
                    close REAL NOT NULL,
                    volume REAL NOT NULL,
                    source TEXT DEFAULT 'binance',
                    PRIMARY KEY (symbol, interval, timestamp)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    price REAL NOT NULL,
                    fee REAL NOT NULL,
                    notional REAL NOT NULL
                )
                """
            )
            conn.commit()

    def store_bars(
        self, symbol: str, interval: str, bars: list[OHLCVBar] | pd.DataFrame
    ) -> int:
        """
        Store OHLCV bars from a list of OHLCVBar objects or a pandas DataFrame.
        Uses INSERT OR REPLACE to handle updates cleanly.
        Returns the number of bars stored.
        """
        if isinstance(bars, pd.DataFrame):
            if bars.empty:
                return 0
            records = []
            for _, row in bars.iterrows():
                ts = row["timestamp"]
                if isinstance(ts, datetime):
                    ts_str = ts.isoformat()
                else:
                    ts_str = pd.to_datetime(ts).isoformat()
                source = (
                    row.get("source", "binance")
                    if "source" in bars.columns
                    else "binance"
                )
                records.append(
                    (
                        symbol,
                        interval,
                        ts_str,
                        float(row["open"]),
                        float(row["high"]),
                        float(row["low"]),
                        float(row["close"]),
                        float(row["volume"]),
                        str(source),
                    )
                )
        else:
            if not bars:
                return 0
            records = []
            for bar in bars:
                ts_str = bar.timestamp.isoformat()
                records.append(
                    (
                        symbol,
                        interval,
                        ts_str,
                        float(bar.open),
                        float(bar.high),
                        float(bar.low),
                        float(bar.close),
                        float(bar.volume),
                        str(bar.source),
                    )
                )

        with self._get_connection() as conn:
            conn.executemany(
                """
                INSERT OR REPLACE INTO ohlcv_bars
                (symbol, interval, timestamp, open, high, low, close, volume, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                records,
            )
            conn.commit()
        return len(records)

    def get_bars(
        self,
        symbol: str,
        interval: str,
        start_time: datetime | str | None = None,
        end_time: datetime | str | None = None,
        limit: int | None = None,
    ) -> pd.DataFrame:
        """
        Retrieve OHLCV bars for a given symbol and interval as a pandas DataFrame.
        Optional time range filtering and row limiting.
        """
        query = (
            "SELECT timestamp, open, high, low, close, volume, source "
            "FROM ohlcv_bars WHERE symbol = ? AND interval = ?"
        )
        params: list[Any] = [symbol, interval]

        if start_time:
            start_str = (
                start_time.isoformat()
                if isinstance(start_time, datetime)
                else pd.to_datetime(start_time).isoformat()
            )
            query += " AND timestamp >= ?"
            params.append(start_str)

        if end_time:
            end_str = (
                end_time.isoformat()
                if isinstance(end_time, datetime)
                else pd.to_datetime(end_time).isoformat()
            )
            query += " AND timestamp <= ?"
            params.append(end_str)

        query += " ORDER BY timestamp ASC"

        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)

        with self._get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)

        if not df.empty and "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])

        return df

    def store_trade(self, trade_record: dict[str, Any]) -> int:
        """
        Store a trade execution log record.
        Returns the inserted trade row id.
        """
        timestamp = trade_record.get("timestamp")
        if not timestamp:
            timestamp = datetime.now(UTC).isoformat()
        elif isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat()
        else:
            timestamp = str(timestamp)

        symbol = trade_record["symbol"]
        side = trade_record["side"]
        quantity = float(trade_record["quantity"])
        price = float(trade_record["price"])
        fee = float(trade_record.get("fee", 0.0))
        notional = float(trade_record.get("notional", quantity * price))

        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO trades (timestamp, symbol, side, quantity, price, fee, notional)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (timestamp, symbol, side, quantity, price, fee, notional),
            )
            conn.commit()
            trade_id = cursor.lastrowid
        return trade_id if trade_id is not None else 0

    def get_trades(
        self,
        symbol: str | None = None,
        start_time: datetime | str | None = None,
        end_time: datetime | str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve trade execution logs, optionally filtered by symbol and time range.
        """
        query = (
            "SELECT id, timestamp, symbol, side, quantity, price, fee, notional "
            "FROM trades WHERE 1=1"
        )
        params: list[Any] = []

        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)

        if start_time:
            start_str = (
                start_time.isoformat()
                if isinstance(start_time, datetime)
                else pd.to_datetime(start_time).isoformat()
            )
            query += " AND timestamp >= ?"
            params.append(start_str)

        if end_time:
            end_str = (
                end_time.isoformat()
                if isinstance(end_time, datetime)
                else pd.to_datetime(end_time).isoformat()
            )
            query += " AND timestamp <= ?"
            params.append(end_str)

        query += " ORDER BY timestamp ASC, id ASC"

        with self._get_connection() as conn:
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()

        trades = []
        for row in rows:
            trades.append(
                {
                    "id": row["id"],
                    "timestamp": row["timestamp"],
                    "symbol": row["symbol"],
                    "side": row["side"],
                    "quantity": row["quantity"],
                    "price": row["price"],
                    "fee": row["fee"],
                    "notional": row["notional"],
                }
            )
        return trades
