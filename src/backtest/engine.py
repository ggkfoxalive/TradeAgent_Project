"""
Backtest Simulation Engine.
Executes strategies on historical OHLCV data, integrates with RiskManager for position sizing and risk constraints,
applies execution fees (0.200%), and calculates performance metrics per BACKTEST_FRAMEWORK_SPEC.md.
"""

from typing import Any

import numpy as np
import pandas as pd

from src.risk.manager import RiskManager
from src.strategies.base import BaseStrategy


class BacktestEngine:
    def __init__(
        self,
        strategy: BaseStrategy,
        risk_manager: RiskManager,
        initial_cash: float = 10000.0,
    ):
        self.strategy = strategy
        self.risk_manager = risk_manager
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.position = 0.0  # units held
        self.entry_price = 0.0
        self.trade_history = []
        self.equity_curve = []

    def run(self, df: pd.DataFrame) -> dict[str, Any]:
        signal_df = self.strategy.generate_signals(df)

        equity = self.initial_cash
        self.cash = self.initial_cash
        self.position = 0.0

        for i in range(1, len(signal_df)):
            row = signal_df.iloc[i]
            price = row["close"]
            timestamp = row["timestamp"]
            signal = row["signal"]

            # Update current equity
            position_value = self.position * price
            equity = self.cash + position_value
            self.risk_manager.update_equity(equity)

            # Check hard halt or daily brake
            if not self.risk_manager.can_trade() and self.position != 0:
                # Force close position on hard halt
                self.cash += self.position * price * (1 - self.risk_manager.fee_pct)
                self.trade_history.append(
                    {
                        "timestamp": timestamp,
                        "action": "FORCE_CLOSE",
                        "price": price,
                        "units": self.position,
                        "equity": equity,
                    }
                )
                self.position = 0.0
                continue

            # Execute strategy signals if trading is allowed
            if self.risk_manager.can_trade():
                if signal == 1 and self.position <= 0:
                    # Long entry (close short first if needed)
                    if self.position < 0:
                        self.cash += (
                            abs(self.position) * price * (1 - self.risk_manager.fee_pct)
                        )
                        self.position = 0.0

                    stop_loss = price * 0.95  # 5% stop loss assumption for sizing
                    notional_size = self.risk_manager.calculate_position_size(
                        price, stop_loss
                    )
                    if notional_size > 0:
                        units = notional_size / price
                        cost = notional_size * (1 + self.risk_manager.fee_pct)
                        if self.cash >= cost:
                            self.cash -= cost
                            self.position = units
                            self.entry_price = price
                            self.trade_history.append(
                                {
                                    "timestamp": timestamp,
                                    "action": "BUY",
                                    "price": price,
                                    "units": units,
                                    "equity": equity,
                                }
                            )

                elif signal <= 0 and self.position > 0:
                    # Exit long
                    self.cash += self.position * price * (1 - self.risk_manager.fee_pct)
                    self.trade_history.append(
                        {
                            "timestamp": timestamp,
                            "action": "SELL",
                            "price": price,
                            "units": self.position,
                            "equity": equity,
                        }
                    )
                    self.position = 0.0

            self.equity_curve.append({"timestamp": timestamp, "equity": equity})

        eq_df = pd.DataFrame(self.equity_curve)
        metrics = self._calculate_metrics(eq_df)
        return {
            "metrics": metrics,
            "equity_curve": eq_df,
            "trades": pd.DataFrame(self.trade_history),
        }

    def _calculate_metrics(self, eq_df: pd.DataFrame) -> dict[str, float]:
        if eq_df.empty:
            return {}

        eq_df["returns"] = eq_df["equity"].pct_change().fillna(0)
        total_return = (
            eq_df["equity"].iloc[-1] - self.initial_cash
        ) / self.initial_cash

        # Annualized volatility (assuming hourly data: 24 * 365 = 8760 periods/year)
        periods_per_year = 8760
        volatility = eq_df["returns"].std() * np.sqrt(periods_per_year)

        # Sharpe Ratio (assuming 0% risk-free rate)
        mean_return = eq_df["returns"].mean() * periods_per_year
        sharpe = mean_return / volatility if volatility > 0 else 0.0

        # Max Drawdown
        rolling_max = eq_df["equity"].cummax()
        drawdown = (eq_df["equity"] - rolling_max) / rolling_max
        max_drawdown = drawdown.min()

        return {
            "total_return_pct": total_return * 100,
            "annualized_volatility_pct": volatility * 100,
            "sharpe_ratio": sharpe,
            "max_drawdown_pct": max_drawdown * 100,
        }
