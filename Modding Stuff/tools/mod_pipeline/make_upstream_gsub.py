"""Vintage decks with G units get the Sub Sleeves tab: PR for the author's repo (user 2026-12-14: "now that there is gunits can
they do the second sleeves for their gunits?"). Stacked on PR 26 (branch vintage-g-wave1, gunits.c): worktree
authors_repo/wt-g-subsleeve, branch vintage-g-sub-sleeves off 37019922; open it only after PR 26 is merged (then rebase).

His csleevesub.c / egalt.c get make_addon_engine.gsub_edits (the same hunks the add-on carries until his merge), his
vgdd2_engine.c the version + changelog, his engine README a note. Plan + result: notes/tools_ports/vintage_g_sub_sleeves_20261214.md

python -E -X utf8 make_upstream_gsub.py engine v10.6.379
python -E -X utf8 pr_check.py <worktree> 37019922 pr_gsub_allow.json
python -E -X utf8 pr_engine_check.py <worktree> gsub_pr_engine
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-g-subsleeve"
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_addon_engine as mae  # noqa: E402

LF = "\n"


def log_lines(V):
    return (f" * {V} (PR by Tristen, after gunits.c's G units in vintage: csleevesub.c + egalt.c): a vintage deck WITH G units\n"
            " *  gets the Sub Sleeves tab on CHANGE ACCESSORIES again (off since v10.6.316): its fights draw the G zone's card backs\n"
            " *  from the deck record's sub sleeve +0x148 (0x14033ee26, zones 0x10 / 0x12, no format test). CSS_VINTAGE_TAB 1 = per deck:\n"
            " *  egalt.c's eg_screen_setup calls css_vsub_for, which switches the 10 tab -> list compares and g_acc_vsub for that deck;\n"
            " *  vintage decks without G units keep the game's 7 tabs, Standard is unchanged.\n")


def readme_note(V):
    return (f"{V} (`csleevesub.c` + `egalt.c`, PR by Tristen after `gunits.c`'s G units in vintage): the vintage Sub Sleeves tab (off "
            "since v10.6.316, `CSS_VINTAGE_TAB 0`) is back for vintage decks that have G units, and only for them. A fight fills the "
            "G zone (0x12) from deck record +0x15C in every format (0x140136fb1 -> 0x140137760, 16 slots, empty ones skipped) and "
            "draws those card backs from the sub sleeve +0x148 (card model setup 0x14033ebc0, read 0x14033ee26 for zones 0x10 / 0x12, "
            "no format test), so a vintage G deck's Sub Sleeves pick (a game sleeve or a custom_sleeves picture) shows on its G units. "
            "`CSS_VINTAGE_TAB 1` = per deck: egalt.c's `eg_screen_setup` (once per screen + deck, from CHANGE ACCESSORIES' setup "
            "vf13 0x1401c7c20, before its update / draw read the compares) calls `css_vsub_for`: a vintage deck with a G unit in its "
            "G deck gets the 10 tab -> list compares patched (never equal) and `g_acc_vsub` 1, any other deck the game's bytes back "
            "and 0 (no code write while the state stays). Vintage decks without G units keep the game's 7 tabs; Standard is unchanged; Final Turn Music stays the last tab "
            "(a vintage G deck with it: 9 tabs, tab 8 = the music). Log `csleeve: vintage deck with G units: Sub Sleeves tab on` "
            "(first 20). Self test +7: the game's G zone fill and card back read pinned, the tab count hook with a vintage deck with "
            "/ without G units and a Standard deck (and with Final Turn Music), and a vintage deck's fight card back.")


def engine(V):
    src = UP / "engine"
    mae.gsub_edits(src, V)
    vf = src / "vgdd2_engine.c"
    t = vf.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else LF
    m = re.search(r'#define ENGINE_VERSION "([0-9.]+)"', t)
    t = t.replace(m.group(0), f'#define ENGINE_VERSION "{V[1:]}"', 1)
    # his newest notes (PR 26's branch: 360 / 359; after its merge: his main's), so the same command works on either base
    anchor = max(re.findall(r"^ \* v10\.6\.\d+ \(", t, re.M), key=lambda s: int(s[9:-2]))
    assert t.count(anchor) == 1, "vgdd2_engine.c changelog anchor"
    t = t.replace(anchor, log_lines(V).replace(LF, nl) + anchor, 1)
    vf.write_bytes(t.encode("utf-8"))
    rd = src / "README.md"
    r = rd.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in r else LF
    line = max((s for s in r.split(nl) if re.match(r"v10\.6\.\d+ \(", s)), key=lambda s: int(s[6:s.index(" ")]))
    assert r.count(line) == 1, "README anchor"
    rd.write_bytes(r.replace(line, line + nl + readme_note(V), 1).encode("utf-8"))
    print(f"engine {V}: csleevesub.c, egalt.c, vgdd2_engine.c, README.md")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "engine" or not sys.argv[2].startswith("v10.6."):
        raise SystemExit(__doc__)
    engine(sys.argv[2])
