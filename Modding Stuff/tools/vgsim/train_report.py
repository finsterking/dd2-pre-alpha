"""Tables from a train.py run folder (fights.jsonl) -> report.md: win rates, the recorder's counters per side, ACT and
"you may" usage, and the coach's findings."""
from __future__ import annotations

import collections
import json
import math
from pathlib import Path

from . import carddb as cdb


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def deck_name(spec, cache={}):
    if spec not in cache:
        try:
            from .train import deck
            cache[spec] = deck(spec).name
        except Exception:                                 # noqa: BLE001
            cache[spec] = spec
    return cache[spec]


def load(out):
    return [json.loads(x) for x in (Path(out) / "fights.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


def wins_table(rows):
    by = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0])      # (a, b) -> P1 wins, P2 wins, draws, errors, turns
    for r in rows:
        t = by[(r["a"], r["b"])]
        if "error" in r:
            t[3] += 1
            continue
        t[{0: 0, 1: 1}.get(r["winner"], 2)] += 1
        t[4] += r["turns"]
    return by


def summarize(out, title=None):
    rows = load(out)
    if not rows:
        return "no fights"
    p1, p2 = rows[0]["p1"], rows[0]["p2"]
    lines = [f"# {title or Path(out).name}: P1 {p1} vs P2 {p2}", "",
             f"- fights {len(rows)}, errors {sum(1 for r in rows if 'error' in r)}, "
             f"{sum(r.get('secs', 0) for r in rows):.0f} s of play", ""]
    by = wins_table(rows)
    tot = [0, 0, 0]
    lines += ["| P1 deck | P2 deck | fights | P1 wins | P1 win % (95 % range) | avg turns |", "|---|---|---|---|---|---|"]
    for (a, b), (w1, w2, dr, err, turns) in sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        n = w1 + w2 + dr
        lo, hi = wilson(w1, n)
        tot[0] += w1
        tot[1] += w2
        tot[2] += dr
        lines.append(f"| {a} {deck_name(a)} | {b} {deck_name(b)} | {n} | {w1} | {100 * w1 / max(n, 1):.0f} "
                     f"({100 * lo:.0f}-{100 * hi:.0f}) | {turns / max(n, 1):.1f} |")
    n = sum(tot)
    lo, hi = wilson(tot[0], n)
    lines += ["", f"**All: P1 {p1} won {tot[0]} of {n} ({100 * tot[0] / max(n, 1):.1f} %, 95 % range "
              f"{100 * lo:.1f}-{100 * hi:.1f}); P2 {p2} won {tot[1]}; draws {tot[2]}.**", ""]
    if p1 != p2 and all(r["a"] == r["b"] for r in rows):
        lines += mirror_diff(rows, p1, p2)
    lines += side_tables(rows, 0, p1) + side_tables(rows, 1, p2)
    errs = [r for r in rows if "error" in r]
    if errs:
        lines += ["", "## Errors", ""]
        for r in errs[:5]:
            lines += [f"{r['a']} vs {r['b']} fight {r['k']}:", "```", r["error"].strip(), "```"]
    text = "\n".join(lines) + "\n"
    (Path(out) / "report.md").write_text(text, encoding="utf-8")
    return text


def mirror_diff(rows, p1, p2, min_offered=6, gap=0.3):
    """Same deck on both sides: per deck, the ACTs and "you may" answers whose use rate differs by `gap` or more."""
    lines = ["", f"## Same deck, two players: ability use that differs by {int(gap * 100)} points or more", "",
             f"Rates are uses / offers (ACT: main phases it could be played in; \"you may\": yes answers). "
             f"At least {min_offered} offers on each side.", "",
             f"| deck | ability | {p1} | {p2} |", "|---|---|---|---|"]
    decks = sorted({r["a"] for r in rows})
    for d in decks:
        rs = [r for r in rows if r["a"] == d]
        acts = [[collections.Counter(), collections.Counter()] for _ in (0, 1)]
        ab = [collections.defaultdict(lambda: [0, 0]) for _ in (0, 1)]
        for r in rs:
            for s in (0, 1):
                acts[s][0].update(r["rec"][s]["acts_offered"])
                acts[s][1].update(r["rec"][s]["acts_used"])
                for k, (y, no) in r["rec"][s]["ab_use"].items():
                    ab[s][k][0] += y
                    ab[s][k][1] += no
        out = []
        for k in set(acts[0][0]) | set(acts[1][0]):
            o0, o1 = acts[0][0][k], acts[1][0][k]
            if o0 >= min_offered and o1 >= min_offered:
                r0, r1 = min(1, acts[0][1][k] / o0), min(1, acts[1][1][k] / o1)
                if abs(r0 - r1) >= gap:
                    out.append((abs(r0 - r1), f"ACT {k}", f"{acts[0][1][k]}/{o0} ({100 * r0:.0f} %)",
                                f"{acts[1][1][k]}/{o1} ({100 * r1:.0f} %)"))
        for k in set(ab[0]) | set(ab[1]):
            y0, n0 = ab[0][k]
            y1, n1 = ab[1][k]
            if y0 + n0 >= min_offered and y1 + n1 >= min_offered:
                r0, r1 = y0 / (y0 + n0), y1 / (y1 + n1)
                if abs(r0 - r1) >= gap:
                    out.append((abs(r0 - r1), k, f"{y0}/{y0 + n0} ({100 * r0:.0f} %)", f"{y1}/{y1 + n1} ({100 * r1:.0f} %)"))
        for _, k, a, b in sorted(out, reverse=True):
            lines.append(f"| {d} {deck_name(d)} | {k} | {a} | {b} |")
    return lines


def side_tables(rows, side, who):
    n = len(rows)
    lines = ["", f"## P{side + 1} ({who})", ""]
    c = collections.Counter()
    for r in rows:
        c.update(r["rec"][side]["c"])
    lines += ["| counter | total | per fight |", "|---|---|---|"]
    for k, v in sorted(c.items()):
        lines.append(f"| {k} | {v} | {v / n:.2f} |")
    offered, used = collections.Counter(), collections.Counter()
    for r in rows:
        offered.update(r["rec"][side]["acts_offered"])
        used.update(r["rec"][side]["acts_used"])
    if offered:
        lines += ["", "ACTs: main phases where it could be played, and uses", "",
                  "| ACT | offered | used |", "|---|---|---|"]
        for k, v in offered.most_common(25):
            lines.append(f"| {k} | {v} | {used.get(k, 0)} |")
    ab = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        for k, (y, no) in r["rec"][side]["ab_use"].items():
            ab[k][0] += y
            ab[k][1] += no
    if ab:
        lines += ["", "\"You may\" / optional costs: yes and no answers", "", "| ability | yes | no |", "|---|---|---|"]
        for k, (y, no) in sorted(ab.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:30]:
            lines.append(f"| {k} | {y} | {no} |")
    samples = collections.defaultdict(list)
    for r in rows:
        for k, xs in r["rec"][side]["samples"].items():
            if len(samples[k]) < 4:
                samples[k] += [f"{r['a']} vs {r['b']} #{r['k']}: {x}" for x in xs[:2]]
    if samples:
        lines += ["", "Examples", ""]
        for k, xs in sorted(samples.items()):
            for x in xs[:4]:
                lines.append(f"- {k}: {x}")
    lines += coach_tables(rows, side)
    look = [r["look"][side] for r in rows if r["look"][side]]
    if look:
        s = collections.Counter()
        for x in look:
            for k in ("decisions", "searched", "changed", "rollouts", "rollout_errors"):
                s[k] += x[k]
        secs = sum(x["seconds"] for x in look)
        lines += ["", f"Look-ahead: {s['searched']} searched decisions of {s['decisions']}, "
                  f"{s['changed']} differ from greedy, {s['rollouts']} play-outs ({s['rollout_errors']} stopped by an "
                  f"engine error), {secs / max(len(look), 1):.1f} s per fight"]
    lua = [r["lua"][side] for r in rows if r["lua"][side]]
    if lua:
        e = collections.Counter()
        tn = collections.Counter()
        gaps = collections.Counter()
        for x in lua:
            e.update(x.get("errors", {}))
            tn.update(x.get("took_nothing", {}))
            gaps.update(x.get("host_gaps", {}))
        lines += ["", f"Game CPU AI: hook errors {dict(e) or 'none'}; took nothing {dict(tn) or 'none'}; host calls "
                  f"vgsim answers 0 / false: {dict(gaps.most_common(15)) or 'none'}"]
    return lines


def coach_tables(rows, side):
    coached = collections.Counter()
    fights = 0
    for r in rows:
        if r["coached"][side]:
            fights += 1
        coached.update(r["coached"][side])
    if not coached:
        return []
    fnd = [(r, f) for r in rows for f in r["findings"][side]]
    by_kind = collections.Counter(f["kind"] for _, f in fnd)
    unconf = sum(r.get("unconfirmed", [0, 0])[side] for r in rows)
    lines = ["", f"### Coach: moves at least the gap below the look-ahead's best ({fights} fights coached; "
             f"{unconf} more were flagged but did not hold on fresh deals)", "",
             "| decision | coached | flagged | % |", "|---|---|---|---|"]
    for k, v in coached.most_common():
        lines.append(f"| {k} | {v} | {by_kind.get(k, 0)} | {100 * by_kind.get(k, 0) / v:.0f} |")
    pat = collections.Counter((f["kind"], f["pc"], f["pb"]) for _, f in fnd)
    gaps = collections.defaultdict(list)
    for _, f in fnd:
        gaps[(f["kind"], f["pc"], f["pb"])].append(f["gap"])
    lines += ["", "| decision | chose | look-ahead | times | mean gap |", "|---|---|---|---|---|"]
    for (k, a, b), v in pat.most_common(20):
        lines.append(f"| {k} | {a} | {b} | {v} | {sum(gaps[(k, a, b)]) / v:.2f} |")
    abk = collections.Counter(f["ab"] for _, f in fnd if f["ab"])
    if abk:
        lines += ["", "Abilities with flagged answers: " + ", ".join(f"{k} x{v}" for k, v in abk.most_common(12))]
    lines += ["", "Biggest gaps", ""]
    for r, f in sorted(fnd, key=lambda x: -x[1]["gap"])[:12]:
        lines.append(f"- {r['a']} vs {r['b']} #{r['k']} T{f['t']} {f['kind']}"
                     + (f" [{f['ab']}]" if f["ab"] else "")
                     + f" (damage {f['dmg'][0]}-{f['dmg'][1]}, hand {f['hand']}): chose {f['chose']}; "
                     f"look-ahead {f['best']} (gap {f['gap']})")
    return lines
