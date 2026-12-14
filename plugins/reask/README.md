# reask

The `/reask` skill cancels the answer given to an `AskUserQuestion` question and asks the same question again, with the same options and the same previews. The previous choice is marked "(previous choice)", written in the user's language (in French: « (choix précédent) »).

Before it asks the question again, it stops the work started on the previous answer (subagents, background tasks).

## When to use it

- After a wrong choice: `/reask`, « je change d'avis » ("I changed my mind"), « annule mon choix » ("cancel my choice").
- To go back to a question other than the last one: an argument identifies it (`/reask le choix du port`).

## What it produces

- The inventory of what the previous answer triggered, in three groups: local and reversible (files, notes), local and committed (commit, installed package), external (push, PR, message).
- The same question, asked again unchanged.
- If the new answer is the same, nothing is undone.
- Otherwise, the skill undoes the local reversible changes on its own, asks before any revert, and never touches external actions on its own.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install reask --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install reask@feraudet
```

## Requirements

- Claude Code with the `AskUserQuestion`, `TaskStop` and `SendMessage` tools.
- `jq`, only after a context compaction.

## Limits

- The `jq` filter reads the session transcript, and the transcript format depends on the Claude Code version.
