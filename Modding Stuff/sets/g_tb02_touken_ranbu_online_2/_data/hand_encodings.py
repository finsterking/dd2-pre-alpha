"""Hand encodings for G-TB02 Generation Stride (Mar 2015) in mod vintage_g_tb02 (built for vgsim testing, not installed).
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
OVERLORD_THE_END, PUZUR_ILI = 15804, 31140      # BT05/005 (retail; filter 1 matches every printing by name), G-TB02/040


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

# ---- touken-builder 2026-11-29: the rows the Super import flagged (block ABOVE `HAND = {}`) ----
_HOMARE_MARK = {"from": "D-BT05/039#1", "set": {"keyword": 204, "kind": 0}, "_marker": True,
                "_note": "Homare paid this turn marker row: keyword 204 (granted to your vanguard by the Homare row's last step)"}
OWN.update({
    # 005 Tsurumaru Kuninaga Toku #1 (+ S02 by make_sp): "If the number of face up cards in your G zone is two or more, at the
    # end of that turn, choose one unit called with this effect, and you may return it to your hand." A G unit cannot hold the
    # end-of-turn row (it goes back to the G zone: G-BT02/033, user in game 2026-11-18), so the project's g_grants shape: the ACT
    # GIVES row 2 to each unit it called (action 88 on 0x1f0000 = the units this ability called, until end of turn); row 2 =
    # event 70 (beginning of your end phase) on RC, "you may" (flags 0x10000), return THIS unit to hand. "Choose ONE": row 2
    # only runs while no vanguard of yours holds the marker row 3 (keyword 205), and a return gives your vanguard that marker
    # until end of turn: the first called unit you accept returns, the other cannot (you decline one = you chose the other;
    # one that left the field took its row along). The G unit is still the vanguard at that moment (the end phase's AUTOs
    # resolve before the G unit returns).
    "G-TB02/005": {1: {"from": "super:14676#1",
                       "set": {"steps": 2, "steps[0].effects_count": 1,
                               "steps[1].conditions_count": 1,
                               **at("steps[1].conditions[0]", kind=7, zone="0x470002", count=2, count_compare=1, filters=0, filter=0,
                                    filter_value=0),
                               "steps[1].selects_count": 0,
                               "steps[1].effects_count": 1,
                               **at("steps[1].effects[0]", target="0x1f0000", action=88, amount=2, duration=1)},
                       "clear": ["steps[0].effects[1]", "steps[1].selects[0]"],
                       "_note": "Super row 14676#1 (1/turn, CB1 + SB1 + turn a face-down Tsurumaru Kuninaga Toku face up: call a "
                                "grade 3 and a grade 2 from the drop zone); with 2+ face-up G cards both called units get row 2 "
                                "until end of turn (their action 65 on this G unit would be lost)",
                       "_close": "exact (g_grants shape + the 'only one' marker row 3, keyword 205)"}},
    # 008 Hotarumaru Toku #0 (GB1 Homare): "choose one of your rear-guards, and {STAND} all of your rear-guards in the same column
    # as that unit": their target 0x30001 + filter 9 0x16000001 -> zone low 0x1D (in the column of the last card select 0 chose;
    # retail D-BT01/106). The importer's Homare / GB maps come in through _with_remaps; the marker row is row 1 (HIDDEN_OWN).
    "G-TB02/008": {0: {"from": "super:14679#0",
                       "set": {"steps[0].effects[0].target": "0x3001d", "steps[0].effects[0].target_filters": 0,
                               "steps[0].effects[0].target_filter": 0, "steps[0].effects[0].target_filter_value": 0,
                               "steps[1].effects[0].amount": 1},
                       "_note": "Super row 14679#0: Homare (CB1, attack hits a vanguard), choose a rear-guard, stand your rear-guards "
                                "in its column (zone low 0x1D), then the Homare-paid marker (row 1) to your vanguard",
                       "_close": "exact"}},
    # 017 Monoyoshi Sadamune #2: "reveal the top card of your deck, if that card is a trigger unit, put it into your hand, if it
    # is not, put it on the bottom of your deck, and {CC:1}": their step 1 = to hand if a trigger (effect condition kind 5,
    # filter 4 = 2) / else their action 909 "run row 3" (bottom + CC). Ours, three steps: reveal; if NOT a trigger (step
    # condition kind 6) choose a face-down damage card and turn it face up; then to hand if a trigger / to the deck bottom
    # (action 41) if not, both effect conditions as theirs. (The CC comes before the move: after it the revealed card is gone.)
    "G-TB02/017": {2: {"from": "super:14688#2",
                       "set": {"steps": 3,
                               **at("steps[1].conditions[0]", kind=6, zone="0x1e0000", filters=1, filter=4, filter_value=2,
                                    count=0, count_compare=0),
                               "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x70003", "steps[1].selects[0].number": "0x10001",
                               "steps[1].effects_count": 1,
                               **at("steps[1].effects[0]", cond_zone=0, cond_filters=0, cond_filter=0, cond_filter_value=0, cond_kind=0,
                                    target="0x1b0000", action=128),
                               "steps[2].effects_count": 2,
                               **at("steps[2].effects[0]", cond_zone="0x1e0000", cond_filters=1, cond_filter=4, cond_filter_value=2,
                                    cond_kind=5, target="0x1e0000", action=10),
                               **at("steps[2].effects[1]", cond_zone="0x1e0000", cond_filters=1, cond_filter=4, cond_filter_value=2,
                                    cond_kind=6, target="0x1e0000", action=41)},
                       "clear": ["steps[1].effects[1]"],
                       "_note": "Super row 14688#2 rebuilt in three steps: reveal the top card; not a trigger unit -> counter charge 1; "
                                "a trigger unit -> hand, else -> deck bottom (their action 909 = run row 3 is not ours)",
                       "_close": "exact"}},
    # 046 Aizen Kunitoshi Toku #0: "choose one of your rear-guards in the same column as this unit, {STAND} it, and put this
    # unit into your soul": their select zone 0x3000a (same column, this unit too) -> 0x3000b (your OTHER rear-guards in this
    # unit's column), the retail shape of the phrase (D-LBT01/SP07, D-SS05/015) and the one vgsim filters by column (vgsim's RC
    # zone branch has no low 0xA: it offered every rear-guard, audit 2026-11-29). Choosing this unit itself (it leaves anyway)
    # is the only choice lost.
    "G-TB02/046": {0: {"from": "super:14717#0", "set": {"steps[0].selects[0].zone": "0x3000b"},
                       "_note": "Super row 14717#0 (RC, CB1: end of the battle your vanguard with the Homare ability attacked): "
                                "stand one of your other rear-guards in this unit's column (zone 0x3000b), this unit into the soul",
                       "_close": "exact"}},
    # 018 Tonbokiri Toku #0: the Super ACT as is (GB1 + Shinken Hissatsu, CB2: one of your vanguards and this unit get row 1 until
    # end of turn); row 1 is written below (their action 914 = "your opponent cannot call grade 0 cards from hand to GC")
    "G-TB02/018": {0: {"from": "super:14689#0",
                       "_note": "Super row 14689#0 (GB1, Shinken Hissatsu, CB2: a vanguard of yours and this unit get row 1 until end "
                                "of turn, action 88)", "_close": "exact (row 1: retail action 281)"}},
})
_EOT = {"kind": 0, "triggers[0].event": 70, "triggers[0].scope": 2, "circle_count": 1, "circle": 2}   # as G-BT02/033 (gfix-sets-a)
HIDDEN_OWN.update({
    "G-TB02/005": [None, None,
                   {"from": "super:14676#2", "set": {**_EOT, "flags": "0x10000", "steps[0].selects_count": 0,
                                                      "steps[0].conditions_count": 1,
                                                      **at("steps[0].conditions[0]", kind=6, zone="0x20001", filters=1, filter=8,
                                                           filter_value=205, count=0, count_compare=0),
                                                      "steps[0].effects_count": 2,
                                                      "steps[0].effects[0].target": "0x210000",
                                                      **at("steps[0].effects[1]", target="0x20001", action=88, amount=3, duration=1)},
                    "clear": ["steps[0].selects[0]"],
                    "_note": "row 2, given to each called unit until end of turn: at the beginning of your end phase, if no vanguard "
                             "of yours has the marker row 3, you may return this unit to your hand (action 28), then your vanguard "
                             "gets row 3 until end of turn", "_close": "exact"},
                   {"from": "D-BT05/039#1", "set": {"keyword": 205, "kind": 0},
                    "_note": "row 3: 'a unit called by Tsurumaru Kuninaga Toku was returned this turn' marker (keyword 205)"}],
    "G-TB02/008": [dict(_HOMARE_MARK)],
    "G-TB02/018": [None,
                   {"from": "super:14689#1", "set": {"steps[0].effects[0].action": 281, "steps[0].effects[0].amount": 0},
                    "_note": "granted row 1 (VC / RC): when this unit attacks a vanguard, until end of that battle your opponent "
                             "cannot call grade 0 cards from hand to GC: retail action 281 = status 0x96 "
                             "CannotNormalCallGuardianGradeEqual (grade == amount 0, retail BT02/017#0), their target 0x26000e kept",
                    "_close": "exact"}],
})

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
