"""Hand encodings for G-BT07 Generation Stride (Mar 2015) in mod vintage_g_bt07 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT07/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _event(key, events, note, filt=None):
    """a Super sub-event row on our event(s): their trigger(s) replaced, filters cleared (or `filt` on trigger 0); as G-BT06"""
    s = {"triggers[0].join": len(events) if len(events) > 1 else 1}
    for i, ev in enumerate(events):
        s.update({f"triggers[{i}].event": ev, f"triggers[{i}].scope": 0, f"triggers[{i}].grade": 0,
                  f"triggers[{i}].filters": 0, f"triggers[{i}].filter": 0, f"triggers[{i}].filter_value": 0})
        if i:
            s[f"triggers[{i}].join"] = 2
    if filt:
        s.update({"triggers[0].filters": 1, "triggers[0].filter": filt[0], "triggers[0].filter_value": filt[1]})
    return {"from": f"super:{key}", "set": s, "_note": f"Super row {key} on {note}"}


def _old_trigger(key, part):
    """printed RR trigger (scan): any vanguard attacks (event 150, no grade) + condition 'a vanguard with <part>'; the
    Super row has the errata shape (grade 3+ attacker with the part)"""
    return {"from": f"super:{key}", "set": {"triggers[0].event": 150, "triggers[0].grade": 0, "triggers[0].filters": 0,
                                            "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                                            "steps[0].conditions_count": 1,
                                            **at("steps[0].conditions[0]", kind=5, zone="0x20001", filters=1, filter=2,
                                                 filter_value=part, count=0, count_compare=0)},
            "_note": f"Super row {key} (soul this: draw, a vanguard +5000 EOB) on event 150 + vanguard with part {part}",
            "_close": "exact: printed text (scan), any vanguard attacks"}


def _per_count(cond_zone, filt_value, sel_zone, chooser, action, n_max, last_ge=False):
    """steps 'for each / up to the same number as' a count: one step per count 1..n_max (condition kind 7 on cond_zone,
    compare 5 =, the last one >= when last_ge), each choosing exactly / up to n cards (as G-BT06/016 #2's per-count CONT)"""
    out = {}
    for n in range(1, n_max + 1):
        c = {"kind": 7, "zone": cond_zone, "count": n, "count_compare": 1 if (last_ge and n == n_max) else 5,
             "filters": 1 if filt_value else 0, "filter": 1 if filt_value else 0, "filter_value": filt_value}
        out[n] = {"conditions_count": 1, **{f"conditions[0].{k}": v for k, v in c.items()},
                  "selects_count": 1, "selects[0].zone": sel_zone, "selects[0].number": hex(0x10000 | n),
                  "selects[0].chooser": chooser, "effects_count": 1, "effects[0].action": action,
                  "effects[0].target": "0x1b0000", "effects[0].amount": 0, "effects[0].duration": 0}
    return out


def _steps(first, per):
    """{step index: {field: value}} -> flat set keys, starting at step `first`"""
    return {f"steps[{first + i}].{k}": v for i, n in enumerate(sorted(per)) for k, v in per[n].items()}


TAITEN, BIND_TIME = 23005, 23009          # G-BT07/005, 009 (filter 1 = by name)
OWN = {
    # old-text RR triggers (scans B:\...\Updated Removed Erratas\G-BT07): parts Gavrail 446, Gurguit 441, Scharhrot 443
    "G-BT07/013": {0: _old_trigger("31159#0", 446)},
    "G-BT07/015": {0: _old_trigger("31161#0", 441)},
    "G-BT07/021": {0: _old_trigger("31167#0", 443)},
    # 004 #1 Perimore: their place 43 = "RC in the same column as this unit" = exe place 3 (as G-BT05/037)
    "G-BT07/004": {1: {"from": "super:31150#1", "set": {"steps[1].selects[0].place": 3},
                       "_note": "Super row 31150#1 with exe place 3 (same column) for their place 43", "_close": "exact"}},
    # 040 #0 Doppel Vampir: their 914 = retail action 281 (status 150: cannot call a guardian of grade == amount; G-LD02 R1)
    "G-BT07/040": {0: {"from": "super:31184#0", "set": {"steps[1].effects[0].action": 281, "steps[1].effects[0].amount": 0},
                       "_note": "Super row 31184#0 (GB1 + Darkness, soul 6+ +5000 EOB); soul 15+: retail action 281 amount 0 "
                                "(opponent cannot call grade 0 from hand to GC) on 0x26000e until end of that battle",
                       "_close": "exact"}},
    # 054 #0 Bradott: their 983 (power + the revealed card's power) = test action 1944 on select 0 = the revealed card
    "G-BT07/054": {0: {"from": "super:31197#0",
                       "set": {"steps[1].selects_count": 1, **at("steps[1].selects[0]", zone="0x1e0000", number="0x10001"),
                               "steps[1].effects_count": 1,
                               **at("steps[1].effects[0]", action=1944, target="0x210000", amount=0, duration=1)},
                       "_note": "Super row 31197#0: Unite (1000), SB1, reveal the deck top; select 0 = the revealed card, "
                                "action 1944 (test engine: + its original power) EOT; unite (filter 8 = 59) -> call, else bottom",
                       "_close": "exact (test engine action 1944)"}},
    # sub-event 11 "your other unit is placed in the same column as this unit" = 114 (RC) + 591 (VC), as G-BT06/048
    "G-BT07/032": {1: {**_event("31177#1", [114, 591], "events 114 / 591 (your other unit placed in this unit's column)"),
                       "_close": "exact: 114 (RC) + 591 (VC)"}},
    "G-BT07/087": {0: {**_event("31230#0", [114, 591], "events 114 / 591"), "_close": "exact: 114 (RC) + 591 (VC)"},
                   1: {**_event("31230#1", [114, 591], "events 114 / 591 (GB1 + Darkness)"),
                       "_close": "exact: 114 (RC) + 591 (VC)"}},
    # 008 #1 Reijy (soul): their event 0x5009e = 158 with grade == 3 (high half 5: retail 0x5010d), part Blade Wing, not Reijy
    "G-BT07/008": {1: {"from": "super:31154#1", "_note": "Super row 31154#1 (event 158 grade == 3, Blade Wing not Reijy, "
                                                         "attack did not hit -> ride this card standing)",
                       "_close": "exact: event high half 5 (grade ==) as retail 0x5010d"}},
    # 005 #2 Taiten: "up to the same number as face-up Taiten in your G zone" = select number 951 (gc1.c, test engine, built
    # for G-FC03: face-up G zone cards with this ability's card name); their 905 counter dropped
    "G-BT07/005": {2: {"from": "super:31151#2",
                       "set": {"steps[0].effects_count": 0, "steps[1].selects[0].number": hex((951 << 16) | 1),
                               "steps[1].selects[0].chooser": 256},
                       "_note": "Super row 31151#2: CB1 + flip a Taiten; retire up to N opponent's rear-guards, N = number 951 "
                                "(face-up Taiten in your G zone); grants row 4 (crit +1 while blazing) EOT",
                       "_close": "exact (test engine number 951)"}},
    # 009 #1 Bind Time Dragon: waits for a select number "cards in your bind zone" (asked c2-engine 2026-11-19); five steps
    # are the format's limit, so a per-count encoding does not fit -> text only (importer fallback) until then
}
# Time Leap (tools/mod_pipeline/time_leap.py): 043 #1 Float-gear Hippogriff (VC, the drive check reveals a grade 3: +5000,
# then choose one of your rear-guards, you may time leap it), 096 #1 Steam Knight, Mudar (GB1, hit: SC1, time leap another RG)
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from time_leap import time_leap  # noqa: E402

TL_HIDDEN = {}
for _code, _para, _key, _sel in (("G-BT07/043", 1, "31186#1", "0x30001"), ("G-BT07/096", 1, "31239#1", "0x30006")):
    _m, _d = time_leap(_key, 2, step=1, grant=True)    # 043 is a G unit, 096's cost binds it: the end-of-turn row goes to the called unit
    _m["set"].update({"steps[1].selects_count": 1, "steps[1].selects[0].zone": _sel, "steps[1].selects[0].chooser": 256,
                      "steps[1].effects[0].cond_kind": 0})    # "you may time leap it": up to one (their 2nd select + cond 18 dropped)
    _m["_close"] = "exact (time_leap.py, test engine 914 / 905)"
    OWN.setdefault(_code, {})[_para] = _m
    TL_HIDDEN[_code] = [_d]

# granted rows the importer left out because a later hidden row was flagged: grants restored, rows below (HIDDEN_OWN)
OWN.update({
    "G-BT07/003": {1: {"from": "super:31149#1", "set": {"steps[0].costs[1].filter_value": 23003},
                       "_note": "Super row 31149#1: GB2, CB1 + flip a Gavrail -> grants rows 2 + 3 EOT", "_close": "exact"}},
    "G-BT07/025": {0: {"from": "super:31171#0", "set": {"triggers[0].filter": 908, "triggers[0].filter_value": 4096},
                       "_note": "Super row 31171#0: placed on RC from the damage zone (filter 908 previous position) -> "
                                "grants row 1 EOT", "_close": "exact"}},
    "G-BT07/075": {1: {"from": "super:31218#1", "set": {"steps[0].selects[0].filter_value": 420,
                                                        "steps[1].selects[0].filter_value": 420},
                       "_note": "Super row 31218#1: an Enigman vanguard +4000 EOT; damage == 5 -> a grade 3 Enigman vanguard "
                                "gets row 2 EOT", "_close": "exact"}},
})
HIDDEN_OWN = {
    # 003 row 2 "when your card is put into your damage zone during the battle phase": their cond 402 -> 1125 (installed
    # engine: the battle number of this battle phase >= 1, false outside the battle phase; either fighter's turn); row 3 as is
    "G-BT07/003": [{"from": "super:31149#2", "set": {"steps[0].conditions[0].kind": 1125, "steps[0].conditions[0].count": 1,
                                                     "steps[0].conditions[0].count_compare": 1},
                    "_note": "row 2: event 391 (your card into your damage zone), battle phase (1125) -> up to two units +2000 EOT",
                    "_close": "exact"},
                   {"from": "super:31149#3", "_note": "row 3: Rescue 2 at the end of the battle this unit attacked",
                    "_close": "exact: action 26 deals the damage with a damage check outside the battle (retail DZ-BT04/002 #1, c2-engine 2026-11-19)"}],
    # 025 row 1: "at the end of the battle this unit attacked or boosted, if a vanguard was attacked" = events 123 (end of
    # the battle this unit attacked a vanguard) + 121 (... boosted a vanguard), retail D-BT07/014 / 017; their 0x2000002 dropped
    "G-BT07/025": [{"from": "super:31171#1",
                    "set": {"triggers[0].event": 123, "triggers[1].event": 121, "triggers[0].scope": 0, "triggers[1].scope": 0,
                            # their 699 = GB1: header keyword 56 (Rescue) stays, so the gate is our condition 1095 (the game's GB count,
                            # VC G unit included; card-fixer 2026-12-05: kind 7 on 0x470002 counted the G zone only)
                            **at("steps[0].conditions[0]", kind=1095, zone=0, count=1, count_compare=1),
                            **at("steps[0].conditions[1]", kind=0, zone=0, filters=0, filter=0, filter_value=0)},
                    "_note": "row 1: Rescue 1 on events 123 / 121 (end of the battle this unit attacked / boosted a vanguard)",
                    "_close": "exact: action 26 deals the damage with a damage check outside the battle (retail DZ-BT04/002 #1, c2-engine 2026-11-19)"}],
    "G-BT07/075": [{"from": "super:31218#2", "set": {"steps[0].effects[0].action": 281},
                    "_note": "row 2: VC attacks -> retail action 281 amount 1 (no grade 1 guardians from hand) until end of "
                             "that battle", "_close": "exact"}],
}
# ---- Rescue pieces (c2-engine 2026-11-19, G test engine gc1.c): event 944 your card damage zone -> drop (any cause), event
# 945 THIS card damage zone -> drop (heard in the drop zone, circle 9), filter 914 = put into the drop by a keyword-56 row
# (Rescue) this turn, number 953 = cards in your bind zone; filter 913 = not chosen in select 0 (later step)
RESCUED = dict(kind=5, filters=1, filter=914, filter_value=0, count=0, count_compare=0)
OWN.update({
    "G-BT07/026": {0: {"from": "super:31172#0", "set": {"triggers[0].event": 944, "triggers[0].grade": 0, "triggers[0].filters": 0,
                                                        "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                       "_note": "Super row 31172#0 on event 944 (your card damage -> drop): RC, 1/turn, SB1 draw",
                       "_close": "exact (test engine event 944)"}},
    "G-BT07/052": {1: {"from": "super:31195#1",
                       "set": {"triggers[0].event": 944, "triggers[0].grade": 0, "triggers[0].filters": 0,
                               "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                               **at("steps[1].conditions[0]", zone="0x2e0000", **RESCUED),
                               "steps[1].selects[0].filters": 0, "steps[1].selects[0].filter": 0,
                               "steps[1].selects[0].filter_value": 0},
                       "_note": "Super row 31195#1 on event 944: soul this, up to one RG +4000; the event card put there by a "
                                "Rescue row (filter 914) -> you may call it (0x2e0000)",
                       "_close": "exact (test engine event 944 + filter 914)"}},
    **{c: {0: {"from": f"super:{k}",
               "set": {"circle_count": 1, "circle": 9, "triggers[0].event": 945, "triggers[0].grade": 0,
                       "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                       "steps[0].selects[0].filters": 0, "steps[0].selects[0].filter": 0, "steps[0].selects[0].filter_value": 0,
                       **at("steps[1].conditions[1]", zone="0x210000", **RESCUED)},
               "_note": f"Super row {k} on event 945 (this card damage -> drop, drop zone circle 9): GB1, you may call this "
                        "card; if called (45) and it was put there by a Rescue row (914) -> +3000 EOT",
               "_close": "exact (test engine event 945 + filter 914)"}}
       for c, k in (("G-BT07/048", "31191#0"), ("G-BT07/051", "31194#0"))},
    # 009 #1 Bind Time Dragon: "for each card in your bind zone, your opponent chooses one of their rear-guards" = select number
    # 953 (cards in your bind zone) with retail BT03/002's opponent-chooses select (0x30018, chooser 1); their 905 step dropped
    "G-BT07/009": {1: {"from": "super:31155#1",
                       "set": {"steps[2].selects_count": 1,
                               **at("steps[2].selects[0]", zone="0x30018", number=hex((953 << 16) | 1), chooser=1),
                               "steps[2].effects_count": 1,
                               **at("steps[2].effects[0]", action=41, target="0x1b0000", amount=0, amount2=0, duration=0),
                               "steps[3].conditions_count": 0, "steps[3].selects_count": 0, "steps[3].effects_count": 0},
                       "_note": "Super row 31155#1: GB2, CB2 + SB1 + flip; bind any of your RGs, +10000 / crit 1 EOT; the opponent "
                                "puts N of their RGs on the deck bottom, N = number 953 (your bind zone); Gear Beast heart: CC2 / SC2",
                       "_close": "exact (test engine number 953)"}},
    # 091 Serpent Charmer: grant restored; row 1 below uses filter 913
    "G-BT07/091": {0: {"from": "super:31234#0", "_note": "Super row 31234#0: Darkness (1000), soul 10+: +2000; soul 15+: row 1",
                       "_close": "exact"}},
})
HIDDEN_OWN_RESCUE = {
    # 091 row 1: end of your turn, retire this: choose 13 soul cards (select 0, step 0), then ALL soul cards not chosen (filter
    # 913, step 1: a step's selects read list 0 as it was when the step began) -> deck; shuffle, draw
    "G-BT07/091": [{"from": "super:31234#1",
                    "set": {"steps[1].selects_count": 1,
                            **at("steps[1].selects[0]", zone="0x80001", filters=1, filter=913, filter_value=0, number="0x5"),
                            **at("steps[1].effects[0]", action=105, target="0x1b0000", target_filters=0, target_filter=0,
                                 target_filter_value=0)},
                    "_note": "row 1: retire this at your end of turn: keep 13 soul cards, the rest (913) to the deck, shuffle, draw",
                    "_close": "exact (test engine filter 913)"}],
}
# 018 #1 X-carivou (checker 2026-11-19): a false step-0 condition cancels the whole ability, and the discard half does not depend
# on the 30000 check -> the check is an entry condition on the shield effect (cond_kind 0x1000a = kind 10 power >=, on the
# opponent's attacker 0x20000e), step 0 has no condition; step 1 = their cost (discard a hand card, paid or not) -> +4000
for _c, _k in (("G-BT07/018", "31164#1"), ("G-BT07/S25", None)):
    if _k:
        OWN.setdefault(_c, {})[1] = {"from": f"super:{_k}",
            "set": {"steps[0].conditions_count": 0, **at("steps[0].conditions[0]", kind=0, zone=0, count=0, count_compare=0),
                    **at("steps[0].effects[0]", cond_kind="0x1000a", cond_zone="0x20000e", cond_count=30000),
                    "steps[1].conditions_count": 0, **at("steps[1].conditions[0]", kind=0, zone=0, count=0, count_compare=0)},
            "_note": "Super row 31164#1: GC placed; shield +10000 EOB only if the attacker has 30000+ (entry condition); then "
                     "discard a hand card (step 1 cost, you may) -> a vanguard +4000 EOT",
            "_close": "exact if the exe offers a later step's cost as optional (checker to probe)"}
# 058 #0 Holy Mage Connor (checker): "placed on RC or GC FROM YOUR DECK": RC half = retail event 210 (this unit placed on RC
# from your deck, BT07/007); GC half = event 6 + G test filter 908 previous position deck (bit 8) on the trigger
OWN["G-BT07/058"] = {0: {"from": "super:31201#0",
                         "set": {"triggers[0].event": 210, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                 "triggers[0].filter_value": 0, "triggers[1].filter": 908, "triggers[1].filter_value": 256},
                         "_note": "Super row 31201#0: event 210 (RC from deck) OR event 6 + filter 908 deck (GC); SB1: +5000 / "
                                  "shield +5000 EOT",
                         "_close": "INEXACT: RC half exact (retail 210); GC half = filter 908 previous position deck, checked in vgsim for a direct deck -> GC call; a card looked at first may not keep prev = deck in the exe"}}
# 098 #0 Gear Tapir (checker): "this unit cannot stand during your next stand phase" = action 146 duration 4 (33 retail rows,
# BT01/039); their duration 5 is used only with action 173
OWN["G-BT07/098"] = {0: {"from": "super:31241#0", "set": {"steps[0].effects[1].duration": 4},
                         "_note": "Super row 31241#0: bind a drop card + rest this: an opponent's rested front row RG to the "
                                  "deck bottom; this unit does not stand next stand phase (146, duration 4 as retail)",
                         "_close": "exact"}}
# 010 #1 Chronofang Tiger (B12, c2-engine-2 2026-11-19, G test engine gc1.c): opponent-side "time leap -2" = their RG to the deck
# (41), then a LATER step = retail D-PR/676 #0 step 1 on zone low 0xEF (the OPPONENT's cards, grade == last chosen - 2, ability
# owner based so chooser 257 = the opponent chooses up to one from THEIR deck), call (4, to its owner's RC), shuffle the
# opponent's deck (12 target 14, opplook.c); condition 28 (this ability put a card into the deck) = "if you do"
OWN["G-BT07/010"] = {1: {"from": "super:31156#1", "steps": {"1": "D-PR/676#0:1"},
                         "set": {"steps": 2, "steps[0].effects[0].action": 41, "steps[0].effects[0].amount": 0,
                                 "steps[0].effects[0].amount2": 0,
                                 "steps[1].conditions_count": 1, **at("steps[1].conditions[0]", kind=28),
                                 "steps[1].selects[0].zone": "0x500ef", "steps[1].selects[0].chooser": 257,
                                 "steps[1].effects_count": 2,
                                 **at("steps[1].effects[1]", action=12, target=14, amount=0, duration=0)},
                         "_note": "Super row 31156#1 (placed on VC, bind a hand card face up: an opponent's RG to their deck "
                                  "(41)) + step 1 = D-PR/676 #0 step 1 on 0x500EF: the opponent calls up to one grade -2 card, "
                                  "shuffles their deck (12 target 14)",
                         "_close": "exact (test engine 0xEF; deck high 5 with the owner switch INFERRED, check in vgsim)"}}
# 010 #0 Chronofang Tiger (c2-engine-2 2026-11-20, user approved, G test engine gc1.c action 1951): CONT VC GB2 builds status
# 591 on your player card (0x260001, the 945 shape): Stride-cost discards (cost 27) count grade +3 and go to bind face up
OWN["G-BT07/010"][0] = {"from": "super:31156#0",
                        "set": {**at("steps[0].effects[0]", action=1951, target="0x260001", amount=0, amount2=0, duration=0)},
                        "_note": "Super row 31156#0 (CONT VC GB2, their action 907) -> test engine 951: status 591, Stride "
                                 "discards count grade +3 and are bound face up",
                        "_close": "exact except: the 'may' is always taken; a Stride paid with a cost-3 discard (Sebreeze) "
                                  "is not bound (test engine 951, INFERRED in exe)"}
# 104 #0 Snow Elemental, Hyakko (c2-engine-2 2026-11-20, user approved, G test engine action 1953): ACT RC GB1, cost = bind two
# of your RC "Snow Elemental, Hyakko" (Super cost 0x20009 + name filter, remapped to 23104); arms the vanguard's next CB4+/SB6+
# ability this turn to pay nothing
OWN["G-BT07/104"] = {0: {"from": "super:31246#0",
                         "set": {**at("steps[0].effects[0]", action=1953, target=0, amount=0, amount2=0, duration=0)},
                         "_note": "Super row 31246#0 (ACT RC GB1, bind two Hyakko; their action 925) -> test engine 953: "
                                  "the vanguard's next ability with CB 4+ and SB 6+ this turn pays nothing",
                         "_close": "exact except: 'choose one' = the first such ability you use (test engine 953, INFERRED: "
                                   "an empty cost request pays nothing)"}}
# 039 #0 Nine Break Hustler (B13, c2-engine-2 2026-11-19, no engine piece): "same card name as EACH of those units" = live zone
# low 0xF7 (namesel.c 10.6.95: same name as ANY card chosen in select 0); the deck select must be a LATER step than the choice,
# so step 1 = retail BT07/017#1 step 1 (deck, up to three, into soul, shuffle) on 0x500F7 + retail 347 (+1000 per PutSoul result)
OWN["G-BT07/039"] = {0: {"from": "super:31183#0", "steps": {"1": "BT07/017#1:1"},
                         "set": {"steps": 2, "steps[0].effects_count": 0, "steps[1].selects[0].zone": "0x500f7",
                                 "steps[1].effects_count": 3, "steps[1].effects[2].index": 2,
                                 **at("steps[1].effects[2]", action=347, target="0x210000", amount=1, amount2=1000, duration=1)},
                         "_note": "Super row 31183#0 (placed on RC, GB1, up to two of your units) + step 1 = BT07/017#1 step 1 on "
                                  "zone 0x500F7 (same name as any chosen unit): up to three into soul, shuffle; this unit +1000 "
                                  "per card put into soul (347) EOT",
                         "_close": "INEXACT: no 'up to one per name' cap (three cards of one chosen name pass), as the engine's 0xF7"}}
# 050 #0 Celestial, Emergency Pegasus (item 8, c2-engine-2 2026-11-20, G test engine gc1.c): "If you put a card" = condition
# 1084 (the cards THIS ability put into the damage zone >= 1; action 137 writes no result record in retail, gc1.c hooks one);
# the Super row's shape is already the engine's (VC select, 0x5001F same name, 137 + shuffle, then heal 31): their 905 dropped,
# their 227 (PutSoul count) -> 1084
OWN["G-BT07/050"] = {0: {"from": "super:31193#0",
                         "set": {"steps[0].effects_count": 0, "steps[3].conditions[0].kind": 1084,
                                 # "choose a card on your VC" ({VC}にあるカード) = the VC circle, heart too (g-engine ruling;
                                 # 047's "choose your vanguard" stays 0x20001), c3-builder-b-2 2026-11-28
                                 "steps[1].selects[0].zone": "0x360006"},
                         "_note": "Super row 31193#0 (placed on GC, Celestial VG: choose your VC card, up to one same-name card "
                                  "from the deck into damage face up (137), shuffle; if you did (1084 >= 1): heal one damage card)",
                         "_close": "exact (test engine condition 1084; shortcut: a damage check in the same resolution counts too)"}}
# queue item 2 (c2-engine-2 2026-11-20, G test engine gc1.c, player-wide events): 951 your vanguard becomes blazing (first
# keyword-54 grant per player per turn), 952 any fighter's card put into the bind zone (both players), 953 your opponent's
# rear-guard put into the drop by a card's effect (177 re-fired to the other player). Their 499 + Super-only filter 9 dropped.
_NO_TFILT = {"triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0}
OWN["G-BT07/072"] = {1: {"from": "super:31215#1", "set": {"triggers[0].event": 1951, **_NO_TFILT},
                         "_note": "Super row 31215#1 on event 1951 (your vanguard becomes blazing): RC GB1, may put this on the "
                                  "deck bottom: draw, a unit +5000 EOT, shuffle", "_close": "exact (test engine event 1951)"}}
OWN["G-BT07/068"] = {1: {"from": "super:31211#1", "set": {"triggers[0].event": 1953, **_NO_TFILT},
                         "_note": "Super row 31211#1 on event 1953 (your opponent's RG put into the drop by a card's effect): RC "
                                  "1/turn, Dragonic Blademaster VG -> this unit gets row 3 EOT",
                         "_close": "exact (test engine event 1953; shortcut: retires only, a non-retire move to the drop is not seen)"}}
HIDDEN_OWN_ITEM2 = {
    "G-BT07/068": [{"from": "super:31211#3", "set": {"triggers[0].event": 1951, **_NO_TFILT},
                    "_note": "row 3 (given by #1): on event 1951 (your vanguard becomes blazing): CC1, this unit +4000 EOT",
                    "_close": "exact (test engine event 1951)"}]}
OWN["G-BT07/101"] = {0: {"from": "super:31244#0", "set": {"triggers[0].event": 1952, **_NO_TFILT},
                         "_note": "Super row 31244#0 on event 1952 (any fighter's card put into the bind zone): RC, +4000 EOT",
                         "_close": "exact (test engine event 1952)"}}
# 069 Doskin: no new piece: retail event 74 (your opponent's unit placed on RC) + trigger filters grade >= 2 (18) AND <= 2 (19);
# the importer already maps their 912 -> 918 (+2000 per opponent's grade 2 unit, cond zone 0x10011 grade == 2, cond_kind 0)
OWN["G-BT07/069"] = {0: {"from": "super:31212#0",
                         "set": {"triggers[0].event": 74, "triggers[0].grade": 0, "triggers[0].filters": 2,
                                 "triggers[0].filter": 18, "triggers[0].filter_value": 2,
                                 "triggers[0].filter2": 19, "triggers[0].filter2_value": 2},
                         "_note": "Super row 31212#0 on event 74 (opponent's unit placed on RC) + grade == 2 (filters 18 / 19), "
                                  "Seal Dragon VG: CC1, another RG +2000 per opponent's grade 2 unit (918) EOT",
                         "_close": "exact (retail event 74; any call source: check in vgsim)"}}
# 002 #1 Defeat Flare (G guardian): "during the battle your Overlord vanguard is attacked by your opponent's VANGUARD": their
# filter 9 0x2000002 on the attacker (zone 0x20000e) -> condition 254 (the selector's card is a vanguard, 0x1402ee070) on it
OWN["G-BT07/002"] = {1: {"from": "super:31147#1",
                         "set": {**at("steps[0].conditions[1]", kind=254, filters=0, filter=0, filter_value=0)},
                         "_note": "Super row 31147#1: placed on GC, your Overlord VC attacked (0x2002c + part), the attacker is "
                                  "a vanguard (254 on 0x20000e); CB1 + two grade 3+ Flame Dragon from drop to deck bottom -> "
                                  "retire the opponent's back row rear-guards",
                         "_close": "exact (condition 254 on the attacker: inferred from the exe case, check in vgsim)"}}
# Forerunner paragraphs: the retail row (BT09/028#0, event 330), not the Super's own
for _p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
    _s = json.loads(_p.read_text(encoding="utf-8"))
    for _i, _a in enumerate(_s["abilities"]):
        if _a.get("text", "").strip() == "{AUTO}:Forerunner" and not _a.get("_hidden"):
            OWN.setdefault(_s["code"], {})[_i] = {**FORERUNNER, "_close": "exact"}
# GB + Unite on one row keeps GB's keyword (15 / 16): a no-effect keyword-59 marker row so filter 8 = 59 ("has the unite
# ability", 054 Bradott) still sees them (G-SD02 / G-BT06 pattern)
UNITE_MARKER = {"from": "D-BT05/039#1", "set": {"keyword": 59}, "_close": "exact",
                "_note": "Unite marker row: keyword 59 (filter 8 = 59 reads it; the Unite row itself carries GB = 15 / 16)"}
for _c in ("G-BT07/001", "G-BT07/027", "G-BT07/029", "G-BT07/055", "G-BT07/061"):
    HIDDEN_OWN.setdefault(_c, []).append(UNITE_MARKER)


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
HIDDEN_OWN.update(HIDDEN_OWN_RESCUE)
HIDDEN_OWN.update(HIDDEN_OWN_ITEM2)
for _c, _rows in HIDDEN_OWN.items():   # a hand row replaces the importer's row from the same Super row (025 since cond 254)
    _mine = {r.get("from") for r in _rows if str(r.get("from", "")).startswith("super:")}
    HIDDEN[_c] = [r for r in HIDDEN.get(_c, []) if r.get("from") not in _mine] + [_with_remaps({"x": {0: r}})["x"][0] for r in _rows]
# Counter Charge (checker 2026-11-20, 0.1.6): the Super's CC = action 6 on target 1 (the player), no select -> flips nothing in
# vgsim and no retail row (211 CC rows) has that shape. Retail DZ-BT01/013 #1: select zone 0x70003 (face-down damage) number
# (N << 16) | 1, action 6 on 0x1b0000, ALONE in its step (all 226 retail CC rows; checker cc_probe 2026-11-20). Rows whose CC
# step held only the CC: select added there (CC2 = "exactly two", no retail CC2). Shared steps: the CC moves to a NEW last step
# (retail DZ-BT04/041 #1 step 1, its condition 104 = "this ability soul-blasted" dropped / replaced by the original step's
# condition) and the other effect moves into slot 0. 009 #1 is at the 5-step limit: CC stays shared (verdict: inferred).
_CC_ALONE = {"31153#2": (0, 0, 2), "31155#1": (4, 0, 2), "31199#0": (0, 0, 1), "31207#3": (0, 0, 1), "31212#0": (0, 0, 1)}
_SC1 = dict(action=7, target=1, amount=1, duration=0)
# key -> (step with the CC, new step index, the effect left in slot 0 (None: CC was the last effect), condition to copy)
_CC_SPLIT = {"31200#0": (0, 1, _SC1, dict(kind=5, zone="0x20001", filters=1, filter=2, filter_value=90)),
             "31204#1": (0, 1, None, None),
             "31211#3": (0, 1, dict(action=1, target="0x210000", amount=4000, duration=1), None),
             "31216#2": (0, 1, _SC1, None),
             "31224#1": (3, 4, None, dict(kind=80))}
_cc_done = set()
for _e in [e for encs in HAND.values() for e in encs.values()] + [e for rows in HIDDEN.values() for e in rows]:
    _k = str(_e.get("from", ""))[6:]
    if _k in _CC_ALONE:
        _s, _i, _n = _CC_ALONE[_k]
        _e["set"] = {**_e.get("set", {}), f"steps[{_s}].selects_count": 1, f"steps[{_s}].selects[0].zone": "0x70003",
                     f"steps[{_s}].selects[0].number": hex((_n << 16) | 1),
                     f"steps[{_s}].effects[{_i}].target": "0x1b0000", f"steps[{_s}].effects[{_i}].amount": 0}
        _e["_note"] = _e.get("_note", "") + f"; CC{_n} in the retail shape (select 0x70003 + action 6 on 0x1b, step {_s})"
    elif _k in _CC_SPLIT:
        _s, _n, _keep, _cond = _CC_SPLIT[_k]
        _set = {**_e.get("set", {}), "steps": _n + 1, f"steps[{_s}].effects_count": 1,
                f"steps[{_n}].conditions_count": 1 if _cond else 0}
        if _keep:
            _set.update(at(f"steps[{_s}].effects[0]", **_keep))
        _set.update(at(f"steps[{_n}].conditions[0]", **(_cond or dict(kind=0))))   # no stale 104 left in the slot
        _e["steps"] = {**_e.get("steps", {}), str(_n): "DZ-BT04/041#1:1"}
        _e["set"] = _set
        _e["_note"] = _e.get("_note", "") + f"; CC1 moved to its own step {_n} (retail DZ-BT04/041 #1 step 1)"
    else:
        continue
    _cc_done.add(_k)
assert _cc_done == set(_CC_ALONE) | set(_CC_SPLIT), (set(_CC_ALONE) | set(_CC_SPLIT)) - _cc_done
from g_grants import apply_grants  # noqa: E402   end-of-turn parts given to the called units (2026-11-18)
apply_grants(HAND, HIDDEN)
STATS = {}

# ---- 2026-11-25 g-engine P5 (commander: BT07 has no other owner) ------------------------------------------------------------
# 039 Nine-break Hustler #0: JP 「同名のカードをそれぞれ３枚まで」 = up to three cards FOR EACH chosen unit (three per name, six
# with two names), not one per name. Step 1 = two selects whose queries read select 0 as it was when the step began:
#   select 0 = deck cards named as the LAST chosen unit (low 0x1F), up to three, only when 2+ units were chosen (select-level
#              condition kind 7 >= 2 on 0x1b0000, checked before this step writes any pick; retail selects carry cond blocks);
#   select 1 = deck cards named as the FIRST chosen unit (low 0xF6), up to three. Both into the soul (22).
# Step 2 = shuffle (12) + this unit +1000 per PutSoul result of this ability (retail 347).
# shortcut: with two chosen units of the SAME name the two selects may offer the same deck card (not checked).
_h039 = {"steps": 3,
         "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 2,
         **at("steps[1].selects[0]", zone="0x5001f", number="0x30001", chooser=256, filters=0, filter=0, filter_value=0,
              filter2=0, filter2_value=0, grade=0, grade_compare=0, place=0, per=0,
              cond_kind="0x10007", cond_zone="0x1b0000", cond_count=2, cond_filters=0, cond_filter=0, cond_filter_value=0),
         **at("steps[1].selects[1]", index=1, zone="0x500f6", number="0x30001", chooser=256, filters=0, filter=0,
              filter_value=0, filter2=0, filter2_value=0, grade=0, grade_compare=0, place=0, per=0,
              cond_kind=0, cond_zone=0, cond_count=0, cond_filters=0, cond_filter=0, cond_filter_value=0),
         "steps[1].effects_count": 2,
         **at("steps[1].effects[0]", target="0x1b0000", action=22, amount=0, amount2=0, duration=0, target_number=0),
         **at("steps[1].effects[1]", index=1, target="0x1c0000", action=22, amount=0, amount2=0, duration=0, target_number=0),
         "steps[2].conditions_count": 0, "steps[2].costs_count": 0, "steps[2].selects_count": 0, "steps[2].effects_count": 2,
         **at("steps[2].effects[0]", target=1, action=12, amount=0, amount2=0, duration=0, target_number=0),
         **at("steps[2].effects[1]", index=1, target="0x210000", action=347, amount=1, amount2=1000, duration=1, target_number=0)}
HAND["G-BT07/039"][0]["set"].update(_h039)
HAND["G-BT07/039"][0]["_note"] = ("Super row 31183#0 (placed on RC, GB1, up to two of your units); step 1: up to three deck cards per "
                                  "chosen unit's name (0x1F gated on 2+ chosen, 0xF6) into soul; step 2: shuffle, +1000 per card "
                                  "put into soul (347) EOT")
HAND["G-BT07/039"][0]["_close"] = ("exact (three per chosen name: two selects, the second name gated on 2+ chosen; g-engine P5; "
                                   "shortcut: two chosen units with the same name may offer the same deck card twice)")

# 2026-11-26 c3-builder-b (commander's chooser round): the Super's "any number" / "one or more" selects (number -65535) had no
# chooser 256, so they took EVERY card (G-BT10 Engorge finding): 009 #1 step 1 "choose one or more of your rear-guards, bind
# them" (bound ALL rear-guards), 020 #1 step 1 "choose any number of your units" (Resist), 042 #1 step 2 "choose any number
# of your grade 3 guardians". SP copies (S07, S30) follow via make_sp
for _c, _i, _s in (("G-BT07/009", 1, 1), ("G-BT07/020", 1, 1), ("G-BT07/042", 1, 2)):
    _e = HAND[_c][_i]
    HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), f"steps[{_s}].selects[0].chooser": 256},
                    "_close": (_e.get("_close") or "exact") + "; chooser 256 on the player's 'any number' select (2026-11-26)"}

# 2026-12-01 card-fixer, user bug 1 (Denial Griffin retired the attacking VANGUARD): select zone high 0x20 = the battle's attacker,
# appended by target_collect 0x1400b3491 with NO query (low and filters ignored), so filter 907 0x7C never ran. High 0x8c
# (0x1400b3569) = the attacker only while on an RC (0x1401190b0) = retail DZ-BT06/086 #0 "opponent's attacking rear-guards".
for _c in ("G-BT07/016", "G-BT07/S21"):
    _e = HAND[_c][1]
    HAND[_c][1] = {**_e, "set": {**_e.get("set", {}), "steps[0].selects[0].zone": "0x8c000e", "steps[0].selects[0].filters": 0,
                                 "steps[0].selects[0].filter": 0, "steps[0].selects[0].filter_value": 0},
                   "_note": _e.get("_note", "") + "; select = retail 0x8c000e (attacking rear-guard), 907 dropped (user bug 1)",
                   "_close": "exact (retail DZ-BT06/086 select shape)"}
