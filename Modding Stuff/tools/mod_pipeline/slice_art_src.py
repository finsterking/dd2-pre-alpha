"""Build a fighter's pages from a full art set in sets/fighters/KEY/art_src: main, face_*, pose_1-6, cutin (what each file must be: notes/tools_ports/custom_fighter_import_20261101.md).

Eye and mouth boxes take that expression, blended into main only inside the eye and mouth masks, so layers meet without edges. Body boxes take the poses, everything else main.
Which retail box means which expression is read from Yuki's sheet by eye, so it is approximate. fighter.json "art" holds the placements, measured per fighter:
  story_eyes, status_eyes, cface_eyes  the point of main.png put on each layout's eye anchor (keep eyes and mouth inside their boxes)
  cutin_eyes, cutin_scale              the same for cutin.png
  eye_mask, mouth_mask                 [left, top, right, bottom] in main.png
A set with art_src/head_main.png + head_face_*.png and fighter.json "head_art" {eyes, eye_mask, mouth_mask, pages} (zero_skin_set.py:
Vanguard ZERO's own head with its expressions, drawn front-on, so it cannot be blended into main) builds the pages named there
(the fight's status face, the cut-in face) from that head instead of main.

python -E -X utf8 slice_art_src.py KEY
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import slice_fighter_pages as T  # noqa: E402

# eye boxes (open, half, closed), mouth boxes (closed, half, open), eye art, mouth art
SETS = [((0, 1, 2), (3, 4, 5), "main", ("main", "surprised", "shout")),
        ((6, 7, 8), (9, 10, 11), "laugh", ("smile", "laugh", "laugh")),
        ((12, 13, 14), (15, 16, 17), "main", ("main", "surprised", "surprised")),
        ((18, 19, 20), (21, 22, 23), "angry", ("angry", "shout", "shout")),
        ((24, 25, 26), (27, 28, 29), "smile", ("smile", "laugh", "laugh")),
        ((30, 31, 32), (33,), "sad", ("sad",)),
        ((34, 35, 36), (37, 38, 39), "sad", ("sad", "surprised", "surprised")),
        ((40, 41, 42), (43, 44, 45), "surprised", ("surprised", "surprised", "surprised")),
        ((46, 47, 48), (49, 50, 51), "angry", ("smile", "shout", "shout")),
        ((52, 53, 54), (55, 56, 57), "angry", ("smile", "shout", "shout")),
        ((58, 59, 60), (61, 62, 63), "sad", ("main", "surprised", "shout")),
        ((64, 65, 66), (67, 68, 69), "angry", ("main", "surprised", "surprised")),
        ((70, 71, 72), (73, 74, 75), "main", ("main", "surprised", "surprised"))]
# story body box -> pose file, by what each retail pose does
BODY = {82: 6, 81: 2, 87: 3, 84: 5, 83: 4, 88: 1}


def story_roles():
    eyes, mouths = {}, {}
    for eye_boxes, mouth_boxes, eye_art, mouth_art in SETS:
        names = ("laugh", "laugh", "laugh") if eye_art == "laugh" else (eye_art, "blink", "closed")
        for b, n in zip(eye_boxes, names):
            eyes[b] = n
        for b, n in zip(mouth_boxes, mouth_art):
            mouths[b] = n
    return eyes, mouths


def status_roles():
    """Status boxes 0-23 are story 0-23, 24-29 are story 30-35."""
    eyes, mouths = story_roles()
    story = lambda k: k + 6 if 24 <= k < 30 else k
    return {k: eyes[story(k)] for k in range(30) if story(k) in eyes}, {k: mouths[story(k)] for k in range(30) if story(k) in mouths}


def head_on_figure(main, head, chin, clear=False):
    """ZERO's head (same canvas, eyes on main's) over the figure, faded out from just above the chin, so the pages keep the
    figure's torso (2026-11-14: alone, the head left the damage-check / status pictures a floating head cut at the collar).
    clear: the figure is erased above the fade, so its own hair cannot show around the head (2026-11-16 Emi: "her hair is double")."""
    top, bot = chin - 10, chin + 12
    fade = Image.new("L", head.size, 255)
    fade.paste(Image.linear_gradient("L").resize((head.width, bot - top)).point(lambda v: 255 - v), (0, top))
    fade.paste(0, (0, bot, head.width, head.height))
    head = head.copy()
    head.putalpha(Image.composite(head.getchannel("A"), Image.new("L", head.size, 0), fade))
    out = main.copy()
    if clear:
        out.paste((0, 0, 0, 0), (0, 0, out.width, top))
    out.alpha_composite(head)
    return out


def build(key: str, folder: Path | None = None, only_story: bool = False, pages: set | None = None) -> None:
    """pages (2026-12-02): write only these page names (e.g. {"status_face_CHR57_8888"}); None = every page."""
    folder = folder or T.WORK / "sets" / "fighters" / key
    src = folder / "art_src"
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
    # fighter.json "story_wide": the story sheet with boxes wide enough for raised hands and tall hair (T.wide_story_gtx); it has
    # one body for every pose, so not for a set with pose pictures
    if spec.get("story_wide") and list(src.glob("pose_*.png")):
        raise SystemExit(f"{key}: \"story_wide\" and pose pictures do not go together")
    art = spec["art"]
    main = Image.open(src / "main.png").convert("RGBA")
    if (folder / "main.png").exists() and not (folder / "artist" / "main_before_art_src.png").exists():
        (folder / "artist").mkdir(exist_ok=True)
        shutil.copyfile(folder / "main.png", folder / "artist" / "main_before_art_src.png")
    main.save(folder / "main.png")

    def mask(box):
        m = Image.new("L", main.size, 0)
        ImageDraw.Draw(m).ellipse(box, fill=255)
        return m.filter(ImageFilter.GaussianBlur(5))

    def art_set(base, prefix, eyes, mouth):
        """(the picture, eye art by name, mouth art by name): an expression blended into the picture inside its mask only."""
        em, mm = mask(eyes), mask(mouth)
        feature = lambda name, m: base if name == "main" else Image.composite(Image.open(src / f"{prefix}{name}.png").convert("RGBA"), base, m)
        return base, lambda name: feature(name, em), lambda name: feature(name, mm)

    body_set = art_set(main, "face_", art["eye_mask"], art["mouth_mask"])
    head = spec.get("head_art") if (src / "head_main.png").exists() else None
    # head_art "cut" (parts_head.py): a portrait down to the chest replaces the figure above that line
    head_set = art_set(head_on_figure(main, Image.open(src / "head_main.png").convert("RGBA"), head.get("cut", head["mouth_mask"][3]),
                                      clear="cut" in head),
                       "head_face_", head["eye_mask"], head["mouth_mask"]) if head else None

    T.modtool.set_home(tempfile.mkdtemp(prefix="slice_"), str(T.GAME))
    arc = T.modtool.Archive(T.modtool.APP_DIR)
    plans = {"ch_057_8888": (art["story_eyes"], story_roles()), "status_face_CHR57_8888": (art["status_eyes"], status_roles()),
             "CHR57_8888": (art["cface_eyes"], ({0: "main", 1: "blink", 2: "closed"}, {3: "main", 4: "surprised", 5: "shout"}))}
    story_scale = float(spec.get("story_scale", 0.92))
    for name, (eyes, (eye_roles, mouth_roles)) in plans.items():
        if only_story and name != "ch_057_8888" or pages is not None and name not in pages:
            continue
        if name == "ch_057_8888" and spec.get("story_fit"):     # the author's storyfit.py page (bigger, grounded figure)
            print(f"WARNING {key}: fighter.json has story_fit; run storyfit again on the new ch_057_8888 (rp_fighters_vs_cutins_20261202)")
        if name == "CHR57_8888" and spec.get("cface_head"):    # the author's cfacefix.py page (head box grown over the hair)
            print(f"WARNING {key}: fighter.json has cface_head; run cfacefix again on the new CHR57_8888 (rp_fighters_vs_cutins_20261202)")
        base, eye_art, mouth_art = body_set
        if head and name in head["pages"]:
            (base, eye_art, mouth_art), eyes = head_set, head["eyes"]
        kind, pattern, size, anchor, width = T.LAYOUTS[name]
        gtx = T.page_gtx(arc, pattern, spec.get("layout_from", 1),
                         wide=bool(spec.get("story_wide")) if kind == "adv" else kind == "status" and bool(spec.get("status_wide")),
                         slots=spec.get("status_slots"))
        rects = T.fanchars.gfuv_rects(gtx)[0]
        sprites = T.fanchars.gtsh_parts(gtx)[2]
        # art "zoom" {page: x}: EX heads are drawn smaller than DD2's (fight face: 46 % vs 64 % of the picture, 2026-11-16)
        scale = story_scale * width / 180 * float(art.get("zoom", {}).get(name, 1))
        ox, oy = anchor[0] - eyes[0] * scale, anchor[1] - eyes[1] * scale
        cache = {}

        def scaled(tag, make):
            if tag not in cache:
                im = make()
                cache[tag] = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
            return cache[tag]

        boxes = {}
        for parts in sprites:
            for pg, box, x, y, w, h in parts:
                if pg == 0:
                    boxes[box] = (x, y, w, h)
        page = Image.new("RGBA", size, (0, 0, 0, 0))
        painted = set()
        for box, (x, y, w, h) in boxes.items():
            a = rects[box]
            if w <= 0 or h <= 0 or a[2] <= 0 or a[3] <= 0 or tuple(a) in painted:      # the wide sheet's bodies share one picture
                continue
            painted.add(tuple(a))
            if box in eye_roles:
                source = scaled("e" + eye_roles[box], lambda n=eye_roles[box]: eye_art(n))
            elif box in mouth_roles:
                source = scaled("m" + mouth_roles[box], lambda n=mouth_roles[box]: mouth_art(n))
            elif kind == "adv" and box in BODY and (src / f"pose_{BODY[box]}.png").exists():
                source = scaled(f"p{box}", lambda n=BODY[box]: Image.open(src / f"pose_{n}.png").convert("RGBA"))
            else:
                source = scaled("main", lambda: base)
            piece = source.crop((round(x - ox), round(y - oy), round(x - ox) + w, round(y - oy) + h))
            page.alpha_composite(piece.resize((a[2], a[3]), Image.Resampling.LANCZOS), (a[0], a[1]))
        page.save(folder / f"{name}.png")
        print(name, "written", len(boxes), "boxes", flush=True)
    if only_story or pages is not None and "cutinchr_CHR57_8888" not in pages:
        return

    name = "cutinchr_CHR57_8888"
    kind, pattern, size, anchor, width = T.LAYOUTS[name]
    gtx = T.page_gtx(arc, pattern, spec.get("layout_from", 1))
    rects = T.fanchars.gfuv_rects(gtx)[0]
    sprites = T.fanchars.gtsh_parts(gtx)[2]
    cut = Image.open(src / "cutin.png").convert("RGBA")
    sc = float(art["cutin_scale"])
    fit = spec.get("cutin_fit")     # 2026-12-02: the author's cutinfit.py placement (ZERO sets x1.5, eyes near (1330, 440)), kept on reruns
    if fit:
        sc, anchor = float(fit["scale"]), tuple(fit["eyes_at"])
    big = cut.resize((round(cut.width * sc), round(cut.height * sc)), Image.Resampling.LANCZOS)
    ox, oy = anchor[0] - art["cutin_eyes"][0] * sc, anchor[1] - art["cutin_eyes"][1] * sc
    boxes = {}
    for parts in sprites:
        for pg, box, x, y, w, h in parts:
            if pg == 0:
                boxes[box] = (x, y, w, h)
    page = Image.new("RGBA", size, (0, 0, 0, 0))
    for box, (x, y, w, h) in boxes.items():
        a = rects[box]
        if w > 0 and h > 0 and a[2] > 0 and a[3] > 0:
            piece = big.crop((round(x - ox), round(y - oy), round(x - ox) + w, round(y - oy) + h))
            page.alpha_composite(piece.resize((a[2], a[3]), Image.Resampling.LANCZOS), (a[0], a[1]))
    page.save(folder / f"{name}.png")
    # the flash covers sprite 0's rectangle, so it lines up with the figure placed above
    x, y, w, h = next(p for p in sprites[0] if p[0] == 1)[2:6]
    alpha = big.crop((round(x - ox), round(y - oy), round(x - ox) + w, round(y - oy) + h)).getchannel("A").resize(T.SILHOUETTE[2:], Image.Resampling.LANCZOS)
    flash = Image.new("RGBA", (1024, 1024), (255, 255, 255, 0))
    white = Image.new("RGBA", alpha.size, (255, 255, 255, 0))
    white.putalpha(alpha)
    flash.alpha_composite(white, T.SILHOUETTE[:2])
    flash.save(folder / "cutinchr_CHR57_4444.png")
    print("cut-in pages written", flush=True)


if __name__ == "__main__":
    build(sys.argv[1])
