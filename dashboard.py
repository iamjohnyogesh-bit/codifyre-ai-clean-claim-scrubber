#!/usr/bin/env python3
"""Render a scrub report JSON as a polished HTML dashboard (dark/light theme).

Usage:
    python claim_scrubber.py data/sample_claims.csv --json scrub_report.json
    python dashboard.py scrub_report.json -o dashboard.html
"""

import argparse
import html
import json
from datetime import date

CSS = """
:root { --bg:#0d1117; --card:#161b22; --border:#30363d; --text:#e6edf3;
        --muted:#8b949e; --accent:#2f81f7; --good:#3fb950; --warn:#d29922; --bad:#f85149;
        --track:#21262d; }
body.light { --bg:#f6f8fa; --card:#ffffff; --border:#d0d7de; --text:#1f2328;
        --muted:#57606a; --accent:#0969da; --good:#1a7f37; --warn:#9a6700; --bad:#cf222e;
        --track:#eaeef2; }
* { box-sizing:border-box; margin:0; padding:0; }
body { background:var(--bg); color:var(--text); font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; padding:32px; transition:background .2s,color .2s; }
.wrap { max-width:1100px; margin:0 auto; }
header { display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid var(--border); padding-bottom:16px; margin-bottom:24px; }
.header-right { display:flex; align-items:center; gap:14px; }
h1 { font-size:24px; } h1 span { color:var(--accent); }
.date { color:var(--muted); font-size:13px; }
.cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:14px; margin-bottom:28px; }
.card { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:18px; }
.card .label { color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.5px; }
.card .value { font-size:28px; font-weight:700; margin-top:6px; }
.card .sub { color:var(--muted); font-size:12px; margin-top:4px; }
.good { color:var(--good); } .bad { color:var(--bad); } .warn { color:var(--warn); }
section { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:20px; margin-bottom:20px; }
h2 { font-size:16px; margin-bottom:16px; }
.bar-row { display:grid; grid-template-columns:190px 1fr 90px; align-items:center; gap:12px; margin-bottom:10px; font-size:13px; }
.bar-row .name { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.bar-track { background:var(--track); border-radius:5px; height:20px; overflow:hidden; }
.bar-fill { background:var(--accent); height:100%; border-radius:5px; }
.bar-fill.err { background:var(--bad); }
.bar-row .amt { text-align:right; color:var(--muted); }
table { width:100%; border-collapse:collapse; font-size:13px; }
th { text-align:left; color:var(--muted); font-weight:600; padding:8px 10px; border-bottom:1px solid var(--border); }
td { padding:8px 10px; border-bottom:1px solid var(--track); }
tr:last-child td { border-bottom:none; }
.tag { display:inline-block; padding:2px 8px; border-radius:10px; font-size:11px; }
.tag.e { background:rgba(248,81,73,.15); color:var(--bad); }
.tag.w { background:rgba(210,153,34,.15); color:var(--warn); }
.cols { display:grid; grid-template-columns:1fr 1fr; gap:20px; }
@media (max-width:800px){ .cols { grid-template-columns:1fr; } }
footer { color:var(--muted); font-size:12px; text-align:center; margin-top:24px; }
.theme-btn { background:var(--card); color:var(--text); border:1px solid var(--border); border-radius:8px;
             padding:7px 14px; font-size:13px; cursor:pointer; }
.theme-btn:hover { border-color:var(--accent); }

/* ---- Codifyre AI · craft pass ---------------------------------------------
   Light-first craft layer. Off-white canvas, flat white surfaces with no
   border and no shadow (separation is the surface step alone), one accent,
   Geist type with tracking that tightens as size grows, a 4/8/16/24/32/48
   spacing rhythm, pill controls, tabular numerals, visible focus.
   Codifyre name, logo and data stay as they are; only the craft changes.
   Appended after each dashboard's own CSS so it wins on equal specificity.
   -------------------------------------------------------------------------- */
:root{
  color-scheme:light;
  --canvas:#f6f6f4; --surface:#ffffff; --fill:#f0f0ee;
  --text:#0e0e0e; --secondary:#6b6b6b; --border:#e4e4e2;
  --accent:#fece00; --accent-ink:#0e0e0e; --accent-soft:rgba(254,206,0,.18);
  --ok:#1a7f37; --warn:#9a6700; --bad:#c02b1d;
  /* aliases: the dashboard CSS and markup already speak these names */
  --bg:var(--canvas); --panel:var(--surface); --panel2:var(--fill); --panel-2:var(--fill);
  --card:var(--surface); --fg:var(--text); --mut:var(--secondary); --bd:var(--border);
  --acc:var(--text); --good:var(--ok); --track:var(--fill);
  --border-subtle:var(--border); --muted:var(--secondary);
  --high:#c02b1d; --medium:#9a6700; --low:#6b6b6b;
  --brand:var(--accent); --brand-2:var(--accent);
  --radius-card:24px; --radius-pill:999px; --radius-sm:12px;
  --space-1:4px; --space-2:8px; --space-3:16px; --space-4:24px; --space-5:32px; --space-6:48px;
  --shadow:none;
  --font-sans:"Geist",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --font-mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}
body.dark{
  color-scheme:dark;
  --canvas:#0e0e0e; --surface:#161616; --fill:#1e1e1c;
  --text:#f6f6f4; --secondary:#9b9b96; --border:#2a2a28;
  --accent:#fece00; --accent-ink:#0e0e0e; --accent-soft:rgba(254,206,0,.2);
  --ok:#5fbf7a; --warn:#e0b341; --bad:#f2726a;
  --high:#f2726a; --medium:#e0b341; --low:#9b9b96;
  --shadow:none;
}
html,body{background:var(--canvas);}
body{
  font-family:var(--font-sans); font-size:16px; line-height:24px; letter-spacing:-.16px;
  color:var(--text); -webkit-font-smoothing:antialiased; text-rendering:optimizeLegibility;
  transition:background-color .2s ease,color .2s ease;
}
.wrap{max-width:1200px; margin:0 auto; padding:0 20px 96px;}
/* top bar: one hairline, generous air */
.topbar{display:flex; align-items:center; gap:12px; padding:28px 0 24px; border-bottom:1px solid var(--border); margin-bottom:48px;}
.brand{gap:12px;}
.logo{width:36px; height:36px; border-radius:12px; background:var(--accent); color:var(--accent-ink);
  font-size:16px; font-weight:600; letter-spacing:-.03em; box-shadow:none;}
.brand-name{font-size:16px; line-height:24px; font-weight:500; letter-spacing:-.03em;}
.brand-sub{font-size:13px; line-height:20px; color:var(--secondary); letter-spacing:-.13px;}
/* controls: pill, quiet hover, visible focus */
.toggle,.btn,button.toggle{
  border:1px solid var(--border); background:var(--surface); color:var(--text);
  border-radius:var(--radius-pill); padding:8px 16px; font-size:14px; line-height:20px;
  font-weight:500; letter-spacing:-.14px; font-family:inherit; cursor:pointer;
  transition:background-color .18s ease,border-color .18s ease,color .18s ease;
}
.toggle:hover,.btn:hover{background:var(--fill); border-color:var(--border);}
:focus-visible{outline:2px solid var(--accent); outline-offset:2px; border-radius:12px;}
/* display and section type: weight 500, tracking tightens with size */
h1{font-size:clamp(2rem,4.4vw,3.25rem); line-height:1.05; font-weight:500; letter-spacing:-.04em; margin:0 0 12px;}
.sub{color:var(--secondary); font-size:16px; line-height:24px; letter-spacing:-.16px; margin:0 0 32px; font-variant-numeric:tabular-nums;}
section{margin-bottom:48px;}
section>h2,section h2{font-size:1.5rem; line-height:1.15; font-weight:500; letter-spacing:-.03em;
  text-transform:none; color:var(--text); margin:0 0 20px;}
h3{font-size:17px; line-height:24px; font-weight:500; letter-spacing:-.03em;}
a{color:inherit; text-decoration:underline; text-underline-offset:3px; text-decoration-thickness:1px;
  text-decoration-color:var(--border);}
a:hover{text-decoration-color:var(--text);}
/* stat cards: flat white on off-white, no border, no shadow */
.grid{display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; margin-bottom:48px;}
@media (max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
.card,.panel,.group,.issue,.day,.stat{
  background:var(--surface); border:none; border-radius:var(--radius-card); box-shadow:none;
}
.card{padding:24px 24px 22px;}
.card .k{font-size:11px; line-height:16px; font-weight:600; text-transform:uppercase; letter-spacing:.09em; color:var(--secondary);}
.card .v{font-size:2rem; line-height:1.1; font-weight:500; letter-spacing:-.03em; margin:12px 0 4px; font-variant-numeric:tabular-nums;}
.card .n{font-size:13px; line-height:20px; color:var(--secondary); letter-spacing:-.13px; overflow-wrap:anywhere;}
/* panels */
.panel{overflow:hidden; margin-bottom:16px;}
.panel h3{margin:0; padding:20px 24px; background:transparent; border-bottom:1px solid var(--border);
  display:flex; gap:12px; align-items:center; flex-wrap:wrap;}
.panel h3 .muted{color:var(--secondary); font-weight:400; font-size:13px; line-height:20px; letter-spacing:-.13px;}
/* tables: hairline rows, tabular figures, no vertical rules */
table{width:100%; border-collapse:collapse; font-size:14px; line-height:22px;}
th,td{text-align:left; padding:12px 24px; border-bottom:1px solid var(--border); white-space:nowrap;
  font-variant-numeric:tabular-nums;}
th{background:transparent; color:var(--secondary); font-size:11px; line-height:16px; font-weight:600;
  text-transform:uppercase; letter-spacing:.09em; border-bottom:1px solid var(--border);}
tbody tr{transition:background-color .15s ease;}
tbody tr:hover td{background:var(--fill);}
tbody tr:last-child td{border-bottom:none;}
.mono,code,pre{font-family:var(--font-mono);}
td.mono{font-size:13px; letter-spacing:-.1px;}
.note{padding:12px 24px; color:var(--secondary); font-size:13px; line-height:20px; letter-spacing:-.13px;
  border-top:1px solid var(--border);}
.panel>.note:first-child{border-top:none;}
.sample{border-top:1px solid var(--border);}
/* pills */
.tag,.badge,.chip{display:inline-flex; align-items:center; height:22px; padding:0 10px;
  border-radius:var(--radius-pill); border:none; background:var(--fill); color:var(--text);
  font-size:11px; line-height:16px; font-weight:500; letter-spacing:.02em; text-transform:none;}
.tag.pk{background:var(--accent); color:var(--accent-ink); font-weight:600; letter-spacing:.04em;}
.badge.high{background:rgba(192,43,29,.12); color:var(--high);}
.badge.medium{background:rgba(154,103,0,.12); color:var(--medium);}
.badge.low{background:var(--fill); color:var(--secondary);}
.chip{background:var(--fill); color:var(--text);}
.null{color:var(--secondary); font-style:normal;}
.scroll{overflow-x:auto;}
.track,.bar,.meter{border-radius:var(--radius-pill); background:var(--fill); overflow:hidden;}
.track>i,.bar>i,.meter>i{border-radius:var(--radius-pill);}
footer{border-top:1px solid var(--border); color:var(--secondary); font-size:13px; line-height:20px;
  letter-spacing:-.13px; padding-top:24px; margin-top:8px;}
.empty,.empty-state{color:var(--secondary); padding:24px;}
@media (max-width:640px){
  .wrap{padding:0 16px 64px;}
  .topbar{padding:20px 0 16px; margin-bottom:32px;}
  .grid{grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; margin-bottom:32px;}
  .card{padding:20px; border-radius:20px;}
  .card .v{font-size:1.65rem; margin:8px 0 2px;}
  .panel{border-radius:20px;}
  .panel h3{padding:16px;}
  th,td{padding:10px 16px;}
  .note{padding:10px 16px;}
  section{margin-bottom:32px;}
}
@media (prefers-reduced-motion:reduce){*{transition:none !important; animation:none !important;}}

/* ---- craft bridge: this dashboard's own layout, wearing the craft tokens --- */
body{padding:0; background:var(--canvas);}
header{max-width:1200px; margin:0 auto 48px; padding:28px 20px 24px; border-bottom:1px solid var(--border);
  display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;}
main{max-width:1200px; margin:0 auto; padding:0 20px 96px;}
h1{font-size:clamp(1.75rem,3.6vw,2.5rem); font-weight:500; letter-spacing:-.04em; margin:0;}
h1 span{color:var(--secondary);}
h2{font-size:1.125rem; line-height:1.3; font-weight:500; letter-spacing:-.02em; text-transform:none;
  color:var(--text); margin:0 0 16px;}
section{background:var(--surface); border:none; border-radius:24px; padding:24px; margin-bottom:16px;}
.card{background:var(--surface); border:none; border-radius:24px; padding:24px; box-shadow:none;}
.card .label,.card .k{font-size:11px; line-height:16px; font-weight:600; text-transform:uppercase;
  letter-spacing:.09em; color:var(--secondary);}
.card .value,.kpi b{display:block; font-size:2rem; line-height:1.1; font-weight:500; letter-spacing:-.03em;
  margin-top:12px; font-variant-numeric:tabular-nums;}
.card .sub,.card .n{font-size:13px; line-height:20px; color:var(--secondary); margin-top:4px;}
button,.theme-btn{border:1px solid var(--border); background:var(--surface); color:var(--text);
  border-radius:var(--radius-pill); padding:8px 16px; font-family:var(--font-sans); font-size:14px;
  line-height:20px; font-weight:500; letter-spacing:-.14px; cursor:pointer;}
button:hover,.theme-btn:hover{background:var(--fill); border-color:var(--border); color:var(--text);}
th,td{padding:12px 16px;}
th{font-size:11px; text-transform:uppercase; letter-spacing:.09em; color:var(--secondary); font-weight:600;
  background:transparent; border-bottom:1px solid var(--border);}
td{border-bottom:1px solid var(--border);}
.bar-track,.track{background:var(--fill); border-radius:var(--radius-pill); height:8px; overflow:hidden;}
.bar-fill{background:var(--text); border-radius:var(--radius-pill); height:100%;}
.bar-fill.err{background:var(--bad);}
.bar-row{font-size:13px; letter-spacing:-.13px;}
.col i{background:var(--text); border-radius:6px 6px 0 0;}
.col .o i{background:var(--warn);}
.col .r i{background:var(--bad);}
.col small{color:var(--secondary);}
.tag,.badge{border-radius:var(--radius-pill); padding:2px 10px; font-size:11px; font-weight:500; text-transform:none;}
.muted,.date{color:var(--secondary);}
.expr{background:var(--fill); border-radius:16px;}
footer{max-width:1200px; margin:0 auto; padding:24px 20px 64px; border-top:1px solid var(--border);
  color:var(--secondary); font-size:13px; line-height:20px; text-align:left;}
@media (max-width:640px){
  header{padding:20px 16px 16px; margin-bottom:32px;}
  main{padding:0 16px 64px;}
  section,.card{border-radius:20px; padding:20px;}
  footer{padding:20px 16px 48px;}
}

/* page head: the reference puts a big display line under the top bar */
.spacer{flex:1;}
.pagehead{grid-column:1/-1; margin:0 0 16px;}
.pagehead h1{margin:0 0 8px;}
.pagehead .sub{margin:0;}
header .brand .logo{width:36px;height:36px;}

/* logo chip and grid alignment */
.logo{flex:0 0 auto; display:flex; align-items:center; justify-content:center; width:36px; height:36px;}
main{align-items:start;}
.brand{align-items:center;}

/* top bar, logo chip, grid and bar rows */
.brand{display:flex; align-items:center; gap:12px;}
.logo{display:flex; align-items:center; justify-content:center; flex:0 0 auto; width:36px; height:36px; line-height:1;}
main{align-items:start;}
.bar-row{grid-template-columns:minmax(160px,240px) 1fr 100px;}
.bar-row .name{white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}

/* charts: let the column labels sit above the bars without colliding */
.col{height:auto; min-height:180px; padding-top:8px;}
.col div{height:auto;}
.col small{display:block; font-size:12px; line-height:16px; color:var(--secondary); margin:2px 0;}

/* grid items shrink so wide tables scroll inside their card instead of widening the page */
main>*{min-width:0;}
section{min-width:0;}
.scroll{max-width:100%;}
@media (max-width:640px){
  th,td{white-space:normal; padding:10px 12px;}
  .card,.panel,section{border-radius:18px;}
}
"""

THEME_SCRIPT = """
(function(){var KEY='codifyre-clean-claim-theme';var btn=document.getElementById('theme-toggle');
if(!btn)return;
try{if(window.localStorage.getItem(KEY)==='dark'){document.body.classList.add('dark');}}catch(e){}
function label(){btn.textContent=document.body.classList.contains('dark')?'Light mode':'Dark mode';}
label();
btn.addEventListener('click',function(){var dark=document.body.classList.toggle('dark');
try{window.localStorage.setItem(KEY,dark?'dark':'light');}catch(e){}label();});})();
"""

RULE_NAMES = {
    "REQ": "Missing required fields", "NPI": "Invalid NPI", "DATE": "Bad dates",
    "TF": "Timely filing", "CODE": "Code format", "MOD": "Modifier issues",
    "NCCI": "Bundling conflicts", "POS": "POS/code mismatch", "UNIT": "Units",
    "LCD": "LCD necessity", "ICDX": "ICD-10 exclusions",
    "CHG": "Charges", "SEX": "Sex-specific conflict", "COB": "Coordination of benefits",
    "DUP": "Duplicates",
}


def esc(s):
    return html.escape(str(s))


def money(v):
    return f"${v:,.2f}"


def bars(rows, label_key, count_key, money_key=None, err=False):
    if not rows:
        return "<p>No data.</p>"
    peak = max(r[count_key] for r in rows) or 1
    out = []
    for r in rows:
        pct = max(2, round(100 * r[count_key] / peak))
        label = esc(r[label_key])
        amt = money(r[money_key]) if money_key else str(r[count_key])
        cls = "bar-fill err" if err else "bar-fill"
        out.append(
            f'<div class="bar-row"><div class="name">{label}</div>'
            f'<div class="bar-track"><div class="{cls}" style="width:{pct}%"></div></div>'
            f'<div class="amt">{amt}</div></div>'
        )
    return "\n".join(out)


def render(payload, generated=None):
    generated = generated or date.today().isoformat()
    s = payload["summary"]
    claims = payload.get("claims", [])

    cards = [
        ("Claims scrubbed", str(s["claims_scrubbed"]), "", ""),
        ("Clean claim rate", f'{s["clean_rate_pct"]}%',
         f'{s["clean_claims"]} of {s["claims_scrubbed"]} clean', "good"),
        ("Flagged claims", str(s["claims_flagged"]), "", "warn"),
        ("Errors / warnings", f'{s["errors"]} / {s["warnings"]}', "", "bad"),
        ("Billed $ at risk", money(s["billed_at_risk"]), "claims with errors", "bad"),
    ]
    cards_html = "\n".join(
        f'<div class="card"><div class="label">{esc(l)}</div>'
        f'<div class="value {c}">{esc(v)}</div><div class="sub">{esc(sub)}</div></div>'
        for l, v, sub, c in cards
    )

    rule_rows = [{"rule": RULE_NAMES.get(r["rule"], r["rule"]), "count": r["count"]}
                 for r in s.get("findings_by_rule", [])]
    payer_rows = s.get("error_dollars_by_payer", [])

    flagged = [c for c in claims if c["findings"]][:15]
    table_rows = "\n".join(
        f'<tr><td>{esc(c["claim_id"])}</td><td>{esc(c["payer"])}</td>'
        f'<td>{esc(c["cpt"])}</td><td>{money(c["billed_amount"])}</td>'
        f'<td><span class="tag {"e" if any(f["severity"]=="error" for f in c["findings"]) else "w"}">'
        f'{"error" if any(f["severity"]=="error" for f in c["findings"]) else "warning"}</span></td>'
        f'<td>{esc(c["findings"][0]["message"])}</td></tr>'
        for c in flagged
    )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Codifyre AI - Clean Claim Scrubber Dashboard</title>
<style>{CSS}</style></head><body><div class="wrap">
<header><div class="brand"><div class="logo">C</div><div><div class="brand-name">Codifyre AI</div><div class="brand-sub">Clean Claim Scrubber</div></div></div><div class="spacer"></div><button class="toggle" id="theme-toggle" type="button">Dark mode</button></header><div class="pagehead"><h1>Clean claim scrub</h1><p class="sub">Generated {esc(generated)}</p></div>
<div class="cards">{cards_html}</div>
<div class="cols">
<section><h2>Findings by rule</h2>{bars(rule_rows, "rule", "count")}</section>
<section><h2>Error dollars by payer</h2>{bars(payer_rows, "payer", "billed_amount", money_key="billed_amount", err=True)}</section>
</div>
<section><h2>Flagged claims</h2>
<table><tr><th>Claim</th><th>Payer</th><th>CPT</th><th>Billed</th><th>Severity</th><th>First finding</th></tr>
{table_rows}</table></section>
<footer>Built by Codifyre AI &middot; github.com/iamjohnyogesh-bit/codifyre-ai-clean-claim-scrubber</footer>
</div><script>{THEME_SCRIPT}</script></body></html>"""


def main():
    parser = argparse.ArgumentParser(description="Render scrub report JSON as an HTML dashboard")
    parser.add_argument("json_path", help="JSON from claim_scrubber.py --json")
    parser.add_argument("-o", "--out", default="dashboard.html")
    args = parser.parse_args()
    with open(args.json_path, encoding="utf-8") as fh:
        payload = json.load(fh)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(render(payload))
    print(f"dashboard written to {args.out}")


if __name__ == "__main__":
    main()
