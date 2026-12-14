"""Install the trained CPU AI changes (notes/ai/ai_training_20261107.md) as AI file overrides in mods/shared.

The changes are the Lua patches in tools/vgsim/ai_patches; which file gets which is tools/vgsim/ai_patches/plan.json.
Every override runs the retail fight_ai_NNNN bytecode first (the same shape as ai_debug.py's wrapper for 0099), then
one block with a standard and a vintage version:

    if Fight.GetRuleKind() == eRuleKind_Vintage then <vintage patches> else <standard patches> end

AI 0099 (ours, shared by standard 248/249/294/295 and vintage 170/173/290/291/293) gets the same block through
ai_debug.py, which appends patch_block(99) to its wrapper. AI 5032 (Updated_Fighters) is left to that mod.

    python -E -X utf8 ai_training.py build [--dry]    write the overrides (and list them in ai_training_files.json)
    python -E -X utf8 ai_training.py verify           vgsim: each built file must play exactly like `lua@<patches>`
    python -E -X utf8 ai_training.py remove           delete the overrides this tool wrote (back to the retail AI)
then (0099) ai_debug.py on|off <lupa folder>, and quick_install.py --changed shared with the game closed.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
GAME = HERE.parents[2]
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]

PATCHES = TOOLS / "vgsim" / "ai_patches"
PLAN = PATCHES / "plan.json"
OUT_DIR = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "lua" / "fight_ai"
WRITTEN = HERE / "ai_training_files.json"
OWN = (99, 5032)                    # not retail: 0099 through ai_debug.py, 5032 belongs to Updated_Fighters


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def ai_numbers():
    """{regulation name: sorted AI numbers its CPU recipes use}."""
    from vgsim import carddb as cdb
    db = cdb.load_db()
    out = {}
    for reg, name in ((cdb.STANDARD, "standard"), (cdb.VINTAGE, "vintage")):
        out[name] = sorted({cdb.load_deck(r, reg, db).ai_file for r in db["recipes"][reg]} - {0})
    return out


def patch_list(p, reg, ai_no):
    part = p.get(reg, {})
    return list(part.get("all", [])) + list(part.get("files", {}).get(str(ai_no), []))


def rules_source(p, reg, ai_no):
    rules = p.get(reg, {}).get("rules", {}).get(str(ai_no))
    if not rules:
        return ""
    from vgsim.train_rules import rules_lua
    return rules_lua([tuple(r) for r in rules])


def picks_source(p, reg, ai_no):
    picks = p.get(reg, {}).get("picks", {}).get(str(ai_no))
    if not picks:
        return ""
    from vgsim.train_rules import ids_of
    by = {}
    for code, idx, how in picks:
        for cid in ids_of(code):
            by.setdefault(cid, {})[idx] = how
    body = ", ".join("[%d] = {%s}" % (cid, ", ".join('[%d] = "%s"' % (i, h) for i, h in sorted(ix.items())))
                     for cid, ix in sorted(by.items()))
    return "VGFIX_PICK = {%s}\n" % body


def version_source(p, reg, ai_no):
    parts = []
    rules = rules_source(p, reg, ai_no)
    if rules:
        parts.append(rules + (PATCHES / "ability_rules.lua").read_text(encoding="utf-8"))
    picks = picks_source(p, reg, ai_no)
    if picks:
        parts.append(picks + (PATCHES / "pick_rules.lua").read_text(encoding="utf-8"))
    for name in patch_list(p, reg, ai_no):
        parts.append((PATCHES / f"{name}.lua").read_text(encoding="utf-8"))
    return "\n".join(f"do local __vgfix_patch = function()\n{s}\nend __vgfix_patch() end" for s in parts)


def patch_block(ai_no, p=None):
    """The Lua appended after the retail chunk of fight_ai_NNNN: the vintage version or the standard one."""
    p = p or plan()
    v, s = version_source(p, "vintage", ai_no), version_source(p, "standard", ai_no)
    if not (v or s):
        return ""
    return ("\n-- CPU AI training (Modding Stuff/notes/ai/ai_training_20261107.md, tools/vgsim/ai_patches)\n"
            "if Fight.GetRuleKind() == eRuleKind_Vintage then\n" + v + "\nelse\n" + s + "\nend\n")


def compile_wrapper(retail: bytes, ai_no: int, block: str) -> bytes:
    import lupa.lua53 as lua53
    literal = "".join(f"\\{b:03d}" for b in retail)          # a decimal escape takes up to 3 digits: always write 3
    source = (f'local RETAIL = "{literal}"\n'
              f'local retail = assert(load(RETAIL, "=fight_ai_{ai_no:04d}", "b"))\n'
              "retail()\n" + block)
    rt = lua53.LuaRuntime(encoding=None)
    rt.globals()[b"src"] = source.encode()
    return rt.execute(b"local f = assert(load(src, '=ai_training', 't')); return string.dump(f)")


def export_vintage(p=None):
    """ai_patches/_exp/final_vintage_NNNN.lua = the vintage version of each AI file, for `lua@_exp/final_vintage_NNNN`
    runs in vgsim before an install."""
    p = p or plan()
    out = PATCHES / "_exp"
    out.mkdir(parents=True, exist_ok=True)
    for n in ai_numbers()["vintage"]:
        src = version_source(p, "vintage", n)
        if src:
            (out / f"final_vintage_{n:04d}.lua").write_text(src, encoding="utf-8")
    return out


def archive():
    import modtool
    modtool.set_home(tempfile.mkdtemp(prefix="ai_training_"), str(GAME))
    return modtool.Archive(modtool.APP_DIR)


def build(dry=False):
    p = plan()
    nums = ai_numbers()
    arc = archive()
    wanted = sorted(set(nums["standard"]) | set(nums["vintage"]))
    written = []
    for n in wanted:
        if n in OWN:
            continue
        block = patch_block(n, p)
        if not block:
            continue
        logical = f"lua/fight_ai/fight_ai_{n:04d}.bla"
        try:
            retail = arc.read(arc.by_path(logical))
        except Exception:                                    # noqa: BLE001
            print(f"  {logical}: not in the archive, skipped")
            continue
        data = compile_wrapper(retail, n, block)
        out = OUT_DIR / f"fight_ai_{n:04d}.bla"
        if out.exists() and out.name not in json.loads(WRITTEN.read_text(encoding="utf-8")
                                                        if WRITTEN.exists() else "[]"):
            raise SystemExit(f"{out} exists and was not written by this tool: not overwritten")
        if not dry:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
        written.append(out.name)
    if not dry:
        WRITTEN.write_text(json.dumps(sorted(written), indent=1), encoding="utf-8")
    print(f"{'would write' if dry else 'wrote'} {len(written)} overrides in {OUT_DIR}")
    return written


def remove():
    names = json.loads(WRITTEN.read_text(encoding="utf-8")) if WRITTEN.exists() else []
    for name in names:
        (OUT_DIR / name).unlink(missing_ok=True)
    WRITTEN.unlink(missing_ok=True)
    print(f"removed {len(names)} overrides")


def verify(fights=6):
    """Each vintage deck: the built override must play exactly like `lua@<its patches>` (same seeds, same moves)."""
    from vgsim import lua_ai, train
    from vgsim.engine import Game
    from vgsim.players import GreedyPlayer
    p = plan()
    bad = 0
    for deck in train.cpu_recipes():
        dk = train.deck(deck)
        n = dk.ai_file
        out = OUT_DIR / f"fight_ai_{n:04d}.bla"
        if n in OWN or not out.exists() or n >= 6000:      # 6NNN = a deck's own file (own_ai.py; vgsim.check_own_ai)
            continue
        patch = version_source(p, "vintage", n)
        files = list(lua_ai.ai_files(n))
        built = [(path, out.read_bytes() if path.endswith(f"fight_ai_{n:04d}.bla") else data, src)
                 for path, data, src in files]
        # the reference = the retail file + the plan: ai_files reads the INSTALLED override, which already holds the old
        # rules, and ability_rules keeps the first VGFIX_RULES table, so a new rule looked like a bad build (0310, 2026-11-15)
        name = f"lua/fight_ai/fight_ai_{n:04d}.bla"
        cached = lua_ai.CACHE_DIR / "archive" / name
        retail = cached.read_bytes() if cached.exists() else lua_ai._archive().read(lua_ai._archive().by_path(name))
        ref = [(path, retail if path == name else data, src) for path, data, src in files]

        def play(use_built, k):
            lua_ai._FILES[n] = built if use_built else ref
            s = 7 * 100003 + k
            pl = lua_ai.LuaAIPlayer(n, s, patch=None if use_built else patch)
            g = Game(train.db(), dk, dk, seed=s, first=k % 2, log=False)
            ag = [pl, GreedyPlayer(s)]
            moves = []
            while not g.over:
                m = ag[g.decider].choose(g, g.legal_moves())
                moves.append(repr(m))
                g.apply(m)
            return g.winner, moves, dict(pl.stats["errors"]), pl.load_errors
        try:
            for k in range(fights):
                a, b = play(False, k), play(True, k)
                if a[:2] != b[:2] or b[3]:
                    bad += 1
                    print(f"  {deck} AI {n:04d} fight {k}: differs (errors {b[2]}, load {b[3]})")
                    break
            else:
                print(f"  {deck} AI {n:04d}: {fights} fights identical")
        finally:
            lua_ai._FILES[n] = files
    print("verify:", "OK" if not bad else f"{bad} decks differ")
    return bad == 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build(dry="--dry" in sys.argv)
    elif cmd == "verify":
        sys.exit(0 if verify() else 1)
    elif cmd == "remove":
        remove()
    elif cmd == "export":
        print(export_vintage())
    else:
        raise SystemExit(__doc__)
