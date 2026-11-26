"""Everything for mod DD2_Rp fighters (user's own fighters, mods/dd2_rp_fighters: Matt 58, Tristen 59, Hao 60, Harvey 62), then install. The game must be closed.
Reverse Kai 61 is in the fighters mod since 2026-11-07 (user: "move reverse kai to fighters from rp fighters"): his steps run first, because
this mod's tables start as a copy of the fighters mod's.
slice_art_src -> make_custom_fighter -> plate -> AI table -> standard CPU recipe -> shared assets -> quick_install.
Re-run it after update_fighters.py or any change to the fighters mod's tables: this mod's tables are the fighters mod's plus Matt.

python -E -X utf8 build_rp_fighters.py [--no-install]
"""
import subprocess
import sys
from pathlib import Path

import add_cpu_anime

HERE = Path(__file__).resolve().parent
PY = [sys.executable, "-E", "-X", "utf8"]


def run(*cmd):
    print(">", *cmd, flush=True)
    r = subprocess.run([*PY, *cmd], cwd=HERE)
    if r.returncode:
        raise SystemExit(r.returncode)


FIGHTERS = ["matt", "tristen", "hao", "harvey"]     # 58, 59, 60, 62 (62 needs engine v10.6.70), in number order; all are CPU opponents
IN_FIGHTERS_MOD = ["kai_reverse"]                  # 61 (engine v10.6.60): mods/fighters, a vintage CPU opponent


# 2026-11-16 user: "update the friend rp fighters with more voice lines that they're based on": Matt speaks with EX Katsumi's lines,
# Tristen with EX Leon's (2026-11-23: now ZERO Taiyou Asukawa skin 003); ZERO has both (Katsumi = Other unnamed/201, Leon = 116): their silent lines take ZERO's, and the ZERO
# lines naming a unit become ace ride lines (unit_ride_lines.py OTHER). Hao / Harvey are retail characters' full sets.
BASED_ON = {"matt": "Other unnamed/201", "tristen": "507 Taiyou Asukawa"}   # 2026-11-23 user: Tristen = ZERO Taiyou skin 003 (lines written by apply_zero_vomap.build)
RP_NUMBERS = [("matt", 58), ("tristen", 59), ("hao", 60), ("harvey", 62)]


def rp_voices():
    sys.path.insert(0, str(HERE.parent / "voices"))
    import apply_zero_vomap as zv
    import build_ex_fighters
    for key, zero in BASED_ON.items():
        out = HERE.parents[1] / "sets" / "fighters" / key / "voices" / "DD2"
        print(key, zv.fill(out, zv.ZERO / zero), "empty lines filled from ZERO", zero, flush=True)
    build_ex_fighters.ace_voices(RP_NUMBERS)


def main():
    for key in IN_FIGHTERS_MOD:
        run("slice_art_src.py", key)
        run("make_custom_fighter.py", key)
    run("make_cpu_plate.py")
    run("add_cpu_misaki.py")            # Misaki 57: her vintage row and recipes 173 / 292 / 296 (fighters mod table)
    run("add_cpu_kai_reverse.py")       # his CPU list row is in the fighters mod's table, which this mod copies next
    run("add_cpu_anime.py")             # anime / EX fighters' vintage rows (Leon 69 ...), same table
    for key in FIGHTERS:
        run("slice_art_src.py", key)
    rp_voices()
    run("make_custom_fighter.py", *FIGHTERS)
    import build_ex_fighters
    build_ex_fighters.ace_table("dd2_rp_fighters", RP_NUMBERS)
    run("make_cpu_plate.py", "--rp")
    run("make_ai_table.py", "revengers_fr", "misaki_anime", "matt_greedon", "kai_reverse_chaos", "kai_reverse_vermillion", "harvey_alestiel", "harvey_dungaree", "tristen_silhouette", "hao_shojodoji", "td14",
        "misaki_tsukuyomi", "misaki_minerva", "misaki_yggdrasil", *add_cpu_anime.DECK_KEYS)    # Misaki's three decks (add_cpu_misaki.py), last: earlier rows stay
    run("add_cpu_matt.py")
    run("add_cpu_harvey.py")
    run("add_cpu_tristen.py")
    run("add_cpu_hao.py")
    run("build_text_fixes.py")        # the fighters' common.mbb was just rewritten: the UI text fixes (collab race names) go back on
    run("build_ex_fighters.py", "--no-install")   # its tables are a copy of this mod's: rebuilt, or new CPU rows (Leon 69) never reach the game
    if "--no-install" not in sys.argv:
        run("quick_install.py", "--changed", "shared", "fighters", "dd2_rp_fighters", "ex_fighters")


if __name__ == "__main__":
    main()
