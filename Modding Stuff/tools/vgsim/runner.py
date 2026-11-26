"""Play N fights between two decks and write logs + a summary.

Output folder (default tools/vgsim/runs/<reg>_<a>_vs_<b>_<p1>_<p2>):
  game_0001.log ...   full readable logs of the first --log-games fights
  results.csv         one row per fight
  summary.md          win rates, lengths, end reasons, triggers, stubbed abilities that fired, errors
"""
from __future__ import annotations

import collections
import csv
import json
import time
import traceback
from pathlib import Path

from . import carddb as cdb
from .engine import Game
from .players import PLAYERS
from .viewer import write_viewer


def make_agent(name, seed, deck):
    """greedy / random, look / look:W/R (lookahead.py: width W, R play-outs per move), or lua (the game's CPU AI of
    the deck's recipe) / lua:NNNN (that AI file)."""
    if name == "lua" or name.startswith("lua:"):
        from .lua_ai import LuaAIPlayer
        ai = int(name[4:]) if name.startswith("lua:") else deck.ai_file
        if not ai:
            raise SystemExit(f"{deck.name} has no CPU AI (recipe header AI 0): use --p lua:NNNN")
        return LuaAIPlayer(ai, seed)
    if name == "look" or name.startswith("look:"):
        from .lookahead import LookaheadPlayer
        kw = {}
        if ":" in name:
            w, r = name.split(":", 1)[1].split("/")
            kw = {"width": int(w), "rollouts": int(r)}
        return LookaheadPlayer(seed=seed, **kw)
    return PLAYERS[name](seed)


def agents_for(p1, p2, s, decks=(None, None)):
    return [make_agent(p1, s * 2 + 1, decks[0]), make_agent(p2, s * 2 + 2, decks[1])]


def ai_reports(agents):
    """{P1/P2: report} of the Lua AI players of a fight."""
    return {f"P{k + 1}": a.report() for k, a in enumerate(agents) if hasattr(a, "report")}


def game_seed(seed, k):
    return seed * 100003 + k


def view_game(folder, game_no):
    """Replay fight `game_no` (1-based) of a finished run and write its viewer next to the logs."""
    folder = Path(folder)
    meta = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    db = cdb.load_db()
    deck0, deck1 = cdb.load_deck(meta["a"], meta["reg"], db), cdb.load_deck(meta["b"], meta["reg"], db)
    k = game_no - 1
    if not 0 <= k < meta["games"]:
        raise SystemExit(f"this run has {meta['games']} fights")
    s = game_seed(meta["seed"], k)
    g = play(db, deck0, deck1, agents_for(meta["p1"], meta["p2"], s, (deck0, deck1)), seed=s, first=k % 2, log=True,
             trace=True)
    from .art import Art
    return write_viewer(g, deck0, deck1, folder, game_no, art=Art(db))

HERE = Path(__file__).resolve().parent


def play(db, deck0, deck1, agents, seed, first, log=True, check=False, trace=False):
    g = Game(db, deck0, deck1, seed=seed, first=first, log=log, trace=trace)
    while not g.over:
        moves = g.legal_moves()
        if not moves:
            raise RuntimeError(f"no legal moves in {g.pending}")
        m = agents[g.decider].choose(g, moves)
        g.apply(m)
        if check:
            g.validate()
    g.validate()
    return g


def run(reg, a, b, games, p1="greedy", p2="greedy", seed=1, log_games=3, out=None, check=False, quiet=False,
        view=0):
    db = cdb.load_db()
    deck0, deck1 = cdb.load_deck(a, reg, db), cdb.load_deck(b, reg, db)
    for d in (deck0, deck1):
        if d.problems:
            print(f"warning: {d.name}: {'; '.join(d.problems)}")
    out = Path(out) if out else HERE / "runs" / f"{cdb.REG_NAME[reg]}_{a}_vs_{b}_{p1}_{p2}"
    out.mkdir(parents=True, exist_ok=True)
    for pattern in ("game_*.log", "view_*.html", "trace_*.json", "lua_ai.jsonl"):
        for old in out.glob(pattern):
            old.unlink()
    # enough to replay any fight of this run later (`vgsim view <folder> --game N`)
    (out / "run.json").write_text(json.dumps({"reg": reg, "a": a, "b": b, "games": games, "p1": p1, "p2": p2,
                                              "seed": seed}), encoding="utf-8")
    rows, errors = [], []
    art = None
    if view:
        from .art import Art
        art = Art(db)                      # one instance: the thumbnails are cached across the fights
    abilities, unknown = collections.Counter(), collections.Counter()
    triggers = collections.Counter()
    ai = {"P1": [], "P2": []}
    ai_file = None
    t0 = time.time()
    for k in range(games):
        s = game_seed(seed, k)
        agents = agents_for(p1, p2, s, (deck0, deck1))
        log = k < log_games or k < view
        try:
            g = play(db, deck0, deck1, agents, seed=s, first=k % 2, log=log, check=check, trace=k < view)
        except Exception:
            errors.append((k + 1, s, traceback.format_exc()))
            continue
        reps = ai_reports(agents)
        if reps:
            if ai_file is None:
                ai_file = open(out / "lua_ai.jsonl", "w", encoding="utf-8")
            ai_file.write(json.dumps({"game": k + 1, "seed": s, **reps}) + "\n")
            for who, r in reps.items():
                ai[who].append(r)
        if k < view:
            write_viewer(g, deck0, deck1, out, k + 1, art=art)
        summ = g.summary()
        rows.append({"game": k + 1, "seed": s, "first": f"P{summ['first'] + 1}",
                     "winner": "draw" if summ["winner"] == -1 else f"P{summ['winner'] + 1}",
                     "reason": summ["reason"], "turns": summ["turns"], "damage_p1": summ["damage"][0],
                     "damage_p2": summ["damage"][1], "decisions": summ["decisions"], "attacks": summ["attacks"],
                     "sentinels": summ["sentinels"], "persona_rides": summ["persona_rides"],
                     "orders": summ["orders"], "acts": summ["acts"], "locks": summ["locks"],
                     "multi_attacks": summ["multi_attacks"], "g_assists": summ["g_assists"]})
        abilities.update(g.stats["abilities"])
        unknown.update(g.stats["unknown"])
        triggers.update(g.stats["triggers"])
        if log:
            (out / f"game_{k + 1:04d}.log").write_text("\n".join(g.log_lines) + "\n", encoding="utf-8")
    secs = time.time() - t0
    if ai_file is not None:
        ai_file.close()
    with open(out / "results.csv", "w", newline="", encoding="utf-8") as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    lines = summary_md(reg, deck0, deck1, p1, p2, games, rows, errors, abilities, unknown, triggers, secs, db)
    for who, reps in ai.items():
        if reps:
            lines += lua_summary(who, reps, db)
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not quiet:
        print("\n".join(lines[:16]))
        print(f"-> {out}")
    return rows, errors, out


def lua_summary(who, reps, db):
    """The per-run Lua AI section: hook calls, errors, missing hooks, took-nothing decisions, host gaps."""
    from .lua_ai import merge_reports
    tot, samples = merge_reports(reps)
    n = len(reps)
    from .lua_ai import ai_versions
    ai = reps[0].get("ai")
    files = "; ".join(f"{p.rsplit('/', 1)[-1]} ({src} {h})" for p, src, h in ai_versions(ai)) if ai else "?"
    lines = ["", f"## {who}: game CPU AI {ai:04d} (lua_ai)" if ai else f"## {who}: game CPU AI (lua_ai)", "",
             f"- AI files: {files}",
             f"- fights {n}; hook calls {sum(tot['calls'].values())}; hook errors {sum(tot['errors'].values())} "
             f"(in {sum(1 for r in reps if r.get('errors'))} fights); missing hooks {sum(tot['missing'].values())}; "
             f"took nothing (forced, first candidate taken) {sum(tot['took_nothing'].values())}; "
             f"answers vgsim could not use {sum(tot['fallback'].values())}",
             "- cards without a row in the AI's tables (the game pre-weights 0): "
             + (", ".join(f"{db['cards'][c].code if c in db['cards'] else c} x{v}"
                          for c, v in tot["no_row"].most_common(12)) or "none"),
             "- host calls vgsim answers 0 / false: "
             + (", ".join(f"{k} x{v}" for k, v in tot["host_gaps"].most_common(12)) or "none"), "",
             "| hook | calls | errors | missing | took nothing | passed (all 0, may pass) |", "|---|---|---|---|---|---|"]
    for h, c in tot["calls"].most_common():
        lines.append(f"| {h} | {c} | {tot['errors'].get(h, 0)} | {tot['missing'].get(h, 0)} | "
                     f"{tot['took_nothing'].get(h, 0)} | {tot['passed'].get(h, 0)} |")
    for what, title in (("errors", "Hook errors"), ("took_nothing", "Took nothing (candidates)"),
                        ("fallback", "Answers vgsim could not use")):
        if samples[what]:
            lines += ["", f"### {title}", ""]
            for h, xs in samples[what].items():
                for x in xs:
                    lines.append(f"- {h}: {x}")
    return lines


def summary_md(reg, deck0, deck1, p1, p2, games, rows, errors, abilities, unknown, triggers, secs, db):
    n = len(rows)
    wins = collections.Counter(r["winner"] for r in rows)
    first_wins = sum(1 for r in rows if r["winner"] == r["first"])
    reasons = collections.Counter(r["reason"] for r in rows)
    avg = lambda key: sum(r[key] for r in rows) / n if n else 0
    by_code = {c.code: c for c in db["cards"].values()}
    lines = [f"# vgsim: {cdb.REG_NAME[reg]} {deck0.recipe} vs {deck1.recipe}", "",
             f"- P1 {deck0.name} ({p1})", f"- P2 {deck1.name} ({p2})",
             f"- fights: {games} played, {n} finished, {len(errors)} errors, {secs:.1f} s",
             f"- wins: P1 {wins['P1']}, P2 {wins['P2']}, draws {wins['draw']}; "
             f"the player going first won {first_wins}",
             f"- average turns {avg('turns'):.1f}, decisions {avg('decisions'):.0f}, attacks {avg('attacks'):.1f}, "
             f"sentinels used {avg('sentinels'):.2f}, persona rides {avg('persona_rides'):.2f}, "
             f"G assists {avg('g_assists'):.2f}, orders {avg('orders'):.2f}, ACTs {avg('acts'):.2f}, "
             f"locks {avg('locks'):.2f}, multi-target attacks {avg('multi_attacks'):.2f}",
             "- end reasons: " + ", ".join(f"{k} {v}" for k, v in reasons.most_common()),
             "- triggers revealed: " + ", ".join(f"{k} {v}" for k, v in triggers.most_common()), "",
             "- codes the interpreter met but does not know: "
             + (", ".join(f"{k[0]} {k[1]} x{v}" for k, v in unknown.most_common()) or "none"), "",
             "## Abilities resolved (AUTO, ACT, order, trigger text)", "",
             "| card | ability | times | name |", "|---|---|---|---|"]
    for (code, idx), cnt in sorted(abilities.items(), key=lambda kv: (-kv[1], kv[0])):
        c = by_code.get(code)
        lines.append(f"| {code} | #{idx} | {cnt} | {c.name if c else ''} |")
    if errors:
        lines += ["", "## Errors", ""]
        for k, s, tb in errors[:5]:
            lines += [f"fight {k} (seed {s}):", "```", tb.strip(), "```"]
    return lines
