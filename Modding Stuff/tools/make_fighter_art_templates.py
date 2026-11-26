"""Blank art templates for a new fighter, from the layout files of a retail fighter (Yuki, 1): page sizes and sprite boxes only, no game art.
Output: Modding Stuff/output/faces/fighter_art_templates/ (one PNG per art page, overview.png, layout.txt).

python -E -X utf8 make_fighter_art_templates.py [CHARACTER]
"""
import struct
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
sys.path[:0] = [str(HERE / "donor_modtool")]
import comp  # noqa: E402
import fanchars  # noqa: E402
import modtool  # noqa: E402

OUT = HERE.parent / "output" / "faces" / "fighter_art_templates"
BUNDLES = {"story portrait": "ui/adv/ch/{0:02d}/ch_{0:02d}_pk.cmp", "battle status face": "ui/character/status_face/{0:02d}/ch_{0:02d}_pk.cmp",
           "cut-in face": "ui/character/cutin_face/{0:02d}/ch_{0:02d}_pk.cmp", "cut-in body": "ui/character/cutin_chara/{0:02d}/chara_{0:02d}_pk.cmp"}
SINGLE = {"VS screen": "ui/vs/vs_char_{0:02d}.tpc", "fighter picture": "ui/supply/chr_picture/chara/chr_picture_chr{0:03d}.tpc",
          "chibi mini": "ui/supply/chara_mini/chara/chara_mini_{0:03d}.tpc", "accessory tile": "ui/supply/chr_acce/chara/chr_acce_{0:02d}.tpc",
          "intro": "ui/adv/introduce/chara/intro_char_{0:03d}.tpc", "intro large": "ui/adv/introduce/chara_up/intro_char_up_{0:03d}.tpc"}
LINE, FILL, TEXT = (230, 60, 60, 255), (255, 255, 255, 255), (20, 20, 20, 255)


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def page_sizes(tpc):
    """[(name, w, h, bits)] from the DDS headers: fanchars.tpc_pages cannot read 16-bit pages."""
    n, hdr, _ = struct.unpack_from("<III", tpc, 4)
    out = []
    for i in range(n):
        e = 0x10 + 0x8C * i
        name = tpc[e:e + 0x80].split(b"\0")[0].decode()
        off, _, size = struct.unpack_from("<III", tpc, e + 0x80)
        blob = tpc[hdr + off:hdr + off + size]
        if blob[:4] == b"DDS ":
            h, w = struct.unpack_from("<II", blob, 12)
            out.append((name.rsplit(".", 1)[0], w, h, struct.unpack_from("<I", blob, 88)[0]))
    return out


def blank(w, h, rects, title):
    page = Image.new("RGBA", (w, h), (235, 235, 240, 255))
    d = ImageDraw.Draw(page)
    size = max(12, min(w, h) // 45)
    for i, (x, y, rw, rh) in enumerate(rects):
        if rw < 1 or rh < 1:
            continue
        d.rectangle((x, y, x + rw - 1, y + rh - 1), fill=FILL, outline=LINE, width=max(1, size // 8))
        d.text((x + 3, y + 2), f"{i}: {rw}x{rh}" if rw > size * 5 else str(i), fill=TEXT, font=font(size))
    if not rects:
        d.rectangle((0, 0, w - 1, h - 1), outline=LINE, width=max(2, size // 6))
        d.text((w // 20, h // 2), f"one full image {w}x{h}", fill=TEXT, font=font(size * 2))
    return page


def main():
    char = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    modtool.set_home(tempfile.mkdtemp(prefix="tpl_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    OUT.mkdir(parents=True, exist_ok=True)
    lines, panels = [], []
    for kind, pat in BUNDLES.items():
        e = arc.by_path(pat.format(char))
        if not e:
            continue
        d = arc.read(e)
        m = {n: d[a:a + s] for n, a, s in comp.directory(d)}
        gtx = next(v for k, v in m.items() if k.endswith(".gtx"))
        tpc = next(v for k, v in m.items() if k.endswith(".tpc"))
        rects = fanchars.gfuv_rects(gtx)
        blocks, _ = fanchars.gtsf_blocks(gtx)
        names = [gtx[o + 16:o + 52].split(b"\0")[0].decode() for mg, o, s in blocks if mg == b"GFUV"]
        _, sprites, _ = fanchars.gtsh_parts(gtx)
        sizes = {n: (w, h, b) for n, w, h, b in page_sizes(tpc)}
        lines.append(f"{kind}: {pat.format(char)}  {len(names)} page(s), {sum(len(r) for r in rects)} boxes, {len(sprites)} sprites, {len(fanchars.anim_table(gtx))} animations")
        for name, r in zip(names, rects):
            w, h, b = sizes.get(name, (1024, 1024, 32))
            lines.append(f"    page {name}: {w}x{h}, {b}-bit, {len(r)} boxes")
            img = blank(w, h, r, kind)
            f = f"{kind.replace(' ', '_')}__{name}.png"
            img.save(OUT / f)
            panels.append((f"{kind} ({w}x{h}, {len(r)} boxes)", img))
    for kind, pat in SINGLE.items():
        e = arc.by_path(pat.format(char))
        if not e:
            lines.append(f"{kind}: {pat.format(char)}  not in the game for this character")
            continue
        b = arc.read(e)
        ps = page_sizes(b)
        lines.append(f"{kind}: {pat.format(char)}  " + (", ".join(f"{w}x{h} {bits}-bit" for _, w, h, bits in ps) or f"plain file, {len(b)} bytes"))
        if ps:
            _, w, h, _ = ps[0]
            img = blank(w, h, [], kind)
            img.save(OUT / f"{kind.replace(' ', '_')}.png")
            panels.append((f"{kind} ({w}x{h})", img))
    lines.append("CPU list plate face: one box 380x136, on the shared sheet ui/menu/fightmenu (tools/mod_pipeline/make_cpu_plate.py crops it from the VS art)")
    plate = blank(380, 136, [(0, 0, 380, 136)], "plate")
    plate.save(OUT / "cpu_plate_face.png")
    panels.append(("CPU plate face (380x136)", plate))
    (OUT / "layout.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # overview, every page at the same scale
    scale, cols, cell = 0.14, 4, 300
    rows = (len(panels) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell + 10, rows * (cell + 34) + 10), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    for i, (label, img) in enumerate(panels):
        s = min(scale, (cell - 12) / img.width, (cell - 12) / img.height)
        t = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
        x, y = 10 + (i % cols) * cell, 10 + (i // cols) * (cell + 34)
        d.text((x, y), label, fill=(0, 0, 0), font=font(13))
        sheet.paste(t.convert("RGB"), (x, y + 20))
    sheet.save(OUT / "overview.png")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
