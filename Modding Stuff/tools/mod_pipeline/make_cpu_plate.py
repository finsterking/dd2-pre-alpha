"""CPU list plate portrait for a fan fighter who is a CPU opponent (Ren, 50). The plate draws sprite 0xB9 + character - 1 of
ui/menu/fightmenu/fightmenu.gtx (exe 0x1401ed652): 0xB9-0xE6 are the 46 retail faces, 0xE7 is another sprite, the list ends at
0xE7, so a higher character draws nothing. This adds a texture page and sprites up to the fighter's number, built from his VS
art in mods/fighters. Both files replace retail ones, so they go in mods/fighters/resources + build_presets.py FIGHTERS_ORDER: an asset
package does not win over a retail path (2026-11-01, the portrait stayed blank). Character 47 would land on 0xE7, so the engine sends him to 0xF1, one past character 56
(since v10.6.57 navpic.c's nav_own_sprite, also for 57 -> 0xF2 and 58 -> 0xF3).

python -E -X utf8 make_cpu_plate.py          then quick_install.py --changed fighters
python -E -X utf8 make_cpu_plate.py --rp     the same files with mod dd2_rp_fighters' faces added, into that mod's resources (engine: 58 -> sprite 0xF3)
python -E -X utf8 make_cpu_plate.py --mod ex_fighters   with dd2_rp_fighters' and ex_fighters' faces, into ex_fighters (engine v10.6.146: 63-99 -> 0xF8-0x11C)

These sprites are also the fan navigators' pictures on Room tables (engine v10.6.56, navpic.c from donor DZ-BT11.1.2, pointed at this
numbering): a fan fighter without a crop gets the donor's navigator picture (references/donor_dzbt11_1_2/data/icons, nav_NN.png, centred on
its anchor), so every fan navigator has one.
"""
from __future__ import annotations

import struct
import subprocess
import sys
import tempfile
import json
import hashlib
from collections import ChainMap
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import atlas  # noqa: E402
import fanchars  # noqa: E402
import make_cpu_art  # noqa: E402
import make_mod  # noqa: E402
import modtool  # noqa: E402

GTX, TPC = "ui/menu/fightmenu/fightmenu.gtx", "ui/menu/fightmenu/fightmenu.tpc"
FIRST_FACE, RETAIL_SPRITES = 0xB9, 232
PAGE = "fightmenuface_fan_8888"
SIZE = (380, 136)
PER_COLUMN = 14       # faces per sheet column; a 15th fan face (61 Reverse Kai, 2026-11-03) starts a second column
SHEET = (4096, 2048)  # ten columns, 140 faces (v10.6.148: fan fighters up to 199; 2048 / five columns for 99, first 1024 / two)


def slot_xy(k):
    if (SIZE[0] + 2) * (k // PER_COLUMN + 1) > SHEET[0]:
        raise SystemExit(f"face {k + 1} does not fit the {SHEET[0]} px plate sheet")
    return 1 + (SIZE[0] + 2) * (k // PER_COLUMN), 1 + (SIZE[1] + 2) * (k % PER_COLUMN)
# character: crop box of ui/vs/vs_char_NN.tpc (x0, y0, x1, y1), the head at the scale of the retail faces
CROPS = {47: (376, 285, 1643, 738), 50: (390, 365, 1657, 818), 57: (420, 130, 1687, 583)}
SPRITE_OVERRIDE = {47: 0xF1, 57: 0xF2}   # 0xB9 + 46 = 0xE7 is taken; custom slot 57 uses engine's fan_plate_sprite_cb remap
CUSTOM_CROP_EYES = (1025, 300)  # reference eyes for the original slot-57 crop above
NAV_ICONS = HERE.parents[1] / "references" / "donor_dzbt11_1_2" / "data" / "icons"
FIGHTER_SETS = HERE.parents[1] / "sets" / "fighters"


def custom_pictures(specs):
    """Use each active custom fighter's reviewed plate, independently of cached VS art.

    Slot 57 is swappable: select by the active key rather than by slot number.
    RP fighters use the same individual PNG path. The drawing stays outside the
    packed game layout, so importing a newer source master cannot silently keep
    an older face or a crop measured against another source.
    """
    out = {}
    for spec in specs:
        key = spec.get("key")
        if not key or Path(key).name != key:
            continue
        image = FIGHTER_SETS / key / "faceplate.png"
        if not image.is_file():
            continue
        config = json.loads((image.parent / "fighter.json").read_text(encoding="utf-8-sig"))
        plate = config.get("faceplate", {})
        if plate.get("source_sha256"):
            master = image.parent / plate["source"]
            if hashlib.sha256(master.read_bytes()).hexdigest() != plate["source_sha256"]:
                raise SystemExit(f"{key}: faceplate source changed; regenerate with make_fighter_faceplates.mjs --apply and review the crop")
        with Image.open(image) as source:
            if source.size != SIZE or source.mode != "RGBA":
                raise SystemExit(f"{image}: expected RGBA {SIZE}, got {source.mode} {source.size}")
            out[int(spec["id"])] = source.copy()
    return out


def crop_for(char: int) -> tuple[int, int, int, int]:
    """Shift slot 57 CPU portrait crop with imported art's eye anchor."""
    custom = next((s for s in json.loads((make_cpu_art.MOD / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"] if s["id"] == char), {})
    if custom.get("plate_crop"):     # the fighter's own crop, in fighter.json
        return tuple(custom["plate_crop"])
    box = CROPS[char]
    if char != 57:
        return box
    spec_path = GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "data" / "characters.json"
    if not spec_path.is_file():
        return box
    specs = json.loads(spec_path.read_text(encoding="utf-8-sig")).get("specs", [])
    spec = next((item for item in specs if item.get("id") == 57), None)
    eyes = spec.get("eyes") if spec else None
    if not eyes or len(eyes) != 2:
        return box
    dx, dy = int(eyes[0]) - CUSTOM_CROP_EYES[0], int(eyes[1]) - CUSTOM_CROP_EYES[1]
    return box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy


def nav_pictures():
    """{character: plate-sized image} from the donor's navigator pictures (136 px high, anchor = the x put on the plate's centre)."""
    out = {}
    for p in json.loads((NAV_ICONS / "icons.json").read_text(encoding="utf-8")).get("navigator_pictures", []):
        im = Image.open(NAV_ICONS / p["image"]).convert("RGBA")
        if im.height != SIZE[1]:
            raise SystemExit(f"{p['image']}: {im.height} px high, a plate is {SIZE[1]}")
        plate = Image.new("RGBA", SIZE, (0, 0, 0, 0))
        left = SIZE[0] // 2 - int(p["anchor"])          # where the picture's left edge lands on the plate
        plate.alpha_composite(im.crop((max(0, -left), 0, min(im.width, SIZE[0] - left), im.height)), (max(0, left), 0))
        out[int(p["character"])] = plate
    return out


def sprite_of(char):
    return SPRITE_OVERRIDE.get(char, FIRST_FACE + char - 1)


def tpc_blobs(data):
    n, hdr, _ = struct.unpack_from("<III", data, 4)
    out = []
    for i in range(n):
        e = 0x10 + 0x8C * i
        off, _, size = struct.unpack_from("<III", data, e + 0x80)
        out.append((data[e:e + 0x80].split(b"\0")[0].decode(), data[hdr + off:hdr + off + size]))
    return out


def add_sprites(g, faces):
    """faces: {sprite index: rect index}. One new GFUV page, sprites up to the highest index, parts cloned from the first face."""
    blocks, gfan = fanchars.gtsf_blocks(g)
    uv = [(o, s) for m, o, s in blocks if m == b"GFUV"]
    page_index = len(uv)
    o, sprites, _ = fanchars.gtsh_parts(g)
    ns, np_, ne = struct.unpack_from("<III", g, o + 12)
    size = struct.unpack_from("<I", g, o + 4)[0]
    rects = b"".join(struct.pack("<4H", *slot_xy(k), *SIZE) for k in range(len(faces)))
    block = b"GFUV" + struct.pack("<I", 52 + len(rects)) + b"3.00" + struct.pack("<I", len(faces)) + PAGE.encode().ljust(0x24, b"\0") + rects
    last = max(faces)
    if last < ns:
        raise SystemExit("those sprites already exist")
    added = last + 1 - ns
    parts_end = 24 + 12 * ns + 52 * np_
    template = g[o + sprites[FIRST_FACE][1]:o + sprites[FIRST_FACE][1] + 52]
    records = bytearray()
    for cnt, off, px, py in sprites:
        records += struct.pack("<IIhh", cnt, off + 12 * added, px, py)
    new_parts = bytearray()
    next_part = parts_end + 12 * added
    for k in range(ns, last + 1):
        if k in faces:
            part = struct.pack("<iIhhHH", page_index, faces[k], -SIZE[0] // 2, -SIZE[1] // 2, *SIZE) + template[16:]
            records += struct.pack("<IIhh", 1, next_part + len(new_parts), sprites[FIRST_FACE][2], 0)
            new_parts += part
        else:
            records += struct.pack("<IIhh", 0, next_part, 0, 0)
    head = g[o:o + 12] + struct.pack("<III", last + 1, np_ + len(new_parts) // 52, ne)
    head = head[:4] + struct.pack("<I", size + 12 * added + len(new_parts)) + head[8:]
    gtsh = bytearray(head + bytes(records) + g[o + 24 + 12 * ns:o + parts_end] + bytes(new_parts) + g[o + parts_end:o + size])
    # A part's colour offset (+0x2c) counts from the part to its 20-byte record among the extras. The record table grew
    # by 12 * added and the new parts went in before the extras, so old parts and extras moved by different amounts:
    # re-point every offset at the record it used (as atlas.Gtsf.append_sprite does). Until 2026-11-07 this was missing:
    # all 58 coloured parts of the sheet read their colours off a record, which drew the CPU Fight tile as a black
    # silhouette (user screenshot).
    def colour_index(part_at):                         # in the old GTSH
        off = struct.unpack_from("<I", g, o + part_at + 0x2C)[0]
        if not off:
            return None
        rel = part_at + off - parts_end
        if rel < 0 or rel % 20 or rel // 20 >= ne:
            raise SystemExit(f"fightmenu.gtx: the part at {part_at:#x} has a colour offset that is not a record")
        return rel // 20
    colours = [colour_index(24 + 12 * ns + 52 * k) for k in range(np_)]
    colours += [colour_index(sprites[FIRST_FACE][1])] * (len(new_parts) // 52)
    new_first = 24 + 12 * (last + 1)
    new_ext = new_first + 52 * len(colours)
    for k, c in enumerate(colours):
        at = new_first + 52 * k
        struct.pack_into("<I", gtsh, at + 0x2C, 0 if c is None else new_ext + 20 * c - at)
    gtsh = bytes(gtsh)
    at = uv[-1][0] + uv[-1][1]
    if at != o:
        raise SystemExit("GTSH does not follow the GFUV blocks")
    out = bytearray(g[:o] + block + gtsh + g[o + size:])
    struct.pack_into("<I", out, 12, gfan + len(block) + len(gtsh) - size)
    struct.pack_into("<I", out, 16, page_index + 1)
    return bytes(out)


RP = make_cpu_art.MOD.parent / "dd2_rp_fighters"
CHAINED = ("dd2_rp_fighters", "ex_fighters")      # make_custom_fighter.CHAIN, in chain order: the last one asked for holds every face


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    target_mod = sys.argv[sys.argv.index("--mod") + 1] if "--mod" in sys.argv else "dd2_rp_fighters" if "--rp" in sys.argv else None
    if target_mod and target_mod not in CHAINED:
        sys.exit(f"--mod is one of {', '.join(CHAINED)}")
    chain = list(CHAINED[:CHAINED.index(target_mod) + 1]) if target_mod else []
    rp = bool(chain)
    out_mod = make_cpu_art.MOD.parent / target_mod if target_mod else None
    crops = dict(CROPS)
    rp_specs = []
    for name in chain:
        specs = json.loads((make_cpu_art.MOD.parent / name / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"]
        rp_specs += specs
        for s in specs:
            crops[s["id"]] = tuple(s["plate_crop"])
            SPRITE_OVERRIDE[s["id"]] = 0xF3 + s["id"] - 58
    fighter_specs = json.loads((make_cpu_art.MOD / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"]
    for s in fighter_specs:            # a fighters-mod fighter past 57 (Reverse Kai 61, 2026-11-07) on navpic.c's sprite 0xF2 + number - 57
        if s["id"] > 57:
            SPRITE_OVERRIDE[s["id"]] = 0xF2 + s["id"] - 57
    custom = custom_pictures([*fighter_specs, *rp_specs])
    modtool.set_home(tempfile.mkdtemp(prefix="cpu_plate_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    files = make_cpu_art.package()
    if chain:                          # later mods first; read lazily (ex_fighters' package is several GB)
        files = ChainMap(*[make_cpu_art.LazyPackage(make_cpu_art.MOD.parent / name) for name in reversed(chain)], files)
        # skinned fighters' art left mods/ex_fighters (build_skins.py): the plate takes their default outfit
        files.maps[:0] = [make_cpu_art.LazyPackage(p.parent) for p in (make_cpu_art.MOD.parent / "skins").glob("lib/*_default/assets.lpkg")]
    gtx, tpc = arc.read(arc.by_path(GTX)), arc.read(arc.by_path(TPC))
    pages = tpc_blobs(tpc)
    if fanchars.new_tpc(pages) != tpc:
        print("note: the rebuilt .tpc differs from the game's in layout only if the sizes below match:", len(fanchars.new_tpc(pages)), len(tpc))
    navs = {c: im for c, im in nav_pictures().items() if c not in crops and c not in custom}
    sheet = Image.new("RGBA", SHEET, (0, 0, 0, 0))     # columns of 14 faces
    faces = {}
    for k, char in enumerate(sorted({*crops, *navs, *custom})):
        if char in custom:
            art = custom[char]
        elif char in navs:
            art = navs[char]
        else:
            box = crops[char] if char in {s["id"] for s in rp_specs} else crop_for(char)
            data = files[tuple(make_mod.path_hash(f"ui/vs/vs_char_{char:02d}.tpc"))][1]
            art = fanchars.tpc_pages(data)[0][1].crop(box).resize(SIZE, Image.LANCZOS)
        sheet.alpha_composite(art, slot_xy(k))
        faces[sprite_of(char)] = k
    new_gtx = add_sprites(gtx, faces)
    new_tpc = fanchars.new_tpc(pages + [(PAGE + ".dds", atlas.dds_rgba(sheet))])
    o, sprites, parts = fanchars.gtsh_parts(new_gtx)
    for s, r in faces.items():
        print(hex(s), sprites[s], parts[s], fanchars.gfuv_rects(new_gtx)[-1][r])
    print("sprites", len(sprites), "retail face still", parts[FIRST_FACE], "last retail", parts[RETAIL_SPRITES - 1][0])
    print("pages", [n for n, _ in tpc_blobs(new_tpc)][-2:], "gfan ok", fanchars.anim_table(new_gtx)[:1] == fanchars.anim_table(gtx)[:1])
    for path, data in ((GTX, new_gtx), (TPC, new_tpc)):
        target = (out_mod if rp else make_cpu_art.MOD) / "resources" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    stale = [k for k in (tuple(make_mod.path_hash(GTX)), tuple(make_mod.path_hash(TPC))) if k in files]
    if stale and not rp:                # an earlier run's copies in the asset package
        for k in stale:
            del files[k]
        print(make_mod.write_assets(make_cpu_art.MOD, [(h1, h2, *v) for (h1, h2), v in files.items()]), "entries")
    preview = HERE.parents[1] / "output" / "faces" / "ren_plate" / "new_faces.png"
    sheet.save(preview)
    print("preview", preview)


if __name__ == "__main__":
    main()
