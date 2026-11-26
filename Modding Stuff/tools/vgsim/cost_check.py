"""Cost legality check (2026-11-17, after Dragonic Overlord the End's "discard a card named The End" took any hand card:
cost_cands ignored the cost's zone low 0x55, and nothing compared it with the zone the cost names).

The exe builds a cost's card query from its zone like a select's (cost_setup 0x1400b0aa0: zone high + low qualifiers, then
the filter pairs and the grade). So for every cost entry that carries a zone low or filters, cost_cands must offer exactly
zone_cards(zone) passing filters_ok + _grade_ok. On a board with matching AND non-matching cards in every zone (copies of
the ability's own card included, for "named as this card"):
  LOOSE   cost_cands offers a card the zone / filters do not allow (the The End bug)          = FINDING
  STRICT  it leaves out a card they allow (often deliberate: "other than this card", statuses) = check by hand
Zone high 0 = the cost type's own zone (Counter Blast: face-up damage; Soul Blast: soul; discard: hand).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.cost_check            -> vgsim_reports/cost_check.md + runs/cost_check.json
"""
from __future__ import annotations

import collections
import json

from . import carddb as cdb
from . import interp as ip

OUT_JSON = cdb.RUNS / "cost_check.json"
OUT_MD = cdb.HERE.parents[1] / "vgsim_reports" / "cost_check.md"

DEFAULT_ZONE = {1: (7, 2), 2: (8, 0), 22: (8, 0), 24: (8, 0), 3: (4, 0)}   # type -> (high, low) when the row's high is 0


def board(ti, cid):
    """A game with the card on VC and, in hand / soul / face-up damage / drop / RCs, copies of it next to other cards."""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    holder = ti.set_vg(g, 0, cid)
    pl = g.p[0]

    def add(zone, uid):
        getattr(pl, zone).append(uid)
        g.inst[uid].zone = zone

    for zone in ("hand", "soul", "damage", "drop"):
        add(zone, g._new(cid, 0))
        for _ in range(2):
            if pl.deck:
                u = pl.deck.pop()
                add(zone, u)
    for pos in ("FL", "FR", "BC"):
        if pl.deck:
            g.move(pl.deck.pop(0), "circle", pos)
    copy = g._new(cid, 0)
    g.move(copy, "circle", "BL")
    return g, holder


def reference(g, f, e, t):
    zone = e.get("zone", 0)
    hi, lo = zone >> 16, zone & 0xFFFF
    if hi == 0:
        if t not in DEFAULT_ZONE:
            return None
        hi, dlo = DEFAULT_ZONE[t]
        lo = lo if lo not in (0, 1) else dlo
    try:
        cards = ip.zone_cards(g, f.owner, (hi << 16) | lo, f, f.holder)
    except Exception:
        return None
    pairs = ip._pairs(e)
    return {u for u in cards if ip.filters_ok(g, u, pairs) and ip._grade_ok(g, u, e)}


def run():
    from .tests import test_interp as ti
    ti.setUpModule()
    DB = ti.DB["cards"]
    out, counts = [], collections.Counter()
    for c in DB.values():
        for ab in c.abilities:
            for k, st in enumerate(ab.st):
                for e in st.get("costs", []):
                    zone = e.get("zone", 0)
                    if (zone & 0xFFFF) in (0, 1) and not e.get("filters"):
                        continue
                    t, n = ip.cost_parts(e)
                    try:
                        g, holder = board(ti, c.id)
                        f = ip.Frame(ab, 0, holder, c.id, "cost")
                        f.k = k
                        cands = (ip.cost_cands(g, f, e) or ([], 0))[0] or []
                        ref = reference(g, f, e, t)
                    except Exception as ex:
                        out.append({"code": c.code, "ability": ab.index, "step": k, "type": t, "zone": hex(zone),
                                    "verdict": "ERROR", "why": f"{type(ex).__name__}: {ex}"})
                        counts["ERROR"] += 1
                        continue
                    if ref is None or (not cands and not ref):
                        counts["skipped"] += 1
                        continue
                    cs = set(cands) - {holder} if t == 3 else set(cands)
                    ref = ref - {holder} if t == 3 else ref
                    loose, strict = cs - ref, ref - cs
                    v = "LOOSE" if loose else "STRICT" if strict else "ok"
                    counts[v] += 1
                    if v != "ok":
                        out.append({"code": c.code, "ability": ab.index, "step": k, "type": t, "zone": hex(zone),
                                    "filters": [(e.get(x), e.get(x + "_value")) for x in ("filter", "filter2", "filter3")
                                                if e.get(x)],
                                    "verdict": v, "extra": sorted(g.name(u) for u in loose),
                                    "missing": sorted(g.name(u) for u in strict)})
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    by = collections.defaultdict(list)
    for r in out:
        by[(r["verdict"], r["type"], r["zone"])].append(r)
    lines = ["# Cost legality check", "", "verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), "",
             "LOOSE = vgsim lets the cost be paid with a card the zone / filters do not allow (FINDING); STRICT = it leaves out "
             "an allowed card (check by hand). Grouped by (verdict, cost type, zone).", ""]
    for (v, t, z), rows in sorted(by.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
        r0 = rows[0]
        lines.append(f"- **{v}** type {t} zone {z}: {len(rows)} entries, e.g. {', '.join(r['code'] + '#' + str(r['ability']) for r in rows[:6])}"
                     + (f"; extra {r0.get('extra')[:3]}" if r0.get("extra") else "")
                     + (f"; missing {r0.get('missing')[:3]}" if r0.get("missing") else "")
                     + (f"; {r0['why']}" if r0.get("why") else ""))
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return counts


def main(args=None):
    run()
    print(OUT_MD.read_text(encoding="utf-8")[:8000])


if __name__ == "__main__":
    main()
