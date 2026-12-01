# Career Compass

**Know which of your skills AI will automate, amplify or leave to you, and what to focus on next.**

Career Compass is a [Claude Code](https://code.claude.com) plugin. It reads what Claude Code already remembers about your work, builds a small personal knowledge base, interviews you with an adaptive quiz, and produces a Markdown report plus a visual page with your skills map, an AI exposure matrix and a 6/12/36-month roadmap.

- **Any profession.** Lawyers, nurses, marketers, engineers, teachers, founders.
- **Any language.** It talks, asks and writes the report in your language (RTL included). Plugin internals are in English.
- **Private by design.** Your data stays in `~/.career-compass/` on your machine. Nothing is read without your consent. Web research is optional and never includes personal details.

| | |
|---|---|
| ![Report (Italian)](docs/preview-it.png) | ![Report (Arabic, dark)](docs/preview-ar-dark.png) |

## Install

In Claude Code:

```
/plugin marketplace add <owner>/career-compass
/plugin install career-compass@career-compass
```

Replace `<owner>` with the GitHub account that hosts the repository.

## Use

```
/career-compass:compass
```

Run it again to continue: it remembers where you stopped. Or call a phase directly:

| Command | What happens | Time |
|---|---|---|
| `/career-compass:compass init` | Builds your knowledge base from Claude Code memory | 2 to 5 min |
| `/career-compass:compass quiz` | Adaptive interview, one question at a time (`--deep` for the long version) | 10 or 25 min |
| `/career-compass:compass analyze` | Skills map, AI impact analysis (`--web` for cited web research), roadmap | 3 to 8 min |
| `/career-compass:compass report` | Writes `report.md` and `report.html` | 1 to 2 min |
| `/career-compass:compass status` | Shows progress and past assessments | instant |
| `/career-compass:compass reset` | Deletes the current assessment or everything, after confirmation | instant |

Options: `--lang <code>` forces a language, `--deep` runs the long quiz, `--web` enables web research.

## How it works

```
 Claude Code memory        knowledge base          quiz               analysis              report
 CLAUDE.md, auto memory -> profile, work log,  -> validate, fill -> skills map, AI    -> report.md
 sessions*, git*, CV*      tools, gaps            gaps, scenarios    exposure, roadmap     report.html
                                                  goals
 * only with your consent
```

| Component | Type | Role |
|---|---|---|
| `kb-bootstrap` | skill | Consent, inventory of memory sources, session digest, hands off to the miner |
| `memory-miner` | agent | Writes the evidence-based knowledge base |
| `career-quiz` | skill | The interview (runs in the main conversation so it can talk to you) |
| `skill-mapper` | agent | Calibrated skills map with levels, evidence and confidence |
| `ai-impact-analyst` | agent | Automate / augment / human core per skill, optional web research |
| `strategist` | agent | Targets, roadmap, what to stop doing |
| `report-builder` | agent | Markdown report and visual page |
| `skill-taxonomy`, `ai-exposure-framework`, `i18n-guidelines`, `report-visual` | skills | Shared knowledge and the data contract |

### The four quadrants

| | Low AI exposure | High AI exposure |
|---|---|---|
| **Strong today** | **Double down**: your moat | **Amplify**: direct and verify AI, move up |
| **Weak today** | **Develop**: valuable and human, invest | **Delegate**: let AI do it, keep a checklist |

## Your data

```
~/.career-compass/
├── state.json            progress, language, consents
├── kb/                   your knowledge base (plain Markdown, edit freely)
├── quiz/                 quiz logs, resumable
├── assessments/<date>/   skills-map.json, report.md, report.html
└── cache/                temporary digests (deleted by default)
```

Session history is read only with explicit consent: only the prompts you typed, truncated, with emails, keys, tokens, URLs and long numbers redacted. Repeat the assessment in six months and the report shows what changed.

## Try the visual report without running anything

Open `examples/marketing-manager-it.html` or `examples/icu-nurse-ar.html` in a browser. Both are fictional profiles. To re-render:

```bash
python3 skills/report-visual/scripts/render.py --data examples/marketing-manager-it.json --out /tmp/report.html
```

## Requirements

- Claude Code with plugin support
- Python 3.9+ for the helper scripts (standard library only). Without Python, the skills fall back to Claude's own file tools.

## Limits

Claude Code memory shows only part of a career: if you use it mostly for one kind of work, the quiz is where the rest comes in. AI exposure estimates are reasoned judgments with stated confidence, not forecasts. This is a tool for reflection, not career advice.

## Contributing

Issues and pull requests are welcome, especially: translations of this README, sector-specific examples, better exposure heuristics, and accessibility improvements to the report page. Keep plugin instructions in English and user-facing output localized.

## License

[MIT](LICENSE)
