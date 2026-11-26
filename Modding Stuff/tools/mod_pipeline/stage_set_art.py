"""Stage HD pack / logo / deck art for sets ahead of time (user 2026-11-18: "add the rest of the art ahead of time").

python -X utf8 stage_set_art.py [SOURCE_DIR] [--dry]
SOURCE_DIR (default B:\\Cardfight Vanguard\\Hd Cardfight logos) holds Legos/<key>_logo.png, Packs/<key>.png, Decks/<key>.png.
Each file goes to sets/<set folder>/pack/ under the names make_tester_addon / the set builds use
(gbt03_logo.png, gbt03_pack.png, g-td06_deck.png); a set with no folder yet gets sets/_art_ready/<CODE>/.
An existing file is never overwritten (a differing one is reported). Non-G vintage art is the author's or ours already: listed only.
"""
import hashlib
import re
import shutil
import sys
from pathlib import Path

SETS = Path(__file__).resolve().parents[2] / "sets"
# B: key prefix -> code prefix (G era only)
PREFIX = {"gbt": "G-BT", "gcb": "G-CB", "gchb": "G-CHB", "gcmb": "G-CMB", "geb": "G-EB", "gfc": "G-FC", "gtb": "G-TB",
          "gtcb": "G-TCB", "gtd": "G-TD", "gsd": "G-SD", "lgd": "G-LD", "gld": "G-LD"}


def code_of(stem):
    m = re.fullmatch(r"([a-z]+)0*(\d+)(?:_logo)?(?:-\d)?", stem.lower())
    if not m or m.group(1) not in PREFIX:
        return None
    return f"{PREFIX[m.group(1)]}{int(m.group(2)):02d}"


def target_dir(code):
    key = code.lower().replace("-", "_") + "_"          # G-BT03 -> g_bt03_
    hits = [d for d in SETS.iterdir() if d.is_dir() and (d.name + "_").startswith(key)]
    if not hits:                                        # G-TD01-03 share one folder
        hits = [d for d in SETS.iterdir() if d.is_dir() and d.name.startswith(key[:-3]) and "_td" in key and
                re.fullmatch(r"g_td(\d\d)_td(\d\d)", d.name) and
                int(d.name[4:6]) <= int(code[-2:]) <= int(d.name[9:11])]
    return (hits[0] / "pack") if len(hits) == 1 else SETS / "_art_ready" / code


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    args = [a for a in sys.argv[1:] if a != "--dry"]
    dry = "--dry" in sys.argv
    src = Path(args[0] if args else r"B:\Cardfight Vanguard\Hd Cardfight logos")
    done, same, differ, skipped = [], [], [], []
    for sub, kind in (("Legos", "logo"), ("Packs", "pack"), ("Decks", "deck")):
        for f in sorted((src / sub).glob("*.png")):
            code = code_of(f.stem)
            if not code:
                skipped.append(f"{sub}/{f.name}")
                continue
            short = code.lower().replace("-", "")            # gbt03
            name = f"{code.lower()}_deck.png" if kind == "deck" else f"{short}_{kind}.png"
            dest = target_dir(code) / name
            if dest.exists():
                (same if sha(dest) == sha(f) else differ).append(f"{code} {name}")
                continue
            if not dry:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, dest)
            done.append(f"{code} -> {dest.relative_to(SETS)}")
    print(f"staged {len(done)}:", *done, sep="\n  ")
    print(f"already there, same: {len(same)}; DIFFERENT (kept ours, check by eye): {differ}")
    print(f"not G-era (author's / ours already, not staged): {skipped}")


if __name__ == "__main__":
    assert code_of("gbt010_logo") == "G-BT10" and code_of("gtcb01") == "G-TCB01" and code_of("lgd02") == "G-LD02"
    assert code_of("bt16_logo") is None and code_of("bt14-1") is None
    main()
