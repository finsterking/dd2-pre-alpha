"""Turn a Vanguard EX or Vanguard ZERO character into a fighter art set (art_src/ + fighter.json) for slice_art_src.py and make_custom_fighter.py.

EX: the story sheet's own layout (Ch_NN_pk.cmp in the eden dump) on its extracted page (Ch_NN.png): sprite 1 is the full body, every
sprite whose head part sits where sprite 2's does is an expression of that body. Each head is measured against sprite 1 (eye whites,
open mouth, teeth) and the clearest one takes each DD2 expression; fighter.json "source_faces" {"angry": 5, ...} overrides a pick
(sprite numbers as in preview.png). CardLink_Char = the wide picture.
ZERO: Full body/skinbu<id>01.png with its _mask.png as alpha; one face only, so every expression is main. Chibi thumbnail = the chibi.
Both are scaled so the eyes land where the other fighters' do (midpoint EYE_AT, EYE_GAP apart) on a 2048 canvas, the eye and mouth
masks come from those points (EX: from where the heads differ), and the pages are cut by slice_art_src.py. preview.png shows the art,
the picked expressions and retail story sprites drawn from the new page.

python -E -X utf8 source_art.py ex 15 KEY [--out DIR] [--number N] [--mod MOD] [--voice-dir DIR]
python -E -X utf8 source_art.py zero "B:/.../Characters/117 Christopher Lo" KEY [--out DIR] [--number N] [--mod MOD]
python -E -X utf8 source_art.py png "B:/.../Reverse Fighter Skins HD/reverse tetsu HD.png" KEY [--out DIR] ...   one transparent picture, one face
  (the name comes from fighter.json "name" when the set has one, else from KEY)
Without --out the set goes to sets/fighters/KEY (refused when that folder has a hand-made art_src: one this tool made is remade).
--voice-dir: DD2-named WAVs (VO_NNN_FIGHT_LLL / VO_NNN_COM_LLL, any NNN), relative to the set folder.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import fanchars  # noqa: E402
import slice_art_src  # noqa: E402
import slice_fighter_pages as T  # noqa: E402

EX_DUMP = Path(r"F:\eden\user\dump\01009B600B9AA000\romfs\App\Graphic2D\Adv\Ch")
EX_PAGES = T.WORK / "analysis" / "extracted" / "Vanguard EX images" / "characters"
EYE_AT, EYE_GAP = (1010.0, 285.0), 76.0          # the other fighters: eye midpoint near (1009, 281), 68-82 px apart
FACES = ("angry", "blink", "closed", "laugh", "sad", "shout", "smile", "surprised")
CANVAS = 2048


# --- sources ------------------------------------------------------------------------------------------

def ex_source(number: str):
    """(full body, {sprite: same body with that head}, head box, wide picture or None, names) on the EX layout canvas."""
    n = f"{int(number):02d}"
    m = fanchars.bundle_members((EX_DUMP / n / f"Ch_{n}_pk.cmp").read_bytes())
    gtx = next(v for k, v in m.items() if k.endswith(".gtx"))
    folder = Path(glob.glob(str(EX_PAGES / f"{n} *"))[0])
    page = Image.open(folder / f"Ch_{n}.png").convert("RGBA")
    rects = fanchars.gfuv_rects(gtx)
    _, _, parts = fanchars.gtsh_parts(gtx)
    shown = [q for p in parts for q in p if q[0] >= 0]
    size = (max(q[2] + q[4] for q in shown), max(q[3] + q[5] for q in shown))
    draw = lambda ps: fanchars.compose(ps, rects, [page], size)
    body = parts[1][0]
    main = draw([body])
    if len(parts) < 3:                    # one full body, no expressions (Minami Kawanami)
        wide = folder / f"CardLink_Char{int(number):03d}_8888.png"
        en, jp = re.match(r"\d+ (.*?)(?: \((.*)\))?$", folder.name).groups()
        return main, {}, head_area(main), Image.open(wide).convert("RGBA") if wide.exists() else None, {"en": en, "jp": jp or en}
    head = min(parts[2], key=lambda p: p[3])
    heads = {}
    for i, p in enumerate(parts[2:], 2):
        h = min(p, key=lambda q: q[3])
        if all(abs(h[j] - head[j]) <= 2 for j in (2, 3, 4, 5)):      # a head on the full body's spot, same size
            heads[i] = draw([body, h])
    box = (head[2], head[3], head[2] + head[4], head[3] + head[5])
    wide = folder / f"CardLink_Char{int(number):03d}_8888.png"
    en, jp = re.match(r"\d+ (.*?)(?: \((.*)\))?$", folder.name).groups()
    return main, heads, box, Image.open(wide).convert("RGBA") if wide.exists() else None, {"en": en, "jp": jp or en}


def zero_source(folder: Path):
    body = sorted((folder / "Full body").glob("skinbu*01.png")) or sorted(p for p in (folder / "Full body").glob("skinbu*.png") if "_mask" not in p.name)
    art = Image.open(body[0]).convert("RGBA")
    art.putalpha(Image.open(body[0].with_name(body[0].stem + "_mask.png")).convert("L"))
    en = re.sub(r"^\d+ ", "", folder.name)
    return art, {}, head_area(art), None, {"en": en, "jp": en}


def head_area(art):
    """Head and shoulders of a one-picture figure: the top third of what is drawn (the knees or hips end the art)."""
    ys, xs = np.nonzero(np.asarray(art.getchannel("A")) > 128)
    top = int(ys.min())
    return int(xs.min()), top, int(xs.max()), top + int((art.height - top) * 0.32)


def png_source(path: Path, name: str):
    """One finished picture on a transparent background (e.g. the HD Reverse skins): one face, nothing else."""
    art = Image.open(path).convert("RGBA")
    return art, {}, head_area(art), None, {"en": name, "jp": name}


def zero_chibi(folder: Path):
    files = sorted((folder / "Chibi thumbnail").glob("*.png"))
    return Image.open(files[0]).convert("RGBA") if files else None


# --- measuring ----------------------------------------------------------------------------------------

def whites(img: Image.Image) -> np.ndarray:
    a = np.asarray(img).astype(int)
    rgb = a[..., :3]
    return (a[..., 3] > 200) & (rgb.min(2) > 205) & (rgb.max(2) - rgb.min(2) < 35)


def find_eyes(img: Image.Image, box) -> tuple[np.ndarray, np.ndarray]:
    """The two eye whites in box: the pair of white blobs side by side, the largest together (whites split by the iris are joined first)."""
    x0, y0, x1, y1 = box
    w = whites(img.crop(box)).astype(np.uint8)
    k = max(3, (x1 - x0) // 40)
    w = cv2.morphologyEx(w, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    n, _, stats, cent = cv2.connectedComponentsWithStats(w, 8)
    bw = x1 - x0
    blobs = [(stats[i, 4], cent[i]) for i in range(1, n) if stats[i, 4] >= 8 and stats[i, 2] < bw * 0.3 and stats[i, 3] < bw * 0.25]
    best = None
    for i in range(len(blobs)):
        for j in range(i + 1, len(blobs)):
            (sa, ca), (sb, cb) = blobs[i], blobs[j]
            dx, dy = abs(ca[0] - cb[0]), abs(ca[1] - cb[1])
            if bw * 0.12 < dx < bw * 0.6 and dy < dx * 0.3 and max(sa, sb) < 4 * min(sa, sb):
                score = sa + sb
                if not best or score > best[0]:
                    best = (score, ca, cb)
    if not best:
        raise SystemExit(f"no eyes found in {box}: give fighter.json eye_centers by hand")
    a, b = sorted((best[1], best[2]), key=lambda c: c[0])
    return np.array([a[0] + x0, a[1] + y0]), np.array([b[0] + x0, b[1] + y0])


def placed(img: Image.Image, scale: float, shift) -> Image.Image:
    """img scaled by `scale` and moved so its point 0,0 lands at shift, on the 2048 canvas."""
    big = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    out.alpha_composite(big.crop((-round(shift[0]), -round(shift[1]), CANVAS - round(shift[0]), CANVAS - round(shift[1]))))
    return out


def measure(img, eyes, mouth_box):
    """(eye-white pixels around both eyes, open-mouth pixels, teeth pixels)."""
    a = np.asarray(img).astype(int)
    r = int(EYE_GAP * 0.3)
    w = whites(img)
    eye = sum(int(w[int(y) - r:int(y) + r, int(x) - r:int(x) + r].sum()) for x, y in eyes)
    x0, y0, x1, y1 = mouth_box
    m = a[y0:y1, x0:x1]
    rgb, al = m[..., :3], m[..., 3] > 200
    dark = al & (rgb.max(2) < 90)
    red = al & (m[..., 0] > 140) & (m[..., 1] < 110) & (m[..., 2] < 120) & (m[..., 0] - m[..., 1] > 60)
    return eye, int((dark | red).sum()), int(w[y0:y1, x0:x1].sum())


def pick_faces(main, heads, eyes, mouth_box, override):
    """{DD2 expression: sprite number or None (= main)} and the measurements, as described at the top."""
    base = measure(main, eyes, mouth_box)
    # the same face drawn again on another body (EX: arms crossed) counts once, the first sprite
    ex, ey, d = EYE_AT[0], EYE_AT[1], EYE_GAP
    face = (round(ex - d), round(ey - 0.7 * d), round(ex + d), round(ey + 1.4 * d))
    seen = []
    for k, v in heads.items():
        f = np.asarray(v.crop(face)).astype(int)
        if not any(np.abs(f - g).mean() < 4 for g in seen):
            seen.append(f)
        else:
            heads = {j: h for j, h in heads.items() if j != k}
    m = {k: measure(v, eyes, mouth_box) for k, v in heads.items()}
    e0, o0, t0 = max(base[0], 1), base[1], base[2]
    left = dict(m)
    pick = {}

    def take(name, cands, key):
        cands = [k for k in cands if k in left]
        if cands:
            k = max(cands, key=key)
            pick[name] = k
            del left[k]

    shut = lambda: [k for k, (e, o, t) in left.items() if e < 0.35 * e0]
    opened = lambda k: m[k][1] > 2 * o0 + 40
    # eyes wide + mouth open, then the widest mouth of all (shout squeezes the eyes too), then shut eyes with an open mouth, then shut eyes
    take("surprised", [k for k, (e, o, t) in left.items() if e >= 0.8 * e0 and opened(k)], lambda k: m[k][1])
    take("shout", [k for k in left if opened(k)], lambda k: m[k][1])
    take("laugh", [k for k in shut() if opened(k)], lambda k: m[k][1])
    take("closed", [k for k in shut() if not opened(k)], lambda k: -m[k][1])
    take("angry", [k for k, (e, o, t) in left.items() if t > t0 + 40], lambda k: m[k][2])
    pick.setdefault("closed", pick.get("laugh"))
    pick["blink"] = pick.get("closed")
    for name in FACES:
        pick.setdefault(name, None)
    for name, k in (override or {}).items():
        pick[name] = k
    return pick, {"main": base, **m}


def palette(img: Image.Image) -> list[str]:
    a = np.asarray(img.resize((256, 256)))
    px = a[a[..., 3] > 200][:, :3].astype(np.float32)
    _, lab, centers = cv2.kmeans(px, 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3, cv2.KMEANS_PP_CENTERS)
    order = np.argsort(-np.bincount(lab.ravel(), minlength=4))
    top = ["%02x%02x%02x" % tuple(int(v) for v in centers[i]) for i in order]
    return top + ["465b83", "e8eaf2", "252b39"]            # the last three as every fighter has them


# --- the set ------------------------------------------------------------------------------------------

def build(kind, source, key, out=None, number=None, mod=None, voice_dir=None):
    folder = Path(out) if out else T.WORK / "sets" / "fighters" / key
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8")) if (folder / "fighter.json").exists() else {}
    if not out and (folder / "art_src").exists() and "source" not in spec:
        raise SystemExit(f"{folder} has a hand-made art_src: give --out")
    src = folder / "art_src"
    src.mkdir(parents=True, exist_ok=True)
    if kind == "ex":
        main, heads, box, wide, names = ex_source(source)
        chibi = None
    elif kind == "png":
        main, heads, box, wide, names = png_source(Path(source), spec.get("name", {}).get("en") or key.replace("_", " ").title())
        chibi = None
    else:
        main, heads, box, wide, names = zero_source(Path(source))
        chibi = zero_chibi(Path(source))
    if spec.get("source_eyes"):          # set by hand (in the source picture) where find_eyes misses: glasses, hair over the eyes
        a, b = (np.array(p, dtype=float) for p in sorted(spec["source_eyes"]))
    else:
        a, b = find_eyes(main, box)
    scale = EYE_GAP / float(np.hypot(*(b - a)))
    mid = (a + b) / 2
    shift = (EYE_AT[0] - mid[0] * scale, EYE_AT[1] - mid[1] * scale)
    main2 = placed(main, scale, shift)
    heads2 = {k: placed(v, scale, shift) for k, v in heads.items()}
    eyes = [(float(p[0] * scale + shift[0]), float(p[1] * scale + shift[1])) for p in (a, b)]
    ex, ey, d = EYE_AT[0], EYE_AT[1], EYE_GAP
    # where the heads differ from the body = eyes and mouth; without heads (ZERO) the shape of the other fighters' masks
    eye_mask = [ex - 1.15 * d, ey - 0.6 * d, ex + 1.15 * d, ey + 0.45 * d]
    mouth_mask = [ex - 0.45 * d, ey + 0.45 * d, ex + 0.75 * d, ey + 1.25 * d]
    if heads2:
        diff = sum((np.abs(np.asarray(h).astype(int) - np.asarray(main2).astype(int)).sum(2) > 60).astype(np.uint8) for h in heads2.values())
        below = diff[int(ey + 0.35 * d):int(ey + 1.6 * d), int(ex - 1.2 * d):int(ex + 1.2 * d)]
        ys, xs = np.nonzero(below > 0)
        if len(xs) > 50:
            x0, x1 = np.percentile(xs, (3, 97)) + ex - 1.2 * d
            y0, y1 = np.percentile(ys, (3, 97)) + ey + 0.35 * d
            mouth_mask = [x0 - 8, y0 - 8, x1 + 8, y1 + 8]
    eye_mask, mouth_mask = [round(v) for v in eye_mask], [round(v) for v in mouth_mask]
    pick, scores = pick_faces(main2, heads2, eyes, mouth_mask, spec.get("source_faces"))
    main2.save(src / "main.png")
    main2.save(folder / "main.png")
    main2.save(src / "cutin.png")
    for name, k in pick.items():
        (heads2[k] if k is not None else main2).save(src / f"face_{name}.png")
    if wide is not None:
        wide.save(src / "portrait.png")
    if chibi is not None:
        chibi.save(src / "chibi.png")
    eyes_r = [round(ex), round(ey)]
    spec.update({
        "name": spec.get("name") or names, "cv": spec.get("cv") or {"en": "No voice", "jp": "No voice"},
        "source": {"game": {"ex": "Vanguard EX", "zero": "Vanguard ZERO", "png": "Vanguard ZERO (HD picture)"}[kind], "from": str(source), "faces": pick,
                   "scale": round(scale, 4)},
        "eye_centers": [[round(x), round(y)] for x, y in eyes], "eyes": eyes_r,
        "face_box": [round(ex - 1.0 * d), round(ey - 0.6 * d), round(ex + 1.2 * d), round(ey + 1.3 * d)],
        "head_box": [round(ex - 2.9 * d), round(ey - 3.6 * d), round(ex + 3.5 * d), round(ey + 3.6 * d)],
        "mouth_center": [round((mouth_mask[0] + mouth_mask[2]) / 2), round((mouth_mask[1] + mouth_mask[3]) / 2)],
        "story_scale": spec.get("story_scale", 0.92), "color": spec.get("color") or palette(main2),
        "layout_from": spec.get("layout_from", 1), "navigator": True,
        "opponent": spec.get("opponent", {"regulation": "vintage", "cpu": False}), "recipes": spec.get("recipes", []),
        "art": {"story_eyes": eyes_r, "status_eyes": eyes_r, "cface_eyes": eyes_r, "cutin_eyes": eyes_r, "cutin_scale": 0.79,
                "eye_mask": eye_mask, "mouth_mask": mouth_mask},
        # CPU plate 380x136, cut from the VS art (main moved down vs_shift_y): eyes ~62 px apart at (190, 61), as the plates beside it
        "plate_crop": [round(ex - 233), round(ey + 100 - 75), round(ex + 232), round(ey + 100 + 91)], "vs_shift_y": 100,
    })
    if number:
        spec["number"] = number
    if mod:
        spec["mod"] = mod
    if voice_dir:
        spec["voice_dir"] = voice_dir
        spec["voice_source"] = spec["source"]["game"]
        if spec["cv"].get("en") == "No voice":
            spec["cv"] = {"en": f"{spec['source']['game']} voice", "jp": f"{spec['source']['game']} voice"}
    (folder / "fighter.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    slice_art_src.build(key, folder)
    preview(folder, spec, main2, heads2, pick, scores)
    print(key, names["en"], "scale", round(scale, 3), "faces", {n: k for n, k in pick.items()}, "->", folder)


def preview(folder, spec, main, heads, pick, scores):
    """One picture: the art, every source head with its pick, and the retail story / status sprites drawn from the new pages."""
    T.modtool.set_home(tempfile.mkdtemp(prefix="preview_"), str(T.GAME))
    arc = T.modtool.Archive(T.modtool.APP_DIR)
    sheet = Image.new("RGBA", (2400, 1500), (48, 48, 52, 255))
    dr = ImageDraw.Draw(sheet)
    sheet.alpha_composite(main.crop((560, 0, 1460, 1500)).resize((600, 1000)), (0, 40))
    dr.text((10, 10), f"{spec['name']['en']}  ({spec['source']['game']}, x{spec['source']['scale']})", fill="white")
    ex, ey = EYE_AT
    crop = (round(ex - 170), round(ey - 190), round(ex + 170), round(ey + 150))
    tiles = [("main", main)] + [(f"#{k}", h) for k, h in heads.items()]
    for i, (label, im) in enumerate(tiles):
        x, y = 620 + (i % 6) * 180, 40 + (i // 6) * 210
        sheet.alpha_composite(im.crop(crop).resize((170, 170)), (x, y))
        names = [n for n, k in pick.items() if (k is None and label == "main") or (k is not None and label == f"#{k}")]
        dr.text((x, y + 172), label + ": " + (", ".join(names) or "-"), fill="white")
    # the story and status faces as the game puts them together (layout boxes: base + one eye box + one mouth box) from the new pages
    eye_sets = [(s[0][0], s[1][0], s[1][-1]) for s in slice_art_src.SETS[:8]]
    story_eyes, story_mouths = slice_art_src.story_roles()
    status_eyes, status_mouths = slice_art_src.status_roles()
    for name, pattern, y0, roles in (("ch_057_8888", "ui/adv/ch/{0:02d}/ch_{0:02d}_pk.cmp", 520, (story_eyes, story_mouths)),
                                     ("status_face_CHR57_8888", "ui/character/status_face/{0:02d}/ch_{0:02d}_pk.cmp", 1020, (status_eyes, status_mouths))):
        gtx = T.page_gtx(arc, pattern, spec.get("layout_from", 1), wide=name == "ch_057_8888" and bool(spec.get("story_wide")))
        rects = fanchars.gfuv_rects(gtx)
        _, _, parts = fanchars.gtsh_parts(gtx)
        page = Image.open(folder / f"{name}.png").convert("RGBA")
        boxes = {q[1]: q for p in parts for q in p if q[0] == 0}
        features = set(roles[0]) | set(roles[1])
        base = [q for b, q in boxes.items() if b not in features and b not in slice_art_src.BODY]
        w = max(q[2] + q[4] for q in boxes.values())
        hh = max(q[3] + q[5] for q in boxes.values())
        dr.text((620, y0 - 16), f"{name}: faces assembled from the new page (eye box / mouth box)", fill="white")
        for i, (eye, m1, m2) in enumerate(eye_sets):
            for j, mouth in enumerate((m1, m2)):
                if eye not in roles[0] or mouth not in roles[1]:
                    continue                                 # status has fewer faces than story
                pick_parts = base + [boxes[b] for b in (eye, mouth)]
                im = fanchars.compose(pick_parts, rects[:1], [page], (w, hh))
                bb = im.getbbox()
                if not bb:
                    continue
                im = im.crop(bb)
                s = 220 / im.height
                im = im.resize((max(1, round(im.width * s)), 220))
                sheet.alpha_composite(im.crop((0, 0, min(im.width, 220), 220)), (620 + i * 220, y0 + j * 230))
    sheet.save(folder / "preview.png")


def main_cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("ex", "zero", "png"))
    ap.add_argument("source")
    ap.add_argument("key")
    ap.add_argument("--out")
    ap.add_argument("--number", type=int)
    ap.add_argument("--mod")
    ap.add_argument("--voice-dir")
    a = ap.parse_args()
    build(a.kind, a.source, a.key, a.out, a.number, a.mod, a.voice_dir)


if __name__ == "__main__":
    main_cli()
