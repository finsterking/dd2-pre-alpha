"""Build vintage_g_bt04 into Modding Stuff/output/test_mods/ (vgsim only: every install builds presets from what is in mods/,
so a test set must stay out of it; 2026-11-13). `build_mods.py VERSION --to-mods` builds into mods/ (install time only).
(priority 21; 20 is dzbt10) from sets/g_bt04_soul_strike_against_the_supreme/cards (G-BT04 Generation Stride; for vgsim
testing, not installed). The game must be closed (a running game keeps the mods' assets.lpkg.0 open).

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
MOD_ID = "vintage_g_bt04"
ROW = 172                                  # make_mod.py card_rows.bin row size


def main():
    version = sys.argv[1]
    if "--to-mods" in sys.argv and b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():   # only mods/ files are held open
        sys.exit("Close the game first.")
    files = [str(p) for p in sorted(CARDS.glob("*/*.json"))]
    out = Path(tempfile.mkdtemp(prefix=MOD_ID + "_")) / MOD_ID
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(PIPE / "make_mod.py"), "--id", MOD_ID,
                    "--name", "Vintage G-BT04", "--set", "G-BT04",
                    "--version", version, "--priority", "21", "--out", str(out), "--quiet", *files], check=True)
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
    # Every name-part filter (type 2) in the built rows must be declared here: the loader has no string for an undeclared
    # part and the game crashes on the first such check (0.1.5 lost 284 Seeker, crash in a TD17 fight, 2026-11-06).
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
    known_parts = {}                       # parts other mods / test mods already declare: declared here too (2026-11-13)
    for mj in [*(GAME / "Modding Stuff" / "source" / "mods").glob("*/mod.json"), *(GAME / "Modding Stuff" / "output" / "test_mods").glob("*/mod.json")]:
        if mj.parent.name != MOD_ID:
            known_parts.update(json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {})
    for pid in sorted(used):
        if str(pid) not in info["name_parts"] and str(pid) in known_parts:
            info["name_parts"][str(pid)] = known_parts[str(pid)]
    missing = sorted(p for p in used if str(p) not in info["name_parts"])
    if missing:
        sys.exit(f"{MOD_ID}: name part(s) {missing} are used by the built rows but not declared (new_name_parts.json / EXTRA_PARTS)")
    # 1.8.16 (tester add-on, as G-BT03 1.8.14): declare only the parts the rows use + this set's own new parts; the other G
    # sets' parts declared here made the add-on match them against cards they are not on (BT16/106 vs "Rising")
    own = {str(v) for v in json.loads((HERE / "new_name_parts.json").read_text(encoding="utf-8")).values()}
    info["name_parts"] = {k: v for k, v in info["name_parts"].items() if int(k) in used or k in own}
    info["notes"] = [f"{version}: G-BT04 (ids 31740+N, specials 20860+nn), all rows regulation vintage; checklist in Modding Stuff/sets/g_bt04_soul_strike_against_the_supreme/_data/coverage.md. Built for vgsim only, not installed."]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n")
                                   .encode("utf-8"))
    target = (GAME / "Modding Stuff" / "source" / "mods" / MOD_ID) if "--to-mods" in sys.argv else (GAME / "Modding Stuff" / "output" / "test_mods" / MOD_ID)
    if target.parent.name == "test_mods" and (GAME / "Modding Stuff" / "source" / "mods" / MOD_ID).exists():
        sys.exit(f"{GAME / 'Modding Stuff' / 'source' / 'mods' / MOD_ID} exists: a test build must not sit in mods/ (move it out, or build --to-mods)")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(out, target)
    shutil.rmtree(out.parent, ignore_errors=True)   # 2026-11-21: the temp build filled C: (72 GB of leftovers)
    print(f"{MOD_ID} {version}: {len(files)} specs, name parts {sorted(info['name_parts'])}")


if __name__ == "__main__":
    main()
