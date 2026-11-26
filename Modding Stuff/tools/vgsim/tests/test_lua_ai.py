"""The game's CPU AI as a vgsim player (lua_ai.py): the host API, one protocol test per hook (a scripted hook body
sets known weights, the player must answer the matching move), hook failures that must not stop a fight, and real
fights with the game's own AI files (0100 on Yuki's retail deck, 0099 on Kai's decks).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_lua_ai
"""
import unittest

from vgsim import carddb as cdb
from vgsim import lua_ai
from vgsim.engine import Game
from vgsim.players import GreedyPlayer

DB = None


def setUpModule():
    global DB
    try:
        DB = cdb.load_db()
        lua_ai.ai_files(100)
        import lupa.lua53  # noqa: F401
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache, game AI files or lupa unavailable: {e}")


def deck(rid, reg=cdb.STANDARD):
    return cdb.load_deck(rid, reg, DB)


def reach(kind, pred=None, decks=(32, 32), reg=cdb.STANDARD, seed=3, first=0, player=0, limit=4000):
    """A fight played by two greedy players up to player's first `kind` decision where pred(g) holds."""
    g = Game(DB, deck(decks[0], reg), deck(decks[1], reg), seed=seed, first=first, log=False)
    gp = [GreedyPlayer(seed), GreedyPlayer(seed + 1)]
    for _ in range(limit):
        if g.over:
            break
        if g.pending and g.pending[0] == player and g.pending[1] == kind and (pred is None or pred(g)):
            return g
        g.apply(gp[g.decider].choose(g, g.legal_moves()))
    raise unittest.SkipTest(f"no {kind} decision reached (seed {seed})")


def scripted(g, ai=100, **hooks):
    """A Lua AI player whose FightLuaUpdate_<name> bodies are replaced by the given Lua code."""
    p = lua_ai.LuaAIPlayer(ai, 1, reload_each_call=False)
    p._start(g, g.pending[0])
    for name, body in hooks.items():
        p.L.execute(f"FightLuaUpdate_{name} = function() {body} end")
    return p


def hooks_of(p):
    return [r["hook"] for r in p.last]


class HostApi(unittest.TestCase):
    def test_enum_values_are_declaration_order(self):
        e = lua_ai.enums()
        self.assertEqual((e["ePosition_VanguardCircle"], e["ePosition_RearguardCircle_CB"], e["ePosition_Hand"],
                          e["ePosition_DamageZone"]), (1, 2, 9, 12))
        self.assertEqual((e["eLuaCard_Attacker"], e["eLuaCard_AbilityPlayer"], e["eSide_Rival"]), (13, 18, 1))
        self.assertEqual((e["eMainPhaseSelect_Call"], e["eMainPhaseSelect_Move"], e["eMainPhaseSelect_Startup"]),
                         (1, 2, 6))

    def test_card_list_has_a_pseudo_entry(self):
        g = reach("main")
        p = scripted(g)
        hand = g.p[0].hand[:2]
        p.host.ctx = lua_ai.Ctx(cards=p.entries(hand))
        size, last, w = p.L.execute("return LuaCardList.GetSize(), LuaCardList.GetCardId(2), LuaCardList.GetWeight(2)")
        self.assertEqual((size, last, w), (2, lua_ai.NONE_ID, -1))
        self.assertEqual(p.L.execute("return LuaCardList.GetCardId(0)"), g.inst[hand[0]].cid)

    def test_zones_by_position(self):
        g = reach("main")
        p = scripted(g)
        p.host.ctx = lua_ai.Ctx()
        n, vg, rvg, top = p.L.execute("return PosCardList.GetSize(ePosition_Hand), "
                                      "PosCardList.GetCardId(ePosition_VanguardCircle, 0), "
                                      "RPosCardList.GetCardId(ePosition_VanguardCircle, 0), "
                                      "PosCardList.GetCardId(ePosition_Deck, 0)")
        self.assertEqual(n, len(g.p[0].hand))
        self.assertEqual(vg, g.inst[g.vg(0)].cid)
        self.assertEqual(rvg, g.inst[g.vg(1)].cid)
        self.assertEqual(top, g.inst[g.p[0].deck[-1]].cid)            # deck index 0 = the top card

    def test_counters(self):
        g = reach("main", pred=lambda g: g.turn >= 5)
        p = scripted(g)
        p.host.ctx = lua_ai.Ctx()
        dmg, soul, turn_side, rule = p.L.execute("return Fight.GetDamageNum(), Fight.GetSoulNum(), "
                                                 "Fight.GetTurnSide(), Fight.GetRuleKind()")
        self.assertEqual((dmg, soul, turn_side, rule), (len(g.p[0].damage), len(g.p[0].soul), 0,
                                                        lua_ai.enums()["eRuleKind_Standard"]))
        self.assertEqual(p.L.execute("return RFight.GetDamageNum()"), len(g.p[1].damage))

    def test_fan_brain_calls(self):
        """Exe API the author's fan brains use (LUA_API.md), checked against the board."""
        g = reach("main", pred=lambda g: g.turn >= 5)
        p = scripted(g)
        p.host.ctx = lua_ai.Ctx()
        e = lua_ai.enums()
        empty, rempty, orders, names, rnames = p.L.execute(
            "return Fight.GetEmptyRearguardCircleNum(), RFight.GetEmptyRearguardCircleNum(), "
            "PosCardList.GetKindCardNum(ePosition_DropZone, eCardKind_Order), "
            "PosCardList.GetCardNameTypeNum(ePosition_DropZone), RPosCardList.GetCardNameTypeNum(ePosition_DropZone)")
        rc = ("FL", "FR", "BL", "BC", "BR")
        self.assertEqual(empty, sum(g.p[0].circles[c] is None for c in rc))
        self.assertEqual(rempty, sum(g.p[1].circles[c] is None for c in rc))
        self.assertEqual(orders, sum(lua_ai.Host.kind(g.card(u)) == e["eCardKind_Order"] for u in g.p[0].drop))
        self.assertEqual(names, len({g.card(u).name for u in g.p[0].drop}))
        self.assertEqual(rnames, names)                       # the exe bug: RPosCardList's counts the AI's own zone
        self.assertFalse(p.stats["host_gaps"])

    def test_grade_zero_guardians_keep_their_shield(self):
        # exe 0x140187740 answers 7 when no card is looked for; AddShield (function_guard.lua) takes 5000 off
        # every guardian of the answered grade, so answering 0 made each grade 0 worth 5000 shield less
        g = reach("main", decks=(130, 130), reg=cdb.VINTAGE)
        p = scripted(g, ai=110)
        p.host.ctx = lua_ai.Ctx()
        self.assertEqual(p.L.execute("return RFight.GetGradeThisUnitOriginalAutoAbilityPutSoul()"), 7)
        self.assertEqual(p.L.execute("return AddShield(15258, ePosition_Hand, 5000, 0)"), 5000)    # Margal, G0
        self.assertEqual(p.L.execute("return AddShield(15258, ePosition_Hand, 10000, 0)"), 10000)

    def test_lua_card_grade(self):
        # exe 0x1401794c0: LuaCard.GetGrade = the card's grade, -1 when the slot is empty
        g = reach("main")
        p = scripted(g)
        hand = g.p[0].hand[:1]
        p.host.ctx = lua_ai.Ctx(cards=p.entries(hand))
        self.assertEqual(p.L.execute("return LuaCard.GetGrade(eLuaCard_Attacker)"), -1)

    def test_is_not_attacked_means_cannot_be_attacked(self):
        # IsHitRivalUnitFromPos: Fight.IsNotAttacked(...) == true -> the attack cannot hit
        g = reach("attack")
        p = scripted(g)
        self.assertFalse(p.L.execute("return Fight.IsNotAttacked(ePosition_VanguardCircle, 0, ePosition_VanguardCircle, 0)"))
        self.assertTrue(p.L.execute("return IsHitRivalUnitFromPos(1000000, ePosition_VanguardCircle, "
                                    "ePosition_VanguardCircle)"))

    def test_defender_power_counts_guardians(self):
        # exe: card power 0x1401173e0 adds status kind 4 live = the shield of its guardian on GC (status_value)
        g = reach("guard", player=1)
        b = g.battle
        tg = b.targets[0][1]
        gp = GreedyPlayer(1)
        before = lua_ai.Host(type("P", (), {"me": 1, "count": lambda *a: None})(), g).c_power(tg)
        g.apply(max((m for m in g.legal_moves() if m[0] == "guard"), key=lambda m: g.shield(m[1])))
        while g.pending and g.pending[0] == 1 and g.pending[1] != "guard":
            g.apply(gp.choose(g, g.legal_moves()))
        if g.battle is not b or tg not in g.inst:
            self.skipTest("the battle moved on")
        h = lua_ai.Host(type("P", (), {"me": 1, "count": lambda *a: None})(), g)
        self.assertEqual(h.c_power(tg), g.power(tg))
        self.assertGreater(h.c_power(tg), before)


class Hooks(unittest.TestCase):
    """Each vgsim decision -> the hook(s) the game calls -> the move the weights pick."""

    def test_change_card(self):
        g = reach("mulligan")
        p = scripted(g, ChangeCard="LuaCardList.SetWeight(0, 100) LuaCardList.SetWeight(2, 5)")
        m = p.choose(g, g.legal_moves())
        hand = sorted(g.p[0].hand)
        self.assertEqual(m, ("mulligan", tuple(sorted((hand[0], hand[2])))))
        self.assertEqual(hooks_of(p), ["ChangeCard"])

    def test_ride_prefill_and_cancel(self):
        g = reach("ride")
        p = scripted(g, Ride="Command.SetCancelFlag(true)")
        self.assertEqual(p.choose(g, g.legal_moves()), ("pass",))
        p = scripted(g, Ride="")                                         # no change: the Ride column decides
        m = p.choose(g, g.legal_moves())
        self.assertIn(m, g.legal_moves())
        self.assertIn("Ride", hooks_of(p))

    def test_ride_deck_discard(self):
        g = reach("ride", pred=lambda g: any(m[0] == "ride_deck" for m in g.legal_moves()))
        p = scripted(g, Ride="for i = 0, LuaCardList.GetSize() - 1 do "
                             "if LuaCardList.GetCurrentPosition(i) == ePosition_RideDeck then LuaCardList.SetWeight(i, 9) "
                             "else LuaCardList.SetWeight(i, 0) end end",
                     RideRemove="LuaCardList.SetWeight(LuaCardList.GetSize() - 1, 50)")
        m = p.choose(g, g.legal_moves())
        self.assertEqual(m[0], "ride_deck")
        self.assertEqual(hooks_of(p), ["Ride", "RideRemove"])
        self.assertEqual(m[2], p.last[1]["cands"] and sorted(d for (k, r, d) in
                                                             [x for x in g.legal_moves() if x[0] == "ride_deck"]
                                                             if r == m[1])[-1])

    def test_main_call(self):
        g = reach("main", pred=lambda g: sum(1 for m in g.legal_moves() if m[0] == "call") > 5)
        p = scripted(g, SelectMainPhase="Command.SelectMainPhaseType(eMainPhaseSelect_Call)",
                     Call_Card="LuaCardList.SetWeight(LuaCardList.GetSize() - 1, 10)",
                     Call_Position="PosList.SetWeight(1, 7)")
        m = p.choose(g, g.legal_moves())
        self.assertEqual(hooks_of(p), ["SelectMainPhase", "Call_Card", "Call_Position"])
        cards = sorted({x[1] for x in g.legal_moves() if x[0] == "call"})
        circles = [x[2] for x in g.legal_moves() if x[0] == "call" and x[1] == cards[-1]]
        self.assertEqual(m, ("call", cards[-1], circles[1]))

    def test_main_move_or_end(self):
        g = reach("main")
        p = scripted(g, SelectMainPhase="Command.SelectMainPhaseType(eMainPhaseSelect_Move)", Move="")
        self.assertEqual(p.choose(g, g.legal_moves()), ("end",))         # Move with every weight 0: main phase ends
        self.assertEqual(hooks_of(p)[0], "SelectMainPhase")

    def test_main_startup_ability(self):
        g = reach("main", pred=lambda g: any(m[0] in ("act", "crest_draw") for m in g.legal_moves()))
        p = scripted(g, SelectMainPhase="Command.SelectMainPhaseType(eMainPhaseSelect_Startup)",
                     StartupAbility="AbilityList.SetWeight(0, 5)")
        m = p.choose(g, g.legal_moves())
        self.assertEqual(m, [x for x in g.legal_moves() if x[0] in ("act", "crest_draw")][0])
        self.assertEqual(hooks_of(p), ["SelectMainPhase", "StartupAbility"])

    def test_attacker_booster_target(self):
        g = reach("attack", pred=lambda g: any(m[0] == "attack" and m[3] for m in g.legal_moves()))
        boosted = next(m for m in g.legal_moves() if m[0] == "attack" and m[3])
        apos = []
        for m in g.legal_moves():
            if m[0] == "attack" and m[1] not in apos:
                apos.append(m[1])
        k = apos.index(boosted[1])
        p = scripted(g, Attacker=f"LuaCardList.SetWeight({k}, 70)", Booster="LuaCardList.SetWeight(0, 100)",
                     Target="LuaCardList.SetWeight(0, 100)")
        m = p.choose(g, g.legal_moves())
        self.assertEqual((m[1], m[3]), (boosted[1], True))
        self.assertEqual(hooks_of(p), ["Attacker", "Booster", "Target"])
        p = scripted(g, Attacker=f"LuaCardList.SetWeight({k}, 70)", Booster="", Target="")
        self.assertEqual(p.choose(g, g.legal_moves())[3], False)        # Booster left at 0: no boost

    def test_attacker_all_zero_ends_the_battle_phase(self):
        g = reach("attack")
        p = scripted(g, Attacker="")
        self.assertEqual(p.choose(g, g.legal_moves()), ("end",))
        self.assertEqual(p.stats["passed"]["Attacker"], 1)

    def test_guard_takes_every_card_above_zero(self):
        g = reach("guard", pred=lambda g: sum(1 for m in g.legal_moves() if m[0] == "guard") >= 3)
        p = scripted(g, Guard="if Command.GetStateCnt() == 0 then LuaCardList.SetWeight(0, 100) "
                              "LuaCardList.SetWeight(2, 100) end")
        hand = [m[1] for m in g.legal_moves() if m[0] == "guard"]
        placed = []
        for _ in range(4):
            m = p.choose(g, g.legal_moves())
            if m[0] == "done":
                break
            placed.append(m[1])
            g.apply(m)
            while g.pending and g.pending[1] != "guard":
                g.apply(GreedyPlayer(1).choose(g, g.legal_moves()))
        self.assertEqual(placed, [hand[0], hand[2]])
        self.assertEqual(p.stats["calls"]["Guard"], 2)                   # called again after the placement: 0s -> done

    def test_trigger_critical_and_power(self):
        def crit(g):
            return g.trig is not None and g.card(g.trig.uid).trigger_kind == cdb.TR_CRIT and len(g.units(0)) >= 2
        g = reach("trigger", pred=crit)
        p = scripted(g, Critical="LuaCardList.SetWeight(1, 80)", Power="LuaCardList.SetWeight(0, 80)")
        m = p.choose(g, g.legal_moves())
        units = [u for u in (g.p[0].circles[c] for c in ("VC", "BC", "FL", "FR", "BL", "BR")) if u is not None
                 and not g.inst[u].locked]
        self.assertEqual(m, ("trigger", units[1], units[0]))
        self.assertEqual(hooks_of(p), ["Critical", "Power"])

    def test_lone_auto_weight_then_select_window(self):
        g = reach("ab_use", pred=lambda g: g.pending[2]["frame"].kind == "auto" and g.pending[2]["frame"].k == 0
                  and g.pending[2].get("why") == "cost")
        p = scripted(g, AutoAbility="AbilityList.SetWeight(0, 0)", SelectWindow="Command.SetIndex(0)")
        self.assertEqual(p.choose(g, g.legal_moves()), ("no",))         # request 16: weight 0, not mandatory -> dropped
        self.assertEqual(hooks_of(p), ["AutoAbility"])
        p = scripted(g, AutoAbility="AbilityList.SetWeight(0, 1)", SelectWindow="Command.SetIndex(0)")
        self.assertEqual(p.choose(g, g.legal_moves()), ("yes",))
        self.assertEqual(hooks_of(p), ["AutoAbility", "SelectWindow"])
        p = scripted(g, AutoAbility="AbilityList.SetWeight(0, 1)", SelectWindow="Command.SetIndex(1)")
        self.assertEqual(p.choose(g, g.legal_moves()), ("no",))         # "pay this cost?" = SelectWindow

    def test_exe_ability_pick(self):
        class Fixed:                                                    # rand[0, n) returns r, choice the first
            def __init__(self, r):
                self.r = r

            def randrange(self, n):
                return self.r

            def choice(self, xs):
                return xs[0]
        pick = lua_ai.exe_ability_pick
        self.assertEqual([pick([0, 50], [1, 1], Fixed(r)) for r in (0, 1, 49)], [0, 1, 1])   # 0 gets 1 roll in 50
        self.assertEqual([pick([1, 1, 1], [1, 1, 1], Fixed(r)) for r in (0, 1, 2)], [0, 0, 1])  # the last never
        self.assertEqual(pick([0, 0], [0, 1], Fixed(0)), 1)            # all 0: inactive dropped, random of the rest
        self.assertEqual(pick([0], [0], Fixed(0)), None)                # nothing activatable: the caller's fallback
        self.assertEqual(pick([5], [0], Fixed(0)), 0)                   # a weight > 0 picks it anyway
        self.assertEqual(pick([0, 5, 0], [0, 1, 1], Fixed(0)), 0)       # a weight > 0 keeps inactive entries in
        self.assertEqual(pick([0, 5], [0, 1], Fixed(0)), 1)             # ... but the last weight is not checked

    def test_select_window_index(self):
        g = reach("ab_use", pred=lambda g: not (g.pending[2]["frame"].kind == "auto"
                                                and g.pending[2].get("why") in ("cost", "optional")))
        p = scripted(g, SelectWindow="Command.SetIndex(1)")
        self.assertEqual(p.choose(g, g.legal_moves()), ("no",))         # 0 = yes, 1 = no (Common_IsGAssist)
        p = scripted(g, SelectWindow="Command.SetIndex(0)")
        self.assertEqual(p.choose(g, g.legal_moves()), ("yes",))

    def test_cost_one_card_per_call(self):
        g = reach("ab_cost", pred=lambda g: max(len(m[1]) for m in g.legal_moves()) >= 1)
        p = scripted(g, Cost="LuaCardList.SetWeight(LuaCardList.GetSize() - 1, 99)")
        m = p.choose(g, g.legal_moves())
        self.assertIn(m, g.legal_moves())
        need = max(len(x[1]) for x in g.legal_moves())
        self.assertEqual(p.stats["calls"]["Cost"], need)

    def test_ability_target_and_select(self):
        g = reach("ab_select")
        picks = [m for m in g.legal_moves() if m[0] == "pick"]
        p = scripted(g, AbilityTarget=f"LuaCardList.SetWeight({len(picks) - 1}, 5)",
                     AbilityCall_Card=f"LuaCardList.SetWeight({len(picks) - 1}, 5)")
        self.assertEqual(p.choose(g, g.legal_moves()), picks[-1])
        self.assertIn(hooks_of(p)[0], ("AbilityTarget", "AbilityCall_Card"))

    def test_ability_option(self):
        g = reach("ab_option")
        opts = g.legal_moves()
        p = scripted(g, AbilitySelect=f"IndexList.SetWeight({len(opts) - 1}, 3)")
        self.assertEqual(p.choose(g, opts), opts[-1])


class Failures(unittest.TestCase):
    """A hook that raises, is missing or never returns: recorded, and the decision still gets a legal answer."""

    def test_error_is_recorded(self):
        g = reach("attack")
        p = scripted(g, Attacker="error('boom')")
        m = p.choose(g, g.legal_moves())
        self.assertIn(m, g.legal_moves())
        self.assertEqual(p.stats["errors"]["Attacker"], 1)
        self.assertIn("boom", p.samples["errors"]["Attacker"][0])

    def test_missing_hook(self):
        g = reach("trigger")
        p = scripted(g, Power="")
        p.L.execute("FightLuaUpdate_Power = nil FightLuaUpdate_Critical = nil FightLuaUpdate_StandTrigger = nil "
                    "FightLuaUpdate_Heal = nil")
        self.assertIn(p.choose(g, g.legal_moves()), g.legal_moves())
        self.assertGreaterEqual(p.stats["missing"]["Power"], 1)

    def test_runaway_hook_hits_the_instruction_limit(self):
        g = reach("attack")
        p = scripted(g, Attacker="while true do end")
        self.assertIn(p.choose(g, g.legal_moves()), g.legal_moves())
        self.assertIn("instruction limit", p.samples["errors"]["Attacker"][0])


class Patches(unittest.TestCase):
    """Proposed AI changes (vgsim/ai_patches/*.lua) run after the AI files and again after each reload."""

    def player(self, g, patch):
        from vgsim import train
        text = (train.PATCHES / f"{patch}.lua").read_text(encoding="utf-8") if patch else None
        p = lua_ai.LuaAIPlayer(110, 1, reload_each_call=False, patch=text)
        p._start(g, 0)
        p.host.ctx = lua_ai.Ctx()
        return p

    def test_patch_runs_after_load_and_reload(self):
        g = reach("main")
        p = lua_ai.LuaAIPlayer(100, 1, patch="PATCHED = (PATCHED or 0) + 1")
        p._start(g, 0)
        self.assertEqual(p.L.execute("return PATCHED"), 1)
        p._reload()
        self.assertEqual(p.L.execute("return PATCHED"), 2)             # again after the fight_ai files
        p._fresh()
        self.assertEqual(p.L.execute("return PATCHED"), 1)             # a new think starts from nothing

    def test_fresh_state_per_request(self):
        # exe: FighterThinkAI vf51 0x14013fb50 rebuilds the FightLua (0x140173450) after every request
        g = reach("main", decks=(130, 130), reg=cdb.VINTAGE)
        p = lua_ai.LuaAIPlayer(110, 1, patch="PATCHED = 1")
        p._start(g, 0)
        p.L.execute("FrontCircleList[3] = nil LEFTOVER = 1")
        p._reload()                                                     # a second call of the same think
        self.assertEqual(p.L.execute("return #FrontCircleList"), 2)
        p.choose(g, g.legal_moves())                                    # the next think starts fresh
        self.assertEqual(p.L.execute("return #FrontCircleList"), 3)
        self.assertIsNone(p.L.execute("return LEFTOVER"))
        self.assertEqual(p.L.execute("return PATCHED"), 1)
        self.assertGreater(len(p.L.execute("return DeckCardTbl")), 0)
        old = lua_ai.LuaAIPlayer(110, 1, fresh_state=False)
        old._start(g, 0)
        old.L.execute("FrontCircleList[3] = nil")
        old.choose(g, g.legal_moves())
        self.assertLess(old.L.execute("return #FrontCircleList"), 3)      # the older model keeps common globals

    def test_patch_syntax_error_is_a_load_error(self):
        g = reach("main")
        p = lua_ai.LuaAIPlayer(100, 1, patch="this is not lua")
        p._start(g, 0)
        self.assertTrue(any(e.startswith("patch:") for e in p.load_errors))

    def test_front_list_copy(self):
        # retail CheckFrontCircle_G1Over removes circles from the global FrontCircleList (built once, global_list.lua)
        g = reach("main", decks=(130, 130), reg=cdb.VINTAGE, pred=lambda g: g.turn >= 5)
        if g.p[0].circles["BC"] is None or g.p[0].circles["BL"] is not None or g.p[0].circles["BR"] is not None:
            self.skipTest("board differs (BC filled, BL / BR empty expected)")
        u = next(x for x in g.p[0].deck if g.card(x).is_unit and g.card(x).grade <= 1)
        g.move(u, "circle", "BL")
        retail = self.player(g, None)
        retail.L.execute("CheckFrontCircle_G1Over(0, false)")
        self.assertLess(retail.L.execute("return #FrontCircleList"), 3)
        fixed = self.player(g, "front_list_copy")
        fixed.L.execute("CheckFrontCircle_G1Over(0, false)")
        self.assertEqual(fixed.L.execute("return #FrontCircleList"), 3)

    def guard_at_five(self, patch):
        """P0 (Asura Kaiser deck, AI 0210) at 5 damage holds Battleraizer 10000, Death Army Lady 5000, Brutal Jack
        5000, Twin Blader (perfect guard) and Monster Frank; P1's boosted vanguard (17000) attacks with FL 11000 and
        FR 15000 still to come. A scripted Guard answer puts all three shields down (31000 vs 17000)."""
        from vgsim import train
        from vgsim.tests.test_rules import set_vg, take, to_battle
        g = reach("main", decks=(131, 131), reg=cdb.VINTAGE)
        me, op = g.p[0], g.p[1]
        for u in list(me.hand):
            g.move(u, "deck_bottom")
        for cid in (15031, 15438, 15028, 15218, 15036):
            g.move(take(g, 0, cid), "hand")
        set_vg(g, 0, 15007)
        for _ in range(5 - len(me.damage)):                    # new copies: take() would find the same card again
            u = g._new(15030, 0)
            me.deck.insert(0, u)
            g.inst[u].zone = "deck"
            g.move(u, "damage")
        set_vg(g, 1, 15007)
        for pos, cid in (("BC", 15030), ("FL", 15028), ("FR", 15438), ("BR", 15030)):
            if op.circles[pos] is not None:
                g.move(op.circles[pos], "drop")
            g.move(take(g, 1, cid), "circle", pos)
        to_battle(g, tp=1, turn=11)
        g.apply(("attack", "VC", "VC", True))
        gp = GreedyPlayer(1)
        while g.pending and g.pending[0] == 1:
            g.apply(gp.choose(g, g.legal_moves()))
        if not g.pending or g.pending[:2] != (0, "guard"):
            self.skipTest(f"no guard decision ({g.pending and g.pending[:2]})")
        text = (train.PATCHES / f"{patch}.lua").read_text(encoding="utf-8") if patch else None
        p = lua_ai.LuaAIPlayer(210, 1, reload_each_call=False, patch=text)
        p._start(g, 0)
        p.L.execute("FightLuaUpdate_Guard = function() for i = 0, LuaCardList.GetSize() - 1 do "
                    "local id = LuaCardList.GetCardId(i) "
                    "if id == 15031 or id == 15438 or id == 15028 then LuaCardList.SetWeight(i, 100) end end end")
        p._apply_patch()
        m = p.choose(g, g.legal_moves())
        placed = [m[1]] + list(p._guard_plan[1]) if m[0] == "guard" else []
        return sorted(g.inst[u].cid for u in placed)

    def test_guard_budget(self):
        self.assertEqual(self.guard_at_five(None), [15028, 15031, 15438])
        kept = self.guard_at_five("guard_budget")
        self.assertEqual(len(kept), 2)                          # 27000 vs 17000: one trigger to spare
        self.assertIn(15031, kept)                              # Battleraizer; the other 5000 stays for FL / FR
        self.assertEqual(sorted(self.guard_at_five("guard_budget4")), kept)   # the 4-damage version: same at 5

    def test_ability_rules_gate(self):
        # act_no / no rules veto a card's ability inside the AI's own *_Special functions (same gate as ai_debug.py)
        from vgsim import train
        g = reach("main", decks=(130, 130), reg=cdb.VINTAGE)
        rules = "VGFIX_RULES = {act_no = {[15009] = {[1] = true}}, no = {}, yes = {}, act_yes = {}}\n"
        p = lua_ai.LuaAIPlayer(110, 1, reload_each_call=False,
                               patch=rules + (train.PATCHES / "ability_rules.lua").read_text(encoding="utf-8"))
        p._start(g, 0)
        u = next(iter(g.inst))
        p.host.ctx = lua_ai.Ctx(abilities=[(u, 15009, 1, 1), (u, 15009, 0, 1)])
        self.assertFalse(p.L.execute("return StartupAbility_Special(0, 0, 1)"))
        self.assertEqual(p.L.execute("return AbilityList.GetWeightAbility(0)"), 0)
        self.assertNotEqual(p.L.execute("return __vgfix_gate_StartupAbility_Special"), None)

    def test_trigger_no_double_shield(self):
        g = reach("main", decks=(130, 130), reg=cdb.VINTAGE)
        p = self.player(g, "trigger_no_double_shield")
        self.assertEqual(p.L.execute("return GetTotalShield_FromGCircle_R() + GetTotalShield_FromGCircle()"), 0)


class RealAI(unittest.TestCase):
    """The game's own scripts, whole fights."""

    def fight(self, ai_deck, other, reg, seed):
        d0, d1 = deck(ai_deck, reg), deck(other, reg)
        p = lua_ai.LuaAIPlayer(d0.ai_file, seed)
        g = Game(DB, d0, d1, seed=seed, first=seed % 2, log=False)
        gp = GreedyPlayer(seed)
        while not g.over:
            a = p if g.decider == 0 else gp
            g.apply(a.choose(g, g.legal_moves()))
            g.validate()
        return p, g

    def test_ai_0100_on_retail_yuki(self):
        for seed in (1, 2, 3):
            p, g = self.fight(32, 32, cdb.STANDARD, seed)
            self.assertEqual(p.ai_no, 100)
            self.assertEqual(sum(p.stats["errors"].values()), 0, p.samples["errors"])
            self.assertEqual(dict(p.stats["no_row"]), {})
            for h in ("ChangeCard", "Ride", "SelectMainPhase", "Attacker", "Guard"):
                self.assertGreater(p.stats["calls"][h], 0, h)

    def test_ai_5032_on_updated_yuki(self):
        p, g = self.fight(432, 32, cdb.STANDARD, 4)
        self.assertEqual(p.ai_no, 5032)
        self.assertEqual(dict(p.stats["no_row"]), {})
        self.assertFalse(p.load_errors)

    def test_ai_0099_on_kai(self):
        for rid, seed in ((290, 5), (291, 6), (691, 7)):
            p, g = self.fight(rid, 290, cdb.VINTAGE, seed)
            if cdb.POOL != "author":                      # his install: these decks run his fan AIs (9290, 9691)
                self.assertIn(p.ai_no, (99, 6000 + rid))  # own_cpu_ai (installed 2026-11-07): 6000 + recipe, a copy of 99
            self.assertTrue(g.over)
            self.assertFalse(p.load_errors)

    def test_card_without_a_row_is_counted(self):
        g = reach("main")
        p = scripted(g)
        self.assertEqual(p.pre(-5, "NCall"), 0)                         # the game cannot weight a card it has no row for
        self.assertEqual(p.stats["no_row"][-5], 1)


if __name__ == "__main__":
    unittest.main()
