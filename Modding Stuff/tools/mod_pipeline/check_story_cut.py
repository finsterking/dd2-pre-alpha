"""How much of each fighter set's picture falls outside the story sheet's body boxes (user 2026-11-13: "a lot of chars are like
this, cut off parts": a raised hand ends at a straight edge on the navigator picture). slice_art_src.py cuts main.png by the retail
layout's boxes, so art left or right of the widest body box is lost. Reads sets/fighters/*/fighter.json + main.png, writes nothing.

python -E -X utf8 check_story_cut.py [KEY ...]
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import slice_art_src  # noqa: E402
import slice_fighter_pages as T  # noqa: E402


def body_span(arc, layout):
    """(left, top, right, bottom) on screen of everything the story sheet draws from page 0."""
    kind, pattern, size, anchor, width = T.LAYOUTS["ch_057_8888"]
    gtx = T.page_gtx(arc, pattern, layout)
    rects = T.fanchars.gfuv_rects(gtx)[0]
    boxes = [(x, y, w, h) for parts in T.fanchars.gtsh_parts(gtx)[2] for pg, box, x, y, w, h in parts
             if pg == 0 and w > 0 and h > 0 and rects[box][2] > 0]
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)


def cut(folder, spans, arc):
    """(px lost left, px lost right, the story_scale at which nothing is lost sideways) for one set, or None."""
    if not (folder / "fighter.json").exists() or not (folder / "main.png").exists():
        return None
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
    if "art" not in spec:
        return None
    layout = spec.get("layout_from", 1)
    if layout not in spans:
        spans[layout] = body_span(arc, layout)
    left, top, right, bottom = spans[layout]
    anchor = T.LAYOUTS["ch_057_8888"][3]
    scale = float(spec.get("story_scale", 0.92))
    ex, ey = spec["art"]["story_eyes"]
    alpha = np.asarray(Image.open(folder / "main.png").getchannel("A")) > 40
    rows = alpha[: int(ey + (bottom - anchor[1]) / scale)]          # only what the boxes reach downwards
    xs = np.nonzero(rows.any(0))[0]
    a, b = xs.min(), xs.max()
    lost_l = max(0, left - (anchor[0] + (a - ex) * scale))
    lost_r = max(0, (anchor[0] + (b - ex) * scale) - right)
    fit = min((anchor[0] - left) / max(1, ex - a), (right - anchor[0]) / max(1, b - ex))
    return round(lost_l), round(lost_r), round(min(scale, fit), 3), scale


def main():
    T.modtool.set_home(tempfile.mkdtemp(prefix="cut_"), str(T.GAME))
    arc = T.modtool.Archive(T.modtool.APP_DIR)
    sets = T.WORK / "sets" / "fighters"
    spans, bad = {}, 0
    for folder in ([sets / k for k in sys.argv[1:]] or sorted(p for p in sets.iterdir() if p.is_dir())):
        r = cut(folder, spans, arc)
        if r and (r[0] > 8 or r[1] > 8):
            bad += 1
            print(f"{folder.name:34} lost left {r[0]:4} px, right {r[1]:4} px; story_scale {r[3]} -> {r[2]} would fit")
    print("body boxes on screen (left, top, right, bottom):", spans, "| sets with a cut:", bad)


if __name__ == "__main__":
    main()
