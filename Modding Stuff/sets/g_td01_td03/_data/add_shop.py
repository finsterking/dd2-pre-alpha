"""Shop for G-TD01..03 (2026-11-12): the three printed trial decks under Buy Deck -> VG-TD (tab 5, as TD16 / TD17).
A separate "G-TD" button (tab 6 + shop_msg.mbb section 5 row via add_shop_tab.py) CRASHED the game when the shop loaded and
the button never showed (user, 2026-11-12): the shop did not take our shop_msg copy from mods/shared/assets_extra, so the
tab-6 rows pointed at a button that does not exist. Decks (add_deck.py: 50 cards + the 2 G units in the recipe list, as the game's D-SS03 recipe 11), box art = the
user's box images in ../pack (replace_pack_art.py --deck). Recipe ids 225 / 226 / 227 in our loader (the tester pack / author PR: 166 / 167 / 168; 2026-11-20 renumbered from 287-285, in place: the author's CPU decks grow from 280). Safe to rerun.
Then make_shared_assets.py + quick_install.py --changed vintage_g_td01_td02 vintage_g_td03 shared (the game must be closed).

python -E -X utf8 add_shop.py
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SET = HERE.parent
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
MOD_DECKS = {
    "vintage_g_td01_td02": ("G-TD01", "G-TD02"),
    "vintage_g_td03": ("G-TD03",),
}
DECKS = {  # code: (deck file, clan, recipe id, EN name, JP name, EN description, JP description)
    "G-TD01": ("g_td01_gear_chronicle", "Gear Chronicle", 225, "[G-TD01] Awakening of the Interdimensional Dragon",
               "【G-TD01】\\n覚醒の時空竜", "G trial deck with Gear Chronicle and Interdimensional Dragon, Mystery-flare Dragon. (fan-made)",
               "ギアクロニクルのGトライアルデッキです（ファンメイド）"),
    "G-TD02": ("g_td02_royal_paladin", "Royal Paladin", 226, "[G-TD02] Divine Swordsman of the Shiny Star",
               "【G-TD02】\\n明星の聖剣士", "G trial deck with Royal Paladin and Shrouded Divine Knight, Gablade. (fan-made)",
               "ロイヤルパラディンのGトライアルデッキです（ファンメイド）"),
    "G-TD03": ("g_td03_neo_nectar", "Neo Nectar", 227, "[G-TD03] Flower Maiden of Purity",
               "【G-TD03】\\n純真の花乙女", "G trial deck with Neo Nectar and Flower Princess of Spring, Arborea. (fan-made)",
               "ネオネクタールのGトライアルデッキです（ファンメイド）"),
}


def run(*cmd):
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", *map(str, cmd)], cwd=PIPE, capture_output=True, text=True,
                       encoding="utf-8")
    print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "")
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def main():
    tab = 5                                       # VG-TD; tab 6 crashed (see the docstring)
    mod_ids = sys.argv[1:] if len(sys.argv) > 1 else list(MOD_DECKS)
    for mod_id in mod_ids:
        cards = GAME / "Modding Stuff" / "source" / "mods" / mod_id / "data" / "cards.json"
        art = []
        for code in MOD_DECKS[mod_id]:
            deck, clan, rid, name_en, name_jp, desc_en, desc_jp = DECKS[code]
            lines = (SET / "decks" / f"{deck}.txt").read_text(encoding="utf-8").splitlines()
            first = next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("first:"))
            items = [m.groups() for m in (re.match(r"^(\d+) (\S+)", ln) for ln in lines) if m]
            run(PIPE / "add_deck.py", "--code", code, "--cards", cards, "--key", f"{code}/001", "--first", first, "--clan", clan,
                "--name-en", name_en, "--name-jp", name_jp, "--desc-en", desc_en, "--desc-jp", desc_jp,
                "--list", ",".join(f"{c}:{n}" for n, c in items), "--rid", rid, "--tab", tab)
            art += ["--deck", code, SET / "pack" / f"{code.lower()}_deck.png"]   # from B:\...\Hd Cardfight logos\Decks\gtd0N.png
        run(PIPE / "replace_pack_art.py", "--mod", mod_id, *art)


if __name__ == "__main__":
    main()
