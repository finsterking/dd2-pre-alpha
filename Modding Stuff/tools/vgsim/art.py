"""Card face thumbnails for the fight viewer, read from the game (never written) and the mods.

Retail faces: archive `language/en/ui/card/<SET>/256/<SET>_<NUM>.tpc` (2NBF-wrapped RGBA DDS, the face is the
opaque part of a 256x256 texture; donor_modtool.decode reads it). Mod faces: the same paths inside each
`mods/<id>/assets.lpkg` (+ `.0`), which is a LCAC index like the game's. Thumbnails are JPEGs THUMB_W pixels wide,
cached in vgsim/cache/art/<card id>.jpg, embedded in the page as data URIs.
"""
from __future__ import annotations

import base64
import io
import sys
import tempfile
from pathlib import Path

from . import carddb as cdb

CACHE_DIR = cdb.HERE / "cache" / "art"
THUMB_W = 132
MISSING = b""


class Art:
    def __init__(self, db):
        self.db = db["cards"] if "cards" in db else db
        self._arc = None
        self._mods = None
        self._modtool = None
        self._lpkg = None
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------------- sources
    def _tools(self):
        if self._modtool is None:
            sys.path[:0] = [str(cdb.WORK / "tools" / "donor_modtool"), str(cdb.WORK / "authors_repo" / "VGDD2-Fan-Mod")]
            import lpkg
            import modtool
            self._modtool, self._lpkg = modtool, lpkg
            try:
                import ltxf                     # the author's decoder for LTXF faces (D-era sets): BC7 in LZ4
                self._ltxf = ltxf
            except ImportError:
                self._ltxf = None
        return self._modtool, self._lpkg

    def _decode(self, raw):
        """A face texture -> RGBA image: 2NBF (uncompressed DDS, modtool) or LTXF (BC7, upstream ltxf.py)."""
        modtool, _ = self._tools()
        if raw[:4] == b"LTXF":
            if self._ltxf is None:
                raise ValueError("LTXF face without the ltxf decoder (authors_repo/VGDD2-Fan-Mod/ltxf.py)")
            return self._ltxf.decode(raw).convert("RGBA")
        return modtool.decode(raw)

    def _archive(self):
        if self._arc is None:
            modtool, _ = self._tools()
            modtool.set_home(tempfile.mkdtemp(prefix="vgsim_art_"), str(cdb.GAME))
            self._arc = modtool.Archive(modtool.APP_DIR)
        return self._arc

    def _mod_archives(self):
        if self._mods is None:
            _, lpkg = self._tools()
            self._mods = []
            for idx in sorted(d / "assets.lpkg" for d in cdb.mod_dirs() if (d / "assets.lpkg").exists()):
                try:
                    arc = lpkg.Archive(str(idx.parent), index_path=str(idx))
                except Exception:               # noqa: BLE001 (a mod without usable assets: skip it)
                    continue
                arc.pack_path = (lambda d: lambda n: str(d / f"assets.lpkg.{n}"))(idx.parent)
                self._mods.append(arc)
        return self._mods

    @staticmethod
    def _paths(code):
        cs, num = code.split("/", 1)
        for prefix in ("language/en/", ""):
            yield f"{prefix}ui/card/{cs}/256/{cs}_{num}.tpc"

    def _raw(self, card):
        archives = ([self._archive()] if not card.mod else []) + self._mod_archives() + \
            ([self._archive()] if card.mod else [])
        for arc in archives:
            for p in self._paths(card.code):
                e = arc.by_path(p)
                if e:
                    try:
                        return arc.read(e)
                    except Exception:           # noqa: BLE001
                        continue
        return None

    # ---------------------------------------------------------------- thumbnails
    def thumb_bytes(self, cid):
        """JPEG bytes of the card's face, b'' when the game has no face for it."""
        f = CACHE_DIR / f"{cid}.jpg"
        if f.exists():
            return f.read_bytes()
        card = self.db.get(cid)
        data = MISSING
        if card is not None:
            raw = self._raw(card)
            if raw is not None:
                try:
                    img = self._decode(raw)
                    box = img.getchannel("A").getbbox() or (0, 0, img.width, img.height)
                    face = img.crop(box).convert("RGB")
                    h = max(1, round(face.height * THUMB_W / face.width))
                    from PIL import Image
                    face = face.resize((THUMB_W, h), Image.LANCZOS)
                    buf = io.BytesIO()
                    face.save(buf, "JPEG", quality=82, optimize=True)
                    data = buf.getvalue()
                except Exception:               # noqa: BLE001 (an odd texture: no art for this card)
                    data = MISSING
        if data:
            f.write_bytes(data)                 # misses are not cached: a later mod may add the face
        return data

    def data_uri(self, cid):
        b = self.thumb_bytes(cid)
        return "data:image/jpeg;base64," + base64.b64encode(b).decode("ascii") if b else None

    def for_cards(self, cids):
        out = {}
        for cid in sorted(set(cids)):
            uri = self.data_uri(cid)
            if uri:
                out[cid] = uri
        return out
