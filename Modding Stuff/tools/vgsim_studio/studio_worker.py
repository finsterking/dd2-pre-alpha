"""vgsim Studio worker: the heavy jobs, run by studio_server.py in their own process (the window never waits on them).

    python -E -X utf8 studio_worker.py matchup <job dir>            N fights between any two decks -> result.json, report.md
    python -E -X utf8 studio_worker.py watch <job dir> <fight no>   that fight again with a trace -> view_NNNN.html
    python -E -X utf8 studio_worker.py hunt <job dir>               card-effect hunt on the chosen decks -> result.json
    python -E -X utf8 studio_worker.py scenario <job dir>           every ability forced on a set-up board -> result.json

<job dir>/spec.json holds the job's settings. Progress goes to stdout as "PROGRESS done total" lines, so the window can
draw a bar. Nothing here writes into vgsim's own folders: every result lands in the job dir.
"""
from __future__ import annotations

import collections
import json
import re
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))

from vgsim import carddb as cdb  # noqa: E402
from vgsim import decklists  # noqa: E402


def say(*parts):
    print(*parts, flush=True)


def progress(done, total, note=""):
    say(f"PROGRESS {done} {total} {note}".rstrip())


# ---------------------------------------------------------------------- decks
def deck_from_ref(ref, db):
    """A fight-ready Deck from a deck reference: {"source": "mine", "id": "mine_44_..."}, {"source": "cpu", "reg": 2,
    "id": 290} or {"source": "list", "path": "..."}."""
    src = ref["source"]
    if src == "mine":
        for did, deck in decklists.library_decks(db, reg=int(ref.get("reg", cdb.VINTAGE))):
            if did == ref["id"]:
                return deck
        raise SystemExit(f"deck {ref['id']} is no longer in the DD2 deck library")
    if src == "cpu":
        return cdb.load_deck(int(ref["id"]), int(ref["reg"]), db)
    if src == "list":
        return decklists.load(Path(ref["path"]), db, int(ref["reg"]) if ref.get("reg") else None)
    if src == "gen":                                       # a G set hunt's generated deck (hunt.generate, rebuilt here)
        from vgsim import hunt
        for did, deck, _cover in hunt.generate(db)[0]:
            if did == ref["id"]:
                return deck
        raise SystemExit(f"generated deck {ref['id']} is gone (its set changed?)")
    raise SystemExit(f"unknown deck source {src}")


def players_label(p):
    return {"greedy": "Simple AI", "random": "Random"}.get(p, "Game CPU AI" if p == "lua" else
                                                           f"Game CPU AI {p[4:]}" if p.startswith("lua:") else p)


# ---------------------------------------------------------------------- matchup
def matchup(job):
    from vgsim.runner import agents_for, ai_reports, game_seed, play
    spec = json.loads((job / "spec.json").read_text(encoding="utf-8"))
    db = cdb.load_db()
    d0, d1 = deck_from_ref(spec["a"], db), deck_from_ref(spec["b"], db)
    for d in (d0, d1):
        if d.problems:
            say(f"warning: {d.name}: {'; '.join(d.problems)}")
    n, seed, check = int(spec.get("n", 100)), int(spec.get("seed", 1)), bool(spec.get("check"))
    p1, p2 = spec.get("p1", "greedy"), spec.get("p2", "greedy")
    rows, errors = [], []
    abilities, unknown = collections.Counter(), collections.Counter()
    t0 = time.time()
    progress(0, n, "starting")
    for k in range(n):
        s = game_seed(seed, k)
        try:
            agents = agents_for(p1, p2, s, (d0, d1))
            g = play(db, d0, d1, agents, seed=s, first=k % 2, log=False, check=check)
        except SystemExit as ex:
            errors.append({"fight": k + 1, "seed": s, "error": str(ex)})
            break
        except Exception as ex:                          # noqa: BLE001 - a crash is a result
            errors.append({"fight": k + 1, "seed": s, "error": f"{type(ex).__name__}: {ex}",
                           "where": traceback.format_exc().strip().splitlines()[-3:]})
            continue
        summ = g.summary()
        rows.append({"fight": k + 1, "seed": s, "first": summ["first"], "winner": summ["winner"],
                     "reason": summ["reason"], "turns": summ["turns"], "damage": summ["damage"],
                     "attacks": summ["attacks"], "decisions": summ["decisions"]})
        abilities.update({f"{code}#{idx}": v for (code, idx), v in g.stats["abilities"].items()})
        unknown.update({" ".join(map(str, key)) if isinstance(key, tuple) else str(key): v
                        for key, v in g.stats["unknown"].items()})
        reps = ai_reports(agents)
        if reps:
            rows[-1]["ai"] = {w: {"errors": sum(r.get("errors", {}).values()) if isinstance(r.get("errors"), dict) else 0}
                              for w, r in reps.items()}
        if (k + 1) % max(1, n // 50) == 0 or k + 1 == n:
            progress(k + 1, n, f"{d0.name} vs {d1.name}")
    secs = time.time() - t0
    wins = collections.Counter(r["winner"] for r in rows)
    first_wins = sum(1 for r in rows if r["winner"] == r["first"])
    reasons = collections.Counter(r["reason"] for r in rows)
    by_code = {}
    for c in db["cards"].values():
        by_code.setdefault(c.code, c)

    def ab_name(key):
        code, _, idx = key.rpartition("#")
        c = by_code.get(code)
        return f"{code} {c.name} #{idx}" if c else key

    top = [{"ability": k, "name": ab_name(k), "times": v} for k, v in abilities.most_common(25)]
    res = {"kind": "matchup", "a": {"name": d0.name, "player": players_label(p1)},
           "b": {"name": d1.name, "player": players_label(p2)}, "fights": n, "finished": len(rows),
           "errors": errors, "wins_a": wins.get(0, 0), "wins_b": wins.get(1, 0), "draws": wins.get(-1, 0),
           "first_player_wins": first_wins, "reasons": dict(reasons),
           "avg_turns": round(sum(r["turns"] for r in rows) / len(rows), 1) if rows else 0,
           "avg_attacks": round(sum(r["attacks"] for r in rows) / len(rows), 1) if rows else 0,
           "seconds": round(secs, 1), "rows": rows, "top_abilities": top,
           "unknown_codes": dict(unknown.most_common(20))}
    (job / "result.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    pa = 100.0 * res["wins_a"] / len(rows) if rows else 0
    md = [f"# Matchup: {d0.name} vs {d1.name}", "",
          f"- **{d0.name}** ({players_label(p1)}) won **{res['wins_a']}** of {len(rows)} ({pa:.1f} %)",
          f"- **{d1.name}** ({players_label(p2)}) won **{res['wins_b']}**, draws {res['draws']}",
          f"- the player going first won {first_wins}; average {res['avg_turns']} turns, {res['avg_attacks']} attacks",
          f"- how fights ended: " + ", ".join(f"{k} {v}" for k, v in reasons.most_common()),
          f"- crashes / errors: {len(errors)}; {secs:.0f} s; seed {seed}; state checked after every move: {check}"]
    if errors:
        md += ["", "## Errors", ""] + [f"- fight {e['fight']} (seed {e['seed']}): {e['error']}" for e in errors[:20]]
    if unknown:
        md += ["", "## Codes the simulator does not know (simulator gaps, not card bugs)", ""]
        md += [f"- {k} x{v}" for k, v in unknown.most_common(20)]
    md += ["", "## Abilities used most", ""] + [f"- {t['name']}: {t['times']}" for t in top[:15]]
    (job / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    say(f"DONE {d0.name} {res['wins_a']} - {res['wins_b']} {d1.name}")


def watch(job, fight_no):
    """Fight `fight_no` of a matchup again (same seeds = same moves) with the trace, as a viewer page."""
    from vgsim.art import Art
    from vgsim.runner import agents_for, game_seed, play
    from vgsim.viewer import write_viewer
    spec = json.loads((job / "spec.json").read_text(encoding="utf-8"))
    db = cdb.load_db()
    d0, d1 = deck_from_ref(spec["a"], db), deck_from_ref(spec["b"], db)
    k = int(fight_no) - 1
    s = game_seed(int(spec.get("seed", 1)), k)
    agents = agents_for(spec.get("p1", "greedy"), spec.get("p2", "greedy"), s, (d0, d1))
    progress(0, 1, "replaying the fight")
    g = play(db, d0, d1, agents, seed=s, first=k % 2, log=True, trace=True)
    path = write_viewer(g, d0, d1, job, k + 1, art=Art(db))
    progress(1, 1)
    say(f"VIEW {path}")


# ---------------------------------------------------------------------- card checks
def probe_summary(folder, db):
    """Per ability of every mod card the hunt played: fired / never and why, odd behaviour, crashes."""
    from vgsim.bugreport import mod_of_cards
    cards = db["cards"]
    mods = mod_of_cards()
    c, why, played, crashes, decks = (collections.defaultdict(collections.Counter),
                                      collections.defaultdict(collections.Counter), collections.Counter(), [], [])
    for f in sorted(Path(folder).glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        if "probe" not in r:
            crashes.append({"deck": r.get("deck"), "error": r.get("fatal")})
            continue
        decks.append({"id": r["deck"], "name": r.get("name"), "fights": r.get("n"), "crashes": len(r.get("crashes", [])),
                      "wins": r.get("wins")})
        for k, v in r["probe"]["c"].items():
            c[k].update(v)
        for k, v in r["probe"]["why"].items():
            why[k].update(v)
        for x in r.get("crashes", []):
            crashes.append(dict(x, deck=r["deck"]))
        for cid in r.get("cards", []):
            played[cid] += r.get("n", 0)
    rows = []
    odd_flags = ("1/Turn printed", "Counter Blast", "Soul Blast", "cost paid, every", "resolved 4+")
    for cid in sorted(played, key=lambda x: (cards[x].code if x in cards else str(x))):
        card = cards.get(cid)
        if card is None or cid not in mods:
            continue
        for a in card.abilities:
            if a.kind == 0:
                continue
            k = f"{cid}#{a.index}"
            cc, ww = c.get(k, collections.Counter()), why.get(k, collections.Counter())
            fired = cc.get("started", 0) + cc.get("cont applied", 0)
            odd = {x: n for x, n in cc.items() if x.startswith(odd_flags)}
            gaps = {x: n for x, n in cc.items() if x.startswith("NOT IMPLEMENTED")}
            status = "odd" if odd else "gap" if gaps else "fired" if fired else "never"
            rows.append({"card": cid, "code": card.code, "name": card.name, "mod": mods.get(cid), "ability": a.index,
                         "kind": {1: "CONT", 2: "AUTO", 3: "ACT", 4: "order"}.get(a.kind, str(a.kind)),
                         "fired": fired, "fights": played[cid], "status": status, "odd": odd, "gaps": gaps,
                         "why_not": ww.most_common(4)})
    return {"decks": decks, "crashes": crashes, "abilities": rows}


def hunt(job):
    from vgsim import hunt as vh
    spec = json.loads((job / "spec.json").read_text(encoding="utf-8"))
    db = cdb.load_db()
    out = job / "hunt"
    out.mkdir(exist_ok=True)
    ids = spec.get("decks") or []
    only = "^(" + "|".join(re.escape(d) for d in ids) + ")$" if ids else None
    n, jobs = int(spec.get("n", 200)), int(spec.get("jobs", 8))
    mine = spec.get("scope", "mine") == "mine"
    say(f"hunt: {'your DD2 decks' if mine else 'decks'} {', '.join(ids) or '(all)'}; {n} fights each, {jobs} workers")
    progress(0, max(1, len(ids)), "playing")
    vh.run_all(n=n, jobs=jobs, games=False, seed=int(spec.get("seed", 7)), check=not spec.get("fast"), only=only,
               out=out, mine=mine)
    res = probe_summary(out, db)
    res["kind"] = "hunt"
    res["fights_per_deck"] = n
    (job / "result.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    st = collections.Counter(r["status"] for r in res["abilities"])
    md = [f"# Card hunt: {len(res['decks'])} deck(s), {n} fights each", "",
          f"- abilities of our cards in these decks: {len(res['abilities'])}: fired {st['fired']}, never fired "
          f"{st['never']}, odd behaviour {st['odd']}, simulator gaps {st['gap']}",
          f"- crashes / broken states: {len(res['crashes'])}", "", "## Decks", ""]
    md += [f"- {d['name']}: {d['fights']} fights, {d['crashes']} crashes" for d in res["decks"]]
    for title, s in (("Odd behaviour (1/Turn twice, cost paid beyond the printed one, ...)", "odd"),
                     ("Never fired", "never"), ("Simulator gaps", "gap")):
        sel = [r for r in res["abilities"] if r["status"] == s]
        if sel:
            md += ["", f"## {title}", ""]
            for r in sel[:80]:
                det = r["odd"] or r["gaps"] or ", ".join(f"{w} x{c}" for w, c in r["why_not"]) or "its event never happened"
                md.append(f"- {r['code']} {r['name']} #{r['ability']} ({r['kind']}): {det}")
    if res["crashes"]:
        md += ["", "## Crashes", ""] + [f"- {c.get('deck')}: {c.get('error')}" for c in res["crashes"][:30]]
    (job / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    progress(1, 1)
    say(f"DONE {st['fired']} fired, {st['never']} never, {st['odd']} odd, {len(res['crashes'])} crashes")


def scenario(job):
    from vgsim import scenario as vs
    spec = json.loads((job / "spec.json").read_text(encoding="utf-8"))
    progress(0, 1, "forcing every ability")
    res = vs.run_all(only=spec.get("only") or None, mine=spec.get("scope", "mine") == "mine", out=job / "scenario.json")
    rows = []
    for key, r in res.items():
        missing, cost_missing, gaps = r.get("missing") or [], r.get("cost missing") or [], r.get("gaps") or []
        status = "problem" if (missing or cost_missing) else "gap" if gaps else "ok"
        if status == "problem" and r.get("approx"):
            status = "approx"                             # a documented approximation (the spec's _close note)
        rows.append({"key": key, "code": r.get("code"), "name": r.get("name"), "ability": r.get("ability"),
                     "deck": r.get("deck"), "result": r.get("result"), "status": status, "missing": missing,
                     "approx": r.get("approx") or "",
                     "cost_missing": cost_missing, "gaps": gaps, "notes": r.get("notes") or [],
                     "expected": r.get("expected"), "observed": r.get("observed"), "text": r.get("text")})
    rows.sort(key=lambda x: ({"problem": 0, "approx": 1, "gap": 2, "ok": 3}[x["status"]], x["code"] or "", x["ability"] or 0))
    st = collections.Counter(r["status"] for r in rows)
    out = {"kind": "scenario", "abilities": rows, "counts": dict(st)}
    (job / "result.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    md = [f"# Scenario test: {len(rows)} abilities", "",
          f"- printed effect did not happen: **{st['problem']}**; documented approximations {st['approx']}; "
          f"simulator gaps {st['gap']}; as printed {st['ok']}", ""]
    for r in rows:
        if r["status"] == "ok":
            continue
        what = "; ".join(filter(None, [("missing: " + ", ".join(map(str, r["missing"]))) if r["missing"] else "",
                                       ("cost not paid: " + ", ".join(map(str, r["cost_missing"]))) if r["cost_missing"] else "",
                                       ("gap: " + ", ".join(map(str, r["gaps"]))) if r["gaps"] else ""]))
        md.append(f"- [{r['status'].upper()}] {r['code']} {r['name']} #{r['ability']}: {what}")
    (job / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    progress(1, 1)
    say(f"DONE {st['problem']} problem(s), {st['approx']} approximation(s), {st['gap']} gaps, {st['ok']} as printed")


def negative(job):
    """Must-NOT-fire checks: LB one damage short, a vanguard of the wrong clan, placed from the wrong zone, a unit the
    trigger does not name ... (vgsim scenario.run_negatives)."""
    from vgsim import scenario as vs
    spec = json.loads((job / "spec.json").read_text(encoding="utf-8"))
    progress(0, 1, "checking that abilities stay quiet when they should")
    res = vs.run_negatives(only=spec.get("only") or None, mine=spec.get("scope", "mine") == "mine",
                           out=job / "scenario_negative.json")
    rows, n_checks, n_failed = [], 0, 0
    for key, r in res.items():
        checks = r.get("checks") or []
        failed = [c for c in checks if not c.get("ok")]
        n_checks += len(checks)
        n_failed += len(failed)
        rows.append({"key": key, "code": r.get("code"), "name": r.get("name"), "ability": r.get("ability"),
                     "deck": r.get("deck"), "text": r.get("text"), "approx": r.get("approx") or "",
                     "checks": checks, "failed": len(failed),
                     "status": ("approx" if r.get("approx") else "problem") if failed else "ok"})
    rows.sort(key=lambda x: ({"problem": 0, "approx": 1, "ok": 2}[x["status"]], x["code"] or "", x["ability"] or 0))
    out = {"kind": "negative", "abilities": rows, "checks": n_checks, "failed": n_failed}
    (job / "result.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    md = [f"# Must-not-fire checks: {len(rows)} abilities, {n_checks} checks", "",
          f"- fired when it must not: **{n_failed}** check(s)", ""]
    for r in rows:
        for c in r["checks"]:
            if not c.get("ok"):
                md.append(f"- [{r['status'].upper()}] {r['code']} {r['name']} #{r['ability']}: {c.get('check')}: {c.get('detail')}")
    (job / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    progress(1, 1)
    say(f"DONE {n_failed} of {n_checks} checks fired when they must not")


def main():
    mode, job = sys.argv[1], Path(sys.argv[2])
    if mode == "matchup":
        matchup(job)
    elif mode == "watch":
        watch(job, sys.argv[3])
    elif mode == "hunt":
        hunt(job)
    elif mode == "scenario":
        scenario(job)
    elif mode == "negative":
        negative(job)
    else:
        raise SystemExit(f"unknown mode {mode}")


if __name__ == "__main__":
    main()
