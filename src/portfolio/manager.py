"""
Portfolio Management Module.
Tracks cash, asset holdings, positions, and total equity value.
"""


class PortfolioManager:
    def __init__(self, initial_cash: float, fee_pct: float = 0.002):
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: dict[str, float] = {}
        self.fee_pct = fee_pct

    def get_position(self, symbol: str) -> float:
        return self.positions.get(symbol, 0.0)

    def get_total_equity(self, current_prices: dict[str, float]) -> float:
        equity = self.cash
        for symbol, qty in self.positions.items():
            price = current_prices.get(symbol, 0.0)
            equity += qty * price
        return equity

    def execute_trade(self, symbol: str, quantity: float, price: float) -> float:
        """
        Execute a buy (quantity > 0) or sell (quantity < 0) trade.
        Returns the transaction fee charged.
        """
        notional = abs(quantity * price)
        fee = notional * self.fee_pct

        if quantity > 0:
            # Buy
            total_cost = notional + fee
            if self.cash < total_cost:
                raise ValueError(
                    f"Insufficient cash ({self.cash:.2f}) for trade cost ({total_cost:.2f})"
                )
            self.cash -= total_cost
            self.positions[symbol] = self.get_position(symbol) + quantity
        elif quantity < 0:
            # Sell
            current_qty = self.get_position(symbol)
            sell_qty = abs(quantity)
            if current_qty < sell_qty:
                raise ValueError(
                    f"Insufficient position ({current_qty}) to sell ({sell_qty})"
                )
            proceeds = notional - fee
            self.cash += proceeds
            self.positions[symbol] = current_qty - sell_qty
            if abs(self.positions[symbol]) < 1e-9:
                del self.positions[symbol]
        return fee
