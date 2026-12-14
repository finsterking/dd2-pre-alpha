"""Hand encodings for G-TCB02 Generation Stride (Mar 2015) in mod vintage_g_tcb02 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-TCB02/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _old_trigger(key, part):
    """printed RR trigger (scan): any vanguard attacks (event 150, no grade) + condition 'a vanguard with <part>' (G-BT07 shape)"""
    return {"from": f"super:{key}", "set": {"triggers[0].event": 150, "triggers[0].grade": 0, "triggers[0].filters": 0,
                                            "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                                            "steps[0].conditions_count": 1,
                                            **at("steps[0].conditions[0]", kind=5, zone="0x20001", filters=1, filter=2,
                                                 filter_value=part, count=0, count_compare=0)},
            "_note": f"Super row {key} (soul this: draw, a vanguard +5000 EOB) on event 150 + vanguard with part {part}",
            "_close": "exact: printed text (scan), any vanguard attacks"}


OWN = {
    # 002 Obtirandus #1 (round 2, gfix-sets-b-2; gfix-engine-3 16:55): their 935 -> the author's action 701 (status 596
    # CannotNormalCall, player-level case 0x1402f6049) on the opponent's player card (0x26000E, as BT08/067's 73) until the end
    # of their next turn (duration 4, DZ-BT02/105); their cond 699 = 2 face-up G cards (importer remap)
    "G-TCB02/002": {1: {"from": "super:31378#1", "set": {"steps[0].effects[0].action": 701, "steps[0].effects[0].amount": 0, "steps[0].effects[0].replace": 0, "steps[0].effects[0].replace_value": 0,
                                                             "steps[0].conditions_count": 0},   # GB2 = keyword 16 (the remap's G-zone-only count is stricter)
                        "_note": "Super row 31378#1 (ACT VC GB2, CB2 + discard 1): their 935 -> the author's action 701 (status 596, bang_e1.c, "
                                 "add-on vt57+: no call to RC of any kind) on the opponent (0x26000E) until end of their next turn (duration 4)",
                        "_close": "exact (author's action 701 / status 596: every call to RC blocked, guards untouched; gfix-engine-3)"}},
    # old-text RR triggers (scans G-TCB02-013EN / 021EN; 017 same print): parts Yasuie 442, Darkface 448, Bigbelly 425
    "G-TCB02/013": {0: _old_trigger("31391#0", 442)},
    "G-TCB02/017": {0: _old_trigger("31394#0", 448)},
    "G-TCB02/021": {0: _old_trigger("31398#0", 425)},
    # Shadowstitch boosters "at the end of the battle that your unit attacked a VANGUARD, if this unit is boosting" = retail
    # event 121 (end of the battle this unit boosted a vanguard, D-BT07/017); their 0x2000002 on 0x25000e dropped (checker:
    # condition 254 on 0x25000e is never true)
    **{c: {i: {"from": f"super:{k}", "set": {"triggers[0].event": 121, "triggers[0].scope": 0,
                                             **at(f"steps[0].conditions[{n}]", kind=0, zone=0, filters=0, filter=0,
                                                  filter_value=0, count=0, count_compare=0)},
               "_note": f"Super row {k} on event 121 (end of the battle this unit boosted a vanguard), their attacked-vanguard "
                        "check dropped", "_close": "exact"}}
       for c, i, k, n in (("G-TCB02/028", 1, "31405#1", 2), ("G-TCB02/049", 0, "31425#0", 1), ("G-TCB02/053", 0, "31428#0", 2))},
    # 064 #0 Makeup Widow: "at the end of each turn" = event 45 (retail D-BT02/086, as G-BT07/056); their 35 is the
    # delayed / given "end of that turn" event (audit 2026-11-19)
    "G-TCB02/064": {0: {"from": "super:14265#0", "set": {"triggers[0].event": 45},
                        "_note": "Super row 14265#0 on event 45 (end of each turn): GB1 + Dark Device, soul this -> CC1, ...",
                        "_close": "exact"}},
    # 058 #0 Machining Cricket: "this unit cannot stand during your next stand phase" = action 146 duration 4 (owner's next
    # stand phase, retail BT01/039 and 33 rows); their 5 never coverage-hit (checker 2026-11-19)
    "G-TCB02/058": {0: {"from": "super:31432#0", "set": {"steps[2].effects[0].duration": 4},
                        "_note": "Super row 31432#0 with step 2 action 146 duration 4", "_close": "exact"}},
    # 025 #1: their 924 "can attack from the back row" = retail action 330 (DZ-BT03/033#1)
    "G-TCB02/025": {1: {"from": "super:31402#1", "set": {"steps[0].effects[0].action": 21, "steps[0].effects[0].amount2": 0},
                        "_note": "Super row 31402#1: grade 4+ Yasuie vanguard -> retail action 21 (status 14, attack from any back RC, D-BT04/013#1)",
                        "_close": "exact"}},
    # 010 #1 Shishiyuzuki: their 905 counter dropped; "same card name as that unit" = deck zone 0x5001f (the card chosen in
    # select 0, BT09/010#1), as G-BT06/059
    "G-TCB02/010": {1: {"from": "super:31388#1", "set": {"steps[0].effects_count": 2, "steps[1].selects[0].zone": "0x5001f"},
                        "_note": "Super row 31388#1: placed on GC in a battle your VC is attacked by the opponent's vanguard "
                                 "(254); up to one RG -> GC, shield +5000 EOB; deck card with its name (0x5001f) -> GC, shuffle",
                        "_close": "exact"}},
    # 005 #1 Aragoto Spark: their sub 1 "your drive check reveals a card with the same name as a unit on your VC / RC" =
    # event 269 (drive check reveals) + condition: the event card (0x2e) has the name of one of your units (low 0xE2,
    # approxfix.c installed)
    # 005 #0 (B13, c2-engine-2 2026-11-19, no engine piece): "same card name as EACH of those units" = live zone low 0xF7
    # (namesel.c: same name as ANY card chosen in select 0) in a LATER step: step 1 = retail BT07/017#1 step 1 with call mode 2
    # (separate RCs) + shuffle + 65 schedules the end-of-turn row #2 (back to hand, _DELAYED below: held by this card, on 0x6b)
    "G-TCB02/005": {0: {"from": "super:31383#0", "steps": {"1": "BT07/017#1:1"},
                        "set": {"steps": 2, "steps[0].effects_count": 0, "steps[1].selects[0].zone": "0x500f7",
                                "steps[1].selects[0].number": "0x30002", "steps[1].effects[0].action": 4,
                                "steps[1].effects_count": 3, "steps[1].effects[2].index": 2,
                                **at("steps[1].effects[2]", action=65, amount=2)},
                        "_note": "Super row 31383#0 (VC end of battle, attack did not hit, GB2, up to three RGs) + step 1 = "
                                 "BT07/017#1 step 1 on 0x500F7: up to three same-name cards called to separate RCs, shuffle, "
                                 "back to hand at end of turn (row 2)",
                        "_close": "INEXACT: no 'one per chosen name' cap (up to three of one name pass), as the engine's 0xF7"},
                    1: {"from": "super:31383#1",
                        "set": {"triggers[0].event": 269, "triggers[0].grade": 0, "triggers[0].filters": 0,
                                "triggers[0].filter": 0, "triggers[0].filter_value": 0, "steps[0].conditions_count": 1,
                                **at("steps[0].conditions[0]", kind=5, zone="0x2e00e2", count=0, count_compare=0)},
                        "_note": "Super row 31383#1 on event 269 + condition 0x2e00e2: may put it on the deck bottom; if "
                                 "you did (28): draw, a unit +4000 EOT",
                        "_close": "exact (zone 0x2e00e2: high 0x2e with our low 0xE2, check in vgsim)"}},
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
# delayed end-of-turn rows (checker 2026-11-19, 587 vgsim crashes): the Super schedules action 65 ONTO the chosen / called units
# and the row acts on 0x21; retail shape = the scheduling card holds the row (65 on 0x210000) and the row acts on "that unit"
# 0x86 (BT02/039 Rue) or "the units this ability called" 0x6b (BT05/012 Midnight Crow; 0x21 not 0x23: G-BT02/033)
_DELAYED = {"G-TCB02/005": (0, "steps[1].effects[2]", "super:31383#2", "0x6b0000"),     # B13 row above
            "G-TCB02/019": (0, "steps[0].effects[1]", "super:31396#2", "0x860000"),
            "G-TCB02/022": (1, "steps[1].effects[2]", "super:31399#2", "0x6b0000"),
            "G-TCB02/044": (0, "steps[1].effects[2]", "super:31420#1", "0x6b0000"),
            # same shape found by the built rows (2026-11-19): 065 onto 0x1b (chosen) -> 0x86, onto 0x6b (called) -> 0x6b
            "G-TCB02/067": (1, "steps[0].effects[1]", 3, "0x860000"),
            "G-TCB02/069": (0, "steps[0].effects[2]", 1, "0x860000"),
            "G-TCB02/011": (1, "steps[2].effects[2]", 3, "0x6b0000"),
            "G-TCB02/048": (0, "steps[0].effects[2]", 1, "0x6b0000")}
_N_PRINTED = {json.loads(_p.read_text(encoding="utf-8"))["code"]:
              sum(1 for a in json.loads(_p.read_text(encoding="utf-8"))["abilities"] if not a.get("_hidden"))
              for _p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json")}
for _c, (_i, _eff, _row, _tgt) in _DELAYED.items():
    _e = HAND[_c][_i]
    _e["set"] = {**_e.get("set", {}), _eff + ".target": "0x210000"}
    _e["_note"] = _e.get("_note", "") + "; delayed row held by this card (65 on 0x210000, retail shape)"
    for _n, _r in enumerate(HIDDEN.get(_c, [])):
        if _r.get("from") == _row or (isinstance(_row, int) and _n == _row - _N_PRINTED[_c]):
            _r["set"] = {**_r.get("set", {}), "steps[0].effects[0].target": _tgt}
            _r["_note"] = _r.get("_note", "") + f"; acts on {_tgt} (retail BT02/039 / BT05/012 shape)"
            _r["_close"] = "exact"
# 2026-12-09 (vgsim delayed-self-move): 045 Dual Weapon retires itself as cost, so 65 held on 0x210000 is lost; grant #1 onto
# the called unit (88 on 0x6b0000) with event 70 scope 2 on RC acting on "this unit" (0x210000).
HAND["G-TCB02/045"][0] = {**HAND["G-TCB02/045"][0],
                          "set": {**HAND["G-TCB02/045"][0].get("set", {}),
                                  "steps[1].effects[2].action": 88, "steps[1].effects[2].target": "0x6b0000",
                                  "steps[1].effects[2].duration": 1},
                          "_note": HAND["G-TCB02/045"][0].get("_note", "") + "; grant #1 to called unit (88 on 0x6b0000)",
                          "_close": "exact (action 88 grants EOT deck-bottom to called unit; self retired as cost)"}
HIDDEN["G-TCB02/045"][0] = {**HIDDEN["G-TCB02/045"][0],
                            "set": {**HIDDEN["G-TCB02/045"][0].get("set", {}),
                                    "kind": 0, "circle_count": 1, "circle": 2,
                                    "triggers[0].event": 70, "triggers[0].scope": 2,
                                    "steps[0].effects[0].target": "0x210000"},
                            "_note": HIDDEN["G-TCB02/045"][0].get("_note", "") + "; granted EOT row on RC acting on self (0x210000)",
                            "_close": "exact"}
# 040 Coiling Duckbill = retail BT08/042 (same text, apply_preview): its #0 grants row 1 = BT08/042#1
HIDDEN["G-TCB02/040"] = [{"from": "BT08/042#1", "_note": "retail BT08/042's granted row (draw when put into drop in your end phase)",
                          "_close": "exact"}]
# ---- 2026-11-21 gfix-sets-b: grants restored + REPEAT/COUNT rows with existing pieces (gfix_engine_groups_20261121.md) ----
# their 909 = run hidden row `amount` once per (cards target finds / amount2) -> 918 (stat x amount2 per counted card, per =
# amount bits 8-15); their 905 = a later select's count -> number 951 (face-up G named as this card) / 954 (all face-up G)
def _rm(code, enc):
    return _with_remaps({code: {1: enc}})[code][1]


def _imp(code, i):
    """the importer's draft of this paragraph without its 'grant cleared' rule (the grant is restored with its hidden row)"""
    e = dict(HAND[code][i])
    e.pop("clear", None)
    return e


def _regrant(code, i, sets=None, note="", close="exact"):
    e = _imp(code, i)
    HAND[code][i] = {**e, "set": {**e.get("set", {}), **(sets or {})}, "_note": e.get("_note", "") + "; " + note,
                     "_close": close}


_STAND_N = {"steps": 1, "steps[0].selects[0].number": (954 << 16) | 1}
_regrant("G-TCB02/008", 1, note="grant of hidden row 2 restored (its 905 step dropped: stand up to number 954 other RGs)")
HIDDEN.setdefault("G-TCB02/008", []).insert(0, {"from": "super:31386#2", "steps": {"0": "super:31386#2:1"}, "set": _STAND_N,
                                                "_note": "Super row 31386#2 (granted: attack hits a VG -> stand up to number "
                                                         "954 = face-up G zone cards of your other RGs, 0x30006)",
                                                "_close": "exact (number 954, G test engine)"})
_regrant("G-TCB02/004", 1, note="grant of hidden row 2 restored")
HIDDEN.setdefault("G-TCB02/004", []).insert(0, {
    "from": "super:31382#2", "steps": {"1": "super:31382#3:0"},
    "set": {"steps": 2, "keyword": 68, "steps[0].conditions[0].kind": 1077, "steps[0].conditions[0].count_compare": 0,
            **at("steps[0].effects[0]", target="0x2e0000", action=174, amount=0, amount2=0),
            "steps[1].selects[0].zone": "0x5007f"},
    "_note": "Super row 31382#2 (granted Shadowstitch: end of the battle your unit attacked a VG (37), not hit (1077), CB1): "
             "their 909 -> remember the attacker (174 on the event card 0x2E) + row 3's search on 0x5007F (same name as the "
             "unit chosen before, BT08/028#1), call, shuffle", "_close": "ok (inferred: event 37's event card = the attacker)"})
_regrant("G-TCB02/046", 0, note="grant of hidden row 1 restored")
HIDDEN.setdefault("G-TCB02/046", []).insert(0, {"from": "super:31422#1",
                                                "set": {"steps[0].effects[0].action": 281, "steps[0].effects[0].amount": 0,
                                                        "steps[0].effects[0].duration": "0x10000"},
                                                "_note": "Super row 31422#1 (granted VC CONT): their 914 -> retail action 281 (BT02/017#0: "
                                                         "no grade 0 to GC in this unit's battle), as G-TCB01/057", "_close": "exact"})
_regrant("G-TCB02/047", 0, note="grant of hidden row 1 restored")
HIDDEN.setdefault("G-TCB02/047", []).insert(0, {"from": "super:31423#1", "set": {"steps[0].effects[0].action": 21,
                                                                                  "steps[0].effects[0].amount2": 0},
                                                "_note": "Super row 31423#1 (granted RC CONT): their 924 -> retail 21 (attack from any back RC, D-BT04/013#1)",
                                                "_close": "exact"})
# 'cannot intercept' = retail action 71 on the chosen unit with duration 4 = until end of the opponent's next turn
# (DZ-BT02/105#0), in place of their grant (18 + hidden row); 'cannot be chosen by its OWNER's effects and costs' (their
# 934) has no piece yet (gfix-engine, gap 1 of 2026-11-21)
_C934 = "INEXACT: 'cannot be chosen by its owner's card effects and costs' (their 934) left out (waiting on gfix-engine)"
_regrant("G-TCB02/035", 1, sets={"steps[0].effects[0].action": 71, "steps[0].effects[0].amount": 0},
         note="their grant of row 3 -> retail action 71 on the chosen RG, duration 4 (DZ-BT02/105#0)", close=_C934)
HAND["G-TCB02/006"][1] = _rm("G-TCB02/006", {"from": "super:31384#1",
                          "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": (951 << 16) | 1,
                                  "steps[1].effects[0].action": 71, "steps[1].effects[0].amount": 0,
                                  **at("steps[1].effects[1]", action=918, cond_kind=0)},
                          "_note": "Super row 31384#1 (Dark Device ACT): up to number 951 (face-up Darkface) opponent's RGs "
                                   "cannot intercept until end of their next turn (71, duration 4, DZ-BT02/105#0); +5000 per "
                                   "chosen (918 on 0x1B); their 905 dropped",
                          "_close": _C934})
# 014 Grysfort: their 909 (row 2 shield +5000 per two rested opponent units) -> 918 shield (2) per 2, rested = filter 912 1
HAND["G-TCB02/014"][1] = _rm("G-TCB02/014", {"from": "super:31392#1",
                          "set": at("steps[0].effects[1]", target="0x210000", target_filters=0, target_filter=0,
                                    target_filter_value=0, action=918, amount=2 | (2 << 8), amount2=5000, duration=2,
                                    cond_zone="0x1000e", cond_filters=1, cond_filter=912, cond_filter_value=1, cond_kind=0),
                          "_note": "Super row 31392#1 (GC in a battle your VG is attacked by the opponent's VG (254), CB1: rest the "
                                   "opponent's back row; shield +5000 per two of their {REST} units: 918 per 2 + filter 912 1)",
                          "_close": "ok (inferred: their zone 0x10010 = the opponent's back row units; 918, filter 912, G test engine)"})
# 018 Ardillo: 'any number' = retail number -65535 (D-BT03/090#0); open RC 3+ = condition 94 (your open RCs >= 3)
HAND["G-TCB02/018"][1] = _rm("G-TCB02/018", {"from": "super:31395#1",
                          "set": at("steps[1].conditions[0]", kind=94, zone=0, grade=0, count=3, count_compare=1),
                          "_note": "Super row 31395#1 (GC: retire any number of your RGs; open RC >= 3 (94) -> shield +10000 EOB)",
                          "_close": "exact"})
# 019 Hammkichi: their 909 (row 3 +4000 per two Hammsuke RGs) -> 918 power per 2 on this unit
HAND["G-TCB02/019"][1] = _rm("G-TCB02/019", {"from": "super:31396#1",
                          "set": at("steps[0].effects[0]", target="0x210000", target_filters=0, target_filter=0,
                                    target_filter_value=0, action=918, amount=1 | (2 << 8), amount2=4000, duration=1,
                                    cond_zone="0x30001", cond_filters=1, cond_filter=2, cond_filter_value=483, cond_kind=0),
                          "_note": "Super row 31396#1 (ACT VC CB1): +4000 per two of your Hammsuke RGs (918 per 2, part 483)",
                          "_close": "exact (918, G test engine)"})
for _c, _src in (("G-TCB02/S05", "G-TCB02/008"), ("G-TCB02/S01", "G-TCB02/004"), ("G-TCB02/S03", "G-TCB02/006"),
                 ("G-TCB02/S09", "G-TCB02/014"), ("G-TCB02/S11", "G-TCB02/018")):
    if _c in HAND:          # SP prints: same rows as their base (make_sp copies at build time; keep the drafts in step)
        HAND[_c] = dict(HAND[_src])
        HIDDEN[_c] = list(HIDDEN.get(_src, []))
# 001 #1 Shibarakku Buster (gfix-engine ANS 2026-11-21: the 922 split is OK, INEXACT): their 922 = pay row 2's cost (CB1 + SB2
# + discard; then a drop card back to the deck) and run row 3 (choose a unit, deck search same name 0x5001F, call, shuffle,
# grant row 4 "drive check only in the first battle" to the called unit, schedule row 5 = to the deck bottom at end of turn)
HAND["G-TCB02/001"][1] = {"from": "super:31376#1",
    "steps": {"0": "super:31376#2:0", "1": "super:31376#2:1", "2": "super:31376#3:0", "3": "super:31376#3:1",
              "4": "super:31376#3:2"},
    "set": {"steps": 5, "keyword": 16, "steps[0].conditions_count": 0,
            **at("steps[4].effects[0]", target="0x210000", action=65, amount=5, duration=0)},
    "_note": "Super row 31376#1 with their 922 split: costs (step 0, step 1 = drop card to deck), choose a unit, same-name deck "
             "search + call + shuffle + row 4 granted to the called unit, row 5 (deck bottom at end of turn) held by this card",
    "_close": "INEXACT: the drop-card-to-deck part is a later-step cost (unpaid it is skipped, the rest still resolves) "
              "(gfix-engine: split OK)"}
for _r in HIDDEN.get("G-TCB02/001", []):
    if _r.get("from") == "super:31376#5":        # the delayed row acts on "the units this ability called" (retail BT05/012)
        _r["set"] = {**_r.get("set", {}), "steps[0].effects[0].target": "0x6b0000"}
        _r["_close"] = "exact"
# GB on a keyword row keeps GB's keyword (15 / 16): a no-effect marker row with the keyword so filter 8 still sees it
# ("has the shadowstitch ability" 028 #2, "with the dark device ability" 056; G-SD02 / G-BT07 Unite pattern)
_KW_MARK = {"Shadowstitch": 68, "Dark Device": 67}
for _p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
    _s = json.loads(_p.read_text(encoding="utf-8"))
    for _i, _a in enumerate(_s["abilities"]):
        _e = HAND.get(_s["code"], {}).get(_i, {})
        for _name, _kw in _KW_MARK.items():
            if _name in _a.get("text", "")[:60] and _e.get("set", {}).get("keyword") in (15, 16, 31):
                HIDDEN.setdefault(_s["code"], []).append(
                    {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
                     "_note": f"{_name} marker row: keyword {_kw} (the {_name} row itself carries GB)"})
STATS = {}

# ---- 2026-11-25 g-engine (C2 cleanup, notes/sets/c2_inexact_by_piece_20261125.md; commander: TCB02 has no other owner) -----
# 001 Shibarakku #1: EXACT as built: the step-0 discard always puts a card into the drop, so the step-1 drop-to-deck cost can
# always be paid (a 4-part cost over two steps, max 3 costs per step)
HAND["G-TCB02/001"][1]["_close"] = ("exact (4-part cost over two steps: the step-0 discard always feeds the step-1 drop-to-deck "
                                    "cost; g-engine P2)")
# P3 PARKED (commander 2026-11-25): 006 / S03 Darkface #1, 035 Rosenberg #1, 009 / S06 Arusha #2 stay rough
_P3 = ("INEXACT: P3 parked: cannot-be-chosen-by needs the choose-test hook moved (0x140117d6e); "
       "'cannot be chosen by {}' is left out")
HAND["G-TCB02/006"][1]["_close"] = _P3.format("its owner's card effects and costs")
HAND["G-TCB02/035"][1]["_close"] = _P3.format("the effects and costs of its owner's cards")
for _c in ("G-TCB02/009", "G-TCB02/S06"):
    if _c in HAND and 2 in HAND[_c]:
        HAND[_c][2]["_close"] = _P3.format("trigger effects") + " (the granted CONT row)"
# 005 / S02 Aragoto #0: P5's retail mode 27 (different names) only chooses; the call form (mode 46) adds a grade-sum limit
# (DZ-SS10/019), so the per-name cap stays open
HAND["G-TCB02/005"][0]["_close"] = ("INEXACT: no 'one per chosen name' cap (up to three of one name pass): a 'call with "
                                    "different names' select has no retail mode without a grade-sum limit (mode 46)")

# ---- 2026-11-26 g-engine P3 (G test engine, own flag GC1_P3; Tristen's pack first): "cannot be chosen by its owner's card
# effects and costs" (action 1969 -> status 620) / "cannot be chosen by trigger effects" (1970 -> 621; 966 / 967 / 969 / 970 until 2026-11-27, 966 = pr04.c's) as a HIDDEN CONT row granted
# with the game's action 18 (duration 4 = until end of the opponent's next turn, 1 = until end of turn). In this game even Resist
# only works in the effect executor's purge (query flag 0x606 has no writer): the unit can still be chosen, the effect then does
# nothing to it; costs are not covered.
def _p3_cont(action, circle):
    return {"from": "D-BT05/039#1",
            "set": {"keyword": 0, "circle_count": 1, "circle": circle, "steps": 1, "steps[0].conditions_count": 0,
                    "steps[0].costs_count": 0, "steps[0].selects_count": 0, "steps[0].effects_count": 1,
                    **at("steps[0].effects[0]", target="0x210000", action=action, amount=0, amount2=0, duration=0,
                         target_number=0, cond_kind=0, cond_zone=0)},
            "_note": f"g-engine P3: granted CONT, action {action} (status {620 if action == 1969 else 621}, GC1_P3 test engine)",
            "_close": "exact (P3 status, GC1_P3)"}
_P3R = ("INEXACT (P3, GC1_P3 test engine): {} via a granted CONT: can be chosen, the effect does nothing to it, costs not "
        "covered (the game's own Resist works the same way)")
# 006 / S03 Darkface #1 step 1: + grant hidden row 2 (1969) to the chosen opponent's rear-guards until the end of their next turn
HAND["G-TCB02/006"][1]["set"].update({"steps[1].effects_count": 3,
    **at("steps[1].effects[2]", index=2, target="0x1b0000", action=18, amount=2, amount2=0, duration=4, target_number=0,
         cond_kind=0, cond_zone=0)})
HAND["G-TCB02/006"][1]["_close"] = _P3R.format("'cannot be chosen by its owner's card effects and costs'")
for _c in ("G-TCB02/006", "G-TCB02/S03"):
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [_p3_cont(1969, 2)]
# 035 Rosenberg #1: + grant hidden row 4 (1969; row 3 = its Dark Device marker) to the chosen rear-guard
HAND["G-TCB02/035"][1]["set"].update({"steps[0].effects_count": 2,
    **at("steps[0].effects[1]", index=1, target="0x1b0000", action=18, amount=4, amount2=0, duration=4, target_number=0,
         cond_kind=0, cond_zone=0)})
HAND["G-TCB02/035"][1]["_close"] = _P3R.format("'cannot be chosen by the effects and costs of its owner's cards'")
HIDDEN["G-TCB02/035"] = list(HIDDEN.get("G-TCB02/035") or []) + [_p3_cont(1969, 2)]
# 009 / S06 Arusha #2: + grant hidden row 4 (1970; row 3 = its successful marker) to THIS unit (VC) until end of turn
for _c in ("G-TCB02/009", "G-TCB02/S06"):
    HAND[_c][2]["set"].update({"steps[0].effects_count": 2,
        **at("steps[0].effects[1]", index=1, target="0x210000", action=18, amount=4, amount2=0, duration=1, target_number=0,
             cond_kind=0, cond_zone=0)})
    HAND[_c][2]["_close"] = _P3R.format("'this unit cannot be chosen by trigger effects'")
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [_p3_cont(1970, 1)]

# ---- 2026-11-26 g-engine (c3-builder-b's finding, BT10 probe): the engorged (201) / successful (203) STATE marker rows were built
# from D-BT05/039#1 = a kind-1 CONT, so the marker sat on the card ALL the time and filter 8 = 201 / 203 was always true (every
# Engorge card "engorged" before it attacked). Granted-only marker rows are kind 0 (the charging row D-LBT03/001#1 already is);
# action 88 grants them until end of turn.
_nmark = 0
for _c, _lst in HIDDEN.items():
    for _h in (_lst or []):
        if _h.get("from") == "D-BT05/039#1" and (_h.get("set") or {}).get("keyword") in (201, 203):
            _h.setdefault("set", {})["kind"] = 0
            _nmark += 1

# 2026-12-11 user bug (1.8.54-T): Yasuie Gouma (G-BT10/008 #1) calls face-up "Yasuie" G units to RC, and they stayed there: the exe's
# end phase (FightEndPhase 0x1400dac20 state 3) unstrides only the VC G unit. Every Yasuie G unit (Gouma 008/S06, Tenma TCB02/004,
# S01 + BT10/S16, Genma BT13/010/S06) gets this hidden row LAST (no row index moves): retail D-BT13/067#1 (RC, end of your turn,
# this unit) with action 207 = gc1.c gc1_unstride_207_effect, a G unit off the VC -> its G zone face up (no 1946 GB tally).
# vgsim test_yasuie_gouma_home_20261211.
GUNIT_HOME = {"from": "D-BT13/067#1", "set": {"steps[0].effects[0].action": 207},
              "_note": "2026-12-11: retail D-BT13/067#1 (RC, end of your turn, this unit) with 207: a G unit on RC goes to the G zone "
                       "face up (gc1.c 207 off VC); the reminder text of Yasuie Gouma G-BT10/008 #1",
              "_close": "exact (checked by the tools: vgsim test_yasuie_gouma_home_20261211; not seen in game)"}
for _c in ('G-TCB02/004', 'G-TCB02/S01'):
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [dict(GUNIT_HOME)]
