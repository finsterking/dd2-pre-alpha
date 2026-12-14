"""G-CB05 SP printings S01-S12 (ids 24660+nn) from their main printings (found by name): same stats and abilities, hidden
rows included, rarity 9 (SP), their own art and illustrator. Run after apply_hand.py (run_set step make_sp), so a fix to a
main card reaches its SP copy too. Self references need no change: the builder moves the rows to the new id and filters 1 / 3
match by name.

python -E make_sp.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
ID_BASE = 24620
SP_RARITY = 9
VARIANT_IDS = {"G-CB05/S48EN-W": 24674, "G-CB05/S49EN-W": 24675, "G-CB05/S50EN-W": 24676, "G-CB05/S51EN-W": 24677, "G-CB05/S52EN-W": 24678, "G-CB05/S53EN-W": 24679}   # W prints of the S48-S53 Duo pairs (C3 block)
SR_OFFSET = 60                       # SR printings: ID_BASE + 20 + nn


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    mains = {}
    for path in CARDS.glob("*/*.json"):
        spec = json.loads(path.read_text(encoding="utf-8"))
        if "_printing_of" not in spec:
            mains.setdefault(spec["name"], (path, spec))
    for path in sorted(HERE.parents[1].glob("g_*/cards/*/*.json")):   # an SP reprint of another G set's card (G-CB02 Thavas)
        spec = json.loads(path.read_text(encoding="utf-8"))
        if "_printing_of" not in spec and spec["name"] not in mains:
            mains[spec["name"]] = (CARDS / path.parent.name / path.name, spec)
    done = []
    for code_en, recs in sorted(data.items()):
        m = re.fullmatch(r"G-CB05/(SR|S|Re:)(\d+)EN(-[BW])?", code_en)   # S01.., SR01.. (G-BT04), Re:01.. (as G-CB04)
        if not m:
            continue
        x = next(r for r in recs if r.get("id") == code_en)
        code = code_en.replace("EN-", "-")[:-2] if code_en.endswith(("EN-B", "EN-W")) else code_en[:-2]
        code = code_en[:-4] + code_en[-1] if code_en.endswith(("EN-B", "EN-W")) else code
        file_code = code.replace("/", "_").replace(":", "")      # Re:01 -> Re01 (Windows file names)
        if x["n"] not in mains:                                 # a Re: reprint of a vintage game card: the game has it (as G-CB03)
            print(f"  skipped {code}: {x['n']} is not a G-set card")
            continue
        path, main = mains[x["n"]]
        spec = {**main, "code": code, "id": VARIANT_IDS[code_en] if code_en in VARIANT_IDS else ID_BASE + int(m.group(2)) + (SR_OFFSET if m.group(1) in ("SR", "Re:") else 0), "illustrator": x.get("ill") or main["illustrator"],
                "art": f"../../art/printed/{file_code}_en.png", "art_jp": f"../../art/printed/{file_code}_{'jp' if (HERE.parent / 'art' / 'printed' / f'{file_code}_jp.png').exists() else 'en'}.png",   # EN-only: EN face
                "stats": {**main["stats"], "rarity": SP_RARITY}, "_printing_of": main["code"]}
        spec.pop("_ddb", None)
        target = path.parent / path.name.replace(main["code"].replace("/", "_"), file_code)
        target.parent.mkdir(parents=True, exist_ok=True)       # an SR reprint of another clan folder (G-BT04/SR04)
        target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done.append(f"{code}={main['code']}")
    print(f"{len(done)} SP printings: {' '.join(done)}")


if __name__ == "__main__":
    main()
