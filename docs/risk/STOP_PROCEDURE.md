Status: Approved
Updated: 2026-12-08
Owner: ggkfoxalive

# Stop procedure

How to stop any order path in this project, without relying on the agent or the code that started it.

Policy section 8 requires this document to be Approved **before** any order path exists. It is not permission to build one. It was approved by `ggkfoxalive` on 2026-12-08, with the venue table in section 6 and the rehearsal in section 7 still empty. The data source is decided (Binance public candles, see `docs/architecture/DECISIONS.md`), but the trading venue and the place the bot runs are not, so this document stays exchange-agnostic. Before any order path is built, the gaps in "Open questions" must be filled and a rehearsal recorded, each in its own pull request under `review: risk`.

---

## 1. Principles

- **The primary stop sits outside the code.** It is a human action at the exchange or broker: disabling the key and cancelling orders there. A software kill switch is a second layer, never the only one.
- **Anyone may stop at any time.** No approval, no discussion first. A stop that turns out to be unnecessary costs little; a late stop can cost a lot.
- **Only an approved repository maintainer may restart**, and only after section 5 below is done.
- **An agent never restarts trading**, never re-enables a key, and never edits this file in the same change that touches an order path.

## 2. Preconditions for any key that can trade

These must hold before a key that can place orders exists anywhere:

- The key has trade permission only. **Withdrawal is disabled.**
- The key is restricted to the IP address(es) of the machine that runs the bot, if the venue supports it.
- The key lives only in that machine's environment (`.env`, ignored by git). It is never in the repo, a prompt, a chat, or an agent's environment.
- The person in section 9 can log in to the venue's web UI or mobile app with two-factor authentication and has done so at least once.
- The venue's "revoke key" and "cancel all orders" screens are written in section 6 for that venue.

## 3. How to stop, in order

Do step 1 first, every time, even if you plan to do the rest.

1. **Disable or delete the API key at the venue** (web UI or mobile app). This cuts every order path at once, whatever the code is doing.
2. **Cancel all open orders at the venue UI.** Do not ask the bot to do it.
3. **Decide on open positions** at the venue UI: close them, or leave them and write down why. This decision is a person's, not an agent's.
4. **Stop the process** on the machine that runs it (stop the service, container, or terminal session).
5. **Set the software kill switch** (section 4) so a restarted process cannot send orders by accident.
6. **Open a GitHub issue** titled `Incident: <date> stop`, with what was seen, what was done, at what time, and the state of positions. Label it `review: execution`.

## 4. Software kill switch (second layer)

Any future order path must, before **every** order it sends:

- check a kill flag that a person can set without the bot's cooperation, for example the presence of a file such as `KILL` in a fixed location, or an environment variable read at each check, and refuse to send if it is set;
- refuse to send if its market data is stale, if the venue has rejected several orders in a row, or if an Approved limit in `docs/risk/RULES.md` would be broken;
- on any of those, stop sending, log why, and stay stopped until a person clears it. It never resumes by itself.

The exact flag, thresholds and limits are decided in `docs/risk/RULES.md` and in the order-path pull request, not here.

## 5. Before a restart

All of these, written in the incident issue:

- the cause is understood, or stated as unknown;
- if a key may have been exposed (in a log, a commit, a chat, a prompt), it is rotated. A committed key is compromised even after deletion;
- the fix, if any, is merged through a reviewed pull request;
- the person in section 9 writes "restart approved" in the issue.

## 6. Venue-specific steps

To be filled in once the venue is decided. For each venue: where to revoke a key (web and mobile path), where to cancel all orders, where to see and close positions, the venue's status page, and how its testnet or paper mode differs.

| Venue | Revoke key | Cancel all | Positions | Status page |
|---|---|---|---|---|
| (not decided) | | | | |

## 7. Rehearsal

Before the first live order, the full section 3 sequence is rehearsed on the venue's testnet or paper mode with the real bot code. The date, who ran it, and how long step 1 took are recorded here:

| Date | Who | Venue / mode | Time to step 1 | Notes |
|---|---|---|---|---|
| | | | | |

Rehearse again after any change to the order path or the venue.

## 8. What an order-path pull request must show

- A link to this document, Approved.
- The kill-switch check from section 4, with a test that proves no order is sent while the flag is set.
- The `review: execution` label. The author does not merge it.
- No change to this document in the same pull request.

## 9. Open questions

1. Which venue, and does it support IP-restricted, withdrawal-disabled keys? (Depends on the project-basics decision.)
2. Where does the bot run (own PC, server, cloud), and how does a person stop it from a phone?
3. Who besides the section 9 person can do step 1 if they are unreachable? Right now: nobody, which is a risk to record.
4. Kill-flag mechanism and location.
5. What counts as stale data and how many rejects in a row trigger a halt (belongs in `docs/risk/RULES.md`).
