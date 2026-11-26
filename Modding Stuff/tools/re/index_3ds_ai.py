"""Index of the 3DS games' AI -> output/rom_research/ai_3ds_index.csv: every decompiled script with the cards it names, plus Ride to Victory's lists of card names in its compiled code
(output/rom_research/rtv_ai_native.txt: that game has no AI scripts). Game-derived: keep local.

python -E -X utf8 index_3ds_ai.py
"""
import collections
import csv
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "output"
QUOTED = re.compile(r"'([^'\n]*[゠-ヿ぀-ゟ一-鿿][^'\n]*)'")
SKIP = re.compile(r"[、。：\n]|した時|から|能力|を|場合")


def scripts():
    for game, folder, kinds in (("VGG", "vgg_ai_decompiled", {"": "deck"}),
                                ("Lock On Victory", "lov_ai_decompiled", {"clan": "clan", "chara": "character", "recipe": "deck", "common": "common"})):
        for sub, kind in kinds.items():
            for f in sorted((OUT / folder / sub).glob("*.txt")):
                if not f.name.startswith("_"):
                    yield game, kind, f


def rtv_native():
    code = (OUT / "rom_research" / "rtv_rom" / "code_dec.bin").read_bytes()
    limit = code.find(b"\xda\x8b\x57\x00")     # the first data table; before it is compiled code with its text
    names = []
    for m in re.finditer(rb"(?:[\x40-\xff]\x30|[\x00-\xff][\x4e-\x9f]|[\x00-\xff]\xff|\x20\x00|\x00\x30){3,40}\x00\x00", code[:limit if limit > 0 else 0x3c0000]):
        if m.start() % 2:
            continue
        s = m.group()[:-2].decode("utf-16le", "ignore").lstrip("￿")
        if re.search(r"[゠-ヿ]", s):
            names.append((m.start(), s))
    groups, cur = [], []
    for o, s in names:
        if cur and o - cur[-1][0] > 260:
            groups.append(cur)
            cur = []
        cur.append((o, s))
    groups.append(cur)
    return [g for g in groups if len(g) >= 2]


def main():
    rows = []
    for game, kind, f in scripts():
        text = f.read_text(encoding="utf-8")
        cards = collections.Counter(s for s in QUOTED.findall(text) if not SKIP.search(s) and len(s) < 40)
        first = text.split("\n", 1)[0]
        clan = re.search(r"clan/([a-z0-9_]+)", first)
        funcs = sum(1 for line in text.splitlines() if line.startswith("function "))
        rows.append([game, kind, f.stem, clan[1] if clan else "", funcs, len(cards), "; ".join(c for c, _ in cards.most_common(12)), f.relative_to(OUT).as_posix()])
    groups = rtv_native()
    with open(OUT / "rom_research" / "rtv_ai_native.txt", "w", encoding="utf-8") as h:
        for g in groups:
            h.write(f"{g[0][0] + 0x100000:#x}: " + " | ".join(s for _, s in g) + "\n")
    with open(OUT / "rom_research" / "ai_3ds_index.csv", "w", newline="", encoding="utf-8-sig") as h:
        w = csv.writer(h)
        w.writerow(["Game", "Kind", "File", "Clan header", "Functions", "Cards named", "Most named cards", "Path"])
        w.writerows(rows)
    print(len(rows), "scripts", collections.Counter((r[0], r[1]) for r in rows).most_common(), ";", len(groups), "Ride to Victory card lists")


if __name__ == "__main__":
    main()
