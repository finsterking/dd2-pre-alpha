"""Remove library decks by name, from the library AND the save's deck slots (user 2026-11-16: "remove them", the Extreme Fight
lists among the Super G decks). Slots are compacted the way the game leaves them after an in-game delete (used slots first,
empty slots after); the selected deck ints in the save and the library's selected ids must not point at a removed deck.
Game closed; save + library backed up first.

    python -E -X utf8 remove_decks.py "deck name" ... [--dry-run]
    python -E -X utf8 remove_decks.py --vintage [--dry-run]     every vintage deck
"""
import datetime as dt
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
import decklib  # noqa: E402
import savedata  # noqa: E402

import decklog_import as dl  # noqa: E402


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if not dry and dl.game_running():
        sys.exit("Close the game first.")
    lib = decklib.read_library(str(dl.LIBRARY))
    if "--vintage" in sys.argv:                      # every vintage deck (user 2026-11-17: "remove all my vintage decks")
        gone = {i for i, r in lib["ents"] if struct.unpack_from("<I", r, 0x1D4)[0] == 2}
    else:
        gone = {i for i, r in lib["ents"] if dl.deck_name(r) in names}
        if len(gone) != len(names):
            sys.exit(f"found {len(gone)} of {len(names)} names in the library")
    saves = savedata.save_paths(dl.SLOT)
    save = savedata.SaveFile(saves[0])
    slot = lambda s: bytes(save.body[decklib.SAVE_OFF + s * decklib.REC:decklib.SAVE_OFF + (s + 1) * decklib.REC])
    sel = struct.unpack_from("<3i", save.body, decklib.SAVE_OFF + decklib.ARRAY)
    gone_slots = [s for s, i in enumerate(lib["home"]) if i in gone]
    empty = next(slot(s) for s in range(decklib.SLOTS) if not decklib.used(slot(s)) and not lib["home"][s])
    kept = [s for s in range(decklib.SLOTS) if decklib.used(slot(s)) and lib["home"][s] not in gone]
    keep = [(slot(s), lib["home"][s]) for s in kept]
    # selected slots follow their deck; one on a removed deck goes to the first selected deck that stays (else slot 0)
    moved = {s: n for n, s in enumerate(kept)}
    fallback = next((moved[s] for s in sel if s in moved), 0)
    new_sel = [s if s < 0 else moved.get(s, fallback) for s in sel]     # -1 = nothing selected
    print(f"removing {sorted(gone)} (slots {gone_slots}); {len(keep)} slots stay, library {len(lib['ents'])} -> "
          f"{len(lib['ents']) - len(gone)}; selected slots {list(sel)} -> {new_sel}")
    if dry:
        return
    backup = Path(__file__).resolve().parents[2] / "output" / "backups" / dt.datetime.now().strftime("decks_before_remove_%Y%m%d-%H%M%S")
    backup.mkdir(parents=True, exist_ok=True)
    for p in (*saves, dl.LIBRARY):
        if os.path.exists(p):
            shutil.copy2(p, backup)
    home = [0] * decklib.SLOTS
    for s in range(decklib.SLOTS):
        rec, i = keep[s] if s < len(keep) else (empty, 0)
        save.body[decklib.SAVE_OFF + s * decklib.REC:decklib.SAVE_OFF + (s + 1) * decklib.REC] = rec
        home[s] = i
    struct.pack_into("<3i", save.body, decklib.SAVE_OFF + decklib.ARRAY, *new_sel)
    lib["sel"] = [home[s] if s >= 0 else 0 for s in new_sel]
    data = save.to_bytes()
    for p in saves:
        with open(p + ".tmp", "wb") as f:
            f.write(data)
        os.replace(p + ".tmp", p)
    lib["home"] = home
    lib["ents"] = [(i, r) for i, r in lib["ents"] if i not in gone]
    lib["hash"] = decklib.fnv(bytes(save.body[decklib.SAVE_OFF:decklib.SAVE_OFF + decklib.ARRAY + 4 * decklib.SEL]))
    decklib.write_library(str(dl.LIBRARY), lib)
    print(f"removed; backup {backup}")


if __name__ == "__main__":
    main()
