"""Grant-shape guard (2026-12-02, replay oracle 090037 #179 + user bug 4): the exe's action_status_table 0x140802920 maps action 18
to status 11 AppendContAbility and action 88 to status 47 AppendAutoAbility. An AUTO row (one with trigger events) given through
action 18 never triggers in game (Pulsar, Cruising Dragon's granted AUTO was not offered; Spearhead Unicorn's was fixed by 18 -> 88).
The author's cards give every AUTO with 88 (540 rows) and use 18 only for CONT rows (305). Our rows, as INSTALLED
(VGSIM_POOL=author) or as the add-on ships the built test mods (+ VGSIM_EXTRA_MODS), must do the same.

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
    python -E -X utf8 lane.py run light --who NAME -- python -E -X utf8 -m unittest vgsim.tests.test_grant_shape_20261202
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests.test_name_part_guard_20261201 import our_ids


def findings(db, ours):
    bad = set()
    for c in db["cards"].values():
        if c.id not in ours:
            continue
        rows = {a.index: a for a in c.abilities}
        for a in c.abilities:
            for st in a.st:
                for e in st["effects"]:
                    given = rows.get(e.get("amount", 0)) if e.get("action") == 18 else None
                    if given is not None and given.events:
                        bad.add(f"{c.code} {c.id} #{a.index}: action 18 gives #{given.index}, an AUTO row (events "
                                f"{list(given.events)}) -> use action 88")
    return sorted(bad)


class GrantShape(unittest.TestCase):
    def test_auto_rows_are_given_with_action_88(self):
        if cdb.POOL != "author":
            self.skipTest("run with VGSIM_POOL=author (the rows as installed / as the add-on ships them)")
        bad = findings(cdb.load_db(), our_ids())
        self.assertFalse(bad, f"{len(bad)} AUTO row(s) given with action 18 (a CONT grant, never triggers in game):\n"
                         + "\n".join(bad))

    def test_guard_bites(self):
        """self-check on hand-made rows: 18 giving an AUTO row is caught, 88 giving it / 18 giving a CONT row pass"""
        mk = lambda i, events, effects: type("A", (), {"index": i, "events": events,   # noqa: E731
                                                        "st": [{"effects": effects}] if effects else []})()
        card = type("C", (), {"id": 1, "code": "X/001"})()
        card.abilities = [mk(0, (), [{"action": 18, "amount": 1}]), mk(1, (12,), None)]
        db = {"cards": {1: card}}
        self.assertEqual(len(findings(db, {1})), 1)
        card.abilities[0].st[0]["effects"][0]["action"] = 88
        self.assertEqual(findings(db, {1}), [])
        card.abilities = [mk(0, (), [{"action": 18, "amount": 1}]), mk(1, (), None)]
        self.assertEqual(findings(db, {1}), [])


if __name__ == "__main__":
    unittest.main()
