"""Every CPU deck of the game (the recipes behind output/reports/cpu_fighter_decks.xlsx, read from the live recipe tables in
mods/shared/resources) checked against the rules and against the WHOLE card pool: every retail set (DLC boosters included,
set numbers 1-84 of the card master) plus the mods that are on (modloader/cache/runtime/card_registry.bin).

Deck check: 50 cards (+ the 4-card ride deck in standard), 16 triggers, at most 4 heal, at most 1 over trigger (standard),
copy limits by card name, sentinels (vintage, at most 4), every card of the deck's regulation, one nation (standard; nationless
cards allowed), unknown card ids.
Upgrades: cards of the same regulation and nation (standard) / clan (vintage) that the deck does not run, whose NAME carries
one of the deck's name families (the part before ", " shared by 2+ of its cards, or its key card's own name) or whose TEXT
names its key card or one of those families. Ranked: named in its key card's name > in a family > by text; grade 3 first;
newest set first. Output: output/reports/cpu_deck_check.xlsx (sheets Deck check, Upgrades, Upgrade cards).

python -E -X utf8 cpu_deck_check.py
"""
import json
import os
import re
import struct
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
import openpyxl  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402

RECIPES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe"
SHEET = WORK / "output" / "reports" / "cpu_fighter_decks.xlsx"
OUT = WORK / "output" / "reports" / "cpu_deck_check.xlsx"
# release order of the mods' sets (after every retail set of the same regulation)
MOD_ORDER = {"DZ-BT09": 101, "DZ-BT10": 102, "DZ-BT11": 103, "D-IB01": 104, "DZ-BT12": 105, "D-PR": 106,
             "BT10": 201, "TD08": 201, "TD09": 201, "BT11": 202, "TD10": 202, "TD11": 202, "BT12": 203, "TD12": 203,
             "EB07": 204, "EB08": 205, "BT13": 206, "TD13": 206, "BT14": 207, "EB06": 208, "EB09": 209, "BT15": 210,
             "TD14": 210}
TRIGGER = {1: "crit", 2: "draw", 3: "front", 4: "heal", 6: "stand"}


class Card:
    __slots__ = ("id", "code", "name", "grade", "type", "clan", "nation", "reg", "set", "limit", "trigger", "tpower",
                 "text", "mod", "row", "paras")   # row / paras: the author's deckread (make_updated_fighters)


def row_card(r, mod=None):
    c = Card()
    c.id = struct.unpack_from("<I", r, 0)[0]
    c.code = r[4:24].split(b"\0")[0].decode()
    v = struct.unpack_from("<I", r, 0x18)[0]
    c.reg, c.set = v & 0xFFFF, v >> 16
    c.nation = struct.unpack_from("<I", r, 0x1C)[0]
    c.clan = struct.unpack_from("<I", r, 0x2C)[0]
    c.type, c.grade, c.trigger, c.limit = r[0x3C], r[0x3D], r[0x42], r[0x64]
    c.tpower = struct.unpack_from("<I", r, 0x44)[0]
    c.mod, c.row, c.paras = mod, bytes(r), []
    c.name, c.text = "", ""
    return c


# 2026-12-02 (ModLoader gone): what the game holds = the play install's archive (retail + the author's package + our add-on,
# merged). Same folder vgsim/carddb's author pool reads.
PLAY = Path(os.environ.get("VGSIM_AUTHOR_GAME", r"I:\Dear Days 2 Author"))


def play_read(rel):
    """one file of the play install's archive by path (deck recipes, achievement, common.mbb ...)"""
    arc = modtool.Archive(str(PLAY / "app"))
    try:
        return arc.read(arc.by_path(rel))
    finally:
        arc.close()


def play_mod_cards():
    """what modloader/cache/runtime/card_registry.bin was: {card id: (172-byte master row, English name)} for the master rows
    of the play archive whose id the retail archive (GAME/app) does not have"""
    retail = modtool.Archive(str(GAME / "app"))
    try:
        retail_ids = {struct.unpack_from("<I", bytes(r), 0)[0] for r in modtool.master_rows(retail)}
    finally:
        retail.close()
    arc = modtool.Archive(str(PLAY / "app"))
    try:
        names = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"]))).sections[0]
        out = {}
        for r in modtool.master_rows(arc):
            r = bytes(r)
            cid = struct.unpack_from("<I", r, 0)[0]
            if cid not in retail_ids:
                s = names.get(cid) if isinstance(names, tbb.Mtbl) else None
                out[cid] = (r, abilities.plain(s) if s else "")
        return out
    finally:
        arc.close()


def mod_cards_frozen():
    """mods that were on: the frozen loader registry (172-byte master rows + 9 texts each)"""
    b = (GAME / "Modding Stuff" / "source" / "loader_cache_frozen" / "runtime" / "card_registry.bin").read_bytes()
    _ver, count, stride, ntexts = struct.unpack_from("<4I", b, 4)
    cur = 52
    for _ in range(count):
        c = row_card(b[cur:cur + stride], mod="mod")
        cur += stride
        for t in range(ntexts):
            size = struct.unpack_from("<I", b, cur)[0]
            cur += 4
            if size == 0xFFFFFFFF:
                continue
            if t == 0:
                c.name = b[cur:cur + size].decode("utf-16le", "replace")
            cur += size
        yield c


def mod_cards_play():
    for r, name in play_mod_cards().values():
        c = row_card(r, mod="mod")
        c.name = name
        yield c


def load_pool(play=False):
    """retail (GAME/app) + the cards of the mods: play=True from the play install's archive (play_mod_cards), else the frozen
    loader cache (vgsim's plain pool still reads that one; its lead decides when it moves)"""
    modtool.set_home(tempfile.mkdtemp(prefix="deckcheck_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    pool = {}
    for r in modtool.master_rows(arc):
        c = row_card(bytes(r))
        pool[c.id] = c
    text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    for cid, c in pool.items():
        s = text.sections[0].get(cid) if isinstance(text.sections[0], tbb.Mtbl) else None
        c.name = abilities.plain(s) if s else c.code
        parts = []
        for k in range(4, len(text.sections)):
            sec = text.sections[k]
            if isinstance(sec, tbb.Mtbl) and sec.get(cid):
                parts.append(abilities.plain(sec.get(cid)))
        c.text, c.paras = " ".join(parts), parts
    for c in (mod_cards_play() if play else mod_cards_frozen()):
        prefix = c.code.split("/")[0]
        c.set = MOD_ORDER.get(prefix, 150 if c.reg == 1 else 250)
        pool[c.id] = c
    for p in GAME.glob("Modding Stuff/source/mods/*/data/abilities.json"):
        for a in json.loads(p.read_text(encoding="utf-8-sig")):
            if a["card_id"] in pool and pool[a["card_id"]].mod:
                pool[a["card_id"]].paras = list(a.get("printed_text") or [])
                pool[a["card_id"]].text = " ".join(pool[a["card_id"]].paras)
    return pool


OUR_DECKS = GAME / "Modding Stuff" / "source" / "mods" / "our_cpu_decks" / "data" / "recipes.json"


def our_recipes(reg):
    """our CPU deck recipes (saved from the frozen loader cache 2026-12-02), in the shape recipes() returns"""
    out = {}
    for e in json.loads(OUR_DECKS.read_text(encoding="utf-8"))[reg]:
        out[e["id"]] = {"header": struct.unpack("<18H", bytes.fromhex(e["row"])[:36]),
                        "cards": [struct.unpack_from("<HH", bytes.fromhex(x), 0) for x in e["deck"]]}
    return out


def recipes(path):
    """a deck_recipe table: a file path, or its bytes (play_read)"""
    t = tbb.Tbb(path if isinstance(path, bytes) else path.read_bytes())
    out = {}
    for k, r in enumerate(t.sections[0].rows):
        h = struct.unpack_from("<18H", r, 0)
        cards = [struct.unpack_from("<HH", x, 0) for x in t.sections[k + 1].rows]
        out[h[0]] = {"header": h, "cards": cards}
    return out


def family(name):
    return name.split(", ")[0].strip() if ", " in name else None


def short(name):
    """The key card's core name word: 'Hellfire Dragon, Wirbel Dragon' -> 'Wirbel', 'Apex Ruler, Bastion' -> 'Bastion',
    'Fated One of Time, Liael=Amorta' -> 'Liael', 'Majesty Lord Blaster' -> 'Blaster' (no comma: the last word)."""
    base = name.split(" \"")[0].strip()          # 'Youthberk "Skyfall Arms"' -> 'Youthberk'
    part = base.split(", ")[-1].strip() if ", " in base else base.split()[-1]
    word = re.split(r"[ =]", part)[0]
    return word if len(word) > 3 else part


def check(deck, regulation):
    """[problems], totals"""
    probs, cards = [], deck["cards_resolved"]
    gzone = sum(n for c, n in cards if c.type == 22)          # G units (D-SS decks with Stride): their own zone, up to 16
    main = [(c, n) for c, n in cards if c.type != 22]
    total = sum(n for _, n in main)
    if gzone > 16:
        probs.append(f"{gzone} G units (max 16)")
    trig = Counter()
    for c, n in main:
        if c.type == 2:
            trig["over" if c.tpower >= 100000000 else TRIGGER.get(c.trigger, f"t{c.trigger}")] += n
    ntrig = sum(trig.values())
    if regulation == 2:
        if total != 50:
            probs.append(f"{total} cards (50)")
    else:
        if total != 50:
            probs.append(f"{total} cards (50)")
    if ntrig != 16:
        probs.append(f"{ntrig} triggers (16)")
    if trig["heal"] > 4:
        probs.append(f"{trig['heal']} heal (max 4)")
    if regulation == 1 and trig["over"] > 1:
        probs.append(f"{trig['over']} over triggers (max 1)")
    per_name = Counter()
    limit = {}
    for c, n in main:
        per_name[c.name] += n
        limit[c.name] = c.limit or 4
    for nm, n in per_name.items():
        if n > limit[nm]:
            probs.append(f"{n}x {nm} (max {limit[nm]})")
    if regulation == 2:
        sentinels = sum(n for c, n in main if re.search(r"\bSentinel\b", c.text))
        if sentinels > 4:
            probs.append(f"{sentinels} sentinels (max 4)")
    wrong = sorted({c.code for c, _ in main if c.reg != regulation})
    if wrong:
        probs.append("other regulation: " + ", ".join(wrong[:5]))
    if regulation == 1:
        # one nation; the game's own decks also run another nation's partner cards ({i:27}-<name> abilities, D-BT05 /
        # D-BT08 e.g. Atrocious? Moth Girl, Maple in Keter): those are allowed, anything else is reported
        nations = Counter(c.nation for c, n in main if c.nation and c.type != 2)
        home = nations.most_common(1)[0][0] if nations else None
        odd = sorted({c.code for c, n in main if c.nation and c.type != 2 and c.nation != home and "{i:27}-" not in c.text})
        if odd:
            probs.append("another nation: " + ", ".join(odd))
    if deck["unknown"]:
        probs.append("unknown card ids " + ", ".join(map(str, deck["unknown"][:5])))
    return probs, total, trig


def upgrades(deck, key, pool, regulation):
    have = {c.name for c, _ in deck["cards_resolved"]}
    fams = Counter(family(c.name) for c, _ in deck["cards_resolved"] if family(c.name))
    tags = {f for f, n in fams.items() if n >= 2}
    keyname = short(key.name) if key else ""
    keyfam = family(key.name) if key else None
    if keyfam:
        tags.add(keyfam)
    nations = Counter(c.nation for c, _ in deck["cards_resolved"] if c.nation and c.type != 2)
    clans = Counter(c.clan for c, _ in deck["cards_resolved"] if c.clan and c.type != 2)
    nation = nations.most_common(1)[0][0] if nations else None
    clan = clans.most_common(1)[0][0] if clans else None
    newest = max((c.set for c, _ in deck["cards_resolved"]), default=0)
    found = []
    for c in pool.values():
        if c.reg != regulation or c.name in have or c.type in (0, 3, 23, 28, 31) or "/T" in c.code:
            continue
        if regulation == 1 and c.nation not in (nation, 0):
            continue
        if regulation == 2 and c.clan != clan:
            continue
        score, why = 0, ""
        if keyname and len(keyname) > 3 and re.search(r"\b" + re.escape(keyname) + r"\b", c.name):
            score, why = 3, f"named {keyname}"
        elif any(t and c.name.startswith(t) for t in tags):
            score, why = 2, "family " + next(t for t in tags if t and c.name.startswith(t))
        elif keyname and len(keyname) > 3 and re.search(r"\b" + re.escape(keyname) + r"\b", c.text):
            score, why = 1, f"text names {keyname}"
        elif any(t and len(t) > 5 and f'"{t}"' in c.text for t in tags):
            score, why = 1, "text names " + next(t for t in tags if t and len(t) > 5 and f'"{t}"' in c.text)
        elif regulation == 2 and c.set > newest and c.grade == 3 and c.type == 1:
            score, why = 0.5, "newer clan grade 3"
        if score:
            found.append((score, c.grade == 3, c.set, c, why))
    found.sort(key=lambda x: (-x[0], -x[1], -x[2], x[3].name))
    seen, out = set(), []
    for s, g3, st, c, why in found:
        if c.name in seen:
            continue
        seen.add(c.name)
        out.append((c, why, st > newest))
    return out, sorted(tags), keyname, newest


def main():
    pool = load_pool(play=True)
    print(f"pool: {len(pool)} cards")
    rec = {1: recipes(RECIPES / "deck_recipe_standard.tbb"), 2: recipes(RECIPES / "deck_recipe_vintage.tbb")}
    wb_in = openpyxl.load_workbook(SHEET, data_only=True)
    rows = []
    for sheet, reg in (("Standard", 1), ("Vintage", 2)):
        for r in wb_in[sheet].iter_rows(min_row=2, values_only=True):
            if r[0] and r[3]:
                rows.append((r[0], r[1], r[2], int(r[3]), reg, r[5] or r[4], r[7]))
    out = openpyxl.Workbook()
    ws_c, ws_u, ws_l = out.active, out.create_sheet("Upgrades"), out.create_sheet("Upgrade cards")
    ws_c.title = "Deck check"
    ws_c.append(["Fighter", "No.", "Level", "Recipe", "Regulation", "Nation / clan", "Key card", "Cards", "Triggers",
                 "Problems"])
    ws_u.append(["Fighter", "No.", "Levels", "Regulation", "Nation / clan", "Key card", "Deck families",
                 "Newest set in deck", "Upgrade cards", "Newer than the deck", "Best candidates"])
    ws_l.append(["Fighter", "Key card", "Card", "Code", "Grade", "Why", "Newer than the deck"])
    done = {}
    for fighter, no, level, rid, reg, nat, keyname in rows:
        r = rec[reg].get(rid)
        if not r:
            ws_c.append([fighter, no, level, rid, "std" if reg == 1 else "vintage", nat, keyname, None, None,
                         "recipe not in the table"])
            continue
        resolved, unknown = [], []
        for cid, n in r["cards"]:
            (resolved.append((pool[cid], n)) if cid in pool else unknown.append(cid))
        deck = {"cards_resolved": resolved, "unknown": unknown}
        probs, total, trig = check(deck, reg)
        ws_c.append([fighter, no, level, rid, "standard" if reg == 1 else "vintage", nat, keyname, total,
                     ", ".join(f"{v} {k}" for k, v in sorted(trig.items())), "; ".join(probs) or "OK"])
        dkey = (fighter, keyname, reg)
        if dkey in done:
            done[dkey]["levels"].append(level)
            continue
        key = next((c for c, _ in resolved if c.name == keyname), None) or \
            next((c for c in pool.values() if c.name == keyname), None)
        ups, tags, kn, newest = upgrades(deck, key, pool, reg)
        done[dkey] = {"levels": [level], "row": [fighter, no, None, "standard" if reg == 1 else "vintage", nat, keyname,
                                                 ", ".join(tags), newest, len(ups), sum(1 for u in ups if u[2]),
                                                 "; ".join(f"{c.name} ({c.code}, G{c.grade})" for c, why, nw in ups[:8])]}
        for c, why, nw in ups[:40]:
            ws_l.append([fighter, keyname, c.name, c.code, c.grade, why, "yes" if nw else ""])
    for d in done.values():
        d["row"][2] = ", ".join(str(x) for x in d["levels"])
        ws_u.append(d["row"])
    for ws in (ws_c, ws_u, ws_l):
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="44546A")
        ws.freeze_panes = "A2"
        for col in ws.columns:
            width = min(80, max(len(str(c.value or "")) for c in col) + 2)
            ws.column_dimensions[col[0].column_letter].width = width
    for row in ws_u.iter_rows(min_row=2):
        row[10].alignment = Alignment(wrap_text=True, vertical="top")
    out.save(OUT)
    bad = [r for r in ws_c.iter_rows(min_row=2, values_only=True) if r[9] != "OK"]
    print(f"{ws_c.max_row - 1} recipes checked, {len(bad)} with problems; {len(done)} decks; -> {OUT}")


if __name__ == "__main__":
    main()
