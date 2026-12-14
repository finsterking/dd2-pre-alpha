"""Card-text badges {i:50}+ for mods/shared/resources/ui/common/cardtxticon: the author's five (their icons.json, kept in
authors_repo/VGDD2-Fan-Mod/icons; 54 = [Arma Arms]) and ours (55-60 since 2026-11-24), appended to the game's own card-text icon sheet with the donor tool's
atlas.add_badges (codes must run 50, 51, ... without a gap; the engine's mid hook maps code -> sprite). The game must be
closed; quick_install.py afterwards (the sheet is a shared resource of the preset).

python -E -X utf8 build_text_icons.py [--dry-run]
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import atlas  # noqa: E402
import modtool  # noqa: E402
from PIL import Image  # noqa: E402

DONOR = WORK / "authors_repo" / "VGDD2-Fan-Mod" / "icons"   # 2026-11-24: the author's git PNGs (was references/donor_dzbt11_2_3: no Arma Arms; packages ship .webp)
OURS = WORK / "sets" / "td14" / "icons"
BADGES = [
    (50, "D-Legion", DONOR / "d_legion.png"),
    (51, "Bomb marker", DONOR / "bomb.png"),
    (52, "Happy Toys", DONOR / "happy_toys.png"),
    (53, "Mental Pollution", DONOR / "mental_pollution_text.png"),
    (54, "Arma Arms", DONOR / "arma_arms.png"),               # the author's (DZ-BT12/026 Venesgalza); author first: ours moved up one 2026-11-24
    (55, "Legion 20000", OURS / "legion_20000.png"),          # vintage Legion seals (TD14+): the user's VCC assets
    (56, "Legion 21000", OURS / "legion_21000.png"),
    (57, "Legion 22000", OURS / "legion_22000.png"),
    (58, "Legion 23000", OURS / "legion_23000.png"),
    (59, "Legion 26000", OURS / "legion_26000.png"),
    (60, "G Guardian", WORK / "sets" / "g_bt07_glorious_bravery_of_radiant_sword" / "icons" / "g_guardian_hd.png"),   # 2026-11-29: the user's HD VCC picture (332x92; g_guardian.png 80x21 was scaled UP to 35 px)
    # 1.8.30 (icons-6 2026-11-28): user's picture (66x20); G-BT13 / G-EB02 / G-EB03 001 "Ultimate {i:30}" / 【究極超越】
    (61, "Ultimate Stride", WORK / "sets" / "g_bt13_ultimate_stride" / "icons" / "ultimate_stride_hd.png"),   # 2026-11-29: the user's HD VCC picture (353x97; ultimate_stride.png = the 66x20 one)
    # the game has GB1-3 pictures only (U+E07C + N = sprite N + 74: N 4 = bare GB, 8 = the circled "2"): its GB3 (75x38) redrawn
    (62, "Generation Break 4", WORK / "sets" / "g_bt07_glorious_bravery_of_radiant_sword" / "icons" / "generation_break_4_hd.png"),   # 2026-11-29: the user's VCC GB4 (208x107; all 8 kept in references/vcc_gb_icons)
    (63, "Generation Break 8", WORK / "sets" / "g_bt07_glorious_bravery_of_radiant_sword" / "icons" / "generation_break_8_hd.png"),
]
SHEET = "ui/common/cardtxticon/cardtxticon"
OUT = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "ui" / "common" / "cardtxticon"
# the vintage nations' flags for the engine's deck list tabs (donor DZ-LBT02.0.0, engine 10.6.68 deckfilter.c): pages
# vflag01-06_mod_8888 added to icon.tpc, written as mods/shared/data/vintage_flags.tpc; build_presets.py puts it in the
# preset's runtime folder, where only our engine reads it (10.6.90; as a resource override the title screen hung)
FLAGS = WORK / "references" / "donor_dzlbt02_0_0" / "data" / "icons"
FLAG_FILES = {"United Sanctuary": "flag_united_sanctuary.png", "Dragon Empire": "flag_dragon_empire.png",
              "Star Gate": "flag_star_gate.png", "Dark Zone": "flag_dark_zone.png", "Magallanica": "flag_magallanica.png",
              "Zoo": "flag_zoo.png"}
ICON_TPC = "ui/common/icon/icon.tpc"
FLAGS_OUT = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "data" / "vintage_flags.tpc"
# donor DZ-LBT02.3.1 (engine 10.6.147 mainrow.c): the main menu's 8th row REPLAY draws sprites 80-82 of the main menu sheet
# (without them the engine keeps 7 rows). Their atlas.add_menu_labels, loaded from the reference (ours is an older copy).
MENU = WORK / "references" / "donor_dzlbt02_3_1"
MENU_SHEET = "ui/menu/mainmenu/mainmenu"
MENU_OUT = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "ui" / "menu" / "mainmenu"


def menu_sheet(arc):
    import importlib.util
    spec = importlib.util.spec_from_file_location("atlas_3_1", MENU / "source" / "atlas.py")
    a31 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a31)
    icons = MENU / "data" / "icons"
    label = (Image.open(icons / "menu_replay.png").convert("RGBA"), Image.open(icons / "menu_replay_sel.png").convert("RGBA"))
    return a31.add_menu_labels(arc.read(arc.by_path(MENU_SHEET + ".gtx")), arc.read(arc.by_path(MENU_SHEET + ".tpc")), [label])


def main():
    dry = "--dry-run" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="text_icons_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    gtx = arc.read(arc.by_path(SHEET + ".gtx"))
    tpc = arc.read(arc.by_path(SHEET + ".tpc"))
    icon_tpc = arc.read(arc.by_path(ICON_TPC))
    menu_gtx, menu_tpc = menu_sheet(arc)
    arc.close()
    print(f"main menu sheet: REPLAY label = sprites 80-82 ({len(menu_gtx)} + {len(menu_tpc)} bytes)")
    flags = [Image.open(FLAGS / FLAG_FILES[n]).convert("RGBA") for n in atlas.VINTAGE_NATIONS]
    new_icon = atlas.add_vintage_flags(icon_tpc, flags)
    print(f"vintage flags: {len(flags)} pages into {ICON_TPC} ({len(icon_tpc)} -> {len(new_icon)} bytes)")
    badges = [(code, Image.open(path).convert("RGBA")) for code, _, path in BADGES]
    new_gtx, new_tpc = atlas.add_badges(gtx, tpc, badges)
    for code, name, path in BADGES:
        im = Image.open(path)
        print(f"{{i:{code}}} = {name} ({im.width}x{im.height} {path.name})")
    if dry:
        print(f"dry run: sheet {len(new_gtx)} + {len(new_tpc)} bytes, nothing written")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cardtxticon.gtx").write_bytes(new_gtx)
    (OUT / "cardtxticon.tpc").write_bytes(new_tpc)
    FLAGS_OUT.write_bytes(new_icon)
    MENU_OUT.mkdir(parents=True, exist_ok=True)
    (MENU_OUT / "mainmenu.gtx").write_bytes(menu_gtx)
    (MENU_OUT / "mainmenu.tpc").write_bytes(menu_tpc)
    print(f"{OUT}: {len(BADGES)} badges ({atlas.Gtsf(new_gtx).nsprites} sprites); run quick_install.py --changed shared")


if __name__ == "__main__":
    main()
