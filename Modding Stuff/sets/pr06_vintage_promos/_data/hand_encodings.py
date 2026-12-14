"""Hand encodings for VINTAGE-PR06 (G-era promos, 2026-11-24) in mod vintage_pr06 (built for vgsim testing, not installed).
Drafts from the DD2 Super mod's rows come from super_hand.json (import_super.py); entries here win over them. Same format as sets/bt17/_data/hand_encodings.py (its helpers are in encode_lib.py); apply_hand.py writes
these into the specs, the printed texts stay. PR/0354 / PR/0739 / PR/0740 use their OLD printed text (make_specs.OLD_TEXT).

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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), PR/040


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
# (template line for G-BT01's LB4 enablers removed: no PR card is one)
# PR06 hand entries (2026-11-24) go below, by clan
HIDDEN_OWN = {}

# ---- Gear Chronicle: Time Leap (tools/mod_pipeline/time_leap.py, as G-BT05 / G-TD06) ----
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

# {code: (paragraph, Super key, hidden index of the end-of-turn row)}; each card prints one ability, so the hidden row is #1
_TL = {"MB/052": (0, "15127#0", 1),     # ACT: choose one of your rear-guards
       "PR/0479": (0, "15331#0", 1),    # hits a VG: your other rear-guard in this unit's column (0x3000b)
       "PR/0486": (0, "15338#0", 1)}    # hits a VG: your other rear-guard (0x30006)
for _code, (_para, _key, _h) in _TL.items():
    _main, _delayed = time_leap(_key, _h, grant=True)   # this unit leaves (bound by the cost / retired by the call): a row held on it is lost
    OWN[_code] = {_para: _main}
    HIDDEN_OWN[_code] = [_delayed]
# 0479 / 0486: "the unit called from your deck is called to the {RC} this unit is on": remember this unit (action 174 slot 0,
# as Adora PR/0209 / Dehtail G-FC02/028) and call to place 20 (RC of the slot-0 card); the call onto it retires this unit
for _code in ("PR/0479", "PR/0486"):
    OWN[_code][0]["set"].update({"steps[0].effects_count": 3, "steps[0].effects[2].index": 2, "steps[0].effects[2].action": 174,
                                 "steps[0].effects[2].target": "0x210000", "steps[0].effects[2].amount": 0,
                                 "steps[1].selects[0].place": 20})
    OWN[_code][0]["_note"] += "; this unit remembered (174 slot 0), the grade +1 card called to its RC (place 20)"
    OWN[_code][0]["_close"] = "ok (inferred: place 20 + action 174 as G-FC02/028; the call onto this unit's RC retires it)"
OWN["MB/052"][0]["set"]["flags"] = 1   # once per turn: the cost binds this unit, so it never repeats anyway; keeps the 0x6B grant safe (check_refs)
OWN["MB/052"][0]["_close"] = "exact (time_leap.py grant, as G-BT05/101; flags 1 changes nothing in play: the cost binds this unit)"

# ---- batch 2 (2026-11-24): flagged Super rows whose odd number has a native / importer equivalent ----
# their condition 369 count 4 = "during your turn" (same meaning as their 382, which the importer maps to 1011)
_YOUR_TURN = {"kind": 1011, "count": 0, "count_compare": 0, "zone": 0}
# PR/0703 Imbrian Dragon: CONT RC GB1, during your turn + the opponent has no rear-guards (native kind 6 on 0x3000e, as
# DZ-BT02/020#1): this unit +10000
OWN["PR/0703"] = {0: {"from": "super:32250#0", "set": {**at("steps[0].conditions[0]", **_YOUR_TURN)},
                      "_note": "Super 32250#0 (CONT RC GB1, no opponent rear-guards = kind 6 0x3000e) with their 369 -> 1011",
                      "_close": "exact"}}
# MB/082 Dark Cloud Snake: their sub-event 0x204 "another card is locked" = gc1.c 918 + 0x103 (another rear-guard locked, the
# importer's EV2FA 17; only rear-guards can be locked), during your turn (1011): this unit +3000 until end of turn
OWN["MB/082"] = {0: {"from": "super:32229#0",
                     "set": {"triggers[0].event": "0x1030396", "triggers[0].filters": 0, "triggers[0].filter": 0,
                             "triggers[0].filter_value": 0, **at("steps[0].conditions[0]", **_YOUR_TURN)},
                     "_note": "Super 32229#0 on event 918 + 0x103 (gc1.c: another rear-guard locked), their 369 -> 1011",
                     "_close": "ok (inferred: 918 + 0x103 is the importer's map of their 'another rear-guard locked')"}}
# MB/075 Gang Assault Dragon: their sub-event 14 "your unit placed on RC" with filter 19 (grade <= 1) = native event 64 (your
# other unit placed on RC) + trigger filter 19 value 1; both get +2000 (event card 0x2E + this unit)
OWN["MB/075"] = {0: {"from": "super:17277#0",
                     "set": {"triggers[0].event": 64, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 19,
                             "triggers[0].filter_value": 1, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
                     "_note": "Super 17277#0 (RC GB1) on event 64 + trigger filter 19 <= 1 (your grade 1 or less unit placed on RC)",
                     "_close": "ok (inferred: event 64 = another unit; this unit itself is grade 2, so 'your unit' = another)"}}
# MB/047 Invite Roaring, Inray #1: their 808 "move results >= 1" has no native form (45 = "this ability called a card", vgsim
# check 2026-11-24): the condition is dropped, so the +1000 also comes when no open RC let it move
OWN["MB/047"] = {1: {"from": "super:15122#1", "clear": ["steps[1].conditions[0]"], "set": {"steps[1].conditions_count": 0},
                     "_note": "Super 15122#1 (ACT RC CB1, move this unit to an open RC; this unit +1000) without their 808 check",
                     "_close": "APPROX: +1000 even if it did not move (no open RC); a native 'it moved' condition is not known"}}
# MB/078 Rewind Dragon: their 808 "put into drop results >= 2" = kind 7 count of the chosen cards (0x1b0000) >= 2, as the G sets'
# "if you do" rows
OWN["MB/078"] = {0: {"from": "super:17280#0",
                     "set": {**at("steps[1].conditions[0]", kind=7, zone="0x1b0000", subject_value=0, count=2, count_compare=1)},
                     "_note": "Super 17280#0 (ACT RC, retire this unit: any number of locked cards to the drop) with their 808 -> "
                              "kind 7 on the chosen cards >= 2: draw 2",
                     "_close": "ok (inferred: kind 7 on 0x1b0000 = number chosen, G-set 'if you do' form)"}}
# PR/0443 Mini Recital, Nakuru: Harmony = event 159 + the keyword-47 marker row #2 granted to both units (action 18, imported
# hidden row), as G-CB01; their step 1 (action 1065, their "became in harmony" signal) dropped
OWN["PR/0443"] = {0: {"from": "super:17288#0", "clear": ["steps[1]"], "set": {"steps": 1},
                      "_note": "Super 17288#0 Harmony (event 159, grant marker row #2 to this unit + the event card) without step 1",
                      "_close": "ok (Harmony pieces as G-CB01; their action-1065 step dropped)"}}
# PR/0445 Ring Arpeggio, Mikoto: their 905 marker step dropped (effects_count 0); "a RC in the same column as this unit" = exe
# place 3 on the call select (G-BT05/037, G-CB03)
OWN["PR/0445"] = {0: {"from": "super:15301#0", "clear": ["steps[0].effects[0]"],
                      "set": {"steps[0].effects_count": 0, "steps[1].selects[0].place": 3, "steps[1].selects[0].grade": 0,
                              "steps[1].selects[0].grade_compare": 0, "steps[1].selects[0].filters": 1,
                              "steps[1].selects[0].filter": 19, "steps[1].selects[0].filter_value": 1},   # grade <= 1 as filter 19 (exe reads no grade on a hand select)
                      "_note": "Super 15301#0 (GB1, placed on RC: up to one grade <= 1 from hand) without their 905 step, place 3",
                      "_close": "exact (place 3 as G-BT05/037)"}}
# PR/0394 Soniccgal #0: the Super mod's own row for this card (15168#0) is another card's ("when this unit intercepts, shield
# +10000"), not its Brave end-of-turn draw: text only until a hand row is written (vgsim describe + scenario, 2026-11-24)
OWN["PR/0394"] = {0: {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
                      "_note": "text only: Super 15168#0 is an intercept shield row, not this card's ability",
                      "_close": "INEXACT: text only (the Super mod's row for this card is another card's intercept +10000 shield)"}}

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _code, _rows in HIDDEN_OWN.items():
    HIDDEN.setdefault(_code, []).extend(_rows)
STATS = {}

# bug-desk 2026-11-26 (commander): PR/0578 #0 Engorge came without chooser 256 on its any-number retire, so EVERY other
# rear-guard was retired (same bug as G-FC03/015 #1).
HAND["PR/0578"][0].setdefault("set", {})["steps[1].selects[0].chooser"] = 256
HAND["PR/0578"][0]["_note"] += "; chooser 256 on the any-number retire (was missing)"
# their cond 802 means "from RC" (our gc1.c 1074) only with count 5; these three rows hold other counts, kept as 1074 = closest:
HAND["PR/0477"][0]["_close"] = ("INEXACT: their 802 count 1 = 'placed by a magia ability'; 1074 'from RC' is false for a unit "
                                "placed from soul, so the second +1000 never applies")
HAND["PR/0663"][0]["_close"] = ("INEXACT: their 802 count 9 = 'by the effect or cost of your card'; 1074 only tests 'from RC', "
                                "so it also triggers when the opponent's card retires it")
HIDDEN["MB/039"][1]["_close"] = ("INEXACT: their 802 count 2 = 'due to the hollow ability'; 1074 only tests 'from RC', so CC1 "
                                 "comes on any RC -> drop of this hollowed unit this turn")
# bug-desk 2026-11-27 (commander, after g-engine's map_833 fix): PR/0448 Gororo is a GRADE 0 "GB1: while paying the Stride cost,
# this card gets grade 2"; the old 833 shortcut built the grade-1 template (retail 206 amount 3 = "as grade 3", no GB). Retail
# 206 counts the absolute grade: amount 2, and header keyword 15 = Generation Break 1 (GB_KEYWORD).
HAND["PR/0448"][0] = {"from": "DZ-SS02/009#0", "set": {"steps[0].effects[0].amount": 2, "keyword": 15},
                      "_note": "retail Masquerade Bunny's CONT hand row, action 206 at the absolute grade 2 (grade 0 card) + GB1 keyword 15",
                      "_close": "exact (206 = 'counts as grade N' while paying the Stride cost; GB1 by header keyword)"}
# card-fixer 2026-12-02 (commander; vgsim-lead test_grant_shape_20261202): action 18 = AppendContAbility (status 11), so a granted
# AUTO given by 18 never triggers in the game; the author gives every AUTO with 88 (status 47), as in the G sets (Pulsar, bug 4).
for _c, _i, _paths in (
        ('MB/069', 0, ['steps[2].effects[0].action']),     # Brilliant Cool Dragon, vintage_pr06 27331 #0
        ('PR/0583', 0, ['steps[0].effects[1].action']),    # Sage of Plans, Mail, vintage_pr06 27411 #0
        ):
    _e = HAND[_c][_i]
    HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p: 88 for _p in _paths}}}

# card-fixer 2026-12-03 (vgsim lead 2 grade-low guard): the exe reads a selector's grade / grade_compare only through some
# zone lows (zone_low_qualifiers 0x1400b5f50: 9, 0x11, 0x1B ...); with low 0 / 1 / 6 / 0xE the grade test is dropped.
# "if that card is a grade 3" was true for any card: grade filter 22 (= 3) on the chosen card (retail DZ-BT01/120#0: condition 0x1b0000 + filter 0x10013)
HAND["MB/046"][0] = {**HAND["MB/046"][0], "set": {**HAND["MB/046"][0].get("set", {}),
    "steps[1].conditions[0].filters": 1, "steps[1].conditions[0].filter": "0x10016", "steps[1].conditions[0].filter_value": 3,
    "steps[1].conditions[0].grade": 0, "steps[1].conditions[0].grade_compare": 0}}
# card-fixer 2026-12-04 (Super mod FIX52-3, commander): PR/0343 Koralia searches for "Blue Storm Dragon, Maelstrom" = 16404
# (BT08/005); the imported Super row named 16402 (BT08/003 Arboros Dragon, Sephirot)
HAND["PR/0343"][0] = {**HAND["PR/0343"][0], "set": {**HAND["PR/0343"][0].get("set", {}), "steps[0].selects[0].filter_value": 16404}}
