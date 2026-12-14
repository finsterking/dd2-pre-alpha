"""Hand encodings for G-BT05 Generation Stride (Mar 2015) in mod vintage_g_bt05 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT05/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _magus(key, para):
    """'declare a card name, and reveal the top card of your deck. If the revealed card is the card you declared, ...': the Super
    row's step 0 (condition / cost) + the declaration as EB07 encodes it (sets/eb07 declare_steps / declare_set: retail
    BT04/039#0 step 0 + BT06/004#0 step 1, our conditions 1050 / 1051 + action 520, engine declare.c) + their 'if right' step
    (their condition 801 -> our 1052). Any card name may be declared (EB07's clan filter left out). 2026-11-17: steps were
    copied from EB07/004 itself before, but build sources can only be retail or Super rows."""
    def cond_only(step, kind):
        return {f"steps[{step}].conditions_count": 1, f"steps[{step}].conditions[0].kind": kind,
                **{f"steps[{step}].conditions[0].{k}": 0 for k in ("zone", "filters", "filter", "filter_value", "count",
                                                                   "count_compare")}}
    return {para: {"from": f"super:{key}", "steps": {"1": "BT04/039#0:0", "2": "BT06/004#0:1", "3": f"super:{key}:1"},
                   "clear": ["steps[0].effects[0]", "steps[0].effects[1]"],
                   "set": {"steps": 4, "steps[0].effects_count": 0, **cond_only(1, 1050), **cond_only(2, 1051),
                           "steps[1].selects[0].filters": 0, "steps[1].selects[0].filter": 0,
                           "steps[1].selects[0].filter_value": 0, "steps[1].selects[0].number": "0x10001",
                           "steps[1].selects[0].chooser": 0, "steps[1].effects_count": 1,
                           "steps[1].effects[0].action": 520, "steps[1].effects[0].target": "0x1b0000",
                           "steps[1].effects[0].amount": 0, "steps[3].conditions[0].kind": 1052,
                           "steps[3].conditions[0].zone": 0, "steps[3].conditions[0].step": 0},
                   "_note": f"Super row {key} with the EB07 declaration (declare.c 1050 / 520 / 1051); right = condition 1052"}}


OWN = {
    "G-BT05/046": _magus("7578#0", 0),   # Ring Magus: CB1, right: to hand + 3000
    "G-BT05/048": _magus("7580#0", 0),   # Rhombus Magus: right: +5000
    "G-BT05/050": _magus("7582#0", 0),   # Octagon Magus: on GC, right: shield +10000
    "G-BT05/051": _magus("7583#0", 0),   # Cone Magus: right: CC2
    "G-BT05/053": _magus("7585#1", 1),   # Semilunar Magus: right: may [soul this] draw 2
}


# ---- 2026-11-17: Time Leap + the Super sub-events (notes/sets/g_keywords_basics.md) ----------------------------------
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

# Time Leap: {code: (paragraph, Super key, hidden index of the end-of-turn row, pick zone or None)}
_TL = {"G-BT05/010": (0, "7542#0", 1, None),          # choose your other rear-guard
       "G-BT05/042": (0, "7574#0", 2, "0x210000"),    # this unit
       "G-BT05/043": (0, "7575#0", 2, "0x210000"),    # this unit
       "G-BT05/093": (0, "8142#0", 2, None),          # choose your other rear-guard (VC)
       "G-BT05/101": (1, "8150#1", 2, "0x2e0000")}    # "that unit" = the event card
_GRANT = {"G-BT05/101"}   # its cost puts this unit into the soul: a row held on it is lost (2026-11-18): given to the called unit
OWN.update({code: {para: time_leap(key, h, pick=pick, grant=code in _GRANT)[0]} for code, (para, key, h, pick) in _TL.items()})
TL_HIDDEN = {code: [time_leap(key, h, pick=pick, grant=code in _GRANT)[1]] for code, (para, key, h, pick) in _TL.items()}
# 101 Tick Tock Worker: Super sub-event 7 "at the end of the battle that your OTHER rear-guard attacked" = the game's 318
# (end of the battle your rear-guard attacked) + marker 0x103 (another card than this one)
OWN["G-BT05/101"][1]["set"].update({"triggers[0].event": "0x103013e", "triggers[0].scope": 0, "triggers[0].grade": 0,
                                    "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0})
OWN["G-BT05/101"][1]["_note"] += "; event 318 + 0x103 (your other rear-guard's battle ended)"
# 041 Kug-Bau #1 grants row #2 (their action 88 amount 2): #2 = "time leap this unit" at the end of its battle against a
# vanguard (their event 123), #3 = its end-of-turn row
_kb_main, _kb_delayed = time_leap("7573#2", 3, pick="0x210000", grant=True)   # 2026-11-21: G-TD06/002 shape (granted TL row gives the called unit its own end-of-turn row)
TL_HIDDEN["G-BT05/041"] = [_kb_main, _kb_delayed]


def _event(key, events, note, filt=None):
    """a Super sub-event row on our event(s): their trigger(s) replaced, filters cleared (or `filt` on trigger 0)"""
    s = {"triggers[0].join": len(events) if len(events) > 1 else 1}
    for i, ev in enumerate(events):
        s.update({f"triggers[{i}].event": ev, f"triggers[{i}].scope": 0, f"triggers[{i}].grade": 0,
                  f"triggers[{i}].filters": 0, f"triggers[{i}].filter": 0, f"triggers[{i}].filter_value": 0})
        if i:
            s[f"triggers[{i}].join"] = 2
    if filt:
        s.update({"triggers[0].filters": 1, "triggers[0].filter": filt[0], "triggers[0].filter_value": filt[1]})
    return {"from": f"super:{key}", "set": s, "_note": f"Super row {key} on {note}"}


OWN.update({
    # sub 14 "your unit is placed on VC or RC, or a card is put into your trigger zone": 42 your vanguard placed, 52 your
    # unit placed on RC, 104 your drive check reveals a card; the damage check (560, dzbt11_e3.c) on hidden row #2
    "G-BT05/004": {1: _event("7536#1", [42, 52, 104], "events 42 / 52 / 104 (+ hidden #2 on 560 damage check)")},
    # sub 18 "at the beginning of your opponent's main phase" = event 919 (gc1.c, test)
    "G-BT05/033": {0: _event("7565#0", [919], "event 919 (gc1.c: the opponent's main phase begins)")},
    # sub 17 "when another rear-guard is locked" = event 918 (gc1.c, test: any rear-guard locked) + 0x103 (another card)
    "G-BT05/035": {0: _event("7567#0", ["0x1030396"], "event 918 + 0x103 (another rear-guard locked)")},
    # sub 5 "when your other rear-guard is put into your soul" = 916 (otherev.c E16, test: your rear-guard into your soul, any
    # cause) + 0x103 (another card than this); was 427 + 0x103 + filter 908 0x7C (427 = only by your card's ability)
    "G-BT05/088": {1: _event("8137#1", ["0x1030394"], "event 916 + 0x103 (otherev.c E16: your other rear-guard into your soul, any cause)")},
    # sub 4 "when this card is put into your soul": 212 (from the deck: soul charge) + 264 (from RC or hand)
    "G-BT05/090": {0: _event("8139#0", [212, 264], "events 212 / 264 (this card into soul from deck / RC / hand)")},
})
for _c in ("G-BT05/004", "G-BT05/033", "G-BT05/035", "G-BT05/088", "G-BT05/090"):
    _e = next(iter(OWN[_c].values()))
    _e["_close"] = "exact: " + _e["_note"] if _c in ("G-BT05/033", "G-BT05/035", "G-BT05/088") else "INEXACT: " + _e["_note"]
# 2026-11-25 c2-checker probe (c2_bt05_a_probe.py): Globe Magus #1/#2 fire once each on its Stride, a call, a drive check, a damage
# check; not for an RC -> RC move, the opponent's call, or a non-Magus heart (no look). G era: only checks fill the trigger zone
OWN["G-BT05/004"][1]["_close"] = "exact (events 42 / 52 / 104 + hidden 560; probe c2_bt05_a_probe.py 2026-11-25)"
_GLOBE_DAMAGE = _event("7536#1", [560], "event 560 (your damage check revealed a card): Globe Magus's trigger zone, damage")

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


# ---- 2026-11-17: the rest of the flagged rows -------------------------------------------------------------------------
OWN.update({
    # 086 Leslie: "your card named Alice is put into your soul from RC" = 088's sub 5 mapping + filter 1 Alice (by name)
    # 2026-11-25 c2-checker: event 916 (otherev.c E16: your rear-guard into your soul from RC, any cause) + filter 1 = same name
    # as Alice (BT03/003); was 427 + 0x103 + filter 908 0x7C (427 = only by your card's ability)
    "G-BT05/086": {0: merge(_event("8135#0", [916], "event 916 (otherev.c E16: your rear-guard into your soul, any cause) + filter 1 Alice",
                                   filt=(1, 15402)),
                            {"set": {"triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
                                     **{f"triggers[1].{k}": 0 for k in ("join", "scope", "event", "grade", "filters", "filter",
                                                                        "filter_value", "filter2", "filter2_value")}},
                             "_close": "exact (E16 event 916 + filter 1 Alice name, probe c2_bt05_a_probe.py)"})},
    # 085 Colette: "if the card put into your soul with this effect has Silver Thorn" = kind 5 on zone 0x580001 (zone high 0x58
    # = the cards this ability put into soul, target_collect case 88, result type 0xE that Soul Charge writes)
    "G-BT05/085": {0: {"from": "super:8134#0",
                       "set": {"steps[1].conditions[0].kind": 5, "steps[1].conditions[0].zone": "0x580001",
                               "steps[1].conditions[0].subject_value": 0, "steps[1].conditions[0].count": 0,
                               "steps[1].conditions[0].count_compare": 0, "steps[1].conditions[0].grade": 0},
                       "_note": "Super row 8134#0, step 1 'the soul-charged card has Silver Thorn' = kind 5 on 0x580001 + part filter",
                       "_close": "exact"}},
    # 040 Fiery March: their 914 "cannot call cards with that grade from hand to GC" = retail action 101 (D-BT03/024), which
    # reads select 0's card (the one put on the bottom of the deck), until end of that battle
    "G-BT05/040": {1: {"from": "super:7572#1",
                       "set": {"steps[0].effects[1].action": 101, "steps[0].effects[1].amount2": 0, "steps[0].effects[1].duration": 2},
                       "_note": "Super row 7572#1 with their 914 -> retail action 101 (D-BT03/024: no GC calls of select 0's grade)",
                       "_close": "INEXACT: action 101's grade read point / duration 2 not checked in game (vgsim models it)"}},
    # 029 One Strike Two Hits: "choose up to one each of the vanguard and a rear-guard, battle both" = BT16/006's way: choose up
    # to one opponent's rear-guard now, slot 3 notes this unit (909), status 513 on it (501): this unit's attacks also battle it
    "G-BT05/029": {0: {"from": "super:7561#0",
                       "entries": {"steps[0].selects[0]": "D-SS09/001#0:steps[0].selects[0]"},
                       "set": {"steps[0].selects_count": 1, **at("steps[0].selects[0]", zone="0x3000e", number="0x10001", chooser=256),
                               "steps[0].effects_count": 3,
                               **at("steps[0].effects[1]", target="0x210000", action=909, amount=3, duration=0),
                               **at("steps[0].effects[2]", target="0x1b0000", action=501, amount=0, duration=1)},
                       "_note": "Super row 7561#0 (+2000), their granted 924 row -> BT16/006's slot 909 + status 513 (action 501): "
                                "up to one opponent's rear-guard chosen at the ACT is also battled by this unit's attacks this turn",
                       "_close": "INEXACT: the rear-guard is chosen when the ACT resolves, not at the attack; an attack on a "
                                 "rear-guard also battles it (two rear-guards)"}},
    # 007 Chaos Universe: "your opponent chooses a hand card, puts it on an open RC face down as a locked card" = BT15/031's
    # way: the opponent picks the card (chooser 1), action 902 (put, no placement events) + action 4, then lock 0x1F0000
    "G-BT05/007": {1: {"from": "super:7539#1",
                       "steps": {"2": "super:7539#1:2", "3": "super:7539#1:2"},
                       "entries": {"steps[1].selects[0]": "D-SS09/001#0:steps[1].selects[0]",
                                   "steps[1].effects[1]": "D-SS09/001#0:steps[1].effects[0]"},
                       "set": {"steps": 4, "steps[1].selects_count": 1,
                               **at("steps[1].selects[0]", zone="0x40001", number="0x10002", chooser=1),   # chooser 1 reads the zone from the chooser's side
                               "steps[1].effects_count": 2,
                               **at("steps[1].effects[0]", target="0x1b0000", action=902, amount=0, duration=0),
                               "steps[2].conditions_count": 0, "steps[2].selects_count": 0,
                               "steps[2].effects[0].target": "0x1f0000"},
                       "_note": "Super row 7539#1: step 1 (heart Chaos) = the opponent chooses up to one hand card (chooser 1), "
                                "902 + call; step 2 locks the unit this ability called (0x1F0000); step 3 = their G zone 2+ lock",
                       "_close": "INEXACT: the opponent picks the RC (not 'one of your opponent's open RC' you choose)"}},
})
HIDDEN_OWN = {
    # 016 Arrester Messiah's granted row (#0 grants hidden row 1): [lock this unit] end of its battle vs a vanguard: up to one
    # rear-guard in ANY fighter's back row (zone low 0x15 = both players, filter 907 0x64 = BC / BL / BR), lock it
    "G-BT05/016": [{"from": "super:7548#1",
                    "set": {"steps[0].effects_count": 0,
                            **at("steps[1].selects[0]", zone="0x30015", filters=1, filter=907, filter_value=0x64, number="0x10001", chooser=256)},
                    "_note": "Super row 7548#1 without their 905 marker step: both players' back row (0x30015 + filter 907 0x64), lock",
                    "_close": "exact"}],
}

# 2026-11-21 gfix-sets-a: the printed rows keep their grants now that the granted rows are built (the importer had cleared
# them because the Super hidden rows were flagged)
OWN["G-BT05/041"] = {**OWN.get("G-BT05/041", {}), 1: {"from": "super:7573#1",
    "_note": "Super row 7573#1: [CB1 & SB1] placed on VC, up to one of your rear-guards gets row #2 (Time Leap at the end of its "
             "battle vs a vanguard, time_leap.py grant: #3 = the called unit's end-of-turn row) until end of turn",
    "_close": "exact (time_leap.py grant, as G-TD06/002)"}}
OWN["G-BT05/016"] = {**OWN.get("G-BT05/016", {}), 0: {"from": "super:7548#0",
    "_note": "Super row 7548#0: GB1 placed on RC with a grade 3+ Messiah vanguard: +2000 and row #1 ([lock this unit, cost 34] "
             "end of its battle vs a vanguard: lock up to one back-row rear-guard of either fighter) until end of turn",
    "_close": "exact"}}
OWN["G-BT05/005"] = {**OWN.get("G-BT05/005", {}), 1: {"from": "super:7537#1",
    "_note": "Super row 7537#1: [a face-down VOLTAGE face up] grants #2 (hit: opponent retires one, bind up to two from their "
             "drop) and #3 (CONT GB3 during your turn: front row +3000 per card in the opponent's bind zone, action 918) EOT",
    "_close": "exact (918 CONT, G test engine)"}}
# 005 #3 (Super 7537#3, skipped by the importer: their 912 CONT): GB3 = keyword 31, their cond 699 dropped; 912 -> 918
# (stat x amount2 per card in cond_zone 0x9000e = the opponent's bind zone), target 0xc0007 = your front row units
HIDDEN_OWN["G-BT05/005"] = [{"from": "super:7537#3",
    "set": {"keyword": 31, "steps[0].conditions_count": 0, "steps[0].effects[0].action": 918, "steps[0].effects[0].cond_kind": 0},
    "_note": "Super row 7537#3: CONT VC GB3 (keyword 31) during your turn (duration 0x80000), front row +3000 per card in the "
             "opponent's bind zone via action 918 (G test engine)", "_close": "exact (918 CONT, G test engine)"}]

# 2026-11-21 gfix-sets-a: LB4 enablers work by card id in the engine (bt17.c g_bt17_lb_ids, shipped 10.6.150 / 10.6.158) and
# vgsim (LB4_ENABLERS_150 / _158); the row itself only carries the text
LB4_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0},
           "_note": "LB4 enabler by card id: engine bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS (the row is a text row)",
           "_close": "exact (bt17.c g_bt17_lb_ids by card id)"}
OWN.update({c: {**OWN.get(c, {}), 0: dict(LB4_ROW)} for c in ('G-BT05/084',)})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
_sys_g = __import__("sys"); _sys_g.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from g_grants import apply_grants  # noqa: E402   end-of-turn parts given to the called units (2026-11-18)
apply_grants(HAND, HIDDEN)
# 037 Flying Peryton #0: their place 43 (Super-only) = "a RC in the same column as this unit" = exe place 3 (2026-11-18)
HAND["G-BT05/037"][0] = _with_remaps({"x": {0: {"from": "super:7569#0", "set": {"steps[1].selects[0].place": 3},
                                                  "_note": "Super row 7569#0 with exe place 3 (same column) for their place 43",
                                                  "_close": "exact"}}})["x"][0]
for _c, _rows in TL_HIDDEN.items():
    HIDDEN[_c] = HIDDEN.get(_c, []) + _rows
HIDDEN["G-BT05/004"] = HIDDEN.get("G-BT05/004", []) + [_with_remaps({"x": {0: _GLOBE_DAMAGE}})["x"][0]]
for _c, _rows in HIDDEN_OWN.items():
    HIDDEN[_c] = HIDDEN.get(_c, []) + [_with_remaps({"x": {0: r}})["x"][0] for r in _rows]
STATS = {}

# 2026-11-21 gfix-sets-a: named waits / conditional claims (labels only, the rows are unchanged)
HAND['G-BT05/007'][1] = {**HAND['G-BT05/007'][1], "_close": "INEXACT until E10 (gfix-engine: facedown.c action 902 on an opponent's deck-top select): the opponent picks the RC"}
HAND['G-BT05/041'][1] = {**HAND['G-BT05/041'][1], "_close": 'exact (time_leap.py grant; nested path proven by gfix-checker kugbau_probe, BT05 0.1.4 CLEAN 2026-11-21)'}

# ---- 2026-11-21 gfix-sets-a ROUND 2 (coordinator: no card stays text only) ----------------------------------------------
# 095 Lost City #0 (GB1, intercepts, may CB1): up to one of the opponent's attacking rear-guards (Super select) to their deck (41);
# step 1 = D-PR/676#0 step 1 on zone low 0xEE (G test engine B12: the opponent's cards, grade == the chosen card's - 1, deck high 5,
# chooser 257 = the opponent picks, up to one) called, their deck shuffled (12 target 14), the G-BT07/010 Chronofang Tiger shape
HAND["G-BT05/095"] = {**HAND.get("G-BT05/095", {}), 0: _with_remaps({"G-BT05/095": {0: {"from": "super:8144#0",
    "steps": {"1": "D-PR/676#0:1"},
    "set": {"steps": 2, "steps[0].effects[0].action": 41, "steps[0].effects[0].amount": 0, "steps[0].effects[0].amount2": 0,
            "steps[1].conditions_count": 0, "steps[1].selects[0].zone": "0x500ee", "steps[1].selects[0].chooser": 257,
            "steps[1].effects_count": 2, **at("steps[1].effects[1]", action=12, target=14, amount=0, duration=0)},
    "_note": "Super row 8144#0 (their 904) -> attacker to the opponent's deck (41) + the opponent calls up to one card a grade "
             "lower from their deck (0xEE, D-PR/676#0 step 1), shuffles (G-BT07/010 shape)",
    "_close": "exact (G test engine zone low 0xEE)"}}})["G-BT05/095"][0]}

# ---- 2026-11-21 gfix-sets-a ROUND 2b: SR02 Pentagonal Magus #0 = the promos session's PR/0080EN #0 (vintage_pr 0.1.1, E-P1
# withdrawn: engine declare.c 1050 / 520 / 1051 / 1052 as EB07/004). Its frame Super 2672#0 is not in this set's Super table:
# the same header from retail BT09/002#0 (VC, LB, attacks a vanguard; LB5 -> 4), steps 1-2 as PR/0080EN, step 3 = +5000 / +1 EOB
_OTT = 3
HAND["G-BT05/SR02"] = {**HAND.get("G-BT05/SR02", {}), 0: {"from": "BT09/002#0",
    "steps": {"1": "BT04/039#0:0", "2": "BT06/004#0:1", "3": "BT09/002#0:0"},
    "set": {"active_value": 4, "steps": 4, "steps[0].costs_count": 0, "steps[0].effects_count": 0,
            **at("steps[1]", conditions_count=1), **at("steps[1].conditions[0]", kind=1050, zone=0, **NOF, count=0, count_compare=0),
            **at("steps[2]", conditions_count=1), **at("steps[2].conditions[0]", kind=1051, zone=0, **NOF, count=0, count_compare=0),
            **at("steps[1].selects[0]", filters=1, filter=16, filter_value=_OTT, number="0x10001", chooser=0),
            "steps[1].effects_count": 1, **at("steps[1].effects[0]", action=520, target="0x1b0000", amount=0),
            "steps[3].costs_count": 0, **at("steps[3]", conditions_count=1),
            **at("steps[3].conditions[0]", kind=1052, zone=0, **NOF, count=0, count_compare=0),
            **at("steps[3].effects[1]", target="0x210000", action=3, amount=1, amount2=0, duration=2)},
    "_note": "= vintage_pr PR/0080EN #0 (promos session, checked CLEAN): LB4 attacks a VG, declare an Oracle Think Tank card "
             "(declare.c 1050 + 520), reveal the top (1051), right (1052) -> +5000 / +1 until end of that battle",
    "_close": "exact in play (as PR/0080EN: the declaration picks an Oracle Think Tank card of your deck)"}}

# ---- 2026-11-21 gfix-sets-a ROUND 2c: 044 Dogetts #0 = the G test engine's Legion cost trim (gfix-engine-2, gc1.c, C build 15:17:
# while a Dogetts, id 22044, is on an RC, Legion costs become 'four grade 2+ drop cards to the deck top in any order'); the row
# itself stays a no-effect marker
HAND["G-BT05/044"][0] = {"from": "D-BT05/039#1", "set": {"keyword": 0},
    "_note": "no row: the Legion cost change is engine code (gc1.c cost trim keyed on card id 22044)",
    "_close": "exact by card id (G test engine gc1.c Legion cost trim, gfix-engine-2 2026-11-21)"}

# ---- 2026-11-21 gfix-sets-a ROUND 2i: 044 Dogetts EXACT (gfix-engine-4 vt61: gc1_dogetts_cost_setup rewrites the Legion pay kind
# 0xC -> 0xB = grade 2+ AND deck top in the chosen order); the marker row is unchanged
HAND["G-BT05/044"][0]["_close"] = "exact by card id (G test engine gc1.c Legion cost: grade 2+ to the deck top, gfix-engine-4 vt61)"

# ---- 2026-11-25 c2-checker: 054 #1 Oracle "put the rest into your hand" = only the revealed cards NOT chosen by the opponent
# (filter 913 on s2's hand effect = not in select 0, which s1's opponent pick fills); before, the 2 dropped cards came back too
_r054 = HAND["G-BT05/054"][1]
HAND["G-BT05/054"][1] = {**_r054, "set": {**_r054.get("set", {}), "steps[2].effects[0].target_filters": 1,
                                         "steps[2].effects[0].target_filter": 913,
                                         "steps[2].effects[0].target_filter_value": 0},
                         "_close": "INEXACT: exe applying filter 913 on the revealed list 0x1E is unverified (vgsim_shapes UNSEEN); vgsim: 2 drop / 1 hand (probe c2_bt05_a_probe.py)"}

# ---- 2026-11-26 g-engine P7 (G test engine, own flag GC1_P7; commander: P7 rows are g-engine's) ------------------------------
# 007 Chaos Universe #1 step 1: YOU choose your opponent's open RC (select 0: mode 0x15 on zone 0xE = the opponent's RCs, place 1 =
# open; INFERRED that the exe's circle request honours the place, no retail mode-0x15 row sets one), then your OPPONENT chooses the
# hand card (select 1: D-SS09/001's shape, chooser 1) and calls it with select place 39 = the open RC chosen earlier in this
# ability (gc1.c GC1_P7, e2_chosen_circle); 902 puts it face down without placement events, step 2 locks it (0x1F0000).
_e007 = HAND['G-BT05/007'][1]
_e007["entries"] = {"steps[1].selects[1]": "D-SS09/001#0:steps[1].selects[0]", "steps[1].effects[1]": "D-SS09/001#0:steps[1].effects[0]"}
_e007["set"].update({
    "steps[1].selects_count": 2,
    **at("steps[1].selects[0]", index=0, zone="0xe", number="0x10015", chooser=0, place=1, filters=0, filter=0, filter_value=0,
         filter2=0, filter2_value=0, grade=0, grade_compare=0, per=0, cond_kind=0, cond_zone=0, cond_count=0),
    "steps[1].selects[1].index": 1, "steps[1].selects[1].zone": "0x40001", "steps[1].selects[1].number": "0x10002",
    "steps[1].selects[1].chooser": 1, "steps[1].selects[1].place": 39,
    "steps[1].effects[0].target": "0x1c0000", "steps[1].effects[1].target": "0x1c0000"})
for _k in ("steps[1].selects[0].zone", "steps[1].selects[0].number", "steps[1].selects[0].chooser"):
    pass
_e007["_note"] = ("Super row 7539#1: step 1 (heart Chaos): you choose one of your opponent's open RCs (mode 0x15, place 1), your opponent "
                  "chooses a hand card (chooser 1) called with place 39 (that RC, GC1_P7) face down (902); step 2 locks it (0x1F0000); "
                  "step 3 = their G zone 2+ lock")
_e007["_close"] = ("INEXACT (P7, GC1_P7 test engine): exact as designed; in-game only: whether the exe's RC request keeps place 1 "
                   "(open RCs) - if not, an occupied RC can be picked and then nothing is called")

# 2026-11-26 c3-builder-b (commander's chooser round): 001 #1 "choose any number of locked cards, unlock them": the Super's
# "any number" select (number -65535) had no chooser 256, so EVERY locked card was unlocked (G-BT10 Engorge finding)
HAND["G-BT05/001"][1] = {**HAND["G-BT05/001"][1],
                         "set": {**HAND["G-BT05/001"][1].get("set", {}), "steps[0].selects[0].chooser": 256},
                         "_close": "exact (chooser 256 on the 'any number' unlock select, c3-builder-b 2026-11-26)"}
