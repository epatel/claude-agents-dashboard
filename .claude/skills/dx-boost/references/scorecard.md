# DX Scorecard rubric

DX is how it feels for a developer to work in the project. Can I understand it? How much must I do by hand? How fast do I see a result? Can I trust what I see?

## Dimensions

Score each journey from **1 to 10** for each dimension. 10 is effortless, and 1 is severe friction. The scale and the bands are the same as the code-health score of [ai-health](https://github.com/epatel/ai-health).

| Dimension | Question | 1 | 5 | 10 |
|---|---|---|---|---|
| **Clarity** | Do I understand what to do, and why? | Only some people know it, or the docs are confusing | The docs have it, but I must search | It is clear from the README or the tool |
| **Effort** | How many manual steps are there, and how much must I remember? | Many steps, the order is important, and it is easy to forget one | A small number of documented commands | One command, nothing to remember |
| **Speed** | How long until I see a result? | Hours, or I must wait for another person | Several minutes | Seconds |
| **Trust** | Does it work every time? Do I believe the result? Do the errors tell me what to do? | It fails at random, or the failures are not clear | It works with known workarounds | It always works, and failures tell what to fix |

The score of a journey is the average of its dimensions, with one decimal. Mark a dimension `n/a` if it does not apply.

**Bands (the same as ai-health):**

| Band | Score | Meaning |
|---|---|---|
| **Healthy** | ≥ 9 | Do not change it |
| **Warning** | 4 to < 9 | Friction that is worth a backlog item |
| **Alert** | < 4 | Real pain. These are the first items for a cycle |

Give 9–10 only to a journey with nothing left to fix. If you can name a specific improvement, the score is less than 9.

## Journeys

Score what a developer does and feels, not the list of tools. A missing tool is a problem only if a journey hurts without it.

| # | Journey | The question of the developer | Evidence to examine |
|---|---|---|---|
| 1 | **Get started** | How do I go from a fresh clone to a running project? | README, setup scripts, toolchain version files, `.env.example`, necessary logins and services |
| 2 | **Understand the code** | Where are things, and why is the code built this way? | README, architecture docs, CLAUDE.md, directory layout, recorded decisions |
| 3 | **Make a change** | How fast do I see the effect of an edit? | Development and watch scripts, hot reload, build time, realistic local data or fakes |
| 4 | **Check it** | How do I know that my change works and that nothing broke? | Test commands, test time, how to run one test, CI time and random failures, review time |
| 5 | **Debug it** | When something is wrong, how fast do I find the cause? | Error messages, log levels, debugger setup, profiling for slow code |
| 6 | **Ship it** | How do I release or deploy, and how do I undo it? | Release and deploy scripts and docs, changelog, rollback |
| 7 | **Keep it healthy** | How difficult are upgrades, code health, and secrets? | Dependency upgrades, lint and format setup, `aihealth scan .`, secret handling |
| 8 | **Work together** | Can other people take work, contribute, and review? | Issues, pull-request flow, CONTRIBUTING, review time. `n/a` for a project with one person |

Mark a journey `n/a` when it does not apply. Examples are Ship it for a personal script, or Work together for a project with one person. Do not give it a low score.

## Methods

- **Ask:** the pain points of the developer come first. They are more important than all that an inspection finds.
- **Inspect:** read the files and the configuration, then estimate. This is fast and rough. Do it for each journey.
- **Fresh clone:** clone into a temporary directory. Follow the documented setup and tests with an empty `HOME`, a minimal `PATH`, and no venv or caches. This finds what local setups hide. Do it in each audit.
- **Try:** run the steps and measure the time. Do it for the 2–3 lowest journeys. Also do it for each claim that something hangs, fails, or is slow. Run with no terminal (`< /dev/null`) and a timeout. Ask the user first if it installs packages, starts services, or uses the network.

## Side checks

- **Agents:** for each journey, write down if an agent can also do it. Do not give a separate score. The answer mostly follows from Clarity and Effort.
- **ai-health:** if `aihealth` is on the `PATH` or the repo has `.aihealth.toml`, run `aihealth scan .`. Write the score under Keep it healthy. Show it next to the DX scores, but never use it as a DX score.
