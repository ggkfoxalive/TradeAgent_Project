"""
Abstract Base Strategy Interface.
"""

from abc import ABC, abstractmethod

import pandas as pd


class BaseStrategy(ABC):
    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Takes OHLCV dataframe, returns dataframe with 'signal' column (1 for long, -1 for short, 0 for flat).
        """
        pass
