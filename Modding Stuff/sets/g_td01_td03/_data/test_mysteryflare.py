"""G-TD01/001 Mystery-flare Dragon #1 (2026-12-13, G Wave 1 PR): the positive path the scenario run cannot set up
("condition kind 100 not set up"): top four = grades 0 / 1 / 2 / 3 -> CB4 paid, action 910 -> an additional turn;
top four with a repeated grade -> no cost, no turn. Uses audit_lines' forced board.
cd "Modding Stuff/tools" && python -E -X utf8 mod_pipeline/gwave1_pr_vgsim.py run td ../sets/g_td01_td03/_data/test_mysteryflare.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
sys.path.insert(0, str(HERE))
from vgsim import carddb as cdb  # noqa: E402
from vgsim import force  # noqa: E402
from vgsim.hunt import generate  # noqa: E402
from vgsim.players import GreedyPlayer  # noqa: E402


def trial(db, deck, card, ab, grades):
    g, h = force.board(db, deck, card, ab, 1)
    pl, cards = g.p[0], db["cards"]
    top = []
    for gr in grades:                                     # the deck's top is the END of the list (the reveal reads it)
        u = next(x for x in pl.deck if cards[g.inst[x].cid].grade == gr and x not in top)
        top.append(u)
    pl.deck[:] = [x for x in pl.deck if x not in top] + top[::-1]
    g.standby.clear()                                     # the forced Stride's waiting AUTO (Chronojet #1 CB1) is not this test
    for u in pl.damage:
        g.inst[u].face_down = False
    assert sum(1 for u in pl.damage if not g.inst[u].face_down) >= 4, "CB4 needs four face-up damage"
    t0 = len(g.extra_turns)
    why = g._trigger_check(ab, card.id, h, 14, force._subject(g, h, 14), None, {})
    if why is not None:
        g.standby.append({"player": 0, "holder": h, "ab": ab, "cid": card.id,
                          "ctx": {"subject": force._subject(g, h, 14), "fsub": None, "event": 14}})
    g._run()
    agents, steps = [GreedyPlayer(1), GreedyPlayer(2)], 0
    while g.pending and not g.over and steps < 200 and (g.frames or g.standby or g.pending[1].startswith("ab_")
                                                         or g.pending[1] == "auto_order"):
        g.apply(agents[g.decider].choose(g, g.legal_moves()))
        steps += 1
    down = sum(1 for u in pl.damage if g.inst[u].face_down)
    if "-v" in sys.argv:
        print("top4", [(cards[g.inst[u].cid].name, cards[g.inst[u].cid].grade) for u in top], "why", why, "pending", g.pending, "frames", len(g.frames), "standby", len(g.standby))
        print("\n".join(x.rstrip() for x in (g.log_lines or [])[-25:]))
    return len(g.extra_turns) - t0, down


def main():
    db = cdb.load_db()
    card = next(c for c in db["cards"].values() if c.code == "G-TD01/001")
    ab = next(a for a in card.abilities if a.index == 1)
    deck = next(d for did, d, ids in generate(db)[0] if card.id in ids)
    turns, cb = trial(db, deck, card, ab, (0, 1, 2, 3))
    assert turns == 1 and cb >= 4, f"four different grades: {turns} additional turn(s), {cb} damage face down"
    turns, cb = trial(db, deck, card, ab, (0, 0, 1, 2))
    assert turns == 0 and cb == 0, f"a repeated grade: {turns} additional turn(s), {cb} damage face down"
    print("G-TD01/001 #1: four grades -> CB4 + 1 additional turn; a repeated grade -> nothing: OK")


if __name__ == "__main__":
    main()
