# Exam Study Harness

Drop your course files in `material/`, let the AI organize them, and drill until exam day.

## Quick Start
1. Drop slides, syllabus, and past papers into `material/`.
2. Say **`/index`** — AI builds your schedule, lectures, terms, and past-paper map in `state/state.json`.
3. Say **`start`** — open agent in this folder, say start and study, simple

*(Note: `state/state.json` starts with sample data; `/index` replaces it.)*

## Commands (What to Say to Your AI)
| Say                | What it does                                                                       |
| :----------------- | :--------------------------------------------------------------------------------- |
| **`/index`**       | Ingests `material/` and creates/updates your study plan.                           |
| **`start`**        | Pace check + next lecture + matching past-paper questions.                         |
| **`/lock-in L1`**  | 4-stage drill after reading `L1`: open-notes → closed-notes → fixes → exam polish. |
| **`done with L1`** | Marks `L1` done, updates the chart, and queues `L2`.                               |
| **`/review`**      | Daily closed-notes spaced-repetition quiz across finished lectures.                |
| **`/caveman`**     | Ultra-short replies (`normal mode` to revert).                                     |

## How Mastery Works
- Terms go: `unknown` → `read` → `recalled` → `locked_in`.
- **2-day rule:** A term only reaches `locked_in` after clean closed-notes recall on **2 separate days**.
- Run `./view.sh` (or open [`state/kindergarten_progress.html`](state/kindergarten_progress.html)) to view your progress chart.
