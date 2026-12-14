# PARKED 2026-11-28 (bug-desk-3): NOT SAFE as written. The signature uses the NEW donor (tex_code) and the CRC comes from
# the same stored bytes the hook reads, so a card whose donor changed but whose art did not would keep its OLD frame.
# Needs the previous release's {code: tex_code} (make_tester_addon -> addon.json) and the old donor in the signature;
# also try/except (SystemExit too), pristine closed in finally, and call it after run_theirs_here's patches.
def seed_texture_keep(args):
    """1.8.29 (bug-desk-3): add-ons up to 1.8.28 left his manifest without TextureKeep's signatures ("tex" / "tex_crc": our
    prebuilt textures skipped them), so his next full build renders every card again. Before that build, write them for each
    card whose art is unchanged, the way TextureKeep.hook() / built() compute them, from the textures in the current mod pack.
    Safe: TextureKeep re-checks the CRC of the bytes it reads, so a wrong seed only means that card is rendered."""
    sys.path.insert(0, SOURCE)
    import hashlib
    import zlib
    import fanmod_install
    import modtool
    game_arg = args[args.index('--game') + 1] if '--game' in args and args.index('--game') + 1 < len(args) else None
    game = fanmod_install.find_game(game_arg)
    if not game or not hasattr(fanmod_install, 'TextureKeep'):
        return 0
    dev = os.path.join(game, 'modding')
    modtool.set_home(dev if os.path.exists(os.path.join(dev, 'modtool.py')) else os.path.join(game, 'fanmod'), game)
    manifest = fanmod_install.load_manifest()
    if not manifest or 2 * sum(1 for m in manifest.values() if m.get('tex')) > len(manifest):
        return 0                    # a first install, or the signatures are there already
    arc = modtool.Archive(modtool.APP_DIR)
    pack = arc.npacks - 1
    path = arc.pack_path(pack)
    index = {(e.h1, e.h2): (e.offset, e.size) for e in arc.entries if e.pack == pack}
    arc.close()
    if not modtool.is_mod_pack(path):
        return 0
    pkg = load(PACKAGE)
    codes = {c['code'] for c in pkg['cards']}
    pristine = modtool.pristine_archive()
    seeded = 0
    with open(path, 'rb') as f:
        for card in pkg['cards']:
            m = manifest.get(card['code'])
            if not m or m.get('tex') or not os.path.exists(fanmod_install.spec_file(card)):
                continue
            spec_path = fanmod_install.spec_file(card)
            spec, ns = modtool.load_spec(spec_path)
            key = fanmod_install.art_key(spec_path, spec)
            tex_code = getattr(ns, 'texture_donor', None) or ns.donor
            if key != m.get('art_key') or tex_code in codes or '/' not in ns.code:
                continue            # new art, or a donor this build makes (its signature chains on it): rendered
            _, _, todo = modtool.texture_plan(pristine, ns)
            h, crc = hashlib.sha256(f'{key}|{tex_code}|game'.encode()), 0
            for p, e, kind, new_path in todo:
                h.update(f'|{p}|{new_path}|{kind}|{e.size}'.encode())
                at = index.get(tuple(modtool.path_hash(new_path)))
                if at is None:
                    break
                f.seek(at[0])
                data = f.read(at[1])
                if len(data) != at[1] or data[:4] not in (modtool.LCD1, modtool.NBF_MAGIC):
                    break
                crc = zlib.crc32(data, crc)
            else:
                if todo:
                    m.update(tex=h.hexdigest()[:24], tex_crc=crc)
                    seeded += 1
    pristine.close()
    if seeded:
        fanmod_install.save_manifest(manifest)
        print(f'Card pictures: {seeded} unchanged cards marked so the build reuses them from your last install')
    return seeded


