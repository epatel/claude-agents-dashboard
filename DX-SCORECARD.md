# DX Scorecard

Scores run from 10 (effortless) to 1 (severe friction), with the same bands as ai-health: **Healthy** ≥ 9, **Warning** 4 to < 9, **Alert** < 4. Each area's score is the average of its dimensions: Time, Steps, Reliability, Discoverability, Automatable.
Method: **I** = inspected (estimated from files), **M** = measured (actually ran and timed).
Add a new column for each cycle and keep the old ones; the trend is the point.

Code health (ai-health): **9.80 healthy** (201 files, 0 warning, 0 alert), 2026-12-04.

| # | Group | Area | C1 2026-12-04 | Band | Notes (latest) |
|---|---|---|---|---|---|
| 1 | Onboard | Understanding | 8.4 I | Warning | CLAUDE.md + card routing manifest + ARCHITECTURE card; README is 740 lines, mixing user and contributor docs |
| 2 | Onboard | Setup | 7.6 I → 8.0 I | Warning | `setup-todo-list.md` + `/project-setup`; `run.sh` and `make setup` create the venv. Install needs GitHub (kimi fork). Not measured (would install) |
| 3 | Build | Development | 6.4 I | Warning | No auto-reload for Python changes; frontend is plain JS (refreshing the page works) |
| 4 | Build | Agentic | 8.4 I | Warning | Excellent instructions, skills and cards; bare `make` runs an interactive `read -p` menu |
| 5 | Build | Running | 8.4 I | Warning | `run.sh [target]`: one command, auto port 8000–8019, auto venv |
| 6 | Build | Debugging | 4.8 I | Warning | Log level hardcoded to INFO (`src/main.py:212`); no `--debug`/`LOG_LEVEL`; no debugger launch configs |
| 7 | Build | Performance | 3.2 I | **Alert** | No profiling or benchmark path; pytest prints slowest durations. Low relevance for a local tool |
| 8 | Verify | Testing | 8.8 M (39 s, 1,450 tests) | Warning | One command, single file or `-k` works, tiers have make targets, health gate included; E2E costs tokens |
| 9 | Verify | Simulating | 5.2 I | Warning | Unit tests mock the SDK and E2E uses a scratch project, but exercising the UI needs real agents (tokens); no fake provider |
| 10 | Verify | CI | 2.0 I → 8.2 M | Warning | `tests.yml` runs `./run-tests.sh` (tests + health gate) on push/PR; first GitHub run green in 2m12s (run 47454261888); no README badge yet |
| 11 | Ship | Deploying | n/a | | Local tool, distributed by git clone (plus the macOS wrapper) |
| 12 | Ship | Releases & changelog | 3.4 I | **Alert** | 11 tags + GitHub releases with short hand-written notes; no CHANGELOG, release script or workflow |
| 13 | Operate | Observing | n/a | | Local tool; no production to observe |
| 14 | Operate | Maintaining | 5.4 I → 7.6 M | Warning | Code health 9.80; universal lockfile via `make lock`, drift 80/136 → 0; no linter/formatter config |
| 15 | Operate | Security & secrets | 8.0 I | Warning | No API keys (uses the Claude Code session); binds 127.0.0.1 by default; README Security section; `path_guard` |
| 16 | Collaborate | Issues & backlog | 3.0 I | **Alert** | Public repo, issues enabled, 0 issues ever, no templates (planning happens in `project-plan.md`) |
| 17 | Collaborate | Planning | 8.0 I | Warning | `project-plan.md` shared plan with Current state + Decisions, loaded via CLAUDE.md |
| 18 | Collaborate | Branching & PRs | 4.0 I | Warning | 0 PRs; 67 direct commits to main in the last 30 days; `COMMIT_POLICY` card |
| 19 | Collaborate | Code review | 6.0 I | Warning | No PR review; `double-check` skill + `aihealth delta` before commits stand in |
| 20 | Collaborate | Decisions & knowledge | 8.0 I | Warning | Decisions in `project-plan.md`, dated PLAN_/EVAL_ records, living cards |
| 21 | Collaborate | Contributing | 4.0 I | Warning | No CONTRIBUTING, issue or PR templates on a public repo |
| 22 | Collaborate | Automation & bots | 2.3 I → 7.0 I | Warning | `renovate.json`: weekly grouped Python + Actions updates, lock maintenance; pending Renovate app install |

Cell format: `6.2 I` or `2.8 M (23 min, 14 steps)`; the band follows from the score. Use `n/a` for areas that don't apply to this project (e.g. Deploying for a library).

`gh` was available and used for issues, PRs, releases and runs. Cycle 1 was first scored on a 1–5 scale and re-scored on 1–10 the same day; the evidence is unchanged.

## Details: cycle 1

| Area | Time | Steps | Reliability | Discoverability | Automatable | Evidence |
|---|---|---|---|---|---|---|
| Understanding | 8 | 8 | 8 | 9 | 9 | `CLAUDE.md`, `AGENT_FILES/CARDS/README.md` (routing), `ARCHITECTURE.md` card, `docs/item-states.md`; README 740 lines |
| Setup | 6 | 8 | 8 | 9 | 9 | After DX-2: Reliability 6 → 8 (pinned installs). `setup-todo-list.md` (197 lines), `make setup`, `scripts/python-env.sh`; `requirements.txt` git dep on `epatel/kimi-agent-sdk`; no `.python-version` |
| Development | 6 | 6 | 8 | 6 | 6 | No `--reload` in `run.sh`/`src/main.py`; no bundler (JS edits need only a refresh) |
| Agentic | 9 | 9 | 8 | 9 | 7 | CLAUDE.md quick start, 5 project skills, non-interactive `run-tests.sh`; `Makefile` default target `info: menu select` → `read -p` |
| Running | 8 | 9 | 8 | 9 | 8 | `run.sh` options documented in README; port auto-increment; needs the Claude Code login |
| Debugging | 5 | 5 | 6 | 3 | 5 | `logging.basicConfig(level=logging.INFO)` in `src/main.py:212` and `src/manage.py:12`; no `.vscode`/launch config |
| Performance | 3 | 3 | 5 | 2 | 3 | No profiling scripts or benchmarks |
| Testing | 9 | 9 | 9 | 9 | 8 | Measured: `./run-tests.sh` → 1,450 passed in 30.3 s (39 s wall incl. health gate), 0 skips; `make test_unit/…/test_filter`; E2E costs tokens |
| Simulating | 5 | 5 | 6 | 5 | 5 | `tests/conftest.py` mocks; `claude-agents-dashboard-e2e-test/` scratch project; demo starter repo; no fake agent provider in `src/` |
| CI | 8 | 8 | 9 | 7 | 9 | After DX-1: `.github/workflows/tests.yml`; GitHub run 47454261888 green in 2m12s (1,449 passed in 62.5 s, gate ok). Discoverability 7 (no README badge). Before: only `aihealth-badge.yml` (n/a, 1, 1, 4, 2 = 2.0) |
| Releases & changelog | 5 | 3 | 5 | 3 | 1 | `gh release list`: v1.5.1–v1.5.4 in Oct–Nov; v1.5.4 notes are 140 chars; no CHANGELOG.md; no version constant in `src/` |
| Maintaining | 7 | 8 | 8 | 8 | 7 | After DX-2: `make lock` (uv, universal), pins verified on fresh + local installs; before 6, 5, 5, 7, 4 = 5.4. `aihealth scan .` → 9.80 healthy; no ruff/flake8 config; `AGENT_FILES/SDK_BUMP_*.md` shows SDK bumps are manual |
| Security & secrets | 8 | 8 | 8 | 8 | 8 | README Requirements/Security; default host 127.0.0.1; `src/agent/path_guard.py` |
| Issues & backlog | n/a | 3 | n/a | 3 | 3 | `gh issue list --state all` → 0; no `.github/ISSUE_TEMPLATE` |
| Planning | 8 | 8 | 8 | 8 | 8 | `project-plan.md` (196 lines) |
| Branching & PRs | n/a | 5 | 3 | 5 | 3 | `gh pr list --state all` → 0; `git log --since=30.days` → 67 commits, 0 merges |
| Code review | 6 | 6 | 6 | 6 | 6 | `.claude/skills/double-check`, CLAUDE.md "run `aihealth delta`" |
| Decisions & knowledge | 8 | 8 | 8 | 8 | 8 | `project-plan.md` Decisions, `AGENT_FILES/PLAN_*`, `EVAL_*` |
| Contributing | 5 | 5 | n/a | 3 | 3 | No CONTRIBUTING.md, PR template or labels |
| Automation & bots | n/a | 7 | n/a | 7 | 7 | After DX-2: `renovate.json` (app not installed yet). Before: no bot config (n/a, 3, n/a, 3, 1 = 2.3) |
