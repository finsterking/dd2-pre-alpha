"""One step from an edited hand_encodings.py to the game (the game must be closed):
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> BT15 pack -> quick_install.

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
MOD_ID = "vintage_bt15"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
TD14 = HERE.parents[1] / "td14"                 # TD14 Seeker of Hope lives inside this mod (as TD13 inside vintage_bt13)
TD14_LIST = ("TD14/001:1,TD14/002:2,TD14/003:4,TD14/004:4,TD14/005:1,TD14/006:1,TD14/007:4,TD14/008:2,TD14/009:4,TD14/010:4,"
             "TD14/011:4,TD14/012:2,TD14/013:1,TD14/014:4,TD14/015:4,TD14/016:4,TD14/017:4")   # en.cf-vanguard.com/products/td14
PACK = {"sort": "1015", "featured": ["BT15/005", "BT15/000", "BT15/002"],
        "name_en": "[BT15] Infinite Rebirth", "name_jp": "【BT15】\n無限転生",
        "desc_en": "Booster pack with Aqua Force, Link Joker, Shadow Paladin, Kagero, Gold Paladin, Megacolony and Pale Moon. "
                   "(fan-made)",
        "desc_jp": "アクアフォース・リンクジョーカー・シャドウパラディン・かげろう・ゴールドパラディン・メガコロニー・ペイルムーンを収録した"
                   "ブースターパックです（ファンメイド）"}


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
    run("apply_donor_texts.py")       # 2026-11-15: the author's rechecked texts + flavor (donor DZ-BT12.1.1)
    run("coverage.py")
    for step in ("fix_texts.py", "apply_preview.py", "apply_same_shape.py", "apply_hand.py", "coverage.py"):
        run(step, cwd=TD14 / "_data")
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    pack = HERE.parent / "pack"
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    run(str(PIPE / "add_deck.py"), "--code", "TD14", "--cards", str(cards), "--key", "TD14/001", "--first", "TD14/013",
        "--clan", "Royal Paladin", "--name-en", "[TD14] Seeker of Hope", "--name-jp", "【TD14】\\n希望の探索者",
        "--desc-en", "Trial deck with Royal Paladin: the first Legion. (fan-made)",
        "--desc-jp", "ロイヤルパラディンのトライアルデッキ、双闘の始まりです（ファンメイド）", "--list", TD14_LIST, cwd=PIPE)
    with tempfile.TemporaryDirectory(prefix="bt15_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("BT15/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "BT15", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only),
            "--rates-from", "BT09", "--logo", str(pack / "bt15_logo.png"), "--art", str(pack / "bt15_pack.png"),
            "--featured", *PACK["featured"], "--name-en", PACK["name_en"], "--name-jp", PACK["name_jp"],
            "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "BT15", "--logo", str(pack / "bt15_logo.png"),
        "--art", str(pack / "bt15_pack.png"), "--rates-from", "BT09", "--deck", "TD14", str(TD14 / "pack" / "td14_deck.png"), cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (as fc02 / bt13)
        print(f"{MOD_ID} built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nBT15 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
