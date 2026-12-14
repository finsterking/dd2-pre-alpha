"""vgsim mirror of the engine numbers BT16 (mods/vintage_bt16, built 2026-11-07, NOT installed) uses, plus the retail codes
its rows need that vgsim had no branch for. Loaded by carddb.load_db() when VGSIM_EXTRA_MODS names vintage_bt16, so the
plain (installed) vgsim is unchanged. Kept out of interp.py / engine.py while the ai-training session edits them; fold it in
when BT16 is installed (engine 10.6.95).

Mirrors (engine source mods/shared/native/donor_bt10_111, v10.6.95, legion.c / delete.c):
  event 908      legion_fire: right after 483, same player, the leader as the event card; every card of that player can
                 react (legion_vg_dispatch: OWNER(self) == OWNER(event card)); the header circle decides where it is active
  condition 1066 legion_turn_condition: the condition player performed Legion in this turn (g_legion_turn == TURN_NO)
  action 905     delete_effect: each target (a vanguard) is noted as deleted until its owner's turn ends (this turn + 1 when
                 the effect's player is not the owner), then event 909 to the effect's player with that card
  event 909      delete_dispatch: the event card is the holder's opponent's
  condition 1065 delete_condition: a noted card of the condition player's opponent is still on VC and its turn has not ended
  (10.6.110)     ab_usable_hook: a deleted vanguard's abilities cannot be used (ACTs too; AUTO / CONT go by statuses 300 / 197)
Installed since 2026-11-08 (vintage_bt16 0.1.8, engine 10.6.108+): load_db always loads this mirror.
The retail codes BT16 needed (action 203 ChangeBasePower, event 310 "beginning of your opponent's ride phase", duration 6)
are native in interp.py / engine.py since 2026-11-07 (ai-training session) and were removed from here.
"""
from __future__ import annotations

from . import engine as eng
from . import game_features as gf
from . import interp as ip

EV_VG_LEGION, EV_OPP_DELETED = 908, 909
ACT_DELETE = 905
C_OPP_DELETED, C_LEGION_TURN = 1065, 1066
_done = False


def install():
    global _done
    if _done:
        return
    _done = True
    ip.EVENTS.setdefault(EV_VG_LEGION, "mod engine 10.6.95 (legion.c, BT16): your vanguard performed Legion")
    ip.EVENTS.setdefault(EV_OPP_DELETED, "mod engine 10.6.95 (delete.c, BT16): your opponent's vanguard is deleted")
    ip.ACTIONS.setdefault(ACT_DELETE, ("mod engine 10.6.95 (delete.c): the targets are deleted until their owner's turn "
                                       "ends + event 909", "known"))
    ip.CONDITIONS.setdefault(C_OPP_DELETED, ("mod engine 10.6.95 (delete.c): your opponent has a deleted vanguard", "known"))
    ip.CONDITIONS.setdefault(C_LEGION_TURN, ("mod engine 10.6.95 (legion.c): you performed Legion this turn", "known"))

    cond0, eff0 = ip.condition, ip.effect

    def condition(g, f, c, owner=None, holder=None):
        kind = c.get("kind", c.get("cond_kind", 0))
        if kind in (C_OPP_DELETED, C_LEGION_TURN):
            owner = f.owner if f else owner
            if kind == C_LEGION_TURN:
                return getattr(g.p[owner], "legion_turn", None) == g.turn
            return any(o != owner and is_deleted(g, u) for u, o, _until in getattr(g, "deleted", ()))
        return cond0(g, f, c, owner, holder)

    def is_deleted(g, u):
        return any(d == u and until >= g.turn and g.pos_of(u) == "VC" for d, _o, until in getattr(g, "deleted", ()))

    def effect(g, f, e):
        a = e.get("action", 0)
        if a == ACT_DELETE:
            if not hasattr(g, "deleted"):
                g.deleted = []
            for u in ip._units(ip.targets(g, f, e)):
                if u not in g.inst or g.pos_of(u) != "VC":
                    continue
                if is_deleted(g, u):                        # Q857 / Q880: deleting a deleted unit does nothing (no event 909)
                    continue
                o = g.inst[u].owner
                ins = g.inst[u]                            # the delete's own statuses (this step's 203 / 197 / 300, applied
                marks = g.__dict__.setdefault("delete_marks", {})   # just before 905): dropped again if it becomes a heart
                marks[u] = ([m for m in ins.mods if m[0] == "base_power"],
                            [s for s in ins.status if s[0] in ("lost_auto", "lost_cont")])
                g.deleted = [d for d in g.deleted if d[0] != u] + [(u, o, g.turn + (1 if o != f.owner else 0))]
                g.log(f"    {g.card_name(f)}: deletes {g.name(u)} (until the end of turn {g.deleted[-1][2]})", frame=f)
                g.fire(EV_OPP_DELETED, u, player=f.owner)
            return
        return eff0(g, f, e)

    ip.condition, ip.effect = condition, effect

    playable0 = eng.Game._playable

    def playable(self, ab, i, u):                          # engine 10.6.110: a deleted vanguard's ACTs are unusable
        return not is_deleted(self, u) and playable0(self, ab, i, u)

    eng.Game._playable = playable

    stride0 = eng.Game.stride

    def stride(self, i, gu):                               # delete.c delete_heart_made (2026-12-05, Super fix list): a heart
        v = self.vg(i)                                     # is no unit (CR 6.5.2.2.2), so a deleted vanguard strided over
        if v is not None and is_deleted(self, v) and gf.engine_piece(gf.DELETE_HEART_MARK):   # loses the delete's statuses (exe: 0x140112d30 on the heart's list
            mods, stats = getattr(self, "delete_marks", {}).pop(v, ([], []))   # with the 0x67 entry's source ability) and
            ins = self.inst[v]                             # the note: the G unit gets 15000 + the printed power
            ins.mods = [m for m in ins.mods if not any(m is x for x in mods)]
            ins.status = [s for s in ins.status if not any(s is x for x in stats)]
            self.deleted = [d for d in self.deleted if d[0] != v]
            self._cc = None
            self.log(f"  {self.name(v)} is no longer deleted (it became a heart)")
        stride0(self, i, gu)

    eng.Game.stride = stride

    legion0 = eng.Game.legion

    def legion(self, i, mate):
        legion0(self, i, mate)
        self.p[i].legion_turn = self.turn
        self.fire(EV_VG_LEGION, self.vg(i), player=i)

    eng.Game.legion = legion

    from . import scenario as sc                            # the forced-ability boards: set up 1065 / 1066
    meet0 = sc.meet

    def meet(g, db, card, ab, h, notes):
        kinds = {c.get("kind") for st in ab.st[:2] for c in st.get("conditions", [])}
        if C_OPP_DELETED in kinds and g.vg(1) is not None:
            g.deleted = [(g.vg(1), 1, 10 ** 9)]           # (the board may be set up before the event turn)
        if C_LEGION_TURN in kinds:
            g.p[0].legion_turn = g.turn
        meet0(g, db, card, ab, h, notes)
        notes[:] = [n for n in notes if n not in (f"condition kind {C_OPP_DELETED} not set up",
                                                  f"condition kind {C_LEGION_TURN} not set up")]

    sc.meet = meet
