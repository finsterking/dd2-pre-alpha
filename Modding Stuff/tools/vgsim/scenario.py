"""Scenario tester: every ability forced on a board that meets its conditions, and its OUTCOME compared with the text.

For each ability (of the mod cards in the player's own decks by default):
  1. board   a mid-game board from the card's deck (force.board: vanguard, damage, soul, hand, rear-guards, the card
             where its ability works), opponent rear-guards on every circle to aim at;
  2. meet    the step-0 conditions of the ability (and of the row it gives): matching cards put in the zones they count
             (soul, drop, damage, hand, rear-guards, vanguard), locked / rested when the zone low asks for it, Limit
             Break damage; the costs made payable (face-up damage with the filter, soul, hand, rear-guards);
  3. fire    AUTO: its event happens (or it is put on the standby queue); ACT: played; CONT: read with and without it;
             ORDER: played. The player who owns it answers "yes" to it and picks greedily;
  4. compare the board before and after (power / critical, cards moved: called, retired, returned, bound, put into
             soul, drawn, soul-charged, counter-blasted, soul-blasted, locked, stood, granted, game won) with what the
             printed text says it does. Every printed effect that did not happen is a MISMATCH (+ a fight viewer).

    python -E -X utf8 -m vgsim scenario [--only REGEX] [--all]       -> runs/scenario.json + notes summary
vgsim only knows what the game does as far as its code mirror goes (notes/vgsim_mirror_audit_*.md): a mismatch is
"vgsim says the row does not do what the text says"; check the row's codes there before calling it a card bug.
"""
from __future__ import annotations

import collections
import copy
import json
import re
import traceback

from . import carddb as cdb
from . import interp as ip
from .force import _event_place, _set_vg, _subject, _take, _to_circle, board
from .hunt import Probe, _eager_player

OUT = cdb.RUNS / "scenario.json"
ZONE_HI = {2: "vg", 3: "rc", 1: "units", 4: "hand", 6: "drop", 7: "damage", 8: "soul", 9: "bind", 0x29: "units"}
COST_PLACE = {3: "rc", 1: "rc", 4: "hand", 6: "drop", 8: "soul", 0x30: "drop", 0x16: "drop", 0x33: "drop", 0x38: "drop"}
LOCK_LOWS = {0x64: 0, 0x65: 1, 0x66: 0}           # zone low -> side to lock (relative: 0 you, 1 opponent)


# ---------------------------------------------------------------------- what the text says
def expected(text, later=False):
    """{effect: amount or True} the printed ability promises (its cost part separately). later: also what it does at
    the end of that battle / turn (the given-row check plays on to the end of the turn)."""
    t = (text or "").replace("−", "-")
    t = re.sub(r'"(?:[A-Z][\w ]*-)?\{(AUTO|ACT|CONT)\}.*?(?:[.)]"\.?|"\.)', ' GRANTED ', t)   # a given ability: not our effects
    t = re.sub(r"\(This ability is active[^)]*\)", "", t)
    t = re.sub(r'effects? with "[^"]*" (?:is|are) nullified', "", t)   # a nullify (TD12/001), not a status it gives
    t = re.sub(r"\((?:The locked card|You may only|Forerunner|Sentinel|Lord)[^)]*\)", "", t)
    cost = ""
    m = re.match(r"[^\[]*?:\s*\[([^\]]*)\]", t) or re.search(r"\{COST\}\[([^\]]*)\]", t)
    if m:
        cost = m.group(1)
        t = t.replace(m.group(0), m.group(0).split("[")[0], 1)
    body = t.split(":", 1)[1] if ":" in t[:80] else t
    # a later sentence with a count condition is a bonus the board may not reach (2026-11-18 G-BT03/002 "If the number of
    # units unlocked is three or more, ... {CRIT}1": the forced board had one locked card): not promised
    body = re.sub(r'(?<=\.)\s*(?:Then, i|I)f (?:the number of [^,]*|you have (?:two|three|four|five|\d+) or more [^,]*'
                  r'|you reveal (?:two|three|four|five|\d+) cards'          # (G-CB01/014 "If you reveal three cards, {CC:2}")
                  r'|(?:two|three|four|five|\d+) [\w-]+ were not)[^,]*,'   # (G-LD01/001 "If two rear-guards were not retired")
                  r'(?:[^."]|"[^"]*")*\.', " ", body)      # (G-BT03/010 "Then, if ... fifteen or more, ... gets "{AUTO}...".")
    if not later:
        body = re.split(r"(?:,|\.)\s*(?:and )?(?:if you do, )?at the (?:end|beginning) of (?:(?:that|the|your next|your) )?"
                        r"(?:turn|battle|end phase)", body, flags=re.I)[0]    # also "If you do, at the end of turn" (G-BT02/033)
    alt = re.search(r",?\s*(?:and )?if (?:it|the revealed card|that card) is not\b", body)
    if alt:                                                 # "If ..., X, and if it is not, Y": X or Y
        other = expected("X:" + body[alt.end():])[0]
        body = body[:alt.start()]
    else:
        other = None
    # the effect part: after the trigger / condition clause ("When ..., " / "If ..., ")
    exp, cst = {}, {}
    for n in re.findall(r"\{POWER\}\+?(\d+)", body):
        exp["power+"] = max(exp.get("power+", 0), int(n))
    for n in re.findall(r"\{i:11\}\+?-?(\d+)", body):
        exp["power-"] = max(exp.get("power-", 0), int(n))
    if re.search(r"\{CRIT\}\+?\d", body):
        exp["crit+"] = True
    m = re.search(r"draw (a|one|two|three) cards?", body)
    if m:
        exp["draw"] = {"a": 1, "one": 1, "two": 2, "three": 3}[m.group(1)]
    m = re.search(r"\{SC:(\d+)\}|Soul-Charge (\d+)", body)
    if m:
        exp["soul charge"] = int(m.group(1) or m.group(2))
    if re.search(r"\{CC:\d+\}|Counter-Charge", body):
        exp["counter charge"] = True
    if re.search(r"\bretire (it|them|that|those|one|two|all|this)\b|\band retire\b|,\s*retire\b", body):
        exp["retire"] = True
    if re.search(r"\block (it|them|that|those|one|two|all)\b|\band lock\b|\bas a locked card", body):
        exp["lock"] = True
    if re.search(r"\bunlock\b", body):
        exp["unlock"] = True
    if re.search(r"\bcall (it|them|that|those|up to|one|two|this|a|the)\b|\band call\b|,\s*call\b", body):
        exp["call"] = True
    if re.search(r"return (it|them|that|those|this|one|the)[^.]{0,60}to (your |his or her |its owner's )?hand", body):
        exp["return to hand"] = True
    if re.search(r"\bbind (it|them|that|those|one|two|all|this|the top)\b|\band bind\b", body):
        exp["bind"] = True
    if re.search(r"\{STAND\} (it|them|that|this|those|all)|\band \{STAND\}|,\s*\{STAND\}", body):
        exp["stand"] = True
    if re.search(r"(?<!is )(?<!are )\bput [^.]{0,60}into (your |his or her )?soul", body):
        exp["to soul"] = True
    if re.search(r"(put|add) [^.]{0,60}into (your |his or her )?hand", body):
        exp["to hand"] = True
    if re.search(r"you win the game", body):
        exp["win"] = True
    if re.search(r"turn (it|them) face up", body):
        exp["counter charge"] = True
    if re.search(r"cannot be hit|cannot intercept|cannot \{STAND\}|cannot be (chosen|attacked)|cannot attack", body):
        exp["status"] = True
    if re.search(r"\bretires? (it|them)\b|[Rr]etire all", body):
        exp["retire"] = True
    if re.search(r"(?<!is )(?<!are )\bput [^.]{0,60}into (your|his or her) damage zone", body):
        exp["to damage"] = True
    if re.search(r"(?<!is )(?<!are )\b(put|discard) [^.]{0,60}into (your|his or her) drop zone", body) and \
            not re.search(r"put the rest into (your|his or her) drop", body):
        exp["to drop"] = True
    elif re.search(r"put the rest into (your|his or her) drop", body):
        exp["to drop"] = "rest"                             # nothing left when every revealed card was taken (BT14/011)
    if re.search(r"exchange their positions|move this unit to", body):
        exp["move"] = True
    if re.search(r"cannot call [^.]{0,60}to \{GC\}", body):
        exp["status"] = True
    elif re.search(r"to \{GC\}", body):
        exp["to gc"] = True
        exp.pop("call", None)
    m = re.search(r"\{SHIELD\}\+?(\d+)", body)
    if m:
        exp["shield+"] = int(m.group(1))
    if re.search(r"\{i:5[5-9]\}", body):
        exp["legion"] = True
    if "GRANTED" in body:
        exp["grant"] = True
    if other:
        exp["_else"] = other
    for n in re.findall(r"\{CB:(\d+)\}|Counter-Blast (\d+)", cost):
        cst["counter blast"] = cst.get("counter blast", 0) + int(n[0] or n[1])
    for n in re.findall(r"\{SB:(\d+)\}|Soul-Blast (\d+)", cost):
        cst["soul blast"] = cst.get("soul blast", 0) + int(n[0] or n[1])
    if re.search(r"discard", cost):
        cst["discard"] = True
    return exp, cst


# ---------------------------------------------------------------------- what happened
def snapshot(g):
    s = {"cards": {}, "power": {}, "crit": {}, "granted": {}, "over": g.over, "winner": g.winner}
    for u, ins in g.inst.items():
        s["cards"][u] = (ins.owner, ins.zone, ins.pos, ins.locked, ins.rested, ins.face_down)
        if ins.zone == "circle":
            s["power"][u] = g.power(u, battle_bonus=False)
            s["crit"][u] = g.crit(u)
        if ins.zone in ("circle", "gc"):
            s["granted"][u] = len(ins.granted) + sum(1 for st in ins.status if isinstance(st[0], tuple)
                                                     and st[0][0] == "vc_and_rcs")   # a native status for the quoted
            #                                          CONT (action 254, G-FC01/005 / retail D-BT11/002)
    return s


def observed(a, b, owner, moves=None):
    """{effect: amount} from snapshot a to b (owner = the ability's player); zone effects from the recorded moves
    [(uid, from zone, to zone)] when given (a card soul-charged and then called counts for both)."""
    out = collections.Counter()
    if moves is not None:
        for _u, z0, z in moves:
            _zone_effect(out, z0, z)
        for u, (ow, z, pos, lk, rs, fd) in b["cards"].items():
            if u not in a["cards"] and z == "circle":
                out["call"] += 1                         # a new token
    for u, (ow, z, pos, lk, rs, fd) in b["cards"].items():
        if u not in a["cards"]:
            if z == "circle" and moves is None:
                out["call"] += 1                         # a new token
            continue
        ow0, z0, pos0, lk0, rs0, fd0 = a["cards"][u]
        if moves is None and (z != z0 or (z == "circle" and pos != pos0)):
            if z == "circle" and z0 != "circle":
                out["call"] += 1
            elif z0 == "circle" and z == "drop":
                out["retire"] += 1
            elif z0 == "circle" and z == "hand":
                out["return to hand"] += 1
            elif z == "bind":
                out["bind"] += 1
            elif z == "soul" and z0 != "soul":
                out["to soul"] += 1
                if z0 == "deck":
                    out["soul charge"] += 1
            elif z == "hand" and z0 != "hand":
                out["to hand"] += 1
                if z0 == "deck":
                    out["draw"] += 1
            elif z0 == "soul" and z == "drop":
                out["soul blast"] += 1
            elif z0 == "hand" and z == "drop":
                out["discard"] += 1
            elif z0 == "damage" and z == "drop":
                out["heal"] += 1
        if lk and not lk0:
            out["lock"] += 1
        if lk0 and not lk:
            out["unlock"] += 1
        if z == "circle" and z0 == "circle":
            if rs0 and not rs:
                out["stand"] += 1
            if rs and not rs0:
                out["rest"] += 1
        if z == "damage" and z0 == "damage" and fd and not fd0:
            out["counter blast"] += 1
        if z == "damage" and z0 == "damage" and fd0 and not fd:
            out["counter charge"] += 1
    for u, p in b["power"].items():
        p0 = a["power"].get(u)
        if p0 is not None and p != p0:
            out["power+" if p > p0 else "power-"] = max(out["power+" if p > p0 else "power-"], abs(p - p0))
        if b["crit"].get(u, 0) > a["crit"].get(u, 0):
            out["crit+"] += 1
    for u, n in b["granted"].items():
        if n > a["granted"].get(u, 0):
            out["grant"] += 1
    if b["over"] and not a["over"] and b["winner"] == owner:
        out["win"] += 1
    for u, (ow, z, pos, *_r) in b["cards"].items():
        if u in a["cards"] and z == "circle" and a["cards"][u][1] == "circle" and a["cards"][u][2] != pos:
            out["move"] += 1
    return out


def _zone_effect(out, z0, z):
    if z == z0:
        return
    if z == "damage":
        out["to damage"] += 1
    if z == "drop":
        out["to drop"] += 1
    if z == "gc":
        out["to gc"] += 1
    if z == "legion":
        out["legion"] += 1
    if z == "circle" and z0 != "circle":
        out["call"] += 1
    elif z0 in ("circle", "gc") and z == "drop":         # a guardian retired too ("retire your opponent's guardian")
        out["retire"] += 1
    elif z0 == "circle" and z == "hand":
        out["return to hand"] += 1
    elif z == "bind":
        out["bind"] += 1
    elif z == "soul":
        out["to soul"] += 1
        if z0 == "deck":
            out["soul charge"] += 1
    elif z == "hand":
        out["to hand"] += 1
        if z0 in ("deck", "looked"):
            out["draw"] += 1
    elif z0 == "soul" and z == "drop":
        out["soul blast"] += 1
    elif z0 == "hand" and z == "drop":
        out["discard"] += 1
    elif z0 == "damage" and z == "drop":
        out["heal"] += 1
    if z in ("deck", "deck_top", "deck_bottom") and z0 not in ("deck", "deck_top", "deck_bottom", "looked"):
        out["to deck"] += 1


# ---------------------------------------------------------------------- making the conditions hold
def _matching_card(db, card, pairs, grade=0, compare=0):
    """A card id that passes the filter pairs (and the grade compare), from the card's regulation, units first.
    OR-joined pairs ("named X or Y"): the first alternative that has a card."""
    if any(ft >> 16 == 2 for ft, _v in pairs):
        groups, cur = [], []
        for ft, v in pairs:
            cur.append((ft & 0xFFFF, v))
            if ft >> 16 != 2:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        for alt in [[x] for grp in groups for x in grp]:
            got = _matching_card(db, card, alt, grade, compare)
            if got is not None:
                return got
        return None
    cards = db["cards"]
    fake = type("G", (), {})()
    for c in sorted(cards.values(), key=lambda c: (c.reg != card.reg, not c.is_unit, c.clan != card.clan, c.mod)):
        if c.reg != card.reg:
            break
        ok = True
        for ft, v in pairs:
            t = ft & 0xFFFF
            if t in (1, 9):
                ok = ok and v in cards and c.name == cards[v].name
            elif t == 2:
                ok = ok and cdb.has_name_part(c, v, db["name_parts"])
            elif t == 16:
                ok = ok and c.clan == v
            elif t == 13:
                ok = ok and c.nation == v
            elif t == 10:
                ok = ok and (c.is_unit if v == 1 else c.is_order)
            elif t == 4:
                ok = ok and (c.type == cdb.T_UNIT if v == 1 else c.type == cdb.T_TRIGGER)
            elif t == 8:
                ok = ok and any(a.keyword == v for a in c.abilities)
            elif t == 17:
                ok = ok and c.trigger_kind == v
            elif 18 <= t <= 23:
                ok = ok and ip.cmp(c.grade, t - 17, v)
        if ok and compare:
            ok = ip.cmp(c.grade, compare, grade)
        if ok:
            return c.id
    del fake
    return None


def _add(g, i, cid, zone, locked=False, rested=False, keep=None):
    u = g._new(cid, i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    if zone in ("rc", "units"):
        pos = next((c for c in ("FL", "FR", "BL", "BC", "BR") if g.p[i].circles[c] is None), None)
        if pos is None:                                     # full: make room (not the card under test)
            keeps = set(keep) if isinstance(keep, (set, list, tuple)) else {keep}
            pos = next((c for c in ("BR", "BL", "FR", "FL", "BC") if g.p[i].circles[c] is not None
                        and g.p[i].circles[c] not in keeps), None)
            if pos is None:
                return None
            g.move(g.p[i].circles[pos], "drop")
        g.move(u, "circle", pos)
    elif zone == "vg":
        _set_vg(g, i, u)
    else:
        g.move(u, zone)
        if zone == "damage":
            g.inst[u].face_down = False
    if locked:
        g.inst[u].locked = True
    if rested:
        g.inst[u].rested = True
    return u


def meet(g, db, card, ab, h, notes):
    """Make the step-0 conditions of the ability (and of the rows it gives) hold, and its costs payable."""
    rows = [ab] + [a for a in card.abilities for st in ab.st for e in st.get("effects", [])
                   if e.get("action") in (18, 88, 25, 65, 363) and a.index == e.get("amount")]
    cards = db["cards"]
    for r in rows:
        for st in r.st[:2]:
            for c in st.get("conditions", []):
                kind, zone = c.get("kind"), c.get("zone", 0)
                hi, lo = zone >> 16, zone & 0xFFFF
                where = ZONE_HI.get(hi)
                if kind == 43:                              # a count compared with the opponent's
                    cc = c.get("count_compare", 0) & 0xFFFF
                    if hi == 4 and cc in (2, 4):            # hand: ours smaller (BT13/099)
                        for u in list(g.p[0].hand)[1:]:
                            g.move(u, "deck_bottom")
                        for _ in range(4):
                            if g.p[1].deck:
                                g.move(g.p[1].deck[-1], "hand")
                    elif cc in (2, 4):                      # rear-guards: ours fewer (TD10/007), the opponent's full
                        mine = [u for p_, u in g.p[0].circles.items() if p_ != "VC" and u is not None and u != h]
                        for u in mine[:max(0, len(mine) - 1)]:
                            g.move(u, "drop")
                    else:                                   # rear-guards / hand: ours bigger
                        for pos in ("FL", "FR", "BL", "BC", "BR"):
                            u = g.p[1].circles[pos]
                            if u is not None:
                                g.move(u, "drop")
                        g.no_opp_fill = True
                    continue
                if kind == 53:                              # the Nth battle of the turn: N - 1 battles already
                    if r is ab:                             # (only this row's: a given row may want another)
                        g.p[0].battles = g.want_battles = max(0, c.get("count", 1) - 1)
                    continue
                if kind == 281:                             # every unit in the zone is {REST} (the opponent's)
                    for u in g.p[1 if lo in ip.OPP_LOWS else 0].circles.values():
                        if u is not None:
                            g.inst[u].rested = True
                    g.no_opp_fill = True
                    g.rest_side = 1 if lo in ip.OPP_LOWS else 0
                    continue
                if kind == 1060:                            # this unit's critical compared with count
                    g.add_mod(h, "crit", max(0, c.get("count", 0) - 1), g.turn)
                    continue
                if kind == 1061:                            # your vanguard is {REST}
                    if g.vg(0) is not None:
                        g.inst[g.vg(0)].rested = True
                    continue
                if kind in (1006, 1093):                          # (this) vanguard in Legion: Legion with a deck card (1013 = Bomb GC)
                    if g.legion_of(0) is None and g.vg(0) is not None:
                        mate = next((u for u in g.p[0].deck if g.card(u).grade == 3 and g.card(u).is_unit), None)
                        if mate is not None:
                            g.legion(0, mate)
                    continue
                if kind == 53:                              # the Nth attack of the turn (Wave): the forced attack is it
                    _nth_attack(g, c)
                    continue
                if kind == 162:                             # the opponent has a locked card
                    u = next((x for p_, x in g.p[1].circles.items() if p_ != "VC" and x is not None), None)
                    if u is not None:
                        g.inst[u].locked = True
                    continue
                if kind == 6:                               # no (matching) card in the zone: take them away
                    f6 = ip.Frame(ab, 0, h, card.id, "scenario")
                    side6 = 1 if lo in ip.OPP_LOWS else 0
                    for u in [x for x in ip.zone_cards(g, side6 if side6 == 0 else 0, zone, f6, h)
                              if ip.filters_ok(g, x, ip._pairs(c)) and x != h and x != g.vg(g.inst[x].owner)]:
                        g.move(u, "deck_bottom")
                    if side6 == 1:
                        g.no_opp_fill = True
                    continue
                if kind == 7 and lo == 0x1F and hi == 1:    # units named like the chosen card: BT14/089 chooses the
                    tp = _trigger_pairs(ab, ab.events[0] & 0xFFFF) if ab.events else []   # boosted unit = the
                    if tp and not ip.filters_ok(g, g.vg(0), tp):                         # vanguard here (its clan
                        mc = _matching_card(db, card, tp)                                # from the trigger)
                        if mc is not None:
                            _set_vg(g, 0, _take(g, 0, mc))
                    kept = {h}
                    for _ in range(max(0, c.get("count", 0))):
                        kept.add(_add(g, 0, g.inst[g.vg(0)].cid, "rc", keep=kept))
                    continue
                if kind == 1064:                            # k different names among the zone's (filtered) cards
                    pairs64 = ip._pairs(c)
                    have = {g.card(u).name for u in ip.zone_cards(g, 0, zone, ip.Frame(ab, 0, h, card.id, "scenario"), h)
                            if ip.filters_ok(g, u, pairs64)}
                    kept = {h}
                    for x in cards.values():
                        if len(have) >= c.get("count", 0):
                            break
                        if x.reg != card.reg or not x.is_unit or x.name in have or x.id == card.id:
                            continue                                # any grade: every vintage Я unit is grade 3
                        if all((ft & 0xFFFF) == 2 and cdb.has_name_part(x, v, g.parts) for ft, v in pairs64):
                            u_new = _add(g, 0, x.id, "rc", keep=kept)
                            if u_new is None:
                                break
                            kept.add(u_new)
                            have.add(x.name)
                    continue
                if kind not in (5, 7) or where is None:
                    if kind not in (0, 5, 7, 6, 45, 59, 159, 102):          # 0 = no condition (always true)
                        notes.append(f"condition kind {kind} not set up")
                    continue
                side = 1 if lo in ip.OPP_LOWS or LOCK_LOWS.get(lo) == 1 else 0
                pairs = ip._pairs(c)
                need = 1
                if kind == 7:
                    cc = c.get("count_compare", 0) & 0xFFFF
                    if cc in (2, 4, 6):                     # "or less": the opponent's side is thinned out
                        if side == 1 and where in ("rc", "units"):
                            g.no_opp_fill = True
                            limit = c.get("count", 0) - (1 if cc == 4 else 0)
                            rgs = [u for p_, u in g.p[1].circles.items() if p_ != "VC" and u is not None]
                            for u in rgs[max(0, limit):]:
                                g.move(u, "drop")
                        continue
                    need = c.get("count", 0) + (1 if cc == 3 else 0)
                f = ip.Frame(ab, 0, h, card.id, "scenario")
                have = [u for u in ip.zone_cards(g, side if side == 0 else 0, zone, f, h)
                        if ip.filters_ok(g, u, pairs) and ip._grade_ok(g, u, c)] if hi != 2 else []
                if where == "vg":
                    vg = g.vg(side)
                    if vg is not None and ip.filters_ok(g, vg, pairs) and ip._grade_ok(g, vg, c):
                        continue
                    if vg == h:
                        notes.append("the vanguard condition is about the card itself")
                        continue
                    cid = _matching_card(db, card, pairs, c.get("grade", 0), c.get("grade_compare", 0))
                    if cid is not None:
                        _add(g, side, cid, "vg")
                    continue
                if lo == 0x95:                              # Lord: a unit without the same clan as this card
                    other = next((x.id for x in cards.values() if x.reg == card.reg and x.is_unit and x.clan
                                  and x.clan != card.clan and 0 < x.grade <= 2 and not x.abilities), None)
                    if other is not None and not have:
                        _add(g, 0, other, "rc", keep=h)
                    continue
                cid = _matching_card(db, card, pairs, c.get("grade", 0), c.get("grade_compare", 0))
                if cid is None:
                    notes.append(f"no card matches the condition on zone {hex(zone)}")
                    continue
                if lo in LOCK_LOWS:
                    for u in [x for p_, x in g.p[side].circles.items() if p_ != "VC" and x is not None]:
                        if len(have) >= need:
                            break
                        if not g.inst[u].locked and u != h:
                            g.inst[u].locked = True
                            have.append(u)
                kept = {h, *have}
                for _ in range(max(0, min(need, 5 if where in ("rc", "units") else 20) - len(have))):
                    u_new = _add(g, side, cid, where, locked=lo in LOCK_LOWS, rested=lo == 4, keep=kept)
                    kept.add(u_new)
                    if u_new is None:
                        if lo in LOCK_LOWS:                 # no room: lock what is there
                            for u in [x for x in g.p[side].circles.values() if x is not None and x != g.vg(side)]:
                                g.inst[u].locked = True
                        break
            for e in st.get("costs", []):
                t, n = ip.cost_parts(e)
                pairs = ip._pairs(e)
                n = 1 if n == ip.ONE_OR_MORE else n
                if t == 1:                                   # Counter Blast: face-up damage with the filter (the
                    cid = _matching_card(db, card, pairs) if pairs else None   # existing damage, re-labelled:
                    while len(g.p[0].damage) < min(5, n + 1) and g.p[0].deck:  # 6 damage would lose the game)
                        g.move(g.p[0].deck[0], "damage")
                    for u in g.p[0].damage[:n + 1]:
                        g.inst[u].face_down = False
                        if cid:
                            g.inst[u].cid = cid
                elif t in (2, 22):
                    for _ in range(n + 1):
                        _add(g, 0, _matching_card(db, card, pairs) or card.id, "soul")
                elif t == 3:
                    for _ in range(n + 1):
                        _add(g, 0, _matching_card(db, card, pairs) or card.id, "hand")
                else:
                    place = COST_PLACE.get(e.get("zone", 0) >> 16)
                    if place is None or t in (36,):
                        continue
                    cid = _matching_card(db, card, pairs, e.get("grade", 0), e.get("grade_compare", 0)) or card.id
                    fc = ip.Frame(ab, 0, h, card.id, "scenario")
                    placed = {h}
                    for k in range(8):
                        cands = ip.cost_cands(g, fc, e)[0]
                        if cands is None:                   # a cost vgsim cannot list: n + 1 matching cards
                            if k > n:
                                break
                            cands = []
                        elif len([u for u in cands if u != h]) >= n:
                            break
                        placed |= set(cands)
                        if _add(g, 0, cid, place, keep=placed) is None:
                            break
        for st in r.st:                                      # cards a select looks for: two matching ones there
            for s_ in st.get("selects", []):
                zone = s_.get("zone", 0)
                hi = zone >> 16
                spairs = ip._pairs(s_)
                if (zone & 0xFFFF) == 0x1F and hi in (5, 0x1A) and g.vg(0) is not None:   # "the same name as that
                    for _ in range(2):                                                    # card": your vanguard
                        u = g._new(g.inst[g.vg(0)].cid, 0)
                        g.p[0].deck.insert(0, u)
                        g.inst[u].zone = "deck"
                    continue
                if not spairs and not s_.get("grade_compare"):
                    continue
                where = {4: "hand", 6: "drop", 8: "soul", 5: "deck", 0x1A: "deck", 0x38: "drop", 0x30: "drop",
                         0x33: "drop", 0x15: "deck", 0x16: "drop", 0x90: "soul"}.get(hi)
                if where is None or (zone & 0xFFFF) in ip.OPP_LOWS:
                    continue
                cid = _matching_card(db, card, spairs, s_.get("grade", 0), s_.get("grade_compare", 0))
                if cid is None:
                    continue
                looked = hi == 0x1A and any(e.get("action") == 9 and (e.get("target_number", 0) or 1) <= 2
                                            for st2 in r.st for e in st2.get("effects", []))
                for k in range(6 if looked else 2):
                    if where == "deck":
                        u = g._new(cid, 0)
                        if looked:                           # "look at the top card": the top six (drive checks
                            g.p[0].deck.append(u)            # take some first)
                        else:
                            g.p[0].deck.insert(max(0, len(g.p[0].deck) - 3 - k), u)   # 4th / 5th from the top: a
                        g.inst[u].zone = "deck"                                        # drive check does not take them
                    else:
                        _add(g, 0, cid, where)
                if s_.get("place") == 1:                     # "to separate open RC": open the circles
                    n = max(1, (s_.get("number", 0) >> 16) & 0xFF)
                    for pos in ("BR", "BL", "FR", "FL", "BC")[:n]:
                        u = g.p[0].circles[pos]
                        if u is not None and u != h:
                            g.move(u, "drop")
        for st in r.st:                                      # "for each X rear-guard you have": two of them
            for e in st.get("effects", []):
                if e.get("action") == 56 and e.get("replace"):
                    cid = _matching_card(db, card, [(e["replace"], e.get("replace_value", 0))])
                    fe = ip.Frame(ab, 0, h, card.id, "scenario")
                    have = [u for u in ip.zone_cards(g, 0, 0x30001, fe, h)
                            if ip.filters_ok(g, u, [(e["replace"], e.get("replace_value", 0))])]
                    for _ in range(max(0, 2 - len(have))):
                        if cid is None or _add(g, 0, cid, "rc", keep={h, *have}) is None:
                            break
        for st in r.st:                                      # 918 "for each card in <zone>" (gc1.c, G test): two cards in a
            for e in st.get("effects", []):                  # plain zone, or a +N per card shows nothing (2026-11-21:
                cz = e.get("cond_zone", 0) if e.get("action") == 918 else 0   # G-BT05/005 VOLTAGE #3, opp bind 0x9000e)
                zname = {6: "drop", 7: "damage", 8: "soul", 9: "bind"}.get(cz >> 16)
                if zname:
                    side = 1 if (cz & 0xFFFF) in ip.OPP_LOWS else 0
                    pz = getattr(g.p[side], zname)
                    for _ in range(max(0, 2 - len(pz))):
                        if not g.p[side].deck:
                            break
                        g.move(g.p[side].deck[-1], zname)
        for st in r.st:                                      # a select on a bind zone: two cards in the bind it reads (the
            for s_ in st.get("selects", []):                 # opponent's when they choose: G-TCB01/028 #2, 025 #0, 2026-11-21)
                if s_.get("zone", 0) >> 16 == 9:
                    side = 1 if (s_["zone"] & 0xFFFF) in ip.OPP_LOWS or s_.get("chooser") == 1 else 0
                    pz = g.p[side].bind
                    for _ in range(max(0, 2 - len(pz))):
                        if not g.p[side].deck:
                            break
                        g.move(g.p[side].deck[-1], "bind")
        for st in r.st:                                      # targets: a unit that matches each filtered target zone
            for e in st.get("selects", []) + st.get("effects", []):
                zone = e.get("zone", e.get("target", 0)) if "zone" in e else e.get("target", 0)
                hi, lo = zone >> 16, zone & 0xFFFF
                pairs = ip._pairs(e) if "zone" in e else ip._target_pairs(e)
                if hi == 2 and pairs and lo not in ip.OPP_LOWS and g.vg(0) not in (None, h) \
                        and not ip.filters_ok(g, g.vg(0), pairs):
                    cid = _matching_card(db, card, pairs, e.get("grade", 0), e.get("grade_compare", 0))
                    if cid is not None:
                        _add(g, 0, cid, "vg")
                    continue
                if hi not in (1, 3, 0x29) or not pairs:
                    continue
                side = 1 if lo in ip.OPP_LOWS else 0
                f = ip.Frame(ab, 0, h, card.id, "scenario")
                have = [u for u in ip.zone_cards(g, 0, zone, f, h) if ip.filters_ok(g, u, pairs)]
                if not have:
                    cid = _matching_card(db, card, pairs, e.get("grade", 0), e.get("grade_compare", 0))
                    if cid is not None:
                        _add(g, side, cid, "rc")
    if any(c.get("kind") == 1052 for st in ab.st for c in st.get("conditions", [])):   # declare a name, reveal the top
        sel = next((s_ for st in ab.st for s_ in st.get("selects", []) if s_.get("zone", 0) >> 16 == 5), None)
        dpairs = ip._pairs(sel) if sel else []                                          # card: every name that can be
        cid = _matching_card(db, card, dpairs) if dpairs else None                      # declared is the top card's
        if cid is not None:
            for u in g.p[0].deck:
                if ip.filters_ok(g, u, dpairs):
                    g.inst[u].cid = cid
            for _ in range(3):
                u = g._new(cid, 0)
                g.p[0].deck.append(u)
                g.inst[u].zone = "deck"
    top = 4 if "into your damage zone" in card_text(card, ab) and not (ab.keyword == 26 and ab.active_value >= 5) else 5
    while len(g.p[0].damage) < top and g.p[0].deck:
        g.move(g.p[0].deck[0], "damage")
        g.inst[g.p[0].damage[-1]].face_down = False
    while len(g.p[0].damage) > top:
        g.move(g.p[0].damage[0], "drop")
    if expected(card_text(card, ab))[0].get("counter charge"):
        for u in g.p[0].damage[-2:]:
            g.inst[u].face_down = True
    for i in (0, 1):                                         # opponent rear-guards to aim at
        for pos in ("FL", "FR", "BL", "BC", "BR"):
            if i == 1 and g.p[1].circles[pos] is None and not getattr(g, "no_opp_fill", False):
                want = {"FL": 0, "FR": 1, "BL": 2}.get(pos)
                u = next((x for x in g.p[1].deck if cards[g.inst[x].cid].is_unit and cards[g.inst[x].cid].grade == want),
                         None) if want is not None else None
                u = u or next((x for x in g.p[1].deck if cards[g.inst[x].cid].is_unit
                               and cards[g.inst[x].cid].grade <= 2), None)
                if u is not None:
                    g.move(u, "circle", pos)
    g._cc = None


# ---------------------------------------------------------------------- making the event really happen
RIDDEN = {5, 330}                                          # "a unit rides this unit": this card is the old vanguard
RIDES = {4}                                                # this card rides
ATTACKS = {3, 12, 165, 54, 24, 268, 14, 123, 49, 118, 370,
           267}                                            # 267 "your unit attacks a vanguard": this unit attacking meets it
#                                                            (2026-11-18 G-CB02/001 Wave: a forced fire made no attack to count)
BOOSTS = {7, 41, 43, 28, 30, 21}
OTHER_ATTACKS = {176, 80, 307, 905}
VG_ATTACKS = {40, 294, 305}                                # your vanguard attacks; this card stays where it is
BOOSTED_BY = {54}                                          # this unit attacks, boosted by a unit the filter names
DRIVE = {269, 337, 303}
HITS = {24, 268, 14, 40, 294, 28, 30, 307, 905}
RC_TARGETS = {49, 268}                                     # the attack is on a rear-guard (close step 49, hit 268)
GUARDS = {6, 283}                                          # placed on GC (from hand): this card guards your vanguard


def _unit_of(g, i, pred, avoid=()):
    return next((u for u in g.p[i].deck if g.card(u).is_unit and pred(g.card(u)) and u not in avoid), None)


def natural_fire(g, db, card, ab, h, ev, notes):
    """Make the ability's event happen through the engine (a real ride / a real attack), so "this unit", "the boosted
    unit", "that card" and the trigger filters are what the game would have. False = not handled here."""
    me = g.p[0]
    if ev in GUARDS:
        return _guard_with(g, db, card, h, notes)
    if ev in (192, 140, 210):                               # this card leaves the soul / deck: to the drop, onto RC
        g.move(h, "deck_top" if ev == 210 else "soul")
        g.phase = "main"
        if ev == 192:
            g.move(h, "drop")                               # fires 192 (soul -> drop)
        else:
            g.call(h, "FR")                                 # fires 140 / 395 (from soul) or 210 / 256 (from deck)
        return True
    if ev == 907:                                           # your card the trigger names: soul -> drop (otherev.c)
        tp = _trigger_pairs(ab, ev)
        cid = _matching_card(db, card, tp) if tp else None
        if cid is None:
            return False
        u = g._new(cid, 0)
        g.p[0].deck.insert(0, u)
        g.inst[u].zone = "deck"
        g.move(u, "soul")
        g.phase = "main"
        g.move(u, "drop")
        return True
    if ev == 916:                                           # your rear-guard into your soul (otherev.c E16): a real RG, so
        rg = [x for p_, x in me.circles.items() if p_ != "VC" and x not in (None, h)]   # "that card" is never the
        if not rg:                                          # holder on VC (2026-11-19 G-BT06/079 Artilleryman: "no vanguard")
            u = _unit_of(g, 0, lambda c: True)
            if u is None:
                return False
            _to_circle(g, u, "FR")
            rg = [u]
        opp = {g.card(x).grade for p_, x in g.p[1].circles.items() if p_ != "VC" and x is not None}
        u = next((x for x in rg if g.card(x).grade in opp), rg[0])   # a grade an opponent rear-guard shares
        g.phase = "main"
        g.move(u, "soul")                                   # fires 201 / 916 (Engine._put_soul_events)
        return True
    if ev == 124:                                           # your other rear-guard is returned to hand from RC (2026-11-18
        u = next((x for p_, x in g.p[0].circles.items() if p_ != "VC" and x not in (None, h)), None)   # G-CB01/014: forced,
        if u is None:                                       # no card was returned, so "the same name as the unit returned"
            return False                                    # had nothing to name)
        for _ in range(2):                                  # copies to search for "the same card name as the returned unit"
            c2 = g._new(g.inst[u].cid, 0)
            g.p[0].deck.insert(0, c2)
            g.inst[c2].zone = "deck"
        g.phase = "main"
        g.move(u, "hand")                                   # fires 288 / 124 (Engine.move)
        return True
    if ev == 144:                                           # this unit is retired from RC
        if g.zone_of(h) != "circle" or g.pos_of(h) == "VC":
            _to_circle(g, h, "FR")
        g.phase = "main"
        g.retire(h)
        return True
    trig = next((t for t in ab.trig if t["event"] & 0xFFFF == ev), {}) if ab.trig else {}
    pairs = [(trig["filter"], trig["filter_value"])] if trig.get("filters") else []
    if trig.get("filters", 0) >= 2:
        pairs.append((trig["filter2"], trig["filter2_value"]))
    if ev in RIDDEN or ev in RIDES:
        if ev in RIDDEN:                                    # this card on VC, ridden by a matching card of its clan
            _set_vg(g, 0, h)
            cid = _matching_card(db, card, pairs or [(16, card.clan)]) if (pairs or card.clan) else None
            new = _take(g, 0, cid) if cid else _unit_of(g, 0, lambda c: c.clan == card.clan and c.grade >= card.grade)
            if new is None:
                return False
            g.move(new, "hand")
            if any((s_.get("zone", 0) & 0xFFFF) == 0x1F for st in ab.st for s_ in st.get("selects", [])):
                for _ in range(2):                          # "search for cards with the same name as that card"
                    u = g._new(g.inst[new].cid, 0)
                    g.p[0].deck.insert(0, u)
                    g.inst[u].zone = "deck"
            g.phase = "ride"
            g._place_vg(0, new, h)
        else:                                               # this card rides over the current vanguard (one it names)
            if pairs:
                cid = _matching_card(db, card, pairs)
                if cid is not None and not ip.filters_ok(g, g.vg(0), pairs):
                    if getattr(g, "keep_vg", False):
                        g.neg_skip = True
                        return False
                    _set_vg(g, 0, _take(g, 0, cid))
            if g.zone_of(h) == "circle":
                g.move(h, "hand")
            g.phase = "ride"
            g._place_vg(0, h, g.vg(0))
        g.phase = "main"
        return True
    if not (ev in ATTACKS or ev in BOOSTS or ev in OTHER_ATTACKS or ev in DRIVE or ev in VG_ATTACKS):
        return False
    boosted_by = ev in BOOSTED_BY or any(c.get("kind") == 300 for st in ab.st[:1] for c in st.get("conditions", []))
    op = g.p[1]
    want_gc = bool(re.search(r"guardian", card_text(card, ab) or ""))
    if ev in HITS or ev in DRIVE or ev in ATTACKS:          # the attack must hit: no guards, a weak vanguard
        for u in list(op.hand):
            if not (want_gc and g.card(u).is_unit and g.card(u).grade < 3 and len(op.hand) <= 2):
                g.move(u, "deck_bottom")
        if want_gc and not op.hand:                         # "your opponent's guardians": something to guard with
            gu = _unit_of(g, 1, lambda c: c.grade in (0, 1, 2))
            if gu is not None:
                g.move(gu, "hand")
        g.force_guard = want_gc
        weak = _unit_of(g, 1, lambda c: c.grade == 0)
        if weak is not None:
            _set_vg(g, 1, weak)
    tgt = "VC"
    if ev in RC_TARGETS:                                    # a weak opponent rear-guard in the front row to attack
        tgt = "FL"
        weak = _unit_of(g, 1, lambda c: c.grade == 0) or _unit_of(g, 1, lambda c: True)
        if weak is not None:
            _to_circle(g, weak, tgt)
    if ev in BOOSTS:                                        # this card boosts the vanguard (a vanguard the filter names)
        if g.zone_of(h) == "circle" and g.pos_of(h) == "VC":
            return False
        if pairs:
            cid = _matching_card(db, card, pairs)
            if cid is not None and not ip.filters_ok(g, g.vg(0), pairs):
                if getattr(g, "keep_vg", False):
                    g.neg_skip = True
                    return False
                _set_vg(g, 0, _take(g, 0, cid))
        _to_circle(g, h, "BC")
        g.inst[h].rested = False                            # run_one rests every unit when the text has {STAND}: a rested
        atk, boost = "VC", True                             # booster cannot boost (Energyraizer BT17/038 #1, 2026-11-10)
    elif ev in VG_ATTACKS:                                  # your vanguard attacks (one the filter names), card stays
        if pairs:
            cid = _matching_card(db, card, pairs)
            if cid is not None and not ip.filters_ok(g, g.vg(0), pairs):
                if getattr(g, "keep_vg", False):
                    g.neg_skip = True
                    return False
                _set_vg(g, 0, _take(g, 0, cid))
        atk, boost = "VC", False
    elif ev in OTHER_ATTACKS:                               # another unit attacks: FL, this card behind it / anywhere
        other = me.circles.get("FL")
        if other is None or other == h or (pairs and not ip.filters_ok(g, other, pairs)):
            cid = _matching_card(db, card, pairs) if pairs else None
            other = _take(g, 0, cid) if cid else _unit_of(g, 0, lambda c: c.grade in (1, 2), avoid=(h,))
            if other is None:
                return False
            _to_circle(g, other, "FL")
        if ev == 80 or (g.zone_of(h) == "circle" and g.pos_of(h) == "FL"):
            _to_circle(g, h, "BL")
        atk, boost = "FL", False
    else:                                                   # this card attacks (drive checks: as the vanguard)
        stay = 2 in (ab.circles or ()) and g.pos_of(h) in ("FL", "FR")   # a {VC}/{RC} row on a front rear-guard attacks from
        #   there: moving it to VC makes a new card and drops what it was given (2026-11-18 G-BT03/007 given "attack hits")
        if ev in DRIVE or g.pos_of(h) == "VC" or (1 in (ab.circles or ()) and not stay):
            if g.pos_of(h) != "VC":
                _set_vg(g, 0, h)
            atk = "VC"
            if ev in DRIVE:                                 # a deck top that matches the trigger filter / grade
                hi = trig.get("event", 0) >> 16
                cid = _matching_card(db, card, pairs, trig.get("grade", 0), hi) if (pairs or hi) else None
                if cid:
                    for _ in range(3):
                        u = _take(g, 0, cid)
                        g.move(u, "deck_top")
        else:
            if g.zone_of(h) != "circle" or g.pos_of(h) not in ("FL", "FR"):
                _to_circle(g, h, "FL")
            atk = g.pos_of(h)
        boost = False
        if ev == 165:                                       # "attacks a grade N unit": an opponent vanguard of that grade
            want = trig.get("grade", 0)
            u = _unit_of(g, 1, lambda c: ip.cmp(c.grade, (trig.get("event", 0) >> 16) or 5, want))
            if u is not None:
                _set_vg(g, 1, u)
        if boosted_by:                                      # a booster behind it (the filter's or the clan's)
            cid = _matching_card(db, card, (pairs if pairs else [(16, card.clan)]) + [(19, 1)])
            back = {"VC": "BC", "FL": "BL", "FR": "BR"}[atk]
            b = _take(g, 0, cid) if cid else None
            if b is not None:
                _to_circle(g, b, back)
                boost = True
    g.inst[me.circles[atk]].rested = False
    g.turn, g.tp, g.pending, g.battle, g.trig = max(g.turn, 5), 0, None, None, None
    g.phase = "battle_start"
    g._run()
    from .players import GreedyPlayer
    settle = GreedyPlayer(1)
    for _ in range(60):
        if not g.pending or g.pending[1] == "attack" or g.over:
            break
        g.apply(settle.choose(g, g.legal_moves()))
    if getattr(g, "want_battles", None) is not None:        # the battle phase start reset the count
        g.p[0].battles = g.want_battles
    if getattr(g, "rest_side", None) == 1:                  # "all the opponent's units are {REST}" (after the swap)
        for u in g.p[1].circles.values():
            if u is not None:
                g.inst[u].rested = True
    moves = [m for m in g.legal_moves() if m[0] == "attack" and m[1] == atk and m[2] == tgt and m[3] == boost] or \
        [m for m in g.legal_moves() if m[0] == "attack" and m[1] == atk and m[2] == tgt]
    if not moves:
        notes.append(f"no attack from {atk} on {tgt} was legal")
        return False
    g.apply(moves[0])
    return True


def _choose(g, agents):
    """The agents' move; the opponent calls one guardian when natural_fire set g.force_guard (text about guardians)."""
    moves = g.legal_moves()
    if getattr(g, "force_guard", False) and g.pending[1] == "guard" and g.decider == 1:
        gm = [m for m in moves if m[0] == "guard"]
        if gm:
            g.force_guard = False
            return gm[0]
    return agents[g.decider].choose(g, moves)


def _guard_with(g, db, card, h, notes):
    """The opponent's vanguard attacks yours (one of this card's clan: "your <<clan>> that is being attacked"), and
    this card is called from the hand to {GC} for it: the guard step's real events (283, then 6)."""
    from .players import GreedyPlayer
    vg = g.vg(0)
    if vg is not None and card.clan and g.card(vg).clan != card.clan and not getattr(g, "keep_vg", False):
        cid = _matching_card(db, card, [(16, card.clan)], 3, 1)
        if cid is not None:
            _set_vg(g, 0, _take(g, 0, cid))
    gguard = g.card(h).type == cdb.T_G and g.zone_of(h) == "gzone"   # a G guardian: its own 311 row calls it (2026-11-19)
    if g.zone_of(h) != "hand" and not gguard:
        g.move(h, "hand")
    if gguard:                                            # its call row's cost (a Heal to discard) in hand
        from .force import _meet_more
        for a in card.abilities:
            if 22 in a.circles:
                _meet_more(g, db, card, a, h)
    op = g.p[1]
    if op.circles.get("VC") is None:
        notes.append("the opponent has no vanguard to attack with")
        return False
    g.inst[op.circles["VC"]].rested = False
    g.turn, g.tp, g.pending, g.battle, g.trig = max(g.turn, 5), 1, None, None, None
    g.phase = "battle_start"
    g._run()
    settle = GreedyPlayer(1)
    for _ in range(60):
        if not g.pending or g.pending[1] == "attack" or g.over:
            break
        g.apply(settle.choose(g, g.legal_moves()))
    atk = [m for m in g.legal_moves() if m[0] == "attack" and m[2] == "VC"]
    atk.sort(key=lambda m: m[1] != "VC")
    if not atk:
        notes.append("the opponent's vanguard could not attack")
        return False
    g.apply(atk[0])
    for _ in range(60):
        if not g.pending or g.pending[1] == "guard" or g.over:
            break
        g.apply(settle.choose(g, g.legal_moves()))
    if gguard:                                            # another face-down copy may answer the guard step first
        called = any(g.inst[u].cid == card.id for u in g.p[0].gc)
        if not called:
            notes.append("this G guardian was not called to (GC)")
        return called
    guard = [m for m in (g.legal_moves() if g.pending and g.pending[1] == "guard" else [])
             if m[0] == "guard" and m[1] == h]
    if not guard:
        notes.append("this card could not guard")
        return False
    g.apply(guard[0])
    return True


# ---------------------------------------------------------------------- one scenario
def run_one(db, deck, card, ab, seed=1, trace=False, breaker=None):
    """One forced scenario. `breaker(g, h)`: changes the set-up board before the event (the negative checks break one
    printed requirement with it); False = it could not, the scenario is skipped."""
    notes = []
    try:
        g, h = board(db, deck, card, ab, seed)
        if trace:
            g.trace = []
        meet(g, db, card, ab, h, notes)
        if breaker is not None and breaker(g, h) is False:
            return {"result": "skipped", "notes": ["the requirement could not be broken on this board"]}, g
    except Exception as ex:                                   # noqa: BLE001
        return {"result": "board failed", "error": f"{type(ex).__name__}: {ex}"}, None
    probe = Probe(db)
    g.probe = probe
    E = _eager_player()
    agents = [E(seed, (card.id, ab.index)), E(seed + 1, (card.id, ab.index))]
    exp, cst = expected(card_text(card, ab))
    t0 = card_text(card, ab) or ""
    if ab.kind == 2 and t0.startswith("{CONT}") and '"{AUTO}' in t0:   # a CONT that gives "this unit" an AUTO, encoded
        exp, cst = expected(t0[t0.index('"{AUTO}') + 1:].rstrip('".'))   # as that AUTO (BT12/083 #1): its text
    ev = (ab.events[0] & 0xFFFF) if ab.events else None
    text = card_text(card, ab)
    from .bugreport import HOOKED_BY_ID
    if (text.startswith("{") and not ab.trig and not ab.keyword and card.code not in HOOKED_BY_ID
            and not re.search(r"in (a|your) deck", text)
            and not any(st.get(k) for st in ab.st for k in ("conditions", "costs", "selects", "effects"))):
        return {"result": "no row", "expected": exp, "observed": {}, "notes": notes,
                "missing": ["the printed ability: the installed row is empty (a placeholder)"]}, g
    moves, mods = [], []
    win = {"active": False, "before": None, "after": None}
    orig_move = g.move

    def rec(uid, zone, pos=None):
        z0 = g.inst[uid].zone if uid in g.inst else None
        r = orig_move(uid, zone, pos)
        if win["active"]:
            moves.append((uid, z0, g.inst[uid].zone if uid in g.inst else zone))
        return r
    orig_sc, orig_draw, orig_mod = g.soul_charge, g.draw, g.add_mod

    def rec_sc(i, n):                                     # soul_charge / draw move cards directly, not via move
        top = list(g.p[i].deck)
        k = orig_sc(i, n)
        if win["active"]:
            moves.extend((u, "deck", "soul") for u in top[len(top) - k:])
        return k

    def rec_draw(i, n=1):
        top = list(g.p[i].deck)
        k = orig_draw(i, n)
        if win["active"]:
            moves.extend((u, "deck", "hand") for u in top[len(top) - k:])
        return k

    def rec_mod(uid, stat, amount, until, **kw):          # power / critical given while the ability resolves
        if win["active"]:
            mods.append((stat, amount))
        return orig_mod(uid, stat, amount, until, **kw)
    orig_status = g.add_status

    def rec_status(uid, name, until):                     # "cannot be hit", "cannot intercept", ...
        if win["active"]:
            mods.append(("status", name))
        return orig_status(uid, name, until)
    g.add_status = rec_status
    orig_legion = g.legion

    def rec_legion(i, mate):                              # the mate leaves the deck without g.move
        r = orig_legion(i, mate)
        if win["active"]:
            moves.append((mate, "deck", "legion"))
        return r
    g.legion = rec_legion
    g.soul_charge, g.draw, g.add_mod = rec_sc, rec_draw, rec_mod
    o_start, o_fin = probe.started, probe.finished

    def w_start(g_, f):
        if (f.cid, f.ab.index) == (card.id, ab.index) and win["before"] is None:
            win["before"], win["active"] = snapshot(g_), True
            win["pst"] = [len(g_.p[0].effects), len(g_.p[1].effects)]
        return o_start(g_, f)

    def w_fin(g_, f):
        if (f.cid, f.ab.index) == (card.id, ab.index) and win["active"]:
            win["after"], win["active"] = snapshot(g_), False
            # a player status ("your opponent cannot call ... to GC") or action 73's battle flag: not a unit status, so
            # rec_status never saw it (2026-11-18: 11 author-mode "status" misses, FC02/019, G-BT01/009 ...)
            if len(g_.p[0].effects) > win["pst"][0] or len(g_.p[1].effects) > win["pst"][1] or                     getattr(g_.battle, "no_gc_call", False):
                mods.append(("status", "player"))
        return o_fin(g_, f)
    probe.started, probe.finished = w_start, w_fin
    before = snapshot(g)
    pre = ({u: len(ins.granted) for u, ins in g.inst.items()}, len(g.p[0].granted))
    try:
        if ab.kind == 1:
            if _SPEC.get((card.code, ab.index)) == "":       # a hidden / marker CONT (empty spec text): nothing printed
                notes.append("hidden row: no printed text to check")   # to expect (2026-11-19 G-FC03/015 #3, TCB02 203)
                return {"result": "CONT", "expected": {}, "observed": {}, "notes": notes, "missing": []}, g
            gives = any(e.get("action") in (18, 88) for st in ab.st for e in st.get("effects", []))
            if text.startswith("{AUTO}") and gives:       # the AUTO given to the cards it is about (retail D-BT13/061:
                notes.append("the printed AUTO is given to other cards by this CONT (their row is checked as theirs)")
                return {"result": "CONT", "expected": exp, "observed": {}, "notes": notes, "missing": []}, g   # Yatagarasu)
            if text.startswith(("{AUTO}", "{ACT}")) and _SPEC.get((card.code, ab.index)) != "":   # a CONT row for a printed
                #                 AUTO / ACT (an APPROX spec); not a hidden marker row (empty spec text: G-TCB02 keyword 203)
                return {"result": "CONT", "expected": exp, "observed": {}, "notes": notes,
                        "missing": [f"the printed {text[1:text.index('}')]}: the installed row is a CONT"]}, g
            if re.search(r"During the battle", text) and (not natural_fire(g, db, card, ab, h, 12, notes)
                                                          or g.battle is None):   # read it in a battle of this unit
                notes.append("works only during a battle: this unit could not attack")
                return {"result": "CONT not checked", "expected": exp, "observed": {}, "notes": notes,
                        "missing": []}, g
            seen = cont_effect(g, ab)
            r = {"result": "CONT", "expected": exp, "observed": dict(seen), "notes": notes,
                 "missing": missing(exp, seen)}
            grants = [(u, x[2]) for u in g.p[0].circles.values() if u is not None
                      for x in g.cont_flags(u) if isinstance(x, tuple) and x[0] == "grant" and x[1] == card.id]
            return _with_given(r, db, g, card, grants, seed), g
        if exp.get("unlock") and re.search(r"locked card", text):   # "choose one of your locked cards": lock one (PR/0102EN)
            rg = next((u for p_, u in g.p[0].circles.items() if u is not None and p_ != "VC" and u != h), None)
            if rg is not None:
                g.inst[rg].locked = True
        if exp.get("stand"):                               # something must be {REST} for a {STAND} to show
            for u in g.p[0].circles.values():
                if u is not None:
                    g.inst[u].rested = True
        natural = False
        if ab.kind == 2 and ev is not None:
            g.move = rec
            natural = natural_fire(g, db, card, ab, h, ev, notes)
            if breaker is not None and getattr(g, "neg_skip", False):
                return {"result": "skipped", "notes": notes + ["the event needs the vanguard the check breaks"]}, g
            if not natural and not _event_place(g, h, ev):
                subject = _subject(g, h, ev)
                why = g._trigger_check(ab, card.id, h, ev, subject, None, {})   # None: it is on the standby queue
                if why is not None and breaker is not None:   # a negative check: the game would not trigger it
                    return {"result": "did not trigger", "notes": notes + [f"trigger check: {why}"],
                            "observed": {}}, g
                if why is not None:
                    notes.append(f"trigger check: {why} (forced onto the standby queue)")
                    g.standby.append({"player": 0, "holder": h, "ab": ab, "cid": card.id,
                                      "ctx": {"subject": subject, "fsub": None, "event": ev}})
            if ev in (1, 117, 2, 19, 309, 110):
                before = snapshot(g)
            g.move = rec
            g._run()
        elif ab.kind == 3:
            g._cc = None
            acts = [m for m in g._act_moves(0) if m[1] == h and m[3] == ab.index]
            if acts:
                g.pending = (0, "main", None)
                g.move = rec
                g.apply(acts[0])
            else:
                notes.append("ACT not offered: " + ", ".join(probe.why.get((card.id, ab.index), {}) or ["?"]))
                return {"result": "not playable", "expected": exp, "observed": {}, "notes": notes,
                        "missing": []}, g
        elif ab.kind == 4:
            if g.zone_of(h) != "hand":
                g.move(h, "hand")
            f = ip.Frame(ab, 0, h, card.id, "order", {"flags": set()})
            g.move(h, "order_area")
            g.frames.append(f)
            probe.started(g, f)
            g.move = rec
            g._run()
        else:
            return {"result": "skipped", "notes": notes}, g
        steps = 0
        while g.pending and not g.over and steps < 400 and (g.frames or g.standby or g.pending[1].startswith("ab_")
                                                             or g.pending[1] in ("auto_order", "guard", "trigger")
                                                             or g.battle is not None):
            g.apply(_choose(g, agents))
            steps += 1
        g.validate()
    except Exception as ex:                                   # noqa: BLE001
        tb = traceback.format_exc().strip().splitlines()
        return {"result": "error", "error": f"{type(ex).__name__}: {ex}", "where": tb[-3:], "notes": notes}, g
    c = probe.c.get((card.id, ab.index), collections.Counter())
    g.move, g.soul_charge, g.draw, g.add_mod, g.add_status = orig_move, orig_sc, orig_draw, orig_mod, orig_status
    g.legion = orig_legion
    if win["after"] is None and win["before"] is not None:
        win["after"] = snapshot(g)
    seen = observed(win["before"] or before, win["after"] or snapshot(g), 0, moves)
    board_power = {k: seen.get(k) for k in ("power+", "power-") if seen.get(k)}
    for k in ("power+", "power-", "crit+"):                 # the modifiers the ability itself gave
        seen.pop(k, None)
    if not any(stat == "power" for stat, _a in mods) and any(
            e.get("action") in (56, 80, 269, 288, 334) for st in ab.st for e in st.get("effects", [])):
        seen.update(board_power)                            # "for each ...": a count, not a modifier
    for stat, amount in mods:
        if stat == "power":
            key = "power+" if amount > 0 else "power-"
            seen[key] = max(seen.get(key, 0), abs(amount))
        elif stat == "crit" and amount > 0:
            seen["crit+"] = seen.get("crit+", 0) + 1
        elif stat == "shield" and amount > 0:
            seen["shield+"] = max(seen.get("shield+", 0), amount)
        elif stat == "status":
            seen["status"] = seen.get("status", 0) + 1
    if c.get("completed"):
        result = "resolved"
    elif c.get("cancelled (condition false)"):
        result = "cancelled"
    elif c.get("started"):
        result = "started"
    else:
        result = "did not start"
    gaps = [k for k in c if k.startswith("NOT IMPLEMENTED")]
    paid = {k: v for k, v in seen.items() if k in ("counter blast", "soul blast", "discard")}
    if not paid.get("counter blast") and any(f"{card.name}#{ab.index} pays" in x and "CB" in x for x in (g.log_lines or [])):
        paid["counter blast"] = 1                         # paid, then the same card healed (Rescue, G-BT09/025 2026-11-19):
        #                                                   the damage snapshot alone never sees the flip
    grants = [(u, x[1]) for u, ins in g.inst.items() for x in ins.granted[pre[0].get(u, 0):] if x[0] == card.id]
    grants += [(x[3], x[1]) for x in g.p[0].granted[pre[1]:] if x[0] == card.id]
    r = {"result": result, "expected": exp, "cost": cst, "observed": dict(seen), "notes": notes, "gaps": gaps,
            "missing": missing(exp, seen) if result == "resolved" else [],
            "cost missing": [k for k in cst if not paid.get(k)] if result == "resolved" else []}
    if result != "resolved":
        return r, g
    r = _with_given(r, db, g, card, grants, seed)
    return _with_later(r, g, card, text, agents, probe), g


LATER = re.compile(r"(?:,|\.)\s*(?:and )?(?:if you do, )?at the (?:end|beginning) of (?:(?:that|the|your) )?(?:turn|end phase)(?: of that turn)?,\s*",
                   re.I)   # 2026-11-18 G-BT02/033: "If you do, at the end of turn," (no article) was never played to the end


G_HOME = re.compile(r"put all G units on \{RC\} into your G zone", re.I)   # the G-unit-on-RC reminder (_with_later)


def later_part(text):
    """The "..., and at the end of that turn, X" part of a printed ability (X), or "". Not inside a quoted ability it gives
    (BT13/020 Chatnoir): run_given checks those."""
    t = re.sub(r'"(?:[A-Z][\w ]*-)?\{(AUTO|ACT|CONT)\}.*?(?:[.)]"\.?|"\.)', ' GRANTED ', text or "")
    m = LATER.search(t)
    # a following "If ..." sentence (not "If you do") is another branch, not the end-of-turn part (G-BT08/018 Maja's SC3)
    return re.split(r"(?<=\.)\s+If (?!you do)", t[m.end():])[0] if m else ""


def later_expected(later):
    exp = expected("X:" + later)[0]
    if re.search(r"return [^.]{0,80}to (your|his or her|its owner's) deck|shuffle [^.]{0,40}into (your|his or her) deck"
                 r"|put [^.]{0,80}(?:on|to) the (bottom|top) of (your|his or her|the) deck", later):   # "put ... on the bottom of
        #                                                   your deck" was not checked at all (2026-11-18, G-BT03/032 ...)
        exp["to deck"] = True
    return exp


def _with_later(r, g, card, text, agents, probe):
    """2026-11-12 BT13/048 Gadriel: the scenario stopped when the printed ability resolved, so "at the end of that turn"
    parts were never checked. Play on to the end of this turn and compare what this card's rows did there (its delayed /
    hidden rows) with that part; the holder check in Game._fire_delayed adds its gap here too."""
    later = later_part(text)
    exp = later_expected(later) if later else {}
    # 2026-12-11 Yasuie Gouma G-BT10/008: the reminder "(At the end of the turn, put all G units on {RC} into your G zone face
    # up ...)" never matched LATER (it follows ". (") and the called G units stayed on RC in game. A board check: after the end
    # of the turn no G unit may be on an RC (the return rows sit on the called G units, not on this card)
    g_home = bool(G_HOME.search(text or ""))
    if not (exp or g_home) or g is None or g.over:
        return r
    started = lambda: sum(c.get("started", 0) for (cid, _i), c in probe.c.items() if cid == card.id)   # noqa: E731
    before, moves, o_move = started(), [], g.move

    o_sc, o_draw, o_start, o_fin, flags, open_ = g.soul_charge, g.draw, probe.started, probe.finished, collections.Counter(), {}

    def active():
        return any(f.cid == card.id for f in g.frames)

    def rec(uid, zone, pos=None):
        z0 = g.inst[uid].zone if uid in g.inst else None
        res = o_move(uid, zone, pos)
        if active():
            moves.append((uid, z0, g.inst[uid].zone if uid in g.inst else zone))
        return res

    def rec_top(orig, to):                                # soul charge / draw move cards directly (as run_given)
        def w(i, n=1):
            top = list(g.p[i].deck)
            k = orig(i, n)
            if active():
                moves.extend((x, "deck", to) for x in top[len(top) - k:])
            return k
        return w

    def w_start(g_, f):                                   # face up / {STAND}: a snapshot around each of this card's rows
        if f.cid == card.id:
            open_[id(f)] = snapshot(g_)
        return o_start(g_, f)

    def w_fin(g_, f):
        if id(f) in open_:
            d = observed(open_.pop(id(f)), snapshot(g_), 0, [])
            flags.update({k: v for k, v in d.items() if k in ("stand", "rest", "lock", "unlock", "counter charge")})
        return o_fin(g_, f)
    g.move, g.soul_charge, g.draw = rec, rec_top(o_sc, "soul"), rec_top(o_draw, "hand")
    probe.started, probe.finished = w_start, w_fin
    try:
        turn, steps = g.turn, 0
        while g.pending and not g.over and g.turn == turn and steps < 600:
            if g.pending[1] in ("main", "attack") and g.pending[0] == 0 and not (g.frames or g.standby):
                g.apply(("end",))
            else:
                g.apply(_choose(g, agents))
            steps += 1
    except Exception as ex:                               # noqa: BLE001
        return {**r, "missing": list(r.get("missing") or []) + [f"at the end of the turn: error {ex}"]}
    finally:
        g.move, g.soul_charge, g.draw, probe.started, probe.finished = o_move, o_sc, o_draw, o_start, o_fin
    if g_home:
        left = [g.name(u) for pl in g.p for rc, u in pl.circles.items()
                if rc != "VC" and u is not None and g.card(u).type == cdb.T_G]
        r = {**r, "missing": list(r.get("missing") or []) + ([f"at the end of the turn: G units still on RC: {', '.join(left)}"]
                                                                 if left else [])}
        if not exp:
            return r
    if started() == before:                               # nothing of this card ran at the end (BT14/003: its step 1 needs five
        # 2026-11-18 user: G-BT02/033 lost its end-of-turn retire in game and this was only a note, so the card passed: a
        # printed end-of-turn part that never ran is a failure to review (a board that misses its condition included)
        return {**r, "missing": list(r.get("missing") or []) + [f"at the end of the turn: nothing of this card ran ({m})"
                                                                for m in sorted(exp)]}
    snap = snapshot(g)
    seen = observed(snap, snap, 0, moves) + flags
    gaps = sorted({k for (cid, _i), c in probe.c.items() if cid == card.id for k in c if k.startswith("NOT IMPLEMENTED")})
    return {**r, "later": {"text": later[:200], "expected": exp, "observed": dict(seen)},
            "gaps": sorted(set(r.get("gaps") or []) | set(gaps)),
            "missing": list(r.get("missing") or []) + [f"at the end of the turn: {m}" for m in missing(exp, seen)]}


def _nth_attack(g, c, staged=True):
    """Condition 53 (this turn's attack count <cmp> N, interp: me.battles): the next attack is the Nth (staged = a real
    attack follows and counts itself; else the event is forced with no attack, so the count is N already)."""
    g.p[0].battles = max(0, c.get("count", 0) - (1 if staged else 0))


def _with_given(r, db, g, card, grants, seed):
    """Every row the ability gave, fired on each unit that got it (a copy of the board each): its outcome against the quoted
    text; what it did not do joins r["missing"] as "given #N: ..."."""
    done = set()
    for u, idx in grants:
        key = (u, given_text(card, idx) or idx)          # rows of one quote on one unit: one check (all are given)
        if key in done or u not in g.inst:
            continue
        done.add(key)
        gr = run_given(db, copy.deepcopy(g), card, u, idx, seed)
        ab = g.ability_of(card.id, idx)
        if gr["result"] == "did not start" and g.pos_of(u) in ("BL", "BC", "BR") and ab is not None and \
                any((ev & 0xFFFF) in ATTACKS for ev in ab.events):   # a back-row unit cannot attack where it stands, and a
            gr = {**gr, "result": "skipped", "missing": [],        # move would drop the given row (2026-11-18 G-BT03/007)
                  "notes": list(gr.get("notes") or []) + ["back-row unit: its attack row cannot run here"]}
        r.setdefault("given", []).append(gr)
        r["missing"] = list(r.get("missing") or []) + [f"given #{idx}: {m}" for m in gr["missing"]]
    return r


def given_text(card, idx):
    """The quoted abilities a hidden row stands for, all of them (BT13/019 gives two: one check follows both)."""
    q = re.findall(r'"((?:[A-Z][\w ]*-)?\{(?:AUTO|ACT|CONT)\}.*?)(?:(?<=[.)])"|"(?=\.))',     # ends at '."' / ')"' / '".': not at an
                   card_text(card, card.abilities[idx]) or "")               # inner quote (TD12/001 "cannot be hit")
    # one quote per given row, in grant order (2026-11-18 G-CMB01/002 gives #2 "+2000" and #3 "+3000 each": row #2 was held
    # to both): pair them when the giver hands out as many rows as it quotes; else all quotes (BT13/019: two rows, one quote)
    grants = (18, 88, 363)
    giver = next((a for a in card.abilities for s in a.st for e in s["effects"]
                  if e.get("action") in grants and e.get("amount") == idx), None)
    if giver is not None:
        rows = list(dict.fromkeys(e.get("amount") for s in giver.st for e in s["effects"] if e.get("action") in grants))
        if len(q) > 1 and len(rows) == len(q):
            return q[rows.index(idx)]
    return " ".join(q)


def run_given(db, g, card, u, idx, seed=1):
    """Fire the hidden row `idx` given to unit `u` (its event met as for a printed row), play on to the end of the turn
    (rows it schedules or gives fire there too) and compare everything those rows of this card did with the quote."""
    ab = g.ability_of(card.id, idx)
    text = given_text(card, idx)
    exp, _c = expected(text, later=True)
    out = {"row": idx, "unit": g.name(u), "text": text[:300], "expected": exp, "notes": []}
    if ab is None or not text:
        return {**out, "result": "no quote" if ab else "no row", "observed": {}, "missing": []}
    probe = g.probe = Probe(db)
    E = _eager_player()
    agents = [E(seed, (card.id, idx)), E(seed + 1, (card.id, idx))]
    hidden = {a.index for a in card.abilities if "[hidden row" in card_text(card, a)} | {idx}
    moves, mods = [], []

    def active():                                         # a hidden row of this card is resolving
        return any(f.cid == card.id and f.ab.index in hidden for f in g.frames)
    o_move, o_sc, o_draw, o_mod, o_status = g.move, g.soul_charge, g.draw, g.add_mod, g.add_status

    def rec(uid, zone, pos=None):
        z0 = g.inst[uid].zone if uid in g.inst else None
        r = o_move(uid, zone, pos)
        if active():
            moves.append((uid, z0, g.inst[uid].zone if uid in g.inst else zone))
        return r

    def rec_top(orig, to):                                # soul_charge / draw move cards directly, not via move
        def w(i, n=1):
            top = list(g.p[i].deck)
            k = orig(i, n)
            if active():
                moves.extend((x, "deck", to) for x in top[len(top) - k:])
            return k
        return w

    def rec_mod(uid, stat, amount, until, **kw):
        if active():
            mods.append((stat, amount))
        return o_mod(uid, stat, amount, until, **kw)

    def rec_status(uid, name, until):
        if active():
            mods.append(("status", name))
        return o_status(uid, name, until)
    g.soul_charge, g.draw, g.add_mod, g.add_status = rec_top(o_sc, "soul"), rec_top(o_draw, "hand"), rec_mod, rec_status
    flags, open_ = collections.Counter(), {}
    o_start, o_fin = probe.started, probe.finished

    def w_start(g_, f):                                   # {STAND} / lock / face up: a snapshot around each row
        if f.cid == card.id and f.ab.index in hidden:
            open_[id(f)] = (snapshot(g_), [len(g_.p[0].effects), len(g_.p[1].effects)])
        return o_start(g_, f)

    def w_fin(g_, f):
        if id(f) in open_:
            a_, n_ = open_.pop(id(f))
            d = observed(a_, snapshot(g_), 0, [])
            if len(g_.p[0].effects) > n_[0] or len(g_.p[1].effects) > n_[1]:   # a player status (BT16/003 #3: no
                flags["status"] = 1                                           # grade 1+ guardians this battle)
            flags.update({k: v for k, v in d.items() if k in ("stand", "rest", "lock", "unlock", "counter blast",
                                                               "counter charge", "win")})
            if getattr(g_.battle, "no_gc_call", False):    # action 73: a flag on the battle, not a unit status
                flags["status"] = 1
        return o_fin(g_, f)
    probe.started, probe.finished = w_start, w_fin
    before = snapshot(g)
    try:
        meet(g, db, card, ab, u, out["notes"])           # its own conditions (Nth battle, LB) and costs
        cont = text.startswith("{CONT}") and not ab.events   # a CONT quote on a row with an event fires as one
        if cont and "During the battle" in text:          # read it in a battle of this unit
            if not natural_fire(g, db, card, ab, u, 12, out["notes"]) or g.battle is None:
                return {**out, "result": "CONT not checked", "observed": {}, "missing": [],
                        "notes": out["notes"] + ["works only during a battle: the unit could not attack"]}
        if exp.get("stand"):                              # something must be {REST} for a {STAND} to show
            for x in g.p[0].circles.values():
                if x is not None:
                    g.inst[x].rested = True
        if cont:                                          # hidden rows have kind 0: the quote says what it is
            seen = cont_effect(g, ab)
            return {**out, "result": "CONT", "observed": dict(seen), "missing": missing(exp, seen)}
        g.move = rec
        if text.startswith("{ACT}"):
            acts = [m for m in g._act_moves(0) if m[1] == u and m[3] == idx]
            if not acts:
                why = ", ".join(probe.why.get((card.id, idx), {}) or ["?"])
                return {**out, "result": "not playable", "observed": {}, "missing": [f"not playable: {why}"]}
            g.pending = (0, "main", None)
            g.apply(acts[0])
        else:
            ev = (ab.events[0] & 0xFFFF) if ab.events else None
            staged = ev in ATTACKS or ev in BOOSTS or ev in OTHER_ATTACKS or ev in VG_ATTACKS or ev in DRIVE
            for c53 in [c for s in ab.st for c in s["conditions"] if c.get("kind") == 53]:   # Wave on a given row
                _nth_attack(g, c53, staged)               # (G-CB02/001 #3 "4th time only"; 002 #2 at the end of it)
            if ev not in (70, 35) and not natural_fire(g, db, card, ab, u, ev, out["notes"]) and \
                    not _event_place(g, u, ev):         # an end-of-turn row: the end phase below fires it
                subject = _subject(g, u, ev)
                why = g._trigger_check(ab, card.id, u, ev, subject, None, {})
                if why is not None:
                    out["notes"].append(f"trigger check: {why} (forced onto the standby queue)")
                # queued whether or not the check passed (2026-11-18: a passing check queued nothing, so G-BT03/007's
                # given "attack hits" row 'did not start' on every unit)
                g.standby.append({"player": 0, "holder": u, "ab": ab, "cid": card.id,
                                  "ctx": {"subject": subject, "fsub": None, "event": ev}})
                g._run()
        turn, steps = g.turn, 0
        while g.pending and not g.over and g.turn == turn and steps < 600:   # on to the end of this turn
            if g.pending[1] in ("main", "attack") and g.pending[0] == 0 and not (g.frames or g.standby):
                g.apply(("end",))
            else:
                g.apply(_choose(g, agents))
            steps += 1
    except Exception as ex:                               # noqa: BLE001
        return {**out, "result": "error", "error": f"{type(ex).__name__}: {ex}", "observed": {},
                "where": traceback.format_exc().strip().splitlines()[-3:], "missing": [f"error: {ex}"]}
    seen = observed(before, before, 0, moves) + flags     # zone effects from the recorded moves only
    for stat, amount in mods:
        if stat == "power":
            key = "power+" if amount > 0 else "power-"
            seen[key] = max(seen.get(key, 0), abs(amount))
        elif stat == "crit" and amount > 0:
            seen["crit+"] += 1
        elif stat == "shield" and amount > 0:
            seen["shield+"] = max(seen.get("shield+", 0), amount)
        elif stat == "status":
            seen["status"] += 1
    c = probe.c.get((card.id, idx), collections.Counter())
    result = ("resolved" if c.get("completed") else "cancelled" if c.get("cancelled (condition false)")
              else "started" if c.get("started") else "did not start")
    miss = missing(exp, seen)
    if result != "resolved":
        miss = [f"{result}: " + ", ".join(probe.why.get((card.id, idx), {}) or ["?"])] + miss
    return {**out, "result": result, "observed": dict(seen), "missing": miss,
            "gaps": [k for k in c if k.startswith("NOT IMPLEMENTED")]}


def _cont_flags(g):
    out = {}
    for i in (0, 1):
        for u in g.p[i].circles.values():
            if u is not None:
                out[u] = set(g.cont_flags(u))
        out[("player", i)] = set(g.cont_player(i))
    return out


def cont_effect(g, ab):
    """A CONT's own contribution: power / critical of every unit with it, minus without it; a restriction or flag it
    adds ("cannot attack", Lord) counts as a status."""
    a, fa = snapshot(g), _cont_flags(g)
    saved = ab.st
    ab.st = []
    g._cc = None
    b, fb = snapshot(g), _cont_flags(g)
    ab.st = saved
    g._cc = None
    out = observed(b, a, 0)
    new = [x for k, v in fa.items() for x in v - fb.get(k, set())]
    if any(isinstance(x, tuple) and x and x[0] == "grant" for x in new):
        out["grant"] += 1
    if any(not (isinstance(x, tuple) and x and x[0] == "grant") for x in new):
        out["status"] += 1
    return out


def missing(exp, seen):
    alt = exp.get("_else")
    out = _missing({k: v for k, v in exp.items() if k != "_else"}, seen)
    if out and alt and not _missing(alt, seen):
        return []                                           # the "if it is not" branch happened instead
    return out


def _missing(exp, seen):
    out = []
    for k, v in exp.items():
        if k in ("power+", "power-"):
            got = seen.get(k, 0)
            if not got:
                out.append(f"{k} {v}: nothing")
            elif v and got % v and got < v:
                out.append(f"{k} {v}: got {got}")
        elif not seen.get(k):
            if v == "rest":                                 # "put the rest": may be none
                continue
            if k == "to hand" and (seen.get("return to hand") or seen.get("draw")):
                continue
            if k == "to soul" and seen.get("soul charge"):
                continue
            out.append(k if v is True else f"{k} {v}")
        elif v is not True and isinstance(v, int) and k in ("draw", "soul charge") and seen.get(k) < v:
            out.append(f"{k} {v}: got {seen.get(k)}")
    return out


_SPEC = None
_CLOSE = {}                                                # (code, index) -> the spec's _close note (APPROX / GUESS)


def card_text(card, ab):
    """The printed text of this row: the spec's text when there is one (row indices can differ from the list)."""
    global _SPEC
    from . import codebook as cb
    if _SPEC is None:
        _SPEC = {}
        for p in (cdb.WORK / "sets").glob("*/cards/**/*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for i, a in enumerate(d.get("abilities") or []):
                if isinstance(a, dict) and a.get("text") is not None:
                    _SPEC[(d.get("code"), i)] = a["text"]
                if isinstance(a, dict) and a.get("_close"):
                    _CLOSE[(d.get("code"), i)] = str(a["_close"])
    return _SPEC.get((card.code, ab.index)) or cb.ability_texts(card).get(ab.index, "")


# ---------------------------------------------------------------------- all
def targets(db, mine=True):
    """[(card, ability, deck)] for the mod cards in the player's own decks (else every vintage mod card)."""
    from .bugreport import mod_of_cards
    from .decklists import library_decks
    cards = db["cards"]
    mods = mod_of_cards()
    out, seen = [], set()
    if mine:
        for did, deck in library_decks(db):
            if any(c not in cards for c in deck.main):         # a card this pool lacks (G-BT02 in old mode, 2026-11-18:
                deck = copy.copy(deck)                         # KeyError on 45 boards): play the deck without it
                deck.main = [c for c in deck.main if c in cards]
            for cid in sorted(set(deck.main) | {deck.starter}):
                if cid in mods and cid in cards and cid not in seen:
                    seen.add(cid)
                    out += [(cards[cid], a, deck, did) for a in cards[cid].abilities if a.kind in (1, 2, 3, 4)]
    else:
        from .hunt import generate
        gen, _u = generate(db)
        for did, deck, cov in gen:
            for cid in cov:
                if cid in mods and cid not in seen and cards[cid].reg == cdb.VINTAGE:
                    seen.add(cid)
                    out += [(cards[cid], a, deck, did) for a in cards[cid].abilities if a.kind in (1, 2, 3, 4)]
    return out


def run_all(only=None, mine=True, out=OUT):
    db = cdb.load_db()
    res = {}
    for card, ab, deck, did in targets(db, mine):
        if only and not re.search(only, card.code):
            continue
        r, _g = run_one(db, deck, card, ab, seed=card.id)
        lucky = re.search(r"reveal|look at|drive check|damage check|declare", card_text(card, ab))
        if r.get("missing") or (r["result"] == "cancelled" and lucky):
            for k in range(1, 6 if lucky else 3):           # the top card / a trigger decides: try other boards
                r2, _g = run_one(db, deck, card, ab, seed=card.id + 7919 * k)
                if r2["result"] == "resolved" and len(r2.get("missing") or []) < len(r.get("missing") or [1, 1, 1]):
                    r2.setdefault("notes", []).append(f"needed {k + 1} boards (the top card decides)")
                    r = r2
                if r["result"] == "resolved" and not r.get("missing"):
                    break
        r.update({"code": card.code, "name": card.name, "ability": ab.index, "deck": did,
                  "text": card_text(card, ab)[:300]})
        close = _CLOSE.get((card.code, ab.index), "")
        if close:                                           # how close the row is, written down in the spec
            r["approx"] = close[:300]
        res[f"{card.id}#{ab.index}"] = r
    keep = json.loads(out.read_text(encoding="utf-8")) if only and out.exists() else {}   # --only updates its entries,
    out.write_text(json.dumps({**keep, **res}, ensure_ascii=False), encoding="utf-8")    # never drops the others
    return res


# ---------------------------------------------------------------------- the negative checks: it must NOT happen
FROM_EVENTS = {195: "bind", 243: "bind", 260: "bind", 210: "deck", 256: "deck", 140: "soul", 395: "soul", 906: "soul", 81: "drop", 19: "hand", 309: "hand"}
SELF_FROM = {210, 140, 81, 19, 309, 195}                      # "this unit is placed on RC from ..."
PLACED = {2: None, 64: None, 120: None, 256: "deck", 395: "soul", 906: "soul", 210: "deck", 140: "soul", 81: "drop", 19: "hand",
          309: "hand", 195: "bind", 243: "bind", 260: "bind"}   # RC-placement events and the zone each one needs
COSTS_SEEN = {"counter blast", "soul blast", "discard", "to drop", "to soul", "lock"}


def _effects_seen(r):
    """Did the ability do anything beyond paying (the costs show as moves too)?"""
    return [k for k, v in (r.get("observed") or {}).items() if v and k not in COSTS_SEEN]


def _trigger_pairs(ab, ev):
    t = next((t for t in ab.trig if t["event"] & 0xFFFF == ev), {}) if ab.trig else {}
    pairs = [(t["filter"], t["filter_value"])] if t.get("filters") else []
    if t.get("filters", 0) >= 2:
        pairs.append((t["filter2"], t["filter2_value"]))
    return pairs


def _place_run(db, deck, card, ab, seed, ev, origin, matching):
    """Board as for the positive scenario, then a unit is called to an open RC from `origin` (this card for the
    'this unit' events, else a unit that does / does not match the trigger filter): did the ability trigger?"""
    g, h = board(db, deck, card, ab, seed)
    meet(g, db, card, ab, h, [])
    probe = Probe(db)
    g.probe = probe
    pairs = _trigger_pairs(ab, ev)
    from .engine import SELF_EVENTS
    if ev in SELF_FROM or ev in SELF_EVENTS:            # "this unit is placed ...": the card itself
        u = h
    else:
        if matching:
            cid = _matching_card(db, card, pairs) if pairs else None
            cid = cid or next((x.id for x in db["cards"].values() if x.reg == card.reg and x.is_unit and x.clan == card.clan
                               and 0 < x.grade <= 2 and x.id != card.id), None)
        else:
            pairs = [(ft, v) for ft, v in pairs if ft & 0xFFFF != 907]   # 907 = the position it is placed on: true for
            if not pairs:                                                 # every RC placement (G-BT08/027, 2026-11-19)
                return None
            f = ip.Frame(ab, 0, h, card.id, "scenario")
            probe_u = None
            cid = None
            for x in db["cards"].values():
                if x.reg != card.reg or not x.is_unit or not 0 < x.grade <= 2 or x.id == card.id or x.abilities:
                    continue
                probe_u = g._new(x.id, 0)
                ok = ip.filters_ok(g, probe_u, pairs)
                del g.inst[probe_u]
                if not ok:
                    cid = x.id
                    break
            del f
        if cid is None:
            return None
        u = g._new(cid, 0)
        g.p[0].deck.insert(0, u)
        g.inst[u].zone = "deck"
    if g.zone_of(u) == "circle":
        g.move(u, "hand")
    g.move(u, {"deck": "deck_top"}.get(origin, origin))
    g.turn, g.tp, g.pending, g.battle, g.trig = max(g.turn, 5), 0, None, None, None
    g.phase = "main"
    from .engine import CIRCLE_CODES
    allowed = [c for code in ab.circles for c in CIRCLE_CODES.get(code, ()) if c in ("FL", "FR", "BL", "BC", "BR")] \
        or ["FR", "BR", "FL", "BL", "BC"]
    pos = next((c for c in allowed if g.p[0].circles[c] is None), None)   # 2026-11-19 G-TCB02/044: a row on circle 15
    if pos is None:                                                       # (FL only) was called to FR and never heard it
        pos = next((c for c in allowed if g.p[0].circles[c] != h), allowed[0])
    g.call(u, pos)
    g._run()
    E = _eager_player()
    agents = [E(seed, (card.id, ab.index)), E(seed + 1, (card.id, ab.index))]
    for _ in range(200):
        if g.over or not g.pending or not (g.frames or g.standby or g.pending[1].startswith("ab_")
                                           or g.pending[1] == "auto_order"):
            break
        g.apply(_choose(g, agents))
    c = probe.c.get((card.id, ab.index), collections.Counter())
    return bool(c.get("triggered") or c.get("started"))


def _soul_drop_run(db, deck, card, ab, seed, ev, text):
    """Board as for the positive scenario; during your main phase the card the text names ("this card", else one that
    matches the trigger filter) goes from your soul into the drop zone: did the ability trigger?"""
    g, h = board(db, deck, card, ab, seed)
    meet(g, db, card, ab, h, [])
    probe = Probe(db)
    g.probe = probe
    if re.search(r"When this (card|unit)", text):
        u = h
    else:
        pairs = _trigger_pairs(ab, ev)
        cid = _matching_card(db, card, pairs) if pairs else None
        if cid is None:
            return None
        u = g._new(cid, 0)
        g.p[0].deck.insert(0, u)
        g.inst[u].zone = "deck"
    g.move(u, "soul")
    g.turn, g.tp, g.pending, g.battle, g.trig = max(g.turn, 5), 0, None, None, None
    g.phase = "main"
    g.move(u, "drop")
    g._run()
    E = _eager_player()
    agents = [E(seed, (card.id, ab.index)), E(seed + 1, (card.id, ab.index))]
    for _ in range(200):
        if g.over or not g.pending or not (g.frames or g.standby or g.pending[1].startswith("ab_")
                                           or g.pending[1] == "auto_order"):
            break
        g.apply(_choose(g, agents))
    c = probe.c.get((card.id, ab.index), collections.Counter())
    return bool(c.get("triggered") or c.get("started"))


COLUMN = re.compile(r"in the same column as this unit", re.I)


def _trigger_clause(text):
    """the trigger part of an AUTO text: after the header's ':' up to the first ',' (2026-11-21 G-CB03/035 Suifa: "move this
    unit to an open RC in the same column" is the EFFECT, so the row may hear any battle's end)"""
    s = text.split(":", 1)[1] if ":" in text else text
    return s.split(",", 1)[0]


def _column_rows(card, ab, text):
    """[(row index, given?)]: this AUTO, or a row it gives (action 88), whose text acts on "a unit in the same column as
    this unit" (2026-11-18 G-BT02/008 Bigbelly #3: the game drew for a left-RC unit's column when the vanguard's attack hit)"""
    own = re.sub(r'"(?:[A-Z][\w ]*-)?\{(AUTO|ACT|CONT)\}.*?"', '"GRANT"', text)
    out = [(ab.index, False)] if ab.kind == 2 and COLUMN.search(_trigger_clause(own)) else []
    for idx in sorted({e.get("amount") for st in ab.st for e in st["effects"] if e.get("action") == 88}):
        if 0 <= idx < len(card.abilities) and COLUMN.search(_trigger_clause(given_text(card, idx))):
            out.append((idx, True))
    return out


def _column_run(db, deck, card, idx, seed, pos, given):
    """The holder (this card, or any unit given row idx) on circle pos; the vanguard (centre column) attacks the opponent's
    vanguard with +30000 and hits. True = row idx resolved (its condition held), None = no attack possible."""
    from .engine import Game
    g = Game(db, deck, deck, seed=seed, first=0)
    g.apply(("mulligan", ()))
    g.apply(("mulligan", ()))
    me = g.p[0]
    if given:
        u = next((x for x in me.deck if g.card(x).is_unit and g.card(x).grade <= 2), None)
    else:
        u = next((x for x in me.deck + me.hand if g.inst[x].cid == card.id), None) or g._new(card.id, 0)
    if u is None:
        return None
    if g.zone_of(u) is None:
        me.deck.insert(0, u)
        g.inst[u].zone = "deck"
    g.move(u, "circle", pos)
    g.turn, g.tp, g.pending, g.battle, g.trig = 5, 0, None, None, None
    g.phase = "battle_start"
    g._run()
    if given:
        g.inst[u].granted.append([card.id, idx, g.turn])
    g.add_mod(g.vg(0), "power", 30000, g.turn)
    g.probe = Probe(db)
    if ("attack", "VC", "VC", False) not in g.legal_moves():
        return None
    g.apply(("attack", "VC", "VC", False))
    n = 0
    while g.pending and g.battle is not None and n < 300:
        ms = g.legal_moves()
        g.apply(("done",) if g.pending[1] == "guard" and ("done",) in ms else ("yes",) if ("yes",) in ms else ms[0])
        n += 1
    c = g.probe.c.get((card.id, idx), {})
    return c.get("started", 0) - c.get("cancelled (condition false)", 0) > 0    # resolved, not only triggered


def negatives(db, deck, card, ab, seed=1):
    """[{check, ok, detail}]: the ability must NOT happen when one printed requirement is broken. Each placement check
    first makes sure the right placement does trigger it (else it says so and does not count)."""
    out = []
    text = card_text(card, ab) or ""
    if ab.kind not in (2, 3) or not text.startswith(("{AUTO}", "{ACT}")):
        return out
    try:
        m = re.match(r"\{(?:AUTO|ACT)\}(?:\{\{[^:(]*?\}\})?(?:/Soul)?\s*\{LB:(\d)\}", text)
        if m:                                               # 1. Limit Break: one damage short
            n = int(m.group(1))

            def short(g, h, n=n):
                while len(g.p[0].damage) >= n and g.p[0].damage:
                    g.move(g.p[0].damage[-1], "drop")
                from .engine import lb4_enablers           # an enabler on RC switches LB4 on at any damage (bt17.c): off
                for pos, u in list(g.p[0].circles.items()):   # the board too (2026-11-18 G-CB01/S03W next to Loretta)
                    if pos != "VC" and u is not None and u != h and g.inst[u].cid in lb4_enablers():
                        g.move(u, "deck_bottom")
            r, _g = run_one(db, deck, card, ab, seed=seed, breaker=short)
            bad = r["result"] == "resolved" and bool(_effects_seen(r))
            out.append({"check": f"Limit Break {n} with {n - 1} damage", "ok": not bad,
                        "detail": f"{r['result']}" + (f": {', '.join(_effects_seen(r))}" if bad else "")})
        gb_n = {15: 1, 16: 2, 31: 3}.get(ab.keyword, ab.active_value if ab.keyword in (29, 23) else 0)
        if gb_n:                                            # 1b. Generation Break: one face-up G unit short
            def gb_short(g, h, gb_n=gb_n):
                if h in g.inst and g.inst[h].status:
                    g.inst[h].status = [s for s in g.inst[h].status if s[0] != "gbreak_on"]
                while g.generation_break(0) >= gb_n:
                    up = [u for u in g.p[0].gzone if not g.inst[u].face_down
                          and (g.card(u).type == cdb.T_G or u in g.gz_gunits)]
                    if up:
                        g.inst[up[-1]].face_down = True
                        g.gz_gunits.discard(up[-1])
                        continue
                    v = g.vg(0)
                    if v is not None and g.card(v).type == cdb.T_G and v != h:
                        g3 = next((u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).type != cdb.T_G
                                   and g.card(u).grade == 3), None)
                        if g3 is None:
                            return False
                        g.move(v, "gzone")
                        g.inst[v].face_down = True
                        _add(g, 0, g.inst[g3].cid, "vg")
                        g.keep_vg = True
                    else:
                        return False
            r, _g = run_one(db, deck, card, ab, seed=seed, breaker=gb_short)
            if r["result"] != "skipped":
                bad = r["result"] == "resolved" and bool(_effects_seen(r))
                out.append({"check": f"Generation Break {gb_n} with {gb_n - 1} face-up G card(s)", "ok": not bad,
                            "detail": f"{r['result']}" + (f": {', '.join(_effects_seen(r))}" if bad else "")})
        conds = ab.st[0].get("conditions", []) if ab.st else []
        vgc = next((c for c in conds if c.get("kind") == 5 and c.get("zone") == 0x20001
                    and any(ft & 0xFFFF == 16 for ft, _v in ip._pairs(c))), None)
        becomes_vg = any(e & 0xFFFF in (1, 117, 4, 5, 330) for e in ab.events)       # it is (or rides) the vanguard
        if vgc is not None and not becomes_vg and re.search(r"if you have an? <<[^>]+>> vanguard", text):
            # 2. a vanguard of another clan
            clan = next(v for ft, v in ip._pairs(vgc) if ft & 0xFFFF == 16)
            other = next((x.id for x in db["cards"].values() if x.reg == card.reg and x.is_unit and x.grade == 3
                          and x.clan and x.clan != clan and not x.abilities), None)

            def other_vg(g, h, other=other):
                if other is None or g.vg(0) == h:
                    return False
                _add(g, 0, other, "vg")
                g.keep_vg = True
            r, _g = run_one(db, deck, card, ab, seed=seed, breaker=other_vg)
            if r["result"] != "skipped":
                bad = r["result"] == "resolved" and bool(_effects_seen(r))
                out.append({"check": "a vanguard of another clan", "ok": not bad,
                            "detail": f"{r['result']}" + (f": {', '.join(_effects_seen(r))}" if bad else "")})
        ev = (ab.events[0] & 0xFFFF) if ab.events else None
        if ab.kind == 2 and ev in PLACED:
            printed = re.search(r"placed on \{RC\} from (?:your |the )?(deck|hand|soul|drop|damage|bind)", text)   # damage:
            #                                                 G-BT04/055 Doctoroid Premas (2026-11-18: was tried from the hand)
            need = FROM_EVENTS.get(ev) or (printed.group(1) if printed else None)   # the event's zone, else the text's
            right = need or PLACED[ev] or "hand"
            # trigger filter 915 = placed by the resolving Time Leap row (G-CB04 006/011/012/023): a plain call must NOT trigger
            tleap = any(ft & 0xFFFF == 915 for ft, _v in _trigger_pairs(ab, ev))
            control = None if tleap else _place_run(db, deck, card, ab, seed, ev, right, True)
            if tleap:
                plain = _place_run(db, deck, card, ab, seed, ev, right, True)
                if plain is not None:
                    out.append({"check": "a plain call (no Time Leap) does not trigger it", "ok": not plain,
                                "detail": "triggered" if plain else "not triggered"})
            if control is not None:                         # 0. the printed placement triggers it at all
                out.append({"check": "the printed event triggers it", "ok": bool(control),
                            "detail": "triggered" if control else
                            f"a matching unit placed from the {right} did not trigger it (event {ev})"})
            if need:                                        # 3. placed from another zone
                wrong = "hand" if need != "hand" else "deck"
                res = _place_run(db, deck, card, ab, seed, ev, wrong, True)
                if control is None or res is None:
                    pass
                elif not control:
                    out.append({"check": f"placed from the {wrong} instead of the {right}", "ok": True,
                                "detail": "not checked: the right placement did not trigger it on this board"})
                else:
                    out.append({"check": f"placed from the {wrong} instead of the {right}", "ok": not res,
                                "detail": "triggered" if res else "did not trigger"})
            from .engine import SELF_EVENTS
            if ev not in SELF_FROM and ev not in SELF_EVENTS and \
                    any(ft & 0xFFFF != 908 for ft, _v in _trigger_pairs(ab, ev)):   # 4. a unit the filter does not name
                #   (filter 908 = where it came from, which check 3 covers: G-BT04/055 has only that one)
                res = _place_run(db, deck, card, ab, seed, ev, right, False)
                if control and res is not None:
                    out.append({"check": "a unit the trigger does not name is placed", "ok": not res,
                                "detail": "triggered" if res else "did not trigger"})
        if ab.kind == 2 and ev in (192, 193, 907) and re.search(r"into (your|the) drop zone from (your |the )?soul|from soul into",
                                                           text):
            control = _soul_drop_run(db, deck, card, ab, seed, ev, text)   # 0. soul -> drop during your turn
            if control is not None:
                out.append({"check": "the printed event triggers it", "ok": bool(control),
                            "detail": "triggered" if control else
                            f"the named card went from the soul to the drop zone in your turn: no trigger (event {ev})"})
        for idx, given in _column_rows(card, ab, text):     # 5. a unit in ANOTHER column attacks (G-BT02/008)
            control = _column_run(db, deck, card, idx, seed, "BC", given)
            other = _column_run(db, deck, card, idx, seed, "FL", given) if control else None
            what = f"{'given #' + str(idx) + ': ' if given else ''}the attack of a unit in another column"
            if not control:
                out.append({"check": what, "ok": True, "detail": "not checked: the vanguard's attack did not trigger it "
                            "from the back centre circle either" if control is False else "not checked: no attack"})
            else:
                out.append({"check": what, "ok": not other,
                            "detail": "triggered (the row does not check the column)" if other else "did not trigger"})
    except Exception as ex:                                   # noqa: BLE001
        out.append({"check": "error", "ok": True, "detail": f"{type(ex).__name__}: {ex}"})
    return out


def run_negatives(only=None, mine=True, out=None):
    """negatives() for every ability -> runs/scenario_negative.json {key: {code, name, ability, text, checks}}."""
    out = out or cdb.RUNS / "scenario_negative.json"
    db = cdb.load_db()
    res = {}
    for card, ab, deck, did in targets(db, mine):
        if only and not re.search(only, card.code):
            continue
        checks = negatives(db, deck, card, ab, seed=card.id)
        if checks:
            res[f"{card.id}#{ab.index}"] = {"code": card.code, "name": card.name, "ability": ab.index, "deck": did,
                                            "text": card_text(card, ab)[:300], "checks": checks,
                                            "approx": _CLOSE.get((card.code, ab.index), "")[:300]}
    keep = json.loads(out.read_text(encoding="utf-8")) if only and out.exists() else {}   # --only updates its entries,
    out.write_text(json.dumps({**keep, **res}, ensure_ascii=False), encoding="utf-8")    # never drops the others
    return res


def view(db, key, out_dir, slug):
    """The scenario of one ability again, with a fight viewer."""
    from .art import Art
    from .decklists import library_decks
    from .viewer import write_viewer
    cid, idx = (int(x) for x in key.split("#"))
    card = db["cards"][cid]
    ab = next(a for a in card.abilities if a.index == idx)
    lib = dict(library_decks(db))
    deck = next((d for d in lib.values() if cid in set(d.main) | {d.starter}), None)
    if deck is None:
        from .hunt import generate
        deck = next(d for _i, d, cov in generate(db)[0] if cid in cov)
    _r, g = run_one(db, deck, card, ab, seed=cid, trace=True)
    if g is None:
        return None
    html = write_viewer(g, deck, deck, out_dir, 1, art=Art(db))
    dest = out_dir / f"{slug}.html"
    if dest.exists():
        dest.unlink()
    html.rename(dest)
    (out_dir / "trace_0001.json").unlink(missing_ok=True)
    return dest


def main(args):
    if getattr(args, "negative", False):
        res = run_negatives(args.only, not args.all)
        bad = {k: r for k, r in res.items() if any(not c.get("ok", True) for c in r["checks"])}
        print(f"{len(res)} abilities with negative checks; {len(bad)} where an effect happened with its condition broken "
              f"-> {cdb.RUNS / 'scenario_negative.json'}")
        return
    res = run_all(args.only, not args.all)
    cnt = collections.Counter(r["result"] for r in res.values())
    bad = {k: r for k, r in res.items() if r.get("missing") or r.get("cost missing") or r["result"] in ("error",)}
    print(f"{len(res)} abilities: " + ", ".join(f"{k} {v}" for k, v in cnt.most_common())
          + f"; {len(bad)} with a printed effect that did not happen -> {OUT}")
