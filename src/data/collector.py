"""
Binance Spot Kline Data Collector.
Fetches public OHLCV candles from Binance public API (GET /api/v3/klines)
without requiring an API key. Respects rate limits (6,000 request weight per minute).
"""

import time
from pathlib import Path
from typing import Any, cast

import pandas as pd
import requests

BASE_URL = "https://api.binance.com/api/v3/klines"


class BinanceSpotCollector:
    def __init__(
        self,
        symbol: str = "BTCUSDT",
        interval: str = "1h",
        cache_dir: str | None = None,
    ):
        self.symbol = symbol
        self.interval = interval
        self.cache_dir = Path(cache_dir) if cache_dir else Path("data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def fetch_klines(
        self,
        start_time: int | None = None,
        end_time: int | None = None,
        limit: int = 1000,
    ) -> list[list[Any]]:
        params = {"symbol": self.symbol, "interval": self.interval, "limit": limit}
        if start_time:
            params["startTime"] = start_time
        if end_time:
            params["endTime"] = end_time

        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        # Weight for klines is 2
        time.sleep(0.05)  # gentle throttling
        return response.json()

    def get_historical_data(
        self, start_str: str, end_str: str | None = None
    ) -> pd.DataFrame:
        start_ts = int(pd.Timestamp(start_str).timestamp() * 1000)
        end_ts = (
            int(pd.Timestamp(end_str).timestamp() * 1000)
            if end_str
            else int(pd.Timestamp.now().timestamp() * 1000)
        )

        all_candles = []
        current_start = start_ts

        while current_start < end_ts:
            candles = self.fetch_klines(
                start_time=current_start, end_time=end_ts, limit=1000
            )
            if not candles:
                break
            all_candles.extend(candles)
            last_open_time = candles[-1][0]
            if last_open_time <= current_start:
                break
            current_start = last_open_time + 1

        if not all_candles:
            return pd.DataFrame()

        columns = [
            "open_time",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "close_time",
            "quote_asset_volume",
            "number_of_trades",
            "taker_buy_base_asset_volume",
            "taker_buy_quote_asset_volume",
            "ignore",
        ]
        df = pd.DataFrame(all_candles, columns=columns)
        df["timestamp"] = pd.to_datetime(df["open_time"], unit="ms")
        for col in ["open", "high", "low", "close", "volume"]:
            df[col] = df[col].astype(float)

        cols = ["timestamp", "open", "high", "low", "close", "volume"]
        # cast(): Pylance's pandas stubs lose the DataFrame type after drop_duplicates()
        # and then reject sort_values(by=...). Runtime behaviour is unchanged.
        clean_df = cast(pd.DataFrame, df[cols].drop_duplicates())
        sorted_df = clean_df.sort_values(by="timestamp")
        result_df = sorted_df.reset_index(drop=True)
        self.save_cache(result_df)
        return result_df

    def get_cache_filepath(self) -> Path:
        return self.cache_dir / f"{self.symbol}_{self.interval}.csv"

    def save_cache(self, df: pd.DataFrame) -> Path:
        filepath = self.get_cache_filepath()
        df.to_csv(filepath, index=False)
        return filepath

    def load_cache(self) -> pd.DataFrame | None:
        filepath = self.get_cache_filepath()
        if filepath.exists():
            df = pd.read_csv(filepath)
            if "timestamp" in df.columns:
                df["timestamp"] = pd.to_datetime(df["timestamp"])
            return df
        return None
