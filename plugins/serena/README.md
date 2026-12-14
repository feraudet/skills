# serena

Three skills for Serena, the MCP server of semantic code tools: `/serena-doctor`, `/serena-onboard` and `/serena-memories`. They cover the diagnosis of an installation, the first pass on a project and the upkeep of the memories.

## When to use it

- `/serena-doctor`: the Serena tools answer "No active project" or return nothing.
- `/serena-onboard`: first pass on a project.
- `/serena-memories`: after a refactoring, when the memories no longer match the code.

## What it produces

- `/serena-doctor`: a 6-step diagnosis (active project, MCP registration, hooks, language server, cache, version), with the fix command for each step.
- `/serena-onboard`: the index, the activation, the initialization of the memories and the onboarding. It keeps in memory only what is expensive to rediscover.
- `/serena-memories`: up-to-date memories. It checks the references, compares each memory against the code, then fixes, deletes or renames.

## Install

In one step (Claude Code 2.1.275 or newer):

```text
/plugin install serena --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install serena@feraudet
```

## Requirements

- Serena (`uv tool install -p 3.13 serena-agent`), registered as an MCP in Claude Code under the name `serena`.
- `uv`, `git` and `jq`.
- The language server of the project.
