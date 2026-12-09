# Research Note: Time-Series Momentum and Trend-Following Strategies

**Status:** Approved / Research Phase  
**Author:** TradeAgent Research  
**Date:** 2026-12-07  
**Scope:** Systematic trend-following / time-series momentum (TSM) architecture for liquid crypto and digital asset universes.

---

## 1. Executive Summary

Time-series momentum (TSM) — commonly known as trend following — posits that an asset's past return is a positive predictor of its future return over intermediate horizons (1 to 12 months). Unlike cross-sectional momentum (relative outperformance within a peer group), TSM evaluates each asset on an absolute basis against a zero benchmark (or cash hurdle rate). 

This research note establishes the core signal generation, volatility-adjusted position sizing, risk management overlays, and execution guidelines for TradeAgent's trend-following strategy module.

---

## 2. Economic Rationale & Behavioral Foundation

Trend following persists across asset classes (equities, commodities, foreign exchange, and crypto) due to structural, behavioral, and institutional frictions:
- **Underreaction to News:** Investors suffer from anchoring and conservatism bias, initially underreacting to fundamental shifts in demand or network adoption.
- **Feedback Loops & Liquidity Flows:** Price appreciation attracts momentum traders, algorithmic breakout strategies, and capital inflows, creating self-reinforcing trends.
- **Institutional Mandates:** Rebalancing rules, stop-loss mechanisms, and risk limits force institutional participants to accumulate winners gradually and liquidate losers, extending trending phases.

---

## 3. Signal Generation Framework

We define two primary complementary signal generation methods to avoid reliance on a single indicator:

### A. Time-Series Momentum (Return Sign & Magnitude)
For asset $i$ at time $t$ over lookback window $lookback$ (e.g., $L \in \{60, 180, 250\}$ trading days):
$$R_{i, t, L} = \frac{P_t - P_{t-L}}{P_{t-L}}$$
The raw signal $S_{i, t}$ is:
$$S_{i, t} = \text{sign}(R_{i, t, L})$$
To filter out choppy or mean-reverting noise, we require confirmation via moving average slope or filter thresholds.

### B. Dual Moving Average Crossover with Trend Filter
- **Fast EMA:** 50-day Exponential Moving Average ($EMA_{50}$)
- **Slow SMA / EMA:** 200-day Moving Average ($MA_{200}$)
- **Trend Filter:** Asset price must exceed the 200-day moving average ($P_t > MA_{200}$) to allow long positions; short positions are disabled or restricted in early asymmetric crypto asset allocations.

---

## 4. Volatility-Adjusted Position Sizing

Equal-weighting volatile and stable assets leads to portfolio risk concentration in high-volatility instruments. We implement **inverse volatility sizing** combined with a portfolio risk budget.

1. **Daily Volatility Estimation:** Exponentially Weighted Moving Average (EWMA) of daily returns with a span of 30 days ($\sigma_{i, t}$).
2. **Target Risk Allocation:** Each asset is sized inversely to its volatility to equalize risk contribution:
   $$\text{Weight}_{i, t} \propto \frac{1}{\sigma_{i, t}}$$
3. **Leverage and Capital Constraints:** Total gross leverage is capped at $1.0\times$ (no uncollateralized borrowing) unless explicitly approved under strict risk governance rules (`docs/risk/RULES.md`).

---

## 5. Risk Management & Stop-Loss Overlays

- **Trailing Stop-Loss:** Each position maintains an automated trailing stop set at $2.5 \times \text{ATR}_{14}$ (Average True Range) below the highest close since entry.
- **Maximum Drawdown Circuit Breaker:** If total portfolio drawdown exceeds 15% from peak equity, position sizing scales down by 50%; at 20% drawdown, all trading halts until manual review.
- **Correlation & Concentration Limits:** Maximum allocation to any single asset is capped at 25% of total portfolio value.

---

## 6. Backtesting & Validation Roadmap

1. **Out-of-Sample Testing:** Evaluate parameters across distinct market regimes (bull runs, range-bound consolidation, prolonged bear markets).
2. **Multiple Testing Adjustments:** Apply the Deflated Sharpe Ratio (DSR) and Probability of Backtest Overfitting (PBO) framework outlined in `docs/research/backtest_harness_design.md` prior to any consideration of live execution.
3. **Execution Friction Simulation:** Incorporate realistic bid-ask spread crossing, tiered exchange fees (e.g., 0.05% maker / 0.10% taker), and quadratic market impact models.

---

## 7. Open Questions & Next Steps

1. Optimal lookback blend (combining short-term 20-day momentum with medium-term 200-day trend).
2. Funding rate drag considerations if trading perpetual swap contracts.
3. Integration with the mandatory software kill switch (`docs/risk/STOP_PROCEDURE.md`).
