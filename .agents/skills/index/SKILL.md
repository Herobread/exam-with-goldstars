---
name: index
description: >-
  Ingests raw course files dumped into material/ (or meterial/), extracts course
  metadata, lectures, milestones, past-paper mappings, and key terms, updates
  state/state.json as the source of truth, adapts state/tracker.py and
  state/kindergarten_progress.html if needed, and syncs the progress chart.
---

# `/index` — Course Material Ingestion & Auto-Setup

Use this workflow whenever the user invokes `/index` after dumping course files (slides, lecture PDFs, past papers, syllabus, notes) into `material/` (also check `meterial/` in case of typo).

## 1. Scan & Inspect Dumped Files
1. List all files recursively in `material/` (and `meterial/`, `lectures/`, `past-papers/` if they exist).
2. Categorize what was found:
   - **Syllabus / Course Info** (exam date, exam format, marking scheme, lecture list)
   - **Lecture Slides / Notes** (`.pdf`, `.pptx`, `.md`, `.txt`, etc.)
   - **Past Papers & Mark Schemes**
3. Extract text/metadata from the files (using `read_file` for text/PDFs or `pdftotext` / Python if needed) to determine:
   - `meta`: `course`, `exam_date`, `exam_format`, `blackout_dates` (keep existing values if already set; if `exam_date` is missing and not in any file, ask the user).
   - **Lectures**: ordered `L1`, `L2`, ... with accurate `title`, `pdf` path (relative to workspace), `milestone`, `due_date` (if per-lecture), and a short kindergarten-style `funny_note`.
   - **Past-paper mapping**: match each past-paper question (e.g., `"2025 Q1(a) [4m]"`) to the lecture(s) it tests, and populate `past_papers` at the top level.
   - **Key terms**: extract important exam concepts per lecture (`importance`: `High` / `Medium` / `Low`, verified against past papers when available).

## 2. Update `state/state.json` (Single Source of Truth)
1. Read existing `state/state.json` first.
2. **Preserve existing progress** on re-runs:
   - Keep `status`, `done_date`, and custom `funny_note` for any lecture already marked `done`.
   - Keep `state`, `clean_days`, `last_recalled`, `next_due`, and `mistakes` for any existing term.
3. Build evenly spaced `milestones` and per-lecture `due_date`s using these default scheduling rules (respecting `blackout_dates`):
   - **No learning on exam day** (`exam_date` is completely free).
   - **No new lectures 1 day before exam** (`exam_date - 1d` has zero new lectures).
   - **Past papers 1–2 days before exam** (reserve `exam_date - 2d` and `exam_date - 1d` for past papers & `/review`).
   - Spread all lecture `due_date`s / milestone `target_date`s from today up to `exam_date - 2d` (or `exam_date - 3d` if there are many past papers).
4. Write the updated JSON to `state/state.json`.

## 3. Adapt Python & HTML (Only If Needed)
- Check `state/tracker.py` and `state/kindergarten_progress.html`:
  - Only modify them if the ingested material introduces structure the current harness doesn't handle well (e.g., non-`L<N>` unit IDs, custom exam sections, or missing fields).
  - Always preserve `<!-- STATE_JSON_START -->` ... `<!-- STATE_JSON_END -->` markers in `state/kindergarten_progress.html` and keep `state/state.json` as the single source of truth.
- If `AGENTS.md` still has placeholder `{{EXAM_DATE}}` / `{{BLACKOUT_DATES}}` and those values were found, update them.

## 4. Sync, Plan & Ask User
1. Run `python3 state/tracker.py build-html` to sync `state/state.json` -> `state/kindergarten_progress.html`.
2. Run `python3 state/tracker.py pace` to verify the tracker parses everything cleanly.
3. Present a concise summary + the proposed study schedule:
   - Files indexed (lectures, past papers, syllabus) and counts (lectures, milestones, terms, past papers).
   - Any adaptations made to `tracker.py` / `kindergarten_progress.html`.
   - **Proposed Plan** (dates for each lecture/milestone, past-paper days 1–2 days before exam, exam day free).
4. **Ask the user** to confirm or adjust the schedule (e.g., `exam_date` if missing, `blackout_dates`, or shifting any lecture/past-paper dates), then update `state/state.json` and re-run `build-html` if they request changes.
