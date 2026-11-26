"""Hand encodings for G-CB04 Generation Stride (Mar 2015) in mod vintage_g_cb04 (built for vgsim testing, not installed).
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
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}")):   # G guardians: no Stride (G-BT07)
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CB04/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

OPP_RG_TO_DECK = {"triggers[0].event": 911, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 0,
                  "triggers[0].filter": 0, "triggers[0].filter_value": 0, "triggers[0].filter2": 0,
                  "triggers[0].filter2_value": 0}   # gbt01.c 911 (installed): an opponent's rear-guard put into the deck by your card
_tl = {"G-CB04/006": time_leap("14616#1", 2),                       # placed on RC, GB1, grade 4 Chronojet VG: a grade 2 RG, may
       "G-CB04/028": time_leap("14638#0", 1),                       # end of your VG's battle, no trigger this turn: another RG
       "G-CB04/029": time_leap("14639#0", 1),                       # an opponent's RG into the deck by your card: one of your RGs
       "G-CB04/040": time_leap("14650#1", 2, pick="0x210000")}      # the same event: you may time leap THIS unit
for _k, (_m, _d) in _tl.items():
    _m["_close"] = "exact (time_leap.py, test engine 914 / 905)"
_tl["G-CB04/028"][0]["set"].update(at("steps[0].conditions[0]", kind=332, zone=0, filters=0, filter=0, filter_value=0,
                                      count=0, count_compare=0))     # their 370 = retail 332 (DZ-BT07/126#0)
_tl["G-CB04/029"][0]["set"].update(OPP_RG_TO_DECK)
_tl["G-CB04/040"][0]["set"].update({**OPP_RG_TO_DECK, "steps[0].selects[0].chooser": 256})   # "you may" = up to this unit
def _slow_divider():
    """G-CB04/016 Slow Divider Dragon (round 2, existing pieces instead of E-G).
    #1 (Legion: CB1 + hand card to soul, look 5, up to one to hand + shuffle, then an opponent RG with the SAME grade as that card
       to the deck bottom): steps 2-4 = one per grade 3 / 2 / 1, gated by condition kind 39 on the chosen list 0x1B0000 (a card
       whose grade == g, exe 0x1402eeaf0) and selecting an opponent RG of grade g (0x30011, grade compare 5), action 41. Once a
       step's select runs it rewrites list 0, so a later grade test fails (the grades differ) = only one step acts.
    #2 (placed on VC: top two to the drop; same grade -> up to one of them to hand): 174 remembers the top two, 20 puts them
       into the drop; steps 1-4 = one per grade 0..3: kind 7 on the remembered cards (0x3F0000) with grade == g >= 2 -> select
       up to one of them (0x3F0000), 28 to hand."""
    one = {"from": "super:14626#1",
           "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                   "steps[2].conditions_count": 0, "steps[2].selects_count": 1,
                   **at("steps[2].selects[0]", zone="0x301a1", filters=0, filter=0, filter_value=0, grade=0, grade_compare=5,
                        number="0x10001", chooser=0),
                   "steps[2].effects_count": 1,
                   **at("steps[2].effects[0]", target="0x1b0000", action=41, amount=0, amount2=0, duration=0)},
           "_note": "Super row 14626#1 on event 483 (this unit Legions, legion.c); step 2: an opponent's RG with the same grade as "
                    "the card put into hand = gfix-engine-2's zone low 0x1A1 (gc1.c round 2: the opponent's, grade == the last "
                    "card this ability chose, compare 5), to the deck bottom (41)",
           "_close": "exact (G test engine zone low 0x1A1)"}
    two = {"from": "super:14626#2",
           "set": {"steps": 2, "steps[0].effects_count": 2,
                   **at("steps[0].effects[0]", target="0x190001", target_number=2, action=174, amount=0, amount2=0, duration=0),
                   **at("steps[0].effects[1]", target="0x190001", target_number=2, action=20, amount=0, amount2=0, duration=0),
                   "steps[1].conditions_count": 1,
                   **at("steps[1].conditions[0]", kind=1087, zone=0, filters=0, filter=0, filter_value=0, count=0,
                        count_compare=0, grade=0, grade_compare=0),
                   **at("steps[1].conditions[1]", kind=0, zone=0, filters=0, filter=0, filter_value=0, count=0,
                        count_compare=0),
                   "steps[1].selects_count": 1,
                   **at("steps[1].selects[0]", zone="0x3f0000", filters=0, filter=0, filter_value=0, grade=0,
                        grade_compare=0, number="0x10001", chooser=256),
                   "steps[1].effects_count": 1,
                   **at("steps[1].effects[0]", target="0x1b0000", action=28, amount=0, amount2=0, duration=0)},
           "_note": "Super row 14626#2 (placed on VC): 174 remembers the top two, the Super's own 20 mills the same two "
                    "(0x190001, 2); gfix-engine-2's condition 1087 (2+ cards this ability put into the drop, all one grade) "
                    "-> select up to one of the remembered cards (0x3F0000) -> 28 to hand",
           "_close": "exact if a select on the remembered list (0x3F0000) still finds the two cards after they moved to the "
                     "drop (Cold Death selects them in the deck) = probe; condition 1087 = G test engine"}
    return {1: one, 2: two}


OWN = {
    "G-CB04/016": _slow_divider(),
    # 024 Chanomai #1 (round 2): the Super row is native but for their 905 (ours = DELETE, dropped) and condition 133: reveal
    # five (8) -> call them to GC (136 on 0x1E0000, the G-BT08/025 Estelle / 030 Elsie shape); choose two guardians (0x5F0000,
    # filter 3 = not named Chanomai so this unit is not picked), bind face up (49); "if you do" = kind 7 on the chosen list
    # 0x1B0000 >= 2 (as Elsie's count) -> CC1 + this unit shield +5000 until end of that battle
    "G-CB04/024": {1: {"from": "super:14634#1",
                       "set": {"steps[1].effects_count": 1,
                               **at("steps[1].effects[1]", target=0, action=0, amount=0, amount2=0, duration=0),
                               **at("steps[2].selects[0]", filters=1, filter=3, filter_value=23474),
                               **at("steps[3].conditions[0]", kind=7, zone="0x1b0000", count=2, count_compare=1, filters=0,
                                    filter=0, filter_value=0)},
                       "_note": "Super row 14634#1 (placed on GC from hand, Gear Colossus VG, CB1, you may): reveal 5 + 136 to GC; "
                                "choose two guardians other than a Chanomai, bind face up (49); 2 bound -> CC1 + shield +5000 EOB; "
                                "their 905 (ours = DELETE) dropped, their condition 133 -> kind 7 on the chosen list >= 2",
                       "_close": "INEXACT: the two may be any of your guardians (not only the ones this effect called; another "
                                 "Chanomai is excluded too); reveal 5 + 136 to GC = probe (vgsim 136 inferred)"}},
    "G-CB04/028": {0: _tl["G-CB04/028"][0]},
    "G-CB04/029": {0: _tl["G-CB04/029"][0]}, "G-CB04/040": {1: _tl["G-CB04/040"][0],
                   # 040 #0 Progress Second (round 2, gfix-engine-3 19:00): CONT on RC "cannot be put into your deck by your cards with
                   # Chronoscommand" = action 961 on this card (0x230000), replace 15 / replace_value 469 (Chronoscommand, as 025) -> status
                   # 594 (gc1.c effect_put_deck: your cards with that part leave it out of every deck-put). Frame = 025's CONT on RC
                   0: {"from": "super:14635#0", "clear": ["steps[0].effects[1]"],
                       "set": {"keyword": 0, "steps[0].conditions_count": 0, "steps[0].effects_count": 1,
                               **at("steps[0].effects[0]", target="0x230000", action=961, amount=0, amount2=0, duration=0,
                                    replace=15, replace_value=469)},
                       "_note": "CONT RC: action 961 on this card, pair (15, part 469 Chronoscommand) -> status 594: not put into "
                                "your deck by your Chronoscommand cards' effects (gc1.c, G test engine)",
                       "_close": "exact (G test engine action 961 / status 594); a granted / delayed row counts its holder as the "
                                 "source (gfix-engine-3 shortcut)"}},
    # 025 Ishme: their 924 "can attack from the back row" = retail action 21 (any back RC, D-BT04/013#1; gfix-engine E7 answer)
    "G-CB04/025": {0: {"from": "super:14635#0", "set": {"steps[0].effects[1].action": 21, "steps[0].effects[1].amount2": 0},
                       "_note": "Super row 14635#0: GB1, Chronoscommand VG, opponent has <= 1 RG -> +5000 + back-row attack (retail 21, any back RC, D-BT04/013#1)",
                       "_close": "exact"}},
    # 009 #1 Nanni (bind zone): "the battle your GRADE 4 vanguard with Chronofang attacked": event 129 ignores a trigger grade
    # (memory engine-triggers) -> filter 18 (grade >= 4; nothing is above 4) as the 2nd filter pair beside the part
    "G-CB04/009": {1: {"from": "super:14619#1", "set": {"triggers[0].event": 129, "triggers[0].grade": 0, "triggers[0].filters": 2,
                                                        "triggers[0].filter2": 18, "triggers[0].filter2_value": 4},
                       "_note": "Super row 14619#1 on event 129 + part Chronofang + filter 18 grade >= 4: SB1, call this card "
                                "from the bind zone", "_close": "exact"}},
    # 006 #0 Delayed Blazer (checker): "your other unit placed on RC from your deck due to time leap": event 120 fires for every
    # RC placement and 1074 tests THIS card -> event 256 (your other unit placed on RC from your deck), Chronojet VG only
    "G-CB04/006": {1: _tl["G-CB04/006"][0],      # Time Leap (one dict entry: a 2nd "G-CB04/006" key dropped #1 in 0.1.1)
                   0: {"from": "super:14616#0",
                       "set": {"triggers[0].event": 256, "triggers[0].filters": 1, "triggers[0].filter": 915,
                               "triggers[0].filter_value": 0, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
                               **at("steps[0].conditions[1]", kind=0, zone=0, count=0, count_compare=0)},
                       "_note": "Super row 14616#0 on event 256 (your other unit placed on RC from your deck) + trigger filter "
                                "915 value 0 (placed by the time-leap row now resolving, from the deck) + Chronojet VG: +2000 EOT",
                       "_close": "exact (test engine filter 915, item 15)"}},
    # "placed on RC (from your deck) due to time leap": their 1074 tests THIS card's previous position = RC, never true for a
    # deck call -> events 210 (this unit, from deck) / 120 (another of your units, any source) + item 15's trigger filter 915
    # (c2-engine-2 2026-11-19, tleap.c: the placing ability is the one that ran 914 this turn; value 0 = from the deck, 1 = any:
    # 023's time leap includes the end-of-turn call-back from the bind zone, held by the same time-leap card)
    **{c: {i: {"from": f"super:{k}",
               "set": {"triggers[0].event": ev, "triggers[0].filters": 1, "triggers[0].filter": 915, "triggers[0].filter_value": fv,
                       "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
                       **at(f"steps[0].conditions[{n}]", kind=0, zone=0, count=0, count_compare=0)},
               "_note": f"Super row {k} on event {ev} + trigger filter 915 value {fv} (placed by a time leap"
                        f"{', from the deck' if fv == 0 else ''}), their 1074 dropped",
               "_close": "exact (test engine filter 915, item 15; shortcut: the time-leap card's other abilities that turn count too)"}}
       for c, i, k, n, ev, fv in (("G-CB04/011", 0, "14621#0", 1, 210, 0), ("G-CB04/012", 2, "14622#2", 1, 210, 0),
                                  ("G-CB04/023", 0, "14633#0", 0, 120, 1))},
    # 005 #0: "during the battle that your opponent's VANGUARD attacked": their 0x2000002 on zone 0x2c000e -> condition 254
    # (the selector's card is a vanguard) on the opponent's attacker 0x20000e, as G-BT07/002 (checker: retail uses 0x20000e)
    "G-CB04/005": {0: {"from": "super:14615#0",
                       "set": {**at("steps[0].conditions[1]", kind=254, zone="0x20000e", filters=0, filter=0, filter_value=0)},
                       "_note": "Super row 14615#0: VC 1/turn GB2, your unit put on GC (428) while the opponent's vanguard "
                                "attacks (254 on 0x20000e) -> SB1 + bind a grade <= 2 guardian, +15000 EOB",
                       "_close": "exact"}},
    # 035 #0 Emen Bara (B12, c2-engine-2 2026-11-19, G test engine gc1.c): opponent-side "time leap -1" = their RG to the deck
    # (41), then step 3 = retail D-PR/676 #0 step 1 on zone low 0xEE (the opponent's cards, grade == last chosen - 1, owner
    # based: chooser 257 = the opponent chooses up to one from their deck), call, shuffle the opponent's deck (12 target 14);
    # condition 28 (this ability put a card into the deck) = "if you do" (else the grade would come from this card, chosen in step 1)
    "G-CB04/035": {0: {"from": "super:14645#0", "steps": {"3": "D-PR/676#0:1"},
                       "set": {"steps": 4, "steps[2].effects[0].action": 41, "steps[2].effects[0].amount": 0,
                               "steps[2].effects[0].amount2": 0,
                               "steps[3].conditions_count": 1, **at("steps[3].conditions[0]", kind=28),
                               "steps[3].selects[0].zone": "0x500ee", "steps[3].selects[0].chooser": 257,
                               "steps[3].effects_count": 2,
                               **at("steps[3].effects[1]", action=12, target=14, amount=0, duration=0)},
                       "_note": "Super row 14645#0 (bind zone ACT, GB1, CB1, Chronofang VG: call this card; may choose an "
                                "opponent's RG -> their deck (41)) + step 3 = D-PR/676 #0 step 1 on 0x500EE: the opponent calls "
                                "up to one grade -1 card, shuffles their deck (12 target 14)",
                       "_close": "exact (test engine 0xEE; deck high 5 with the owner switch INFERRED, check in vgsim)"}},
    # 036 Agar: their "with the [Legion] ability" (filter 9 0x27008000) = gc1.c filter 909 (test engine, G-CB02/019)
    "G-CB04/036": {0: {"from": "super:14646#0", "set": {"steps[1].selects[0].filter": 909, "steps[1].selects[0].filter_value": 0},
                       "_note": "Super row 14646#0: SB1, reveal four, a card with Legion (filter 909) to hand, the rest to drop",
                       "_close": "exact (test engine filter 909)"}},
}
TL_HIDDEN = {k: [d] for k, (m, d) in _tl.items()}


def _auto_legion():
    """every printed Legion ACT ({ACT}{{VC}}:{i:5N} "Mate" ...): legion_act with the mate found by name (a vintage card of the
    game / installed mods, else a G-era spec); the Super rows use their own actions 460 / 821 and condition 392"""
    import pickle
    import re as _re
    here = Path(__file__).resolve().parent
    by_name = {}
    for p in sorted(here.parents[1].glob("g_*/cards/*/*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        by_name.setdefault(s["name"], s["id"])
    import sys as _sys
    if str(here.parents[2] / "tools") not in _sys.path:          # the pickle holds vgsim classes
        _sys.path.insert(0, str(here.parents[2] / "tools"))
    db = pickle.load(open(here.parents[2] / "tools" / "vgsim" / "cache" / "carddb.pkl", "rb"))
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.reg == 2:
            by_name.setdefault(c.name, c.id)
    out = {}
    for p in (here.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        for i, a in enumerate(spec["abilities"]):
            m = _re.match(r'\{ACT\}\{\{VC\}\}:\{i:5\d\} ((?:"[^"]+"(?: or )?)+)', a.get("text", ""))
            names = _re.findall(r'"([^"]+)"', m.group(1)) if m else []
            if names and all(n in by_name for n in names) and len(names) <= 2:        # one mate, or "A" or "B"
                out.setdefault(spec["code"], {})[i] = legion_act([by_name[n] for n in names], names)
    return out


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
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _c, _rows in TL_HIDDEN.items():
    HIDDEN[_c] = HIDDEN.get(_c, []) + _rows

# ---- 2026-11-21 gfix-sets-b: the grants the importer cleared, restored with their hidden rows (gfix_engine_groups B2) ----
for _c, _note in (("G-CB04/010", "grant of row 1 until end of that battle restored"),
                  ("G-CB04/021", "grant of row 1 (Time Leap) until end of turn restored")):
    _e = dict(HAND[_c][0])
    _e.pop("clear", None)
    HAND[_c][0] = {**_e, "_note": _e["_note"] + "; " + _note, "_close": "exact"}
# 010 #1 (Super 14620#1, granted RC AUTO on hit): up to two deck cards revealed, one bound face up, the rest to the drop,
# shuffle; the bound card (0x4B0001 = cards this ability bound) is a Zodiac Time Beast (race 34) -> Counter Charge in its own
# step, retail shape (0x70003 + action 6, DZ-BT04/041#1:1)
HIDDEN["G-CB04/010"] = [{"from": "super:14620#1", "steps": {"2": "DZ-BT04/041#1:1"},
                         "set": {"steps": 3, "steps[2].conditions_count": 1,
                                 **at("steps[2].conditions[0]", kind=5, zone="0x4b0001", filters=1, filter=7, filter_value=34,
                                      filter2=0, filter2_value=0, count=0, count_compare=0)},
                         "_note": "Super row 14620#1 (granted): deck up to two revealed, one bound, rest to drop, shuffle; bound "
                                  "card a Zodiac Time Beast (kind 5 on 0x4B0001, race 34) -> CC1 (DZ-BT04/041 step)",
                         "_close": "exact"}]
# 021 #1 (Super 14631#1, granted VC/RC AUTO on hit vs a VG): choose one of your other RGs, you may time leap it =
# time_leap.py grant shape (G-BT05/041 Kug-Bau, G-TD06/002): #2 = the called unit's own end-of-turn row
_cz_main, _cz_delayed = time_leap("14631#1", 2, grant=True)
_cz_main["_close"] = "exact (time_leap.py grant, test engine 914 / 905)"
HIDDEN["G-CB04/021"] = [_cz_main, _cz_delayed]
# 041 Voltaro: their event 128 (this card is bound) + 802 "from RC" (importer -> gc1.c 1074), Gear Colossus VG, bind 4+;
# [this card into soul]: CC1 = retail action 6 on the 0x70003 choice (their 128); bind 6+: a bind card to hand, then a hand
# card bound face up (their 0x29000002 hand check dropped: the select itself needs a card)
HAND["G-CB04/041"] = {0: _with_remaps({"x": {0: {
    "from": "super:14651#0",
    "set": {"steps[1].effects[0].action": 6, "steps[3].conditions_count": 0},
    "_note": "Super row 14651#0 (bound from RC: 128 + 1074; Gear Colossus VG, bind >= 4; soul this): CC1 (action 6), bind >= 6 "
             "-> a bind card to hand, then a hand card bound",
    "_close": "exact (condition 1074, G test engine)"}}})["x"][0]}
# 003 #1 Gear Groovy (gfix-engine 2026-11-21, G test engine gc1.c action 960; the user's "build it after everything" piece,
# wired as the coordinator's task asks): ACT VC 1/turn GB2 [a face-down Gear Groovy face up]; heart Chronojet (step 1, kind 5
# on 0x360006); up to two face-up <<Gear Dragon>> in your G zone (race 12); 960 notes each one's FIRST AUTO, then two 88
# grants (this unit, until end of turn) of the placeholder row #3 give those AUTOs instead
_GG_ROW = 3
_gg = _with_remaps({"x": {1: {"from": "super:14613#1",
    "set": {"steps[1].selects[0].chooser": 256, "steps[1].effects_count": 3,
            **at("steps[1].effects[0]", action=960, target="0x1b0000", amount=0, amount2=0, duration=0),
            **at("steps[1].effects[1]", index=1, action=88, target="0x210000", amount=_GG_ROW, amount2=0, duration=1),
            **at("steps[1].effects[2]", index=2, action=88, target="0x210000", amount=_GG_ROW, amount2=0, duration=1)},
    "_note": "Super row 14613#1 (their 931) -> test engine 960 + two grants of row 3: this unit gets the first AUTO of up to "
             "two chosen face-up Gear Dragons until end of turn",
    "_close": "INEXACT: the FIRST AUTO of each chosen card is given (no choice of which AUTO; 960 shortcut, G test engine)"}}})["x"][1]
_gg_hidden = {"from": "D-BT05/039#1", "set": {"kind": 0, "keyword": 0},
              "_note": "Gear Groovy placeholder row: HIDDEN kind 0, no trigger (gfix-engine ANS 2026-11-21); 960's two 88 "
                       "grants give the noted AUTOs instead, a grant with nothing noted gives this inert row",
              "_close": "exact (placeholder)"}
for _c in ("G-CB04/003", "G-CB04/S02"):
    HAND.setdefault(_c, {})[1] = _gg
    HIDDEN[_c] = [_gg_hidden] + [r for r in HIDDEN.get(_c, []) if r is not _gg_hidden]
# 002 #2 + S01 Chronotiger Rebellion (gfix-engine ANS 2026-11-21: the 922 split is OK, INEXACT): their 922 runs row 3 (the
# cost: SB1 + a face-down Chronotiger face up + bind a rear-guard; then bind a hand card) and row 4 (crit +1 / drive +1 until
# end of that battle). Step 0 = row 3's three costs under row 2's header + conditions, step 1 = the 4th cost (bind a hand
# card), step 2 = row 4's effects
_ct = _with_remaps({"x": {2: {"from": "super:14612#2", "steps": {"0": "super:14612#3:0", "1": "super:14612#3:1",
                                                                "2": "super:14612#4:0"},
    "set": {"steps": 3, "steps[0].conditions_count": 2,
            **at("steps[0].conditions[0]", kind=0, zone=0, filters=0, filter=0, filter_value=0, count=0, count_compare=0),
            **at("steps[0].conditions[1]", kind=5, zone="0x360006", filters=1, filter=2, filter_value=487, count=0,
                 count_compare=0),
            "steps[0].costs[1].filter_value": 23452},
    "_note": "Super row 14612#2 (VC attacks, GB2, heart Chronofang) with their 922 split: costs SB1 + Chronotiger face up + "
             "bind a rear-guard (step 0), bind a hand card (step 1), crit +1 / drive +1 until end of that battle (step 2)",
    "_close": "INEXACT: the hand-card bind is a later-step cost (not checked before you pay the rest; unpaid it is skipped, "
              "the bonus still comes) (gfix-engine: split OK)"}}})["x"][2]
for _c in ("G-CB04/002", "G-CB04/S01"):
    HAND.setdefault(_c, {})[2] = _ct
STATS = {}

# ---- 2026-11-25 g-engine (C2 cleanup, notes/sets/c2_inexact_by_piece_20261125.md) ------------------------------------------
# 024 Chanomai #1: the two are chosen among the units THIS ability called (zone high 0x1F = call results; action 136 writes call
# result type 3 as FightActCall), so the "not a Chanomai" stand-in filter goes
HAND["G-CB04/024"][1]["set"].update({
    "steps[2].selects[0].zone": "0x1f0000", "steps[2].selects[0].filters": 0, "steps[2].selects[0].filter": 0,
    "steps[2].selects[0].filter_value": 0})
HAND["G-CB04/024"][1].update({
    "_note": HAND["G-CB04/024"][1]["_note"] + "; 2026-11-25: select from 0x1F (units this ability called)",
    "_close": "INEXACT: reveal 5 + 136 to GC = probe (vgsim 136 inferred); the two come from the units this effect called"})
# g-engine P2 (2026-11-25): 002 / S01 Chronotiger #2: the step-1 cost (bind a hand card) is checked in step 0 (free condition
# slot 0: your hand holds 1+ card), so the ability starts only when every part of the cost can be paid
_ct["set"].update(at("steps[0].conditions[0]", kind=7, zone="0x40001", filters=0, filter=0, filter_value=0, count=1, count_compare=1))
_ct["_close"] = ("exact (4-part cost over two steps, the step-1 hand bind checked by a step-0 condition; g-engine P2)")
