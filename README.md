# Get gold stars for learning!

Agent harness for tracking exam prep progress.

<img width="1282" height="812" alt="image" src="https://github.com/user-attachments/assets/0da57eba-83e2-42d8-bd46-dcdb371d549d" />

## Quick Start
1. Drop all the material into `material/`.
2. Run the **`/index`** skill — builds your schedule, lectures, terms, and past-paper map in `state/state.json`.
3. To start stufy session, just say **`start`**

## Daily Loop
`start` → read lecture → `/lock-in L1` → `/review` next day

## Commands & Skills
| Say                         | What it does                                                                       |
| :-------------------------- | :--------------------------------------------------------------------------------- |
| **`/index`** *(skill)*      | Ingests `material/` and creates/updates your study plan.                           |
| **`start`**                 | Pace check + next lecture + matching past-paper questions.                         |
| **`/lock-in L1`** *(skill)* | 4-stage drill after reading `L1`: open-notes → closed-notes → fixes → exam polish. |
| **`done with L1`**          | Marks `L1` done, updates the chart, and queues `L2`.                               |
| **`/review`** *(skill)*     | Daily closed-notes spaced-repetition quiz across finished lectures.                |
| **`/caveman`** *(skill)*    | Ultra-short replies (`normal mode` to revert).                                     |

## How Mastery Works
- Terms go: `unknown` → `read` → `recalled` → `locked_in`.
- **2-day rule:** A term only reaches `locked_in` after clean closed-notes recall on **2 separate days**.
- Run `./view.sh` (or open [`state/kindergarten_progress.html`](state/kindergarten_progress.html)) to view your live progress chart.
