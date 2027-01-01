---
description: Build the Results Dashboard — before vs after, targets, week-by-week trends and return on cost
argument-hint: "[optional client folder, e.g. clients/jane-doe]"
---

1. Data folder = `$ARGUMENTS/data` if a client folder was given, otherwise `data/`.
2. If this week isn't in `history.json` yet, have the weekly-report agent log it first.
3. Run `python3 tools/dashboard.py --data <folder> --out <reports folder>/dashboard.html`.
4. Summarize in 5 lines: targets on track (x of 8), the biggest win vs. before, return on cost,
   and the "Where to fix first" item. Never round numbers up or describe estimates as actual commission.
