"""2026-12-07 night, family F6 "flow" (parked G rows -> real effects): writes the card JSON rows of this family.
Run from anywhere: C:/Python314/python.exe -E -X utf8 stage_flow.py [--check]
--check: only compare (exit 1 when a row differs from ROWS), nothing written.

The rows here are the single source: bench_gxflow/vgsim/tests/test_gx_flow_20261207.py builds them with rowlab from the card
JSONs. Engine numbers (gx_flow.c): actions 1994 (additional main + battle phase), 1995 (1972's status 623 from an AUTO / ACT,
until end of turn), 1996 (remember the cards discarded for this turn's Stride cost), event 1988 (your cards were discarded
from hand for your Stride cost). Numbers by hand: retail / gc1.c (913 not-chosen filter, 1085 unlock results, 1957 face down).
"""
import glob
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
SETS = MS / "sets"

H = "0x"
ROWS = {}   # (card file glob, index) -> row dict (text / text_jp are taken from the card)

# ---- G-BT14/071 Daylight Angel #1 (by hand, retail + gc1.c filter 913) -------------------------------------------------
ROWS[("g_bt14_*/cards/genesis/G-BT14_071_*.json", 1)] = {
    "from": "super:17590#1",
    "clear": ["steps[2]", "steps[3]"],
    "set": {"steps": 3,
            "steps[2].effects_count": 2,
            "steps[2].effects[0].target": "0x1e0000", "steps[2].effects[0].action": 27,
            "steps[2].effects[0].target_filters": 1, "steps[2].effects[0].target_filter": 913,
            "steps[2].effects[0].target_filter_value": 0,
            "steps[2].effects[1].target": "0x1", "steps[2].effects[1].action": 5, "steps[2].effects[1].amount": 1,
            "steps[2].effects[1].cond_zone": "0x1b0000", "steps[2].effects[1].cond_filters": 1,
            "steps[2].effects[1].cond_filter": 2, "steps[2].effects[1].cond_filter_value": 58,
            "steps[2].effects[1].cond_kind": 5, "steps[2].effects[1].cond_count": 1},
    "_note": "2026-12-07 F6 flow (by hand; Super 17590#1's frame): RC ACT, cost CB1 + this unit into soul (cost 4). Step 0 reveals the "
             "top three (8 on 0x190001, target_number 3); step 1 chooses up to one of them (0x1e0000, chooser 256) and puts it into "
             "the soul (22); step 2: the revealed cards NOT chosen in select 0 (target 0x1e0000 + gc1.c filter 913 value 0) into "
             "the drop zone (27, as retail D-BT02/104), then draw 1 if the chosen card has 'Regalia' (name part 58, 神器): an "
             "entry condition kind 5 on 0x1b0000 = step 1's chosen list (no select in step 2; retail reads 0x1b0000 a step "
             "later, DZ-BT04/002). The Super's 808 read the put-into-soul RESULT list, which also holds the cost card (itself a "
             "Regalia), so it always drew; the chosen list never holds the cost card. Filter 913 keeps the soul card out of 27 "
             "(vgsim's 0x1e keeps a card that went to the soul).",
    "_close": "exact (checked by the tools, not seen in game)",
    "_hand": True}

# ---- G-BT14/065 Goddess of the Abyss, Ereshkigal #1 (by hand) ------------------------------------------------------------
ROWS[("g_bt14_*/cards/genesis/G-BT14_065_*.json", 1)] = {
    "from": "super:17584#1",
    "clear": ["steps[0].conditions[0]"],
    "set": {"keyword": 15, "steps": 3,
            "steps[0].selects[0].zone": "0x10004", "steps[0].effects[0].action": 17,
            "steps[1].conditions_count": 2,
            "steps[1].conditions[0].kind": 7, "steps[1].conditions[0].zone": "0x570000",
            "steps[1].conditions[0].count": 2, "steps[1].conditions[0].count_compare": "0x10005",
            "steps[1].conditions[1].kind": 7, "steps[1].conditions[1].zone": "0x570006",
            "steps[1].conditions[1].count": 1, "steps[1].conditions[1].count_compare": 5,
            "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1", "steps[1].effects[0].action": 5,
            "steps[1].effects[0].amount": 1,
            "steps[2].conditions_count": 2,
            "steps[2].conditions[0].kind": 7, "steps[2].conditions[0].zone": "0x570000",
            "steps[2].conditions[0].count": 1, "steps[2].conditions[0].count_compare": "0x10005",
            "steps[2].conditions[1].kind": 7, "steps[2].conditions[1].zone": "0x570006",
            "steps[2].conditions[1].count": 0, "steps[2].conditions[1].count_compare": 5,
            "steps[2].effects_count": 1, "steps[2].effects[0].target": "0x1", "steps[2].effects[0].action": 5,
            "steps[2].effects[0].amount": 1},
    "_note": "2026-12-07 F6 flow (by hand; Super 17584#1's frame): RC ACT 1/turn, GB1 = header keyword 15, cost SB3. Step 0: up to two "
             "of your {REST} units (0x10004 = units + zone low 4 {REST}; a standing unit cannot be 'stood') -> {STAND} (17). "
             "'If you stood this unit' = this ability's Stand results (zone high 0x57 = result type 0x13, written by the stand "
             "act per stood card) minus the ones other than this card (zone low 6): step 1 = 2 stood and 1 other, step 2 = 1 "
             "stood and 0 others (kind 7, compare 5 equal, AND-joined) -> one card to hand.",
    "_close": "INEXACT (shortcut): draws the TOP card (5) instead of putting the BOTTOM card into the hand: no retail target reaches "
              "the deck's bottom card and the deck list's top end is not verified in the exe (a one-action piece once it is). "
              "Checked by the tools, not seen in game",
    "_hand": True}

# ---- G-EB03/055 Saar Blauglanz #0 (by hand, gc1.c 1085) -------------------------------------------------------------------
ROWS[("g_eb03_*/cards/nova_grappler/G-EB03_055_*.json", 0)] = {
    "from": "super:17482#0",
    "clear": ["steps[0].conditions[0]", "steps[0].effects[0]"],
    "set": {"keyword": 15, "steps": 4,
            "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x30064", "steps[1].selects[0].number": "0x20001",
            "steps[1].selects[0].chooser": 256,
            "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 247,
            "steps[2].conditions_count": 1, "steps[2].conditions[0].kind": 1085, "steps[2].conditions[0].count": 0,
            "steps[2].conditions[0].count_compare": 5,
            "steps[2].selects_count": 1, "steps[2].selects[0].zone": "0x70003", "steps[2].selects[0].number": "0x20001",
            "steps[2].selects[0].chooser": 256,
            "steps[2].effects_count": 1, "steps[2].effects[0].target": "0x1b0000", "steps[2].effects[0].action": 6,
            "steps[3].conditions_count": 1, "steps[3].conditions[0].kind": 1085, "steps[3].conditions[0].count": 1,
            "steps[3].conditions[0].count_compare": 5,
            "steps[3].selects_count": 1, "steps[3].selects[0].zone": "0x70003", "steps[3].selects[0].number": "0x10001",
            "steps[3].selects[0].chooser": 256,
            "steps[3].effects_count": 1, "steps[3].effects[0].target": "0x1b0000", "steps[3].effects[0].action": 6},
    "_note": "2026-12-07 F6 flow (by hand): RC ACT, GB1 = keyword 15, cost CB1 + this unit into soul. In G a face-down card on your circle "
             "is a locked card and a face-down damage card a counter-blasted one. Step 1: up to two of your locked rear-guards "
             "(0x30064, retail lock zone low; chooser 256) -> unlock (247, retail D-SS04/017); step 2: none unlocked (gc1.c "
             "condition 1085 = this ability's Unlock results, type 0x1E, == 0) -> up to two face-down damage cards turn face up "
             "(0x70003 + 6 = Counter Charge); step 3: one unlocked (1085 == 1) -> up to one more. So never more than two in total.",
    "_close": "exact (the locked cards are offered before the damage cards; checked by the tools, not seen in game)",
    "_hand": True}

# ---- G-BT13/047 Galfilia #2 + G-EB03/024 Dogantitan #2 (ACT in the G zone -> AUTO at the beginning of your main phase) ---
for rel in ("g_bt13_*/cards/aqua_force/G-BT13_047_*.json", "g_eb03_*/cards/nova_grappler/G-EB03_024_*.json"):
    ROWS[(rel, 2)] = {
        "from": "BT01/073#0",
        "set": {"kind": 2, "keyword": 0, "flags": "0x10000", "circle_count": 1, "circle": 23, "triggers[0].event": 58,
                "steps": 3,
                "steps[0].costs_count": 1, "steps[0].costs[0].cost": "0x10002",
                "steps[0].effects_count": 1, "steps[0].effects[0].target": "0x230000", "steps[0].effects[0].action": 1957,
                "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x30064", "steps[1].selects[0].number": "0x10001",
                "steps[1].selects[0].chooser": 256,
                "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 247,
                "steps[2].conditions_count": 1, "steps[2].conditions[0].kind": 1085, "steps[2].conditions[0].count": 0,
                "steps[2].conditions[0].count_compare": 5,
                "steps[2].selects_count": 1, "steps[2].selects[0].zone": "0x70003", "steps[2].selects[0].number": "0x10001",
                "steps[2].selects[0].chooser": 256,
                "steps[2].effects_count": 1, "steps[2].effects[0].target": "0x1b0000", "steps[2].effects[0].action": 6},
        "_note": "2026-12-07 F6 flow (by hand): the exe offers no ACT from the G zone (notes/sets/g_era_engine_backlog.md E22: G guardians "
                 "needed their own button), so the ACT is a G zone AUTO: circle 23 (face up in the G zone), event 58 'at the "
                 "beginning of your main phase' (event_core_walk walks the G zone, as G-BT14/005 Heritage #2), optional (flags "
                 "0x10000), cost SB1, then gc1.c 1957 turns this card face down. Step 1: up to one of your locked rear-guards "
                 "(0x30064) -> unlock (247); step 2: none unlocked (gc1.c 1085 == 0) -> up to one face-down damage card face up "
                 "(0x70003 + 6).",
        "_close": "INEXACT (shortcut): offered once at the beginning of your main phase, not as an ACT any time in it; 'turn this card "
                  "face down' is paid as an effect (1957) after SB1. Checked by the tools, not seen in game",
        "_hand": True}

# ---- G-BT13/110 Twinhead Shark #0 (by hand) -------------------------------------------------------------------------------
_SWAP = {"selects_count": 1, "selects[0].zone": "0x30001", "selects[0].number": "0x20001", "selects[0].chooser": 256,
         "effects_count": 1, "effects[0].target": "0x1b0000", "effects[0].action": 138}
ROWS[("g_bt13_*/cards/aqua_force/G-BT13_110_*.json", 0)] = {
    "from": "super:17152#0",
    "clear": ["steps[0].conditions[0]"],
    "set": {"keyword": 15, "steps": 4,
            **{f"steps[{k}].{f}": v for k in (0, 1, 2) for f, v in _SWAP.items()},
            "steps[3].effects_count": 1, "steps[3].effects[0].target": "0x1", "steps[3].effects[0].action": 5,
            "steps[3].effects[0].amount": 1},
    "_note": "2026-12-07 F6 flow (by hand; Super 17152#0's frame): RC ACT, GB1 = keyword 15, cost retire this unit. Steps 0-2: choose up "
             "to two of your rear-guards (0x30001, chooser 256) and swap them (138, retail D-BT08/031; the exe's case 0x1402f56eb "
             "does nothing for 0 or an odd number of targets); step 3 draws 1. With this unit gone at most four rear-guards stay, "
             "and any order of four is at most three swaps.",
    "_close": "exact (the new order is asked as up to three swaps; checked by the tools, not seen in game)",
    "_hand": True}

# ---- G-CB07/050 Popping Melody, Layla #0 (by hand) ------------------------------------------------------------------------
ROWS[("g_cb07_*/cards/bermuda_triangle/G-CB07_050_*.json", 0)] = {
    "from": "super:17717#0",
    "clear": ["steps[0].conditions[0]"],
    "set": {"keyword": 16, "steps": 2,
            "steps[0].effects[0].target": "0x200000", "steps[0].effects[0].action": 37, "steps[0].effects[0].amount": 2,
            "steps[0].effects[0].duration": 2,
            "steps[1].conditions_count": 1, "steps[1].conditions[0].kind": 5, "steps[1].conditions[0].zone": "0x2c0001",
            "steps[1].conditions[0].filters": 1, "steps[1].conditions[0].filter": 8, "steps[1].conditions[0].filter_value": 16,
            "steps[1].conditions[0].count": 1,
            "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x200000", "steps[1].effects[0].action": 3,
            "steps[1].effects[0].amount": 1, "steps[1].effects[0].duration": 2},
    "_note": "2026-12-07 F6 flow (by hand; Super 17717#0's frame): RC AUTO on event 7 'this unit boosts' (retail D-SD06/007), optional, "
             "GB2 = keyword 16, cost CB1 + return this unit to hand (cost 26 on 0x210000, as G-CB07/034 #1). Step 0: the boosted "
             "unit (the battle's attacker, 0x200000) gets action 37 amount 2 until end of that battle (retail Eldobreath D-BT01/019's "
             "'double the power (increase to double it when activated)' status, generic status case 0x1402f60dc). Step 1: your "
             "attacking unit (0x2c0001, the query takes filters, retail DZ-BT05/121) has a GB2 row (filter 8 = keyword 16, as "
             "D-SS04/017) -> [Critical] +1 until end of that battle.",
    "_close": "INEXACT (shortcut): 'has GB2' = a row with header keyword 16; a G unit whose GB2 was imported as condition 1095 (keyword "
              "slot taken) does not count. Checked by the tools, not seen in game",
    "_hand": True}

# ---- G-BT11/018 Gehourakan #1 (by hand) ----------------------------------------------------------------------------------
ROWS[("g_bt11_*/cards/nubatama/G-BT11_018_*.json", 1)] = {
    "from": "super:16179#1",
    "set": {"keyword": 0,
            "steps[0].selects[0].zone": "0x30010", "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 22,
            "steps[0].selects[0].filter_value": 1, "steps[0].selects[0].filter2": 0, "steps[0].selects[0].filter2_value": 0,
            "steps[0].effects[0].action": 15,
            "steps[0].effects[1].target": "0x210000", "steps[0].effects[1].action": 2, "steps[0].effects[1].amount": 5000,
            "steps[0].effects[1].duration": 2},
    "_note": "2026-12-07 F6 flow (by hand; Super 16179#1's frame): AUTO on event 6 'this unit is placed on GC' (it is a G guardian), "
             "optional, cost CB1 + SB1. Choose one of your opponent's grade 1 rear-guards in the back row (0x30010 = RC + "
             "opponent's back row, filter 22 = grade 1) -> retire (15); this unit gets [Shield] +5000 until end of that battle "
             "(retail D-SD02/007). Row #3 is the Dominate marker (keyword 21). Exe: FightActMoveGuardian (176) moves a unit to "
             "its OWNER's GC (vgsim move_guardian; event 466 'your opponent's unit moves to GC'), so 290 + 176 would put the "
             "dominated unit on the attacker's own GC.",
    "_close": "INEXACT (shortcut): the chosen unit is retired at once instead of being dominated onto your GC until the battle ends "
              "(it still leaves the back row, so its boost ends); its shield is counted as a fixed +5000 on this unit (a grade 1's "
              "usual shield). Checked by the tools, not seen in game",
    "_hand": True}

# ---- G-BT13/066 Easgal Liberator #1 (gx_flow.c 1995) ---------------------------------------------------------------------
ROWS[("g_bt13_*/cards/gold_paladin/G-BT13_066_*.json", 1)] = {
    "from": "super:17108#1",
    "set": {"steps[0].conditions[0].filter_value": 193,
            "steps[0].effects[0].action": 1995, "steps[0].effects[0].amount2": 0},
    "_note": "2026-12-07 F6 flow: RC AUTO at the beginning of your ride phase (9), optional, if your vanguard has 'Liberator' (kind 5 on "
             "0x20001, part 193); cost: this unit to the bottom of your deck (cost 11). Effect: gx_flow.c 1995 = gc1.c 1972's "
             "status 623 (alternative Stride cost offer: hidden row #2 = CB1 with a Liberator card, part 193) on your player "
             "card (0x260001) UNTIL END OF TURN, built by the generic status case (1972 itself is CONT-only: eff_hook returns "
             "NULL for it). gc1.c P2 offers row #2 instead of the discard at the Stride (status +0 = this card, its row #2 or "
             "the fight's table row).",
    "_close": "INEXACT (shortcut): every Stride this turn may use it, not only the next one (one Stride per turn; gc1.c P2 latches "
              "the choice once paid). Checked by the tools, not seen in game",
    "_hand": True}

# ---- G-FC04/018 Beyond Order Dragon #1 (gx_flow.c 1994) ------------------------------------------------------------------
ROWS[("g_fc04_*/cards/gear_chronicle/G-FC04_018_*.json", 1)] = {
    "from": "super:15988#1",
    "clear": ["steps[0].conditions[0]"],
    "set": {"keyword": 29, "active_value": 8,
            "steps[0].effects[0].action": 1994, "steps[0].effects[0].amount2": 0},
    "_note": "2026-12-07 F6 flow (Super 15988#1's frame): VC ACT 1/turn, GB8 = header keyword 29 + active value 8 (import_super's GB "
             "mapping), cost CB1 + SB1 + bind the top eight of your deck face up (cost 9 x8 on 0x190001). gx_flow.c 1994: this "
             "turn, when the battle phase ends (FightBattlePhase vtable slot 36, 0x1400cd090, writes phase 6), the next phase is "
             "the main phase (4) once, so a main phase and a battle phase follow, then the end phase. 88 grants hidden row #2 "
             "(Super 15988#2: VC AUTO 'beginning of your main phase' (58): {STAND} this unit (17), drive -1 (23) until end of "
             "turn) until end of turn; 58 fires again in the new main phase (FightMainPhase state, fire 0x1400dc377).",
    "_close": "INEXACT (shortcut): the second battle phase does not fire 'at the beginning of your battle phase' (38) when the first "
              "one had a battle (the exe fires it only for battle number 1, 0x1400d4cc6). Checked by the tools, not seen in game",
    "_hand": True}

# ---- G-CB07/009 + S08 Delight Genius, Ange #1 (gx_flow.c 1996 / event 1988) ---------------------------------------------
for code in ("009", "S08"):
    ROWS[(f"g_cb07_*/cards/bermuda_triangle/G-CB07_{code}_*.json", 1)] = {
        "from": "super:17672#1",
        "clear": ["steps[0].conditions[0]"],
        "set": {"kind": 2, "keyword": 16, "flags": "0x10000", "triggers[0].event": 1988, "steps": 2,
                "steps[0].effects[0].target": "0x210000", "steps[0].effects[0].action": 1996,
                "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x3f0000", "steps[1].selects[0].number": "0x50002",
                "steps[1].selects[0].chooser": 256,
                "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 4},
        "_note": "2026-12-07 F6 flow: the CONT is played as a VC AUTO (GB2 = keyword 16, optional) on gx_flow.c event 1988 'your cards were "
                 "discarded from hand for your Stride cost' (discard_hook: a cost discard while the resolving row is a Stride row, "
                 "kind 8). Step 0: gx_flow.c 1996 remembers those cards (dispatched as 174 with them as targets, the ones still in "
                 "your drop zone); step 1: up to five of them (zone 0x3F = remembered, select mode 2 = choose a circle and call, "
                 "retail D-SS09/001 #0) are called to RC.",
        "_close": "INEXACT (shortcut): the cards are discarded first and called from the drop zone after the Stride (discard and "
                  "drop events happen; 'placed from the drop' instead of 'from hand'). Checked by the tools, not seen in game",
        "_hand": True}


def card(rel):
    f = glob.glob(str(SETS / rel))
    assert len(f) == 1, (rel, f)
    return Path(f[0]), json.loads(Path(f[0]).read_text(encoding="utf8"))


def main(check=False):
    bad = 0
    for (rel, idx), row in ROWS.items():
        f, d = card(rel)
        old = d["abilities"][idx]
        new = {**row, "text": old["text"], "text_jp": old.get("text_jp", "")}
        if old == new:
            print("same", f.name, idx)
            continue
        if check:
            print("DIFFERS", f.name, idx)
            bad += 1
            continue
        assert old.get("from") in ("D-BT05/039#1", row["from"]), (f.name, idx, old.get("from"))
        d["abilities"][idx] = new
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        print("ok", f.name, idx)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main("--check" in sys.argv) else 0)
