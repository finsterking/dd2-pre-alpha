"""BT11 SP printings S01-S12 (ids 13400+nn) from their main printings (DingDongDB "ck"): same stats and abilities, hidden
rows included, rarity 9 (SP), their own art and illustrator. Run after apply_hand.py, so a fix to a main card reaches
its SP copy too. Self references need no change: the builder moves the rows to the new id and filter 1 matches by name.

python -E make_sp.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
ID_BASE = 13400
SP_RARITY = 9


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    mains = {}
    for path in CARDS.glob("*/*.json"):
        spec = json.loads(path.read_text(encoding="utf-8"))
        mains[spec["code"]] = (path, spec)
    done = []
    for code_en, recs in sorted(data.items()):
        m = re.fullmatch(r"BT11/S(\d+)EN", code_en)
        if not m:
            continue
        x = next(r for r in recs if r.get("id") == code_en)
        path, main = mains[x["ck"]]
        code = code_en[:-2]
        file_code = code.replace("/", "_")
        if main["name"] != x["n"]:
            raise SystemExit(f"{code}: {x['n']!r} is not {main['code']} {main['name']!r}")
        spec = {**main, "code": code, "id": ID_BASE + int(m.group(1)), "illustrator": x.get("ill") or main["illustrator"],
                "art": f"../../art/printed/{file_code}_en.png", "art_jp": f"../../art/printed/{file_code}_jp.png",
                "stats": {**main["stats"], "rarity": SP_RARITY}, "_printing_of": main["code"]}
        spec.pop("_ddb", None)
        target = path.parent / path.name.replace(main["code"].replace("/", "_"), file_code)
        target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done.append(f"{code}={main['code']}")
    print(f"{len(done)} SP printings: {' '.join(done)}")


if __name__ == "__main__":
    main()
