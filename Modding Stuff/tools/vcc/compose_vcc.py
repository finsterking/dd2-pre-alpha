"""Compose a VCC card from two renders of it (over black art and over white art) plus any art.

VCC's output is out = a*overlay + (1-a)*art per pixel, so with black and white art:
    over_black = a*overlay          over_white = a*overlay + (1-a)*255
    visibility (1-a) = (over_white - over_black) / 255
which lets the art be prepared for exactly the parts VCC leaves visible: behind VCC's see-through text box
(partly visible) the Japanese text is replaced by a soft blur of the art, so the box reads as frosted glass in
VCC's own shape, while the art VCC shows in full is untouched.

python compose_vcc.py BLACK.png WHITE.png ART.png OUT.png [--top Y]   (Y: top of the JP text, 2042 scale)
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def compose(black, white, art, top=0, find_text=True):
    b = np.asarray(black.convert('RGBA')).astype(float)
    w = np.asarray(white.convert('RGBA')).astype(float)
    alpha = b[..., 3:4]
    vis = np.clip((w[..., :3] - b[..., :3]).mean(2, keepdims=True) / 255.0, 0, 1)
    a = art.convert('RGB').resize((black.width, black.height), Image.LANCZOS)
    blur = np.asarray(a.filter(ImageFilter.GaussianBlur(26))).astype(float)
    a = np.asarray(a).astype(float)
    # how much to swap in the blur: where VCC covers the art partly (its text box), below the JP text top
    under = np.clip((0.985 - vis) / 0.25, 0, 1)
    # JP text VCC leaves fully visible (e.g. a flavor line between VCC's flavor bar and text box)
    small = art.convert('L').resize((350, 510), Image.LANCZOS)
    g = np.asarray(small).astype(int)
    mx = np.asarray(small.filter(ImageFilter.MaxFilter(3))).astype(int)
    txt = Image.fromarray((((g < 80) & (mx > 200)) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9))
    txt = np.asarray(txt.resize((black.width, black.height), Image.BILINEAR)).astype(float)[..., None] / 255
    if find_text:
        under = np.maximum(under, txt)
    under[:max(top - 40, 0)] = 0
    under = np.asarray(Image.fromarray((under[..., 0] * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(10))).astype(float)[..., None] / 255
    art2 = a * (1 - under) + blur * under
    rgb = b[..., :3] + vis * art2
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype('uint8'), 'RGBA')


def check(black, white, art, vcc_out):
    """Max pixel error of the plain model against VCC's own export of the same art (should be ~1)."""
    b = np.asarray(black.convert('RGBA')).astype(float)
    w = np.asarray(white.convert('RGBA')).astype(float)
    vis = np.clip((w[..., :3] - b[..., :3]).mean(2, keepdims=True) / 255.0, 0, 1)
    a = np.asarray(art.convert('RGB').resize((black.width, black.height), Image.LANCZOS)).astype(float)
    o = np.asarray(vcc_out.convert('RGBA')).astype(float)[..., :3]
    m = b[..., 3] > 0
    return np.abs(b[..., :3] + vis * a - o)[m].max()


if __name__ == '__main__':
    top = int(sys.argv[sys.argv.index('--top') + 1]) if '--top' in sys.argv else 0
    compose(Image.open(sys.argv[1]), Image.open(sys.argv[2]), Image.open(sys.argv[3]), top).save(sys.argv[4])
