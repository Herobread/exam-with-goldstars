#!/usr/bin/env python3
"""Zero-dependency CLI for study progress, 4-state term mastery, and HTML sync."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

AGENT_DIR = Path(__file__).resolve().parent
STATE_PATH = AGENT_DIR / "state.json"
HTML_PATH = AGENT_DIR / "kindergarten_progress.html"

VALID_STATES = ("unknown", "read", "recalled", "locked_in")
VALID_CAUSES = (
    "terminology",
    "factual_gap",
    "misread_question",
    "calculation",
    "apply_twist",
    "other",
)


def parse_date(value: str | None) -> dt.date | None:
    if not value:
        return None
    return dt.date.fromisoformat(value)


def get_today(override: str | None) -> dt.date:
    return parse_date(override) if override else dt.date.today()


def load_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        sys.exit(f"Error: {STATE_PATH} not found.")
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(
        json.dumps(state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def find_term(state: dict[str, Any], name: str) -> dict[str, Any] | None:
    needle = name.strip().lower()
    for item in state.get("terms", []):
        if item["term"].strip().lower() == needle:
            return item
    return None


def find_lecture(state: dict[str, Any], lecture_id: str) -> dict[str, Any] | None:
    needle = lecture_id.strip().lower()
    for lec in state.get("lectures", []):
        if lec["id"].strip().lower() == needle:
            return lec
    return None


def sync_html(state: dict[str, Any]) -> bool:
    if not HTML_PATH.exists():
        return False
    html = HTML_PATH.read_text(encoding="utf-8")
    payload = json.dumps(state, indent=2, ensure_ascii=False)
    pattern = re.compile(
        r"(<!-- STATE_JSON_START -->\s*<script id=\"state-data\" type=\"application/json\">\s*).*?(\s*</script>\s*<!-- STATE_JSON_END -->)",
        re.DOTALL,
    )
    if not pattern.search(html):
        sys.exit("Error: STATE_JSON markers not found in kindergarten_progress.html.")
    updated = pattern.sub(rf"\g<1>{payload}\g<2>", html, count=1)
    HTML_PATH.write_text(updated, encoding="utf-8")
    return True


def cmd_pace(state: dict[str, Any], today: dt.date) -> None:
    meta = state.get("meta", {})
    exam_date = parse_date(meta.get("exam_date"))
    days_left = (exam_date - today).days if exam_date else None

    lectures = state.get("lectures", [])
    done_lecs = [l for l in lectures if l.get("status") == "done"]
    todo_lecs = [l for l in lectures if l.get("status") != "done"]

    terms = state.get("terms", [])
    counts = {s: sum(1 for t in terms if t.get("state") == s) for s in VALID_STATES}

    print(f"Course: {meta.get('course', 'COURSE')} | Today: {today.isoformat()}")
    if meta.get("exam_format"):
        print(f"Format: {meta['exam_format']}")
    if exam_date is not None:
        print(f"Exam: {exam_date.isoformat()} ({days_left} days left)")
    if meta.get("blackout_dates"):
        print(f"Blackout dates: {', '.join(meta['blackout_dates'])}")
    print(f"Lectures: {len(done_lecs)}/{len(lectures)} done")
    done_ids = {l["id"] for l in done_lecs}
    for ms in state.get("milestones", []):
        ms_lecs = ms.get("lectures", [])
        ms_done = sum(1 for lid in ms_lecs if lid in done_ids)
        status = "DONE" if ms_lecs and ms_done == len(ms_lecs) else f"{ms_done}/{len(ms_lecs)}"
        print(f"  - {ms['name']} (by {ms.get('target_date', '?')}): {status}")
    print(
        "Terms: "
        f"unknown={counts['unknown']} | read={counts['read']} | "
        f"recalled={counts['recalled']} | locked_in={counts['locked_in']}"
    )
    if todo_lecs:
        nxt = todo_lecs[0]
        papers = ", ".join(nxt.get("past_papers", [])) or "none mapped"
        print(f"Next: {nxt['id']} — {nxt['title']} ({nxt.get('pdf', '')})")
        print(f"Past-paper check: {papers}")
    else:
        print("All lectures done! Focus on /review and past papers.")


def cmd_done(state: dict[str, Any], args: argparse.Namespace, today: dt.date) -> None:
    lec = find_lecture(state, args.lecture_id)
    if not lec:
        sys.exit(f"Error: Lecture '{args.lecture_id}' not found in state.json.")
    lec["status"] = "done"
    lec["done_date"] = today.isoformat()
    if args.note:
        lec["funny_note"] = args.note
    save_state(state)
    sync_html(state)
    print(f"Marked {lec['id']} done ({lec['done_date']}).")
    todo_lecs = [l for l in state.get("lectures", []) if l.get("status") != "done"]
    if todo_lecs:
        nxt = todo_lecs[0]
        papers = ", ".join(nxt.get("past_papers", [])) or "none mapped"
        print(f"Next: {nxt['id']} — {nxt['title']} ({nxt.get('pdf', '')})")
        print(f"Past-paper check: {papers}")


def cmd_add_term(state: dict[str, Any], args: argparse.Namespace) -> None:
    existing = find_term(state, args.term)
    if existing:
        print(f"Term '{existing['term']}' already exists (state={existing['state']}).")
        return
    term_obj = {
        "term": args.term.strip(),
        "lecture": args.lecture.strip(),
        "importance": args.importance,
        "state": "unknown",
        "clean_days": 0,
        "last_recalled": None,
        "next_due": None,
        "mistakes": [],
    }
    state.setdefault("terms", []).append(term_obj)
    save_state(state)
    sync_html(state)
    print(f"Added term '{term_obj['term']}' ({term_obj['lecture']}, {term_obj['importance']}) [unknown].")


def cmd_mark_read(state: dict[str, Any], args: argparse.Namespace, today: dt.date) -> None:
    term = find_term(state, args.term)
    if not term:
        sys.exit(f"Error: Term '{args.term}' not found.")
    if term["state"] == "unknown":
        term["state"] = "read"
    term["next_due"] = term.get("next_due") or today.isoformat()
    save_state(state)
    sync_html(state)
    print(f"{term['term']}: state={term['state']} (next_due={term['next_due']}).")


def cmd_recall(state: dict[str, Any], args: argparse.Namespace, today: dt.date) -> None:
    term = find_term(state, args.term)
    if not term:
        sys.exit(f"Error: Term '{args.term}' not found.")

    meta = state.get("meta", {})
    min_gap = int(meta.get("min_gap_days", 1))
    target_days = int(meta.get("target_clean_days", 2))
    prev_state = term["state"]
    last_date = parse_date(term.get("last_recalled"))

    if args.outcome == "pass":
        if prev_state in ("unknown", "read"):
            term["state"] = "recalled"
            term["clean_days"] = 1
            term["last_recalled"] = today.isoformat()
            term["next_due"] = (today + dt.timedelta(days=min_gap)).isoformat()
            msg = (
                f"{term['term']}: {prev_state} -> recalled "
                f"(clean_days=1/{target_days}, next_due={term['next_due']})"
            )
        elif prev_state == "recalled":
            gap = (today - last_date).days if last_date else min_gap
            if last_date is not None and gap < min_gap:
                term["next_due"] = (today + dt.timedelta(days=min_gap)).isoformat()
                msg = (
                    f"{term['term']}: stayed recalled (same-day / gap {gap}d < {min_gap}d; "
                    f"clean_days={term['clean_days']}/{target_days}, next_due={term['next_due']})"
                )
            else:
                term["clean_days"] = int(term.get("clean_days", 0)) + 1
                term["last_recalled"] = today.isoformat()
                if term["clean_days"] >= target_days:
                    term["state"] = "locked_in"
                    term["next_due"] = (today + dt.timedelta(days=5)).isoformat()
                    msg = (
                        f"{term['term']}: recalled -> locked_in "
                        f"(clean_days={term['clean_days']}/{target_days}, next_due={term['next_due']})"
                    )
                else:
                    term["next_due"] = (today + dt.timedelta(days=min_gap)).isoformat()
                    msg = (
                        f"{term['term']}: recalled (clean_days={term['clean_days']}/{target_days}, "
                        f"next_due={term['next_due']})"
                    )
        else:  # locked_in
            term["last_recalled"] = today.isoformat()
            term["next_due"] = (today + dt.timedelta(days=7)).isoformat()
            msg = f"{term['term']}: locked_in confirmed (next_due={term['next_due']})"
    else:
        # fail: demote & log root-cause mistake on the term
        if prev_state == "locked_in":
            term["state"] = "recalled"
        elif prev_state == "recalled":
            term["state"] = "read"
        term["clean_days"] = 0
        term["last_recalled"] = today.isoformat()
        term["next_due"] = today.isoformat()
        term.setdefault("mistakes", []).append(
            {
                "date": today.isoformat(),
                "source": args.source or "review",
                "root_cause": args.cause,
                "note": args.note or "Missed in closed-notes recall.",
            }
        )
        msg = (
            f"{term['term']}: {prev_state} -> {term['state']} [FAIL: {args.cause}] "
            f"(clean_days=0, next_due={term['next_due']})"
        )

    save_state(state)
    sync_html(state)
    print(msg)


def cmd_due(state: dict[str, Any], args: argparse.Namespace, today: dt.date) -> None:
    done_ids = {l["id"] for l in state.get("lectures", []) if l.get("status") == "done"}
    terms = state.get("terms", [])

    candidates = []
    sanity = []
    for t in terms:
        if not args.all_lectures and done_ids and t.get("lecture") not in done_ids:
            continue
        due_date = parse_date(t.get("next_due"))
        is_due = due_date is None or due_date <= today
        if not is_due:
            continue
        if t.get("state") == "locked_in":
            sanity.append(t)
        else:
            candidates.append(t)

    # Sort weak/due candidates: most mistakes, non-recalled first, oldest last_recalled
    state_rank = {"read": 0, "unknown": 1, "recalled": 2}
    candidates.sort(
        key=lambda t: (
            -len(t.get("mistakes", [])),
            state_rank.get(t.get("state", "unknown"), 9),
            t.get("last_recalled") or "0000-00-00",
        )
    )
    sanity.sort(key=lambda t: t.get("last_recalled") or "0000-00-00")

    # Interleave across lectures (round-robin by lecture)
    by_lec: dict[str, list[dict[str, Any]]] = {}
    for t in candidates:
        by_lec.setdefault(t.get("lecture", "?"), []).append(t)

    selected: list[dict[str, Any]] = []
    weak_cap = max(1, args.limit - (1 if sanity else 0))
    while len(selected) < weak_cap and any(by_lec.values()):
        for lec_id in list(by_lec.keys()):
            if by_lec[lec_id] and len(selected) < weak_cap:
                selected.append(by_lec[lec_id].pop(0))

    if sanity and len(selected) < args.limit:
        selected.append(sanity[0])

    if not selected:
        print(f"No terms due on {today.isoformat()} across done lectures.")
        return

    print(f"Due terms for {today.isoformat()} (interleaved, limit={args.limit}):")
    for idx, t in enumerate(selected, 1):
        mistakes = len(t.get("mistakes", []))
        print(
            f"{idx}. [{t.get('lecture')}] {t['term']} — state={t['state']} "
            f"(clean={t.get('clean_days', 0)}, mistakes={mistakes}, last={t.get('last_recalled')})"
        )


def cmd_paper(state: dict[str, Any], args: argparse.Namespace, today: dt.date) -> None:
    papers = state.setdefault("past_papers", [])
    entry = next((p for p in papers if p["paper"].lower() == args.paper.lower()), None)
    if not entry:
        entry = {"paper": args.paper, "date_done": None, "score": None, "max_score": args.max, "notes": ""}
        papers.append(entry)
    entry["date_done"] = today.isoformat()
    entry["score"] = args.score
    entry["max_score"] = args.max
    if args.notes:
        entry["notes"] = args.notes
    save_state(state)
    sync_html(state)
    print(f"Logged paper {entry['paper']}: {entry['score']}/{entry['max_score']} ({entry['date_done']}).")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Study harness CLI tracker")
    p.add_argument("--today", help="Override today's date (YYYY-MM-DD) for testing")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("pace", help="Show pace check, term mastery counts, and next lecture")

    p_done = sub.add_parser("done", help="Mark a lecture done and sync HTML")
    p_done.add_argument("lecture_id", help="Lecture ID (e.g. L1)")
    p_done.add_argument("--note", help="Optional funny motivational note")

    p_add = sub.add_parser("add-term", help="Add a term to state.json")
    p_add.add_argument("term", help="Exact exam term")
    p_add.add_argument("--lecture", required=True, help="Lecture ID (e.g. L1)")
    p_add.add_argument("--importance", default="Medium", choices=("High", "Medium", "Low"))

    p_read = sub.add_parser("mark-read", help="Promote term unknown -> read (open-notes)")
    p_read.add_argument("term", help="Term name")

    p_rec = sub.add_parser("recall", help="Log closed-notes recall pass or fail")
    p_rec.add_argument("term", help="Term name")
    grp = p_rec.add_mutually_exclusive_group(required=True)
    grp.add_argument("--pass", dest="outcome", action="store_const", const="pass")
    grp.add_argument("--fail", dest="outcome", action="store_const", const="fail")
    p_rec.add_argument("--cause", default="factual_gap", choices=VALID_CAUSES)
    p_rec.add_argument("--note", help="Concise mistake + 1-second fix")
    p_rec.add_argument("--source", default="review", help="e.g. review, lock-in, 2025 Q1(b)")

    p_due = sub.add_parser("due", help="List interleaved due terms")
    p_due.add_argument("--limit", type=int, default=5)
    p_due.add_argument("--all-lectures", action="store_true", help="Include todo lectures too")

    p_pap = sub.add_parser("paper", help="Log a past-paper score")
    p_pap.add_argument("paper", help="Paper name/year (e.g. 2025)")
    p_pap.add_argument("--score", type=float, required=True)
    p_pap.add_argument("--max", type=float, required=True)
    p_pap.add_argument("--notes", help="Optional notes")

    sub.add_parser("build-html", help="Sync state.json into kindergarten_progress.html")
    return p


def main() -> None:
    args = build_parser().parse_args()
    today = get_today(args.today)
    state = load_state()

    if args.cmd == "pace":
        cmd_pace(state, today)
    elif args.cmd == "done":
        cmd_done(state, args, today)
    elif args.cmd == "add-term":
        cmd_add_term(state, args)
    elif args.cmd == "mark-read":
        cmd_mark_read(state, args, today)
    elif args.cmd == "recall":
        cmd_recall(state, args, today)
    elif args.cmd == "due":
        cmd_due(state, args, today)
    elif args.cmd == "paper":
        cmd_paper(state, args, today)
    elif args.cmd == "build-html":
        sync_html(state)
        print("Synced state.json -> kindergarten_progress.html.")


if __name__ == "__main__":
    main()
