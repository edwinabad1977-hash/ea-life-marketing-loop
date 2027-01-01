---
description: Record the "before" numbers (last 30 days) so results can be compared — run once at onboarding, before the first loop
---

Record the 30-day baseline for this account, before the system starts posting.

1. Ask Edwin (or the client) only for what you can't pull yourself. From GoHighLevel and the social
   accounts, gather the last 30 days: posts published, views, followers gained, comments, DMs, average
   time to first reply (minutes), new leads, booked calls, calls that showed, applications, annual premium written.
2. Convert each to a **weekly average** (30-day total ÷ 4.3).
3. Write them to `data/week.json` using the field names in `tools/log_week.py`, then run
   `python3 tools/log_week.py --baseline`.
4. Confirm `data/targets.json`: start date, monthly costs, commission % and weekly targets. Suggest
   targets that are realistic stretches from the baseline, and ask Edwin to approve them.
5. Show the baseline back in a short table. If a number truly isn't available, use 0 and say so — never guess.
