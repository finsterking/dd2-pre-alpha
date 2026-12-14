"""Build the two vintage mods from sets/bt11/cards (user 2026-10-29: the trial decks as their own mod):
  mods/vintage_bt11      BT11/* specs (priority 12)
  mods/vintage_td10_td11 TD10/* + TD11/* specs (priority 11, between vintage_bt10 and vintage_bt11)
Each mod gets the name parts its own cards use (new_name_parts.json from apply_same_shape.py, split by PART_OWNER),
then merge_shared. Presets are NOT built here (build_presets.py + tools/install_presets.ps1 afterwards).
The game must be closed (a running game keeps the mods' assets.lpkg.0 open).

python -E build_mods.py VERSION [bt11|td ...]      e.g.  build_mods.py 0.1.2
python -E build_mods.py VERSION bt11 --keep-assets   ability/text changes only: keeps the mod's assets.lpkg (pack art)
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
GAME = HERE.parents[3]
PIPE = HERE.parents[2] / "tools" / "mod_pipeline"
PART_JP = {"Celestial": "守護天使", "Seal Dragon": "封竜", "Blockade": "ブロケード", "Star-vader": "星輝兵",
           "Revenger": "撃退者", "Ancient Dragon": "古代竜"}
PART_OWNER = {"Star-vader": "td", "Revenger": "td"}          # every other new part belongs to BT11
MODS = {
    "bt11": {"id": "vintage_bt11", "name": "Vintage BT11 Seal Dragons Unleashed (preview)", "set": "BT11",
             "priority": 12, "prefixes": ("BT11/",)},
    "td": {"id": "vintage_td10_td11", "name": "Vintage TD10 Purgatory Revenger + TD11 Star-vader Invasion (preview)",
           "set": "TD10", "priority": 11, "prefixes": ("TD10/", "TD11/")},
}


def build(key: str, version: str, keep_assets: bool = False) -> None:
    m = MODS[key]
    files = []
    for p in sorted(CARDS.glob("*/*.json")):
        if json.loads(p.read_text(encoding="utf-8"))["code"].startswith(m["prefixes"]):
            files.append(str(p))
    out = Path(tempfile.mkdtemp(prefix=m["id"] + "_")) / m["id"]
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", m["id"], "--name", m["name"],
                    "--set", m["set"], "--version", version, "--priority", str(m["priority"]), "--out", str(out),
                    "--quiet", *files], check=True)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    parts = json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8"))
    info["name_parts"] = {str(pid): {"en": en, "jp": PART_JP.get(en, en)} for en, pid in parts.items()
                          if PART_OWNER.get(en, "bt11") == key}
    info["notes"] = [f"{version}: PREVIEW for in-game testing; abilities not on a game row are text-only placeholders "
                     "(Modding Stuff/notes/sets/bt11_plan_20261029.md). Name parts 214+ are this project's; renumber when "
                     "handing the set to the original author."]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n")
                                   .encode("utf-8"))
    target = GAME / "Modding Stuff" / "source" / "mods" / m["id"]
    if keep_assets:                 # ability / text changes only: the game may hold assets.lpkg (with the shop art
        for f in out.rglob("*"):    # replace_pack_art.py added) open, so everything else is replaced around it
            if f.is_file() and not f.name.startswith("assets.lpkg"):
                (target / f.relative_to(out)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, target / f.relative_to(out))
    else:
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(out, target)
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "merge_shared.py"), str(target)], check=True)
    print(f"{m['id']} {version}: {len(files)} specs, name parts {sorted(info['name_parts'])}")


def main():
    args = [a for a in sys.argv[1:] if a != "--keep-assets"]
    keep = "--keep-assets" in sys.argv
    version, keys = args[0], args[1:] or list(MODS)
    tasklist = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    if "vgdd2.exe" in tasklist and not keep:
        sys.exit("Close the game first.")
    for key in keys:
        build(key, version, keep)


if __name__ == "__main__":
    main()
