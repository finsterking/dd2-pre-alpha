"""Fighter outfits (skins.c) for the author's repo (user 2026-11-14: "push them to the git", upstream PR): their engine on
origin/main + our skins.c, the same hunks the tester add-on engine gets (make_addon_engine.skins_hunks / skins_file). Inert
without vgdd2_skins.tsv next to the game exe (what the tester add-on's installer writes from fighter pack 1.1.0).
Their engine has no cpuversion.c, so the pad reading skins.c borrows from it (L1 / R1) comes along inside skins.c.

python -E -X utf8 make_upstream_skins.py VERSION     e.g. 10.6.120: patches engine/ in the clone (branch checked out by hand),
                                                    then builds + self tests a scratch copy of it
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_addon_engine as mae  # noqa: E402

REPO = HERE.parents[1] / "authors_repo" / "VGDD2-Fan-Mod"
GAME_EXE = HERE.parents[2] / "VGDD2.exe"
SELFTEST = HERE.parents[1] / "output" / "engines" / "selftest_upstream_145.exe"   # engine 10.6.145's, kept when old builds were pruned

# cpuversion.c's pad latch (our v10.6.83), as skins.c's own: the game's button bits, latched once a frame
PAD = '''/* L1 / R1: the game's pad object ([0x140bff1f0] + 0x10, vtable 0x14083dd50) latches the buttons once a frame (0x1403cb8d0) into 5
 * entries of 0x2f8 bytes at +0xee0; L1 = 0x10000, R1 = 0x20000 (works for a PS4 pad through Steam, which XInput never sees). */
#define SK_PAD_GLOBAL   0x140bff1f0ull
#define SK_PAD_VTABLE   0x14083dd50ull
#define SK_PAD_LATCHED  0xee0
#define SK_PAD_STRIDE   0x2f8
static int sk_pad_ok;                                           /* the latch code is as expected (install_skins) */

static const uint8_t *sk_pad_object(void)
{
    const uint8_t *app, *pad;
    if (!sk_pad_ok) return NULL;
    app = *(const uint8_t *const *)RVA(SK_PAD_GLOBAL);
    if (!app) return NULL;
    pad = *(const uint8_t *const *)(app + 0x10);
    return pad && *(const uint8_t *const *)pad == RVA(SK_PAD_VTABLE) ? pad : NULL;
}

static uint32_t sk_pad_held(const uint8_t *pad)
{
    uint32_t held = 0;
    int k;
    if (!pad) return 0;
    for (k = 0; k < 5; k++) held |= *(const uint32_t *)(pad + SK_PAD_LATCHED + k * SK_PAD_STRIDE);
    return held;
}

static void sk_pad_check(void)
{
    static const uint8_t latch_ptr[] = {0x48, 0x8B, 0x0D, 0xD9, 0x27, 0x84, 0x00, 0x48, 0x8B, 0x49, 0x10};
    static const uint8_t latch_first[] = {0x48, 0x8D, 0x99, 0x64, 0x10, 0x00, 0x00};
    static const uint8_t latch_held[] = {0x8B, 0x8B, 0x7C, 0xFE, 0xFF, 0xFF};
    static const uint8_t latch_next[] = {0x48, 0x81, 0xC3, 0xF8, 0x02, 0x00, 0x00};
    sk_pad_ok = !memcmp(RVA(0x1403bca10), latch_ptr, sizeof latch_ptr) && !memcmp(RVA(0x1403cb8eb), latch_first, sizeof latch_first) &&
                !memcmp(RVA(0x1403cb93b), latch_held, sizeof latch_held) && !memcmp(RVA(0x1403cbce2), latch_next, sizeof latch_next);
    if (!sk_pad_ok) elog("fighter skins: pad latch not as expected, F7 only (no L1 / R1)");
}
'''


def patch_skins_c(path: Path):
    c = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    for old, new in (
            ("static const uint8_t *cv_pad_object(void);                   /* cpuversion.c: the game's latched pad buttons */\n"
             "static uint32_t cv_pad_held(const uint8_t *pad);\n", PAD),
            ("cv_pad_held(cv_pad_object())", "sk_pad_held(sk_pad_object())"),
            ("    install_skins_nav();\n", "    sk_pad_check();\n    install_skins_nav();\n"),
            (" * #included from vgdd2_engine.c after cpuversion.c (uses hook, RVA, elog, CHECK).\n",
             " * #included from vgdd2_engine.c before replay.c (uses hook, RVA, elog, CHECK). Upstream copy of the fan project's\n"
             " * skins.c: the outfit list is vgdd2_skins.tsv next to the game exe (the tester add-on's installer writes it from its\n"
             " * fighter pack), the choices vgdd2_skins.txt there. Without the list nothing changes.\n")):
        if c.count(old) != 1:
            raise SystemExit(f"skins.c changed: {old[:60]!r} found {c.count(old)}x")
        c = c.replace(old, new)
    path.write_bytes(c.replace("\n", "\r\n").encode("utf-8"))


def patch_engine(engine: Path, version: str):
    p = engine / "vgdd2_engine.c"
    t = p.read_bytes().decode("utf-8").replace("\r\n", "\n")
    v = "v" + version
    old = '#define ENGINE_VERSION "'
    i = t.index(old) + len(old)
    theirs = t[i:t.index('"', i)]
    t = t.replace(f'#define ENGINE_VERSION "{theirs}"', f'#define ENGINE_VERSION "{version}"', 1)
    end = " */\n#define WIN32_LEAN_AND_MEAN\n"
    if t.count(end) != 1:
        raise SystemExit("engine header changed: end of the version list not found")
    t = t.replace(end, "\n * " + v + " (Tristen, 2026-11-14): skins.c, fighter outfits (the fan project's v10.6.151-160). A fighter can have more\n"
                  " *  outfits: path_hash 0x1403b03b0 is hooked and a file of that fighter is read from skins/<outfit>/<path> while the\n"
                  " *  outfit is on (rows: vgdd2_skins.tsv next to the exe; choices: vgdd2_skins.txt). F7 / R1 (next) and L1 (back) switch\n"
                  " *  the highlighted fighter on Fighter's Note > NAVIGATOR CHANGE and the deck's CHANGE ACCESSORIES > Fighter (both\n"
                  " *  menus' update / draw vtable slots wrapped; the draw shows the outfit's own character). The fan layout hooks lay a\n"
                  " *  fighter out as its outfit's character (fan_char_drawn), the fight voice hook plays the outfit's Legion / Soul Charge /\n"
                  " *  2nd and 3rd drive check lines, and an outfit-only character is off the deck Fighter list. No list = no change." + end)
    t = mae.skins_hunks(t, v)
    p.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))
    shutil.copyfile(mae.skins_file(Path(tempfile.mkdtemp(prefix="up_skins_")), v), engine / "skins.c")
    patch_skins_c(engine / "skins.c")
    return theirs


def main():
    version = sys.argv[1]
    engine = REPO / "engine"
    theirs = patch_engine(engine, version)
    out = Path(tempfile.mkdtemp(prefix="up_skins_build_"))
    src = out / "src"
    shutil.copytree(engine, src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    mae.build(src, out)
    log = out / "selftest.log"
    r = subprocess.run([str(SELFTEST), str(out / "dinput8.dll"), str(GAME_EXE), str(log)], capture_output=True, text=True)
    (SELFTEST.parent / "vgdd2_skins.txt").unlink(missing_ok=True)          # the self test's outfit switch saves one there
    text = log.read_text(encoding="utf-8", errors="replace")
    fails = [line for line in text.splitlines() if line.startswith("  FAIL")]
    skins = sum(1 for line in text.splitlines() if line.startswith("  ok   fighter skins") or line.startswith("  ok   fighter voices"))
    print(f"engine {theirs} -> {version}: built in {out}, {(r.stdout or '').strip().splitlines()[0] if r.stdout else r.returncode}, "
          f"{skins} skins / voice checks ok")
    for line in fails:
        print(line)


if __name__ == "__main__":
    main()
