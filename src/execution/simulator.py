"""
Local Paper Execution Simulator.
Handles local simulation of order execution for paper trading and backtesting,
strictly enforcing RiskManager limits and PortfolioManager constraints.
No network order path, no live keys.
"""

from src.portfolio.manager import PortfolioManager
from src.risk.kill_switch import KillSwitch
from src.risk.manager import RiskManager


class PaperExecutionSimulator:
    def __init__(self, portfolio: PortfolioManager, risk_manager: RiskManager):
        self.portfolio = portfolio
        self.risk_manager = risk_manager
        self.kill_switch = KillSwitch()
        self.trade_history = []

    def execute_order(
        self,
        symbol: str,
        side: str,  # "BUY" or "SELL"
        quantity: float,
        price: float,
        stop_loss_price: float = 0.0,
    ) -> dict:
        """
        Execute a paper order after verifying kill switch and risk limits.
        """
        self.kill_switch.verify_operational()

        if not self.risk_manager.can_trade():
            raise RuntimeError(
                "Execution blocked: RiskManager hard halt or daily brake is active."
            )

        # Validate sizing against risk rules if buying
        if side.upper() == "BUY" and stop_loss_price > 0:
            allowed_notional = self.risk_manager.calculate_position_size(
                price, stop_loss_price
            )
            requested_notional = quantity * price
            if requested_notional > allowed_notional * 1.001:  # small tolerance
                # Adjust quantity to fit allowed notional cap / risk
                quantity = allowed_notional / price

        signed_qty = quantity if side.upper() == "BUY" else -quantity
        fee = self.portfolio.execute_trade(symbol, signed_qty, price)

        trade_record = {
            "symbol": symbol,
            "side": side.upper(),
            "quantity": abs(quantity),
            "price": price,
            "fee": fee,
            "notional": abs(quantity * price),
        }
        self.trade_history.append(trade_record)

        # Update risk manager equity after trade execution
        current_equity = self.portfolio.get_total_equity({symbol: price})
        self.risk_manager.update_equity(current_equity)

        return trade_record
