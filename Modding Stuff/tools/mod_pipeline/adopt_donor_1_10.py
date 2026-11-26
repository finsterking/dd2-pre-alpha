"""Adopt the data of donor package DZ-BT10.1.10 into the mods (engine source and card tools are merged separately; see
notes/donors/donor_1_10_adopted_20261030.md). The game must be closed; only this project's mods / presets are written.

1. card fixes: compiled rows + abilities of the donor's mods, rebuilt from the package's specs
2. Daiyusha's rule (patches/daiyusha_drive.json) as a 17th retail replacement row: writes the row file into every preset
   and the live cache and pins its hash + size in the loader source
3. card-text atlas + fight sheet with the new badges (data/icons), as resource overrides of the shared mod

python -E adopt_donor_1_10.py
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import atlas  # noqa: E402
import modtool  # noqa: E402

PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT10.1.10\VGDD2-Fan-Mod-DZ-BT10.1.10")
ICONS = TOOLS.parent / "references" / "donor_1_10_icons"
RESOURCES = GAME / "mods" / "shared" / "resources"
ML = GAME / "modloader"
ROW = 0x1BE8
OLD_SHA = "a3f64c9f56225903b9e94d33c8f8e6002bf4eeb97269197ad2351af8223845cf"
CARD_MODS = ("dzbt09", "dzbt10", "pr", "customs", "vintage_bt10")


def card_fixes():
    scratch = TOOLS.parent / "output" / "compare_donor_1_10"
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "compare_donor_package.py"), str(PACKAGE),
                    "--mods", ",".join(CARD_MODS), "--scratch", str(scratch)], check=True)
    for mod in CARD_MODS:
        for rel in ("compiled/ability_rows.bin", "compiled/card_rows.bin", "data/abilities.json", "data/cards.json"):
            shutil.copyfile(scratch / mod / rel, GAME / "mods" / mod / rel)
    print("card fixes copied:", ", ".join(CARD_MODS))


def daiyusha(arc):
    _, row = modtool.find_ability(arc, "DZ-BT03/011#1")
    fields = abilities.decode(row)
    if fields["steps[0].effects[1].target"] != 0x210000:
        raise SystemExit("Daiyusha's row is not the expected one")
    new = abilities.put(row, "steps[0].effects[1].target", 0xD0001)
    if abilities.decode(new)["steps[0].effects[1].target"] != 0xD0001:
        raise SystemExit("Daiyusha's patch did not apply")
    old = (ML / "presets" / "all_off" / "cache" / "runtime" / "donor_v30_retail_replacements.bin").read_bytes()
    if hashlib.sha256(old).hexdigest() != OLD_SHA or len(old) != 16 * ROW:
        raise SystemExit("unexpected retail replacement file")
    blob = old + new
    sha = hashlib.sha256(blob).hexdigest()
    n = 0
    for f in list((ML / "presets").glob("*/cache/runtime/donor_v30_retail_replacements.bin")) + \
            [ML / "cache" / "runtime" / "donor_v30_retail_replacements.bin"]:
        f.write_bytes(blob)
        n += 1
    cpp = ML / "native" / "dd2_modloader.cpp"
    s = cpp.read_bytes().decode("utf-8")
    head, marker, tail = s.partition("if (donor_bt10_mode) {\n        if (!g_pre_entry_mode") if "\r\n" not in s else \
        s.partition("if (donor_bt10_mode) {\r\n        if (!g_pre_entry_mode")
    if not marker or OLD_SHA not in tail or "g_donor_retail_replacements.size != 16 * 0x1BE8" not in tail:
        raise SystemExit("loader source not as expected")
    tail = tail.replace(OLD_SHA, sha, 1).replace("g_donor_retail_replacements.size != 16 * 0x1BE8",
                                                 "g_donor_retail_replacements.size != 17 * 0x1BE8", 1)
    cpp.write_bytes((head + marker + tail).encode("utf-8"))
    print(f"Daiyusha row added: {n} files, {sha[:16]}")


def badges(arc):
    shutil.copytree(PACKAGE / "data" / "icons", ICONS, dirs_exist_ok=True)
    spec = str(ICONS / "icons.json")
    icons = modtool.load_icons(spec)
    gtx, tpc = atlas.add_badges(arc.read(arc.by_path(modtool.ICON_ATLAS + ".gtx")),
                                arc.read(arc.by_path(modtool.ICON_ATLAS + ".tpc")), [(c, im) for c, _, im in icons])
    (RESOURCES / (modtool.ICON_ATLAS + ".gtx")).write_bytes(gtx)
    (RESOURCES / (modtool.ICON_ATLAS + ".tpc")).write_bytes(tpc)
    units = modtool.load_unit_badges(spec)
    gtx, tpc = atlas.add_unit_badges(arc.read(arc.by_path(modtool.FIGHT_ATLAS + ".gtx")),
                                     arc.read(arc.by_path(modtool.FIGHT_ATLAS + ".tpc")), [(s, im) for s, _, im in units])
    target = RESOURCES / modtool.FIGHT_ATLAS
    target.parent.mkdir(parents=True, exist_ok=True)
    target.with_suffix(".gtx").write_bytes(gtx)
    target.with_suffix(".tpc").write_bytes(tpc)
    print(f"badges: {len(icons)} card-text, {len(units)} fight sheet")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    card_fixes()
    modtool.set_home(tempfile.mkdtemp(prefix="adopt_1_10_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    daiyusha(arc)
    badges(arc)


if __name__ == "__main__":
    main()
