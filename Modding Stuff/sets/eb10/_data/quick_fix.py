"""One step from the specs to the game (the game must be closed), as sets/fc02/_data/quick_fix.py:
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> EB10 pack (tile 75, engine g_extra_shop row since 10.6.109) -> make_shared_assets -> quick_install.

python -E quick_fix.py [--no-install]     (--no-install: everything up to make_shared_assets, no quick_install;
                                          2026-11-21: build now, install on the user's OK)
"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PY = [sys.executable, "-E", "-X", "utf8"]
MOD_ID = "vintage_eb10"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
PACK = {"sort": "1109", "featured": ["EB10/001B", "EB10/002B", "EB10/003B"],
        "name_en": "[EB10] Divas Duet", "name_jp": "【EB10】\\n歌姫の二重奏",
        "desc_en": "Extra booster with Bermuda Triangle. (fan-made)",
        "desc_jp": "バミューダ△を収録したエクストラブースターです（ファンメイド）"}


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
    for step in ("fix_texts.py", "apply_preview.py", "apply_same_shape.py", "apply_hand.py", "make_sp.py", "coverage.py"):
        run(step)
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="eb10_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("EB10/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "EB10", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only), "--rates-from", "EB05", "--logo", str(pack / "eb10_logo.png"), "--art", str(pack / "eb10_pack.png"),
            "--featured", *PACK["featured"], "--name-en", PACK["name_en"], "--name-jp", PACK["name_jp"],
            "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "EB10", "--logo", str(pack / "eb10_logo.png"),
        "--art", str(pack / "eb10_pack.png"), "--rates-from", "EB05", cwd=PIPE)
    run(str(PIPE / "shop_texts.py"), cwd=PIPE)
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    if "--no-install" in sys.argv:
        print(f"\nEB10 {version} built (mods/{MOD_ID} + shared), NOT installed: quick_install.py --changed {MOD_ID} shared")
        return
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nEB10 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
