"""Game vs vgsim (2026-11-09, user: "do all 4"): read the effect log the engine writes in autoplay fights (10.6.115,
Saved Games/VGDD2/Autoplay/<time>_effects.tsv: one line per effect entry the REAL game executed, with the chosen targets) and
compare it with vgsim's reading of the same rows.

Two checks, no board reproduction needed:
1. Filters: every card the game chose for an effect is checked against the filters vgsim reads in that step's select (grade +
   compare, card name, name part, clan). A target vgsim would never allow = the game reads the row differently (Menprius: the
   game handed over grade 1 cards for a "grade 3 or greater" select).
2. Steps: per ability, the steps whose effects the game executed. A step that ran in vgsim's hunt but never in the game across
   activations whose earlier steps did run = a step the game skips (Thing Saver's soul Legion after the ride).

3. Coverage: over every run so far, which mod abilities of the played decks the game has executed at least once.

    python -E -X utf8 -m vgsim autoplay diff [EFFECTS_TSV]       (newest log by default; VGSIM_EXTRA_MODS for mods not installed)
"""
import collections
from pathlib import Path

from . import carddb as cdb
from . import interp as ip

FOLDER = Path.home() / "Saved Games" / "VGDD2" / "Autoplay"
COMPARE = {1: lambda a, b: a >= b, 2: lambda a, b: a <= b, 3: lambda a, b: a > b, 4: lambda a, b: a < b,
           5: lambda a, b: a == b, 6: lambda a, b: a != b}


def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        next(f, None)
        for ln in f:
            p = ln.rstrip("\n").split("\t")
            if len(p) < 10:
                continue
            fight, turn, player, card, ab, step, entry, action, amount, amount2 = (int(x) for x in p[:10])
            targets = []
            for t in (p[10].split() if len(p) > 10 else []):
                cid, _, zone = t.partition(":")
                targets.append((int(cid), int(zone or 0)))
            rows.append({"fight": fight, "turn": turn, "player": player, "card": card, "ability": ab, "step": step,
                         "entry": entry, "action": action, "amount": amount, "amount2": amount2, "targets": targets})
    return rows


def select_violations(db, r):
    """Targets of a logged effect that the step's select filters (as vgsim reads them) would not allow."""
    card = db["cards"].get(r["card"])
    if card is None:
        return []
    ab = next((a for a in card.abilities if a.index == r["ability"]), None)
    if ab is None or r["step"] >= len(ab.st):
        return []
    sels = ab.st[r["step"]].get("selects", [])
    if not sels or (r["effect_target_hi"] if "effect_target_hi" in r else None) is not None:
        return []
    eff = next((e for e in ab.st[r["step"]].get("effects", []) if e.get("index", 0) == r["entry"]), None)
    if eff is None or (eff.get("target", 0) >> 16) != 0x1B:   # only effects on the chosen cards
        return []
    sel = sels[0]
    out = []
    for cid, _zone in r["targets"]:
        tc = db["cards"].get(cid)
        if tc is None:
            continue
        why = []
        g, how = sel.get("grade", 0), sel.get("grade_compare", 0)
        if how in COMPARE and not COMPARE[how](tc.grade, g):
            why.append(f"grade {tc.grade} vs {('>=', '<=', '>', '<', '==', '!=')[how - 1]} {g}")
        for t, v in ((sel.get("filter", 0), sel.get("filter_value", 0)), (sel.get("filter2", 0), sel.get("filter2_value", 0))):
            t &= 0xFFFF
            if t == 16 and v and tc.clan != v:
                why.append(f"clan {tc.clan} vs {v}")
            if t == 2 and v and not cdb.has_name_part(tc, v, db["name_parts"]):
                why.append(f"no name part {v}")
        if why:
            out.append((cid, tc.code, tc.name, "; ".join(why)))
    return out


def deck_cards():
    """{library deck name: set of card ids} (tools/donor_modtool/decklib.py)."""
    import sys
    sys.path.insert(0, str(cdb.WORK / "tools" / "donor_modtool"))
    import decklib
    from .autoplay import LIBRARY
    lib = decklib.read_library(str(LIBRARY)) or {"ents": []}
    return {decklib.name(r).strip(): decklib.card_ids(r) for _i, r in lib["ents"]}


def coverage(db, folder=FOLDER):
    """Over EVERY autoplay run so far: the mod abilities (with effects) of the cards in the decks that were played, and which
    of them the real game executed at least once. A never-executed ability is a line no test has proven in the game yet."""
    decks = deck_cards()
    played, ran = set(), set()
    for res in folder.glob("*.tsv"):
        if res.name.endswith("_effects.tsv"):
            continue
        for ln in res.read_text(encoding="utf-8").splitlines()[1:]:
            p = ln.split("\t")
            if len(p) > 3 and not ln.startswith("#"):
                played.update(decks.get(p[2].strip(), ()) | decks.get(p[3].strip(), ()))
        fx = res.with_name(res.stem + "_effects.tsv")
        if fx.exists():
            ran.update((r["card"], r["ability"], r["step"]) for r in load(fx))
    want = []
    for cid in played:
        c = db["cards"].get(cid)
        if c is None or not c.mod:
            continue
        for a in c.abilities:
            for k, st in enumerate(a.st if a.kind else ()):
                if st.get("effects"):           # one line per step: a condition's branch is its own step
                    want.append((c.code, c.name, f"{a.index}.{k}", (cid, a.index, k) in ran))
    return sorted(want)


def print_coverage(db):
    cov = coverage(db)
    done = sum(1 for x in cov if x[3])
    print(f"3. game coverage (all autoplay runs): {done} of {len(cov)} mod ability steps in the played decks ran in the real game")
    never = [x for x in cov if not x[3]]
    out = FOLDER / "coverage_never_ran.txt"
    out.write_text("".join(f"{code}\t#{ab}\t{name}\n" for code, name, ab, _ in never), encoding="utf-8")
    for code, name, ab, _ in never[:30]:
        print(f"  NEVER-RAN {code} #{ab} (ability.step) {name}")
    if len(never) > 30:
        print(f"  ... {len(never) - 30} more in {out}")


def main(args):
    path = Path(args.tsv) if getattr(args, "tsv", None) else max(FOLDER.glob("*_effects.tsv"), key=lambda p: p.stat().st_mtime,
                                                                 default=None)
    if not path or not path.exists():
        raise SystemExit(f"no effect log in {FOLDER} (engine 10.6.115 autoplay writes it)")
    db = cdb.load_db()
    rows = load(path)
    print(f"{path.name}: {len(rows)} executed effects in {len({r['fight'] for r in rows})} fights")
    bad = []
    for r in rows:
        for v in select_violations(db, r):
            bad.append((r, v))
    print(f"1. filters: {len(bad)} targets the game chose that vgsim's reading of the select forbids")
    seen = set()
    for r, (cid, code, name, why) in bad:
        key = (r["card"], r["ability"], r["step"], why.split(" vs")[0])
        if key in seen:
            continue
        seen.add(key)
        c = db["cards"].get(r["card"])
        print(f"  GAME-DIFF {c.code if c else r['card']} #{r['ability']} step {r['step']}: chose {code} {name} ({why})")
    # 2. steps
    steps = collections.defaultdict(collections.Counter)
    for r in rows:
        steps[(r["card"], r["ability"])][r["step"]] += 1
    skipped = []
    for (cid, ab), cnt in steps.items():
        c = db["cards"].get(cid)
        a = next((x for x in c.abilities if x.index == ab), None) if c else None
        if a is None or not c.mod:
            continue
        ran = max(cnt)
        for k in range(len(a.st)):
            if a.st[k].get("effects") and cnt.get(k, 0) == 0 and any(cnt.get(j, 0) >= 3 for j in range(k)) and k < ran + 1:
                skipped.append((c.code, ab, k, dict(cnt)))
    print(f"2. steps: {len(skipped)} mod steps with effects the game never executed while earlier steps ran 3+ times")
    for code, ab, k, cnt in skipped[:40]:
        print(f"  STEP-SKIP {code} #{ab} step {k} (steps run: {cnt})")
    print_coverage(db)
    return 1 if bad else 0
