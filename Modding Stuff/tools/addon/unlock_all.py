"""Unlock every card and every deck accessory in the save the game loads (cards-free.bat, 2026-11-23).

  python -E -X utf8 unlock_all.py [--dry-run] [--save-dir <...\\SAVELOAD>] [--app <game>\\app]

Cards: every id in the INSTALLED game's card master (table/common/cardinfo/cardinfo_new.tbb, same rows as
modtool.master_rows) gets at least max(4, master +0x64) copies. +0x64 is the card's own deck limit (0 = the normal 4;
1 / 8 / 16 on a few cards: every 16-card the game gave holds exactly 16, the EX 8-cards 8). Counts are never lowered;
ids the master does not have (old / converted ids) are left alone. Ids in table/fight/fight_token_card.tbb (tokens and
markers a fight makes itself) get no new copies.

Accessories: owned = save flag (stats object = save body + 0x10, flag n = byte n/8 bit n%8), proven in VGDD2.exe:
  shop kind table 0x1407C4240 {shop_buy section, name / text section of supply_list.mbb, getter type}, read by the
  shop list 0x14023D160, which asks getter 0x140083D00(g_shop_save, type, row id +0) for each row:
    section 2 deck holders  type 4: flag 6000 + id (ids 100+: 6200 + id)
    section 3 sleeves       type 2: flag 1200 + id  (also the deck list's sleeve picker 0x14035C500 via 0x140083CE0)
    section 4 playmats      type 3: flag 1100 + id  (also the Fighter's Note playmat list 0x1401E8680)
    section 5 V circles     type 5: flag 6100 + id
    section 6 R circles     type 6: flag 6200 + id
  Ids = shop_buy row +0 ids and supply_list ids. Id 0 (NoData) is skipped; ids the shop does not sell (+0xA != 0, or no
  shop row at all) are set too: the game gives them other ways (a full save holds V circles 1-46, R circles 1-44).
  Only bits are set, none cleared. Trial deck bought marks (1900 + row) and recipe flags (1600 + id) are not touched.

Slot: the one the engine loads (Saved Games\\VGDD2\\SaveSlot.txt "slot=N", default 0) = SV_%03d.dat + .dat2.
Refuses while VGDD2.exe runs; backs up both files to output\\save_backups\\unlock_all_<time>\\ before writing.
"""
import argparse
import datetime
import os
import re
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(os.path.dirname(HERE))                    # Modding Stuff
sys.path[:0] = [os.path.join(os.path.dirname(HERE), 'donor_modtool')]
import tbb  # noqa: E402
from lpkg import Archive  # noqa: E402
from savedata import SaveFile, COLLECTION, COLLECTION_END, SAVE_DIR  # noqa: E402

APP = r'I:\Dear Days 2 Author\app'
BACKUPS = os.path.join(WORK, 'output', 'save_backups')
MASTER = 'table/common/cardinfo/cardinfo_new.tbb'
TOKENS = 'table/fight/fight_token_card.tbb'
SHOP_BUY = 'table/shop/shop_buy.tbb'
SUPPLY = 'table/common/supply/supply_list.tbb'
STATS = 0x10
BASE_COPIES = 4
# (name, shop_buy section, supply_list section + offset of its u16 id, flag of id, highest id inside its own range)
KINDS = [('deck holders', 2, (4, 32), lambda i: 6000 + i if i < 100 else 6200 + i, 199),  # 6300-6399: nothing else
         ('sleeves', 3, (2, 0), lambda i: 1200 + i, 399),                                  # 1600+ = recipe flags
         ('playmats', 4, (3, 0), lambda i: 1100 + i, 99),
         ('V circles', 5, (7, 0), lambda i: 6100 + i, 99),
         ('R circles', 6, (8, 0), lambda i: 6200 + i, 99)]                                 # 6300+ = deck holders 100+


def bit(body, n):
    return (body[STATS + n // 8] >> (n % 8)) & 1


def game_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq VGDD2.exe'], capture_output=True, text=True).stdout
    return 'vgdd2.exe' in out.lower()


def engine_slot(save_dir):
    try:
        m = re.search(r'^\s*slot\s*=\s*(\d+)', open(os.path.join(os.path.dirname(save_dir), 'SaveSlot.txt'),
                                                     encoding='utf-8-sig').read(), re.M)
    except OSError:
        return 0
    return int(m.group(1)) if m else 0


def wanted_cards(arc):
    """{card id: copies} from the master, tokens left out; and the number of tokens left out."""
    tokens = set()
    for r in tbb.Tbb(arc.read(arc.by_path(TOKENS))).sections[0].rows:
        tokens |= {struct.unpack_from('<I', r, 4 + 16 * i)[0] for i in range(10)}
    want, skipped = {}, 0
    for r in tbb.Tbb(arc.read(arc.by_path(MASTER))).sections[0].rows:
        cid = struct.unpack_from('<I', r, 0)[0]
        if cid in tokens:
            skipped += 1
            continue
        want[cid] = max(BASE_COPIES, r[0x64])
    return want, skipped


def accessory_flags(arc):
    """[(kind name, [flags])] of every accessory id (0 = NoData left out): shop rows + supply_list rows (the shop has
    no row for some circles the game gives otherwise, e.g. V circles 41-43)."""
    shop = tbb.Tbb(arc.read(arc.by_path(SHOP_BUY))).sections
    supply = tbb.Tbb(arc.read(arc.by_path(SUPPLY))).sections
    out = []
    for name, sec, (ssec, soff), flag, top in KINDS:
        ids = {struct.unpack_from('<I', r, 0)[0] for r in shop[sec].rows}
        ids |= {struct.unpack_from('<H', r, soff)[0] for r in supply[ssec].rows}
        ids = sorted(ids - {0})
        if ids and ids[-1] > top:
            sys.exit(f'{name}: id {ids[-1]} would run into another flag range (max {top}): nothing written')
        out.append((name, [flag(i) for i in ids]))
    return out


def apply(body, want, kinds):
    """Raise card counts and set flags in `body` (a bytearray). Returns (raised, added, {kind: newly set})."""
    have, end = {}, COLLECTION
    while end < COLLECTION_END:
        cid = struct.unpack_from('<I', body, end)[0]
        if cid == 0:
            break
        have[cid] = end
        end += 8
    raised = added = 0
    for cid, n in want.items():
        off = have.get(cid)
        if off is not None:
            if body[off + 4] < n:
                body[off + 4] = n
                raised += 1
            continue
        if end + 16 > COLLECTION_END or any(body[end:end + 16]):
            sys.exit('the collection list is full: nothing written')
        struct.pack_into('<IBBBB', body, end, cid, n, n, 0, 0)    # savedata.set_card's new record
        end += 8
        added += 1
    newly = {}
    for name, flags in kinds:
        newly[name] = sum(1 for f in flags if not bit(body, f))
        for f in flags:
            body[STATS + f // 8] |= 1 << (f % 8)
    return raised, added, newly


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--dry-run', action='store_true', help='show what would change, write nothing')
    ap.add_argument('--save-dir', default=SAVE_DIR, help='the SAVELOAD folder (default: the real one)')
    ap.add_argument('--app', default=APP, help='the installed game\'s app folder (read only)')
    a = ap.parse_args()
    save_dir = os.path.abspath(a.save_dir)
    slot = engine_slot(save_dir)
    path = os.path.join(save_dir, f'SV_{slot:03d}.dat')
    paths = [path, path + '2']
    if not os.path.exists(path):
        sys.exit(f'{path} not found (SaveSlot.txt slot {slot}): start the game once, save and close it')
    real = os.path.normcase(os.path.realpath(save_dir)) == os.path.normcase(os.path.realpath(SAVE_DIR))
    if real and not a.dry_run and game_running():                # the game only holds (and saves over) the real one
        sys.exit('VGDD2.exe is running: close the game first, then run this again')

    arc = Archive(a.app)
    want, tokens = wanted_cards(arc)
    kinds = accessory_flags(arc)
    sv = SaveFile(path)                                           # checks both checksums + end marker
    before = bytes(sv.body)
    raised, added, newly = apply(sv.body, want, kinds)

    print(f'save    {path} (slot {slot}{"" if slot == 0 else "; install.exe cards free only tops up SV_000"})')
    print(f'cards   {len(want)} in the game ({tokens} fight tokens / markers skipped): '
          f'{raised} topped up, {added} added, {len(want) - raised - added} already had enough')
    for name, flags in kinds:
        print(f'        {name:13s} {newly[name]:4d} unlocked, {len(flags) - newly[name]:4d} already owned')
    if bytes(sv.body) == before:
        print('nothing to change: the save is not written')
        return
    if a.dry_run:
        print('DRY RUN: nothing written')
        return

    backup = os.path.join(BACKUPS, 'unlock_all_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    os.makedirs(backup)
    for p in paths:
        if os.path.exists(p):
            shutil.copy2(p, backup)
    data = sv.to_bytes()
    for p in paths:
        with open(p + '.tmp', 'wb') as f:
            f.write(data)
        os.replace(p + '.tmp', p)
    check = SaveFile(path)                                        # re-read: checksums ok, everything there?
    owned = {r[1]: r[2] for r in check.collection()}
    assert all(owned.get(c, 0) >= n for c, n in want.items())
    assert all(bit(check.body, f) for _, flags in kinds for f in flags)
    assert open(path + '2', 'rb').read() == data
    print(f'written {path} (+ .dat2), checksums ok')
    print(f'backup  {backup}')


if __name__ == '__main__':
    main()
