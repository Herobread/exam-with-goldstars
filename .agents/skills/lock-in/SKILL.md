---
name: lock-in
description: >-
  4-stage active-recall & exam-polish loop for a lecture or topic:
  (1) open-notes check, (2) closed-notes recall, (3) targeted micro-drills on
  guesses/misses, and (4) strict exam-style answer polish + term-state logging.
---

# `/lock-in` — 4-Stage Exam Lock-In Protocol

Use this workflow whenever the user invokes `/lock-in` (e.g. `/lock-in L3` or `/lock-in <topic>`) to lock in a lecture or topic after reading the slides.

## Pre-Flight (Before Asking Anything)
1. Run `python3 state/tracker.py pace` and inspect the target lecture + its terms/past-papers in `state/state.json`.
2. Verify the actual lecture PDF and relevant past-paper questions (`past-papers/`) so every question, figure, and mark allocation is grounded in real course material.
3. Ensure key terms for the lecture exist in `state/state.json` (add any missing ones via `python3 state/tracker.py add-term "<term>" --lecture <L_ID> --importance High|Medium|Low`).
4. Weight questions toward `unknown` / `read` terms and terms with prior `mistakes`; re-test `locked_in` terms rarely.

---

## Stage 1 — Open-Notes Check (`unknown` -> `read`)
- Ask **2–3 exam-aligned questions** on the target lecture/topic (**notes allowed**).
- Include at least one calculation/plot/pipeline/application question matching `state/state.json`'s `past_papers` map for that lecture.
- **Grade strictly:** confirm what's 100%, and for anything missed or guessed, give a **1-line fix** (or 1-second algorithm) without lecturing.
- Promote covered terms from `unknown` to `read` via `python3 state/tracker.py mark-read "<term>"`.

## Stage 2 — Closed-Notes Recall (`read` -> `recalled`)
- Ask **3–4 fresh questions** (new numbers / angles) on the same material — **no notes allowed**.
- Goal: expose what the user is still guessing vs actually knows from memory.
- Grade strictly line by line.
- Record each tested term via `python3 state/tracker.py recall "<term>" --pass` or `--fail --cause <terminology|factual_gap|misread_question|calculation|apply_twist> --note "<exact mistake>"`.
  *(Note: `tracker.py` enforces the 2-separate-day gate, so first-day closed-notes recall stops at `recalled`.)*

## Stage 3 — Patch & Micro-Drills (On Guesses / Misses)
- For every item the user guessed or missed in Stage 2:
  - State the exact mistake and the **1-second rule/algorithm** to avoid it.
  - Run **1–3 rapid-fire 5-second drills** on that exact weak spot until the user nails it cleanly.
- *(Skip Stage 3 if Stage 2 was 100%.)*

## Stage 4 — Exam-Style Polish
- Give **1–2 past-paper-style prompts with mark counts** (e.g., `[2 marks]`, `[4 marks]`).
- User writes a concise, exam-ready answer from memory.
- Grade strictly against mark-scheme points (1 point per mark). If anything is slightly informal or missing a key term, show the exact phrasing tweak and let the user re-try once if they want.

---

## Wrap-Up & Logging
1. If the lecture is finished, run `python3 state/tracker.py done <L_ID>` (automatically updates `state/state.json` and `state/kindergarten_progress.html`).
2. Show the next lecture PDF and its matching past-paper questions from `state/state.json`.
3. Remind the user which terms are now `recalled` and due tomorrow for their second separate-day check (`locked_in`).
