"""Static check of every mod card's ability rows against their printed English text (the card bug hunt's first half).

Each rule reads one thing the text says (circles, Limit Break, 1/Turn, "you may pay", CB / SB amounts, power / critical
amounts, durations, draw / Soul Charge counts, the trigger event, "X" in its card name, named cards, <<clans>>, grades)
and compares it with the row (and the hidden rows the row gives). The same rules run over every retail row of the
regulation: a rule that also fires on many retail rows is a weak lead (the game's own data does it that way); a rule
that never fires on retail is a strong one. A warning that the mod row's source row (the spec's "from") also has is
marked inherited.

    python -E -X utf8 -m vgsim textcheck [--out FILE]
"""
from __future__ import annotations

import collections
import json
import re

from . import carddb as cdb
from . import codebook as cb
from . import interp as ip

CLANS = {"Cray Elemental": 1, "Royal Paladin": 2, "Oracle Think Tank": 3, "Angel Feather": 4, "Shadow Paladin": 5,
         "Gold Paladin": 6, "Genesis": 7, "Kagero": 8, "Nubatama": 9, "Tachikaze": 10, "Murakumo": 11, "Narukami": 12,
         "Nova Grappler": 13, "Dimension Police": 14, "Link Joker": 15, "Spike Brothers": 16, "Dark Irregulars": 17,
         "Pale Moon": 18, "Gear Chronicle": 19, "Granblue": 20, "Bermuda Triangle": 21, "Aqua Force": 22,
         "Megacolony": 23, "Great Nature": 24, "Neo Nectar": 25}
NATIONS = {"Dragon Empire": 1, "Dark States": 2, "Brandt Gate": 3, "Keter Sanctuary": 4, "Stoicheia": 5,
           "Lyrical Monasterio": 6, "Touken Ranbu": 7, "United Sanctuary": 11, "Star Gate": 12, "Dark Zone": 13,
           "Magallanica": 14, "Zoo": 15}
CIRCLE_TAGS = {"VC": 1, "RC": 2, "GC": 3, "Hand": 6, "Soul": 7, "Drop Zone": 9, "Drop zone": 9, "Drop": 9,
               "Bind zone": 10, "Bind Zone": 10, "Damage Zone": 19, "Damage zone": 19, "Order Zone": 8}
RG_PERX = {55, 56, 83, 269}       # power per counted card: your (other) rear-guards (engine.PER_X_EXE zone "rc", count_x)
PERX_COMPENSATED = {"BT16/001", "BT16/L01", "BT16/S01"}   # Alfred Exiv: action 56 + hidden row #4 = the Legion mate's +1000
SEPARATE_BY_STEPS = {"PR/0144"}   # Ezzell #1: one grade 2, 1 and 0 card in three steps of one call each; place 0 would let a
#                                   later step call over the card an earlier one placed (no retail row has this shape)
UNIT_PERX = {107, 131, 315}       # ... your (other) units, VC (+ the Legion mate) + RC (zone "units")
EVENTS = [   # (pattern on the trigger clause, acceptable event low words)
    (r"at the end of the battle that this unit attacked a vanguard", {123, 11}),
    (r"at the end of the battle that this unit attacked a rear-guard", {49, 11}),
    (r"at the end of the battle that this unit attacked\b(?! a)", {11, 305}),
    (r"at the end of the battle that this unit boosted", {21}),
    (r"when this unit's attack hits a vanguard", {14}),
    (r"when this unit's attack hits\b(?! a vanguard)(?! an opponent's rear-guard)", {24}),
    (r"when this unit attacks a vanguard", {12}),
    (r"when this unit attacks\b(?! a)", {3}),
    (r"when this unit boosts", {7, 41, 43, 118, 418}),
    (r"when this unit is boosted", {54}),
    (r"when this unit is placed on \{VC\} or \{RC\}", {1, 2}),
    (r"when this unit is placed on \{RC\} from your hand", {19, 309}),
    (r"when this unit is placed on \{RC\} from (your )?deck", {210}),
    (r"when this unit is placed on \{RC\} from (your )?soul", {140}),
    (r"when this unit is placed on \{RC\} from (your )?drop", {81}),
    (r"when this unit is placed on \{RC\}(?! from)", {2, 110}),
    (r"when this unit is placed on \{VC\}(?! or)", {1}),
    (r"when this unit is placed on \{GC\} from (your )?hand", {283}),
    (r"when this unit is placed on \{GC\}(?! from)", {6}),
    (r"when this unit intercepts", {26}),
    (r"when this unit is attacked", {100, 345}),
    (r"when this unit's drive check reveals", {269, 337}),
    (r"when your vanguard's drive check reveals", {303}),
    (r"at the beginning of your ride phase", {9}),
    (r"at the beginning of your main phase", {10, 58}),
    (r"at the beginning of your battle phase", {204, 15}),
    (r"at the beginning of your end phase", {70}),
    (r"at the beginning of your attack step", {266}),
    (r"when your rear-guard attacks", {176}),
    (r"when your (?:<<[^>]+>>|unit)(?:'s)? attacks(?! from the back row)", {46}),   # any unit, VC too: 176 is rear-guards only (BT15/037 #1,
                                                               # donor recheck 2026-11-15; BT06/036#2 = 46 + clan)
    (r"when this card is put into the drop zone from (your )?soul", {192}),
    (r"when this unit is put into the drop zone from \{GC\}", {47}),
    (r"when this unit is put into the drop zone from \{RC\}", {144, 390}),
    (r"when this unit is returned to (your )?hand from \{RC\}", {288}),
    (r"when you draw a card", {317}),
    (r"when a card is put into your damage zone", {391}),
    (r"when another card is put into your damage zone", {391}),
    (r"rides this unit", {5, 330, 4}),
]


def _ab_parts(card, ab):
    """The ability's row entries + the hidden rows it gives (18 / 88 / 25 / 65)."""
    rows = [ab]
    for st in ab.st:
        for e in st["effects"]:
            if e.get("action") in cb.GRANT_ACTIONS:
                h = next((x for x in card.abilities if x.index == e.get("amount")), None)
                if h is not None and h not in rows:
                    rows.append(h)
    return rows


def _entries(rows, part):
    return [e for r in rows for st in r.st for e in st[part]]


def _filter_values(rows, types):
    out = set()
    for r in rows:
        for t in r.trig:
            for f, v in (("filter", "filter_value"), ("filter2", "filter2_value")):
                if t.get(f, 0) & 0xFFFF in types:
                    out.add(t.get(v))
        for st in r.st:
            for part in ("conditions", "costs", "selects", "effects"):
                for e in st[part]:
                    for pre in ("", "target_", "cond_"):
                        for f, v in ((pre + "filter", pre + "filter_value"), (pre + "filter2", pre + "filter2_value"),
                                     (pre + "filter3", pre + "filter3_value")):
                            if e.get(f, 0) & 0xFFFF in types:
                                out.add(e.get(v))
                    if part == "effects" and e.get("replace") in types:
                        out.add(e.get("replace_value"))
                    if part == "effects" and e.get("action") == 382 and 16 in types:
                        out.add(e.get("amount"))
                    if part == "conditions" and e.get("kind") in (222, 300) and 16 in types:
                        out.add(e.get("count"))
    return out


def check(card, ab, text, db):
    """[(rule, message)] where the text and the row disagree."""
    out = []
    t = (text or "").replace("−", "-").replace("【", "{").replace("】", "}").replace("：", ":").replace("＆", "&")
    if re.match(r"\{(AUTO|ACT|CONT)\}\[\{(VC|RC|GC)\}", t):
        out.append(("text markup", "circle written as [{VC}] instead of {{VC}}: the game shows it as plain text"))
        t = re.sub(r"^(\{(?:AUTO|ACT|CONT)\})\[\{(VC|RC|GC)\}\]", r"\1{{\2}}", t)
    if re.search(r"\[1/turn\]|\{ターン1回\}", t, re.I):   # 2026-11-18: the game prints these as words, not the icon
        out.append(("text markup", "1/Turn written as [1/turn] / 【ターン1回】 instead of {1/TURN}: the game shows plain text"))
    for br in re.findall(r"\[[^\[\]]*\]", t):       # 2026-11-11 user: Brutus's "[Counter-Blast 1-card with ...]"
        if re.search(r"(Counter|Soul)-(Blast|Charge) \d", br):
            out.append(("cost icon", f"cost written out {br[:50]}: the game shows words, not the {{CB:N}} / {{SB:N}} icon"))
            break
    head = re.match(r"\{(AUTO|ACT|CONT)\}((?:\{\{[^}]*\}(?:/\{[^}]*\})*\})|\{[A-Za-z ]+\})?", t)
    if not head:
        return out
    kind = {"CONT": 1, "AUTO": 2, "ACT": 3}[head[1]]
    rows = _ab_parts(card, ab)
    own = re.sub(r'"\{(AUTO|ACT|CONT)\}.*?"', '"GRANT"', t)
    if ab.kind not in (kind, 0) and not (kind == 2 and ab.kind == 1 and any(
            e.get("action") in (18, 88) for e in _entries([ab], "effects"))):
        out.append(("kind", f"text {head[1]} but the row is kind {ab.kind}"))
    if re.search(r"^\{(AUTO|CONT)\}(\{[^:]*\})?:(Forerunner|Lord|Sentinel|Restraint)", t) or "{i:55}" in t:
        return out                                      # keyword paragraphs (and the Legion ACT) have their own rows
    if head[2]:
        tags = re.findall(r"\{(VC|RC|GC)\}", head[2]) or [head[2].strip("{}")]
        want = {CIRCLE_TAGS.get(x) for x in tags} - {None}
        if want and set(ab.circles) != want and ab.kind != 0:
            out.append(("circles", f"text works on {sorted(want)}, row circles {sorted(ab.circles)}"))
    lb = re.search(r"\{LB:(\d+)\}\s*\(This ability", t)       # the ability's own Limit Break, not "a unit with {LB:4}"
    if lb and not (ab.keyword == 26 and ab.active_value == int(lb[1])):
        out.append(("limit break", f"text LB{lb[1]}, row keyword {ab.keyword} value {ab.active_value}"))
    if not lb and ab.keyword == 26:
        out.append(("limit break", f"row has Limit Break {ab.active_value}, the text has none"))
    once = "1/turn" in own.lower() or "cannot be used for the rest of that turn" in own   # G texts print "[1/turn]"
    if kind in (2, 3) and once != bool(ab.flags & 1):
        out.append(("1/Turn", f"text 1/Turn {once}, row flag {bool(ab.flags & 1)}"))
    if kind == 2:
        if "you may pay the cost" in own and not ab.flags & 0x10000:
            out.append(("you may", "'you may pay the cost' but the row is not optional (flag 0x10000)"))
        clause = own.split("]", 1)[-1] if re.search(r":\s*\[", own) else own.split(":", 1)[-1]
        first = clause.split(",")[0]
        evs = {e & 0xFFFF for r in rows[:1] for e in r.events}
        for pat, want in EVENTS:
            if re.search(pat, first, re.I):
                if evs and not evs & want:
                    out.append(("event", f"trigger clause '{pat}' wants event {sorted(want)}, row {sorted(evs)}"))
                break
    # costs
    own_c = re.sub(r"\[1/turn\]", "", own, flags=re.I)    # G texts print "[1/turn]" before the colon: not the cost
    cost_m = re.match(r"[^\[]*?:\s*\[([^\]]*)\]", own_c) or re.search(r"\{COST\}\[([^\]]*)\]", own_c)
    ct = cost_m.group(1) if cost_m else ""
    costs = [e for e in _entries([ab], "costs") if e.get("cost", 0) & 0xFFFF not in (0x12,)]
    want = collections.Counter()
    for m in re.finditer(r"\{CB:(\d+)\}", ct):
        want[(1, int(m[1]))] += 1
    for m in re.finditer(r"\{SB:(\d+)\}|Soul-Blast (\d+)|\bSB(\d+)\b", ct):
        want[(2, int(m[1] or m[2] or m[3]))] += 1
    for m in re.finditer(r"\bCB(\d+)\b", ct):
        want[(1, int(m[1]))] += 1
    got = collections.Counter((e["cost"] & 0xFFFF, e["cost"] >> 16) for e in costs if e.get("cost", 0) & 0xFFFF in (1, 2))
    if not got and want:                                  # paid by the hidden row this one schedules / gives (BT16/053,
        got = collections.Counter((e["cost"] & 0xFFFF, e["cost"] >> 16) for e in _entries(rows[1:], "costs")   # DZ-BT11/105)
                                  if e.get("cost", 0) & 0xFFFF in (1, 2))
    # 2026-11-18: no longer skipped for "[{CB:1}-card with ...]" / "-another card": filtered blasts keep their type and
    # amount (BT17/007 Venom Dancer paid CB2 for a printed CB1 and this rule never looked)
    if want != got:
        out.append(("CB/SB", f"text {dict(want) or 'none'}, row {dict(got) or 'none'}"))
    if ct and not costs and kind != 1 and not any(_entries(rows[1:], "costs")):
        out.append(("cost", f"text cost [{ct[:60]}] but the row pays nothing"))
    if not ct and costs and "pay the cost" in own:
        out.append(("cost", f"text says 'pay the cost' but prints no cost; the row pays {[hex(e['cost']) for e in costs]}"))
    if not ct and costs and kind in (2, 3) and "{COST}" not in own:
        out.append(("cost", f"row pays {[hex(e['cost']) for e in costs]} but the text has no cost"))
    # amounts
    effs = _entries(rows, "effects")
    body = re.sub(r'"GRANT"', "", own)
    pw_row = {abs(e.get("amount", 0)) for e in effs if e.get("action") == 1} | \
        {e.get("amount2", 0) for e in effs if e.get("action") in (56, 80, 114, 257, 269, 288, 315, 334)}
    pw_txt = {int(x) for x in re.findall(r"(?:\{POWER\}|\{i:11\})\+?-?(\d{3,})", t)}
    if pw_txt != pw_row - {0} and pw_txt and "for each" not in t:
        out.append(("power", f"text {sorted(pw_txt)}, row {sorted(pw_row - {0})}"))
    acts = {e.get("action") for e in effs}             # 2026-11-11 user: Maddan "+1000 per other unit" capped at the
    if re.search(r"for each of your (?:other )?units", t) and acts & RG_PERX and card.code not in PERX_COMPENSATED:      # rear-guards (action 55)
        out.append(("per-X zone", f"text counts units (VC + RC), row per-X actions {sorted(acts & RG_PERX)} count rear-guards"))
    if re.search(r"for each of your (?:other )?rear-guards", t) and acts & UNIT_PERX:
        out.append(("per-X zone", f"text counts rear-guards, row per-X actions {sorted(acts & UNIT_PERX)} count units"))
    cr_row = {e.get("amount", 0) for e in effs if e.get("action") == 3}
    cr_txt = {int(x) for x in re.findall(r"\{CRIT\}\+?(\d)", t)}
    if cr_txt != cr_row and (cr_txt or cr_row):
        out.append(("critical", f"text {sorted(cr_txt)}, row {sorted(cr_row)}"))
    durs = {e.get("duration", 0) & 0xFFFF for e in effs if e.get("action") in (1, 2, 3, 23, 18, 88)}
    if "until end of that battle" in t and 2 not in durs and durs and not any(c[0] == 1070 for ab in card.abilities for st in ab.steps for c in st["conditions"]):   # 1070 = a battle slot:
        # the grant lasts the turn but only works in its own battle (Squirm Deletor BT16/113, engine 10.6.138)
        out.append(("duration", f"'until end of that battle' but durations {sorted(durs)}"))
    if 2 in durs and "end of that battle" not in t and "during that battle" not in t:
        out.append(("duration", "row lasts until end of battle, the text does not say so"))
    if "until end of turn" in body and durs and 1 not in durs and kind != 1:
        out.append(("duration", f"'until end of turn' but durations {sorted(durs)}"))
    draws = re.findall(r"draw (a|one|two|three) cards?", body)
    if draws:
        n = {"a": 1, "one": 1, "two": 2, "three": 3}[draws[0]]
        got_d = [e.get("amount") for e in effs if e.get("action") == 5]
        if n not in got_d:
            out.append(("draw", f"text draws {n}, row draws {got_d or 'nothing'}"))
    sc = re.findall(r"\{SC:(\d+)\}|Soul-Charge (\d+)", body)
    if sc:
        n = int(sc[0][0] or sc[0][1])
        if not any(e.get("action") == 7 and e.get("amount") == n for e in effs):
            out.append(("soul charge", f"text SC{n}, row {[e.get('amount') for e in effs if e.get('action') == 7] or 'none'}"))
    # 2026-11-15 rules from the donor DZ-BT12.1.1 recheck of BT15 (vgsim scenario had said 0 missing)
    sels = _entries([ab], "selects")
    if re.search(r"to separate \{RC\}", body) and card.code not in SEPARATE_BY_STEPS and any(s.get("place") == 1 and (s.get("number", 0) & 0xFFFF) == 2
                                                       for s in sels):
        out.append(("separate RC", "'call to separate {RC}' may call over a rear-guard; the select's place 1 offers open "
                                   "circles only (place 0 as BT05/022#0)"))
    if re.search(r"\{REST\} (?:it|them)", ct) and any((e.get("zone", 0) & 0xFFFFF) == 0x30001 for e in costs):
        out.append(("rest cost", "cost '{REST} it' on zone 0x30001 can be paid with a rested unit (0x30005 = standing, "
                                 "D-BT03/003)"))
    if re.search(r"\b(?:if|If) (?:a|that|the) (?:unit|card)s? .{0,60}this way", body) and len(ab.st) < 2 and kind != 1:
        out.append(("this way", "'... this way' needs the result of the earlier effect: one step cannot check it (a "
                                "second step with condition 45 / count, D-BT12/020#0)"))
    # names, clans, grades
    parts = db["name_parts"]
    pvals = _filter_values(rows, (2,))
    def _en(v):                                          # a retail part on a mod card: the loader's English needle
        p = parts.get(v) or {}
        return p.get("mod_en") or p.get("en") if v < 184 else p.get("en")
    pnames = {_en(v) or f"part {v}" for v in pvals}
    for x in re.findall(r'"([^"]+)" in (?:its|their) card names?', t):
        if not any(x == p or x in p or p in x for p in pnames):
            out.append(("name part", f'text "{x}" in its card name, row name parts {sorted(pnames) or "none"}'))
    for v in pvals:
        en = _en(v)
        if en is None:
            out.append(("name part", f"row uses name part {v}, which the game does not define (crash risk)"))
        elif en not in t and not re.search(re.escape(en.split()[0]), t):
            out.append(("name part", f'row name part {v} "{en}" is not in the text'))
    nvals = _filter_values(rows, (1, 9))
    named = {db["cards"][v].name for v in nvals if v in db["cards"]}
    same_name = any((e.get("zone", 0) & 0xFFFF) in (0x55,) for e in _entries(rows, "costs") + _entries(rows, "selects"))
    for x in re.findall(r'(?:card|unit)s? named "([^"]+)"', t):
        if x == card.name and (same_name or "in your deck" in t):
            continue                                      # zone low 0x55 = "the same name as this card"
        if x not in named and not any(x in n for n in named) and x not in pnames:
            out.append(("named card", f'text "{x}", row names {sorted(named) or "none"}'))
    cvals = _filter_values(rows, (16,))
    for x in set(re.findall(r"<<([^>]+)>>", t.replace("《", "<<").replace("》", ">>"))):
        cid = CLANS.get(x)
        if cid is not None and cid not in cvals and not re.search(r"Lord|Restraint", t):
            out.append(("clan", f"text <<{x}>> (clan {cid}), row clans {sorted(cvals) or 'none'}"))
    for v in cvals:
        name = next((k for k, c in CLANS.items() if c == v), None)
        if name and name not in t.replace("《", "<<") and v != card.clan:
            out.append(("clan", f"row clan {v} ({name}) is not in the text"))
    return out


THIS_CARD = {0x230000, 0x210000}      # target = the ability's own card (BT09/019#2, BT09/007#0)


def also_clan_vanguards(cards):
    """{vanguard card id: clan}: hidden own-card 382 rows ("this unit is also a <<clan>>") gated on that vanguard id"""
    out = {}
    for c in cards.values():
        for a in c.abilities:
            for st in a.st:
                if any(e.get("action") == 382 and e.get("target") in THIS_CARD for e in st["effects"]):
                    for cnd in st["conditions"]:
                        if (cnd.get("filter", 0) & 0xFFFF) == 1:
                            out[cnd.get("filter_value")] = next(e.get("amount") for e in st["effects"]
                                                                if e.get("action") == 382)
    return out


def check_card(card, db, also):
    """card-level rules: [(ability index, rule, message)]"""
    out = []
    text = card.text or ""
    lord_rows = [a for a in card.abilities for st in a.st for c in st["conditions"]
                 if c.get("kind") == 5 and (c.get("zone", 0) & 0xFFFFF) == 0x10095]
    if re.search(r"\}:\s*Lord\b", text) and not lord_rows:
        out.append((-1, "lord", "the text has Lord but no row checks it (condition 5 on zone 0x10095, BT09/002#2)"))
    same = {cid for cid, c in db["cards"].items() if c.name == card.name}
    if same & set(also):
        for a in card.abilities:
            for st in a.st:
                for e in st["effects"]:
                    if e.get("action") == 382 and e.get("target") not in THIS_CARD:
                        out.append((a.index, "double clan", f"action 382 on {hex(e.get('target', 0))} gives 'also a clan' "
                                    "to units that carry their own hidden 382 row for this vanguard: two statuses sum "
                                    "their clans (15 + 15 = 30, not Link Joker; donor recheck 2026-11-15)"))
    return out


def rows_of(card):
    """[(ability, text)] for the printed paragraphs (hidden rows ride with the row that gives them)."""
    texts = cb.ability_texts(card)
    return [(a, texts.get(a.index, "")) for a in sorted(card.abilities, key=lambda a: a.index)
            if a.kind != 0 and texts.get(a.index)]


def mod_texts():
    """{card id: [ability texts]} from mods/<id>/data/cards.json (the printed text the specs give)."""
    out, mods = {}, {}
    for f in sorted(d / "data" / "cards.json" for d in cdb.mod_dirs() if (d / "data" / "cards.json").exists()):
        for c in json.loads(f.read_text(encoding="utf-8")):
            ab = ((c.get("text") or {}).get("en") or {}).get("abilities") or []
            out[c["card_id"]] = ab
            mods[c["card_id"]] = f.parent.parent.name
    return out, mods


def spec_sources():
    """{card code: {ability index: source row 'CODE#i'}} from the set specs (Modding Stuff/sets/*/cards)."""
    out = {}
    for f in (cdb.WORK / "sets").glob("*/cards/*/*.json"):
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
        except Exception:                                  # noqa: BLE001
            continue
        out[s.get("code")] = {i: a.get("from") for i, a in enumerate(s.get("abilities", [])) if isinstance(a, dict)}
    return out


def run(db=None):
    db = db or cdb.load_db()
    cards = db["cards"]
    texts, mods = mod_texts()
    # retail base rate: the same rules on the game's own rows, per regulation
    base = {cdb.VINTAGE: collections.Counter(), cdb.STANDARD: collections.Counter()}
    nret = collections.Counter()
    by_code = {c.code: c for c in cards.values() if not c.mod}
    retail_warn = {}
    for c in cards.values():
        if c.mod:
            continue
        for a, text in rows_of(c):
            nret[c.reg] += 1
            ws = check(c, a, text, db)
            retail_warn[(c.code, a.index)] = {r for r, _m in ws}
            for r in {r for r, _m in ws}:
                base[c.reg][r] += 1
    srcs = spec_sources()
    findings = []
    for cid, abil_texts in texts.items():
        c = cards.get(cid)
        if c is None:
            continue
        vis = [a for a in sorted(c.abilities, key=lambda a: a.index) if a.kind != 0]
        for a, text in zip(vis, abil_texts):
            for rule, msg in check(c, a, text, db):
                src = (srcs.get(c.code) or {}).get(a.index)
                inherited = False
                if src and "#" in str(src):
                    code, _, i = str(src).partition("#")
                    inherited = rule in retail_warn.get((code, int(i) if i.isdigit() else -1), set())
                rate = base[c.reg][rule] / nret[c.reg] if nret[c.reg] else 0
                findings.append({"mod": mods[cid], "card": cid, "code": c.code, "name": c.name, "nation": c.nation,
                                 "clan": c.clan, "ability": a.index, "rule": rule, "message": msg, "text": text,
                                 "source": src, "inherited": inherited, "retail_rate": round(rate, 4)})
    also = also_clan_vanguards(cards)
    for cid in texts:
        c = cards.get(cid)
        if c is None:
            continue
        for idx, rule, msg in check_card(c, db, also):
            findings.append({"mod": mods[cid], "card": cid, "code": c.code, "name": c.name, "nation": c.nation,
                             "clan": c.clan, "ability": idx, "rule": rule, "message": msg, "text": "",
                             "source": None, "inherited": False, "retail_rate": 0})
    return findings, {r: {k: v / nret[r] for k, v in base[r].items()} for r in base}


def main(args):
    findings, base = run()
    by = collections.Counter((f["mod"], f["rule"]) for f in findings)
    print(f"{len(findings)} warnings on mod rows")
    for (mod, rule), n in sorted(by.items()):
        print(f"  {mod:24} {rule:12} {n}")
    print("retail base rates:", {cdb.REG_NAME[r]: {k: round(v, 3) for k, v in d.items()} for r, d in base.items()})
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump({"findings": findings, "base": {cdb.REG_NAME[r]: d for r, d in base.items()}}, f, indent=1)
        print(f"-> {args.out}")
