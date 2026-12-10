"""
Institutional Performance and Backtest Analytics.
Computes Sharpe Ratio, Sortino Ratio, Maximum Drawdown, Win Rate, and Profit Factor.
"""

import numpy as np
import pandas as pd


class PerformanceMetrics:
    @staticmethod
    def calculate_max_drawdown(equity_curve: pd.Series) -> float:
        """Calculate Maximum Drawdown percentage from an equity curve."""
        if equity_curve.empty:
            return 0.0
        peak = equity_curve.cummax()
        drawdown = (equity_curve - peak) / peak
        return float(drawdown.min())

    @staticmethod
    def calculate_sharpe_ratio(
        returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252
    ) -> float:
        """Calculate annualized Sharpe Ratio."""
        if returns.empty or returns.std() == 0.0:
            return 0.0
        excess_returns = returns - (risk_free_rate / periods_per_year)
        return float(np.sqrt(periods_per_year) * excess_returns.mean() / returns.std())

    @staticmethod
    def calculate_sortino_ratio(
        returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252
    ) -> float:
        """Calculate annualized Sortino Ratio using downside deviation."""
        if returns.empty:
            return 0.0
        excess_returns = returns - (risk_free_rate / periods_per_year)
        downside = returns[returns < 0]
        downside_std = (
            downside.std() if not downside.empty and downside.std() > 0.0 else 0.0
        )
        if downside_std == 0.0:
            return 0.0
        return float(np.sqrt(periods_per_year) * excess_returns.mean() / downside_std)

    @staticmethod
    def calculate_trade_metrics(trades: list[dict]) -> dict:
        """Calculate win rate, loss rate, and profit factor from a list of trade records."""
        if not trades:
            return {
                "total_trades": 0,
                "win_rate": 0.0,
                "loss_rate": 0.0,
                "profit_factor": 0.0,
            }

        wins = [t for t in trades if t.get("pnl", 0.0) > 0]
        losses = [t for t in trades if t.get("pnl", 0.0) < 0]

        total = len(trades)
        win_rate = len(wins) / total if total > 0 else 0.0
        loss_rate = len(losses) / total if total > 0 else 0.0

        gross_profits = sum(t["pnl"] for t in wins)
        gross_losses = abs(sum(t["pnl"] for t in losses))

        profit_factor = (
            gross_profits / gross_losses
            if gross_losses > 0
            else (float("inf") if gross_profits > 0 else 0.0)
        )

        return {
            "total_trades": total,
            "win_rate": win_rate,
            "loss_rate": loss_rate,
            "profit_factor": profit_factor,
        }
