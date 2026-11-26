"""VINTAGE-PR04 "PR Card Pack: Vintage Vol.4" = the user's Origins / Limit Break / Break Ride promos (2026-11-24; REPLACES the
earlier PR04 list of sets/pr_vintage_promos, whose cards keep their ids and are re-split by the coordinator). INSTALL TIME ONLY:
vintage_pr04 is a test build in output/test_mods; add_pack.py writes into mods/shared/resources, which every install ships.

FOR THE COORDINATOR (do not run before the add-on / loader wiring; nothing here touches make_tester_addon.py, the engine,
mods/shared or mods/):

PACK_CODES (45 cards) = CODES (34 new, mod vintage_pr04, ids 27101-27134, codes.py)
                      + KEPT (5 of vintage_pr: PR/0154 Jetraizer, PR/0155 Daibarrett, PR/0156 Pansy Musketeer, PR/0157 Taping Cat,
                        PR/0235 Detonix Drill Dragon; D-PR/1347 Kaisergrader, the author's)
                      + FC02_LISTED (5 FC02 EN promos, listed only, specs stay in vintage_fc02: PR/0089EN Binary Star Twin Gunner,
                        PR/0098EN Star-vader Multiverse Dragon, PR/0101EN Chain Blast Dragon, PR/0119EN Gust Blaster Dragon,
                        PR/0126EN Knight of Extravagance Toulouse). Drop FC02_LISTED if a card must sit in one pack only.
  Not listed: Pentagonal Magus PR/0080EN (stays in FC02, user 2026-11-23). Dimensional Robo, Daimagnum (its only promo
  number PR/0159 is FC02's EN Victoria in the game) is IN as PR/0159JP (coordinator 2026-11-24; spec _code_note).
  !! The author's DZ-BT12.3.0 FC02 pack (data/packs/packs.json) lists EN promos by exact code (none of ours) but also takes
     the PREFIXES "PR/013" .. "PR/016": PR/0153 Thousand Name Wyvern Knight, PR/0158 Papilugal (this set) and the kept
     PR/0154-0157 also show up in his FC02 pack. His rule wins (author-first); they are then in both packs.
FEATURED = VZ/001 Blaster Blade Burst, FC01/003 Eradicator, Electric Shaper Dragon, PR/0001 Blaster Blade.
Art: the current PR04 art (sets/pr_vintage_promos make_pack_art.py: Vol.3 recoloured crimson with a "4"), copied to ../pack.

ADDON_LINES (Tristen's Pack, tools/addon; tile 97 is the old PR04 proposal, the coordinator assigns tiles for PR04/05/06):
    make_addon_engine.SHOP_ROWS (TRISTEN):  (97, "VINTAGE-PR04", 300, 11)
    make_tester_addon.PACKS (append):       ("VINTAGE-PR04", None, 1204, ["VZ/001", "FC01/003", "PR/0001"], "VINTAGE-PR03",
                                             "pr04_vintage_promos", "prv_logo.png", "prv_pack.png")
    make_tester_addon.PACK_EXTRA_PREFIXES:  "VINTAGE-PR04": PACK_CODES (exact codes, never a "PR/" prefix)
    make_tester_addon.PACK_TEXTS:           PACK name / description below (en, jp; zh = jp)
    make_tester_addon SETS:                 vintage_pr04 (from output/test_mods via mod_dir)

Loader install (I:/Dear Days 2 Modded): after `build_mods.py VERSION --to-mods`; also needed then: an engine g_extra_shop row
{tile, "VINTAGE-PR04", 300, 11}, the rate file in build_presets.py SHARED_ORDER, the mod registered (vgdd2-bt14's checklist).

python -E pack_step.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from codes import CODES, KEPT  # noqa: E402

GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PY = [sys.executable, "-E", "-X", "utf8"]
MOD_ID = "vintage_pr04"
FC02_LISTED = ["PR/0089EN", "PR/0098EN", "PR/0101EN", "PR/0119EN", "PR/0126EN"]
PACK_CODES = CODES + KEPT + FC02_LISTED
PACK = {"code": "VINTAGE-PR04", "sort": "1204", "template": "VINTAGE-PR03", "rates_from": "VINTAGE-PR03",
        "featured": ["VZ/001", "FC01/003", "PR/0001"],
        "name_en": "PR Card Pack: Vintage Vol.4", "name_jp": "VintagePRカードパック Vol.4",
        "desc_en": 'VGDD2 original booster pack which includes PR cards for the Vintage Fight such as "Blaster Blade Burst" or so.',
        "desc_jp": "「ブラスター・ブレード・バースト」等、VintageルールのPRカードのみ収録されているゲームオリジナルパックです"}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = {}                                  # the pack's cards live in several mods (vintage_pr04, vintage_pr, vintage_fc02, ...)
    for cj in sorted((GAME / "mods").glob("*/data/cards.json")):
        for c in json.loads(cj.read_text(encoding="utf-8-sig")):
            if c["card_number"] in PACK_CODES:
                cards.setdefault(c["card_number"], c)
    missing = [c for c in PACK_CODES if c not in cards]
    if missing:                                 # the author's D-PR/1347 is in his data, not a mods/ cards.json: add it by hand then
        raise SystemExit(f"not in any mods/*/data/cards.json: {missing}")
    with tempfile.TemporaryDirectory(prefix="pr04_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps(list(cards.values())), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", PACK["code"], "--sort", PACK["sort"], "--template", PACK["template"],
            "--cards", str(only), "--rates-from", PACK["rates_from"], "--logo", str(pack / "prv_logo.png"),
            "--art", str(pack / "prv_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", PACK["code"], "--logo", str(pack / "prv_logo.png"),
        "--art", str(pack / "prv_pack.png"), "--rates-from", PACK["rates_from"])
    print("VINTAGE-PR04 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    main()
