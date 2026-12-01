---
name: i18n-guidelines
description: Language rules for Career Compass so every user-facing question, file and report works in any language while internal instructions and data keys stay in English. Use at the start of any Career Compass phase and whenever writing user-facing text.
---

# Multilingual rules

Career Compass is written in English but speaks the user's language.

## Detect the language

In order of priority:
1. `--lang <code>` argument, or an explicit request ("answer in Portuguese").
2. `lang` in `~/.career-compass/state.json`.
3. The language of the user's current messages.
4. The dominant language of the user's prompts in Claude Code memory.

Store it as an ISO 639-1 code (`it`, `pt`, `ja`, `ar`...), with a region if relevant (`pt-BR`, `zh-TW`). If signals conflict, ask once.

## What is in the user's language

- Every message, question, option and summary in the conversation.
- KB files, quiz files, `report.md`.
- In `skills-map.json`: every `label`, `evidence`, `rationale`, `title`, `why`, `actions`, summary text, and the whole `labels` object.

## What stays in English

- Skill, agent and command instructions (this plugin's files).
- JSON keys, ids (`sql`, `negotiation`) and enum values (`automate`, `double_down`, `daily`).
- File and folder names.

## Writing well in the user's language

- Write natively, not as a translation: idioms, register and examples from their culture and market.
- Keep the professional vocabulary the user uses, including English terms that are normal in their field (many fields say "deploy", "brief", "due diligence" in English).
- Respect formality conventions (for example tu/vous, du/Sie, tú/usted): mirror the user; default to the polite form in languages where that is the norm for professional contexts.
- Dates, numbers and percentages in local format in prose; ISO dates in data.
- Right-to-left languages (ar, he, fa, ur): set `meta.dir` to `rtl`.
- If the user switches language mid-way, follow them and update `state.json`.

## Web research

Search in English and, when useful, in the user's language for local labour market sources. Summaries are always written in the user's language.
