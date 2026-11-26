"""Our mod name parts 280-284 move to 400-404 (donor DZ-LBT02.0.0, 2026-11-07: the author's DZ-LBT02 took 280-283; donor numbers
are the standard, ours sit around them; 284 moves too so their next set can go on from 284). Ours start at 400 from here on.

  280 Pure Heart Jewel Knight, Ashlei (BT14) -> 400   281 Blue Storm (BT15) -> 401   282 Illusionary Revenger, Mordred Phantom -> 402
  283 Phantom (BT15) -> 403                            284 Seeker (TD14) -> 404

Rewrites: the specs' "*filter_value" fields (not events: 283 is also the event "placed on GC from hand") and "name_parts" keys
of sets/bt14, bt15, td14; the set scripts' part constants (hand_encodings.py, apply_same_shape.py NEXT_PART,
new_name_parts.json). Rebuild afterwards with each set's quick_fix.py and check the compiled rows (--check).

python -E -X utf8 renumber_parts_lbt02.py [--check]
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
SETS = WORK / "sets"
MAP = {280: 400, 281: 401, 282: 402, 283: 403, 284: 404}
SOURCES = {   # file -> [(old text, new text)], each must occur exactly once
    SETS / "bt14" / "_data" / "hand_encodings.py": [
        ("GANCELOT, SANCTUARY, SOLITARY_GANCELOT, DAUNTLESS_DRIVE, PURE_HEART_ASHLEI = 276, 277, 278, 279, 280",
         "GANCELOT, SANCTUARY, SOLITARY_GANCELOT, DAUNTLESS_DRIVE, PURE_HEART_ASHLEI = 276, 277, 278, 279, 400   # 400 was 280 (DZ-LBT02 took it)")],
    SETS / "bt15" / "_data" / "hand_encodings.py": [
        ("STAR_VADER, REVENGER, SILVER_THORN, BBL, REVERSE_MARK, SOLITARY_GANCELOT, BLUE_STORM = 217, 218, 252, 263, 273, 278, 281",
         "STAR_VADER, REVENGER, SILVER_THORN, BBL, REVERSE_MARK, SOLITARY_GANCELOT, BLUE_STORM = 217, 218, 252, 263, 273, 278, 401"),
        ("MORDRED, PHANTOM = 282, 283", "MORDRED, PHANTOM = 402, 403   # were 281-283 until DZ-LBT02 took 280-283 (2026-11-07)")],
    SETS / "bt15" / "_data" / "apply_same_shape.py": [
        ("NEXT_PART = 281            #", "NEXT_PART = 401            # (281 until DZ-LBT02.0.0 took 280-283; ours are 400+)")],
    SETS / "td14" / "_data" / "apply_same_shape.py": [
        ("NEXT_PART = 284            #", "NEXT_PART = 404            # (284 until DZ-LBT02.0.0; ours are 400+)")],
    SETS / "td14" / "_data" / "hand_encodings.py": [
        ("SEEKER = 284 ", "SEEKER = 404 ")],
    SETS / "bt14" / "_data" / "apply_same_shape.py": [
        ("NEXT_PART = 274            #", "NEXT_PART = 405            # (274 until DZ-LBT02.0.0; new parts of ours are 400+)")],
}
PART_FILES = [SETS / "bt15" / "_data" / "new_name_parts.json", SETS / "td14" / "_data" / "new_name_parts.json",
              SETS / "bt14" / "_data" / "new_name_parts.json"]


def walk(x, key=""):
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k == "name_parts" and isinstance(v, dict):
                out[k] = {str(MAP.get(int(pk), int(pk))): walk(pv) for pk, pv in v.items()}
            else:
                out[k] = walk(v, k)
        return out
    if isinstance(x, list):
        return [walk(v, key) for v in x]
    if isinstance(x, int) and not isinstance(x, bool) and key.endswith("filter_value") and x in MAP:
        return MAP[x]
    return x


def rewrite():
    for path, pairs in SOURCES.items():
        raw = path.read_bytes().decode("utf-8")
        for old, new in pairs:
            if raw.count(old) != 1:
                raise SystemExit(f"{path.name}: {old!r} found {raw.count(old)} times")
            raw = raw.replace(old, new)
        path.write_bytes(raw.encode("utf-8"))
        print("source", path.relative_to(WORK))
    for path in PART_FILES:
        d = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps({k: MAP.get(v, v) for k, v in d.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("parts", path.relative_to(WORK), d, "->", {k: MAP.get(v, v) for k, v in d.items()})
    n = 0
    for s in ("bt14", "bt15", "td14"):
        for p in (SETS / s / "cards").rglob("*.json"):
            d = json.loads(p.read_text(encoding="utf-8"))
            new = walk(d)
            if new != d:
                p.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                n += 1
    print(n, "specs rewritten")


def check():
    """The compiled rows of the two mods: no name filter (type 2) on 280-284 left; mod.json declares 400-404."""
    sys.path[:0] = [str(HERE.parent / "donor_modtool")]
    import abilities  # noqa: E402
    row = abilities.HEADER_SIZE + 5 * abilities.STEP_SIZE
    bad = 0
    for mod in ("vintage_bt14", "vintage_bt15"):
        data = (GAME / "mods" / mod / "compiled" / "ability_rows.bin").read_bytes()
        found = {}
        for k in range(0, len(data), row):
            r = data[k:k + row]
            # every u32 pair (type 2, value) anywhere in the row: filter pairs are (type, value) next to each other
            for o in range(0, len(r) - 8, 4):
                t, v = int.from_bytes(r[o:o + 4], "little"), int.from_bytes(r[o + 4:o + 8], "little")
                if t == 2 and (v in MAP or v in MAP.values()):
                    found[v] = found.get(v, 0) + 1
        parts = json.loads((GAME / "mods" / mod / "mod.json").read_text(encoding="utf-8-sig")).get("name_parts", {})
        old = {v: n for v, n in found.items() if v in MAP}
        print(mod, "type-2 pairs:", dict(sorted(found.items())), "declared:", sorted(int(k) for k in parts))
        bad += len(old) + len([k for k in parts if int(k) in MAP])
    print("OK" if not bad else "OLD NUMBERS LEFT")


if __name__ == "__main__":
    check() if "--check" in sys.argv else rewrite()
