"""Close the pinholes background removal left in fighter art. Inside the figure, tiny transparent spots keep their real colour underneath, so only alpha changes: they show the background
through the hair in game. Also makes the figure's body fully opaque (it comes out near 250). Real gaps, between hair strands or under an arm, are larger and hold background colour, and stay open.
Originals go to art_src/originals once.

python -E -X utf8 fix_art_alpha.py KEY [--count]     art_src/*.png, or main.png when the package has no art_src; --count reports and writes nothing
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
SOLID = 200               # at or above this a pixel counts as part of the figure
MAX_HOLE = 400            # pixels on a 2048 image; scaled for smaller ones
BACKGROUND_DISTANCE = 45  # a hole whose hidden colour is this close to the background is a real gap


def components(mask):
    """4-connected components of a boolean array, as lists of (y, x)."""
    h, w = mask.shape
    seen = np.zeros(mask.shape, bool)
    out = []
    for y0, x0 in zip(*[a.tolist() for a in np.nonzero(mask)]):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        out.append(pts)
    return out


def clean(path, write):
    arr = np.array(Image.open(path).convert("RGBA"))
    alpha = arr[:, :, 3]
    limit = MAX_HOLE * arr.shape[0] * arr.shape[1] / (2048 * 2048)
    corners = [arr[0, 0, :3], arr[0, -1, :3], arr[-1, 0, :3], arr[-1, -1, :3]]
    background = np.mean(corners, axis=0)
    filled = kept = 0
    for pts in components(alpha < SOLID):
        if len(pts) > limit:
            continue
        ys, xs = np.array(pts).T
        colour = arr[ys, xs, :3].mean(axis=0)
        if np.abs(colour - background).max() < BACKGROUND_DISTANCE:
            kept += 1
            continue
        alpha[ys, xs] = 255
        filled += 1
    solid = alpha >= SOLID
    # edge pixels stay soft: only pixels whose four neighbours are all solid become fully opaque
    inner = solid.copy()
    inner[1:] &= solid[:-1]
    inner[:-1] &= solid[1:]
    inner[:, 1:] &= solid[:, :-1]
    inner[:, :-1] &= solid[:, 1:]
    alpha[inner] = 255
    if write:
        Image.fromarray(arr, "RGBA").save(path)
    return filled, kept


def main():
    key = sys.argv[1]
    write = "--count" not in sys.argv
    folder = WORK / "sets" / "fighters" / key
    src = folder / "art_src"
    files = sorted(src.glob("*.png")) if src.is_dir() else [folder / "main.png"]
    if write and src.is_dir():
        keep = src / "originals"
        keep.mkdir(exist_ok=True)
        for f in files:
            if not (keep / f.name).exists():
                shutil.copyfile(f, keep / f.name)
    total = 0
    for f in files:
        filled, kept = clean(f, write)
        total += filled
        print(f.name, "holes closed", filled, "left open", kept, flush=True)
    print(key, "total", total)


if __name__ == "__main__":
    main()
