"""Watch folder organizer: one sub-folder per AI (the deck tag in the page name: t_fenrir, m_kouen, r720, ...) with its fight
pages (.html viewer + .txt log), only index.html outside, and the index draws charts per AI (win rate, by seat, turns,
the watch scan's findings per fight). Works on a folder written by a watcher such as output/rp_vintage_decks_20261202/
tools/watch.py (flat <ai>_<n>[sS]_vs_<opponent>.html / .txt + a flat index.html listing the current pass).

    python -E -X utf8 -m vgsim.watch_index <watch folder>

Current pass = the pages the flat index.html links (a fresh watcher run); older pages go to <ai>/older/ and are counted
apart. Run again after every watcher run (watch.py can call organize(WATCH) last). Nothing is deleted.
"""
from __future__ import annotations

import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

STEM = re.compile(r"^(?P<ai>.+?)_(?P<n>\d+)(?:s\d+)?_vs_(?P<opp>.+)$")
META = re.compile(r'"meta":(\{[^{}]*\})')
FIGHTER = {"t": "Tristen", "m": "Matt", "h": "Hao", "r": "Leon"}
COLOR = {"Tristen": "#e6a23c", "Matt": "#4f8ef7", "Hao": "#c45bd6", "Leon": "#36b37e"}


def _fight(page: Path, ai: str) -> dict:
    """one fight from its viewer page (meta) and log (.txt header + scan lines)"""
    head = page.read_bytes()[:400000].decode("utf-8", "replace")   # the data blob starts with meta
    m = META.search(head)
    meta = json.loads(m.group(1)) if m else {}
    decks = meta.get("decks", ["", ""])
    seat = 0 if decks[0] == ai else 1 if decks[1] == ai else None
    txt = page.with_suffix(".txt")
    scans, who, title = Counter(), FIGHTER.get(ai[0], "?"), ai
    if txt.exists():
        first = txt.read_text(encoding="utf-8", errors="replace").splitlines()[:60]
        if first and first[0].startswith("# "):
            hd = re.match(r"# (\S+) (.+?) = P(\d) \((WON|lost)\) vs (.+)", first[0])
            if hd:
                who, title, seat = hd[1], hd[2], int(hd[3]) - 1
        scans.update(ln.split(":")[1].split()[0] for ln in first if ln.startswith("# scan:"))
    won = None if seat is None or "winner" not in meta else meta["winner"] == seat
    return {"page": page.name, "ai": ai, "who": who, "title": title, "seat": seat, "won": won,
            "turns": meta.get("turns"), "opp": STEM.match(page.stem)["opp"], "scans": dict(scans), "txt": txt.exists(),
            "first": meta.get("first") == seat if seat is not None else None}


def _move(f: Path, dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    if f.exists():
        f.replace(dest / f.name)


def organize(watch) -> Path:
    watch = Path(watch)
    idx = watch / "index.html"
    flat_html = [p for p in watch.glob("*.html") if p.name != "index.html" and STEM.match(p.stem)]
    if flat_html:                                        # a watcher run left flat pages: file them
        listed = set(re.findall(r'href="([^"/]+\.html)"', idx.read_text(encoding="utf-8"))) if idx.exists() else set()
        current = {p.name for p in flat_html if p.name in listed} or {p.name for p in flat_html}
        for ai in {STEM.match(p.stem)["ai"] for p in flat_html if p.name in current}:   # this pass replaces the AI's last one
            for old in (watch / ai).glob("*.html"):
                for f in (old, old.with_suffix(".txt")):
                    _move(f, watch / ai / "older")
        for p in flat_html:
            ai = STEM.match(p.stem)["ai"]
            dest = watch / ai if p.name in current else watch / ai / "older"
            for f in (p, p.with_suffix(".txt")):
                _move(f, dest)
        for t in watch.glob("*.txt"):                    # logs whose page is gone
            if STEM.match(t.stem):
                _move(t, watch / STEM.match(t.stem)["ai"] / "older")
    for extra in [p for p in watch.iterdir() if p.is_file() and p.name != "index.html"]:
        _move(extra, watch / "_files")                   # scans, traces, helper files: only the index stays outside
    fights, older = [], Counter()
    for d in sorted(p for p in watch.iterdir() if p.is_dir() and not p.name.startswith("_")):
        for page in sorted(d.glob("*.html")):
            if STEM.match(page.stem):
                fights.append(_fight(page, d.name))
        older[d.name] = len(list((d / "older").glob("*.html")))
    idx.write_text(index_html(fights, older), encoding="utf-8")
    return idx


# ---------------------------------------------------------------- the page
def _bars(rows, vmax, fmt, unit=""):
    """horizontal bar chart as inline SVG: rows = [(label, value, colour, title)]"""
    w, lh, lw = 560, 22, 230
    h = lh * len(rows) + 8
    out = [f'<svg viewBox="0 0 {w} {h}" class="chart" role="img">']
    for k, (lab, v, col, tip) in enumerate(rows):
        y = 4 + k * lh
        bw = 0 if v is None or not vmax else max(1.5, (w - lw - 60) * v / vmax)
        out.append(f'<text x="{lw - 8}" y="{y + 15}" text-anchor="end" class="lab">{html.escape(lab)}</text>'
                   f'<rect x="{lw}" y="{y + 3}" width="{bw:.1f}" height="{lh - 7}" rx="3" fill="{col}"><title>{html.escape(tip)}</title></rect>'
                   f'<text x="{lw + bw + 6:.1f}" y="{y + 15}" class="val">{"–" if v is None else fmt(v)}{unit}</text>')
    return "".join(out) + "</svg>"


def _pct(a, b):
    return None if not b else 100 * a / b


def index_html(fights, older) -> str:
    by_ai = defaultdict(list)
    for f in fights:
        by_ai[f["ai"]].append(f)
    ais = sorted(by_ai, key=lambda a: ("tmhr".find(a[0]) if a[0] in "tmhr" else 9, a))
    col = lambda a: COLOR.get(FIGHTER.get(a[0], ""), "#8a94a6")   # noqa: E731
    short = lambda t: re.sub(r"^\d+\s+|\s*\(vintage\)$", "", t.split(": ")[-1])[:24]   # noqa: E731  ("recipe 720: 720 X (vintage)")
    name = lambda a: f"{by_ai[a][0]['who']} · {short(by_ai[a][0]['title'])}"   # noqa: E731
    decided = lambda fs: [f for f in fs if f["won"] is not None]   # noqa: E731
    tot = decided(fights)
    win_rows = [(name(a), _pct(sum(f["won"] for f in decided(by_ai[a])), len(decided(by_ai[a]))), col(a),
                 f"{sum(f['won'] for f in decided(by_ai[a]))} / {len(decided(by_ai[a]))} won") for a in ais]
    seat_rows = []
    for a in ais:
        for s in (0, 1):
            fs = [f for f in decided(by_ai[a]) if f["seat"] == s]
            seat_rows.append((f"{name(a)} · P{s + 1}", _pct(sum(f["won"] for f in fs), len(fs)), col(a) if s == 0 else col(a) + "99",
                              f"player {s + 1}: {sum(f['won'] for f in fs)} / {len(fs)}"))
    turn_rows = []
    for a in ais:
        for ok, lab in ((True, "won"), (False, "lost")):
            ts = [f["turns"] for f in by_ai[a] if f["won"] is ok and f["turns"]]
            turn_rows.append((f"{name(a)} · {lab}", sum(ts) / len(ts) if ts else None, col(a) if ok else "#d9534f",
                              f"{len(ts)} fights {lab}"))
    kinds = sorted({k for f in fights for k in f["scans"]})
    scan_rows = [(name(a), sum(sum(f["scans"].values()) for f in by_ai[a]) / len(by_ai[a]), col(a),
                  ", ".join(f"{k} {sum(f['scans'].get(k, 0) for f in by_ai[a])}" for k in kinds)) for a in ais]
    fighters = Counter(f["who"] for f in tot)
    fw = Counter(f["who"] for f in tot if f["won"])
    fighter_rows = [(w, _pct(fw[w], fighters[w]), COLOR.get(w, "#8a94a6"), f"{fw[w]} / {fighters[w]} won") for w in sorted(fighters)]
    kind_tab = "".join(f"<tr><td>{html.escape(name(a))}</td>" + "".join(
        f"<td>{sum(f['scans'].get(k, 0) for f in by_ai[a]) / len(by_ai[a]):.2f}</td>" for k in kinds) + "</tr>" for a in ais)
    sections = []
    for a in ais:
        rows = "".join(
            f"<tr class=\"{'w' if f['won'] else 'l' if f['won'] is False else ''}\"><td>P{'?' if f['seat'] is None else f['seat'] + 1}"
            f"{' · first' if f['first'] else ''}</td><td>{html.escape(f['opp'])}</td><td>{'won' if f['won'] else 'lost' if f['won'] is False else '?'}</td>"
            f"<td>{f['turns'] or ''}</td><td>{sum(f['scans'].values()) or ''}</td><td><a href=\"{a}/{f['page']}\">watch</a>"
            + (f" · <a href=\"{a}/{f['page'][:-5]}.txt\">log</a>" if f["txt"] else "") + "</td></tr>" for f in by_ai[a])
        w = sum(1 for f in by_ai[a] if f["won"])
        sections.append(f'<details><summary><span class="sw" style="background:{col(a)}"></span><b>{html.escape(name(a))}</b>'
                        f'<span class="dim">{a}/ · {w} / {len(by_ai[a])} won{f" · {older[a]} older pages in {a}/older" if older.get(a) else ""}</span></summary>'
                        f'<table><tr><th>seat</th><th>opponent</th><th>result</th><th>turns</th><th>scan hits</th><th></th></tr>{rows}</table></details>')
    won_all = sum(1 for f in tot if f["won"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>RP CPU fights</title><style>
:root{{--bg:#0f1319;--fg:#e6e9ee;--dim:#8a94a6;--card:#171c24;--line:#2a3240}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#f6f7f9;--fg:#1d232c;--dim:#5d6878;--card:#fff;--line:#dde2ea}}}}
body{{background:var(--bg);color:var(--fg);font:15px system-ui,sans-serif;margin:0;padding:16px;max-width:1180px;margin-inline:auto}}
h1{{margin:4px 0 2px}} .dim{{color:var(--dim);font-size:13px;margin-left:8px}} .kpis{{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:120px}} .kpi b{{display:block;font-size:24px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:14px}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}} .box h2{{font-size:15px;margin:2px 0 6px}}
.chart{{width:100%;height:auto}} .lab{{fill:var(--fg);font-size:12px}} .val{{fill:var(--dim);font-size:12px}}
details{{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:8px 0;padding:6px 10px}} summary{{cursor:pointer}}
.sw{{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:8px}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:6px}} td,th{{padding:4px 8px;border-bottom:1px solid var(--line);text-align:left}}
tr.w td:nth-child(3){{color:#36b37e}} tr.l td:nth-child(3){{color:#d9534f}} a{{color:#4f8ef7}} .scroll{{overflow-x:auto}}
</style></head><body>
<h1>RP CPU fights to watch</h1><div class="dim" style="margin:0">Our trained AIs vs the install's vintage CPU decks (their own AI). vgsim fights, not the game. Each AI's pages are in its own folder.</div>
<div class="kpis"><div class="kpi"><b>{len(fights)}</b>fights</div><div class="kpi"><b>{_pct(won_all, len(tot)) or 0:.0f}%</b>won overall</div>
<div class="kpi"><b>{len(ais)}</b>AIs</div><div class="kpi"><b>{sum(older.values())}</b>older pages kept</div></div>
<div class="grid">
<div class="box"><h2>Win rate per AI</h2>{_bars(win_rows, 100, lambda v: f"{v:.0f}", "%")}</div>
<div class="box"><h2>Win rate per fighter</h2>{_bars(fighter_rows, 100, lambda v: f"{v:.0f}", "%")}</div>
<div class="box"><h2>Win rate by seat (player 1 / player 2)</h2>{_bars(seat_rows, 100, lambda v: f"{v:.0f}", "%")}</div>
<div class="box"><h2>Average turns (won / lost)</h2>{_bars(turn_rows, max([r[1] for r in turn_rows if r[1]] or [1]), lambda v: f"{v:.1f}")}</div>
<div class="box"><h2>Watch-scan hits per fight (moves a player would not make)</h2>{_bars(scan_rows, max([r[1] for r in scan_rows] or [1]) or 1, lambda v: f"{v:.2f}")}
<div class="scroll"><table><tr><th>AI</th>{''.join(f'<th>{html.escape(k)}</th>' for k in kinds)}</tr>{kind_tab}</table></div></div>
</div>
<h2 style="margin-top:22px">Fights by AI</h2>{''.join(sections)}
</body></html>
"""


if __name__ == "__main__":
    print(organize(sys.argv[1] if len(sys.argv) > 1 else "."))
