"""Bake the stock-safe cards of our mods into Switch RomFS files (data only, no engine).
The PC loader adds cards in memory at startup; the stock Switch game only reads files, so the rows, texts,
name parts and DLC grants are written into full copies of the retail tables, and the card art is converted
to XTX. Retail tables come from the PC archive (byte-identical to Switch 1.7.2, checked 2026-11-10).

python -X utf8 bake.py [--mods vintage_bt10 ...] [--out DIR] [--switch-romfs DIR]
Output: DIR/romfs/app/... for Eden (load/0100B6F01DAF6000/<name>/) or Atmosphere (contents/0100B6F01DAF6000/)."""
import argparse, concurrent.futures, copy, hashlib, json, os, re, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / 'donor_modtool'), str(HERE.parent / 'mod_pipeline')]
import lpkg, tbb, comp, abilities as ab  # noqa: E402
import stock_check, xtx, fighters, art_jobs  # noqa: E402
from name_parts import japanese_parts  # noqa: E402
import dd2_card_text  # noqa: E402

MASTER = 'table/common/cardinfo/cardinfo_new.tbb'
TEXTS = {'jp': 'table/common/card/card_text.mbb', 'en': 'language/en/table/common/card/card_text.mbb',
         'zhch': 'language/zhch/table/common/card/card_text.mbb', 'zhtw': 'language/zhtw/table/common/card/card_text.mbb'}
ABILITY_HOST = 'table/fight/card_ability/vintage/card_ability_bt01.tbb'  # the game sorts all rows after loading
DLC = 'table/common/dlc/dlc.tbb'
PACK_LIST = 'table/shop/pack/pack_list.tbb'
SUPPLY = 'table/common/supply/supply_list.tbb'
SUPPLY_MBB = {'jp': 'table/common/supply/supply_list.mbb', 'en': 'language/en/table/common/supply/supply_list.mbb',
              'zhch': 'language/zhch/table/common/supply/supply_list.mbb', 'zhtw': 'language/zhtw/table/common/supply/supply_list.mbb'}
SHOP_BUY = 'table/shop/shop_buy.tbb'
STANDARD = ['dzbt09', 'dzbt10', 'dzbt11', 'dzbt12', 'dzlbt02', 'pr', 'customs', 'collabs']   # collabs: no packs, cards by the DLC grant rows
# our sets get supply rows of their own: row 56 + k, sold ones first (shop_buy section 7 is 3 rows per index, so a sold
# pack can't follow a filter-only one). The code mod (switch_codemod shop.cpp Extra, same order) sells the first SOLD; the
# rest are deck-builder filter tiles only, as on PC. Vintage sets: own packs since 2026-11-11 (user: "all the modded
# vintage packs and tds are still missing"; before that their cards rode in retail boosters). Rows 64+ share the
# deck-builder filter's next category bits until PC packfilter.c is ported.
SHOP_PACKS = [('DZ-BT09', 'dzbt09'), ('DZ-BT10', 'dzbt10'), ('DZ-BT11', 'dzbt11'), ('DZ-BT12', 'dzbt12'),
              ('DZ-LBT02', 'dzlbt02'),
              ('BT10', 'vintage_bt10'), ('BT11', 'vintage_bt11'), ('BT12', 'vintage_bt12'), ('BT13', 'vintage_bt13'),
              ('BT14', 'vintage_bt14'), ('BT15', 'vintage_bt15'), ('BT16', 'vintage_bt16'), ('BT17', 'vintage_bt17'),
              ('EB06', 'vintage_eb06_eb09'), ('EB07', 'vintage_eb07_eb08_td12'), ('EB08', 'vintage_eb07_eb08_td12'),
              ('EB09', 'vintage_eb06_eb09'), ('EB10', 'vintage_eb10'), ('EB11', 'vintage_eb11'), ('EB12', 'vintage_eb12'),
              ('FC02', 'vintage_fc02'),
              ('D-PR-2025', 'pr'), ('CUSTOM', 'customs')]
SOLD = 21
FIRST_ROW = 56
PACK_ART = ['ui/supply/card_pack_language/logo_pack_language/{}_LogoPack.tpc',
            'ui/supply/card_pack_language/list_pack_language/{}_ListPack.tpc']


def rate_path(code):
    return f'table/shop/pack/rate/{code}/rate_{code.replace("-", "_")}.tbb'


# common.mbb (names) comes from fighters.tables(): the shared mod's plus the fan fighters' names
SHARED_TEXT = ['table/fight/fight_ability_select.tbb', 'table/fight/fight_ability_select.mbb',
               'language/en/table/fight/fight_ability_select.mbb', 'language/en/table/fight/fight_common_msg.mbb',
               'language/en/table/menu/tutorial/tutorial.mbb']
BUNDLES = ['comres/comres_table_pk.cmp'] + [f'language/{l}/comres/comres_table_pk.cmp' for l in ('en', 'zhch', 'zhtw')]
NAME_PART_COLUMN = 12
FILLER = '~unused name part {}~'  # an empty slot shifts every later part id (see modtool NAME_PART_FILLER)
ART_VERSION = 1      # bump when xtx.py's output for the same input changes: it invalidates the art cache
ART_WORKERS = max(1, min(14, (os.cpu_count() or 2) - 2))
SWITCH_DUMP = Path(r'F:/eden/user/dump/0100B6F01DAF6000/romfs/app')   # portable Eden (2026-11-11)


class Assets(dict):
    """path hash -> (pack file, offset, size); get() reads the file then (the packs are GBs: loading them all up
    front used ~20 GB of RAM); sig() names an entry without reading it"""
    def sig(self, key):
        e = super().get(key)
        if e is None:
            return None
        st = os.stat(e[0])
        return f'{e[0]}|{st.st_mtime_ns}|{st.st_size}|{e[1]}|{e[2]}'

    def get(self, key, default=None):
        e = super().get(key)
        if e is None:
            return default
        with open(e[0], 'rb') as f:
            f.seek(e[1])
            return f.read(e[2])


def mod_assets(mod):
    out = Assets()
    idx, pack = mod / 'assets.lpkg', mod / 'assets.lpkg.0'
    if not idx.exists():
        return out
    raw = lpkg.lcd1_unpack(idx.read_bytes())
    for n in range((len(raw) - 16) // 32):
        h1, h2, _, _, off, size = struct.unpack_from('<IIiiQQ', raw, 16 + 32 * n)
        out[(h1, h2)] = (pack, off, size)
    return out


def game_text(t):
    # registry text (normalize_ability_text) -> what the loader hands the game (card_text_markup.h)
    t = re.sub(r'\{i:(\d+)\}', lambda m: stock_check.TEXT_ICONS.get(int(m.group(1)), m.group(0)), t)
    t = dd2_card_text.normalize_ability_text(t)
    return ab.markup(re.sub('(?<! )', '\n', t).replace('', ''))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mods', nargs='*', help='mod folders (default: every vintage_* mod + STANDARD)')
    p.add_argument('--out', default=str(GAME / 'Modding Stuff/output/switch/DD2 Mod Cards'))
    p.add_argument('--switch-romfs', default=str(SWITCH_DUMP), help='retail Switch RomFS (art templates)')
    p.add_argument('--skip-art', action='store_true', help='tables only (art from an earlier run stays)')
    a = p.parse_args()
    # only sets the PC install has registered (a set built for vgsim only, e.g. G-TD01-03 before its install, stays out)
    mods = a.mods or sorted(m.name for m in (GAME / 'Modding Stuff/output/test_mods').glob('vintage_*')
                            if (m / 'compiled').exists() and stock_check.registered(m.name)) + STANDARD
    out = Path(a.out) / 'romfs/app'
    sw = Path(a.switch_romfs)
    arc = lpkg.Archive(str(GAME / 'app'))

    # which cards: stock-safe only
    coded = stock_check.ids_in_code()
    seen, _ = stock_check.retail_values()
    parts = japanese_parts()
    cards, rows, assets, skipped = [], [], {}, {}
    for m in mods:
        mod = GAME / 'Modding Stuff/output/test_mods' / m
        by_id = {}
        d = (mod / 'compiled/card_rows.bin').read_bytes()
        for k in range(0, len(d), 172):
            by_id[struct.unpack_from('<I', d, k)[0]] = d[k:k + 172]
        arows = {}
        if (mod / 'compiled/ability_rows.bin').exists():
            d = (mod / 'compiled/ability_rows.bin').read_bytes()
            for k in range(0, len(d), ab.ROW_SIZE):
                arows.setdefault(struct.unpack_from('<I', d, k)[0], []).append(d[k:k + ab.ROW_SIZE])
        assets[m] = mod_assets(mod)
        for c in json.load(open(mod / 'data/cards.json', encoding='utf-8')):
            cid = c['card_id']
            why = sorted({f'{g}={v}' for r in arows.get(cid, ()) for g, v in stock_check.fields(r) if v not in seen[g]})
            if any(int(i) >= 50 and int(i) not in stock_check.TEXT_ICONS
                   for t in c['text']['en']['abilities'] for i in re.findall(r'\{i:(\d+)\}', t or '')):
                why.append('mod icon')
            if cid in coded:
                why.append('handled in code')
            if stock_check.needs_rows(c) and not arows.get(cid):
                why.append('text without ability rows')
            if stock_check.g_unit_in_vintage(m, c):
                why.append('G unit in vintage')
            if why:
                skipped[c['card_number']] = why
                continue
            cards.append((m, c, by_id[cid]))
            rows += arows.get(cid, [])
    print(f'{len(cards)} cards, {len(rows)} ability rows from {len(mods)} mods; {len(skipped)} skipped (need engine)')

    built = {}

    def write(path, data):
        if not path.endswith('.tpc'):   # art (~12,600 files) is never read back; keeping it ran out of memory
            built[path] = data
        f = out / path
        f.parent.mkdir(parents=True, exist_ok=True)
        if f.is_file() and f.stat().st_size == len(data) and f.read_bytes() == data:
            return   # unchanged: leave the timestamp, robocopy then skips it
        f.write_bytes(data)

    jp_bundle = dict(comp.Bundle(arc.read(arc.by_path(BUNDLES[0]))).members)

    def retail_bytes(path):
        e = arc.by_path(path)
        return arc.read(e) if e else jp_bundle[path]

    def retail(path):
        return tbb.Tbb(retail_bytes(path))

    # card master
    t = retail(MASTER)
    have = {struct.unpack_from('<I', r)[0] for r in t.sections[0].rows}
    clash = [c['card_number'] for _, c, r in cards if struct.unpack_from('<I', r)[0] in have]
    assert not clash, f'card ids already used by retail cards: {clash[:5]}'
    t.sections[0].rows += [r for _, _, r in cards]
    write(MASTER, t.build())

    # card text, every language; column 12 = name parts (Japanese, matched against Japanese names)
    top = max(parts)
    for lang, path in TEXTS.items():
        t = retail(path)
        cols = t.sections
        for _, c, _ in cards:
            en, jp = c['text']['en'], c['text'].get('jp') or {}
            name = (jp.get('name') or en['name']) if lang == 'jp' else en['name']
            reading = (jp.get('reading') or en['reading']) if lang == 'jp' else en['reading']
            vals = [name, reading, en['flavor'] or None, en['illustrator'] or None]
            vals += [game_text(x) if x else None for x in en['abilities'][:8]]
            for k, v in enumerate(vals):
                if v is not None:
                    cols[k].set(c['card_id'], v)
        col = cols[NAME_PART_COLUMN]
        for pid in range(len(col.strings), top + 1):
            col.set(pid, parts.get(pid) or FILLER.format(pid))
        write(path, t.build())

    # ability rows
    t = retail(ABILITY_HOST)
    t.sections[0].rows += rows
    write(ABILITY_HOST, t.build())

    # DLC grants: the shared mod's table already lists our cards (dlc number, card id, copies); keep the baked ones
    ids = {struct.unpack_from('<I', r)[0] for _, _, r in cards}
    t = tbb.Tbb((GAME / 'Modding Stuff/source/mods/shared/resources' / DLC).read_bytes())
    r0 = retail(DLC)
    retail_rows = set(r0.sections[0].rows)
    t.sections[0].rows = [r for r in t.sections[0].rows if r in retail_rows or struct.unpack_from('<I', r, 4)[0] in ids]
    # newer sets are granted by a save edit on PC (grant_free_cards.py); here they ride on card-set DLC 1
    listed = {struct.unpack_from('<I', r, 4)[0] for r in t.sections[0].rows}
    t.sections[0].rows += [struct.pack('<III', 1, c['card_id'], c['copies']) for _, c, _ in cards
                           if c['card_id'] not in listed and c['copies'] > 0]
    write(DLC, t.build())
    granted = sum(r not in retail_rows for r in t.sections[0].rows)

    ids = {struct.unpack_from('<I', r)[0] for _, _, r in cards}
    shared = GAME / 'Modding Stuff/source/mods/shared/resources'
    pl = retail(PACK_LIST)

    # our packs: own supply rows (tile + shop), names, card lists, featured cards, rate files (PC data re-indexed)
    sup, sb = retail(SUPPLY), retail(SHOP_BUY)
    ssup = tbb.Tbb((shared / SUPPLY).read_bytes())
    pc_row = {r[:32].split(b'\0')[0].decode(): r for r in ssup.sections[0].rows}
    spl, ssb = tbb.Tbb((shared / PACK_LIST).read_bytes()), tbb.Tbb((shared / SHOP_BUY).read_bytes())
    names = {lang: tbb.Tbb((shared / path).read_bytes()) for lang, path in SUPPLY_MBB.items() if (shared / path).exists()}
    mbbs = {lang: retail(path) for lang, path in SUPPLY_MBB.items()}
    assert len(sup.sections[0].rows) == FIRST_ROW and len(pl.sections) == FIRST_ROW and len(sb.sections[7].rows) == 3 * FIRST_ROW
    for k, (code, mod) in enumerate(SHOP_PACKS):
        idx, src = FIRST_ROW + k, pc_row[code]
        pc_idx = struct.unpack_from('<H', src, 32)[0]
        row = bytearray(src)
        struct.pack_into('<HH', row, 32, idx, 0)
        sup.sections[0].rows.append(bytes(row))
        for lang, m in mbbs.items():
            n = names.get(lang) or names['en']
            for s in (0, 1):
                m.sections[s].set(idx, n.sections[s].get(pc_idx))
        mine = [struct.unpack('<I', r)[0] for r in spl.sections[pc_idx].rows]
        mine = [c for c in mine if c in ids]
        if k >= SOLD:  # filter tile: every baked card of its mod (the PC tile lists only some)
            mine += [c['card_id'] for mm, c, _ in cards if mm == mod and c['copies'] > 0 and c['card_id'] not in mine]
        sec = copy.deepcopy(pl.sections[-1])
        sec.rows = [struct.pack('<I', c) for c in mine]
        pl.sections.append(sec)
        feat = [struct.unpack('<I', ssb.sections[7].rows[3 * pc_idx + j])[0] for j in range(3)]
        if k < SOLD:
            spare = [c for c in mine if c not in feat]
            feat = [c if c in ids else spare.pop(0) for c in feat]
            rates = tbb.Tbb((shared / rate_path(code)).read_bytes())
            for s in rates.sections:
                s.rows = [r for r in s.rows if struct.unpack_from('<I', r)[0] in ids]
            assert all(s.rows for s in rates.sections), f'{code}: a rate section would be empty (shop loops forever)'
            write(rate_path(code), rates.build())
        sb.sections[7].rows += [struct.pack('<I', c if c in ids else 0) for c in feat]
        print(f'  row {idx} {code}: {len(mine)} cards{" (sold)" if k < SOLD else " (filter tile)"}')
    # shop trial decks (Buy Deck -> VG-TD): the PC shared rows as they are (deck index = 100 + recipe row; fighters.py
    # keeps the PC recipe tables row for row): supply section 1, shop_buy section 1, names (mbb 2 / 3), box art
    td_rows = ssup.sections[1].rows[len(sup.sections[1].rows):]
    td_buy = ssb.sections[1].rows[len(sb.sections[1].rows):]
    assert ssup.sections[1].rows[:len(sup.sections[1].rows)] == sup.sections[1].rows and len(td_rows) == len(td_buy)
    sup.sections[1].rows += td_rows
    sb.sections[1].rows += td_buy
    td_codes = []
    for r in td_rows:
        code, idx = r[:32].split(b'\0')[0].decode(), struct.unpack_from('<H', r, 32)[0]
        td_codes.append(code)
        for lang, m in mbbs.items():
            n = names.get(lang) or names['en']
            for s in (2, 3):
                m.sections[s].set(idx, n.sections[s].get(idx))
    print(f'shop trial decks: {", ".join(td_codes)}')
    write(SUPPLY, sup.build())
    write(SHOP_BUY, sb.build())
    for lang, path in SUPPLY_MBB.items():
        write(path, mbbs[lang].build())
    write(PACK_LIST, pl.build())

    # the PC shared mod's text tables (retail tables are identical on Switch): text fixes, fighter names, choice
    # labels our ability rows use. Not keyassign (PC keys) or ng_word / lobby text (no Steam lobby here).
    for path in SHARED_TEXT:
        write(path, (GAME / 'Modding Stuff/source/mods/shared/resources' / path).read_bytes())
    # fan fighters 47-57 + 61 (fighters.py): navigator list, CPU list rows + their decks and AI 0099, colours, lip sync, names
    master_rows = {struct.unpack_from('<I', r)[0]: r for r in tbb.Tbb(built[MASTER]).sections[0].rows}
    fan_tables, fan_report = fighters.tables(retail_bytes, master_rows)
    for path, data in fan_tables.items():
        write(path, data)
    print('fan CPU decks:', '; '.join(fan_report))

    # the game reads these tables from the comres table bundles (one per language, byte-identical on PC and
    # Switch); stored uncompressed (COMP) in the Switch RomFS
    for bundle in BUNDLES:
        b = comp.Bundle(arc.read(arc.by_path(bundle)))
        swapped = [name for name, _ in b.members if name in built and b.replace(name, built[name])]
        write(bundle, b.build())
        print(bundle, 'members replaced:', ', '.join(swapped))

    # card art: PC DDS -> Switch XTX, laid out like a retail file of the same size
    templates = {}
    def template(size, illust):
        key = (size, illust)
        if key not in templates:
            pat = 'ui/cardillust/D-BT01/1024' if illust else f'ui/card/D-BT01/{size}'
            f = next((sw / pat).glob('*.tpc'))
            templates[key] = f.read_bytes()
        return templates[key]
    faces = missing = 0
    # Card art is converted once per CHANGED source file: a content hash per output path is kept in art_cache.json (next to the
    # output folder, so it is not synced), and the files that do need converting run on several cores in batches
    # (a batch holds a few hundred MB of source pictures at most).
    art_cache_f = Path(a.out).parent / 'art_cache.json'   # beside the output folder (out is <out>/romfs/app): never synced to Eden
    try:
        art_cache = json.loads(art_cache_f.read_text(encoding='utf-8')) if art_cache_f.is_file() else {}
    except (OSError, ValueError):
        art_cache = {}
    art_cache = {k: v for k, v in art_cache.items() if isinstance(v, dict)}   # drop the old string-valued format
    art_batch, art_pool, art_converted = [], [], 0

    def art_flush():
        nonlocal art_converted
        if not art_batch:
            return
        if not art_pool:
            art_pool.append(concurrent.futures.ProcessPoolExecutor(
                max_workers=ART_WORKERS, initializer=art_jobs.init, initargs=(str(sw),)))
        results = art_pool[0].map(art_jobs.convert, [(j[1], j[2], j[3], j[4]) for j in art_batch], chunksize=2)
        for j, data in zip(art_batch, results):
            write(j[0], data)
            art_cache[j[0]] = {'sig': j[6], 'key': j[5]}
            art_converted += 1
        art_batch.clear()

    def art_add(path, asset_set, h, size, illust, name):
        # 1) cheap: same pack file (mtime, size) and same entry as when it was converted -> nothing to read
        # 2) the pack was rewritten (another session rebuilt the mod): read the entry and compare its content hash
        # 3) changed: convert
        ent = art_cache.get(path)
        tag = f'{ART_VERSION}|{name}|{size}|{int(illust)}'
        sig = asset_set.sig(h)
        if ent and ent['sig'] == sig and ent['key'].endswith(tag) and (out / path).is_file():
            return
        blob = asset_set.get(h)
        key = f'{hashlib.sha1(blob).hexdigest()}|{tag}'
        if ent and ent['key'] == key and (out / path).is_file():
            ent['sig'] = sig
            return
        art_batch.append((path, blob, size, illust, name, key, sig))
        if len(art_batch) >= 120:
            art_flush()

    for m, c, _ in ([] if a.skip_art else cards):
        st, num = c['card_number'].split('/', 1)
        name = f'{st}_{num}'
        got = False
        for prefix in ('', 'language/en/'):
            for size in (256, 512):
                path = f'{prefix}ui/card/{st}/{size}/{name}.tpc'
                h = lpkg.path_hash(path)
                if assets[m].sig(h):
                    art_add(path, assets[m], h, size, False, name + '.xtx')
                    faces += 1
                    got = True
            path = f'{prefix}ui/cardillust/{st}/1024/{name}_ILLUST.tpc'
            h = lpkg.path_hash(path)
            if assets[m].sig(h):
                art_add(path, assets[m], h, 1024, True, name + '_ILLUST.xtx')
                faces += 1
        missing += not got
        if not got:
            print('no own face:', m, c['card_number'])
    art_flush()
    if art_pool:
        art_pool[0].shutdown()
    if not a.skip_art:
        art_cache_f.write_text(json.dumps(art_cache), encoding='utf-8')
        print(f'card art: {art_converted} file(s) converted, {faces - art_converted} unchanged (cache)')
    # pack logo (512x256) + list art (256x512): PC DDS -> XTX laid out like DZ-BT08's
    packs_art = 0
    for code, m in ([] if a.skip_art else SHOP_PACKS):
        art = mod_assets(GAME / 'Modding Stuff/output/test_mods' / m)
        for rel in PACK_ART:
            tpl = (sw / 'language/en' / rel.format('DZ-BT08')).read_bytes()
            for prefix in ('', 'language/en/'):
                blob = art.get(lpkg.path_hash(prefix + rel.format(code)))
                if blob:
                    write(prefix + rel.format(code), xtx.to_switch(blob, tpl, Path(rel.format(code)).stem + '.xtx'))
                    packs_art += 1
    deck_art = 0
    if not a.skip_art:   # trial deck boxes: in the owning vintage mod's assets
        all_assets = Assets()
        for mod in GAME.glob('Modding Stuff/output/test_mods/vintage_*'):
            all_assets.update(mod_assets(mod))
        boxes = fighters.Templates(sw)
        for code in td_codes:
            for prefix in ('', 'language/en/'):
                path = f'{prefix}ui/supply/trial_deck_language/{code}_deck.tpc'
                blob = all_assets.get(lpkg.path_hash(path))
                if blob:
                    write(path, xtx.to_switch_pages(blob, boxes))
                    deck_art += 1
        print(f'trial deck box art files {deck_art}')
    fighter_files = 0
    for path, data in ([] if a.skip_art else fighters.files(sw)):
        write(path, data)
        fighter_files += 1
    print(f'art files {faces}; cards without own art {missing}; DLC grant rows {granted}; pack art {packs_art}; '
          f'fighter files {fighter_files}')
    (Path(a.out) / 'skipped_cards.json').write_text(json.dumps(skipped, ensure_ascii=False, indent=1), encoding='utf-8')
    (Path(a.out) / 'cards.txt').write_text('\n'.join(f'{c["card_number"]}\t{c["text"]["en"]["name"]}' for _, c, _ in cards), encoding='utf-8')
    print('out', out)


if __name__ == '__main__':
    main()
