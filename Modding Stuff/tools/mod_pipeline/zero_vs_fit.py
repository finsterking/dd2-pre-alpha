"""VS picture of a Vanguard ZERO fighter set framed like the retail ones (2026-12-02, RP fighters Matt 58 / Tristen 59 / Hao 60 /
Harvey 62; user: "there vs pictures" ended in hard horizontal cuts mid-screen).

    python -E -X utf8 zero_vs_fit.py KEY [KEY ...] [--write] [--preview FILE]

The ZERO sets have no hand-made VS picture: fanpages.set_art / make_custom_fighter.art_files fall back to main.png moved down
"vs_shift_y" and fitted to 2048, which shows the whole small figure with the ZERO picture's flat lower edge on screen (the
author's own ZERO sets 120 / 153 do the same). His EX fighters get art_src/vs.png from vsfit.py (DZ-BT12.1.5+, Tristen /
Iyako): the picture scaled so eye-to-chin equals a retail VS picture's (base 45 Suzune Rokuoin or 9 Kana Aoyama) and placed
so its eye midpoint lands on the base's, and an edge of the art that would show on screen as a straight cut fades out over
FADE px. This is that rule (vsfit.fit, ported) with main.png (2048 square, eyes at (1010, 285), 76 px apart) as the source.

fighter.json "vs_fit" {"base": 45 | 9, "eyes": [x, y], "chin": [x, y]} (points measured on main.png; optional "nudge" [dx, dy])
-> --write saves art_src/vs.png, which both builders use as the VS picture. Rerun after any main.png change.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
SETS = WORK / "sets" / "fighters"
# retail VS pictures the author's vs_fit.json measures against (chars/ex_fighters/vs_fit.json "bases")
BASES = {45: {"name": "Suzune Rokuoin", "eyes": (993, 570), "chin": (1024, 754)},
         9: {"name": "Kana Aoyama", "eyes": (997, 584), "chin": (1039, 770)}}
FADE = 96                       # source px over which art cut by the picture's border fades out when that cut would show


def length(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def on_screen(cx, cy):
    """vsfit.on_screen: which players' panels show canvas point (cx, cy) (the VS screen draws the 2048 canvas 1:1 on 1920x1080
    at (-575, -150) on the left and (+476, -150) on the right; the panels split along a slant)."""
    sy = cy - 150
    if not 0 <= sy < 1080:
        return []
    who = []
    if 0 <= cx - 575 < 1103 - 282 * sy / 1020:
        who.append("left player")
    if 1124 - 309 * sy / 1080 - 20 < cx + 476 < 1920:
        who.append("right player")
    return who


def lower_edge(src):
    """Row of the figure's own flat lower cut (the ZERO picture's border), or None: the lowest row with art, when it holds a
    long run of opaque pixels (a figure that ends in a point / fades has none)."""
    a = np.asarray(src.getchannel("A"))
    rows = np.nonzero((a > 32).any(1))[0]
    if not len(rows):
        return None
    y = int(rows[-1])
    for yy in range(y, max(y - 6, 0), -1):          # the mask's last rows can be antialiased
        if (a[yy] > 200).sum() > 40:
            return yy
    return None


def cut_edges(src, s, off, edge_y):
    """Straight cuts that land on screen after the fit: the canvas border (vsfit.cut_edges) and the figure's own lower cut."""
    a = src.getchannel("A")
    w, h = src.size
    problems = []
    borders = {"left": [(0, y) for y in range(0, h, 4)], "right": [(w - 1, y) for y in range(0, h, 4)],
               "top": [(x, 0) for x in range(0, w, 4)], "bottom": [(x, h - 1) for x in range(0, w, 4)]}
    if edge_y is not None:
        borders["figure bottom"] = [(x, edge_y) for x in range(0, w, 4)]
    for side, pts in borders.items():
        seen = {}
        for x, y in pts:
            if a.getpixel((x, y)) > 32:
                cx, cy = off[0] + (x + (side == "right")) * s, off[1] + (y + (side in ("bottom", "figure bottom"))) * s
                for who in on_screen(cx, cy):
                    seen.setdefault(who, []).append(cy if side in ("left", "right") else cx)
        for who, at in seen.items():
            what = "y" if side in ("left", "right") else "x"
            problems.append(f"{side} cut is on screen for the {who} (canvas {what} {min(at):.0f}-{max(at):.0f})")
    return problems


def fit(src, item):
    """(fitted 2048 RGBA, scale, offset, faded sides, problems left) for a main.png source and its "vs_fit" item."""
    base = BASES[int(item["base"])]
    s = length(base["eyes"], base["chin"]) / length(item["eyes"], item["chin"])
    size = round(src.width * s)
    s = size / src.width
    nx, ny = item.get("nudge", (0, 0))
    ox = round(base["eyes"][0] - item["eyes"][0] * s) + nx
    oy = round(base["eyes"][1] - item["eyes"][1] * s) + ny
    edge_y = lower_edge(src)
    sides = sorted({p.split(" cut")[0] for p in cut_edges(src, s, (ox, oy), edge_y)})
    if sides:
        a = np.asarray(src).astype(np.float64)
        ramp = np.clip(np.arange(src.width) / FADE, 0, 1)
        for side in sides:
            if side == "left":
                a[:, :, 3] *= ramp[None, :]
            elif side == "right":
                a[:, :, 3] *= ramp[None, ::-1]
            elif side == "top":
                a[:, :, 3] *= ramp[:, None]
            elif side == "bottom":
                a[:, :, 3] *= ramp[::-1, None]
            elif side == "figure bottom":           # fade the figure out over FADE px above its own flat cut
                col = np.clip((edge_y + 1 - np.arange(src.height)) / FADE, 0, 1)
                a[:, :, 3] *= col[:, None]
        src = Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), "RGBA")
    small = src.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")     # premultiplied: no dark fringes
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    x0, y0 = max(ox, 0), max(oy, 0)
    out.alpha_composite(small, (x0, y0), (x0 - ox, y0 - oy, min(size, src.width - ox), min(size, src.height - oy)))
    left = cut_edges(out, 1.0, (0, 0), lower_edge(out) if "figure bottom" not in sides else None)
    return out, s, (ox, oy), sides, left


def vs_screen(left, right, eye_y=570):
    """vsfit.vs_screen: the 1920x1080 VS screen, left picture at canvas - (575, 150), right at canvas + (476, -150)."""
    scr = Image.new("RGBA", (1920, 1080), (40, 44, 70, 255))
    lay_l = Image.new("RGBA", (1920, 1080))
    lay_l.alpha_composite(left, (0, 0), (575, 150, 575 + 1920, 150 + 1080))
    lay_r = Image.new("RGBA", (1920, 1080))
    lay_r.alpha_composite(right, (476, 0), (0, 150, 1920 - 476, 150 + 1080))
    for lay, poly in ((lay_l, [(0, 0), (1103, 0), (804, 1080), (0, 1080)]),
                      (lay_r, [(1104, 0), (1920, 0), (1920, 1080), (795, 1080)])):
        mask = Image.new("L", (1920, 1080), 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        lay.putalpha(Image.composite(lay.getchannel("A"), mask, mask))
        scr.alpha_composite(lay)
    ImageDraw.Draw(scr).line([(1103, 0), (804, 1080)], fill=(255, 255, 255, 255), width=3)
    return scr


def old_vs(folder, spec):
    """What the builders draw without art_src/vs.png: main.png moved down vs_shift_y, fitted to 2048 (main is 2048 already)."""
    main = Image.open(folder / "main.png").convert("RGBA")
    shift = spec.get("vs_shift_y", 0)
    out = Image.new("RGBA", main.size, (0, 0, 0, 0))
    out.alpha_composite(main.crop((0, 0, main.width, main.height - shift)), (0, shift))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("keys", nargs="+")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--preview", help="PNG: per fighter the VS screen before | after (left player side, right = after on the right)")
    args = ap.parse_args()
    tiles = []
    for key in args.keys:
        folder = SETS / key
        spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        item = spec.get("vs_fit")
        if not item:
            sys.exit(f"{key}: no fighter.json \"vs_fit\" (base, eyes, chin measured on main.png)")
        src = Image.open(folder / "main.png").convert("RGBA")
        if src.size != (2048, 2048):
            sys.exit(f"{key}: main.png is {src.size}, expected 2048 x 2048")
        out, s, off, sides, left = fit(src, item)
        print(f"{key}: scale {s:.3f}, offset {off}, base #{item['base']}"
              + (f", faded the {' / '.join(sides)} cut" if sides else "") + (f"; STILL ON SCREEN: {left}" if left else ""))
        if args.write:
            out.save(folder / "art_src" / "vs.png", optimize=True)
            print(f"  wrote {folder / 'art_src' / 'vs.png'}")
        if args.preview:
            before = old_vs(folder, spec)
            tiles.append(vs_screen(before, out).resize((960, 540), Image.LANCZOS))
    if args.preview and tiles:
        sheet = Image.new("RGB", (960, 540 * len(tiles)))
        for i, t in enumerate(tiles):
            sheet.paste(t.convert("RGB"), (0, 540 * i))
        sheet.save(args.preview)
        print(f"preview -> {args.preview}")


if __name__ == "__main__":
    main()
