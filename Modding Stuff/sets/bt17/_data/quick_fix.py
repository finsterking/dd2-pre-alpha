"""One step from an edited hand_encodings.py to the game (the game must be closed):
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> BT17 pack -> quick_install.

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
MOD_ID = "vintage_bt17"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
TD17_LIST = ("TD17/001:1,TD17/002:4,TD17/003:2,TD17/004:4,TD17/005:1,TD17/006:1,TD17/007:4,TD17/008:2,TD17/009:4,TD17/010:4,"
             "TD17/011:4,TD17/012:2,TD17/013:1,TD17/014:4,TD17/015:4,TD17/016:4,TD17/017:4")   # TD17's count pattern (the official TD17 list was not looked up)
PACK = {"sort": "1017", "featured": ["BT17/001", "BT17/002", "BT17/003"],
        "name_en": "[BT17] Blazing Perdition", "name_jp": "【BT17】\\n煉獄焔舞",
        "desc_en": "Booster pack with Kagero, Link Joker, Nova Grappler, Dimension Police, Neo Nectar, Granblue and Tachikaze. (fan-made)",
        "desc_jp": "かげろう・リンクジョーカー・ノヴァグラップラー・ディメンジョンポリス・ネオネクタール・グランブルー・たちかぜを収録したブースターパックです（ファンメイド）"}


def run(*cmd, cwd=HERE):
    r = subprocess.run([*PY, *cmd], cwd=cwd)
    if r.returncode:
        raise SystemExit(r.returncode)


def main():
    tasks = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True).stdout
    if b"vgdd2.exe" in tasks.lower():
        raise SystemExit("Close the game first.")
    t0 = time.time()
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
    run(str(PIPE / "add_deck.py"), "--code", "TD17", "--cards", str(cards), "--key", "TD17/001", "--first", "TD17/013",
        "--clan", "Link Joker", "--name-en", "[TD17] Will of the Locked Dragon", "--name-jp", "【TD17】\\n呪縛竜の意志",
        "--desc-en", "Trial deck with Link Joker Star-vaders. (fan-made)",
        "--desc-jp", "リンクジョーカーのトライアルデッキです（ファンメイド）", "--list", TD17_LIST, "--rid", "288", cwd=PIPE)
    with tempfile.TemporaryDirectory(prefix="bt17_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("BT17/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "BT17", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only),
            "--rates-from", "BT09", "--logo", str(pack / "bt17_logo.png"), "--art", str(pack / "bt17_pack.png"),
            "--featured", *PACK["featured"], "--name-en", PACK["name_en"], "--name-jp", PACK["name_jp"],
            "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "BT17", "--logo", str(pack / "bt17_logo.png"),
        "--art", str(pack / "bt17_pack.png"), "--rates-from", "BT09", "--deck", "TD17", str(pack / "td17_deck.png"), cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (2026-11-09)
        print(f"{MOD_ID} {version} built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nBT17 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
