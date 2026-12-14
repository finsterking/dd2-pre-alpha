"""HARD-CODED ABILITIES: cards the game runs from native code instead of ability rows.

The game's fight loader falls back to per-set factories (`hardcoded_ability_create` 0x1402f4560: switch on the set,
then on card id + reprint ids and ability index) for ~200 cards that have no FightTableAbility rows. vgsim cannot
read those, so their abilities are written here by hand, from the card text. Every such card goes in this module and
nowhere else; `coverage` lists the row-less cards of a deck so new ones are easy to spot.

An entry is a carddb.Ability whose `hard` is a function run(g, f) -> bool: False = waiting for a decision (it asked
with interp.ask and will be called again with f.answer set), True = finished. f.k is its stage, f.ctx its scratch
space. The abilities go through the same standby queue, AUTO-order decision, prompts (ab_use / ab_option /
ab_select / ab_circle) and trace as the row-driven ones, so the viewer shows them the same way.

Readings that are not spelled out by the card text are marked "inferred" in the comments (check in game).
"""
from __future__ import annotations

from . import carddb as cdb
from . import interp as ip

EV_RIDE_DECK_DISCARD = 9001   # vgsim-private event: a card discarded from hand to ride from the ride deck
PLANT = 2890                  # D-BT05/T02 Plant token
EV_PLACED_GC, EV_PLACED_RC, EV_PLACED_RC_FROM_HAND_MAIN = 6, 2, 309
EV_UNIT_ACTS = 9002           # vgsim-private event: a unit attacks or boosts (fired to both players)
EYES = 7533                   # DZ-BT04/T03 Infinity Eyes marker


def _ability(index, events, run, circles=(), flags=0):
    return cdb.Ability(index=index, kind=2, circles=tuple(circles), keyword=0, active_kind=0, active_value=0,
                       flags=flags, events=tuple(events), steps=[], source="hardcoded",
                       trig=[{"join": 1, "event": e, "grade": 0, "filters": 0} for e in events], st=[], hard=run)


def _step(action, target=0x1B0000):
    """A synthetic step for the greedy player's select scoring (what the chosen card gets)."""
    return {"conditions": [], "costs": [], "selects": [], "effects": [{"action": action, "target": target}]}


def _log(g, f, text):
    g.log(f"    {g.card_name(f)}: {text}", frame=f)


# ---------------------------------------------------------------- shared pieces
def _alt_cost(g, f, cb=1, eb=3):
    """[CB cb or EB eb] on an AUTO ("you may pay"): stages f.k 0 (pay?) and 1 (which, then pay). Returns None while
    waiting for a decision, False when the ability ends unpaid, True once paid (f.k == 2)."""
    me = g.p[f.owner]
    can_cb = sum(1 for u in me.damage if not g.inst[u].face_down) >= cb
    can_eb = me.energy >= eb
    if f.k == 0:
        if not (can_cb or can_eb):
            f.done = True
            return False
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return None
        if ip.take_answer(f) != ("yes",):
            g.log(f"    {g.card_name(f)}#{f.ab.index}: cost not paid", frame=f)
            f.done = True
            return False
        f.k = 1
    if f.k == 1:
        if can_cb and can_eb:
            if f.asked != "ab_option":
                ip.ask(g, f, "ab_option", [("option", 0), ("option", 1)])    # 0 = CB, 1 = EB
                return None
            f.option = ip.take_answer(f)[1]
        else:
            f.option = 0 if can_cb else 1
        if f.option == 0:
            g.counter_blast(f.owner, cb)
            g.log(f"    {g.card_name(f)}#{f.ab.index} pays CB {cb}", frame=f)
        else:
            me.energy -= eb
            g.log(f"    {g.card_name(f)}#{f.ab.index} pays EB {eb}", frame=f)
        f.k = 2
    return True


def _choose_circle(g, f, card, stage_next):
    """Ask for an RC (any, a unit there is retired by the call). Returns the circle, or None while waiting / none."""
    circles = ip.free_circles(g, f.owner, {"place": 0}, f)
    if not circles:
        f.k = stage_next
        return None
    if f.asked != "ab_circle":
        ip.ask(g, f, "ab_circle", [("circle", c) for c in circles], card=card)
        return None
    return ip.take_answer(f)[1]


# ---------------------------------------------------------------- DZ-BT01/011 Divine Sister, Biscotti / DZ-BT01/014 Sea Rumble Brave Shooter, first ability
def gc_or_ride_discard_draw(g, f):
    """AUTO: When this card is put on GC from hand or discarded from hand while riding from the ride deck,
    COST [CB1 or EB3], and draw a card. (In vgsim a guardian always comes from hand, so event 6 is "from hand".)"""
    r = _alt_cost(g, f)
    if r is None:
        return False
    if r is False:
        return True
    n = g.draw(f.owner, 1)
    _log(g, f, f"draws {n}")
    f.done = True
    return True


def _alt_cost_live(g, s, cb=1, eb=3):
    """the waiting-AUTO list's check for [CB cb or EB eb]: offered only if one of them can be paid (replay 20261201-152204 #7-#8:
    Biscotti discarded for the ride cost, no damage and no energy -> the game did not ask)"""
    me = g.p[s["player"]]
    return sum(1 for u in me.damage if not g.inst[u].face_down) >= cb or me.energy >= eb


gc_or_ride_discard_draw.live = _alt_cost_live


# ---------------------------------------------------------------- DZ-BT01/011 Divine Sister, Biscotti, second ability
def biscotti_look(g, f):
    """AUTO: When this unit is placed on RC, if you persona rode this turn, COST [CB1 or EB3], look at the top three
    cards of your deck, choose up to one card from among them, put it on the top of the deck, and put the rest on the
    bottom of the deck in any order. If it is not the battle phase, you may call it to RC instead of putting it on
    the top of the deck."""
    me = g.p[f.owner]
    if f.k == 0 and me.persona_turn != g.turn:
        f.done = True
        return True
    r = _alt_cost(g, f)
    if r is None:
        return False
    if r is False:
        return True
    if f.k == 2:
        n = 0
        while n < 3 and me.deck:
            uid = me.deck.pop()
            me.looked.append(uid)
            g.inst[uid].zone = "looked"
            n += 1
        _log(g, f, f"looks at the top {n}")
        f.k = 3
    if f.k == 3:
        if not me.looked:
            f.done = True
            return True
        if f.asked != "ab_select":
            return ip.ask(g, f, "ab_select", [("pick", u) for u in me.looked] + [("stop",)], select={},
                          step=_step(10))
        a = ip.take_answer(f)
        f.ctx["chosen"] = a[1] if a[0] == "pick" else None
        f.k = 4
    if f.k == 4:
        u = f.ctx.get("chosen")
        if u is None or g.phase == "battle" or not g.card(u).is_unit:
            f.option = 0
        else:
            if f.asked != "ab_option":
                return ip.ask(g, f, "ab_option", [("option", 0), ("option", 1)])   # 0 = top of deck, 1 = call it
            f.option = ip.take_answer(f)[1]
        f.k = 5
    if f.k == 5:
        u = f.ctx.get("chosen")
        if u is not None and f.option == 1:
            pos = _choose_circle(g, f, u, stage_next=6)
            if pos is None and f.asked == "ab_circle":
                return False
            if pos is not None:
                g.call(u, pos, by=f)
                f.called.append(u)
        f.k = 6
    if f.k == 6:
        u = f.ctx.get("chosen")
        if u is not None and g.zone_of(u) == "looked":
            g.move(u, "deck_top")
            _log(g, f, f"{g.name(u)} -> top of the deck")
        rest = list(me.looked)
        for x in rest:                          # "in any order": the order they were looked at
            g.move(x, "deck_bottom")
        if rest:
            _log(g, f, f"{', '.join(g.name(x) for x in rest)} -> bottom of the deck")
        f.done = True
    return True


# ---------------------------------------------------------------- DZ-BT01/014 Sea Rumble Brave Shooter, second ability
def sea_rumble_salvage(g, f):
    """AUTO: When this unit is placed on RC, if you persona rode this turn, COST [CB1 or EB3], choose a grade 2 or
    less normal unit with a different card name from this unit and without Sentinel from your drop, or an order card
    from your drop, put it into hand, choose a card from your hand, and discard it.
    Inferred: the discard happens even when nothing could be taken from the drop (CR 1.3.2, as far as possible)."""
    me = g.p[f.owner]
    if f.k == 0 and me.persona_turn != g.turn:
        f.done = True
        return True
    r = _alt_cost(g, f)
    if r is None:
        return False
    if r is False:
        return True
    if f.k == 2:
        myname = g.card(f.holder).name if f.holder in g.inst else ""
        cands = [u for u in me.drop if g.card(u).is_order or
                 (g.card(u).type == cdb.T_UNIT and g.card(u).grade <= 2 and g.card(u).name != myname
                  and not g.card(u).sentinel)]
        if cands:
            if f.asked != "ab_select":
                return ip.ask(g, f, "ab_select", [("pick", u) for u in cands], select={}, step=_step(10))
            u = ip.take_answer(f)[1]
            g.move(u, "hand")
            _log(g, f, f"{g.name(u)} -> hand")
        else:
            _log(g, f, "nothing in the drop to take")
        f.k = 3
    if f.k == 3:
        if me.hand:
            if f.asked != "ab_select":
                return ip.ask(g, f, "ab_select", [("pick", u) for u in me.hand], select={}, step=_step(27))
            u = ip.take_answer(f)[1]
            g.move(u, "drop")
            _log(g, f, f"discards {g.name(u)}")
        f.done = True
    return True


# ---------------------------------------------------------------- DZ-SS01/015 Flame Leaf Chaotic Dance, Hakusui&Remred
def hakusui_remred(g, f):
    """AUTO: When this unit is placed on RC from hand other than during the battle phase, you may call a Plant token
    to RC. COST [CB1], and perform one of the following.
    - You get "All of your rear-guards that were placed by your card's ability this turn get +5000." until end of turn.
    - Choose one of your vanguards, and it gets +5000 until end of turn. If you have four or more units, it gets
      +10000 instead of 5000.
    Inferred: the player effect is continuous (a rear-guard an ability places later this turn gets it too), and
    "four or more units" is counted when the option resolves, the Plant included."""
    me = g.p[f.owner]
    if f.k == 0:
        if f.asked != "ab_use":
            return ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="may")
        f.ctx["plant"] = ip.take_answer(f) == ("yes",)
        f.k = 1
    if f.k == 1:
        if f.ctx.get("plant"):
            pos = _choose_circle(g, f, PLANT, stage_next=2)
            if pos is None and f.asked == "ab_circle":
                return False
            if pos is not None:
                tok = g.make_token(PLANT, f.owner)
                g.call(tok, pos, by=f)
                f.called.append(tok)
        f.k = 2
    if f.k == 2:
        if not any(not g.inst[u].face_down for u in me.damage):
            f.done = True
            return True
        if f.asked != "ab_use":
            return ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
        if ip.take_answer(f) != ("yes",):
            g.log(f"    {g.card_name(f)}#{f.ab.index}: cost not paid", frame=f)
            f.done = True
            return True
        g.counter_blast(f.owner, 1)
        g.log(f"    {g.card_name(f)}#{f.ab.index} pays CB 1", frame=f)
        f.k = 3
    if f.k == 3:
        if f.asked != "ab_option":
            return ip.ask(g, f, "ab_option", [("option", 0), ("option", 1)])
        opt = ip.take_answer(f)[1]
        if opt == 0:
            me.effects.append(["ability_rg_power", 5000, g.turn])
            _log(g, f, "your rear-guards placed by your card's ability this turn get +5000")
        else:
            vg = g.vg(f.owner)
            amt = 10000 if len(g.units(f.owner)) >= 4 else 5000
            g.add_mod(vg, "power", amt, g.turn)
            _log(g, f, f"power +{amt} -> {g.name(vg)}")
        f.done = True
    return True


# ---------------------------------------------------------------- DZ-BT04/013 Destined One of Infinity, Levidras
def _act(index, run, conditions=(), costs=(), flags=0, keyword=0):
    """A hand-written ACT: st[0] only says when it can be played (Game._playable); run pays the cost itself."""
    return cdb.Ability(index=index, kind=3, circles=(1,), keyword=keyword, active_kind=0, active_value=0, flags=flags,
                       events=(), steps=[], source="hardcoded", trig=[],
                       st=[{"conditions": list(conditions), "costs": list(costs), "selects": [], "effects": []}], hard=run)


def _eyes_markers(g, f, power=False):
    """Choose one of your RC and one of your opponent's RC, and put an Infinity Eyes marker on each of them."""
    me = f.owner
    if f.k == 0:
        if f.asked != "ab_circle":
            ip.ask(g, f, "ab_circle", [("circle", c) for c in ip.RCS], card=None)
            return False
        g.eyes.setdefault((me, ip.take_answer(f)[1]), []).append(me)
        f.k = 1
    if f.k == 1:
        if f.asked != "ab_circle":
            ip.ask(g, f, "ab_circle", [("circle", c) for c in ip.RCS], card=None)   # (the opponent's circles)
            return False
        g.eyes.setdefault((1 - me, ip.take_answer(f)[1]), []).append(me)
        _log(g, f, "an Infinity Eyes marker on one of your RC and one of your opponent's")
        if power and f.holder in g.inst:
            g.add_mod(f.holder, "power", 10000, g.turn)
            g.add_mod(f.holder, "crit", 1, g.turn)
    f.done = True
    return True


def levidras_act(g, f):
    """ACT (VC) 1/Turn: COST [CB1], choose one of your RC and one of your opponent's RC, and put an Infinity Eyes
    marker on each of them."""
    if f.k == 0 and f.asked is None:
        g.counter_blast(f.owner, 1)
    return _eyes_markers(g, f)


def levidras_final(g, f):
    """Once per fight ACT (VC): if your opponent's vanguard is grade 3 or greater, COST [SB1], the same markers, and
    this unit gets Power +10000 / Critical +1 until end of turn."""
    if f.k == 0 and f.asked is None:
        g.soul_blast(f.owner, 1)
    return _eyes_markers(g, f, power=True)


def levidras_auto(g, f):
    """AUTO (VC): When any player's unit on an RC with your Infinity Eyes marker attacks or boosts, you may have that
    unit get Power +10000 or -10000 until end of that battle. If your opponent's unit got +10000, remove one of your
    markers from that RC and draw a card. (vgsim: your unit +10000, your opponent's -10000; the give-and-draw line is
    not played.)"""
    u = f.ctx.get("subject")
    if u in g.inst and g.pos_of(u) in ip.RCS:
        side = g.inst[u].owner
        if f.owner in g.eyes.get((side, g.pos_of(u)), ()):
            g.add_mod(u, "power", 10000 if side == f.owner else -10000, -1)
            _log(g, f, f"{g.name(u)} gets {'+' if side == f.owner else '-'}10000 until end of that battle")
    f.done = True
    return True


# ---------------------------------------------------------------- DZ-BT01/005 Steam Gunner, Tizkar, second ability
def tizkar_boost(g, f):
    """AUTO: When this unit is placed on RC, if you persona rode this turn, COST [CB1 or EB3], and you may SC1. Until end of
    turn, this unit gets "Boost", and Power +5000. FightAbility_DZ_BT01_005_2 (read 2026-12-05): step 0 effect 0 = soul
    charge 1 behind a "you may" check (vf43 0x140086a60 -> 0x1402e16e0); step 1 = status 13 (Boost) and status 1 Power
    0x1388, both until end of turn (vf39 0x140087a70). The persona condition and the cost come from the class's
    constructor data (not read): taken from the text, as Biscotti's."""
    me = g.p[f.owner]
    if f.k == 0 and me.persona_turn != g.turn:
        f.done = True
        return True
    r = _alt_cost(g, f)
    if r is None:
        return False
    if r is False:
        return True
    if f.k == 2:
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="may")
            return False
        if ip.take_answer(f) == ("yes",):
            g.soul_charge(f.owner, 1)
            _log(g, f, "Soul Charge 1")
        f.k = 3
    u = f.holder
    if u in g.inst and g.pos_of(u) in ip.RCS:
        g.add_status(u, "get_boost", g.turn)
        g.add_mod(u, "power", 5000, g.turn)
        _log(g, f, "gets Boost and Power +5000 until end of turn")
    f.done = True
    return True


tizkar_boost.live = lambda g, s: (g.p[s["player"]].persona_turn == g.turn and _alt_cost_live(g, s))   # waiting list:
#   only AUTOs whose condition holds and cost can be paid are offered (engine _standby_live)


# ---------------------------------------------------------------- DZ-BT01/008 Bullet of Creation, Pansmermia, second ability
def pansmermia_search(g, f):
    """AUTO: When this unit is placed on RC, if you persona rode this turn, COST [CB1 or EB3], search your deck for up to
    one grade 3 or greater unit card with a different card name from your vanguard or up to one set order, reveal it and
    put it into hand, and shuffle the deck. If you revealed a card, choose a card from your hand, and discard it.
    FightAbility_DZ_BT01_008_2 (read 2026-12-05): step 0 = condition 0x140088470, deck select 0x140307f70 (up to 1),
    put into hand 0x1402f9e50, shuffle 0x140300730; step 1 = condition store_has_kind(owner, 0x1c) (= a card was
    revealed), hand select 0x14030a2e0, discard 0x1402fb230."""
    me = g.p[f.owner]
    if f.k == 0 and me.persona_turn != g.turn:
        f.done = True
        return True
    r = _alt_cost(g, f)
    if r is None:
        return False
    if r is False:
        return True
    if f.k == 2:
        vg = g.vg(f.owner)
        vg_names = g.names(vg) if vg is not None else set()
        cands = [u for u in me.deck if (g.card(u).is_unit and g.card(u).grade >= 3 and g.card(u).name not in vg_names)
                 or (g.card(u).is_order and g.card(u).order_kind == 3)]
        if cands:
            if f.asked != "ab_select":
                ip.ask(g, f, "ab_select", [("pick", u) for u in cands] + [("stop",)], step=_step(10), select={})
                return False
            a = ip.take_answer(f)
            if a[0] == "pick":
                g.move(a[1], "hand")
                f.ctx["revealed"] = a[1]
                _log(g, f, f"reveals {g.name(a[1])} and puts it into hand")
        g.shuffle(f.owner)
        f.k = 3
    if f.k == 3 and f.ctx.get("revealed") is not None and me.hand:
        if f.asked != "ab_select":
            ip.ask(g, f, "ab_select", [("pick", u) for u in me.hand], step=_step(22), select={})
            return False
        u = ip.take_answer(f)[1]
        g.move(u, "drop")
        _log(g, f, f"discards {g.name(u)}")
    f.done = True
    return True


pansmermia_search.live = lambda g, s: (g.p[s["player"]].persona_turn == g.turn and _alt_cost_live(g, s))


# ---------------------------------------------------------------- DZ-BT01/052 Dragritter, Yumna
def yumna_boost(g, f):
    """AUTO (RC): When this unit boosts, if your opponent has two or less rear-guards, COST [CB1 & EB2], draw a card, and
    this unit gets Power +5000 until end of that battle. FightAbility_DZ_BT01_052_01 overrides the trigger (vf28), the
    condition (vf29), the cost (vf33), the status (vf39) and the dispatch (vf42); modelled from the text.
    shortcut: the CB is paid with the first face-up damage (hardcoded abilities do not ask yet)"""
    me = g.p[f.owner]
    if f.k == 0:
        if not yumna_boost.live(g, {"player": f.owner}):
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.counter_blast(f.owner, 1)
        me.energy -= 2
        _log(g, f, "pays CB 1, EB 2")
        n = g.draw(f.owner, 1)
        _log(g, f, f"draws {n}")
        if f.holder in g.inst and g.pos_of(f.holder) in ip.RCS:
            g.add_mod(f.holder, "power", 5000, -1)
            _log(g, f, "Power +5000 until end of that battle")
    f.done = True
    return True


def _yumna_live(g, s):
    i = s["player"]
    opp_rg = sum(1 for c, u in g.p[1 - i].circles.items() if c in ip.RCS and u is not None)
    me = g.p[i]
    return opp_rg <= 2 and sum(1 for u in me.damage if not g.inst[u].face_down) >= 1 and me.energy >= 2


yumna_boost.live = _yumna_live


# ---------------------------------------------------------------- D-BT13 grade-4 support dragons (Bliorvis 002, Noctursio 005,
# Marstoge 007, Skylizen 010, Enlargulv 013): built by the D-BT13 factory by card id (no RTTI class names of their own);
# modelled from the text. #0: placed on RC / put on GC, reveal up to one grade 4 from hand; if revealed or the VG is grade
# 4: GC = Shield +15000 until end of that battle, RC = the card's own effect. #1: discarded from hand while riding a grade
# 3 from the ride deck (event 272) or for the Stride cost (187): draw a card.
def _pick(g, f, cands, stop=False, step_action=0):
    """ask one pick (ab_select); None while waiting, ("stop",) or ("pick", uid) once answered"""
    if f.asked != "ab_select":
        ip.ask(g, f, "ab_select", [("pick", u) for u in cands] + ([("stop",)] if stop else []),
               step=_step(step_action), select={})
        return None
    return ip.take_answer(f)


def _dragon(rc_effect):
    def run(g, f):
        me = g.p[f.owner]
        u = f.holder
        if f.k == 0:
            g4 = [x for x in me.hand if g.card(x).grade == 4]
            if g4:
                a = _pick(g, f, g4, stop=True)
                if a is None:
                    return False
                if a[0] == "pick":
                    f.ctx["revealed"] = a[1]
                    _log(g, f, f"reveals {g.name(a[1])}")
            vg = g.vg(f.owner)
            if f.ctx.get("revealed") is None and not (vg is not None and g.grade(vg) == 4):
                f.done = True
                return True
            f.k = 1
        if u not in g.inst:
            f.done = True
            return True
        if g.zone_of(u) == "gc":
            if f.k == 1:
                g.add_mod(u, "shield", 15000, -1)
                _log(g, f, "Shield +15000 until end of that battle")
            f.done = True
            return True
        if g.pos_of(u) in ip.RCS:
            return rc_effect(g, f)
        f.done = True
        return True
    return run


def _rc_bliorvis(g, f):
    """RC: choose one of your opponent's rear-guards, retire it, and this unit gets Power +5000 until end of turn."""
    opp = [x for c, x in g.p[1 - f.owner].circles.items() if c in ip.RCS and x is not None]
    if f.k == 1 and opp:
        a = _pick(g, f, opp, step_action=15)
        if a is None:
            return False
        g.retire(a[1], by=f.owner)
        _log(g, f, f"retires {g.name(a[1])}")
    g.add_mod(f.holder, "power", 5000, g.turn)
    _log(g, f, "Power +5000 until end of turn")
    f.done = True
    return True


def _rc_noctursio(g, f):
    """RC: COST [CB1], draw a card, choose two cards from your drop, and put them into soul."""
    me = g.p[f.owner]
    if f.k == 1:
        if sum(1 for x in me.damage if not g.inst[x].face_down) < 1:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.counter_blast(f.owner, 1)
        _log(g, f, f"pays CB 1, draws {g.draw(f.owner, 1)}")
        f.ctx["souled"] = []
        f.k = 2
    while len(f.ctx["souled"]) < 2:
        cands = [x for x in me.drop if x not in f.ctx["souled"]]
        if not cands:
            break
        a = _pick(g, f, cands, step_action=11)
        if a is None:
            return False
        f.ctx["souled"].append(a[1])
    for x in f.ctx["souled"]:
        g.move(x, "soul")
    f.done = True
    return True


def _rc_marstoge(g, f):
    """RC: SC1, and this unit gets Power +10000 until end of turn."""
    g.soul_charge(f.owner, 1)
    g.add_mod(f.holder, "power", 10000, g.turn)
    _log(g, f, "Soul Charge 1, Power +10000 until end of turn")
    f.done = True
    return True


def _rc_skylizen(g, f):
    """RC: choose two of your rear-guards, and they get "Boost" until end of turn."""
    me = g.p[f.owner]
    f.ctx.setdefault("boosted", [])
    while len(f.ctx["boosted"]) < 2:
        cands = [x for c, x in me.circles.items() if c in ip.RCS and x is not None and x not in f.ctx["boosted"]]
        if not cands:
            break
        a = _pick(g, f, cands, step_action=19)
        if a is None:
            return False
        f.ctx["boosted"].append(a[1])
    for x in f.ctx["boosted"]:
        g.add_status(x, "get_boost", g.turn)
    f.done = True
    return True


def _rc_enlargulv(g, f):
    """RC: COST [SB1], choose a grade 2 or greater card with a different card name from this unit from your drop, and put
    it into hand."""
    me = g.p[f.owner]
    if f.k == 1:
        if not me.soul:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.soul_blast(f.owner, 1)
        f.k = 2
    names = g.names(f.holder) if f.holder in g.inst else set()
    cands = [x for x in me.drop if g.card(x).grade >= 2 and g.card(x).name not in names]
    if cands:
        a = _pick(g, f, cands, step_action=10)
        if a is None:
            return False
        g.move(a[1], "hand")
        _log(g, f, f"puts {g.name(a[1])} into hand")
    f.done = True
    return True


def dragon_discard_draw(g, f):
    """#1: When this card is discarded from hand while riding a grade 3 from the ride deck or paying the Stride cost, draw."""
    _log(g, f, f"draws {g.draw(f.owner, 1)}")
    f.done = True
    return True


def _rc_walbrigia(g, f):
    """D-LBT04/003 Colored Bop Dragon, Walbrigia, RC: COST [CB1], draw a card, and this unit gets Power +10000 until end
    of turn."""
    me = g.p[f.owner]
    if f.k == 1:
        if sum(1 for x in me.damage if not g.inst[x].face_down) < 1:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.counter_blast(f.owner, 1)
        _log(g, f, f"pays CB 1, draws {g.draw(f.owner, 1)}")
        g.add_mod(f.holder, "power", 10000, g.turn)
    f.done = True
    return True


_D13 = {code: [_ability(0, (EV_PLACED_RC, EV_PLACED_GC), _dragon(fn)), _ability(1, (272, 187), dragon_discard_draw)]
        for code, fn in (("D-BT13/002", _rc_bliorvis), ("D-BT13/005", _rc_noctursio), ("D-BT13/007", _rc_marstoge),
                         ("D-BT13/010", _rc_skylizen), ("D-BT13/013", _rc_enlargulv), ("D-LBT04/003", _rc_walbrigia))}


# ---------------------------------------------------------------- DZ-BT01 Stealth (event 132: discarded from hand during your
# ride phase, the ride deck cost too; DZ-BT01 factory cases 6144 / 6169, no RTTI names): modelled from the text
def kudenmusubi_call(g, f):
    """DZ-BT01/053 Stealth Dragon, Kudenmusubi: When this card is discarded from hand during your ride phase, you may call
    this card to RC as REST."""
    u = f.holder
    if f.k == 0:
        if u not in g.inst or g.zone_of(u) != "drop":
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="may")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        f.k = 1
    c = _choose_circle(g, f, u, 2)
    if c is None:
        if f.k == 2:
            f.done = True
            return True
        return False
    g.call(u, c)
    g.inst[u].rested = True
    _log(g, f, f"calls this card to {c} as REST")
    f.done = True
    return True


def kageichi_draw(g, f):
    """DZ-BT01/078 Stealth Rogue of Sword Throwing, Kageichi: When this card is discarded from hand during your ride phase,
    COST [SB2], and draw a card."""
    me = g.p[f.owner]
    if len(me.soul) < 2:
        f.done = True
        return True
    if f.asked != "ab_use":
        ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
        return False
    if ip.take_answer(f) == ("yes",):
        g.soul_blast(f.owner, 2)
        _log(g, f, f"pays SB 2, draws {g.draw(f.owner, 1)}")
    f.done = True
    return True


kageichi_draw.live = lambda g, s: len(g.p[s["player"]].soul) >= 2


# ---------------------------------------------------------------- hand-written CONTs: kind 1 + hard_cont(g, uid) -> {stat: n}
def _cont(index, fn, circles):
    a = cdb.Ability(index=index, kind=1, circles=tuple(circles), keyword=0, active_kind=0, active_value=0, flags=0,
                    events=(), steps=[], source="hardcoded", trig=[], st=[], hard=None)
    a.hard_cont = fn                                     # engine._cont_pass adds its result to the unit's stats
    return a


def _vg_named(g, i, part, grade=3):
    vg = g.vg(i)
    return vg is not None and g.grade(vg) >= grade and any(part in n for n in g.names(vg))


def _rode_by(f, g, test):
    new = f.ctx.get("fsub")
    return new is not None and new in g.inst and test(new)


# DZ-BT01 Triumph / Magnolia support (DZ-BT01 factory cases 6166 / 6167 / 6171 / 6212, no RTTI names): from the text
def spino_power(g, f):
    """DZ-BT01/075 Crushing Dragon, Spinoassaulter (RC) 1/Turn: When your opponent's rear-guard is retired by the ability
    of your grade 3 or greater vanguard, this unit gets Power +10000 until end of turn. (event 435, subject = the unit)"""
    u = f.ctx.get("subject")
    vg = g.vg(f.owner)
    if (u in g.inst and g.inst[u].owner != f.owner and vg is not None
            and g.grade(vg) >= 3 and f.holder in g.inst and g.pos_of(f.holder) in ip.RCS):
        g.add_mod(f.holder, "power", 10000, g.turn)
        _log(g, f, "Power +10000 until end of turn")
    f.done = True
    return True


def kitenraiz_call(g, f):
    """DZ-BT01/076 Roaring Thunder Beast, Kitenraiz: When this unit is rode upon by a grade 3 card with "Triumph Dragon" in
    its card name, you may call this card to RC. If you did not call a card, EC3."""
    u = f.holder
    if f.k == 0:
        if not _rode_by(f, g, lambda n: g.card(n).grade == 3 and any("Triumph Dragon" in x for x in g.names(n))):
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="may")
            return False
        f.k = 1 if ip.take_answer(f) == ("yes",) else 3
    if f.k == 1:
        c = _choose_circle(g, f, u, 3)
        if c is None and f.k == 1:
            return False
        if c is not None:
            g.call(u, c)
            _log(g, f, f"calls this card to {c}")
            f.done = True
            return True
    g.energy_charge(f.owner, 3)
    _log(g, f, "no call: Energy Charge 3")
    f.done = True
    return True


def karaleor_draw(g, f):
    """DZ-BT01/080 Roaring Flame Beast, Karaleor: When this unit is rode upon by "Roaring Thunder Beast, Kitenraiz",
    COST [EB2], and draw a card."""
    me = g.p[f.owner]
    if f.k == 0:
        if not _rode_by(f, g, lambda n: "Roaring Thunder Beast, Kitenraiz" in g.names(n)) or me.energy < 2:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) == ("yes",):
            me.energy -= 2
            _log(g, f, f"pays EB 2, draws {g.draw(f.owner, 1)}")
    f.done = True
    return True


def lattice_salvage(g, f):
    """DZ-BT01/121 Mercy Sylvan Horned Beast, Lattice: When this unit is rode upon by a grade 3 card with "Magnolia" in its
    card name, COST [SB1], choose a grade 3 or greater card from your drop or a normal order from your drop, put it into
    hand."""
    me = g.p[f.owner]
    if f.k == 0:
        if not _rode_by(f, g, lambda n: g.card(n).grade == 3 and any("Magnolia" in x for x in g.names(n))) or not me.soul:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.soul_blast(f.owner, 1)
        f.k = 1
    cands = [x for x in me.drop if g.card(x).grade >= 3 or (g.card(x).is_order and g.card(x).order_kind == 1)]
    if cands:
        a = _pick(g, f, cands, step_action=10)
        if a is None:
            return False
        g.move(a[1], "hand")
        _log(g, f, f"puts {g.name(a[1])} into hand")
    f.done = True
    return True


# ---------------------------------------------------------------- look at the top n, up to one matching card to hand, shuffle
def _search(g, f, n, pred, k_from):
    """stage k_from looks, k_from + 1 picks; returns False while waiting, True once done (frame finished)"""
    me = g.p[f.owner]
    if f.k == k_from:
        for _ in range(min(n, len(me.deck))):
            uid = me.deck.pop()
            me.looked.append(uid)
            g.inst[uid].zone = "looked"
        _log(g, f, f"looks at the top {len(me.looked)}")
        f.k = k_from + 1
    cands = [x for x in me.looked if pred(g.card(x))]
    if cands:
        a = _pick(g, f, cands, stop=True, step_action=10)
        if a is None:
            return False
        if a[0] == "pick":
            g.move(a[1], "hand")
            _log(g, f, f"reveals {g.name(a[1])}, puts it into hand")
    for x in list(me.looked):
        g.move(x, "deck_top")
    g.shuffle(f.owner)
    f.done = True
    return True


def is_set_order(c):
    from .engine import is_set_order as iso     # (engine imports this module)
    return iso(c)


def _set_orders(g, i):
    return sum(1 for x in g.p[i].order_zone if is_set_order(g.card(x)))


def baldareid_search(g, f):
    """DZ-BT02/009 Baldareid (RC): At the end of the battle this unit boosted, if your order zone has a set order,
    COST [put this unit into soul], look at the top five, choose up to one grade 2 or greater unit card or up to one set
    order, reveal it and put it into hand, and shuffle the deck. (event 21)"""
    u = f.holder
    if f.k == 0:
        if not _set_orders(g, f.owner) or g.pos_of(u) not in ip.RCS:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.move(u, "soul")
        f.k = 1
    return _search(g, f, 5, lambda c: (c.is_unit and c.grade >= 2) or is_set_order(c), 1)


def vyrgilla_search(g, f):
    """DZ-BT02/069 Shooting Star, Vyrgilla: When this unit is rode upon, look at the top seven, choose up to one grade 2
    card, reveal it and put it into hand, and shuffle. Rode upon by a grade 3+ "Vyrgilla": look at the whole deck."""
    if f.k == 0:
        new = f.ctx.get("fsub")
        whole = new in g.inst and g.card(new).grade >= 3 and any("Vyrgilla" in x for x in g.names(new))
        f.ctx["n"] = len(g.p[f.owner].deck) if whole else 7
        f.k = 1
    return _search(g, f, f.ctx["n"], lambda c: c.grade == 2, 1)


def _ezerwur(g, u):
    return u in g.inst and any("Ezerwur" in x for x in g.names(u))


def cosmor_call(g, f):
    """DZ-SS07/011 Flare Cosmor AUTO (Drop): When your unit with "Ezerwur" in its card name is placed on RC, COST [CB1], and
    call this card to the back row RC in the same column as that unit. (event 64; shortcut: the "placed by your Vyrgilla
    vanguard's ability = CB0" reduction is not modelled, upgrade when a recording needs it)"""
    from .engine import BEHIND
    me = g.p[f.owner]
    u, sub = f.holder, f.ctx.get("subject")
    if f.k == 0:
        back = BEHIND.get(g.pos_of(sub)) if _ezerwur(g, sub) and g.inst[sub].owner == f.owner else None
        up = sum(1 for x in me.damage if not g.inst[x].face_down)
        if back is None or back == "BC" or g.zone_of(u) != "drop" or up < 1:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.counter_blast(f.owner, 1)
        g.call(u, back, by=f)
        _log(g, f, f"calls this card to {back}")
    f.done = True
    return True


def cosmor_stand(g, f):
    """Flare Cosmor AUTO (back row RC): When your unit with "Ezerwur" in its card name stands during your battle phase,
    stand this unit. (event 369)"""
    if _ezerwur(g, f.ctx.get("subject")) and g.pos_of(f.holder) in ("BL", "BC", "BR"):
        g.stand(f.holder, by=f.owner)
        _log(g, f, "stands")
    f.done = True
    return True


_BT02 = {
    "DZ-BT02/009": [_cont(0, lambda g, u: {"power": 5000} if g.battle is not None and g.battle.booster == u
                          and g.vg(g.inst[u].owner) is not None and g.grade(g.vg(g.inst[u].owner)) >= 3
                          and _set_orders(g, g.inst[u].owner) >= 2 else {}, circles=(2,)),
                    _ability(1, (21,), baldareid_search, circles=(2,))],
    "DZ-BT02/069": [_ability(1, (5,), vyrgilla_search)],   # shortcut: the {ACT}{VC} reveal-from-ride-deck CRIT+1 is not
    #                                                        modelled yet (no ride-deck reveal cost helper)
    "DZ-SS07/011": [_ability(0, (64,), cosmor_call, circles=(9,)), _ability(1, (369,), cosmor_stand, circles=(5,))],
}


def triumph_act(g, f):
    """DZ-SD01/001 Triumph Dragon ACT (VC) 1/Turn: COST [CB1], search your deck for up to one card with the same card
    name as this unit, reveal it and put it into hand, shuffle the deck, and this unit gets Power +10000 until end of turn."""
    me = g.p[f.owner]
    if f.k == 0 and f.asked is None:
        g.counter_blast(f.owner, 1)
    name = g.name(f.holder)
    cands = [x for x in me.deck if g.name(x) == name]
    if cands:
        a = _pick(g, f, cands, stop=True, step_action=10)
        if a is None:
            return False
        if a[0] == "pick":
            g.move(a[1], "hand")
            _log(g, f, f"reveals {g.name(a[1])}, puts it into hand")
    g.shuffle(f.owner)
    g.add_mod(f.holder, "power", 10000, g.turn)
    _log(g, f, "Power +10000 until end of turn")
    f.done = True
    return True


def triumph_auto(g, f):
    """Triumph Dragon AUTO (VC): When this unit attacks a vanguard, COST [EB4], choose one of your opponent's rear-guards,
    retire it, and this unit gets Power +5000 / Critical +1 until end of that battle. (event 12)"""
    me = g.p[f.owner]
    if f.k == 0:
        if me.energy < 4:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        me.energy -= 4
        f.k = 1
    opp = [x for c, x in g.p[1 - f.owner].circles.items() if c in ip.RCS and x is not None]
    if opp:
        a = _pick(g, f, opp, step_action=15)
        if a is None:
            return False
        g.retire(a[1], by=f.owner)
        _log(g, f, f"retires {g.name(a[1])}")
    g.add_mod(f.holder, "power", 5000, -1)
    g.add_mod(f.holder, "crit", 1, -1)
    _log(g, f, "Power +5000 / Critical +1 until end of that battle")
    f.done = True
    return True


_TRIUMPH = {
    "DZ-SD01/001": [_act(0, triumph_act, costs=({"cost": 0x10001},), flags=1),
                    _ability(1, (12,), triumph_auto, circles=(1,))],
    "DZ-BT01/075": [_ability(0, (435,), spino_power, circles=(2,), flags=1)],
    "DZ-BT01/076": [_ability(0, (5,), kitenraiz_call),
                    _cont(1, lambda g, u: {"shield": 10000} if _vg_named(g, g.inst[u].owner, "Triumph Dragon") else {},
                          circles=(3,))],          # {CONT}{GC}
    "DZ-BT01/080": [_ability(0, (5,), karaleor_draw),
                    _cont(1, lambda g, u: {"power": 5000} if g.tp == g.inst[u].owner
                          and _vg_named(g, g.inst[u].owner, "Triumph Dragon") else {}, circles=(2,))],
    "DZ-BT01/121": [_ability(0, (5,), lattice_salvage),
                    _cont(1, lambda g, u: {"power": 5000} if g.tp == g.inst[u].owner
                          and _vg_named(g, g.inst[u].owner, "Magnolia") else {}, circles=(2,))],
}
_STEALTH = {"DZ-BT01/053": [_ability(0, (132,), kudenmusubi_call)], "DZ-BT01/078": [_ability(0, (132,), kageichi_draw)]}


# ---------------------------------------------------------------- DZ-SS11/012 King of Knights, Alfred, third ability
def alfred_stand(g, f):
    """AUTO (VC) 1/Turn: When this unit attacks, COST [CB1], choose one of your rear-guards with only <<Royal Paladin>> for
    its clan, and STAND it; two instead of one if your opponent's vanguard is grade 3 or greater.
    FightAbility_DZ_SS11_012_03 vf36 0x14009e380 (read 2026-12-05): select count 2 when the other player's VC (query zone 2)
    is grade >= 3, else 1. The rest (attack trigger, CB1, stand) is constructor data: from the text.
    shortcut: the CB is paid with the first face-up damage (hardcoded abilities do not ask yet, see softness item 2);
    "only Royal Paladin" = clan 2 and no extra clan"""
    me = g.p[f.owner]
    if f.k == 0:
        if sum(1 for u in me.damage if not g.inst[u].face_down) < 1:
            f.done = True
            return True
        if f.asked != "ab_use":
            ip.ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
            return False
        if ip.take_answer(f) != ("yes",):
            f.done = True
            return True
        g.counter_blast(f.owner, 1)
        _log(g, f, "pays CB 1")
        opp = g.vg(1 - f.owner)
        f.ctx["need"] = 2 if opp is not None and g.grade(opp) >= 3 else 1
        f.ctx["chosen"] = []
        f.k = 1
    while len(f.ctx["chosen"]) < f.ctx["need"]:
        cands = [u for c, u in me.circles.items() if c in ip.RCS and u is not None and u not in f.ctx["chosen"]
                 and g.card(u).clan == 2 and not g.extra_clans(u)]
        if not cands:
            break
        if f.asked != "ab_select":
            ip.ask(g, f, "ab_select", [("pick", u) for u in cands], step=_step(17), select={})
            return False
        f.ctx["chosen"].append(ip.take_answer(f)[1])
    for u in f.ctx["chosen"]:
        g.stand(u, by=f.holder)
    if f.ctx["chosen"]:
        _log(g, f, "stands " + ", ".join(g.name(u) for u in f.ctx["chosen"]))
    f.done = True
    return True


# ---------------------------------------------------------------- DZ-SS01/004 Elementaria Sanctitude (Blitz order)
def _other_crest(g, i):
    """a card other than "Energy Generator" in player i's crest zone (vgsim: pl.crests; the Energy Generator is pl.crest)"""
    return any(g.card(u).name != "Energy Generator" for u in g.p[i].crests)


def sanctitude_playable(g, i, u):
    """FightAbility_DZ_SS01_004_03 vf29 0x14009aa60: playable only while your crest zone (query zone 0x11) holds no card
    whose name differs from card 0x1ff (Energy Generator); and the cost must be payable unless it is waived (below)."""
    if _other_crest(g, i):
        return False
    return _other_crest(g, 1 - i) or any(x != u for x in g.p[i].hand)


def sanctitude_play(g, f):
    """vf33 0x14009b840: the cost [discard a card from hand], waived (request +0x2ae) when your OPPONENT's crest zone holds
    a card other than "Energy Generator". vf36 0x14009b9f0: choose one of your units; vf39 0x14009bf20 / vf42 0x14009a760:
    status "cannot be hit" until end of that battle on it, then effect 1 removes this card (sub_1402ff690).
    shortcut: "your units" = your VC and RCs (the exact zone of select builder 0x14030a130 is not read)"""
    me = g.p[f.owner]
    if f.k == 0:
        if not _other_crest(g, 1 - f.owner):
            hand = [x for x in me.hand if x != f.holder]
            if f.asked != "ab_cost":
                ip.ask(g, f, "ab_cost", [("cost", (x,)) for x in hand], entry=None)
                return False
            u = ip.take_answer(f)[1][0]
            g.move(u, "drop")
            _log(g, f, f"discards {g.name(u)}")
        f.k = 1
    if f.k == 1:
        units = [u for c, u in me.circles.items() if u is not None]
        if units:
            if f.asked != "ab_select":
                ip.ask(g, f, "ab_select", [("pick", u) for u in units], step=_step(0), select={})
                return False
            u = ip.take_answer(f)[1]
            g.add_status(u, "cant_be_hit", -1)
            _log(g, f, f"{g.name(u)} cannot be hit until end of that battle")
        if f.holder in g.inst and g.zone_of(f.holder) != "removed":
            g.move(f.holder, "removed")
            _log(g, f, "removes this card")
    f.done = True
    return True


sanctitude_play.playable = sanctitude_playable


def _order(index, run, keyword=0):
    """A hand-written order (kind 4): Game._order_ok asks run.playable; run pays its own cost."""
    return cdb.Ability(index=index, kind=4, circles=(), keyword=keyword, active_kind=0, active_value=0, flags=0,
                       events=(), steps=[], source="hardcoded", trig=[], st=[], hard=run)


_OPP_VG_G3 = {"zone": 0x20011, "grade": 3, "grade_compare": 1, "kind": 5}
# ---------------------------------------------------------------- registry
BY_CODE = {
    "DZ-BT01/011": [_ability(0, (EV_PLACED_GC, EV_RIDE_DECK_DISCARD), gc_or_ride_discard_draw),
                    _ability(1, (EV_PLACED_RC,), biscotti_look)],
    "DZ-BT01/014": [_ability(0, (EV_PLACED_GC, EV_RIDE_DECK_DISCARD), gc_or_ride_discard_draw),
                    _ability(1, (EV_PLACED_RC,), sea_rumble_salvage)],
    "DZ-SS01/015": [_ability(0, (EV_PLACED_RC_FROM_HAND_MAIN,), hakusui_remred)],
    "DZ-BT04/013": [_act(0, levidras_act, costs=({"cost": 0x10001},), flags=1),
                    _ability(1, (EV_UNIT_ACTS,), levidras_auto, circles=(1,)),
                    _act(2, levidras_final, conditions=(_OPP_VG_G3,), costs=({"cost": 0x10002},), keyword=20)],
    "DZ-SS01/004": [_order(3, sanctitude_play)],          # FightAbility_DZ_SS01_004_03
    "DZ-BT01/005": [_ability(0, (EV_PLACED_GC, EV_RIDE_DECK_DISCARD), gc_or_ride_discard_draw),
                    _ability(2, (EV_PLACED_RC,), tizkar_boost)],   # FightAbility_DZ_BT01_005_2
    # FightAbility_DZ_SS11_012_03 only; _01 (CONT power / crit) and _02 (ACT search + CB cut) are not modelled yet
    "DZ-SS11/012": [_ability(3, (3,), alfred_stand, circles=(1,), flags=1)],
    "DZ-BT01/008": [_ability(0, (EV_PLACED_GC, EV_RIDE_DECK_DISCARD), gc_or_ride_discard_draw),
                    _ability(2, (EV_PLACED_RC,), pansmermia_search)],   # FightAbility_DZ_BT01_008_2
    "DZ-BT01/052": [_ability(1, (292,), yumna_boost, circles=(2,))],   # FightAbility_DZ_BT01_052_01
    **_D13,
    **_STEALTH,
    **_TRIUMPH,
    **_BT02,
}
# reprints (SP / SR printings) share the name: the game's factories match them by reprint id, vgsim by name
BY_NAME = {"Divine Sister, Biscotti": BY_CODE["DZ-BT01/011"], "Sea Rumble Brave Shooter": BY_CODE["DZ-BT01/014"],
           "Flame Leaf Chaotic Dance, Hakusui&Remred": BY_CODE["DZ-SS01/015"],
           "Destined One of Infinity, Levidras": BY_CODE["DZ-BT04/013"],
           "Elementaria Sanctitude": BY_CODE["DZ-SS01/004"], "Steam Gunner, Tizkar": BY_CODE["DZ-BT01/005"],
           "King of Knights, Alfred": BY_CODE["DZ-SS11/012"],
           "Bullet of Creation, Pansmermia": BY_CODE["DZ-BT01/008"], "Dragritter, Yumna": BY_CODE["DZ-BT01/052"],
           "Pealing Dragon, Bliorvis": _D13["D-BT13/002"], "Soul Funeral Dragon, Noctursio": _D13["D-BT13/005"],
           "Macrocosmic Dragon, Marstoge": _D13["D-BT13/007"], "Sword Light Dragon, Skylizen": _D13["D-BT13/010"],
           "Sea Strike Dragon, Enlargulv": _D13["D-BT13/013"], "Colored Bop Dragon, Walbrigia": _D13["D-LBT04/003"],
           "Stealth Dragon, Kudenmusubi": _STEALTH["DZ-BT01/053"],
           "Stealth Rogue of Sword Throwing, Kageichi": _STEALTH["DZ-BT01/078"],
           "Roaring Thunder Dragon, Triumph Dragon": _TRIUMPH["DZ-SD01/001"],
           "Crushing Dragon, Spinoassaulter": _TRIUMPH["DZ-BT01/075"],
           "Roaring Thunder Beast, Kitenraiz": _TRIUMPH["DZ-BT01/076"],
           "Roaring Flame Beast, Karaleor": _TRIUMPH["DZ-BT01/080"],
           "Mercy Sylvan Horned Beast, Lattice": _TRIUMPH["DZ-BT01/121"],
           "Great Sickle of White Flash, Baldareid": _BT02["DZ-BT02/009"],
           "Shooting Star, Vyrgilla": _BT02["DZ-BT02/069"],
           "Flare Cosmor": _BT02["DZ-SS07/011"]}


# ---------------------------------------------------------------- DZ-SD01/005 Energy Generator, "when you ride"
ENERGY_GENERATOR = 511


def energy_generator_enter(g, f):
    """AUTO (the ride deck crest every Standard player has): "When you ride, put this card into the crest zone, and if you went
    second, EC3." The game lists it with the other ride AUTOs, the player picks the order (replay 20261201-171055 #7-#8:
    hand 5 = the ridden card's draw not done yet, the Energy Generator taken first)."""
    from .engine import ENERGY_CHARGE
    pl = g.p[f.owner]
    if not pl.crest:
        pl.crest = True
        _log(g, f, "the Energy Generator enters the crest zone")
        if not pl.went_first:
            g.energy_charge(f.owner, ENERGY_CHARGE)
    f.done = True
    return True


ENERGY_GENERATOR_ENTER = _ability(0, (246,), energy_generator_enter)


def for_card(card):
    """The hand-written abilities of a card (empty for most cards)."""
    # by name only for a card with no rows of its own: retail BT01/001 "King of Knights, Alfred" has rows, DZ-SS11/012 none
    return BY_CODE.get(card.code) or (BY_NAME.get(card.name) if not card.abilities else None) or []
