"""Donor DZ-BT12.1.4 card fixes on I: (2026-11-17; the engine part is adopt_donor_bt12_1_4.py = our 10.6.189, which these rows
need: condition 1350 lookback.c, 1126 grantchoice / dzbt11_e3.c, zone low 0xED lockpick.c).

  fan rows   their changed ability specs (12.1.3 -> 12.1.4), built by THEIR modtool.build_ability from the pristine game,
             spliced over the same card id / index in mods/dzbt11 + mods/dzbt12 compiled/ability_rows.bin (mod.json sha +
             version bumped): Mujinlord DZ-BT12/001 + FFR01 / SEC01 / SR01 #3 and Draganger Ogma 011 + FFR11 / SEC05 / SR24 #3
             (Heartblaze hidden AUTO, 1350 first), Gancelot 012 + FFR12 / SR25 #1 (1350), Crostata 036 + FR30 / SR30 #1,
             Krysrain Cadenza DZ-BT11/016 + FFR16 / SEC06 / SR36 #0 (1126), Frieren EX07 #2, Bronze Statues EX29 #3 (0xED).
  heartblaze patches/heartblaze_stride.json v2: the hidden AUTO added to 16 retail G units starts with condition 1350, so it
             only triggers after a Heartblaze paid the Stride cost (it popped an empty "Stride Step" effect after every
             stride). Those 16 rows are runtime/donor_v30_retail_additions.bin (same keys, same count): rebuilt, every
             preset copy replaced, the loader's two pins of the file's sha updated (the loader is rebuilt by quick_install).
The game must be closed. Then install_engines.py (10.6.189) + quick_install.py --changed dzbt11 dzbt12 shared.

python -E -X utf8 adopt_donor_bt12_1_4_cards.py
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
NEW, OLD = REFS / "donor_dzbt12_1_4", REFS / "donor_dzbt12_1_3"
sys.path.insert(0, str(NEW / "source"))
import abilities  # noqa: E402
import modtool  # noqa: E402

ML = GAME / "modloader"
ROW = 0x1BE8
BACKUP = WORK / "output" / "backups" / "before_donor_bt12_1_4_20261117"
CARDS = {"dzbt11": ["016_fated_one_of_ever_changing_krysrain_cade", "FFR16_fated_one_of_ever_changing_krysrain_cade",
                    "SEC06_fated_one_of_ever_changing_krysrain_cade", "SR36_fated_one_of_ever_changing_krysrain_cade",
                    "EX07_frieren", "EX29_frieren"],
         "dzbt12": ["001_enma_stealth_rogue_mujinlord", "FFR01_enma_stealth_rogue_mujinlord", "SEC01_enma_stealth_rogue_mujinlord",
                    "SR01_enma_stealth_rogue_mujinlord", "011_draganger_ogma", "FFR11_draganger_ogma", "SEC05_draganger_ogma",
                    "SR24_draganger_ogma", "012_solitary_knight_gancelot", "FFR12_solitary_knight_gancelot",
                    "SR25_solitary_knight_gancelot", "036_divine_sister_crostata", "FR30_divine_sister_crostata",
                    "SR30_divine_sister_crostata"]}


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
        info.setdefault("notes", []).append(f"{info['version']}: donor DZ-BT12.1.4 rows {', '.join(done)}")
        (root / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
        print(f"{mod} {info['version']}: {', '.join(done)}")


def heartblaze(arc):
    patch = json.loads((NEW / "data" / "patches" / "heartblaze_stride.json").read_text(encoding="utf-8"))
    built = modtool.patch_rows(arc, patch)
    live = ML / "cache" / "runtime" / "donor_v30_retail_additions.bin"
    old = live.read_bytes()
    if len(old) != 16 * ROW:
        raise SystemExit(f"additions file is {len(old)} bytes, expected 16 rows")
    keys = [old[k:k + 8] for k in range(0, len(old), ROW)]
    added = {r[:8]: r for _, rows, _ in built.values() for r in rows}
    if sorted(keys) != sorted(k for k in keys if k in added) or len(built) != 16:
        raise SystemExit("the patch's cards / indexes are not the 16 rows of the additions file")
    # the cost rows (replacements) must be unchanged: only the added AUTO moved to v2
    repl = (ML / "cache" / "runtime" / "donor_v30_retail_replacements.bin").read_bytes()
    repl_rows = {repl[k:k + 8]: repl[k:k + ROW] for k in range(0, len(repl), ROW)}
    for cid, (_, rows, code) in built.items():
        r0 = next(r for r in rows if abilities.get(r, "index") == 0)
        if repl_rows.get(r0[:8]) != r0:
            raise SystemExit(f"{code} #0 cost row differs from the installed replacement row")
    blob = b"".join(added[k] for k in keys)
    for k in keys:
        f = abilities.decode(added[k])
        if f["steps[0].conditions[0].kind"] != 1350 or f["steps[0].conditions[1].kind"] != 1000:
            raise SystemExit(f"row {k.hex()} is not the v2 layout")
    old_sha, sha = hashlib.sha256(old).hexdigest(), hashlib.sha256(blob).hexdigest()
    cpp = ML / "native" / "dd2_modloader.cpp"
    s = cpp.read_bytes().decode("utf-8")
    if s.count(old_sha) != 2:
        raise SystemExit(f"loader source: {s.count(old_sha)} pins of the additions sha, expected 2")
    files = list((ML / "presets").glob("*/cache/runtime/donor_v30_retail_additions.bin")) + [live]
    stale = [p for p in files if p.read_bytes() != old]
    files = [p for p in files if p not in stale]
    if live in stale:
        raise SystemExit("live additions file changed while reading")
    (BACKUP / "donor_v30_retail_additions.bin").write_bytes(old)
    shutil.copyfile(cpp, BACKUP / "dd2_modloader.cpp")
    cpp.write_bytes(s.replace(old_sha, sha).encode("utf-8"))
    for p in files:
        p.write_bytes(blob)
    print(f"Heartblaze v2: 16 addition rows rebuilt, {len(files)} files, sha {sha[:16]}"
          + (f"; {len(stale)} stale preset copies left as they were" if stale else ""))


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    BACKUP.mkdir(parents=True, exist_ok=True)
    modtool.set_home(tempfile.mkdtemp(prefix="dzbt12_1_4_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)        # the loader never edits app\data.lpkg: pristine
    fan_rows(arc)
    heartblaze(arc)


if __name__ == "__main__":
    main()
