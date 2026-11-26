"""Pull Ride to Victory's likely AI out of the whole decompile -> output/rom_research/rtv_ai_decompiled/ai_functions.c, ai_functions.csv.

A function counts as AI if it rejects a choice with the score -0x80000000, or scores and also checks cards by name. These are inferred from the code: the game has no names
for them. DAT_ constants in those functions get their value from the game code. FUN_003188ac(list, name, 1) looks like "how many cards of this name"; inferred.

python -E -X utf8 rtv_ai_extract.py
"""
import csv
import re
import struct
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output"
D = OUT / "rom_research" / "rtv_ai_decompiled"
CODE = (OUT / "rom_research" / "rtv_rom" / "code_dec.bin").read_bytes()
BASE = 0x100000


def constant(m):
    o = int(m[1], 16) - BASE
    if 0 <= o <= len(CODE) - 4 and o % 4 == 0:
        v = struct.unpack_from("<i", CODE, o)[0]
        if -1000000 < v < 1000000:
            return f"{m[0]}/*{v}*/"
    return m[0]


def main():
    text = (D / "all_functions_named.c").read_text(encoding="utf-8")
    parts = re.split(r"(?m)^// ([0-9a-f]{8}) size (\d+)$", text)
    rows, out = [], []
    for k in range(1, len(parts), 3):
        addr, size, body = parts[k], int(parts[k + 1]), parts[k + 2]
        reject = body.count("-0x80000000")
        cards = list(dict.fromkeys(re.findall(r'L"([^"]+)"', body)))
        branches = body.count("if (")
        if size < 16:
            continue
        if not (reject or (cards and branches >= 20 and "FUN_003188ac(" in body)):
            continue
        body2 = re.sub(r"(?:DAT|iRam)_?([0-9a-f]{8})\b", constant, body)
        body2 = "\n".join(line for line in body2.splitlines() if "Removing unreachable block" not in line)
        out.append(f"// {addr} size {size}, rejects {reject}, cards {len(cards)}\n{body2}\n")
        rows.append([addr, size, reject, branches, len(cards), "; ".join(cards[:12])])
    (D / "ai_functions.c").write_text("".join(out), encoding="utf-8")
    rows.sort(key=lambda r: (-r[2], -r[1]))
    with open(D / "ai_functions.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["Address", "Size", "Reject scores", "Ifs", "Cards named", "Cards"])
        w.writerows(rows)
    print(len(rows), "AI candidates;", sum(1 for r in rows if r[2]), "with reject scores;", sum(1 for r in rows if r[4]), "name cards")
    for r in rows[:12]:
        print(r[0], "size", r[1], "rejects", r[2], "ifs", r[3], "cards", r[4], "|", r[5][:70])
    near = sorted(r[0] for r in rows)
    print("address spread", near[0], near[-1], [a for a in near][:14])


if __name__ == "__main__":
    main()
