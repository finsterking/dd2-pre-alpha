"""The game tests itself: plan and read engine autoplay runs (engine 10.6.113 autoplay.c, 2026-11-09).

    python -E -X utf8 -m vgsim autoplay plan DECK [DECK ...] [-n 5] [--mirror] [--auto] [--quit] [--turns 60] [--ai 99]
        writes <game>/vgdd2_autoplay.txt: every pair of the given library decks (names or id:N; fnmatch patterns like
        "BT16 *" are expanded from the deck library), N fights each. The game reads it at start; F9 on the CPU FIGHT screen
        (or auto=1) starts the run. Delete the file (plan --off) to switch autoplay off.
    python -E -X utf8 -m vgsim autoplay run DECK [DECK ...] [-n N]
        the invisible worker (engine 10.6.114 headless): plan + hidden game + wait + report, nobody involved
    python -E -X utf8 -m vgsim autoplay drive
        hands-off: start the game, walk to CPU FIGHT, wait for the run, report (autodrive.py; plan with --auto --quit)
    python -E -X utf8 -m vgsim autoplay report [TSV]
        the newest Saved Games/VGDD2/Autoplay/*.tsv (or TSV): wins per deck, draws / capped fights, and for every fight that
        hit a guarded fault the engine log lines of that fight (mods/fighters/native/vgdd2_engine.log).
"""
import csv
import fnmatch
import struct
from collections import Counter, defaultdict
from pathlib import Path

from . import carddb as cdb

SAVED = Path.home() / "Saved Games" / "VGDD2"
LIBRARY = SAVED / "DeckLibrary" / "library.bin"
FILE = cdb.GAME / "vgdd2_autoplay.txt"
LOG = cdb.AUTHOR_GAME / "vgdd2_engine.log"   # 2026-12-02: the play install (was the ModLoader game's)


def library_names():
    """{library id: deck name} from library.bin (layout: tools/donor_modtool/decklib.py)."""
    b = LIBRARY.read_bytes()
    count = struct.unpack_from("<I", b, 8)[0]
    off, out = 36 + 400, {}
    for _ in range(count):
        did = struct.unpack_from("<I", b, off)[0]
        rec = b[off + 4: off + 4 + 0x258]
        out[did] = rec[0x118:0x118 + 0x2C].decode("utf-16-le", "replace").split("\x00")[0].strip()
        off += 4 + 0x258
    return out


def expand(decks):
    names = library_names()
    out = []
    for d in decks:
        if d.startswith("id:") or d == "*":
            out.append(d)
            continue
        hits = [n for n in names.values() if fnmatch.fnmatchcase(n.lower(), d.lower())]
        if not hits:
            raise SystemExit(f"no library deck matches {d!r}")
        out += [h for h in hits if h not in out]
    return out


def plan(args):
    if args.off:
        FILE.unlink(missing_ok=True)
        print(f"autoplay off ({FILE} removed)")
        return 0
    decks = expand(args.decks)
    pairs = [(a, b) for i, a in enumerate(decks) for b in decks[i + 1:]]
    if args.mirror or len(decks) == 1:
        pairs = [(d, d) for d in decks] + pairs
    if not pairs:
        raise SystemExit("need two decks (or --mirror)")
    lines = ["# written by vgsim autoplay plan (engine 10.6.113 autoplay.c)", f"auto={int(args.auto)}", f"quit={int(args.quit)}",
             f"headless={int(getattr(args, 'headless', False))}",
             f"turns={args.turns}", f"minutes={args.minutes}", f"ai={args.ai}"]
    lines += [f"{a} | {b} | {args.n}" for a, b in pairs[:64]]
    FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{FILE}: {min(len(pairs), 64)} matches x {args.n} fights = {min(len(pairs), 64) * args.n} fights"
          + ("" if len(pairs) <= 64 else f" ({len(pairs) - 64} pairs dropped: 64 is the engine's limit)"))
    print("start the game, open CPU FIGHT" + (" (the run starts by itself)" if args.auto else ", press F9"))
    return 0


def fight_logs():
    """[[lines of fight 1], ...] from the engine log, split at 'autoplay: fight N/M' lines."""
    if not LOG.exists():
        return []
    out, cur = [], None
    for ln in LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        if "autoplay: fight " in ln and " of match " in ln:
            cur = [ln]
            out.append(cur)
        elif cur is not None:
            cur.append(ln)
            if "autoplay: fight over" in ln:
                cur = None
    return out


def report(args):
    folder = SAVED / "Autoplay"
    path = Path(args.tsv) if args.tsv else max((p for p in folder.glob("*.tsv") if not p.name.endswith("_effects.tsv")), key=lambda p: p.stat().st_mtime, default=None)
    if not path or not path.exists():
        raise SystemExit(f"no autoplay results in {folder}")
    rows, done = [], None
    with open(path, encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("# done"):
                done = ln.strip()
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader((ln for ln in f if not ln.startswith("#")), delimiter="\t")]
    wins, games = Counter(), Counter()
    for r in rows:
        games[r["deck_a"]] += 1
        games[r["deck_b"]] += 1
        if r["winner"] == "A":
            wins[r["deck_a"]] += 1
        elif r["winner"] == "B":
            wins[r["deck_b"]] += 1
    print(f"{path.name}: {len(rows)} fights" + (f" - {done[2:]}" if done else " (run not finished)"))
    for d in sorted(games, key=lambda d: -wins[d] / games[d]):
        print(f"  {d:28s} {wins[d]:3d} / {games[d]:3d}  ({100 * wins[d] / games[d]:.0f} %)")
    bad = [r for r in rows if int(r["faults"]) or int(r["capped"]) or r["winner"] == "draw"]
    print(f"draws {sum(r['winner'] == 'draw' for r in rows)}, capped {sum(int(r['capped']) for r in rows)}, "
          f"fights with engine faults {sum(int(r['faults']) > 0 for r in rows)}")
    logs = fight_logs()[-len(rows):] if rows else []
    for i, r in enumerate(rows):
        if not (int(r["faults"]) or int(r["capped"])):
            continue
        print(f"- match {r['match']} fight {r['fight']}: {r['deck_a']} vs {r['deck_b']}: {r['winner']}, turn {r['turns']}, "
              f"faults {r['faults']}, capped {r['capped']}")
        if i < len(logs):
            for ln in [x for x in logs[i] if "fault" in x.lower() or "error" in x.lower()][:10]:
                print(f"    {ln}")
    return 1 if any(int(r["faults"]) for r in rows) else 0


def run(args):
    """Invisible worker: headless plan (quit=1), the game started hidden, wait for it to close, report."""
    import subprocess
    import time
    if not args.decks:
        raise SystemExit("autoplay run DECK [DECK ...]")
    args.auto, args.quit, args.headless, args.off = True, True, True, False
    plan(args)
    folder = SAVED / "Autoplay"
    before = set(folder.glob("*.tsv")) if folder.exists() else set()
    running = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True, text=True).stdout
    if "VGDD2.exe" in running:
        raise SystemExit("the game is running: close it first (the run starts its own hidden copy)")
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    r"$s = Get-ItemProperty 'HKCU:\Software\Valve\Steam'"
                    " -ErrorAction SilentlyContinue; "
                    "if ($s -and -not (Get-Process steam -ErrorAction SilentlyContinue)) { Start-Process $s.SteamExe -ArgumentList '-silent'; Start-Sleep 15 }"])
    t0 = time.time()
    proc = subprocess.Popen([str(cdb.GAME / "VGDD2.exe")], cwd=str(cdb.GAME))
    print(f"game started hidden (pid {proc.pid}); waiting for the run to finish")
    proc.wait()
    print(f"game closed after {time.time() - t0:.0f} s")
    new = sorted((p for p in set(folder.glob("*.tsv")) - before if not p.name.endswith("_effects.tsv")),
                 key=lambda p: p.stat().st_mtime)      # 10.6.115 also writes <time>_effects.tsv (autoplay diff reads it)
    if not new:
        raise SystemExit("no results: see the engine log (mods/fighters/native/vgdd2_engine.log, 'autoplay:' lines)")
    args.tsv = str(new[-1])
    return report(args)


def main(args):
    if args.what == "diff":
        from .gamediff import main as diff_main
        return diff_main(args)
    if args.what == "run":
        return run(args)
    if args.what == "drive":
        from .autodrive import drive
        return drive(args)
    return plan(args) if args.what == "plan" else report(args)
