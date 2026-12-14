"""G-BT02's booster pack, for INSTALL TIME ONLY (2026-11-13: G-BT02 is a vgsim test set, the user said "not yet").
Run after `build_mods.py VERSION --to-mods` (the test builds live in output/test_mods). add_pack.py writes the tile / shop rows into mods/shared/resources, which every install ships: running it while G-BT02's
cards are not installed would sell a pack of missing cards. So this runs after build_mods.py, right before an install.

Art (the user's, 2026-11-13): sets/g_bt02_soaring_ascent_of_gale_and_blossom/pack/gbt01_logo.png (from B:\\Cardfight Vanguard\\Hd Cardfight logos\\Legos) and
gbt01_pack.png (from ...\\Packs), the same formats as BT17's. Also needed to sell it, at install time:
  - an engine g_extra_shop row {tile, "G-BT02", 200, tab} in vgdd2_engine.c (Buy Pack tab 9 = VG-BT; check EXTRA_SHOP_MAX)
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
MOD_ID = "vintage_g_bt02"
PACK = {"sort": "1103", "featured": ["G-BT02/001", "G-BT02/002", "G-BT02/003"],
        "name_en": "[G-BT02] Soaring Ascent of Gale & Blossom", "name_jp": "【G-BT02】\\n風華天翔",
        "desc_en": "Booster pack with Royal Paladin, Neo Nectar, Narukami, Great Nature, Aqua Force and Gear Chronicle.",
        "desc_jp": "ロイヤルパラディン・ネオネクタール・なるかみ・グレートネイチャー・アクアフォース・ギアクロニクルを収録したブースターパックです"}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="gbt02_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("G-BT02/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "G-BT02", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only), "--rates-from", "BT09", "--logo", str(pack / "gbt02_logo.png"),
            "--art", str(pack / "gbt02_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "G-BT02", "--logo", str(pack / "gbt02_logo.png"),
        "--art", str(pack / "gbt02_pack.png"), "--rates-from", "BT09")
    print("G-BT02 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    main()
