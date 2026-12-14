"""Coverage of the game's ability codes by vgsim's interpreter, for the milestone decks.

For every ability row of every card in the decks (main deck, first vanguard, ride deck, and the tokens / markers
their rows create) it lists each code: ability kinds, keywords, trigger events, condition kinds, cost types,
effect actions, selector zones (high / low half), filters, select modes and durations, with the cards that use
them and what vgsim does:
  yes             implemented; the meaning is read off the exe / the memories / several rows
  yes (inferred)  implemented from one card's text only: check in game
  no              not implemented (the reason is in the notes)
"""
from __future__ import annotations

import collections

from . import carddb as cdb
from . import interp as ip

DECKS = [(cdb.VINTAGE, 290), (cdb.VINTAGE, 291), (cdb.STANDARD, 432), (cdb.STANDARD, 34)]
EXTRA_CARDS = (2889, 2890, 4401)        # Momokke / Plant tokens, Dragontree marker (created by the decks' rows)
KIND = {0: ("hidden row (given / delayed)", "known"), 1: ("CONT", "known"), 2: ("AUTO", "known"), 3: ("ACT", "known"),
        4: ("order", "known"), 5: ("trigger text (over trigger)", "known")}
LABEL = "open: the keyword gate switch 0x140319200 returns true (the row's own conditions do the rest)"
GB = "Generation Break {}: face-up G units in the G zone (+ 1 for a G unit vanguard) >= {} (0x140169670)"
KEYWORD = {1: ("Sentinel (deck-building marker)", "known"),
           3: ("Right Deity Arms (a marker row; Game.arm drops the Arms with the same keyword)", "known"),
           4: ("Left Deity Arms (a marker row; Game.arm)", "known"),
           2: ("overDress {i:23}: the row's selects = the units it may stack on (Game.dress_moves); gate: never", "exe"),
           12: ("XoverDress {i:29}: one unit per select, all stacked (Game.dress_moves); gate: never", "exe"),
           33: ("gate: never (a definition row)", "exe"),
           5: ("gate: all face-up cards in your bind zone have odd grades (0x14016a2a0)", "exe"),
           6: ("gate: all face-up cards in your bind zone have even grades (0x140168f60)", "exe"),
           7: (LABEL, "exe"), 8: ("Powerful (" + LABEL + ")", "exe"),
           9: ("Friend (" + LABEL + "; filter 8 reads it)", "exe"), 11: (LABEL, "exe"), 13: (LABEL, "exe"),
           14: (LABEL, "exe"), 15: (GB.format(1, 1), "exe"), 16: (GB.format(2, 2), "exe"), 31: (GB.format(3, 3), "exe"),
           29: (GB.format("N", "active value"), "exe"), 18: (LABEL, "exe"),
           20: ("{i:34}: once per fight (fighter +0x9a2c < 1)", "exe"), 32: ("once per fight (fighter +0x9a30 < 1)", "exe"),
           22: ("Ritual N: grade 1 cards in your drop >= N (0x14016a1d0)", "exe"),
           23: ("Generation Break value + Ritual extra (active kind 2)", "exe"),
           19: (LABEL, "exe"), 24: (LABEL, "exe"), 30: (LABEL, "exe"),
           21: (LABEL, "exe"), 25: ("Overcharge (" + LABEL + ")", "exe"), 27: ("{i:40} (" + LABEL + ")", "exe"),
           28: (LABEL, "exe"), 34: ("{i:43} (" + LABEL + ")", "exe"), 40: (LABEL, "exe"), 41: (LABEL, "exe"),
           10: ("{i:27}-X gate: your vanguard is a {i:27} with X in its name", "known"),
           17: ("Regalis Piece: once per fight", "known"), 26: ("Limit Break N gate", "known"),
           46: ("Harmony marker: the card has Harmony (" + LABEL + "; G-CB01, 2026-11-14)", "known"),
           47: ("in harmony: the marker row the Harmony AUTO grants until end of turn (filter 8 reads it; " + LABEL + ")",
                "known"),
           60: ("Time Leap (Super mod keyword; " + LABEL + ")", "known"), 61: ("Oracle (Super mod keyword; " + LABEL + ")", "known"),
           50: ("Wave marker (Super mod keyword; " + LABEL + ")", "known"),
           51: ("Rush marker row (filter 8 = 51 reads it; " + LABEL + "; G-BT06 Nova Grappler)", "known"),
           62: ("Engorge (Super mod keyword; " + LABEL + ")", "known"), 63: ("Charge (Super mod keyword; " + LABEL + ")", "known"),
           65: ("Afterimage (Super mod keyword; " + LABEL + ")", "known"),
           66: ("Success (Super mod keyword; " + LABEL + "; G-TCB02)", "known"),
           203: ("successful marker row (Success, granted until end of turn; " + LABEL + "; G-TCB02)", "known"),
           52: ("Bloom (Super mod keyword; " + LABEL + "; G-BT08)", "known"),
           69: ("Revelation (Super mod keyword; " + LABEL + "; G-BT08)", "known"),
           53: ("Blaze (Super mod keyword; " + LABEL + "; G-BT07, 2026-11-19)", "known"),
           54: ("blazing marker row (Super mod hidden row the Blaze AUTO grants; " + LABEL + ")", "known"),
           55: ("Darkness (Super mod keyword; the gate is the row's condition 1000; " + LABEL + ")", "known"),
           56: ("Rescue (Super mod keyword; kept by import_super KEEP_KEYWORDS; " + LABEL + ")", "known"),
           57: ("Brave (Super mod keyword; the hand-size gate is the row's condition; " + LABEL + "; G-FC03)", "known"),
           58: ("Burst (Super mod keyword; " + LABEL + ")", "known"),
           67: ("Dark Device (Super mod keyword; " + LABEL + "; G-TCB02)", "known"),
           68: ("Shadowstitch (Super mod keyword; " + LABEL + "; G-TCB02)", "known"),
           64: ("Thunderstrike (Super mod keyword; the gate is the row's bind-count condition; " + LABEL + "; G-FC03)", "known"),
           59: ("Unite marker (Super mod keyword; filter 8 = 59 'a unit with the unite ability'; " + LABEL + ")", "known"),
           201: ("engorged marker row (import_super STATES: granted by action 88 until end of turn; " + LABEL + ")", "known"),
           202: ("charging marker row (import_super STATES: the end-of-battle deck-bottom rule; " + LABEL + ")", "known")}
KIND[8] = ("stride skill (Stride Step): its cost row is paid, then the G unit strides (Game.stride)", "exe")
for _kw in (70, 146, 147, 148, 149, 204, 205):            # 2026-12-07: header keywords above 34 the engine opens as keyword 0
    KEYWORD.setdefault(_kw, ("open as keyword 0 (his ms3_kw_active, KW_OPEN 50-99 / 146-255; Engine._gates_ok kw_gate_open)",
                             "known"))
TABLES = {"kind": KIND, "keyword": KEYWORD, "event": None, "condition": ip.CONDITIONS, "cost": ip.COSTS,
          "action": ip.ACTIONS, "zone high": ip.ZONE_HI, "zone low": ip.ZONE_LO, "filter": ip.FILTERS,
          "select mode": ip.MODES, "duration": ip.DURATIONS}
TITLES = {"kind": "Ability kinds (header +0x08)", "keyword": "Keywords (header +0x18)",
          "event": "Trigger events (triggers[].event, low half)", "condition": "Condition kinds",
          "cost": "Cost types (cost low half)", "action": "Effect actions",
          "zone high": "Selector zones, high half (what is searched)", "zone low": "Selector zones, low half (qualifier)",
          "filter": "Filter types (low half; high half 2 = OR with the next pair)",
          "select mode": "Select number modes (low half)", "duration": "Effect durations"}


def _status(table, code):
    if table is None:
        if code not in ip.EVENTS:
            return "?", "no"
        return ip.EVENTS[code], "yes (inferred)" if code in ip.INFERRED_EVENTS else "yes"
    if code in table:
        meaning, how = table[code]
        return meaning, "yes" if how in ("known", "exe") else "yes (inferred)"
    return "?", "no"


def recipe_decks(db, which="milestone"):
    """The decks a coverage report covers: the milestone four, or every CPU recipe of both regulations."""
    if which == "milestone":
        return [cdb.load_deck(rid, reg, db) for reg, rid in DECKS]
    return [cdb.load_deck(rid, reg, db) for reg in sorted(db["recipes"]) for rid in sorted(db["recipes"][reg])]


def collect(db, decks=None, extra_ids=()):
    cards = db["cards"]
    uses = {k: collections.defaultdict(list) for k in TABLES}
    seen, hard, ids = set(), [], []
    decks = decks if decks is not None else recipe_decks(db)
    for d in decks:
        ids += d.main + [d.starter] + d.ride
    for cid in list(dict.fromkeys(ids)) + list(EXTRA_CARDS) + list(extra_ids):
        if cid in seen or cid not in cards:
            continue
        seen.add(cid)
        c = cards[cid]
        visible = [a for a in c.abilities if a.kind != 0]
        paras = sum(1 for k in c.para_kinds if k)
        if paras > len(visible) and c.type not in (3, 28):
            hard.append((c, paras, len(visible)))
        for a in c.abilities:
            ref = f"{c.code}#{a.index}"
            uses["kind"][a.kind].append(ref)
            if a.keyword:
                uses["keyword"][a.keyword].append(ref)
            for e in a.events:
                uses["event"][e & 0xFFFF].append(ref)
            for t in a.trig:
                n = t.get("filters", 0)
                for f in ([t.get("filter", 0)] if n >= 1 else []) + ([t.get("filter2", 0)] if n >= 2 else []):
                    uses["filter"][f & 0xFFFF].append(ref)
            for st in a.st:
                for x in st["conditions"]:
                    uses["condition"][x["kind"]].append(ref)
                for x in st["costs"]:
                    uses["cost"][x["cost"] & 0xFFFF].append(ref)
                for x in st["selects"]:
                    uses["select mode"][x["number"] & 0xFFFF].append(ref)
                for x in st["effects"]:
                    uses["action"][x["action"]].append(ref)
                    uses["duration"][x["duration"]].append(ref)
                for part, key in (("conditions", "zone"), ("costs", "zone"), ("selects", "zone"), ("effects", "target")):
                    for x in st[part]:
                        z = x.get(key, 0)
                        if z and not (key == "target" and z == 1):      # target 1 = you
                            uses["zone high"][z >> 16].append(ref)
                            uses["zone low"][z & 0xFFFF].append(ref)
                        pairs = ip._target_pairs(x) if key == "target" else ip._pairs(x)
                        for f, _v in pairs:
                            uses["filter"][f & 0xFFFF].append(ref)
    return uses, hard, decks


def report(db=None, which="milestone"):
    db = db or cdb.load_db()
    uses, hard, decks = collect(db, recipe_decks(db, which))
    names = "; ".join(d.name for d in decks) if len(decks) <= 8 else f"{len(decks)} CPU recipes (every recipe)"
    lines = ["Decks: " + names + " (+ the Plant / Momokke tokens and the Dragontree marker their rows create)", ""]
    totals = collections.Counter()
    for dim, table in TABLES.items():
        lines += [f"#### {TITLES[dim]}", "", "| code | meaning | uses | cards | vgsim |", "|---|---|---|---|---|"]
        for code in sorted(uses[dim]):
            refs = sorted(set(uses[dim][code]))
            meaning, st = _status(table, code)
            shown = ", ".join(refs[:4]) + (f" +{len(refs) - 4}" if len(refs) > 4 else "")
            label = hex(code) if dim in ("zone high", "zone low") or code > 0xFFFF else str(code)
            totals[(dim, st.split()[0])] += 1
            lines.append(f"| {label} | {meaning} | {len(uses[dim][code])} | {shown} | {st} |")
        lines.append("")
    from . import hardcoded
    lines += ["#### Cards whose text has more paragraphs than ability rows (hard-coded FightAbility classes)",
              "", "| card | name | paragraphs | rows | vgsim |", "|---|---|---|---|---|"]
    for c, paras, rows in hard:
        hc = hardcoded.for_card(c)
        st = f"yes: {len(hc)} hand-written in hardcoded.py" if hc else "no (write it in hardcoded.py)"
        lines.append(f"| {c.code} | {c.name} | {paras} | {rows} | {st} |")
    lines += ["", "Summary: " + ", ".join(f"{dim} {st} {n}" for (dim, st), n in sorted(totals.items()))]
    return "\n".join(lines) + "\n"
