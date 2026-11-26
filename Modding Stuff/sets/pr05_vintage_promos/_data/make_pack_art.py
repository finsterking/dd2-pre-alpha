"""VINTAGE-PR05 (2026-11-24, Legion promos): copy of PR04's script, Vol.3's art recoloured EMERALD with a "5" (Vol.4 = crimson).
Original PR04 notes: Pack art + logo of "PR Card Pack: Vintage Vol.4" (VINTAGE-PR04, 2026-11-21; user: "use this artwork and put it in dd2 original
where the other pr packs are"): the game's own VINTAGE-PR03 list-pack and logo textures, recoloured from blue to crimson (Vol.1
teal, Vol.2 gold, Vol.3 blue), with the "3" redrawn as a "4" in the same layers (fill gradient, dark outline, blue band, glow).
The digit box is LOGO_DIGIT / LIST_DIGIT; on the logo it is cleared to transparent, on the list pack it is
replaced by Vol.1's title-banner background (no digit there).

Game files read (never written): I:/Dear Days 2 Modded app archive, ui/supply/card_pack_language/{list,logo}_pack_language/
VINTAGE-PR{,03}_{ListPack,LogoPack}.tpc (root + language/en; the en and root pictures are the same for these packs).
-> ../pack/pr05_pack.png (174x346, the list-pack art box) and ../pack/pr05_logo.png (512x256)

python -E make_pack_art.py
"""
import colorsys
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "pack"
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import modtool  # noqa: E402

FONT = "C:/Windows/Fonts/bahnschrift.ttf"
GLOW = 10          # the digit's glow + band + outline around its fill, in logo pixels (measured off Vol.3's "3")


def textures():
    modtool.set_home(tempfile.mkdtemp(prefix="pr05_art_"), str(HERE.parents[3]))
    arc = modtool.Archive(modtool.APP_DIR)
    get = lambda path, code: modtool.decode(arc.read(arc.by_path("language/en/" + path.format(code)))).convert("RGBA")  # noqa: E731
    return ({c: get(modtool.LISTPACK_PATH, c) for c in ("VINTAGE-PR", "VINTAGE-PR02", "VINTAGE-PR03")},
            {c: get(modtool.LOGO_PATH, c) for c in ("VINTAGE-PR02", "VINTAGE-PR03")})


# the "3" incl. its glow (x0, y0, x1, y1), measured by eye off VINTAGE-PR03 (2026-11-21; diffing against Vol.2 does not work: its
# title is laid out a little differently)
LOGO_DIGIT = (399, 140, 460, 216)
LIST_DIGIT = (139, 290, 162, 318)


def recolour(im, box=None):
    """blue / violet pixels (hue 200-290 deg, saturated) -> emerald; greys, the red Vanguard logo and white stay"""
    px = im.load()
    x0, y0, x1, y1 = box or (0, 0, *im.size)
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if a and s > 0.25 and 0.55 <= h <= 0.81:
                h2 = (h - 0.55) / 0.26 * 0.06 + 0.37      # 200-290 deg -> 133-155 deg (emerald) (keeps the light / dark steps)
                r2, g2, b2 = colorsys.hsv_to_rgb(h2 % 1.0, min(1.0, s * 1.05), v)
                px[x, y] = (round(r2 * 255), round(g2 * 255), round(b2 * 255), a)
    return im


def glyph_layers(size, box, k):
    """the "4" in Vol.3's digit style on a transparent page, its fill fitted to `box` minus the glow (k = scale, 1 = logo)"""
    g = GLOW * k
    x0, y0, x1, y1 = box[0] + g, box[1] + g, box[2] - g, box[3] - g
    font = ImageFont.truetype(FONT, 400)
    font.set_variation_by_name("Bold")
    big = Image.new("L", (600, 600), 0)
    ImageDraw.Draw(big).text((100, 50), "5", font=font, fill=255)
    big = big.transform(big.size, Image.AFFINE, (1, 0.22, -0.22 * 300, 0, 1, 0), Image.BICUBIC)   # the font's italic lean
    big = big.crop(big.getbbox())
    mask = Image.new("L", size, 0)
    mask.paste(big.resize((max(1, round(x1 - x0)), max(1, round(y1 - y0))), Image.LANCZOS), (round(x0), round(y0)))

    def grow(m, px):
        n = max(1, round(px * k))
        return m.filter(ImageFilter.MaxFilter(2 * n + 1))
    outline, band, glow = grow(mask, 2), grow(mask, 4), grow(mask, 8).filter(ImageFilter.GaussianBlur(1.5 * k))
    page = Image.new("RGBA", size, (0, 0, 0, 0))
    page.paste((101, 56, 238, 255), (0, 0), glow)
    page.paste((91, 120, 255, 255), (0, 0), band)
    page.paste((77, 0, 142, 255), (0, 0), outline)
    grad = Image.new("RGBA", size)
    gp = grad.load()
    for y in range(size[1]):
        f = min(1.0, max(0.0, (y - y0) / max(1, (y1 - y0))))
        c = tuple(round(a + (b_ - a) * f) for a, b_ in zip((248, 248, 240), (120, 170, 255)))
        for x in range(size[0]):
            gp[x, y] = (*c, 255)
    page.paste(grad, (0, 0), mask)
    return page


def main():
    OUT.mkdir(exist_ok=True)
    lists, logos = textures()
    # logo: the "3" cleared to transparent (the logo page has no background), the "4" drawn in its box, recoloured
    logo = logos["VINTAGE-PR03"].copy()
    box = LOGO_DIGIT
    logo.paste((0, 0, 0, 0), box)
    logo = Image.alpha_composite(logo, glyph_layers(logo.size, box, 1.0))
    recolour(logo).save(OUT / "pr05_logo.png")
    # list pack: the "3" (title banner rows only) replaced by Vol.1's banner background, the "4" at the logo's scale
    lst = lists["VINTAGE-PR03"].copy()
    lbox = LIST_DIGIT
    lst.paste(lists["VINTAGE-PR"].crop(lbox), lbox[:2])
    k = (lbox[3] - lbox[1]) / (box[3] - box[1])
    lst = Image.alpha_composite(lst, glyph_layers(lst.size, lbox, k))
    recolour(lst, (0, 0, *modtool.LISTPACK_BOX[2:])).crop(modtool.LISTPACK_BOX).save(OUT / "pr05_pack.png")
    print("logo digit", box, "list digit", lbox, "k", round(k, 3), "->", OUT)


if __name__ == "__main__":
    main()
