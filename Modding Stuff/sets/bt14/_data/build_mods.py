"""Build mods/vintage_bt14 (priority 16, after vintage_bt13) from sets/bt14/cards and sets/td14/cards: one mod, so no new launcher switch.
The game must be closed (a running game keeps the mods' assets.lpkg.0 open).

python -E build_mods.py VERSION
"""
import json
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
MOD_ID = "vintage_bt14"


def main():
    version = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    # BT14 only: TD14 was planned here but lives in vintage_bt15 (sets/bt15/_data/build_mods.py); 0.1.7 (2026-11-06) wrongly
    # took sets/td14/cards too and doubled the TD14 ids 17441-17457 across the two mods
    files = [str(p) for p in sorted(CARDS.glob("*/*.json"))]
    out = Path(tempfile.mkdtemp(prefix=MOD_ID + "_")) / MOD_ID
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", MOD_ID,
                    "--name", "Vintage BT14", "--set", "BT14",
                    "--version", version, "--priority", "16", "--out", str(out), "--quiet", *files], check=True)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    parts = {**json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")), **EXTRA_PARTS}
    info["name_parts"] = {str(pid): {"en": en, "jp": PART_JP.get(en, en)} for en, pid in parts.items()}
    info["notes"] = [f"{version}: checklist in Modding Stuff/sets/bt14/_data/coverage.md. Name parts 274+ are this project's."]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n")
                                   .encode("utf-8"))
    target = GAME / "Modding Stuff" / "source" / "mods" / MOD_ID
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(out, target)
    shutil.rmtree(out.parent, ignore_errors=True)   # 2026-11-21: the temp build filled C: (72 GB of leftovers)
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "merge_shared.py"), str(target)], check=True)
    print(f"{MOD_ID} {version}: {len(files)} specs, name parts {sorted(info['name_parts'])}")


if __name__ == "__main__":
    main()
