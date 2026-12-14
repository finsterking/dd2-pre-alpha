"""F1 grants (parked round 2026-12-07/08): put back the 10 GC-grant rows that stage_gc_grant.py (and the Gundreed cost-only fix)
cut down, now that the exe trace (report_grants.md) found nothing that removes an AUTO's grant when its giver leaves the GC.
No engine piece: every row uses retail / existing numbers (gc1.c 1077 for Gundreed). Idempotent; run once, then sync_hand.py.

    C:/Python314/python.exe -X utf8 stage_grants.py [--dry]
"""
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]
DRY = "--dry" in sys.argv
WHY = ("2026-12-08 F1 grants (notes/handoffs/g_parked_20261207/report_grants.md): the 88 grant is a kind-47 status on the "
       "receiver (+0x48 source key, +0x58 granted handle); no exe path sweeps it when an AUTO's giver leaves the GC (the only "
       "giver-keyed sweep is the CONT update 0x1403283ee / 0x14032843e for CONT sources); retail DZ-BT09/067 / D-BT11/065 give "
       "other units from the GC / an order; replay 165938 #166 (Kundalini) was its own step-1 'you may' select replacing list 0")
STAGE_KEYS = ("action", "target", "amount", "duration", "cond_kind", "cond_count")
ZERO_COND = {"zone": 0, "filters": 0, "filter": 0, "filter_value": 0, "count": 0, "count_compare": 0}


def card(code):
    for f in (MS / "sets").glob(f"g_*/cards/*/{code.replace('/', '_')}_*.json"):
        d = json.loads(f.read_text(encoding="utf8"))
        if d.get("code") == code:
            return f, d
    raise SystemExit(f"no card {code}")


def save(f, d):
    if DRY:
        print("dry", f.name)
        return
    f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("ok", f.name)


def whole(code, idx, row, note, close):
    """replace a text row with a real row (keeps text / text_jp)"""
    f, d = card(code)
    old = d["abilities"][idx]
    d["abilities"][idx] = {**row, "_note": note + " | " + WHY, "_close": close, "text": old.get("text", ""),
                           "text_jp": old.get("text_jp", ""), "_hand": True}
    return f, d


def unempty(code, idx, path, extra=None, close="exact"):
    """drop the stage_gc_grant zeros of one effect entry (the Super / hand values come back), plus `extra`"""
    f, d = card(code)
    ab = d["abilities"][idx]
    s = ab.setdefault("set", {})
    for k in STAGE_KEYS:
        s.pop(f"{path}.{k}", None)
    s.update(extra or {})
    ab["_note"] = ab.get("_note", "").split(" | 2026-12-07 night gc-grant review")[0] + f" | {path} = the grant again: {WHY}"
    ab["_close"] = close
    save(f, d)


# ---- whole-effect rows (were text rows) -------------------------------------------------------------------------------
# Gundreed: the import's row (costs filter 919, GB1 keyword 15, Super cond 699 off) + its grant back; the given row's Super event
# 499 (not an exe / engine event) -> 417 "end of the battle this unit was attacked" + gc1.c 1077 "the attack did not hit"
f, d = whole("G-FC04/036", 1, {"from": "super:16120#1", "set": {
    "steps[0].costs[0].filter": 919, "steps[0].costs[0].filter_value": 0, "keyword": 15, "steps[0].conditions[0].kind": 0,
    "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0, "steps[0].effects[0].amount": 3}},
    "Super row 16120#1: GB1, placed on GC, [turn a face down G guardian face up]: your vanguard gets hidden #3 until end of turn "
    "(88, duration 1)", "exact (gc1.c 1077, G test engine)")
hid = [i for i, a in enumerate(d["abilities"]) if a.get("from") == "super:16120#2"]
given = {"from": "super:16120#2", "set": {"triggers[0].event": 417, "triggers[0].grade": 0, "triggers[0].filters": 0,
                                          "triggers[0].filter": 0, "triggers[0].filter_value": 0, "steps[0].conditions_count": 1,
                                          "steps[0].conditions[0].kind": 1077,
                                          **{f"steps[0].conditions[0].{k}": v for k, v in ZERO_COND.items()}},
         "_note": "given by #1 (VC): event 417 'end of the battle this unit was attacked' + gc1.c 1077 (this battle's attack did "
                  "not hit) -> CC1 (select a face down damage, action 128); the Super's event 499 is no exe event",
         "_close": "exact (gc1.c 1077, G test engine)", "text": "", "text_jp": "", "_hidden": True, "_hand": True}
if hid:
    d["abilities"][hid[0]] = given
else:
    d["abilities"].append(given)
assert len(d["abilities"]) == 4 and d["abilities"][3]["from"] == "super:16120#2", "Gundreed's given row must be #3"
save(f, d)

# Headstrong-battle: 'Extreme Battler, Gachibatall' is this card's JP name (audit_verdicts: filter 1 own id) -> our id 22334
save(*whole("G-BT06/014", 2, {"from": "super:26162#2", "set": {"steps[0].conditions[0].filter_value": 22334}},
            "Super row 26162#2: GB1, placed on GC, this card's name in your drop zone -> up to one rear-guard gets hidden #3 "
            "(guard step of a later battle: CB1, move to GC REST, shield +10000) until end of turn", "exact"))

# Tamanoi: CONT on GC, 88 to your other grade <= 3 guardians (0x5f0006 + filter 19) of hidden #3 (event 47 -> deck bottom)
save(*whole("G-BT10/036", 2, {"from": "super:15698#2"},
            "Super row 15698#2: CONT (GC): your other grade 3 or less guardians get hidden #3 (retired from GC -> this card to "
            "the deck bottom). A CONT's statuses are swept by the CONT update once Tamanoi leaves the GC, but event 47 is fired "
            "and its AUTOs collected inside FightActRetreat (0x140339024) before that act, as for retail self grants",
            "INEXACT: 'you may' is not offered (the given row always puts the card on the bottom of the deck)"))

save(*whole("G-FC04/047", 1, {"from": "super:16131#1", "set": {
    "steps[0].costs[1].filter": 919, "steps[0].costs[1].filter_value": 0, "keyword": 15, "steps[0].conditions[0].kind": 0,
    "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0}},
    "Super row 16131#1: GB1, placed on GC, [CB1 + turn a face down G guardian face up]: any number of your grade 3 or less "
    "guardians get hidden #2 (retired from GC -> draw) until end of that battle", "exact"))

# Kundalini: the Super put "you may" as step 1's select and targeted the RG from step 0 (0x1b0000 = the CURRENT step's select 0
# in the exe: retail DZ-BT01/007 #1, DZ-BT01/128 #0) -> nothing got the row (165938 #166). Now "you may" = choose up to one RG
# in step 0; step 1 has no select, so list 0 is still step 0's.
save(*whole("G-FC03/047", 1, {"from": "super:31141#1", "set": {
    "steps[0].selects[0].chooser": 256, "steps[1].selects_count": 0,
    "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].target_filters": 0, "steps[1].effects[0].target_filter": 0,
    "steps[1].effects[0].target_filter_value": 0, "steps[1].effects[0].cond_kind": 0, "steps[1].effects[1].cond_kind": 0}},
    "Super row 31141#1 reshaped: placed on GC, choose UP TO one of your rear-guards (= 'you may'); if one was chosen (kind 5 on "
    "0x1b0000) it gets hidden #2 (end of each turn: retire it, CC1) until end of turn and this unit shield +5000 until end of "
    "that battle", "exact"))

# ---- rows whose grant entry stage_gc_grant emptied -----------------------------------------------------------------------
unempty("G-BT03/077", 0, "steps[0].effects[1]")
for c in ("G-BT06/018", "G-BT06/S10"):            # the 88 as hand_encodings.py / g_grants.py give it (card JSON wins on build)
    unempty(c, 2, "steps[2].effects[0]", {"steps[2].effects[0].action": 88, "steps[2].effects[0].target": "0x6b0000",
                                           "steps[2].effects[0].amount": 3, "steps[2].effects[0].duration": 1},
            close="exact (place 38)")
unempty("G-BT10/014", 1, "steps[0].effects[1]")
unempty("G-FC03/034", 1, "steps[1].effects[1]", {"steps[1].effects[1].target": "0x1f0000", "steps[1].effects[1].action": 88,
                                                 "steps[1].effects[1].amount": 2, "steps[1].effects[1].duration": 2})
print("sync next: C:/Python314/python.exe -X utf8 sync_hand.py G-FC04/036#1 G-FC04/036 G-BT06/014#2 G-BT10/036#2 "
      "G-FC04/047#1 G-FC03/047#1 G-BT03/077#0 G-BT06/018#2 G-BT06/S10#2 G-BT10/014#1 G-FC03/034#1")
