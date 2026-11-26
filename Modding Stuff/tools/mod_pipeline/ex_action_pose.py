"""EX fighters' action pose (user 2026-11-16: the VS screen, the big cut-in and the fighter picture show the small standing figure; DD2's
show an action bust, e.g. Yuki reaching out with her cards). Vanguard EX has one per character: CardLink/Char/CharNNN (romfs dump)
= a body sprite (+ a reaching hand on some) and five heads, laid out by its CardLink.gtx on the CardLink_CharNNN_8888 sheet. Composed
from those original pixels at 1:1 (no scaling, no drawing):
  art_src/pose.png      the pose on its own 2048-wide canvas (body sprite 2 + head sprite 3)
  art_src/vs.png        the VS picture: EX's Fight_BustUp (its own start-of-fight bust, drawn at retail VS head size; the CardLink
                        pose is about half that and must not be enlarged) at 1:1 in the 2048 square, head where retail Yuki's is
                        (EX fighters use her layout, 1); without a bust, the pose
  art_src/portrait.png  the fighter picture (chr_picture): the pose (it was the raw CardLink sheet of loose pieces)
make_custom_fighter takes vs.png / portrait.png when they are there.

python -E -X utf8 ex_action_pose.py [KEY ...]       (default: every EX fighter with a CardLink pose)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_ex_fighters  # noqa: E402
import slice_fighter_pages as T  # noqa: E402
import source_art  # noqa: E402

WORK = HERE.parents[1]
ROMFS = Path(r"F:\eden\user\dump\01009B600B9AA000\romfs\App\Graphic2D\CardLink\Char")
SHEETS = WORK / "analysis" / "extracted" / "Vanguard EX images" / "characters"
# retail Yuki's vs_char_01: her head (hair) is centred near x 990 and starts near y 226 in the 2048 square
VS_HEAD_X, VS_HEAD_TOP = 990, 226
# what the VS screen shows of the square (user's screenshot 2026-11-16: Emi's old picture, y 261-828 in the square, at screen y
# 100-575 of 910 = the square at ~0.84 from about x 577 / y 140 on): a bust must reach below its bottom or its cut edge shows
VS_WINDOW = (577, 140, 1530, 1225)
# eye line in the VS square set by hand where the eye search misreads glasses / hair / Eru's bandage (2026-11-16 user: "cuts off
# their faces" on the CPU plates; measured on output/ex_vs_and_plate_check.png)
EYE_Y = {"ex_itsuki_suwabe": 560, "ex_kouji_ibuki": 535, "ex_leon_soryu": 660, "ex_kourin_tatsunagi": 685, "ex_eru_nakagami": 485}
NO_EYE_SEARCH = set(EYE_Y)
NOT_THEIRS = {35, 36}           # Shigi / Shin Nitta: EX ships Izuru's CardLink (Char001) under their numbers
OPEN_HEAD_NUMBERS = {1, 9, 13, 15, 19, 20, 21, 23, 24, 25, 26, 29, 30, 31, 34}


def pose(ex_number, head_index=None):
    """(pose on a 2048-wide canvas, the head sprite's box (x, y, w, h)) or None when EX has no CardLink pose."""
    if ex_number in NOT_THEIRS:
        return None
    if head_index is None:
        head_index = 5 if ex_number in OPEN_HEAD_NUMBERS else 3
    gtx_path = ROMFS / f"Char{ex_number:03d}" / "CardLink.gtx"
    sheet = next(SHEETS.glob(f"{ex_number:02d} */CardLink_Char{ex_number:03d}_8888.png"), None)
    if not gtx_path.exists() or sheet is None:
        return None
    gtx = gtx_path.read_bytes()
    rects, parts = T.fanchars.gfuv_rects(gtx), T.fanchars.gtsh_parts(gtx)[2]
    page = Image.open(sheet).convert("RGBA")
    blocks, _ = T.fanchars.gtsf_blocks(gtx)
    names = [gtx[o + 16:o + 52].split(b"\0")[0] for m, o, s in blocks if m == b"GFUV"]
    char = next(i for i, n in enumerate(names) if n.startswith(b"CardLink_Char"))   # the pages' order differs per character
    body, head = parts[2], parts[head_index]        # sprites 0 / 1 are the card, 3-7 the five heads
    shown = [q for q in body + head if q[0] == char]
    head = [q for q in head if q[0] == char]
    size = (max(2048, max(q[2] + q[4] for q in shown)), max(q[3] + q[5] for q in shown))
    im = T.fanchars.compose(shown, rects, [page] * len(names), size)
    hx, hy = min(q[2] for q in head), min(q[3] for q in head)
    hw, hh = max(q[2] + q[4] for q in head) - hx, max(q[3] + q[5] for q in head) - hy
    return im, (hx, hy, hw, hh)


def vs_picture(im, head, fill_down=False, offset=(0, 0)):
    """im at 1:1 in the 2048 VS square, its head box (x, y, w, h) centred on retail Yuki's head; the square cuts what falls outside.
    fill_down (a bust cut straight at its bottom): lowered until that edge is below the screen's window, like retail figures."""
    hx, hy, hw, _ = head
    y = VS_HEAD_TOP - hy
    if fill_down:
        y = max(y, VS_WINDOW[3] + 8 - im.height)
        if (np.asarray(im.getchannel("A"))[0] > 40).sum() > 20:     # EX cut the hair at the page top (Kamui, Tetsu, Kourin, Shin):
            y = min(y, VS_WINDOW[1] - 4)                           # that edge goes just off the screen's top, like retail heads
    y += offset[1]
    out = Image.new("RGBA", (2048, 2048))
    out.paste(im, (round(VS_HEAD_X - (hx + hw / 2)) + offset[0], y))    # no mask: the empty square takes the pixels exactly (Codex)
    return out, y + hy           # and the head's top in the square


def bust(ex_number):
    """(EX Fight_BustUp, its head box) or None. Head box: the widest row of the top 35 % of the drawing (hair included)."""
    f = next(SHEETS.glob(f"{ex_number:02d} */Fight_BustUp_{ex_number:03d}_8888.png"), None)
    if f is None:
        return None
    im = Image.open(f).convert("RGBA")
    a = np.asarray(im.getchannel("A")) > 40
    ys = np.nonzero(a.any(1))[0]
    top = int(ys[0])
    band = a[top:top + int((ys[-1] - top) * 0.35)]
    xs = np.nonzero(band.any(0))[0]
    return im, (int(xs[0]), top, int(xs[-1] - xs[0]), int(band.shape[0]))


def build(key):
    _, game, source, *_ = next(f for f in build_ex_fighters.FIGHTERS if f[0] == key)
    folder = WORK / "sets" / "fighters" / key
    made = pose(int(source)) if game == "ex" else None
    face = bust(int(source)) if game == "ex" else None
    src = folder / "art_src"
    spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
    spec.pop("pose_head", None)
    for name in ("pose.png", "vs.png"):            # a picture from an earlier run that no longer applies
        (src / name).unlink(missing_ok=True)
    if made:
        im, head = made
        im.save(src / "pose.png")
        im.save(src / "portrait.png")
        spec["pose_head"] = list(head)
    else:                          # source_art's raw CardLink sheet (Shigi / Shin: Izuru's copy): the fighter picture falls back
        (src / "portrait.png").unlink(missing_ok=True)   # to the standing figure (make_custom_fighter.art_files)
    if face:                       # no bust (Nayuta): the half-size pose would look small, keep the old VS picture and plate
        # fighter.json "vs_offset" [dx, dy] (px in the 2048 square) and "plate_eye_y": hand framing (art review, Codex 2026-11-16)
        vs, top = vs_picture(*face, fill_down=True, offset=spec.get("vs_offset", (0, 0)))
        vs.save(src / "vs.png")
        # CPU list plate (make_cpu_plate.py crops it from the VS picture): retail-size heads take a retail-size box, like 47's
        # (1267 x 453, centred on the head), the eyes 170 below its top as on the retail plates (the hair top misleads: tall hair)
        hw, hh = face[1][2:]
        ey = top + round(hw * 0.55)       # no believable pair (glasses, closed eyes): about where anime eyes sit under the hair
        try:                              # the face only: the middle of the head, below the hair top, above the collar
            if key in NO_EYE_SEARCH:
                raise SystemExit
            box = (round(VS_HEAD_X - hw * 0.3), top + round(hw * 0.2), round(VS_HEAD_X + hw * 0.3), top + round(hw * 0.9))
            eyes = source_art.find_eyes(vs, box)
            if 0.12 * hw < abs(eyes[1][0] - eyes[0][0]) < 0.5 * hw and abs(eyes[1][1] - eyes[0][1]) < 0.08 * hw:
                ey = round((eyes[0][1] + eyes[1][1]) / 2)
        except (Exception, SystemExit):   # find_eyes exits when it sees none
            pass
        ey = spec.get("plate_eye_y") or EYE_Y.get(key, ey)
        spec["plate_crop"] = [VS_HEAD_X - 633, ey - 170, VS_HEAD_X + 634, min(2048, ey - 170 + 453)]
    (folder / "fighter.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(key, "pose" if made else "no pose", "/ VS from", "bust" if face else "nothing (kept)")
    return bool(made or face)


if __name__ == "__main__":
    keys = sys.argv[1:] or [k for k, game, *_ in build_ex_fighters.FIGHTERS if game == "ex"]
    for k in keys:
        build(k)
