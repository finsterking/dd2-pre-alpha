"""PR: vintage EB10 "Divas Duet" (86 cards: 43 B + 43 W prints) into the author's repo, worktree authors_repo/wt-eb10, branch
vintage-eb10 (cut from his origin/main). Same layout as the BT14 / EB06 / EB09 PR: make_upstream_bt14's cards() / packs() /
registry() with EB10's values (cards as the tester add-on converts them), + engine shop row 71. No new engine code: the rows'
only engine number is condition 1064 (diffnames.c, his since our BT15 PR). Name part: only 407 "Duo" (the one EB10's rows use;
our number, so the tester pack's FC02 / BT16 keep 404-406; his installer fills 404-406 with fillers). Nothing is pushed.

python -E -X utf8 make_upstream_eb10.py
"""
import json
import re
from pathlib import Path

import make_upstream_bt14 as m

V = "10.6.153"
TILE = 71                     # after BT15 (70); D-PR-2025 / CUSTOM move to 72 / 73
m.UP = m.WORK / "authors_repo" / "wt-eb10"
m.V = V
m.SOURCE = "fan contribution EB10 (Tristen with Claude, vintage_eb10 0.1.2 / tester pack 1.8.12, 2026-11-18)"
m.SETS = [("EB10", "eb10", "vintage_eb10", "eb10", TILE, 1109, ["EB10/001B", "EB10/002B", "EB10/003B"], "EB05",
           "eb10_logo.png", "eb10_pack.png")]
m.ADDON_TILE = {"EB10": 75}   # our shop-table tile (its texts in mods/shared)
PARTS = {"407": {"en": "Duo", "jp": "Duo"}}


def fix_parts():
    """bt14's cards() / registry() take every part vintage_eb10 declares (405-407): keep the one EB10 uses."""
    for path in sorted((m.UP / "cards" / "eb10").glob("*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        if "name_parts" in spec:
            spec["name_parts"] = PARTS
            m.write_json(path, spec)
    reg = m.UP / "cards" / "eb10" / "_data" / "registry.json"
    data = json.loads(reg.read_text(encoding="utf-8"))
    data["name_parts_new"] = PARTS
    data["engine"] = f"shop row {TILE} only (engine v{V}); condition 1064 = diffnames.c, already in the engine"
    data["prints"] = "every card has a B and a W print (same name: one 4-copy limit)"
    m.write_json(reg, data)


def patch_engine():
    src = m.UP / "engine"
    p = src / "vgdd2_engine.c"
    t = p.read_text(encoding="utf-8")

    def sub(old, new):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit(f"his engine changed, anchor found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)
    sub(re.search(r'#define ENGINE_VERSION "([^"]+)"', t).group(0), f'#define ENGINE_VERSION "{V}"')
    sub(" * Every custom code path runs under __try (GUARDED)",
        f" * v{V} (PR by Tristen: vintage EB10 Divas Duet): shop row {TILE} EB10 (200 VP, tab 10), EXTRA_SHOP_MAX 22 (D-PR-2025 /\n"
        " *  CUSTOM move to 72 / 73). No hook changed.\n"
        " * Every custom code path runs under __try (GUARDED)")
    sub('    {70, "BT15", 200, 9},       /* v10.6.122 vintage fan set (Tristen, PR #7): vintage tab 9 (71 D-PR-2025, 72 CUSTOM) */\n',
        '    {70, "BT15", 200, 9},       /* v10.6.122 vintage fan set (Tristen, PR #7): vintage tab 9 */\n'
        f'    {{{TILE}, "EB10", 200, 10}},      /* v{V} vintage extra booster (Tristen): tab 10 (72 D-PR-2025, 73 CUSTOM) */\n')
    sub("#define EXTRA_SHOP_MAX 21\n", "#define EXTRA_SHOP_MAX 22\n")
    p.write_text(t, encoding="utf-8", newline="\n")
    readme = src / "README.md"
    lines = readme.read_text(encoding="utf-8").split("\n")
    at = next(k for k, line in enumerate(lines) if line.startswith("v10.6.152:"))
    lines[at + 1:at + 1] = ["", f'v{V}: vintage EB10 "Divas Duet" (GitHub PR, fan contribution by Tristen; 86 cards = 43 B + 43 W '
                            f'prints). Shop: g_extra_shop {{{TILE}, "EB10", 200, 10}} (D-PR-2025 72, CUSTOM 73), EXTRA_SHOP_MAX 21 -> 22. '
                            "No new engine code (its rows use condition 1064, `diffnames.c`)."]
    readme.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main():
    if m.git("status", "--porcelain"):
        raise SystemExit("the worktree has uncommitted changes")
    n, ids = m.cards()
    order = m.packs(ids)
    m.registry(ids)
    fix_parts()
    patch_engine()
    print(f"{n} specs on {m.git('branch', '--show-current')}; packs from tile {TILE}: {order}")


if __name__ == "__main__":
    main()
