---
name: autonomous
description: Says what Claude is missing (permissions, secrets, connections, decisions) to finish the current goal without going back to the user, proposes to clear each blocker at once, then records the permissions granted. Use when "/autonomous", "que te manque-t-il pour continuer seul", "de quoi as-tu besoin pour avancer en autonomie", "qu'est-ce qui te bloque", "what do you need to go on alone", "what do you need to move forward on your own", "what is blocking you".
---

# Skill: autonomous

**Triggers**: `/autonomous`, « que te manque-t-il comme autorisation », « de quoi as-tu besoin pour continuer seul », « qu'est-ce qui va te bloquer », "what permission are you missing", "what do you need to go on alone", "what is going to block you"

**Description**: Lists, for the current goal, each upcoming action that will need the user, classifies it, and has them clear at once what can be cleared.

**Language**: write everything this skill produces for the user (table, questions, final line) in the user's language. The templates below are in English: translate them when the user speaks another language.

---

## Instructions

### 1. The goal and the sequence of actions

- The current goal of the conversation (or the one given as argument). Without a clear goal, ask for it through `AskUserQuestion`.
- Read the real state, not the memory: plan and `tasks.md` (open boxes), subagent ledger if it exists (for example `.superpowers/sdd/*/progress.md`), recent `git log`, running agents (`ListAgents`), what the session already asked for and got.
- Walk through the sequence of actions up to the complete goal, step by step, and for each one note what it touches: local files, commits, network (downloads), cloud (read, plan, write), GitHub, secrets, costs (LLM, cloud), published texts, messages sent.

### 2. Check each action against the rules

Sources to read again at each use (they change): the user `CLAUDE.md` (`~/.claude/CLAUDE.md`), the `CLAUDE.md` of the project and of its parents, the project memory, the decisions written in the ledger, the instructions given in the conversation, and the safety rules of the harness (actions always forbidden or always to confirm).

Put each action in one single category:

| Category | Example | What to do with it |
|---|---|---|
| Already allowed | explicit instruction of the session, "without asking" rule of a CLAUDE.md | nothing, cite it with its source |
| Permanent permission possible | downloads of versions already pinned, LLM budget up to a threshold, local commits | propose it, with its exact scope |
| Action only the user can do | secret to set, `aws sso login`, MFA, approval in a third-party tool | say what to do, where, the command with `! ` in front |
| Always to confirm | push, PR, merge, cloud `apply`, deletion, message sent, publication, spending above threshold | keep it, say when it will come up |
| Design decision | a design risk that needs a trade-off | ask it now if possible, otherwise say at which step |

Never propose a permanent permission for an action that the safety rules or a CLAUDE.md keep for a case-by-case confirmation: put it in "Always to confirm".

A verification step still to come (dry run, trial, acceptance test) can bring up design decisions: flag it as « Possible decision at <step> », with the likely topics, rather than promise a pass with no question. A dry run often reveals trade-offs that the table did not announce.

Also plan for time-related blockers: token or session that expires during a long piece of work (SSO, OAuth, monthly budget), machine that goes to sleep. For each one, say when it may fail and what happens then. Several parallel processes that share a token to refresh (AWS SSO for example) can break it by all refreshing it at the same time: plan one single process that refreshes it at a short interval (keepalive) before starting the streams. A tool session opened by the user (device code, OAuth) for a step that comes after a long piece of work often expires before: test it just before the step, and ask for the reconnection as soon as the long work nears its end rather than at the moment of failure.

Also plan for the failure of mandatory tools (code editing MCP server such as Serena, emulator, simulator): check with a real call that they answer before announcing « I can go on alone up to… », and propose a local repair permission (tool update, restart, cache). An MCP server does not restart on its own: after an update or a stop, only the user can reconnect it (`/mcp`), so never kill its process to "restart" it and put the reconnection in "Action only the user can do".

An upload to a store (TestFlight, Play Console) can be refused because of an expired account agreement, that only the user can accept: check it before the long build when possible (for example an `altool --list-apps` or a call to the App Store Connect API), otherwise announce it as a possible blocker in "Action only the user can do". The real error (`REQUIRED_AGREEMENTS_MISSING_OR_EXPIRED`) can be hidden by a first misleading message such as « Unable to find Apple ID ».

### 3. The output

One intro sentence (the goal, the state read). Then one single table:

| Upcoming step | What would block | Category | What is needed |
|---|---|---|---|

Then one line: « With what is already granted, I can go on alone up to <step> ».

### 4. Clear the blockers

- One `AskUserQuestion` question per possible permanent permission (at most 4 per call, recommended option first), each with its exact scope (what, how far, until when).
- For the user's actions: the command or the file, ready to copy.
- Record each permission granted where the next steps will read it again: the plan ledger if it exists (`Ruling (user <date>): ...`), otherwise the project memory. Never in a CLAUDE.md without an explicit request.
- Write there only the rule and its scope: never the value of a secret, a token or an identifier.
- End with what is still to confirm case by case, and at which step.

### 5. Do not

- Do not ask for what is already granted, nor ask again a question already decided in the conversation or the ledger.
- Do not widen a permission beyond what the user said.
- Never read nor show a secret to check that it is set: check only that the key is present.

## Improvement

This skill improves with use, without the user asking: as soon as a blocker comes up that it had not foreseen, or the user corrects a classification, fix this page at the step it concerns (short rule, with its reason) and say so in one line: « Skill `/autonomous` updated: ... ». No one-off fact of the session and no secret.
