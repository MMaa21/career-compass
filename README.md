# Career Compass

[![CI](https://github.com/MMaa21/career-compass/actions/workflows/ci.yml/badge.svg)](https://github.com/MMaa21/career-compass/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-1b64be)

**Know which of your skills AI will automate, amplify or leave to you, and what to focus on next.**

[Italiano](README.it.md)

Career Compass is a [Claude Code](https://code.claude.com) plugin. It reads what Claude Code already remembers about your work, builds a small personal knowledge base, interviews you with an adaptive quiz, and produces a Markdown report plus a visual page: your skills map, an AI exposure matrix and a 6/12/36-month roadmap.

- **Any profession.** Lawyers, nurses, marketers, engineers, teachers, founders.
- **Any language.** It talks, asks and writes the report in your language, right-to-left included.
- **Private by design.** Your data stays in `~/.career-compass/` on your machine. Nothing is read without your consent. Web research is optional and never includes personal details.

| | |
|---|---|
| ![Report (Italian)](docs/preview-it.png) | ![Report (Arabic, dark)](docs/preview-ar-dark.png) |

**See it without installing anything:** download [`examples/marketing-manager-it.html`](examples/marketing-manager-it.html) and open it in a browser (fictional profile).

## Quick start

1. **Install** (in Claude Code):

   ```
   /plugin marketplace add MMaa21/career-compass
   ```

   ```
   /plugin install career-compass@career-compass
   ```

2. **Check your setup** (optional, 5 seconds):

   ```
   /career-compass:compass doctor
   ```

3. **Run the guided path** (about 20 minutes, most of it is the quiz):

   ```
   /career-compass:compass all
   ```

You can stop at any time. Run `/career-compass:compass` again and it resumes where you left off.

## Commands

All commands start with `/career-compass:compass`.

| Command | What it does | Time |
|---|---|---|
| *(no argument)* | Continues from where you stopped; shows help the first time | |
| `help` | Short explanation and command list | instant |
| `doctor` | Checks Python, Claude Code memory, data folder, browser opener | instant |
| `all` | Guided end-to-end run: init, quiz, analyze, report, open | about 20 min |
| `init` | Builds your knowledge base from Claude Code memory | 2 to 5 min |
| `quiz` | Adaptive interview, one question at a time | 10 min |
| `quiz --deep` | Longer interview, more precise results | 25 min |
| `quiz --focus <skill>` | 5 questions on one skill or area you want to re-assess | 3 min |
| `analyze` | Skills map, AI impact, roadmap. Add `--web` for cited web research | 3 to 8 min |
| `report` | Writes `report.md` and `report.html` | 1 to 2 min |
| `open` | Opens the latest report in your browser | instant |
| `share` | Creates `report-share.html` without personal evidence, to show a manager, mentor or friend | instant |
| `status` | Progress and past assessments | instant |
| `reset` | Deletes the current assessment or everything, after confirmation | instant |

Options: `--lang <code>` forces a language (`--lang pt-BR`), `--deep`, `--web`, `--focus <skill>`.

## What you get

- **Headline and key insights**: what is changing for you, in a few lines.
- **Skills radar**: your average level per area today and the 36-month target.
- **Level vs AI exposure matrix**: every skill placed in one of four quadrants.
- **Roadmap**: 2 or 3 concrete moves at 6 months, then 12 and 36.
- **Stop doing**: what to delegate to AI or stop defending.
- **Emerging skills**: what is worth building for your profile.
- **Changes since last time**: repeat in six months and see your progress.

### The four quadrants

| | Low AI exposure | High AI exposure |
|---|---|---|
| **Strong today** | **Double down**: your moat | **Amplify**: direct and verify AI, move up |
| **Weak today** | **Develop**: valuable and human, invest | **Delegate**: let AI do it, keep a checklist |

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
| `ai-impact-analyst` | agent | Automate, augment or human core per skill, optional web research |
| `strategist` | agent | Targets, roadmap, what to stop doing |
| `report-builder` | agent | Markdown report and visual page |
| `skill-taxonomy`, `ai-exposure-framework`, `i18n-guidelines`, `report-visual` | skills | Shared knowledge and the data contract |

## Privacy

| What | Read? | How |
|---|---|---|
| `CLAUDE.md` files and auto memory | with consent (default yes) | Read as is |
| Session history | with consent (default no) | Only prompts you typed, truncated; emails, keys, tokens, URLs and long numbers redacted; you can exclude projects |
| Git history | with consent (default no) | Only your commit subjects and dates |
| CV, LinkedIn export, notes | only if you give the path | Read as is |
| Web research | opt in | Generic queries about professions and tasks, never your name, employer or clients |

Everything is written to `~/.career-compass/`:

```
~/.career-compass/
├── state.json            progress, language, consents
├── kb/                   your knowledge base (plain Markdown, edit freely)
├── quiz/                 quiz logs, resumable
├── assessments/<date>/   skills-map.json, report.md, report.html, report-share.html
└── cache/                temporary digests (deleted by default)
```

## FAQ

**I do not use Claude Code much. Does it still work?**
Yes. With little memory the quiz does more of the work: it starts from your role and sector instead of from evidence.

**I use Claude Code only for coding, but coding is a small part of my job.**
That is expected and handled: the knowledge base lists what memory cannot see, and the quiz asks about it (people, clients, meetings, decisions).

**Can I edit what it thinks about me?**
Yes. The knowledge base is plain Markdown in `~/.career-compass/kb/`. Your edits are tagged and kept on refresh. To challenge a single level, use `quiz --focus <skill>`.

**How accurate is the AI exposure estimate?**
It is a reasoned judgment with stated confidence, based on a published framework of task factors, not a forecast. With `--web` it cites recent sources.

**Can I share the report?**
Use `share`: it removes personal evidence and analysis details. Read it before sending.

**Which languages?**
Any language Claude speaks. Set it explicitly with `--lang`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python3: command not found` | Install Python 3.9+. Without it the skills fall back to Claude's file tools, more slowly. |
| "No sessions found" | Claude Code keeps history in `~/.claude/projects/`. If you set `CLAUDE_CONFIG_DIR`, the scripts use it. You can still run the quiz. |
| The report does not open | Run `open`, or open the path printed by `report` manually. |
| Wrong language | Run any command with `--lang <code>`; it is remembered. |
| Something looks off in the report | Edit `~/.career-compass/kb/`, then `analyze` and `report` again. |

## Development

```bash
python3 -m unittest discover -s tests -v
```

```bash
python3 skills/report-visual/scripts/render.py --data examples/marketing-manager-it.json --out /tmp/report.html
```

```bash
claude plugin validate .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## Limits

Claude Code memory shows only part of a career: the quiz is where the rest comes in. AI exposure estimates carry uncertainty. This is a tool for reflection, not career advice.

## License

[MIT](LICENSE)
