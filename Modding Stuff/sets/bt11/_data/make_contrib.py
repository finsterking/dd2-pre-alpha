"""Contribution package for the original mod author: BT11 + TD10 + TD11 in the author's own data format.

python -E make_contrib.py           -> Modding Stuff/output/contrib/VGDD2-Vintage-BT11-TD10-TD11-<version>/ + .zip

Layout mirrors the author's package (data/cards/*.json + data/cards/art/, data/packs/): specs converted from
sets/bt11/cards (art paths -> art/, nation / clan as names, name_parts on the first card that uses each part,
our working keys dropped), packs_additions.json (BT11 booster tile + TD10 / TD11 trial decks in packs.json form),
package_cards_additions.json (package.json "cards" entries), a modtool patch for the deck_limit stat, README.txt and
CARDS.txt. Every spec is checked with the modtool's own load_spec and ability builder before zipping.
Nothing is sent anywhere: the user hands the zip over.
"""
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SET = HERE.parent
WORK = HERE.parents[2]
GAME = HERE.parents[3]
sys.path[:0] = [str(WORK / "tools"), str(WORK / "tools" / "donor_modtool"), str(HERE)]
import modtool  # noqa: E402
from build_mods import PART_JP  # noqa: E402
from coverage import status  # noqa: E402

VERSION = json.loads((GAME / "Modding Stuff" / "source" / "mods" / "vintage_bt11" / "mod.json").read_text(encoding="utf-8-sig"))["version"]
NAME = f"VGDD2-Vintage-BT11-TD10-TD11-{VERSION}"
OUT = WORK / "output" / "contrib" / NAME
PARTS = json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8"))
NATION_NAMES = {v: k.title() for k, v in modtool.NATIONS.items()}
KEEP = ("code", "id", "base", "ability_table", "name", "name_jp", "reading_jp", "flavor", "illustrator", "art", "art_jp",
        "illust_crop", "stats", "copies", "_printing_of", "name_parts", "abilities")
ABILITY_KEEP = ("from", "steps", "entries", "clear", "set", "kind", "text", "text_jp", "_note", "_close")
TD_LISTS = {
    "TD10": {1: 1, 2: 2, 3: 4, 4: 4, 5: 1, 6: 1, 7: 4, 8: 2, 9: 4, 10: 4, 11: 4, 12: 2, 13: 1, 14: 4, 15: 4, 16: 4, 17: 4},
    "TD11": {1: 1, 2: 4, 3: 2, 4: 4, 5: 1, 6: 1, 7: 4, 8: 2, 9: 4, 10: 4, 11: 4, 12: 2, 13: 1, 14: 4, 15: 4, 16: 4, 17: 4},
}


def convert(spec: dict) -> dict:
    s = {k: spec[k] for k in KEEP if k in spec}
    for key in ("art", "art_jp"):
        if s.get(key):
            s[key] = "art/" + Path(s[key]).name
    st = dict(s["stats"])
    st["nation"] = NATION_NAMES.get(st["nation"], st["nation"])
    st["clan"] = modtool.CLAN_NAMES.get(st["clan"], st["clan"])
    s["stats"] = st
    abilities = []
    for a in spec["abilities"]:
        b = {k: a[k] for k in ABILITY_KEEP if k in a}
        if a.get("_auto"):
            b["_note"] = a["_auto"]
        if a.get("_hidden"):
            b["_note"] = "hidden row (no printed text): " + b.get("_note", "")
        if a.get("_preview") and "_note" not in b:
            b["_note"] = a["_preview"]
        if "from" not in b:
            raise SystemExit(f"{spec['code']}: an ability without a game row")
        abilities.append(b)
    s["abilities"] = abilities
    statuses = [status(a) for a in spec["abilities"] if not a.get("_hidden")]
    s["_status"] = "approx" if "approx" in statuses else "exact"
    s["_status_by_ability"] = statuses
    return s


def zh_like(text: str) -> str:
    return text            # no Chinese translation of our own: the Japanese text, as the game shows names


def pack_entries(specs: dict) -> dict:
    jp_bt11 = "かげろう・エンジェルフェザー・アクアフォース・たちかぜ・なるかみ・ジェネシスを収録したブースターパックです（ファンメイド）"
    pack = {
        "code": "BT11", "sort": 1011, "cards": ["BT11/"], "logo": "bt11_logo.png",
        "name": {"en": "[BT11] Seal Dragons Unleashed", "jp": "【BT11】\n封竜解放",
                 "zh-hans": "【BT11】\n封竜解放", "zh-hant": "【BT11】\n封竜解放"},
        "description": {"en": "Booster pack with Kagero, Angel Feather, Aqua Force, Tachikaze, Narukami and Genesis. "
                              "(fan-made)", "jp": jp_bt11, "zh-hans": jp_bt11, "zh-hant": jp_bt11},
        "shop": {"art": "bt11_pack.png", "featured": ["BT11/004", "BT11/001", "BT11/005"], "rates_from": "BT09",
                 "_about": "vintage booster like BT10 (200 VP, shop tab 9): needs an engine g_extra_shop row "
                           "{<your next row>, \"BT11\", 200, 9} (we used row 61 because our own DZ-BT12 pack is 60); "
                           "art = the user's pack picture, rates per rarity group from BT09"},
    }
    decks = []
    for code, recipe, index, clan, key, title_en, title_jp, desc_name in (
            ("TD10", 159, 128, "Shadow Paladin", "TD10/001", "Purgatory Revenger", "奈落の撃退者",
             ("Illusionary Revenger, Mordred Phantom", "幽幻の撃退者 モルドレッド・ファントム", "シャドウパラディン")),
            ("TD11", 160, 129, "Link Joker", "TD11/001", "Star-vader Invasion", "侵略の星輝兵",
             ("Star-vader, Infinite Zero Dragon", "星輝兵 インフィニットゼロ・ドラゴン", "リンクジョーカー"))):
        jp_desc = (f"「{desc_name[1]}」を軸とした\n{desc_name[2]}の構築済みデッキです\n"
                   "購入するとカードとデッキレシピが入手できます（ファンメイド）")
        decks.append({
            "code": code, "index": index, "recipe": recipe, "price": 500, "tab": 5, "group": 4,
            "regulation": "vintage", "clan": clan, "key": key, "first_vanguard": f"{code}/013",
            "cards": [[f"{code}/{n:03d}", c] for n, c in TD_LISTS[code].items()],
            "art": f"{code.lower()}_deck.png",
            "name": {"en": f"[{code}] {title_en}", "jp": f"【{code}】\n{title_jp}",
                     "zh-hans": f"【{code}】\n{title_jp}", "zh-hant": f"【{code}】\n{title_jp}"},
            "description": {"en": f"Constructed deck of {clan} with \"{desc_name[0]}.\"\nCards and the deck recipe are "
                                  "available by purchasing. (fan-made)", "jp": jp_desc, "zh-hans": jp_desc,
                            "zh-hant": jp_desc},
            "_about": f"shop trial deck (VG-TD, 500 VP) after your TD08 (126/157) / TD09 (127/158): deck index "
                      f"{index}, vintage recipe {recipe} (index = 100 + recipe row); box art = the user's {code} box",
        })
    for d in decks:
        assert sum(c for _, c in d["cards"]) == 50 and all(c in specs for c, _ in d["cards"])
    return {"packs": [pack], "decks": decks}


def validate(files: list[Path]) -> list[str]:
    """modtool's own load_spec + ability builder on every spec (reads the unmodded game archive, writes nothing)."""
    modtool.set_home(tempfile.mkdtemp(prefix="contrib_check_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    problems = []
    for f in files:
        spec, ns = modtool.load_spec(str(f))
        for key in ("art", "art_jp"):
            if spec.get(key) and not (f.parent / spec[key]).exists():
                problems.append(f"{f.name}: missing {spec[key]}")
        for i, a in enumerate(ns.abilities or []):
            row, _ = modtool.build_ability(arc, a, spec["id"], i)
            if modtool.engine_features(row):
                problems.append(f"{f.name} #{i}: needs engine features {modtool.engine_features(row)}")
    return problems


README = """VGDD2 vintage BT11 "Seal Dragons Unleashed" + TD10 "Purgatory Revenger" + TD11 "Star-vader Invasion"
======================================================================================================
Fan contribution for the VGDD2 Fan Mod, in the same format as your data/ folder (made by {user} with Claude).
Version {version}, {date}. Built and play-tested as a separate mod on {user}'s game, on your 1.10 / 1.11 data and engine.
Replaces the 0.1.8 zip if you already have it: CHANGES_since_0.1.8.txt lists every card that changed.

WHAT IS IN HERE
  data/cards/*.json        {n_cards} card specs (BT11/001-102, S01-S12, TD10/001-017, TD11/001-017), your spec format
  data/cards/art/          printed card faces EN + JP (official card images)
  data/packs/              bt11_logo.png, bt11_pack.png (BT11 booster), td10_deck.png, td11_deck.png (trial deck boxes)
  data/packs/packs_additions.json      the BT11 tile and the TD10 / TD11 trial decks, ready to merge into packs.json
  data/package_cards_additions.json    entries for package.json "cards"
  patches/modtool_deck_limit.patch     one line for modtool.py (see ENGINE / TOOL NEEDS)
  CARDS.txt                every card with its id and how each ability is built
  notes/coverage.md        the same per ability, with what an approximation leaves out

IDS AND NUMBERS (checked free against your DZ-BT10.1.11 package; change them freely if they clash with your plans)
  card ids   BT11/NNN = 13200+N, BT11/Snn = 13400+nn, TD10/NNN = 13500+N, TD11/NNN = 13600+N   (your 1.11 ends at 13199)
  name parts 214 Celestial, 215 Seal Dragon, 216 Blockade, 219 Ancient Dragon (BT11); 217 Star-vader, 218 Revenger (TD)
             (on the first card using each; your 1.11 ends at 203 and our own DZ-BT12 test set uses 204-213. If you
             renumber, also change the filter_value fields that use them: grep the number in data/cards)
  194 Eradicator is your existing part.
  trial decks  TD10 = deck index 128 / vintage recipe 159, TD11 = 129 / 160 (right after your TD08 / TD09)
  booster tile sort 1011 (after BT10's 1010); the shop row is yours to pick (we used 61)

ENGINE / TOOL NEEDS
  - BT11 in the shop: one engine g_extra_shop row {{<row>, "BT11", 200, 9}} like BT10's {{57, "BT10", 200, 9}}.
  - Mass Production Sailor (BT11/102, "up to sixteen in your deck") uses a new card stat "deck_limit": master row
    +0x64 = max copies (16 on D-BT03/094 / DZ-BT07/116, 1 on D-PR/328, 0 = the usual 4). Add it to modtool.py
    RAW_STATS (patches/modtool_deck_limit.patch) or drop "deck_limit" from that spec.
  - Every ability uses stock game behaviour only: no engine extension rows (checked).

HOW THE ABILITIES ARE BUILT ({n_ab} abilities)
  {counts}
  exact  = a game card with the same printed text: its row is copied
  shape  = a game card of the same shape with only names / clans / numbers changed
  hand   = put together from several real rows, as printed
  approx = close but not exact; "_close" in the spec says what differs (e.g. "with {{LB:4}}" on the support
           cards checks only the clan, Revonn counts rested Aqua Force anywhere instead of only the front row)
  Break Rides (Mordred Phantom, Infinite Zero Dragon, Ramiel, Dauntless Drive Dragon, Trans-core Dragon,
  Spinodriver) follow your TD08/TD09 template (EB01/034#2, LB4 header keyword 26).
  SP printings S01-S12 copy their main card ("_printing_of"), rarity 9, shop rate group 1 as your BT10 SPs.
  Hidden rows: BT11/005 and BT11/007 (and S05, S07) grant row #3; BT11/056, BT11/061, BT11/066 schedule row #1
  ("at the end of that turn ..."). Keep those rows: without them the game crashes on the next event.

MISTAKES WE MADE, IN CASE THEY SAVE YOU TIME
  select number mode 2 = choose a circle and call: required for calls (action 4, 29), wrong for anything else (a soul
  charge asked for a circle). Mode 1 on a call put the card back in the deck. After a call, power goes on target
  0x6b0000 (the unit just called), not the chosen list 0x1b0000: Mordred's +5000 never landed. A row that schedules or
  grants another row (action 65 / 88) without that row in the card crashes the game on the next event.

ENGINE FACTS WE FOUND ON THE WAY (in case they help)
  face up damage zone = zone 0x70002 (0x70003 face down); zone low 4 = {{REST}} units; event 437 = opponent's
  rear-guard retired by your card's effect; event 58 = beginning of your main phase; cost type 0xB = to the bottom
  of the deck; actions 20 to drop, 23 drive +1, 137 top card -> damage zone, 132 ride, 242 lock; master +0x64 = deck
  limit; action 65 / 88 amount = an ability index of the same card.

TESTING
  In game: the BT11 / TD10 / TD11 decks, shop pack and trial decks, all Break Rides, the perfect guards. Tested less:
  the abilities marked approx / GUESS in notes/coverage.md.
  Every spec here was loaded with modtool.load_spec and every ability built with modtool.build_ability against the
  unmodded game data (no errors, no engine features).
"""

PATCH = """--- a/source/modtool.py
+++ b/source/modtool.py
@@ RAW_STATS @@
 RAW_STATS = {'type': (0x3C, 'B'), 'skill': (0x3E, 'B'), 'persona': (0x3F, 'B'), 'rarity': (0x40, 'B'), 'race': (0x30, 'I'), 'race2': (0x34, 'I'),
-             'trigger': (0x42, 'H')}
+             'trigger': (0x42, 'H'),
+             # max copies in a deck when not 4 (16 Mass Production Sailor / D-BT03/094, 1 D-PR/328; 0 = the usual 4)
+             'deck_limit': (0x64, 'B')}
"""


def changes_since(previous: Path, cards_dir: Path) -> str:
    """Every card whose rows or stats differ from the zip the author may already have, worked out from the two folders."""
    lines = []
    for f in sorted(cards_dir.glob("*.json")):
        new = json.loads(f.read_text(encoding="utf-8"))
        old_path = previous / f.name
        if not old_path.exists():
            lines.append(f"{new['code']:<9} {new['name']}: new in this version")
            continue
        old = json.loads(old_path.read_text(encoding="utf-8"))
        what = [k for k in ("base", "ability_table", "stats", "copies", "name", "name_jp", "name_parts") if old.get(k) != new.get(k)]
        rows = lambda s: [{k: v for k, v in a.items() if k in ("from", "steps", "entries", "clear", "set", "kind")} for a in s["abilities"]]
        a, b = rows(old), rows(new)
        if len(a) != len(b):
            what.append(f"abilities {len(a)} -> {len(b)} rows")
        what += [f"ability #{i}" for i in range(min(len(a), len(b))) if a[i] != b[i]]
        texts = lambda s: [x.get("text") for x in s["abilities"]]
        if texts(old) != texts(new):
            what.append("printed text")
        if what:
            lines.append(f"{new['code']:<9} {new['name']}: {', '.join(what)}")
    return (f"Cards that differ from {previous.parents[1].name}, compared automatically. Take the spec of each from data/cards.\n\n"
            + ("\n".join(lines) or "(none)") + "\n")


def main():
    import datetime
    if OUT.exists():
        shutil.rmtree(OUT)
    cards_dir = OUT / "data" / "cards"
    (cards_dir / "art").mkdir(parents=True)
    (OUT / "data" / "packs").mkdir(parents=True)
    (OUT / "patches").mkdir()
    (OUT / "notes").mkdir()
    specs = {}
    for path in sorted(SET.glob("cards/*/*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        specs[spec["code"]] = (path, spec)
    # name parts: on the first card (by code) whose name holds the part
    owner = {}
    for en, pid in PARTS.items():
        owner[en] = next(c for c in sorted(specs) if en in specs[c][1]["name"])
    files, cards_entries, lines, counts = [], [], [], {}
    for code in sorted(specs):
        path, spec = specs[code]
        out = convert(spec)
        parts = {str(pid): {"en": en, "jp": PART_JP.get(en, en)} for en, pid in PARTS.items() if owner[en] == code}
        if parts:
            out = {**{k: v for k, v in out.items() if k != "abilities"}, "name_parts": parts, "abilities": out["abilities"]}
        for key in ("art", "art_jp"):
            src = (path.parent / spec[key]).resolve()
            shutil.copyfile(src, cards_dir / "art" / src.name)
        f = cards_dir / path.name
        f.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        files.append(f)
        cards_entries.append({"code": code, "id": spec["id"], "name": spec["name"], "spec": f"cards/{path.name}",
                              "copies": spec.get("copies", 4)})
        st = out["_status_by_ability"]
        for s in st:
            counts[s] = counts.get(s, 0) + 1
        stats = spec["stats"]
        lines.append(f"{code:<9} {spec['id']:>5}  G{stats['grade']} {modtool.CLAN_NAMES.get(stats['clan'], ''):<15} "
                     f"{spec['name']:<44} {', '.join(st) or '(no abilities)'}")
    (OUT / "data" / "package_cards_additions.json").write_text(
        json.dumps({"cards": cards_entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "data" / "packs" / "packs_additions.json").write_text(
        json.dumps(pack_entries(specs), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for name in ("bt11_logo.png", "bt11_pack.png", "td10_deck.png", "td11_deck.png"):
        shutil.copyfile(SET / "pack" / name, OUT / "data" / "packs" / name)
    (OUT / "patches" / "modtool_deck_limit.patch").write_text(PATCH, encoding="utf-8")
    shutil.copyfile(HERE / "coverage.md", OUT / "notes" / "coverage.md")
    (OUT / "CARDS.txt").write_text("code        id    grade/clan        name                                         "
                                   "abilities (exact / shape / hand / approx)\n" + "\n".join(lines) + "\n",
                                   encoding="utf-8")
    (OUT / "README.txt").write_text(README.format(
        user="Finster", version=VERSION, date=datetime.date.today().isoformat(), n_cards=len(specs),
        n_ab=sum(counts.values()), counts=", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1]))),
        encoding="utf-8")
    previous = WORK / "output" / "contrib" / "VGDD2-Vintage-BT11-TD10-TD11-0.1.8" / "data" / "cards"
    (OUT / "CHANGES_since_0.1.8.txt").write_text(changes_since(previous, cards_dir), encoding="utf-8")
    problems = validate(files)
    if problems:
        print("\n".join(problems))
        raise SystemExit(f"{len(problems)} problem(s): not zipped")
    zpath = OUT.parent / f"{NAME}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.rglob("*")):
            if f.is_file():
                z.write(f, Path(NAME) / f.relative_to(OUT))
    print(f"{len(specs)} cards, {sum(counts.values())} abilities ({counts}), checked OK -> {zpath} "
          f"({zpath.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
