"""Shop for G-TD04 (2026-11-17, from G-TD01..03's): the printed trial deck under Buy Deck -> VG-TD (tab 5, as TD16 / TD17).
A separate "G-TD" button (tab 6 + shop_msg.mbb section 5 row via add_shop_tab.py) CRASHED the game when the shop loaded and
the button never showed (user, 2026-11-12): the shop did not take our shop_msg copy from mods/shared/assets_extra, so the
tab-6 rows pointed at a button that does not exist. Decks (add_deck.py: 50 cards + the 2 G units in the recipe list, as the game's D-SS03 recipe 11), box art = the
user's box images in ../pack (replace_pack_art.py --deck). Recipe id 228 (2026-11-20 renumbered from 283: the author's CPU decks grow from 280; G-TD01..05 = 225-229). Safe to rerun.
Then make_shared_assets.py + quick_install.py --changed vintage_g_td04 shared (the game must be closed).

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
MOD_ID = "vintage_g_td04"
CARDS = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID / "data" / "cards.json"
DECKS = {  # code: (deck file, clan, recipe id, EN name, JP name, EN description, JP description)
    "G-TD04": ("g_td04_aqua_force", "Aqua Force", 228, "[G-TD04] Blue Cavalry of the Divine Marine Spirits",
               "【G-TD04】\\n蒼騎天嵐", "G trial deck of Aqua Force with \"Marine General of the Heavenly Scales, Tidal Bore Dragon.\" (fan-made)",
               "Aqua ForceのGトライアルデッキです（ファンメイド）"),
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
    art = []
    for code, (deck, clan, rid, name_en, name_jp, desc_en, desc_jp) in DECKS.items():
        lines = (SET / "decks" / f"{deck}.txt").read_text(encoding="utf-8").splitlines()
        first = next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("first:"))
        items = [m.groups() for m in (re.match(r"^(\d+) (\S+)", ln) for ln in lines) if m]
        run(PIPE / "add_deck.py", "--code", code, "--cards", CARDS, "--key", f"{code}/001", "--first", first, "--clan", clan,
            "--name-en", name_en, "--name-jp", name_jp, "--desc-en", desc_en, "--desc-jp", desc_jp,
            "--list", ",".join(f"{c}:{n}" for n, c in items), "--rid", rid, "--tab", tab)
        art += ["--deck", code, SET / "pack" / f"{code.lower()}_deck.png"]   # from B:\...\Hd Cardfight logos\Decks\gtd0N.png
    run(PIPE / "replace_pack_art.py", "--mod", MOD_ID, *art)


if __name__ == "__main__":
    main()
