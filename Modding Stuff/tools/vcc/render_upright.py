"""English faces for upright V-series cards (the vintage promos / sets) from a clean Japanese scan.

Same method as render_landscape.py (its helpers are reused): the Japanese text is inpainted away (flavor band, text box,
name bar, type tag, clan, race, illustrator, card number), a frosted panel is drawn where the text box was, and the English
name, type, clan, race, flavor, ability text and illustrator line are drawn with VCC's fonts and icons. The art, grade,
power, critical and frame are the scan's own. Output 1400x2040 (4x the game's 350x510 face).

python render_upright.py SCAN.png OUT.png --code PR/0140 --text-json texts.json [--preview]
texts.json: {"PR/0140": {"name", "txt" (DingDongDB markup), "clan", "race", "type", "ill", "flavor"}}
"""
import argparse
import json
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_landscape as rl                      # noqa: E402

K = rl.K
_TD14 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sets', 'td14', 'icons')
for _v in (20000, 21000, 22000, 23000, 26000):
    rl.ICON_FILES['LEG%d' % _v] = os.path.abspath(os.path.join(_TD14, 'legion_%d.png' % _v))


class Layout(rl.Layout):
    font_name = r'C:\Windows\Fonts\ARIALNB.TTF'
    icon_scale = 1.3
    icon_gap = 0.16
    line_k = 1.2

    def _icon_h(self, name):
        if name.startswith('LEG'):
            return round(self.size * 1.15)
        return super()._icon_h(name)


def frost_card(big, box, strength=0.52):
    """Text box like the real cards: translucent white, art visible through it, crisp white outline with an inner hairline."""
    pil = Image.fromarray(big)
    blur = pil.filter(ImageFilter.GaussianBlur(0.8 * K))
    panel = Image.blend(blur, Image.new('RGB', pil.size, (255, 255, 255)), strength)
    mask = Image.new('L', pil.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=1.5 * K, fill=255)
    out = Image.composite(panel, pil, mask)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle(box, radius=1.5 * K, outline=(255, 255, 255), width=round(1.6 * K))
    inner = [box[0] + 2.2 * K, box[1] + 2.2 * K, box[2] - 2.2 * K, box[3] - 2.2 * K]
    d.rounded_rectangle(inner, radius=1 * K, outline=(255, 255, 255), width=2)
    return out


rl.W, rl.H = 350, 510
rl.PANEL_X0, rl.PANEL_X1, rl.PANEL_BOTTOM, rl.PANEL_MIN_TOP = 6, 344, 418, 230
W, H = 350, 510

# frame boxes (350 units) of the V-series frame, measured on the Japanese scans (same on every clan)
TAG_BOX = (38, 437, 76, 455)
NAME_BOX = (84, 432, 312, 456)
CLAN_BOX = (204, 462, 290, 475)
RACE_BOX = (204, 478, 290, 488)
BOTTOM_BOX = (14, 489, 335, 509)
WIN_FONT = r'C:\Windows\Fonts\meiryo.ttc'
_ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sets', 'fc02', 'art', 'printed')
_REAL = {}


def real_assets():
    """A real in-game English face (4x) and the card-number / illustrator row with the text removed (median of many faces)."""
    if not _REAL:
        import glob
        face = Image.open(os.path.join(_ART, 'FC02_007_en.png')).convert('RGB').resize((W, H), Image.LANCZOS)
        _REAL['face'] = np.asarray(face.resize((W * K, H * K), Image.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))).copy()
        x0, y0, x1, y1 = BOTTOM_BOX
        reg = np.asarray(face)[y0:y1, x0:x1]
        g = cv2.cvtColor(reg, cv2.COLOR_RGB2GRAY)
        txt = np.zeros(g.shape, bool)
        txt[:, 8:62] = g[:, 8:62] > 120               # card number
        txt[:, 232:] = g[:, 232:] > 120               # illustrator line
        txt = cv2.dilate(txt.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        big_reg = cv2.resize(reg, ((x1 - x0) * K, (y1 - y0) * K), interpolation=cv2.INTER_CUBIC)
        _REAL['bottom'] = rl.inpaint(big_reg, txt, dilate=1, radius=4)
    return _REAL['face'], _REAL['bottom']


def to_tokens(txt):
    """DingDongDB markup -> text with {ICON} markers for render_landscape.tokenize()."""
    t = txt.replace('\r', '')
    # DingDongDB: "[Soul-Blast 2]-cards with X in its card name]" means "[Soul-Blast 2 (cards with X ...)]"
    t = re.sub(r'\[((?:Counter|Soul)-Blast \d+)\]-([^\]\[]+)\]', r'[\1 (\2)]', t)
    t = re.sub(r'\[(ACT|AUTO|CONT)\]', r'{\1}', t)
    t = re.sub(r'\((VC|RC|GC)\)', r'{\1}', t)
    t = t.replace('[Power]', '{POWER}').replace('[Critical]', '{CRITICAL}').replace('[Critica]', '{CRITICAL}')
    t = t.replace('[Stand]', '{STAND}').replace('[Rest]', '{REST}')

    def cost(m):
        parts = re.split(r'\s*&\s*', m.group(1))
        out = []
        for p in parts:
            mm = re.match(r'(Counter-Blast|Soul-Blast|Soul-Charge|Counter-Charge)\s+(\d+)(\s*\(.*\))?$', p)
            if mm:
                kind = {'Counter-Blast': 'CB', 'Soul-Blast': 'SB', 'Soul-Charge': 'SC', 'Counter-Charge': 'CC'}[mm.group(1)]
                out.append('{%s:%s}' % (kind, mm.group(2)) + (' ' + mm.group(3).strip() if mm.group(3) else ''))
            else:
                out.append(p)
        return '[' + ' & '.join(out) + ']'
    t = re.sub(r'\[((?:Counter-Blast|Soul-Blast|Soul-Charge|Counter-Charge|Choose)[^\]\[]*(?:\([A-Z]{2}\)[^\]\[]*)*)\]', cost, t)
    t = re.sub(r'\[Legion (\d+)\]', lambda m: '{LEG%s}' % m.group(1)
               if int(m.group(1)) in (20000, 21000, 22000, 23000, 26000) else 'LEGION ' + m.group(1), t)
    t = re.sub(r'\[Legion\]', 'Legion', t)
    t = t.replace('[Boost]', 'Boost')
    t = re.sub(r'\}(?=\{)', '} ', t)
    return t


def zero_art_layer(small, zero_path, kscale, thr=26):
    """Cardfight ZERO's 512 px illustration registered onto the scan (SIFT + similarity transform), as a 4x layer and a mask of
    the pixels where the scan shows that same art (so the frame, grade, icons and text boxes of the scan stay)."""
    z = cv2.imdecode(np.fromfile(zero_path, np.uint8), cv2.IMREAD_UNCHANGED)
    if z.shape[2] == 4:
        a = z[..., 3:] / 255.0
        z = (z[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    zg = cv2.cvtColor(z, cv2.COLOR_BGR2GRAY)
    sg = cv2.cvtColor(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(nfeatures=1500)
    kz, dz = sift.detectAndCompute(zg, None)
    ks, ds = sift.detectAndCompute(sg, None)
    m = cv2.BFMatcher().knnMatch(dz, ds, k=2)
    good = [a for a, b in (x for x in m if len(x) == 2) if a.distance < 0.75 * b.distance]
    if len(good) < 8:
        return None, None
    src = np.float32([kz[g.queryIdx].pt for g in good])
    dst = np.float32([ks[g.trainIdx].pt for g in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None or inl.sum() < 8:
        return None, None
    Mk = M.copy() * 1.0
    Mk[:, :2] *= kscale
    Mk[:, 2] *= kscale
    size = (small.shape[1] * kscale, small.shape[0] * kscale)
    layer = cv2.warpAffine(z, Mk, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    valid = cv2.warpAffine(np.full(z.shape[:2], 255, np.uint8), Mk, size, flags=cv2.INTER_LINEAR)
    # where the scan shows the same art: compare at 1x
    lo = cv2.resize(layer, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA)
    lo = cv2.cvtColor(lo, cv2.COLOR_BGR2RGB)
    vlo = cv2.resize(valid, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA) > 250
    a = cv2.GaussianBlur(small, (0, 0), 2.0).astype(int)
    b = cv2.GaussianBlur(lo, (0, 0), 2.0).astype(int)
    same = (np.abs(a - b).mean(-1) < thr) & vlo
    if thr >= 60:        # low-quality scan: take the whole registered art, keep only the frame pieces drawn over it
        same = vlo.copy()
        same[:113, :54] = False                 # grade hexagon + trigger / skill icon
        same[138:292, :50] = False              # shield bar
        same[425:] = False
        same = same & (np.abs(a - b).mean(-1) < 130)
    same = cv2.morphologyEx(same.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    same = cv2.morphologyEx(same, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    same = cv2.erode(same, np.ones((3, 3), np.uint8))
    mask = cv2.resize(same.astype(np.float32), size, interpolation=cv2.INTER_LINEAR)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.5 * kscale)
    # match the layer's colours to the scan inside the mask (gain / offset per channel)
    layer_rgb = cv2.cvtColor(layer, cv2.COLOR_BGR2RGB).astype(np.float32)
    sel = same.astype(bool)
    if sel.sum() > 2000:
        for c in range(3):
            x, y = lo[..., c][sel].astype(float), small[..., c][sel].astype(float)
            g = np.clip(y.std() / max(x.std(), 1), 0.8, 1.25)
            layer_rgb[..., c] = (layer_rgb[..., c] - x.mean()) * g + y.mean()
    return np.clip(layer_rgb, 0, 255).astype(np.uint8), mask


def deviation_mask(arr, box, thresh=48):
    x0, y0, x1, y1 = box
    reg = arr[y0:y1, x0:x1].astype(int)
    med = np.median(reg.reshape(-1, 3), axis=0)
    m = np.zeros(arr.shape[:2], bool)
    m[y0:y1, x0:x1] = np.abs(reg - med).sum(-1) > thresh
    return m, med


def bright_mask(arr, box, thresh=105):
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    m = np.zeros(g.shape, bool)
    m[y0:y1, x0:x1] = g[y0:y1, x0:x1] > thresh
    return m


def fit(text, fname, max_w, start, min_size=10):
    s = start
    while s > min_size and rl.font(fname, s).getlength(text) > max_w:
        s -= 1
    return rl.font(fname, s)


def render(rec, code, scan, preview=None, zero=None, zero_thr=26):
    up = scan.convert('RGB').resize((W, H), Image.LANCZOS)
    small = np.asarray(up)
    big = np.asarray(up.resize((W * K, H * K), Image.LANCZOS).filter(
        ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))).copy()
    notes = []
    zl = zm = None
    if zero:
        zl, zm = zero_art_layer(small, zero, K, zero_thr)
        if zl is None:
            notes.append('ZERO art not registered')
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)

    # --- flavor band + text box (Japanese) ---------------------------------------------------------------
    det = small.copy()
    det[:225] = 128                    # art up there can look like glyphs on a light box; the text boxes are below y 225
    detg = cv2.cvtColor(det, cv2.COLOR_RGB2GRAY)
    band, wm = rl.find_flavor_band(det, detg)
    boxes = rl.find_text_boxes(det, band)
    if zl is not None:
        if band:                          # the Zero art has no flavor band: let it fill the old band's place
            bx0, by0, bx1, by1 = [v * K for v in band]
            have = zl[by0 - 4 * K:by1 + 4 * K, bx0 - 6 * K:bx1 + 6 * K].sum(-1) > 0
            sub = zm[by0 - 4 * K:by1 + 4 * K, bx0 - 6 * K:bx1 + 6 * K]
            sub[have] = 1.0
        big = (big * (1 - zm[..., None]) + zl * zm[..., None]).astype(np.uint8)
        notes.append('zero art %.0f%%' % (100 * zm.mean()))
    if band:
        m = np.zeros(gray.shape, bool)
        bx0, by0, bx1, by1 = max(band[0] - 4, 0), max(band[1] - 2, 0), min(band[2] + 4, W), min(band[3] + 2, H)
        m[by0:by1, bx0:bx1] = (wm | rl.text_mask(small, dark=110, light=190))[by0:by1, bx0:bx1]
        big = rl.inpaint(big, m, dilate=2, radius=4)
    else:
        notes.append('no flavor band found')

    paragraphs = [rl.tokenize(a) for a in to_tokens(rec['txt']).split('\n') if a.strip()]
    pad = 6 * K
    px0, py0, px1, py1 = boxes
    avail_w = (px1 - px0) * K - 2 * pad
    limit = (band[3] + 3) if band and band[3] <= py0 else rl.PANEL_MIN_TOP
    size = 48
    while True:
        lay = Layout(paragraphs, size, avail_w)
        need = lay.height() + 2 * pad
        top = min(py0, py1 - need // K)
        ok = top >= min(limit, py0)
        if ok or size <= 22:
            break
        size -= 1
    if not ok:
        notes.append('text too long at size %d' % size)
    if size < 30:
        notes.append('effect font %d' % size)
    panel = (px0, top, px1, py1)
    tm = rl.text_mask(small, dark=110, light=190)
    pm = np.zeros_like(tm)
    pm[panel[1]:panel[3], panel[0]:panel[2]] = True
    big = rl.inpaint(big, tm & pm, dilate=2, radius=5)
    img = frost_card(big, [panel[0] * K, panel[1] * K, panel[2] * K, panel[3] * K])
    lay.draw(img, panel[0] * K + pad, panel[1] * K + pad)

    # --- frame labels: pieces of a REAL in-game English face (tag, name bar, grade, power, critical, bottom row) ----
    real, bottom_blank = real_assets()
    big = np.asarray(img).copy()

    def paste_real(box, mask=None, feather=1.4):
        x0, y0, x1, y1 = [v * K for v in box]
        piece = real[y0:y1, x0:x1]
        if mask is None:
            m = np.zeros(piece.shape[:2], np.float32)
            m[int(feather * K):-int(feather * K) or None, int(feather * K):-int(feather * K) or None] = 1.0
            m = cv2.GaussianBlur(m, (0, 0), feather * K * 0.6)[..., None]
        else:
            m = mask[y0:y1, x0:x1, None]
        big[y0:y1, x0:x1] = (piece * m + big[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)

    def rows_fill(src, box, pct=55, dark_text=True):
        """Fill `box` of `big` with the row-wise background colour of src (text = the darker / lighter pixels)."""
        x0, y0, x1, y1 = box
        reg = src[y0:y1, x0:x1].astype(float)
        lum = reg.mean(-1)
        rows = []
        for r_ in range(reg.shape[0]):
            keep = lum[r_] >= np.percentile(lum[r_], pct) if dark_text else lum[r_] <= np.percentile(lum[r_], 100 - pct)
            rows.append(np.median(reg[r_][keep], axis=0))
        rows = cv2.resize(np.array(rows, np.float32)[:, None, :], (1, reg.shape[0] * K), interpolation=cv2.INTER_CUBIC)[:, 0, :]
        big[y0 * K:y1 * K, x0 * K:x1 * K] = rows[:, None, :].astype(np.uint8)

    # tag plate + name bar (the real bar is blue-white, the Japanese one purple): copy the real strip, blank its name
    real_small = cv2.resize(real, (W, H), interpolation=cv2.INTER_AREA)
    strip = real.copy()
    paste_real((26, 430, 322, 462), feather=2.0)
    sx0, sy0, sx1, sy1 = NAME_BOX
    rows_fill(real_small, (88, 435, 311, 456), 55, True)
    # grade label plate, power and critical labels, bottom row
    gm = np.zeros(real.shape[:2], np.float32)
    cv2.rectangle(gm, (12 * K, 44 * K), (41 * K, 53 * K), 1.0, -1)
    gm = cv2.GaussianBlur(gm, (0, 0), 0.8 * K)
    paste_real((8, 40, 46, 57), gm)
    paste_real((8, 479, 50, 495))
    paste_real((146, 483, 192, 497))
    x0b, y0b, x1b, y1b = BOTTOM_BOX
    bm = np.zeros(bottom_blank.shape[:2], np.float32)
    bm[2 * K:-2 * K, 2 * K:-2 * K] = 1.0
    bm = cv2.GaussianBlur(bm, (0, 0), 1.2 * K)[..., None]
    cur = big[y0b * K:y1b * K, x0b * K:x1b * K]
    big[y0b * K:y1b * K, x0b * K:x1b * K] = (bottom_blank * bm + cur * (1 - bm)).astype(np.uint8)
    # clan band + race line: the scan's own, with the Japanese removed row by row
    # clan band: the real gold band (text blanked), recoloured to this clan's colour as measured on the scan
    target = np.median(small[464:474, 214:281].reshape(-1, 3), axis=0)
    paste_real((204, 461, 291, 477))
    rows_fill(real_small, (214, 463, 281, 475), 50, True)
    bx0_, by0_, bx1_, by1_ = [v * K for v in (204, 461, 291, 477)]
    reg_b = big[by0_:by1_, bx0_:bx1_].astype(np.float32)
    gray_b = reg_b.mean(-1)
    ref = max(float(np.median(gray_b[3 * K:-3 * K, 12 * K:-12 * K])), 1.0)
    band_px = (gray_b / ref)[..., None] * target.astype(np.float32)[None, None, :]
    big[by0_:by1_, bx0_:bx1_] = np.clip(band_px, 0, 255).astype(np.uint8)
    rows_fill(small, (214, 479, 281, 488), 50, False)
    meds = {'clan': target}
    img = Image.fromarray(big)
    d = ImageDraw.Draw(img)

    # name: heavy italic, centred in the bar
    nx0, ny0, nx1, ny1 = [v * K for v in NAME_BOX]
    name = rec['name']
    nf = fit(name, 'impact.ttf', nx1 - nx0 - 8 * K, round((ny1 - ny0) * 0.80), 20)
    tw = nf.getlength(name)
    layer = Image.new('RGBA', (int(tw) + 60, ny1 - ny0 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((30, (ny1 - ny0 + 20) / 2), name, font=nf, fill=(5, 5, 12), anchor='lm')
    sh = 0.22
    layer = layer.transform(layer.size, Image.AFFINE, (1, sh, -sh * layer.height / 2, 0, 1, 0), Image.BICUBIC)
    img.paste(layer, (round((nx0 + nx1) / 2 - tw / 2 - 30), ny0 - 10), layer)
    # clan + race
    cx0, cy0, cx1, cy1 = [v * K for v in CLAN_BOX]
    clan_fill = (255, 255, 255) if meds['clan'].mean() < 175 else (20, 20, 20)
    f = fit(rec['clan'], 'BodrumSoft-15Medium.ttf', (281 - 214) * K, round((cy1 - cy0) * 0.85), 10)
    d.text(((cx0 + cx1) / 2, (cy0 + cy1) / 2), rec['clan'], font=f, fill=clan_fill, anchor='mm',
           stroke_width=2 if clan_fill[0] > 200 else 0, stroke_fill=(10, 10, 10))
    rx0, ry0, rx1, ry1 = [v * K for v in RACE_BOX]
    race = ', '.join(rec['race']) if isinstance(rec['race'], list) else rec['race']
    f = fit(race, 'Columbia-Serial-Regular.ttf', (281 - 214) * K, round((ry1 - ry0) * 0.8), 8)
    d.text(((rx0 + rx1) / 2, (ry0 + ry1) / 2 - K * 0.5), race, font=f, fill=(235, 235, 235), anchor='mm')
    # card number + illustrator (bottom row, same size as the real cards')
    from PIL import ImageFont
    f = ImageFont.truetype(r'C:\Windows\Fonts\candarab.ttf', 27)
    d.text((26 * K, 497 * K), code + 'EN', font=f, fill=(238, 238, 238), anchor='lm')
    ill = 'ILLUST / ' + rec['ill']
    f = ImageFont.truetype(WIN_FONT, 25)
    d.text((323 * K, 497 * K), ill, font=f, fill=(238, 238, 238), anchor='rm')

    # flavor text: a fresh dark glass band sized to the English (the scan's own band is covered by the Zero art / inpainted)
    if rec.get('flavor'):
        from PIL import ImageFont
        fs = 32
        ff = ImageFont.truetype(r'C:\Windows\Fonts\candarab.ttf', fs)
        flines = [s.strip() for s in rec['flavor'].split('\n') if s.strip()]
        while fs > 20 and max(ff.getlength(s) for s in flines) > (W - 50) * K:
            fs -= 1
            ff = ImageFont.truetype(r'C:\Windows\Fonts\candarab.ttf', fs)
        lh = round(fs * 1.2)
        tw = max(ff.getlength(s) for s in flines)
        th = lh * len(flines)
        if band:
            cx, cy = (band[0] + band[2]) / 2 * K, (band[1] + band[3]) / 2 * K
        else:
            cx, cy = W / 2 * K, (panel[1] - 12) * K
        box = [cx - tw / 2 - 7 * K, cy - th / 2 - 2.5 * K, cx + tw / 2 + 7 * K, cy + th / 2 + 2.5 * K]
        glass = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glass).rounded_rectangle(box, radius=3.5 * K, fill=(12, 12, 16, 165))
        img = Image.alpha_composite(img.convert('RGBA'), glass).convert('RGB')
        d = ImageDraw.Draw(img)
        for i, s in enumerate(flines):
            y = cy - th / 2 + lh * (i + 0.5)
            d.text((cx, y), s, font=ff, fill=(255, 255, 255), anchor='mm')
    if preview:
        img.save(preview)
    return img, notes, {'band': band, 'boxes': boxes, 'panel': panel}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scan')
    ap.add_argument('out')
    ap.add_argument('--code', required=True)
    ap.add_argument('--text-json', required=True)
    a = ap.parse_args()
    rec = json.load(open(a.text_json, encoding='utf-8'))[a.code]
    img, notes, info = render(rec, a.code, Image.open(a.scan))
    img.save(a.out)
    print(a.code, info, '; '.join(notes))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
