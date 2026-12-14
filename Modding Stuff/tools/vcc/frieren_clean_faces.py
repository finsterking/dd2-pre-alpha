"""Build the install manifest for the clean Frieren collab scans (DZ-BT11 EX/EXS, 2026-11-03).

Portrait cards: EN face = VCC render in output/faces/frieren_clean/portrait (make_vcc_cards.py + render_vcc.py with the
scans as art), JP face + illustration = the scan. Landscape orders: EN face = render_landscape.py, JP face = the
scan (sideways, as the game stores it), illustration = the upright art away from the text boxes and flavor band.

python frieren_clean_faces.py   -> output/faces/frieren_clean/landscape/*.png + output/faces/frieren_clean/faces_install.json
then: python patch_mod_faces.py dzbt11 output/faces/frieren_clean/faces_install.json
"""
import json
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import render_landscape as rl  # noqa: E402

OUT = os.path.join(rl.ROOT, 'Modding Stuff', 'output', 'faces', 'frieren_clean')


def main():
    cards = {c['card_number']: c for c in json.load(open(os.path.join(rl.ROOT, 'Modding Stuff', 'source', 'mods', 'dzbt11', 'data', 'cards.json'), encoding='utf-8-sig'))}
    os.makedirs(os.path.join(OUT, 'landscape'), exist_ok=True)
    faces = {}
    for f in sorted(os.listdir(os.path.join(OUT, 'scans'))):
        code = f[:-4].replace('_', '/', 1)
        card = cards[code]
        scan = os.path.join(OUT, 'scans', f)
        if card['card_type_id'] in (4, 8, 31):
            face, notes, info = rl.render(card, Image.open(scan))
            en = os.path.join('landscape', f[:-4] + '_en.png')
            face.save(os.path.join(OUT, en))
            upright = os.path.join('landscape', f[:-4] + '_upright.png')
            Image.open(scan).convert('RGB').rotate(90, expand=True).save(os.path.join(OUT, upright))
            # the tallest stretch of art free of the text panel and the flavor band
            blocked = [info['panel'][1:4:2]] + ([info['band'][1:4:2]] if info['band'] else [])
            edges = sorted({0, 291} | {y for b in blocked for y in b})
            best = (0, 0)
            for a, b in zip(edges, edges[1:]):
                if not any(b0 < b and b1 > a for b0, b1 in blocked) and b - a > best[1] - best[0]:
                    best = (a, b)
            y0, y1 = max(best[0] + 3, 0), min(best[1] - 3, 291)
            faces[code] = {'en': en, 'jp': os.path.join('scans', f), 'illust': upright, 'illust_crop': [y0, y1]}
            print(code, 'landscape', info['panel'], info['band'], 'illust rows', (y0, y1), '; '.join(notes))
        else:
            faces[code] = {'en': os.path.join('portrait', f[:-4] + '_en.png'), 'jp': os.path.join('scans', f)}
            print(code, 'portrait')
    json.dump(faces, open(os.path.join(OUT, 'faces_install.json'), 'w', encoding='utf-8'), indent=1)
    print(len(faces), 'cards in faces_install.json')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
