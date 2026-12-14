"""Hand encodings for G-FC04 Generation Stride (Mar 2015) in mod vintage_g_fc04 (built for vgsim testing, not installed).
Drafts from the DD2 Super mod's rows come from super_hand.json (import_super.py); entries here win over them. Same format as sets/bt17/_data/hand_encodings.py (its helpers are in encode_lib.py); apply_hand.py writes
these into the specs, the printed texts stay. G-TD02/001 and G-TD03/001 use their OLD printed text (make_specs.OLD_TEXT).

Facts used (show_rows.py, 2026-11-12): Stride = kind 8 row with cost 0x3001b (DZ-BT06/005#0, on the "(cannot be in your main
deck)" paragraph; the Stride paragraph itself has no row, as on retail DZ-BT06/005). Generation Break = header keyword 15 (GB1) /
16 (GB2) (D-SS03/006#0, D-SS03/001#0), counted by the game on face-up G units on VC + G zone. Event 186 your G unit strides
during your turn (DZ-BT06/FFR17#1), 14 this unit's attack hits a vanguard, 12 attacks a vanguard, 41 boosts a vanguard,
26 intercepts, 100 is attacked (EB01/034#1), 1 placed on VC, 2 placed on RC, 330 forerunner. Deck zone 0x5007f after action 174
= same name as the unit chosen before (BT08/028#1); 0x5001f / 0x1001f = same name as the card chosen in select 0 (BT09/010#1);
zone low 0x82 = other than this card + the same name as it (exe oracle zonelows; DZ-BT02/061#0 uses 0x30082).
Zone low 0xE2 (ours, engine 10.6.143 approxfix.c) = the same name as one of your units (VC, Legion mate, RC). CONT grant of a row to units = action 18, amount = row
(DZ-LBT01/001#0). Select grade compare 1 >=, 2 <=, 5 =; filter 3 = different name from card id V, 19 = grade <= V.
"""
import json
from pathlib import Path

from encode_lib import *  # noqa: F401,F403

GEAR_CHRONICLE, NEO_NECTAR = 19, 25
KNIGHT_OF_TWIN_SWORD = 31026            # G-TD02/006 (this mod)
BOOSTED = ("DZ-BT08/070#1:steps[0].conditions[0]", NOF)                 # this unit is boosted (its name filter cleared)
STRIDE_TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0},
               "_note": "the Stride rule's text; its row (kind 8, cost 0x3001b, DZ-BT06/005#0) is on paragraph #0, as on retail DZ-BT06/005",
               "_close": "exact: Stride works from the #0 row (engine gunits.c, user-confirmed 2026-10-30 on G-TD01/001)"}


def gb(n, enc):
    enc = merge(enc)
    enc.setdefault("set", {})["keyword"] = 14 + n
    enc["_note"] = enc.get("_note", "") + f"; Generation Break {n} = keyword {14 + n}"
    return enc


def vc_attack_vg(amount):
    return {"from": ATTACK_VG, "set": {"steps[0].effects[0].amount": amount},
            "_note": f"BT04/018#1 (VC: attacks a vanguard, +N until end of that battle), +{amount}"}


def rc_gb1_attack(amount=3000):
    return gb(1, {"from": ATTACK_VG, "set": {"circle": 2, "steps[0].effects[0].amount": amount},
                  "_note": f"BT04/018#1 on RC: attacks a vanguard, +{amount} until end of that battle"})


INTERCEPT = {"from": "BT02/056#0", "clear": ["steps[0].conditions[0]"],
             "_note": "BT02/056#0 (intercepts: shield +5000 until end of that battle) without its clan-vanguard condition"}
ATTACKED = {"from": "EB01/034#1", "clear": ["steps[0].conditions[0]"], "set": {"circle_count": 2, "circle": "0x20001"},
            "_note": "EB01/034#1 (event 100 this unit is attacked, +5000 until end of that battle) on VC and RC, no boost condition"}
BOOST4 = gb(1, {"from": "BT05/056#0", "clear": ["steps[0].conditions[0]"],
                "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                "_note": "BT05/056#0 (RC: boosts a vanguard, event 41: the boosted unit +4000 until end of that battle) without "
                         "its clan filter and hand condition"})
SENTINEL = {"from": "BT01/011#0", "_note": "Sentinel (BT01/011#0)"}
FORERUNNER = {"from": "BT09/028#0", "_note": "Forerunner (BT09/028#0, event 330)"}
OPP_G2 = {"steps[0].selects[0].zone": "0x30011", "steps[0].selects[0].grade": 2, "steps[0].selects[0].grade_compare": 2}   # low 0x11 = opponent's + grade (0x0e never reads the grade, exe check)


def same_name_call(event, circle, cost=(), conds=(), sel_zone="0x30001", plus=None, what=""):
    """Choose one of your rear-guards, search the deck for up to one card with the same name, call it to RC, shuffle
    (BT08/028#1's two steps: select + action 174, then deck zone 0x5007f + call + shuffle); plus = that unit +N EOT."""
    enc = {"from": "BT08/028#1", "clear": [] if conds else ["steps[0].conditions[0]"],
           "set": {"kind": 2, **at("steps[0].selects[0]", zone=sel_zone, **NOF)},
           "_note": f"BT08/028#1 (choose a rear-guard, same-name deck search, call, shuffle) on event {event}: {what}"}
    if plus:
        # 0x1f0000 = the card the effect just before called (check_refs), so the power goes between the call and the shuffle
        ent(enc, "steps[1].effects[1]", CHOSEN_POWER, target="0x1f0000", amount=plus, duration=1)
        ent(enc, "steps[1].effects[2]", SHUFFLE, target=1)
        enc["_note"] += f", the called unit +{plus} until end of turn"
    if cost:
        enc["set"].update(MAY)
    return with_header(enc, event=event, circle=circle, cost=cost, conds=conds)


def deck_grade_call(event, circle, grade, cost=(), conds=(), filt=None, what=""):
    return deck_call_on(event, list(cost), filt, what, circle=circle, number="0x10002", place=0, grade=grade, conds=conds)



def _super():
    """import_super.py's drafts: {code: {paragraph: encoding}}"""
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    return {code: {int(i): e for i, e in encs.items()} for code, encs in data.items() if not code.startswith("_")}


def _super_hidden():
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    return data.get("_hidden", {})


def _g_units():
    """every G unit's paragraph #0 gets the kind-8 Stride row DZ-BT06/005#0 (engine gunits.c). When #0 is the "(This card
    cannot be in your main deck)" line (trial-deck layout, G-TD01..03), the Stride paragraph #1 gets STRIDE_TEXT."""
    out = {}
    for p in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        if spec["stats"]["type"] == 22 and not spec["abilities"][0]["text"].startswith(("[G Guardian]", "{i:60}")):   # G guardians: no Stride
            enc = out[spec["code"]] = {0: {"from": "DZ-BT06/005#0", "_note": "Stride (kind 8, cost 0x3001b), on paragraph #0"}}
            if "main deck" in spec["abilities"][0]["text"]:
                enc[1] = STRIDE_TEXT
    return out


STRIDE_GRADE = {"from": "DZ-SS02/009#0", "_note": "retail Masquerade Bunny's CONT hand row (action 206 amount 3: discarded as a grade 3 "
                                                  "while paying for Stride): a grade 1 with grade +2 counts as grade 3, the same",
                "_close": "exact: grade 1 + 2 = the retail row's 'as a grade 3'"}
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT01/040 (template constant)


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


OWN = {}


def _auto_legion():
    """every printed Legion ACT ({ACT}{{VC}}:{i:5N} "Mate" ...): legion_act with the mate found by name (a vintage card of the
    game / installed mods, else a G-era spec); the Super rows use their own actions 460 / 821 and condition 392"""
    import pickle
    import re as _re
    here = Path(__file__).resolve().parent
    by_name = {}
    for p in sorted(here.parents[1].glob("g_*/cards/*/*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        by_name.setdefault(s["name"], s["id"])
    import sys as _sys
    if str(here.parents[2] / "tools") not in _sys.path:          # the pickle holds vgsim classes
        _sys.path.insert(0, str(here.parents[2] / "tools"))
    db = pickle.load(open(here.parents[2] / "tools" / "vgsim" / "cache" / "carddb.pkl", "rb"))
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.reg == 2:
            by_name.setdefault(c.name, c.id)
    out = {}
    for p in (here.parent / "cards").glob("*/*.json"):
        spec = json.loads(p.read_text(encoding="utf-8"))
        for i, a in enumerate(spec["abilities"]):
            m = _re.match(r'\{ACT\}\{\{VC\}\}:\{i:5\d\} ((?:"[^"]+"(?: or )?)+)', a.get("text", ""))
            names = _re.findall(r'"([^"]+)"', m.group(1)) if m else []
            if names and all(n in by_name for n in names) and len(names) <= 2:        # one mate, or "A" or "B"
                out.setdefault(spec["code"], {})[i] = legion_act([by_name[n] for n in names], names)
    return out


def _with_remaps(own):
    """OWN entries starting from a flagged Super row get the importer's remaps (name parts, card ids) under their own sets"""
    data = json.loads((Path(__file__).resolve().parent / "super_hand.json").read_text(encoding="utf-8"))
    flagged = {**data.get("_flagged", {})}
    for encs in data.values():
        if isinstance(encs, dict):
            for e in encs.values():
                if isinstance(e, dict) and str(e.get("from", "")).startswith("super:"):
                    flagged.setdefault(e["from"][6:], e.get("set", {}))
    out = {}
    for code, encs in own.items():
        out[code] = {}
        for i, e in encs.items():
            key = str(e.get("from", ""))[6:] if str(e.get("from", "")).startswith("super:") else None
            if key in flagged:
                s = {**flagged[key], **e.get("set", {})}
                clear = list(e.get("clear", [])) + list(s.pop("__clear__", []))   # the importer's DELETE rule
                out[code][i] = {**e, "set": s, **({"clear": clear} if clear else {})}
            else:
                out[code][i] = e
    return out


# 2026-11-21 gfix-sets-a: LB4 enablers work by card id in the engine (bt17.c g_bt17_lb_ids, shipped 10.6.150 / 10.6.158) and
# vgsim (LB4_ENABLERS_150 / _158); the row itself only carries the text
LB4_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0},
           "_note": "LB4 enabler by card id: engine bt17.c g_bt17_lb_ids + vgsim LB4_ENABLERS (the row is a text row)",
           "_close": "exact (bt17.c g_bt17_lb_ids by card id)"}
# (G-BT01's LB4 enablers G-BT01/059 / 088 removed: template leftover, FC04's 059 / 088 are other cards; c3-builder-b 2026-11-26)

# 007 #1 Blazing Dragon (c3-builder-b 2026-11-27): their 808 sv 15 count 3 "if three or more units were retired" -> cond 1082
# (ALL cards this resolution retired) count 3, as G-BT10/001 / G-FC03/010
OWN["G-FC04/007"] = {1: {"from": "super:15977#1",
                         "set": {"steps[1].conditions[0].kind": 1082, "steps[1].conditions[0].zone": 0,
                                 "steps[1].conditions[0].subject_value": 0, "steps[1].conditions[0].count": 3,
                                 "steps[1].conditions[0].count_compare": 1},
                         "_note": "Super row 15977#1 (VC GB8, attacks a vanguard: retire all opponent's RGs, your RGs +10000 EOT; "
                                  "3+ retired (1082) -> +10000 / crit +1 EOT)",
                         "_close": "exact (1082, G test engine, G-BT10/001 shape)"}}
# g-gaps 2026-11-30 (helper h-misc, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_fc04_20261129.py;
# report bench_ggaps/rows/g_fc04_g_fighters_collection_2017_report.md). Mandala 010's hidden row: HIDDEN below.
import g_gaps_rows as _GH   # noqa: E402
_GH_SKIP = set()
_GH_ONLY = ''
for _c, _e in _GH.ROWS.items():
    if _GH_ONLY and not _c.startswith(_GH_ONLY):
        continue
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GH_SKIP})
for _t, _b in getattr(_GH, "TWINS", {}).items():
    if _b in _GH.ROWS and (not _GH_ONLY or _b.startswith(_GH_ONLY)):
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GH.ROWS[_b].items() if f"{_b}#{_i}" not in _GH_SKIP})

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()
HIDDEN["G-FC04/010"] = list(_GH.HIDDEN["G-FC04/010"])   # g-gaps h-misc: Mandala's granted row 2 (after #0 / #1)
# 021 Last Twister Dragon (c3-builder-b 2026-11-27): granted #2 schedules row #3 (end of that battle), which the importer
# left out (their 905 amount2 -13 = "to the RC of the unit that attacked", a place mode) -> check_refs failed. Row #3 from
# their 15991#3 without the 905: look at 4, call one (up to 1) to RC, "if the called unit has the wave ability" = filter 8 =
# 48 (Wave keyword, notes/sets/g_keywords_basics.md) on the called unit (0x6b), it and this unit +5000 EOT, shuffle
HIDDEN.setdefault("G-FC04/021", [])
while len(HIDDEN["G-FC04/021"]) < 1:
    HIDDEN["G-FC04/021"].append(None)
HIDDEN["G-FC04/021"][1:2] = [{"from": "super:15991#3", "clear": ["steps[0].effects[1]"],
                              "set": {"steps[2].conditions[0].filter": 8, "steps[2].conditions[0].filter_value": 48},
                              "_note": "Super hidden row 15991#3 (end of that battle: look at 4, call 1, Wave -> +5000 x2, shuffle)",
                              "_close": "INEXACT: called to any RC the player picks, not 'the RC of the unit that attacked' "
                                        "(their 905 place mode: no piece)"}]
STATS = {}

# ---- 2026-12-11 spec-move: rows that 2026-12-07/08 sessions (the F4 rules / F6 flow pieces, the text_row_gate cost-only fix, the gc-grant review stage_gc_grant.py) wrote into the SPECS only, so a FULL run_set
# (apply_preview / apply_same_shape / apply_hand) undid them (G-BT06, G-CHB01, G-EB02 on 2026-12-11). Copied as they are from
# the specs that 1.8.54-T shipped (fix_card.py --parity: same), so a full rebuild gives the same rows. Fix these rows HERE.
HAND.setdefault("G-FC04/008", {})[1] = {'from': 'super:15978#1',
 'set': {'keyword': 29,
         'active_value': 8,
         'steps[0].conditions[0].kind': 0,
         'steps[0].conditions[0].count': 0,
         'steps[0].conditions[0].count_compare': 0,
         'triggers[0].event': 466,
         'triggers[0].grade': 0,
         'triggers[0].filters': 1,
         'triggers[0].filter': 908,
         'triggers[0].filter_value': 512},
 '_note': "Retail event 466 'your opponent's unit moves to GC' (guardian placed events sub_140315fd0: fired per guardian with "
          'fire_event 0x140316119 to the OTHER player, r15w = 0x140126e60(owner); no source, so the trigger filters test the '
          'guardian, as DZ-SS11/009 #2) + gc1.c trigger filter 908 mask 0x200 = its previous position (+0x12) is 9 (hand): G '
          'guardians (18), interceptors (2-6) and calls from the deck (8) do not count. GB8 = keyword 29 + active_value 8 (as '
          "G-FC04/001 #1). Retail alternative cost layout in step 0 (0x10012, CB1 option 0 / SB1 option 1) + the card's "
          "'choices' row; your opponent chooses two from their hand and discards (select 0x40018 number 0x20001 chooser 1 + "
          'action 27, retail BT01/035 #1)',
 '_close': 'exact (checked by the tools, not seen in game)'}
HAND.setdefault("G-FC04/017", {})[1] = {'from': 'super:15987#1',
 'set': {'keyword': 29,
         'active_value': 8,
         'steps[0].conditions[0].kind': 0,
         'steps[0].conditions[0].count': 0,
         'steps[0].conditions[0].count_compare': 0,
         'steps[0].effects[2].action': 1988},
 '_note': 'Super row 15987#1: AUTO VC GB8 (header keyword 29, active value 8, as G-FC04/006 #1), this unit attacks a vanguard '
          '(12). Step 0: up to five soul cards (0x80001, number 0x50002 = up to 5 + call, chooser 256), called to separate RC '
          '(4); every unit this ability called (0x6b0000) +5000 and gx_cardmods.c 1988 (status 633 = race 2 Abyss Dragon, read '
          'in the query criteria hook 0x14011cb70 for criterion 7) until end of turn. Step 1: hidden #2 granted until end of '
          'that battle (18, duration 2) = 918 +10000 per Abyss Dragon (filter 7 = 2) on your RC (cond zone 0x30001)',
 '_close': 'exact for card queries (selects, costs, conditions, 918 counts); shortcut: a trigger / history filter (record pair '
           '0x1400b1e20) does not see the given race. Checked by the tools, not seen in game'}
HAND.setdefault("G-FC04/018", {})[1] = {'from': 'super:15988#1',
 'clear': ['steps[0].conditions[0]'],
 'set': {'keyword': 29, 'active_value': 8, 'steps[0].effects[0].action': 1994, 'steps[0].effects[0].amount2': 0},
 '_note': "2026-12-07 F6 flow (Super 15988#1's frame): VC ACT 1/turn, GB8 = header keyword 29 + active value 8 (import_super's "
          'GB mapping), cost CB1 + SB1 + bind the top eight of your deck face up (cost 9 x8 on 0x190001). gx_flow.c 1994: this '
          'turn, when the battle phase ends (FightBattlePhase vtable slot 36, 0x1400cd090, writes phase 6), the next phase is '
          'the main phase (4) once, so a main phase and a battle phase follow, then the end phase. 88 grants hidden row #2 '
          "(Super 15988#2: VC AUTO 'beginning of your main phase' (58): {STAND} this unit (17), drive -1 (23) until end of "
          'turn) until end of turn; 58 fires again in the new main phase (FightMainPhase state, fire 0x1400dc377).',
 '_close': "INEXACT (shortcut): the second battle phase does not fire 'at the beginning of your battle phase' (38) when the "
           'first one had a battle (the exe fires it only for battle number 1, 0x1400d4cc6). Checked by the tools, not seen in '
           'game'}
HAND.setdefault("G-FC04/028", {})[1] = {'from': 'BT01/073#0',
 'set': {'kind': 2,
         'circle_count': 0,
         'circle': 0,
         'triggers[0].join': 1,
         'triggers[0].event': 6,
         'keyword': 15,
         'flags': 65536,
         'steps': 2,
         'steps[0].costs_count': 1,
         'steps[0].costs[0].zone': '0x470003',
         'steps[0].costs[0].filters': 1,
         'steps[0].costs[0].filter': 919,
         'steps[0].costs[0].filter_value': 0,
         'steps[0].costs[0].cost': 65564,
         'steps[0].selects_count': 1,
         'steps[0].selects[0].zone': '0x30009',
         'steps[0].selects[0].grade': 1,
         'steps[0].selects[0].grade_compare': 2,
         'steps[0].selects[0].number': 131073,
         'steps[0].selects[0].chooser': 256,
         'steps[0].effects_count': 1,
         'steps[0].effects[0].target': '0x1b0000',
         'steps[0].effects[0].action': 176,
         'steps[1].conditions_count': 1,
         'steps[1].conditions[0].kind': 1094,
         'steps[1].conditions[0].count': 4098,
         'steps[1].conditions[0].count_compare': 1,
         'steps[1].effects_count': 1,
         'steps[1].effects[0].target': 1,
         'steps[1].effects[0].action': 5,
         'steps[1].effects[0].amount': 1},
 '_note': 'F4 rules 2026-12-07 (by hand): G guardian AUTO GB1 (keyword 15), placed on GC (6), may pay a face-down G guardian '
          'face up (G-FC04/030 #1 shape). Step 0: up to two of your grade <= 1 rear-guards (0x30009 grade 1 compare 2) move to '
          "GC (176 FightActMoveGuardian, retail D-BT09/049). Step 1: gc1.c 1094 = this ability's results of type 0x10 >= 2 "
          "(0x10 = what FightActMoveGuardian writes: retail condition 111 'could not move any units' = NOT type 16, "
          'D-BT06/015) -> draw',
 '_close': 'exact if FightActMoveGuardian writes one result per moved card (INFERRED, as the other act writers). Checked by '
           'the tools, not seen in game'}
HAND.setdefault("G-FC04/036", {})[1] = {'from': 'D-BT05/039#1',
 'set': {'keyword': 0},
 '_fallback': True,
 '_note': "text only (2026-12-07 text_row_gate cost-only fix): it was super:16120#1 with its grant cleared, so it paid 'turn a "
          "face down G guardian face up' for nothing. The effect gives the vanguard an AUTO from the GC (action 88). A G "
          "guardian's 88 grant dies once the guardian leaves the GC (replay 165938 Kundalini G-FC03/047; vgsim "
          "Engine.grant_alive), and guardians leave before the close step's 417 (PR/0316 Bellog's same row checked in vgsim: "
          'dead). Retail never grants from the GC to another unit',
 '_close': 'INEXACT: text only (a GC -> vanguard grant cannot fire in game; parked)'}
HAND.setdefault("G-FC04/046", {})[1] = {'from': 'BT01/073#0',
 'set': {'kind': 2,
         'circle_count': 0,
         'circle': 0,
         'triggers[0].join': 1,
         'triggers[0].event': 6,
         'keyword': 15,
         'flags': 65536,
         'steps': 3,
         'steps[0].conditions_count': 1,
         'steps[0].conditions[0].kind': 254,
         'steps[0].conditions[0].zone': '0x20000e',
         'steps[0].effects_count': 0,
         'steps[0].costs_count': 1,
         'steps[0].costs[0].zone': '0x470003',
         'steps[0].costs[0].filters': 1,
         'steps[0].costs[0].filter': 919,
         'steps[0].costs[0].filter_value': 0,
         'steps[0].costs[0].cost': 65564,
         'steps[1].selects_count': 1,
         'steps[1].selects[0].zone': '0x30018',
         'steps[1].selects[0].filters': 1,
         'steps[1].selects[0].filter': 912,
         'steps[1].selects[0].filter_value': 0,
         'steps[1].selects[0].number': 131073,
         'steps[1].selects[0].chooser': 257,
         'steps[1].effects_count': 1,
         'steps[1].effects[0].target': '0x1b0000',
         'steps[1].effects[0].action': 94,
         'steps[2].conditions_count': 1,
         'steps[2].conditions[0].kind': 7,
         'steps[2].conditions[0].zone': '0x1b0000',
         'steps[2].conditions[0].count': 2,
         'steps[2].conditions[0].count_compare': 4,
         'steps[2].selects_count': 1,
         'steps[2].selects[0].zone': '0x70003',
         'steps[2].selects[0].number': 65537,
         'steps[2].effects_count': 3,
         'steps[2].effects[0].target': 1,
         'steps[2].effects[0].action': 5,
         'steps[2].effects[0].amount': 1,
         'steps[2].effects[1].target': '0x1b0000',
         'steps[2].effects[1].action': 6,
         'steps[2].effects[2].target': 1,
         'steps[2].effects[2].action': 7,
         'steps[2].effects[2].amount': 1},
 '_note': 'F4 rules 2026-12-07 (by hand): G guardian AUTO GB1, placed on GC (6) while the attacker is on VC (kind 254 on '
          "0x20000E: zone high 0x20 = the battle's attacker with no query; G-BT14/028 #1 shape), may pay a face-down G "
          'guardian face up. Step 1: the opponent chooses up to two of their {STAND} rear-guards (0x30018 + chooser 257 = 1 '
          'opponent | 256 up to, retail BT03/002 / DZ-BT07/039; gc1.c filter 912 = 0 standing) and they are rested (94). Step '
          "2: fewer than two chosen (kind 7 on 0x1B < 2) -> draw, CC1 (select 0x70003 + 6) and SC1 (7): '{CC:1}/{SC:1}' = "
          'both, as retail D-BT01/020 #1',
 'clear': ['steps[0].effects[0]'],
 '_close': "INEXACT: the opponent picks up to two STANDING rear-guards to rest; resting fewer than two (or none) = 'did not "
           "rest two' (the text's 'choose two, may rest them' as one pick). Checked by the tools, not seen in game"}
HAND.setdefault("G-FC04/047", {})[1] = {'from': 'D-BT05/039#1',
 'set': {'keyword': 0},
 '_fallback': True,
 '_note': "text only (2026-12-07 night gc-grant review): it was super:16131#1; its effect gives the guardians' 'retired from "
          "GC -> draw' with action 88 from the GC: a G guardian's / guardian's action-88 grant to another unit dies once the "
          'guardian leaves the GC (replay 165938 Kundalini G-FC03/047; vgsim Engine.grant_alive) and guardians leave at the '
          'retire stage; retail never grants from the GC to another unit (all GC grants target the guardian itself, '
          'DZ-BT06/048)',
 '_close': 'INEXACT: text only (a GC -> other unit grant cannot fire in game; parked)'}
