"""One step from an edited hand_encodings.py to the game (about two minutes; the game must be closed):
apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs -> pack art, card list and rates ->
quick_install.

python -E quick_fix.py            ("BT12 Quick Install.cmd" in Modding Stuff runs this)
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
MOD = GAME / "Modding Stuff" / "source" / "mods" / "vintage_bt12" / "mod.json"


def run(*cmd, cwd=HERE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    tasks = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True).stdout
    if b"vgdd2.exe" in tasks.lower():
        raise SystemExit("Close the game first.")
    t0 = time.time()
    version = "0.1.0"
    if MOD.exists():
        major, minor, patch = (int(x) for x in json.loads(MOD.read_text(encoding="utf-8-sig"))["version"].split("."))
        version = f"{major}.{minor}.{patch + 1}"
    run("apply_hand.py")
    run("make_sp.py")
    run("coverage.py")
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    pack = HERE.parent / "pack"
    run(str(PIPE / "replace_pack_art.py"), "--mod", "vintage_bt12", "--code", "BT12", "--logo", str(pack / "bt12_logo.png"),
        "--art", str(pack / "bt12_pack.png"), "--rates-from", "BT09", cwd=PIPE)
    with tempfile.TemporaryDirectory(prefix="bt12_pack_") as assets:
        run(str(PIPE / "add_pack.py"), "--mod", "vintage_bt12", "--code", "BT12", "--sort", "1012", "--template", "BT10",
            "--rates-from", "BT09", "--logo", str(pack / "bt12_logo.png"), "--art", str(pack / "bt12_pack.png"),
            "--featured", "BT12/005", "BT12/001", "BT12/007", "--name-en", "[BT12] Binding Force of the Black Rings",
            "--name-jp", "【BT12】\\n黒輪縛鎖",
            "--desc-en", "Booster pack with Link Joker, Shadow Paladin, Gold Paladin, Narukami, Dark Irregulars and "
                         "Pale Moon. (fan-made)",
            "--desc-jp", "リンクジョーカー・シャドウパラディン・ゴールドパラディン・なるかみ・ダークイレギュラーズ・ペイルムーンを"
                         "収録したブースターパックです（ファンメイド）",
            "--assets-out", assets, cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (as fc02 / bt13)
        print("vintage_bt12 built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", "vintage_bt12", cwd=PIPE)
    print(f"\nBT12 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
