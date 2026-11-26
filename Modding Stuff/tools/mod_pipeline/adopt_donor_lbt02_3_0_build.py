"""Donor DZ-LBT02.3.0, step 2 (after adopt_donor_lbt02_3_0.py merged the engine and renumber_fc02_dzbt12.py moved our ids):
rebuild every mod the adoption touched, without installing. The game must be closed.

  dzbt12          clean rebuild from sets/dzbt12 (ids +12000, labels 3100+ -> 3300+): name parts and Decklog aliases kept from
                  the old mod.json, the order token taken from the renumbered spec (30310), pack art + rates re-added
                  (replace_pack_art: a clean build has no pack textures; keeping the old assets would keep 222 dead faces)
  fc02 bt12 bt13 bt15   their quick_fix.py with QUICK_FIX_NO_INSTALL=1 (FC02 ids; Halcion 32018 rows in bt12 / bt13 / bt15;
                  bt13 Chaos Breaker / Palladium as the author's 3.0; bt15 Venus Luquier zone low 0xE3)
Built elsewhere already: sets/author_vintage (vintage_bt14, vintage_eb06_eb09), sets/collabs (collabs), dzbt10 (spliced).
Then: build_engines.ps1 -> output/engines/engine_10_6_145, install_engines.py, make_shared_assets.py, quick_install.py --changed.

python -E -X utf8 adopt_donor_lbt02_3_0_build.py [dzbt12|quick_fixes]
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
SETS = WORK / "sets"
PY = [sys.executable, "-E", "-X", "utf8"]
sys.path[:0] = [str(SETS / "dzbt11" / "_data"), str(HERE)]


def dzbt12():
    import build_mods as bm  # noqa: E402 (sets/dzbt11/_data)
    target = GAME / "mods" / "dzbt12"
    old = json.loads((target / "mod.json").read_text(encoding="utf-8-sig"))
    codes = {c["card_number"] for c in json.loads((target / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    files = [str(p) for p in sorted((SETS / "dzbt12" / "cards").rglob("*.json"))
             if isinstance(d := json.loads(p.read_text(encoding="utf-8")), dict) and d.get("code") in codes]
    if len(files) != len(codes):
        raise SystemExit(f"dzbt12: {len(files)} specs for {len(codes)} cards")
    major, minor, _ = (int(x) for x in old["version"].split("."))
    version = f"{major}.{minor + 1}.0"
    out, info, _ = bm.build("dzbt12", old["name"], "DZ-BT12", old["priority"], version, files)
    for key in ("name_parts", "decklog_aliases"):
        if key in old:
            info[key] = old[key]
    if not info.get("tokens") and old.get("tokens"):   # T01's order token is recorded in mod.json only, not in its spec
        info["tokens"] = [{**t, "card_id": t["card_id"] + 12000 if 18101 <= t["card_id"] <= 18610 else t["card_id"]}
                          for t in old["tokens"]]
    assert all(t["card_id"] >= 30101 for t in info.get("tokens", [])), info.get("tokens")
    notes = old.get("notes", [])
    info["notes"] = (notes if isinstance(notes, list) else [notes]) + [
        f"{version} (2026-11-13): ids +12000 (18101-18610 -> 30101-30610) and choice labels 3100+ -> 3300+: donor DZ-LBT02.3.0's "
        "Love and Berry took 18101-18141 and pins labels 3000-3119"]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    bm.install(out, "dzbt12")
    pack = SETS / "dzbt12" / "pack"
    subprocess.run([*PY, str(HERE / "replace_pack_art.py"), "--mod", "dzbt12", "--code", "DZ-BT12", "--logo",
                    str(pack / "dz_bt12_logo.png"), "--art", str(pack / "dz_bt12_pack.png"), "--rates-from", "DZ-BT08"],
                   cwd=HERE, check=True)
    print("dzbt12", version, "built, tokens", [t["card_id"] for t in info.get("tokens", [])])


def quick_fixes():
    env = dict(os.environ, QUICK_FIX_NO_INSTALL="1")
    for s in ("fc02", "bt12", "bt13", "bt15"):
        print(f"== {s}", flush=True)
        subprocess.run([*PY, "quick_fix.py"], cwd=SETS / s / "_data", env=env, check=True)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    what = sys.argv[1:] or ["dzbt12", "quick_fixes"]
    if "dzbt12" in what:
        dzbt12()
    if "quick_fixes" in what:
        quick_fixes()


if __name__ == "__main__":
    main()
