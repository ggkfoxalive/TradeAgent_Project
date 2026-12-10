"""
Unified Normalization Layer for Market Data.
Translates raw exchange payloads (Binance klines, CoinGecko market data, CCXT tickers)
into standardized internal data structures.
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any


@dataclass
class OHLCVBar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    source: str = "binance"


@dataclass
class OrderBookSnapshot:
    timestamp: datetime
    symbol: str
    bids: list[tuple[float, float]]  # [(price, size), ...]
    asks: list[tuple[float, float]]  # [(price, size), ...]
    source: str = "binance"


class DataNormalizer:
    @staticmethod
    def normalize_binance_kline(raw_kline: list[Any]) -> OHLCVBar:
        """
        Normalizes a raw Binance kline list:
        [
          0: open_time,
          1: open,
          2: high,
          3: low,
          4: close,
          5: volume,
          ...
        ]
        """
        open_time = datetime.fromtimestamp(int(raw_kline[0]) / 1000.0, tz=UTC)
        return OHLCVBar(
            timestamp=open_time,
            open=float(raw_kline[1]),
            high=float(raw_kline[2]),
            low=float(raw_kline[3]),
            close=float(raw_kline[4]),
            volume=float(raw_kline[5]),
            source="binance",
        )

    @staticmethod
    def normalize_coingecko_market_chart(
        price_point: list[float],
    ) -> tuple[datetime, float]:
        """
        Normalizes a CoinGecko market chart price point [timestamp_ms, price].
        """
        ts = datetime.fromtimestamp(price_point[0] / 1000.0, tz=UTC)
        price = float(price_point[1])
        return ts, price
