"""Build mods/vintage_bt12 (priority 13, after vintage_bt11) from sets/bt12/cards.
The mod declares every mod name part its rows use, also those of the TD10 / TD11 mod (Revenger, Star-vader), so it
works with that mod switched off. Name parts 220+ are this project's; renumber when handing the set to the author.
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
PART_JP = {"Amon": "アモン", "Dungaree": "ダンガリー", "Silver Thorn": "銀の茨", "Vowing": "ヴァウイング",
           "Vowing Sword Dragon": "ヴァウイングソード・ドラゴン", "Blaster Blade Liberator": "ブラスター・ブレード・リベレイター",
           "Blaster Dark Revenger": "ブラスター・ダーク・リベンジャー", "Star-vader": "星輝兵", "Revenger": "撃退者"}
MOD_ID = "vintage_bt12"


def main():
    version = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    files = [str(p) for p in sorted(CARDS.glob("*/*.json"))]
    out = Path(tempfile.mkdtemp(prefix=MOD_ID + "_")) / MOD_ID
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", MOD_ID,
                    "--name", "Vintage BT12 Binding Force of the Black Rings (preview)", "--set", "BT12",
                    "--version", version, "--priority", "13", "--out", str(out), "--quiet", *files], check=True)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    parts = {**json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")), **EXTRA_PARTS}
    info["name_parts"] = {str(pid): {"en": en, "jp": PART_JP.get(en, en)} for en, pid in parts.items()}
    info["notes"] = [f"{version}: PREVIEW for in-game testing (Modding Stuff/sets/bt12/_data/coverage.md). Name parts "
                     "220+ are this project's; renumber when handing the set to the original author."]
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
