"""
Local Paper Execution Simulator.
Handles local simulation of order execution for paper trading and backtesting,
strictly enforcing RiskManager limits and PortfolioManager constraints.
Supports Market, Limit, Stop-Loss, and Take-Profit orders.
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
        self.pending_orders = []

    def execute_order(
        self,
        symbol: str,
        side: str,  # "BUY" or "SELL"
        quantity: float,
        price: float,
        stop_loss_price: float = 0.0,
        order_type: str = "MARKET",
        limit_price: float = 0.0,
        take_profit_price: float = 0.0,
    ) -> dict:
        """
        Execute or queue a paper order after verifying kill switch and risk limits.
        """
        self.kill_switch.verify_operational()

        if not self.risk_manager.can_trade():
            raise RuntimeError(
                "Execution blocked: RiskManager hard halt or daily brake is active."
            )

        order_type_upper = order_type.upper()
        side_upper = side.upper()

        # Validate sizing against risk rules if buying / opening position
        ref_price = price
        if order_type_upper == "LIMIT" and limit_price > 0:
            ref_price = limit_price

        if side_upper == "BUY" and stop_loss_price > 0:
            allowed_notional = self.risk_manager.calculate_position_size(
                ref_price, stop_loss_price
            )
            requested_notional = quantity * ref_price
            if requested_notional > allowed_notional * 1.001:  # small tolerance
                # Adjust quantity to fit allowed notional cap / risk
                quantity = allowed_notional / ref_price

        # Check execution conditions based on order type
        execute_immediately = False
        exec_price = price

        if order_type_upper == "MARKET":
            execute_immediately = True
            exec_price = price
        elif order_type_upper == "LIMIT":
            if limit_price <= 0:
                raise ValueError("Limit orders require a valid limit_price.")
            if side_upper == "BUY":
                if price <= limit_price:
                    execute_immediately = True
                    exec_price = limit_price
            else:  # SELL
                if price >= limit_price:
                    execute_immediately = True
                    exec_price = limit_price
        elif order_type_upper in ("STOP_LOSS", "STOP"):
            if stop_loss_price <= 0:
                raise ValueError("Stop-loss orders require a valid stop_loss_price.")
            if side_upper == "SELL":  # Stop loss sell (e.g. stop price below market)
                if price <= stop_loss_price:
                    execute_immediately = True
                    exec_price = stop_loss_price
            else:  # Stop loss buy
                if price >= stop_loss_price:
                    execute_immediately = True
                    exec_price = stop_loss_price
        elif order_type_upper in ("TAKE_PROFIT", "TP"):
            if take_profit_price <= 0:
                raise ValueError(
                    "Take-profit orders require a valid take_profit_price."
                )
            if side_upper == "SELL":  # Take profit sell (price above market)
                if price >= take_profit_price:
                    execute_immediately = True
                    exec_price = take_profit_price
            else:  # Take profit buy (price below market)
                if price <= take_profit_price:
                    execute_immediately = True
                    exec_price = take_profit_price
        else:
            raise ValueError(f"Unknown order_type: {order_type}")

        if execute_immediately:
            signed_qty = quantity if side_upper == "BUY" else -quantity
            fee = self.portfolio.execute_trade(symbol, signed_qty, exec_price)

            trade_record = {
                "symbol": symbol,
                "side": side_upper,
                "quantity": abs(quantity),
                "price": exec_price,
                "fee": fee,
                "notional": abs(quantity * exec_price),
                "order_type": order_type_upper,
                "status": "FILLED",
            }
            self.trade_history.append(trade_record)

            # Update risk manager equity after trade execution
            current_equity = self.portfolio.get_total_equity({symbol: exec_price})
            self.risk_manager.update_equity(current_equity)

            return trade_record
        else:
            # Queue as pending order
            pending_order = {
                "symbol": symbol,
                "side": side_upper,
                "quantity": abs(quantity),
                "price": price,
                "order_type": order_type_upper,
                "limit_price": limit_price,
                "stop_loss_price": stop_loss_price,
                "take_profit_price": take_profit_price,
                "status": "PENDING",
            }
            self.pending_orders.append(pending_order)
            return pending_order

    def process_price_update(self, symbol: str, current_price: float) -> list[dict]:
        """
        Check pending orders against current market price and execute triggered orders.
        """
        self.kill_switch.verify_operational()
        executed_trades = []
        remaining_pending = []

        for order in self.pending_orders:
            if order["symbol"] != symbol:
                remaining_pending.append(order)
                continue

            triggered = False
            exec_price = current_price
            order_type = order["order_type"]
            side = order["side"]

            if order_type == "LIMIT":
                limit_p = order["limit_price"]
                if side == "BUY" and current_price <= limit_p:
                    triggered = True
                    exec_price = limit_p
                elif side == "SELL" and current_price >= limit_p:
                    triggered = True
                    exec_price = limit_p
            elif order_type in ("STOP_LOSS", "STOP"):
                sl_p = order["stop_loss_price"]
                if side == "SELL" and current_price <= sl_p:
                    triggered = True
                    exec_price = sl_p
                elif side == "BUY" and current_price >= sl_p:
                    triggered = True
                    exec_price = sl_p
            elif order_type in ("TAKE_PROFIT", "TP"):
                tp_p = order["take_profit_price"]
                if side == "SELL" and current_price >= tp_p:
                    triggered = True
                    exec_price = tp_p
                elif side == "BUY" and current_price <= tp_p:
                    triggered = True
                    exec_price = tp_p

            if triggered:
                signed_qty = order["quantity"] if side == "BUY" else -order["quantity"]
                fee = self.portfolio.execute_trade(symbol, signed_qty, exec_price)

                trade_record = {
                    "symbol": symbol,
                    "side": side,
                    "quantity": order["quantity"],
                    "price": exec_price,
                    "fee": fee,
                    "notional": abs(order["quantity"] * exec_price),
                    "order_type": order_type,
                    "status": "FILLED",
                }
                self.trade_history.append(trade_record)
                executed_trades.append(trade_record)

                current_equity = self.portfolio.get_total_equity({symbol: exec_price})
                self.risk_manager.update_equity(current_equity)
            else:
                remaining_pending.append(order)

        self.pending_orders = remaining_pending
        return executed_trades
