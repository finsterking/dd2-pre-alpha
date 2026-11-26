"""In-place CPU update on the tester-pack test game (2026-11-18), in place of a full reinstall (like fix_card.py for one card):

  python -E -X utf8 fix_cpu.py [--dry-run]

1. addon_fighters.export_cpu from the loader's live preset -> the install folder's data/addon/cpu (what a full install reads too)
2. addon_install.cpu_step into I:\\Dear Days 2 Author, set up as fix_card does (sandbox profile, the author's modtool):
   new recipes are added, CPU list rows replaced, every AI file rewritten. Appended version rows already installed are
   skipped (cpu_step would add them twice) and versions lines it would drop (the RP DLC's) are kept.
3. the author's `status`
Limits: a recipe whose id is already installed is not updated (cpu_step skips it): change its id or do a full install.
"""
import argparse
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

import fix_card as fc

HERE = Path(__file__).resolve().parent
CPU_DIR = fc.DATA / "addon" / "cpu"


def build(dry_run):
    sys.path.insert(0, str(fc.SOURCE))
    import addon_install
    import fanmod_install
    import modtool
    fanmod_install.setup(argparse.Namespace(game=fc.GAME, save_dir=fc.SAVE_DIR))
    cpu = addon_install.load(CPU_DIR / "cpu.json")
    arc = modtool.Archive(modtool.APP_DIR)
    rows = {bytes(r) for r in modtool.load_table(arc, arc.by_path("table/achievement/achievement.tbb")).sections[1].rows}
    arc.close()
    skip = [a for a in cpu["achievement"] if a.get("append") and struct.pack("<12H", *a["fields"]) in rows]
    cpu["achievement"] = [a for a in cpu["achievement"] if a not in skip]
    print(f"CPU list: {len(cpu['achievement'])} rows to write, {len(skip)} appended rows already installed (skipped)")
    if dry_run:
        return
    real_load = addon_install.load
    addon_install.load = lambda path: cpu if Path(path) == CPU_DIR / "cpu.json" else real_load(path)
    versions = Path(fc.GAME) / addon_install.VERSIONS_FILE
    old = versions.read_bytes().splitlines(keepends=True) if versions.exists() else []
    addon_install.cpu_step(modtool, {"cpu": "addon/cpu/cpu.json"})
    new = versions.read_bytes().splitlines(keepends=True) if versions.exists() else []
    kept = [ln for ln in old if ln not in new]           # e.g. the RP fighters DLC's version lines (appended by its own step)
    if kept:
        versions.write_bytes(b"".join(new + kept))
    print(f"versions list: {len(new)} lines from the add-on + {len(kept)} kept")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--build", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.build:
        return build(args.dry_run)
    others = fc.busy()
    if others and not args.dry_run:
        sys.exit("Not now, still running:\n  " + "\n  ".join(others))
    import addon_fighters
    addon_fighters.export_cpu(CPU_DIR, fc.INSTALL)
    print(json.dumps({k: len(v) for k, v in json.loads((CPU_DIR / "cpu.json").read_text(encoding="utf-8")).items()
                      if isinstance(v, list)}))
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", __file__, "--build", *(["--dry-run"] if args.dry_run else [])],
                       env=dict(os.environ, USERPROFILE=fc.PROFILE))
    if r.returncode:
        sys.exit(r.returncode)
    if not args.dry_run:
        fc.status()


if __name__ == "__main__":
    main()
