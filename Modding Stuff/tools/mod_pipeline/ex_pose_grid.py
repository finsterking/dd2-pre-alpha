"""Check sheet for ex_action_pose.py: per EX fighter, the part of its VS picture the game shows (VS_WINDOW) next to its CPU plate
(plate_crop), retail Yuki first. Writes output/ex_vs_and_plate_check.png.

python -E -X utf8 ex_pose_grid.py [KEY ...]
"""
import json
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ex_action_pose as E  # noqa: E402
import slice_fighter_pages as T  # noqa: E402

WORK = HERE.parents[1]


def retail_vs(n):
    arc = T.modtool.Archive(str(T.GAME / "app"))
    d = arc.read(arc.by_path(f"ui/vs/vs_char_{n:02d}.tpc"))
    _, hdr, _ = struct.unpack_from("<III", d, 4)
    off, _, size = struct.unpack_from("<III", d, 0x10 + 0x80)
    b = d[hdr + off:hdr + off + size]
    h, w = struct.unpack_from("<II", b, 12)
    head = 148 if len(b) >= 148 + w * h * 4 else 128          # DX10 pages carry 20 more header bytes
    return Image.frombytes("RGBA", (w, h), b[head:head + w * h * 4])


def main(keys):
    keys = keys or sorted(p.parent.parent.name for p in (WORK / "sets" / "fighters").glob("ex_*/art_src/vs.png"))
    rows = [("retail Yuki", retail_vs(1), [357, 395, 1624, 848])]
    for k in keys:
        spec = json.loads((WORK / "sets" / "fighters" / k / "fighter.json").read_text(encoding="utf-8"))
        rows.append((k[3:], Image.open(WORK / "sets" / "fighters" / k / "art_src" / "vs.png"), spec.get("plate_crop")))
    W = E.VS_WINDOW
    vw, vh, pw, ph = (W[2] - W[0]) // 5, (W[3] - W[1]) // 5, 1267 // 5, 453 // 5
    cols, cell = 5, (vw + pw + 12, max(vh, ph) + 18)
    sheet = Image.new("RGB", (cols * cell[0], ((len(rows) + cols - 1) // cols) * cell[1]), (44, 46, 52))
    dr = ImageDraw.Draw(sheet)
    for i, (name, im, box) in enumerate(rows):
        t = Image.new("RGBA", (2048, 2048), (40, 70, 72, 255))
        t.alpha_composite(im.convert("RGBA"))
        x, y = (i % cols) * cell[0], (i // cols) * cell[1]
        sheet.paste(t.crop(W).resize((vw, vh)), (x, y + 16))
        if box:
            sheet.paste(t.crop(box).resize((pw, ph)), (x + vw + 6, y + 16))
        dr.text((x + 3, y + 2), name, fill=(230, 230, 230))
    out = WORK / "output" / "ex_vs_and_plate_check.png"
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main(sys.argv[1:])
