"""Sort the Vanguard ZERO audio export (all .ogg) into Music / Voices, in place.

  python -X utf8 -I organize_zero_audio.py ROOT            # dry run
  python -X utf8 -I organize_zero_audio.py ROOT --apply

Moves only; empty export folders (the missing sound effects) are removed.
Every move goes to ROOT/INDEX.csv; undo with organize_zero_textures.py ROOT --undo.
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from organize_zero_textures_2 import NAMES

MUSIC = {'bgm_w0': 'Music/Game (set 1)', 'bgm_w1': 'Music/Game (set 2)',
         'bgm_adv_main': 'Music/Story/Main 1', 'bgm_adv_main2': 'Music/Story/Main 2',
         'bgm_adv_main3': 'Music/Story/Main 3', 'bgm_adv_main11': 'Music/Story/Main 11',
         'bgm_adv_character': 'Music/Story/Character', 'bgm_adv_emotion': 'Music/Story/Emotion',
         'bgm_adv_fight': 'Music/Story/Fight'}
# set 1 is mostly hi* home lines, set 2 dm/sk/fv fight lines, set 3 em/sp/tt
VOICE_SET = {'1': '1 Home lines', '2': '2 Fight lines', '3': '3 Other lines'}
VOICE = re.compile(r'c(\d{3})_(\d{3})_(\d)$')
MYROOM = re.compile(r'myroom(\d{3})$')
SFX = {'card': 'Card', 'common': 'Common', 'elementalevent': 'Elemental event', 'fight': 'Fight',
       'fight_vfx': 'Fight effects', 'home': 'Home', 'myroom': 'My Room', 'result': 'Result',
       'seasonchange': 'Season change', 'seasonevent': 'Season event', 'shop': 'Shop', 'story': 'Story',
       'title': 'Title'}
WRAPPERS = {'acb', 'awb'}


def voice_folder(key):
    if key in NAMES:
        return f'Voices/{key} {NAMES[key]}'
    return f'Voices/Side characters/{key}' if key // 100 == 3 else f'Voices/Other unnamed/{key}'


def build(root):
    moves = []
    for top in sorted(os.listdir(root)):
        if not os.path.isdir(os.path.join(root, top)) or top in ('Music', 'Voices', 'Sound effects', 'Other'):
            continue
        m, room = VOICE.match(top), MYROOM.match(top)
        for d, _, fs in os.walk(os.path.join(root, top)):
            for f in fs:
                src = os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
                sub = '/'.join(p for p in src.split('/')[1:-1] if p not in WRAPPERS)  # drop acb/awb layers
                sub = sub + '/' if sub else ''
                if top in MUSIC:
                    dst = f'{MUSIC[top]}/{f}'
                elif m:
                    dst = f'{voice_folder(int(m.group(1)))}/Skin {m.group(2)}/{VOICE_SET[m.group(3)]}/{f}'
                elif room:
                    dst = f'{voice_folder(int(room.group(1)))}/My Room/{sub}{f}'
                elif top in SFX:
                    dst = f'Sound effects/{SFX[top]}/{sub}{f}'
                elif top.startswith('tutorial'):
                    dst = f'Sound effects/Tutorial/{top[8:]} {sub}{f}'.replace('/ ', '/')
                else:
                    dst = f'Other/{src}'
                moves.append((src, dst))
    return moves


def main():
    root, apply = sys.argv[1], '--apply' in sys.argv
    moves = build(root)
    dsts = [d.lower() for _, d in moves]
    assert len(set(dsts)) == len(dsts), 'name clash'
    tops = {}
    for _, d in moves:
        k = '/'.join(d.split('/')[:2])
        tops[k] = tops.get(k, 0) + 1
    for k in sorted(tops):
        print(f'{tops[k]:6}  {k}')
    print(f'{len(moves)} files to move')
    if not apply:
        return
    with open(os.path.join(root, 'INDEX.csv'), 'a', newline='', encoding='utf-8') as fh:
        log = csv.writer(fh)
        if fh.tell() == 0:
            log.writerow(['old', 'new'])
        for s, d in moves:
            src, dst = os.path.join(root, s), os.path.join(root, d)
            if os.path.exists(dst):
                sys.exit(f'STOP: {d} already exists')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.rename(src, dst)
            log.writerow([s, d])
    for d, _, _ in os.walk(root, topdown=False):
        if d != root and not os.listdir(d):
            os.rmdir(d)
    print('done')


if __name__ == '__main__':
    main()
