# parallel

The `/parallel` skill takes the current and upcoming tasks of a project (conversation, `tasks.md`, OpenSpec changes, agents, worktrees) and finds the ones that depend on nothing. It runs them in parallel, wave by wave, with one subagent and one Git worktree per stream.

## When to use it

- A project has several independent tasks that wait to be handled one by one.
- You need to know what can move forward at the same time before you start the work.

## What it produces

- A plan in waves, with at most 10 subagents per wave.
- A final table with the proof of each finished task.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install parallel --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install parallel@feraudet
```

## Requirements

- `git`.
- `gh`, optional, for PRs and CI.
- The superpowers plugin and Serena, optional.
