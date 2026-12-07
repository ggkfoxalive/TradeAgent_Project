Status: Approved
Updated: 2026-12-07
Owner: ggkfoxalive

# Decisions

The only decision log. Newest entry at the bottom. Each entry: date, what was decided, what was rejected, why.

A meeting note or pull request may say a decision was made; it links the entry here.

---

## 2026-12-07 — Working policy approved

**Decided:** `docs/development/WORKFLOW.md` is the project policy, status Approved. GitHub is the only knowledge base, except secrets, bulk data, and machine-local files. One decision log (this file). One owner per issue. People keep merge, live trading, risk limits, and access.

**Rejected:** the previous draft's tree (`agents/`, `backtesting/`, `config/`, `docs/agents/`, `docs/meetings/decisions/`, duplicated `experiments/` folders), and creating the full tree up front.

**Why:** duplicate shelves produce duplicate truths; `config/` invites committed keys; empty folders invite agents to fill them.

## 2026-12-07 — Default branch is `main`

**Decided:** rename `master` to `main`. `main` is the version other people trust.

**Rejected:** keeping `master` alongside `main`.

**Why:** the policy names `main`; two trunk branches would be two truths.

## 2026-12-07 — Who merges

**Decided:** `ggkfoxalive` is the only person who may merge to `main`, and owns the policy. Agents may open pull requests; they never merge to `main`, and never merge execution or risk changes.

**Rejected:** agents merging their own pull requests.

**Why:** section 9 of the policy keeps merging as a human decision.

## 2026-12-07 — Roles are steps, not people

**Decided:** with one person on the project, the roles in policy section 10 are steps in time: specify, implement, measure on held-out data, then review. `ggkfoxalive` prioritizes issues and may change an issue's owner.

**Rejected:** staffing five separate agents as workers.

**Why:** no second reviewer exists yet; separate workers would fake independence.

## 2026-12-07 — Policy lives in `docs/development/WORKFLOW.md`

**Decided:** the policy is committed at `docs/development/WORKFLOW.md`. `AGENTS.md` stays short and points to it.

**Rejected:** pasting the policy into `AGENTS.md` or `CONTRIBUTING.md`.

**Why:** a long instruction file gets skipped; the policy itself must be committed to count.

## 2026-12-07 — `main` is protected on GitHub

**Decided:** branch protection on `main`: changes only through a pull request, no force-push, no deletion, conversations resolved before merge, and the rule applies to admins too. Required approvals: 0, because GitHub does not let the only maintainer approve their own pull request.

**Rejected:** relying on the written rules alone; requiring 1 approval while there is only one person (it would block every merge).

**Why:** section 5 should hold even when an agent or a tired human forgets it. Raise required approvals to 1 when a second reviewer joins.

## 2026-12-07 — Issue and pull request templates, labels

**Decided:** a single issue form (`.github/ISSUE_TEMPLATE/task.yml`) with owner, role, deliverable path, dependencies, acceptance criteria, and a safety check; blank issues disabled; a pull request template with the section 5, 6 and 8 checks. Labels: `review: execution`, `review: risk`, `status: ready`, `status: in progress`, `status: blocked`.

**Rejected:** separate templates per role; GitHub Projects as a second task list.

**Why:** section 11 requires those fields on every shared issue; status lives on the issue as a label.

## 2026-12-07 — Decentralized approval of decisions for approved git users

**Decided:** approvals and decisions in `DECISIONS.md` and related project policies can be performed by any user approved/authorized in the git repository (maintainers/contributors with write and merge access), rather than restricted to a single individual.

**Rejected:** restricting decision approvals solely to one hardcoded individual name.

**Why:** enables collaborative repository governance and multi-contributor project scaling while maintaining strict git-based attribution and branch protection rules.

## 2026-12-07 — PROPOSED: First market is BTC/USDT spot

**Decided:** The first instrument is the BTC/USDT spot pair. One series. No strategy is chosen.

**Rejected:** a BTC perpetual as the first instrument; a basket of crypto spot pairs; stocks or ETFs.

**Why:** a perpetual adds a funding leg the backtest must model, and no report exists yet. A basket is a universe decision. Stocks and ETFs add a calendar and a different vendor before any reader exists. Reverse this if the instrument to study is a perpetual, or if the first question is a stock or ETF.

## 2026-12-07 — PROPOSED: Historical candles from the spot venue, facts still open

**Decided:** Prefer the public historical candles of the venue where BTC/USDT spot trades (Binance spot candles), stored outside git, if and only if the earliest date, the API-key requirement, the rate limit, and the terms on storing or redistributing are linked before this entry is accepted.

**Rejected:** CoinGecko coin OHLC as the first candle source; opening a paid-vendor account in this step; treating Hyperliquid as the source without a linked page for this spot pair.

**Why:** the CoinGecko SDK reference retrieved on 2026-12-07 documents `/coins/{id}/ohlc` at `daily` or `hourly` only, with a payload of timestamp, open, high, low, close, and no 5-minute interval. That does not cover the timeframe options. Hyperliquid and a paid vendor were not assessed. The Binance row is not yet linked. Do not accept this entry, and do not request an API key, until those four links exist. If the terms forbid storing the candles, this proposal fails and must be rewritten.

## 2026-12-07 — PROPOSED: First timeframe is 1 hour, with 5 minutes recorded as an option

**Decided:** The first candle timeframe is 1 hour. Clock-bar counts for 1,095 days (3 × 365), 24 hours a day, are part of the proposal: 5m 315,360; 15m 105,120; 1h 26,280; 4h 6,570; 1d 1,095. These counts are arithmetic, not a vendor inventory.

**Rejected:** starting at 5 minutes, 15 minutes, 4 hours, or 1 day.

**Why:** 5 minutes is about twelve times the 1-hour count, and 15 minutes is four times, before a reader exists. Coarser bars can be aggregated from 1 hour later. Switch the first timeframe to 5 minutes if the first question is execution finer than 15 minutes, and to 15 minutes if the question is intraday but not finer than that. The round-trip fee percentage for BTC/USDT spot is not in this entry. The fee schedule was not fetched. Do not accept this entry until that percentage is stated with a link. Funding is not part of the percentage, because the proposed instrument is spot.

## 2026-12-07 — PROPOSED: Language is Python 3.12 with uv, pytest, and ruff

**Decided:** The later code will be Python 3.12, installed and locked with uv, tested with pytest, and linted with ruff. No dependency, lockfile, or command is added in the proposal pull request. The pull request that adds the first code also adds the commands to `AGENTS.md`.

**Rejected:** pip and venv as the default; TypeScript/Node as the first language; adding an exchange client or a key as part of this choice.

**Why:** one language for the reader, the tests, and the reports, with a lockfile. pip remains the fallback if uv cannot be installed. TypeScript only if the first real code is already TypeScript. This entry does not authorize a network path to an exchange.
