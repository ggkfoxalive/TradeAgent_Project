# Contributing

For people. Agents read `AGENTS.md`. The full policy is `docs/development/WORKFLOW.md`.

## Branches

Work on a branch from `main`. Never commit to `main`.

Branch names: `<type>/<short-topic>`, for example `feat/sma-indicator`, `fix/candle-gap`, `docs/risk-rules`, `chore/ci`. Add the issue number when there is one: `feat/42-sma-indicator`.

## Commits

One sentence: what changed and why. Not `update`, not `fix`.

Good: `Add SMA indicator with reference-value tests so the spec in #42 can be implemented.`

Run `git status` before `git add`, and add the files the task names. Avoid `git add .` when unsure. If `.env` or a key file shows up, stop.

## Pull requests

- Describe what changed and why, and link the issue.
- Name any new dependency.
- Keep the diff to what the task needs.
- If the change makes an Approved document wrong, update it in the same pull request.

## Review and merge

Review against the issue's acceptance criteria, not against how big the diff is.

Only the person named in section 9 of `docs/development/WORKFLOW.md` merges to `main`. The author of a change under `src/execution/` or `src/risk/` does not merge it.

`main` is protected on GitHub: pull requests only, no force-push, no deletion, and this applies to admins too.

Issues use the Task form (owner, role, deliverable path, dependencies, acceptance criteria). Status is a label: `status: ready`, `status: in progress`, `status: blocked`. Changes to protected paths get `review: execution` or `review: risk`.

Never force-push `main`. Do not force-push a branch someone else has checked out without their agreement. On a conflict, the person merging asks which line stands; never leave both.

## Secrets

Never commit or paste secrets. If a key was ever committed, treat it as compromised and rotate it, even after deleting it.
