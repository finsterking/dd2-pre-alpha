"""Merge donor package DZ-BT10.1.13 into this project (see notes/donors/donor_1_13_adopted_20261031.md). Only this project's source
is written; the package is read only and its install.exe is never run.

- engine: opplook.c copied, its hooks added to our vgdd2_engine.c (our shop rows, name parts, fight tables and gunits stay)
- donor_modtool: name part filler (modtool.py), English bullet wrap fix (abilities.py)
- sets/bt11/_data/donor_1_13_rows.json: the author's rows for every BT11 / TD10 / TD11 card where they differ from ours;
  apply_hand.py writes them over our encodings (they started from our 0.1.8 and fixed 44 cards in testing)

python -E adopt_donor_1_13.py
"""
import glob
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT10.1.13\VGDD2-Fan-Mod-DZ-BT10.1.13")
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
TOOLS = HERE.parent / "donor_modtool"
SETS = HERE.parents[1] / "sets" / "bt11"
BACKUP = GAME / "Modding Stuff" / "output" / "backups" / "before_donor_1_13_20261031"


def replace(path: Path, old: str, new: str) -> None:
    raw = path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    if new in text:
        return
    if text.count(old) != 1:
        raise SystemExit(f"{path.name}: {old[:60]!r} found {text.count(old)} times")
    text = text.replace(old, new)
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def engine() -> None:
    shutil.copyfile(PACKAGE / "source" / "engine" / "opplook.c", ENGINE / "opplook.c")
    c = ENGINE / "vgdd2_engine.c"
    replace(c, ' *  out and ends at once; the game then opens first-time settings or the title as usual (introskip.c, 24-byte patch).\n',
            ' *  out and ends at once; the game then opens first-time settings or the title as usual (introskip.c, 24-byte patch).\n'
            ' *  v10.6.28 (donor numbering) "your opponent looks at the top of his or her deck": a look (action 9) at target 0x19000E\n'
            ' *  (top of the opponent\'s deck, used by no real card) is done by the opponent (opplook.c, from eff_hook; BT11/060, BT11/068).\n')
    replace(c, "static EffFn eff_orig;\n", "static EffFn eff_orig;\nstatic uint16_t opp_look_player(const uint8_t *eff, uint16_t a);   /* donor v10.6.28, opplook.c */\n")
    replace(c, "    if (action == 443 || action == 444) {      /* remove Bomb markers (markers.c) */\n",
            "    if (action == 9) {                                  /* donor v10.6.28: the opponent looks at their own deck top */\n"
            "        GUARDED(\"opponent look\", a = opp_look_player(eff, a));\n"
            "    }\n"
            "    if (action == 443 || action == 444) {      /* remove Bomb markers (markers.c) */\n")
    replace(c, '#include "gunits.c"', '#include "opplook.c"      /* donor v10.6.28: "your opponent looks at the top of his or her deck" (BT11/060, 068) */\n#include "gunits.c"')
    replace(c, "    self_test_gunits();\n", "    self_test_gunits();\n    self_test_opp_look();\n")


def tools() -> None:
    replace(TOOLS / "modtool.py", "GAME_NAME_PARTS = 184\n",
            "GAME_NAME_PARTS = 184\n"
            "# The game copies the parts into an array once (0x140049490) sized by the NUMBER OF NON-EMPTY strings\n"
            "# (MTBL counter 0x1403c68e0), then indexes it by id (query_filter_pair 0x1400b90bf: id >= count -> NULL name ->\n"
            "# wcs_copy_n 0x1403a3d85 crashes). So an empty slot shifts every later id out of range.\n"
            "# Empty slots past the game's own are therefore filled with this never-matching text.\n"
            "NAME_PART_FILLER = '~unused name part {}~'\n")
    a = TOOLS / "abilities.py"
    line = next(s for s in (PACKAGE / "source" / "abilities.py").read_text(encoding="utf-8").splitlines() if s.startswith("_CJK = "))
    text = a.read_bytes().decode("utf-8")
    ours = next(s for s in text.splitlines() if s.startswith("_CJK = "))
    a.write_bytes(text.replace(ours, line).encode("utf-8"))


def rows() -> None:
    drop = lambda a: {k: v for k, v in a.items() if not k.startswith(("text", "_"))}  # noqa: E731
    theirs = {}
    for p in glob.glob(str(PACKAGE / "data" / "cards" / "**" / "*.json"), recursive=True):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code"):
            theirs[d["code"]] = d
    out = {}
    for p in sorted((SETS / "cards").glob("*/*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        t = theirs.get(d["code"])
        if not t:
            continue
        for i, (a, b) in enumerate(zip(d["abilities"], t["abilities"])):
            if not a.get("_hidden") and drop(a) != drop(b):
                out.setdefault(d["code"], {})[str(i)] = drop(b)
    (SETS / "_data" / "donor_1_13_rows.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(out), "cards take the author's rows")


def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    for f in (ENGINE / "vgdd2_engine.c", TOOLS / "modtool.py", TOOLS / "abilities.py"):
        shutil.copyfile(f, BACKUP / f.name)
    engine()
    tools()
    rows()


if __name__ == "__main__":
    main()
