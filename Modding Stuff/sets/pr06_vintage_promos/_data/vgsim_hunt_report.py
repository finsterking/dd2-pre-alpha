"""Sum the G-TD check fights (output/vgsim/pr06_vintage_promos_vgsim/hunt/*.json, vgsim_fights.py) per PR ability: how often it
triggered / started / completed / was cancelled, why it did not trigger when its event happened, unknown codes, crashes.
Writes output/vgsim/pr06_vintage_promos_vgsim/hunt_summary.json and prints the abilities that never completed. Needs VGSIM_EXTRA_MODS=vintage_pr06.
"""
import collections
import json
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WORK / "tools"))
from vgsim import carddb as cdb  # noqa: E402

assert "vintage_pr06" in os.environ.get("VGSIM_EXTRA_MODS", "")
HUNT = WORK / "output" / "vgsim" / "pr06_vintage_promos_vgsim" / (sys.argv[1] if len(sys.argv) > 1 else "hunt")
db = cdb.load_db()
cards = db["cards"]
c, why = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
crashes, unknown, fights, decks = [], collections.Counter(), 0, 0
for p in sorted(HUNT.glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    decks += 1
    fights += d.get("n", 0)
    crashes += [{**x, "deck": d["deck"]} for x in d.get("crashes", [])]
    unknown.update(d.get("unknown", {}))
    for k, v in d["probe"]["c"].items():
        c[k].update(v)
    for k, v in d["probe"]["why"].items():
        why[k].update(v)
OURS = set(json.loads((Path(__file__).resolve().parent / "ids.json").read_text(encoding="utf-8")))
rows = {}
for cid, card in sorted(cards.items()):
    if card.code not in OURS:      # this mod's codes only (ids.json), not every PR card of the game
        continue
    for a in card.abilities:
        k = f"{cid}#{a.index}"
        rows[k] = {"code": card.code, "name": card.name, "ability": a.index, "kind": a.kind, **dict(c.get(k, {})),
                   "why_not": dict(collections.Counter(why.get(k, {})).most_common(4))}
(HUNT.parent / f"{HUNT.name}_summary.json").write_text(json.dumps({"decks": decks, "fights": fights, "crashes": crashes,
                                                            "unknown": dict(unknown), "abilities": rows}, indent=1),
                                               encoding="utf-8")
print(f"{decks} decks, {fights} fights, {len(crashes)} crashes, unknown codes {dict(unknown) or 'none'}")
keys = sorted({kk for r in rows.values() for kk in r if kk not in ("code", "name", "ability", "kind", "why_not")})
print("counters:", keys)
never = [r for r in rows.values() if not r.get("completed") and not r.get("cont_applied") and r["kind"] in (2, 3)]
print(f"{len(rows)} PR rows; AUTO / ACT never completed: {len(never)}")
for r in sorted(never, key=lambda r: r["code"]):
    print(f"  {r['code']} #{r['ability']} kind {r['kind']} {r['name'][:34]}: " +
          ", ".join(f"{k} {v}" for k, v in r.items() if k not in ("code", "name", "ability", "kind", "why_not")) +
          f" | why not: {r['why_not']}")

from vgsim.gaps import print_gaps  # noqa: E402  (2026-11-09: the GUESS / APPROX / Not done list, so installs start with a test list)
print_gaps(WORK / "sets" / "pr06_vintage_promos" / "_data" / "hand_encodings.py", WORK.parent / "mods" / "shared" / "native" / "donor_bt10_111")
