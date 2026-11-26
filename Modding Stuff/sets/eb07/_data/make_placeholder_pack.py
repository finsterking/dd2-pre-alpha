"""Stand-in BT12 pack art until the user's pack picture arrives (replace ../pack/bt12_pack.png and bt12_logo.png with the
real ones and run quick_fix.py): the Nebula Lord SP illustration with the set name, and a text logo.

python -E make_placeholder_pack.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "printed" / "BT12_S05_en.png"
OUT = HERE.parent / "pack"
FONT = r"C:\Windows\Fonts\seguibl.ttf"


def main():
    OUT.mkdir(exist_ok=True)
    card = Image.open(ART).convert("RGB")
    w, h = card.size
    illust = card.crop((int(w * .08), int(h * .03), int(w * .92), int(h * .62)))
    pack = Image.new("RGB", (887, 1774), (24, 12, 40))
    target_h = 1100
    illust = illust.resize((887, target_h))
    pack.paste(illust, (0, 340))
    d = ImageDraw.Draw(pack)
    d.text((443, 170), "BT12", font=ImageFont.truetype(FONT, 190), fill=(235, 200, 255), anchor="mm")
    for k, line in enumerate(("Binding Force of", "the Black Rings")):
        d.text((443, 1530 + k * 95), line, font=ImageFont.truetype(FONT, 76), fill="white", anchor="mm")
    pack.save(OUT / "bt12_pack.png")
    logo = Image.new("RGBA", (480, 168), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    d.text((240, 52), "BT12", font=ImageFont.truetype(FONT, 72), fill=(225, 190, 255, 255), anchor="mm",
           stroke_width=3, stroke_fill=(30, 10, 50, 255))
    d.text((240, 122), "Binding Force of the Black Rings", font=ImageFont.truetype(FONT, 27), fill="white", anchor="mm",
           stroke_width=2, stroke_fill=(30, 10, 50, 255))
    logo.save(OUT / "bt12_logo.png")
    print("stand-in pack art written")


if __name__ == "__main__":
    main()
