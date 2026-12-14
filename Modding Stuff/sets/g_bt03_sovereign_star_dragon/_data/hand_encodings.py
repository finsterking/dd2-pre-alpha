"""Hand encodings for G-BT03 Generation Stride (Mar 2015) in mod vintage_g_bt03 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT03/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


TEXT_ONLY = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
DRAGONIC_BLADEMASTER = 418                        # name part (vintage_g_bt01)

LAB_E12 = ("INEXACT: the granted damage-step row is left out - no event 'at the beginning of the damage step of the battle this unit attacked' exists (its natural site, damage step state 4 0x1400d1eb0, starts with a RIP-relative load that hook() cannot relocate); the rest (retire the one guardian, action 440 nullify) is available (checked 2026-11-14)")
OWN = {
    # scan #69 text: only the RC AUTO; event 25 + name part AND filter 18 grade >= 3 (as G-BT02/011 Belenus, retail DZ-BT01/043)
    "G-BT03/014": {0: {"from": "super:5451#0", "set": {"triggers[0].event": 25, "triggers[0].grade": 0, "triggers[0].filters": 2,
                                                       "triggers[0].filter": PART_AND, "triggers[0].filter_value": DRAGONIC_BLADEMASTER,
                                                       "triggers[0].filter2": 18, "triggers[0].filter2_value": 3},
                       "_note": "Super row 5451#0 (the printed RC AUTO, Dragonic Blademaster): event 25 + part 418 AND grade >= 3"}},
    # lock the column of the chosen opponent rear-guard (242 on 0xE0026, the Super's own row) + their 941 "cannot be unlocked
    # during the opponent's next end phase" -> our bt17.c action 906 (the targets stay locked; installed engine 10.6.127) (2026-11-14)
    "G-BT03/009": {1: {"from": "super:5446#1", "set": {"steps[1].effects[0].action": 906, "steps[1].effects[1].action": 242},
                       "_note": "Super row 5446#1: the opponent's rear-guards in the chosen column: noted to stay locked (bt17.c 906, "
                                "their 941) BEFORE the lock (242), while the target set still holds them"}},
    # 016 #0: their event code 0x316 -> engine event 913 (gbt01.c, test build) by the importer (2026-11-14)
    "G-BT03/018": {0: {"from": "super:5455#0", "_note": "Super row 5455#0 (placed on VC [CB2 of Deletor cards & discard two], may pay: "
                                                         "delete the opponent's vanguards, lock up to two of their rear-guards)"},
                   1: {**TEXT_ONLY, "_note": "reminder text (deleted / locked)", "_close": "text"}},
    "G-BT03/030": {0: {"from": "super:5467#0", "clear": ["steps[1].effects[1]"],
                       "_note": "Super row 5467#0 (VC GB1 attacks a vanguard: the opponent may retire one of their RGs; if not, this "
                                "unit +1 critical EOB): their granted 'beginning of the damage step' row (event 499 0x317) left out",
                       "_close": LAB_E12}},
    "G-BT03/031": {0: {"from": "super:5468#0", "clear": ["steps[0].effects[1]"],
                       "_note": "Super row 5468#0 (RC GB1 [CB1], an opponent's RG in this column to the drop by your effect: +2000 "
                                "EOT): their granted damage-step row left out", "_close": LAB_E12}},
    "G-BT03/063": {0: {"from": "super:5499#0", "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                       "_note": "Super row 5499#0 (RC GB1 [retire this], your vanguard attacked (event 446; their filter 9 "
                                "dropped: the row's own condition kind 5 on 0x2002c = your vanguard in this battle), 3+ other RGs: "
                                "look at 3, one to GC at REST)"}},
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


# 2026-11-21 gfix-sets-a: LB4 enablers work by card id in the engine (bt17.c g_bt17_lb_ids, shipped 10.6.150 / 10.6.158) and
# vgsim (LB4_ENABLERS_150 / _158); the row itself only carries the text
LB4_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0},
           "_note": "LB4 enabler by card id: engine bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS (the row is a text row)",
           "_close": "exact (bt17.c g_bt17_lb_ids by card id)"}
OWN.update({c: {**OWN.get(c, {}), 0: dict(LB4_ROW)} for c in ('G-BT03/048', 'G-BT03/078', 'G-BT03/094')})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
_sys_g = __import__("sys"); _sys_g.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from g_grants import apply_grants  # noqa: E402   end-of-turn parts given to the called units (2026-11-18)
apply_grants(HAND, HIDDEN)
STATS = {}

# 2026-11-21 gfix-sets-a: named waits / conditional claims (labels only, the rows are unchanged)
HAND['G-BT03/030'][0] = {**HAND['G-BT03/030'][0], "_close": 'WAITING on E6 (beginning-of-damage-step event; gfix-engine PARKED it 2026-11-21: battle state machine not traced); the rest of the row works'}
HAND['G-BT03/031'][0] = {**HAND['G-BT03/031'][0], "_close": 'WAITING on E6 (beginning-of-damage-step event; gfix-engine PARKED it 2026-11-21); the +2000 part works'}

# 2026-11-21 gfix-sets-a ROUND 2: 018 Keios #1 is the deleted / locked reminder text (engine groups B0), not an ability
# g-gaps-7 2026-11-30: NOT reminder text - the printed 2nd ability "[AUTO](VC) attacks a vanguard: +2000 until end of that battle"
# (DingDongDB line 3; the reminder joins #0 in fix_texts.py). Row: helper h-bt1x, forced test test_g_gaps_bt03_20261129.
import g_gaps_rows as _GB03   # noqa: E402
HAND['G-BT03/018'][1] = {k: v for k, v in _GB03.ROWS["G-BT03/018"][1].items() if k != "text"} | {"_close": "exact (retail event 12 + action 1 duration 2)"}

# 2026-11-26 c3-builder-b (commander's chooser round): "choose any number of locked cards, unlock them" - the Super row's
# "any number" select (number -65535) had no chooser 256, so EVERY locked card was unlocked without a choice (the G-BT10
# Engorge finding). chooser 256 = the player chooses (SP S-copies follow via make_sp)
HAND['G-BT03/002'][1] = {**HAND['G-BT03/002'][1],
                         "set": {**HAND['G-BT03/002'][1].get("set", {}), "steps[0].selects[0].chooser": 256},
                         "_close": "exact (chooser 256 on the 'any number' unlock select, c3-builder-b 2026-11-26)"}

# ---- 2026-12-11 spec-move: rows that 2026-12-07/08 sessions (the Legion condition 1013 -> 1093 renumber, the gc-grant review stage_gc_grant.py) wrote into the SPECS only, so a FULL run_set
# (apply_preview / apply_same_shape / apply_hand) undid them (G-BT06, G-CHB01, G-EB02 on 2026-12-11). Copied as they are from
# the specs that 1.8.54-T shipped (fix_card.py --parity: same), so a full rebuild gives the same rows. Fix these rows HERE.
HAND.setdefault("G-BT03/053", {})[0] = {'from': 'super:5489#0',
 '_note': 'Super mod row G-BT03/053#0 (their card 5489), imported as is; remapped steps[0].conditions[0].filter_value = 410, '
          "steps[0].conditions[1].kind = 1013 2026-12-07: Legion condition 1013 -> 1093 (1013 = the author's Bomb-GC count "
          'since his 10.6.185; renumber_cond_1013 missed this flat spec value)',
 'set': {'steps[0].conditions[0].filter_value': 410, 'steps[0].conditions[1].kind': 1093}}
HAND.setdefault("G-BT03/077", {})[0] = {'from': 'super:5677#0',
 '_note': 'Super mod row G-BT03/077#0 (their card 5677), imported as is; remapped steps[0].selects[0].filter_value = 31607 | '
          "2026-12-07 night gc-grant review: steps[0].effects[1] (88 = the called Crows' 'retired from GC -> deck bottom') "
          "emptied (action 0): a G guardian's / guardian's action-88 grant to another unit dies once the guardian leaves the "
          'GC (replay 165938 Kundalini G-FC03/047; vgsim Engine.grant_alive) and guardians leave at the retire stage; retail '
          'never grants from the GC to another unit (all GC grants target the guardian itself, DZ-BT06/048)',
 'set': {'steps[0].selects[0].filter_value': 31607,
         'steps[0].effects[1].action': 0,
         'steps[0].effects[1].target': 0,
         'steps[0].effects[1].amount': 0,
         'steps[0].effects[1].duration': 0,
         'steps[0].effects[1].cond_kind': 0,
         'steps[0].effects[1].cond_count': 0},
 '_close': "INEXACT: the called Crows' 'retired from GC -> deck bottom' is not built (a GC -> other unit grant cannot fire in "
           'game; parked); the rest exact'}
