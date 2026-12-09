# Backtesting Harness & Statistical Risk Hurdles Design

**Status:** Approved for Research Architecture  
**Author:** Quantitative Research & Strategy Engineering  
**Path:** `docs/research/backtest_harness_design.md`  

---

## 1. Executive Summary and Objectives

Quantitative trading strategies frequently fail when transitioned from historical backtests to live execution due to structural overfitting, data snooping, look-ahead bias, and unrealistic market impact assumptions. The primary objective of this document is to establish an unyielding, mathematically rigorous backtesting and validation framework for `TradeAgent_Project`.

This harness enforces:
1. **Strict Temporal Separation:** Train, validation, and test splits with purging and embargoing to eliminate information leakage from overlapping labels and serial correlation.
2. **Walk-Forward Cross-Validation (WFCV):** Dynamic out-of-sample evaluation mirroring real-world model retraining and parameter selection lifecycles.
3. **Anti-Overfitting Statistics:** Implementation of the Probability of Backtest Overfitting (PBO) and Deflated Sharpe Ratio (DSR) to penalize parameter trialism and multiple testing.
4. **Friction-Realistic Execution Modeling:** Granular transaction cost analysis (TCA), non-linear market impact (slippage), and latency simulation.

---

## 2. Dataset Partitioning, Purging, and Embargoing

Financial time series exhibit strong serial correlation, overlapping return horizons (e.g., triple-barrier labeling where labels span multiple bars), and non-stationarity. Standard $k$-fold cross-validation fails in finance because training sets contain information about validation sets.

### 2.1 Clean Train / Validation / Test Separation
* **Training Set ($D_{train}$):** Used exclusively for feature selection, hyperparameter optimization, and model parameter fitting.
* **Validation Set ($D_{val}$):** Used for model selection, stopping criteria, and tuning meta-parameters. To prevent selection bias, performance on $D_{val}$ must not be used to claim out-of-sample validity.
* **Test Set ($D_{test}$):** Held-out dataset untouched during all training and hyperparameter search phases. Evaluated exactly once per strategy lifecycle.

### 2.2 Purging and Embargoing (Lopez de Prado Methodology)
* **Purging:** Removing training observations whose label timestamps overlap with the prediction horizon of validation/test observations. If observation $i$ has a label horizon $[t_{i,0}, t_{i,1}]$ that overlaps with validation observation $j$'s timestamp $t_j$, observation $i$ is purged from the training set.
* **Embargoing:** Removing training observations that immediately *succeed* a validation/test period. Because financial time series exhibit serial correlation (volatility clustering, autoregressive residuals), post-test leakage occurs if training samples immediately follow test samples. An embargo percentage (typically 1% to 2% of total observations) is applied post-validation.

---

## 3. Walk-Forward Cross-Validation (WFCV)

To simulate production deployment where models are periodically re-calibrated on recent history and evaluated on subsequent unseen periods, we implement Combinatorial Purged Cross-Validation (CPCV) and Anchored Walk-Forward Cross-Validation.

### 3.1 Architecture of WFCV
1. **Expanding vs. Rolling Windows:**
   * *Expanding Window:* Incorporates all historical data from inception up to time $t$, ensuring long-term regime stability is captured.
   * *Rolling Window:* Maintains a fixed window length (e.g., 24 months) to adapt swiftly to structural regime shifts. Default configuration uses anchored expanding windows for macro/statistical arbitrage features and rolling windows for high-frequency volatility models.
2. **Combinatorial Purged Cross-Validation (CPCV):**
   * Divide the historical timeline into $N$ disjoint path segments.
   * Generate $\binom{N}{k}$ train/test path combinations where $k$ test groups are held out while purging overlapping data from the remaining $N-k$ training groups.
   * This generates multiple independent out-of-sample paths, avoiding path-dependent backtest overfitting.

---

## 4. Anti-Overfitting Metrics and Multiple Testing Controls

When $N$ parameter configurations or feature sets are tested, the probability that the best-performing strategy is genuinely alpha-generating—rather than the lucky winner of random noise—decays rapidly. We enforce two mandatory statistical hurdles prior to paper trading or live deployment.

### 4.1 Probability of Backtest Overfitting (PBO)
Developed by David Lopez de Prado and Michael Bailey, PBO evaluates the probability that an out-of-sample strategy performance ranks below the median of all tested configurations, given its in-sample rank.

* **Procedure:**
  1. Test $M$ parameter combinations across $S$ validation splits.
  2. Construct the in-sample performance matrix $K_{IS}$ and out-of-sample performance matrix $K_{OOS}$ (e.g., Sharpe ratios or out-of-sample returns).
  3. For each CPCV split combination, determine the optimal parameter set in-sample and record its actual rank out-of-sample.
  4. Compute the logit probability distribution of out-of-sample degradation.
* **Hurdle:** A strategy configuration is rejected if its estimated **PBO exceeds 0.05 (5%)**.

### 4.2 Deflated Sharpe Ratio (DSR)
The standard Sharpe Ratio is upwardly biased when selected from a family of $N$ tested strategies, and is sensitive to non-normal return distributions (skewness and excess kurtosis).

* **Mathematical Formulation:**
  The Deflated Sharpe Ratio computes the probability that the true Sharpe Ratio $\widehat{\text{SR}}$ is greater than zero, adjusted for the number of trials ($N$), sample length ($T$), skewness ($\gamma_3$), and kurtosis ($\gamma_4$).
  
  $$\text{DSR} = \Phi \left( \frac{(\widehat{\text{SR}} - \text{SR}^*) \sqrt{T-1}}{\sqrt{1 - \gamma_3 \widehat{\text{SR}} + \frac{\gamma_4 - 1}{4} \widehat{\text{SR}}^2}} \right)$$

  Where the expected maximum Sharpe Ratio $\mathbb{E}[\max(\text{SR})]$ across $N$ independent trials under the null hypothesis is approximated by:
  
  $$\mathbb{E}[\max(\text{SR})] \approx \sqrt{1} \left( (1 - \gamma) Z^{-1}\left(1 - \frac{1}{N}\right) + \gamma Z^{-1}\left(1 - \frac{1}{N e^{-1}}\right) \right)$$
  
  with $\gamma \approx 0.5772156649$ (Euler-Mascheroni constant) and $Z^{-1}$ being the inverse standard normal cumulative distribution function.

* **Hurdle:** A strategy must achieve a **DSR $\ge 0.95$** (corresponding to 95% statistical confidence that the Sharpe ratio is not a spurious result of multiple testing).

---

## 5. Transaction Costs, Slippage, and Execution Latency

Backtests that ignore execution frictions yield illusory profitability. All backtests within `TradeAgent_Project` must incorporate the following friction models.

### 5.1 Commission Structures
* **Centralized Exchanges (CEX):** Tiered maker/taker fee schedules (e.g., 0.02% maker, 0.05% taker for high-volume tiers; higher for retail tiers).
* **Decentralized Exchanges (DEX / AMM):** Fixed pool swap fees (e.g., 0.3% on Uniswap v2 style pools, or dynamic fee tiers on Uniswap v3) plus native gas costs.

### 5.2 Non-Linear Slippage and Market Impact Modeling
Market impact is modeled using the square-root law of market impact:

$$\text{Impact} = \sigma \cdot \left( \frac{\text{Order Size}}{\text{Average Daily Volume (ADV)}} \right)^\alpha \cdot \text{Volatility Factor}$$

where $\alpha \approx 0.5$ (empirically calibrated per asset class).
* **Spread Crossing:** Limit orders pay maker fees when resting on the book, but market orders (or limit orders crossing the spread) immediately incur half-spread penalty plus adverse selection markup.
* **Order Book Depth Penalties:** Orders exceeding a fraction of Level-2 book depth at the best bid/ask walk through subsequent price levels, generating cascading slippage.

### 5.3 Execution Latency Assumptions
* **Signal Latency:** Time elapsed from feature calculation to order dispatch (e.g., 50ms to 200ms depending on infrastructure).
* **Network & Matching Latency:** Round-trip time (RTT) to exchange collocation or gateway API endpoints. During high volatility intervals, execution latency is subjected to stochastic jitter, increasing the probability of unfilled limit orders or worse execution prices.

---

## 6. Implementation Standards and Governance

1. **Deterministic Execution:** Backtest code must be fully deterministic, using fixed random seeds and reproducing identical performance metrics across runs.
2. **Audit Trail:** Every strategy iteration must record:
   * Git commit hash of the codebase.
   * Parameter grid definition and total trial count $N$.
   * In-sample vs. out-of-sample performance metrics (Sharpe, Sortino, Max Drawdown, PBO, DSR).
   * Transaction cost assumptions.
3. **Review Gate:** Per `docs/development/WORKFLOW.md`, no strategy may be promoted to paper trading or live execution without human review (`ggkfoxalive`) verifying that PBO, DSR, and out-of-sample walk-forward validation hurdles have been successfully cleared.
