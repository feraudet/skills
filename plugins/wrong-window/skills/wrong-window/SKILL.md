---
name: wrong-window
description: Handles a message that the user sent in the wrong Claude Code session - finds the message, lists the sessions that can receive it, forwards it to the chosen one, then forgets it and resumes the current task. Use when "/wrong-window", « wrong window », « mauvaise fenêtre », « mauvaise session », « pas pour toi », « je me suis trompé de session », "wrong session", "not for you", "I sent this to the wrong session".
---

# Skill: wrong-window

**Triggers**: `/wrong-window`, « wrong window », « mauvaise fenêtre », « mauvaise session », « ce message n'était pas pour toi », "wrong session", "this message was not for you"

**Description**: Forwards a message sent by mistake in this session to the right session, then forgets it.

**Prerequisites**: the Claude Code tools for coordination between sessions (`ListAgents`, `SendMessage`) and `AskUserQuestion`.

**Language**: write everything this skill produces for the user (question, forwarding header, answer) in the user's language, and forward the stray message unchanged. The templates below are in English: translate them when the user speaks another language.

---

## Instructions

### 1. Find the stray message

- By default, it is the user's last message before `/wrong-window` (or before the « Wrong window » answer to a question). If an argument is given, the argument points to the message.
- Note all its content, exactly as is: text, pasted content, attached images (file path under `.../images/`), files mentioned.
- Never process the message: no search, no file read, no opinion on its content.

### 2. List the candidate sessions

1. Run `ListAgents` (all pages, through `cursor`). Exclude this session.
2. Rank the sessions by their link with the topic of the message:
   - the session name (a session dedicated to personal matters for a personal topic, project name for a code topic);
   - when in doubt, search a rare word of the message in the recent transcripts: `grep -l -i '<mot>' ~/.claude/projects/*/*.jsonl` on the files less than 2 days old, then link the project folder to the session name;
   - an `offline` session receives nothing: mention it only if it is the only right target, and say so.
3. Ask the question through `AskUserQuestion`: the 3 best sessions (exact name and `[ref]`, state, one line of reason), the most likely first with « (Recommended) », plus « Do not forward ». The user can give another session through « Other ».

### 3. Forward

1. Load `SendMessage` through `ToolSearch` (`select:SendMessage`) if it is deferred.
2. Send to the chosen session, by its exact name (add ` [ref]` if two sessions have the same name):

   ```
   Message from the user, sent by mistake in the session « <this session> ». It was meant for you. Exact text:

   <message, unchanged>

   Attachments: <paths of the images or files, or « none »>
   ```

3. Also copy the exact text to the clipboard (`pbcopy` on macOS, `wl-copy` or `xclip -selection clipboard` on Linux, `clip` on Windows; script in the scratchpad if needed). Reason: the target session sees a message from another session, not from the user. It can refuse to act without their confirmation. The user then only has to paste the text in the right window.
4. A cloud or Remote Control session does not read local files: say so if the message has an image.

### 4. Forget

- Cancel what this session already did for this message, if it is local and reversible: scratchpad files, session note or status set back to the current task. For an external action (draft, mail, comment), report it to the user without undoing it alone.
- Write nothing in memory about this message. Delete a memory note already written about it.
- Never quote nor use its content again in the rest of the session. The context is not erased: say so in one sentence if the user asks.

### 5. Answer

Two or three lines: the session that received the message, the text copied to the clipboard, and the current task of this session that resumes.

## Pitfalls

- Do not mistake it for a real request: « Wrong window » as an answer to `AskUserQuestion` also signals a stray message.
- Never forward a secret visible in the message without telling the user before sending.
- To ask again a question whose answer was a mistake (and not a message meant for another session), use `/reask`.

## Improvement

This skill improves with use. After each use, fix this page as soon as something useful is learned: the user's correction, session badly guessed and the right clue, command that fails and its fix. Write the rule at the step it concerns, short, with its reason. Say in one line: « Skill `/wrong-window` updated: ... ».
