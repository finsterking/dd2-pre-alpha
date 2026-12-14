"""stride.lua's Stride-cost mark (bug-desk 2026-11-26): the game builds a NEW Lua state per think and its Stride cost ask has
no ability kind and ride step not 2 (I: ai_debug 2026-11-26 07:44: Leon 722 / AI 6722 still paid 8 cards). Each think here
is a fresh lupa runtime: a base AI (its Cost hook gives fixed base weights) + ai_patches/<STRIDE_PATCH or stride>.lua; the
engine's Fan memory is one dict per AI player, kept between thinks (aibridge.c).

    cd "Modding Stuff/tools" (or a bench_NAME)
    python -E -X utf8 -m unittest vgsim.tests.test_stride_cost_flag_20261126
    STRIDE_PATCH=stride_old_20261125: test_stride_pays_three_grades must FAIL (the old gate never opens in the game)
"""
import os
import unittest
from pathlib import Path

try:
    import lupa.lua53 as L53
except ImportError:                                   # pragma: no cover
    L53 = None

PATCH = Path(__file__).resolve().parents[1] / "ai_patches" / f"{os.environ.get('STRIDE_PATCH') or 'stride'}.lua"
BASE_AI = """
function FightLuaUpdate_Cost() for i = 0, LuaCardList.GetSize() - 1 do LuaCardList.SetWeight(i, 5 + i) end end
function FightLuaUpdate_PhaseInit() end
function FightLuaUpdate_SelectMainPhase() end
"""
HAND = [(101, 0), (102, 0), (103, 1), (104, 1), (105, 2), (106, 3), (107, 3), (108, 2)]   # (card id, grade)


class Think:
    """One game think: a fresh Lua state, the base AI + the patch, one hook call. Returns the weights it set."""

    def __init__(self, mem, cards=(), selected=()):
        self.cards, self.selected, self.w = list(cards), list(selected), [0] * len(cards)
        L = self.L = L53.LuaRuntime(unpack_returned_tuples=True)
        G = L.globals()
        for k, v in {"eAbilityKind_Stride": 8, "eRidePhaseStep_Stride": 2, "eTriggerKind_Heal": 4,
                     "eLuaCard_AbilityPlayer": 3, "eSide_Rival": 1, "eSide_Self": 0}.items():
            G[k] = v

        def lst(items, weights):
            def sw(i, w):
                if weights is not None and 0 <= int(i) < len(weights):
                    weights[int(i)] = int(w)
            return L.table_from({"GetSize": lambda *a: len(items), "GetCardId": lambda i, *a: items[int(i)][0],
                                 "GetGrade": lambda i, *a: items[int(i)][1], "IsSentinel": lambda *a: False,
                                 "GetTriggerKind": lambda *a: 0, "GetPower": lambda *a: 10000, "SetWeight": sw,
                                 "GetWeight": lambda i, *a: weights[int(i)] if weights else 0})
        G["LuaCardList"] = lst(self.cards, self.w)
        G["SelectCardList"] = lst(self.selected, None)
        # the game's Stride cost: no ability (GetAbilityKind 0), ride step not 2, AbilityPlayer side unknown
        G["Ability"] = L.table_from({"GetAbilityKind": lambda *a: 0})
        G["Command"] = L.table_from({"GetRidePhaseStep": lambda *a: 0, "SetCancelFlag": lambda *a: None})
        G["LuaCard"] = L.table_from({"GetSide": lambda *a: 1})

        def fan_set(k, v=None):
            if v is None:
                mem.pop(k, None)
            else:
                mem[k] = str(v)
        G["Fan"] = L.table_from({"Get": lambda k, *a: mem.get(k), "Set": fan_set})
        L.execute(BASE_AI)
        L.execute(PATCH.read_text(encoding="utf-8"))

    def call(self, hook):
        self.L.globals()["FightLuaUpdate_" + hook]()
        return list(self.w)


def pay(mem, hand):
    """The game's Stride cost loop: ask, take the highest weight, ask again with the rest, until no weight is above 0."""
    left, picked = list(hand), []
    while left:
        w = Think(mem, left, picked).call("Cost")
        if max(w) <= 0:
            break
        k = max(range(len(w)), key=lambda i: (w[i], -i))
        picked.append(left.pop(k))
    return picked


@unittest.skipIf(L53 is None, "lupa missing")
class StrideCostMark(unittest.TestCase):
    def test_stride_pays_three_grades(self):
        mem = {}
        Think(mem, [(9001, 4)]).call("Stride")
        picked = pay(mem, HAND)
        grades = sorted(g for _, g in picked)
        self.assertGreaterEqual(sum(grades), 3, picked)
        self.assertLess(sum(grades) - max(grades), 3, f"paid more than needed: {picked}")
        self.assertLess(len(picked), len(HAND), "whole hand paid")

    def test_cancelled_stride_then_other_cost_uses_base_weights(self):
        mem = {}
        Think(mem, [(9001, 4)]).call("Stride")          # Stride picked, then cancelled: the next hook is another one
        Think(mem).call("PhaseInit")
        self.assertEqual(Think(mem, HAND).call("Cost"), [5 + i for i in range(len(HAND))])

    def test_turn_change_clears(self):
        mem = {}
        Think(mem, [(9001, 4)]).call("Stride")
        Think(mem).call("SelectMainPhase")
        self.assertEqual(Think(mem, HAND).call("Cost"), [5 + i for i in range(len(HAND))])

    def test_opponents_stride_does_not_mark_ours(self):
        ours, theirs = {}, {}                             # the engine keeps Fan memory per AI player
        Think(theirs, [(9001, 4)]).call("Stride")
        self.assertEqual(Think(ours, HAND).call("Cost"), [5 + i for i in range(len(HAND))])


if __name__ == "__main__":
    unittest.main()
