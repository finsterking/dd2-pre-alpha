"""End-of-turn parts the game loses, given to the called units instead (2026-11-18). Used by the G sets' hand_encodings.py
after HAND / HIDDEN are built, so apply_hand keeps the fix.

Lost in game: a delayed row (action 65) held on "this card" (0x23) by a G unit, which returns to the G zone at the end of
the turn (G-BT02/033 Phoeniciax, user in game 2026-11-18; vgsim glint L1), or held by a card its own cost moved
(BT13/048 Gadriel 2026-11-12, BT15/079 2026-11-15). The fix (Phoeniciax G-BT02/033 #1/#2 shape, installed 2026-11-18):
the scheduling effect becomes action 88 on 0x6B (the units this ability called), until end of turn; the hidden row becomes
event 70 (end of turn) on RC acting on "this unit" (0x210000). Time Leap cards use time_leap(grant=True) instead.

    from g_grants import apply_grants
    apply_grants(HAND, HIDDEN)
"""
HIDDEN_SET = {"kind": 0, "triggers[0].event": 70, "triggers[0].scope": 2, "circle_count": 1, "circle": 2}
THIS = {"steps[0].effects[0].target": "0x210000"}
NO_SELECT = ({"steps[0].selects_count": 0, **THIS}, ["steps[0].selects[0]"])

# code: (paragraph, [(step, effect, hidden index)], {hidden index: (set, clear)}, extra set on the paragraph)
GRANTS = {
    "G-BT03/032": (1, [(1, 2, 2)], {2: NO_SELECT}, {}),                     # Ushimitsu Train (G unit)
    "G-BT05/002": (1, [(0, 1, 2)], {2: (THIS, [])}, {}),                    # Harri (G unit)
    "G-FC01/008": (1, [(1, 2, 2)], {2: ({**THIS, "steps[1].selects[0].zone": "0x90002", "steps[1].selects[0].filters": 1,
                                         "steps[1].selects[0].filter": 905,   # filters 1: card-fixer 2026-12-03 (was 0 = filter dropped)
                                         "steps[1].selects[0].filter_value": 0, "steps[1].selects[0].number": "0x10002",
                                         "steps[1].conditions[0].kind": 61}, [])},     # "if you put a card on the bottom"
                   # Epoch-maker (G unit): the bound card is remembered (tleap.c 914) and called back by filter 905, since a
                   # given row has no "bound with this effect" record
                   # their condition 227 is ours "put into soul" (retail DZ-BT02/005), never true here: "If you do" = 133
                   # (>= 1 card bound by this ability), the deck bottom = 61 (>= 1 returned to the deck)
                   {"steps[0].effects_count": 2, "steps[0].effects[1].index": 1, "steps[0].effects[1].action": 914,
                    "steps[1].conditions[0].kind": 133}),
    "G-FC01/014": (1, [(2, 0, 2), (3, 0, 3)], {2: (THIS, []), 3: (THIS, [])}, {}),   # Shirayuki (G unit)
    "G-TD07/001": (2, [(2, 0, 3)], {3: (THIS, [])}, {}),                    # Amanda (G unit)
    "G-BT03/080": (1, [(1, 2, 2)], {2: (THIS, [])}, {}),                    # Onifundo (cost returns it to hand)
    "G-BT03/081": (0, [(1, 2, 1)], {1: NO_SELECT}, {}),                     # Hiden Scroll (cost: deck top)
    "G-CB02/035": (1, [(0, 2, 2)], {2: (THIS, [])}, {}),                    # Mitros (cost: soul)
    "G-TD06/014": (1, [(1, 0, 2)], {2: (THIS, [])}, {}),                    # Chrono Dran (cost: soul)
    "G-BT06/016": (1, [(2, 0, 3)], {3: (THIS, [])}, {}),                    # Mephisto (G unit): called soul cards back at end of turn
    "G-BT06/036": (0, [(1, 0, 2)], {2: (THIS, [])}, {}),                    # Cat Knight (calls itself from the soul; #1 shares row 2,
                                                                            # its schedule is rewritten in the set's hand_encodings)
    "G-BT06/091": (1, [(0, 1, 2)], {2: (THIS, [])}, {}),                    # Nightrunner (calls itself from the drop)
    "G-BT06/018": (2, [(2, 0, 3)], {3: (THIS, [])}, {}),                    # Hoop Master (on GC, gone after the battle)
    "G-BT06/S10": (2, [(2, 0, 3)], {3: (THIS, [])}, {}),
}
# Super condition 227 kept by the import: ours counts put-into-soul results (retail DZ-BT02/005) with compare 0 = always true
# here, so the printed "if" was dropped. {code: {ability index: set}}
CONDS = {
    "G-BT04/082": {0: {"steps[2].conditions[0].kind": 61, "steps[2].conditions[0].count": 10,      # Dreaming Dragon: "if ten
                       "steps[2].conditions[0].count_compare": 1}},                                 # or more were returned"
    # Diablo's given row: "if two were not retired" (opponent's retires < 2). 163 counts EVERY retire of this resolution,
    # the cost's three of your rear-guards too (vgsim pay 7 -> RES_RETIRE; exe store kind 8 with costs), so < 2 never held
    # (user bug 2026-11-21: opponent could still guard): 3 (cost, always exactly three) + 2 -> total < 5 (gfix-sets-b)
    "G-LD01/001": {2: {"steps[1].conditions[0].kind": 163, "steps[1].conditions[0].count": 5,
                       "steps[1].conditions[0].count_compare": 4}},
}
NOTE = ". 2026-11-18 g_grants.py: the end-of-turn part is given to the called units (action 88 on 0x6B), not scheduled"
HNOTE = ". 2026-11-18 g_grants.py: given to each called unit: event 70 on RC, acting on this unit"


# 2026-11-19 (user: "You pick it", CR 10.27.5.1): every Legion leader gets a hidden AUTO row that lets its player choose which heart
# gives the G unit its name and power after a Stride onto it in Legion. Added at BUILD time by donor_build.build_specs for every
# card whose text has a Legion ACT (the vgsim / engine filter 909 pattern), so no set's encodings change and new sets get it.
# Event 186 "when your G unit strides" reaches a heart's VC rows (retail DZ-BT06/FFR17#1 Chronojet, the base row); condition:
# 2+ grade-3-or-less cards on the VC circle (zone 0x360000 + filter 19 <= 3: leader + heart mate; the G unit is grade 4); choose one -> action 1948
# (gunits.c, engine 10.6.200 / add-on vt49): that card is the G unit's heart. A CPU player keeps the engine's rule pick.
LEGION_HEART_ROW = {
    "from": "DZ-BT06/FFR17#1",
    "entries": {"steps[0].conditions[0]": "DZ-BT04/002#1:steps[1].conditions[0]"},
    "clear": ["steps[0].costs[0]"],
    "set": {"flags": 0,
            # zone 0x360000 never reads a selector's grade field (exe oracle, c2-sets-b 2026-11-19): the G unit (grade 4) is
            # kept out with FILTER 19 (grade <= value, pair builder kind 19 -> grade criterion)
            "steps[0].conditions[0].zone": "0x360000", "steps[0].conditions[0].filters": 1,
            "steps[0].conditions[0].filter": 19, "steps[0].conditions[0].filter_value": 3,
            "steps[0].conditions[0].count": 2, "steps[0].conditions[0].count_compare": 1,
            "steps[0].selects[0].zone": "0x360000", "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 19,
            "steps[0].selects[0].filter_value": 3,
            "steps[0].selects[0].number": "0x10001", "steps[0].selects[0].chooser": 0,
            "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 1948},
    "_note": "2026-11-19 g_grants.legion_heart_row: Stride onto this unit in Legion: choose the heart (action 1948)",
}


# 2026-12-05 (card-fixer): end-of-turn rows the game resolves to nobody. A delayed row (65, held by this unit) acting on 0x86
# "that unit": retail NEVER uses 0x86 there (vgsim-lead game cases Tapir G-BT02/083, Stationery Hero G-EB02/061: drew, retired
# nobody). Retail does the same thing with the same 65 held by the card itself and the row on 0x7b (the cards this card chose this
# turn: Trudeliese DZ-BT02/038, Plendire DZ-BT04/113) or 0x6b (the units this ability called: Semias D-SS10/009, Zorga
# DZ-BT02/013). So only the row's target changes. NOT a grant: a granted end-of-turn row never started in game (replay 165938
# Kundalini G-FC03/047, cause not traced; FightEndPhase fires 35/45/70 at state 9 while duration-1 grants are still on). Also:
# FightEndPhase state 3 = Unstride BEFORE those events, so a delayed row held by a G unit is gone (G-BT02/033 Phoeniciax).
# Rows held by another card and G-unit holders: see the second block of EOT_TARGETS + EOT_HOLD. BT13/041, /101 = the author's.
# Table from the rows installed on I: (scratch eot_table.py): {code: [(row, [(step, effect) on 0x86], new target)]}
EOT_TARGETS = {
    "G-BT02/019": [(1, [(0, 1)], "0x7b0000")],
    "G-BT02/034": [(4, [(0, 0)], "0x7b0000")],
    "G-BT02/081": [(1, [(0, 0)], "0x7b0000")],
    "G-BT02/083": [(2, [(0, 0)], "0x7b0000")],
    "G-BT02/088": [(2, [(0, 1)], "0x7b0000")],
    "G-BT08/091": [(1, [(0, 0)], "0x6b0000")],
    "G-BT09/065": [(1, [(0, 0)], "0x6b0000")],
    "G-EB02/008": [(2, [(0, 0)], "0x7b0000"), (3, [(0, 1)], "0x7b0000")],
    "G-EB02/S04": [(2, [(0, 0)], "0x7b0000"), (3, [(0, 1)], "0x7b0000")],
    "G-EB02/061": [(3, [(0, 0)], "0x7b0000")],
    "G-RC01/028": [(1, [(0, 0)], "0x7b0000")],
    "G-TCB02/019": [(2, [(0, 0)], "0x7b0000")],
    "G-TCB02/067": [(3, [(0, 0)], "0x7b0000")],
    "G-TCB02/069": [(1, [(0, 0)], "0x7b0000")],
    # 2026-12-05 later (vgsim-lead replay 111835: Stationery Hero's row, held by the Hero, still STARTED after #2 put the Hero
    # into the soul; status 35 survives the zone-change reset): rows held by a G unit / G guardian that leaves still start, so
    # the same retail targets. G units (holder this unit already):
    "G-EB02/003": [(3, [(0, 0)], "0x7b0000")],             # its row keeps filter 907 (RC only): the vanguard stays
    "G-FC02/023": [(2, [(0, 1)], "0x7b0000")],
    "G-FC03/024": [(2, [(0, 0)], "0x7b0000")],
    # rows held by ANOTHER card acting on 0x21 (Bigbelly G-EB02/007 drew, retired nobody in game): EOT_HOLD moves the 65 onto
    # this unit (retail), the row acts on 0x7b (chosen) / 0x6b (called)
    "G-BT08/018": [(2, [(0, 0)], "0x6b0000")], "G-BT08/S10": [(2, [(0, 0)], "0x6b0000")],
    "G-BT09/018": [(2, [(0, 0)], "0x7b0000")], "G-BT09/S11": [(2, [(0, 0)], "0x7b0000")],
    "G-CHB02/009": [(5, [(0, 1)], "0x7b0000")], "G-CHB02/036": [(3, [(0, 1)], "0x7b0000")],
    "G-CHB02/S06": [(5, [(0, 1)], "0x7b0000")],
    "G-EB02/007": [(3, [(0, 1)], "0x6b0000")], "G-EB02/S03": [(3, [(0, 1)], "0x6b0000")],
    "G-EB02/059": [(1, [(1, 0)], "0x7b0000")],
    "G-FC04/019": [(2, [(0, 0)], "0x6b0000")],
    "G-TCB02/037": [(3, [(0, 0)], "0x7b0000")],
    "MB/061": [(1, [(0, 0)], "0x7b0000")],
}
# the schedule (row, step, effect) of those rows -> 65 on this unit (0x21). NOT: G-CHB03/055 Styx, G-EB02/015 Meilleur (their COST
# moves the card before the 65, the Gadriel case), G-TCB02/041 Aribelly (the boosted unit is no select).
EOT_HOLD = {"G-BT08/018": [(1, 1, 1)], "G-BT08/S10": [(1, 1, 1)], "G-BT09/018": [(1, 1, 1)], "G-BT09/S11": [(1, 1, 1)],
            "G-CHB02/009": [(2, 1, 1)], "G-CHB02/036": [(2, 2, 1)], "G-CHB02/S06": [(2, 1, 1)], "G-EB02/007": [(1, 1, 0)],
            "G-EB02/S03": [(1, 1, 0)], "G-EB02/059": [(0, 1, 1)], "G-FC04/019": [(1, 0, 2)], "G-TCB02/037": [(1, 0, 1)],
            "MB/061": [(0, 0, 1)]}


# Given end-of-turn rows whose step 0 is a MANDATORY select: the exe's can-activate check (step 0 only) refuses the whole AUTO
# when nothing can be chosen (vgsim-lead replay 165938: Kundalini's given row never started). Only rows where that loses a real
# effect: G-FC03/047 Kundalini's row 2 "retire this unit, and CC1": no face-down damage -> the retire was lost too. "Up to" (256).
ROW_SETS = {"G-FC03/047": [(2, {"steps[0].selects[0].chooser": 256})],
            # 2026-12-05 (vgsim-lead exe find): trigger filter 33 ("ORIGINAL card name has part") is always false in
            # record_filter_pairs 0x1400b1e20 (types 9, 14, > 31 except ours): the trigger never fired. Filter 2 (card name has
            # part). shortcut: a name changed by an effect counts, rare; upgrade = an engine filter for the original name.
            "G-BT09/032": [(1, {"triggers[0].filter": 2})],
            "G-CB03/040": [(1, {"triggers[0].filter": "0x10002"})],
            # select filter 23 ("grade is not N") adds NO criterion in query_filter_pair 0x1400b9060: any grade was offered.
            # A select's own grade + grade_compare are read with zone low 9 (retail deck 0x50009 / drop 0x60009, D-BT02/064,
            # D-BT01/024); compare 6 = != (ecompare 0x1402c8220).
            "G-BT13/094": [(2, {"steps[0].selects[0].zone": "0x50009", "steps[0].selects[0].grade": 2,
                                "steps[0].selects[0].grade_compare": 6, "steps[0].selects[0].filters": 1,
                                "steps[0].selects[0].filter": 8, "steps[0].selects[0].filter_value": 63,
                                "steps[0].selects[0].filter2": 0, "steps[0].selects[0].filter2_value": 0})],
            "G-CHB03/029": [(1, {"steps[0].selects[0].zone": "0x60009", "steps[0].selects[0].grade": 1,
                                 "steps[0].selects[0].grade_compare": 6, "steps[0].selects[0].filters": 0,
                                 "steps[0].selects[0].filter": 0, "steps[0].selects[0].filter_value": 0})]}


def eot_target_rows(ns, code):
    """EOT_TARGETS / ROW_SETS on a loaded spec (build time): the delayed row's 0x86 effects -> the retail target. 1 if changed."""
    fixes = [(r, {f"steps[{hs}].effects[{hk}].target": t for hs, hk in effs}) for r, effs, t in EOT_TARGETS.get(code, [])]
    fixes += ROW_SETS.get(code, [])
    fixes += [(r, {f"steps[{st}].effects[{e}].target": "0x210000"}) for r, st, e in EOT_HOLD.get(code, [])]
    if not fixes or len(ns.abilities) <= max(r for r, _v in fixes):
        return 0
    for row, values in fixes:
        hr = ns.abilities[row]
        hr["set"] = {**hr.get("set", {}), **values}   # (EOT_HOLD rows may repeat a row: merged)
    return 1


def legion_heart_row(ns):
    """donor_build.build_specs: add LEGION_HEART_ROW to a card with a Legion ACT (once). True when added."""
    import copy
    import re
    act = re.compile(r"\{ACT\}\{\{VC\}\}:(\{i:5[5-9]\}|\[?Legion)")
    if not ns.abilities or not ns.ability_texts:
        return False
    if not any(act.search((t or {}).get("en") or "") for t in ns.ability_texts):
        return False
    if any(isinstance(a, dict) and a.get("_note") == LEGION_HEART_ROW["_note"] for a in ns.abilities):
        return False
    ns.abilities.append(copy.deepcopy(LEGION_HEART_ROW))
    ns.ability_texts.append({"en": None, "jp": None})
    return True


def apply_grants(hand, hidden):
    for code, (para, sched, hid, extra) in GRANTS.items():
        if code not in hand:
            continue
        enc = hand[code][para]
        enc["set"] = dict(enc.get("set", {}))
        for s, e, h in sched:
            enc["set"].update({f"steps[{s}].effects[{e}].action": 88, f"steps[{s}].effects[{e}].target": "0x6b0000",
                               f"steps[{s}].effects[{e}].amount": h, f"steps[{s}].effects[{e}].duration": 1})
        enc["set"].update(extra)
        enc["_note"] = enc.get("_note", "") + NOTE
        printed = len(hand[code])
        for h, (st, clear) in hid.items():
            row = hidden[code][h - printed]
            row["set"] = {**row.get("set", {}), **HIDDEN_SET, **st}
            if clear:
                row["clear"] = sorted(set(row.get("clear", [])) | set(clear))
            row["_note"] = row.get("_note", "") + HNOTE
    for code, rows in CONDS.items():
        if code not in hand:
            continue
        for idx, st in rows.items():
            enc = hand[code][idx] if idx < len(hand[code]) else hidden[code][idx - len(hand[code])]
            enc["set"] = {**enc.get("set", {}), **st}
            enc["_note"] = enc.get("_note", "") + ". 2026-11-18 g_grants.py: their condition 227 -> the printed count"


if __name__ == "__main__":
    hand = {"G-BT03/081": {0: {"from": "super:5681#0"}}}
    hidden = {"G-BT03/081": [{"from": "super:5681#1"}]}
    apply_grants(hand, hidden)
    assert hand["G-BT03/081"][0]["set"]["steps[1].effects[2].action"] == 88
    assert hidden["G-BT03/081"][0]["set"]["triggers[0].event"] == 70 and hidden["G-BT03/081"][0]["clear"] == ["steps[0].selects[0]"]
    from types import SimpleNamespace
    lg = SimpleNamespace(abilities=[{"from": "X"}], ability_texts=[{"en": "{ACT}{{VC}}:{i:55} (Legion)", "jp": None}])
    assert legion_heart_row(lg) and not legion_heart_row(lg) and lg.abilities[-1]["set"]["steps[0].effects[0].action"] == 1948
    plain = SimpleNamespace(abilities=[{"from": "X"}], ability_texts=[{"en": "{ACT}{{RC}}:draw", "jp": None}])
    assert not legion_heart_row(plain) and len(plain.abilities) == 1
    st = SimpleNamespace(abilities=[{"from": "X"}, {"from": "Y"}, {}, {"from": "H", "set": {"steps[0].effects[0].action": 15}}])
    assert eot_target_rows(st, "G-EB02/061") and st.abilities[3]["set"]["steps[0].effects[0].target"] == "0x7b0000"
    assert st.abilities[3]["set"]["steps[0].effects[0].action"] == 15 and "set" not in st.abilities[1]
    assert not eot_target_rows(SimpleNamespace(abilities=[{}]), "G-EB02/061") and not eot_target_rows(st, "BT01/001")
    bb = SimpleNamespace(abilities=[{}, {"set": {"steps[1].effects[0].action": 65}}, {}, {}, {}])
    assert eot_target_rows(bb, "G-EB02/007") and bb.abilities[1]["set"]["steps[1].effects[0].target"] == "0x210000"
    assert bb.abilities[3]["set"]["steps[0].effects[1].target"] == "0x6b0000"
    ku = SimpleNamespace(abilities=[{}, {}, {"from": "K"}, {}])
    assert eot_target_rows(ku, "G-FC03/047") and ku.abilities[2]["set"]["steps[0].selects[0].chooser"] == 256
    print("g_grants self check ok")
