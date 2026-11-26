"""vgsim.fan_bridge: the engine's Fan table (aibridge.c) for the fan AI brains, and the host API they need.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_fan_bridge
"""
import unittest

from vgsim import fan_bridge as F


class Pieces(unittest.TestCase):
    def test_lua_number_text(self):
        self.assertEqual([F._num_text(5), F._num_text(5.0), F._num_text(2.5)], ["5", "5.0", "2.5"])

    def test_ability_layout(self):
        # index kind ncircles c1-c4 keyword flags active_kind active_value | 1 trigger | 1 step: 1 cond, 0 cost, 0 sel, 1 eff
        a = [1, 2, 1, 3, 0, 0, 0, 7, 0x10001, 4, 5, 1, 900, 1, 0, 0, 1, 1, 1, 2, 3, 4, 0, 0, 1, 10, 20, 30, 40, 50]
        d = F._ability(a)
        self.assertEqual((d["index"], d["kind"], d["keyword"], d["once"], d["optional"], d["circles"]),
                         (1, 2, 7, True, True, [3]))
        self.assertEqual(d["triggers"], [{"event": 900, "scope": 1, "filter": 0, "filter_value": 0}])
        st = d["steps"][0]
        self.assertEqual(st["conditions"], [{"kind": 1, "zone": 2, "count": 3, "compare": 4}])
        self.assertEqual((st["costs"], st["selects"]), ([], []))
        self.assertEqual(st["effects"], [{"action": 10, "amount": 20, "amount2": 30, "target": 40, "duration": 50}])


class InGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from vgsim import train
            cls.train = train
            from vgsim import carddb as cdb         # a deck whose AI is a Fan.Set brain: ours 9701 on 701; in the author's
            cls.dk = train.deck("s280" if cdb.POOL == "author" else "701")   # install 701 (= his 270) runs our Ren AI 9170
        except Exception as e:                      # noqa: BLE001 - no game install / card cache here
            raise unittest.SkipTest(f"no game data: {e}")

    def play(self, seed=3):
        from vgsim.engine import Game
        a = self.train.make_player("lua", 1, self.dk)
        b = self.train.make_player("greedy", 2, self.dk)
        g = Game(self.train.db(), self.dk, self.dk, seed=seed, first=0, log=False)
        nb = F.notebook(g)
        checked = []
        orig = g.move

        def mv(uid, zone, pos=None):
            if g.inst[uid].zone == "trigger" and zone == "hand":
                checked.append(uid)
            return orig(uid, zone, pos)
        g.move = mv
        while not g.over:
            moves = g.legal_moves()
            i = g.pending[0]
            g.apply((a, b)[i].choose(g, moves))
        return a, g, nb, checked

    def test_fan_brain_runs_clean_and_remembers(self):
        a, g, nb, checked = self.play()
        self.assertEqual(dict(a.stats["errors"]), {})
        self.assertEqual(dict(a.stats["host_gaps"]), {})
        self.assertTrue(a.fan_mem, "the brain kept nothing in Fan.Set memory: is its planner off?")
        for uid in checked:                          # a drive-checked card still in hand is known to the other player
            ins = g.inst.get(uid)
            if ins is not None and ins.zone == "hand":
                n = next((n for n in nb.listing(1 - ins.owner) if n["uid"] == uid), None)
                self.assertTrue(n and n["zone"] == 9 and n["sure"], (uid, n))


if __name__ == "__main__":
    unittest.main()
