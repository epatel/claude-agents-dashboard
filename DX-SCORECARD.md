# DX Scorecard

Scores run from 10 (effortless) to 1 (severe friction), with the same bands as ai-health: **Healthy** ≥ 9, **Warning** 4 to < 9, **Alert** < 4. Each journey's score is the average of its dimensions: Clarity, Effort, Speed, Trust.
Method: **I** = inspected (estimated from files), **T** = tried (ran and timed).
Add a new column for each cycle and keep the old ones; the trend is the point.

Code health (ai-health): **9.80 healthy** (201 files, 0 warning, 0 alert), 2026-12-05.

Scored with the developer-journey rubric from 2026-12-05. Earlier scores used a 22-area rubric; see git history before commit 3e16d17.

| # | Journey | C2 2026-12-05 | Band | Notes (latest) |
|---|---|---|---|---|
| 1 | Get started | 8.0 T (~40 s install) | Warning | `setup-todo-list.md` + `/project-setup`; `run.sh` builds the venv itself. Needs GitHub (kimi fork) and a Claude Code login |
| 2 | Understand the code | 8.3 I | Warning | CLAUDE.md + card routing + ARCHITECTURE card + `docs/item-states.md`; README is 740 lines |
| 3 | Make a change | 7.0 I | Warning | Frontend edits: refresh. Python edits: restart `run.sh` (not felt as pain) |
| 4 | Check it | 8.8 T (39 s local, ~2 min CI) | Warning | One command, one test via a path or `-k`, health gate, CI on push/PR; E2E costs tokens |
| 5 | Debug it | 5.5 I → 7.0 T | Warning | `LOG_LEVEL=DEBUG ./run.sh` for detail (tried); no debugger setup |
| 6 | Ship it | 7.3 I → 7.8 I | Warning | A release is a VERSION bump, `make notarize`, `gh release create`; now written down in `wrappers/macos/README.md` |
| 7 | Keep it healthy | 7.5 I → 7.8 I | Warning | aihealth 9.80, delta before commits, gate in tests + CI; deps `>=` (one capped); weekly fresh-install CI run catches upstream breakage |
| 8 | Work together | n/a | | Solo project (0 issues, 0 PRs) |

Cell format: `6.2 I` or `2.8 T (23 min, 14 steps)`. Use `n/a` for journeys that don't fit the project.

## Details: cycle 2

| Journey | Clarity | Effort | Speed | Trust | Evidence |
|---|---|---|---|---|---|
| Get started | 9 | 8 | 8 | 7 | README Setup, `setup-todo-list.md`; a fresh install in the CI-like run took ~40 s before the tests; the git dep needs GitHub; a fresh install broke once this week (now CI-guarded, capped) |
| Understand the code | 9 | 8 | 8 | 8 | `CLAUDE.md`, `AGENT_FILES/CARDS/README.md` (load-when routing), `ARCHITECTURE.md`; README is long and mixes user and contributor docs |
| Make a change | 7 | 7 | 6 | 8 | No bundler (JS: refresh); no reload for Python; the developer reports no pain here |
| Check it | 9 | 9 | 8 | 9 | `./run-tests.sh`: 1,450 passed in 39 s, 0 flaky; `tests.yml` green on push (~2 min); `make test_filter F=` |
| Debug it | 7 | 7 | 7 | 7 | After DX-3: `LOG_LEVEL` env var (README), clear warning on typos, library + uvicorn detail; no `.vscode` launch config. Before: 5, 5, 6, 6 |
| Ship it | 8 | 7 | 8 | 8 | After DX-13: "Releasing" in `wrappers/macos/README.md`; `git show v1.5.4`: 1 file (`VERSION`); short hand-written notes. Before: Clarity 6 |
| Keep it healthy | 8 | 7 | 8 | 8 | `aihealth scan .` 9.80; CLAUDE.md asks for `aihealth delta`; `requirements.txt` `>=` with the `opentelemetry-api<1.46` cap; CI also runs weekly on a fresh install (DX-12) |
| Work together | n/a | n/a | n/a | n/a | `gh issue list` / `gh pr list`: 0 |

Side check, agents: Get started, Check it and Understand the code work well for agents (CLAUDE.md, non-interactive commands; bare `make` prints its menu and exits).
