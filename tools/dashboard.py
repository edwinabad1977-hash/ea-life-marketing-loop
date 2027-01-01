#!/usr/bin/env python3
"""Build the Results Dashboard: before vs after, week by week, targets and return on cost.

Usage:
  python3 tools/dashboard.py                  # data/ -> reports/dashboard.html
  python3 tools/dashboard.py --data DIR --out FILE
Reads targets.json, baseline.json (optional) and history.json from the data folder.
"""
import argparse, datetime, html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--data", default=str(ROOT / "data"))
ap.add_argument("--out", default=str(ROOT / "reports" / "dashboard.html"))
a = ap.parse_args()
D = pathlib.Path(a.data)

T = json.loads((D / "targets.json").read_text())
H = json.loads((D / "history.json").read_text()) if (D / "history.json").exists() else []
B = json.loads((D / "baseline.json").read_text()) if (D / "baseline.json").exists() else None
SAMPLE = bool(T.get("sample"))
e = lambda s: html.escape(str(s))

BLUE, GOLD = "#2F6BB3", "#B07A1F"          # validated: CVD dE 23.6, contrast >= 3:1 on white
INK, INK2, MUTED, GRID = "#0B2545", "#3E4A5E", "#5D6778", "#E7E2D4"

monthly_cost = sum(T["costs_monthly"].values())
weekly_cost = monthly_cost * 12 / 52
comm = T.get("commission_pct_of_ap", 0)

def derive(w):
    w = dict(w)
    w["show_rate"] = (w["showed"] / w["booked_calls"]) if w.get("booked_calls") else 0
    cost = weekly_cost + w.get("ad_spend", 0) - T["costs_monthly"].get("ad_spend", 0) * 12 / 52 if "ad_spend" in w else weekly_cost
    w["week_cost"] = cost
    w["cost_per_booked_call"] = cost / w["booked_calls"] if w.get("booked_calls") else None
    w["est_commission"] = w["annual_premium"] * comm
    return w

H = [derive(w) for w in H]
if B:
    B = derive(B)
    B["cost_per_booked_call"] = None   # no system cost before the start
recent = H[-4:]

def avg(key, rows):
    vals = [r[key] for r in rows if r.get(key) is not None]
    return sum(vals) / len(vals) if vals else None

def fmt(v, unit):
    if v is None: return "—"
    if unit == "pct": return f"{v*100:.0f}%"
    if unit == "usd": return f"${v:,.0f}"
    if unit == "minutes": return f"{v:,.0f} min"
    return f"{v:,.1f}".rstrip("0").rstrip(".")

def status(v, k):
    if v is None: return ("none", "○", "No data")
    t = k["target"]
    r = v / t if k["direction"] == "up" else (t / v if v else 9)
    if r >= 1: return ("good", "✓", "On track")
    if r >= 0.75: return ("warn", "!", "Watch")
    return ("bad", "✕", "Off track")

# ---------- KPI tiles ----------
tiles, on_track = [], 0
for k in T["kpis"]:
    v = avg(k["key"], recent)
    b = B.get(k["key"]) if B else None
    cls, icon, lab = status(v, k)
    on_track += cls == "good"
    delta = ""
    if b not in (None, 0) and v is not None:
        ch = (v - b) / b
        better = ch >= 0 if k["direction"] == "up" else ch <= 0
        delta = f'<span class="delta">{"▲" if ch >= 0 else "▼"} {abs(ch)*100:.0f}% vs before {"(better)" if better else "(worse)"}</span>'
    tiles.append(f'''<div class="tile"><div class="tl">{e(k["label"])}</div>
<div class="tv">{fmt(v, k["unit"])}</div>
<div class="tm">Target {fmt(k["target"], k["unit"])} · Before {fmt(b, k["unit"]) if B else "not recorded"}</div>
{delta}<div class="st {cls}"><b>{icon}</b> {lab}</div></div>''')

# ---------- charts ----------
def line_chart(title, series, unit, refs=(), h=240):
    """series: [(name, color, [values])]; refs: [(label, value, dash)]"""
    W, L, R, TP, BT = 720, 64, 110, 16, 34
    n = max(len(s[2]) for s in series) if series else 0
    if n == 0: return ""
    allv = [v for s in series for v in s[2] if v is not None] + [r[1] for r in refs if r[1] is not None]
    raw = max(allv + [1]) * 1.1 / 2          # two gridline steps, rounded to 1/2/2.5/5 × 10^n
    mag = 10 ** len(str(int(raw))) / 10 if raw >= 1 else 1
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    top = step * 2
    X = lambda i: L + (W - L - R) * (i / (n - 1) if n > 1 else 0.5)
    Y = lambda v: TP + (h - TP - BT) * (1 - v / top)
    g = []
    for f in (0, .5, 1):
        y = Y(top * f)
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}"/><text x="{L-10}" y="{y+5:.1f}" text-anchor="end" class="ax">{fmt(top*f, unit)}</text>')
    labels = [w["week_start"][5:] for w in H]
    for i in range(n):
        if n <= 8 or i % 2 == 0 or i == n - 1:
            g.append(f'<text x="{X(i):.1f}" y="{h-10}" text-anchor="middle" class="ax">{labels[i] if i < len(labels) else ""}</text>')
    for lab, v, dash in refs:
        if v is None: continue
        g.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="{dash}"/>'
                 f'<text x="{W-R+8}" y="{Y(v)+5:.1f}" class="ax">{e(lab)}</text>')
    for name, col, vals in series:
        pts = [(X(i), Y(v)) for i, v in enumerate(vals) if v is not None]
        g.append(f'<polyline fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>')
        for i, v in enumerate(vals):
            if v is None: continue
            g.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="{col}" stroke="#fff" stroke-width="2"/>'
                     f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="14" fill="transparent" class="hit" data-tip="{e(name)} · week of {labels[i]}: {fmt(v, unit)}"/>')
        if len(series) > 1 and pts:
            g.append(f'<text x="{pts[-1][0]+8:.1f}" y="{pts[-1][1]+5:.1f}" class="dl">{e(name)}</text>')
    legend = ""
    if len(series) > 1:
        legend = '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{e(nm)}</span>' for nm, c, _ in series) + "</div>"
    return f'<div class="chart"><h3>{e(title)}</h3>{legend}<svg viewBox="0 0 {W} {h}" role="img" aria-label="{e(title)}">{"".join(g)}</svg></div>'

def weekly(key, title, unit):
    k = next(x for x in T["kpis"] if x["key"] == key)
    refs = [("Target", k["target"], "6 4")]
    if B: refs.append(("Before", B.get(key), "2 4"))
    return line_chart(title, [(title, BLUE, [w.get(key) for w in H])], unit, refs)

cum_c, cum_k, c1, c2 = [], [], 0, 0
for w in H:
    c1 += w["est_commission"]; c2 += w["week_cost"]
    cum_c.append(c1); cum_k.append(c2)
roi_chart = line_chart("Running total: estimated commission vs. cost",
                       [("Est. commission", BLUE, cum_c), ("Cost", GOLD, cum_k)], "usd")
roi = (c1 / c2) if c2 else 0

# ---------- funnel + bottleneck ----------
stages = [("Posts", "posts_published"), ("Leads", "leads"), ("Booked", "booked_calls"),
          ("Showed", "showed"), ("Apps", "applications")]
fv = [(lab, sum(w[k] for w in recent)) for lab, k in stages]
fmax = max([v for _, v in fv] + [1])
funnel = "".join(
    f'<div class="frow"><span class="fl">{lab}</span><div class="fbar"><div style="width:{max(v/fmax*100,1.5):.1f}%" data-tip="{lab}, last 4 weeks: {v:,.0f}" class="hit2"></div></div><b>{v:,.0f}</b>'
    + (f'<small>{(v / fv[i-1][1] * 100 if fv[i-1][1] else 0):.0f}% of {fv[i-1][0].lower()}</small>' if i else '<small></small>') + '</div>'
    for i, (lab, v) in enumerate(fv))

FIX = {
    "posts_published": "Posting is behind. Approve the queue daily, or lower the weekly post target.",
    "avg_reply_minutes": "Replies are slow. Add more pre-approved replies so the Community team can answer instantly.",
    "leads": "Posts aren't turning into leads. Put a keyword CTA (\"Comment BRIEF\") on every post and remix the best hook.",
    "booked_calls": "Leads aren't booking. Send the booking link in the first DM and follow up within an hour.",
    "show_rate": "People book but don't show. Check the reminder texts are firing and confirm by text the morning of.",
    "applications": "Calls aren't becoming applications. Review call briefs and objections; use Call Lab practice.",
    "annual_premium": "Premium per app is low. Check product fit and whether you're presenting enough coverage.",
    "cost_per_booked_call": "Booked calls cost too much. Cut ad spend on weak posts or raise booking rate first.",
}
worst, worst_r = None, 9
for k in T["kpis"]:
    v = avg(k["key"], recent)
    if v is None: continue
    r = v / k["target"] if k["direction"] == "up" else (k["target"] / v if v else 9)
    if r < worst_r: worst, worst_r = k, r
fix = (f'<b>{e(worst["label"])}</b> is furthest from target ({worst_r*100:.0f}% of goal). {e(FIX.get(worst["key"], ""))}'
       if worst and worst_r < 1 else "Every target is being met. Raise the targets that are easiest to beat.")

# ---------- table view ----------
cols = [("Week of", "week_start", None), ("Posts", "posts_published", "count"), ("Views", "views", "count"),
        ("Reply time", "avg_reply_minutes", "minutes"), ("Leads", "leads", "count"), ("Booked", "booked_calls", "count"),
        ("Showed", "showed", "count"), ("Apps", "applications", "count"), ("Premium", "annual_premium", "usd"),
        ("Cost/booked", "cost_per_booked_call", "usd")]
rows = ""
if B:
    rows += "<tr class='base'>" + "".join(f"<td>{'Before (weekly avg)' if not u else fmt(B.get(k), u)}</td>" for _, k, u in cols) + "</tr>"
rows += "".join("<tr>" + "".join(f"<td>{e(w[k]) if not u else fmt(w.get(k), u)}</td>" for _, k, u in cols) + "</tr>" for w in H)
table = f"<table><tr>{''.join(f'<th>{c}</th>' for c, _, _ in cols)}</tr>{rows}</table>"

period = f"{H[0]['week_start']} to {H[-1]['week_start']} · {len(H)} weeks" if H else "No weeks logged yet"
banner = '<div class="sample">SAMPLE DATA — for layout only. Real numbers appear after your first logged week.</div>' if SAMPLE else ""

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Results Dashboard · {e(T.get("client_name",""))}</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#F7F4EC;color:{INK};font:15px/1.45 Inter,system-ui,sans-serif}}
main{{max-width:1180px;margin:auto;padding:28px 18px 60px}}
header{{background:#0B2545;color:#F7F4EC;border-radius:18px;padding:26px 28px;display:flex;flex-wrap:wrap;gap:18px;justify-content:space-between;align-items:flex-end}}
h1{{font:700 34px 'Playfair Display',serif;margin:4px 0 0}}.kick{{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#C9A227;font-weight:700}}
.verdict{{text-align:right}}.verdict .big{{font:700 40px 'Playfair Display',serif;color:#C9A227}}.verdict small{{display:block;color:#B9C2D0}}
.sample{{margin:14px 0 0;background:#FFF1C9;border:1px solid #C9A227;border-radius:10px;padding:10px 14px;font-weight:600}}
h2{{font:700 22px 'Playfair Display',serif;margin:30px 0 12px}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}
.tile{{background:#fff;border:1px solid #E3DCC8;border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:4px}}
.tl{{font-size:13px;color:{INK2};font-weight:600}}.tv{{font-size:30px;font-weight:700}}.tm{{font-size:12px;color:{MUTED}}}
.delta{{font-size:12px;color:{INK2}}}.st{{margin-top:6px;font-size:13px;font-weight:600;display:flex;gap:6px;align-items:center}}
.st b{{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;color:#fff;font-size:12px}}
.good b{{background:#2E7D4F}}.warn b{{background:#B26B00}}.bad b{{background:#B3261E}}.none b{{background:#8A8F99}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:14px}}
.chart,.panel{{background:#fff;border:1px solid #E3DCC8;border-radius:14px;padding:16px 18px}}
.chart h3,.panel h3{{margin:0 0 6px;font-size:15px}}svg{{width:100%;height:auto;display:block}}
.ax{{font-size:12px;fill:{MUTED}}}.dl{{font-size:12px;fill:{INK};font-weight:600}}
.legend{{display:flex;gap:16px;font-size:12px;color:{INK2};margin-bottom:4px}}.legend i{{display:inline-block;width:12px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}}
.frow{{display:grid;grid-template-columns:70px 1fr 60px 120px;gap:10px;align-items:center;margin:8px 0}}
.fl{{font-weight:600;font-size:13px}}.fbar{{background:#F1ECDF;border-radius:4px;height:22px}}.fbar div{{background:{BLUE};height:22px;border-radius:0 4px 4px 0}}
.frow small{{color:{MUTED};font-size:12px}}.fix{{font-size:15px;line-height:1.5}}
.roi{{font:700 34px 'Playfair Display',serif}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;font-size:13px}}
th{{background:#0B2545;color:#F7F4EC;text-align:left;padding:9px 10px;font-weight:600}}td{{padding:8px 10px;border-bottom:1px solid #EEE7D6}}
tr.base td{{background:#F1E6C2;font-weight:600}}.tablewrap{{overflow-x:auto;border-radius:14px;border:1px solid #E3DCC8}}
.note{{font-size:12px;color:{MUTED};margin-top:18px}}
#tip{{position:fixed;pointer-events:none;background:#0B2545;color:#F7F4EC;font-size:12px;padding:6px 9px;border-radius:6px;opacity:0;transition:opacity .1s}}
.hit,.hit2{{cursor:default}}
</style></head><body><main>
<header><div><div class="kick">Results dashboard · Marketing Loop</div><h1>{e(T.get("client_name",""))}</h1><small style="color:#B9C2D0">{e(period)} · last 4 weeks vs. before</small></div>
<div class="verdict"><div class="big">{on_track} of {len(T["kpis"])}</div><small>targets on track</small></div></header>
{banner}
<h2>Scorecard (average of the last 4 weeks)</h2><div class="tiles">{"".join(tiles)}</div>
<h2>Week by week</h2><div class="grid2">
{weekly("leads","New leads per week","count")}
{weekly("booked_calls","Booked callbacks per week","count")}
{weekly("applications","Applications per week","count")}
{weekly("annual_premium","Annual premium written per week","usd")}
</div>
<h2>Is it paying for itself?</h2><div class="grid2">
{roi_chart}
<div class="panel"><h3>Return on cost to date</h3><div class="roi">{roi:.1f}×</div>
<p class="fix">Estimated commission <b>${c1:,.0f}</b> vs. system cost <b>${c2:,.0f}</b> over {len(H)} weeks.</p>
<h3 style="margin-top:18px">Funnel, last 4 weeks</h3>{funnel}</div></div>
<h2>Where to fix first</h2><div class="panel fix">{fix}</div>
<h2>All weeks (table view)</h2><div class="tablewrap">{table}</div>
<p class="note">Commission is an estimate: annual premium × {comm*100:.0f}% (set in targets.json); chargebacks and actual contract rates will change it. Cost includes the monthly costs in targets.json spread evenly by week. "Before" is the 30-day baseline recorded at onboarding. Results are not guaranteed and vary by market and effort. Built {datetime.date.today().isoformat()}.</p>
</main><div id="tip"></div>
<script>
const tip=document.getElementById('tip');
document.querySelectorAll('[data-tip]').forEach(el=>{{
 el.addEventListener('mousemove',ev=>{{tip.textContent=el.dataset.tip;tip.style.left=(ev.clientX+12)+'px';tip.style.top=(ev.clientY+12)+'px';tip.style.opacity=1}});
 el.addEventListener('mouseleave',()=>tip.style.opacity=0);
}});
</script></body></html>"""

out = pathlib.Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page)
print(out)
