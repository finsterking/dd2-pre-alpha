"""Check make_custom_fighter.renamed_gtx on the game's layout sheets (reads the game archive, writes nothing).
- the LCAL rebuild with no rename gives the layout's own bytes;
- a fighter below 100 gets the same bytes as the old in-place replace;
- a fighter 100+ (129) gets a sheet whose blocks still walk to the end of the file and whose names are the ones the game asks
  for ("ANID_FIGHT_STATUS_FACE_CHR%02d_...", exe 0x14006c1d0).

python -E -X utf8 check_fighter_gtx.py
"""
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import comp  # noqa: E402
import make_custom_fighter as mcf  # noqa: E402


def tail(g):
    """[(magic, offset, size)] from GFAN to the end; stops if the sizes do not land on the end."""
    o, out = struct.unpack_from("<I", g, 12)[0], []
    while o < len(g):
        size = struct.unpack_from("<I", g, o + 4)[0]
        assert size and o + size <= len(g), ("block sizes do not walk to the end", o, size, len(g))
        out.append((g[o:o + 4], o, size))
        o += size
    return out


def lcal_names(g):
    names = []
    for magic, o, size in tail(g):
        if magic == b"LCAL":
            count = struct.unpack_from("<I", g, o + 12)[0]
            for off in struct.unpack_from(f"<{count}I", g, o + 20):
                assert 16 + 4 * (count + 1) <= off < size, ("name offset outside its block", off, size)
                names.append(g[o + off:g.index(b"\0", o + off)].decode())
    return names


def main():
    mcf.modtool.set_home(tempfile.mkdtemp(prefix="check_gtx_"), str(mcf.GAME))
    arc = mcf.modtool.Archive(mcf.modtool.APP_DIR)
    layout = 1
    for kind, pat in mcf.KINDS.items():
        d = arc.read(arc.by_path(pat.format(layout)))
        gtx = next(d[a:a + s] for n, a, s in comp.directory(d) if n.endswith(".gtx"))
        for magic, o, size in tail(gtx):
            if magic == b"LCAL":
                mcf.NUMBER = layout
                assert mcf.renamed_lcal(gtx[o:o + size], layout) == gtx[o:o + size], (kind, "LCAL rebuild changed the layout's block")
        mcf.NUMBER = 66
        old = gtx.replace(b"CHR01", b"CHR66").replace(b"ch_001", b"ch_066").replace(b"CHA_001", b"CHA_066")
        assert mcf.renamed_gtx(gtx, layout) == old, (kind, "fighter 66 differs from the in-place replace")
        mcf.NUMBER = 129
        new = mcf.renamed_gtx(gtx, layout)
        before, after = lcal_names(gtx), lcal_names(new)
        assert after == [n.replace("CHR01", "CHR129") for n in before] and b"CHR01" not in new, kind
        assert [(m, s) for m, _, s in tail(new) if m != b"LCAL"] == [(m, s) for m, _, s in tail(gtx) if m != b"LCAL"], kind
        want = {"status": "ANID_FIGHT_STATUS_FACE_CHR129_BODY_00", "cface": "ANID_FIGHT_CUTIN_FACE_CHR129_BODY_00"}.get(kind)
        assert want is None or want in after, (kind, want)
        print(kind, "ok:", len(gtx), "->", len(new), "bytes,", len(after), "names", [n for n in after if "CHR" in n][:2])
    print("all ok")


if __name__ == "__main__":
    main()
