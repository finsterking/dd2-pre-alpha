"""Build every mod-loader preset (one per combination of the toggleable mods) from the mod folders.

    python -I build_presets.py --out DIR [--no-tokens]     build into DIR (proof / staging)
    python -I build_presets.py --out DIR --changed MOD.. --reuse modloader/presets   rebuild only those
    python -I build_presets.py --compare DIR               compare a build with modloader/presets

A preset folder `<name>/cache/` holds what modloader/cache must hold for that selection:
  overrides/  the shared mod's resource files (+ the fighters mod's when it is on); dlc.tbb and
              supply_list.tbb keep only the rows of the enabled card mods (preset_data); the token table
              gets the enabled mods' token rows (apply_token_rows)
  runtime/    card_registry.bin + ability_rows.bin (preset_data), effects.json / keywords.json ("[]"),
              rate_sheets.tbb (empty TBB), donor_v30_retail_*.bin (constant, pinned by the loader)
  runtime.bin (DDM1 v2 index the loader reads) and runtime.json (the same, readable)
Also returns the preset_manifest.json entries. Groups = every mod except 'shared', in priority order.
"""

from __future__ import annotations

import argparse
import hashlib

import json
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import preset_data as pd  # noqa: E402
import apply_token_rows as tokens  # noqa: E402
import make_mod  # noqa: E402

TOKEN_MOD_PATH = "table/fight/fight_token_card_mod.tbb"   # read by the engine in place of fight_token_card.tbb
CHOICE_TBB = "table/fight/fight_ability_select.tbb"
CHOICE_MOD_TBB = "table/fight/fight_ability_select_mod.tbb"   # engine 10.6.194 fight_tables.c reads these instead, while
CHOICE_MOD_MBB = "table/fight/fight_ability_select_mod.mbb"   # runtime/CHOICE_MARKER exists
CHOICE_MARKER = "choice_tables.txt"

GAME = pd.GAME
LOADER = GAME / "modloader"
CONSTANT_RUNTIME = ("donor_v30_retail_additions.bin", "donor_v30_retail_replacements.bin")
EMPTY_TBB = bytes.fromhex("54424231100000000000000010000000")   # "TBB1", header 0x10, 0 sections
# The loader reads overrides in this order (shared mod, then fighters mod); generated tables follow.
SHARED_ORDER = [
    "ui/common/cardtxticon/cardtxticon.gtx", "ui/common/cardtxticon/cardtxticon.tpc",
    "ui/common/icon/icon.gtx", "ui/common/icon/icon.tpc",   # + Buddyfight flag / emblems, sprites 199-202 (engine 10.6.165 collabnat.c);
                                                             # always the PAIR (a lone icon.tpc hung the title screen, 2026-11-07)
    "ui/menu/mainmenu/mainmenu.gtx", "ui/menu/mainmenu/mainmenu.tpc",   # main menu REPLAY row label (donor 3.1, mainrow.c)
    "ui/fight/fight.gtx", "ui/fight/fight.tpc",  # unit / world badges (donor 1.1.10: mpbadge.c, worldbadge.c)
    "ui/title/title.gtx", "ui/title/title.tpc",  # SAVE SLOTS title row label (donor DZ-BT12.1.3: saveslots.c, build_fight_badges.py)
    "shader/kira_tex.tpc",  # + Dear Days 1 foil pages (donor DZ-LBT02.2.0 dd1foil.c; the 10 retail pages stay first)
    "table/common/deck_recipe/deck_recipe_standard.tbb", "table/common/deck_recipe/deck_recipe_vintage.tbb",
    "table/shop/pack/pack_list.tbb", "table/shop/shop_buy.tbb", "table/common/supply/supply_list.tbb",
    "table/common/supply/supply_list.mbb", "language/en/table/common/supply/supply_list.mbb",
    "table/shop/pack/rate/DZ-BT09/rate_DZ_BT09.tbb", "table/shop/pack/rate/BT10/rate_BT10.tbb",
    "table/shop/pack/rate/DZ-BT10/rate_DZ_BT10.tbb", "table/shop/pack/rate/DZ-BT11/rate_DZ_BT11.tbb", "table/shop/pack/rate/DZ-BT12/rate_DZ_BT12.tbb", "table/shop/pack/rate/BT11/rate_BT11.tbb", "table/shop/pack/rate/BT12/rate_BT12.tbb", "table/shop/pack/rate/EB07/rate_EB07.tbb", "table/shop/pack/rate/EB08/rate_EB08.tbb", "table/shop/pack/rate/BT13/rate_BT13.tbb", "table/shop/pack/rate/BT14/rate_BT14.tbb", "table/shop/pack/rate/EB06/rate_EB06.tbb", "table/shop/pack/rate/EB09/rate_EB09.tbb", "table/shop/pack/rate/FC02/rate_FC02.tbb", "table/shop/pack/rate/BT16/rate_BT16.tbb", "table/shop/pack/rate/EB10/rate_EB10.tbb", "table/shop/pack/rate/EB11/rate_EB11.tbb", "table/shop/pack/rate/EB12/rate_EB12.tbb", "table/shop/pack/rate/BT17/rate_BT17.tbb", "table/shop/pack/rate/G-BT01/rate_G_BT01.tbb", "table/shop/pack/rate/G-EB01/rate_G_EB01.tbb", "table/shop/pack/rate/G-BT02/rate_G_BT02.tbb", "table/shop/pack/rate/BT15/rate_BT15.tbb", "table/shop/pack/rate/DZ-LBT02/rate_DZ_LBT02.tbb",
    "lua/fight_ai/fight_ai_var_0099.bla",  # generic CPU AI's card table + added decks (make_ai_table.py)
    "lua/fight_ai/fight_ai_0099.bla",      # generic CPU AI: retail, or with logging (ai_debug.py)
    "table/fight/fight_ability_select.tbb",
    "table/fight/fight_ability_select.mbb", "language/en/table/fight/fight_ability_select.mbb",
    "table/common/dlc/dlc.tbb", "language/en/table/common/keyassign/keyassign.mbb",
    "language/en/table/fight/fight_common_msg.mbb", "language/en/table/menu/tutorial/tutorial.mbb",
    "language/en/table/menu/fight_menu/fight_room.mbb", "table/menu/fight_menu/fight_room.mbb",   # Private Hands label (donor 11.2.3)
    "language/zhch/table/menu/fight_menu/fight_room.mbb", "language/zhtw/table/menu/fight_menu/fight_room.mbb",
    "table/common/ng_word/ng_word.mbb",
    "table/menu/deck_menu/deck_menu.tbb",   # deck builder G unit rows: Mujinlord / Ogma (donor DZ-BT12.0.1, add_dzbt12_0_1_cards.py)
    "language/en/table/common/ng_word/ng_word.mbb", "language/zhch/table/common/ng_word/ng_word.mbb",
    "language/zhtw/table/common/ng_word/ng_word.mbb",
]
# the trained CPU AI (ai_training.py, notes/ai/ai_training_20261107.md): one override per retail AI file it wrote
_AI_TRAINING = HERE / "ai_training_files.json"
if _AI_TRAINING.exists():
    SHARED_ORDER += [f"lua/fight_ai/{name}" for name in json.loads(_AI_TRAINING.read_text(encoding="utf-8"))]
FIGHTERS_ORDER = [
    "table/common/sound/snddata_win.tbb", "table/fight/fight_voice/fight_voice.tbb",
    "table/menu/fighters_note/fighters_note.tbb", "table/achievement/achievement.tbb",
    "table/common/chara_color/chara_color.tbb", "table/common/common.mbb",
    "language/en/table/common/common.mbb", "language/zhch/table/common/common.mbb",
    "language/zhtw/table/common/common.mbb",
    "table/fight/fight_cardlink/fight_cardlink.tbb",   # unit ride lines: ex_fighters' UniqueVoice rows (unit_ride_lines.py)
    "ui/menu/fightmenu/fightmenu.gtx", "ui/menu/fightmenu/fightmenu.tpc",  # CPU list plate faces of fan fighters (make_cpu_plate.py)
]


import shop_texts  # noqa: E402
SHOP_TEXT_FILES = {rel: lang for lang, rel in shop_texts.FILES.items()}


FIGHTER_CHAIN = ("ex_fighters", "dd2_rp_fighters", "fighters")   # each one's tables = the next one's plus its fighters (make_custom_fighter.CHAIN)


def fighter_tables(on) -> str:
    """The fighter mod whose tables a selection uses: the last of the chain that is on."""
    return next(m for m in FIGHTER_CHAIN if m in on)


def groups() -> list[str]:
    mods = [p.parent.name for p in pd.MODS.glob("*/mod.json") if p.parent.name != "shared"]
    return sorted(mods, key=lambda m: pd.mod_info(m).get("priority", 0))


PRESET_NAME_MAX = 200     # a folder name may be 255 characters at most (20 mods with "vintage_" spelled out reached 269, 2026-11-08)


def preset_name(selection: list[str]) -> str:
    name = "__".join(selection) or "all_off"
    # too long for a folder name: "vintage_" -> "v_" (modloader/Launch-Set-Mods.ps1 Get-PresetName and tools/install_presets.ps1 do the same)
    name = name.replace("vintage_", "v_") if len(name) > PRESET_NAME_MAX else name
    # still over 255 (27 mods with G-TD01-03, 2026-11-12): "mix_" + the first 16 hex of the name's SHA-1 (UTF-8); the
    # manifest record's "selection" says which mods it holds. Names up to 255 stay as they were.
    return "mix_" + hashlib.sha1(name.encode("utf-8")).hexdigest()[:16] if len(name) > 255 else name


def write_json(path: Path, data) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))


def runtime_bin(resources, assets, header_counts) -> bytes:
    ability_count, pending, cards = header_counts

    def s(value: str) -> bytes:
        data = value.encode("utf-8")
        return struct.pack("<I", len(data)) + data
    head = b"DDM1" + struct.pack("<11I", 2, len(resources), len(assets), pd.ABILITY_ROW, ability_count,
                                 pending, cards, 0, 111, 118, 0) + bytes.fromhex(pd.EXE_SHA)
    body = b"".join(s(logical) + s("modloader/cache/" + file) for logical, file in sorted(resources))   # by path
    body += b"".join(s(a) for a in assets)
    body += b"".join(s("modloader/cache/runtime/" + f) for f in
                     ("card_registry.bin", "ability_rows.bin", "effects.json", "keywords.json"))
    return head + body


def pending_abilities(selection) -> list[dict]:
    """Abilities that use engine-extension values (the donor's engine_features), run by the donor engine."""
    from donor_build import modtool  # noqa: E402 (lazy: needs the donor modtool and PIL)
    import abilities  # donor_modtool, on the path once donor_build is imported
    out = {}
    for mod_id in pd.card_mods(selection):
        data = (pd.MODS / mod_id / "compiled" / "ability_rows.bin").read_bytes()
        for k in range(0, len(data), pd.ABILITY_ROW):
            row = data[k:k + pd.ABILITY_ROW]
            if modtool.engine_features(row):
                out.setdefault(struct.unpack_from("<I", row, 0)[0], []).append(abilities.get(row, "index"))
    return [{"card_id": cid, "ability_indexes": idx} for cid, idx in sorted(out.items())]


def build_preset(selection: list[str], out: Path, retail_tokens: bytes | None) -> dict:
    cache = out / preset_name(selection) / "cache"
    if cache.exists():
        shutil.rmtree(cache)
    (cache / "runtime").mkdir(parents=True)
    on = set(selection)
    sources = [(pd.SHARED, SHARED_ORDER)]
    if "fighters" in on:      # dd2_rp_fighters' tables are the fighters mod's plus its fighters (make_custom_fighter.py)
        sources.append((pd.MODS / fighter_tables(on) / "resources", FIGHTERS_ORDER))
    generated = {"table/common/dlc/dlc.tbb": pd.dlc_table(selection),
                 "table/common/supply/supply_list.tbb": pd.supply_table(selection),
                 "table/shop/shop_buy.tbb": pd.shop_buy_table(selection)}
    versions_tsv = None
    if pd.UPDATED in on:      # Updated_Fighters: versions of CPU fighters (decks, CPU list rows, their AI files, the engine's list)
        generated["table/common/deck_recipe/deck_recipe_standard.tbb"] = pd.updated_recipe_table(selection, 1)
        generated["table/common/deck_recipe/deck_recipe_vintage.tbb"] = pd.updated_recipe_table(selection, 2)
        if "fighters" in on:
            base_ach = (pd.MODS / fighter_tables(on) / "resources" / pd.ACHIEVEMENT).read_bytes()
        else:
            base_ach = tokens.dl.Archive(GAME).by_path(pd.ACHIEVEMENT)
        generated[pd.ACHIEVEMENT] = pd.updated_achievement_table(selection, base_ach)
        versions_tsv = pd.updated_versions_tsv(selection, base_ach)
        sources.append((pd.MODS / pd.UPDATED / "resources",
                        pd.updated_resources() + ([] if "fighters" in on else [pd.ACHIEVEMENT])))
    if pd.OWN_AI in on:       # Own CPU AI (own_ai.py, no cards): our CPU decks each on their own AI file 6000 + recipe; off =
        for rel in ("table/common/deck_recipe/deck_recipe_standard.tbb",   # the shared AI files they had (the tables untouched)
                    "table/common/deck_recipe/deck_recipe_vintage.tbb"):
            generated[rel] = pd.own_ai_recipe_table(generated[rel] if rel in generated else (pd.SHARED / rel).read_bytes())
        versions_tsv = (versions_tsv or b"") + pd.own_ai_tsv()     # the engine's "these AI files exist" list
        sources.append((pd.MODS / pd.OWN_AI / "resources", pd.own_ai_resources()))
    resources = []
    for root, order in sources:
        for logical in order:
            target = cache / "overrides" / logical
            target.parent.mkdir(parents=True, exist_ok=True)
            if logical in generated:
                target.write_bytes(generated[logical])
            elif logical in SHOP_TEXT_FILES:    # our packs' / trial decks' texts in the game's style (shop_texts.py)
                target.write_bytes(shop_texts.apply((root / logical).read_bytes(), SHOP_TEXT_FILES[logical]))
            else:
                shutil.copyfile(root / logical, target)
            resources.append((logical, "overrides/" + logical))
    registry, ability_rows = pd.build(selection)
    ids = {struct.unpack_from("<I", r.metadata, 0)[0] for r in pd.reg.decode_registry(registry).records}
    codes = {pd.reg.card_number(r.metadata) for r in pd.reg.decode_registry(registry).records}
    rt = cache / "runtime"
    token_assets = []
    if retail_tokens is not None:
        entries = [(row, entry) for need, row, entry in tokens.TOKENS if need(ids, codes)]
        table = tokens.token_table(retail_tokens, entries) if entries else retail_tokens
        if entries:
            target = cache / "overrides" / tokens.LOGICAL
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(table)
            resources.append((tokens.LOGICAL, tokens.FILE))
        # The fight loads fight_token_card.tbb with the game's table loader (0x1402bbc50, archives only), so the
        # override above never reaches it (DZ-BT12 Queen's Fort, 2026-10-29). The engine (fight_tables.c) reads
        # TOKEN_MOD_PATH instead whenever this package exists; every preset has one (the retail table if no tokens).
        rel = TOKEN_MOD_PATH.lower()
        entries_ = [(*make_mod.path_hash(rel), rel, table)]
        # The choice table + labels go the same way (user 2026-11-17: no mod "choose one" ever had buttons; engine log: the
        # fight's choice table had the archive's 138 rows): their _mod copies here, the labels under every language path
        # (a path missing from the archives crashes the flattener), and the marker the engine (fight_tables.c) checks.
        ov = cache / "overrides"
        jp_mbb, en_mbb = ov / "table/fight/fight_ability_select.mbb", ov / "language/en/table/fight/fight_ability_select.mbb"
        if (ov / CHOICE_TBB).exists() and jp_mbb.exists():
            labels_en = (en_mbb if en_mbb.exists() else jp_mbb).read_bytes()
            for p, data in ((CHOICE_MOD_TBB, (ov / CHOICE_TBB).read_bytes()), (CHOICE_MOD_MBB, jp_mbb.read_bytes()),
                            *((f"language/{lang}/{CHOICE_MOD_MBB}", labels_en) for lang in ("en", "zhch", "zhtw"))):
                entries_.append((*make_mod.path_hash(p), p, data))
            (rt / CHOICE_MARKER).write_bytes(b"choice tables in tokens/assets.lpkg\r\n")
        else:
            (rt / CHOICE_MARKER).unlink(missing_ok=True)
        make_mod.write_assets(rt / "tokens", entries_)
        token_assets = ["modloader/cache/runtime/tokens/assets.lpkg"]
    (rt / "card_registry.bin").write_bytes(registry)
    (rt / "ability_rows.bin").write_bytes(ability_rows)
    (rt / "effects.json").write_bytes(b"[]\r\n")
    (rt / "keywords.json").write_bytes(b"[]\r\n")
    (rt / "rate_sheets.tbb").write_bytes(EMPTY_TBB)
    if versions_tsv:
        (rt / "cpu_versions.tsv").write_bytes(versions_tsv)    # read by the engine (cpuversion.c) at start-up
    # the icon.tpc with the vintage nation flags (build_text_icons.py): for the engine's deck list tabs only (deckfilter.c
    # 10.6.90). Never a resource override: served to the game as ui/common/icon/icon.tpc it hung the title screen (2026-11-07)
    flags = pd.MODS / "shared" / "data" / "vintage_flags.tpc"
    if flags.exists():
        shutil.copyfile(flags, rt / "vintage_flags.tpc")
    # the online lobby tag the engine writes into the exe (lobbytag.c 10.6.96): mods/shared/data/lobby_tag.txt = the author's
    # dd2fan.NN so our players meet theirs (user 2026-11-08); without the file the engine hashes the preset (dd2m.XXXX)
    tag = pd.MODS / "shared" / "data" / "lobby_tag.txt"
    if tag.exists():
        shutil.copyfile(tag, rt / "lobby_tag.txt")
    for name in CONSTANT_RUNTIME:
        shutil.copyfile(LOADER / "presets" / "all_off" / "cache" / "runtime" / name, rt / name)
    # name parts above the donor's (204+) that the loader adds to the game's table (mod.json "name_parts")
    parts = {int(k): v["en"] for m in pd.card_mods(selection) for k, v in pd.mod_info(m).get("name_parts", {}).items()}
    if parts:
        (rt / "name_parts.tsv").write_bytes("".join(f"{k}\t{v}\r\n" for k, v in sorted(parts.items())).encode("utf-8"))
    # shared first: the shop rate files (make_shared_assets.py), which the game's table loader reads from archives only
    asset_mods = [m for m in ["shared"] + sorted(on, key=lambda m: pd.mod_info(m).get("priority", 0))
                  if (pd.MODS / m / "assets.lpkg").exists()]
    # fighter skins (build_skins.py): the chosen outfit of each skinned ex_fighters number, one small package each; the launcher
    # copies another outfit over it. Not a mod (no mod.json): mounted whenever ex_fighters is on and they exist
    skins = sorted(p.parent.relative_to(pd.MODS.parent).as_posix() for p in (pd.MODS / "skins").glob("active/*/assets.lpkg")) \
        if "ex_fighters" in on else []
    # the in-game outfits (engine skins.c): one package at skins/<outfit>/<path>, its rows for the engine in runtime/skins.tsv
    if "ex_fighters" in on and (pd.MODS / "skins" / "reverse" / "assets.lpkg").exists() and (pd.MODS / "skins" / "skins.tsv").exists():
        skins.append("mods/skins/reverse")
        shutil.copyfile(pd.MODS / "skins" / "skins.tsv", rt / "skins.tsv")
    # build_skins leaves assets.lpkg.skins (the stripped index) until install swaps it in
    if "ex_fighters" in on and not skins and (pd.MODS / "skins" / "skins.json").exists() \
            and not (pd.MODS / "ex_fighters" / "assets.lpkg.skins").exists():
        raise SystemExit("mods/ex_fighters has the skinned art stripped but mods/skins/active is empty: run build_skins.py install")
    assets = token_assets + [f"mods/{m}/assets.lpkg" for m in asset_mods] + [f"{s}/assets.lpkg" for s in skins]
    pending = pending_abilities(selection)
    cards = [c for m in pd.card_mods(selection) for c in pd.mod_cards(m)]
    ability_count = len(ability_rows) // pd.ABILITY_ROW
    rbin = runtime_bin(resources, assets, (ability_count, len(pending), len(cards)))
    (cache / "runtime.bin").write_bytes(rbin)
    mods = [{"id": "shared", **{k: pd.mod_info("shared")[k] for k in ("version", "priority")}}]
    mods += [{"id": m, "version": pd.mod_info(m)["version"], "priority": pd.mod_info(m)["priority"]}
             for m in sorted(on, key=lambda m: pd.mod_info(m).get("priority", 0))]
    meta = {
        "schema": "dd2-runtime-cache/v1",
        "target_exe_sha256": pd.EXE_SHA,
        "mods": mods,
        "resources": dict(resources),
        "asset_packages": [{"mod": "tokens", "index": a, "payload": a + ".0", "loose_assets_present": False,
                            "status": "ready"} for a in token_assets] +
                          [{"mod": m, "index": f"mods/{m}/assets.lpkg", "payload": f"mods/{m}/assets.lpkg.0",
                            "loose_assets_present": False, "status": "ready"} for m in asset_mods] +
                          [{"mod": "skins", "index": f"{s}/assets.lpkg", "payload": f"{s}/assets.lpkg.0",
                            "loose_assets_present": False, "status": "ready"} for s in skins],
        "card_registry": {"file": "runtime/card_registry.bin", "format": "DCR1", "count": len(cards)},
        "ability_rows": {"file": "runtime/ability_rows.bin", "row_size": pd.ABILITY_ROW, "count": ability_count},
        "effects": {"file": "runtime/effects.json", "count": 0},
        "keywords": {"file": "runtime/keywords.json", "count": 0},
        "pending_effect_cards": [p["card_id"] for p in pending],
        "pending_effect_abilities": pending,
        "template_cards": {str(c["card_id"]): c["template_card_id"] for c in sorted(cards, key=lambda c: c["card_id"])},
        "virtual_enum_compatibility": {"series": {}, "race": {},
                                       "warning": "fallback map active until enum display/bounds hooks ship"},
        "virtual_rate_sheets": {"file": "runtime/rate_sheets.tbb", "first_logical_sheet": 112, "count": 0},
        "pack_patch": {"new_pack_count": 0, "preview_cards_by_pack": [], "rate_max_logical_sheet": 111,
                       "all_sheet_max": 118, "message_descriptor_shift": 0},
        "donor_engine_variant": "fighters" if "fighters" in on else "core",
    }
    write_json(cache / "runtime.json", meta)
    return {
        "selection": selection,
        "cards": len(cards),
        "abilities": ability_count,
        "card_registry_sha256": pd.sha(registry),
        "ability_rows_sha256": pd.sha(ability_rows),
        "runtime_sha256": pd.sha(rbin),
        "resources": len(resources),
        "assets": len(assets),
        "engine_variant": meta["donor_engine_variant"],
    }


def all_selections(group_list):
    """Every combination, in binary counting order with the last group as the lowest bit
    (all_off, fighters, pr, pr__fighters, customs, ...), as the manifest and loader table list them."""
    n = len(group_list)
    needs = {g: [r for r in pd.mod_info(g).get("requires", []) if r != "shared"] for g in group_list}
    for mask in range(2 ** n):
        sel = [g for j, g in enumerate(group_list) if mask >> (n - 1 - j) & 1]
        if any(r not in sel for g in sel for r in needs[g]):
            continue                 # a fighter mod without the mods its tables stand on (dd2_rp_fighters: fighters; ex_fighters: both)
        yield sel


def build_all(out: Path, with_tokens: bool = True, changed: list[str] | None = None,
              reuse: Path | None = None) -> dict:
    """changed + reuse: only the presets with one of the `changed` mods on are built; the others are copied from
    `reuse` (an installed presets folder, its manifest one folder up) -- valid only while nothing else changed."""
    retail = tokens.dl.Archive(GAME).by_path(tokens.LOGICAL) if with_tokens else None
    old = json.loads((reuse.parent / "preset_manifest.json").read_text(encoding="utf-8")) if reuse else {}
    manifest = {}
    for selection in all_selections(groups()):
        name = preset_name(selection)
        if changed and not set(changed) & set(selection) and name in old and (reuse / name).is_dir():
            if (out / name).exists():
                shutil.rmtree(out / name)
            shutil.copytree(reuse / name, out / name)
            manifest[name] = old[name]
            continue
        manifest[name] = build_preset(selection, out, retail)
    if not pins_unique(manifest):
        raise SystemExit("two presets have the same card and ability counts: the loader could not tell them apart")
    return manifest


def pins_unique(manifest: dict) -> bool:
    """The loader takes the first pin with the preset's card and ability counts and checks the hashes. Two presets may share
    counts only with the same card data (a mod without cards on or off, e.g. Updated_Fighters): then they share one pin."""
    seen = {}
    for e in manifest.values():
        if e["engine_variant"] == "core":
            pin = (e["card_registry_sha256"], e["ability_rows_sha256"])
            if seen.setdefault((e["cards"], e["abilities"]), pin) != pin:
                return False
    return True


def loader_header(manifest: dict) -> str:
    core, seen = [], set()
    for n, e in manifest.items():           # one pin per card data (presets that differ only in a cardless mod share it)
        if e["engine_variant"] == "core" and (e["cards"], e["abilities"]) not in seen:
            seen.add((e["cards"], e["abilities"]))
            core.append((n, e))
    lines = ["#pragma once", "#include <array>", "#include <cstdint>", "#include <string_view>",
             "struct DonorBT1011Preset {", "    std::uint32_t cards;", "    std::uint32_t abilities;",
             "    std::string_view registry_sha256;", "    std::string_view abilities_sha256;", "};",
             f"constexpr std::array<DonorBT1011Preset, {len(core)}> kDonorBT1011Presets{{{{"]
    for name, e in core:
        lines.append(f'    {{{e["cards"]}, {e["abilities"]}, "{e["card_registry_sha256"]}", '
                     f'"{e["ability_rows_sha256"]}"}}, // {name}')
    lines.append("}};")
    return "\r\n".join(lines) + "\r\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--out", type=Path)
    p.add_argument("--no-tokens", action="store_true")
    p.add_argument("--changed", nargs="+", help="rebuild only the presets with these mods on ...")
    p.add_argument("--reuse", type=Path, help="... and copy the others from this presets folder (modloader/presets)")
    args = p.parse_args()
    if not args.out:
        raise SystemExit("--out DIR is required")
    if bool(args.changed) != bool(args.reuse):
        raise SystemExit("--changed and --reuse go together")
    manifest = build_all(args.out, not args.no_tokens, args.changed, args.reuse)
    write_json(args.out / "preset_manifest.json", manifest)
    (args.out / "donor_bt10_111_presets.h").write_bytes(loader_header(manifest).encode("ascii"))
    print(f"{len(manifest)} presets in {args.out}")


if __name__ == "__main__":
    main()
