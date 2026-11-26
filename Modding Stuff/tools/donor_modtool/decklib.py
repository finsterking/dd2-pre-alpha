"""The engine's deck library (engine v10, engine/deckfilter.c) from Python, and the Deck Bank import.

library.bin (Saved Games\\VGDD2\\DeckLibrary\\, written by the engine with every save of the game):
  "VGDL" | u32 version 1 | u32 count | u32 next id | u32 record size 0x258 | u32 home hash
  | u32 selected ids[3] | u32 home ids[100] | count x (u32 id + 0x258 deck record) | u32 FNV-1a of all before.
The game's 100 deck slots (save body +0x4010, then the 3 selected ints) hold the "home" decks; home ids say
which library deck is in each slot and home hash = FNV-1a of those slots + ints as last saved. At start the
engine links the slots back by those ids (same bytes or same creation time +0x1F0), else by identical bytes,
else adds the slot's deck (df_lib_link): so decks appended here simply show up in the deck lists.

Deck Bank (another dinput8.dll mod, v0.1.6): <game>\\deckbank\\bank_N.bin = "VGBK" | u32 1 | u32 0xEA60 |
i32 selected | the game's 100 deck slots. A bank file is written only when you switch away from that bank
(or on its first run), so the bank in the save (the "live" bank) is usually newer in the save than in its
file. import_deckbank() copies every bank's decks into the library, skipping exact duplicates and the older
copies of decks the save already has; it never changes the deckbank folder.
"""
import hashlib
import json
import os
import shutil
import struct
import time

REC = 0x258
SLOTS = 100
ARRAY = SLOTS * REC                 # 0xEA60
SEL = 3
SAVE_OFF = 0x4010                   # deck slots in the save body
HDR = 4 * 9 + 4 * SLOTS             # 436
MAX_DECKS = 20000
TS = 0x1F0                          # creation time, 12 bytes: the deck's identity across edits
HISTORY_KEEP = 40
MARKER = 'deckbank_import.json'     # decks imported before: not imported again (a deleted one stays deleted)


def fnv(data):
    h = 2166136261
    for c in data:
        h = ((h ^ c) * 16777619) & 0xFFFFFFFF
    return h


def used(r):
    """The game's own test (0x1402CF340): a main deck or ride deck card."""
    return struct.unpack_from('<I', r, 0)[0] != 0 or any(r[0xF0:0x118])


def ts(r):
    t = bytes(r[TS:TS + 12])
    return t if any(t) else None


def name(r):
    return bytes(r[0x118:0x118 + 44]).decode('utf-16le', 'replace').split('\0')[0]


# The cards in a deck record: u32 card ids (0 = empty), the top bit a per-copy flag the deck editor sets (the
# collection never has it). Main deck +0x000 (60) and ride deck +0x0F0 (10) are what the game's own "is this
# deck used" test (0x1402CF340) reads; +0x15C (30) holds the extra cards (G zone, tokens). The name (+0x118) and
# the settings between and after them are not cards.
CARD_AREAS = ((0x000, 60), (0x0F0, 10), (0x15C, 30))
CARD_FLAG = 0x80000000
COVER = 0x1E8      # the deck's cover card (deck editor setting 6, setter 0x14014A410): a card id, same flag
FIGHTER = 0x1EC    # the deck's Fighter (deck editor setting 7, setter 0x1402CFE80): a character number


def card_entries(r):
    """[(offset, card id)] of every card in deck record r, flag bit removed."""
    out = []
    for at, n in CARD_AREAS:
        for k, v in enumerate(struct.unpack_from(f'<{n}I', r, at)):
            if v:
                out.append((at + 4 * k, v & ~CARD_FLAG))
    return out


def card_ids(r):
    return {cid for _, cid in card_entries(r)}


def save_decks(body):
    """[(slot, record)] of the used deck slots in a save body (the decks the game itself shows)."""
    recs = ((s, bytes(body[SAVE_OFF + s * REC:SAVE_OFF + (s + 1) * REC])) for s in range(SLOTS))
    return [(s, r) for s, r in recs if used(r)]


def digest(r):
    return hashlib.sha256(bytes(r)).hexdigest()[:24]


def library_dir(save_dir):
    """The engine keeps library.bin next to the save folder: Saved Games\\VGDD2\\DeckLibrary."""
    return os.path.join(os.path.dirname(os.path.normpath(save_dir)), 'DeckLibrary')


def read_library(path):
    """dict(next_id, hash, sel[3], home[100], ents [(id, record)]); None if there is no file.
    Raises ValueError for a damaged file (the engine leaves those alone too)."""
    if not os.path.exists(path):
        return None
    b = open(path, 'rb').read()
    if len(b) < HDR + 4 or b[:4] != b'VGDL':
        raise ValueError(f'{path} is not a deck library')
    ver, n, next_id, rs, hh = struct.unpack_from('<5I', b, 4)
    end = HDR + n * (4 + REC)
    if ver != 1 or rs != REC or n > MAX_DECKS or len(b) != end + 4 or struct.unpack_from('<I', b, end)[0] != fnv(b[:end]):
        raise ValueError(f'{path} is damaged')
    ents = []
    for p in range(n):
        at = HDR + p * (4 + REC)
        ents.append((struct.unpack_from('<I', b, at)[0], b[at + 4:at + 4 + REC]))
        next_id = max(next_id, ents[-1][0] + 1)
    return dict(next_id=next_id, hash=hh, sel=list(struct.unpack_from('<3I', b, 24)),
                home=list(struct.unpack_from(f'<{SLOTS}I', b, 36)), ents=ents)


def library_bytes(L):
    out = bytearray(b'VGDL')
    out += struct.pack('<5I', 1, len(L['ents']), L['next_id'], REC, L['hash'])
    out += struct.pack('<3I', *L['sel']) + struct.pack(f'<{SLOTS}I', *L['home'])
    for i, r in L['ents']:
        out += struct.pack('<I', i) + bytes(r)
    out += struct.pack('<I', fnv(bytes(out)))
    return bytes(out)


def write_library(path, L):
    """Like the engine (df_lib_write): the old file goes to history\\ (newest 40 kept), then an atomic replace."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(library_bytes(L))
        f.flush()
        os.fsync(f.fileno())
    if os.path.exists(path):
        hist = os.path.join(os.path.dirname(path), 'history')
        os.makedirs(hist, exist_ok=True)
        t = time.time()
        shutil.copy2(path, os.path.join(hist, time.strftime('library_%Y%m%d_%H%M%S', time.localtime(t)) + f'_{int(t * 1000) % 1000:03d}.bin'))
        old = sorted(f for f in os.listdir(hist) if f.startswith('library_') and f.endswith('.bin'))
        for f in old[:max(0, len(old) - HISTORY_KEEP)]:
            os.remove(os.path.join(hist, f))
    os.replace(tmp, path)


def library_from_slots(slots):
    """What the engine builds from the game's slots when there is no library.bin yet (df_lib_link on an empty
    library), with the home ids and hash it would save: so it links the slots back exactly."""
    L = dict(next_id=1, hash=fnv(slots[:ARRAY + 4 * SEL]), sel=[0] * SEL, home=[0] * SLOTS, ents=[])
    for s in range(SLOTS):
        r = bytes(slots[s * REC:(s + 1) * REC])
        if used(r):
            L['ents'].append((L['next_id'], r))
            L['home'][s] = L['next_id']
            L['next_id'] += 1
    for m, v in enumerate(struct.unpack_from('<3i', slots, ARRAY)):
        L['sel'][m] = L['home'][v] if 0 <= v < SLOTS else 0
    return L


def read_bank(path):
    """(selected, [record x 100]) of a Deck Bank bank file, None if it is not one."""
    b = open(path, 'rb').read()
    if len(b) != 16 + ARRAY or b[:4] != b'VGBK' or struct.unpack_from('<II', b, 4) != (1, ARRAY):
        return None
    return struct.unpack_from('<i', b, 12)[0], [b[16 + s * REC:16 + (s + 1) * REC] for s in range(SLOTS)]


def deckbank_banks(game_dir):
    """[(bank number, bank name, records)] from <game>\\deckbank\\bank_N.bin (history\\ is not read)."""
    d = os.path.join(game_dir, 'deckbank')
    if not os.path.isdir(d):
        return []
    names = {}
    ini = os.path.join(d, 'deckbank.ini')
    if os.path.exists(ini):
        section = None
        for line in open(ini, encoding='utf-8-sig', errors='replace'):
            line = line.strip()
            if line.startswith('['):
                section = line.strip('[]').lower()
            elif section == 'banks' and '=' in line:
                k, v = line.split('=', 1)
                names[k.strip().lower()] = v.strip()
    out = []
    for f in os.listdir(d):
        if f.startswith('bank_') and f.endswith('.bin') and f[5:-4].isdigit():
            bank = read_bank(os.path.join(d, f))
            if bank:
                n = int(f[5:-4])
                out.append((n, names.get(str(n)) or f'Bank {n}', bank[1]))     # deckbank.ini [banks] N=name
    return sorted(out)


def live_bank(banks, slots, current):
    """The bank the save holds: the one whose file equals the save's slots (Deck Bank's own test), else the one
    sharing the most decks (creation times) with the save, ties to state.ini's current bank."""
    arr = bytes(slots[:ARRAY])
    for n, _, recs in banks:
        if b''.join(recs) == arr:
            return n
    have = {ts(slots[s * REC:(s + 1) * REC]) for s in range(SLOTS) if used(slots[s * REC:(s + 1) * REC])} - {None}
    best, score = None, 0
    for n, _, recs in banks:
        k = len({ts(r) for r in recs if used(r)} & have)
        if k > score or (k == score and k and n == current):
            best, score = n, k
    return best


def deckbank_current(game_dir):
    try:
        for line in open(os.path.join(game_dir, 'deckbank', 'state.ini'), encoding='utf-8-sig', errors='replace'):
            if line.strip().lower().startswith('current') and '=' in line:
                return int(line.split('=', 1)[1].strip())
    except (OSError, ValueError):
        pass
    return None


def import_deckbank(game_dir, save_path, lib_path, dry_run=False):
    """Copy every Deck Bank bank's decks into the deck library. Skips: exact duplicates (of a library deck or of
    a deck already taken from another bank), decks imported by an earlier run (so a deck deleted after the
    import stays deleted), and the live bank's older copies of decks the save has (same creation time: the save
    is newer). A bank deck that matches nothing is added at the end of the library: a doubt gives a duplicate,
    never a lost deck (as the engine does). Returns a summary dict, or None if there is no Deck Bank data."""
    banks = deckbank_banks(game_dir)
    if not banks:
        return None
    slots = None
    if save_path and os.path.exists(save_path):
        import savedata
        body = savedata.SaveFile(save_path).body
        slots = bytes(body[SAVE_OFF:SAVE_OFF + ARRAY + 4 * SEL])
    L = read_library(lib_path)                       # ValueError if damaged: the caller leaves it alone
    created = L is None
    if created:
        if slots is None:
            return dict(banks=len(banks), added=0, skipped=0, error='no save file yet: start the game once, save, '
                                                                   'close it and run install again')
        L = library_from_slots(slots)
    marker_path = os.path.join(os.path.dirname(lib_path), MARKER)
    marker = json.load(open(marker_path, encoding='utf-8')) if os.path.exists(marker_path) else {'imported': []}
    done = set(marker['imported'])
    have = {bytes(r) for _, r in L['ents']}
    live = live_bank(banks, slots, deckbank_current(game_dir)) if slots else None
    live_ts = {ts(slots[s * REC:(s + 1) * REC]) for s in range(SLOTS) if used(slots[s * REC:(s + 1) * REC])} - {None} if slots else set()
    added, skipped, per_bank = 0, 0, []
    for n, label, recs in banks:
        a = 0
        for r in recs:
            if not used(r):
                continue
            d = digest(r)
            if r in have or d in done or (n == live and ts(r) in live_ts):
                skipped += 1
                continue
            if len(L['ents']) >= MAX_DECKS:
                skipped += 1
                continue
            L['ents'].append((L['next_id'], r))
            L['next_id'] += 1
            have.add(r)
            done.add(d)
            a += 1
        per_bank.append((n, label, a))
        added += a
    if added and not dry_run:
        write_library(lib_path, L)
    if not dry_run:
        marker['imported'] = sorted(done)
        marker['last_run'] = time.strftime('%Y-%m-%d %H:%M:%S')
        os.makedirs(os.path.dirname(marker_path), exist_ok=True)
        with open(marker_path, 'w', encoding='utf-8') as f:
            json.dump(marker, f, indent=1)
    return dict(banks=len(banks), added=added, skipped=skipped, live=live, created=created and added > 0,
                per_bank=per_bank, total=len(L['ents']))
