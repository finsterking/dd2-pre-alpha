"""A Vanguard ZERO skin (the 2026-11-13 folder layout: Characters/<id name>/Skins/Skin NNN/) as a fighter art set:
- Full body.png + Full body mask.png (the largest mask piece) -> the figure, through source_art.py's "png" route (sets/fighters/KEY);
- Icons and faces/<id>_00 (head without a face), _01 / _07-_12 (the faces: neutral, smirk, happy, troubled, gritted, shout, eyes
  closed), _90 / _91 (their masks) -> art_src/head_main.png + head_face_*.png, ZERO's own head with every expression. It is drawn
  front-on, not in the figure's pose, so slice_art_src.py builds the fight's status face and the cut-in face from it
  (fighter.json "head_art") and the figure keeps its one face (user 2026-11-13: "we have all their face art, why are you not using it").
Eye detection misses on these 1024 px figures: set fighter.json "source_eyes" (in the full-body picture) by hand and run again.

python -E -X utf8 zero_skin_set.py "104 Kamui Katsuragi" 6 rv_kamui_katsuragi "Reverse Kamui" [MASK_SKIN]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import source_art  # noqa: E402

ZERO = Path(r"B:\Cardfight Vanguard\Cardfight Vanguard Zero\Vanguard ZERO\Characters")
# DD2 expression (slice_art_src: eye art / mouth art) <- ZERO face number; a skin without that face uses 01
FACES = {"main": 1, "smile": 7, "laugh": 12, "blink": 12, "closed": 12, "sad": 9, "angry": 10, "shout": 11, "surprised": 9}


def largest(mask):
    count, labels, stats, _ = cv2.connectedComponentsWithStats((mask > 128).astype(np.uint8))
    return np.where(labels == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA])), mask, 0).astype(np.uint8)


def head_art(src, out, eyes_hint=None):
    """ZERO's head with each face -> out/head_main.png, head_face_<name>.png on source_art's canvas (eyes at EYE_AT, EYE_GAP apart);
    returns fighter.json "head_art", or None when the skin has no faces. eyes_hint = fighter.json "head_eyes" [[x, y], [x, y]] in the
    face picture (_01), set by hand where the 01 / 12 difference misses (2026-12-01 Matt = 510 Yuichirou: the guess drew him small)."""
    icons = src / "Icons and faces"
    one = lambda suffix: next(iter(sorted(p for p in icons.glob(f"*_{suffix}.png") if "#" not in p.name)), None)
    if not all(one(n) for n in ("00", "01", "90", "91")):
        return None
    base = np.asarray(Image.open(one("00")).convert("RGB"))
    def shape(path):              # these masks are white pictures whose alpha is the shape
        im = Image.open(path).convert("RGBA")
        alpha = np.asarray(im.getchannel("A"))
        return alpha if alpha.min() < 255 else np.asarray(im.convert("L"))

    hmask, fmask = shape(one("90")), shape(one("91"))
    # where the face sits in the head: the face mask against the hole of the head mask
    filled = cv2.morphologyEx((hmask > 128).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((91, 91), np.uint8))
    hole = ((filled > 0) & (hmask <= 128)).astype(np.float32)
    _, _, (fx, fy), _ = cv2.minMaxLoc(cv2.matchTemplate(hole, (fmask > 128).astype(np.float32), cv2.TM_SQDIFF))
    fh, fw = fmask.shape

    def face(number):
        f = one(f"{number:02d}") or one("01")
        return np.asarray(Image.open(f).convert("RGB"))

    def composed(number):
        rgb, alpha = base.copy(), hmask.copy()
        a = (fmask[..., None] / 255.0)
        rgb[fy:fy + fh, fx:fx + fw] = (face(number) * a + rgb[fy:fy + fh, fx:fx + fw] * (1 - a)).astype(np.uint8)
        alpha[fy:fy + fh, fx:fx + fw] = np.maximum(alpha[fy:fy + fh, fx:fx + fw], fmask)
        return Image.fromarray(np.dstack([rgb, alpha]))

    # the eyes: where the neutral face and the eyes-closed face differ in the upper part of the face
    diff = (np.abs(face(1).astype(int) - face(12).astype(int)).sum(2) > 90) & (fmask > 128)
    diff[int(fh * 0.66):] = False
    count, labels, stats, cent = cv2.connectedComponentsWithStats(cv2.dilate(diff.astype(np.uint8), np.ones((5, 5), np.uint8)))
    blobs = sorted(range(1, count), key=lambda k: -stats[k, cv2.CC_STAT_AREA])[:2]
    eyes = sorted(tuple(cent[k]) for k in blobs)
    if eyes_hint:
        eyes = sorted(tuple(map(float, p)) for p in eyes_hint)
    elif len(eyes) < 2 or not 0.25 * fw < eyes[1][0] - eyes[0][0] < 0.7 * fw:
        eyes = [(fw * 0.30, fh * 0.52), (fw * 0.71, fh * 0.52)]          # where ZERO's icon faces have them (Kamui 006)
        print("head: eyes not found from faces 01 / 12, the usual place is used")
    gap = float(np.hypot(eyes[1][0] - eyes[0][0], eyes[1][1] - eyes[0][1]))
    scale = source_art.EYE_GAP / gap
    mid = (fx + (eyes[0][0] + eyes[1][0]) / 2, fy + (eyes[0][1] + eyes[1][1]) / 2)
    ex, ey, d = source_art.EYE_AT[0], source_art.EYE_AT[1], source_art.EYE_GAP
    shift = (ex - mid[0] * scale, ey - mid[1] * scale)
    for name, number in FACES.items():
        source_art.placed(composed(number), scale, shift).save(out / ("head_main.png" if name == "main" else f"head_face_{name}.png"))
    print(f"head: face at ({fx}, {fy}) in the {base.shape[1]}x{base.shape[0]} head, eyes {gap:.0f} px apart, drawn x{scale:.2f}")
    return {"eyes": [round(ex), round(ey)], "pages": ["status_face_CHR57_8888", "CHR57_8888"],
            "eye_mask": [round(v) for v in (ex - 1.2 * d, ey - 0.8 * d, ex + 1.2 * d, ey + 0.42 * d)],
            "mouth_mask": [round(v) for v in (ex - 0.7 * d, ey + 0.42 * d, ex + 0.7 * d, ey + 1.25 * d)]}


def main():
    character, skin, key, name = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    src = ZERO / character / "Skins" / f"Skin {skin:03d}"
    art = Image.open(src / "Full body.png").convert("RGBA")
    # a 6th argument = the skin whose mask to use (Kamui 006 has none; 005 is the same pose without the Reverse marks)
    mask = Image.open((src.parent / f"Skin {int(sys.argv[5]):03d}" if len(sys.argv) > 5 else src) / "Full body mask.png").convert("L")
    assert mask.size == art.size, (mask.size, art.size)
    art.putalpha(Image.fromarray(largest(np.asarray(mask))))      # some masks carry stray shapes beside the figure (Aichi 009: a bar)
    folder = source_art.T.WORK / "sets" / "fighters" / key
    (folder / "art_src").mkdir(parents=True, exist_ok=True)
    picture = folder / "zero_full_body.png"
    art.save(picture)
    spec_path = folder / "fighter.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else {}
    spec.setdefault("name", {"en": name, "jp": name})
    spec["zero_skin"] = str(src)
    head = head_art(src, folder / "art_src", spec.get("head_eyes"))
    if head:
        spec["head_art"] = head
    else:
        spec.pop("head_art", None)
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    source_art.build("png", str(picture), key, out=str(folder))     # its art_src is this tool's (head art): not hand-made


if __name__ == "__main__":
    main()
