"""Parked-rows round 2026-12-07: copy rows the family workers wrote into card JSONs back into each set's
_data/hand_encodings.py, so a later apply_hand.py keeps them (it rewrites HAND rows and DROPS hidden rows HIDDEN does not list).

    C:/Python314/python.exe -X utf8 sync_hand.py G-BT12/010#1 G-BT14/005 ...     (CODE#idx = that printed row; CODE alone = only
                                                                                  the card's hidden rows)
    --dry   print what would be appended

Appends one block per set: HAND.setdefault(code, {})[idx] = {...} and HIDDEN[code] = [...every hidden row of the card...].
"""
import collections
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[3]
DROP = ("text", "text_jp", "_hand", "_hidden")


def card_file(code):
    want = code.upper()
    for f in (MS / "sets").glob("g_*/cards/*/*.json"):
        if f.name.upper().startswith(want.replace("/", "_") + "_"):
            d = json.loads(f.read_text(encoding="utf8"))
            if d.get("code", "").upper() == want:
                return f, d
    raise SystemExit(f"no card file for {code}")


def main(argv):
    dry = "--dry" in argv
    keys = [a for a in argv if not a.startswith("--")]
    per_set = collections.defaultdict(list)
    for key in keys:
        code, _, idx = key.partition("#")
        f, d = card_file(code)
        set_dir = f.parents[2]
        lines = per_set[set_dir]
        if idx:
            ab = d["abilities"][int(idx)]
            assert not ab.get("_hidden"), (key, "is a hidden row: pass the card code alone")
            lines.append(f"HAND.setdefault({d['code']!r}, {{}})[{int(idx)}] = "
                         + repr({k: v for k, v in ab.items() if k not in DROP}))
        hidden = [{k: v for k, v in a.items() if k not in DROP} for a in d["abilities"] if a.get("_hidden")]
        hline = f"HIDDEN[{d['code']!r}] = {hidden!r}"
        if hidden and hline not in lines:
            lines.append(hline)
    for set_dir, lines in per_set.items():
        he = set_dir / "_data" / "hand_encodings.py"
        text = he.read_text(encoding="utf8")
        assert "HIDDEN" in text and "HAND" in text, he
        block = ("\n# parked-rows round 2026-12-07 (notes/handoffs/g_parked_20261207/sync_hand.py): rows as written to the card JSONs\n"
                 + "\n".join(lines) + "\n")
        if dry:
            print(f"== {he}\n{block}")
        else:
            raw = he.read_bytes()
            nl = "\r\n" if b"\r\n" in raw else "\n"
            he.write_bytes(raw + block.replace("\n", nl).encode("utf8"))
            print("ok", he.relative_to(MS), len(lines), "lines")


if __name__ == "__main__":
    main(sys.argv[1:])
