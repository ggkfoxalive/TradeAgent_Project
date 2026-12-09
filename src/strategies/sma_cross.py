"""
Simple Moving Average Crossover Strategy.
"""

import pandas as pd

from src.strategies.base import BaseStrategy


class SMACrossStrategy(BaseStrategy):
    def __init__(self, fast_window: int = 20, slow_window: int = 50):
        self.fast_window = fast_window
        self.slow_window = slow_window

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["sma_fast"] = df["close"].rolling(window=self.fast_window).mean()
        df["sma_slow"] = df["close"].rolling(window=self.slow_window).mean()

        df["signal"] = 0
        df.loc[df["sma_fast"] > df["sma_slow"], "signal"] = 1
        df.loc[df["sma_fast"] < df["sma_slow"], "signal"] = -1
        df["signal"] = df["signal"].fillna(0)
        return df
