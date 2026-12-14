"""Repoint the migration lead's tools from mods/ + modloader/ to Modding Stuff (migration 2026-12-01).

  python -E -X utf8 repoint.py data            dry run: unified diff of the mods/ -> source/mods root swap
  python -E -X utf8 repoint.py data --apply    write it (ONLY at the cut-over, after copy_sources.py copy + check)
  python -E -X utf8 repoint.py engine [--apply]  mods/shared/native/donor_bt10_111 -> engine/src (at the engine freeze)
  add --group sets   the non-G per-set scripts (sets/*/_data, not sets/g_*) instead of my tools (commander 2026-12-01)
  add --group gsets  the G per-set scripts: only at the freeze AND after the card fixer says its builds are idle

source/mods/<id> has the same shape as mods/<id>, so only the root changes. Lines naming "native" (the engine,
loader logs, dinput8_test.dll) are left to the engine step. modloader/cache readers are not touched (separate proposal).
"""
import difflib
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
DATA_FILES = """lookup_card_names.py make_mod_part_jp.py
mod_pipeline/add_cpu_chrono.py mod_pipeline/add_cpu_deck.py mod_pipeline/add_cpu_hao.py mod_pipeline/add_cpu_harvey.py
mod_pipeline/add_cpu_kai_reverse.py mod_pipeline/add_cpu_matt.py mod_pipeline/add_cpu_tristen.py mod_pipeline/add_deck.py
mod_pipeline/add_pack.py mod_pipeline/add_shop_tab.py mod_pipeline/ai_debug.py mod_pipeline/ai_training.py
mod_pipeline/build_ex_fighters.py mod_pipeline/build_fight_badges.py mod_pipeline/build_skins.py
mod_pipeline/build_text_fixes.py mod_pipeline/build_text_icons.py mod_pipeline/check_name_parts.py
mod_pipeline/compare_donor_package.py mod_pipeline/g_ids_free.py mod_pipeline/g_new_parts.py mod_pipeline/make_ai_table.py
mod_pipeline/make_contrib_vintage.py mod_pipeline/make_cpu_art.py mod_pipeline/make_cpu_plate.py
mod_pipeline/make_custom_fighter.py mod_pipeline/make_mod.py mod_pipeline/make_shared_assets.py
mod_pipeline/make_updated_fighters.py mod_pipeline/make_upstream_cpus.py mod_pipeline/merge_shared.py mod_pipeline/own_ai.py
mod_pipeline/patch_fighter_ui.py mod_pipeline/patch_rows.py mod_pipeline/relip_fighters.py
mod_pipeline/remove_custom_fighter.py mod_pipeline/replace_mod_rows.py mod_pipeline/run_set.py mod_pipeline/shop_texts.py
mod_pipeline/splice_card_rows.py mod_pipeline/update_fighters.py mod_pipeline/vintage_cpu_easy.py
re/check_updated_fighters_ai.py switch_port/dd1music.py switch_port/fighters.py vgsim_studio/studio_server.py
deck_import/decklog_import.py super_deck_builder/decklog_import.py make_fighter_deck_sheet.py mod_pipeline/make_ai_cards.py
mod_pipeline/make_tristen_ai.py mod_pipeline/make_upstream_fan_cpus.py re/cpu_deck_check.py switch_port/name_parts.py""".split()
# not here on purpose: vcc/*, switch_port/bake.py, replace_pack_art.py read/write card ART in mods/<set> (pr, dzbt11,
# vintage_*): source/mods keeps no set art, so they follow decision 2 (test_mods) by hand.
ENGINE_FILES = """lane.py make_name_part_english.py make_mod_part_jp.py mod_pipeline/check_name_parts.py
mod_pipeline/gen_legion_ids.py mod_pipeline/make_contrib_vintage.py mod_pipeline/install_engines.py
mod_pipeline/build_engines.ps1 vgsim_studio/studio_server.py""".split()
ROOT = r"(GAME|WORK\.parent|HERE\.parents\[2\]|Path\(__file__\)\.resolve\(\)\.parents\[3\])"
DATA = [  # (pattern, replacement); a line naming native is skipped
    (re.compile(ROOT + r' / (["\'])mods\2(?=[ )\]/.,\r\n])'), r'\1 / \2Modding Stuff\2 / \2source\2 / \2mods\2'),
    (re.compile(r"""GAME / (["'])mods/"""), r"GAME / \1Modding Stuff/source/mods/"),
    (re.compile(r"""GAME\.glob\((["'])mods/"""), r"GAME.glob(\1Modding Stuff/source/mods/"),
    # interim source of the modloader/cache readers (commander 2026-12-01); later: the play-install archive
    (re.compile(r"""(["'])modloader\1 / \1cache\1"""), r"\1Modding Stuff\1 / \1source\1 / \1loader_cache_frozen\1"),
    (re.compile(r"""(["'])modloader/cache/"""), r"\1Modding Stuff/source/loader_cache_frozen/"),
]
LOADER = re.compile(r"""(["'])modloader/native/(dd2_modloader\.cpp|retail_fragment_english_all\.h|card_text_markup\.h)""")
ENGINE = [
    (re.compile(r'(["\'])mods\1 / \1shared\1 / \1native\1 / \1donor_bt10_111\1'),
     r'\1Modding Stuff\1 / \1engine\1 / \1src\1'),
    (re.compile(r"\\mods\\shared\\native\\donor_bt10_111"), r"\\Modding Stuff\\engine\\src"),
    (re.compile(r"(['\"])mods/shared/native/donor_bt10_111"), r"\1Modding Stuff/engine/src"),
]


def swap(line, rules, skip_native):
    if skip_native:  # data pass: the 3 loader reference files now live in engine/loader_ref
        line = LOADER.sub(r"\1Modding Stuff/engine/loader_ref/\2", line)
    if skip_native and "native" in line:
        return line
    for pat, rep in rules:
        line = pat.sub(rep, line)
    return line


def set_files(g):
    """every script of sets/*/_data that names mods or modloader (g: only sets/g_*, else only the others)"""
    for d in sorted((TOOLS.parent / "sets").glob("*/_data")):
        if d.parent.name.startswith("g_") == g:
            for f in sorted(d.rglob("*")):
                if f.suffix in (".py", ".ps1") and "__pycache__" not in f.parts and re.search(rb"mods|modloader", f.read_bytes()):
                    yield f


def main(kind, apply, group):
    rules = DATA if kind == "data" else ENGINE
    if group == "tools":
        paths = [TOOLS / rel for rel in (DATA_FILES if kind == "data" else ENGINE_FILES)]
    else:
        paths = list(set_files(group == "gsets"))
    changed = 0
    for p in paths:
        rel = p.relative_to(TOOLS.parent).as_posix()
        old = p.read_bytes().decode("utf-8")  # keeps CRLF / LF as they are
        new = "".join(swap(l, rules, kind == "data") for l in old.splitlines(keepends=True))
        if new == old:
            if group == "tools":
                print(f"# unchanged: {rel}")
            continue
        changed += 1
        sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True), rel, rel, n=0))
        if apply:
            p.write_bytes(new.encode("utf-8"))
    print(f"# {kind} {group}: {changed} of {len(paths)} files {'written' if apply else 'would change'}")


if __name__ == "__main__":
    assert swap('X = GAME / "mods" / "shared"\n', DATA, True) == 'X = GAME / "Modding Stuff" / "source" / "mods" / "shared"\n'
    assert swap('X = GAME / "mods" / "shared" / "native"\n', DATA, True).count("source") == 0
    assert swap('s = GAME / "modloader/native/dd2_modloader.cpp"\n', DATA, True) == \
        's = GAME / "Modding Stuff/engine/loader_ref/dd2_modloader.cpp"\n'
    grp = sys.argv[sys.argv.index("--group") + 1] if "--group" in sys.argv else "tools"
    assert grp in ("tools", "sets", "gsets"), grp
    main(sys.argv[1], "--apply" in sys.argv, grp)
