"""Scenario fights (engine v10.6.124, engine/scenario.c): a CPU fight that starts from a board you write down.

Ours (2026-11-15, donor DZ-BT12.1.1): the author's modding/scenario.py with two changes, the rest as shipped: cards are
resolved through vgsim's card database (every installed mod's cards, not the base archive), and the ini goes next to I:'s
VGDD2.exe (never the Steam game). The same file runs in vgsim: python -E -X utf8 -m vgsim board FILE.

usage (from Modding Stuff/tools/scenario):
  python -E -X utf8 scenario.py new NAME          write scenarios/NAME.txt from the template (then edit it)
  python -E -X utf8 scenario.py set FILE          check FILE and write vgdd2_scenario.ini next to the game (prints the board)
  python -E -X utf8 scenario.py check FILE        only check it (card names / codes found, the board is legal enough)
  python -E -X utf8 scenario.py show              the scenario that is set now
  python -E -X utf8 scenario.py off               delete vgdd2_scenario.ini

In the game: CPU FIGHT screen, F6 arms the scenario (a line at the top says so; F6 again: off). Every CPU fight then
starts from the scenario (pick the opponent, its deck and your deck as usual: missing cards are put into those decks
for the fight only). Rock-paper-scissors and the mulligan still come up (answer anything); the scenario's player goes
first, and when its first turn starts both boards are laid out as written. That player is then in turn 1: stand
phase, no draw, ride phase, main phase. The ini is read again at every fight start, so: edit, `set`, start another
CPU fight (no restart needed). Scenario fights are not recorded and are played at Difficulty 2 (normal triggers, no
starting damage). Pick a NORMAL or harder deck slot for the CPU: the EASY slots' AI scripts rig the CPU's triggers.

Scenario file (scenarios/*.txt; '#' starts a comment; names are not case-sensitive):
  name = Alcasal soul replacement      shown in the game
  turn = me                            me / cpu: whose turn it starts on (that player goes first)
  [me]                                 your side ([cpu] = the CPU's side)
  vc = DZ-BT12/005                     vanguard; leave it out to keep the one the game set up
  front_left = DZ-BT12/006 rest        rear-guards: front_left front_right back_left back_center back_right
                                       (also fl fr bl bc br); "rest" = rested (only sticks for the player whose
                                       turn it is NOT: the turn player's stand phase stands everything);
                                       "locked" = locked (face down, Link Joker lock; rear-guards only)
  soul / hand / drop / damage / bind / order / deck / ride_deck / gzone = card, card, ...
  energy = 3                           energy (DZ Energy Generator)
  rest = fl, bc        lock = all       rest / lock these circles (lock: rear-guards; all = every rear-guard)
A card is a code (DZ-BT12/005), an id (18205) or an exact English name ("Lielua"); add "x3" for copies,
"down" for a face-down card in damage / bind, "up" for a face-up G unit; "+2" = two random cards from the deck
(hand / damage / drop / soul / bind / order). `deck` = the top of the deck, top first; the rest is shuffled.
`ride_deck`: when given, exactly these stay in the ride deck (else every ride-deck card not named stays there).
Every other card of yours goes to the deck. Tokens (codes like DZ-BT12/T01) come from the token pool.
"""
import argparse
import difflib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))           # Modding Stuff/tools: vgsim
GAME = os.path.normpath(os.path.join(HERE, '..', '..', '..'))   # I:\Dear Days 2 Modded (VGDD2.exe); never the Steam game
INI = os.path.join(GAME, 'vgdd2_scenario.ini')
FOLDER = os.path.join(HERE, 'scenarios')

# zone keys of a scenario file -> (ePosition, single card, "+N" allowed)
ZONES = {
    'vc': (1, True, False), 'v': (1, True, False), 'vanguard': (1, True, False),
    'back_center': (2, True, False), 'back_centre': (2, True, False), 'bc': (2, True, False), 'rc_bc': (2, True, False),
    'front_left': (3, True, False), 'fl': (3, True, False), 'rc_fl': (3, True, False), 'left_front': (3, True, False),
    'front_right': (4, True, False), 'fr': (4, True, False), 'rc_fr': (4, True, False), 'right_front': (4, True, False),
    'back_left': (5, True, False), 'bl': (5, True, False), 'rc_bl': (5, True, False), 'left_back': (5, True, False),
    'back_right': (6, True, False), 'br': (6, True, False), 'rc_br': (6, True, False), 'right_back': (6, True, False),
    'deck': (8, False, False), 'deck_top': (8, False, False),
    'hand': (9, False, True), 'soul': (10, False, True), 'drop': (11, False, True), 'damage': (12, False, True),
    'bind': (14, False, True), 'ride_deck': (16, False, False), 'order': (17, False, True), 'order_zone': (17, False, True),
    'gzone': (18, False, False), 'g_zone': (18, False, False),
}
ZONE_NAMES = {1: 'VC', 2: 'RC back centre', 3: 'RC front left', 4: 'RC front right', 5: 'RC back left', 6: 'RC back right',
              8: 'deck top', 9: 'hand', 10: 'soul', 11: 'drop', 12: 'damage', 14: 'bind', 16: 'ride deck', 17: 'order zone',
              18: 'G zone'}
F_DOWN, F_REST, F_TOKEN, F_UP, F_LOCK = 1, 2, 4, 8, 16
SEATS = {'me': 0, 'you': 0, 'player': 0, 'p1': 0, 'cpu': 1, 'opponent': 1, 'rival': 1, 'p2': 1}
TEMPLATE = """# Scenario: what this board is for (one line)
name = {name}
turn = me            # me / cpu: whose turn the scenario starts on (that player goes first: turn 1, no draw)

[me]
vc = DZ-BT12/005                     # Eternal Idea Alcasal
front_left = DZ-BT12/006             # Demonic Sword of Awakening, Welkaina
back_left = DZ-BT12/082              # Nocti Vagant
soul = DZ-BT12/085, DZ-BT12/084, DZ-BT12/079, DZ-BT12/047 x2   # ride line + 2 Lielua
hand = DZ-BT12/049, DZ-BT12/050, +2  # Signalize Queen's Order, Vitalize Queen's Shield, 2 random cards
damage = +2                          # 2 random face-up cards (CB 2 available)
# drop = ...
# bind = ...
# order = ...
# deck = DZ-BT12/006                 # top of the deck, top first; the rest is shuffled
# ride_deck = ...                    # only these stay in the ride deck
# energy = 3

[cpu]
hand = +5
damage = +3
"""


class Cards:
    """ours: vgsim's card database (carddb.load_db) instead of the author's modtool / cpus / lpkg archive reader"""
    def __init__(self, db=None):
        from vgsim import carddb
        self.db = (db or carddb.load_db())["cards"]
        self.by_code, self.by_name = {}, {}
        for cid, c in self.db.items():
            if c.code:
                self.by_code.setdefault(c.code.upper(), []).append(cid)
            if c.name and c.name != '?':
                self.by_name.setdefault(c.name.strip().lower(), []).append(cid)
        for d in (self.by_code, self.by_name):
            for k in d:
                d[k].sort()

    def resolve(self, ref):
        """card reference -> (ids, token, error)"""
        ref = ref.strip().strip('"').strip("'").strip()
        if re.fullmatch(r'\d+', ref):
            cid = int(ref)
            return ([cid], self.is_token(cid), None) if cid in self.db else ([], False, f'no card has id {cid}')
        ids = self.by_code.get(ref.upper())
        if ids:
            return [ids[0]], self.is_token(ids[0]), None
        ids = self.by_name.get(ref.lower())
        if ids:
            return ids[:8], self.is_token(ids[0]), None
        pool = list(self.by_code) if '/' in ref else list(self.by_name)
        close = difflib.get_close_matches(ref.upper() if '/' in ref else ref.lower(), pool, n=3, cutoff=0.6)
        hint = f' (did you mean: {", ".join(close)}?)' if close else ''
        return [], False, f'"{ref}" is not an installed card code, id or English name{hint}'

    def is_token(self, cid):
        return bool(re.search(r'/T\d+$', self.code(cid)))

    def code(self, cid):
        return self.db[cid].code if cid in self.db else '?'

    def name(self, cid):
        return self.db[cid].name if cid in self.db else '?'

    def grade(self, cid):
        return self.db[cid].grade if cid in self.db else 0


def parse(path, cards):
    """-> (settings dict, [entries], [errors], [warnings]); entry = dict(seat, zone, flags, ids, line)"""
    cfg = {'name': os.path.splitext(os.path.basename(path))[0], 'turn': 0, 'energy': [-1, -1], 'ride': [False, False]}
    entries, errors, warns = [], [], []
    rested = {0: set(), 1: set()}
    locked = {0: set(), 1: set()}
    seat = 0
    with open(path, encoding='utf-8-sig') as f:
        lines = f.read().splitlines()
    for no, raw in enumerate(lines, 1):
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        where = f'line {no}'
        m = re.fullmatch(r'\[\s*(\w+)\s*\]', line)
        if m:
            if m.group(1).lower() not in SEATS:
                errors.append(f'{where}: unknown side [{m.group(1)}] (use [me] or [cpu])')
            seat = SEATS.get(m.group(1).lower(), seat)
            continue
        if '=' not in line:
            errors.append(f'{where}: expected "key = value": {raw.strip()}')
            continue
        key, val = (s.strip() for s in line.split('=', 1))
        key = key.lower().replace(' ', '_').replace('-', '_')
        if key == 'name':
            cfg['name'] = re.sub(r'[^\x20-\x7e]', '?', val)[:90]
            continue
        if key in ('turn', 'first'):
            if val.lower() not in SEATS:
                errors.append(f'{where}: turn must be me or cpu')
            else:
                cfg['turn'] = SEATS[val.lower()]
            continue
        if key == 'energy':
            if not re.fullmatch(r'\d+', val) or int(val) > 10:
                errors.append(f'{where}: energy must be 0-10')
            else:
                cfg['energy'][seat] = int(val)
            continue
        if key == 'rest':
            for item in filter(None, (s.strip().lower() for s in val.split(','))):
                z = ZONES.get(item)
                if not z or not (2 <= z[0] <= 6 or z[0] == 1):
                    errors.append(f'{where}: rest takes circles (front_left, back_center, vc ...): {item}')
                else:
                    rested[seat].add(z[0])
            continue
        if key == 'lock':
            for item in filter(None, (s.strip().lower() for s in val.split(','))):
                if item == 'all':
                    locked[seat].update(range(2, 7))
                    continue
                z = ZONES.get(item)
                if not z or not 2 <= z[0] <= 6:
                    errors.append(f'{where}: lock takes rear-guard circles (front_left ... back_right) or all: {item}')
                else:
                    locked[seat].add(z[0])
            continue
        if key not in ZONES:
            errors.append(f'{where}: unknown key "{key}"')
            continue
        zone, single, plus_ok = ZONES[key]
        if zone == 16:
            cfg['ride'][seat] = True
        items = [s.strip() for s in val.split(',') if s.strip()]
        if single and len(items) > 1:
            errors.append(f'{where}: {key} holds one card')
            items = items[:1]
        for item in items:
            m = re.fullmatch(r'\+\s*(\d+)(\s+(down|facedown|face_down))?', item, re.I)
            if m:
                if not plus_ok:
                    errors.append(f'{where}: "+N" (random cards) is not allowed in {key}')
                    continue
                if m.group(2) and zone not in (12, 14):
                    errors.append(f'{where}: "down" only in damage / bind')
                for _ in range(int(m.group(1))):
                    entries.append(dict(seat=seat, zone=zone, flags=F_DOWN if m.group(2) else 0, ids=[0], line=no))
                continue
            flags, copies = 0, 1
            words = item.split()
            while words and words[-1].lower() in ('down', 'facedown', 'face_down', 'up', 'faceup', 'face_up', 'rest', 'rested',
                                                  'lock', 'locked'):
                w = words.pop().lower()
                if w in ('lock', 'locked'):
                    if not 2 <= zone <= 6:
                        errors.append(f'{where}: "locked" only on rear-guard circles')
                    flags |= F_LOCK
                elif w in ('down', 'facedown', 'face_down'):
                    if zone not in (12, 14):
                        errors.append(f'{where}: "down" only in damage / bind')
                    flags |= F_DOWN
                elif w in ('up', 'faceup', 'face_up'):
                    if zone != 18:
                        errors.append(f'{where}: "up" only in the G zone')
                    flags |= F_UP
                else:
                    if not (1 <= zone <= 6):
                        errors.append(f'{where}: "rest" only on circles')
                    flags |= F_REST
            if words and re.fullmatch(r'[xX]\d+', words[-1]):
                copies = int(words.pop()[1:])
            ref = ' '.join(words)
            ids, token, err = cards.resolve(ref)
            if err:
                errors.append(f'{where}: {err}')
                continue
            if single and copies > 1:
                errors.append(f'{where}: {key} holds one card')
                copies = 1
            if token:
                flags |= F_TOKEN
                if not (1 <= zone <= 6):
                    errors.append(f'{where}: {cards.code(ids[0])} is a token / crest card (code .../Tnn): only unit tokens on circles are supported')
                    continue
            for _ in range(copies):
                entries.append(dict(seat=seat, zone=zone, flags=flags, ids=ids, line=no))
    for s in (0, 1):
        for z in rested[s]:
            hit = [e for e in entries if e['seat'] == s and e['zone'] == z]
            if not hit:
                errors.append(f'rest: {"your" if s == 0 else "the CPU"} {ZONE_NAMES[z]} has no card')
            for e in hit:
                e['flags'] |= F_REST
        for z in locked[s]:
            hit = [e for e in entries if e['seat'] == s and e['zone'] == z]
            if not hit:
                errors.append(f'lock: {"your" if s == 0 else "the CPU"} {ZONE_NAMES[z]} has no card')
            for e in hit:
                e['flags'] |= F_LOCK
    # checks
    for s, who in ((0, 'you'), (1, 'CPU')):
        mine = [e for e in entries if e['seat'] == s]
        for z in range(1, 7):
            if sum(1 for e in mine if e['zone'] == z) > 1:
                errors.append(f'{who}: two cards on {ZONE_NAMES[z]}')
        dmg = sum(1 for e in mine if e['zone'] == 12)
        if dmg >= 6:
            warns.append(f'{who}: {dmg} damage - the fight ends at once (6 loses, unless a card raises the limit)')
        named = sum(1 for e in mine if e['ids'][0] and not e['flags'] & F_TOKEN)
        if named > 46:
            warns.append(f'{who}: {named} named cards - a deck has 50 main-deck slots; some may not fit')
        if any(e['flags'] & F_REST for e in mine) and cfg['turn'] == s:
            warns.append(f'{who}: "rest" on the turn player\'s units does not stick (the stand phase stands them)')
    if len(entries) > 256:
        errors.append(f'{len(entries)} cards: at most 256')
    return cfg, entries, errors, warns


def ini_text(cfg, entries, source):
    out = [f'; written by modding/scenario.py from {source}', '; engine/scenario.c reads it at every CPU fight start (F6 arms it)',
           f'name = {cfg["name"]}', f'turn = {cfg["turn"]}']
    for s in (0, 1):
        out.append(f'energy{s} = {cfg["energy"][s]}')
        out.append(f'keepride{s} = {0 if cfg["ride"][s] else 1}')
    for e in entries:
        out.append(f'card = {e["seat"]} {e["zone"]} {e["flags"]} ' + '|'.join(str(i) for i in e['ids']))
    return '\n'.join(out) + '\n'


def describe(cfg, entries, cards):
    lines = [f'scenario "{cfg["name"]}": {"you go" if cfg["turn"] == 0 else "the CPU goes"} first']
    for s, who in ((0, 'YOU'), (1, 'CPU')):
        lines.append(f'  {who}:')
        for z in (1, 3, 4, 5, 2, 6, 10, 9, 12, 11, 14, 17, 16, 18, 8):
            here = [e for e in entries if e['seat'] == s and e['zone'] == z]
            if not here:
                continue
            parts = []
            for e in here:
                if not e['ids'][0]:
                    parts.append('(random card)')
                    continue
                cid = e['ids'][0]
                tag = ''.join([' face down' if e['flags'] & F_DOWN else '', ' rested' if e['flags'] & F_REST else '',
                               ' LOCKED' if e['flags'] & F_LOCK else '',
                               ' face up' if e['flags'] & F_UP else '', ' token' if e['flags'] & F_TOKEN else ''])
                parts.append(f'{cards.code(cid)} {cards.name(cid)} (G{cards.grade(cid)}){tag}')
            lines.append(f'    {ZONE_NAMES[z]:<15} ' + ('\n' + ' ' * 20).join(parts))
        if cfg['energy'][s] >= 0:
            lines.append(f'    {"energy":<15} {cfg["energy"][s]}')
        if not any(e['seat'] == s and e['zone'] == 1 for e in entries):
            lines.append(f'    {"VC":<15} (the one the game set up)')
    return '\n'.join(lines)


def load_ini():
    """the ini as (cfg, entries) for `show`"""
    cfg = {'name': '?', 'turn': 0, 'energy': [-1, -1], 'ride': [False, False]}
    entries = []
    with open(INI, encoding='utf-8') as f:
        for raw in f:
            line = raw.split(';', 1)[0].strip()
            if '=' not in line:
                continue
            k, v = (s.strip() for s in line.split('=', 1))
            if k == 'name':
                cfg['name'] = v
            elif k == 'turn':
                cfg['turn'] = int(v)
            elif k in ('energy0', 'energy1'):
                cfg['energy'][int(k[-1])] = int(v)
            elif k in ('keepride0', 'keepride1'):
                cfg['ride'][int(k[-1])] = v == '0'
            elif k == 'card':
                p = v.split()
                entries.append(dict(seat=int(p[0]), zone=int(p[1]), flags=int(p[2]), ids=[int(x) for x in p[3].split('|')], line=0))
    return cfg, entries


def find_file(name):
    for cand in (name, os.path.join(FOLDER, name), os.path.join(FOLDER, name + '.txt')):
        if os.path.isfile(cand):
            return cand
    sys.exit(f'scenario: no file {name} (looked in . and {FOLDER})')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description='Scenario fights (engine/scenario.c): see the top of this file.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('new'); p.add_argument('name')
    p = sub.add_parser('set'); p.add_argument('file')
    p = sub.add_parser('check'); p.add_argument('file')
    sub.add_parser('show')
    sub.add_parser('off')
    a = ap.parse_args()

    if a.cmd == 'new':
        os.makedirs(FOLDER, exist_ok=True)
        path = os.path.join(FOLDER, re.sub(r'[^\w.-]+', '_', a.name) + ('' if a.name.endswith('.txt') else '.txt'))
        if os.path.exists(path):
            sys.exit(f'scenario: {path} exists already')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(TEMPLATE.format(name=a.name))
        print(f'wrote {path} (edit it, then: python -E -X utf8 scenario.py set {os.path.relpath(path, HERE)})')
        return
    if a.cmd == 'off':
        if os.path.exists(INI):
            os.remove(INI)
            print(f'deleted {INI} (F6 now arms nothing)')
        else:
            print('no scenario was set')
        return
    if a.cmd == 'show':
        if not os.path.exists(INI):
            print('no scenario is set (python -E -X utf8 scenario.py set FILE)')
            return
        cfg, entries = load_ini()
        print(describe(cfg, entries, Cards()))
        print(f'({INI})')
        return
    path = find_file(a.file)
    cards = Cards()
    cfg, entries, errors, warns = parse(path, cards)
    for w in warns:
        print(f'warning: {w}')
    if errors:
        for e in errors:
            print(f'error: {e}')
        sys.exit(f'scenario: {len(errors)} error(s): nothing written')
    if not entries:
        sys.exit('scenario: no cards in it: nothing written')
    print(describe(cfg, entries, cards))
    if a.cmd == 'check':
        print('ok (not written: use set)')
        return
    with open(INI, 'w', encoding='utf-8', newline='\n') as f:
        f.write(ini_text(cfg, entries, os.path.relpath(path, HERE)))
    print(f'wrote {INI}: in the game, CPU FIGHT screen, F6 arms it (needs engine v10.6.124+)')


if __name__ == '__main__':
    main()
