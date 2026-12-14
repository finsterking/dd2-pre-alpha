"""Hand encodings for G-BT14 Generation Stride (Mar 2015) in mod vintage_g_bt14 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-BT14/040


def on_legion(super_key, note):
    """a Super 'when this unit Legion' row (their event 499 + their marker filter) on our legion.c event 483, no trigger filter"""
    return {"from": f"super:{super_key}", "set": {"triggers[0].event": 483, "triggers[0].filters": 0, "triggers[0].filter": 0,
                                                 "triggers[0].filter_value": 0},
            "_note": f"Super mod row {super_key} on event 483 (this unit performed Legion, legion.c): {note}"}


OWN = {
    # c4-builder-y 2026-11-28: Super row 17600#1 fails check_refs (step 0 select 0 calls a card without choosing a circle, mode 0x1)
    "G-BT14/081": {1: {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True, "_note": "text only: Super row 17600#1 broken",
                       "_close": "INEXACT: text only (check_refs: step 0 select 0 calls a card without choosing a circle, mode 0x1)"}},
}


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

# g-gaps 2026-11-29 (tools/mod_pipeline/zeroth_rows.py, forced tests vgsim test_g_gaps_zeroth*_20261129): the Zeroth Dragons'
# hidden "when it returns to the G zone, remove your G zone" marker row (event 1955 on circle 23 + action 164 on 0x470001)
import sys as _sys_z
_sys_z.path.append(str(Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
import zeroth_rows as _Z   # noqa: E402
_ZMARK = {**_Z.REMOVE_GZONE, "_marker": True}
HIDDEN_OWN["G-BT14/002"] = [_ZMARK]            # Ultima: its #1 still needs piece T1 (trigger effects to all units)
# 2026-12-07 (g-text-only): Ultima 002 / SR01 and Dust 003 / SR04 #0 were the plain Stride row (no Ultimate gate, grade-sum cost);
# now the Zeroth Dragons' Ultimate Stride row as on SR02 / SR03 / SR05 / SR06 (G-BT13's recipe)
for _c in ("G-BT14/002", "G-BT14/SR01", "G-BT14/003", "G-BT14/SR04"):
    OWN.setdefault(_c, {})[0] = {"from": "DZ-BT06/005#0",
        "set": {"steps[0].costs[0].zone": "0x4002E", "steps[0].costs[0].cost": "0x10003", "steps[0].conditions_count": 1,
                "steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002", "steps[0].conditions[0].count": 3,
                "steps[0].conditions[0].count_compare": 1},
        "_note": "Ultimate Stride: kind 8, cost discard 1 with the vanguard's name (0x4002E), gate 3+ face-up G zone cards (GU_ULTIMATE)",
        "_close": "exact: the gate and cost here; 'when it returns to the G zone, remove your G zone' = the hidden REMOVE_GZONE row"}
OWN.setdefault("G-BT14/003", {})[1] = {**_Z.DUST, "_close": "exact (203 / 197 / 300 / 205 on the opponent's units + 26; forced test Dust)"}
HIDDEN_OWN["G-BT14/003"] = [_ZMARK]

# g-gaps 2026-11-29 (helper h-bt14): hand rows proven by forced tests (vgsim tests/test_g_gaps_bt14_20261129.py; report in
# bench_ggaps/rows/g_bt14_divine_dragon_apocrypha_report.md). ROWS holds only proven rows; TWINS = SP prints taking the
# base card's row. 081#1 replaces the old text-only placeholder.
import g_gaps_rows as _GG   # noqa: E402
for _c, _e in _GG.ROWS.items():
    OWN.setdefault(_c, {}).update(_e)
for _t, _b in _GG.TWINS.items():
    if _b in _GG.ROWS:
        OWN.setdefault(_t, {}).update(_GG.ROWS[_b])

# g-gaps-5 2026-11-30: P2 alternative Stride cost rows (gc1.c 1972 / 623; module = bench_ggaps/rows/p2_rows.py, forced
# tests vgsim tests/test_g_gaps_p2_rows_20261130.py); the choice labels are in the card files (p2_rows.py --apply)
import g_gaps_p2_rows as _P2   # noqa: E402
for _c, _e in _P2.own("G-BT14/").items():
    OWN.setdefault(_c, {}).update(_e)
HIDDEN_OWN.update(_P2.hidden("G-BT14/"))

# g-gaps-5 2026-11-30 (Tristen in game: "played a g2 ZTB on VG and could not bind him"): the Super's event 1 + scope 1 =
# THIS unit placed on VC in our engine, so the RC ability never fired (vgsim hunt: never triggered). Event 119 = your other
# unit placed on VC, trigger filters kept (18 grade >= 2, 7 race 34 Zodiac Time Beast; retail PR/0083 uses 119 + filters).
OWN.setdefault("G-BT14/098", {})[1] = {"from": "super:17617#1", "set": {"triggers[0].event": 119},
    "_close": "exact (event 119 + filters; vgsim: g2 ZTB ride binds + searches, g2 non-ZTB / g1 ZTB nothing)"}

# g-gaps-6 2026-11-30 (never_fired list): the errata'd Heal triggers' "when this card is discarded for the cost of calling a
# G guardian" came from Super rows on THEIR event 446 + circle 22 + their action 832; the importer made that event 311 (start of
# the guard step, G zone holders only), so a hand card never heard it. G-BT13/015's proven row (Super 17057#0, same text) on
# event 1963 (gc1.c G guardian package); forced test vgsim tests/test_g_gaps6_heal_1963_20261130.py.
HEAL_1963 = {"from": "super:17057#0",
             "set": {"triggers[0].event": 1963, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                     **{f"steps[0].conditions[0].{f}": 0 for f in ("kind", "count", "count_compare", "subject", "subject_value")}},
             "_note": "G-BT13/015's row (Super 17057#0) on event 1963 (discarded for a G guardian's call cost), no name filter",
             "_close": "exact (event 1963, gc1.c G guardian package)"}
for _n in ("016", "018", "022", "023", "026", "027"):
    OWN.setdefault(f"G-BT14/{_n}", {})[0] = HEAL_1963

# g-gaps-6 2026-11-30: 077 #0 Bakuren "... binds it face down, and at the END OF THAT TURN, your opponent puts that card into
# his or her hand" kept the Super's action 25 = OUR end-of-battle delayed row (vgsim: the card came back after the next battle,
# 9 expired-effect invariants). 65 = end of that turn (081 Burai's row in g_gaps_rows.py: the same fix).
OWN.setdefault("G-BT14/077", {})[0] = {"from": "super:17596#0",
    "set": {"steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002", "steps[0].effects[1].action": 65, "steps[0].effects[1].target": "0x210000",
            "steps[0].selects[0].zone": "0x40018"},   # the opponent's hand (chooser 1 + 0xE = your own: see the chooser note below)
    "_note": "Super row 17596#0 (GB1 remap kept), its delayed 'end of that turn' on action 65 (was 25 = end of battle), the opponent's hand (0x40018)",
    "_close": "exact (65 amount 1 = hidden row 1 at end of turn; forced test test_g_gaps6_end_of_turn_20261130)"}
# retail BT05/019 Euryale shape: the end-of-turn row is held by THIS unit (a chosen card holds no status) and returns
# 0x4B000E = the opponent's cards bound by this ability (the Super row held it on the chosen card + target 0x2E: nothing came back)
HIDDEN_OWN["G-BT14/077"] = [None, {"from": "super:17596#1", "set": {"steps[0].effects[0].target": "0x4b000e"},
                                   "_note": "Super hidden row 17596#1: the opponent's cards bound by this ability -> hand (retail BT05/019 #1)",
                                   "_close": "exact (g-gaps-6 forced test)"}]

# G-BT14/060 Fuamnach: the Super row's circle 4 is front RC. Its ACT is used
# from hand; keep the Ritual rear-guard cost filter while moving the row to hand.
OWN.setdefault("G-BT14/060", {})[0] = {
    "from": "super:17579#0",
    "set": {"circle": 6, "steps[0].costs[1].filter": 8, "steps[0].costs[1].filter_value": 22},
    "_note": "Fuamnach ACT(Hand): circle 6; discard this card, rest a Ritual rear-guard, draw one",
}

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

# g-gaps-6 2026-11-30: "your opponent chooses one of his or her ..." rows from the Super kept their chooser 1 + zone low 0xE.
# chooser 1 already makes the query the opponent's, and low 0xE flips it back (retail D-BT06/045: chooser 1 + 0x11000e =
# YOUR Prison), so these chose from the ability owner's side (vgsim: Chaos Breaker Crisis locked its own rear-guard).
# Retail writes it as chooser 1 + low 0x18 (BT01/035, BT03/002, DZ-BT02/039 ...). SP copies follow via make_sp.
# Forced test vgsim tests/test_g_gaps6_chooser_20261130.py.
HAND["G-BT14/013"][1] = {**HAND["G-BT14/013"][1], "set": {**HAND["G-BT14/013"][1].get("set", {}), "steps[0].selects[0].zone": "0x30018"}}

# card-fixer 2026-12-03 (user: Chrono Dran Z looked at five, chose the grade 1, it did not go to hand): Super rows put "one card
# from among them into your hand" with action 26, which the exe reads as "deal damage to the chosen VANGUARD" (vgsim interp
# a == 26; retail uses 26 only on a vanguard), so nothing happened to the looked card. Retail = action 10 (D-BT05/008#0, D-BT08/072#0)
for _c, _i in (("G-BT14/020", 1), ("G-BT14/S10", 1), ("G-BT14/098", 1),):
    HAND[_c][_i] = {**HAND[_c][_i], "set": {**HAND[_c][_i].get("set", {}), "steps[1].effects[0].action": 10}}
# card-fixer 2026-12-04 (commander: Super mod FIX28-1 + confirmed G bugs)
# - 048 #1 Pulsar "at the end of the battle that this unit was boosted" = event 107 (end of the battle this unit attacked while
#   boosted); 21 = the end of the battle this unit BOOSTED
# - 049 #1 Merry Block "when this unit boosts" = event 7; on 21 the +2000s landed after the battle (its bind row 2 stays on 16)
for _c, _i, _ev in (("G-BT14/048", 1, 107), ("G-BT14/049", 1, 7)):
    HAND[_c][_i] = {**HAND[_c][_i], "set": {**HAND[_c][_i].get("set", {}), "triggers[0].event": _ev}}
# - 007 #2 (+S02 via make_sp) Dragabyss "[CONT](VC)[GB3] Ritual X": its keyword 22 header had active 0/0 and the gate (0x140319200:
#   22 opens on kind 1 + grade 1 cards in your drop >= value) never opened (the Super patched CheckKeyword 0x140319371). Ritual X has
#   no threshold = kind 1 value 0 (always met); keyword 22 kept so "a unit with the ritual ability" (filter 8 = 22: G-BT14/017, 034,
#   057, 061) still sees it. GB3 stays the step condition, count 3 -> 2 (the G unit on VC is the third: Thunderstrike's shape)
HAND["G-BT14/007"][2] = {**HAND["G-BT14/007"][2], "set": {**HAND["G-BT14/007"][2].get("set", {}), "active_kind": 1, "active_value": 0,
                                                         "steps[0].conditions[0].count": 2, "steps[0].conditions[0].count_compare": 1}}
# g-text-only 2026-12-07 (user: 'Yes, build Heritage'): G-BT14/005 Chronovisor Heritage #1 + hidden #2 = gc1.c 1977 / 1097 + 1968
# (rows as written to cards/gear_chronicle/G-BT14_005_chronovisor_heritage.json by notes/handoffs/g_text_only_20261207/stage_heritage_purge.py)
HAND.setdefault("G-BT14/005", {})[1] = {'from': 'BT01/073#0', 'set': {'circle_count': 1, 'circle': 23, 'triggers[0].event': 1955, 'steps': 3, 'steps[0].conditions_count': 1, 'steps[0].conditions[0].kind': 7, 'steps[0].conditions[0].zone': '0x470002', 'steps[0].conditions[0].filters': 2, 'steps[0].conditions[0].filter': 7, 'steps[0].conditions[0].filter_value': 127, 'steps[0].conditions[0].filter2': 3, 'steps[0].conditions[0].filter2_value': 26405, 'steps[0].conditions[0].count': 4, 'steps[0].conditions[0].count_compare': 1, 'steps[0].selects_count': 1, 'steps[0].selects[0].number': '0x10020', 'steps[0].effects_count': 0, 'steps[1].conditions_count': 1, 'steps[1].conditions[0].kind': 18, 'steps[1].conditions[0].count': 0, 'steps[1].selects_count': 1, 'steps[1].selects[0].zone': '0x470002', 'steps[1].selects[0].filters': 2, 'steps[1].selects[0].filter': 7, 'steps[1].selects[0].filter_value': 127, 'steps[1].selects[0].filter2': 3, 'steps[1].selects[0].filter2_value': 26405, 'steps[1].selects[0].number': '0x40001', 'steps[1].effects_count': 1, 'steps[1].effects[0].target': '0x1b0000', 'steps[1].effects[0].action': 1957, 'steps[2].conditions_count': 2, 'steps[2].conditions[0].kind': 18, 'steps[2].conditions[0].count': 0, 'steps[2].conditions[1].kind': 7, 'steps[2].conditions[1].zone': '0x1b0000', 'steps[2].conditions[1].count': 4, 'steps[2].conditions[1].count_compare': 1, 'steps[2].effects_count': 1, 'steps[2].effects[0].target': '0x230000', 'steps[2].effects[0].action': 1977}, '_note': "2026-12-07 (user: 'Yes, build Heritage'; the Super's 1052 + cost 1033): G zone AUTO (circle 23) on event 1955 (this card into the G zone from VC). Step 0: four other face-up Zodiac Time Beasts (race 127, filter 3 = not named Chronovisor Heritage) or the ability ends; 'you may' (select 0x10020, retail DZ-SS03/002 #0 shape). Steps 1 / 2 need option 0 (yes, condition 18). Step 1: choose four, 1957 turns them face down. Step 2: four were chosen -> gc1.c 1977 = additional turn (910's push) with its ride phase skipped (the queued turn's +0x33F1) + this card noted for hidden row #2", '_close': "INEXACT (shortcut): the cost is paid as an effect ('you may' + choose + turn face down); other face-up copies of Chronovisor Heritage cannot be chosen for it (filter 3 = by name). Checked by the tools, not seen in game"}
HIDDEN["G-BT14/005"] = [{'from': 'BT01/073#0', 'set': {'circle_count': 1, 'circle': 23, 'triggers[0].event': 58, 'steps[0].conditions_count': 1, 'steps[0].conditions[0].kind': 1097, 'steps[0].effects[0].target': '0x230000', 'steps[0].effects[0].action': 1968}, '_note': "Heritage #1's delayed part: at the beginning of your main phase (58; event_core_walk walks the G zone) of the additional turn 1977 queued for THIS card (condition 1097), gunits.c 1968 Strides this card on your VC (FightActStride, no cost)", '_close': 'exact (checked by the tools, not seen in game)'}]
