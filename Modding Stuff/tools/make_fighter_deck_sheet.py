"""Excel sheet of every fighter and the CPU decks they play, read from the installed preset's tables (read only).
Sheets: Standard, Vintage. Output: Modding Stuff/output/reports/cpu_fighter_decks.xlsx

python -E -X utf8 make_fighter_deck_sheet.py
"""
import struct
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
sys.path[:0] = [str(HERE / "donor_modtool"), str(HERE / "deck_import")]
import decklog_import as dl  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

PLAY = dl.GAME_DEFAULT            # 2026-12-02: the play install (its archive holds retail + author + our add-on)
OUT = HERE.parent / "output" / "reports" / "cpu_fighter_decks.xlsx"
LEVELS = ("Very Hard", "Hard", "Normal", "Easy")    # achievement.tbb slots [7..10]; Very Hard, Hard, Normal seen by the user, Easy inferred
NATIONS = {v: k.title() for k, v in modtool.NATIONS.items()}
HEADERS = ["Fighter", "No.", "Level", "Recipe", "Clan" , "Nation", "Starting vanguard", "Key card", "Cards", "Deck list"]
FAN = range(47, 57)


def recipes(name):
    t = tbb.Tbb(dl.Archive(PLAY).by_path(f"table/common/deck_recipe/deck_recipe_{name}.tbb"))
    out = {}
    for k, r in enumerate(t.sections[0].rows):
        f = struct.unpack("<" + "H" * (len(r) // 2), r)
        out[f[0]] = (f, [struct.unpack("<HH", c) for c in t.sections[k + 1].rows])
    return out


def main():
    db = dl.CardDB(PLAY)
    names = tbb.Tbb(dl.Archive(PLAY).by_path("language/en/table/common/common.mbb")).sections[1]
    person = lambda n: names.strings[n - names.first] if 0 <= n - names.first < len(names.strings) else f"Character {n}"
    rows = [struct.unpack("<12H", r) for r in tbb.Tbb(dl.Archive(PLAY).by_path("table/achievement/achievement.tbb")).sections[1].rows]
    unknown = set()

    def card(i):
        c = db.cards.get(i)
        if not c:
            unknown.add(i)
            return f"Card {i}"
        return c.name

    wb = Workbook()
    wb.remove(wb.active)
    head_fill = PatternFill("solid", fgColor="1F3864")
    none_fill = PatternFill("solid", fgColor="EDEDED")
    for title, reg, kind in (("Standard", "standard", 1), ("Vintage", "vintage", 2)):
        table = recipes(reg)
        ws = wb.create_sheet(title)
        ws.append(HEADERS)
        listed = {}
        for f in rows:
            if f[1] == kind:
                listed.setdefault(f[0], []).append(f)
        for n in sorted(set(range(1, 47)) | set(FAN) | set(listed)):
            decks = [(LEVELS[s], v) for f in listed.get(n, []) for s, v in enumerate(f[7:11]) if v]
            if not decks:
                ws.append([person(n), n, "No CPU deck"] + [""] * 7)
                for c in ws[ws.max_row]:
                    c.fill = none_fill
                continue
            for level, rid in decks:
                h, cards = table[rid]
                cards = sorted(cards, key=lambda x: (-(db.cards[x[0]].grade if x[0] in db.cards else -1), x[0]))
                ws.append([person(n), n, level, rid, modtool.CLAN_NAMES.get(h[2], "") if h[2] else "", NATIONS.get(h[1], "") if h[1] else "",
                           card(h[9]), card(h[3]), sum(c[1] for c in cards), "; ".join(f"{c[1]}x {card(c[0])}" for c in cards)])
        for c in ws[1]:
            c.font = Font(name="Arial", bold=True, color="FFFFFF")
            c.fill = head_fill
            c.alignment = Alignment(vertical="center")
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name="Arial", size=10)
                c.alignment = Alignment(vertical="top", wrap_text=c.column == 10)
        for col, w in zip("ABCDEFGHIJ", (26, 6, 12, 8, 20, 18, 34, 34, 7, 120)):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        print(title, ws.max_row - 1, "rows;", sum(1 for r in ws.iter_rows(min_row=2, values_only=True) if r[2] == "No CPU deck"), "without a deck;",
              "deck sizes", sorted({r[8] for r in ws.iter_rows(min_row=2, values_only=True) if r[8]}))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print("unknown cards:", sorted(unknown)[:20], len(unknown))
    print(OUT)


if __name__ == "__main__":
    main()
