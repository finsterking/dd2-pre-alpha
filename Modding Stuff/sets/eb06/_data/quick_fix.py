"""One step from an edited hand_encodings.py to the game (the game must be closed):
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> EB06 + EB09 packs -> quick_install.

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
MOD_ID = "vintage_eb06_eb09"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
PACKS = {
    "EB06": {"sort": "1105", "featured": ["EB06/001", "EB06/002", "EB06/003"],
             "name_en": "[EB06] Dazzling Divas", "name_jp": "【EB06】\\n綺羅の歌姫",
             "desc_en": "Extra booster with Bermuda Triangle. (fan-made)",
             "desc_jp": "バミューダ△を収録したエクストラブースターです（ファンメイド）"},
    "EB09": {"sort": "1108", "featured": ["EB09/001", "EB09/002", "EB09/003"],
             "name_en": "[EB09] Divine Dragon Progression", "name_jp": "【EB09】\\n創世の竜神",
             "desc_en": "Extra booster with Kagero. (fan-made)",
             "desc_jp": "かげろうを収録したエクストラブースターです（ファンメイド）"},
}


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
    run("apply_preview.py")           # placeholders and reprints only: hand encodings are never touched
    run("apply_same_shape.py")
    run("apply_hand.py")
    run("make_sp.py")
    run("coverage.py")
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    for code, p in PACKS.items():
        low = code.lower()
        with tempfile.TemporaryDirectory(prefix=low + "_pack_") as assets:
            only = Path(assets) / "cards_of_pack.json"    # one mod, two sets: each pack lists only its own cards
            only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                        if c["card_number"].startswith(code + "/")]), encoding="utf-8")
            run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", code, "--sort", p["sort"], "--template", "BT10",
                "--cards", str(only),
                "--rates-from", "EB05", "--logo", str(pack / f"{low}_logo.png"), "--art", str(pack / f"{low}_pack.png"),
                "--featured", *p["featured"], "--name-en", p["name_en"], "--name-jp", p["name_jp"],
                "--desc-en", p["desc_en"], "--desc-jp", p["desc_jp"], "--assets-out", assets, cwd=PIPE)
        run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", code, "--logo", str(pack / f"{low}_logo.png"),
            "--art", str(pack / f"{low}_pack.png"), "--rates-from", "EB05", cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # build only (as bt11 / fc02): shared + install left to the caller
        print("eb06 built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nEB06 + EB09 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
