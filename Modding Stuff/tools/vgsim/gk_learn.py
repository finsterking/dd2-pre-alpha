"""GoldenKnight (Tristen 297): teach the rule AI the look-ahead player's judgement (2026-11-23, user: "then do it").

collect: our shipped AI plays the mirror vs greedy; at each of its guard / main / ab_use decisions the look-ahead player
scores "stop" (no more guard / end main phase / no) against the best "act" candidate on the same deals. One JSON line per
decision: features the game's Lua can read cheaply + gap = score(act) - score(stop) (positive = acting is better).
fit (gk_fit.py) turns the lines into small tables; ai_patches/gk_score.lua reads them. No search runs in the game.

    VGSIM_POOL=author VGSIM_G_TEST=1 python -E -X utf8 -m vgsim.gk_learn collect FIGHTS SEED OUT.jsonl
"""
import json
import sys

from . import carddb as cdb, decklists, gk_check, runner, super_decks, train
from .lookahead import LookaheadPlayer, candidates

STOP = {"guard": ("done",), "main": ("end",), "ab_use": ("no",)}
FRONT, BACK = ("FL", "FR"), ("BL", "BC", "BR")


def common(g, i):
    me, op = g.p[i], g.p[1 - i]
    rear = [me.circles[c] for c in FRONT + BACK]
    v = g.vg(i)
    return {"turn": g.turn, "dmg": len(me.damage), "odmg": len(op.damage), "hand": len(me.hand), "ohand": len(op.hand),
            "cb": sum(1 for u in me.damage if not g.inst[u].face_down), "soul": len(me.soul),
            "rear": sum(1 for u in rear if u is not None), "efront": sum(1 for c in FRONT if me.circles[c] is None),
            "eback": sum(1 for c in BACK if me.circles[c] is None), "gb": g.generation_break(i),
            "vgrade": g.grade(v) if v is not None else 0, "deck": len(me.deck),
            "hshield": sum(g.shield(u) for u in me.hand if not g.card(u).sentinel),
            "hsent": sum(1 for u in me.hand if g.card(u).sentinel),
            "hg3": sum(1 for u in me.hand if g.grade(u) == 3)}


def features(g, i, kind, ctx):
    f = common(g, i)
    if kind == "guard":
        b = g.battle
        tgt = b.targets[0][1]
        op = g.p[1 - i]
        f.update(atk=g.power(b.attacker), tgt=g.power(tgt), crit=g.crit(b.attacker), atk_vg=int(b.attacker == g.vg(1 - i)),
                 tgt_vg=int(tgt == g.vg(i)), gc=len(g.p[i].gc),
                 oleft=sum(1 for c in ("VC",) + FRONT if op.circles.get(c) is not None and op.circles[c] != b.attacker
                           and not g.inst[op.circles[c]].rested))
    elif kind == "ab_use":
        fr = ctx["frame"]
        c = g.db.get(fr.cid)
        f.update(code=c.code if c else str(fr.cid), cid=fr.cid, idx=fr.ab.index, why=ctx.get("why"))
    return f


def act_info(g, kind, m):
    """what the best 'act' move is, in terms the Lua can use to pick the same thing"""
    if kind == "main" and m[0] == "call":
        u = m[1]
        return {"act": "call", "grade": g.grade(u), "front": int(m[2] in FRONT), "circle": m[2], "trig": int(g.card(u).trigger_kind != 0),
                "sent": int(g.card(u).sentinel), "pow": g.power(u)}
    if kind == "guard":
        return {"act": m[0], "shield": g.shield(m[1]) if len(m) > 1 and m[1] in g.inst else 0}
    return {"act": m[0]}


def collect(n, seed0, out):
    db = cdb.load_db()
    dk = decklists.load(gk_check.DECK, db)
    rows = super_decks.deck_fix(dk)
    lines = 0
    with open(out, "a", encoding="utf-8") as fh:
        for k in range(n):
            seed = runner.game_seed(seed0, k)
            me = k % 2
            cpu = train.make_player(gk_check.AI, seed * 2 + 1, dk)
            cpu.patch = rows + chr(10) + (cpu.patch or "")
            agents = [None, None]
            agents[me], agents[1 - me] = cpu, train.make_player("greedy", seed * 2 + 2, dk)
            look = LookaheadPlayer(seed=seed + 7, width=6, rollouts=8)
            g = runner.Game(db, dk, dk, seed=seed, first=k % 2, log=False)
            while not g.over:
                moves = g.legal_moves()
                i, kind, ctx = g.pending
                m = agents[i].choose(g, moves)
                stop = STOP.get(kind)
                if i == me and stop in moves and len(moves) > 1:
                    try:
                        base = look.base.choose(g, moves)
                        acts = [x for x in candidates(g, moves, base, look.width) if x != stop][:5]
                        if kind == "ab_use":
                            acts = [x for x in moves if x != stop][:1]
                        if acts:
                            sc = look.scores(g, moves, [stop] + acts)
                            best = max(acts, key=lambda x: sc[x])
                            rec = {"k": k, "kind": kind, "f": features(g, i, kind, ctx), "gap": round(sc[best] - sc[stop], 2),
                                   "chose_stop": int(m == stop), "best": act_info(g, kind, best)}
                            fh.write(json.dumps(rec) + "\n")
                            lines += 1
                    except Exception as ex:                         # noqa: BLE001  a recorder bug must not stop the run
                        fh.write(json.dumps({"k": k, "kind": "error", "err": f"{type(ex).__name__}: {ex}"}) + "\n")
                g.apply(m)
            fh.flush()
            print(f"  fight {k + 1}/{n}: {lines} decisions recorded", flush=True)
    print(f"== collected {lines} decisions from {n} fights -> {out}")


def _job(a):
    collect(*a)


if __name__ == "__main__":
    if sys.argv[1] == "collect":
        collect(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "par":          # par WORKERS FIGHTS_EACH SEED OUT_PREFIX: seeds SEED, SEED+1, ... one file per worker
        import multiprocessing as mp
        w, n, seed, pre = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        with mp.Pool(w) as pool:
            pool.map(_job, [(n, seed + j, f"{pre}_{seed + j}.jsonl") for j in range(w)])
