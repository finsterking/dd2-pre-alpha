"""Donor package DZ-BT11.0.5 (their engine 10.6.37) into this project. The package is read only, install.exe is never run.
Their rows and numbers win (memory donor-1-13-adopted, donor-dzbt11-adopted).

  tools   donor_modtool as shipped; ours keeps the {GB} text form in abilities.py and the skip of text-only rows in modtool.py
          (added to modtool.py by hand after this script ran: re-add it if this step is run again)
  engine  dzbt11_e1.c, worldbadge.c, prprint.c as shipped; the hunks of vgdd2_engine.c for v10.6.34-37
  specs   DZ-BT11 rows as shipped
  parts   their name parts 255, 256 are not our BT12's: ours move to 263, 264
  build   sets/dzbt11/_data/build_mods.py reads this package

python -E -X utf8 adopt_donor_11_0_5.py tools engine specs parts build
"""
import glob
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT11.0.5\VGDD2-Fan-Mod-DZ-BT11.0.5")
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
TOOLS = HERE.parent / "donor_modtool"
BT12_PARTS = {255: 263, 256: 264}
HEADER = re.compile(r"^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$")
WANTED = re.compile(r"dl_site|dl_gate|DLG_|DL_ATK_DECL|fire_src|fire_list|install_printing_abilities|v10\.6\.3[4-7]")
OURS = re.compile(r"declare|EB0[78]|name_parts_en|fight_tables|DD2_DISABLE_FIGHTERS")


def load(path):
    raw = path.read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), "\r\n" in raw


def save(path, text, crlf):
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def tools():
    for name in ("modtool.py", "savedata.py", "decklib.py", "fanchars.py", "abilities.py"):
        shutil.copyfile(PACKAGE / "source" / name, TOOLS / name)
    text, crlf = load(TOOLS / "abilities.py")
    a = "'EB': (32, 0xE07D), 'EC': (33, 0xE07D)}"
    if text.count(a) != 1:
        raise SystemExit("abilities COUNTED")
    save(TOOLS / "abilities.py", text.replace(a, "'EB': (32, 0xE07D), 'EC': (33, 0xE07D),\n"
                                              "           'GB': (16, 0xE07C)}  # Generation Break N (ours, DZ-BT12; game form of DZ-BT06/005)"), crlf)
    print("tools as shipped")


def engine():
    for name in ("dzbt11_e1.c", "worldbadge.c", "prprint.c"):
        shutil.copyfile(PACKAGE / "source" / "engine" / name, ENGINE / name)
    ours_path = ENGINE / "vgdd2_engine.c"
    ours, crlf = load(ours_path)
    theirs, _ = load(PACKAGE / "source" / "engine" / "vgdd2_engine.c")
    tmp_a, tmp_b = WORK / "output" / "_a.c", WORK / "output" / "_b.c"
    tmp_a.write_text(ours, encoding="utf-8", newline="\n")
    tmp_b.write_text(theirs, encoding="utf-8", newline="\n")
    diff = subprocess.run(["diff", str(tmp_a), str(tmp_b)], capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
    tmp_a.unlink()
    tmp_b.unlink()
    lines = ours.split("\n")
    their_lines = theirs.split("\n")
    hunks, k = [], 0
    while k < len(diff):
        m = HEADER.match(diff[k])
        k += 1
        if not m:
            continue
        a1, a2, op, b1, b2 = int(m[1]), int(m[2] or m[1]), m[3], int(m[4]), int(m[5] or m[4])
        new = their_lines[b1 - 1:b2] if op != "d" else []
        old = lines[a1 - 1:a2] if op != "a" else []
        if WANTED.search("\n".join(new)) and not OURS.search("\n".join(old)):
            hunks.append((a1, a2, op, new, old))
    # bottom up, so the line numbers stay right
    for a1, a2, op, new, old in reversed(hunks):
        if op == "a":
            lines[a1:a1] = new
        else:
            lines[a1 - 1:a2] = new
    text = "\n".join(lines)
    a = '#include "declare.c"'
    if text.count(a) != 1 or 'prprint.c"' in text.split(a)[0]:
        raise SystemExit("include line")
    text = text.replace(a, '#include "prprint.c"      /* donor v10.6.35: printings (2025 promos) reuse the hard-coded abilities of their source card */\n' + a)
    a = '#define ENGINE_VERSION "10.6.41"'
    if text.count(a) != 1:
        raise SystemExit("version line")
    text = text.replace(a, '#define ENGINE_VERSION "10.6.42"')
    save(ours_path, text, crlf)
    print(len(hunks), "engine hunks")
    for a1, a2, op, new, old in hunks:
        print(f"  {a1}{op} +{len(new)} -{len(old)}  {new[0][:90] if new else ''}")


def rows(spec):
    return [{k: v for k, v in a.items() if not k.startswith("_") and k not in ("text", "text_jp")} for a in spec.get("abilities", [])]


def specs():
    theirs = {}
    for f in (PACKAGE / "data" / "cards").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        if "code" in d:
            theirs[d["code"]] = d
    changed = []
    for f in glob.glob(str(WORK / "sets" / "dzbt11" / "cards" / "*.json")):
        p = Path(f)
        mine = json.loads(p.read_text(encoding="utf-8"))
        new = theirs.get(mine.get("code"))
        if not new or (rows(mine) == rows(new) and mine.get("choices") == new.get("choices")):
            continue
        mine["abilities"] = new["abilities"]
        if "choices" in new:
            mine["choices"] = new["choices"]
        p.write_text(json.dumps(mine, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        changed.append(mine["code"])
    print(len(changed), "DZ-BT11 specs:", " ".join(sorted(changed)))


def parts():
    data = WORK / "sets" / "bt12" / "_data"
    hand, crlf = load(data / "hand_encodings.py")
    old = "VOWING_SWORD, BLASTER_BLADE_L, BLASTER_DARK_R = 250, 251, 252, 253, 254, 255, 256"
    if hand.count(old) != 1:
        raise SystemExit("bt12 parts line")
    save(data / "hand_encodings.py", hand.replace(old, old.replace("254, 255, 256", "254, 263, 264")), crlf)
    j = data / "new_name_parts.json"
    names = json.loads(j.read_text(encoding="utf-8"))
    j.write_text(json.dumps({k: BT12_PARTS.get(v, v) for k, v in names.items()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    done = 0
    for p in (WORK / "sets" / "bt12" / "cards").glob("*/*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for a in d.get("abilities", []):
            s = a.get("set") or {}
            for k, v in list(s.items()):
                if (k.endswith("filter_value") or k.endswith("filter2_value")) and v in BT12_PARTS:
                    if s.get(k[: -len("_value")]) in (2, 0x10002, None):
                        s[k] = BT12_PARTS[v]
                        changed = True
                        done += 1
        if changed:
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("bt12 name part references moved:", done)


def build():
    b = WORK / "sets" / "dzbt11" / "_data" / "build_mods.py"
    raw = b.read_bytes().decode("utf-8")
    if "VGDD2-Fan-Mod-DZ-BT11.0.2" not in raw:
        raise SystemExit("package path in build_mods.py")
    b.write_bytes(raw.replace("VGDD2-Fan-Mod-DZ-BT11.0.2", "VGDD2-Fan-Mod-DZ-BT11.0.5").encode("utf-8"))
    print("build_mods.py reads 11.0.5")


if __name__ == "__main__":
    for step in sys.argv[1:]:
        globals()[step]()
