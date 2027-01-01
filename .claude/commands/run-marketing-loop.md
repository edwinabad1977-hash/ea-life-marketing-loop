---
description: Run the full 36-agent marketing loop (research → content → approval → publish → community → loop → sales → morning page)
---

Run the EA Life Solutions marketing loop. Today is the run date; create `reports/run-<today>.md`.

If `data/baseline.json` doesn't exist, stop and tell Edwin to run `/baseline` first — without it there's no "before" to compare against.

First print a "Connecting your stack" check: GoHighLevel (count contacts), VGLI Callback calendar
(open slots this week), Higgsfield (balance), channels connected. Mark anything missing and continue.

Then run the teams **in order**, delegating to each agent as a subagent. Agents in the same team that
don't depend on each other can run in parallel.

1. **Research** — trend-scout, audience-listener, comment-miner, competitor-watch (parallel) → post-writer, email-writer.
2. **Content** — visual-designer, carousel-builder, voiceover (parallel) → video-editor → compliance-check → approval-desk.
3. **Approval gate** — if `queue/approved/` has nothing new, skip Publish this run (don't wait). Edwin approves with `/approve`.
4. **Publish** — scheduler → tiktok-poster, reels-poster, shorts-poster, facebook-poster, newsletter. Approved items only.
5. **Community** — comment-replier, dm-agent, lead-catcher, escalation (parallel) → faq-builder, review-asker.
6. **The Loop** — post-analyst, lead-tracker, call-tracker, email-analyst (parallel) → weekly-report (Mondays only: logs the week to `data/history.json` and rebuilds `reports/dashboard.html`) → loop-feeder.
7. **Sales** — crm-sync → lead-scorer → call-booker, reminder, follow-up, quote-prep.
8. **Morning Page** — write `data/morning.json` (schema in `tools/morning_page.py`) and run
   `python3 tools/morning_page.py` to render `reports/morning-<today>.html`.

End with: "<N> agents ran. <X> posts waiting for you." and the Morning Page path.
