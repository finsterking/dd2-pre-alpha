"""List every G-era spec ability that is TODO / text only (the ship gate's rules: mod_pipeline/text_only_gate.gap_kinds) and the
Super mod's row for that paragraph (card matched by name + code, B/W print letters ignored), with the numbers it uses.

cd "Modding Stuff/tools"; python -E -X utf8 g_text_only_list.py  -> output/g_text_only_20261207/text_only.tsv
"""
import json, pickle, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/mod_pipeline")]
from text_only_gate import gap_kinds, lb4_ids, load_parked   # noqa: E402

S = pickle.load(open(ROOT / "tools/vgsim/cache/carddb_super.pkl", "rb"))["cards"]
PARKED = load_parked()
LB4 = lb4_ids()


def base(code):
    return re.sub(r"[BW]$", "", code.upper())


by_name = {}
for c in S.values():
    by_name.setdefault(c.name, []).append(c)


def super_card(d):
    cands = by_name.get(d["name"], [])
    return next((c for c in cands if base(c.code) == base(d["code"])), cands[0] if cands else None)


def numbers(ab):
    """the action / condition / cost numbers a Super row uses"""
    acts, conds, costs = set(), set(), set()
    for st in ab.steps:
        conds |= {c[0] for c in st["conditions"] if c[0]}
        costs |= {c[0] for c in st["costs"] if c[0]}
        acts |= {e[0] for e in st["effects"] if e[0]}
    f = lambda s: "/".join(map(str, sorted(s)))
    return f"A {f(acts)} C {f(conds)} K {f(costs)}"


rows, sets = [], Counter()
for f in sorted((ROOT / "sets").glob("g_*/cards/*/*.json")):
    d = json.loads(f.read_text(encoding="utf8"))
    for i, kind in gap_kinds(d, LB4):
        a = d["abilities"][i]
        if kind.startswith("rough") and not re.search(r"text row|no row|no piece", str(a.get("_close", ""))):
            continue                                       # rough rows run (a labelled shortcut); these three are missing parts
        if kind.startswith("rough"):
            kind = "part missing"
        sc = super_card(d)
        sab = sc.abilities[i] if sc and i < len(sc.abilities) else None
        park = PARKED.get(f"{d['code']}#{i}", "")
        reason = (a.get("_close") or a.get("_note") or "").replace("\t", " ").replace("\n", " ")[:170]
        rows.append([f.parts[-4], d["code"], str(d["id"]), d["name"], str(i), kind,
                     f"{sc.id} {sc.code}" if sc else "-", numbers(sab) if sab else "-",
                     "parked: " + park[:80] if park else "", reason, a.get("text", "").replace("\t", " ")[:220]])
        sets[f.parts[-4]] += 1
out = ROOT / "output/g_text_only_20261207/text_only.tsv"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("set\tcode\tid\tname\tpara\tkind\tsuper_card\tsuper_row_numbers\tparked\treason\ttext\n"
               + "\n".join("\t".join(r) for r in rows), encoding="utf8")
print(len(rows), "TODO / text-only abilities on", len({r[1] for r in rows}), "cards;",
      sum(r[6] != "-" for r in rows), "with a Super card;", sum(bool(r[8]) for r in rows), "parked")

# families: the Super numbers in each row that no card in OUR pool (author + our sets) uses
A = pickle.load(open(ROOT / "tools/vgsim/cache/carddb_author.pkl", "rb"))["cards"]
ours = {"A": set(), "C": set(), "K": set()}
for c in A.values():
    for ab in c.abilities:
        for st in ab.steps:
            ours["C"] |= {x[0] for x in st["conditions"]}
            ours["K"] |= {x[0] for x in st["costs"]}
            ours["A"] |= {x[0] for x in st["effects"]}
fam = {}
for r in rows:
    if r[7] == "-":
        continue
    m = re.match(r"A (\S*) C (\S*) K (\S*)", r[7] + " ")
    new = [f"{k}{n}" for k, s in zip("ACK", m.groups()) for n in s.split("/") if n and int(n) not in ours[k]]
    fam.setdefault(" + ".join(new) or "(none new: by hand / mapping)", []).append(f"{r[1]}#{r[4]}")
famout = ROOT / "output/g_text_only_20261207/families.tsv"
famout.write_text("rows\tsuper_numbers_not_in_ours\tabilities\n" + "\n".join(
    f"{len(v)}\t{k}\t{', '.join(v)}" for k, v in sorted(fam.items(), key=lambda kv: -len(kv[1]))), encoding="utf8")
print(len(fam), "families ->", famout)
