"""Stage one Vanguard EX character as a swappable Dear Days 2 slot-57 fighter.

Usage: py -E -X utf8 stage_vanguard_character.py 01 <generated_main.png>
For Misaki, omit generated_main to keep the user's selected main.png.
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import sys
import wave
import zipfile
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
CHARACTERS = WORK / "analysis" / "extracted" / "Vanguard EX images" / "characters"
VOICES = WORK / "analysis" / "extracted" / "Vanguard EX audio" / "Voices"
FIGHT_LINES, COM_LINES, SLOT = 147, 20, 57


def blank_wav() -> bytes:
    buffer = BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(48000)
        out.writeframes(bytes(4800))
    return buffer.getvalue()


def parse_name(folder: Path, character_id: int) -> tuple[str, str, str]:
    text = folder.name[3:]
    jp_match = re.search(r"\(([^()]*)\)$", text)
    jp = jp_match.group(1) if jp_match else ""
    en = text[:jp_match.start()].strip() if jp_match else text.strip()
    if character_id == 33:
        en = "Shin Nitta (young)"
    key = re.sub(r"[^a-z0-9]+", "_", en.casefold()).strip("_")
    if character_id == 33:
        key = "shin_nitta_young"
    return en, jp, key


def make_main(source: Path, target: Path) -> Image.Image:
    image = Image.open(source).convert("RGBA")
    fitted = ImageOps.contain(image, (2048, 2048), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
    canvas.alpha_composite(fitted, ((2048 - fitted.width) // 2, (2048 - fitted.height) // 2))
    target.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(target, "PNG")
    return canvas


def colors(image: Image.Image) -> list[str]:
    small = image.copy()
    small.thumbnail((256, 256), Image.Resampling.LANCZOS)
    rgb = Image.new("RGB", small.size, (0, 0, 0))
    rgb.paste(small, mask=small.getchannel("A"))
    pal = rgb.quantize(colors=7, method=Image.Quantize.MEDIANCUT)
    values = pal.getpalette()
    counts = sorted(pal.getcolors(256 * 256) or [], reverse=True)
    output = []
    for _, idx in counts:
        r, g, b = values[idx * 3:idx * 3 + 3]
        if max(r, g, b) < 18 or (r > 248 and g > 248 and b > 248):
            continue
        color = f"{r:02x}{g:02x}{b:02x}"
        if color not in output:
            output.append(color)
        if len(output) == 7:
            break
    defaults = ["465b83", "e8eaf2", "252b39", "ba4452", "b6a4d3", "50949a", "d6b572"]
    return (output + defaults)[:7]


def anchors(image: Image.Image) -> tuple[list[int], list[int], list[int]]:
    alpha = image.getchannel("A")
    bbox = alpha.getbbox() or (0, 0, image.width, image.height)
    left, top, right, bottom = bbox
    height = bottom - top
    cx = round((left + right) / 2)
    head_w = round(height * 0.24)
    head_h = round(height * 0.275)
    head_top = max(0, top)
    head_bottom = min(image.height, head_top + head_h)
    head_box = [max(0, cx - head_w // 2), head_top, min(image.width, cx + head_w // 2), head_bottom]
    face_box = [max(0, cx - round(head_w * 0.40)), head_top + round(head_h * 0.13),
                min(image.width, cx + round(head_w * 0.40)), head_top + round(head_h * 0.85)]
    eyes = [cx, head_top + round(head_h * 0.50)]
    return face_box, head_box, eyes


def write_main_ora(path: Path, image: Image.Image, head_boxes: list[list[int]]) -> None:
    body = image.copy()
    alpha = body.getchannel("A")
    for head_box in head_boxes:
        alpha.paste(0, tuple(head_box), Image.new("L", (head_box[2] - head_box[0], head_box[3] - head_box[1]), 255))
    body.putalpha(alpha)
    root = ET.Element("image", {"version": "0.0.1", "w": "2048", "h": "2048", "name": path.stem})
    stack = ET.SubElement(root, "stack")
    ET.SubElement(stack, "layer", {"name": "Full character illustration", "src": "data/main.png", "opacity": "1.0",
                                    "visibility": "visible", "composite-op": "svg:src-over", "x": "0", "y": "0"})
    ET.SubElement(stack, "layer", {"name": "Headless body base", "src": "data/body_headless.png", "opacity": "1.0",
                                    "visibility": "hidden", "composite-op": "svg:src-over", "x": "0", "y": "0"})
    ET.SubElement(stack, "layer", {"name": "Transparent canvas", "src": "data/transparent.png", "opacity": "1.0",
                                    "visibility": "visible", "composite-op": "svg:src-over", "x": "0", "y": "0"})
    thumb = image.copy()
    thumb.thumbnail((256, 256), Image.Resampling.LANCZOS)
    images = {}
    for name, im in (("main", image), ("body_headless", body), ("transparent", Image.new("RGBA", image.size, (0, 0, 0, 0))),
                     ("thumbnail", thumb)):
        buf = BytesIO()
        im.save(buf, "PNG")
        images[name] = buf.getvalue()
    merged = BytesIO()
    image.save(merged, "PNG")
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("mimetype", "image/openraster", compress_type=zipfile.ZIP_STORED)
        archive.writestr("stack.xml", ET.tostring(root, encoding="utf-8", xml_declaration=True))
        archive.writestr("mergedimage.png", merged.getvalue())
        archive.writestr("Thumbnails/thumbnail.png", images["thumbnail"])
        for name in ("main", "body_headless", "transparent"):
            archive.writestr(f"data/{name}.png", images[name])


def voice_sources(character_id: int) -> list[tuple[int, str]]:
    if character_id == 32:
        return [(34, "Nayuta"), (35, "Shigi")]
    if character_id in (33,):
        return [(36, "Shin Nitta voice for young Shin")]
    return [(character_id, "Vanguard EX source")]


def copy_voice_assets(folder: Path, character_id: int) -> dict:
    target_root = folder / "voices"
    mapping = voice_sources(character_id)
    raw = target_root / "source"
    available = []
    by_id = {}
    for source_id, label in mapping:
        source_folder = next((p for p in VOICES.iterdir() if p.is_dir() and p.name.startswith(f"{source_id:02d} ")), None)
        if not source_folder:
            continue
        by_id[source_id] = source_folder
        out_folder = raw / f"{source_id:02d}_{source_folder.name[3:].split('(')[0].strip().replace(' ', '_')}"
        for category in ("Battle", "Common", "Story"):
            cat = source_folder / category
            if not cat.is_dir():
                continue
            for src in cat.glob("*.wav"):
                out = out_folder / category / src.name
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, out)
        available.append({"source_id": source_id, "label": label, "folder": source_folder.name})
    dd2 = target_root / "DD2"
    dd2.mkdir(parents=True, exist_ok=True)
    silent = blank_wav()
    mapping_rows = []
    for kind, source_category, source_code, count in (("FIGHT", "Battle", "BTL", FIGHT_LINES),
                                                       ("COM", "Common", "COM", COM_LINES)):
        for line in range(1, count + 1):
            source_id = None
            if mapping:
                source_id, _ = mapping[(line - 1) % len(mapping)]
            source_path = None
            if source_id in by_id:
                candidate = by_id[source_id] / source_category / f"VO_{source_id:02d}_{source_code}_{line:03d}.wav"
                if candidate.is_file():
                    source_path = candidate
            out = dd2 / f"VO_{SLOT:03d}_{kind}_{line:03d}.wav"
            if source_path:
                with wave.open(str(source_path), "rb") as w:
                    params = w.getparams()
                    if params.nchannels == 1 and params.sampwidth == 2 and params.framerate == 48000:
                        data = source_path.read_bytes()
                    else:
                        data = silent
                out.write_bytes(data)
                mapping_rows.append({"kind": kind, "dd2_line": line, "source": str(source_path.relative_to(VOICES)), "silent": False})
            else:
                out.write_bytes(silent)
                mapping_rows.append({"kind": kind, "dd2_line": line, "source": None, "silent": True})
    result = {"game": "Vanguard EX", "mapping": "same-numbered BTL→FIGHT and COM→COM; no cross-game semantic line table exists",
              "available_source_characters": available, "lines": mapping_rows}
    (target_root / "voice_map.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"sources": available, "mapped": sum(not x["silent"] for x in mapping_rows), "total": len(mapping_rows)}


def main() -> None:
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: stage_vanguard_character.py ID [GENERATED_MAIN.png]")
    character_id = int(sys.argv[1])
    source_folder = next((p for p in CHARACTERS.iterdir() if p.is_dir() and p.name.startswith(f"{character_id:02d} ")), None)
    if source_folder is None:
        raise SystemExit(f"no EX character folder for {character_id:02d}")
    en, jp, key = parse_name(source_folder, character_id)
    if character_id == 5:
        key = "misaki_tokura"
    folder = WORK / "sets" / "fighters" / key
    folder.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) == 3:
        artist = folder / "artist"
        artist.mkdir(parents=True, exist_ok=True)
        raw = Path(sys.argv[2])
        shutil.copy2(raw, artist / "main_source.png")
        image = make_main(raw, folder / "main.png")
    else:
        if not (folder / "main.png").is_file():
            raise SystemExit("no main.png in package; provide generated image path")
        image = Image.open(folder / "main.png").convert("RGBA")
        if image.size != (2048, 2048):
            fitted = ImageOps.contain(image, (2048, 2048), Image.Resampling.LANCZOS)
            canvas = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
            canvas.alpha_composite(fitted, ((2048 - fitted.width) // 2, (2048 - fitted.height) // 2))
            canvas.save(folder / "main.png", "PNG")
            image = canvas
    face_box, head_box, eyes = anchors(image)
    head_boxes = [head_box]
    if character_id == 32:
        # Duo master: use left character as face anchor, clear both heads from body-only layers.
        face_box, head_box, eyes = [655, 130, 900, 430], [645, 0, 925, 500], [770, 305]
        head_boxes = [head_box, [1200, 55, 1485, 570]]
    if character_id == 5 and len(sys.argv) == 2:
        old = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
        face_box = [860, 185, 1190, 485]
        eyes = [1025, 300]
        head_box = [780, 100, 1235, 560]
        head_boxes = [head_box]
    spec = {
        "_comment": "Fresh art from character design reference; swappable Dear Days 2 slot 57 package. EX voice lines map by same-numbered battle/common keys.",
        "name": {"en": en, "jp": jp},
        "cv": {"en": "Vanguard EX voice", "jp": "Vanguard EX voice"},
        "face_box": face_box,
        "head_box": head_box,
        "head_boxes": head_boxes,
        "eyes": eyes,
        "story_scale": 0.92,
        "color": colors(image),
        "layout_from": 1,
        "navigator": True,
        "opponent": {"regulation": "vintage", "cpu": True},
        "recipes": [],
        "voice_dir": "voices/DD2",
        "voice_source": "Vanguard EX",
    }
    (folder / "fighter.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_main_ora(folder / "main_source.ora", image, head_boxes)
    voice = copy_voice_assets(folder, character_id)
    (folder / "README.txt").write_text(
        f"{en} / {jp}\n\nDD2 package directory: sets/fighters/{key}/\nActive custom fighter slot: 57 (one package at a time).\n"
        f"Main: 2048x2048 RGBA, transparent. Face anchor: {eyes[0]}, {eyes[1]}.\n"
        f"Vanguard EX voice sources: {len(voice['sources'])}; mapped non-silent DD2 voice clips: {voice['mapped']}/{voice['total']}.\n"
        "voice_map.json records source-to-DD2 line mapping. Story voices remain in voices/source and are not used by DD2 fighter voice table.\n",
        encoding="utf-8")
    print(f"staged {en}: {folder} | head anchor {eyes} | EX voice lines {voice['mapped']}/{voice['total']}")


if __name__ == "__main__":
    main()
