# optimize

The `/optimize` skill measures where the time of a recent piece of work went: a change, a PR or a session. It looks at tests, subagents, reviews and waits, then proposes fixes with numbers.

## When to use it

- A piece of work felt too long.

## What it produces

- A table of the time sinks, in minutes and with evidence.
- Fixes with numbers.
- The fixes you keep, written to the memory or the config of the repo.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install optimize --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install optimize@feraudet
```

## Requirements

- `git`.
- `gh`, for PRs and runs.

## Limits

- The fixes for tests mostly target pytest.
