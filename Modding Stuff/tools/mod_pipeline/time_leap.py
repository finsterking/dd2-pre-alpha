"""Time Leap (Gear Chronicle, G-TD06 on) from exe pieces + engine 10.6.158 tleap.c (action 914, filter 905) (2026-11-14):

    "time leap it. (Bind it, call a grade +1 card from your deck, and shuffle your deck. At the end of the turn, put the
     called unit on the bottom of your deck, and call the bound card)"

The Super mod has one action for it (their 904 = OUR 904 Yatagarasu: never import it). Ours:
  main row, step S (the Super step that chose the unit):  their 904 on 0x1B -> action 49 bind the chosen unit, then
      action 914 (engine tleap.c, 10.6.158, TEST BUILD ONLY): remember the chosen card as time-leaped
  main row, step S + 1 = retail D-PR/676 #0 step 1 (Footprints Marking Passage of Time: deck select zone 0x50089 = grade
      == 1 + the grade of the last card this ability chose, grade_compare 5, up to one, call (4), shuffle (12)), its middle
      effect (341) replaced by the shuffle and the last slot by action 65 = schedule the end-of-turn row
  end-of-turn row (hidden, from retail-shaped Super row G-CHB03/Re:01 #2: event 35 delayed, scope 2): action 41 deck
      bottom on 0x6B (the units the scheduling ability called); step 1 = D-PR/676's step again as a select on the bind zone
      (0x90002 face up) with filter 905 (a time-leaped card, tleap.c), number mode 2 (card + circle), call (4)

    from time_leap import time_leap
    main, delayed = time_leap("8171#0", hidden_index=2)   # their row key; the index the delayed row gets on the card
"""

DPR676_STEP1 = "D-PR/676#0:1"
DELAYED_BASE = "super:31435#2"          # G-CHB03/Re:01 Harri #2 (saved by sets/g_td07_*/_data/import_super.py, POOL_ALIAS)


GRANT_HIDDEN = {"kind": 0, "triggers[0].event": 70, "triggers[0].scope": 2, "circle_count": 1, "circle": 2}


def time_leap(key, hidden_index, step=0, effect=0, pick=None, grant=False):
    """pick: the Super row time-leaps a card it never chose ("this unit" 0x21, "that unit" = the event card 0x2E): a select of
    that zone ("0x210000" / "0x2e0000", both in retail selects) first, so the grade +1 search (zone low 0x89 = the grade of
    the card this ability chose) has a card (2026-11-17, G-BT05)
    grant: the called unit itself gets the end-of-turn row (action 88 on 0x6B, the row = event 70 on RC acting on "this
    unit") instead of a delayed row held by this card: for a G unit (the game loses a row held on it when it returns to
    the G zone, G-BT02/033 2026-11-18) or a card the cost moved (lost in game, BT13/048 / BT15/079); opt-in"""
    s, n = step, step + 1
    main = {"from": f"super:{key}", "steps": {str(n): DPR676_STEP1},
            "set": {"steps": n + 1, f"steps[{s}].effects[{effect}].action": 49, f"steps[{s}].effects[{effect}].amount": 0,
                    f"steps[{s}].effects[{effect}].amount2": 0, f"steps[{s}].effects_count": effect + 2,
                    f"steps[{s}].effects[{effect + 1}].index": effect + 1, f"steps[{s}].effects[{effect + 1}].action": 914,
                    f"steps[{n}].effects[1].action": 12, f"steps[{n}].effects[1].target": 1,
                    f"steps[{n}].effects[1].duration": 0,
                    f"steps[{n}].effects[2].action": 65, f"steps[{n}].effects[2].target": "0x230000",
                    f"steps[{n}].effects[2].amount": hidden_index},
            "_note": f"Time Leap (tools/mod_pipeline/time_leap.py): Super row {key} with their 904 -> bind (49), step {n} = "
                     f"D-PR/676 #0 step 1 (grade +1 from the deck, call, shuffle) + schedule row #{hidden_index}"}
    if pick:
        main["set"].update({f"steps[{s}].selects_count": 1, f"steps[{s}].selects[0].zone": pick,
                            f"steps[{s}].selects[0].number": "0x10001", f"steps[{s}].selects[0].chooser": 256,
                            f"steps[{s}].effects[{effect}].target": "0x1b0000"})
        main["_note"] += f" (zone {pick} selected first)"
    if grant:
        main["set"].update({f"steps[{n}].effects[2].action": 88, f"steps[{n}].effects[2].target": "0x6b0000",
                            f"steps[{n}].effects[2].duration": 1})
        main["_note"] += f" (granted to the called unit: #{hidden_index} is its own end-of-turn row)"
    delayed = {"from": DELAYED_BASE, "steps": {"1": DPR676_STEP1}, "clear": ["steps[1].effects[1]", "steps[1].effects[2]"],
               "set": {"steps": 2, "steps[0].effects[0].action": 41, "steps[0].effects[0].target": "0x6b0000",
                       "steps[1].selects[0].zone": "0x90002", "steps[1].selects[0].filter": 905,
                       "steps[1].selects[0].filter_value": 0, "steps[1].selects[0].grade_compare": 0,
                       "steps[1].effects_count": 1},
               "_note": "Time Leap end of turn (time_leap.py): the called unit to the deck bottom, the bound card called"}
    if grant:
        delayed["set"].update(GRANT_HIDDEN, **{"steps[0].effects[0].target": "0x210000"})
        delayed["_note"] = ("Time Leap end of turn, given to the called unit (time_leap.py grant): event 70 on RC, this unit "
                            "to the deck bottom, then the time-leaped bound card (filter 905) called")
    return main, delayed


if __name__ == "__main__":
    m, d = time_leap("8171#0", 2)
    assert m["set"]["steps"] == 2 and m["set"]["steps[0].effects[0].action"] == 49 and m["steps"] == {"1": DPR676_STEP1}
    assert m["set"]["steps[1].effects[2].amount"] == 2 and m["set"]["steps[0].effects[1].action"] == 914
    assert d["set"]["steps[1].selects[0].filter"] == 905 and d["steps"] == {"1": DPR676_STEP1}
    m, _ = time_leap("8166#2", 4, step=1)
    assert m["steps"] == {"2": DPR676_STEP1} and m["set"]["steps"] == 3 and "steps[1].effects[0].action" in m["set"]
    m, _ = time_leap("7574#0", 2, pick="0x210000")
    assert m["set"]["steps[0].selects[0].zone"] == "0x210000" and m["set"]["steps[0].effects[0].target"] == "0x1b0000"
    m, d = time_leap("8166#2", 3, grant=True)
    assert m["set"]["steps[1].effects[2].action"] == 88 and m["set"]["steps[1].effects[2].target"] == "0x6b0000"
    assert d["set"]["triggers[0].event"] == 70 and d["set"]["steps[0].effects[0].target"] == "0x210000"
    assert time_leap("8166#2", 3)[0]["set"]["steps[1].effects[2].action"] == 65      # default unchanged
    print("time_leap self check ok")
