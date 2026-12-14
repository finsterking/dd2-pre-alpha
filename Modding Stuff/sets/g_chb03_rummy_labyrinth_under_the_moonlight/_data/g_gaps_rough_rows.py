"""g-gaps ROUGH rows, helper h-rough-a (2026-11-29/30): G-CHB03 rows that REPLACE the built INEXACT row of the same index
(paste into sets/g_chb03_rummy_labyrinth_under_the_moonlight/_data/hand_encodings.py OWN). Report:
g_chb03_rummy_labyrinth_under_the_moonlight_rough_report.md. Test: vgsim/tests/test_g_gaps_rough_chb03_20261129.py.
Numbers: 918 (gc1.c stat x count, P7), 956 (gc1.c: cards this ability put into the drop, store type 4), 1914 (piece R: your
cards this ability put into the soul, type 0xE), zone high 0x35 / 0x58 (exe target_collect: this ability's result cards of
type 0x23 Soul Charge / 0xE put into soul), 88 (grant an AUTO row until end of turn).
"""


def _e(step, i, **f):
    return {f"steps[{step}].effects[{i}].{k}": v for k, v in f.items()}


def _c(step, i, **f):
    return {f"steps[{step}].conditions[{i}].{k}": v for k, v in f.items()}


_NO_COND = dict(cond_zone=0, cond_grade=0, cond_kind=0, cond_filters=0, cond_filter=0, cond_filter_value=0)

# G-CHB03/008 + S05 #1: the grant of row #3 (already on the card: event 443 Silver Thorn from the soul to RC -> +3000)
LUQUIER_1 = {
    "from": "super:15893#1",
    "set": {"triggers[0].filter": 2, "triggers[0].filter_value": 252, "steps[0].effects_count": 1,
            **_e(0, 0, target="0x1b0000", action=88, amount=3, amount2=0, duration=1, target_filters=0, target_filter=0,
                 target_filter_value=0, target_number=0, **_NO_COND)},
    "_note": "Super row 15893#1: when your Silver Thorn G unit strides during your turn (event 186, trigger filter part 252), "
             "choose one of your vanguards (select 0x20001) and it gets row #3 until end of turn (88 amount 3 on the chosen "
             "card 0x1b0000, duration 1); row #3 = [AUTO](VC) your other Silver Thorn unit placed on RC from the soul "
             "(event 443): that unit +3000 EOT",
}

ROWS = {
    "G-CHB03/017": {1: {
        "from": "super:15902#1",
        "set": {"steps[1].conditions_count": 1,
                **_c(1, 0, kind=1080, zone=0, filters=0, filter=0, filter_value=0, count=1, count_compare=1),
                **_e(1, 0, action=918, amount=1, amount2=5000, duration=2, cond_count=956, **_NO_COND)},
        "_note": "attacks a vanguard (event 12): you may put all of your soul into the drop (20 on 0x80001); if you do (1080 >= 1): "
                 "+5000 x the cards this ability put into the drop (918 stat 1, amount2 5000, number 956 = store type 4) until "
                 "end of that battle (duration 2)",
    }},
    "G-CHB03/031": {0: {
        "from": "super:15916#0",
        "set": {"steps[1].selects[0].filter_value": 252,
                "steps[0].effects[0].action": 9, "steps[1].selects[0].zone": "0x1a0000", "steps[2].selects[0].zone": "0x1a0000",
                **_e(2, 1, action=918, amount=1, amount2=2000, duration=1, cond_count=1914, **_NO_COND)},
        "_note": "placed on VC / RC: look at three (9 on 0x190001 x3), up to three different-grade Silver Thorn (part 252) "
                 "from the looked cards (0x1A) into the soul (22), the rest of the looked cards to the bottom (41); +2000 x "
                 "the cards this ability put into your soul (918 stat 1, number 1914 = piece R type 0xE, your cards) until "
                 "end of turn",
        "_close": "near: looked at, not revealed (the opponent does not see the three). The built row's reveal list 0x1E "
                  "keeps a card put into the soul (exe, PR/0142 Ohirume), so its 'rest to the bottom' (41 on 0x1E) put the "
                  "soul cards back under the deck too; the looked list 0x1A drops them (as G-CHB03/040)",
    }},
    "G-CHB03/009": {1: {
        "from": "super:15894#1",
        "set": {"steps": 2, "steps[1].conditions_count": 2,
                **_c(1, 1, kind=7, zone="0x350001", filters=1, filter=8, filter_value=28, grade=0, subject_value=0, count=1,
                     count_compare=1)},
        "_note": "attacks, Harri VG (part 165): SC1 (7) and +2000 EOB; then, Harri VG and a card with the magia marker (filter 8 "
                 "= keyword 28) among the cards this ability Soul-Charged (zone high 0x35: result type 0x23, exe "
                 "target_collect): +3000 EOB",
    }},
    "G-CHB03/040": {1: {
        "from": "super:15925#1",
        "set": {**{k: v for s in (3, 4) for k, v in _c(s, 0, kind=7, zone="0x580001", filters=2, filter=2, filter_value=463,
                                                     filter2=3, filter2_value=24440, grade=0, subject_value=0, count=1,
                                                     count_compare=1).items()}},
        "_note": "[CB1 & this unit into the soul] look at three (9), one into the soul (22), two to the bottom (41); then if a "
                 "Nightmare Doll (part 463) is among the cards this ability put into the soul (zone high 0x58: result type "
                 "0xE) other than a Natalie (filter 3 id 24440: the cost card is one), look at three more, one into the soul, "
                 "shuffle (steps 3 + 4, the same condition each)",
        "_close": "near: a Natalie put into the soul by the effect does not count (the cost puts this Natalie into the soul "
                  "too, and the result list cannot tell the two apart); the other 3 Nightmare Doll names count",
    }},
    "G-CHB03/008": {1: LUQUIER_1},
    "G-CHB03/048": {1: {
        "from": "super:15932#1",
        "steps": {"2": "super:15932#1:1"},
        "set": {"steps": 3, "steps[0].effects[0].action": 8,
                "steps[1].conditions_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
                **_e(1, 0, target="0x1e0000", action=20, amount=0, amount2=0, duration=0, target_number=0, target_filters=0,
                     target_filter=0, target_filter_value=0, **_NO_COND),
                **_c(2, 0, kind=5, zone="0x560000", filters=1, filter=2, filter_value=475, filter2=0, filter2_value=0)},
        "_note": "[CB1] reveal the deck's top card (8 on 0x190001 x1) and put it into the drop zone (20 on 0x1E0000 = the "
                 "cards this ability revealed); if that card is a Ghostie (kind 5 on 0x560000 = exe target_collect case 86, "
                 "result type 0x1C: the revealed cards as a result record, so the move does not drop it; part 475): "
                 "{STAND} this unit (17) and +3000 EOT",
        "_close": "exact: the card is shown before it goes to the (public) drop zone, no game difference",
    }},
    "G-CHB03/054": {1: {
        "from": "super:15938#1",
        "steps": {"2": "super:15938#1:1", "3": "super:15938#1:2"},
        "set": {"steps": 4, "steps[0].effects[0].action": 8,
                "steps[1].conditions_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
                **_e(1, 0, target="0x1e0000", action=20, amount=0, amount2=0, duration=0, target_number=0, target_filters=0,
                     target_filter=0, target_filter_value=0, **_NO_COND),
                **{k: v for s in (2, 3) for k, v in _c(s, 0, kind=7, zone="0x560000", filters=1, filter=2, filter_value=475,
                                                     filter2=0, filter2_value=0).items()},
                **_e(3, 0, target="0x1b0000", action=6)},
        "_note": "[this unit into the soul] reveal the top two (8 on 0x190001 x2) and put them into the drop (20 on 0x1E0000); "
                 "one or more Ghostie among them (kind 7 on 0x560000 = the revealed cards, result type 0x1C; part 475, >= 1): "
                 "SC1; then two (>= 2): CC1 (6 FightActCounterCharge on the chosen face-down damage card 0x70003, as "
                 "retail BT02/048#0; the Super's 128 is not exe-proven)",
        "_close": "exact: the cards are shown before they go to the (public) drop zone, no game difference",
    }},
    "G-CHB03/012": {0: {
        "from": "super:15897#0",
        "set": {"flags": "0x10000", "steps[1].selects[0].filter_value": 475, "steps[1].selects[0].zone": "0x600e7",
                "steps[1].selects[0].grade_compare": 4,
                **_c(2, 0, kind=45, zone=0, subject_value=0, count=0, count_compare=0),
                "steps[2].effects_count": 1,
                **_e(2, 0, target="0x210000", action=300, amount=0, amount2=0, duration=1, target_filters=0, target_filter=0,
                     target_filter_value=0, target_number=0, **_NO_COND)},
        "_note": "your rear-guard retired (event 415): choose a normal (filter 4 = 1) Ghostie (part 475) from your drop zone "
                 "with a grade LESS than the retired unit (zone low 0xE7 = gc1.c: your cards, grade <cmp> the triggering "
                 "card's grade; grade_compare 4 = <) and you may call it (4); if you do (45): this unit loses its AUTO "
                 "abilities until end of turn (300 LostAutoAbility on 0x210000, duration 1); no once-per-turn flag",
        "_close": "near: 'loses this ability' = loses its AUTO abilities (300); its only other AUTO is #1 'placed on VC', which "
                  "cannot fire again while it stays on VC",
    }},
    "G-CHB03/002": {1: {
        "from": "super:15793#1",
        "set": {"steps[1].effects[1].target_filter": 8, "steps[1].effects[1].target_filter_value": 30,
                "steps[0].effects_count": 0,
                "steps[1].conditions_count": 1,
                **_c(1, 0, kind=7, zone="0x30001", filters=0, filter=0, filter_value=0, count=1, count_compare=1),
                "steps[1].selects[0].number": 959 << 16 | 2, "steps[1].effects_count": 1,
                "steps[2].conditions_count": 1,
                **_c(2, 0, kind=7, zone="0x6b0000", filters=1, filter=8, filter_value=30, count=1, count_compare=1),
                "steps[2].selects[0].number": 960 << 16 | 1},
        "clear": ["steps[0].effects[0]", "steps[1].effects[1]"],
        "_note": "[CB2 & discard 1] step 1 condition 0 = your rear-guards (kind 7 on 0x30001, >= 1: a count of 0 would mean "
                 "'all') -> number 959 (gc1.c P1: the cards condition 0 of step 1 finds) = the call select's count: up to that many drop cards "
                 "to separate RC (4, mode 2); step 2 condition 0 = the called hollow units (kind 7 on 0x6b0000, filter 8 = "
                 "keyword 30, >= 1) -> number 960 = the opponent's select count: he or she chooses that many of his or her "
                 "rear-guards (0x30018, chooser 1) and retires them (15); no opponent rear-guard (6 on 0x3000e): draw 1",
        "_close": "near: when no hollow unit was called the draw step does not run (a false condition stops the row's later "
                  "steps), so 'no opponent rear-guards -> draw' needs a hollow unit called",
    }},
}
HIDDEN = {}
TWINS = {"G-CHB03/S05": "G-CHB03/008"}
