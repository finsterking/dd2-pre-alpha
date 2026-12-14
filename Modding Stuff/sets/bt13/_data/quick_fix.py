"""One step from an edited hand_encodings.py to the game (about two minutes; the game must be closed):
fix_texts -> apply_hand -> make_sp -> coverage (BT13 and TD13) -> build_mods (version +0.0.1) -> check_refs -> TD13 deck -> BT13 pack -> quick_install.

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
MOD_ID = "vintage_bt13"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
TD13 = HERE.parents[1] / "td13"
# official list: cardfight.fandom.com/wiki/Trial_Deck_13:_Successor_of_the_Sacred_Regalia
TD13_LIST = ("TD13/001:1,TD13/002:2,TD13/003:4,TD13/004:4,TD13/005:2,TD13/006:1,TD13/007:4,TD13/008:4,TD13/009:2,"
             "TD13/010:1,TD13/011:4,TD13/012:4,TD13/013:1,TD13/014:4,TD13/015:4,TD13/016:4,TD13/017:4")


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
    for step in ("fix_texts.py", "apply_hand.py", "coverage.py"):
        run(step, cwd=TD13 / "_data")
    run("build_mods.py", version)
    run("check_refs.py")              # a missing scheduled / granted row crashes the game
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    run(str(PIPE / "add_deck.py"), "--code", "TD13", "--cards", str(cards), "--key", "TD13/001", "--first", "TD13/013",
        "--clan", "Genesis", "--name-en", "[TD13] Successor of the Sacred Regalia", "--name-jp", "【TD13】\\n神器の伝承者",
        "--desc-en", "Trial deck with Genesis. (fan-made)",
        "--desc-jp", "ジェネシスのトライアルデッキです（ファンメイド）", "--list", TD13_LIST, cwd=PIPE)
    pack = HERE.parent / "pack"
    with tempfile.TemporaryDirectory(prefix="bt13_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"    # one mod, two sets: the pack lists only its own cards
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("BT13/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--cards", str(only), "--code", "BT13", "--sort", "1013", "--template", "BT10",
            "--rates-from", "BT09", "--logo", str(pack / "bt13_logo.png"), "--art", str(pack / "bt13_pack.png"),
            "--featured", "BT13/001", "BT13/005", "BT13/007", "--name-en", "[BT13] Catastrophic Outbreak",
            "--name-jp", "【BT13】\\n絶禍繚乱",
            "--desc-en", "Booster pack with Angel Feather, Nubatama, Nova Grappler, Dimension Police, Link Joker, Aqua Force, "
                         "Granblue and Great Nature. (fan-made)",
            "--desc-jp", "エンジェルフェザー・ぬばたま・ノヴァグラップラー・ディメンジョンポリス・リンクジョーカー・アクアフォース・"
                         "グランブルー・グレートネイチャーを収録したブースターパックです（ファンメイド）",
            "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "BT13", "--logo", str(pack / "bt13_logo.png"),
        "--art", str(pack / "bt13_pack.png"), "--rates-from", "BT09", "--deck", "TD13", str(TD13 / "pack" / "td13_deck.png"), cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (2026-11-09)
        print(f"{MOD_ID} built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nBT13 + TD13 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
