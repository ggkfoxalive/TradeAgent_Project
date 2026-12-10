Status: Approved
Updated: 2026-12-07
Owner: ggkfoxalive

# Trading bot — how we work

**Replaces:** the earlier `message.md` draft. That draft is not in this repository and is not an instruction.

This is the policy. It is not the file a coding agent reads at the start of a task. That file is `AGENTS.md` at the repository root, and it stays short. See section 4.

---

## 1. Where the truth lives

GitHub is the source of truth for code, tests, decisions, specifications, and written results.

There is no second knowledge base. A copy of a decision in chat, in a slide, or in a file outside the repository does not count. If it matters, it is committed.

Three things are not repository knowledge:

- Secrets. API keys, `.env` values, seeds, private keys, and wallets are never committed, never pasted into a document, and never put in a prompt. `.env.example` lists the variable names and nothing else.
- Bulk data. GitHub warns above 50 MB per file and rejects files above 100 MB. Raw market data, tick dumps, and full backtest artifacts do not go in git, including Git LFS used as a data lake. A report in `docs/` is a summary a person can read. The command and the parameters that produced it are in the report. The dump stays outside the repo.
- Machine-local junk. Virtualenvs, caches, logs, and editor state stay in `.gitignore`.

If a committed file and a local note disagree, the committed file wins. The note is either committed as an update or discarded.

---

## 2. What to create now

Do not create the full tree in one commit. Empty directories teach agents to fill them. Create a directory when the first real file needs it.

Create with the first commit:

```text
trading-bot/
├── README.md
├── CONTRIBUTING.md
├── AGENTS.md
├── .gitignore
├── .env.example
└── docs/
    ├── architecture/
    │   └── DECISIONS.md
    └── development/
        └── WORKFLOW.md      (this policy)
```

Add the rest when the work exists:

```text
trading-bot/
├── docs/
│   ├── project/
│   │   ├── OVERVIEW.md
│   │   ├── ROADMAP.md
│   │   └── STATUS.md
│   ├── architecture/
│   │   ├── SYSTEM.md
│   │   └── DATA_FLOW.md
│   ├── strategies/
│   │   ├── ideas/
│   │   └── specs/
│   ├── backtests/
│   │   └── reports/
│   ├── risk/
│   │   └── RULES.md
│   └── development/
│       ├── GUIDE.md
│       └── STANDARDS.md
├── src/
│   ├── data/
│   ├── strategies/
│   ├── risk/
│   ├── portfolio/
│   └── execution/
├── tests/
├── scripts/
└── .github/
    ├── workflows/
    ├── ISSUE_TEMPLATE/
    └── pull_request_template.md
```

What the previous tree had, and why it is gone:

- `docs/strategies/experiments/` and `docs/backtesting/experiments/` were the same shelf twice. An idea lives in `docs/strategies/ideas/`. A specification lives in `docs/strategies/specs/`. A measured run lives in `docs/backtests/reports/`. One run, one report, no second copy of the curve.
- `docs/meetings/decisions/` next to `TECHNICAL_DECISIONS.md` was a second decision log. There is one: `docs/architecture/DECISIONS.md`. A meeting note may say that a decision was made and must link the entry.
- `agents/` as a code tree next to `src/` split the program in two. Agent instructions are `AGENTS.md` and, if they grow, `docs/development/`. Code is `src/`.
- `backtesting/` as a sibling of `src/` split the program again. A backtest runner is code under `src/` or a script under `scripts/`. Its written result is a report.
- `config/` was an invitation to commit keys. Runtime configuration that is not secret is code or a documented example. Secrets are environment variables, named in `.env.example`.
- `docs/agents/` duplicated `AGENTS.md`. Do not keep both.

`docs/` describes the implementation. It is not a second implementation. If a paragraph and the code disagree, fix one of them in the same pull request. Do not leave both.

---

## 3. Documents

A document an agent may treat as an instruction has this header:

```text
Status: Draft | Approved | Deprecated
Updated: YYYY-MM-DD
Owner: a name, or "unassigned" on a Draft only
```

No header means Draft. Agents do not follow Draft or Deprecated documents as instructions. A missing document is a gap, not permission to guess.

Statuses are only those three. "Draft for team review" is Draft.

Important architecture decisions go in `DECISIONS.md` as a dated entry: what was decided, what was rejected, and why. They do not go only in a pull request description. A pull request can be the place the entry is added.

`docs/project/STATUS.md`, once it exists, mirrors open issues for a reader who wants one page. If it disagrees with the issue, the issue wins and the page is corrected. A stale mirror is worse than no page. Do not create `STATUS.md` until there are issues to mirror.

---

## 4. `AGENTS.md`

Coding agents look for a short `AGENTS.md` at the repository root. Keep it to what an agent needs in the first minute:

- how to install, run, and test
- the paths it must not edit without a labeled review (`src/execution/`, `src/risk/`, `docs/risk/RULES.md` once those exist)
- never add a secret, never add a file that can send an order, as part of an unrelated change
- read `docs/architecture/DECISIONS.md` before changing architecture
- branch from `main`, open a pull request, do not merge your own execution or risk change

Do not paste this policy into `AGENTS.md`. A long instruction file gets skipped. `CONTRIBUTING.md` is for people: branch names, commit sentences, how review works. `README.md` says what the project is and how to run it, and does not promise returns.

---

## 5. Git

`main` is the version other people trust.

- Work on a branch. Do not commit to `main`.
- An approved repository user / maintainer with merge rights may merge to `main`. Nobody merges on a guess, including the author of the pull request.
- Open a pull request with a description of what changed and why. The author of a change under `src/execution/` or `src/risk/` does not merge it.
- Do not force-push `main`. Do not force-push a branch someone else has checked out, unless those people have agreed to that exact push.
- If the remote rejects the push, pull and reconcile. Do not force it.
- On a conflict, do not guess and do not leave both versions in the file. The person merging asks which line stands.
- `git status` before `git add`. Add the files the task names. Do not use `git add .` while unsure. If `.env` or a key file appears, stop.
- A commit message is one sentence: what, and why. Not `update`, not `fix`.
- A diff contains no change the task does not need.
- Editing a file on your own branch is normal. Rewriting someone else's branch, or editing a file they have open, is not.

Review the pull request against the issue's acceptance criteria, not against whether the diff looks busy.

---

## 6. Secrets and supply chain

- `.gitignore` ignores `.env`, `.env.*` except `.env.example`, `*.pem`, credential JSON, virtualenvs, caches, and logs.
- A key found in a file, a log, or a chat is not copied into a document or a reply. Say where it was, and stop that part of the work. If it was committed, it is compromised even after a later delete. History still has it. Rotate it.
- A new dependency is named in the pull request. A dependency that can open a network connection to an exchange is an execution change and follows section 8, even if the task was "add a helper".
- Do not commit a notebook or a script that embeds a key in a URL.

---

## 7. How an agent starts a task

1. Read `AGENTS.md`, then the Approved documents the issue points at.
2. Search the repository for an implementation that already does this. Do not add a second one under a new name.
3. Follow `DECISIONS.md`. Do not silently change an Approved decision.
4. If the issue is ambiguous, ask. Do not pick the interesting reading and proceed.
5. Say what you are blocked on before it blocks someone else.
6. Tests cover the behavior the issue claims. An indicator or an order rule without a test is not done.
7. Update the Approved document the change makes wrong, in the same pull request, or say why you could not.

---

## 8. Trading safety

This section is not permission to start trading work. It is the constraint on that work when the team later approves it.

- No order is sent to an exchange, a broker, or a shared account unless a named person authorizes that specific step in the issue, in writing. "Paper trading is the default" is not that authorization.
- Paper is not one thing. The issue that introduces it names which it means: a local simulation with no network path for orders, an exchange testnet, or a broker paper endpoint. They are not interchangeable. None of them allows a live API key in an agent's environment.
- Do not add an order path, a live key, or a flag that points a simulator at a live endpoint, inside an unrelated change.
- Approved risk limits are not bypassed and are not edited by the agent who is implementing a strategy.
- Before any order path exists, the repository needs a written way to stop it that does not depend on the agent that started it. That document does not exist. Do not invent the stop procedure inside the same change that adds the path.
- A backtest report is not a result unless it states: universe, date range, what was in-sample, what was held out, fees, slippage, funding if the instrument has funding, and whether the test could see a future bar. A curve without those is a picture.
- A simulated result is never described as trading performance, profit, or evidence that a strategy works. The README does not carry a return.

---

## 9. Decisions a person keeps

An agent may read, summarize, propose, and implement an Approved issue inside the rules already written.

An approved repository user / maintainer decides, and the decision is an entry in `DECISIONS.md`, before any of these:

- merging to `main`
- a live order, a live key, or a shared trading account
- a change to risk limits, once `docs/risk/RULES.md` exists and is Approved
- choosing a strategy for anything other than a local, read-only study
- who may merge, who may push, and where a secret may sit
- an architecture change that contradicts `DECISIONS.md`

The agent stops and asks. It does not build the smaller half while waiting.

```text
Merges to main: ggkfoxalive
```

---

## 10. Roles

A role is a responsibility, not a separate model and not a separate repository. The team has not staffed these. Until a second person can review, treat them as steps in time, not as five workers.

One issue, one owner. Others may comment. The owner is the name on the issue.

| Role | Owns | Does not own |
|---|---|---|
| Research | Notes, sources, weaknesses of an idea, under `docs/strategies/ideas/` | Entry rules, code, a verdict that an idea is profitable |
| Strategy | Entry, exit, indicators, parameters, and assumptions, as a file under `docs/strategies/specs/` | Implementation, the run, approval to use it |
| Development | Code, tests, the pull request | Merging to `main`, editing an Approved spec or risk rule, declaring a backtest successful |
| Backtest | The design of one run, the run, the report, the limits of the measurement | Changing the strategy so the curve improves; using its own report as the risk review |
| Risk | Drawdown, costs, lookahead, and the security of a change | Writing the change it reviews; waiving a human decision; authorizing a live order |

The code that runs backtests has one owner: Development. A single run has one owner: Backtest.

Research does not write the spec. Strategy does not tune parameters on the same sample the report will quote. Backtest does not edit rules to repair a bad curve. Risk does not approve a change it wrote.

If one person holds every role, the order is still: specify, implement, measure on held-out data, then a different person reviews. Not before that does anyone talk about use.

---

## 11. Issues

GitHub Issues are the task list. GitHub Projects, if used, is a view of those issues. It is not a second list. `STATUS.md` is not a third.

An issue that more than one person might touch has:

- one owner
- the deliverable, as a path
- dependencies
- acceptance criteria specific enough to fail
- status on the issue

"Tests pass and interface documented" is too weak for an indicator. A usable criterion names the reference values, the tolerance, and the bars the function must not see.

Work that can run in parallel is still one owner per issue:

| Issue | Owner |
|---|---|
| Research note | Research |
| Specification | Strategy |
| Market-data adapter | Development |
| Indicator | Development |
| Backtest runner | Development |
| One named run and its report | Backtest |
| Review of that report | Risk |

Do not assign the same implementation issue to two agents to go faster.

---

## 12. Answered at approval (2026-12-07)

1. Who may merge to `main`? `ggkfoxalive`, written in section 9.
2. May an agent open a pull request? Yes. An agent may not merge to `main`, and may not merge execution or risk changes.
3. Staff the roles, or use them as steps? Steps, until someone else can review.
4. Who prioritizes an issue, and who may change its owner? `ggkfoxalive`.
5. `docs/project/STATUS.md`: weekly once issues exist, as a proposal, not a rule. If nobody keeps it current, delete it.

Also closed: GitHub is the only knowledge base, with the three exceptions in section 1. One decision log. One owner per issue. Humans keep merge, live trading, risk limits, and access. The tree in section 2 is the tree; the previous tree is not.

The decisions above are entries in `docs/architecture/DECISIONS.md`.

---

## 13. Changing this file

This file is Approved. A change to it is a pull request that the person in section 9 merges, with a `DECISIONS.md` entry if it changes a rule. Approval does not make sections 8, 10, or 11 a backlog to start.
