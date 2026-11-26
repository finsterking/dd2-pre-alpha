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
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter
from pathlib import Path

# Tristen's pack (the install the user plays, every built G set) when present; same save / deck library either way
_AUTHOR = Path(r"I:\Dear Days 2 Author")
GAME_DEFAULT = _AUTHOR if (_AUTHOR / "VGDD2.exe").exists() else Path(__file__).resolve().parents[3]
LIBRARY = Path(os.path.expandvars(r"%USERPROFILE%\Saved Games\VGDD2\DeckLibrary\library.bin"))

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
            raise SystemExit(f"unexpected archive index in {self.base}")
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
        raise SystemExit(f"{path} not found in the archive")

    def by_hash(self, full_hash: int) -> bytes:
        for rec in self.records:
            if rec[0] == full_hash:
                return self._read(rec)
        raise SystemExit(f"archive entry {full_hash:#x} not found")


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


class Card:
    __slots__ = ("id", "code", "nation", "grade", "regulation", "name", "name_jp", "mod", "type", "clan", "trigger", "limit",
                 "text")

    def __init__(self, cid, code, nation, grade, regulation, mod=None, card_type=0, clan=0, trigger=0, limit=0):
        self.limit = limit or 4                     # master +0x64: copies in a deck when not 4 (16, 1)
        self.id, self.code, self.nation, self.grade, self.regulation = cid, code, nation, grade, regulation
        self.type = card_type                       # master +0x3C: 1 unit, 2 trigger, 4 order, 22 G unit
        self.clan = clan                            # master +0x2C
        self.trigger = trigger                      # master +0x42: 1 critical, 2 draw, 4 heal, 6 stand
        self.name = self.name_jp = ""
        self.text = None                            # English ability text (retail cards only)
        self.mod = mod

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
        self._load_registry(game / "modloader" / "cache" / "runtime" / "card_registry.bin")
        self.disabled = self._mod_sources(game / "mods")
        self.by_code = {c.code.upper(): c for c in self.cards.values()}
        self.by_name: dict[str, list[Card]] = {}
        for c in self.cards.values():
            for n in {fold(c.name), fold(c.name_jp)} - {""}:
                self.by_name.setdefault(n, []).append(c)

    def _load_registry(self, path: Path):
        """Cards of the mods that are on (DCR1: header, then 172-byte master row + 9 texts each)."""
        if not path.exists():
            return
        b = path.read_bytes()
        if b[:4] != b"DCR1":
            raise SystemExit(f"unexpected card registry {path}")
        _ver, count, stride, texts = struct.unpack_from("<4I", b, 4)
        cur = 52
        for _ in range(count):
            card = master_row(b[cur:cur + stride], mod="(mod)")
            cur += stride
            for t in range(texts):
                size = struct.unpack_from("<I", b, cur)[0]
                cur += 4
                if size == 0xFFFFFFFF:
                    continue
                if t == 0:
                    card.name = b[cur:cur + size].decode("utf-16le", "replace")
                cur += size
            self.cards[card.id] = card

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


def ddb_card(number: str) -> dict | None:
    """DingDongDB's record of one printing ({type, g, trig, ...}), None when unknown or offline.
    Answers are kept in dingdongdb_cache.json; a network failure is not, so it is asked again next time."""
    global _ddb
    if _ddb is None:
        try:
            _ddb = json.loads(DDB_CACHE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _ddb = {}
    number = number.strip().upper()
    if number in _ddb:
        return _ddb[number]
    req = urllib.request.Request(DDB_URL + urllib.parse.quote(number, safe=""), headers={"User-Agent": "DD2DeckImport"})
    try:
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            return None
        html = ""
    except OSError:
        return None
    record = None
    # the page's Next.js payload is a JS string holding one {"id": number, ...} object per printing (no nested objects)
    for m in re.finditer(r'\\"card\\":(\{[^{}]*\})', html):
        try:
            r = json.loads(json.loads('"' + m.group(1) + '"'))
        except ValueError:
            continue
        if str(r.get("id", "")).upper() == number:
            record = r
            break
    _ddb[number] = record
    try:
        DDB_CACHE.write_text(json.dumps(_ddb, ensure_ascii=False, indent=1), encoding="utf-8")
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
    ride += buddy
    if len(main) > 60 or len(ride) > 10:
        raise SystemExit("deck is too large for a game deck record")
    nations = Counter(c.nation for c in ride + main if c.nation)
    title = (name_override or deck.get("title") or f"Decklog {deck.get('deck_id', '')}").strip()
    if len(title) > NAME_MAX:
        notes.append(f"name shortened to \"{title[:NAME_MAX]}\" (game limit {NAME_MAX}; use --name)")
    return {
        "title": title[:NAME_MAX],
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


def deck_record(d: dict) -> bytes:
    r = bytearray(REC)
    struct.pack_into("<II", r, 0x144, 0x58, 0x2A)    # an empty slot as the game writes it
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
    struct.pack_into("<4I", r, 0x1D8, 0x27, 1, 1, 1)  # sleeve / accessories: the game's defaults
    if d.get("first"):
        struct.pack_into("<I", r, FIRST_VANGUARD, d["first"].id)
    key = d.get("key") or (d["ride"][0] if d["ride"] else max(d["main"], key=lambda c: c.grade, default=None))
    struct.pack_into("<II", r, 0x1E8, key.id if key else 0, 1)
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
            raise SystemExit(f"{path} is not a deck library")
        ver, count, self.next_id, rec = struct.unpack_from("<4I", b, 4)
        if ver != 1 or rec != REC or len(b) != LIB_HDR + count * (4 + REC) + 4:
            raise SystemExit(f"{path}: unexpected layout")
        if struct.unpack_from("<I", b, len(b) - 4)[0] != fnv(b[:-4]):
            raise SystemExit(f"{path}: checksum mismatch, refusing to touch it")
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
    saves = saves or savedata.save_paths(0)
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
    import html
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
                             capture_output=True)
        text = out.stdout.decode("utf-8", "replace")
    text = text.strip()
    if not text.startswith("{"):
        raise SystemExit("No Decklog deck found. Open the deck on Decklog, click the bookmarklet, "
                         "then run this again (or pass a saved .json file).")
    deck = json.loads(text)
    if not deck.get("deck_id"):
        raise SystemExit("That JSON is not a Decklog deck.")
    if deck.get("game_title_id") not in (1, "1", None):
        raise SystemExit(f"Deck {deck.get('deck_id')} is not a Cardfight!! Vanguard deck.")
    return deck


def game_running() -> bool:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq VGDD2.exe", "/NH"], capture_output=True)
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
    named = next((i for i, r in lib.decks if deck_name(r) == d["title"]), None)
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
    p.add_argument("--name", help="deck name in the game (max 21 characters; default: the Decklog title)")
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
    if args.file == "list":
        cmd_list(args)
    else:
        cmd_import(args)


if __name__ == "__main__":
    main()
