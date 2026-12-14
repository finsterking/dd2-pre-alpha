"""Hand encodings for G-BT04 Generation Stride (Mar 2015) in mod vintage_g_bt04 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT04/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


OWN = {
    "G-BT04/035": {1: {"from": "super:6015#1", "clear": ["steps[0].effects[0]"],
                       "_note": "Super mod row G-BT04/035#1 (their card 6015) without its granted ACT",
                       "_close": "INEXACT: the granted ACT is left out - no action places a deck card on your VC as a heart (hearts "
                                 "only come from the Stride itself), nor puts a chosen heart card on the deck bottom (checked 2026-11-14)"}},
    # their cond 881 ladder (4 steps, +2000 at 1/2/3/4) -> retail BT04/020#0's CONT action 56 (+amount2 per rear-guard passing
    # the filter pair) with gc1.c filter 910 "same name as a unit on your VC" (test build): no cap, + "your turn" (2026-11-14)
    "G-BT04/102": {0: {"from": "BT04/020#0", "clear": ["steps[0].effects[1]"],
                       "set": {"circle": 2, "steps[0].effects_count": 1,
                               "steps[0].conditions_count": 2, "steps[0].conditions[0].kind": C_VG_LEGION,   # 1093 (2026-11-23 move off his 1013 Bomb GC; was a stale 1013 here)
                               "steps[0].conditions[1].index": 1, "steps[0].conditions[1].kind": 1011,
                               "steps[0].effects[0].amount2": 2000, "steps[0].effects[0].replace": 910,
                               "steps[0].effects[0].replace_value": 0},
                       "_note": "BT04/020#0 shape: CONT RC, your turn (1011) + your vanguard is Legion (1093): +2000 per "
                                "rear-guard with a VC unit's name (action 56 + gc1.c filter 910)"}},
    # TEXT ONLY since 2026-12-11: it was super:6022#0 with gc1.c action 915 ("also regarded as the chosen card"), which crashes
    # the game (status 119 with no name, user crash on G-BT06/021 Thuria; notes/sets/g_parked_abilities.json). Restore the
    # Super row + 915 once an engine piece names that status.
    "G-BT04/042": {0: {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
                       "_note": "text only (2026-12-11): it was super:6022#0 + gc1.c action 915, which crashes the game",
                       "_close": "INEXACT: text only (action 915 crashed the game; needs an engine piece)"}},
    # their 819 "your vanguard's LB5 becomes LB4 while this unit is on the field" -> gc1.c action 916 (test build) (2026-11-14)
    "G-BT04/104": {0: {"from": "super:6084#0", "set": {"steps[0].effects[0].action": 916},
                       "_note": "Super row 6084#0: ACT RC 1/turn: gc1.c 916 (every LB5 ability of yours counts as LB4 while this "
                                "unit is on an RC; the card says 'choose one')"}},
    # their condition 898 "your card was put into the drop zone from your soul this turn" -> gc1.c 1075 (10.6.158 test build)
    "G-BT04/016": {0: {"from": "super:5996#0", "set": {"steps[1].conditions[0].kind": 1075},
                       "_note": "Super row 5996#0: attacks a vanguard while boosted (12 + 44), [CB1] SC3; then soul -> drop this "
                                "turn (gc1.c 1075): draw"}},
    # their condition 872 "3+ of your opponent's rear-guards at REST" -> gc1.c condition 1071 (10.6.158 test build) (2026-11-14)
    "G-BT04/099": {0: {"from": "super:6079#0", "set": {"steps[0].conditions[0].kind": 1071, "steps[0].conditions[0].zone": 0},
                       "_note": "Super row 6079#0: beginning of the opponent's ride phase (310), 3+ opponent rear-guards at REST "
                                "(gc1.c 1071): [this to the deck top] shuffle, draw 2"}},
    # their event 482 = "your opponent's unit is placed on RC" = OUR event 74 (our 482 is a DZ-BT10 engine event) (2026-11-14)
    "G-BT04/009": {0: {"from": "super:5989#0", "set": {"triggers[0].event": 74},
                       "_note": "Super row 5989#0: VC GB2 [SB2], your opponent's unit placed on RC (event 74): rest that unit"}},
    # their filter 9 0x2000018 on this unit (= on FL / FR) -> (this unit on front-left 0x21007B) OR (on front-right 0x21007C): the exe's
    # condition list ORs every entry from the first one whose count_compare high half is 2 (condition_list_eval) (2026-11-14)
    "G-BT04/048": {1: {"from": "super:6028#1", "set": {"steps[0].conditions_count": 3,
                                                       "steps[0].conditions[1].zone": "0x21007b", "steps[0].conditions[1].filters": 0,
                                                       "steps[0].conditions[1].filter": 0, "steps[0].conditions[1].filter_value": 0,
                                                       "steps[0].conditions[1].count_compare": "0x20000",
                                                       "steps[0].conditions[2].index": 2, "steps[0].conditions[2].kind": 5,
                                                       "steps[0].conditions[2].zone": "0x21007c"},
                       "_note": "Super row 6028#1: 2+ other grade 1 or less rear-guards and this unit in the front row: +5000, Intercept (70)"}},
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
OWN.update({c: {**OWN.get(c, {}), 0: dict(LB4_ROW)} for c in ('G-BT04/054', 'G-BT04/073', 'G-BT04/092')})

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
HAND['G-BT04/035'][1] = {**HAND['G-BT04/035'][1], "_close": 'WAITING on E8 (place a deck card on your VC as a heart; gfix-engine next); the granted ACT is left out until then'}
# ---- 2026-11-22 gfix-engine-6 (action 1965, engine_g_test gunits.c, next vt after vt63): 035 Balih #1 gives its hidden ACT row 2 again (Super
# 6015#2; the importer's 363 amount 2 kept, its clear dropped): CB1, search the deck for up to one "Chronojet Dragon" (filter 1 =
# the name of card 300), 963 (on your VC as a heart) + shuffle; step 1 = 965 amount 31775 (this card: the engine
# matches its own id first; other printings by printed name): your Balih hearts to the deck bottom.
HAND["G-BT04/035"][1] = {k: v for k, v in HAND["G-BT04/035"][1].items() if k != "clear"}
HAND["G-BT04/035"][1]["_note"] = "Super mod row G-BT04/035#1 (their card 6015): gives the hidden ACT row 2 (action 363 amount 2)"
HAND["G-BT04/035"][1]["_close"] = "exact (gives hidden row 2)"
HIDDEN["G-BT04/035"] = [{"from": "super:6015#2",
    "set": {"steps": 2, "steps[0].effects_count": 2,
            "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 1963, "steps[0].effects[0].amount": 0,
            "steps[0].effects[0].amount2": 0,
            "steps[0].effects[1].target": 1, "steps[0].effects[1].action": 12, "steps[0].effects[1].amount": 0,
            "steps[0].effects[1].amount2": 0,
            "steps[0].effects[2].target": 0, "steps[0].effects[2].action": 0, "steps[0].effects[2].amount": 0,
            "steps[0].effects[2].amount2": 0,
            "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
            "steps[1].effects[0].target": 0, "steps[1].effects[0].action": 1965, "steps[1].effects[0].amount": 31775,
            "steps[1].effects[0].amount2": 0},
    "_note": "Super hidden row 6015#2 (granted ACT): CB1, deck search up to one Chronojet Dragon placed on your VC as a heart "
             "(963), shuffle, then your Balih hearts to the deck bottom (965)",
    "_close": "exact (963 / 965, gfix-engine-6; shortcut: every Balih heart goes, no prompt - after a Stride there is one)"}]
# card-fixer 2026-12-02 (vgsim text-number guard): G-BT04/032 Dione #1 paid SB 3 (Super cost 0x30002) for "[{CB:1} & Soul Charge 3]".
# No retail cost type is a Soul Charge (vgsim cost types; no G precedent), so: cost CB1, then Soul Charge 3 as the first effect.
HAND["G-BT04/032"][1] = {**HAND["G-BT04/032"][1], "set": {
    "steps[0].costs[0].cost": "0x10001",
    "steps[0].effects_count": 2,
    "steps[0].effects[0].target": 1, "steps[0].effects[0].target_number": 0, "steps[0].effects[0].action": 7, "steps[0].effects[0].amount": 3,
    "steps[0].effects[1].index": 1, "steps[0].effects[1].target": "0x190001", "steps[0].effects[1].target_number": 3, "steps[0].effects[1].action": 9},
    "_close": "INEXACT: Soul Charge 3 is an effect after the CB1, not part of the cost (a printed cost Soul Charge needs 3+ cards in the deck)"}
