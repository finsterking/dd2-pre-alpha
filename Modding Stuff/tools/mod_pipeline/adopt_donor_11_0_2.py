"""Donor package DZ-BT11.0.2 (engine their 10.6.33) into this project. The package is read only, install.exe is never run.
Their rows win (memory donor-1-13-adopted). Engine: dzbt11_e3/e4/e5.c as shipped (Fern / Stark, Trickstar & Suendi) + one prototype.

python -E -X utf8 adopt_donor_11_0_2.py
"""
import glob
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT11.0.2\VGDD2-Fan-Mod-DZ-BT11.0.2")
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111"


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


def edit(path, a, b):
    raw = path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    t = raw.replace("\r\n", "\n")
    if t.count(a) != 1:
        raise SystemExit(f"{path.name}: {a[:60]!r} found {t.count(a)} times")
    t = t.replace(a, b)
    path.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))


def engine():
    for name in ("dzbt11_e3.c", "dzbt11_e4.c", "dzbt11_e5.c"):
        shutil.copyfile(PACKAGE / "source" / "engine" / name, ENGINE / name)
    c = ENGINE / "vgdd2_engine.c"
    edit(c, "static uint8_t dzbt11_e5_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);",
         "static uint8_t dzbt11_e4_choosable(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel, uint8_t r);"
         "   /* donor 10.6.32: mode 0x11 assignment (from E5's choosable hook) */\n"
         "static uint8_t dzbt11_e5_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list);")
    edit(c, '#define ENGINE_VERSION "10.6.40"', '#define ENGINE_VERSION "10.6.41"')
    print("engine: E3, E4, E5 as in 11.0.2")


if __name__ == "__main__":
    specs()
    engine()
