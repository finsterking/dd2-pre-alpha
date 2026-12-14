"""One step from an edited hand_encodings.py to the game (about two minutes; the game must be closed):
fix_texts -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs -> BT14 pack -> quick_install.
TD14 (Seeker of Hope) is not made yet: when it is, add its deck here as sets/bt13/_data/quick_fix.py does TD13's.

python -E quick_fix.py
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
MOD_ID = "vintage_bt14"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"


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
    run("fix_texts.py")
    run("apply_hand.py")
    run("make_sp.py")
    run("coverage.py")
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    pack = HERE.parent / "pack"
    with tempfile.TemporaryDirectory(prefix="bt14_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("BT14/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--cards", str(only), "--code", "BT14", "--sort", "1014", "--template", "BT10",
            "--rates-from", "BT09", "--logo", str(pack / "bt14_logo.png"), "--art", str(pack / "bt14_pack.png"),
            "--featured", "BT14/001", "BT14/002", "BT14/006", "--name-en", "[BT14] Brilliant Strike",
            "--name-jp", "【BT14】\\n光輝迅雷",
            "--desc-en", "Booster pack with Royal Paladin, Gold Paladin, Kagero, Narukami, Genesis, Murakumo and Neo Nectar. "
                         "(fan-made)",
            "--desc-jp", "ロイヤルパラディン・ゴールドパラディン・かげろう・なるかみ・ジェネシス・むらくも・ネオネクタールを収録した"
                         "ブースターパックです（ファンメイド）",
            "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "BT14", "--logo", str(pack / "bt14_logo.png"),
        "--art", str(pack / "bt14_pack.png"), "--rates-from", "BT09", cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # build only (as bt11 / fc02): shared + install left to the caller
        print("bt14 built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nBT14 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
