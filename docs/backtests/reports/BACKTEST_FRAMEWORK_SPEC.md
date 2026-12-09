# Backtesting Framework & Simulation Specification

**Document Version:** 1.0.0  
**Status:** Approved Specification  
**Target Path:** `docs/backtests/reports/BACKTEST_FRAMEWORK_SPEC.md`  
**Scope:** Quantitative Evaluation Methodology, Performance Metrics, Friction Modeling, Anti-Overfitting Controls, and Lookahead Bias Prevention for `TradeAgent_Project`.

---

## 1. Executive Summary & Purpose

The purpose of this specification is to define the standardized engineering and statistical architecture for backtesting trading strategies within `TradeAgent_Project`. Historical backtests frequently exhibit inflated performance due to lookahead bias, unmitigated overfitting, data snooping, and unrealistic execution friction. This specification establishes mandatory protocols to ensure that any strategy evaluated in simulation reflects realistic live trading dynamics and statistical robustness.

---

## 2. Prevention of Lookahead Bias and Temporal Leakage

Financial time series data is highly susceptible to leakage if training and evaluation sets are split arbitrarily without accounting for temporal ordering and label horizons.

### 2.1 Train / Validation / Test Splitting
* **Training Dataset ($D_{train}$):** Used strictly for feature engineering, hyperparameter optimization, and parameter estimation.
* **Validation Dataset ($D_{val}$):** Used for model selection, stopping criteria, and tuning meta-parameters. Validation results must never be presented as out-of-sample performance.
* **Holdout Test Dataset ($D_{test}$):** Completely sequestered until final model freeze. Evaluated exactly once to determine real-world strategy viability.

### 2.2 Purging and Embargoing (Lopez de Prado Protocol)
* **Purging:** When generating labels spanning multiple bars (such as triple-barrier triple-touch labels spanning $[t_{i,0}, t_{i,1}]$), any training observation whose label interval overlaps with validation/test observation timestamps is purged from the training set.
* **Embargoing:** Immediately following a validation or test period, a temporal embargo (1% to 2% of total sample duration) is applied to remove subsequent training samples. This eliminates serial correlation leakage stemming from volatility clustering and autoregressive residual persistence.

---

## 3. Walk-Forward Cross-Validation (WFCV)

To mirror production lifecycles where models undergo periodic re-calibration and out-of-sample forward testing, `TradeAgent_Project` mandates Combinatorial Purged Cross-Validation (CPCV) and Anchored Walk-Forward Cross-Validation.

* **Expanding vs. Rolling Windows:** Anchored expanding windows are used for long-term statistical arbitrage and macro factor models. Rolling windows (e.g., fixed 24-month duration) are applied to high-frequency volatility models requiring adaptation to structural regime shifts.
* **Combinatorial Purged Cross-Validation:** Historical data is segmented into $N$ disjoint path groups, generating $\binom{N}{k}$ combinations where $k$ test groups are held out while purging overlapping labels from the remaining $N-k$ training groups. This eliminates path-dependent backtest overfitting.

---

## 4. Performance Metrics and Risk-Adjusted Evaluation

Strategy performance is evaluated across a comprehensive suite of risk-adjusted return metrics, computed on out-of-sample return series.

### 4.1 Core Return and Risk Metrics
* **Cumulative Return & Compound Annual Growth Rate (CAGR):** Absolute return growth normalized annually.
* **Annualized Volatility ($\sigma_{ann}$):** Standard deviation of period returns scaled by periods per year ($N_{periods}$):
  $$\sigma_{ann} = \sigma_{period} \cdot \sqrt{N_{periods}}$$
* **Sharpe Ratio (SR):** Excess return over risk-free rate ($R_f$) per unit of total risk:
  $$\text{SR} = \frac{\mathbb{E}[R - R_f]}{\sigma_{ann}}$$
* **Sortino Ratio:** Excess return per unit of downside risk (penalizing only negative returns below target minimum acceptable return $T_r$):
  $$\text{Sortino} = \frac{\mathbb{E}[R - R_f]}{\sigma_{downside}}$$
* **Calmar Ratio:** Ratio of annualized CAGR to Maximum Drawdown (MaxDD):
  $$\text{Calmar} = \frac{\text{CAGR}}{|\text{MaxDD}|}$$
* **Maximum Drawdown (MaxDD):** Peak-to-trough percentage decline over the entire equity curve trajectory.

### 4.2 Trade-Level Metrics
* **Win Rate:** Percentage of winning trades out of total closed trades.
* **Profit Factor:** Gross profits divided by gross losses ($> 1.5$ required for deployment consideration).
* **Expectancy:** Average dollar or percentage return per trade after accounting for transaction costs.

---

## 5. Execution Friction, Fee Structures, and Slippage Modeling

Backtests must incorporate conservative execution friction assumptions to avoid illusory profitability.

### 5.1 Fee Structures
* **Centralized Exchanges (CEX):** Tiered maker and taker fees modeled explicitly based on historical volume tiers (e.g., 0.02% maker, 0.05% taker).
* **Decentralized Exchanges (DEX / AMM):** Fixed pool swap fees (e.g., 0.3% standard AMM fee) plus prevailing network gas costs denominated in native chain tokens (SOL, ETH).

### 5.2 Non-Linear Slippage and Market Impact
Market impact is modeled using the square-root law of market impact:
$$\text{Impact} = \sigma \cdot \left( \frac{\text{Order Size}}{\text{Average Daily Volume (ADV)}} \right)^\alpha \cdot \text{Volatility Factor}$$
where $\alpha \approx 0.5$. Orders exceeding Level-2 order book depth at the best bid/ask incur book-walking penalties across adjacent price levels.

### 5.3 Latency Modeling
Signal generation latency (50ms–200ms) and network round-trip time (RTT) are simulated to account for stale quote execution and order slippage during high volatility spikes.

---

## 6. Statistical Overfitting Controls

To mitigate multiple testing bias and parameter trialism, two strict statistical hurdles must be cleared before promotion:

1. **Probability of Backtest Overfitting (PBO):** Evaluates the probability that an out-of-sample strategy performance ranks below the median of all tested configurations. **Hurdle: PBO $< 0.05$ (5%).**
2. **Deflated Sharpe Ratio (DSR):** Adjusts the Sharpe ratio for non-normal returns (skewness, kurtosis), sample length ($T$), and number of trials ($N$). **Hurdle: DSR $\ge 0.95$ (95% confidence).**

---

## 7. Governance, Audit Trail, and Promotion Gates

1. **Deterministic Execution:** Backtests must utilize fixed random seeds ensuring 100% reproducibility across environments.
2. **Mandatory Audit Artifacts:** Every backtest run must record the git commit hash, parameter grid definition, in-sample vs out-of-sample performance metrics, PBO, DSR, and transaction cost assumptions.
3. **Review Gate:** Per `docs/development/WORKFLOW.md`, no strategy may advance to paper trading without human sign-off (`ggkfoxalive`) verifying that all backtest framework hurdles have been successfully cleared.
