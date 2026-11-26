"""Render the English faces of a make_vcc_cards.py folder without opening VCC.

Each card is rendered by VCC's own code (vccexport, run from the VCC app folder) twice, over black and over
white art; compose_vcc.py then puts the untouched card art (<card>_raw.png) behind VCC's layers, with the
Japanese text blurred away exactly where VCC's see-through text box or gaps would show it. Writes <card>_en.png.

python render_vcc.py <vcc app dir> <cards folder>
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from compose_vcc import compose  # noqa: E402


def main(vcc_dir, folder):
    report = {r['code'].replace('/', '_'): r for r in json.load(open(os.path.join(folder, 'report.json'), encoding='utf-8'))}
    cards = sorted(f[:-7] for f in os.listdir(folder) if f.endswith('.vccard') and os.path.exists(os.path.join(folder, f[:-7] + '_raw.png')))
    tmp = tempfile.mkdtemp(prefix='vcc_render_')
    try:
        for colour in ('black', 'white'):
            Image.new('RGB', (1401, 2042), colour).save(os.path.join(tmp, colour + '.png'))
            os.makedirs(os.path.join(tmp, colour + '_cards'))
            for n in cards:
                v = json.load(open(os.path.join(folder, n + '.vccard'), encoding='utf-8-sig'))
                v['CardArtPath'] = os.path.join(tmp, colour + '.png')
                json.dump(v, open(os.path.join(tmp, colour + '_cards', n + '.vccard'), 'w', encoding='utf-8'))
            r = subprocess.run(['dotnet', 'vccexport.dll', os.path.join(tmp, colour + '_cards'), os.path.join(tmp, colour)],
                               cwd=vcc_dir, capture_output=True, text=True)
            fails = [line for line in r.stdout.splitlines() if line.startswith('FAIL')]
            if fails:
                print('\n'.join(fails))
        for n in cards:
            b, w = (os.path.join(tmp, c, n + '_en.png') for c in ('black', 'white'))
            if not (os.path.exists(b) and os.path.exists(w)):
                print('skipped', n)
                continue
            top = int(report.get(n, {}).get('text_top', 0) * 2042 / 510)
            energy = 'energy' in ' '.join(report.get(n, {}).get('notes', []))
            compose(Image.open(b), Image.open(w), Image.open(os.path.join(folder, n + '_raw.png')), top, not energy).save(
                os.path.join(folder, n + '_en.png'))
            print('ok', n)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
