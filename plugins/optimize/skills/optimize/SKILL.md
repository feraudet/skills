---
name: optimize
description: Measures where the time of a recent piece of work went (a change, a PR or a session, with its tests, subagents, reviews, waits, restarts), ranks the items by minutes lost, proposes costed fixes and applies the ones the user chooses (memory, briefs, CLAUDE.md, test config). Use when "/optimize", « pourquoi c'est si long », « où est passé le temps », « ça traîne », « accélère les changes », « optimise le workflow », "why is it so slow", "where did the time go", "it drags on", "speed up the changes", "optimize the workflow".
---

# Skill: optimize

**Triggers**: `/optimize`, « pourquoi est-ce si long », « où est passé le temps », « ça traîne », « optimise le workflow », « accélère les modifs », "why is it so slow", "where did the time go", "optimize the workflow"

**Description**: Measured analysis of the time of a piece of work (change, PR, session), items ranked by minutes, costed fixes, application of the ones the user approves.

**Language**: write everything this skill produces for the user (scope line, table, questions, summary) in the user's language. The templates below are in English: translate them when the user speaks another language.

---

## Instructions

### 1. The scope

- `/optimize <change|PR|branche>`: that piece of work.
- `/optimize` alone: the last piece of work delivered in the session, plus the one in progress if there is one.
- Say in one line what is measured, from what time to what time, in which time zone. Bring all the times to the user's time zone, for example `TZ=<fuseau> git log --date=format-local:%H:%M`.

### 2. Measure, never estimate from memory

Read in parallel what exists:

- **Git**: `git log --format='%h %ad %s' --date=format-local:%H:%M <base>..<head>` (including the branches already merged: `gh pr view <n> --json commits,createdAt,mergedAt`). The gap between two commits is the time of one step.
- **Ledgers** of subagents (for example `.superpowers/sdd/*/progress.md`), task reports (`task-*-report.md`): duration of each implementer, review, wave of fixes.
- **Session notifications**: each `task-notification` gives `duration_ms`, `tool_uses`, `subagent_tokens` of an agent; each background command gives its duration (`in 1254.78s`). Read the conversation again to add them up.
- **Test suites**: the end line of pytest (`N passed in 1026.02s`), how many times each suite ran, with which options (`-x`, `-n`), and what the project already allows (`pytest-xdist` in the `pyproject.toml`, selection by diff in the CI or a spec).
- **CI**: `gh run list --json createdAt,updatedAt,name,conclusion` on the runs of the PR.
- **Waits**: time between a question asked and the user's answer, between a green PR and its merge, between the end of an agent and its restart (a change lead that hands back control without having finished is a measurable dead time).
- **What the work threw away**: abandoned approach, task done again, suite restarted because it stopped at the first failure.

### 3. Rank the items

A table, from the most costly to the least costly, in measured minutes:

| Item | Measured time | Share of the time | Why (the cause, with the proof) |
|---|---|---|---|

Rules:

- Each row cites its proof (a commit, a notification duration, a pytest output). A row without proof does not go into the table.
- Separate work time (code, tests, reviews), machine time (suites, CI, applies) and wait time (the user, a third party, a restart). A wait for the user is not a defect to fix, unless it comes from an avoidable question.
- Tell apart what is useful (a review that found a real defect) from what is lost (a suite restarted, an agent left idle). Say so in the cause.
- Units: minutes and hours (« 38 min », « 1 h 45 min »), never a decimal, never « ~ ».

### 4. Propose the fixes

For each lost item, a concrete fix with its estimated gain on the measured work (« 20 min → 3 to 5 min »). Examples of families, to check on the project before proposing them:

- **Tests**: `-n auto` if `pytest-xdist` is there; run only the tests of the package touched and of its dependents during the work; the full suite only once, in the background, during the final review; never `-x` on a long suite that will have to be run again.
- **Subagents**: fewer subagents for small tasks, a cheaper model for a mechanical task, briefs that avoid re-reading the context, no change lead that cannot wait for its children.
- **Reviews**: depending on the risk (the project rule), a targeted review done by oneself on a small diff.
- **Parallelism**: what could run at the same time (review and full suite, two independent changes), see `/parallel`.
- **Waits**: a decision asked earlier, permanent permissions to propose (`/autonomous`).

Then one single `AskUserQuestion` question, `multiSelect: true`, one option per fix (the biggest gain first, marked « (Recommended) »), 4 options at most.

### 5. Apply what the user chooses

- **Always**: one project `feedback` memory per fix kept (rule, **Why** with the measured minutes and the reason given by the user, **How to apply**), indexed in `MEMORY.md`. Also note the fixes **not kept**, so as not to force them later.
- **If a piece of work is running**: send the rule to the running agents (`SendMessage`), so it applies at once.
- **If the fix is a config** (pytest options, CLAUDE.md of the repo, CI workflow): prepare the change and deliver it according to the repo rules (branch, PR); ask before writing in a repo where the permissions do not cover this change.
- Say in one line what is applied and where.

### 6. Do not

- Do not rewrite a table from a previous `/optimize`: measure everything again.
- Do not count a pause of the user as lost time.
- Do not propose a fix that the user already refused (read the `feedback` memories first), unless there is a new fact, stated as such.

---

## Improvement

This skill improves with use, without the user asking: as soon as a measure is missing (a forgotten source of duration, a command that fails and its fix), a fix turns out wrong or an item was badly ranked, fix this `SKILL.md` at the step it concerns, in one short rule with its reason, and say so in one line: « Skill `/optimize` updated: ... ». No one-off fact of the session and no secret.
