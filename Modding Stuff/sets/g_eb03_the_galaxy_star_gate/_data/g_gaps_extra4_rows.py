"""g-gaps helper h-misc, 2026-11-29: hand rows for EXTRA parked keys of sets another helper finished (G-EB03, G-BT13), now that
the lead's pieces exist (bench_ggaps/rows/NEW_PIECES.md). Paste each into its own set's hand_encodings.py (OWN). Forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_extra4_20261129.py; report: extra_g_gaps4_report.md.

Every remapped field of a flagged Super row is named here again with our value, so hand_encodings._with_remaps changes nothing.
Numbers: condition 1094 type 951 (the lock record, gc1_lock_note; count = N | 951 << 8 | side 2 << 20, compare 4 < / 1 >=),
zone 0x30018 + chooser 1 = your opponent chooses one of their rear-guards, filter 907 mask 0x64 = back row (BC / BL / BR),
condition 5 on 0x360006 + filter 2 = a heart with that name part (454 Chaos), 918 = stat x count (cond_count 966 = your
opponent's open RCs, P6; cond_zone 0x7000E = your opponent's damage zone), 23 drive, header keyword 31 = GB3 on a CONT row
(the G-BT13 importer's map), filter 8 = 53 the blaze ability (importer map of their 0x27000035).
"""
OPP_LOCK = 951 << 8 | 2 << 20          # 1094 count base: lock records, both sides (NEW_PIECES "side 2 is the safe form")
CHAOS, KW_BLAZE, GB3_CONT = 454, 53, 31


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def cond(step, i, **f):
    base = dict(kind=0, zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0, subject=0, subject_value=0,
                count=0, count_compare=0)
    return at(f"steps[{step}].conditions[{i}]", **{**base, **f})


def eff(step, i, **f):
    base = dict(cond_zone=0, cond_filters=0, cond_filter=0, cond_filter_value=0, cond_kind=0, cond_count=0, target=0,
                target_filters=0, target_filter=0, target_filter_value=0, target_filter2=0, target_filter2_value=0,
                target_number=0, action=0, amount=0, amount2=0, replace=0, replace_value=0, duration=0)
    return at(f"steps[{step}].effects[{i}]", **{**base, **f})


def sel(step, i, **f):
    base = dict(zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0, filter3=0, filter3_value=0, grade=0,
                grade_compare=0, place=0, number=0, chooser=0)
    return at(f"steps[{step}].selects[{i}]", **{**base, **f})


def alththani(super_key="17447#1"):
    """G-EB03/020 + S11 #1"""
    return {"from": f"super:{super_key}",
            "set": {**cond(0, 0, kind=5, zone="0x360006", filters=1, filter=2, filter_value=CHAOS),
                    "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 2, "steps[0].costs[1].filter_value": CHAOS,
                    **sel(0, 0, zone="0x30018", number=0x20001, chooser=1),
                    **eff(0, 0, target="0x1b0000", action=242),
                    **cond(1, 0, kind=1094, count=OPP_LOCK | 2, count_compare=4),
                    **eff(1, 0, target=1, action=5, amount=2),
                    **cond(2, 0, kind=1094, count=OPP_LOCK | 2, count_compare=4),
                    **sel(2, 0, zone="0x10001", number=0x20001),
                    **eff(2, 0, target="0x1b0000", action=1, amount=2000, duration=1)},
            "_note": f"Super row {super_key} by hand. AUTO, placed on VC (1), a Chaos heart (condition 5 on 0x360006 + part 454), may "
                     "pay [SB1 + a face-down Chaos G zone card face up]. Step 0: your opponent (chooser 1) chooses two of their "
                     "rear-guards (0x30018) and they are locked (242). Steps 1 / 2 'if he or she could not lock two' = condition "
                     "1094 type 951 (lock records) < 2 (one condition per step): draw two; choose two of your units, +2000 until "
                     "end of turn"}


COSMO_WREATH = {
    "from": "super:17464#1",
    "set": {**sel(0, 0, zone="0x30018", filters=1, filter=907, filter_value=0x64, number=0x10001, chooser=1),
            **eff(0, 0, target="0x1b0000", action=242),
            **cond(1, 0, kind=1094, count=OPP_LOCK | 1, count_compare=1),
            **eff(1, 0, target="0x210000", action=2, amount=5000, duration=2)},
    "_note": "Super row 17464#1 by hand. AUTO, placed on GC (6), may pay [CB1]: your opponent (chooser 1) chooses a rear-guard "
             "in their back row (0x30018 + filter 907 mask 0x64; their 0x2000064) and it is locked (242); 'if he or she does' = "
             "condition 1094 type 951 >= 1: this unit +5000 shield until end of that battle"}

DRACOKID = {
    "from": "super:17117#1",
    "set": {**cond(0, 0, kind=5, zone="0x20001", filters=1, filter=8, filter_value=KW_BLAZE),
            **eff(0, 0, target="0x210000", action=918, amount=1, amount2=1000, duration=2, cond_count=966),
            **eff(0, 1, target="0x210000", action=25, amount=2, duration=2)},
    "_note": "Super row 17117#1 by hand. AUTO RC, this unit attacks (3) or boosts (7), a vanguard with the blaze ability (filter "
             "8 = 53), may pay [CB1]: +1000 until end of that battle per opponent's open RC (918 power x number 966, P6; their "
             "912 0x2001); this unit is scheduled (25 on this unit, amount 2 = the card's own hidden row 2 super:17117#2, "
             "already on the card): at the end of that battle, if the attack hit a vanguard (condition 140), draw and put "
             "this unit into your soul"}

PURGE_DRIVE = {
    "from": "super:17045#2",
    "set": {"keyword": GB3_CONT, **cond(0, 0), "steps[0].effects_count": 2,
            **eff(0, 0, target="0x210000", action=23, amount=-3),
            **eff(0, 1, target="0x210000", action=918, amount=23, amount2=1, cond_zone="0x7000E")},
    "_note": "Super row 17045#2 by hand. CONT VC GB3 (keyword 31; the Super's condition 699 slot emptied): 'this unit has the same "
             "number of drive as cards in your opponent's damage zone' = drive -3 (the G unit's printed triple drive) and "
             "+1 drive per card in your opponent's damage zone (918 stat 23 on cond zone 0x7000E, P7; their 1329)",
    "_close": "near: the -3 is the printed drive; another drive change (e.g. drive -1 by an effect) is added on top instead of "
              "being overridden"}

ROWS = {
    "G-EB03/020": {1: alththani("17447#1")},
    "G-EB03/S11": {1: alththani("17517#1")},
    "G-EB03/037": {1: COSMO_WREATH},
    "G-BT13/075": {1: DRACOKID},
    "G-BT13/003": {2: PURGE_DRIVE},
}
HIDDEN = {}
TWINS = {}                             # G-EB03/S11 has its own Super row (17517#1) in ROWS
