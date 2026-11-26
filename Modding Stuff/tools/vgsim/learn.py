"""The CPU AI learns from its own games (2026-11-11). User: "for ai training after each game look at what it did wrong
make a note and improve with each game it plays, this will make the ai learn and grow the more it plays."

Each round the deck's own Lua AI (the file vgsim reads, + what this notebook kept so far) plays --batch games against
--p2 (default greedy, mirror deck) with the coach on (train.play_one: look-ahead findings with a gap, checked on fresh
deals). After each game its mistakes go into the deck's notebook (runs/learn/<deck>/notebook.json + notebook.md):
  - empty picks: an "up to N" choice that stopped with nothing taken while cards were offered (Recorder.empty_picks)
  - coach findings: ab_use yes/no, ACTs used / skipped, picks that stopped, and board habits (main / guard patterns)
A mistake seen in --min-seen games becomes a candidate change (plan.json mechanisms: picks "best", rules yes / no /
act_no / act_yes, or an existing patch file). Each candidate plays --n paired fights against the current AI on seed set A
(train_rules.paired sign test, z >= 2) and, if it passes, on seed set B (z >= 1.5); retries move both sets by 100; only then it is kept: into the notebook
(so the next games already play with it) and into vgsim/ai_patches/plan.json for that AI number. A rejected candidate is
tried again once its mistake has been seen twice as often as when it was tested (never when it changed no fight). Nothing is installed in the game.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.learn --deck 296 --games 40          # 4 rounds of 10 games, tests after each round
    python -E -X utf8 -m vgsim.learn --deck 296 --report            # just rewrite notebook.md

Install what it kept (game closed): own AI 6NNN -> mod_pipeline/own_ai.py build on + quick_install.py --changed own_cpu_ai;
a shared AI -> mod_pipeline/ai_training.py build (+ verify) + quick_install.py --changed shared. When the AI file vgsim
reads changes (an install / rebuild), the notebook's kept list is taken as "in the file now" and cleared.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import time
from pathlib import Path

from . import carddb as cdb
from .train import cpu_recipes, deck, run_jobs
from .train_rules import EXP, ids_of, paired
from .train_vintage5 import merge_lua

ROOT = cdb.RUNS / "learn"
PLAN = cdb.HERE / "ai_patches" / "plan.json"
KEY = re.compile(r"^(\S+) #(\d+) ")
# board-habit findings (kind, chose pattern, best pattern) -> an existing patch file that changes that habit
HABITS = {("main", "end main phase", "call to back"): "boost_vanguard",
          ("guard", "guard", "no (more) guard"): "guard_enough5",
          ("ride", "ride", "no ride"): "no_reride3",
          ("guard", "no (more) guard", "guard"): "guard_at4",
          ("main", "end main phase", "call to front"): "call_front"}   # 2026-11-18 user: our CPUs leave the board thin
# not here: trigger_hit (coach "power to the attacker") lost on 9 decks 2026-11-15, 146 z -3.36; the coach's advice is a gamble


def code_idx(ab):
    m = KEY.match(ab or "")
    return (m.group(1), int(m.group(2))) if m else None


# ------------------------------------------------------------------ the AI under training
def merge_picks_lua(picks):
    """VGFIX_PICK entries merged into the table the AI file may already have (pick_rules keeps its first table)."""
    body = ", ".join(f'[{cid}] = {{[{idx}] = "{how}"}}' for code, idx, how in picks for cid in ids_of(code))
    return (f"local __newp = {{{body}}}\nVGFIX_PICK = VGFIX_PICK or {{}}\n"
            "for id, ix in pairs(__newp) do VGFIX_PICK[id] = VGFIX_PICK[id] or {}\n"
            "  for i, h in pairs(ix) do VGFIX_PICK[id][i] = h end end\n")


def spec_of(name, kept):
    """lua@... for the deck's AI + kept {"rules": [[kind, code, idx]], "picks": [[code, idx, how]], "patches": [name]}."""
    src = (merge_lua([tuple(r) for r in kept["rules"]]) if kept["rules"] else "") + \
          (merge_picks_lua(kept["picks"]) if kept["picks"] else "")
    names = []
    if src:
        EXP.mkdir(parents=True, exist_ok=True)
        h = hashlib.sha1(src.encode()).hexdigest()[:10]
        (EXP / f"learn_{name}_{h}.lua").write_text(src, encoding="utf-8")
        names = [f"_exp/learn_{name}_{h}"] + (["ability_rules"] if kept["rules"] else []) + \
                (["pick_rules"] if kept["picks"] else [])
    names += kept["patches"]
    return "lua@" + "+".join(names) if names else "lua"


def with_change(kept, cand):
    k = {key: [list(x) if isinstance(x, (list, tuple)) else x for x in v] for key, v in kept.items()}
    if cand[0] == "pick":
        k["picks"].append([cand[1], cand[2], cand[3]])
    elif cand[0] == "patch":
        k["patches"].append(cand[1])
    else:
        k["rules"].append(list(cand))
    return k


def ai_file_sig(ai):
    from .lua_ai import read_game_file
    data, where = read_game_file(f"lua/fight_ai/fight_ai_{ai:04d}.bla")
    return f"{where}:{hashlib.sha1(data).hexdigest()[:12]}"


# ------------------------------------------------------------------ the notebook
def load_book(dk_spec):
    path = ROOT / dk_spec / "notebook.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"deck": dk_spec, "games": 0, "wins": 0, "rounds": [], "mistakes": {}, "tested": {},
            "kept": {"rules": [], "picks": [], "patches": []}, "learned": [], "file_sig": None}


def mistakes_of(row, has):
    """[(mistake text, candidate or None, gap)] of one game (the CPU = player 0)."""
    out = []
    for ab, n in row["rec"][0].get("empty_picks", {}).items():
        ci = code_idx(ab)
        out += [(f"took nothing from an 'up to' pick: {ab}", ["pick", *ci, "best"] if ci else None, 0.0)] * n
    for f in row["findings"][0]:
        kind, ci = f["kind"], code_idx(f.get("ab"))
        cand = None
        if kind == "ab_use" and ci and f["pc"] != f["pb"]:
            cand = ["no" if f["pc"] == "yes" else "yes", *ci]
        elif kind == "ab_select" and ci and f["pc"] == "stop":
            cand = ["pick", *ci, "best"]
        elif kind == "main" and f.get("act") and (f["act"][0] or f["act"][1]):
            a, b = f["act"]
            if a and a != b:
                cand = ["act_no", *code_idx(a)]
            elif b:
                cand = ["act_yes", *code_idx(b)]
        elif (kind, f["pc"], f["pb"]) in HABITS:
            cand = ["patch", HABITS[(kind, f["pc"], f["pb"])]]
        if cand and cand[0] == "patch" and cand[1] in has:
            cand = None
        what = f"coach {kind}: chose {f['pc']}, better {f['pb']}" + (f" ({f['ab']})" if f.get("ab") else "") + \
            (f" ({f['act'][0] or f['act'][1]})" if kind == "main" and cand and cand[0].startswith("act") else "")
        out.append((what, cand, f["gap"]))
    return out


def review(book, row, has):
    won = row.get("winner") == 0
    book["games"] += 1
    book["wins"] += won
    seen = set()
    for what, cand, gap in mistakes_of(row, has):
        m = book["mistakes"].setdefault(what, {"times": 0, "games": 0, "gap": 0.0, "cand": cand, "last": 0})
        m["times"] += 1
        m["cand"] = cand                          # the newest mapping (a mechanism added later reaches old notes)
        m["gap"] = round(m["gap"] + gap, 2)
        m["last"] = book["games"]
        if what not in seen:
            m["games"] += 1
            seen.add(what)
    return won, len(seen)


def cand_key(c):
    return " ".join(map(str, c))


def candidates(book, min_seen, limit):
    """Mistakes seen in min_seen+ games whose change is untested, or was rejected and has been seen twice as often since."""
    by = collections.defaultdict(lambda: [0, 0.0])
    for m in book["mistakes"].values():           # two notes can point at one change (empty pick + coach): most games
        if m["cand"]:
            by[cand_key(m["cand"])][0] = max(by[cand_key(m["cand"])][0], m["games"])
            by[cand_key(m["cand"])][1] += m["gap"]
    kept = {cand_key(c) for c in book["learned"]}
    out = []
    for key, (games, gap) in by.items():
        t = book["tested"].get(key)
        if key in kept or games < min_seen or (t and (games < 2 * t["seen"] or t["up"] + t["down"] == 0)):
            continue
        cand = next(m["cand"] for m in book["mistakes"].values() if m["cand"] and cand_key(m["cand"]) == key)
        out.append((games, gap, cand))
    out.sort(key=lambda x: (-x[0], -x[1]))
    return [c for _, _, c in out[:limit]], {k: v[0] for k, v in by.items()}


# ------------------------------------------------------------------ plan.json
def plan_has(reg, ai):
    p = json.loads(PLAN.read_text(encoding="utf-8"))
    return set(p[reg].get("all", [])) | set(p[reg].get("files", {}).get(str(ai), []))


def add_to_plan(reg, ai, cand):
    p = json.loads(PLAN.read_text(encoding="utf-8"))
    sec = p[reg]
    if cand[0] == "patch":
        lst, item = sec.setdefault("files", {}).setdefault(str(ai), []), cand[1]
    elif cand[0] == "pick":
        lst, item = sec.setdefault("picks", {}).setdefault(str(ai), []), [cand[1], cand[2], cand[3]]
    else:
        lst, item = sec.setdefault("rules", {}).setdefault(str(ai), []), list(cand)
    if item not in lst:
        lst.append(item)
        PLAN.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def sharers(reg, ai):
    return [r for r in cpu_recipes(cdb.STANDARD if reg == "standard" else cdb.VINTAGE) if deck(r).ai_file == ai]


# ------------------------------------------------------------------ one learning run
POOLS = {"super": None, "super-std": cdb.STANDARD, "super-vin": cdb.VINTAGE}


CPU_POOLS = {"cpu-vin": cdb.VINTAGE, "cpu-std": cdb.STANDARD}
CPU_GATE = -1.0          # a kept change must not lose to the CPU decks (z > this; guard_more beat greedy, lost to CPUs)


def opponent(b, k):
    """--vs super / super-std / super-vin: game k meets one Super pool deck (fixed shuffle, so a paired test's two
    fights of game k meet the same deck); cpu-vin / cpu-std: one CPU deck of that regulation (the CPU gate)."""
    if b in CPU_POOLS:
        import random
        ids = cpu_recipes(CPU_POOLS[b])
        random.Random(2026).shuffle(ids)
        return ids[k % len(ids)]
    if b not in POOLS:
        return b
    import random
    from . import super_decks
    ids = sorted(super_decks.ids(POOLS[b]))
    random.Random(2026).shuffle(ids)
    return ids[k % len(ids)]


def job(a, b, p1, p2, seed, k, coach):
    return {"a": a, "b": opponent(b, k), "p1": p1, "p2": p2, "seed": seed, "k": k, "coach": coach, "gap": 1.0,
            "coach_side": [True, False], "coach_rollouts": 4}


def rows(folder):
    path = folder / "fights.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def test(name, folder, a, b, p2, base, new, n, seed, jobs, sig=""):
    # one folder per opponent + AI file: run_jobs resumes fights already in a folder, and paired() matches by deck and
    # player only, so a shared folder paired a candidate with an older AI's games or another opponent's (691, 2026-11-15)
    tag = hashlib.sha1(f"{b}|{p2}|{sig}".encode()).hexdigest()[:8]
    out = folder / f"test_{seed}_{tag}"
    run_jobs([job(a, b, p, p2, seed, k, False) for p in (base, new) for k in range(n)], out, jobs, label=f"test {seed}")
    return paired([r for r in rows(out) if r["b"] == b and r["p2"] == p2], a, base, new)


def learn(dk_spec, games, batch, n, min_seen, per_round, p2, vs, jobs, seeds=(31, 37), cpu_gate=True):
    dk = deck(dk_spec)
    reg = "standard" if dk_spec.startswith("s") else "vintage"
    ai, vs = dk.ai_file, vs or dk_spec
    folder = ROOT / dk_spec
    folder.mkdir(parents=True, exist_ok=True)
    book = load_book(dk_spec)
    book.update(name=dk.name, ai=ai, reg=reg, p2=p2, vs=vs)
    sig = ai_file_sig(ai)
    if book["file_sig"] and book["file_sig"] != sig and any(book["kept"].values()):
        print(f"AI file {ai} changed ({book['file_sig']} -> {sig}): kept changes are taken as installed", flush=True)
        book["kept"] = {"rules": [], "picks": [], "patches": []}
    book["file_sig"] = sig
    others = [r for r in sharers(reg, ai) if r != dk_spec]
    if others:
        print(f"note: AI {ai} is shared with {others}: kept changes reach those decks too", flush=True)
    for _ in range(max(1, -(-games // batch))):
        has = plan_has(reg, ai) | set(book["kept"]["patches"])
        cur = spec_of(dk_spec, book["kept"])
        start = book["games"]
        run_jobs([job(dk_spec, vs, cur, p2, 1, k, True) for k in range(start, start + batch)], folder / "games",
                 jobs, label=f"round {len(book['rounds']) + 1}: games {start + 1}-{start + batch} as {cur}")
        new = sorted((r for r in rows(folder / "games") if r["p1"] == cur and start <= r["k"] < start + batch),
                     key=lambda r: r["k"])
        w0 = book["wins"]
        for r in new:
            if r.get("error"):
                print(f"  game {r['k'] + 1}: error {r['error'].splitlines()[-1]}", flush=True)
                continue
            won, nm = review(book, r, has)
            print(f"  game {r['k'] + 1}: {'won' if won else 'lost'} in {r['turns']} turns, {nm} kinds of mistake noted",
                  flush=True)
        cands, seen = candidates(book, min_seen, per_round)
        kept_now = []
        for c in cands:
            key = cand_key(c)
            tries = book["tested"][key].get("tries", 1) if key in book["tested"] else 0   # old notes: one try
            sa, sb = seeds[0] + 100 * tries, seeds[1] + 100 * tries     # a retry on the same seeds would repeat its result
            nn, wa, wb, up, dn, z = test(dk_spec, folder, dk_spec, vs, p2, cur, spec_of(dk_spec, with_change(book["kept"], c)),
                                         n, sa, jobs, sig)
            res = {"seen": seen[key], "n": nn, "base": wa, "with": wb, "up": up, "down": dn, "z": round(z, 2),
                   "at_game": book["games"], "tries": tries + 1, "seeds": [sa, sb]}
            if z >= 2:
                nn2, wa2, wb2, up2, dn2, z2 = test(dk_spec, folder, dk_spec, vs, p2, cur,
                                                   spec_of(dk_spec, with_change(book["kept"], c)), n, sb, jobs, sig)
                res.update(confirm=[wa2, wb2, nn2], z2=round(z2, 2))
                if cpu_gate and z2 >= 1.5:                     # the CPU decks, each on its own AI
                    pool = "cpu-std" if reg == "standard" else "cpu-vin"
                    nn3, wa3, wb3, up3, dn3, z3 = test(dk_spec, folder, dk_spec, pool, "lua", cur,
                                                       spec_of(dk_spec, with_change(book["kept"], c)), n, sb + 50,
                                                       jobs, sig)
                    res.update(cpu=[wa3, wb3, nn3], z3=round(z3, 2))
            res["kept"] = z >= 2 and res.get("z2", 0) >= 1.5 and (not cpu_gate or res.get("z3", 0) > CPU_GATE)
            book["tested"][key] = res
            print(f"  tested {key}: {wa}->{wb} of {nn}, z {z:.2f}" + (f", confirm z {res['z2']}" if "z2" in res else "") +
                  (f", vs CPU decks z {res['z3']}" if "z3" in res else "") +
                  (" KEPT" if res["kept"] else ""), flush=True)
            if res["kept"]:
                book["kept"] = with_change(book["kept"], c)
                book["learned"].append(c)
                add_to_plan(reg, ai, c)
                kept_now.append(key)
                cur = spec_of(dk_spec, book["kept"])           # the next candidate is tested on top of this one
        book["rounds"].append({"round": len(book["rounds"]) + 1, "games": len(new), "wins": book["wins"] - w0,
                               "tested": [cand_key(c) for c in cands], "kept": kept_now,
                               "at": time.strftime("%Y-%m-%d %H:%M")})
        save(book)
    return book


def save(book):
    folder = ROOT / book["deck"]
    (folder / "notebook.json").write_text(json.dumps(book, indent=1, ensure_ascii=False), encoding="utf-8")
    (folder / "notebook.md").write_text(report(book), encoding="utf-8")


def report(book):
    L = [f"# What the CPU AI learned: {book.get('name') or book['deck']} (AI {book.get('ai')}, {book.get('reg')})", "",
         f"{book['games']} games reviewed vs {book.get('p2')} ({book.get('vs')}), won {book['wins']}. "
         "Kept changes are in vgsim/ai_patches/plan.json, NOT installed (own_ai.py build on / ai_training.py build, then "
         "quick_install.py with the game closed).", "", "## Rounds", "",
         "| round | games | won | tested | kept |", "|---|---|---|---|---|"]
    for r in book["rounds"]:
        L.append(f"| {r['round']} | {r['games']} | {r['wins']} | {len(r['tested'])} | {', '.join(r['kept']) or ''} |")
    L += ["", "## Learned (kept)", ""] + [f"- {cand_key(c)}" for c in book["learned"]] + (["- nothing yet"] if not book["learned"] else [])
    L += ["", "## Tested", "", "| change | seen in games | base wins | with | lost->won | won->lost | z | confirm z | kept |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, t in sorted(book["tested"].items(), key=lambda x: -x[1]["z"]):
        L.append(f"| {k} | {t['seen']} | {t['base']}/{t['n']} | {t['with']} | {t['up']} | {t['down']} | {t['z']} | "
                 f"{t.get('z2', '')} | {'yes' if t['kept'] else ''} |")
    L += ["", "## Mistakes noted (most games first)", "", "| mistake | games | times | gap sum | change to try |",
          "|---|---|---|---|---|"]
    for what, m in sorted(book["mistakes"].items(), key=lambda x: (-x[1]["games"], -x[1]["gap"]))[:60]:
        L.append(f"| {what} | {m['games']} | {m['times']} | {m['gap']} | {cand_key(m['cand']) if m['cand'] else ''} |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vgsim.learn", description=__doc__.split("\n\n")[0])
    ap.add_argument("--deck", required=True, help="vintage recipe id, or s<id> for a standard one")
    ap.add_argument("--games", type=int, default=20, help="games to play and review in this run")
    ap.add_argument("--batch", type=int, default=10, help="games per round (tests run after each round)")
    ap.add_argument("-n", type=int, default=200, help="paired fights per test and seed set")
    ap.add_argument("--min-seen", type=int, default=2, help="games a mistake must show up in before its change is tried")
    ap.add_argument("--per-round", type=int, default=4, help="changes tested per round at most")
    ap.add_argument("--p2", default="greedy")
    ap.add_argument("--vs", help="opponent deck (default: the same deck); super / super-std / super-vin = a different "
                                 "Super pool deck each game (super_decks.py)")
    ap.add_argument("--no-cpu-gate", action="store_true", help="keep without the third test vs the CPU decks")
    ap.add_argument("--jobs", type=int, default=6)     # 2026-11-13: 14 coached workers + another session froze the PC
    ap.add_argument("--report", action="store_true", help="only rewrite notebook.md")
    a = ap.parse_args(argv)
    if a.report:
        save(load_book(a.deck))
        return
    book = learn(a.deck, a.games, a.batch, a.n, a.min_seen, a.per_round, a.p2, a.vs, a.jobs, cpu_gate=not a.no_cpu_gate)
    print(f"\n{book['games']} games, {book['wins']} won; learned: {[cand_key(c) for c in book['learned']] or 'nothing yet'}")
    print(f"notebook: {ROOT / a.deck / 'notebook.md'}")


if __name__ == "__main__":
    main()
