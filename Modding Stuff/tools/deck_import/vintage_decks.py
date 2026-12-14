"""Vintage test decks from plain text lists, straight into the game's deck lists.

Each deck is a .txt file in Modding Stuff/decks/ (one card per line, the count first):

    name: TD10 Revenger         <- deck name in the game (max 21 characters; default: the file name)
    first: TD10/013             <- starting vanguard (optional; default: the grade 0 that is not a trigger)
    4 TD10/003                  <- count, then the card number (anything after it is ignored)
    4x Blaster Dark Revenger    <- or the card name
    # comment lines and empty lines are skipped

  python vintage_decks.py [--only GLOB]   add the lists whose deck is not in the game yet. A deck with the same name is
                                          never touched (you may have edited it in the game)
  python vintage_decks.py --update ...    also replace same-named decks with their lists (keeps id and creation time)
  python vintage_decks.py --dry-run       only check the lists
  python vintage_decks.py fix-first       fill the empty FIRST VANGUARD slot of the library's vintage decks (only that)
  python vintage_decks.py auto CLAN ...   write a list from the newest set's cards of a clan (decks/auto_<clan>.txt)
                                          CLAN = angel_feather, kagero, ... ; --prefer BT11,TD10 picks the sets

The game must be closed. The library is backed up before every change (DeckLibrary/history/).
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import struct
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decklog_import as dl  # noqa: E402

DECKS = Path(__file__).resolve().parents[2] / "decks"
VINTAGE = 2
CLANS = {"royal_paladin": 2, "oracle_think_tank": 3, "angel_feather": 4, "shadow_paladin": 5, "gold_paladin": 6,
         "genesis": 7, "kagero": 8, "nubatama": 9, "tachikaze": 10, "murakumo": 11, "narukami": 12,
         "nova_grappler": 13, "dimension_police": 14, "link_joker": 15, "spike_brothers": 16, "dark_irregulars": 17,
         "pale_moon": 18, "gear_chronicle": 19, "granblue": 20, "bermuda_triangle": 21, "aqua_force": 22,
         "megacolony": 23, "great_nature": 24, "neo_nectar": 25}
TRIGGER = {1: "critical", 2: "draw", 4: "heal", 6: "stand"}
SHAPE = {1: 14, 2: 11, 3: 8}                         # grade 1 / 2 / 3 counts of an auto deck (+1 starter, 16 triggers)
LINE = re.compile(r"^\s*(\d+)\s*[x×]?\s+(.+?)\s*$", re.I)


def read_list(path: Path) -> dict:
    deck = {"file": path.name, "name": path.stem, "first": None, "lines": []}
    for n, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        key, _, value = line.partition(":")
        if key.strip().lower() in ("name", "first") and value.strip():
            deck[key.strip().lower()] = value.strip()
            continue
        m = LINE.match(line)
        if not m:
            deck["lines"].append((n, 0, line))
            continue
        deck["lines"].append((n, int(m.group(1)), m.group(2)))
    return deck


def find(db: dl.CardDB, text: str):
    """Card for a list entry: a card number at the start, else the whole text as a name."""
    code = text.split()[0].upper()
    if "/" in code:
        card = db.by_code.get(dl.base_number(code))
        if card:
            return card
        if code in db.disabled:
            raise LookupError(f"needs mod '{db.disabled[code]}' (turned off)")
        raise LookupError("card number not in the game")
    same = db.by_name.get(dl.fold(text), [])
    if not same:
        raise LookupError("no card with that number or name")
    vintage = [c for c in same if c.regulation & 0xFFFF == VINTAGE] or same
    return sorted(vintage, key=lambda c: (not c.code.split("/", 1)[-1].isdigit(), c.id))[0]


def build(db: dl.CardDB, deck: dict) -> dict:
    problems, cards = [], []
    for n, count, text in deck["lines"]:
        if not count:
            problems.append(f"line {n}: '{text}' is not 'count card'")
            continue
        try:
            cards += [find(db, text)] * count
        except LookupError as e:
            problems.append(f"line {n}: {text}: {e}")
    first = None
    if deck["first"]:
        try:
            first = find(db, deck["first"])
        except LookupError as e:
            problems.append(f"first: {deck['first']}: {e}")
    g_zone = [c for c in cards if c.type == 22]      # G units go to the G zone, not the 50 (sets/gtd: a test of G units in vintage)
    cards = [c for c in cards if c.type != 22]
    starters = [c for c in cards if c.grade == 0 and c.type != 2]
    first = first or (starters[0] if starters else None)
    if first and first in cards:
        cards.remove(first)                          # the starting vanguard goes first in the record
    main = ([first] if first else []) + sorted(cards, key=lambda c: (c.grade, c.type == 2, c.code))
    if first is None:
        problems.append("no starting vanguard (a grade 0 that is not a trigger)")
    elif first.grade != 0:
        problems.append(f"starting vanguard {first.code} is grade {first.grade}")
    if len(main) != 50:
        problems.append(f"{len(main)} cards (a deck has 50)")
    triggers = [c for c in main if c.type == 2]
    if len(triggers) != 16:
        problems.append(f"{len(triggers)} triggers (a deck has 16)")
    heals = sum(1 for c in triggers if c.trigger == 4)
    if heals > 4:
        problems.append(f"{heals} heal triggers (max 4)")
    limits = {c.name or c.code: c.limit for c in main}
    for name, n in Counter(c.name or c.code for c in main).items():
        if n > limits[name]:
            problems.append(f"{n}x {name} (max {limits[name]} of this card)")
    standard = sorted({c.code for c in main if c.regulation & 0xFFFF != VINTAGE})
    if standard:
        problems.append("not vintage cards: " + ", ".join(standard))
    nations = Counter(c.nation for c in main if c.nation)
    g3 = [c for c in main if c.grade == 3]
    return {"title": deck["name"][:dl.NAME_MAX], "code": deck["file"], "main": main, "ride": [], "g_zone": g_zone,
            "regulation": VINTAGE, "nation": nations.most_common(1)[0][0] if nations else 0,
            "key": g3[0] if g3 else first, "first": first, "problems": problems, "notes": []}


# The deck editor's FIRST VANGUARD slot of a vintage deck: one card id (no flag) at +0x1AC; the same card is also one of
# the 50 in the main deck. Every vintage deck the game saves has it; without it the editor shows FIRST VANGUARD 0 (user,
# 2026-11-06: "whenever you build vintage decks you always do them wrong" - 11 added decks had it empty).
FIRST_VANGUARD = 0x1AC


def record(d: dict) -> bytes:
    r = bytearray(dl.deck_record(d))
    if d["key"]:
        struct.pack_into("<I", r, 0x1E8, d["key"].id)   # deck picture = its first grade 3
    if d.get("first"):
        struct.pack_into("<I", r, FIRST_VANGUARD, d["first"].id)
    return bytes(r)


def cmd_fix_first(args):
    """Fill the empty FIRST VANGUARD slot of the vintage decks: the deck list's 'first:' card when a list with that deck
    name exists, else the deck's one grade 0 that is not a trigger. Nothing else of a deck is changed.

    Both copies are fixed together: the game's 100 home slots in the save (SV_000 body +0x4010) and the engine's
    library.bin. The engine links the slots back to the library at start and an edit found in a slot wins, so fixing
    only the library was undone by the next start (user, 2026-11-06). The library's home hash is set to the new slots,
    so the engine sees no outside change."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
    import decklib    # noqa: E402
    import savedata   # noqa: E402
    db = dl.CardDB(Path(args.game))
    by_id = {c.id: c for c in db.by_code.values()}
    firsts = {}
    for p in sorted(DECKS.glob("*.txt")):
        d = read_list(p)
        if d["first"]:
            try:
                firsts[d["name"][:dl.NAME_MAX]] = find(db, d["first"])
            except LookupError:
                pass

    def starter(r):
        if struct.unpack_from("<i", r, 0x1D4)[0] != VINTAGE or struct.unpack_from("<I", r, FIRST_VANGUARD)[0]:
            return None
        main = cards_of(r)
        if not main:
            return None
        first = firsts.get(dl.deck_name(r))
        if first is None or first.id not in main:
            starters = [by_id[i] for i in main if i in by_id and by_id[i].grade == 0 and by_id[i].type != 2]
            first = starters[0] if len(starters) == 1 else None
        if first is None:
            print(f"  {dl.deck_name(r)}: no single starting vanguard found, left as it is")
        return first

    def patched(r, first):
        new = bytearray(r)
        struct.pack_into("<I", new, FIRST_VANGUARD, first.id)
        return bytes(new)

    if not args.dry_run and dl.game_running():
        raise SystemExit("Close Vanguard Dear Days 2 first: the game rewrites the save and the deck library while it runs.")
    paths = savedata.save_paths(dl.SLOT)
    save = savedata.SaveFile(paths[0])
    L = decklib.read_library(str(dl.LIBRARY))
    ents = dict(L["ents"]) if L else {}
    fixed_slots = fixed_lib = 0
    for s in range(decklib.SLOTS):
        at = decklib.SAVE_OFF + s * decklib.REC
        r = bytes(save.body[at:at + decklib.REC])
        if not decklib.used(r):
            continue
        first = starter(r)
        if first is None:
            continue
        print(f"  slot {s:2} {dl.deck_name(r)}: first vanguard {first.code} {first.name}")
        save.body[at:at + decklib.REC] = patched(r, first)
        fixed_slots += 1
        lid = L["home"][s] if L else 0
        if lid in ents and starter(ents[lid]) is not None and ents[lid][:FIRST_VANGUARD] == r[:FIRST_VANGUARD]:
            ents[lid] = patched(ents[lid], first)
            fixed_lib += 1
    for lid, r in list(ents.items()):             # library decks that are not in a home slot
        first = starter(r)
        if first is not None:
            print(f"  library {dl.deck_name(r)}: first vanguard {first.code} {first.name}")
            ents[lid] = patched(r, first)
            fixed_lib += 1
    if args.dry_run or not (fixed_slots or fixed_lib):
        print(f"{fixed_slots} save slot(s), {fixed_lib} library deck(s) {'would be ' if args.dry_run else ''}fixed")
        return
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / time.strftime("decks_before_fix_first_%Y%m%d-%H%M%S")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*paths, str(dl.LIBRARY)):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    data = save.to_bytes()
    for p in paths:
        with open(p + ".tmp", "wb") as f:
            f.write(data)
        os.replace(p + ".tmp", p)
    if L:
        L["ents"] = [(lid, ents[lid]) for lid, _ in L["ents"]]
        L["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
        decklib.write_library(str(dl.LIBRARY), L)
    print(f"{fixed_slots} save slot(s), {fixed_lib} library deck(s) fixed; previous save + library in {backup}")


def show(d: dict):
    print(f"\n{d['code']}: \"{d['title']}\"  ({len(d['main'])} cards)")
    for card, n in Counter(d["main"]).items():
        kind = TRIGGER.get(card.trigger, "trigger") if card.type == 2 else ""
        print(f"    {n}x G{card.grade} {card.code:<10} {card.name}  {kind}")
    for line in d["problems"]:
        print("  PROBLEM:", line)


def cards_of(record: bytes) -> Counter:
    """The main deck's and G zone's card ids of a deck record, whatever their order (bit 31 is the game's own flag)."""
    main = Counter(i & 0x7FFFFFFF for i in struct.unpack_from("<60I", record, 0) if i)
    g = Counter(("g", i & 0x7FFFFFFF) for i in struct.unpack_from(f"<{dl.G_ZONE_MAX}I", record, dl.G_ZONE) if i)
    return main + g


def cmd_add(args):
    files = sorted(DECKS.glob(args.only if args.only.endswith(".txt") else args.only + ".txt"))
    if not files:
        raise SystemExit(f"No deck lists in {DECKS}")
    db = dl.CardDB(Path(args.game))
    decks = [build(db, read_list(p)) for p in files]
    for d in decks:
        show(d)
    bad = [d for d in decks if d["problems"]]
    if args.dry_run:
        return
    if dl.game_running():
        raise SystemExit("Close Vanguard Dear Days 2 first: the game rewrites the deck library while it runs.")
    if not dl.LIBRARY.exists():
        raise SystemExit(f"No deck library at {dl.LIBRARY}. Start the game with the mod loader once first.")
    lib = dl.Library(dl.LIBRARY)
    added = updated = same = 0
    for d in decks:
        if d["problems"] and not args.force:
            continue
        new = record(d)
        index = next((k for k, (_i, r) in enumerate(lib.decks) if dl.deck_name(r) == d["title"]), None)
        if index is None:
            lib.append(new)
            added += 1
        elif not args.update or cards_of(lib.decks[index][1]) == cards_of(new):
            same += 1                                # the game reorders saved decks: compare the cards, not the bytes
        else:                                        # same deck, new cards: keep its id and creation time
            deck_id, old = lib.decks[index]
            new = new[:0x1F0] + old[0x1F0:0x1FC] + new[0x1FC:]
            lib.decks[index] = (deck_id, new)
            updated += 1
    if added or updated:
        backup = lib.save()
        print(f"\n{added} added, {updated} updated, {same} unchanged. Previous library: {backup}")
    else:
        print(f"\nNothing changed ({same} decks already in the game).")
    if same and not args.update:
        print(f"{same} deck(s) with the same name kept as they are in the game.")
    if bad and not args.force:
        print(f"{len(bad)} list(s) skipped because of problems: " + ", ".join(d["code"] for d in bad))


def cmd_auto(args):
    db = dl.CardDB(Path(args.game))
    prefer = [p.strip().upper() for p in args.prefer.split(",") if p.strip()]
    for clan_name in args.clans:
        clan = CLANS.get(clan_name.lower())
        if clan is None:
            raise SystemExit(f"unknown clan {clan_name}; one of: {', '.join(CLANS)}")
        pool = [c for c in db.cards.values() if c.clan == clan and c.regulation & 0xFFFF == VINTAGE
                and c.code.split("/", 1)[-1][:1].isdigit() and c.type in (1, 2)]

        def rank(c):                                 # the preferred sets in card number order (their rare vanguards
            prefix = c.code.split("/", 1)[0]         # first), then the newest other cards
            if prefix in prefer:
                return (prefer.index(prefix), c.id)
            return (len(prefer), -c.id)

        pool = sorted({c.name: c for c in sorted(pool, key=rank, reverse=True)}.values(), key=rank)
        lines, used = [], 0

        def take(cards, want, cap=4):
            nonlocal used
            got = 0
            for c in cards:
                if got >= want:
                    break
                n = min(cap, want - got)
                lines.append(f"{n} {c.code:<10} # G{c.grade} {c.name}"
                             + (f" ({TRIGGER.get(c.trigger, '?')})" if c.type == 2 else ""))
                got += n
            used += got
            return got

        starters = [c for c in pool if c.grade == 0 and c.type == 1]
        if not starters:
            raise SystemExit(f"{clan_name}: no grade 0 starter")
        first = starters[0]
        lines.append(f"1 {first.code:<10} # starting vanguard: {first.name}")
        trig = [c for c in pool if c.type == 2]
        heal = [c for c in trig if c.trigger == 4][:1]
        take(heal, 4)
        take([c for c in trig if c.trigger != 4], 16 - (4 if heal else 0))
        short = []
        for grade, want in SHAPE.items():
            got = take([c for c in pool if c.grade == grade and c.type == 1], want)
            if got < want:
                short.append(f"grade {grade}: {got}/{want}")
        out = DECKS / f"auto_{clan_name.lower()}.txt"
        title = f"{prefer[0] if prefer else 'Test'} {clan_name.replace('_', ' ').title()}"[:dl.NAME_MAX]
        head = [f"# written by vintage_decks.py auto {clan_name} --prefer {args.prefer}; edit freely",
                f"name: {title}", f"first: {first.code}"]
        DECKS.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(head + lines) + "\n", encoding="utf-8")
        print(f"{out.name}: {used + 1} cards" + (f" (short: {', '.join(short)})" if short else ""))


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Vintage test decks from text lists.")
    p.add_argument("--game", default=str(dl.GAME_DEFAULT))
    p.add_argument("--library", default=str(dl.LIBRARY), help="deck library file (for tests)")
    p.add_argument("--dry-run", action="store_true", help="only check the lists")
    p.add_argument("--force", action="store_true", help="also add lists that have problems")
    p.add_argument("--only", default="*.txt", help="only the lists matching this name pattern, e.g. bt12_*")
    p.add_argument("--update", action="store_true", help="also replace same-named decks with their lists")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("auto", help="write a list from a clan's newest cards")
    a.add_argument("clans", nargs="+")
    a.add_argument("--prefer", default="BT11,TD10,TD11", help="card sets to use first (comma separated)")
    sub.add_parser("fix-first", help="fill the empty FIRST VANGUARD slot of the library's vintage decks")
    args = p.parse_args()
    dl.LIBRARY = Path(args.library)
    {"auto": cmd_auto, "fix-first": cmd_fix_first}.get(args.cmd, cmd_add)(args)


if __name__ == "__main__":
    main()
