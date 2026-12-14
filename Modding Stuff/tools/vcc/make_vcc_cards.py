"""Make VanguardCardCreator (.vccard) files for promos whose EN face is still the JP card.

For each card: take the JP art from sets/pr/cards, patch SAMPLE stamps from the
unstamped printing, cover the JP effect text with a frosted panel, scale to VCC's
1401x2042, convert the game's EN text markup to VCC keywords and write the .vccard
through VCC's own save code (vccsave). The faces are exported by hand in VCC.

usage: python make_vcc_cards.py <vcc app dir> <list.json> <out dir>               (D-PR promos)
       python make_vcc_cards.py --mod MOD PATTERN <out dir> RARITY <vcc app dir>  (cards of a built mod)
"""
import json
import os
import re
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SPECS = os.path.join(ROOT, 'Modding Stuff', 'sets', 'pr', 'cards')
MOD = os.path.join(ROOT, 'Modding Stuff', 'output', 'test_mods', 'pr')
VCCSAVE = os.path.join(os.path.dirname(__file__), 'bin', 'vccsave.dll')

NATION = {0: 'NoNation', 1: 'DragonEmpire', 2: 'DarkStates', 3: 'BrandtGate',
          4: 'KeterSanctuary', 5: 'Stoicheia', 6: 'LyricalMonasterio',
          # vintage nations (FC02 promos, 2026-11-08): the D-series frame of the nation that took their place
          11: 'KeterSanctuary', 12: 'BrandtGate', 13: 'DarkStates', 14: 'LyricalMonasterio', 15: 'Stoicheia'}
CARD_TYPE = {1: 'NormalUnit', 2: 'TriggerUnit', 3: 'Token', 4: 'NormalOrder', 8: 'SetOrder', 16: 'SetOrder',
             29: 'Energy', 31: 'SetOrder'}
SIDEWAYS_TYPES = (4, 8, 31)    # landscape collab orders (DZ-BT11 Frieren), stored sideways in --mod mode
TRIGGER = {0: 'None', 1: 'Critical', 2: 'Draw', 3: 'Front', 4: 'Heal'}
RACE = {0: '', 2: 'Abyss Dragon', 9: 'Angel', 31: 'Thunder Dragon', 41: 'Dinodragon',
        57: 'Human', 92: 'Wind Dragon', 68: "Frieren: Beyond Journey's End", 69: 'Plant'}
_RACES_EN = os.path.join(ROOT, 'Modding Stuff', 'sets', 'fc02', '_data', 'races_en.json')
if os.path.exists(_RACES_EN):                      # the game's race ids by English name (vintage races)
    for _name, _rid in json.load(open(_RACES_EN, encoding='utf-8')).items():
        RACE.setdefault(_rid, _name)
# stamped printing -> unstamped printing with the same illustration
STAMP_SOURCE = {'1109': '1108', '1111': '1110', '1113': '1112',
                '1115': '1114', '1117': '1116', '1119': '1118'}
NAME_BAR_Y = 437    # top of the name bar on a 350x510 D-series face
ORDER_NAME_BAR_Y = 453
PANEL_MIN_Y = 250

ICONS = {'AUTO': 'AUTO', 'ACT': 'ACT', 'CONT': 'CONT', 'COST': 'COST', '1/TURN': '1/Turn',
         '1/FIGHT': '1/Fight', 'POWER': '[Power]', 'CRITICAL': '[Critical]',
         'SHIELD': '[Shield]', 'REST': '[Rest]', 'STAND': '[Stand]', 'RC': 'RC', 'VC': 'VC',
         'GC': 'GC'}
BADGES = {31: 'Regalis Piece', 30: '[Stride]', 34: 'Divine Skill', 28: 'Revoldress',
          50: 'D-legion', 4: 'Heal Trigger', 20: 'Critical Trigger', 21: 'Critical Trigger',
          22: 'Critical Trigger', 24: 'Over Trigger', 8: 'EB', 12: '[Critical]',
          55: '[Legion 20000]', 56: '[Legion 21000]', 57: '[Legion 22000]', 58: '[Legion 23000]', 59: '[Legion 26000]', 60: '[G Guardian]', 54: '[Arma Arms]'}


def convert_text(s, unknown):
    s = s.replace('', '+').replace('', '-').replace('･', '•')
    s = re.sub('(.)', lambda m: 'Generation Break %d' % ord(m.group(1)), s)
    s = re.sub('(.)', lambda m: '(%d)' % ord(m.group(1)), s)
    s = re.sub('[①-⑨]', lambda m: '(%d)' % (ord(m.group(0)) - 0x245F), s)
    s = re.sub(r'\{(CB|SB|CC|SC|EB|EC):(\d+)\}', r'\1(\2)', s)

    def badge(m):
        n = int(m.group(1))
        if n not in BADGES:
            unknown.add('{i:%d}' % n)
        return BADGES.get(n, '')
    s = re.sub(r'\{i:(\d+)\}', badge, s)
    s = re.sub(r'(Heal|Critical|Over) Trigger triggers', r'\1 Trigger units', s)

    def token(m):
        inner = m.group(1)
        if inner.upper() in ICONS:
            return ICONS[inner.upper()]
        if inner.startswith('{') and inner.endswith('}'):          # header zone {{RC}}
            return token(re.match(r'\{(.*)\}', inner))
        inner = re.sub(r'\{(\w+)\}', lambda x: ICONS.get(x.group(1).upper(), x.group(1)), inner)
        return '(' + inner + ')'                                  # {Order Zone}, {Drop}
    s = re.sub(r'\{\{(\w+)\}/\{(\w+)\}\}', r'{\1}/{\2}', s)           # {{VC}/{RC}}
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'\{((?:[^{}]|\{[^{}]*\})*)\}', token, s)
    s = re.sub(r'(AUTO|ACT|CONT)(?=[A-Z(\[1])', r'\1 ', s)
    s = re.sub(r'\s*:\s*', ': ', s)
    s = s.replace('COST[', 'COST [')
    s = re.sub(r'(\[(?:Power|Shield|Critical)\])(\d)', r'\1+\2', s)
    return re.sub(r'[ \t]{2,}', ' ', s)


def illust_name(credit):
    m = re.search(r'illust[:：]\s*(.+)$', credit or '')
    return (m.group(1) if m else credit or '').strip()


def text_top(img, bottom):
    g = np.asarray(img.convert('L')).astype(int)
    mx = np.asarray(img.convert('L').filter(ImageFilter.MaxFilter(3))).astype(int)
    score = ((g < 70) & (mx > 225))[:, 14:336].sum(1)
    top, gap = bottom, 0
    for y in range(bottom, 200, -1):
        if score[y] >= 4:
            top, gap = y, 0
        else:
            gap += 1
            if gap > 22:
                break
    return max(top, PANEL_MIN_Y)


def patch_stamp(stamped, clean):
    d = np.asarray(ImageChops.difference(stamped, clean)).sum(2) > 30
    box = np.zeros_like(d)
    box[60:380, 30:340] = True
    box[262:380, 10:30] = True
    box[:70, 270:] = False                                        # trigger icon differs between printings
    m = Image.fromarray(((d & box) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))
    m = m.filter(ImageFilter.GaussianBlur(2))
    mm = np.asarray(m).copy()
    mm[:262, :30] = 0
    mm[:, :8] = 0
    return Image.composite(clean, stamped, Image.fromarray(mm))


def frost(img, top, bottom, left=8, right=342, fade=18):
    """Frosted panel over [left,right] x [top,bottom] (350x510 units); the top edge fades in over `fade`."""
    k = img.width / 350
    box = [int(v * k) for v in (left, top - 4, right, bottom)]
    blur = img.filter(ImageFilter.GaussianBlur(int(6 * k)))
    fr = Image.blend(blur, Image.new('RGB', img.size, 'white'), 0.78)
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=int(4 * k), fill=255)
    mask = np.asarray(mask.filter(ImageFilter.GaussianBlur(int(1.5 * k)))).astype(float)
    if fade:
        f0, f1 = int((top - 4 - fade) * k), int((top - 4) * k)
        ramp = np.clip((np.arange(img.height) - f0) / max(f1 - f0, 1), 0, 1)[:, None]
        x0, x1 = box[0], box[2]
        mask[f0:f1, x0:x1] = np.maximum(mask[f0:f1, x0:x1], 255 * ramp[f0:f1] ** 1.5)
    return Image.composite(fr, img, Image.fromarray(mask.astype('uint8')))


def text_boxes(img):
    """Bounding boxes (350-scale) of clusters of printed text anywhere on the card (for landscape cards)."""
    g = np.asarray(img.convert('L')).astype(int)
    mx = np.asarray(img.convert('L').filter(ImageFilter.MaxFilter(3))).astype(int)
    hit = Image.fromarray((((g < 70) & (mx > 225)) * 255).astype('uint8'))
    blob = np.asarray(hit.filter(ImageFilter.MaxFilter(13))) > 0
    boxes, seen = [], np.zeros_like(blob)
    ys, xs = np.nonzero(blob)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < blob.shape[0] and 0 <= xx < blob.shape[1] and blob[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        if len(pts) > 1500:
            py, px = zip(*pts)
            boxes.append((min(px), min(py), max(px), max(py)))
    return boxes


def text_bands(img, bottom, gap=12):
    """(top, bottom) row ranges above `bottom` that hold printed text, across the whole width."""
    g = np.asarray(img.convert('L')).astype(int)
    mx = np.asarray(img.convert('L').filter(ImageFilter.MaxFilter(3))).astype(int)
    rows = ((g < 70) & (mx > 225))[:bottom].sum(1) >= 3
    bands, start, last = [], None, None
    for y, on in enumerate(rows):
        if on:
            if start is None:
                start = y
            last = y
        elif start is not None and y - last > gap:
            bands.append((start, last))
            start = None
    if start is not None:
        bands.append((start, last))
    return [b for b in bands if b[1] - b[0] >= 6]


def erase_text(img, top, bottom):
    """Erase the printed JP text (glyphs, icons, cost boxes) inside the card's own light text box between rows
    top..bottom by inpainting from the box around it; the art outside the box is left alone."""
    import cv2
    a = np.asarray(img.convert('RGB'))
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    light = (hsv[..., 2] > 185) & (hsv[..., 1] < 60)
    zone = np.zeros(light.shape, bool)
    zone[max(top - 6, 0):bottom, :] = True
    # the text box = where light background dominates (closing bridges the glyphs)
    box = cv2.morphologyEx((light & zone).astype('uint8') * 255, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    box = cv2.morphologyEx(box.astype('uint8') * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    box = cv2.dilate(box.astype('uint8'), np.ones((3, 3), np.uint8)) > 0
    mask = box & ~light
    mask = cv2.dilate(mask.astype('uint8') * 255, np.ones((3, 3), np.uint8))
    out = cv2.inpaint(a, mask, 3, cv2.INPAINT_TELEA)
    return Image.fromarray(out)


def erase_column(img, box=(4, 8, 176, 298)):
    """Energy crests: inpaint the JP name bar + ability column (everything that stands out from the
    background around it) inside `box`; for crests whose column lies on a plain background."""
    import cv2
    a = np.asarray(img.convert('RGB'))
    x0, y0, x1, y1 = box
    reg = a[y0:y1, x0:x1]
    diff = np.abs(reg.astype(int) - cv2.medianBlur(reg, 31).astype(int)).max(2)
    m = np.zeros(a.shape[:2], np.uint8)
    m[y0:y1, x0:x1] = (diff > 38).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    return Image.fromarray(cv2.inpaint(a, m, 6, cv2.INPAINT_TELEA))


def upscale(img):
    """350x510 -> VCC's 1401x2042, sharpened so the art does not look smeared."""
    big = img.resize((1401, 2042), Image.LANCZOS)
    return big.filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))


def text_mask(img, dark=80, light=200):
    """Pixels of printed text: dark glyph strokes next to a light outline or text box."""
    g = np.asarray(img.convert('L')).astype(int)
    mx = np.asarray(img.convert('L').filter(ImageFilter.MaxFilter(3))).astype(int)
    return (g < dark) & (mx > light)


def landscape_to_portrait(face):
    """A sideways-stored landscape card -> a portrait card: the upright art (name bar cut off) is cropped to the
    portrait window with the least Japanese text in its upper part, scaled up, and the text left in it is frosted
    (the lower part goes under VCC's text box)."""
    up = face.rotate(90, expand=True).resize((510, 350), Image.LANCZOS).crop((0, 0, 510, 292))
    w = round(292 * 350 / 510)
    hits = text_mask(up)[:, :].astype(int)
    upper = hits[:int(292 * 0.62)]
    best = min(range(0, 510 - w + 1, 4), key=lambda x: upper[:, x:x + w].sum())
    card = up.crop((best, 0, best + w, 292)).resize((350, 510), Image.LANCZOS)
    rows = text_mask(card).sum(1) >= 3
    bands, start, last = [], None, None
    for y, on in enumerate(rows):
        if on:
            start = y if start is None else start
            last = y
        elif start is not None and y - last > 14:
            bands.append((start, last))
            start = None
    if start is not None:
        bands.append((start, last))
    panel_top = NAME_BAR_Y - 110
    for y0, y1 in bands:
        if y1 - y0 < 5:
            continue
        if y1 >= panel_top:
            panel_top = min(panel_top, y0)
        else:
            card = frost(card, y0 - 3, y1 + 5, left=0, right=350, fade=0)
    panel_top = max(panel_top, PANEL_MIN_Y)
    # bits of text cut by the window edge are too narrow for a band: frost each cluster on its own
    blob = Image.fromarray((text_mask(card)[:panel_top] * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9))
    a = np.asarray(blob) > 0
    seen = np.zeros_like(a)
    for y0, x0 in zip(*np.nonzero(a)):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1] and a[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        if len(pts) > 120:
            py, px = zip(*pts)
            card = frost(card, min(py) - 2, max(py) + 4, left=max(min(px) - 4, 0), right=min(max(px) + 4, 350), fade=0)
    return frost(card, panel_top, NAME_BAR_Y)


def write_card(code, c, art, rows, out_dir, vcc_dir, notes, report, rarity='PR'):
    en = c['text']['en']
    unknown = set()
    art = upscale(art.convert('RGB').resize((350, 510), Image.LANCZOS) if art.size != (350, 510) else art.convert('RGB'))
    base = os.path.join(out_dir, code.replace('/', '_'))
    art.save(base + '_art.png')
    trig = struct.unpack_from('<H', rows[c['card_id']], 0x42)[0]
    ctype = CARD_TYPE[c['card_type_id']]
    unit = ctype in ('NormalUnit', 'TriggerUnit', 'Token')
    g = c['grade']
    effect = '\n'.join(convert_text(a, unknown) for a in en.get('abilities', []) if a.strip())
    if c['race_id'] not in RACE:
        notes.append('race %d unknown, left blank' % c['race_id'])
    values = {
        'Nation': NATION[c['nation_id']], 'CardType': ctype, 'Grade': 'Grade%d' % g,
        'TriggerType': TRIGGER.get(trig, 'None'), 'Rarity': rarity,
        'CriticalValue': 'One' if unit else 'Zero',
        'CardSkill': ('Boost' if g <= 1 else 'Intercept' if g == 2 else 'TwinDrive'),
        'AdditionalSkill': 'PersonaRide' if c.get('persona_ride') else 'None',
        'CardName': en['name'], 'RaceText': RACE.get(c['race_id'], ''), 'SetCode': code,
        'Illust': illust_name(en.get('illustrator')),
        'Power': str(c['power']) if unit else '', 'Shield': str(c['shield']) if c['shield'] else '',
        'CardEffect': effect, 'FlavorText': re.sub(r'\s+', ' ', en.get('flavor', '')).strip(),
        'IsFanmadeWatermark': 'False', 'CardArtPath': os.path.abspath(base + '_art.png'),
    }
    json.dump(values, open(base + '.values.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    r = subprocess.run(['dotnet', VCCSAVE, vcc_dir, base + '.values.json', base + '.vccard'],
                       capture_output=True, text=True)
    if r.returncode:
        notes.append('SAVE FAILED: ' + r.stderr.strip()[-300:])
    if unknown:
        notes.append('unknown markup: ' + ' '.join(sorted(unknown)))
    report.append({'code': code, 'name': en['name'], 'type': ctype, 'notes': notes})
    print(code, ctype, '; '.join(notes))


def save_raw(out_dir, code, raw, top, report):
    """The untouched card art + JP text top, for render_vcc.py (which composes the final face itself)."""
    raw.save(os.path.join(out_dir, code.replace('/', '_') + '_raw.png'))
    report[-1]['text_top'] = top


def load_mod(mod):
    d = os.path.join(ROOT, 'Modding Stuff', 'output', 'test_mods', mod)
    cards = json.load(open(os.path.join(d, 'data', 'cards.json'), encoding='utf-8'))
    cards = {c['card_number']: c for c in (cards.values() if isinstance(cards, dict) else cards)}
    raw = open(os.path.join(d, 'compiled', 'card_rows.bin'), 'rb').read()
    rows = {struct.unpack_from('<I', raw, i)[0]: raw[i:i + 172] for i in range(0, len(raw), 172)}
    return cards, rows


def main(vcc_dir, list_path, out_dir):
    """The D-PR promos (art from sets/pr/cards, stamps patched from the first printing)."""
    specs = {}
    for f in os.listdir(SPECS):
        if f.endswith('.json'):
            d = json.load(open(os.path.join(SPECS, f), encoding='utf-8'))
            specs[d['code']] = d
    cards, rows = load_mod('pr')
    codes = [r['num'].replace('_', '/', 1) for r in json.load(open(list_path, encoding='utf-8'))]
    os.makedirs(out_dir, exist_ok=True)
    report = []
    for code in codes:
        if not code.startswith('D-PR/'):
            continue
        num = code.split('/')[1]
        spec, c = specs[code], cards[code]
        notes = []
        art = Image.open(os.path.join(SPECS, spec['art'])).convert('RGB')
        if num in STAMP_SOURCE:
            src = specs['D-PR/' + STAMP_SOURCE[num]]
            art = patch_stamp(art, Image.open(os.path.join(SPECS, src['art'])).convert('RGB'))
            notes.append('SAMPLE patched from D-PR/' + STAMP_SOURCE[num])
        elif num in ('1385', '1420', '1421'):
            notes.append('SAMPLE stamp left: no clean printing')
        art = art.resize((350, 510), Image.LANCZOS) if art.size != (350, 510) else art
        raw, top = art, 0
        if c['card_type_id'] != 29:
            bottom = ORDER_NAME_BAR_Y if c['card_type_id'] in (4, 16) else NAME_BAR_Y
            top = text_top(art, bottom)
            art = frost(art, top, bottom)
        else:   # sideways JP crest: card number, name and ability column at the top left
            art = raw = erase_column(art) if num != '1246' else frost(art, 12, 294, left=4, right=172, fade=0)
            top = 330           # only VCC's text box: the art above it has no JP text left after the frost
            notes.append('energy crest: JP column frosted, check layout')
        write_card(code, c, art, rows, out_dir, vcc_dir, notes, report)
        save_raw(out_dir, code, raw, top, report)
    json.dump(report, open(os.path.join(out_dir, 'report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


def main_mod(vcc_dir, mod, pattern, out_dir, rarity, art_dir=None):
    """Cards of a built mod whose EN face is still Japanese; the art is that face, read from the mod, or a
    clean scan <SET>_<NUM>.png in art_dir (350x509 or 350x510) when one is there."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'donor_modtool'))
    import lpkg
    import modtool
    d = os.path.join(ROOT, 'Modding Stuff', 'output', 'test_mods', mod)
    arc = lpkg.Archive(d, os.path.join(d, 'assets.lpkg'))
    arc.pack_path = lambda n: os.path.join(d, f'assets.lpkg.{n}')
    cards, rows = load_mod(mod)
    os.makedirs(out_dir, exist_ok=True)
    report = []
    for code, c in cards.items():
        if not re.search(pattern, code):
            continue
        st, num = code.split('/')
        scan = os.path.join(art_dir or '', f'{st}_{num}.png')
        if art_dir and os.path.exists(scan):
            face = Image.open(scan).convert('RGB').resize((350, 510), Image.LANCZOS)
            notes = ['clean scan']
        else:
            face = modtool.decode(arc.read(arc.by_path(f'language/en/ui/card/{st}/512/{st}_{num}.tpc')))
            face = face.crop((0, 0, 350, 509)).convert('RGB').resize((350, 510), Image.LANCZOS)
            notes = ['SAMPLE stamp left: no clean printing']
        if c['card_type_id'] in SIDEWAYS_TYPES:
            art = landscape_to_portrait(face)
            notes.append('landscape card made portrait, check layout')
        else:
            bottom = ORDER_NAME_BAR_Y if c['card_type_id'] in (4, 16) else NAME_BAR_Y
            tops = [b[0] for b in text_bands(face, bottom) if b[1] > 330 and b[0] >= PANEL_MIN_Y]
            top = min([text_top(face, bottom)] + tops)
            art = frost(face, top, bottom)
        write_card(code, c, art, rows, out_dir, vcc_dir, notes, report, rarity)
        if c['card_type_id'] not in SIDEWAYS_TYPES:
            save_raw(out_dir, code, face, top, report)
    json.dump(report, open(os.path.join(out_dir, 'report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1] == '--mod':      # --mod MOD PATTERN OUT_DIR RARITY VCC_DIR [ART_DIR]
        main_mod(sys.argv[6], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[7] if len(sys.argv) > 7 else None)
    else:
        main(*sys.argv[1:4])
