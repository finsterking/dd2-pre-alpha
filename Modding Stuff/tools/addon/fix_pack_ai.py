"""Add our vgsim/ai_patches rules on top of an AUTHOR's CPU AI file in the tester-pack test game (2026-11-18), until an
upstream PR carries them (user: "Patch 9170 in pack"; Ren 50 = his AI 9170, which lacks raging_order):

  python -E -X utf8 fix_pack_ai.py 9170 raging_order [more patches] [--dry-run]

The installed fight_ai_NNNN.bla is wrapped the way ai_training.compile_wrapper wraps retail files (his chunk runs first, our
patches wrap its decision functions after), vintage only. Refuses a file already wrapped. A reinstall of his package undoes it.
"""
import argparse
import os
import subprocess
import sys

import fix_card as fc

MARK = b"vgfix_pack_ai"


def wrap(his: bytes, ai_no: int, block: str) -> bytes:
    """ai_training.compile_wrapper, but mode "bt": his files are Lua TEXT (retail ones are bytecode)."""
    import lupa.lua53 as lua53
    literal = "".join(f"\\{b:03d}" for b in his)
    source = (f'local RETAIL = "{literal}"\nlocal retail = assert(load(RETAIL, "=fight_ai_{ai_no:04d}", "bt"))\n'
              "retail()\n" + block)
    rt = lua53.LuaRuntime(encoding=None)
    rt.globals()[b"src"] = source.encode()
    return rt.execute(b"local f = assert(load(src, '=fix_pack_ai', 't')); return string.dump(f)")


def original(wrapped: bytes) -> bytes:
    """His file back out of a wrapper: run it with a `load` that keeps its first argument and stops."""
    import lupa.lua53 as lua53
    rt = lua53.LuaRuntime(encoding=None)
    rt.globals()[b"w"] = wrapped
    return rt.execute(b"local got; local f = assert(load(w, 'w', 'b')); local real = load; "
                      b"load = function(s) got = s; error('stop') end; pcall(f); load = real; return got")


def build(ai_no, patches, dry_run):
    sys.path.insert(0, str(fc.SOURCE))
    sys.path.insert(0, str(fc.WORK / "tools" / "mod_pipeline"))
    import fanmod_install
    import modtool
    import ai_training
    fanmod_install.setup(argparse.Namespace(game=fc.GAME, save_dir=fc.SAVE_DIR))
    arc, mod_pack = modtool.open_for_modding()
    path = f"lua/fight_ai/fight_ai_{ai_no:04d}.bla"
    e = arc.by_path(path)
    if e is None:
        sys.exit(f"{path} is not in the game")
    old = arc.read(e)
    if MARK in old:                         # ours: rewrap his original, which the wrapper holds as its RETAIL string
        old = original(old)
        print(f"{path}: already wrapped, rewrapping his original ({len(old)} bytes)")
    src ="\n".join(f"do local __vgfix_patch = function()\n{(ai_training.PATCHES / f'{p}.lua').read_text(encoding='utf-8')}"
                    f"\nend __vgfix_patch() end" for p in patches)
    block = f"\nlocal _ = \"{MARK.decode()}: {', '.join(patches)}\"\nif Fight.GetRuleKind() == eRuleKind_Vintage then\n{src}\nend\n"
    new = wrap(old, ai_no, block)
    assert MARK in new and original(new) == old, "wrapper does not hold his file"
    print(f"{path}: {len(old)} -> {len(new)} bytes, + {', '.join(patches)}")
    if not dry_run:
        modtool.commit(arc, mod_pack, [(e, modtool.stored(arc, e, new))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ai_no", type=int)
    ap.add_argument("patches", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--build", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.build:
        return build(a.ai_no, a.patches, a.dry_run)
    others = fc.busy()
    if others and not a.dry_run:
        sys.exit("Not now, still running:\n  " + "\n  ".join(others))
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", __file__, "--build", str(a.ai_no), *a.patches,
                        *(["--dry-run"] if a.dry_run else [])], env=dict(os.environ, USERPROFILE=fc.PROFILE))
    if r.returncode:
        sys.exit(r.returncode)
    if not a.dry_run:
        fc.status()


if __name__ == "__main__":
    main()
