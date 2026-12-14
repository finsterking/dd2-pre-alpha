"""Hand encodings for G-BT06 Generation Stride (Mar 2015) in mod vintage_g_bt06 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT06/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


def _event(key, events, note, filt=None):
    """a Super sub-event row on our event(s): their trigger(s) replaced, filters cleared (or `filt` on trigger 0); as G-BT05"""
    s = {"triggers[0].join": len(events) if len(events) > 1 else 1}
    for i, ev in enumerate(events):
        s.update({f"triggers[{i}].event": ev, f"triggers[{i}].scope": 0, f"triggers[{i}].grade": 0,
                  f"triggers[{i}].filters": 0, f"triggers[{i}].filter": 0, f"triggers[{i}].filter_value": 0})
        if i:
            s[f"triggers[{i}].join"] = 2
    if filt:
        s.update({"triggers[0].filters": 1, "triggers[0].filter": filt[0], "triggers[0].filter_value": filt[1]})
    return {"from": f"super:{key}", "set": s, "_note": f"Super row {key} on {note}"}


OWN = {
    # 042 Red-leaf Dragon: #0 = the 16-copies text row + card stat deck_limit 16 (master +0x64, as BT11/102 / BT15/102);
    # #1 = their AUTO as is (event 58, CB1, deck Red-leaf by its own id, call, shuffle, grant row 2 until end of turn)
    "G-BT06/042": {0: {"from": "D-BT03/094#1", "_note": "the 16-copies text row (kind 1, no effect); limit = stat deck_limit 16",
                       "_close": "exact: deck_limit 16"},
                   1: {"from": "super:26340#1", "_note": "Super row 26340#1 as is (grants hidden row 2)", "_close": "exact"}},
    # their action 905 = "remember the chosen card for a later step" (their own number; ours is delete.c): dropped, as G-BT05/016
    # and G-FC02; a later step reads the choice through zone low 0x1F (same name as the card chosen in select 0, BT09/010#1)
    "G-BT06/059": {0: {"from": "super:26357#0", "set": {"steps[0].effects_count": 0},
                       "_note": "Super row 26357#0 without their 905 marker (VC card -> deck 0x5001f same name, to hand, shuffle)",
                       "_close": "exact"}},
    "G-BT06/083": {1: {"from": "super:26381#1", "set": {"steps[0].effects_count": 0, "steps[1].selects[0].place": 37},
                       "_note": "Super row 26381#1 without their 905 marker: hollowed (cond 321), CB1, drop card not named "
                                "Nightstorm (filter 3 own id) -> call to place 37 (gc1.c E19, test engine: an RC this unit is not on)",
                       "_close": "exact (E19: place 37)"}},
    # 081 Signal Snake Tamer: their low 0x48 has no exe meaning -> zone low 0xE6 (gc1.c E18, test engine: grade <cmp> the
    # grade of the last card this ability revealed) with compare 5 (=)
    "G-BT06/081": {0: {"from": "super:26379#0", "set": {"steps[2].selects[0].zone": "0x800e6",
                                                         "steps[2].selects[0].grade_compare": 5},
                       "_note": "Super row 26379#0: CB1 + rest, reveal the deck top, soul card with the same grade as it "
                                "(zone low 0xE6, gc1.c E18) -> call, shuffle", "_close": "exact (E18: zone low 0xE6)"}},
    "G-BT06/002": {1: {"from": "super:26151#1", "set": {"steps[1].effects_count": 0, "steps[2].effects_count": 2,
                                                         "steps[3].selects[0].zone": "0x1001f", "steps[3].effects[0].replace_value": 31750},   # G-BT04/010 (the remap gave S08)
                       "_note": "Super row 26151#1 without their two 905 markers; step 3 'up to four with the same name as that "
                                "unit' = zone 0x1001f (same name as the card chosen in select 0)", "_close": "exact"}},
    "G-BT06/016": {1: {"from": "super:26163#1", "set": {"steps[0].effects_count": 1,
                                                         "steps[1].selects[0].number": (950 << 16) | 2},
                       "_note": "Super row 26163#1 without their 905 counter: grant row 2, 2+ face-up magia -> call up to N "
                                "soul cards +5000, soul at end of turn; N = number 950 (gc1.c E20, test engine: face-up magia "
                                "in your G zone / 2)",
                       "_close": "exact (E20: number 950)"}},
    # 090 Headstart Zombie: step 0 = native 321 (this unit is hollowed) -> search 1 to drop; step 1 = their 806 "not
    # hollowed" -> top card to drop = condition 1079 (gc1.c, test engine: card_is_hollow negated; backlog E15)
    # 079 Artilleryman #0: sub 5 "your rear-guard is put into your soul" = event 427 (into soul by your card's ability) + filter
    # 908 0x7C (from RC), as G-BT05/088; #1 needs their action 983 (power + the soul card's original power): text only
    # E16 / E17 (test engine): event 916 (otherev.c: 201 re-fired to the owner's cards = any cause, from RC), "you may" =
    # up to (chooser 256), the retire select on zone low 0xE5 (gc1.c: the triggering card's grade, compare 5) instead of
    # their 0x3C (the exe's "the card this ability put into SOUL": finds nothing once the card is in the drop zone)
    "G-BT06/079": {0: {**_event("26377#0", [916], "event 916 (otherev.c E16: your rear-guard into your soul, any cause)"),
                       **{"set": {**_event("26377#0", [916], "")["set"], "steps[0].selects[0].chooser": 256,
                                  "steps[0].conditions_count": 0,   # their "from RC" (importer -> 1074) tested THIS card: 916 is from RC
                                  # "if you do" = condition 1080 (gc1.c: this ability put a card into the drop); their 0x1F0000
                                  # kind 7 counted units this ability CALLED (never any here)
                                  "steps[1].conditions[0].kind": 1080, "steps[1].conditions[0].zone": 0,
                                  "steps[1].conditions[0].count": 1, "steps[1].conditions[0].count_compare": 1,
                                  "steps[1].selects[0].zone": "0x300e5", "steps[1].selects[0].grade_compare": 5}},
                       "_close": "exact (E16 event 916 + E17 zone low 0xE5)"}},
    # 048 Barcgal: sub 11 "your Blaster Blade is placed on VC or RC in this unit's column" = event 114 (retail: your other
    # rear-guard placed in this unit's column, D-LBT01/086) + event 591 (bt12_e1.c, shipped: your unit placed on VC in this
    # unit's column), both with filter 1 Blaster Blade (BT01/002 = 15001, same name)
    "G-BT06/048": {0: {**_event("26346#0", [114, 591], "events 114 / 591 + filter 1 Blaster Blade"),
                       **{"set": {**_event("26346#0", [114, 591], "")["set"], "triggers[0].filters": 1, "triggers[0].filter": 1,
                                  "triggers[0].filter_value": 15001, "triggers[1].filters": 1, "triggers[1].filter": 1,
                                  "triggers[1].filter_value": 15001}},
                       "_close": "exact: 114 (RC) + 591 (VC), both in this unit's column"}},
    # 077 Great Eater: sub 12 "your other rear-guard with Beast Deity {STAND}s during your battle phase" = event 60 (stands by a
    # card's ability) + 0x103 (another card) + part 162 Beast Deity, gated by condition 152 (it is your battle phase)
    "G-BT06/077": {0: {**_event("26375#0", ["0x103003c"], "event 60 + 0x103 + part Beast Deity", filt=(2, 162)),
                       **{"set": {**_event("26375#0", ["0x103003c"], "", filt=(2, 162))["set"], "steps[0].conditions_count": 1,
                                  "steps[0].conditions[0].kind": 152}},
                       "_close": "exact: battle-phase gate = condition 152"}},
    # 036 Cat Knight in High Boots (Soul, magia): sub 8 "your other unit is placed on VC" = event 42 (your vanguard placed)
    "G-BT06/036": {0: {**_event("12539#0", [42], "event 42 (your vanguard placed), from the soul"), "_close": "exact"}},
    # 015 Break-pass printed text has no "grade 3 or greater" (the importer's EVENT25_GRADE added filter 18 from the errata row)
    "G-BT06/015": {0: {"from": "super:12518#0", "set": {"triggers[0].event": 25, "triggers[0].grade": 0, "triggers[0].filters": 1,
                                                        "triggers[0].filter": "0x10002", "triggers[0].filter_value": 419,
                                                        "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
                       "_note": "Super row 12518#0 (printed RC AUTO) on event 25 + part Victor, no grade filter (original printing)",
                       "_close": "exact"}},
    # 024 Llew: "boosted by Barcgal OR Flogal": the exe ANDs a trigger's filter pairs (join 0x20002 is never read) -> two trigger
    # records on event 54, one part each (DZ-BT08/038's shape)
    "G-BT06/024": {0: {"from": "super:26166#0",
                       "set": {"triggers[0].join": 2, "triggers[0].filters": 1, "triggers[0].filter": 2, "triggers[0].filter_value": 476,
                               "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
                               "triggers[1].join": 2, "triggers[1].event": 54, "triggers[1].filters": 1, "triggers[1].filter": 2,
                               "triggers[1].filter_value": 477},
                       "_note": "Super row 26166#0 with its OR pair split into two event-54 triggers (part Barcgal / part Flogal)",
                       "_close": "exact"}},
    # a false STEP-0 condition cancels the whole ability (vgsim / exe): "if hollowed" is on step 0's entries instead
    # (entry condition 321 = cond_kind on the select and both effects), so step 1 ("if not", 1079) is still reached
    "G-BT06/090": {1: {"from": "super:26388#1", "set": {"steps[1].conditions[0].kind": 1079,
                                                         "steps[1].conditions[0].count": 0, "steps[1].conditions[0].count_compare": 0,
                                                         "steps[0].conditions_count": 0,
                                                         "steps[0].selects[0].cond_kind": 321,
                                                         "steps[0].effects[0].cond_kind": 321,
                                                         "steps[0].effects[1].cond_kind": 321},
                       "_note": "Super row 26388#1: hollowed (entry condition 321) -> search to drop; not hollowed (step 1 "
                                "condition 1079 gc1.c, test engine; backlog E15 done) -> top card to drop",
                       "_close": "exact (test engine condition 1079)"}},
    # 2026-11-19 audit: the importer's cond 1074 (this card's previous position was RC) only fits "put into the drop zone from
    # RC" rows; on these it was always false (029 #1 never resolved in 7,800 fights, 065 #0 never on, 035 #0 never resolved)
    "G-BT06/029": {1: {"from": "super:26332#1", "set": {"steps[0].conditions[1].kind": 0, "steps[0].conditions[1].count": 0,
                                                       "steps[0].conditions[1].count_compare": 0},
                       "_note": "Super row 26332#1 without cond 1074: event 33 (your other unit stood by an ability) + part "
                                "Raizer, this unit in Legion (1006)",
                       "_close": "exact: event 33 = stood by an ability (only your own cards stand your units)"}},
    # 001 #1: their granted CONT (row 3) was flagged; ours = Mephisto 016 #2's shape (one +N effect per face-up copy, cond
    # count 1..4 on G zone face-up cards named X) for "front row +2000 per face-up Aerial Divine Knight, Altmile" (2026-11-19)
    "G-BT06/001": {1: {"from": "super:26150#1", "set": {"steps[0].effects_count": 2, "steps[0].effects[1].index": 1,
                                                       "steps[0].effects[1].action": 88, "steps[0].effects[1].target": "0x210000",
                                                       "steps[0].effects[1].amount": 3, "steps[0].effects[1].duration": 1},
                       "_note": "Super row 26150#1, heart Altmile -> grants hidden rows 2 (AUTO) and 3 (CONT, ours)",
                       "_close": "exact: rows 2 + 3 granted until end of turn"}},
    # 099 #0: their granted CONT was flagged; ours = hidden row 1 below
    "G-BT06/099": {0: {"from": "super:26397#0", "set": {"steps[0].effects[0].action": 88, "steps[0].effects[0].target": "0x1b0000",
                                                       "steps[0].effects[0].amount": 1, "steps[0].effects[0].duration": 1},
                       "_note": "Super row 26397#0: drop normal unit to deck top, a bloom unit (filter 8 = 52) gets hidden row 1",
                       "_close": "exact (row 1: other same-name rear-guards, counts 1..4)"}},
    # 100 #0 Maiden of Rambler: grade +1 (not +2) and only with a "Maiden of" vanguard; the importer maps every Super 833 to +2
    "G-BT06/100": {0: {**STRIDE_GRADE, "set": {"steps[0].effects[0].amount": 2, "steps[0].conditions_count": 1,
                                               "steps[0].conditions[0].kind": 5, "steps[0].conditions[0].zone": "0x20001",
                                               "steps[0].conditions[0].filters": 1, "steps[0].conditions[0].filter": 2,
                                               "steps[0].conditions[0].filter_value": 468},
                       "_note": "retail DZ-SS02/009#0 (action 206) at amount 2 (a grade 1 counts as grade 2 = grade +1) + "
                                "condition: a vanguard with 'Maiden of' (part 468)",
                       "_close": "exact (the CONT's condition gates the status; vgsim stride_grade reads it too, g-engine "
                                 "2026-11-26 833 re-check)"}},
    # 079 #1 Artilleryman: action 1944 (G test engine, 2026-11-19: + the ORIGINAL power of the first card chosen in select 0)
    "G-BT06/079#1": {1: {"from": "super:26377#1",
                       "set": {"triggers[0].event": 916, "triggers[0].scope": 0, "triggers[0].grade": 0,
                               "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                               "steps[0].selects_count": 1, **at("steps[0].selects[0]", zone="0x2e0000", number="0x10001"),
                               "steps[0].effects_count": 1, **at("steps[0].effects[0]", action=1944, amount=0, target="0x210000",
                                                                 duration=1)},
                       "_note": "Super row 26377#1 on event 916 (as #0): select 0 = the event card, action 1944 on this unit EOT",
                       "_close": "exact (test engine action 1944)"}},
    # 007 / S05 Danshark #0: the Super's own grant (action 88 row 2) kept; row 2 = hidden HIDDEN_OWN below
    **{c: {0: {"from": "super:26156#0", "set": {"keyword": 15, "steps[0].conditions[0].kind": 0,
                                                 "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0},
               "_note": "Super row 26156#0: Rush (event 76, GB1) gives hidden row 2 until end of turn",
               "_close": "exact"}} for c in ("G-BT06/007", "G-BT06/S05")},
    # 021 #0 Thuria: TEXT ONLY since 2026-12-11. The 915 row (AUTO placed on RC, up to one of your units, action 915 on this
    # unit) CRASHED the game (user, I: 15:55): 915 hands the game action 236 from an effect; the status 119 it makes has a NULL
    # name (+0x30) and the next CONT sweep's card_extra_names 0x140115a40 -> 0x1401127c0 wcslen(NULL). Retail uses 236 only in
    # CONT rows with a fixed card id. Back to the 915 row once the engine names that status (notes/sets/g_parked_abilities.json).
    "G-BT06/021": {0: {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
                       "_note": "text only (2026-12-11): it was super:12524#1 + gc1.c action 915, which crashed the game "
                                "(status 119 with no name, wcslen(NULL) in card_extra_names)",
                       "_close": "INEXACT: text only (action 915 crashed the game; needs an engine piece)"}},
    # 058 #0 Abyss Summoner: their event 499 sub 10 -> event 917 (G test engine, 2026-11-19: your OTHER rear-guard put into
    # the drop for the cost of your card's ability), RC, 1/turn, GB1, Claret Sword Dragon vanguard: CC1 / SC1, +3000 EOT
    "G-BT06/058": {0: {"from": "super:26356#0",
                       "set": {"triggers[0].event": 917, "triggers[0].grade": 0, "triggers[0].filters": 0,
                               "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                               "steps[0].conditions[0].filter_value": 440},
                       "_note": "Super row 26356#0 on event 917 (test engine) + Claret Sword Dragon vanguard (part 440)",
                       "_close": "exact (test engine event 917)"}},
    # 104 Twitterun (G test engine gc1.c, 2026-11-19 engine-requests): #0 ACT RC [rest]: grade 3 vanguard, no face-up G
    # zone card, condition 1081 (no unit placed on the opponent's VC in their preceding ride phase) -> draw 1, action 1946
    # (this unit to its owner's G zone face up); #1 the engine counts 946 cards for Generation Break (no-effect row);
    # #2 circle 23 (face up in the G zone), event 941 (grade 3+ placed on your opponent's VC) -> action 20 to the drop
    "G-BT06/104": {0: {"from": "super:26402#0",
                       "set": {"steps[0].conditions[2].kind": 1081, "steps[0].conditions[2].count_compare": 0,
                               "steps[0].effects[1].action": 1946},
                       "_note": "Super row 26402#0: their cond 807 -> 1081, their action 207 -> 946 (test engine)",
                       "_close": "exact (test engine condition 1081 + action 1946)"},
                   1: {"from": "D-BT05/039#1", "set": {"keyword": 0},
                       "_note": "no-effect row: the test engine counts every card action 1946 put into the G zone for "
                                "Generation Break (their action 913)",
                       "_close": "INEXACT (shortcut): only Generation Break sees it as a G unit"},
                   2: {"from": "super:26402#2",
                       "set": {"triggers[0].event": 941, "triggers[0].scope": 0, "triggers[0].grade": 0,
                               "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                               "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
                       "_note": "Super row 26402#2: circle 23 (face up in the G zone), event 941 (test engine) -> action 20",
                       "_close": "exact in vgsim (test engine event 941 + circle 23; exe target 0x23 for a G-zone card inferred)"}},
    "G-BT06/065": {0: {"from": "super:26363#0", "set": {"steps[0].conditions[0].kind": 0},
                       "_note": "Super row 26363#0 without cond 1074: GB1 CONT, retired for a cost counts as two (action 68)",
                       "_close": "exact: action 68 amount 2 (retail cost_weight)"}},
    "G-BT06/035": {0: {"from": "super:12538#0", "set": {"steps[0].conditions[0].kind": 0, "triggers[0].event": 223,
                                                       "triggers[0].filters": 1, "triggers[0].filter": 8,
                                                       "triggers[0].filter_value": 28},
                       "_note": "Super row 12538#0 on event 223 (this unit placed on RC by your card's ability, filter on "
                                "the source) + filter 8 = 28 (the source has a magia row) for their 'by your magia ability'",
                       "_close": "exact: placed by an ability of a card with magia (every magia call in the set is its "
                                 "magia ability)"}},
}
AERIAL_ALTMILE = 31743                  # G-BT04/003 (filter 1 = by name: G-BT04/S01 counts too)
HIDDEN_OWN = {
    "G-BT06/042": [{"from": "super:26340#2", "_note": "Super row 26340#2: +1000 per other same-name unit (retail action 315, as BT04/079)",
                    "_close": "exact"}],
    "G-BT06/001": [{"from": "super:26163#2",
                    "set": {**{f"steps[{s}].effects[{e}].{k}": v for s, e in ((0, 0), (0, 1), (0, 2), (1, 0))
                               for k, v in (("cond_filter_value", AERIAL_ALTMILE), ("amount", 2000), ("target", "0xc0007"))}},
                    "_note": "row 3 given by #1: Mephisto 016 #2's CONT (during your turn, +N per face-up copy in the G zone, "
                             "1..4) on 'Aerial Divine Knight, Altmile', +2000 to your front row units (0xc0007, as 011 #0)",
                    "_close": "exact"}],
    # 099's given CONT "+2000 for each of your other rear-guards with the same card name": SR02 #2's shape (DZ-BT02/061#0,
    # zone low 0x82 = other than this card with its name) on zone high 3 (rear-guards), one step per count 1..4
    "G-BT06/099": [{"from": "DZ-BT02/061#0",
                    "set": {"kind": 0, "circle_count": 2, "circle": "0x20001", "steps": 4,
                            **{k: v for n in range(4) for k, v in {
                                f"steps[{n}].conditions_count": 1, f"steps[{n}].effects_count": 1,
                                **at(f"steps[{n}].conditions[0]", kind=7, zone="0x30082", count=n + 1, count_compare=1),
                                **at(f"steps[{n}].effects[0]", action=1, target="0x210000", target_compare=0, amount=2000,
                                     duration=0)}.items()}},
                    "_note": "row 1 given by #0: +2000 per other same-name rear-guard (kind 7 on 0x30082, counts 1..4, "
                             "SR02 #2 / DZ-BT02/061#0 shape)",
                    "_close": "exact up to four other same-name rear-guards (a VC holder with five: CONTs apply 4 steps)"}],
    # Danshark's given AUTO (hits a vanguard, CB1, retire an opponent's rear-guard with power <= this unit's): G-FC02/036
    # Dragotwist's shape: their 443 (note this unit's power) -> select 0 = this unit; their filter 27 -> gbt01.c 903
    **{c: [{"from": "super:26156#2",
            "set": {"steps[0].effects_count": 0, "steps[0].selects_count": 1,
                    **at("steps[0].selects[0]", zone="0x210000", number="0x10001", chooser=256),
                    "steps[1].selects[0].filter": 903, "steps[1].selects[0].filter_value": 0},
            "_note": "row 2 given by #0: Super row 26156#2, select this unit, then an opponent's rear-guard with power <= it "
                     "(filter 903, installed gbt01.c) -> retire",
            "_close": "exact"}] for c in ("G-BT06/007", "G-BT06/S05")},
}
# Keyword markers (2026-11-19): the importer put Generation Break (keyword 15 / 29) in the keyword slot of the Super's Brave 57,
# Rush 51 and Magia 28 rows, so "a card with the X ability" (filter 8 = 57 / 51 / 28: 011, 046, 007 #1, 066, 073, 034, 035)
# matched nothing; each card that prints the keyword gets a no-effect marker row with it (032 / 078 only grant Rush: their
# granted rows keep 51; 016 Mephisto's own magia row keeps 28)
for _kw, _name, _codes in ((57, "Brave", ("003", "011", "012", "023", "025", "026", "045", "047", "050", "S01", "S09")),
                           (51, "Rush", ("007", "068", "069", "070", "S05")),
                           (28, "Magia", ("017", "018", "034", "035", "036", "S10")),
                           (52, "Bloom", ("010", "022", "043", "095", "103", "S08", "S12"))):
    for _c in _codes:
        HIDDEN_OWN.setdefault(f"G-BT06/{_c}", []).append(
            {"from": "D-BT05/039#1", "set": {"keyword": _kw}, "_close": "exact",
             "_note": f"{_name} marker row: keyword {_kw} (filter 8 = {_kw} reads it)"})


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


OWN["G-BT06/079"][1] = OWN.pop("G-BT06/079#1")[1]      # 079 #1 (action 1944) next to #0's entry above
HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
for _c, _rows in HIDDEN_OWN.items():
    HIDDEN[_c] = HIDDEN.get(_c, []) + [_with_remaps({"x": {0: r}})["x"][0] for r in _rows]
import sys as _sys  # noqa: E402
_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from g_grants import apply_grants  # noqa: E402   end-of-turn parts given to the called units (2026-11-18)
apply_grants(HAND, HIDDEN)
# Cat Knight #1 schedules the same hidden row 2 that g_grants turned into a given row: give it to the unit #1 called
HAND["G-BT06/036"][1] = {**HAND["G-BT06/036"][1], "set": {**HAND["G-BT06/036"][1].get("set", {}),
                         "steps[1].effects[0].action": 88, "steps[1].effects[0].target": "0x6b0000",
                         "steps[1].effects[0].amount": 2, "steps[1].effects[0].duration": 1}}
# 018 / S10 Hoop Master #2: their place 40 (Super-only, "a front row RC") -> exe place 2 (open front RC); its end-of-turn
# "into soul" row is given to the called unit (g_grants.py)
for _c, _k in (("G-BT06/018", "12521#2"), ("G-BT06/S10", "26411#2")):
    HAND[_c][2] = _with_remaps({"x": {0: {"from": f"super:{_k}", "set": {"steps[1].selects[0].place": 38},
                                          "_note": f"Super row {_k} with place 38 (gc1.c, test engine: any front row RC) "
                                                   "for their place 40",
                                          "_close": "exact (place 38)"}}})["x"][0]
for _c in ("G-BT06/018", "G-BT06/S10"):
    HAND[_c][2]["set"].update({"steps[2].effects[0].action": 88, "steps[2].effects[0].target": "0x6b0000",
                               "steps[2].effects[0].amount": 3, "steps[2].effects[0].duration": 1})   # as g_grants.py
# 019 Negrolazy's given row "put into your drop zone due to the effect of a hollow ability": exe event 412 (this hollowed
# unit is retired from RC; retreat_events 0x140338cfb, fired before 144 so the given row is still there) instead of their
# event 144 + 1074 (2026-11-19, engine-requests)
_r = HIDDEN["G-BT06/019"][1]
_r["set"] = {**_r.get("set", {}), "triggers[0].event": 412, "steps[0].conditions[0].kind": 0}
_r["_note"] = _r.get("_note", "") + "; event 412 (this hollowed unit retired from RC), no 1074"
_r["_close"] = "INEXACT (shortcut): a hollowed unit retired by any other effect counts too"
STATS = {"G-BT06/042": {"deck_limit": 16}}      # Red-leaf Dragon: up to sixteen in a deck

# ---- 2026-11-22 gfix-sets-a (gfix-engine-5, notes gfix_engine5_move_flags_20261122.md): 097 Cropmaker #0 in the SAME-STEP shape.
# The Super row retired select 0's card in step 0, and the retire (PutDrop) bumps its version, so the exe purged list 0 and step 1's
# 0x5001f name search found nothing IN GAME. Now one step as retail D-LBT01/045#0: select 0 = your other bloom rear-guard, select 1 =
# deck cards with its name (0x5001f, up to two, open RC), then retire 0x1b0000, call 0x1c0000, those units +3000 EOT; step 1 shuffle
HAND["G-BT06/097"][0] = {"from": "super:26395#0",
    "set": {"steps": 2, "steps[0].selects_count": 2,
            **at("steps[0].selects[0]", zone="0x30006", filters=1, filter=8, filter_value=52, number="0x10001", chooser=256, place=0),
            **at("steps[0].selects[1]", zone="0x5001f", filters=0, filter=0, filter_value=0, number="0x20002", chooser=256, place=1),
            "steps[0].effects_count": 3,
            **at("steps[0].effects[0]", target="0x1b0000", action=15, amount=0, duration=0),
            **at("steps[0].effects[1]", target="0x1c0000", action=4, amount=0, duration=0),
            **at("steps[0].effects[2]", target="0x1f0000", action=1, amount=3000, duration=1),
            "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
            **at("steps[1].effects[0]", target=1, action=12, amount=0, duration=0)},
    "_note": "Super row 26395#0 rebuilt in the same-step shape (D-LBT01/045#0): choose a bloom RG + up to two same-name deck cards, "
             "retire the RG, call them to open RC, +3000 EOT, shuffle",
    "_close": "exact (same-step name search: list 0 is read before the retire moves the card, gfix-engine-5)"}

# 2026-11-22 gfix-checker-4: a call-mode select picks its circles AT SELECT TIME (before effect 0's retire), so place 1 (open RC
# only) calls nothing on a full board. Rough until gfix-engine-5 names an exe order: place 0 (any RC; the retired unit's circle
# can be chosen, a call onto another occupied RC retires that unit)
HAND["G-BT06/097"][0]["set"]["steps[0].selects[1].place"] = 0
HAND["G-BT06/097"][0]["_close"] = ("INEXACT: the calls may go to occupied RCs (the old unit is retired), the card says separate open "
                                   "RC; circles are picked before the retire frees one (gfix-checker-4)")

# 2026-11-22 gfix-engine-5 (exe-read): a call picks its circles only from a call-mode select AT select time, so the circle must be
# picked in a step AFTER the retire. Exe-native two steps: step 0 select your bloom RG, retire (15) THEN remember (174, its own
# store at game+0x6B0+0x2588, not purged; recorded as it is in the drop); step 1 (kind 159 = remembered, retail BT08/028#1)
# select 0 = the remembered card (0x3f0000, DZ-BT03/035#1), select 1 = deck same name (0x5001f) up to two, call to open RC
# (place 1: the retired unit's RC is free now), +3000 EOT, shuffle
HAND["G-BT06/097"][0] = {"from": "super:26395#0",
    "set": {"steps": 2, "steps[0].selects_count": 1,
            **at("steps[0].selects[0]", zone="0x30006", filters=1, filter=8, filter_value=52, number="0x10001", chooser=256, place=0),
            "steps[0].effects_count": 2,
            **at("steps[0].effects[0]", target="0x1b0000", action=15, amount=0, duration=0),
            **at("steps[0].effects[1]", target="0x1b0000", action=174, amount=0, duration=0),
            "steps[1].conditions_count": 1,
            **at("steps[1].conditions[0]", kind=159, zone=0, filters=0, filter=0, filter_value=0, count=0, count_compare=0),
            "steps[1].costs_count": 0, "steps[1].selects_count": 2,
            **at("steps[1].selects[0]", zone="0x3f0000", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                 number="0x10001", chooser=0, place=0),
            **at("steps[1].selects[1]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                 number="0x20002", chooser=256, place=1),
            "steps[1].effects_count": 3,
            **at("steps[1].effects[0]", target="0x1c0000", action=4, amount=0, duration=0),
            **at("steps[1].effects[1]", target="0x1f0000", action=1, amount=3000, duration=1),
            **at("steps[1].effects[2]", target=1, action=12, amount=0, duration=0)},
    "_note": "Super row 26395#0 in gfix-engine-5's exe order: retire the bloom RG then remember it (174); next step the remembered "
             "card's name (0x3f0000 + 0x5001f), up to two called to open RC, +3000 EOT, shuffle",
    "_close": "exact: exe 0x3F read pinned by gfix-engine-6 2026-11-22 (mode 2 drops a remembered card that moved after 174; "
              "174 runs after the retire, so the drop copy passes); vgsim mirrors the version check, scenario on 0.1.12 = "
              "retire, call, +3000 (c2-builder 2026-11-25)"}
# 2026-11-25 c2-builder: the HEAL deck-limit text rows kept a stale "_todo" from apply_preview (same text as retail BT06/060#0)
for _c in ("G-BT06/064", "G-BT06/076"):
    HAND.setdefault(_c, {})[0] = {"from": "BT06/060#0", "_close": "exact: HEAL deck-limit text row (no effect), retail BT06/060#0"}
# card-fixer 2026-12-03 (vgsim lead 2 filter-pair guard): trigger pair 2 = the Super's event-499 marker (filter 9 0x780002FA) left
# past filters = 1; the game ignores it, column / "other" come from events 114 / 591 and 0x103 -> cleared (no change in game)
for _c in ("G-BT06/048", "G-BT06/077"):
    HAND[_c][0] = {**HAND[_c][0], "set": {**HAND[_c][0].get("set", {}), "triggers[0].filter2": 0, "triggers[0].filter2_value": 0}}
# 2026-12-07 night gc-grant review (notes/handoffs/g_text_only_20261207/stage_gc_grant.py) edited the SPECS only, so a full
# rebuild (apply_hand) undid it on 2026-12-11; kept here so rebuilds match what 1.8.54-T shipped (parked in g_parked_abilities.json).
# A GC guardian's 88 grant to another unit dies once the guardian leaves the GC (replay 165938 Kundalini; vgsim grant_alive).
HAND.setdefault("G-BT06/014", {})[2] = {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
                                        "_note": "text only (2026-12-07 night gc-grant review): it was super:26162#2; its effect "
                                                 "gives the rear-guard's guard-step AUTO with action 88 from the GC (dead grant)",
                                        "_close": "INEXACT: text only (a GC -> other unit grant cannot fire in game; parked)"}
for _c in ("G-BT06/018", "G-BT06/S10"):     # Hoop Master: the called unit's 'end of turn -> soul' grant emptied, the rest exact
    HAND[_c][2]["set"].update({f"steps[2].effects[0].{_k}": 0
                               for _k in ("action", "target", "amount", "duration", "cond_kind", "cond_count")})
    HAND[_c][2]["_close"] = ("INEXACT: the called unit's 'end of turn -> soul' is not built (a GC -> other unit grant cannot "
                             "fire in game; parked); the rest exact")
