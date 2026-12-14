---
name: serena-memories
description: "Maintains the Serena memories of a project: reference integrity, detection of stale memories, pruning and renaming. Use when \"mémoires serena\", \"serena memories\", \"nettoyer les mémoires\", \"mémoires périmées\", \"clean up the memories\", \"stale memories\", \"/serena-memories\"."
allowed-tools: Bash, Read, Edit, Glob, Grep, AskUserQuestion, mcp__serena__list_memories, mcp__serena__read_memory, mcp__serena__write_memory, mcp__serena__delete_memory, mcp__serena__rename_memory, mcp__serena__edit_memory
---

# Serena memory maintenance

**Language**: write everything this skill produces for the user (findings, messages, questions) in the user's language.

## Goal

A wrong memory is worse than a missing one: it is loaded with authority and
discourages the agent from checking. This skill handles the aging of the set of memories.

## Run it when

- after a refactoring that moves packages, renames symbols or changes a flow
- after a toolchain change: language version, package manager,
  test commands
- when a memory caused a mistake in a session
- periodically on an active project, the drift sets in without warning

## Reference integrity

```bash
serena memories check
```

Read only, always exits with 0, so read the output rather than the return code.
By default it only reports broken `mem:` references. For a wider pass:

```bash
serena memories check --include-unmarked --fuzzy-matching
```

Bare occurrences of an existing memory name can be prefixed
automatically, but the operation is heuristic and changes the files. Always
preview:

```bash
serena memories auto-prefix-references --dry-run
```

A prose word that matches a memory name will be turned into a reference. Read
the preview again before applying, never apply blindly.

## Detecting stale memories

`check` only validates the links between memories, never the agreement between a memory and the
code. This part is manual and that is where the value lies.

For each memory, compare its claims with the repo:

```bash
serena memories list
serena memories read <name>
```

Three questions per memory:

1. Do the paths, package names and symbol names it cites still exist?
   Check with `find_symbol` or `get_symbols_overview`, not from memory.
2. Do the commands it gives work as is? Run them.
3. Does the invariant it states still hold, or has a change made it wrong?

A useful hint for prioritizing: compare the date of the memory with the activity of the code it
describes.

```bash
ls -lT .serena/memories/          # macOS; on Linux: ls -l --full-time
git log -1 --format=%ci -- <path described by the memory>
```

A memory older than the last refactoring of its area is suspect, without being
wrong for all that.

## Fix

- **Partly wrong memory**: fix it in place rather than rewriting it entirely,
  with `edit_memory` or by editing it directly in `.serena/memories/`.
- **Entirely outdated memory**: delete it. A memory kept "just in case"
  ends up being believed.
- **Renaming**: use `serena memories rename` or `mcp__serena__rename_memory`,
  which updates all the references. A `mv` breaks the graph silently.

After any deletion or renaming, run `serena memories check` again: that is where the
orphan references show up.

## What is not added here

The bar for adding is the same as at onboarding: only stable and
non-obvious conventions, whose rediscovery would be expensive. A note on a task in progress, a fact
readable in one command or a rewording of `CLAUDE.md` have no place here. See
`/serena-onboard` for the details of the criterion.

## Improvement

This skill improves with use: every correction from the user, failing command or trap met is fixed here, at the step concerned, in one short line with its reason.
