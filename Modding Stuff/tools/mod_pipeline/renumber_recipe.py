"""Give vintage shop trial decks new recipe ids IN PLACE (2026-11-20, user: "Renumber G trial decks" / "authors stuff always
is first!": the author's CPU decks grow from 280 up, his Reguregnus took 282 = our G-TD05).
Only the id changes: deck_recipe_vintage.tbb header field 0 and shop_buy.tbb sec 1 field 3 (+12). Rows, deck indexes
(100 + row), supply rows and texts stay, so no other deck's shop row moves (an add_deck.py re-run would move the deck to the
end). New ids: unused in both recipe tables and the shop, <= 299 (add_deck.py's rule). Then quick_install.py --changed shared.

python -E -X utf8 renumber_recipe.py OLD:NEW [OLD:NEW ...] [--dry-run]
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "donor_modtool"))
import tbb  # noqa: E402

GAME = HERE.parents[2]
SHARED = GAME / "mods" / "shared" / "resources"
VINTAGE = SHARED / "table/common/deck_recipe/deck_recipe_vintage.tbb"
STANDARD = SHARED / "table/common/deck_recipe/deck_recipe_standard.tbb"
SHOP = SHARED / "table/shop/shop_buy.tbb"


def main():
    dry = "--dry-run" in sys.argv
    pairs = [tuple(map(int, a.split(":"))) for a in sys.argv[1:] if a != "--dry-run"]
    vin, std, shop = (tbb.Tbb(p.read_bytes()) for p in (VINTAGE, STANDARD, SHOP))
    vids = [struct.unpack_from("<H", r, 0)[0] for r in vin.sections[0].rows]
    used = set(vids) | {struct.unpack_from("<H", r, 0)[0] for r in std.sections[0].rows}
    used |= {struct.unpack_from("<I", r, 12)[0] for r in shop.sections[1].rows}
    olds = {o for o, _ in pairs}
    for old, new in pairs:
        assert old in vids, f"{old} is not a vintage recipe"
        assert new <= 299 and new not in used - olds and [n for _, n in pairs].count(new) == 1, f"{new} is taken / too big"
    m = dict(pairs)
    rows = []
    for r in vin.sections[0].rows:
        rid = struct.unpack_from("<H", r, 0)[0]
        if rid in m:
            r = bytearray(r)
            struct.pack_into("<H", r, 0, m[rid])
            r = bytes(r)
        rows.append(r)
    vin.sections[0].rows = rows
    shops, n = [], 0
    for s in shop.sections[1].rows:
        rid = struct.unpack_from("<I", s, 12)[0]
        if rid in m:
            s = bytearray(s)
            struct.pack_into("<I", s, 12, m[rid])
            s, n = bytes(s), n + 1
        shops.append(s)
    shop.sections[1].rows = shops
    assert n == len(pairs), f"{n} shop rows for {len(pairs)} recipes"
    print(", ".join(f"{o} -> {nw}" for o, nw in pairs), f"({n} shop rows)", "DRY RUN" if dry else "")
    if not dry:
        VINTAGE.write_bytes(vin.build())
        SHOP.write_bytes(shop.build())


if __name__ == "__main__":
    main()
