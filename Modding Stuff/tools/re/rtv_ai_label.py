"""Put card names into Ride to Victory's decompiled C and rank the functions that use them -> output/rom_research/rtv_ai_decompiled/all_functions_named.c, card_functions.csv.

python -E -X utf8 rtv_ai_label.py
"""
import collections
import csv
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output"
D = OUT / "rom_research" / "rtv_ai_decompiled"
NAMES = {}
for line in (OUT / "rom_research" / "rtv_rom" / "seeds.names.txt").read_text(encoding="utf-8").splitlines():
    a, s = line.split(" ", 1)
    NAMES[a[-6:]] = s
REF = re.compile(r"\b(?:u_|L_|s_|DAT_|PTR_|UNK_|LAB_|&)?[A-Za-z_0-9]*?_?00([0-9a-f]{6})\b")


def main():
    text = (D / "all_functions.c").read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"(?m)^// ([0-9a-f]{8}) size (\d+)$", text)
    rows, out = [], []
    calls_with_name = collections.Counter()
    for k in range(1, len(parts), 3):
        addr, size, body = parts[k], int(parts[k + 1]), parts[k + 2]
        used = []

        def sub(m):
            s = NAMES.get(m[1])
            if s is None:
                return m[0]
            used.append(s)
            return f'L"{s}"'

        body2 = REF.sub(sub, body)
        for m in re.finditer(r'(FUN_[0-9a-f]+)\([^;\n]*L"', body2):
            calls_with_name[m[1]] += 1
        out.append(f"// {addr} size {size}\n{body2}")
        if used:
            rows.append([addr, size, len(used), len(set(used)), body2.count("if ("), body2.count("switch"), "; ".join(list(dict.fromkeys(used))[:10])])
    (D / "all_functions_named.c").write_text("".join(out), encoding="utf-8")
    rows.sort(key=lambda r: -r[3])
    with open(D / "card_functions.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["Address", "Size", "Name uses", "Different cards", "Ifs", "Switches", "Cards"])
        w.writerows(rows)
    print(len(parts) // 3, "functions;", len(rows), "name cards;", sum(r[2] for r in rows), "name uses of", len(NAMES), "names")
    print("functions called with a card name:", calls_with_name.most_common(10))
    for r in rows[:14]:
        print(r[0], "size", r[1], "uses", r[2], "cards", r[3], "ifs", r[4], "|", r[6][:90])
    print(collections.Counter(min(r[3], 10) for r in rows).most_common())


if __name__ == "__main__":
    main()
