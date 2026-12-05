# DX Log

How easy the dashboard is to work on, kept by the dx-boost process.

## Scores

1–10, same bands as ai-health: **Healthy** ≥ 9, **Warning** 4 to < 9, **Alert** < 4. Each score is the average of Clarity, Effort, Speed and Trust. **I** = inspected, **T** = tried.

Code health (ai-health): **9.80 healthy**, 2026-12-05.

| Journey | 2026-12-05 | Notes (evidence, in a few words) |
|---|---|---|
| Get started | 8.0 T | Fresh install ~40 s; `setup-todo-list.md`; needs GitHub (kimi fork) and a Claude Code login |
| Understand the code | 8.3 I | CLAUDE.md + card routing + ARCHITECTURE card; README is 740 lines |
| Make a change | 7.0 I | JS: refresh. Python: restart `run.sh` (not felt as pain) |
| Check it | 8.8 T | `./run-tests.sh` 39 s, one test via a path or `-k`; CI on push/PR + weekly (~2 min) |
| Debug it | 7.0 T | `LOG_LEVEL=DEBUG ./run.sh`; no debugger setup |
| Ship it | 7.8 I | VERSION bump, `make notarize`, `gh release create` (in `wrappers/macos/README.md`) |
| Keep it healthy | 7.8 I | aihealth delta + gate; deps `>=` with an `opentelemetry-api<1.46` cap; weekly fresh-install CI |
| Work together | n/a | Solo project |

## Backlog

Priority = Frequency × Pain × Reach ÷ Cost, each scored 1–3. **Cost** includes anything new developers must learn or do afterwards.

| ID | Pain point (in the developer's words) | Journey | Source | Freq | Pain | Reach | Cost | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|
| DX-5 | Python edits need a manual `run.sh` restart, which can drop running agents | Make a change | inspected | 3 | 1 | 1 | 2 | 1.5 | open |
| DX-10 | No easy way to find out what's slow | Debug it | inspected | 1 | 1 | 1 | 2 | 0.5 | open |
| DX-6 | Checking UI flows end to end needs real agents and costs tokens | Check it | inspected | 1 | 1 | 1 | 3 | 0.3 | open |
| DX-9 | No linter/formatter; style is kept by aihealth and review | Keep it healthy | inspected | 1 | 1 | 1 | 3 | 0.3 | open |

None of the open items is felt as pain (2026-12-05), so the loop is paused. Run it again when something starts to hurt.

Done: DX-1, DX-3, DX-12, DX-13. Dropped: DX-2 (cost more than it saved), DX-4 (false positive), DX-7, DX-8, DX-11.

## History

Newest first.

### 2026-12-05: release steps written down (DX-13)
- Three steps in `wrappers/macos/README.md`: bump `VERSION`, `make notarize` (or `make zip`), `gh release create`. Ship it 7.3 → 7.8.
- New for developers: nothing. Unverified: whether releases use `notarize` or `zip`.

### 2026-12-05: `LOG_LEVEL` for more detail (DX-3)
- `LOG_LEVEL` (DEBUG/INFO/WARNING/ERROR, default INFO) sets app, library and uvicorn logging; a typo gets a clear warning. Tried: 0 → 57 DEBUG lines in 12 s. Debug it 5.5 → 7.0.
- New for developers: nothing required (opt-in). Only 2 `logger.debug` calls exist in `src/`, so the detail comes from libraries.

### 2026-12-05: weekly fresh-install CI run (DX-12)
- `schedule: "0 6 * * 1"` in `tests.yml` catches upstream breakage between pushes. Keep it healthy 7.5 → 7.8.
- New for developers: nothing. GitHub pauses schedules after 60 days without repo activity.

### 2026-12-05: process re-aimed at developers
- Rescored on 8 developer journeys (Clarity, Effort, Speed, Trust) instead of 22 tool-centric areas; the developer reported no current pain.
- DX-4 dropped: bare `make` prints its menu and exits without a terminal (tested), so it doesn't hang anything.

### 2026-12-05: lockfile + Renovate, then rolled back (DX-2)
- `uv pip compile --universal` lock, `make lock` and Renovate removed drift (80/136 packages → 0) but added two `.in` files, uv, a GitHub App and weekly PRs for a solo maintainer. Rolled back; CI plus the cap already cover the real pain.

### 2026-12-04: CI runs the test suite (DX-1)
- `.github/workflows/tests.yml` runs `./run-tests.sh` (tests + health gate) on push/PR. Before: no automated checks.
- Verifying it in a clean environment found a fresh install failing 130 tests (fastapi 0.165 vs opentelemetry-api 1.46); fixed with `opentelemetry-api<1.46`. CI green in ~2 min.
- New for developers: nothing. Remove the cap once fastapi passes `get_logger` arguments by keyword.
