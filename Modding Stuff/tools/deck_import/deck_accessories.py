"""Fighter + accessories of library decks (user 2026-11-16: "select a good fighter and accessories for them as well so they're not
all Yuki for all the decks we added"). Deck record fields (found against the menu): +0x144 main sleeves, +0x1D8 deck holder,
+0x1DC playmat, +0x1E0 V-circle, +0x1E4 R-circle, +0x1E8 key card id, +0x1EC fighter (character number; 1 = Yuki).
Ids = rows of supply_list.mbb sections 4 (sleeves), 8 (deck holders), 6 (playmats), 10 / 12 (circles).

Writes the library AND the save's deck slots in one go (at start the engine takes a changed slot over the library), as
decklog_import.replace_deck does for one deck. The game must be closed; save + library are backed up first.

    python -E -X utf8 deck_accessories.py PLAN.json [--dry-run]
PLAN.json: {"<deck name>": {"fighter": 48, "sleeve": 86, "holder": 74, "mat": 20, "vc": 21, "rc": 19, "key": "card name"}}
"""
import datetime as dt
import json
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
import decklib  # noqa: E402
import savedata  # noqa: E402

import decklog_import as dl  # noqa: E402

FIELDS = {"sleeve": 0x144, "holder": 0x1D8, "mat": 0x1DC, "vc": 0x1E0, "rc": 0x1E4, "fighter": 0x1EC}


def apply(rec: bytes, plan: dict, names: dict) -> bytes:
    r = bytearray(rec)
    for k, off in FIELDS.items():
        if k in plan:
            struct.pack_into("<I", r, off, plan[k])
    if plan.get("key"):
        cards = [struct.unpack_from("<I", r, 4 * k)[0] for k in range(50)]
        hit = [c for c in cards if names.get(c, "").startswith(plan["key"])]
        if hit:
            struct.pack_into("<I", r, 0x1E8, hit[0])
    return bytes(r)


def main():
    plan = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    dry = "--dry-run" in sys.argv
    if not dry and dl.game_running():
        sys.exit("Close the game first.")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from vgsim import carddb as cdb
    names = {i: c.name for i, c in cdb.load_db()["cards"].items()}
    lib = decklib.read_library(str(dl.LIBRARY))
    ents = dict(lib["ents"])
    by_name = {dl.deck_name(r): i for i, r in ents.items()}
    if missing := [n for n in plan if n not in by_name]:
        sys.exit(f"not in the library: {missing}")
    changed = {}
    for n, p in plan.items():
        i = by_name[n]
        new = apply(ents[i], p, names)
        assert new[:0x144] == ents[i][:0x144] and new[0x1F0:0x1FC] == ents[i][0x1F0:0x1FC]   # cards, name, identity kept
        if new != ents[i]:
            changed[i] = new
    print(f"{len(changed)} of {len(plan)} decks change")
    if dry or not changed:
        return
    saves = savedata.save_paths(dl.SLOT)
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / dt.datetime.now().strftime("decks_before_accessories_%Y%m%d-%H%M%S")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*saves, dl.LIBRARY):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    save = savedata.SaveFile(saves[0])
    for i, new in changed.items():
        if i in lib["home"]:
            at = decklib.SAVE_OFF + lib["home"].index(i) * decklib.REC
            save.body[at:at + decklib.REC] = new
        ents[i] = new
    data = save.to_bytes()
    for p in saves:
        with open(p + ".tmp", "wb") as f:
            f.write(data)
        os.replace(p + ".tmp", p)
    lib["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
    lib["ents"] = [(i, ents[i]) for i, _ in lib["ents"]]
    decklib.write_library(str(dl.LIBRARY), lib)
    print(f"written; backup {backup}")


if __name__ == "__main__":
    main()
