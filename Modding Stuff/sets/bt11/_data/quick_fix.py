"""One step from an edited hand_encodings.py to the game (about a minute or two; the game must be closed):
apply_hand.py -> coverage.py -> build_mods.py (both vintage mods, version +0.0.1) -> quick_install.py.

python -E quick_fix.py            ("BT11 Quick Install.cmd" in Modding Stuff runs this)
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PY = [sys.executable, "-E", "-X", "utf8"]


def run(*cmd, cwd=HERE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    tasks = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True).stdout
    if b"vgdd2.exe" in tasks.lower():
        raise SystemExit("Close the game first.")
    t0 = time.time()
    info = json.loads((GAME / "Modding Stuff" / "source" / "mods" / "vintage_bt11" / "mod.json").read_text(encoding="utf-8-sig"))
    major, minor, patch = (int(x) for x in info["version"].split("."))
    version = f"{major}.{minor}.{patch + 1}"
    run("apply_hand.py")
    run("make_sp.py")
    run("coverage.py")
    # full mod build (the asset packages also carry the card table bundles), then the shop art again
    run("build_mods.py", version, "bt11", "td")
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    pack = HERE.parent / "pack"
    run(str(PIPE / "replace_pack_art.py"), "--mod", "vintage_td10_td11", "--deck", "TD10", str(pack / "td10_deck.png"),
        "--deck", "TD11", str(pack / "td11_deck.png"), cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", "vintage_bt11", "--code", "BT11", "--logo", str(pack / "bt11_logo.png"),
        "--art", str(pack / "bt11_pack.png"), "--rates-from", "BT09", cwd=PIPE)
    # the pack's card list and rates follow the mod's cards (add_pack replaces its earlier rows; the rate file is read
    # from the mounted shared package)
    with tempfile.TemporaryDirectory(prefix="bt11_pack_") as assets:
        run(str(PIPE / "add_pack.py"), "--mod", "vintage_bt11", "--code", "BT11", "--sort", "1011", "--template", "BT10",
            "--rates-from", "BT09", "--logo", str(pack / "bt11_logo.png"), "--art", str(pack / "bt11_pack.png"),
            "--featured", "BT11/004", "BT11/001", "BT11/005", "--name-en", "[BT11] Seal Dragons Unleashed",
            "--name-jp", "【BT11】\n封竜解放",
            "--desc-en", "Booster pack with Kagero, Angel Feather, Aqua Force, Tachikaze, Narukami and Genesis. (fan-made)",
            "--desc-jp", "かげろう・エンジェルフェザー・アクアフォース・たちかぜ・なるかみ・ジェネシスを収録したブースターパックです（ファンメイド）",
            "--assets-out", assets, cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (2026-11-09)
        print("built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", "vintage_bt11", "vintage_td10_td11", cwd=PIPE)
    print(f"\nBT11 / TD {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
