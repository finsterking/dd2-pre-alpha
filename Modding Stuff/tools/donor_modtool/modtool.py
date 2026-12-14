"""VGDD2 mod tool.

  python modtool.py card-art D-LBT04/002 my_card.png    replace a card's face (+ illustration)
  python modtool.py add-card D-PR/084 D-PR/9001 art.png --name "..."
                                                         new card cloned from an existing one
  python modtool.py give-card D-PR/9001 [--copies 4]     put copies of a card in save slot 0
  python modtool.py build-card cards/dz_bt09/ [--dry-run]
                                                         build every spec in a folder, ONE commit
  python modtool.py search-text "regex" [--jp --full]    find real cards to copy stats/abilities from
  python modtool.py show-abilities DZ-BT08/062           decode ability rows (+ choice labels)
  python modtool.py sync-bundles [--dry-run]             copy modded tables into the COMP bundles
  python modtool.py import-dd1 [--dry-run]               use Dear Days 1's 1024px card faces
  python modtool.py patch-exe / unpatch-exe              exe fix needed for 1024px card faces
  python modtool.py engine-install / engine-uninstall    engine extension (engine/dinput8.dll) for new mechanics
  python modtool.py build-icons [--dry-run]              card-text badges from icons/icons.json ({i:50}, {i:51}, ...)
  python modtool.py fix-text [--dry-run] [--remove]       typo fixes in the game's own text (text_fixes.json)
  python modtool.py set-fps [N|reset] [--draw N] [--dry-run]  EXPERIMENTAL logic/draw frame rate (scene_setting.json)
  python modtool.py build-packs [--dry-run] [--remove]   deck builder "Booster Pack" filter tiles from packs/packs.json
  python modtool.py patch cards/patches/X.json [--remove] [--dry-run --show]   change real cards (e.g. Stride costs)
  python modtool.py status                               show whether the archive is modded
  python modtool.py restore                              undo every archive mod (not saves)

Mods never touch the original pack files: replacement data goes into an extra
pack (data.lpkg.<N>, tagged with MOD_MAGIC) and only the index entries are
repointed. The pristine index is kept in modding/backup/ for `restore`.
"""
import argparse
import csv
import datetime
import json
import os
import re
import shutil
import struct
import subprocess
import sys

import importlib

import abilities
import cards
import catalog
import comp
import savedata
import tbb


class _Lazy:
    """Import a module on first use, so card building works without Pillow/pefile
    (the friend installer ships pre-rendered textures and only patches strings)."""
    def __init__(self, name):
        self._name, self._mod = name, None

    def __getattr__(self, attr):
        if self._mod is None:
            self._mod = importlib.import_module(self._name)
        return getattr(self._mod, attr)


Image, ImageChops = _Lazy('PIL.Image'), _Lazy('PIL.ImageChops')
ltxf, exepatch = _Lazy('ltxf'), _Lazy('exepatch')
from lpkg import LCD1, Archive, Entry, lcd1_pack, lcd1_unpack, path_hash

HERE = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(os.path.dirname(HERE), 'app')
DD1_APP_DIR = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'VGDD', 'app')
BACKUP_INDEX = os.path.join(HERE, 'backup', 'data.lpkg.orig')
EXE_PATH = os.path.join(os.path.dirname(HERE), 'VGDD2.exe')
BACKUP_EXE = os.path.join(HERE, 'backup', 'VGDD2.exe.orig')
PREVIEW_DIR = os.path.join(HERE, 'preview')
SAVE_PREVIEWS = True   # PNG of every rendered card texture (the installer turns this off)
# Card ids whose current choice labels may be taken by the card being built: the installer sets it to the package
# cards not built yet in this run (they all get their own package labels when their turn comes). Without it an
# in-place install over a game whose cards were numbered differently (a dev game built with build-card) stops at
# "choice label N belongs to the game or another card" (DZ-BT11.0.3, 2026-11-01).
LABEL_REUSE_IDS = set()
SAVE_BACKUP_DIR = os.path.join(HERE, 'backup', 'save')
BUNDLE_MAP = os.path.join(HERE, 'backup', 'bundle_map.json')
MANIFEST = os.path.join(HERE, 'custom_cards.json')
ABILITY_LABELS = os.path.join(HERE, 'ability_labels.json')
ABILITY_CATALOG = os.path.join(HERE, 'ability_catalog.md')


def set_home(home, game_dir):
    """Point the tool at a game folder and a folder for backups/manifest (used by the installer)."""
    g = globals()
    g['HERE'] = home
    g['APP_DIR'] = os.path.join(game_dir, 'app')
    g['EXE_PATH'] = os.path.join(game_dir, 'VGDD2.exe')
    for name, rel in (('BACKUP_INDEX', 'backup/data.lpkg.orig'), ('BACKUP_EXE', 'backup/VGDD2.exe.orig'),
                      ('PREVIEW_DIR', 'preview'), ('SAVE_BACKUP_DIR', 'backup/save'),
                      ('BUNDLE_MAP', 'backup/bundle_map.json'), ('MANIFEST', 'custom_cards.json'),
                      ('ABILITY_LABELS', 'ability_labels.json'), ('ABILITY_CATALOG', 'ability_catalog.md')):
        g[name] = os.path.join(home, *rel.split('/'))
    os.makedirs(os.path.join(home, 'backup'), exist_ok=True)
MOD_MAGIC = b'VGDDMOD1'
NBF_MAGIC = b'2NBF'

MASTER_PATH = 'table/common/cardinfo/cardinfo_new.tbb'
# card_text tables by path hash. Every column is keyed by card id; columns
# 0-3 are name, name reading, flavour text and illustrator, 4+ ability text.
TEXT_TABLES = {'jp': 0x16138098, 'en': 0x97545034, 'zh-hans': 0x272aa2b1, 'zh-hant': 0xc8e07c22}
# Column 12 of card_text is keyed by name-part id, not card id: the strings that
# '"X" in its card name' filters (filter 2, filter_value = id) look for. The game
# matches the Japanese string against Japanese card names (all 183 Japanese parts
# match real names, 17 English ones match none); both Chinese tables carry the
# Japanese strings. The unmodded game has ids 0-183.
NAME_PART_COLUMN = 12
GAME_NAME_PARTS = 184
# The game copies the parts into an array once (0x140049490) sized by the NUMBER OF NON-EMPTY strings
# (MTBL counter 0x1403c68e0), then indexes it by id (query_filter_pair 0x1400b90bf: id >= count -> NULL name ->
# wcs_copy_n 0x1403a3d85 crashes). So an empty slot shifts every later id out of range: a gap (BT11's 214-219
# after an empty 204-213, 2026-10-31) crashed the game on the first "Seal Dragon" Counter Blast check.
# Empty slots past the game's own are therefore filled with this never-matching text.
NAME_PART_FILLER = '~unused name part {}~'
# Choices ("perform one of the following", "you may ..."): an ability's choice
# select (zone 0, number 0x10004) only prompts when this table has a row for that
# ability and step; without one the choice is skipped and every option-gated
# entry with it. Row (28 bytes): u32 card id, 3 u32 reprint ids, u32 ability |
# step << 16, then 4 u16 label ids into fight_ability_select.mbb (button texts).
# Read standalone, not from the COMP bundles. The unmodded game has labels 0-150.
CHOICE_TABLE = 'table/fight/fight_ability_select.tbb'
# Tokens and markers a fight creates for each player (Dragontree x20, Infinity Eyes x20, Energy, ...):
# 7 rows of 164 bytes = u32 row number, then 10 entries of u32 card id, count, position (21 = token
# zone, 16 = ride deck), fight card type (4 = marker, 0 otherwise). Row 0 holds the cards every deck
# can use (Energy, Dragontree, Persona Shield); rows 1-6 look nation-specific. A marker card has to be
# here or the game has none to put (action 221 picks one from the token zone, zone 0x280001).
TOKEN_TABLE = 'table/fight/fight_token_card.tbb'
TOKEN_ENTRIES = 10
CHOICE_TEXT = {'jp': 'table/fight/fight_ability_select.mbb',
               'en': 'language/en/table/fight/fight_ability_select.mbb',
               'zh-hans': 'language/zhch/table/fight/fight_ability_select.mbb',
               'zh-hant': 'language/zhtw/table/fight/fight_ability_select.mbb'}
GAME_CHOICE_LABELS = 151
# Label box: what overflows is height (a 5-line label did), not width: game labels are
# short summaries, 103 of 150 on one line (up to ~70 English / ~33 Japanese characters),
# the rest mostly 2 lines broken after a comma. Keep labels to 2 lines and put '\n'
# where the line should break; these widths only catch lines that run long.
CHOICE_LINE, CHOICE_LINE_CJK = 55, 30
# Flavor text: the game's own is almost always one line of up to ~26 Japanese / ~82 English characters (99% of
# them), at most 3-4 lines; longer lines are squeezed sideways like card text, so fan flavor is broken there.
FLAVOR_LINE, FLAVOR_LINE_CJK = 82, 26
TEXTURE_PREFIXES = ('', 'language/en/', 'language/zhch/', 'language/zhtw/')
REGULATIONS = ('standard', 'vintage')
# The exe loads 84 ability tables (paths inlined in its fight-loading code, so a new
# table file would need an exe rewrite), but finds a card's rows by card id in one
# list of every loaded row (exe 0x1402f42f0). So a set with no table of its own keeps
# its real card codes and stores its rows in another set's table: this one by
# default, or the spec's "ability_table".
DEFAULT_HOST_SET = 'DZ-BT08'
# Condition kinds whose handler reads the condition's subject block (entry+0x40); only valid as
# step conditions, never as cond_kind on a cost/select/effect (found by disassembling 0x1402e3410).
SUBJECT_COND_KINDS = {95, 96, 97, 103, 104, 121, 122, 126, 127, 128, 137, 145, 149, 150, 155, 158, 161, 180, 186,
                      190, 212, 213, 215, 216, 228, 229, 231, 240, 247, 249, 259, 260, 263, 278, 279, 280, 282, 283,
                      296, 297, 324, 329, 341, 342,
                      1000, 1001, 1002, 1003, 1004, 1005, 1040, 1041,
                      1025, 1026,  # engine extension (engine/README.md; 1025/1026 = v10.6.7 DZ-BT10 source history)
                      1100,        # v10.6.30 DZ-BT11 E1: this-turn history read from the opponent's list
                      1102, 1103}  # v10.6.34 DZ-BT11 E1: this card's latest record of a type (any instance)


def game_running():
    # Raw bytes on purpose: tasklist prints in the console code page, which on non-English
    # Windows can hold bytes Python's default text codec rejects (crashed the v17 installer).
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq VGDD2.exe', '/NH'],
                             capture_output=True).stdout or b''
    except OSError:
        return False
    return b'vgdd2.exe' in out.lower()


def require_game_closed():
    if game_running():
        sys.exit('VGDD2 is running. Close the game first, then run this again.')


def is_mod_pack(path):
    if not os.path.exists(path):
        return False
    with open(path, 'rb') as f:
        return f.read(len(MOD_MAGIC)) == MOD_MAGIC


def open_for_modding():
    """Return (archive, mod pack index); creates the backup + mod pack on first use."""
    arc = Archive(APP_DIR)
    last = arc.pack_path(arc.npacks - 1)
    if is_mod_pack(last):
        return arc, arc.npacks - 1
    # The live index is unmodded, so it is the pristine one (possibly from a newer game update).
    mod_pack = arc.npacks
    path = arc.pack_path(mod_pack)
    if os.path.exists(path) and not is_mod_pack(path):
        sys.exit(f'{path} exists and is not a mod pack; refusing to overwrite it')
    os.makedirs(os.path.dirname(BACKUP_INDEX), exist_ok=True)
    shutil.copyfile(arc.index_path, BACKUP_INDEX)
    with open(path, 'wb') as f:
        f.write(MOD_MAGIC.ljust(16, b'\0'))
    arc.npacks += 1
    return arc, mod_pack


def commit(arc, mod_pack, replacements):
    """replacements: list of (entry, payload bytes as stored on disk, or Deferred from a batch)."""
    replacements = resolve(arc, replacements)
    with open(arc.pack_path(mod_pack), 'ab') as f:
        for entry, payload in replacements:
            pos = f.tell()
            pad = -pos % 16
            f.write(b'\0' * pad)
            entry.pack, entry.offset, entry.size = mod_pack, pos + pad, len(payload)
            f.write(payload)
    tmp = arc.index_path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(arc.serialize_index())
    os.replace(tmp, arc.index_path)


# --- textures -------------------------------------------------------------

def split_texture(raw):
    """2NBF payload -> (prefix bytes up to pixels, width, height, channel order)."""
    if raw[:4] != NBF_MAGIC:
        raise ValueError('not a 2NBF texture')
    dds_at = struct.unpack_from('<I', raw, 8)[0]
    dds = raw[dds_at:]
    if dds[:4] != b'DDS ':
        raise ValueError('2NBF does not wrap a DDS')
    height, width = struct.unpack_from('<II', dds, 12)
    _, _, fourcc, bits, *masks = struct.unpack_from('<8I', dds, 76)
    if fourcc or bits != 32:
        raise ValueError('only uncompressed 32-bit DDS is supported')
    shift = {0xFF: 0, 0xFF00: 1, 0xFF0000: 2, 0xFF000000: 3}
    order = [None] * 4
    for channel, mask in zip('RGBA', masks):
        order[shift[mask]] = channel
    return raw[:dds_at + 128], width, height, order


def decode(raw):
    prefix, w, h, order = split_texture(raw)
    bands = Image.frombytes('RGBA', (w, h), raw[len(prefix):len(prefix) + w * h * 4]).split()
    by_name = dict(zip(order, bands))
    return Image.merge('RGBA', [by_name[c] for c in 'RGBA'])


def encode(raw_template, image):
    prefix, w, h, order = split_texture(raw_template)
    assert image.size == (w, h)
    by_name = dict(zip('RGBA', image.split()))
    return prefix + Image.merge('RGBA', [by_name[c] for c in order]).tobytes()


def clear_transparent(image):
    alpha = image.getchannel('A')
    empty = Image.new('RGBA', image.size, (0, 0, 0, 0))
    return Image.composite(image, empty, alpha.point(lambda v: 255 if v else 0))


def build_face(original, art):
    """Fit the new card into the same rectangle (and rounded corners) as the original."""
    box = original.getchannel('A').getbbox()
    size = (box[2] - box[0], box[3] - box[1])
    fitted = art.resize(size, Image.LANCZOS)
    corners = original.getchannel('A').crop(box)
    fitted.putalpha(ImageChops.darker(fitted.getchannel('A'), corners))
    out = Image.new('RGBA', original.size, (0, 0, 0, 0))
    out.paste(fitted, box[:2])
    return clear_transparent(out)


def build_illust(original, art, crop):
    """Fill the original's soft oval mask with a crop of the new art."""
    mask = original.getchannel('A')
    box = mask.getbbox()
    size = (box[2] - box[0], box[3] - box[1])
    if crop is None:
        # Default: art above the text box (top ~65%), centred to the mask's aspect ratio.
        top_h = round(art.height * 0.65)
        crop_w = min(art.width, round(top_h * size[0] / size[1]))
        x0 = (art.width - crop_w) // 2
        crop = (x0, 0, x0 + crop_w, top_h)
    fitted = art.crop(crop).convert('RGB').resize(size, Image.LANCZOS)
    out = Image.new('RGBA', original.size, (0, 0, 0, 0))
    out.paste(fitted, box[:2])
    out.putalpha(mask)
    return clear_transparent(out)


def textures_named(arc, name):
    """All entries whose 2NBF payload wraps '<name>.dds' (one per language/size)."""
    found = []
    for e in arc.by_basename(name):
        raw = arc.read(e)
        if raw[:4] == NBF_MAGIC and raw[16:80].split(b'\0')[0].decode('ascii', 'replace').lower() == name.lower() + '.dds':
            found.append((e, raw))
    return found


# --- commands -------------------------------------------------------------

def cmd_card_art(args):
    art = Image.open(args.image).convert('RGBA')
    name = args.code.replace('/', '_')
    arc, mod_pack = open_for_modding()
    jobs = [(e, raw, 'face') for e, raw in textures_named(arc, name)]
    if not args.no_illust:
        jobs += [(e, raw, 'illust') for e, raw in textures_named(arc, name + '_ILLUST')]
    if not any(kind == 'face' for _, _, kind in jobs):
        sys.exit(f'no card face textures found for {args.code}')
    crop = tuple(int(v) for v in args.illust_crop.split(',')) if args.illust_crop else None
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    replacements = []
    for e, raw, kind in jobs:
        original = decode(raw)
        new = build_face(original, art) if kind == 'face' else build_illust(original, art, crop)
        stored = encode(raw, new)
        payload = lcd1_pack(stored) if arc.is_compressed(e) else stored
        replacements.append((e, payload))
        preview = os.path.join(PREVIEW_DIR, f'{name}_{kind}_{original.width}_{e.h1:08x}.png')
        new.save(preview)
        print(f'  {kind:6} {original.width}x{original.height} (was pack {e.pack}) -> {os.path.basename(preview)}')
    commit(arc, mod_pack, replacements)
    print(f'Replaced {len(replacements)} textures for {args.code}; data in {os.path.basename(arc.pack_path(mod_pack))}')


# --- COMP bundles -----------------------------------------------------------
# Tables such as the card list and card text are loaded from COMP bundles, not
# from their standalone index entries, so every table edit must also be
# written into each bundle that carries a copy (see comp.py).

def bundle_map():
    """{member path h1: [bundle h1, ...]} for table members of every raw COMP bundle.

    Built once from the pristine index and cached in backup/bundle_map.json.
    """
    if os.path.exists(BUNDLE_MAP):
        return {int(k): v for k, v in json.load(open(BUNDLE_MAP)).items()}
    print('Indexing COMP bundles (first run only)...')
    pristine = Archive(APP_DIR, BACKUP_INDEX if os.path.exists(BACKUP_INDEX) else None)
    out = {}
    for e in sorted(pristine.entries, key=lambda e: (e.pack, e.offset)):
        head = pristine.read_head(e, 24)
        if not comp.is_bundle(head):
            continue
        for name, _, _ in comp.directory(pristine.read_head(e, comp.directory_size(head))):
            if name.endswith(('.tbb', '.mbb')):
                out.setdefault(path_hash(name)[0], []).append(e.h1)
    pristine.close()
    with open(BUNDLE_MAP, 'w') as f:
        json.dump({str(k): v for k, v in out.items()}, f)
    return out


def bundle_updates(arc, replacements):
    """Rebuilt bundles carrying the new contents of any replaced table.

    replacements: [(entry, payload as stored)]. Returns more (entry, payload) pairs.
    """
    by_member = bundle_map()
    # Deferred tables (a batch) get their bundles once, in resolve()
    new_content = {e.h1: lcd1_unpack(payload) for e, payload in replacements
                   if e.h1 in by_member and not isinstance(payload, Deferred)}
    bundles = sorted({b for h1 in new_content for b in by_member.get(h1, [])})
    out = []
    for b in bundles:
        e = arc.by_h1(b)
        bundle = comp.Bundle(arc.read(e))
        swapped = [name for name, _ in bundle.members if path_hash(name)[0] in new_content]
        for name in swapped:
            bundle.replace(name, new_content[path_hash(name)[0]])
        out.append((e, stored(arc, e, bundle.build())))
        print(f'bundle     {b:08x}: updated {", ".join(swapped)}')
    return out


def cmd_sync_bundles(args):
    """Copy every modded table into the bundles that carry it (fixes tables modded before bundle support)."""
    if not args.dry_run:
        require_game_closed()
    arc = Archive(APP_DIR)
    last = arc.npacks - 1
    if not is_mod_pack(arc.pack_path(last)):
        sys.exit('Archive is not modded; nothing to sync.')
    by_member = bundle_map()
    modded = [(e, arc.read(e, decompress=False)) for e in arc.entries if e.pack == last and e.h1 in by_member]
    out = bundle_updates(arc, modded)
    if not out:
        print('No bundled tables are modded.')
        return
    if args.dry_run:
        print(f'Dry run: {len(out)} bundle(s) rebuilt, nothing written.')
        return out, arc
    commit(arc, last, out)
    print(f'Synced {len(out)} bundle(s) into {os.path.basename(arc.pack_path(last))}.')


# --- new cards ------------------------------------------------------------

def card_id_of(row):
    return struct.unpack_from('<I', row, 0)[0]


def card_code_of(row):
    return row[4:24].split(b'\0')[0].decode('latin1')


def ability_path(regulation, card_set):
    return f'table/fight/card_ability/{regulation}/card_ability_{card_set.lower().replace("-", "_")}.tbb'


def replace_u32(row, old, new):
    """Swap every aligned u32 equal to `old` (a card's own id) for `new`."""
    out = bytearray(row)
    hits = 0
    for off in range(0, len(out), 4):
        if struct.unpack_from('<I', out, off)[0] == old:
            struct.pack_into('<I', out, off, new)
            hits += 1
    return bytes(out), hits


def renamed_texture(raw, new_name):
    """A .tpc is a one-file 2NBF container (same layout as comp.py): header at 0,
    then one record at +16 = char name[128], u64 offset, u32 size. Only the name
    changes; the offset and size that follow it must be kept."""
    if raw[:4] != NBF_MAGIC or struct.unpack_from('<I', raw, 4)[0] != 1:
        raise ValueError('expected a single-file 2NBF texture')
    name = new_name.encode('ascii')
    if len(name) >= comp.NAME_LEN:
        raise ValueError(f'texture name {new_name} is too long')
    return raw[:16] + name.ljust(comp.NAME_LEN, b'\0') + raw[16 + comp.NAME_LEN:]


def card_textures(arc, code):
    """(path, entry, kind) for every face/illustration texture of a card."""
    card_set, num = code.split('/', 1)
    name = f'{card_set}_{num}'
    found = []
    for prefix in TEXTURE_PREFIXES:
        for size in (256, 512):
            path = f'{prefix}ui/card/{card_set}/{size}/{name}.tpc'
            if arc.by_path(path):
                found.append((path, arc.by_path(path), 'face'))
        path = f'{prefix}ui/cardillust/{card_set}/1024/{name}_ILLUST.tpc'
        if arc.by_path(path):
            found.append((path, arc.by_path(path), 'illust'))
    return found


def entry_for(arc, path):
    """The index entry for `path`, creating a new one if the path is new."""
    e = arc.by_path(path)
    if e:
        return e
    h1, h2 = path_hash(path)
    # a stock file with the same h1 but another h2 is fine (G-BT11/102 vs pack 44): every archive lookup in the exe
    # (0x1403af4f0 / archive_exists 0x1403af5d0 / 0x1403af730) bsearches h1 AND h2 (comparator 0x1403aed00)
    e = Entry(h1, h2, 0, 0, 0, 0)
    arc.entries.append(e)
    # 2026-12-11 (speed): the lookups gain the new entry (as his DZ-BT13.1.2 entry_for / addon_install's patch) instead of
    # being dropped: the rebuild after every new path was ~half of check_addon_build's 43 minutes (cProfile, lpkg.by_h1)
    if arc._by_h1 is not None and getattr(arc, '_by_key', None) is not None:
        arc._by_h1.setdefault(e.h1, e)
        arc._by_key[(e.h1, e.h2)] = e
    else:
        arc._by_h1 = None
    return e


def stored(arc, template_entry, data):
    """Store `data` the same way (compressed or raw) as the entry it replaces or copies."""
    return lcd1_pack(data) if arc.is_compressed(template_entry) else data


# --- batches: each table parsed once and built once -----------------------------------------------
# Inside a batch (stage), load_table hands every caller the same parsed table, and table_out records a
# changed table as Deferred instead of building it. resolve() (called by commit) builds each changed table
# once and updates the table bundles once. Before this, a 375-card install parsed, rebuilt and recompressed
# the card list and the four card-text tables once per card (~2.5 s per card, 2026-10-27).

class Deferred:
    """Payload of a table changed inside a batch: built (and compressed like the original) by resolve()."""
    __slots__ = ('table', 'compressed')

    def __init__(self, table, compressed):
        self.table, self.compressed = table, compressed

    def payload(self):
        data = self.table.build()
        return lcd1_pack(data) if self.compressed else data


def load_table(arc, e):
    """Parsed table of entry e. In a batch, the same object every time: whoever changes it must hand it
    back through table_out, and callers that only read it must not change it."""
    live = getattr(arc, 'live_tables', None)
    if live is None:
        return tbb.Tbb(arc.read(e))
    t = live.get(id(e))
    if t is None:
        t = live[id(e)] = tbb.Tbb(arc.read(e))
    return t


def table_out(arc, e, table):
    """(entry, payload) for a changed table; in a batch the payload is Deferred (built once by resolve)."""
    live = getattr(arc, 'live_tables', None)
    if live is None:
        return e, stored(arc, e, table.build())
    live[id(e)] = table
    return e, Deferred(table, arc.is_compressed(e))


def resolve(arc, replacements):
    """Replacements with every Deferred table built, plus the table bundles carrying those tables."""
    if not any(isinstance(p, Deferred) for _, p in replacements):
        return replacements
    by_id = {id(e): (e, p) for e, p in replacements}
    built = [(e, p.payload()) for e, p in by_id.values() if isinstance(p, Deferred)]
    for e, data in built:
        by_id[id(e)] = (e, data)
    for e, data in bundle_updates(arc, built):
        by_id[id(e)] = (e, data)
    return list(by_id.values())


_POOL = None


def _texture_pool():
    global _POOL
    if _POOL is None:
        import concurrent.futures
        _POOL = concurrent.futures.ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 1))
    return _POOL


def build_card(arc, args, art):
    """Return (list of (entry, payload), summary lines). Nothing is written."""
    donor_code, code = args.donor, args.code
    card_set, num = code.split('/', 1) if '/' in code else (None, None)
    if not card_set or not num or len(code) > 19 or not code.isascii():
        sys.exit(f'card code must look like SET/NUM (ASCII, at most 19 characters): {code}')
    lines, out = [], []

    master_e = arc.by_path(MASTER_PATH)
    master = load_table(arc, master_e)
    mt = master.sections[0]
    by_code = {card_code_of(r): i for i, r in enumerate(mt.rows)}
    by_id = {card_id_of(r): i for i, r in enumerate(mt.rows)}
    if donor_code not in by_code:
        sys.exit(f'unknown donor card {donor_code}')
    donor_row = mt.rows[by_code[donor_code]]
    donor_id = card_id_of(donor_row)

    new_id = args.id
    if new_id is None:
        if code in by_code:
            new_id = card_id_of(mt.rows[by_code[code]])
        else:
            same_set = [card_id_of(r) for r in mt.rows if card_code_of(r).startswith(card_set + '/')]
            new_id = max(same_set or [max(by_id)]) + 1
            while new_id in by_id:
                new_id += 1
    if new_id in by_id and card_code_of(mt.rows[by_id[new_id]]) != code:
        sys.exit(f'id {new_id} already belongs to {card_code_of(mt.rows[by_id[new_id]])}')
    if code in by_code and card_id_of(mt.rows[by_code[code]]) != new_id:
        sys.exit(f'{code} already exists with id {card_id_of(mt.rows[by_code[code]])}')
    replacing = code in by_code

    # 1. stats row: the donor's row with the new id and card code
    row = bytearray(donor_row)
    struct.pack_into('<I', row, 0, new_id)
    row[4:24] = code.encode('ascii').ljust(20, b'\0')
    for line in apply_stats(row, getattr(args, 'stats', None)):
        lines.append(f'stats      {line}')
    # +0x6E = the paid DLC the card belongs to (41-43, 61-68; 0 = base game). The game hides cards of a
    # DLC the player does not own (0x140276b20 -> 0x14025de80), so a copied donor id hid most fan cards
    # from players without that DLC (2026-10-24 report). Fan cards belong to no DLC.
    dlc = struct.unpack_from('<H', row, 0x6E)[0]
    if dlc:
        struct.pack_into('<H', row, 0x6E, 0)
        lines.append(f'stats      DLC id {dlc} (from {donor_code}) -> 0: shown to players without that DLC')
    lines.append(f'stats      {code} id {new_id} (copy of {donor_code} id {donor_id})'
                 + (' [updated]' if replacing else ' [new]'))
    # (the row is stored after step 2: its paragraph bytes depend on the ability rows)

    # 2. ability rows: copied from the donor's table into the new card's set table
    donor_rows, donor_reg = [], None
    for reg in REGULATIONS:
        e = arc.by_path(ability_path(reg, donor_code.split('/')[0]))
        if e:
            rows = [r for r in load_table(arc, e).sections[0].rows if card_id_of(r) == donor_id]
            if rows:
                donor_rows, donor_reg = rows, reg
                break
    if not donor_rows:  # e.g. a custom donor whose rows sit in a host table
        donor_rows = card_ability_rows(arc, donor_id, donor_code.split('/')[0])
    # a base without rows (vanilla triggers ...) gives no regulation: use the base card's own (master +0x18)
    target_reg = donor_reg or ('vintage' if struct.unpack_from('<H', donor_row, 0x18)[0] == VINTAGE else REGULATIONS[0])
    host = getattr(args, 'ability_table', None) or card_set
    target_path = ability_path(target_reg, host)
    target_e = arc.by_path(target_path)
    if target_e is None and host == card_set:
        host = DEFAULT_HOST_SET
        target_path = ability_path(target_reg, host)
        target_e = arc.by_path(target_path)
    if target_e is None:
        sys.exit(f'{target_path} does not exist: "ability_table" must name a set the game has a table for')
    if host != card_set:
        lines.append(f'ability    rows stored in {host}\'s table ({card_set} has none; the game finds rows by card id)')
    target = load_table(arc, target_e)
    t = target.sections[0]
    new_rows = []
    if getattr(args, 'abilities', None) is not None:
        for spec in args.abilities:
            if 'from' not in spec:  # ours: printed text only, not encoded yet (sets/dzbt12)
                continue
            i = len(new_rows)
            nr, notes = build_ability(arc, spec, new_id, i)
            new_rows.append(nr)
            lines += [f'ability    #{i}: {n}' for n in notes]
    else:
        for r in donor_rows:
            nr, hits = replace_u32(r, donor_id, new_id)
            new_rows.append(nr)
            lines.append(f'ability    row {struct.unpack_from("<I", nr, 4)[0]}: {hits} self-references moved to id {new_id}')
    for r in new_rows:
        need = engine_features(r)
        if need:
            lines.append(f'ability    #{abilities.get(r, "index")} needs the engine extension ({", ".join(need)})')
    for idx, ref, kind in visible_grants(new_rows):
        lines.append(f'ability    WARNING #{ref} is granted by #{idx} but is not hidden (kind {kind}): it is also active '
                     f'on its own all the time; set "kind": 0 unless that is intended')
    for w in layout_warnings(new_rows):
        lines.append(f'ability    WARNING {w}')
    t.rows = [r for r in t.rows if card_id_of(r) != new_id] + new_rows
    out.append(table_out(arc, target_e, target))
    if replacing:  # rows left in another table by an earlier build (host table or regulation changed)
        for path in sorted(ability_row_tables(arc).get(new_id, set()) - {target_path}):
            e = arc.by_path(path)
            old_t = load_table(arc, e)
            rows = old_t.sections[0].rows
            kept = [r for r in rows if card_id_of(r) != new_id]
            if len(kept) != len(rows):
                old_t.sections[0].rows = kept
                out.append(table_out(arc, e, old_t))
                lines.append(f'ability    removed {len(rows) - len(kept)} old row(s) from {path}')
    lines.append(f'ability    {len(new_rows)} row(s) -> {target_path}')

    # 1b. the stats row's paragraph kinds (own abilities; a copied card keeps the donor's, which match)
    if getattr(args, 'abilities', None) is not None:
        texts = getattr(args, 'ability_texts', None)
        if texts is not None:
            paras = [t.get('en') if t else None for t in texts]
        else:
            en = load_table(arc, arc.by_h1(TEXT_TABLES['en']))
            paras = [s.get(donor_id) if isinstance(s, tbb.Mtbl) else None for s in en.sections[4:12]]
        pk = paragraph_kinds(new_rows, paras)
        if bytes(row[0x5C:0x64]) != pk:
            lines.append(f'stats      paragraph kinds {bytes(row[0x5C:0x64]).hex(" ")} -> {pk.hex(" ")}')
        row[0x5C:0x64] = pk
    if replacing:
        mt.rows[by_code[code]] = bytes(row)
    else:
        mt.rows.append(bytes(row))
    out.append(table_out(arc, master_e, master))

    # 3. card text in every language (ability text copied from the donor)
    # flavor: '\n' = a line break of the source; long lines are broken like the game's own flavor
    nl = lambda s: abilities.markup(s, line=FLAVOR_LINE, line_cjk=FLAVOR_LINE_CJK) if s else s
    for lang, h1 in TEXT_TABLES.items():
        e = arc.by_h1(h1)
        table = load_table(arc, e)
        jp = lang == 'jp'
        name = (args.name_jp if jp and args.name_jp else args.name)
        name = (getattr(args, 'names', None) or {}).get(lang) or name   # spec "names": {"zh-hans": ..., "zh-hant": ...}
        overrides = {
            0: name,
            1: (args.reading_jp or name) if jp else name,
            2: nl(args.flavor_jp if jp and args.flavor_jp else args.flavor) or None,
            3: args.illustrator,
        }
        texts = getattr(args, 'ability_texts', None)
        if texts is not None:  # columns 4-11 hold one paragraph per ability
            for k in range(4, 12):
                i = k - 4
                if i < len(texts):
                    t = texts[i].get('jp') if jp and texts[i].get('jp') else texts[i]['en']
                    overrides[k] = abilities.markup(t) if t else None
                else:
                    overrides[k] = None
        changed = 0
        for k, sec in enumerate(table.sections):
            if not isinstance(sec, tbb.Mtbl):
                continue
            value = overrides[k] if k in overrides else sec.get(donor_id)
            in_range = sec.first <= new_id < sec.first + len(sec.strings)
            if value is not None or in_range:
                sec.set(new_id, value)
                changed += 1
        for pid, part in sorted((getattr(args, 'name_parts', None) or {}).items(), key=lambda kv: int(kv[0])):
            pid, want = int(pid), (part.get('en') if lang == 'en' else part.get(lang)) or part['jp']
            sec = table.sections[NAME_PART_COLUMN]
            have = sec.get(pid)
            if pid < GAME_NAME_PARTS and have != want:
                sys.exit(f'name part {pid} is the game\'s own "{have}"; new name parts start at {GAME_NAME_PARTS}')
            sec.set(pid, want)
            lines.append(f'name part  {lang}: {pid} = {want}')
        parts = table.sections[NAME_PART_COLUMN]   # no empty slot may sit before a used part (NAME_PART_FILLER)
        for i, s in enumerate(parts.strings):
            pid = parts.first + i
            if pid >= GAME_NAME_PARTS and not s:
                parts.set(pid, NAME_PART_FILLER.format(pid))
                lines.append(f'name part  {lang}: {pid} = (filler: no empty slot before a used part)')
        out.append(table_out(arc, e, table))
        lines.append(f'text       {lang}: {overrides[0]}')

    # 3b. labels for choice selects ("perform one of the following")
    choices = getattr(args, 'choices', None)
    if choices is None and getattr(args, 'abilities', None) is not None:
        choices = []  # own abilities and no choices given: the card has none
    c_out, c_lines = choice_updates(arc, new_id, choices, donor_id)
    out += c_out
    lines += c_lines

    # 3c. token/marker cards the fight creates for every player (spec "token")
    t_out, t_lines = token_updates(arc, new_id, getattr(args, 'token', None))
    out += t_out
    lines += t_lines

    # 4. art: one texture per size/language/illustration the donor has
    new_name = f'{card_set}_{num}'
    crop = tuple(int(v) for v in args.illust_crop.split(',')) if args.illust_crop else None
    if SAVE_PREVIEWS:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
    # spec "texture_base": clone another card's textures as the template (they only give the card's size,
    # rounded corners and illustration mask), for bases whose faces are DD1 BC7 (LTXF) imports this tool
    # cannot re-encode, e.g. the 2025 promo printings of D-BT01/063 (2026-11-01)
    tex_code = getattr(args, 'texture_donor', None) or donor_code
    textures = card_textures(arc, tex_code)
    if not textures:
        sys.exit(f'no textures found for {tex_code}')
    if any(arc.read(e)[:4] != NBF_MAGIC for _, e, _ in textures):
        sys.exit(f'{tex_code} has textures this tool cannot re-encode (DD1 LTXF faces): give the spec a '
                 f'"texture_base" (any card of the same layout with 2NBF faces, e.g. DZ-BT01/054)')
    donor_name = tex_code.replace('/', '_')
    prebuilt = getattr(args, 'textures', None)  # {new path: 2NBF bytes}, rendered ahead of time
    if prebuilt is None:
        # art = the EN printing (language/en faces); art_jp = the JP printing (the base faces, which the
        # Japanese and Chinese game languages show, and the illustration); without art_jp, art is used for all
        art_jp = Image.open(args.image_jp).convert('RGBA') if getattr(args, 'image_jp', None) else art
        illust_art = Image.open(args.illust_image).convert('RGBA') if getattr(args, 'illust_image', None) else art_jp
    art_jobs = []
    for path, e, kind in textures:
        new_path = path.replace(f'/{tex_code.split("/")[0]}/', f'/{card_set}/').replace(donor_name, new_name)
        if getattr(args, 'keep_art', False) and arc.by_path(new_path):
            continue  # data-only rebuild: this card's texture is already in the game
        target_entry = entry_for(arc, new_path)
        if prebuilt is not None:
            if new_path not in prebuilt:
                sys.exit(f'missing pre-rendered texture {new_path}')
            data = prebuilt[new_path]
        else:
            raw = arc.read(e)
            original = decode(raw)
            face_art = art if path.startswith('language/en/') else art_jp
            new = build_face(original, face_art) if kind == 'face' else build_illust(original, illust_art, crop)
            tex_name = new_name + ('_ILLUST' if kind == 'illust' else '') + '.dds'
            data = renamed_texture(encode(raw, new), tex_name)
            if SAVE_PREVIEWS:
                new.save(os.path.join(PREVIEW_DIR, f'{new_name}_{kind}_{original.width}_{target_entry.h1:08x}.png'))
        art_jobs.append((target_entry, data, arc.is_compressed(e)))  # (file reads stay on this thread)
        lines.append(f'art        {new_path}')
    # compressing the textures is half of a card's build time: zlib runs them on several cores at once
    out += zip([t for t, _, _ in art_jobs], _texture_pool().map(
        lambda job: lcd1_pack(job[1]) if job[2] else job[1], art_jobs))

    # 5. the game reads the card list and text from COMP bundles, so update those too
    out += bundle_updates(arc, out)
    return out, lines, new_id


def token_updates(arc, card_id, token):
    """Entry of card_id in the fight token table. token = {"row": 0, "count": 30, "position": 21,
    "kind": 4} (position and kind default to the token zone and marker) or None = no entry. The table
    is only rewritten when something changes."""
    e = arc.by_path(TOKEN_TABLE)
    if e is None:
        if token:
            sys.exit(f'{TOKEN_TABLE} not found')
        return [], []
    tab = load_table(arc, e)
    rows = [bytearray(r) for r in tab.sections[0].rows]
    lines, changed = [], False
    for r in rows:  # drop old entries of this card (rebuilds, a changed row)
        ents = [struct.unpack_from('<4I', r, 4 + 16 * i) for i in range(TOKEN_ENTRIES)]
        keep = [x for x in ents if x[0] != card_id]
        if len(keep) != len(ents):
            changed = True
            keep += [(0, 0, 0, 0)] * (TOKEN_ENTRIES - len(keep))
            for i, x in enumerate(keep):
                struct.pack_into('<4I', r, 4 + 16 * i, *x)
    if token:
        row_no = int(token.get('row', 0))
        r = next((r for r in rows if struct.unpack_from('<I', r, 0)[0] == row_no), None)
        if r is None and token.get('new_row'):
            # the author's DZ-BT12.2.7 (2026-11-23, Imaginary Gift cards): a row of its own, e.g. 99 = a nation no deck has
            if not rows:
                sys.exit(f'{TOKEN_TABLE} has no rows to copy the size of')
            r = bytearray(len(rows[0]))
            struct.pack_into('<I', r, 0, row_no)
            rows.append(r)
            changed = True
            lines.append(f'token      new row {row_no} in {TOKEN_TABLE}')
        if r is None:
            sys.exit(f'token row {row_no} does not exist in {TOKEN_TABLE}')
        free = next((i for i in range(TOKEN_ENTRIES) if struct.unpack_from('<I', r, 4 + 16 * i)[0] == 0), None)
        if free is None:
            sys.exit(f'token row {row_no} is full ({TOKEN_ENTRIES} entries)')
        entry = (card_id, int(token.get('count', 20)), int(token.get('position', 21)), int(token.get('kind', 4)))
        struct.pack_into('<4I', r, 4 + 16 * free, *entry)
        changed = True
        lines.append(f'token      row {row_no}: id {card_id} x{entry[1]} (position {entry[2]}, type {entry[3]})')
    if not changed:
        return [], []
    old = {struct.unpack_from('<I', r, 0)[0]: r for r in tab.sections[0].rows}
    if all(bytes(r) == old.get(struct.unpack_from('<I', r, 0)[0]) for r in rows):
        return [], []
    tab.sections[0].rows = [bytes(r) for r in rows]
    if not token:
        lines.append(f'token      removed id {card_id} from {TOKEN_TABLE}')
    return [table_out(arc, e, tab)], lines


def choice_updates(arc, new_id, choices, donor_id=None):
    """Rows (and label texts) in the choice table for card new_id.
    choices None = abilities copied from the donor, so copy its rows; otherwise a list of
    {"ability": n, "step": k, "options": [{"en": ..., "jp": ...}, ...], "label_ids": [...]}."""
    tab_e = arc.by_path(CHOICE_TABLE)
    tab = load_table(arc, tab_e)
    rows = tab.sections[0].rows
    old = {struct.unpack_from('<I', r, 16)[0]: r for r in rows if card_id_of(r) == new_id}
    kept = [r for r in rows if card_id_of(r) != new_id]
    new_rows, lines, labels = [], [], {}
    if choices is None:
        new_rows = [struct.pack('<4I', new_id, 0, 0, 0) + r[16:] for r in rows if card_id_of(r) == donor_id]
        lines += [f'choice     copied {len(new_rows)} choice row(s) from the donor'] if new_rows else []
    else:
        texts = {lang: load_table(arc, arc.by_path(p)).sections[0] for lang, p in CHOICE_TEXT.items()}
        all_used = {i for r in kept for i in struct.unpack_from('<4H', r, 20) if i}
        used = {i for r in kept if card_id_of(r) not in LABEL_REUSE_IDS
                for i in struct.unpack_from('<4H', r, 20) if i} if LABEL_REUSE_IDS else all_used
        free = max([GAME_CHOICE_LABELS, max(all_used) + 1] + [len(s.strings) for s in texts.values()])
        for c in choices:
            ability, step, opts = int(c.get('ability', 0)), int(c.get('step', 0)), c['options']
            if not 1 <= len(opts) <= 4:
                sys.exit('a choice has 1 to 4 options (one option = "you may": label it and its "don\'t")')
            key = ability | step << 16
            if c.get('label_ids'):
                ids = [int(i) for i in c['label_ids']]
            elif key in old:  # rebuilding: keep the labels this card already has
                ids = [i for i in struct.unpack_from('<4H', old[key], 20) if i]
            else:
                ids = []
            while len(ids) < len(opts):
                ids.append(free)
                free += 1
            ids = ids[:len(opts)]
            for i in ids:
                if i < GAME_CHOICE_LABELS or i in used:
                    sys.exit(f'choice label {i} belongs to the game or another card; pick {free} or higher')
            for i, opt in zip(ids, opts):
                for lang in CHOICE_TEXT:  # Chinese falls back to English, as the card text does
                    labels.setdefault(lang, {})[i] = abilities.markup(
                        opt.get(lang) or opt['en'], line=CHOICE_LINE, line_cjk=CHOICE_LINE_CJK)
            padded = ids + [0] * (4 - len(ids))
            new_rows.append(struct.pack('<5I4H', new_id, 0, 0, 0, key, *padded))
            lines.append(f'choice     ability #{ability} step {step}: labels {ids}')
    out = []
    if sorted(old.values()) != sorted(new_rows):
        tab.sections[0].rows = kept + new_rows
        out.append(table_out(arc, tab_e, tab))
        if not new_rows:
            lines.append(f'choice     removed {len(old)} stale choice row(s)')
    for lang, sec_labels in labels.items():
        e = arc.by_path(CHOICE_TEXT[lang])
        t = load_table(arc, e)
        for i, text in sec_labels.items():
            t.sections[0].set(i, text)
        out.append(table_out(arc, e, t))
    return out, lines


NATIONS = {'dragon empire': 1, 'dark states': 2, 'brandt gate': 3, 'keter sanctuary': 4, 'stoicheia': 5,
           'lyrical monasterio': 6,
           # vintage (original series) cards: read off BT01-BT09 (Dragon Empire is 1 there too; EB02's
           # Bermuda Triangle cards carry 6)
           'united sanctuary': 11, 'star gate': 12, 'dark zone': 13, 'magallanica': 14, 'zoo': 15}


NATION_NAMES = {v: k.title() for k, v in NATIONS.items()}
VINTAGE = 2   # master +0x18 low half: 1 standard, 2 vintage


def card_place(row):
    """Where the deck builder lists a card: 'Keter Sanctuary', or 'Vintage | Royal Paladin' (clan filter)."""
    nation = struct.unpack_from('<I', row, 0x1C)[0]
    where = NATION_NAMES.get(nation, f'nation {nation}')
    if struct.unpack_from('<H', row, 0x18)[0] == VINTAGE:
        clan = struct.unpack_from('<I', row, 0x2C)[0]
        where = f'Vintage | {CLAN_NAMES.get(clan, f"clan {clan}")} ({where})'
    return where


def where_to_find(arc, code):
    """'Find it in the deck builder: Keter Sanctuary | Grade 2 | "Name" | D-PR/9002' for a card."""
    row = next((r for r in master_rows(arc) if card_code_of(r) == code), None)
    if row is None:
        return f'{code} is not in the game data'
    cid = card_id_of(row)
    name = tbb.Tbb(arc.read(arc.by_h1(TEXT_TABLES['en']))).sections[0].get(cid)
    power = struct.unpack_from('<I', row, 0x48)[0]
    return (f'Find it in the deck builder: {card_place(row)} | Grade {row[0x3D]} | '
            f'"{name}" | {code} ({power} power)')


def cmd_my_cards(_args):
    arc = Archive(APP_DIR)
    manifest = json.load(open(MANIFEST, encoding='utf-8')) if os.path.exists(MANIFEST) else {}
    if not manifest:
        print('No custom cards yet.')
    for code in manifest:
        print(where_to_find(arc, code).replace('Find it in the deck builder: ', ''))


# Master-row bytes besides the verified stats (read off DZ-BT08 rows; copy them from a base when unsure):
# 0x3C card type (1 unit, 2 trigger, 4 order, 7 blitz, 8 set order), 0x3E skill icon (1 boost, 2 intercept,
# 3 twin drive), 0x3F persona ride (1 = has it; every DZ grade 3 unit so far), 0x40 rarity (1 C .. 5 RRR),
# u32 0x30 race id (+ u32 0x34 second race) = index into language/en/table/common/common.mbb section 9
# (57 Human, 42 Demon, 56 Battleroid, 94 Unison Dragon = wiki "Drago-Unison"); filter 7 in abilities = race.
# u16 0x42 trigger type (1 critical, 2 draw, 4 heal, 6 stand; read off BT09/TD05 triggers, 0 on non-triggers).
# FIGHTER ICONS (his DZ-BT13.3.0 modtool, DZ-SS13 / DZ-SS14 start decks): master u32 0x38 (race3) holds the icon as a race id
# of its own (common.mbb section 9: 127 Aichi Icon, 128 Kai Icon); filter 7 reads all three race slots.
FIGHTER_ICONS = {'aichi': 127, 'kai': 128}
FIGHTER_ICON_NAMES = {v: k.title() for k, v in FIGHTER_ICONS.items()}


def fighter_icon(value):
    """Spec 'fighter_icon' value -> race id: "Aichi" / "Kai" (any case, "Aichi icon" too), a number, or 0 = none."""
    if isinstance(value, int) or str(value).strip().isdigit():
        return int(value)
    key = str(value).strip().lower().removesuffix(' icon').strip()
    if key not in FIGHTER_ICONS:
        sys.exit(f'unknown fighter icon {value!r} (use one of: {", ".join(k.title() for k in FIGHTER_ICONS)}, '
                 f'or a race id; 0 = none)')
    return FIGHTER_ICONS[key]


RAW_STATS = {'type': (0x3C, 'B'), 'skill': (0x3E, 'B'), 'persona': (0x3F, 'B'), 'rarity': (0x40, 'B'), 'race': (0x30, 'I'), 'race2': (0x34, 'I'),
             'race3': (0x38, 'I'),   # third race (filter 7 reads all three, vgsim carddb races); Super Buddyfight cards use it
             'trigger': (0x42, 'H'),
             'critical': (0x50, 'I'),   # u32 printed critical (his DZ-BT12.3.0 modtool: Monster Strike's Golden Egg D-TB02/066 = 0)
             'trigger_power': (0x44, 'I'),   # u32 trigger power: 10000 on every retail trigger, 100000000 on Over triggers
             # u8 0x64 max copies in a deck when not 4 (0 = the usual 4): 16 on the 6 real 16-copy cards
             # (D-BT03/094, DZ-BT07/116 ...), 1 on 51 one-per-deck cards (DZ-SS01/001 ...). Checked 2026-10-31.
             'deck_limit': (0x64, 'B'),
             'ace_unit': (0x68, 'B'),   # u8 Ace Unit flag, one per deck (his DZ-BT14.0.0 modtool: DZ-BT14/EX11 Yakuza; adopt-1400 port)
             'regalis': (0x6D, 'B'),   # u8 Regalis Piece flag (his DZ-BT13.0.3 modtool; adopt-13-b 2026-11-28 port)
             # u32 0x54 = 1 on every card with "{CONT}:Sentinel" (all 114 real ones, 0 on the 8002 others; checked
             # 2026-11-02): the deck builder's "up to four Sentinels" counts this, not the ability row. Copied from the
             # base, so a sentinel built on a non-sentinel base needs "sentinel": 1 (2025 promo D-PR/1107 had 0).
             'sentinel': (0x54, 'I')}
# u32 0x2C clan icon (0 = none). Copied from the base card, so a card printed with a clan needs "clan" in
# its stats (Glory Maker's "a vanguard with only one clan" failed on DZ-BT09/008 without it). Names
# identified from the real cards carrying each value; filter 16 / history filter 16 = clan.
CLANS = {'royal paladin': 2, 'oracle think tank': 3, 'angel feather': 4, 'shadow paladin': 5, 'gold paladin': 6,
         'genesis': 7, 'kagero': 8, 'nubatama': 9, 'tachikaze': 10, 'murakumo': 11, 'narukami': 12,
         'nova grappler': 13, 'dimension police': 14, 'link joker': 15, 'spike brothers': 16,
         'dark irregulars': 17, 'pale moon': 18, 'gear chronicle': 19, 'granblue': 20, 'bermuda triangle': 21,
         'aqua force': 22, 'megacolony': 23, 'great nature': 24, 'neo nectar': 25}
CLAN_NAMES = {v: k.title() for k, v in CLANS.items()}
# u32 0x58 attack animation = eAttackType (the eAttackType_* strings in VGDD2.exe, in enum order; 0-147).
# Copied from the base card like every other stat. Full list with example cards: attack_types.md.
ATTACK_TYPES = (
    'None', 'Slash', 'Slash_Light', 'Slash_Dark', 'Slash_Flame', 'Slash_BlueFlame', 'Slash_Thunder',
    'Slash_Wind', 'Slash_Water', 'BigSlash', 'BigSlash_Light', 'BigSlash_Dark', 'BigSlash_Flame',
    'BigSlash_BlueFlame', 'BigSlash_Thunder', 'BigSlash_Wind', 'BigSlash_Water', 'CrossSlash',
    'CrossSlash_Light', 'CrossSlash_Dark', 'CrossSlash_Flame', 'CrossSlash_Thunder', 'CrossSlash_Wind',
    'CrossSlash_Water', 'Thrust', 'Thrust_Light', 'Thrust_Dark', 'Thrust_Flame', 'Thrust_Thunder',
    'Thrust_Water', 'BowArrow', 'BowArrow_Light', 'BowArrow_Dark', 'BowArrow_Flame', 'BowArrow_Wind', 'Claw',
    'Claw_Light', 'Claw_Dark', 'Claw_Flame', 'Claw_BlueFlame', 'Claw_BlueThunder', 'Claw_Wind', 'Fang',
    'Fang_Light', 'Fang_Dark', 'CrossClaw', 'CrossClaw_Light', 'CrossClaw_Dark', 'CrossClaw_Flame',
    'CrossClaw_Wind', 'Punch', 'Kick', 'Tackle', 'Hammer', 'RugbyBall', 'Whip', 'Gun', 'MachineGun',
    'Grenades', 'ChemicalExplosion', 'Missile', 'MissileAndLaser', 'Beam', 'Beam_Red', 'Beam_Blue',
    'Beam_Green', 'Beam_Purple', 'BigBeam', 'BigBeam_Yellow', 'BigBeam_Blue', 'BigBeam_Green', 'BigBeam_Red',
    'BeamSlash', 'BeamSlash_Red', 'BeamSweepStrafing_Cool', 'BeamSweepStrafing_Warm', 'FireBall',
    'FireBall_Blue', 'FireBall_Dark', 'FlameRadiation', 'FlameRadiation_Blue', 'FlameRadiation_Dark',
    'FirePillar', 'FirePillar_Blue', 'FirePillar_Dark', 'SmallFireBall', 'SmallFireBall_Blue',
    'SmallFireBall_Dark', 'WildFire', 'WildFire_Blue', 'WildFire_Dark', 'WaterGun', 'Geyser', 'TidalWave',
    'Bubble', 'IceBreath', 'IceBlock', 'IceCone', 'IceNeedle', 'WhirlWind', 'Cyclone', 'GustWind', 'Storm',
    'DownBurst', 'ThunderBreath', 'ThunderBreath_Blue', 'ThunderBolt', 'ThunderBolt_Blue', 'ThunderBlade',
    'ThunderBlade_Blue', 'Discharge', 'Discharge_Blue', 'BigThunderBolt', 'BigThunderBolt_Blue', 'LightMagic',
    'MagicCircle', 'AerialMagicCircle', 'BigMagic', 'DarkMagic', 'DarkFlame', 'DarkBullet', 'Dependency',
    'DarkSpike', 'DarkMagicCircle', 'LeafCutter', 'Plant', 'FlowerGarden', 'Sound1', 'Sound2', 'SoundFlower1',
    'SoundFlower2', 'BalloonCharge', 'Pumpkin', 'EasterEgg', 'AnimalPowStamp', 'Meteorite', 'HeartMeteorite',
    'CrackGround', 'BlackRing', 'BlackBlade', 'BlackThunder', 'BlackSpear', 'BlackBowArrow',
    'BlackChemicalExplosion', 'Handcuffs_Green', 'Handcuffs_Blue', 'Shuriken', 'StarMeteorite'
)


def attack_type(value):
    """Spec 'attack' value -> eAttackType number: a number, or a name such as "BigSlash_Flame" / "bigslash flame"."""
    if isinstance(value, int) or str(value).strip().isdigit():
        n = int(value)
    else:
        key = str(value).strip().lower().replace(' ', '_').replace('-', '_')
        n = next((i for i, a in enumerate(ATTACK_TYPES) if a.lower() == key), None)
        if n is None:
            sys.exit(f'unknown attack animation {value!r} (see attack_types.md for the 148 names / ids)')
    if not 0 <= n < len(ATTACK_TYPES):
        sys.exit(f'attack animation {n} out of range 0-{len(ATTACK_TYPES) - 1}')
    return n


def apply_stats(row, stats):
    """Stats row fields (verified): nation u32 @0x1C, grade u8 @0x3D, power @0x48, shield @0x4C, clan u32
    @0x2C; plus RAW_STATS."""
    out = []
    for key, value in (stats or {}).items():
        if key in ('nation', 'nation2'):   # u32 0x20 = second nation of a two-nation card (his DZ-BT13.0.3 modtool)
            value = NATIONS[value.lower()] if isinstance(value, str) else int(value)
            struct.pack_into('<I', row, 0x1C if key == 'nation' else 0x20, value)
        elif key == 'clan':
            if isinstance(value, str) and value.lower() not in CLANS and not value.strip().isdigit():
                sys.exit(f'unknown clan {value!r} (use one of: {", ".join(CLANS)}, or a number; 0 = none)')
            value = CLANS[value.lower()] if isinstance(value, str) and value.lower() in CLANS else int(value)
            struct.pack_into('<I', row, 0x2C, value)
        elif key == 'attack':
            value = attack_type(value)
            struct.pack_into('<I', row, 0x58, value)
            value = f'{value} {ATTACK_TYPES[value]}'
        elif key == 'fighter_icon':   # his DZ-BT13.3.0 modtool (adopt-13.3.1 port): the icon = race3 (0x38) 127 Aichi / 128 Kai
            value = fighter_icon(value)
            struct.pack_into('<I', row, 0x38, value)
            value = f'{value} {FIGHTER_ICON_NAMES.get(value, "race " + str(value))} icon' if value else '0 (none)'
        elif key == 'grade':
            row[0x3D] = int(value)
        elif key in ('power', 'shield'):
            struct.pack_into('<I', row, 0x48 if key == 'power' else 0x4C, int(value))
        elif key in RAW_STATS:
            off, fmt = RAW_STATS[key]
            struct.pack_into('<' + fmt, row, off, _value(value))
        else:
            sys.exit(f'unknown stat {key!r} (use nation, nation2, grade, power, shield, clan, attack, fighter_icon, {", ".join(RAW_STATS)})')
        out.append(f'{key} = {value}')
    return out


def _value(v):
    return int(v, 0) if isinstance(v, str) else int(v)


# Master bytes 0x5C..0x63 (notes used to call them "tags"): the ability kind of each text paragraph
# (1 CONT, 2 AUTO, 3 ACT, 4 order, 5 trigger, 6 persona/name ability (keyword 10), 8 stride; 0 = none
# and every byte past the last paragraph). The game matches an ability to its paragraph with them when
# it creates the ability (0x1402f4850 from 0x1402f4da0): its own number if that paragraph's byte equals
# the row kind, else the first paragraph of that kind, else 0. The ability panel shown when an ability
# activates (FightCardSelectUI) and the granted-ability box print that paragraph. Real cards: byte =
# kind of row p for 9,133 of 9,318 paragraphs. Copied from the base card they made fan cards show the
# wrong ability (DZ-BT09/015's ACT showed its AUTO text, 001's AUTOs its ACT text, ...).
PARA_ICON_KINDS = {'AUTO': 2, 'CONT': 1, 'ACT': 3}


def paragraph_kinds(rows, paragraphs):
    """The 8 master bytes for ability rows `rows` and text `paragraphs` (EN, markup or game text)."""
    by_index = {abilities.get(r, 'index'): r for r in rows}
    out = bytearray(8)
    for p, text in enumerate(paragraphs[:8]):
        if not text:
            break                                  # the game counts paragraphs up to the first gap
        r = by_index.get(p)
        kind = abilities.get(r, 'kind') if r is not None else 0
        if kind and abilities.get(r, 'keyword') == 10:
            kind = 6
        if not kind:                               # no visible row for it: go by the paragraph's icon
            m = re.match(r'\s*\{(AUTO|CONT|ACT)\}', text)
            if m:
                kind = PARA_ICON_KINDS[m.group(1)]
            elif text.startswith('') and len(text) > 1:
                kind = {1: 2, 2: 1, 3: 3}.get(ord(text[1]), 0)
        out[p] = kind
    return bytes(out)


def _entry_ref(text):
    """'steps[0].effects[1]' -> (step, name, index)."""
    m = re.fullmatch(r'steps\[(\d)\]\.(conditions|costs|selects|effects)\[(\d)\]', text)
    if not m:
        sys.exit(f'expected steps[k].conditions|costs|selects|effects[i], got {text!r}')
    return int(m.group(1)), m.group(2), int(m.group(3))


GB_KEYWORDS = {15: 1, 16: 2, 31: 3}   # header keyword -> Generation Break N (exe gate 0x140169670 counts the VC G unit + face-up G zone)


def _gb_single_gate(row, notes):
    """g-gaps-9 2026-11-30 (commander: ONE shared rule for every set): a header GB N keyword plus a step condition kind 7 on
    0x470002 (face-up cards in the G zone, VC G unit NOT counted) with count N is a second, stricter GB gate (Super import of
    their cond 699; the ability waited one Stride longer than printed). The keyword replaces it: that condition -> kind 0 (true).
    Skipped when the step ORs conditions (count_compare high half 2), where a true entry would change the logic."""
    n = GB_KEYWORDS.get(abilities.get(row, 'keyword'))
    if not n:
        return row
    for k in range(abilities.STEPS):
        cnt = abilities.get(row, f'steps[{k}].conditions_count')
        if any(abilities.get(row, f'steps[{k}].conditions[{i}].count_compare') >> 16 == 2 for i in range(cnt)):
            continue
        for i in range(cnt):
            c = f'steps[{k}].conditions[{i}]'
            if (abilities.get(row, c + '.kind') == 7 and abilities.get(row, c + '.zone') == 0x470002
                    and abilities.get(row, c + '.count') == n):
                join = abilities.get(row, c + '.count_compare') & ~0xFFFF   # keep the AND join to the next condition
                for f, v in (('kind', 0), ('zone', 0), ('count', 0), ('count_compare', join)):
                    row = abilities.put(row, f'{c}.{f}', v)
                notes.append(f'GB{n} single gate: {c} (face-up G zone >= {n}) -> true')
    return row


def _cc_on_selected(row, notes):
    """g-gaps-9 2026-11-30: Counter Charge (action 6) on target 1 (the player) + amount N does nothing in the exe: the action-6
    case (0x1402f5208 -> 0x1402fac40) builds FightActCounterCharge from the resolved target list ONLY and never reads the
    amount (action 5 draw / 7 Soul Charge read it via 0x1402f6780). Retail (210 rows) chooses N face-down damage cards first: a
    select 0x70003 number N<<16 | 1 (retail: 210 rows, all CC1 = 0x10001), effect target 0x1b0000 + select index. Rewritten here for every set (Super imports)."""
    for k in range(abilities.STEPS):
        for i in range(abilities.get(row, f'steps[{k}].effects_count')):
            e = f'steps[{k}].effects[{i}]'
            if abilities.get(row, e + '.action') != 6 or abilities.get(row, e + '.target') != 1:
                continue
            s = abilities.get(row, f'steps[{k}].selects_count')
            if s >= 3:
                sys.exit(f'{e}: Counter Charge on the player in a step with 3 selects: by hand')
            n = abilities.get(row, e + '.amount') or 1
            row = abilities.put(row, f'steps[{k}].selects_count', s + 1)
            row = abilities.put(row, f'steps[{k}].selects[{s}].zone', 0x70003)
            row = abilities.put(row, f'steps[{k}].selects[{s}].number', n << 16 | 1)   # count N, mode 1 (mode 2 = a call's circle pick)
            for c in ('.cond_kind', '.cond_count'):   # card-fixer 2026-12-02 (Tara G-BT13/018): an option's CC picks only on that option (retail D-BT03/105)
                row = abilities.put(row, f'steps[{k}].selects[{s}]' + c, abilities.get(row, e + c))
            row = abilities.put(abilities.put(row, e + '.target', (0x1B + s) << 16), e + '.amount', 0)
            notes.append(f'CC{n}: {e} target 1 -> select {s} of {n} face-down damage')
    return row


def build_ability(arc, spec, new_id, index):
    """One ability row from a spec:
      from     "CODE#n"                 start from that real ability (required)
      steps    {"1": "CODE#n:k"}        replace whole step 1 with step k of another ability
      entries  {"steps[0].effects[2]": "CODE#n:steps[0].effects[1]"}
                                        copy one condition/cost/select/effect entry from another ability
      set      {"steps[0].effects[1].amount": 10000, ...}   change named fields (see ability_catalog.md)
    Counts (steps, *_count) are raised automatically to cover copied steps/entries."""
    src_id, row = find_ability(arc, spec['from'])
    row = abilities.retarget(row, src_id, new_id)
    notes = [f'from {spec["from"]}']
    for k, ref in (spec.get('steps') or {}).items():
        sref, _, sk = ref.rpartition(':')
        sid, srow = find_ability(arc, sref)
        srow = abilities.retarget(srow, sid, new_id)
        row = abilities.with_step(row, int(k), abilities.step(srow, int(sk)))
        notes.append(f'step {k} <- {ref}')
    for dst, ref in (spec.get('entries') or {}).items():
        sref, _, spath = ref.partition(':')
        sid, srow = find_ability(arc, sref)
        srow = abilities.retarget(srow, sid, new_id)
        dk, dname, di = _entry_ref(dst)
        sk, sname, si = _entry_ref(spath)
        if dname != sname:
            sys.exit(f'cannot copy a {sname} entry into {dname}')
        d0, d1 = abilities.entry_range(dk, dname, di)
        s0, s1 = abilities.entry_range(sk, sname, si)
        # effect slot 0 starts with the count; copy only the matching tail
        span = min(d1 - d0, s1 - s0)
        row = row[:d1 - span] + srow[s1 - span:s1] + row[d1:]
        count = f'steps[{dk}].{dname}_count'
        if abilities.get(row, count) < di + 1:
            row = abilities.put(row, count, di + 1)
        if abilities.get(row, 'steps') < dk + 1:
            row = abilities.put(row, 'steps', dk + 1)
        notes.append(f'{dst} <- {ref}')
    for path in spec.get('clear') or []:  # blank whole steps or single entries, then fix the counts
        m = re.fullmatch(r'steps\[(\d)\]', path)
        if m:
            row = abilities.with_step(row, int(m.group(1)), bytes(abilities.STEP_SIZE))
            last = max([k + 1 for k in range(abilities.STEPS) if any(abilities.step(row, k))] or [0])
            row = abilities.put(row, 'steps', last)
        else:
            k, name, i = _entry_ref(path)
            a, b = abilities.entry_range(k, name, i)
            row = row[:a] + bytes(b - a) + row[b:]
            used = [j for j in range(abilities.SLOTS)
                    if struct.unpack_from('<I', row, abilities.entry_range(k, name, j)[0])[0]]
            row = abilities.put(row, f'steps[{k}].{name}_count', max(used) + 1 if used else 0)
        notes.append(f'clear {path}')
    if spec.get('steps') and 'steps' not in (spec.get('set') or {}):
        row = abilities.put(row, 'steps', max(abilities.get(row, 'steps'), abilities.used_steps(row)))
    for path, v in (spec.get('set') or {}).items():
        row = abilities.put(row, path, _value(v))
        notes.append(f'set {path} = {v}')
    row = _cc_on_selected(_gb_single_gate(row, notes), notes)
    row = abilities.put(abilities.put(row, 'card_id', new_id), 'index', index)
    # every entry carries (card, ability number, step, position); fix them for where the copies now sit
    row = abilities.normalize_owner(abilities.tidy(row), new_id, index)
    # Entry-level conditions (cond_kind on costs/selects/effects) are evaluated without a subject
    # block; these kinds read it and would dereference null (wrapper 0x1402df430). No real row does.
    for k in range(abilities.STEPS):
        for part in ('costs', 'selects', 'effects'):
            for i in range(abilities.get(row, f'steps[{k}].{part}_count')):
                ck = abilities.get(row, f'steps[{k}].{part}[{i}].cond_kind') & 0xFFFF
                if ck in SUBJECT_COND_KINDS:
                    sys.exit(f'{spec["from"]}: steps[{k}].{part}[{i}].cond_kind {ck} reads a subject block, which '
                             'entry-level conditions do not have (would crash); use it as a step condition instead')
    return row, notes


def give_copies(code, copies, slot=0):
    return give_copies_many({code: copies}, slot)


def give_copies_many(wanted, slot=0, at_least=False):
    """Set {card code: copies} in a save slot: one backup, one write. at_least: only raise counts (a card the
    player already has more copies of keeps them); nothing is written when every card already has enough."""
    arc = Archive(APP_DIR)
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(arc)}
    paths = savedata.save_paths(slot)
    save = savedata.SaveFile(paths[0])
    if at_least:
        have = {r[1]: r[2] for r in save.collection()}
        wanted = {c: n for c, n in wanted.items() if have.get(ids[c], 0) < n}
        if not wanted:
            return f'every card already has enough copies in save slot {slot}'
    backup = os.path.join(SAVE_BACKUP_DIR, datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    os.makedirs(backup, exist_ok=True)
    for p in paths:
        if os.path.exists(p):
            shutil.copy2(p, backup)
    results = {code: save.set_card(ids[code], copies) for code, copies in wanted.items()}
    data = save.to_bytes()
    for p in paths:
        with open(p + '.tmp', 'wb') as f:
            f.write(data)
        os.replace(p + '.tmp', p)
    owned = {r[1]: r[2] for r in savedata.SaveFile(paths[0]).collection()}
    assert all(owned.get(ids[c]) == n for c, n in wanted.items())
    if len(wanted) == 1:
        (code, copies), = wanted.items()
        return f'{results[code]} {copies}x {code} (id {ids[code]}) in save slot {slot}; previous save backed up to {backup}'
    return f'set copies of {len(wanted)} cards in save slot {slot}; previous save backed up to {backup}'


def stage(arc):
    """Make built-but-unwritten files readable through `arc`, so a batch can build card after
    card on top of each other and write everything in one commit. Returns (pending, add)."""
    pending = {}
    read, head = arc.read, arc.read_head
    arc.live_tables = {}  # parsed tables shared by the whole batch (load_table / table_out)

    def staged_read(e, decompress=True):
        if id(e) in pending:
            data = pending[id(e)][1]
            if isinstance(data, Deferred):
                return data.table.build() if decompress else data.payload()
            return lcd1_unpack(data) if decompress else data
        return read(e, decompress)

    def staged_head(e, n):
        if id(e) not in pending:
            return head(e, n)
        data = pending[id(e)][1]
        if isinstance(data, Deferred):  # is_compressed() only needs the magic: no build for that
            magic = LCD1 if data.compressed else b'TBB1'
            return magic[:n] if n <= len(magic) else data.payload()[:n]
        return data[:n]

    def add(out):
        for e, payload in out:
            pending[id(e)] = (e, payload)
            if not isinstance(payload, Deferred):
                arc.live_tables.pop(id(e), None)  # replaced by bytes: a parsed copy would be stale
        arc.__dict__.pop('_all_ability_rows', None)  # card_ability_rows cache is now stale
    arc.read, arc.read_head = staged_read, staged_head
    return pending, add


def load_spec(path):
    """Card spec .json -> (spec, build namespace)."""
    spec_dir = os.path.dirname(os.path.abspath(path))
    spec = json.load(open(path, encoding='utf-8'))
    for key in ('code', 'base', 'name', 'art'):
        if key not in spec:
            sys.exit(f'{path}: missing "{key}"')
    ns = argparse.Namespace(
        donor=spec['base'], code=spec['code'], image=os.path.join(spec_dir, spec['art']), name=spec['name'],
        name_jp=spec.get('name_jp'), reading_jp=spec.get('reading_jp'), flavor=spec.get('flavor', ''),
        flavor_jp=spec.get('flavor_jp'), names=spec.get('names'),
        illustrator=spec.get('illustrator', 'Fan mod'), id=spec.get('id'),
        illust_crop=spec.get('illust_crop'), stats=spec.get('stats'), name_parts=spec.get('name_parts'),
        texture_donor=spec.get('texture_base'),
        choices=spec.get('choices'), ability_table=spec.get('ability_table'), token=spec.get('token'),
        illust_image=os.path.join(spec_dir, spec['illust_art']) if spec.get('illust_art') else None,
        image_jp=os.path.join(spec_dir, spec['art_jp']) if spec.get('art_jp') else None,
        abilities=[a for a in spec['abilities']] if 'abilities' in spec else None,
        ability_texts=[{'en': a.get('text'), 'jp': a.get('text_jp')} for a in spec['abilities']] if 'abilities' in spec else None)
    return spec, ns


def spec_paths(items):
    """Spec files from file and folder arguments (a folder means every *.json in it, sorted)."""
    paths = []
    for item in items:
        if os.path.isdir(item):
            paths += sorted(os.path.join(item, f) for f in os.listdir(item) if f.endswith('.json'))
        else:
            paths.append(item)
    return paths


def cmd_build_card(args):
    """Build cards from JSON specs (see cards/README.md). Several specs (or a folder) are built
    on top of each other and written in ONE commit: one copy of each rewritten table in the
    mod pack instead of one per card (~20 MB each), one save backup."""
    paths = spec_paths([args.spec] if isinstance(args.spec, str) else args.spec)
    if not paths:
        sys.exit('no card specs given')
    loaded = [(p, *load_spec(p)) for p in paths]
    codes = [s['code'] for _, s, _ in loaded]
    pinned = [s['id'] for _, s, _ in loaded if s.get('id')]
    for what, values in (('card code', codes), ('pinned id', pinned)):
        dup = sorted({v for v in values if values.count(v) > 1})
        if dup:
            sys.exit(f'the same {what} is used by more than one spec: {dup}')
    if not args.dry_run:
        require_game_closed()
        arc, mod_pack = open_for_modding()
    else:
        arc, mod_pack = Archive(APP_DIR), None
    pending, add = stage(arc)
    built = []
    for path, spec, ns in loaded:
        ns.keep_art = getattr(args, 'keep_art', False)
        out, lines, new_id = build_card(arc, ns, Image.open(ns.image).convert('RGBA'))
        add(out)
        built.append((path, spec, new_id))
        if len(loaded) > 1:
            print(f'--- {spec["code"]} (id {new_id}) {spec["name"]}')
            lines = [l for l in lines if not l.startswith(('art ', 'name part', 'stats      nation', 'stats      grade'))]
        print('\n'.join(lines))
    replacements = resolve(arc, list(pending.values()))
    if args.dry_run:
        if getattr(args, 'show', False):  # decode what was built, as show-abilities would after installing
            labels = load_labels()
            choice_tab = tbb.Tbb(arc.read(arc.by_path(CHOICE_TABLE))).sections[0].rows
            msgs = tbb.Tbb(arc.read(arc.by_path(CHOICE_TEXT['en']))).sections[0]
            for _, spec, new_id in built:
                print(f'=== {spec["code"]} (id {new_id}) {spec["name"]}')
                for r in sorted(card_ability_rows(arc, new_id, spec['code'].split('/')[0]), key=lambda r: abilities.get(r, 'index')):
                    print(f'  ability #{abilities.get(r, "index")}')
                    for line in abilities.describe(r, labels, show_raw=False):
                        print('    ' + line)
                for r in choice_tab:
                    if card_id_of(r) == new_id:
                        key, *label_nums = struct.unpack_from('<I4H', r, 16)
                        text = ' | '.join(abilities.plain((msgs.get(i) or '').replace('', ' ')) for i in label_nums if i)
                        print(f'  choice: ability #{key & 0xffff} step {key >> 16}: {text}')
        print(f'Dry run: {len(built)} card(s), {len(replacements)} files built, nothing written.')
        for _, spec, _ in built:
            stats = spec.get('stats') or {}
            nation = NATIONS.get(str(stats.get('nation', '')).lower()) or (stats['nation'] if isinstance(stats.get('nation'), int) else None)
            where = (f'{NATION_NAMES.get(nation)}{" | Grade " + str(stats["grade"]) if "grade" in stats else ""}' if nation
                     else f'same nation and grade as {spec["base"]}')
            if stats.get('clan'):
                where += f' | clan {stats["clan"]}'
            print(f'  {spec["code"]}: {where}')
        if len(built) == 1:
            return replacements, arc, built[0][2]
        return
    commit(arc, mod_pack, replacements)
    manifest = json.load(open(MANIFEST, encoding='utf-8')) if os.path.exists(MANIFEST) else {}
    now = datetime.datetime.now().isoformat(timespec='seconds')
    for path, spec, new_id in built:
        manifest[spec['code']] = {'id': new_id, 'spec': os.path.abspath(path), 'name': spec['name'], 'added': now}
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f'Built {len(built)} card(s); {len(replacements)} files written to {os.path.basename(arc.pack_path(mod_pack))}.')
    wanted = {spec['code']: int(spec['copies']) for _, spec, _ in built if spec.get('copies')}
    if wanted and not getattr(args, 'no_copies', False):
        print(give_copies_many(wanted))
    fresh = Archive(APP_DIR)
    for _, spec, _ in built:
        print(where_to_find(fresh, spec['code']))


def removal_updates(arc, code):
    """Replacements that take a custom card out of the game data; also drops its texture entries."""
    manifest = json.load(open(MANIFEST, encoding='utf-8')) if os.path.exists(MANIFEST) else {}
    if code not in manifest:
        sys.exit(f'{code} is not one of your custom cards (see custom_cards.json); refusing to remove it')
    pristine = Archive(APP_DIR, BACKUP_INDEX)
    if any(card_code_of(r) == code for r in master_rows(pristine)):
        sys.exit(f'{code} is a real card; refusing to remove it')
    master_e = arc.by_path(MASTER_PATH)
    master = tbb.Tbb(arc.read(master_e))
    mt = master.sections[0]
    row = next((r for r in mt.rows if card_code_of(r) == code), None)
    if row is None:
        sys.exit(f'{code} is not in the game data')
    cid = card_id_of(row)
    mt.rows = [r for r in mt.rows if card_id_of(r) != cid]
    out = [(master_e, stored(arc, master_e, master.build()))]
    lines = [f'stats      removed {code} (id {cid})']
    for path, e in ability_tables(arc):  # rows may sit in another set's table
        t = tbb.Tbb(arc.read(e))
        before = len(t.sections[0].rows)
        t.sections[0].rows = [r for r in t.sections[0].rows if card_id_of(r) != cid]
        if len(t.sections[0].rows) != before:
            out.append((e, stored(arc, e, t.build())))
            lines.append(f'ability    removed {before - len(t.sections[0].rows)} row(s) from {path}')
    for lang, h1 in TEXT_TABLES.items():
        e = arc.by_h1(h1)
        t = tbb.Tbb(arc.read(e))
        for sec in t.sections:
            if isinstance(sec, tbb.Mtbl) and sec.first <= cid < sec.first + len(sec.strings):
                sec.set(cid, None)
        out.append((e, stored(arc, e, t.build())))
    lines.append('text       cleared in all languages')
    c_out, c_lines = choice_updates(arc, cid, [])
    out += c_out
    lines += c_lines
    t_out, t_lines = token_updates(arc, cid, None)
    out += t_out
    lines += t_lines
    for path, e, _ in card_textures(arc, code):
        arc.entries.remove(e)
        lines.append(f'art        removed {path}')
    arc._by_h1 = None
    out += bundle_updates(arc, out)
    return out, lines, cid


def cmd_remove_card(args):
    require_game_closed()
    arc, mod_pack = open_for_modding()
    out, lines, cid = removal_updates(arc, args.code)
    commit(arc, mod_pack, out)
    print('\n'.join(lines))
    manifest = json.load(open(MANIFEST, encoding='utf-8'))
    manifest.pop(args.code, None)
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    if not args.keep_save:
        paths = savedata.save_paths(args.slot)
        save = savedata.SaveFile(paths[0])
        refs = save.card_references(cid)
        if refs:
            print(f'NOTE: the save still references id {cid} at {[hex(r) for r in refs]} (a deck?); left as is')
        backup = os.path.join(SAVE_BACKUP_DIR, datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
        os.makedirs(backup)
        for p in paths:
            if os.path.exists(p):
                shutil.copy2(p, backup)
        if save.remove_card(cid):
            data = save.to_bytes()
            for p in paths:
                with open(p + '.tmp', 'wb') as f:
                    f.write(data)
                os.replace(p + '.tmp', p)
            print(f'save       removed id {cid} from the collection (backup: {backup})')
    print(f'Removed {args.code}.')


def cmd_add_card(args):
    art = Image.open(args.image).convert('RGBA')
    if args.dry_run:
        arc = Archive(APP_DIR)
        out, lines, new_id = build_card(arc, args, art)
        print('\n'.join(lines))
        print(f'Dry run: {len(out)} files built, nothing written. Previews in {PREVIEW_DIR}')
        return out, arc
    require_game_closed()
    arc, mod_pack = open_for_modding()
    out, lines, new_id = build_card(arc, args, art)
    commit(arc, mod_pack, out)
    print('\n'.join(lines))
    manifest = json.load(open(MANIFEST, encoding='utf-8')) if os.path.exists(MANIFEST) else {}
    manifest[args.code] = {'id': new_id, 'donor': args.donor, 'name': args.name, 'image': os.path.abspath(args.image),
                           'added': datetime.datetime.now().isoformat(timespec='seconds')}
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f'Added {args.code} (id {new_id}); data in {os.path.basename(arc.pack_path(mod_pack))}.')
    print(where_to_find(Archive(APP_DIR), args.code))
    print(f'Next: python modtool.py give-card {args.code}')


def cmd_give_card(args):
    require_game_closed()
    arc = Archive(APP_DIR)
    mt = tbb.Tbb(arc.read(arc.by_path(MASTER_PATH))).sections[0]
    ids = {card_code_of(r): card_id_of(r) for r in mt.rows}
    if args.code not in ids:
        sys.exit(f'{args.code} is not in the game data (run add-card first?)')
    card_id = ids[args.code]
    paths = savedata.save_paths(args.slot)
    save = savedata.SaveFile(paths[0])
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    backup = os.path.join(SAVE_BACKUP_DIR, stamp)
    os.makedirs(backup)
    for p in paths:
        if os.path.exists(p):
            shutil.copy2(p, backup)
    result = save.set_card(card_id, args.copies)
    data = save.to_bytes()
    for p in paths:
        tmp = p + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, p)
    check = savedata.SaveFile(paths[0])
    owned = [r for r in check.collection() if r[1] == card_id]
    print(f'{result} {args.copies}x {args.code} (id {card_id}) in {paths[0]}; collection now {len(check.collection())} cards')
    print(f'Backup of the previous save: {backup}')
    assert owned and owned[0][2] == args.copies


# --- abilities --------------------------------------------------------------

def master_rows(arc):
    return load_table(arc, arc.by_path(MASTER_PATH)).sections[0].rows


def ability_tables(arc):
    """[(path, entry)] of every ability table the game loads (one per set and regulation)."""
    sets = sorted({card_code_of(r).split('/')[0] for r in master_rows(arc)} | {DEFAULT_HOST_SET})
    found = []
    for reg in REGULATIONS:
        for s in sets:
            e = arc.by_path(ability_path(reg, s))
            if e:
                found.append((ability_path(reg, s), e))
    return found


def ability_row_tables(arc):
    """{card id: {table paths holding its rows}} as the archive was when first asked. Cached on
    the archive and kept across a staged batch: each card is built once per batch."""
    found = getattr(arc, '_row_tables', None)
    if found is None:
        found = {}
        for path, e in ability_tables(arc):
            for r in load_table(arc, e).sections[0].rows:
                found.setdefault(card_id_of(r), set()).add(path)
        arc._row_tables = found
    return found


def card_ability_rows(arc, cid, card_set):
    """Ability rows of card id `cid`: its own set's tables first, else every table (cached per archive)."""
    rows = []
    for reg in REGULATIONS:
        e = arc.by_path(ability_path(reg, card_set))
        if e:
            rows += [r for r in load_table(arc, e).sections[0].rows if card_id_of(r) == cid]
    if rows:
        return rows
    index = getattr(arc, '_all_ability_rows', None)
    if index is None:
        index = {}
        for _, e in ability_tables(arc):
            for r in load_table(arc, e).sections[0].rows:
                index.setdefault(card_id_of(r), []).append(r)
        arc._all_ability_rows = index
    return index.get(cid, [])


def code_ids(arc):
    """{card code: id} (read only). In a batch it is reused while the card list is the same list with the
    same length: build_card only appends cards, or swaps a row for one with the same code and id."""
    rows = master_rows(arc)
    if getattr(arc, 'live_tables', None) is None:
        return {card_code_of(r): card_id_of(r) for r in rows}
    cache = getattr(arc, '_code_ids', None)
    if cache is None or cache[0] is not rows or cache[1] != len(rows):
        cache = arc._code_ids = (rows, len(rows), {card_code_of(r): card_id_of(r) for r in rows})
    return cache[2]


def find_ability(arc, ref, rows_by_id=None):
    """'D-PR/084#0' -> (card id, row), wherever the card's rows are stored.
    Ours (2026-11-13): 'super:<their card id>#n' = a DD2 Super mod row saved by a set's _data/import_super.py
    (Modding Stuff/sets/*/_data/super_rows.json, hex)."""
    if ref.startswith('super:'):
        return _super_row(ref[6:])
    code, _, idx = ref.partition('#')
    idx = int(idx or 0)
    ids = code_ids(arc)
    if code not in ids:
        sys.exit(f'unknown card {code} in {ref!r}')
    cid = ids[code]
    for r in card_ability_rows(arc, cid, code.split('/')[0]):
        if abilities.get(r, 'index') == idx:
            return cid, r
    sys.exit(f'{code} has no ability #{idx}')


_SUPER_ROWS = None


def _super_row(key):
    global _SUPER_ROWS
    if _SUPER_ROWS is None:
        import glob
        sets = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sets', '*', '_data', 'super_rows.json')
        _SUPER_ROWS = {}
        for path in glob.glob(sets):
            _SUPER_ROWS.update(json.load(open(path, encoding='utf-8')))
    if key not in _SUPER_ROWS:
        sys.exit(f'no Super mod row {key!r} (run the set\'s import_super.py)')
    return int(key.partition('#')[0]), bytes.fromhex(_SUPER_ROWS[key])


def load_labels():
    if not os.path.exists(ABILITY_LABELS):
        return {}
    return json.load(open(ABILITY_LABELS, encoding='utf-8'))


def cmd_show_abilities(args):
    arc = Archive(APP_DIR)
    labels = load_labels()
    if not labels:
        print('(no value labels yet: run `modtool.py ability-catalog` once)\n')
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(arc)}
    for code in args.codes:
        if code not in ids:
            print(f'{code}: unknown card')
            continue
        cid = ids[code]
        en = tbb.Tbb(arc.read(arc.by_h1(TEXT_TABLES['en'])))
        print(f'=== {code} (id {cid}) {en.sections[0].get(cid)}')
        texts = [s.get(cid) for s in en.sections[4:12] if isinstance(s, tbb.Mtbl)]
        for t in texts:
            if t:
                print('  text:', abilities.plain(t))
        idx = 0
        while True:
            try:
                _, row = find_ability(arc, f'{code}#{idx}')
            except SystemExit:
                break
            print(f'  ability #{idx}')
            for line in abilities.describe(row, labels, show_raw=args.raw):
                print('    ' + line)
            idx += 1
        if idx == 0:
            print('  (no ability rows: no abilities, or hard-coded in the exe)')
        choice_rows = [r for r in tbb.Tbb(arc.read(arc.by_path(CHOICE_TABLE))).sections[0].rows if card_id_of(r) == cid]
        if choice_rows:
            msgs = tbb.Tbb(arc.read(arc.by_path(CHOICE_TEXT['en']))).sections[0]
            for r in choice_rows:
                key, *label_nums = struct.unpack_from('<I4H', r, 16)
                labels_ = ' | '.join(abilities.plain((msgs.get(i) or '').replace('', ' ')) for i in label_nums if i)
                print(f'  choice: ability #{key & 0xffff} step {key >> 16}: {labels_}')


CARD_TYPES = {1: 'unit', 2: 'trigger', 4: 'order', 7: 'blitz order', 8: 'set order', 22: 'G unit'}


def cmd_search_text(args):
    """Find real cards by name/text (regex), to pick bases and abilities to copy."""
    arc = Archive(APP_DIR, BACKUP_INDEX if args.pristine and os.path.exists(BACKUP_INDEX) else None)
    lang = 'jp' if args.jp else 'en'
    text = tbb.Tbb(arc.read(arc.by_h1(TEXT_TABLES[lang])))
    counts = {}
    for _, e in ability_tables(arc):
        for r in tbb.Tbb(arc.read(e)).sections[0].rows:
            counts[card_id_of(r)] = counts.get(card_id_of(r), 0) + 1
    pat = re.compile(args.pattern, re.I)
    seen, shown = set(), 0
    for r in master_rows(arc):
        cid, code = card_id_of(r), card_code_of(r)
        name = text.sections[0].get(cid) or ''
        body = ' || '.join(abilities.plain(s.get(cid)).replace('', '')
                           for s in text.sections[4:12] if isinstance(s, tbb.Mtbl) and s.get(cid))
        if not (pat.search(name) or pat.search(body)):
            continue
        if not args.all and (name, body) in seen:  # same card reprinted (parallels, SP, FR, ...)
            continue
        seen.add((name, body))
        nation = NATION_NAMES.get(struct.unpack_from('<I', r, 0x1C)[0], 'no nation')
        kind = CARD_TYPES.get(r[0x3C], f'type {r[0x3C]}')
        print(f'{code} id {cid} | {nation} G{r[0x3D]} {kind} | rows {counts.get(cid, 0)} | {name}')
        print(f'    {body if args.full else body[:300]}')
        shown += 1
        if shown >= args.limit:
            print(f'(stopped at {args.limit}; use --limit)')
            break


def cmd_ability_catalog(_args):
    pristine = Archive(APP_DIR, BACKUP_INDEX if os.path.exists(BACKUP_INDEX) else None)
    print('Reading every ability row and its card text...')
    n, values = catalog.save(ABILITY_LABELS, ABILITY_CATALOG, pristine, master_rows(pristine))
    print(f'Labelled {values} field values from {n} abilities.')
    print(f'  {ABILITY_LABELS}\n  {ABILITY_CATALOG}')


def plan_dd1_import(arc, pristine, dd1):
    """Yield (code, lang, dd2 entry, dd1 1024 entry or None, reason).

    A face is only replaced when Dear Days 2 provably kept Dear Days 1's version:
      en: DD2's 512 file is byte-identical to DD1's 512 file.
      jp: DD2 re-encoded every JP face, so require the card's EN face to be
          identical and the JP card text to match apart from line breaks.
    """
    m1 = cards.master_codes(dd1.read(dd1.by_h1(cards.MASTER_DD1)))
    m2 = cards.master_codes(pristine.read(pristine.by_h1(cards.MASTER_DD2)))
    m2_old = cards.master_codes(pristine.read(pristine.by_h1(cards.MASTER_DD1)))
    text1 = cards.CardText(dd1.read(dd1.by_h1(cards.CARD_TEXT['jp'])))
    text2 = cards.CardText(pristine.read(pristine.by_h1(cards.CARD_TEXT['jp'])))
    last = arc.npacks - 1
    for code in sorted(set(m2) | set(m2_old)):
        en_unchanged = False
        for lang in ('en', 'jp'):
            target = arc.by_path(cards.face_path(code, 512, lang))
            source = dd1.by_path(cards.face_path(code, 1024, lang))
            if target is None or source is None:
                continue
            if target.pack == last and is_mod_pack(arc.pack_path(last)):
                yield code, lang, target, None, 'already modded'
                continue
            old = pristine.by_path(cards.face_path(code, 512, lang))
            dd1_512 = dd1.by_path(cards.face_path(code, 512, lang))
            if lang == 'en':
                en_unchanged = dd1_512 is not None and pristine.read(old, False) == dd1.read(dd1_512, False)
                ok, reason = en_unchanged, 'unchanged' if en_unchanged else 'DD2 revised this face'
            elif not en_unchanged:
                ok, reason = False, 'DD2 revised this card (EN face differs)'
            elif code not in m1 or code not in m2:
                ok, reason = False, 'card missing from a master table'
            elif not cards.same_wording(text1.get(m1[code]), text2.get(m2[code])):
                ok, reason = False, 'JP card text changed in DD2'
            else:
                ok, reason = True, 'unchanged'
            if ok:
                head = dd1.read_head(source, 48)
                try:
                    w, h, fmt, _, _ = ltxf.info(head)
                except ValueError:
                    w = h = fmt = None
                if (w, h, fmt) != (1024, 1024, 14):
                    ok, reason = False, f'unexpected DD1 texture {head[:4]!r} {w}x{h} format {fmt}'
            yield code, lang, target, source if ok else None, reason


def cmd_import_dd1(args):
    if not (args.dry_run or args.experimental) and exepatch.Exe(EXE_PATH).state() != 'patched':
        sys.exit('Unpatched DD2 sizes card sprites from the texture size, so 1024px faces show\n'
                 'cropped (top-left quarter). Run `python modtool.py patch-exe` first.')
    dd1 = Archive(args.dd1)
    arc = Archive(APP_DIR)
    modded = is_mod_pack(arc.pack_path(arc.npacks - 1))
    pristine = Archive(APP_DIR, BACKUP_INDEX) if modded else arc
    plan = list(plan_dd1_import(arc, pristine, dd1))
    report = os.path.join(HERE, 'dd1_import_report.csv')
    with open(report, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['code', 'lang', 'action', 'reason'])
        for code, lang, _, source, reason in plan:
            w.writerow([code, lang, 'import' if source else 'skip', reason])
    chosen = [(target, source) for _, _, target, source, _ in plan if source]
    total = sum(s.size for _, s in chosen)
    for lang in ('en', 'jp'):
        n = sum(1 for p in plan if p[1] == lang and p[3])
        print(f'{lang}: import {n}, keep DD2 version {sum(1 for p in plan if p[1] == lang) - n}')
    print(f'{total / 1e9:.2f} GB to copy; details in {os.path.basename(report)}')
    if args.dry_run or not chosen:
        return
    arc, mod_pack = open_for_modding()
    targets = {t.h1: t for t in arc.entries}

    def payloads():
        for i, (target, source) in enumerate(chosen, 1):
            if i % 500 == 0:
                print(f'  {i}/{len(chosen)}')
            yield targets[target.h1], dd1.read(source, decompress=False)

    commit(arc, mod_pack, payloads())
    print(f'Imported {len(chosen)} Dear Days 1 card faces into {os.path.basename(arc.pack_path(mod_pack))}')


# --- engine extension (engine/dinput8.dll, see engine/vgdd2_engine.c) --------------------------
# The game loads dinput8.dll from its own folder first; ours forwards DirectInput to the system
# copy and hooks three engine functions (new condition kinds, circles and dynamic numbers).
ENGINE_DLL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engine', 'dinput8.dll')


def game_dll():
    return os.path.join(os.path.dirname(EXE_PATH), 'dinput8.dll')


def is_engine_dll(path):
    """True for our engine build (it exports EngineSelfTest), False for any other dinput8.dll."""
    try:
        return b'EngineSelfTest' in open(path, 'rb').read()
    except OSError:
        return False


def engine_state(engine_dll=ENGINE_DLL):
    if not os.path.exists(game_dll()):
        return 'not installed'
    if not is_engine_dll(game_dll()):
        return 'a different dinput8.dll is in the game folder (not ours)'
    if os.path.exists(engine_dll) and open(engine_dll, 'rb').read() != open(game_dll(), 'rb').read():
        return 'installed (older build than modding/engine/dinput8.dll)'
    return 'installed'


# Values only the engine extension understands (engine/README.md has what each one does). The
# game's own maxima: condition kind 363, action 422, cost type 48, trigger event 466, filter type 34,
# zone-low qualifier 0xA4, circle 16, place 15, dynamic numbers 99-122.
ENGINE_RULES = (
    ('circle', lambda v: v >= 20, 'circle'),
    ('event', lambda v: v & 0xFFFF >= 467, 'trigger event'),
    ('event', lambda v: 0x100 <= v >> 16 < 0x200, 'trigger marker'),
    ('kind', lambda v: v & 0xFFFF >= 1000, 'condition kind'),
    ('cond_kind', lambda v: v & 0xFFFF >= 1000, 'condition kind'),
    ('cost', lambda v: v & 0xFFFF >= 49, 'cost type'),
    ('action', lambda v: v >= 423, 'action'),
    ('place', lambda v: v >= 20, 'place'),
    ('zone', lambda v: (v & 0xFFFF) >= 0xA5, 'zone qualifier'),
    ('zone', lambda v: (v >> 16) >= 0x96, 'zone'),
    ('selnumber', lambda v: 130 <= v >> 16 < 235, 'dynamic number'),
    ('filter', lambda v: 100 <= v < 0x10000, 'filter type'),
    ('number', lambda v: 130 <= v < 235, 'dynamic number'),
)

# Effect actions whose `amount` is the index of another ability row of the same card: 88 grants an
# AUTO/ACT, 18 a CONT, 65 / 25 queue an "at the end of that turn / battle" helper. The game's own
# cards keep those rows hidden (header kind 0) in 811 of 817 cases; a visible row is also active on
# its own all the time (DZ-BT09/008 v7: a granted drive-step AUTO fired every battle, unpaid).
GRANT_ACTIONS = (88, 18, 65, 25)


def visible_grants(rows):
    """[(granting row index, granted row index, its kind)] for grant/helper targets that are not kind 0."""
    def get(r, field):
        try:
            return abilities.get(r, field)
        except Exception:
            return None
    by_index = {get(r, 'index'): r for r in rows}
    out = []
    for idx, r in by_index.items():
        for s in range(get(r, 'steps') or 0):
            for k in range(get(r, f'steps[{s}].effects_count') or 0):
                if get(r, f'steps[{s}].effects[{k}].action') in GRANT_ACTIONS:
                    ref = get(r, f'steps[{s}].effects[{k}].amount')
                    kind = get(by_index[ref], 'kind') if ref in by_index else None
                    if ref in by_index and kind != 0:
                        out.append((idx, ref, kind))
    return out


def layout_warnings(rows):
    """Row layouts the game does not run as intended (each one broke a fan card in game, 2026-10-24)."""
    def get(r, field):
        try:
            return abilities.get(r, field)
        except Exception:
            return None
    out = []
    for r in rows:
        idx, kind, steps = get(r, 'index'), get(r, 'kind'), get(r, 'steps') or 0
        if kind == 1 and steps > 4:
            out.append(f'#{idx} is a CONT with {steps} steps: the game applies only the first 4 (move the rest to '
                       'another CONT row)')
        for s in range(steps):
            n = get(r, f'steps[{s}].costs_count') or 0
            costs = [(get(r, f'steps[{s}].costs[{k}].cost'), get(r, f'steps[{s}].costs[{k}].cond_kind'),
                      get(r, f'steps[{s}].costs[{k}].cond_count')) for k in range(n)]
            if any(c[0] == 0x10012 for c in costs) and [(c[1], c[2]) for c in costs] != [(0, 0), (18, 0), (18, 1)]:
                out.append(f'#{idx} step {s}: alternative cost 0x10012 outside the game\'s only layout ([marker, '
                           'option-0 cost (cond 18 count 0), option-1 cost (cond 18 count 1)]; 26 real rows, step 0 or 1)')
        for s in range(steps):
            n_eff = get(r, f'steps[{s}].effects_count') or 0
            for k in range(get(r, f'steps[{s}].selects_count') or 0):
                num = get(r, f'steps[{s}].selects[{k}].number') or 0
                acts = [get(r, f'steps[{s}].effects[{j}].action') for j in range(n_eff)
                        if get(r, f'steps[{s}].effects[{j}].target') == 0x1b0000 + (k << 16)]
                if num & 0xFFFF == 2 and acts and not {4, 29} & set(acts):
                    out.append(f'#{idx} step {s}: select {k} is in "call to RC" mode (number {num:#x}) but its cards '
                               f'are not called (actions {acts}): the game asks "select a circle to call"; use mode 1')
                if num & 0xFFFF == 1 and {4, 29} & set(acts) and set(acts) <= {4, 29, 1, 2, 3}:  # a call (+ stats)
                    out.append(f'#{idx} step {s}: select {k} chooses cards to call (actions {acts}) in plain choose mode '
                               f'(number {num:#x}): nothing is called; use mode 2 (number {(num & ~0xFFFF) | 2:#x})')
                if get(r, f'steps[{s}].selects[{k}].number') == 0x10020:
                    out.append(f'#{idx} step {s}: "you may" Yes/No prompt (select number 0x10020) shows an empty text '
                               'panel for a new card (its text comes from real card ids hard-coded in the exe); use a '
                               'two-option choice (0x10004 + labels, e.g. "Draw a card." / "Don\'t draw.")')
        # kind 18 ("option k was chosen") reads the first entry of a global selection list (game+0x6b0+0x1980) that
        # every later look (action 9) or select overwrites: gate steps after those by what they produced instead
        busy = set()            # options whose own earlier steps (or option effects) looked at or selected cards
        for s in range(steps):
            n_sel = get(r, f'steps[{s}].selects_count') or 0
            n_eff = get(r, f'steps[{s}].effects_count') or 0
            is_choice = any(get(r, f'steps[{s}].selects[{k}].number') == 0x10004 for k in range(n_sel))
            opt = next((get(r, f'steps[{s}].conditions[{k}].count') for k in range(get(r, f'steps[{s}].conditions_count') or 0)
                        if get(r, f'steps[{s}].conditions[{k}].kind') == 18), None)
            if opt is not None and opt in busy:
                out.append(f'#{idx} step {s}: condition kind 18 (option {opt} chosen) after an earlier step of that option '
                           'looked at or selected cards, which overwrote the choice: this step never runs; gate it by what '
                           'those steps produced (e.g. kind 7 on the looked-at cards) instead')
            if is_choice:
                busy = {get(r, f'steps[{s}].effects[{j}].cond_count') for j in range(n_eff)
                        if get(r, f'steps[{s}].effects[{j}].cond_kind') == 18 and get(r, f'steps[{s}].effects[{j}].action') == 9}
            elif opt is not None and (n_sel or any(get(r, f'steps[{s}].effects[{j}].action') == 9 for j in range(n_eff))):
                busy.add(opt)
        # kind 160 ("you revealed") looks for the reveal's history record; real cards check it right after the reveal
        # or with only calls/effects in between, never across a cost payment or a choice (040 v13 failed there)
        last_reveal, blocked = None, False
        for s in range(steps):
            n_sel = get(r, f'steps[{s}].selects_count') or 0
            n_eff = get(r, f'steps[{s}].effects_count') or 0
            conds = [get(r, f'steps[{s}].conditions[{k}].kind') for k in range(get(r, f'steps[{s}].conditions_count') or 0)]
            if 160 in conds and last_reveal is not None and blocked:
                out.append(f'#{idx} step {s}: condition 160 (you revealed) checked after a cost or choice step that followed '
                           f'the reveal in step {last_reveal}: it is not found any more; check it right after the reveal')
            if any(get(r, f'steps[{s}].effects[{j}].action') == 8 for j in range(n_eff)):
                last_reveal, blocked = s, False
            elif last_reveal is not None and ((get(r, f'steps[{s}].costs_count') or 0) or any(
                    get(r, f'steps[{s}].selects[{k}].number') == 0x10004 for k in range(n_sel))):
                blocked = True
        if kind in (2, 3) and steps >= 2 and get(r, 'steps[0].conditions_count') and get(r, 'steps[1].conditions_count'):
            c0 = (get(r, 'steps[0].conditions[0].kind'), get(r, 'steps[0].conditions[0].zone'))
            c1 = (get(r, 'steps[1].conditions[0].kind'), get(r, 'steps[1].conditions[0].zone'))
            if {c0[0], c1[0]} == {5, 6} and c0[1] == c1[1]:
                out.append(f'#{idx}: steps 0/1 are complementary branches, but a false step-0 condition blocks the '
                           'whole ability (put the shared cost in step 0 and the branches in steps 1/2)')
    return out


def engine_features(row):
    """Engine-only values an ability row uses, e.g. ['condition kind 1000'] (empty = plain game data)."""
    found = set()

    def test(name, value):
        base = name.split('.')[-1]
        key = 'circle' if base in ('circle', 'circle2') else 'event' if base == 'event' else             'filter' if re.fullmatch(r'(cond_|target_)?filter[23]?', base) else             'number' if base in ('target_number', 'grade', 'count', 'cond_grade') else             'selnumber' if base == 'number' else base
        for rule, check, label in ENGINE_RULES:
            if rule == key:
                for v in ((value & 0xFFFF, value >> 16) if key == 'circle' else (value,)):
                    if v and check(v):
                        found.add(f'{label} {v >> 16:#x}' if label in ('trigger marker', 'zone') else
                                  f'{label} {v >> 16}' if key == 'selnumber' else
                                  f'{label} {v & 0xFFFF if label != "circle" else v}')

    for name in ('circle', 'circle2'):
        test(name, abilities.get(row, name))
    for t in range(max(1, min(3, abilities.get(row, 'triggers[0].join')))):
        test(f'triggers[{t}].event', abilities.get(row, f'triggers[{t}].event'))
    for k in range(min(abilities.STEPS, abilities.get(row, 'steps'))):
        for i in range(min(abilities.SLOTS, abilities.get(row, f'steps[{k}].effects_count'))):
            amount = abilities.get(row, f'steps[{k}].effects[{i}].amount')
            if abilities.get(row, f'steps[{k}].effects[{i}].action') in (1, 2, 3) and 130 <= amount < 235:   # 160/161 = v10.6.30, 215-234 DZ-BT12
                found.add(f'dynamic number {amount}')
        for part, (_, _, slots, fields) in abilities.ARRAYS.items():
            for i in range(min(slots, abilities.get(row, f'steps[{k}].{part}_count'))):
                for f in fields:
                    if f in abilities.OWNER:
                        continue
                    test(f'steps[{k}].{part}[{i}].{f}', abilities.get(row, f'steps[{k}].{part}[{i}].{f}'))
    return sorted(found)


# --- patches to real cards ------------------------------------------------------------------------
# A patch (cards/patches/*.json) changes abilities of cards the game already has, e.g. Primordial
# Heartblaze's "Stride cost can be paid with ..." rule. Patched rows are always rebuilt from the
# UNMODDED rows (so re-applying gives the same bytes) and removing a patch puts them back.
#   {"name": ..., "cards": ["D-SS03/018", ...],
#    "abilities": {"0": {build_ability spec without "from" (defaults to the card's own ability);
#                        "{self}" in any value = the patched card's code}},
#    "add_abilities": [build_ability specs appended as new ability numbers],
#    "choices": [{"ability": n, "step": k, "label_ids": [...], "options": [{"en":..., "jp":...}]}]}
PATCHES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cards', 'patches')


def load_patch(path):
    patch = json.load(open(path, encoding='utf-8'))
    for key in ('name', 'cards'):
        if key not in patch:
            sys.exit(f'{path}: missing "{key}"')
    return patch


def pristine_archive():
    return Archive(APP_DIR, BACKUP_INDEX) if os.path.exists(BACKUP_INDEX) else Archive(APP_DIR)


def _own_rows(arc, code, cid):
    """(table path, rows) of a real card in its own set's table."""
    for reg in REGULATIONS:
        path = ability_path(reg, code.split('/')[0])
        e = arc.by_path(path)
        if e:
            rows = [r for r in tbb.Tbb(arc.read(e)).sections[0].rows if card_id_of(r) == cid]
            if rows:
                return path, rows
    sys.exit(f'{code}: no ability rows in its set table')


def patch_rows(pristine, patch, lines=None):
    """{card id: (table path, new rows, code)} built from the unmodded rows."""
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(pristine)}
    out = {}
    for code in patch['cards']:
        if code not in ids:
            sys.exit(f'patch {patch["name"]}: unknown card {code}')
        cid = ids[code]
        path, rows = _own_rows(pristine, code, cid)
        new = []
        for r in sorted(rows, key=lambda r: abilities.get(r, 'index')):
            idx = abilities.get(r, 'index')
            edit = (patch.get('abilities') or {}).get(str(idx))
            if edit:
                spec = json.loads(json.dumps(edit).replace('{self}', code))
                spec.setdefault('from', f'{code}#{idx}')
                r, _ = build_ability(pristine, spec, cid, idx)
            new.append(r)
        nxt = max(abilities.get(r, 'index') for r in rows) + 1
        for k, add in enumerate(patch.get('add_abilities') or []):
            spec = json.loads(json.dumps(add).replace('{self}', code))
            r, _ = build_ability(pristine, spec, cid, nxt + k)
            new.append(r)
        out[cid] = (path, new, code)
        if lines is not None:
            need = sorted({f for r in new for f in engine_features(r)})
            lines.append(f'patch      {code}: {len(rows)} -> {len(new)} row(s)' + (f' (engine: {", ".join(need)})' if need else ''))
    return out


def _replace_card_rows(arc, rows_by_path):
    """rows_by_path: {table path: {card id: [rows]}} -> replacements (rows keep their place)."""
    out = []
    for path, cards in rows_by_path.items():
        e = arc.by_path(path)
        t = tbb.Tbb(arc.read(e))
        rows, done = [], set()
        for r in t.sections[0].rows:
            cid = card_id_of(r)
            if cid in cards:
                if cid not in done:
                    rows += cards[cid]
                    done.add(cid)
                continue
            rows.append(r)
        for cid, new in cards.items():
            if cid not in done:
                rows += new
        t.sections[0].rows = rows
        out.append((e, stored(arc, e, t.build())))
    return out


def _patch_choices(arc, pristine, patch, cids, apply):
    """Choice rows (and shared labels) of the patched cards: the patch's, or back to unmodded."""
    tab_e = arc.by_path(CHOICE_TABLE)
    tab = tbb.Tbb(arc.read(tab_e))
    rows = [r for r in tab.sections[0].rows if card_id_of(r) not in cids]
    pristine_rows = [r for r in tbb.Tbb(pristine.read(pristine.by_path(CHOICE_TABLE))).sections[0].rows
                     if card_id_of(r) in cids]
    labels = {}
    if apply:
        used = {i for r in rows for i in struct.unpack_from('<4H', r, 20) if i}
        for c in patch.get('choices') or []:
            ids, opts = [int(i) for i in c['label_ids']], c['options']
            if len(ids) != len(opts) or not 1 <= len(ids) <= 4:
                sys.exit(f'patch {patch["name"]}: each choice needs 1-4 options and one label id per option')
            for i in ids:
                if i < GAME_CHOICE_LABELS or i in used:
                    sys.exit(f'patch {patch["name"]}: choice label {i} belongs to the game or another card')
            key = int(c.get('ability', 0)) | int(c.get('step', 0)) << 16
            for cid in cids:
                rows.append(struct.pack('<5I4H', cid, 0, 0, 0, key, *(ids + [0] * (4 - len(ids)))))
            for i, opt in zip(ids, opts):
                for lang in CHOICE_TEXT:
                    labels.setdefault(lang, {})[i] = abilities.markup(opt.get(lang) or opt['en'],
                                                                      line=CHOICE_LINE, line_cjk=CHOICE_LINE_CJK)
    else:
        rows += pristine_rows
        for c in patch.get('choices') or []:
            for lang, p in CHOICE_TEXT.items():
                sec = tbb.Tbb(pristine.read(pristine.by_path(p))).sections[0]
                for i in c['label_ids']:
                    labels.setdefault(lang, {})[int(i)] = sec.get(int(i))
    tab.sections[0].rows = rows
    out = [(tab_e, stored(arc, tab_e, tab.build()))]
    for lang, sec_labels in labels.items():
        e = arc.by_path(CHOICE_TEXT[lang])
        t = tbb.Tbb(arc.read(e))
        for i, text in sec_labels.items():
            t.sections[0].set(i, text)
        out.append((e, stored(arc, e, t.build())))
    return out


def _patch_texts(arc, pristine, patch, apply, lines=None):
    """Ability text of the patched cards. patch "texts": {ability index: {lang: text in card markup}}
    (a language left out gets the "en" text); without apply: back to the unmodded text. Card text tables
    (TEXT_TABLES, column 4 + ability index, keyed by card id) are also in COMP bundles."""
    texts = patch.get('texts') or {}
    if not texts:
        return []
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(pristine)}
    out = []
    for lang, h1 in TEXT_TABLES.items():
        e = arc.by_h1(h1)
        table = load_table(arc, e)
        orig = None if apply else tbb.Tbb(pristine.read(pristine.by_h1(h1)))
        changed = False
        for idx, by_lang in texts.items():
            col = 4 + int(idx)
            for code in patch['cards']:
                cid = ids[code]
                if apply:
                    want = abilities.markup(by_lang.get(lang) or by_lang['en'])
                else:
                    want = orig.sections[col].get(cid)
                if table.sections[col].get(cid) != want:
                    table.sections[col].set(cid, want)
                    changed = True
                    if lines is not None:
                        lines.append(f'text       {code} #{idx} {lang}: ' + ('patched' if apply else 'unmodded'))
        if changed:
            out.append(table_out(arc, e, table))
    return out + bundle_updates(arc, out)  # in a batch (Deferred) resolve() does the bundles instead


def patch_updates(arc, patch, lines=None):
    pristine = pristine_archive()
    built = patch_rows(pristine, patch, lines)
    by_path = {}
    for cid, (path, rows, code) in built.items():
        by_path.setdefault(path, {})[cid] = rows
    return (_replace_card_rows(arc, by_path) + _patch_choices(arc, pristine, patch, set(built), True)
            + _patch_texts(arc, pristine, patch, True, lines))


def unpatch_updates(arc, patch):
    pristine = pristine_archive()
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(pristine)}
    by_path = {}
    for code in patch['cards']:
        path, rows = _own_rows(pristine, code, ids[code])
        by_path.setdefault(path, {})[ids[code]] = rows
    return (_replace_card_rows(arc, by_path) + _patch_choices(arc, pristine, patch, {ids[c] for c in patch['cards']}, False)
            + _patch_texts(arc, pristine, patch, False))


def cmd_patch(args):
    patch = load_patch(args.file)
    if args.dry_run:
        arc, mod_pack = Archive(APP_DIR), None
    else:
        require_game_closed()
        arc, mod_pack = open_for_modding()
    lines = []
    out = unpatch_updates(arc, patch) if args.remove else patch_updates(arc, patch, lines)
    print('\n'.join(lines))
    if args.dry_run:
        if getattr(args, 'show', False) and not args.remove:
            pending, add = stage(arc)
            add(out)
            labels = load_labels()
            ids = {card_code_of(r): card_id_of(r) for r in master_rows(arc)}
            for code in patch['cards'][:2]:
                print(f'=== {code}')
                for r in sorted(card_ability_rows(arc, ids[code], code.split('/')[0]), key=lambda r: abilities.get(r, 'index')):
                    print(f'  ability #{abilities.get(r, "index")}')
                    for line in abilities.describe(r, labels, show_raw=False):
                        print('    ' + line)
        print(f'Dry run: {len(out)} files built, nothing written.')
        return
    commit(arc, mod_pack, out)
    print(f'{"Removed" if args.remove else "Applied"} patch "{patch["name"]}" ({len(patch["cards"])} cards).')


# --- card-text badges (atlas.py) -----------------------------------------------------------------
ICON_ATLAS = 'ui/common/cardtxticon/cardtxticon'
ICONS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons', 'icons.json')
FREE_ICON_CODES = range(50, 64)   # past the game's own 0-49; new sprites drawn via the engine DLL (see atlas.py)


def load_icons(path=None):
    """[(code, name, RGBA image)] from icons.json (badge images next to it)."""
    path = path or ICONS_FILE
    if not os.path.exists(path):
        return []
    spec = json.load(open(path, encoding='utf-8'))
    out = []
    for b in spec.get('badges', []):
        if b['code'] not in FREE_ICON_CODES:
            sys.exit(f'icon code {b["code"]} is not a badge code: badges go on codes 50-63 (0-49 are the game\'s own)')
        out.append((b['code'], b['name'], Image.open(os.path.join(os.path.dirname(path), b['image'])).convert('RGBA')))
    if sorted(c for c, _, _ in out) != list(range(50, 50 + len(out))):
        sys.exit('badge codes must be 50, 51, ... in a row, each used once')
    return out


FIGHT_ATLAS = 'ui/fight/fight'    # fight UI sheet: unit state badges (Hollow 439, Malwyrm 440); standalone, in no bundle


def load_unit_badges(path=None):
    """[(sprite, name, RGBA image)] from icons.json "unit_badges" (the engine draws sprite 665 for
    [Mental Pollution]; see atlas.add_unit_badges and engine/mpbadge.c) and "world_badges" (sprite 666 =
    the Stray Garden World badge, engine worldbadge.c; its image is marked by atlas.world_badge with the
    entry's "size" and "centre"). All of them are new fight sheet sprites 665, 666, ... in a row."""
    import atlas
    path = path or ICONS_FILE
    if not os.path.exists(path):
        return []
    spec = json.load(open(path, encoding='utf-8'))
    load = lambda b: Image.open(os.path.join(os.path.dirname(path), b['image'])).convert('RGBA')
    out = [(b['sprite'], b['name'], load(b)) for b in spec.get('unit_badges', [])]
    out += [(b['sprite'], b['name'], atlas.world_badge(load(b), b.get('size', 128), b.get('centre', (32, 32))))
            for b in spec.get('world_badges', [])]
    if sorted(s for s, _, _ in out) != list(range(atlas.FIGHT_SPRITES, atlas.FIGHT_SPRITES + len(out))):
        sys.exit(f'unit / World badge sprites must be {atlas.FIGHT_SPRITES}, {atlas.FIGHT_SPRITES + 1}, ... in a row, '
                 'each used once')
    return out


def unit_badge_updates(arc, badges):
    """Replacements for the fight sheet with the unit badges added, built from the unmodded sheet.
    Empty list = put the unmodded sheet back. Any COMP bundle carrying the sheet gets it too (none
    in the known game files: the game reads ui/fight/fight standalone)."""
    import atlas
    pristine = Archive(APP_DIR, BACKUP_INDEX) if os.path.exists(BACKUP_INDEX) else Archive(APP_DIR)
    files = {FIGHT_ATLAS + ext: pristine.read(pristine.by_path(FIGHT_ATLAS + ext)) for ext in ('.gtx', '.tpc')}
    if badges:
        gtx, tpc = atlas.add_unit_badges(files[FIGHT_ATLAS + '.gtx'], files[FIGHT_ATLAS + '.tpc'],
                                         [(s, im) for s, _, im in badges])
        files = {FIGHT_ATLAS + '.gtx': gtx, FIGHT_ATLAS + '.tpc': tpc}
    out = []
    for path, data in files.items():
        e = arc.by_path(path)
        out.append((e, stored(arc, e, data)))
    for b, members in sorted(bundles_holding(pristine, files).items()):
        e = arc.by_h1(b)
        bundle = comp.Bundle(arc.read(e))
        for name in members:
            bundle.replace(name, files[name])
        out.append((e, stored(arc, e, bundle.build())))
        print(f'bundle     {b:08x}: fight sheet {", ".join(os.path.basename(n) for n in members)}')
    return out


def bundles_holding(archive, names):
    """{bundle h1: [member names]} for the COMP bundles of `archive` that carry any of `names`."""
    names, out = set(names), {}
    for e in sorted(archive.entries, key=lambda e: (e.pack, e.offset)):
        head = archive.read_head(e, 24)
        if comp.is_bundle(head):
            for name, _, _ in comp.directory(archive.read_head(e, comp.directory_size(head))):
                if name in names:
                    out.setdefault(e.h1, []).append(name)
    return out


def icon_updates(arc, icons):
    """Replacements for the shared card-text atlas with the badges drawn in, always built from the
    unmodded atlas (so rebuilding gives the same bytes). Empty list = put the unmodded atlas back.
    The game preloads the atlas from two COMP bundles (the .gtx and the .tpc are in different
    ones), so those copies are swapped too: the standalone files alone change nothing in game."""
    import atlas
    pristine = Archive(APP_DIR, BACKUP_INDEX) if os.path.exists(BACKUP_INDEX) else Archive(APP_DIR)
    files = {ICON_ATLAS + ext: pristine.read(pristine.by_path(ICON_ATLAS + ext)) for ext in ('.gtx', '.tpc')}
    if icons:
        gtx, tpc = atlas.add_badges(files[ICON_ATLAS + '.gtx'], files[ICON_ATLAS + '.tpc'],
                                    [(c, im) for c, _, im in icons])
        files = {ICON_ATLAS + '.gtx': gtx, ICON_ATLAS + '.tpc': tpc}
    out = []
    for path, data in files.items():
        e = arc.by_path(path)
        out.append((e, stored(arc, e, data)))
    holders = bundles_holding(pristine, files)
    if not holders:
        sys.exit(f'no COMP bundle carries {ICON_ATLAS}: the game files are not the ones this tool knows')
    for b, members in sorted(holders.items()):
        e = arc.by_h1(b)
        bundle = comp.Bundle(arc.read(e))
        for name in members:
            bundle.replace(name, files[name])
        out.append((e, stored(arc, e, bundle.build())))
        print(f'bundle     {b:08x}: card-text atlas {", ".join(os.path.basename(n) for n in members)}')
    return out


def cmd_build_icons(args):
    icons = load_icons()
    if args.dry_run:
        arc, mod_pack = Archive(APP_DIR), None
    else:
        require_game_closed()
        arc, mod_pack = open_for_modding()
    out = icon_updates(arc, icons)
    for code, name, im in icons:
        print(f'badge {{i:{code}}} = {name} ({im.width}x{im.height} source)')
    units = load_unit_badges()
    out += unit_badge_updates(arc, units)
    for sprite, name, im in units:
        print(f'unit badge sprite {sprite} = {name} ({im.width}x{im.height} source)')
    if args.dry_run:
        print(f'Dry run: {len(out)} atlas files built, nothing written.')
        return
    commit(arc, mod_pack, out)
    print(f'Card-text atlas rebuilt with {len(icons)} badge(s), fight sheet with {len(units)} unit badge(s).')


# --- typo fixes in the game's own text (text_fixes.json) ---------------------------------------------
# A few English UI strings are misspelt in the unmodded game ("Guage", "Welcom Message"). Each fix names
# a text table, its MTBL section and key, the unmodded text (checked, so a game update that moves the
# strings stops here instead of overwriting the wrong one) and the new text. The game reads some of these
# tables from the language COMP bundles (keyassign, tutorial, fight_room) and some standalone
# (fight_common_msg): table_out + bundle_updates cover both. Not part of the online fingerprint.
#
# A fix with "all": N replaces EVERY string of the section instead of one key ("old" = the unmodded first
# string, N = the unmodded string count, both checked). Used for the banned-word list
# table/common/ng_word/ng_word.mbb (table id 0x94, 4014 words, same in all 4 languages): NgWordList loads it
# (0x14028a200), and its check (0x14028a6d0, called via 0x140289350 from the deck menu 0x14036c270 /
# 0x140372370 and 0x1401e71e0) masks every normalised match in deck names. The words become a private-use
# string nobody can type. Not empty strings: an empty word would match a 0 the normaliser (0x140289ff0)
# writes for letters missing from its map; not null entries: the loader copies 0x800 bytes from each.

def load_text_fixes(path=None):
    path = path or os.path.join(HERE, 'text_fixes.json')
    if not os.path.exists(path):
        return []
    return json.load(open(path, encoding='utf-8'))['fixes']


def text_fix_updates(arc, fixes, lines=None, remove=False):
    """Replacements putting `fixes` (with remove: the unmodded text) into the text tables, plus the
    COMP bundles carrying them. Empty list = nothing to change."""
    pristine = Archive(APP_DIR, BACKUP_INDEX) if os.path.exists(BACKUP_INDEX) else Archive(APP_DIR)
    groups = {}
    for f in fixes:
        groups.setdefault(f['path'], []).append(f)
    out = []
    for path, group in groups.items():
        e, pe = arc.by_path(path), pristine.by_path(path)
        if e is None or pe is None:
            sys.exit(f'text fix: {path} is not in the game files')
        orig = tbb.Tbb(pristine.read(pe))
        table = load_table(arc, e)
        changed = False
        for f in group:
            sec = f['section']
            if 'all' in f:   # whole section: every string becomes "new"
                osec, tsec = orig.sections[sec], table.sections[sec]
                if len(osec.strings) != f['all'] or not osec.strings or osec.strings[0] != f['old']:
                    sys.exit(f'text fix: {path} [{sec}] has {len(osec.strings)} strings starting '
                             f'{(osec.strings or [None])[0]!r} in the unmodded game, expected {f["all"]} '
                             f'starting {f["old"]!r}')
                want = list(osec.strings) if remove else [f['new']] * f['all']
                if tsec.first != osec.first or tsec.strings != want:
                    tsec.first, tsec.strings = osec.first, want
                    changed = True
                    if lines is not None:
                        lines.append(f'text       {path} [{sec}] all {f["all"]} strings -> '
                                     + ('unmodded' if remove else repr(f['new'])))
                continue
            key = f['key']
            if orig.sections[sec].get(key) != f['old']:
                sys.exit(f'text fix: {path} [{sec}:{key}] is {orig.sections[sec].get(key)!r} in the unmodded '
                         f'game, expected {f["old"]!r}')
            want = f['old'] if remove else f['new']
            now = table.sections[sec].get(key)
            if now != want:
                table.sections[sec].set(key, want)
                changed = True
                if lines is not None:
                    lines.append(f'text       {path} [{sec}:{key}] {now!r} -> {want!r}')
        if changed:
            out.append(table_out(arc, e, table))
    pristine.close()
    return out + bundle_updates(arc, out)  # in a batch (Deferred) resolve() does the bundles instead


def cmd_fix_text(args):
    fixes = load_text_fixes()
    if not fixes:
        sys.exit('text_fixes.json has no fixes')
    if args.dry_run:
        arc, mod_pack = Archive(APP_DIR), None
    else:
        require_game_closed()
        arc, mod_pack = open_for_modding()
    lines = []
    out = text_fix_updates(arc, fixes, lines, remove=args.remove)
    if lines:
        print('\n'.join(lines))
    if not out:
        print('Nothing to change: the text is already ' + ('unmodded.' if args.remove else 'fixed.'))
        return
    if args.dry_run:
        print(f'Dry run: {len(out)} file(s) built, nothing written.')
        return
    commit(arc, mod_pack, out)
    print(f'{"Removed" if args.remove else "Applied"} {len(fixes)} text fix(es): {len(out)} file(s) written.')


# --- frame rate (scene_setting.json) -----------------------------------------------------------------
# `scene_setting.json` (MessagePack, plain in the archive, in no COMP bundle) is the lc framework config:
# updateTargetFps = game logic ticks per second, drawTargetFps = frames drawn per second (both 60).
# The update loop (0x1403c8550) is a fixed-step accumulator with no interpolation and the game counts
# frames (e.g. /60 %60 at 0x14018ef34), so a higher update rate most likely speeds the game up and a
# higher draw rate alone repeats frames. Not part of the online fingerprint. Experimental.
SCENE_SETTING = 'scene_setting.json'
FPS_KEYS = ('updateTargetFps', 'drawTargetFps')


def _msgpack_number(data, at):
    """(value, encoded length) of the MessagePack number at `at`."""
    b = data[at]
    if b < 0x80:
        return b, 1
    fmt = {0xcc: '>B', 0xcd: '>H', 0xce: '>I', 0xd0: '>b', 0xd1: '>h', 0xd2: '>i', 0xca: '>f', 0xcb: '>d'}.get(b)
    if fmt is None:
        raise ValueError(f'{SCENE_SETTING}: unexpected MessagePack type {b:#04x} at {at:#x}')
    return struct.unpack_from(fmt, data, at + 1)[0], 1 + struct.calcsize(fmt)


def _msgpack_uint(n):
    return bytes([n]) if n < 0x80 else b'\xcc' + bytes([n]) if n < 0x100 else b'\xcd' + struct.pack('>H', n)


def fps_values(data):
    out = {}
    for key in FPS_KEYS:
        k = bytes([0xa0 | len(key)]) + key.encode()
        if data.count(k) != 1:
            raise ValueError(f'{SCENE_SETTING}: expected one "{key}"')
        at = data.index(k) + len(k)
        out[key] = (_msgpack_number(data, at), at)
    return out


def fps_patch(data, update, draw):
    for key, value in sorted(zip(FPS_KEYS, (update, draw)), key=lambda kv: -fps_values(data)[kv[0]][1]):
        (_, length), at = fps_values(data)[key]
        data = data[:at] + _msgpack_uint(value) + data[at + length:]
    return data


def cmd_set_fps(args):
    pristine = Archive(APP_DIR, BACKUP_INDEX) if os.path.exists(BACKUP_INDEX) else Archive(APP_DIR)
    live = Archive(APP_DIR)
    now = {k: v[0][0] for k, v in fps_values(live.read(live.by_path(SCENE_SETTING))).items()}
    print('now: ' + ', '.join(f'{k} {v:g}' for k, v in now.items()))
    if args.fps is None:
        return
    if args.fps == 'reset':
        require_game_closed()
        arc, _ = open_for_modding()
        e, e0 = arc.by_path(SCENE_SETTING), pristine.by_path(SCENE_SETTING)
        e.pack, e.pad, e.offset, e.size = e0.pack, e0.pad, e0.offset, e0.size
        tmp = arc.index_path + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(arc.serialize_index())
        os.replace(tmp, arc.index_path)
        print(f'{SCENE_SETTING} is the game\'s own again (60 / 60).')
        return
    update = int(args.fps)
    draw = int(args.draw) if args.draw else update
    if not (30 <= update <= 360 and 30 <= draw <= 360):
        sys.exit('frame rates must be 30-360')
    data = fps_patch(pristine.read(pristine.by_path(SCENE_SETTING)), update, draw)
    got = {k: v[0][0] for k, v in fps_values(data).items()}
    if got != dict(zip(FPS_KEYS, (update, draw))):
        sys.exit(f'patch check failed: {got}')
    if args.dry_run:
        print(f'Dry run: would set updateTargetFps {update}, drawTargetFps {draw} ({len(data)} bytes).')
        return
    require_game_closed()
    arc, mod_pack = open_for_modding()
    e = arc.by_path(SCENE_SETTING)
    commit(arc, mod_pack, [(e, stored(arc, e, data))])
    print(f'Set updateTargetFps {update}, drawTargetFps {draw}. Undo: python modtool.py set-fps reset')


# --- booster filter tiles (packs/packs.json) --------------------------------------------------------
# The deck builder's "Booster Pack" filter (menu::FilterMenu 0x1401d4e30) shows one tile per row of
# supply_list.tbb section 0 (char code[32], u16 pack index = row number, u16 DLC id (0 = always shown),
# u32 flags, u32 sort id), ordered by sort id. A card is in tile N when its id is in pack_list.tbb
# section N (card filter 0x1401ce2f0). The tile draws
# [language/xx/]ui/supply/card_pack_language/logo_pack_language/<code>_LogoPack.tpc (512x256 RGBA,
# drawn at 1/4 size). The shop reads rows 0-55 only (0x14023c4d0) and sells what shop_buy lists, so rows
# 56+ are filter tiles only. Limits: index <= 255 (the game keeps a filter's packs in one u64, so 63 without
# the engine; engine v10.6.25 packfilter.c keeps packs 64-255 itself), rows contiguous
# (lookups by index are dereferenced unchecked), at most 8 packs per card. Titles / card examples:
# supply_list.mbb sections 0 / 1 (all four in the language bundles, synced by bundle_updates).
PACKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'packs', 'packs.json')
SUPPLY_TBB = 'table/common/supply/supply_list.tbb'
SUPPLY_MBB = {'jp': 'table/common/supply/supply_list.mbb',
              'en': 'language/en/table/common/supply/supply_list.mbb',
              'zh-hans': 'language/zhch/table/common/supply/supply_list.mbb',
              'zh-hant': 'language/zhtw/table/common/supply/supply_list.mbb'}
PACK_LIST = 'table/shop/pack/pack_list.tbb'
LOGO_PATH = 'ui/supply/card_pack_language/logo_pack_language/{}_LogoPack.tpc'
LOGO_PREFIXES = ('', 'language/en/')      # the game tries language/xx/ first, then the root
LOGO_TEMPLATE = 'DZ-BT08'
LOGO_BOX = (5, 20, 507, 235)
MAX_PACK_INDEX = 255          # engine packfilter.c PF_MAX - 1
GAME_PACK_FILTER_MAX = 63     # without the engine (one u64 per filter category)
PACK_FILTER_ENGINE_MARK = b'Booster Pack filter takes packs 0-255'   # a string in engine v10.6.25+


def engine_has_pack_filter(path=None):
    """True when the dinput8.dll at path (default: the game folder's) is our engine with packfilter.c."""
    path = path or game_dll()
    if not os.path.exists(path) or not is_engine_dll(path):
        return False
    with open(path, 'rb') as f:
        return PACK_FILTER_ENGINE_MARK in f.read()
# Shop packs ("shop" in packs.json; sold through the engine DLL, which adds the shop_buy row and the rate list,
# see vgdd2_engine.c "extra shop booster packs"): a rate file of 2 sections of (u32 card id, u32 group, u32 weight)
# - a pack is 6 cards from section 0 (all cards) + 1 from section 1 (no commons), weights per card - the pack art
# (256x512 page, art in 174x346 at the top left, like DZ-BT08's) and 3 featured cards (shop_buy section 7,
# row 3 * index + k). Group by the card's rarity byte, as the game's own DZ-BT packs: 0 SEC/DSR, 1 FFR/SR,
# 2 RRR/FR, 3 RR, 4 R, 5 C.
RATE_PATH = 'table/shop/pack/rate/{0}/rate_{1}.tbb'
LISTPACK_PATH = 'ui/supply/card_pack_language/list_pack_language/{}_ListPack.tpc'
LISTPACK_BOX = (0, 0, 174, 346)
SHOP_BUY = 'table/shop/shop_buy.tbb'
# 9 = vintage SP (BT09's own rate file puts its SP printings in group 1, RRR 2, RR 3, R 4, C 5)
# 13 LSR / 31 MSP / 16 TGR / 33 SECV = group 0 as the author's modtool (DZ-LBT02, DZ-BT12.0.0)
RARITY_GROUP = {23: 0, 8: 0, 13: 0, 31: 0, 16: 0, 33: 0, 26: 1, 30: 1, 3: 1, 32: 1, 9: 1, 5: 2, 28: 2, 4: 3, 2: 4, 1: 5, 17: 5}


def rate_path(code):
    return RATE_PATH.format(code, code.replace('-', '_'))


def listpack_page(image):
    x0, y0, x1, y1 = LISTPACK_BOX
    page = Image.new('RGBA', (256, 512), (0, 0, 0, 0))
    page.alpha_composite(image.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    return page


def shop_updates(arc, pristine, p, idx, cards, shop_buy, lines):
    """Rate file + pack art entries for shop pack `p` (filter row `idx`), featured rows into `shop_buy`."""
    shop = p['shop']
    src = shop.get('rates_from', LOGO_TEMPLATE)
    rates = tbb.Tbb(pristine.read(pristine.by_path(rate_path(src))))
    weights = []
    for sec in rates.sections[:2]:
        w = {}
        for r in sec.rows:
            _, grp, wt = struct.unpack('<III', r)
            w[grp] = min(w.get(grp, wt), wt)
        weights.append(w)
    rarity = {card_id_of(r): r[0x40] for r in master_rows(arc)}
    groups = {}
    for cid in cards:
        g = RARITY_GROUP.get(rarity.get(cid))
        if g is None:
            g = 5
            lines.append(f'pack       {p["code"]}: card {cid} has rarity byte {rarity.get(cid)}, rated as common')
        groups[cid] = g
    for k, sec in enumerate(rates.sections[:2]):
        sec.rows = [struct.pack('<III', cid, g, weights[k][g]) for cid, g in sorted(groups.items()) if g in weights[k]]
        if not sec.rows:
            sys.exit(f'pack {p["code"]}: rate section {k} would be empty (the shop would hang)')
    out = []
    e = entry_for(arc, rate_path(p['code']))
    out.append((e, rates.build()))                       # stored raw, like the game's own rate files
    template = pristine.read(pristine.by_path(LISTPACK_PATH.format(src)))
    page = renamed_texture(encode(template, listpack_page(shop['image'])), f'{p["code"]}_ListPack.dds')
    for prefix in LOGO_PREFIXES:
        out.append((entry_for(arc, prefix + LISTPACK_PATH.format(p['code'])), page))
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(arc)}
    featured = [ids.get(c) for c in shop.get('featured', [])][:3]
    if len(featured) != 3 or None in featured:
        sys.exit(f'pack {p["code"]}: "featured" needs 3 installed card codes')
    sec7 = shop_buy.sections[7].rows
    if len(sec7) != 3 * idx:
        sys.exit(f'shop_buy section 7 has {len(sec7)} rows, expected {3 * idx}: not the game files this tool knows')
    sec7 += [struct.pack('<I', c) for c in featured]
    counts = [sum(1 for g in groups.values() if g == n) for n in range(6)]
    lines.append(f'pack       {p["code"]}: shop pack (rates as {src}; groups SEC..C {counts}), pack art, featured {featured}')
    return out


class PackList(list):
    """load_packs' result: the booster packs, plus .decks = the shop trial decks of packs.json."""
    decks = ()


def load_packs(path=None):
    """packs.json entries with their logo images loaded (empty list if there is no file); the "decks" entries
    (shop trial decks, see deck_updates) come along as .decks with their box art loaded."""
    path = path or PACKS_FILE
    if not os.path.exists(path):
        return PackList()
    data = json.load(open(path, encoding='utf-8'))
    packs = PackList(data.get('packs', []))
    for p in packs:
        if not re.fullmatch(r'[A-Z0-9-]{1,31}', p['code']):
            sys.exit(f'pack code {p["code"]!r}: use letters, digits and "-"')
        p['image'] = Image.open(os.path.join(os.path.dirname(path), p['logo'])).convert('RGBA')
        if p.get('shop'):
            p['shop']['image'] = Image.open(os.path.join(os.path.dirname(path), p['shop']['art'])).convert('RGBA')
    if len({p['code'] for p in packs}) != len(packs):
        sys.exit('two packs use the same code')
    packs.decks = data.get('decks', [])
    for d in packs.decks:
        if not re.fullmatch(r'[A-Z0-9-]{1,31}', d['code']):
            sys.exit(f'deck code {d["code"]!r}: use letters, digits and "-"')
        d['image'] = Image.open(os.path.join(os.path.dirname(path), d['art'])).convert('RGBA')
    if len({d['code'] for d in packs.decks}) != len(packs.decks):
        sys.exit('two decks use the same code')
    return packs


def logo_page(image):
    """The 512x256 logo page with `image` fitted (and centred) into the area the tile shows."""
    x0, y0, x1, y1 = LOGO_BOX
    scale = min((x1 - x0) / image.width, (y1 - y0) / image.height)
    w, h = max(1, round(image.width * scale)), max(1, round(image.height * scale))
    page = Image.new('RGBA', (512, 256), (0, 0, 0, 0))
    page.alpha_composite(image.resize((w, h), Image.LANCZOS), (x0 + (x1 - x0 - w) // 2, y0 + (y1 - y0 - h) // 2))
    return page


# --- shop trial decks ("decks" in packs/packs.json) ----------------------------------------------------
# The shop's "Buy Deck" list (tabs 0 D-SD, 1 D-LTD, 2 D-SS, 3 D-TD, 4 DZ-SD, 5 VG-TD) = shop_buy.tbb section 1
# rows (u32 deck index, u32 price, u32 tab, u32 recipe id, 3 x u32 0). Each deck index has a supply_list.tbb
# section 1 row (char code[32], u16 index, u16 paid-DLC id, u32 group: TD05-07 have 4), a name / description in
# supply_list.mbb sections 2 / 3 (keyed by index) and box art [language/en/]ui/supply/trial_deck_language/
# <code>_deck.tpc (512x512; the game's TD01 box sits in about 120,28-394,484). Buying gives the recipe's cards
# and deck: deck_recipe_<standard|vintage>.tbb section 0 = headers (18 u16: id, 0, clan, key card, 1, 1, 88, 42,
# 39, first vanguard, 0 x 5, 257, 0, 0 for TD01-TD07), section k+1 = header k's list (u16 card id, u16 copies).
# The game's own: indexes 0-22 (standard) and 100-106 (TD01-TD07: 500 VP, tab 5, recipes 24-29 and 150);
# recipe ids in use 1-156.
RECIPE_PATH = 'table/common/deck_recipe/deck_recipe_{}.tbb'
DECK_ART_PATH = 'ui/supply/trial_deck_language/{}_deck.tpc'
DECK_ART_TEMPLATE = 'TD05'
DECK_ART_BOX = (118, 28, 394, 484)


def deck_page(image):
    x0, y0, x1, y1 = DECK_ART_BOX
    scale = min((x1 - x0) / image.width, (y1 - y0) / image.height)
    w, h = max(1, round(image.width * scale)), max(1, round(image.height * scale))
    page = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    page.alpha_composite(image.resize((w, h), Image.LANCZOS), (x0 + (x1 - x0 - w) // 2, y1 - h))
    return page


def deck_updates(arc, pristine, decks, supply, mbbs, shop_buy, lines):
    """Supply rows, texts, shop rows, recipes and box art for the shop trial decks `decks` (written into the
    tables pack_updates rebuilt from the unmodded game). Returns the recipe table + art entries."""
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(arc)}
    used_index = {struct.unpack_from('<H', r, 32)[0] for r in supply.sections[1].rows}
    recipes = {reg: tbb.Tbb(pristine.read(pristine.by_path(RECIPE_PATH.format(reg)))) for reg in REGULATIONS}
    used_recipe = {struct.unpack_from('<H', r, 0)[0] for t in recipes.values() for r in t.sections[0].rows}
    template = pristine.read(pristine.by_path(DECK_ART_PATH.format(DECK_ART_TEMPLATE))) if decks else None
    out, touched = [], set()
    for d in decks:
        reg = d.get('regulation', 'vintage')
        t = recipes[reg]
        # The shop's deck preview takes the recipe header ROW from the deck index (index - 100 for vintage, the
        # index itself for standard; 0x140248550), while buying looks the recipe up by id: so the index must point
        # at the row this recipe is appended to (TD01-TD07 = 100-106 = vintage rows 0-6). Recipe ids <= 299 (save
        # bit 1600 + id), shop rows <= 98 (save bit 1900 + row; 1999 is used elsewhere).
        row = len(t.sections[0].rows)
        idx, rid = (100 + row if reg == 'vintage' else row), int(d['recipe'])
        if d.get('index') is not None and int(d['index']) != idx:
            sys.exit(f'deck {d["code"]}: index must be {idx} (= {"100 + " if reg == "vintage" else ""}its recipe row), '
                     f'not {d["index"]}')
        if idx in used_index or rid in used_recipe or not 1 <= rid <= 299:
            sys.exit(f'deck {d["code"]}: index {idx} or recipe {rid} is already used (or recipe id outside 1-299)')
        if len(shop_buy.sections[1].rows) > 98:
            sys.exit(f'deck {d["code"]}: the shop deck list has no room (row 99+ collides with save flag 1999)')
        used_index.add(idx)
        used_recipe.add(rid)
        cards = []
        for code, n in d['cards']:
            if code not in ids:
                sys.exit(f'deck {d["code"]}: card {code} is not installed')
            cards.append((ids[code], int(n)))
        total = sum(n for _, n in cards)
        if total != 50:
            lines.append(f'deck       {d["code"]}: WARNING {total} cards (a trial deck has 50)')
        clan = CLANS[d['clan'].lower()] if isinstance(d['clan'], str) else int(d['clan'])
        t.sections[0].rows.append(struct.pack('<18H', rid, 0, clan, ids[d['key']], 1, 1, 88, 42, 39,
                                              ids[d['first_vanguard']], 0, 0, 0, 0, 0, 257, 0, 0))
        t.sections.insert(len(t.sections[0].rows), tbb.Tbl(4, [struct.pack('<HH', c, n) for c, n in cards]))
        touched.add(reg)
        supply.sections[1].rows.append(d['code'].encode('ascii').ljust(32, b'\0') +
                                       struct.pack('<HHI', idx, 0, int(d.get('group', 4))))
        for lang, m in mbbs.items():
            for sec, field in ((2, 'name'), (3, 'description')):
                text = d.get(field, {}).get(lang) or d.get(field, {}).get('en') or ''
                m.sections[sec].set(idx, text.replace('\n', ''))   # U+E001 = the game's line break
        shop_buy.sections[1].rows.append(struct.pack('<7I', idx, int(d['price']), int(d['tab']), rid, 0, 0, 0))
        page = renamed_texture(encode(template, deck_page(d['image'])), f'{d["code"]}_deck.dds')
        for prefix in LOGO_PREFIXES:
            out.append((entry_for(arc, prefix + DECK_ART_PATH.format(d['code'])), page))
        lines.append(f'deck       {d["code"]}: shop deck {idx} (tab {d["tab"]}, {d["price"]} VP), {reg} recipe {rid}, '
                     f'{len(cards)} different cards / {total}, box art')
    for reg in REGULATIONS:            # always written, from the unmodded table: removing a deck removes its recipe
        t = recipes[reg]
        if len(t.sections) != len(t.sections[0].rows) + 1:
            sys.exit(f'deck_recipe_{reg}: {len(t.sections)} sections for {len(t.sections[0].rows)} recipes')
        e = arc.by_path(RECIPE_PATH.format(reg))
        out.append((e, stored(arc, e, t.build())))
    return out


def pack_updates(arc, packs, lines=None, remove_codes=(), check_engine=False):
    """Filter tiles for `packs`, always built from the unmodded tables (so rebuilding gives the same bytes);
    an empty list puts the unmodded tables back. Logos of `remove_codes` (and of every pack) that the unmodded
    game does not have are dropped from the index when they are not wanted any more."""
    lines = [] if lines is None else lines
    pristine = Archive(APP_DIR, BACKUP_INDEX) if os.path.exists(BACKUP_INDEX) else Archive(APP_DIR)
    supply = tbb.Tbb(pristine.read(pristine.by_path(SUPPLY_TBB)))
    plist = tbb.Tbb(pristine.read(pristine.by_path(PACK_LIST)))
    mbbs = {lang: tbb.Tbb(pristine.read(pristine.by_path(p))) for lang, p in SUPPLY_MBB.items()}
    shop_buy = tbb.Tbb(pristine.read(pristine.by_path(SHOP_BUY)))
    rows = supply.sections[0].rows
    if len(plist.sections) != len(rows):
        sys.exit(f'pack_list has {len(plist.sections)} sections for {len(rows)} packs: not the game files this tool knows')
    codes = {r[:32].split(b'\0')[0].decode('ascii') for r in rows}
    ids = {card_code_of(r): card_id_of(r) for r in master_rows(arc)}
    template = pristine.read(pristine.by_path(LOGO_PATH.format(LOGO_TEMPLATE)))
    out = []
    for p in packs:
        idx = len(rows)
        if idx > MAX_PACK_INDEX:
            sys.exit(f'pack {p["code"]}: the filter has room for {MAX_PACK_INDEX + 1} packs')
        if p['code'] in codes:
            sys.exit(f'pack {p["code"]} is already one of the game\'s packs')
        cards = sorted(cid for code, cid in ids.items() if code.startswith(tuple(p['cards'])))
        if not cards:
            sys.exit(f'pack {p["code"]}: no installed card matches {p["cards"]}')
        rows.append(p['code'].encode('ascii').ljust(32, b'\0') + struct.pack('<HHII', idx, 0, 0, int(p['sort'])))
        plist.sections.append(tbb.Tbl(4, [struct.pack('<I', c) for c in cards]))
        for lang, m in mbbs.items():
            for sec, field in ((0, 'name'), (1, 'description')):
                text = p.get(field, {}).get(lang) or p.get(field, {}).get('en') or ''
                m.sections[sec].set(idx, text.replace('\n', ''))
        page = renamed_texture(encode(template, logo_page(p['image'])), f'{p["code"]}_LogoPack.dds')
        for prefix in LOGO_PREFIXES:
            e = entry_for(arc, prefix + LOGO_PATH.format(p['code']))
            out.append((e, page))
        lines.append(f'pack       {p["code"]}: filter tile {idx} (sort {p["sort"]}), {len(cards)} cards, logo')
        if p.get('shop'):
            out += shop_updates(arc, pristine, p, idx, cards, shop_buy, lines)
    decks = list(getattr(packs, 'decks', ()))
    out += deck_updates(arc, pristine, decks, supply, mbbs, shop_buy, lines)
    wanted = {p['code'] for p in packs}
    shop_wanted = {p['code'] for p in packs if p.get('shop')}
    deck_wanted = {d['code'] for d in decks}
    for code in sorted(set(remove_codes) - shop_wanted - deck_wanted):
        paths = [rate_path(code)] + [prefix + LISTPACK_PATH.format(code) for prefix in LOGO_PREFIXES]
        paths += [prefix + DECK_ART_PATH.format(code) for prefix in LOGO_PREFIXES]
        if code not in wanted:
            paths += [prefix + LOGO_PATH.format(code) for prefix in LOGO_PREFIXES]
        for path in paths:
            e = arc.by_path(path)
            if e and not pristine.by_path(path):
                arc.entries.remove(e)
                arc._by_h1 = None
                lines.append(f'pack       removed {path}')
    if len(rows) - 1 > GAME_PACK_FILTER_MAX:
        lines.append(f'pack       {len(rows)} filter tiles: tiles {GAME_PACK_FILTER_MAX + 1}+ need engine v10.6.25+ '
                     f'(packfilter.c) in the game folder')
        if check_engine and not engine_has_pack_filter():
            sys.exit(f'{len(rows)} Booster Pack tiles: the game keeps only {GAME_PACK_FILTER_MAX + 1} without engine '
                     f'v10.6.25+ (packfilter.c). Build engine/ and run "modtool.py engine-install" first.')
    for path, table in [(SUPPLY_TBB, supply), (PACK_LIST, plist), (SHOP_BUY, shop_buy)] + [(SUPPLY_MBB[l], m) for l, m in mbbs.items()]:
        e = arc.by_path(path)
        out.append((e, stored(arc, e, table.build())))
    out += bundle_updates(arc, out)
    return out


def cmd_build_packs(args):
    packs = PackList() if args.remove else load_packs()
    loaded = load_packs() if args.remove else PackList()
    remove = [p['code'] for p in loaded] + [d['code'] for d in loaded.decks]
    if args.dry_run:
        arc, mod_pack = Archive(APP_DIR), None
    else:
        require_game_closed()
        arc, mod_pack = open_for_modding()
    lines = []
    out = pack_updates(arc, packs, lines, remove_codes=remove, check_engine=not args.dry_run)
    print('\n'.join(lines) or 'no packs: the unmodded pack tables')
    if args.dry_run:
        print(f'Dry run: {len(out)} files built, nothing written.')
        return
    commit(arc, mod_pack, out)
    print(f'{"Removed" if args.remove else "Built"} {len(packs) or len(remove)} filter pack(s).')


def cmd_engine_install(_args):
    require_game_closed()
    if not os.path.exists(ENGINE_DLL):
        sys.exit(f'{ENGINE_DLL} is missing: run engine\\build.bat first')
    if os.path.exists(game_dll()) and not is_engine_dll(game_dll()):
        sys.exit(f'{game_dll()} exists and is not the fan engine; refusing to overwrite it')
    shutil.copy2(ENGINE_DLL, game_dll())
    print(f'Engine installed: {game_dll()} (log: vgdd2_engine.log next to it)')


def cmd_engine_uninstall(_args):
    require_game_closed()
    if not os.path.exists(game_dll()):
        print('Engine not installed.')
        return
    if not is_engine_dll(game_dll()):
        sys.exit(f'{game_dll()} is not the fan engine; leaving it alone')
    os.remove(game_dll())
    print('Engine removed (cards that use engine mechanics fall back to doing nothing for those parts).')


def cmd_status(_args):
    print(f'VGDD2.exe: {exepatch.Exe(EXE_PATH).state()}')
    print(f'Engine (dinput8.dll): {engine_state()}')
    arc = Archive(APP_DIR)
    last = arc.npacks - 1
    if not is_mod_pack(arc.pack_path(last)):
        print(f'Unmodded ({arc.npacks} packs).')
        return
    modded = [e for e in arc.entries if e.pack == last]
    print(f'Modded: {len(modded)} entries served from data.lpkg.{last}. Backup: {BACKUP_INDEX}')


def cmd_patch_exe(_args):
    require_game_closed()
    exe = exepatch.Exe(EXE_PATH)
    state = exe.state()
    if state == 'patched':
        print('VGDD2.exe is already patched.')
        return
    if state != 'original':
        sys.exit(f'VGDD2.exe is {state}; not patching. After a game update the patch needs re-checking.')
    os.makedirs(os.path.dirname(BACKUP_EXE), exist_ok=True)
    shutil.copyfile(EXE_PATH, BACKUP_EXE)
    exe.patch()
    tmp = EXE_PATH + '.tmp'
    exe.save(tmp)
    if exepatch.Exe(tmp).state() != 'patched':
        os.remove(tmp)
        sys.exit('patched copy failed verification; VGDD2.exe left unchanged')
    os.replace(tmp, EXE_PATH)
    print(f'Patched VGDD2.exe (1024px card faces now display at normal size). Original saved to {BACKUP_EXE}')


def cmd_unpatch_exe(_args):
    require_game_closed()
    exe = exepatch.Exe(EXE_PATH)
    state = exe.state()
    if state != 'patched':
        sys.exit(f'VGDD2.exe is {state}; nothing to undo (Steam "Verify integrity" restores it in any case).')
    exe.unpatch()
    tmp = EXE_PATH + '.tmp'
    exe.save(tmp)
    if exepatch.Exe(tmp).state() != 'original':
        os.remove(tmp)
        sys.exit('unpatched copy failed verification; VGDD2.exe left unchanged')
    os.replace(tmp, EXE_PATH)
    print('VGDD2.exe restored to the original code.')


def cmd_restore(_args):
    arc = Archive(APP_DIR)
    mod_path = arc.pack_path(arc.npacks - 1)
    if not is_mod_pack(mod_path):
        print('Archive is not modded; nothing to restore.')
        return
    if not os.path.exists(BACKUP_INDEX):
        sys.exit(f'Backup {BACKUP_INDEX} is missing; use Steam "Verify integrity of game files" instead.')
    shutil.copyfile(BACKUP_INDEX, arc.index_path)
    os.remove(mod_path)
    print('Restored the original index and removed', os.path.basename(mod_path))


def main():
    sys.stdout.reconfigure(errors='replace')  # Japanese names on a non-UTF-8 console
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('card-art', help="replace a card's art")
    c.add_argument('code', help='card number, e.g. D-LBT04/002')
    c.add_argument('image', help='full card image (any format Pillow reads)')
    c.add_argument('--no-illust', action='store_true', help='leave the oval illustration (_ILLUST) alone')
    c.add_argument('--illust-crop', help='x0,y0,x1,y1 region of the image to use for the illustration')
    c.set_defaults(func=cmd_card_art)
    a = sub.add_parser('add-card', help='add a new card cloned from an existing one (stats + abilities)')
    a.add_argument('donor', help='card to copy stats and abilities from, e.g. D-PR/084')
    a.add_argument('code', help='new card number, e.g. D-PR/9001 (its set must already exist)')
    a.add_argument('image', help='full card image for the face and illustration')
    a.add_argument('--name', required=True, help='card name (all languages unless --name-jp)')
    a.add_argument('--name-jp', help='Japanese name')
    a.add_argument('--reading-jp', help='Japanese name reading in katakana (used for sorting)')
    a.add_argument('--flavor', default='', help='flavour text (\\n for a line break)')
    a.add_argument('--flavor-jp', help='Japanese flavour text')
    a.add_argument('--illustrator', default='Fan mod')
    a.add_argument('--id', type=int, help='card id (default: next free id after the set)')
    a.add_argument('--illust-crop', help='x0,y0,x1,y1 region of the image to use for the illustration')
    a.add_argument('--dry-run', action='store_true', help='build and preview everything, write nothing')
    a.set_defaults(func=cmd_add_card)
    g = sub.add_parser('give-card', help='own copies of a card in your save (backs the save up first)')
    g.add_argument('code', help='card number, e.g. D-PR/9001')
    g.add_argument('--copies', type=int, default=4)
    g.add_argument('--slot', type=int, default=0, help='save slot (SV_<slot>.dat)')
    g.set_defaults(func=cmd_give_card)
    sub.add_parser('my-cards', help='list your custom cards with the nation and grade to find them under').set_defaults(func=cmd_my_cards)
    rc = sub.add_parser('remove-card', help='take one of your custom cards out of the game data and save')
    rc.add_argument('code')
    rc.add_argument('--keep-save', action='store_true', help='leave the save untouched')
    rc.add_argument('--slot', type=int, default=0)
    rc.set_defaults(func=cmd_remove_card)
    bc = sub.add_parser('build-card', help='build cards (stats, abilities, text, art) from JSON specs, one commit')
    bc.add_argument('spec', nargs='+', help='card spec .json files and/or folders of them (see cards/README.md)')
    bc.add_argument('--dry-run', action='store_true')
    bc.add_argument('--show', action='store_true', help='with --dry-run: decode the built ability rows and choices')
    bc.add_argument('--keep-art', action='store_true', help='skip textures the card already has (data-only rebuild)')
    bc.add_argument('--no-copies', action='store_true',
                    help="leave the save alone (a rebuild would otherwise reset owned copies to the specs' \"copies\")")
    bc.set_defaults(func=cmd_build_card)
    sa = sub.add_parser('show-abilities', help="decode cards' ability rows into readable fields")
    sa.add_argument('codes', nargs='+', help='card numbers, e.g. D-PR/084')
    sa.add_argument('--raw', action='store_true', help='also list unnamed fields')
    sa.set_defaults(func=cmd_show_abilities)
    st = sub.add_parser('search-text', help='find real cards whose name or text matches a regex (to pick bases)')
    st.add_argument('pattern', help='regex, case-insensitive, matched against name and ability text')
    st.add_argument('--jp', action='store_true', help='search the Japanese text')
    st.add_argument('--all', action='store_true', help='also list reprints with identical text')
    st.add_argument('--full', action='store_true', help='print whole texts')
    st.add_argument('--limit', type=int, default=40)
    st.add_argument('--pristine', action='store_true', help='search the unmodded game only')
    st.set_defaults(func=cmd_search_text)
    sub.add_parser('ability-catalog', help='(re)build ability_labels.json + ability_catalog.md from game data').set_defaults(func=cmd_ability_catalog)
    s = sub.add_parser('sync-bundles', help='copy modded tables into the COMP bundles the game actually loads')
    s.add_argument('--dry-run', action='store_true')
    s.set_defaults(func=cmd_sync_bundles)
    d = sub.add_parser('import-dd1', help="use Dear Days 1's 1024px card faces where DD2 kept the same card")
    d.add_argument('--dd1', default=DD1_APP_DIR, help='Dear Days 1 app folder (default: %(default)s)')
    d.add_argument('--dry-run', action='store_true', help='only write the report')
    d.add_argument('--experimental', action='store_true', help='import even though unpatched DD2 crops 1024px faces')
    d.set_defaults(func=cmd_import_dd1)
    sub.add_parser('patch-exe', help='patch VGDD2.exe so 1024px card faces display correctly').set_defaults(func=cmd_patch_exe)
    sub.add_parser('unpatch-exe', help='undo patch-exe').set_defaults(func=cmd_unpatch_exe)
    sub.add_parser('status').set_defaults(func=cmd_status)
    d = sub.add_parser('patch', help='apply (or --remove) a patch to real cards (cards/patches/*.json)')
    d.add_argument('file')
    d.add_argument('--remove', action='store_true')
    d.add_argument('--dry-run', action='store_true')
    d.add_argument('--show', action='store_true', help='with --dry-run: decode the first two patched cards')
    d.set_defaults(func=cmd_patch)
    d = sub.add_parser('build-icons', help='draw the badges of icons/icons.json into the card-text atlas '
                                           '(and the unit state badges into the fight sheet)')
    d.add_argument('--dry-run', action='store_true')
    d.set_defaults(func=cmd_build_icons)
    d = sub.add_parser('fix-text', help="fix typos in the game's own text (text_fixes.json)")
    d.add_argument('--dry-run', action='store_true')
    d.add_argument('--remove', action='store_true', help='put the unmodded text back')
    d.set_defaults(func=cmd_fix_text)
    d = sub.add_parser('set-fps', help='EXPERIMENTAL: game logic / draw frame rate in scene_setting.json (no argument = show)')
    d.add_argument('fps', nargs='?', help='logic ticks per second (also the draw rate unless --draw), or "reset"')
    d.add_argument('--draw', help='frames drawn per second, if different')
    d.add_argument('--dry-run', action='store_true')
    d.set_defaults(func=cmd_set_fps)
    d = sub.add_parser('build-packs', help='add the deck builder "Booster Pack" filter tiles of packs/packs.json')
    d.add_argument('--dry-run', action='store_true')
    d.add_argument('--remove', action='store_true', help='put the unmodded pack tables back')
    d.set_defaults(func=cmd_build_packs)
    sub.add_parser('engine-install', help='copy engine/dinput8.dll (engine extension) into the game folder').set_defaults(func=cmd_engine_install)
    sub.add_parser('engine-uninstall', help='remove the engine extension from the game folder').set_defaults(func=cmd_engine_uninstall)
    sub.add_parser('restore').set_defaults(func=cmd_restore)
    args = p.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
