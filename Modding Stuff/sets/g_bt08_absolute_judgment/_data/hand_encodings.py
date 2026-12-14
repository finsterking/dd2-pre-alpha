"""Hand encodings for G-BT08 Generation Stride (Mar 2015) in mod vintage_g_bt08 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT08/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _cond(k, j, **v):
    return {f"steps[{k}].conditions[{j}].{n}": x for n, x in {"zone": 0, "grade": 0, "grade_compare": 0, "subject_value": 0,
                                                               "filters": 0, "filter": 0, "filter_value": 0, "count": 0,
                                                               "count_compare": 0, **v}.items()}


def _text(why):
    return {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True, "_note": "text only", "_close": "INEXACT: text only (" + why + ")"}


NIGHTROSE = 166
OWN = {
    # their cond 382 = 'it is your turn' -> mod engine condition 1011 (installed)
    "G-BT08/076": {1: {"from": "super:14528#1", "set": _cond(1, 0, kind=1011),
                       "_note": "Super row 14528#1 (put into the drop from RC: SC1; then if it is your turn (1011) one of your "
                                "Nightmareland units +4000 EOT)", "_close": "exact"}},
    # 061 #2: 'your drive check reveals a normal unit' = event 303 (your vanguard's drive check reveals) + filter 4 = 1; their 269
    # is THIS unit's drive check (an RC unit never drive checks); GB1 = keyword 15
    "G-BT08/061": {2: {"from": "super:14513#2", "set": {"triggers[0].event": 303, "steps[0].conditions_count": 0},
                       "_note": "Super row 14513#2 on event 303 (your vanguard's drive check reveals) + filter 4 normal unit, GB1, "
                                "this unit to soul -> draw", "_close": "exact"}},
    # 090 #1: 'during each battle phase' (their 402) = Nightrose vanguard AND (152 OR 245)
    "G-BT08/090": {1: {"from": "super:14542#1",
                       "set": {"steps[0].conditions_count": 3, **_cond(0, 0, kind=5, zone="0x20001", filters=1, filter=2, filter_value=NIGHTROSE),
                               **_cond(0, 1, kind=152, count_compare="0x20000"), **_cond(0, 2, kind=245)},
                       "_note": "Super row 14542#1 (put into the drop from RC, cost: this card drop -> deck bottom: CC1); battle phase "
                                "of either player = (152 OR 245)", "_close": "exact"}},
    # 018 #1 Maja (G guardian): Super schedules the end-of-turn 'called unit to soul' (hidden row 2) on 'this card' 0x23,
    # which a G unit loses in game (G-BT02/033, user 2026-11-18). 0.1.4 held it on Maja 0x21: Maja returns to the G zone at the
    # end of the battle (circle 9 / 207), so the row never ran (c2-checker-2: 658/658 dropped). 0.1.5: the CALLED rear-guard
    # (0x1f, the card the call just before placed) holds it and hidden row 2 acts on 'this unit' 0x21 (the exe runs a delayed
    # row on the status-holding card, c2-engine 2026-11-19)
    "G-BT08/018": {1: {"from": "super:14471#1", "set": {"steps[1].effects[1].target": "0x1f0000"},
                       "_note": "Super row 14471#1: magia GC AUTO, shield 5000, call up to one from soul, its end-of-turn soul "
                                "return held by the called unit (0x1f0000; hidden row 2 on 0x210000)", "_close": "exact"}},
    # 036 Barking Dragon Tamer (c2-engine-2 2026-11-20): action 1950 = [Power] + amount x every card this resolution retired
    # (yours + the opponent's, the 1082 count), as 947 (dispatches as action 1); number 952 = your cards this resolution retired
    "G-BT08/036": {0: {"from": "super:14489#0",
                       "set": {"steps[0].effects_count": 1, "steps[1].selects[0].number": (952 << 16) | 1,
                               "steps[2].effects[0].action": 1950, "steps[2].effects[0].amount": 1000,
                               "steps[2].effects[0].amount2": 0, "steps[2].effects[0].cond_kind": 0,
                               "steps[2].effects[0].cond_grade": 0},
                       "_note": "Super row 14489#0 (placed on VC, CB1 + SB1 + discard 1): retire all your RGs; the opponent "
                                "chooses and retires the same number (952, FC03/010 shape); this unit +1000 per unit retired "
                                "(action 1950) EOT; your hand cards cannot be normal called (hidden row 1: 119 via 18) EOT",
                       "_close": "exact (950 / 952, G test engine)"}},
    "G-BT08/S10": {1: {"from": "super:14567#1", "set": {"steps[1].effects[1].target": "0x1f0000"},
                       "_note": "Super row 14567#1 (SP of 018): as OWN 018", "_close": "exact"}},
    # 104 Pichan #0 (c2-engine-2 2026-11-20, user approved): ACT RC GB1 [CB1] -> test engine action 1952 notes this unit's column;
    # status 8 (Resist, action 14) of every unit in that column (both sides) is skipped this turn, also Resist gained later
    "G-BT08/104": {0: {"from": "D-BT02/111#0",
                       "set": {"keyword": 15, "steps[0].effects[0].action": 1952, "steps[0].effects[0].target": 0,
                               "steps[0].effects[0].amount": 0, "steps[0].effects[0].duration": 0},
                       "_note": "retail D-BT02/111#0 shape (ACT RC, CB1, one effect) with GB1 (keyword 15) and test engine action "
                                "952: the units in this unit's column lose Resist and cannot gain it EOT",
                       "_close": "exact except: every status 8 of those units is ignored (any 'cannot be chosen' grant, not only "
                                 "Resist); the column is the one Pichan was in when it resolved (test engine 952)"}},
}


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
# Keyword markers (2026-11-19, G-BT06 pattern): the importer put Generation Break (keyword 15) in the keyword slot of these
# cards' Brave 57 / Bloom 52 rows, so "a unit with the brave / bloom ability" (filter 8) missed them: a no-effect marker row each
# Darkness 55 (c2-checker-2 2026-11-20): 002 / 007 / 017 / 035 / 075 hold GB1/GB2 in that slot, so 007's cost "a card with
# the darkness ability" (filter 8 = 55) found only 034
for _kw, _name, _codes in ((57, "Brave", ("023", "024", "046", "048")), (52, "Bloom", ("043", "100")),
                           (55, "Darkness", ("002", "007", "017", "035", "075"))):
    for _c in _codes:
        HIDDEN[f"G-BT08/{_c}"] = list(HIDDEN.get(f"G-BT08/{_c}") or []) + [
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)"}]
# Maja 0.1.5 (see OWN 018): the delayed row runs on the called unit it is held by, so it puts 'this unit' into the soul
for _c, _key in (("G-BT08/018", "super:14471#2"), ("G-BT08/S10", "super:14567#2")):
    HIDDEN[_c][0] = {"from": _key, "set": {"steps[0].effects[0].target": "0x210000"}, "_close": "exact",
                     "_note": f"Super hidden row {_key[6:]} (granted): at the end of that turn, this unit (the called unit holding "
                              "the row) into the soul (was 0x6b0000 'units this ability called', read on Maja)"}
# P1 (c2-engine 2026-11-19): action 918 in a CONT = stat x amount2 per card counted by the effect's cond block (cond_kind 0)
_P1 = lambda **v: {"steps[0].effects[0].action": 918, "steps[0].effects[0].cond_kind": 0, "steps[0].effects[0].cond_filters": 1,
                   **{f"steps[0].effects[0].{k}": x for k, x in v.items()}}
HAND["G-BT08/024"][0] = {"from": "super:14477#0", "set": _P1(cond_filter=8, cond_filter_value=57),
                         "_note": "Super row 14477#0: CONT RC during your turn, +1000 per other unit (0x10006) with brave (filter 8 = 57, "
                                  "marker rows) via action 918 (G test engine)", "_close": "exact (918 CONT, G test engine)"}
HAND["G-BT08/032"][0] = {"from": "super:14485#0", "set": _P1(cond_filter=911, cond_filter_value=1),
                         "_note": "Super row 14485#0: CONT RC +1000 per face-down card (filter 911) in the opponent's bind zone "
                                  "(0x9000e) via action 918 (G test engine)", "_close": "exact (918 CONT + filter 911, G test engine)"}
STATS = {}
# P2 (c2-engine 2026-11-19): number 954 = face-up cards in your G zone (any name), select number (954 << 16) | mode
HAND["G-BT08/004"].update(_with_remaps({"G-BT08/004": {1: {"from": "super:14293#1",
    "set": {"steps[0].effects_count": 1, "steps[1].selects[0].number": (954 << 16) | 2},
    "_note": "Super row 14293#1 (Unite = cond 1000 subject 50 >= 2; attacks, may CB1 + a face-down Glorious Reigning Dragon face up + "
             "two RGs to the deck bottom: look at seven, call up to 954 of them, shuffle; 3+ called (kind 7 0x6b0000) -> CC1 / SC1); "
             "their 905 dropped", "_close": "exact (number 954, G test engine)"}}})["G-BT08/004"])
# 080 Redstar Dualhorn #1 (c2-checker 0.1.1): the importer's 802 -> 1074 means "this card was on RC before" (fits "from RC" rows
# only); this card comes from the soul, so 1074 never held (307 triggers cancelled): dropped
_e080 = dict(HAND["G-BT08/080"][1])
_e080["set"] = {**_e080["set"], "steps[0].conditions_count": 1}
_e080["_close"] = "INEXACT: any placement on RC from the soul counts, not only one by a magia ability"
HAND["G-BT08/080"][1] = _e080
# 089 Carl the Ghostie #0 (c2-engine 2026-11-19): event 1950 = this card is put into the drop zone from your deck, heard in the
# drop zone (circle 9, as builder B's 945 rows)
HAND["G-BT08/089"][0] = {"from": "super:14541#0",
    "set": {"circle_count": 1, "circle": 9, "triggers[0].event": 1950, "triggers[0].grade": 0, "triggers[0].filters": 0,
            "triggers[0].filter": 0, "triggers[0].filter_value": 0},
    "_note": "Super row 14541#0 on test event 1950 (this card deck -> drop), heard in the drop zone: may CB1, call this card to an "
             "open RC", "_close": "exact (test engine event 1950)"}
# 033 Nobelium #1 (c2-checker: 107x "delayed row held by a card that moved"): the guardian leaves GC before the end of the battle,
# so the given end-of-battle row is lost with it; give row 2 to your unit being attacked (0x250000) instead: it is still on its
# circle at the end of the battle exactly when the attack did not hit (row 2's own condition 1077)
_e033 = dict(HAND["G-BT08/033"][1]); _e033["set"] = {**_e033.get("set", {}), "steps[1].effects[1].target": "0x250000"}
_e033["_note"] = _e033.get("_note", "") + "; row 2 given to your unit being attacked (0x250000), not this guardian"
_e033["_close"] = "exact"
HAND["G-BT08/033"][1] = _e033
# c2-engine answers (2026-11-19):
# 007 Glanzend Vampir #1: "+1000 per card put into your soul with this effect" = RETAIL action 347 (power + amount2 per `amount`
# PutSoul results of this ability, result type 0xE)
HAND["G-BT08/007"][1] = _with_remaps({"G-BT08/007": {1: {"from": "super:14296#1",
    "set": {"steps[3].effects[0].action": 347, "steps[3].effects[0].amount": 1, "steps[3].effects[0].amount2": 1000,
            "steps[3].effects[0].cond_kind": 0, "steps[3].effects[0].cond_zone": 0, "steps[3].effects[0].cond_filters": 0,
            "steps[3].effects[0].cond_filter": 0, "steps[3].effects[0].cond_filter_value": 0},
    "_note": "Super row 14296#1 (placed on VC or RC, may CB1: look at five, up to five darkness cards (filter 8 = 55) into soul, rest "
             "to the bottom; +1000 per card put into soul via retail action 347)", "_close": "exact"}}})["G-BT08/007"][1]
# 021 Verna #1: 918 shield +5000 per your unit with the same name as the chosen one (cond zone 0x1001f); the chosen unit itself
# counts too (the Super's 'not the chosen' filter cannot apply in the same step)
HAND["G-BT08/021"][1] = _with_remaps({"G-BT08/021": {1: {"from": "super:14474#1",
    "set": {"steps[0].effects[0].cond_filters": 0, "steps[0].effects[0].cond_filter": 0, "steps[0].effects[0].cond_filter_value": 0},
    "_note": "Super row 14474#1 (placed on GC: choose one of your RGs; shield +5000 per your unit named as it, action 918)",
    "_close": "INEXACT: the chosen unit itself also counts (+5000)"}}})["G-BT08/021"][1]


# Counter Charge in the retail shape (tester-pack scan 2026-11-20, G-BT07 0.1.6 fix): the Super's CC = action 6 on target 1 with no
# select in its step, which flips nothing. Retail DZ-BT01/013 #1: select zone 0x70003 (face-down damage) number (1 << 16) | 1, then
# action 6 on 0x1b0000, alone in its step. A CC sharing a step moves to a new last step (retail DZ-BT04/041 #1 step 1) that copies
# the original step's condition; the effects left in the old step move to its front.
def _cc_fix(e, s, i, new=None, left=None, keep=None, cnd=None):
    e = dict(e)
    st = dict(e.get("set", {}))
    if new is None:      # CC alone in step s, effect slot i: add the select there
        st.update({f"steps[{s}].selects_count": 1, f"steps[{s}].selects[0].zone": "0x70003",
                   f"steps[{s}].selects[0].number": hex((1 << 16) | 1),
                   f"steps[{s}].effects[{i}].target": "0x1b0000", f"steps[{s}].effects[{i}].amount": 0})
        e["_note"] = e.get("_note", "") + f"; CC1 in the retail shape (select 0x70003 + action 6 on 0x1b, step {s})"
    else:
        st.update({"steps": new + 1, f"steps[{s}].effects_count": left, f"steps[{new}].conditions_count": 1 if cnd else 0})
        if keep:
            st.update(at(f"steps[{s}].effects[0]", **keep))
        st.update(at(f"steps[{new}].conditions[0]", **(cnd or cond(0))))   # no stale 104 left in the slot
        e["steps"] = {**e.get("steps", {}), str(new): "DZ-BT04/041#1:1"}
        e["_note"] = e.get("_note", "") + f"; CC1 moved to its own step {new} (retail DZ-BT04/041 #1 step 1)"
    e["set"] = st
    return e


_SC1 = dict(action=7, target=1, amount=1, duration=0)
# SP prints (S02 / S05) take their rows from 004 / 007: rescanned after the build
HAND["G-BT08/004"][1] = _cc_fix(HAND["G-BT08/004"][1], 2, 0, new=3, left=1, keep=_SC1,
                                cnd=cond(7, zone="0x6b0000", count=3, count_compare=1))   # 3+ called -> CC1 / SC1
HAND["G-BT08/007"][0] = _cc_fix(HAND["G-BT08/007"][0], 1, 0)

# ---- 2026-11-21 gfix-sets-a ------------------------------------------------------------------------------------------------
# 099 Imarlute #0: the grant (88 amount 1) kept; hidden row 1 = Super 14551#1 (their 909 REPEAT "per two Imarlute on RC")
# unrolled: GB1 = keyword 15 (their 699 dropped), step k draws 1 when you have 2k+ Imarlute (filter 1 = 22769) on RC
_e099 = dict(HAND["G-BT08/099"][0]); _e099.pop("clear", None)
_e099["_close"] = "exact"; _e099["_note"] += "; grant of row #1 kept (2026-11-21)"
HAND["G-BT08/099"][0] = _e099
_s099 = {"keyword": 15, "steps": 2}
for _k in range(2):
    _s099.update({f"steps[{_k}].conditions_count": 1,
                  **_cond(_k, 0, kind=7, zone="0x30001", filters=1, filter=1, filter_value=22769, count=2 * (_k + 1), count_compare=1),
                  f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 1, f"steps[{_k}].effects[0].target": 1,
                  f"steps[{_k}].effects[0].target_filters": 0, f"steps[{_k}].effects[0].target_filter": 0,
                  f"steps[{_k}].effects[0].target_filter_value": 0, f"steps[{_k}].effects[0].action": 5,
                  f"steps[{_k}].effects[0].amount": 1, f"steps[{_k}].effects[0].amount2": 0, f"steps[{_k}].effects[0].duration": 0})
HIDDEN["G-BT08/099"] = list(HIDDEN.get("G-BT08/099") or []) + [{"from": "super:14551#1", "set": _s099,
    "_note": "Super row 14551#1 unrolled (their 909): GB1, an attack this unit made or boosted hits (events 14 / 30): draw 1 per "
             "two Imarlute on your RCs (2+ / 4+)", "_close": "exact"}]

# 095 Compost #0: their 909 REPEAT (draw 1 per your RG named as this unit, zone 0x30055 = same name incl. this card) unrolled:
# step 0 = hit + Arboros vanguard + CB2 (no effect), step k draws 1 when 0x30055 holds k+ cards (k 1..4)
_s095 = {"steps": 5, "steps[0].effects_count": 0}
for _k in range(1, 5):
    _s095.update({f"steps[{_k}].conditions_count": 1,
                  **_cond(_k, 0, kind=7, zone="0x30055", count=_k, count_compare=1),
                  f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 1,
                  f"steps[{_k}].effects[0].target": 1, f"steps[{_k}].effects[0].action": 5, f"steps[{_k}].effects[0].amount": 1,
                  f"steps[{_k}].effects[0].amount2": 0, f"steps[{_k}].effects[0].duration": 0})
HAND["G-BT08/095"][0] = _with_remaps({"G-BT08/095": {0: {"from": "super:14547#0", "set": _s095,
    "_note": "Super row 14547#0 (VC/RC hit a vanguard, Arboros vanguard, may CB2) with their 909 unrolled: draw 1 per your "
             "rear-guard with this unit's name (kind 7 on 0x30055, 1+ .. 4+)",
    "_close": "INEXACT: draws up to four (five same-name rear-guards would draw five)"}}})["G-BT08/095"][0]
# 001 Fenrir #2: their "you may" (0x10020): option 0 = draw (kept); their 909 (row 4 = the 'if you do not' part) -> step 1
# gated on option 1 (kind 18): Soul Charge 1, choose one of your rear-guards, it and this unit +3000 until end of turn
HAND["G-BT08/001"][2] = {"from": "super:14288#2",
    "set": {"steps": 2, "steps[0].effects_count": 1,
            # a real two-option choice (D-BT10/024 / DZ-BT08/062 shape, labels in the spec's "choices"): declining a 0x10020
            # "you may" ends the ability, so the 'if you do not' step would never run
            "steps[0].selects[0].zone": 0, "steps[0].selects[0].number": "0x10004", "steps[0].selects[0].chooser": 0,
            "steps[1].conditions_count": 1, **_cond(1, 0, kind=18, count=1),
            "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x30001", "steps[1].selects[0].number": "0x10001",
            "steps[1].selects[0].chooser": 0, "steps[1].selects[0].filters": 0,
            "steps[1].effects_count": 3,
            "steps[1].effects[0].target": 1, "steps[1].effects[0].action": 7, "steps[1].effects[0].amount": 1,
            "steps[1].effects[0].duration": 0, "steps[1].effects[0].cond_kind": 0, "steps[1].effects[0].cond_count": 0,
            "steps[1].effects[1].target": "0x1b0000", "steps[1].effects[1].action": 1, "steps[1].effects[1].amount": 3000,
            "steps[1].effects[1].duration": 1, "steps[1].effects[1].cond_kind": 0, "steps[1].effects[1].cond_count": 0,
            "steps[1].effects[2].target": "0x210000", "steps[1].effects[2].action": 1, "steps[1].effects[2].amount": 3000,
            "steps[1].effects[2].duration": 1, "steps[1].effects[2].cond_kind": 0, "steps[1].effects[2].cond_count": 0},
    "_note": "Super row 14288#2 (ACT VC, CB1 + SB3): choice (0x10004) option 0 = draw; 'if you do not' (their 909 -> row 4) = step 1 on option 1: "
             "SC1, one of your rear-guards and this unit +3000 EOT",
    "_close": "INEXACT: the Soul Charge is not optional ('up to one'); exact otherwise"}

# ---- 2026-11-21 gfix-sets-a, gfix-engine pieces (G test engine + vgsim): events 1958 (your card into your soul, any cause) /
# 959 (... by a keyword-69 revelation row); event 346 (your RG becomes REST) + trigger filter 1
def _soul_row(key, event, amount, gb, note):
    s = {"triggers[0].event": event, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 0,
         "triggers[0].filter": 0, "triggers[0].filter_value": 0, "steps": 1, "steps[0].conditions_count": 1,
         **_cond(0, 0, kind=1011), "steps[0].effects[0].amount": amount}
    if gb:
        s["keyword"] = 15
    return {"from": f"super:{key}", "set": s, "_note": note, "_close": "exact (test engine events 1958 / 959)"}
# 056 Azusa #1 (VC/RC GB1) / 057 Kotonoha #1 (RC): +1000 on 958 during your turn; the 'if by revelation' extra (+2000 / +1000)
# = a second always-on hidden row on 959 (both fire for a revelation put: +3000 / +2000 in all)
for _c, _k, _gb, _x in (("G-BT08/056", "14508#1", True, 2000), ("G-BT08/057", "14509#1", False, 1000)):
    HAND[_c][1] = _soul_row(_k, 1958, 1000, _gb, f"Super row {_k}: your card into your soul during your turn (958, cond 1011) +1000")
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [_soul_row(_k, 1959, _x, _gb,
        f"Super row {_k} step 1: put into your soul by your revelation ability (959) +{_x} more")]
# 014 Verthandi #1: the grant (88 amount 3) kept; hidden row 3 = Super 14467#3 on 958 (their 499 sub 6): up to three Regalia
# front row units +1000 EOT
_e014 = dict(HAND["G-BT08/014"][1]); _e014.pop("clear", None); _e014["_close"] = "exact (test engine event 1958)"
HAND["G-BT08/014"][1] = _e014
HIDDEN["G-BT08/014"] = list(HIDDEN.get("G-BT08/014") or []) + [{"from": "super:14467#3",
    "set": {"triggers[0].event": 1958, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0},
    "_note": "Super row 14467#3 on event 1958: your card into your soul -> up to three Regalia (part 58) front row units +1000",
    "_close": "exact (test engine event 1958)"}]
# 061 Van #1: "this unit RESTs due to your card's effect" = native event 346 (your RG becomes REST) + trigger filter 1 = Van
HAND["G-BT08/061"][1] = {"from": "super:14513#1",
    "set": {"triggers[0].event": 1961, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0},
    "_note": "Super row 14513#1 on test event 1961 (this unit RESTs while an ability of its owner resolves; gfix-engine 07:12, "
             "not 346 which also fires on its attack): one of your units +2000 EOT",
    "_close": "exact (test engine event 1961; shortcut: a REST paid as a cost of your ability may count)"}

# gc1.c action 915 (G test engine): the targets are also regarded as select 0's first card (by name), for the duration
# 042 Airi #0 (ACT RC 1/turn, CB1): select 0 = this unit, select 1 = one of your other rear-guards -> 915 on select 1 EOT;
# step 1 = the +2000 gated on a grade 3+ Arboros vanguard (their 902 amount 33 dropped)
HAND["G-BT08/042"][0] = {"from": "super:14495#0",
    "set": {"steps": 2,
            "steps[0].selects_count": 2, **at("steps[0].selects[0]", zone="0x210000", number="0x10001", chooser=0),
            **at("steps[0].selects[1]", zone="0x30006", number="0x10001", chooser=0),
            "steps[0].effects_count": 1, **at("steps[0].effects[0]", target="0x1c0000", action=915, amount=0, duration=1),
            "steps[1].conditions[0].filter_value": 481, "steps[1].selects_count": 0, "steps[1].effects_count": 1},
    "_note": "Super row 14495#0 rebuilt: one of your other rear-guards also regarded as this unit's name EOT (gc1.c 915 on "
             "select 1, select 0 = this unit); +2000 with a grade 3+ Arboros vanguard",
    "_close": "exact (gc1.c 915, G test engine)"}
# 2026-12-11: the 915 part emptied (no select, action 0): gc1.c 915 crashes the game (status 119 with no name, user crash on
# G-BT06/021 Thuria; notes/sets/g_parked_abilities.json). The +2000 (step 1) stays. Restore once an engine piece names it.
HAND["G-BT08/042"][0]["set"].update({"steps[0].selects_count": 0, **at("steps[0].effects[0]", target=0, action=0, amount=0,
                                                                        duration=0)})
HAND["G-BT08/042"][0]["_close"] = ("INEXACT: the other rear-guard is not regarded as this unit's name (action 915 crashed the "
                                   "game; parked); the +2000 exact")
# 096 Plume #1 (Bloom): your other Plume (filter 1 = 22766) placed on RC (event 64, as 099): choose one of your units, this unit
# also regarded as its name EOT (915 on 0x210000)
# TEXT ONLY since 2026-12-11: it was super:14548#1 on event 64 + filter 1 Plume with gc1.c 915, which crashes the game
# (status 119 with no name, user crash on G-BT06/021 Thuria; notes/sets/g_parked_abilities.json)
HAND["G-BT08/096"][1] = {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
    "_note": "text only (2026-12-11): it was super:14548#1 (event 64, Plume) + gc1.c action 915, which crashes the game",
    "_close": "INEXACT: text only (action 915 crashed the game; needs an engine piece)"}

# 032 Gieron #1: end of the battle your Deletor (406) vanguard attacked (129 + trigger filter) a VANGUARD (their filter 9
# 0x2000002 on the attacked unit -> kind 5 on 0x25000e + filter 907 = 2, as G-BT09/069); the opponent picks a drop card
# (chooser 1), bound face down (243)
HAND["G-BT08/032"][1] = _with_remaps({"G-BT08/032": {1: {"from": "super:14485#1",
    "set": {**_cond(0, 0, kind=5, zone="0x25000e", filters=1, filter=907, filter_value=2)},
    "_note": "Super row 14485#1: end of the battle your Deletor vanguard attacked a vanguard: the opponent binds a card from "
             "their drop face down (243)", "_close": "exact"}}})["G-BT08/032"][1]

# "call N cards from the top of your deck to GC" (their 938 repeat around reveal-1 + call): unrolled as one step per count k
# that reveals the top k (action 8) and calls every revealed card to GC (136 on 0x1e0000), the Super's own step shapes;
# steps 1..4 = count == 1 / 2 / 3 / >= 4 (cap four)
def _gc_calls(cond):
    s = {"steps": 5, "steps[0].effects_count": 0, "steps[0].selects_count": 0}
    for _k in range(1, 5):
        s.update({f"steps[{_k}].conditions_count": 1, **cond(_k, 5 if _k < 4 else 1),
                  f"steps[{_k}].costs_count": 0, f"steps[{_k}].selects_count": 0, f"steps[{_k}].effects_count": 2,
                  **at(f"steps[{_k}].effects[0]", target="0x190001", target_number=_k, action=8, amount=0, duration=0),
                  **at(f"steps[{_k}].effects[1]", target="0x1e0000", action=136, amount=0, duration=0)})
    return s
# 025 Estelle #1: placed on GC from hand (283), Jewel Knight (192) vanguard: one call per your other Jewel Knight unit (0x10006)
HAND["G-BT08/025"][1] = {"from": "super:14478#1",
    "set": {"steps[0].conditions[0].filter_value": 192,
            **_gc_calls(lambda k, c: _cond(k, 0, kind=7, zone="0x10006", filters=1, filter=2, filter_value=192, count=k,
                                           count_compare=c))},
    "_note": "Super row 14478#1 unrolled (their 938): deck top N to GC, N = your other Jewel Knight units (reveal N, call them)",
    "_close": "INEXACT: calls at most four (five or more other Jewel Knight units would call more); reveal + call shape to probe"}
# 030 Elsie #2: placed on GC from hand while your vanguard is attacked (283 + 0x2002c): any number of soul cards to the drop
# (select 0, action 20), then one call per card put (kind 7 on 0x1b0000)
HAND["G-BT08/030"][2] = {"from": "super:14483#2",
    "set": {"steps[0].effects_count": 1,
            **_gc_calls(lambda k, c: _cond(k, 0, kind=7, zone="0x1b0000", count=k, count_compare=c)),
            "steps[0].effects_count": 1, "steps[0].selects_count": 1},
    "_note": "Super row 14483#2 unrolled (their 938): soul cards to the drop, then that many deck-top cards to GC",
    "_close": "INEXACT: calls at most four; reveal + call shape to probe"}

# ---- 2026-11-21 gfix-sets-a ROUND 2 (coordinator: no card stays text only) ----------------------------------------------
def _sel(p, zone, number, chooser=0, **f):
    return at(p, **{"zone": zone, "number": number, "chooser": chooser, "filters": 0, "filter": 0, "filter_value": 0,
                    "filter2": 0, "filter2_value": 0, "grade": 0, "grade_compare": 0, **f})
def _fx(p, target, action, **v):
    return at(p, **{"target": target, "action": action, "amount": 0, "amount2": 0, "duration": 0, "target_number": 0,
                    "target_filters": 0, "target_filter": 0, "target_filter_value": 0, "cond_zone": 0, "cond_kind": 0,
                    "cond_count": 0, "cond_filters": 0, "cond_filter": 0, "cond_filter_value": 0, **v})
# 043 Rauni #1: "also regarded as Marjukka" on RC / deck = retail action 236 amount = card id (DZ-BT07/019#0 VC/deck shape);
# the Super amount 14494 = their Marjukka -> ours 22711
HAND["G-BT08/043"][1] = {"from": "super:14496#1", "set": {"steps[0].effects[0].amount": 22711},
    "_note": "Super row 14496#1: CONT RC / deck, this card also regarded as Marjukka (retail 236, amount = our id 22711)",
    "_close": "exact (retail action 236)"}
# 098 Aila #0: cost Ratoon (16428) RC -> soul, search Branch (16463) or Timber (16427), reveal, hand, shuffle (Super step 0 as is);
# step 1: if the searched card (0x1b0000, step 0's pick) is Branch, you may ride a Branch from hand as STAND (up to one, 0x1000c
# ride select, 132); their filter 9 0x29000000 "the card put into hand" -> the step condition on 0x1b0000
HAND["G-BT08/098"][0] = {"from": "super:14550#0",
    "set": {"steps[1].conditions_count": 1, **_cond(1, 0, kind=5, zone="0x1b0000", filters=1, filter=1, filter_value=16463),
            **_sel("steps[1].selects[0]", "0x40001", "0x1000c", 256, filters=1, filter=1, filter_value=16463)},
    "_note": "Super row 14550#0; step 1 gated on the searched card being Branch (kind 5 on 0x1b0000), then up to one Branch from "
             "hand ridden (132)", "_close": "exact (any Branch in hand is the same card)"}
# 031 Distarv #0: LB4 hit a vanguard: up to one Infinite Zero Dragon (13601) RC -> bind face up (49), ride an Infinite Zero from
# the bind as STAND (their 0x29000000 'that card' -> filter 1 = 13601), if you rode (cond 148) lock one front + one back RG
HAND["G-BT08/031"][0] = _with_remaps({"G-BT08/031": {0: {"from": "super:14484#0",
    "set": {"steps[1].selects[0].filter": 1, "steps[1].selects[0].filter_value": 13601},
    "_note": "Super row 14484#0: bound Infinite Zero ridden from the bind by name (filter 1 = 13601)",
    "_close": "INEXACT: another Infinite Zero Dragon already in your bind may be the one ridden"}}})["G-BT08/031"][0]
# 010 Ilmatar #1: their 909 (run row 2 if the chosen unit has bloom) written out: step 0 cost + choose one of your units;
# step 1 (chosen unit has bloom, filter 8 = 52) draw 1; step 2 (same gate) up to six units named as it (low 0x1f) get row #3
# (88 amount 3: hit a vanguard -> draw) EOT; step 3 (gate + 3+ bloom units) this unit +1 critical
_s010 = {"steps": 4, "steps[0].effects_count": 0,
         "steps[1].conditions_count": 1, **_cond(1, 0, kind=5, zone="0x1b0000", filters=1, filter=8, filter_value=52),
         "steps[1].effects_count": 1, **_fx("steps[1].effects[0]", 1, 5, amount=1),
         "steps[2].conditions_count": 1, **_cond(2, 0, kind=5, zone="0x1b0000", filters=1, filter=8, filter_value=52),
         "steps[2].selects_count": 1, **_sel("steps[2].selects[0]", "0x1001f", "0x60001", 256),
         "steps[2].effects_count": 1, **_fx("steps[2].effects[0]", "0x1b0000", 88, amount=3, duration=1),
         "steps[3].conditions_count": 2, **_cond(3, 0, kind=5, zone="0x1b0000", filters=1, filter=8, filter_value=52),
         **_cond(3, 1, kind=7, zone="0x10001", filters=1, filter=8, filter_value=52, count=3, count_compare=1),
         "steps[3].effects_count": 1, **_fx("steps[3].effects[0]", "0x210000", 3, amount=1, duration=1)}
HAND["G-BT08/010"][1] = _with_remaps({"G-BT08/010": {1: {"from": "super:14299#1", "set": _s010,
    "_note": "Super row 14299#1 with its 909 body (row 2) written out: bloom check on the chosen unit, draw, up to six same-name "
             "units get row #3 EOT, 3+ bloom units -> +1 critical",
    "_close": "exact (the 3+ critical also needs one unit picked in step 2: the chosen unit itself always qualifies)"}}})["G-BT08/010"][1]
# 008 Prana #1: "up to the number of face-up G cards" = select number 954 (their 905 dropped); row #2 (end of turn) kept
HAND["G-BT08/008"][1] = _with_remaps({"G-BT08/008": {1: {"from": "super:14297#1",
    "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": (954 << 16) | 2},
    "_note": "Super row 14297#1: call up to 954 (face-up G zone cards) magia cards from the soul; end of turn row #2 as imported",
    "_close": "exact (number 954, G test engine)"}}})["G-BT08/008"][1]
# 009 Goauche #1: their 905 -> gfix round 2 number 956 (gc1.c: the cards THIS ability put into the drop, store type 4): step 0
# up to five soul cards -> drop (20); step 1 choose exactly 956 drop cards, call them to separate RCs, +1000 per face-up G card
# (918 per card of 0x470002) EOT on the called units (0x1f0000)
HAND["G-BT08/009"][1] = _with_remaps({"G-BT08/009": {1: {"from": "super:14298#1",
    "set": {"steps": 2, "steps[0].effects_count": 1, "steps[0].selects[0].chooser": 256,
            "steps[1].selects[0].number": (956 << 16) | 2, "steps[1].selects[0].chooser": 0,
            "steps[1].effects_count": 2, **_fx("steps[1].effects[1]", "0x1f0000", 918, amount=1, amount2=1000, duration=1,
                                               cond_zone="0x470002")},
    "_note": "Super row 14298#1 (placed on VC, CB1 + SB1 + a face-down Goauche face up): up to five soul cards to the drop, call "
             "956 (as many as this ability put into the drop) of your drop cards, +1000 each per face-up G card EOT (918)",
    "_close": "exact (number 956, gc1.c gfix round 2)"}}})["G-BT08/009"][1]
# 091 Raistutor #0: ACT RC [REST]: deck top -> drop (20 = store type 4); step 1: that card (0x7c0000, the previous effect's card)
# is a Seven Seas (part 464) -> up to one drop card with the same grade (zone low 0xEB, gfix round 2: grade == the last card this
# ability put into the drop) called, end of turn retire it (65 -> row #1 = retail BT07/003#1 on 0x860000)
HAND["G-BT08/091"][0] = {"from": "super:14543#0",
    "set": {"steps": 2,
            "steps[1].conditions_count": 1, **_cond(1, 0, kind=5, zone="0x7c0000", filters=1, filter=2, filter_value=464),
            "steps[1].selects_count": 1, **_sel("steps[1].selects[0]", "0x600eb", "0x10002", 256, grade_compare=5),
            "steps[1].effects_count": 2, **_fx("steps[1].effects[0]", "0x1b0000", 4),
            **_fx("steps[1].effects[1]", "0x210000", 65, amount=1)},
    "_note": "Super row 14543#0: mill 1 (20), Seven Seas check on 0x7c0000, same-grade drop card (0xEB) called, retired at end of "
             "turn (row #1 = BT07/003#1)",
    "_close": "INEXACT: the milled card itself may be the one called ('your other cards' not checked)"}
HIDDEN["G-BT08/091"] = list(HIDDEN.get("G-BT08/091") or []) + [{"from": "BT07/003#1",
    "_note": "retail BT07/003#1: end of turn, retire the unit the scheduling ability chose (0x860000)", "_close": "exact"}]
# 006 Flageolet #1: Super steps 0-1 kept, their 905 count (two per face-up Flageolet) = two unlock steps of up to 951 (face-up
# Flageolet in your G zone); step 3: this ability unlocked 3+ cards (gfix round 2 condition 1085, this ability's Unlock results)
# -> +1 critical until end of that battle (the Super's own step 3)
HAND["G-BT08/006"][1] = _with_remaps({"G-BT08/006": {1: {"from": "super:14295#1",
    "set": {"steps": 4, "steps[0].effects_count": 0,
            "steps[1].selects[0].number": (951 << 16) | 1, "steps[1].selects[0].chooser": 256,
            "steps[2].conditions_count": 0, "steps[2].selects_count": 1,
            **_sel("steps[2].selects[0]", "0x10066", (951 << 16) | 1, 256),
            "steps[2].effects_count": 1, **_fx("steps[2].effects[0]", "0x1b0000", 247),
            "steps[3].conditions_count": 1, **_cond(3, 0, kind=1085, count=3, count_compare=1)},
    "_note": "Super row 14295#1: unlock up to 951 locked cards in each of two steps (two per face-up Flageolet); 3+ unlocked "
             "(condition 1085) -> +1 critical until end of that battle",
    "_close": "INEXACT until A7: no 'cannot be unlocked during that fighter's next end phase' part"}}})["G-BT08/006"][1]
# 081 Boxtreamer #0: end of turn (35) during your opponent's turn (author's condition 1340; their 382 count 1) with 3+ cards put
# into your damage zone this turn (gfix round 2 condition 1088; their 370), may CB1: SC1, call up to five soul cards
HAND["G-BT08/081"][0] = {"from": "super:14533#0",
    "set": {**_cond(0, 0, kind=1340), **_cond(0, 1, kind=1088, count=3, count_compare=1)},
    "_note": "Super row 14533#0: the opponent's end of turn (1340), 3+ cards into your damage zone this turn (1088): CB1, SC1, "
             "up to five soul cards called", "_close": "exact (condition 1088, gc1.c gfix round 2)"}
# 068 Gemingar #0 (rough until E-C): CONT RC, "Infinite" vanguard (part 460): +2000 per opponent's locked card (exe zone low 0x65,
# cond_zone 0x10065); their filter 9 0x16000002 'in this unit's column' dropped
HAND["G-BT08/068"][0] = _with_remaps({"G-BT08/068": {0: {"from": "super:14520#0",
    "set": {"steps[0].effects[0].cond_filters": 0, "steps[0].effects[0].cond_filter": 0, "steps[0].effects[0].cond_filter_value": 0},
    "_note": "Super row 14520#0: +2000 per opponent's locked card (918 per card of 0x10065)",
    "_close": "INEXACT until E-C: counts ALL the opponent's locked cards, not only the ones in this unit's column"}}})["G-BT08/068"][0]
# 066 Drill Monk #0 (rough until E-C): cost lock one of your other rear-guards; the opponent locks one of their rear-guards
# (chooser 1); you lock one of your rear-guards -- their filter 9 0x16000001 'in the same column as that card' dropped
HAND["G-BT08/066"][0] = {"from": "super:14518#0",
    "set": {"steps[1].selects[0].filters": 0, "steps[1].selects[0].filter": 0, "steps[1].selects[0].filter_value": 0},
    "_note": "Super row 14518#0: lock-cost, the opponent locks one of their RGs, you lock one of yours",
    "_close": "INEXACT until E-C: your locked rear-guard may be in any column"}

# ---- 2026-11-21 gfix-sets-a ROUND 2b: gfix-engine-2 numbers (board 13:05 + its message 14:1x: lows 0xE9-0xEC moved to 0x1A0-0x1A3,
# the author reserves 0xE9-0xEC; new 0x1A4; native 0x1D; bt17.c 906)
# 091 Raistutor: same grade as the last card this ability put into the drop = low 0x1A2 (was 0xEB)
HAND["G-BT08/091"][0]["set"]["steps[1].selects[0].zone"] = "0x601a2"
# 068 Gemingar: the opponent's LOCKED cards in this unit's column = low 0x1A4 (918 cond_zone, high 1)
HAND["G-BT08/068"][0]["set"]["steps[0].effects[0].cond_zone"] = "0x101a4"
HAND["G-BT08/068"][0].update({"_note": "Super row 14520#0: +2000 per opponent's locked card in this unit's column (918 per card of "
                                       "0x101A4, gc1.c gfix round 2)", "_close": "exact (zone low 0x1A4, G test engine)"})
# 066 Drill Monk: your rear-guard in the column of the last card select 0 chose (the opponent's locked RG) = NATIVE low 0x1D
HAND["G-BT08/066"][0]["set"]["steps[1].selects[0].zone"] = "0x3001d"
HAND["G-BT08/066"][0].update({"_note": "Super row 14518#0: lock-cost, the opponent locks one of their RGs (select 0, chooser 1), you "
                                       "lock one of yours in that card's column (native low 0x1D)", "_close": "exact (exe zone low 0x1D)"})
# 006 Flageolet: step 4 = the Super's 'if one or more were unlocked (1085 >= 1), choose any number of locked cards, they cannot be
# unlocked during that fighter's next end phase' = bt17.c action 906
HAND["G-BT08/006"][1]["set"].update({"steps": 5, "steps[4].conditions_count": 1, **_cond(4, 0, kind=1085, count=1, count_compare=1),
    "steps[4].costs_count": 0, "steps[4].selects_count": 1, **_sel("steps[4].selects[0]", "0x10066", -65535, 256),
    "steps[4].effects_count": 1, **_fx("steps[4].effects[0]", "0x1b0000", 906)})
HAND["G-BT08/006"][1].update({"_note": HAND["G-BT08/006"][1]["_note"] + "; 1+ unlocked -> any number of locked cards get "
                                       "bt17.c 906 (not unlocked at that fighter's next end phase)",
                              "_close": "exact (conditions 1085 + bt17.c 906, G test engine)"})

# ---- 2026-11-21 gfix-sets-a ROUND 2c: gfix-engine-2 board 14:35 + C build 15:17
# 041 Marjukka #0: event 1962 (your card chosen by your OPPONENT's card effect, gc1.c) on VC, trigger filters bloom (keyword 52)
# + position mask RC (filter 907 = 0x7C, their 0x200007C); GB1 (keyword 15, their 699), [SB1] you may: draw 1
HAND["G-BT08/041"][0] = {"from": "super:14494#0",
    "set": {"keyword": 15, "triggers[0].event": 1962, "triggers[0].grade": 0, "triggers[0].filters": 2,
            "triggers[0].filter": 8, "triggers[0].filter_value": 52, "triggers[0].filter2": 907, "triggers[0].filter2_value": "0x7c",
            "steps[0].conditions_count": 0, **_cond(0, 0)},
    "_note": "Super row 14494#0 on test event 1962: your bloom rear-guard chosen by the opponent's card effect -> SB1, draw 1",
    "_close": "exact (event 1962, gc1.c gfix round 2; INFERRED by gfix-engine-2: fires on effect selects, not costs)"}
# 001 Fenrir #1 (rough; gfix-engine-2 14:35): VC AUTO GB2 on 'your other unit placed on RC' (event 64) with the revelation
# keyword (trigger filter 8 = 69): look at two (D-TD02/017#0), up to one into the soul, the rest on top in any order (select
# number 5 + 39, D-BT05/075#0 step 2)
HAND["G-BT08/001"][1] = {"from": "D-TD02/017#0",
    "set": {"circle_count": 1, "circle": 1, "keyword": 16, "triggers[0].event": 64, "triggers[0].filters": 1,
            "triggers[0].filter": 8, "triggers[0].filter_value": 69, "steps": 3,
            "steps[1].selects[0].chooser": 256, "steps[1].effects_count": 1,
            "steps[2].selects_count": 1, **_sel("steps[2].selects[0]", "0x1a0000", 5, 0),
            "steps[2].effects_count": 1, **_fx("steps[2].effects[0]", "0x1b0000", 39)},
    "_note": "rough Fenrir #1: your other revelation unit placed on RC -> look 2, up to 1 to soul, rest on top in any order",
    "_close": "INEXACT: the rear-guard's printed revelation still resolves too (not replaced), gfix-engine-2 14:35 shortcut"}

# ---- 2026-11-21 gfix-sets-a ROUND 2d: Super-only entry condition 802 ("placed by your magia ability"; not in the exe, gfix-engine-2
# via gfix-checker-2) in 037 #1 / 082 #0 effect 1 -> dropped (cond_kind 0), the extra part then always applies (as 080 Dualhorn)
for _c, _i in (("G-BT08/037", 1), ("G-BT08/082", 0)):
    _e = dict(HAND[_c][_i]); _e["set"] = {**_e.get("set", {}), "steps[0].effects[1].cond_kind": 0, "steps[0].effects[1].cond_count": 0}
    _e["_close"] = "INEXACT: the second part also applies when the unit was not placed by a magia ability (their 802 has no exe meaning)"
    HAND[_c][_i] = _e

# ---- 2026-11-21 gfix-sets-a ROUND 2e: the same zero-count trap (a 0 select count = "all", gfix-checker-3 thavas_probe):
# 009 Goauche step 1 gated on 1+ cards this ability put into the drop (condition 1080); 006 Flageolet steps 1 / 2 gated on 1+
# face-up Flageolet (22676) in the G zone (the cost may turn another card face up)
HAND["G-BT08/009"][1]["set"].update({"steps[1].conditions_count": 1, **_cond(1, 0, kind=1080, count=1, count_compare=1)})
for _k in (1, 2):
    HAND["G-BT08/006"][1]["set"].update({f"steps[{_k}].conditions_count": 1,
        **_cond(_k, 0, kind=7, zone="0x470002", filters=1, filter=1, filter_value=22676, count=1, count_compare=1)})

# ---- 2026-11-21 gfix-sets-a ROUND 2f (gfix-checker-3, BT08 0.1.16 fights)
# 008 Prana #1: the end-of-turn row was scheduled on "this card" (65 on 0x23) = the G unit, which goes back to the G zone at end
# of turn, so the row was lost (vgsim 452x). g_grants.py's Phoeniciax shape done here: step 2 gives row #2 to the units this
# ability called (88 on 0x6B, until end of turn); row #2 = event 70 (end of turn) on RC acting on THIS unit: face-up Prana <= 1
# -> into the soul; >= 2 -> you may put it into the soul (up to one = itself)
HAND["G-BT08/008"][1]["set"].update({"steps[2].effects[0].target": "0x6b0000", "steps[2].effects[0].action": 88,
                                      "steps[2].effects[0].amount": 2, "steps[2].effects[0].duration": 1})
HAND["G-BT08/008"][1]["_note"] += "; end-of-turn row #2 given to the called units (88 on 0x6B, g_grants Phoeniciax shape)"
HIDDEN["G-BT08/008"] = [{**HIDDEN["G-BT08/008"][0],
    "set": {**HIDDEN["G-BT08/008"][0]["set"], "kind": 0, "triggers[0].event": 70, "triggers[0].scope": 2, "circle_count": 1,
            "circle": 2, "steps[0].effects[0].target": "0x210000",
            **_sel("steps[1].selects[0]", "0x210000", "0x10001", 256)},
    "_note": "Super row 14297#2 given to each called unit: end of turn on RC, face-up Prana <= 1 -> this unit into the soul, "
             ">= 2 -> you may put this unit into the soul", "_close": "exact (g_grants Phoeniciax shape)"}]
# 010 Ilmatar #1: choosing a non-bloom unit does nothing by the text, and the AI always did (1312 completions, steps 1-3 skipped):
# step 0 chooses among your bloom units only (filter 8 = 52)
HAND["G-BT08/010"][1]["set"].update({"steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 8,
                                      "steps[0].selects[0].filter_value": 52})

# ---- 2026-11-21 gfix-sets-a ROUND 2i: 001 Fenrir #1 EXACT as built (gfix-engine-4 vt61: table_ability_can_trigger vetoes your
# rear-guards' PRINTED keyword-69 rows while Fenrir 22671 is your vanguard with GB2, so this row replaces them)
HAND["G-BT08/001"][1]["_close"] = ("exact (vt61 Fenrir veto: printed revelation rows on your RCs do not trigger; shortcut: event 1959 "
                                   "'by Revelation' does not see this row as Revelation)")

# ---- 2026-11-25 g-engine (C2 cleanup, notes/sets/c2_inexact_by_piece_20261125.md) ------------------------------------------
# 021 Verna #1: the 918 count moves to step 1 with filter 913 value 0 ("not one of the cards chosen in select 0"): a step's
# select queries read the chosen lists as they were when the step began, so 913 works from a LATER step (G-FC03/014 shape);
# low 0x1F (same name as the last card chosen in select 0) still reads step 0's choice there
HAND["G-BT08/021"][1]["set"].update({
    "steps": 2, "steps[0].effects_count": 0,
    "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
    **_fx("steps[1].effects[0]", "0x210000", 918, amount=2, amount2=5000, duration=2),
    "steps[1].effects[0].cond_zone": "0x1001f", "steps[1].effects[0].cond_kind": 0, "steps[1].effects[0].cond_count": 0,
    "steps[1].effects[0].cond_filters": 1, "steps[1].effects[0].cond_filter": 913, "steps[1].effects[0].cond_filter_value": 0})
HAND["G-BT08/021"][1].update({
    "_note": "Super row 14474#1 (placed on GC: choose one of your RGs; step 1: shield +5000 per your OTHER unit named as it, "
             "action 918 with filter 913 = not the chosen one)",
    "_close": "exact (918 + filter 913 in a later step, G test engine)"})
# 030 Elsie #2: one step, deck top N to GC with N = number 956 (the cards this ability put into the drop, gc1.c gfix round 2):
# the exe resolves a deck-top target's target_number through resolve_number (zone_high_resolve 0x1400b8de9), g-engine P1
HAND["G-BT08/030"][2]["set"].update({
    "steps": 2, "steps[1].conditions[0].count": 1, "steps[1].conditions[0].count_compare": 1,
    "steps[1].effects[0].target_number": 956})
HAND["G-BT08/030"][2].update({
    "_note": "Super row 14483#2: soul cards to the drop (select 0, action 20); if one or more: reveal deck top 956 (cards put into "
             "the drop by this ability) and call them to GC (136)",
    "_close": "exact (target_number 956 through resolve_number, G test engine)"})
# g-engine P1 (G test engine): 095 Compost #0 = ONE draw step, 918 stat 5 (draw) x your rear-guards named as this unit (0x30055)
HAND["G-BT08/095"][0]["set"].update({
    "steps": 2, **_fx("steps[1].effects[0]", 1, 918, amount=5, amount2=1), "steps[1].effects[0].cond_zone": "0x30055",
    "steps[1].effects[0].cond_kind": 0, "steps[1].effects[0].cond_count": 0})
HAND["G-BT08/095"][0].update({"_note": "Super row 14547#0 (VC/RC hit a vanguard, Arboros vanguard, may CB2): draw 1 per your rear-guard "
                                       "with this unit's name (918 stat 5 on 0x30055, g-engine P1)",
                              "_close": "exact (918 draw, G test engine)"})
# g-engine P1: 025 Estelle #1 = ONE reveal + call, target_number 959 (number 959 = what step 1's condition 0 finds: your other
# Jewel Knight units, 0x10006 part 192); the exe sends a deck-top target_number through resolve_number
HAND["G-BT08/025"][1]["set"].update({"steps": 2, "steps[1].conditions[0].count": 1, "steps[1].conditions[0].count_compare": 1,
                                     "steps[1].effects[0].target_number": 959})
HAND["G-BT08/025"][1].update({"_note": "Super row 14478#1: deck top N to GC, N = your other Jewel Knight units (number 959 = step 1's "
                                       "condition 0 count; reveal N, call them)",
                              "_close": "exact (number 959 as target_number, G test engine)"})
# g-engine P4 (G test engine filter 918 = the resolving ability is YOUR row with header keyword `value`; 28 = magia), read when
# event 140 (this unit is placed on RC from the soul: only an ability does that) is matched:
# 080 Dualhorn #1: its trigger needs the magia placement
HAND["G-BT08/080"][1]["set"].update({"triggers[0].filters": 1, "triggers[0].filter": 918, "triggers[0].filter_value": 28})
HAND["G-BT08/080"][1]["_close"] = "exact (trigger filter 918 = placed by your magia row, G test engine)"
# 037 Mireille #1 / 082 Tumbler #0: the printed row keeps the first part; the "Then, if placed by your magia ability" part is a
# hidden copy of the row on the same event with filter 918 / 28 (two abilities on one trigger: same result, the order is yours)
for _c, _i, _from, _fx1 in (("G-BT08/037", 1, "super:14490#1", None),
                            ("G-BT08/082", 0, "super:14534#0", {"steps[0].effects[0].action": 88, "steps[0].effects[0].amount": 1,
                                                               "steps[0].effects[0].target": "0x210000",
                                                               "steps[0].effects[0].duration": 1})):
    _base = dict(HAND[_c][_i]["set"])
    HAND[_c][_i]["set"].update({"steps[0].effects_count": 1})
    HAND[_c][_i]["_close"] = "exact (the magia half is a hidden row with trigger filter 918, G test engine)"
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [{"from": _from,
        "set": {**_base, "steps[0].effects_count": 1, **(_fx1 or {}),
                "triggers[0].filters": 1, "triggers[0].filter": 918, "triggers[0].filter_value": 28},
        "_note": f"g-engine P4: the 'if placed due to your magia ability' half of {_c} #{_i} (trigger filter 918 / 28)",
        "_close": "exact (trigger filter 918, G test engine)"}]

# 2026-11-26 c3-builder-b (commander's chooser round): the Super's "any number" selects (number -65535) had no chooser 256,
# so they took EVERY card (G-BT10 Engorge finding): 030 #2 "choose any number of cards from your soul, put them into your
# drop zone" dumped the WHOLE soul (top priority); 006 hidden row #2 "choose any number of locked cards, they cannot be
# unlocked" (S04 #2 follows via make_sp). Probe c3b_chooser_round_probe.py: partial soul choice
HAND["G-BT08/030"][2] = {**HAND["G-BT08/030"][2],
                         "set": {**HAND["G-BT08/030"][2]["set"], "steps[0].selects[0].chooser": 256},
                         "_close": HAND["G-BT08/030"][2].get("_close", "exact") + "; chooser 256: the player picks how many soul cards"}
HIDDEN["G-BT08/006"][0] = {**HIDDEN["G-BT08/006"][0],
                           "set": {**HIDDEN["G-BT08/006"][0].get("set", {}), "steps[0].selects[0].chooser": 256},
                           "_close": "exact (bt17.c 906; chooser 256 on the 'any number' locked-card select, 2026-11-26)"}

# g-gaps-6 2026-11-30 (never_fired list): 005 #1 Urth "until end of turn, this unit gets '{ACT}(VC):[SB6] +10000 / crit +1
# until end of turn'" kept the Super's action 25 (= OUR delayed end-of-battle row): nothing was given. Ours: action 363 (status
# 154 AppendStartupAbility, the retail "gets an ACT" shape: BT06/059, BT07/102, G-BT04/035 Balih) gives hidden row 2 (kept
# kind 0 with its SB6 cost, as retail) to this unit until end of turn. S03 follows via make_sp.
# Forced test vgsim tests/test_g_gaps6_urth_20261130.py.
HAND["G-BT08/005"][1] = {**HAND["G-BT08/005"][1],
                         "set": {**HAND["G-BT08/005"][1]["set"], "steps[1].effects[0].action": 363,
                                 "steps[1].effects[0].target": "0x210000", "steps[1].effects[0].amount": 2,
                                 "steps[1].effects[0].duration": 1},
                         "_close": "exact (action 363 gives the ACT row 2 until end of turn; g-gaps-6 forced test)"}

# card-fixer 2026-12-03 (vgsim lead 2; user replay 20261203-085259 #87-#90 on 1.8.41-T: Kotonoha did not fire when Leyding went to
# the soul): the installed engine has no events 1958 / 1959 (bench_genginee gc1.c gfix E4 is built only with GC1_SOUL_EVENTS_ON,
# never in a vt), so these rows never triggered. They move to the game's own FightActPutSoul events (fire_event_source: the
# trigger filters test the SOURCE card, vgsim Engine._put_soul_events).
# 222 = your card is put into your soul by your card's ability (to the owner's cards; retail DZ-BT02/047#1); the 959 rows "by
# your revelation ability" = 222 + trigger filter 8 keyword 69 on the source (our revelation rows carry keyword 69)
def _to222(e, reveal):
    s = {**e["set"], "triggers[0].event": 222}
    if reveal:
        s.update({"triggers[0].filters": 1, "triggers[0].filter": 8, "triggers[0].filter_value": 69})
    return {**e, "set": s, "_close": "INEXACT: retail 222 = put into your soul by your card's ability or cost (a ride's old vanguard may not count)"
            + ("; 'by your revelation ability' = by a card that has a revelation row" if reveal else "")}
for _c in ("G-BT08/056", "G-BT08/057"):
    HAND[_c][1] = _to222(HAND[_c][1], False)
for _c in ("G-BT08/014", "G-BT08/056", "G-BT08/057"):
    HIDDEN[_c] = [_to222(_e, _e["set"]["triggers[0].event"] == 1959)
                  if isinstance(_e, dict) and _e.get("set", {}).get("triggers[0].event") in (1958, 1959) else _e for _e in HIDDEN[_c]]
# card-fixer 2026-12-03 (vgsim lead 2 filter-pair guard): 091 call target pair 2 (Super filter 9) past target_filters = 0; the game
# ignores it, the select already tests the same grade -> cleared (no change in game)
HAND["G-BT08/091"][0]["set"].update({"steps[1].effects[0].target_filter2": 0, "steps[1].effects[0].target_filter2_value": 0})

# 2026-12-09 (vgsim delayed-self-move): 083 Novelty Introductor #0 puts itself into soul as cost and calls from soul; Super's
# action 65 held #1 on this card (0x230000), which already left RC (lost in game). Grant #1 onto the called unit (0x6b0000)
# with event 70 scope 2 on RC acting on "this unit" (0x210000), matching g_grants / time_leap grant=True.
HAND["G-BT08/083"][0] = {**HAND["G-BT08/083"][0],
                         "set": {**HAND["G-BT08/083"][0].get("set", {}),
                                 "steps[0].effects[1].action": 88, "steps[0].effects[1].target": "0x6b0000",
                                 "steps[0].effects[1].duration": 1},
                         "_note": HAND["G-BT08/083"][0].get("_note", "") + "; grant #1 to called unit (88 on 0x6b0000)",
                         "_close": "exact (action 88 grants EOT soul-put to called unit; self moved as cost)"}
HIDDEN["G-BT08/083"][0] = {**HIDDEN["G-BT08/083"][0],
                           "set": {**HIDDEN["G-BT08/083"][0].get("set", {}),
                                   "kind": 0, "circle_count": 1, "circle": 2,
                                   "triggers[0].event": 70, "triggers[0].scope": 2,
                                   "steps[0].effects[0].target": "0x210000"},
                           "_note": HIDDEN["G-BT08/083"][0].get("_note", "") + "; granted EOT row on RC acting on self (0x210000)",
                           "_close": "exact"}
