"""One command for a set folder's whole build + vgsim check, with a short printout (saves session tokens: every step's
full output goes to a log file, the screen shows one line per step, the counts, and only the findings that are NEW
since the last run). Never installs: no quick_install / quick_fix / install_engines; build_mods only writes mods/<id>.

python -E -X utf8 run_set.py SET VERSION [options]        e.g.  run_set.py fc02 0.1.2
    SET             folder under Modding Stuff/sets (its _data holds the usual scripts; missing ones are skipped)
    VERSION         passed to build_mods.py
    --only build|vgsim   run one half (vgsim alone needs no VERSION: pass -)
    --from STEP     start at that step (names below)
    -n N            check fights per deck (default 300; 0 = no fights)
    -j J            fight workers (default 6)
    --no-legion     skip the Legion-player fight pass
    --with MOD ...  more built mods for the vgsim overlay (default: _data/run_set.json "with", e.g. FC02 needs vintage_bt16)

Steps: fix_texts apply_preview apply_same_shape apply_hand make_sp coverage build_mods check_refs | name_parts vgsim_coverage
vgsim_checks fights fights_legion hunt_report hunt_report_legion text_gate (G sets: fails on an unparked text-only row).
Logs + summary: Modding Stuff/output/vgsim/<SET>_vgsim/runs/<time>/ (summary.json, one .log per step); the previous fight
results are moved to output/vgsim/<SET>_vgsim/prev/ before new fights (the fight script resumes otherwise, which would keep
results of the old build). The step that fails prints its last lines and stops the run (exit 1).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]          # Modding Stuff
TOOLS = WORK / "tools"
BUILD = ["fix_texts", "apply_preview", "apply_same_shape", "apply_hand", "make_sp", "coverage", "build_mods", "check_refs",
         "vgsim_shapes",      # shapes: field combinations no retail row uses (2026-11-09, Menprius)
         "vgsim_visual", "vgsim_describe", "vgsim_exe_selects", "vgsim_exe_triggers", "vgsim_exe_trigfilters", "vgsim_exe_conditions"]   # faces + text markup; rows read back to text vs the printed text (2026-11-09)
VGSIM = ["name_parts",     # '"X" in its card name' as both installs match it, incl. the add-on's one text per part (2026-11-11, Deletor)
         "vgsim_coverage", "vgsim_checks", "fights", "fights_legion", "hunt_report", "hunt_report_legion",
         "text_gate",      # G sets: FAILS on a text-only / TODO row not parked with a reason (text_only_gate.py, 2026-11-21)
         "never_fired"]    # G sets: WARNING list of built AUTO / ACT rows that never fired in the hunts (never_fired.py, 2026-11-30)
# lines of a step's output shown on screen (the rest stays in its log); detail lines ("  ...") are diffed instead
KEY = {
    "coverage": r"^\S.*\d",
    "build_mods": r"specs, name parts",
    "check_refs": r"OK|broken",
    "name_parts": r"^name part check:",
    "vgsim_coverage": r"rows covered|^- (?!.*/)",
    "vgsim_checks": r"^(scenario|negatives|row checks):",
    "fights": r"^done in",
    "fights_legion": r"^done in",
    "vgsim_shapes": r"^shapes:|^exe check:",
    "vgsim_visual": r"visual findings",
    "vgsim_describe": r"^describe:",
    "vgsim_exe_selects": r"^exe selector check:",
    "vgsim_exe_triggers": r"^exe trigger grade check:",
    "vgsim_exe_trigfilters": r"^exe trigger filter check:",
    "vgsim_exe_conditions": r"^exe condition check:",     # its UNSEEN lines are detail: the diff shows the shapes this build introduced
    "hunt_report": r"decks, .* fights|never completed|known gaps",
    "hunt_report_legion": r"decks, .* fights|never completed|known gaps",
    "text_gate": r"^text-only gate:",
    "never_fired": r"^never fired:",
}


def mod_path(m):
    """mods/<m>, or Modding Stuff/output/test_mods/<m> for a set built for vgsim only (kept out of mods/: every install builds
    presets from what is in mods/; 2026-11-13, G-BT01)"""
    p = WORK.parent / "Modding Stuff" / "source" / "mods" / m
    return p if p.exists() or not (WORK / "output" / "test_mods" / m).exists() else WORK / "output" / "test_mods" / m


def mod_id(data: Path) -> str:
    m = re.search(r'^MOD_ID\s*=\s*"([^"]+)"', (data / "build_mods.py").read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit(f"{data / 'build_mods.py'}: no MOD_ID")
    return m.group(1)


def command(step, data, a):
    py = [sys.executable, "-E", "-X", "utf8"]
    script = {"fights": "vgsim_fights", "fights_legion": "vgsim_fights", "hunt_report": "vgsim_hunt_report",
              "hunt_report_legion": "vgsim_hunt_report"}.get(step, step)
    if step == "text_gate":
        return py + [str(TOOLS / "mod_pipeline" / "text_only_gate.py"), "--set", data.parent.name] if data.parent.name.startswith("g_") else None
    if step == "never_fired":
        return py + [str(TOOLS / "mod_pipeline" / "never_fired.py"), "--set", data.parent.name] if data.parent.name.startswith("g_") else None
    if step == "name_parts":
        return py + [str(TOOLS / "mod_pipeline" / "check_name_parts.py")]
    if step == "vgsim_shapes":
        return py + ["-m", "vgsim", "shapes", "--cards-json", str(mod_path(mod_id(data)) / "data" / "cards.json")]
    if step.startswith("vgsim_exe_"):   # 2026-11-09: exe checks (oracle.py): selects, triggers, trigfilters
        return py + ["-m", "vgsim", "oracle", step[len("vgsim_exe_"):], "--mod", mod_id(data)]
    if step in ("vgsim_visual", "vgsim_describe"):
        return py + ["-m", "vgsim", step[6:], "--mod", mod_id(data)]
    path = data / f"{script}.py"
    if not path.exists():
        return None
    args = {"build_mods": [a.version], "fights": ["-n", str(a.n), "-j", str(a.j)],
            "fights_legion": ["-n", str(a.n), "-j", str(a.j), "--legion"], "hunt_report_legion": ["hunt_legion"],
            "vgsim_coverage": ["--out", str(a.out / "coverage.md")]}.get(step, [])
    return py + [str(path)] + args


def detail(step, text):
    """The findings of a step (its indented / list lines) by a key that stays the same from run to run: the whole line,
    or for the fight reports, whose counts change every run, just the ability ("FC02/001 #0")."""
    out = {}
    for ln in text.splitlines():
        if not ln.startswith(("  ", "- ")) or re.match(r"^\s*\d+/\d+ ", ln):        # fight progress lines
            continue
        ln = ln.strip()
        m = re.match(r"^(\S+ #\s?\d+)", ln) if step.startswith("hunt_report") else None
        out[m.group(1) if m else ln] = ln
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set")
    ap.add_argument("version")
    ap.add_argument("--only", choices=["build", "vgsim"])
    ap.add_argument("--from", dest="start")
    ap.add_argument("-n", type=int, default=300)
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("--no-legion", action="store_true")
    ap.add_argument("--with", dest="extra", nargs="+")
    a = ap.parse_args()
    data = WORK / "sets" / a.set / "_data"
    if not data.is_dir():
        sys.exit(f"no set folder {data}")
    cfg = json.loads((data / "run_set.json").read_text(encoding="utf-8")) if (data / "run_set.json").exists() else {}
    extra = a.extra if a.extra is not None else cfg.get("with", [])
    steps = {"build": BUILD, "vgsim": VGSIM}.get(a.only, BUILD + VGSIM)
    if "build_mods" in steps and (data / "quick_fix.py").exists():
        sys.exit(f"{a.set} has a quick_fix.py (an installed set): build_mods alone drops its pack / trial-deck pictures "
                 "(memory vgdd2-mod-pipeline, 2026-11-06 trap) - rebuild it with quick_fix.py, or pass --only vgsim")
    if a.version == "-" and "build_mods" in steps:
        sys.exit("VERSION '-' only with --only vgsim")
    if a.start:
        if a.start not in steps:
            sys.exit(f"--from {a.start}: not one of {' '.join(steps)}")
        steps = steps[steps.index(a.start):]
    if a.n == 0:
        steps = [s for s in steps if not s.startswith(("fights", "hunt_report"))]
    if a.no_legion or cfg.get("legion") is False:
        steps = [s for s in steps if not s.endswith("_legion")]
    mod = mod_id(data)
    vg_out = WORK / "output" / "vgsim" / f"{a.set}_vgsim"
    runs = vg_out / "runs"
    prev_runs = sorted(p for p in runs.glob("*") if (p / "summary.json").exists()) if runs.exists() else []
    prev = {"steps": {}}                                    # per step, the latest run that had it (runs can be partial)
    for r in prev_runs:
        prev["steps"].update(json.loads((r / "summary.json").read_text(encoding="utf-8"))["steps"])
    a.out = runs / time.strftime("%Y%m%d_%H%M%S")
    a.out.mkdir(parents=True)
    env = dict(os.environ, VGSIM_EXTRA_MODS=",".join(dict.fromkeys(extra + [mod])))
    if env.pop("VGSIM_POOL", None):   # 2026-12-11: a shell's leftover VGSIM_POOL=author made the exe checks see 0 of the set's rows
        print("run_set: VGSIM_POOL from the shell ignored (the set checks run on the plain pool + the overlay)")
    if a.set.startswith("g_") or cfg.get("g_test"):         # G test sets (or run_set.json "g_test": true, e.g. the G-era
        # promo set pr_vintage_promos): + the DD2_G_TEST engine pieces (vgsim ip.g_test)
        env["VGSIM_G_TEST"] = "1"
    overlay = TOOLS / "vgsim" / "cache" / ("carddb_" + "_".join(env["VGSIM_EXTRA_MODS"].split(",")) + ".pkl")
    summary = {"set": a.set, "mod": mod, "version": a.version, "overlay": env["VGSIM_EXTRA_MODS"], "steps": {}}
    print(f"{a.set} -> {mod} {a.version} | vgsim overlay {env['VGSIM_EXTRA_MODS']} | logs {a.out.relative_to(WORK)}")
    t_all = time.time()
    for step in steps:
        cmd = command(step, data, a)
        if cmd is None:
            continue
        if step.startswith(("vgsim", "fights", "hunt")) and overlay.exists():     # the cache does not notice a rebuilt mod
            built = [mod_path(m) / "compiled" / "ability_rows.bin" for m in env["VGSIM_EXTRA_MODS"].split(",")]
            if any(b.exists() and b.stat().st_mtime > overlay.stat().st_mtime for b in built):
                overlay.unlink()
        if step in ("fights", "fights_legion"):
            res = vg_out / ("hunt_legion" if step == "fights_legion" else "hunt")
            if res.exists():
                dest = vg_out / "prev" / res.name
                shutil.rmtree(dest, ignore_errors=True)
                dest.parent.mkdir(exist_ok=True)
                shutil.move(str(res), str(dest))
        t0 = time.time()
        cwd = TOOLS if step.startswith(("vgsim", "fights", "hunt")) else data
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        text = p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")
        (a.out / f"{step}.log").write_text(text, encoding="utf-8")
        secs = time.time() - t0
        if p.returncode:
            print(f"FAIL {step} (exit {p.returncode}, {secs:.0f} s) - last lines of {step}.log:")
            print("\n".join("  " + ln for ln in text.strip().splitlines()[-15:]))
            summary["steps"][step] = {"ok": False}
            (a.out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
            sys.exit(1)
        keys = [ln.strip() for ln in p.stdout.splitlines() if KEY.get(step) and re.search(KEY[step], ln)]
        if not keys and p.stdout.strip():
            keys = [p.stdout.strip().splitlines()[-1].strip()]
        found = detail(step, p.stdout)
        old = set(prev["steps"].get(step, {}).get("detail", []))
        new, gone = [ln for k, ln in sorted(found.items()) if k not in old], len(old - set(found))
        summary["steps"][step] = {"ok": True, "secs": round(secs), "key": keys, "detail": sorted(found)}
        same = f", {len(found) - len(new)} as last run" if old else ""
        tail = f" | {len(found)} findings ({len(new)} new{same}, {gone} gone)" if found or old else ""
        print(f"ok   {step:<18} {secs:5.0f} s  {' | '.join(k[:110] for k in keys[:3])}{tail}")
        for d in new[:8]:
            print(f"       new: {d[:150]}")
        if len(new) > 8:
            print(f"       ... {len(new) - 8} more new in {step}.log")
    (a.out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"done in {time.time() - t_all:.0f} s; nothing installed")


if __name__ == "__main__":
    main()
