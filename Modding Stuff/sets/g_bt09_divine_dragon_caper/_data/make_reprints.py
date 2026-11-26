"""G-BT09 Re: reprints of vintage cards that no G set prints (coordinator 2026-11-21): Re:03 Revenger, Raging Form Dragon
(BT12/001, our sets/bt12), Re:04 Eradicator, Dragonic Descendant (BT10/006, game). A game card is a "_reprint" spec
(apply_preview takes every row of it); our vintage mod card is copied with its own rows. Ids follow make_sp's Re: ids
(Re:01 22955, Re:02 22956 -> 22954 + nn), rarity 9, the G print's EN face (copied from the local DD2 Super Mod Data extract, sets/2_G_era faces).
Re:05 Glory Maelstrom (BT09/002): its EN face fetched from the official card list (user OK 2026-11-21). One-off; --force rewrites them.

python -E -X utf8 make_reprints.py [--force]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_specs as ms  # noqa: E402

SP_RARITY = 9
REPRINTS = {"Re:03": ("BT12/001", "bt12"), "Re:04": ("BT10/006", "author:bt10"), "Re:05": ("BT09/002", None)}


def main():
    force = "--force" in sys.argv
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    races = json.loads((HERE / "races_en.json").read_text(encoding="utf-8"))
    for nn, (base_code, our_set) in REPRINTS.items():
        code = f"G-BT09/{nn}"
        x = next(r for r in data[f"{code}EN"] if r.get("id") == f"{code}EN")
        file_code = code.replace("/", "_").replace(":", "")
        face = HERE.parent / "art" / "printed" / f"{file_code}_en.png"
        assert face.exists(), face
        if our_set and our_set.startswith("author:"):     # BT10 is the author's set (authors_repo): its rows + base, our stats
            src = next((HERE.parents[2] / "authors_repo" / "VGDD2-Fan-Mod" / "cards" / our_set[7:])
                       .glob(f"{base_code.split('/')[1]}_*.json"))
            a = json.loads(src.read_text(encoding="utf-8"))
            spec = {"base": a["base"], "ability_table": a["ability_table"], "name": a["name"], "name_jp": a["name_jp"],
                    "reading_jp": a["reading_jp"], "flavor": "", "illust_crop": "55,8,295,270", "copies": 4,
                    "stats": ms.stats_of({**x, "rar": "RRR"}, races), "abilities": a["abilities"]}
        elif our_set:
            src = next((HERE.parents[1] / our_set / "cards").glob(f"*/{base_code.replace('/', '_')}_*.json"))
            spec = json.loads(src.read_text(encoding="utf-8"))
            spec.pop("_ddb", None)
            for a in spec["abilities"]:      # the Lord line = retail BT09/002#2 exactly (apply_preview leaves it _todo)
                if a.get("_preview") == "same text as BT09/002#2":
                    a.pop("_todo", None); a.update({"_note": "Lord = retail BT09/002#2", "_close": "exact (retail Lord row)"})
        else:
            en_p, jp_p = [ms.tidy_en(t) for t in ms.vt.en(x.get("txt"))], ms.vt.jp(x.get("txtJa")) or None
            jp_p = jp_p or en_p
            spec = {"base": base_code, "ability_table": "BT09", "name": x["n"],
                    "name_jp": next((r["nj"] for r in data[f"{code}EN"] if r.get("nj")), x["n"]),
                    "flavor": "", "illust_crop": "55,8,295,270", "copies": 4,
                    "stats": {**ms.stats_of({**x, "rar": "RRR"}, races)},
                    "abilities": [{"text": e, "text_jp": j, "_todo": True} for e, j in zip(en_p, jp_p)],
                    "_reprint": base_code}
            spec["reading_jp"] = spec["name_jp"]
        spec.update({"code": code, "id": 22954 + int(nn[3:]), "illustrator": x.get("ill") or spec.get("illustrator", ""),
                     "art": f"../../art/printed/{file_code}_en.png", "art_jp": f"../../art/printed/{file_code}_en.png",
                     "_status": "preview", "_printing_of": base_code})
        spec["stats"] = {**spec["stats"], "rarity": SP_RARITY}
        folder = HERE.parent / "cards" / ms.slug(x["clan"])
        path = folder / f"{file_code}_{ms.slug(x['n'])}.json"
        if path.exists() and not force:
            print("kept", path.name)
            continue
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("wrote", path.relative_to(HERE.parent), spec["id"], len(spec["abilities"]), "abilities")


if __name__ == "__main__":
    main()
