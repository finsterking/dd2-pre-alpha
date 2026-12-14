"""Text-vs-row gate (2026-12-07): every mod card's TEXT clauses against what the exe reads from its ROW.

Why: the why-missed lines of the recent user bugs (EB11 Fianna / Rias / Witch, G-CB03 Liddy / Lauris, G-CHB01/022 Emit
Hammer) say the same thing: vgsim played the row exactly as the exe would, and nothing compared the row with the card text.
One general checker instead of one narrow test per bug (it folds in test_text_call_shape_20261206 = clauses call-circle /
reveal / up-to, test_gb_shape_20261206 = gb-*, test_grant_shape_20261202 = grant-auto).

The row is judged the way the exe reads it, through vgsim's exe-reading helpers (interp._pairs, interp.grade_read, the zone
low table interp.ZONE_LO, engine.GRADE_EVENTS), never through the spec's intent. Each clause was calibrated on the retail
rows of the plain pool (--retail): a clause that flags many retail rows reads the text wrong, not the row.

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
    python -X utf8 capped.py -- python -E -X utf8 -m vgsim.text_row_gate            # findings (ours + the author's)
    python -X utf8 capped.py -- python -E -X utf8 -m vgsim.text_row_gate --gate     # exit 1 on a NEW finding on our cards
    python -X utf8 capped.py -- python -E -X utf8 -m vgsim.text_row_gate --retail   # calibration on retail (plain cache)
Baseline (reviewed findings, one reason each): data/text_row_gate_baseline.json, key "clause CODE #ability".
"""
from __future__ import annotations

import collections
import json
import pickle
import re
import sys

from . import carddb as cdb
from . import engine_numbers as en
from . import game_features as gf
from . import interp as ip
from . import row_reach as rr
from . import shapes
from . import textcheck as tc
from .engine import GRADE_EVENTS

BASELINE = cdb.HERE / "data" / "text_row_gate_baseline.json"
THEIRS = ("D-", "DZ-", "V-")              # the author's cards (and retail standard): report only, never gate
FILTER_CMP = {18: 1, 19: 2, 20: 3, 21: 4, 22: 5, 23: 6}   # grade filters 18-23 -> eCompare 1 >= 2 <= 3 > 4 < 5 == 6 !=
NO_GRADE_LOWS = (0x77, 0x1B, 0x2A)        # lows that never read the grade field (interp._grade_ok)
# 0x55: interp.ZONE_LO's exe entry "the same name as this card (not this card)" is shadowed by a later 'known' key
OTHER_LOWS = frozenset({6, 0xB, 0x55} | {lo for lo, (d, _s) in ip.ZONE_LO.items() if "other than this" in d or "q+0x61d" in d})
G_ZONE_FACE_UP = 0x470002
GB_KEYWORDS = {15: 1, 16: 2, 31: 3, 29: 0}  # Generation Break 1 / 2 / 3 / value headers (Engine._gates_ok)
SENTINEL_KEYWORD = 1   # the "{CONT}:Sentinel" keyword header row (carddb Card.sentinel): exempt from printed-inert ONLY (user-approved 2026-12-09)
GC_EVENTS, GC_CIRCLES = (6, 26, 311), (3, 22)   # placed on GC / intercepts / a G guardian's guard-step row; GC / G guardian
GIVE_ACTIONS, SELF_HIS = (88, 25, 65), (0x21, 0x23)   # given / delayed rows; targets "this unit" / "this card"
CHOSEN_RC = re.compile(r"to (that|those) \{RC\}|\{RC\} (that|those) [^.]*? (is|are) on|over (that|those) ", re.I)
GRADE_TXT = re.compile(r"(?<!total )(?<!total of )grade (\d) or (greater|higher|more|less|lower)( cards?\b)?", re.I)
PICK_TXT = re.compile(r"search your deck for|from (?:your|among)|from his or her|among them", re.I)
_N = r"(?:up to )?(?:a|an|one|two|three|four|\d+|all)(?: or more)?"
OTHER_CHOOSE = re.compile(rf"\bchoose (?:{_N} (?:of your )?other|another(?: of your)?) (?:<<[^>]+>> )?(rear-guards?|units?)\b", re.I)
OTHER_HAVE = re.compile(rf"\bif you have (?:{_N} )?(?:other|another) (?:<<[^>]+>> )?(rear-guards?|units?)\b", re.I)
OTHER_HIS = {"rear": {3, 0x13}, "unit": {1, 3, 0x13, 0x29, 0x63}}   # zone highs: RC (+GC) / units (vgdd2-engine-selectors)
CHOOSE_MODES = {1, 2, 0xC}                # select number modes that pick cards (2 = pick and call)
POWER_ACTIONS = (56, 80, 114, 257, 269, 288, 315, 334)   # textcheck.check: per-X power actions (amount2 = the power)
COST_TXT = {1: r"\{CB:(\d+)\}", 2: r"\{SB:(\d+)\}", 3: r"discard (a|one|two|three|\d+) cards?"}
WORDS = {"a": 1, "one": 1, "two": 2, "three": 3}


def _block(e, pre=""):
    """the selector block of an entry (conditions / costs / selects, or their cond_ block), or None"""
    sel = {k[len(pre):]: v for k, v in e.items() if k.startswith(pre)} if pre else e
    return sel if sel.get("zone") else None


def grade_reads(rows):
    """{(eCompare, N)}: every grade criterion the exe reads from these rows (the ability + the hidden rows it gives)"""
    out = set()

    def sel_reads(sel):
        for t, v in ip._pairs(sel):                       # 3 filter pairs + the 4th pair in the grade slot, unfiltered zones out
            if t & 0xFFFF in FILTER_CMP:
                out.add((FILTER_CMP[t & 0xFFFF], v))
        gc = sel.get("grade_compare", 0) & 0xFFFF
        if gc and sel.get("filters", 0) < 4 and ip.grade_read(sel) and sel["zone"] & 0xFFFF not in NO_GRADE_LOWS:
            out.add((gc, sel.get("grade", 0)))

    for r in rows:
        for t in r.trig:
            for f, v in (("filter", "filter_value"), ("filter2", "filter2_value"))[:max(0, t.get("filters", 0))]:
                if t.get(f, 0) & 0xFFFF in FILTER_CMP:
                    out.add((FILTER_CMP[t[f] & 0xFFFF], t.get(v, 0)))
            hi = (t.get("event", 0) >> 16) & 0xFFFF
            if t.get("event", 0) & 0xFFFF in GRADE_EVENTS and hi:   # engine: the trigger's grade test 0x1402d7670
                out.add((hi, t.get("grade", 0)))
        for st in r.st:
            for part in ("conditions", "costs", "selects", "effects"):
                for e in st[part]:
                    for pre in ("", "cond_"):
                        sel = _block(e, pre)
                        if sel is not None:
                            sel_reads(sel)
                    if part == "effects":
                        for t, v in ip._target_pairs(e) + [(e.get("replace", 0), e.get("replace_value", 0))]:
                            if t & 0xFFFF in FILTER_CMP:
                                out.add((FILTER_CMP[t & 0xFFFF], v))
                        if e.get("target", 0) & 0xFFFF == 9 and e.get("target_compare"):   # interp target grade (low 9)
                            out.add((e["target_compare"] & 0xFFFF, e.get("target_number", 0)))
    return out


def dead_grades(rows):
    """{N}: grades a selector block writes (grade_compare set) where its zone low never reads them: Emit Hammer's shape
    (G-CHB01/022 deck select 0x50001 grade 1 >=) and Globuladia's (G-CB06/023 kind 5 on 0x20001 grade 3 >=)"""
    out = set()
    for r in rows:
        for st in r.st:
            for part in ("conditions", "costs", "selects"):
                for e in st[part]:
                    for pre in ("", "cond_"):
                        sel = _block(e, pre)
                        if (sel is not None and sel.get("grade_compare", 0) & 0xFFFF and sel.get("filters", 0) < 4
                                and sel["zone"] & 0xFFFF not in NO_GRADE_LOWS and not ip.grade_read(sel)):
                            out.add(sel.get("grade", 0))
    return out


def _sentences(t):
    return [s for s in re.split(r"(?<=[.!])\s+", t) if s]


def _picks_cards(s):
    """the sentence searches / chooses cards ("cannot call grade 1 or greater cards from his or her hand" is retail's
    action 74 amount 1, BT09/002: no select)"""
    return re.search(r"\b(search|chooses?)\b", s, re.I) and not re.search(r"\bcannot\b", s, re.I)


def _costs(rows):
    """{cost type: Counter(amounts)} of CB 1 / SB 2 / discard 3 the rows pay"""
    out = collections.defaultdict(collections.Counter)
    for r in rows:
        for st in r.st:
            for e in st["costs"]:
                if e.get("cost", 0) & 0xFFFF in COST_TXT:
                    out[e["cost"] & 0xFFFF][e["cost"] >> 16] += 1
    return out


def clauses(card, ab, text, db):
    """[(clause, message)] where this visible ability's text and its rows (the hidden rows it gives too) disagree"""
    out = []
    t = text.replace("−", "-").replace("【", "{").replace("】", "}").replace("：", ":")
    tl = t.lower()
    rows = tc._ab_parts(card, ab)
    sels = [s for r in rows for st in r.st for s in st["selects"]]
    entries = [e for r in rows for st in r.st for e in st["effects"]]
    effs = [e.get("action") for e in entries]
    # p2-no-labels (user 2026-12-08, G-BT14/008 Luard: "Select the cost to pay" with no options): a 1972 offer's cost choice reads
    # its two option labels from the OFFERED row's choice rows (gc1.c gc1_p2_label_cb -> choice_row_lookup); none = an empty select
    for e in entries:
        if e.get("action") == 1972 and (card.id, e.get("amount", 0), 0) not in db.get("choice_rows", ()):
            out.append(("p2-no-labels", f"action 1972 offers row #{e.get('amount', 0)} as the Stride cost, but that row has no choice "
                                        "labels (spec \"choices\"): the game shows 'Select the cost to pay' with no options"))
    own = re.sub(r'"[^"]*"', "", t)                      # granted text is the given row's business
    picks = [s for s in sels if s.get("number", 0) & 0xFFFF in CHOOSE_MODES]
    # 1. "grade N or greater / less", no block the exe reads a grade from carries it, and either the row writes N where the
    #    exe never reads it (dead grade field) or the text picks a "grade N card" from a zone (search / from your / among
    #    them). Retail hard-wires many grade clauses in actions / events / condition kinds (action 74 amount 1, event 0x5c,
    #    condition 106 count 3): a plain "no grade read" check flags 163 of 2042 retail rows, this one 3 (DZ-BT03/028).
    want = {(m[2].lower() in ("greater", "higher", "more"), int(m[1]), bool(m[3] and PICK_TXT.search(s) and _picks_cards(s)))
            for s in _sentences(t) for m in GRADE_TXT.finditer(s)}
    if want:
        got, dead = grade_reads(rows), dead_grades(rows)
        for ge, n, picked in sorted(want):
            if not got & ({(1, n), (3, n - 1)} if ge else {(2, n), (4, n + 1)}) and (n in dead or picked and picks):
                out.append(("grade", f"text 'grade {n} or {'greater' if ge else 'less'}', the exe reads "
                                     f"{sorted(got) or 'no grade'} ((compare, N); 1 >= 2 <= 3 > 4 <)"
                                     + (f"; grade {n} written where the zone low never reads it" if n in dead else "")))
    # 2. "up to": the opponent's "chooses ... call" without "up to" must not be an up-to pick (0x100)
    calls = [s for s in sels if s.get("number", 0) & 0xFFFF == 2]
    m = re.search(r"your opponent[^.]*?\bchooses ([^.]*)", tl)
    if (calls and m and "call" in m.group(1) and "up to" not in m.group(0) and "may call" not in m.group(0)
            and any(s.get("chooser", 0) & ip.UPTO for s in calls)):
        out.append(("up-to", "the opponent's call pick is 'up to' (chooser 0x100), the text says 'chooses'"))
    # 3. "to that {RC}" / "those {RC}": the call lands on the chosen unit's circle, not any RC (place 0 / 1)
    if calls and "call" in tl and CHOSEN_RC.search(t) and any(s.get("place", 0) in (0, 1) for s in calls):
        out.append(("call-circle", "call select on any RC (place 0 / 1), the text calls to the chosen unit's RC"))
    # 4. reveal vs look (retail itself looks for "you reveal", D-BT05/051: only the opponent's reveal is checked)
    if calls and re.search(r"your opponent reveals [^.]*call", tl) and 8 not in effs and 9 in effs:
        out.append(("reveal", "the row looks (action 9), the text has the opponent reveal (action 8)"))
    # 5. "choose ... other / another unit" -> the choosing select excludes this card; "if you have another ... unit" -> the
    #    count condition does (zone low 6 family). Retail hard-wires "other" in per-X actions (55 / 107 / 315) and events
    #    (0x50, 0x61): only these two sentence shapes are judged.
    conds = [x for r in rows for st in r.st for x in st["conditions"] if x.get("kind") in (5, 7)]
    paying = [x for r in rows for st in r.st for x in st["costs"]]   # "[Choose one of your other rear-guards, and lock it]"
    for pat, pool, what in ((OTHER_CHOOSE, picks + paying, "select / cost"), (OTHER_HAVE, conds, "condition")):
        for m_ in pat.finditer(own):
            if re.match(r"[^.,]*? with the same card name as (that|the chosen)", own[m_.end():], re.I):
                continue                                 # "other" than THAT unit (filter 913 / a count of 2), not this card
            his = OTHER_HIS["rear" if m_[1].lower().startswith("rear") else "unit"]
            judged = [x for x in pool if x.get("zone", 0) >> 16 in his]
            if judged and not any(x["zone"] & 0xFFFF in OTHER_LOWS for x in judged):
                out.append(("other", f"text '{m_.group(0)}', the {what} zones {[hex(x['zone']) for x in judged]} include "
                                     f"this card (no zone low 6 family)"))
                break
    # 6. CB / SB / discard: a cost type the text and the row both have, with other amounts (a cost the text prints in a
    #    later {COST} or a hidden row pays is not judged: textcheck's plain count flags 79 retail rows for that)
    brackets = " | ".join(re.findall(r"\[([^\]]*)\]", re.sub(r"\[1/turn\]", "", t, flags=re.I)))   # every printed cost,
    #                                                                       the granted rows' too (the rows include them)
    paid = _costs(rows)
    for ty, pat in COST_TXT.items():
        printed = collections.Counter(int(WORDS.get(x.lower(), x)) for x in re.findall(pat, brackets, re.I))
        if printed and paid.get(ty) and printed != paid[ty]:
            out.append(("cost-count", f"cost type {ty} (1 CB 2 SB 3 discard): text {dict(printed)}, row {dict(paid[ty])}"))
    # 7. "+N power": the text's amounts and the row's power amounts disagree both ways (a power the row gives through an
    #    action vgsim does not list here is not judged: textcheck's plain compare flags 146 retail rows for that)
    pw_row = {abs(e.get("amount", 0)) for e in entries if e.get("action") == 1} | \
        {e.get("amount2", 0) for e in entries if e.get("action") in POWER_ACTIONS}
    pw_row = {p for p in pw_row if 500 <= p < cdb.OVER_POWER}   # < 500: a dynamic amount code (99-122, his 140 / 256);
    #                                                            an over trigger's 100,000,000 prints as "{POWER}100 million"
    pw_txt = {int(x) for x in re.findall(r"(?:\{POWER\}|\{i:11\})[+\--]?(\d{3,})(?! or less)(?! or more)", t)}
    if pw_txt - pw_row and pw_row - pw_txt and not re.search(r"for (each|every)", t):   # U+E071 = the minus glyph
        out.append(("power", f"text {sorted(pw_txt)}, row {sorted(pw_row)}"))
    # cost-only: an ACT / AUTO that pays a cost and has no effect in any of its rows (G-BT12/009 Gearnext 2026-12-07: the granted
    # row was a text row, the ACT paid SB1 + a G zone flip for nothing). Retail: 0 rows
    if ab.kind in (2, 3) and any(st["costs"] for r in rows for st in r.st) and not entries:
        out.append(("cost-only", "the ability pays its cost and does nothing (no effect in its rows or the rows it gives)"))
    # legion-1013: "Legion" checked with condition 1013, which the game reads as the author's Bomb-GC count since his
    # v10.6.185 (ours = 1093 since 2026-11-23, renumber_cond_1013.py); interp still reads 1013 as Legion, so no fight sees it
    if "legion" in tl and (any(x.get("kind") == 1013 for r in rows for st in r.st for x in st["conditions"])
                           or any(e.get("cond_kind", 0) & 0xFFFF == 1013 for e in entries)):
        out.append(("legion-1013", "Legion checked with condition 1013 = the author's Bomb GC in game: use 1093"))
    return out


_NUMS = None


def numbers():
    """(claims, split numbers) of the shipped engine source (engine_numbers), read once; (None, set()) without a source"""
    global _NUMS
    if _NUMS is None:
        src = en.shipped_src()
        found = en.claims(src) if src is not None else None
        _NUMS = (found, {(sp, n) for _f, _i, sp, d in (en.alias_splits(found) if found else []) for n in d})
    return _NUMS


def _used_numbers(a):
    out = {("event", t.get("event", 0) & 0xFFFF) for t in a.trig}
    for st in a.st:
        out |= {("condition", x.get("kind", 0)) for x in st["conditions"]}
        out |= {("condition", e.get("cond_kind", 0) & 0xFFFF) for part in ("costs", "selects", "effects") for e in st[part]}
        out |= {("action", e.get("action", 0)) for e in st["effects"]}
    return out


_OFFICIAL = None
DECK_RULE = re.compile(r"cannot be (put )?in (a|your main) deck|only have (one|up to)", re.I)


def official():
    """{code: (name, text)}: the printed English text of every set's _data/dingdongdb.json; "Updated: ..." entries (the later
    errata / reprint text, not the one our G cards print: g-era-old-text-scans) are left out"""
    global _OFFICIAL
    if _OFFICIAL is None:
        _OFFICIAL = {}
        for p in sorted((cdb.WORK / "sets").glob("*/_data/dingdongdb.json")):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for k, v in (d.items() if isinstance(d, dict) else ()):
                for e in v if isinstance(v, list) else [v]:
                    t = e.get("txt") if isinstance(e, dict) and e.get("lang", "en") == "en" else None
                    code = e.get("cp") or k.removesuffix("EN") if t else None
                    # only THIS code's own English printing: a card's key also lists its later reprints (BCS2023 / D-PV01 /
                    # DZ-PS), which repeat the newer text without the "Updated:" mark (PR/0250 Harmonics Messiah, found by
                    # the g-row-gaps session 2026-12-07)
                    if code and str(e.get("id", "")).removesuffix("EN") == code and not t.lstrip().startswith("Updated"):
                        _OFFICIAL.setdefault(code, (e.get("n", ""), t))
    return _OFFICIAL


def missing_abilities(card):
    """(printed, ours): ability counts ({AUTO} / {ACT} / {CONT} outside quotes, deck rules left out) when the official text of
    the same card name has more than the card's text (G-TD09/001 Huang-long 2026-12-07: the import kept 3 of 4 paragraphs)"""
    off = official().get(card.code)
    if not off or not card.text or off[0].strip().lower() != card.name.strip().lower():
        return None                                  # BT16 / BT17 data: the same code is another card
    # every marker, granted ones too, on both sides: quotes are not balanced in either text (G-FC02/041, G-TCB01/038, G-TD06/002)
    want = sum(len(re.findall(r"\[(AUTO|ACT|CONT)\]", line)) for line in off[1].splitlines() if not DECK_RULE.search(line))
    have = len(re.findall(r"\{(AUTO|ACT|CONT)\}", card.text))
    return (want, have) if want > have else None


_ENG = None
# statuses the exe asks WITHOUT a card, so a card filter in the row's replace pair never matches (G Super-rows session,
# 2026-12-07, the user's High Flame report: action 312 -> status 168 CanNextStrideWithoutPayingCost is asked with card NULL).
# Retail: one 312 row (D-SS10/001), without a filter. {action: what the exe asks}
NO_CARD_STATUS = {312: "status 168 (next Stride free) is asked with no card"}
# the engine piece that asks it WITH the card instead (gc1.c install_gc1_free_stride 2026-12-07: its self-test line in the shipped
# source = the filter works): {action: self-test line}
CARD_ASKED_BY = {312: gf.FS_CARD_MARK}
_SRC_HAS = {}
_RR_STATUSES = None


def _rr_statuses():
    global _RR_STATUSES
    if _RR_STATUSES is None:
        _RR_STATUSES = rr.status_of_action()
    return _RR_STATUSES


def _kw_open(kw):
    """whether header keyword > 34 is opened by the shipped engine (monstrike_e3.c ms3_kw_active)"""
    if kw <= 34:
        return True
    src = en.shipped_src()
    if src is None:
        return (50 <= kw <= 99 or 146 <= kw <= 255) and gf.kw_gate_open() or kw in (45, 46, 47)
    ms3 = (src / "monstrike_e3.c").read_text(encoding="utf-8", errors="replace") if (src / "monstrike_e3.c").is_file() else ""
    if kw == 45:
        return "MS3_KW_STRIKE_SHOT" in ms3
    if kw == 46:
        return "dzbt13_e1_kw_as0" in ms3
    if kw == 47:
        return "vgr_b_kw_as0" in ms3
    if 50 <= kw <= 99 or 146 <= kw <= 255:
        return gf.KW_GATE_MARK.decode() in ms3
    return False


def src_has(mark):
    """the shipped engine source holds this self-test line (gc1.c)"""
    if mark not in _SRC_HAS:
        src = en.shipped_src()
        f = src / "gc1.c" if src is not None else None
        _SRC_HAS[mark] = bool(f and f.is_file() and mark.decode() in f.read_text(encoding="utf-8", errors="replace"))
    return _SRC_HAS[mark]


def engine_shapes():
    """(actions a CONT can apply: exe statuses + the engine's CONT pieces, {DOMAINS name: allowed values}) of the shipped engine
    source, read once; (None, {}) without a source"""
    global _ENG
    if _ENG is None:
        src = en.shipped_src()
        # any action an engine piece claims counts as CONT-capable (the author's pieces apply theirs in ways the doc / hook
        # patterns do not show: 38 of his rows); cont-inert is for the exe's one-shot actions in a CONT (retail: 0), and the
        # pieces with a value guard are checked by DOMAINS
        claimed = {n for (sp, n) in numbers()[0] or {} if sp == "action"}
        _ENG = ((en.exe_status_actions() | en.cont_capable(src) | claimed, {d[0]: en.guard_values(src, d) for d in en.DOMAINS})
                if src is not None else (None, {}))
    return _ENG


def _path(card, a):
    """'cont' for a CONT row or a hidden row another row gives with action 18; 'effect' for AUTO / ACT / given (88 / 363) /
    delayed (25 / 65) rows; None for a hidden row nobody gives (a cost row)"""
    if a.kind == 1:
        return "cont"
    if a.kind != 0 or a.events:                         # a hidden row with trigger events is an AUTO, whoever gives it
        return "effect"
    givers = {e.get("action") for b in card.abilities for st in b.st for e in st["effects"]
              if e.get("action") in (18, 25, 65, 88, 363) and e.get("amount") == a.index and b is not a}
    return "cont" if givers == {18} else "effect" if givers else None


def card_clauses(card, db=None):
    """[(ability index, clause, message)] for row shapes that need no text (every row, hidden ones too)"""
    out = []
    cont_ok, allowed = engine_shapes()
    by = {a.index: a for a in card.abilities}
    for i, cl, msg in rr.card_findings(card, _rr_statuses()):
        if cl == "status-no-card" and any(f"action {a} " in msg for a in NO_CARD_STATUS):
            continue                                       # covered by status-filter-dead (uses shipped source check)
        out.append((i, cl, msg))
    ch = db.get("choice_rows") if db else None
    for a in card.abilities:
        path = _path(card, a)
        effs = [e for st in a.st for e in st["effects"] if e.get("action")]
        if cont_ok is not None and path == "cont":         # cont-inert: retail 0 CONT rows use another action
            for e in effs:
                if e["action"] not in cont_ok:
                    out.append((a.index, "cont-inert", f"action {e['action']} in a CONT: no status in the exe and no engine piece "
                                                       "applies it there (does nothing in game)"))
        has_1960 = any(ef.get("action") == 1960 for ef in effs)
        if any(e["action"] == 915 for e in effs):          # user crash 2026-12-11 G-BT06/021 Thuria (I: engine log 15:55)
            out.append((a.index, "regard-crash", "action 915 (gc1.c: the game's 236 sent from an effect) makes a status 119 with "
                                                 "no name: the next CONT sweep crashes (card_extra_names -> wcslen NULL)"))
        for e in effs:                                     # status-filter-dead: a card filter on a status asked without a card
            if e["action"] in NO_CARD_STATUS and e.get("replace") and not (e["action"] in CARD_ASKED_BY and src_has(CARD_ASKED_BY[e["action"]])):
                out.append((a.index, "status-filter-dead", f"action {e['action']} with filter {e['replace']} / {e.get('replace_value')}: "
                                                           f"{NO_CARD_STATUS[e['action']]}, so the status never applies"))
            if e["action"] in (18, 25, 65, 88, 363):       # grant-inert: missing or completely empty non-marker granted row
                amt = e.get("amount", 0)
                tgt = by.get(amt)
                if tgt is None:
                    out.append((a.index, "grant-inert", f"action {e['action']} points to missing row #{amt}"))
                elif (not has_1960 and not getattr(tgt, "keyword", 0) and not getattr(tgt, "events", ())
                      and not any(st2[p] for st2 in tgt.st for p in ("conditions", "costs", "selects", "effects"))):
                    out.append((a.index, "grant-inert", f"action {e['action']} gives #{amt}, which has no keyword, event, condition, "
                                                        "cost, select, or effect (does nothing in game)"))
        for d in en.DOMAINS:                               # engine-param: a value the piece's own guard refuses
            ok = allowed.get(d[0])
            for e in effs if ok is not None and d[3] == path else ():
                if e["action"] == d[2] and d[4](e) not in ok:
                    out.append((a.index, "engine-param", f"{d[0]} {d[4](e)}: the shipped engine ({d[5]}) runs it only for "
                                                         f"{sorted(ok)}, so it does nothing in game"))
        if a.kind == 2:                                    # delayed-self-move: Gadriel BT13/048 shape (AUTO moves self then 25/65 on self)
            moves_self = any((c.get("zone", 0) >> 16) in (0x21, 0x23) and (c.get("cost", 0) & 0xFFFF) in shapes.MOVING_COSTS
                             for st in a.st for c in st.get("costs", ()))
            if moves_self and any(e.get("action") in (25, 65) and (e.get("target", 0) >> 16) in (0x21, 0x23) for e in effs):
                out.append((a.index, "delayed-self-move", "AUTO with self-moving cost schedules delayed action 25/65 on this unit/card: "
                                                          "the card left its zone before end of battle/turn"))
        if getattr(a, "keyword", 0) > 34 and not _kw_open(a.keyword):
            out.append((a.index, "keyword-gated", f"header keyword {a.keyword} > 34 is closed in the shipped engine (dead in game)"))
        if ch:                                             # option-no-labels: generalized p2-no-labels for select mode 4
            cid2 = (getattr(a, "hdr", None) or {}).get("card_id")
            for k, st in enumerate(a.st):
                if any((s.get("number", 0) & 0xFFFF) == 4 for s in st.get("selects", ())):
                    if (card.id, a.index, k) not in ch and (cid2, a.index, k) not in ch:
                        out.append((a.index, "option-no-labels", f"step {k} has an option select (mode 4) with no choice labels "
                                                                 "(spec \"choices\"): empty prompt in game"))
    miss = missing_abilities(card)
    if miss:
        out.append((-1, "ability-missing", f"the printed card has {miss[0]} abilities, this card's text {miss[1]}: the missing ones "
                                           "have no text and no row"))
    found, split = numbers()
    for a in card.abilities if found is not None else ():
        for sp, n in sorted(_used_numbers(a)):
            if en.mod_number(sp, n) and (sp, n) not in found:
                out.append((a.index, "number-dead", f"{sp} {n}: no piece of the shipped engine handles it (does nothing in game)"))
            if (sp, n) in split:
                out.append((a.index, "number-alias", f"{sp} {n}: vgsim reads it alike with numbers the shipped engine sends to "
                                                     f"other pieces ({sorted(found.get((sp, n), ()))}): vgsim plays it wrong"))
    by = {a.index: a for a in card.abilities}
    gb_text = re.search(r"\{GB:\d\}", card.text or "")   # card level as test_gb_shape: G texts do not always split per row
    for a in card.abilities:
        if gb_text and a.keyword not in GB_KEYWORDS and any(
                x.get("kind") == 7 and x.get("zone") == G_ZONE_FACE_UP for st in a.st for x in st["conditions"]):
            out.append((a.index, "gb-g-zone", "{GB:N} counted as face-up G zone cards only (kind 7 / 0x470002), missing "
                                              "the G unit on VC: use condition 1095"))
        n = GB_KEYWORDS.get(a.keyword)
        if n and any(x.get("kind") == 7 and x.get("zone") == G_ZONE_FACE_UP and x.get("count") == n
                     for st in a.st for x in st["conditions"]):
            out.append((a.index, "gb-doubled", f"GB header + face-up G zone >= {n}: one card short in game"))
        for st in a.st:
            for e in st["effects"]:
                given = by.get(e.get("amount", 0)) if e.get("action") == 18 else None
                if given is not None and given.events:
                    out.append((a.index, "grant-auto", f"action 18 gives #{given.index}, an AUTO row (never triggers): use 88"))
        # gc-grant: a GC row gives a row to ANOTHER unit (PR/0316 Bellog 2026-12-07). An 88 grant dies once its giver leaves the
        # GC (replay 165938 Kundalini G-FC03/047; Engine.grant_alive), and guardians retire before the close step's events.
        # Retail: 9 GC grant rows (7 cards), every one to the guardian itself (DZ-BT06/048); 0 findings
        hdr = getattr(a, "hdr", None) or {}
        circ = {x >> s & 0xFFFF for x in (hdr.get("circle", 0), hdr.get("circle2", 0)) for s in (0, 16)}   # 2 codes per field
        on_gc = any(t.get("event", 0) & 0xFFFF in GC_EVENTS for t in a.trig) or (hdr.get("circle_count") and circ & set(GC_CIRCLES))
        for st in a.st if on_gc else ():
            for e in st["effects"]:
                if e.get("action") in GIVE_ACTIONS and e.get("target", 0) >> 16 not in SELF_HIS:
                    given = by.get(e.get("amount", 0))
                    out.append((a.index, "gc-grant", f"action {e['action']} from the GC gives #{e.get('amount')}"
                                + (f" (events {sorted(x & 0xFFFF for x in given.events)})" if given is not None else "")
                                + f" to target {hex(e.get('target', 0))}, not the guardian itself: dies when the guardian "
                                  "leaves the GC (live only if it fires before the retire stage)"))
    return out


def findings(db, ours=None, exempt_sentinel=True):
    """[{key, clause, code, ability, owner, message}] over every card with text (ours = card ids we ship, else every card)"""
    out = []
    for c in db["cards"].values():
        owner = "ours" if (ours is None or c.id in ours) and not c.code.startswith(THEIRS) else "theirs"
        hits = [(a.index, cl, msg) for a, text in tc.rows_of(c) for cl, msg in clauses(c, a, text, db)]
        for a, _text in tc.rows_of(c):
            if a.kind == 1 and not (exempt_sentinel and a.keyword == SENTINEL_KEYWORD) and not getattr(a, "circles", ()) and not a.events and not any(
                    st[part] for st in a.st for part in ("conditions", "costs", "selects", "effects")):
                hits.append((a.index, "printed-inert", "printed ability has no active circle, trigger, cost or effect; "
                             "the installed row cannot execute"))
        if c.text:
            hits += card_clauses(c, db)
        for i, cl, msg in hits:
            out.append({"key": f"{cl} {c.code} #{i}", "clause": cl, "code": c.code, "name": c.name, "ability": i,
                        "owner": owner, "message": msg})
    return sorted({f["key"]: f for f in out}.values(), key=lambda f: f["key"])


def load_baseline(path=BASELINE):
    """{key: reason}; an entry without a reason does not count"""
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    return {k: v for k, v in d.items() if not k.startswith("_") and str(v).strip()}


def new_findings(found, baseline):
    return [f for f in found if f["owner"] == "ours" and f["key"] not in baseline]


def retail_db():
    """the plain cache read as is (never rebuilt: retail rows do not change); retail rows only"""
    with open(cdb.HERE / "cache" / "carddb.pkl", "rb") as fh:
        db = pickle.load(fh)
    cards = {}
    for cid, c in db["cards"].items():
        if not c.mod and c.abilities and all(a.source == "retail" for a in c.abilities):
            cards[cid] = c
    return dict(db, cards=cards)


def sentinel_selfcheck(db, ours):
    """assert-based check of the Sentinel exemption: only printed-inert findings may clear (the keyword-1 header rows), nothing is added,
    and exactly the 195 approved Sentinel keys clear"""
    old = findings(db, ours, exempt_sentinel=False)
    new = findings(db, ours, exempt_sentinel=True)
    k = lambda f: (f["key"], f["owner"], f["message"])
    old_k, new_k = {k(f) for f in old}, {k(f) for f in new}
    removed, added = old_k - new_k, new_k - old_k
    assert not added, f"the exemption added findings: {sorted(added)[:5]}"
    bad = [r for r in removed if not r[2].startswith("printed ability has no active circle")]
    assert not bad, f"a non-printed-inert finding cleared: {bad[:5]}"
    ours_cleared = sum(1 for r in removed if r[1] == "ours")
    print(f"cleared: {len(removed)} total, {ours_cleared} on our cards, {len(removed) - ours_cleared} on theirs (report only)")
    base = load_baseline()
    ours_new = [r for r in removed if r[1] == "ours" and r[0] not in base]
    print(f"cleared on our cards: {ours_cleared}; of those already reviewed in the baseline: {ours_cleared - len(ours_new)}; not yet reviewed: {len(ours_new)}")
    assert len(ours_new) == 195, f"expected 195 unreviewed Sentinel keys on our cards to clear, got {len(ours_new)}"
    print(f"sentinel self check OK: {len(removed)} keys cleared, 0 other findings changed, 0 added")


def main(argv):
    if "--retail" in argv:
        db = retail_db()
        found = findings(db)
        nrows = collections.Counter(c.reg for c in db["cards"].values() for _a in tc.rows_of(c))
        reg = {c.code: c.reg for c in db["cards"].values()}
        by = collections.Counter((f["clause"], reg[f["code"]]) for f in found)
        print(f"retail: {len(db['cards'])} cards, rows vintage {nrows[cdb.VINTAGE]} / standard {nrows[cdb.STANDARD]}")
        for cl in sorted({k[0] for k in by}):
            print(f"  {cl:12} vintage {by[(cl, cdb.VINTAGE)]:4}  standard {by[(cl, cdb.STANDARD)]:4}")
        if "-v" in argv:
            for f in found:
                print(f["key"], "|", f["message"])
        return 0
    from .tests.test_name_part_guard_20261201 import our_ids
    db = cdb.load_db()
    if "--selfcheck-sentinel" in argv:
        sentinel_selfcheck(db, our_ids())
        return 0
    found = findings(db, our_ids())
    base = load_baseline()
    new = new_findings(found, base)
    if "--write-baseline" in argv:                       # keeps the reasons already written; new keys get a TODO reason
        old = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
        d = {k: v for k, v in old.items() if k.startswith("_")}
        d.update({f["key"]: old.get(f["key"]) or "TODO review: " + f["message"] for f in found if f["owner"] == "ours"})
        BASELINE.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"-> {BASELINE} ({len(d)} keys)")
    if "--json" in argv:
        print(json.dumps(found, indent=1, ensure_ascii=False))
    else:
        by = collections.Counter((f["owner"], f["clause"]) for f in found)
        print(f"pool {cdb.POOL or 'plain'}{' + ' + ','.join(cdb.EXTRA_MODS) if cdb.EXTRA_MODS else ''}: {len(found)} findings")
        for (owner, cl), n in sorted(by.items()):
            print(f"  {owner:6} {cl:12} {n}")
        for f in found if "-v" in argv else new:
            print(("NEW  " if f in new else "     ") + f"{f['owner']:6} {f['key']} | {f['message']}")
        gone = sorted(set(base) - {f["key"] for f in found})
        if gone:
            print(f"baseline keys no longer found (fixed? drop them): {gone}")
    if "--gate" in argv:
        print("TEXT-ROW GATE OK" if not new else f"TEXT-ROW GATE FAILED: {len(new)} new finding(s) on our cards")
        return 1 if new else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
