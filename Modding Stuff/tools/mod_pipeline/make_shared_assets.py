"""Pack the shop rate files of the extra booster packs into mods/shared/assets.lpkg (+ .0).

The shop (ShopRes, engine g_extra_shop) loads its rate files through the game's async table loader, which reads the
mounted archives only: a loader resource override (runtime "resources", hook 0x25E930) is never asked, so a rate file
that exists only there comes back NULL and the game crashes in the table flattener 0x1402bb708 (2026-10-28, the
first shop visit with DZ-BT12). An asset package is mounted with the game's own archive code, so files in it are
seen by every loader. build_presets.py mounts this package in every preset (before the card mods' packages); a rate
file whose pack tile is off is simply never asked for.

python -E make_shared_assets.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_mod  # noqa: E402

SHARED = HERE.parents[2] / "Modding Stuff" / "source" / "mods" / "shared"
ENGINE = SHARED / "native" / "donor_bt10_111" / "vgdd2_engine.c"
SHOP_ROW = re.compile(r'^\s*\{\d+, "([^"]+)", \d+, \d+\},', re.M)


def rate_files() -> list[str]:
    """Every rate file under mods/shared/resources (BT14's was left out of a hand-kept list and crashed the shop,
    2026-11-03). Stops when a pack in the engine's g_extra_shop has no rate file: the shop would crash on it."""
    root = SHARED / "resources"
    found = sorted(p.relative_to(root).as_posix() for p in (root / "table" / "shop" / "pack" / "rate").glob("*/rate_*.tbb"))
    block = ENGINE.read_text(encoding="utf-8", errors="replace").split("g_extra_shop[] = {", 1)[1].split("};", 1)[0]
    missing = [code for code in SHOP_ROW.findall(block)
               if f"table/shop/pack/rate/{code}/rate_{code.replace('-', '_')}.tbb" not in found]
    if missing:
        raise SystemExit(f"no rate file for shop pack(s) {missing}: the shop would crash")
    return found


def main() -> None:
    files = []
    for logical in rate_files():
        rel = logical.lower()
        files.append((*make_mod.path_hash(rel), rel, (SHARED / "resources" / logical).read_bytes()))
    # new game paths that are not tables (donor DZ-LBT02.2.0: Dear Days 1's fight music sound/bgm/BGM_DD1_*.wav)
    extra = SHARED / "assets_extra"
    for path in sorted(p for p in extra.rglob("*") if p.is_file()):
        rel = path.relative_to(extra).as_posix().lower()
        files.append((*make_mod.path_hash(rel), rel, path.read_bytes()))
    n = make_mod.write_assets(SHARED, files)
    print(f"mods/shared/assets.lpkg: {n} files (rate files + assets_extra)")


if __name__ == "__main__":
    main()
