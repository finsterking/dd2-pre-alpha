"""vgsim.learn: one game's mistakes become notebook notes, and a note seen in enough games becomes a change to try.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_learn
"""
import unittest

from vgsim import learn


def row(empty=None, findings=(), winner=0):
    return {"winner": winner, "turns": 7, "rec": [{"empty_picks": empty or {}}, {}], "findings": [list(findings), []]}


ACT = {"kind": "main", "ab": None, "pc": "act", "pb": "end main phase", "gap": 3.0,
       "act": ["BT06/094 #1 Spark Kid Dragoon", None]}
COST = {"kind": "ab_use", "ab": "BT01/019 #1 Battle Sister, Chocolat", "pc": "yes", "pb": "no", "gap": 2.0, "act": [None, None]}
GUARD = {"kind": "guard", "ab": None, "pc": "guard", "pb": "no (more) guard", "gap": 1.5, "act": [None, None]}


class Learn(unittest.TestCase):
    def test_mistakes_and_candidates(self):
        book = learn.load_book("__test__")
        for _ in range(2):
            learn.review(book, row({"EB12/001 #0 Yggdrasil": 1}, [ACT, COST, GUARD]), has={"guard_budget4"})
        learn.review(book, row(findings=[GUARD]), has={"guard_budget4"})
        self.assertEqual((book["games"], book["wins"]), (3, 3))
        cands, seen = learn.candidates(book, min_seen=2, limit=10)
        keys = {learn.cand_key(c) for c in cands}
        self.assertEqual(keys, {"pick EB12/001 0 best", "act_no BT06/094 1", "no BT01/019 1", "patch guard_enough5"})
        book["tested"]["no BT01/019 1"] = {"seen": 2, "z": 0, "up": 3, "down": 3}
        book["learned"].append(["act_no", "BT06/094", 1])
        keys = {learn.cand_key(c) for c in learn.candidates(book, 2, 10)[0]}
        self.assertEqual(keys, {"pick EB12/001 0 best", "patch guard_enough5"})   # tried once / kept: not again yet
        learn.review(book, row(findings=[GUARD]), has={"guard_enough5"})     # now in the AI file: no change to try
        self.assertEqual({learn.cand_key(c) for c in learn.candidates(book, 2, 10)[0]}, {"pick EB12/001 0 best"})

    def test_new_habit_patches(self):
        under = dict(GUARD, pc="no (more) guard", pb="guard")
        trig = {"kind": "trigger", "ab": None, "pc": "power to a standing unit", "pb": "power to the attacker",
                "gap": 1.0, "act": [None, None]}
        book = learn.load_book("__test2__")
        for _ in range(2):
            learn.review(book, row(findings=[under, trig]), has=set())
        keys = {learn.cand_key(c) for c in learn.candidates(book, min_seen=2, limit=10)[0]}
        self.assertEqual(keys, {"patch guard_at4"})                 # trigger_hit lost: no longer offered

    def test_with_change(self):
        k = {"rules": [], "picks": [], "patches": []}
        k2 = learn.with_change(learn.with_change(k, ["pick", "EB12/001", 0, "best"]), ["patch", "guard_enough5"])
        self.assertEqual(k2, {"rules": [], "picks": [["EB12/001", 0, "best"]], "patches": ["guard_enough5"]})
        self.assertEqual(k, {"rules": [], "picks": [], "patches": []})


if __name__ == "__main__":
    unittest.main()
