"""2026-12-07 (High Flame follow-up side session of g-text-only-2): give the three free-Stride rows their Super filters back and
rebuild their test mods. RUN ONLY AFTER the pack session's 1.8.51-T is packed/installed (it reads output/test_mods/<mod> as handed:
g_bt13 0.1.18 / g_bt09 0.1.27 / g_chb01 0.1.15 with the filter CLEARED for vt126). The rebuilt sets need the engine with gc1.c
install_gc1_free_stride (self-test line = vgsim game_features.FS_CARD_MARK): ship both together, never the rows alone.

    C:/Python314/python.exe -X utf8 stage_free_stride_filters.py          (rows + builds, one at a time, 6 GB cap)
    C:/Python314/python.exe -X utf8 stage_free_stride_filters.py --rows   (rows only)

Super pairs (decoded from sets/*/_data/super_rows.json): 17115#1 / 14776#0 / 14929#0 = replace 2 (name part) value 2 / 163 / 167;
our name parts 2 Overlord, 163 Dudley, 167 Musketeer (same numbers, declared). G-EB03/019 Gaoield #1 (card 26219) is untouched.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
SETS, TEST_MODS, PY = MS / "sets", MS / "output" / "test_mods", r"C:\Python314\python.exe"
ROWS = (("g_bt13_ultimate_stride", "vintage_g_bt13", "cards/kagero/G-BT13_073_doom_bringer_high_flame.json", 1, "super:17115#1", 2, "Overlord"),
        ("g_bt09_divine_dragon_caper", "vintage_g_bt09", "cards/spike_brothers/G-BT09_037_dudley_jetter.json", 0, "super:14776#0", 163, "Dudley"),
        ("g_chb01_try3_next", "vintage_g_chb01", "cards/neo_nectar/G-CHB01_040_amaryllis_musketeer_tatiana.json", 0, "super:14929#0", 167, "Musketeer"))


def rows():
    for set_dir, _mod, rel, idx, src, part, name in ROWS:
        f = SETS / set_dir / rel
        d = json.loads(f.read_text(encoding="utf8"))
        ab = d["abilities"][idx]
        assert ab["from"] == src, (rel, ab["from"])
        ab["set"] = {**ab.get("set", {}), "steps[0].effects[0].replace": 2, "steps[0].effects[0].replace_value": part}
        ab["_note"] = (f"Super mod row {d['code']}#{idx}: RC AUTO at the beginning of your ride phase (9), cost retire this unit, action 312 "
                       f"= player status 168 CanNextStrideWithoutPayingCost until end of turn, filter replace 2 = name part {part} '{name}' "
                       "(the Super's pair). The exe asks 168 with no card (0x140112a30(.., 0xA8, NULL, 1)), so a filtered status never "
                       "matched (user 2026-12-07, G-BT13/073 High Flame: retired, the Stride still cost; filter cleared for vt126); gc1.c "
                       "install_gc1_free_stride passes the striding G unit at the four Stride sites (FS_CARD_MARK), so the pair works")
        ab["_close"] = (f"exact with the engine's free-Stride piece (only a '{name}' G unit's next Stride is free); checked by the tools, "
                        "not seen in game")
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        print("ok", d["code"], f"#{idx}", "replace 2 /", part)


def next_version(mod):
    v = json.loads((TEST_MODS / mod / "mod.json").read_text(encoding="utf8"))["version"]
    a, b, c = (int(x) for x in re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v).groups())
    return f"{a}.{b}.{c + 1}"


def builds():
    failed = []
    for set_dir, mod, *_ in ROWS:
        ver = next_version(mod)
        print(f"=== {set_dir} {ver}", flush=True)
        r = subprocess.run([PY, "-E", "-X", "utf8", str(MS / "tools" / "capped.py"), "--mb", "6144", "--", PY, "-E", "-X", "utf8",
                            str(SETS / set_dir / "_data" / "build_mods.py"), ver])
        if r.returncode:
            failed.append(set_dir)
    print("BUILDS END failed:", failed or "none")
    return 1 if failed else 0


GAOIELD = ("g_eb03_the_galaxy_star_gate", "vintage_g_eb03", "cards/link_joker/G-EB03_019_original_deletor_gaoield.json", 1, "super:17446#1")


def gaoield():
    """G-EB03/019 #1 (pack gate 4, 1.8.51-T: status-filter-dead): its CONT sat on header circle 6 = hand (circle_check 0x140312ca0
    case 6 = position 9), never true for a G unit; circle 24 (circle_hook, 2026-12-07) = face down in the G zone. Then the CONT
    gives 168 with its own card id (26219) and FS_CARD_MARK matches it when Gaoield strides."""
    set_dir, mod, rel, idx, src = GAOIELD
    f = SETS / set_dir / rel
    d = json.loads(f.read_text(encoding="utf8"))
    ab = d["abilities"][idx]
    assert ab["from"] == src, (rel, ab["from"])
    ab["set"] = {**ab.get("set", {}), "circle_count": 1, "circle": 24}
    ab["_note"] = ("Super mod row G-EB03/019#1 (their card 17446): CONT, your VC has a 'Deletor' (part 406) and hand <= 1 -> action 312 = "
                   "player status 168 with filter 1 = this card's id 26219. Header circle 24 (ours, circle_hook: face down in the G "
                   "zone) instead of their circle 6 = hand (a G unit is never there: the CONT never ran). 2026-12-07: the exe asks 168 "
                   "with no card; gc1.c install_gc1_free_stride passes the striding G unit, so only Gaoield's Stride is free")
    ab["_close"] = "exact with the engine's circle 24 + free-Stride pieces (GZ_DOWN_MARK / FS_CARD_MARK); checked by the tools, not seen in game"
    f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("ok", d["code"], f"#{idx}", "circle 24")
    ver = next_version(mod)
    print(f"=== {set_dir} {ver}", flush=True)
    return subprocess.run([PY, "-E", "-X", "utf8", str(MS / "tools" / "capped.py"), "--mb", "6144", "--", PY, "-E", "-X", "utf8",
                           str(SETS / set_dir / "_data" / "build_mods.py"), ver]).returncode


if __name__ == "__main__":
    if "--gaoield" in sys.argv:                   # second round (gate 4): Gaoield's circle + g_eb03 build only
        sys.exit(gaoield())
    rows()
    sys.exit(0 if "--rows" in sys.argv else builds())
