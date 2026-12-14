"""Add a mod's booster pack (deck-builder "Booster Pack" tile + shop data) to the shared resources, the way the donor's
`modtool.py build-packs` builds its fan packs, but appended to mods/shared/resources (which already hold the donor's
three fan packs + CUSTOM) instead of rebuilding from the unmodded game:
  supply_list.tbb      section 0: one tile row (code[32], u16 index = next row, u16 DLC 0, u32 flags, u32 sort id)
  supply_list.mbb      jp + en: name (section 0) / description (section 1) keyed by the index
  pack_list.tbb        one section = the pack's card ids (the tile lists them)
  shop_buy.tbb         section 7: the 3 featured card ids of this index
  rate/<CODE>/rate_<CODE>.tbb   from the game's rate file of `rates_from`, weights per rarity group (donor RARITY_GROUP)
  textures             logo (512x256) + list-pack art (256x512) at the donor's archive paths, written into
                       --assets-out for make_mod.py --extra-assets
Selling it in the shop also needs an engine g_extra_shop row {index, code, price, tab} (vgdd2_engine.c), and the rate
file in build_presets.py SHARED_ORDER. Re-running replaces this code's earlier rows.

python -E add_pack.py --mod dzbt12 --code DZ-BT12 --sort 412 --logo LOGO.png --art PACK.png --featured A B C
       --name-en "..." --name-jp "..." --desc-en "..." --desc-jp "..." --assets-out DIR [--rates-from DZ-BT08]
"""
import argparse
import copy
import json
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
SHARED = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources"
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import modtool  # noqa: E402
import tbb  # noqa: E402
from PIL import Image  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    for a in ("--mod", "--code", "--logo", "--art", "--name-en", "--name-jp", "--desc-en", "--desc-jp", "--assets-out"):
        p.add_argument(a, required=True)
    p.add_argument("--sort", type=int, required=True)
    p.add_argument("--featured", nargs=3, required=True)
    p.add_argument("--rates-from", default="DZ-BT08")
    p.add_argument("--template", default="DZ-BT10", help="supply tile to copy (a sold pack; BT10 for vintage)")
    p.add_argument("--cards", help="cards.json to read (default: mods/<mod>/data/cards.json)")
    args = p.parse_args()

    modtool.set_home(tempfile.mkdtemp(prefix="add_pack_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)          # read-only: the game's rate file and texture templates
    cards_path = Path(args.cards) if args.cards else GAME / "Modding Stuff" / "source" / "mods" / args.mod / "data" / "cards.json"
    cards = json.loads(cards_path.read_text(encoding="utf-8-sig"))
    in_pack = [c for c in cards if c["copies"] > 0]   # tokens (copies 0) are not in packs
    ids = {c["card_number"]: c["card_id"] for c in cards}

    # supply_list.tbb: drop an earlier row of this code, append the new one
    sp = SHARED / modtool.SUPPLY_TBB
    supply = tbb.Tbb(sp.read_bytes())
    old_rows = list(supply.sections[0].rows)
    old_pos = next((k for k, r in enumerate(old_rows) if bytes(r[:32]).split(b"\0")[0].decode() == args.code), None)
    rows = [r for r in old_rows if bytes(r[:32]).split(b"\0")[0].decode() != args.code]
    template_row = bytes(next((r for r in rows if bytes(r[:32]).split(b"\0")[0] == args.template.encode()),
                              rows[-1]))  # a sold pack
    # a re-run keeps the pack's tile (the engine's g_extra_shop row names it); a new pack takes the next free one
    idx = (struct.unpack_from("<H", old_rows[old_pos], 32)[0] if old_pos is not None
           else max(struct.unpack_from("<H", r, 32)[0] for r in rows) + 1)
    if idx > modtool.MAX_PACK_INDEX:
        sys.exit(f"no free tile index (max {modtool.MAX_PACK_INDEX})")
    row = bytearray(template_row)
    row[:32] = args.code.encode("ascii").ljust(32, b"\0")
    struct.pack_into("<HH", row, 32, idx, 0)
    struct.pack_into("<I", row, len(row) - 4, args.sort)
    rows.insert(old_pos if old_pos is not None else len(rows), bytes(row))
    supply.sections[0].rows = rows
    sp.write_bytes(supply.build())

    # pack_list.tbb: section idx = card ids
    pl = SHARED / modtool.PACK_LIST
    plist = tbb.Tbb(pl.read_bytes())
    while len(plist.sections) <= idx:
        plist.sections.append(copy.deepcopy(plist.sections[-1]))
    plist.sections[idx].rows = [struct.pack("<I", c["card_id"]) for c in in_pack]
    pl.write_bytes(plist.build())

    # names / descriptions
    for path, name, desc in ((modtool.SUPPLY_MBB["jp"], args.name_jp, args.desc_jp),
                             (modtool.SUPPLY_MBB["en"], args.name_en, args.desc_en)):
        f = SHARED / path
        if not f.exists():
            continue
        m = tbb.Tbb(f.read_bytes())
        m.sections[0].set(idx, name.replace("\\n", "\n"))
        m.sections[1].set(idx, desc.replace("\\n", "\n"))
        f.write_bytes(m.build())

    # shop_buy.tbb section 7: three featured cards per pack index
    sb = SHARED / modtool.SHOP_BUY
    shop_buy = tbb.Tbb(sb.read_bytes())
    sec7 = shop_buy.sections[7].rows
    featured = [struct.pack("<I", ids[c]) for c in args.featured]
    while len(sec7) < 3 * idx:
        sec7.append(struct.pack("<I", 0))
    sec7[3 * idx:3 * idx + 3] = featured
    sb.write_bytes(shop_buy.build())

    # rate file (weights of the source pack per rarity group)
    rates = tbb.Tbb(arc.read(arc.by_path(modtool.rate_path(args.rates_from))))
    weights = []
    for sec in rates.sections[:2]:
        w = {}
        for r in sec.rows:
            _, grp, wt = struct.unpack("<III", r)
            w[grp] = min(w.get(grp, wt), wt)
        weights.append(w)
    groups = {c["card_id"]: modtool.RARITY_GROUP.get(c["rarity_id"], 5) for c in in_pack}
    for k, sec in enumerate(rates.sections[:2]):
        sec.rows = [struct.pack("<III", cid, g, weights[k][g]) for cid, g in sorted(groups.items()) if g in weights[k]]
        if not sec.rows:
            sys.exit(f"rate section {k} would be empty")
    rp = SHARED / modtool.rate_path(args.code)
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_bytes(rates.build())

    # textures -> assets folder (archive paths)
    out = Path(args.assets_out)
    logo_t = arc.read(arc.by_path(modtool.LOGO_PATH.format(modtool.LOGO_TEMPLATE)))
    list_t = arc.read(arc.by_path(modtool.LISTPACK_PATH.format(args.rates_from)))
    logo = modtool.renamed_texture(modtool.encode(logo_t, modtool.logo_page(Image.open(args.logo).convert("RGBA"))),
                                   f"{args.code}_LogoPack.dds")
    art = modtool.renamed_texture(modtool.encode(list_t, modtool.listpack_page(Image.open(args.art).convert("RGBA"))),
                                  f"{args.code}_ListPack.dds")
    for prefix in modtool.LOGO_PREFIXES:
        for path, data in ((prefix + modtool.LOGO_PATH.format(args.code), logo),
                           (prefix + modtool.LISTPACK_PATH.format(args.code), art)):
            f = out / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
    print(f"{args.code}: tile index {idx}, {len(in_pack)} cards, rate file {modtool.rate_path(args.code)}, "
          f"textures in {out}")
    print(f"engine row to add to g_extra_shop: {{{idx}, \"{args.code}\", 300, 4}}")


if __name__ == "__main__":
    main()
