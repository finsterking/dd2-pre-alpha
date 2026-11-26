"""One-card fix on the tester-pack test game (author-way step 3, 2026-11-18), in place of an 8-10 minute reinstall:

  python -E -X utf8 fix_card.py CODE [--dry-run]

1. vgsim check of CODE in author mode (VGSIM_POOL=author: what is installed now; each ability forced once, as vgsim force)
2. our spec (sets/<set>/cards, as make_tester_addon converts it) -> the install folder's data/addon/cards/<CODE>.json,
   then ONLY that card is rebuilt into I:\\Dear Days 2 Author with the author's own modtool.build_card, set up the way
   addon_install.run_theirs_here sets it up (super: rows, race3, token rows); textures kept unless the art changed
3. the author's `status` + the vgsim check again

Saves: the sandbox profile only (USERPROFILE + --save-dir). Refuses while VGDD2.exe or another installer runs.
--dry-run: builds without writing anything into the game (and leaves the install folder's spec alone).
Limits: our own tester-pack cards only (data/addon/cards; not the author's cards, not addon/replace); the shareable pack zip
is not rebuilt (make_tester_addon.py does that); each fix appends the rewritten tables to the mod pack until a full reinstall.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
TESTER_DIR = Path(r"I:\Dear Days 2 Author Package\Tester Pack")
GAME = r"I:\Dear Days 2 Author"
PROFILE = os.path.join(GAME, "_sandbox_profile")
SAVE_DIR = os.path.join(PROFILE, "Saved Games", "VGDD2", "SAVELOAD")
INSTALL = max(TESTER_DIR.glob("*/Install - *"), key=lambda p: p.stat().st_mtime)
SOURCE = INSTALL / "source"
DATA = INSTALL / "data"
BUSY_EXE = ("vgdd2.exe", "install.exe", "install-addon.exe", "install-addon-full.exe")
BUSY_PY = ("fanmod_install", "addon_install", "modtool.py", "fix_card.py")


def busy():
    """Game / installers that must not run while we write the game folder (this run and its parents excluded).
    Only the program itself counts: a shell whose command line merely mentions VGDD2.exe is not the game."""
    out = subprocess.run(["powershell", "-NoProfile", "-c", "Get-CimInstance Win32_Process | % { \"$($_.ProcessId)`t$($_.ParentProcessId)`t$($_.Name)`t$($_.CommandLine)\" }"],
                         capture_output=True, text=True, errors="replace").stdout
    rows = [line.split("\t", 3) for line in out.splitlines() if line.count("\t") >= 3]
    mine, parent = {str(os.getpid())}, {r[0]: r[1] for r in rows}
    p = str(os.getpid())
    while p in parent and parent[p] not in mine:   # capped.py and the shell that started us
        p = parent[p]
        mine.add(p)
    return [f"{r[2]} {r[3][:100]}" for r in rows if r[0] not in mine and (
        r[2].lower() in BUSY_EXE or (r[2].lower().startswith("python") and any(b in r[3].lower() for b in BUSY_PY)))]


def vgsim_check(code):
    """Each ability of CODE forced once in a board built around it (vgsim force, one generated deck: ~2 s)."""
    script = (
        "import sys\nfrom vgsim import carddb as cdb, force, hunt\n"
        "db = cdb.load_db()\n"
        f"c = next((c for c in db['cards'].values() if c.code == {code!r}), None)\n"
        "if c is None: sys.exit('vgsim: card not in the author pool')\n"
        "hunt.mod_cards = lambda: {'fix': [c.id]}\n"   # generate() builds decks only around this card
        "decks, unc = hunt.generate(db)\n"
        "if not decks: sys.exit(f'vgsim: no deck can hold it: {unc}')\n"
        "bad = 0\n"
        "for ab in c.abilities:\n"
        "    if ab.kind == 0: continue\n"
        "    r = force.run_one(db, decks[0][1], c, ab, seed=c.id)\n"
        "    extra = r.get('gaps', []) + r.get('flags', []) + r.get('notes', [])[:3] + [r.get('error', '')]\n"
        "    bad += r['result'] in ('error', 'board failed', 'did not start', 'started, not finished') or bool(r.get('gaps'))\n"
        "    print(f'  vgsim {c.code} #{ab.index}: {r[\"result\"]}' + ''.join(f'; {x}' for x in extra if x))\n"
        "print(f'  vgsim: {len([a for a in c.abilities if a.kind])} abilities, {bad} failed / not implemented')\n")
    env = dict(os.environ, VGSIM_POOL="author")
    subprocess.run([sys.executable, "-E", "-X", "utf8", "-c", script], cwd=WORK / "tools", env=env)


def our_spec(code):
    """(path, spec, the set's specs by code) from the make_tester_addon SETS folders."""
    sys.path.insert(0, str(HERE))
    import make_tester_addon as mta
    for _label, dirs, _mod, _only in mta.SETS:
        found, specs = None, {}
        for d in dirs:
            for path in (WORK / "sets" / d / "cards").glob("**/*.json"):
                s = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(s, dict) and "code" in s:
                    specs[s["code"]] = s
                    if s["code"] == code:
                        found = (path, s)
        if found:
            return found[0], found[1], specs, mta
    sys.exit(f"{code}: not in any tester-pack set (make_tester_addon.SETS)")


def put_spec(code, dry_run):
    """Our spec, converted as make_tester_addon does, into the install folder. Returns True if it changed."""
    entry = next((c for c in json.loads((DATA / "package.json").read_text(encoding="utf-8"))["cards"] if c["code"] == code), None)
    if entry is None or not entry["spec"].startswith("addon/cards/"):
        sys.exit(f"{code}: not a tester-pack card in {DATA / 'package.json'} (author's cards / addon/replace: rebuild the pack)")
    target = DATA / entry["spec"]
    path, spec, specs, mta = our_spec(code)
    if spec["id"] != entry["id"]:
        sys.exit(f"{code}: our spec has id {spec['id']}, the install {entry['id']}: ids moved, rebuild the pack")
    conv = mta.convert(spec, specs)
    for ch in conv.get("choices") or []:
        ch.pop("label_ids", None)
    old = json.loads(target.read_text(encoding="utf-8"))
    for key in ("name_parts", "token"):          # the set's name parts ride on its first card; tokens come from mod.json
        if key in old:
            conv[key] = old[key]
    art_dir = target.parent / "art"
    for field in ("art", "art_jp"):
        if spec.get(field):
            src = (path.parent / spec[field]).resolve()
            jpg = art_dir / (src.stem + ".jpg")
            if not dry_run and (not jpg.exists() or src.stat().st_mtime > jpg.stat().st_mtime):
                from PIL import Image
                Image.open(src).convert("RGB").save(jpg, "JPEG", quality=mta.ART_JPEG_QUALITY)
                print(f"  art {jpg.name} written")
            conv[field] = "art/" + jpg.name
    rows_file = DATA / "addon" / "super_rows.json"
    rows = json.loads(rows_file.read_text(encoding="utf-8"))
    refs = [str(a.get("from", ""))[6:] for a in conv.get("abilities") or [] if str(a.get("from", "")).startswith("super:")]
    if any(r not in rows for r in refs):
        known = {}
        for f in (WORK / "sets").glob("*/_data/super_rows.json"):
            known.update(json.loads(f.read_text(encoding="utf-8")))
        if any(r not in known for r in refs if r not in rows):
            sys.exit(f"{code}: super: rows in no sets/*/_data/super_rows.json")
        rows.update({r: known[r] for r in refs})
        if not dry_run:
            rows_file.write_text(json.dumps(rows, sort_keys=True) + "\n", encoding="utf-8")
    if mta.abilities_without_from(conv):
        sys.exit(f"{code}: abilities {mta.abilities_without_from(conv)} have no \"from\" (the author's installer stops on them)")
    if conv == old:
        print(f"  spec {target.name}: unchanged")
        return False
    if not dry_run:
        target.write_text(json.dumps(conv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"  spec {target.name}: {'would change' if dry_run else 'updated'} "
          f"({', '.join(k for k in sorted(set(conv) | set(old)) if conv.get(k) != old.get(k))})")
    return True


def build(code, dry_run):
    """Runs in its own process (the install folder's source/ first on sys.path: tools/donor_modtool has an old modtool)."""
    sys.path.insert(0, str(SOURCE))
    import addon_install
    import aicards
    import fanmod_install
    import modtool
    modtool.RAW_STATS.setdefault("race3", (0x38, "I"))
    addon_install.super_rows_patch(modtool)
    addon_install.token_rows_patch(modtool, addon_install.load(addon_install.ADDON).get("token_rows", []))
    fanmod_install.setup(argparse.Namespace(game=GAME, save_dir=SAVE_DIR))
    card = next(c for c in fanmod_install.load_package()["cards"] if c["code"] == code)
    path = fanmod_install.spec_file(card)
    manifest = fanmod_install.load_manifest()
    old = manifest.get(code, {})
    if old.get("id") != card["id"]:
        sys.exit(f"{code}: installed as id {old.get('id')}, package says {card['id']}: run install-addon.bat")
    spec, ns = modtool.load_spec(path)
    key = fanmod_install.art_key(path, spec)
    ns.keep_art = old.get("art_key") == key     # an art fix renders the faces again
    modtool.SAVE_PREVIEWS = False
    if dry_run:
        arc, mod_pack = modtool.Archive(modtool.APP_DIR), None
    else:
        modtool.require_game_closed()
        arc, mod_pack = modtool.open_for_modding()
    pending, add = modtool.stage(arc)
    out, lines, new_id = modtool.build_card(arc, ns)
    if new_id != card["id"]:
        sys.exit(f"{code} was built with id {new_id}, expected {card['id']} (nothing written)")
    add(out)
    print("\n".join("  " + line for line in lines))
    print(f"  textures {'kept' if ns.keep_art else 'rendered again (art changed)'}; {len(pending)} files")
    if dry_run:
        print("  dry run: nothing written to the game")
        return
    modtool.commit(arc, mod_pack, list(pending.values()))
    manifest[code] = dict(old, art_key=key)    # keeps id / package for the next install-addon (in-place check)
    fanmod_install.save_manifest(manifest)
    ai = []
    try:                                       # the fan AI's card table is read from the installed rows (as cmd_install)
        aicards.write(modtool.Archive(modtool.APP_DIR), ai)
    except Exception as e:
        ai.append(f"ai cards   not written: {e}")
    print("\n".join("  " + line for line in ai))


def status():
    env = dict(os.environ, USERPROFILE=PROFILE)
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", str(SOURCE / "fanmod_install.py"), "status", "--game", GAME,
                        "--save-dir", SAVE_DIR, "--no-pause"], cwd=INSTALL, env=env, capture_output=True, text=True, errors="replace")
    keep = ("Cards installed", "Fan fighters", "Package files", "Engine", "Mod fingerprint", "PROBLEM", "Lobby")
    print("\n".join("  " + line for line in (r.stdout + r.stderr).splitlines() if line.startswith(keep)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--build", action="store_true", help=argparse.SUPPRESS)   # internal: step 2's game write
    args = ap.parse_args()
    if args.build:
        return build(args.code, args.dry_run)
    t0 = time.time()
    stamp = lambda what: print(f"[{time.time() - t0:5.0f} s] {what}", flush=True)
    others = busy()
    if others and not args.dry_run:
        sys.exit("Not now, still running:\n  " + "\n  ".join(others))
    print(f"{args.code}  (install folder: {INSTALL.name}; game: {GAME})")
    stamp("1. vgsim check (installed card)")
    vgsim_check(args.code)
    stamp("2. spec -> install folder")
    put_spec(args.code, args.dry_run)
    stamp("2. one-card build into the game")
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", __file__, args.code, "--build", *(["--dry-run"] if args.dry_run else [])],
                       env=dict(os.environ, USERPROFILE=PROFILE))
    if r.returncode:
        sys.exit(r.returncode)
    stamp("3. author status")
    status()
    stamp("3. vgsim check (rebuilt card)")
    vgsim_check(args.code)
    stamp("done")


if __name__ == "__main__":
    main()
