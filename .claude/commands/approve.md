---
description: Review the posts waiting for you and approve, edit or reject them
argument-hint: "[all | 1,3 | reject 2: reason | edit 1: change]"
---

Use the approval-desk agent.

If no arguments: show `queue/pending/APPROVAL.md` as a short numbered list (hook, platforms, post time,
compliance status) and ask Edwin which to approve.

With arguments `$ARGUMENTS`:
- `all` or numbers → move those folders to `queue/approved/`.
- `reject N: reason` → move to `queue/rejected/` and save the reason in `feedback.md`.
- `edit N: change` → send back to post-writer with the change, re-run compliance-check, show it again.

Then offer to run the Publish team now.
