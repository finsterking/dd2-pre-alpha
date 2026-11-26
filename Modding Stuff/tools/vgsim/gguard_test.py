"""Self-check of the G guardian mirror (circle 22, event 311, actions 299 / 207): a retail G unit gets Uluru's call row
(EB01/025#0 on circle 22) and return row (BT01/073#0 on circle 9 with action 207) in memory, vintage fights are played.
    python -E -X utf8 -m vgsim.gguard_test
shortcut: the call row has no conditions / cost, not Uluru's (heal discard, grade 3 both, <= 3 face up);
          run the real G-FC03/042 through run_set once sets_gtd is rebuilt."""
import copy

from . import carddb as c, engine as E, runner as r


def main(games=20):
    db = c.load_db()
    cards = db["cards"]
    ab = lambda code, i: copy.deepcopy(next(x for x in cards.values() if x.code == code).abilities[i])
    gs = [x for x in c.load_deck(11, c.STANDARD, db).main if cards[x].type == c.T_G]
    G = cards[gs[0]]
    call, back = ab("EB01/025", 0), ab("BT01/073", 0)
    call.circles = (22,)
    call.st[0]["conditions"] = []                                    # EB01/025's own (soul count), not a G guardian's
    back.circles = (9,)
    for s in back.st:                                                # the interpreter runs `st`
        for e in s["effects"]:
            e["action"] = 207
    old = G.abilities
    G.abilities = [a for a in old if a.kind != 8] + [call, back]     # no Stride row: it is a G guardian now
    for k, a in enumerate(G.abilities):
        a.index = k
    E._EVMAP.clear()
    vs = sorted(db["recipes"][c.VINTAGE])[:2]
    a, b = (c.load_deck(v, c.VINTAGE, db) for v in vs)
    a.main += gs
    b.main += gs
    calls = backs = strides = errs = 0
    try:
        for k in range(games):
            g = r.play(db, a, b, r.agents_for("greedy", "greedy", k, (a, b)), k, k % 2, log=True)
            calls += sum(1 for ln in g.log_lines if G.name in ln and "to (GC)" in ln and "calls" in ln)
            backs += sum(1 for ln in g.log_lines if "returns to the G zone face up" in ln)
            backs += sum(1 for p in g.p for u in p.gc if u in g.inst and g.card(u).type == c.T_G)   # game over (6th damage) with it on GC
            strides += sum(1 for p in g.p if p.strode_turn)
            for p in g.p:                                            # a G unit never ends up outside VC / G zone / heart / GC
                assert not [u for u in p.drop + p.deck + p.hand if g.card(u).type == c.T_G], "G unit in a main-deck zone"
    except Exception as e:
        errs += 1
        print("ERR", repr(e)[:300])
    finally:
        G.abilities = old
        E._EVMAP.clear()
    print(f"G guard self-check: {games} fights, {calls} G guardian calls, {backs} returns to the G zone, "
          f"{strides} players strode, {errs} errors")
    assert errs == 0 and calls > 0 and backs == calls


if __name__ == "__main__":
    main()
