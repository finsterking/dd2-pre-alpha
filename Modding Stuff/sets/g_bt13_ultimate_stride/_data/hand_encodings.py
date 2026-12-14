"""Hand encodings for G-BT13 Generation Stride (Mar 2015) in mod vintage_g_bt13 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT13/040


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
# (G-BT01's LB4 enabler line for its 059 / 088 removed)
HIDDEN_OWN = {}
TEXT_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0}}

# --- G-BT13 hand rows (c3-builder-a-2, 2026-11-28) -----------------------------------------------------------------------
# Ultimate Stride (001 / 002 #0, commander's recipe): template Stride row (DZ-BT06/005#0) with cost = discard 1 card with the
# vanguard's name from hand (0x4002E: high 0x4 hand, low 0x2E same name as your vanguard) and the gate "3+ face-up cards in your
# G zone" as step-0 condition 0 (kind 7, zone 0x470002, count 3, cmp 1), read by gunits.c GU_ULTIMATE / vgsim _ult_withheld.
for _c in ("G-BT13/001", "G-BT13/002"):
    OWN.setdefault(_c, {})[0] = {"from": "DZ-BT06/005#0",
        "set": {"steps[0].costs[0].zone": "0x4002E", "steps[0].costs[0].cost": "0x10003", "steps[0].conditions_count": 1,   # discard 1 (D-BT01/029#0 0x10003)
                **at("steps[0].conditions[0]", kind=7, zone="0x470002", count=3, count_compare=1)},
        "_note": "Ultimate Stride: kind 8, cost discard 1 with the vanguard's name (0x4002E), gate 3+ face-up G zone cards (GU_ULTIMATE)",
        "_close": "exact: the gate and cost here; 'when it returns to the G zone, remove your G zone' = the hidden REMOVE_GZONE "
                  "row (event 1955 on circle 23 + action 164 on 0x470001; g-gaps 2026-11-29)"}
# g-gaps 2026-11-29 (tools/mod_pipeline/zeroth_rows.py, forced tests vgsim test_g_gaps_zeroth*_20261129): every Zeroth Dragon's
# hidden "remove your G zone" marker row; 002 Megiddo #1 (CB2, up to five from hand or drop to separate RC, +5000 and the granted
# exchange AUTO = hidden row 2). 001 Drachma #1 (forced ride) still needs its engine piece.
import sys as _sys_z
_sys_z.path.append(str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
import zeroth_rows as _Z   # noqa: E402
_meg = _Z.megiddo(1)
OWN.setdefault("G-BT13/002", {})[1] = {**_meg[0], "_close": "exact (zone high 0x33 hand + drop; forced test Megiddo)"}
HIDDEN_OWN["G-BT13/001"] = [{**_Z.REMOVE_GZONE, "_marker": True}]
HIDDEN_OWN["G-BT13/002"] = [None, None, _meg[1], {**_Z.REMOVE_GZONE, "_marker": True}]
# 016 #0 (S10 copies it): '"Liberator" or "Garmore"' as one trigger filter pair with join 2 is ANDed by the exe (EXE-TFILT,
# trigger filters ANDed): keep the "Liberator" name part only (Garmore Excel itself is a Liberator)
OWN.setdefault("G-BT13/016", {})[0] = {"from": "super:17058#0",
    "set": {"triggers[0].filter": 2, "triggers[0].filter_value": 193, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
            "steps[1].selects[0].filter_value": 193},
    "_note": "Super row 17058#0: your G unit with Liberator in its name strides -> look at 3, call up to 2 Liberators",
    "_close": "INEXACT: a G unit named Garmore but not Liberator does not trigger it (the exe ANDs a second trigger filter)"}
# 015 / 017-020 / 023 / 027 #0 (errata'd Heal triggers, printed text): 'when this card is discarded for the cost of calling a
# G guardian' = event 1963 (gc1.c G guardian package), any G guardian (the text names none: no trigger filter), with the
# importer's condition remap as on G-FC04/049 #1
for _n, _k in (("015", "17057"), ("017", "17059"), ("018", "17060"), ("019", "17061"), ("020", "17062"), ("023", "17065"),
               ("027", "17069")):
    OWN.setdefault(f"G-BT13/{_n}", {})[0] = {"from": f"super:{_k}#0",
        "set": {"triggers[0].event": 1963, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                **{f"steps[0].conditions[0].{f}": 0 for f in ("kind", "count", "count_compare", "subject", "subject_value")}},
        "_note": f"Super row {_k}#0 on event 1963 (discarded for a G guardian's call cost), no name filter",
        "_close": "exact (event 1963, gc1.c G guardian package)"}

# g-gaps 2026-11-29 (helper h-bt13): hand rows proven by forced tests (vgsim tests/test_g_gaps_bt13_20261129.py; report in
# bench_ggaps/rows/g_bt13_ultimate_stride_report.md). 059#1 Ruhiel is NOT proven (its draw never fired in vgsim): left out.
import g_gaps_rows as _GG   # noqa: E402
_GG_UNPROVEN = {"G-BT13/059#1"}
for _c, _e in _GG.ROWS.items():
    for _i, _r in _e.items():
        if f"{_c}#{_i}" not in _GG_UNPROVEN:
            OWN.setdefault(_c, {})[_i] = _r
for _c, _h in _GG.HIDDEN.items():               # the helper's hidden lists start after the printed rows (043: row 2)
    HIDDEN_OWN[_c] = [None] * (1 + max(_GG.ROWS[_c])) + list(_h)

# g-gaps 2026-11-29: Genma's hidden row 3 ("the called unit returns to your hand at the end of that turn", scheduled by #1's
# action 65). The Super's row targets 0x21 "this unit": vgsim holds the delayed row on Genma itself (VC) and returned the
# vanguard -> "no vanguard" crashes (0.1.3 fights, 311). In game the working row is BT09/022#1's with action 28 on 0x6B (the
# units this ability called; 0x87 left them on RC, user 2026-11-04 on BT14/014).
for _c in ("G-BT13/010", "G-BT13/S06"):
    HIDDEN_OWN[_c] = [None, None, None, {"from": "BT09/022#1", "set": {"steps[0].effects[0].action": 28,
                                                                       "steps[0].effects[0].target": "0x6b0000"},
                                         "_note": "hidden row 3, scheduled by #1 (65): the called unit back to hand at the end of the turn"}]
# the same shape on 085 Ikkaku #2 / 087 Instant Swapper #1 ("the called unit goes to the bottom of your deck at the end of the
# turn", 41): 0.1.3 fights still had 11 "no vanguard" crashes from them
for _c, _r in (("G-BT13/085", 2), ("G-BT13/087", 1)):
    HIDDEN_OWN[_c] = [None] * _r + [{"from": "BT09/022#1", "set": {"steps[0].effects[0].action": 41,
                                                                  "steps[0].effects[0].target": "0x6b0000"},
                                     "_note": f"hidden row {_r}, scheduled by the printed row (65): the called unit to the bottom of "
                                              "your deck at the end of the turn"}]

# g-gaps 2026-11-30 (helper h-misc, lead g-gaps-4): hand rows proven by forced tests (vgsim tests/test_g_gaps_extra4_20261129.py;
# report bench_ggaps/rows/extra_g_gaps4_report.md). 075#1 P6 (966); 003#2 held: vgsim CONT 918 stat 23 gap.
import g_gaps_extra4_rows as _GH   # noqa: E402
_GH_SKIP = set()   # g-gaps-7 2026-11-30: 003#2 proven (vgsim CONT 918 now takes stat 23 as gc1.c; retail CONT action 23 x14)
_GH_ONLY = 'G-BT13/'
for _c, _e in _GH.ROWS.items():
    if _GH_ONLY and not _c.startswith(_GH_ONLY):
        continue
    OWN.setdefault(_c, {}).update({_i: _r for _i, _r in _e.items() if f"{_c}#{_i}" not in _GH_SKIP})
for _t, _b in getattr(_GH, "TWINS", {}).items():
    if _b in _GH.ROWS and (not _GH_ONLY or _b.startswith(_GH_ONLY)):
        OWN.setdefault(_t, {}).update({_i: _r for _i, _r in _GH.ROWS[_b].items() if f"{_b}#{_i}" not in _GH_SKIP})

# g-gaps-5 2026-11-30: P2 alternative Stride cost rows (gc1.c 1972 / 623; module = bench_ggaps/rows/p2_rows.py, forced
# tests vgsim tests/test_g_gaps_p2_rows_20261130.py); the choice labels are in the card files (p2_rows.py --apply)
import g_gaps_p2_rows as _P2   # noqa: E402
for _c, _e in _P2.own("G-BT13/").items():
    OWN.setdefault(_c, {}).update(_e)
HIDDEN_OWN.update(_P2.hidden("G-BT13/"))

# g-gaps-8 2026-11-30: 094 #2 Laser Blackguard on event 445 + filter 907 0x100 (put into your deck from RC), step 0 = 022 #1's
# search with grade != 2 (forced test vgsim tests/test_g_gaps8_deck_from_rc_20261130.py). 046 #3 / 101 #1 come from
# super_hand.json (import_super.py maps their sub-event 22 since g-gaps-8).
import g_gaps8_rows as _G8   # noqa: E402
for _c, _e in _G8.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)

# g-gaps-9 2026-12-01: 077 #0 (retail 226 + filter 917), 078 #1 (retail 202 + filter 8 62), 079 #0 (gc1.c 915 + 0x103 + filter
# 907 VC) and 079's engorged marker row (forced tests vgsim tests/test_g_gaps9_timings_20261201.py)
import g_gaps9_rows as _G9   # noqa: E402
for _c, _e in _G9.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)
HIDDEN_OWN.update(_G9.HIDDEN)

HAND = {}
for src in (_super(), _auto_legion(), _g_units(), _with_remaps(OWN)):
    for code, encs in src.items():
        HAND.setdefault(code, {}).update(encs)

HIDDEN = _super_hidden()


def _merge_hidden(hidden):
    """HIDDEN_OWN into the Super hidden rows. Lists are indexed by ROW number (None = keep the Super row there); HIDDEN lists start
    after the printed abilities, so row r goes to index r - printed (a gap gets a text row); "_marker" rows go after everything."""
    printed = {}
    for sp in (Path(__file__).resolve().parent.parent / "cards").glob("*/*.json"):
        s_ = json.loads(sp.read_text(encoding="utf-8"))
        printed[s_["code"]] = sum(1 for a in s_["abilities"] if not a.get("_hidden"))
    for c, rows in HIDDEN_OWN.items():
        base = list(hidden.get(c, []))
        markers = [{k: v for k, v in x.items() if k != "_marker"} for x in rows if isinstance(x, dict) and x.get("_marker")]
        for r, row in enumerate(x for x in rows if not (isinstance(x, dict) and x.get("_marker"))):
            if row is None:
                continue
            j = r - printed[c]
            assert j >= 0, (c, r)
            while len(base) <= j:
                base.append(dict(TEXT_ROW, _note="placeholder row"))
            base[j] = row
        hidden[c] = base + markers


def _source_rows():
    """reprints of cards we already build (reprints.py): the source card's printed rows and hidden rows, as they are there"""
    import reprints as rp
    drop = ("text", "text_jp", "_hand", "_hidden")
    for num, (folder_, src_code) in rp.SOURCE.items():
        code_, src = f"{rp.SET}/{num}", rp.source_spec(num)
        printed_ = [a for a in src["abilities"] if not a.get("_hidden") and a.get("text")]
        rest = [a for a in src["abilities"] if a not in printed_]
        HAND[code_] = {}
        for i, a in enumerate(printed_):
            e = {k: v for k, v in a.items() if k not in drop}
            if not e.get("_placeholder"):
                e.pop("_todo", None)
            e["_source"] = f"{src_code} #{i} ({folder_})"
            HAND[code_][i] = e
        if rest:
            HIDDEN[code_] = [{**{k: v for k, v in a.items() if k not in drop}, "_source": f"{src_code} hidden ({folder_})"} for a in rest]
        else:
            HIDDEN.pop(code_, None)


_merge_hidden(HIDDEN)
_source_rows()
STATS = {}

# card-fixer 2026-12-03 (vgsim lead 2 grade-low guard): the exe reads a selector's grade / grade_compare only through some
# zone lows (zone_low_qualifiers 0x1400b5f50: 9, 0x11, 0x1B ...); with low 0 / 1 / 6 / 0xE the grade test is dropped.
# "call up to two grade 2 or less cards from among them" called any grade: looked cards with low 9 (retail D-BT02/045#0: 0x1a0009, compare 2)
HAND["G-BT13/078"][1] = {**HAND["G-BT13/078"][1], "set": {**HAND["G-BT13/078"][1].get("set", {}), "steps[1].selects[0].zone": "0x1a0009"}}

# parked-rows round 2026-12-07 (notes/handoffs/g_parked_20261207/sync_hand.py): rows as written to the card JSONs
HAND.setdefault('G-BT13/013', {})[1] = {'from': 'super:17055#1', 'set': {'triggers[0].filter': 2, 'triggers[0].filter_value': 450, 'steps[0].costs[0].zone': 1, 'steps[0].costs[0].filter_value': 450, 'steps[0].selects[0].zone': '0x2000e', 'steps[0].effects_count': 2, 'steps[0].effects[0].action': 203, 'steps[0].effects[0].amount': 11000, 'steps[0].effects[0].duration': 1, 'steps[0].effects[1].index': 1, 'steps[0].effects[1].target': '0x1b0000', 'steps[0].effects[1].action': 1992, 'steps[0].effects[1].duration': 1}, '_note': "Super row 17055#1 (their 1336): AUTO VC, optional cost SB1 of a 'Blue Wave' card (zone 1 + filter 2 = 450, as G-BT01/074), your G unit with 'Blue Wave' strides (186 + trigger filter 2, the G-BT06/005 / G-BT08/014 shape). Choose an opponent's vanguard (0x2000e): retail 203 = status 103 ChangeBasePower 11000 (base power 0x1401163a0 reads it with no card filter at 0x14011640c) + gx_cardmods.c 1992 = status 636 until end of turn: the status sum hook (0x1401128a0, dzbt10_e4.c) returns 0 for kinds 1 (power), 3 (boost) and 0x8d (attach) on its status list; kind 4 (Guard: the guardians' shield in its power, 0x1401173e0) still adds", '_close': "INEXACT (shortcut): 'original card name' = name part filter 2 (as every G row with event 186); a Legion vanguard keeps its mate's base power (0x1401163a0 adds it); a later base-power change by another effect wins. Checked by the tools, not seen in game"}
HAND.setdefault('G-BT13/S09', {})[1] = {'from': 'super:17055#1', 'set': {'triggers[0].filter': 2, 'triggers[0].filter_value': 450, 'steps[0].costs[0].zone': 1, 'steps[0].costs[0].filter_value': 450, 'steps[0].selects[0].zone': '0x2000e', 'steps[0].effects_count': 2, 'steps[0].effects[0].action': 203, 'steps[0].effects[0].amount': 11000, 'steps[0].effects[0].duration': 1, 'steps[0].effects[1].index': 1, 'steps[0].effects[1].target': '0x1b0000', 'steps[0].effects[1].action': 1992, 'steps[0].effects[1].duration': 1}, '_note': "Super row 17055#1 (their 1336): AUTO VC, optional cost SB1 of a 'Blue Wave' card (zone 1 + filter 2 = 450, as G-BT01/074), your G unit with 'Blue Wave' strides (186 + trigger filter 2, the G-BT06/005 / G-BT08/014 shape). Choose an opponent's vanguard (0x2000e): retail 203 = status 103 ChangeBasePower 11000 (base power 0x1401163a0 reads it with no card filter at 0x14011640c) + gx_cardmods.c 1992 = status 636 until end of turn: the status sum hook (0x1401128a0, dzbt10_e4.c) returns 0 for kinds 1 (power), 3 (boost) and 0x8d (attach) on its status list; kind 4 (Guard: the guardians' shield in its power, 0x1401173e0) still adds", '_close': "INEXACT (shortcut): 'original card name' = name part filter 2 (as every G row with event 186); a Legion vanguard keeps its mate's base power (0x1401163a0 adds it); a later base-power change by another effect wins. Checked by the tools, not seen in game"}

# 2026-12-09 (vgsim delayed-self-move): 089 Siren Fox #0 puts itself into soul as cost and calls up to 2 units, then at EOT
# returns 1 of them to hand and puts 1 on deck bottom. Replace stale action 65 on self with action 914 (remember select 0's
# called units -> filter 905) + action 909 slot 2 on self (approxfix free slot 2); #1 becomes an always-on event-35 row in soul/drop
# gated by condition 1069 count 2 (Gadriel BT13/048 shape), picking filter 905 units on RC.
HAND["G-BT13/089"][0] = {**HAND["G-BT13/089"][0],
                         "set": {**HAND["G-BT13/089"][0].get("set", {}),
                                 "steps[0].effects_count": 1,
                                 "steps[0].effects[0].action": 909, "steps[0].effects[0].target": "0x230000",
                                 "steps[0].effects[0].amount": 2,
                                 "steps[1].effects[2].action": 914, "steps[1].effects[2].target": 0,
                                 "steps[1].effects[2].amount": 0},
                         "_note": HAND["G-BT13/089"][0].get("_note", "") + "; 909 slot 2 on step 0 + 914 remember called on step 1 (Gadriel shape)",
                         "_close": "exact (action 914 + approxfix slot 2 + always-on event 35 row in soul/drop)"}
HIDDEN["G-BT13/089"][0] = {**HIDDEN["G-BT13/089"][0],
                           "set": {**HIDDEN["G-BT13/089"][0].get("set", {}),
                                   "kind": 2, "circle_count": 2, "circle": "0x90007",
                                   "triggers[0].event": 35, "triggers[0].scope": 2,
                                   "steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 1069,
                                   "steps[0].conditions[0].count": 2,
                                   "steps[0].selects[0].zone": "0x30001", "steps[0].selects[0].filter": 905,
                                   "steps[0].selects[0].filter_value": 0,
                                   "steps[1].selects[0].zone": "0x30001", "steps[1].selects[0].filter": 905,
                                   "steps[1].selects[0].filter_value": 0},
                           "_note": HIDDEN["G-BT13/089"][0].get("_note", "") + "; always-on soul/drop EOT row (cond 1069 slot 2, filter 905)",
                           "_close": "exact"}

# Preserve 2026-12-07/08 direct card fixes in hand_encodings (Drachma, Megiddo Heartblaze clear, High Flame filter, Ysaar/Naim Blademaster):
for _z in ("G-BT13/001", "G-BT13/002"):
    HAND[_z][0] = {**HAND[_z][0], "clear": ["steps[0].costs[1]", "steps[0].costs[2]"],
                   "_note": HAND[_z][0].get("_note", "") + " | 2026-12-08: clear Heartblaze costs[1..2] on DZ-BT06/005#0"}
HAND["G-BT13/001"][1] = {
    "from": "super:17043#1",
    "set": {"steps": 4, "steps[0].effects[0].action": 49, "steps[0].effects[0].target": "0xe000e", "steps[0].effects[0].amount": 0,
            "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x4000e", "steps[1].selects[0].number": "0x30001", "steps[1].selects[0].chooser": 1,
            "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 174,
            "steps[2].selects_count": 1, "steps[2].selects[0].zone": "0x3f0000", "steps[2].selects[0].number": "0x20001", "steps[2].selects[0].chooser": 1,
            "steps[2].effects_count": 1, "steps[2].effects[0].target": "0x1b0000", "steps[2].effects[0].action": 27,
            "steps[3].selects_count": 1, "steps[3].selects[0].zone": "0x3f0000", "steps[3].selects[0].number": "0x10001", "steps[3].selects[0].chooser": 1,
            "steps[3].selects[0].filters": 1, "steps[3].selects[0].filter": 913, "steps[3].selects[0].filter_value": 0,
            "steps[3].effects_count": 1, "steps[3].effects[0].target": "0x1b0000", "steps[3].effects[0].action": 132},
    "_note": "Super row 17043#1 (their 1328) from retail numbers: CB2; bind opponent's RGs (49 on 0xE000E); opponent picks 3 (174), discards 2 (27), rides 1 as {STAND} (132)",
    "_close": "INEXACT (shortcut): rear-guards are bound straight from RC (no 'retired' events); the old vanguard goes to soul by ride, not bind zone; with no hand card nothing is ridden"}
HAND["G-BT13/071"][1] = {
    "from": "super:17113#1",
    "set": {"keyword": 16, "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0,
            "steps[0].conditions[1].filter2_value": 534},
    "_note": "Super row 17113#1: Blazing Blademaster (part 534), GB2 -> keyword 16",
    "_close": "exact (Blademaster part 534, G test engine)"}
HAND["G-BT13/074"][1] = {
    "from": "super:17116#1",
    "set": {"keyword": 15, "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0,
            "steps[0].conditions[1].filter2_value": 534},
    "_note": "Super row 17116#1: Blazing Blademaster (part 534), GB1 -> keyword 15",
    "_close": "exact (Blademaster part 534, G test engine)"}
HAND["G-BT13/073"][1] = {
    **HAND["G-BT13/073"][1],
    "set": {**HAND["G-BT13/073"][1].get("set", {}), "steps[0].effects[0].replace": 2, "steps[0].effects[0].replace_value": 2},
    "_note": "Super mod row G-BT13/073#1: Overlord free Stride filter replace 2 = name part 2 (gc1.c FS_CARD_MARK)",
    "_close": "exact with the engine's free-Stride piece (only an 'Overlord' G unit's next Stride is free); checked by the tools, not seen in game"}

# 2026-12-11 user bug (1.8.54-T): Yasuie Gouma (G-BT10/008 #1) calls face-up "Yasuie" G units to RC, and they stayed there: the exe's
# end phase (FightEndPhase 0x1400dac20 state 3) unstrides only the VC G unit. Every Yasuie G unit (Gouma 008/S06, Tenma TCB02/004,
# S01 + BT10/S16, Genma BT13/010/S06) gets this hidden row LAST (no row index moves): retail D-BT13/067#1 (RC, end of your turn,
# this unit) with action 207 = gc1.c gc1_unstride_207_effect, a G unit off the VC -> its G zone face up (no 1946 GB tally).
# vgsim test_yasuie_gouma_home_20261211.
GUNIT_HOME = {"from": "D-BT13/067#1", "set": {"steps[0].effects[0].action": 207},
              "_note": "2026-12-11: retail D-BT13/067#1 (RC, end of your turn, this unit) with 207: a G unit on RC goes to the G zone "
                       "face up (gc1.c 207 off VC); the reminder text of Yasuie Gouma G-BT10/008 #1",
              "_close": "exact (checked by the tools: vgsim test_yasuie_gouma_home_20261211; not seen in game)"}
for _c in ('G-BT13/010', 'G-BT13/S06'):
    HIDDEN[_c] = list(HIDDEN.get(_c) or []) + [dict(GUNIT_HOME)]
