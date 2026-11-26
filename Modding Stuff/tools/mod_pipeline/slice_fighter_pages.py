"""Build DD2 fighter atlas pages by sampling source rectangles from main.png.

Each page uses the game layout's sprite positions, atlas rectangles, and the
page-specific eye anchor supplied by the package contract. No body/head masks
or synthetic facial components are applied.

python -E -X utf8 slice_fighter_pages.py KEY
"""
from __future__ import annotations

import json
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import comp  # noqa: E402
import fanchars  # noqa: E402
import modtool  # noqa: E402

SILHOUETTE = (1, 1, 794, 705)
LAYOUTS = {
    "ch_057_8888": ("adv", "ui/adv/ch/{0:02d}/ch_{0:02d}_pk.cmp", (4096, 2048), (954, 364), 180),
    "status_face_CHR57_8888": ("status", "ui/character/status_face/{0:02d}/ch_{0:02d}_pk.cmp",
                                (512, 512), (122.5, 116.5), 99),
    "CHR57_8888": ("cface", "ui/character/cutin_face/{0:02d}/ch_{0:02d}_pk.cmp",
                   (1024, 1024), (519, 412), 258),
    "cutinchr_CHR57_8888": ("cchara", "ui/character/cutin_chara/{0:02d}/chara_{0:02d}_pk.cmp",
                             (2048, 2048), (1407, 409), 181),
}


def page_gtx(arc, pattern: str, layout: int, wide: bool = False, slots: dict | None = None) -> bytes:
    data = arc.read(arc.by_path(pattern.format(layout)))
    chunks = {name: data[offset:offset + size] for name, offset, size in comp.directory(data)}
    gtx = next(blob for name, blob in chunks.items() if name.endswith(".gtx"))
    if not wide:
        return gtx
    return wide_status_gtx(gtx, slots) if "status_face" in pattern else wide_story_gtx(gtx)


# The story sheet of layout 1 (Yuki) draws the figure as: the head box 77 (864,145 180x171) between two thin strips 76 / 78, the eye
# and mouth boxes under it, and from y 447 down one of six body boxes (81-84, 87, 88: about 700 wide, one per pose). Art outside
# those is not drawn: a raised hand beside the head, tall hair, a stretched arm end at a straight edge (user 2026-11-13: "a lot of
# chars are like this, cut off parts"). The wide sheet keeps every box number and the eye / mouth boxes, and gives the others new
# places on screen and in the empty band of the 4096x2048 page (x 656+, y 784-1571): the strips reach from the head box to the
# sides and the top, the head box reaches the top, and the six bodies become one 1700 wide body that shares one picture (the
# sets that use this have one pose). box -> (on screen x, y, w, h, page x, y)
WIDE_STORY = {76: (104, 0, 760, 447, 2364, 788), 78: (1044, 0, 760, 447, 3128, 788), 77: (864, 0, 180, 316, 3892, 788),
              **{b: (104, 447, 1700, 781, 660, 788) for b in (81, 82, 83, 84, 87, 88)}}
WIDE_STORY_WAS = {76: (0, 1673, 75, 238), 77: (3545, 0, 180, 171), 78: (79, 1673, 59, 205), 82: (0, 2, 736, 781), 88: (0, 787, 655, 781)}


def wide_story_gtx(gtx: bytes) -> bytes:
    """Layout 1's story sheet with the WIDE_STORY boxes (the same bytes back when it is already wide)."""
    g = bytearray(gtx)
    blocks, _ = fanchars.gtsf_blocks(gtx)
    uv = next(o for m, o, s in blocks if m == b"GFUV")
    rects = fanchars.gfuv_rects(gtx)[0]
    if all(tuple(rects[b]) == (v[4], v[5], v[2], v[3]) for b, v in WIDE_STORY.items()):
        return gtx
    if any(tuple(rects[b]) != was for b, was in WIDE_STORY_WAS.items()):
        raise SystemExit("wide story sheet: this is not layout 1's story sheet (set fighter.json \"story_wide\" false)")
    taken = [r for b, r in enumerate(rects) if b not in WIDE_STORY]
    for b, (x, y, w, h, px, py) in WIDE_STORY.items():
        if px + w > 4096 or py + h > 2048 or any(px < r[0] + r[2] and r[0] < px + w and py < r[1] + r[3] and r[1] < py + h for r in taken):
            raise SystemExit(f"wide story sheet: box {b} does not fit the page")
        struct.pack_into("<4H", g, uv + 52 + 8 * b, px, py, w, h)
    o, sprites, parts = fanchars.gtsh_parts(gtx)
    for (count, off, _, _), ps in zip(sprites, parts):
        for k, (pg, box, *_rest) in enumerate(ps):
            if pg == 0 and box in WIDE_STORY:
                x, y, w, h = WIDE_STORY[box][:4]
                struct.pack_into("<iIhhHH", g, o + off + 52 * k, pg, box, x, y, w, h)
    return bytes(g)


# The fight face (status) of layout 1 draws the head from box 30 (73,6 99x84), two strips 31 / 32 (35 wide) and the body 33 (0,175
# 254x79) in a 254x254 frame: hair outside those ends at a straight edge (2026-11-16: EX heads drawn as big as retail ones lost up
# to 22 %). The wide sheet keeps every box number, puts 30-32 around the eye / mouth boxes up to the frame's edges, and packs
# every box again on the 512 page (the game draws a box at its own size, so nothing is scaled). box -> on screen (x, y, w, h)
WIDE_STATUS = {30: (73, 0, 99, 90), 31: (0, 0, 73, 175), 32: (172, 0, 82, 175)}
WIDE_STATUS_WAS = {30: (2, 85, 99, 84), 31: (2, 173, 35, 149), 32: (466, 2, 35, 137), 33: (2, 2, 254, 79)}


def pack(sizes, page=512, gap=2):
    """[(w, h)] -> [(x, y)] on a page x page sheet, biggest first, each at the first free place (row by row); None if one does not fit."""
    used = np.zeros((page + gap, page + gap), np.int32)
    out = [None] * len(sizes)
    for i in sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])):
        w, h = sizes[i][0] + gap, sizes[i][1] + gap
        s = np.pad(used, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        win = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]          # used pixels under a w x h window at each top-left
        free = np.argwhere(win[:page - h + gap + 1, :page - w + gap + 1] == 0)
        if not len(free):
            return None
        y, x = free[0]
        used[y:y + h, x:x + w] = 1
        out[i] = (int(x), int(y))
    return out


def wide_status_gtx(gtx: bytes, slots: dict | None = None) -> bytes:
    """Layout 1's fight face with the WIDE_STATUS boxes and every box packed again (the same bytes back when it is already wide).
    slots (fighter.json "status_slots" {"eye_y", "mouth_y", "body_y"}): the eye row (retail y 90-143), mouth row (143-175) and
    body box (175-254) start there instead; the head box ends at the eye row and the side strips at the body (2026-11-16 Emi: a
    shorter face, drawn unstretched)."""
    g = bytearray(gtx)
    blocks, _ = fanchars.gtsf_blocks(gtx)
    uv = next(o for m, o, s in blocks if m == b"GFUV")
    rects = fanchars.gfuv_rects(gtx)[0]
    o, sprites, parts = fanchars.gtsh_parts(gtx)
    drawn = {box: (x, y, w, h) for ps in parts for pg, box, x, y, w, h in ps if pg == 0}
    want = dict(WIDE_STATUS)
    if slots:
        ey, my, by = slots["eye_y"], slots["mouth_y"], slots["body_y"]
        if not 0 < ey < my < by <= 175:
            raise SystemExit(f"status_slots {slots}: need 0 < eye_y < mouth_y < body_y <= 175")
        want[30] = (73, 0, 99, ey)
        want[31], want[32] = (0, 0, 73, by), (172, 0, 82, by)      # strips end where the body starts: no edge drawn twice
        want[33] = (0, by, 254, 254 - by)
        for b, (x, y, w, h) in drawn.items():
            if b < 30:      # eye boxes sit at y 90, mouth boxes at y 143 (WIDE_STATUS_WAS checks this is layout 1)
                want[b] = (x, ey, w, my - ey) if y == 90 else (x, my, w, by - my)
    if all(drawn.get(b) == v for b, v in want.items()):
        return gtx
    if any(tuple(rects[b]) != was for b, was in WIDE_STATUS_WAS.items()):
        raise SystemExit("wide status sheet: this is not layout 1's fight face (set fighter.json \"status_wide\" false)")
    sizes = [(want[b][2], want[b][3]) if b in want else (r[2], r[3]) for b, r in enumerate(rects)]
    places = pack(sizes)
    if places is None:
        raise SystemExit("wide status sheet: the boxes do not fit the 512 page")
    for b, ((px, py), (w, h)) in enumerate(zip(places, sizes)):
        struct.pack_into("<4H", g, uv + 52 + 8 * b, px, py, w, h)
    for (count, off, _, _), ps in zip(sprites, parts):
        for k, (pg, box, *_rest) in enumerate(ps):
            if pg == 0 and box in want:
                struct.pack_into("<iIhhHH", g, o + off + 52 * k, pg, box, *want[box])
    return bytes(g)


def sliced(main: Image.Image, gtx: bytes, size: tuple[int, int], eyes: tuple[float, float],
           story_scale: float, anchor: tuple[float, float], eye_box_width: int) -> tuple[Image.Image, list]:
    """Place master art at eye anchor; crop each source sprite rect into its atlas rect."""
    rects = fanchars.gfuv_rects(gtx)[0]
    sprites = fanchars.gtsh_parts(gtx)[2]
    scale = story_scale * eye_box_width / 180
    art = main.resize((max(1, round(main.width * scale)), max(1, round(main.height * scale))),
                      Image.Resampling.LANCZOS)
    offset_x = anchor[0] - eyes[0] * scale
    offset_y = anchor[1] - eyes[1] * scale

    # Atlas boxes can be shared across several poses. Their source rectangles
    # must agree; crop each unique box once so sprite assembly stays consistent.
    source_rects: dict[int, tuple[int, int, int, int]] = {}
    for parts in sprites:
        for page_index, box, x, y, width, height in parts:
            if page_index != 0:
                continue
            if not 0 <= box < len(rects):
                raise SystemExit(f"layout references invalid atlas box {box}")
            source_rect = (x, y, width, height)
            previous = source_rects.setdefault(box, source_rect)
            if previous != source_rect:
                raise SystemExit(f"atlas box {box} has conflicting source rectangles: {previous} and {source_rect}")

    page = Image.new("RGBA", size, (0, 0, 0, 0))
    for box, (x, y, width, height) in source_rects.items():
        atlas_x, atlas_y, atlas_width, atlas_height = rects[box]
        if width <= 0 or height <= 0 or atlas_width <= 0 or atlas_height <= 0:
            continue
        source = art.crop((round(x - offset_x), round(y - offset_y),
                           round(x - offset_x) + width, round(y - offset_y) + height))
        resized = source.resize((atlas_width, atlas_height), Image.Resampling.LANCZOS)
        page.alpha_composite(resized, (atlas_x, atlas_y))
    return page, rects


def write_ora(path: Path, page: Image.Image, rects: list[tuple[int, int, int, int]], title: str,
              kind: str) -> None:
    """Write editable atlas-box layers from the final page pixels."""
    root = ET.Element("image", {"version": "0.0.1", "w": str(page.width), "h": str(page.height), "name": title})
    stack = ET.SubElement(root, "stack")
    layers = []
    for index, (x, y, width, height) in enumerate(rects):
        if width <= 0 or height <= 0:
            continue
        part = page.crop((x, y, x + width, y + height))
        src = f"data/box_{index:02d}.png"
        label = "Main artwork" if kind == "main" else f"Atlas box {index:02d}"
        ET.SubElement(stack, "layer", {"name": label, "src": src, "opacity": "1.0",
                                        "visibility": "visible", "composite-op": "svg:src-over",
                                        "x": str(x), "y": str(y)})
        buf = BytesIO()
        part.save(buf, format="PNG")
        layers.append((src, buf.getvalue()))
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    thumb = page.copy()
    thumb.thumbnail((256, 256), Image.Resampling.LANCZOS)
    thumb_buf = BytesIO()
    thumb.save(thumb_buf, format="PNG")
    merged_buf = BytesIO()
    page.save(merged_buf, format="PNG")
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("mimetype", "image/openraster", compress_type=zipfile.ZIP_STORED)
        archive.writestr("stack.xml", xml)
        archive.writestr("mergedimage.png", merged_buf.getvalue())
        archive.writestr("Thumbnails/thumbnail.png", thumb_buf.getvalue())
        for src, blob in layers:
            archive.writestr(src, blob)


def silhouette(main: Image.Image) -> Image.Image:
    alpha = main.getchannel("A")
    scale = min(SILHOUETTE[2] / main.width, SILHOUETTE[3] / main.height)
    alpha = alpha.resize((round(main.width * scale), round(main.height * scale)), Image.Resampling.LANCZOS)
    white = Image.new("RGBA", alpha.size, (255, 255, 255, 0))
    white.putalpha(alpha)
    page = Image.new("RGBA", (1024, 1024), (255, 255, 255, 0))
    x = SILHOUETTE[0] + (SILHOUETTE[2] - alpha.width) // 2
    y = SILHOUETTE[1] + (SILHOUETTE[3] - alpha.height) // 2
    page.alpha_composite(white, (x, y))
    return page


def build_folder(folder: Path, arc) -> None:
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
    layout = spec.get("layout_from", 1)
    art = Image.open(folder / "main.png").convert("RGBA")
    if art.width < 2048 or art.height < 2048 or art.width != art.height:
        raise SystemExit(f"main.png must be square and at least 2048x2048, got {art.size}")
    eyes = tuple(map(float, spec["eyes"]))
    story_scale = float(spec.get("story_scale", 0.92))

    modtool.set_home(tempfile.mkdtemp(prefix="slice_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    for name, (kind, pattern, size, anchor, eye_box_width) in LAYOUTS.items():
        gtx = page_gtx(arc, pattern, layout)
        page, rects = sliced(art, gtx, size, eyes, story_scale, anchor, eye_box_width)
        page.save(folder / f"{name}.png")
        write_ora(folder / f"{name}_source.ora", page, rects, name, kind)

    flash = silhouette(art)
    flash.save(folder / "cutinchr_CHR57_4444.png")
    write_ora(folder / "cutinchr_CHR57_4444_source.ora", flash,
              [(0, 0, flash.width, flash.height)], "Cut-in flash silhouette", "flash")
    write_ora(folder / "main_source.ora", art, [(0, 0, art.width, art.height)],
              "Full character illustration", "main")
    print("DD2 atlas pages and layered sources written to", folder)


def main() -> None:
    args = sys.argv[1:]
    packages = WORK / "sets" / "fighters"
    if args == ["--all"]:
        folders = sorted((path for path in packages.iterdir() if path.is_dir()), key=lambda path: path.name)
    elif len(args) == 1:
        folders = [packages / args[0]]
    else:
        raise SystemExit("usage: slice_fighter_pages.py KEY | --all")
    for folder in folders:
        if not (folder / "fighter.json").is_file() or not (folder / "main.png").is_file():
            raise SystemExit(f"fighter package missing main.png or fighter.json: {folder}")
    modtool.set_home(tempfile.mkdtemp(prefix="slice_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    for folder in folders:
        build_folder(folder, arc)


if __name__ == "__main__":
    main()
