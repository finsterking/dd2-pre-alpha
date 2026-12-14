"""Check G-era id ranges against everything that already uses card ids (2026-11-13): the retail game, the author's
packages (references/donor_*/data/package.json, all), mods/*, output/test_mods/* and every spec under sets/ (the set's own
folder excepted with --own FOLDER).

python -E -X utf8 g_ids_free.py FIRST-LAST [FIRST-LAST ...] [--own FOLDER]
"""
import json
import struct
import sys
import tempfile
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
GAME = WORK.parent
sys.path[:0] = [str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]


def used(own=None):
    import modtool
    modtool.set_home(tempfile.mkdtemp(prefix="gids_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    out = {struct.unpack_from("<I", bytes(r), 0)[0]: "retail" for r in modtool.master_rows(arc)}
    for pkg in sorted(WORK.glob("references/donor_*/data/package.json")):   # all of them: folder names do not sort by release
        out.update({c["id"]: pkg.parts[-3] for c in json.loads(pkg.read_text(encoding="utf-8"))["cards"]})
    for cj in [*(GAME / "Modding Stuff" / "source" / "mods").glob("*/data/cards.json"), *(WORK / "output" / "test_mods").glob("*/data/cards.json")]:
        out.update({c["card_id"]: cj.parts[-3] for c in json.loads(cj.read_text(encoding="utf-8-sig"))})
    for p in WORK.glob("sets/*/cards/**/*.json"):
        if p.relative_to(WORK / "sets").parts[0] == own:
            continue
        try:
            cid = json.loads(p.read_text(encoding="utf-8")).get("id")
        except ValueError:
            continue
        if isinstance(cid, int):
            out.setdefault(cid, "sets/" + p.relative_to(WORK / "sets").parts[0])
    return out


def main():
    own = sys.argv[sys.argv.index("--own") + 1] if "--own" in sys.argv else None
    ranges = [tuple(map(int, a.split("-"))) for a in sys.argv[1:] if "-" in a and a[0].isdigit()]
    u = used(own)
    bad = 0
    for lo, hi in ranges:
        hits = sorted(i for i in u if lo <= i <= hi)
        bad += bool(hits)
        print(f"{lo}-{hi}: " + ("free" if not hits else f"USED {len(hits)}: " + ", ".join(f"{i} ({u[i]})" for i in hits[:8])))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
