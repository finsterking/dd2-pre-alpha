"""Give the Vanguard ZERO voice files readable names from the Whisper transcripts.

  python -X utf8 -I zero_voice_rename.py VOICES TRANSCRIPTS_DIR            # dry run: counts + samples
  python -X utf8 -I zero_voice_rename.py VOICES TRANSCRIPTS_DIR --apply

<Skin>/<set>/em00000.ogg  ->  <Skin>/<set>/<Category>/em00000 - Yay!.ogg
Writes "Voice lines.csv" (Japanese + English) into every character folder and "All voice lines.csv" at VOICES.
Every rename is appended to the audio INDEX.csv (one level above VOICES), so the existing undo still works.
"""
import csv, glob, os, re, sys

CATEGORY = {
    '1 Home lines': {'cf': 'Fight requests', 'co': 'Catchphrases', 'ct': 'Tips', 'ff': 'Friend invites',
                     'fg': 'Grade up', 'gr': 'Gacha', 'gt': 'Greetings', 'hb': 'Birthday', 'lb': 'Login bonus',
                     'lg': 'Welcome', 'lu': 'Level up', 'no': 'News', 'ru': 'Rank up', 'sp': 'Shop',
                     'sq': 'Quest complete', 'em': 'Reactions', 'fv': 'Fight calls', 'dm': 'Taking damage',
                     'fe': 'Fight end', 'tl': 'Time running out', 'wt': 'Thinking',
                     'hi0': 'Home chat', 'hi1': 'Morning', 'hi2': 'Noon', 'hi3': 'Afternoon', 'hi4': 'Evening',
                     'hi5': 'Late night', '51': 'Room chat', '52': 'Room chat', '55': 'Room chat'},
    '2 Fight lines': {'cd': 'Deck and hand warnings', 'dm': 'Taking damage', 'em': 'Emotes', 'fe': 'Fight end',
                      'fv': 'Fight calls', 'gt': 'Fight greetings', 'sk': 'Skill calls', 'tl': 'Time running out',
                      'wt': 'Thinking', 'co': 'Catchphrases'},
    '3 Other lines': {'em': 'Reactions', 'sp': 'Story lines', 'tt': 'Calling names', 'fv': 'Fight calls'},
}
# what Whisper writes when a clip has no words in it
HALLUCINATIONS = ('ご視聴ありがとうございました', 'ご視聴ありがとうございます', 'チャンネル登録', 'おやすみなさい。また明日')
KANA_ONLY = re.compile(r'^[぀-ヿー〜~!！?？。、…・ っッ\s]*$')


def code_of(name):
    m = re.match(r'(hi\d|[a-z]+|\d\d)', name)
    return m.group(1) if m else ''


def load(folder, stem):
    rows = {}
    for p in glob.glob(os.path.join(folder, stem + '.csv')) + glob.glob(os.path.join(folder, stem + '.*.csv')):
        for r in csv.reader(open(p, encoding='utf-8')):
            if r:
                rows[r[0]] = (r[1], float(r[2]), float(r[3]))
    return rows


def label(ja, en):
    """English shown in the file name; None = no usable words."""
    jt, lp, ns = ja
    if not jt.strip() or ns > 0.6 or any(h in jt for h in HALLUCINATIONS):
        return '(no words)'
    if KANA_ONLY.match(jt) and len(jt) <= 10 and lp < -0.6:
        kind = '(laughs)' if re.search(r'(は|ハ|ふ|フ|へ|ヘ)\1', jt) else '(shout)'
        return f'{kind} {jt.strip()[:15]}'
    e = (en[0] if en else '').strip()
    return e or '(untranslated)'


def safe(text, n=60):
    t = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', text).strip().rstrip('.')
    t = re.sub(r'\s+', ' ', t)
    if len(t) > n:
        t = t[:n].rsplit(' ', 1)[0].rstrip(',;.') + '…'
    return t


def plan(voices, ja, en):
    moves, sheet = [], []
    for rel in sorted(ja):
        parts = rel.split('/')
        i = next(k for k, p in enumerate(parts) if p.startswith('Skin') or p == 'My Room')
        char, f, parts = '/'.join(parts[:i]), parts[-1], [None] + parts[i:]  # 'Other unnamed/118' is one character
        code = code_of(f)
        if parts[1].startswith('Skin'):
            skin, st = parts[1], parts[2]
            cat = CATEGORY.get(st, {}).get(code) or CATEGORY.get(st, {}).get(code[:2]) or f'Other ({code})'
            folder = f'{char}/{skin}/{st}/{cat}'
        else:  # My Room/<sub>/file
            skin, st, cat = '', 'My Room', 'My Room'
            folder = '/'.join([char] + parts[1:-1])
        eng = label(ja[rel], en.get(rel))
        new = f'{folder}/{os.path.splitext(f)[0]} - {safe(eng)}.ogg'
        moves.append((rel, new))
        sheet.append({'Character': char, 'Skin': skin, 'Set': st, 'Category': cat, 'Code': os.path.splitext(f)[0],
                      'Japanese': ja[rel][0], 'English': (en.get(rel) or ('',))[0], 'Shown as': eng,
                      'Confidence': ja[rel][1], 'File': new})
    return moves, sheet


def main():
    voices, tdir, apply = sys.argv[1], sys.argv[2], '--apply' in sys.argv
    ja, en = load(tdir, 'ja'), load(tdir, 'en')
    # only one clip per distinct Japanese line was translated; repeats share its English
    by_text = {ja[k][0]: v for k, v in en.items() if k in ja}
    en = {k: en.get(k) or by_text.get(v[0]) for k, v in ja.items() if en.get(k) or v[0] in by_text}
    on_disk = {os.path.relpath(os.path.join(d, f), voices).replace(os.sep, '/')
               for d, _, fs in os.walk(voices) for f in fs if f.endswith('.ogg')}
    missing = on_disk - set(ja)
    ja = {k: v for k, v in ja.items() if k in on_disk}
    moves, sheet = plan(voices, ja, en)
    dsts = [d.lower() for _, d in moves]
    assert len(set(dsts)) == len(dsts), 'two files would get the same name'
    kinds = {}
    for r in sheet:
        k = r['Shown as'].split(')')[0] + ')' if r['Shown as'].startswith('(') else 'translated'
        kinds[k] = kinds.get(k, 0) + 1
    print(f'{len(moves)} files to rename, {len(missing)} without a transcript, {len(en)} English rows', kinds)
    for s, d in moves[:: max(1, len(moves) // 25)]:
        print('  ', s, '->', d.split('/', 1)[1])
    if not apply:
        return
    index = os.path.join(os.path.dirname(voices.rstrip('/\\')), 'INDEX.csv')
    pre = os.path.basename(voices.rstrip('/\\')) + '/'
    with open(index, 'a', newline='', encoding='utf-8') as fh:
        log = csv.writer(fh)
        for s, d in moves:
            src, dst = os.path.join(voices, s), os.path.join(voices, d)
            if os.path.exists(dst):
                sys.exit(f'STOP: {d} already exists')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.rename(src, dst)
            log.writerow([pre + s, pre + d])
    cols = list(sheet[0])
    with open(os.path.join(voices, 'All voice lines.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(sheet)
    by_char = {}
    for r in sheet:
        by_char.setdefault(r['Character'], []).append(r)
    for char, rows in by_char.items():
        with open(os.path.join(voices, char, 'Voice lines.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
            w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
    for d, _, _ in os.walk(voices, topdown=False):
        if d != voices and not os.listdir(d):
            os.rmdir(d)
    print('done')


if __name__ == '__main__':
    main()
