"""Donor package DZ-BT11.0.9 (their engine 10.6.41-42, ours 10.6.55). The package is read only, install.exe is never run.
Their changelog: Krysrain Cadenza's Divine Skill ruling (number 161 keeps the boost), Selivant not calling itself from bind (event 540 snapshot bump).
Takes dzbt11_e1.c and dzbt11_e3.c whole (ours were identical to 11.0.8), their engine header lines, and the specs that differ only in notes; no card row
changes, so no mod rebuild. D-PR/1261, 1441, 1442 differ from the package because of our own changes: not taken. Keeps a reference copy of their engine.
Then build_engines.ps1, install_engines.py, quick_install.py --changed shared. The game must be closed for those.

python -E -X utf8 adopt_donor_11_0_9.py
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
ENGINE = HERE.parents[2] / "mods" / "shared" / "native" / "donor_bt10_111"
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT11.0.9\VGDD2-Fan-Mod-DZ-BT11.0.9")
OLD = WORK / "references" / "donor_dzbt11_0_8" / "engine"
SPECS = ("DZ-BT11/016", "DZ-BT11/FFR16", "DZ-BT11/SEC06", "DZ-BT11/SR36")


def text(p):
    return p.read_bytes().decode("utf-8").replace("\r\n", "\n")


def main():
    theirs = PACKAGE / "source" / "engine"
    ref = WORK / "references" / "donor_dzbt11_0_9" / "engine"
    if not ref.exists():
        shutil.copytree(theirs, ref)
    for name in ("dzbt11_e1.c", "dzbt11_e3.c"):
        if text(ENGINE / name) != text(OLD / name):
            raise SystemExit(f"{name}: ours is no longer 11.0.8's, merge by hand")
        shutil.copyfile(theirs / name, ENGINE / name)
    p = ENGINE / "vgdd2_engine.c"
    s = p.read_bytes().decode("utf-8")
    src = text(theirs / "vgdd2_engine.c")
    block = src[src.index(" *  v10.6.41 number 161"):src.index(" *  v10.6.42 event 540")] + src[src.index(" *  v10.6.42 event 540"):].split(" */", 1)[0]
    block = block.split("\n\n")[0].rstrip()
    if "v10.6.41 number 161" not in s:
        a = " *  Ours v10.6.47:"
        assert a in s
        s = s.replace(a, block.replace("\n", "\r\n") + "\r\n" + a, 1)
    a = " *  Ours v10.6.54:"
    assert a in s
    if "Ours v10.6.55" not in s:
        s = s.replace(a, " *  Ours v10.6.55: donor DZ-BT11.0.9 (their 10.6.41-42 above).\r\n" + a, 1)
    a = '#define ENGINE_VERSION "10.6.54"'
    if a in s:
        s = s.replace(a, '#define ENGINE_VERSION "10.6.55"', 1)
    p.write_bytes(s.encode("utf-8"))
    print(block[:400])
    new = {}
    for f in (PACKAGE / "data" / "cards").rglob("*.json"):
        if f.name[:3] in ("016", "FFR", "SEC", "SR3"):
            try:
                import json
                d = json.loads(f.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("code") in SPECS:
                new[d["code"]] = f
    import json
    for f in (WORK / "sets" / "dzbt11" / "cards").glob("*.json"):
        code = json.loads(f.read_text(encoding="utf-8")).get("code")
        if code in new:
            shutil.copyfile(new[code], f)
            print("spec", code)
    b = WORK / "sets" / "dzbt11" / "_data" / "build_mods.py"
    b.write_bytes(b.read_bytes().replace(b"VGDD2-Fan-Mod-DZ-BT11.0.8", b"VGDD2-Fan-Mod-DZ-BT11.0.9"))


if __name__ == "__main__":
    main()
