"""2026-12-07 night, family F3 "events" (parked G rows -> real effects): writes the card JSON rows of this family.
Run from anywhere: C:/Python314/python.exe -E -X utf8 stage_events.py [--check]
--check: only compare (exit 1 when a row differs from ROWS), nothing written.

The rows here are the single source: bench_gxevents/vgsim/tests/test_gx_events_20261207.py builds them with rowlab from the card
JSONs. Engine numbers (output/engines/engine_g_test/gx_events.c): events 1978 (this unit retired from RC for the effect or cost
of your card, trigger filters on the SOURCE), 1979 (your rear-guard retired the same way: pair 1 on the retired card, pair 2 on
the source), 1980 (the number of your units in harmony becomes four or more), 1981 (your opponent shuffles their deck by their
own card's effect); conditions 1265 (a locked card was unlocked this turn by your card's effect), 1266 (your card went from your
damage zone to your drop zone this turn), 1267 (this card was engorged this turn, any instance).
"""
import glob
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
SETS = MS / "sets"

ROWS = {}      # (card file glob, index) -> row dict (text / text_jp are taken from the card)
CHOICES = {}   # card file glob -> the card's "choices" entry for one ability (replaces an entry of that ability)

# ---- G-BT12/046 Sacred Tree Dragon, Rainbow Cycle Dragon #1 (by hand: gc1.c 1967 + 1957, as G-CB07/012 Elly #2) ----------------
ROWS[("g_bt12_*/cards/neo_nectar/G-BT12_046_*.json", 1)] = {
    "from": "super:16848#1",
    "set": {"circle_count": 1, "circle": 23, "triggers[0].event": 1967, "triggers[0].scope": 0, "triggers[0].grade": 0,
            "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
            "steps[0].costs[0].reduce": 0,
            "steps[0].effects[0].action": 1957, "steps[0].effects[0].target": "0x230000"},
    "_note": "Super 16848#1 (their sub-event 18) on gc1.c event 1967 'this card is put into the G zone face up' (any Unstride act: "
             "the end-of-turn return of the G unit AND a G guardian's return row 207; gc1_gzone_from_vc_check, fired only with "
             "DD2_GFIX), circle 23 (this card face up in the G zone), optional (flags 0x10000). Cost type 11 (put on the bottom of "
             "the deck) x2 from the drop zone, filter 4 = 1 (normal unit). gc1.c 1957 turns this card face down (card_set_face_down "
             "0x1401196d0). Turned face up for a cost = cost 28, no Unstride act -> no 1967 (the text's exception holds by itself)",
    "_close": "INEXACT: the cost does not check that the two normal units share a card name (the Super's reduce dword 0x4000000 "
              "is never read by the exe; no cost selector says 'same name as the other paid card'). Needs DD2_GFIX (1967)",
}

# ---- G-FC04/008 Rikudo Stealth Dragon, Rokushikirakan #1 (by hand: retail 466 + gc1.c trigger filter 908) ------------------
ROWS[("g_fc04_*/cards/nubatama/G-FC04_008_*.json", 1)] = {
    "from": "super:15978#1",
    "set": {"keyword": 29, "active_value": 8,
            "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0,
            "triggers[0].event": 466, "triggers[0].grade": 0, "triggers[0].filters": 1,
            "triggers[0].filter": 908, "triggers[0].filter_value": 0x200},
    "_note": "Retail event 466 'your opponent's unit moves to GC' (guardian placed events sub_140315fd0: fired per guardian with "
             "fire_event 0x140316119 to the OTHER player, r15w = 0x140126e60(owner); no source, so the trigger filters test the "
             "guardian, as DZ-SS11/009 #2) + gc1.c trigger filter 908 mask 0x200 = its previous position (+0x12) is 9 (hand): G "
             "guardians (18), interceptors (2-6) and calls from the deck (8) do not count. GB8 = keyword 29 + active_value 8 "
             "(as G-FC04/001 #1). Retail alternative cost layout in step 0 (0x10012, CB1 option 0 / SB1 option 1) + the card's "
             "'choices' row; your opponent chooses two from their hand and discards (select 0x40018 number 0x20001 chooser 1 + "
             "action 27, retail BT01/035 #1)",
    "_close": "exact (checked by the tools, not seen in game)",
}
CHOICES["g_fc04_*/cards/nubatama/G-FC04_008_*.json"] = {
    "ability": 1, "step": 0, "options": [{"en": "Counter Blast 1.", "jp": "{CB:1}"}, {"en": "Soul Blast 1.", "jp": "{SB:1}"}]}

# ---- G-EB03/015 / S09 Magna Daibird #1 + hidden #2 (by hand: the Super rows, guardian retire limited to GC) ----------------
for _code, _sid, _id in (("015", "17442", 26215), ("S09", "17515", 26309)):
    ROWS[(f"g_eb03_*/cards/dimension_police/G-EB03_{_code}_*.json", 1)] = {
        "from": f"super:{_sid}#1",
        "set": {"steps[0].costs[0].filter_value": _id},
        "_note": f"Super {_sid}#1: ACT VC 1/Turn, cost 28 (turn a face-down G zone card face up) on 0x470003 + filter 1 = this "
                 f"card's name (id {_id}), action 88 gives hidden row #2 (index 2) to this unit",
        "_close": "exact (checked by the tools, not seen in game)",
    }
    ROWS[(f"g_eb03_*/cards/dimension_police/G-EB03_{_code}_*.json", 2)] = {
        "from": f"super:{_sid}#2",
        "set": {"steps[2].selects[0].zone": "0x5f000e"},
        "_note": "Granted row (kind 0, given by #1): retail 466 'when your opponent places a guardian' (one per guardian placed), "
                 "SB1, reveal three (action 8), step 1 only if no revealed card lacks 'Dimensional Robo' (kind 6 + filter 15 = "
                 "part 127): up to one grade 3 of them into hand; step 2 'if you do' (kind 19, AppendHand result): choose one of "
                 "your opponent's guardians and retire it; shuffle. 2026-12-07: the Super's retire select zone 0xD000E (zone high "
                 "13 = query zone 2, the VC: it retired the VANGUARD, the 'no vanguard' vgsim crash) -> 0x5F000E (query zone 4 = "
                 "GC + opponent's, retail DZ-BT09/008)",
        "_close": "exact (checked by the tools, not seen in game)",
        "_hidden": True, "text": "", "text_jp": "",
    }

# ---- G-BT13/059 Initial Celestial, Ruhiel #1 (by hand: retail 426 + filter 2, gc1.c filter 910 in step 1) --------------------
ROWS[("g_bt13_*/cards/angel_feather/G-BT13_059_*.json", 1)] = {
    "from": "super:17101#1",
    "set": {"triggers[0].event": 426, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 2,
            "triggers[0].filter_value": 214, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
            "steps[1].conditions[0].kind": 5, "steps[1].conditions[0].zone": "0x70002", "steps[1].conditions[0].filters": 1,
            "steps[1].conditions[0].filter": 910, "steps[1].conditions[0].filter_value": 1,
            "steps[1].conditions[0].count": 0, "steps[1].conditions[0].count_compare": 0},
    "_note": "Retail event 426 'your unit is placed on VC' (vanguard_placed_events 0x140315de0, fire_event: the trigger filters "
             "test the placed unit, as retail DZ-BT06/034 #1) + filter 2 = part 214 'Celestial'; cost: this unit into soul; CC1 "
             "(modtool's retail Counter Charge shape). Step 1: kind 5 on zone 0x70002 (damage zone, face up) + gc1.c filter 910 "
             "(same card name as a unit on your VC, cards_share_name 0x140115390) -> draw",
    "_close": "exact (checked by the tools, not seen in game)",
}

# ---- G-BT13/065 Ajargal Liberator #0 (by hand: retail 223 + filter 2 on the source, condition 232) -------------------------
ROWS[("g_bt13_*/cards/gold_paladin/G-BT13_065_*.json", 0)] = {
    "from": "super:17107#0",
    "clear": ["steps[0].conditions[1]"],
    "set": {"keyword": 15, "triggers[0].event": 223, "triggers[0].filters": 1, "triggers[0].filter": 2,
            "triggers[0].filter_value": 193,
            "steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 232, "steps[0].conditions[0].count": 0,
            "steps[0].conditions[0].count_compare": 0,
            "steps[1].selects[0].filter_value": 193, "steps[1].selects[0].place": 0,
            "steps[2].selects[0].number": 5},
    "_note": "Retail event 223 'this unit is placed on RC by your card's ability' (RC placed events 0x1403158cf, fire_event_source "
             "= list [source]; dispatcher case 0x1402d57eb applies the trigger filters to that list) + filter 2 = part 193 "
             "'Liberator' on the source. 'From your deck' = step-0 condition 232 (this unit has an EntryRearguardFromDeck record "
             "this turn, per_card_history type 52). GB1 = keyword 15. Look at three (9), call up to two 'Liberator' (part 193) "
             "to separate RC (number 0x20002 mode 2, no place, retail BT02/021 #1), the rest to the bottom (select 0x1a0000 "
             "number 5 + 41, retail BT03/007 #1)",
    "_close": "INEXACT: the source's CURRENT name is tested, not its original name (filter 33 is not read by record_filter_pairs "
              "0x1400b1e20: types above 31 fall to its default = false); a unit of this card that entered RC from the deck "
              "earlier in the turn and is placed again by a Liberator's effect from elsewhere would also pass condition 232",
}

# ---- G-BT13/039 Heavy Bullet Dragon, Diablocannon #2 (retail 202 + filter 8 = 62, gx_events.c condition 1267) -------------
ROWS[("g_bt13_*/cards/tachikaze/G-BT13_039_*.json", 2)] = {
    "from": "super:17081#2",
    "clear": ["steps[0].conditions[1]", "steps[0].conditions[2]"],
    "set": {"keyword": 15, "circle_count": 0, "circle": 0, "triggers[0].event": 202, "triggers[0].filters": 1,
            "triggers[0].filter": 8, "triggers[0].filter_value": 62,
            "steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 1267, "steps[0].conditions[0].count": 0,
            "steps[0].conditions[0].count_compare": 0,
            "steps[0].effects[1].target": "0x1f0000"},
    "_note": "Retail event 202 'this unit is retired from RC by your vanguard's ability' (FightActRetreat 0x140338d9c, "
             "fire_event_source = list [source], every retire with the act's by-ability bit 7, costs included; case 0x1402d58ff "
             "source on VC) + trigger filter 8 = 62 (the source has the Engorge keyword), as G-BT13/078 #1. 'This ENGORGED unit' = "
             "gx_events.c condition 1267 (gc1.c's Engorge note g_gc1_eng for this card this turn, any version: the retire moved "
             "it). GB1 = keyword 15. Cost: discard one; call this card (select 0x230000 number 0x10002) and the called card "
             "(0x1f0000, retail D-BT01/024 #0) gets +5000",
    "_close": "INEXACT (small): 'engorged' = engorged earlier this turn by this card object; a unit that engorged, left the field "
              "and came back before being retired still counts",
}

# ---- G-BT13/057 Black Talent, Lyla #0 (gx_events.c condition 1266) ----------------------------------------------------------
ROWS[("g_bt13_*/cards/angel_feather/G-BT13_057_*.json", 0)] = {
    "from": "super:17099#0",
    "set": {"steps[0].conditions[0].kind": 1266, "steps[0].effects[0].duration": 0},
    "_note": "CONT RC +6000 while gx_events.c condition 1266 holds: one of your cards went from your damage zone to your drop zone "
             "this turn (stamped when gc1.c's event 944 fires: the PutDrop loop's card fetch mid hook 0x140333c91, any cause, heal "
             "triggers too); plain CONT power has no duration (retail D-BT04/024 #0)",
    "_close": "exact (checked by the tools, not seen in game)",
}

# ---- G-TD15/003 Alter Ego Neo Messiah #1 (gx_events.c condition 1265) -------------------------------------------------------
ROWS[("g_td15_*/cards/link_joker/G-TD15_003_*.json", 1)] = {
    "from": "super:17028#1",
    "set": {"steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0x10000,
            "steps[0].conditions[1].kind": 1265, "steps[0].conditions[1].count": 0, "steps[0].conditions[1].count_compare": 0},
    "_note": "Event 70 (beginning of your end phase), VC, GB2 = header keyword 16 (the exe's GB gate 0x140169670 counts the VC G "
             "unit + face-up G zone = the text's 'two or more face up G units in total'). gx_events.c condition 1265: a locked "
             "card was unlocked this turn by an effect of your card (an ability-store record of type 0x1E Unlock with a source "
             "card of yours, seen by hist_append_hook; the end-of-turn rule unlock has no source). SB1: draw two",
    "_close": "exact (checked by the tools, not seen in game)",
}

# ---- G-BT10/069 Rupture Dragon, Minirex #1 (gx_events.c event 1978) ---------------------------------------------------------
ROWS[("g_bt10_*/cards/tachikaze/G-BT10_069_*.json", 1)] = {
    "from": "super:15731#1",
    "clear": ["steps[0].conditions[0]", "steps[0].effects[0]"],
    "set": {"triggers[0].event": 1978, "triggers[0].filters": 1, "triggers[0].filter": 2, "triggers[0].filter_value": 458,
            "steps[0].conditions_count": 0, "steps[0].effects_count": 0,
            "steps[1].selects[0].filter_value": 458},
    "_note": "gx_events.c event 1978 'this unit is retired from RC for the effect or cost of your card' (re-fired after the game's "
             "301, FightActRetreat 0x140338daf fire_event_source = list [source]; dispatched as this unit with the trigger filters "
             "on that source) + filter 2 = part 458 'Rex' on the source (their 802 sub 9 + pair). CB2; search the deck for up to "
             "two grade 1+ 'Rex' (filter 2 / 18) and call them (number 0x20002 mode 2), shuffle, 65 schedules hidden row #2 (end "
             "of that turn: bind 0x6b0000 = the units this ability called). Their action 905 ('choose one of your RC', our 905 is "
             "Link Joker delete) dropped",
    "_close": "INEXACT: the two units may be called to any RC (the 'choose one of your RC / same column as it' part has no select "
              "place: none names the column of a chosen circle)",
}

# ---- G-EB03/040 Racer Deletor, Baird #0 (gx_events.c event 1979) ------------------------------------------------------------
ROWS[("g_eb03_*/cards/link_joker/G-EB03_040_*.json", 0)] = {
    "from": "super:17467#0",
    "clear": ["steps[0].conditions[0]"],
    "set": {"triggers[0].event": 1979, "triggers[0].filters": 2, "triggers[0].filter": 2, "triggers[0].filter_value": 406,
            "triggers[0].filter2": 2, "triggers[0].filter2_value": 406, "steps[0].conditions_count": 0},
    "_note": "gx_events.c event 1979 'your rear-guard is retired from RC for the effect or cost of your card' (re-fired after 301 "
             "with list [source]): trigger pair 1 tests the retired card (filter 2 = part 406 'Deletor'), pair 2 the source "
             "(part 406). +2000 to this unit until end of turn",
    "_close": "exact (checked by the tools, not seen in game)",
}

# ---- G-BT12/104 Air Elemental, Bluroon #0 (gx_events.c event 1981) ----------------------------------------------------------
ROWS[("g_bt12_*/cards/cray_elemental/G-BT12_104_*.json", 0)] = {
    "from": "super:16905#0",
    "set": {"triggers[0].event": 1981, "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0, "steps[0].effects[1].amount": 1},
    "_note": "gx_events.c event 1981 'your opponent shuffles their deck by the effect of their own card' (fired from eff_hook for "
             "action 12 on the player's own deck, target not 14, while that player's card's ability resolves) on RC: +5000 and "
             "hidden row #1 (super 16905#2: CONT RC/GC action 14 = Resist) given until end of turn (action 18 amount 1 = OUR "
             "hidden row index; the Super's 2 would point past the card)",
    "_close": "INEXACT (small): only action-12 shuffles count (every 'shuffle your deck' of retail and our rows); a shuffle inside "
              "another engine action is not seen",
}

# ---- G-CB07/043 Seedling Voice, Lauris #2 (gx_events.c event 1980) ----------------------------------------------------------
ROWS[("g_cb07_*/cards/bermuda_triangle/G-CB07_043_*.json", 2)] = {
    "from": "super:17709#2",
    "set": {"triggers[0].event": 1980, "triggers[0].scope": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
            "triggers[0].filter_value": 0},
    "_note": "gx_events.c event 1980 'the number of your units in harmony becomes four or more' (eff_hook, action 18 giving a "
             "keyword-147 row = the 'in harmony' marker: units on your VC / RC with that row (filter 8 = 147) or noted this turn, "
             "plus the new targets; fired when that count goes from three or less to four or more), RC 1/Turn: SC1",
    "_close": "exact (checked by the tools, not seen in game)",
}


def card(rel):
    f = next(iter(sorted(glob.glob(str(SETS / rel)))))
    return Path(f), json.loads(Path(f).read_text(encoding="utf8"))


def save(f, d):
    raw = f.read_bytes()
    s = json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    if b"\r\n" in raw:
        s = s.replace("\n", "\r\n")
    f.write_bytes(s.encode("utf8"))


def main(check):
    bad = 0
    by_file = {}
    for (rel, idx), row in ROWS.items():
        by_file.setdefault(rel, []).append((idx, row))
    for rel in sorted(set(by_file) | set(CHOICES)):
        f, d = card(rel)
        ab = d["abilities"]
        new = json.loads(json.dumps(d))
        for idx, row in by_file.get(rel, ()):
            old = ab[idx]
            r = {k: v for k, v in row.items() if k not in ("text", "text_jp")}
            r = {**r, "text": row.get("text", old.get("text", "")), "text_jp": row.get("text_jp", old.get("text_jp", "")),
                 "_hand": True}
            if old.get("_hidden") or row.get("_hidden"):
                r["_hidden"] = True
            new["abilities"][idx] = r
        if rel in CHOICES:
            c = CHOICES[rel]
            new["choices"] = [x for x in new.get("choices", []) if x.get("ability") != c["ability"]] + [c]
        if new != d:
            bad += 1
            print(("DIFFERS " if check else "write ") + f.name)
            if not check:
                save(f, new)
        else:
            print("same   " + f.name)
    return 1 if (check and bad) else 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
