"""
Risk Management Engine.
Enforces rules defined in docs/risk/RULES.md:
- 0.5% max risk per trade
- 10% notional equity cap
- 2% daily drawdown brake
- 10% hard equity halt
"""


class RiskManager:
    def __init__(
        self,
        starting_equity: float,
        risk_per_trade_pct: float = 0.005,
        notional_cap_pct: float = 0.10,
        daily_brake_pct: float = 0.02,
        hard_halt_pct: float = 0.10,
        fee_pct: float = 0.002,
    ):
        self.starting_equity = starting_equity
        self.current_equity = starting_equity
        self.daily_start_equity = starting_equity
        self.risk_per_trade_pct = risk_per_trade_pct
        self.notional_cap_pct = notional_cap_pct
        self.daily_brake_pct = daily_brake_pct
        self.hard_halt_pct = hard_halt_pct
        self.fee_pct = fee_pct
        self.halted = False
        self.daily_braked = False

    def update_equity(self, new_equity: float, is_new_day: bool = False):
        self.current_equity = new_equity
        if is_new_day:
            self.daily_start_equity = new_equity
            self.daily_braked = False

        # Check hard halt (10% down from starting equity)
        if (
            self.starting_equity - self.current_equity
        ) / self.starting_equity >= self.hard_halt_pct:
            self.halted = True

        # Check daily brake (2% down from day start)
        if (
            self.daily_start_equity - self.current_equity
        ) / self.daily_start_equity >= self.daily_brake_pct:
            self.daily_braked = True

    def can_trade(self) -> bool:
        if self.halted or self.daily_braked:
            return False
        return True

    def calculate_position_size(
        self, entry_price: float, stop_loss_price: float
    ) -> float:
        if not self.can_trade():
            return 0.0

        # Risk amount in currency (0.5% of equity)
        allowed_risk_amount = self.current_equity * self.risk_per_trade_pct

        # Distance to stop loss including round-trip fee impact
        price_risk_pct = abs(entry_price - stop_loss_price) / entry_price + self.fee_pct
        if price_risk_pct <= 0:
            return 0.0

        # Position size in notional value based on risk
        risk_based_notional = allowed_risk_amount / price_risk_pct

        # Notional cap (10% of equity)
        max_allowed_notional = self.current_equity * self.notional_cap_pct

        final_notional = min(risk_based_notional, max_allowed_notional)
        return final_notional
