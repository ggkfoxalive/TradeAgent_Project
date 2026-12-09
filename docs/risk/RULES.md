Status: Approved
Updated: 2026-12-08
Owner: ggkfoxalive

# Risk rules

This file sets the paper-trading bounds for this project. It was approved by `ggkfoxalive` on 2026-12-08. Any later change is a pull request that an approved repository maintainer reviews under `review: risk`. The author of the pull request does not merge it.

This file does not add an order path, a live key, a testnet key, or a flag that points a simulator at a live endpoint. Policy section 8 still applies. `docs/risk/STOP_PROCEDURE.md` is Approved, but its open questions and rehearsal are not done yet. Approval of either document is not permission to build an order path.

The four project-basics entries in `docs/architecture/DECISIONS.md` were accepted on 2026-12-08: BTC/USDT spot first (leverage and derivatives recorded only as a later option), Binance public candles stored outside git, 1-hour bars first, Python 3.12. The numbers here assume a round-trip trading fee of 0.200% of notional (taker plus taker, standard spot, no BNB reduction). If a maintainer changes those entries, the numbers here are reviewed in the same change.

No code follows from this file by itself. Approval is not a backlog.

## How to read a number

Every limit below applies to a local paper account. A later Approved edit can tighten a number. Loosening a number is a human decision in `docs/architecture/DECISIONS.md` first. An agent implementing a strategy does not edit this file.

A missing limit is a gap, not permission to skip it.

## 1. What paper means here

Paper, in this file, means a local simulation with no network path for orders. It is not an exchange testnet. It is not a broker paper endpoint. Those three are not interchangeable. None of them allows a live API key in an agent's environment.

This file does not authorize switching paper to either of the other two.

The paper account starts at a fixed equity the issue names when a runner exists. This file does not pick that starting number. Limits below are percentages of that equity, so they scale with whatever start the issue later names.

## 2. Position and instrument

One open paper position at a time. One instrument: the BTC/USDT spot pair. No second pair, no basket, no hedge.

Spot, not a perpetual. No leverage, no margin, no borrow. Leverage and derivatives are a later option in `docs/architecture/DECISIONS.md`. They stay off until a separate decision entry and an Approved change to this file turn them on.

Do not add to a losing position. Do not grid. Do not average down.

## 3. Stop on every entry

Every paper entry names a stop before it is filled. No stop, no entry.

The stop is a price. It is not a trailing idea that can be removed after entry. Widening a stop after entry is forbidden. Tightening a stop is allowed.

A missing bar or a gap can skip the stop price. The hard halt in section 6 is the bound for that case. This file does not invent a venue-specific gap rule.

## 4. Size

Risk per trade is 0.5% of current paper equity, measured at the stop: if the stop is hit, the loss on that position, after the 0.200% round-trip fee, is at most 0.5% of equity.

Notional cap: the position is never more than 10% of current paper equity. If the stop is so tight that 0.5% risk would size above that cap, cut the size to the cap, do not move the stop out.

Round-trip trading fee used in the size check is 0.200% of notional, taker plus taker, until a later Approved decision names another pair of rates from the same venue schedule. Funding is not added, because the instrument is spot. Slippage is not set here. `docs/backtests/reports/BACKTEST_FRAMEWORK_SPEC.md` describes how slippage is modeled but does not yet name a number. Until it does, do not treat a paper fill as costless beyond the 0.200%.

## 5. Daily brake

After a calendar day (UTC) in which paper equity is down 2% from that day's start, no new entries that day. Existing stops stay. The daily brake does not cancel the hard halt.

## 6. Hard halt

If paper equity is down 10% from the starting equity of that paper account, flatten the local position in the simulator and stop. No new entries until a person restarts the account in writing on the issue.

An agent does not restart the paper account. An agent does not raise the 10%.

This halt is inside the simulator. It is not the venue stop in `docs/risk/STOP_PROCEDURE.md`. That is a separate document.

## 7. What this file refuses

A live order, a live key, a shared trading account, or a flag that points the simulator at a live endpoint.

A testnet or broker paper endpoint, until an issue names which of those it is and a person authorizes that specific step.

Editing these percentages in the same change that implements a strategy.

A result figure, a curve, or a claim that a rule is safe because a simulation looked calm.

A secret, a key, an account name, or a wallet address.

Editing `docs/risk/STOP_PROCEDURE.md` in the same change as this file.

## 8. What would change a number

Tighten 0.5%, 10% notional, 2% daily, or 10% halt if the first paper account is meant only to prove the runner, not to size a study.

Change the fee floor if the BTC/USDT spot decision names a different pair of rates.

Add a second instrument only after a later decision. Then this file needs a cap on combined open risk. That cap is not invented here.

Turn on leverage or derivatives only after a separate decision entry. Then this file needs margin, liquidation, and funding limits. Those are not invented here.

Replace local paper with a testnet or a broker paper endpoint only in a new Approved issue that names which of those it is. This file would then need a rewrite, and the open questions and rehearsal in the stop document would have to be done first.
