"""Hand encodings for G-CHB01 Generation Stride (Mar 2015) in mod vintage_g_chb01 (built for vgsim testing, not installed).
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
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}")):   # G guardians: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-CHB01/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


OWN = {}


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


# 2026-11-21 gfix-sets-a: LB4 enablers work by card id in the engine (bt17.c g_bt17_lb_ids, shipped 10.6.150 / 10.6.158) and
# vgsim (LB4_ENABLERS_150 / _158); the row itself only carries the text
LB4_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0},
           "_note": "LB4 enabler by card id: engine bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS (the row is a text row)",
           "_close": "exact (bt17.c g_bt17_lb_ids by card id)"}
# (G-BT01's LB4 enabler line for its 059 / 088 removed)

# ---- G-CHB01 hand rows (C3 builder A, 2026-11-26) ----------------------------------------------------------------------------
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

ALFRED, CHRONOJET, NEO_NECTAR_CLAN = 143, 53, 25
HIDDEN_OWN = {}
# 001 Brave Lancer Dragon #1: GB3 [CB1] attacks a vanguard: up to three brave cards (filter 8 = 57, the Brave marker rows below)
# from the deck to separate RC, shuffle; then a discard. Their 905 counter (repeat the discard per called unit) has no mapping:
# step 1 = one discard when anything was called (their 808 subject 4 = our 45, "the previous step did something").
OWN["G-CHB01/001"] = {1: {"from": "super:14887#1",
    "set": {"steps[0].selects[0].filter": 8, "steps[0].selects[0].filter_value": 57, "steps[0].selects[0].place": 0,
            "steps[0].effects_count": 2, **at("steps[1].conditions[0]", kind=45, zone=0, subject_value=0, count=0, count_compare=0)},
    "clear": ["steps[0].effects[2]"],
    "_note": "Super row 14887#1: brave cards (filter 8 = 57) up to three from the deck to RC, shuffle; their 905 per-unit "
             "discard counter dropped: one discard if any was called (cond 45)",
    "_close": "INEXACT: discards one card when one or more were called, not one per called unit (needs a 'cards this ability "
              "called' count, like gc1.c 956 for drops)"}}
# 003 Inverno #1: their 905 marker step dropped; the select is the drop zone only (no RC + drop select)
OWN["G-CHB01/003"] = {1: {"from": "super:14891#1", "set": {"steps[0].effects_count": 0},
    "clear": ["steps[0].effects[0]"],
    "_note": "Super row 14891#1 without their 905 step: [SB1] up to five normal units from the drop zone to the deck, shuffle; "
             "if five were returned (cond 51 == 5) CC1 + SC1",
    "_close": "INEXACT: only the drop zone is offered; the text's rear-guards cannot be chosen (no select over RC + drop zone)"}}
# 009 Noel #0: their grant of CONT row 2 (924 'can attack from the back row') = retail action 21 until end of turn (as G-CB04/025)
OWN["G-CHB01/009"] = {0: {"from": "super:14898#0",
    "set": {"steps[1].conditions[0].filter_value": 426, "steps[1].effects[0].action": 21, "steps[1].effects[0].amount": 0},
    "_note": "Super row 14898#0: GB2 [discard 1], Ranunculus VG (part 426): this unit can attack from the back row until end "
             "of turn = retail action 21 (D-BT04/013#1) duration 1",
    "_close": "exact (as G-CB04/025: their 924 = retail 21)"}}
# 016 Linear Feed Dragon #1: their 922 cost (two Chronojet from hand to the deck) as a step: two in hand, choose them, deck,
# shuffle, draw two
OWN["G-CHB01/016"] = {1: {"from": "super:14905#1",
    "entries": {"steps[0].conditions[0]": COUNT, "steps[0].selects[0]": HAND_CALL_SELECT, "steps[0].effects[0]": SHUFFLE,
                "steps[0].effects[1]": SHUFFLE, "steps[0].effects[2]": DRAW},
    "set": {**at("steps[0].conditions[0]", **cond(7, zone="0x40001", filters=1, filter=2, filter_value=CHRONOJET, count=2, count_compare=1)),
            **at("steps[0].selects[0]", zone="0x40001", filters=1, filter=2, filter_value=CHRONOJET, filter2=0, filter2_value=0,
                 number="0x20001", place=0, chooser=256),
            **at("steps[0].effects[0]", target="0x1b0000", action=105), **at("steps[0].effects[1]", target=1, action=12),
            **at("steps[0].effects[2]", amount=2)},
    "_note": "ACT RC 1/turn: two Chronojet (part 53) in hand -> choose two, return them to the deck (105), shuffle, draw two",
    "_close": "INEXACT: the two Chronojet cards go back as an effect after a 'two in hand' check, not as a cost, and are not revealed"}}
# 022 Emit Hammer Dragon #0: their 905 step dropped (step 2 moved up); their 802 'a unit was called this turn by an effect of your
# vanguard with Alfred' = condition 1025 (history type 50 EntryRearguard, the filter on the SOURCE card, dzbt10_e4.c);
# 'another RC in the same column' = place 3
OWN["G-CHB01/022"] = {0: {"from": "super:14911#0", "steps": {"1": "super:14911#0:2"},
    "set": {"steps": 2, **at("steps[1].conditions[0]", kind=1025, zone=0, subject=50, subject_value=0, count=1, count_compare=1,
                             filters=1, filter=2, filter_value=ALFRED),
            "steps[1].selects[0].place": 3},
    "_note": "Super row 14911#0: [SB1]; if a call this turn came from a card with Alfred (cond 1025 type 50, source part 143): "
             "deck grade >= 1 to an RC in this unit's column (place 3), shuffle",
    "_close": "INEXACT: the calling card only needs Alfred in its name (the text: your vanguard with Alfred)"}}
# 030 Ishuiil: #0 grants row 1 (their 904 'time leap this unit' at hit) -> time_leap.py grant (as G-BT05/041), row 2 = the
# called unit's end-of-turn row
_is_main, _is_delayed = time_leap("14919#1", 2, pick="0x210000", grant=True)
_is_main["_close"] = "exact (time_leap.py grant, as G-BT05/041)"
OWN["G-CHB01/030"] = {0: {"from": "super:14919#0",
    "_note": "Super row 14919#0: [SB1] placed on VC / RC: another grade 2+ rear-guard gets row #1 (Time Leap at hit) EOT, may be "
             "grade -2 EOT", "_close": "exact (time_leap.py grant, as G-BT05/041)"}}
HIDDEN_OWN["G-CHB01/030"] = [_is_main, _is_delayed]
# 031 Grey Exhaust Dragon #1: time leap another grade 2 rear-guard; their event-1 filter 9 0x1000200 = our filter 908 0x200
# (previous position: hand)
_ge_main, _ge_delayed = time_leap("14920#1", 2)
_ge_main["set"].update({"triggers[0].filter": 908, "triggers[0].filter_value": 0x200})
_ge_main["_close"] = "exact (time_leap.py; trigger filter 908 0x200 = from hand)"
OWN["G-CHB01/031"] = {1: _ge_main}
HIDDEN_OWN["G-CHB01/031"] = [_ge_delayed]
# 033 Farm Peacock: #0 'placed on RC from your deck due to time leap' = event 210 + trigger filter 915 value 0 (as G-CB04/006);
# its granted CONT row 1 (their 935 'cannot be put into your deck by card effects') = action 961 (status 594, as G-CB04/040)
OWN["G-CHB01/033"] = {0: {"from": "super:14922#0",
    "set": {"triggers[0].filters": 1, "triggers[0].filter": 915, "triggers[0].filter_value": 0,
            **at("steps[0].conditions[0]", kind=0, zone=0, count=0, count_compare=0)},
    "_note": "Super row 14922#0 on event 210 + trigger filter 915 (placed by the resolving time leap, from the deck): may grant "
             "row #1 until end of turn", "_close": "exact (test engine filter 915, as G-CB04/006)"}}
HIDDEN_OWN["G-CHB01/033"] = [{"from": "super:14922#1",
    "set": {**at("steps[0].effects[0]", target="0x230000", action=961, amount=0, amount2=0, duration=0)},
    "_note": "granted CONT RC: action 961 on this card -> status 594, not put into your deck by your cards' effects",
    "_close": "INEXACT: 961 stops your own cards' effects only; an opponent's effect that would put it into your deck is not "
              "stopped (G test engine action 961 / status 594)"}]
# 042 Sweet Berry #0: the '?' cost has no row (declaring it pays nothing); filter 3 'not named Sweet Berry' = our id
OWN["G-CHB01/042"] = {0: {"from": "super:14931#0", "set": {"steps[0].costs_count": 0, "steps[0].selects[0].filter_value": 24142},
    "clear": ["steps[0].costs[0]"],
    "_note": "Super row 14931#0 without its 'cost 0' (the ? cost): GB1 ACT RC, one of your units not named this (filter 3), same "
             "name from the deck (0x5001f) to RC, this unit to the deck (105), shuffle", "_close": "exact"}}
# 044 Knight of Cast #0: their cond 369 count 4 = during your turn -> 1011; 'with the brave ability' = filter 8 57
OWN["G-CHB01/044"] = {0: {"from": "super:14933#0",
    "set": {"keyword": 15, **at("steps[0].conditions[0]", kind=0, zone=0, count=0, count_compare=0),
            **at("steps[0].conditions[2]", kind=1011, zone=0, count=0, count_compare=0),
            "steps[0].selects[1].filter": 8, "steps[0].selects[1].filter_value": 57},
    "_note": "Super row 14933#0: GB1 (keyword 15), Brave (hand <= 3, kind 7 on 0x40001), your turn (1011), placed on RC: another "
             "brave unit in this column (0x1000b, filter 8 57) gets this unit's power EOT (action 135)", "_close": "exact"}}
# 052 Scion Rider #0: 'your grade 3 vanguard with Alfred attacks' = event 25 (your vanguard attacks) + condition kind 5 on your
# vanguard (0x20009: part 143, grade == 3); their event 0x50019 / grade 3 is not ours
OWN["G-CHB01/052"] = {0: {"from": "super:14941#0", "entries": {"steps[0].conditions[0]": VG_PART},
    "set": {"triggers[0].event": 25, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0,
            **at("steps[0].conditions[0]", zone="0x20009", filter_value=ALFRED, grade=3, grade_compare=5)},
    "_note": "Super row 14941#0 on event 25 + your vanguard Alfred grade 3: [this unit into soul] CC2",
    "_close": "exact"}}
# 055 Nagish #0: +2000 per rear-guard more than the opponent: no count of a difference -> +2000 when you have more (kind 43)
OWN["G-CHB01/055"] = {0: {"from": ATTACK_VG, "entries": {"steps[0].conditions[0]": MORE_RG},
    "set": {"circle_count": 2, "circle": "0x20001", "steps[0].effects[0].amount": 2000},
    "_note": "BT04/018#1 (attacks a vanguard, +N EOB) on VC / RC with condition 43 (more rear-guards than the opponent): +2000",
    "_close": "INEXACT: +2000 once when you have more rear-guards, not +2000 for each one more (needs a 'difference' count)"}}
# 069 / 070: their 902 'also regarded as the same card name as the chosen unit' = gc1.c action 915 (as G-BT04/042)
for _c, _i, _k in (("G-CHB01/069", 0, "14958#0"), ("G-CHB01/070", 1, "14959#1")):
    OWN.setdefault(_c, {})[_i] = {"from": f"super:{_k}", "set": {"steps[0].effects[0].action": 915, "steps[0].effects[0].amount": 0},
        "_note": f"Super row {_k}: their 902 -> gc1.c action 915 (also regarded as the chosen unit's name) until end of turn",
        "_close": "exact (test engine action 915, as G-BT04/042)"}
# 075 Watering Elf (not in the Super pool): ACT RC [this unit into soul] up to one Neo Nectar +3000 EOT (retail BT09/092#0)
OWN["G-CHB01/075"] = {0: {"from": "BT09/092#0",
    "set": {"steps[0].selects[0].filter_value": NEO_NECTAR_CLAN},   # chooser 256 = up to one
    "_note": "BT09/092#0 (ACT RC [this into soul], one of your other units of a clan +3000 EOT) for Neo Nectar, up to one",
    "_close": "exact"}}
# check_refs fixes (0.1.1): the called units are powered / given rows through 0x1f0000 right after the call
# 002 Chronojet #1 (repeatable ACT): call (select mode 0x1f = exe call, different names), give row #2 to the cards just called, shuffle
OWN["G-CHB01/002"] = {1: {"from": "super:14889#1",
    "set": {**at("steps[1].conditions[0]", kind=5, zone=HEART_ZONE),
            **at("steps[1].effects[1]", target="0x1f0000", action=88, amount=2, duration=1),
            **at("steps[1].effects[2]", target=1, action=12, amount=0, duration=0)},
    "_note": "Super row 14889#1 (heart Chronojet: kind 5 on 0x360006): up to two Chronojet with different names from the deck to "
             "RC (mode 0x1f), row #2 to the units just called (0x1f0000, not 0x6b: the ACT is repeatable), shuffle",
    "_close": "exact"}}
# 027 #1: called from the Stride-cost discard (event 187) with Romus on RC: call, +3000 on the called unit, then draw
OWN["G-CHB01/027"] = {1: {"from": "super:14916#1",
    "set": {"steps[0].conditions[0].filter_value": 24125,
            **at("steps[0].effects[1]", target="0x1f0000", action=1, amount=3000, duration=1),
            **at("steps[0].effects[2]", target=1, action=5, amount=1, duration=0)},
    "_note": "Super row 14916#1 (event 187: discarded for the Stride cost; Energetic Knight, Romus on RC): call this card, it "
             "+3000 EOT (0x1f0000 right after the call), draw", "_close": "exact"}}
# 071 #1: the +3000 'if you have another unit with the called unit's name' moves into step 1 after the call (0x1f0000 with an
# entry condition: your units named as the last chosen card (0x1001f) >= 2), shuffle last; step 2 dropped
OWN["G-CHB01/071"] = {1: {"from": "super:14960#1",
    "set": {"steps": 2, "steps[1].effects_count": 3,
            **at("steps[1].effects[1]", target="0x1f0000", action=1, amount=3000, duration=1, cond_zone="0x1001f",
                 cond_kind="0x10007", cond_count=2),
            **at("steps[1].effects[2]", target=1, action=12, amount=0, duration=0)},
    "_note": "Super row 14960#1: [CB1 Musketeer & this into soul] look at four, up to one Musketeer to RC, +3000 on it if 2+ of "
             "your units share its name (entry cond 7 on 0x1001f), shuffle", "_close": "exact"}}
# 'placed on RC due to the effect of your card' = their cond 802 count 10, which the importer maps to gc1.c 1074 (a card's previous
# position was RC: never true for these): the game's events 223 (this unit placed on RC by your card's ability) / 220 (your other
# unit placed on RC by a card's ability) instead, condition cleared
_BY_EFFECT = {"012": (1, "14901#1", 223, ("steps[0].conditions[1]", "steps[1].conditions[1]")),
              "028": (0, "14917#0", 223, ("steps[0].conditions[2]",)),
              "023": (0, "14912#0", 220, ("steps[0].conditions[1]",))}
for _n, (_i, _k, _ev, _slots) in _BY_EFFECT.items():
    _set = {"triggers[0].event": _ev}
    for _s in _slots:
        _set.update(at(_s, kind=0, zone=0, count=0, count_compare=0))
    if _n in ("012", "028"):
        _set.update({k.replace("{s}", s): 416 for s in ("0", "1") for k in ("steps[{s}].conditions[0].filter_value",)}
                    if _n == "012" else {"steps[0].conditions[1].filter_value": 416})
    OWN.setdefault(f"G-CHB01/{_n}", {})[_i] = {"from": f"super:{_k}", "set": _set,
        "_note": f"Super row {_k} on event {_ev} (placed on RC by your card's ability); their 802 (mapped to 1074) cleared",
        "_close": f"exact (retail event {_ev})" if _ev == 223 else "exact (retail event 220: 'a card's ability' = any card; "
                  "an opponent's card placing your unit counts too, rare)"}
# Keyword markers (as G-BT06): 'a card with the brave / bloom ability' (filter 8 = 57 / 52: 001, 003, 005, 006, 044, 045, 047,
# 049) reads the header keyword; the importer leaves GB in that slot, so each card printing the keyword gets a no-effect marker
for _kw, _name, _nums in ((57, "Brave", ("001", "005", "011", "012", "013", "024", "028", "043", "044", "049")),
                          (52, "Bloom", ("008", "009", "037", "041", "067"))):
    for _n in _nums:
        HIDDEN_OWN.setdefault(f"G-CHB01/{_n}", []).append(
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)"})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _c, _rows in HIDDEN_OWN.items():          # after the Super hidden rows (their indices stay); 030 / 033: ours replace theirs
    HIDDEN[_c] = _rows if _c in ("G-CHB01/030", "G-CHB01/033") else list(HIDDEN.get(_c, [])) + _rows


def _source_rows():
    """reprints of cards we already build (reprints.py): the source card's printed rows and hidden rows, as they are there
    (C3 builder A 2026-11-26, as G-RC01). Replaces any Super draft of the same card."""
    import reprints as rp
    drop = ("text", "text_jp", "_hand", "_hidden")
    for num, (folder, src_code) in rp.SOURCE.items():
        code, src = f"{rp.SET}/{num}", rp.source_spec(num)
        printed = [a for a in src["abilities"] if not a.get("_hidden") and a.get("text")]
        rest = [a for a in src["abilities"] if a not in printed]
        HAND[code] = {}
        for i, a in enumerate(printed):
            e = {k: v for k, v in a.items() if k not in drop}
            if not e.get("_placeholder"):
                e.pop("_todo", None)
            e["_source"] = f"{src_code} #{i} ({folder})"
            HAND[code][i] = e
        if rest:
            HIDDEN[code] = [{**{k: v for k, v in a.items() if k not in drop}, "_source": f"{src_code} hidden ({folder})"} for a in rest]
        else:
            HIDDEN.pop(code, None)


_source_rows()
STATS = {}
