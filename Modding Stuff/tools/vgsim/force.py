"""Forced resolution: every ability of every mod card resolves at least once, in a set-up board, whether or not the
fights ever reached it (a Break Ride needs a grade 3 ridden over it at Limit Break 4, which greedy players rarely do).

For each ability: a mid-game board from its generated deck (a vanguard of its clan, Limit Break met, rear-guards,
hand, soul, face-up damage), the card on a circle / in a zone where the ability works, then
  AUTO  its trigger check is run for its event (refusal reason recorded), and it is put on the standby queue anyway;
  ACT   played if it is legal, else forced (reason recorded);
  CONT  read once (applied / condition false);
and the fight runs on with greedy players until nothing is left to resolve. Recorded: crashes, unknown codes, step-0
conditions false, costs unpayable, effects that found nothing, state check failures.

    python -E -X utf8 -m vgsim force [--only REGEX]
"""
from __future__ import annotations

import collections
import json
import re
import traceback

from . import carddb as cdb
from . import engine
from . import interp as ip
from .engine import Game
from .hunt import Probe, generate
from .players import GreedyPlayer

OUT = cdb.RUNS / "force.json"


def _take(g, i, cid):
    pl = g.p[i]
    for zone in (pl.gzone, pl.deck, pl.hand, pl.drop, pl.soul, pl.damage):   # G units: the G zone first
        for u in reversed(zone):
            if g.inst[u].cid == cid:
                return u
    u = g._new(cid, i)
    pl.deck.insert(0, u)
    g.inst[u].zone = "deck"
    return u


def _set_vg(g, i, u):
    if g.inst[u].zone == "circle":
        g.p[i].circles[g.inst[u].pos] = None
        g.inst[u].zone = None
    old = g.vg(i)
    g.move(u, "circle", "VC")
    if old is not None and old != u:
        g.inst[old].zone = None
        g.p[i].soul.append(old)
        g.inst[old].zone = "soul"


def _to_circle(g, u, pos):
    old = g.p[g.inst[u].owner].circles[pos]
    if old is not None and old != u:
        g.move(old, "drop")
    g.move(u, "circle", pos)


def board(db, deck, card, ab, seed):
    g = Game(db, deck, deck, seed=seed, first=0, log=True)
    g.apply(("mulligan", ()))
    g.apply(("mulligan", ()))
    g.turn, g.tp, g.pending, g.battle, g.trig = 5, 0, None, None, None
    g.standby.clear()
    g.frames.clear()
    g.phase = "main"
    cards = db["cards"]
    for i in (0, 1):
        pl = g.p[i]
        same = [u for u in pl.deck if cards[g.inst[u].cid].clan == card.clan] or list(pl.deck)
        g3 = next((u for u in same if cards[g.inst[u].cid].grade == 3 and cards[g.inst[u].cid].is_unit), None)
        if g3 is not None:
            _set_vg(g, i, g3)
        for pos in ("FL", "FR", "BL", "BR"):
            u = next((x for x in pl.deck if cards[g.inst[x].cid].is_unit and cards[g.inst[x].cid].grade in (1, 2)
                      and g.inst[x].cid != card.id), None)
            if u is not None:
                g.move(u, "circle", pos)
        for _ in range(4):
            if pl.deck:
                g.move(pl.deck[-1], "soul")
        for _ in range(4 if i == 0 else 2):
            if pl.deck:
                g.move(pl.deck[0], "damage")
    lb = ab.active_value if ab.keyword == 26 else 0
    while len(g.p[0].damage) < min(5, max(lb, 4)):
        g.move(g.p[0].deck[0], "damage")
    for u in g.p[0].damage:
        g.inst[u].face_down = False
    h = _take(g, 0, card.id)
    circles = set(ab.circles)
    ev = (ab.events[0] & 0xFFFF) if ab.events else None
    if card.type == cdb.T_G or (card.id == engine.NEON_GYZE and (ab.kind == 8 or ev == 1976)):
        pass                                              # G units (and Neon Gyze G-zone/Stride rows): staged by _g_era
    elif 1 in circles or (not circles and ev in (5, 4, 1, 117, 330) and card.grade == 3):
        if ev in (1, 117):
            g.move(h, "hand")
        else:
            _set_vg(g, 0, h)
    elif 2 in circles or ev in (2, 19, 309, 144, 210, 140, 81, 110):
        if ev in (2, 19, 309, 110):
            g.move(h, "hand")
        else:
            _to_circle(g, h, "FR")
    elif 3 in circles or ev in (6, 283, 47):
        g.move(h, "hand")
    elif circles & {6}:
        g.move(h, "hand")
    elif circles & {7}:
        g.move(h, "soul")
    elif circles & {9}:
        g.move(h, "drop")
    elif circles & {19}:
        g.move(h, "damage")
    elif circles & {10}:
        g.move(h, "bind")
    elif card.is_unit:
        _to_circle(g, h, "FR")
    else:
        g.move(h, "hand")
    for _ in range(3):
        if g.p[0].deck:
            g.move(g.p[0].deck[-1], "hand")
    _meet_named(g, db, card, ab, h)
    h = _g_era(g, card, ab, h)
    _meet_more(g, db, card, ab, h)
    g._cc = None
    return g, h


COST_ZONE = {2: "soul", 3: "hand", 1: "damage"}          # cost type (low half) -> where its named card must be


def _meet_more(g, db, card, ab, h):
    """More of the ability's own requirements (2026-11-13, G-BT01): N cards in the drop zone (kind 7 on 0x60001), this unit
    at REST (zone 0x210004), a grade 4+ vanguard (zone 0x2000x grade >= 4: a G unit strides), and the cards a cost names
    (filter 1 / 2 on a Soul Blast / discard / Counter Blast cost)."""
    cards, parts, pl = db["cards"], db["name_parts"], g.p[0]
    ritual = ab.active_value if ab.keyword == 22 else (ab.hdr.get("active_extra", 0) if ab.keyword == 23 and getattr(
        ab, "hdr", None) else 0)                            # Ritual N (2026-11-19, G-BT09/064): N grade 1 cards in the drop
    while ritual and g.ritual_count(0) < ritual:
        u = next((x for x in pl.deck if g.card(x).grade == 1), None)
        if u is None:
            break
        g.move(u, "drop")
    for st in ab.st[:1]:
        for c in st["conditions"]:
            zone, kind = c.get("zone", 0), c.get("kind")
            if kind == 7 and zone == 0x60001 and not c.get("filters"):
                for _ in range(min(c.get("count", 0) + 1, 10)):
                    if pl.deck:
                        g.move(pl.deck[0], "drop")
            if kind == 7 and zone in (0x9000e, 0x90001) and not c.get("filters") and c.get("count_compare") == 1:
                side = g.p[1 if zone & 0xFFFF == 0xE else 0]      # 2026-11-19 (Thunderstrike, G-BT09/015 / G-FC03/017): N cards
                while len(side.bind) < min(c.get("count", 0), 15) and side.deck:   # in a bind zone (exactly N: a later
                    g.move(side.deck[0], "bind")                  # step's higher threshold stays unmet)
            if kind == 43 and c.get("count_compare") == 3:      # more rear-guards than your opponent: one of theirs retired
                o = next((u for p_, u in g.p[1].circles.items() if p_ != "VC" and u is not None), None)
                if o is not None:
                    g.move(o, "drop")
            if zone == 0x210004 and kind == 5 and g.zone_of(h) == "circle":
                g.inst[h].rested = True
            if zone >> 16 == 2 and c.get("grade", 0) >= 4 and c.get("grade_compare") == 1 and g.vg(0) is not None                     and g.card(g.vg(0)).type != cdb.T_G:
                gu = next((u for u in pl.gzone if g.inst[u].face_down), None)
                if gu is not None:
                    g.stride(0, gu)
            if kind == 7 and zone >> 16 == 3 and c.get("count", 0) and c.get("grade_compare"):   # N rear-guards of a grade
                gr, cmp_ = c.get("grade", 0), c.get("grade_compare")
                ok = lambda x: x.type == cdb.T_UNIT and x.reg == card.reg and ip.cmp(x.grade, cmp_, gr)   # noqa: E731
                pick = next((x.id for x in cards.values() if ok(x) and x.clan == card.clan), None) or                     next((x.id for x in cards.values() if ok(x)), None)
                free = [p_ for p_ in ("FL", "BL", "BR", "BC") if pl.circles[p_] is None or pl.circles[p_] != h]
                for p_ in free[:c.get("count", 0)]:
                    if pick is not None:
                        _to_circle(g, g._new(pick, 0), p_)
        for st2 in ab.st:                                  # a deck / looked-cards search for named cards: some in the deck
            for sel in st2["selects"]:
                if (sel.get("zone", 0) >> 16) not in (5, 0x1A):
                    continue
                want = None
                for ft, v in ip._pairs(sel):
                    t = ft & 0xFFFF
                    if t in (1, 9) and v in cards:
                        want = v
                    elif t == 2:
                        en = (parts.get(v) or {}).get("en")
                        gr = sel.get("grade", 0)
                        want = next((x.id for x in cards.values() if en and en in x.name and x.reg == card.reg
                                     and (not gr or ip.cmp(x.grade, sel.get("grade_compare", 0), gr))), None)
                if want is not None:
                    for _ in range(2):
                        u = g._new(want, 0)
                        pl.deck.append(u)
                        g.inst[u].zone = "deck"
        for c in st["costs"]:
            where = COST_ZONE.get(c.get("cost", 0) & 0xFFFF)
            want = None
            for ft, v in ip._pairs(c):
                t = ft & 0xFFFF
                if t in (1, 9) and v in cards:
                    want = v
                elif t == 2:
                    en = (parts.get(v) or {}).get("en")
                    want = next((x.id for x in cards.values() if en and en in x.name and x.reg == card.reg and x.id != card.id),
                                None)
                elif t == 17 and not want:                 # a trigger type (G guardian: discard a Heal), 2026-11-19
                    want = next((x.id for x in cards.values() if x.trigger_kind == v and x.reg == card.reg and x.is_unit), None)
            if where and want:
                u = g._new(want, 0)
                pl.deck.insert(0, u)
                g.inst[u].zone = "deck"
                g.move(u, where)
                if where == "damage":
                    g.inst[u].face_down = False


def _face_up_g_needed(card, ab):
    """Generation Break N (header keyword 15 / 16 / 31 / 29) and "N or more face-up cards in your G zone" (zone 0x470002) in any
    step of the ability or the rows it grants"""
    def kw_n(r):                                         # 15 / 16 / 31 = GB 1 / 2 / 3, 29 = GB (active value)
        return {15: 1, 16: 2, 31: 3}.get(r.keyword, r.active_value if r.keyword in (29, 23) else 0)   # 23 = GB + Ritual
    n = kw_n(ab)
    rows = [ab] + [a for a in card.abilities for st in ab.st for e in st["effects"]
                   if e.get("action") in (18, 88, 25, 65, 363) and a.index == e.get("amount")]
    for r in rows:
        n = max(n, kw_n(r))
        for st in r.st:
            for c in st["conditions"]:
                if c.get("zone") == 0x470002 and c.get("kind") in (5, 7):
                    n = max(n, c.get("count", 0) if c.get("kind") == 7 else 1)
    return n


def _heart_for(g, card, ab):
    """"If you have a heart card with X" (condition on zone 0x360006 = the cards on your VC other than the G unit, 2026-11-13):
    before the Stride, the vanguard (the future heart) becomes a grade 3 normal unit of the same regulation that passes the
    condition's pairs (a new card when the deck has none)."""
    want = [c for st in ab.st for c in st["conditions"] if c.get("zone") == 0x360006 and ip._pairs(c)]
    v = g.vg(0)
    if not want or v is None or all(ip.filters_ok(g, v, ip._pairs(c)) for c in want):
        return
    for cid, c in sorted(g.db.items()):
        if c.type != cdb.T_UNIT or c.grade != 3 or c.reg != card.reg:
            continue
        u = g._new(cid, 0)
        if not all(ip.filters_ok(g, u, ip._pairs(x)) for x in want):
            del g.inst[u], g.uid_cid[u]                   # a miss leaves no card behind (575 orphans: G-CB01/002, 2026-11-14)
            continue
        old = g.vg(0)
        g.move(u, "circle", "VC")
        g._remove_from_zones(old)
        g.p[0].soul.append(old)
        g.inst[old].zone, g.inst[old].pos = "soul", None
        return


def _g_era(g, card, ab, h):
    """G units and Generation Break (2026-11-13, G-BT01): a G unit's Stride row (kind 8) stays face down in the G zone; its
    other rows run with it strided on VC (the vanguard becomes its heart). Face-up G cards for GB / "face up in your G zone"
    conditions: G-zone cards of player 0 other than the tested one turned face up (new G units when there are too few)."""
    pl = g.p[0]
    if card.id == engine.NEON_GYZE and ab.kind == 8:
        if g.vg(0) is None or g.grade(g.vg(0)) < 3:
            g3 = next((u for u in pl.deck if g.card(u).is_unit and g.card(u).type != cdb.T_G and g.card(u).grade >= 3), None)
            if g3 is not None:
                _set_vg(g, 0, g3)
        if g.inst[h].zone != "gzone":
            g._remove_from_zones(h)
            pl.gzone.append(h)
        g.inst[h].zone, g.inst[h].face_down = "gzone", True
    elif card.id == engine.NEON_GYZE and ab.events and (ab.events[0] & 0xFFFF) == 1976:
        if g.inst[h].zone != "gzone":
            g._remove_from_zones(h)
            pl.gzone.append(h)
        g.inst[h].zone, g.inst[h].face_down = "gzone", False
    elif card.type == cdb.T_G and any(22 in a.circles for a in card.abilities):   # a G guardian (circle 22 row): waits face
        if g.inst[h].zone != "gzone":                      # down in the G zone; 311 = the opponent's attack (_event_place)
            g._remove_from_zones(h)
            pl.gzone.append(h)
        g.inst[h].zone, g.inst[h].face_down = "gzone", True
    elif card.type == cdb.T_G and ab.kind != 8:
        _heart_for(g, card, ab)
        if g.inst[h].zone != "gzone":
            g._remove_from_zones(h)
            pl.gzone.append(h)
        g.inst[h].zone, g.inst[h].face_down = "gzone", True
        g.stride(0, h)
    if any(c.get("kind") == 1096 for st in ab.st for c in st["conditions"]):   # Gyze Ultimate Stride (cond 1096):
        if g.vg(0) is None or g.grade(g.vg(0)) < 3:         # grade 3 VG + 5 different Zeroth Dragons in bind
            g3 = next((u for u in pl.deck if g.card(u).is_unit and g.card(u).type != cdb.T_G and g.card(u).grade >= 3), None)
            if g3 is not None:
                _set_vg(g, 0, g3)
        seen_z = {engine.ZEROTH_NAME[g.inst[u].cid] for u in pl.bind if g.inst[u].cid in engine.ZEROTH_NAME}
        for zcid, zgrp in sorted(engine.ZEROTH_NAME.items()):
            if zgrp not in seen_z and zcid in g.db:
                u = g._new(zcid, 0)
                pl.bind.append(u)
                g.inst[u].zone = "bind"
                seen_z.add(zgrp)
    if any(c.get("kind") == 1555 for st in ab.st for c in st["conditions"]):   # back-face row (Gyze): show back face
        bk = next((b for b, fr in engine.FLIP_BACK.items() if fr == card.id), None)
        if bk is not None:
            g.inst[h].cid = bk
    need = _face_up_g_needed(card, ab) - (1 if g.vg(0) is not None and g.card(g.vg(0)).type == cdb.T_G else 0)
    others = [u for u in pl.gzone if u != h]
    while len(others) < need:
        gid = next((g.inst[u].cid for u in pl.gzone), None) or next(
            (c.id for c in g.db.values() if c.type == cdb.T_G and c.reg == card.reg), None)
        if gid is None:
            break
        u = g._new(gid, 0)
        pl.gzone.append(u)
        g.inst[u].zone = "gzone"
        others.append(u)
    for u in others[:max(0, need)]:
        g.inst[u].face_down = False
    return h


ZONE_OF_HI = {4: "hand", 6: "drop", 7: "damage", 8: "soul", 9: "bind"}


def _meet_named(g, db, card, ab, h=None):
    """Put the cards the ability's conditions name ("a card named X in your soul", "with "Y" in its card name in
    your drop") into those zones, so the forced run tests the effect and not the deck's luck."""
    cards = db["cards"]
    parts = db["name_parts"]
    rows = [ab] + [a for a in card.abilities for st in ab.st for e in st["effects"]
                   if e.get("action") in (18, 88, 25, 65, 363) and a.index == e.get("amount")]
    for r in rows:
        for st in r.st[:1]:
            for c in st["conditions"]:
                zone = c.get("zone", 0)
                where = ZONE_OF_HI.get(zone >> 16)
                if zone == 0x20001 and c.get("kind") == 5 and g.vg(0) != h:   # "if you have a vanguard with X": such a
                    where = "VC"                                          # vanguard (grade 3 first), 2026-11-13
                if c.get("kind") not in (5, 7) or where is None or (zone & 0xFFFF) not in (0, 1):
                    continue
                pairs = ip._pairs(c)
                want = None
                for ft, v in pairs:
                    t = ft & 0xFFFF
                    if t in (1, 9) and v in cards:
                        want = v
                    elif t == 2 and want is None:
                        en = (parts.get(v) or {}).get("en")
                        want = next((x.id for x in cards.values() if en and en in x.name and x.reg == card.reg), None)
                if want is None:
                    continue
                if where == "VC":
                    en = next(((parts.get(v) or {}).get("en") for ft, v in pairs if ft & 0xFFFF == 2), None)
                    g3 = next((x.id for x in cards.values() if en and en in x.name and x.reg == card.reg and x.grade == 3
                               and x.type == cdb.T_UNIT), want)
                    _set_vg(g, 0, g._new(g3, 0))
                    continue
                n = max(1, c.get("count", 0) if c.get("kind") == 7 else 1)
                for _ in range(min(n, 6)):
                    u = g._new(want, 0)
                    g.p[0].deck.insert(0, u)
                    g.inst[u].zone = "deck"
                    g.move(u, where)
                    if where == "damage":
                        g.inst[u].face_down = False


def _event_place(g, h, ev):
    """Make the event happen for real where that is easy; returns True if it did (the engine fired it)."""
    if ev in (1, 117) and g.zone_of(h) == "hand":
        g.phase = "ride" if ev == 117 else "main"
        g._place_vg(0, h, g.vg(0))
        g.phase = "main"
        return True
    if ev in (2, 19, 309, 110) and g.zone_of(h) == "hand":
        if ev == 110:
            g.phase = "battle"
        g.call(h, next((c for c in ("FL", "FR", "BL", "BC", "BR") if g.p[0].circles[c] is None), "FL"))   # an open RC
                                                                                                            # first
        g.phase = "main"
        return True
    if ev in (5, 330) and g.card(h).is_unit and g.card(h).type != cdb.T_G:   # 2026-11-19 (G-CB03 forerunners): this card
        c = g.card(h)                                     # is the vanguard and a unit of its clan rides on it for real
        rider = next((u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).clan == c.clan
                      and g.card(u).grade == c.grade + 1), None) or next(
            (u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).clan == c.clan and g.inst[u].cid != c.id), None)
        if rider is None:
            return False
        _set_vg(g, 0, h)
        g.phase = "ride"
        g._place_vg(0, rider, h)
        g.phase = "main"
        return True
    gguard = g.card(h).type == cdb.T_G and any(22 in a.circles for a in g.card(h).abilities)
    if (ev == 311 or (ev == 6 and gguard)) and g.vg(1) is not None and g.vg(0) is not None:   # 2026-11-19 (G-FC03 G
        for side in (0, 1):                               # 2026-12-07: a G guard needs both vanguards grade 3+ (gunits.c
            if g.grade(g.vg(side)) < 3:                   # gb_available; circle 22 opens only then since Engine._zone_ok's
                g3 = next((u for u in g.p[side].deck if g.card(u).is_unit and g.card(u).type != cdb.T_G   # 2026-12-07 fix:
                           and g.card(u).grade >= 3), None)                                               # 20 G guardian rows
                if g3 is not None:                                                                        # "did not start")
                    _set_vg(g, side, g3)
        for u in [x for x in g.p[0].gzone if x != h and g.inst[x].face_down]:   # every other G guardian gets its own cost
            for a in g.card(u).abilities:                 # (a Heal), so it cannot use up the forced one's (G-BT07/016 #1 never
                if 22 in a.circles:                       # started); they all stay (test_gguard_spec #7: two in one battle)
                    _meet_more(g, {"cards": g.db, "name_parts": g.parts}, g.card(u), a, u)
        g.tp, g.phase = 1, "battle"                       # guardians): the guard step comes from a real attack of the
        g.inst[g.vg(1)].rested = False                    # opponent's vanguard on yours; its own 311 row calls it (6)
        if ev == 6:                                       # its call row's cost (a Heal to discard) in hand
            for a in g.card(h).abilities:
                if 22 in a.circles:
                    _meet_more(g, {"cards": g.db, "name_parts": g.parts}, g.card(h), a, h)
        g._do_attack(1, ("attack", "VC", "VC", False), None)
        return True
    if ev in (6, 283, 610) and g.zone_of(h) == "hand" and g.vg(1) is not None and g.vg(0) is not None:
        g.tp, g.phase = 1, "battle"                       # 2026-11-19 (G-BT07): guard with this card from the hand for
        g.inst[g.vg(1)].rested = False                    # real (283 / 610 / 6 fire in Game._do_guard)
        g._do_attack(1, ("attack", "VC", "VC", False), None)
        from .players import GreedyPlayer
        settle = GreedyPlayer(1)
        for _ in range(60):
            g._run()
            if not g.pending or g.over or g.pending[1] == "guard":
                break
            g.apply(settle.choose(g, g.legal_moves()))
        gm = [m for m in (g.legal_moves() if g.pending and g.pending[1] == "guard" else []) if m[0] == "guard" and m[1] == h]
        if not gm:
            return False
        g.apply(gm[0])
        return True
    return False


def _attack(g, h, ab):
    """Events 3 / 12 (this unit attacks / attacks a vanguard), 2026-11-13: a real attack on the vanguard, boosted when the
    ability's step 0 asks for a boost (condition 44) and a booster fits behind this unit's circle."""
    pos = g.pos_of(h)
    if g.zone_of(h) != "circle" or pos not in ("FL", "FR", "VC"):
        return False
    boost = any(c.get("kind") == 44 for st in ab.st[:1] for c in st["conditions"])
    behind = {"FL": "BL", "FR": "BR", "VC": "BC"}[pos]
    if boost:
        pl = g.p[0]
        b = next((u for u in pl.deck if g.card(u).is_unit and g.card(u).grade <= 1 and g.has_skill(u, cdb.SK_BOOST)), None)
        if b is None:
            return False
        _to_circle(g, b, behind)
        g.inst[b].rested = False
    g.inst[h].rested = False
    g.phase = "battle"
    g._do_attack(0, ("attack", pos, "VC", boost), None)
    return True


EVENT_CARD = {269: "top", 337: "top", 303: "top", 27: "opp_rg", 328: "opp_rg", 242: "opp_rg", 590: "opp_rg", 298: "own_rg", 64: "own_rg",
              120: "own_rg", 162: "own_rg", 256: "own_rg", 295: "own_rg", 395: "own_rg", 171: "own_rg",
              193: "soul", 119: "vg", 230: "vg", 591: "vg", 391: "damage", 317: "hand", 54: "own_rg", 307: "own_rg",
              316: "own_rg", 294: "vg", 40: "vg", 176: "own_rg", 80: "own_rg", 369: "own_rg", 401: "own_rg",
              905: "own_rg", 906: "own_rg", 907: "soul", 916: "soul"}   # 916 = your rear-guard put into soul (G-BT06/079)


def _subject(g, h, ev):
    """The event card a forced trigger names (zone 0x2e): the revealed top card, an opponent's rear-guard, ..."""
    want = EVENT_CARD.get(ev)
    me, op = g.p[0], g.p[1]
    if want == "top" and me.deck:
        return me.deck[-1]
    if want == "opp_rg":
        return next((u for c, u in op.circles.items() if c != "VC" and u is not None), g.vg(1))
    if want == "own_rg":
        return next((u for c, u in me.circles.items() if c != "VC" and u is not None and u != h), h)
    if want == "vg":
        return g.vg(0)
    if want == "soul" and me.soul:
        return me.soul[-1]
    if want == "damage" and me.damage:
        return me.damage[-1]
    if want == "hand" and me.hand:
        return me.hand[-1]
    return h


def run_one(db, deck, card, ab, seed=1):
    res = collections.Counter()
    notes = []
    try:
        g, h = board(db, deck, card, ab, seed)
    except Exception as ex:                               # noqa: BLE001
        return {"result": "board failed", "error": f"{type(ex).__name__}: {ex}"}
    probe = Probe(db)
    g.probe = probe
    key = f"{card.id}#{ab.index}"
    ev = (ab.events[0] & 0xFFFF) if ab.events else None
    agents = [GreedyPlayer(seed), GreedyPlayer(seed + 1)]
    try:
        if ab.kind == 1:
            g._cc = None
            g._cont()
        elif ab.kind == 2 and ev in (3, 12) and _attack(g, h, ab):
            g._run()
        elif ab.kind == 2 and ev is not None:
            if not _event_place(g, h, ev):
                subject = _subject(g, h, ev)
                why = g._trigger_check(ab, card.id, h, ev, subject, None, {})
                if why is not None:
                    notes.append(f"trigger check refused: {why}")
                    g.standby.append({"player": 0, "holder": h, "ab": ab, "cid": card.id,
                                      "ctx": {"subject": subject, "fsub": None, "event": ev}})
            g._run()
        elif ab.kind == 3:
            g._cc = None
            acts = [m for m in g._act_moves(0) if m[1] == h and m[3] == ab.index]
            if acts:
                g.pending = (0, "main", None)
                g.apply(acts[0])
            else:
                why = probe.why.get((card.id, ab.index))
                notes.append("not playable here: " + (", ".join(why) if why else "?"))
                f = ip.Frame(ab, 0, h, card.id, "act")
                g.frames.append(f)
                probe.started(g, f)
                g._run()
        elif ab.kind == 8:                                # Stride (2026-11-13): the Stride itself, cost and all
            g.p[0].strode_turn = -1
            g._do_stride(0, ("stride", h), None)
            g._run()
        elif ab.kind == 4:
            if g.zone_of(h) != "hand":
                g.move(h, "hand")
            f = ip.Frame(ab, 0, h, card.id, "order", {"flags": set()})
            g.move(h, "order_area")
            g.frames.append(f)
            probe.started(g, f)
            g._run()
        steps = 0
        while g.pending and not g.over and steps < 200 and (g.frames or g.standby or g.pending[1].startswith("ab_")
                                                             or g.pending[1] == "auto_order"):
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
            steps += 1
        g.validate()
    except Exception as ex:                               # noqa: BLE001
        tb = traceback.format_exc().strip().splitlines()
        return {"result": "error", "error": f"{type(ex).__name__}: {ex}", "where": tb[-3:], "notes": notes,
                "log": (g.log_lines or [])[-12:]}
    c = probe.c.get((card.id, ab.index), collections.Counter())
    if ab.kind == 8:
        result = "resolved" if g.vg(0) == h else "did not start"
    elif ab.kind == 1:
        result = "applied" if c.get("cont applied") else ("condition false" if c.get("cont condition false")
                                                           else "not read (not on a circle where it works)")
    elif c.get("completed"):
        result = "resolved"
        if c.get("cost declined"):
            result = "resolved, cost declined"
    elif c.get("cancelled (condition false)"):
        result = "cancelled: step-0 condition false"
    elif c.get("started"):
        result = "started, not finished"
    else:
        result = "did not start"
    gaps = [k for k in c if k.startswith("NOT IMPLEMENTED")]
    flags = [k for k in c if k.startswith(("cost paid, every", "Counter Blast", "Soul Blast", "step "))]
    return {"result": result, "notes": notes, "gaps": gaps, "flags": flags,
            "log": [x for x in (g.log_lines or [])[-14:]]}


def run_all(only=None, out=OUT):
    db = cdb.load_db()
    cards = db["cards"]
    decks, _unc = generate(db)
    deck_of = {}
    for did, deck, cov in decks:
        for c in cov:
            deck_of.setdefault(c, (did, deck))
    # --only updates its entries and keeps the rest (2026-11-18: a G-only run had replaced every old-mode result)
    results = json.loads(out.read_text(encoding="utf-8")) if only and out.exists() else {}
    n = 0
    for cid, (did, deck) in sorted(deck_of.items()):
        card = cards[cid]
        if only and not re.search(only, card.code):
            continue
        for ab in card.abilities:
            if ab.kind == 0 or (ab.kind == 1 and re.search(r"Lord|Sentinel", "")):
                continue
            r = run_one(db, deck, card, ab, seed=cid)
            r["deck"] = did
            results[f"{cid}#{ab.index}"] = r
            n += 1
    out.write_text(json.dumps(results), encoding="utf-8")
    return results


def main(args):
    res = run_all(args.only)
    cnt = collections.Counter(r["result"] for r in res.values())
    print(f"{len(res)} abilities forced: " + ", ".join(f"{k} {v}" for k, v in cnt.most_common()))
    print(f"-> {OUT}")
