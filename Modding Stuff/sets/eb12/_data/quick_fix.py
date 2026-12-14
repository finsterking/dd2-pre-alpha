"""One step from the specs to the game (the game must be closed), as sets/fc02/_data/quick_fix.py:
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> EB12 pack (tile 75, engine g_extra_shop row since 10.6.109) -> make_shared_assets -> quick_install.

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
MOD_ID = "vintage_eb12"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
PACK = {"sort": "1112", "featured": ["EB12/001", "EB12/002", "EB12/003"],
        "name_en": "[EB12] Waltz of the Goddess", "name_jp": "【EB12】\\n女神の円舞曲",
        "desc_en": "Extra booster with Genesis. (fan-made)",
        "desc_jp": "ジェネシスを収録したエクストラブースターです（ファンメイド）"}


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
    with tempfile.TemporaryDirectory(prefix="eb12_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("EB12/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "EB12", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only), "--rates-from", "EB05", "--logo", str(pack / "eb12_logo.png"), "--art", str(pack / "eb12_pack.png"),
            "--featured", *PACK["featured"], "--name-en", PACK["name_en"], "--name-jp", PACK["name_jp"],
            "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "EB12", "--logo", str(pack / "eb12_logo.png"),
        "--art", str(pack / "eb12_pack.png"), "--rates-from", "EB05", cwd=PIPE)
    run(str(PIPE / "shop_texts.py"), cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (2026-11-09)
        print(f"{MOD_ID} {version} built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nEB12 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
