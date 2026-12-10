"""
Portfolio Risk Analytics Module.
Implements Value at Risk (VaR), Expected Shortfall (CVaR), and exposure limit validation helpers
per docs/risk/RULES.md.
"""

import math

import numpy as np
import pandas as pd


class PortfolioRiskAnalytics:
    """Computes portfolio risk metrics (VaR, Expected Shortfall) and validates risk/exposure limits."""

    @staticmethod
    def _convert_returns(returns: pd.Series | np.ndarray) -> np.ndarray:
        """Convert input returns to a clean numpy array, dropping NaNs."""
        if isinstance(returns, pd.Series):
            arr = returns.dropna().to_numpy()
        else:
            arr = np.asarray(returns, dtype=float)
            arr = arr[~np.isnan(arr)]
        return arr

    @staticmethod
    def _norm_ppf(p: float) -> float:
        """Rational approximation for standard normal inverse CDF (Beasley-Springer-Moro algorithm)."""
        if p <= 0.0 or p >= 1.0:
            raise ValueError("Probability p must be between 0 and 1 exclusive.")

        a = [
            -3.969683028665376e01,
            2.209460984245205e02,
            -2.759285104469687e02,
            1.383577518672690e02,
            -3.066479806614716e01,
            2.506628277459239e00,
        ]
        b = [
            -5.447609879822406e01,
            1.615858368580409e02,
            -1.556989798598866e02,
            6.680131188771972e01,
            -1.328068155288572e01,
        ]
        c = [
            -7.784894002430293e-03,
            -3.223964580411365e-01,
            -2.400758277161838e00,
            -2.549732539343734e00,
            4.374664141464968e00,
            2.938163982698783e00,
        ]
        d = [
            7.784695709041462e-03,
            3.224671290700398e-01,
            2.445134137142996e00,
            3.754408661907416e00,
        ]

        low = 0.02425
        high = 1.0 - low

        if p < low:
            q = math.sqrt(-2.0 * math.log(p))
            return (
                ((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]
            ) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
        elif p > high:
            q = math.sqrt(-2.0 * math.log(1.0 - p))
            return -(
                (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5])
                / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
            )
        else:
            q = p - 0.5
            r = q * q
            return (
                (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5])
                * q
                / ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4] * r + 1.0)
                if False
                else (
                    (
                        ((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r
                        + a[5]
                    )
                    * q
                )
                / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
            )

    @classmethod
    def calculate_historical_var(
        cls, returns: pd.Series | np.ndarray, confidence_level: float = 0.95
    ) -> float:
        """
        Calculate Historical Value at Risk (VaR) at the given confidence level.
        Returns the VaR as a positive fraction representing the maximum expected loss (magnitude).
        For example, a 95% historical VaR of 0.025 means a 5% chance of losing 2.5% or more.
        """
        arr = cls._convert_returns(returns)
        if arr.size == 0:
            return 0.0
        alpha = 1.0 - confidence_level
        var_return = np.percentile(arr, alpha * 100.0)
        return float(max(0.0, -var_return))

    @classmethod
    def calculate_historical_expected_shortfall(
        cls, returns: pd.Series | np.ndarray, confidence_level: float = 0.95
    ) -> float:
        """
        Calculate Historical Expected Shortfall (Conditional VaR / CVaR) at the given confidence level.
        Returns the expected loss magnitude given that the loss exceeds the historical VaR threshold.
        """
        arr = cls._convert_returns(returns)
        if arr.size == 0:
            return 0.0
        alpha = 1.0 - confidence_level
        var_threshold = np.percentile(arr, alpha * 100.0)
        tail_losses = arr[arr <= var_threshold]
        if tail_losses.size == 0:
            return float(max(0.0, -var_threshold))
        return float(max(0.0, -np.mean(tail_losses)))

    @classmethod
    def calculate_parametric_var(
        cls, returns: pd.Series | np.ndarray, confidence_level: float = 0.95
    ) -> float:
        """
        Calculate Parametric Value at Risk (VaR) assuming a normal distribution of returns.
        VaR = -(mu + z * sigma)
        """
        arr = cls._convert_returns(returns)
        if arr.size == 0:
            return 0.0
        mu = float(np.mean(arr))
        sigma = float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0
        if sigma == 0.0:
            return float(max(0.0, -mu))

        alpha = 1.0 - confidence_level
        z = cls._norm_ppf(alpha)
        var_value = -(mu + z * sigma)
        return float(max(0.0, var_value))

    @classmethod
    def calculate_parametric_expected_shortfall(
        cls, returns: pd.Series | np.ndarray, confidence_level: float = 0.95
    ) -> float:
        """
        Calculate Parametric Expected Shortfall (CVaR) assuming a normal distribution of returns.
        ES = -(mu - sigma * (phi(z) / (1 - confidence_level)))
        where z is the critical z-score at alpha = 1 - confidence_level.
        """
        arr = cls._convert_returns(returns)
        if arr.size == 0:
            return 0.0
        mu = float(np.mean(arr))
        sigma = float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0
        if sigma == 0.0:
            return float(max(0.0, -mu))

        alpha = 1.0 - confidence_level
        z = cls._norm_ppf(alpha)
        phi_z = (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * z * z)
        es_value = -(mu - sigma * (phi_z / alpha))
        return float(max(0.0, es_value))

    @staticmethod
    def validate_position_notional(
        position_notional: float, total_equity: float, max_notional_pct: float = 0.10
    ) -> tuple[bool, str]:
        """
        Validate position notional against the maximum notional equity cap (default 10% per RULES.md).
        Returns (is_valid, message).
        """
        if total_equity <= 0:
            return False, "Total equity must be greater than zero."
        notional_pct = position_notional / total_equity
        if notional_pct > max_notional_pct:
            return (
                False,
                f"Position notional {position_notional:.2f} ({notional_pct:.2%}) exceeds max allowed notional cap of {max_notional_pct:.2%} of equity.",
            )
        return True, "Position notional is within acceptable limits."

    @staticmethod
    def validate_trade_risk(
        position_risk_amount: float, total_equity: float, max_risk_pct: float = 0.005
    ) -> tuple[bool, str]:
        """
        Validate risk per trade against maximum allowed risk per trade (default 0.5% per RULES.md).
        Returns (is_valid, message).
        """
        if total_equity <= 0:
            return False, "Total equity must be greater than zero."
        risk_pct = position_risk_amount / total_equity
        if risk_pct > max_risk_pct:
            return (
                False,
                f"Trade risk amount {position_risk_amount:.2f} ({risk_pct:.3%}) exceeds max risk per trade of {max_risk_pct:.3%}.",
            )
        return True, "Trade risk is within acceptable limits."

    @staticmethod
    def validate_drawdown(
        current_equity: float, starting_equity: float, max_drawdown_pct: float = 0.10
    ) -> tuple[bool, str]:
        """
        Validate account drawdown against hard halt limit (default 10% drawdown from starting equity per RULES.md).
        Returns (is_valid, message).
        """
        if starting_equity <= 0:
            return False, "Starting equity must be greater than zero."
        drawdown = (starting_equity - current_equity) / starting_equity
        if drawdown >= max_drawdown_pct:
            return (
                False,
                f"Hard halt triggered: current drawdown {drawdown:.2%} meets or exceeds max drawdown limit of {max_drawdown_pct:.2%}.",
            )
        return True, "Drawdown is within safe limits."

    @staticmethod
    def validate_daily_drawdown(
        current_equity: float,
        day_start_equity: float,
        max_daily_brake_pct: float = 0.02,
    ) -> tuple[bool, str]:
        """
        Validate daily drawdown against daily brake limit (default 2% drop from day start per RULES.md).
        Returns (is_valid, message).
        """
        if day_start_equity <= 0:
            return False, "Day start equity must be greater than zero."
        daily_drawdown = (day_start_equity - current_equity) / day_start_equity
        if daily_drawdown >= max_daily_brake_pct:
            return (
                False,
                f"Daily brake triggered: daily drawdown {daily_drawdown:.2%} meets or exceeds daily brake limit of {max_daily_brake_pct:.2%}.",
            )
        return True, "Daily drawdown is within safe limits."
