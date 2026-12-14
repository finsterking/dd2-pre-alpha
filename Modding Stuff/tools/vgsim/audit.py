"""Mirror audit: every code and field shape the vintage mod rows use, and where vgsim's meaning of it comes from.

    python -E -X utf8 -m vgsim audit [--out notes/vgsim_mirror_audit_<date>.md]

Provenance, in this order:
  hook   one of OUR engine hooks defines the code (mods/shared/native/donor_bt10_111/*.c #define ... N): the game only
         does it with that engine, so vgsim must apply it from the engine version that has it;
  exe    the meaning was read from VGDD2.exe (the address, or the RE note that records it: memory vgdd2-engine-*.md);
  UNVERIFIED  vgsim's meaning comes from card text / intent only (interp.py's tables say "known" when retail texts
         agree, "inferred" when one card's text suggested it). These are not proven in game.
A shape is MOD-ONLY when no retail row uses it: the prime suspects, since no retail card shows the game honours it.
"""
from __future__ import annotations

import collections
import json
import re
import time
from pathlib import Path

from . import carddb as cdb
from . import interp as ip

HOOKS = cdb.ENGINE_SRC

# exe-derived meanings: (dimension, code) -> source. From the RE notes (memory vgdd2-engine-selectors /
# -conditions / -triggers, 2026-10-23 static analysis) and later exe checks (2026-11-06).
SEL = "exe: zone high resolver 0x1400b8980 (RE note vgdd2-engine-selectors)"
LOW = "exe: zone low qualifiers 0x1400b5f50 (RE note vgdd2-engine-selectors)"
HZ = "exe: history zone resolver 0x1400b2790 (RE note vgdd2-engine-selectors)"
TRG = "exe: trigger dispatcher 0x1402d5280 / fire sites (RE note vgdd2-engine-triggers)"
FIL = "exe: filter switch 0x1400b9060 (RE note vgdd2-engine-selectors)"
EXE = {}
for z in (1, 2, 3, 4, 5, 6, 7, 8, 9, 0xA, 0x13, 0x14, 0x15, 0x16, 0x1A, 0x1B, 0x1C, 0x1D, 0x29, 0x30, 0x33, 0x38,
          0x49, 0x5F, 0x7D, 0x90):
    EXE[("zone high", z)] = SEL
for z in (0x5D, 0x61, 0x7A, 0x3A):
    EXE[("zone high", z)] = HZ
for z in (0x2E, 0x72, 0x20, 0x21):
    EXE[("zone high", z)] = "exe: triggering card / attacker / this unit (RE note vgdd2-engine-triggers)"
for z in (1, 6, 7, 8, 9, 0xA, 0xE, 0x13, 0x14, 0xF, 0x10, 0x15, 0x19, 0x11, 0x1B, 0x2A, 0x22, 0x31, 0x37, 0x3D,
          0x4A, 0x6C, 0x7B, 0x7C, 0x2E, 0x46, 0x55, 0x5D, 0x4C, 0x62, 0x89, 0x98, 0x9A):
    EXE[("zone low", z)] = LOW
EXE[("zone low", 0x28)] = "exe: 0x1400b624c (same name as the last card paid for costs[0])"
EXE[("zone low", 0x77)] = "exe: 0x1400b709a (X = grade of the last history-0x11 card = returned to hand; none -> nothing)"
EXE[("zone low", 4)] = "exe: 0x1400b5fba (q+0x5ff rested; retail DZ-BT05/091 '{REST} cards')"
EXE[("zone low", 0xB)] = "exe: 0x1400b5fc6 (q+0x61f same column + q+0x61d other than this card)"
EXE[("zone low", 0x64)] = "exe: 0x1400b7d49 (your cards with the lock bit)"
EXE[("zone low", 0x65)] = "exe: 0x1400b7d59 (the opponent's cards with the lock bit, card +0x5C bit 10)"
EXE[("zone low", 0x66)] = "exe: 0x1400b7d71 (ANY player's cards with the lock bit; retail D-SS04/017 'any player's')"
EXE[("zone low", 0x2C)] = "exe: 0x1400b7739 / matcher 0x14011d3e5 (your unit in the current battle, global list)"
# events: the trigger dispatcher 0x1402d5280's case for each event, its handler and turn / phase checks (2026-11-07,
# data/exe_events.json from the switch + each case's code; vgsim's engine.py follows it: SELF_EVENTS / "another" /
# column / turn rules)
for _e, _why in json.loads((Path(__file__).resolve().parent / "data" / "exe_events.json").read_text(encoding="utf-8")).items():
    EXE.setdefault(("event", int(_e)), "exe: " + _why)
# actions: the act class each action of the effect dispatcher 0x1402f5140 builds, or the status kind of the game's
# action -> status table 0x140802920 (2026-11-07, data/exe_actions.json)
for _a, _why in json.loads((Path(__file__).resolve().parent / "data" / "exe_actions.json").read_text(encoding="utf-8")).items():
    EXE.setdefault(("action", int(_a)), "exe: " + _why)
EXE[("zone low", 0x93)] = "exe: 0x1400b7739 / matcher 0x14011d3e5 (the opponent's unit in the current battle)"
# 2026-11-07 "Verify codes", part 2 (notes/vgsim/vgsim_exe_verify_20261107.md): condition dispatcher cases, zone resolvers,
# cost pay kinds, CONT durations
for _k, _why in (
        (6, "0x1402e34d9: selector count (0x1402f23a0) <= 0"),
        (10, "0x1402e3529 -> 0x1402ef7a0: the highest power of the list (0 if empty) <cmp> count"),
        (11, "0x1402e3550: battle number game+0x6b0+0xd78 <cmp> count"),
        (28, "0x1402e4331: result list has 0x24 (ReturnDeck)"), (45, "0x1402e4387: result list has 3 (Call)"),
        (39, "0x1402e36c6 -> 0x1402eeaf0: a card of the list with grade <cmp> count"),
        (41, "0x1402e36f2 -> 0x1402eeaf0 flag 1: a card of the list whose grade FAILS <cmp> count"),
        (43, "0x1402e37dd: (your count - count) <cmp> the opponent's count of the same query"),
        (46, "0x1402e72d3: history 10 SelfVanguardHit >= 1"), (251, "0x1402e73d1: history 10 <cmp> count"),
        (250, "0x1402e7351: NOT history 10 SelfVanguardHit >= 1 (your vanguard has not hit this turn)"),
        (47, "0x1402e38c5 -> 0x1402ebf40: NOT (subject == the boosted attacker); no boosted attacker -> true"),
        (300, "0x1402e423e -> 0x1402dfa70: subject == the boosted attacker and the booster's clan == count"),
        (53, "0x1402e74e1: history 27 AttackNum of the owner <cmp> count"),
        (58, "result list has no 7 (CounterBlast; costs write it)"),
        (59, "0x1402e43f9: result list has 8 (Retreat; retire costs too)"),
        (159, "0x1402e4797: result list has 0x1a (a select chose cards / a cost part paid cards)"),
        (210, "0x1402e430f: result list has no 2 (Discard)"),
        (102, "0x1402e7a6d -> 0x1402e1ed0: history 16 Ride with flag 0x10 (by a card's effect) >= 1"),
        (162, "0x1402e3f94: the OWNER's RC (query player [ctx+4]) has a locked card (q+0x633)"),
        (281, "0x1402e41d8 -> 0x1402efbf0: no card of the list stands unlocked; empty list -> this card stands")):
    EXE[("condition", _k)] = "exe: condition dispatcher " + _why
for _j in (1, 2):
    EXE[("condition join", _j)] = "exe: list evaluator 0x1400aff90 (AND until the first high half 2, then OR)"
for _t, _why in ((1, "pay kind 1 CounterBlast"), (2, "pay kind 2 SoulBlast"), (4, "pay kind 4 PutSoul"),
                 (5, "pay kind 5 Reveal"), (6, "pay kind 6 Rest"), (7, "pay kind 7 0x140321950 Retreat / Discard"),
                 (9, "pay kind 9 Bind"), (10, "pay kind 0xb ReturnDeck with the top flag 0x800"),
                 (11, "pay kind 0xc ReturnDeck (no top flag: bottom)"),
                 (12, "pay kind 0xd 0x140321950 Retreat (units on a circle) / Discard"),
                 (15, "pay kind 0xe PutDamageZone"), (20, "pay kind 0x11 ReturnDeck with reveal 0x10 (top flag NOT set)"),
                 (34, "pay kind 0x18 Lock")):
    EXE[("cost", _t)] = "exe: cost type -> pay kind 0x1402ddfb0, pay table 0x14080b540: " + _why
for _z, _why in ((0, "no zone added (nothing)"), (0xC, "same as 0x1 (units)"), (0xE, "same as 0x3 (RC)"),
                 (0x19, "deck, top N = resolve_number(selector +0x20)"), (0x23, "internal zone 0x21"),
                 (0x25, "internal zone 0x1e"), (0x26, "internal zone 0x25"), (0x63, "VC + RC")):
    EXE[("zone high", _z)] = "exe: zone_high_resolve 0x1400b8980 (byte table 0x1400b8fc4): " + _why
for _z, _c in ((0x1E, "0x1400b3438"), (0x1F, "0x1400b3478"), (0x2B, "0x1400b34de"), (0x3F, "0x1400b371e"),
               (0x4B, "0x1400b2ba9"), (0x6B, "0x1400b2e39"), (0x79, "0x1400b3f86"), (0x86, "0x1400b44a4")):
    EXE[("zone high", _z)] = f"exe: target_collect 0x1400b2790 case {_c} (history / ability list zone)"
for _z, _why in ((2, "q+0x602 face up"), (3, "q+0x603 face down"), (0x18, "no query change (chooser 1 decides)"),
                 (0x1F, "0x1400b60ac: same name as select 0's chosen card"),
                 (0x95, "q+0x63d (query_flag_checks 0x14011e779: Lord, the owner's units of another clan)")):
    EXE[("zone low", _z)] = "exe: zone_low_qualifiers 0x1400b5f50: " + _why
# durations 1 / 2 / 4 become status end events 4 / 3 / 8 (status_build 0x1400b0ec0 -> 0x1402f6710); where those end
# events expire is not read yet, so they stay UNVERIFIED. Choosers (256 / 1 / 257): the reading code is not found yet.
for _m, _why in ((2, "case 1: request kind 0x10 (choose and call)"), (5, "case 4: kind 0xf + flag 0x296 (all of them)"),
                 (0xC, "case 11: kind 0xf, the same as mode 1 (a plain choose; select_number has no case for it)"),
                 (0x29, "case 40: kind 0xf + flags 0x299 / 0x2a5 (at random)"), (7, "case 6: kind 0x15 (a circle)"),
                 (4, "case 3: kind 0x12 + 0x282 (choice between options)")):
    EXE[("number mode", _m)] = "exe: select_kind_setup 0x140311a50 " + _why
EXE[("circle", 19)] = "exe: circle_check 0x140312ca0 case 19: the card's place == 0xc (damage zone; BT13/009, BT09/076)"
EXE[("duration", 0x80000)] = ("exe: duration_active 0x1403186c0 case 8: owner is the turn player and the phase is not "
                              "the end phase")
EXE[("duration", 0x10000)] = "exe: duration_active case 1 -> 0x140319fe0: this card is the battle's attacker"
for t in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 26, 27, 28, 29, 30, 31, 32, 33, 34):
    EXE[("filter", t)] = FIL
for p in (1, 2, 3, 7, 8, 9, 14, 15):
    EXE[("place", p)] = "exe: select place codes 0x1400b8690 (RE note vgdd2-engine-selectors)"
for c in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 16):
    EXE[("circle", c)] = "exe: header circle codes 0x140312ca0 (RE note vgdd2-engine-selectors)"
for m in (1, 0xF, 0x1B, 8, 0x1C, 0x1E, 0x23, 0x2D):
    EXE[("number mode", m)] = "exe: select number 0x140311530 (RE note vgdd2-engine-selectors)"
EXE[("number mode", 0x22)] = ("exe: total-grade select, select_kind_setup 0x140311a50 case 0x22 / choosable 0x140166180 "
                              "(dzbt11_e5.c notes)")
for k in (5, 7, 85, 112, 298):
    EXE[("condition", k)] = "exe: selector-driven condition kinds, dispatcher 0x1402e3410 (RE note vgdd2-engine-conditions)"
for k in (31, 113, 131, 139, 172, 223, 232, 288, 305, 311, 314, 333, 338, 345):
    EXE[("condition", k)] = "exe: history of the last selected card 0x1402f1190 (RE note vgdd2-engine-conditions)"
for k, what in ((151, "your main phase"), (152, "your battle phase"), (184, "not your main phase"),
                (220, "not your battle phase"), (83, "back centre"), (66, "your RG retired by your VG this turn"),
                (169, "opponent's RG retired by your VG this turn")):
    EXE[("condition", k)] = f"exe: {what} (RE note vgdd2-engine-triggers)"
for e, what in ((6, "put on GC"), (60, "stands by a card's ability"), (72, "you play an order"),
                (118, "attacks while boosted"), (171, "your other unit placed on RC from drop"),
                (176, "your RG attacks (incl. this unit)"), (62, "other unit attacks from back row"),
                (86, "other unit attacks from back row"), (201, "put into soul from RC"), (212, "put into soul from deck"),
                (222, "put into soul by your card's ability"), (321, "your VG placed in your battle phase"),
                (369, "your unit stands in your battle phase"), (370, "attacks while not boosted"),
                (385, "SB'd for your VG's ability cost"), (415, "your RG retired from RC"),
                (435, "any unit retired by your VG's ability"), (437, "opponent's RG retired by your card on your turn"),
                (445, "your unit attacked (guard step)"), (446, "your unit attacked (guard step)"),
                (345, "this unit attacked (guard step)"), (210, "placed on RC from your deck (prev position deck)"),
                (234, "placed from deck"), (256, "placed from deck")):
    EXE[("event", e)] = f"exe: {what} (RE note vgdd2-engine-triggers)"


def hook_codes():
    """{(dimension, code): 'file:NAME'} from our engine hooks' #defines."""
    out = {}
    dims = (("COND", "condition"), ("ACTION", "action"), ("_ACT_", "action"), ("_EV_", "event"), ("FILTER", "filter"),
            ("_ZONE_", "zone low"), ("_COST_", "cost"), ("_MODE_", "number mode"), ("_POS_", None))
    for f in sorted(HOOKS.glob("*.c")):
        for name, val in re.findall(r"^#define\s+([A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+|\d+)\b", f.read_text(errors="replace"),
                                    re.M):
            for key, dim in dims:
                if key in name and dim:
                    out.setdefault((dim, int(val, 0)), f"{f.name}:{name}")
                    break
    for name, num in (("legion.c", (441, 442)), ("eb09.c", (226,)), ("declare.c", (520,))):
        for n in num:
            out.setdefault(("action", n), name)
    for k, src in ((1006, "legion.c"), (1007, "legion.c"), (1093, "legion.c"), (1013, "markers.c (the author's Bomb GC, v10.6.185; our Legion until 2026-11-23)"), (1050, "declare.c"), (1051, "declare.c"),
                   (1052, "declare.c"), (1053, "declare.c"), (1060, "eb09.c"), (1061, "eb09.c"), (1062, "unlocktarget.c")):
        out.setdefault(("condition", k), src)
    out.setdefault(("event", 483), "legion.c")
    out.setdefault(("action", 900), "nounlock.c (560 until 10.6.89)")
    out.setdefault(("action", 901), "winaction.c (10.6.87; 561 until 10.6.89)")
    out.setdefault(("action", 902), "facedown.c (10.6.87; 562 until 10.6.89)")
    out.setdefault(("action", 903), "redirect.c (10.6.88; 563 until 10.6.89)")
    out.setdefault(("action", 560), "lbt02_e3.c (donor DZ-LBT02, 10.6.89)")
    out.setdefault(("action", 561), "lbt02_e3.c (donor DZ-LBT02, 10.6.89)")
    out.setdefault(("action", 440), "vgdd2_engine.c (nullifies 'cannot be hit')")
    return out


def shapes(card):
    """[(dimension, code, shape key)] of one card's rows."""
    out = []
    for a in card.abilities:
        for c in a.circles or ():
            out.append(("circle", c, None))
        for t in a.trig or []:
            ev = t["event"]
            out.append(("event", ev & 0xFFFF, ("event hi", ev >> 16) if ev >> 16 else None))
            for k in ("filter", "filter2"):
                if t.get(k):
                    out.append(("filter", t[k] & 0xFFFF, ("trigger filter join", t[k] >> 16) if t[k] >> 16 else None))
        for st in a.st:
            for c in st.get("conditions", []):
                out.append(("condition", c["kind"], ("zone", hex(c.get("zone", 0))) if c.get("zone") else None))
                if c.get("count_compare", 0) >> 16:
                    out.append(("condition join", c["count_compare"] >> 16, None))
            for e in st.get("costs", []):
                t, _n = ip.cost_parts(e)
                out.append(("cost", t, ("zone high", e.get("zone", 0) >> 16) if e.get("zone") else None))
            for s in st.get("selects", []):
                out.append(("number mode", s.get("number", 0) & 0xFFFF, None))
                if s.get("place"):
                    out.append(("place", s["place"], None))
                if s.get("chooser"):
                    out.append(("chooser", s["chooser"], None))
            for e in st.get("effects", []):
                out.append(("action", e["action"], ("target high", e.get("target", 0) >> 16)))
                if e.get("duration"):
                    out.append(("duration", e["duration"], None))
            for kind in ("conditions", "costs", "selects", "effects"):
                for r in st.get(kind, []):
                    for zk in ("zone", "target", "cond_zone"):
                        z = r.get(zk, 0)
                        if not z:
                            continue
                        out.append(("zone high", z >> 16, None))
                        if z & 0xFFFF:
                            g = ("grade field set", r.get("grade", 0) != 0) if zk == "zone" and kind == "selects" else None
                            out.append(("zone low", z & 0xFFFF, g))
                    for k in ("filter", "filter2", "filter3", "target_filter", "target_filter2", "cond_filter"):
                        if r.get(k):
                            out.append(("filter", r[k] & 0xFFFF, None))
    return out


def meaning(dim, code):
    t = {"event": ip.EVENTS, "condition": ip.CONDITIONS, "cost": ip.COSTS, "action": ip.ACTIONS,
         "zone low": ip.ZONE_LO, "zone high": ip.ZONE_HI, "filter": ip.FILTERS, "number mode": ip.MODES,
         "duration": ip.DURATIONS}.get(dim, {})
    v = t.get(code)
    if v is None:
        return "", ""
    return (v[0], v[1]) if isinstance(v, tuple) else (str(v), "")


def run(out=None):
    db = cdb.load_db()
    cards = db["cards"]
    hooks = hook_codes()
    mod_use = collections.Counter()
    mod_shape = collections.Counter()
    ex = collections.defaultdict(list)
    for c in cards.values():
        if not c.mod or c.reg != cdb.VINTAGE:
            continue
        for dim, code, sh in shapes(c):
            mod_use[(dim, code)] += 1
            if sh is not None:
                mod_shape[(dim, code, sh)] += 1
            if len(ex[(dim, code)]) < 3 and c.code not in ex[(dim, code)]:
                ex[(dim, code)].append(c.code)
    ret_use = collections.Counter()
    ret_shape = collections.Counter()
    for c in cards.values():
        if c.mod:
            continue
        for dim, code, sh in shapes(c):
            ret_use[(dim, code)] += 1
            if sh is not None:
                ret_shape[(dim, code, sh)] += 1
    rows = []
    for (dim, code), n in mod_use.items():
        if (dim, code) in hooks:
            prov = "hook: " + hooks[(dim, code)]
        elif (dim, code) in EXE:
            prov = EXE[(dim, code)]
        else:
            prov = "UNVERIFIED"
        m, how = meaning(dim, code)
        rows.append((dim, code, n, ret_use[(dim, code)], m, how, prov, ex[(dim, code)]))
    combos = [(dim, code, sh, n) for (dim, code, sh), n in mod_shape.items() if not ret_shape[(dim, code, sh)]
              and ret_use[(dim, code)] and (dim, code) not in hooks]
    cov = __import__("vgsim.bugreport", fromlist=["coverage_notes"]).coverage_notes()
    guesses = sorted((code, i, note) for (code, i), (st, note) in cov.items() if "GUESS" in note or "APPROX" in note)
    L = [f"# vgsim mirror audit, {time.strftime('%Y-%m-%d')}", "",
         "Every code and field shape the **vintage mod rows** use, and where vgsim's meaning comes from. `hook` = one of "
         "our engine hooks defines it (vgsim applies it from the engine version that has it; installed engine: "
         f"10.6.{ip._ENGINE if ip.engine_at_least(0) else '?'}); `exe` = read from VGDD2.exe (address or RE note); "
         "**UNVERIFIED** = from card text / intent only, *not proven in game*. **MOD-ONLY** = no retail row uses the "
         "code: nothing shows the game honours it.", ""]
    order = ["event", "condition", "condition join", "cost", "zone high", "zone low", "filter", "number mode", "place",
             "chooser", "action", "duration", "circle"]
    stats = collections.Counter()
    for dim in order:
        part = sorted((r for r in rows if r[0] == dim), key=lambda r: -r[2])
        if not part:
            continue
        L += [f"## {dim}", "", "| Code | Mod uses | Retail uses | vgsim meaning | vgsim tag | Provenance | Examples |",
              "|---|---:|---:|---|---|---|---|"]
        for d, code, n, rn, m, how, prov, exs in part:
            only = " **MOD-ONLY**" if not rn and not prov.startswith("hook") else ""
            stats[("UNVERIFIED" if prov == "UNVERIFIED" else prov.split(":")[0])] += 1
            cs = hex(code) if dim in ("zone high", "zone low", "number mode") else str(code)
            L.append(f"| {cs} | {n} | {rn} | {m} | {how} | {prov}{only} | {', '.join(exs)} |")
        L.append("")
    L += ["## Mod-only field combinations (the code is retail, this combination is not)", "",
          "| Dimension | Code | Combination | Mod uses |", "|---|---|---|---:|"]
    for dim, code, sh, n in sorted(combos, key=lambda x: -x[3]):
        cs = hex(code) if dim in ("zone high", "zone low", "number mode") else str(code)
        L.append(f"| {dim} | {cs} | {sh[0]} = {sh[1]} | {n} |")
    L += ["", "## Card specs marked GUESS / APPROX (sets/*/_data/coverage.md)", "",
          f"{len(guesses)} abilities. Not proven in game until checked.", "", "| Card | # | Note |", "|---|---:|---|"]
    for code, i, note in guesses:
        L.append(f"| {code} | {i} | {note.replace('|', '/')[:200]} |")
    L += ["", "## Totals", "", ", ".join(f"{k}: {v}" for k, v in stats.most_common())]
    out = Path(out) if out else cdb.WORK / "notes" / f"vgsim_mirror_audit_{time.strftime('%Y%m%d')}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    return out, stats, combos, guesses


def main(args):
    out, stats, combos, guesses = run(args.out)
    print(f"-> {out}\n{dict(stats)}; {len(combos)} mod-only combinations; {len(guesses)} GUESS/APPROX specs")
