"""Merge 'Vanguard ZERO Textures' and 'Vanguard ZERO Audio' into one 'Vanguard ZERO' folder.

  python -X utf8 -I merge_zero.py PARENT            # dry run
  python -X utf8 -I merge_zero.py PARENT --apply

- The textures folder becomes PARENT/Vanguard ZERO; Music, Sound effects come in at the top,
  each character's voices go to Characters/<character>/Voices, zero.acf to Engine.
- _duplicates is re-sorted to mirror where each copy's original lives now (matched by bytes).
- Each voice 'Skin 0NN' folder gets a copy of that outfit's bust-up as 'Skin 0NN.png'.
- One INDEX.csv in Vanguard ZERO covers both old logs plus these moves; audio rows are written
  as ../Vanguard ZERO Audio/..., so organize_zero_textures.py <Vanguard ZERO> --undo reverses everything.
"""
import csv, hashlib, os, re, shutil, sys

TEX, AUD, NEW = 'Vanguard ZERO Textures', 'Vanguard ZERO Audio', 'Vanguard ZERO'
OUTFIT = re.compile(r'Skin 0(\d\d)$')


def walk(root, skip=()):
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if os.path.relpath(os.path.join(d, x), root).replace(os.sep, '/') not in skip]
        for f in fs:
            yield os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha1(f.read()).digest()


def plan_duplicates(tex):
    """_duplicates/<old path> -> _duplicates/<folder its original is in now>/<name>."""
    by_size = {}
    for r in walk(tex, skip={'_duplicates'}):
        if r.endswith('.png'):
            by_size.setdefault(os.path.getsize(os.path.join(tex, r)), []).append(r)
    moves, taken, unmatched = [], set(), 0
    for r in sorted(walk(os.path.join(tex, '_duplicates'))):
        p = os.path.join(tex, '_duplicates', r)
        h = sha(p)
        name = os.path.basename(r)
        base = re.sub(r' #-?\d+(\.png)$', r'\1', name)
        strip = lambda c: re.sub(r' #-?\d+(\.png)$', r'\1', os.path.basename(c))
        # generic sprites (UIMask, Background) are identical in many folders: prefer one with the same name
        cands = sorted(by_size.get(os.path.getsize(p), []),
                       key=lambda c: (strip(c) != base, os.path.basename(c) != base))
        orig = next((c for c in cands if sha(os.path.join(tex, c)) == h), None)
        folder = os.path.dirname(orig) if orig else 'Unmatched/' + os.path.dirname(r)
        unmatched += orig is None
        dst = f'_duplicates/{folder}/{name}'
        n = 2
        while dst.lower() in taken:
            dst = f'_duplicates/{folder}/{os.path.splitext(name)[0]} ({n}).png'
            n += 1
        taken.add(dst.lower())
        if dst != f'_duplicates/{r}':
            moves.append((f'_duplicates/{r}', dst))
    return moves, unmatched


def plan_audio(aud):
    moves = [('Music', 'Music'), ('Sound effects', 'Sound effects'), ('zero.acf', 'Engine/zero.acf'),
             ('Voices/All voice lines.csv', 'Characters/All voice lines.csv')]
    v = os.path.join(aud, 'Voices')
    for c in sorted(os.listdir(v)):
        if not os.path.isdir(os.path.join(v, c)):
            continue
        if c in ('Side characters', 'Other unnamed'):
            moves += [(f'Voices/{c}/{k}', f'Characters/{c}/{k}/Voices') for k in sorted(os.listdir(os.path.join(v, c)))]
        else:
            moves.append((f'Voices/{c}', f'Characters/{c}/Voices'))
    return [(f'../{AUD}/{s}', d) for s, d in moves]


def outfit_pictures(root):
    """(picture, Skin folder) for every voice Skin folder that has a bust-up of the same outfit."""
    out = []
    chars = os.path.join(root, 'Characters')
    for d, dirs, _ in os.walk(chars):
        for s in dirs:
            m = OUTFIT.match(s)
            if not m or os.path.basename(d) != 'Voices':
                continue
            char = os.path.dirname(d)
            key = re.match(r'(\d{3})', os.path.basename(char)).group(1)
            stem = f'6200{key[0]}{key[1:]}{m.group(1)}'
            for sub, pre in (('Bust-up', 'bustup'), ('Full body', 'skinbu')):
                pic = os.path.join(char, sub, f'{pre}{stem}.png')
                if os.path.exists(pic):
                    out.append((pic, os.path.join(d, s, f'{s}.png')))
                    break
    return out


def main():
    parent, apply = sys.argv[1], '--apply' in sys.argv
    tex, aud, new = (os.path.join(parent, x) for x in (TEX, AUD, NEW))
    assert os.path.isdir(tex) and os.path.isdir(aud) and not os.path.exists(new)
    dup, unmatched = plan_duplicates(tex)
    audio = plan_audio(aud)
    for s, d in audio:
        assert not os.path.exists(os.path.join(tex, d)), f'{d} already exists'
    print(f'{len(dup)} duplicates to re-sort ({unmatched} without an original), {len(audio)} audio moves')
    for s, d in audio[:6] + dup[:: max(1, len(dup) // 8)]:
        print('  ', s, '->', d)
    if not apply:
        return
    before = sum(1 for _ in walk(tex)) + sum(1 for _ in walk(aud))
    aud_rows = list(csv.reader(open(os.path.join(aud, 'INDEX.csv'), encoding='utf-8')))[1:]
    os.makedirs(new)  # move the children, not the folder: an open Explorer window blocks renaming it
    for child in os.listdir(tex):  # same names, so the textures INDEX rows stay valid
        os.rename(os.path.join(tex, child), os.path.join(new, child))
    with open(os.path.join(new, 'INDEX.csv'), 'a', newline='', encoding='utf-8') as fh:
        log = csv.writer(fh)
        log.writerows([f'../{AUD}/{s}', f'../{AUD}/{d}'] for s, d in aud_rows)
        for s, d in audio + dup:
            dst = os.path.join(new, d)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.rename(os.path.join(new, s), dst)
            log.writerow([s, d])
    for f in ('INDEX.csv', '_undo_organize.py'):  # superseded by the combined log in Vanguard ZERO
        os.remove(os.path.join(aud, f))
    pics = outfit_pictures(new)
    for src, dst in pics:
        shutil.copy2(src, dst)
    for d, _, _ in os.walk(new, topdown=False):
        if d != new and not os.listdir(d):
            os.rmdir(d)
    for d, _, _ in list(os.walk(aud, topdown=False)) + [(tex, 0, 0)]:
        try:
            os.rmdir(d)  # only succeeds when empty; a folder Explorer has open stays until it is closed
        except OSError:
            pass
    after = sum(1 for _ in walk(new)) - len(pics)
    print(f'done: {len(pics)} outfit pictures copied; files before {before}, after {after} '
          f'(2 fewer = the audio INDEX.csv and _undo copy); old folders left: '
          f'{[p for p in (aud, tex) if os.path.exists(p)]}')


if __name__ == '__main__':
    main()
