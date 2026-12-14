# autonomous

The `/autonomous` skill lists what will block Claude before the end of the current goal: permissions, secrets, connections, decisions. It asks the permission questions once, instead of interrupting the work at each step.

## When to use it

- Before you let Claude work alone on a long goal.
- To know up to which step it can go without intervention.

## What it produces

- A table "upcoming step, blocker, category, what is needed".
- The classification of each action into five categories: already allowed, permanent permission possible, action that only the user can do, always to confirm, design decision.
- The step up to which Claude can go alone.
- The answers, saved in the plan or the memory of the project. The value of a secret is never saved.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install autonomous --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install autonomous@feraudet
```

## Requirements

- No mandatory tool.
