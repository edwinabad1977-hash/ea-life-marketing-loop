#!/usr/bin/env python3
"""Validate one week's numbers and save them into the weekly history (never overwrites other weeks).

Usage:
  python3 tools/log_week.py                    # reads data/week.json -> data/history.json
  python3 tools/log_week.py --baseline         # reads data/week.json -> data/baseline.json
  python3 tools/log_week.py --data DIR         # use another data folder (e.g. a client's)

data/week.json fields (whole numbers unless noted):
  week_start (YYYY-MM-DD, the Monday), posts_published, views, followers_gained,
  comments, dms, avg_reply_minutes (number), leads, booked_calls, showed,
  applications, annual_premium (USD), ad_spend (USD, optional), notes (optional text)
For --baseline, the numbers are WEEKLY AVERAGES over the 30 days before the start date.
"""
import argparse, datetime, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REQUIRED = ["posts_published", "views", "followers_gained", "comments", "dms", "avg_reply_minutes",
            "leads", "booked_calls", "showed", "applications", "annual_premium"]

ap = argparse.ArgumentParser()
ap.add_argument("--baseline", action="store_true")
ap.add_argument("--data", default=str(ROOT / "data"))
a = ap.parse_args()
data = pathlib.Path(a.data)
week = json.loads((data / "week.json").read_text())

errors = []
for k in REQUIRED:
    v = week.get(k)
    if not isinstance(v, (int, float)) or v < 0:
        errors.append(f"{k}: must be a number >= 0 (got {v!r})")
if week.get("showed", 0) > week.get("booked_calls", 0):
    errors.append("showed cannot be more than booked_calls")
if not a.baseline:
    try:
        datetime.date.fromisoformat(week.get("week_start", ""))
    except ValueError:
        errors.append("week_start must be YYYY-MM-DD")
if errors:
    sys.exit("week.json not saved:\n  " + "\n  ".join(errors))

if a.baseline:
    week["recorded_at"] = datetime.date.today().isoformat()
    (data / "baseline.json").write_text(json.dumps(week, indent=2))
    print(f"baseline saved -> {data / 'baseline.json'}")
else:
    hist_path = data / "history.json"
    hist = json.loads(hist_path.read_text()) if hist_path.exists() else []
    hist = [w for w in hist if w.get("week_start") != week["week_start"]] + [week]
    hist.sort(key=lambda w: w["week_start"])
    hist_path.write_text(json.dumps(hist, indent=2))
    print(f"week {week['week_start']} saved -> {hist_path} ({len(hist)} weeks)")
