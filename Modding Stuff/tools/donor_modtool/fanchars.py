"""Fan characters: fighters / navigators ported from Cardfight!! Vanguard Dear Days 1 into Dear Days 2, and custom
fighters made with the kit (fankit.py, chars/kit/README.md: painted layers + recorded lines).

usage (from modding/):
  python -E fanchars.py build [chars/chrono.json ...] [--dry-run] [--preview]
  python -E fanchars.py remove [--dry-run]
  python -E fanchars.py status
  python -E fanchars.py export <dir>      convert once, for the friend package (chars.bin + chars.json):
                                          export_updates() installs that without Dear Days 1

Needs the user's own Dear Days 1 install (art and voices are converted from it, like import-dd1) and the
engine DLL v9.7+ (vgdd2_engine.c, "fan characters"): without it the new character's story portrait, voice
lines and cut-in sizes do not work. Specs: chars/*.json (one per character, see chars/chrono.json).
Custom fighters ("source": "custom", "kit": folder) need no Dear Days 1 but engine v10.6.21+: build / remove
also write vgdd2_fanchars.txt next to VGDD2.exe, the engine's list of them (number + whose layout they use).
"voice_dd2": N0 instead of a DD1 voice folder copies DD2 character N0's own lines (fight + menu, lip-sync rows):
Yu-yu / Tohya in their Dear Days 1 outfits keep their DD2 voices. Fighters past the engine's built-in 47-54 go
in that list with their own layout values (engine v10.6.23+).

What a character is in DD2 (reverse-engineered 2026-10-26, details in the memory note vgdd2-characters):
  * character number N (DD2 1-46; 47-57 are slots the exe reserved: the voice tables have 58 entries).
    Story NPC portraits already use ui/adv/ch/47-62, so a fan character's story/navigator portrait lives
    under ui/adv/chf/NN/ and the engine redirects CommonCharaRes (exe 0x14006c560, kind 0) there.
  * art = one COMP bundle per kind: adv portrait (ch_0NN.gtx + ch_NN.tpc), fight HUD face (status_face),
    cut-in face (cutin_face), cut-in body (cutin_chara); plus ui/vs/vs_char_NN.tpc and
    ui/supply/chr_acce/chara/chr_acce_NN.tpc. DD2 converted DD1 art byte-for-byte (TGA -> DDS, same rects)
    and only added an LCAL name block after each GFAN animation block. DD1 never had a fight HUD face for
    characters 26-36: it is composed here from the cut-in face on DD2's shared 31-sprite template.
  * voices = plain wav under sound/vo/ listed in table/common/sound/snddata_win.tbb (sec 2 rows: u16 id,
    u8 0, u8 bank, name[64], 8 bytes) and played by key bank<<24 | id. Groups (sec 1: count, first row,
    kind) must be loaded; group 115 is loaded at startup (exe 0x1400775c0), so the character's rows are
    appended after it and group 115 grows over them. The engine maps character N's fight/menu lines to
    its keys. Lines: DD2 147 fight + 20 menu; DD1 151 BTL + 19 COM, mapped by audio match (vomap below).
  * lip-sync: table/fight/fight_voice/fight_voice.tbb section N-1, one 80-byte row per fight line
    (loudness per 0.2 s; missing section -> section 0).
  * text: common.mbb sec 1 (names) and sec 8 (voice actors), index N, all 4 languages.
  * navigator list: fighters_note.tbb row i pairs with achievement.tbb sec 1 row i (unlock conditions);
    row 46 was empty and achievement row 46 (vintage Yuki) has no conditions.
  * CPU opponent: achievement.tbb sec 1 row (N, regulation 1/2, conditions, 4 recipe ids), appended;
    deck_recipe_standard.tbb row (18 u16) + deck section (u32 count<<16 | card id).
  * colours: chara_color.tbb row (u32 N, 0, 7 colours).
"""
import argparse
import hashlib
import io
import json
import mmap
import os
import struct
import sys

try:
    import numpy as np      # only for converting from Dear Days 1 (build / export); the installer has no numpy
except ImportError:
    np = None

import modtool
import comp
import tbb
import atlas
from lpkg import Archive

HERE = os.path.dirname(os.path.abspath(__file__))
CHAR_DIR = os.path.join(HERE, 'chars')
PREVIEW = os.path.join(HERE, 'preview', 'chars')

SND = 'table/common/sound/snddata_win.tbb'
FIGHT_VOICE = 'table/fight/fight_voice/fight_voice.tbb'
COMMON_MBB = {'jp': 'table/common/common.mbb', 'en': 'language/en/table/common/common.mbb',
              'zh-hans': 'language/zhch/table/common/common.mbb', 'zh-hant': 'language/zhtw/table/common/common.mbb'}
FIGHTERS_NOTE = 'table/menu/fighters_note/fighters_note.tbb'
ACHIEVEMENT = 'table/achievement/achievement.tbb'
RECIPES = {'standard': 'table/common/deck_recipe/deck_recipe_standard.tbb',
           'vintage': 'table/common/deck_recipe/deck_recipe_vintage.tbb'}
CHARA_COLOR = 'table/common/chara_color/chara_color.tbb'
TABLES = [SND, FIGHT_VOICE, FIGHTERS_NOTE, ACHIEVEMENT, CHARA_COLOR] + list(RECIPES.values()) + list(COMMON_MBB.values())

ALWAYS_LOADED_GROUP = 115       # snddata sec 1 row loaded by exe 0x1400775c0 (key 0x2000073), last row
TAIL_GROUPS = (115, 105)        # always-loaded groups (0x1400775c0) whose few rows can sit at the end of the list
GROUP_MAX = 1024                # rows per loaded group (exe 0x1403bdc40)
NAVIGATOR_ROW = 46              # fighters_note row that was empty
FIGHT_LINES, COM_LINES = 147, 20
ENGINE_LIST_NAME = 'vgdd2_fanchars.txt'      # next to VGDD2.exe; engine v10.6.21 reads it
KIT_TEMPLATE = 46                           # fankit.TEMPLATE: the DD2 fighter whose canvas custom art uses
ENGINE_BUILTIN = range(47, 55)              # numbers compiled into the engine's g_fan_chars (v9.8)


def is_custom(spec):
    return spec.get('source') == 'custom'


def origin(spec):
    if is_custom(spec):
        return 'custom art'
    return f'DD1 #{spec["dd1"]["chara"]}' + (f' art, DD2 #{spec["voice_dd2"]} voice' if spec.get('voice_dd2') else '')


def engine_layout_values(spec):
    """The 11 numbers of an engine fan entry (v10.6.23 list line): scales 240 / 4d0 / 6f0, offsets 360 / 580 /
    af10 A / af10 B."""
    lay = spec['layout']
    vals = [lay['scale_b240'], lay['scale_b4d0'], lay['scale_b6f0']]
    for k in ('offset_b360', 'offset_b580', 'offset_af10_a', 'offset_af10_b'):
        vals += lay[k]
    return ' '.join(f'{v:g}' for v in vals)


def engine_list_text(specs):
    """vgdd2_fanchars.txt: one "N L" line per custom fighter (engine v10.6.21: N laid out like DD2 character L,
    whose canvas the art was painted on)."""
    rows = []
    for s in sorted(specs, key=lambda s: s['id']):
        if is_custom(s):
            rows.append(f'{s["id"]} {s.get("layout_from", KIT_TEMPLATE)}')
        elif s['id'] not in ENGINE_BUILTIN:          # DD1 art past the built-in table: its own values (v10.6.23)
            rows.append(f'{s["id"]} {engine_layout_values(s)}')
    if not rows:
        return None
    return ('# fan fighters for the VGDD2 engine past its built-in 47-54: "number layout-of-DD2-character" (custom art,\n'
            '# v10.6.21+) or "number" + 11 layout values (Dear Days 1 art, v10.6.23+).\n'
            '# Written by modding/fanchars.py build; do not edit by hand.\n' + '\n'.join(rows) + '\n')


def write_engine_list(specs, game_dir=None):
    """Write the engine's custom fighter list (or delete it when there are none). Returns a report line."""
    path = os.path.join(game_dir or os.path.dirname(modtool.EXE_PATH), ENGINE_LIST_NAME)
    text = engine_list_text(specs)
    if text is None:
        if os.path.exists(path):
            os.remove(path)
            return f'engine     {os.path.basename(path)} deleted (no custom fighters)'
        return None
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)
    listed = sum(1 for l in text.splitlines() if l and not l.startswith('#'))
    return f'engine     {os.path.basename(path)}: {listed} fighters listed (needs engine v10.6.23+)'
COM_ID_BASE = 200               # fight line L -> id L-1, menu line L -> 200 + L-1 (bank from the spec)
TEMPLATE_CHAR = 29              # Taizo: DD2 kept his DD1 art, so his files show DD2's conversion

def load_vomap():
    """DD2 line -> DD1 line (chars/vomap.json: {"FIGHT"|"COM": {dd2 line: [dd1 line, votes, all votes]}}),
    from audio matches of 6 characters both games have (DD1 02/03/37/35/34/38 = DD2 19/20/29/26/27/37,
    2026-10-26). A line is used when at least 2 characters agree and they are the majority; DD2-only lines
    and DD2's silent placeholders get a silent placeholder."""
    m = json.load(open(os.path.join(CHAR_DIR, 'vomap.json')))
    return {k: {int(a): b[0] for a, b in v.items() if b and b[1] >= 2 and 2 * b[1] > b[2]} for k, v in m.items()}


# --- archives -------------------------------------------------------------------------------------

_dd1 = None


def dd1():
    global _dd1
    if _dd1 is None:
        if not os.path.exists(os.path.join(modtool.DD1_APP_DIR, 'data.lpkg')):
            sys.exit(f'Dear Days 1 not found at {modtool.DD1_APP_DIR}: fan characters are converted from it')
        _dd1 = Archive(modtool.DD1_APP_DIR)
    return _dd1


def read(a, path):
    e = a.by_path(path)
    if not e:
        raise FileNotFoundError(path)
    return a.read(e)


def bundle_members(data):
    return {name: data[at:at + size] for name, at, size in comp.directory(data)}


def new_bundle(members, align=128):
    b = object.__new__(comp.Bundle)
    b.align = align
    b.members = [[n, d] for n, d in members]
    return b.build()


def new_tpc(pages):
    n = object.__new__(atlas.Nbf)
    n.sixteen = 16
    n.pages = [[name, blob] for name, blob in pages]
    return n.build()


def tpc_pages(data):
    """[(name, PIL image)] of a .tpc (DD1 TGA pages or DD2 DDS pages) or a raw TGA file."""
    from PIL import Image
    if data[:4] != b'2NBF':
        return [('raw', Image.open(io.BytesIO(data)).convert('RGBA'))]
    out = []
    n, hdr, _ = struct.unpack_from('<III', data, 4)
    for i in range(n):
        e = 0x10 + 0x8C * i
        name = data[e:e + 0x80].split(b'\0')[0].decode()
        off, _, size = struct.unpack_from('<III', data, e + 0x80)
        blob = data[hdr + off:hdr + off + size]
        if blob[:4] == b'DDS ':
            h, w = struct.unpack_from('<II', blob, 12)
            img = Image.frombytes('RGBA', (w, h), blob[128:128 + w * h * 4])
        else:
            img = Image.open(io.BytesIO(blob)).convert('RGBA')
        out.append((name, img))
    return out


# --- GTSF sprite sheets -----------------------------------------------------------------------------

def gtsf_blocks(g):
    """[(magic, offset, size)] of the blocks before GFAN, and the GFAN offset."""
    out, o = [], 24
    gfan = struct.unpack_from('<I', g, 12)[0]
    while o < gfan:
        size = struct.unpack_from('<I', g, o + 4)[0]
        out.append((g[o:o + 4], o, size))
        o += size
    return out, gfan


def rename_pages(g, mapping):
    g = bytearray(g)
    blocks, _ = gtsf_blocks(g)
    for magic, o, size in blocks:
        if magic == b'GFUV':
            name = bytes(g[o + 16:o + 16 + 0x24]).split(b'\0')[0].decode()
            new = mapping[name].encode()
            assert len(new) < 0x24
            g[o + 16:o + 16 + 0x24] = new.ljust(0x24, b'\0')
    return bytes(g)


def gfan_span(g):
    o = struct.unpack_from('<I', g, 12)[0]
    assert g[o:o + 4] == b'GFAN'
    return o, o + struct.unpack_from('<I', g, o + 4)[0]


def anim_table(g):
    """The shape of a GFAN block: (keyframe count, flags, offset, key count) per animation."""
    o, _ = gfan_span(g)
    count = struct.unpack_from('<I', g, o + 12)[0]
    return [struct.unpack_from('<IIII', g, o + 16 + 16 * i) for i in range(count)]


def lcal_unnamed(count):
    """Name block for `count` animations without names (as DD2 adds after every GFAN)."""
    pool_at = 16 + 4 * (count + 1)
    body = struct.pack(f'<{count + 1}I', 0, *([pool_at] * count)) + b'\0'
    blob = b'LCAL' + b'\0\0\0\0' + b'0.01' + struct.pack('<I', count) + body
    blob += b'\0' * (-len(blob) % 4)
    return blob[:4] + struct.pack('<I', len(blob)) + blob[8:]


def gtsh_parts(g):
    blocks, _ = gtsf_blocks(g)
    o = next(o for m, o, s in blocks if m == b'GTSH')
    ns, np_, ne = struct.unpack_from('<III', g, o + 12)
    sprites = [struct.unpack_from('<IIhh', g, o + 24 + 12 * i) for i in range(ns)]
    parts = []
    for cnt, off, px, py in sprites:
        parts.append([struct.unpack_from('<iIhhHH', g, o + off + 52 * k) for k in range(cnt)])
    return o, sprites, parts


def gfuv_rects(g):
    blocks, _ = gtsf_blocks(g)
    out = []
    for m, o, s in blocks:
        if m == b'GFUV':
            n = struct.unpack_from('<I', g, o + 12)[0]
            out.append([struct.unpack_from('<4H', g, o + 52 + 8 * i) for i in range(n)])
    return out


# --- art conversion -------------------------------------------------------------------------------

def paths(n):
    return {
        'adv': (f'ui/adv/chf/{n:02d}/ch_{n:02d}_pk.cmp', f'ui/adv/chf/{n:02d}/ch_{n:03d}.gtx', f'ui/adv/chf/{n:02d}/ch_{n:02d}.tpc'),
        'status': (f'ui/character/status_face/{n:02d}/ch_{n:02d}_pk.cmp', f'ui/character/status_face/{n:02d}/{n:02d}.gtx',
                   f'ui/character/status_face/{n:02d}/ch_{n:02d}.tpc'),
        'cface': (f'ui/character/cutin_face/{n:02d}/ch_{n:02d}_pk.cmp', f'ui/character/cutin_face/{n:02d}/{n:02d}.gtx',
                  f'ui/character/cutin_face/{n:02d}/ch_{n:02d}.tpc'),
        'cchara': (f'ui/character/cutin_chara/{n:02d}/chara_{n:02d}_pk.cmp', f'ui/character/cutin_chara/{n:02d}/{n:02d}.gtx',
                   f'ui/character/cutin_chara/{n:02d}/chara_{n:02d}.tpc'),
        'vs': f'ui/vs/vs_char_{n:02d}.tpc',
        'acce': f'ui/supply/chr_acce/chara/chr_acce_{n:02d}.tpc',
    }


def dd1_bundle(kind, c):
    p = {'adv': f'ui/adv/ch/{c:02d}/ch_{c:02d}_pk.cmp', 'cface': f'ui/fight/cutin_face/{c:02d}/ch_{c:02d}_pk.cmp',
         'cchara': f'ui/fight/cutin_chara/{c:02d}/chara_{c:02d}_pk.cmp'}[kind]
    m = bundle_members(read(dd1(), p))
    gtx = next(v for k, v in m.items() if k.endswith('.gtx'))
    tpc = next(v for k, v in m.items() if k.endswith('.tpc'))
    return gtx, tpc


def convert_pages(tpc, renames):
    """DD1 TGA pages -> DD2 DDS pages (same order), renamed: {old base: new base}."""
    out = []
    for name, img in tpc_pages(tpc):
        base = name.rsplit('.', 1)[0]
        out.append((renames[base] + '.dds', atlas.dds_rgba(img), img))
    return out


def compose(parts, rects_by_page, pages, size, extra=()):
    """Draw sprite parts (page, rect, x, y, w, h) onto a canvas."""
    from PIL import Image
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    for page, rect, x, y, w, h in list(parts) + list(extra):
        if page < 0:
            continue
        rx, ry, rw, rh = rects_by_page[page][rect]
        piece = pages[page].crop((rx, ry, rx + rw, ry + rh))
        if piece.size != (w, h):
            piece = piece.resize((w, h))
        canvas.alpha_composite(piece, (x, y))
    return canvas


def build_status_face(n, c, cface_gtx, cface_pages, template_gtx):
    """DD2 fight HUD face on the shared 31-sprite template (5 expressions x (3 eye + 3 mouth frames) + a
    head of 4 parts), composed from the DD1 cut-in face scaled to the template's eye size."""
    from PIL import Image
    _, sprites, parts = gtsh_parts(cface_gtx)
    rects = gfuv_rects(cface_gtx)
    imgs = [img for _, _, img in cface_pages]
    body = parts[6]
    eyes = [parts[i][0] for i in range(3)]
    mouths = [parts[i][0] for i in range(3, 6)]
    full = (1024, 1024)
    S = 0.40                                   # DD2: Taizo's cut-in eye 248 px -> HUD eye 99 px
    ex, ey, ew, eh = eyes[0][2:]
    tx, ty = 126.5, 109.0                      # template eye centre (part 77,83 99x52)
    dx, dy = tx - (ex + ew / 2) * S, ty - (ey + eh / 2) * S
    W, H = 251, 254

    def scaled(img):
        big = img.resize((round(full[0] * S), round(full[1] * S)), Image.LANCZOS)
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        out.alpha_composite(big, (0, 0), (round(-dx), round(-dy)))
        return out

    canvas_by = {}
    for ef in range(3):
        for mf in range(3):
            canvas_by[ef, mf] = scaled(compose(body, rects, imgs, full, [eyes[ef], mouths[mf]]))

    def region(p):
        x, y, w, h = p[2:]
        return (int(round(x * S + dx)), int(round(y * S + dy)), max(1, int(round(w * S))), max(1, int(round(h * S))))
    eye_r, mouth_r = region(eyes[0]), region(mouths[0])
    base = canvas_by[0, 0]
    # texture 512x512: head at (0,0), eye frames and mouth frames to its right
    tex = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    tex.alpha_composite(base, (0, 0))
    new_rects = {}
    x0 = 256
    for f in range(3):
        crop = canvas_by[f, 0].crop((eye_r[0], eye_r[1], eye_r[0] + eye_r[2], eye_r[1] + eye_r[3]))
        tex.alpha_composite(crop, (x0, 2 + f * (eye_r[3] + 4)))
        new_rects['eye', f] = (x0, 2 + f * (eye_r[3] + 4), eye_r[2], eye_r[3])
    my = 2 + 3 * (eye_r[3] + 4)
    for f in range(3):                      # stacked under the eye frames (some mouths are 100+ px wide)
        crop = canvas_by[0, f].crop((mouth_r[0], mouth_r[1], mouth_r[0] + mouth_r[2], mouth_r[1] + mouth_r[3]))
        tex.alpha_composite(crop, (x0, my + f * (mouth_r[3] + 4)))
        new_rects['mouth', f] = (x0, my + f * (mouth_r[3] + 4), mouth_r[2], mouth_r[3])
    for (kind, f), (rx, ry, rw, rh) in new_rects.items():
        if rx + rw > 512 or ry + rh > 512 or rw > 256:
            raise ValueError(f'fight HUD face: {kind} frame {f} ({rw}x{rh}) does not fit the 512x512 texture')
    bands = [(0, 0, W, 64), (0, 64, W, 64), (0, 128, W, 64), (0, 192, W, H - 192)]
    # patch the template: GFUV rects + name, GTSH parts; animations/materials/name blocks as they are
    g = bytearray(template_gtx)
    blocks, _ = gtsf_blocks(g)
    uv = next(o for m, o, s in blocks if m == b'GFUV')
    count = struct.unpack_from('<I', g, uv + 12)[0]
    assert count == 34
    g[uv + 16:uv + 16 + 0x24] = f'status_face_CHR{n:02d}_8888'.encode().ljust(0x24, b'\0')
    gts, tsprites, tparts = gtsh_parts(bytes(g))
    assert len(tsprites) == 31 and [s[0] for s in tsprites] == [1] * 30 + [4]
    rect_list = []
    for s in range(31):
        cnt, off, px, py = tsprites[s]
        for k in range(cnt):
            at = gts + off + 52 * k
            if s < 30:
                kind = 'eye' if s % 6 < 3 else 'mouth'
                frame = s % 3
                rx, ry, rw, rh = new_rects[kind, frame]
                x, y = (eye_r if kind == 'eye' else mouth_r)[:2]
            else:
                rx, ry, rw, rh = bands[k]
                x, y = rx, ry
            idx = len(rect_list)
            rect_list.append((rx, ry, rw, rh))
            struct.pack_into('<iIhhHH', g, at, 0, idx, x, y, rw, rh)
    assert len(rect_list) == 34
    for i, r in enumerate(rect_list):
        struct.pack_into('<4H', g, uv + 52 + 8 * i, *r)
    g = bytes(g).replace(f'CHR{TEMPLATE_CHAR:02d}_'.encode(), f'CHR{n:02d}_'.encode())
    return g, tex


ACCE_SCALE, ACCE_DX, ACCE_DY, ACCE_BOTTOM = 0.37, 67, -17, 300


def build_acce(cface_gtx, cface_pages):
    """512x512 head-and-shoulders picture (DD2 chr_acce: the deck Fighter / navigator list tiles show
    x ~100-400, y 0-300 of it). DD2's are its cut-in face composite x0.37 at (+67, -17), cut flat at y 300
    (fitted on Taizo, Shiki and Yu-yu, 2026-10-26)."""
    from PIL import Image
    _, sprites, parts = gtsh_parts(cface_gtx)
    rects = gfuv_rects(cface_gtx)
    imgs = [img for _, _, img in cface_pages]
    full = compose(parts[6], rects, imgs, (1024, 1024), [parts[0][0], parts[3][0]])
    small = full.resize((round(1024 * ACCE_SCALE), round(1024 * ACCE_SCALE)), Image.LANCZOS)
    out = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    out.alpha_composite(small, (max(ACCE_DX, 0), max(ACCE_DY, 0)), (max(-ACCE_DX, 0), max(-ACCE_DY, 0)))
    a = np.asarray(out).copy()
    a[ACCE_BOTTOM:, :, :] = 0
    return Image.fromarray(a, 'RGBA')


def art_files(spec, pristine, previews=None):
    if is_custom(spec):
        import fankit
        return fankit.art_files(spec, pristine, previews)
    n, c = spec['id'], spec['dd1']['chara']
    p = paths(n)
    out = {}
    # adv portrait: DD1 file as is, page renamed (DD2 did exactly this for Taizo)
    gtx, tpc = dd1_bundle('adv', c)
    pages = convert_pages(tpc, {f'ch_{c:03d}_8888': f'ch_{n:03d}_8888'})
    gtx = rename_pages(gtx, {f'ch_{c:03d}_8888': f'ch_{n:03d}_8888'})
    out[p['adv'][0]] = new_bundle([(p['adv'][1], gtx), (p['adv'][2], new_tpc([(a, b) for a, b, _ in pages]))])
    if previews is not None:
        previews['adv'] = pages[0][2]
    # cut-in face: DD1 file + DD2's name block (the animations are DD2's shared template; Yu-yu has a second
    # expression set, 13 sprites / 6 animations, named like DD2's own Yu-yu #19: names come from the DD2
    # character the spec takes its voice from when its animation table has the same shape)
    gtx, tpc = dd1_bundle('cface', c)
    donor = TEMPLATE_CHAR
    tmpl = bundle_members(read(pristine, paths(donor)['cface'][0]))[paths(donor)['cface'][1]]
    s0, s1 = gfan_span(gtx)
    t0, t1 = gfan_span(tmpl)
    if gtx[s0:s1] != tmpl[t0:t1] and spec.get('voice_dd2'):
        donor = spec['voice_dd2']
        tmpl = bundle_members(read(pristine, paths(donor)['cface'][0]))[paths(donor)['cface'][1]]
        t0, t1 = gfan_span(tmpl)
        if anim_table(gtx) != anim_table(tmpl):
            raise ValueError(f'cut-in face animations differ from DD2 characters {TEMPLATE_CHAR} and {donor}; cannot name them')
    elif gtx[s0:s1] != tmpl[t0:t1]:
        raise ValueError('cut-in face animations differ from the DD2 template; cannot name them')
    lcal = tmpl[t1:t1 + struct.unpack_from('<I', tmpl, t1 + 4)[0]]
    assert lcal[:4] == b'LCAL'
    lcal = lcal.replace(f'CHR{donor:02d}_'.encode(), f'CHR{n:02d}_'.encode())
    gtx = rename_pages(gtx, {f'CHR{c:02d}_8888': f'CHR{n:02d}_8888'})
    gtx = gtx[:s1] + lcal + gtx[s1:]
    cface_pages = convert_pages(tpc, {f'CHR{c:02d}_8888': f'CHR{n:02d}_8888'})
    out[p['cface'][0]] = new_bundle([(p['cface'][1], gtx), (p['cface'][2], new_tpc([(a, b) for a, b, _ in cface_pages]))])
    cface_gtx_named = gtx
    # fight HUD face: composed on DD2's template
    stmpl = bundle_members(read(pristine, paths(TEMPLATE_CHAR)['status'][0]))[paths(TEMPLATE_CHAR)['status'][1]]
    sg, stex = build_status_face(n, c, gtx, cface_pages, stmpl)
    out[p['status'][0]] = new_bundle([(p['status'][1], sg), (p['status'][2], new_tpc([(f'status_face_CHR{n:02d}_8888.dds', atlas.dds_rgba(stex))]))])
    if previews is not None:
        previews['status'] = stex
    # cut-in body: DD1 file, pages renamed, unnamed name block after GFAN (DD2 puts one after every GFAN)
    gtx, tpc = dd1_bundle('cchara', c)
    renames = {f'cutinchr_CHR{c:02d}_8888': f'cutinchr_CHR{n:02d}_8888', f'cutinchr_CHR{c:02d}_4444': f'cutinchr_CHR{n:02d}_4444'}
    gtx = rename_pages(gtx, renames)
    s0, s1 = gfan_span(gtx)
    if gtx[s1:s1 + 4] != b'LCAL':
        count = struct.unpack_from('<I', gtx, s0 + 12)[0]
        gtx = gtx[:s1] + lcal_unnamed(count) + gtx[s1:]
    pages = convert_pages(tpc, renames)
    out[p['cchara'][0]] = new_bundle([(p['cchara'][1], gtx), (p['cchara'][2], new_tpc([(a, b) for a, b, _ in pages]))])
    # VS picture and the head-and-shoulders picture
    vs = tpc_pages(read(dd1(), f'ui/vs/vs_char_{c:02d}.tpc'))[0][1]
    out[p['vs']] = new_tpc([(f'vs_char_{n:02d}.dds', atlas.dds_rgba(vs))])
    acce = build_acce(cface_gtx_named, cface_pages)
    out[p['acce']] = new_tpc([(f'chr_acce_{n:02d}.dds', atlas.dds_rgba(acce))])
    if previews is not None:
        previews['vs'] = vs
        previews['acce'] = acce
        previews['cface'] = cface_pages[0][2]
    return out


# --- voices ---------------------------------------------------------------------------------------

def wav_pcm(b):
    i, fmt, data = 12, None, None
    while i + 8 <= len(b):
        cid, sz = b[i:i + 4], struct.unpack_from('<I', b, i + 4)[0]
        if cid == b'fmt ':
            fmt = struct.unpack_from('<HHIIHH', b, i + 8)
        elif cid == b'data':
            data = b[i + 8:i + 8 + sz]
        i += 8 + sz + (sz & 1)
    tag, ch, rate, _, _, bits = fmt
    if tag != 1 or bits not in (16, 24):
        raise ValueError(f'unsupported wav format {fmt}')
    if bits == 24:        # ours 2026-11-05: some retail and staged lines are 24-bit; scaled to 16-bit units
        a = np.frombuffer(data[:len(data) // (3 * ch) * 3 * ch], np.uint8).reshape(-1, 3).astype(np.int32)
        v = a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16)
        v = np.where(v >= 1 << 23, v - (1 << 24), v)
        return (v.astype(np.float64) / 256.0).reshape(-1, ch).mean(axis=1), rate
    x = np.frombuffer(data[:len(data) // (2 * ch) * 2 * ch], '<i2').reshape(-1, ch).astype(np.float64).mean(axis=1)
    return x, rate


def wav_bytes(x, rate):
    pcm = np.clip(np.round(x), -32768, 32767).astype('<i2').tobytes()
    return (b'RIFF' + struct.pack('<I', 36 + len(pcm)) + b'WAVE' + b'fmt ' +
            struct.pack('<IHHIIHH', 16, 1, 1, rate, rate * 2, 2, 16) + b'data' + struct.pack('<I', len(pcm)) + pcm)


def lipsync_row(x, rate):
    """80 bytes, one per 0.2 s of the line: the mean RMS level in dB (16-bit full scale, silence -100) of the eight 0.05 s slices of
    the 0.4 s centred on that point, times 0.9686, plus 96.1. Ours, 2026-11-05: fitted on 2254 retail fight lines of all 46 DD2
    characters (fight_voice.tbb), mean error 1.45 of a 0-96 scale. The earlier rule (one 0.2 s window, 0.58 * dB + 74, fitted on
    Yu-yu's lines) came out nearly flat and dropped to 0 in pauses, so fan fighters' mouths barely moved with the voice."""
    if not len(x) or not np.any(x):
        return bytes(80)                                              # a silent placeholder line: no mouth movement
    n = min(80, int(len(x) / rate / 0.2) + 1)      # a byte at every 0.2 s mark, the line's end included
    step = int(rate * 0.05)
    vals = []
    for k in range(n):
        centre = int(k * 0.2 * rate)
        db = []
        for j in range(-4, 4):
            seg = x[max(0, centre + j * step):max(0, centre + (j + 1) * step)] / 32768.0
            level = np.sqrt((seg ** 2).mean()) if len(seg) else 0.0
            db.append(max(-100.0, 20 * np.log10(level + 1e-12)))
        vals.append(int(max(1, min(255, round(0.9686 * float(np.mean(db)) + 96.1)))))
    return bytes(vals) + bytes(80 - len(vals))


def voice_files(spec, pristine, vomap):
    """{path: wav} for every fight and menu line, plus lip-sync rows for the fight lines."""
    if is_custom(spec):
        import fankit
        return fankit.voice_files(spec, pristine)
    if spec.get('voice_dd2'):
        return dd2_voice_files(spec, pristine)
    n, f = spec['id'], spec['dd1']['voice']
    silent = read(pristine, f'sound/vo/vo_{TEMPLATE_CHAR:03d}_fight/VO_{TEMPLATE_CHAR:03d}_FIGHT_147.wav')
    files, lips, report = {}, [], {'FIGHT': 0, 'COM': 0}
    for kind, count, folder, dd1_kind in (('FIGHT', FIGHT_LINES, f'vo_{n:03d}_fight', 'BTL'), ('COM', COM_LINES, 'common', 'COM')):
        for line in range(1, count + 1):
            path = f'sound/vo/{folder}/VO_{n:03d}_{kind}_{line:03d}.wav'
            src = vomap[kind].get(line)
            data, row = silent, bytes(80)
            if src:
                e = dd1().by_path(f'sound/voice/{f}/VO_{f}_{dd1_kind}_{src:03d}.wav')
                if e:
                    x, rate = wav_pcm(dd1().read(e))
                    data = wav_bytes(x, rate)
                    row = lipsync_row(x, rate)
                    report[kind] += 1
            files[path] = data
            if kind == 'FIGHT':
                lips.append(row)
    return files, lips, report


def dd2_voice_files(spec, pristine):
    """A DD2 character's own lines under the fan character's names (same wavs, its lip-sync rows): for a DD2
    character in their Dear Days 1 outfit."""
    n, n0 = spec['id'], spec['voice_dd2']
    silent = read(pristine, f'sound/vo/vo_{TEMPLATE_CHAR:03d}_fight/VO_{TEMPLATE_CHAR:03d}_FIGHT_147.wav')
    fv = tbb.Tbb(pristine.read(pristine.by_path(FIGHT_VOICE)))
    rows = fv.sections[n0 - 1].rows
    files, lips, report = {}, [], {'FIGHT': 0, 'COM': 0}
    for kind, count, folder, src_folder in (('FIGHT', FIGHT_LINES, f'vo_{n:03d}_fight', f'vo_{n0:03d}_fight'),
                                            ('COM', COM_LINES, 'common', 'common')):
        for line in range(1, count + 1):
            e = pristine.by_path(f'sound/vo/{src_folder}/VO_{n0:03d}_{kind}_{line:03d}.wav')
            data = pristine.read(e) if e else silent
            if e:
                report[kind] += 1
            files[f'sound/vo/{folder}/VO_{n:03d}_{kind}_{line:03d}.wav'] = data
            if kind == 'FIGHT':
                lips.append(bytes(rows[line - 1]) if line - 1 < len(rows) else bytes(80))
    return files, lips, report


def sound_ids(n):
    """Key ids of character n (bank from the spec): fight line L -> (n-47)*256 + L-1, menu line L -> +200
    (engine v9.7 g_fan_chars: fight_key / com_key)."""
    base = (n - 47) * 256
    return base, base + COM_ID_BASE


def sound_rows(spec):
    n, bank = spec['id'], spec['voice_bank']
    fight0, com0 = sound_ids(n)
    rows = []
    for line in range(1, spec.get('fight_lines', FIGHT_LINES) + 1):     # fight_lines: + unit ride lines 148+ (unit_ride_lines.py)
        rows.append((fight0 + line - 1, f'vo_{n:03d}_fight/VO_{n:03d}_FIGHT_{line:03d}.wav'))
    for line in range(1, COM_LINES + 1):
        rows.append((com0 + line - 1, f'common/VO_{n:03d}_COM_{line:03d}.wav'))
    out = []
    for sid, name in rows:
        out.append(struct.pack('<HBB', sid, 0, bank) + name.encode('ascii').ljust(64, b'\0') + bytes([100, 0, 0, 0, 0, 0, 0, 0]))
    return out


# --- tables ---------------------------------------------------------------------------------------

def table_updates(arc, pristine, specs, lips_by_id, lines):
    # common.mbb starts from the CURRENT table (staged files included): only sections 1/8 are set below, and the
    # text fixes (e.g. the collab race names in section 9, 2026-10-31) must survive; every other table is rebuilt
    # from the unmodded game so fighters are never added twice.
    common = set(COMMON_MBB.values())
    t = {p: tbb.Tbb((arc if p in common and arc.by_path(p) else pristine).read(
        (arc if p in common and arc.by_path(p) else pristine).by_path(p))) for p in TABLES}
    # sound list: each character's rows go into an always-loaded group at the end of the list. A group holds at
    # most 1024 rows (the loader fills 0x840-byte slots in a 0x210008-byte block without a check), so the
    # characters are spread over group 115 (already last) and group 105, whose 2 rows are moved to the end
    # (same keys: lookups are by key; the old rows stay as orphans that no group registers).
    snd = t[SND]
    groups, rows = snd.sections[1], snd.sections[2]
    cnt, start, kind = struct.unpack('<III', groups.rows[ALWAYS_LOADED_GROUP])
    assert ALWAYS_LOADED_GROUP == len(groups.rows) - 1 and start + cnt == len(rows.rows) and kind == 2
    keys = {r[:4] for r in rows.rows}
    per_char = {s['id']: sound_rows(s) for s in specs}
    for s in specs:
        for r in per_char[s['id']]:
            if r[:4] in keys:
                raise ValueError(f'{s["key"]}: sound key {r[:4].hex()} already used')
            keys.add(r[:4])
    queue = sorted(specs, key=lambda s: s['id'])
    for g in TAIL_GROUPS:
        if not queue:
            break
        gcnt, gstart, gkind = struct.unpack('<III', groups.rows[g])
        assert gkind == 2
        if gstart + gcnt != len(rows.rows):            # move the group's rows to the end
            moved = rows.rows[gstart:gstart + gcnt]
            gstart = len(rows.rows)
            rows.rows.extend(moved)
            lines.append(f'sound      group {g}: its {gcnt} rows moved to the end (row {gstart})')
        while queue and gcnt + len(per_char[queue[0]['id']]) <= GROUP_MAX:
            s = queue.pop(0)
            rows.rows.extend(per_char[s['id']])
            gcnt += len(per_char[s['id']])
            lines.append(f'sound      {s["key"]}: {len(per_char[s["id"]])} rows in always-loaded group {g}')
        groups.rows[g] = struct.pack('<III', gcnt, gstart, gkind)
    if queue:
        raise ValueError(f'no room in the always-loaded voice groups for {[s["key"] for s in queue]}')
    # lip-sync sections, one per character number
    fv = t[FIGHT_VOICE]
    for s in specs:
        n = s['id']
        while len(fv.sections) < n:
            fv.sections.append(tbb.Tbl(80, [bytes(80)] * FIGHT_LINES))
        fv.sections[n - 1] = tbb.Tbl(80, lips_by_id[n])
    lines.append(f'lip-sync   {len(fv.sections)} sections')
    # names and voice actors
    for lang, p in COMMON_MBB.items():
        m = t[p]
        for s in specs:
            m.sections[1].set(s['id'], s['name'].get(lang) or s['name']['en'])
            m.sections[8].set(s['id'], s['cv'].get(lang) or s['cv']['en'])
    ach = t[ACHIEVEMENT].sections[1]
    # CPU opponents + recipes. The achievement row of character N must be row N-1: the deck accessory check
    # (exe 0x1401c8ef0, kind 7 Fighter) reads row N-1, and the game's rows 0-45 are characters 1-46 with the
    # vintage rows after them (nothing stores row positions: the CPU list keeps character numbers).
    # "opponent": {"cpu": false} keeps the character out of the CPU fight list (2026-10-26: with the 8 fan
    # characters in it, scrolling to the end of the list crashed the game): no recipes, and the row's 4 recipe
    # ids stay 0, which the list builder (exe 0x1401f0230) skips; the row itself stays at N-1 for the pairings.
    recipes_added = False
    for s in sorted(specs, key=lambda s: s['id']):
        reg = s['opponent']['regulation']
        cpu = s['opponent'].get('cpu', True)
        rec = t[RECIPES[reg]]
        ids = {struct.unpack_from('<H', r)[0] for p in RECIPES.values() for r in t[p].sections[0].rows}
        rids = []
        for r in (s['recipes'] if cpu else []):
            if r['id'] in ids:
                raise ValueError(f'recipe id {r["id"]} is taken')
            g3 = r['ride'][3]
            acc = r['accessories']
            row = struct.pack('<18H', r['id'], r['nation'], 0, g3, s['id'], acc['f5'], acc['f6'], acc['f7'], acc['f8'],
                              *r['ride'], 0, s['id'] * 100 + len(rids), (s['id'] << 8) | (1 if not rids else 0), acc['f16'], 0)
            assert len(row) == rec.sections[0].stride
            rec.sections[0].rows.append(row)
            if len(rec.sections) != len(rec.sections[0].rows):     # sections: row list, then one deck per row
                raise ValueError('recipe table layout changed')
            rec.sections.append(tbb.Tbl(4, [struct.pack('<I', (cnt << 16) | cid) for cnt, cid in r['deck']]))
            recipes_added = True
            total = sum(cnt for cnt, _ in r['deck'])
            lines.append(f'recipe     {r["id"]} ({reg}) for {s["key"]}: {total} cards + ride deck {r["ride"]}')
            rids.append(r['id'])
        at = s['id'] - 1
        before = [struct.unpack_from('<2H', r) for r in ach.rows[:at]]
        if len(before) != at or any(c != i + 1 or kind != 1 for i, (c, kind) in enumerate(before)):
            raise ValueError(f'achievement rows 0-{at - 1} are not characters 1-{at}: cannot put {s["key"]} at row {at}')
        ach.rows.insert(at, struct.pack('<12H', s['id'], 1 if reg == 'standard' else 2, 0, 0, 0, 0, 0,
                                        *(rids + [0, 0, 0, 0])[:4], 0))
        lines.append(f'opponent   {s["key"]}: achievement row {at} ({reg}, ' +
                     ('no unlock conditions' if cpu else 'NOT in the CPU list') + '; later rows move down 1)')
        cc = t[CHARA_COLOR].sections[0]
        cc.rows.append(struct.pack('<II7I', s['id'], 0, *[int(v, 16) for v in s['color']]))
    # navigator list: fighters_note row i pairs with achievement row i (its unlock conditions)
    fn = t[FIGHTERS_NOTE].sections[0]
    nav = sorted((s for s in specs if s.get('navigator')), key=lambda s: s['id'])
    free = [i for i, r in enumerate(fn.rows) if struct.unpack('<I', r)[0] == 0]
    while len(free) < len(nav):                    # the game's list has 2 empty rows; add more after them
        fn.rows.append(struct.pack('<I', 0))
        free.append(len(fn.rows) - 1)
    if len(fn.rows) > 58:
        raise ValueError('the navigator menu keeps at most 58 entries (exe 0x1401e1410)')
    for s, i in zip(nav, free):
        fn.rows[i] = struct.pack('<I', s['id'])
        a = struct.unpack('<12H', ach.rows[i])
        if a[3] or a[5] or a[6]:
            raise ValueError(f'navigator row {i} pairs with achievement row {a} that has unlock conditions')
        lines.append(f'navigator  {s["key"]} (character {s["id"]}) in fighters_note row {i} (pairs with achievement row of character {a[0]})')
    out = []
    for p, table in t.items():
        # No fighter is a CPU opponent (no recipes): leave the recipe tables to whoever else builds them (the shop
        # trial decks of modtool build-packs add TD08/TD09 recipes there; rewriting them from the unmodded game here
        # would drop those, as the package installs the fighters after the packs).
        if p in RECIPES.values() and not recipes_added:
            continue
        e = arc.by_path(p)
        out.append((e, modtool.stored(arc, e, table.build())))
    return out


# --- build / remove ---------------------------------------------------------------------------------

def load_specs(items):
    files = items or sorted(os.path.join(CHAR_DIR, f) for f in os.listdir(CHAR_DIR) if f.endswith('.json') and f != 'vomap.json')
    specs = [json.load(open(f, encoding='utf-8')) for f in files]
    seen = set()
    for s in specs:
        if not 47 <= s['id'] <= 57:
            raise ValueError(f'{s["key"]}: character number must be 47-57 (the exe reserved those)')
        if s['id'] in seen:
            raise ValueError(f'character number {s["id"]} used twice')
        seen.add(s['id'])
    return specs


def char_paths(specs):
    """Every file path a character set adds (art bundles, pictures, voice lines)."""
    out = []
    for s in specs:
        n = s['id']
        p = paths(n)
        for k in ('adv', 'status', 'cface', 'cchara'):
            out.append(p[k][0])
        out += [p['vs'], p['acce']]
        out += [f'sound/vo/vo_{n:03d}_fight/VO_{n:03d}_FIGHT_{l:03d}.wav' for l in range(1, FIGHT_LINES + 1)]
        out += [f'sound/vo/common/VO_{n:03d}_COM_{l:03d}.wav' for l in range(1, COM_LINES + 1)]
    return out


def our_paths(arc, pristine, specs=None):
    """Index entries this module added (not in the unmodded game) - recognised by their paths."""
    return [p for p in char_paths(load_specs([]) if specs is None else specs) if not pristine.by_path(p)]


def updates(arc, specs, lines, preview=False):
    pristine = modtool.pristine_archive()
    vomap = load_vomap()
    out, lips_by_id = [], {}
    for s in specs:
        previews = {} if preview else None
        files = art_files(s, pristine, previews)
        vfiles, lips, report = voice_files(s, pristine, vomap)
        files.update(vfiles)
        lips_by_id[s['id']] = lips
        kept = 0
        for path, data in files.items():
            if pristine.by_path(path):
                raise ValueError(f'{path} exists in the unmodded game: refusing to replace it')
            e = arc.by_path(path)
            if e is not None and arc.read(e, False) == data:     # already installed with these bytes
                kept += 1
                continue
            out.append((modtool.entry_for(arc, path), data))
        if kept:
            lines.append(f'unchanged  {s["key"]}: {kept} files already in the game')
        size = sum(len(d) for d in files.values())
        lines.append(f'character  {s["key"]} = {s["name"]["en"]} (#{s["id"]}, {origin(s)}): '
                     f'{len(files)} files, {size / 1e6:.1f} MB; voice: {report["FIGHT"]}/{FIGHT_LINES} fight, '
                     f'{report["COM"]}/{COM_LINES} menu lines (rest silent)')
        if preview:
            os.makedirs(PREVIEW, exist_ok=True)
            for k, img in previews.items():
                img.save(os.path.join(PREVIEW, f'{s["key"]}_{k}.png'))
            lines.append(f'preview    {PREVIEW}')
    tables = [(e, p) for e, p in table_updates(arc, pristine, specs, lips_by_id, lines) if arc.read(e, False) != p]
    out += tables
    out += modtool.bundle_updates(arc, tables)
    return out


def removal(arc, lines, specs=None):
    pristine = modtool.pristine_archive()
    gone = 0
    for p in our_paths(arc, pristine, specs):
        e = arc.by_path(p)
        if e:
            arc.entries.remove(e)
            arc._by_h1 = None
            gone += 1
    lines.append(f'removed    {gone} character files from the index')
    out = []
    # the recipe tables only when a fighter added recipes (CPU opponents): else they hold other mods' rows (TD08/TD09)
    cpu = any(s['opponent'].get('cpu', True) and s.get('recipes') for s in (specs or load_specs([])))
    tables = [p for p in TABLES if cpu or p not in RECIPES.values()]
    for p in tables:
        e = arc.by_path(p)
        out.append((e, modtool.stored(arc, e, pristine.read(pristine.by_path(p)))))
    out += modtool.bundle_updates(arc, out)
    lines.append(f'tables     {len(tables)} put back to the unmodded ones')
    return out


# --- friend package: convert once, install without Dear Days 1 ---------------------------------------

EXPORT_FORMAT = 2          # 2 (2026-10-30): a file can be a copy of one of the player's own game files (offset -1)


def game_source(spec, path):
    """The unmodded game file that `path` is a byte copy of, or None: a voice_dd2 fighter's lines are the DD2
    character's own wavs, which every player already has, so the package refers to them instead of shipping them."""
    n0 = spec.get('voice_dd2')
    if not n0:
        return None
    n = spec['id']
    src = path.replace(f'/vo_{n:03d}_fight/', f'/vo_{n0:03d}_fight/').replace(f'/VO_{n:03d}_', f'/VO_{n0:03d}_')
    return src if src != path else None


def export(specs, out_dir, lines):
    """Convert every character from Dear Days 1 and write the result for the friend package: chars.bin (every
    file, then each character's lip-sync rows) + chars.json (format, specs, [path, offset, size, sha256] per
    file, lip-sync spans). A file that is a byte copy of an unmodded game file (a voice_dd2 fighter's lines) is
    [path, -1, size, sha256, game path] and not in chars.bin. The tables are not exported: export_updates() builds
    them from the player's own unmodded game with table_updates(), exactly as `build` does."""
    pristine = modtool.pristine_archive()
    vomap = load_vomap()
    os.makedirs(out_dir, exist_ok=True)
    index = {'format': EXPORT_FORMAT, 'specs': specs, 'files': [], 'lips': {}}
    referred = 0
    with open(os.path.join(out_dir, 'chars.bin'), 'wb') as f:
        for s in specs:
            files = art_files(s, pristine)
            vfiles, lips, report = voice_files(s, pristine, vomap)
            files.update(vfiles)
            for path, data in files.items():
                if pristine.by_path(path):
                    raise ValueError(f'{path} exists in the unmodded game: refusing to replace it')
                src = game_source(s, path)
                e = pristine.by_path(src) if src else None
                if e is not None and pristine.read(e) == data:
                    index['files'].append([path, -1, len(data), hashlib.sha256(data).hexdigest(), src])
                    referred += len(data)
                    continue
                index['files'].append([path, f.tell(), len(data), hashlib.sha256(data).hexdigest()])
                f.write(data)
            blob = b''.join(lips)
            index['lips'][str(s['id'])] = [f.tell(), len(blob)]
            f.write(blob)
            lines.append(f'character  {s["key"]} = {s["name"]["en"]} (#{s["id"]}): {len(files)} files, '
                         f'{sum(len(d) for d in files.values()) / 1e6:.1f} MB; voice: {report["FIGHT"]}/'
                         f'{FIGHT_LINES} fight, {report["COM"]}/{COM_LINES} menu lines')
        total = f.tell()
    with open(os.path.join(out_dir, 'chars.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=1, ensure_ascii=False)
    lines.append(f'export     {len(index["files"])} files, {total / 1e6:.1f} MB in {out_dir}' +
                 (f' ({referred / 1e6:.1f} MB more are copies of the player\'s own game files)' if referred else ''))
    return index


def load_export(index_path):
    index = json.load(open(index_path, encoding='utf-8'))
    if index.get('format') not in (1, EXPORT_FORMAT):
        raise ValueError(f'{index_path}: unknown fan character format {index.get("format")}')
    return index


def export_updates(arc, index_path, lines):
    """(entry, payload) pairs that install an exported character set into `arc` (no Dear Days 1 needed). Files the
    game already has with the same bytes are left alone (reinstalling over a modded game adds nothing). The
    payloads are views of the memory-mapped chars.bin, so the 0.5 GB never sits in memory."""
    pristine = modtool.pristine_archive()
    index = load_export(index_path)
    specs = index['specs']
    with open(os.path.join(os.path.dirname(index_path), 'chars.bin'), 'rb') as f:
        blob = memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ))
    out, kept, lips_by_id = [], 0, {}
    for path, at, size, digest, *src in index['files']:
        if at < 0:                  # a copy of one of the player's own unmodded game files
            e = pristine.by_path(src[0])
            data = pristine.read(e) if e else b''
            if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f'{src[0]} in your game is not the one this package expects (a different game version?)')
        else:
            data = blob[at:at + size]
            if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f'{path} is damaged in this package: download the package again')
        if pristine.by_path(path):
            raise ValueError(f'{path} exists in the unmodded game: refusing to replace it')
        e = arc.by_path(path)
        if e is not None and arc.read(e, False) == data:
            kept += 1
            continue
        out.append((modtool.entry_for(arc, path), data))
    for n, (at, size) in index['lips'].items():
        rows = bytes(blob[at:at + size])
        lips_by_id[int(n)] = [rows[i:i + 80] for i in range(0, size, 80)]
    for s in specs:
        lines.append(f'character  {s["key"]} = {s["name"]["en"]} (#{s["id"]})')
    lines.append(f'files      {len(out)} added, {kept} already in the game')
    tables = [(e, p) for e, p in table_updates(arc, pristine, specs, lips_by_id, lines) if arc.read(e, False) != p]
    return out + tables + modtool.bundle_updates(arc, tables)


def fingerprint_update(h, arc, specs):
    """Feed what must match between players (the character tables, every file's size) into hash `h`.
    Returns problems."""
    for p in TABLES:
        h.update(p.encode() + arc.read(arc.by_path(p)))
    missing = 0
    for p in char_paths(specs):
        e = arc.by_path(p)
        if e is None:
            missing += 1
        else:
            h.update(f'{p}:{e.size}'.encode())
    return [f'{missing} fan fighter files are missing (run install again)'] if missing else []


def installed_count(arc, specs):
    """How many of the characters have all their art bundles in the game."""
    return sum(1 for s in specs if all(arc.by_path(paths(s['id'])[k][0]) for k in ('adv', 'status', 'cface', 'cchara')))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('specs', nargs='*')
    b.add_argument('--dry-run', action='store_true')
    b.add_argument('--preview', action='store_true', help='also write converted art to preview/chars/')
    r = sub.add_parser('remove')
    r.add_argument('--dry-run', action='store_true')
    sub.add_parser('status')
    x = sub.add_parser('export')
    x.add_argument('dir')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if args.cmd == 'export':
        lines = []
        export(load_specs([]), args.dir, lines)
        print('\n'.join(lines))
        return
    if args.cmd == 'status':
        arc = Archive(modtool.APP_DIR)
        for s in load_specs([]):
            p = paths(s['id'])
            have = [k for k in ('adv', 'status', 'cface', 'cchara') if arc.by_path(p[k][0])]
            print(f'{s["key"]} #{s["id"]} ({origin(s)}): art bundles installed: {have or "none"}')
        lp = os.path.join(os.path.dirname(modtool.EXE_PATH), ENGINE_LIST_NAME)
        listed = open(lp, encoding='ascii').read() if os.path.exists(lp) else ''
        print(f'engine list {ENGINE_LIST_NAME}: ' +
              (', '.join(l for l in listed.splitlines() if l and not l.startswith('#')) or 'none'))
        return
    if args.dry_run:
        arc, mod_pack = Archive(modtool.APP_DIR), None
    else:
        modtool.require_game_closed()
        arc, mod_pack = modtool.open_for_modding()
    lines = []
    if args.cmd == 'build':
        specs = load_specs(args.specs)
        if len(specs) != len(load_specs([])):
            sys.exit('build every spec in chars/ at once (tables are rebuilt from the unmodded game each time)')
        out = updates(arc, specs, lines, preview=args.preview)
    else:
        out = removal(arc, lines)
    print('\n'.join(lines))
    size = sum(len(p) for _, p in out)
    if args.dry_run:
        print(f'Dry run: {len(out)} files ({size / 1e6:.1f} MB) built, nothing written.')
        return
    commit_and_report(arc, mod_pack, out, size)
    line = write_engine_list(specs if args.cmd == 'build' else [])
    if line:
        print(line)


def commit_and_report(arc, mod_pack, out, size):
    """Snapshot the index and the mod pack size first (undo = copy the index back, truncate the pack)."""
    import shutil
    import time
    stamp = time.strftime('%Y%m%d-%H%M%S')
    snap = os.path.join(HERE, 'backup', f'data.lpkg.before-fanchars-{stamp}')
    shutil.copyfile(arc.index_path, snap)
    pack = arc.pack_path(mod_pack)
    with open(snap.replace('data.lpkg.', 'data.lpkg.53.size-'), 'w') as f:
        f.write(str(os.path.getsize(pack)))
    modtool.commit(arc, mod_pack, out)
    print(f'Wrote {len(out)} files ({size / 1e6:.1f} MB). Undo snapshot: {snap} (+ pack size file).')


if __name__ == '__main__':
    main()
