"""Digest of the engine log after a fight in the game (2026-11-09: Thing Saver's missing soul Legion was only visible in
mods/fighters/native/vgdd2_engine.log). For every "cost paid: card N step S" (an ability of ours whose cost was paid) the
card and the engine lines that followed it, until the next cost; the repeated mate/drive noise dropped. The game logs
nothing of its own effects, so "no lines after" means "nothing of OUR hooks ran", not "nothing happened".

    python -E -X utf8 -m vgsim gamelog [LOG]        default LOG = mods/fighters/native/vgdd2_engine.log
"""
import re
from pathlib import Path

from . import carddb as cdb

COST = re.compile(r"cost paid: card (\d+) step (\d+), (\d+) part\(s\), (\d+) card\(s\)")
NOISE = re.compile(r"fired again for the mate|drive step|^intercept:|^deck filter|^deck library")
END = re.compile(r"^replay: recording closed|^fight setup|^deck library: saved")


def main(args):
    path = Path(args.log) if args.log else cdb.AUTHOR_GAME / "vgdd2_engine.log"
    db = cdb.load_db()
    cards = db["cards"]
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    groups, cur = [], None
    for ln in lines:
        m = COST.search(ln)
        if m or END.search(ln):
            if cur:
                groups.append(cur)
            cur = {"cid": int(m.group(1)), "step": m.group(2), "cards": m.group(4), "after": []} if m else None
            continue
        if cur and not NOISE.search(ln):
            cur["after"].append(ln.strip())
    if cur:
        groups.append(cur)
    print(f"{path}: {len(groups)} paid costs of card abilities")
    for g in groups:
        c = cards.get(g["cid"])
        who = f"{c.code} {c.name}" if c else f"card {g['cid']}"
        print(f"- {who} step {g['step']} ({g['cards']} cost cards) -> {len(g['after'])} engine lines after")
        for ln in g["after"][:12]:
            print(f"    {ln}")
        if len(g["after"]) > 12:
            print(f"    ... {len(g['after']) - 12} more")
    return 0
