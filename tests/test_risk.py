"""
Unit tests for Risk Management Engine.
"""

from src.risk.manager import RiskManager


def test_initial_state():
    rm = RiskManager(starting_equity=10000.0)
    assert rm.can_trade() is True
    assert rm.current_equity == 10000.0


def test_position_sizing_and_caps():
    rm = RiskManager(
        starting_equity=10000.0, risk_per_trade_pct=0.005, notional_cap_pct=0.10
    )
    # Entry at 100, stop at 95 (5% risk) + 0.2% fee = 5.2% risk
    size = rm.calculate_position_size(entry_price=100.0, stop_loss_price=95.0)
    # 0.5% of 10000 = $50 risk. Risk per unit = 5.2%. Notional = 50 / 0.052 ≈ $961.54
    # Max notional cap = 10% of 10000 = $1000.
    # $961.54 < $1000, so size should be around $961.54
    assert 950 <= size <= 970


def test_hard_halt():
    rm = RiskManager(starting_equity=10000.0, hard_halt_pct=0.10)
    assert rm.can_trade() is True
    rm.update_equity(8900.0)  # 11% drawdown
    assert rm.can_trade() is False
    assert rm.halted is True


def test_daily_brake():
    # The day starts at 10000 (the starting equity).
    rm = RiskManager(starting_equity=10000.0, daily_brake_pct=0.02)
    assert rm.can_trade() is True

    # Same day, equity drops to 9750 (2.5% down from the day start): brake on.
    rm.update_equity(9750.0)
    assert rm.can_trade() is False
    assert rm.daily_braked is True

    # Next UTC day starts at 9750: brake resets (RULES.md section 5, "that day").
    rm.update_equity(9750.0, is_new_day=True)
    assert rm.can_trade() is True
    assert rm.daily_braked is False
