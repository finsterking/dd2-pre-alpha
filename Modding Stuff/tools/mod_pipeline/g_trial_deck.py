"""Printed trial / legend deck list of a G-era product from the DD2 Super mod's deck database (2026-11-13; the Cardfight wiki
answers HTTP 402): its list "prem-P8-<SET>" (50 main cards + the G zone) -> sets/<FOLDER>/decks/<file>.txt in our deck format
(vgsim_fights reads sets/<FOLDER>/decks). The first vanguard is the grade 0 with Forerunner, else the first grade 0.

cd "Modding Stuff/tools" && python -E -X utf8 mod_pipeline/g_trial_deck.py SET FOLDER FILE "TITLE"
    e.g. G-TD05 g_td05_fateful_star_messiah g_td05_link_joker "G-TD05 Fateful Star Messiah"
"""
import json
import pickle
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WORK / "tools"))
TSV = Path(r"F:\DD2 Super mod\VGDD2Mod_decks.tsv")


def main():
    set_code, folder, file, title = sys.argv[1:5]
    sup = pickle.load(open(WORK / "tools" / "vgsim" / "cache" / "carddb_super.pkl", "rb"))["cards"]
    lists = {ln.split("\t")[0]: ln for ln in TSV.read_text(encoding="utf-8").splitlines()}
    key = next((k for k in (f"prem-P{n}-{set_code}" for n in range(8, 13)) if k in lists), None)   # P8 2015, P9 / P10 2016 (G-LD02, G-TD10), ...
    if key is None:
        sys.exit(f"no prem-P8..P12-{set_code} list in {TSV}")
    row = lists[key]
    counts = [(sup[int(p.split("*")[0])], int(p.split("*")[1])) for p in row.replace("\t", ",").split(",") if "*" in p]
    specs = {}
    for p in (WORK / "sets" / folder / "cards").glob("*/*.json"):
        s = json.loads(p.read_text(encoding="utf-8"))
        specs[s["code"]] = s
    main_, gzone = [], []
    for c, n in counts:
        code = c.code.upper()
        if code not in specs:                                  # their list may hold a later reprint (D-SS04/001): by name
            code = next((k for k, s in specs.items() if s["name"] == c.name and "/S" not in k), code)
        if code not in specs:
            sys.exit(f"{code} ({c.name}) is not a spec of {folder}")
        (gzone if specs[code]["stats"]["type"] == 22 else main_).append((code, n))
    total = sum(n for _, n in main_)
    assert total == 50, f"{set_code}: {total} main cards"
    g0 = [c for c, _ in main_ if specs[c]["stats"]["grade"] == 0]
    first = next((c for c in g0 if any("Forerunner" in a["text"] for a in specs[c]["abilities"])), g0[0])
    out = [f"# {title}: the printed deck (copy counts from the DD2 Super mod deck list {key}), 50 main + "
           f"{sum(n for _, n in gzone)} G units", f"name: {set_code} (trial deck)", f"first: {first}"]
    out += [f"{n} {c}  # {specs[c]['name']}" for c, n in sorted(main_)]
    if gzone:
        out += ["# G zone"] + [f"{n} {c}  # {specs[c]['name']}" for c, n in sorted(gzone)]
    target = WORK / "sets" / folder / "decks" / f"{file}.txt"
    target.parent.mkdir(exist_ok=True)
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{target.relative_to(WORK)}: {total} main + {sum(n for _, n in gzone)} G, first {first}")


if __name__ == "__main__":
    main()
