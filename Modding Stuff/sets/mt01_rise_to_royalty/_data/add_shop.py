"""Shop for MT01 (2026-11-16): the printed Mega Trial Deck under Buy Deck -> VG-TD (tab 5; tab 6 crashed, see
sets/g_td01_td03/_data/add_shop.py). MT01 is all reprints: the 10 cards the game already had keep their old printings, so
add_deck gets the mod's cards.json plus those 10 codes. Box art = the user's B:\\Cardfight Vanguard\\Hd Cardfight logos\\Decks\\MT01.png
(../pack/mt01_deck.png = that box cut to its edges and stood on end, rotated 90 degrees: the wide box showed tiny in the tall
shop tile; user picked this 2026-11-16). build_mods.py --to-mods runs this; safe to rerun.
Then merge_shared.py + make_shared_assets.py + quick_install.py --changed vintage_mt01 shared (the game must be closed).

python -E -X utf8 add_shop.py
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SET = HERE.parent
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
MOD_ID = "vintage_mt01"
CARDS = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
REPRINTS = {"BT10/021": 10021, "TD01/002": 14001, "EB03/033": 19232, "BT01/021": 15020, "BT02/056": 15255,   # vintage_bt10 / retail
            "BT01/042": 15041, "TD01/013": 14008, "BT01/045": 15044, "BT01/046": 15045, "BT01/047": 15046}


def run(*cmd):
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", *map(str, cmd)], cwd=PIPE, capture_output=True, text=True,
                       encoding="utf-8")
    print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "")
    if r.returncode:
        sys.exit(r.stdout + r.stderr)


def main():
    lines = (SET / "decks" / "mt01_royal_paladin.txt").read_text(encoding="utf-8").splitlines()
    first = next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("first:"))
    items = [m.groups() for m in (re.match(r"^(\d+) (\S+)", ln) for ln in lines) if m]
    cards = json.loads(CARDS.read_text(encoding="utf-8-sig"))
    cards += [{"card_number": c, "card_id": i} for c, i in REPRINTS.items()]
    with tempfile.TemporaryDirectory(prefix="mt01_shop_") as tmp:
        merged = Path(tmp) / "cards.json"
        merged.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")
        run(PIPE / "add_deck.py", "--code", "MT01", "--cards", merged, "--key", "MT01/001", "--first", first,
            "--clan", "Royal Paladin", "--name-en", "[MT01] Rise to Royalty", "--name-jp", "【MT01】\\nライズ・トゥ・ロイヤルティ",
            "--desc-en", "Mega Trial Deck with Royal Paladin and Sanctuary Guard Dragon. (fan-made)",
            "--desc-jp", "ロイヤルパラディンのメガトライアルデッキです（ファンメイド）",
            "--list", ",".join(f"{c}:{n}" for n, c in items), "--rid", 284, "--tab", 5)   # 284: free in every recipe table + shop (G-TD has 285-287)
    run(PIPE / "replace_pack_art.py", "--mod", MOD_ID, "--deck", "MT01", SET / "pack" / "mt01_deck.png")


if __name__ == "__main__":
    main()
