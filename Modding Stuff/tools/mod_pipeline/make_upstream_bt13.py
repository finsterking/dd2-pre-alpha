"""BT13 + TD13 into the author's repo clone (Modding Stuff/authors_repo/VGDD2-Fan-Mod), in their layout, on branch bt13-td13.
Same conversion as the zips we sent before (make_contrib_vintage.convert), placed the way their cards/bt12/_data/import_contrib.py
placed BT12: cards/bt13/NNN_slug.json, cards/bt13_sp/SNN_slug.json, cards/td13/TD13_NNN_slug.json, art/<set>/printed/, name parts
declared once on BT13/001, packs/packs.json entries, cards/bt13/_data/ (registry + coverage notes). Nothing is pushed: the user decides.
The engine part (unlocktarget.c, shop row) is done by hand on their engine/ files.

python -E -X utf8 make_upstream_bt13.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
UP = WORK / "authors_repo" / "VGDD2-Fan-Mod"
BRANCH = "bt13-td13"
sys.path.insert(0, str(HERE))
import make_contrib_vintage as mc  # noqa: E402

SOURCE = "fan contribution BT13 + TD13 (Tristen with Claude, vintage_bt13 0.1.10, 2026-11-05)"
PARTS = {"270": ("Prophecy Celestial, Ramiel", "神託の守護天使 レミエル"), "271": ("Beast Deity, Ethics Buster", "獣神 エシックス・バスター"),
         "272": ("Buster Extreme", "バスター・エクストリーム"), "273": ("Я", "Я")}      # 214 Celestial, 217 Star-vader: theirs already


def git(*args):
    return subprocess.run(["git", "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def place(path):
    spec = json.loads(path.read_text(encoding="utf-8"))
    code = spec["code"]
    s, num = code.split("/")
    if s == "TD13":
        return spec, UP / "cards" / "td13", path.name, "td13"
    folder = "bt13_sp" if num.startswith("S") else "bt13"
    return spec, UP / "cards" / folder, path.name.split("_", 1)[1], "bt13"


def main():
    if git("status", "--porcelain"):
        raise SystemExit("the clone has uncommitted changes")
    branches = git("branch", "--list", BRANCH)
    git("checkout", BRANCH) if branches else git("checkout", "-b", BRANCH, "main")
    files = sorted((WORK / "sets" / "bt13" / "cards").glob("*/*.json")) + sorted((WORK / "sets" / "td13" / "cards").glob("*/*.json"))
    n = 0
    for path in files:
        spec, folder, name, setlow = place(path)
        conv = mc.convert(spec)
        folder.mkdir(parents=True, exist_ok=True)
        printed = UP / "art" / setlow / "printed"
        printed.mkdir(parents=True, exist_ok=True)
        for key in ("art", "art_jp"):
            if spec.get(key):
                src = (path.parent / spec[key]).resolve()
                shutil.copyfile(src, printed / src.name)
                conv[key] = Path("../../art", setlow, "printed", src.name).as_posix()
        if spec["code"] == "BT13/001":
            items, conv = list(conv.items()), {}
            for k, v in items:
                if k == "abilities":
                    conv["name_parts"] = {p: {"en": en, "jp": jp} for p, (en, jp) in PARTS.items()}
                conv[k] = v
        conv["_source"] = SOURCE
        with open(folder / name, "w", encoding="utf-8", newline="\n") as out:
            json.dump(conv, out, ensure_ascii=False, indent=2)
            out.write("\n")
        n += 1
    data = UP / "cards" / "bt13" / "_data"
    data.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(WORK / "sets" / "bt13" / "_data" / "coverage.md", data / "coverage_bt13.md")
    if (WORK / "sets" / "td13" / "_data" / "coverage.md").exists():
        shutil.copyfile(WORK / "sets" / "td13" / "_data" / "coverage.md", data / "coverage_td13.md")
    for src in (WORK / "sets" / "bt13" / "pack" / "bt13_logo.png", WORK / "sets" / "bt13" / "pack" / "bt13_pack.png",
                WORK / "sets" / "td13" / "pack" / "td13_deck.png"):
        shutil.copyfile(src, UP / "packs" / src.name)
    packs_path = UP / "packs" / "packs.json"
    raw = packs_path.read_text(encoding="utf-8")
    packs = json.loads(raw)
    desc_jp = ("エンジェルフェザー・ぬばたま・ノヴァグラップラー・ディメンジョンポリス・リンクジョーカー・アクアフォース・"
               "グランブルー・グレートネイチャーを収録したブースターパックです（ファンメイド）")
    name_jp = "【BT13】\n絶禍繚乱"
    bt13 = {"code": "BT13", "sort": 1013, "cards": ["BT13/"], "logo": "bt13_logo.png",
            "name": {"en": "[BT13] Catastrophic Outbreak", "jp": name_jp, "zh-hans": name_jp, "zh-hant": name_jp},
            "description": {"en": "Booster pack with Angel Feather, Nubatama, Nova Grappler, Dimension Police, Link Joker, Aqua Force, "
                                  "Granblue and Great Nature. (fan-made)", "jp": desc_jp, "zh-hans": desc_jp, "zh-hant": desc_jp},
            "shop": {"art": "bt13_pack.png", "featured": ["BT13/001", "BT13/005", "BT13/007"], "rates_from": "BT09",
                     "_about": "vintage booster like BT10-BT12 (200 VP, shop tab 9): engine g_extra_shop {64, \"BT13\", 200, 9}; listed before "
                               "D-PR-2025 and CUSTOM so it is tile 64 (filter-only tiles after every sold pack); art = the contributor's pack "
                               "picture, rates copied per rarity group from BT09 (SP = group 1)"}}
    packs["packs"] = [p for p in packs["packs"] if p["code"] != "BT13"]
    at = next(k for k, p in enumerate(packs["packs"]) if "shop" not in p)
    packs["packs"].insert(at, bt13)
    listing = mc.assignment(WORK / "sets" / "bt13" / "_data" / "quick_fix.py", "TD13_LIST")
    cards = [[c.split(":")[0], int(c.split(":")[1])] for c in listing.split(",")]
    if sum(k for _, k in cards) != 50:
        raise SystemExit("TD13 is not 50 cards")
    td_name = "【TD13】\n神器の伝承者"
    td_desc = "ジェネシスのトライアルデッキです（ファンメイド）"
    td13 = {"code": "TD13", "index": 131, "recipe": 162, "price": 500, "tab": 5, "group": 4, "regulation": "vintage", "clan": "Genesis",
            "key": "TD13/001", "first_vanguard": "TD13/013", "cards": cards, "art": "td13_deck.png",
            "name": {"en": "[TD13] Successor of the Sacred Regalia", "jp": td_name, "zh-hans": td_name, "zh-hant": td_name},
            "description": {"en": "Trial deck with Genesis. (fan-made)", "jp": td_desc, "zh-hans": td_desc, "zh-hant": td_desc}}
    packs["decks"] = [d for d in packs["decks"] if d["code"] != "TD13"] + [td13]
    text = json.dumps(packs, ensure_ascii=False, indent=1 if "\n \"" in raw[:200] else 2) + "\n"
    packs_path.write_text(text, encoding="utf-8", newline="\n")
    sp_ids = sorted(json.loads(p.read_text(encoding="utf-8"))["id"] for p in (UP / "cards" / "bt13_sp").glob("*.json"))
    registry = {
        "source": "DingDongDB (official EN/JP names, texts, stats) + official card images; abilities built from real game rows by Tristen with Claude",
        "set": "BT13 Catastrophic Outbreak (vintage): 102 cards + 12 SP; TD13 Successor of the Sacred Regalia (vintage trial deck, Genesis): 17 cards",
        "ids": "BT13/NNN = 14830 + N, BT13/Snn = 14950 + nn, TD13/NNN = 14970 + N (all checked free against this repo on 2026-11-05)",
        "id_base": 14830, "sp_id_base": 14950, "td13_id_base": 14970, "sp_ids": sp_ids,
        "ability_table": "BT09",
        "name_parts_new": {p: {"en": en, "jp": jp} for p, (en, jp) in PARTS.items()},
        "name_parts_reused": {"214": "Celestial (BT11/001)", "217": "Star-vader (TD11/001)"},
        "label_ids": "none: no BT13 or TD13 card has a choice",
        "shop": "tile 64 BT13 (engine g_extra_shop {64, \"BT13\", 200, 9}); D-PR-2025 / CUSTOM move to 65 / 66; trial deck TD13 index 131, recipe 162",
        "engine": "BT13/007 + S07 Chaos Breaker and BT13/081 Palladium need unlocktarget.c (event 242 'that unit' + condition 1062)",
        "coverage": "coverage_bt13.md / coverage_td13.md: how each ability is built and what an approximation leaves out"}
    (data / "registry.json").write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{n} specs on branch {BRANCH}; packs.json: BT13 tile before {packs['packs'][at + 1]['code']}, TD13 deck")


if __name__ == "__main__":
    main()
