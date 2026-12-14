"""Add cards to the generic CPU AI's card table (lua/fight_ai/fight_ai_var_0099.bla, see notes/ai/cpu_ai_research_20261030.md).

The AI scores each card from DeckCardTbl and never plays a card that is not in it. Only 0099 is free: new file names fail the
game's exists check (0x1403a6fa0), which does not see the loader's overrides, while a replaced file loads through ResourceGet.
The retail bytecode is kept and only TableSetInit is rebuilt: the original D-SD01 rows stay, new rows go after them.
Values follow the retail vintage tables (fight_ai_var_1810, _0110).

python -E make_ai_table.py DECK [DECK ...]     (names from sets/bt12/_data/make_top_decks.py)
"""
import json
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
TOOLS = HERE.parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "re"), str(TOOLS / "donor_modtool"), str(HERE.parents[1] / "sets" / "bt12" / "_data")]
import luadump  # noqa: E402
import make_top_decks  # noqa: E402
import add_cpu_chrono  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

LOGICAL = "lua/fight_ai/fight_ai_var_0099.bla"
OUT = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / LOGICAL
MODS = ("customs", "dzbt09", "dzbt10", "dzbt11", "dzbt12", "collabs", "dzlbt02", "pr", "vintage_bt10", "vintage_td10_td11", "vintage_bt11", "vintage_bt12", "vintage_eb07_eb08_td12", "vintage_bt13", "vintage_bt14", "vintage_eb06_eb09", "vintage_bt15", "vintage_fc02", "vintage_bt16", "vintage_eb10", "vintage_eb11", "vintage_eb12", "vintage_bt17", "vintage_g_td01_td02", "vintage_g_bt01", "vintage_g_td03", "vintage_g_td04", "vintage_g_td05", "vintage_g_eb01", "vintage_g_bt02", "vintage_mt01")
KEYS = ("id", "no", "grade", "prio", "guardPrio", "Skl0_prio", "Skl1_prio", "Skl2_prio", "Commonflag", "name")
OP_LOADK, OP_SETTABLE, OP_NEWTABLE, OP_SETLIST = 1, 10, 11, 43


def abc(op, a, b, c):
    return op | a << 6 | c << 14 | b << 23


def fb(n):
    """Lua's 'floating byte' table size hint."""
    e = 0
    while n >= 16:
        n = (n + 1) >> 1
        e += 1
    return n if e == 0 and n < 8 else ((e + 1) << 3) | (n - 8)


def cards_of(decks):
    known = {}
    for mod in MODS:
        for card in json.loads((GAME / "Modding Stuff" / "source" / "mods" / mod / "data" / "cards.json").read_text(encoding="utf-8-sig")):
            known[card["card_number"]] = card
    rows, seen = [], set()
    for deck in decks:
        if deck == "chrono_standard":      # retail cards: add_cpu_chrono.py's list, read from the game's card table
            rows += retail_cards([c for _, c in add_cpu_chrono.DECK])
            continue
        if deck in ("misaki_anime", "matt_greedon", "kai_reverse_chaos", "kai_reverse_vermillion", "harvey_alestiel", "harvey_dungaree", "tristen_silhouette", "hao_shojodoji", "td14", "misaki_tsukuyomi", "misaki_minerva", "misaki_yggdrasil") or deck not in make_top_decks.TOP:   # decks/top_<deck>.txt files (add_cpu_anime too); add_cpu_misaki / _matt / _kai_reverse / _harvey lists
            ids = deck_card_ids()
            for code, _ in deck_file(deck):
                if code not in seen:
                    seen.add(code)
                    rows += [known[code]] if code in known else retail_cards([ids[code]])
            continue
        for token in make_top_decks.TOP[deck][3].split():
            code = token.split(":")[0].replace("_", "/")
            if code not in seen:
                seen.add(code)
                rows.append(known[code])
    return rows


def deck_file(name):
    """[(code, count)] from decks/top_<name>.txt."""
    out = []
    path = HERE.parents[1] / "decks" / f"top_{name}.txt"
    if name == "matt_greedon":         # a standard deck: not in decks/, which "Vintage Decks.cmd" adds to the library. Holds the ride deck too (count 0)
        path = HERE.parents[1] / "sets" / "fighters" / "matt" / "deck.txt"
    if name == "harvey_alestiel":      # standard too (add_cpu_harvey.py), ride deck as count 0
        path = HERE.parents[1] / "sets" / "fighters" / "harvey" / "deck_alestiel.txt"
    if name == "tristen_silhouette":   # standard (add_cpu_tristen.py), ride deck as count 0
        path = HERE.parents[1] / "sets" / "fighters" / "tristen" / "deck_silhouette.txt"
    if name == "hao_shojodoji":        # standard (add_cpu_hao.py), ride deck as count 0
        path = HERE.parents[1] / "sets" / "fighters" / "hao" / "deck_shojodoji.txt"
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("#")[0].split()
        if len(parts) == 2 and parts[0].isdigit():
            out.append((parts[1], int(parts[0])))
    return out


def deck_card_ids():
    """Card code to id: the game's card table, then the vintage mods."""
    arc = modtool.Archive(modtool.APP_DIR)
    ids = {}
    for r in tbb.Tbb(arc.read(arc.by_path(modtool.MASTER_PATH))).sections[0].rows:
        ids.setdefault(r[4:24].split(b"\0")[0].decode(), struct.unpack_from("<I", r, 0)[0])
    for mod in MODS:
        for card in json.loads((GAME / "Modding Stuff" / "source" / "mods" / mod / "data" / "cards.json").read_text(encoding="utf-8-sig")):
            ids[card["card_number"]] = card["card_id"]
    return ids


def retail_cards(ids):
    arc = modtool.Archive(modtool.APP_DIR)
    table = {struct.unpack_from("<I", r, 0)[0]: r for r in tbb.Tbb(arc.read(arc.by_path(modtool.MASTER_PATH))).sections[0].rows}
    out = []
    for i in ids:
        r = table[i]
        out.append({"card_id": i, "card_number": r[4:24].split(b"\0")[0].decode(), "grade": r[0x3D],
                    "shield": struct.unpack_from("<I", r, 0x4C)[0], "trigger_power": struct.unpack_from("<I", r, 0x44)[0]})
    return out


def rows_for(cards):
    """prio / guardPrio as retail vintage tables: G3 31+, G2 21+, G1 11+, perfect guards 29 with guard 0, triggers guard 50+.
    Second value: the card's ComPrioList row (Ride, NCall, PayCostRideDeck, RemovePrison, Heal, CBCost, SBCost, HandCost), also
    as fight_ai_var_1810 / _0110: higher ride and call for higher grades, perfect guards are never called or discarded."""
    next_prio = {3: 33, 2: 25, 1: 13, 0: 1}
    out = []
    for card in cards:
        grade, shield, trigger = card["grade"], card["shield"], card["trigger_power"]
        if grade > 3:                       # G units: the generic AI cannot Stride, they only need their row
            prio, guard = 1, 0
            ride, call, hand = 0, 0, 0
        elif grade == 1 and shield == 0:
            prio, guard = 29, 0
            ride, call, hand = 11, 0, 0
        elif grade == 0:
            prio, guard = 1, 53 if trigger else 29
            ride, call, hand = 0, 0, 3 if trigger else 1
        else:
            next_prio[grade] -= 1
            prio = next_prio[grade]
            guard = {3: 1, 2: 22, 1: 12}[grade]
            ride = prio if grade > 1 else prio + 1
            # G3: NCall 0 = never called (SortPrioCardList "Prio Zero"); calling them won 46 -> 52-55 % in vgsim
            # (notes/ai/card_tags_analyser_20261113.md), as the retail vintage tables call theirs
            call = prio - 1 if grade == 2 else prio if grade == 1 else prio - 10
            hand = {3: 11, 2: 23, 1: 13}[grade]
        row = (card["card_id"], card["card_number"], grade, prio, guard, 1, 1, 1, 0, f"Card{card['card_id']}")
        out.append((row, (ride, call, 0, 0, 1, 1, 1, hand)))
    return out


def constant(value):
    if isinstance(value, str):
        raw = value.encode()
        return b"\x04" + bytes([len(raw) + 1]) + raw
    return b"\x13" + struct.pack("<q", value)


def per_card_rows(main, added):
    """ComPrioList and UniquePrioList are indexed by the card's row in DeckCardTbl: a card without a row is a Lua error
    (fight_ai_0099.lua:609) and the CPU passes every turn. Adds a row to both at the end of the main chunk."""
    code, k = list(main["code"]), list(main["k"])
    new_k = []

    def const(value):
        for i, have in enumerate(k):
            if have == value and type(have) is type(value):
                return i
        k.append(value)
        new_k.append(value)
        return len(k) - 1

    # 2026-11-06: each added row is built in register 1 and stored with SETTABLE list[index] after the retail SETLIST,
    # so any number of rows fits (one register per row ran out at about 250 rows: Lua frames end at register 254).
    # `added` holds (ComPrioList row, UniquePrioList value); the retail Very Hard tables use other unique values than 0.
    max_reg = 0
    # 2026-11-06: a UniquePrioList row can hold several values (Yuki's AI 0100: 4, read by name through eUniquePrioName); a
    # one-value row there made her call rule compare nil and the CPU stopped calling: the caller passes the whole row
    for name, values_of in (("UniquePrioList", lambda row: tuple(row[1]) if isinstance(row[1], (list, tuple)) else (row[1],)),
                            ("ComPrioList", lambda row: row[0])):
        at = next(i for i, ins in enumerate(code) if ins & 0x3F == 8 and k[(ins >> 23) & 0xFF] == name and (ins >> 23) & 0x100)
        setlist = code[at - 1]
        if setlist & 0x3F != OP_SETLIST or (setlist >> 6) & 0xFF or not (setlist >> 23) & 0x1FF:
            raise SystemExit(f"{name} is not the expected layout")
        old = ((setlist >> 14) & 0x1FF) * 50 - 50 + ((setlist >> 23) & 0x1FF)     # (batch - 1) * 50 + count
        rows = []
        for n, prio in enumerate(added):
            reg = 1                                  # free after the retail SETLIST (it read registers 1..old)
            values = values_of(prio)
            idx_reg = reg + 1 + len(values)
            rows.append(abc(OP_NEWTABLE, reg, fb(len(values)), 0))
            for offset, value in enumerate(values):
                rows.append((reg + 1 + offset) << 6 | const(value) << 14 | OP_LOADK)
            rows.append(abc(OP_SETLIST, reg, len(values), 1))
            ki = const(old + n + 1)
            if ki <= 255:
                rows.append(abc(OP_SETTABLE, 0, ki | 0x100, reg))
            else:
                rows.append(idx_reg << 6 | ki << 14 | OP_LOADK)
                rows.append(abc(OP_SETTABLE, 0, idx_reg, reg))
            max_reg = max(max_reg, idx_reg + 1)
        code[at:at] = rows                           # after the retail SETLIST, before the list is stored in _ENV
    return code, new_k, len(k), max_reg


def build(data, added_rows):
    """added_rows: (DeckCardTbl row, ComPrioList row[, UniquePrioList value]) per added card; works on any retail
    fight_ai_var_NNNN.bla (2026-11-06: the row count comes from the list's SETLIST, not from 11 instructions a row,
    since some retail rows lack a key or load constants past 255)."""
    added = [r[0] for r in added_rows]
    main = luadump.load_bytes(data)
    index = next(i for i, ins in enumerate(main["code"]) if ins & 0x3F == 8 and main["k"][(ins >> 23) & 0xFF] == "TableSetInit")
    p = main["protos"][(main["code"][index - 1] >> 14) & 0x3FFFF]
    code = p["code"]
    lists = [i for i, ins in enumerate(code) if ins & 0x3F == OP_SETLIST and not (ins >> 6) & 0xFF]
    if code[0] & 0x3F != OP_NEWTABLE or not lists or not (code[lists[-1]] >> 23) & 0x1FF:
        raise SystemExit("TableSetInit is not the expected layout")
    setlist = lists[-1]
    old = ((code[setlist] >> 14) & 0x1FF) * 50 - 50 + ((code[setlist] >> 23) & 0x1FF)
    k = list(p["k"])
    new_k = []

    def index_of(value):
        for i, have in enumerate(k):
            if have == value and type(have) is type(value):
                return i
        k.append(value)
        new_k.append(value)
        return len(k) - 1

    total = old + len(added)
    # 2026-11-06: the retail rows keep their SETLIST; each added row is then built in register 1 and stored with
    # SETTABLE DeckCardTbl[index], so the frame stays small whatever the number of rows (one register per row stopped
    # at about 250 rows)
    row_reg, tmp, idx_reg = 1, 2, 3

    def operand(value, out, reg=tmp):
        """RK operand; constants past 255 (Reverse Kai's decks, 2026-11-03) go through LOADK into a free register."""
        i = index_of(value)
        if i <= 255:
            return i | 0x100
        out.append(reg << 6 | i << 14 | OP_LOADK)
        return reg

    body = [abc(OP_NEWTABLE, 0, fb(total), 0)] + list(code[1:setlist + 1])      # retail rows and their SETLIST
    for n, row in enumerate(added):
        body.append(abc(OP_NEWTABLE, row_reg, 0, fb(len(KEYS))))
        for key, value in zip(KEYS, row):
            key_rk = operand(key, body)
            if key_rk == tmp:
                raise SystemExit("a row key is past constant 255")
            body.append(abc(OP_SETTABLE, row_reg, key_rk, operand(value, body)))
        body.append(abc(OP_SETTABLE, 0, operand(old + n + 1, body, idx_reg), row_reg))
    body += list(code[setlist + 1:])
    first_line = struct.unpack_from("<i", data, p["lines_at"] + 4)[0]
    lines = struct.pack("<i", len(body)) + struct.pack("<i", first_line) * len(body)
    main_code, main_new_k, main_k_count, main_max = per_card_rows(main, [(r[1], r[2] if len(r) > 2 else 0) for r in added_rows])
    blob = bytearray(data)
    main_first_line = struct.unpack_from("<i", data, main["lines_at"] + 4)[0] if struct.unpack_from("<i", data, main["lines_at"])[0] else 0
    blob[main["lines_at"]:main["lines_end"]] = struct.pack("<i", len(main_code)) + struct.pack("<i", main_first_line) * len(main_code)
    blob[p["lines_at"]:p["lines_end"]] = lines
    k_raw = data[p["k_at"] + 4:p["k_end"]] + b"".join(constant(v) for v in new_k)
    blob[p["k_at"]:p["k_end"]] = struct.pack("<i", len(k)) + k_raw
    blob[p["code_at"]:p["k_at"]] = struct.pack("<i", len(body)) + struct.pack(f"<{len(body)}I", *body)
    blob[p["stack_at"]] = max(blob[p["stack_at"]], old + 3, idx_reg + 1)
    main_k_raw = data[main["k_at"] + 4:main["k_end"]] + b"".join(constant(v) for v in main_new_k)
    blob[main["k_at"]:main["k_end"]] = struct.pack("<i", main_k_count) + main_k_raw
    blob[main["code_at"]:main["k_at"]] = struct.pack("<i", len(main_code)) + struct.pack(f"<{len(main_code)}I", *main_code)
    blob[main["stack_at"]] = max(blob[main["stack_at"]], main_max + 1)
    return bytes(blob)


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="ai_table_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    retail = arc.read(arc.by_path(LOGICAL))
    # each deck counts its grades down from the top again: one count over all decks went to 0 and below with Reverse Kai's two
    # decks (2026-11-03), which leaves cards uncalled. Priorities only compare cards of one deck; a card in two decks keeps its first row.
    rows, seen = [], set()
    for deck in sys.argv[1:]:
        for row, prio in rows_for(cards_of([deck])):
            if row[0] not in seen:
                seen.add(row[0])
                rows.append((row, prio))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(build(retail, rows))
    for row, prio in rows:
        print(row[1], "grade", row[2], "prio", row[3], "guard", row[4], "ride", prio[0], "call", prio[1], "hand", prio[7])
    print(f"{OUT.name}: {len(rows)} cards added after the retail rows")


if __name__ == "__main__":
    main()
