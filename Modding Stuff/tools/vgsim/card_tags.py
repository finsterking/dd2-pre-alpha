"""Our own card analyser (2026-11-13, user: "build our own" instead of extracting the DD2 Super mod's): behaviour tags for
every card from its decoded ability rows, and from them the AI table values (DeckCardTbl prio / guardPrio + the 8
ComPrioList columns) so the generic CPU AI 0099 plays any deck with sensible priorities.

Tags come only from vgsim's own readings: concepts = describe.row_concepts (action numbers checked against the printed
text), where an ability works = its header circles (engine.CIRCLE_CODES) or, without circles, its trigger event
(interp.EVENTS 1 placed on VC, 2 / 19 placed on RC, 6 placed on GC), Sentinel = keyword 1, persona = master icon.
Not computable from rows, so left out: Music (no action / keyword / order category for it in vgsim) and "named units"
groups (name filters live in selects and conditions with per-card meanings; clan and folded name are given as keys).

How the AI reads each value (fight_ai common files, disassembled with tools/re/luadis.py 2026-11-13):
  Ride      ride pick (RidePhase_Special / VintageRideCardSelect), higher = ride it
  NCall     main phase call order (SortPrioCardList: 0 = "Prio Zero", never called), also which copy of a grade the
            vintage mulligan keeps (Common_ChangeCard_Vintage)
  guardPrio guard order (GuardianCall_Special_CreateGuardianData sorts by it, higher first); Sentinels go the
            IsSentinel path, so perfect guards keep 0 as retail
  HandCost  discard cost pick (Common_PayCostSelect: highest paid first; vintage keeps the next ride by itself)
  PayCostRideDeck  ride deck / Stride discard (Common_RideDeckCost, highest first): rows_for gave 0 = first card
  CBCost / SBCost / Heal / RemovePrison: kept as rows_for (1 / 1 / 1 / 0, as the retail vintage tables)
  prio      sorts and G assist removal, higher = more valuable

    python -E -X utf8 -m vgsim.card_tags CODE [CODE ...]     tags + values of cards
    python -E -X utf8 -m vgsim.card_tags check               self-check (known cards + every Super pool deck)
    python -E -X utf8 -m vgsim.card_tags measure [N] [GAMES] [SEED] [P2] [ARM ...]   paired vgsim fights, old values vs these (or lua+mix=PART)
"""
import sys

from . import carddb as cdb
from . import describe

VC_EVENTS, RC_EVENTS, GC_EVENTS = {1, 4}, {2, 19}, {6}
VC_CIRCLES, RC_CIRCLES, GC_CIRCLES = {1}, {2, 4, 5, 10, 15, 16}, {3}
FRONT_CIRCLES, BACK_CIRCLES = {4, 15, 16}, {5, 10}
# what a concept is worth to the AI's ordering (only the order matters: a stand or a critical wins games)
WEIGHT = {"stand": 4, "critical": 3, "drive": 2, "retire": 2, "lock": 2, "call": 2, "draw": 2, "look at the top": 1,
          "soul charge": 1, "power": 1, "per unit": 1, "per rear-guard": 1, "into the hand": 1, "cannot stand": 1}
RETIRE_COSTS = {7, 19, 29, 48}


def where(a):
    """Places an ability works from: subset of {'VC', 'RC', 'GC'}; empty = elsewhere (hand, soul, drop, order)."""
    cs = set(a.circles)
    out = {"VC"} if cs & VC_CIRCLES else set()
    out |= {"RC"} if cs & RC_CIRCLES else set()
    out |= {"GC"} if cs & GC_CIRCLES else set()
    if not cs:
        ev = {e & 0xFFFF for e in a.events}
        out |= {"VC"} if ev & VC_EVENTS else set()
        out |= {"RC"} if ev & RC_EVENTS else set()
        out |= {"GC"} if ev & GC_EVENTS else set()
    return out


def tags(c):
    """{tag: value} of one card. Booleans are only present when true."""
    t = {"grade": c.grade, "clan": c.clan, "name_key": describe_fold(c.name), "vc_score": 0, "rc_score": 0}
    if c.is_trigger:
        t["trigger"] = cdb.TRIGGER_NAMES.get(c.trigger_kind, "?")
    if c.sentinel:
        t["sentinel"] = True
    if c.is_unit and c.grade == 1 and c.shield == 0:
        t["perfect_guard"] = True
    if c.persona:
        t["persona"] = True
    if c.grade >= 4 or c.type == cdb.T_G:
        t["g_unit"] = True
    if c.skill == cdb.SK_BOOST:
        t["booster"] = c.power
    if c.is_order:
        t["order"] = {1: "normal", 2: "blitz", 3: "set"}.get(c.order_kind, "?")
        if c.order_kind == 2 or c.shield > 0:
            t["trigger_order"] = True             # guards from hand (blitz / an order with shield)
    circles = set()
    for a in c.abilities:
        if a.kind not in (1, 2, 3, 4) or a.keyword == 1:
            continue
        con = describe.row_concepts(c, a)
        w = where(a)
        circles |= set(a.circles)
        val = sum(WEIGHT.get(x, 0) for x in con) or (1 if a.kind != 1 else 0)
        if "VC" in w or (not w and a.kind == 4):
            t["vc_score"] += val
        if "RC" in w:
            t["rc_score"] += val
        if any(e.get("action") == 17 for st in a.st for e in st["effects"]) and not c.is_trigger:   # 132 = ride (stand)
            t["restand"] = "vc" if w == {"VC"} else "rc" if w == {"RC"} else "any"
        for k, flag in (("lock", "lock"), ("unlock", "unlock"), ("call", "caller"), ("draw", "draws"),
                        ("persona ride", "persona_ride")):
            if k in con or (k == "persona ride" and any(e.get("action") == 208 for st in a.st for e in st["effects"])):
                t[flag] = True
        if any(e.get("action") == 247 for st in a.st for e in st["effects"]):
            t["unlock"] = True
        if c.is_order and "retire" in con and any(x[0] in RETIRE_COSTS for s in a.steps for x in s["costs"]):
            t["self_retire_order"] = True
    if circles & FRONT_CIRCLES and not circles & BACK_CIRCLES:
        t["positional"] = "front"
    elif circles & BACK_CIRCLES and not circles & FRONT_CIRCLES:
        t["positional"] = "back"
    # finisher: a grade 3+ whose vanguard skill stands, adds critical / drive or removes guards
    if c.grade >= 3 and c.is_unit and t["vc_score"] >= 3 and any(
            describe.row_concepts(c, a) & {"stand", "critical", "drive", "retire", "lock"} and "VC" in where(a)
            for a in c.abilities):
        t["finisher"] = True
    return t


def describe_fold(name):
    from .super_decks import fold
    return fold(name)


def values(cards):
    """[(DeckCardTbl row, ComPrioList row)] for one deck's distinct cards, same shapes as make_ai_table.rows_for.
    Each grade counts down from the retail tops (G3 33, G2 25, G1 13) in order of the card's worth, so the best card of
    a grade gets the highest prio / ride / call and is guarded with and discarded last."""
    tg = {c.id: tags(c) for c in cards}
    worth = {c.id: tg[c.id]["vc_score"] + tg[c.id]["rc_score"] + (c.power // 1000 if c.is_unit else 0) for c in cards}
    vc_worth = {c.id: tg[c.id]["vc_score"] * 2 + worth[c.id] for c in cards}
    rc_worth = {c.id: tg[c.id]["rc_score"] * 2 + (c.power // 1000 if c.is_unit else 0) +
                (1 if "booster" in tg[c.id] else 0) for c in cards}
    rank = lambda key, grade, cid: sorted((x.id for x in cards if x.grade == grade and normal(tg[x.id])),
                                           key=lambda i: (-key[i], i)).index(cid)
    out = []
    for c in sorted(cards, key=lambda c: c.id):
        t = tg[c.id]
        g = c.grade
        if "g_unit" in t:                       # G units: the generic AI cannot Stride, they only need their row
            prio, guard, ride, call, hand = 1, 0, 0, 0, 0
        elif "perfect_guard" in t or "sentinel" in t:
            prio, guard, ride, call, hand = 29, 0, 11 if g == 1 else 0, 0, 0
        elif not c.is_unit:                     # orders: SelectMainPhase is pre-weighted by NCall for orders too
            blitz = t.get("order") == "blitz"
            prio, guard, ride, call, hand = 1, 40 if blitz else 0, 0, 0 if blitz else 12, 2
        elif g == 0:
            heal = t.get("trigger") == "heal"
            prio, guard = 1, (53 if t.get("trigger") else 29) - (1 if heal else 0)   # heals kept a little longer
            ride, call = 0, 0
            hand = 1 if heal else 3 if t.get("trigger") else 2
        else:
            r_all, r_vc, r_rc = rank(worth, g, c.id), rank(vc_worth, g, c.id), rank(rc_worth, g, c.id)
            top = {3: 33, 2: 25, 1: 13}.get(g, 33)
            prio = max(top - r_all, {3: 30, 2: 20, 1: 10}.get(g, 30))
            ride = max(top - r_vc, prio - 4)
            if g == 1:
                ride += 1                       # rows_for / retail: G1 ride a step above G1 call
            if g >= 3:                          # vintage G3s have no shield: calling one is free once the ride is done;
                call = 1 if "finisher" in t and t["rc_score"] == 0 else max(25 - r_rc, 20)   # a VC-only finisher last
                guard = 1 + min(r_all, 3)
                hand = 11 + min(r_all, 3)
            else:
                call = max(top - r_rc, top - 5)
                guard = {2: 21, 1: 11}[g] + min(r_all, 3)       # the least valuable copy guards first
                hand = {2: 21, 1: 13}[g] + min(r_all, 4)        # and is discarded first
        row = (c.id, c.code, g, prio, guard, 1, 1, 1, 0, f"Card{c.id}")
        out.append((row, (ride, call, hand, 0, 1, 1, 1, hand)))
    return out


def normal(t):
    return not ({"g_unit", "perfect_guard", "sentinel"} & t.keys())


def check():
    db = cdb.load_db()["cards"]
    by = {c.code: c for c in sorted(db.values(), key=lambda c: -c.id)}
    want = {"BT04/011": {"sentinel", "perfect_guard"},            # Dark Shield, Mac Lir
            "BT05/004": {"finisher"},                             # Phantom Blaster Overlord
            "BT04/001": {"finisher"}}                             # Phantom Blaster Dragon
    bad = []
    for code, need in want.items():
        t = tags(by[code])
        if need - t.keys():
            bad.append(f"{code}: missing {need - t.keys()} in {t}")
    # restand / lock / persona must each be found on some card
    found = {k: sum(k in tags(c) for c in db.values()) for k in ("restand", "lock", "unlock", "persona", "finisher",
                                                                    "sentinel", "trigger_order", "positional")}
    bad += [f"no card tagged {k}" for k, n in found.items() if not n]
    from . import super_decks
    n = 0
    for sid, v in super_decks.pool().items():
        cards = [db[i] for i in sorted(set(v["main"] + v["ride"] + [v["starter"]]))]
        for row, prio in values(cards):
            c = db[row[0]]
            n += 1
            if not (0 <= row[3] <= 33 and 0 <= row[4] <= 53 and all(0 <= x <= 40 for x in prio)):
                bad.append(f"sd:{sid} {c.code}: value out of range {row} {prio}")
            if c.is_unit and (c.sentinel or (c.grade == 1 and c.shield == 0)) and (prio[1] or prio[7]):
                bad.append(f"sd:{sid} {c.code}: sentinel / perfect guard is called or discarded {prio}")
            if c.is_unit and 1 <= c.grade <= 3 and normal(tags(c)) and not prio[1]:
                bad.append(f"sd:{sid} {c.code}: a grade {c.grade} unit that is never called {prio}")
    print(f"tag counts over {len(db)} cards: {found}")
    print(f"{n} pool rows checked; {len(bad)} problems")
    for b in bad[:20]:
        print("  " + b)
    return not bad


def measure(n_decks=100, games=4, seed=41, p2="lua", jobs=6, arms=("lua",)):
    """Paired before / after: n_decks random vintage Super pool decks, each against one random vintage CPU deck (its own
    AI with p2=lua, or a vgsim player), `games` deals; base arm lua+old (rows_for), each arm in `arms` (lua = these
    values, lua+mix=PART = only that part of them) on the same (deck, opponent, deal). z = (lost->won - won->lost) /
    sqrt(both), as train_rules.paired. A run folder resumes, so new arms reuse the base games."""
    import json
    import math
    import random
    from . import super_decks, train
    rng = random.Random(seed)
    decks = rng.sample(sorted(super_decks.ids(cdb.VINTAGE)), n_decks)
    opps = train.cpu_recipes()
    pairs = [(d, rng.choice(opps)) for d in decks]
    jl = [{"a": a, "b": b, "p1": p, "p2": p2, "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for a, b in pairs for k in range(games) for p in ("lua+old",) + tuple(arms)]
    out = train.OUT / f"card_tags_{p2}_{seed}_{n_decks}x{games}"
    train.run_jobs(jl, out, jobs, label="card_tags measure")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    want = {(a, b, k) for a, b in pairs for k in range(games)}
    won = lambda p: {(r["a"], r["b"], r["k"]): r.get("winner") == 0 for r in rows
                     if r["p1"] == p and (r["a"], r["b"], r["k"]) in want}
    base = won("lua+old")
    res = {}
    for p in arms:
        new = won(p)
        ks = [k for k in base if k in new]
        wa, wb = sum(base[k] for k in ks), sum(new[k] for k in ks)
        up = sum(new[k] and not base[k] for k in ks)
        dn = sum(base[k] and not new[k] for k in ks)
        z = (up - dn) / math.sqrt(up + dn) if up + dn else 0.0
        print(f"{out.name} {p}: {len(ks)} paired deals; wins old {wa} ({wa / max(1, len(ks)):.1%}) -> {wb} "
              f"({wb / max(1, len(ks)):.1%}); lost->won {up}, won->lost {dn}, z {z:.2f}")
        res[p] = (len(ks), wa, wb, up, dn, z)
    return res


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        sys.exit(0 if check() else 1)
    if sys.argv[1:2] == ["measure"]:      # measure [n_decks] [games] [seed] [p2] [arm ...]
        a = sys.argv[2:]
        measure(*(int(x) for x in a[:3]), *a[3:4], **({"arms": a[4:]} if a[4:] else {}))
        sys.exit()
    db = cdb.load_db()["cards"]
    by = {c.code: c for c in db.values()}
    for code in sys.argv[1:]:
        c = by[code]
        print(code, c.name, tags(c))
