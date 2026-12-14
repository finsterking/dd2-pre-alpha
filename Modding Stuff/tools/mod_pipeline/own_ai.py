"""Own CPU AI: each CPU deck we added gets its own AI file (user, 2026-11-08: "each one should have its own ai none should share
one", "as long as there seperate from the games current ai and can be toggled off").

A mod of its own, mods/own_cpu_ai (no cards, on / off in the launcher). Our CPU decks share AI files: ten of them the generic
AI 0099 (ai_debug.py), Chrono's 247 the retail AI 0098 of recipe 31. With the mod on, each plays on its own number 6000 +
recipe (fight_ai_6NNN.bla + fight_ai_var_6NNN.bla): the same base as before (0099: the ai_debug.py wrapper around retail 0099
and its card table; 0098: the retail files) with only that number's training block (ai_training.patch_block, plan.json keys
"6NNN"). build_presets.py, when the mod is on, writes the decks' AI field (deck_recipe header field 14) in the preset's
tables, serves the files and adds cpu_versions.tsv "ai" lines (the engine's cpuversion.c tells the AI loader they exist).
The game's files and the shared tables are not touched: off = the AI files the decks had before.

python -E -X utf8 own_ai.py build [on|off]     the files + data/own_ai.json + mod.json (on = the AI debug log, as 0099 is now)
python -E -X utf8 own_ai.py status
then quick_install.py --changed own_cpu_ai with the game closed. Check (from tools/): python -E -X utf8 -m vgsim.check_own_ai
(each own file plays fight for fight as the shared one did). After make_ai_table.py or a plan.json change: own_ai.py build.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "donor_modtool")]

BASE = 6000
# recipe: (regulation, the AI file it shares without this mod)
DECKS = {247: ("standard", 98), 248: ("standard", 99), 249: ("standard", 99), 294: ("standard", 99), 295: ("standard", 99),
         170: ("vintage", 99), 173: ("vintage", 99), 290: ("vintage", 99), 291: ("vintage", 99), 293: ("vintage", 99),
         691: ("vintage", 99), 292: ("vintage", 99), 296: ("vintage", 99),     # 292 / 296: Misaki's Minerva / Yggdrasil
         720: ("vintage", 99), 721: ("vintage", 99),      # add_cpu_anime.py: Leon 69
         297: ("vintage", 99),     # Tristen 59 GoldenKnight (vintage G, RP DLC only: addon_fighters.RP_EXTRA)
         722: ("vintage", 99),     # Leon 69 Anger-boil (vintage G, Tristen's pack only: addon_fighters.ADDON_EXTRA)
         # 1.8.41 deck trainer (RP DLC: addon_fighters.RP_EXTRA): Tristen 723-725, Matt 726-729, Hao 730-733
         **{r: ("vintage", 99) for r in range(723, 734)},
         # 2026-12-13 vintage NPCs (notes/ai/vintage_npc_decks_20261213.md): the user's real decks as extra CPU FIGHT decks,
         # Kenji / Kamui / spare decks 734-741, story NPCs 742-755 (story decks 130-146 untouched; addon_fighters.ADDON_EXTRA)
         **{r: ("vintage", 99) for r in range(734, 756)}}
MOD = GAME / "Modding Stuff" / "source" / "mods" / "own_cpu_ai"
OUT = MOD / "resources" / "lua" / "fight_ai"
SHARED_AI = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "lua" / "fight_ai"
EXE_SHA = "e5a4d4bbecd8d403235b90e549beacaa0b1319f716b7398211070985bcf226e1"


def number(recipe: int) -> int:
    return BASE + recipe


def _archive():
    import modtool
    modtool.set_home(tempfile.mkdtemp(prefix="own_ai_"), str(GAME))
    return modtool.Archive(modtool.APP_DIR)


def build(mode="on"):
    import ai_debug
    import ai_training
    arc = _archive()
    plan = ai_training.plan()
    retail99 = arc.read(arc.by_path("lua/fight_ai/fight_ai_0099.bla"))
    if ai_debug.wrapped(retail99, mode, ai_training.patch_block(99, plan)) != (SHARED_AI / "fight_ai_0099.bla").read_bytes():
        raise SystemExit(f"fight_ai_0099.bla is not ai_debug.py {mode} + the plan's block: rebuild 0099 first (or use the "
                         "other mode) so every own file starts from the AI the decks have now")
    OUT.mkdir(parents=True, exist_ok=True)
    files = []
    for recipe, (reg, base) in sorted(DECKS.items()):
        n = number(recipe)
        block = ai_training.patch_block(n, plan)
        if base == 99:
            logic = ai_debug.wrapped(retail99, mode, block)
            var = (SHARED_AI / "fight_ai_var_0099.bla").read_bytes()
        else:
            retail = arc.read(arc.by_path(f"lua/fight_ai/fight_ai_{base:04d}.bla"))
            logic = ai_training.compile_wrapper(retail, n, block) if block else retail
            built = SHARED_AI / f"fight_ai_var_{base:04d}.bla"
            var = built.read_bytes() if built.exists() else arc.read(arc.by_path(f"lua/fight_ai/fight_ai_var_{base:04d}.bla"))
        for name, data in ((f"fight_ai_{n:04d}.bla", logic), (f"fight_ai_var_{n:04d}.bla", var)):
            (OUT / name).write_bytes(data)
            files.append(f"lua/fight_ai/{name}")
        print(f"recipe {recipe} ({reg}): AI {n:04d} = AI {base:04d}'s base + its own block")
    (MOD / "data").mkdir(parents=True, exist_ok=True)
    (MOD / "data" / "own_ai.json").write_text(json.dumps(
        {"about": "Own CPU AI (Modding Stuff/tools/mod_pipeline/own_ai.py): recipe -> its own AI number; base = the AI file "
                  "the recipe uses without this mod.",
         "recipes": {str(r): number(r) for r in sorted(DECKS)},
         "base": {str(r): b for r, (_reg, b) in sorted(DECKS.items())}}, indent=1) + "\n", encoding="utf-8")
    path = MOD / "mod.json"
    info = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {
        "schema": "dd2-set-mod/v1", "id": "own_cpu_ai", "name": "Own CPU AI", "version": "1.0.0", "enabled": True,
        "priority": 46, "requires": ["shared"], "overlay_mode": "additive", "target_exe_sha256": EXE_SHA,
        "description": "Each CPU deck we added plays on its own AI file (6000 + its recipe) with only its own trained "
                       "changes. Off = the AI files the decks shared before (0099 / 0098); the game's own AI is not touched.",
        "content_counts": ["cpu_ai"]}
    info["resource_overrides"] = sorted(files)
    path.write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(files)} files in {OUT}, data/own_ai.json, mod.json")


def status():
    for recipe, (reg, base) in sorted(DECKS.items()):
        n = number(recipe)
        have = all((OUT / f"fight_ai{x}_{n:04d}.bla").exists() for x in ("", "_var"))
        print(f"recipe {recipe} {reg}: own AI {n:04d} ({'files built' if have else 'not built'}), without the mod AI {base:04d}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build(sys.argv[2] if len(sys.argv) > 2 else "on")
    else:
        status()
