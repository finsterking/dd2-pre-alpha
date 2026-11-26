"""Donor DZ-BT12.1.7 card fix for the loader (2026-11-20): Barrier Analysis. Their changed ability specs (12.1.4, our last loader adoption, -> 12.1.7),
built by THEIR modtool.build_ability from the pristine game, spliced over the same card id / index in mods/dzbt11 + mods/dzbt12
compiled/ability_rows.bin (mod.json sha + version bumped): Frieren DZ-BT11/EX07 #1 (step 4: condition 58 = no Counter Blast AND
1124 option 0 OR 1) and Adiest DZ-BT12/010 + FFR10 / SR18 #1 (step 4: condition 308 = no Energy Blast). No engine change (the
exe's 58 / 308 and our dzbt11_e3.c 1124). Copied from adopt_donor_bt12_1_4_cards.py (fan_rows only).
The game must be closed. Then quick_install.py --changed dzbt11 dzbt12 (not run here: needs the user's OK).

python -E -X utf8 adopt_donor_bt12_1_7_cards.py
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
REFS = WORK / "references"
NEW = REFS / "donor_dzbt12_1_7"
OLD = REFS / "donor_dzbt12_1_4"   # the loader rows are at our 1.4 adoption: every spec change since then
sys.path.insert(0, str(NEW / "source"))
import abilities  # noqa: E402
import modtool  # noqa: E402

ML = GAME / "modloader"
ROW = 0x1BE8
BACKUP = WORK / "output" / "backups" / "before_donor_bt12_1_7_20261120"
CARDS = {"dzbt11": ["EX07_frieren"],
         "dzbt12": ["010_masterful_mechanic_adiest", "FFR10_masterful_mechanic_adiest", "SR18_masterful_mechanic_adiest"]}


def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def fan_rows(arc):
    strip = lambda s: {k: v for k, v in s.items() if not k.startswith("_") and k not in ("text", "text_jp")}  # noqa: E731
    for mod, names in CARDS.items():
        root = GAME / "mods" / mod
        ids = {c["card_number"]: c["card_id"] for c in load(root / "data" / "cards.json")}
        path = root / "compiled" / "ability_rows.bin"
        data = bytearray(path.read_bytes())
        at = {}
        for k in range(0, len(data), ROW):
            f = abilities.decode(bytes(data[k:k + ROW]))
            at[(f["card_id"], f.get("index", 0))] = k
        done = []
        for name in names:
            new, old = load(NEW / "data" / "cards" / f"{name}.json"), load(OLD / "data" / "cards" / f"{name}.json")
            cid = ids[new["code"]]
            assert cid == new["id"], (new["code"], cid, new["id"])   # our numbers are theirs for these sets
            assert len(new["abilities"]) == len(old["abilities"]), new["code"]
            for i, (a, b) in enumerate(zip(new["abilities"], old["abilities"])):
                if strip(a) == strip(b):
                    continue
                row, _ = modtool.build_ability(arc, a, cid, i)
                assert len(row) == ROW and (cid, i) in at, (new["code"], i)
                k = at[(cid, i)]
                data[k:k + ROW] = row
                done.append(f"{new['code']}#{i}")
        assert done, mod
        (BACKUP / f"{mod}_ability_rows.bin").write_bytes(path.read_bytes())
        shutil.copyfile(root / "mod.json", BACKUP / f"{mod}_mod.json")
        path.write_bytes(data)
        info = load(root / "mod.json")
        info["precompiled_ability_rows"]["sha256"] = hashlib.sha256(data).hexdigest()
        major, minor, patch = (int(x) for x in info["version"].split("."))
        info["version"] = f"{major}.{minor}.{patch + 1}"
        info.setdefault("notes", []).append(f"{info['version']}: donor DZ-BT12.1.7 rows {', '.join(done)}")
        (root / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
        print(f"{mod} {info['version']}: {', '.join(done)}")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    BACKUP.mkdir(parents=True, exist_ok=True)
    modtool.set_home(tempfile.mkdtemp(prefix="dzbt12_1_7_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)        # the loader never edits app\data.lpkg: pristine
    fan_rows(arc)


if __name__ == "__main__":
    main()
