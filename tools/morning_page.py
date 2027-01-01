#!/usr/bin/env python3
"""Render data/morning.json into a branded Morning Page at reports/morning-<date>.html.

Schema (all keys optional):
{
  "date": "Tue 7:00", "agents_running": 36,
  "what_worked": [{"platform","title","views","detail","leads"}],
  "booked":      [{"time","name","note"}],
  "funnel":      {"leads","booked","showed","apps"},
  "needs_you":   [{"text"}],
  "waiting":     [{"platform","title"}]
}
"""
import datetime, html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "morning.json"
d = json.loads(src.read_text())
e = lambda s: html.escape(str(s))
ICON = {"tiktok": "♪", "instagram": "◎", "youtube": "▶", "facebook": "f", "email": "✉"}

def section(title, body):
    return f'<section><h3>{e(title)}</h3>{body}</section>' if body else ""

worked = "".join(
    f'<div class="row card"><span class="ic">{ICON.get(w.get("platform",""),"•")}</span>'
    f'<div class="grow"><b>{e(w.get("title",""))}</b><small>{e(w.get("views",""))} views · {e(w.get("detail",""))}</small></div>'
    f'<span class="big">{e(w.get("leads",0))}<small>leads</small></span></div>'
    for w in d.get("what_worked", []))

booked = "".join(
    f'<div class="row"><code>{e(b.get("time",""))}</code><b class="grow">{e(b.get("name",""))}</b><small>{e(b.get("note",""))}</small></div>'
    for b in d.get("booked", []))

f = d.get("funnel")
funnel = ("<div class='funnel'>" + "".join(
    f"<div><span>{e(f.get(k,0))}</span><small>{k}</small></div>" for k in ("leads","booked","showed","apps")) + "</div>") if f else ""

needs = "".join(f'<div class="row alert">⚠ {e(n.get("text",""))}</div>' for n in d.get("needs_you", []))

waiting_items = d.get("waiting", [])
waiting = "".join(
    f'<div class="row"><span class="ic">{ICON.get(w.get("platform",""),"•")}</span><span class="grow">{e(w.get("title",""))}</span>'
    f'<span class="pill">Approve</span></div>' for w in waiting_items)

page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Morning Page · EA Life Solutions</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{--navy:#0B2545;--navy2:#1B2A4A;--gold:#C9A227;--cream:#F7F4EC}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--navy);font:15px/1.4 Inter,system-ui,sans-serif;color:var(--navy);padding:24px 14px}}
main{{max-width:520px;margin:auto;background:var(--cream);border-radius:18px;padding:22px 20px;box-shadow:0 20px 60px #0006}}
header{{display:flex;justify-content:space-between;font-size:12px;color:#6b6b6b}}header b{{color:var(--gold)}}
h1{{font:700 34px 'Playfair Display',serif;margin:6px 0 4px}}
h3{{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#8a8270;margin:20px 0 8px}}
.row{{display:flex;align-items:center;gap:12px;padding:9px 0;border-bottom:1px solid #e6dfcc}}
.card{{background:#fff;border:1px solid #e6dfcc;border-radius:12px;padding:12px}}
.grow{{flex:1}}small{{display:block;color:#7a7a7a;font-size:12px}}.row>small{{display:inline}}
.big{{font-size:24px;font-weight:600;color:var(--navy);text-align:right}}.big small{{text-align:right}}
.ic{{width:28px;height:28px;border-radius:8px;background:var(--navy);color:var(--gold);display:grid;place-items:center;font-weight:600}}
code{{font:600 13px ui-monospace,monospace;color:var(--navy2)}}
.pill{{border:1.5px solid var(--navy);border-radius:999px;padding:3px 12px;font-size:12px;font-weight:600}}
.alert{{background:#fff4d6;border:1px solid var(--gold);border-radius:10px;padding:10px 12px}}
.funnel{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}}
.funnel div{{background:var(--navy);color:var(--cream);border-radius:12px;padding:10px;text-align:center}}
.funnel span{{font-size:22px;font-weight:600;color:var(--gold)}}.funnel small{{color:#c9c4b5}}
footer{{margin-top:18px;font-size:11px;color:#8a8270;text-align:center}}
</style></head><body><main>
<header><span><b>✳</b> Morning page · EA Life Solutions</span><span>{e(d.get("date", datetime.date.today().isoformat()))}</span></header>
<h1>Good morning, Edwin.</h1>
{section("Needs you", needs)}
{section("What worked", worked)}
{section("This week", funnel)}
{section("Booked today", booked)}
{section(f"Next · {len(waiting_items)} posts waiting for you", waiting)}
<footer>{e(d.get("agents_running",36))} agents running · run <code>/approve</code> in Claude Code</footer>
</main></body></html>"""

out = ROOT / "reports" / f"morning-{datetime.date.today().isoformat()}.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page)
print(out)
