"""Legion mate audit: every ability of every Legion / D-Legion mate, played FROM THE MATE SPOT (2026-11-17, after The End as
The X's mate never got its "when this unit's attack hits": force.py queues an AUTO with the card as subject anyway, and
coverage counts an ability once anywhere, so a mate-only gap stayed invisible).

Baseline = the rules: a mate is a vanguard (CR Legion; the user's D-Legion rule "both count as a vanguard"), so its {VC}
abilities should work. Per pair (leader, mate) from the action 441 rows: Legion on a board, then the legion attacks a
vanguard and a rear-guard and hits both. Recorded per mate ability:
  AUTO  fired (reached the standby queue) / refused (its event came, the trigger check said no: reason) / not reached:
        a "this unit ..." event (SELF_EVENTS) the engine never fires with the mate as the event card = FINDING, or an
        event about other cards (the mate hears those as a holder: event_core_walk 0x1403135c0) = not exercised here;
        an event the engine fires again for the mate AND the mate hears as a holder = DOUBLE (triggers twice);
  ACT   FINDING: the main phase menu lists the leader's ACTs only (the mate card cannot be picked);
  CONT  applies (cont_collect 0x140326f10 takes every card of the fighter; the VC check passes for VC[1]).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.mate_audit            -> vgsim_reports/mate_audit.md + runs/mate_audit.json
"""
from __future__ import annotations

import json
import re
import sys

from . import carddb as cdb
from . import engine as eng
from . import interp as ip

OUT_JSON = cdb.RUNS / "mate_audit.json"
OUT_MD = cdb.HERE.parents[1] / "vgsim_reports" / "mate_audit.md"

# "When your vanguard attacks" events the engine fires a second time WITH the mate (fire_hook dl_attack_event); the mate
# also hears the leader's own one as a holder, so a mate ability on these triggers twice.
REFIRED_VANGUARD_ATTACKS = {25, 50, 150, 178, 340, 452}


def _off_vc(ev):
    """A "this unit ..." event that needs the card off VC (placed on / retired from / returned from RC, leaving the soul)."""
    m = str(ip.EVENTS.get(ev, ""))
    return "attack" not in m and bool(re.search(r"\bRC\b|soul", m))


def pairs(db):
    out = {}
    for c in db.values():
        for ab in c.abilities:
            for st in ab.st:
                if any(e.get("action") == 441 for e in st.get("effects", [])):
                    for s in st.get("selects", []):
                        for f in ("filter", "filter2", "filter3"):
                            if s.get(f, 0) & 0xFFFF == 1 and s.get(f + "_value") in db:
                                out.setdefault(s[f + "_value"], []).append(c.id)
    return {m: sorted(set(ls)) for m, ls in out.items()}


def _new_game(DB, spec):
    from .tests import test_interp as ti
    return ti.game(spec)


def scenario(DB, spec, leader_cid, mate_cid):
    """Board, Legion, two hitting attacks. Returns (game, mate uid, events fired with the mate as event card, trigger
    results {(ability index, event): None (triggered) or the refusal reason})."""
    from .tests import test_interp as ti
    g = ti.game(spec)
    lead = ti.set_vg(g, 0, leader_cid)
    ti.damage(g, 0, 4)                                  # Limit Break 4, counter blasts
    for _ in range(2):                                  # "discard a card named ..." costs (The End)
        h = g._new(mate_cid, 0)
        g.p[0].hand.append(h)
        g.inst[h].zone = "hand"
    mate = g._new(mate_cid, 0)
    g.p[0].deck.append(mate)
    g.inst[mate].zone = "deck"
    seen, results = set(), {}
    fire0, check0 = g._fire, g._trigger_check

    def fire(ev, subject, *a, **kw):                    # Game._fire: also the mate re-fires (MATE_REFIRE)
        if subject == mate:
            seen.add(ev)
        return fire0(ev, subject, *a, **kw)

    def check(a, cid, holder, event, subject, fsub, ctx):
        why = check0(a, cid, holder, event, subject, fsub, ctx)
        if holder == mate and cid == mate_cid:
            key = (a.index, event)
            if results.get(key, "x") is not None:
                results[key] = why
        return why

    g._fire, g._trigger_check = fire, check
    ti.main_of(g, 0)
    g.legion(0, mate)
    ti.settle(g)
    # a rear-guard for the opponent, to be hit by the second attack
    opp_rg = g.p[1].deck[-1]
    g.move(opp_rg, "circle", "FL")
    for target in ("VC", "FL"):
        g.inst[lead].rested = False
        g.turn, g.tp, g.pending, g.battle, g.trig, g.phase = 5, 0, None, None, None, "battle_start"
        g._run()
        if not g.pending or g.pending[1] != "attack":
            ti.settle(g)
        try:
            g.apply(("attack", "VC", target, False))
        except Exception:                               # target gone / not attackable: skip it
            continue
        ti.settle(g)
        ti.finish_battle(g)
        ti.settle(g)
        if g.battle is not None or not g.pending:
            break
    g._fire, g._trigger_check = fire0, check0
    return g, mate, seen, results


def audit_pair(DB, spec, leader_cid, mate_cid):
    c = DB[mate_cid]
    rows = []
    try:
        g, mate, seen, results = scenario(DB, spec, leader_cid, mate_cid)
        err = None
    except Exception as e:                              # report, keep going
        g, mate, seen, results, err = None, None, set(), {}, f"{type(e).__name__}: {e}"
    for ab in c.abilities:
        if ab.circles and not any("VC" in eng.CIRCLE_CODES.get(x, ()) for x in ab.circles):
            continue                                    # not a {VC} ability: nothing to expect from the mate spot
        if ab.kind == 3:
            rows.append({"ability": ab.index, "kind": "ACT", "verdict": "FINDING",
                         "why": "ACT: the main phase menu lists the leader's ACTs only (mate ACT UI gap)"})
        elif ab.kind == 1:
            rows.append({"ability": ab.index, "kind": "CONT", "verdict": "ok", "why": "applies (cont_collect)"})
        elif ab.kind == 2:
            for t in ab.trig or [{"event": e} for e in ab.events]:
                ev = t["event"] & 0xFFFF
                self_ev = ev in eng.SELF_EVENTS
                r = results.get((ab.index, ev), "not reached")
                if ev in REFIRED_VANGUARD_ATTACKS and not self_ev:
                    v, why = "DOUBLE", f"event {ev}: heard as a holder AND fired again with the mate (triggers twice)"
                elif r is None:
                    v, why = "ok", f"event {ev}: fired"
                elif r != "not reached":
                    v, why = "refused", f"event {ev}: {r}"
                elif self_ev and ev not in seen and _off_vc(ev):
                    v, why = "n/a", f"event {ev}: about this card on RC / in the soul, not a vanguard"
                elif self_ev and ev not in seen:
                    v, why = "FINDING", f"event {ev} ('this unit ...') was never fired with the mate as the event card"
                else:
                    v, why = "untested", f"event {ev}: about other cards; the mate hears it as a holder"
                rows.append({"ability": ab.index, "kind": "AUTO", "event": ev, "verdict": v, "why": why,
                             "meaning": str(ip.EVENTS.get(ev, ""))[:90]})
    return {"mate": mate_cid, "code": c.code, "name": c.name, "leader": leader_cid,
            "leader_code": DB[leader_cid].code, "error": err, "rows": rows}


def run(only=None):
    from .tests import test_interp as ti
    ti.setUpModule()
    DB = ti.DB["cards"]
    out = []
    for mate_cid, leaders in sorted(pairs(DB).items()):
        if only and only not in DB[mate_cid].code:
            continue
        out.append(audit_pair(DB, ti.V, leaders[0], mate_cid))
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    write_md(out)
    return out


def write_md(out):
    counts = {}
    lines = []
    for p in out:
        bad = [r for r in p["rows"] if r["verdict"] in ("FINDING", "DOUBLE", "refused")] + (
            [{"ability": "-", "kind": "-", "verdict": "ERROR", "why": p["error"]}] if p["error"] else [])
        for r in p["rows"]:
            counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
        if bad:
            lines.append(f"- **{p['code']} {p['name']}** (mate of {p['leader_code']})")
            for r in bad:
                lines.append(f"  - #{r['ability']} {r['kind']} {r['verdict']}: {r['why']}")
    head = [f"# Legion mate audit", "", f"{len(out)} mates; verdicts: " +
            ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), "",
            "FINDING = cannot work from the mate spot; DOUBLE = triggers twice; refused = its event came and the trigger "
            "check said no (often a real condition: check by hand).", ""]
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(head + lines) + "\n", encoding="utf-8")


def main(args=None):
    args = sys.argv[1:] if args is None else args
    out = run(args[0] if args else None)
    print(OUT_MD.read_text(encoding="utf-8")[:6000])


if __name__ == "__main__":
    main()
