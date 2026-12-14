r"""One-card fix on Tristen's play install (I:\Dear Days 2 Author) in place of a whole pack + install (2026-11-18; G sets,
the pack's own per-card steps and the installer's own setup 2026-12-07):

  python -E -X utf8 fix_card.py CODE [--dry-run]
  python -E -X utf8 fix_card.py --parity          every shipped add-on card converted again = the frozen pack? (no game access)

1. vgsim check of CODE in author mode (VGSIM_POOL=author: what is installed now; each ability forced once, as vgsim force)
2. our spec -> the install folder's data/addon/cards/<CODE>.json through make_tester_addon.card_conv, the pack's own per-card
   steps (badge shift, name part / race remaps, Legion heart row, end-of-turn rows, GB / Counter Charge pins, super: rows),
   with the env the pack was built with (Tristen's Install/build_env_<version>.json, written by make_tester_addon.py);
   the set's BUILT mod must be newer than the spec (the remaps and pins read its rows): rebuild the set first
3. ONLY that card is rebuilt into the game with the author's modtool.build_card, inside addon_install.run_theirs_here (the
   installer's own setup: badge widths, super / token rows, pair lookup, bundle map, atlas + nav limits); textures kept
   unless the art changed; prints how many rebuilt files are byte-identical to the installed ones (unchanged card = all)
4. the author's `status` + the vgsim check again

Saves: the sandbox profile only (USERPROFILE + --save-dir). Refuses while VGDD2.exe or another installer runs (not --dry-run).
--dry-run: builds the NEW spec (a _dry_ copy beside it, removed after) without writing the game or the install folder's spec.
Limits: our own add-on cards only (data/addon/cards; not the author's cards, not addon/replace, not flip faces: Gyze's back);
a card whose rows need a newer engine than the installed one (new action / event numbers, e.g. Heritage's 1955 before vt126)
waits for the pack (the vgsim checks gate on the installed engine's markers and show it);
the shareable pack zip is not rebuilt (the next pack picks the fix up from source); each fix appends the rewritten tables
to the mod pack until a full reinstall.
"""
import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
TT = Path(r"I:\Dear Days 2 Author Package\Tester Pack\Tristen's Install")   # I: is Tristen's pack, never the testers'
GAME = r"I:\Dear Days 2 Author"
PROFILE = os.path.join(GAME, "_sandbox_profile")
SAVE_DIR = os.path.join(PROFILE, "Saved Games", "VGDD2", "SAVELOAD")


def find_install():
    """(merged package folder, pack version) of what I: runs. Since 1.8.54-T the user installs from the author's package folder
    and tidies the 'Install - *' folders away, and later testers / Kaleb runs merge THEIR add-on into that same folder, so a path
    is no proof: the folder must hold the frozen -T pack's addon.json byte for byte and I:'s installed card count. Looked at:
    I:'s package_folder, the other folders beside it (newest first), then old 'Install - *' folders."""
    ini = Path(GAME, "vgdd2_version.ini").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"vintage add-on ([\d.]+)", ini)
    if not m:
        sys.exit(f"{GAME}\\vgdd2_version.ini names no vintage add-on: nothing to fix in place")
    ver = m.group(1) + "-T"                                                # I: is Tristen's pack, never the testers'
    frozen = TT / f"VGDD2-Vintage-Addon-{ver}" / "data" / "addon" / "addon.json"
    if not frozen.exists():
        sys.exit(f"{frozen} missing: the {ver} pack as built (unzip its zip in {TT})")
    want = frozen.read_bytes()
    n = len(json.loads(Path(GAME, "fanmod", "custom_cards.json").read_text(encoding="utf-8")))
    pf = re.search(r"^package_folder\s*=\s*(.+?)\s*$", ini, re.M)
    first = [Path(pf.group(1))] if pf else []
    newest = lambda ps: sorted(ps, key=lambda p: p.stat().st_mtime, reverse=True)   # noqa: E731
    near = newest(p for f in first if f.parent.is_dir() for p in f.parent.iterdir() if p.is_dir() and p != f)
    for c in first + near + newest(TT.glob("Install - *")):
        a, pj = c / "data" / "addon" / "addon.json", c / "data" / "package.json"
        if a.exists() and pj.exists() and a.read_bytes() == want \
                and len(json.loads(pj.read_text(encoding="utf-8"))["cards"]) == n:
            return c, ver
    sys.exit(f"fix_card: no package folder holds the installed {ver} ({n} cards, addon.json = {frozen}); looked at "
             + ", ".join(str(c) for c in first + near) + ". Rebuild the card into the next pack instead")


INSTALL, VER = find_install()                                              # e.g. ...\VGDD2-Fan-Mod-DZ-BT13.5.5-T, "1.8.54-T"
BUILD_ENV = TT / f"build_env_{VER}.json"
FROZEN = TT / f"VGDD2-Vintage-Addon-{VER}" / "data"                        # the pack as built (fix_card never writes it)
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


class Packer:
    """make_tester_addon with the env the installed pack was built with (it reads VGDD2_ADDON_* at import), and what its
    card_conv needs per set: built rows, tokens, badge map, super: rows."""

    def __init__(self):
        if not BUILD_ENV.exists():
            sys.exit(f"{BUILD_ENV} missing: make_tester_addon.py writes it with each pack")
        be = json.loads(BUILD_ENV.read_text(encoding="utf-8"))
        for k in [k for k in os.environ if k.startswith("VGDD2_ADDON_")]:
            del os.environ[k]
        os.environ.update(be["env"])
        sys.path.insert(0, str(HERE))
        import make_tester_addon as mta
        self.mta = mta
        self.badge_map = mta.badges_of(Path(be["author"]))[0]
        self.super_all = {}
        for f in (WORK / "sets").glob("*/_data/super_rows.json"):
            self.super_all.update(json.loads(f.read_text(encoding="utf-8")))
        self.rows = {}
        self.cards = {}                   # code -> (spec path, spec, the set's specs, mod): the first set that builds it
        for _label, dirs, mod, only in mta.SETS:
            with contextlib.redirect_stdout(io.StringIO()):   # mod_dir names its test_mods picks
                d = mta.mod_dir(mod)
            built = {c["card_number"] for c in json.loads((d / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
            set_specs, paths = {}, []
            for sd in dirs:
                for path in sorted((WORK / "sets" / sd / "cards").glob("**/*.json")):
                    s = json.loads(path.read_text(encoding="utf-8"))
                    if isinstance(s, dict) and "code" in s:
                        set_specs[s["code"]] = s
                        paths.append((path, s))
            for path, s in paths:
                if s["code"] in built and (not only or s["code"] in only):
                    self.cards.setdefault(s["code"], (path, s, set_specs, mod))

    def mod_rows(self, mod):
        if mod not in self.rows:
            with contextlib.redirect_stdout(io.StringIO()):
                d = self.mta.mod_dir(mod)
                rows, raw = self.mta.built_rows_of(mod)
            info = json.loads((d / "mod.json").read_text(encoding="utf-8-sig"))
            self.rows[mod] = dict(dir=d, rows=rows, raw=raw, tokens={t["card_id"]: t for t in info.get("tokens") or []},
                                  mtime=(d / "compiled" / "ability_rows.bin").stat().st_mtime)
        return self.rows[mod]

    def undeclared_parts(self, mod):
        """Name parts the set's built mod declares that no installed spec declares: a new part (G-CHB01 / G-FC04 534 Blademaster,
        2026-12-07) needs a pack, a one-card fix carries the installed name parts only (an undeclared part = a null name)."""
        if not hasattr(self, "declared"):
            self.declared = set()
            for c in json.loads((DATA / "package.json").read_text(encoding="utf-8"))["cards"]:
                f = DATA / c["spec"]
                if f.exists():
                    self.declared |= set(json.loads(f.read_text(encoding="utf-8")).get("name_parts") or {})
        with contextlib.redirect_stdout(io.StringIO()):
            d = self.mta.mod_dir(mod)
        parts = json.loads((d / "mod.json").read_text(encoding="utf-8-sig")).get("name_parts") or {}
        return sorted({str(self.mta.PART_REMAP.get(int(k), int(k))) for k in parts} - self.declared, key=int)

    def conv(self, code, shipped):
        """CODE as the pack makes it: (conv, problems, stale, super_used, spec path, spec), or None for a card in no pack set.
        shipped = the card's JSON as installed: its name parts (the set's ride on its first card) are kept."""
        if code not in self.cards:
            return None
        path, spec, set_specs, mod = self.cards[code]
        m = self.mod_rows(mod)
        problems, part_moves, super_used = [], [], {}
        conv = self.mta.card_conv(spec, mod, set_specs, m["rows"], m["raw"], m["tokens"], self.badge_map, self.super_all,
                                  super_used, problems, part_moves)
        if shipped.get("name_parts"):
            conv["name_parts"] = {**shipped["name_parts"], **(conv.get("name_parts") or {})}
        for field in ("art", "art_jp"):
            if spec.get(field):
                src = (path.parent / spec[field]).resolve()
                if not src.exists():
                    problems.append(f"{code}: missing art {src}")
                conv[field] = "art/" + src.stem + ".jpg"
        stale = path.stat().st_mtime > m["mtime"] and f"{path.name} is newer than {mod}'s built rows in {m['dir']}"
        return conv, problems, stale, super_used, path, spec


def put_spec(code, dry_run, packer):
    """Our spec, converted as the pack does, into the install folder (dry run: a _dry_ copy). Returns the spec file to build."""
    entry = next((c for c in json.loads((DATA / "package.json").read_text(encoding="utf-8"))["cards"] if c["code"] == code), None)
    if entry is None or not entry["spec"].startswith("addon/cards/"):
        sys.exit(f"{code}: not an add-on card in {DATA / 'package.json'} (author's cards / addon/replace: rebuild the pack)")
    target = DATA / entry["spec"]
    old = json.loads(target.read_text(encoding="utf-8"))
    r = packer.conv(code, old)
    if r is None:
        sys.exit(f"{code}: in no make_tester_addon.SETS set that builds it (a flip face?): rebuild the pack")
    conv, problems, stale, super_used, path, spec = r
    if spec["id"] != entry["id"]:
        sys.exit(f"{code}: our spec has id {spec['id']}, the install {entry['id']}: ids moved, rebuild the pack")
    if stale:
        sys.exit(f"{code}: {stale}: rebuild the set first (its rows feed the remaps and pins)")
    new_parts = packer.undeclared_parts(packer.cards[code][3])
    if new_parts:
        sys.exit(f"{code}: its set declares name parts the install lacks ({', '.join(new_parts)}): that needs a pack")
    if problems:
        sys.exit("\n".join(f"  {p}" for p in problems))
    art_dir = target.parent / "art"
    for field in ("art", "art_jp"):
        if spec.get(field):
            src = (path.parent / spec[field]).resolve()
            jpg = art_dir / (src.stem + ".jpg")
            if not jpg.exists() or src.stat().st_mtime > jpg.stat().st_mtime:
                if dry_run:
                    print(f"  art {jpg.name} would be written (the dry build uses the installed picture)")
                else:
                    from PIL import Image
                    Image.open(src).convert("RGB").save(jpg, "JPEG", quality=packer.mta.ART_JPEG_QUALITY)
                    print(f"  art {jpg.name} written")
    rows_file = DATA / "addon" / "super_rows.json"
    rows = json.loads(rows_file.read_text(encoding="utf-8"))
    new_rows = {k: v for k, v in super_used.items() if rows.get(k) != v}
    if new_rows:
        print(f"  super: rows {'would be ' if dry_run else ''}added: {', '.join(sorted(new_rows))}")
        if not dry_run:
            rows_file.write_text(json.dumps({**rows, **new_rows}, sort_keys=True) + "\n", encoding="utf-8")
    changed = [k for k in sorted(set(conv) | set(old)) if conv.get(k) != old.get(k)]
    print(f"  spec {target.name}: " + (f"{'would change' if dry_run else 'updated'} ({', '.join(changed)})" if changed else "unchanged"))
    if dry_run:
        target = target.with_name("_dry_" + target.name)   # same folder: art paths and art_key stay the same
    if changed or dry_run:
        target.write_text(json.dumps(conv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return target


def parity(packer):
    """Every shipped add-on card converted again, compared with the frozen pack: proves card_conv + the build env."""
    same, differ, skipped, stale_n = 0, [], [], 0
    for e in json.loads((DATA / "package.json").read_text(encoding="utf-8"))["cards"]:
        if not e["spec"].startswith("addon/cards/"):
            continue
        shipped = json.loads((FROZEN / e["spec"]).read_text(encoding="utf-8"))
        r = packer.conv(e["code"], shipped)
        if r is None:
            skipped.append(e["code"])
            continue
        conv, _problems, stale, _su, _path, _spec = r
        stale_n += bool(stale)
        if conv == shipped:
            same += 1
        else:
            keys = sorted(k for k in set(conv) | set(shipped) if conv.get(k) != shipped.get(k))
            differ.append(f"{e['code']} ({packer.cards[e['code']][3]}): {', '.join(keys)}{'  [spec newer than its built set]' if stale else ''}")
    print("\n".join(f"  DIFF {d}" for d in differ))
    print(f"  not in a pack set (flip faces): {', '.join(skipped) or 'none'}")
    print(f"parity {VER}: {same} same, {len(differ)} differ, {len(skipped)} skipped; {stale_n} specs newer than their built set")
    return not differ


def build(code, spec_file, dry_run):
    """Runs in its own process (the install folder's source/ first on sys.path: tools/donor_modtool has an old modtool):
    the installer's own setup (addon_install.run_theirs_here) with its fanmod_install.main swapped for this one-card build."""
    sys.path.insert(0, str(SOURCE))
    import addon_install
    import aicards
    import fanmod_install
    import modtool

    def one_card():
        fanmod_install.setup(argparse.Namespace(game=GAME, save_dir=SAVE_DIR))
        card = next(c for c in fanmod_install.load_package()["cards"] if c["code"] == code)
        manifest = fanmod_install.load_manifest()
        old = manifest.get(code, {})
        if old.get("id") != card["id"]:
            sys.exit(f"{code}: installed as id {old.get('id')}, package says {card['id']}: run install-addon.bat")
        spec, ns = modtool.load_spec(spec_file)
        key = fanmod_install.art_key(spec_file, spec)
        ns.keep_art = old.get("art_key") == key     # an art fix renders the faces again
        modtool.SAVE_PREVIEWS = False
        if dry_run:
            arc, mod_pack = modtool.Archive(modtool.APP_DIR), None
        else:
            modtool.require_game_closed()
            arc, mod_pack = modtool.open_for_modding()
        installed = arc.read                        # stage() swaps arc.read for its staged reader
        pending, add = modtool.stage(arc)
        out, lines, new_id = modtool.build_card(arc, ns)
        if new_id != card["id"]:
            sys.exit(f"{code} was built with id {new_id}, expected {card['id']} (nothing written)")
        add(out)
        print("\n".join("  " + line for line in lines))
        same = sum(arc.read(e) == installed(e) for e, _ in pending.values())
        print(f"  textures {'kept' if ns.keep_art else 'rendered again (art changed)'}; {len(pending)} files, "
              f"{same} byte-identical to the installed ones")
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

    fanmod_install.main = one_card
    addon_install.run_theirs_here([], inplace=True)


def status():
    env = dict(os.environ, USERPROFILE=PROFILE)
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", str(SOURCE / "fanmod_install.py"), "status", "--game", GAME,
                        "--save-dir", SAVE_DIR, "--no-pause"], cwd=INSTALL, env=env, capture_output=True, text=True, errors="replace")
    keep = ("Cards installed", "Fan fighters", "Package files", "Engine", "Mod fingerprint", "PROBLEM", "Lobby")
    print("\n".join("  " + line for line in (r.stdout + r.stderr).splitlines() if line.startswith(keep)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code", nargs="?")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--parity", action="store_true", help="convert every shipped add-on card again, compare with the frozen pack")
    ap.add_argument("--build", help=argparse.SUPPRESS)   # internal: step 3 in its own process (the spec file to build)
    args = ap.parse_args()
    if args.build:
        return build(args.code, args.build, args.dry_run)
    if args.parity:
        sys.exit(0 if parity(Packer()) else 1)
    if not args.code:
        ap.error("CODE or --parity")
    t0 = time.time()
    stamp = lambda what: print(f"[{time.time() - t0:5.0f} s] {what}", flush=True)
    others = busy()
    if others and not args.dry_run:
        sys.exit("Not now, still running:\n  " + "\n  ".join(others))
    print(f"{args.code}  (install folder: {INSTALL.name}; game: {GAME})")
    stamp("1. vgsim check (installed card)")
    vgsim_check(args.code)
    stamp("2. spec -> install folder")
    spec_file = put_spec(args.code, args.dry_run, Packer())
    stamp("3. one-card build into the game")
    try:
        r = subprocess.run([sys.executable, "-E", "-X", "utf8", __file__, args.code, "--build", str(spec_file),
                            *(["--dry-run"] if args.dry_run else [])], env=dict(os.environ, USERPROFILE=PROFILE))
    finally:
        if args.dry_run:
            spec_file.unlink(missing_ok=True)
    if r.returncode:
        sys.exit(r.returncode)
    if args.dry_run:
        stamp("done (dry run)")
        return
    stamp("4. author status")
    status()
    stamp("4. vgsim check (rebuilt card)")
    vgsim_check(args.code)
    stamp("done")


if __name__ == "__main__":
    main()
