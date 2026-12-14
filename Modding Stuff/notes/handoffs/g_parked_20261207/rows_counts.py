"""F2 counts (2026-12-07 night, parked G rows -> real effects): the rows of family counts, written to the card JSONs.
Run from anywhere: C:/Python314/python.exe -E -X utf8 rows_counts.py        (idempotent; --check = only compare)

ROWS[code][idx] = the visible row (text / text_jp kept from the card), CHOICES[code] = the card's "choices" entries (option
selects show nothing without them, BRIEF late notes). No hidden rows. The integrator copies ROWS / CHOICES into each set's
hand_encodings.py (sync_hand.py), as stage_heritage_purge.py did.
Engine numbers (output/engines/engine_g_test/gx_counts.c): action 1978 (remember the targets that pass test `amount`, then a
zone 0x3F select), numbers 973 / 975-979. Everything else: retail or shipped gc1.c numbers (918, 954, 959, 964, 1094, 1095,
1935, 1936, filters 912 / 913). Each row is written in full: every step of the template is cleared first, then set.
"""
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
SETS = MS / "sets"

FILES = {   # code -> (glob under sets, card id)
    "G-BT12/010": ("g_bt12_*/cards/*/G-BT12_010_*.json", 24760),
    "G-BT12/S08": ("g_bt12_*/cards/*/G-BT12_S08_*.json", 24878),
    "G-BT12/020": ("g_bt12_*/cards/*/G-BT12_020_*.json", 24770),
    "G-BT12/S12": ("g_bt12_*/cards/*/G-BT12_S12_*.json", 24882),
    "G-BT12/023": ("g_bt12_*/cards/*/G-BT12_023_*.json", 24773),
    "G-BT12/005": ("g_bt12_*/cards/*/G-BT12_005_*.json", 24755),
    "G-BT12/S03": ("g_bt12_*/cards/*/G-BT12_S03_*.json", 24873),
    "G-BT12/014": ("g_bt12_*/cards/*/G-BT12_014_*.json", 24764),
    "G-BT12/S10": ("g_bt12_*/cards/*/G-BT12_S10_*.json", 24880),
    "G-FC04/003": ("g_fc04_*/cards/*/G-FC04_003_*.json", 25303),
    "G-BT13/028": ("g_bt13_*/cards/*/G-BT13_028_*.json", 25828),
    "G-BT13/105": ("g_bt13_*/cards/*/G-BT13_105_*.json", 25905),
    "G-EB03/065": ("g_eb03_*/cards/*/G-EB03_065_*.json", 26265),
    "G-EB03/002": ("g_eb03_*/cards/*/G-EB03_002_*.json", 26202),
    "G-EB02/011": ("g_eb02_*/cards/*/G-EB02_011_*.json", 26011),
    "G-BT14/019": ("g_bt14_*/cards/*/G-BT14_019_*.json", 26419),
    "G-BT14/043": ("g_bt14_*/cards/*/G-BT14_043_*.json", 26443),
    "G-BT14/053": ("g_bt14_*/cards/*/G-BT14_053_*.json", 26453),
    "G-CB07/013": ("g_cb07_*/cards/*/G-CB07_013_*.json", 26713),
    "G-CB07/039": ("g_cb07_*/cards/*/G-CB07_039_*.json", 26739),
}
IDX = {"G-BT12/010": 1, "G-BT12/S08": 1, "G-BT12/020": 1, "G-BT12/S12": 1, "G-BT12/023": 1, "G-BT12/005": 1, "G-BT12/S03": 1,
       "G-BT12/014": 0, "G-BT12/S10": 0, "G-FC04/003": 1, "G-BT13/028": 1, "G-BT13/105": 0, "G-EB03/065": 1, "G-EB03/002": 2,
       "G-EB02/011": 1, "G-BT14/019": 2, "G-BT14/043": 1, "G-BT14/053": 0, "G-CB07/013": 1, "G-CB07/039": 0}

# our name parts (the Super's by their Japanese text, import_super.py's way) / races
PART_MAIDEN, PART_CELESTIAL, PART_MACHINING, PART_DIM_ROBO, PART_PRISM = 468, 214, 116, 127, 101
RACE_GEAR_BEAST = 13
KW_REVELATION, KW_DARKNESS, KW_BRAVE, KW_RESCUE = 69, 55, 57, 56
GB = {1: 15, 2: 16, 3: 31}                         # header keyword of Generation Break N (import_super.GB_KEYWORD)
ID_VALEOS = 25813                                  # G-BT13/013 Blue Wave Marshal, Valeos
ACT_REMEMBER = 1978                                # gx_counts.c
NUM_STEP0_SUM, NUM_UNTIL_2ND_G1, NUM_UNTIL_OPTION, NUM_HAND_DIFF, NUM_SOUL_4, NUM_STOOD_X2 = 973, 975, 976, 977, 978, 979
NUM_GZ_UP, NUM_GZ_UP_PLUS1, NUM_BIND, NUM_STEP1_COND0 = 954, 964, 953, 959   # gc1.c


def num(n, mode):
    return hex((n << 16) | mode)


def heart(f, v):                                   # "your heart card is / has X" (import_super: their 733 -> kind 5 on 0x360006)
    return {"kind": 5, "zone": "0x360006", "filters": 1, "filter": f, "filter_value": v}


def gz_face_up_cost(cid=None):                     # [Choose a face down card (with the same card name as this unit) from your
    c = {"cost": "0x1001c", "zone": "0x470003"}    # G zone, and turn it face up] (cost 28, the shipped G rows' shape)
    if cid:
        c.update({"filters": 1, "filter": 1, "filter_value": cid})
    return c


def row(base, steps, header=None):
    """a full spec: the template's header (+ `header`), every template step cleared, then `steps` set entry by entry"""
    s = dict(header or {})
    s["steps"] = len(steps)
    for k, st in enumerate(steps):
        for part in ("conditions", "costs", "selects", "effects"):
            ents = st.get(part, [])
            s[f"steps[{k}].{part}_count"] = len(ents)
            for i, e in enumerate(ents):
                for fld, v in e.items():
                    s[f"steps[{k}].{part}[{i}].{fld}"] = v
    return {"from": base, "clear": [f"steps[{k}]" for k in range(5)], "set": s}


ROWS, CHOICES = {}, {}

# ---------------------------------------------------------------- G-BT12/010 / S08 Lieta #1
for code in ("G-BT12/010", "G-BT12/S08"):
    ROWS[code] = {1: {**row("super:16812#1", [
        {"costs": [{"cost": "0x10001"}, gz_face_up_cost(FILES[code][1])],
         "selects": [{"zone": "0x40001", "number": "0x10001", "chooser": 256}],
         "effects": [{"target": "0x1b0000", "action": 22},
                     {"target": "0x50001", "action": ACT_REMEMBER, "amount": 4}]},
        {"selects": [{"zone": "0x3f0000", "number": num(NUM_GZ_UP_PLUS1, 2), "chooser": 256}],
         "effects": [{"target": "0x1b0000", "action": 4}, {"target": 1, "action": 12}]},
        {"conditions": [{"kind": 7, "zone": "0x470002", "count": 2, "count_compare": 1}],
         "selects": [{"zone": "0x10001", "number": "0x30001"}],
         "effects": [{"target": "0x1b0000", "action": 1, "amount": 3000, "duration": 1}]}]),
        "_note": "ACT VC 1/turn, CB1 + this name's face-down G zone card face up (cost 28 on 0x470003, filter 1 = this card). Step 0: up "
                 "to one hand card into soul (22), then gx_counts.c 1978 mode 4 on your deck (0x50001): the deck cards that share a "
                 "name (cards_share_name 0x140115390) with a soul card or with this unit are remembered (174 slot 0). Step 1: call up "
                 "to 964 (gc1.c: face-up G zone cards + 1) of them (zone 0x3F, mode 2) to separate RC, shuffle. Step 2: 2+ face-up "
                 "G zone cards (kind 7 on 0x470002) -> three of your units +3000 until end of turn",
        "_close": "INEXACT (shortcut): the unit does not really get the soul cards' names (status 119 per name would need one act "
                  "per name); only the search reads them: deck cards named like a soul card or this unit are offered. Checked by "
                  "the tools, not seen in game"}}

# ---------------------------------------------------------------- G-BT12/020 / S12 Gear Glare #1
for code in ("G-BT12/020", "G-BT12/S12"):
    gb = heart(7, RACE_GEAR_BEAST)
    rem = {"target": "0x3000e", "action": ACT_REMEMBER, "amount": 5, "amount2": NUM_BIND}
    pick = {"conditions": [gb], "selects": [{"zone": "0x3f0000", "number": "0x10001", "chooser": 256}],
            "effects": [{"target": "0x1b0000", "action": 41}, rem]}
    last = {"conditions": [gb], "selects": [{"zone": "0x3f0000", "number": "0x10001", "chooser": 256}],
            "effects": [{"target": "0x1b0000", "action": 41}]}
    ROWS[code] = {1: {**row("super:16822#1", [
        {"costs": [{"cost": "0x10002"}, gz_face_up_cost(FILES[code][1])],
         "effects": [{**rem, "cond_zone": "0x360006", "cond_kind": 5, "cond_filters": 1, "cond_filter": 7,
                      "cond_filter_value": RACE_GEAR_BEAST}]},
        pick, pick, pick, last]),
        "_note": "ACT VC 1/turn, SB1 + this name's face-down G zone card face up. Heart card is <<Gear Beast>> (kind 5 on 0x360006 + race "
                 "13; on the step-0 effect as cond_*, on steps 1-4 as the step condition). gx_counts.c 1978 mode 5 remembers your "
                 "opponent's rear-guards (0x3000E) with grade <= 953 (gc1.c: your bind zone) - the grades of the opponent's cards "
                 "this ability already put into the deck (store 0x24); steps 1-4: choose up to one of them (zone 0x3F) -> bottom of "
                 "the deck (41), then remember again with the smaller budget (effects run one by one: the 41 record is there)",
        "_close": "INEXACT (shortcut): one card per step, at most FOUR rear-guards (the text allows five); the order on the deck "
                  "bottom is the choosing order. The total-grade select (zone low 0xE3, mode 0x22) is call-only (request kind "
                  "0x10). Checked by the tools, not seen in game"}}

# ---------------------------------------------------------------- G-BT12/023 Lily #1
maiden = {"filters": 1, "filter": 2, "filter_value": PART_MAIDEN, "count": 0, "count_compare": 1}
ROWS["G-BT12/023"] = {1: {**row("super:16825#1", [
    {"conditions": [{"kind": 7, "zone": "0x360001", **maiden}, {"kind": 7, "zone": "0x30001", **maiden},
                    {"kind": 7, "zone": "0x470002", **maiden}],
     "costs": [gz_face_up_cost()],
     "effects": [{"target": "0x190001", "target_number": NUM_STEP0_SUM, "action": 8}]},
    {"effects": [{"target": "0x1e0000", "target_filters": 1, "target_filter": 2, "target_filter_value": PART_MAIDEN,
                  "action": ACT_REMEMBER, "amount": 1}]},
    {"selects": [{"zone": "0x3f0000", "number": "0x50002", "chooser": 256}],
     "effects": [{"target": "0x1b0000", "action": 4}, {"target": 1, "action": 12}]}]),
    "_note": "AUTO VC on attack (3), you may pay: any face-down G zone card face up. Step 0's three conditions are always true (kind 7, "
             ">= 0) and only hold the counts: your VC circle (0x36 = query zone 14, the G unit and its heart), RC, face-up G zone, "
             "each with 'Maiden of' (part 468); gx_counts.c number 973 sums them = the deck-top count of the reveal (8 on 0x190001). "
             "Step 1: 1978 mode 1 remembers the revealed 'Maiden of' cards that share a name with one of your units (VC + RC). Step 2: "
             "call up to five of them (zone 0x3F, mode 2) to separate RC, shuffle",
    "_close": "INEXACT (shortcut): reveals exactly that many cards ('up to' not offered); the heart card on the VC counts as a card on "
              "your VC. Checked by the tools, not seen in game"}}

# ---------------------------------------------------------------- G-BT12/005 / S03 Helheim #1
for code in ("G-BT12/005", "G-BT12/S03"):
    ROWS[code] = {1: {**row("super:16807#1", [
        {"costs": [gz_face_up_cost(FILES[code][1])],
         "selects": [{"zone": "0x50001", "filters": 1, "filter": 19, "filter_value": 1, "number": num(NUM_GZ_UP, 2), "chooser": 256}],
         "effects": [{"target": "0x1b0000", "action": 4}, {"target": 1, "action": 12}]}],
        header={"triggers[0].join": 3, "triggers[0].event": 466, "triggers[0].filters": 1, "triggers[0].filter": 8,
                "triggers[0].filter_value": 1, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
                "triggers[1].join": 2, "triggers[1].event": 466, "triggers[1].filters": 1, "triggers[1].filter": 18,
                "triggers[1].filter_value": 4, "triggers[1].filter2": 0, "triggers[1].filter2_value": 0,
                "triggers[2].join": 2, "triggers[2].event": 14, "triggers[2].filters": 0, "triggers[2].filter": 0,
                "triggers[2].filter_value": 0}),
        "_note": "AUTO VC, three trigger records ORed (retail D-BT04/114 joins 3 / 2 / 2; filters on one trigger are ANDed): event 466 "
                 "(guardian placed events 0x140315fd0 fire it for EVERY card put on GC, hand guards and G guardians (action 299) too, "
                 "to the card owner's opponent, 0x140316119) + filter 8 keyword 1 (sentinel); 466 + filter 18 grade >= 4 (a G "
                 "guardian); 14 (this unit's attack hits a vanguard). You may pay: this name's face-down G zone card face up. Search "
                 "up to 954 (gc1.c: face-up G zone cards, the paid one included) grade 1 or less cards (filter 19), call them to "
                 "separate RC (mode 2), shuffle",
        "_close": "exact (retail event 466 + gc1.c number 954; vgsim fired 466 only for moves to GC until bench_gxcounts). Checked by "
                  "the tools, not seen in game"}}

# ---------------------------------------------------------------- G-BT12/014 / S10 Dragon Revolt #0
for code in ("G-BT12/014", "G-BT12/S10"):
    ROWS[code] = {0: {**row("super:16816#0", [
        {"costs": [{"cost": "0x10001"}],
         "effects": [{"target": "0x190001", "target_number": NUM_UNTIL_2ND_G1, "action": 8}]},
        {"selects": [{"zone": "0x1e0000", "filters": 1, "filter": 22, "filter_value": 1, "number": "0x10002"}],
         "effects": [{"target": "0x1b0000", "action": 4}]},
        {"effects": [{"target": "0x1e0000", "target_filters": 2, "target_filter": 22, "target_filter_value": 1,
                      "target_filter2": 913, "target_filter2_value": 0, "action": 10},
                     {"target": 1, "action": 12}]}]),
        "_note": "AUTO on 186 (your G unit Strides; this card as the heart on VC hears it), you may pay CB1. Reveal (8) the top 975 cards "
                 "(gx_counts.c: down to the second grade 1 card, the whole deck when fewer). Step 1: call one revealed grade 1 card "
                 "(filter 22 = 1, mode 2) to RC. Step 2: the other revealed grade 1 card (filter 913 value 0 = not chosen in step 1's "
                 "select) into your hand (10), shuffle",
        "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-FC04/003 Vellator Terminal #1
ROWS["G-FC04/003"] = {1: {**row("super:15973#1", [
    {"conditions": [{"kind": 1095, "count": 8}],
     "selects": [{"zone": "0x70001", "number": "0x50001", "chooser": 256}],
     "effects": [{"target": "0x10007", "action": 918, "amount": 1, "amount2": 2000, "duration": 1, "cond_zone": "0x70001"},
                 {"target": "0x1b0000", "action": 31}]},
    {"effects": [{"target": "0x20001", "action": 918, "amount": 26, "amount2": 1, "cond_zone": "0x1b0000"}]}]),
    "_note": "Rescue AUTO VC (header keyword 56), GB8 = gc1.c condition 1095 count 8 (the keyword slot holds Rescue), on attack a "
             "vanguard (12). Step 0: choose up to five damage cards; your front row (0x10007) +2000 per damage zone card (gc1.c 918, "
             "counted before the heal), then heal the chosen (31). Step 1: gc1.c 918 stat 26 (deal damage) x the chosen cards "
             "(cond zone 0x1B0000, as G-BT09/003 Altiel's steps count them) to your vanguard (0x20001)",
    "_close": "exact (gc1.c 918 P7 damage, 1095; checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-BT13/028 Raguel #1
ROWS["G-BT13/028"] = {1: {**row("super:17070#1", [
    {"conditions": [heart(2, PART_CELESTIAL)],
     "costs": [{"cost": "0x1000f", "zone": "0x40001"}],
     "effects": [{"target": "0x70002", "action": ACT_REMEMBER, "amount": 1}]},
    {"selects": [{"zone": "0x3f0000", "number": "0x20002", "chooser": 256}],
     "effects": [{"target": "0x1b0000", "action": 4}, {"target": "0x1f0000", "action": 1, "amount": 5000, "duration": 1}]},
    {"conditions": [{"kind": 1094, "count": "0x302", "count_compare": 1}],
     "effects": [{"target": "0x20001", "action": 26, "amount": 1}]}]),
    "_note": "AUTO VC on attack (3), heart card with 'Celestial' (kind 5 on 0x360006 + part 214), you may pay: a hand card into the "
             "damage zone face up (cost 15 on 0x40001). gx_counts.c 1978 mode 1 remembers your face-up damage cards (0x70002) that "
             "share a name with one of your units; call up to two of them (zone 0x3F, mode 2) to separate RC, they get +5000 "
             "(0x1F0000 right after the call). Two called (gc1.c 1094: two Call records, 0x0302) -> one damage to your vanguard (26)",
    "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-BT13/105 Beragios #0
ROWS["G-BT13/105"] = {0: {**row("super:17147#0", [
    {"effects": [{"target": "0x190001", "target_number": 7, "action": 9}]},
    {"selects": [{"zone": "0x1a0000", "filters": 1, "filter": 1, "filter_value": ID_VALEOS, "number": "0x10001", "chooser": 256}],
     "effects": [{"target": "0x1b0000", "action": 11}, {"target": 1, "action": 12}]},
    {"conditions": [{"kind": 160}],
     "costs": [{"cost": "0x3001b", "zone": "0x40001"}]}]),
    "_note": "AUTO on 19 (placed on RC from hand): look at seven (9), reveal up to one 'Blue Wave Marshal, Valeos' (filter 1 = 25813) "
             "into hand (11), shuffle. Step 2: you revealed (kind 160, right after the reveal step) -> discard cards with a total "
             "grade of 3 or more from hand = the Stride Step's own cost 27 (0x3001b on 0x40001, DZ-BT06/005 #0)",
    "_close": "INEXACT (shortcut): the discard is a step-2 COST (a later step's cost the player may decline; the exe has no "
              "'discard total grade >= N' effect). Checked by the tools, not seen in game"}}

# ---------------------------------------------------------------- G-EB03/065 Matthew #1
dim_all = {"kind": 6, "zone": "0x1e0000", "filters": 1, "filter": 15, "filter_value": PART_DIM_ROBO}
ROWS["G-EB03/065"] = {1: {**row("super:17492#1", [
    {"costs": [{"cost": "0x10001"}, {"cost": "0x10004", "zone": "0x210000"}],
     "effects": [{"target": "0x190001", "target_number": 3, "action": 8}]},
    {"conditions": [dim_all], "effects": [{"target": "0x1e0000", "action": ACT_REMEMBER, "amount": 2}]},
    {"conditions": [dim_all], "selects": [{"zone": "0x3f0000", "number": "0x10001"}],
     "effects": [{"target": "0x1b0000", "action": 10}]},
    {"conditions": [{"kind": 5, "zone": "0x40001", "filters": 2, "filter": 22, "filter_value": 3, "filter2": 913,
                     "filter2_value": 0x100}],
     "selects": [{"zone": "0x70003", "number": "0x10001"}],
     "effects": [{"target": "0x1b0000", "action": 6}]},
    {"effects": [{"target": "0x1e0000", "action": 20}]}]),
    "_note": "ACT RC, CB1 + this unit into soul (cost 4): reveal the top three (8). All 'Dimensional Robo' = no revealed card lacks part "
             "127 (kind 6 + filter 15): gx_counts.c 1978 mode 2 remembers the highest-power revealed card(s), choose one (zone 0x3F) "
             "into hand (10); it is grade 3 (kind 5 on your hand + filter 22 = 3 + gc1.c filter 913 IS 0x100 = the card chosen in "
             "step 2) -> CC1 (select 0x70003 + 6). Step 4: the rest of the revealed cards into the drop zone (20 on 0x1E0000, retail "
             "D-SD03/003 #0)",
    "_close": "exact (gc1.c filter 913 IS needs GC1_913_IS, in the testers' flags; checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-EB03/002 Victor #2
ROWS["G-EB03/002"] = {2: {**row("super:17429#2", [
    {"effects": [{"target": 1, "action": 5, "amount": 1}, {"target": "0x3000e", "action": ACT_REMEMBER, "amount": 3}]},
    {"selects": [{"zone": "0x3f0000", "number": "0x10001"}], "effects": [{"target": "0x1b0000", "action": 15}]}],
    header={"keyword": GB[3]}),
    "_note": "AUTO VC GB3 (header keyword 31), at the end of the battle this unit attacked (11): draw one, gx_counts.c 1978 mode 3 "
             "remembers your opponent's lowest-power rear-guard(s) (0x3000E); choose one of them (zone 0x3F) and retire it (15)",
    "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-EB02/011 Machining Despot #1
mach = heart(2, PART_MACHINING)
ROWS["G-EB02/011"] = {1: {**row("super:17180#1", [
    {"costs": [{"cost": "0x10001"}, gz_face_up_cost()]},
    {"conditions": [{"kind": 7, "zone": "0x470002", "filters": 1, "filter": 2, "filter_value": PART_MACHINING, "count": 0,
                     "count_compare": 1}, mach],
     "selects": [{"zone": "0x10001", "number": num(NUM_STEP1_COND0, 1)}],
     "effects": [{"target": "0x1b0000", "action": 17}]},
    {"conditions": [mach],
     "selects": [{"zone": "0x10018", "filters": 1, "filter": 912, "filter_value": 1, "number": num(NUM_STOOD_X2, 1), "chooser": 1}],
     "effects": [{"target": "0x1b0000", "action": 146, "duration": 4}]}]),
    "_note": "ACT VC 1/turn, CB1 + any face-down G zone card face up. Step 1 (heart card with 'Machining' = kind 5 on 0x360006 + part "
             "116; condition 0 is the count only: kind 7 >= 0): choose 959 (gc1.c: what step 1's condition 0 finds = your face-up "
             "'Machining' G zone cards) of your units, stand them (17). Step 2: your opponent chooses (chooser 1, zone low 0x18) "
             "979 (gx_counts.c: two per Stand record of this ability) of his or her {REST} units (gc1.c filter 912 = 1); they "
             "cannot stand in the next stand phase (146 duration 4, retail D-BT11/033 #0)",
    "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-BT14/019 Inanna #2
ROWS["G-BT14/019"] = {2: {**row("super:17538#2", [
    {"costs": [{"cost": "0x10001"}, gz_face_up_cost(FILES["G-BT14/019"][1])],
     "effects": [{"target": 1, "action": 7, "amount": 3}]},
    {"conditions": [{"kind": 7, "zone": "0x350000", "filters": 1, "filter": 8, "filter_value": KW_REVELATION, "count": 0,
                     "count_compare": 1}],
     "selects": [{"zone": "0x30018", "number": num(NUM_STEP1_COND0, 1), "chooser": 1}],
     "effects": [{"target": "0x1b0000", "action": 15}]}]),
    "_note": "ACT VC 1/turn, CB1 + this name's face-down G zone card face up: SC3. Step 1: your opponent chooses (chooser 1) 959 (gc1.c: "
             "what step 1's condition 0 finds = this ability's Soul Charge cards, zone 0x35 (result list type 0x23, retail D-BT05/041), "
             "with a Revelation row, filter 8 = keyword 69) of his or her rear-guards and retires them (15)",
    "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-BT14/043 Freiheit #1
did_sc = {"kind": 1094, "count": "0x2301", "count_compare": 1}
ROWS["G-BT14/043"] = {1: {**row("super:17562#1", [
    {"conditions": [{"kind": 1000, "subject": 70, "count": 1, "count_compare": 1}],
     "selects": [{"number": "0x10020"}]},
    {"conditions": [{"kind": 18, "count": 0}], "effects": [{"target": 1, "action": 7, "amount": 2}]},
    {"conditions": [did_sc], "selects": [{"zone": "0x10001", "number": num(NUM_SOUL_4, 1)}],
     "effects": [{"target": "0x1b0000", "action": 1, "amount": 5000, "duration": 1}]},
    {"conditions": [did_sc, {"kind": 7, "zone": "0x80001", "count": 13, "count_compare": 1}],
     "selects": [{"zone": "0x80001", "number": "0x40017", "chooser": 256}],
     "effects": [{"target": "0x1b0000", "action": 41}, {"target": 1, "action": 12},
                 {"target": "0x210000", "action": 918, "amount": 1, "amount2": 5000, "duration": 1, "cond_count": 1936}]}]),
    "_note": "Darkness AUTO VC (header keyword 55, open), on attack (3): Darkness = condition 1000 subject 70 (PutSoul this turn) >= 1 "
             "(import_super's 804 mapping); 'you may' (select 0x10020, no choice row) -> SC2 (step 1, condition 18 option 0). "
             "If you did (gc1.c 1094: a SoulCharge record, 0x2301): choose 978 (gx_counts.c: soul / 4) of your units +5000. Soul 13+: "
             "up to four soul cards with different grades (mode 0x17, retail DZ-BT03/089) to the deck, shuffle, this unit +5000 x "
             "1936 (gc1.c: this ability's ReturnDeck records) via 918",
    "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-BT14/053 Big Sword Angel #0
ROWS["G-BT14/053"] = {0: {**row("super:17572#0", [
    {"conditions": [{"kind": 1095, "count": 1}, {"kind": 7, "zone": "0x40001", "count": 3, "count_compare": 2},
                    {"kind": 43, "zone": "0x40001", "count": 0, "count_compare": 4}],
     "effects": [{"target": "0x210000", "action": 918, "amount": 1, "amount2": 5000, "duration": 2, "cond_count": NUM_HAND_DIFF}]}]),
    "_note": "Brave AUTO RC (header keyword 57, open), GB1 = gc1.c 1095 count 1 (the keyword slot holds Brave), on attack (3): Brave = "
             "3 or less cards in hand (kind 7 <= 3); your hand less than your opponent's (kind 43 compare 4 '<', retail D-BT02/085 "
             "shape with compare 3 '>'); this unit +5000 until end of that battle (duration 2) x 977 (gx_counts.c: opponent's hand - "
             "yours) via gc1.c 918",
    "_close": "exact (checked by the tools, not seen in game)"}}

# ---------------------------------------------------------------- G-CB07/013 Glister Emeral #1
ROWS["G-CB07/013"] = {1: {**row("super:17676#1", [
    {"conditions": [{"kind": 1011}],
     "effects": [{"target": "0x10001", "target_filters": 1, "target_filter": 2, "target_filter_value": PART_PRISM, "action": 1,
                  "amount": 4000}]}]),
    "_note": "CONT VC LB4 (header keyword 26, active 4, the Super's header): during your turn (installed condition 1011) your units "
             "with 'PR♥ISM' in their names (part 101) get +4000",
    "_close": "INEXACT (shortcut): +4000 per unit, its critical counted as 1 (a CONT's per-x amount, per_x_amount 0x1402f6780, gets "
              "the ability's card, not the target, so 'for each critical of THAT unit' needs a per-target engine piece). Checked by "
              "the tools, not seen in game"}}

# ---------------------------------------------------------------- G-CB07/039 Felucca #0
ROWS["G-CB07/039"] = {0: {**row("super:17705#0", [
    {"costs": [{"cost": "0x20001"}], "selects": [{"number": "0x10004"}]},
    {"effects": [{"target": 1, "action": 918, "amount": 7, "amount2": 1, "cond_count": NUM_UNTIL_OPTION}]},
    {"effects": [{"target": "0x210000", "action": 918, "amount": 1, "amount2": 10000, "duration": 1, "cond_count": 1935},
                 {"target": "0x210000", "action": 918, "amount": 2, "amount2": 10000, "duration": 1, "cond_count": 1935}]}],
    header={"circle_count": 0, "circle": 0, "keyword": GB[2],
            "triggers[0].join": 2, "triggers[0].event": 2, "triggers[1].join": 2, "triggers[1].event": 6}),
    "_note": "AUTO GB2 (header keyword 16), placed on RC or GC (triggers 2 / 6, retail D-BT03/025 #0), you may pay CB2. 'Declare a grade "
             "3 or less' = a four-option choice (select 0x10004 + the choices row: grade 0 / 1 / 2 / 3, option k = grade k). Step 1: "
             "gc1.c 918 stat 7 (Soul Charge) x 976 (gx_counts.c: cards down to the first card of the chosen grade). Step 2: +10000 "
             "power / +10000 shield x 1935 (gc1.c: this ability's SoulCharge records) via 918",
    "_close": "exact (checked by the tools, not seen in game)"}}
CHOICES["G-CB07/039"] = [{"ability": 0, "step": 0, "options": [
    {"en": "Grade 0.", "jp": "グレード0"}, {"en": "Grade 1.", "jp": "グレード1"},
    {"en": "Grade 2.", "jp": "グレード2"}, {"en": "Grade 3.", "jp": "グレード3"}]}]


def _card(code):
    pat, cid = FILES[code]
    f = list(SETS.glob(pat))
    assert len(f) == 1, (code, f)
    d = json.loads(f[0].read_text(encoding="utf8"))
    assert d["id"] == cid and d["code"] == code, (code, d["id"], d["code"])
    return f[0], d


def apply(check=False):
    changed = 0
    for code in FILES:
        f, d = _card(code)
        old = json.dumps(d, ensure_ascii=False, indent=2) + "\n"
        ab = d["abilities"]
        for idx, spec in ROWS.get(code, {}).items():
            assert idx == IDX[code], (code, idx)
            cur = ab[idx]
            assert cur.get("text") and not cur.get("_hidden"), (code, idx, "no text / hidden")
            ab[idx] = {**spec, "text": cur["text"], "text_jp": cur.get("text_jp", ""), "_hand": True}
        if code in CHOICES:
            keep = [c for c in d.get("choices", []) if (c.get("ability"), c.get("step")) not in
                    {(c2["ability"], c2["step"]) for c2 in CHOICES[code]}]
            d["choices"] = keep + CHOICES[code]
        new = json.dumps(d, ensure_ascii=False, indent=2) + "\n"
        if new != old:
            changed += 1
            print(("DIFF " if check else "ok   ") + f.relative_to(MS).as_posix())
            if not check:
                f.write_text(new, encoding="utf8")
    print(f"{changed} card file(s) {'differ' if check else 'written'}")
    return changed


if __name__ == "__main__":
    sys.exit(1 if apply("--check" in sys.argv) and "--check" in sys.argv else 0)
