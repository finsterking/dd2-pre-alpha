"""Rebuild every set with Legion leaders into output/legion_heart_948/<mod id> (NEVER mods/, never installed), so the hidden
"choose the heart" row (g_grants.legion_heart_row, action 948, engine 10.6.200 / add-on vt49) can be checked before an install.
Each set's own cards are built with the shared make_mod.py (no art, own scratch); the count of added heart rows is printed.
An install later uses the set's normal build_mods.py, which now adds the same row through donor_build.build_specs.

    cd "Modding Stuff/tools" && python -E -X utf8 capped.py --mb 5000 -- python -E -X utf8 mod_pipeline/rebuild_legion_heart.py [MOD ...]
"""
import re
import subprocess
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
SETS = WORK / "sets"
OUT = WORK / "output" / "legion_heart_948"
# mod id -> (set folders whose cards/*/*.json are built, installed in mods/?)
MODS = {
    "vintage_bt15": (["bt15", "td14"], True), "vintage_bt16": (["bt16"], True), "vintage_bt17": (["bt17"], True),
    "vintage_eb11": (["eb11"], True), "vintage_eb12": (["eb12"], True), "vintage_fc02": (["fc02"], True),
    "vintage_g_bt01": (["g_bt01"], True), "vintage_g_bt02": (["g_bt02_soaring_ascent_of_gale_and_blossom"], True),
    "vintage_g_eb01": (["g_eb01_cosmic_roar"], True),
    "vintage_g_bt03": (["g_bt03_sovereign_star_dragon"], False), "vintage_g_bt04": (["g_bt04_soul_strike_against_the_supreme"], False),
    "vintage_g_bt06": (["g_bt06_transcension_of_blade_and_blossom"], False), "vintage_g_cb01": (["g_cb01_academy_of_divas"], False),
    "vintage_g_cb02": (["g_cb02_commander_of_the_incessant_waves"], False), "vintage_g_cb04": (["g_cb04_gear_of_fate"], False),
    "vintage_g_cmb01": (["g_cmb01_vanguard_and_deletor"], False), "vintage_g_tcb01": (["g_tcb01_the_reckless_rampage"], False),
}


def main(only):
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for mod, (folders, installed) in MODS.items():
        if only and mod not in only:
            continue
        specs = [str(p) for f in folders for p in sorted((SETS / f / "cards").glob("*/*.json"))]
        t = time.time()
        r = subprocess.run([sys.executable, "-E", "-X", "utf8", str(Path(__file__).with_name("make_mod.py")), "--id", mod,
                            "--name", mod, "--set", mod, "--version", "legion948", "--priority", "0", "--no-art",
                            "--scratch", str(OUT / "_scratch" / mod), "--out", str(OUT / mod), *specs],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        added = len(re.findall(r"\+ Legion heart row", r.stdout))
        ok = r.returncode == 0
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] if not ok else []
        rows.append((mod, installed, added, ok))
        print(f"{mod:18} {'installed' if installed else 'test    '} heart rows +{added:3}  {'ok' if ok else 'FAILED'}"
              f"  {time.time() - t:5.0f} s {tail}", flush=True)
    bad = [m for m, _, _, ok in rows if not ok]
    print(f"done: {len(rows)} mods, {sum(a for _, _, a, _ in rows)} heart rows; failed: {bad or 'none'}")
    print("installed mods that would need an install: " + ", ".join(m for m, inst, a, ok in rows if inst and a))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(set(sys.argv[1:])))
