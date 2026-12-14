"""Draft encodings for G-BT13 from the DD2 Super mod's ability rows (2026-11-13; the user has the OK to use its data).

Per card: each printed AUTO / CONT / ACT paragraph gets the Super row of the same kind, in order. Left out of the match:
their Stride machinery (condition 748, actions 848 / 950 / 951: their own numbers; we Stride from the kind-8 row) and their
kind 0 / 8 rows. Every number in the row is checked:
  - name parts (filter types 2 / 15) -> ours by the Japanese string (the game matches on it); none -> flagged
  - card ids (filter types 1 / 3 / 9) -> ours by card code; none -> flagged
  - event / condition / cost / action numbers our own cards never use -> flagged (our engine may not have them)
  - any other value equal to a Super G-era card id -> flagged (a card id hiding in an amount)
Clean rows go to super_hand.json ({code: {paragraph: encoding}}, hand_encodings.py merges it under its own entries) and their
raw bytes to super_rows.json (the build tool's "super:<their id>#<index>" source). The report lists every flagged paragraph:
those stay for hand encoding.

cd "Modding Stuff/tools" && python -E -X utf8 ../sets/g_bt13_ultimate_stride/_data/import_super.py
"""
import json
import pickle
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
from vgsim.super_check import clash_values, values  # noqa: E402

SET = "G-BT13/"
AUTO_CONDS = {733, 393, 717, 699, 802, 803, 804, 813, 376, 805, 809, 382}   # 382 "during your turn" -> 1011 (2026-11-19)   # 803 Unite / 804 Darkness -> condition 1000; 813 Dark Device (2026-11-17)
POOL_ALIAS = {}   # {our code: their code} for a card the Super pool lacks: the same text under a later printing
# their event 499 + filter 9 0x780002FA = a catalogue of their own events, the trigger's grade field names which one
# (notes/sets/g_era_engine_backlog.md E14 has the table); the ones with an exe event:
EV2FA = {13: 443, 6: 911, 11: 159,   # 11 your other unit placed in this unit's column = Harmony (G-CB01 Super rows use 159 itself; G-CB03, 2026-11-19); 13 your other unit placed on RC from soul, 6 an opponent's rear-guard put into the deck
         7: 0x103013E, 17: 0x1030396, 18: 919, 20: 914, 21: 913, 23: 0x1030391, 31: 915}   # 2026-11-17: 7 end of your OTHER rear-guard's battle (318 + 0x103), 17 another
         # rear-guard locked (gc1.c 918 + 0x103), 18 your opponent's main phase begins (gc1.c 919), 20 Afterimage: a card into your
         # opponent's hand from their bind zone (gc1.c 914), 21 your rear-guard put into your deck (gbt01.c 913), 23 the same for
         # your OTHER rear-guard (913 + 0x103), 31 this unit becomes engorged (gc1.c 915, fired by action 919) (notes/sets/g_keywords_basics.md)
EV2FA.update({41: 944, 42: 945})   # G-GAPS M3 (2026-11-29): your card / this card is put into the drop zone from your damage zone (gc1.c)
EV2FC = {2: 948, 3: 949, 9: 1961, 12: 1955, 21: 1962}   # G-GAPS M3: 9 this unit {REST}s by your card's effect, 12 this card is put into the G zone from VC, 21 chosen by the opponent's effect   # their 0x780002FC sub-events: 2 this unit becomes charging, 3 your other RG becomes charging (gc1.c, 2026-11-19)
GB_KEYWORD = {1: 15, 2: 16, 3: 31}   # their cond 699 count N = Generation Break N -> our header keyword (exe gate 0x140169670)
EXE_KEYWORDS = set(range(1, 42))
KEEP_KEYWORDS = {56}   # Rescue: c2-engine reads "by a Rescue row" from header keyword 56 (2026-11-19): GB -> G zone count instead      # header keywords our exe gives a meaning or a label; their 60 Time Leap / 61 Oracle are not
EV499 = {0x780002D4: 1963, 0x78000200: 476, 0x78000311: 911, 0x780002C9: 483, 0x780002CA: 908, 0x78000210: 912, 0x78000316: 913, 0x780002C8: 909, 0x78000319: 159, 0x78000308: 907}   # 907: your card from soul to drop (otherev.c)   # 159 ~ 'this unit becomes in harmony' (Harmony keyword row's own event, G-CB01)   # 909: opponent's VG deleted (delete.c)   # their event 499 + filter 9 V -> our event
TEXT_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
# STATES (2026-11-17, notes/sets/g_keywords_basics.md): their action 916 = "the target becomes state N until end of turn"
# (1 engorged, 2 charging), cond 806 = "this unit has state N". Ours: a hidden marker row granted with action 88 (the game drops
# it at end of turn and when the card moves), checked with condition 7 + filter 8 (has a row with keyword 200 + N). Charging's
# marker IS the rule "at the end of its battle, put this unit on the bottom of your deck" (D-LBT03/001#1 without its draw:
# this unit attacked / boosted / was attacked), so any unit made charging leaves at the end of its battle.
STATE_ROWS = {1: {"from": "D-BT05/039#1", "set": {"keyword": 201, "kind": 0}, "_note": "engorged (state 1) marker row: keyword 201"},
              2: {"from": "D-LBT03/001#1", "clear": ["steps[0].effects[0]"],
                  "set": {"keyword": 202, "triggers[0].join": 3, "triggers[0].event": 299, "triggers[1].join": 2,
                          "triggers[1].event": 21, "triggers[2].join": 2, "triggers[2].event": 417},
                  "_note": "charging (state 2) marker row: keyword 202, end of its battle -> deck bottom (D-LBT03/001#1)"},
              3: {"from": "D-BT05/039#1", "set": {"keyword": 203, "kind": 0}, "_note": "successful (Success, G-TCB02) marker row: keyword 203"}}
# 2026-11-26 (c3-builder-b's BT10 probe, g-engine): the 1 / 3 markers were kind 1 = an always-on CONT, so "engorged" / "successful"
# was always true; granted-only marker rows are kind 0 (as charging's D-LBT03/001#1). Dominate (Nubatama, C3) needs no map: the
# Super's Dominate rows already use the exe's own keyword 21 + actions 290 (FightActDominate) / 291 (attack request), retail
# D-SS09/001 #1 (notes/sets/g_keywords_basics.md "C3 keyword sweep"); only their target_filter 9 0x29000001 ("the card chosen in
# step 1", G-BT11/008 / S06) and their 905 count helper get flagged as usual.
RESULT_808 = {15: 59, 4: 45, 41: 28}
# G-GAPS M2 (2026-11-29): their 808 in COUNTED shapes (count N, compare >= / <= / < / == kept) on YOUR results (zone 1), no
# filter -> the kinds that count one result type: ours 1090 Call / 1080 PutDrop (gc1.c), the exe's 235 PutSoul / 61 ReturnDeck /
# 133 Bind (sub_1402df4e0). The opponent's results (zone 14), filtered ones and other subjects stay flagged (piece R).
COUNT_808 = {4: 1090, 20: 1080, 22: 235, 41: 61, 105: 61, 49: 133}
# G-GAPS M1: their cond 369 count N = a turn / phase test: 4 "during your turn" -> 1011, 0 "during your opponent's turn" -> the
# author's 1340; 5 (your ride phase) and the rest stay flagged
TURN_369 = {4: 1011, 0: 1340}
# their numbers that are ALSO ours with another meaning: never passed as known (decode_B traps)
THEIR_CLASH_CONDS = {1001: "a card was put into your soul this turn by an effect", 1013: "this unit is on VC / RC",
                     1061: "by the effect of your card with <part> in its original name"}
# G-GAPS M5: their 905 amount2 -7 "choose in total from several zones", replace_value = a zone bit mask -> the exe's combined
# zone high for the select itself (exe_zone_high.json): 10 hand + drop, 40 RC + drop, 34 RC + hand
ZONES_905 = {10: 0x33, 40: 0x5E, 34: 0x7D}   # their 808 "this ability's <action> results >= 1" -> ours: retired / called / put into deck
G_GUARD_RETURN = {"from": "BT01/073#0", "set": {"circle_count": 1, "circle": 9, "steps[0].effects[0].action": 207},
                  "_note": "G guardian return (BT01/073#0 on circle 9, action 207 = to the G zone face up; vgsim gguard_test)"}
STRIDE_GRADE_ROW = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3): grade +2 while paying for Stride (their action 833)", "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
AUTO_KNOWN = {("cond", 382), ("cond", 733), ("cond", 393), ("cond", 717), ("cond", 699), ("cond", 802), ("event", 499), ("action", 816), ("action", 993), ("cond", 732), ("action", 832), ("cond", 803), ("cond", 804), ("cond", 813), ("cond", 376), ("cond", 805), ("cond", 809), ("action", 905), ("action", 903), ("action", 912), ("action", 941),
              ("action", 916), ("cond", 806), ("cond", 808), ("action", 929), ("cond", 812), ("action", 833),
              ("cond", 369), ("cond", 890), ("cond", 892), ("cond", 1344)}   # G-GAPS maps (each flags the shapes it does not know)   # 833: map_833   # 929 / 812: Success   # 732 / 832: G guardians (G_GUARD below); 916 / 806 / 808: STATES
THEIR_STRIDE = {("cond", 748), ("action", 848), ("action", 950), ("action", 951)}
KIND = {"{AUTO}": 2, "{CONT}": 1, "{ACT}": 3}
ID_FILTERS, PART_FILTERS = {1, 3, 9}, {2, 15}


COND_802_HINT = {10: "placed by your card's effect (events 223 / 220)", 11: "by time leap (filter 915)", 13: "successful",
                 14: "successful"}   # c3-builder-a 2026-11-26: their 802 is a family keyed by count; only 5 is our 1074


def map_802(count):
    """their condition 802 sub-condition `count` -> (our condition, None) or (None, why it is flagged). Only count 5 ("from RC",
    G-BT05 with event 128) is gc1.c 1074; the other ~20 counts mean other things (g-engine 2026-11-26)."""
    if count == 5:
        return 1074, None
    return None, f"cond 802 sub-condition {count}: no mapping" + (f" ({COND_802_HINT[count]})" if count in COND_802_HINT else "")


CHOSEN_KEEP = {1, 2, 3, 17, 65, 88}   # actions that leave the chosen card where it is (power, critical, stand, schedule, grant)


def chosen_step_filter(f, key, val):
    """their filter 9 0x290000NN ("a card chosen in step N") / 0x298000NN (NOT chosen) at flat key -> our filter 913 value
    (0x100 = IS, 0 = NOT, both list 0) or None (flag). Our game keeps per-select lists that the next select overwrites and
    purges of moved cards (chosen_lists_purge_moved), so the map is only taken where list 0 still holds step N's pick:
    step N has exactly one select; no select between it and the use; a select use only if nothing chosen moved since."""
    hi, n = (val >> 8) & 0xFFFF, val & 0xFF
    m = re.match(r"steps\[(\d+)\]\.(conditions|selects|effects)\[(\d+)\]\.", key)
    if val >> 24 != 0x29 or hi not in (0, 0x8000) or not m:
        return None
    cur, part, i = int(m.group(1)), m.group(2), int(m.group(3))
    nsel = lambda k: f.get(f"steps[{k}].selects_count", 0)
    if n >= f.get("steps", 0) or nsel(n) != 1 or n > cur or (n == cur and part != "effects"):
        return None
    if any(nsel(k) for k in range(n + 1, cur)) or (cur > n and nsel(cur) and (part == "effects" or (part == "selects" and i > 0))):
        return None                                  # a later select overwrote list 0
    if part == "selects" and any(f.get(f"steps[{k}].effects[{j}].target") in (0x1B0000, 0x1C0000)
                                 and f.get(f"steps[{k}].effects[{j}].action") not in CHOSEN_KEEP
                                 for k in range(n, cur) for j in range(f.get(f"steps[{k}].effects_count", 0))):
        return None                                  # the select's purge drops a chosen card that moved
    return 0x100 if hi == 0 else 0


def map_833(f, key, grade):
    """their action 833 ("this card gets grade +N while paying the cost for Stride"; amount2 1 = "as grade N") at key -> (retail
    action 206 amount = the ABSOLUTE grade it counts as, None) or (None, why it is flagged). g-engine 2026-11-26: every 833 was
    the grade-1 +2 row, dropping conditions and other amounts (CHB01/027 +1, CB06/027 'as grade 3' ...)."""
    b = key[:-len("action")]
    if not f.get("kind"):                            # the decoder leaves kind 0 (a granted row) out
        return None, "granted 'grade while paying the Stride cost': retail 206 counts as an absolute grade, which can't follow each card it is given to (engine piece)"
    if f.get(b + "replace"):
        return None, "833 limited to some G units (their replace filter): retail 206 has no such limit, by hand"
    n = f.get(b + "amount", 0)
    return (n if f.get(b + "amount2") else grade + n), None


def stride_grade_plain(f, grade):
    """the one shape STRIDE_GRADE_ROW (retail 'as a grade 3') is exact for: a printed CONT, no condition, grade 1 +2"""
    effs = [k for k, v in f.items() if k.endswith(".action") and v == 833]
    return (grade == 1 and f.get("kind") == 1 and len(effs) == 1 and not f.get("steps[0].conditions_count")
            and map_833(f, effs[0], grade) == (3, None) and not f.get(effs[0][:-len("action")] + "amount2"))


def map_905_gzone(f, key, id_map=None, part_map=None):
    """their 905 'store a count' on target 0x470002 (face-up G zone) at flat key: the count of step `amount`'s select. ->
    ({set fields}, [entries to clear], None) or (None, None, why). Data step (g-engine 2026-11-26): no filter, no x2
    (replace_value) / +N (while_value) -> our number 954 (gc1.c: G zone query, face-up flag = 'the number of face up cards in
    your G zone'; hand-proven in G-BT08 x2, G-CB03, G-CHB02) as that select's count word; the 905 is dropped (it must be at the
    tail of its step's effects, so the clear keeps the count right)."""
    b = key[:-len(".action")]
    zone = f.get(b + ".target", 0)
    if not zone >> 16 or f.get(b + ".amount", 0) >> 16:
        return None, None, "not a zone count shape"
    if f.get(b + ".amount2", 0) not in (0, 1):         # c3-builder-b 2026-11-27 G-BT10/049: amount2 -9 = "the lowest grade among
        # them" for that select, not a count (-5 / -6 / -8 / -13 likewise: 12 C3 uses) -> flagged
        return None, None, f"905 on zone {zone:#x} with amount2 {f.get(b + '.amount2')}: a select mode, not a count, by hand"
    s_, place, why = _905_slot(f, b)
    if why:
        return None, None, why
    num = f"steps[{s_}].selects[0].number"
    x2, plus = f.get(b + ".replace_value", 0), f.get(b + ".while_value", 0)
    if x2 or plus:                                     # gc1.c GC1_GZ_COUNTS (2026-11-27): 963 = two for each face-up G zone card,
        n_ = {(2, 0): 963, (0, 1): 964}.get((x2, plus))   # 964 = that number + 1; G zone, no filter only
        if n_ is None or zone != 0x470002 or f.get(b + ".target_filters"):
            return None, None, f"905 G zone count x{x2} +{plus} (or filtered / another zone): no number, by hand"
        return {num: (n_ << 16) | (f.get(num, 0) & 0xFFFF)}, [b], None
    if not f.get(b + ".target_filters") and zone == 0x470002:
        return {num: (954 << 16) | (f.get(num, 0) & 0xFFFF)}, [b], None
    sets_c, why_c = _count_condition(f, b, s_, zone, id_map, part_map)
    if why_c:
        return None, None, why_c
    sets_c[num] = ((958 + s_) << 16) | (f.get(num, 0) & 0xFFFF)
    return sets_c, [b], None


def _count_condition(f, b, s_, zone, id_map, part_map):
    """(a) a count of the cards in `zone` passing the entry's one filter = number 958+step on an always-true condition 0 of that
    step (kind 7, the zone + the filter, count 0, compare >=); only where the step has no condition yet -> ({sets}, None)"""
    n_f = f.get(b + ".target_filters", 0)
    if n_f > 1 or f.get(f"steps[{s_}].conditions_count", 0):
        return None, "count with two filters, or the step already has a condition, by hand"
    c_ = f"steps[{s_}].conditions[0]"
    out = {f"steps[{s_}].conditions_count": 1, c_ + ".kind": 7, c_ + ".zone": zone, c_ + ".filters": n_f, c_ + ".count": 0,
           c_ + ".count_compare": 1}
    if n_f:
        t_, v_ = f.get(b + ".target_filter", 0) & 0xFFFF, f.get(b + ".target_filter_value", 0)
        if t_ == 9 and v_ >> 24 == 0x27 and 0 < v_ & 0xFFFFFF < 0x100:
            t_, v_ = 8, v_ & 0xFF                      # "has the <keyword> ability" = our filter 8 (as remap)
        elif t_ == 1 and id_map is not None and id_map(v_):
            v_ = id_map(v_)                            # a named card: our card id
        elif t_ == 2 and part_map is not None and part_map(v_):
            v_ = part_map(v_)                          # "<part> in its card name": our name part
        else:
            return None, f"count with filter {t_} {v_:#x}: no mapping, by hand"
        out.update({c_ + ".filter": t_, c_ + ".filter_value": v_})
    return out, None


def map_938_count(f, key, id_map=None, part_map=None):
    """their 938 'store the number of cards in a zone' (amount = slot S, target = the zone + one filter) read by step S's effect
    target_number S (G-CB05/015: look at the same number of top cards as your harmony units) -> target_number 958+S on an
    always-true condition 0 of step S; the 938 is dropped. Any other 938 shape -> flagged (our own 938 is Buddyfight's damage
    cut, so a Super 938 must never pass as known). ({sets}, [clear], None) or (None, None, why)."""
    b = key[:-len(".action")]
    zone, s_ = f.get(b + ".target", 0), f.get(b + ".amount", 0)
    if not zone >> 16 or not 0 < s_ < f.get("steps", 0) or f.get(b + ".amount2"):
        return None, None, "their 938 (a count store) in another shape: by hand"
    m = re.match(r"steps\[(\d+)\]\.effects\[(\d+)\]$", b)
    k, j = int(m.group(1)), int(m.group(2))
    if any(f.get(f"steps[{k}].effects[{x}].action") != 938 for x in range(j + 1, f.get(f"steps[{k}].effects_count", 0))):
        return None, None, "their 938 is not at the tail of its step's effects: by hand"
    readers = [x for x in range(f.get(f"steps[{s_}].effects_count", 0)) if f.get(f"steps[{s_}].effects[{x}].target_number") == s_]
    if not readers:
        return None, None, f"their 938 slot {s_}: no effect of step {s_} reads it, by hand"
    sets_c, why_c = _count_condition(f, b, s_, zone, id_map, part_map)
    if why_c:
        return None, None, why_c
    for x in readers:
        sets_c[f"steps[{s_}].effects[{x}].target_number"] = 958 + s_
    return sets_c, [b], None


def map_912_called(f, b):
    """their 912 (AUTO / ACT) 'stat x amount2 per result of action 4' (amount = stat | (4 << 8), cond_zone 1, cond_grade 4,
    cond_kind 0x10007; G-BT11/003 "+2000 for each unit called") -> gc1.c 918 counting zone 0x1F0000 (the units this ability
    called) = {sets}, or None for another shape (piece 2, 2026-11-26)"""
    amt = f.get(b + ".amount", 0)
    if not (amt & 0xFF in (1, 2, 3) and amt >> 8 == 4 and f.get(b + ".cond_zone") == 1 and f.get(b + ".cond_kind", 0) == 0x10007
            and not f.get(b + ".cond_filters")):
        return None
    if f.get(b + ".cond_grade") == 4:                  # per unit this ability called
        return {b + ".action": 918, b + ".amount": amt & 0xFF, b + ".cond_zone": 0x1F0000, b + ".cond_grade": 0, b + ".cond_kind": 0}
    if f.get(b + ".cond_grade") == 20:                 # per card this ability put into the drop (G-CHB03/017) = number 956 (store
        # type 4 PutDrop); only when no action 20 of the row hits a circle (there it is a retire, result type 8)
        hits_circle = any(v == 20 and (f.get(k[:-len("action")] + "target", 0) >> 16) in (1, 2, 3, 0x1B, 0x1C)
                          for k, v in f.items() if k.endswith(".action"))
        if not hits_circle:
            return {b + ".action": 918, b + ".amount": amt & 0xFF, b + ".cond_zone": 0, b + ".cond_grade": 0, b + ".cond_kind": 0,
                    b + ".cond_count": 956}
    return None


def vc_or_soul_zones(f):
    """their "if you have <X> on your {VC} or in your soul": condition i = kind 5 on 0x20001 (vanguard only) with the OR flag
    (count_compare high half 2) + condition i+1 = kind 5 on 0x80001 (soul), the same filter -> condition i's zone key, to set to
    0x360006 (the VC circle incl. a heart under a G unit; c3-builder-a probe G-BT12/050, 2026-11-27). [keys]"""
    out = []
    for k in range(5):
        for i in range(2):
            c0, c1 = f"steps[{k}].conditions[{i}]", f"steps[{k}].conditions[{i + 1}]"
            if (f.get(c0 + ".kind") == 5 and f.get(c0 + ".zone") == 0x20001 and (f.get(c0 + ".count_compare", 0) >> 16) == 2
                    and f.get(c1 + ".kind") == 5 and f.get(c1 + ".zone") == 0x80001
                    and (f.get(c0 + ".filter"), f.get(c0 + ".filter_value")) == (f.get(c1 + ".filter"), f.get(c1 + ".filter_value"))):
                out.append(c0 + ".zone")
    return out


def stride_effect_keys(f):
    """their action 950 "Stride the chosen card" (target 0x1B0000, its step's one select on the face-down G zone 0x470003) ->
    the effect keys to turn into gunits.c action 1968 (GU_STRIDE_EFFECT, 2026-11-27: G-CHB02/019, S11, 061, G-CB05/007, S07).
    Our own action 1950 is gc1.c's power per retire: a Super 950 is never kept as is. [keys]"""
    out = []
    for k, v in f.items():
        m = re.match(r"steps\[(\d+)\]\.effects\[\d+\]\.action$", k)
        if v == 950 and m and f.get(k[:-len("action")] + "target") == 0x1B0000:
            st = m.group(1)
            if f.get(f"steps[{st}].selects_count") == 1 and f.get(f"steps[{st}].selects[0].zone", 0) >> 16 == 0x47:
                out.append(k)
    return out


def stride_effect_only(f):
    """True when every Super 950 of the row is the Stride-by-an-effect shape (and the row has no other of their Stride numbers)"""
    n950 = sum(1 for k, v in f.items() if k.endswith(".action") and v == 950)
    other = any(k.endswith(".action") and v in (848, 951) or (k.endswith(".kind") and ".conditions[" in k and v == 748)
                for k, v in f.items())
    return n950 > 0 and not other and len(stride_effect_keys(f)) == n950


# G guardian package (g-engine-2 2026-11-27, gc1.c): their 0x780002D4 = "discarded from hand for the cost of calling <named G
# guardian> from the G zone" (FC04/049-072 #1) -> our event 1963; their row does not name the G guardian, the text does: trigger
# filter 1 (card id, applied to the source = the G guardian) is set from it. Their filter 9 0x1E000002 = "a G guardian" -> 919.
GG_COST_EVENT = 1963
GG_NAMED = re.compile(r'for the cost of calling "([^"]+)" from the G zone')


def gguard_named(sets, bad, text, *by_name):
    """sets of a row mapped to event 1963 + trigger filter 1 = the named G guardian's id (first name map that knows it)"""
    m = GG_NAMED.search(text or "")
    cid = next((d[m.group(1)] for d in by_name if m and m.group(1) in d), None)
    if cid is None:
        return sets, bad + [f"event 1963: named G guardian {m.group(1) if m else '(no name in the text)'} not found"]
    return {**sets, "triggers[0].filters": 1, "triggers[0].filter": 1, "triggers[0].filter_value": cid}, bad


def unknown_numbers(vals, known, f):
    """(type, number) pairs of a Super row that our cards never use. g-engine-2 2026-11-27 (AUTO_KNOWN 950 fix): their action
    950 on a Stride-by-an-effect row is mapped to gunits.c 1968 (stride_effect_keys), so it is not unknown there
    (G-CHB02/019 #0, S11 #0, 061 #1, G-CB05/007, S07 imported as text rows before)"""
    u = set(vals) - known - AUTO_KNOWN
    if ("action", 950) in u and stride_effect_only(f):
        u.discard(("action", 950))
    return sorted(u)


def _905_slot(f, b):
    """(step the 905 feeds, None, None) when step `amount & 0xFFFF` has exactly one select and the 905 sits at the tail of its own
    step's effects (a clear blanks the entry and fixes the count); else (None, None, why)"""
    m = re.match(r"steps\[(\d+)\]\.effects\[(\d+)\]$", b)
    s_ = f.get(b + ".amount", 0) & 0xFFFF
    if not m or not 0 <= s_ < f.get("steps", 0) or f.get(f"steps[{s_}].selects_count", 0) != 1:
        return None, None, f"905 count for step {s_}: that step has no single select, by hand"
    k, j = int(m.group(1)), int(m.group(2))
    if any(f.get(f"steps[{k}].effects[{x}].action") != 905 for x in range(j + 1, f.get(f"steps[{k}].effects_count", 0))):
        return None, None, "905 count is not at the tail of its step's effects, by hand"
    return s_, None, None


def map_905_results(f, key):
    """their 905 'store this ability's result count' (amount (0x20 << 16) | step, amount2 = the action counted) -> that step's
    select count (g-engine 2026-11-26, piece 2; bench probe bench_genginee/probes/probe_called_counts_20261126.py):
      action 4 (call)   -> number 958+step on the step's condition 0 = kind 5 on zone 0x1F0000 (the units this ability called;
                           at least one, as their 808 'called >= 1'); the step may hold only that 808 as a condition
      action 15 (retire) -> number 952 (your cards retired) / 955 (your opponent's), by the zone of the select that chose them
    ({sets}, [clear], None) or (None, None, why)."""
    b = key[:-len(".action")]
    amt, act = f.get(b + ".amount", 0), f.get(b + ".amount2", 0)
    if amt >> 16 != 0x20 or f.get(b + ".target") not in (1, 0x260001):
        return None, None, "not the result-count shape"
    s_, place, why = _905_slot(f, b)
    if why:
        return None, None, why
    num = f"steps[{s_}].selects[0].number"
    mode = f.get(num, 0) & 0xFFFF
    if act == 4:
        c_ = f"steps[{s_}].conditions[0]"
        n_c = f.get(f"steps[{s_}].conditions_count", 0)
        if n_c > 1 or (n_c == 1 and (f.get(c_ + ".kind"), f.get(c_ + ".subject_value"), f.get(c_ + ".count"),
                                     f.get(c_ + ".count_compare")) != (808, 4, 1, 1)):
            return None, None, "905 called count: the step has another condition, by hand"
        return {num: ((958 + s_) << 16) | mode, f"steps[{s_}].conditions_count": 1, c_ + ".kind": 5, c_ + ".zone": 0x1F0000,
                c_ + ".subject_value": 0, c_ + ".count": 0, c_ + ".count_compare": 0, c_ + ".filters": 0}, [b], None
    if act == 15:
        k = int(re.match(r"steps\[(\d+)\]", b).group(1))
        lows = {f.get(f"steps[{k}].selects[{i}].zone", 0) & 0xFFFF for i in range(f.get(f"steps[{k}].selects_count", 0))}
        if lows == {0x0001}:
            return {num: (952 << 16) | mode}, [b], None
        if lows == {0x000E}:
            return {num: (955 << 16) | mode}, [b], None
        return None, None, "905 retired count: whose cards were retired is not clear, by hand"
    return None, None, f"905 count of action {act}: no number, by hand"


def hidden_slots(n_printed, idxs, flagged):
    """their hidden row numbers -> ours: printed rows first, then the imported hidden rows in order. A flagged row is left out
    and the later ones close up (2026-11-26 CHB02/009: rows after a flagged one were dropped un-cleared, so their grants and
    the STATE marker row pointed at the same slot)."""
    out = {}
    for i in sorted(idxs):
        if i not in flagged:
            out[i] = n_printed + len(out)
    return out


def para_kind(text):
    if (text or "").lstrip().startswith("[G Guardian]"):     # their circle-22 AUTO (G_GUARD below; G-BT07, 2026-11-19)
        return 2
    m = re.match(r"\s*(?:[A-Za-z0-9' ]+[-‐])?(\{AUTO\}|\{CONT\}|\{ACT\})", text or "")   # U+2010 dash: DingDongDB "Rescue 2‐{ACT}" (G-BT09, 2026-11-19)   # "Time Leap-{AUTO}" (G-TD06), "Rescue 1-{AUTO}" (G-BT07)
    return KIND[m.group(1)] if m else None


def main():
    ours = pickle.load(open(TOOLS / "vgsim/cache/carddb.pkl", "rb"))
    sup = pickle.load(open(TOOLS / "vgsim/cache/carddb_super.pkl", "rb"))
    known = set()
    for c in ours["cards"].values():
        for a in c.abilities:
            known |= values(a)
    known -= clash_values() - {("cond", 0)}   # numbers only our mods use = our engine's own: the Super's same numbers mean other things
    # 2026-11-18: select places / zone lows our cards (retail + our mods) use; a Super value outside them is their own meaning
    # (G-BT06/018 place 40, G-BT06/081 low 0x48, G-BT05/037 place 43, G-FC02/028 place 44) -> flagged, never passed silently
    known_places, known_lows = set(range(0, 16)) | set(range(20, 36)), set()
    for c_ in ours["cards"].values():
        for a_ in c_.abilities:
            for k_, v_ in abilities.decode(a_.raw).items():
                if isinstance(v_, int) and k_.endswith(".zone") and v_ >> 16:
                    known_lows.add(v_ & 0xFFFF)
                              # (their action 904 time leap, our 904 Yatagarasu; G-TD06, 2026-11-13)
    our_part = {j: k for k, p in ours["name_parts"].items() for j in [p.get("jp"), p.get("addon_jp"), *(p.get("mod_jp") or [])] if j}   # mod / add-on parts (Metalborg, Eradicator) too
    from encode_lib import EXTRA_PARTS, PART_JP                 # parts of our other mods + this set's new ones
    new_parts = json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8"))
    for en, pid in {**EXTRA_PARTS, **new_parts}.items():
        our_part[PART_JP[en]] = pid
    our_by_code = {c.code.upper(): c.id for c in ours["cards"].values()}
    our_by_name = {}                              # a promo numbered differently (their PR/0226 = our PR/0133, G-BT04/025)
    for c in sorted(ours["cards"].values(), key=lambda c: c.id):
        our_by_name.setdefault(c.name, c.id)
    specs = {json.loads(p.read_text(encoding="utf-8"))["code"]: p for p in (HERE.parent / "cards").glob("*/*.json")}
    our_new = {}                                             # the specs' own ids count as ours too, and every G test set's
    for p in sorted(HERE.parents[1].glob("g_*/cards/*/*.json")):   # (G-BT04/001 names G-BT03/003, 2026-11-13)
        s_ = json.loads(p.read_text(encoding="utf-8"))
        our_new.setdefault(s_["code"].upper(), s_["id"])
    for code, p in specs.items():
        our_new[code.upper()] = json.loads(p.read_text(encoding="utf-8"))["id"]
    spec_by_name = {}                                        # this set's names -> ids (event 1963's named G guardian)
    for p in specs.values():
        s_ = json.loads(p.read_text(encoding="utf-8"))
        spec_by_name.setdefault(s_["name"], s_["id"])
    g_ids = {c.id for c in sup["cards"].values() if c.code.upper().startswith("G-")}

    def id_of_(v_):                              # their card id -> ours (as the filter remap below), or None
        c_ = sup["cards"].get(v_)
        return c_ and (our_new.get(c_.code.upper()) or our_by_code.get(c_.code.upper()) or our_by_name.get(c_.name))

    def part_of_(v_):                            # their name part -> ours by its Japanese text, or None
        return our_part.get(sup["name_parts"].get(v_, {}).get("jp"))

    def remap(row):
        """(set fields, problems) for one Super row"""
        f = abilities.decode(row)
        sets, bad = {}, []
        for k_, v_ in f.items():
            if not isinstance(v_, int):
                continue
            if k_.endswith(".place") and ".selects[" in k_ and v_ not in known_places:
                bad.append(f"select place {v_}: no exe meaning (their own)")
            if k_.endswith(".zone") and v_ >> 16 and (v_ & 0xFFFF) == 0x68:
                sets[k_] = hex((v_ & ~0xFFFF) | 0xED)   # G-GAPS M4: their "your units and your locked cards" -> lockpick.c zone low 0xED
                continue
            if k_.endswith(".zone") and v_ >> 16 and (v_ & 0xFFFF) not in known_lows:
                bad.append(f"zone low {v_ & 0xFFFF:#x}: no card of ours uses it (their own meaning)")
        ev499 = None
        # EVENT25_GRADE: their event 25 + high half 1 + trigger grade 3 ("your grade 3 or greater vanguard with X attacks"): the exe
        # ignores event 25's high half and grade -> event 25 + filter pairs (the part) AND filter 18 grade >= N (retail DZ-BT01/043)
        if f.get("triggers[0].event", 0) & 0xFFFF == 25 and f.get("triggers[0].event", 0) >> 16:
            n = f.get("triggers[0].grade") or 3
            sets.update({"triggers[0].event": 25, "triggers[0].grade": 0})
            if f.get("triggers[0].filter"):
                sets.update({"triggers[0].filters": 2, "triggers[0].filter": "0x10002", "triggers[0].filter2": 18,
                             "triggers[0].filter2_value": n})
            else:
                sets.update({"triggers[0].filters": 1, "triggers[0].filter": 18, "triggers[0].filter_value": n})
        # 2026-11-18 (G-TD08/004 Nightrose, G-BT06/009): their cost type 3 on the deck (zone high 0x19) = "put the top N cards of
        # your deck into the drop zone"; ours is type 12 there (retail BT02/003 Ruin Shade 0x2000c on 0x190001), our type 3 = discard
        for key, v in f.items():
            if key.endswith(".cost") and isinstance(v, int) and v & 0xFFFF == 3 and f.get(key[:-4] + "zone", 0) >> 16 == 0x19:
                sets[key] = (v & ~0xFFFF) | 12
        # Bloom (2026-11-18, G-BT06): their sub-event 3 "your other <this card's name> is placed on RC" = event 64 (another unit
        # placed on RC) + filter 1 this card's own id (their selects say "same name" the same way); the id is remapped below
        if f.get("triggers[0].event") == 499 and f.get("triggers[0].grade") == 3 and 0x780002FA in (f.get("triggers[0].filter_value"), f.get("triggers[0].filter2_value")):
            f.update({"triggers[0].filter": 1, "triggers[0].filter_value": f["triggers[0].card"], "triggers[0].filter2": 0, "triggers[0].filter2_value": 0})
            sets.update({"triggers[0].event": 64, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 1,
                         "triggers[0].filter2": 0, "triggers[0].filter2_value": 0})
            ev499 = 64
        # Success (G-TCB02, c2-engine 2026-11-19, G test engine gc1.c): their 0x780002FB + grade N = "your rear-guard's power
        # becomes N or greater" -> event 946 + trigger filter 26 (power >= N); grade 0 = "this unit becomes successful" -> 947
        if f.get("triggers[0].event") == 499 and f.get("triggers[0].filter") == 9 and f.get("triggers[0].filter_value") == 0x780002FB:
            n_ = f.get("triggers[0].grade", 0)
            sets.update({"triggers[0].event": 946 if n_ else 947, "triggers[0].grade": 0, "triggers[0].filters": 1 if n_ else 0,
                         "triggers[0].filter": 26 if n_ else 0, "triggers[0].filter_value": n_})
            f.update({"triggers[0].filter": 26 if n_ else 0})      # not the EV499 branch below
            ev499 = 946 if n_ else 947
        if f.get("triggers[0].event") == 499 and f.get("triggers[0].filter2") == 9 and f.get("triggers[0].filter2_value") in EV499:
            # their event code in the SECOND filter, a real filter first (G-BT04/077: not named X + 'soul to drop' -> 907 + filter 3)
            ev499 = EV499[f["triggers[0].filter2_value"]]
            sets.update({"triggers[0].event": ev499, "triggers[0].filters": 1, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0})
        # G-GAPS M3: the 0x2FA / 0x2FC carrier in filter slot 2 (a real filter first: G-BT13/011 name part + sub-event 7) ->
        # the catalogue's event, the first filter stays
        if (ev499 is None and f.get("triggers[0].event") == 499 and f.get("triggers[0].filter") != 9
                and f.get("triggers[0].filter2") == 9 and f.get("triggers[0].filter2_value") in (0x780002FA, 0x780002FC)
                and not f.get("triggers[0].filter3")):
            cat_ = EV2FA if f["triggers[0].filter2_value"] == 0x780002FA else EV2FC
            ev499 = cat_.get(f.get("triggers[0].grade", 0))
            if ev499 is None:
                bad.append(f"event 499 with filter 9 {f['triggers[0].filter2_value']:#x} in slot 2: no mapping (sub-event {f.get('triggers[0].grade', 0)})")
            else:
                sets.update({"triggers[0].event": ev499, "triggers[0].grade": 0, "triggers[0].filters": 1,
                             "triggers[0].filter2": 0, "triggers[0].filter2_value": 0})
        # g-gaps-8 2026-11-30: their sub-event 22 (0x2FA) / 11 (0x2FC) "this unit is put into your deck from RC" = event 445 (this
        # unit leaves the RC) + filter 907 0x100 (its position now = the deck), as G-TCB01 _sub22 (G-BT13/046 094 101, G-CB07/031 035)
        if (f.get("triggers[0].event") == 499 and f.get("triggers[0].filter") == 9
                and (f.get("triggers[0].filter_value"), f.get("triggers[0].grade")) in ((0x780002FA, 22), (0x780002FC, 11))):
            sets.update({"triggers[0].event": 445, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
                         "triggers[0].filter": 907, "triggers[0].filter_value": "0x100"})
            f.update({"triggers[0].filter": 907})      # not the EV499 branch below
            ev499 = 445
        if f.get("triggers[0].event") == 499 and f.get("triggers[0].filter") == 9:
            ev499 = EV499.get(f.get("triggers[0].filter_value"))
            if f.get("triggers[0].filter_value") == 0x780002FA:
                ev499 = EV2FA.get(f.get("triggers[0].grade", 0))
                if ev499 in (944, 945):
                    sets["triggers[0].grade"] = 0
            if f.get("triggers[0].filter_value") == 0x780002FC:   # their second sub-event family (G-BT09 Charge, 2026-11-19)
                ev499 = EV2FC.get(f.get("triggers[0].grade", 0))
                if ev499 is not None:
                    sets["triggers[0].grade"] = 0
            if ev499 is None:
                bad.append(f"event 499 with filter 9 {f.get('triggers[0].filter_value', 0):#x}: no mapping (EV499; sub-event {f.get('triggers[0].grade', 0)})")
            else:
                sets.update({"triggers[0].event": ev499, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0})
        for key, v in f.items():
            leaf = key.split(".")[-1]
            if leaf in ("filter", "filter2", "filter3", "target_filter", "target_filter2", "cond_filter", "cond_filter2", "replace"):
                vk = key + "_value"
                val = f.get(vk)
                t = v & 0xFFFF
                if t in PART_FILTERS and isinstance(val, int) and val:
                    jp = sup["name_parts"].get(val, {}).get("jp")
                    mine = our_part.get(jp)
                    if mine is None:
                        bad.append(f"name part {val} ({sup['name_parts'].get(val, {}).get('en')} / {jp}) not in ours")
                    elif mine != val:
                        sets[vk] = mine
                elif t == 9 and val == 0x2000002 and key.split(".")[-1] in ("filter", "filter2", "filter3"):
                    # their filter 9 0x2000002 = "a vanguard": in a trigger the event already names your vanguard -> dropped;
                    # in a select ("one of your vanguards that is being attacked") -> our zone 0x25002E (G-BT13's sentinels)
                    base = key.rsplit(".", 1)[0]
                    if base.startswith("triggers["):
                        sets[key], sets[vk] = 0, 0
                        if f.get(base + ".filters") == 1:
                            sets[base + ".filters"] = 0
                    elif ".selects[" in base and f.get(base + ".filters") == 1:
                        sets.update({base + ".zone": "0x25002e", base + ".filters": 0, key: 0, vk: 0})
                    elif ".conditions[" in base and f.get(base + ".kind") == 5 and f.get(base + ".filters") == 1 and f.get(base + ".zone", 0) >> 16 == 0x20:   # 0x25000e: never true in vgsim (checker 2026-11-19)
                        # 2026-11-19 (G-BT07/002, G-TCB02/010 ...): "the attacker / attacked unit (zone 0x20 / 0x25) is a
                        # vanguard" = condition 254 (the selector's card is a vanguard, 0x1402ee070) on the same zone
                        sets.update({base + ".kind": 254, base + ".filters": 0, key: 0, vk: 0})
                    else:
                        bad.append(f"filter 9 0x2000002 in {base}: by hand")
                elif t == 9 and isinstance(val, int) and val >> 24 == 0x27 and 0 < val & 0xFFFFFF < 0x100:
                    # their "has the <keyword> ability" (0x27 + keyword; 268 rows over G): our filter 8 = has a row with that header
                    # keyword (their own keywords stay on their rows: 28 Magia, 60 Time Leap, 61 Oracle, 47 in harmony ...)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 8, val & 0xFF
                elif t == 9 and val == 0x1E000002:
                    # their "a G guardian" -> gc1.c filter 919 (no Stride row; G guardian package, FC04/025-048 #1 cost)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 919, 0
                elif t == 9 and val in (0x28000000, 0x28000001):
                    # their {STAND} (0) / {REST} (1) of the card -> gc1.c filter 912 (test build) (G-FC02/022, 046)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 912, val & 1
                elif t == 9 and val == 0x28000002:
                    # G-GAPS M4: their "face down" -> gc1.c filter 911 (the card is face down)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 911, 0
                elif t == 9 and val in (0x2A000001, 0x2A000002, 0x2A000003):
                    # G-GAPS M4: their "has state N" (1 engorged, 2 charging, 3 successful) -> filter 8 on our marker row keyword
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 8, 200 + (val & 0xFF)
                elif t == 9 and isinstance(val, int) and val >> 24 == 0x20 and val & 0xFFFFFF:
                    # their "<part> in its original card name" -> our filter 2 (name part; the original-name nuance is not kept)
                    jp = sup["name_parts"].get(val & 0xFFFFFF, {}).get("jp")
                    mine = our_part.get(jp)
                    if mine is None:
                        bad.append(f"name part {val & 0xFFFFFF} (filter 9 0x20 original name, {jp}) not in ours")
                    else:
                        sets[key], sets[vk] = (v & 0xFFFF0000) | 2, mine
                elif t == 9 and val == 0x18000000 and ".conditions[" in key and f.get(key.rsplit(".", 1)[0] + ".kind") == 5:
                    # their "your vanguard is [Legion]" (kind 5 on 0x20001) -> condition 1006 (this unit, a VC row) / 1093 (G-CB04; 1013 = the author's Bomb GC since his 10.6.185, 2026-12-07)
                    b_ = key.rsplit(".", 1)[0]
                    sets.update({b_ + ".kind": 1006 if f.get("circle") == 1 else 1093, b_ + ".zone": 0, b_ + ".filters": 0,
                                 key: 0, vk: 0})
                elif t == 9 and isinstance(val, int) and val >> 24 == 0x30:
                    # their "with the Legion ability" -> gc1.c filter 909 (gc1_legion_ids.h; test build) (G-CB02/019, G-EB01/011)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 909, 0
                elif t == 9 and isinstance(val, int) and val >> 24 == 1 and val & 0xFFFFFF:
                    # their previous-position mask (bit n = ePosition n; 0x1000 = from the damage zone): gc1.c filter 908 (test build)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 908, val & 0xFFFFFF
                elif t == 9 and isinstance(val, int) and (val >> 24) in (2, 4) and val & 0xFFFFFF and not (val & 0xFFFFFF) >> 7:
                    # their position mask (bit n = ePosition n, the same numbering as ours): gc1.c filter 907 (test build) (G-CMB01/022)
                    sets[key], sets[vk] = (v & 0xFFFF0000) | 907, val & 0xFFFFFF
                elif t == 9 and isinstance(val, int) and val >> 24 == 0x29:
                    # their "a card chosen in step N" / NOT -> gc1.c filter 913 (| 0x100 = IS, GC1_913_IS; test build) where list 0
                    # provably still holds step N's pick (chosen_step_filter); else by hand
                    m_ = chosen_step_filter(f, key, val)
                    if m_ is None:
                        bad.append(f"filter 9 {val:#x} (a card chosen in an earlier step) in {key.rsplit('.', 1)[0]}: shape not provable, by hand")
                    else:
                        sets[key], sets[vk] = (v & 0xFFFF0000) | 913, m_
                elif t in ID_FILTERS and isinstance(val, int) and val and val not in sup["cards"] and not (ev499 and key in ("triggers[0].filter", "triggers[0].filter2")):
                    bad.append(f"filter {t} value {val:#x} is not a card id (a Super-only meaning: G sentinels' 0x2000002)")
                elif t in ID_FILTERS and isinstance(val, int) and val in sup["cards"]:
                    sc = sup["cards"][val]
                    mine = our_new.get(sc.code.upper()) or our_by_code.get(sc.code.upper()) or our_by_name.get(sc.name)
                    if not mine:
                        bad.append(f"card id {val} ({sc.code}) not in ours")
                    elif mine != val:
                        sets[vk] = mine
        for key, v in f.items():
            if v in g_ids and not key.endswith(("card_id", ".card", "_value")) and "raw+" not in key:   # .card = entry owner
                code_v = sup["cards"][v].code.upper() if v in sup["cards"] else None
                mine = our_new.get(code_v) if code_v else None
                if key.endswith(".amount") and mine and (sup["cards"][v].type == 22 or code_v == code.upper()):   # a G unit or this card by id (G-BT04/035): ours
                    sets[key] = mine
                elif not (key.endswith(".amount") and v % 1000 == 0):                 # 6000 = a power, not a card
                    bad.append(f"{key} = {v} is a Super G card id")
        # their conditions with a fixed meaning in our engine (2026-11-13): 733 "you have a heart card with X" -> kind 5 on
        # 0x360006 (exe query zone 14 = cards on the VC circle + low 6 other than this card); 393 "Legion" -> 1006 (this unit,
        # a VC ability) / 1093 (your vanguard, any other circle)
        # SAME_NAME_LOW: their select zone low 0x86 = "the same name as the unit chosen before" (G-BT02/098 Canna); ours 0x86 is
        # "the same name as the last card this ability put into the deck", our "same name as select 0's last card" is 0x1F
        for key, v in f.items():
            if key.endswith(".zone") and ".selects[" in key and isinstance(v, int) and v & 0xFFFF == 0x86:
                sets[key] = hex((v & ~0xFFFF) | 0x1F)
        # AFTER_CALL: power on select 0 (0x1B0000) after calling it: our exe needs 0x1F0000 (the called units), check_refs
        for key, v in f.items():
            if key.endswith(".action") and v in (1, 3, 88) and f.get(key[:-len("action")] + "target") == 0x1B0000:
                base, j = key[:-len(".action")].rsplit("[", 1)
                j = int(j.rstrip("]"))
                if any(f.get(f"{base}[{k}].action") == 4 and f.get(f"{base}[{k}].target") == 0x1B0000 for k in range(j)):
                    sets[key[:-len("action")] + "target"] = "0x1f0000"
                    # check_refs wants the power right after the call: call, shuffle, power -> call, power, shuffle
                    if j >= 2 and f.get(f"{base}[{j - 1}].action") == 12 and f.get(f"{base}[{j - 2}].action") == 4:
                        a_, b_ = f"{base}[{j - 1}].", f"{base}[{j}]."
                        fa = {k[len(a_):]: v for k, v in f.items() if k.startswith(a_) and k[len(a_):] not in ("card", "ability", "step", "index")}
                        fb = {k[len(b_):]: v for k, v in f.items() if k.startswith(b_) and k[len(b_):] not in ("card", "ability", "step", "index")}
                        for leaf in set(fa) | set(fb):
                            sets[a_ + leaf] = fb.get(leaf, 0)
                            sets[b_ + leaf] = fa.get(leaf, 0)
                        sets[a_ + "target"] = "0x1f0000"
                        sets.pop(b_ + "target", None)
                        sets[b_ + "target"] = fa.get("target", 1)
        # HARMONY (G-CB01): their keyword row grants the marker row (keyword 47) to both units, then signals "becomes in harmony"
        # with their action 993 (heard by their event 499 / 0x319 -> our 159, the same placement): 993 dropped; a last step left
        # with no effect is dropped too
        # BLAZE (G-BT07, 2026-11-17): the same shape - their row grants the "blazing" marker row (action 18) to the vanguard and
        # signals it with their action 903; "if your vanguard is blazing" is filter 8 on that marker keyword: 903 dropped too
        drop = [key[:-len(".action")] for key, v in f.items() if key.endswith(".action") and v in (993, 903)]
        if drop:
            sets.setdefault("__clear__", []).extend(drop)
            last = f.get("steps", 1) - 1
            left = [k for k in range(8) if f.get(f"steps[{last}].effects[{k}].action") and f"steps[{last}].effects[{k}]" not in drop]
            if last > 0 and not left:
                sets["steps"] = last
        # DELETE: their "delete" = actions 420 (lose all abilities) + 203 (original power 0) + 816 (their face-down marker) on one
        # target; ours is one action 905 (delete.c, duration 4) as BT16's Deletors: 816 -> 905, the other two cleared
        for key, v in list(f.items()):
            if key.endswith(".action") and v == 816:
                base, j = key[:-len(".action")].rsplit("[", 1)
                tgt = f.get(key[:-len("action")] + "target")
                trio = sorted({int(j.rstrip("]"))} | {k for k in range(8) if f.get(f"{base}[{k}].action") in (420, 203)
                                                      and f.get(f"{base}[{k}].target") == tgt})
                first = trio[0]                                  # the delete in the lowest slot, the rest cleared (no gaps)
                sets[f"{base}[{first}].action"], sets[f"{base}[{first}].duration"] = 905, 4
                sets[f"{base}[{first}].target"], sets[f"{base}[{first}].amount"] = hex(tgt or 0), 0
                for k in trio[1:]:
                    sets.setdefault("__clear__", []).append(f"{base}[{k}]")
        # AFTER_RETIRE: their "retire it, and bind that card" puts the bind on target 0x1F0000, which in our exe is "the units this
        # ability CALLED" (retail uses it only after a call): the bind takes the retire's own target instead (2026-11-13, G-BT02/013)
        for key, v in f.items():
            if key.endswith(".action") and v == 49 and f.get(key[:-len("action")] + "target") == 0x1F0000:
                base, j = key[:-len(".action")].rsplit("[", 1)
                j = int(j.rstrip("]"))
                prev = f"{base}[{j - 1}]"
                if j and f.get(prev + ".action") == 15:
                    sets[key[:-len("action")] + "target"] = hex(f.get(prev + ".target", 0))
        for key in stride_effect_keys(f):        # their 950 "Stride the chosen G zone card" -> gunits.c 968 (test build)
            sets.update({key: 1968, key[:-len("action")] + "amount": 0})
        for key in vc_or_soul_zones(f):          # "<X> on your VC or in your soul": the VC circle incl. a heart (0x360006)
            sets[key] = "0x360006"
        for key, v in f.items():                 # an effect's own condition 802 (G-BT08/037, 082): never mapped, flagged
            if key.endswith(".cond_kind") and v == 802:
                bad.append(f"effect {map_802(f.get(key[:-len('kind')] + 'count', 0))[1]}")
        for key, v in f.items():
            if key.endswith(".kind") and ".conditions[" in key and v in AUTO_CONDS:
                base = key[:-len(".kind")]
                if v == 733:
                    sets[key], sets[base + ".zone"] = 5, "0x360006"
                elif v == 717:
                    sets[key] = 1065
                elif v == 382:   # their "during your turn" -> 1011 (installed mod engine: it is your turn) (G-CB04, G-TD09)
                    sets.update({key: 1011, base + ".count": 0, base + ".count_compare": 0})
                elif v in (803, 804):   # Unite: called 2+ cards this turn / Darkness: cards put into your soul this turn ->
                    # condition 1000 (this turn's history records of type `subject` <cmp> count): 50 EntryRearguard, 70 PutSoul
                    sets.update({key: 1000, base + ".zone": 0, base + ".subject": 50 if v == 803 else 70})
                elif v == 809:   # "the units this unit's Engorge retired this turn <cmp> count" (grade 15 = retire) -> gc1.c 1078
                    if f.get(base + ".grade") == 15:
                        sets.update({key: 1078, base + ".zone": 0, base + ".grade": 0, base + ".subject_value": 0})
                    else:
                        bad.append(f"cond 809 grade {f.get(base + '.grade')}: no mapping")
                elif v == 805:   # "N or more cards with <part> in its ORIGINAL card name on your VC" (Legion; their filter 9
                    sets[key] = 7    # 0x20 + part, mapped to filter 2 below) -> kind 7 count (the original-name nuance is not kept)
                elif v == 376:   # "if the attack did not hit" (compare 5) -> gc1.c condition 1077 (test build)
                    if f.get(base + ".count_compare", 0) == 5:
                        sets.update({key: 1077, base + ".zone": 0, base + ".count": 0, base + ".count_compare": 0})
                    else:
                        bad.append(f"cond 376 compare {f.get(base + '.count_compare', 0)}: no mapping")
                elif v == 813:   # Dark Device (zone 0x210000 = this unit): no {STAND} opponent's unit in its column -> condition
                    # kind 6 (no matching card) on zone 0x100E4 (gc1.c zone low 0xE4, test build); their other 813 shapes
                    # (G-TCB02/018 zone 1 count 3, D-PS01/007 zone 14 count 5) mean something else: flagged
                    if f.get(base + ".zone") == 0x210000:
                        sets.update({key: 6, base + ".zone": "0x100E4", base + ".count": 0, base + ".count_compare": 0})
                    else:
                        bad.append(f"cond 813 zone {f.get(base + '.zone', 0):#x}: not Dark Device, no mapping")
                elif v == 802:   # their sub-condition family: count 5 "from RC" (event 128) -> gc1.c 1074 (test build); others flagged
                    ours_, why_ = map_802(f.get(base + ".count", 0))
                    if ours_:
                        sets.update({key: ours_, base + ".count": 0, base + ".count_compare": 0})
                    else:
                        bad.append(why_)
                elif v == 699:   # GB N (G-BT05): the header keyword when its slot is free, else "N face-up cards in your G zone"
                    n = f.get(base + ".count", 1)
                    if f.get("keyword", 0) == GB_KEYWORD.get(n) and sets.get("keyword") is None:   # g-gaps-8 2026-11-30: the header
                        sets.update({key: 0, base + ".count": 0, base + ".count_compare": 0})   # keyword IS this GB: no 2nd gate (0x470002 = G zone only, the VC G unit not counted)
                    elif f.get("keyword", 0) not in EXE_KEYWORDS | KEEP_KEYWORDS and sets.get("keyword") is None:
                        sets.update({"keyword": GB_KEYWORD.get(n, 29), key: 0, base + ".count": 0, base + ".count_compare": 0})   # kind 0 = true
                        if n not in GB_KEYWORD:
                            sets["active_value"] = n
                    else:
                        sets.update({key: 1095})   # card-fixer 2026-12-05: our GB count condition (kind 7 on 0x470002 missed the VC G unit)
                else:
                    sets[key] = 1006 if f.get("circle") == 1 else 1093
        # G_GUARD (G-BT07 on, 2026-11-17): their call row (circle 22, event 446, cond 732 = both vanguards grade 3+ and 3 or less
        # face-up G guardians, action 832 = call this card to GC) -> ours: event 311 (gunits.c offers circle-22 rows at the start of
        # the guard step and checks those two itself), action 299 (call to GC), 732 cleared. The return row: G_GUARD_RETURN.
        if f.get("circle") == 22 and any(k.endswith(".action") and v == 832 for k, v in f.items()):
            sets["triggers[0].event"] = 311
            for key, v in f.items():
                if key.endswith(".action") and v == 832:
                    sets[key] = 299
                if key.endswith(".kind") and ".conditions[" in key and v == 732:
                    sets.setdefault("__clear__", []).append(key[:-len(".kind")])
        # g-gaps-8 2026-11-30: their Counter Charge = action 6 on target 1 (the player) + amount N; retail (210 rows, none on target
        # 1) chooses N face-down damage cards first (select 0x70003, number N | N << 16) and turns select 0 face up (0x1b0000)
        for key, v in f.items():
            if key.endswith(".action") and v == 6 and f.get(key[:-len("action")] + "target") == 1:
                st_, b_ = key.split(".effects[")[0], key[:-len(".action")]
                n_ = f.get(b_ + ".amount", 0) or 1
                if f.get(st_ + ".selects_count", 0):
                    bad.append("Counter Charge on target 1 in a step that already selects: by hand")
                else:
                    sets.update({st_ + ".selects_count": 1, st_ + ".selects[0].zone": "0x70003",
                                 st_ + ".selects[0].number": hex(n_ << 16 | 1), b_ + ".target": "0x1b0000", b_ + ".amount": 0})
        for key, v in f.items():                 # their 833 grade while paying the Stride cost -> retail 206 (absolute grade)
            if key.endswith(".action") and v == 833:
                card_ = sup["cards"].get(f.get("card_id"))
                n_, why_ = map_833(f, key, card_.grade) if card_ else (None, "833 on a row with no Super card id: by hand")
                if why_:
                    bad.append(why_)
                else:
                    sets.update({key: 206, key[:-len("action")] + "amount": n_, key[:-len("action")] + "amount2": 0})
        for key, v in f.items():                 # PER_ZONE: their 912 = stat `amount` x amount2 per card of the effect's cond_zone
            if key.endswith(".action") and v == 941:   # their "that locked card stays locked in its owner's next end phase"
                sets[key] = 906                          # = bt17.c action 906 (installed engine)
            if key.endswith(".action") and v == 912:   # -> gc1.c action 918 (test build); amount bits above 0xFF not known
                b_ = key[:-len(".action")]
                if f.get("kind") == 1 or (not f.get("kind") and not f.get("triggers[0].event")):   # a CONT (granted: kind 0, no trigger): cont_apply, not
                    # 2026-11-19 c2-engine B11 (G test engine gc1.c): action 918 in a CONT = stat x amount2 per counted card
                    # of the effect's cond block; amount = stat (1 power / 2 shield / 3 crit) | (per N << 8); their
                    # while_value = the "per N", their cond_kind 0x10007 = "count" -> 0
                    stat_, per_ = f.get(b_ + ".amount", 0), f.get(b_ + ".while_value", 0)
                    if f.get(b_ + ".cond_kind", 0) == 0x10007 and stat_ in (1, 2, 3) and 0 <= per_ < 256:
                        sets.update({key: 918, b_ + ".amount": stat_ | (per_ << 8), b_ + ".while_value": 0, b_ + ".cond_kind": 0})
                    else:
                        bad.append(f"action 912 in a CONT: amount {stat_} per {per_} cond_kind {f.get(b_ + '.cond_kind', 0):#x}: no mapping")
                elif f.get(b_ + ".amount", 0) in (1, 2, 3) and f.get(b_ + ".cond_kind", 0) == 0x10007 and not f.get(b_ + ".cond_count"):
                    sets.update({key: 918, b_ + ".cond_kind": 0})
                elif map_912_called(f, b_):              # piece 2: "for each unit called" -> 918 on zone 0x1F0000
                    sets.update(map_912_called(f, b_))
                else:
                    bad.append(f"action 912 amount {f.get(b_ + '.amount', 0):#x} cond_kind {f.get(b_ + '.cond_kind', 0):#x}: no mapping")
        for key, v in f.items():                 # STATES (see STATE_ROWS)
            if key.endswith(".action") and v == 916:
                sets[key] = 88
                sets[key[:-len("action")] + "amount"] = f"__STATE{f.get(key[:-len('action')] + 'amount')}__"
                if f.get(key[:-len("action")] + "amount") == 2:   # charging: + gc1.c action 1949 amount 2 (events 948 / 949) on the same target
                    st_ = key.split(".effects[")[0]
                    k_ = f.get(st_ + ".effects_count", 1)
                    if k_ < 3:
                        sets.update({st_ + ".effects_count": k_ + 1, f"{st_}.effects[{k_}].index": k_, f"{st_}.effects[{k_}].action": 1949,
                                     f"{st_}.effects[{k_}].amount": 2,
                                     f"{st_}.effects[{k_}].target": hex(f.get(key[:-len("action")] + "target", 0x210000))})
                    else:
                        bad.append("charging row with three effects: no slot for action 1949")
                if f.get(key[:-len("action")] + "amount") == 1:   # engorged: + gc1.c action 919 (count + event 915) in the next slot
                    st_ = key.split(".effects[")[0]
                    k_ = f.get(st_ + ".effects_count", 1)
                    if k_ < 3:
                        sets.update({st_ + ".effects_count": k_ + 1, f"{st_}.effects[{k_}].index": k_,
                                     f"{st_}.effects[{k_}].action": 919, f"{st_}.effects[{k_}].target": "0x210000"})
                    else:
                        bad.append("engorge row with three effects: no slot for action 919")
                    # c3-builder-b 2026-11-26: the Super's G-BT10 Engorge rows lack chooser 256 on the "any number" retire
                    # select (its G-TCB01 rows have it) -> without it EVERY other rear-guard is retired (probe c3b_bt10_engorge_probe.py)
                    for k2, v2 in f.items():
                        if k2.endswith(".number") and ".selects[" in k2 and v2 == -65535 and not f.get(k2[:-len("number")] + "chooser"):
                            sets[k2[:-len("number")] + "chooser"] = 256
            if key.endswith(".action") and v == 929:     # Success: becomes successful -> marker row 3 EOT + gc1.c 949 (event 947)
                b_ = key[:-len(".action")]
                sets.update({key: 88, b_ + ".amount": "__STATE3__", b_ + ".duration": 1, b_ + ".target": "0x210000"})
                st_ = key.split(".effects[")[0]
                k_ = f.get(st_ + ".effects_count", 1)
                if k_ < 3:
                    sets.update({st_ + ".effects_count": k_ + 1, f"{st_}.effects[{k_}].index": k_,
                                 f"{st_}.effects[{k_}].action": 1949, f"{st_}.effects[{k_}].target": "0x210000", f"{st_}.effects[{k_}].amount": 0})   # 949 amount 0 = successful (2 = charging)
                else:
                    bad.append("success row with three effects: no slot for action 1949")
            if key.endswith(".kind") and ".conditions[" in key and v == 812:   # "this unit is successful" -> has marker kw 203
                b_ = key[:-len(".kind")]
                sets.update({key: 7, b_ + ".filters": 1, b_ + ".filter": 8, b_ + ".filter_value": 203,
                             b_ + ".count": 1, b_ + ".count_compare": 1})
            if key.endswith(".action") and v == 905:     # their 905 on 0x260001 amount 1 / -1 = the "you may" prompt: dropped
                b_ = key[:-len(".action")]
                if f.get(b_ + ".target") == 0x260001 and f.get(b_ + ".amount") == 1 and f.get(b_ + ".amount2") == -1:
                    sets.setdefault("__clear__", []).append(b_)
                elif f.get(b_ + ".target", 0) >> 16 and f.get(b_ + ".target") != 0x260001 and not f.get(b_ + ".amount", 0) >> 16:
                    # a zone count: face-up G zone -> number 954; filtered or another zone -> 958+ (map_905_gzone)
                    s9_, c9_, why9_ = map_905_gzone(f, key, id_of_, part_of_)
                    if why9_:
                        bad.append(why9_)
                    else:
                        sets.update(s9_)
                        sets.setdefault("__clear__", []).extend(c9_)
                elif f.get(b_ + ".amount", 0) >> 16 == 0x20:   # "this ability's result count" (units called / retired)
                    s9_, c9_, why9_ = map_905_results(f, key)
                    if why9_:
                        bad.append(why9_)
                    else:
                        sets.update(s9_)
                        sets.setdefault("__clear__", []).extend(c9_)
                else:
                    bad.append(f"action 905 amount {f.get(b_ + '.amount')} / {f.get(b_ + '.amount2')}: no mapping")
            if key.endswith(".action") and v == 938:     # their count store (our 938 = Buddyfight damage cut: never as is)
                s9_, c9_, why9_ = map_938_count(f, key, id_of_, part_of_)
                if why9_:
                    bad.append(why9_)
                else:
                    sets.update(s9_)
                    sets.setdefault("__clear__", []).extend(c9_)
            if key.endswith(".kind") and ".conditions[" in key and v in (806, 808):
                base = key[:-len(".kind")]
                sv, n, cmp_ = f.get(base + ".subject_value", 0), f.get(base + ".count", 0), f.get(base + ".count_compare", 0)
                if v == 806 and sv in STATE_ROWS and (n, cmp_) == (1, 5):
                    sets.update({key: 7, base + ".filters": 1, base + ".filter": 8, base + ".filter_value": 200 + sv,
                                 base + ".subject_value": 0})
                elif v == 808 and sv in RESULT_808 and (n, cmp_) == (1, 1) and not f.get(base + ".filter") and key not in sets:   # (a 905 count map may own it)
                    sets.update({key: RESULT_808[sv], base + ".zone": 0, base + ".subject_value": 0, base + ".count": 0,
                                 base + ".count_compare": 0})
                else:
                    bad.append(f"cond {v} subject_value {sv} count {n} cmp {cmp_}: no mapping")
        for key, v in f.items():                 # G-GAPS M1 / M2 / M4 condition maps (2026-11-29)
            if not (key.endswith(".kind") and ".conditions[" in key):
                continue
            base = key[:-len(".kind")]
            n, cmp_ = f.get(base + ".count", 0), f.get(base + ".count_compare", 0)
            if v == 369:
                if n in TURN_369:
                    sets.update({key: TURN_369[n], base + ".zone": 0, base + ".count": 0, base + ".count_compare": 0})
                else:
                    bad.append(f"cond 369 count {n}: no mapping (4 your turn, 0 the opponent's turn only)")
            elif v == 890:                       # "you unlocked N or more with this effect" -> gc1.c 1085
                sets.update({key: 1085, base + ".zone": 0, base + ".subject_value": 0})
            elif v == 1344:                      # "N or more of your cards were put into the drop zone by this effect" -> 1080
                sets.update({key: 1080, base + ".zone": 0, base + ".subject_value": 0})
            elif v == 1340:                      # THEIR 1340 "that attack did not hit" (ours / the author's 1340 = the opponent's turn)
                sets.update({key: 1077, base + ".zone": 0, base + ".count": 0, base + ".count_compare": 0})
            elif v == 892:                       # Wave: bit n-1 = the n-th battle of this turn -> 1125 battle number == n
                if n and n & (n - 1) == 0:
                    sets.update({key: 1125, base + ".zone": 0, base + ".count": n.bit_length(), base + ".count_compare": 5})
                else:
                    bad.append(f"cond 892 mask {n:#x} (several battles): by hand (1125 twice)")
            elif v in THEIR_CLASH_CONDS:
                bad.append(f"their cond {v} ({THEIR_CLASH_CONDS[v]}): the number is ours with another meaning, by hand")
        for key, v in f.items():                 # G-GAPS M5: their 905 select helpers the exe has a plain form for
            if not (key.endswith(".action") and v == 905):
                continue
            b_ = key[:-len(".action")]
            amt, amt2 = f.get(b_ + ".amount", 0), f.get(b_ + ".amount2", 0)
            why_ = f"action 905 amount {amt} / {amt2}: no mapping"
            why2_ = f"905 on zone {f.get(b_ + '.target', 0):#x} with amount2 {amt2}: a select mode, not a count, by hand"
            why_ = why_ if why_ in bad else why2_
            if why_ not in bad:
                continue                         # an earlier map took it (or flagged it for another reason)
            s_, _p, why9_ = _905_slot(f, b_) if not amt >> 16 else (None, None, "x")
            sel = f"steps[{s_}].selects[0]"
            if amt2 == -7 and not why9_ and f.get(b_ + ".replace_value") in ZONES_905 and not f.get(b_ + ".while_value") \
                    and f.get(sel + ".zone", 0) >> 16 in (4, 3, 0xC):
                # "in total from <zones>": the select's own zone takes the exe's combined zone high, its low and filters stay
                sets[sel + ".zone"] = hex((ZONES_905[f[b_ + ".replace_value"]] << 16) | (f[sel + ".zone"] & 0xFFFF))
            elif amt2 == -10 and not why9_:
                pass                             # "any card on a circle, locked cards too": the select's own RC zone (locked cards: gap)
            elif amt >> 16 == 2 and not amt2 and (amt & 0xFFFF) < f.get("steps", 0) \
                    and f.get(f"steps[{amt & 0xFFFF}].selects_count") == 1 and not f.get(f"steps[{amt & 0xFFFF}].selects[0].place"):
                sets[f"steps[{amt & 0xFFFF}].selects[0].place"] = 37   # "to an RC this unit is not on": gc1.c select place 37
            else:
                continue
            bad.remove(why_)
            sets.setdefault("__clear__", []).append(b_)
        for key, v in f.items():                 # their 808 in counted shapes (COUNT_808)
            if key.endswith(".kind") and ".conditions[" in key and v == 808:
                base = key[:-len(".kind")]
                sv, n, cmp_ = f.get(base + ".subject_value", 0), f.get(base + ".count", 0), f.get(base + ".count_compare", 0)
                why_ = f"cond 808 subject_value {sv} count {n} cmp {cmp_}: no mapping"
                if why_ in bad and sv in COUNT_808 and f.get(base + ".zone", 0) in (0, 1) and not f.get(base + ".filter") \
                        and cmp_ in (1, 2, 4, 5) and n >= 1 and key not in sets:
                    bad.remove(why_)
                    sets.update({key: COUNT_808[sv], base + ".zone": 0, base + ".subject_value": 0})
        # (their own keywords stay: the exe's gate is open for them, and filter 8 reads them: 47 = in harmony, G-CB01)
        return sets, bad

    hand, rows, report, why = {}, {}, [], Counter()
    for code, path in sorted(specs.items()):
        spec = json.loads(path.read_text(encoding="utf-8"))
        spec["abilities"] = [a for a in spec["abilities"] if not a.get("_hidden")]   # printed paragraphs only (apply_hand adds hidden)
        cands = [c for c in sup["cards"].values() if c.code.upper() == POOL_ALIAS.get(code, code).upper()]
        if not cands:
            report.append(f"{code}: not in the Super pool"); why["not in pool"] += 1
            continue
        sc = max(cands, key=lambda c: (c.name == spec["name"], len(c.abilities), -c.id))
        for _a in sc.abilities:          # every raw row of the card: a hand entry may need one the match skipped (G-BT06/042 #2)
            rows.setdefault(f"{sc.id}#{_a.index}", _a.raw.hex())
        theirs = [a for a in sc.abilities if a.kind in (1, 2, 3) and (not (values(a) & THEIR_STRIDE)
                                                                    or stride_effect_only(abilities.decode(a.raw)))]   # 950 -> 968
        _paras = [para_kind(a["text"]) for a in spec["abilities"]]
        _empty = [a for a in theirs if a.kind == 1 and not any(st["effects"] for st in a.st)]
        if _empty and sum(1 for a in theirs if a.kind == 1) - len(_empty) == _paras.count(1):   # their empty CONT markers
            theirs = [a for a in theirs if a not in _empty]                                    # (G-CB02), not Sentinel rows
        _theirs_only = [a for a in _empty if a.keyword not in EXE_KEYWORDS]   # their own marker keywords (50 Wave, G-CB02/011)
        if _theirs_only and sum(1 for a in theirs if a.kind == 1) - len(_theirs_only) == _paras.count(1):
            theirs = [a for a in theirs if a not in _theirs_only]
        paras = [(i, para_kind(a["text"])) for i, a in enumerate(spec["abilities"])]
        want = [(i, k) for i, k in paras if k]
        for k in (1, 2, 3):
            n_ours, n_theirs = sum(1 for _, x in want if x == k), sum(1 for a in theirs if a.kind == k)
            if n_ours != n_theirs:
                report.append(f"{code} {spec['name']}: {n_ours} paragraph(s) of kind {k}, Super has {n_theirs}: whole card by hand")
                why["kind count differs"] += 1
                autos = [a for a in theirs if a.kind == 2]
                if spec["stats"]["type"] == 2 and [k for _, k in want] == [2] and len(autos) == 2:
                    # an old-text trigger (errata added the damage-check draw as their 2nd AUTO): the printed AUTO = their 1st
                    a = autos[0]
                    sets_t, bad_t = remap(a.raw)
                    clear_t = sets_t.pop("__clear__", None)
                    if not bad_t:
                        report.append(f"{code}: old-text trigger, their first AUTO {sc.id}#{a.index} imported")
                        hand.setdefault(code, {})[str(want[0][0])] = {"from": f"super:{sc.id}#{a.index}", "set": sets_t,
                            "_note": f"Super row {sc.code}#{a.index} (the printed RC AUTO; the errata's damage-check draw left out)"}
                for a in theirs:                                  # kept for the hand entries ("super:<key>"), with their remaps
                    rows[f"{sc.id}#{a.index}"] = a.raw.hex()
                    sets_k, _bad = remap(a.raw)
                    if sets_k:
                        hand.setdefault("_flagged", {})[f"{sc.id}#{a.index}"] = sets_k
                break
        else:
            pool = {k: [a for a in theirs if a.kind == k] for k in (1, 2, 3)}
            used_idx = set()                                     # rows a printed paragraph took (not hidden rows again)
            for i, k in want:
                a = pool[k].pop(0)
                used_idx.add(a.index)
                vals = values(a)
                if ("action", 833) in vals and stride_grade_plain(abilities.decode(a.raw), sc.grade):
                    hand.setdefault(code, {})[str(i)] = dict(STRIDE_GRADE_ROW)
                    why["auto: stride grade +2"] += 1
                    continue                     # any other 833 row: imported below, remap turns 833 into 206 (map_833)
                if ("action", 817) in vals or ("action", 818) in vals:
                    lb4 = ("action", 818) in vals
                    hand.setdefault(code, {})[str(i)] = {**TEXT_ROW, "_close": "text", "_note": "text only: " + (
                        f"LB4 enabler read by card id (add {our_new.get(code.upper())} to engine bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS)"
                        if lb4 else "'from all clans and nations' (deck legality)")}
                    if lb4:
                        report.append(f"{code} #{i}: LB4 enabler, add id {our_new.get(code.upper())} to bt17.c + vgsim")
                    why["auto: text row"] += 1
                    continue
                unknown = unknown_numbers(values(a), known, abilities.decode(a.raw))
                sets, bad = remap(a.raw)
                if sets.get("triggers[0].event") == GG_COST_EVENT:
                    sets, bad = gguard_named(sets, bad, spec["abilities"][i].get("text", ""), spec_by_name, our_by_name)
                # 2026-11-18 (G-BT04/010 / 035, G-BT06/103): their "gets \"{ACT}...\"" grants use 88; the game gives an ACT with
                # 363 (status 154 AppendStartupAbility, retail BT06/059; their own G-BT03/053 / G-CB01/022 rows use it too)
                if re.search(r'gets? "(?:\w+-)?\{ACT\}', spec["abilities"][i].get("text", "")):
                    for k_, v_ in abilities.decode(a.raw).items():
                        if k_.endswith(".action") and v_ == 88:
                            sets[k_] = 363
                if unknown:
                    bad.append("numbers our cards never use: " + ", ".join(f"{t} {n}" for t, n in unknown))
                key = f"{sc.id}#{a.index}"
                rows[key] = a.raw.hex()                          # flagged rows too: hand entries may start from them
                if bad:
                    report.append(f"{code} #{i} {spec['name']}: {key}: " + "; ".join(bad)); why["flagged"] += 1
                    # FALLBACK: a text-only row marked INEXACT (an OWN entry replaces it when the row gets a real encoding)
                    hand.setdefault(code, {})[str(i)] = {**TEXT_ROW, "_fallback": True, "_note": f"text only: Super row {key} flagged",
                                                         "_close": "INEXACT: text only (" + "; ".join(bad)[:160] + ")"}
                    if sets:                                  # hand entries starting from this row inherit them
                        hand.setdefault("_flagged", {})[key] = sets
                    continue
                enc = {"from": f"super:{key}", "_note": f"Super mod row {sc.code}#{a.index} (their card {sc.id}), imported as is"}
                if sets.get("__clear__"):
                    enc["clear"] = sets.pop("__clear__")
                if sets:
                    enc["set"] = sets
                    enc["_note"] += "; remapped " + ", ".join(f"{k} = {v}" for k, v in sets.items())
                hand.setdefault(code, {})[str(i)] = enc
                why["imported"] += 1
            # hidden rows (granted abilities) after the printed ones: a granting row names them by row number, so they
            # must sit at the same index in our card (our hidden rows go after the printed paragraphs, as in theirs)
            # granted rows are kind 0; an errata card's extra ACT / CONT rows (their #1 / #2) are not (2026-11-13, G-FC01/033)
            if any(("action", 832) in values(a) for a in theirs):
                hand.setdefault("_g_guard", []).append(code)          # G_GUARD_RETURN goes after its hidden rows (below)
            hidden = [a for a in sc.abilities if a.index >= len(spec["abilities"]) and a.index not in used_idx and a.kind == 0]
            skipped_hidden = set()                       # their hidden rows not imported: the effects granting them go
            done = []
            for a in sorted(hidden, key=lambda a: a.index):
                sets, bad = remap(a.raw)
                unknown = unknown_numbers(values(a), known, abilities.decode(a.raw))
                if unknown:
                    bad.append("numbers our cards never use: " + ", ".join(f"{t} {x}" for t, x in unknown))
                done.append((a, sets, bad))
                if bad:
                    skipped_hidden.add(a.index)
            slots = hidden_slots(len(spec["abilities"]), [a.index for a in hidden], skipped_hidden)
            moved = {i: at for i, at in slots.items() if i != at}   # their row number -> ours, for the granting effects
            for a, sets, bad in done:
                if bad:
                    report.append(f"{code} hidden row {a.index}: " + "; ".join(bad))
                    why["hidden flagged"] += 1
                    rows[f"{sc.id}#{a.index}"] = a.raw.hex()   # flagged too: a hand entry may start from it (Time Leap)
                    continue
                key = f"{sc.id}#{a.index}"
                rows[key] = a.raw.hex()
                enc = {"from": f"super:{key}", "_note": f"Super mod hidden row {sc.code}#{a.index} (granted)"}
                if sets.get("__clear__"):
                    enc["clear"] = sets.pop("__clear__")
                if sets:
                    enc["set"] = sets
                hand.setdefault("_hidden", {}).setdefault(code, []).append(enc)
                why["hidden imported"] += 1
            for i, enc in hand.get(code, {}).items():         # printed rows granting a skipped hidden row: that effect cleared
                fr = str(enc.get("from", ""))
                if skipped_hidden and fr.startswith("super:") and fr[6:] in rows:
                    for key, v in abilities.decode(bytes.fromhex(rows[fr[6:]])).items():
                        if key.endswith(".action") and v in (18, 88, 25, 65, 363) and \
                                abilities.decode(bytes.fromhex(rows[fr[6:]])).get(key[:-len("action")] + "amount") in skipped_hidden:
                            enc.setdefault("clear", []).append(key[:-len(".action")])
                            enc["_close"] = "INEXACT: the granted / scheduled row is left out (its Super row was flagged)"
            for i, enc in hand.get(code, {}).items():         # the printed rows that grant a moved row (actions 18 / 88: amount = row)
                fr = str(enc.get("from", ""))
                if moved and fr.startswith("super:") and fr[6:] in rows:
                    for key, v in abilities.decode(bytes.fromhex(rows[fr[6:]])).items():
                        if key.endswith(".action") and v in (18, 88, 25, 65, 363):
                            amt = key[:-len("action")] + "amount"
                            row_no = abilities.decode(bytes.fromhex(rows[fr[6:]])).get(amt)
                            if row_no in moved:
                                enc.setdefault("set", {})[amt] = moved[row_no]
                                enc["_note"] += f"; granted row {row_no} -> ours {moved[row_no]}"
    (HERE / "super_rows.json").write_text(json.dumps(__import__("author_kw").fix_rows(rows)) + "\n", encoding="utf-8")
    (HERE / "super_import_report.md").write_text(
        "# G-BT13 from the Super mod's rows\n\n" + ", ".join(f"{k}: {v}" for k, v in why.most_common()) + "\n\n"
        + "\n".join(f"- {r}" for r in report) + "\n", encoding="utf-8")
    for code, encs in list(hand.items()):        # STATES: append the marker rows, point the grants (action 88) at them
        if code.startswith("_"):
            continue
        blob = json.dumps(encs) + json.dumps(hand.get("_hidden", {}).get(code, []))
        for n, row in STATE_ROWS.items():
            if f"__STATE{n}__" in blob:
                hidden = hand.setdefault("_hidden", {}).setdefault(code, [])
                idx = len([a for a in json.loads(specs[code].read_text(encoding="utf-8"))["abilities"] if not a.get("_hidden")]) + len(hidden)
                hidden.append(row)
                fix = lambda o: {k: fix(v) for k, v in o.items()} if isinstance(o, dict) else [fix(v) for v in o] if isinstance(o, list) else (idx if o == f"__STATE{n}__" else o)
                hand[code] = encs = fix(encs)
                hand["_hidden"][code] = fix(hidden)
    for code in hand.pop("_g_guard", []):       # G guardians: back to the G zone face up after the battle (gguard_test shape)
        hand.setdefault("_hidden", {}).setdefault(code, []).append(G_GUARD_RETURN)
    # written after the STATES / G guardian passes (2026-11-17: written before them, their changes were lost)
    (HERE / "super_hand.json").write_text(json.dumps(__import__("author_kw").fix_hand(hand), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(", ".join(f"{k}: {v}" for k, v in why.most_common()), f"| {len(hand) - ('_hidden' in hand)} cards with drafts")


if __name__ == "__main__":
    main()
