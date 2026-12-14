"""Hand encodings for G-RC01 Revival Collection (EN-only, 2017) in mod vintage_g_rc01 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT01/040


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
# (G-BT01's LB4 enabler line for its 059 / 088 removed: G-RC01 has no LB4 enablers)

# ---- G-RC01 originals (EN-only, C3 builder A 2026-11-25): 001 Holy Dragon, Sanctuary Guard Imperial / 013 Sanctuary Guard Arc ----
SANCTUARY_GUARD = 435                    # name part (G-FC01, sets/g_era_parts.json: サンクチュアリガード)
GRADE1_LE = {"grade": 1, "grade_compare": 2}
OWN["G-RC01/001"] = {
    1: {"from": ACT_POWER, "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": OPP_RG,
                                       "steps[0].effects[0]": GRANT, "steps[0].effects[1]": GRANT},
        "set": {"circle_count": 1, "circle": 1, "flags": 1,
                **at("steps[0].conditions[0]", zone=HEART_ZONE, filter_value=SANCTUARY_GUARD),
                **at("steps[0].selects[0]", zone="0x30009", number="0x10001", **GRADE1_LE, **NOF),
                **at("steps[0].effects[0]", target="0x1b0000", amount=2, duration=1),
                **at("steps[0].effects[1]", target="0x1b0000", amount=3, duration=1)},
        "_note": "ACT VC 1/turn [CB1] (BT02/057#0 frame): heart with Sanctuary Guard (kind 5 on 0x360006, part 435), choose one "
                 "of your grade 1 or less rear-guards (0x30009 grade <= 1), it gets hidden #2 (CONT) and #3 (AUTO) until end of turn "
                 "(action 88 x2, BT08/039#1)"},
}
_SG_COUNT = [f"steps[{s}].effects[{e}]" for s, e in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1))]
HIDDEN_OWN = {"G-RC01/001": [
    {"from": "super:1480#0", "set": {"circle": 2, **NO_LB, **{f"{x}.cond_{k}": 0 for x in _SG_COUNT for k in ("filters", "filter", "filter_value")}},
     "_note": "granted #2: CONT RC +3000 for each of your grade 1 or less rear-guards = MT01/001#0's Super row (super:1480#0: five "
              "+3000 effects on 'grade <= 1 rear-guards >= 1..5', cond zone 0x30009) on RC, its LB4 and Royal Paladin filter cleared"},
    {"from": "BT04/052#0", "entries": {"steps[0].effects[1]": CRIT_EOT},
     "set": {"circle_count": 1, "circle": 2, **at("steps[0].selects[0]", zone="0x20001", **NOF),
             "steps[0].effects[0].amount": 10000, **at("steps[0].effects[1]", target="0x1b0000", amount=1, duration=1)},
     "_note": "granted #3: AUTO RC this unit's attack hits a vanguard (event 14, BT04/052#0): choose one of your vanguards (0x20001), "
              "+10000 and +1 critical until end of turn"},
]}
_arc1 = deck_call_on(186, [DISC()], None, "your unit with Sanctuary Guard strides: deck grade <= 1 to RC, +3000, a vanguard +3000",
                     circle=1, grade=(1, 2))
_arc1["set"].update({**at("triggers[0]", filters=1, filter=2, filter_value=SANCTUARY_GUARD), "steps": 2,
                     **at("steps[1].selects[0]", zone="0x20001", **NOF), "steps[1].effects[0].amount": 3000})
ent(_arc1, "steps[0].effects[1]", CHOSEN_POWER, target="0x1f0000", amount=3000, duration=1)
ent(_arc1, "steps[0].effects[2]", SHUFFLE, target=1)
_arc1["steps"] = {"1": "BT04/052#0:0"}
_arc1["_note"] += ("; event 186 (your G unit strides during your turn) + trigger filter 2 part 435 (the G unit's own name, as "
                   "G-BT06/005#0); step 1 = BT04/052#0's select + power: one of your vanguards (0x20001) +3000 EOT")
OWN["G-RC01/013"] = {
    0: gb(2, {"from": "D-BT02/DSR02#0", "set": {"steps[0].effects[0].target_number": 1, "steps[0].effects[0].target_compare": 2,
                                                "steps[0].effects[0].amount": 5000},
              "_note": "CONT VC during your turn (duration 0x80000) all of your grade 1 or less units (0x10009 grade <= 1) +5000 "
                       "(D-BT02/DSR02#0 with grade 1 compare 2)"}),
    1: _arc1,
}

# g-gaps 2026-11-30 (helper h-misc, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_rc01_20261129.py;
# report bench_ggaps/rows/g_rc01_revival_collection_report.md). 
import g_gaps_rows as _GH   # noqa: E402
_GH_SKIP = set()
_GH_ONLY = ''
for _c, _e in _GH.ROWS.items():
    if _GH_ONLY and not _c.startswith(_GH_ONLY):
        continue
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GH_SKIP})
for _t, _b in getattr(_GH, "TWINS", {}).items():
    if _b in _GH.ROWS and (not _GH_ONLY or _b.startswith(_GH_ONLY)):
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GH.ROWS[_b].items() if f"{_b}#{_i}" not in _GH_SKIP})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
HIDDEN.update(HIDDEN_OWN)
# game-card reprints keep the game card's unprinted rows (apply_preview adds them, apply_hand drops hidden rows not listed here)
HIDDEN["G-RC01/028"] = [{"from": "BT07/003#1", "_note": "BT07/003's unprinted row #1 (scheduled by #0)", "_close": "exact (game card row)"}]


def _source_rows():
    """reprints of cards we already build (reprints.py): the source card's printed rows and hidden rows, as they are there
    (C3 builder A 2026-11-25). Replaces any Super draft of the same card."""
    import reprints as rp
    drop = ("text", "text_jp", "_hand", "_hidden")
    for num, (folder, src_code) in rp.SOURCE.items():
        code, src = f"G-RC01/{num}", rp.source_spec(num)
        printed = [a for a in src["abilities"] if not a.get("_hidden") and a.get("text")]
        rest = [a for a in src["abilities"] if a not in printed]
        HAND[code] = {}
        for i, a in enumerate(printed):
            e = {k: v for k, v in a.items() if k not in drop}
            if not e.get("_placeholder"):
                e.pop("_todo", None)        # a real row the source kept marked (Lord = retail BT09/002#2 ...)
            e["_source"] = f"{src_code} #{i} ({folder})"
            HAND[code][i] = e
        if rest:
            HIDDEN[code] = [{**{k: v for k, v in a.items() if k not in drop}, "_source": f"{src_code} hidden ({folder})"} for a in rest]
        else:
            HIDDEN.pop(code, None)


_source_rows()
# g-gaps-5 2026-11-30: the g-gaps proven rows win over a reprint source's rows (_source_rows replaced 002 / 014 / 017 with the
# pr06 promos' text rows, so 0.1.3 shipped them text only although un-parked; commander re-parked them for 1.8.34-T)
for _c, _e in _with_remaps({_c: OWN[_c] for _c in list(_GH.ROWS) + list(getattr(_GH, "TWINS", {})) if _c in OWN}).items():
    HAND.setdefault(_c, {}).update(_e)
# 026 Mike the Shipwright: up to sixteen in a deck = card stat deck_limit 16 (master +0x64) + the no-effect text row, as
# G-BT06/042 / BT11/102 (the pr06 source PR/0481 still has the Super text row and no deck_limit: reported 2026-11-26)
HAND["G-RC01/026"][0] = {"from": "D-BT03/094#1", "_note": "the 16-copies text row (kind 1, no effect); limit = stat deck_limit 16",
                         "_close": "exact: deck_limit 16"}
STATS = {"G-RC01/026": {"deck_limit": 16}}
# 002 #1 Arc Saver Dragon "cannot be called to RC (not even superior called)": retail action 389 (status 215
# CannotCallNotThisCardAbility, DZ-BT06/044#0 step 0, a card rule) - Arc Saver has no ability that calls itself. Its pr06 source
# PR/0480 #1 is still text only (Super action 935).
HAND["G-RC01/002"][1] = {"from": "DZ-BT06/044#0", "set": {"steps": 1},
                         "clear": ["steps[1].conditions[0]", "steps[1].effects[0]", "steps[1].effects[1]"],
                         "_note": "DZ-BT06/044#0 step 0 only: action 389 on this card (status 215); its step 1 (token Momokke) cleared",
                         "_close": "INEXACT: action 389 (status 215) stops the normal call only; a call by another card's effect "
                                   "(superior call) is not stopped (vgsim's exe reading, Game.can_call)"}

# card-fixer 2026-12-03 (vgsim lead 2 grade-low guard): the exe reads a selector's grade / grade_compare only through some
# zone lows (zone_low_qualifiers 0x1400b5f50: 9, 0x11, 0x1B ...); with low 0 / 1 / 6 / 0xE the grade test is dropped.
# "if that card is a grade 3" was true for any card: grade filter 22 (= 3) on the chosen card (retail DZ-BT01/120#0: condition 0x1b0000 + filter 0x10013)
HAND["G-RC01/038"][0] = {**HAND["G-RC01/038"][0], "set": {**HAND["G-RC01/038"][0].get("set", {}),
    "steps[1].conditions[0].filters": 1, "steps[1].conditions[0].filter": "0x10016", "steps[1].conditions[0].filter_value": 3,
    "steps[1].conditions[0].grade": 0, "steps[1].conditions[0].grade_compare": 0}}
