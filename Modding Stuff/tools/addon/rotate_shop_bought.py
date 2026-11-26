"""One-time move of the shop deck "bought" marks when the shop's deck rows change order (DZ-BT12.2.3, 2026-11-21).

Why: a shop trial deck's bought mark is save flag 1900 + its SHOP ROW (the author's modtool.deck_updates: rows <= 98, flag
1999 is something else), not its recipe or deck index. The author's 2.2.3 brings his own MT01 deck (index 132, recipe 171),
which the add-on used to ship itself at the end. So on I: the add-on's TD14..G-TD05 each move one shop row later and MT01
moves up: without this tool every one of those decks would show the bought mark of its neighbour.

Where the flags live (checked by the tools on VGDD2.exe, 2026-11-21):
  stats_get 0x1402d11a0 returns the stats object 0x140C93160; flag get 0x1402d0830 / set 0x1402d0880 = byte [obj + n/8],
  bit n%8. g_save 0x140CA6160 is the collection at save body + 0x13010 (savedata.py), so the stats object = body + 0x10.
  Cross-check on the real save: the bought run is exactly bits 1900..1949 (50 ones) for the 50 shop rows, bit 1950 clear.
The recipe flags (1600 + recipe id) are NOT touched (their meaning in saves is not settled).

Rows are matched by DECK CODE: shop_buy.tbb section 1 field 0 = deck index, supply_list.tbb section 1 = code + index.

  layout   --app <game>\\app --out old.json            the shop rows of an INSTALLED game (run it BEFORE the install)
  predict  --old old.json --package <install folder> --out new.json
                                                       the rows the add-on install will make (the add-on installer's own
                                                       merge code), for a dry run before installing
  apply    --old old.json (--new new.json | --app <game>\\app) --save <...\\SV_000.dat> [--dry-run] [--force]
                                                       backup (both .dat and .dat2) -> move the marks -> write both

apply refuses while VGDD2.exe runs, refuses a second run on the same save and layout (a rotation is not idempotent by
nature: the marker file holds the save's hash after the first run), and has no default save path on purpose.

python -E -X utf8 rotate_shop_bought.py <command> ...
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(os.path.dirname(HERE))                    # Modding Stuff
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'donor_modtool')]
from savedata import SaveFile  # noqa: E402

STATS = 0x10                  # stats object in the save body (see above)
BOUGHT = 1900                 # flag of shop row 0
MAX_ROWS = 99                 # rows 0..98: row 99 would be flag 1999 (used elsewhere)
SHOP_BUY = 'table/shop/shop_buy.tbb'
SUPPLY = 'table/common/supply/supply_list.tbb'
MARKERS = os.path.join(WORK, 'output', 'save_backups', 'rotate_shop_bought_markers.json')
BACKUPS = os.path.join(WORK, 'output', 'save_backups')


def load(p):
    with open(p, encoding='utf-8-sig') as f:
        return json.load(f)


def dump(p, obj):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=1)


# ---- layouts: [{row, code, index, recipe}] ------------------------------------------------------------------------

def layout_of_app(app):
    from lpkg import Archive
    import tbb
    arc = Archive(app)
    shop = tbb.Tbb(arc.read(arc.by_path(SHOP_BUY))).sections[1].rows
    supply = tbb.Tbb(arc.read(arc.by_path(SUPPLY))).sections[1].rows
    code_of = {}
    for r in supply:
        idx = struct.unpack_from('<H', r, 32)[0]
        code_of[idx] = r[:32].split(b'\0')[0].decode('ascii')
    rows = []
    for i, r in enumerate(shop):
        idx, _price, _tab, rid = struct.unpack_from('<4I', r, 0)
        if idx not in code_of:
            sys.exit(f'shop row {i}: deck index {idx} has no supply row')
        rows.append({'row': i, 'code': code_of[idx], 'index': idx, 'recipe': rid})
    return {'source': os.path.abspath(app), 'rows': rows}


def layout_predicted(old, package):
    """The add-on installer's own merge (addon_install.apply_switches + merged_packs), without writing anything."""
    sys.path.insert(0, os.path.join(package, 'source'))
    import addon_install as ai
    data = os.path.join(package, 'data')
    ai.DATA, ai.PACKAGE = data, os.path.join(data, 'package.json')
    ai.AUTHOR_COPY, ai.ADDON = os.path.join(data, 'package.author.json'), os.path.join(data, 'addon', 'addon.json')
    ai.SWITCHES, ai.DLC_RP = os.path.join(data, 'addon', 'switches.json'), os.path.join(data, 'addon', 'dlc_rp', 'dlc.json')
    ai.PACKS_OUT = os.path.join(data, 'packs', 'packs_addon.json')   # never written: save() is caught below
    pkg = ai.load(ai.AUTHOR_COPY) if os.path.exists(ai.AUTHOR_COPY) else ai.load(ai.PACKAGE)
    addon = ai.apply_switches(ai.load(ai.ADDON))
    asked = {d['code']: (d['index'], d['recipe']) for d in addon['decks']}
    captured = {}
    real_save = ai.save
    ai.save = lambda path, obj: captured.setdefault('packs', obj)
    ai.merged_packs(pkg, addon)
    ai.save = real_save
    decks = captured['packs'].get('decks', [])
    their_codes = {d['code'] for d in load(os.path.join(data, pkg['packs'])).get('decks', [])}
    problems = [f'{d["code"]}: the add-on asks index {asked[d["code"]][0]} / recipe {asked[d["code"]][1]}, the installer '
                f'gives {d["index"]} / {d["recipe"]}' for d in decks
                if d['code'] in asked and d['code'] not in their_codes and asked[d['code']] != (d['index'], d['recipe'])]
    if problems:
        sys.exit('the installer would renumber add-on decks (index AND recipe bumped together):\n  ' + '\n  '.join(problems))
    fan = {d['code'] for d in decks}
    old_fan_from = min((r['row'] for r in old['rows'] if r['code'] in fan), default=len(old['rows']))
    retail = [dict(r) for r in old['rows'] if r['row'] < old_fan_from]
    rows = retail + [{'code': d['code'], 'index': d['index'], 'recipe': d['recipe']} for d in decks]
    for i, r in enumerate(rows):
        r['row'] = i
    return {'source': f'predicted from {os.path.abspath(package)} (retail rows 0-{old_fan_from - 1} from the old layout)',
            'rows': rows}


def fingerprint(old, new):
    s = json.dumps([[r['code'] for r in old['rows']], [r['code'] for r in new['rows']]])
    return hashlib.sha1(s.encode()).hexdigest()[:16]


# ---- apply ---------------------------------------------------------------------------------------------------------

def bit(body, n):
    return (body[STATS + n // 8] >> (n % 8)) & 1


def set_bit(body, n, v):
    if v:
        body[STATS + n // 8] |= 1 << (n % 8)
    else:
        body[STATS + n // 8] &= ~(1 << (n % 8)) & 0xFF


def plan(body, old, new):
    """[(code, old row, new row, mark)] for every deck in either layout + the problems."""
    old_row = {r['code']: r['row'] for r in old['rows']}
    new_row = {r['code']: r['row'] for r in new['rows']}
    problems = []
    if len(new['rows']) > MAX_ROWS:
        problems.append(f'{len(new["rows"])} shop rows: rows past 98 collide with flag 1999')
    for lay in (old, new):
        codes = [r['code'] for r in lay['rows']]
        if len(set(codes)) != len(codes):
            problems.append(f'a deck code appears twice in {lay["source"]}')
    moves = []
    for code, o in old_row.items():
        mark = bit(body, BOUGHT + o)
        n = new_row.get(code)
        if n is None and mark:
            problems.append(f'{code} is bought (old row {o}) but has no row in the new shop')
        moves.append((code, o, n, mark))
    for code, n in new_row.items():
        if code not in old_row:
            moves.append((code, None, n, None))                         # a new deck: its mark is left as it is
    return sorted(moves, key=lambda m: (m[2] is None, m[2] if m[2] is not None else m[1])), problems


def game_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq VGDD2.exe'], capture_output=True, text=True).stdout
    return 'vgdd2.exe' in out.lower()


def cmd_apply(a):
    old = load(a.old)
    new = load(a.new) if a.new else layout_of_app(a.app)
    save = os.path.abspath(a.save)
    sv = SaveFile(save)                                                  # checks both checksums + end marker
    before = bytes(sv.body)
    moves, problems = plan(sv.body, old, new)
    fp = fingerprint(old, new)
    markers = load(MARKERS) if os.path.exists(MARKERS) else {}
    m = markers.get(save)
    cur_sha = hashlib.sha1(before).hexdigest()
    if m and m['layout'] == fp and not a.force:
        if m['after'] == cur_sha:
            print('already applied to this save for this layout change: nothing to do')
            return
        sys.exit(f'this layout change was already applied to this save on {m["when"]} and the save changed since: running it '
                 f'again would move the marks a second time (use --force only if the save was put back from the backup)')
    print(f'save   {save}')
    print(f'old    {old["source"]}: {len(old["rows"])} shop deck rows')
    print(f'new    {new["source"]}: {len(new["rows"])} shop deck rows   (layout change {fp})')
    print(f'{"deck":8s} {"old row":>7s} {"new row":>7s}   bought before (new row) -> after')
    changed = 0
    target = bytearray(sv.body)
    for code, o, n, mark in moves:
        if n is None:
            print(f'{code:8s} {o:7d} {"-":>7s}   gone (mark {mark} dropped)')
            continue
        cur = bit(sv.body, BOUGHT + n)
        new_mark = cur if mark is None else mark
        set_bit(target, BOUGHT + n, new_mark)
        flag = '' if o == n else '  moved'
        if cur != new_mark:
            changed += 1
            flag += '  CHANGES'
        print(f'{code:8s} {"-" if o is None else o:>7} {n:7d}   {cur} -> {new_mark}{flag}')
    # every old row's mark went to its code's new row; flags above the new last row are left alone
    print(f'{changed} bought marks change')
    if problems:
        print('PROBLEMS:\n  ' + '\n  '.join(problems))
        sys.exit(2)
    if a.dry_run:
        print('DRY RUN: nothing written')
        return
    if game_running():
        sys.exit('VGDD2.exe is running: close the game first')
    if changed == 0:
        print('no mark changes: the save is not written')
    else:
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        bk = os.path.join(BACKUPS, f'rotate_shop_bought_{stamp}')
        os.makedirs(bk)
        for p in (save, save + '2'):
            if os.path.exists(p):
                shutil.copy2(p, bk)
        print(f'backup {bk}')
        sv.body[:] = target
        raw = sv.to_bytes()
        for p in (save, save + '2'):
            if os.path.exists(p) or p == save:
                with open(p, 'wb') as f:
                    f.write(raw)
        check = SaveFile(save)                                           # re-read: checksums ok?
        assert all(bit(check.body, BOUGHT + n) == bit(target, BOUGHT + n) for _, _, n, _ in moves if n is not None)
        diff = [i for i in range(len(before)) if before[i] != check.body[i] and i >= 8]
        assert all(STATS + BOUGHT // 8 <= i <= STATS + (BOUGHT + MAX_ROWS) // 8 for i in diff), diff[:10]
        print(f'written {save} (+ .dat2), {len(diff)} bytes changed, checksums ok')
    markers[save] = {'layout': fp, 'after': hashlib.sha1(bytes(SaveFile(save).body)).hexdigest(),
                     'when': datetime.datetime.now().isoformat(timespec='seconds'), 'changed': changed}
    dump(MARKERS, markers)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('layout')
    p.add_argument('--app', required=True)
    p.add_argument('--out', required=True)
    p = sub.add_parser('predict')
    p.add_argument('--old', required=True)
    p.add_argument('--package', required=True)
    p.add_argument('--out', required=True)
    p = sub.add_parser('apply')
    p.add_argument('--old', required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--new')
    g.add_argument('--app')
    p.add_argument('--save', required=True)
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--force', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'layout':
        lay = layout_of_app(a.app)
        dump(a.out, lay)
        print(f'{len(lay["rows"])} shop deck rows -> {a.out}')
        for r in lay['rows']:
            print(f'  row {r["row"]:3d}  {r["code"]:8s} deck {r["index"]:4d}  recipe {r["recipe"]}')
    elif a.cmd == 'predict':
        lay = layout_predicted(load(a.old), a.package)
        dump(a.out, lay)
        print(f'{len(lay["rows"])} shop deck rows -> {a.out}')
        for r in lay['rows']:
            print(f'  row {r["row"]:3d}  {r["code"]:8s} deck {r["index"]:4d}  recipe {r["recipe"]}')
    else:
        cmd_apply(a)


if __name__ == '__main__':
    main()
