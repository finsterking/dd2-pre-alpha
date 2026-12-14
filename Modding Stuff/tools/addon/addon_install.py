"""Vintage tester add-on: adds our cards to the original author's VGDD2 Fan Mod and installs it with THEIR installer.

Put this add-on's files into the author's extracted package folder (next to install.exe), then:
  install-addon.bat     (= python addon_install.py install)   merge the add-on into data/package.json, run their installer
  uninstall-addon.bat   (= python addon_install.py remove)    put their package.json back, uninstall, reinstall theirs alone

Their data/package.json is kept as data/package.author.json the first time (and again whenever a new author package was
extracted over the folder). Nothing else of theirs is changed: our files live in data/addon/.
"""
import json
import multiprocessing
import os
import shutil
import subprocess
import sys

import addon_textures

# install-addon.exe (make_addon_exe.py) = this file frozen with Python + Pillow, for testers without Python; it sits in the
# package folder and runs the author's installer from source/ on disk, like their install.exe
FROZEN = getattr(sys, 'frozen', False)
SOURCE = os.path.join(os.path.dirname(sys.executable), 'source') if FROZEN else os.path.dirname(os.path.abspath(__file__))
PKG_DIR = os.path.dirname(SOURCE)
DATA = os.path.join(PKG_DIR, 'data')
PACKAGE, AUTHOR_COPY = os.path.join(DATA, 'package.json'), os.path.join(DATA, 'package.author.json')
ADDON = os.path.join(DATA, 'addon', 'addon.json')
PACKS_OUT = os.path.join(DATA, 'packs', 'packs_addon.json')
FIRST_EXTRA_TILE = 56          # the game's own packs are 0-55; the fan packs follow in packs.json order
LAST_FIGHTER = 199             # add-on 57-62 + the fighter pack's 63-99 / 110-152 (engine vt27); the author's tools stop at 57
NAV_MENU_MAX = 256             # navigator menu rows: the add-on engine's navlimit.c grows the game's 58 to 256
VOICE_GROUPS = (115, 105, 113, 110, 107, 103, 100, 97, 94, 91, 88, 85)   # always-loaded sound groups (make_custom_fighter.py)
NEW_VOICE_GROUPS = (116, 127)  # groups added to the sound list when those are full (engine vt27 voicegroups.c loads them)
SWITCHES = os.path.join(DATA, 'addon', 'switches.json')   # 1.8.12: the switches window's choices (sets off, RP fighters on)
DLC_RP = os.path.join(DATA, 'addon', 'dlc_rp', 'dlc.json')   # 1.8.12: the private RP fighters DLC, extracted over the add-on
PACK = os.path.join(DATA, 'addon', 'fighter_pack', 'pack.json')   # the EX / ZERO fighter pack, extracted over the add-on
PACK_ENGINE = 27               # the pack's fighters need engine vt27+
VERSIONS_FILE = 'vgdd2_cpu_versions.tsv'   # next to VGDD2.exe: the engine's CPU versions list (cpuversion.c, +vt5)
SKINS_FILE = 'vgdd2_skins.tsv' # next to VGDD2.exe: the fighter pack's outfit list (skins.c, +vt28); choices: vgdd2_skins.txt
SKINS_ENGINE = 28              # pack 1.1.0+ outfits need engine vt28+


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


def run_theirs(*args):
    installer = os.path.join(SOURCE, 'fanmod_install.py')
    if not os.path.exists(installer):
        sys.exit('source/fanmod_install.py not found: extract this add-on INTO the author\'s package folder')
    cmd = [os.path.join(PKG_DIR, 'install.exe'), *args, '--no-pause'] if FROZEN else [sys.executable, installer, *args]
    r = subprocess.run(cmd, cwd=PKG_DIR)
    if r.returncode:
        sys.exit(r.returncode)


def fighter_pack(addon):
    """pack.json of the EX / ZERO fighter pack when it was extracted over this add-on, else None. Its fighters need the add-on
    engine vt27+ (numbers past 62, voice groups 116-127)."""
    if not os.path.exists(PACK):
        return None
    engine = int(addon['engine_version'].lstrip('vt'))
    if engine < PACK_ENGINE:
        sys.exit(f'The fighter pack needs add-on 1.8.2 or newer (engine vt{PACK_ENGINE}); this add-on has {addon["engine_version"]}')
    pack = load(PACK)
    # DZ-BT12.1.3 ships the pack's fighters too (our PR 10), but pack 1.1.3+ is newer (2026-11-16 pictures, cut-ins, voices, unit
    # ride lines; user: "the fighter pack was left out ... did all the changes not get installed"): its files replace the package's
    # copies (merged_chars: a path given twice keeps the later source's file; each fighter's spec stays listed once)
    need = pack.get('needs_addon')          # pack 1.1.1+: packed chars_pack.bin.xz
    if need and tuple(map(int, need.split('.'))) > tuple(map(int, addon['version'].split('.'))):
        sys.exit(f'Fighter pack {pack["version"]} needs add-on {need} or newer; this add-on is {addon["version"]}')
    if pack.get('skins') and engine < SKINS_ENGINE:     # its Reverse fighters are outfits only: without the engine they would vanish
        sys.exit(f'Fighter pack {pack["version"]} needs add-on 1.8.3 or newer (engine vt{SKINS_ENGINE}); this add-on has {addon["engine_version"]}')
    return pack


def flac_restore(json_path):
    """1.8.9: the WAVs a .json's build stored as FLAC (addon_pack.flac_encode: row offset -1, json "flac" list) decoded back to their
    exact bytes into <name>_flac.bin / <name>_flac.json beside it (sha256 checked), which merged_chars lays over the source (a path
    given twice keeps the later file). The source files stay as shipped; rebuilt only when the .flac changed. None: nothing stored."""
    import hashlib
    import io
    base = json_path[:-len('.json')]
    idx = load(json_path)
    if not idx.get('flac'):
        return None
    out_json, out_bin, stamp_path = base + '_flac.json', base + '_flac.bin', base + '_flac.stamp'
    stamp = f"{os.path.getsize(base + '.flac')}:{os.path.getmtime(base + '.flac')}:{os.path.getmtime(json_path)}"
    if os.path.exists(out_json) and os.path.exists(stamp_path) and open(stamp_path).read() == stamp:
        return out_json, out_bin
    try:
        import soundfile as sf
    except ImportError:
        sys.exit('The voices are stored as FLAC: run install-addon.exe (it carries the FLAC decoder), or "pip install soundfile"')
    print(f'Unpacking {len(idx["flac"])} voice files (FLAC -> WAV, exact)...')
    where = {}
    with open(base + '.flac', 'rb') as src, open(out_bin, 'wb') as out:
        for sha, at, size, head, tail in idx['flac']:
            src.seek(at)
            samples, _ = sf.read(io.BytesIO(src.read(size)), dtype='int16', always_2d=True)
            data = bytes.fromhex(head) + samples.astype('<i2').tobytes() + bytes.fromhex(tail)
            if hashlib.sha256(data).hexdigest() != sha:
                sys.exit(f'{os.path.basename(base)}.flac: a voice file did not unpack to its original bytes ({sha[:12]})')
            where[sha] = out.tell()
            out.write(data)
    rows = [[p, where[d], size, d, *rest] for p, at, size, d, *rest in idx['files'] if at < 0 and d in where]
    save(out_json, {'format': idx.get('format'), 'specs': [], 'files': rows, 'lips': {}})
    with open(stamp_path, 'w') as f:
        f.write(stamp)
    return out_json, out_bin


def merged_chars(pkg, addon):
    """The author's fan fighters + ours in one export (their installer reads one chars.json + chars.bin): their chars.bin
    with ours appended, under data/addon/chars/. Rebuilt only when either side changed."""
    if not addon.get('chars') and not addon.get('dlc_rp'):
        return pkg['chars']
    theirs_json = os.path.join(DATA, pkg['chars'])
    ours_json = os.path.join(DATA, addon['chars'])
    sources = [(theirs_json, os.path.join(os.path.dirname(theirs_json), 'chars.bin')),
               (ours_json, os.path.join(os.path.dirname(ours_json), 'chars_addon.bin'))]
    if addon.get('dlc_rp'):             # 1.8.12: the RP fighters DLC
        rp_json = os.path.join(DATA, addon['dlc_rp']['chars'])
        sources.append((rp_json, os.path.join(os.path.dirname(rp_json), 'chars_addon.bin')))
    pack = fighter_pack(addon)
    if pack:
        pack_json = os.path.join(DATA, pack['chars'])
        sources.append((pack_json, os.path.join(os.path.dirname(pack_json), 'chars_pack.bin')))
    if addon.get('voice_updates'):      # 1.8.7: our voice files for THEIR fighters (levels, Emi's ZERO voice): last, so they win
        vo_json = os.path.join(DATA, addon['voice_updates'])
        sources.append((vo_json, os.path.join(os.path.dirname(vo_json), 'chars_voices.bin')))
    # 1.8.9: each of our sources' FLAC-stored voices, rebuilt exactly, right after it (its rows there have offset -1)
    expanded = []
    for js, b in sources:
        expanded.append((js, b))
        restored = flac_restore(js) if js != theirs_json else None
        if restored:
            expanded.append(restored)
    sources = expanded
    out_dir = os.path.join(DATA, 'addon', 'chars')
    out_json, out_bin, stamp_path = (os.path.join(out_dir, n) for n in ('chars.json', 'chars.bin', 'merged.stamp'))
    # DZ-BT13.3.3: no joined chars.bin on disk any more (it was his 8.5 GB copied + ours). His chars.bin is read out of
    # chars.bin.xz (packblob.Blob); the joined chars.json's offsets point into JoinedBlob, which his export_updates gets
    # from packblob.open_blob(out_bin).
    sys.path.insert(0, SOURCE)
    import packblob
    if os.path.exists(out_bin):
        size = os.path.getsize(out_bin)
        os.remove(out_bin)
        print(f'Removed the old joined fighters file ({size / 1e9:.1f} GB): the fighters are read from their own files now')
    parts = [packblob.open_blob(b) for _, b in sources]
    on_disk = [b if os.path.isfile(b) else b + '.xz' for _, b in sources]
    stamp = 'joined2:' + ':'.join(f'{p.size}:{os.path.getmtime(f)}' for p, f in zip(parts, on_disk)) + \
        (f":{os.path.getmtime(PACK)}" if pack else '')                # pack.json's hidden list changes the specs
    if not (os.path.exists(out_json) and os.path.exists(stamp_path) and open(stamp_path).read() == stamp):
        print('Joining the fan fighters: ' + ' + '.join(f'{p.size / 1e6:.0f} MB' for p in parts) + ' (once per version)...')
        a = load(theirs_json)
        files, lips, specs, shift = list(a['files']), dict(a['lips']), list(a['specs']), parts[0].size
        for (js, _), part in zip(sources[1:], parts[1:]):
            b = load(js)
            files += [[p, at + shift if at >= 0 else at, size, digest, *rest] for p, at, size, digest, *rest in b['files']]
            lips.update({n: [at + shift, size] for n, (at, size) in b['lips'].items()})
            keys = {s['id'] for s in specs}
            specs += [s for s in b['specs'] if s['id'] not in keys]
            shift += part.size
        last = {p.lower(): k for k, (p, *_) in enumerate(files)}         # a path given twice: the later source's file only
        files = [f for k, f in enumerate(files) if last[f[0].lower()] == k]
        hidden = set(pack.get('hidden', [])) if pack else set()   # pack 1.1.0: Reverse fighters that are outfits only (skins.c)
        specs = [dict(s, navigator=False) if s['id'] in hidden else s for s in specs]
        save(out_json, {**a, 'specs': specs, 'files': files, 'lips': lips})
        with open(stamp_path, 'w') as f:
            f.write(stamp)
    # his export_updates skips its own sha256 pass when the reader is packed (his part is): check our unpacked parts here
    import hashlib
    for (js, b), part in zip(sources[1:], parts[1:]):
        if not part.packed:
            for p, at, size, digest, *_ in load(js)['files']:
                if at >= 0 and (at + size > part.size or hashlib.sha256(part.read(at, size)).hexdigest() != digest):
                    sys.exit(f'{p} is damaged in {os.path.relpath(b, PKG_DIR)}: extract the add-on / DLC zip again')
    JoinedBlob.register(packblob, out_bin, parts)
    return os.path.relpath(out_json, DATA).replace('\\', '/')


class JoinedBlob:
    """DZ-BT13.3.3: the author's chars.bin (read out of its .xz) and ours, read as one file at the offsets merged_chars
    gives (part k starts where part k-1 ends), so no joined copy is written."""
    JOINED = {}

    def __init__(self, parts):
        self.parts, self.starts, at = parts, [], 0
        for p in parts:
            self.starts.append(at)
            at += p.size
        self.size, self.packed = at, any(p.packed for p in parts)

    def read(self, at, n):
        import bisect
        out = []
        while n > 0:
            k = bisect.bisect_right(self.starts, at) - 1
            part, off = self.parts[k], at - self.starts[k]
            take = min(n, part.size - off)
            if take <= 0:
                raise ValueError('joined fighters: read past the end')
            out.append(bytes(part.read(off, take)))
            at, n = at + take, n - take
        return b''.join(out)

    def close(self):
        pass

    @classmethod
    def register(cls, packblob, path, parts):
        cls.JOINED[os.path.normcase(os.path.abspath(path))] = cls(parts)
        if not getattr(packblob.open_blob, 'dd2_joined', False):
            orig = packblob.open_blob

            def open_blob(p):
                return cls.JOINED.get(os.path.normcase(os.path.abspath(p))) or orig(p)
            open_blob.dd2_joined = True
            packblob.open_blob = open_blob


def merged_text_fixes(pkg, addon):
    """1.8.5: their text_fixes.json + ours (Buddyfight: nation 19's name / description and races 99-240, "old": null = a new
    row, which their text_fix_updates adds). A key both have: theirs stays."""
    if not addon.get('text_fixes'):
        return pkg.get('text_fixes')
    theirs = load(os.path.join(DATA, pkg['text_fixes'])) if pkg.get('text_fixes') else {'fixes': []}
    have = {(f['path'], f['section'], f.get('key')) for f in theirs['fixes']}
    ours = [f for f in load(os.path.join(DATA, addon['text_fixes']))['fixes'] if (f['path'], f['section'], f.get('key')) not in have]
    theirs['fixes'] = theirs['fixes'] + ours
    save(os.path.join(DATA, 'addon', 'text_fixes_merged.json'), theirs)
    return 'addon/text_fixes_merged.json'


def pair_lookup_patch(modtool):
    """Ours 2026-11-27: two archive files may share h1 when h2 differs (G-BT11/102's illustration vs a stock pack-44
    file). Every archive lookup in the exe bsearches the pair (h1, h2) (comparator 0x1403aed00); their lpkg looked at h1
    only, so entry_for stopped the install with "hash collision". Same fix as our tools/donor_modtool (PR candidate)."""
    arc_cls = modtool.Archive
    if getattr(arc_cls, 'dd2_pairs', False):
        return

    def by_h1(self, h1):
        if self._by_h1 is None:
            self._by_h1, self._by_key = {}, {}
            for e in self.entries:
                self._by_h1.setdefault(e.h1, e)
                self._by_key[(e.h1, e.h2)] = e
        return self._by_h1.get(h1)

    def by_path(self, path):
        h1, h2 = modtool.path_hash(path)
        e = self.by_h1(h1)
        return e if self.version == sys.modules[arc_cls.__module__].INDEX_VERSION_DD1 else self._by_key.get((h1, h2))

    def entry_for(arc, path):
        e = arc.by_path(path)
        if e:
            return e
        e = modtool.Entry(*modtool.path_hash(path), 0, 0, 0, 0)
        arc.entries.append(e)
        # 1.8.32 (his DZ-BT13.1.2 entry_for): the lookups gain the new entry instead of being dropped; a full install adds
        # ~33000 new paths and rebuilding ~83000 entries after each one "took longer than everything else" (his note)
        if arc._by_h1 is not None and getattr(arc, '_by_key', None) is not None:
            arc._by_h1.setdefault(e.h1, e)
            arc._by_key[(e.h1, e.h2)] = e
        else:
            arc._by_h1 = None
        return e

    arc_cls.by_h1, arc_cls.by_path, arc_cls.dd2_pairs = by_h1, by_path, True
    modtool.entry_for = entry_for


def token_rows_patch(modtool, rows):
    """1.8.5: their token_updates stops on a token row the table lacks (Buddyfight's tokens use row 19 = nation 19, which
    retail has no row for): the token table, whenever it is loaded, gets an empty row for each of `rows` it lacks (as our
    tools/apply_token_rows.token_table)"""
    import struct
    load_table = modtool.load_table

    def patched(arc, e):
        t = load_table(arc, e)
        if rows and e is not None and getattr(arc.by_path(modtool.TOKEN_TABLE), 'h1', None) == e.h1:
            sec = t.sections[0]
            have = {struct.unpack_from('<I', r, 0)[0] for r in sec.rows}
            for n in sorted(set(rows) - have):
                sec.rows.append(struct.pack('<I', n) + bytes(len(sec.rows[0]) - 4))
        return t
    modtool.load_table = patched


def nation_icons_step(modtool, addon):
    """1.8.5: the Buddyfight (nation 19) flag + emblems for the engine's collabnat.c: two pages and four sprites appended to
    ui/common/icon/icon (flag 199, emblems 200-202, each a copy of nation 1's sprite with the page swapped), as our
    sets/dz_tb_buddyfight/_data/nation_icons.py. The game preloads the sheet from COMP bundles (.gtx and .tpc in two
    different ones): each pair is built from its OWN copies, so the bundles never get the author's vintage flag pages (a .tpc
    whose pages its .gtx lacks hung the title screen, 2026-11-07). The standalone pair gets the same additions."""
    ni = addon.get('nation_icons')
    if not ni:
        return
    import atlas
    import comp
    names = [ni['sheet'] + '.gtx', ni['sheet'] + '.tpc']
    ours = tuple(pg['name'].lower() for pg in ni['pages'])

    def add(gtx_data, tpc_data):
        gtx, nbf = atlas.Gtsf(gtx_data), atlas.Nbf(tpc_data)
        if any(p[0].lower().startswith(ours) for p in nbf.pages):
            return 'already there'
        if gtx.nsprites != ni['first_sprite']:
            return f'{gtx.nsprites} sprites, expected {ni["first_sprite"]}'
        page_index = {}
        for pg in ni['pages']:
            name = pg['name'] + '.dds'
            at = next((i for i, x in enumerate(nbf.pages) if x[0].lower() > name.lower()), len(nbf.pages))
            nbf.pages.insert(at, [name, open(os.path.join(DATA, pg['dds']), 'rb').read()])
            page_index[pg['name']] = gtx.add_page(pg['name'], [tuple(pg['rect'])])
        for k, (like, page) in enumerate(ni['sprites']):
            (at,) = gtx.sprite_parts(like)
            part = bytearray(gtx.gtsh[at:at + 52])
            part[0:4] = page_index[page].to_bytes(4, 'little')
            part[4:8] = (0).to_bytes(4, 'little')
            got = gtx.append_sprite([part], gtx.record(like)[2:], [gtx.colour_record(at)])
            if got != ni['first_sprite'] + k:
                sys.exit(f'Buddyfight icon sprite {k} landed on {got}')
        gtx.check_colours()
        return gtx.build(), nbf.build()

    arc, mod_pack = modtool.open_for_modding()
    reps, notes = [], []
    entries = [arc.by_path(n) for n in names]
    r = add(arc.read(entries[0]), arc.read(entries[1]))
    if isinstance(r, str):
        notes.append(f'standalone sheet: {r}')
    else:
        reps += [(e, modtool.stored(arc, e, d)) for e, d in zip(entries, r)]
    holding = modtool.bundles_holding(arc, names)                  # {bundle h1: [member names]}
    where = {n: next((b for b, ms in holding.items() if n in ms), None) for n in names}
    if None in where.values():
        notes.append('no COMP bundle holds the sheet')
    else:
        bundles = {b: comp.Bundle(arc.read(arc.by_h1(b))) for b in set(where.values())}
        data = {n: next(m[1] for m in bundles[where[n]].members if m[0] == n) for n in names}
        r = add(data[names[0]], data[names[1]])
        if isinstance(r, str):
            notes.append(f'bundled sheet: {r}')
        else:
            for n, d in zip(names, r):
                bundles[where[n]].replace(n, d)
            for b, bundle in bundles.items():
                e = arc.by_h1(b)
                reps.append((e, modtool.stored(arc, e, bundle.build())))
    if reps:
        modtool.commit(arc, mod_pack, reps)
    print(f'Buddyfight flag: icon sheet sprites {ni["first_sprite"]}-{ni["first_sprite"] + len(ni["sprites"]) - 1}: '
          f'{len(reps)} file(s) written' + (' (' + '; '.join(notes) + ')' if notes else ''))


CLAN_LIKE = 190    # Cray Elemental's clan logo on UI sheet 9: one 246 x 48 part (clans 2-25 = 166-189, same shape)


def add_clan_logo(gtx_data, tpc_data, page, image, replace=None):
    """One language's ui/common/icon/icon_language pair (UI sheet 9) + a clan logo on a new page: a new last sprite = a copy of
    sprite 190 on it, or (replace = a clan sprite, 166-190) that sprite pointed at it, so the sprite count stays. Returns
    (gtx, tpc), or why not (str). No new sprite number is fixed: the author's grade icon sets come first (194+), and the engine
    (cardfilter.c) finds the Touken logo as the first single-part 246 x 48 sprite past the game's 194."""
    import atlas
    gtx, nbf = atlas.Gtsf(gtx_data), atlas.Nbf(tpc_data)
    dds = page + '.dds'
    if any(p[0].lower() == dds.lower() for p in nbf.pages):
        return 'already there'
    ats = gtx.sprite_parts(CLAN_LIKE) if gtx.nsprites > CLAN_LIKE else []
    if len(ats) != 1 or tuple(gtx.part(ats[0])[4:6]) != image.size:
        return f'sprite {CLAN_LIKE} is not a {image.size[0]} x {image.size[1]} clan logo'
    pic, rects = atlas.pack_page([image], 1, 2)
    nbf.pages.insert(next((i for i, x in enumerate(nbf.pages) if x[0].lower() > dds.lower()), len(nbf.pages)),
                     [dds, atlas.dds_rgba(pic)])
    if len(nbf.pages) > atlas.UI_SHEET_MAX_PAGES:
        return f'{len(nbf.pages)} texture pages, the game loads {atlas.UI_SHEET_MAX_PAGES}'
    new_page = gtx.add_page(page, rects)
    if replace is not None:
        ats = gtx.sprite_parts(replace) if 166 <= replace <= CLAN_LIKE else []
        if len(ats) != 1:
            return f'sprite {replace} is not a clan logo'
        at = ats[0]
        _, _, x, y, w, h = gtx.part(at)
        if (w, h) != image.size:
            return f'sprite {replace} is not a {image.size[0]} x {image.size[1]} clan logo'
        gtx.set_part(at, new_page, 0, x, y, w, h)
        return gtx.build(), nbf.build()
    part = bytearray(gtx.gtsh[ats[0]:ats[0] + 52])
    part[0:4] = new_page.to_bytes(4, 'little')
    part[4:8] = (0).to_bytes(4, 'little')
    gtx.append_sprite([part], gtx.record(CLAN_LIKE)[2:], [gtx.colour_record(ats[0])])
    gtx.check_colours()
    return gtx.build(), nbf.build()


def add_clan_logos(gtx, tpc, logos):
    """add_clan_logo for each of `logos` (one pair) in turn; (gtx, tpc) if any changed it, else why not (str)"""
    from PIL import Image
    changed, why = False, []
    for lg in logos:
        r = add_clan_logo(gtx, tpc, lg['page'], Image.open(os.path.join(DATA, lg['image'])).convert('RGBA'), lg.get('replace'))
        if isinstance(r, str):
            why.append(f'{lg["page"]}: {r}')
        else:
            (gtx, tpc), changed = r, True
    return (gtx, tpc) if changed else '; '.join(why)


def clan_logo_step(modtool, addon):
    """2026-11-30 card filter: the Touken Ranbu clan logo (clan 27, engine cardfilter.c) on every language copy of UI sheet 9,
    after the author's grade icon sets, and the English copy's Cray Elemental logo (the game's sprite 190 says "Clay";
    "replace": 190 = that sprite pointed at our page). Each copy = the standalone pair and the COMP bundle pair the game
    preloads, each built from its OWN current bytes (as nation_icons_step); a page a copy already has is left."""
    logos = addon.get('clan_logos')
    if not logos:
        return
    import comp
    arc, mod_pack = modtool.open_for_modding()
    pairs = {}                              # one job per sheet copy: two logos on one copy must build on each other
    for lg in logos:
        pairs.setdefault((lg['lang'] + lg['sheet'] + '.gtx', lg['lang'] + lg['sheet'] + '.tpc'), []).append(lg)
    jobs = [(list(names), lambda g, t, lgs=lgs: add_clan_logos(g, t, lgs)) for names, lgs in pairs.items()]
    holding = modtool.bundles_holding(arc, [n for names, _ in jobs for n in names])   # {bundle h1: [member names]}
    reps, notes, bundles, touched = [], [], {}, set()
    for names, add in jobs:
        entries = [arc.by_path(n) for n in names]
        if None in entries:
            notes.append(f'{names[0]}: not in the game')
            continue
        r = add(arc.read(entries[0]), arc.read(entries[1]))
        if isinstance(r, str):
            notes.append(f'{names[0]}: {r}')
        else:
            reps += [(e, modtool.stored(arc, e, d)) for e, d in zip(entries, r)]
        where = {n: next((b for b, ms in holding.items() if n in ms), None) for n in names}
        if None in where.values():
            notes.append(f'{names[0]}: no COMP bundle holds it')
            continue
        for b in set(where.values()):
            if b not in bundles:
                bundles[b] = comp.Bundle(arc.read(arc.by_h1(b)))
        r = add(*(next(m[1] for m in bundles[where[n]].members if m[0] == n) for n in names))
        if isinstance(r, str):
            notes.append(f'{names[0]} (bundled): {r}')
            continue
        for n, d in zip(names, r):
            bundles[where[n]].replace(n, d)
            touched.add(where[n])
    for b in touched:
        e = arc.by_h1(b)
        reps.append((e, modtool.stored(arc, e, bundles[b].build())))
    if reps:
        modtool.commit(arc, mod_pack, reps)
    print(f'clan logos (Touken Ranbu, English Cray Elemental): {len(reps)} file(s) written' + (' (' + '; '.join(notes) + ')' if notes else ''))


def merged_icons(pkg, addon):
    """Their icons.json + our navigator pictures and card-text badges (next to theirs, so their images keep their relative
    paths). Badge codes must follow theirs without a gap; if their package took a code ours use, stop (our texts name the code)."""
    if not addon.get('navigator_pictures') and not addon.get('badges') and not addon.get('dlc_rp'):
        return pkg['icons']
    theirs = os.path.join(DATA, pkg['icons'])
    icons = load(theirs)
    pack = fighter_pack(addon)
    for extra in [addon.get('navigator_pictures'), addon.get('dlc_rp') and addon['dlc_rp']['navigator_pictures'],
                  pack and pack['navigator_pictures']]:
        if extra:
            have = {p['character'] for p in icons.get('navigator_pictures', [])}
            icons['navigator_pictures'] = icons.get('navigator_pictures', []) + [
                p for p in load(os.path.join(DATA, extra)) if p['character'] not in have]
    codes = [b['code'] for b in icons.get('badges', [])]
    ours = addon.get('badges', [])
    if ours and (set(codes) & {b['code'] for b in ours} or max(codes, default=49) + 1 != ours[0]['code']):
        sys.exit(f'the author\'s package has card-text icons {codes}, the add-on needs its own at {[b["code"] for b in ours]}: '
                 f'get the add-on made for your author version')
    icons['badges'] = icons.get('badges', []) + ours
    out = os.path.join(os.path.dirname(theirs), 'icons_addon.json')
    save(out, icons)
    return os.path.relpath(out, DATA).replace('\\', '/')


def raise_atlas_limit():
    """atlas.add_nav_pictures checks characters 47-57 a second time; its layout is generic (pictures in character order,
    sprite 232 + character - 47), so only the check moves to LAST_FIGHTER. The function is recompiled from its own source with
    that one number changed; a changed author file stops here instead of guessing."""
    import inspect
    import textwrap
    import atlas
    src = textwrap.dedent(inspect.getsource(atlas.add_nav_pictures))
    if f"chars[-1] > {LAST_FIGHTER}" in src:      # DZ-BT12.1.3+: theirs takes 47-199 itself (our PR 10)
        return
    old = "chars[-1] > 57"
    if src.count(old) != 1:
        sys.exit('atlas.add_nav_pictures changed in this author version: the add-on cannot add its fighters')
    code = compile(src.replace(old, f"chars[-1] > {LAST_FIGHTER}").replace("characters 47-57", f"characters 47-{LAST_FIGHTER}"),
                   inspect.getsourcefile(atlas), 'exec')
    exec(code, atlas.__dict__)


def raise_nav_menu_limit():
    """fanchars.table_updates stops at 58 navigator menu rows (the game's own limit, exe 0x1401e1410); the add-on engine's
    navlimit.c raises it to NAV_MENU_MAX, so the check follows (recompiled from its own source, as raise_atlas_limit)."""
    import inspect
    import textwrap
    import fanchars
    # DZ-BT12.1.3+: theirs has all of it (our PR 10): 256 menu rows, empty achievement rows, new voice groups 116-127
    if (getattr(fanchars, "NAV_MENU_MAX", 0) >= NAV_MENU_MAX and tuple(getattr(fanchars, "TAIL_GROUPS", ())) == VOICE_GROUPS
            and (min(fanchars.NEW_GROUPS), max(fanchars.NEW_GROUPS)) == NEW_VOICE_GROUPS):
        return
    src = textwrap.dedent(inspect.getsource(fanchars.table_updates))
    edits = [
        ("if len(fn.rows) > 58:", f"if len(fn.rows) > {NAV_MENU_MAX}:"),
        # the fighter pack's 110+ come after the story characters 100-109: their achievement rows N-1 need empty rows before
        # them (no decks, no unlock), as this project's make_custom_fighter.py does
        ("        at = s['id'] - 1\n",
         "        std = 0\n"
         "        while std < len(ach.rows) and struct.unpack_from('<2H', ach.rows[std]) == (std + 1, 1):\n"
         "            std += 1\n"
         "        for k in range(std + 1, s['id']):\n"
         "            ach.rows.insert(k - 1, struct.pack('<12H', k, 1, *[0] * 10))\n"
         "            lines.append(f'opponent   empty achievement row {k - 1} (character {k}, before {s[\"key\"]})')\n"
         "        at = s['id'] - 1\n"),
        # voices past the game's always-loaded groups: new groups 116-127, which the add-on engine loads (voicegroups.c, vt27)
        ("    if queue:\n        raise ValueError(f'no room in the always-loaded voice groups",
         "    while queue and FIRST_NEW_GROUP <= len(groups.rows) <= LAST_NEW_GROUP:\n"
         "        g, gcnt, gstart = len(groups.rows), 0, len(rows.rows)\n"
         "        while queue and gcnt + len(per_char[queue[0]['id']]) <= GROUP_MAX:\n"
         "            s = queue.pop(0)\n"
         "            rows.rows.extend(per_char[s['id']])\n"
         "            gcnt += len(per_char[s['id']])\n"
         "            lines.append(f'sound      {s[\"key\"]}: {len(per_char[s[\"id\"]])} rows in new always-loaded group {g}')\n"
         "        groups.rows.append(struct.pack('<III', gcnt, gstart, 2))\n"
         "    if queue:\n        raise ValueError(f'no room in the always-loaded voice groups"),
    ]
    for old, new in edits:
        if src.count(old) != 1:
            sys.exit('fanchars.table_updates changed in this author version: the add-on cannot add its fighters')
        src = src.replace(old, new)
    fanchars.FIRST_NEW_GROUP, fanchars.LAST_NEW_GROUP = NEW_VOICE_GROUPS
    exec(compile(src, inspect.getsourcefile(fanchars), 'exec'), fanchars.__dict__)
    # voices: their 2 always-loaded sound groups (115, 105) hold 12 fan fighters' rows; with ours there are 16. More of the
    # game's always-loaded groups take the rest (their code moves a group's rows to the end of the list first), the same
    # groups this project's make_custom_fighter.py uses for its 16 fan fighters (in its game since 2026-11-03)
    if tuple(fanchars.TAIL_GROUPS) != (115, 105):
        sys.exit('fanchars.TAIL_GROUPS changed in this author version: the add-on cannot place its fighters\' voices')
    fanchars.TAIL_GROUPS = VOICE_GROUPS


BUNDLE_MAP_FILE = os.path.join(DATA, 'addon', 'bundle_map.json')   # the retail 1.7.2 index, made by make_tester_addon.py


def seed_bundle_map(modtool):
    """Their first install scans every game file for COMP bundles (~9 minutes, "Indexing COMP bundles (first run only)")
    to build backup/bundle_map.json. The index only depends on the retail files, so the add-on ships it: placed right after
    their set_home, when theirs is missing and every bundle it names is in this game's index (else theirs is built)."""
    set_home = modtool.set_home

    def seeded(home, game_dir):
        set_home(home, game_dir)
        if os.path.exists(modtool.BUNDLE_MAP) or not os.path.exists(BUNDLE_MAP_FILE):
            return
        ours = load(BUNDLE_MAP_FILE)
        game = modtool.Archive(modtool.APP_DIR, modtool.BACKUP_INDEX if os.path.exists(modtool.BACKUP_INDEX) else None)
        have = {e.h1 for e in game.entries}
        game.close()
        if all(h in have for hs in ours.values() for h in hs):
            shutil.copyfile(BUNDLE_MAP_FILE, modtool.BUNDLE_MAP)
            print('Game bundle index: taken from the add-on (saves the first-run indexing)')
    modtool.set_home = seeded


def super_rows_patch(modtool, path=None):
    """1.8.5: our G-BT01 / Buddyfight rows are 'super:<id>#n' refs (DD2 Super mod rows, ours via the sets' import_super.py);
    the author's find_ability reads only 'CODE#n', so the add-on ships the rows it uses (data/addon/super_rows.json)"""
    path = path or os.path.join(DATA, 'addon', 'super_rows.json')
    rows = load(path) if os.path.exists(path) else {}
    find = modtool.find_ability

    def find_ability(arc, ref, rows_by_id=None):
        if not ref.startswith('super:'):
            return find(arc, ref, rows_by_id)
        if ref[6:] not in rows:
            sys.exit(f'no Super mod row {ref!r} in {path} (add-on build problem)')
        return int(ref[6:].partition('#')[0]), bytes.fromhex(rows[ref[6:]])
    modtool.find_ability = find_ability


def run_theirs_here(args, inplace=False):
    """Their installer in this process, with its navigator-picture limit raised to LAST_FIGHTER and its navigator menu
    limit to NAV_MENU_MAX (the add-on's engine draws and lists them). inplace: their is_dev() answers yes for this run, so
    cmd_install takes its in-place path (no restore_pristine, keep_art for unchanged art; see install_mode)."""
    sys.path.insert(0, SOURCE)
    import modtool
    from PIL import Image
    import abilities
    # 1.8.30 (ids-sprites 2026-11-28): his line wrap measures card-text badges by abilities.BADGE_PX (his 50-64 only;
    # modtool.load_icons warns on a missing one): ours get his own formula (atlas.add_badges: drawn 35 px high, box = width
    # + 1). 13.1.0: G Guardian 65 = 134. PACKAGE (saved before this call) names merged_icons' icons_addon.json
    icons_json = os.path.join(DATA, load(PACKAGE).get('icons') or 'icons/icons.json')
    if os.path.exists(icons_json):
        for b in load(icons_json).get('badges', []):
            if b['code'] not in abilities.BADGE_PX:
                with Image.open(os.path.join(os.path.dirname(icons_json), b['image'])) as im:
                    abilities.BADGE_PX[b['code']] = round(im.width * 35 / im.height) + 1

    def load_nav_pictures(path=None):
        path = path or modtool.ICONS_FILE
        if not os.path.exists(path):
            return []
        spec = load(path)
        out = [(p['character'], p['name'], Image.open(os.path.join(os.path.dirname(path), p['image'])).convert('RGBA'),
                int(p['anchor'])) for p in spec.get('navigator_pictures', [])]
        chars = [c for c, _, _, _ in out]
        if out and (len(set(chars)) != len(chars) or min(chars) < 47 or max(chars) > LAST_FIGHTER):
            sys.exit(f'navigator pictures: characters 47-{LAST_FIGHTER}, each once')
        return out
    modtool.load_nav_pictures = load_nav_pictures
    super_rows_patch(modtool)
    # (1.8.47: the Buddyfight third race 'race3' @0x38 is gone with Buddyfight, 2026-12-06; no card we ship sets it)
    token_rows_patch(modtool, load(ADDON).get('token_rows', []))
    pair_lookup_patch(modtool)
    seed_bundle_map(modtool)
    raise_atlas_limit()
    raise_nav_menu_limit()
    import fanmod_install
    if inplace:
        if 'fresh = not is_dev(home) and all(c in codes for c in manifest)' not in open(fanmod_install.__file__, encoding='utf-8').read():
            sys.exit('fanmod_install.py changed in this author version: the add-on cannot update in place, run install-addon-full.bat')
        fanmod_install.is_dev = lambda home: True
    else:
        # full build (1.8.18, H: 1.8.17 -> 1.8.18 2026-11-22): his installer wipes to the original game files only when every
        # card of the old install is in this package (+ older_codes); one old add-on card that is gone made it build ON TOP of
        # the old tables, keeping that install's choice labels -> "choice label 3326 belongs to the game or another card".
        # He drops those codes from the manifest after the build anyway, so drop them first and get the clean rebuild.
        _load_manifest = fanmod_install.load_manifest

        def load_manifest():
            m = _load_manifest()
            codes = fanmod_install.package_codes(fanmod_install.load_package())
            gone = sorted(c for c in m if c not in codes)
            if gone:
                print(f'{len(gone)} card(s) of the old install are not in this package, so the whole game is rebuilt: '
                      f'{", ".join(gone[:8])}{" ..." if len(gone) > 8 else ""}')
            return {c: v for c, v in m.items() if c in codes}
        fanmod_install.load_manifest = load_manifest
    sys.argv =[os.path.join(SOURCE, 'fanmod_install.py'), 'install', '--no-pause', *args]
    # card pictures on every core (addon_textures.py); an in-place update renders almost none, so it runs as theirs
    # 1.8.29 (bug-desk-3): his 13.0.x renders ahead on 16 threads (cards_ahead) and keeps unchanged textures (TextureKeep).
    # Our prebuilt textures skipped TextureKeep's signature (1.8.28-T: 1 kept, 6693 rendered) and rendered every card twice;
    # his threads alone render 20.9 cards/s vs 7.8 for both (bench_bugdesk/bench_render_20261128.log). Ours only for old authors.
    own = hasattr(modtool, 'cards_ahead') and hasattr(fanmod_install, 'TextureKeep')
    stop = None if inplace or own else addon_textures.install(modtool, SOURCE, PACKAGE, DATA)
    try:
        fanmod_install.main()
    except SystemExit as e:
        if e.code not in (None, 0):
            sys.exit(e.code)
    finally:
        if stop:
            stop()
    return modtool


def cpu_step(modtool, addon, append_versions=False):
    """Our CPU opponents (recipes, achievement rows) and AI scripts, written into the game after their installer.
    append_versions (1.8.12, the RP fighters DLC): its CPU versions go after the add-on's list instead of replacing it."""
    if not addon.get('cpu'):
        return
    import struct
    import tbb
    cpu = load(os.path.join(DATA, addon['cpu']))
    arc, mod_pack = modtool.open_for_modding()
    reps = []
    for reg in ('standard', 'vintage'):
        path = f'table/common/deck_recipe/deck_recipe_{reg}.tbb'
        e = arc.by_path(path)
        t = modtool.load_table(arc, e)
        if len(t.sections) != len(t.sections[0].rows) + 1:
            sys.exit(f'{path}: unexpected layout, CPU decks not added')
        have = {struct.unpack_from('<H', r)[0] for r in t.sections[0].rows}
        added = 0
        for r in (x for x in cpu['recipes'] if x['table'] == reg):
            if r['id'] in have:
                continue
            t.sections[0].rows.append(bytes.fromhex(r['row']))
            t.sections.append(tbb.Tbl(4, [bytes.fromhex(d) for d in r['deck']]))
            added += 1
        if added:
            reps.append(modtool.table_out(arc, e, t))
    path = 'table/achievement/achievement.tbb'
    e = arc.by_path(path)
    t = modtool.load_table(arc, e)
    rows = t.sections[1].rows
    for a in cpu['achievement']:
        if 'fields' in a:              # 1.1.0+: the whole row; "append" = a second row of that fighter (a CPU version)
            row = struct.pack('<12H', *a['fields'])
            key = tuple(a['fields'][:2])
        else:
            row = struct.pack('<12H', a['chara'], a['regulation'], 0, 0, 0, 0, 0, *a['recipes'], 0)
            key = (a['chara'], a['regulation'])
        at = None if a.get('append') else next((i for i, r in enumerate(rows) if struct.unpack_from('<2H', r) == key), None)
        if at is not None:
            rows[at] = row
        else:
            rows.append(row)
    reps.append(modtool.table_out(arc, e, t))
    for f in cpu['lua']:
        e = modtool.entry_for(arc, f['path'])
        with open(os.path.join(os.path.dirname(os.path.join(DATA, addon['cpu'])), f['file']), 'rb') as src:
            reps.append((e, modtool.stored(arc, e, src.read())))
    reps += modtool.bundle_updates(arc, reps)
    modtool.commit(arc, mod_pack, reps)
    versions = os.path.join(os.path.dirname(modtool.APP_DIR), VERSIONS_FILE)
    if cpu.get('versions') and append_versions:
        with open(os.path.join(os.path.dirname(os.path.join(DATA, addon['cpu'])), cpu['versions']), 'rb') as src,                 open(versions, 'ab') as dst:
            dst.write(src.read())
    elif append_versions:
        pass
    elif cpu.get('versions'):            # CPU versions (F7 / VERSION button on the CPU FIGHT list): the engine reads this list
        shutil.copyfile(os.path.join(os.path.dirname(os.path.join(DATA, addon['cpu'])), cpu['versions']), versions)
    elif os.path.exists(versions):
        os.remove(versions)
    who = sorted({(a['fields'][0] if 'fields' in a else a['chara']) for a in cpu['achievement']})
    print(f'CPU opponents: rows for characters {who} with {len(cpu["recipes"])} decks, the add-on\'s CPU AI '
          f'({len(cpu["lua"])} files)' + (', CPU versions (F7 on the CPU FIGHT list)' if cpu.get('versions') else ''))


def skins_step(modtool, addon):
    """Fighter outfits (pack 1.1.0, engine vt28 skins.c): the pack's outfit list next to VGDD2.exe; without the pack it goes, so a
    saved outfit choice never points at files a removed pack took along."""
    target = os.path.join(os.path.dirname(modtool.APP_DIR), SKINS_FILE)
    pack = fighter_pack(addon)
    if pack and pack.get('skins'):
        # 1.8.10: the author's installer writes his list (DZ-BT12.1.4 has every outfit): his rows stay, the pack only adds the rows
        # he lacks ("tester packs are only things missing from the main mod")
        have = open(target, encoding='ascii').read() if os.path.exists(target) else ''
        known = set(have.splitlines())
        add = [r for r in open(os.path.join(DATA, pack['skins']), encoding='ascii').read().splitlines() if r and r not in known]
        with open(target, 'w', encoding='ascii', newline='\n') as f:
            f.write(have + ('' if not have or have.endswith('\n') else '\n') + ''.join(r + '\n' for r in add))
        print(f'Fighter outfits: {len(pack.get("hidden", []))} Reverse fighters are outfits now (F7 / R1 on NAVIGATOR CHANGE '
              'or the deck\'s Fighter list)')
    # without the pack the author's installer owns vgdd2_skins.tsv (DZ-BT12.1.3: their chars.json "skins")


def ace_step(modtool, addon):
    """Unit ride lines (pack 1.1.3, user 2026-11-16: "ship all the images and voice work"): fight lines 148+ that name one unit, played
    by the game's own fight_cardlink.tbb UniqueVoice rows (kind 13 ride / 49 stride) when that card is ridden. The author's installer
    registers lines 1-147 only and rebuilds the sound / lip-sync tables from the unmodded game, so this runs after it: sound rows
    (bank 16) in an always-loaded group, lip rows, the table rows (fan rows replaced, so a reinstall never doubles them), and the
    line files of fighters outside the pack (the pack's own are in chars_pack)."""
    import struct
    import tbb
    pack = fighter_pack(addon)
    sources = [pack['ace']] if pack and pack.get('ace') else []
    if addon.get('dlc_rp') and addon['dlc_rp'].get('ace'):      # 1.8.23: the RP fighters DLC's own unit ride lines
        sources.append(addon['dlc_rp']['ace'])
    if not sources:
        return
    fighters, folders = {}, {}
    for rel in sources:
        ace_path = os.path.join(DATA, rel)
        for n, f in load(ace_path)['fighters'].items():
            fighters[int(n)], folders[int(n)] = f, os.path.dirname(ace_path)
    arc, mod_pack = modtool.open_for_modding()
    reps = []
    e = arc.by_path('table/common/sound/snddata_win.tbb')
    t = modtool.load_table(arc, e)
    groups, rows = t.sections[1], t.sections[2]
    keys = {bytes(r[:4]) for r in rows.rows}
    new = []
    for n, f in sorted(fighters.items()):
        for line in sorted(map(int, f['lips'])):
            key = struct.pack('<HBB', (n - 47) * 256 + line - 1, 0, 16)
            if key not in keys:
                new.append(key + f'vo_{n:03d}_fight/VO_{n:03d}_FIGHT_{line:03d}.wav'.encode('ascii').ljust(64, b'\0') +
                           bytes([100, 0, 0, 0, 0, 0, 0, 0]))
    for g in (*VOICE_GROUPS, *range(NEW_VOICE_GROUPS[0], min(len(groups.rows), NEW_VOICE_GROUPS[1] + 1))):
        count, start, kind = struct.unpack('<III', groups.rows[g])
        if kind != 2 or count + len(new) > 1024:
            continue
        if start + count != len(rows.rows):          # the group must end the list: its rows move to the end, same keys
            moved = rows.rows[start:start + count]
            start = len(rows.rows)
            rows.rows.extend(moved)
        rows.rows.extend(new)
        groups.rows[g] = struct.pack('<III', count + len(new), start, kind)
        break
    else:
        if len(groups.rows) > NEW_VOICE_GROUPS[1]:
            sys.exit('unit ride lines: no room in the always-loaded voice groups')
        groups.rows.append(struct.pack('<III', len(new), len(rows.rows), 2))     # engine voicegroups.c loads 116-127
        rows.rows.extend(new)
    reps.append(modtool.table_out(arc, e, t))
    e = arc.by_path('table/fight/fight_voice/fight_voice.tbb')
    t = modtool.load_table(arc, e)
    for n, f in fighters.items():
        while len(t.sections) < n:
            t.sections.append(tbb.Tbl(80, [bytes(80)] * 147))
        lips = t.sections[n - 1].rows
        for line, row in f['lips'].items():
            while len(lips) < int(line):
                lips.append(bytes(80))
            lips[int(line) - 1] = bytes.fromhex(row)
    reps.append(modtool.table_out(arc, e, t))
    e = arc.by_path('table/fight/fight_cardlink/fight_cardlink.tbb')
    t = modtool.load_table(arc, e)
    voice = t.sections[2]
    # only the pack's fighters' rows are replaced: since DZ-BT12.1.4 the author's installer writes ride rows for its own fighters
    voice.rows = [r for r in voice.rows if struct.unpack_from('<I', bytes(r))[0] not in fighters]
    added = 0
    for n, f in sorted(fighters.items()):
        for kind, cards, lines in f['rows']:
            ids = [0x0F000000 + (n - 47) * 0x100 + line - 1 for line in lines] + [0] * (4 - len(lines))
            for k in range(0, len(cards), 5):
                chunk = cards[k:k + 5] + [0] * (5 - len(cards[k:k + 5]))
                voice.rows.append(struct.pack('<Ihh5I4i', n, kind, -1, *chunk, *ids))
                added += 1
    reps.append(modtool.table_out(arc, e, t))
    files = 0
    for n, f in fighters.items():
        if f.get('files'):
            for line in f['lips']:
                path = f'sound/vo/vo_{n:03d}_fight/VO_{n:03d}_FIGHT_{int(line):03d}.wav'
                with open(os.path.join(folders[n], str(n), os.path.basename(path)), 'rb') as src:
                    e = modtool.entry_for(arc, path)
                    reps.append((e, modtool.stored(arc, e, src.read())))
                files += 1
    reps += modtool.bundle_updates(arc, reps)
    modtool.commit(arc, mod_pack, reps)
    print(f'Unit ride lines: {len(new)} voice lines for {len(fighters)} fighters, {added} ride / stride rows, {files} files')


def friends_last_step(modtool, addon):
    """The add-on's own fighters (Matt 58, Tristen 59, Hao 60, Harvey 62; user 2026-11-17: "always have ours at the bottom of the
    list") after every fighter of the author's: the author's installer sorts the navigator list by number, which put them between
    Misaki 57 and the EX fighters. Only the rows their installer filled with fan fighters swap places (each was checked by it to
    pair with an achievement row without unlock conditions), so the pairing stays valid. The deck's Fighter list: 'l' rows in
    vgdd2_skins.tsv (skins.c lists those characters last), added when the pack's list did not bring them."""
    import struct
    if not addon.get('chars') and not addon.get('dlc_rp'):
        return
    ours = {s['id'] for c in (addon.get('chars'), addon.get('dlc_rp') and addon['dlc_rp']['chars']) if c
            for s in load(os.path.join(DATA, c))['specs']}
    arc, mod_pack = modtool.open_for_modding()
    e = arc.by_path('table/menu/fighters_note/fighters_note.tbb')
    t = modtool.load_table(arc, e)
    rows = t.sections[0].rows
    at = [i for i, r in enumerate(rows) if struct.unpack_from('<I', bytes(r))[0] & 0xFFFF >= 47]
    fans = [rows[i] for i in at]
    order = [r for r in fans if struct.unpack_from('<I', bytes(r))[0] & 0xFFFF not in ours] + \
            [r for r in fans if struct.unpack_from('<I', bytes(r))[0] & 0xFFFF in ours]
    for i, r in zip(at, order):
        rows[i] = r
    reps = [modtool.table_out(arc, e, t)]
    reps += modtool.bundle_updates(arc, reps)
    modtool.commit(arc, mod_pack, reps)
    target = os.path.join(os.path.dirname(modtool.APP_DIR), SKINS_FILE)
    have = open(target, encoding='ascii').read() if os.path.exists(target) else ''
    missing = [f'l\t{n}' for n in sorted(ours) if f'l\t{n}\n' not in have]
    # 1.8.23: the RP DLC's voice rows (skins.c "v <fighter> 0 <line>": lines 136-147 it really has, e.g. 142 G guard)
    known = set(have.splitlines())
    missing += [r for r in (addon.get('dlc_rp') or {}).get('voice_rows', []) if r not in known]
    if missing:
        with open(target, 'a', encoding='ascii', newline='\n') as f:
            f.write(('' if not have or have.endswith('\n') else '\n') + ''.join(r + '\n' for r in missing))
    print(f'Navigator / deck Fighter lists: the add-on\'s fighters {sorted(ours)} after the author\'s')


STEAM_APP_ID = '2457540'


def steam_appid_step(modtool):
    """1.8.7 (user 2026-11-16, H:\\DD2 Tester pack): a game outside Steam's steamapps folder was closed by Steam at start-up
    and Steam's own install (no add-on) started instead; steam_appid.txt next to VGDD2.exe keeps the started copy running."""
    game = os.path.dirname(modtool.APP_DIR)
    target = os.path.join(game, 'steam_appid.txt')
    if 'steamapps' in os.path.normcase(game).split(os.sep) or os.path.exists(target):
        return
    with open(target, 'w') as f:
        f.write(STEAM_APP_ID)
    print('steam_appid.txt added next to VGDD2.exe: this copy is outside Steam\'s folder, without it Steam would start its own '
          'install instead (Steam still has to be running)')


def author_package():
    """The author's package.json (refreshed when a new author package was extracted over the folder)."""
    pkg = load(PACKAGE)
    if 'addon' not in pkg:                       # plain author file: (re)take it as the author's copy
        shutil.copyfile(PACKAGE, AUTHOR_COPY)
        return pkg
    if not os.path.exists(AUTHOR_COPY):
        sys.exit('data/package.json is an add-on package but data/package.author.json is missing: extract the author\'s '
                 'package again, then run install-addon.bat')
    return load(AUTHOR_COPY)


def merged_packs(pkg, addon):
    their_file = os.path.join(DATA, pkg['packs'])
    packs = load(their_file)
    codes = [p['code'] for p in packs['packs']]
    ours = [p for p in addon['packs'] if p['code'] not in codes]
    at = min((codes.index(c) for c in addon['packs_before'] if c in codes), default=len(codes))
    packs['packs'][at:at] = ours
    # newer logos for some of THEIR packs (1.6.1: BT11's HD logo, the author ships an old 480x168 crop); paths like ours
    for p in packs['packs']:
        if p['code'] in addon.get('pack_logos', {}):
            p['logo'] = addon['pack_logos'][p['code']]
        if p['code'] in addon.get('pack_art', {}) and p.get('shop'):        # 1.8.5: HD shop art for their BT11 / BT12
            p['shop']['art'] = addon['pack_art'][p['code']]
    for d in packs.get('decks', []):                                         # 1.8.5: HD deck art for their TD08-TD12 (163x264)
        if d['code'] in addon.get('deck_art', {}):
            d['art'] = addon['deck_art'][d['code']]
    # tiles: the add-on engine's shop rows expect our packs at fixed filter tiles
    for p in ours if int(addon['engine_version'].lstrip('vt')) < 45 else []:   # vt45+: the engine finds packs by code
        tile = FIRST_EXTRA_TILE + [q['code'] for q in packs['packs']].index(p['code'])
        if tile != addon['tiles'][p['code']]:
            sys.exit(f'pack {p["code"]} would be tile {tile}, the add-on engine expects {addon["tiles"][p["code"]]}: this add-on '
                     f'was made for the author\'s {addon["for_author_version"]}, you have {pkg["version"]}. Get the add-on '
                     f'version made for it.')
    used_index = {d['index'] for d in packs.get('decks', []) if 'index' in d}   # 3.0: his standard D-TTD decks have none
    used_recipe = {r for d in packs.get('decks', []) for r in [d['recipe'], *(d.get('filler_recipes') or [])]}
    for d in addon['decks']:
        if any(x['code'] == d['code'] for x in packs.get('decks', [])):
            continue
        d = dict(d)
        while d['index'] in used_index or d['recipe'] in used_recipe:
            d['index'] += 1
            d['recipe'] += 1
        used_index.add(d['index'])
        used_recipe.add(d['recipe'])
        packs.setdefault('decks', []).append(d)
    # logos / art of THEIR packs are relative to their packs folder: so is this file
    save(PACKS_OUT, packs)
    return os.path.relpath(PACKS_OUT, DATA).replace('\\', '/')


SKIP_DIRS = {'windows', '$recycle.bin', 'system volume information', 'programdata', 'recovery', 'perflogs', 'appdata',
             'node_modules', '.git', 'msocache', 'config.msi'}


def is_game(d):
    return bool(d) and os.path.isfile(os.path.join(d, 'VGDD2.exe')) and os.path.isfile(os.path.join(d, 'app', 'data.lpkg'))


def find_games(depth=4):
    """Every Dear Days 2 folder on this PC (user 2026-11-14: "scan for all dd2 installs and ask which one"): the folders
    around this package, every Steam library, then each fixed drive down to `depth` folders."""
    found, seen = [], set()

    def add(d):
        d = os.path.abspath(d)
        # user 2026-11-25: don't list Mod Loader setups (not for the add-on) or install backup copies; a pasted folder still works
        if os.path.isdir(os.path.join(d, 'modloader')) or os.path.basename(d).lower().startswith('dd2 author backup'):
            return
        if os.path.normcase(d) not in seen and is_game(d):
            seen.add(os.path.normcase(d))
            found.append(d)
    d = PKG_DIR
    for _ in range(4):
        add(d)
        d = os.path.dirname(d)
    try:
        sys.path.insert(0, SOURCE)
        import fanmod_install
        for lib in fanmod_install.steam_libraries():
            add(os.path.join(lib, 'steamapps', 'common', 'VGDD2'))
    except Exception:                # noqa: BLE001 (an older author installer without steam_libraries: the scan below finds it)
        pass
    import ctypes
    import string
    drives = []
    try:
        mask = ctypes.windll.kernel32.GetLogicalDrives()
        for i, letter in enumerate(string.ascii_uppercase):
            root = f'{letter}:\\'
            if mask >> i & 1 and ctypes.windll.kernel32.GetDriveTypeW(root) == 3:   # 3 = DRIVE_FIXED
                drives.append(root)
    except (AttributeError, OSError):
        pass
    for root in drives:
        print(f'  looking for Dear Days 2 on {root} ...', flush=True)
        stack = [(root, 0)]
        while stack:
            d, n = stack.pop()
            add(d)
            if n >= depth:
                continue
            try:
                with os.scandir(d) as it:
                    subs = [e.path for e in it if e.is_dir(follow_symlinks=False) and e.name.lower() not in SKIP_DIRS]
            except OSError:
                continue
            for sub in subs:                 # a Steam library at any depth (Program Files (x86)\Steam is 3 deep already)
                if os.path.basename(sub).lower() == 'steamapps':
                    add(os.path.join(sub, 'common', 'VGDD2'))
            stack += [(s, n + 1) for s in subs]
    return found


def describe_game(d):
    notes = []
    if os.path.isdir(os.path.join(d, 'modloader')):
        notes.append('Mod Loader setup: NOT for the add-on')
    if os.path.isdir(os.path.join(d, 'fanmod')):
        notes.append('fan mod installed')
    if os.path.isdir(os.path.join(d, 'modding')):
        notes.append("the mod author's own dev game")
    return d + (f'   ({", ".join(notes)})' if notes else '')


def with_game(args):
    """args + --game <folder>: the folder given with --game, else every Dear Days 2 install found on this PC, and the
    tester picks one (or types another folder)."""
    if '--game' in args:
        return args
    print('Looking for Dear Days 2 installs on this PC (this can take a minute)...')
    games = find_games()
    interactive = sys.stdin is not None and sys.stdin.isatty()
    if not interactive:
        if len(games) == 1:
            return args + ['--game', games[0]]
        sys.exit('Found ' + str(len(games)) + ' Dear Days 2 installs; run again with --game "<folder with VGDD2.exe>".')
    print()
    for i, g in enumerate(games, 1):
        print(f'  {i}. {describe_game(g)}')
    if not games:
        print('  (none found)')
    while True:
        ans = input('\nInstall into which game? Type its number, or paste the folder that has VGDD2.exe: ').strip().strip('"')
        if ans.isdigit() and 1 <= int(ans) <= len(games):
            pick = games[int(ans) - 1]
        elif ans and is_game(ans):
            pick = os.path.abspath(ans)
        else:
            print('  Not a Dear Days 2 folder (it needs VGDD2.exe and app\\data.lpkg). Try again.')
            continue
        if os.path.isdir(os.path.join(pick, 'modloader')) and \
                input('  That game uses the Mod Loader; the add-on would change its files. Use it anyway? (y/N) ').strip().lower() != 'y':
            continue
        print(f'Using {pick}\n')
        return args + ['--game', pick]


def install_mode(merged, args):
    """'fresh' = the author's way: the mod pack is deleted and every card is built again from the unmodded game (every
    card picture rendered and written again, ~4 MB a card, and the fighters' 1.5 GB), 30-60 minutes on many PCs.
    'inplace' (add-on 1.1.3, user 2026-11-08: "speed up the install"): the author's installer's own in-place path (what it
    does on the author's dev game): the cards are rebuilt on top of the current install, a picture already rendered from the
    same art is kept (manifest art_key), fighter files already in the game are skipped, so only the tables are written.
    Taken when the game already holds exactly this package's cards (the installer's manifest lists them all with these ids
    and nothing else), i.e. a re-install or an update of the same cards; "fresh" on the command line forces the full build."""
    if 'fresh' in args:
        args.remove('fresh')
        return 'fresh', 'full rebuild asked for'
    sys.path.insert(0, SOURCE)
    import fanmod_install
    import modtool
    game_arg = args[args.index('--game') + 1] if '--game' in args and args.index('--game') + 1 < len(args) else None
    game = fanmod_install.find_game(game_arg)
    if not game:
        return 'fresh', 'game folder not found yet (the author\'s installer looks again)'
    dev = os.path.join(game, 'modding')
    home = dev if os.path.exists(os.path.join(dev, 'modtool.py')) else os.path.join(game, 'fanmod')
    modtool.set_home(home, game)
    manifest = fanmod_install.load_manifest()
    if not manifest:
        return 'fresh', 'first install'
    want = {c['code']: c['id'] for c in merged['cards']}
    have = {code: m.get('id') for code, m in manifest.items()}
    if have != want:
        extra, changed = sorted(set(have) - set(want)), sorted(c for c in want if c in have and have[c] != want[c])
        missing = sorted(set(want) - set(have))
        why = (f'{len(missing)} new card(s)' if missing else '') + (f', {len(extra)} card(s) no longer in the package' if extra else '') \
            + (f', {len(changed)} card id(s) changed' if changed else '')
        return 'fresh', why.strip(', ') or 'other cards installed'
    arc = modtool.Archive(modtool.APP_DIR)
    modded = modtool.is_mod_pack(arc.pack_path(arc.npacks - 1))
    plain_art = None
    if modded and merged.get('chars') and getattr(modtool, 'LCD1', None):
        # DZ-BT13.3.3: our in-place path keeps fighter files already in the game, so art an older installer stored plain
        # (~7.7 GB) is only stored compressed by the author's own update path (his InPlace / rebuild)
        import fanchars
        for path, at, size, *_ in load(os.path.join(DATA, merged['chars']))['files']:
            e = arc.by_path(path) if fanchars.stored_packed(path) else None
            if e is not None:
                plain_art = arc.read(e, False)[:4] != modtool.LCD1
                break
    arc.close()
    if not modded:
        return 'fresh', 'the game files are unmodded'
    if plain_art:
        return 'fresh', 'fan fighter art is stored plain (older installer): stored compressed once'
    return 'inplace', 'the same cards are installed already'


def unpack_first(pkg, addon):
    """The author's prepare step (part zips joined, their .xz files unpacked: DZ-BT12.1.1 ships chars.bin as .xz), then ours
    (1.8.4: chars_addon.bin / the pack's chars_pack.bin) with their packblob.py: merged_chars reads all of them before
    their installer would run its own prepare."""
    sys.path.insert(0, SOURCE)
    import fanmod_install
    import packblob
    ours = dict(addon.get('packed') or {})
    pack = fighter_pack(addon)
    if pack:
        ours.update(pack.get('packed') or {})
    # DZ-BT13.3.3: ours are read out of their .xz too (packblob.prepare registers them for open_blob), not unpacked
    problems = fanmod_install.prepare_folder(pkg) + packblob.prepare({'packed': ours}, PKG_DIR)
    packblob.drop_unpacked({'packed': ours}, PKG_DIR)       # what an older install-addon unpacked of ours
    if problems:
        sys.exit('This package folder is not ready:\n  ' + '\n  '.join(problems))


def apply_switches(addon):
    """1.8.12 (user: "like how steam does the dlc"): each set of the add-on and the RP fighters are DLCs. A set switched off
    in switches.json is left out (its cards, pack and deck; the engine finds packs by code, vt45+), the RP fighters come in
    only when their folder is there AND switched on. No switches.json = every set on, RP fighters on when present."""
    sw = load(SWITCHES) if os.path.exists(SWITCHES) else {}
    off = set(sw.get('off_sets', []))
    if off:
        if int(addon['engine_version'].lstrip('vt')) < 45:
            sys.exit('Switching sets off needs add-on engine vt45 or newer')
        addon['cards'] = [c for c in addon['cards'] if c.get('set') not in off]
        addon['packs'] = [p for p in addon['packs'] if p.get('set') not in off]
        addon['decks'] = [d for d in addon['decks'] if d.get('set') not in off]
        print('Sets switched off: ' + ', '.join(sorted(off)))
    if os.path.exists(DLC_RP) and sw.get('rp', True):
        addon['dlc_rp'] = load(DLC_RP)
        print('RP fighters DLC: on')
    return addon


def moved_ids_step(addon, args):
    """1.8.19 (2026-11-23): the author's DZ-BT12.2.7 took ids our older add-on cards had (his DZ-BT10 extras 20001-20155, his V
    series 30001+), so ours moved (addon.json "id_moves" {old: new}). Before his installer runs (it gives free copies by id), every
    save slot's collection + deck slots and its deck library get the new ids, once (marker converted_ids_<tag>.txt next to SAVELOAD),
    with a backup. Without it a saved deck of our G-TD01 would show his DZ-BT10 extra of the same number.
    1.8.25 (DZ-BT12.3.0): "id_move_sets" [{tag, moves}, ...] in order ("227", then "230": our G-EB01 ... G-CMB01 +11000 (31241-31965)), each
    converted once under its own marker; never one merged map (a 227-converted save holds HIS DZ-BT10 cards at 20001-20155)."""
    sets = addon.get('id_move_sets') or [{'tag': addon.get('id_moves_tag'), 'moves': addon.get('id_moves')}]
    for s in sets:
        _moved_ids_one({int(k): v for k, v in (s.get('moves') or {}).items()}, s.get('tag'), args)


def _moved_ids_one(moves, tag, args):
    if not moves:
        return
    sys.path.insert(0, SOURCE)
    import savedata
    import struct
    save_dir = args[args.index('--save-dir') + 1] if '--save-dir' in args else savedata.SAVE_DIR
    mark = os.path.join(os.path.dirname(os.path.normpath(save_dir)), f'converted_ids_{tag}.txt')
    if os.path.exists(mark) or not os.path.isdir(save_dir):
        return
    areas, flag, rec, slots, at0 = ((0x000, 60), (0x0F0, 10), (0x15C, 30), (0x1E8, 1)), 0x80000000, 0x258, 100, 0x4010

    def fnv(data):
        h = 2166136261
        for byte in data:
            h = ((h ^ byte) * 16777619) & 0xFFFFFFFF
        return h

    def record(buf, at):
        n = 0
        for off, count in areas:
            for k in range(count):
                o = at + off + 4 * k
                v = struct.unpack_from('<I', buf, o)[0]
                if (v & ~flag) in moves:
                    struct.pack_into('<I', buf, o, moves[v & ~flag] | (v & flag))
                    n += 1
        return n
    backup = os.path.join(os.path.dirname(os.path.normpath(save_dir)), f'backup_before_ids_{tag}')
    libdir = os.path.join(os.path.dirname(os.path.normpath(save_dir)), 'DeckLibrary')
    lines = []
    for slot in range(10):
        base = os.path.join(save_dir, f'SV_{slot:03d}.dat')
        if not os.path.exists(base):
            continue
        lib = os.path.join(libdir, 'library.bin') if slot == 0 else os.path.join(libdir, f'slot{slot:02d}', 'library.bin')
        os.makedirs(os.path.join(backup, f'slot{slot}'), exist_ok=True)
        for p in (base, base + '2', lib):
            if os.path.exists(p):
                shutil.copy2(p, os.path.join(backup, f'slot{slot}', os.path.basename(p)))
        sv = savedata.SaveFile(base)
        coll = 0
        for off, cid, *_ in sv.collection():
            if cid in moves:
                struct.pack_into('<I', sv.body, off, moves[cid])
                coll += 1
        decks = sum(record(sv.body, at0 + rec * s) for s in range(slots))
        lib_cards = 0
        b = None
        if os.path.exists(lib):
            b = bytearray(open(lib, 'rb').read())
            if b[:4] == b'VGDL' and struct.unpack_from('<I', b, 16)[0] == rec and fnv(bytes(b[:-4])) == struct.unpack_from('<I', b, len(b) - 4)[0]:
                head = 4 * 9 + 4 * slots
                lib_cards = sum(record(b, head + (4 + rec) * k + 4) for k in range(struct.unpack_from('<I', b, 8)[0]))
                struct.pack_into('<I', b, 20, fnv(bytes(sv.body[at0:at0 + rec * slots + 12])))
                struct.pack_into('<I', b, len(b) - 4, fnv(bytes(b[:-4])))
            else:
                b = None                    # a library the engine would not read either: left alone
        data = sv.to_bytes()
        for p in (base, base + '2'):
            with open(p + '.tmp', 'wb') as f:
                f.write(data)
            os.replace(p + '.tmp', p)
        if b is not None:
            with open(lib + '.tmp', 'wb') as f:
                f.write(b)
            os.replace(lib + '.tmp', lib)
        lines.append(f'slot {slot}: {coll} collection, {decks} deck, {lib_cards} library')
    with open(mark, 'w', encoding='utf-8') as f:
        f.write(f'{len(moves)} card ids moved; ' + '; '.join(lines) + f'; backup {backup}\n')
    print(f'Card numbers: {len(moves)} add-on cards moved to new numbers (the author\'s new cards use the old ones); your saves '
          f'and decks were updated ({"; ".join(lines)}). Backup: {backup}')


def cmd_install(args):
    addon = apply_switches(load(ADDON))
    pkg = author_package()
    unpack_first(pkg, addon)
    if pkg['version'] != addon['for_author_version']:
        print(f'Note: this add-on was made for the author\'s {addon["for_author_version"]}; you have {pkg["version"]}.')
    codes = {c['code'] for c in pkg['cards']}
    ids = {c['id'] for c in pkg['cards']}
    skipped = [c['code'] for c in addon['cards'] if c['code'] in codes or c['id'] in ids]
    merged = dict(pkg)
    merged['cards'] = pkg['cards'] + [c for c in addon['cards'] if c['code'] not in codes and c['id'] not in ids]
    # our fixes to some of the author's own cards (1.1.0): the same card, built from the add-on's spec
    replace = {r['code']: r['spec'] for r in addon.get('replace', [])}
    merged['cards'] = [dict(c, spec=replace[c['code']]) if c['code'] in replace else c for c in merged['cards']]
    # the author's lobby tag stays (user 2026-11-04): add-on players meet the author's players; add-on cards only work
    # against other add-on players (the readme says so)
    merged['engine'] = addon['engine']
    merged['engine_sha256'] = addon['engine_sha256']
    merged['packs'] = merged_packs(pkg, addon)
    merged['chars'] = merged_chars(pkg, addon)
    merged['icons'] = merged_icons(pkg, addon)
    merged['text_fixes'] = merged_text_fixes(pkg, addon)
    # 1.8.20-T: source files the add-on replaces (effcolor.py + the G guard green frames) get their own size / CRC in his
    # manifest, or his file check says "source/effcolor.py is from another version" and stops
    import zlib
    files = dict(merged.get('files') or {})
    for name in ('effcolor.py', 'modtool.py'):   # 1.8.25: modtool.py = his + vintage filler recipes
        rel = 'source/' + name
        path = os.path.join(SOURCE, name)
        if rel in files and addon.get('source_overrides') and name in addon['source_overrides'] and os.path.exists(path):
            data = open(path, 'rb').read()
            files[rel] = [len(data), zlib.crc32(data)] + list(files[rel][2:])
    merged['files'] = files
    merged['version'] = f'{pkg["version"]} + vintage add-on {addon["version"]}'
    merged['addon'] = {'version': addon['version'], 'author_version': pkg['version']}
    save(PACKAGE, merged)
    print(f'Vintage add-on {addon["version"]}: {len(merged["cards"]) - len(pkg["cards"])} cards added to the author\'s '
          f'{pkg["version"]} ({len(skipped)} already in it, the author\'s kept), online: the author\'s lobbies ({pkg["tag"]})')
    args = with_game(list(args))
    moved_ids_step(addon, args)     # before their installer: it gives free copies by card id
    mode, why = install_mode(merged, args)
    if mode == 'inplace':
        print('Updating in place (' + why + '): card pictures and fighter files already in the game are kept, only the '
              'tables are rebuilt. For the author\'s full rebuild run install-addon-full.bat.\n')
    else:
        print('Full build (' + why + '): every card picture is rendered and written again; a later run of '
              'install-addon.bat over this install updates in place (minutes instead of the full build).\n')
    modtool = run_theirs_here(args, inplace=mode == 'inplace')
    cpu_step(modtool, addon)
    if addon.get('dlc_rp'):
        cpu_step(modtool, addon['dlc_rp'], append_versions=True)
    skins_step(modtool, addon)
    ace_step(modtool, addon)
    friends_last_step(modtool, addon)   # after skins_step: it may add to the pack's outfit list
    steam_appid_step(modtool)
    nation_icons_step(modtool, addon)
    clan_logo_step(modtool, addon)


def cmd_remove(args):
    if not os.path.exists(AUTHOR_COPY):
        sys.exit('No add-on install found (data/package.author.json is missing).')
    author_package()                # a newer author package extracted over the folder is the author's copy now (1.8.0:
    shutil.copyfile(AUTHOR_COPY, PACKAGE)   # an old copy put back over DZ-BT12.0.0 would reinstall the old version)
    args = with_game(list(args))
    if os.path.exists(PACKS_OUT):
        os.remove(PACKS_OUT)
    icons = os.path.join(DATA, 'icons', 'icons_addon.json')
    if os.path.exists(icons):
        os.remove(icons)
    for name in ('chars.json', 'chars.bin', 'merged.stamp'):          # the joined fighters (~700 MB)
        merged = os.path.join(DATA, 'addon', 'chars', name)
        if os.path.exists(merged):
            os.remove(merged)
    print('The author\'s package.json is back. Removing everything, then installing the author\'s package alone...\n')
    k = args.index('--game')
    run_theirs('uninstall', *args[k:k + 2])   # a vgdd2_cpu_versions.tsv left next to VGDD2.exe is harmless: only the add-on engine reads it
    run_theirs('install', *args)


def ensure_pillow():
    """The author's tools need Pillow (PIL) for card pictures; their install.exe carries it, a plain Python does not
    (a tester's install-addon.bat stopped with "No module named 'PIL'"). Installed once with pip, for this user."""
    try:
        import PIL  # noqa: F401
        return
    except ImportError:
        pass
    print('Pillow (the image library the installer needs) is missing: installing it with pip, once...')
    for cmd in ([sys.executable, '-m', 'pip', 'install', '--user', 'pillow'],
                [sys.executable, '-m', 'ensurepip', '--user'],
                [sys.executable, '-m', 'pip', 'install', '--user', 'pillow']):
        r = subprocess.run(cmd)
        if r.returncode == 0 and 'ensurepip' not in cmd:
            break
    import importlib
    import site
    user_site = site.getusersitepackages()
    if user_site not in sys.path:
        sys.path.append(user_site)
    importlib.invalidate_caches()
    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit('Could not install Pillow. Open a command prompt and run:\n  python -m pip install pillow\n'
                 'then run install-addon.bat again.')
    print('Pillow installed.\n')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'install'
    ensure_pillow()
    if cmd == 'install':
        cmd_install(sys.argv[2:])
    elif cmd == 'remove':
        cmd_remove(sys.argv[2:])
    elif cmd == 'check':           # read-only: the author's file check, run through this Python (no game needed)
        sys.path.insert(0, SOURCE)
        import fanmod_install
        sys.argv = [os.path.join(SOURCE, 'fanmod_install.py'), 'check', '--no-pause']
        fanmod_install.main()
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    multiprocessing.freeze_support()   # install-addon.exe: the picture workers start as copies of the exe
    main()
