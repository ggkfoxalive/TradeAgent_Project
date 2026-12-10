Status: Approved
Updated: 2026-12-07
Owner: ggkfoxalive

# AGENTS.md

Read this first. The full policy is `docs/development/WORKFLOW.md`; do not copy it here.

## Install, run, test

- Code style and linting: formatted and checked with Ruff (`py -m ruff format .` and `py -m ruff check --fix .`). Agents must ensure all generated Python code conforms to these Ruff standards.

## Before you change anything

- Read `docs/architecture/DECISIONS.md` before changing architecture. Do not silently change an Approved decision.
- Follow only documents with `Status: Approved`. No header means Draft. A missing document is a gap, not permission to guess.
- Search for an existing implementation before adding one. If the issue is ambiguous, ask.

## Paths that need a labeled review

`src/execution/`, `src/risk/`, `docs/risk/RULES.md` (once they exist). Do not merge your own change to these.

## Never, as part of an unrelated change

- add a secret, a key, or a `.env` value (names only go in `.env.example`)
- add a file, dependency, or flag that can send an order or reach an exchange

## Agent pairing & response standards

When pairing on code, agents must:
- Provide a clear architectural breakdown of what was coded.
- Explain how individual components integrate into the final software architecture.
- Explicitly highlight critical safety, security, and risk constraints.
- Report transparently on project health (what is going well vs. areas requiring care).

## Git

- Branch directly from `main` (clean base) for every new branch. Use appropriate branch prefixes matching the work type (`feat/` for features, `docs/` for documentation/research, `fix/` for bugs, `chore/` for maintenance, `refactor/` for refactoring). Never stack feature branches on top of each other. Never commit to `main`. Open a pull request.
- Merge PRs using explicit merge commits ("Create a merge commit" / `--no-ff`) rather than fast-forward or squash merges to preserve clear branch history in the git graph.
- Only an approved repository maintainer may merge to `main` (per `docs/development/WORKFLOW.md`).
- `git status` before `git add`; add only the files the task names. If `.env` or a key file appears, stop.
- Never force-push `main`. If a push is rejected, pull and reconcile.
- Commit message: one sentence, what and why.
