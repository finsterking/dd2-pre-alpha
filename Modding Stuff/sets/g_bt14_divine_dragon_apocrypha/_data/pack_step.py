"""G-BT14's booster pack, for INSTALL TIME ONLY (2026-11-13: G-BT14 is a vgsim test set, the user said "not yet").
Run after `build_mods.py VERSION --to-mods` (the test builds live in output/test_mods). add_pack.py writes the tile / shop rows into mods/shared/resources, which every install ships: running it while G-BT14's
cards are not installed would sell a pack of missing cards. So this runs after build_mods.py, right before an install.

Art (the user's, 2026-11-13): sets/g_bt14_divine_dragon_apocrypha/pack/gbt01_logo.png (from B:\\Cardfight Vanguard\\Hd Cardfight logos\\Legos) and
gbt01_pack.png (from ...\\Packs), the same formats as BT17's. Also needed to sell it, at install time:
  - an engine g_extra_shop row {tile, "G-BT14", 200, tab} in vgdd2_engine.c (Buy Pack tab 9 = VG-BT; check EXTRA_SHOP_MAX)
  - the rate file in build_presets.py SHARED_ORDER (as the other packs)
  - the mod registered (Launch-Set-Mods.ps1 groups / labels, set_mods.json, make_ai_table.py MODS, mod_folder_names.ps1)

python -E pack_step.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PY = [sys.executable, "-E", "-X", "utf8"]
MOD_ID = "vintage_g_bt14"
# 1.8.31-T (commander #6, 2026-11-28): shop tile 115, Buy Pack tab 9, sort 1031
PACK = {"sort": "1031", "featured": ["G-BT14/002", "G-BT14/006", "G-BT14/007"],
        "name_en": "[G-BT14] Divine Dragon Apocrypha", "name_jp": "【G-BT14】\n竜神烈伝",
        "desc_en": "Booster pack with Royal Paladin, Shadow Paladin, Genesis, Nubatama, Dark Irregulars and Gear Chronicle.",
        "desc_jp": "ロイヤルパラディン・シャドウパラディン・ジェネシス・ぬばたま・ダークイレギュラーズ・ギアクロニクルを収録したブースターパックです"}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="gbt01_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("G-BT14/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "G-BT14", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only), "--rates-from", "BT09", "--logo", str(pack / "gbt01_logo.png"),
            "--art", str(pack / "gbt01_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "G-BT14", "--logo", str(pack / "gbt01_logo.png"),
        "--art", str(pack / "gbt01_pack.png"), "--rates-from", "BT09")
    print("G-BT14 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    main()
