"""Donor DZ-BT12.1.1 (upstream 34356c9, 2026-11-15): Slaying Strategy: Raging Strike DZ-BT12/055 + FR26 is a Strategy.
The master row's card type byte (+0x3C) is the order subtype: every real Strategy is 27, the spec forced 8 (plain set order),
so Klar Zielen DZ-BT12/031 ("search a grade 3 Strategy", filter 6 = 17) could not pick it and Strategy costs could not use it.

Patches mods/dzbt12 in place (compiled/card_rows.bin + its sha in mod.json, data/cards.json, version 2.0.1) and the specs in
sets/dz_bt12/cards (so a full rebuild keeps it). Then quick_install.py --changed dzbt12. Idempotent.

python -E -X utf8 fix_raging_strike_type27.py
"""
import hashlib
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
MOD = GAME / "mods" / "dzbt12"
SPECS = HERE.parents[1] / "sets" / "dz_bt12" / "cards"
IDS = {18255: "055_slaying_strategy_raging_strike.json", 18426: "FR26_slaying_strategy_raging_strike.json"}
STRATEGY = 27
ROW = 172


def main():
    info = json.loads((MOD / "mod.json").read_text(encoding="utf-8-sig"))
    rows = bytearray((MOD / "compiled" / "card_rows.bin").read_bytes())
    assert len(rows) % ROW == 0
    hit = 0
    for off in range(0, len(rows), ROW):
        if struct.unpack_from("<I", rows, off)[0] in IDS:
            assert rows[off + 0x3C] in (8, STRATEGY), rows[off + 0x3C]
            rows[off + 0x3C] = STRATEGY
            hit += 1
    assert hit == len(IDS), hit
    (MOD / "compiled" / "card_rows.bin").write_bytes(rows)
    info["precompiled_card_rows"]["sha256"] = hashlib.sha256(rows).hexdigest()
    cards = json.loads((MOD / "data" / "cards.json").read_text(encoding="utf-8-sig"))
    for c in cards:
        if c["card_id"] in IDS:
            c["card_type_id"] = STRATEGY
    (MOD / "data" / "cards.json").write_text(json.dumps(cards, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if info["version"] == "2.0.0":
        info["version"] = "2.0.1"
        info["notes"] = (info["notes"] if isinstance(info["notes"], list) else [info["notes"]]) + [
            "2.0.1 (2026-11-15): donor DZ-BT12.1.1 fix: Raging Strike 055 / FR26 card type 27 (Strategy), was 8."]
    (MOD / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    for name in IDS.values():
        p = SPECS / name
        t = p.read_text(encoding="utf-8")
        p.write_text(t.replace('"type": 8,', f'"type": {STRATEGY},', 1), encoding="utf-8")
        assert f'"type": {STRATEGY},' in p.read_text(encoding="utf-8"), p
    print("dzbt12", info["version"], ": Raging Strike type", STRATEGY)


if __name__ == "__main__":
    main()
