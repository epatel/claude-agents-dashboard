# DX Log

## Backlog

Priority = Frequency × Pain × Reach ÷ Effort, with each factor scored 1–3, so priority ranges from 0.3 to 27.

| ID | Pain point | Area | Evidence | Freq | Pain | Reach | Effort | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|
| DX-1 | No CI runs the 1,450 tests or the code-health gate; every push to main (67 in 30 days, no PRs) relies on someone having run them locally | CI | `.github/workflows/` has only `aihealth-badge.yml`; `./run-tests.sh` takes 39 s and already includes the gate | 3 | 2 | 2 | 1 | 12 | done |
| DX-2 | Nothing keeps dependencies or the SHA-pinned actions up to date; `>=` deps with no lockfile mean a fresh install gets untested versions. **Confirmed in cycle 1:** a fresh install failed 130 tests (fastapi 0.165 vs opentelemetry-api 1.46) while local venvs passed | Automation & bots | No `dependabot.yml`; `requirements*.txt`; manual `AGENT_FILES/SDK_BUMP_*.md`; `run-tests.sh` never upgrades an existing venv, so local venvs drift behind fresh installs | 2 | 3 | 2 | 1 | 12 | dropped |
| DX-3 | No way to turn on debug logging; the level is hardcoded to INFO | Debugging | `src/main.py:212`, `src/manage.py:12`; no `--debug`/`LOG_LEVEL` in `run.sh` | 2 | 2 | 2 | 1 | 8 | open |
| DX-4 | Bare `make` runs an interactive `read -p` menu, which hangs agents and non-TTY shells | Agentic | `Makefile`: `info: menu select`, `select:` uses `read -p` | 1 | 3 | 2 | 1 | 6 | dropped |
| DX-5 | Python changes need a manual restart of `run.sh` (no auto-reload). A restart may also kill running agent sessions, so this needs care | Development | No reload option in `run.sh`/`src/main.py` | 3 | 2 | 1 | 2 | 3 | open |
| DX-6 | Exercising the UI flow end to end needs real agents and spends tokens; there's no fake/scripted provider | Simulating | E2E README note; no fake provider in `src/agent/` (the Ollama provider is a possible cheap route) | 2 | 2 | 2 | 3 | 2.7 | open |
| DX-7 | Releases are hand-made: tags and short GitHub notes, no CHANGELOG, no release script, no version in code | Releases & changelog | `gh release list`; no `CHANGELOG.md` | 1 | 2 | 2 | 2 | 2 | open |
| DX-8 | Public repo with no CONTRIBUTING, issue or PR templates | Contributing | Missing `.github/ISSUE_TEMPLATE`, `PULL_REQUEST_TEMPLATE.md`, `CONTRIBUTING.md` | 1 | 1 | 2 | 1 | 2 | open |
| DX-9 | No linter/formatter config; style is enforced only by aihealth and review | Maintaining | No ruff/flake8/pyproject config | 2 | 1 | 2 | 2 | 2 | open |
| DX-10 | No profiling or benchmark path | Performance | No scripts; low relevance for a local tool | 1 | 1 | 1 | 2 | 0.5 | open |
| DX-11 | Nothing checks that requirements*.txt is up to date with requirements*.in (the smoke test only checks that every line is pinned) | Maintaining | `tests/smoke/test_basic_functionality.py::test_requirements_are_compiled_locks` | 1 | 2 | 2 | 1 | 4 | open |

Status: `open`, `picked`, `done`, `dropped` (with a reason in History).

## History

Newest entry first.

### 2026-12-05: DX-2 rolled back (cost more DX than it saved)
- The lockfile setup fixed reproducibility but added, for a solo maintainer: two `.in` files, uv, `make lock`, a GitHub App and a weekly PR to review (753 changed lines). The actual pain, a broken fresh install, was already caught by CI (DX-1) and fixed by the one-line `opentelemetry-api<1.46` cap.
- Restored `requirements*.txt`, `Makefile`, README, CLAUDE.md and the smoke test to their state before 98c65a8; removed `requirements*.in` and `renovate.json`. The cap stays. Tests: 1,450 passed, gate ok.
- Lesson (now in the dx-boost skill): a fix must leave developers with less to know and do, not more.
- Scores back to their cycle-1 values for Automation & bots (2.3), Maintaining (5.4) and Setup (7.6); they'll be re-scored with the re-aimed rubric.

### 2026-12-05: DX-4 dropped (false positive)
- The claim "bare `make` hangs agents" came from reading the Makefile, not from running it. Tested: `make < /dev/null` and `echo | make` print the numbered menu and exit 0 in under a second (`read` gets end-of-input). The menu is good DX for people, and harmless, even useful, for agents.
- Agentic score corrected: Automatable 7 → 9, area 8.4 → 8.8.

### Cycle 2: 2026-12-05: pinned dependencies + Renovate (DX-2)
- **Area:** Automation & bots (also Maintaining, Setup)
- **Problem:** `>=` requirements with no lockfile: 80 of the 136 packages in a fresh install had different versions than a developer venv, and cycle 1 found a fresh install failing 130 tests. Nothing updated dependencies or the SHA-pinned actions.
- **Baseline → target:** 80/136 packages drift, 0 update automation → every install gets the exact versions CI tested, and updates arrive as tested PRs.
- **Decisions (by the user):** lockfile + update bot; Renovate instead of Dependabot. A plain pip-tools lock compiled on macOS dropped the Linux-only keyring packages (`jeepney`, `secretstorage`), so the lock is made with `uv pip compile --universal`, which keeps platform markers. Dependabot's support for uv-compiled requirements files couldn't be confirmed; Renovate documents it.
- **Change:**
  - `requirements.in` / `requirements-test.in`: the loose ranges (hand-edited). `requirements-test.in` is constrained by `requirements.txt`.
  - `requirements.txt` / `requirements-test.txt`: compiled exact pins with platform markers; `kimi-agent-sdk` pinned to a commit.
  - `make lock` (`UPGRADE=1` to upgrade); needs uv for maintainers only. Users and CI still install with plain pip.
  - `renovate.json`: weekly (Monday before 6am UTC), grouped minor/patch Python updates, lock-file maintenance for transitive pins, grouped GitHub Actions updates.
  - Smoke test `test_requirements_are_compiled_locks`: both locks come from `uv pip compile` and every requirement is pinned.
  - README (Make targets) and CLAUDE.md quick start: `make lock`, never hand-edit the locks.
- **Result:** the lock resolves for Linux and macOS on Python 3.12 and 3.14. Fresh CI-like install: 1,451 passed, 1 skipped, gate ok, 56 s; all 135 installed packages match the pins. Local venv synced by `./run-tests.sh`: 0 pin mismatches (1,452 passed). Drift 80/136 → 0.
- **Not yet verified:** Renovate itself. The GitHub App must be installed on the repo; its onboarding PR validates `renovate.json` (a local validator run was blocked by permissions).
- **Follow-ups:** DX-11 (check that the locks are fresh relative to the .in files).

### Cycle 1: 2026-12-04: CI runs the test suite (DX-1)
- **Area:** CI
- **Problem:** no workflow ran the 1,450 tests or the code-health gate; 67 direct pushes to main in 30 days relied on local runs.
- **Baseline → target:** 0 automated checks per push → full `./run-tests.sh` (tests + health gate) on every push to main and every PR, under 5 min.
- **Change:** `.github/workflows/tests.yml` runs `./run-tests.sh` on push to main, pull requests and manual dispatch (Python 3.12, pip cache, aihealth v0.7.2 so the gate runs, a git identity for tests that commit, SHA-pinned actions like the badge workflow). E2E stays out (spends tokens).
- **Found while verifying:** a CI-like run (fresh clone, empty HOME, minimal PATH, fresh venv) failed **130 tests**: fastapi 0.165.1 calls `opentelemetry._logs.get_logger()` positionally, and opentelemetry-api 1.46.0 made those arguments keyword-only. Local venvs passed only because they held older versions. Fixed by capping `opentelemetry-api<1.46` in `requirements.txt` (commented, with a removal condition). A fresh install of the dashboard was very likely broken for new users too.
- **Result:** CI-like run green: 1,449 passed, 1 skipped (graphify not installed), health gate ok (9.80 / 9.73), 60 s including the install (M, simulated locally). First GitHub run (47454261888, commit 220f903): green in 2m12s, 1,449 passed, gate ok. CI score 2.0 → 8.2.
- **Follow-ups:** DX-2 raised to priority 12 (the drift is real, not hypothetical). Add a Tests badge to the README once the workflow has run.

### Cycle 1: 2026-12-04: audit
- Scorecard created (20 areas scored, 2 n/a), then re-scored on the 1–10 scale (ai-health bands). Measured: test suite, 1,450 passed in 39 s. Code health 9.80 healthy.
- Alert (< 4): CI 2.0, Automation & bots 2.3, Issues & backlog 3.0, Performance 3.2, Releases & changelog 3.4. No area is Healthy (≥ 9) yet.
- Recommended next: DX-1 (CI workflow running `./run-tests.sh`).
- Note: this audit entry predates the DX-1 entry above.
