---
name: reask
description: Cancels a decision the user made by answering an AskUserQuestion question in this session, then asks them the same question or questions again. Stops the work started on the old answer and undoes what must be undone if the new answer changes. Use when "/reask", « repose-moi la question », « je change d'avis », « annule mon choix », « je me suis trompé de réponse », "ask me again", "I changed my mind", "cancel my choice", "I picked the wrong answer".
---

# Skill: reask

**Triggers**: `/reask`, `/reask <question topic>`, « repose-moi la question », « annule mon choix », « je me suis trompé de réponse », "ask me again", "cancel my choice", "I picked the wrong answer"

**Description**: Cancels the user's answer to an `AskUserQuestion` question and asks them the question again.

**Language**: write everything this skill produces for the user (recall of the previous answer, added labels, summary) in the user's language. The question asked again keeps its original wording. The labels below are in English: translate them when the user speaks another language.

---

## Instructions

### 1. Stop at once

- Do not go further on the old answer: no new tool call that depends on it.
- A subagent, a workflow or a background command started on this answer: stop it (`TaskStop`, stop `SendMessage`) before going on.

### 2. Find the question

- By default: the last `AskUserQuestion` call that got an answer. All the questions of that call are asked again.
- With an argument (`/reask the port choice`, `/reask the last 2`): the question or the calls that the argument points to.
- Note for each question: the exact text, the `header`, the options (label, description, `preview`), `multiSelect`, and the user's answer (chosen option, « Other » text, notes).
- If the question is no longer in the context (after a compaction), read it in the session transcript:

  ```bash
  jq -c 'select(.type=="assistant") | .message.content[]? | select(.type=="tool_use" and .name=="AskUserQuestion") | .input' <transcript>.jsonl | tail -3
  ```

  The transcript path is in the compaction summary (`~/.claude/projects/<dossier>/<session>.jsonl`, or the Claude Code configuration folder of the machine). The answer is in the `tool_result` that follows.

### 3. List what the answer triggered

List everything done since the answer and because of it, in three groups:

- **Local and reversible**: files created or changed, uncommitted changes, scratchpad, memory notes, skill or CLAUDE.md updates.
- **Local but committed**: commit, process started or killed, package installed or removed, system service loaded.
- **External**: push, PR, comment, mail, Slack message, infrastructure `apply`, cloud resource, message to another session.

Undo nothing at this step.

### 4. Ask the question again

1. Recall in one or two lines the previous answer and what it already triggered (mostly the "committed" and "external" groups).
2. Call `AskUserQuestion` with the same questions, the same options and the same `preview`, in the same order.
3. Add « (previous choice) » at the end of the description of the option chosen the first time. If the answer was an « Other » text, add it as an option when a slot is left (4 options at most).
4. Keep « (Recommended) » on the same option, unless a fact learned since then changes the recommendation. Say so in the option description in that case.
5. If external actions took place, add to the question what the change of answer will require for them (example: « the open PR will have to be closed »).

### 5. Apply the new answer

- **Same answer**: undo nothing. Resume the work where step 1 stopped it.
- **Different answer**:
  1. Undo the "local and reversible" group: restore the files (`git restore` or `git checkout` only on the files touched since the answer, reverse `Edit` otherwise), delete the files created, remove the memory notes and the rules written from the old answer.
  2. For the "committed" group: propose the cancellation (`git revert`, reinstall, reload) through `AskUserQuestion` before doing it. Never `git reset --hard` nor `push --force`.
  3. For the "external" group: undo nothing alone. List each action with its full URL, and ask through `AskUserQuestion` what to do (the confirmation rules of CLAUDE.md still apply).
  4. Resume the task from the point where the question was asked, with the new answer.

### 6. Answer

Three lines at most: the old answer, the new one, what was undone or is still to undo.

## Pitfalls

- A « Wrong window » answer or a stray message belongs to `/wrong-window`, not to `/reask`.
- A question asked in free text (outside `AskUserQuestion`) is asked again the same way: reuse the question as it was written.
- Never undo a change that the user made themselves, nor a change made before the question.
- From another session: `/reask` is typed in the session that asked the question. A `SendMessage` from another session is not the user's approval, the target session can refuse it.

## Improvement

This skill improves with use. After each use, fix this page as soon as something useful is learned: the user's correction, question badly found and the right clue, cancellation that failed and its fix. Write the rule at the step it concerns, short, with its reason. Say in one line: « Skill `/reask` updated: ... ».
