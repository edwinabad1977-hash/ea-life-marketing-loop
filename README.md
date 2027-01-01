# EA Life Solutions — 36-Agent Marketing Loop (Claude Code)

0 employees. 36 AI agents. One loop. Nothing goes out until you approve it.

```
Research ─▶ Content ─▶ [ YOU APPROVE ] ─▶ Publish ─▶ Community ─▶ The Loop ─▶ Sales
   ▲                                                                  │
   └──────────────────── next week's plan (Loop Feeder) ◀─────────────┘
```

## Setup (one time, ~15 minutes, on your computer)

1. **Install Claude Code** — in Terminal: `npm install -g @anthropic-ai/claude-code`
2. **Unzip this folder** somewhere like `~/ea-life-marketing-loop` and `cd` into it.
3. **Connect GoHighLevel**
   - GHL → Settings → Private Integrations → *Create new integration* → give it Contacts, Conversations,
     Calendars, Opportunities, Social Planner and Emails scopes → copy the token (starts with `pit-`).
   - In Terminal: `export GHL_PIT_TOKEN=pit-xxxxxxxx` (add it to `~/.zshrc` so it sticks).
   - `.mcp.json` already points at your "Edwin Abad" sub-account.
4. **Connect Higgsfield** (avatar, cloned voice, video, TikTok posting):
   `claude mcp add --transport http higgsfield <your Higgsfield MCP URL>` — copy the URL from Higgsfield's
   MCP/integrations page.
5. **Fill in two blanks** in `brand/brand.md`: your CA license number and your social handles.
6. Set your targets and costs in `data/targets.json`, then type `claude` → `/baseline` to record your 30-day "before" numbers.
7. Start it: `/run-marketing-loop`

## Daily use

| Command | What happens |
|---|---|
| `/run-marketing-loop` | All 36 agents run, end to end |
| `/approve` | See posts waiting for you · `/approve all` · `/approve reject 2: too salesy` · `/approve edit 1: shorter hook` |
| `/morning` | Morning Page: what worked, who booked, what's waiting |
| `/research VGLI` | Just research + draft posts on a topic |
| `/baseline` | Record your "before" numbers (once, at the start) |
| `/results` | Results Dashboard: 8 KPIs vs target and vs before, weekly trends, return on cost, where to fix first · `/results clients/jane-doe` for a client |

**Preview the dashboard with sample data:** `python3 tools/sample_data.py && python3 tools/dashboard.py --data data/sample --out reports/dashboard-sample.html`

**Running it for client agents:** give each client a folder `clients/<name>/data/` with their own `targets.json`, `baseline.json` and `history.json`, then `/results clients/<name>`. Send them the dashboard monthly.

**Run it on autopilot (Mac/Linux):** `crontab -e` and add
`0 5 * * * cd ~/ea-life-marketing-loop && claude -p "/run-marketing-loop" --permission-mode acceptEdits`
— it runs at 5am; you approve with your coffee.

## What's better than the original

- **Compliance gate** (`brand/compliance.md`) — blocks "guaranteed", "tax-free retirement" without
  qualifiers, IUL-as-investment, public quotes, VA/DoD imagery, unapproved carrier names, missing CA license line.
- **Insurance-specific Sales team** — lead scoring for VGLI windows, call briefs before every callback,
  no-show recovery tied to your existing GHL workflows.
- **Escalation** — catches health info, SSNs, complaints and crisis language before anyone else sees it.
- **Revenue loop measures premium, not just views** — post → lead → callback → app → annual premium.

## Folder map

```
CLAUDE.md                 orchestrator rules (read first by Claude Code)
.claude/agents/           the 36 agents (edit any .md to change how it works)
.claude/commands/         /run-marketing-loop  /approve  /morning  /research
brand/                    brand, compliance rules, approved replies, carrier approvals
queue/pending|approved|rejected   the approval desk
posts/  data/  reports/   what went live, metrics, morning pages, call briefs
tools/morning_page.py     renders the Morning Page
tools/log_week.py         saves one week of numbers to the history (validates them first)
tools/dashboard.py        builds the Results Dashboard
tools/sample_data.py      sample data for previewing the dashboard
```

Compliance notes are a working checklist, not legal advice — have your IMO/carriers sign off on the
rules and any carrier-specific material.
