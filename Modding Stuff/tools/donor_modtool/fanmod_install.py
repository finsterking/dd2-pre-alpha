"""VGDD2 fan mod installer.

  install.exe              install (or update) the fan mod
  install.exe status       show what is installed and the mod fingerprint
  install.exe uninstall    remove the fan mod (cards, engine extension, lobby patch)

Builds the fan cards from this package's card specs and art on top of your own game
files, adds the fan fighters (converted from Dear Days 1, shipped in data/chars), installs
the engine extension (dinput8.dll) that adds the few mechanics the game does not have,
patches the online lobby tag so modded players only meet each other, and adds the cards
to save slot 0. Everything it changes is backed up first.
"""
import argparse
import contextlib
import datetime
import gc
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import time

FROZEN = getattr(sys, 'frozen', False)
PKG_DIR = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not FROZEN:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lobbypatch  # noqa: E402
import modtool  # noqa: E402
import savedata  # noqa: E402
import tbb  # noqa: E402
import comp  # noqa: E402
import fanchars  # noqa: E402
import decklib  # noqa: E402
from lpkg import path_hash  # noqa: E402

DATA = os.path.join(PKG_DIR, 'data')
BUNDLES = (0x8bb34a82, 0x5da7dd7e, 0x1603f5ef, 0x7054bb3c)  # en, jp, zh-hans, zh-hant table bundles
FREE_SPACE_FRESH = 1_500_000_000   # a full build writes ~0.7 GB (card art is most of it)
FREE_SPACE_UPDATE = 600_000_000


def chars_index(pkg):
    """The package's fan fighters (data/chars/chars.json), or None."""
    return os.path.join(DATA, pkg['chars']) if pkg.get('chars') else None


def chars_specs(pkg):
    return fanchars.load_export(chars_index(pkg))['specs'] if pkg.get('chars') else []


def chars_size(pkg):
    return os.path.getsize(os.path.join(os.path.dirname(chars_index(pkg)), 'chars.bin')) if pkg.get('chars') else 0


def load_package():
    return json.load(open(os.path.join(DATA, 'package.json'), encoding='utf-8'))


def spec_file(card):
    return os.path.join(DATA, card['spec'])


def load_patches(pkg):
    """The package's patches to real cards (cards/patches/*.json in the tool)."""
    return [modtool.load_patch(os.path.join(DATA, p)) for p in pkg.get('patches', [])]


def package_codes(pkg):
    """Every card code this package (or an earlier version of it) puts in the game."""
    return {c['code'] for c in pkg['cards']} | set(pkg.get('older_codes', []))


def package_ids(pkg):
    """{code: pinned card id} from the package's specs (works even after the cards are gone)."""
    return {c['code']: c['id'] for c in pkg['cards']}


# --- finding the game ---------------------------------------------------------

def steam_libraries():
    roots = []
    try:
        import winreg
        for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                          (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
            try:
                with winreg.OpenKey(hive, key) as k:
                    for value in ('SteamPath', 'InstallPath'):
                        try:
                            roots.append(winreg.QueryValueEx(k, value)[0])
                        except OSError:
                            pass
            except OSError:
                pass
    except ImportError:
        pass
    roots.append(r'C:\Program Files (x86)\Steam')
    libs = []
    for root in roots:
        vdf = os.path.join(root, 'steamapps', 'libraryfolders.vdf')
        libs.append(root)
        if os.path.exists(vdf):
            libs += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='replace').read())]
    return libs


def is_game(d):
    return d and os.path.exists(os.path.join(d, 'VGDD2.exe')) and os.path.exists(os.path.join(d, 'app', 'data.lpkg'))


def find_game(arg):
    if arg:
        return arg if is_game(arg) else None
    d = PKG_DIR
    for _ in range(4):  # package extracted inside the game folder
        if is_game(d):
            return d
        d = os.path.dirname(d)
    for lib in steam_libraries():
        cand = os.path.join(lib, 'steamapps', 'common', 'VGDD2')
        if is_game(cand):
            return cand
    return None


def setup(args):
    game = find_game(args.game)
    if not game:
        sys.exit('Could not find Cardfight!! Vanguard Dear Days 2. Run again with --game "<folder with VGDD2.exe>".')
    dev = os.path.join(game, 'modding')
    home = dev if os.path.exists(os.path.join(dev, 'modtool.py')) else os.path.join(game, 'fanmod')
    modtool.set_home(home, game)
    if args.save_dir:
        savedata.SAVE_DIR = args.save_dir
    return game, home


def is_dev(home):
    """The game folder has the modding tools (the mod author's own install): never wipe the mod pack."""
    return os.path.basename(home) != 'fanmod'


IGNORE_RUNNING = False  # test-only: installing into a copy of the game while the real one runs


def game_closed():
    if not IGNORE_RUNNING and modtool.game_running():
        sys.exit('VGDD2 is running. Close the game, then run this again.')


def version_label(version):
    """'DZ-BT09.1.0' (<latest booster>.<major>.<minor>) or 'v17' (old numbered packages)."""
    return f'v{version}' if isinstance(version, int) else str(version)


def load_manifest():
    return json.load(open(modtool.MANIFEST, encoding='utf-8')) if os.path.exists(modtool.MANIFEST) else {}


def save_manifest(manifest):
    with open(modtool.MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)


ART_BUILD = 'faces-2'   # bump when the way card textures are rendered changes (forces a re-render)


def art_key(spec_path, spec):
    """Hash of everything a card's textures are rendered from: an in-place update keeps the card's textures
    only when this is the one recorded at the last install (v16 kept old single-image faces otherwise)."""
    h = hashlib.sha256(ART_BUILD.encode())
    for key in ('art', 'art_jp', 'illust_art'):
        if spec.get(key):
            with open(os.path.join(os.path.dirname(spec_path), spec[key]), 'rb') as f:
                h.update(key.encode() + hashlib.sha256(f.read()).digest())
    h.update(str(spec.get('illust_crop')).encode())
    return h.hexdigest()[:16]


def restore_pristine():
    """Put the unmodded index back and delete the mod pack. Only for package-only installs, where
    everything in the mod pack came from this package."""
    gc.collect()  # release any pack file still open
    cur = modtool.Archive(modtool.APP_DIR)
    index_path, modded = cur.index_path, modtool.is_mod_pack(cur.pack_path(cur.npacks - 1))
    cur.close()
    if modded:
        if not os.path.exists(modtool.BACKUP_INDEX):
            sys.exit(f'The game files are modded but the backup {modtool.BACKUP_INDEX} is missing. '
                     'Use Steam "Verify integrity of game files", then run this again.')
        shutil.copyfile(modtool.BACKUP_INDEX, index_path)
    pristine = modtool.Archive(modtool.APP_DIR)
    leftover = pristine.pack_path(pristine.npacks)
    pristine.close()
    if modtool.is_mod_pack(leftover):
        os.remove(leftover)
    return modded


def backup_save(paths):
    backup = os.path.join(modtool.SAVE_BACKUP_DIR, datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    os.makedirs(backup, exist_ok=True)
    for p in paths:
        if os.path.exists(p):
            shutil.copy2(p, backup)
    return backup


# --- engine extension ---------------------------------------------------------

def engine_source(pkg):
    return os.path.join(DATA, pkg['engine']) if pkg.get('engine') else None


def engine_id():
    """Short hash of the engine DLL in the game folder ('none' / 'foreign' otherwise)."""
    dll = modtool.game_dll()
    if not os.path.exists(dll):
        return 'none'
    if not modtool.is_engine_dll(dll):
        return 'foreign'
    return hashlib.sha256(open(dll, 'rb').read()).hexdigest()[:12]


# --- fingerprint --------------------------------------------------------------

def card_ids(arc, pkg):
    codes = {modtool.card_code_of(r): modtool.card_id_of(r) for r in modtool.master_rows(arc)}
    return {c['code']: codes.get(c['code']) for c in pkg['cards']}


def fingerprint(arc, pkg, exe_state):
    """Hash of everything that must match between players: the fan cards' stats, ability rows
    (whichever table holds them), card text, name parts, choice rows and labels, token-table rows
    holding fan cards (markers), the engine DLL
    and the lobby patch. Also checks the COMP bundles carry the modded tables. Returns (code, problems)."""
    h = hashlib.sha256()
    problems = []
    ids = card_ids(arc, pkg)
    h.update(f'{pkg["tag"]}:{exe_state}:{engine_id()}'.encode())
    master = {modtool.card_id_of(r): r for r in modtool.master_rows(arc)}
    want = {cid for cid in ids.values() if cid is not None}
    all_ids = {modtool.card_code_of(r): modtool.card_id_of(r) for r in modtool.master_rows(arc)}
    patch_ids = {c: all_ids.get(c) for p in load_patches(pkg) for c in p['cards']}
    want |= {i for i in patch_ids.values() if i is not None}
    rows = {}
    for _, e in modtool.ability_tables(arc):
        for r in tbb.Tbb(arc.read(e)).sections[0].rows:
            if modtool.card_id_of(r) in want:
                rows.setdefault(modtool.card_id_of(r), []).append(r)
    texts = {lang: tbb.Tbb(arc.read(arc.by_h1(h1))) for lang, h1 in modtool.TEXT_TABLES.items()}
    choice_rows = {}
    for r in tbb.Tbb(arc.read(arc.by_path(modtool.CHOICE_TABLE))).sections[0].rows:
        if modtool.card_id_of(r) in want:
            choice_rows.setdefault(modtool.card_id_of(r), []).append(r)
    labels = {lang: tbb.Tbb(arc.read(arc.by_path(p))).sections[0] for lang, p in modtool.CHOICE_TEXT.items()}
    for code, cid in sorted(ids.items()):
        if cid is None:
            problems.append(f'{code} is not installed')
            continue
        h.update(code.encode() + master[cid])
        for r in sorted(rows.get(cid, []), key=lambda r: struct.unpack_from('<I', r, 4)[0]):
            h.update(r)
        for lang in sorted(texts):
            for k, sec in enumerate(texts[lang].sections[:modtool.NAME_PART_COLUMN]):
                if isinstance(sec, tbb.Mtbl):
                    h.update(f'{lang}{k}:{sec.get(cid)}'.encode('utf-8'))
        for r in sorted(choice_rows.get(cid, [])):
            h.update(r)
            for i in struct.unpack_from('<4H', r, 20):
                for lang in sorted(labels):
                    if i:
                        h.update(f'{lang}{i}:{labels[lang].get(i)}'.encode('utf-8'))
    for code, cid in sorted(patch_ids.items()):  # real cards changed by the package's patches
        if cid is None:
            problems.append(f'{code} (patched) is not in the game')
            continue
        h.update(f'patch {code}'.encode())
        for r in sorted(rows.get(cid, []), key=lambda r: struct.unpack_from('<I', r, 4)[0]):
            h.update(r)
        for r in sorted(choice_rows.get(cid, [])):
            h.update(r)
            for i in struct.unpack_from('<4H', r, 20):
                for lang in sorted(labels):
                    if i:
                        h.update(f'{lang}{i}:{labels[lang].get(i)}'.encode('utf-8'))
    tok = arc.by_path(modtool.TOKEN_TABLE)  # marker cards each fight creates (the package's Bomb rows)
    if tok is not None:
        for r in tbb.Tbb(arc.read(tok)).sections[0].rows:
            if any(struct.unpack_from('<I', r, 4 + 16 * i)[0] in want for i in range(modtool.TOKEN_ENTRIES)):
                h.update(b'token' + r)
    for lang in sorted(texts):  # name parts added by mods ("X" in its card name)
        sec = texts[lang].sections[modtool.NAME_PART_COLUMN]
        for pid in range(modtool.GAME_NAME_PARTS, sec.first + len(sec.strings)):
            h.update(f'{lang}p{pid}:{sec.get(pid)}'.encode('utf-8'))
    last = arc.npacks - 1
    for b in BUNDLES:  # the game reads the card list and text from these, not the loose tables
        for name, content in comp.Bundle(arc.read(arc.by_h1(b))).members:
            e = arc.by_h1(path_hash(name)[0])
            if e is not None and e.pack == last and arc.read(e) != bytes(content):
                problems.append(f'table bundle {b:08x}: {name} is out of date')
    if pkg.get('chars'):  # fan fighters: who can be picked / met online, their voice and lip-sync tables
        h.update(b'fan fighters')
        problems += fanchars.fingerprint_update(h, arc, chars_specs(pkg))
    if engine_id() in ('none', 'foreign'):
        problems.append('the engine extension (dinput8.dll) is not installed')
    code = h.hexdigest()[:8].upper()
    return f'{code[:4]}-{code[4:]}', problems


# --- Deck Bank ------------------------------------------------------------------

def import_deckbank(game, save_file):
    """Decks of the Deck Bank mod (<game>\\deckbank\\bank_N.bin) into the engine's deck library (see decklib)."""
    lib = os.path.join(decklib.library_dir(savedata.SAVE_DIR), 'library.bin')
    try:
        r = decklib.import_deckbank(game, save_file, lib)
    except (ValueError, OSError) as e:
        print(f'Deck Bank: decks not imported ({e}); the deck library was left as it is.')
        return
    if r is None:
        return
    if r.get('error'):
        print(f'Deck Bank: decks not imported yet ({r["error"]}).')
        return
    banks = ', '.join(f'{a} from "{label}"' for _, label, a in r['per_bank'] if a)
    if r['added']:
        print(f'Deck Bank: {r["added"]} decks from {r["banks"]} banks added to the deck library ({banks}); '
              f'{r["skipped"]} skipped (already there, or older copies of decks in your save). '
              'The deckbank folder was not changed.')
    else:
        print(f'Deck Bank: nothing new to add from its {r["banks"]} banks (already in the deck library).')


# --- commands -------------------------------------------------------------------

def cmd_install(args):
    game, home = setup(args)
    game_closed()
    pkg = load_package()
    tag = pkg['tag'].encode('ascii')
    print(f'{pkg["name"]} {version_label(pkg["version"])} ({len(pkg["cards"])} cards)\nGame: {game}\n')
    exe = lobbypatch.Exe(modtool.EXE_PATH)
    state = exe.state(tag)
    if state not in ('original', 'tag only', 'patched', 'older tag'):
        sys.exit(f'VGDD2.exe: {state}. This package needs the Steam ver.1.7.2 build.')
    dll = modtool.game_dll()
    if os.path.exists(dll) and not modtool.is_engine_dll(dll):
        if decklib.deckbank_banks(game):
            sys.exit(f'The game folder has the Deck Bank mod\'s dinput8.dll:\n  {dll}\n'
                     'Deck Bank and this package cannot run together (both are a dinput8.dll, and both manage your '
                     'decks). Delete or move that dinput8.dll out of the game folder (Deck Bank\'s own uninstall '
                     'step), then run install again: it copies the decks of every Deck Bank bank into the deck '
                     'library (duplicates skipped; the deckbank folder is not changed).')
        sys.exit(f'The game folder already has a dinput8.dll from another mod:\n  {dll}\n'
                 'This package needs its own dinput8.dll (the engine extension). Move the other one '
                 'out of the game folder, then run install again.')
    manifest = load_manifest()
    codes = package_codes(pkg)
    fresh = not is_dev(home) and all(c in codes for c in manifest)
    need = (FREE_SPACE_FRESH if fresh else FREE_SPACE_UPDATE) + chars_size(pkg)
    if shutil.disk_usage(game).free < need:
        sys.exit(f'Not enough free disk space on the game drive: need {need / 1e9:.1f} GB.')
    exe_backup = os.path.join(home, 'backup', 'VGDD2.exe.before-fanmod')
    if not os.path.exists(exe_backup):
        shutil.copy2(modtool.EXE_PATH, exe_backup)

    # Package-only installs are rebuilt from the unmodded game files every time, so an update
    # or a reinstall ends up byte-identical to a first install (and the mod pack never grows).
    if fresh and restore_pristine():
        print('Previous version removed (rebuilding from your original game files)')
    log_path = os.path.join(home, 'install.log')
    con = sys.stdout
    started = time.time()
    modtool.SAVE_PREVIEWS = False  # nobody looks at the PNG previews on a friend's PC (~8% of the build)
    arc, mod_pack = modtool.open_for_modding()
    pending, add = modtool.stage(arc)
    art_keys = {}
    with open(log_path, 'w', encoding='utf-8') as log, contextlib.redirect_stdout(log):
        for n, card in enumerate(pkg['cards'], 1):
            con.write(f'\rBuilding cards: {n}/{len(pkg["cards"])}  ')
            con.flush()
            spec, ns = modtool.load_spec(spec_file(card))
            art_keys[card['code']] = art_key(spec_file(card), spec)
            # updating in place: keep the textures already in the game only if they were rendered from the same art
            ns.keep_art = not fresh and manifest.get(card['code'], {}).get('art_key') == art_keys[card['code']]
            out, lines, new_id = modtool.build_card(arc, ns, modtool.Image.open(ns.image).convert('RGBA'))
            add(out)
            if new_id != card['id']:
                sys.exit(f'{card["code"]} was built with id {new_id}, expected {card["id"]}')
            print(f'--- {spec["code"]} (id {new_id}) {spec["name"]}')
            print('\n'.join(lines))
        icons = modtool.load_icons(os.path.join(DATA, pkg['icons'])) if pkg.get('icons') else []
        if icons:
            add(modtool.icon_updates(arc, icons))
            print(f'icons      {len(icons)} card-text badge(s): ' + ', '.join(f'{{i:{c}}} {n}' for c, n, _ in icons))
        packs = modtool.load_packs(os.path.join(DATA, pkg['packs'])) if pkg.get('packs') else []
        if packs:                       # after the cards: the tiles list the installed card ids
            pack_lines = []
            add(modtool.pack_updates(arc, packs, pack_lines))
            print('\n'.join(pack_lines))
        for patch in load_patches(pkg):
            lines = []
            add(modtool.patch_updates(arc, patch, lines))
            print(f'patch      {patch["name"]}')
            print('\n'.join(lines))
        if pkg.get('text_fixes'):       # typos in the game's own English text
            lines = []
            add(modtool.text_fix_updates(arc, modtool.load_text_fixes(os.path.join(DATA, pkg['text_fixes'])), lines))
            print('\n'.join(lines))
        fighters = chars_specs(pkg)
        if fighters:
            con.write(f'\rAdding {len(fighters)} fan fighters...           ')
            con.flush()
            lines = []
            add(fanchars.export_updates(arc, chars_index(pkg), lines))
            print('--- fan fighters')
            print('\n'.join(lines))
        con.write(f'\rWriting game files ({len(pending)} files)...      ')
        con.flush()
        modtool.commit(arc, mod_pack, list(pending.values()))
    pending.clear()  # drops the views of the fighters' file (data/chars/chars.bin)
    extra = f' and {len(fighters)} fighters' if fighters else ''
    con.write(f'\rInstalled {len(pkg["cards"])} cards{extra} in {time.time() - started:.0f} s (details: {log_path})\n')
    for card in pkg['cards']:
        manifest[card['code']] = dict(manifest.get(card['code'], {}), id=card['id'], name=card['name'],
                                      package=f'{pkg["name"]} {version_label(pkg["version"])}', art_key=art_keys[card['code']])
    save_manifest(manifest)

    if state != 'patched':
        exe.apply(tag)
        exe.save()
    print(f'Online lobby tag: {pkg["tag"]} (you will only meet players with this same package)')
    print('Online search: worldwide (rooms from every region are listed, not just yours)')
    src = engine_source(pkg)
    if src:
        shutil.copyfile(src, dll)
        print('Engine extension: installed (dinput8.dll in the game folder)')

    save_file = savedata.save_paths(0)[0]
    wanted = {c['code']: c['copies'] for c in pkg['cards'] if c.get('copies')}
    if wanted and os.path.exists(save_file):
        modtool.give_copies_many(wanted)
        print(f'Collection: {len(wanted)} cards x4 added to save slot 0 (previous save backed up in {home}\\backup\\save)')
    elif wanted:
        print('No save file yet: start the game once, save, close it, and run install again to get the cards.')
    print('Where to find them: see CARDS.txt (deck builder: filter by nation and grade; vintage cards by clan)')
    if fighters:
        print(f'Fan fighters: {", ".join(s["name"]["en"] for s in fighters)} (see README.txt)')
    import_deckbank(game, save_file)
    arc = modtool.Archive(modtool.APP_DIR)
    fp, problems = fingerprint(arc, pkg, lobbypatch.Exe(modtool.EXE_PATH).state(tag))
    print(f'\nMod fingerprint: {fp}   (compare with your friend: it must be the same)')
    for p in problems:
        print('PROBLEM:', p)


def cmd_status(args):
    game, home = setup(args)
    pkg = load_package()
    tag = pkg['tag'].encode('ascii')
    arc = modtool.Archive(modtool.APP_DIR)
    state = lobbypatch.Exe(modtool.EXE_PATH).state(tag)
    ids = card_ids(arc, pkg)
    print(f'{pkg["name"]} {version_label(pkg["version"])}\nGame: {game}\nLobby tag: {state}')
    print(f'Engine extension: {modtool.engine_state(engine_source(pkg) or "")}')
    print(f'Cards installed: {sum(1 for i in ids.values() if i)}/{len(ids)}')
    if pkg.get('chars'):
        specs = chars_specs(pkg)
        print(f'Fan fighters installed: {fanchars.installed_count(arc, specs)}/{len(specs)}')
    fp, problems = fingerprint(arc, pkg, state)
    print(f'Mod fingerprint: {fp}')
    for p in problems:
        print('PROBLEM:', p)


def cmd_uninstall(args):
    game, home = setup(args)
    game_closed()
    pkg = load_package()
    tag = pkg['tag'].encode('ascii')
    ids = package_ids(pkg)
    codes = package_codes(pkg)
    save_file = savedata.save_paths(0)[0]
    if os.path.exists(save_file) and not args.force:
        save = savedata.SaveFile(save_file)
        used = [c for c, i in ids.items() if save.card_references(i)]
        if used:
            more = f' and {len(used) - 5} more' if len(used) > 5 else ''
            sys.exit(f'{", ".join(used[:5])}{more} still in one of your decks. Take the fan cards out of every '
                     'deck in the game first (or run with --force).')
    manifest = load_manifest()
    mine = [c for c in manifest if c in codes]
    if not is_dev(home) and len(mine) == len(manifest):
        if restore_pristine():
            print('Game files restored from the backup')
    elif mine:
        arc, mod_pack = modtool.open_for_modding()
        pending, add = modtool.stage(arc)
        with open(os.path.join(home, 'uninstall.log'), 'w', encoding='utf-8') as log, contextlib.redirect_stdout(log):
            for code in mine:
                if any(modtool.card_code_of(r) == code for r in modtool.master_rows(arc)):
                    out, lines, cid = modtool.removal_updates(arc, code)
                    add(out)
                    print('\n'.join(lines))
            if pkg.get('icons'):
                add(modtool.icon_updates(arc, []))      # the unmodded card-text atlas
            if pkg.get('packs'):                        # the unmodded pack tables, logos dropped
                loaded = modtool.load_packs(os.path.join(DATA, pkg['packs']))
                codes = [p['code'] for p in loaded] + [d['code'] for d in getattr(loaded, 'decks', ())]
                add(modtool.pack_updates(arc, [], remove_codes=codes))   # also drops the shop decks' recipes/art
            for patch in load_patches(pkg):
                add(modtool.unpatch_updates(arc, patch))  # the patched real cards as they were
            if pkg.get('text_fixes'):                   # the game's original text
                add(modtool.text_fix_updates(arc, modtool.load_text_fixes(os.path.join(DATA, pkg['text_fixes'])),
                                             remove=True))
            if pkg.get('chars'):                        # fighter files dropped, their tables unmodded
                lines = []
                add(fanchars.removal(arc, lines, chars_specs(pkg)))
                print('\n'.join(lines))
            modtool.commit(arc, mod_pack, list(pending.values()))
        print(f'Removed {len(mine)} cards from the game files')
    for code in mine:
        manifest.pop(code, None)
    save_manifest(manifest)
    exe = lobbypatch.Exe(modtool.EXE_PATH)
    if exe.state(tag) in ('patched', 'tag only', 'older tag'):
        exe.revert()
        exe.save()
        print('Online lobby tag and search restored to the original game')
    dll = modtool.game_dll()
    if os.path.exists(dll) and modtool.is_engine_dll(dll):
        os.remove(dll)
        engine_log = os.path.join(game, 'vgdd2_engine.log')
        if os.path.exists(engine_log):
            os.remove(engine_log)
        print('Engine extension removed')
    if os.path.exists(save_file):
        save = savedata.SaveFile(save_file)
        if any([save.remove_card(i) for i in ids.values()]):
            paths = savedata.save_paths(0)
            backup = backup_save(paths)
            data = save.to_bytes()
            for p in paths:
                with open(p + '.tmp', 'wb') as f:
                    f.write(data)
                os.replace(p + '.tmp', p)
            print(f'Removed the fan cards from your collection (previous save backed up to {backup})')
    print('Uninstalled.')


def main():
    sys.stdout.reconfigure(errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('command', nargs='?', default='install', choices=['install', 'status', 'uninstall'])
    p.add_argument('--game', help='game folder (the one with VGDD2.exe); found automatically if omitted')
    p.add_argument('--save-dir', help=argparse.SUPPRESS)
    p.add_argument('--force', action='store_true', help='uninstall even if a fan card is still in a deck')
    p.add_argument('--no-pause', action='store_true', help=argparse.SUPPRESS)
    p.add_argument('--ignore-running', action='store_true', help=argparse.SUPPRESS)
    args = p.parse_args()
    global IGNORE_RUNNING
    IGNORE_RUNNING = args.ignore_running
    try:
        {'install': cmd_install, 'status': cmd_status, 'uninstall': cmd_uninstall}[args.command](args)
    except SystemExit as e:
        if e.code not in (None, 0):
            print(f'\n{e.code}' if isinstance(e.code, str) else '')
            code = 1
        else:
            code = 0
        if FROZEN and not args.no_pause:
            input('\nPress Enter to close.')
        sys.exit(code)
    if FROZEN and not args.no_pause:
        input('\nPress Enter to close.')


if __name__ == '__main__':
    main()
