"""The vintage promo pack "PR Card Pack: Vintage Vol.5" (VINTAGE-PR05) = the user's "Legion" promo rows (2026-11-24), for
INSTALL TIME ONLY (vintage_pr05 is a test build in output/test_mods; add_pack.py writes into mods/shared/resources). Same
pattern as VINTAGE-PR04 (user 2026-11-24: "its going where all the promo packs are") (sets/pr_vintage_promos/_data/pack_step.py): DD2 Original tab 11, 300 VP, supply row + rates from
VINTAGE-PR03 (all rate group 5 = rarity 17), sort 1205. Art: Vol.3's list pack + logo recoloured emerald with a "5"
(make_pack_art.py -> ../pack/pr05_pack.png, pr05_logo.png).

CODES (33) = the 29 cards of vintage_pr05 (ids 27201-27229) + 4 cards that live in vintage_pr (keep their ids / specs there):
PR/0193 Maximum Raizer, PR/0196 Maiden of Dreaming Aroma, PR/0209 Witch of Attraction Adora, PR/0254 Stealth Beast Tobihiko.
COORDINATOR: take those four out of VINTAGE-PR04's CODES (sets/pr_vintage_promos/_data/pack_step.py) when wiring.
main() reads the pack's cards from BOTH mods' cards.json (vintage_pr05 + vintage_pr), so the four are not dropped.
Featured: MBD3/001 Grossvile Dragon (Legion), PR/0250 Harmonics Messiah, PR/0201 King of Knights, Ezzell.

Loader install (I:/Dear Days 2 Modded): after `build_mods.py VERSION --to-mods` (and vintage_pr in mods/ too); also an engine
g_extra_shop row {tile, "VINTAGE-PR05", 300, 11}, the rate file in build_presets.py SHARED_ORDER, the mod registered.
Tristen's Pack (add-on): ADDON_LINES below (tile = the one after VINTAGE-PR04's; the donor 3.0 adoption shifts our tiles after
his 72-76, so the coordinator picks the number).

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
MOD_ID = "vintage_pr05"
OTHER_MODS = ["vintage_pr"]               # PR/0193, 0196, 0209, 0254
CODES = ["PR/0191", "PR/0192", "PR/0193", "PR/0194", "PR/0195B", "PR/0195W", "PR/0196", "PR/0199", "PR/0200", "PR/0201",
         "PR/0202", "PR/0204", "PR/0207", "PR/0208", "PR/0209", "PR/0210", "PR/0211", "PR/0212", "PR/0214", "PR/0215",
         "PR/0248", "PR/0250", "PR/0251", "PR/0252", "PR/0253", "PR/0254", "PR/0255", "PR/0256", "PR/0257", "PR/0261",
         "MBD3/001", "MBD3/006", "MB/022"]
PACK = {"code": "VINTAGE-PR05", "sort": "1205", "template": "VINTAGE-PR03", "rates_from": "VINTAGE-PR03",
        "featured": ["MBD3/001", "PR/0250", "PR/0201"],
        "name_en": "PR Card Pack: Vintage Vol.5", "name_jp": "VintagePRカードパック Vol.5",
        "desc_en": 'VGDD2 original booster pack which includes PR cards for the Vintage Fight such as "Perdition Dragon, Grossvile Dragon" or so.',
        "desc_jp": "「煉獄竜 グロウスヴァイル・ドラゴン」等、VintageルールのPRカードのみ収録されているゲームオリジナルパックです"}
# lines for Tristen's Pack (tools/addon; NOT applied here, the coordinator does it at install time):
ADDON_LINES = {
    "make_addon_engine.SHOP_ROWS (TRISTEN)": '(<tile after VINTAGE-PR04>, "VINTAGE-PR05", 300, 11)',
    "make_tester_addon.PACKS (append; explicit featured)":
        '("VINTAGE-PR05", None, 1205, ["MBD3/001", "PR/0250", "PR/0201"], "VINTAGE-PR03", "pr05_vintage_promos", "pr05_logo.png", "pr05_pack.png")',
    "make_tester_addon.PACK_EXTRA_PREFIXES": '"VINTAGE-PR05": CODES (exact codes, never a "PR" prefix)',
    "make_tester_addon.PACK_TEXTS": "PACK name / description above (en, jp; zh = jp)",
    "make_tester_addon SETS": "vintage_pr05 (from output/test_mods via mod_dir); vintage_pr must ship too (4 of the codes)",
}


def run(*cmd, cwd=PIPE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    pack = HERE.parent / "pack"
    cards = [c for m in (MOD_ID, *OTHER_MODS)
             for c in json.loads((GAME / "Modding Stuff" / "source" / "mods" / m / "data" / "cards.json").read_text(encoding="utf-8-sig"))
             if c["card_number"] in CODES]
    missing = set(CODES) - {c["card_number"] for c in cards}
    if missing:
        raise SystemExit(f"not in mods/{MOD_ID} + {OTHER_MODS}: {sorted(missing)}")
    with tempfile.TemporaryDirectory(prefix="pr05_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps(cards), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", PACK["code"], "--sort", PACK["sort"], "--template", PACK["template"],
            "--cards", str(only), "--rates-from", PACK["rates_from"], "--logo", str(pack / "pr05_logo.png"),
            "--art", str(pack / "pr05_pack.png"), "--featured", *PACK["featured"], "--name-en", PACK["name_en"],
            "--name-jp", PACK["name_jp"], "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", PACK["code"], "--logo", str(pack / "pr05_logo.png"),
        "--art", str(pack / "pr05_pack.png"), "--rates-from", PACK["rates_from"])
    print("VINTAGE-PR05 pack added to mods/shared + the mod's assets; engine shop row / SHARED_ORDER / registration still to do")


if __name__ == "__main__":
    assert len(CODES) == len(set(CODES)) == 33
    main()
