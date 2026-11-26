"""Condition kinds vgsim does not know (gfix-checker-2 2026-11-21): a step / entry condition whose kind is not in
interp.CONDITIONS is a row vgsim cannot judge, so its fights prove nothing (found: 733 on G-FC02/012#1, 802 on
G-BT08/037#1 + 082#0 as entry conditions). Next to it: G-FC01/027 Uriel used 227 (= PutSoul results) for "put into
the damage zone this way" (1084): no static check can see a wrong-but-known kind; that one came from the fight counter
"step 2 skipped 70/70".

    cd "Modding Stuff/tools" && python -E -X utf8 -m vgsim.cond_kinds [code prefix ...]   (default G- and PR/; VGSIM_EXTRA_MODS)
"""
from __future__ import annotations

import sys

from . import interp as ip


def unknown_kinds(card, known=None):
    """[(ability, step, where, kind)] for condition kinds not in interp.CONDITIONS"""
    known = ip.CONDITIONS if known is None else known
    out = []
    for a in card.abilities:
        for k, st in enumerate(a.st):
            for cd in st.get("conditions", []):
                kd = cd.get("kind", 0) & 0xFFFF
                if kd and kd not in known:
                    out.append((a.index, k, "condition", kd))
            for e in st.get("selects", []) + st.get("effects", []):
                kd = e.get("cond_kind", 0) & 0xFFFF
                if kd and kd not in known:
                    out.append((a.index, k, "entry condition", kd))
    return out


def main(prefixes):
    from . import carddb as cdb
    n = 0
    for _cid, card in sorted(cdb.load_db()["cards"].items()):
        if not card.code.startswith(tuple(prefixes)):
            continue
        for i, k, where, kd in unknown_kinds(card):
            n += 1
            print(f"{card.code}#{i} step {k}: {where} kind {kd} unknown to vgsim (interp.CONDITIONS)")
    print(f"{n} finding(s)")
    return n


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:] or ["G-", "PR/"]) else 0)
