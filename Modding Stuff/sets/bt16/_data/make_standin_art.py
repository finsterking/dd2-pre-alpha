"""Stand-in card faces for BT16 / TD16 (2026-11-07): the set is checked in vgsim only and not installed, and the official
images were not downloaded (downloads need the user's OK). Writes ../art/printed/<SET>_<NUM>_<en|jp>.png (350x510, clan
colour, code + name + "STAND-IN") for every spec whose art file is missing. Run fetch_images.py later to replace them with
the official faces (it overwrites these files).

python -E -X utf8 make_standin_art.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
COLOURS = {"royal_paladin": (70, 110, 200), "gold_paladin": (200, 160, 40), "narukami": (150, 40, 160),
           "link_joker": (180, 30, 30), "spike_brothers": (40, 40, 40), "aqua_force": (30, 140, 200)}


def font(size):
    for name in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    made = 0
    for path in sorted(CARDS.glob("*/*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        for key in ("art", "art_jp"):
            target = (path.parent / spec[key]).resolve()
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            img = Image.new("RGBA", (350, 510), COLOURS.get(path.parent.name, (90, 90, 90)) + (255,))
            d = ImageDraw.Draw(img)
            d.rectangle((55, 8, 295, 270), fill=(235, 235, 235, 255))
            d.text((175, 140), "STAND-IN", fill=(120, 120, 120, 255), font=font(30), anchor="mm")
            d.text((175, 300), spec["code"], fill="white", font=font(26), anchor="mm")
            words, lines, cur = spec["name"].split(), [], ""
            for w in words:
                if len(cur) + len(w) > 22:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for k, line in enumerate(lines[:4]):
                d.text((175, 345 + 30 * k), line, fill="white", font=font(20), anchor="mm")
            img.save(target)
            made += 1
    print(made, "stand-in faces written")


if __name__ == "__main__":
    main()
