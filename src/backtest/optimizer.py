"""
Strategy Parameter Optimizer using Grid Search.
"""

from collections.abc import Callable
from itertools import product
from typing import Any

import pandas as pd

from src.backtest.engine import BacktestEngine
from src.risk.manager import RiskManager
from src.strategies.base import BaseStrategy


class StrategyOptimizer:
    """
    Performs grid search optimization over strategy parameters and ranks results.
    """

    def __init__(
        self,
        strategy_cls: type[BaseStrategy],
        param_grid: dict[str, list[Any]],
        initial_cash: float = 10000.0,
        risk_manager_factory: Callable[[], RiskManager] | None = None,
    ):
        self.strategy_cls = strategy_cls
        self.param_grid = param_grid
        self.initial_cash = initial_cash
        self.risk_manager_factory = risk_manager_factory or (
            lambda: RiskManager(starting_equity=initial_cash)
        )

    def optimize(
        self, df: pd.DataFrame, target_metric: str = "sharpe_ratio"
    ) -> pd.DataFrame:
        """
        Runs grid search over all parameter combinations on historical OHLCV data.
        Ranks parameter sets by target_metric (e.g., 'sharpe_ratio', 'final_equity', 'total_return_pct').
        Returns a DataFrame of results sorted descending by target_metric.
        """
        keys = list(self.param_grid.keys())
        values = list(self.param_grid.values())
        combinations = list(product(*values))

        results = []

        for combo in combinations:
            params = dict(zip(keys, combo))

            # Skip invalid parameter combinations where fast >= slow for moving averages
            if "fast_window" in params and "slow_window" in params:
                if params["fast_window"] >= params["slow_window"]:
                    continue

            strategy = self.strategy_cls(**params)
            risk_manager = self.risk_manager_factory()
            engine = BacktestEngine(
                strategy=strategy,
                risk_manager=risk_manager,
                initial_cash=self.initial_cash,
            )

            try:
                bt_result = engine.run(df)
                metrics = bt_result["metrics"]
                final_equity = (
                    bt_result["equity_curve"]["equity"].iloc[-1]
                    if not bt_result["equity_curve"].empty
                    else self.initial_cash
                )

                row = {**params}
                row["final_equity"] = final_equity
                row["sharpe_ratio"] = metrics.get("sharpe_ratio", 0.0)
                row["total_return_pct"] = metrics.get("total_return_pct", 0.0)
                row["max_drawdown_pct"] = metrics.get("max_drawdown_pct", 0.0)
                row["annualized_volatility_pct"] = metrics.get(
                    "annualized_volatility_pct", 0.0
                )
                results.append(row)
            except Exception as e:
                row = {**params}
                row["final_equity"] = self.initial_cash
                row["sharpe_ratio"] = 0.0
                row["total_return_pct"] = 0.0
                row["max_drawdown_pct"] = 0.0
                row["error"] = str(e)
                results.append(row)

        res_df = pd.DataFrame(results)
        if res_df.empty:
            return res_df

        if target_metric not in res_df.columns:
            target_metric = "sharpe_ratio"

        res_df = res_df.sort_values(by=target_metric, ascending=False).reset_index(
            drop=True
        )
        return res_df
