---
name: dx-boost
description: Improve the developer experience (DX) of a project in short, measured cycles. DX is how easy it is for people to understand the project, get started, make and check changes, debug, ship, and keep it healthy. The skill asks the developer what hurts and checks a fresh clone in a clean environment. It scores 8 developer journeys for clarity, effort, speed, and trust (1–10, the bands of ai-health). Then it fixes one pain point at a time with the smallest change, so that developers have less to know and do. It keeps the results in one short DX-LOG.md. Use this skill when the user wants to improve DX or developer productivity, or to make a repo easier and faster to work in. Also use it to make onboarding or setup less painful, or to find friction in the development, test, debug, or release workflow. Use it to audit or score the DX of a repo. Use it when the user asks "what should we improve next" in a project with a DX-LOG.md. Use it even if the user does not say "DX".
---

# dx-boost

DX is for people. A project must be easy to understand and need few manual steps. It must give fast feedback. It earns trust when it works every time and says clearly what went wrong. Each cycle finds **one** thing that hurts. The cycle fixes it with the smallest change and shows that it got better.

Keep the cycles short. Aim for about **10 minutes for an audit** and **30 minutes for a cycle**. Small, quick improvements that stay are worth more than big ones that add work to maintain.

```mermaid
flowchart LR
    A[1. Ask] --> S[2. Score] --> P[3. Pick] --> D[4. Define] --> I[5. Implement] --> V[6. Verify] --> R[7. Record] --> A
```

## Choose the mode

| Situation | Mode | Steps |
|---|---|---|
| The user wants an audit or asks "what is wrong", or the project has no `DX-LOG.md` | **audit** | 1 → 3, then stop with a recommendation |
| The user wants a fix now, and a backlog exists | **cycle** | 4 → 7 on the picked item |
| The user asks to re-score or "how are we doing" | **rescore** | 2 only, as a new score column |

Stop before step 5 unless the user already chose the item to fix. The developer decides which pain is most important.

## 1. Ask

Ask the developer one question: **"What is annoying, slow, or confusing when you work on this?"** The answer is the best evidence that you can get. It is more important than all that you find in the files. If the developer has no answer or is not available, continue to step 2.

## 2. Score

Read `references/scorecard.md`. It gives the 4 dimensions (Clarity, Effort, Speed, Trust) and the 8 journeys.

1. **Do the fresh-clone check.** This check is the core of each audit.
   - Clone the repo into a temporary directory.
   - Follow the documented setup and test steps in a clean environment: an empty `HOME`, a minimal `PATH` with only the documented prerequisites, no venv or caches, and no terminal.
   - Measure the time and count the steps.
   - A newcomer and CI meet the project this way. The check finds what local setups hide: missing steps, prerequisites that the docs do not name, and dependency drift that only a fresh install gets.
   - Ask the user before the check installs packages from the network.
2. **Inspect each journey** quickly: the README, scripts, CI configuration, and docs. Write down the evidence for each score: a file, a command, or a number. Without evidence, a later cycle cannot improve the score. Mark a journey `n/a` if it does not apply to the project.
3. **Try the 2–3 lowest journeys** and each problem that the developer named. Run the steps, measure the time, and count the steps. Ask the user before you install packages, start services, or use the network.
4. **Verify claims about behavior before you trust them.** If a claim says "this hangs", "this fails", or "this is slow", try it with no terminal (`< /dev/null`) and a timeout. Code that you only read can give false positives that look correct. If you cannot try it, mark it unverified.
5. Write the scores into the **Scores** table of `DX-LOG.md`, one column for each cycle.
   - If the project has a `DX-LOG.md`, use it where it is.
   - For a new log, copy `assets/DX-LOG.md` into the folder for living docs (for example `docs/`). If the project has no such folder, use the repo root.
   - In the Notes column, give the evidence in a few words. Do not add tables for each dimension.

Do not spend much time on this step. A rough score with evidence is sufficient to pick the next fix.

## 3. Pick

Change the low scores and the answers of the developer into items in the Backlog table of `DX-LOG.md`. Write each item as the developer feels it. Write "To run one test file, you must know a pytest flag that the docs do not show", not "Testing 4.1". Give each item a stable ID (`DX-1`, …), and merge duplicates.

**Make sure that it is friction.** A convenience for people is good DX. Examples are an interactive menu, a prompt with a default, or colored output. A missing tool is a problem only if a journey hurts without it.

Give Frequency, Pain, Reach, and **Cost** a value from 1 to 3. Priority = F × P × R ÷ Cost. **Cost includes all new things that developers must learn or do after the fix**: a new tool, file, command, bot, or task. A fix that adds work after the change gets Cost 3, even if it is quick to make.

Show the top 3 items, each with one line that tells why. Recommend one. Prefer small fixes that remove steps. In audit mode, stop here.

**Know when to stop.** If the developer has no pain and no journey is in Alert, tell the user. Recommend that the loop stops. Do not continue with low-priority items, because fixes for problems that nobody feels are mostly churn. Start a new cycle when something starts to hurt.

## 4. Define

Set the status of the item to `picked`. Write the "before" and the target as the developer sees them. Add a number where possible: "first run: 23 min, 14 manual steps → less than 5 min, 1 command."

## 5. Implement

Make the smallest change that gets to the target. Follow the conventions of the repo. These are good types of change:
- a script or make target that replaces manual steps
- a clearer error message
- a default that removes a decision
- a doc fix where people get stuck
- a faster feedback loop

Before you finish, list **all that developers must now know or do.** The list must be empty, or the change must clearly be worth it. Stop if the change needs a new tool, file format, service, or bot. Also stop if it needs a decision that only the user can make. Then offer the user a smaller version, or ask the user first.

Stop and tell the user if the change takes more than about 30 minutes, needs research, or continues to find more problems. Then split the change, or record what you learned and pick a smaller item.

Commit or open a pull request only if the user asks.

## 6. Verify

Measure again in the same way as before, and score that journey again. If the change did not help, say so clearly. Then undo the change or try a different approach.

## 7. Record

In `DX-LOG.md`, set the status of the item to `done`, or to `dropped` with the reason. Add a short History entry of a few lines. Give the problem, the before → after values, the change, **all that is new for developers to know or do**, and the change in score. Update the cell of the journey in the Scores table.

## Summary to the user

End with a short summary:
- what you found or fixed, with before → after numbers
- the next recommended item
- the path to `DX-LOG.md`

Make it easy to read quickly. The details go in the log.
