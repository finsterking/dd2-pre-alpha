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
}
# reprints (SP / SR printings) share the name: the game's factories match them by reprint id, vgsim by name
BY_NAME = {"Divine Sister, Biscotti": BY_CODE["DZ-BT01/011"], "Sea Rumble Brave Shooter": BY_CODE["DZ-BT01/014"],
           "Flame Leaf Chaotic Dance, Hakusui&Remred": BY_CODE["DZ-SS01/015"],
           "Destined One of Infinity, Levidras": BY_CODE["DZ-BT04/013"]}


def for_card(card):
    """The hand-written abilities of a card (empty for most cards)."""
    return BY_CODE.get(card.code) or BY_NAME.get(card.name) or []
