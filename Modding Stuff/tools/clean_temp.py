"""Remove the temp folders our tools leave in TEMP (H:\\claude on this PC).

Most scripts make one with tempfile.mkdtemp(prefix="name_") and never delete it; by 2026-11-29 that was 193 GB
(4,399 vgsim_lua_*, 1.6 GB build_mods copies, ...). modtool.set_home now deletes its own on exit; this sweep is the
backstop for jobs that crash or get killed (capped.py job objects skip atexit). lane.py runs it after every job.
  python -E -X utf8 clean_temp.py [--hours 12] [--dry-run]
"""
import os
import re
import shutil
import sys
import tempfile
import time

# tempfile.mkdtemp names: our prefix ending in "_" + 8 random chars from [a-z0-9_]
MKDTEMP_NAME = re.compile(r"^[\w.-]+_[a-z0-9_]{8}$")
KEEP = {"claude"}                         # Claude Code's own scratch lives in TEMP\claude


def sweep(hours=12, dry_run=False):
    """Delete mkdtemp-style folders in TEMP not changed for `hours`; return (count, names)."""
    root, cutoff, gone = tempfile.gettempdir(), time.time() - hours * 3600, []
    try:
        entries = list(os.scandir(root))
    except OSError:
        return 0, gone
    for e in entries:
        try:
            if e.name in KEEP or not MKDTEMP_NAME.match(e.name) or not e.is_dir(follow_symlinks=False):
                continue
            if e.stat(follow_symlinks=False).st_mtime > cutoff:
                continue
        except OSError:
            continue
        gone.append(e.name)
        if not dry_run:
            shutil.rmtree(e.path, ignore_errors=True)    # a folder still in use just stays
    return len(gone), gone


assert MKDTEMP_NAME.match("vgsim_lua_k2j9_x0a") and MKDTEMP_NAME.match("vintage_g_bt14_ab12cd34")
assert not MKDTEMP_NAME.match("claude") and not MKDTEMP_NAME.match("Setup Log 2026-11-16 #001.txt")

if __name__ == "__main__":
    h = float(sys.argv[sys.argv.index("--hours") + 1]) if "--hours" in sys.argv else 12
    n, names = sweep(h, "--dry-run" in sys.argv)
    print(f"{'would remove' if '--dry-run' in sys.argv else 'removed'} {n} temp folders older than {h:g} h")
