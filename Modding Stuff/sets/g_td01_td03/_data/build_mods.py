"""Build mods/vintage_g_td01_td02 + vintage_g_td03 (priority 19, with the other vintage sets) from sets/g_td01_td03/cards (G-TD01 + G-TD02 +
G-TD03, one mod). The game must be closed (a running game keeps the mods' assets.lpkg.0 open).

G units take a retail standard base (make_specs.G_UNIT_BASE), so every card row's regulation (+0x18) and cards.json rule_kind
are set to vintage (2) here, as the 2026-10-30 G test did: engine gunits.c (10.6.126+) treats master type 22 + vintage as a
G deck card.

2026-11-12: built for vgsim only. NOT registered (set_mods.json, launcher, presets, make_ai_table, g_extra_shop) and
merge_shared.py NOT run; see vgdd2-bt14's new-mod checklist at install time.

python -E build_mods.py VERSION
"""
import json
import re
import shutil
import struct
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
ROW = 172                                  # make_mod.py card_rows.bin row size

SPLITS = [
    ("vintage_g_td01_td02", "Vintage G-TD01-02", "G-TD01", "19", ["gear_chronicle", "royal_paladin"],
     "G-TD01..02 (ids 31001-31039, Wave 1), all rows regulation vintage"),
    ("vintage_g_td03", "Vintage G-TD03", "G-TD03", "19", ["neo_nectar"],
     "G-TD03 (ids 31041-31059, Mini-Drop 1), all rows regulation vintage"),
]


def build_one(version, mod_id, mod_name, set_code, priority, dirs, note):
    files = [str(p) for d in dirs for p in sorted((CARDS / d).glob("*.json"))]
    out = Path(tempfile.mkdtemp(prefix=mod_id + "_")) / mod_id
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", mod_id,
                    "--name", mod_name, "--set", set_code,
                    "--version", version, "--priority", priority, "--out", str(out), "--quiet", *files], check=True)
    cards_path = out / "data" / "cards.json"
    cards = json.loads(cards_path.read_text(encoding="utf-8-sig"))
    for card in cards:
        card["rule_kind"] = 2
    cards_path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rows_path = out / "compiled" / "card_rows.bin"
    rows = bytearray(rows_path.read_bytes())
    for at in range(0, len(rows), ROW):
        struct.pack_into("<H", rows, at + 0x18, 2)
    rows_path.write_bytes(rows)
    info = json.loads((out / "mod.json").read_text(encoding="utf-8-sig"))
    parts = {**json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")), **EXTRA_PARTS}
    jp = dict(PART_JP)
    info["name_parts"] = {str(pid): {"en": en, "jp": jp.get(en, en)} for en, pid in parts.items()}
    sys.path.insert(0, str(PIPE.parent / "donor_modtool"))
    import abilities  # noqa: E402
    rows = (out / "compiled" / "ability_rows.bin").read_bytes()
    used = set()
    for k in range(0, len(rows), 7144):
        fields = abilities.decode(rows[k:k + 7144])
        for key, v in fields.items():
            if v & 0xFFFF in (2, 15) and key.split(".")[-1] in ("filter", "filter2", "filter3", "target_filter", "target_filter2", "cond_filter", "cond_filter2", "replace"):
                val = fields.get(key + "_value")
                if isinstance(val, int) and val >= 204:
                    used.add(val)
    known_parts = {}
    for mj in [*(GAME / "Modding Stuff" / "source" / "mods").glob("*/mod.json"), *(GAME / "Modding Stuff" / "output" / "test_mods").glob("*/mod.json")]:
        if mj.parent.name != mod_id:
            known_parts.update(json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {})
    for pid in sorted(used):
        if str(pid) not in info["name_parts"] and str(pid) in known_parts:
            info["name_parts"][str(pid)] = known_parts[str(pid)]
    missing = sorted(p for p in used if str(p) not in info["name_parts"])
    if missing:
        sys.exit(f"{mod_id}: name part(s) {missing} are used by the built rows but not declared (new_name_parts.json / EXTRA_PARTS)")
    info["notes"] = [f"{version}: {note}; checklist in Modding Stuff/sets/g_td01_td03/_data/coverage.md."]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n")
                                   .encode("utf-8"))
    test_target = GAME / "Modding Stuff" / "output" / "test_mods" / mod_id
    test_target.parent.mkdir(parents=True, exist_ok=True)
    if test_target.exists():
        shutil.rmtree(test_target)
    shutil.copytree(out, test_target)
    shutil.rmtree(out.parent, ignore_errors=True)
    # add_shop.py writes deck recipes/shop rows into shared and box art into output/test_mods/<mod_id>/assets.lpkg
    target = GAME / "Modding Stuff" / "source" / "mods" / mod_id
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(test_target, target)
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "add_shop.py"), mod_id], check=True)
    # sync updated assets.lpkg (with deck box art) back to source/mods/<mod_id>
    for fname in ("assets.lpkg", "assets.lpkg.0"):
        shutil.copy2(test_target / fname, target / fname)
    print(f"{mod_id} {version}: {len(files)} specs, name parts {sorted(info['name_parts'])}")


def main():
    version = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    for spec in SPLITS:
        build_one(version, *spec)


if __name__ == "__main__":
    main()
