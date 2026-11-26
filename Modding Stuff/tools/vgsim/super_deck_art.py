"""Card thumbnails for the Super deck library page (super_deck_text.py -> readable/index.html shows them on a click).

readable/img/<Super card id>.jpg, 132 px wide: our cards from the game / our mods (art.Art, the fight viewer's thumbnails),
Super-only cards from the extracted faces (F:\\DD2 Super Mod Data\\sets\\<era>\\<set>\\faces\\<SET>_<NUM>.png). Existing
thumbnails are kept, so a rerun only makes the new ones.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.super_deck_art
"""
from __future__ import annotations

import io
import pickle
from pathlib import Path

from . import carddb as cdb
from .art import THUMB_W, Art
from .super_decks import SUPER_CACHE, matcher
from .super_deck_text import OUT, SRC, counts

SETS = Path(r"F:\DD2 Super Mod Data\sets")
IMG = OUT / "img"


def used_ids():
    ids = set()
    for fname in ("vintage.tsv", "standard.tsv"):
        for line in (SRC / fname).read_text(encoding="utf-8").splitlines():
            c = line.split("\t")
            if line.startswith("#") or len(c) < 11:
                continue
            ids.update(int(x) for x in c[7].split(",") if x.strip())
            ids.update(i for i, _ in counts(c[8]) + counts(c[9]))
    return ids


def face_index():
    """{'DZ-BT01_019': path} for every extracted Super face."""
    return {p.stem.upper(): p for p in SETS.glob("*/*/faces/*.png")}


def png_thumb(path):
    from PIL import Image
    with Image.open(path) as im:
        im = im.convert("RGB")
        h = max(1, round(im.height * THUMB_W / im.width))
        im = im.resize((THUMB_W, h), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=82, optimize=True)
        return buf.getvalue()


def main():
    sup = pickle.load(open(SUPER_CACHE, "rb"))["cards"]
    ours = cdb.load_db()
    match = matcher(ours["cards"], sup)
    art, faces = Art(ours), face_index()
    IMG.mkdir(parents=True, exist_ok=True)
    made = kept = none = 0
    ids = sorted(used_ids())
    for k, sid in enumerate(ids):
        out = IMG / f"{sid}.jpg"
        if out.exists():
            kept += 1
            continue
        data = b""
        c = match(sid)
        if c is not None:
            data = art.thumb_bytes(c.id)
        if not data and sid in sup:
            p = faces.get(sup[sid].code.upper().replace("/", "_").split(" ")[0])
            if p is not None:
                data = png_thumb(p)
        if data:
            out.write_bytes(data)
            made += 1
        else:
            none += 1
        if k % 1000 == 0:
            print(f"  {k}/{len(ids)}", flush=True)
    print(f"{len(ids)} cards: {made} new thumbnails, {kept} kept, {none} without a face -> {IMG}")


if __name__ == "__main__":
    main()
