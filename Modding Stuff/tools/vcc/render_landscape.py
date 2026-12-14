"""English faces for the landscape (sideways) collab orders, which VCC cannot make.

The clean Japanese scan (350x509, stored sideways like the game's texture) is turned upright, the Japanese
text is removed (inpainted) from the flavor band, text boxes, name bar and labels, a frosted panel is drawn
where the text boxes were and the English name, type label, nation, race, flavor and ability text are drawn
with VCC's own fonts and icons. Output: the face sideways again at 4x (1400x2036), for patch_mod_faces.py.

python render_landscape.py MOD CODE SCAN.png OUT.png [--preview UPRIGHT.png]
"""
import argparse
import json
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
VCC = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'VanguardCardCreator', 'current')
FONTS = os.path.join(VCC, 'Fonts')
ASSETS = os.path.join(VCC, 'Assets')
K = 4                       # render scale (350-unit card -> 1400 px)
W, H = 509, 350             # upright card in 350 units
PANEL_X0, PANEL_X1, PANEL_BOTTOM = 34, 476, 291
PANEL_MIN_TOP = 150

ICON_FILES = {
    'AUTO': 'AUTO.png', 'CONT': 'CONT.png', 'ACT': 'ACT.png', 'RC': 'RC.png', 'VC': 'VC.png', 'GC': 'GC.png',
    'POWER': 'Power Icon.png', 'CRIT': 'Critical Icon.png', 'CRITICAL': 'Critical Icon.png',
    'SHIELD': 'Shield Icon.png', 'STAND': 'Stand Icon.png', 'REST': 'Rest Icon.png', '1/TURN': '1 per turn.png',
    'i:4': 'Trigger Heal mini icon.png', 'i:24': 'Trigger Over mini icon.png', 'i:20': 'Trigger Crit mini icon.png',
    'i:31': 'Regalis Piece Icon.png',
}
NATIONS = {1: 'Dragon Empire', 2: 'Dark States', 3: 'Brandt Gate', 4: 'Keter Sanctuary', 5: 'Stoicheia',
           6: 'Lyrical Monasterio'}
RACES = {68: "Frieren: Beyond Journey's End", 69: 'Plant'}
TYPE_LABEL = {4: ['NORMAL ORDER'], 8: ['SET ORDER', 'GRIMOIRE'], 31: ['SET ORDER'], 16: ['BLITZ ORDER']}

_icons = {}


def icon(name, height):
    """VCC's icon image scaled to `height` px (cached per size)."""
    key = (name, height)
    if key not in _icons:
        f = ICON_FILES.get(name)
        if f is None and re.match(r'(CB|SB|EB|CC|SC|EC):\d', name):
            kind, n = name.split(':')
            f = os.path.join('BlastCharge', f'{kind}{n}.png')
        im = Image.open(os.path.join(ASSETS, f)).convert('RGBA')
        im = im.crop(im.getbbox())
        im = im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)
        _icons[key] = im
    return _icons[key]


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), int(size))


def tokenize(text):
    """Game markup -> list of ('text', str) / ('icon', name) / ('cost',) segments."""
    text = text.replace('', '+').replace('', '-').replace('･', '•')
    text = re.sub(r'\{\{(\w+)\}\}', r'{\1}', text)                     # header zone {{VC}}
    out = []
    pos = 0
    for m in re.finditer(r'\{([^{}]+)\}', text):
        if m.start() > pos:
            out.append(('text', text[pos:m.start()]))
        name = m.group(1)
        if name == 'COST':
            out.append(('cost',))
        elif name in ICON_FILES or re.match(r'(CB|SB|EB|CC|SC|EC):\d+$', name):
            out.append(('icon', name))
        else:
            out.append(('text', name))
        pos = m.end()
    if pos < len(text):
        out.append(('text', text[pos:]))
    return out


class Layout:
    """Word-wrapped lines of text/icon pieces for one font size."""
    icon_scale = 1.0        # render_upright makes the icons bigger
    icon_gap = 0.08
    line_k = 1.22
    font_name = 'columbia-serial-bold.ttf'

    def __init__(self, paragraphs, size, width):
        self.size = size
        self.fnt = font(self.font_name, size)
        self.line_h = round(size * self.line_k)
        self.width = width
        self.lines = []            # list of (pieces, para_break_before)
        for pi, para in enumerate(paragraphs):
            self.add_paragraph(para, pi > 0)

    def piece_width(self, p):
        if p[0] == 'text':
            return self.fnt.getlength(p[1])
        if p[0] == 'cost':
            return self.cost_size()[0]
        return icon(p[1], self.icon_h(p[1])).width + self.size * self.icon_gap

    def icon_h(self, name):
        return round(self._icon_h(name) * self.icon_scale)

    def _icon_h(self, name):
        if name in ('AUTO', 'CONT', 'ACT'):
            return round(self.size * 0.92)
        if name.startswith(('CB', 'SB', 'EB', 'CC', 'SC', 'EC')) or name == '1/TURN':
            return round(self.size * 0.8)
        if name == 'i:31':
            return round(self.size * 0.55)
        return round(self.size * 0.95)

    def cost_size(self):
        f = font('columbia-serial-bold.ttf', self.size * 0.62)
        return (f.getlength('COST') + self.size * 0.4, round(self.size * 0.85))

    def add_paragraph(self, segs, brk):
        pieces = []                # words, whitespace and icons in order
        for sg in segs:
            if sg[0] == 'text':
                pieces += [('text', w) for w in re.findall(r'\S+|\s+', sg[1])]
            else:
                pieces.append(sg)
        groups, cur = [], []       # unbreakable runs: pieces with no whitespace between them
        for p in pieces:
            if p[0] == 'text' and p[1].isspace():
                if cur:
                    groups.append(cur)
                groups.append([p])
                cur = []
            else:
                cur.append(p)
        if cur:
            groups.append(cur)
        line, x = [], 0
        first = True
        for grp in groups:
            gw = sum(self.piece_width(p) for p in grp)
            if grp[0][0] == 'text' and grp[0][1].isspace():
                if line:
                    line += grp
                    x += gw
                continue
            if x + gw > self.width and line:
                while line and line[-1][0] == 'text' and line[-1][1].isspace():
                    line.pop()
                self.lines.append((line, brk and first))
                first = False
                line, x = [], 0
            line += grp
            x += gw
        if line:
            self.lines.append((line, brk and first))

    def height(self):
        h = 0
        for pieces, brk in self.lines:
            h += self.line_h + (round(self.line_h * 0.3) if brk else 0)
        return h

    def draw(self, img, x0, y0):
        d = ImageDraw.Draw(img)
        y = y0
        asc, desc = self.fnt.getmetrics()
        for pieces, brk in self.lines:
            if brk:
                y += round(self.line_h * 0.3)
            x = x0
            base = y + asc
            for p in pieces:
                if p[0] == 'text':
                    d.text((x, base), p[1], font=self.fnt, fill=(0, 0, 0), anchor='ls')
                    x += self.fnt.getlength(p[1])
                elif p[0] == 'cost':
                    cw, ch = self.cost_size()
                    top = base - asc * 0.78 - (ch - asc * 0.78) / 2
                    d.rounded_rectangle([x, top, x + cw, top + ch], radius=ch * 0.2, fill=(0, 0, 0))
                    f = font('columbia-serial-bold.ttf', self.size * 0.62)
                    d.text((x + cw / 2, top + ch / 2), 'COST', font=f, fill=(255, 255, 255), anchor='mm')
                    x += cw
                else:
                    im = icon(p[1], self.icon_h(p[1]))
                    top = round(base - asc * 0.74 - (im.height - asc * 0.74) / 2)
                    img.paste(im, (round(x), top), im)
                    x += im.width + self.size * self.icon_gap
            y += self.line_h


def text_mask(arr, dark=80, light=200):
    g = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY).astype(int)
    mx = cv2.dilate(g.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(int)
    return (g < dark) & (mx > light)


def white_text_mask(arr, light=215, dark=70):
    g = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY).astype(int)
    mn = cv2.erode(g.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(int)
    return (g > light) & (mn < dark)


def inpaint(big, mask_small, dilate=2, radius=5):
    """Inpaint `big` (4x) where the 350-unit mask is set."""
    m = cv2.dilate(mask_small.astype(np.uint8) * 255, np.ones((2 * dilate + 1,) * 2, np.uint8))
    m = cv2.resize(m, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_NEAREST)
    return cv2.inpaint(big, m, radius, cv2.INPAINT_TELEA)


def bbox(mask):
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return None
    return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)


def find_text_boxes(arr, exclude=None):
    """(x0, y0, x1, y1) around the Japanese text boxes: the biggest cluster of rows of dark glyphs that sit on
    a light (translucent white) box, clusters joined across gaps of up to 14 rows (the gap between boxes)."""
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    light = cv2.dilate((gray > 150).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    gl = text_mask(arr) & light
    gl[:5] = gl[PANEL_BOTTOM:] = False
    gl[:, :12] = gl[:, W - 12:] = False
    if exclude:
        gl[max(exclude[1] - 2, 0):exclude[3] + 2] = False
    rows = gl.sum(1) >= 4
    clusters, start, last = [], None, None
    for y in range(H):
        if rows[y]:
            start = y if start is None else start
            last = y
        elif start is not None and y - last > 14:
            clusters.append((start, last + 1))
            start = None
    if start is not None:
        clusters.append((start, last + 1))
    r0, r1 = max(clusters, key=lambda c: gl[c[0]:c[1]].sum())
    cols = np.nonzero(gl[r0:r1].any(0))[0]
    # the small grey header line "(set orders go to the order zone)" can sit in its own box just above
    soft = text_mask(arr, dark=110, light=190) & light
    soft[:, :cols.min()] = soft[:, cols.max() + 1:] = False
    if exclude:
        soft[max(exclude[1] - 2, 0):exclude[3] + 2] = False
    y = r0
    floor = exclude[3] + 6 if exclude and exclude[3] <= r0 else 5
    while y > floor and r0 - y < 22 and soft[max(y - 6, 0):y].sum(1).max() >= 6:
        y -= 1
    r0 = max(y, floor)
    x0, x1 = cols.min() - 8, cols.max() + 9
    if abs(x0 - PANEL_X0) <= 6 and abs(x1 - PANEL_X1) <= 6:
        x0, x1 = PANEL_X0, PANEL_X1
    return (max(x0, 8), max(r0 - 6, 5), min(x1, W - 6), min(r1 + 6, PANEL_BOTTOM))


def find_flavor_band(arr, gray):
    """(x0, y0, x1, y1) of the dark glass strip holding the white Japanese flavor text, or None.
    Candidates are groups of lines of white glyphs; the glass between the glyphs is dark for a band and light
    for a text box (whose white background also borders dark glyph strokes)."""
    wm = white_text_mask(arr)
    wm[:, :20] = wm[:, 490:] = False
    wm[PANEL_BOTTOM:] = False
    glyphs = cv2.dilate(((wm | text_mask(arr)) * 255).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    bg = np.where(glyphs, np.nan, gray.astype(float))
    counts = wm.sum(1)
    lines, start, last = [], None, None
    for y in range(12, PANEL_BOTTOM):
        if counts[y] >= 5:
            start = y if start is None else start
            last = y
        elif start is not None and y - last > 3:
            lines.append((start, last + 1))
            start = None
    if start is not None:
        lines.append((start, last + 1))
    lines = [l for l in lines if 5 <= l[1] - l[0] <= 24]
    bands, cur = [], None
    for l in lines:
        if cur and l[0] - cur[-1][1] <= 7:
            cur.append(l)
        else:
            cur = [l]
            bands.append(cur)
    best, score = None, 0
    for bnd in bands:
        y0, y1 = bnd[0][0], bnd[-1][1]
        cols = np.nonzero(wm[y0:y1].any(0))[0]
        if len(cols) < 40 or cols.max() - cols.min() < 60:
            continue
        x0, x1 = cols.min(), cols.max() + 1
        inside = np.nanmedian(bg[y0:y1, x0:x1])          # glass between the glyphs: dark for a band
        if not inside < 135:                              # (light boxes measured >= 149, bands <= 124)
            continue
        sc = wm[y0:y1, x0:x1].sum()
        if sc > score:
            best, score = (x0, y0, x1, y1), sc
    if best is None:
        return None, wm
    x0, y0, x1, y1 = best
    nt = np.where(cv2.dilate(wm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, np.nan, gray.astype(float))

    def colv(x):
        v = nt[y0:y1, x]
        v = v[~np.isnan(v)]
        return np.nanpercentile(v, 30) if len(v) else 255

    def rowv(y):
        v = nt[y, x0:x1]
        v = v[~np.isnan(v)]
        return np.nanpercentile(v, 30) if len(v) else 255
    ref = max(colv(x0), colv(x1 - 1))
    ex0, ex1 = x0, x1
    while ex0 > 8 and x0 - ex0 < 25 and colv(ex0 - 1) < ref + 25:
        ex0 -= 1
    while ex1 < W - 8 and ex1 - x1 < 25 and colv(ex1) < ref + 25:
        ex1 += 1
    ref = max(rowv(y0), rowv(y1 - 1))
    ey0, ey1 = y0, y1
    while ey0 > 8 and y0 - ey0 < 5 and rowv(ey0 - 1) < ref + 25:
        ey0 -= 1
    while ey1 < PANEL_BOTTOM - 1 and ey1 - y1 < 5 and rowv(ey1) < ref + 25:
        ey1 += 1
    return (ex0, ey0, ex1, ey1), wm


def frost(big, box, strength=0.80):
    """Frosted rounded panel over `box` (px): blurred art blended with white."""
    pil = Image.fromarray(big)
    blur = pil.filter(ImageFilter.GaussianBlur(5 * K))
    panel = Image.blend(blur, Image.new('RGB', pil.size, (255, 255, 255)), strength)
    mask = Image.new('L', pil.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=4 * K, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2 * K))
    return Image.composite(panel, pil, mask)


def render(card, scan, preview=None):
    up = scan.convert('RGB').rotate(90, expand=True)
    if up.size != (W, H):
        up = up.resize((W, H), Image.LANCZOS)
    small = np.asarray(up)
    big_img = up.resize((W * K, H * K), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))
    big = np.asarray(big_img).copy()
    en = card['text']['en']
    notes = []

    # --- frame boxes (350 units): the same frame on every collab order --------------------------------
    tag_box = (99, 298, 146, 310)
    name_box = (150, 297, 366, 311)
    r, g, b = small[..., 0].astype(int), small[..., 1].astype(int), small[..., 2].astype(int)
    gold = (r > 170) & (g > 130) & (b < 110) & (r - b > 90)
    gold_box = bbox(np.pad(gold[316:333, 200:310], ((316, H - 333), (200, W - 310))))
    if gold_box is None:
        raise RuntimeError('nation bar not found')
    gold_box = (gold_box[0] + 1, gold_box[1] + 1, gold_box[2] - 1, gold_box[3] - 1)
    race_box = (gold_box[0] + 1, gold_box[3] + 2, gold_box[2] - 1, min(gold_box[3] + 10, 341))

    # --- flavor band ---------------------------------------------------------------------------------------
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    band, wm = find_flavor_band(small, gray)
    boxes = find_text_boxes(small, band)
    if band:
        m = np.zeros(gray.shape, bool)
        bx0, by0, bx1, by1 = max(band[0] - 4, 0), max(band[1] - 2, 0), min(band[2] + 4, W), min(band[3] + 2, H)
        m[by0:by1, bx0:bx1] = gray[by0:by1, bx0:bx1] > 120
        big = inpaint(big, m, dilate=2, radius=4)
    else:
        notes.append('no flavor band found')

    # --- text panel: where the Japanese boxes were, grown up or down to fit the English ---------------
    paragraphs = [tokenize(a) for a in en['abilities'] if a.strip()]
    pad = 7 * K
    px0, py0, px1, py1 = boxes
    avail_w = (px1 - px0) * K - 2 * pad
    grow_up = py1 >= 270
    if grow_up:
        limit = (band[3] + 3) if band and band[3] <= py0 else PANEL_MIN_TOP
    else:
        limit = (band[1] - 3) if band and band[1] >= py1 else PANEL_BOTTOM
    size = 46
    while True:
        lay = Layout(paragraphs, size, avail_w)
        need = lay.height() + 2 * pad
        if grow_up:
            top = min(py0, PANEL_BOTTOM - need // K)
            ok = top >= min(limit, py0)
            panel = (px0, top, px1, PANEL_BOTTOM)
        else:
            bottom = max(py1, py0 + need // K + 1)
            ok = bottom <= max(limit, py1)
            panel = (px0, py0, px1, bottom)
        if ok or size <= 30:
            break
        size -= 1
    if size < 40:
        notes.append('effect font %d' % size)
    panel_top = panel[1]
    tm = text_mask(small, dark=110, light=190)
    pm = np.zeros_like(tm)
    pm[panel[1]:panel[3], panel[0]:panel[2]] = True
    big = inpaint(big, tm & pm, dilate=2, radius=5)
    img = frost(big, [panel[0] * K, panel[1] * K, panel[2] * K, panel[3] * K])
    lay.draw(img, panel[0] * K + pad, panel[1] * K + pad)

    # --- name bar, type tag, nation, race ------------------------------------------------------------------
    big = np.asarray(img).copy()
    for box in (tag_box, name_box, gold_box, race_box):
        x0, y0, x1, y1 = [v * K for v in box]
        edge = np.median(big[y0:y1, x0:x0 + 2 * K], axis=1, keepdims=True)
        big[y0:y1, x0:x1] = edge.astype(np.uint8)
    img = Image.fromarray(big)
    d = ImageDraw.Draw(img)

    def fit(text, fname, max_w, start, min_size=12):
        s = start
        while s > min_size and font(fname, s).getlength(text) > max_w:
            s -= 1
        return font(fname, s)

    # name: heavy italic, centred in the white bar (the small badge sits at its right end)
    nx0, ny0, nx1, ny1 = [v * K for v in name_box]
    nx1 -= 20 * K
    nf = fit(en['name'], 'impact.ttf', nx1 - nx0 - 8 * K, round((ny1 - ny0) * 0.78), 20)
    tw = nf.getlength(en['name'])
    layer = Image.new('RGBA', (int(tw) + 60, ny1 - ny0 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((30, (ny1 - ny0 + 20) / 2), en['name'], font=nf, fill=(10, 10, 10), anchor='lm')
    sh = 0.22
    layer = layer.transform(layer.size, Image.AFFINE, (1, sh, -sh * layer.height / 2, 0, 1, 0), Image.BICUBIC)
    img.paste(layer, (round((nx0 + nx1) / 2 - tw / 2 - 30), ny0 - 10), layer)
    # type tag
    lines = TYPE_LABEL.get(card['card_type_id'], ['ORDER'])
    tx0, ty0, tx1, ty1 = [v * K for v in tag_box]
    th = (ty1 - ty0) / len(lines)
    tag_fill = (255, 255, 255) if np.asarray(img)[ty0:ty1, tx0:tx1].mean() < 150 else (25, 25, 35)
    for i, line in enumerate(lines):
        f = fit(line, 'BodrumSoft-15Medium.ttf', tx1 - tx0 - 6 * K, round(th * 0.8), 10)
        d.text(((tx0 + tx1) / 2, ty0 + th * (i + 0.5)), line, font=f, fill=tag_fill, anchor='mm')
    # nation + race
    gx0, gy0, gx1, gy1 = [v * K for v in gold_box]
    f = fit(NATIONS.get(card['nation_id'], ''), 'BodrumSoft-15Medium.ttf', gx1 - gx0 - 8 * K, round((gy1 - gy0) * 0.8), 10)
    d.text(((gx0 + gx1) / 2, (gy0 + gy1) / 2), NATIONS.get(card['nation_id'], ''), font=f, fill=(20, 20, 20), anchor='mm')
    rx0, ry0, rx1, ry1 = [v * K for v in race_box]
    race = RACES.get(card['race_id'], '')
    f = fit(race, 'Columbia-Serial-Regular.ttf', rx1 - rx0 - 6 * K, round((ry1 - ry0) * 0.72), 8)
    d.text(((rx0 + rx1) / 2, (ry0 + ry1) / 2 - K * 0.5), race, font=f, fill=(255, 255, 255), anchor='mm')

    # --- flavor text ----------------------------------------------------------------------------------------
    if band:
        flines = [s.strip() for s in en.get('flavor', '').split('\n') if s.strip()]
        if flines:
            bx0, by0, bx1, by1 = [v * K for v in band]
            fs = 30
            ff = font('Columbia-Serial-Regular.ttf', fs)
            lh = round(fs * 1.15)
            while fs > 18 and (max(ff.getlength(s) for s in flines) > (W - 40) * K or lh * len(flines) > (by1 - by0) + 10 * K):
                fs -= 1
                ff = font('Columbia-Serial-Regular.ttf', fs)
                lh = round(fs * 1.15)
            tw = max(ff.getlength(s) for s in flines)
            th = lh * len(flines)
            cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
            need = [cx - tw / 2 - 6 * K, cy - th / 2 - 2 * K, cx + tw / 2 + 6 * K, cy + th / 2 + 2 * K]
            if need[0] < bx0 or need[2] > bx1 or need[1] < by0 or need[3] > by1:
                # the English is wider or taller than the Japanese band: widen the band with a dark glass
                ext = Image.new('RGBA', img.size, (0, 0, 0, 0))
                ImageDraw.Draw(ext).rounded_rectangle(
                    [min(need[0], bx0), min(need[1], by0), max(need[2], bx1), max(need[3], by1)], radius=3 * K, fill=(0, 0, 0, 135))
                old = Image.new('L', img.size, 0)
                ImageDraw.Draw(old).rectangle([bx0, by0, bx1, by1], fill=255)
                ext.putalpha(Image.fromarray(np.minimum(np.asarray(ext.getchannel('A')), 255 - np.asarray(old)).astype('uint8')))
                img = Image.alpha_composite(img.convert('RGBA'), ext).convert('RGB')
                d = ImageDraw.Draw(img)
                notes.append('flavor band widened')
            for i, s in enumerate(flines):
                y = cy - th / 2 + lh * (i + 0.5)
                d.text((cx + 1.5, y + 1.5), s, font=ff, fill=(0, 0, 0), anchor='mm')
                d.text((cx, y), s, font=ff, fill=(255, 255, 255), anchor='mm')
    if preview:
        img.save(preview)
    return img.rotate(-90, expand=True), notes, {'band': band, 'boxes': boxes, 'panel': panel}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mod')
    ap.add_argument('code')
    ap.add_argument('scan')
    ap.add_argument('out')
    ap.add_argument('--preview')
    a = ap.parse_args()
    cards = json.load(open(os.path.join(ROOT, 'Modding Stuff', 'source', 'mods', a.mod, 'data', 'cards.json'), encoding='utf-8-sig'))
    card = next(c for c in cards if c['card_number'] == a.code)
    out, notes, info = render(card, Image.open(a.scan), a.preview)
    out.save(a.out)
    print(a.code, info, '; '.join(notes))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
