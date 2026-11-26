"""Donor DZ-BT12.0.1 engine merge (2026-11-14): their v10.6.116-119 into ours = v10.6.164 (ours 10.6.163 + theirs).

  v10.6.116  dzbt12_e2.c: Alcasal's "put it into soul instead" yes/no window (action 650's question)
  v10.6.117-118  dzbt12_e1.c: Venesgalza's event 700 from a new put-gauge-finish detour; markers.c loses the 445 piggyback line
  v10.6.119  grantchoice.c (new): the choice of an attach-granted ability (StrongLeft on the vanguard)

Upstream 147b240 (DZ-BT12.0.0, adopted as our 10.6.161) -> c26d16f (DZ-BT12.0.1 rebuilt again). Our dzbt12_e1.c / e2.c are
theirs of 147b240 unchanged, so they are replaced; the other two files get their few lines (each anchor asserted).
A backup of our source goes to output/backups/before_engine_10_6_164 first.

python -E -X utf8 adopt_donor_bt12_0_1.py
"""
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
OURS = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
REPO = HERE.parents[1] / "authors_repo" / "VGDD2-Fan-Mod"
BASE, THEIRS = "147b240", "c26d16f"
BACKUP = HERE.parents[1] / "output" / "backups" / "before_engine_10_6_164"


def show(rev, name):
    return subprocess.run(["git", "show", f"{rev}:engine/{name}"], cwd=REPO, capture_output=True, check=True).stdout


def lf(b):
    return b.replace(b"\r\n", b"\n")


def edit(name, subs):
    raw = (OURS / name).read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    t = lf(raw).decode("utf-8")
    for old, new in subs:
        if t.count(old) != 1:
            raise SystemExit(f"{name}: anchor found {t.count(old)}x: {old[:90]!r}")
        t = t.replace(old, new)
    (OURS / name).write_bytes(t.replace("\n", nl).encode("utf-8"))


def main():
    if not BACKUP.exists():
        shutil.copytree(OURS, BACKUP)
    for name in ("dzbt12_e1.c", "dzbt12_e2.c"):
        if lf((OURS / name).read_bytes()) != lf(show(BASE, name)):
            raise SystemExit(f"{name}: ours differs from their 12.0.0: merge by hand")
    for name in ("dzbt12_e1.c", "dzbt12_e2.c", "grantchoice.c"):
        (OURS / name).write_bytes(show(THEIRS, name))
    edit("markers.c", [("    GUARDED(\"DZ-BT12 E1 events\", dzbt12_e1_event(player, ev, card, list));   /* DZ-BT12 E1: 700 after 445 "
                        "(Arma gauge put by action 640, dzbt12_e1.c) */\n", "")])
    edit("vgdd2_engine.c", [
        ('#define ENGINE_VERSION "10.6.163"\n',
         '#define ENGINE_VERSION "10.6.164"\n'
         '/* Ours v10.6.164: donor DZ-BT12.0.1 merged (their v10.6.116 Alcasal soul question, v10.6.117-118 Venesgalza event 700 from\n'
         ' *                a put-gauge-finish detour in dzbt12_e1.c, v10.6.119 grantchoice.c StrongLeft attached choice). */\n'),
        ("static void dzbt12_e1_event(uint16_t player, uint16_t ev, uint8_t *card, void *list);   /* DZ-BT12 E1: event 700 after 445 */\n", ""),
        ("static void self_test_dzbt12_e5(void);   /* DZ-BT12 E5 */\n",
         "static void self_test_dzbt12_e5(void);   /* DZ-BT12 E5 */\n"
         "static void install_grantchoice(void);    /* v10.6.164 = their v10.6.119 grantchoice.c: attach-granted choices (StrongLeft) */\n"
         "static void self_test_grantchoice(void);\n"),
        ("    install_dzbt12_e5();",
         "    install_grantchoice();    /* v10.6.164 (their v10.6.119): choice row lookup fallback + vf37 log (grantchoice.c) */\n"
         "    install_dzbt12_e5();"),
        ('#include "dzbt12_e5.c"',
         '#include "grantchoice.c"   /* v10.6.164 (their v10.6.119): attach-granted "perform one of the following" (StrongLeft) */\n'
         '#include "dzbt12_e5.c"'),
        ("    self_test_dzbt12_e5();",
         "    self_test_grantchoice(); /* v10.6.164 */\n    self_test_dzbt12_e5();"),
    ])
    print("engine source = 10.6.164 (donor DZ-BT12.0.1); backup", BACKUP)


if __name__ == "__main__":
    main()
