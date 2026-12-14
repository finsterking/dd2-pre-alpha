"""Patch fields of compiled ability rows in a mod (for a fix without the mod's specs), then refresh mod.json's hash and version.
The game must be closed. Follow with quick_install.py --changed MOD.

python -E -X utf8 patch_rows.py MOD CARD_ID#ROW field=value [field=value ...] [--note "why"]
    e.g. patch_rows.py vintage_bt10 10092#1 triggers[0].event=401 --note "Riot Horn: event 401 (unit in this column stands)"
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import abilities  # noqa: E402

ROW = abilities.HEADER_SIZE + 5 * abilities.STEP_SIZE


def field_offset(path):
    """Byte offset of a header / trigger / step-entry field path inside a row."""
    if "." not in path:
        return abilities.HEADER[path], 4
    head, _, field = path.partition(".")
    if head.startswith("triggers["):
        first, size, _, fields = abilities.HEADER_ARRAYS["triggers"]
        return first + int(head[9:-1]) * size + fields[field], 4
    m = re.fullmatch(r"steps\[(\d)\]\.(\w+)_count", path)
    if m:
        return abilities.step_base(int(m.group(1))) + abilities.COUNTS[m.group(2)], 4
    m = re.fullmatch(r"steps\[(\d)\]\.(\w+)\[(\d)\]\.(\w+)", path)
    if m:
        first, size, _, fields = abilities.ARRAYS[m.group(2)]
        return abilities.step_base(int(m.group(1))) + first + int(m.group(3)) * size + fields[m.group(4)], 4
    raise SystemExit(f"unknown field path: {path}")


def main():
    args = [a for a in sys.argv[1:]]
    note = ""
    if "--note" in args:
        k = args.index("--note")
        note = args[k + 1]
        del args[k:k + 2]
    mod, target, *sets = args
    cid, idx = (int(x) for x in target.split("#"))
    root = GAME / "Modding Stuff" / "source" / "mods" / mod
    path = root / "compiled" / "ability_rows.bin"
    data = bytearray(path.read_bytes())
    for k in range(0, len(data), ROW):
        f = abilities.decode(bytes(data[k:k + ROW]))
        if f["card_id"] == cid and f.get("index", 0) == idx:
            for s in sets:
                name, value = s.split("=")
                value = int(value, 0)
                off, size = field_offset(name)
                old = int.from_bytes(data[k + off:k + off + size], "little")
                data[k + off:k + off + size] = value.to_bytes(size, "little")
                print(f"{mod} {target} {name}: {old} -> {value}")
            data[k:k + ROW] = abilities.normalize_owner(bytes(data[k:k + ROW]), cid, idx)   # owner keys of new entries
            break
    else:
        raise SystemExit(f"{target} not found in {path}")
    path.write_bytes(data)
    mj = root / "mod.json"
    info = json.loads(mj.read_text(encoding="utf-8-sig"))
    info["precompiled_ability_rows"]["sha256"] = hashlib.sha256(data).hexdigest()
    major, minor, patch = (int(x) for x in info["version"].split("."))
    info["version"] = f"{major}.{minor}.{patch + 1}"
    info.setdefault("notes", []).append(f"{info['version']}: patch_rows {target} {' '.join(sets)}" + (f" ({note})" if note else ""))
    mj.write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    print(f"{mod} {info['version']}, rows sha {info['precompiled_ability_rows']['sha256'][:16]}")


if __name__ == "__main__":
    main()
