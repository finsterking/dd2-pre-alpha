"""Dry run for baking the I: install (author package + our add-on, all written into its archive) for Switch.
Diffs the install's card tables against its own retail backup index (fanmod/backup/data.lpkg.orig: packs 0-52 are
untouched retail, the package appends one pack), then runs stock_check's gate on every new / changed card.
No files written except the report.  python -X utf8 install_check.py [out.json]"""
import sys, re, json, struct, collections, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'donor_modtool')]
import lpkg, tbb, comp, abilities as ab  # noqa: E402
import stock_check  # noqa: E402

INSTALL = Path(r'I:/Dear Days 2 Author')
# the newest package install folder (renamed on every pack: 1.8.44-T -> 1.8.45-T on 2026-12-05 emptied the code scan)
PACKAGE_ENGINE = max(Path(r"I:/Dear Days 2 Author Package/Tester Pack/Tristen's Install").glob('Install - */source/engine'),
                     key=lambda p: p.stat().st_mtime)
OUR_ENGINE = HERE.parents[1] / 'engine/src'
G_ENGINE = HERE.parents[1] / 'output/engines/engine_g_test'   # the G pieces I: runs (addon_gpieces GTEST)
# shortcut: the package's icons.json names his badges; ours follow his last code in build_text_icons order (make_addon_engine
# our_badge_code); upgrade if the add-on ever ships them elsewhere
_badges = json.load(open(PACKAGE_ENGINE.parents[1] / 'data/icons/icons.json', encoding='utf-8'))['badges']
_last = max(b['code'] for b in _badges)
INSTALL_ICONS = {b['code']: f"[{b['name']}]" for b in _badges}
INSTALL_ICONS.update({_last + 1: '[G GUARDIAN]', _last + 2: '[ULTIMATE STRIDE]', _last + 3: '[GB4]', _last + 4: '[GB8]'})
MASTER = 'table/common/cardinfo/cardinfo_new.tbb'
BUNDLE = 'comres/comres_table_pk.cmp'


TEXT_PATHS = {'jp': 'table/common/card/card_text.mbb', 'en': 'language/en/table/common/card/card_text.mbb',
              'zhch': 'language/zhch/table/common/card/card_text.mbb', 'zhtw': 'language/zhtw/table/common/card/card_text.mbb'}
BADGE = ''   # abilities.markup: {i:N} -> U+E06E + chr(N)
# cardinfo_new row fields (memory vgdd2-data-formats): (offset, struct format, mask/shift)
MASTER_FIELDS = {'set': (0x18, '<I', 16), 'nation': (0x1C, '<I', 0), 'nation2': (0x20, '<I', 0), 'clan': (0x2C, '<I', 0),
                 'race': (0x30, '<I', 0), 'race2': (0x34, '<I', 0), 'type': (0x3C, '<B', 0), 'grade': (0x3D, '<B', 0),
                 'skill': (0x3E, '<B', 0), 'rarity': (0x40, '<B', 0), 'attack': (0x58, '<I', 0), 'dlc': (0x6E, '<H', 0)}


HEART_ACTION_AT = 0xE0 + 0x3C4 + 0x68   # step 0 effect 0 action (gunits.c GU_AB_ACTION0 minus the ability's +0x48)


def keyword_open(kw):
    # switch_codemod keywords.cpp KeywordOpen (PC ms3_kw_active + kw_gate): asked as keyword 0 = active
    return kw in (45, 46, 47) or 50 <= kw <= 99 or 146 <= kw <= 255


def stat_918_ok(s):
    # switch_codemod gc1.cpp Gc1PerZone: the game actions it re-dispatches with the count
    return 1 <= s <= 3 or 5 <= s <= 7 or s in (23, 26)


def mfield(row, f):
    off, fmt, shift = MASTER_FIELDS[f]
    return struct.unpack_from(fmt, row, off)[0] >> shift


def card_refs(row):
    dec = ab.decode(row)
    for path, v in dec.items():
        if path.endswith('card_id') and v:
            yield v
        elif re.search(r'(filter\d?|replace)_value$', path) and dec.get(path[:-len('_value')], 0) & 0xFFFF == 1 and v:
            yield v


def read(arc, path, bundle):
    e = arc.by_path(path)
    return arc.read(e) if e else bundle.get(path)


def ability_paths(arc):
    names = set(re.findall(rb'card_ability_([a-z0-9_]+)\.tbb', (INSTALL / 'VGDD2.exe').read_bytes()))
    return [p for reg in ('standard', 'vintage') for s in sorted(names)
            for p in [f'table/fight/card_ability/{reg}/card_ability_{s.decode()}.tbb'] if arc.by_path(p)]


def rows_by_card(arc, paths):
    out = collections.defaultdict(list)
    for p in paths:
        for r in tbb.Tbb(arc.read(arc.by_path(p))).sections[0].rows:
            out[struct.unpack_from('<I', r)[0]].append(r)
    return out


def ids_in_code():
    # same rule as stock_check.ids_in_code, over the engine trees that exist now (author package + ours, 2026-12-05)
    pkg = list(PACKAGE_ENGINE.glob('**/*.c'))
    assert len(pkg) > 50, f'author engine sources missing at {PACKAGE_ENGINE}'
    src = pkg + list(OUR_ENGINE.glob('**/*.c')) + list(G_ENGINE.glob('*.c'))
    text = [re.sub(r'(?ms)^static void self_test_\w*\(void\)\s*\{.*?^\}', '', f.read_text(encoding='utf-8', errors='replace'))
            for f in src]
    found = {int(x) for t in text for x in re.findall(r'(?<![\w.])(\d{4,5})(?![\w.])', t)}
    return (found - stock_check.NOT_IN_CODE - stock_check.SWITCH_CODED) | stock_check.NEEDS_CODE


def retail_seen(orig, paths):
    seen = collections.defaultdict(set)
    for rows in rows_by_card(orig, paths).values():
        for r in rows:
            for g, v in stock_check.fields(r):
                seen[g].add(v)
    for g, vs in stock_check.CODE_MOD.items():
        seen[g] |= vs
    seen['zone low'] |= stock_check.ZONE_LOW_CASES
    return seen


def check():
    cur = lpkg.Archive(str(INSTALL / 'app'))
    orig = lpkg.Archive(str(INSTALL / 'app'), str(INSTALL / 'fanmod/backup/data.lpkg.orig'))
    cb = dict(comp.Bundle(cur.read(cur.by_path(BUNDLE))).members)
    ob = dict(comp.Bundle(orig.read(orig.by_path(BUNDLE))).members)
    m_cur = {struct.unpack_from('<I', r)[0]: r for r in tbb.Tbb(read(cur, MASTER, cb)).sections[0].rows}
    m_orig = {struct.unpack_from('<I', r)[0]: r for r in tbb.Tbb(read(orig, MASTER, ob)).sections[0].rows}
    paths = ability_paths(cur)
    a_cur, a_orig = rows_by_card(cur, paths), rows_by_card(orig, paths)
    # the hidden Legion heart-pick row (PC gunits.c GU_ACT_HEART, g_grants.legion_heart_row) only picks the heart under a
    # Strided G unit: no Stride on Switch (legion.cpp picks the heart itself), so it is dropped, not ported
    for cid, rows in a_cur.items():
        a_cur[cid] = [x for x in rows if struct.unpack_from('<h', x, HEART_ACTION_AT)[0] != 1948]
    new = sorted(set(m_cur) - set(m_orig))
    changed = sorted(c for c in m_orig if c in m_cur and (m_cur[c] != m_orig[c] or a_cur.get(c) != a_orig.get(c)))
    # name parts: the install writes its own into card_text column 12 (stock_check.PARTS = our old mods' list)
    cols = tbb.Tbb(read(cur, 'table/common/card/card_text.mbb', cb)).sections
    stock_check.PARTS = {cols[12].first + k for k, v in enumerate(cols[12].strings) if v}
    seen, coded = retail_seen(orig, paths), ids_in_code()

    # master-row fields: a value no retail card uses may index past a stock table (PC Touken crash 2026-12-01, no
    # cardfilter.c bounds on Switch)
    mseen = {f: {mfield(r, f) for r in m_orig.values()} for f in MASTER_FIELDS}
    # races are names (common.mbb section 9): any race I: names is data once bake.py copies that section
    common = 'language/en/table/common/common.mbb'
    races = tbb.Tbb(read(cur, common, dict(comp.Bundle(cur.read(cur.by_path(f'language/en/{BUNDLE}'))).members))).sections[9]
    named = {races.first + k for k, v in enumerate(races.strings) if v}
    mseen['race'] |= named
    mseen['race2'] |= named
    tcur = {lang: tbb.Tbb(read(cur, p, cb if lang == 'jp' else
                               dict(comp.Bundle(cur.read(cur.by_path(f'language/{lang}/{BUNDLE}'))).members))).sections
            for lang, p in TEXT_PATHS.items()}
    tret = tbb.Tbb(read(orig, TEXT_PATHS['en'], dict(comp.Bundle(orig.read(orig.by_path(f'language/en/{BUNDLE}'))).members))).sections
    retail_badges = {ord(s[i + 1]) for col in tret[4:12] for s in col.strings if s for i in range(len(s) - 1) if s[i] == BADGE}

    blockers, ok, why_by = collections.Counter(), [], {}
    for cid in new + changed:
        why = sorted({f'{g}={v}' for r in a_cur.get(cid, ()) for g, v in stock_check.fields(r) if v not in seen[g]})
        # header keywords: keywords.cpp opens the same ones the PC engine does, so every keyword acts as on PC
        why += sorted({'action 918 without a selector' for r in a_cur.get(cid, ()) for k, v in ab.decode(r).items()
                       if k.endswith('.action') and v == 918 and not (ab.decode(r).get(k[:-6] + 'cond_zone')
                       and stat_918_ok(ab.decode(r).get(k[:-6] + 'amount', 0) & 0xFF))})
        why += [f'master {f}={mfield(m_cur[cid], f)}' for f in MASTER_FIELDS if mfield(m_cur[cid], f) not in mseen[f]]
        why += sorted({f'badge={b}' for cols_ in tcur.values() for col in cols_[4:12] for s in [col.get(cid)] if s
                       for i in range(len(s) - 1) if s[i] == BADGE for b in [ord(s[i + 1])]
                       if b not in retail_badges and b not in INSTALL_ICONS})
        # vintage G units: switch_codemod gunits.cpp ports the G deck, Stride, the Stride list and the native G guard
        # (circle 22, 2026-12-05), so G guardians pass like Stride units
        if cid in coded:
            why.append('handled in code')
        if why:
            why_by[cid] = why
            blockers.update(set(w.split('=')[0] if w != 'handled in code' else w for w in why))
        else:
            ok.append(cid)
    # a passing card whose rows name a card that is not on Switch (filter type 1 = card id, *card_id fields)
    have = set(m_orig) | set(ok)
    while True:
        drop = {}
        for cid in ok:
            refs = {v for r in a_cur.get(cid, ()) for v in card_refs(r)} - have
            if refs:
                drop[cid] = [f'needs card {x}' for x in sorted(refs)]
        if not drop:
            break
        why_by.update(drop)
        blockers['needs card'] += len(drop)
        ok = [c for c in ok if c not in drop]
        have -= set(drop)
    return types.SimpleNamespace(cur=cur, orig=orig, m_cur=m_cur, m_orig=m_orig, a_cur=a_cur, a_orig=a_orig, paths=paths,
                                 new=new, changed=changed, ok=ok, why_by=why_by, blockers=blockers)


def main():
    r = check()
    by_code = collections.Counter(w for ws in r.why_by.values() for w in ws)
    only_one = collections.Counter(ws[0] for ws in r.why_by.values() if len(ws) == 1)
    print(f'ability tables {len(r.paths)}; cards new {len(r.new)}, retail changed {len(r.changed)}')
    print(f'pass gate {len(r.ok)}, blocked {len(r.why_by)}; highest new id {max(r.new)}')
    print('blocked by field kind:', r.blockers.most_common())
    print('top single-blocker codes (cards unlocked by porting one code):', only_one.most_common(40))
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / 'output/switch/install_check.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump({'new': r.new, 'changed': r.changed, 'ok': r.ok, 'blocked': {str(k): v for k, v in r.why_by.items()},
               'by_code': by_code.most_common(), 'single': only_one.most_common()}, open(out, 'w'), indent=1)
    print('report', out)


if __name__ == '__main__':
    main()
