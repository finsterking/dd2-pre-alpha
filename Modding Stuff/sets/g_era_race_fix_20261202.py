"""card-fixer 2026-12-02 (user: "alot of cards are wrong race"): our G cards kept the DD2 Super mod's race numbers. The game's race
table (common.mbb section 9, 127 races 0-126 on the author's install) has none of these 7, so 15 / 19 / 34 / 37 / 39 / 63 showed the
BanG Dream / Music races (Zodiac Time Beast = "Pastel*Palettes" ...). New races 127-133 after the author's last (author first: if his
table grows past 126, move ours). The add-on ships their names (tools/addon/make_tester_addon.py G_RACES).

  python -E -X utf8 g_era_race_fix_20261202.py           dry run: what would change
  python -E -X utf8 g_era_race_fix_20261202.py --apply   write (backup in output/backups/card_fixer_races_<stamp>, line endings kept)

Changes: every sets/*/_data/races_en.json (name -> number map make_specs uses); card stats race / race2 in sets/g_*/cards (from the card's
DingDongDB races, so the 3 Touken Tachi cards on 43 = Uchigatana move to 45 too); race filters (filter type 7) in every
sets/*/_data/super_rows.json row (Super numbering -> ours) and in card-file "set" values."""
import glob, json, os, re, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'donor_modtool'))
import abilities

# name -> (new number, Japanese name); English text for zh tables (as the Buddyfight races)
NEW = {'Zodiac Time Beast': (127, '十二支刻獣'), 'Zeroth Dragon': (128, 'ゼロスドラゴン'), 'Royal Beast': (129, 'ロイヤルビースト'),
       'Dark Elf': (130, 'ダークエルフ'), 'Gyze': (131, 'ギーゼ'), 'Chrono Dragon': (132, 'クロノドラゴン'),
       'Fairy Dragon': (133, 'フェアリードラゴン')}
SUPER = {15: 131, 19: 132, 34: 127, 37: 128, 39: 130, 63: 129}          # Super mod race number -> ours (filter values)
ALIAS = {'Winged Dragon': 'Wing Dragon', 'Skeleton': 'Skelton'}       # DingDongDB spelling -> the game's race name


def filter_pairs(flat):
    return [(k, k + '_value') for k in flat if 'filter' in k.rsplit('.', 1)[-1] and not k.endswith(('_value', 'filters'))
            and k + '_value' in flat]


def text(path):
    with open(path, 'rb') as f:
        raw = f.read()
    return raw.decode('utf-8'), b'\r\n' in raw


def write(path, s, crlf, backup):
    dst = os.path.join(backup, os.path.relpath(path, HERE))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(path, dst)
    s = s.replace('\r\n', '\n')
    with open(path, 'wb') as f:
        f.write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8'))


def main():
    apply = '--apply' in sys.argv
    backup = os.path.join(HERE, '..', 'output', 'backups', 'card_fixer_races_' + time.strftime('%Y%m%d_%H%M%S'))
    todo = []          # (path, new text, crlf, note)

    # 1. races_en.json: the 7 names -> 127-133 (Fairy Dragon added)
    races = None
    for p in sorted(glob.glob(os.path.join(HERE, '*', '_data', 'races_en.json'))):
        s, crlf = text(p)
        new = s
        for name, (num, _) in NEW.items():
            pat = re.compile(r'("' + re.escape(name) + r'":\s*)\d+')
            new = pat.sub(lambda m: m.group(1) + str(num), new) if pat.search(new) else new
        d = json.loads(new)
        if 'Fairy Dragon' not in d:
            new = re.sub(r'\n\}\s*$', ',\n "Fairy Dragon": 133\n}\n', new.replace('\r\n', '\n'))
            d = json.loads(new)
        races = races or d
        if new.replace('\r\n', '\n') != s.replace('\r\n', '\n'):
            todo.append((p, new, crlf, 'races_en'))
    races = dict(races)
    for a, b in ALIAS.items():
        races.setdefault(a, races[b])

    # 2. card stats race / race2 from the card's DingDongDB races
    cards = 0
    for p in sorted(glob.glob(os.path.join(HERE, 'g_*', 'cards', '*', '*.json'))):
        s, crlf = text(p)
        d = json.loads(s)
        st, want = d.get('stats') or {}, [r for r in ((d.get('_ddb') or {}).get('race') or []) if r]
        new, notes = s, []
        for key, name in zip(('race', 'race2'), want):
            num = races.get(name)
            if num is None or st.get(key) == num:
                continue
            pat = re.compile(r'("' + key + r'":\s*)' + str(st.get(key, 0)) + r'\b')
            if len(pat.findall(new)) != 1:
                sys.exit(f'{p}: cannot place {key} {st.get(key)} -> {num} ({len(pat.findall(new))} matches)')
            new = pat.sub(lambda m: m.group(1) + str(num), new)
            notes.append(f'{key} {st.get(key)}->{num} {name}')
        # race filter values a card file sets itself ("set": {"...filter": 7, "...filter_value": 34})
        for ab in d.get('abilities') or []:
            sets = ab.get('set') if isinstance(ab, dict) else None
            for k, v in (sets or {}).items():
                if k.endswith('_value') and isinstance(v, int) and v in SUPER and sets.get(k[:-6]) in (7, '7'):
                    pat = re.compile(r'("' + re.escape(k) + r'":\s*)' + str(v) + r'\b')
                    new = pat.sub(lambda m: m.group(1) + str(SUPER[v]), new)
                    notes.append(f'set {k} {v}->{SUPER[v]} (filter 7)')
        if new != s:
            cards += 1
            todo.append((p, new, crlf, d['code'] + ': ' + ', '.join(notes)))
        elif notes:
            print('  ', d['code'], notes)

    # 3. super_rows.json: filter type 7 values, Super numbering -> ours
    for p in sorted(glob.glob(os.path.join(HERE, '*', '_data', 'super_rows.json'))):
        s, crlf = text(p)
        rows = json.loads(s)
        changed = []
        for key, hx in rows.items():
            row = bytes.fromhex(hx)
            flat = abilities.decode(row)
            for fk, vk in filter_pairs(flat):
                if flat[fk] & 0xFFFF == 7 and flat[vk] in SUPER:
                    row = abilities.put(row, vk, SUPER[flat[vk]])
                    changed.append(f'{key} {vk} {flat[vk]}->{SUPER[flat[vk]]}')
            rows[key] = row.hex() if changed and row.hex() != hx else hx
        if changed:
            new = s
            for key in rows:
                old_hx = json.loads(s)[key]
                if rows[key] != old_hx:
                    new = new.replace(old_hx, rows[key], 1)
            assert json.loads(new) == rows, p
            todo.append((p, new, crlf, f'{len(changed)} race filter(s): ' + '; '.join(changed[:4]) + (' ...' if len(changed) > 4 else '')))

    for p, _, _, note in todo:
        print(os.path.relpath(p, HERE), '|', note[:220])
    print(f'{len(todo)} file(s), {cards} card file(s)', '' if apply else '(dry run: --apply writes)')
    if apply:
        for p, new, crlf, _ in todo:
            write(p, new, crlf, backup)
        print('backup:', backup)


if __name__ == '__main__':
    main()
