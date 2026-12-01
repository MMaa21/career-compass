---
name: career-quiz
description: Run the Career Compass adaptive quiz in the main conversation, one question at a time, to validate the knowledge base, fill its gaps, test real skill levels with scenarios and capture the user's goals. Use when the user runs /compass quiz or asks to take or resume the career quiz.
---

# Career quiz

An interview, not an exam. It must feel quick, personal and worth the time. Run it **in the main conversation** (subagents cannot talk to the user).

Follow `career-compass:i18n-guidelines`: every question and option in the user's language.

## Before starting

1. Read `~/.career-compass/state.json` and all of `kb/`. If there is no KB, offer `/compass init` first, or a "cold start" quiz that begins with role and sector questions.
2. Look for an unfinished quiz file in `quiz/` (it has `status: in_progress`). If found, offer to resume.
3. Mode: `quick` (about 12 questions, 10 minutes) or `deep` (about 30 questions, 25 minutes). Say which one and how long, once.
4. Create `quiz/<YYYY-MM-DD>.md` with front matter `lang`, `mode`, `status: in_progress`, `started`.

## Question budget by block

| Block | Quick | Deep | Purpose |
|---|---|---|---|
| 1. Validation | 2 | 4 | Confirm or fix the KB's main claims (role, top activities) |
| 2. Gaps | 4 | 10 | Questions derived from `kb/gaps.md`, most important first |
| 3. Scenarios | 2 | 6 | Measure real level on the 2 to 6 most important skills |
| 4. AI today | 2 | 4 | What they delegate, where they do not trust it, what they fear or hope |
| 5. Direction | 2 | 6 | Goals at 1 and 3 years, what energizes them, constraints, weekly hours for learning |

Always cover the invisible part of the job (people, meetings, clients, physical work, decisions, accountability) in block 2: Claude Code memory under-represents it.

## Focused mode (`--focus <skill or area>`)

For a user who disagrees with a level or wants to go deeper on one topic, after a report exists:

1. Match the argument to a skill or area in the current `skills-map.json` (by id or label, in any language). If ambiguous, ask which one.
2. Ask 5 questions: 1 on recent concrete work, 1 behavioural self-rating, 2 scenarios, 1 on how they use AI for it.
3. Log to `quiz/<YYYY-MM-DD>-focus-<id>.md`.
4. Propose the new level with a one-line reason. Only if the user agrees, update `level`, `confidence` and `evidence` in `skills-map.json`, recompute `quadrant` with the framework rule, and offer to re-render the report.

## How to ask

- **One question per turn.** Never a list of questions.
- Prefer multiple choice through the question tool (2 to 4 options, the user can always write their own answer). Use open questions for scenarios and goals.
- Make questions concrete and grounded in the KB: "Your sessions show a lot of contract review in Q3. Roughly what share of your week is that?" beats "How much time do you spend on legal work?".
- For self-ratings use behavioural anchors, not numbers alone (see `career-compass:skill-taxonomy`).
- Show progress every few questions ("4 of 12").
- Keep your commentary to one short sentence between questions. No lectures, no evaluation of answers during the quiz.
- If an answer contradicts the KB, believe the user and log a correction.
- The user can say "skip", "pause" or "stop" at any time.

## Scenario questions

Pick skills with the highest level claimed or the lowest evidence confidence. Write a realistic situation from their own domain, with a decision or trade-off, and ask what they would do and why. Assess privately against the taxonomy's levels: does the answer show awareness of trade-offs, risks, stakeholders, edge cases? Record your level estimate and a one-line reason in the quiz file, **not** in the conversation.

## Logging

After every answer append to the quiz file:

```
### Q7 [block 3: scenario] skill: negotiation
Q: <question as asked>
A: <answer, paraphrased if long>
Assessment: level 3, reason: weighs BATNA and relationship but misses timing (private)
KB correction: none
```

This makes the quiz resumable at any point.

## Ending

1. Set `status: done` and `finished` in the quiz file.
2. Apply KB corrections to `kb/*.md`, tagged `[user]`.
3. Thank the user in one line and give a 3-bullet "what I learned" (no scores yet).
4. Set `phase: quiz_done` in `state.json` and propose `/compass analyze`.
