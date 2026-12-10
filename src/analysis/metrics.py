"""
Institutional Performance Analytics and Metrics Module.
Implements Sharpe Ratio, Sortino Ratio, Maximum Drawdown & Drawdown Duration,
Win Rate, Loss Rate, and Profit Factor per BACKTEST_FRAMEWORK_SPEC.md.
"""

from typing import Any

import numpy as np
import pandas as pd


def calculate_returns_metrics(
    equity_curve: pd.DataFrame,
    initial_cash: float = 10000.0,
    periods_per_year: int = 8760,
    risk_free_rate: float = 0.0,
) -> dict[str, float]:
    """Calculate return and risk-adjusted metrics from an equity curve DataFrame."""
    if (
        equity_curve is None
        or equity_curve.empty
        or "equity" not in equity_curve.columns
    ):
        return {
            "total_return_pct": 0.0,
            "cagr_pct": 0.0,
            "annualized_volatility_pct": 0.0,
            "sharpe_ratio": 0.0,
            "sortino_ratio": 0.0,
            "max_drawdown_pct": 0.0,
            "max_drawdown_duration": 0,
        }

    equity = equity_curve["equity"]
    initial_equity = equity.iloc[0] if initial_cash is None else initial_cash
    final_equity = equity.iloc[-1]

    total_return = (
        (final_equity - initial_equity) / initial_equity if initial_equity > 0 else 0.0
    )

    # Returns series
    returns = equity.pct_change().fillna(0.0)

    # Annualized volatility
    volatility = returns.std() * np.sqrt(periods_per_year)

    # Sharpe Ratio
    mean_return_annual = returns.mean() * periods_per_year
    sharpe = (
        (mean_return_annual - risk_free_rate) / volatility if volatility > 0 else 0.0
    )

    # Sortino Ratio (downside deviation relative to target return 0)
    target_return = risk_free_rate / periods_per_year if periods_per_year > 0 else 0.0
    downside_diff = np.minimum(returns - target_return, 0.0)
    downside_std = np.sqrt(np.mean(downside_diff**2)) * np.sqrt(periods_per_year)
    sortino = (
        (mean_return_annual - risk_free_rate) / downside_std
        if downside_std > 0
        else 0.0
    )

    # Max Drawdown & Drawdown Duration
    rolling_max = equity.cummax()
    drawdown = (equity - rolling_max) / rolling_max
    max_drawdown = drawdown.min()

    # Drawdown duration: max consecutive periods where equity < rolling_max
    is_dd = drawdown < 0
    max_duration = 0
    current_duration = 0
    for in_dd in is_dd:
        if in_dd:
            current_duration += 1
            if current_duration > max_duration:
                max_duration = current_duration
        else:
            current_duration = 0

    # CAGR approximation
    cagr = 0.0
    if "timestamp" in equity_curve.columns and len(equity_curve) > 1:
        try:
            ts = pd.to_datetime(equity_curve["timestamp"])
            days = (ts.iloc[-1] - ts.iloc[0]).days
            if days > 0 and initial_equity > 0 and final_equity > 0:
                years = days / 365.25
                cagr = (final_equity / initial_equity) ** (1 / years) - 1.0
        except Exception:
            pass

    return {
        "total_return_pct": float(total_return * 100),
        "cagr_pct": float(cagr * 100),
        "annualized_volatility_pct": float(volatility * 100),
        "sharpe_ratio": float(sharpe),
        "sortino_ratio": float(sortino),
        "max_drawdown_pct": float(max_drawdown * 100),
        "max_drawdown_duration": int(max_duration),
    }


def calculate_trade_metrics(trades_df: pd.DataFrame) -> dict[str, Any]:
    """Calculate trade-level metrics (Win Rate, Loss Rate, Profit Factor) from trades DataFrame."""
    if trades_df is None or trades_df.empty or "action" not in trades_df.columns:
        return {
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "win_rate_pct": 0.0,
            "loss_rate_pct": 0.0,
            "profit_factor": 0.0,
            "gross_profit": 0.0,
            "gross_loss": 0.0,
        }

    open_buys = []
    trade_pnls = []

    for _, row in trades_df.iterrows():
        action = str(row.get("action", "")).upper()
        price = float(row.get("price", 0.0))
        units = float(row.get("units", 0.0))

        if action == "BUY":
            open_buys.append({"price": price, "units": units})
        elif action in ("SELL", "STOP_LOSS", "FORCE_CLOSE"):
            remaining_units = units
            while remaining_units > 0 and open_buys:
                buy = open_buys[0]
                matched = min(buy["units"], remaining_units)
                pnl = matched * (price - buy["price"])
                trade_pnls.append(pnl)
                buy["units"] -= matched
                remaining_units -= matched
                if buy["units"] <= 1e-9:
                    open_buys.pop(0)

    total_trades = len(trade_pnls)
    if total_trades == 0:
        return {
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "win_rate_pct": 0.0,
            "loss_rate_pct": 0.0,
            "profit_factor": 0.0,
            "gross_profit": 0.0,
            "gross_loss": 0.0,
        }

    winning_pnls = [p for p in trade_pnls if p > 0]
    losing_pnls = [p for p in trade_pnls if p < 0]

    winning_count = len(winning_pnls)
    losing_count = len(losing_pnls)
    win_rate = (winning_count / total_trades) * 100.0
    loss_rate = (losing_count / total_trades) * 100.0

    gross_profit = sum(winning_pnls)
    gross_loss = abs(sum(losing_pnls))

    if gross_loss > 0:
        profit_factor = gross_profit / gross_loss
    else:
        profit_factor = float("inf") if gross_profit > 0 else 0.0

    return {
        "total_trades": int(total_trades),
        "winning_trades": int(winning_count),
        "losing_trades": int(losing_count),
        "win_rate_pct": float(win_rate),
        "loss_rate_pct": float(loss_rate),
        "profit_factor": float(profit_factor),
        "gross_profit": float(gross_profit),
        "gross_loss": float(gross_loss),
    }


def calculate_performance_metrics(
    equity_curve: pd.DataFrame,
    trades: pd.DataFrame,
    initial_cash: float = 10000.0,
    periods_per_year: int = 8760,
    risk_free_rate: float = 0.0,
) -> dict[str, Any]:
    """Calculate comprehensive performance metrics (returns, risk, and trades)."""
    returns_metrics = calculate_returns_metrics(
        equity_curve, initial_cash, periods_per_year, risk_free_rate
    )
    trade_metrics = calculate_trade_metrics(trades)

    combined = {}
    combined.update(returns_metrics)
    combined.update(trade_metrics)
    return combined
