"""The vintage promo pack "PR Card Pack: Vintage Vol.4" (VINTAGE-PR04), for INSTALL TIME ONLY (vintage_pr is a test build in
output/test_mods; add_pack.py writes into mods/shared/resources, which every install ships).

User 2026-11-21: "add the promos to its own promo pack", then (with a screenshot of the DD2 Original shop tab) "use this artwork
and put it in dd2 original where the other pr packs are". So it follows the game's own VINTAGE-PR / -PR02 / -PR03 packs (supply
rows 40 / 46 / 51, sort 1201-1203, 300 VP, shop tab 11 = DD2 Original): sort 1204, 300 VP, tab 11, supply row copied from
VINTAGE-PR03, rates from VINTAGE-PR03 (24 cards, all rate group 5 = rarity 17, the same weight; our promos are rarity 17 too, so
neither rate section is empty), names / descriptions in their wording. Art: Vol.3's own list-pack + logo recoloured crimson with
a "4" (make_pack_art.py -> ../pack/prv_pack.png, prv_logo.png). The cards = this mod's 25 cards by exact code (CODES): never a
"PR" prefix, which would pull every PR card of the game into the pack.

Loader install (I:/Dear Days 2 Modded): run after `build_mods.py VERSION --to-mods`; also needed then: an engine g_extra_shop row
{tile, "VINTAGE-PR04", 300, 11}, the rate file in build_presets.py SHARED_ORDER, the mod registered (vgdd2-bt14's checklist).
Tristen's Pack (I:/Dear Days 2 Author, the add-on): ADDON_LINES below, for tools/addon (proposed tile 97 = after G-BT09's 96).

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
MOD_ID = "vintage_pr"
CODES = ["PR/0154", "PR/0155", "PR/0156", "PR/0157", "PR/0193", "PR/0196", "PR/0209", "PR/0235", "PR/0254", "PR/0269",
         "PR/0299", "PR/0300", "PR/0301", "PR/0302", "PR/0312", "PR/0316", "PR/0318", "PR/0319", "PR/0321", "PR/0326",
         "PR/0327", "PR/0337", "KAD1/001", "KAD2/001", "PR/0080EN"]
PACK = {"code": "VINTAGE-PR04", "sort": "1204", "template": "VINTAGE-PR03", "rates_from": "VINTAGE-PR03",
        "featured": ["PR/0080EN", "PR/0326", "PR/0321"],
        "name_en": "PR Card Pack: Vintage Vol.4", "name_jp": "VintagePRカードパック Vol.4",
        "desc_en": 'VGDD2 original booster pack which includes PR cards for the Vintage Fight such as "Pentagonal Magus" or so.',
        "desc_jp": "「ペンタゴナル・メイガス」等、VintageルールのPRカードのみ収録されているゲームオリジナルパックです"}
# lines for Tristen's Pack (tools/addon; NOT applied here, the coordinator does it at install time):
ADDON_LINES = {
    "make_addon_engine.SHOP_ROWS (TRISTEN)": '(97, "VINTAGE-PR04", 300, 11)',
    "make_tester_addon.PACKS (append; explicit featured: _featured() reads only SET/0NN codes)":
        '("VINTAGE-PR04", None, 1204, ["PR/0080EN", "PR/0326", "PR/0321"], "VINTAGE-PR03", "pr_vintage_promos", "prv_logo.png", "prv_pack.png")',
    "make_tester_addon.PACK_EXTRA_PREFIXES": '"VINTAGE-PR04": CODES (the pack list is [code + "/"] + these prefixes)',
    "make_tester_addon.PACK_TEXTS": "PACK name / description above (en, jp; zh = jp)",
    "make_tester_addon SETS": "vintage_pr (from output/test_mods via mod_dir)",
}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="prv_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"] in CODES]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", PACK["code"], "--sort", PACK["sort"], "--template", PACK["template"],
            "--cards", str(only), "--rates-from", PACK["rates_from"], "--logo", str(pack / "prv_logo.png"),
            "--art", str(pack / "prv_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", PACK["code"], "--logo", str(pack / "prv_logo.png"),
        "--art", str(pack / "prv_pack.png"), "--rates-from", PACK["rates_from"])
    print("VINTAGE-PR04 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    main()
