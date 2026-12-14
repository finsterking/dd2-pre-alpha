"""Add a vintage shop trial deck (Buy Deck -> VG-TD) to mods/shared/resources, the way the donor's modtool
deck_updates builds TD08/TD09 (RE notes: memory vgdd2-bt10-vintage "Shop trial decks"):
  deck_recipe_vintage.tbb  header row (recipe id, 0, clan, key card, 1, 1, 88, 42, 39, first vanguard, 0 x5, 257, 0, 0)
                           + a section of (card id, copies) at the recipe's row position
  supply_list.tbb sec 1    code[32], u16 index, u16 DLC 0, u32 group 4
  supply_list.mbb sec 2/3  name / description by index (root = JP text, language/en = EN text)
  shop_buy.tbb sec 1       (index, price, tab 5 = VG-TD, recipe id, 0, 0, 0); --tab 6 = G-TD, our Buy Deck button (the
                           buttons are shop_msg.mbb section 5's rows, counted by the game: add_shop_tab.py)
G units (card type 22) may come on top of the 50: they go into the same recipe list, as the game's own D-SS03 recipe 11
(50 + 8 G units).
Rules: index = 100 + the vintage recipe ROW (the shop preview reads the header by row, buying finds it by id), recipe
id <= 299 and unused, shop row <= 98, appended in the same order to supply sec 1 and shop_buy sec 1. The box art goes
into the owning mod's assets with replace_pack_art.py --deck CODE IMAGE. Re-running replaces this code's entries.

python -E add_deck.py --code TD10 --cards CARDS.json --key TD10/001 --first TD10/013 --clan "Shadow Paladin"
       --name-en "[TD10] Purgatory Revenger" --name-jp "【TD10】\\n奈落の撃退者" --desc-en ... --desc-jp ...
       --list TD10/001:1,TD10/002:2,...   [--price 500]
CARDS.json = the owning mod's data/cards.json (card numbers -> ids).
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
SHARED = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources"
sys.path.insert(0, str(HERE.parent / "donor_modtool"))
import modtool  # noqa: E402
import tbb  # noqa: E402

RECIPE = SHARED / "table/common/deck_recipe/deck_recipe_vintage.tbb"
SUPPLY = SHARED / "table/common/supply/supply_list.tbb"
MBB = {"jp": SHARED / "table/common/supply/supply_list.mbb", "en": SHARED / "language/en/table/common/supply/supply_list.mbb"}
SHOP = SHARED / "table/shop/shop_buy.tbb"
VINTAGE_TABS = (5, 6)          # the Buy Deck buttons of the vintage trial decks (deck index = 100 + vintage recipe row)


def deck_key(code):
    m = re.fullmatch(r"(G-)?TD(\d+)", code)
    return (bool(m.group(1)), int(m.group(2)), "") if m else (True, 999, code)


def sort_decks(supply, shop):
    """The shop lists Buy Deck rows in table order, and a re-run appends its deck last (TD13 / TD14 ended up after the
    G-TDs, user 2026-11-13): the trial-deck rows are put in code order in the slots they already take. Rows keep their
    deck index and recipe, so only the listing order changes."""
    # vintage trial decks = supply index 100+ (100 + recipe row; the last u32 is a group, retail TD01-TD03 have 1-3)
    code_of = {struct.unpack_from("<H", r, 32)[0]: bytes(r[:32]).split(b"\0")[0].decode()
               for r in supply.sections[1].rows if struct.unpack_from("<H", r, 32)[0] >= 100}
    for sec, is_deck, idx_of in ((supply.sections[1], lambda r: struct.unpack_from("<H", r, 32)[0] >= 100,
                                  lambda r: struct.unpack_from("<H", r, 32)[0]),
                                 (shop.sections[1], lambda r: struct.unpack_from("<I", r, 8)[0] in VINTAGE_TABS,
                                  lambda r: struct.unpack_from("<I", r, 0)[0])):
        slots = [k for k, r in enumerate(sec.rows) if is_deck(r)]
        decks = sorted((sec.rows[k] for k in slots), key=lambda r: deck_key(code_of.get(idx_of(r), "")))
        rows = list(sec.rows)
        for k, r in zip(slots, decks):
            rows[k] = r
        sec.rows = rows


def main():
    p = argparse.ArgumentParser()
    for a in ("--code", "--cards", "--key", "--first", "--clan", "--name-en", "--name-jp", "--desc-en", "--desc-jp",
              "--list"):
        p.add_argument(a, required=True)
    p.add_argument("--price", type=int, default=500)
    p.add_argument("--tab", type=int, default=5, help="Buy Deck button: 5 VG-TD, 6 G-TD (add_shop_tab.py)")
    p.add_argument("--rid", type=int, default=0, help="recipe id when max + 1 would pass 299 (must be unused in both tables)")
    args = p.parse_args()
    specs = json.loads(Path(args.cards).read_text(encoding="utf-8-sig"))
    ids = {c["card_number"]: c["card_id"] for c in specs}
    g_units = {c["card_id"] for c in specs if c.get("card_type_id") == 22}
    cards = []
    for item in args.list.split(","):
        code, n = item.rsplit(":", 1)
        if code not in ids:
            sys.exit(f"{code} is not in {args.cards}")
        cards.append((ids[code], int(n)))
    total = sum(n for c, n in cards if c not in g_units)
    if total != 50:
        sys.exit(f"{args.code}: {total} cards (a trial deck has 50)")
    clan = modtool.CLANS[args.clan.lower()]
    code_b = args.code.encode("ascii").ljust(32, b"\0")

    recipes, supply, shop = (tbb.Tbb(f.read_bytes()) for f in (RECIPE, SUPPLY, SHOP))
    mbbs = {lang: tbb.Tbb(f.read_bytes()) for lang, f in MBB.items()}
    # an earlier run of this code: drop its supply rows (by code), its recipe (by key card + first vanguard) and the shop
    # rows of that recipe (by recipe id). Not by deck index: the index follows the recipe's row, so after another deck's
    # re-run two decks could share one, and dropping "index 133" took TD12's shop row with TD13's (user, 2026-11-03).
    supply.sections[1].rows = [r for r in supply.sections[1].rows if bytes(r[:32]) != code_b]
    rows = recipes.sections[0].rows
    old_rid = None                     # a re-run keeps the deck's recipe id: "max + 1" overflowed 299 once TD14 took it
    for k, r in enumerate(rows):
        v = struct.unpack_from("<18H", r, 0)
        if v[3] == ids[args.key] and v[9] == ids[args.first]:
            old_rid = v[0]
            shop.sections[1].rows = [s for s in shop.sections[1].rows if struct.unpack_from("<I", s, 12)[0] != v[0]]
            del rows[k]
            del recipes.sections[k + 1]
            # the recipes after it moved up one row: their decks' index (100 + row) moves with them
            def moved(row, fmt, at, is_deck):
                i = struct.unpack_from(fmt, row, at)[0]
                if i <= 100 + k or not is_deck(row):
                    return row
                row = bytearray(row)
                struct.pack_into(fmt, row, at, i - 1)
                return bytes(row)
            supply.sections[1].rows = [moved(s, "<H", 32, lambda r: struct.unpack_from("<I", r, 36)[0] == 4)
                                       for s in supply.sections[1].rows]
            shop.sections[1].rows = [moved(s, "<I", 0, lambda r: struct.unpack_from("<I", r, 8)[0] in VINTAGE_TABS)
                                     for s in shop.sections[1].rows]
            for m in mbbs.values():
                for sec in (2, 3):
                    for i in range(100 + k + 1, 100 + len(rows) + 2):
                        if m.sections[sec].get(i) is not None:
                            m.sections[sec].set(i - 1, m.sections[sec].get(i))
            break
    row = len(recipes.sections[0].rows)
    idx = 100 + row
    used = {struct.unpack_from("<H", r, 0)[0] for r in recipes.sections[0].rows}
    used |= {struct.unpack_from("<I", r, 12)[0] for r in shop.sections[1].rows}
    # one id space for both regulations: retail never gives a standard and a vintage recipe the same id, and the CPU
    # scripts (add_cpu_*.py) take their ids from the standard table (TD14 first got 294 = Tristen's Silhouette, 2026-11-05)
    standard = tbb.Tbb((RECIPE.parent / "deck_recipe_standard.tbb").read_bytes())
    used |= {struct.unpack_from("<H", r, 0)[0] for r in standard.sections[0].rows}
    rid = old_rid if old_rid is not None and old_rid not in used else max(used) + 1
    if rid > 299 and args.rid:
        if args.rid in used:
            sys.exit(f"recipe id {args.rid} is taken")
        rid = args.rid
    if rid > 299 or len(shop.sections[1].rows) > 98:
        sys.exit("no room: recipe id <= 299 and shop row <= 98")
    if len(recipes.sections) != len(recipes.sections[0].rows) + 1:
        sys.exit("deck_recipe_vintage: sections and recipe rows do not match")
    recipes.sections[0].rows.append(struct.pack("<18H", rid, 0, clan, ids[args.key], 1, 1, 88, 42, 39, ids[args.first],
                                                0, 0, 0, 0, 0, 257, 0, 0))
    recipes.sections.insert(len(recipes.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in cards]))
    supply.sections[1].rows.append(code_b + struct.pack("<HHI", idx, 0, 4))
    shop.sections[1].rows.append(struct.pack("<7I", idx, args.price, args.tab, rid, 0, 0, 0))
    deck_idx = [struct.unpack_from("<H", r, 32)[0] for r in supply.sections[1].rows if struct.unpack_from("<I", r, 36)[0] == 4]
    shop_idx = [struct.unpack_from("<I", r, 0)[0] for r in shop.sections[1].rows if struct.unpack_from("<I", r, 8)[0] in VINTAGE_TABS]
    if len(set(deck_idx)) != len(deck_idx) or len(set(shop_idx)) != len(shop_idx):
        sys.exit(f"two trial decks share a deck index: supply {sorted(deck_idx)}, shop {sorted(shop_idx)}")
    sort_decks(supply, shop)
    texts = {"jp": (args.name_jp, args.desc_jp), "en": (args.name_en, args.desc_en)}
    for lang, m in mbbs.items():
        name, desc = texts[lang]
        m.sections[2].set(idx, name.replace("\\n", "\n").replace("\n", ""))
        m.sections[3].set(idx, desc.replace("\\n", "\n").replace("\n", ""))
    RECIPE.write_bytes(recipes.build())
    SUPPLY.write_bytes(supply.build())
    SHOP.write_bytes(shop.build())
    for lang, m in mbbs.items():
        MBB[lang].write_bytes(m.build())
    print(f"{args.code}: deck index {idx}, recipe {rid} (vintage row {row}), shop row {len(shop.sections[1].rows) - 1}, "
          f"{len(cards)} different cards / {total}")


if __name__ == "__main__":
    main()
