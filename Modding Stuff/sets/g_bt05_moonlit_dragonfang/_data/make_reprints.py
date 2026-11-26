"""G-BT05 SR reprints of vintage cards that no G set prints (coordinator 2026-11-21): SR03 Gauntlet Buster Dragon (BT10/007,
the author's BT10), SR04 Chaos Breaker Dragon (BT13/007, our sets/bt13), SR05 Nightmare Doll, Alice (BT03/003, game). A game card is a
"_reprint" spec (apply_preview takes every row of it); our vintage mod card is copied with its own rows. Ids = make_sp's SR
range (22120 + 20 + nn), rarity 9, the G print's face. SR02 Pentagonal Magus = sets/pr_vintage_promos PR/0080EN (vintage_pr, 2026-11-21).
One-off (the specs then live in cards/ like make_specs.py's); --force rewrites them.

python -E -X utf8 make_reprints.py [--force]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_specs as ms  # noqa: E402

SP_RARITY = 9
REPRINTS = {"SR02": ("PR/0080EN", "pr_vintage_promos"), "SR03": ("BT10/007", "author:bt10"), "SR04": ("BT13/007", "bt13"), "SR05": ("BT03/003", None)}


def main():
    force = "--force" in sys.argv
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    races = json.loads((HERE / "races_en.json").read_text(encoding="utf-8"))
    for nn, (base_code, our_set) in REPRINTS.items():
        code = f"G-BT05/{nn}"
        x = next(r for r in data[f"{code}EN"] if r.get("id") == f"{code}EN")
        file_code = code.replace("/", "_")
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
            if base_code == "PR/0080EN":     # its #1 / #2 are "super:" rows of the PR set's own Super table: retail rows here
                spec["abilities"][1] = {**{k: v for k, v in spec["abilities"][1].items() if k in ("text", "text_jp")},
                    "from": "BT04/021#0", "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": 5000,
                        "steps[0].costs[0].zone": "0x70001", "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                        "steps[0].costs[0].filter_value": 261},
                    "_note": "= Super 2672#1: ACT VC [CB2 Magus (261)] +5000 EOT, on retail BT04/021#0", "_close": "exact", "_hand": True}
                spec["abilities"][2] = {**{k: v for k, v in spec["abilities"][2].items() if k in ("text", "text_jp")},
                    "from": "BT09/006#2", "_note": "Lord (retail BT09/006#2 = Super 2672#2)", "_close": "exact", "_hand": True}
                spec["abilities"][0]["_close"] = "see hand_encodings ROUND 2b (PR/0080EN #0 declare.c row)"  # E-P1 withdrawn 2026-11-21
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
        spec.update({"code": code, "id": 22120 + 20 + int(nn[2:]), "illustrator": x.get("ill") or spec.get("illustrator", ""),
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
