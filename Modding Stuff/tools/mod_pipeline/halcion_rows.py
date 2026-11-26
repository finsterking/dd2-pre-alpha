"""Hidden rows that give every unit with "Я" in its card name what Edict Star-vader, Halcion (FC02/018, id 32018) grants
while it is your vanguard. Imported by the hand_encodings of sets/bt12 .. bt15 and appended (HIDDEN) to each Я card.

Why per-card rows: a CONT effect on a multi-unit target reached ONE unit only for the "also a <<Link Joker>>" status (BT15's
Omega Glendios / Яeverse Cradle, engine log 2026-11-06), so each Я card carries the single-unit form itself, as the retail
cards that give THEMSELVES a keyword do.

  HALCION #1  "All of your units with Я are also a <<Link Joker>>"   = BT09/019#2's own-card row (action 382 on this card, RC)
              while your vanguard is named as card 32018.
  HALCION #0  (LB4) "get Intercept, Boost and 'When this unit is placed on GC or intercepts, this unit becomes 5000 Shield
              until end of that battle'":
                CONT RC  Boost (action 19) + Intercept (action 70) while your vanguard is Halcion and you have four or more damage
                         (DZ-BT07/116#1 = Boost on a named vanguard; DZ-BT04/071#0's effect 0 = action 70);
                AUTO     events 6 (placed on GC) OR 26 (intercepts: the game fires 26 only, vgsim engine.py intercept) with the
                         same condition + LB4: this unit +5000 shield until end of that battle (BT02/056#0's effect).
"""
HALCION_ID = 32018
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}


def _at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def also_link_joker():
    return {"from": "BT09/019#2",
            "entries": {"steps[0].conditions[0]": "BT05/014#0:steps[0].conditions[0]"},
            "set": {"circle_count": 1, "circle": 2, "steps[0].effects[0].amount": 15,
                    **_at("steps[0].conditions[0]", filter=1, filter_value=HALCION_ID)},
            "_note": "hidden: on RC, this unit is also a <<Link Joker>> (BT09/019#2, action 382 on this card) while your vanguard "
                     "is Edict Star-vader, Halcion (FC02/018 #1)"}


def boost_intercept():
    return {"from": "DZ-BT07/116#1",
            "entries": {"steps[0].effects[1]": "DZ-BT04/071#0:steps[0].effects[0]"},
            "set": {**LB4, "steps[0].effects_count": 2,
                    **_at("steps[0].conditions[0]", zone="0x20001", filters=1, filter=1, filter_value=HALCION_ID, grade=0,
                          grade_compare=0)},
            "_note": "hidden CONT on RC (FC02/018 #0): while your vanguard is Halcion and you have four or more damage, this unit "
                     "gets Boost (action 19, DZ-BT07/116#1) and Intercept (action 70, DZ-BT04/071#0)"}


def shield_auto():
    return {"from": "BT02/056#0",
            "entries": {"steps[0].conditions[0]": "BT05/014#0:steps[0].conditions[0]"},
            "set": {**LB4, "triggers[0].join": 2, "triggers[0].event": 6, "triggers[1].join": 2, "triggers[1].event": 26,
                    **_at("steps[0].conditions[0]", filter=1, filter_value=HALCION_ID)},
            "_note": "hidden AUTO (FC02/018 #0): when this unit is placed on GC (event 6) or intercepts (event 26) while your "
                     "vanguard is Halcion with four or more damage, it gets 5000 Shield until end of that battle (BT02/056#0)"}


def rows():
    return [also_link_joker(), boost_intercept(), shield_auto()]


HALCION_ROWS = rows()
