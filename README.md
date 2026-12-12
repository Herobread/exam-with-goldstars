# Generic Exam Study Harness

Drop this folder's contents into any new course repository to get:
- **Accountability & anti-fluff grading** (`AGENTS.md`)
- **4-stage `/lock-in` & interleaved `/review` skills** (`.agents/skills/`)
- **4-state term mastery + 2-separate-day gate** (`unknown` -> `read` -> `recalled` -> `locked_in`) in `state/state.json`
- **Zero-dependency CLI** (`state/tracker.py`) that enforces separate-day spacing, tracks mistakes on terms, and auto-syncs `state/kindergarten_progress.html`

## Quick Setup for a New Course
1. Copy `AGENTS.md`, `.agents/`, and `state/` into your course root.
2. Edit `AGENTS.md` and `state/state.json` with your course code, exam date, blackout dates, milestones, lectures, and `past_papers` map.
3. Run `python3 state/tracker.py pace` and `python3 state/tracker.py build-html`.
4. Say `start` to your agent.
