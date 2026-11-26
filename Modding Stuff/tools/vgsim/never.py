"""Abilities of the vintage mod cards that never completed anywhere in the sim: not in the hunt's fights (runs/hunt), not
with the eager AI (runs/eager.json), not in the forced scenario (runs/scenario.json, `scenario --all`). That list is the
to-do: each entry is either a card bug or a hole in the sim's coverage (2026-11-10: Tankraizer and Energyraizer were found
by two counters someone happened to read).

    python -E -X utf8 -m vgsim.never [--date 20261110]     -> Modding Stuff/notes/never_completed_<date>.md
Run first: `vgsim hunt --reg vintage`, `vgsim eager`, `vgsim scenario --all`.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json

from . import carddb as cdb
from .scenario import card_text

RUNS = cdb.RUNS
DONE = ("completed", "cont applied")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", default=datetime.date.today().strftime("%Y%m%d"))
    args = p.parse_args()
    db = cdb.load_db()
    hunt = collections.defaultdict(collections.Counter)
    for f in sorted((RUNS / "hunt").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        if r.get("reg") == cdb.VINTAGE:
            for key, c in (r.get("probe") or {}).get("c", {}).items():
                hunt[key].update(c)
    eager = json.loads((RUNS / "eager.json").read_text(encoding="utf-8"))
    forced = json.loads((RUNS / "scenario.json").read_text(encoding="utf-8"))
    rows, total, effect_missing = collections.defaultdict(list), 0, []
    for card in sorted(db["cards"].values(), key=lambda c: c.code):
        if not card.mod or card.reg != cdb.VINTAGE:
            continue
        for ab in card.abilities:
            if not any(st.get(k) for st in ab.st for k in ("conditions", "costs", "selects", "effects")):
                continue                                   # a text-only row (keyword, reminder)
            total += 1
            key = f"{card.id}#{ab.index}"
            h, e, s = hunt.get(key, {}), (eager.get(key) or {}).get("c", {}), forced.get(key) or {}
            if s.get("missing"):
                effect_missing.append(f"- {card.code} #{ab.index} {card.name}: {'; '.join(map(str, s['missing']))[:200]}")
            if any(h.get(k) for k in DONE) or any(e.get(k) for k in DONE) or s.get("result") == "resolved" or \
                    (s.get("result") == "CONT" and s.get("observed")):
                continue
            text = card_text(card, ab) or ""
            group = card.code.split("/")[0] if text else "hidden rows (no printed text: granted, scheduled or helper rows)"
            rows[group].append(
                f"- **{card.code} #{ab.index} {card.name}** (G{card.grade}): fights {dict(h) or 'never met'}; eager "
                f"{dict(e) or (eager.get(key) or {}).get('why') or 'not run'}; forced {s.get('result', 'not run')}"
                f"{' ' + str(s.get('notes')) if s.get('notes') else ''}" + (f"\n  - {text[:260]}" if text else ""))
    n = sum(len(v) for v in rows.values())
    out = [f"# Abilities that never completed in the sim ({args.date})", "",
           f"{n} of {total} ability rows of the vintage mod cards never completed in the fights, with the eager AI or in the "
           "forced scenario. Each one is a card bug or a hole in the sim's coverage: read it against the card.", ""]
    for name in sorted(rows):
        out += [f"## {name} ({len(rows[name])})", *rows[name], ""]
    out += [f"## Forced scenario: a printed effect did not happen ({len(effect_missing)})", *effect_missing, ""]
    path = cdb.WORK / "notes" / f"never_completed_{args.date}.md"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"{n} of {total} rows never completed, {len(effect_missing)} with a printed effect missing -> {path}")
    for name in sorted(rows):
        print(f"  {name}: {len(rows[name])}")


if __name__ == "__main__":
    main()
