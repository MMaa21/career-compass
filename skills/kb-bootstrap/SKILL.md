---
name: kb-bootstrap
description: Build the user's first personal knowledge base of their work from Claude Code memory (CLAUDE.md files, auto memory, optionally session history, CV and git log). Use when starting Career Compass, when the user runs /compass init, or asks to rebuild or refresh their career knowledge base.
---

# Knowledge base bootstrap

Goal: turn what Claude Code already knows about the user into a small, evidence-based, editable knowledge base (KB) at `~/.career-compass/kb/`. Everything else in Career Compass depends on its quality, so prefer fewer, well-supported facts over many guesses.

Follow `career-compass:i18n-guidelines` for every user-facing word.

## Step 0: home and state

- Home: `~/.career-compass/` (create it with mode 700). Subfolders: `kb/`, `quiz/`, `assessments/`, `cache/`.
- If `state.json` exists and `phase` is past `none`, tell the user a KB already exists and ask: refresh (merge new evidence, keep user edits) or rebuild from scratch. Default: refresh.
- Detect the user's language (see i18n guidelines) and write it to `state.json`.

## Step 1: consent, in plain words

Explain in two or three sentences what will be read and that nothing leaves the machine. Then ask, with one multi-select question, which sources to use:

| Source | Default | Notes |
|---|---|---|
| Memory files (`~/.claude/CLAUDE.md`, project `CLAUDE.md` / `CLAUDE.local.md`, auto memory folders) | on | Small, high signal. |
| Session history (`~/.claude/projects/*/*.jsonl`) | off, recommended | Only the user's own prompts are read, truncated, with secrets redacted. Richest view of real work. |
| Git history of the projects found | off | Only commit subjects and dates authored by the user. |
| Extra documents (CV, LinkedIn export, notes) | off | Ask for paths after the question. |

Store the answers in `state.json` under `consents`. Never read a source without consent.

## Step 2: inventory

Run, from this skill's base directory:

```bash
python3 scripts/scan_sources.py --out ~/.career-compass/cache/inventory.json
```

It respects `CLAUDE_CONFIG_DIR`. It lists memory files, projects (with real paths taken from session metadata), session counts, date ranges and sizes. It reads no prompt content. If Python 3 is missing, do the same inventory with Glob and Read.

Tell the user in one line what was found (for example: "12 projects, 340 sessions from March to November, 5 memory files").

## Step 3: session digest (only with consent)

```bash
python3 scripts/extract_sessions.py --out ~/.career-compass/cache/session-digest.md
```

Useful flags: `--since YYYY-MM-DD`, `--max-per-project 60`, `--max-chars 300`, `--max-total-chars 200000`, `--exclude-project <substring>` (repeatable; ask the user whether any project is private or unrelated to work, such as a personal one, and exclude it).

The digest keeps only prompts the user typed, drops tool output and system text, redacts emails, tokens, keys and long numbers, and samples evenly across time.

## Step 4: git (only with consent)

For each project path in the inventory that exists and is a git repository, collect up to 200 commit subjects authored by the user:

```bash
git -C <path> log --author="$(git -C <path> config user.email)" --since=<date> --pretty=format:'%ad %s' --date=short -n 200
```

Write them to `~/.career-compass/cache/git-<project-name>.txt`.

## Step 5: mine

Delegate to the `memory-miner` agent. Pass: the home path, the user's language, the list of consented sources, and the paths of the inventory, digest, git files and extra documents.

The miner writes:

| File | Content |
|---|---|
| `kb/profile.md` | Role(s), seniority signals, sector, how they work |
| `kb/work-log.md` | Projects and recurring tasks, each with evidence and dates |
| `kb/tools.md` | Tools, languages, platforms, with frequency |
| `kb/gaps.md` | What the sources cannot tell (the quiz starts from here) |
| `kb/sources.md` | What was read, when, with which consents |

## Step 6: review with the user

Show a short summary in the user's language: who the KB thinks they are (3 lines), top 5 recurring activities, and the 3 most important gaps. Ask one question: "Is anything clearly wrong?" Apply corrections directly to the KB files, marking them `[user]`.

Remind the user that the KB is plain Markdown they can edit at any time.

## Step 7: clean up and hand off

- Ask whether to keep the session digest in `cache/` for future refreshes, or delete it. Default: delete.
- Set `phase` to `kb_ready` and `kb_updated` to today in `state.json`.
- Propose the next step: the quiz (`/compass quiz`).

## Notes

- Claude Code memory is a **partial** view of a career. People who use it mostly for coding will look like coders even if coding is 20% of their job. The miner must flag this in `gaps.md`, and the quiz must correct it.
- Do not infer sensitive traits (health, religion, politics, family) even if they appear in memory. Skip them.
