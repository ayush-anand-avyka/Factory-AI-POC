# AGENTS.md

Small Python service used to learn Factory Droid. Python 3.10+.

## Commands
- Test: `python -m pytest -q`
- Lint: `python -m ruff check .`

## Rules
- Fix the production code under `app/`. Never edit or delete tests to make them pass.
- Never touch `.github/`, `.gitlab-ci.yml`, `.harness/`, `.factory/`, `ci/`.
- Keep diffs minimal (< 60 changed lines). No new dependencies.
- Do not run `git push` or any network install.
- When done, state: root cause, files changed, test result.
