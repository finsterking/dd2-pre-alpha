"""Bake the I: install (author package + our add-on, written into its archive) into a Switch RomFS add-on.
Same output layout as bake.py, but the cards, rows, texts, name parts, races, DLC grants, shop packs and choice labels come
from the install's own tables (diffed against its retail backup index), and only install_check.check()'s passing cards go in.
Retail base = the install's retail index (byte-identical to Switch 1.7.2). Changed retail cards that pass get the install's
master row + rows + text; blocked ones stay retail. Fighters / CPU decks / trial decks: fighters.py as before.

python -X utf8 bake_install.py [--out DIR] [--skip-art] [--limit-art N]"""
import argparse, concurrent.futures, copy, hashlib, json, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'donor_modtool'), str(HERE.parent / 'mod_pipeline')]
import tbb, comp, lpkg  # noqa: E402
import bake, fighters, art_jobs, stock_check, install_check as ic  # noqa: E402
from bake import (MASTER, TEXTS, ABILITY_HOST, DLC, PACK_LIST, SUPPLY, SUPPLY_MBB, SHOP_BUY, SHOP_PACKS, SOLD,  # noqa: E402
                  FIRST_ROW, PACK_ART, SHARED_TEXT, BUNDLES, ART_VERSION, ART_WORKERS, rate_path)

MS = HERE.parents[1]
COMMON = {'jp': 'table/common/common.mbb', 'en': 'language/en/table/common/common.mbb',
          'zhch': 'language/zhch/table/common/common.mbb', 'zhtw': 'language/zhtw/table/common/common.mbb'}
RACE_SECTION = 9
PLAYABLE_TYPES = {1, 2, 4, 7, 8, 16, 22}   # unit trigger order blitz set-order base G; not 23 crest / 28 Imaginary Gift (tokens)
BADGE = ic.BADGE


class Src:
    """an archive + its four comres table bundles: read(path) = the loose file, else the bundle member"""
    def __init__(self, arc):
        self.arc = arc
        self.bundles = {b: dict(comp.Bundle(arc.read(arc.by_path(b))).members) for b in BUNDLES}

    def read(self, path):
        e = self.arc.by_path(path)
        if e:
            return self.arc.read(e)
        for members in self.bundles.values():
            if path in members:
                return members[path]
        return None

    def tbb(self, path):
        return tbb.Tbb(self.read(path))


def plain_badges(s):
    # PC-only badges -> words (install_check.INSTALL_ICONS = I:'s numbering); install_check blocked every other one
    for code, word in ic.INSTALL_ICONS.items():
        s = s.replace(BADGE + chr(code), word)
    return s


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', default=str(MS / 'output/switch/DD2 Mod Cards I'))
    p.add_argument('--switch-romfs', default=str(bake.SWITCH_DUMP))
    p.add_argument('--skip-art', action='store_true')
    p.add_argument('--limit-art', type=int, default=0, help='convert only the first N cards\' art (spot check)')
    a = p.parse_args()
    out, sw = Path(a.out) / 'romfs/app', Path(a.switch_romfs)

    r = ic.check()
    cur, ret = Src(r.cur), Src(r.orig)
    ok = set(r.ok)
    changed_ok = ok & set(r.changed)
    new_ok = sorted(ok - changed_ok)
    assert max(new_ok) < 32768, 'card ids are int16 in places (memory donor-dzbt12-3-0-adopted)'
    print(f'{len(ok)} cards: {len(new_ok)} new, {len(changed_ok)} changed retail; {len(r.why_by)} blocked')

    built = {}

    def write(path, data):
        if not path.endswith('.tpc'):
            built[path] = data
        f = out / path
        f.parent.mkdir(parents=True, exist_ok=True)
        if f.is_file() and f.stat().st_size == len(data) and f.read_bytes() == data:
            return
        f.write_bytes(data)

    # card master: retail rows, passing changed rows swapped, passing new rows appended
    t = ret.tbb(MASTER)
    t.sections[0].rows = [r.m_cur[struct.unpack_from('<I', x)[0]] if struct.unpack_from('<I', x)[0] in changed_ok else x
                          for x in t.sections[0].rows] + [r.m_cur[c] for c in new_ok]
    write(MASTER, t.build())
    master_rows = {struct.unpack_from('<I', x)[0]: x for x in t.sections[0].rows}

    # card text: columns 0-11 of passing cards from the install, column 12 (name parts) whole
    for lang, path in TEXTS.items():
        t, c = ret.tbb(path), cur.tbb(path)
        for cid in ok:
            for k in range(12):
                v = c.sections[k].get(cid)
                if v is not None:   # set(None) on an empty column re-bases it at this id
                    t.sections[k].set(cid, plain_badges(v) if k >= 4 else v)
        t.sections[12] = c.sections[12]
        write(path, t.build())

    # ability rows: changed retail cards lose their retail rows; every passing card's install rows go in one host table
    # (the game sorts all rows after loading)
    for path in r.paths:
        t = ret.tbb(path)
        before = len(t.sections[0].rows)
        t.sections[0].rows = [x for x in t.sections[0].rows if struct.unpack_from('<I', x)[0] not in changed_ok]
        if path == ABILITY_HOST:
            t.sections[0].rows += [x for cid in sorted(ok) for x in r.a_cur.get(cid, ())]
        if path == ABILITY_HOST or len(t.sections[0].rows) != before:
            write(path, t.build())

    # DLC grants: retail rows + the install's grant for a passing card, else 4 copies of a card the install sells in a
    # pack or deck, or of a playable card type (alt-art printings, special series), else none (crests, gifts)
    t, cdlc = ret.tbb(DLC), cur.tbb(DLC)
    grant = {struct.unpack_from('<I', x, 4)[0]: x for x in cdlc.sections[0].rows}
    sold = {struct.unpack('<I', x)[0] for s in cur.tbb(PACK_LIST).sections for x in s.rows}
    # + cards of any deck the install has (shop trial decks, CPU decks): tokens / markers are never in one
    sold |= {struct.unpack_from('<H', x)[0] for path in fighters.RECIPES if cur.read(path)
             for s in cur.tbb(path).sections[1:] for x in s.rows}
    have = {struct.unpack_from('<I', x, 4)[0] for x in t.sections[0].rows}
    for cid in new_ok:
        if cid in have:
            continue
        if cid in grant:
            t.sections[0].rows.append(grant[cid])
        elif cid in sold or master_rows[cid][0x3C] in PLAYABLE_TYPES:
            t.sections[0].rows.append(struct.pack('<III', 1, cid, 4))
    write(DLC, t.build())
    print(f'DLC grant rows {len(t.sections[0].rows) - len(ret.tbb(DLC).sections[0].rows)}')

    # shop: bake.py's 21 packs (switch_codemod shop.cpp knows them by row), data from the install by pack code
    sup, sb, pl = ret.tbb(SUPPLY), ret.tbb(SHOP_BUY), ret.tbb(PACK_LIST)
    csup, csb, cpl = cur.tbb(SUPPLY), cur.tbb(SHOP_BUY), cur.tbb(PACK_LIST)
    pc_row = {x[:32].split(b'\0')[0].decode(): x for x in csup.sections[0].rows}
    names = {lang: cur.tbb(path) for lang, path in SUPPLY_MBB.items()}
    mbbs = {lang: ret.tbb(path) for lang, path in SUPPLY_MBB.items()}
    assert len(sup.sections[0].rows) == FIRST_ROW and len(pl.sections) == FIRST_ROW and len(sb.sections[7].rows) == 3 * FIRST_ROW
    on_switch = set(master_rows)
    pack_codes = []
    for k, (code, _) in enumerate(SHOP_PACKS):
        idx, src = FIRST_ROW + k, pc_row[code]
        pc_idx = struct.unpack_from('<H', src, 32)[0]
        row = bytearray(src)
        struct.pack_into('<HH', row, 32, idx, 0)
        sup.sections[0].rows.append(bytes(row))
        for lang, m in mbbs.items():
            for s in (0, 1):
                v = names[lang].sections[s].get(pc_idx)
                if v is not None:
                    m.sections[s].set(idx, v)
        mine = [c for c in (struct.unpack('<I', x)[0] for x in cpl.sections[pc_idx].rows) if c in on_switch]
        sec = copy.deepcopy(pl.sections[-1])
        sec.rows = [struct.pack('<I', c) for c in mine]
        pl.sections.append(sec)
        f7 = csb.sections[7].rows   # the install's last tile (CUSTOM) has no featured rows
        feat = [struct.unpack('<I', f7[3 * pc_idx + j])[0] if 3 * pc_idx + j < len(f7) else 0 for j in range(3)]
        if k < SOLD:
            spare = [c for c in mine if c not in feat]
            feat = [c if c in on_switch else (spare.pop(0) if spare else 0) for c in feat]
            rates = tbb.Tbb(cur.read(rate_path(code)))
            for s in rates.sections:
                s.rows = [x for x in s.rows if struct.unpack_from('<I', x)[0] in on_switch]
            assert all(s.rows for s in rates.sections), f'{code}: a rate section would be empty (shop loops forever)'
            write(rate_path(code), rates.build())
        sb.sections[7].rows += [struct.pack('<I', c if c in on_switch else 0) for c in feat]
        pack_codes.append(code)
        print(f'  row {idx} {code}: {len(mine)} cards{" (sold)" if k < SOLD else " (filter tile)"}')
    # shop trial decks: bake.py's rows (fighters.py keeps their recipe rows), from the PC shared mod as before
    shared = MS / 'source/mods/shared/resources'
    ssup, ssb = tbb.Tbb((shared / SUPPLY).read_bytes()), tbb.Tbb((shared / SHOP_BUY).read_bytes())
    snames = {lang: tbb.Tbb((shared / path).read_bytes()) for lang, path in SUPPLY_MBB.items() if (shared / path).exists()}
    td_rows = ssup.sections[1].rows[len(sup.sections[1].rows):]
    td_buy = ssb.sections[1].rows[len(sb.sections[1].rows):]
    sup.sections[1].rows += td_rows
    sb.sections[1].rows += td_buy
    td_codes = []
    for x in td_rows:
        code, idx = x[:32].split(b'\0')[0].decode(), struct.unpack_from('<H', x, 32)[0]
        td_codes.append(code)
        for lang, m in mbbs.items():
            n = snames.get(lang) or snames['en']
            for s in (2, 3):
                m.sections[s].set(idx, n.sections[s].get(idx))
    write(SUPPLY, sup.build())
    write(SHOP_BUY, sb.build())
    for lang, path in SUPPLY_MBB.items():
        write(path, mbbs[lang].build())
    write(PACK_LIST, pl.build())

    # choice labels + text fixes: the install's (its rows index ITS fight_ability_select)
    for path in SHARED_TEXT:
        data = cur.read(path)
        if data:
            write(path, data)
    # fan fighters + CPU decks (fighters.cpp expects this layout); missing cards get stand-ins there
    fan_tables, fan_report = fighters.tables(ret.read, master_rows)
    for path, data in fan_tables.items():
        write(path, data)
    print('fan CPU decks:', '; '.join(fan_report) or 'no stand-ins')
    # race names: section 9 of common.mbb from the install, over whatever common.mbb we have (fighter names)
    for lang, path in COMMON.items():
        t = tbb.Tbb(built[path]) if path in built else ret.tbb(path)
        t.sections[RACE_SECTION] = cur.tbb(path).sections[RACE_SECTION]
        write(path, t.build())

    for bundle in BUNDLES:
        b = comp.Bundle(r.orig.read(r.orig.by_path(bundle)))
        swapped = [name for name, _ in b.members if name in built and b.replace(name, built[name])]
        write(bundle, b.build())
        print(bundle, 'members replaced:', len(swapped))

    (Path(a.out) / 'cards.txt').write_text('\n'.join(
        f'{master_rows[c][4:24].split(bytes(1))[0].decode()}\t{c}' for c in sorted(ok)), encoding='utf-8')
    (Path(a.out) / 'blocked_cards.json').write_text(json.dumps(
        {r.m_cur[c][4:24].split(bytes(1))[0].decode(): w for c, w in r.why_by.items()}, indent=1), encoding='utf-8')
    if a.skip_art:
        print('art skipped; out', out)
        return
    # card art of the new cards (retail cards keep their Switch art): PC DDS -> Switch XTX, cached by content hash
    cache_f = Path(a.out).parent / (Path(a.out).name + '.art_cache.json')
    try:
        cache = json.loads(cache_f.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        cache = {}
    batch, pool, converted, faces, no_face = [], [], 0, 0, []

    def flush():
        nonlocal converted
        if not batch:
            return
        if not pool:
            pool.append(concurrent.futures.ProcessPoolExecutor(max_workers=ART_WORKERS, initializer=art_jobs.init,
                                                               initargs=(str(sw),)))
        for j, data in zip(batch, pool[0].map(art_jobs.convert, [x[1:5] for x in batch], chunksize=2)):
            write(j[0], data)
            cache[j[0]] = j[5]
            converted += 1
        batch.clear()

    def add(path, size, illust, name):
        nonlocal faces
        e = r.cur.by_path(path)
        if not e or e.pack < r.orig.npacks:   # not written by the install
            return False
        faces += 1
        sig = f'{ART_VERSION}|{e.pack}|{e.offset}|{e.size}|{size}|{int(illust)}'
        if cache.get(path) == sig and (out / path).is_file():
            return True
        batch.append((path, r.cur.read(e), size, illust, name, sig))
        if len(batch) >= 120:
            flush()
        return True

    # shortcut: new cards only. The install's 222 upgraded retail faces are LTXF (PC retail texture format), which
    # xtx.dds_pixels cannot read; Switch keeps its retail face for them. Add an LTXF decoder to bake those (2026-12-05).
    todo = new_ok[:a.limit_art] if a.limit_art else new_ok
    for cid in todo:
        st, num = master_rows[cid][4:24].split(b'\0')[0].decode().split('/', 1)
        name = f'{st}_{num}'
        got = False
        for prefix in ('', 'language/en/'):
            for size in (256, 512):
                got |= add(f'{prefix}ui/card/{st}/{size}/{name}.tpc', size, False, name + '.xtx')
            add(f'{prefix}ui/cardillust/{st}/1024/{name}_ILLUST.tpc', 1024, True, name + '_ILLUST.xtx')
        if not got:
            no_face.append(f'{st}/{num}')
    flush()
    if pool:
        pool[0].shutdown()
    cache_f.write_text(json.dumps(cache), encoding='utf-8')
    # pack logos / list art of the 21 packs, from the install
    packs_art = 0
    for code in pack_codes:
        for rel in PACK_ART:
            tpl = (sw / 'language/en' / rel.format('DZ-BT08')).read_bytes()
            for prefix in ('', 'language/en/'):
                blob = cur.read(prefix + rel.format(code))
                if blob:
                    write(prefix + rel.format(code), bake.xtx.to_switch(blob, tpl, Path(rel.format(code)).stem + '.xtx'))
                    packs_art += 1
    boxes, deck_art = fighters.Templates(sw), 0
    for code in td_codes:
        for prefix in ('', 'language/en/'):
            path = f'{prefix}ui/supply/trial_deck_language/{code}_deck.tpc'
            blob = cur.read(path)
            if blob:
                write(path, bake.xtx.to_switch_pages(blob, boxes))
                deck_art += 1
    fighter_files = 0
    for path, data in fighters.files(sw):
        write(path, data)
        fighter_files += 1
    print(f'card art files {faces} ({converted} converted); cards without own face {len(no_face)}; pack art {packs_art}; '
          f'deck boxes {deck_art}; fighter files {fighter_files}')
    if no_face:
        print('no face (first 20):', no_face[:20])
    print('out', out)


if __name__ == '__main__':
    main()
