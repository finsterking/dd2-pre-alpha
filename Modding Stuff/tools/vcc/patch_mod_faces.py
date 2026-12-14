"""Replace the card faces (and illustration) of some cards inside a built mod's assets.lpkg.

The new textures are appended to the mod's assets.lpkg.0 and the index entries point at them; the old index
is backed up first, so restoring it (and truncating .0 to the size the backup notes) undoes the patch.
Used for faces made outside the set build: stamp-free JP art, VCC exports (2026-11-03).

faces.json: {"D-PR/1109": {"en": "path/to/en_face.png", "jp": "path/to/jp_face.png",
                          "illust": "optional art for the illustration", "illust_crop": [x0, y0, x1, y1] or [y0, y1]}, ...}
paths are relative to faces.json; "jp" also feeds the illustration (spec illust_crop if --specs is given) unless
"illust" is given; a two-value illust_crop is a row range, the width follows the illustration's aspect ratio.

python patch_mod_faces.py MOD faces.json [--specs SPECS_DIR] [--dry-run PREVIEW_DIR]
The game must be closed.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'donor_modtool'))
import lpkg  # noqa: E402
import modtool  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def spec_crops(specs_dir):
    crops = {}
    for f in os.listdir(specs_dir or '.') if specs_dir else []:
        if f.endswith('.json'):
            d = json.load(open(os.path.join(specs_dir, f), encoding='utf-8'))
            if d.get('illust_crop'):
                crops[d['code']] = tuple(int(v) for v in d['illust_crop'].split(','))
    return crops


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mod')
    ap.add_argument('faces')
    ap.add_argument('--specs')
    ap.add_argument('--dry-run', metavar='PREVIEW_DIR')
    args = ap.parse_args()
    if not args.dry_run and b'vgdd2.exe' in subprocess.run(['tasklist'], capture_output=True).stdout.lower():
        sys.exit('Close the game first.')
    mod_dir = os.path.join(ROOT, 'Modding Stuff', 'output', 'test_mods', args.mod)
    index, pack = os.path.join(mod_dir, 'assets.lpkg'), os.path.join(mod_dir, 'assets.lpkg.0')
    arc = lpkg.Archive(mod_dir, index)
    arc.pack_path = lambda n: os.path.join(mod_dir, f'assets.lpkg.{n}')
    if arc.npacks != 1:
        sys.exit(f'{args.mod} has {arc.npacks} packs; this tool only appends to a single assets.lpkg.0')
    faces = json.load(open(args.faces, encoding='utf-8'))
    base = os.path.dirname(os.path.abspath(args.faces))
    crops = spec_crops(args.specs)
    jobs = []
    for code, f in faces.items():
        en = Image.open(os.path.join(base, f['en'])).convert('RGBA') if f.get('en') else None
        jp = Image.open(os.path.join(base, f['jp'])).convert('RGBA') if f.get('jp') else None
        il = Image.open(os.path.join(base, f['illust'])).convert('RGBA') if f.get('illust') else jp
        il_crop = tuple(f['illust_crop']) if f.get('illust_crop') else crops.get(code)
        textures = modtool.card_textures(arc, code)
        if not textures:
            sys.exit(f'{code}: no textures in {args.mod}')
        for path, e, kind in textures:
            is_en = path.startswith('language/en/')
            art = (en if is_en else jp) if kind == 'face' else il
            if art is None:
                continue
            raw = arc.read(e)
            original = modtool.decode(raw)
            crop = il_crop
            if crop and len(crop) == 2:                 # row range: centre a window of the mask's aspect ratio
                mb = original.getchannel('A').getbbox()
                y0, y1 = crop
                w = min(art.width, round((y1 - y0) * (mb[2] - mb[0]) / (mb[3] - mb[1])))
                x0 = (art.width - w) // 2
                crop = (x0, y0, x0 + w, y1)
            new = modtool.build_face(original, art) if kind == 'face' else modtool.build_illust(original, art, crop)
            name = raw[16:16 + 128].split(b'\0')[0].decode('ascii')
            data = modtool.renamed_texture(modtool.encode(raw, new), name)
            if arc.is_compressed(e):
                data = lpkg.lcd1_pack(data)
            jobs.append((e, data, path, new))
            print(code, path)
    if args.dry_run:
        os.makedirs(args.dry_run, exist_ok=True)
        for _, _, path, new in jobs:
            new.save(os.path.join(args.dry_run, path.replace('/', '_').replace('.tpc', '.png')))
        print('dry run:', len(jobs), 'textures previewed in', args.dry_run)
        return
    stamp = time.strftime('%Y%m%d_%H%M%S')
    backup = os.path.join(ROOT, 'Modding Stuff', 'output', 'backups', f'before_face_patch_{args.mod}_{stamp}')
    os.makedirs(backup)
    shutil.copyfile(index, os.path.join(backup, 'assets.lpkg'))
    size = os.path.getsize(pack)
    json.dump({'mod': args.mod, 'assets.lpkg.0 size before': size, 'faces': faces},
              open(os.path.join(backup, 'undo.json'), 'w', encoding='utf-8'), indent=1)
    arc.close()
    with open(pack, 'ab') as out:
        offset = size
        for e, data, _, _ in jobs:
            pad = (-offset) % 16
            out.write(b'\0' * pad)
            offset += pad
            out.write(data)
            e.pack, e.offset, e.size = 0, offset, len(data)
            offset += len(data)
    with open(index + '.tmp', 'wb') as f:
        f.write(arc.serialize_index())
    os.replace(index + '.tmp', index)
    print(len(jobs), 'textures patched; backup and undo info in', backup)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
