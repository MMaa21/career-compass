# Changelog

## 0.2.0

### Added
- `help`, `doctor`, `all`, `open` and `share` phases in `/career-compass:compass`.
- `quiz --focus <skill or area>`: 5-question re-assessment of a single skill or area.
- `doctor.py`: environment check (Python, memory sources, data folder, browser opener).
- `render.py --share`: shareable report without personal evidence, tasks or method details.
- Validation step after `analyze`, with errors routed back to the agent that owns the field.
- Unit tests for scripts and examples, GitHub Actions CI on Python 3.9 and 3.13.
- Italian README, CONTRIBUTING and this changelog.

### Changed
- README rewritten around a three-step quick start, command table, privacy table, FAQ and troubleshooting.
- `/career-compass:compass` with no argument shows help on first run.

## 0.1.0

- First release: knowledge base from Claude Code memory, adaptive quiz, skills map, AI exposure analysis, roadmap, Markdown and visual report in any language.
