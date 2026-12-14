"""Hand encodings for G-FC01 Generation Stride (Mar 2015) in mod vintage_g_fc01 (built for vgsim testing, not installed).
Drafts from the DD2 Super mod's rows come from super_hand.json (import_super.py); entries here win over them. Same format as sets/bt17/_data/hand_encodings.py (its helpers are in encode_lib.py); apply_hand.py writes
these into the specs, the printed texts stay. G-TD02/001 and G-TD03/001 use their OLD printed text (make_specs.OLD_TEXT).

Facts used (show_rows.py, 2026-11-12): Stride = kind 8 row with cost 0x3001b (DZ-BT06/005#0, on the "(cannot be in your main
deck)" paragraph; the Stride paragraph itself has no row, as on retail DZ-BT06/005). Generation Break = header keyword 15 (GB1) /
16 (GB2) (D-SS03/006#0, D-SS03/001#0), counted by the game on face-up G units on VC + G zone. Event 186 your G unit strides
during your turn (DZ-BT06/FFR17#1), 14 this unit's attack hits a vanguard, 12 attacks a vanguard, 41 boosts a vanguard,
26 intercepts, 100 is attacked (EB01/034#1), 1 placed on VC, 2 placed on RC, 330 forerunner. Deck zone 0x5007f after action 174
= same name as the unit chosen before (BT08/028#1); 0x5001f / 0x1001f = same name as the card chosen in select 0 (BT09/010#1);
zone low 0x82 = other than this card + the same name as it (exe oracle zonelows; DZ-BT02/061#0 uses 0x30082).
Zone low 0xE2 (ours, engine 10.6.143 approxfix.c) = the same name as one of your units (VC, Legion mate, RC). CONT grant of a row to units = action 18, amount = row
(DZ-LBT01/001#0). Select grade compare 1 >=, 2 <=, 5 =; filter 3 = different name from card id V, 19 = grade <= V.
"""
import json
from pathlib import Path

from encode_lib import *  # noqa: F401,F403

GEAR_CHRONICLE, NEO_NECTAR = 19, 25
KNIGHT_OF_TWIN_SWORD = 31026            # G-TD02/006 (this mod)
BOOSTED = ("DZ-BT08/070#1:steps[0].conditions[0]", NOF)                 # this unit is boosted (its name filter cleared)
STRIDE_TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0},
               "_note": "the Stride rule's text; its row (kind 8, cost 0x3001b, DZ-BT06/005#0) is on paragraph #0, as on retail DZ-BT06/005",
               "_close": "exact: Stride works from the #0 row (engine gunits.c, user-confirmed 2026-10-30 on G-TD01/001)"}


def gb(n, enc):
    enc = merge(enc)
    enc.setdefault("set", {})["keyword"] = 14 + n
    enc["_note"] = enc.get("_note", "") + f"; Generation Break {n} = keyword {14 + n}"
    return enc


def vc_attack_vg(amount):
    return {"from": ATTACK_VG, "set": {"steps[0].effects[0].amount": amount},
            "_note": f"BT04/018#1 (VC: attacks a vanguard, +N until end of that battle), +{amount}"}


def rc_gb1_attack(amount=3000):
    return gb(1, {"from": ATTACK_VG, "set": {"circle": 2, "steps[0].effects[0].amount": amount},
                  "_note": f"BT04/018#1 on RC: attacks a vanguard, +{amount} until end of that battle"})


INTERCEPT = {"from": "BT02/056#0", "clear": ["steps[0].conditions[0]"],
             "_note": "BT02/056#0 (intercepts: shield +5000 until end of that battle) without its clan-vanguard condition"}
ATTACKED = {"from": "EB01/034#1", "clear": ["steps[0].conditions[0]"], "set": {"circle_count": 2, "circle": "0x20001"},
            "_note": "EB01/034#1 (event 100 this unit is attacked, +5000 until end of that battle) on VC and RC, no boost condition"}
BOOST4 = gb(1, {"from": "BT05/056#0", "clear": ["steps[0].conditions[0]"],
                "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                "_note": "BT05/056#0 (RC: boosts a vanguard, event 41: the boosted unit +4000 until end of that battle) without "
                         "its clan filter and hand condition"})
SENTINEL = {"from": "BT01/011#0", "_note": "Sentinel (BT01/011#0)"}
FORERUNNER = {"from": "BT09/028#0", "_note": "Forerunner (BT09/028#0, event 330)"}
OPP_G2 = {"steps[0].selects[0].zone": "0x30011", "steps[0].selects[0].grade": 2, "steps[0].selects[0].grade_compare": 2}   # low 0x11 = opponent's + grade (0x0e never reads the grade, exe check)


def same_name_call(event, circle, cost=(), conds=(), sel_zone="0x30001", plus=None, what=""):
    """Choose one of your rear-guards, search the deck for up to one card with the same name, call it to RC, shuffle
    (BT08/028#1's two steps: select + action 174, then deck zone 0x5007f + call + shuffle); plus = that unit +N EOT."""
    enc = {"from": "BT08/028#1", "clear": [] if conds else ["steps[0].conditions[0]"],
           "set": {"kind": 2, **at("steps[0].selects[0]", zone=sel_zone, **NOF)},
           "_note": f"BT08/028#1 (choose a rear-guard, same-name deck search, call, shuffle) on event {event}: {what}"}
    if plus:
        # 0x1f0000 = the card the effect just before called (check_refs), so the power goes between the call and the shuffle
        ent(enc, "steps[1].effects[1]", CHOSEN_POWER, target="0x1f0000", amount=plus, duration=1)
        ent(enc, "steps[1].effects[2]", SHUFFLE, target=1)
        enc["_note"] += f", the called unit +{plus} until end of turn"
    if cost:
        enc["set"].update(MAY)
    return with_header(enc, event=event, circle=circle, cost=cost, conds=conds)


def deck_grade_call(event, circle, grade, cost=(), conds=(), filt=None, what=""):
    return deck_call_on(event, list(cost), filt, what, circle=circle, number="0x10002", place=0, grade=grade, conds=conds)



def _super():
    """import_super.py's drafts: {code: {paragraph: encoding}}"""
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    return {code: {int(i): e for i, e in encs.items()} for code, encs in data.items() if not code.startswith("_")}


def _super_hidden():
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    return data.get("_hidden", {})


def _g_units():
    """every G unit's paragraph #0 gets the kind-8 Stride row DZ-BT06/005#0 (engine gunits.c). When #0 is the "(This card
    cannot be in your main deck)" line (trial-deck layout, G-TD01..03), the Stride paragraph #1 gets STRIDE_TEXT."""
    out = {}
    for p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        if spec["stats"]["type"] == 22:
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-FC01/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


TEXT_ONLY = {"from": "D-BT05/039#1", "set": {"keyword": 0}}

GLENDIOS_PART, REVERSE_PART = 428, 273       # "Glendios" / "Я" (the Super row's 707 / 678, remapped by the importer)


def _glendios():
    """G-FC01/006 #1 (round 2): the Super row's ACT VC 1/turn frame (CB2 + a face-down Glendios from the G zone face up, heart
    "Glendios") with BT15/031 Cold Death Dragon's placement unrolled once per "Я" rear-guard (gfix round-2 groups, B):
    action 174 remembers the opponent's top card, a select on the remembered list (0x3F0000) with chooser 1 = the OPPONENT picks,
    902 + 4 put it on the RC they pick (not called: no placement events), the last step locks every card this ability put
    (242 on 0x1F0000). "For each Я rear-guard" = entry conditions kind 7 on your RGs with part Я >= k (cond_kind 0x10007, the
    Super row's own shape; exe entry wrapper 0x1402df430). Damage 5+ -> action 900 (nounlock.c: the opponent's locked cards stay
    locked in their next end phase; player-wide, so its place in the row does not matter)."""
    heart = dict(kind=5, zone="0x360006", filters=1, filter=2, filter_value=GLENDIOS_PART, count=0, count_compare=0,
                 subject=0, subject_value=0)

    def rev(k):          # step condition: k or more of your rear-guards with Я
        return dict(kind=7, zone="0x30001", filters=1, filter=2, filter_value=REVERSE_PART, count=k, count_compare=1,
                    subject=0, subject_value=0)

    def rev_e(k):        # the same as an entry condition
        return dict(cond_zone="0x30001", cond_filters=1, cond_filter=2, cond_filter_value=REVERSE_PART, cond_kind="0x10007",
                    cond_count=k)

    no_e = dict(cond_zone=0, cond_filters=0, cond_filter=0, cond_filter_value=0, cond_kind=0, cond_count=0)
    remember = dict(target="0x19000e", target_number=1, action=174, amount=0, amount2=0, duration=0)
    put_fd = dict(target="0x1b0000", target_number=0, action=902, amount=0, amount2=0, duration=0)
    s = {"steps": 5,
         # step 0: heart; costs as the Super row; remember the top card (if 1+ Я) + 900 (if damage 5+)
         "steps[0].conditions_count": 1, **at("steps[0].conditions[0]", **heart), "steps[0].costs[1].filter_value": 31476,
         "steps[0].effects_count": 2,
         **at("steps[0].effects[0]", **remember, **rev_e(1)),
         **at("steps[0].effects[1]", target=1, target_number=0, action=900, amount=0, amount2=0, duration=0,
              cond_zone="0x70001", cond_filters=0, cond_filter=0, cond_filter_value=0, cond_kind="0x10007", cond_count=5)}
    entries = {}
    for k in (1, 2, 3):                      # placements 1..3, each remembers the next top card if there is a next Я
        s.update({f"steps[{k}].conditions_count": 2, **at(f"steps[{k}].conditions[0]", **heart),
                  **at(f"steps[{k}].conditions[1]", **rev(k)), f"steps[{k}].costs_count": 0,
                  f"steps[{k}].selects_count": 1, f"steps[{k}].effects_count": 3,
                  **at(f"steps[{k}].effects[0]", **put_fd, **no_e),
                  **at(f"steps[{k}].effects[2]", **remember, **rev_e(k + 1))})
        entries[f"steps[{k}].selects[0]"] = "D-SS09/001#0:steps[1].selects[0]"
        entries[f"steps[{k}].effects[1]"] = "D-SS09/001#0:steps[1].effects[0]"
    # step 4: placement 4 (entry-gated on 4+ Я), then lock everything this ability put (always)
    s.update({"steps[4].conditions_count": 1, **at("steps[4].conditions[0]", **heart), "steps[4].costs_count": 0,
              "steps[4].selects_count": 1, "steps[4].effects_count": 3,
              **at("steps[4].selects[0]", **rev_e(4)),
              **at("steps[4].effects[0]", **put_fd, **rev_e(4)),
              **at("steps[4].effects[1]", **rev_e(4)),
              **at("steps[4].effects[2]", target="0x1f0000", target_number=0, action=242, amount=0, amount2=0, duration=0, **no_e)})
    entries["steps[4].selects[0]"] = "D-SS09/001#0:steps[1].selects[0]"
    entries["steps[4].effects[1]"] = "D-SS09/001#0:steps[1].effects[0]"
    return {"from": "super:5376#1", "entries": entries, "clear": ["steps[0].effects[2]"], "set": s,
            "_note": "round 2: Super row 5376#1 frame (ACT VC 1/turn, CB2 + Glendios face up from the G zone, heart Glendios) with "
                     "BT15/031 Cold Death's placement (174 remember top, opponent picks via select 0x3F0000 chooser 1, 902 + 4, "
                     "lock 242 on 0x1F0000 at the end) unrolled per Я rear-guard (entry conditions 0x10007 >= k, the Super row's "
                     "own gate); damage 5+ -> 900 (nounlock.c)",
            "_close": "INEXACT: the RC is chosen by Glendios's player (action 4's circle prompt; the opponent's chooser-1 select "
                      "only picks the one remembered card, as BT15/031; gfix-checker-2 probe); at most 4 placements (a 5th Я rear-guard gives none: 5 steps x 3 effects); placements past the "
                      "first rely on action 174 REPLACING the remembered list (vgsim does; exe not traced)"}


GLENDIOS = _glendios()


OWN = {
    "G-FC01/006": {1: GLENDIOS},
    # 027 Uriel #1 (gfix-checker-2): "if you put a card into your damage zone this way" = condition 1084 (gc1.c test build: cards
    # this ability put into the damage zone; action 137 records them), not 227 (= this ability's PutSoul results, never true)
    "G-FC01/027": {1: {"from": "super:5397#3", "set": {"steps[2].conditions[0].kind": 1084},
                       "_note": "Super row 5397#3 (attack hits: look 3, one to the damage zone face up (137), shuffle; then, if one was "
                                "put, a face-up damage card grade <= 2 called +2000): their 227 -> 1084 (this ability's put-into-damage)",
                       "_close": "exact (G test engine condition 1084)"}},
    # the second half "if your damage zone has a face up card with the same name as your heart card" is their condition 885
    "G-FC01/009": {1: {"from": "super:5379#1", "set": {"steps[2].conditions[2].kind": 1076, "steps[2].conditions[2].zone": 0,
                                                       "steps[2].conditions[2].count": 0, "steps[2].conditions[2].count_compare": 0},
                       "_note": "Super row 5379#1 (ACT VC 1/turn [CB1], Celestial heart: deck top to damage, a face-up damage card "
                                "to RC; then, if a face up damage card has the heart's name (gc1.c 1076, test build), that unit "
                                "+5000): heart conditions 733 -> 0x360006 (auto); their condition 885 -> 1076"}},
    "G-FC01/013": {1: {"from": "super:5383#1", "set": {"steps[0].effects[2].action": 381, "steps[0].effects[2].amount": 0,
                                                       "steps[0].effects[2].amount2": 0,
                                                       # step 1: "if the power increased is 20000 or more" = condition 124 (the first
                                                       # status this ability gave, the 381 power, >= 20000) -> critical +1 EOT
                                                       "steps": 2, "steps[1].conditions_count": 1, "steps[1].conditions[0].kind": 124,
                                                       "steps[1].conditions[0].count": 20000, "steps[1].conditions[0].count_compare": 1,
                                                       "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x210000",
                                                       "steps[1].effects[0].action": 3, "steps[1].effects[0].amount": 1,
                                                       "steps[1].effects[0].duration": 1},
                       "_note": "Super row 5383#1 (placed on VC, Ancient Dragon heart: one rear-guard of each player retired, this "
                                "unit + the original power of the retired units): their action 986 -> 381 (status Power + the "
                                "original power of the cards this ability retired, exe per_x 0x1402f8a0c); step 1: condition 124 "
                                "(that increase >= 20000) -> critical +1"}},
    "G-FC01/014": {1: {"from": "super:5384#1", "set": {"steps[0].selects[0].zone": HEART_ZONE, "steps[0].selects[0].filters": 0,
                                                       "steps[0].selects[0].filter": 0, "steps[0].selects[0].filter_value": 0},
                       "_note": "Super row 5384#1 (placed on VC: choose a heart card, a same-name card from the deck to RC; Shirayuki "
                                "heart: the end-of-turn return / bottom): their heart select (zone 0x760001 + filter 9) -> 0x360006"}},
    # "choose one of your opponent's rear-guards with power less than or equal to that unit's": as G-BT01/080 Mu-sashi, filter 903
    "G-FC01/036": {1: {"from": "super:5406#1", "clear": ["steps[0].effects[1]"],
                       "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                               "steps[1].selects[0].filter": POWER_LE_CHOSEN},
                       "_note": "Super row 5406#1 (VC, your rear-guard stands by your card's effect (event 181) [CB1], may pay: that "
                                "unit +2000, an opponent's RG with power <= it retired): their filter 9 dropped, their action 975 "
                                "dropped, their filter 27 -> 903 (gbt01.c: power <= select 0's first card)"}},
    "G-FC01/042": {1: {"from": "super:5412#1", "clear": ["steps[0].effects[1]"],
                       "_note": "Super row 5412#1 (placed on VC, Chronojet heart: the opponent puts all their rear-guards on the deck "
                                "bottom): heart 733 -> 0x360006 (auto); their action 987 (they call that many deck-top cards) dropped",
                       "_close": "INEXACT: the opponent does not call the deck-top cards back - no number counts 'cards this ability put into the deck' (result type 0x24 is only tested, condition 134), and an opponent-side call (action 4, chooser 257) is unverified (checked 2026-11-14)"}},
    # "choose up to two cards from your drop zone, and call them to separate RCs": their select mode 2 + target 0x1B0001 -> our
    # plain choose (mode 1) + call on select 0 (the call act asks for the circles)
    "G-FC01/043": {1: {"from": "super:5413#1", "set": {"steps[0].effects[0].target": "0x1b0000"},
                       "_note": "Super row 5413#1 (ACT VC 1/turn [CB1]: up to two drop cards to separate RCs; select mode 2 chooses "
                                "card + circle): call target 0x1B0001 -> 0x1B0000"}},
    # "call it to RC, shuffle, and that unit gets +3000": check_refs wants the power right after the call (0x1F0000 = called units)
    "G-FC01/010": {1: {"from": "super:5380#1", "set": {**at("steps[0].effects[1]", action=1, target="0x1f0000", amount=3000, duration=1),
                                                       **at("steps[0].effects[2]", action=12, target=1, amount=0, duration=0)},
                       "_note": "Super row 5380#1 (ACT VC 1/turn [retire a Revenger RG], Revenger heart: a grade 1 or less Revenger "
                                "from the deck to RC, it +3000; then this unit +3000): call, power (0x1F0000), shuffle in that order"}},
    "G-FC01/049": {2: {**TEXT_ONLY, "_note": "text only: 'from all clans and nations' (deck legality), as G-BT01/043 Atmos #2",
                       "_close": "text"}},
}

def _with_remaps(own):
    """OWN entries starting from a flagged Super row get the importer's remaps (name parts, card ids) under their own sets"""
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    flagged = {**data.get("_flagged", {})}
    for encs in data.values():
        if isinstance(encs, dict):
            for e in encs.values():
                if isinstance(e, dict) and str(e.get("from", "")).startswith("super:"):
                    flagged.setdefault(e["from"][6:], e.get("set", {}))
    out = {}
    for code, encs in own.items():
        out[code] = {}
        for i, e in encs.items():
            key = str(e.get("from", ""))[6:] if str(e.get("from", "")).startswith("super:") else None
            if key in flagged:
                s = {**flagged[key], **e.get("set", {})}
                clear = list(e.get("clear", [])) + list(s.pop("__clear__", []))   # the importer's DELETE rule
                out[code][i] = {**e, "set": s, **({"clear": clear} if clear else {})}
            else:
                out[code][i] = e
    return out


HAND = {}
for src in (_super(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
_sys_g = __import__("sys"); _sys_g.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from g_grants import apply_grants  # noqa: E402   end-of-turn parts given to the called units (2026-11-18)
apply_grants(HAND, HIDDEN)
for _c in ("G-FC01/012", "G-FC01/014"):   # "and if you do not, ..." = their heart check with compare 5: kind 6 (has none)
    HAND[_c][1]["set"] = {**HAND[_c][1].get("set", {}), "steps[3].conditions[0].kind": 6,
                          "steps[3].conditions[0].count_compare": 0}
# 012 #1 Rikudo (gfix-checker-3 / vgsim.glint L1): a G unit scheduling its end-of-turn rows on "this card" (0x23) loses them
# when it returns to the G zone (game 2026-11-18, G-BT02/033); held on "this unit" (0x21) as retail G-unit rows (DZ-BT12/001,
# D-SS09/018) instead. Not a grant: the rows act on the cards this ability bound (0x4B), which a grant could not remember
HAND["G-FC01/012"][1]["set"].update({"steps[2].effects[0].target": "0x210000", "steps[3].effects[0].target": "0x210000"})
HAND["G-FC01/012"][1]["_close"] = ("INEXACT (inferred): the end-of-turn rows are held on 'this unit' (0x21), the shape retail G "
                                   "units use; the 0x23 shape was lost in game (G-BT02/033)")
# 021 #1 Nectaria (gfix-engine-5 2026-11-22: chosen lists purge moved cards before every select, so the Super's two-step
# "return it, then search its name" found nothing in game). ONE step like D-LBT01/045 / the author's EB10 0.1.3 Duo rows:
# step 0 (heart with Duo): select 0 = the rear-guard, select 1 = up to one deck card with its name (0x1F, picked before it
# moves), list 0 back to hand (28), list 1 revealed to the hand (11), shuffle; step 1 (no Duo heart, kind 6): only the
# return; step 2 = the PR<3ISM heart call +5000 as before
HAND["G-FC01/021"][1] = _with_remaps({"x": {1: {
    "from": "super:5391#1",
    "steps": {"0": "super:5391#1:1", "1": "super:5391#1:0", "2": "super:5391#1:2"},
    "set": {"steps": 3,
            "steps[0].conditions_count": 1, "steps[0].conditions[0].zone": "0x360006", "steps[0].conditions[0].filters": 1,
            "steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": 407, "steps[0].conditions[0].kind": 5,
            "steps[0].selects_count": 2,
            "steps[0].selects[0].zone": "0x30001", "steps[0].selects[0].number": "0x10001", "steps[0].selects[0].chooser": 0,
            "steps[0].selects[1].zone": "0x5001f", "steps[0].selects[1].number": "0x10001", "steps[0].selects[1].chooser": 256,
            "steps[0].effects_count": 3,
            "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 28,
            "steps[0].effects[1].target": "0x1c0000", "steps[0].effects[1].action": 11,
            "steps[0].effects[2].target": 1, "steps[0].effects[2].action": 12,
            "steps[1].conditions_count": 1, "steps[1].conditions[0].zone": "0x360006", "steps[1].conditions[0].filters": 1,
            "steps[1].conditions[0].filter": 2, "steps[1].conditions[0].filter_value": 407, "steps[1].conditions[0].kind": 6,
            "steps[1].conditions[0].count_compare": 0},
    "_note": "Super row 5391#1 re-shaped: step 0 (Duo heart) = return + same-name search in ONE step (select 0 / select 1, "
             "D-LBT01/045), step 1 (no Duo heart, kind 6) = return only, step 2 = PR<3ISM heart: a hand card called +5000",
    "_close": "INEXACT (order): text = return, PR<3ISM hand call, Duo search; here the search runs with the return (it must share their step: the purge) and the PR<3ISM call comes after, so it may call the searched card (gfix-checker-4 2026-11-22)"}}})["x"][1]
STATS = {}
# ---- 2026-11-22 gfix-engine-6: 005 Turbo #1 "for each of your heart cards, choose up to three" (Stride onto a Legion = 2 hearts,
# gunits.c keeps the mate a heart). Status 128's RC count is the MAX of its values (exe sub_1401126a0 at the attack request
# 0x140129fae; vgsim Engine._do_attack takes the max too). Step 0 stays 254 amount 2 (1 heart: VC + 2); step 1 (no cost) =
# the same Big Bang heart condition AND 2+ cards in 0x360006 (kind 7 count >= 2) -> 254 amount 5 (VC + all 5 RCs).
HAND["G-FC01/005"][1] = {**HAND["G-FC01/005"][1], "set": {**HAND["G-FC01/005"][1].get("set", {}),
    "steps": 2,
    "steps[1].conditions_count": 2, "steps[1].costs_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
    "steps[1].conditions[0].zone": "0x360006", "steps[1].conditions[0].filters": 1, "steps[1].conditions[0].filter": 2,
    "steps[1].conditions[0].filter_value": 287, "steps[1].conditions[0].kind": 5,
    "steps[1].conditions[1].zone": "0x360006", "steps[1].conditions[1].filters": 0, "steps[1].conditions[1].filter": 0,
    "steps[1].conditions[1].filter_value": 0, "steps[1].conditions[1].kind": 7, "steps[1].conditions[1].count": 2,
    "steps[1].conditions[1].count_compare": 1,
    "steps[1].effects[0].target": "0x210000", "steps[1].effects[0].action": 254, "steps[1].effects[0].amount": 5,
    "steps[1].effects[0].duration": 1},
    "_note": "Super row 5375#1 + step 1: with 2+ heart cards status 128 amount 5 (the exe reads the max status 128 value)",
    "_close": "exact for 1 or 2 hearts (3+ hearts cannot happen: the max is VC + 5 RCs); shortcut kept: status 128 always includes the VC"}
# card-fixer 2026-12-02 (vgsim text-number guard): G-FC01/050 Peaker #0 (Super row) gave +2000 until end of turn when an attacker
# with power <= 11000 attacked. Text (EN + JP): choose one of your vanguards; if its power is 10000 or less, +1000 until end of battle.
HAND["G-FC01/050"][0] = {**HAND["G-FC01/050"][0], "set": {
    "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
    "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 27, "steps[0].selects[0].filter_value": 10000,
    "steps[0].effects[0].amount": 1000, "steps[0].effects[0].duration": 2},
    "_close": "exact (power filter 27 <= 10000 on the chosen vanguard, +1000 until end of battle)"}
