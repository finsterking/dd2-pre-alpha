"""The fight trace and viewer: the recorded decisions replay to the same final state, every step carries a state,
and the page embeds the data. Real decks (skipped without the card cache).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_viewer
"""
import json
import tempfile
import unittest
from pathlib import Path

from vgsim import carddb as cdb
from vgsim import viewer
from vgsim.engine import Game
from vgsim.players import GreedyPlayer, RandomPlayer

DB = None


def setUpModule():
    global DB
    try:
        DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def traced_fight(reg, a, b, seed, first):
    d0, d1 = cdb.load_deck(a, reg, DB), cdb.load_deck(b, reg, DB)
    g = Game(DB, d0, d1, seed=seed, first=first, log=True, trace=True)
    agents = [GreedyPlayer(seed), RandomPlayer(seed + 1)]
    while not g.over:
        g.apply(agents[g.decider].choose(g, g.legal_moves()))
    g.validate()
    return g, d0, d1


class TraceReplay(unittest.TestCase):
    def test_replay_reaches_the_same_final_state(self):
        for reg, a, b, seed in ((cdb.VINTAGE, 290, 291, 3), (cdb.STANDARD, 432, 34, 4)):
            g, d0, d1 = traced_fight(reg, a, b, seed, seed % 2)
            data = viewer.fight_data(g, d0, d1, 1)
            # through JSON, as the page embeds it: lists come back, the engine wants tuples
            back = json.loads(json.dumps(data))
            h = viewer.replay(DB, d0, d1, back["meta"], back["moves"])
            self.assertTrue(h.over)
            self.assertEqual(h.winner, g.winner)
            self.assertEqual(h.end_reason, g.end_reason)
            self.assertEqual(h.snapshot(), g.snapshot())
            self.assertEqual(len(h.trace), len(g.trace))
            self.assertEqual([s["x"] for s in h.trace], [s["x"] for s in g.trace])

    def test_every_step_has_a_state_and_a_kind(self):
        g, d0, d1 = traced_fight(cdb.VINTAGE, 290, 291, 7, 1)
        self.assertEqual(len(g.trace), len(g.log_lines))
        for s in g.trace:
            self.assertIn("s", s)
            self.assertEqual(len(s["s"]["p"]), 2)
            self.assertNotEqual(s["k"], "")
        kinds = {s["k"] for s in g.trace}
        for k in ("turn", "attack", "check", "auto", "ride", "end"):
            self.assertIn(k, kinds)
        fired = [s for s in g.trace if s["k"] in ("auto", "act")]
        self.assertTrue(all(s.get("ab") for s in fired))
        # every decision points at a step index inside the trace
        self.assertTrue(all(0 <= m["i"] <= len(g.trace) for m in g.moves))
        self.assertEqual(len(g.moves), g.stats["decisions"])

    def test_snapshot_does_not_change_the_game(self):
        g, d0, d1 = traced_fight(cdb.STANDARD, 432, 34, 9, 0)
        before = g.snapshot()
        g.snapshot()
        self.assertEqual(before, g.snapshot())

    def test_page_is_written_and_self_contained(self):
        from vgsim.art import Art
        g, d0, d1 = traced_fight(cdb.VINTAGE, 290, 291, 11, 1)
        with tempfile.TemporaryDirectory() as tmp:
            html = viewer.write_viewer(g, d0, d1, tmp, 1, art=Art(DB))
            text = html.read_text(encoding="utf-8")
            self.assertIn('id="data" type="application/json"', text)
            self.assertNotIn("__DATA__", text)
            self.assertNotIn("http://", text)
            self.assertNotIn("https://", text)
            self.assertTrue((Path(tmp) / "trace_0001.json").exists())
            blob = text.split('type="application/json">', 1)[1].split("</script>", 1)[0].replace("<\\/", "</")
            data = json.loads(blob)
            self.assertEqual(len(data["steps"]), len(g.trace))
            self.assertTrue(all(str(u) in data["cards"] for u in g.uid_cid))
            # every card of these two vintage decks has a face in the game / the mods: all embedded as data URIs
            cids = {str(c) for c in g.uid_cid.values()}
            self.assertEqual(set(data["art"]), cids)
            self.assertTrue(all(v.startswith("data:image/jpeg;base64,") for v in data["art"].values()))
            trace = json.loads((Path(tmp) / "trace_0001.json").read_text(encoding="utf-8"))
            self.assertNotIn("art", trace)


if __name__ == "__main__":
    unittest.main()
