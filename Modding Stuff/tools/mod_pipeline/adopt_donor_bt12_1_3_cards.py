"""Donor DZ-BT12.1.3 card fixes on I: (2026-11-16; the engine part is adopt_donor_bt12_1_3.py = our 10.6.179).

  fan rows  their changed ability specs (12.1.2 -> 12.1.3), built by THEIR modtool.build_ability from the pristine game,
            spliced over the same card id / index in mods/dzbt10 + mods/dzbt11 compiled/ability_rows.bin (mod.json sha +
            version bumped): Nabity DZ-BT10/041 + FR43 + SR41 #1 and Laming DZ-BT11/119 #1 (boost trigger filter 4 / 3 on
            the boosted unit, order-zone condition gone), RoaMiNG 10-K DZ-BT10/052 + FR22 #0 (condition 1025 PutOrderZone
            any source), Verrinela DZ-BT10/064 + FR46 #1 (trigger filter on the boosted unit).
  hanada    patches/hanada_strategy_put.json: Blue Deathster, Hanada Halfway D-BT10/009 + FFR09 #1 condition 155 -> 1025
            (Strategies put by an ability count), as retail replacement rows like add_dzbt12_0_1_cards.caezar.
Aiden DZ-BT12/013 needs no row change (engine 10.6.179 ordercut.c). Then quick_install.py --changed dzbt10 dzbt11 shared.
The game must be closed.

python -E -X utf8 adopt_donor_bt12_1_3_cards.py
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
NEW, OLD = REFS / "donor_dzbt12_1_3", REFS / "donor_dzbt12_1_2"
sys.path.insert(0, str(NEW / "source"))
import abilities  # noqa: E402
import modtool  # noqa: E402

ML = GAME / "modloader"
ROW = 0x1BE8
BACKUP = WORK / "output" / "backups" / "before_donor_bt12_1_3_20261116"
CARDS = {"dzbt10": ["041_breathtaking_production_nabity", "FR43_breathtaking_production_nabity",
                    "SR41_breathtaking_production_nabity", "052_roaming_10_k", "FR22_roaming_10_k",
                    "064_abandon_drowsy_verrinela", "FR46_abandon_drowsy_verrinela"],
         "dzbt11": ["119_stirring_voice_laming"]}


def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def fan_rows(arc):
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
            for i, (a, b) in enumerate(zip(new["abilities"], old["abilities"])):
                strip = lambda s: {k: v for k, v in s.items() if not k.startswith("_") and k not in ("text", "text_jp")}  # noqa: E731
                if strip(a) == strip(b):
                    continue
                row, _ = modtool.build_ability(arc, a, cid, i)
                assert len(row) == ROW and (cid, i) in at, (new["code"], i)
                k = at[(cid, i)]
                data[k:k + ROW] = row
                done.append(f"{new['code']}#{i}")
        (BACKUP / f"{mod}_ability_rows.bin").write_bytes(path.read_bytes())
        shutil.copyfile(root / "mod.json", BACKUP / f"{mod}_mod.json")
        path.write_bytes(data)
        info = load(root / "mod.json")
        info["precompiled_ability_rows"]["sha256"] = hashlib.sha256(data).hexdigest()
        major, minor, patch = (int(x) for x in info["version"].split("."))
        info["version"] = f"{major}.{minor}.{patch + 1}"
        info.setdefault("notes", []).append(f"{info['version']}: donor DZ-BT12.1.3 rows {', '.join(done)}")
        (root / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
        print(f"{mod} {info['version']}: {', '.join(done)}")


def hanada(arc):
    patch = json.loads((NEW / "data" / "patches" / "hanada_strategy_put.json").read_text(encoding="utf-8"))
    built = modtool.patch_rows(arc, patch)
    new_rows = []
    for cid, (path, rows, code) in built.items():
        row = next(r for r in rows if abilities.get(r, "index") == 1)
        f = abilities.decode(row)
        if f["steps[0].conditions[0].kind"] != 1025 or len(row) != ROW:
            raise SystemExit(f"Hanada row not as expected: {code} {f.get('steps[0].conditions[0].kind')}")
        new_rows.append((code, cid, row))
    if sorted(c for c, _, _ in new_rows) != ["D-BT10/009", "D-BT10/FFR09"]:
        raise SystemExit(f"Hanada cards: {[c for c, _, _ in new_rows]}")
    live = ML / "cache" / "runtime" / "donor_v30_retail_replacements.bin"
    old = live.read_bytes()
    n_old = len(old) // ROW
    keys = {old[k:k + 8] for k in range(0, len(old), ROW)}
    if len(old) % ROW or any(r[:8] in keys for _, _, r in new_rows):
        raise SystemExit("replacement file has an odd size, or a Hanada row is in it already")
    old_sha, blob = hashlib.sha256(old).hexdigest(), old + b"".join(r for _, _, r in new_rows)
    sha = hashlib.sha256(blob).hexdigest()
    cpp = ML / "native" / "dd2_modloader.cpp"
    s = cpp.read_bytes().decode("utf-8")
    pin = f"g_donor_retail_replacements.size != {n_old} * 0x1BE8"
    if s.count(old_sha) != 1 or s.count(pin) != 1:
        raise SystemExit("loader source: the retail replacement pin is not where expected")
    files = list((ML / "presets").glob("*/cache/runtime/donor_v30_retail_replacements.bin")) + [live]
    stale = [p for p in files if p.read_bytes() != old]
    files = [p for p in files if p not in stale]
    if live in stale:
        raise SystemExit("live replacement file changed while reading")
    (BACKUP / "donor_v30_retail_replacements.bin").write_bytes(old)
    shutil.copyfile(cpp, BACKUP / "dd2_modloader.cpp")
    cpp.write_bytes(s.replace(old_sha, sha).replace(pin, f"g_donor_retail_replacements.size != {n_old + 2} * 0x1BE8").encode("utf-8"))
    for p in files:
        p.write_bytes(blob)
    print(f"Hanada D-BT10/009 + FFR09 #1 = retail replacement rows {n_old + 1}-{n_old + 2}: {len(files)} files, sha {sha[:16]}"
          + (f"; {len(stale)} stale preset copies left as they were (rebuilt by quick_install)" if stale else ""))


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    BACKUP.mkdir(parents=True, exist_ok=True)
    modtool.set_home(tempfile.mkdtemp(prefix="dzbt12_1_3_"), str(GAME))
    fan_rows(modtool.Archive(modtool.APP_DIR))        # the loader never edits app\data.lpkg: pristine
    hanada(modtool.Archive(modtool.APP_DIR))


if __name__ == "__main__":
    main()
