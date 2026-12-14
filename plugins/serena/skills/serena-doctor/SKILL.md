---
name: serena-doctor
description: "Diagnoses a Serena installation: MCP registration, hooks, language server, active project, cache. Use when \"serena ne marche pas\", \"diagnostic serena\", \"serena doctor\", \"no active project\", \"serena doesn't work\", \"serena is broken\", \"diagnose serena\", \"/serena-doctor\"."
allowed-tools: Bash, Read, Grep, Glob, mcp__serena__get_current_config, mcp__serena__activate_project, mcp__serena__get_symbols_overview
---

# Serena diagnosis

**Language**: write everything this skill produces for the user (diagnosis, messages, questions) in the user's language.

## Goal

Find the cause when the Serena tools do not answer, answer empty, or when
the agent falls back on `grep` and reading whole files. The symptoms look alike
and the causes sit at different layers: go through them in order.

## 1. Active project

Symptom: every symbolic tool answers "No active project" and lists the known projects.
It is the most frequent failure and it has nothing to do with the language configuration.

```
mcp__serena__get_current_config
```

Activation does not survive a Claude Code restart. Lasting fix: make
the MCP registration carry `--project-from-cwd`, see the next step. Immediate
workaround: `mcp__serena__activate_project`.

## 2. MCP registration

```bash
claude mcp get serena
```

Expected:

```
serena start-mcp-server --context=claude-code --project-from-cwd
```

Two deviations to fix:

- **`--project-from-cwd` missing**: the project never activates by itself. The flag
  walks up from the launch directory to the first `.serena/project.yml` or
  `.git`.
- **`--context ide-assistant`**: deprecated, redirected to `claude-code` with a
  warning. Other contexts (`desktop-app`) also expose file and shell
  tools that Claude Code already provides.

Fix, which produces exactly the right command:

```bash
claude mcp remove serena -s user
serena setup claude-code
```

A registration as `uvx --from git+...` works but does not put the `serena` CLI on
the PATH, which removes `serena memories check` and `serena project index`. Prefer
`uv tool install -p 3.13 serena-agent`.

## 3. Hooks

```bash
jq '.hooks | keys' ~/.claude/settings.json
grep -c serena-hooks ~/.claude/settings.json
```

Four hooks exist upstream: `activate` (SessionStart), `remind` (PreToolUse),
`auto-approve` (PreToolUse on `mcp__serena__*`), `cleanup` (SessionEnd). `remind` is
the one that handles drift in a long session, when the agent gradually forgets
to use the symbolic tools.

Check that a hook really fires, without waiting: the counters are written
per session under `~/.serena/hook_data/<session_id>/`. Note the timestamp, make a tool
call, note it again. If it does not move, the hook is not loaded.

Test a hook command on its own, with the real stdin payload:

```bash
echo '{"session_id":"t","cwd":"'$PWD'"}' | serena-hooks activate --client=claude-code
```

Remember to delete afterwards the test directory created under `~/.serena/hook_data/`.

## 4. Language server

```bash
serena project health-check
```

A single language server that does not start blocks all the symbolic tools of the
project, even for the other languages. Look for the cause in the check log
(`.serena/logs/health-checks/`, lines `_read_ls_process_stderr`). Known case:
"This build of intellij-server has expired" (JetBrains Kotlin server, time-limited
build). Remedy: `uv tool upgrade serena-agent` (step 6), then `/mcp reconnect serena`,
because the MCP server already started keeps the old build.

Then check the project declaration:

```bash
grep -A3 '^language_servers:' .serena/project.yml
```

The language must be listed, and its binary must be executable and on the PATH (`gopls`,
`rust-analyzer`, `pyright`, depending on the case). A declared language whose binary is missing gives
a project that activates without ever indexing anything.

On a monorepo, also check `ls_workspace_folders`: restricted to the useful sub-projects,
it avoids indexing the whole repo.

## 5. Cache and index

```bash
ls -la .serena/cache/*/
```

A missing or empty cache after activation is the sign that indexing never happened.

```bash
serena project index
```

After a large refactoring, a stale cache brings back symbols that no longer exist. Delete
it and reindex.

## 6. Version

```bash
serena --version
curl -s https://pypi.org/pypi/serena-agent/json | python3 -c "import sys,json;print(json.load(sys.stdin)['info']['version'])"
```

Update: `uv tool upgrade serena-agent`.

## Scope

This skill diagnoses, it does not judge the quality of the memories. For the gap between a memory
and the code, see `/serena-memories`. For a project never initialized, `/serena-onboard`.

## Improvement

This skill improves with use: every correction from the user, failing command or trap met is fixed here, at the step concerned, in one short line with its reason.
