"""The Super mod's deck database (VGDD2Mod_decks.tsv, extracted to F:\\DD2 Super Mod Data\\features\\decks), organised:

    readable/<Format>/<clan or nation>/<era>/<boss>/<tier> - <name> [<id>] - <playable | missing N>.txt
    readable/index.html   one page: filter by text, format, clan, era, boss, tier, playable (links open the files)
    readable/INDEX.csv    the same rows for a spreadsheet

- Era = the newest card in the list (the original era split into Early BT01-03, Limit Break BT04-08, Break Ride BT09-11,
  Legion BT12-17); a list with no dated card falls back to its boss card's set. PR cards don't date a list.
- Boss = the list's key G3; bosses with fewer than 3 lists in a folder go to "Other bosses".
- Identical lists (same main deck + G zone) are one file that names every source and any other first vanguard.
- Each file is in our deck-import format (name:, first:, "count code  # name"), the same as Modding Stuff/decks/*.txt.
  "playable" = every card exists in our mod (vgsim.super_decks.matcher: code + name); then the codes are OUR codes and the
  file loads as it is. Otherwise the missing cards are listed at the top and the lines keep the Super codes.
Card data: the Super card cache (VGSIM_POOL=super build-db -> cache/carddb_super.pkl) and our card database.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.super_deck_text            # -> F:\\DD2 Super Mod Data\\features\\decks\\readable
"""
from __future__ import annotations

import collections
import csv
import html
import json
import pickle
import re
import shutil
import sys
from pathlib import Path

from . import carddb as cdb
from .super_decks import SUPER_CACHE, matcher
from .textcheck import CLANS, NATIONS

SRC = Path(r"F:\DD2 Super Mod Data\features\decks")
OUT = SRC / "readable"
CLAN_NAMES = {v: k for k, v in CLANS.items()}
# their numbers match ours only for 1-6 (checked by each group's boss cards); 7 is BanG Dream there, Touken Ranbu here
NATION_NAMES = {v: k for k, v in NATIONS.items() if v <= 6}
TIERS = {0: "top", 1: "official", 2: "player", 3: "game", 4: "composed"}
NL = "\n"
ERAS = ["1a Original - Early (BT01-03)", "1b Original - Limit Break (BT04-08)", "1c Original - Break Ride (BT09-11)",
        "1d Original - Legion (BT12-17)", "2 G era", "3 V era", "4 D era", "5 DZ era"]
# original-era sets -> sub-era index (TD / EB / FC by release window)
_ORIG = {**{f"BT{n:02d}": 0 for n in range(1, 4)}, **{f"BT{n:02d}": 1 for n in range(4, 9)},
         **{f"BT{n:02d}": 2 for n in range(9, 12)}, **{f"BT{n:02d}": 3 for n in range(12, 18)},
         **{f"TD{n:02d}": 0 for n in range(1, 5)}, **{f"TD{n:02d}": 1 for n in range(5, 9)},
         **{f"TD{n:02d}": 2 for n in range(9, 12)}, **{f"TD{n:02d}": 3 for n in range(12, 18)},
         **{f"EB{n:02d}": 1 for n in range(1, 6)}, **{f"EB{n:02d}": 2 for n in range(6, 9)},
         **{f"EB{n:02d}": 3 for n in range(9, 13)}, "FC01": 2, "FC02": 3}


def era_rank(code):
    """Era index of a card code, None when the code doesn't date a list (PR and unknown sets)."""
    c = code.upper()
    for prefix, k in (("DZ-", 7), ("D-", 6), ("V-", 5), ("G-", 4)):
        if c.startswith(prefix):
            return k
    return _ORIG.get(c.split("/")[0])


def safe(s):
    """A Windows-safe file / folder name."""
    for ch in '<>:"/\\|?*':
        s = s.replace(ch, "-")
    return " ".join(s.split()).strip(" .")[:120]


def counts(field):
    out = []
    for part in filter(None, field.split(",")):
        cid, _, n = part.partition("*")
        out.append((int(cid), int(n or 1)))
    return out


def group_of(fmt, nation, key, ids, sup):
    """Vintage: the clan of the key G3 (else the list's most common clan); Standard: the list's nation."""
    if fmt == "Vintage":
        c = sup.get(key)
        if c and c.clan in CLAN_NAMES:
            return CLAN_NAMES[c.clan]
        common = collections.Counter(sup[i].clan for i in ids if i in sup and sup[i].clan in CLAN_NAMES).most_common(1)
        return CLAN_NAMES[common[0][0]] if common else "Other"
    return NATION_NAMES.get(nation, f"Collab {nation:02d}")


def read_decks(sup):
    """{dedupe key: deck} with every source of an identical list kept."""
    decks = {}
    for fname, fmt in (("vintage.tsv", "Vintage"), ("standard.tsv", "Standard")):
        for line in (SRC / fname).read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            c = line.split("\t")
            if len(c) < 11:
                continue
            deck_id, _, tier, _, nation, key, name, ride, main_, g, source = c[:11]
            main = counts(main_)
            ride_ids = [int(x) for x in ride.split(",") if x.strip()]
            ids = [i for i, n in main for _ in range(n)]
            key = int(key or 0) or max(ids, key=lambda i: sup[i].grade if i in sup else -1, default=0)
            dk = (fmt, tuple(sorted(main)), tuple(sorted(counts(g))))      # first vanguard / ride order: variants
            d = decks.get(dk)
            entry = {"id": deck_id, "name": name, "tier": int(tier or 9), "source": source, "ride": ride_ids}
            if d is None:
                decks[dk] = {"fmt": fmt, "nation": int(nation or 0), "key": key, "main": main, "ride": ride_ids,
                             "g": counts(g), "ids": ids, "entries": [entry]}
            else:
                d["entries"].append(entry)
    for d in decks.values():
        d["entries"].sort(key=lambda e: (e["tier"], e["id"]))
        d["ride"] = d["entries"][0]["ride"]                # the best-tier source's first vanguard / ride deck
    return list(decks.values())


def deck_text(d, sup, match):
    """Our deck-import format. Playable: our codes; else their codes and a MISSING list."""
    all_ids = [i for e in d["entries"] for i in e["ride"]] + [i for i, _ in d["main"]] + [i for i, _ in d["g"]]
    got = {i: match(i) for i in set(all_ids)}
    missing = sorted({i for i, c in got.items() if c is None})

    def code(i):
        return got[i].code if got.get(i) is not None else (sup[i].code if i in sup else f"?{i}")

    def nm(i):
        return sup[i].name if i in sup else f"(unknown id {i})"
    e0 = d["entries"][0]
    lines = [f"# Super mod {d['fmt']} list - {sup[d['key']].name if d['key'] in sup else '?'}",
             f"# {'PLAYABLE in our mod (our card codes)' if not missing else f'NOT playable: {len(missing)} card(s) we do not have'}"]
    lines += [f"# MISSING: {sup[i].code if i in sup else i}  {nm(i)}" for i in missing]
    for e in d["entries"]:
        alt = "" if e["ride"] == d["ride"] else "  (other first vanguard / ride: " + ", ".join(code(i) for i in e["ride"]) + ")"
        lines.append(f"# source [{e['id']}] tier {e['tier']} ({TIERS.get(e['tier'], '?')}) {e['name']}: {e['source']}{alt}")
    if d["fmt"] == "Standard" and len(d["ride"]) > 1:
        lines.append("# ride deck: " + ", ".join(f"{code(i)} {nm(i)}" for i in d["ride"]))
    lines += [f"name: {e0['name']}", f"first: {code(d['ride'][0])}" if d["ride"] else "first:"]
    lines += [f"{n} {code(i):<14} # {nm(i)}" for i, n in d["main"]]
    if d["g"]:
        lines.append("# G zone:")
        lines += [f"# {n} {code(i):<14} {nm(i)}" for i, n in d["g"]]
    return NL.join(lines) + NL, missing


def main():
    if not SUPER_CACHE.exists():
        sys.exit("no Super card cache: run  VGSIM_POOL=super python -E -X utf8 -m vgsim build-db  first")
    sup = pickle.load(open(SUPER_CACHE, "rb"))["cards"]
    match = matcher(cdb.load_db()["cards"], sup)
    decks = read_decks(sup)
    for d in decks:
        d["group"] = group_of(d["fmt"], d["nation"], d["key"], d["ids"], sup)
        ranks = [r for r in (era_rank(sup[i].code) for i in set(d["ids"] + d["ride"]) if i in sup) if r is not None]
        boss_rank = era_rank(sup[d["key"]].code) if d["key"] in sup else None
        d["era"] = ERAS[max(ranks) if ranks else (boss_rank if boss_rank is not None else 0)]
        d["boss"] = sup[d["key"]].name if d["key"] in sup else "?"
    # collab folders are named after their most common boss
    collab = collections.defaultdict(collections.Counter)
    for d in decks:
        if d["group"].startswith("Collab"):
            collab[d["group"]][d["boss"]] += 1
    for d in decks:
        if d["group"] in collab:
            d["label"] = f"{d['group']} - {collab[d['group']].most_common(1)[0][0].split(',')[0][:40]}"
        else:
            d["label"] = d["group"]
    boss_n = collections.Counter((d["fmt"], d["label"], d["era"], d["boss"]) for d in decks)
    for fmt in ("Vintage", "Standard"):                # img/ (super_deck_art.py thumbnails) stays
        if (OUT / fmt).exists():
            shutil.rmtree(OUT / fmt)
    rows, used, shown = [], set(), []
    for d in sorted(decks, key=lambda d: (d["fmt"], d["label"], d["era"], d["boss"], d["entries"][0]["tier"])):
        text, missing = deck_text(d, sup, match)
        e0 = d["entries"][0]
        boss_dir = safe(d["boss"]) if boss_n[(d["fmt"], d["label"], d["era"], d["boss"])] >= 3 else "Other bosses"
        folder = OUT / d["fmt"] / safe(d["label"]) / d["era"] / boss_dir
        folder.mkdir(parents=True, exist_ok=True)
        tag = "playable" if not missing else f"missing {len(missing)}"
        fn = safe(f"{e0['tier']} {TIERS.get(e0['tier'], '?')} - {e0['name']} [{e0['id']}] - {tag}")
        while (folder / fn) in used:
            fn += "_"
        used.add(folder / fn)
        path = folder / f"{fn}.txt"
        path.write_text(text, encoding="utf-8")
        rows.append({"format": d["fmt"], "clan_nation": d["label"], "era": d["era"], "boss": d["boss"],
                     "tier": e0["tier"], "tier_name": TIERS.get(e0["tier"], "?"), "name": e0["name"], "id": e0["id"],
                     "sources": len(d["entries"]), "playable": not missing, "missing": len(missing),
                     "file": path.relative_to(OUT).as_posix()})
        shown.append([[[i, n] for i, n in sorted(d["main"], key=lambda x: -(sup[x[0]].grade if x[0] in sup else 0))],
                      d["ride"][0] if d["ride"] else 0, [[i, n] for i, n in d["g"]], missing,
                      [e["source"] for e in d["entries"]]])
    with open(OUT / "INDEX.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ctab = {}
    for main_, first, g, _, _ in shown:
        for i in [x[0] for x in main_ + g] + [first]:
            if i in sup and i not in ctab:
                ctab[i] = [sup[i].code, sup[i].name, sup[i].grade]
    (OUT / "index.html").write_text(index_html(rows, shown, ctab), encoding="utf-8")
    n_in = sum(len(d["entries"]) for d in decks)
    print(f"{n_in} lists -> {len(decks)} files ({n_in - len(decks)} duplicates merged), "
          f"{sum(r['playable'] for r in rows)} playable in our mod -> {OUT}")


def index_html(rows, shown, ctab):
    data = json.dumps([[r["format"], r["clan_nation"], r["era"], r["boss"], r["tier"], r["tier_name"], r["name"],
                        r["id"], r["sources"], int(r["playable"]), r["missing"], r["file"], *s]
                       for r, s in zip(rows, shown)], ensure_ascii=False, separators=(",", ":"))
    cards = json.dumps(ctab, ensure_ascii=False, separators=(",", ":"))
    return """<!doctype html><html><head><meta charset="utf-8"><title>Super mod deck lists</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--bg:#fff;--fg:#1d1d1f;--mut:#6b6b70;--line:#e3e3e8;--ok:#1a7f37;--no:#b35900;--acc:#2f5bd3}
@media (prefers-color-scheme: dark){:root{--bg:#141416;--fg:#ececf0;--mut:#9a9aa2;--line:#2c2c31;--ok:#4cc26a;--no:#e39a4b;--acc:#7da2ff}}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,Segoe UI,sans-serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 16px;z-index:1}
h1{font-size:18px;margin:0 0 8px}
.f{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
input,select{font:inherit;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:5px 8px}
#q{flex:1;min-width:200px}
#n{color:var(--mut);margin-left:auto}
table{border-collapse:collapse;width:100%}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mut);font-weight:600;font-size:12px;position:sticky;top:96px;background:var(--bg);cursor:pointer}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
.ok{color:var(--ok)}.no{color:var(--no)}.m{color:var(--mut)}
#dlg{position:fixed;inset:0;background:rgba(0,0,0,.55);display:none;z-index:5;overflow:auto;padding:24px 16px}
#dlg.on{display:block}
#box{background:var(--bg);max-width:1100px;margin:0 auto;border-radius:10px;padding:16px 18px;border:1px solid var(--line)}
#box h2{margin:0 0 4px;font-size:18px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:10px;margin-top:12px}
.c{position:relative;font-size:11px;line-height:1.25}
.c img,.c .ph{width:100%;aspect-ratio:68/95;object-fit:cover;border-radius:5px;display:block;background:var(--line)}
.c .ph{display:flex;align-items:center;justify-content:center;text-align:center;padding:6px;box-sizing:border-box;color:var(--mut)}
.c .n{position:absolute;top:4px;left:4px;background:#000c;color:#fff;font-weight:700;border-radius:4px;padding:1px 6px;font-size:13px}
.c.miss img,.c.miss .ph{outline:2px solid var(--no)}
.c .t{margin-top:3px}
.sec{margin-top:14px;font-weight:600;color:var(--mut);font-size:12px}
#x{float:right;font-size:20px;background:none;border:0;color:var(--fg);cursor:pointer}
</style></head><body>
<header><h1>Super mod deck lists</h1><div class="f">
<input id="q" placeholder="Search name, boss, id...">
<select id="fmt"><option value="">All formats</option></select>
<select id="grp"><option value="">All clans / nations</option></select>
<select id="era"><option value="">All eras</option></select>
<select id="tier"><option value="">All tiers</option></select>
<select id="pl"><option value="">Playable or not</option><option value="1">Playable in our mod</option><option value="0">Missing cards</option></select>
<span id="n"></span></div></header>
<table><thead><tr><th data-k="6">Deck</th><th data-k="3">Boss</th><th data-k="1">Clan / nation</th><th data-k="2">Era</th>
<th data-k="4">Tier</th><th data-k="9">Our mod</th><th data-k="8">Sources</th></tr></thead><tbody id="b"></tbody></table>
<div id="dlg"><div id="box"></div></div>
<script>
const D=""" + data + """;
const C=""" + cards + """;
const $=id=>document.getElementById(id);
function fill(sel,col){[...new Set(D.map(r=>r[col]))].sort().forEach(v=>{const o=document.createElement('option');o.value=v;o.textContent=v;$(sel).appendChild(o);});}
fill('fmt',0);fill('grp',1);fill('era',2);
[...new Set(D.map(r=>r[4]+' '+r[5]))].sort().forEach(v=>{const o=document.createElement('option');o.value=v.split(' ')[0];o.textContent=v;$('tier').appendChild(o);});
let sortK=null,sortD=1;
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function draw(){const q=$('q').value.toLowerCase(),f=$('fmt').value,g=$('grp').value,e=$('era').value,t=$('tier').value,p=$('pl').value;
let r=D.filter(x=>(!f||x[0]==f)&&(!g||x[1]==g)&&(!e||x[2]==e)&&(t===''||String(x[4])==t)&&(p===''||String(x[9])==p)&&(!q||(x[6]+' '+x[3]+' '+x[7]).toLowerCase().includes(q)));
if(sortK!==null)r.sort((a,b)=>(a[sortK]>b[sortK]?1:a[sortK]<b[sortK]?-1:0)*sortD);
$('n').textContent=r.length+' of '+D.length+' lists';
$('b').innerHTML=r.slice(0,1500).map(x=>'<tr><td><a href="#" data-i="'+D.indexOf(x)+'">'+esc(x[6])+'</a> <span class="m">'+esc(x[7])+'</span></td><td>'+esc(x[3])+'</td><td>'+esc(x[1])+'</td><td>'+esc(x[2])+'</td><td>'+x[4]+' '+x[5]+'</td><td class="'+(x[9]?'ok">playable':'no">missing '+x[10])+'</td><td>'+x[8]+'</td></tr>').join('')+(r.length>1500?'<tr><td colspan=7 class="m">first 1500 shown: narrow the filters</td></tr>':'');}
['q','fmt','grp','era','tier','pl'].forEach(id=>$(id).addEventListener('input',draw));
document.querySelectorAll('th').forEach(th=>th.onclick=()=>{const k=+th.dataset.k;sortD=sortK===k?-sortD:1;sortK=k;draw();});
function ph(img){const d=document.createElement('div');d.className='ph';d.textContent=img.alt;img.replaceWith(d);}
function card(i,n,miss){const c=C[i]||['?','id '+i,0];
return '<div class="c'+(miss?' miss':'')+'"><img src="img/'+i+'.jpg" loading="lazy" alt="'+esc(c[1])+'" onerror="ph(this)">'+(n?'<span class="n">'+n+'</span>':'')+'<div class="t">'+esc(c[1])+'<br><span class="m">'+esc(c[0])+' · G'+c[2]+'</span></div></div>';}
function open(k){const x=D[k],main=x[12],miss=new Set(x[15]);let tot=0;main.forEach(m=>tot+=m[1]);
let h='<button id="x" title="Close">×</button><h2>'+esc(x[6])+'</h2><div class="m">'+esc(x[3])+' · '+esc(x[1])+' · '+esc(x[2])+' · tier '+x[4]+' '+x[5]+' · '+
(x[9]?'<span class="ok">playable in our mod</span>':'<span class="no">missing '+x[10]+' card(s) (orange)</span>')+' · <a href="'+encodeURI(x[11])+'">deck file</a></div>';
if(x[13])h+='<div class="sec">First vanguard</div><div class="grid">'+card(x[13],0,miss.has(x[13]))+'</div>';
h+='<div class="sec">Main deck ('+tot+' cards)</div><div class="grid">'+main.map(m=>card(m[0],m[1],miss.has(m[0]))).join('')+'</div>';
if(x[14].length)h+='<div class="sec">G zone</div><div class="grid">'+x[14].map(m=>card(m[0],m[1],miss.has(m[0]))).join('')+'</div>';
h+='<div class="sec">Sources</div><div class="m">'+x[16].map(esc).join('<br>')+'</div>';
$('box').innerHTML=h;$('dlg').classList.add('on');$('x').onclick=close;}
function close(){$('dlg').classList.remove('on');}
$('dlg').onclick=e=>{if(e.target.id==='dlg')close();};
document.addEventListener('keydown',e=>{if(e.key==='Escape')close();});
$('b').addEventListener('click',e=>{const a=e.target.closest('a[data-i]');if(a){e.preventDefault();open(+a.dataset.i);}});
draw();
</script></body></html>
"""


if __name__ == "__main__":
    main()
