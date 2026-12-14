"""Import an ORIGINAL fighter (user's own or commissioned art) into mods/fighters, as character 57, the last free slot (47-57).

Input: Modding Stuff/sets/fighters/<key>/fighter.json + main.png (full body on a transparent background, square, 2048 or more).
Optional: <page name>.png in the same folder replaces a whole art page, drawn on the blank templates of output/faces/fighter_art_templates
(story expressions, cut-in parts); a page without one is filled from main.png, so its expressions do not change.

Layouts (sprite boxes, animations) are the retail fighter "layout_from" (default Yuki, 1), and the engine's list line "57 L" takes that
fighter's cut-in scales. No game art is copied, only those layout files. Voices are silent wavs (the game plays a voice key for every
fighter). Only adds to the tables in mods/fighters/resources; re-running replaces the art and leaves the table rows alone.
fighter.json "number" and "mod" put a fighter elsewhere: a chained mod (CHAIN: "dd2_rp_fighters" 58-62, "ex_fighters" 63-99) keeps its art and
tables in mods/<mod>, whose tables are the mod before it in the chain plus its fighters, remade on every run; build_rp_fighters.py /
build_ex_fighters.py run every step. "number" without "mod" = the
fighters mod on that number (Reverse Kai 61, 2026-11-07): the numbers before it that the fighters mod does not have get empty rows.
update_fighters.py would drop this fighter: re-run this after it. Then make_cpu_plate.py and add_cpu_deck for a CPU opponent, then
quick_install.py --changed shared fighters. The game must be closed.

python -E -X utf8 make_custom_fighter.py KEY
"""
from __future__ import annotations

import io
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import atlas  # noqa: E402
import comp  # noqa: E402
import fanchars  # noqa: E402
import make_cpu_art  # noqa: E402
import make_fighter_art_templates as templates  # noqa: E402
import make_mod  # noqa: E402
import slice_fighter_pages as slice_pages  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
import voice_level  # noqa: E402

MOD = GAME / "Modding Stuff" / "source" / "mods" / "fighters"
RES = MOD / "resources"
NUMBER = 57
RP_MOD = "dd2_rp_fighters"
# chained fighter mods: each one's tables start as the mod before it (v10.6.146: ex_fighters, Vanguard EX / ZERO art from source_art.py)
CHAIN = {RP_MOD: ("fighters", "DD2_Rp fighters", 51), "ex_fighters": (RP_MOD, "Vanguard EX + ZERO fighters", 52)}
# sound groups the game always loads (0x1400775c0); 115 and 105 first, as fanchars.py, then the small ones (20 rows each):
# a fighter needs 167 rows and a group holds at most fanchars.GROUP_MAX (2026-11-03: 105 and 115 were full after Matt)
ALWAYS_LOADED = (*fanchars.TAIL_GROUPS, 113, 110, 107, 103, 100, 97, 94, 91, 88, 85)
EXTRA_GROUPS = range(116, 128)     # engine v10.6.148 voicegroups.c also keeps these loaded; added here when the ones above are full


def fan_number(n):
    """Fighter numbers the engine takes (v10.6.148): 47-99 and 110-199; 100-109 and 200+ are story characters."""
    return 47 <= n <= 99 or 110 <= n <= 199
LARGE = 0.2                        # a box this share of the page's largest box holds art; smaller ones (face overlays) stay clear
KINDS = {"adv": "ui/adv/ch/{0:02d}/ch_{0:02d}_pk.cmp", "status": "ui/character/status_face/{0:02d}/ch_{0:02d}_pk.cmp",
         "cface": "ui/character/cutin_face/{0:02d}/ch_{0:02d}_pk.cmp", "cchara": "ui/character/cutin_chara/{0:02d}/chara_{0:02d}_pk.cmp"}


def fit(image, w, h):
    """Whole image inside w x h, centred, transparent around it."""
    s = min(w / image.width, h / image.height)
    t = image.resize((max(1, round(image.width * s)), max(1, round(image.height * s))), Image.LANCZOS)
    box = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    box.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return box


def paint(w, h, rects, art, every):
    page = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    usable = [r for r in rects if r[2] > 0 and r[3] > 0]
    biggest = max((r[2] * r[3] for r in usable), default=1)
    for x, y, rw, rh in usable:
        if every or rw * rh >= biggest * LARGE:
            page.alpha_composite(fit(art, rw, rh), (x, y))
    return page


def acce_tile(main, spec, face):
    """The tile the opponent panel and deck list draw: head and shoulders in the top 300 rows, as retail, whose eyes sit near (256, 143), about 50 apart.
    The panel's label and difficulty bar lie over this image, so a close-up hides behind them."""
    centres = spec.get("eye_centers")
    if not centres:
        return fit(face, 512, 512)
    (ax, ay), (bx, by) = centres
    scale = 50 / ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
    big = main.resize((round(main.width * scale), round(main.height * scale)), Image.LANCZOS)
    x, y = round(256 - (ax + bx) / 2 * scale), round(143 - (ay + by) / 2 * scale)
    tile = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    tile.paste(big.crop((-x, -y, 512 - x, 300 - y)), (0, 0))
    fade = spec.get("acce_fade_x")     # [from, to]: an arm reaching past retail's right edge (about 418) fades out, or it spills over the Deck Menu's box
    if fade:
        alpha = tile.getchannel("A")
        px = alpha.load()
        for yy in range(tile.height):
            for xx in range(fade[0], tile.width):
                px[xx, yy] = 0 if xx >= fade[1] else px[xx, yy] * (fade[1] - xx) // (fade[1] - fade[0])
        tile.putalpha(alpha)
    return tile


def chr_tag():
    """CHR<number> as the game spells it when it looks a face animation up: "ANID_FIGHT_STATUS_FACE_CHR%02d_..." (exe 0x14006c1d0),
    so CHR129 for fighters 100+. 2026-11-13: keeping the layout's CHRnn for them (the fix for the ui_chunk_load crash) left the
    names unfindable and every 100+ fighter with the same page names: Jaime 129's fight face was blank / drawn for the opponent."""
    return f"CHR{NUMBER:02d}"


def renamed(name, layout):
    """A page name of the layout as this fighter's."""
    return name.replace(f"CHR{layout:02d}", chr_tag()).replace(f"ch_{layout:03d}", f"ch_{NUMBER:03d}").replace(f"CHA_{layout:03d}", f"CHA_{NUMBER:03d}")


def renamed_lcal(block, layout):
    """An LCAL name block (magic, size, "0.01", count, count + 1 ints: 0 then each name's offset, the names) with its names
    renamed: offsets and size rebuilt, since CHR129 is a byte longer than CHR01."""
    count = struct.unpack_from("<I", block, 12)[0]
    pool_at = 16 + 4 * (count + 1)
    first, *offsets = struct.unpack_from(f"<{count + 1}I", block, 16)
    pool, place = bytearray(b"\0"), {pool_at: pool_at}
    for off in offsets:
        if off not in place:
            place[off] = pool_at + len(pool)
            pool += renamed(block[off:block.index(b"\0", off)].decode(), layout).encode() + b"\0"
    out = block[:4] + bytes(4) + block[8:16] + struct.pack(f"<{count + 1}I", first, *(place[o] for o in offsets)) + bytes(pool)
    out += bytes(-len(out) % 4)
    return out[:4] + struct.pack("<I", len(out)) + out[8:]


def renamed_gtx(gtx, layout):
    """The layout's sheet with this fighter's names. Same length (fighters below 100): replaced in place, as always. Longer:
    the page names sit in fixed 0x24 fields (GFUV) and the animation / part names in the LCAL blocks after GFAN and GTMA, which
    are rebuilt; the blocks are walked by their sizes, so nothing else points past them (a blind replace moved the packed names
    under stale offsets: crash in the fight's ui_chunk_load 0x1403c6600, 2026-11-13)."""
    for a, b in ((f"ch_{layout:03d}", f"ch_{NUMBER:03d}"), (f"CHA_{layout:03d}", f"CHA_{NUMBER:03d}")):
        assert len(a) == len(b), (a, b)
        gtx = gtx.replace(a.encode(), b.encode())
    old = f"CHR{layout:02d}"
    if len(chr_tag()) == len(old):
        return gtx.replace(old.encode(), chr_tag().encode())
    blocks, o = fanchars.gtsf_blocks(gtx)
    g = bytearray(gtx[:o])
    for magic, at, _ in blocks:
        if magic == b"GFUV":
            name = renamed(bytes(g[at + 16:at + 16 + 0x24]).split(b"\0")[0].decode(), layout).encode()
            assert len(name) < 0x24, name
            g[at + 16:at + 16 + 0x24] = name.ljust(0x24, b"\0")
    while o < len(gtx):
        size = struct.unpack_from("<I", gtx, o + 4)[0]
        assert size and o + size <= len(gtx), (o, size)
        g += renamed_lcal(gtx[o:o + size], layout) if gtx[o:o + 4] == b"LCAL" else gtx[o:o + size]
        o += size
    assert old.encode() not in g, "a CHR name outside the page fields and LCAL blocks"
    return bytes(g)


def art_files(arc, folder, spec, main, face):
    layout = spec.get("layout_from", 1)
    p = fanchars.paths(NUMBER)
    out = {}
    for kind, pat in KINDS.items():
        d = arc.read(arc.by_path(pat.format(layout)))
        m = {n: d[a:a + s] for n, a, s in comp.directory(d)}
        gtx = next(v for k, v in m.items() if k.endswith(".gtx"))
        if kind == "adv" and spec.get("story_wide"):        # the page in the set was cut for this sheet (slice_art_src.py)
            gtx = slice_pages.wide_story_gtx(gtx)
        if kind == "status" and spec.get("status_wide"):    # the same for the fight face (slice_fighter_pages.WIDE_STATUS)
            gtx = slice_pages.wide_status_gtx(gtx, spec.get("status_slots"))
        tpc = next(v for k, v in m.items() if k.endswith(".tpc"))
        rects = fanchars.gfuv_rects(gtx)
        blocks, _ = fanchars.gtsf_blocks(gtx)
        names = [gtx[o + 16:o + 52].split(b"\0")[0].decode() for mg, o, s in blocks if mg == b"GFUV"]
        sizes = {n: (w, h) for n, w, h, _ in templates.page_sizes(tpc)}
        pages = []
        for name, r in zip(names, rects):
            w, h = sizes[name]
            new_name = renamed(name, layout)
            own = folder / f"{new_name.replace(f'ch_{NUMBER:03d}', 'ch_057').replace(chr_tag(), 'CHR57')}.png"   # slice_art_src names pages 57
            if own.exists():
                image = Image.open(own).convert("RGBA")
                if image.size != (w, h):
                    raise SystemExit(f"{own.name} is {image.size}, the page is {(w, h)}")
            else:
                source = main if kind in ("adv", "cchara") else face
                image = paint(w, h, r, source, kind == "status")
            pages.append((new_name + ".dds", atlas.dds_rgba(image)))
        path, gtx_path, tpc_path = p[kind]
        out[path] = fanchars.new_bundle([(gtx_path, renamed_gtx(gtx, layout)), (tpc_path, fanchars.new_tpc(pages))])
    square = lambda size, art: fit(art, size, size)
    # retail heads start near y=226 here (VS screen and CPU plate; the opponent panel draws chr_acce, see acce_tile)
    vs_art = Image.new("RGBA", main.size, (0, 0, 0, 0))
    vs_art.alpha_composite(main.crop((0, 0, main.width, main.height - spec.get("vs_shift_y", 0))), (0, spec.get("vs_shift_y", 0)))
    framed = folder / "art_src" / "vs.png"          # ex_action_pose.py: EX's bust framed like retail VS pictures (2048 square)
    if (folder / "art_src" / "vs_author.png").exists():   # the author's package art (Aine's VS pictures, DZ-BT12.1.4) wins
        framed = folder / "art_src" / "vs_author.png"
    vs_art = Image.open(framed).convert("RGBA") if framed.exists() else square(2048, vs_art)
    out[p["vs"]] = fanchars.new_tpc([(f"vs_char_{NUMBER:02d}.dds", atlas.dds_rgba(vs_art))])
    out[p["acce"]] = fanchars.new_tpc([(f"chr_acce_{NUMBER:02d}.dds", atlas.dds_rgba(acce_tile(main, spec, face)))])
    picture = f"ui/supply/chr_picture/chara/chr_picture_chr{NUMBER:03d}.tpc"
    portrait = folder / "art_src" / "portrait.png"
    chibi = folder / "art_src" / "chibi.png"
    wide = Image.open(portrait).convert("RGBA") if portrait.exists() else main
    out[picture] = fanchars.new_tpc([(f"chr_picture_chr{NUMBER:03d}.dds", atlas.dds_rgba(fit(wide, 2048, 1024)))])
    mini = io.BytesIO()
    square(512, Image.open(chibi).convert("RGBA") if chibi.exists() else main).save(mini, "TGA")
    out[f"ui/supply/chara_mini/chara/chara_mini_{NUMBER:03d}.tpc"] = mini.getvalue()
    out[f"ui/adv/introduce/chara/intro_char_{NUMBER:03d}.tpc"] = fanchars.new_tpc([(f"intro_char_{NUMBER:03d}.dds", atlas.dds_rgba(square(1024, main)))])
    out[f"ui/adv/introduce/chara_up/intro_char_up_{NUMBER:03d}.tpc"] = fanchars.new_tpc([(f"intro_char_up_{NUMBER:03d}.dds", atlas.dds_rgba(square(2048, main)))])
    return out


def silent_wav():
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(3)
        w.setframerate(48000)
        w.writeframes(bytes(3 * 2400))
    return b.getvalue()


def voice_files(folder, spec):
    """Use staged DD2-name WAVs when provided; otherwise emit tested silent placeholders."""
    voice_dir_name = spec.get("voice_dir")
    voice_dir = folder / voice_dir_name if voice_dir_name else None
    if voice_dir and voice_dir.is_dir():
        out = {}
        for kind, subfolder, count in (("FIGHT", f"vo_{NUMBER:03d}_fight", spec.get("fight_lines", fanchars.FIGHT_LINES)),
                                       ("COM", "common", fanchars.COM_LINES)):
            for line in range(1, count + 1):
                filename = f"VO_{NUMBER:03d}_{kind}_{line:03d}.wav"
                source = voice_dir / filename
                if not source.is_file():           # staged for another number (an old slot-57 package): same line, any number
                    source = next(iter(sorted(voice_dir.glob(f"VO_???_{kind}_{line:03d}.wav"))), source)
                out[f"sound/vo/{subfolder}/{filename}"] = source.read_bytes() if source.is_file() else silent_wav()
        out, g = voice_level.level(out)
        print(f"voices at the game's loudness: {g:+.1f} dB")
        return out
    wav = silent_wav()
    out = {f"sound/vo/vo_{NUMBER:03d}_fight/VO_{NUMBER:03d}_FIGHT_{k:03d}.wav": wav for k in range(1, fanchars.FIGHT_LINES + 1)}
    out.update({f"sound/vo/common/VO_{NUMBER:03d}_COM_{k:03d}.wav": wav for k in range(1, fanchars.COM_LINES + 1)})
    return out


def update_voice_lipsync(folder, spec):
    """Keep DD2 mouth timing aligned with any real EX WAVs staged in the fighter set."""
    voice_dir_name = spec.get("voice_dir")
    voice_dir = folder / voice_dir_name if voice_dir_name else None
    if not voice_dir or not voice_dir.is_dir():
        return
    path = RES / fanchars.FIGHT_VOICE
    voice = tbb.Tbb(path.read_bytes())
    while len(voice.sections) < NUMBER:
        voice.sections.append(tbb.Tbl(80, [bytes(80)] * fanchars.FIGHT_LINES))
    rows = voice.sections[NUMBER - 1].rows
    lines = spec.get("fight_lines", fanchars.FIGHT_LINES)        # + unit ride lines 148+ (unit_ride_lines.py)
    while len(rows) < lines:
        rows.append(bytes(80))
    # the mouths follow the lines as the game plays them: lowered like voice_files does (lipsync_row reads absolute dB)
    k = 10 ** (voice_level.gain_db(p.read_bytes() for p in voice_dir.glob("VO_*.wav")) / 20)
    for line in range(1, lines + 1):
        source = voice_dir / f"VO_{NUMBER:03d}_FIGHT_{line:03d}.wav"
        if not source.is_file():
            source = next(iter(sorted(voice_dir.glob(f"VO_???_FIGHT_{line:03d}.wav"))), source)
        if source.is_file():
            try:
                samples, rate = fanchars.wav_pcm(source.read_bytes())
                rows[line - 1] = fanchars.lipsync_row(samples * k, rate)
            except (ValueError, TypeError, struct.error):
                rows[line - 1] = bytes(80)
        else:
            rows[line - 1] = bytes(80)
    path.write_bytes(voice.build())


def add_tables(spec):
    def load(p):
        return tbb.Tbb((RES / p).read_bytes())

    note = load(fanchars.FIGHTERS_NOTE)
    ids = [struct.unpack("<I", r)[0] for r in note.sections[0].rows]
    if NUMBER in ids:
        print("tables already hold", NUMBER)
        return
    backup = WORK / "output" / "backups" / f"before_custom_fighter_{time.strftime('%Y%m%d_%H%M%S')}"
    for p in (fanchars.SND, fanchars.FIGHT_VOICE, fanchars.FIGHTERS_NOTE, fanchars.ACHIEVEMENT, fanchars.CHARA_COLOR, *fanchars.COMMON_MBB.values()):
        (backup / p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(RES / p, backup / p)
    # The Fighter accessory reads the standard rows 0..N-1 by character, so a number past a gap gets empty rows before it (Reverse Kai 61
    # in the fighters mod, 2026-11-07: 58-60 are dd2_rp_fighters'). An empty row has no decks and no unlock, so the game shows nothing for
    # it; a later fighter on that number (the rp build, on a copy of these tables) keeps the row and adds everything else.
    ach = load(fanchars.ACHIEVEMENT)
    rows = ach.sections[1].rows
    std = 0
    while std < len(rows) and struct.unpack_from("<2H", rows[std]) == (std + 1, 1):
        std += 1
    if std < 46:
        raise SystemExit(f"achievement rows are not characters 1-46 (standard rows end at {std})")
    for k in range(std + 1, NUMBER + 1):
        rows.insert(k - 1, struct.pack("<12H", k, 1, *[0] * 10))
    (RES / fanchars.ACHIEVEMENT).write_bytes(ach.build())

    def in_order(table_rows, row):           # fan numbers (47-199) in number order: the lists only hold the fighters there are
        at = next((k for k, r in enumerate(table_rows) if NUMBER < struct.unpack_from("<I", r)[0] and fan_number(struct.unpack_from("<I", r)[0])),
                  len(table_rows))
        table_rows.insert(at, row)
    in_order(note.sections[0].rows, struct.pack("<I", NUMBER))
    (RES / fanchars.FIGHTERS_NOTE).write_bytes(note.build())
    color = load(fanchars.CHARA_COLOR)
    in_order(color.sections[0].rows, struct.pack("<II7I", NUMBER, 0, *[int(v, 16) for v in spec["color"]]))
    (RES / fanchars.CHARA_COLOR).write_bytes(color.build())
    voice = load(fanchars.FIGHT_VOICE)        # one section per character, by number: empty ones fill a gap
    while len(voice.sections) < NUMBER:
        voice.sections.append(tbb.Tbl(80, [bytes(80)] * fanchars.FIGHT_LINES))
    voice.sections[NUMBER - 1] = tbb.Tbl(80, [bytes(80)] * spec.get("fight_lines", fanchars.FIGHT_LINES))
    (RES / fanchars.FIGHT_VOICE).write_bytes(voice.build())
    for lang, p in fanchars.COMMON_MBB.items():
        m = load(p)
        m.sections[1].set(NUMBER, spec["name"].get(lang) or spec["name"]["en"])
        m.sections[8].set(NUMBER, spec["cv"].get(lang) or spec["cv"]["en"])
        (RES / p).write_bytes(m.build())
    snd = load(fanchars.SND)
    append_sound_rows(snd, fanchars.sound_rows(spec))
    (RES / fanchars.SND).write_bytes(snd.build())
    print("tables updated; backup", backup)


def append_sound_rows(snd, new):
    """Sound rows into an always-loaded voice group with room (that group's rows end the list)."""
    groups, sounds = snd.sections[1], snd.sections[2]
    keys = {r[:4] for r in sounds.rows}
    if any(r[:4] in keys for r in new):
        raise SystemExit("sound keys already used")
    if not any(struct.unpack("<III", groups.rows[g])[2] == 2 and struct.unpack("<III", groups.rows[g])[0] + len(new) <= fanchars.GROUP_MAX
               for g in (*ALWAYS_LOADED, *[e for e in EXTRA_GROUPS if e < len(groups.rows)])):
        if len(groups.rows) not in EXTRA_GROUPS:
            raise SystemExit("no room in the always-loaded voice groups, and groups 116-127 are all used")
        groups.rows.append(struct.pack("<III", 0, len(sounds.rows), 2))       # a new voice group the engine loads (v10.6.148)
        print("new always-loaded voice group", len(groups.rows) - 1)
    for g in (*ALWAYS_LOADED, *[e for e in EXTRA_GROUPS if e < len(groups.rows)]):
        count, start, kind = struct.unpack("<III", groups.rows[g])
        if kind != 2 or count + len(new) > fanchars.GROUP_MAX:
            continue
        if start + count != len(sounds.rows):         # the group must end the list: its rows move to the end, same keys
            moved = sounds.rows[start:start + count]
            start = len(sounds.rows)
            sounds.rows.extend(moved)
        sounds.rows.extend(new)
        groups.rows[g] = struct.pack("<III", count + len(new), start, kind)
        print("sound rows in always-loaded group", g)
        break
    else:
        raise SystemExit("no room in the always-loaded voice groups")


OTHERS = WORK / "sets" / "fighters" / "_ace_others"     # build_ex_fighters.ace_voices: unit ride lines of fighters built elsewhere


def other_fighters_lines(files):
    """Unit ride lines 148+ of fan fighters this mod does not build (the fighters mod's 47-50 / 57 / 61): their files go in this
    mod's package, their sound and lip-sync rows in its tables (copies of the chain's, which hold each fighter's own rows).
    ex_fighters only: the top of the chain, so no chained mod copies them a second time."""
    if MOD.name != "ex_fighters" or not (OTHERS / "ace_others.json").exists():
        return
    snd, voice = tbb.Tbb((RES / fanchars.SND).read_bytes()), tbb.Tbb((RES / fanchars.FIGHT_VOICE).read_bytes())
    for n, entry in json.loads((OTHERS / "ace_others.json").read_text(encoding="utf-8")).items():
        n, lines = int(n), entry["lines"]
        wavs = {f"sound/vo/vo_{n:03d}_fight/VO_{n:03d}_FIGHT_{line:03d}.wav": (OTHERS / str(n) / f"VO_000_FIGHT_{line:03d}.wav").read_bytes()
                for line in lines}
        wavs, g = voice_level.level(wavs)
        for path, data in wavs.items():
            files.add(*make_mod.path_hash(path.lower()), data)
        line1 = fanchars.sound_ids(n)[0]
        bank = 16                         # fan fighters' bank (engine fight keys); retail rows in banks 1-4 reuse these numbers
        if not any(struct.unpack_from("<H", r)[0] == line1 and r[3] == bank for r in snd.sections[2].rows):
            raise SystemExit(f"fighter {n}: no bank-16 sound row for its line 1 in this mod's tables")
        append_sound_rows(snd, [struct.pack("<HBB", line1 + line - 1, 0, bank) +
                                f"vo_{n:03d}_fight/VO_{n:03d}_FIGHT_{line:03d}.wav".encode("ascii").ljust(64, b"\0") +
                                bytes([100, 0, 0, 0, 0, 0, 0, 0]) for line in lines])
        rows = voice.sections[n - 1].rows
        while len(rows) < max(lines):
            rows.append(bytes(80))
        for path, data in wavs.items():
            samples, rate = fanchars.wav_pcm(data)
            rows[int(path[-7:-4]) - 1] = fanchars.lipsync_row(samples, rate)
        print("fighter", n, len(lines), "unit ride lines carried by this mod", f"({g:+.1f} dB)")
    (RES / fanchars.SND).write_bytes(snd.build())
    (RES / fanchars.FIGHT_VOICE).write_bytes(voice.build())


def engine_list(spec, rp_specs=None):
    if MOD.name in CHAIN:              # the engine reads this file only while the mod is on in set_mods.json
        rp_specs = rp_specs or [spec]
        (MOD / "fanchars.txt").write_text("".join(f"{s['id']} {s.get('layout_from', 1)}\n" for s in rp_specs), encoding="ascii", newline="\n")
        (MOD / "data").mkdir(exist_ok=True)
        (MOD / "data" / "characters.json").write_text(json.dumps({"specs": rp_specs}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    path = GAME / fanchars.ENGINE_LIST_NAME
    lines = [ln for ln in path.read_text(encoding="ascii").splitlines() if not ln.startswith(f"{NUMBER} ")]
    lines.append(f"{NUMBER} {spec.get('layout_from', 1)}")
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    data = MOD / "data" / "characters.json"
    cur = json.loads(data.read_text(encoding="utf-8-sig"))
    cur["specs"] = [s for s in cur["specs"] if s["id"] != NUMBER] + [spec]
    data.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def start_rp_mod():
    """A chained mod (CHAIN): its resources start as the tables of the mod before it, so they are always those plus its fighters."""
    import build_presets as bp
    base, title, priority = CHAIN[MOD.name]
    info = json.loads((GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "mod.json").read_text(encoding="utf-8-sig"))
    for logical in bp.FIGHTERS_ORDER:
        target = RES / logical
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(GAME / "Modding Stuff" / "source" / "mods" / base / "resources" / logical, target)
    old = MOD / "mod.json"
    version = json.loads(old.read_text(encoding="utf-8-sig"))["version"] if old.exists() else "0.1.0"
    mod = {k: info[k] for k in ("schema", "overlay_mode", "target_exe_sha256", "asset_root", "roles")}
    requires = ["shared", base] + ([] if base == "fighters" else CHAIN_REQUIRES(base))
    mod.update({"id": MOD.name, "name": title, "version": version, "enabled": True, "priority": priority, "requires": requires,
                "content_counts": {"cards": 0, "abilities": 0, "packs": 0, "fighters": 1}, "cpu_opponents": True,
                "resource_overrides": {p: f"resources/{p}" for p in bp.FIGHTERS_ORDER}})
    old.write_bytes((json.dumps(mod, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))


def CHAIN_REQUIRES(mod):
    """Every mod a chained mod's tables stand on, nearest first."""
    out = []
    while mod in CHAIN:
        out.append(CHAIN[mod][0])
        mod = CHAIN[mod][0]
    return out


def main():
    """KEY [KEY ...]: several keys only for a chained mod (CHAIN), in number order (its tables, package and list hold them all)."""
    global NUMBER, MOD, RES
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    keys = sys.argv[1:]
    specs = [json.loads((WORK / "sets" / "fighters" / k / "fighter.json").read_text(encoding="utf-8")) for k in keys]
    if len(keys) > 1 and (any(s.get("mod") not in CHAIN for s in specs) or len({s.get("mod") for s in specs}) > 1):
        sys.exit(f"several fighters at once only for one chained mod ({', '.join(CHAIN)})")
    if any(not fan_number(s.get("number", NUMBER)) for s in specs):
        sys.exit("fighter numbers are 47-99 and 110-199 (engine v10.6.148; 100-109 and 200+ are story characters)")
    if [s.get("number", NUMBER) for s in specs] != sorted(s.get("number", NUMBER) for s in specs):
        sys.exit("give the fighters in number order (each one's navigator row follows the previous)")
    modtool.set_home(tempfile.mkdtemp(prefix="custom_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    files, done = None, []
    for key, spec in zip(keys, specs):
        folder = WORK / "sets" / "fighters" / key
        NUMBER = spec.get("number", 57)
        if spec.get("mod") and files is None:
            MOD = GAME / "Modding Stuff" / "source" / "mods" / spec["mod"]
            RES = MOD / "resources"
            RES.mkdir(parents=True, exist_ok=True)
            start_rp_mod()
        if files is None:              # the mod's own package holds only its own fighters; a chained mod's is written as it goes
            files = make_mod.AssetStream(MOD) if spec.get("mod") else make_cpu_art.package()
        spec.update({"id": NUMBER, "key": key, "source": "custom", "voice_bank": 16})
        main_art = Image.open(folder / "main.png").convert("RGBA")
        face = main_art.crop(tuple(spec["face_box"]))
        new = {**art_files(arc, folder, spec, main_art, face), **voice_files(folder, spec)}
        for path, data in new.items():
            rel = path.lower()
            if isinstance(files, make_mod.AssetStream):
                files.add(*make_mod.path_hash(rel), data)
            else:
                files[tuple(make_mod.path_hash(rel))] = (rel, data)
        print(key, len(new), "new files,", sum(len(d) for d in new.values()) // 1000000, "MB")
        del new
        add_tables(spec)
        update_voice_lipsync(folder, spec)
        done.append(spec)
        print("character", NUMBER, spec["name"]["en"])
    if isinstance(files, make_mod.AssetStream):
        other_fighters_lines(files)
        print(files.close(), "asset entries")
    else:
        print(make_mod.write_assets(MOD, [(h1, h2, *v) for (h1, h2), v in files.items()]), "asset entries")
    if MOD.name in CHAIN:
        info = json.loads((MOD / "mod.json").read_text(encoding="utf-8-sig"))
        info["content_counts"]["fighters"] = len(done)
        (MOD / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    engine_list(done[-1], done)


if __name__ == "__main__":
    main()
