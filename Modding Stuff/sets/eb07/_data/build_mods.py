"""Build mods/vintage_eb07_eb08_td12 (priority 14, after vintage_bt12) from sets/eb07/cards: TD12, EB07 and EB08 are one mod.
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
from hand_encodings import EXTRA_PARTS  # noqa: E402

CARDS = HERE.parent / "cards"
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PART_JP = {"Blau": "ブラウ", "Magus": "メイガス", "Asura": "アシュラ"}
MOD_ID = "vintage_eb07_eb08_td12"


def main():
    version = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    files = [str(p) for p in sorted(CARDS.glob("*/*.json"))]
    out = Path(tempfile.mkdtemp(prefix=MOD_ID + "_")) / MOD_ID
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", MOD_ID,
                    "--name", "Vintage TD12 + EB07 + EB08", "--set", "EB08",
                    "--version", version, "--priority", "14", "--out", str(out), "--quiet", *files], check=True)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    parts = {**json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")), **EXTRA_PARTS}
    info["name_parts"] = {str(pid): {"en": en, "jp": PART_JP.get(en, en)} for en, pid in parts.items()}
    info["notes"] = [f"{version}: checklist in Modding Stuff/sets/eb07/_data/coverage.md. Name parts 260+ are this project's."]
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
