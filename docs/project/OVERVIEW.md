Status: Draft
Updated: 2026-12-07
Owner: unassigned

# Project basics — proposal

This file proposes four choices. It does not decide them. An approved repository maintainer accepts, edits, or rejects each entry in `docs/architecture/DECISIONS.md`. The author of the pull request does not merge it. Until "PROPOSED" is removed from those entries, this file is not an instruction.

No code, adapter, indicator, strategy, or backtest follows from this file. Approval of the working policy is not a backlog.

## How to read a gap

A factual claim about a data vendor is either linked below or marked **not sourced**. An unsourced limit, date, rate, fee, or licence term is not a fact. Do not fill those cells from memory before merge.

Bar counts in the timeframe section are arithmetic under a stated assumption. They are not a claim about how many bars a vendor actually stores.

## Open point before merge

`docs/development/WORKFLOW.md` section 10 says research notes live under `docs/strategies/ideas/`. The issue for this step names this path, `docs/project/OVERVIEW.md`. The policy says that if the issue and an Approved document disagree, the document wins, and the writer asks rather than guesses. That question was raised. This file follows the issue path because that is the deliverable the issue names. An approved repository maintainer should confirm the path before merge. If the policy path wins, move this text; do not keep two copies.

Who may accept this proposal is also unsettled inside the Approved texts, and this draft does not pick a side by hardcoding a name. The newest entry in `DECISIONS.md` (2026-12-07, decentralized approval) says an approved git user may approve decisions, and rejects restricting that approval to one hardcoded name. `WORKFLOW.md` section 5 and the prose of section 9 say the same for merge and for the decisions a person keeps: an approved repository maintainer, and not the author of the pull request. Older Approved lines still name one account: the "Who merges" entry, the box at the end of section 9, and section 12 items 1 and 4. Those lines were not edited in the same change. This proposal follows the newer rule. Reconciling the older lines is a policy change, not part of this diff.

## 1. Market and instruments

The first market is one series, not a universe. A later study can add pairs. This proposal does not choose a strategy.

### BTC/USDT spot — recommended

One pair, quoted in USDT, spot rather than a contract. The backtest must model the trading fee on entry and on exit. It does not model a funding payment, because a spot position has no funding leg. It does not model an equity session, a corporate action, or a contract expiry.

Cost of the data is a property of the source in section 2, not of the pair name. History length, gaps, and an API key are also properties of that source. They are not sourced yet. See section 2.

What the backtest must still model even on spot: the fee, and any spread or missing bar the later test design names. This proposal does not set those numbers.

### BTC perpetual — rejected for the first cut

A perpetual is a different instrument. The backtest must model the trading fee and the funding payment. Funding is not a fee. Leaving it out would make a later report incomplete under the policy's rule for backtest reports. That rule is a constraint, not permission to start the report.

Choose this instead if the instrument the project will eventually study is a perpetual. In that case, spot candles are the wrong series, and this recommendation should be reversed before any adapter is written.

### Several crypto spot pairs — rejected for the first cut

More than one pair is a universe decision: which pairs, what to do when one pair has a gap the others do not, and whether the fee schedule is the same. That is a later entry. It is not required to choose a language or a first timeframe.

### Stocks or ETFs — rejected for the first cut

A stock or ETF series needs a session calendar, corporate actions, and a vendor that is not the crypto venue in section 2. That is a second data problem before any code exists. It is not a claim that those markets are unsuitable later.

### What would change the recommendation

Reverse the spot choice if the intended instrument is a perpetual, or if the first question is a stock or ETF. Add pairs only in a later decision, after one series can be read.

## 2. Historical data source

The recommended market is BTC/USDT spot. The source has to be able to supply candles for that market at the timeframes in section 3, including 5 minutes as an option even though 1 hour is the recommended first timeframe.

Four facts are required for every option before this proposal can pass the issue: earliest available date for BTC/USDT at the chosen timeframe, whether an API key is needed for historical candles, the rate limit, and the terms-of-use restriction on storing or redistributing the data. Each fact needs a link. The table says **not sourced** where that link was not fetched. Do not treat a blank as permission.

### Binance public spot candles — recommended

This is the candle printed by the venue where BTC/USDT spot trades. The series a backtest needs is open, high, low, close, and volume at one timeframe, not an index averaged across venues. The figures below are the notes supplied on 2026-12-07. This session did not re-open the pages.

| Fact | Status |
| --- | --- |
| Earliest date for BTC/USDT at 1h, and at 5m | 2017-07-14 for both intervals, from the start of the venue archive. [Binance Vision](https://data.binance.vision/) |
| API key required for historical candles | No. `GET /api/v3/klines` is documented as security type `NONE`. [Spot API docs](https://binance-docs.github.io/apidocs/spot/en/) |
| Rate limit | Request weight 2 for that kline call. IP limit 6,000 request weight per minute. [Spot API docs](https://binance-docs.github.io/apidocs/spot/en/) |
| Terms on storing or redistributing | Private study and storage of the historical candles is recorded as allowed. Commercial redistribution, unlicensed public redistribution, or offering the raw candles as a service to others is recorded as not allowed. [Binance Vision](https://data.binance.vision/) |
| Cost of the candle request | No key and no fee on the public kline call. The trading fee is in section 3. |
| Gaps | not measured; no sample was downloaded |

Store the candles outside git. Do not request an API key for this row. If a later read of the linked terms forbids storing the candles for a private study, this option fails and must be rewritten.

### CoinGecko — rejected as the first candle source

Assessed only from the connected CoinGecko SDK reference on 2026-12-07. The public documentation site was not fetched. No sample was downloaded. No key was requested.

What that reference shows:

- `GET /coins/{id}/ohlc` (`client.coins.ohlc.get`) takes `days` of `1`, `7`, `14`, `30`, `90`, `180`, `365`, or `max`, and an optional `interval` of `daily` or `hourly`. The documented payload is a list of `[timestamp, open, high, low, close]`. Volume is not in that tuple. The interval enum has no `5m`, `15m`, or `4h`.
- `GET /coins/{id}/ohlc/range` takes `interval` of `daily` or `hourly` only.
- `GET /coins/{id}/market_chart` can take `interval` of `1m`, `5m`, `hourly`, or `daily`, but the documented payload is `prices`, `market_caps`, and `total_volumes`, not OHLC.
- On-chain pool and token OHLCV (`/onchain/networks/{network}/pools/{pool_address}/ohlcv/{timeframe}` and the token equivalent) can aggregate minutes by `1`, `5`, or `15`. The documented `limit` maximum is 1000. That is a DEX pool or token series, not the Binance spot candle for BTC/USDT.

| Fact | Status |
| --- | --- |
| Earliest date for BTC/USDT 1h venue candles | not applicable; this endpoint is a coin OHLC in a quote currency, not a venue candle. Earliest timestamp for `bitcoin` was not requested. |
| API key | not tested. The SDK reference includes a key-usage method and names demo and pro key variables. That does not prove whether `/coins/{id}/ohlc` answers without a key. |
| Rate limit | not sourced. The key-usage method reports a plan-specific requests-per-minute figure. This draft does not copy an account quota. |
| Terms on storing or redistributing | not sourced |
| Cost | not sourced. A paid plan may exist. This task does not open one. |
| Gaps and quality | a coin OHLC is not one order book. Aggregation method was not in the method reference retrieved here. |

Rejected because the candle endpoint that was documented does not offer the 5-minute option, does not offer 15-minute or 4-hour candles, and does not document volume on the OHLC tuple. The on-chain OHLCV path is a different market.

### Hyperliquid — not assessed

No documentation page was fetched. Earliest date, API key, rate limit, terms, cost, and whether a BTC/USDT spot candle exists there are all **not sourced**. A perpetual venue is the wrong primary source for the recommended spot pair unless a linked page shows that it publishes that spot history. This option is not rejected on a rumour. It is unused until someone can link those four facts without opening an account.

### Paid vendor — rejected for this step

A paid vendor needs a contract or a key before its history, quality, and licence can be checked. This task forbids creating an account or requesting a key. Cost, earliest date, rate limit, and redistribution terms are **not sourced**. Revisit only if the venue's own terms, once linked, forbid storing the candles for a private study.

### What would change the recommendation

Drop Binance public candles if the linked terms forbid storing them, if the linked history does not cover the span the later test needs, or if the linked page shows that historical candles require a key this task cannot request. Switch to a sourced alternative only after that alternative has the same four linked facts. Do not switch to CoinGecko's coin OHLC to avoid the missing links. That endpoint does not match the timeframe set.

## 3. First candle timeframe

Crypto spot has no session close. The counts below assume 24 hours a day and three years as `3 × 365 = 1,095` days. They are an upper count of clock bars, not a count of bars a vendor stores. A leap day in the span adds 288 bars at 5 minutes, 96 at 15 minutes, 24 at 1 hour, 6 at 4 hours, and 1 at 1 day.

Bars per day are `24 × 60 / minutes`, or `24 / hours` for hourly and coarser bars.

| Timeframe | Bars per day | Bars in 1,095 days |
| --- | ---: | ---: |
| 5m | 288 | 315,360 |
| 15m | 96 | 105,120 |
| 1h | 24 | 26,280 |
| 4h | 6 | 6,570 |
| 1d | 1 | 1,095 |

About 315,000 bars at 5 minutes is the figure to quote. The exact product is 315,360.

### 5m

Included because a finer bar was requested as an option. It is about twelve times the 1-hour count (`315,360 / 26,280 = 12`). Storage stays outside git either way. The cost is the adapter and the review surface, not a file in the repository. Fee drag relative to the bar is a later measurement. This proposal does not estimate it.

### 15m

Four times the 1-hour count (`105,120 / 26,280 = 4`). Still a fine bar to store and review before a reader exists.

### 1h — recommended

Small enough to see more than one bar per day, large enough that the first reader is not a 300,000-row problem. 26,280 bars in the three-year count above.

### Coarser than 1h (4h or 1d)

6,570 bars at 4 hours, or 1,095 at 1 day. Either can be derived later by aggregating 1-hour candles, if the 1-hour series exists. Starting here throws away the finer bar before anyone has asked an intraday question. A daily bar also hides the fee inside a wide bar. The fee still has to be stated. See below.

### Round-trip fee

For the recommended market, BTC/USDT spot, a round trip is one entry and one exit. The percentage the issue asks for is the venue's trading fee on the way in plus the venue's trading fee on the way out, as a percentage of notional. The conservative reading is taker plus taker, until a later decision says otherwise. Funding is not added, because the recommended instrument is spot.

For the standard spot tier, without a BNB reduction, the supplied schedule is 0.100% maker and 0.100% taker. Taker plus taker is 0.200% of notional. Funding is not included. Source: [Binance spot fee schedule](https://www.binance.com/en/fee/tradingFee), supplied 2026-12-07. This session did not re-open that page. A later decision can replace taker plus taker with another pair of rates from that same schedule.

### What would change the recommendation

Make 5 minutes the first timeframe if the first question is execution finer than 15 minutes. Make 15 minutes the first timeframe if the question is intraday but not finer than 15 minutes. Do not start at 4 hours or 1 day in order to shrink the file. Those bars can be aggregated from 1 hour later.

## 4. Language and tooling

No dependency is added by this proposal. Nothing here opens a network connection to an exchange. When the first code exists, its pull request names the install, run, and test commands in `AGENTS.md`. Not before.

### Python 3.12, uv, pytest, ruff — recommended

One language for the later reader, the tests, and the reports. `uv` is the installer and locker. `pytest` is the test runner. `ruff` is the linter and formatter. The first pull request that adds code also adds the lockfile and the commands. This choice does not add those files now.

Trade-off: one extra tool (`uv`) on the machine, against a single lockfile. Cost in money is zero if the tools stay the public installers. No API key is involved. Licence texts of the tools were not fetched for this draft; pinning them is part of the first code change, not this proposal.

### Python with pip and venv — rejected as the default

Fewer tools. `requirements.txt` without a lock drifts. Acceptable if `uv` cannot be installed on the machine that will run the first code. That fact was not checked.

### TypeScript / Node — rejected for the first cut

Use this if the first code has to be an existing TypeScript client. It was not. A second language beside a Python research path splits the program the policy just refused to split. This is not a claim that TypeScript cannot read a candle.

### What would change the recommendation

Switch to pip and venv if `uv` is blocked on the machine. Switch to TypeScript only if the first real code is already TypeScript. Do not add a network client, an exchange SDK, or a key as part of adopting the language.

## What this proposal refuses

- Any result figure, curve, or illustration of a result. None of those belong here.
- A secret, a key, an account name, or a wallet address.
- A download of candles into the repository. Bulk data stays outside git.
- An order path, a paper-trading flag, or a live endpoint. The policy's trading-safety section is a constraint, not a task. `docs/risk/STOP_PROCEDURE.md` is Approved, but its venue table and rehearsal are still pending, so it is not yet fully activated as the required order-path stop. This proposal does not fill that note and does not treat it as the required document.
- A strategy, a universe, a fee number, or a validation hurdle taken from `docs/research/trend_following.md` or `docs/research/backtest_harness_design.md`. The first is Draft. The second is marked "Approved for Research Architecture", which is not one of the three statuses in section 3, so it is not an instruction. Neither file is a reason to change the four recommendations here.
- A second copy of this text under `docs/strategies/ideas/` unless the path question in the opening is resolved that way. One file.

## Source list

Claims above that are arithmetic use the formula in section 3. They have no external link because they are products, not vendor facts.

| Claim | Source | Retrieved |
| --- | --- | --- |
| Research notes are assigned to `docs/strategies/ideas/`. Agents follow only `Status: Approved`. GitHub is the knowledge base. A backtest report is not a result unless it states fees and, where the instrument has it, funding. A simulated result is never described as a trading result. An approved repository maintainer may merge; the author of the pull request does not. | `docs/development/WORKFLOW.md` sections 1, 3, 5, 8, 9, 10, and 13, re-read from the Drive mirror on 2026-12-07 after the 18:44 update. GitHub was not reachable, so the mirror may have drifted. Confirm against `main` before merge. | 2026-12-07 |
| Decision log format is date, decided, rejected, why. Newest entry at the bottom. Approval of a decision is not restricted to one hardcoded name. | `docs/architecture/DECISIONS.md`, same mirror, including the entry "Decentralized approval of decisions for approved git users". | 2026-12-07 |
| `AGENTS.md` says only an approved repository maintainer may merge to `main`. | `AGENTS.md`, same mirror, re-read 2026-12-07. | 2026-12-07 |
| Issue deliverable is this file plus proposed entries. No code. Facts need links. | Issue brief `handoff_step3_project_basics.md`, Drive file, read 2026-12-07. The brief is not an Approved document. | 2026-12-07 |
| CoinGecko `/coins/{id}/ohlc` intervals are `daily` and `hourly` only. Payload documented as `[timestamp, open, high, low, close]`. | Connected CoinGecko SDK reference for `client.coins.ohlc.get` and `client.coins.ohlc.getRange`. Public docs URL was not fetched. | 2026-12-07 |
| CoinGecko `/coins/{id}/market_chart` intervals include `5m`. Payload is prices, market caps, and volumes, not OHLC. | Same SDK reference, `client.coins.marketChart.get`. | 2026-12-07 |
| CoinGecko on-chain OHLCV minute aggregates include 5 and 15. Documented limit maximum is 1000. | Same SDK reference, `client.onchain.networks.pools.ohlcv.getTimeframe` and the token method. | 2026-12-07 |
| BTCUSDT spot candles at 1h and 5m start on 2017-07-14. | [Binance Vision](https://data.binance.vision/), supplied notes. Page not re-opened in this session. | 2026-12-07 |
| `GET /api/v3/klines` needs no API key (security type `NONE`). Request weight 2. IP limit 6,000 request weight per minute. | [Spot API docs](https://binance-docs.github.io/apidocs/spot/en/), supplied notes. Page not re-opened in this session. | 2026-12-07 |
| Private study may store the candles. Commercial or unlicensed redistribution may not. | [Binance Vision](https://data.binance.vision/), supplied notes. Page not re-opened in this session. | 2026-12-07 |
| Standard spot tier, no BNB reduction: maker 0.100%, taker 0.100%. Round trip, taker plus taker, is 0.200% of notional. | [Binance spot fee schedule](https://www.binance.com/en/fee/tradingFee), supplied notes. Page not re-opened in this session. | 2026-12-07 |
| Hyperliquid earliest date, key requirement, rate limit, terms | not sourced | — |
| Paid-vendor cost, history, terms | not sourced | — |

## Acceptance, as of this draft

Not ready to merge.

- Each of the four questions has options, a recommendation, and a reason. Yes.
- The recommended data source states earliest date, API key, rate limit, and terms, each with a link. Yes, from notes supplied on 2026-12-07. Hyperliquid and the paid vendor stay unused and unsourced. CoinGecko remains only partly marked.
- Timeframe section states the three-year bar count. Yes, including 5 minutes. Round-trip fee as a percentage. Yes: 0.200% of notional, taker plus taker, standard spot tier, no BNB reduction.
- Diff would touch only this file and `docs/architecture/DECISIONS.md`. The four entries are appended at the bottom of that log and still say PROPOSED. Approved entries above them are unchanged.
- No key, `.env` value, account name, or wallet address. Yes.
- No result figure. Yes.
