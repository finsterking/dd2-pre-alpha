"""Regroup each ZERO character by outfit: Characters/<char>/Skins/Skin 0NN/{Bust-up.png, Full body.png, ..., Voices/}.

  python -X utf8 -I regroup_zero_skins.py ROOT            # dry run  (ROOT = ...\\Vanguard ZERO)
  python -X utf8 -I regroup_zero_skins.py ROOT --apply

Moves only (plus deleting the 'Skin 0NN.png' preview copies made by merge_zero.py after checking they are
byte-identical to the picture that moves into the same folder). Files whose name has no outfit id (Birthday,
home illustrations) stay where they are. Every move is appended to ROOT/INDEX.csv.
"""
import csv, hashlib, os, re, sys

TYPES = {'Bust-up', 'Full body', 'Win and lose poses', 'Icons and faces', 'Live2D', '2D sprite sheets',
         '2D sprite pieces', 'Chibi 3D model', 'Chibi thumbnail', 'Home illustrations', 'Birthday', 'Voices'}
ID = re.compile(r'(?<!\d)(?:62|70)0\d\d\d\d(\d\d)(?!\d)')   # 62|70, 0, group, character, outfit
SINGLE = {  # (folder, file-name stem pattern) -> name inside the Skin folder; others keep their name in a sub-folder
    'Bust-up': ((r'^bustup\d+\.png$', 'Bust-up.png'), (r'^skinmid\d+_mask\.png$', 'Bust-up mask.png')),
    'Full body': ((r'^skinbu\d+\.png$', 'Full body.png'), (r'^skinbu\d+_mask\.png$', 'Full body mask.png')),
    'Win and lose poses': ((r'^skinwin\d+\.png$', 'Win pose.png'), (r'^skinwin\d+_mask\.png$', 'Win pose mask.png'),
                           (r'^skinlose\d+\.png$', 'Lose pose.png'), (r'^skinlose\d+_mask\.png$', 'Lose pose mask.png')),
}
SUBDIR = {'Icons and faces': 'Icons and faces', 'Live2D': 'Live2D', '2D sprite sheets': '2D sprites/Sheets',
          '2D sprite pieces': '2D sprites/Pieces', 'Chibi 3D model': 'Chibi/3D model',
          'Chibi thumbnail': 'Chibi/Thumbnail'}


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha1(f.read()).digest()


def char_dirs(chars):
    for d, dirs, _ in os.walk(chars):
        if TYPES & set(dirs):
            yield d
            dirs[:] = []


def plan(root):
    chars = os.path.join(root, 'Characters')
    rel = lambda p: os.path.relpath(p, root).replace(os.sep, '/')
    moves, stay, copies = [], [], []
    for c in sorted(char_dirs(chars)):
        skins = f'{rel(c)}/Skins'
        for t in sorted(TYPES - {'Voices'}):
            tp = os.path.join(c, t)
            if not os.path.isdir(tp):
                continue
            for d, _, fs in os.walk(tp):
                for f in fs:
                    src = rel(os.path.join(d, f))
                    m = ID.search(f)
                    if not m:
                        stay.append(src)
                        continue
                    skin = f'{skins}/Skin 0{m.group(1)}'
                    inner = os.path.relpath(os.path.join(d, f), tp).replace(os.sep, '/')
                    name = next((n for pat, n in SINGLE.get(t, ()) if re.match(pat, f)), None)
                    dst = f'{skin}/{name}' if name else f'{skin}/{SUBDIR.get(t, t)}/{inner}'
                    moves.append((src, dst))
        vp = os.path.join(c, 'Voices')
        if os.path.isdir(vp):
            for s in sorted(os.listdir(vp)):
                if re.match(r'Skin 0\d\d$', s):
                    moves.append((f'{rel(vp)}/{s}', f'{skins}/{s}/Voices'))
                    copy = os.path.join(vp, s, f'{s}.png')
                    if os.path.exists(copy):
                        copies.append(copy)
    return moves, stay, copies


def fix_sheets(root, mapping):
    """The 'File' column of the voice spreadsheets pointed at the old locations."""
    skin = re.compile(r'^(.*?)/(Skin 0\d\d)/(.*)$')
    for d, _, fs in os.walk(os.path.join(root, 'Characters')):
        for f in fs:
            if f not in ('Voice lines.csv', 'All voice lines.csv'):
                continue
            p = os.path.join(d, f)
            rows = list(csv.reader(open(p, encoding='utf-8-sig')))
            i = rows[0].index('File')
            for r in rows[1:]:
                m = skin.match(r[i])
                if m:
                    r[i] = f'{m.group(1)}/Skins/{m.group(2)}/Voices/{m.group(3)}'
                else:  # My Room lines already moved to <char>/Voices/My Room by merge_zero.py
                    r[i] = re.sub(r'^(.*?)/My Room/', r'\1/Voices/My Room/', r[i])
            with open(p, 'w', newline='', encoding='utf-8-sig') as fh:
                csv.writer(fh).writerows(rows)


def main():
    root, apply = sys.argv[1], '--apply' in sys.argv
    moves, stay, copies = plan(root)
    dsts = [d.lower() for _, d in moves]
    assert len(set(dsts)) == len(dsts), 'two files would land on one name'
    files = [m for m in moves if not os.path.isdir(os.path.join(root, m[0]))]
    skins = {re.match(r'(.*?/Skins/Skin 0\d\d)', d).group(1) for _, d in moves}
    print(f'{len(files)} files + {len(moves) - len(files)} voice folders into {len(skins)} Skin folders; '
          f'{len(stay)} files stay (no outfit in name); {len(copies)} preview copies to remove')
    for s, d in moves[:: max(1, len(moves) // 14)]:
        print('  ', s, '->', d)
    kinds = {}
    for s in stay:
        k = next(p for p in s.split('/') if p in TYPES)
        kinds[k] = kinds.get(k, 0) + 1
    print('   stay, by folder:', kinds)
    odd = [d for _, d in moves if d.count('/') > 6 and 'Voices' not in d]
    print('   moves with an unexpected depth:', len(odd), odd[:3])
    if not apply:
        return
    # preview copies: only delete when identical to the picture that now takes their place
    by_dst = {d: s for s, d in moves}
    kept = 0
    for c in copies:
        skins_dir = os.path.relpath(os.path.dirname(c), root).replace(os.sep, '/')   # .../Voices/Skin 0NN
        target = skins_dir.replace('/Voices/', '/Skins/')
        orig = next((by_dst[f'{target}/{n}'] for n in ('Bust-up.png', 'Full body.png') if f'{target}/{n}' in by_dst), None)
        if orig and sha(c) == sha(os.path.join(root, orig)):
            os.remove(c)
        else:
            kept += 1  # not provably a copy: it travels with the voices
    print(f'{len(copies) - kept} preview copies removed, {kept} kept')
    with open(os.path.join(root, 'INDEX.csv'), 'a', newline='', encoding='utf-8') as fh:
        log = csv.writer(fh)
        for s, d in moves:
            src, dst = os.path.join(root, s), os.path.join(root, d)
            if os.path.exists(dst):
                sys.exit(f'STOP: {d} already exists')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.rename(src, dst)
            log.writerow([s, d])
    fix_sheets(root, moves)
    for d, _, _ in os.walk(os.path.join(root, 'Characters'), topdown=False):
        try:
            os.rmdir(d)
        except OSError:
            pass
    print('done')


if __name__ == '__main__':
    main()
