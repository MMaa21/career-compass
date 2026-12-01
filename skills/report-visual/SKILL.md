---
name: report-visual
description: Data contract (skills-map.json schema) and rendering kit for the Career Compass visual report, a self-contained offline HTML page with skills radar, level vs AI exposure matrix, roadmap and skills table, in any language and RTL. Use when writing or validating skills-map.json or producing report.html.
---

# Visual report kit

Files in this skill's base directory:

| File | Purpose |
|---|---|
| `schema.md` | The `skills-map.json` contract shared by all agents. Read it before writing the JSON. |
| `template.html` | Self-contained page: no external scripts, fonts or network calls. Works offline and when emailed. |
| `scripts/render.py` | Validates the JSON and injects it into the template. |

## Render

```bash
python3 <base>/scripts/render.py --data <assessment>/skills-map.json --out <assessment>/report.html
```

Validate only:

```bash
python3 <base>/scripts/render.py --data <assessment>/skills-map.json --check
```

Shareable copy without personal evidence, tasks or method details:

```bash
python3 <base>/scripts/render.py --data <assessment>/skills-map.json --share --out <assessment>/report-share.html
```

Errors stop rendering (unknown ids, out-of-range levels, fewer than 3 areas). Warnings are printed and should be fixed when they are about missing labels or quadrants that break the rule.

## What the page shows

1. Headline, key insights and positioning
2. Four stat tiles: skills mapped, average level, share of skills in `automate`, emerging skills
3. Radar: average level per area, current (solid) vs 36-month target (dashed), with a table view
4. Matrix: each skill placed by AI exposure (x) and level (y), quadrants labelled; emerging skills as hollow dots; tooltips on hover and keyboard focus
5. Roadmap in three columns (6, 12, 36 months)
6. Stop doing and emerging skills
7. Changes since the previous assessment (when `previous` exists)
8. Sortable, filterable skills table with evidence
9. Method, sources and disclaimer

Light and dark themes follow the system and can be toggled; the page prints cleanly. All text comes from `labels`, so the page is fully localized; `meta.dir: "rtl"` mirrors layout and the matrix axis.

## Try it

`examples/` at the repository root contains sample maps (Italian and Arabic) to render and check the layout.
