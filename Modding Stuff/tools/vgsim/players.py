"""Players for vgsim: choose(game, moves) -> one of moves.

RandomPlayer  uniform over the legal moves.
GreedyPlayer  one-step rules of thumb, no lookahead: ride up (persona ride when it can), fill empty circles
              (attackers front, boosters back, keeps sentinels and triggers in hand), plays orders and ACTs whose
              rows promise more than their cost, attacks the vanguard with the vanguard first and always boosts,
              guards vanguard attacks when the damage would hurt (smallest guard that is enough, sentinel for big
              gaps), puts trigger power where it makes an attack hit, and answers ability prompts by what the
              chosen card will get (lock/retire the opponent's strongest, power up its own attackers, ...).
CuriousPlayer greedy, but every ACT it is offered is used once per fight, so the hunt also runs the ACTs greedy's
              value table leaves alone (EB10's Iori / Lily / Darling / Suwannee ACTs were offered thousands of times
              and never started, 2026-11-09). Legion (action 441) is performed whenever it is offered, once a turn,
              as a player would (2026-11-10: the Raizer Legions were offered 415 times and never started, so no
              "if your vanguard is Legion" row of those decks ever ran).
              The training baseline stays "greedy".
"""
from __future__ import annotations

import random

from . import carddb as cdb
from .engine import BACK, BEHIND, FRONT, RCS


class RandomPlayer:
    name = "random"

    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def choose(self, g, moves):
        return self.rng.choice(moves)


def keep_value(g, uid):
    """How much a card in hand is worth keeping (higher = keep)."""
    c = g.card(uid)
    if c.is_order:
        return 2000
    v = c.shield + c.power * 0.5
    if c.sentinel:
        v += 20000
    pl = g.p[g.inst[uid].owner]
    if c.persona and c.name in {g.db[r].name for r in pl.deck_info.ride}:
        if sum(1 for u in pl.hand if g.card(u).name == c.name) <= 1:
            v += 15000                            # the copy for the persona ride
    if not pl.deck_info.ride and c.is_unit and g.vg_grade(pl.idx) < c.grade <= 3:
        first = min((u for u in pl.hand if g.card(u).is_unit and g.card(u).grade == c.grade), default=None)
        if first == uid:
            v += 15000                            # vintage: the one card of this grade for the next rides
    return v


# rough worth of an effect action for deciding whether to use an ACT / play an order
ACTION_VALUE = {242: 4, 4: 2, 132: 5, 167: 3, 208: 5, 11: 2, 10: 2, 5: 2, 15: 3, 3: 2, 18: 3, 88: 2, 1: 0.5}
COST_PENALTY = {1: 1.0, 2: 0.5, 3: 1.0, 4: 1.5, 7: 2.0, 9: 0.5, 19: 1.0, 22: 0.8, 29: 2.0, 36: 0.3, 40: 0.2}
# (36 = Energy-Blast: energy comes back every turn, so it is cheap to spend)


def ability_value(g, ab, holder):
    v = 0.0
    for st in ab.st:
        for e in st["effects"]:
            v += ACTION_VALUE.get(e.get("action", 0), 0)
        for e in st["costs"]:
            t, n = (e.get("cost", 0) & 0xFFFF), (e.get("cost", 0) & 0xFFFFFFFF) >> 16
            pen = COST_PENALTY.get(t, 1.0) * (1 if n == 0xFFFF else n)
            if t == 4 and g.zone_of(holder) == "hand":
                pen = 0.5
            v -= pen
    return v


class GreedyPlayer:
    name = "greedy"

    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def choose(self, g, moves):
        i, kind, ctx = g.pending
        f = getattr(self, "_" + kind, None)
        m = f(g, i, moves, ctx) if f else None
        if m in moves:
            return m
        for fallback in (("end",), ("done",), ("pass",), ("stop",), ("no",)):
            if fallback in moves:
                return fallback
        return moves[0]

    # -------------------------------------------------------------- setup
    def _mulligan(self, g, i, moves, ctx):
        pl = g.p[i]
        ride_names = {g.db[c].name for c in pl.deck_info.ride}
        back, seen = [], {}
        for u in sorted(pl.hand):
            c = g.card(u)
            if c.is_order or c.is_trigger:
                continue
            if g.reg == cdb.VINTAGE:
                if c.grade in (1, 2, 3) and seen.get(c.grade):
                    back.append(u)               # keep one of each grade for the ride line
                seen[c.grade] = True
            else:
                if c.grade == 3 and (seen.get(3) or c.name not in ride_names):
                    back.append(u)               # one persona copy of the ride deck's grade 3
                seen[c.grade] = seen.get(c.grade, 0) + 1
        return ("mulligan", tuple(sorted(back)))

    # -------------------------------------------------------------- ride
    def _ride(self, g, i, moves, ctx):
        grade = g.vg_grade(i)
        vg = g.card(g.vg(i))
        persona = [m for m in moves if m[0] == "ride" and g.card(m[1]).persona and vg.persona
                   and g.card(m[1]).name == vg.name]
        if persona:
            return persona[0]
        deck_rides = [m for m in moves if m[0] == "ride_deck"]
        if deck_rides:
            return min(deck_rides, key=lambda m: -1e9 if m[2] is None else keep_value(g, m[2]))   # None: no cost
        alt = [m for m in moves if m[0] == "ride_alt"]       # no card to discard: SB / EB instead (statuses 74 / 184)
        if alt:
            return alt[0]
        up = [m for m in moves if m[0] == "ride" and g.card(m[1]).grade == grade + 1]
        if up:
            return max(up, key=lambda m: (g.card(m[1]).power, -keep_value(g, m[1])))
        return ("pass",)

    def _g_assist(self, g, i, moves, ctx):
        picks = [m for m in moves if m[0] == "g_assist" and m[1] is not None]
        return max(picks, key=lambda m: g.card(m[1]).power) if picks else ("pass",)

    def _g_remove(self, g, i, moves, ctx):
        keep = [m for m in moves if ctx["taken"] not in m[1:]] or moves
        return min(keep, key=lambda m: sum(keep_value(g, u) for u in m[1:]))

    # -------------------------------------------------------------- main
    def _stride(self, g, i, moves, ctx):
        picks = [m for m in moves if m[0] == "stride"]
        return max(picks, key=lambda m: -g.card(m[1]).power) if picks else ("pass",)

    def _main(self, g, i, moves, ctx):
        pl = g.p[i]
        dress = [m for m in moves if m[0] in ("overdress", "xoverdress")]
        if dress:                                          # overDress / XoverDress whenever possible (the card's power
            return max(dress, key=lambda m: g.card(m[1]).power)   # and its {i:23} / {i:29} abilities)
        calls = [m for m in moves if m[0] == "call"]
        hand_units = [u for u in pl.hand if g.card(u).is_unit]
        spare = len(pl.hand)
        best = None
        for m in calls:
            u, pos = m[1], m[2]
            c = g.card(u)
            occupant = pl.circles[pos]
            if c.sentinel:
                continue
            if c.is_trigger and spare < 6:
                continue                          # triggers stay in hand as shields unless the hand is big
            if occupant is not None:
                oc = g.card(occupant)
                if not (pos in FRONT and c.power >= oc.power + 3000 and spare >= 4):
                    continue
            if pos in ("FL", "FR"):
                score = c.power + (2000 if c.grade >= 2 else 0) - (4000 if c.skill == cdb.SK_BOOST else 0)
            else:
                if c.skill != cdb.SK_BOOST:
                    continue
                front = pl.circles.get({"BL": "FL", "BC": "VC", "BR": "FR"}[pos])
                score = c.power + (1500 if front is not None else 0)
            if occupant is not None:
                score -= 2000
            if best is None or score > best[0]:
                best = (score, m)
        if best is not None and len(hand_units) > 1:
            return best[1]
        buddy = [m for m in moves if m[0] == "buddy_call"]   # PRIVATE Buddyfight model: Buddy Call (1/fight) onto an empty
        if buddy:                                             # front circle first, else over the weakest unit
            return min(buddy, key=lambda m: (m[2] not in ("FL", "FR"), g.p[i].circles.get(m[2]) is not None,
                                             g.power(g.p[i].circles[m[2]]) if g.p[i].circles.get(m[2]) is not None else 0))
        if ("crest_draw",) in moves and len(pl.hand) < 8:
            return ("crest_draw",)                # energy comes back every turn: a card for 7 of it
        orders = [m for m in moves if m[0] == "order"]
        if orders:
            return orders[0]
        acts = []
        for m in moves:
            if m[0] == "act":
                v = ability_value(g, g.ability_of(m[2], m[3]), m[1])
                if v > 0:
                    acts.append((v, m))
        if acts:
            return max(acts)[1]
        return ("end",)

    # -------------------------------------------------------------- battle
    def _attack(self, g, i, moves, ctx):
        op = 1 - i
        attacks = [m for m in moves if m[0] == "attack"]
        if not attacks:
            return ("end",)
        target_pow = g.power(g.vg(op))
        best = None
        for m in attacks:
            _, a, t, boost = m
            if t not in ("VC", "ALL"):
                continue
            u = g.p[i].circles[a]
            power = g.power(u) + (g.power(g.p[i].circles[BEHIND[a]]) if boost else 0)
            is_vg = a == "VC"
            if power < target_pow and not is_vg:
                continue
            score = (2 if is_vg else 1, t == "ALL", boost, power)
            if best is None or score > best[0]:
                best = (score, m)
        return best[1] if best else ("end",)

    def _guard(self, g, i, moves, ctx):
        b = g.battle
        pl = g.p[i]
        vg = g.vg(i)
        if vg not in b.target_uids() or g.has_status(vg, "cant_be_hit"):
            return ("done",)                      # let rear-guards die
        atk = g.power(b.attacker)
        tgt = g.power(vg)
        attacker_is_vg = b.attacker == g.vg(1 - i)
        margin = 0
        if attacker_is_vg:
            margin = max((g.card(u).trigger_power for u in pl.deck if g.card(u).is_trigger
                          and g.card(u).trigger_power < cdb.OVER_POWER), default=5000)
        need = atk + margin - tgt + 1
        if need <= 0:
            return ("done",)
        if len(pl.damage) + g.crit(b.attacker) < 4 and len(pl.hand) < 7 and not pl.gc:
            return ("done",)                      # (a guard already started this battle is finished)
        blitz = [m for m in moves if m[0] == "blitz"]
        if blitz and need >= 10000:                       # a blitz order first (most give 10000+ or stop the hit)
            return blitz[0]
        multi = len(b.targets) > 1
        mine = lambda m: not multi or m[-1] == "VC"
        guards = [m for m in moves if m[0] == "guard" and mine(m)]
        inter = [m for m in moves if m[0] == "intercept" and mine(m)]
        pgs = [m for m in guards if g.card(m[1]).sentinel]
        big = 20000 if g.reg == cdb.VINTAGE else 30000
        if pgs and need >= big and len(pl.hand) >= 2:
            return pgs[0]
        options = [(g.shield(pl.circles[m[1]]), 0, m) for m in inter] + \
                  [(g.shield(m[1]) or bf_gc_shield(g, m[1]), keep_value(g, m[1]), m) for m in guards if not g.card(m[1]).sentinel]
        options = [o for o in options if o[0] > 0]
        if not options:
            return pgs[0] if pgs else ("done",)
        enough = [o for o in options if o[0] >= need]
        if enough:
            return min(enough, key=lambda o: (o[0], o[1]))[2]
        if sum(o[0] for o in options) < need:
            return pgs[0] if pgs else ("done",)
        return max(options, key=lambda o: (o[0], -o[1]))[2]

    def _trigger(self, g, i, moves, ctx):
        c = g.card(g.trig.uid)
        b = g.battle
        vg = g.vg(i)
        if ctx["src"] == "damage" or b is None or i != g.tp:
            def dscore(m):
                _, a, p = m
                s = 10 if p == vg else 0
                if c.trigger_kind == cdb.TR_HEAL and a is not None:
                    s += 1 if g.inst[a].face_down else 0
                return s
            return max(moves, key=dscore)
        amount = c.trigger_power
        target_pow = max((g.power(u) for u in b.target_uids() if u in g.inst), default=0)
        atk = b.attacker
        unattacked = [u for u in g.units(i) if not g.inst[u].rested and g.pos_of(u) in FRONT]

        def score(m):
            _, a, p = m
            s = 0.0
            hits = g.power(atk) + (amount if p == atk else 0) >= target_pow
            if c.trigger_kind == cdb.TR_CRIT:
                if hits and a == atk and any(x == "VC" for x, _ in b.targets):
                    s += 30
                elif a in unattacked:
                    s += 10
            if c.trigger_kind == cdb.TR_STAND and a is not None and g.pos_of(a) in RCS and g.inst[a].rested:
                s += 15 if g.pos_of(a) in FRONT else 5
            if hits and p == atk and g.power(atk) < target_pow:
                s += 50                                   # this power makes the attack hit
            elif p in unattacked and p != atk:
                s += 20 + g.power(p) / 10000
            return s
        return max(moves, key=score)

    # -------------------------------------------------------------- ability prompts
    def _ab_use(self, g, i, moves, ctx):
        f = ctx["frame"]
        st = f.ab.st[f.k] if f.k < len(f.ab.st) else {"effects": []}      # (hand-written abilities have no steps)
        if any(e.get("action") == 137 for e in st["effects"]) and len(g.p[i].damage) >= 4:
            return ("no",)                        # a damage card from the deck could be the sixth
        return ("yes",)

    def _auto_order(self, g, i, moves, ctx):
        """Several AUTOs triggered at once: the most valuable first (same scoring as for ACTs)."""
        def score(m):
            s = g.standby[m[1]]
            return ability_value(g, s["ab"], s["holder"]) if s["ab"].st else 1.0
        return max(moves, key=score)

    def _ab_cost(self, g, i, moves, ctx):
        return min(moves, key=lambda m: sum(keep_value(g, u) if g.zone_of(u) in ("hand", "soul")
                                            else g.power(u, battle_bonus=False) for u in m[1]))

    def _ab_option(self, g, i, moves, ctx):
        return moves[-1]

    def _ab_rc(self, g, i, moves, ctx):
        return moves[0]                                 # interp offers the strongest occupied RC first

    def _ab_column(self, g, i, moves, ctx):
        return moves[0]                                 # interp offers the column with the most cards first

    def _ab_circle(self, g, i, moves, ctx):
        pl = g.p[i]
        cid = ctx.get("card")
        card = g.card(cid) if isinstance(cid, int) and cid in g.inst and ctx.get("card_is_uid", True) else None
        if card is None and isinstance(cid, int):
            card = g.db.get(cid)
        circ = [m for m in moves if m[0] == "circle"]
        if not circ:
            return moves[0]

        def score(m):
            pos = m[1]
            s = 0 if pl.circles[pos] is None else -10
            if card is not None:
                if card.skill == cdb.SK_BOOST and pos in BACK:
                    front = pl.circles[{"BL": "FL", "BC": "VC", "BR": "FR"}[pos]]
                    s += 3 + (2 if front is not None else 0)
                elif card.skill != cdb.SK_BOOST and pos in FRONT:
                    s += 4
            return s
        return max(circ, key=score)

    def _ab_select(self, g, i, moves, ctx):
        f = ctx["frame"]
        st = ctx["step"]
        slot = min(f.i, 2)
        acts = [e.get("action") for e in st["effects"] if (e.get("target", 0) >> 16) in (0x1B + slot, 0x55)]
        picks = [m for m in moves if m[0] == "pick"]
        if not picks:
            return moves[0]

        def score(m):
            u = m[1]
            mine = g.inst[u].owner == i
            pos = g.pos_of(u)
            s = 0.0
            for a in acts:
                if not mine and a in (15, 242, 71):
                    s += g.power(u, battle_bonus=False) / 1000 + (2 if pos in FRONT else 0)
                elif mine and a in (1, 3, 23, 13, 135):
                    s += (5 if u == g.vg(i) else 0) + (3 if pos in FRONT and not g.inst[u].rested else 0) \
                        + g.power(u, battle_bonus=False) / 10000
                elif a == 4:
                    s += g.card(u).power / 1000 + g.card(u).grade
                elif a in (10, 11):
                    s += keep_value(g, u) / 1000
                elif a in (27, 22, 105) or (mine and a == 15):
                    s -= keep_value(g, u) / 1000
                    if a == 105 and g.inst[u].face_down:
                        s += 5
                elif a in (128, 31):
                    s += 5 if g.inst[u].face_down else 0
            return s
        return max(picks, key=score)


class CuriousPlayer(GreedyPlayer):
    """Greedy + each offered ACT (cid, index) once per fight, when greedy itself would end the main phase."""
    name = "curious"

    def __init__(self, seed=0):
        super().__init__(seed)
        self.tried = set()
        self.legion_turns = set()                         # (turn, card id, index): one try a turn, it may find no mate
        self.attack_modes, self.rear_hit = {}, set()      # turn -> 0 greedy / 1 rear-guards first / 2 hit a rear-guard once

    def _attack(self, g, i, moves, ctx):
        """Greedy attacks with the vanguard first and only ever the opponent's vanguard, so "second / fourth battle" rows
        of a vanguard, "first battle" rows of a rear-guard and "attacked a rear-guard" rows never ran (2026-11-10). One
        turn in three the rear-guards attack first; one in three the first attacker hits a rear-guard instead."""
        m = super()._attack(g, i, moves, ctx)
        mode = self.attack_modes.setdefault(g.turn, self.rng.randrange(3))
        attacks = [mv for mv in moves if mv[0] == "attack"]
        if mode == 1:
            rear = [mv for mv in attacks if mv[1] != "VC" and mv[2] == "VC"]
            if rear:
                return max(rear, key=lambda mv: mv[3])
        if mode == 2 and m[0] == "attack" and g.turn not in self.rear_hit:
            rear = [mv for mv in attacks if mv[1] == m[1] and mv[2] not in ("VC", "ALL")]
            if rear:
                self.rear_hit.add(g.turn)
                return rear[0]
        return m

    def _ride(self, g, i, moves, ctx):
        """Greedy's ride, plus Break Ride: at four or more damage, a grade 3 from hand over a vanguard whose Limit Break 4
        "when a <<clan>> rides this unit" row (event 5) it would trigger (2026-11-10: about 45 Break Ride rows and the rows
        they give the new vanguard never ran, greedy stops riding at grade 3)."""
        m = super()._ride(g, i, moves, ctx)
        if m != ("pass",) or len(g.p[i].damage) < 4:
            return m
        vg = g.card(g.vg(i))
        for a in vg.abilities:
            if a.keyword != 26 or not any((tr.get("event", 0) & 0xFFFF) == 5 for tr in a.trig):
                continue
            pairs = [(tr.get("filter", 0), tr.get("filter_value", 0)) for tr in a.trig if tr.get("filters")]
            from . import interp as ip
            rides = [mv for mv in moves if mv[0] == "ride" and g.card(mv[1]).grade >= vg.grade
                     and (not pairs or ip.filters_ok(g, mv[1], pairs))]
            if rides:
                return max(rides, key=lambda mv: (g.card(mv[1]).name != vg.name, g.card(mv[1]).power))
        return m

    def _main(self, g, i, moves, ctx):
        m = super()._main(g, i, moves, ctx)
        if m != ("end",):
            return m
        # 2026-11-20: greedy keeps grade 0 trigger units in hand as shields, so their RC rows never ran (G-BT05/067 / 103,
        # G-TD08/019): once per card a fight, an untried grade 0 unit with abilities goes to an empty RC
        g0 = [mv for mv in moves if mv[0] == "call" and g.p[i].circles.get(mv[2]) is None
              and g.card(mv[1]).grade == 0 and g.card(mv[1]).is_unit
              and not g.card(mv[1]).sentinel and g.card(mv[1]).abilities and ("g0", g.card(mv[1]).id) not in self.tried]
        if g0:
            mv = self.rng.choice(g0)
            self.tried.add(("g0", g.card(mv[1]).id))
            return mv
        untried = []
        for mv in moves:
            if mv[0] != "act" or len(mv) < 4:
                continue
            a = g.ability_of(mv[2], mv[3])
            if a is None:
                continue
            if any(e.get("action") == 441 for st in a.st for e in st.get("effects", [])):
                if (g.turn, mv[2], mv[3]) not in self.legion_turns:
                    self.legion_turns.add((g.turn, mv[2], mv[3]))
                    return mv
                continue
            if (mv[2], mv[3]) not in self.tried:
                untried.append(mv)
        if untried:
            mv = self.rng.choice(untried)
            self.tried.add((mv[2], mv[3]))
            return mv
        return m


PLAYERS = {"random": RandomPlayer, "greedy": GreedyPlayer, "curious": CuriousPlayer}


def bf_gc_shield(g, u):
    """an order "called to {GC} as a trigger unit" guards for 15000 (its GC row; Game.gc_order)"""
    return 15000 if g.gc_order(g.card(u)) else 0
