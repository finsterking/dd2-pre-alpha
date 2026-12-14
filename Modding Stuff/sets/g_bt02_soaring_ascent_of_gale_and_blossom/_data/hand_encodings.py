"""Hand encodings for G-BT02 Generation Stride (Mar 2015) in mod vintage_g_bt02 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT02/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


VERMILLION, MILOS, XANG, GURU_WOLF = 16005, 31330, 31327, 31335    # BT06/006 (retail vintage), G-BT02/030, 027, 035
ALTMILE, CHRONOJET, ERADICATOR = 416, 53, 194                      # name parts (vintage_g_bt01, retail, loader)


def old_trigger(key, part, what):
    """011 / 016 old printed text (scans): RC, your vanguard attacks [this into soul], a grade 3+ <part> vanguard: draw,
    a vanguard +5000 EOB = the Super row's first AUTO with our part (the errata's damage-check draw row is not used)"""
    return {"from": f"super:{key}", "set": {"triggers[0].event": 25, "triggers[0].grade": 0, "triggers[0].filters": 2, "triggers[0].filter": PART_AND,
                                            "triggers[0].filter_value": part, "triggers[0].filter2": 18, "triggers[0].filter2_value": 3},
            "_note": f"Super row {key} (the printed RC AUTO, {what}): their event 25 high half 1 (grade 3+; the exe ignores the high "
                     f"half of event 25) -> trigger filters name part {part} AND filter 18 grade >= 3, as retail DZ-BT01/043"}


def legion_cond(key, kind, what, steps=(0,)):
    """a Super row whose 'Legion' condition is their 393: 1006 (this unit is Legion) or 1013 (your vanguard is Legion)"""
    return {"from": f"super:{key}", "set": {f"steps[{s}].conditions[0].kind": kind for s in steps},
            "_note": f"Super row {key} ({what}): their condition 393 -> {kind}"}


def opp_rg_to_deck(key, what, extra=None):
    """'when your opponent's rear-guard is put into his or her deck due to an effect from one of your cards': the Super rows'
    event 499 + filter 9 0x78000311 -> our event 911 (engine 10.6.152 gbt01.c), as G-BT01/099 Gear Wolf"""
    enc = {"from": f"super:{key}", "set": {"triggers[0].event": EV_OPP_RG_TO_DECK, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                           "triggers[0].filter_value": 0, **(extra or {})},
           "_note": f"Super row {key} ({what}) on event 911 (gbt01.c: opponent's RG put into the deck by your other card)",
           "_close": "shortcut (gbt01.c): deck bottom only and not by this card itself; every G-BT02 deck-put is to the bottom"}
    return enc


TEXT_ONLY = {"from": "D-BT05/039#1", "set": {"keyword": 0}}


OWN = {
    "G-BT02/011": {0: old_trigger("4867#0", ALTMILE, "Altmile")},
    "G-BT02/016": {0: old_trigger("4872#0", CHRONOJET, "Chronojet")},
    "G-BT02/012": {0: legion_act([VERMILLION], ["Dragonic Kaiser Vermillion"]),
                   1: {**TEXT_ONLY, "_note": "text only: 'one of your Legion Mate's ACT loses its cost until it is next played' (Super "
                                             "row 4868#1 uses their filter 9 + action 391 on target 0x8A0000: no meaning in our engine)",
                       "_close": "INEXACT: text only - a Legion mate's ACT is never playable here (legion.c attaches the mate with no live "
                                 "abilities; vgsim offers no mate ACT), so there is no ACT to lose its cost (checked 2026-11-14)"}},
    "G-BT02/017": {0: legion_act([MILOS], ["Blue Storm Marine General, Milos"]),
                   1: legion_cond("4873#1", C_THIS_LEGION, "end of the battle it attacked, Legion, 4th battle [discard a "
                                                           "same-name card]: rear-guards exchange positions, stand")},
    "G-BT02/026": {0: legion_act([XANG], ["Steam Knight, Xang"]),
                   1: opp_rg_to_deck("4882#1", "VC, if Legion: until end of turn the 'opponent cannot call grade 1+ to GC' attack row",
                                     {"steps[0].conditions[0].kind": C_THIS_LEGION}),
                   2: {"from": "super:4882#2", "set": {"steps[0].conditions[1].kind": C_THIS_LEGION},
                       "_note": "Super row 4882#2 (attacks a vanguard, another unit in the middle column OR this unit is Legion (the "
                                "mate stands in that column): +3000 EOB): their condition 393 -> 1006"}},
    "G-BT02/027": {0: legion_cond("4883#0", C_VG_LEGION, "RC hit [CB1], vanguard Legion: opponent's grade 2 or less RG to the deck bottom")},
    "G-BT02/030": {0: legion_cond("4886#0", C_VG_LEGION, "RC 1/turn end of the battle it attacked a vanguard, "
                                                         "vanguard Legion: STAND, power -5000 EOT")},
    "G-BT02/034": {0: legion_act([GURU_WOLF], ["Capable Assistant, Guru Wolf"]),
                   1: legion_cond("4890#1", C_THIS_LEGION, "ACT VC [discard a same-name card], Legion: two RGs get the end-phase "
                                                           "re-call row")},
    # "this unit cannot be retired by your card effects" -> BT01/023#0's CONT (one effect on this unit) with gc1.c action 917:
    # the exe ignores it, the test engine's retire_allowed detour refuses the owner's retire (2026-11-14)
    "G-BT02/051": {0: {"from": "BT01/023#0", "set": {"circle_count": 1, "circle": 2, "steps[0].effects[0].action": 917},
                       "_note": "CONT RC: gc1.c action 917 (this unit cannot be retired by your card effects)"}},
    "G-BT02/054": {0: {"from": "super:5096#0", "set": {"triggers[0].event": 27, "triggers[0].filters": 1, "triggers[0].filter": 906,
                                                       "triggers[0].filter_value": 1, "steps[0].conditions[1].filter_value": ERADICATOR},
                       "_note": "Super row 5096#0 (RC [SB1], an Eradicator vanguard: one damage face up) on event 27 (during your "
                                "main phase, an opponent's rear-guard is put into the drop zone) + trigger filter 906 value 1 (it left "
                                "a FRONT row RC; gc1.c, 10.6.158 test build)"}},
    "G-BT02/062": {0: opp_rg_to_deck("5104#0", "RC GB1 [CB1]: the granted row EOT")},
    "G-BT02/064": {0: opp_rg_to_deck("5106#0", "RC GB1: +5000 EOT")},
    "G-BT02/066": {0: opp_rg_to_deck("5108#0", "RC GB1: +5000 EOT")},
    "G-BT02/067": {1: opp_rg_to_deck("5109#1", "RC GB1: +5000 EOT")},
    "G-BT02/069": {0: opp_rg_to_deck("5111#0", "RC 1/turn GB1: another unit may get +10000 EOT, then ...")},
    **{c: {1: STRIDE_GRADE} for c in ("G-BT02/024", "G-BT02/031", "G-BT02/037", "G-BT02/041")},
    **{c: {0: {**TEXT_ONLY, "_note": "LB4 enabler by card id (engine bt17.c g_bt17_lb_ids from 10.6.158, "
                                     "vgsim LB4_ENABLERS_158)", "_close": "exact (bt17.c g_bt17_lb_ids by card id)"}} for c in ("G-BT02/086", "G-BT02/097")},
    **{c: {2 if c.endswith("043") else 1: {**TEXT_ONLY, "_note": "text only: 'from all clans and nations' (deck legality), as "
                                                               "G-BT01/043 Atmos #2", "_close": "text"}}
       for c in ("G-BT02/043", "G-BT02/103")},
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
STATS = {}

# ---- 2026-11-21 gfix-sets-a: the Phoeniciax end-of-turn fix in the SOURCE (it lived only in the 11-18 test overlay
# output/test_mods/fix_g_bt02; vintage_g_bt02 0.1.0 of 11-17 lacks it). A G unit's delayed row (action 65 on this card / unit)
# is lost when the G unit goes back to the G zone at end of turn (g_grants.py, user in game 2026-11-18): the scheduling effect
# becomes action 88 on the chosen units until end of turn, the hidden row becomes event 70 (end of turn) on RC acting on THIS unit
_EOT = {"kind": 0, "triggers[0].event": 70, "triggers[0].scope": 2, "circle_count": 1, "circle": 2}
# 033 Phoeniciax #1: up to two RGs +4000, retired at end of turn (Super 4889#1 / #2)
HAND["G-BT02/033"][1] = {**HAND["G-BT02/033"][1], "set": {**HAND["G-BT02/033"][1].get("set", {}),
    "steps[0].effects[1].target": "0x1b0000", "steps[0].effects[1].action": 88, "steps[0].effects[1].amount": 2,
    "steps[0].effects[1].duration": 1}, "_close": "exact (g_grants Phoeniciax shape: the end-of-turn retire is given to the chosen units)"}
HIDDEN["G-BT02/033"] = [{**HIDDEN["G-BT02/033"][0], "set": {**HIDDEN["G-BT02/033"][0].get("set", {}), **_EOT,
    "steps[0].effects[0].target": "0x210000"}, "_note": "Super row 4889#2 given to each chosen unit: end of turn, retire this unit"}]
# 008 (+ S07 by make_sp) #0: one RG +4000; at end of turn draw 1 and retire it (Super 4864#0 / #2)
HAND["G-BT02/008"][0] = {**HAND["G-BT02/008"][0], "set": {**HAND["G-BT02/008"][0].get("set", {}),
    "steps[0].effects[1].target": "0x1b0000", "steps[0].effects[1].action": 88, "steps[0].effects[1].amount": 2,
    "steps[0].effects[1].duration": 1}, "_close": "exact (g_grants Phoeniciax shape: the end-of-turn part is given to the chosen unit)"}
_h008 = list(HIDDEN["G-BT02/008"])
_h008[0] = {**_h008[0], "set": {**_h008[0].get("set", {}), **_EOT, "steps[0].effects[1].target": "0x210000"},
            "_note": "Super row 4864#2 given to the chosen unit: end of turn, its owner draws 1, retire this unit"}
# 2026-11-26 (C3 builder A, commander): row 3 'an attack by a unit in the same column as this unit hits': their condition kind 5
# on 0x20000b (the attacker + low 0xb) never restricted the column (vgsim negative check on the G-CHB02/S24 copy) -> kind 5 on this
# unit with gc1.c filter 917 (same column as the event card = the attacker, either side; test engine)
_h008[1] = {**_h008[1], "set": {**_h008[1].get("set", {}), **at("steps[0].conditions[1]", zone="0x210000", filters=1, filter=917,
                                                                  filter_value=0)},
            "_note": "Super row 4864#3 (given by #1): your unit's attack hits a vanguard (event 307), this unit in the attacker's "
                     "column (kind 5 on 0x210000, filter 917), attacker power 20000+: draw",
            "_close": "exact (test engine filter 917)"}
HIDDEN["G-BT02/008"] = _h008

# ---- 2026-11-22 gfix-sets-a (gfix-engine-5 23:xx, gfix_engine5_pieces_20261122.md): 012 Kaiser Crimson #1 ROUGH (S10 by make_sp)
# retail D-LBT03/022#0 Phyllis frame on VC + LB4: choose your Legion mate Vermillion (16005) on VC, status 184 amount 1 (= original
# ACT cost becomes CB x0), until end of turn
HAND["G-BT02/012"][1] = {"from": "D-LBT03/022#0",
    "set": {"circle_count": 1, "circle": 1, **LB4, "steps[0].costs_count": 0,
            **at("steps[0].selects[0]", zone="0x20001", filters=1, filter=1, filter_value=VERMILLION, grade=0, grade_compare=0,
                 number="0x10001"),
            "steps[0].effects_count": 1,
            **at("steps[0].effects[0]", target="0x1b0000", action=184, amount=1, duration=1)},
    "_note": "D-LBT03/022#0 frame: ACT VC 1/turn LB4, the Legion mate Vermillion's original ACT costs nothing until end of turn (184)",
    "_close": "INEXACT: the Legion mate's ACT is still never offered (blocker not pinned, gfix-engine-5), and 'until it is next "
              "played' is 'until end of turn'"}
