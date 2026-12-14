"""A CPU's Stride cost stops at grade 3 (user 2026-11-25: Leon paid his whole hand, 5 cards, for one Stride; the game asks
for one more card after every pick until no weight is above 0, lua_ai._stride_cost). Every payment of the shipped
GoldenKnight AI must need EVERY card: no paid card can stay with the rest still paying 3 (2026-12-04, RP watch pass:
[3,2] / [1,0,2] / [1,1,1,0] payments = stride.lua's 1000/100/10 ranks under the exe's weighted draw; the old test only caught
total - highest >= 3).

    cd "Modding Stuff/tools"
    VGSIM_POOL=author VGSIM_G_TEST=1 python -E -X utf8 -m unittest vgsim.tests.test_stride_cost_stop_20261125
    STRIDE_PATCH=name = another ai_patches file in place of stride (the old rule: the test must FAIL)
"""
import os
import unittest

from vgsim import carddb as cdb, gk_check, interp as ip, runner, train


class StrideCostStop(unittest.TestCase):
    def test_no_overpay(self):
        try:
            db = cdb.load_db()
            dk = gk_check._deck(db)
        except Exception as e:                     # noqa: BLE001
            raise unittest.SkipTest(f"card cache / deck unavailable: {e}")
        if dk.problems:
            raise unittest.SkipTest(f"deck not in this pool: {dk.problems[:2]}")
        paid, pay = [], ip.pay_entry

        def spy(g, f, e, chosen=None, *a, **k):
            if f.kind == "stride" and ip.cost_parts(e)[0] == 27 and chosen:
                paid.append(sorted(ip.stride_grade(g, u, f) for u in chosen))
            return pay(g, f, e, chosen, *a, **k)

        ip.pay_entry = spy
        try:
            spec = gk_check.AI.replace("+stride+", "+" + os.environ.get("STRIDE_PATCH", "stride") + "+")
            for k in range(int(os.environ.get("STRIDE_FIGHTS", "12"))):
                seed = runner.game_seed(23, k)
                cpu = train.make_player(spec, seed * 2 + 1, dk)
                cpu.patch = gk_check._rows(dk) + "\n" + (cpu.patch or "")
                agents = [cpu, train.make_player("greedy", seed * 2 + 2, dk)]
                runner.play(db, dk, dk, agents[::1 if k % 2 == 0 else -1], seed=seed, first=k % 2, log=False)
        finally:
            ip.pay_entry = pay
        cpu_paid = [p for p in paid if p]
        self.assertTrue(cpu_paid, "no Stride was paid")
        over = [p for p in cpu_paid if any(sum(p) - x >= 3 for x in p)]
        self.assertFalse(over, f"{len(over)} of {len(cpu_paid)} Stride payments hold a card they did not need: {over[:5]}")
        print(f"\n{len(cpu_paid)} Stride payments, cards per payment: {sorted(len(p) for p in cpu_paid)}")
