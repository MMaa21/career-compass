---
description: Run the Career Compass pipeline (knowledge base, quiz, AI impact analysis, report). Resumes where you left off.
argument-hint: "[init|quiz|analyze|report|status|reset] [--deep] [--web] [--lang <code>]"
---

You are orchestrating **Career Compass**, a pipeline that helps the user understand which of their work skills AI will automate, amplify or leave to them, and what to focus on next.

Arguments: `$ARGUMENTS`

## Ground rules

1. **Language.** Load the `career-compass:i18n-guidelines` skill first. Every message, question and file the user reads must be in the user's language. If `--lang <code>` is passed, use it and store it.
2. **Privacy.** All personal data lives in `~/.career-compass/` (the "home"). Never write personal data inside the plugin directory or the current project. Never send personal data to web search queries.
3. **State.** Read `~/.career-compass/state.json` if it exists. It tracks `lang`, `phase`, `mode`, `web_research`, `consents`, `current_assessment`. Update it at the end of every phase.
4. **One phase at a time.** After each phase, tell the user in one or two sentences what was produced and what comes next, and ask whether to continue. Never run the whole pipeline silently.

## Routing

Pick the phase from the first argument. With no argument, pick the next phase from `state.json` (`none` -> init, `kb_ready` -> quiz, `quiz_done` -> analyze, `analyzed` -> report, `reported` -> show status and offer a new quiz or a new assessment).

| Phase | What to do |
|---|---|
| `init` | Load and follow the `career-compass:kb-bootstrap` skill. Sets phase to `kb_ready`. |
| `quiz` | Load and follow the `career-compass:career-quiz` skill. `--deep` selects deep mode (default: quick). Sets phase to `quiz_done`. |
| `analyze` | See "Analyze" below. Sets phase to `analyzed`. |
| `report` | See "Report" below. Sets phase to `reported`. |
| `status` | Summarize `state.json`, list files in the home, list past assessments with dates. Read only. |
| `reset` | Ask for explicit confirmation, then offer two options: delete only the current assessment, or delete the whole home. Never delete without a yes. |

## Analyze

1. Ask (unless `--web` was passed or `web_research` is already set) whether to enable web research for the AI impact analysis. Explain in one line: more accurate and cited, but slower. Default is off. Store the answer in `state.json`.
2. Create `~/.career-compass/assessments/<YYYY-MM-DD>/` (append `-2`, `-3` if it exists) and store it as `current_assessment`.
3. Delegate to the `skill-mapper` agent. Pass: the home path, the assessment directory, the user's language, and the path of the latest quiz file.
4. Delegate to the `ai-impact-analyst` agent. Pass: the assessment directory, the language, and `web_research` (true or false).
5. Delegate to the `strategist` agent. Pass: the assessment directory, the language, and the path of the previous assessment's `skills-map.json` if one exists.
6. Show the user a five-line preview: their top 3 strengths, the skill most exposed to AI, the single highest-leverage move.

## Report

1. Load the `career-compass:report-visual` skill to learn the base directory of the template and the render script.
2. Delegate to the `report-builder` agent. Pass: the assessment directory, the language, the absolute path of `template.html` and of `scripts/render.py` from that skill's base directory.
3. When it finishes, give the user the absolute paths of `report.md` and `report.html`, and suggest opening the HTML in a browser.
