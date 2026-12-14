---
name: serena-onboard
description: "Runs the first Serena pass on a project: activation, indexing, then writing the memories with a quality bar. Use when \"onboarding serena\", \"serena onboard\", \"initialiser serena\", \"mémoires serena\", \"initialize serena\", \"serena memories setup\", \"/serena-onboard\"."
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, AskUserQuestion, mcp__serena__activate_project, mcp__serena__onboarding, mcp__serena__read_memory, mcp__serena__write_memory, mcp__serena__list_memories, mcp__serena__get_symbols_overview, mcp__serena__find_symbol
---

# Serena onboarding of a project

**Language**: write everything this skill produces for the user (messages, questions, final report) in the user's language.

## Goal

Build the set of memories that Serena will load in every future session
on this project. The MCP tool `onboarding` does nothing by itself: it returns a
procedure. This skill runs it and adds what the procedure does not say, namely
what separates a useful memory from a memory that gets in the way.

## Prerequisites

Check in order, and stop at the first one that fails:

```bash
serena --version                      # CLI present?
ls .serena/project.yml                # existing Serena project?
```

If the CLI is missing: `uv tool install -p 3.13 serena-agent`.

If `.serena/project.yml` is missing, do not create it by hand. `serena project index`
creates it by itself and infers the languages. On a large repo, indexing is worth it
anyway: it fills the LSP cache and avoids the first symbolic search
paying for the full analysis.

```bash
serena project index
```

Then activate the project, otherwise every symbolic tool answers
"No active project":

```
mcp__serena__activate_project(project="<name or path>")
```

Finally, seed the conventions memory that the onboarding procedure requires reading:

```bash
serena memories initialize
```

## Procedure

1. Call `mcp__serena__onboarding`. It requires reading `mem:memory_maintenance`
   before writing anything. Really do it, this memory sets the style.
2. Explore the project sparingly. Read what is needed, not whole
   trees. `get_symbols_overview` on the pivot files is better
   than reading their content.
3. Write each memory with a `write_memory` call. **Summarizing in the conversation without
   writing does not count**, the procedure says so explicitly.
4. Validate the cross-references: `serena memories check`.

## Expected layout

`core` is the root of the graph and must reference the others with `` `mem:name` ``.
The expected memories: `core`, `tech_stack`, `suggested_commands`, `conventions`,
`task_completion`. On a project with clearly separate modules, prefer
`mem:<module>/core` rather than stacking everything in `core`.

## What makes a good memory

The criterion is **the cost of rediscovery**. A memory is justified when a future agent
would lose time, or get it wrong, without it.

To write:

- the invariants that the code does not state and whose violation breaks things silently
- the environment traps (a variable that makes a command useless, a
  binary missing from the PATH, a tool whose version differs from what the repo declares)
- the joints between modules where an implicit assumption hides
- what a review or an incident cost and that nobody wants to pay again

Not to write:

- what an `ls`, a `cat go.mod` or a `git log` gives in one command
- general knowledge of the language or the framework
- what `CLAUDE.md` or `AGENTS.md` already covers: the memory adds to it, it does not copy it
- line-by-line details, volatile by nature
- notes specific to a task in progress

The expected style is dense notes for an agent: invariants, terse bullets. No
explanatory prose, no examples unless they prevent a likely mistake.

## Writing trap

The content passed to `write_memory` goes through a JSON layer. An escape sequence
such as a `\uXXXX` is **converted into a real character** and written as is in the
file. If a memory must talk about a control byte, describe it in words
rather than writing it, or fix the file afterwards in `.serena/memories/`.

## Final checks

```bash
serena memories list
serena memories check
git check-ignore -v .serena          # confirm that the memories do not go to the repo
```

If `.serena/` is not ignored, report it: the memories are local notes, not
a project artifact, unless the team explicitly decides otherwise.

For later maintenance, see `/serena-memories`. If the language
server fails, see `/serena-doctor`.

## Improvement

This skill improves with use: every correction from the user, failing command or trap met is fixed here, at the step concerned, in one short line with its reason.
