---
name: review
description: >-
  Closed-notes interleaved spaced-repetition drill across done lectures,
  driven by state/tracker.py due, enforcing the 2-separate-day lock-in gate
  and logging root-cause mistakes directly on terms.
---

# `/review` — Interleaved Spaced-Repetition Protocol

Use this workflow whenever the user invokes `/review` (e.g. `/review`, `/review L2 L3`) to re-test previously learned material.

## Pre-Flight (Before Asking Anything)
1. Run `python3 state/tracker.py due --limit 5` to get today's **interleaved** queue across `done` lectures (prioritizing due `read`/`recalled` terms, terms with prior `mistakes`, and 1 `locked_in` sanity check).
2. Verify any referenced lecture PDF (`state/state.json`) or past-paper question before asking or grading.

---

## Step 1 — Build the Drill Set (4–5 Questions, Closed-Notes)
- **Interleaved:** Mix 2–3 different lectures from the `due` list in one session so the user practices switching contexts.
- **Weighting:**
  - **70–80%** due `read` / `recalled` terms (especially those with `mistakes` or ready for their 2nd separate-day `locked_in` check).
  - **20–30%** 1 `locked_in` sanity check to prevent decay.
- **Style:** Fresh numbers/angles (never identical to the last quiz), concise, no-BS, exam-style (include mark counts and command verbs like *Define*, *Explain*, *Calculate*, *Compare*).

---

## Step 2 — Strict Grading
- Grade line by line against exact definitions, formulas, units, and mark-scheme points.
- For every **100%** answer: mark ✅.
- For every **miss or guess**: state the exact mistake, tag the root cause (`terminology`, `factual_gap`, `misread_question`, `calculation`, `apply_twist`), and give the **1-second rule/algorithm** (no fluff).

---

## Step 3 — Rapid-Fire Patch (If Any Misses)
- Run **1–2 rapid-fire 5-second drills** on each missed item until the user nails it cleanly.
- *(Skip if Step 2 was 100%.)*

---

## Step 4 — Update `state/state.json` via `tracker.py`
For every tested term, run:
- On clean closed-notes recall:
  `python3 state/tracker.py recall "<term>" --pass`
  *(Automatically promotes `recalled` -> `locked_in` if recalled on 2 separate days, or extends `next_due` if already `locked_in`.)*
- On miss or guess:
  `python3 state/tracker.py recall "<term>" --fail --cause <root_cause> --note "<concise mistake + fix>"`
  *(Demotes `locked_in` -> `recalled` or `recalled` -> `read`, resets `clean_days`, sets `next_due = today`, and auto-syncs `state/kindergarten_progress.html`.)*

Keep the response concise and show state transitions (e.g., `recalled -> locked_in`, `clean_days: 2/2`).
