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
