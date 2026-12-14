"""Build mods/vintage_bt15 (priority 18, after vintage_eb06_eb09) from sets/bt15/cards and sets/td14/cards (TD14 inside this mod, as TD13 inside vintage_bt13) (BT15, one mod).
The game must be closed (a running game keeps the mods' assets.lpkg.0 open).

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
MOD_ID = "vintage_bt15"


def main():
    version = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    files = [str(p) for folder in (CARDS, HERE.parents[1] / "td14" / "cards") if folder.exists() for p in sorted(folder.glob("*/*.json"))]
    out = Path(tempfile.mkdtemp(prefix=MOD_ID + "_")) / MOD_ID
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", MOD_ID,
                    "--name", "Vintage BT15", "--set", "BT15",
                    "--version", version, "--priority", "18", "--out", str(out), "--quiet", *files], check=True)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    td14 = HERE.parents[1] / "td14" / "_data"            # TD14's parts (284 Seeker) are declared by this mod too
    td14_parts = json.loads((td14 / "new_name_parts.json").read_text(encoding="utf-8")) if (td14 / "new_name_parts.json").exists() else {}
    parts = {**json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")), **td14_parts, **EXTRA_PARTS}
    jp = dict(PART_JP)
    if (td14 / "hand_encodings.py").exists():                 # its PART_JP = {"Seeker": "..."} (not imported: same module name as ours)
        m = re.search(r"PART_JP = (\{.*?\})", (td14 / "hand_encodings.py").read_text(encoding="utf-8"), re.S)
        if m:
            jp.update(json.loads(m.group(1).replace("'", '"')))
    info["name_parts"] = {str(pid): {"en": en, "jp": jp.get(en, en)} for en, pid in parts.items()}
    # Every name-part filter (type 2) in the built rows must be declared here: the loader has no string for an undeclared
    # part and the game crashes on the first such check (0.1.5 lost 284 Seeker, crash in a TD14 fight, 2026-11-06).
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
    info["notes"] = [f"{version}: checklist in Modding Stuff/sets/bt15/_data/coverage.md. Name parts 281+ are this project's."]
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
