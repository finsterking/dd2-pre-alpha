"""Contact sheets: one row per ZERO character, one cell per skin (Bust-up.png), labelled."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

Z = Path("B:/Cardfight Vanguard/Cardfight Vanguard Zero/Vanguard ZERO/Characters")
OUT = Path(sys.argv[1])
CELL, ROWS = 150, 8
rows = []
for d in sorted(p for p in Z.iterdir() if p.is_dir()):
    for c in ([d] if (d / "Skins").is_dir() else sorted(p for p in d.iterdir() if (p / "Skins").is_dir())):
        skins = sorted(p for p in (c / "Skins").iterdir() if p.is_dir())
        if skins:
            rows.append((c.name if c is d else f"{d.name}/{c.name}", skins))
print(len(rows), "characters,", sum(len(s) for _, s in rows), "skins, widest", max(len(s) for _, s in rows))
for page in range(0, len(rows), ROWS):
    chunk = rows[page:page + ROWS]
    w = max(len(s) for _, s in chunk)
    sheet = Image.new("RGB", (w * CELL, len(chunk) * (CELL + 14)), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for y, (name, skins) in enumerate(chunk):
        for x, skin in enumerate(skins):
            src = next((skin / n for n in ("Bust-up.png", "Full body.png") if (skin / n).exists()), None)
            if src:
                im = Image.open(src).convert("RGBA")
                im.thumbnail((CELL, CELL))
                bg = Image.new("RGBA", im.size, (90, 90, 90, 255))
                bg.alpha_composite(im)
                sheet.paste(bg.convert("RGB"), (x * CELL, y * (CELL + 14) + 14))
            draw.text((x * CELL + 2, y * (CELL + 14) + 1), (name[:16] + " " if x == 0 else "") + skin.name[-3:], fill=(255, 255, 0))
    sheet.save(OUT / f"zero_skins_{page // ROWS + 1:02d}.png")
    print(page // ROWS + 1, [n for n, _ in chunk])
