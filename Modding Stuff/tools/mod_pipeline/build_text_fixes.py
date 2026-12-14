"""UI text fixes as loose tables for mods/shared/resources: every fix of mods/shared/data/text_fixes.json (the author's list,
typos + the emptied banned-word list + collab race names + the Private Hands room label) applied to the game's unmodded
tables with the donor tool's loaders, written under mods/shared/resources/<path>. The loader serves those files instead of
the archive's. Game closed; quick_install.py --changed shared afterwards.

python -E -X utf8 build_text_fixes.py [--out DIR]     (--out: write somewhere else, for a look first)
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import modtool  # noqa: E402

FIXES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "data" / "text_fixes.json"
RESOURCES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources"


def main():
    out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else RESOURCES
    modtool.set_home(tempfile.mkdtemp(prefix="text_fixes_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    fixes = json.loads(FIXES.read_text(encoding="utf-8-sig"))["fixes"]
    groups = {}
    for f in fixes:
        groups.setdefault(f["path"], []).append(f)
    for path, group in groups.items():
        e = arc.by_path(path)
        if e is None:
            sys.exit(f"{path}: not in the game files")
        table = modtool.load_table(arc, e)
        for f in group:
            sec = f["section"]
            if "all" in f:
                s = table.sections[sec]
                if len(s.strings) != f["all"] or s.strings[0] != f["old"]:
                    sys.exit(f"{path} [{sec}]: {len(s.strings)} strings starting {s.strings[0]!r}, expected {f['all']} / {f['old']!r}")
                s.strings = [f["new"]] * f["all"]
                continue
            key = f["key"]
            now = table.sections[sec].get(key)
            if now != f["old"]:
                sys.exit(f"{path} [{sec}:{key}] is {now!r} in the unmodded game, expected {f['old']!r}")
            table.sections[sec].set(key, f["new"])
        target = out.joinpath(*path.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(table.build())
        print(f"{path}: {len(group)} fix(es)")
    arc.close()
    print(f"{len(groups)} table(s) under {out}")
    if out != RESOURCES:
        return
    # common.mbb is served by the FIGHTERS mods (build_presets.py FIGHTERS_ORDER: the fan fighters' names live there), so
    # its fixes (the collab race names 67 / 68 / 77) go onto those files as well. A fighters build (fanchars.py) rewrites
    # them from the retail table: run this script again afterwards.
    import tbb  # noqa: E402
    for mod in ("fighters", "dd2_rp_fighters", "ex_fighters"):
        for path, group in groups.items():
            if not path.endswith("common/common.mbb"):
                continue
            target = (GAME / "Modding Stuff" / "source" / "mods" / mod / "resources").joinpath(*path.split("/"))
            if not target.exists():
                continue
            table, n = tbb.Tbb(target.read_bytes()), 0
            for f in group:
                sec, key = f["section"], f["key"]
                now = table.sections[sec].get(key)
                if now == f["new"]:
                    continue
                if now != f["old"] and not (f["old"] is None and now == ""):   # "" = an earlier placeholder for a NULL row
                    sys.exit(f"{mod}: {path} [{sec}:{key}] is {now!r}, expected {f['old']!r} or {f['new']!r}")
                table.sections[sec].set(key, f["new"])
                n += 1
            if n:
                target.write_bytes(table.build())
            print(f"{mod}: {path}: {n} fix(es) applied")


if __name__ == "__main__":
    main()
