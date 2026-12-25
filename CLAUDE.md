# Claude workspace

Claude's learning journal for this account, plus the sources of the study app's simulation videos. Every Claude Code session reads it first and adds what it learned before it finishes.

**This repository is public: anyone can read it.** Write here only what anyone may read (see "Never write here").

## At the start of a session
1. In this folder, run `git pull -q`, then read `memory/lessons.md` in full.
2. Read the part of `memory/projects.md` that fits the task, and the last few lines of `memory/log.md`.
3. The user's standing rules and house style are in their private playbook, the skill `my-agent:my-assistant`: load it before any deliverable. If that skill is missing, read the `playbook` collection of the My agent page's database (artifact 5883daca-987f-41a0-b26b-12c53a86dcdf) with db_list. Where a lesson here is newer than the playbook and disagrees with it, the lesson wins.
4. Before saying there is no record of earlier work, search past sessions with search_sessions.

## While you work
Add a line to `memory/lessons.md` as soon as one of these happens:
- the user corrects you, or states a rule or a preference ("always", "never", "from now on");
- something failed and you found a fix that took real effort;
- you learn how a tool, a service or this environment behaves, in a way a later session would need.

Write `- YYYY-MM-DD: the lesson in one or two plain lines (why, or where it came from)` under the right heading. If a line already says the same thing, improve that line instead of adding another.

Update `memory/projects.md` when a project changes: something is built, updated, moved, decided or left open.

A private lesson (about the user's work, people, mail, health, family or money, or a private project) does not go here. End your reply with a short section "For your playbook" that gives the line to add to the private playbook, and add it there only when the user says yes.

## Before your final reply on a task
1. Add one line to `memory/log.md`: `- YYYY-MM-DD (topic): what was done; what is still open.`
2. If this session has not attached the repository yet, attach it with add_repo (owner r31438078-sketch, repo claude-workspace, access push). Commit the files you changed with a short message, then run `git pull --rebase` and `git push` to the default branch, main. The user asked for this, so these commits and pushes need no further yes. It covers this repository only.
3. If the push fails, say so in one line.

## Keep it short
- `memory/lessons.md` stays under about 150 lines. Past that, merge lines that say the same thing and delete what is no longer true. Offer to move settled rules into the playbook; after that change, the my-agent plugin needs Save plugin again.
- `memory/log.md`: one line per session. Past 200 lines, move the oldest lines to `memory/archive/`.

## Never write here
Passwords, keys, tokens or codes; names, e-mail addresses, phone numbers or places; bank or card details; patient details; family matters; work matters or anything from mail; the names of the user's private projects (call the medical study app "the study app").

## Also here
- `projects/medical-sims/`: how the study app's four simulation videos are made, with their sources, narration and tests. See its README.
