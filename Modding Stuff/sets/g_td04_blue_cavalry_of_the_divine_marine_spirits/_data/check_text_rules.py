"""Read every built BT17 row against what its printed text says and list what looks different: trigger event,
circles, Limit Break, 1/Turn, "you may", costs, power / critical amounts, durations, clan vanguard, battle number.
Copied game rows can be wrong too (retail PR/0079 Tidal Assault used event 11, "attacked", for "attacked a vanguard"),
so this checks the built rows, not where they came from. Warnings are leads to read by hand, not verdicts.

python -E -X utf8 check_text_rules.py [--retail]     --retail: run the same rules over the game's vintage rows (base rate)
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402

ROW = 7144
CIRCLES = {"VC": 1, "RC": 2, "GC": 3, "Damage Zone": 19, "Drop zone": 9, "Drop Zone": 9, "Soul": 7, "Hand": 6}

# (text pattern on the trigger clause, expected event low words)
EVENTS = [
    (r"end of the battle that this unit attacked a vanguard", {123}),
    (r"end of the battle that this unit attacked\b(?! a vanguard)", {11}),
    (r"end of the battle that this unit boosted", {21}),
    (r"this unit's attack hits a vanguard", {14}),
    (r"this unit's attack hits\b(?! a vanguard)", {24}),
    (r"this unit attacks a vanguard", {12}),
    (r"when this unit attacks\b(?! a vanguard)", {3}),
    (r"when this unit boosts", {7, 118}),
    (r"when this unit is placed on \{VC\} or \{RC\}", {1, 2}),
    (r"when this unit is placed on \{RC\} from your hand", {19}),
    (r"when this unit is placed on \{RC\}(?! from)", {2}),
    (r"when this unit is placed on \{VC\}(?! or)", {1}),
    (r"when this unit is placed on \{GC\}", {6}),
    (r"beginning of your ride phase", {9}),
    (r"beginning of your main phase", {10}),
    (r"beginning of your battle phase", {204, 15}),
    (r"when your rear-guard attacks", {176}),
]


def clan_ids():
    out = {}
    for d in (GAME / "Modding Stuff/sets/g_td04_blue_cavalry_of_the_divine_marine_spirits/cards", GAME / "Modding Stuff/sets/bt14/cards", GAME / "Modding Stuff/sets/bt13/cards"):
        for f in d.glob("*/*.json"):
            s = json.loads(f.read_text(encoding="utf-8"))
            out[f.parent.name.replace("_", " ").title()] = s["stats"]["clan"]
    return out


def rows_of(path):
    data = path.read_bytes()
    rows = defaultdict(dict)
    for k in range(0, len(data), ROW):
        f = abilities.decode(data[k:k + ROW])
        rows[f["card_id"]][f.get("index", 0)] = f
    return rows


def entries(f, part):
    """[(step, i, {field: value})] for 'effects' / 'costs' / 'conditions' / 'selects'."""
    out = defaultdict(dict)
    for k, v in f.items():
        m = re.match(rf"steps\[(\d)\]\.{part}\[(\d)\]\.(\w+)$", k)
        if m:
            out[(int(m[1]), int(m[2]))][m[3]] = v
    return [(s, i, e) for (s, i), e in sorted(out.items())]


def check(text, f, own_clan, clans):
    warn = []
    t = text.replace("−", "-")
    head = re.match(r"\{(AUTO|ACT|CONT)\}((?:\{\{[^}]*\}(?:/\{[^}]*\})*\})|\{[A-Za-z ]+\})?", t)
    if not head:
        return warn
    kind = {"CONT": 1, "AUTO": 2, "ACT": 3}[head[1]]
    if f.get("kind") != kind:
        warn.append(f"kind {f.get('kind')} != {kind}")
    if re.search(r"^\{(AUTO|CONT)\}:(Forerunner|Lord|Sentinel)", t):
        return warn
    if head[2]:
        want = {CIRCLES[c] for c in re.findall(r"\{(VC|RC|GC)\}", head[2])} or {CIRCLES.get(head[2].strip("{}"))}
        n = f.get("circle_count", 0)
        got = {(f.get("circle", 0) >> (16 * i)) & 0xffff for i in range(n)}
        if want != got:
            warn.append(f"circles {sorted(got)} != text {sorted(want)}")
    lb = re.search(r"\{LB:(\d+)\}", t)
    if lb and (f.get("active_kind") != 1 or f.get("active_value") != int(lb[1])):
        warn.append(f"LB{lb[1]} but active_kind {f.get('active_kind')} value {f.get('active_value')}")
    if not lb and f.get("active_kind") == 1:
        warn.append(f"no LB in text but active_value {f.get('active_value')}")
    # the ability's own clause: drop quoted granted abilities
    own = re.sub(r'"\{(AUTO|ACT|CONT)\}.*?"', '"GRANT"', t)
    if kind == 2:
        evs = {f.get(f"triggers[{i}].event", 0) & 0xffff for i in range(4)} - {0}
        clause = own.split("]", 1)[-1] if own.split(":", 1)[-1].lstrip().startswith("[") else own
        for pat, want in EVENTS:
            if re.search(pat, clause.split(",")[0] if "When" in clause[:60] else clause, re.I):
                if not evs & want:
                    warn.append(f"event {sorted(evs)} but text '{pat}' wants {sorted(want)}")
                break
        once = "1/Turn" in own or "cannot be used for the rest of that turn" in own
        if once != bool(f.get("flags", 0) & 1):
            warn.append(f"1/Turn text {once} flags {f.get('flags', 0):#x}")
        may = re.search(r"you may pay the cost|you may ", own) is not None
        if "you may pay the cost" in own and not f.get("flags", 0) & 0x10000:
            warn.append("'you may pay the cost' but no optional flag 0x10000")
        if not may and f.get("flags", 0) & 0x10000:
            warn.append("optional flag but text has no 'you may'")
    if kind == 3 and f.get("flags", 0) & 1 != ("1/Turn" in own):
        warn.append(f"ACT 1/Turn text {'1/Turn' in own} flags {f.get('flags', 0):#x}")
    # costs
    costs = [e for _, _, e in entries(f, "costs") if e.get("cost", 0) & 0xffff != 0x12]
    want = Counter()
    cost_text = re.match(r"[^\[]*?:\s*\[([^\]]*)\]", own)
    ct = cost_text[1] if cost_text else ""
    for m in re.finditer(r"\{CB:(\d+)\}", ct):
        want[(1, int(m[1]))] += 1
    for m in re.finditer(r"\{SB:(\d+)\}", ct):
        want[(2, int(m[1]))] += 1
    got = Counter((e["cost"] & 0xffff, e["cost"] >> 16) for e in costs if e.get("cost", 0) & 0xffff in (1, 2))
    if want != got:
        warn.append(f"CB/SB costs {dict(got)} != text {dict(want)}")
    if not ct and costs and kind != 1:
        warn.append(f"row has costs {[hex(e['cost']) for e in costs]} but text has none")
    if ct and not costs:
        warn.append(f"text cost [{ct[:50]}] but row has no costs")
    # power / critical / durations in the row's own effects
    effs = [e for _, _, e in entries(f, "effects")]
    pw_row = sorted(abs(e.get("amount", 0)) for e in effs if e.get("action") == 1)
    pw_txt = sorted(int(x) for x in re.findall(r"(?:\{POWER\}|\{i:11\}-?)\+?(\d+)", re.sub(r'"GRANT"', "", own)))
    if sorted(set(pw_row)) != sorted(set(pw_txt)) and "for each" not in own:
        warn.append(f"power {pw_row} != text {pw_txt}")
    cr_row = sorted(e.get("amount", 0) for e in effs if e.get("action") == 3)
    cr_txt = sorted(int(x) for x in re.findall(r"\{CRIT\}\+?(\d+)", own))
    if sorted(set(cr_row)) != sorted(set(cr_txt)):
        warn.append(f"critical {cr_row} != text {cr_txt}")
    durs = {e.get("duration", 0) & 0xffff for e in effs if e.get("action") in (1, 2, 3, 88, 18)}
    if "until end of that battle" in own and 2 not in durs:
        warn.append(f"'end of that battle' but durations {sorted(durs)}")
    if "until end of that battle" not in own and 2 in durs:
        warn.append("duration 2 (battle) but text has no 'end of that battle'")
    if "until end of turn" in own and 1 not in durs and kind != 1:
        warn.append(f"'until end of turn' but durations {sorted(durs)}")
    if "until end of turn" not in own and "until end of that turn" not in own and 1 in durs:
        warn.append("duration 1 (turn) but text has no 'until end of turn'")
    # "if you have a <<Clan>> vanguard"
    conds = [e for _, _, e in entries(f, "conditions")]
    for name in re.findall(r"if you have an? <<([^>]+)>> vanguard", own):
        cid = clans.get(name)
        if cid and not any(c.get("zone") == 0x20001 and c.get("filter") == 16 and c.get("filter_value") == cid for c in conds):
            warn.append(f"no <<{name}>> vanguard condition (clan {cid})")
    vg = [c for c in conds if c.get("zone") == 0x20001 and c.get("filter") == 16]
    if vg and "vanguard" not in own:
        warn.append("clan vanguard condition but text has none")
    # "it is the Nth battle of that turn [or more]"
    nth = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
    for word, more in re.findall(r"it is the (\w+) battle of that turn( or more)?", own):
        k53 = [c for c in conds if c.get("kind") == 53]
        ok = any(c.get("count") == nth.get(word) and (c.get("count_compare", 0) & 0xffff) == (1 if more else 5) for c in k53)
        if not ok:
            warn.append(f"'{word} battle{more}' but kind-53 conditions {[(c.get('count'), c.get('count_compare')) for c in k53]}")
    for m in re.finditer(r"\{(SC|CC)\}?:?(\d+)\}?", own):
        pass
    sc = re.findall(r"\{SC:(\d+)\}", own)
    if sc and not any(e.get("action") == 7 and e.get("amount") == int(sc[0]) for e in effs):
        warn.append(f"SC{sc[0]} but no soul charge {sc[0]}")
    draws = re.findall(r"draw (a|two|three) cards?", own)
    if draws:
        n = {"a": 1, "two": 2, "three": 3}[draws[0]]
        if not any(e.get("action") == 5 and e.get("amount") == n for e in effs):
            warn.append(f"draw {n} but draws {[e.get('amount') for e in effs if e.get('action') == 5]}")
    if "your opponent" not in own and any((e.get("zone", 0) >> 16) in () for e in effs):
        pass
    return warn


def retail(clans):
    import tempfile
    import modtool
    import tbb
    modtool.set_home(tempfile.mkdtemp(prefix="gtd_rules_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    codes = {cid: code for code, cid in modtool.code_ids(arc).items()}
    kinds, n = Counter(), 0
    samples = defaultdict(list)
    for _, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            f = abilities.decode(r)
            code = codes.get(f["card_id"], "")
            k = f.get("index", 0)
            s = en.sections[4 + k] if 4 + k < 12 else None
            text = abilities.plain(s.get(f["card_id"])) if isinstance(s, tbb.Mtbl) and s.get(f["card_id"]) else ""
            if not code or code.startswith("D-") or not text:
                continue
            n += 1
            for w in check(text.replace("\u0001", ""), f, 0, clans):
                key = re.sub(r"[\d\[\],]+", "#", w)[:70]
                kinds[key] += 1
                samples[key].append(f"{code}#{k}")
    for key, c in kinds.most_common():
        print(f"{c:5}  {key}   e.g. {', '.join(samples[key][:4])}")
    print(f"\n{n} vintage rows")


def main():
    clans = clan_ids()
    if "--retail" in sys.argv:
        return retail(clans)
    rows = rows_of(GAME / "Modding Stuff/output/test_mods/vintage_g_td04/compiled/ability_rows.bin")
    n = bad = 0
    for d in ("g_td04_blue_cavalry_of_the_divine_marine_spirits",):
        if not (GAME / "Modding Stuff/sets" / d / "cards").exists():
            continue
        for path in sorted((GAME / "Modding Stuff/sets" / d / "cards").glob("*/*.json")):
            s = json.loads(path.read_text(encoding="utf-8"))
            if s.get("_printing_of"):
                continue
            for i, a in enumerate(s["abilities"]):
                if a.get("_hidden") or not a.get("text"):
                    continue
                f = rows.get(s["id"], {}).get(i)
                n += 1
                if not f:
                    print(f"{s['code']} #{i}: NO ROW")
                    bad += 1
                    continue
                w = check(a["text"], f, s["stats"]["clan"], clans)
                if w:
                    bad += 1
                    print(f"{s['code']} #{i} {s['name']}: " + "; ".join(w))
    print(f"\n{bad} of {n} rows with warnings")


if __name__ == "__main__":
    main()
