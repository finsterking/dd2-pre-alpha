"""Add donor package DZ-BT11.0.0's new sets to this project (notes/donors/donor_dzbt11_adopted_20261031.md). Only this project's source is written; the package is read
only and its install.exe is never run. Run steps in order; build_mods.py builds the mods afterwards.

  engine    dzbt11_e1..e5.c and their hooks into our vgdd2_engine.c (our shop rows, G units, name parts and fight tables stay), shop row 63
  tools     modtool: condition 1100, numbers up to 199
  bt12      our vintage BT12 name parts 220-226 -> 250-256 (the package's DZ-BT09 / DZ-BT11 rows use 220-244)
  specs     sets/dzbt11/cards + art from the package: ids +5300 (11501-11883 overlap our DZ-BT12), choice labels 1200-1203 -> 1500-1503 (our DZ-BT12 has them)
  launcher  the dzbt11 group in Launch-Set-Mods.ps1 and set_mods.json, rate file in build_presets.py

python -E adopt_donor_dzbt11.py engine tools bt12 specs launcher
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
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT11.0.0\VGDD2-Fan-Mod-DZ-BT11.0.0")
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
BACKUP = WORK / "output" / "backups" / "before_donor_dzbt11_20261031"
ID_OFFSET = 0
LABELS = {}
BT12_PARTS = {220 + k: 250 + k for k in range(7)}
HEADER = re.compile(r"^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$")
OWN = re.compile(r"dzbt11|bt11e3|b11e2|DZ-BT11|v10\.6\.(29|30|31)")


def hunks(ours, theirs):
    out = subprocess.run(["diff", "--strip-trailing-cr", str(ours), str(theirs)], capture_output=True).stdout.decode("utf-8")
    found = []
    for line in out.splitlines():
        m = HEADER.match(line)
        if m:
            found.append([int(m[1]), m[3], [], []])
        elif line.startswith("< "):
            found[-1][2].append(line[2:])
        elif line.startswith("> "):
            found[-1][3].append(line[2:])
    return found


def load(path):
    raw = path.read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), "\r\n" in raw


def save(path, text, crlf):
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def add_new_lines(ours, theirs):
    """Only hunks that add DZ-BT11 lines; everything else in the file stays ours."""
    text, crlf = load(ours)
    lines = text.split("\n")
    taken = [h for h in hunks(ours, theirs) if h[1] == "a" and OWN.search("\n".join(h[3]))]
    for at, _, _, new in sorted(taken, key=lambda h: -h[0]):
        lines[at:at] = new
    save(ours, "\n".join(lines), crlf)
    print(ours.name, len(taken), "hunks")


def engine():
    src = PACKAGE / "source" / "engine"
    ids = own_ids()
    for f in sorted(src.glob("dzbt11_e*.c")):
        text = f.read_bytes().decode("utf-8")
        text = re.sub(r"(?<![0-9x.])(1[01][0-9]{3})(?![0-9])", lambda m: str(int(m[1]) + ID_OFFSET) if int(m[1]) in ids else m[1], text)
        (ENGINE / f.name).write_bytes(text.encode("utf-8"))
    for name in ("dzbt10_e2.c", "markers.c", "vgdd2_engine.c"):
        add_new_lines(ENGINE / name, src / name)
    c = ENGINE / "vgdd2_engine.c"
    text, crlf = load(c)
    line = next(s for s in (src / "vgdd2_engine.c").read_bytes().decode("utf-8").replace("\r\n", "\n").split("\n") if s.startswith("    if (action == 31 || (action >= 500"))
    anchor = "    if (action == 9) {                                  /* donor v10.6.28"
    if text.count(anchor) != 1:
        raise SystemExit("action 9 anchor")
    text = text.replace(anchor, line + "\n" + anchor)
    row = '    {62, "BT12", 200, 9},       /* ModLoader mod vintage_bt12 (2026-10-30): as BT11 */\n'
    if text.count(row) != 1:
        raise SystemExit("shop row anchor")
    text = text.replace(row, row + '    {63, "DZ-BT11", 300, 4},    /* ModLoader mod dzbt11 (2026-10-31): 300 VP, DZ-BT tab */\n')
    if text.count('#define ENGINE_VERSION "10.6.35"') != 1:
        raise SystemExit("version")
    text = text.replace('#define ENGINE_VERSION "10.6.35"', '#define ENGINE_VERSION "10.6.36"')
    save(c, text, crlf)


def tools():
    m = WORK / "tools" / "donor_modtool" / "modtool.py"
    text, crlf = load(m)
    a = "                      1025, 1026}  # engine extension (engine/README.md; 1025/1026 = v10.6.7 DZ-BT10 source history)"
    b = "and 130 <= amount < 150:"
    if text.count(a) != 1 or text.count(b) != 1:
        raise SystemExit("modtool anchors")
    text = text.replace(a, "                      1025, 1026,  # engine extension (engine/README.md; 1025/1026 = v10.6.7 DZ-BT10 source history)\n"
                           "                      1100}        # v10.6.30 DZ-BT11 E1: this-turn history read from the opponent's list")
    text = text.replace(b, "and 130 <= amount < 200:   # 160/161 = v10.6.30")
    save(m, text, crlf)


def bt12():
    data = WORK / "sets" / "bt12" / "_data"
    hand, crlf = load(data / "hand_encodings.py")
    old = "AMON, DUNGAREE, SILVER_THORN, VOWING, VOWING_SWORD, BLASTER_BLADE_L, BLASTER_DARK_R = 220, 221, 222, 223, 224, 225, 226"
    if hand.count(old) != 1:
        raise SystemExit("bt12 parts line")
    save(data / "hand_encodings.py", hand.replace(old, old.split(" = ")[0] + " = 250, 251, 252, 253, 254, 255, 256"), crlf)
    parts = json.loads((data / "new_name_parts.json").read_text(encoding="utf-8"))
    (data / "new_name_parts.json").write_text(json.dumps({k: BT12_PARTS.get(v, v) for k, v in parts.items()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    done = 0
    for p in (WORK / "sets" / "bt12" / "cards").glob("*/*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        changed = False
        for a in d.get("abilities", []):
            s = a.get("set") or {}
            for k, v in list(s.items()):
                if k.endswith("filter_value") and v in BT12_PARTS or k.endswith("filter2_value") and v in BT12_PARTS:
                    f = s.get(k[: -len("_value")])
                    if f in (2, 0x10002, None):      # None: the row's own filter, a name part filter in every BT12 row that has these numbers
                        s[k] = BT12_PARTS[v]
                        changed = True
                        done += 1
        if changed:
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("bt12 name part references moved:", done)


def package_specs(prefix):
    out = []
    for p in sorted(glob.glob(str(PACKAGE / "data" / "cards" / "**" / "*.json"), recursive=True)):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code", "").startswith(prefix):
            out.append((Path(p), d))
    return out


def own_ids():
    return {d["id"] for _, d in package_specs("DZ-BT11/")}


SKIP = re.compile(r"amount|power|shield|count|stats|text|name|flavor|illust|art|note", re.I)


def shift(value, ids, key=""):
    if isinstance(value, dict):
        return {k: shift(v, ids, k) for k, v in value.items()}
    if isinstance(value, list):
        return [shift(v, ids, key) for v in value]
    if isinstance(value, int) and not isinstance(value, bool) and value in ids and not SKIP.search(key):
        return value + ID_OFFSET
    return value


def specs():
    cards = WORK / "sets" / "dzbt11" / "cards"
    art = cards / "art"
    art.mkdir(parents=True, exist_ok=True)
    ids = own_ids()
    n = moved = 0
    for path, d in package_specs("DZ-BT11/"):
        new = shift(d, ids)
        for ch in new.get("choices") or []:
            if any(x in LABELS for x in ch.get("label_ids") or []):
                ch["label_ids"] = [LABELS.get(x, x) for x in ch["label_ids"]]
                moved += 1
        for key, value in list(new.items()):
            if isinstance(value, str) and value.lower().endswith((".png", ".jpg")):
                src = path.parent / value
                dst = art / src.name
                if not dst.exists():
                    shutil.copyfile(src, dst)
                new[key] = "art/" + src.name
        (cards / path.name).write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        n += 1
    data = WORK / "sets" / "dzbt11" / "pack"
    data.mkdir(parents=True, exist_ok=True)
    for f in ("dz_bt11_logo.png", "dz_bt11_pack.png"):
        shutil.copyfile(PACKAGE / "data" / "packs" / f, data / f)
    print(n, "specs,", moved, "choices relabelled")


def launcher():
    ps = GAME / "modloader" / "Launch-Set-Mods.ps1"
    text, crlf = load(ps)
    for old, new in (("'dzbt10', 'dzbt12',", "'dzbt10', 'dzbt11', 'dzbt12',"), ("'DZ-BT10', 'DZ-BT12',", "'DZ-BT10', 'DZ-BT11', 'DZ-BT12',"),
                     ("dzbt10=$true; dzbt12=$true;", "dzbt10=$true; dzbt11=$true; dzbt12=$true;")):
        if text.count(old) != 1:
            raise SystemExit("launcher: " + old)
        text = text.replace(old, new)
    save(ps, text, crlf)
    sm = GAME / "modloader" / "set_mods.json"
    state = json.loads(sm.read_text(encoding="utf-8-sig"))
    new = {}
    for k, v in state.items():
        new[k] = v
        if k == "dzbt10":
            new["dzbt11"] = True
    sm.write_text(json.dumps(new, indent=4) + "\n", encoding="utf-8")
    bp = HERE / "build_presets.py"
    text, crlf = load(bp)
    old = '"table/shop/pack/rate/DZ-BT12/rate_DZ_BT12.tbb",'
    if text.count(old) != 1:
        raise SystemExit("rate list")
    save(bp, text.replace(old, '"table/shop/pack/rate/DZ-BT11/rate_DZ_BT11.tbb", ' + old), crlf)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    BACKUP.mkdir(parents=True, exist_ok=True)
    for f in (ENGINE / "vgdd2_engine.c", ENGINE / "dzbt10_e2.c", ENGINE / "markers.c", WORK / "tools/donor_modtool/modtool.py", WORK / "sets/bt12/_data/hand_encodings.py",
              WORK / "sets/bt12/_data/new_name_parts.json", GAME / "modloader/Launch-Set-Mods.ps1", GAME / "modloader/set_mods.json", HERE / "build_presets.py"):
        if not (BACKUP / f.name).exists():
            shutil.copyfile(f, BACKUP / f.name)
    for step in sys.argv[1:]:
        globals()[step]()
        print("done:", step)


if __name__ == "__main__":
    main()
