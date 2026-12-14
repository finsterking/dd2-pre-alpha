"""DO NOT USE for now: the G-TD Buy Deck button made this way CRASHED the game when the shop loaded and never showed
(user, 2026-11-12): the shop does not read shop_msg from mods/shared/assets_extra. Find how the shop loads shop_msg first.

Add a shop button (2026-11-12, G-TD): table/shop/msg/shop_msg.mbb section 5 = the Buy Deck buttons (0 D-SD ... 5 VG-TD),
section 4 = the Buy Pack tabs (... 9 VG-BT, 10 VG-EB). The game makes one button per row (Buy Deck: sub_140243620 ->
shopres_section_count(0x75) -> list builder sub_1402441f0, no maximum), and a shop_buy row's tab value is the row number.

The shop loads shop_msg through its own table loader (like the rate files), which never asks the loader's resource hook,
so the edited copies go into mods/shared/assets_extra (packed into the mounted mods/shared/assets.lpkg by
make_shared_assets.py). Built from the game's own file each time; a name already in the section keeps its row.

python -E add_shop_tab.py NAME_EN NAME_JP [--section 5]      e.g.  add_shop_tab.py G-TD G-TD   -> prints the tab number
Then: make_shared_assets.py, quick_install.py.
"""
import argparse
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
EXTRA = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "assets_extra"
sys.path.insert(0, str(HERE.parent / "donor_modtool"))
import modtool  # noqa: E402
import tbb  # noqa: E402

PATHS = {"jp": "table/shop/msg/shop_msg.mbb", "en": "language/en/table/shop/msg/shop_msg.mbb"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("name_en")
    p.add_argument("name_jp")
    p.add_argument("--section", type=int, default=5, help="5 Buy Deck buttons, 4 Buy Pack tabs")
    a = p.parse_args()
    modtool.set_home(tempfile.mkdtemp(prefix="shoptab_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    tabs = set()
    for lang, path in PATHS.items():
        out = EXTRA / path
        t = tbb.Tbb(out.read_bytes() if out.exists() else arc.read(arc.by_path(path)))
        sec = t.sections[a.section]
        name = a.name_jp if lang == "jp" else a.name_en
        rows = [sec.get(k) for k in range(sec.first, sec.first + len(sec.strings))]
        tab = rows.index(name) + sec.first if name in rows else sec.first + len(rows)
        sec.set(tab, name)
        assert tbb.Tbb(t.build()).sections[a.section].get(tab) == name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(t.build())
        tabs.add(tab)
        print(f"{lang}: section {a.section} rows {[sec.get(k) for k in range(sec.first, sec.first + len(sec.strings))]}")
    if len(tabs) != 1:
        sys.exit(f"the languages disagree on the tab number: {sorted(tabs)}")
    print(f"tab {tabs.pop()} = {a.name_en}")


if __name__ == "__main__":
    main()
