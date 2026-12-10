"""
Unit tests for Portfolio Risk Analytics and Exposure Limits.
"""

import numpy as np
import pandas as pd

from src.risk.analytics import PortfolioRiskAnalytics


def test_historical_var_and_es():
    # Construct synthetic returns with known distribution
    returns = pd.Series([-0.05, -0.03, -0.01, 0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06])

    var_95 = PortfolioRiskAnalytics.calculate_historical_var(
        returns, confidence_level=0.95
    )
    es_95 = PortfolioRiskAnalytics.calculate_historical_expected_shortfall(
        returns, confidence_level=0.95
    )

    assert isinstance(var_95, float)
    assert isinstance(es_95, float)
    assert var_95 >= 0.0
    assert es_95 >= var_95  # Expected shortfall is at least as large as VaR


def test_parametric_var_and_es():
    returns = np.array(
        [0.01, -0.02, 0.015, -0.005, 0.02, -0.01, 0.005, -0.015, 0.01, 0.0]
    )

    var_99 = PortfolioRiskAnalytics.calculate_parametric_var(
        returns, confidence_level=0.99
    )
    es_99 = PortfolioRiskAnalytics.calculate_parametric_expected_shortfall(
        returns, confidence_level=0.99
    )

    assert isinstance(var_99, float)
    assert isinstance(es_99, float)
    assert var_99 >= 0.0
    assert es_99 >= var_99


def test_edge_cases_empty_or_zero():
    empty_returns = pd.Series([], dtype=float)
    assert PortfolioRiskAnalytics.calculate_historical_var(empty_returns) == 0.0
    assert (
        PortfolioRiskAnalytics.calculate_historical_expected_shortfall(empty_returns)
        == 0.0
    )
    assert PortfolioRiskAnalytics.calculate_parametric_var(empty_returns) == 0.0
    assert (
        PortfolioRiskAnalytics.calculate_parametric_expected_shortfall(empty_returns)
        == 0.0
    )

    constant_returns = np.zeros(10)
    assert PortfolioRiskAnalytics.calculate_parametric_var(constant_returns) == 0.0
    assert (
        PortfolioRiskAnalytics.calculate_parametric_expected_shortfall(constant_returns)
        == 0.0
    )


def test_exposure_limit_validation_helpers():
    # 1. Position Notional Validation (10% cap per RULES.md)
    valid_notional, msg1 = PortfolioRiskAnalytics.validate_position_notional(
        900.0, 10000.0, 0.10
    )
    assert valid_notional is True

    invalid_notional, msg2 = PortfolioRiskAnalytics.validate_position_notional(
        1100.0, 10000.0, 0.10
    )
    assert invalid_notional is False

    # 2. Trade Risk Validation (0.5% cap per RULES.md)
    valid_risk, msg3 = PortfolioRiskAnalytics.validate_trade_risk(40.0, 10000.0, 0.005)
    assert valid_risk is True

    invalid_risk, msg4 = PortfolioRiskAnalytics.validate_trade_risk(
        60.0, 10000.0, 0.005
    )
    assert invalid_risk is False

    # 3. Hard Halt Drawdown Validation (10% halt per RULES.md)
    valid_dd, msg5 = PortfolioRiskAnalytics.validate_drawdown(9500.0, 10000.0, 0.10)
    assert valid_dd is True

    halt_dd, msg6 = PortfolioRiskAnalytics.validate_drawdown(8900.0, 10000.0, 0.10)
    assert halt_dd is False

    # 4. Daily Brake Validation (2% drop per RULES.md)
    valid_daily, msg7 = PortfolioRiskAnalytics.validate_daily_drawdown(
        9900.0, 10000.0, 0.02
    )
    assert valid_daily is True

    brake_daily, msg8 = PortfolioRiskAnalytics.validate_daily_drawdown(
        9700.0, 10000.0, 0.02
    )
    assert brake_daily is False


def test_invalid_equity_inputs():
    assert PortfolioRiskAnalytics.validate_position_notional(100.0, 0.0)[0] is False
    assert PortfolioRiskAnalytics.validate_trade_risk(10.0, -100.0)[0] is False
    assert PortfolioRiskAnalytics.validate_drawdown(9000.0, 0.0)[0] is False
    assert PortfolioRiskAnalytics.validate_daily_drawdown(9800.0, -1.0)[0] is False
