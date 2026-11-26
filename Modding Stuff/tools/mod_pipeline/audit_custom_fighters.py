"""Check every package in sets/fighters against what make_custom_fighter.py needs and how the game assembles it. Read only.
Writes output/reports/custom_fighter_audit.csv and contact sheets output/reports/custom_fighter_audit_N.png (main picture, then story, battle face and cut-in face as the game stacks them).

python -E -X utf8 audit_custom_fighters.py
"""
import csv
import json
import re
import struct
import sys
import tempfile
import wave
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import comp  # noqa: E402
import fanchars  # noqa: E402
import modtool  # noqa: E402

PAGES = {"ch_057_8888.png": (4096, 2048), "status_face_CHR57_8888.png": (512, 512), "CHR57_8888.png": (1024, 1024),
         "cutinchr_CHR57_8888.png": (2048, 2048), "cutinchr_CHR57_4444.png": (1024, 1024)}
LAYOUT = {"ch_057_8888.png": "ui/adv/ch/01/ch_01_pk.cmp", "status_face_CHR57_8888.png": "ui/character/status_face/01/ch_01_pk.cmp",
          "CHR57_8888.png": "ui/character/cutin_face/01/ch_01_pk.cmp"}
SPRITES = {"ch_057_8888.png": [79, 0, 3], "status_face_CHR57_8888.png": [30, 0, 3], "CHR57_8888.png": [6, 0, 3]}


def gtx_of(arc, path):
    d = arc.read(arc.by_path(path))
    m = {n: d[a:a + s] for n, a, s in comp.directory(d)}
    return next(v for k, v in m.items() if k.endswith(".gtx"))


def assemble(page, rects, parts_list):
    parts = [p for s in parts_list for p in s if p[0] == 0]
    xs = [p[2] for p in parts] + [p[2] + p[4] for p in parts]
    ys = [p[3] for p in parts] + [p[3] + p[5] for p in parts]
    canvas = Image.new("RGBA", (max(xs) - min(xs), max(ys) - min(ys)), (0, 0, 0, 0))
    for _, box, x, y, w, h in parts:
        a = rects[box]
        canvas.alpha_composite(page.crop((a[0], a[1], a[0] + a[2], a[1] + a[3])).resize((w, h)), (x - min(xs), y - min(ys)))
    return canvas, min(xs), min(ys)


def voices(folder, spec):
    d = folder / (spec.get("voice_dir") or "voices/DD2")
    if not d.is_dir():
        return "none", "", 0
    files = sorted(d.glob("*.wav"))
    silent = 0
    bad = 0
    formats = set()
    for f in files:
        try:
            with wave.open(str(f)) as w:
                formats.add((w.getnchannels(), w.getsampwidth(), w.getframerate()))
                if f.stat().st_size < 7300:
                    silent += 1
        except Exception:
            bad += 1
    return len(files), f"{sorted(formats)} bad {bad}", len(files) - silent - bad


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="audit_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    layouts = {}
    for name, path in LAYOUT.items():
        g = gtx_of(arc, path)
        layouts[name] = (fanchars.gfuv_rects(g)[0], fanchars.gtsh_parts(g)[2])
    rows, tiles = [], []
    for folder in sorted(p for p in (WORK / "sets" / "fighters").iterdir() if p.is_dir()):
        problems, notes = [], []
        spec = {}
        try:
            spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        except Exception as e:
            problems.append(f"fighter.json: {e}")
        for key in ("name", "cv", "face_box", "color", "eyes", "head_box"):
            if key not in spec:
                problems.append(f"missing {key}")
        if len(spec.get("color", [])) != 7 or not all(re.fullmatch(r"[0-9a-fA-F]{6}", c) for c in spec.get("color", [])):
            problems.append("color is not 7 hex values")
        if not (spec.get("name") or {}).get("en") or not (spec.get("name") or {}).get("jp"):
            problems.append("name en/jp")
        main_art = None
        if not (folder / "main.png").exists():
            problems.append("no main.png")
        else:
            main_art = Image.open(folder / "main.png").convert("RGBA")
            w, h = main_art.size
            if w != h or w < 2048:
                problems.append(f"main.png is {w}x{h}, needs square 2048+")
            alpha = main_art.getchannel("A")
            lo, hi = alpha.getextrema()
            box = alpha.getbbox() or (0, 0, 0, 0)
            if lo > 0:
                problems.append("main.png has no transparency")
            if box[1] <= 2:
                notes.append("head touches top of main")
            if box[3] - box[1] < h * 0.45:
                notes.append(f"figure small, {box[3] - box[1]}px tall")
            for key in ("face_box", "head_box"):
                b = spec.get(key)
                if b and not (0 <= b[0] < b[2] <= w and 0 <= b[1] < b[3] <= h):
                    problems.append(f"{key} {b} outside main")
            eyes = spec.get("eyes")
            fb = spec.get("face_box")
            if eyes and fb and not (fb[0] <= eyes[0] <= fb[2] and fb[1] <= eyes[1] <= fb[3]):
                problems.append(f"eyes {eyes} outside face_box")
        tile = Image.new("RGB", (620, 220), (70, 70, 88))
        if main_art:
            t = main_art.copy()
            t.thumbnail((200, 200))
            tile.paste(t, (0, 16), t)
        x = 200
        for name, size in PAGES.items():
            f = folder / name
            if not f.exists():
                problems.append(f"no {name}")
                continue
            page = Image.open(f).convert("RGBA")
            if page.size != size:
                problems.append(f"{name} is {page.size}, needs {size}")
                continue
            if not page.getchannel("A").getbbox():
                problems.append(f"{name} is blank")
                continue
            if name in layouts:
                rects, sprites = layouts[name]
                c, _, _ = assemble(page, rects, [sprites[k] for k in SPRITES[name]])
                # a second head shows as art in the body box's top strip that the head layer also covers: compare body box top with the face area
                t = c.copy()
                t.thumbnail((140, 200))
                tile.paste(t, (x, 16), t)
                x += 142
                if name == "ch_057_8888.png":
                    body_parts = [p for p in sprites[79] if p[0] == 0]
                    body = max(body_parts, key=lambda p: p[4] * p[5])
                    a = rects[body[1]]
                    strip = page.crop((a[0], a[1], a[0] + a[2], a[1] + min(a[3], 40)))
                    if not strip.getchannel("A").getbbox():
                        notes.append("body box top is empty")
        d = ImageDraw.Draw(tile)
        d.text((2, 2), folder.name, fill=(255, 255, 255))
        tiles.append(tile)
        count, fmt, loud = voices(folder, spec)
        if count != "none" and count != 167:
            problems.append(f"{count} voice files, the slot has 167")
        imp = {}
        if (folder / "dd2_import.json").exists():
            imp = json.loads((folder / "dd2_import.json").read_text(encoding="utf-8"))
        else:
            problems.append("no dd2_import.json")
        if not (folder / "Import to DD2.cmd").exists():
            problems.append("no Import to DD2.cmd")
        rows.append([folder.name, "OK" if not problems else "PROBLEM", "; ".join(problems), "; ".join(notes), (spec.get("name") or {}).get("en", ""), count, loud, fmt,
                     spec.get("voice_source", ""), json.dumps(imp, ensure_ascii=False)[:160]])
        print(folder.name, "OK" if not problems else "PROBLEM", problems[:3], notes[:2], flush=True)
    with open(WORK / "output" / "reports" / "custom_fighter_audit.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["Folder", "Result", "Problems", "Notes", "Name", "Voice files", "Non-silent", "Format", "Voice source", "Import settings"])
        w.writerows(rows)
    for n in range(0, len(tiles), 20):
        chunk = tiles[n:n + 20]
        sheet = Image.new("RGB", (1240, 220 * ((len(chunk) + 1) // 2)), (40, 40, 50))
        for k, t in enumerate(chunk):
            sheet.paste(t, ((k % 2) * 620, (k // 2) * 220))
        sheet.save(WORK / "output" / "reports" / f"custom_fighter_audit_{n // 20 + 1}.png")
    print(sum(1 for r in rows if r[1] == "OK"), "of", len(rows), "pass")


if __name__ == "__main__":
    main()
