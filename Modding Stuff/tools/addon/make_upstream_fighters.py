"""Fan fighters past 57 in the author's engine (user 2026-11-15: the EX fighters, Misaki 57, Reverse Kai 61 and their outfits in
the author's normal package, upstream PR): their engine on origin/main + the fan-fighter hunks the tester add-on engine gets
(make_addon_engine.fan_hunks / fan_files: FAN_LAST 199, navpic.c range, navlimit.c, voicegroups.c), wired in the way
make_addon_engine.patch wires them. Each file keeps its own line endings.

python -E -X utf8 make_upstream_fighters.py ENGINE_DIR VERSION    e.g. authors_repo/wt-fighters/engine 10.6.128: patches ENGINE_DIR,
                                                                  then builds + self tests a scratch copy of it
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_addon_engine as mae  # noqa: E402
from make_upstream_skins import GAME_EXE, SELFTEST  # noqa: E402


def patch_engine(engine: Path, version: str):
    p = engine / "vgdd2_engine.c"
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    t = raw.replace("\r\n", "\n")
    V = "v" + version

    def sub(old, new):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit(f"author engine changed, anchor not found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)
    m = re.search(r'#define ENGINE_VERSION "([^"]+)"', t)
    theirs = m.group(1)
    sub(m.group(0), f'#define ENGINE_VERSION "{version}"')
    sub(" */\n#define WIN32_LEAN_AND_MEAN\n",
        "\n * " + V + " (Tristen, 2026-11-15, the fan project's v10.6.58 / v10.6.148): fan fighters past 57, for the page sets of\n"
        " *  fanpages.py (EX fighters 63-99 / 110-151, Misaki Tokura 57, Reverse Kai 61). Numbers 47-99 and 110-199 (FAN_LAST;\n"
        " *  100-109 are story characters), FAN_MAX 160, fighters past 57 get no slot in the 58-entry menu voice table, a fighter\n"
        " *  this game lacks is drawn as character 1 (a save shared with a bigger game crashed Fighter's Note). navlimit.c: the\n"
        " *  navigator lists hold 256 entries (the game's 58 crash past that); voicegroups.c: sound groups 116-127 are loaded at\n"
        " *  start like the game's always-loaded ones (fanchars.py puts fighters' voices there when 115 / 105 / ... are full);\n"
        " *  navpic.c draws pictures up to FAN_LAST.\n"
        " */\n#define WIN32_LEAN_AND_MEAN\n")
    t = mae.fan_hunks(t, V)
    sub('#include "roomlist.c"', '#include "navlimit.c"      /* ' + V + ' */\n#include "voicegroups.c"\n#include "roomlist.c"')
    sub("static void install_room_list(void);",
        "static void install_nav_limit(void);\nstatic void selftest_nav_limit(void);\n"
        "static void install_voice_groups(void);\nstatic void selftest_voice_groups(void);\nstatic void install_room_list(void);")
    sub("    install_room_list();", "    install_nav_limit();     /* " + V + " */\n    install_voice_groups();\n    install_room_list();")
    sub("    self_test_room_list();", "    selftest_nav_limit();    /* " + V + " */\n    selftest_voice_groups();\n    self_test_room_list();")
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
    mae.fan_files(engine, V)
    return theirs


def main():
    engine, version = Path(sys.argv[1]).resolve(), sys.argv[2]
    theirs = patch_engine(engine, version)
    out = Path(tempfile.mkdtemp(prefix="up_fighters_build_"))
    src = out / "src"
    shutil.copytree(engine, src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    mae.build(src, out)
    log = out / "selftest.log"
    r = subprocess.run([str(SELFTEST), str(out / "dinput8.dll"), str(GAME_EXE), str(log)], capture_output=True, text=True)
    (SELFTEST.parent / "vgdd2_skins.txt").unlink(missing_ok=True)          # the self test's outfit switch saves one there
    text = log.read_text(encoding="utf-8", errors="replace")
    fails = [line for line in text.splitlines() if line.startswith("  FAIL")]
    ours = [line for line in text.splitlines() if "navigator" in line.lower() or "voice group" in line.lower() or "fan" in line.lower()]
    print(f"engine {theirs} -> {version}: built in {out}, {(r.stdout or '').strip().splitlines()[-1] if r.stdout else r.returncode}")
    for line in ours[:12] + fails:
        print(line)


if __name__ == "__main__":
    main()
