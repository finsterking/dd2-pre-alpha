"""Import a Bushiroad Deck Log deck into Vanguard Dear Days 2.

Decklog codes point at decks on Bushiroad's server, and that server only answers
requests made from its own pages. So the deck is read in the player's browser by
the bookmarklet in decklog_bookmarklet.js (it copies the deck's JSON), and this
tool turns that JSON into a game deck:

  python decklog_import.py              read the clipboard, show the deck, ask before adding
  python decklog_import.py deck.json    same, from a saved file
  python decklog_import.py --dry-run    only show what would be added
  python decklog_import.py list         list the decks in the deck library

The deck is appended to the donor engine's deck library
(%USERPROFILE%\\Saved Games\\VGDD2\\DeckLibrary\\library.bin); the engine shows
every library deck in the deck lists and puts it in the save by itself. The save
file and the game archive are never written. The game must be closed.

Card numbers are matched against the retail card table (app/data.lpkg) and the
mod loader's card registry (cards of the mods that are turned on). Variants and
printings the game lacks fall back to a card with the same name.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

# Tristen's pack (the install the user plays, every built G set) when present; same save / deck library either way
_AUTHOR = Path(r"I:\Dear Days 2 Author")
GAME_DEFAULT = _AUTHOR if (_AUTHOR / "VGDD2.exe").exists() else Path(__file__).resolve().parents[3]
_SAVED = Path(os.path.expandvars(r"%USERPROFILE%\Saved Games\VGDD2"))

NATION_NAMES: dict[int, str] = {
    0: "Nationless",
    1: "Dragon Empire",
    2: "Dark States",
    3: "Brandt Gate",
    4: "Keter Sanctuary",
    5: "Stoicheia",
    6: "Lyrical Monasterio",
    7: "BanG Dream!",
    8: "Monster Strike",
    11: "United Sanctuary",
    12: "Star Gate",
    13: "Dark Zone",
    14: "Magallanica",
    15: "Zoo",
    16: "Touken Ranbu",
    19: "Buddyfight",
}

REGULATION_NAMES: dict[int, str] = {1: "Standard", 2: "Vintage"}
TRIGGER_NAMES: dict[int, str] = {1: "Critical", 2: "Draw", 3: "Front", 4: "Heal", 5: "Over", 6: "Stand"}
CARD_TYPE_NAMES: dict[int, str] = {1: "Normal Unit", 2: "Trigger Unit", 4: "Order", 22: "G Unit"}


class DeckImportError(Exception):
    """Domain error raised by deck_import operations (converted to SystemExit by CLI)."""


def save_slot() -> int:
    """The save the game loads (engine saveslots.c: SaveSlot.txt 'slot=N'; 0 = main save, 1-10 = SAVE 2-11)."""
    try:
        m = re.search(r"^\s*slot\s*=\s*(\d+)", (_SAVED / "SaveSlot.txt").read_text(encoding="utf-8", errors="replace"), re.M)
        n = int(m.group(1)) if m else 0
    except OSError:
        n = 0
    return n if 0 < n <= 10 else 0


def library_path_for(slot: int | None = None) -> Path:
    s = save_slot() if slot is None else slot
    return _SAVED / "DeckLibrary" / (f"slot{s:02d}" if s else "") / "library.bin"


# per-save deck library: slot 0 = DeckLibrary\library.bin, slot N = DeckLibrary\slotNN\library.bin (deckfilter.c sv_subdir)
SLOT = save_slot()
LIBRARY = library_path_for(SLOT)

# ---- archive (LCAC v130 index, LCD1 zlib payloads) --------------------------------------------

CRC_TABLE = []
for _i in range(256):
    _v = _i
    for _ in range(8):
        _v = (_v >> 1) ^ (0xEDB88320 if _v & 1 else 0)
    CRC_TABLE.append(_v)


def lc_hash(data: bytes) -> int:
    acc = len(data)
    for byte in data:
        acc = (acc >> 8) ^ CRC_TABLE[(acc ^ byte) & 0xFF]
    return acc & 0xFFFFFFFF


def lcd1(payload: bytes) -> bytes:
    if payload[:4] != b"LCD1":
        return payload
    return zlib.decompress(payload[8:])


class Archive:
    def __init__(self, game: Path):
        self.base = game / "app" / "data.lpkg"
        index = lcd1(self.base.read_bytes())
        magic, version, count, _parts = struct.unpack_from("<4sIII", index)
        if magic != b"LCAC" or version != 130:
            raise DeckImportError(f"unexpected archive index in {self.base}")
        self.records = [struct.unpack_from("<IIiiQQ", index, 16 + 32 * k) for k in range(count)]

    def _read(self, rec) -> bytes:
        with open(f"{self.base}.{rec[2]}", "rb") as f:
            f.seek(rec[4])
            return lcd1(f.read(rec[5]))

    def by_path(self, path: str) -> bytes:
        name = path.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        key = (lc_hash(path.encode()), lc_hash(name.encode()))
        for rec in self.records:
            if (rec[0], rec[1]) == key:
                return self._read(rec)
        raise DeckImportError(f"{path} not found in the archive")

    def by_hash(self, full_hash: int) -> bytes:
        for rec in self.records:
            if rec[0] == full_hash:
                return self._read(rec)
        raise DeckImportError(f"archive entry {full_hash:#x} not found")


# ---- card database ----------------------------------------------------------------------------

TEXT_EN = 0x97545034            # card_text.mbb, English
TEXT_JP = 0x16138098            # card_text.mbb, Japanese


def mtbl_column0(data: bytes, column: int = 0) -> dict[int, str]:
    """One column of a TBB1 card_text table (0 names, 4 ability text): dense rows from a first key."""
    sec = struct.unpack_from("<I", data, 16 + 4 * column)[0]
    magic, _hdr, _size, count = struct.unpack_from("<4sIII", data, sec)
    if magic != b"MTBL":
        return {}
    first = struct.unpack_from("<I", data, sec + 16)[0]
    offs = struct.unpack_from(f"<{count}I", data, sec + 20)
    base = sec + 16
    out = {}
    for k, off in enumerate(offs):
        p = e = base + off
        while data[e:e + 2] != b"\0\0":
            e += 2
        if e > p:
            out[first + k] = data[p:e].decode("utf-16le", "replace")
    return out


@dataclass(slots=True)
class Card:
    id: int
    code: str
    nation: int
    grade: int
    regulation: int
    mod: str | None = None
    type: int = 0                                   # master +0x3C: 1 unit, 2 trigger, 4 order, 22 G unit
    clan: int = 0                                   # master +0x2C
    trigger: int = 0                                # master +0x42: 1 critical, 2 draw, 3 front, 4 heal, 5 over, 6 stand
    limit: int = 4                                  # master +0x64: copies in a deck when not 4 (16, 1)
    name: str = ""
    name_jp: str = ""
    text: str | None = None                         # English ability text (retail cards only)

    def __post_init__(self):
        if not self.limit:
            self.limit = 4

    def __hash__(self) -> int:
        return hash(self.id)

    @property
    def plain(self) -> bool:
        """No ability beyond reminder text, like a heal trigger's '(You may only have up to four ...)'."""
        text = re.sub(r"[\x00-\x1f]", "", self.text or "").strip() if self.text is not None else None
        return text is not None and (not text or text.startswith("("))


def master_row(row: bytes, mod=None) -> Card:
    cid = struct.unpack_from("<I", row, 0)[0]
    code = row[4:24].split(b"\0")[0].decode("ascii", "replace")
    regulation = struct.unpack_from("<H", row, 0x18)[0]
    return Card(cid, code, struct.unpack_from("<I", row, 0x1C)[0], row[0x3D], regulation, mod, row[0x3C],
                struct.unpack_from("<I", row, 0x2C)[0], row[0x42], row[0x64])


class CardDB:
    def __init__(self, game: Path):
        arc = Archive(game)
        data = arc.by_path("table/common/cardinfo/cardinfo_new.tbb")
        size, stride = struct.unpack_from("<II", data, 0x28)
        self.cards: dict[int, Card] = {}
        for k in range(size // stride):
            card = master_row(data[0x30 + k * stride:0x30 + (k + 1) * stride])
            self.cards[card.id] = card
        text_en = arc.by_hash(TEXT_EN)
        for cid, name in mtbl_column0(text_en).items():
            if cid in self.cards:
                self.cards[cid].name = name
        for cid, text in mtbl_column0(text_en, 4).items():
            if cid in self.cards:
                self.cards[cid].text = text
        for cid, name in mtbl_column0(arc.by_hash(TEXT_JP)).items():
            if cid in self.cards:
                self.cards[cid].name_jp = name
        self.disabled = self._mod_sources(game / "Modding Stuff" / "source" / "mods")
        self.by_code = {c.code.upper(): c for c in self.cards.values()}
        self.by_name: dict[str, list[Card]] = {}
        for c in self.cards.values():
            for n in {fold(c.name), fold(c.name_jp)} - {""}:
                self.by_name.setdefault(n, []).append(c)

    def _mod_sources(self, mods: Path) -> dict[str, str]:
        """card number -> mod id, for cards whose mod is turned off. Also gives the mods' cards that are on
        their Japanese names (the registry only carries English text) and reads each mod.json's
        "decklog_aliases" {other printing's number: card number}, e.g. JP D-PR/1386 -> EN D-PR/1002."""
        out = {}
        self.aliases: dict[str, str] = {}
        for cards_json in sorted(mods.glob("*/data/cards.json")):
            try:
                cards = json.loads(cards_json.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                continue
            for c in cards:
                number = str(c.get("card_number", "")).upper()
                if number and c.get("card_id") not in self.cards:
                    out[number] = cards_json.parent.parent.name
                elif c.get("card_id") in self.cards:
                    jp = ((c.get("text") or {}).get("jp") or {}).get("name")
                    if jp and not self.cards[c["card_id"]].name_jp:
                        self.cards[c["card_id"]].name_jp = jp
            try:
                info = json.loads((cards_json.parent.parent / "mod.json").read_text(encoding="utf-8-sig"))
            except (OSError, ValueError):
                info = {}
            for other, number in (info.get("decklog_aliases") or {}).items():
                self.aliases[base_number(other)] = base_number(number)
        return out


def fold(name: str) -> str:
    name = re.sub(r"(?i)\banniversary\b", "anniv", name or "")   # Decklog "10th anniv X" = the game's "10th anniversary X"
    return re.sub(r"[\s　・·,，=＝\-‐–—'’\"“”!！?？]+", "", name).casefold()


def base_number(number: str) -> str:
    """'DZ-SS13/002EN-R' -> 'DZ-SS13/002' (language suffix and art variants dropped)."""
    number = number.strip().upper()
    if "/" not in number:
        return number
    prefix, part = number.split("/", 1)
    part = part.split("-", 1)[0]
    if part.endswith("EN"):
        part = part[:-2]
    return f"{prefix}/{part}"


def resolve(db: CardDB, entry: dict) -> tuple[Card | None, str]:
    """Game card for one Decklog entry, and how it was found."""
    number = str(entry.get("card_number", ""))
    code = base_number(number)
    card = db.by_code.get(code)
    name = fold(str(entry.get("name", "")))
    # a name can be both a D/DZ (Standard) and a V/G (Vintage) card: keep the entry's own format
    era = 1 if code.startswith(("D-", "DZ-")) else VINTAGE
    if card and name and name not in (fold(card.name), fold(card.name_jp)):
        # numbers are not unique across printings: English DZ-BT11/EX31 is DZ-BT09/EX31 here, and our DZ-BT11/EX31 is another card
        same = sorted(db.by_name.get(name, []), key=lambda c: (c.regulation != era, not c.code.split("/", 1)[-1].isdigit(), c.id))
        if same:
            return same[0], f"as {same[0].code} (same name; {code} is {card.name} here)"
        return card, f"as {code}, but Decklog calls it {entry.get('name')} and the game {card.name}: check this card"
    if card:
        plain = number.upper() in (code, code + "EN")
        return card, "" if plain else f"as {code}"
    if code in db.disabled:
        return None, f"needs mod '{db.disabled[code]}' (turned off)"
    alias = db.aliases.get(code)
    if alias:
        card = db.by_code.get(alias)
        if card:
            return card, f"as {alias} (same card, other printing)"
        if alias in db.disabled:
            return None, f"needs mod '{db.disabled[alias]}' (turned off)"
    same = db.by_name.get(fold(str(entry.get("name", ""))), [])
    if same:
        prefix = code.split("/", 1)[0]
        same = sorted(same, key=lambda c: (c.regulation != era, c.code.split("/", 1)[0] != prefix,
                                           not c.code.split("/", 1)[-1].isdigit(), c.id))
        return same[0], f"by name as {same[0].code}"
    return None, "not in the game"


# ---- decks ------------------------------------------------------------------------------------

REC = 0x258
SLOTS = 100
G_UNIT = 22
TRIGGER = 2                                         # master +0x3C card type
VINTAGE = 2                                         # regulation
FIRST_VANGUARD = 0x1AC                              # vintage deck's starting vanguard id (see vintage_decks.py)
G_ZONE, G_ZONE_MAX = 0x15C, 16                      # G zone card ids (u32, no count; seen in a deck saved by the game
                                                    # 2026-10-28: 4x D-SS09/017 + 4x D-SS09/018 at +0x15C..+0x178)
NAME_MAX = 21                                       # UTF-16 name at +0x118, 22 units with the 0
LIB_HDR = 4 * 9 + 4 * SLOTS


def fnv(data: bytes) -> int:
    h = 2166136261
    for byte in data:
        h = ((h ^ byte) * 16777619) & 0xFFFFFFFF
    return h


def entries(deck: dict, key: str) -> list[dict]:
    value = deck.get(key) or []
    return value if isinstance(value, list) else []


def label_of(e: dict) -> str:
    return f"{e.get('card_number', '?')} {e.get('name', '')}".strip()


def expand(db: CardDB, items: list[dict], problems: list[str], notes: list[str], missing: list | None = None) -> list[Card]:
    """Game cards of Decklog entries; entries the game lacks go to `missing` (when given) instead of the problems."""
    cards = []
    for e in items:
        count = int(e.get("num") or 0)
        card, how = resolve(db, e)
        label = label_of(e)
        if card is None and missing is not None and how == "not in the game":
            missing.append((e, count))
            continue
        if card is None:
            problems.append(f"{count}x {label}: {how}")
            continue
        if how:
            notes.append(f"{label}: {how}")
        cards.extend([card] * count)
    return cards


# ---- stand-in triggers ------------------------------------------------------------------------
# Collab and promo trigger printings the game lacks (BanG Dream! EX cards, D-PR ...) are swapped for plain game triggers
# of the same kind. Decklog's deck data has no trigger kind, so it comes from the card's DingDongDB page.

DDB_URL = "https://dingdongdb.me/vanguard/cards/"
DDB_CACHE = Path(__file__).resolve().parent / "dingdongdb_cache.json"
TRIGGER_KINDS = {"Critical": 1, "Draw": 2, "Front": 3, "Heal": 4, "Over": 5, "Stand": 6}   # master +0x42
_ddb: dict | None = None
_ddb_lock = threading.Lock()


def ddb_card(number: str) -> dict | None:
    """DingDongDB's record of one printing ({type, g, trig, ...}), None when unknown or offline.
    Answers are kept in dingdongdb_cache.json; a network failure is not, so it is asked again next time."""
    global _ddb
    number = number.strip().upper()
    with _ddb_lock:
        if _ddb is None:
            try:
                _ddb = json.loads(DDB_CACHE.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                _ddb = {}
        if number in _ddb:
            return _ddb[number]
    req = urllib.request.Request(DDB_URL + urllib.parse.quote(number, safe=""), headers={"User-Agent": "DD2DeckImport"})
    try:
        html_text = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            return None
        html_text = ""
    except OSError:
        return None
    record = None
    # the page's Next.js payload is a JS string holding one {"id": number, ...} object per printing (no nested objects)
    for m in re.finditer(r'\\"card\\":(\{[^{}]*\})', html_text):
        try:
            r = json.loads(json.loads('"' + m.group(1) + '"'))
        except ValueError:
            continue
        if str(r.get("id", "")).upper() == number:
            record = r
            break
    with _ddb_lock:
        _ddb[number] = record
        try:
            tmp = DDB_CACHE.with_suffix(".tmp")
            tmp.write_text(json.dumps(_ddb, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, DDB_CACHE)
        except OSError:
            pass
    return record


def stand_ins(db: CardDB, main: list[Card], ride: list[Card], missing: list, problems: list[str], notes: list[str]):
    """Fill `main` for the `missing` (entry, count) triggers with plain game triggers of the same kind, regulation and
    nation as the deck, within each card's copy limit; any other missing card stays a problem."""
    deck = main + ride
    nation = Counter(c.nation for c in deck if c.nation).most_common(1)
    nation = nation[0][0] if nation else 0
    reg = Counter(c.regulation & 0xFFFF for c in deck).most_common(1)
    reg = reg[0][0] if reg else 1
    used = Counter(c.name or c.code for c in deck)
    for e, count in missing:
        label = label_of(e)
        rec = ddb_card(str(e.get("card_number", "")))
        kind = TRIGGER_KINDS.get(rec.get("trig")) if rec and "Trigger" in str(rec.get("type")) else None
        if kind is None:
            what = f"{rec.get('type')}, grade {rec.get('g')}" if rec else "not found there, or offline"
            problems.append(f"{count}x {label}: not in the game (DingDongDB: {what})")
            continue
        # plain cards first, then ones the deck already uses (fewer different names), then the oldest
        pool = sorted((c for c in db.cards.values() if c.type == TRIGGER and c.trigger == kind and c.nation == nation
                       and c.regulation & 0xFFFF == reg),
                      key=lambda c: (not c.plain, not used[c.name or c.code], c.id))
        got: list[Card] = []
        for c in pool:
            take = min(c.limit - used[c.name or c.code], count - len(got))
            if take > 0:
                got += [c] * take
                used[c.name or c.code] += take
            if len(got) == count:
                break
        main.extend(got)
        if got:
            notes.append(f"{label}: {rec['trig'].lower()} trigger the game lacks, stand-in "
                         + ", ".join(f"{n}x {c.code} {c.name}" for c, n in Counter(got).items()))
        if len(got) < count:
            problems.append(f"{count - len(got)}x {label}: {rec['trig'].lower()} trigger the game lacks, "
                            "and no stand-in of this nation is left")


def build_deck(db: CardDB, deck: dict, name_override: str | None):
    problems: list[str] = []
    notes: list[str] = []
    # Standard decks: "list" = the 50-card main deck, "p_list" = ride deck in slots grade_3..grade_0
    # plus extras in other slots (grade_p2 = Energy Generator crest), which the game supplies itself.
    # Buddyfight (DZ-TB01 / DZ-TB03, mods/dz_tb_buddyfight 2026-11-14): the buddy sits in slot grade_p3 -> a 5th ride card
    # (as the Super mod's deck list and vgsim); grade_p2 there is the Gauge Zone crest, left out like Energy Generator
    ride_items, buddy_items, extras = [], [], []
    for e in entries(deck, "p_list"):
        slot = str(e.get("slot", ""))
        (ride_items if re.fullmatch(r"grade_[0-3]", slot) else buddy_items if slot == "grade_p3" else extras).append(e)
    for e in extras:
        notes.append(f"{e.get('card_number')} {e.get('name', '')}: {e.get('slot')} card, not part of a game deck")
    main_items = entries(deck, "list")
    side = expand(db, entries(deck, "sub_list"), problems, notes)   # "sub_list" = the G zone (or side cards)
    g_zone = [c for c in side if c.type == G_UNIT]
    for c in sorted({c.id: c for c in side if c.type != G_UNIT}.values(), key=lambda c: c.id):
        problems.append(f"{c.code} {c.name}: side card that is not a G unit, not imported")
    if len(g_zone) > G_ZONE_MAX:
        problems.append(f"G zone has {len(g_zone)} cards; only the first {G_ZONE_MAX} are kept")
        g_zone = g_zone[:G_ZONE_MAX]
    missing: list = []
    main = expand(db, main_items, problems, notes, missing)
    ride = sorted(expand(db, ride_items, problems, notes), key=lambda c: -c.grade)
    stand_ins(db, main, ride, missing, problems, notes)
    # old D-era Decklog lists are 46 main + 4 ride (the ride deck counted toward the 50); the game wants 50 main
    # plus the ride deck, so the ride cards also go in the main deck once
    if len(main) == 46 and len(ride) == 4:
        names = Counter(fold(c.name) for c in main + ride)
        if all(names[fold(c.name)] <= c.limit for c in ride):
            main += ride
            notes.append("old 46 + 4 ride list: the 4 ride deck cards are also in the main deck (game needs 50)")
    buddy = expand(db, buddy_items, problems, notes)
    for c in buddy:
        notes.append(f"buddy {c.code} {c.name}: 5th ride card (Buddy Call is vgsim only for now: text in the game)")
    regs = Counter((c.regulation & 0xFFFF) for c in main + ride)
    regulation = regs.most_common(1)[0][0] if regs else 1
    if len(regs) > 1:
        problems.append("mixes Standard and Vintage cards")
    first = key = None
    if regulation == VINTAGE:
        # a vintage deck has no ride deck: its starting vanguard is one of the 50 and goes in the FIRST VANGUARD slot
        starters = [c for c in main if c.grade == 0 and c.type != TRIGGER]
        if starters:
            first = starters[0]
            main.remove(first)
            main.insert(0, first)
            if len({c.id for c in starters}) > 1:
                notes.append(f"starting vanguard {first.code} {first.name} (change it in the deck editor)")
        else:
            problems.append("no starting vanguard (a grade 0 that is not a trigger)")
        key = next((c for c in main if c.grade == 3), first)
    if len(main) != 50:
        problems.append(f"main deck has {len(main)} cards (the game expects 50)")
    if regulation == 1 and [c.grade for c in ride] != [3, 2, 1, 0]:
        problems.append(f"ride deck is grades {[c.grade for c in ride]} (expected 3, 2, 1, 0)")
    # the ride line's top card (ride deck grade 3; vintage: the first grade 3) = deck picture and deck name
    key = key or (ride[0] if ride else max(main, key=lambda c: c.grade, default=None))
    ride += buddy
    if len(main) > 60 or len(ride) > 10:
        raise DeckImportError("Deck is too large for a game deck record (max 60 main, 10 ride).")
    nations = Counter(c.nation for c in ride + main if c.nation)
    decklog_title = (deck.get("title") or f"Decklog {deck.get('deck_id', '')}").strip()
    ace = (key and (key.name or key.name_jp)) or ""
    if len(ace) > NAME_MAX and ", " in ace:         # "Fated One of Unparalleled, Varga Dragres" -> "Varga Dragres"
        ace = ace.rsplit(", ", 1)[1]
    title = (name_override or ace or decklog_title).strip()
    if len(title) > NAME_MAX:
        notes.append(f"name shortened to \"{title[:NAME_MAX]}\" (game limit {NAME_MAX}; use --name)")
    return {
        "title": title[:NAME_MAX],
        "decklog_title": decklog_title[:NAME_MAX],     # Replace still finds decks imported before ride-line names
        "code": deck.get("deck_id", ""),
        "main": main,
        "ride": ride,
        "g_zone": g_zone,
        "regulation": regulation,
        "first": first,
        "key": key,
        "nation": nations.most_common(1)[0][0] if nations else 0,
        "problems": problems,
        "notes": notes,
    }


def deck_record(d: dict, accessories: dict | None = None) -> bytes:
    r = bytearray(REC)
    acc = accessories or {}
    sleeve = int(acc.get("sleeve") or 0x58)
    holder = int(acc.get("holder") or 0x27)
    mat = int(acc.get("mat") or 1)
    vc = int(acc.get("vc") or 1)
    rc = int(acc.get("rc") or 1)
    fighter = int(acc.get("fighter") or 1)
    struct.pack_into("<II", r, 0x144, sleeve, 0x2A)    # main sleeves + empty slot default
    for off in range(0x210, 0x24C, 4):
        struct.pack_into("<I", r, off, 0x1D001D)
    r[0x24C] = 1
    for k, c in enumerate(d["main"]):
        struct.pack_into("<I", r, 4 * k, c.id)
    for k, c in enumerate(d["ride"]):
        struct.pack_into("<I", r, 0xF0 + 4 * k, c.id)
    for k, c in enumerate(d.get("g_zone", [])):
        struct.pack_into("<I", r, G_ZONE + 4 * k, c.id)
    name = d["title"].encode("utf-16le")
    r[0x118:0x118 + len(name)] = name
    struct.pack_into("<i", r, 0x150, d["nation"])
    struct.pack_into("<i", r, 0x1D4, d["regulation"])
    struct.pack_into("<4I", r, 0x1D8, holder, mat, vc, rc)
    if d.get("first"):
        struct.pack_into("<I", r, FIRST_VANGUARD, d["first"].id)
    key = d.get("key") or (d["ride"][0] if d["ride"] else max(d["main"], key=lambda c: c.grade, default=None))
    struct.pack_into("<II", r, 0x1E8, key.id if key else 0, fighter)
    now = dt.datetime.now()
    stamp = struct.pack("<6H", now.year, now.month, now.day, now.hour, now.minute, now.second)
    r[0x1F0:0x1FC] = stamp                            # creation time = the deck's identity
    r[0x200:0x20C] = stamp
    return bytes(r)


class Library:
    def __init__(self, path: Path):
        self.path = path
        b = path.read_bytes()
        if b[:4] != b"VGDL":
            raise DeckImportError(f"{path} is not a deck library")
        ver, count, self.next_id, rec = struct.unpack_from("<4I", b, 4)
        if ver != 1 or rec != REC or len(b) != LIB_HDR + count * (4 + REC) + 4:
            raise DeckImportError(f"{path}: unexpected layout")
        if struct.unpack_from("<I", b, len(b) - 4)[0] != fnv(b[:-4]):
            raise DeckImportError(f"{path}: checksum mismatch, refusing to touch it")
        self.header = bytearray(b[:LIB_HDR])
        self.decks = [(struct.unpack_from("<I", b, o)[0], b[o + 4:o + 4 + REC])
                      for o in range(LIB_HDR, LIB_HDR + count * (4 + REC), 4 + REC)]

    def find_same(self, record: bytes):
        for deck_id, r in self.decks:
            if r[:0x144] == record[:0x144]:            # same cards and name (the game rewrites +0x144/+0x148)
                return deck_id
        return None

    def append(self, record: bytes) -> int:
        deck_id = self.next_id
        self.decks.append((deck_id, record))
        self.next_id += 1
        struct.pack_into("<II", self.header, 8, len(self.decks), self.next_id)
        return deck_id

    def save(self):
        body = bytes(self.header) + b"".join(struct.pack("<I", i) + r for i, r in self.decks)
        data = body + struct.pack("<I", fnv(body))
        history = self.path.parent / "history"
        history.mkdir(exist_ok=True)
        now = dt.datetime.now()
        backup = history / f"library_{now:%Y%m%d_%H%M%S}_{now.microsecond // 1000:03d}.bin"
        shutil.copy2(self.path, backup)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, self.path)
        return backup


def deck_name(record: bytes) -> str:
    return record[0x118:0x144].decode("utf-16le", "replace").split("\0")[0]


def named_deck(lib, d: dict) -> int | None:
    """Library deck with this deck's name; decks imported before ride-line names carry the Decklog title."""
    for name in (d["title"], d.get("decklog_title")):
        hit = next((i for i, r in lib.decks if name and deck_name(r) == name), None)
        if hit is not None:
            return hit
    return None


def replace_deck(deck_id: int, record: bytes, saves: tuple | None = None) -> Path:
    """Put `record` in place of library deck `deck_id`, keeping its creation time (the deck's identity). A deck that
    is also in one of the game's 100 deck slots is replaced there too and the library's home hash set to the new
    slots, as vintage_decks.py fix-first does: at start the engine takes a changed slot over the library.
    `saves` = the save file pair (default SV_000). Returns the folder with the previous save + library."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
    import decklib    # noqa: E402
    import savedata   # noqa: E402
    lib = decklib.read_library(str(LIBRARY))
    ents = dict(lib["ents"])
    old = ents[deck_id]
    new = record[:decklib.TS] + old[decklib.TS:decklib.TS + 12] + record[decklib.TS + 12:]
    saves = saves or savedata.save_paths(SLOT)
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / dt.datetime.now().strftime(
        "decks_before_replace_%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*saves, LIBRARY):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    if deck_id in lib["home"]:
        save = savedata.SaveFile(saves[0])
        at = decklib.SAVE_OFF + lib["home"].index(deck_id) * decklib.REC
        save.body[at:at + decklib.REC] = new
        data = save.to_bytes()
        for p in saves:
            with open(p + ".tmp", "wb") as f:
                f.write(data)
            os.replace(p + ".tmp", p)
        lib["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
    ents[deck_id] = new
    lib["ents"] = [(i, ents[i]) for i, _ in lib["ents"]]
    decklib.write_library(str(LIBRARY), lib)
    return backup


def remove_deck(deck_id: int, saves: tuple | None = None) -> Path:
    """Remove a deck by library id from both library.bin and save deck slots (compacting slots safely).
    Game must be closed. Backs up save + library first and returns the backup directory."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
    import decklib    # noqa: E402
    import savedata   # noqa: E402
    slot_num = save_slot()
    lib_path = library_path_for(slot_num)
    lib = decklib.read_library(str(lib_path))
    ids = {i for i, _ in lib["ents"]}
    if deck_id not in ids:
        raise DeckImportError(f"Deck {deck_id} is not in the library.")
    saves = saves or savedata.save_paths(slot_num)
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / dt.datetime.now().strftime(
        "decks_before_remove_%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*saves, lib_path):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    if deck_id in lib["home"] and saves and os.path.exists(saves[0]):
        save = savedata.SaveFile(saves[0])
        slot_rec = lambda s: bytes(save.body[decklib.SAVE_OFF + s * decklib.REC:decklib.SAVE_OFF + (s + 1) * decklib.REC])
        sel = struct.unpack_from("<3i", save.body, decklib.SAVE_OFF + decklib.ARRAY)
        empty = next(
            (slot_rec(s) for s in range(decklib.SLOTS) if not decklib.used(slot_rec(s)) and not lib["home"][s]),
            deck_record({"title": "", "main": [], "ride": [], "g_zone": [], "regulation": 1, "nation": 0}),
        )
        kept = [s for s in range(decklib.SLOTS) if decklib.used(slot_rec(s)) and lib["home"][s] != deck_id]
        keep = [(slot_rec(s), lib["home"][s]) for s in kept]
        moved = {s: n for n, s in enumerate(kept)}
        fallback = next((moved[s] for s in sel if s in moved), 0)
        new_sel = [s if s < 0 else moved.get(s, fallback) for s in sel]
        home = [0] * decklib.SLOTS
        for s in range(decklib.SLOTS):
            rec, i = keep[s] if s < len(keep) else (empty, 0)
            save.body[decklib.SAVE_OFF + s * decklib.REC:decklib.SAVE_OFF + (s + 1) * decklib.REC] = rec
            home[s] = i
        struct.pack_into("<3i", save.body, decklib.SAVE_OFF + decklib.ARRAY, *new_sel)
        lib["sel"] = [home[s] if s >= 0 else 0 for s in new_sel]
        data = save.to_bytes()
        for p in saves:
            with open(p + ".tmp", "wb") as f:
                f.write(data)
            os.replace(p + ".tmp", p)
        lib["home"] = home
        lib["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
    lib["ents"] = [(i, r) for i, r in lib["ents"] if i != deck_id]
    decklib.write_library(str(lib_path), lib)
    return backup


def rename_deck(deck_id: int, new_name: str, saves: tuple | None = None) -> Path:
    """Rename a deck by library id in both library.bin and its save deck slot (if present).
    Game must be closed. Backs up save + library first and returns the backup directory."""
    clean = (new_name or "").strip()
    if not clean:
        raise DeckImportError("Deck name cannot be empty.")
    if len(clean) > NAME_MAX:
        raise DeckImportError(f"Deck name must be at most {NAME_MAX} characters.")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
    import decklib    # noqa: E402
    import savedata   # noqa: E402
    slot_num = save_slot()
    lib_path = library_path_for(slot_num)
    lib = decklib.read_library(str(lib_path))
    ents = dict(lib["ents"])
    if deck_id not in ents:
        raise DeckImportError(f"Deck {deck_id} is not in the library.")
    rec = bytearray(ents[deck_id])
    encoded = clean.encode("utf-16le")
    rec[0x118:0x144] = b"\x00" * (0x144 - 0x118)
    rec[0x118:0x118 + len(encoded)] = encoded
    new_rec = bytes(rec)
    saves = saves or savedata.save_paths(slot_num)
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / dt.datetime.now().strftime(
        "decks_before_rename_%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*saves, lib_path):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    if deck_id in lib["home"] and saves and os.path.exists(saves[0]):
        save = savedata.SaveFile(saves[0])
        at = decklib.SAVE_OFF + lib["home"].index(deck_id) * decklib.REC
        save.body[at:at + decklib.REC] = new_rec
        data = save.to_bytes()
        for p in saves:
            with open(p + ".tmp", "wb") as f:
                f.write(data)
            os.replace(p + ".tmp", p)
        lib["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
    ents[deck_id] = new_rec
    lib["ents"] = [(i, ents[i]) for i, _ in lib["ents"]]
    decklib.write_library(str(lib_path), lib)
    return backup


# ---- fighters & accessories catalog + AI Vanguard matcher -------------------------------------

ACCESSORY_FIELDS = {"sleeve": 0x144, "holder": 0x1D8, "mat": 0x1DC, "vc": 0x1E0, "rc": 0x1E4, "fighter": 0x1EC}

# Canonical Vanguard / Archetype -> Fighter name keywords (checked in order)
_VANGUARD_FIGHTER_HINTS: list[tuple[tuple[str, ...], str]] = [
    (("rezael", "fated one of miracles"), "Akina Myodo"),
    (("varga", "rakshasa"), "Nao Inabe"),
    (("blangdmire", "zero"), "Suo Yobitsugi"),
    (("krysrain",), "Mikoto Saito"),
    (("liael", "amorta", "odium"), "Hikari Myodo"),
    (("drajeweled", "ignis", "magnus"), "Michiru Hazama"),
    (("nirvana", "vairina", "jheva", "mahar"), "Yu-yu Kondo"),
    (("bruce", "vianne", "diabolos"), "Danji Momoyama"),
    (("bastion", "accord", "prime"), "Tohya Ebata"),
    (("magnolia", "elder", "patriarch", "masques"), "Megumi Okura"),
    (("orfist", "regis", "masques"), "Zakusa Ishigame"),
    (("seraph", "purelight", "snow", "prison"), "Tomari Seto"),
    (("bavsargra", "aksayya"), "Mirei Minae"),
    (("youthberk", "revolform", "skyfall"), "Raika Koshiba"),
    (("lianorn", "vivace", "masques"), "Urara Haneyama"),
    (("zorga", "nadir", "masques"), "Masanori Iseki"),
    (("welstra", "blitz arms", "freiheitz"), "Taizo Kiyokura"),
    (("levidras", "empireo"), "Kuon Aikawa"),
    (("impauldio",), "Senka Kanae"),
    (("aelquilibra",), "Nao Inabe"),
    (("veissrugr", "mythisch"), "Kagetsu Yakumo"),
    (("artisaria",), "Suzune Rokuoin"),
    (("gramgrace", "sieg"), "Yuki Ichidoji"),
    (("favrneel", "rheingold"), "Rasen Ichidoji"),
    (("chronojet", "chronofang", "gear chronicle", "nextage", "chronodragon"), "Chrono Shindou"),
    (("blaster blade", "alfred", "majesty lord", "gancelot", "liberator", "altmile", "ezzell", "messiah"), "Aichi Sendou"),
    (("overlord", "kagero", "nouvelle", "perditions", "blademaster", "vermilion", "narukami", "descendant"), "Toshiki Kai"),
    (("blaster dark", "phantom blaster", "mordred", "revenger", "diablo", "luard", "claret"), "Ren Suzugamori"),
    (("tsukuyomi", "amaterasu", "battle sister", "oracle", "susanoo"), "Misaki Tokura"),
    (("asura kaiser", "blau", "victor", "beast deity", "nova grappler", "raizer"), "Kamui Katsuragi"),
    (("astroea", "bico"), "Sophie Belle"),
    (("shojodoji",), "Shinobu Kajita"),
    (("kheios", "mikani"), "Mika Shibuya"),
    (("baromagnes",), "Kanji Meguro"),
    (("eugene",), "Gosetsu Katsushika"),
    (("hexorb",), "Kana Aoyama"),
    (("alestiel", "loronerol", "feltyrosa", "clarissa", "wilista", "kairi", "fortia", "michu", "mediell", "luticia", "charmout", "coral", "pacifica"), "Mika Shibuya"),
]

# Nation -> preferred playmat keywords (checked in order)
_NATION_MAT_HINTS: dict[int, tuple[str, ...]] = {
    1: ("The Dragonic", "Flames", "Meteor"),
    2: ("The Demonic", "Mirage", "Circuit Spark"),
    3: ("Cyberspace", "Gears", "Circuit Spark"),
    4: ("The Angelic", "Knight of the Legend", "Spark"),
    5: ("Plant", "The Beast", "Splash"),
    6: ("PRISM", "Märchen", "Splash"),
    7: ("PRISM", "Spark"),
    8: ("Flames", "Meteor"),
    11: ("Knight of the Legend", "The Angelic"),
    12: ("Cyberspace", "Circuit Spark"),
    13: ("The Demonic", "Mirage"),
    14: ("Splash", "Mirage"),
    15: ("Plant", "The Beast"),
    16: ("Shrine", "Knight of the Legend"),
    19: ("Flames", "Meteor"),
}

_NATION_FIGHTER_FALLBACK: dict[int, str] = {
    1: "Nao Inabe",
    2: "Suo Yobitsugi",
    3: "Taizo Kiyokura",
    4: "Akina Myodo",
    5: "Megumi Okura",
    6: "Mikoto Saito",
    11: "Aichi Sendou",
    12: "Kamui Katsuragi",
    13: "Ren Suzugamori",
    14: "Masanori Iseki",
    15: "Megumi Okura",
    16: "Toshiki Kai",
}


class AccessoryCatalog:
    """Selectable fighters, sleeves, deck holders, playmats, V-circles, and R-circles from data.lpkg."""

    def __init__(self, game: Path = GAME_DEFAULT):
        arc = Archive(game)
        sup = arc.by_path("language/en/table/common/supply/supply_list.mbb")
        com = arc.by_path("language/en/table/common/common.mbb")

        def clean_list(sec_map: dict[int, str], min_id: int = 1) -> list[dict]:
            out = []
            for idx, name in sorted(sec_map.items()):
                n = (name or "").replace("\ue001", " ").strip()
                if idx >= min_id and n and n not in ("NoData", "dummy", "???"):
                    out.append({"id": idx, "name": n})
            return out

        fanchar_ids: set[int] = set()
        fc = game / "vgdd2_fanchars.txt"
        if fc.exists():
            for line in fc.read_text(encoding="utf-8", errors="ignore").splitlines():
                m = re.match(r"^\s*(\d+)\b", line)
                if m:
                    fanchar_ids.add(int(m.group(1)))

        raw_fighters = mtbl_column0(com, 1)
        self.fighters = [
            {"id": idx, "name": name.replace("\ue001", " ").strip()}
            for idx, name in sorted(raw_fighters.items())
            if (1 <= idx <= 54 or idx in fanchar_ids)
            and name
            and name.strip() not in ("dummy", "???", "NoData")
        ]
        self.sleeves = clean_list(mtbl_column0(sup, 4))
        self.mats = clean_list(mtbl_column0(sup, 6))
        self.holders = clean_list(mtbl_column0(sup, 8))
        self.vcs = clean_list(mtbl_column0(sup, 10))
        self.rcs = clean_list(mtbl_column0(sup, 12))

    def to_dict(self) -> dict:
        return {
            "fighters": self.fighters,
            "sleeves": self.sleeves,
            "holders": self.holders,
            "mats": self.mats,
            "vcs": self.vcs,
            "rcs": self.rcs,
        }


def _tokens(text: str) -> set[str]:
    stop = {"of", "the", "and", "in", "to", "for", "a", "an", "one", "fated", "destined", "dragon", "knight", "maiden", "circle", "v", "r"}
    return {t for t in re.findall(r"[a-z0-9]{3,}", (text or "").lower()) if t not in stop}


def _best_item(items: list[dict], queries: list[str], fallback_id: int) -> dict:
    """Pick the highest-scoring item matching any query phrase or token overlap."""
    best = None
    best_score = 0
    for q in queries:
        ql = (q or "").strip().lower()
        if not ql:
            continue
        qt = _tokens(ql)
        for item in items:
            nl = item["name"].lower()
            score = 0
            if ql == nl:
                score = 120
            elif len(ql) >= 4 and ql in nl:
                score = 85 + min(len(ql), 20)
            elif len(nl) >= 4 and nl in ql:
                score = 70 + min(len(nl), 20)
            elif qt:
                nt = _tokens(nl)
                overlap = qt & nt
                if overlap:
                    score = len(overlap) * 28
            if score > best_score:
                best_score = score
                best = item
        if best_score >= 85:
            break
    if best is not None:
        return best
    return next((x for x in items if x["id"] == fallback_id), items[0] if items else {"id": fallback_id, "name": ""})


def recommend_accessories(catalog: AccessoryCatalog, deck_info: dict) -> dict:
    """AI best-match assignment of fighter, sleeves, deck holder, playmat, V-circle, and R-circle for a deck."""
    title = str(deck_info.get("title") or "")
    key_card = deck_info.get("key")
    ace_name = ""
    if isinstance(key_card, Card):
        ace_name = key_card.name or key_card.name_jp
    elif isinstance(key_card, dict):
        ace_name = str(key_card.get("name") or "")
    ride_names = [
        (c.name if isinstance(c, Card) else str(c.get("name") or ""))
        for c in (deck_info.get("ride") or [])
    ]
    nation = int(deck_info.get("nation") or 0)
    nation_name = NATION_NAMES.get(nation, "")
    blob = " ".join([title, ace_name, *ride_names]).lower()

    # 1. Pick Fighter
    fighter_query = ""
    for keywords, fname in _VANGUARD_FIGHTER_HINTS:
        if any(kw in blob for kw in keywords):
            fighter_query = fname
            break
    if not fighter_query:
        fighter_query = _NATION_FIGHTER_FALLBACK.get(nation, "Yuki Ichidoji")
    fighter = _best_item(catalog.fighters, [fighter_query, title, ace_name], fallback_id=1)

    # Short ace fragment after comma (e.g. "Fated One of Unparalleled, Varga Dragres" -> "Varga Dragres")
    short_ace = ace_name.rsplit(", ", 1)[-1] if ", " in ace_name else ace_name
    vanguard_queries = [q for q in (short_ace, ace_name, title, fighter["name"], nation_name) if q]

    # 2. Pick Sleeves & Deck Holder (prefer exact Vanguard art first, then Fighter, then Nation)
    sleeve = _best_item(catalog.sleeves, vanguard_queries, fallback_id=0x58)
    holder = _best_item(catalog.holders, vanguard_queries, fallback_id=0x27)

    # 3. Pick V-Circle & R-Circle (prefer Fighter first, then Vanguard, then Nation)
    circle_queries = [fighter["name"], short_ace, title, nation_name]
    vc = _best_item(catalog.vcs, circle_queries, fallback_id=1)
    rc = _best_item(catalog.rcs, circle_queries, fallback_id=1)

    # 4. Pick Playmat (check special themes first, then Nation palette)
    mat_queries = list(_NATION_MAT_HINTS.get(nation, ("VGDD2",)))
    if "chrono" in blob or "gear" in blob:
        mat_queries.insert(0, "Gears")
    elif "ice" in blob or "snow" in blob or "frost" in blob:
        mat_queries.insert(0, "Trees of Ice")
    elif "shrine" in blob or "shojodoji" in blob or "stealth" in blob:
        mat_queries.insert(0, "Shrine")
    elif "angel" in blob or "rezael" in blob or "liael" in blob:
        mat_queries.insert(0, "The Angelic")
    mat = _best_item(catalog.mats, mat_queries, fallback_id=1)

    label = short_ace or title or nation_name or "deck"
    reason = f"Matched {label} ({nation_name or 'Vanguard'}) → {fighter['name']} · {sleeve['name']} sleeves · {mat['name']} mat"
    return {
        "fighter": fighter["id"],
        "sleeve": sleeve["id"],
        "holder": holder["id"],
        "mat": mat["id"],
        "vc": vc["id"],
        "rc": rc["id"],
        "names": {
            "fighter": fighter["name"],
            "sleeve": sleeve["name"],
            "holder": holder["name"],
            "mat": mat["name"],
            "vc": vc["name"],
            "rc": rc["name"],
        },
        "reason": reason,
    }


def update_deck_accessories(deck_id: int, accessories: dict, saves: tuple | None = None) -> Path:
    """Update fighter & accessories of a library deck in library.bin and its save slot (with backup)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
    import decklib    # noqa: E402
    import savedata   # noqa: E402
    slot_num = save_slot()
    lib_path = library_path_for(slot_num)
    lib = decklib.read_library(str(lib_path))
    ents = dict(lib["ents"])
    if deck_id not in ents:
        raise DeckImportError(f"Deck {deck_id} is not in the library.")
    rec = bytearray(ents[deck_id])
    for field, off in ACCESSORY_FIELDS.items():
        if field in accessories and accessories[field] is not None:
            struct.pack_into("<I", rec, off, int(accessories[field]))
    new_rec = bytes(rec)
    saves = saves or savedata.save_paths(slot_num)
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / dt.datetime.now().strftime(
        "decks_before_accessories_%Y%m%d-%H%M%S-%f")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*saves, lib_path):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    if deck_id in lib["home"] and saves and os.path.exists(saves[0]):
        save = savedata.SaveFile(saves[0])
        at = decklib.SAVE_OFF + lib["home"].index(deck_id) * decklib.REC
        save.body[at:at + decklib.REC] = new_rec
        data = save.to_bytes()
        for p in saves:
            with open(p + ".tmp", "wb") as f:
                f.write(data)
            os.replace(p + ".tmp", p)
        lib["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
    ents[deck_id] = new_rec
    lib["ents"] = [(i, ents[i]) for i, _ in lib["ents"]]
    decklib.write_library(str(lib_path), lib)
    return backup


def inspect_record(db: CardDB, deck_id: int, record: bytes) -> dict:
    """Decode a stored library.bin deck record into the same shape as build_deck() for inspection."""
    main_ids = [struct.unpack_from("<I", record, 4 * k)[0] for k in range(60)]
    ride_ids = [struct.unpack_from("<I", record, 0xF0 + 4 * k)[0] for k in range(10)]
    g_ids = [struct.unpack_from("<I", record, G_ZONE + 4 * k)[0] for k in range(G_ZONE_MAX)]
    first_id = struct.unpack_from("<I", record, FIRST_VANGUARD)[0]
    key_id = struct.unpack_from("<I", record, 0x1E8)[0]
    nation = struct.unpack_from("<i", record, 0x150)[0]
    regulation = struct.unpack_from("<i", record, 0x1D4)[0]

    def resolve_id(cid: int) -> Card:
        return db.cards.get(cid) or Card(cid, f"#{cid}", 0, 0, regulation, name=f"Unknown card #{cid}")

    main = [resolve_id(cid) for cid in main_ids if cid]
    ride = [resolve_id(cid) for cid in ride_ids if cid]
    g_zone = [resolve_id(cid) for cid in g_ids if cid]
    first = next((c for c in main if c.id == first_id), None) if first_id else None
    key = db.cards.get(key_id) if key_id else None
    y, mo, day, hh, mm, ss = struct.unpack_from("<6H", record, 0x1F0)
    created = f"{y:04d}-{mo:02d}-{day:02d} {hh:02d}:{mm:02d}" if y else ""
    accessories = {field: struct.unpack_from("<I", record, off)[0] for field, off in ACCESSORY_FIELDS.items()}
    return {
        "deck_id": deck_id,
        "title": deck_name(record),
        "code": f"LIB-{deck_id}",
        "main": main,
        "ride": ride,
        "g_zone": g_zone,
        "regulation": regulation,
        "first": first,
        "key": key,
        "nation": nation,
        "created": created,
        "accessories": accessories,
        "problems": [],
        "notes": [],
    }


def serialize_deck(d: dict) -> dict:
    """Convert a build_deck() or inspect_record() dict into a JSON-serializable summary for the UI."""
    first = d.get("first")
    key = d.get("key")

    def card_rows(cards: list[Card], grouped: bool) -> list[dict]:
        items = list(Counter(cards).items()) if grouped else [(c, 1) for c in cards]
        if grouped:
            items.sort(key=lambda pair: (-pair[0].grade, pair[0].type, pair[0].code))
        rows = []
        for c, qty in items:
            rows.append({
                "id": c.id,
                "qty": qty,
                "grade": c.grade,
                "code": c.code,
                "name": c.name or c.name_jp or c.code,
                "name_jp": c.name_jp,
                "type": CARD_TYPE_NAMES.get(c.type, "Card"),
                "type_id": c.type,
                "trigger": TRIGGER_NAMES.get(c.trigger, "") if c.type == TRIGGER else "",
                "nation": NATION_NAMES.get(c.nation, f"Nation {c.nation}"),
                "is_first": bool(first is not None and c.id == first.id),
                "is_key": bool(key is not None and c.id == key.id),
            })
        return rows

    grade_counts: dict[str, int] = {"0": 0, "1": 0, "2": 0, "3": 0, "4+": 0}
    trigger_counts: dict[str, int] = {}
    type_counts: dict[str, int] = {"Normal": 0, "Trigger": 0, "Order": 0}
    for c in d["main"]:
        g_key = str(c.grade) if c.grade <= 3 else "4+"
        grade_counts[g_key] = grade_counts.get(g_key, 0) + 1
        if c.type == TRIGGER:
            type_counts["Trigger"] += 1
            tname = TRIGGER_NAMES.get(c.trigger, "Other")
            trigger_counts[tname] = trigger_counts.get(tname, 0) + 1
        elif c.type == 4:
            type_counts["Order"] += 1
        else:
            type_counts["Normal"] += 1

    reg = d.get("regulation", 1)
    nat = d.get("nation", 0)
    return {
        "deck_id": d.get("deck_id"),
        "title": d["title"],
        "decklog_title": d.get("decklog_title", d["title"]),
        "code": d.get("code", ""),
        "regulation": reg,
        "regulation_name": REGULATION_NAMES.get(reg, str(reg)),
        "nation": nat,
        "nation_name": NATION_NAMES.get(nat, f"Nation {nat}"),
        "created": d.get("created", ""),
        "counts": {
            "main": len(d["main"]),
            "ride": len(d["ride"]),
            "g_zone": len(d.get("g_zone", [])),
        },
        "grades": grade_counts,
        "triggers": trigger_counts,
        "types": type_counts,
        "ride": card_rows(d["ride"], grouped=False),
        "main": card_rows(d["main"], grouped=True),
        "g_zone": card_rows(d.get("g_zone", []), grouped=True),
        "notes": list(d.get("notes", [])),
        "problems": list(d.get("problems", [])),
        "accessories": d.get("accessories"),
    }


# ---- official site deck recipes ---------------------------------------------------------------
# Both official sites load their deck recipes from plain JSON (no bot check, unlike Decklog). A page can hold several decks
# (team events: Player 1-3; JP event pages: one deck per player).
# - English: en.cf-vanguard.com/deckrecipe/detail/<uri> -> /manage/en-api/deckrecipe?uri=<uri> = {master, recipes[cards]}
# - Japanese: cf-vanguard.com/deckrecipe/<category>/<page>: the page's data-recipe-id="N" divs, each
#   /manage/deckrecipe/detail?id=N = {deck, details}
# Cards: card_kind 3 = G unit (G zone), 9 = crest / landscape card (Energy Generator); with the new ride format
# (EN master.new_ride_format, JP new_deck_format2024) the is_ride rows are a separate ride deck and the main deck lists
# its 50 cards in full; without it is_ride only marks cards inside the main deck.
OFFICIAL_RE = re.compile(r"((?:en\.)?cf-vanguard\.com/deckrecipe/[A-Za-z0-9_/-]+)")


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return "" if e.code == 404 else e.read().decode("utf-8", "replace")


def _recipe_deck(cards: list, new_ride: bool, deck_id: str, title: str) -> dict:
    main, side, ride = [], [], []
    for c in cards:
        e = {"card_number": c.get("card_number", ""), "name": html.unescape(c.get("card_name") or ""),
             "num": int(c.get("num") or 1)}
        kind = int(c.get("card_kind") or 0)
        is_ride = int(c.get("is_ride") or 0)
        if kind == 9:
            if is_ride or new_ride:
                ride.append({**e, "slot": "crest"})
        elif kind == 3:
            side.append(e)
        elif new_ride and is_ride:
            ride.append({**e, "num": 1, "slot": f"grade_{c.get('grade')}"})
        else:
            main.append(e)
    return {"deck_id": deck_id, "title": html.unescape(title).strip() or deck_id, "game_title_id": 1,
            "list": main, "sub_list": side, "p_list": ride}


def official_decks(link: str) -> list[dict]:
    """Every deck on an official deck recipe page (English or Japanese site), as Decklog-shaped dicts
    (deck_id, title, list, sub_list, p_list) for build_deck."""
    m = OFFICIAL_RE.search(link)
    if not m:
        raise ValueError(f"not an official deck recipe link: {link}")
    path = m.group(1).rstrip("/")
    if path.startswith("en."):
        uri = path.rsplit("/", 1)[-1]
        body = _get("https://en.cf-vanguard.com/manage/en-api/deckrecipe?uri=" + uri)
        if not body.lstrip().startswith("{"):
            raise ValueError(f"no deck recipe called {uri} on the English official site")
        data = json.loads(body)
        new_ride = bool((data.get("master") or {}).get("new_ride_format"))
        decks = []
        for n, rec in enumerate(data.get("recipes") or [], 1):
            name = re.search(r"Deck Name\s*(?::|&#58;)\s*([^<\n]+)", rec.get("comment") or "")
            title = rec.get("deck_title") or (name.group(1) if name else "") or rec.get("title") or ""
            decks.append(_recipe_deck(rec.get("cards") or [], new_ride, f"{uri}#{n}", title))
        return decks
    page = _get("https://" + path)
    ids = list(dict.fromkeys(re.findall(r'data-recipe-id="(\d+)"', page)))
    if not ids:
        raise ValueError(f"no deck recipe on https://{path} (the Japanese page holds no recipe data)")
    decks = []
    for rid in ids:
        body = _get("https://cf-vanguard.com/manage/deckrecipe/detail?id=" + rid)
        data = json.loads(body) if body.lstrip().startswith("{") else {}
        if not data.get("success"):
            raise ValueError(f"the Japanese site did not send deck recipe {rid}")
        deck = data.get("deck") or {}
        new_ride = bool(data.get("new_deck_format2024") or deck.get("new_deck_format2024"))
        decks.append(_recipe_deck(data.get("details") or [], new_ride, f"JP{rid}",
                                  deck.get("deck_name") or deck.get("name") or ""))
    return decks


# ---- input / safety ---------------------------------------------------------------------------

def read_input(path: str | None) -> dict:
    if path:
        text = Path(path).read_text(encoding="utf-8-sig")
    else:
        out = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                              "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"],
                             capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        text = out.stdout.decode("utf-8", "replace")
    text = text.strip()
    if not text.startswith("{"):
        raise DeckImportError("No Decklog deck found. Open the deck on Decklog, click the bookmarklet, "
                              "then run this again (or pass a saved .json file).")
    deck = json.loads(text)
    if not deck.get("deck_id"):
        raise DeckImportError("That JSON is not a Decklog deck.")
    if deck.get("game_title_id") not in (1, "1", None):
        raise DeckImportError(f"Deck {deck.get('deck_id')} is not a Cardfight!! Vanguard deck.")
    return deck


def game_running() -> bool:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"],
                         capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return b"vgdd2.exe" in out.stdout.lower()


def show(d: dict):
    reg = {1: "Standard", 2: "Vintage"}.get(d["regulation"], d["regulation"])
    print(f"Deck {d['code']}: \"{d['title']}\"  ({reg}, nation {d['nation']})")
    print("  Ride deck:", ", ".join(f"G{c.grade} {c.name or c.code}" for c in d["ride"]) or "(none)")
    if d.get("first"):
        print(f"  First vanguard: {d['first'].code} {d['first'].name}")
    print(f"  Main deck: {len(d['main'])} cards")
    for card, n in Counter(d["main"]).items():
        print(f"    {n}x {card.code:<16} {card.name}")
    if d.get("g_zone"):
        print(f"  G zone: {len(d['g_zone'])} cards")
        for card, n in Counter(d["g_zone"]).items():
            print(f"    {n}x {card.code:<16} {card.name}")
    for line in d["notes"]:
        print("  note:", line)
    for line in d["problems"]:
        print("  PROBLEM:", line)


def cmd_list(_args):
    lib = Library(LIBRARY)
    for deck_id, r in lib.decks:
        reg = {1: "Std", 2: "Vin"}.get(struct.unpack_from("<i", r, 0x1D4)[0], "?")
        print(f"{deck_id:5d}  {reg}  {deck_name(r)}")
    print(f"{len(lib.decks)} decks in {LIBRARY}")


def cmd_import(args):
    deck = read_input(args.file)
    db = CardDB(Path(args.game))
    d = build_deck(db, deck, args.name)
    show(d)
    if args.dry_run:
        return
    if not d["main"]:
        raise SystemExit("Nothing to add.")
    if d["problems"] and not args.force:
        raise SystemExit("Not added because of the problems above (use --force to add it anyway "
                         "and fix it in the deck editor).")
    if game_running():
        raise SystemExit("Close Vanguard Dear Days 2 first: the game rewrites the deck library while it runs.")
    if not LIBRARY.exists():
        raise SystemExit(f"No deck library at {LIBRARY}. Start the game with the mod loader once first.")
    lib = Library(LIBRARY)
    record = deck_record(d)
    same = lib.find_same(record)
    if same is not None and not args.force:
        raise SystemExit(f"This deck is already in the library (deck {same}).")
    named = named_deck(lib, d)
    if args.replace and named is None:
        raise SystemExit(f"No deck named \"{d['title']}\" to replace.")
    if not args.yes:
        if not sys.stdin.isatty():
            raise SystemExit("Not added: run with --yes to add without asking.")
        verb = "Replace the game's deck with this one" if args.replace else "Add this deck to the game"
        if input(f"{verb}? [y/N] ").strip().lower() not in ("y", "yes"):
            raise SystemExit("Not added.")
    if args.replace:
        backup = replace_deck(named, record)
        print(f"Replaced library deck {named}. Previous save + library in {backup}.")
        return
    deck_id = lib.append(record)
    backup = lib.save()
    print(f"Added as library deck {deck_id}. Previous library saved as {backup}.")
    print("Start the game: it is in the deck lists (ALL tab" + (" and its nation's tab)." if 1 <= d["nation"] <= 6 else
                                                               "; nation tabs cover the six D nations only)."))


def main():
    global LIBRARY
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Import a Decklog deck into Vanguard Dear Days 2.")
    p.add_argument("file", nargs="?", help="deck JSON saved by the bookmarklet (default: the clipboard), or 'list'")
    p.add_argument("--name", help="deck name in the game (max 21 characters; default: the ride line's grade 3)")
    p.add_argument("--dry-run", action="store_true", help="only show the deck")
    p.add_argument("--yes", action="store_true", help="add without asking")
    p.add_argument("--force", action="store_true", help="add even with problems or when already present")
    p.add_argument("--replace", action="store_true",
                   help="replace the game's deck with the same name (also in its deck slot), e.g. to refill a deck "
                        "that came in short; your in-game edits of that deck are lost")
    p.add_argument("--game", default=str(GAME_DEFAULT), help="game folder")
    p.add_argument("--library", default=str(LIBRARY), help="deck library file (for tests)")
    args = p.parse_args()
    LIBRARY = Path(args.library)
    try:
        if args.file == "list":
            cmd_list(args)
        else:
            cmd_import(args)
    except DeckImportError as e:
        raise SystemExit(str(e)) from e


if __name__ == "__main__":
    main()
