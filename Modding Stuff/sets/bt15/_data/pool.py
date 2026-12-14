"""The game's vintage card pool of a clan, by grade, with ability texts (retail text table + the mods' abilities.json), for building
decks by hand. Also checks the fetched recipes (recipes.json): which cards each needs that the game lacks.

python -E -X utf8 pool.py [--recipes] [clan ...]
"""
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS / "deck_import"), str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import decklog_import as dl  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
import vintage_decks as vd  # noqa: E402


def texts_by_id():
    modtool.set_home(tempfile.mkdtemp(prefix="bt15_pool_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    out = {}
    for r in modtool.master_rows(arc):
        cid = modtool.card_id_of(r)
        parts = []
        for s in en.sections[4:12]:
            if isinstance(s, tbb.Mtbl) and s.get(cid):
                parts.append(abilities.plain(s.get(cid)).replace("", ""))
        out[cid] = " / ".join(parts)
    for f in GAME.glob("Modding Stuff/source/mods/*/data/abilities.json"):
        d = json.loads(f.read_text(encoding="utf-8-sig"))
        items = d.items() if isinstance(d, dict) else [(x.get("card_id"), x) for x in d]
        for k, v in items:
            try:
                cid = int(k)
            except (TypeError, ValueError):
                continue
            if isinstance(v, dict):
                v = v.get("abilities") or v.get("texts") or list(v.values())
            txt = " / ".join(a.get("text", "") if isinstance(a, dict) else str(a) for a in v)
            out[cid] = txt
    return out


def main():
    db = dl.CardDB(dl.GAME_DEFAULT)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--recipes" in sys.argv:
        rec = json.loads((HERE / "recipes.json").read_text(encoding="utf-8"))
        for title, cards in rec.items():
            missing = []
            for code, name, n in cards:
                try:
                    vd.find(db, code)
                except LookupError:
                    try:
                        vd.find(db, name)
                    except LookupError:
                        missing.append(f"{n} {code} {name}")
            print(("OK   " if not missing else "MISS ") + title + (": " + "; ".join(missing) if missing else ""))
        return
    texts = texts_by_id()
    for clan in args:
        cid = vd.CLANS[clan]
        cards = [c for c in db.by_code.values() if c.clan == cid and c.regulation & 0xFFFF == vd.VINTAGE
                 and c.code.split("/", 1)[-1].isdigit()]
        print(f"\n######## {clan}: {len(cards)} cards")
        for c in sorted(cards, key=lambda c: (-c.grade, c.code)):
            print(f"G{c.grade} {c.code:10} t{c.trigger} {c.name} :: {re.sub(r'\\s+', ' ', texts.get(c.id, ''))[:260]}")


if __name__ == "__main__":
    main()
