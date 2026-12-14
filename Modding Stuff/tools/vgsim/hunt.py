"""Card-effect bug hunt: play decks for many checked fights and watch every ability of every card.

Decks: every CPU recipe, every deck list (decks/*.txt, decks/from_games) that resolves, and generated decks so that
every card of every card mod (mods/<id>/data/cards.json) is played. Each deck plays a mirror (the same deck on both
sides, greedy players), so both players hold its cards.

Per ability (card id, row index) the Probe counts: triggered / started / completed / cancelled (step-0 condition
false at resolution) / cost declined / cost unpayable, why an AUTO did NOT trigger when its event happened (zone,
Limit Break gate, trigger filter, ...), why an ACT was not offered, CONT steps applied or not, unknown codes met while
resolving, 1/Turn printed but resolved twice in a turn, Counter / Soul Blast paid more than printed, costs paid while
every effect found nothing to act on. Crashes and failed state checks are kept with the ability that resolved last.

    python -E -X utf8 -m vgsim hunt --plan                 list the decks and the cards no deck can hold
    python -E -X utf8 -m vgsim hunt -n 1000 -j 14           play every deck (resumable: runs/hunt/<deck>.json)
"""
from __future__ import annotations

import collections
import json
import re
import time
import traceback
from pathlib import Path

from . import carddb as cdb
from . import codebook as cb
from . import decklists

OUT = cdb.RUNS / "hunt"   # resumable per-deck results: one per pool
MINE = cdb.RUNS / "hunt_mine"                 # the player's own decks (DD2 deck library), hunt --mine
MODS = cdb.MODS_ROOT
PLAYABLE = {cdb.T_UNIT, cdb.T_TRIGGER, cdb.T_ORDER, cdb.T_BLITZ, cdb.T_SET_ORDER, cdb.T_BASE_ORDER}
TYPE_NAMES = {3: "token", 9: "Prison set order", 10: "World set order", 22: "G unit", 28: "marker",
              29: "ride deck crest", 31: "token set order", 38: "Lunarite order", 39: "Blessing order"}
NUM = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5}


# ---------------------------------------------------------------------- text expectations
def expectations(text):
    """What a printed ability says it does, for the checks that compare with what happened."""
    t = (text or "").replace("−", "-")
    granted = re.search(r'"((?:[A-Z][\w ]*-)?\{(?:AUTO|ACT|CONT)\}.*?)"', t)
    if "[hidden row given by" in t and granted:          # a hidden row holding a granted ability: judge it by that
        t = granted.group(1)                              # quoted text, not its parent's (BT14/006 #3, EB10/003 #3)
    elif "[hidden row given by" in t:                     # a scheduled (delayed) part: its giver's 1/Turn is the giver's
        t = re.sub(r"\[1/turn\]|1/Turn|cannot be used for the rest of that (turn|battle)", "", t, flags=re.I)
        #                                                   (G-BT03/015 #3 ran twice: two steps of #2 schedule it)
    own = re.sub(r'"(?:[A-Z][\w ]*-)?\{(AUTO|ACT|CONT)\}.*?"', '"GRANT"', t)
    cost = re.match(r"[^\[]*?:\s*\[([^\]]*)\]", own)
    ct = cost.group(1) if cost else ""
    ct = " ".join([ct] + re.findall(r"\{COST\}\[([^\]]*)\]", own))   # every cost of the text (D-BT13/030: two SB1)
    cb_n = sum(int(x) for x in re.findall(r"\{CB:(\d+)\}", ct))
    sb_n = sum(int(x) for x in re.findall(r"\{SB:(\d+)\}", ct)) + \
        sum(int(x) for x in re.findall(r"Soul-Blast (\d+)", ct))
    return {"once": "1/turn" in own.lower() or "cannot be used for the rest of that turn" in own,   # G texts: "[1/turn]"
            "once_battle": "cannot be used for the rest of that battle" in own,
            "cb": cb_n, "sb": sb_n, "has_cost": bool(ct), "most": most_cards(own)}


def most_cards(text):
    """The biggest card count the text prints (an upper bound for the cards one effect may move), None when the text
    moves an open number of cards (all / each / every / as many / equal to / for each)."""
    t = re.sub(r"\{[^}]*\}", " ", text)                  # markup: {CB:1}, {i:30}, circles
    if re.search(r"\b(all|each|every|as many|equal to|any number|the same number|for each)\b", t, re.I):
        return None
    t = re.sub(r"\bgrade \d+|\d+/(turn|fight)|[+-]\d+|\d{2,}|#\d+", " ", t, flags=re.I)   # grades, 1/Turn, bonuses,
    #                                                                       power, "[hidden row given by #0]"
    ns = [int(x) for x in re.findall(r"\b(\d)\b", t)] + \
        [NUM[w.lower()] for w in re.findall(r"\b(one|two|three|four|five)\b", t, re.I)]
    return max(ns) if ns else None


# ---------------------------------------------------------------------- the probe
class Probe:
    """Counts what every ability did during a deck's fights (engine/interp call it when game.probe is set)."""

    def __init__(self, db):
        self.db = db["cards"] if "cards" in db else db
        self.c = collections.defaultdict(collections.Counter)    # (cid, idx) -> counters
        self.why = collections.defaultdict(collections.Counter)  # (cid, idx) -> reasons it did not trigger / offer
        self.samples = collections.defaultdict(list)             # (cid, idx, what) -> [(game, seed, first, turn)]
        self.per_turn = collections.Counter()
        self.game = (0, 0, 0)
        self.last = None
        self._exp = {}

    def key(self, cid, idx):
        return (int(cid), int(idx))

    def exp(self, cid, idx):
        k = (cid, idx)
        if k not in self._exp:
            c = self.db.get(cid)
            self._exp[k] = expectations(cb.ability_texts(c).get(idx, "")) if c else expectations("")
        return self._exp[k]

    def sample(self, k, what, g):
        s = self.samples[(k[0], k[1], what)]
        if len(s) < 3:
            s.append((self.game[0], self.game[1], self.game[2], g.turn))

    # engine hooks
    def triggered(self, g, a, cid, holder, event):
        self.c[self.key(cid, a.index)]["triggered"] += 1

    def not_triggered(self, g, a, cid, holder, event, why):
        self.why[self.key(cid, a.index)][why] += 1

    def act_seen(self, g, ab, giver, uid, why):
        k = self.key(giver, ab.index)
        if why is None:
            self.c[k]["offered"] += 1
        else:
            self.why[k][why] += 1

    def cont(self, giver, idx, ok):
        self.c[(int(giver), int(idx))]["cont applied" if ok else "cont condition false"] += 1

    def started(self, g, f):
        k = self.key(f.cid, f.ab.index)
        self.c[k]["started"] += 1
        self.last = (k, g.turn)
        if f.kind in ("auto", "act"):
            t = (self.game[0], g.turn, f.holder, k)
            self.per_turn[t] += 1
            n = self.per_turn[t]
            if n == 2 and self.exp(*k)["once"]:
                self.c[k]["1/Turn printed, resolved twice in a turn"] += 1
                self.sample(k, "once", g)
            if n == 4 and f.kind == "auto":
                self.c[k]["resolved 4+ times in a turn"] += 1
                self.sample(k, "often", g)
            if g.battle is not None and self.exp(*k)["once_battle"]:
                tb = (self.game[0], g.turn, id(g.battle), f.holder, k)
                self.per_turn[tb] += 1
                if self.per_turn[tb] == 2:
                    self.c[k]["once per battle printed, resolved twice in a battle"] += 1
                    self.sample(k, "once", g)

    def finished(self, g, f):
        k = self.key(f.cid, f.ab.index)
        ctx = f.ctx
        self.last = (k, g.turn)
        if ctx.get("cancelled"):
            self.c[k]["cancelled (condition false)"] += 1
            if 0 in (ctx.get("unpayable") or ()):        # interp.run also cancels on an unpayable step-0 AUTO cost
                self.c[k]["of those: step-0 cost unpayable"] += 1   # (G-CB03/Re:01 Olyvia, 2026-11-20)
            return
        if ctx.get("declined"):
            self.c[k]["cost declined"] += 1
        if ctx.get("unpayable"):
            self.c[k]["cost unpayable"] += 1
        self.c[k]["completed"] += 1
        paid = ctx.get("costs_paid", [])
        e = self.exp(*k)
        cbp = sum(n for t, n in paid if t == 1)
        sbp = sum(n for t, n in paid if t in (2, 22))
        if f.kind == "act" and f.prepaid:
            pass
        if e["cb"] and cbp > e["cb"]:
            self.c[k][f"Counter Blast {cbp} paid, {e['cb']} printed"] += 1
            self.sample(k, "cb", g)
        if e["sb"] and sbp > e["sb"]:
            self.c[k][f"Soul Blast {sbp} paid, {e['sb']} printed"] += 1
            self.sample(k, "sb", g)
        fx = ctx.get("fx", [])
        if paid and fx and all(n == 0 for _a, _amt, n, _m in fx if _a not in (12, 25, 65, 7, 5, 289, 530, 442)):
            if any(a not in (12, 25, 65, 7, 5, 289, 530, 442) for a, _amt, _n, _m in fx):
                self.c[k]["cost paid, every effect found nothing"] += 1
                self.sample(k, "empty", g)
        most = e["most"]
        moved = max((m for _a, _amt, _n, m in fx), default=0)
        if most is not None and moved > most:
            self.c[k][f"INVARIANT: one effect moved {moved} cards, the text counts at most {most}"] += 1
            self.sample(k, "inv", g)
        for st in ctx.get("skipped", []):
            self.c[k][f"step {st} skipped (condition false)"] += 1

    def unknown(self, g, kind, code, frame):
        if frame is not None:
            k = self.key(frame.cid, frame.ab.index)
            self.c[k][f"NOT IMPLEMENTED: {kind} {code}"] += 1
            self.sample(k, f"unknown {kind} {code}", g)

    # results
    def dump(self):
        return {"c": {f"{a}#{b}": dict(v) for (a, b), v in self.c.items()},
                "why": {f"{a}#{b}": dict(v) for (a, b), v in self.why.items()},
                "samples": {f"{a}#{b}#{w}": v for (a, b, w), v in self.samples.items()}}


# ---------------------------------------------------------------------- decks
def mod_cards():
    """{mod id: [card ids]} of every card mod."""
    out = {}
    for f in sorted(d / "data" / "cards.json" for d in cdb.mod_dirs() if (d / "data" / "cards.json").exists()):
        out[f.parent.parent.name] = [c["card_id"] for c in json.loads(f.read_text(encoding="utf-8"))]
    return out


def _spread(ids, size, cards, heal=False):
    """Chunks of at most `size` cards with no two prints of one name (they share the 4-copy limit) and, for
    triggers, at most one heal trigger."""
    out = []
    for g in ids:
        for ch in out:
            if len(ch) < size and all(cards[x].name != cards[g].name for x in ch) and not (
                    heal and cards[g].trigger_kind == cdb.TR_HEAL and
                    any(cards[x].trigger_kind == cdb.TR_HEAL for x in ch)):
                ch.append(g)
                break
        else:
            out.append([g])
    return out


def _counts_ok(main, cards):
    names = collections.Counter(cards[c].name for c in main)
    return all(v <= 4 for v in names.values())


def generate(db):
    """[(deck id, Deck, [card ids it is meant to cover])] so every playable card of every mod is in a deck, and
    {card id: reason} for the cards no deck can hold."""
    cards = db["cards"]
    retail = [c for c in cards.values() if not c.mod]
    out, uncovered = [], {}
    for mod, ids in mod_cards().items():
        groups = collections.defaultdict(list)
        for cid in ids:
            c = cards.get(cid)
            if c is None:
                uncovered[cid] = (mod, "not in the card database (mod not installed?)")
                continue
            if c.type not in PLAYABLE and c.type != cdb.T_G:      # G units: the decks' G zone (below)
                uncovered[cid] = (mod, f"{TYPE_NAMES.get(c.type, 'card type %d' % c.type)}: vgsim cannot put it in a deck")
                continue
            key = (c.reg, c.clan if c.reg == cdb.VINTAGE else c.nation)
            groups[key].append(cid)
        for (reg, kin), gids in sorted(groups.items()):
            nation = cards[gids[0]].nation
            pool = [c for c in retail if c.reg == reg and c.type in PLAYABLE]
            # fill tiers: the same clan (vintage) / nation (standard), then the same nation, then the regulation
            tier1 = [c for c in pool if (c.clan == kin if reg == cdb.VINTAGE else c.nation == kin) and kin]
            tier2 = [c for c in pool if nation and c.nation == nation and c not in tier1]
            fill = tier1 + tier2 + [c for c in pool if c not in tier1 and c not in tier2 and c.nation in (0, 1)]
            units = [g for g in gids if cards[g].type == cdb.T_UNIT]
            trig = [g for g in gids if cards[g].type == cdb.T_TRIGGER]
            orders = [g for g in gids if cards[g].is_order]
            gunits = [g for g in gids if cards[g].type == cdb.T_G][:16]   # every deck of the clan gets them in its G zone,
            gunits = [g for g in gunits for _ in range(min(4, 16 // len(gunits)))] if gunits else []   # copies: G-zone costs
            # 2026-11-20 G-CB03/Re:01 Olyvia: "turn a face-down card named <this> face up" needs a second copy (one copy each
            # when 9+ G units): spare G zone slots go first to G units whose cost names their own card name
            selfcost = [g for g in dict.fromkeys(gunits) if any(
                (e.get("filter", 0) & 0xFFFF) == 1 and e.get("filter_value") in cards
                and cards[e["filter_value"]].name == cards[g].name for a in cards[g].abilities for st in a.st
                for e in st["costs"])]
            for g in selfcost + [g for g in dict.fromkeys(gunits) if g not in selfcost]:
                if len(gunits) < 16 and gunits.count(g) < 2:
                    gunits.insert(gunits.index(g), g)
            g3 = sorted({cards[g].name: g for g in units if cards[g].grade >= 3}.values())[:3]   # the vanguard line
            rest = [g for g in units if g not in g3] + orders
            by_gate = collections.defaultdict(list)                  # cards that need the same vanguard together
            for g in rest:
                by_gate[str(_vg_gate(cards[g]))].append(g)
            parts = [ch for _k, grp in sorted(by_gate.items()) for ch in _spread(grp, 7, cards)] or [[]]
            tparts = _spread(trig, 4, cards, heal=True) or [[]]      # every print of every trigger gets its turn
            parts += [[] for _ in range(len(tparts) - len(parts))]
            allg3 = [c for c in [cards[g] for g in units] + fill if c.type == cdb.T_UNIT and c.grade >= 3]
            for k, part in enumerate(parts):
                line = _gate_line(g3, part, allg3, db)
                # a Legion needs its mate in the deck (2026-11-10: Mega-flare's Legion searched a deck without Dual-flare)
                names = {cards[m].name for g in line + part for m in legion_mates(cards[g]) if m in cards}
                part = part + [m for m in gids if cards[m].name in names and m not in part and m not in line]
                have_names = {cards[m].name for m in part + line}       # a mate from another set (G-BT01/006 The X's is retail
                for nm in sorted(names - have_names):                   # BT05/005): one printing of it, same regulation
                    m = min((c.id for c in cards.values() if c.name == nm and c.reg == reg and c.type == cdb.T_UNIT), default=None)
                    if m is not None:
                        part = part + [m]
                deck = _build(db, reg, line, part, tparts[k % len(tparts)], fill, cards)
                if deck is not None and gunits:                       # game setup puts type-22 cards of `main` in the G zone
                    deck.main = deck.main + gunits
                    part = part + gunits
                if deck is None:
                    for g in part:
                        uncovered.setdefault(g, (mod, "no legal deck could be built around it"))
                    continue
                did = f"gen_{mod}_{'v' if reg == cdb.VINTAGE else 's'}{kin}_{k + 1}"
                deck.name = f"{did} (generated: {mod}, {'clan' if reg == cdb.VINTAGE else 'nation'} {kin})"
                have = set(deck.main) | set(deck.ride) | {deck.starter}
                out.append((did, deck, sorted((set(part) | set(line) | set(tparts[k % len(tparts)])) & have)))
    # rows that name a vanguard of ANOTHER clan (the Яeverse units' hidden rows under "Omega" Glendios, "Яeverse" Cradle and
    # Halcion, 2026-11-10: 78 rows no deck could reach): decks led by that vanguard with those cards as rear-guards
    lead = collections.defaultdict(set)
    for ids in mod_cards().values():
        for cid in ids:
            x = cards.get(cid)
            if x is not None and x.type == cdb.T_UNIT:
                for a in x.abilities:
                    for st in a.st:
                        for cn in st.get("conditions", []):
                            v = cn.get("filter_value")
                            if cn.get("kind") == 5 and cn.get("zone") == 0x20001 and (cn.get("filter", 0) & 0xFFFF) == 1                                     and v in cards and cards[v].clan != x.clan and cards[v].reg == x.reg:
                                lead[v].add(cid)
    for v, xs in sorted(lead.items()):
        reg, kin = cards[v].reg, cards[v].clan
        fill = [c for c in cards.values() if c.mod and c.reg == reg and c.clan == kin and c.type in PLAYABLE and
                (c.type != cdb.T_UNIT or c.grade < 3)] +                [c for c in retail if c.reg == reg and c.type in PLAYABLE and c.nation in (0, cards[v].nation)]
        xs = sorted(xs)
        for k in range(0, len(xs), 4):
            deck = _build(db, reg, [v], xs[k:k + 4], [], fill, cards)
            if deck is None:
                continue
            did = f"gen_lead{v}_{k // 4 + 1}"
            deck.name = f"{did} (generated: {cards[v].name} with other clans' cards that name it)"
            out.append((did, deck, sorted((set(xs[k:k + 4]) | {v}) & (set(deck.main) | {deck.starter}))))
    covered = {c for _d, _deck, ids in out for c in ids}
    for mod, ids in mod_cards().items():
        for cid in ids:
            if cid not in covered and cid not in uncovered and cid in cards:
                uncovered[cid] = (mod, "not placed in a generated deck")
    return out, uncovered


OPP_ZONE_LOWS = {0xE, 0xF, 0x10, 0x11, 0x13, 0x14, 0x18}


def legion_mates(card):
    """Card ids a Legion ability (action 441) of the card searches for (its select by card id, filter type 1; Alfred Exiv
    names two: "Blaster Blade" or "Blaster Blade Seeker")."""
    out = []
    for a in card.abilities:
        if any(e.get("action") == 441 for st in a.st for e in st.get("effects", [])):
            for st in a.st:
                for s in st.get("selects", []):
                    out += [s.get(k + "_value") for k in ("filter", "filter2", "filter3") if (s.get(k, 0) & 0xFFFF) == 1]
    return out


def _vg_gate(card):
    """The vanguard the card's gates ask for: ((filter type, value), ...) of the first step-0 condition on your
    vanguard (zone 0x2xxxx, kind 5) that names a card (1, 9) or a name part (2), else None."""
    for a in card.abilities:
        for st in a.st[:1]:
            for c in st.get("conditions", []):
                if c.get("zone", 0) >> 16 != 2 or c.get("kind") != 5 or (c.get("zone", 0) & 0xFFFF) in OPP_ZONE_LOWS:
                    continue
                pairs = [(c.get(k, 0), c.get(k + "_value")) for k in ("filter", "filter2", "filter3")
                         if (c.get(k, 0) & 0xFFFF) in (1, 2, 9)]
                if pairs:
                    return tuple(pairs)
    return None


def _meets(c, gate, db):
    """Does card c meet the gate's name filters (a pair is ORed with the next when its type's high half is 2)."""
    res = None
    for k, (t, v) in enumerate(gate):
        ok = (v in db["cards"] and c.name == db["cards"][v].name) if (t & 0xFFFF) in (1, 9)             else cdb.has_name_part(c, v, db["name_parts"])
        res = ok if res is None else ((res or ok) if gate[k - 1][0] >> 16 == 2 else (res and ok))
    return bool(res)


def _gate_line(g3, part, allg3, db):
    """The grade 3 line, led by a grade 3 that meets the vanguard gate most of the part's cards ask for."""
    want = collections.Counter(_vg_gate(db["cards"][g]) for g in part)
    want.pop(None, None)
    for gate, _n in want.most_common():
        for c in allg3:
            if _meets(c, gate, db):
                return [c.id] + [g for g in g3 if g != c.id][:2]
    return g3


def _build(db, reg, g3, part, trig, fill, cards):
    """50 cards: the group's grade 3 line (vanguard gates), the part's cards (3 copies), the group's triggers, then
    retail cards of the clan / nation for the grades and the 16 triggers. Standard: a ride deck G1-G3 + starter."""
    main = []

    def add(cid, n):
        for _ in range(n):
            if _counts_ok(main + [cid], cards):
                main.append(cid)

    for g in part:
        add(g, 3 if len(part) <= 7 else 2)
    for g in g3:
        add(g, 2 if len(g3) > 1 else 4)
    heal = 0
    for g in trig:
        if cards[g].trigger_kind == cdb.TR_HEAL:
            n = min(4 - heal, 4)
            heal += n
            add(g, n)
        else:
            add(g, 4)
    trig_n = sum(1 for c in main if cards[c].type == cdb.T_TRIGGER)
    rtrig = [c.id for c in fill if c.type == cdb.T_TRIGGER and c.trigger_kind != cdb.TR_OVER]
    rtrig.sort(key=lambda cid: cards[cid].trigger_kind != cdb.TR_HEAL)   # 4 heals first, as real decks (2026-11-19: G
    #                                                     guardians' Heal-discard cost never payable in heal-less decks)
    for cid in rtrig:
        if trig_n >= 16:
            break
        if cards[cid].trigger_kind == cdb.TR_HEAL and heal >= 4:
            continue
        before = len(main)
        add(cid, min(4, 16 - trig_n))
        added = len(main) - before
        trig_n += added
        if cards[cid].trigger_kind == cdb.TR_HEAL:
            heal += added
    while trig_n > 16:                                       # too many of the set's own triggers: drop extras
        for c in reversed(main):
            if cards[c].type == cdb.T_TRIGGER:
                main.remove(c)
                trig_n -= 1
                break
    want = {3: 8, 2: 10, 1: 12, 0: 1}
    size = 50 if reg == cdb.VINTAGE else 50
    for grade in (3, 2, 1, 0):
        have = sum(1 for c in main if cards[c].type == cdb.T_UNIT and cards[c].grade == grade)
        pool = [c.id for c in fill if c.type == cdb.T_UNIT and c.grade == grade and not c.sentinel]
        for cid in pool:
            if have >= want[grade] or len(main) >= size:
                break
            before = len(main)
            add(cid, min(4, want[grade] - have))
            have += len(main) - before
    pool = [c.id for c in fill if c.type == cdb.T_UNIT and c.grade in (1, 2)]
    for cid in pool:
        if len(main) >= size:
            break
        add(cid, min(4, size - len(main)))
    while len(main) > size:
        for c in reversed(main):
            if cards[c].type != cdb.T_TRIGGER and c not in part and c not in g3:
                main.remove(c)
                break
        else:
            main.pop()
    if len(main) != size:
        return None
    g0 = [c for c in main if cards[c].type == cdb.T_UNIT and cards[c].grade == 0]
    starters = [c.id for c in fill if c.type == cdb.T_UNIT and c.grade == 0]
    ride = []
    if reg == cdb.VINTAGE:
        if g0:
            starter = g0[0]
            main.remove(starter)
        else:
            if not starters:
                return None
            starter = starters[0]
            spare = [c for c in reversed(main) if cards[c].type == cdb.T_UNIT and c not in part and c not in g3] or                 [c for c in reversed(main) if cards[c].type == cdb.T_UNIT and main.count(c) > 1]
            if not spare:
                return None
            main.remove(spare[0])                           # make room for the starter (it counts in the 50)
    else:
        starter = g0[0] if g0 else (starters[0] if starters else None)
        if starter is None:
            return None
        for grade in (1, 2, 3):
            pick = (g3[0] if grade == 3 and g3 and g3[0] in main else None) or \
                next((c for c in main if cards[c].type == cdb.T_UNIT and cards[c].grade == grade), None) or \
                next((c.id for c in fill if c.type == cdb.T_UNIT and c.grade == grade), None)
            if pick is None:
                return None
            ride.append(pick)
    return cdb.Deck(recipe=0, reg=reg, name="", starter=starter, main=main, ride=ride, ai_file=0, problems=[])


def all_decks(db, games=True):
    """[(deck id, Deck, covers)] for the hunt: CPU recipes, deck lists, generated mod decks."""
    out = []
    for reg in sorted(db["recipes"]):
        for rid in sorted(db["recipes"][reg]):
            d = cdb.load_deck(rid, reg, db)
            if not d.problems:
                out.append((f"recipe_{cdb.REG_NAME[reg]}_{rid}", d, []))
    for path, reg in decklists.all_lists(include_games=games):
        d = decklists.load(path, db, reg)
        if not d.problems:
            rel = path.relative_to(decklists.DECKS).as_posix()
            out.append(("list_" + re.sub(r"[^A-Za-z0-9]+", "_", rel)[:90], d, []))
    gen, _unc = generate(db)
    out += gen
    return out


# ---------------------------------------------------------------------- running
def main(args):
    db = cdb.load_db()
    reg = {"standard": cdb.STANDARD, "vintage": cdb.VINTAGE}.get(args.reg)
    if args.plan:
        decks = all_decks(db, not args.no_games)
        _gen, unc = generate(db)
        kinds = collections.Counter(d[0].split("_")[0] for d in decks if reg is None or d[1].reg == reg)
        print(f"{sum(kinds.values())} decks: " + ", ".join(f"{k} {v}" for k, v in kinds.items()))
        print(f"{len(unc)} mod cards no deck can hold:")
        for cid, (mod, why) in sorted(unc.items(), key=lambda x: (x[1][0], x[0])):
            c = db["cards"].get(cid)
            print(f"  {mod} {c.code if c else cid} {c.name if c else ''}: {why}")
        return
    run_all(args.games, args.jobs, not args.no_games, args.seed, not args.no_check, args.only, reg=reg,
            out=MINE if args.mine else OUT, mine=args.mine)


MAX_DECISIONS = 20000                                    # a fight past this many decisions loops (no real fight comes close)
OFF_PLAY = ("deck", "drop", "soul", "damage", "bind")    # zones where a card is a new card: no power / critical bonus left


def quiet_checks(g, probe):
    """Invariants at a quiet point (a main-phase decision with nothing resolving and no battle). Rule breaches
    (a missed loss) raise; leftovers are counted on the ability that resolved last (where the bug most likely is)."""
    for i, pl in enumerate(g.p):
        lim = (g.pstatus(i, "lose_damage") or (6,))[0] or 6
        if len(pl.damage) >= lim or not pl.deck:
            raise AssertionError(f"rule check missed: player {i} has {len(pl.damage)} damage / {len(pl.deck)} deck cards "
                                 "and the fight goes on")
    for i, pl in enumerate(g.p):   # 2026-12-11 Yasuie Gouma G-BT10/008: G units on RC go to the G zone face up at the end of the
        for rc, u in pl.circles.items():   # turn (card reminder text); the exe returns only the VC G unit, so the card's own row must
            if rc != "VC" and u is not None and g.card(u).type == cdb.T_G and 0 < g.inst[u].placed < g.turn:
                k = probe.key(g.inst[u].cid, 0)              # on the G unit that stayed (its #0), not on whatever resolved last
                probe.c[k]["INVARIANT: a G unit called to RC on an earlier turn is still on RC"] += 1
                probe.sample(k, "inv", g)
    for u, ins in g.inst.items():
        stale = [m for m in ins.mods if m[2] == -1 or 0 < m[2] < g.turn]
        left = ins.zone in OFF_PLAY and [m for m in ins.mods if m[0] in ("power", "shield", "crit", "drive")]
        if (stale or left) and probe.last:
            what = "an expired effect is still on a card" if stale else f"a card in the {ins.zone} kept a bonus"
            probe.c[probe.last[0]][f"INVARIANT: {what}"] += 1
            probe.sample(probe.last[0], "inv", g)


def play_one(db, deck, s, first, probe, check):
    """One mirror fight; returns the Game (raises on a crash, a loop or a broken invariant)."""
    from .engine import Game
    from .players import CuriousPlayer as GreedyPlayer
    g = Game(db, deck, deck, seed=s, first=first, log=False)
    g.probe = probe
    agents = [GreedyPlayer(s * 2 + 1), GreedyPlayer(s * 2 + 2)]
    steps = 0
    while not g.over:
        moves = g.legal_moves()
        if not moves:
            raise RuntimeError(f"no legal moves in {g.pending}")
        g.apply(agents[g.decider].choose(g, moves))
        steps += 1
        if steps > MAX_DECISIONS:
            raise RuntimeError(f"no end after {MAX_DECISIONS} decisions (an ability loop?), turn {g.turn}")
        if check:
            g.validate()
            if (g.pending and g.pending[1] == "main" and not g.frames and not g.standby and g.battle is None
                    and not g.over):
                quiet_checks(g, probe)
    g.validate()
    return g


def run_deck(job):
    """Worker: play one deck n times (mirror, curious = greedy + every ACT once per fight), return the probe's
    counts + crashes."""
    did, deck, n, seed, check = job
    db = cdb.load_db()
    probe = Probe(db)
    crashes, unknown = [], collections.Counter()
    wins = collections.Counter()
    first_result = None
    t0 = time.time()
    for k in range(n):
        s = seed * 100003 + k
        probe.game = (k, s, k % 2)
        g = None
        try:
            g = play_one(db, deck, s, k % 2, probe, check)
            wins[g.winner] += 1
            if g.end_reason.startswith("turn limit") and probe.last:
                probe.c[probe.last[0]]["INVARIANT: the fight hit the turn limit (nobody could win?)"] += 1
                probe.sample(probe.last[0], "inv", g)
            if k == 0:
                first_result = (g.winner, g.turn, g.end_reason, [len(p.damage) for p in g.p])
        except Exception as ex:                           # noqa: BLE001 - recorded with the ability that ran last
            tb = traceback.format_exc().strip().splitlines()
            crashes.append({"game": k, "seed": s, "first": k % 2, "turn": g.turn if g else 0,
                            "error": f"{type(ex).__name__}: {ex}",
                            "where": tb[-3:], "last_ability": f"{probe.last[0][0]}#{probe.last[0][1]}" if probe.last else None})
        if g is not None:
            unknown.update({f"{a} {b}": v for (a, b), v in g.stats["unknown"].items()})
    if n > 1 and first_result is not None:              # fight 0 again after the others: state leaking between fights
        s = seed * 100003
        try:
            g = play_one(db, deck, s, 0, Probe(db), False)
            again = (g.winner, g.turn, g.end_reason, [len(p.damage) for p in g.p])
            if again != first_result:
                crashes.append({"game": 0, "seed": s, "first": 0, "turn": g.turn, "where": [],
                                "error": f"replay differs: {first_result} first, {again} after {n - 1} other fights "
                                         "(state leaks between fights)", "last_ability": None})
        except Exception:                                 # noqa: BLE001 - its crash is already recorded from fight 0
            pass
    return {"deck": did, "name": deck.name, "reg": deck.reg, "n": n, "seed": seed, "secs": round(time.time() - t0, 1),
            "wins": {str(k): v for k, v in wins.items()}, "crashes": crashes, "unknown": dict(unknown),
            "probe": probe.dump(), "cards": sorted(set(deck.main) | {deck.starter} | set(deck.ride))}


def run_all(n=1000, jobs=8, games=True, seed=7, check=True, only=None, out=OUT, reg=None, mine=False):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    db = cdb.load_db()
    decks = [(did, d, []) for did, d in decklists.library_decks(db) if not d.problems] if mine else all_decks(db, games)
    if only:
        decks = [d for d in decks if re.search(only, d[0])]
    if reg is not None:
        decks = [d for d in decks if d[1].reg == reg]
    out.mkdir(parents=True, exist_ok=True)
    todo = [(did, deck, n, seed, check) for did, deck, _cov in decks
            if not (out / f"{did}.json").exists() or json.loads((out / f"{did}.json").read_text(encoding="utf-8")).get("n") != n]
    print(f"{len(decks)} decks, {len(todo)} to play ({n} fights each, {jobs} workers)", flush=True)
    done = 0
    t0 = time.time()
    with ProcessPoolExecutor(jobs) as ex:
        futs = {ex.submit(run_deck, j): j[0] for j in todo}
        for fut in as_completed(futs):
            did = futs[fut]
            try:
                res = fut.result()
            except Exception as e:                       # noqa: BLE001
                res = {"deck": did, "n": n, "fatal": f"{type(e).__name__}: {e}"}
            (out / f"{did}.json").write_text(json.dumps(res), encoding="utf-8")
            done += 1
            if done % 10 == 0 or done == len(todo):
                print(f"  {done}/{len(todo)} decks, {time.time() - t0:.0f}s", flush=True)
    return out


# ---------------------------------------------------------------------- eager pass
EAGER = cdb.RUNS / "eager.json"


def _eager_player():
    from .players import GreedyPlayer

    class EagerPlayer(GreedyPlayer):
        """Greedy, except for one ability: its ACT is played whenever it is offered and its "you may" / optional
        cost questions are answered yes (the abilities greedy never chose)."""
        name = "eager"

        def __init__(self, seed, target):
            super().__init__(seed)
            self.target = target

        def choose(self, g, moves):
            _i, kind, ctx = g.pending
            f = ctx.get("frame") if isinstance(ctx, dict) else None
            if f is not None and (f.cid, f.ab.index) == self.target and kind == "ab_use" and ("yes",) in moves:
                return ("yes",)
            for m in moves:
                if m[0] == "act" and len(m) >= 4 and (m[2], m[3]) == self.target:
                    return m
            return super().choose(g, moves)

    return EagerPlayer


def run_eager_one(job):
    """Worker: n fights of one hunt deck in which both players use the target ability whenever they can."""
    key, did, deck, n, seed = job
    from .engine import Game
    db = cdb.load_db()
    Eager = _eager_player()
    target = tuple(int(x) for x in key.split("#"))
    probe = Probe(db)
    crashes = []
    for k in range(n):
        s = seed * 100003 + k
        probe.game = (k, s, k % 2)
        g = Game(db, deck, deck, seed=s, first=k % 2, log=False)
        g.probe = probe
        agents = [Eager(s * 2 + 1, target), Eager(s * 2 + 2, target)]
        try:
            while not g.over:
                g.apply(agents[g.decider].choose(g, g.legal_moves()))
                g.validate()
        except Exception as ex:                           # noqa: BLE001
            crashes.append({"game": k, "seed": s, "first": k % 2, "turn": g.turn, "error": f"{type(ex).__name__}: {ex}"})
    d = probe.dump()
    same = key.split("#")[0] + "#"
    return key, {"deck": did, "n": n, "seed": seed, "c": d["c"].get(key, {}), "why": d["why"].get(key, {}),
                 "card": {k: v for k, v in d["c"].items() if k.startswith(same) and k != key},
                 "samples": {k: v for k, v in d["samples"].items() if k.startswith(key + "#")}, "crashes": crashes}


def run_eager(keys, n=50, jobs=8, seed=11, out=EAGER, folder=OUT, mine=False):
    """The eager pass for abilities (keys 'cid#idx') that never started in the hunt: each in a hunt deck that holds it."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    db = cdb.load_db()
    decks = dict(decklists.library_decks(db)) if mine else {did: deck for did, deck, _c in all_decks(db, True)}
    holders = collections.defaultdict(list)
    for f in sorted(Path(folder).glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        for cid in r.get("cards", []):
            holders[cid].append(r["deck"])
    res = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    jobs_ = []
    for key in keys:
        if key in res and res[key].get("n") == n:
            continue
        cand = sorted(holders.get(int(key.split("#")[0]), []), key=lambda d: (not d.startswith("gen_"), d))
        cand = [d for d in cand if d in decks]
        if cand:
            jobs_.append((key, cand[0], decks[cand[0]], n, seed))
    print(f"eager pass: {len(keys)} abilities, {len(jobs_)} to play ({n} fights each)", flush=True)
    with ProcessPoolExecutor(jobs) as ex:
        for fut in as_completed([ex.submit(run_eager_one, j) for j in jobs_]):
            key, r = fut.result()
            res[key] = r
    out.write_text(json.dumps(res), encoding="utf-8")
    return res


def eager_keys(folder=OUT):
    """Abilities (kind 2/3) of mod cards that a deck held but that never started in the hunt."""
    db = cdb.load_db()
    started, played = collections.Counter(), set()
    for f in sorted(Path(folder).glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        for k, v in r.get("probe", {}).get("c", {}).items():
            started[k] += v.get("started", 0)
        played.update(r.get("cards", []))
    keys = []
    for ids in mod_cards().values():
        for cid in ids:
            c = db["cards"].get(cid)
            if c is None or cid not in played:
                continue
            keys += [f"{cid}#{a.index}" for a in c.abilities if a.kind in (2, 3) and not started[f"{cid}#{a.index}"]]
    return sorted(set(keys))


def eager_main(args):
    keys = eager_keys()
    res = run_eager(keys, args.games, args.jobs)
    n = sum(1 for k in keys if res.get(k, {}).get("c", {}).get("started"))
    print(f"{n} of {len(keys)} started with an AI that uses them -> {EAGER}")

