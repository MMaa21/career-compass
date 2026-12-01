# skills-map.json schema

One file per assessment: `~/.career-compass/assessments/<date>/skills-map.json`.
Keys, ids and enum values in English. Every human-readable string in the user's language.
Fields are marked with the agent that fills them: **M** skill-mapper, **A** ai-impact-analyst, **S** strategist, **R** report-builder.

```jsonc
{
  "meta": {
    "schema_version": 1,
    "date": "2026-12-01",            // M
    "lang": "it",                    // M, R
    "dir": "ltr",                    // R: "ltr" | "rtl"
    "mode": "quick",                 // M: quiz mode
    "person_headline": "...",        // M: one line, e.g. "Data analyst in retail, 6 years"
    "web_research": false,           // A
    "method": "...",                 // A, R: sources and limits in one or two sentences
    "shared": false                  // set by render.py --share, never by agents
  },
  "labels": { "...": "..." },        // R: every key listed below, in the user's language

  "areas": [                         // M: 4 to 7
    { "id": "analysis", "label": "..." }
  ],

  "tasks": [                         // M
    {
      "id": "monthly_reporting",
      "label": "...",
      "share": 0.25,                 // M: rough share of working time, 0..1
      "skills": ["sql", "storytelling"],
      "ai": { "exposure": "automate", "score": 80 }   // A
    }
  ],

  "skills": [
    {
      "id": "sql",                   // M: snake_case, stable across assessments
      "label": "SQL",                // M
      "area": "analysis",            // M: an area id
      "type": "technical",           // M: domain | technical | cognitive | interpersonal | ai_fluency | self
      "level": 4,                    // M: 0..5
      "confidence": "high",          // M: high | medium | low
      "frequency": "daily",          // M: daily | weekly | monthly | occasional | past
      "evidence": ["..."],           // M: 1 to 3 short strings
      "emerging": false,             // A: true for skills suggested but not yet held (level 0)
      "ai": {                        // A
        "exposure": "augment",       // automate | augment | human_core
        "score": 60,                 // 0..100
        "horizon": "0-2y",           // 0-2y | 2-5y | 5y+
        "rationale": "...",
        "confidence": "medium",
        "sources": [{ "title": "...", "url": "https://..." }]
      },
      "quadrant": "amplify",         // A: double_down | amplify | delegate | develop
      "target_level": 4              // S: 0..5, 36-month target
    }
  ],

  "summary": {                       // S
    "headline": "...",
    "key_insights": ["...", "..."],
    "positioning": "..."
  },

  "roadmap": {                       // S
    "m6":  [{ "title": "...", "why": "...", "actions": ["..."], "skills": ["sql"], "effort": "low" }],
    "m12": [],
    "m36": []
  },

  "stop_doing": [{ "title": "...", "how": "..." }],   // S

  "previous": {                      // S, optional
    "date": "2026-06-01",
    "levels": { "sql": 3 },
    "exposure": { "sql": 55 }
  }
}
```

## Required `labels` keys

`title`, `generated_on`, `key_insights`, `positioning`,
`stat_skills`, `stat_avg_level`, `stat_exposed`, `stat_emerging`,
`radar_title`, `radar_note`, `current`, `target`,
`matrix_title`, `matrix_note`, `axis_exposure`, `axis_level`,
`q_double_down`, `q_amplify`, `q_delegate`, `q_develop`,
`q_double_down_hint`, `q_amplify_hint`, `q_delegate_hint`, `q_develop_hint`,
`roadmap_title`, `m6`, `m12`, `m36`, `effort`, `effort_low`, `effort_medium`, `effort_high`,
`stop_doing_title`, `emerging_title`,
`changes_title`, `previous`, `delta`, `new`,
`table_title`, `filter_all`, `skill`, `area`, `level`, `exposure`, `horizon`, `confidence`, `evidence`, `quadrant`,
`exposure_automate`, `exposure_augment`, `exposure_human_core`,
`conf_high`, `conf_medium`, `conf_low`,
`method_title`, `disclaimer`, `theme`, `print`, `view_table`, `view_chart`, `shared_note`.

Missing keys fall back to English in the page, but the report-builder must fill all of them.

## Validation rules

- Every `skills[].area` exists in `areas`. Every `tasks[].skills[]` and `roadmap.*.skills[]` exists in `skills`.
- `level`, `target_level` integers 0..5; `ai.score` integer 0..100.
- `quadrant` matches the rule in `ai-exposure-framework` (level >= 3 and score >= 50 -> amplify, etc.).
- At least 3 areas for the radar.
