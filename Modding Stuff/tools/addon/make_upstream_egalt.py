"""Energy Generator / Tokens tabs (egalt.c), custom sleeves (csleeve.c) and the Vintage Rules row (vintrules.c) for the
author's repo (user 2026-11-30: "we never pushed" them, "push the rule toggle we have as well"). The same files the tester
add-on engine takes from OURS, wired at his anchors (his engine has no abilitypool.c / buddyfight.c).

python -E -X utf8 make_upstream_egalt.py egalt VERSION    patch authors_repo/wt-egalt/engine (EG tabs + sleeves)
python -E -X utf8 make_upstream_egalt.py vrules VERSION   patch it (Vintage Rules OLD / NEW)
python -E -X utf8 make_upstream_egalt.py build            build + self test a scratch copy
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_addon_engine as mae  # noqa: E402

WORK = HERE.parents[1]
ENGINE = WORK / "authors_repo" / "wt-egalt" / "engine"
LF = "\n"


def after_line(name, starts, add):
    """add (lines) after the one line of name that starts with starts"""
    f = ENGINE / name
    raw = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else LF
    lines = raw.replace("\r\n", LF).split(LF)
    hits = [k for k, s in enumerate(lines) if s.startswith(starts)]
    if len(hits) != 1:
        raise SystemExit(f"{name}: {starts!r} found {len(hits)}x")
    lines[hits[0] + 1:hits[0] + 1] = add
    f.write_bytes(nl.join(lines).encode("utf-8"))


def version(v, log):
    """ENGINE_VERSION -> v, log lines on top of his newest-first version list"""
    f = ENGINE / "vgdd2_engine.c"
    t = f.read_bytes().decode("utf-8")
    old = '#define ENGINE_VERSION "'
    i = t.index(old) + len(old)
    theirs = t[i:t.index('"', i)]
    t = t.replace(old + theirs + '"', old + v + '"', 1)
    first = next(s for s in t.replace("\r\n", LF).split(LF) if s.startswith(" * v10.6."))
    f.write_bytes(t.replace(first, log.rstrip(LF) + ("\r\n" if "\r\n" in t else LF) + first, 1).encode("utf-8"))
    return theirs


def egalt(v):
    V = "v" + v
    for name in ("egalt.c", "csleeve.c"):
        shutil.copyfile(mae.OURS / name, ENGINE / name)
    # egalt.c borrows the ride-deck token position from our buddyfight.c, which his engine does not have
    after_line("egalt.c", "#define EG_OLD_SIZE", ["#ifndef BF_RIDE_DECK", "#define BF_RIDE_DECK    16   /* token entry position: the ride deck */", "#endif"])
    mae.egalt_skins(ENGINE, V)
    after_line("vgdd2_engine.c", "static void self_test_faceview(void);", [
        f"static void install_egalt(void);     /* {V} egalt.c */", "static void self_test_egalt(void);",
        f"static void install_csleeve(void);   /* {V} csleeve.c */", "static void self_test_csleeve(void);"])
    after_line("vgdd2_engine.c", '#include "faceview.c"', [
        f'#include "egalt.c"        /* {V}: Energy Generator / Tokens tabs on CHANGE ACCESSORIES (after sealed.c, skins.c) */',
        f'#include "csleeve.c"      /* {V}: custom sleeve pictures (after egalt.c) */'])
    after_line("vgdd2_engine.c", "    install_faceview();", [
        f"    install_egalt();          /* {V}: egalt.c, after sealed.c's token readers and skins.c */",
        f"    install_csleeve();        /* {V}: csleeve.c, after egalt.c */"])
    after_line("vgdd2_engine.c", "    self_test_faceview();", ["    self_test_egalt();", "    self_test_csleeve();"])
    return version(v, f""" * {V} (Tristen, 2026-11-30, the fan project's 2026-11-25 egalt.c / csleeve.c): CHANGE ACCESSORIES gets an Energy
 *  Generator tab (Standard decks without a ride-deck crest) and a Tokens tab (decks whose cards name a token): pick the art,
 *  kept per deck in vgdd2_accessory_art.txt next to the game (not in the save), shown in offline fights (id swap at token
 *  creation). The category lists move from +0x4390 to +0x8FD0 (10 lists; skins.c reads g_acc_list_base). Custom sleeves:
 *  PNGs in <game>\\custom_sleeves\\ are extra Main Sleeves entries, seen only on my side (the deck record keeps the real
 *  sleeve, so the save and online opponents see a normal one).
""")


def vrules(v):
    V = "v" + v
    shutil.copyfile(mae.OURS / "vintrules.c", ENGINE / "vintrules.c")
    # our optrows.c = his + the Vintage Rules row (item 26, byte +0x16); only his reworded header lines differ
    ours = (mae.OURS / "optrows.c").read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in (ENGINE / "optrows.c").read_bytes().decode("utf-8") else LF
    c = ours.replace("\r\n", LF)
    for old, new in ((' * User 2026-11-10: "add a new setting so users can change between DD1 and DD2 Foiling ... a similar setting for Fight Music",\n'
                      ' * then "settings for ost such as Deck Editor OST, Lobby OST" (v10.6.83: in both games the lobby, room and online screens\n',
                      ' * 2026-11-10: settings to switch between DD1 and DD2 Foiling and Fight Music, then music settings for other screens\n'
                      ' * such as the deck editor and the lobby (v10.6.83: in both games the lobby, room and online screens\n'),
                     ("(ours v10.6.144, vintrules.c", f"({V}, vintrules.c"), ("/* ours v10.6.144: Vintage Rules", f"/* {V}: Vintage Rules")):
        if c.count(old) != 1:
            raise SystemExit(f"our optrows.c changed: {old[:50]!r}")
        c = c.replace(old, new)
    (ENGINE / "optrows.c").write_bytes(c.replace(LF, nl).encode("utf-8"))
    mae.egalt_edit(ENGINE, "replay.c", [
        ("    if (param) memcpy(h->options, param + 0x528, sizeof h->options);\n",
         "    if (param) memcpy(h->options, param + 0x528, sizeof h->options);\n"
         f"    h->options[sizeof h->options - 1] = vr_replay_mark();   /* {V} vintrules.c: NEW Vintage rules */\n"),
        ("    if (saved) opt[9] = opt9;\n    __try {\n",
         "    if (saved) opt[9] = opt9;\n    __try {\n"
         f"        if (r) vr_fight_setup_end(g, playing);   /* {V} vintrules.c: OLD / NEW Vintage rules for this fight */\n")])
    after_line("exfmt.c", '    GUARDED("extreme: room key", ex_write_key());',
               [f'    GUARDED("vintage rules: room key", vr_write_key());   /* {V} vintrules.c */'])
    after_line("vgdd2_engine.c", "static void self_test_faceview(void);", [
        f"static void install_vintage_rules(void);                 /* {V}, vintrules.c: Options > FIGHT Vintage Rules */",
        "static void self_test_vintage_rules(void);",
        f"static void vr_fight_setup_end(uint8_t *g, int playing); /* {V} vintrules.c (replay.c fight_setup detour) */",
        f"static uint8_t vr_replay_mark(void);                     /* {V} vintrules.c (replay.c recording header) */",
        f"static void vr_write_key(void);                          /* {V} vintrules.c (exfmt.c host lobby key) */"])
    after_line("vgdd2_engine.c", '#include "exfmt.c"',
               [f'#include "vintrules.c"   /* {V}: Options > FIGHT Vintage Rules OLD / NEW (guard grade, trigger clan, janken) */'])
    after_line("vgdd2_engine.c", "    install_extreme();",
               [f"    install_vintage_rules();  /* {V}: Vintage Rules OLD / NEW (vintrules.c), needs optrows.c's row */"])
    after_line("vgdd2_engine.c", "    self_test_faceview();", ["    self_test_vintage_rules();"])
    return version(v, f""" * {V} (Tristen, 2026-11-30, the fan project's v10.6.144 vintrules.c): Options > FIGHT "Vintage Rules" OLD / NEW
 *  (optrows.c item 26, byte +0x16). OLD (default) = the game as it is; NEW = a Vintage fight takes the Standard branch at
 *  the guard grade limit (0x14012B41A), the trigger clan check (0x140132681) and janken (0x14014851D: the winner chooses).
 *  Room Fights use the host's lobby key dd2fan_vrules (exfmt.c's writer), replays the mark in options[0x3F].
""")


def build():
    out = WORK / "output" / "upstream_egalt_engine"
    if out.exists():
        shutil.rmtree(out)
    src = out / "src"
    shutil.copytree(ENGINE, src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    mae.build(src, out)
    log = out / "selftest.log"
    subprocess.run([str(WORK / "output" / "addon" / "engine" / "selftest.exe"), str(out / "dinput8.dll"),
                    str(WORK.parent / "VGDD2.exe"), str(log)], capture_output=True)
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    fails = [s for s in text.splitlines() if "FAIL" in s]
    ours = [s for s in text.splitlines() if any(k in s.lower() for k in ("egalt", "sleeve", "vintage rules", "accessor"))]
    print(f"built {out / 'dinput8.dll'}; {len(ours)} egalt / sleeve / vintage-rules lines, {len(fails)} FAIL")
    for s in fails[:20]:
        print("  ", s)
    if not ours:
        raise SystemExit("self test log has no egalt / sleeve lines")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build()
    else:
        print(f"engine {({'egalt': egalt, 'vrules': vrules}[cmd])(sys.argv[2])} -> {sys.argv[2]}")
