"""Sort the Vanguard ZERO texture export into readable folders, in place.

  python -X utf8 -I organize_zero_textures.py ROOT            # dry run
  python -X utf8 -I organize_zero_textures.py ROOT --apply    # move
  python -X utf8 -I organize_zero_textures.py ROOT --undo     # put back from INDEX.csv

Moves only, never deletes. Every move is logged to ROOT/INDEX.csv (old,new, relative).
Exact copies among AssetStudio "#123456" name-clash files go to ROOT/_duplicates.
"""
import csv, hashlib, os, re, sys

B = 'Texture2D Sprite/assets/@bundles'
A = 'Texture2D Sprite/assets'
GROUPS = {
    'Cards': ['clanunits'],
    'Clans': ['clanicons', 'clannameicon', 'clanflavor'],
    'Characters': ['characters'],
    'Cosmetics': ['furnitures', 'sleeves', 'skinbus', 'skinmids', 'skinwinlose', 'homeskin'],
    'Packs & Shop': ['openpack', 'prizeexchange', 'gemitemdialog', 'shoptournament', 'trialdeck'],
    'Events': ['challengefight', 'clanchallengeevent', 'clanevent', 'collaboevent', 'elementalevent',
               'rivalevent', 'seasonevent', 'seasonchange', 'towerevent', 'loginbonus', 'fightseason'],
    'Banners': ['banners'],
    'Story': ['story', 'storyalbum'],
    'UI': ['home', 'help', 'tutorial', 'nextfgguidance', 'team'],
    'Backgrounds': ['fightbg'],
    'Engine': ['vfx'],
}
DIR_MOVES = [('d2d', 'Characters/d2d pieces'),
             (f'{B}/units/illusts', 'Cards/illusts'),
             (f'{B}/units/bodies', 'Cards/bodies'),
             (f'{A}/atlases', 'UI/atlases')]
DIR_MOVES += [(f'{B}/{n}', f'{g}/{n}') for g, names in GROUPS.items() for n in names]
DIR_MOVES += [(f'{A}/{n}', f'Engine/{n}') for n in ('fonts', 'scenes', 'shaders', 'textmesh pro', 'lightningbolt')]
LEFTOVER = ['Texture2D Sprite/assets/@bundles/units', B, A, 'Texture2D Sprite']  # emptied, removed if empty


def loose_dest(name):
    if name.lower().startswith('background'):
        return f'Backgrounds/{name}'
    if '@' in name:
        return f'UI/root sprites/{name.split("@", 1)[0]}/{name}'
    return f'UI/root sprites/misc/{name}'


def plan(root):
    moves = [(s, d) for s, d in DIR_MOVES if os.path.isdir(os.path.join(root, s))]
    loose = os.path.join(root, 'Texture2D Sprite')
    moves += [(f'Texture2D Sprite/{f}', loose_dest(f)) for f in sorted(os.listdir(loose))
              if os.path.isfile(os.path.join(loose, f))]
    return moves


def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.digest()


def dupes(root):
    """#-suffixed files whose bytes equal another file of the same base name in the same folder."""
    out = []
    for d, _, files in os.walk(root):
        if '_duplicates' in d:
            continue
        clash = [f for f in files if re.search(r' #-?\d+\.png$', f)]
        if not clash:
            continue
        base_of = lambda f: re.sub(r' #-?\d+(\.png)$', r'\1', f)
        groups = {}
        for f in clash:
            groups.setdefault(base_of(f), []).append(f)
        for base, fs in groups.items():
            members = ([base] if base in files else []) + sorted(fs)
            seen = set()
            for f in members:
                h = sha(os.path.join(d, f))
                if h in seen:
                    rel = os.path.relpath(os.path.join(d, f), root).replace('\\', '/')
                    out.append((rel, f'_duplicates/{rel}'))
                seen.add(h)
    return out


def do_moves(root, moves, log):
    for s, d in moves:
        src, dst = os.path.join(root, s), os.path.join(root, d)
        if os.path.exists(dst):
            sys.exit(f'STOP: {d} already exists')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.rename(src, dst)
        log.writerow([s, d])


def count(root):
    return sum(len(fs) for _, _, fs in os.walk(root))


def main():
    root, flag = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else '')
    index = os.path.join(root, 'INDEX.csv')
    if flag == '--undo':
        rows = list(csv.reader(open(index, encoding='utf-8')))[1:]
        for s, d in reversed(rows):
            os.makedirs(os.path.dirname(os.path.join(root, s)), exist_ok=True)
            os.rename(os.path.join(root, d), os.path.join(root, s))
        os.rename(index, index + '.undone')
        print(f'undid {len(rows)} moves')
        return
    before = count(root)
    moves = plan(root)
    dests = [d for _, d in moves]
    assert len(dests) == len(set(d.lower() for d in dests)), 'two moves share a destination'
    print(f'{len(moves)} moves planned, {before} files')
    for s, d in moves[:len(DIR_MOVES)]:
        print(f'  {s}  ->  {d}')
    if flag != '--apply':
        return
    new = not os.path.exists(index)
    with open(index, 'a', newline='', encoding='utf-8') as f:
        log = csv.writer(f)
        if new:
            log.writerow(['old', 'new'])
        do_moves(root, moves, log)
        for p in LEFTOVER:
            full = os.path.join(root, p)
            if os.path.isdir(full) and not os.listdir(full):
                os.rmdir(full)
        dup = dupes(root)
        do_moves(root, dup, log)
    after = count(root) - 1  # INDEX.csv
    print(f'moved; {len(dup)} exact duplicates set aside; files before {before}, after {after}')
    assert before == after, 'file count changed!'


if __name__ == '__main__':
    main()
