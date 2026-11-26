"""Card pictures on every CPU core for the author's installer (add-on 1.6.3).

Their install loop builds card after card (fanmod_install: "Building cards: n/N"), and ~93% of a card's time is rendering
its textures on one core (2026-11-10: 150 cards, 102 s with pictures, 7 s without). modtool.build_card already takes
textures "rendered ahead of time" (args.textures = {new path: 2NBF bytes}). install() wraps build_card: worker processes
render the next cards' textures from their specs and the RETAIL textures of their base card, the same steps build_card
runs (modtool.build_card section "4. art"), and each card gets its finished set. A card whose base (or texture_base) is a
card of this package (built earlier in the same run, not in the retail files), an in-place update (keep_art) or a worker
error falls back to build_card's own rendering, which then reports any real problem itself.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

_arc = _mt = _skip = None
AHEAD = 3            # cards queued per worker


def _init(source, app_dir, backup_index, package_codes):
    global _arc, _mt, _skip
    sys.path.insert(0, source)
    import modtool
    modtool.APP_DIR = app_dir
    _mt = modtool
    _arc = modtool.Archive(app_dir, backup_index if os.path.exists(backup_index) else None)
    _skip = set(package_codes)


def render(spec_path):
    """{new texture path: 2NBF bytes} for one card, or None (build_card renders it itself)."""
    try:
        mt, arc = _mt, _arc
        spec, ns = mt.load_spec(spec_path)
        card_set, num = ns.code.split('/', 1)
        tex_code = getattr(ns, 'texture_donor', None) or ns.donor
        if tex_code in _skip:
            return None
        textures = mt.card_textures(arc, tex_code)
        if not textures or any(mt.texture_magic(arc, e) != mt.NBF_MAGIC for _, e, _ in textures):
            return None
        new_name = f'{card_set}_{num}'
        donor_name = tex_code.replace('/', '_')
        crop = tuple(int(v) for v in ns.illust_crop.split(',')) if ns.illust_crop else None
        Image = mt.Image
        art = Image.open(ns.image).convert('RGBA')
        art_jp = Image.open(ns.image_jp).convert('RGBA') if getattr(ns, 'image_jp', None) else art
        illust_art = Image.open(ns.illust_image).convert('RGBA') if getattr(ns, 'illust_image', None) else art_jp
        out = {}
        for path, e, kind in textures:
            new_path = path.replace(f'/{tex_code.split("/")[0]}/', f'/{card_set}/').replace(donor_name, new_name)
            raw = arc.read(e)
            original = mt.decode(raw)
            face_art = art if path.startswith('language/en/') else art_jp
            new = mt.build_face(original, face_art) if kind == 'face' else mt.build_illust(original, illust_art, crop)
            tex_name = new_name + ('_ILLUST' if kind == 'illust' else '') + '.dds'
            out[new_path] = mt.renamed_texture(mt.encode(raw, new), tex_name)
        return out
    except Exception:
        return None


def install(modtool, source, package_path, data_dir, workers=None):
    """Wrap modtool.build_card for the coming install loop. Returns a function that stops the workers."""
    import json
    cards = json.load(open(package_path, encoding='utf-8'))['cards']
    order = [(c['code'], os.path.join(data_dir, c['spec'])) for c in cards]
    position = {code: i for i, (code, _) in enumerate(order)}
    workers = workers or max(1, (os.cpu_count() or 2) - 1)
    state = {'pool': None, 'next': 0}
    futures = {}
    orig = modtool.build_card

    def queue_until(i):
        while state['next'] < len(order) and state['next'] <= i:
            code, spec = order[state['next']]
            futures[code] = state['pool'].submit(render, spec)
            state['next'] += 1

    def build_card(arc, args, art=None):
        i = position.get(args.code)
        if i is None or getattr(args, 'keep_art', False) or getattr(args, 'textures', None) is not None:
            return orig(arc, args, art)
        if state['pool'] is None:      # APP_DIR / BACKUP_INDEX are the player's game by now (their set_home ran)
            state['pool'] = ProcessPoolExecutor(workers, initializer=_init,
                                                initargs=(source, modtool.APP_DIR, modtool.BACKUP_INDEX, list(position)))
            state['next'] = i
        queue_until(i + workers * AHEAD)
        fut = futures.pop(args.code, None)
        textures = fut.result() if fut else None
        if textures is not None:
            args.textures = textures
        return orig(arc, args, art)

    modtool.build_card = build_card

    def stop():
        modtool.build_card = orig
        if state['pool']:
            state['pool'].shutdown(cancel_futures=True)
    return stop
