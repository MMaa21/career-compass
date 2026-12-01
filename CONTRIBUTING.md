# Contributing to Career Compass

Thanks for helping. Contributions of every size are welcome.

## Good first contributions

- **Translations** of the README (`README.<lang>.md`).
- **Example profiles** in `examples/` for other professions and languages (fictional people only).
- **Exposure heuristics** for specific sectors in `skills/ai-exposure-framework/SKILL.md`.
- **Quiz questions** patterns in `skills/career-quiz/SKILL.md` and `skills/skill-taxonomy/SKILL.md`.
- **Accessibility and layout** of `skills/report-visual/template.html`.

## Ground rules

1. **English inside the plugin, user's language outside.** Skill, agent and command instructions are in English. Everything the user reads is generated in their language. Never hardcode user-facing strings in the HTML: add a key to `labels` (see `skills/report-visual/schema.md`), with an English fallback in the template.
2. **Privacy first.** Scripts read metadata or the user's own prompts only, redact secrets, and write only to `~/.career-compass/`. No network calls from scripts. No telemetry.
3. **Standard library only** for Python scripts, compatible with Python 3.9.
4. **No external assets** in the report page: it must work offline and when emailed.
5. **Fictional data** in examples and tests. Never commit real memory, transcripts or reports.

## Workflow

```bash
git checkout -b my-change
```

```bash
python3 -m unittest discover -s tests -v
```

```bash
claude plugin validate .
```

If you change the template or an example, re-render and open it in a browser in light and dark mode, at desktop and phone width:

```bash
python3 skills/report-visual/scripts/render.py --data examples/marketing-manager-it.json --out examples/marketing-manager-it.html
```

Then open a pull request describing what changed and why. Add a line to `CHANGELOG.md` under "Unreleased".

## Changing the data contract

`skills-map.json` is shared by four agents and the template. If you add or rename a field, update in the same pull request: `schema.md`, the agent that fills it, `render.py` validation, the template, the examples and the tests.
