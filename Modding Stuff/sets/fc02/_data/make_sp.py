"""FC02 printings: SP S01-S07 (ids 32040+nn) are SP prints of retail cards (DingDongDB "ck" = the retail code): no
"abilities", the builder copies the game card's rows and texts; FC02/023 "W" art (id 32050) = FC02/023's spec with its own
art. Run after apply_hand.py.

python -E make_sp.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
SP_BASE, W_ID, SP_RARITY = 32040, 32050, 9
CUSTOM_BASE = {"TD09/001": "td09_001_spec.json"}   # S05's card is in the customs mod (id 10401), not retail: the SP print is a copy of
#   the author's spec of it (their abilities, own code / id / art), since the builder can only copy retail cards (2026-11-08)


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    done = []
    for code_en, recs in sorted(data.items()):
        x = next((r for r in recs if r.get("id") == code_en), recs[0])
        m = re.fullmatch(r"FC02/S(\d+)EN", code_en)
        if m and x["ck"] in CUSTOM_BASE:
            code = f"FC02/S{m.group(1)}"
            fc = code.replace("/", "_")
            spec = json.loads((HERE / CUSTOM_BASE[x["ck"]]).read_text(encoding="utf-8"))
            spec.update({"code": code, "id": SP_BASE + int(m.group(1)), "art": f"../../art/printed/{fc}_en.png",
                         "art_jp": f"../../art/printed/{fc}_jp.png", "illustrator": x.get("ill") or spec.get("illustrator", ""),
                         "_printing_of": x["ck"]})
            spec["stats"] = {**spec["stats"], "rarity": SP_RARITY}
            target = CARDS / slug(x["clan"]) / f"{fc}_{slug(x['n'])}.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            done.append(f"{code}={x['ck']} (copy of the author's spec)")
            continue
        if m:
            code = f"FC02/S{m.group(1)}"
            fc = code.replace("/", "_")
            target = CARDS / slug(x["clan"]) / f"{fc}_{slug(x['n'])}.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps({
                "code": code, "id": SP_BASE + int(m.group(1)), "base": x["ck"], "ability_table": "BT09", "name": x["n"],
                "name_jp": x.get("nj") or x["n"], "reading_jp": x.get("nj") or x["n"], "flavor": "",
                "illustrator": x.get("ill") or "", "art": f"../../art/printed/{fc}_en.png", "art_jp": f"../../art/printed/{fc}_jp.png",
                "illust_crop": "55,8,295,270", "stats": {"rarity": SP_RARITY}, "copies": 4, "_printing_of": x["ck"],
                "_status": "exact"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            done.append(f"{code}={x['ck']}")
        elif code_en == "FC02/023EN-W":
            main_path = next(CARDS.glob("*/FC02_023_*.json"))
            spec = json.loads(main_path.read_text(encoding="utf-8"))
            spec.update({"code": "FC02/023W", "id": W_ID, "illustrator": x.get("ill") or spec["illustrator"],
                         "art": "../../art/printed/FC02_023W_en.png", "art_jp": "../../art/printed/FC02_023W_jp.png",
                         "_printing_of": "FC02/023"})
            spec.pop("_ddb", None)
            (main_path.parent / main_path.name.replace("FC02_023_", "FC02_023W_")).write_text(
                json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            done.append("FC02/023 W")
    print(f"{len(done)} printings: {' '.join(done)}")


if __name__ == "__main__":
    main()
