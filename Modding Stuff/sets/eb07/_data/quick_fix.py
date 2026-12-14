"""One step from an edited hand_encodings.py to the game (about two minutes; the game must be closed):
apply_hand -> make_sp -> coverage -> build_mods (version +0.0.1) -> check_refs -> EB07 + EB08 packs, TD12 shop deck ->
quick_install.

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
MOD_ID = "vintage_eb07_eb08_td12"
MOD = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "mod.json"
PACKS = {
    "EB07": {"sort": "1106", "featured": ["EB07/001", "EB07/002", "EB07/003"],
             "name_en": "[EB07] Mystical Magus", "name_jp": "【EB07】\\n神秘の預言者",
             "desc_en": "Extra booster with Oracle Think Tank. (fan-made)",
             "desc_jp": "オラクルシンクタンクを収録したエクストラブースターです（ファンメイド）"},
    "EB08": {"sort": "1107", "featured": ["EB08/001", "EB08/002", "EB08/003"],
             "name_en": "[EB08] Champions of the Cosmos", "name_jp": "【EB08】\\n銀河の闘士",
             "desc_en": "Extra booster with Nova Grappler. (fan-made)",
             "desc_jp": "ノヴァグラップラーを収録したエクストラブースターです（ファンメイド）"},
}
TD12_LIST = ("TD12/001:1,TD12/002:2,TD12/003:4,TD12/004:4,TD12/005:1,TD12/006:1,TD12/007:4,TD12/008:2,TD12/009:4,"
             "TD12/010:4,TD12/011:2,TD12/012:4,TD12/013:1,TD12/014:4,TD12/015:4,TD12/016:4,TD12/017:4")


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
    cards = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
    run(str(PIPE / "add_deck.py"), "--code", "TD12", "--cards", str(cards), "--key", "TD12/001", "--first", "TD12/013",
        "--clan", "Dimension Police", "--name-en", "[TD12] Dimensional Brave Kaiser", "--name-jp", "【TD12】\\n超次元の勇者",
        "--desc-en", "Trial deck with Dimension Police. (fan-made)",
        "--desc-jp", "ディメンジョンポリスのトライアルデッキです（ファンメイド）", "--list", TD12_LIST, cwd=PIPE)
    run(str(PIPE / "replace_pack_art.py"), "--mod", MOD_ID, "--deck", "TD12", str(pack / "td12_deck.png"), cwd=PIPE)
    for code, p in PACKS.items():
        low = code.lower()
        with tempfile.TemporaryDirectory(prefix=low + "_pack_") as assets:
            only = Path(assets) / "cards_of_pack.json"    # one mod, three sets: each pack lists only its own cards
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
        print("eb07 built with its pack; make_shared_assets + quick_install left to the caller")
        return
    run(str(PIPE / "make_shared_assets.py"), cwd=PIPE)
    run(str(PIPE / "quick_install.py"), "--changed", MOD_ID, cwd=PIPE)
    print(f"\nTD12 + EB07 + EB08 {version} is in the game ({time.time() - t0:.0f} s). Checklist: {HERE / 'coverage.md'}")


if __name__ == "__main__":
    main()
