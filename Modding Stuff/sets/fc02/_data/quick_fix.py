"""One step from the specs to the game (the game must be closed), as sets/bt15/_data/quick_fix.py without a trial deck:
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> FC02 pack -> make_shared_assets -> quick_install.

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
MOD_ID = "vintage_fc02"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
PACK = {"sort": "1110", "featured": ["FC02/001", "FC02/002", "FC02/018"],
        "name_en": "[FC02] Fighters Collection 2014", "name_jp": "【FC02】ファイターズコレクション2014",
        "desc_en": "Included card examples: \"Splitting Seeker, Brutus,\" \"Brawler, Shotgun Blow Dragon,\" and \"Edict Star-vader, Halcion.\"",
        "desc_jp": "「両断の探索者 ブルータス」や「喧嘩屋 ショットガンブロー・ドラゴン」、「勅令の星輝兵 ハルシウム」等が収録されています"}


def run(*cmd, cwd=HERE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    tasks = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True).stdout
    if b"vgdd2.exe" in tasks.lower():
        raise SystemExit("Close the game first.")
    t0 = time.time()
    major, minor, patch = (int(x) for x in json.loads(MOD.read_text(encoding="utf-8-sig"))["version"].split("."))
    version = f"{major}.{minor}.{patch + 1}"
    for step in ("fix_texts.py", "apply_preview.py", "apply_same_shape.py", "apply_hand.py", "make_sp.py", "coverage.py"):
        run(step)
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    with tempfile.TemporaryDirectory(prefix="fc02_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith(("FC02/", "PR/013", "PR/014", "PR/015", "PR/016")) or c["card_number"].endswith("EN")]), encoding="utf-8")   # + the Legion Campaign promos (user 2026-11-08)
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "FC02", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only), "--rates-from", "BT09", "--logo", str(pack / "fc02_logo.png"), "--art", str(pack / "fc02_pack.png"),
            "--featured", *PACK["featured"], "--name-en", PACK["name_en"], "--name-jp", PACK["name_jp"],
            "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "FC02", "--logo", str(pack / "fc02_logo.png"),
        "--art", str(pack / "fc02_pack.png"), "--rates-from", "BT09", cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (2026-11-09)
        print(f"{MOD_ID} built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nFC02 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
