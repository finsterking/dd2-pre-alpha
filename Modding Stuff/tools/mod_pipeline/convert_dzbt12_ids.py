"""Donor DZ-BT12.0.0, step 3 (after adopt_donor_bt12_0_0_build.py): every place that still names our old DZ-BT12 ids (30101-30610)
gets the author's id of the same card code (18201+). Our base numbers were already the EN ones, so code = same card.
D-PR/1002 Dinofest keeps 30401 (still ours, in mods/dzbt12).

  tables   the shared dlc / pack_list / shop_buy / rate_* / deck_recipe_* tables (renumber_fc02_dzbt12.tables)
  json     mods/updated_fighters recipes.json, mods/fighters characters.json
  ai       Lua 5.3 integer constants (tag 0x13 + int64) in every mods/**/*.bla, and the trained-AI patch sources
           tools/vgsim/ai_patches/**/*.lua (whole numbers)
  --save   also the save's collection, deck slots and the deck library (match_donor_numbers.convert_save, own backup)

Backups in output/backups/convert_dzbt12_ids_<time>. The game must be closed.

python -E -X utf8 convert_dzbt12_ids.py [--dry-run] [--save]
"""
import json
import re
import struct
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import renumber_fc02_dzbt12 as rn  # noqa: E402

OLD = WORK / "output" / "backups" / "before_donor_bt12_0_0_20261114" / "dzbt12" / "data" / "cards.json"
NEW = GAME / "mods" / "dzbt12" / "data" / "cards.json"


def id_map():
    old = {c["card_number"]: c["card_id"] for c in json.loads(OLD.read_text(encoding="utf-8-sig"))}
    new = {c["card_number"]: c["card_id"] for c in json.loads(NEW.read_text(encoding="utf-8-sig"))}
    m = {old[k]: new[k] for k in old if k in new and old[k] != new[k]}
    assert set(old) - set(new) == set() and len(m) == len(old) - 1, (len(m), set(old) - set(new))   # 1 = Dinofest 30401
    assert all(30101 <= o <= 30610 and 18201 <= n <= 18599 for o, n in m.items())
    return m


def ai(m):
    for p in sorted((GAME / "mods").rglob("*.bla")):
        data = p.read_bytes()
        new = data
        for o, n in m.items():
            new = new.replace(b"\x13" + struct.pack("<q", o), b"\x13" + struct.pack("<q", n))
        if new != data:
            rn.keep(p)
            rn.bump("ai bytecode files")
            if not rn.DRY:
                p.write_bytes(new)
    pat = re.compile(r"\b(30[1-6]\d\d)\b")
    for p in sorted((HERE.parent / "vgsim" / "ai_patches").rglob("*.lua")):
        text = p.read_text(encoding="utf-8")
        new = pat.sub(lambda x: str(m.get(int(x.group(1)), x.group(1))), text)
        if new != text:
            rn.keep(p)
            rn.bump("ai patch sources")
            if not rn.DRY:
                p.write_text(new, encoding="utf-8")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    m = id_map()
    rn.MAP = m
    rn.DRY = "--dry-run" in sys.argv
    rn.BACKUP = WORK / "output" / "backups" / f"convert_dzbt12_ids_{time.strftime('%Y%m%d_%H%M%S')}"
    print(len(m), "ids, e.g.", list(m.items())[:3])
    rn.tables()
    rn.mods_data()
    ai(m)
    if "--save" in sys.argv:
        rn.save()
    print(("DRY RUN " if rn.DRY else "") + json.dumps(rn.counts, indent=1))


if __name__ == "__main__":
    main()
