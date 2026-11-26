"""Donor package DZ-LBT02.1.0 (2026-11-08, tag dd2fan.51, their engine 10.6.70-72; reference references/donor_dzlbt02_1_0 =
the 0.0 reference + the update zip). Data changes since 0.0: Kaisergrader DZ-BT09/086 + D-PR/1347 (+5000 to leader AND mate:
effect 0 target 0xd0001 + a second "this unit" effect from Nehalem D-BT02/027#1), the same as a retail patch of Dailander
DZ-BT03/108 (patches/dailander_vanguards.json), RaiZ:BlaZ Folia DZ-LBT02/006 + FFR06 / LSR05 / SR06 (reveal first, retire,
then hand), 120 D-PR promo attack animations. Engine merged by hand (notes/donors/donor_lbt02_1_adopted_20261108.md).

  dailander   the retail replacement row (21st) into every preset's runtime + the live cache, loader pin updated
  attacks     stats.attack of the package into our specs + card row +0x58 of the installed mods
  rows        the 6 changed cards' ability rows spliced into mods/dzbt09, pr, dzlbt02 (splice_card_rows.py)

python -E -X utf8 adopt_donor_lbt02_1.py dailander|attacks|rows|all
"""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
ML = GAME / "modloader"
PACKAGE = WORK / "references" / "donor_dzlbt02_1_0"
BACKUP = WORK / "output" / "backups" / "before_donor_lbt02_1_20261108"
ROW = 0x1BE8
CARD_ROW = 172
DATE = "2026-11-08"
CHANGED = ["DZ-BT09/086", "D-PR/1347", "DZ-LBT02/006", "DZ-LBT02/FFR06", "DZ-LBT02/LSR05", "DZ-LBT02/SR06"]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import adopt_donor_lbt02 as a  # noqa: E402

a.PACKAGE = PACKAGE


def dailander():
    import abilities  # noqa: E402
    import modtool  # noqa: E402
    modtool.set_home(tempfile.mkdtemp(prefix="adopt_lbt02_1_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)            # the loader never edits app\data.lpkg: pristine
    patch = json.loads((PACKAGE / "data" / "patches" / "dailander_vanguards.json").read_text(encoding="utf-8"))
    built = modtool.patch_rows(arc, patch)
    (cid, (path, rows, code)), = built.items()
    row = next(r for r in rows if abilities.get(r, "index") == 1)
    f = abilities.decode(row)
    if cid != 6791 or f["steps[0].effects[0].target"] != 0xD0001 or f["steps[0].effects[1].target"] != 0x210000 \
            or f["steps[0].effects_count"] != 2:
        raise SystemExit(f"Dailander row not as expected: {cid} {f.get('steps[0].effects[0].target')}")
    live = ML / "cache" / "runtime" / "donor_v30_retail_replacements.bin"
    old = live.read_bytes()
    if len(old) != 20 * ROW or cid in {struct.unpack_from('<I', old, k)[0] for k in range(0, len(old), ROW)}:
        raise SystemExit("retail replacement file not the expected 20 rows, or Dailander already in it")
    old_sha = hashlib.sha256(old).hexdigest()
    BACKUP.mkdir(parents=True, exist_ok=True)
    (BACKUP / "donor_v30_retail_replacements.bin").write_bytes(old)
    blob = old + row
    sha = hashlib.sha256(blob).hexdigest()
    n = 0
    for p in list((ML / "presets").glob("*/cache/runtime/donor_v30_retail_replacements.bin")) + [live]:
        if p.read_bytes() != old:
            raise SystemExit(f"{p} differs from the live file")
        p.write_bytes(blob)
        n += 1
    cpp = ML / "native" / "dd2_modloader.cpp"
    s = cpp.read_bytes().decode("utf-8")
    if s.count(old_sha) != 1 or s.count("g_donor_retail_replacements.size != 20 * 0x1BE8") != 1:
        raise SystemExit("loader source: the retail replacement pin is not where expected")
    shutil.copyfile(cpp, BACKUP / "dd2_modloader.cpp")
    s = s.replace(old_sha, sha).replace("g_donor_retail_replacements.size != 20 * 0x1BE8",
                                        "g_donor_retail_replacements.size != 21 * 0x1BE8")
    cpp.write_bytes(s.encode("utf-8"))
    print(f"Dailander DZ-BT03/108 #1 (id {cid}) added as retail replacement row 21: {n} files, sha {sha[:16]} (loader source updated;"
          " quick_install rebuilds the loader)")


def patch_attacks():
    import modtool  # noqa: E402
    pkg, _ = a.package()
    for mod_json in sorted((GAME / "mods").glob("*/mod.json")):
        mod = mod_json.parent
        cards_json, rows_path = mod / "data" / "cards.json", mod / "compiled" / "card_rows.bin"
        if not cards_json.exists() or not rows_path.exists():
            continue
        cards = json.loads(cards_json.read_text(encoding="utf-8-sig"))
        data = bytearray(rows_path.read_bytes())
        by_id = {struct.unpack_from("<I", data, k)[0]: k for k in range(0, len(data), CARD_ROW)}
        n = 0
        for c in cards:
            spec = pkg.get(c["card_number"])
            if not spec or spec[1].get("id") != c["card_id"] or "attack" not in spec[1].get("stats", {}):
                continue
            k = by_id.get(c["card_id"])
            if k is None:
                continue
            value = modtool.attack_type(spec[1]["stats"]["attack"])
            if struct.unpack_from("<I", data, k + 0x58)[0] != value:
                struct.pack_into("<I", data, k + 0x58, value)
                n += 1
        if not n:
            continue
        (BACKUP / mod.name).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(rows_path, BACKUP / mod.name / "card_rows.bin")
        shutil.copyfile(mod_json, BACKUP / mod.name / "mod.json")
        rows_path.write_bytes(data)
        info = json.loads(mod_json.read_text(encoding="utf-8-sig"))
        info["precompiled_card_rows"]["sha256"] = hashlib.sha256(data).hexdigest()
        major, minor, patch = (int(x) for x in info["version"].split("."))
        info["version"] = f"{major}.{minor}.{patch + 1}"
        notes = info.get("notes", [])
        info["notes"] = (notes if isinstance(notes, list) else [notes]) + [
            f"{info['version']} ({DATE}): attack animations of {n} cards as donor DZ-LBT02.1.0 (card row +0x58)"]
        mod_json.write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
        print(f"{mod.name} {info['version']}: {n} attack animations")


def attacks():
    a.attacks()
    patch_attacks()


def rows():
    pkg, _ = a.package()
    # the reference has no card art for the unchanged cards (and make_mod opens the art even with no_art): the specs go
    # to a scratch folder with their art copied from the user's full DZ-LBT02.0.0 folder (art unchanged in 1.0)
    full_art = Path(r"C:/Users/finst/Downloads/VGDD2-Fan-Mod-DZ-LBT02.0.0/VGDD2-Fan-Mod-DZ-LBT02.0.0/data/cards/art")
    stage = Path(tempfile.mkdtemp(prefix="lbt02_1_specs_"))
    (stage / "art").mkdir()
    specs = []
    for c in CHANGED:
        src, spec = pkg[c]
        for key in ("art", "art_jp", "illust_art"):
            if spec.get(key):
                name = Path(spec[key]).name
                have = src.parent / "art" / name
                shutil.copyfile(have if have.exists() else full_art / name, stage / "art" / name)
        shutil.copyfile(src, stage / src.name)
        specs.append(str(stage / src.name))
    # the set sources follow (sets/pr and sets/dzlbt02 keep the package's specs for these cards as shipped)
    for c in CHANGED[1:]:
        src = pkg[c][0]
        dest = (WORK / "sets" / ("pr" if c.startswith("D-PR") else "dzlbt02") / "cards" / src.name)
        if not dest.exists():
            raise SystemExit(f"{dest} missing")
        shutil.copyfile(src, dest)
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "splice_card_rows.py"), "--why",
                    f"donor DZ-LBT02.1.0 fix ({DATE})", *specs], check=True)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in (("dailander", dailander), ("attacks", attacks), ("rows", rows)):
        if what in (name, "all"):
            fn()


if __name__ == "__main__":
    main()
