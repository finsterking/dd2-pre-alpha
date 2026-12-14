"""Rows the exe can never run, read from the exe's own readers (2026-12-07, after the G-BT13/073 High Flame and G-EB03/019
Gaoield bugs: both rows looked right to vgsim and to the text, and both were dead in game).

1. status-no-card: an effect that becomes a status (action -> status table 0x140802920, data/exe_actions.json) and keeps a
   card filter in its replace pair, while the exe never reads that status kind WITH a card. Swept from the exe (derive()):
   348 calls of the status check 0x140112a30(list, kind, card, filtered) - 320 pass card NULL (a NULL card builds an empty
   filter context 0x140119920, so record_filter_pairs 0x1400b1e20 fails every pair type but 0 = 0x1400b1fea "true") - plus
   the amount sum 0x1401128a0(list, kind, flag), which has no card at all. Kinds read with a card: CARD_AWARE (11 direct
   sites + the 7-entry table at 0x14074f760 that 0x1401311a0 walks with the card). An engine piece may pass the card for a
   kind (PIECE_CARD: its self-test line in the shipped engine decides). Mod statuses (> 236) belong to their engine piece.
2. circle-never: a header circle the card can never be in. A G unit lives in the G zone (22 face down while a G guard is
   asked, 23 face up, 24 face down), on the VC (1) and, as a G guardian, on the GC (3) and then the drop (9: retired, before
   the BT01/073#0-shape row returns it): any other circle (hand 6, RC 2 ...) never opens (circle_check 0x140312ca0 compares
   the card's place; Gaoield's CONT sat on 6 = hand). Circles 22 / 24 are face down in the G zone: a non-G card only gets
   there face up (action 946), so 22 / 24 never open for it. Rows another row of the card gives (actions 18 / 25 / 65 / 88 /
   363, amount = the row) run on the receiving card and are skipped.
3. status-wrong-holder: a player status (engine.PLAYER_STATUS_ACTIONS: the exe reads it from the player card, target
   0x260001 / 0x26000e) put on a unit or another card instead: nothing reads it there (G-BT10/083 Teruka #3: action 147 =
   status 70 CannotGCallTriggerUnit on "this unit" where its text gives Resist = action 14).

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
    python -X utf8 capped.py -- python -E -X utf8 -m vgsim.row_reach            # our cards' findings
    python -X utf8 capped.py -- python -E -X utf8 -m vgsim.row_reach --derive   # re-sweep the exe (needs tools/re + capstone)
"""
from __future__ import annotations

import json
import re
import sys

from . import carddb as cdb
from . import game_features as gf

# status kinds the exe reads WITH a card (derive(): 0x140112a30 call sites whose r8 is a card, + 0x1401311a0's kind table)
CARD_AWARE = frozenset({44, 51, 56, 74, 76, 83, 90, 102, 105, 108, 112, 115, 127, 152, 153, 184, 226})
# kinds some reader takes WITHOUT testing the pair (derive(): the amount sum 0x1401128a0, which tests it for kind 6 only, or a
# 0x140112a30 call with filtered = 0 / not a constant): there the pair is ignored, not dead (retail calibration: power-per-X
# actions 55 / 56 / 82 / 98 / 209 ... keep a counting pair on status 1)
PAIR_IGNORED = frozenset({1, 2, 3, 4, 5, 9, 12, 19, 20, 22, 25, 34, 36, 37, 40, 43, 57, 59, 60, 61, 72, 77, 81, 85, 92, 104, 107,
                          116, 117, 120, 122, 128, 131, 141, 143, 146, 151, 159, 161, 174, 177, 179, 183, 188, 189, 195, 209,
                          215, 218, 224, 236})
RETAIL_LAST_STATUS = 236                  # exe status kinds 1..236; above = mod engine statuses (the piece reads its own pair)
# kinds SEEN only as filtered asks with card NULL (derive()["null_filtered"]: every 0x140112a30 call of the kind has r8 = 0
# and r9b = 1, no card-aware / summed / unfiltered reader; + 227 from 0x1401124b0's one caller 0x14033ba58). Kinds with no
# such evidence are not judged. Residual risk: a reader that walks the list itself without the pair test would make a kind
# "ignored" instead (the 13 other callers of the pair test 0x1400b1e10 were checked: only 0x1401124b0 / 0x1401128a0 walk
# status lists, stride 0x2b8)
NULL_FILTERED = frozenset({7, 8, 10, 13, 14, 16, 17, 18, 21, 23, 24, 26, 27, 28, 29, 30, 31, 32, 33, 38, 39, 41, 42, 45, 46, 48,
                           49, 50, 52, 53, 54, 55, 58, 62, 65, 66, 67, 68, 69, 70, 71, 73, 75, 78, 79, 80, 82, 86, 87, 88, 89, 91,
                           93, 94, 95, 96, 98, 100, 101, 103, 106, 109, 110, 111, 113, 114, 118, 121, 123, 125, 126, 129, 132,
                           134, 135, 136, 137, 138, 139, 140, 144, 145, 147, 148, 149, 150, 156, 158, 162, 164, 165, 167, 168,
                           169, 170, 172, 173, 175, 176, 178, 180, 182, 185, 186, 187, 190, 191, 192, 193, 196, 197, 198, 199,
                           201, 206, 207, 208, 210, 211, 212, 216, 219, 220, 221, 225, 227, 228, 229, 230, 231, 232, 233, 234, 235})
PIECE_CARD = {168: gf.FS_CARD_MARK}       # gc1.c install_gc1_free_stride: status 168 asked with the striding G unit
EMPTY_PASS = {0}                          # pair types true on an empty filter context (0x1400b1fea); 3 / 15 = negative
#                                           ("not named", "without part"): not proven either way, reported as "maybe"
# player statuses the exe also reads from a card (retail calibration 2026-12-07: D-PR/676 & 15 more put 157 NextDecreasePayCB on
# the chosen cards, vgsim cb_minus reads it from the holder; PR/0092 puts 292 CannotNormalRide on itself in hand)
CARD_READ_TOO = frozenset({157, 292})
G_CIRCLES = {1, 3, 9, 22, 23, 24}
GIVE_ACTIONS = (18, 25, 65, 88, 363)
FACE_DOWN_GZ = {22, 24}
THEIRS = ("D-", "DZ-", "V-")


def status_of_action():
    """{action: retail status kind} from data/exe_actions.json (the exe's action -> status table)"""
    d = json.loads((cdb.HERE / "data" / "exe_actions.json").read_text(encoding="utf-8"))
    return {int(a): int(m[1]) for a, v in d.items() if (m := re.search(r"\bstatus (\d+)", v))}


def _piece_has(mark):
    """the engine vgsim models has that piece: the shipped add-on source (text_row_gate's rule) or, without one, gf.engine_piece"""
    from . import engine_numbers as en
    src = en.shipped_src()
    f = src / "gc1.c" if src is not None else None
    if f is not None and f.is_file():
        return mark.decode() in f.read_text(encoding="utf-8", errors="replace")
    return gf.engine_piece(mark)


def card_findings(card, statuses=None, piece=_piece_has):
    """[(ability index, clause, message)]"""
    statuses = statuses if statuses is not None else status_of_action()
    from .engine import PLAYER_STATUS_ACTIONS
    out = []
    is_g = getattr(card, "type", cdb.T_UNIT) == cdb.T_G
    given = {e.get("amount") for b in card.abilities for st in b.st for e in st["effects"] if e.get("action") in GIVE_ACTIONS}
    for a in card.abilities:
        for st in a.st:
            for e in st["effects"]:
                if (e.get("action") in PLAYER_STATUS_ACTIONS and e.get("action") not in CARD_READ_TOO
                        and e.get("target", 0) >> 16 not in (0, 0x26)):
                    out.append((a.index, "status-wrong-holder", f"action {e['action']} ({PLAYER_STATUS_ACTIONS[e['action']]}) is a "
                                                                f"player status, here on target {hex(e.get('target', 0))}: "
                                                                "nothing reads it from that card"))
                k = statuses.get(e.get("action", 0))
                rep = e.get("replace", 0) & 0xFFFF
                if not k or not rep or rep in EMPTY_PASS or k not in NULL_FILTERED:   # positive evidence only
                    continue
                if k in PIECE_CARD and piece(PIECE_CARD[k]):
                    continue
                maybe = " (negative pair: may pass on the empty context)" if rep in (3, 15) else ""
                out.append((a.index, "status-no-card", f"action {e['action']} -> status {k} with filter {rep} / "
                                                       f"{e.get('replace_value', 0)}: the exe reads status {k} with no card, "
                                                       f"so the filter never matches{maybe}"))
        circles = getattr(a, "circles", ())
        if a.kind in (1, 2, 3) and circles and a.index not in given:
            bad = [c for c in circles if (c not in G_CIRCLES if is_g else c in FACE_DOWN_GZ)]
            if bad and len(bad) == len(circles):
                out.append((a.index, "circle-never", f"{'G unit' if is_g else 'non-G card'} row on circle(s) {bad}: "
                                                     "the card is never there, the row never works"))
    return sorted(set(out))


def findings(db, ours_only=True):
    statuses = status_of_action()
    out = []
    for c in db["cards"].values():
        if ours_only and c.code.startswith(THEIRS):
            continue
        for i, cl, msg in card_findings(c, statuses):
            out.append({"key": f"{cl} {c.code} #{i}", "clause": cl, "code": c.code, "name": c.name, "ability": i, "message": msg})
    return sorted(out, key=lambda f: f["key"])


def derive():
    """re-sweep the exe: {"null": kinds asked only with card NULL, "card": kinds asked with a card} (tools/re/vgdis.py)"""
    sys.path.insert(0, str(cdb.WORK / "tools" / "re"))
    import vgdis                                          # noqa: E402 (read-only disassembler, needs capstone)
    d = vgdis.data

    def regs_before(call):                               # (edx, r8, r9b) before the call
        for start in range(call - 64, call):
            ins = list(vgdis.md.disasm(d[vgdis.off(start):vgdis.off(start) + (call - start) + 5], start))
            run = [i for i in ins if i.address <= call]
            if run and run[-1].address == call and all(run[k].address + run[k].size == run[k + 1].address
                                                       for k in range(len(run) - 1)):
                edx = r8 = r9 = None
                for i in run[:-1]:
                    dst, _, src = i.op_str.partition(", ")
                    if i.mnemonic == "call":
                        edx = r8 = r9 = None
                    elif dst in ("edx", "rdx") and i.mnemonic == "mov":
                        edx = src
                    elif dst in ("r8", "r8d"):
                        r8 = "NULL" if (i.mnemonic == "xor" and src == dst) or src == "0" else src
                    elif dst in ("r9b", "r9d", "r9"):
                        r9 = 0 if (i.mnemonic == "xor" and src == dst) or src == "0" else 1 if src == "1" else None
                return edx, r8, r9
        return None, None, None

    null, card, unfiltered, summed = set(), set(), set(), set()
    for c in vgdis.callers(0x140112a30):
        edx, r8, r9 = regs_before(c)
        if edx and re.fullmatch(r"0x[0-9a-f]+|\d+", edx):
            k = int(edx, 0)
            (null if r8 == "NULL" else card).add(k)
            if r9 != 1:                                   # filtered = 0 (or not known): the pair is not tested there
                unfiltered.add(k)
    for c in vgdis.callers(0x1401128a0):                  # amount sum (list, kind, flag): no card; tests a pair for kind 6 only
        edx, _r8, _r9 = regs_before(c)
        if edx and re.fullmatch(r"0x[0-9a-f]+|\d+", edx):
            summed.add(int(edx, 0))
    table = vgdis.off(0x14074f760)                        # 0x1401311a0's 7 entries (kind, pad, handler, handler), with the card
    import struct
    card |= {struct.unpack_from("<i", d, table + 24 * i)[0] for i in range(7)} - {0}
    ignored = ((summed - {6}) | unfiltered) - card
    # 0x1401124b0 (pair test on a status list) has one caller: 0x14033ba58 asks kind 0xE3 with card NULL, filtered
    return {"null": sorted(null - card), "card": sorted(card), "ignored": sorted(ignored),
            "null_filtered": sorted((null - card - ignored) | {227})}


def main(argv):
    if "--derive" in argv:
        r = derive()
        print("card-aware:", r["card"])
        print("matches CARD_AWARE:", set(r["card"]) == set(CARD_AWARE))
        print("pair ignored by a reader (sum / unfiltered ask):", r["ignored"])
        print("matches PAIR_IGNORED:", set(r["ignored"]) == set(PAIR_IGNORED))
        print("matches NULL_FILTERED:", set(r["null_filtered"]) == set(NULL_FILTERED))
        return 0
    found = findings(cdb.load_db())
    for f in found:
        print(f"{f['clause']:15} {f['code']:12} #{f['ability']} {f['name'][:40]} | {f['message']}")
    by = {}
    for f in found:
        by[f["clause"]] = by.get(f["clause"], 0) + 1
    print("findings:", len(found), by)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
