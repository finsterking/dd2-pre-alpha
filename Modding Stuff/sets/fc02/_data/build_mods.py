"""Build mods/vintage_fc02 (priority 19, like vintage_bt16; both unregistered) from sets/fc02/cards.
The game must be closed (a running game keeps the mods' assets.lpkg.0 open).

2026-11-07: built for vgsim only. The mod is NOT registered (set_mods.json, launcher, presets) and merge_shared.py is NOT run
(it would write this mod's dlc rows / choice tables into mods/shared, which the next quick_install of any mod ships). Run
`python -E -X utf8 ../../../tools/mod_pipeline/merge_shared.py "<game>/mods/vintage_fc02"` at install time (notes/sets/fc02_20261107.md).

python -E build_mods.py VERSION
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hand_encodings import EXTRA_PARTS, PART_JP  # noqa: E402

CARDS = HERE.parent / "cards"
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
MOD_ID = "vintage_fc02"


def main():
    version = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    files = [str(p) for p in sorted(CARDS.glob("*/*.json"))]
    out = Path(tempfile.mkdtemp(prefix=MOD_ID + "_")) / MOD_ID
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", MOD_ID,
                    "--name", "Vintage FC02", "--set", "FC02",
                    "--version", version, "--priority", "19", "--out", str(out), "--quiet", *files], check=True)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    parts = {**json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")), **EXTRA_PARTS}
    jp = dict(PART_JP)
    info["name_parts"] = {str(pid): {"en": en, "jp": jp.get(en, en)} for en, pid in parts.items()}
    for pid, en, jpn in ((405, "Bluish Flame", "青き炎"), (406, "Deletor", "根絶者")):   # BT16's (not installed): no gap before 407
        info["name_parts"].setdefault(str(pid), {"en": en, "jp": jpn})
    # Every name-part filter (type 2) in the built rows must be declared here: the loader has no string for an undeclared
    # part and the game crashes on the first such check (0.1.5 lost 284 Seeker, crash in a TD16 fight, 2026-11-06).
    sys.path.insert(0, str(PIPE.parent / "donor_modtool"))
    import abilities  # noqa: E402
    rows = (out / "compiled" / "ability_rows.bin").read_bytes()
    used = set()
    for k in range(0, len(rows), 7144):
        fields = abilities.decode(rows[k:k + 7144])
        for key, v in fields.items():
            if v == 2 and key.split(".")[-1] in ("filter", "filter2", "filter3", "target_filter"):
                val = fields.get(key + "_value")
                if isinstance(val, int) and val >= 204:
                    used.add(val)
    missing = sorted(p for p in used if str(p) not in info["name_parts"])
    if missing:
        sys.exit(f"{MOD_ID}: name part(s) {missing} are used by the built rows but not declared (new_name_parts.json / EXTRA_PARTS)")
    info["notes"] = [f"{version}: checklist in Modding Stuff/sets/fc02/_data/coverage.md. Name parts 400+ are this project's. Declares 405 / 406 (BT16's Bluish Flame / Deletor) too so no empty slot sits before 407. Installed 2026-11-08."]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n")
                                   .encode("utf-8"))
    # --test-mods (gfix 2026-11-22): build into Modding Stuff/output/test_mods/ for the adoption install, no merge_shared
    test = "--test-mods" in sys.argv
    target = (GAME / "Modding Stuff" / "output" / "test_mods" / MOD_ID) if test else (GAME / "Modding Stuff" / "source" / "mods" / MOD_ID)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(out, target)
    shutil.rmtree(out.parent, ignore_errors=True)   # 2026-11-21: the temp build filled C: (72 GB of leftovers)
    if not test:
        subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "merge_shared.py"), str(target)], check=True)   # installed 2026-11-08
    print(f"{MOD_ID} {version}: {len(files)} specs, name parts {sorted(info['name_parts'])}")


if __name__ == "__main__":
    main()
