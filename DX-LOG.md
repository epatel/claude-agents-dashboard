# DX Log

## Backlog

Priority = Frequency × Pain × Reach ÷ Effort, with each factor scored 1–3, so priority ranges from 0.3 to 27.

| ID | Pain point | Area | Evidence | Freq | Pain | Reach | Effort | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|
| DX-1 | No CI runs the 1,450 tests or the code-health gate; every push to main (67 in 30 days, no PRs) relies on someone having run them locally | CI | `.github/workflows/` has only `aihealth-badge.yml`; `./run-tests.sh` takes 39 s and already includes the gate | 3 | 2 | 2 | 1 | 12 | done |
| DX-2 | Nothing keeps dependencies or the SHA-pinned actions up to date; `>=` deps with no lockfile mean a fresh install gets untested versions. **Confirmed in cycle 1:** a fresh install failed 130 tests (fastapi 0.165 vs opentelemetry-api 1.46) while local venvs passed | Automation & bots | No `dependabot.yml`; `requirements*.txt`; manual `AGENT_FILES/SDK_BUMP_*.md`; `run-tests.sh` never upgrades an existing venv, so local venvs drift behind fresh installs | 2 | 3 | 2 | 1 | 12 | open |
| DX-3 | No way to turn on debug logging; the level is hardcoded to INFO | Debugging | `src/main.py:212`, `src/manage.py:12`; no `--debug`/`LOG_LEVEL` in `run.sh` | 2 | 2 | 2 | 1 | 8 | open |
| DX-4 | Bare `make` runs an interactive `read -p` menu, which hangs agents and non-TTY shells | Agentic | `Makefile`: `info: menu select`, `select:` uses `read -p` | 1 | 3 | 2 | 1 | 6 | open |
| DX-5 | Python changes need a manual restart of `run.sh` (no auto-reload). A restart may also kill running agent sessions, so this needs care | Development | No reload option in `run.sh`/`src/main.py` | 3 | 2 | 1 | 2 | 3 | open |
| DX-6 | Exercising the UI flow end to end needs real agents and spends tokens; there's no fake/scripted provider | Simulating | E2E README note; no fake provider in `src/agent/` (the Ollama provider is a possible cheap route) | 2 | 2 | 2 | 3 | 2.7 | open |
| DX-7 | Releases are hand-made: tags and short GitHub notes, no CHANGELOG, no release script, no version in code | Releases & changelog | `gh release list`; no `CHANGELOG.md` | 1 | 2 | 2 | 2 | 2 | open |
| DX-8 | Public repo with no CONTRIBUTING, issue or PR templates | Contributing | Missing `.github/ISSUE_TEMPLATE`, `PULL_REQUEST_TEMPLATE.md`, `CONTRIBUTING.md` | 1 | 1 | 2 | 1 | 2 | open |
| DX-9 | No linter/formatter config; style is enforced only by aihealth and review | Maintaining | No ruff/flake8/pyproject config | 2 | 1 | 2 | 2 | 2 | open |
| DX-10 | No profiling or benchmark path | Performance | No scripts; low relevance for a local tool | 1 | 1 | 1 | 2 | 0.5 | open |

Status: `open`, `picked`, `done`, `dropped` (with a reason in History).

## History

Newest entry first.

### Cycle 1: 2026-12-04: CI runs the test suite (DX-1)
- **Area:** CI
- **Problem:** no workflow ran the 1,450 tests or the code-health gate; 67 direct pushes to main in 30 days relied on local runs.
- **Baseline → target:** 0 automated checks per push → full `./run-tests.sh` (tests + health gate) on every push to main and every PR, under 5 min.
- **Change:** `.github/workflows/tests.yml` runs `./run-tests.sh` on push to main, pull requests and manual dispatch (Python 3.12, pip cache, aihealth v0.7.2 so the gate runs, a git identity for tests that commit, SHA-pinned actions like the badge workflow). E2E stays out (spends tokens).
- **Found while verifying:** a CI-like run (fresh clone, empty HOME, minimal PATH, fresh venv) failed **130 tests**: fastapi 0.165.1 calls `opentelemetry._logs.get_logger()` positionally, and opentelemetry-api 1.46.0 made those arguments keyword-only. Local venvs passed only because they held older versions. Fixed by capping `opentelemetry-api<1.46` in `requirements.txt` (commented, with a removal condition). A fresh install of the dashboard was very likely broken for new users too.
- **Result:** CI-like run green: 1,449 passed, 1 skipped (graphify not installed), health gate ok (9.80 / 9.73), 60 s including the install (M, simulated locally). CI score 2.0 → 8.0. The first run on GitHub is still pending (needs a push).
- **Follow-ups:** DX-2 raised to priority 12 (the drift is real, not hypothetical). Add a Tests badge to the README once the workflow has run.

### Cycle 1: 2026-12-04: audit
- Scorecard created (20 areas scored, 2 n/a), then re-scored on the 1–10 scale (ai-health bands). Measured: test suite, 1,450 passed in 39 s. Code health 9.80 healthy.
- Alert (< 4): CI 2.0, Automation & bots 2.3, Issues & backlog 3.0, Performance 3.2, Releases & changelog 3.4. No area is Healthy (≥ 9) yet.
- Recommended next: DX-1 (CI workflow running `./run-tests.sh`).
- Note: this audit entry predates the DX-1 entry above.
