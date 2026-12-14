"""Register new name parts of a G-era test set (2026-11-13): the next free ids after sets/g_era_parts.json, written to
g_era_parts.json, the set's _data/new_name_parts.json (merged) and the PRIVATE test header output/test_mods/
_test_name_part_mod_jp.h (2026-11-14: test sets never touch the shared engine header; at install, move the lines there).

cd "Modding Stuff/tools" && python -E -X utf8 mod_pipeline/g_new_parts.py FOLDER MOD_ID "English=日本語" ...
"""
import json
import sys
from datetime import date
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
HEADER = WORK / "output" / "test_mods" / "_test_name_part_mod_jp.h"   # PRIVATE to test sets (user 2026-11-14), never the shared engine header


def main():
    folder, mod_id, pairs = sys.argv[1], sys.argv[2], [a.split("=", 1) for a in sys.argv[3:]]
    gp = WORK / "sets" / "g_era_parts.json"
    parts = json.loads(gp.read_text(encoding="utf-8"))
    # every mod's parts (2026-11-17: dz_tb_buddyfight holds 600-631, and its "David" also matched G-BT03/052)
    other = {int(k): (mj.parent.name, v.get("en"), v.get("jp"))
             for mj in [*(WORK.parent / "Modding Stuff" / "source" / "mods").glob("*/mod.json"), *(WORK / "output" / "test_mods").glob("*/mod.json")]
             for k, v in (json.loads(mj.read_text(encoding="utf-8-sig")).get("name_parts") or {}).items()}
    nid = max(v[0] for k, v in parts.items() if not k.startswith("_")) + 1
    first = nid
    new = {}
    for en, jp in pairs:
        if en in parts:
            print(f"{en}: already {parts[en][0]}")
            continue
        for k, (mod, oen, ojp) in other.items():
            if oen and (oen in en or en in oen) and not mod.startswith("vintage_g_"):
                print(f"WARNING {en}: {mod} part {k} is {oen!r} = {ojp}: one may match the other's cards (name_part_not.h?)")
        while (nid in other and not other[nid][0].startswith("vintage_g_")) or 488 <= nid <= 501 or 510 <= nid <= 520:   # the add-on's PART_REMAP targets (make_tester_addon.py; 510-520 added 2026-11-28)
            nid += 1
        parts[en] = [nid, jp]
        new[en] = nid
        nid += 1
    if not new:
        return
    gp.write_text(json.dumps(parts, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    np_ = WORK / "sets" / folder / "_data" / "new_name_parts.json"
    cur = json.loads(np_.read_text(encoding="utf-8")) if np_.exists() else {}
    np_.write_text(json.dumps({**cur, **new}, ensure_ascii=False) + "\n", encoding="utf-8")
    h = HEADER.read_text(encoding="utf-8")
    tail = h.rindex("};")
    lines = "".join(f'    {{L"{en}", L"{"".join(chr(92) + "u%04x" % ord(c) for c in jp)}"}},   /* {date.today()}: {mod_id} parts '
                    f'{first}-{nid - 1} (not installed) */\n' for en, jp in pairs if en in new)
    HEADER.write_text(h[:tail] + lines + h[tail:], encoding="utf-8")
    print(f"{folder}: {new}")


if __name__ == "__main__":
    main()
