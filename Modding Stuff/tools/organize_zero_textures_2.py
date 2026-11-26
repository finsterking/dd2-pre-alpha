"""Second pass over the sorted Vanguard ZERO textures: plain-English folder names,
one folder per character, ID folders with 1-10 files flattened into "<id> <file>.png".

  python -X utf8 -I organize_zero_textures_2.py ROOT            # dry run
  python -X utf8 -I organize_zero_textures_2.py ROOT --apply

Moves only. Every file move is appended to ROOT/INDEX.csv, so
organize_zero_textures.py ROOT --undo puts back both passes.
"""
import csv, os, re, sys
from collections import Counter

# read from Events/loginbonus/birthday/<key>/charaname.png
NAMES = {
    101: 'Aichi Sendou', 102: 'Toshiki Kai', 103: 'Misaki Tokura', 104: 'Kamui Katsuragi', 106: 'Yuta Izaki',
    107: 'Ninja Master NEO', 108: 'Emi Sendou', 110: 'Kyou Yahagi', 111: 'Kenji Mitsusada', 112: 'Ren Suzugamori',
    113: 'Tetsu Shinjou', 114: 'Asaka Narumi', 116: 'Leon Soryu', 117: 'Christopher Lo', 119: 'Rekka Tatsunagi',
    202: 'Taishi Miwa', 203: 'Kourin Tatsunagi', 204: 'Suiko Tatsunagi', 208: 'Shin Nitta', 209: 'Gillian Chen',
    210: 'Sharlene Chen', 211: 'Gillian & Sharlene', 214: 'Naoki Ishida', 215: 'Shingo Komoi',
    216: 'Olivier Gaillard', 217: 'Rati Curti', 218: 'Raul Serra', 219: 'Philippe Neve', 501: 'Chrono Shindou',
    502: 'Shion Kiba', 503: 'Tokoha Anjou', 504: 'Mamoru Anjou', 505: 'Kouji Ibuki', 506: 'Jaime Alcaraz',
    507: 'Taiyou Asukawa', 508: 'Rin Hashima', 509: 'Shouma Shinonome', 510: 'Yuichirou Kanzaki',
    511: 'Kumi Okazaki', 512: 'Tsuneto Tado', 513: 'Karl Yamaji', 514: 'Kei Nagara', 515: 'Ryuutarou Ooyama',
    516: 'Saya Yatomi', 521: 'Luna Yumizuki', 522: 'Am Chouno', 523: 'Lyuuz Myoujin', 524: 'Satoru Enishi',
    525: 'Sousuke Wakamizu', 531: 'Kazuma Toukairin', 532: 'Kazumi Onimaru', 533: 'Anri Hayao',
    534: 'Noa Hoshizaki', 535: 'Saori Fuchitaka', 536: 'Berno Fahrenheit', 541: 'Valeos', 543: 'Gredora',
}
CHAR_ID = re.compile(r'(?:62|70)0(\d\d)(\d\d)\d\d')   # 62 = 2D art, 70 = chibi; group, character, outfit
WRAPPERS = {'textures', 'texture', 'material', 'materials'}


def char_folder(key):
    if key in NAMES:
        return f'Characters/{key} {NAMES[key]}'
    if key // 100 == 8:  # home illustrations showing several characters
        return 'Characters/Group illustrations'
    if key // 100 == 3:
        return f'Characters/Side characters/{key}'
    return f'Characters/Other unnamed/{key}'


def char_key(rel):
    m = CHAR_ID.search(rel)
    return int(m.group(1)) * 100 + int(m.group(2)) if m else None


class Plan:
    def __init__(self, root):
        self.root, self.moves = root, []

    def files(self, src):
        base = os.path.join(self.root, src)
        for d, _, fs in os.walk(base):
            for f in fs:
                yield os.path.relpath(os.path.join(d, f), base).replace(os.sep, '/')

    def tree(self, src, dst):
        """Move a folder as is."""
        for r in self.files(src):
            self.moves.append((f'{src}/{r}', f'{dst}/{r}'))

    def flat(self, src, dst, keep_top=False):
        """Pull every file up into dst, naming it after the folders it came from."""
        for r in self.files(src):
            *dirs, f = r.split('/')
            sub = ''
            if keep_top and dirs:
                sub, dirs = dirs[0] + '/', dirs[1:]
            pre = [p for p in dirs if p.lower() not in WRAPPERS and p.lower() not in f.lower()]
            self.moves.append((f'{src}/{r}', f'{dst}/{sub}' + ' '.join(pre + [f])))

    def chars(self, src, kind, flat=True, key_from=char_key):
        for r in self.files(src):
            key = key_from(r)
            if key is None:
                self.moves.append((f'{src}/{r}', f'Characters/_other/{kind}/{r}'))
                continue
            *dirs, f = r.split('/')
            pre = [p for p in dirs if p.lower() not in WRAPPERS and p.lower() not in f.lower()
                   and not (CHAR_ID.search(p) and CHAR_ID.search(f))] if flat else []
            pre = list(dict.fromkeys(pre))  # l2d<id>/l2d<id>/ -> one prefix
            folder = char_folder(key)
            sub = '' if folder.endswith('Group illustrations') else f'/{kind}'
            self.moves.append((f'{src}/{r}', f'{folder}{sub}/' + ' '.join(pre + [f])))


def season(sid):
    return f'Events/Seasons/20{sid[:2]}-{sid[2:4]} part {int(sid[4:])}'


def build(root):
    p = Plan(root)
    ex = lambda s: os.path.isdir(os.path.join(root, s))
    C, B = 'Characters/characters', 'Banners/banners'

    p.flat('Backgrounds/fightbg', 'Backgrounds')
    for a, b in [('dummy', 'Dummy'), ('home', 'Home'), ('homeshop', 'Home shop'), ('npcfight', 'NPC fights')]:
        p.tree(f'{B}/{a}', f'Banners/{b}')
    p.flat(f'{B}/homepopup', 'Banners/Home popups')
    p.flat(f'{B}/openpack', 'Banners/Booster packs')

    p.tree('Cards/illusts', 'Cards/Card art')
    p.tree('Cards/bodies', 'Cards/Unit bodies')
    p.tree('Cards/clanunits', 'Cards/Clan units')

    p.chars(f'{C}/skins', 'Icons and faces')
    p.chars(f'{C}/l2d', 'Live2D')
    p.chars(f'{C}/d2d', '2D sprite sheets')
    p.chars('Characters/d2d pieces', '2D sprite pieces')
    p.chars(f'{C}/m3d', 'Chibi 3D model')
    p.chars(f'{C}/thumbnail', 'Chibi thumbnail')
    p.chars(f'{C}/homeillust', 'Home illustrations')
    p.chars('Cosmetics/skinbus', 'Full body')
    p.chars('Cosmetics/skinmids', 'Bust-up')
    p.chars('Cosmetics/skinwinlose', 'Win and lose poses')
    p.chars('Events/loginbonus/birthday', 'Birthday', key_from=lambda r: int(r.split('/')[0]))

    for a, b in [('clanflavor', 'Flavor text'), ('clanicons', 'Icons'), ('clannameicon', 'Name logos')]:
        p.tree(f'Clans/{a}', f'Clans/{b}')

    p.flat('Cosmetics/furnitures/model3d', 'Cosmetics/Furniture/Textures')
    p.tree('Cosmetics/furnitures/thumbnail', 'Cosmetics/Furniture/Thumbnails')
    p.tree('Cosmetics/sleeves', 'Cosmetics/Sleeves')
    p.tree('Cosmetics/homeskin', 'Cosmetics/Home skin categories')

    for a, b in [('abilities', 'Abilities'), ('attacks', 'Attacks'), ('card', 'Card actions'),
                 ('circles', 'Circles'), ('others', 'Other'), ('common', 'Common')]:
        p.flat(f'Engine/vfx/{a}', f'Effects/{b}')
    for a, b in [('fonts', 'Fonts'), ('shaders', 'Shaders'), ('lightningbolt', 'Lightning bolt'), ('scenes', 'Scenes')]:
        p.tree(f'Engine/{a}', f'Engine/{b}')
    p.flat('Engine/textmesh pro', 'Engine/TextMesh Pro')

    E = 'Events'
    p.tree(f'{E}/challengefight/banners', f'{E}/Challenge fights')
    p.tree(f'{E}/clanevent/gacha', f'{E}/Clan event gacha')
    for a, b in [('clanchallengeevent', 'Clan challenges'), ('collaboevent', 'Collab events'),
                 ('elementalevent', 'Elemental event'), ('rivalevent', 'Rival events'), ('towerevent', 'Tower events')]:
        p.flat(f'{E}/{a}', f'{E}/{b}')
    p.tree(f'{E}/seasonevent', f'{E}/Season events')
    for a, b in [('beginner', 'Beginner'), ('daily', 'Daily'), ('event', 'Event'), ('newandcomeback', 'New and comeback')]:
        p.tree(f'{E}/loginbonus/{a}', f'{E}/Login bonus/{b}')
    for src in (f'{E}/fightseason', f'{E}/seasonchange'):
        for r in p.files(src):
            *dirs, f = r.split('/')
            dst = season(dirs[0]) + '/' + f if dirs else f'{E}/Seasons/{f}'
            p.moves.append((f'{src}/{r}', dst))

    P = 'Packs & Shop'
    p.tree(f'{P}/openpack', f'{P}/Booster boxes')
    p.tree(f'{P}/gemitemdialog', f'{P}/Gem items')
    for a, b in [('seticon', 'Set icons'), ('setmaterialicon', 'Set material icons'), ('tabicon', 'Tab icons')]:
        p.tree(f'{P}/prizeexchange/{a}', f'{P}/Prize exchange/{b}')
    p.tree(f'{P}/shoptournament', f'{P}/Shop tournaments')
    p.tree(f'{P}/trialdeck', f'{P}/Trial decks')

    S = 'Story/story'
    for a, b in [('cp', 'Main/cp'), ('ep', 'Main/ep'), ('series', 'Main/Series'),
                 ('g_series/g_cp', 'G/cp'), ('g_series/g_ep', 'G/ep'), ('g_series/g_series', 'G/Series')]:
        p.tree(f'{S}/{a}', f'Story/{b}')
    p.flat('Story/storyalbum', 'Story/Album')

    p.tree('UI/atlases', 'UI/Atlases')
    p.flat('UI/help', 'UI/Help')
    for f in p.files('UI/home'):
        if not f.startswith('textures/'):
            p.moves.append((f'UI/home/{f}', f'UI/Home/{f}'))
    p.flat('UI/home/textures/2dfield', 'UI/Home field')
    p.tree('UI/nextfgguidance', 'UI/Next fight guidance')
    p.tree('UI/root sprites', 'UI/Loose sprites')
    p.flat('UI/team', 'UI/Team ranks')
    p.flat('UI/tutorial', 'UI/Tutorial')
    return p.moves


def settle_clashes(root, moves):
    """Two files landing on one name: an identical copy goes to _duplicates, a different one gets ' (2)'."""
    read = lambda s: open(os.path.join(root, s), 'rb').read()
    first, out = {}, []
    for s, d in moves:
        k = d.lower()
        if k not in first:
            first[k] = s
            out.append((s, d))
        elif read(s) == read(first[k]):
            out.append((s, f'_duplicates/{s}'))
        else:
            n = 2
            while f'{os.path.splitext(k)[0]} ({n}){os.path.splitext(k)[1]}' in first:
                n += 1
            d2 = f'{os.path.splitext(d)[0]} ({n}){os.path.splitext(d)[1]}'
            first[d2.lower()] = s
            out.append((s, d2))
    return out


def main():
    root, apply = sys.argv[1], '--apply' in sys.argv
    moves = build(root)
    moves = settle_clashes(root, moves)
    srcs = [s for s, _ in moves]
    dsts = [d.lower() for _, d in moves]
    assert len(set(srcs)) == len(srcs), 'a file is planned twice'
    clash = {d for d, n in Counter(dsts).items() if n > 1}
    assert not clash, f'name clashes: {sorted(clash)[:20]}'
    moved = set(srcs)
    left = [f for d, _, fs in os.walk(root) for f in
            [os.path.relpath(os.path.join(d, x), root).replace(os.sep, '/') for x in fs]
            if not f.startswith('_duplicates/') and '/' in f and f not in moved]
    tops = {}
    for _, d in moves:
        k = '/'.join(d.split('/')[:2])
        tops[k] = tops.get(k, 0) + 1
    for k in sorted(tops):
        print(f'{tops[k]:6}  {k}')
    print(f'{len(moves)} files to move; not covered by the plan: {len(left)}')
    for f in left[:30]:
        print('   left:', f)
    if not apply:
        return
    with open(os.path.join(root, 'INDEX.csv'), 'a', newline='', encoding='utf-8') as fh:
        log = csv.writer(fh)
        for s, d in moves:
            src, dst = os.path.join(root, s), os.path.join(root, d)
            if os.path.exists(dst) and s.lower() != d.lower():  # case-only rename is the same file on Windows
                sys.exit(f'STOP: {d} already exists')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.rename(src, dst)
            log.writerow([s, d])
    for d, dirs, fs in os.walk(root, topdown=False):
        if d != root and not os.listdir(d):
            os.rmdir(d)
    fix_case(root, {os.path.dirname(d) for _, d in moves})
    print('done')


def fix_case(root, dirs):
    """Folders reused through a case-only rename (sleeves -> Sleeves) keep the old case; rename via a temp name."""
    for rel in sorted(dirs, key=len):
        cur = root
        for part in rel.split('/'):
            real = next((x for x in os.listdir(cur) if x.lower() == part.lower()), part)
            if real != part:
                os.rename(os.path.join(cur, real), os.path.join(cur, real + '.tmpcase'))
                os.rename(os.path.join(cur, real + '.tmpcase'), os.path.join(cur, part))
            cur = os.path.join(cur, part)


if __name__ == '__main__':
    main()
