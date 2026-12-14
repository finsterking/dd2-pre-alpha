"""Add or replace a mod's shop / deck-builder art inside mods/<mod>/assets.lpkg, without rebuilding the mod: the other
entries are copied as they are. Textures are made like the donor's build-packs (logo_page / listpack_page / deck_page
on the game's templates), at root + language/en/ paths. Asset packages are not hash-pinned: no preset rebuild.

python -E replace_pack_art.py --mod dzbt12 --code DZ-BT12 [--logo LOGO.png] [--art PACK.png] [--rates-from DZ-BT08]
python -E replace_pack_art.py --mod vintage_bt10 --deck TD08 td08_deck.png --deck TD09 td09_deck.png
(2026-10-29: the trial deck art TD08/TD09 was in no package -> black boxes in the shop's VG-TD tab.)
"""
from __future__ import annotations

import argparse
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import make_mod  # noqa: E402
import modtool  # noqa: E402
from PIL import Image  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--mod", required=True)
    p.add_argument("--code", help="booster code for --logo / --art")
    p.add_argument("--logo")
    p.add_argument("--art")
    p.add_argument("--deck", nargs=2, action="append", default=[], metavar=("CODE", "IMAGE"))
    p.add_argument("--rates-from", default="DZ-BT08", help="pack whose list-pack texture is the template")
    args = p.parse_args()

    modtool.set_home(tempfile.mkdtemp(prefix="pack_art_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)          # read-only: texture templates
    pages = []                                       # (archive path, texture)
    if args.logo:
        t = arc.read(arc.by_path(modtool.LOGO_PATH.format(modtool.LOGO_TEMPLATE)))
        tex = modtool.renamed_texture(modtool.encode(t, modtool.logo_page(Image.open(args.logo).convert("RGBA"))),
                                      f"{args.code}_LogoPack.dds")
        pages.append((modtool.LOGO_PATH.format(args.code), tex))
    if args.art:
        t = arc.read(arc.by_path(modtool.LISTPACK_PATH.format(args.rates_from)))
        tex = modtool.renamed_texture(modtool.encode(t, modtool.listpack_page(Image.open(args.art).convert("RGBA"))),
                                      f"{args.code}_ListPack.dds")
        pages.append((modtool.LISTPACK_PATH.format(args.code), tex))
    for code, image in args.deck:
        t = arc.read(arc.by_path(modtool.DECK_ART_PATH.format(modtool.DECK_ART_TEMPLATE)))
        tex = modtool.renamed_texture(modtool.encode(t, modtool.deck_page(Image.open(image).convert("RGBA"))),
                                      f"{code}_deck.dds")
        pages.append((modtool.DECK_ART_PATH.format(code), tex))
    new = {}
    for path, tex in pages:
        for prefix in modtool.LOGO_PREFIXES:
            rel = (prefix + path).lower()
            new[tuple(make_mod.path_hash(rel))] = (rel, tex)

    mod = GAME / "Modding Stuff" / "output" / "test_mods" / args.mod
    raw = make_mod.lcd1_unpack((mod / "assets.lpkg").read_bytes())
    if (len(raw) - 16) % 32:
        sys.exit("assets.lpkg index is not 16 + 32 * rows bytes: not a package this tool knows")
    files, replaced = [], 0
    with open(mod / "assets.lpkg.0", "rb") as f:
        for n in range((len(raw) - 16) // 32):
            h1, h2, part, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            if part != 0:
                sys.exit(f"row {n}: part {part} (only single-part packages are handled)")
            if (h1, h2) in new:
                replaced += 1
                continue
            f.seek(off)
            files.append((h1, h2, "", f.read(size)))
    files += [(h1, h2, rel, data) for (h1, h2), (rel, data) in new.items()]
    n = make_mod.write_assets(mod, files)
    print(f"{args.mod}: {replaced} textures replaced, {len(new) - replaced} added; {n} entries")


if __name__ == "__main__":
    main()
