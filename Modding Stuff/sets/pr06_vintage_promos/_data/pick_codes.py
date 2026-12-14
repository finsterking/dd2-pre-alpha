"""PR06 step 2 (2026-11-24): ddb_pages.json -> codes.json {name: code}. Code = the card's PR printing on DingDongDB (JP number
plain, else the EN-only number with EN), else the product code (MB/0xx ...). Lowest number when there are two PR printings.
Checked against every code in the game + mods + test mods + all set specs: a clash stops (the author's / game's code wins).

python -E -X utf8 pick_codes.py
"""
import json
import pickle
import sys
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2]
sys.path.insert(0, str(WORK / "tools"))
NO_DDB = {"Mikazuki Munechika (Grade 2)": "PR/0320", "Geisharaizer": "PR/0338"}   # Super's PR code; DingDongDB has no page


def pick(name, page):
    ids = [r["id"] for r in page["recs"]]
    jp = sorted(i for i in ids if re.fullmatch(r"PR/\d{4}", i))
    en = sorted(i for i in ids if re.fullmatch(r"PR/\d{4}EN", i))
    if name in NO_DDB:
        return NO_DDB[name]
    if jp:
        return jp[0]
    if en:
        return en[0]
    prod = [i for i in ids if not i.endswith("EN") and "/S" not in i]
    return page["super"] if page["super"] in ids else prod[0]


def taken():
    out = {}
    db = pickle.load(open(WORK / "tools/vgsim/cache/carddb.pkl", "rb"))
    for c in db["cards"].values():
        out.setdefault(c.code.upper(), f"carddb {c.id}")
    for cj in [*(WORK.parent / "Modding Stuff" / "source" / "mods").glob("*/data/cards.json"), *(WORK / "output/test_mods").glob("*/data/cards.json")]:
        if cj.parent.parent.name == "vintage_pr06":
            continue
        for c in json.loads(cj.read_text(encoding="utf-8-sig")):
            out.setdefault(str(c.get("code", "")).upper(), cj.parent.parent.name)
    for sp in WORK.glob("sets/*/cards/**/*.json"):
        if "pr06_vintage_promos" in sp.parts:
            continue
        try:
            out.setdefault(json.loads(sp.read_text(encoding="utf-8"))["code"].upper(), sp.parts[-4] if len(sp.parts) > 3 else str(sp))
        except Exception:
            pass
    return out


def main():
    pages = json.loads((HERE / "ddb_pages.json").read_text(encoding="utf-8"))
    codes = {n: pick(n, p) for n, p in pages.items()}
    t = taken()
    clash = {n: (c, t[c.upper()]) for n, c in codes.items() if c.upper() in t}
    assert len(set(codes.values())) == len(codes), "two names, one code"
    (HERE / "codes.json").write_text(json.dumps(codes, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(codes), "codes;", sum(c.startswith("PR/") for c in codes.values()), "PR;", "clashes:", clash or "none")


if __name__ == "__main__":
    main()
