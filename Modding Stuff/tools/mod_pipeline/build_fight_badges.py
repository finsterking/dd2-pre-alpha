"""The fight sheet ui/fight/fight.gtx / .tpc of mods/shared: the unmodded sheet + the author's unit / World / stack badges of
a package's icons.json (665 [Mental Pollution], 666 World, 667 SweetLink, 668-674 Love and Berry H/D/F since DZ-BT12.1.3),
built by THEIR modtool / atlas (2026-11-16; replaces make_paralyze_sparks.py: the sparks were removed, user "it never worked").
Also the title sheet ui/title/title with their "title_labels" (sprite 63 = SAVE SLOTS, engine saveslots.c).
Then make_shared_assets.py + quick_install.py --changed shared. The game must be closed.

python -E -X utf8 build_fight_badges.py [PACKAGE_DIR]     (default references/donor_dzbt12_1_3)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
PACKAGE = Path(sys.argv[1]) if len(sys.argv) > 1 else WORK / "references" / "donor_dzbt12_1_3"
SHEET = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "ui" / "fight" / "fight"
TITLE = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "ui" / "title" / "title"
sys.path.insert(0, str(PACKAGE / "source"))
import atlas  # noqa: E402
import modtool  # noqa: E402


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    modtool.set_home(tempfile.mkdtemp(prefix="fight_badges_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)            # the loader never edits app\data.lpkg: pristine
    badges = modtool.load_unit_badges(str(PACKAGE / "data" / "icons" / "icons.json"))
    gtx, tpc = atlas.add_unit_badges(arc.read(arc.by_path(modtool.FIGHT_ATLAS + ".gtx")),
                                     arc.read(arc.by_path(modtool.FIGHT_ATLAS + ".tpc")), [(s, im) for s, _, im in badges])
    n = atlas.Gtsf(gtx).nsprites
    assert n == atlas.FIGHT_SPRITES + len(badges), n
    SHEET.with_suffix(".gtx").write_bytes(gtx)
    SHEET.with_suffix(".tpc").write_bytes(tpc)
    print(f"fight sheet: {n} sprites, badges {[(s, name) for s, name, _ in badges]}")
    labels = modtool.load_title_labels(str(PACKAGE / "data" / "icons" / "icons.json"))
    gtx, tpc = atlas.add_title_labels(arc.read(arc.by_path(modtool.TITLE_ATLAS + ".gtx")),
                                      arc.read(arc.by_path(modtool.TITLE_ATLAS + ".tpc")), [im for _, im in labels])
    TITLE.parent.mkdir(parents=True, exist_ok=True)
    TITLE.with_suffix(".gtx").write_bytes(gtx)
    TITLE.with_suffix(".tpc").write_bytes(tpc)
    print(f"title sheet: {atlas.Gtsf(gtx).nsprites} sprites, labels {[t for t, _ in labels]}")


if __name__ == "__main__":
    main()
