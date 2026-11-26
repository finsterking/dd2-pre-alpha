"""Emi's fight/cut-in face from original native EX pixels, with the unmatched
512-sheet laugh mouth retained. No enlargement or generated detail. Writes
head_main/head_face_* and the two head pages only; body/story art stays intact.

python -X utf8 parts_head.py ex_emi_sendou
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import slice_art_src  # noqa: E402
import source_art  # noqa: E402

EX_CH = source_art.EX_PAGES
ZOOM = 1.04                    # native EX pixels: about 64 % of the 254 px fight frame
HAIR_TOP = 6                   # retail Yuki's hair top on the fight face
# per fighter: the sheet pair, where every eye / mouth strip goes on the portrait, the strips on the sheet [x, y, w, h], and which
# eye + mouth make each expression (picked by eye from a sheet of every strip on the portrait; None = the portrait's own)
SHEETS = {
    "ex_emi_sendou": {
        "face": EX_CH / "26 Emi Sendou (先導エミ)" / "Emi_Face.png",
        "portrait": EX_CH / "26 Emi Sendou (先導エミ)" / "Emi_Portrait.png",
        "eye_at": (193, 105), "mouth_at": (193, 160),
        "eyes": {"open": (332, 1, 116, 55), "closed": (119, 84, 116, 55), "happy": (1, 141, 116, 55), "smile": (119, 255, 116, 55),
                 "sad": (237, 141, 116, 55), "angry": (355, 198, 116, 55), "wide": (1, 255, 116, 55)},
        "mouths": {"laugh": (237, 312, 116, 37), "smile": (1, 429, 116, 37), "sad": (1, 351, 116, 37),
                   "flat": (237, 390, 116, 37), "open": (1, 312, 116, 37), "oh": (355, 255, 116, 37)},
        # main = the portrait's own open eyes (user 2026-11-16: E8 as default left "her eyes always closed")
        "faces": {"main": (None, None), "blink": ("closed", None), "closed": ("closed", None), "laugh": ("happy", "laugh"),
                  "smile": ("smile", "smile"), "sad": ("sad", "sad"), "angry": ("angry", "flat"), "shout": ("angry", "open"),
                  "surprised": ("wide", "oh")},
    },
}


def head_art(key, folder):
    """Keep EX art at 1:1; only the unmatched laugh mouth needs a low-res fallback.

    Template matching the portrait/strips to EX sprites gave scales .5225-.5300
    and correlations .968-.985. The hand-made laugh mouth only scored .746,
    so it is copied from Emi_Face.png at final page resolution instead.
    """
    s = SHEETS[key]
    main, heads, box, _, _ = source_art.ex_source("26")
    left, right = source_art.find_eyes(main, box)
    mid = (left + right) / 2
    shift = tuple(round(a - b) for a, b in zip(source_art.EYE_AT, mid))
    # Native equivalents of the matched 116x55 and 116x37 portrait strips.
    eye_box, mouth_box = (841, 374, 1061, 479), (841, 479, 1061, 549)
    eyes = {"main": None, "blink": 5, "closed": 5, "laugh": 2,
            "smile": 2, "sad": 4, "angry": 7, "shout": 7, "surprised": None}
    mouths = {"main": None, "blink": None, "closed": None, "laugh": 2,
              "smile": None, "sad": 3, "angry": 4, "shout": 7, "surprised": 7}
    out = folder / "art_src"
    for name in s["faces"]:
        im = main.copy()
        for region, pick in ((eye_box, eyes[name]), (mouth_box, mouths[name])):
            if pick is not None:
                im.paste(heads[pick].crop(region), region[:2])
        # placed() uses a 1:1 resize followed by translation/cropping only.
        source_art.placed(im, 1.0, shift).save(
            out / ("head_main.png" if name == "main" else f"head_face_{name}.png"))
    moved = lambda b: [b[0] + shift[0], b[1] + shift[1], b[2] + shift[0], b[3] + shift[1]]
    print(f"{key}: native EX pixels, no source enlargement; shift {shift}", flush=True)
    return {"eyes": list(source_art.EYE_AT), "pages": ["status_face_CHR57_8888", "CHR57_8888"],
            "from": str(s["face"].with_name("Ch_26.png")), "cut": 2048,
            "eye_mask": moved(eye_box), "mouth_mask": moved(mouth_box),
            "native_scale": 1.0, "builder": "parts_head.py",
            "eye_sources": eyes, "mouth_sources": mouths,
            "strip_fallbacks": {"laugh": {"mouth": "laugh", "source_scale": 0.5265}},
            "note": "head_face_laugh has EX #2 as base; final laugh mouth uses the original 512 sheet strip. Rebuild with parts_head.py."}


def head_picture(folder, spec, scale, feature=None, name="main"):
    """Render from native pixels once, then paste the original fallback downscaled.

    Hard rectangular masks copy unchanged source pixels. No generated detail,
    feathering, sharpening, or intermediate enlargement is used.
    """
    if not 0 < scale <= 1:
        raise ValueError(f"native head enlargement refused: {scale}")
    src, head = folder / "art_src", spec["head_art"]
    im = Image.open(src / "head_main.png").convert("RGBA")
    if feature and name != "main":
        region = tuple(head[f"{feature}_mask"])
        face = Image.open(src / f"head_face_{name}.png").convert("RGBA")
        im.paste(face.crop(region), region[:2])
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    fallback = head.get("strip_fallbacks", {}).get(name) if feature == "mouth" else None
    if fallback:
        cfg = SHEETS["ex_emi_sendou"]
        x, y, w, h = cfg["mouths"][fallback["mouth"]]
        strip = Image.open(cfg["face"]).convert("RGBA").crop((x, y, x + w, y + h))
        b = head["mouth_mask"]
        dest = (round(b[0] * scale), round(b[1] * scale), round(b[2] * scale), round(b[3] * scale))
        # The unmatched strip stays at most 1:1.
        size = (dest[2] - dest[0], min(h, dest[3] - dest[1]))
        if size[0] > w or size[1] > h:
            raise ValueError(f"512-sheet fallback enlargement refused: {size} > {(w, h)}")
        strip = strip.resize(size, Image.Resampling.LANCZOS)
        im.paste(strip, dest[:2])
    return im


def build_head_pages(key, folder, spec):
    """Only rebuild Emi's two head pages; all body/story/cut-in-chara files stay intact.

    Use the existing archive read-only. Avoid set_home()/temporary directories,
    which otherwise write tool state under the user's default temp directory.
    """
    T = source_art.T
    arc = T.modtool.Archive(str(T.GAME / "app"))
    for name in spec["head_art"]["pages"]:
        kind, pattern, size, anchor, width = T.LAYOUTS[name]
        gtx = T.page_gtx(arc, pattern, spec.get("layout_from", 1),
                         wide=kind == "status" and bool(spec.get("status_wide")), slots=spec.get("status_slots"))
        rects = T.fanchars.gfuv_rects(gtx)[0]
        boxes = {q[1]: q for ps in T.fanchars.gtsh_parts(gtx)[2] for q in ps if q[0] == 0}
        roles = slice_art_src.status_roles() if kind == "status" else (
            {0: "main", 1: "blink", 2: "closed"}, {3: "main", 4: "surprised", 5: "shout"})
        scale = float(spec.get("story_scale", .92)) * width / 180 * spec["art"]["zoom"].get(name, 1)
        eyes = spec["art"]["status_eyes"] if kind == "status" else spec["head_art"]["eyes"]
        ox, oy = anchor[0] - eyes[0] * scale, anchor[1] - eyes[1] * scale
        cache, painted = {}, set()
        page = Image.new("RGBA", size)
        for box, (_, _, x, y, w, h) in boxes.items():
            a = tuple(rects[box])
            if min(w, h, a[2], a[3]) <= 0 or a in painted:
                continue
            painted.add(a)
            feature, expression = ("eye", roles[0][box]) if box in roles[0] else (
                ("mouth", roles[1][box]) if box in roles[1] else (None, "main"))
            tag = (feature, expression)
            if tag not in cache:
                cache[tag] = head_picture(folder, spec, scale, feature, expression)
            piece = cache[tag].crop((round(x - ox), round(y - oy), round(x - ox) + w, round(y - oy) + h))
            if a[2] > w or a[3] > h:
                raise ValueError(f"atlas enlargement refused: box {box}")
            if piece.size != a[2:]:
                piece = piece.resize(a[2:], Image.Resampling.LANCZOS)
            page.alpha_composite(piece, a[:2])
        page.save(folder / f"{name}.png")
        print(f"{name}: {len(boxes)} boxes, native -> page {scale}", flush=True)


def main(key):
    if key != "ex_emi_sendou":
        raise SystemExit("This native-pixel rebuild is scoped to ex_emi_sendou only")
    folder = source_art.T.WORK / "sets" / "fighters" / key
    path = folder / "fighter.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec["head_art"] = head_art(key, folder)
    spec["status_wide"] = True
    art = spec.setdefault("art", {})
    art.setdefault("zoom", {}).update({"status_face_CHR57_8888": ZOOM, "CHR57_8888": 0.6528})
    # One scale for both axes (2026-11-16 user: no stretching): the hair top goes where retail Yuki's is, and the fight face's
    # eye / mouth rows move to where her eyes and mouth then are (slice_fighter_pages.wide_status_gtx slots).
    art.pop("status_scale_y", None)
    head = spec["head_art"]
    _, _, _, anchor, width = source_art.T.LAYOUTS["status_face_CHR57_8888"]
    s = float(spec.get("story_scale", .92)) * width / 180 * ZOOM
    alpha = np.asarray(Image.open(folder / "art_src" / "head_main.png").getchannel("A")) > 40
    eye_y = int(np.nonzero(alpha.any(1))[0][0]) + (anchor[1] - HAIR_TOP) / s
    art["status_eyes"] = [head["eyes"][0], round(eye_y, 1)]
    row = lambda y: round(anchor[1] + (y - eye_y) * s)
    spec["status_slots"] = {"eye_y": row(head["eye_mask"][1]), "mouth_y": row(head["mouth_mask"][1]),
                            "body_y": min(175, row(head["mouth_mask"][3]))}
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_head_pages(key, folder, spec)


if __name__ == "__main__":
    main(sys.argv[1])
