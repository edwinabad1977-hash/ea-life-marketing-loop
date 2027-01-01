#!/usr/bin/env python3
"""Write clearly-labeled SAMPLE data to data/sample/ so you can preview the dashboard.
Run: python3 tools/sample_data.py && python3 tools/dashboard.py --data data/sample --out reports/dashboard-sample.html
"""
import datetime, json, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parent.parent
out = ROOT / "data" / "sample"
out.mkdir(parents=True, exist_ok=True)
random.seed(7)

t = json.loads((ROOT / "data" / "targets.json").read_text())
t["sample"] = True
t["client_name"] = "EA Life Solutions (sample)"
(out / "targets.json").write_text(json.dumps(t, indent=2))

baseline = {"posts_published": 1, "views": 900, "followers_gained": 6, "comments": 8, "dms": 2,
            "avg_reply_minutes": 600, "leads": 2, "booked_calls": 1, "showed": 1,
            "applications": 0.25, "annual_premium": 300, "recorded_at": "2026-11-30"}
(out / "baseline.json").write_text(json.dumps(baseline, indent=2))

hist, start = [], datetime.date(2026, 12, 7)
for i in range(12):
    ramp = min(1, 0.35 + i * 0.07)
    leads = round(12 * ramp + random.uniform(-2, 2))
    booked = max(1, round(leads * random.uniform(0.38, 0.5)))
    showed = min(booked, round(booked * random.uniform(0.62, 0.8)))
    apps = max(0, round(showed * random.uniform(0.3, 0.45)))
    hist.append({"week_start": (start + datetime.timedelta(weeks=i)).isoformat(),
                 "posts_published": random.choice([4, 5, 5, 6]), "views": round(8000 * ramp + random.uniform(-1500, 1500)),
                 "followers_gained": round(60 * ramp), "comments": round(90 * ramp), "dms": round(20 * ramp),
                 "avg_reply_minutes": round(max(25, 140 - i * 10 + random.uniform(-10, 10))),
                 "leads": leads, "booked_calls": booked, "showed": showed, "applications": apps,
                 "annual_premium": apps * random.choice([1200, 1500, 1800, 2400])})
(out / "history.json").write_text(json.dumps(hist, indent=2))
print(f"sample data -> {out}")
