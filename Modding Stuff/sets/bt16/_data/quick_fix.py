"""One step from an edited hand_encodings.py to the game (the game must be closed):
fix_texts -> apply_preview -> apply_same_shape -> apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs
-> BT16 pack -> quick_install.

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
MOD_ID = "vintage_bt16"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
TD16_LIST = ("TD16/001:1,TD16/002:4,TD16/003:2,TD16/004:4,TD16/005:1,TD16/006:1,TD16/007:4,TD16/008:2,TD16/009:4,TD16/010:4,"
             "TD16/011:4,TD16/012:2,TD16/013:1,TD16/014:4,TD16/015:4,TD16/016:4,TD16/017:4")   # en.cf-vanguard.com/products/td16
PACK = {"sort": "1016", "featured": ["BT16/001", "BT16/002", "BT16/003"],
        "name_en": "[BT16] Legion of Dragons & Blades", "name_jp": "【BT16】\\n竜剣双闘",
        "desc_en": "Booster pack with Royal Paladin, Gold Paladin, Dragon Empire, Narukami, Aqua Force, Link Joker and Spike Brothers. (fan-made)",
        "desc_jp": "ロイヤルパラディン・ゴールドパラディン・ドラゴンエンパイア・ナルカミ・アクアフォース・リンクジョーカー・スパイクブラザーズを収録したブースターパックです（ファンメイド）"}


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
    run(str(PIPE / "add_deck.py"), "--code", "TD16", "--cards", str(cards), "--key", "TD16/001", "--first", "TD16/013",
        "--clan", "Gold Paladin", "--name-en", "[TD16] Divine Judgment of the Bluish Flames", "--name-jp", "【TD16】\\n聖裁の青き炎",
        "--desc-en", "Trial deck with Gold Paladin Liberators. (fan-made)",
        "--desc-jp", "ゴールドパラディンのトライアルデッキです（ファンメイド）", "--list", TD16_LIST, "--rid", "289", cwd=PIPE)
    with tempfile.TemporaryDirectory(prefix="bt16_pack_") as assets:
        only = Path(assets) / "cards_of_pack.json"
        only.write_text(json.dumps([c for c in json.loads(cards.read_text(encoding="utf-8-sig"))
                                    if c["card_number"].startswith("BT16/")]), encoding="utf-8")
        run(str(PIPE / "add_pack.py"), "--mod", MOD_ID, "--code", "BT16", "--sort", PACK["sort"], "--template", "BT10",
            "--cards", str(only),
            "--rates-from", "BT09", "--logo", str(pack / "bt16_logo.png"), "--art", str(pack / "bt16_pack.png"),
            "--featured", *PACK["featured"], "--name-en", PACK["name_en"], "--name-jp", PACK["name_jp"],
            "--desc-en", PACK["desc_en"], "--desc-jp", PACK["desc_jp"], "--assets-out", assets, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--code", "BT16", "--logo", str(pack / "bt16_logo.png"),
        "--art", str(pack / "bt16_pack.png"), "--rates-from", "BT09", "--deck", "TD16", str(pack / "td16_deck.png"), cwd=PIPE)
    if os.environ.get("QUICK_FIX_NO_INSTALL"):      # several sets + an engine in one install (2026-11-09)
        print(f"{MOD_ID} built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, "shared", cwd=PIPE)
    print(f"\nBT16 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
