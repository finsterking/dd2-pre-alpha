"""Touken Ranbu clan logo (clan 27) for the card filter's Clan section, in the game's clan logo style (246 x 48 pill, UI sheet 9
ui/common/icon/icon_language). The pill = the game's Murakumo logo (sprite 175, clan_en_175.png) with its text painted out and
gradient-mapped to the Touken flag's purple; text in FOT-Rodin (the game's clan logo font look), white with a dark outline.
One picture per language copy of the sheet (en / jp / sc / tc). Output: output/addon/touken_clan_logo/touken_clan_<lang>.png,
which make_tester_addon.py ships and addon_install.clan_logo_step appends to sheet 9 (engine cardfilter.c draws it).
Also the English Cray Elemental logo (the game's sprite 190 says "Clay Elemental"): cray_clan_en.png, made from the game's own
clan_en_190.png + clan_en_185.png (cray() below); the add-on points the English copy's sprite 190 at it. Old vs new:
cray_vs_clay.png.

python -E -X utf8 make_touken_clan_logo.py
"""
import sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RODIN = r"C:/Windows/Fonts/FOT-RodinNTLG Pro DB.otf"
YAHEI = r"C:/Windows/Fonts/msyhbd.ttc"
TEXTS = {'jp': ('刀剣乱舞', RODIN), 'en': ('Touken Ranbu', RODIN), 'sc': ('刀剑乱舞', YAHEI), 'tc': ('刀劍亂舞', RODIN)}
# gradient map: template luminance (0..1 of its own range) -> Touken purple (flag lavender #806a92, cream highlight)
RAMP = [(0.0, (8, 4, 12)), (0.25, (40, 26, 56)), (0.6, (96, 72, 124)), (1.0, (178, 152, 204))]

def ramp(t):
    out = np.zeros(t.shape + (3,))
    for (a, ca), (b, cb) in zip(RAMP, RAMP[1:]):
        m = (t >= a) & (t <= b)
        k = ((t - a) / (b - a))[m][:, None]
        out[m] = np.array(ca) * (1 - k) + np.array(cb) * k
    return out

def background(tmpl):
    a = np.array(tmpl.convert('RGBA'))
    rgb = a[..., :3].copy()
    mn = rgb.min(axis=2)
    text = np.zeros(mn.shape, np.uint8)
    text[6:42, 16:230] = (mn[6:42, 16:230] > 110)
    text = cv2.dilate(text, np.ones((9, 9), np.uint8))
    clean = cv2.inpaint(np.ascontiguousarray(rgb[..., ::-1]), text, 8, cv2.INPAINT_TELEA)[..., ::-1]
    soft = cv2.GaussianBlur(clean, (0, 0), 3)
    clean = np.where(text[..., None] > 0, soft, clean)   # inpaint leaves blotches: smooth where the text was
    lum = clean.astype(float) @ [0.299, 0.587, 0.114]
    # the dark template is 8-bit banded in blocks a few px wide; the gradient map would show it: smooth along the rows
    lum[:, 24:222] = cv2.GaussianBlur(lum, (0, 0), sigmaX=4, sigmaY=0.01)[:, 24:222]
    solid = a[..., 3] == 255
    hi = np.percentile(lum[solid], 99.5)
    col = ramp(np.clip(lum / hi, 0, 1))
    out = a.copy()
    out[solid, :3] = col[solid].round().astype(np.uint8)
    return Image.fromarray(out), (8, 4, 12)

def text_layer(word, font_path, size, box_w, outline):
    S = 4
    f = ImageFont.truetype(font_path, size * S)
    stroke = 2 * S
    l, t, r, b = f.getbbox(word, stroke_width=stroke)
    w = r - l
    sx = min(1.0, (box_w * S) / w)                       # squeeze long words like the game does (Oracle Think Tank)
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), word, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=outline + (255,))
    im = im.resize((max(1, round(im.width * sx)), im.height), Image.LANCZOS)
    return im.resize((max(1, round(im.width / S)), max(1, round(im.height / S))), Image.LANCZOS), (-t + 4) / S

def make(tmpl, lang):
    bg, outline = background(tmpl)
    word, fp = TEXTS[lang]
    size = 27 if lang == 'en' else 28
    txt, base_off = text_layer(word, fp, size, 196, (30, 18, 42))
    f = ImageFont.truetype(fp, size)
    asc = f.getbbox('M' if lang == 'en' else '刀')[1]   # top of a capital / kanji from the pen origin
    # cap/kanji top at row 12-13 like the game's
    y = 12 - round(asc) - round(base_off - 0) + 0
    x = (bg.width - txt.width) // 2
    top = 12 - 1   # place the text image so its ink top sits near row 11-12
    ink = np.array(txt)[..., 3] > 0
    ys = np.nonzero(ink.any(axis=1))[0]
    bg.alpha_composite(txt, (x, top - ys[0] + 1 if lang != 'en' else top - ys[0]))
    return bg

OUTLINE_A = 0.46        # the pill's text outline = background x 0.46 (measured on sprite 190)

def cray_solve(rgb, bg):
    """per pixel out = bg * A + 255 * F (least squares over the 3 channels)"""
    A = np.ones(rgb.shape[:2]); F = np.zeros(rgb.shape[:2])
    M = np.stack([bg, np.full(bg.shape, 255.)], -1)                 # H W 3 2
    MtM = np.einsum('hwci,hwcj->hwij', M, M); Mty = np.einsum('hwci,hwc->hwi', M, rgb)
    sol = np.linalg.solve(MtM + 1e-6 * np.eye(2), Mty[..., None])[..., 0]
    return sol[..., 0], np.clip(sol[..., 1], 0, 1)

def cray_outline(F, r=3.0, soft=0.5, S=4):
    """the outline coverage around a fill (fitted on sprite 190: r 3 px, edge 0.5 px; mean error 0.02)"""
    big = cv2.resize(F.astype(np.float32), (F.shape[1] * S, F.shape[0] * S), interpolation=cv2.INTER_LINEAR)
    d = cv2.distanceTransform((big < 0.5).astype(np.uint8), cv2.DIST_L2, 5) / S
    return cv2.resize(np.clip((r - d) / soft + 0.5, 0, 1), (F.shape[1], F.shape[0]), interpolation=cv2.INTER_AREA)

def cray_background(rgb, text):
    """the rainbow under the text: per column linear in y between its text-free field rows (6-41), gaps filled along x"""
    H, W, _ = rgb.shape
    bg = rgb.copy()
    ys = np.arange(6, 42)
    good = np.zeros(W, bool); fits = np.zeros((W, 2, 3))
    for x in range(W):
        free = ys[~text[6:42, x]]
        if len(free) >= 4 and free.min() <= 8 and free.max() >= 36:
            for c in range(3): fits[x, :, c] = np.polyfit(free, rgb[free, x, c], 1)
            good[x] = True
    xs = np.arange(W)
    for k in range(2):
        for c in range(3): fits[~good, k, c] = np.interp(xs[~good], xs[good], fits[good, k, c])
    for y in ys:
        est = fits[:, 0, :] * y + fits[:, 1, :]
        bg[y][text[y]] = est[text[y]]
    return bg

def cray_shift(a, dx):
    out = np.zeros_like(a)
    if dx >= 0: out[:, dx:] = a[:, :a.shape[1] - dx]
    else: out[:, :dx] = a[:, -dx:]
    return out

def cray(clay_png, bermuda_png):
    """sprite 190 'Clay Elemental' -> 'Cray Elemental': the 'l' of Clay out, the 'r' of Bermuda Triangle (sprite 185, same font
    and size: its 'e' = Clay's 'e' pixel for pixel) in, 'C' 2 px left and 'ay Elemental' 2 px right to keep it centred; outline
    redrawn from the new fill with the pill's own outline model, over the pill's own rainbow."""
    im = np.array(Image.open(clay_png).convert('RGBA')).astype(float)
    rgb = im[..., :3]
    row6 = np.repeat(rgb[6:8].mean(0)[None], 48, 0)
    A0, F0 = cray_solve(rgb, row6)
    text = np.zeros(F0.shape, bool); text[6:42, 16:230] = (A0[6:42, 16:230] < 0.97) | (F0[6:42, 16:230] > 0.03)
    text = cv2.dilate(text.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    bg = cray_background(rgb, text)
    A, F = cray_solve(rgb, bg)
    F[:6] = 0; F[42:] = 0; F[:, :16] = 0; F[:, 230:] = 0
    n, lab = cv2.connectedComponents((F > 0.02).astype(np.uint8), connectivity=4)
    l_lab = lab[20, 50]
    assert l_lab and (lab == l_lab).any(axis=0).nonzero()[0].tolist() == list(range(49, 53)), 'the first l of Clay moved'
    C = F * (np.arange(246) < 49); rest = F * (np.arange(246) > 52)
    b = np.array(Image.open(bermuda_png).convert('RGB')).astype(float).min(2)
    r = np.zeros_like(F); r[17:34, 49:59] = np.clip((b[17:34, 49:59] - 50) / 205, 0, 1)   # rows 17-33: the r alone (x-height 18, baseline 32)
    r[22:, 54:] = 0; r[:, 58] = 0                                  # only the r: not the gap to the m or the m's edge
    Fn = np.maximum.reduce([cray_shift(C, -2), cray_shift(r, -2), cray_shift(rest, 2)])
    On = cray_outline(Fn)
    An = (1 - (1 - OUTLINE_A) * On) * (1 - Fn)
    new = bg * An[..., None] + 255 * Fn[..., None]
    zone = np.zeros(F.shape, bool); zone[6:42, 16:230] = text[6:42, 16:230] | (On[6:42, 16:230] > 0) | (Fn[6:42, 16:230] > 0)
    out = im.copy(); out[zone, :3] = new[zone]
    # self check: the same model redraws the ORIGINAL text from its own fill within a few levels
    redo = bg * ((1 - (1 - OUTLINE_A) * cray_outline(F)) * (1 - F))[..., None] + 255 * F[..., None]
    err = np.abs(redo - rgb)[zone].mean()
    assert err < 4, f'outline model off by {err:.1f} levels on the original'
    return Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)), err

if __name__ == '__main__':
    from pathlib import Path
    src = out = Path(__file__).resolve().parents[2] / 'output' / 'addon' / 'touken_clan_logo'
    for lang in ('en', 'jp', 'sc', 'tc'):
        # same pill in every language: the English one has the least text to paint out
        make(Image.open(f'{src}/clan_en_175.png'), lang).save(f'{out}/touken_clan_{lang}.png')
    im, err = cray(src / 'clan_en_190.png', src / 'clan_en_185.png')
    im.save(out / 'cray_clan_en.png')
    side = Image.new('RGBA', (246 * 3, 48 * 6 + 8), (90, 90, 90, 255))
    side.alpha_composite(Image.open(src / 'clan_en_190.png').convert('RGBA').resize((246 * 3, 48 * 3), Image.NEAREST), (0, 0))
    side.alpha_composite(im.resize((246 * 3, 48 * 3), Image.NEAREST), (0, 48 * 3 + 8))
    side.save(out / 'cray_vs_clay.png')
    print(f'cray_clan_en.png: the outline model redraws the game text within {err:.1f} levels')
