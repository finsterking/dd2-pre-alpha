"""G-TB02's booster pack, for INSTALL TIME ONLY (2026-11-13: G-TB02 is a vgsim test set, the user said "not yet").
Run after `build_mods.py VERSION --to-mods` (the test builds live in output/test_mods). add_pack.py writes the tile / shop rows into mods/shared/resources, which every install ships: running it while G-TB02's
cards are not installed would sell a pack of missing cards. So this runs after build_mods.py, right before an install.

Art (the user's, 2026-11-13): sets/g_tb02_touken_ranbu_online_2/pack/gtb02_logo.png (from B:\\Cardfight Vanguard\\Hd Cardfight logos\\Legos) and
gtb02_pack.png (from ...\\Packs), the same formats as BT17's. Also needed to sell it, at install time:
  - an engine g_extra_shop row {tile, "G-TB02", 200, tab} in vgdd2_engine.c (Buy Pack tab 9 = VG-BT; check EXTRA_SHOP_MAX)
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
MOD_ID = "vintage_g_tb02"
PACK = {"sort": "1101", "featured": ["G-TB02/001", "G-TB02/002", "G-TB02/003"],
        "name_en": "[G-TB02] Touken Ranbu -ONLINE- 2", "name_jp": "【G-TB02】\\n「刀剣乱舞-ONLINE-」弐",
        "desc_en": "Title booster with the Touken Ranbu clan (Touken Danshi).",
        "desc_jp": "刀剣乱舞を収録したタイトルブースターです"}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="gtb02_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("G-TB02/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "G-TB02", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only), "--rates-from", "BT09", "--logo", str(pack / "gtb02_logo.png"),
            "--art", str(pack / "gtb02_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "G-TB02", "--logo", str(pack / "gtb02_logo.png"),
        "--art", str(pack / "gtb02_pack.png"), "--rates-from", "BT09")
    print("G-TB02 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    main()
