"""F5 cardmods (2026-12-07 night, parked G rows -> real effects): the rows of family cardmods, written to the card JSONs.
Run from anywhere: C:/Python314/python.exe -E -X utf8 rows_cardmods.py        (idempotent; --check = only compare)

ROWS[code][idx] = the visible row (text / text_jp kept from the card), HIDDEN[code] = rows appended with "_hidden": true,
CHOICES[code] = the card's "choices" entries (option selects show nothing without them, BRIEF late notes).
The integrator copies ROWS / HIDDEN / CHOICES into each set's hand_encodings.py (HAND / HIDDEN), as stage_heritage_purge.py did.
Engine numbers (gx_cardmods.c): actions 1988 race, 1989 Tenrei identity, 1990 Sandy heal, 1991 LB5 as LB4 this turn,
1992 Valeos power lock, 1993 re-fire "placed on RC"; statuses 633 / 634 / 635 / 636. Retail / gc1.c numbers otherwise.
"""
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
SETS = MS / "sets"

FILES = {   # code -> (glob under sets, card id)
    "G-FC04/017": ("g_fc04_*/cards/*/G-FC04_017_*.json", 25317),
    "G-BT11/037": ("g_bt11_*/cards/*/G-BT11_037_*.json", 25537),
    "G-BT14/024": ("g_bt14_*/cards/*/G-BT14_024_*.json", 26424),
    "G-BT14/S12": ("g_bt14_*/cards/*/G-BT14_S12_*.json", 26612),
    "G-BT14/012": ("g_bt14_*/cards/*/G-BT14_012_*.json", 26412),
    "G-BT14/S07": ("g_bt14_*/cards/*/G-BT14_S07_*.json", 26607),
    "G-CB07/006": ("g_cb07_*/cards/*/G-CB07_006_*.json", 26706),
    "G-CB07/S05": ("g_cb07_*/cards/*/G-CB07_S05_*.json", 26765),
    "G-CB07/019": ("g_cb07_*/cards/*/G-CB07_019_*.json", 26719),
    "G-CB07/015": ("g_cb07_*/cards/*/G-CB07_015_*.json", 26715),
    "G-CB07/S11": ("g_cb07_*/cards/*/G-CB07_S11_*.json", 26771),
    "G-EB03/035": ("g_eb03_*/cards/*/G-EB03_035_*.json", 26235),
    "G-BT13/013": ("g_bt13_*/cards/*/G-BT13_013_*.json", 25813),
    "G-BT13/S09": ("g_bt13_*/cards/*/G-BT13_S09_*.json", 25929),
}

PART_PRISM, PART_SHIRANUI, PART_BLUE_WAVE = 101, 470, 450
RACE_ABYSS_DRAGON = 2
PLACEHOLDER = {"from": "D-BT05/039#1", "set": {"kind": 0, "keyword": 0}, "text": "", "text_jp": "", "_hidden": True,
               "_note": "placeholder row (the Gear Groovy G-CB04/003 #3 shape): HIDDEN kind 0, no trigger; gc1.c 1960 + the visible "
                        "row's action-88 grants of THIS row give the noted AUTO rows instead (a grant with nothing noted gives this inert row)",
               "_close": "exact (placeholder)"}

ROWS, HIDDEN, CHOICES = {}, {}, {}

# ---------------------------------------------------------------- by hand (retail / gc1.c numbers)
# G-EB03/035 Daisupporter #0: retail D-SS03/009 #0 ({Hand} CONT, 206 amount 3 on this card)
ROWS["G-EB03/035"] = {0: {
    "from": "D-SS03/009#0",
    "_note": "retail D-SS03/009 #0 (Steam Breath Dragon): CONT circle 6 (hand), action 206 amount 3 on 0x230000 = status 104 "
             "StrideCostDiscardGrade (read 0x140161ffb / 0x1403170d5, Stride cost sum 0x1400c0cb4): 'may be discarded as a grade 3 "
             "while paying the cost for Stride'. The Super's 833 + replace 9 0x2000007f (Dimensional Robo G units only) has no "
             "exe reader; gc1.c 1973 (status 624, G unit part filter) knows only parts 531 / 217 / 406 by id lists, not 127",
    "_close": "INEXACT (shortcut): any G unit's Stride (not only a 'Dimensional Robo' G unit); the drop-zone half ('may be chosen "
              "as a grade 3 for a drop-zone cost') is NOT done (status 133 TreatGrade has no reader in the exe's status calls)"}}

# G-BT14/012 / S07 Balaam #1: CB1 + own face-down G zone copy face up (G-BT11/006 #2 shape), choose an opponent RG,
# 135 (retail D-BT12/015: + that unit's power), drive +1 (23), retire it (15); "you may SC2 per face up G zone card" = a
# two-option choice + 7 amount 963 (gc1.c GC1_GZ_COUNTS number: 2 x face-up G zone cards, resolve 0x1403175e0 in 0x1402f67c3)
for code in ("G-BT14/012", "G-BT14/S07"):
    cid = FILES[code][1]
    ROWS[code] = {1: {
        "from": "super:17531#1",
        "set": {"steps[0].costs[1].filter_value": cid,
                "steps[0].effects[0].target": "0x210000", "steps[0].effects[0].action": 135, "steps[0].effects[0].amount": 0,
                "steps[0].effects[0].duration": 1,
                "steps[1].selects_count": 1, "steps[1].selects[0].zone": 0, "steps[1].selects[0].number": "0x10004",
                "steps[1].effects[0].target": 1, "steps[1].effects[0].action": 7, "steps[1].effects[0].amount": 963,
                "steps[1].effects[0].cond_kind": 18, "steps[1].effects[0].cond_count": 0},
        "_note": "Super row 17531#1: ACT VC 1/turn, cost CB1 (0x10001) + a face-down G zone card with this card's name turned face up "
                 "(cost 0x1001c, zone 0x470003, filter 1 = this id). Step 0: choose an opponent's rear-guard (0x3000e); retail 135 "
                 "(status 1 Power, per_x case 0x1402f6849 at dispatch: the chosen unit's power, retail D-BT12/015 Rosarium Fairy) on "
                 "this unit until end of turn, drive +1 (23), retire it (15, after the power was read). Step 1: a two-option "
                 "choice (0x10004, labels in choices) and option 0 = Soul Charge 963 (gc1.c number, GC1_GZ_COUNTS: two per face-up "
                 "G zone card; the effect amount goes through resolve_number 0x1403175e0 at 0x1402f67c3)",
        "_close": "exact (checked by the tools, not seen in game)"}}
    CHOICES[code] = [{"ability": 1, "step": 1, "options": [{"en": "Soul Charge.", "jp": "ソウルチャージする"},
                                                           {"en": "Don't Soul Charge.", "jp": "ソウルチャージしない"}]}]

# G-CB07/006 / S05 Shining Garnet #1: gc1.c 1960 (Gear Groovy) on the PR♥ISM heart + an action-88 grant of placeholder #3
for code in ("G-CB07/006", "G-CB07/S05"):
    cid = FILES[code][1]
    ROWS[code] = {1: {
        "from": "super:17669#1",
        "set": {"steps[0].costs[1].filter_value": cid,
                "steps[0].selects_count": 1, "steps[0].selects[0].zone": "0x360006", "steps[0].selects[0].filters": 1,
                "steps[0].selects[0].filter": 2, "steps[0].selects[0].filter_value": PART_PRISM,
                "steps[0].selects[0].number": "0x10001",
                "steps[0].effects_count": 2,
                "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 1960, "steps[0].effects[0].amount": 0,
                "steps[0].effects[0].replace": 0, "steps[0].effects[0].replace_value": 0,
                "steps[0].effects[1].index": 1, "steps[0].effects[1].target": "0x210000", "steps[0].effects[1].action": 88,
                "steps[0].effects[1].amount": 3, "steps[0].effects[1].duration": 1},
        "_note": "Super row 17669#1 (their 1054): ACT VC 1/turn, cost CB1 + this card's face-down G zone copy face up. Choose the "
                 "heart (select 0x360006 = a card on your VC circle other than this card, query zone 14: the heart under the G unit; "
                 "filter 2 = PR♥ISM 101); gc1.c 1960 notes its FIRST AUTO row, the action-88 grant of placeholder #3 (until end "
                 "of turn) registers that AUTO instead (status 0x2F +0x58 handle, gc1.c gc1_status_add_hook)",
        "_close": "INEXACT (shortcut): 'an ability' = the heart's FIRST AUTO (gc1.c 1960); its CONT / ACT abilities cannot be chosen; "
                  "until end of turn. Checked by the tools, not seen in game"}}
    HIDDEN[code] = [dict(PLACEHOLDER)]

# ---------------------------------------------------------------- pieces (gx_cardmods.c)
# G-FC04/017 Droll Kimberly #1: the Super row with GB8 (keyword 29 active 8, as G-FC04/006 #1) and 1988 for their 985
ROWS["G-FC04/017"] = {1: {
    "from": "super:15987#1",
    "set": {"keyword": 29, "active_value": 8, "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0,
            "steps[0].conditions[0].count_compare": 0, "steps[0].effects[2].action": 1988},
    "_note": "Super row 15987#1: AUTO VC GB8 (header keyword 29, active value 8, as G-FC04/006 #1), this unit attacks a vanguard "
             "(12). Step 0: up to five soul cards (0x80001, number 0x50002 = up to 5 + call, chooser 256), called to separate RC "
             "(4); every unit this ability called (0x6b0000) +5000 and gx_cardmods.c 1988 (status 633 = race 2 Abyss Dragon, read "
             "in the query criteria hook 0x14011cb70 for criterion 7) until end of turn. Step 1: hidden #2 granted until end "
             "of that battle (18, duration 2) = 918 +10000 per Abyss Dragon (filter 7 = 2) on your RC (cond zone 0x30001)",
    "_close": "exact for card queries (selects, costs, conditions, 918 counts); shortcut: a trigger / history filter (record pair "
              "0x1400b1e20) does not see the given race. Checked by the tools, not seen in game"}}

# G-BT11/037 Tenrei #0: CONT RC GB1 (15), your turn (1011), your 'Shiranui' vanguard gets status 634
ROWS["G-BT11/037"] = {0: {
    "from": "super:16198#0",
    "set": {"keyword": 15, "steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 1011, "steps[0].conditions[0].count": 0,
            "steps[0].conditions[0].count_compare": 0,
            "steps[0].effects[0].target_filter_value": PART_SHIRANUI, "steps[0].effects[0].action": 1989,
            "steps[0].effects[0].amount": 0, "steps[0].effects[0].amount2": 0},
    "_note": "Super row 16198#0 (their 985): CONT RC GB1 (keyword 15), condition 1011 (your turn), target your vanguard "
             "(0x20001) with 'Shiranui' (filter 2 = 470): gx_cardmods.c 1989 = status 634; the query criteria hook makes a card "
             "with 634 also pass a name (criteria 1 / 2), nation (5), clan (6) or race (7) criterion that one of its "
             "opponent's vanguards (VC unit) passes (the game's own criteria function on that card)",
    "_close": "INEXACT (shortcut): through card queries only (selects, costs, conditions, counts); name tests outside a query "
              "(zone lows 'same name as your vanguard', history / trigger record filters) do not see the copied identity. "
              "Checked by the tools, not seen in game"}}

# G-BT14/024 / S12 Gastille #1: AUTO when placed on RC (2), 1/turn, GB2 + Darkness; up to two grade 2 soul cards: gc1.c 1960
# notes their first AUTO rows, into the drop (20), two 88 grants of placeholder #2; step 1: 1993 re-fires 'placed on RC'
for code in ("G-BT14/024", "G-BT14/S12"):
    ROWS[code] = {1: {
        "from": "BT01/073#0",
        "set": {"kind": 2, "circle_count": 1, "circle": 2, "keyword": 16, "flags": 1, "triggers[0].join": 1,
                "triggers[0].event": 2, "steps": 2,
                "steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 1000, "steps[0].conditions[0].subject": 70,
                "steps[0].conditions[0].count": 1, "steps[0].conditions[0].count_compare": 1,
                "steps[0].costs_count": 0,
                "steps[0].selects_count": 1, "steps[0].selects[0].zone": "0x80001", "steps[0].selects[0].filters": 1,
                "steps[0].selects[0].filter": 22, "steps[0].selects[0].filter_value": 2,
                "steps[0].selects[0].number": "0x20001", "steps[0].selects[0].chooser": 256,
                "steps[0].effects_count": 3,
                "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 1960,
                "steps[0].effects[1].index": 1, "steps[0].effects[1].target": "0x1b0000", "steps[0].effects[1].action": 20,
                "steps[0].effects[2].index": 2, "steps[0].effects[2].target": "0x210000", "steps[0].effects[2].action": 88,
                "steps[0].effects[2].amount": 2, "steps[0].effects[2].duration": 1,
                "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].selects_count": 0,
                "steps[1].effects_count": 2,
                "steps[1].effects[0].target": "0x210000", "steps[1].effects[0].action": 88, "steps[1].effects[0].amount": 2,
                "steps[1].effects[0].duration": 1,
                "steps[1].effects[1].index": 1, "steps[1].effects[1].target": "0x210000", "steps[1].effects[1].action": 1993},
        "_note": "Super row 17543#1 (their 1035, a CONT replacement) rebuilt as an AUTO: RC, this unit placed on RC (2), 1/turn "
                 "(stops the re-fired event from running it again), GB2 (keyword 16), Darkness (1000 subject 70 PutSoul >= 1, as "
                 "the importer maps their 804). Step 0: up to two grade 2 soul cards (0x80001, filter 22 = 2, chooser 256); "
                 "gc1.c 1960 notes the first AUTO row of each, they go to the drop (20), and the first of two action-88 grants "
                 "of placeholder #2 (until end of turn) registers the first noted AUTO. Step 1: the second grant, then "
                 "gx_cardmods.c 1993 fires event 2 'placed on RC' for this unit again (fire_event 0x140313080) so the copied "
                 "'when placed' AUTOs activate",
        "_close": "INEXACT (shortcut): an AUTO after the placement, not a replacement; each card gives its FIRST AUTO only (gc1.c "
                  "1960: no CONT / ACT, no second AUTO); the copied 'when placed on RC from hand' (event 19) AUTOs are not re-fired; "
                  "'put into the drop' is the soul-blast act (20); 1/turn added. Checked by the tools, not seen in game"}}
    HIDDEN[code] = [dict(PLACEHOLDER)]

# G-CB07/019 Flash Sapphire #2: ACT drop, cost bind this card (0x230000, 0x10009 as G-BT13/026 #2), 1991 on you
ROWS["G-CB07/019"] = {2: {
    "from": "super:17683#2",
    "set": {"circle": 9, "steps[0].effects[0].target": "0x260001", "steps[0].effects[0].action": 1991,
            "steps[0].effects[0].duration": 1},
    "_note": "Super row 17683#2 (their 819): ACT, drop zone (circle 9), cost bind this card (0x230000, 0x10009, as G-BT13/026 #2; "
             "the exe binds a card face up). gx_cardmods.c 1991 = status 637 on your player card (0x260001, as retail player "
             "statuses) until end of turn; bt17.c's Limit Break hook (0x140169a10 replaced) then answers an LB5 check of your "
             "fighter with 4+ damage, as gc1.c 916 does",
    "_close": "INEXACT (shortcut): EVERY LB5 ability of yours becomes LB4 until end of turn, not one chosen ability of your "
              "vanguard. Checked by the tools, not seen in game"}}

# G-CB07/015 / S11 Sandy #0: {Hand} CONT 1990 on this card (status 635)
for code in ("G-CB07/015", "G-CB07/S11"):
    ROWS[code] = {0: {
        "from": "D-SS03/009#0",
        "set": {"steps[0].effects[0].action": 1990, "steps[0].effects[0].amount": 0},
        "_note": "{Hand} CONT (circle 6, the retail D-SS03/009 #0 shape) on this card (0x230000): gx_cardmods.c 1990 = status 635; "
                 "the query criteria hook passes criterion 13 (trigger type, filter 17) value 4 (Heal) for a card with a live 635 "
                 "in its owner's hand: the G guardian call cost 'discard a Heal' (filter 17 = 4) can take it",
        "_close": "INEXACT (shortcut): regarded as a Heal for EVERY card query on the hand (any 'Heal from hand' cost or select), not "
                  "only the G guardian cost; NOT-Heal filters (0x8004) are not changed. Checked by the tools, not seen in game"}}

# G-BT13/013 / S09 Valeos #1: event 186 + filter 2 Blue Wave (G-BT06/005 shape), SB1 Blue Wave, opponent's VG: 203 = 11000 +
# 1992 (status 636: its power statuses sum 0 until end of turn)
for code in ("G-BT13/013", "G-BT13/S09"):
    ROWS[code] = {1: {
        "from": "super:17055#1",
        "set": {"triggers[0].filter": 2, "triggers[0].filter_value": PART_BLUE_WAVE,
                "steps[0].costs[0].zone": 1, "steps[0].costs[0].filter_value": PART_BLUE_WAVE,
                "steps[0].selects[0].zone": "0x2000e",
                "steps[0].effects_count": 2,
                "steps[0].effects[0].action": 203, "steps[0].effects[0].amount": 11000, "steps[0].effects[0].duration": 1,
                "steps[0].effects[1].index": 1, "steps[0].effects[1].target": "0x1b0000", "steps[0].effects[1].action": 1992,
                "steps[0].effects[1].duration": 1},
        "_note": "Super row 17055#1 (their 1336): AUTO VC, optional cost SB1 of a 'Blue Wave' card (zone 1 + filter 2 = 450, as "
                 "G-BT01/074), your G unit with 'Blue Wave' strides (186 + trigger filter 2, the G-BT06/005 / G-BT08/014 shape). "
                 "Choose an opponent's vanguard (0x2000e): retail 203 = status 103 ChangeBasePower 11000 (base power 0x1401163a0 "
                 "reads it with no card filter at 0x14011640c) + gx_cardmods.c 1992 = status 636 until end of turn: the status "
                 "sum hook (0x1401128a0, dzbt10_e4.c) returns 0 for kinds 1 (power), 3 (boost) and 0x8d (attach) on its status "
                 "list; kind 4 (Guard: the guardians' shield in its power, 0x1401173e0) still adds",
        "_close": "INEXACT (shortcut): 'original card name' = name part filter 2 (as every G row with event 186); a Legion vanguard "
                  "keeps its mate's base power (0x1401163a0 adds it); a later base-power change by another effect wins. Checked "
                  "by the tools, not seen in game"}}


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
            cur = ab[idx]
            assert cur.get("text"), (code, idx, "no text")
            ab[idx] = {**spec, "text": cur["text"], "text_jp": cur.get("text_jp", ""), "_hand": True}
        hid = HIDDEN.get(code, [])
        if hid:
            vis = [a for a in ab if not a.get("_hidden")]
            n_vis = len(vis)
            # the placeholder index the visible row grants = len(visible rows) (hidden rows come after the visible ones)
            assert len(ab) in (n_vis, n_vis + len(hid)), (code, len(ab))
            d["abilities"] = ab = vis + [{**h, "_hand": True} for h in hid]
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
    # grant indexes: Garnet grants #3, Gastille #2 = the placeholder's index
    for code, want in (("G-CB07/006", 3), ("G-CB07/S05", 3), ("G-BT14/024", 2), ("G-BT14/S12", 2)):
        _f, d = _card(code)
        if not check or changed == 0:
            assert d["abilities"][want].get("_hidden") and d["abilities"][want]["from"] == "D-BT05/039#1", (code, want)
    print(f"{changed} card file(s) {'differ' if check else 'written'}")
    return changed


if __name__ == "__main__":
    sys.exit(1 if apply("--check" in sys.argv) and "--check" in sys.argv else 0)
