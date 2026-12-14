---
name: parallel
description: Takes the current and upcoming tasks (conversation, tasks.md, OpenSpec changes, agents, worktrees), finds what depends on nothing else, and runs as much work as possible in parallel (one subagent and one worktree per stream), wave by wave to the end. Use when "/parallel", "parallélise", "lance tout en parallèle", "avance sur tout en même temps", "qu'est-ce qu'on peut faire en parallèle", "parallelize", "run everything in parallel", "move forward on everything at once", "what can we do in parallel".
---

# Skill: parallel

**Triggers**: `/parallel`, « parallélise », « lance tout en parallèle », « avance sur tout en même temps », « qu'est-ce qu'on peut paralléliser », "parallelize", "run everything in parallel", "what can we parallelize"

**Description**: Inventory of the current and upcoming tasks, dependency graph, then execution in waves: each wave starts all the independent streams at once, only the same code or the same resource waits.

**Language**: write everything this skill produces for the user (plan, tables, questions, final report) in the user's language. The templates below are in English: translate them when the user speaks another language.

---

## Instructions

### 1. Inventory: everything left to do

Read the real state, not the memory. Sources, in order:

- The conversation: current goal, promised tasks, "next steps" proposed and accepted.
- The skill argument if there is one (a change, a plan, a list): it narrows the scope.
- If the repo uses OpenSpec: `openspec list` and, for each change in progress, the open boxes of `openspec/changes/<nom>/tasks.md` and `plan.md`.
- The subagent ledgers (for example `.superpowers/sdd/*/progress.md`) if they exist.
- `ListAgents`: subagents still running (do not restart their work).
- `git worktree list`, `git branch --no-merged origin/main`, `gh pr list --author @me`: open branches and PRs, red CI to fix.
- The tasks set aside in the project memory only if the user declared them "to do".

Output: a list of tasks, each with a short id (`T1`, `T2`...), one sentence, its source.

### 2. Dependencies: what prevents running at the same time

For each task, note what it **reads** and what it **writes**:

- Files and symbols (same file, same module, same numbered migration = conflict).
- Shared resources with a lock: `terraform`/`tofu apply` (only one at a time, applies grouped under a lock), store migrations, publication of a card, remote state, LLM budget of the day.
- Forced order: TDD (red commit before the code, if the repo requires it), design before plan before code, merge before apply ("commit on `origin/main`"), apply before migration.
- Human decisions: a task that waits for the user (architecture choice, secret, prod, destroy, write outside the permissions written in `CLAUDE.local.md` or the project memory) leaves the parallel set; it goes to the "to decide" list.

Two tasks can run in parallel if neither writes what the other reads or writes, and if no order links them. When in doubt about a shared file, split the task rather than serialize it.

### 3. Waves

- Wave 1: all the tasks with no open dependency. Wave N: those unblocked by wave N-1.
- Group in the same stream the small tasks that touch the same code (one subagent, one worktree): fewer merge conflicts.
- Split into separate streams everything that touches different code, even if it is small.
- The synchronization points (apply, migration, merge of several branches) are separate steps, done by me, not by a subagent.
- Limit: 10 subagents per wave. Beyond that, add one more wave.

Show the plan in a short table:

| Wave | Stream | Tasks | Worktree | Waits for |
|---|---|---|---|---|

Then the "to decide" list (what waits for the user) and what stays sequential, with the reason in one line.

### 4. Validation

One single `AskUserQuestion` question: « Start wave 1 (N streams)? », options « Run all the waves to the end (Recommended) », « Wave 1 only », « Change the plan ». If the "to decide" questions block a wave, ask them in the same call (4 questions at most).

If the project has permanent permissions (`CLAUDE.local.md`, memory "always parallelize", "execution by subagents"), do not ask again for the execution mode, only for the decisions.

### 5. Starting a wave

- **All the `Agent` calls of the wave in one single message**, so they really run at the same time.
- One worktree per stream, at the path the project requires (e.g. `.claude/worktrees/<nom>`, never a temporary folder if the project forbids it), created by me before the start, or `isolation: "worktree"` if the project has no rule.
- Worktree without the environment file ignored by git (a `.env` that I am not allowed to copy): the tests do not start there. Then keep the streams in the same worktree, on disjoint files. Each stream commits only its paths (`git commit -m … -- <chemins>`, never `-a` nor `add -A`), and I tick myself the boxes of a shared file such as `tasks.md`.
- Model set at each dispatch: the most capable for a design task or tricky code, a faster model for a mechanical task.
- A read-only stream (research, audit) needs no worktree.
- If the project sets a writing rule for texts read by humans (report, page, UI labels), for example a dedicated tool or model, this stream follows that rule rather than going to a subagent as is; I do it while the subagents of the other streams run.
- More than 3 streams that each need an independent check: if the `Workflow` tool is available, a `Workflow` (load `workflow-authoring` first) rather than isolated `Agent` calls; `/parallel` counts as approval for multi-agent orchestration.

Each brief is self-contained (the subagent sees nothing else) and contains:

1. The goal of the stream, the tasks (`T1`, `T3`) and their verifiable done criterion.
2. The worktree and the branch. If the project uses Serena: paths prefixed by `.claude/worktrees/<nom>/`, `relative_path` always passed, never `activate_project`.
3. The repo rules that apply (TDD, language, writing style, commit conventions, no trace of Claude if the repo requires it).
4. **Never `git stash`** (stack shared between worktrees): WIP commit instead.
5. What the stream must not touch (files of another stream, apply, migrations, push on `main`).
6. The expected output: commits made, tests run and their output, boxes ticked, what is left.

### 6. Between two waves

- Wait for the notifications, without commenting while it runs.
- Review each output: tests really run, red commit present if TDD, nothing out of scope. A stream that fails is restarted once with the cause, otherwise it goes to "to decide".
- Do the synchronization points myself: merge or rebase of the branches in dependency order, PR and CI according to the repo rules, applies grouped under one single lock, migrations.
- Tick the boxes of `tasks.md` whose check passes.
- Recompute the waves: a task found along the way enters the graph, it is not added at the end of the list.

### 7. End

Final table: task, status (done, blocked, to decide), proof (commit, PR with full URL, test output). Then the proposed next step through `AskUserQuestion` if something is left.

Clean up the worktrees whose PR is merged.

---

## Improvement

This skill improves with use, without the user asking: as soon as something is learned that will help next time (the user's correction, conflict between two streams that should have been seen, shared resource forgotten, brief that missed a rule, command that fails and its fix), fix this `SKILL.md` at the step it concerns, in one short rule with its reason, and say so in one line: « Skill `/parallel` updated: ... ». Replace a rule that became wrong rather than stacking another one. No one-off fact of the session and no secret.
