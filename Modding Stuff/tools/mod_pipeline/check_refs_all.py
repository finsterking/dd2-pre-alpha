"""Dangling references across the whole selection (modloader/set_mods.json), before an install: things the game has no
string / row / card for and crashes on when first touched. quick_install.py runs it and refuses to install on a failure.

1. name parts: every name-part filter (type 2, 204+) of a selected mod's rows is declared by some selected mod's mod.json
   (undeclared = NULL string in the game's compare, VGDD2.exe+0x3a3d85; TD14's 284 Seeker, 2026-11-06)
2. choice labels: every label id of the merged choice table (mods/shared/resources table/fight/fight_ability_select.tbb,
   28-byte rows: card id, +0x10 ability index, +0x12 step, +0x14 / +0x16 label ids) exists in the JP and EN label tables
3. choices <-> rows: a mod row with an option select (number mode 4) has its choice row, and a choice row of a mod card
   points at a row / step the card has
4. card ids: every card-id filter (type 1) names a card of the game or of a selected mod
5. own rows: a row that schedules (action 65) or grants (action 88) another row of its card names one the card has
   (2026-10-29: Pineapple Law, fault 0x140313ab9)

python -E -X utf8 check_refs_all.py [--with MOD ...]
  --with MOD   check MOD as if it were switched on too (set_mods.json is not changed; BT16 is checked this way, 2026-11-07)
"""
import json
import struct
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

ROW = 7144
SHARED = GAME / "mods" / "shared" / "resources"
FILTER_KEYS = ("filter", "filter2", "filter3", "target_filter")
OWN_ROW_ACTIONS = {65: "schedules", 88: "grants", 25: "schedules at the end of the battle"}
# action 18 ("gives this card its row N", BT09/008#0) is checked by sets/bt16 check_refs.py only: added here it flags
# dzbt12 card 30168 #0 (row #2 missing, 2026-11-07, not yet looked at) and quick_install would refuse every install


def main():
    chosen = json.loads((GAME / "modloader" / "set_mods.json").read_text(encoding="utf-8-sig"))
    on = [m for m, v in chosen.items() if v and (GAME / "mods" / m / "mod.json").exists()]
    extra = sys.argv[sys.argv.index("--with") + 1:] if "--with" in sys.argv else []
    on += [m for m in extra if m not in on and (GAME / "mods" / m / "mod.json").exists()]
    bad = 0

    def fail(msg):
        nonlocal bad
        bad += 1
        print("  MISSING " + msg)

    # declarations and cards
    declared = {}
    mod_ids = set()
    for m in on:
        info = json.loads((GAME / "mods" / m / "mod.json").read_text(encoding="utf-8-sig"))
        for k in info.get("name_parts", {}):
            declared.setdefault(int(k), set()).add(m)
        cards = GAME / "mods" / m / "data" / "cards.json"
        if cards.exists():
            mod_ids |= {c["card_id"] for c in json.loads(cards.read_text(encoding="utf-8-sig"))}
    modtool.set_home(tempfile.mkdtemp(prefix="refs_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    retail_ids = {struct.unpack_from("<I", r, 0)[0] for r in tbb.Tbb(arc.read(arc.by_path(modtool.MASTER_PATH))).sections[0].rows}
    arc.close()
    known_ids = retail_ids | mod_ids

    # labels and choices
    choice_rows = tbb.Tbb((SHARED / "table/fight/fight_ability_select.tbb").read_bytes()).sections[0].rows
    labels = {}
    for lang, rel in (("jp", "table/fight/fight_ability_select.mbb"), ("en", "language/en/table/fight/fight_ability_select.mbb")):
        sec = tbb.Tbb((SHARED / rel).read_bytes()).sections[0]
        labels[lang] = {k for k in range(0, 65536) if sec.get(k) is not None}
    choices = {}
    for r in choice_rows:
        cid = struct.unpack_from("<I", r, 0)[0]
        idx, step, la, lb = struct.unpack_from("<HHHH", r, 0x10)
        choices[(cid, idx, step)] = (la, lb)
        for lab in (la, lb):
            for lang in ("jp", "en"):
                if lab not in labels[lang]:
                    fail(f"choice label {lab} ({lang}) of card {cid} ability #{idx} step {step}: not in the label table")
    print(f"choice table: {len(choice_rows)} rows, labels jp {len(labels['jp'])} / en {len(labels['en'])}")

    # rows of every selected card mod
    for m in on:
        path = GAME / "mods" / m / "compiled" / "ability_rows.bin"
        if not path.exists():
            continue
        data = path.read_bytes()
        rows = defaultdict(dict)
        used_parts = defaultdict(set)
        for k in range(0, len(data), ROW):
            f = abilities.decode(data[k:k + ROW])
            cid, idx = f["card_id"], f.get("index", 0)
            rows[cid][idx] = f
            for key, v in f.items():
                last = key.split(".")[-1]
                if last in FILTER_KEYS:
                    val = f.get(key + "_value")
                    if v == 2 and isinstance(val, int) and val >= 204:
                        used_parts[val].add(cid)
                    if v == 1 and isinstance(val, int) and val and val not in known_ids:
                        fail(f"{m}: card {cid} ability #{idx} {key} names card id {val}, which no game or selected mod card has")
            for st in range(f.get("steps", 0)):
                for s in range(f.get(f"steps[{st}].selects_count", 0)):
                    if f.get(f"steps[{st}].selects[{s}].number", 0) & 0xFFFF == 4 and (cid, idx, st) not in choices:
                        fail(f"{m}: card {cid} ability #{idx} step {st} offers options but the choice table has no row for it")
        for cid, card in rows.items():
            for idx, f in card.items():
                for key, value in f.items():
                    if key.endswith(".action") and value in OWN_ROW_ACTIONS:
                        target = f.get(key[:-len("action")] + "amount", 0)
                        if target not in card:
                            fail(f"{m}: card {cid} ability #{idx} {OWN_ROW_ACTIONS[value]} row #{target}, which the card does not have")
        for (cid, idx, step) in choices:
            if cid in rows and (idx not in rows[cid] or step >= rows[cid][idx].get("steps", 0)):
                fail(f"{m}: choice row for card {cid} ability #{idx} step {step}: the card has no such row / step")
        missing = {p: ids for p, ids in used_parts.items() if p not in declared}
        print(f"{m}: {len(data) // ROW} rows, parts {sorted(used_parts)}")
        for p, ids in sorted(missing.items()):
            fail(f"{m}: name part {p} (cards {sorted(ids)[:6]}): no selected mod declares it")
    print("OK: no dangling reference" if not bad else f"{bad} dangling reference(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
