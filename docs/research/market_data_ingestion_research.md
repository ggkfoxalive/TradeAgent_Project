# Market Data Ingestion Pipeline & Vendor Cost Research

**Status:** Approved for Research Architecture  
**Author:** Quantitative Research & Architecture Engineering  
**Path:** `docs/research/market_data_ingestion_research.md`  

---

## 1. Executive Summary and Objectives

Trading agent systems require a robust, multi-layered data ingestion pipeline that seamlessly transitions between historical backtesting, real-time streaming, and periodic polling without coupling core strategy and execution logic to specific vendor APIs. 

In alignment with project architectural decisions (`docs/architecture/DECISIONS.md`), this document evaluates market data sources, API capabilities, free tier limits, cost structures, and pipeline architecture for `TradeAgent_Project`.

---

## 2. Multi-Layered Data Ingestion Architecture

```
                               ┌─────────────────────────┐
                               │     CoinGecko API       │ (Fundamentals, Sentiment,
                               │ (Global, Market Caps)   │  Categories, Cross-Validation)
                               └────────────┬────────────┘
                                            │
┌─────────────────────────┐                 ▼                 ┌─────────────────────────┐
│   Binance Public API    │        ┌─────────────────┐        │   CCXT / Exchange WS    │
│    (Historical Klines   │───────>│  Normalization  │<───────│ (Real-Time Order Books  │
│     1h / 5m Spot)       │        │     Layer       │        │  & Live Price Streams)  │
└─────────────────────────┘        └────────┬────────────┘        └─────────────────────────┘
                                            │
                                            ▼
                               ┌─────────────────────────┐
                               │  In-Memory Event Bus &  │
                               │  Parquet Storage Cache  │
                               └─────────────────────────┘
```

1. **Historical Backtesting Layer:** Fetches and caches high-fidelity OHLCV candles and order book snapshots from public historical sources (Binance Spot public APIs / Binance Vision) into local Parquet files, strictly adhering to temporal separation and walk-forward validation rules (`docs/research/backtest_harness_design.md`).
2. **Real-Time Streaming & Monitoring Layer:** Leverages lightweight WebSocket connections and scheduled polling workers to stream live prices and order book updates into an in-memory event bus/caching layer, decoupling exchange network I/O from the decision-making execution engine.
3. **Unified Normalization Layer:** Sits directly above data sources to translate raw exchange-specific payloads (Binance klines, CoinGecko market stats, CCXT tickers) into standardized internal data structures (`OHLCVBar`, `OrderBookSnapshot`, `TradeTick`), guaranteeing schema consistency across the entire agent lifecycle.

---

## 3. CoinGecko API: Capabilities, Free Tiers, and Cost Evaluation

### 3.1 Free Tier (Demo Plan) Limits & Features
* **Rate Limits:** Typically 30 calls per minute (RPM) for public Demo API keys.
* **Historical Data Depth:** 
  * Coin market charts (`/coins/{id}/market_chart`) support daily and hourly intervals for historical ranges up to `max`.
  * Coin historical snapshots (`/coins/{id}/history`) provide daily aggregate metrics (market cap, total volume, price) at a specific date `YYYY-MM-DD`.
* **Order Books & Sub-Hourly Granularity:** 
  * **Limitation:** CoinGecko free tier does *not* provide raw order book snapshots, Level-2 depth, or sub-hourly (1-minute / 5-minute) historical OHLCV candles. CoinGecko OHLC endpoint (`/coins/{id}/ohlc`) provides daily or hourly candles only.
* **Cost:** Free of charge under Demo tier limits.

### 3.2 Role in `TradeAgent_Project`
Per `docs/architecture/DECISIONS.md`, CoinGecko is designated for **fundamental metadata, sentiment metrics, token categorization, global market capitalization trends, and cross-reference validation**, rather than primary high-frequency OHLCV backtesting candles.

---

## 4. Historical Backtesting Data Sources (Binance Spot & CCXT)

### 4.1 Binance Public Spot API & Binance Vision
* **Instrument:** BTC/USDT spot pair (Primary asset per architectural decisions).
* **Timeframes:** 1-hour (default first timeframe) and 5-minute candles available historically from July 14, 2017 (`2017-07-14`).
* **Cost & Authentication:** Free; `GET /api/v3/klines` requires no API key.
* **Rate Limits:** IP limit of 6,000 request weight per minute (kline request weight = 2).
* **Storage:** Stored locally in partitioned Parquet files (`data/cache/`), stored outside git as mandated by repository policies.

---

## 5. Real-Time Execution & Live Data Sources

### 5.1 Free Options for Live Data
1. **Binance Public WebSocket Streams:**
   * **Endpoints:** `wss://stream.binance.com:9443/ws` or `wss://stream.binance.com:9443/stream`.
   * **Capabilities:** Real-time trade ticks, 1-second/1-minute klines, partial book depth (L2 ticker streams), and mini-ticker streams without authentication or cost.
2. **CCXT Library Unified WebSocket & REST Wrappers:**
   * Provides unified abstraction across dozens of spot and derivatives exchanges, supporting both REST polling fallback and WebSocket streaming where supported.

---

## 6. Repository Rules and Compliance

All data ingestion implementations within `TradeAgent_Project` must comply with:
* **Python Standards:** Python 3.12, formatted and checked via Ruff (`py -m ruff format .` and `py -m ruff check --fix .`).
* **Git & Workflow Policy:** Branch from `main`, open a pull request, never commit directly to `main`, ensure no `.env` files or secret keys are added (`docs/development/WORKFLOW.md`).
* **Risk & Architecture Rules:** Adhere strictly to `docs/architecture/DECISIONS.md` and `docs/risk/RULES.md`.
