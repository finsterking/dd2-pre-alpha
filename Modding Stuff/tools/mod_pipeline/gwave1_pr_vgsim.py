"""vgsim on the G Wave 1 PR's OWN rows (2026-12-13): no add-on, no heart rows, his part numbers.
  build    output/test_mods/pr_gwave1_td + pr_gwave1_bt01: our built mods' card rows / texts, but ability rows = what HIS
           unpatched modtool (authors_repo/wt-g-wave1) builds from the PR specs (cards/g_td01_td02, g_bt01, g_bt01_sp) on
           the pristine retail archive; mod.json name parts = the PR's numbers (414-419 -> 492-497).
  run      VGSIM_EXTRA_MODS=<our mod>,<pr mod> (the PR mod last: its rows win; own cache key) and every Wave 1 row the PR
           spec does not list (the Legion heart rows, action 1948) dropped from the pool, then a set script's main().
python -E -X utf8 gwave1_pr_vgsim.py build
python -E -X utf8 gwave1_pr_vgsim.py run td|bt01 SCRIPT.py [args...]     (cwd Modding Stuff/tools)
"""
import json
import os
import runpy
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-g-wave1"
TEST_MODS = WORK / "output" / "test_mods"
MODS = {"td": ("vintage_g_td01_td02", "pr_gwave1_td", ["g_td01_td02"]),
        "bt01": ("vintage_g_bt01", "pr_gwave1_bt01", ["g_bt01", "g_bt01_sp"])}
PART_REMAP = {414: 492, 415: 493, 416: 494, 417: 495, 418: 496, 419: 497}


def pr_specs(folders):
    for d in folders:
        for f in sorted((UP / "cards" / d).glob("*.json")):
            s = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(s, dict) and "id" in s:
                yield s


def build():
    sys.path.insert(0, str(UP))
    import modtool                                           # his, unpatched
    assert "super:" not in Path(modtool.__file__).read_text(encoding="utf-8")
    arc = modtool.Archive(r"I:\Dear Days 2 Modded\app")
    for ours, pr, folders in MODS.values():
        src, dst = WORK / "source" / "mods" / ours, TEST_MODS / pr
        if dst.exists():
            shutil.rmtree(dst)
        (dst / "compiled").mkdir(parents=True)
        (dst / "data").mkdir()
        shutil.copyfile(src / "compiled" / "card_rows.bin", dst / "compiled" / "card_rows.bin")
        for f in ("cards.json", "abilities.json"):
            shutil.copyfile(src / "data" / f, dst / "data" / f)
        rows = bytearray()
        n = 0
        for s in pr_specs(folders):
            for i, a in enumerate(s.get("abilities") or []):
                row, _ = modtool.build_ability(arc, a, s["id"], i)
                assert struct.unpack_from("<II", bytes(row), 0) == (s["id"], i), (s["code"], i)
                rows += bytes(row)
                n += 1
        (dst / "compiled" / "ability_rows.bin").write_bytes(bytes(rows))
        info = json.loads((src / "mod.json").read_text(encoding="utf-8-sig"))
        info["id"] = pr
        info["name_parts"] = {str(PART_REMAP.get(int(k), int(k))): v for k, v in (info.get("name_parts") or {}).items()}
        info["notes"] = ["G Wave 1 PR rows (his modtool, wt-g-wave1) for vgsim only: tools/mod_pipeline/gwave1_pr_vgsim.py"]
        (dst / "mod.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{pr}: {n} rows built by his modtool from the PR specs")


def run(which, script, args):
    ours, pr, folders = MODS[which]
    os.environ["VGSIM_EXTRA_MODS"] = f"{ours},{pr}"
    keep = {}
    for s in pr_specs(folders):
        keep[s["id"]] = len(s.get("abilities") or [])
    sys.path.insert(0, str(WORK / "tools"))
    from vgsim import carddb
    orig = carddb._ability_rows

    def pr_rows(arc, modtool):
        rows = orig(arc, modtool)
        gone = [k for k in rows if k[0] in keep and k[1] >= keep[k[0]]]
        for k in gone:
            del rows[k]
        print(f"gwave1 PR pool: {len(gone)} Wave 1 rows the PR does not ship dropped {sorted(gone)}", file=sys.stderr)
        return rows
    carddb._ability_rows = pr_rows
    carddb.load_db()    # builds the PR pool into its own cache file; fight workers (spawned) load that cache
    out = WORK / "output" / "vgsim" / "gwave1_pr" / which
    out.mkdir(parents=True, exist_ok=True)
    script = Path(script).resolve()
    sys.path.insert(0, str(script.parent))
    os.environ["PYTHONPATH"] = str(script.parent)     # the workers import the set module by name (run_job)
    sys.argv = [str(script), *args]
    if script.stem == "vgsim_fights":                  # resumable results: a fresh folder for the PR pool
        import importlib
        mod = importlib.import_module("vgsim_fights")
        mod.OUT = out / "hunt"
        mod.main()
    elif script.stem == "vgsim_checks":                # writes into the set's folder: keep the set's own files, move ours
        names = ("scenario.json", "negatives.json", "row_checks.json")
        mine = {n: (out.parent.parent / (script.parents[1].name + "_vgsim") / n) for n in names}
        saved = {n: p.read_bytes() for n, p in mine.items() if p.exists()}
        try:
            runpy.run_path(str(script), run_name="__main__")
        finally:
            for n, p in mine.items():
                if p.exists():
                    shutil.move(str(p), out / n)
                if n in saved:
                    p.write_bytes(saved[n])
    else:
        runpy.run_path(str(script), run_name="__main__")


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build()
    else:
        run(sys.argv[2], sys.argv[3], sys.argv[4:])
