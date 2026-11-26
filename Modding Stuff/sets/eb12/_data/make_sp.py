"""EB12 SP printings S01-S14 (ids 17950+nn) and LR printings L01-L06 (ids 17970+nn) from their main printings (found by
name: DingDongDB "ck" is the Japanese code): same stats and abilities, hidden
rows included, rarity 9 (SP), their own art and illustrator. Run after apply_hand.py, so a fix to a main card reaches
its SP copy too. Self references need no change: the builder moves the rows to the new id and filter 1 matches by name.

python -E make_sp.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
ID_BASE = {"S": 9760, "L": 9780}
TD14 = HERE.parents[1] / "td14" / "cards"          # L02 / L04 Blaster Blade Seeker = TD14/005 (vintage_bt15)
SP_RARITY = 9
OUTSIDE = {"EB12/S06": ("spec", "td13/cards/*/TD13_001_*.json")}   # SP print of another mod's card: its spec is copied (kind 'spec' = glob under sets/)


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    mains = {}
    for path in [*CARDS.glob("*/*.json"), *TD14.glob("*/*.json")]:
        spec = json.loads(path.read_text(encoding="utf-8"))
        if "_printing_of" not in spec:
            mains.setdefault(spec["name"], (path, spec))
    done = []
    for code_en, recs in sorted(data.items()):
        m = re.fullmatch(r"EB12/([SL])(\d+)EN", code_en)
        if not m:
            continue
        x = next(r for r in recs if r.get("id") == code_en)
        code = code_en[:-2]
        file_code = code.replace("/", "_")
        if code in OUTSIDE:                  # printings of cards outside BT12
            kind, ref = OUTSIDE[code]
            if kind == "retail":             # no "abilities": the builder copies the game card's rows and texts
                target = CARDS / slug(x["clan"]) / f"{file_code}_{slug(x['n'])}.json"
                target.write_text(json.dumps({
                    "code": code, "id": ID_BASE + int(m.group(1)), "base": ref, "ability_table": "BT09", "name": x["n"],
                    "name_jp": x.get("nj") or x["n"], "reading_jp": x.get("nj") or x["n"], "flavor": "",
                    "illustrator": x.get("ill") or "", "art": f"../../art/printed/{file_code}_en.png",
                    "art_jp": f"../../art/printed/{file_code}_jp.png", "illust_crop": "55,8,295,270",
                    "stats": {"rarity": SP_RARITY}, "copies": 4, "_printing_of": ref, "_status": "exact"},
                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                done.append(f"{code}={ref}")
                continue
            path = next(HERE.parents[1].glob(ref))
            main = json.loads(path.read_text(encoding="utf-8"))
            path = CARDS / slug(x["clan"]) / path.name
        else:
            path, main = mains[x["n"]]
            if path.is_relative_to(TD14):
                path = CARDS / slug(x["clan"]) / path.name
        if main["name"] != x["n"]:
            raise SystemExit(f"{code}: {x['n']!r} is not {main['code']} {main['name']!r}")
        spec = {**main, "code": code, "id": ID_BASE[m.group(1)] + int(m.group(2)), "illustrator": x.get("ill") or main["illustrator"],
                "art": f"../../art/printed/{file_code}_en.png", "art_jp": f"../../art/printed/{file_code}_jp.png",
                "stats": {**main["stats"], "rarity": SP_RARITY}, "_printing_of": main["code"]}
        spec.pop("_ddb", None)
        target = path.parent / path.name.replace(main["code"].replace("/", "_"), file_code)
        target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done.append(f"{code}={main['code']}")
    print(f"{len(done)} SP / LR printings: {' '.join(done)}")


if __name__ == "__main__":
    main()
