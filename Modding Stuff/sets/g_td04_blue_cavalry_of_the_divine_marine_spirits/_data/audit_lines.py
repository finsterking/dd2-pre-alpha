"""Line-by-line audit record for G-TD04 (2026-11-13): every ability forced on a set-up board (vgsim.force), then its text next
to vgsim's log of the resolution and an exact before / after diff of the board (power / critical per unit, card moves with
zones, rest / stand, face up / down, granted rows). The review of each record is in audit_verdicts.json; mismatches get fixed.

cd "Modding Stuff/tools" && VGSIM_ENGINE=152 VGSIM_EXTRA_MODS=vintage_g_td04 python -E -X utf8 ../sets/g_td04_blue_cavalry_of_the_divine_marine_spirits/_data/audit_lines.py [CLAN]
    -> ../output/vgsim/g_td04_blue_cavalry_of_the_divine_marine_spirits_vgsim/audit/<clan>.md
"""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / "tools"
sys.path.insert(0, str(TOOLS))
from vgsim import carddb as cdb  # noqa: E402
from vgsim import force  # noqa: E402
from vgsim.hunt import Probe, generate  # noqa: E402
from vgsim.players import GreedyPlayer  # noqa: E402
from vgsim import interp as ip  # noqa: E402

OUT = HERE.parents[2] / "output" / "vgsim" / "g_td04_blue_cavalry_of_the_divine_marine_spirits_vgsim" / "audit"


def state(g):
    s = {}
    for u, ins in g.inst.items():
        s[u] = {"owner": ins.owner, "zone": ins.zone, "pos": ins.pos, "rest": ins.rested, "fd": ins.face_down,
                "lock": ins.locked, "granted": len(ins.granted)}
        if ins.zone == "circle":
            s[u]["power"], s[u]["crit"] = g.power(u, battle_bonus=False), g.crit(u)
            s[u]["drive"] = g.card(u).drive
    return s


def diff(g, a, b, holder):
    out = []
    def who(u):
        w = "THIS" if u == holder else ("mine" if g.inst[u].owner == 0 else "opp")
        return f"{w} {g.card(u).name}"
    moved = collections.Counter()
    for u, y in b.items():
        x = a.get(u)
        if x is None:
            out.append(f"new {who(u)} in {y['zone']} {y['pos'] or ''}")
            continue
        if (x["zone"], x["pos"]) != (y["zone"], y["pos"]):
            moved[(x["owner"] == 0, x["zone"], y["zone"])] += 1
            if x["zone"] in ("circle", "gc") or y["zone"] in ("circle", "gc") or u == holder:
                out.append(f"{who(u)}: {x['zone']} {x['pos'] or ''} -> {y['zone']} {y['pos'] or ''}")
        if x.get("power") is not None and y.get("power") is not None and x["power"] != y["power"]:
            out.append(f"{who(u)} at {y['pos']}: power {x['power']} -> {y['power']} ({y['power'] - x['power']:+d})")
        if x.get("crit") is not None and y.get("crit") is not None and x["crit"] != y["crit"]:
            out.append(f"{who(u)} at {y['pos']}: critical {x['crit']} -> {y['crit']}")
        if x["rest"] != y["rest"] and y["zone"] == "circle":
            out.append(f"{who(u)} at {y['pos']}: {'REST' if y['rest'] else 'STAND'}")
        if x["fd"] != y["fd"] and y["zone"] in ("damage", "gzone"):
            out.append(f"{who(u)} in {y['zone']}: {'face down' if y['fd'] else 'face up'}")
        if y["granted"] > x["granted"]:
            out.append(f"{who(u)}: +{y['granted'] - x['granted']} granted row(s)")
        if x["lock"] != y["lock"]:
            out.append(f"{who(u)}: {'locked' if y['lock'] else 'unlocked'}")
    for (mine, z0, z1), n in sorted(moved.items(), key=str):
        if z0 not in ("circle", "gc") and z1 not in ("circle", "gc"):
            out.append(f"{'mine' if mine else 'opp'}: {n} card(s) {z0} -> {z1}")
    return out


GATES = {15: "Generation Break 1", 16: "Generation Break 2", 26: "Limit Break"}


def header(ab):
    """what the trigger / header says: circles, gate, once per turn, may pay, events (meaning), trigger filters, costs"""
    out = [f"circles {list(ab.circles) or 'any'}"]
    if ab.keyword in GATES:
        out.append(GATES[ab.keyword] + (f" {ab.active_value}" if ab.keyword == 26 else ""))
    if ab.flags & 1:
        out.append("1/turn")
    if ab.flags & 0x10000:
        out.append("may pay")
    for t in ab.trig:
        ev = t.get("event", 0)
        f = [(t.get(k, 0), t.get(k + "_value", 0)) for k in ("filter", "filter2", "filter3") if t.get(k)]
        out.append(f"event {ev & 0xFFFF}: {ip.EVENTS.get(ev & 0xFFFF, '?')}" + (f" filters {f}" if f else ""))
    costs = [c.get("cost", 0) for st in ab.st[:1] for c in st["costs"]]
    if costs:
        out.append("costs " + ", ".join(f"{ip.COSTS.get(x & 0xFFFF, ('?',))[0] if isinstance(ip.COSTS.get(x & 0xFFFF), tuple) else ip.COSTS.get(x & 0xFFFF, '?')} x{x >> 16}" for x in costs))
    return "; ".join(out)


def audit(db, deck, card, ab):
    try:
        g, h = force.board(db, deck, card, ab, 1)
    except Exception as ex:                               # noqa: BLE001
        return {"result": f"board failed: {ex}"}
    g.probe = Probe(db)
    for u in g.p[0].damage[:2]:                           # two face-down damage cards: counter charges show
        g.inst[u].face_down = True
    for p_, u in g.p[0].circles.items():                  # my rear-guards at REST (not the tested card): stands show
        if u is not None and u != h and p_ != "VC":
            g.inst[u].rested = True
    n0 = len(g.log_lines or [])
    a = state(g)
    r = {}
    try:
        ev = (ab.events[0] & 0xFFFF) if ab.events else None
        agents = [GreedyPlayer(1), GreedyPlayer(2)]
        if ab.kind == 1:
            g._cc = None
            g._cont()
        elif ab.kind == 8:
            g.p[0].strode_turn = -1
            g._do_stride(0, ("stride", h), None)
            g._run()
        elif ab.kind == 2 and ev in (3, 12) and force._attack(g, h, ab):
            g._run()
        elif ab.kind in (0, 2) and ev is not None:      # 0 = a hidden (granted) row: run it like an AUTO
            if not force._event_place(g, h, ev):
                subject = force._subject(g, h, ev)
                why = g._trigger_check(ab, card.id, h, ev, subject, None, {})
                r["note"] = f"trigger check: {why}" if why else ""
                if why is not None:                       # refused: queued anyway (the trigger check queues it otherwise)
                    g.standby.append({"player": 0, "holder": h, "ab": ab, "cid": card.id,
                                      "ctx": {"subject": subject, "fsub": None, "event": ev}})
            g._run()
        elif ab.kind == 3:
            g._cc = None
            acts = [m for m in g._act_moves(0) if m[1] == h and m[3] == ab.index]
            if acts:
                g.pending = (0, "main", None)
                g.apply(acts[0])
            else:
                r["note"] = "ACT not legal here, forced"
                f = ip.Frame(ab, 0, h, card.id, "act")
                g.frames.append(f)
                g._run()
        steps = 0
        while g.pending and not g.over and steps < 200 and (g.frames or g.standby or g.pending[1].startswith("ab_")
                                                             or g.pending[1] == "auto_order"):
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
            steps += 1
    except Exception as ex:                               # noqa: BLE001
        r["error"] = f"{type(ex).__name__}: {ex}"
    r["log"] = [x.strip() for x in (g.log_lines or [])[n0:]][:30]
    r["diff"] = diff(g, a, state(g), h)
    if ab.kind == 1:                                      # a CONT is on in both snapshots: my units against their printed
        g._cc = None                                      # power / critical, and the granted rows they hold
        for p_, u in g.p[0].circles.items():
            if u is not None:
                c_ = g.card(u)
                base = c_.power if c_.power < 0x80000000 else None
                extra = f", +{len(g.inst[u].granted)} granted" if g.inst[u].granted else ""
                r["diff"].append(f"{'THIS' if u == h else 'mine'} {c_.name} at {p_}: power {g.power(u, battle_bonus=False)}"
                                 f" (printed {base}), critical {g.crit(u)}{extra}")
    return r


def main():
    clan = sys.argv[1] if len(sys.argv) > 1 else None
    db = cdb.load_db()
    cards = db["cards"]
    decks = {}
    for did, deck, ids in generate(db)[0]:
        for c in ids:
            decks.setdefault(c, deck)
    OUT.mkdir(parents=True, exist_ok=True)
    by_clan = collections.defaultdict(list)
    for c in sorted(cards.values(), key=lambda c: c.id):
        if c.code.startswith("G-TD04/") and c.abilities:
            by_clan[c.clan].append(c)
    sys.path.insert(0, str(TOOLS / "donor_modtool"))
    import modtool  # noqa: E402
    names = {v: k.replace(" ", "_") for k, v in modtool.CLANS.items()} | {1: "cray_elemental"}
    for cl, cs in sorted(by_clan.items()):
        nm = names.get(cl, f"clan{cl}")
        if clan and clan != nm:
            continue
        lines = [f"# G-TD04 audit record: {nm}", ""]
        for c in cs:
            deck = decks.get(c.id)
            lines += [f"## {c.code} {c.name} (G{c.grade}, power {c.power}, shield {c.shield})", "", "Text: " + c.text, ""]
            for ab in c.abilities:
                if not ab.steps:
                    lines.append(f"- #{ab.index}: no row (text only / marker)")
                    continue
                if deck is None:
                    lines.append(f"- #{ab.index}: no generated deck")
                    continue
                r = audit(db, deck, c, ab)
                lines.append(f"- #{ab.index} kind {ab.kind} events {ab.events}: {r.get('note', '')} {r.get('error', '')}")
                lines.append("    HEADER: " + header(ab))
                lines += ["    log: " + x for x in r.get("log", []) if not x.startswith(("T1 ", "P1 mull", "P2 mull"))]
                lines += ["    CHANGE: " + x for x in r.get("diff", [])]
            lines.append("")
        (OUT / f"{nm}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(nm, len(cs), "cards")


if __name__ == "__main__":
    main()
