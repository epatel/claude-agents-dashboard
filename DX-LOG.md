# DX Log

## Backlog

Priority = Frequency × Pain × Reach ÷ Cost, each scored 1–3, so priority ranges from 0.3 to 27.
**Cost** is the work to build the fix *plus* anything new developers must learn or do afterwards (a new tool, file, command or chore). A fix that adds ongoing work gets Cost 3.

| ID | Pain point (in the developer's words) | Journey | Source | Evidence | Freq | Pain | Reach | Cost | Priority | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| DX-12 | If an upstream release breaks a fresh install while nobody is pushing, nobody finds out until a user hits it | Keep it healthy | tried | Cycle 1: a fresh install failed 130 tests while local venvs passed; CI only runs on push/PR | 1 | 3 | 2 | 1 | 6 | done |
| DX-3 | When something misbehaves there's no way to get more detail: logging is fixed at INFO | Debug it | inspected | `src/main.py:212`, `src/manage.py:12`; no option in `run.sh`, no env var in `src/` | 2 | 1 | 2 | 1 | 4 | done |
| DX-13 | The release steps (bump `wrappers/macos/VERSION`, tag, write notes) aren't written down anywhere | Ship it | inspected | Release commits change only `VERSION`; no release section in the README | 1 | 1 | 1 | 1 | 1 | done |
| DX-5 | Python edits need a manual `run.sh` restart, which can also drop running agents | Make a change | inspected | No reload option; the developer doesn't feel this as pain (2026-12-05) | 3 | 1 | 1 | 2 | 1.5 | open |
| DX-10 | No easy way to find out what's slow | Debug it | inspected | No profiling scripts; low relevance for a local tool | 1 | 1 | 1 | 2 | 0.5 | open |
| DX-6 | Checking UI flows end to end needs real agents and costs tokens | Check it | inspected | E2E spawns real agents; the developer doesn't feel this as pain | 1 | 1 | 1 | 3 | 0.3 | open |
| DX-9 | No linter/formatter; style is kept by aihealth and review | Keep it healthy | inspected | No ruff config. A new tool to learn (Cost 3) | 1 | 1 | 1 | 3 | 0.3 | open |
| DX-1 | No CI ran the tests or the health gate | Check it | tried | Done in cycle 1 | | | | | | done |
| DX-2 | Fresh installs drift from tested versions | Keep it healthy | tried | Lockfile + Renovate added more burden than it removed; rolled back | | | | | | dropped |
| DX-4 | Bare `make` hangs without a terminal | — | inspected | False: it prints the menu and exits | | | | | | dropped |
| DX-7 | Releases are hand-made | Ship it | inspected | Replaced by DX-13 (releases are a 1-line bump; only the docs are missing) | | | | | | dropped |
| DX-8 | No CONTRIBUTING or issue/PR templates | Work together | inspected | Solo project; Work together is n/a | | | | | | dropped |
| DX-11 | Lock freshness check | Keep it healthy | inspected | Lockfile rolled back | | | | | | dropped |

Source: `asked` (the developer said it), `tried` (reproduced), `inspected` (read from files, not reproduced).
Status: `open`, `picked`, `done`, `dropped` (with a reason in History).

## History

Newest entry first.

### Cycle 5: 2026-12-05: release steps written down (DX-13)
- **Journey:** Ship it
- **Problem:** the release steps (bump VERSION, build the zip, publish) existed only in the maintainer's head and in past commits.
- **Before → target:** reconstruct from `git show v1.5.4` and `gh release view` → three numbered steps in one place.
- **Change:** a "Releasing" section in `wrappers/macos/README.md`: bump and commit `VERSION`, `make notarize` (or `make zip`) after the bump commit, then `gh release create … <zip>`. Paths and the zip name were checked against the wrapper Makefile.
- **New for developers to know or do:** nothing; it documents what's already done.
- **Result:** Ship it 7.3 → 7.8 (Clarity 6 → 8). Unverified: whether past releases used `make notarize` or `make zip` (both produce the same file name).

### Cycle 4: 2026-12-05: LOG_LEVEL for more detail (DX-3)
- **Journey:** Debug it
- **Problem:** when something misbehaves there's no way to get more detail; logging is fixed at INFO.
- **Before → target:** no knob → one documented env var, with a clear message on a typo.
- **Change:** `src/main.py` reads `LOG_LEVEL` (DEBUG, INFO, WARNING, ERROR; default INFO) for app, library and uvicorn logging. An unknown value prints `⚠️ Unknown LOG_LEVEL='LOUD'; use one of … Using INFO.` One line in the README next to the run options. 3 unit tests.
- **Found while trying:** only 2 `logger.debug` calls exist in `src/`, so a dashboard-only level would have shown almost nothing new. The level applies to libraries too (aiosqlite, the agent SDK, uvicorn), which is where the detail is.
- **New for developers to know or do:** nothing required; `LOG_LEVEL=DEBUG` is opt-in.
- **Result:** tried against a scratch project: default 0 DEBUG lines, `LOG_LEVEL=DEBUG` 57 in the first 12 s (aiosqlite, migrations, …), `LOG_LEVEL=loud` warns and uses INFO. Tests 1,453 passed, gate ok, `src/main.py` health 9.42 → 9.43. Debug it 5.5 → 7.0.
- **Side note:** `print()` output (banner, warning) is lost if the server is killed while stdout goes to a file; terminals are unaffected.

### Cycle 3: 2026-12-05: weekly fresh-install run (DX-12)
- **Journey:** Keep it healthy
- **Problem:** if an upstream release breaks a fresh install while nobody is pushing, users find out first (cycle 1 found exactly this: 130 failing tests).
- **Before → target:** breakage noticed only on the next push → noticed within a week, with an email.
- **Change:** `schedule: cron "0 6 * * 1"` (Mondays 06:00 UTC) in `.github/workflows/tests.yml`. The same job always installs fresh.
- **New for developers to know or do:** nothing. A failure email arrives only when something broke.
- **Result:** the workflow parses; the job is unchanged and green on push. The first scheduled run is next Monday. Keep it healthy 7.5 → 7.8 (Trust 7 → 8).
- **Note:** GitHub pauses scheduled workflows after 60 days without repo activity.

### 2026-12-05: rescore with the re-aimed rubric (developer journeys)
- Asked the developer what's annoying, slow or confusing: nothing in particular. Scored from inspection, reusing tried evidence (tests 39 s, CI ~2 min, fresh install ~40 s).
- Lowest: Debug it 5.5, Make a change 7.0, Ship it 7.3, Keep it healthy 7.5. Work together is n/a (solo). Nothing in Alert.
- Backlog translated to the new format: Cost now includes what developers must newly learn or do. DX-7, DX-8 and DX-11 dropped; DX-12 and DX-13 added.
- Recommended next: DX-12, a weekly scheduled run of the existing Tests workflow (one line in `tests.yml`, nothing new to learn).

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
