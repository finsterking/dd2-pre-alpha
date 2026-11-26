"""Card registry + ability rows of a mod-loader preset, built from the mod folders.

A preset (one combination of card mods) gives the loader runtime/card_registry.bin (DCR1: each card's
172-byte master row + 9 texts: name, reading, flavor, illustrator, abilities 1-5) and
runtime/ability_rows.bin (the mods' compiled 7144-byte rows, sorted by card id, stable). Ability texts are
the mods' readable markup, wrapped with dd2_card_text.normalize_ability_text (the loader converts the
markup to game codes at load); an empty text (flavor, ability) is stored as null.
"""

from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

import dd2_card_registry as reg
import dd2_card_text as cardtext

GAME = Path(__file__).resolve().parents[3]
MODS = GAME / "mods"
EXE_SHA = "e5a4d4bbecd8d403235b90e549beacaa0b1319f716b7398211070985bcf226e1"
ROW = 0xAC
ABILITY_ROW = 7144


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def mod_info(mod_id: str) -> dict:
    return load_json(MODS / mod_id / "mod.json")


def card_mods(selection: list[str]) -> list[str]:
    """The selected mods that carry cards, in priority order."""
    mods = [m for m in selection if (MODS / m / "compiled" / "card_rows.bin").exists()]
    return sorted(mods, key=lambda m: mod_info(m).get("priority", 0))


def registry_records(mod_id: str) -> list[reg.RegistryRecord]:
    rows = (MODS / mod_id / "compiled" / "card_rows.bin").read_bytes()
    by_id = {struct.unpack_from("<I", rows, k)[0]: rows[k:k + ROW] for k in range(0, len(rows), ROW)}
    out = []
    for card in load_json(MODS / mod_id / "data" / "cards.json"):
        en = card["text"]["en"]
        abilities = [cardtext.normalize_ability_text(a) if a else None for a in en.get("abilities") or []]
        abilities += [None] * (5 - len(abilities))
        texts = tuple(t or None for t in (en["name"], en["reading"], en["flavor"], en["illustrator"], *abilities[:5]))
        out.append(reg.RegistryRecord(by_id[card["card_id"]], texts))
    return out


def build(selection: list[str]) -> tuple[bytes, bytes]:
    """(card_registry.bin, ability_rows.bin) for the selected mods."""
    records, rows = [], []
    for mod_id in card_mods(selection):
        records += registry_records(mod_id)
        data = (MODS / mod_id / "compiled" / "ability_rows.bin").read_bytes()
        rows += [data[k:k + ABILITY_ROW] for k in range(0, len(data), ABILITY_ROW)]
    rows.sort(key=lambda row: struct.unpack_from("<I", row, 0)[0])   # by card id, stable
    return reg.encode_registry(records, EXE_SHA), b"".join(rows)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---- override tables that depend on the selected card mods -----------------------------------------
# The shared mod's resources hold the full versions (every card mod on); a preset keeps the game's own
# rows plus the rows of its enabled mods.
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "donor_modtool"))
import tbb  # noqa: E402

SHARED = MODS / "shared" / "resources"


def mod_cards(mod_id: str) -> list[dict]:
    path = MODS / mod_id / "data" / "cards.json"
    return load_json(path) if path.exists() else []


def all_card_mods() -> list[str]:
    return sorted(p.parent.parent.name for p in MODS.glob("*/compiled/card_rows.bin"))


def owner_of_set(code: str) -> str | None:
    """Card mod owning a pack tile / trial deck code: the mod with cards numbered '<code>/...'.
    CUSTOM (the fan sets tile) belongs to the mod holding D-IB01."""
    code = "D-IB01" if code == "CUSTOM" else code
    for mod_id in all_card_mods():
        if any(c["card_number"].startswith(code + "/") for c in mod_cards(mod_id)):
            return mod_id
    return None


def shop_buy_table(selection: list[str]) -> bytes:
    """shop_buy.tbb with the trial decks (section 1) of mods that are off removed. The shop pairs row i of
    supply_list section 1 with row i of shop_buy section 1 (0x1400417f0), so a deck dropped from supply_list only
    (supply_table) shifted every later deck onto the wrong price / recipe (2026-10-29, found adding TD10/TD11)."""
    t = tbb.Tbb((SHARED / "table/shop/shop_buy.tbb").read_bytes())
    s = tbb.Tbb((SHARED / "table/common/supply/supply_list.tbb").read_bytes())
    on = set(selection)
    off_index = set()
    for r in s.sections[1].rows:
        owner = owner_of_set(bytes(r[:32]).split(b"\0")[0].decode("ascii"))
        if owner is not None and owner not in on:
            off_index.add(struct.unpack_from("<H", r, 32)[0])
    t.sections[1].rows = [r for r in t.sections[1].rows if struct.unpack_from("<I", r, 0)[0] not in off_index]
    return t.build()


def dlc_table(selection: list[str]) -> bytes:
    t = tbb.Tbb((SHARED / "table/common/dlc/dlc.tbb").read_bytes())
    mod_ids = {c["card_id"]: m for m in all_card_mods() for c in mod_cards(m)}
    on = set(selection)
    rows = t.sections[0].rows
    t.sections[0].rows = [r for r in rows if mod_ids.get(struct.unpack_from("<I", r, 4)[0], None) in (None, *on)]
    return t.build()


UPDATED = "updated_fighters"     # Updated_Fighters (make_updated_fighters.py): no cards, only CPU decks and their AI files


ACHIEVEMENT = "table/achievement/achievement.tbb"


def _updated(name: str) -> dict:
    return load_json(MODS / UPDATED / "data" / name)


def updated_recipe_table(selection: list[str], regulation: int) -> bytes:
    """deck_recipe_standard / _vintage.tbb with the Updated_Fighters versions' decks appended (data/recipes.json,
    make_updated_fighters.py). A version whose cards need a card mod that is off is left out (its fighter keeps one version)."""
    name = "deck_recipe_standard.tbb" if regulation == 1 else "deck_recipe_vintage.tbb"
    t = tbb.Tbb((SHARED / "table/common/deck_recipe" / name).read_bytes())
    on = set(selection)
    for rid, deck in _updated("recipes.json")["recipes"].items():
        if deck["regulation"] != regulation or not set(deck["needs"]) <= on:
            continue
        ids = [struct.unpack_from("<H", r)[0] for r in t.sections[0].rows]
        cards = tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck["cards"]])
        if int(rid) in ids:
            k = ids.index(int(rid))
            t.sections[0].rows[k] = struct.pack("<18H", *deck["header"])
            t.sections[k + 1] = cards
        else:
            t.sections[0].rows.append(struct.pack("<18H", *deck["header"]))
            t.sections.insert(len(t.sections[0].rows), cards)
    return t.build()


def updated_achievement_table(selection: list[str], base: bytes) -> bytes:
    """The CPU list (achievement.tbb section 1) with the versions' rows APPENDED: the Fighter accessory reads rows 0..N-1 by
    character, so rows in between would shift it. The engine shows one version per fighter (cpuversion.c). A linked fighter's
    row ("own_row", e.g. Reverse Kai's) gets its deck columns replaced in place; one the list does not have is appended."""
    t = tbb.Tbb(base)
    rows = t.sections[1].rows
    base_rows = len(rows)
    on = set(selection)
    for r in _updated("achievement_rows.json")["rows"]:
        if not set(r["needs"]) <= on:
            continue
        at = next((k for k in range(base_rows) if struct.unpack_from("<2H", rows[k]) == tuple(r["fields"][:2])), None) \
            if r.get("own_row") else None
        if at is None:
            rows.append(struct.pack("<12H", *r["fields"]))
        else:
            f = list(struct.unpack("<12H", rows[at]))
            f[7:11] = r["fields"][7:11]
            rows[at] = struct.pack("<12H", *f)
    return t.build()


def updated_versions_tsv(selection: list[str], base: bytes) -> bytes:
    """runtime/cpu_versions.tsv for the engine: "v group regulation character first-deck label" + "ai N" lines. "@" = the first
    deck on the fighter's own row of this CPU list."""
    rows = tbb.Tbb(base).sections[1].rows
    out = []
    for line in (MODS / UPDATED / "data" / "cpu_versions.tsv").read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] == "v" and f[4] == "@":
            own = next((struct.unpack_from("<12H", r) for r in rows if struct.unpack_from("<2H", r) == (int(f[3]), int(f[2]))), None)
            first = next((x for x in own[7:11] if x), 0) if own else 0
            if not first:
                continue                      # the fighter has no deck of its own on this list
            f[4] = str(first)
        out.append("\t".join(f))
    return ("\n".join(out) + "\n").encode("utf-8")


OWN_AI = "own_cpu_ai"           # Own CPU AI (own_ai.py): no cards, our CPU decks each on their own AI file 6000 + recipe


def own_ai_map() -> dict[int, int]:
    """{recipe: its own AI number} (mods/own_cpu_ai/data/own_ai.json)."""
    return {int(r): n for r, n in load_json(MODS / OWN_AI / "data" / "own_ai.json")["recipes"].items()}


def own_ai_recipe_table(raw: bytes) -> bytes:
    """A deck_recipe table with our CPU decks' AI field (header field 14) on their own AI numbers."""
    t = tbb.Tbb(raw)
    own = own_ai_map()
    for k, row in enumerate(t.sections[0].rows):
        f = list(struct.unpack("<18H", row))
        if f[0] in own:
            f[14] = own[f[0]]
            t.sections[0].rows[k] = struct.pack("<18H", *f)
    return t.build()


def own_ai_tsv() -> bytes:
    """cpu_versions.tsv "ai" lines: the engine (cpuversion.c) tells the game's AI loader these files exist."""
    return "".join(f"ai\t{n}\n" for n in sorted(set(own_ai_map().values()))).encode("utf-8")


def own_ai_resources() -> list[str]:
    """The own AI files (mod.json resource_overrides, files under mods/own_cpu_ai/resources)."""
    return sorted(mod_info(OWN_AI).get("resource_overrides", []))


def updated_resources() -> list[str]:
    """The AI files of the versions (mod.json resource_overrides, files under mods/updated_fighters/resources)."""
    return sorted(mod_info(UPDATED).get("resource_overrides", {}))


def supply_table(selection: list[str]) -> bytes:
    t = tbb.Tbb((SHARED / "table/common/supply/supply_list.tbb").read_bytes())
    on = set(selection)
    for sec in (0, 1):
        keep = []
        for r in t.sections[sec].rows:   # sec 0 pack tiles, sec 1 trial decks: code[32] first
            owner = owner_of_set(bytes(r[:32]).split(b"\0")[0].decode("ascii"))
            if owner is None or owner in on:
                keep.append(r)
        t.sections[sec].rows = keep
    return t.build()
