"""EB10 printings from the B prints (EB10/NNNB, make_specs.py): every card's W print EB10/NNNW (id 16900+N) and the SP prints
EB10/SnnB / SnnW (ids 16860+nn / 16960+nn) of EB10's own cards (found by name; DingDongDB "ck" is the JP code). Same stats and
abilities, hidden rows included; their own art and illustrator; SP rarity 9. Run after apply_hand.py, so a fix to a B print
reaches its copies too. Self references need no change: the builder moves the rows to the new id and filter 1 matches by name
(the game counts copies by name too, so a B and a W print share the four copies).

python -E make_sp.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
ID_BASE = {("", "B"): 16800, ("", "W"): 16900, ("S", "B"): 16860, ("S", "W"): 16960}
SP_RARITY = 9


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    mains = {}
    for path in CARDS.glob("*/*.json"):
        spec = json.loads(path.read_text(encoding="utf-8"))
        if "_printing_of" not in spec:
            mains[spec["name"]] = (path, spec)
    done = []
    for code_en, recs in sorted(data.items()):
        m = re.fullmatch(r"EB10/(S?)(\d+)EN-([BW])", code_en)
        if not m or (not m.group(1) and m.group(3) == "B"):        # the B prints are the main specs
            continue
        sp, num, colour = m.groups()
        x = next(r for r in recs if r.get("id") == code_en)
        path, main = mains[x["n"]]
        code = f"EB10/{sp}{num}{colour}"
        file_code = code.replace("/", "_")
        spec = {**main, "code": code, "id": ID_BASE[sp, colour] + int(num), "illustrator": x.get("ill") or main["illustrator"],
                "art": f"../../art/printed/{file_code}_en.png", "art_jp": f"../../art/printed/{file_code}_jp.png",
                "stats": {**main["stats"], **({"rarity": SP_RARITY} if sp else {})}, "_printing_of": main["code"]}
        spec.pop("_ddb", None)
        target = path.parent / path.name.replace(main["code"].replace("/", "_"), file_code)
        target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done.append(code)
    print(f"{len(done)} W / SP printings: {' '.join(done)}")


if __name__ == "__main__":
    main()
