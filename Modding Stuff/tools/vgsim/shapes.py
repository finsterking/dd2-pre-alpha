"""Retail-shape lint (2026-11-09, after Menprius BT16/027: a grade filter on select zone 0x1A0000, a field combination no
retail row uses, and the game ignored it). Every select / condition / effect / cost entry of a mod card is reduced to the
shape of the fields it uses (values dropped); a shape no card OUTSIDE the set uses (retail or the sets already played in game) is reported: run_set.py prints them after
check_refs and its run-to-run diff marks the new ones; --strict makes them fail. Our own engine numbers
(actions 560+, condition kinds 1000+, zone lows 0x64+) are listed apart and never fail. Known-good new shapes go into
data/shape_allow.json with a reason.

    python -E -X utf8 -m vgsim shapes --set BT16 TD16 | --cards-json mods/vintage_bt16/data/cards.json [--strict] [-v]
"""
import json
from pathlib import Path

from . import carddb as cdb

ALLOW = Path(__file__).resolve().parent / "data" / "shape_allow.json"


def _types(e, *names):
    return tuple(e.get(n, 0) for n in names if e.get(n, 0))


def shapes_of(ab):
    """[(kind, shape, step)] for one ability."""
    out = []
    if ab.circles:                                        # 2026-11-11 testers: Danielle BT13/009 is an AUTO from the damage zone
        out.append(("header", f"kind {ab.kind} circles {tuple(sorted(ab.circles))}", 0))   # (circle 19); no retail AUTO lives there
    for k, st in enumerate(ab.st):
        for e in st.get("selects", []):
            out.append(("select", f"zone {e.get('zone', 0):#x} filt {_types(e, 'filter', 'filter2', 'filter3')} "
                                  f"gradecmp {e.get('grade_compare', 0)} nummode {e.get('number', 0) >> 16:#x} "
                                  f"place {e.get('place', 0)} chooser {e.get('chooser', 0)} per {e.get('per', 0)}", k))
        for e in st.get("conditions", []):
            kind = e.get("kind", e.get("cond_kind", 0))
            out.append(("condition", f"kind {kind} zone {e.get('zone', 0):#x} filt {_types(e, 'filter', 'filter2', 'filter3')} "
                                     f"gradecmp {e.get('grade_compare', 0)} subject {e.get('subject', 0)} "
                                     f"countcmp {e.get('count_compare', 0)}", k))
        for e in st.get("effects", []):
            out.append(("effect", f"action {e.get('action', 0)} target {e.get('target', 0):#x} "
                                  f"tfilt {_types(e, 'target_filter', 'target_filter2')} dur {e.get('duration', 0)} "
                                  f"while {e.get('while', 0)} cond {e.get('cond_kind', 0)} replace {e.get('replace', 0)}", k))
        for e in st.get("costs", []):
            out.append(("cost", f"type {e.get('cost', 0) & 0xFFFF} zone {e.get('zone', 0):#x} "
                                f"filt {_types(e, 'filter', 'filter2', 'filter3')} place {e.get('place', 0)} "
                                f"gradecmp {e.get('grade_compare', 0)} condkind {e.get('cond_kind', 0)}", k))
    out += [("delayed", s, k) for s, k in delayed_shapes(ab)]
    return out


# cost types that take the card out of its zone (interp.COSTS); 1 CB, 2 SB, 5 reveal, 6 {REST}, 34 lock, 36 EB leave it
MOVING_COSTS = {3, 4, 7, 9, 10, 11, 12, 15, 20, 21, 26, 33, 35, 43}


def delayed_shapes(ab):
    """2026-11-12 BT13/048 Gadriel: an AUTO paid [put this unit into soul], then action 65 on THIS card in step 0, and the
    end-of-turn row never ran in game, although every field alone was retail. The combination is the shape: ability kind,
    its holder (0x21 this unit / 0x23 this card) and whether a cost of the ability moves that card (not the step: the exe
    treats every step alike; retail ACTs Magician BT07/016 / Ferret BT05/034 and the given AUTO Manticore DZ-SS02/005 match)."""
    moves_self = any((c.get("zone", 0) >> 16) in (0x21, 0x23) and (c.get("cost", 0) & 0xFFFF) in MOVING_COSTS
                     for st in ab.st for c in st.get("costs", []))
    return [(f"ability kind {ab.kind} action {e['action']} holder {e.get('target', 0) >> 16:#x} "
             f"self-moving cost {moves_self}", k)
            for k, st in enumerate(ab.st) for e in st.get("effects", [])
            if e.get("action") in (25, 65) and (e.get("target", 0) >> 16) in (0x21, 0x23)]


def ours(kind, shape):
    """Shapes built on our engine numbers: no retail row can have them."""
    try:
        if kind == "effect" and int(shape.split()[1]) >= 560:
            return True
        if kind == "condition" and int(shape.split()[1]) >= 1000:
            return True
        zone = int(shape.split("zone ")[1].split()[0], 16)
        if zone & 0xFF >= 0x64:
            return True
    except (ValueError, IndexError):
        pass
    return False


def main(args):
    db = cdb.load_db()
    cards = db["cards"].values()
    allow = json.loads(ALLOW.read_text(encoding="utf-8")) if ALLOW.exists() else {}
    codes = set()
    if args.cards_json:
        codes = {c["card_number"] for c in json.loads(Path(args.cards_json).read_text(encoding="utf-8-sig"))}
    mine = [c for c in cards if c.code in codes or c.code.split("/")[0] in (args.set or [])]
    mine_ids = {c.id for c in mine}
    retail = set()                                        # every card outside this set: retail + the sets already played
    for c in cards:
        if c.id not in mine_ids:
            for a in c.abilities:
                retail.update((k, s) for k, s, _ in shapes_of(a))
    unseen, own = {}, {}
    for c in mine:
        for a in c.abilities:
            for k, s, step in shapes_of(a):
                if (k, s) in retail:
                    continue
                bucket = own if ours(k, s) else unseen
                bucket.setdefault((k, s), []).append(f"{c.code} #{a.index} step {step}")
    allowed = {key: v for key, v in unseen.items() if f"{key[0]}: {key[1]}" in allow}
    bad = {key: v for key, v in unseen.items() if key not in allowed}
    print(f"shapes: {len(mine)} cards checked against {len(retail)} shapes of every other card: {len(bad)} unseen, "
          f"{len(allowed)} allowed, {len(own)} on our engine numbers")
    for key, where in sorted(bad.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print(f"  UNSEEN {key[0]}: {key[1]}  ({len(where)}x: {', '.join(where[:3])}{', ...' if len(where) > 3 else ''})")
    if args.verbose:
        for key, where in sorted(own.items()):
            print(f"  ours {key[0]}: {key[1]}  ({len(where)}x: {where[0]})")
        for key, where in sorted(allowed.items()):
            print(f"  allowed {key[0]}: {key[1]}  ({len(where)}x) - {allow[f'{key[0]}: {key[1]}']}")
    # exe oracle (oracle.py, 2026-11-09): a grade filter on a select whose zone low the exe's zone_low_qualifiers branch never
    # reads the grade for is ignored by the game (Menprius BT16/027 on low 0). Lows >= 0xA6 are our engine's own (handled elsewhere).
    table = Path(__file__).resolve().parent / "data" / "exe_zone_lows.json"
    if table.exists():
        reads = {int(k, 16) for k, v in json.loads(table.read_text(encoding="utf-8")).items() if v["grade"]}
        ignored = []
        for c in mine:
            for a in c.abilities:
                for k, st in enumerate(a.st):
                    for e in st.get("selects", []):
                        low = e.get("zone", 0) & 0xFF
                        if e.get("grade_compare", 0) and low < 0xA6 and low not in reads:
                            ignored.append(f"{c.code} #{a.index} step {k} (zone {e.get('zone', 0):#x})")
        print(f"exe check: {len(ignored)} grade filters on zone lows whose exe branch never reads the grade")
        for line in ignored:
            print(f"  EXE grade ignored? {line}")
    return 1 if bad and args.strict else 0
