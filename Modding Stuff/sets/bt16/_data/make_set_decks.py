"""Six BT16 "set decks" (one per clan: a Legion leader + its mate + the set's support) for the vgsim check fights, written to
sets/bt16/decks/bt16_<clan>.txt. Each core list is topped up to 50 cards / 16 triggers (at most 4 heal) / at most 4
sentinels from the game's retail vintage cards of the same clan (newest set first). Needs VGSIM_EXTRA_MODS=vintage_bt16.

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_bt16 python -E -X utf8 ../sets/bt16/_data/make_set_decks.py
"""
import collections
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WORK / "tools"))
from vgsim import carddb as cdb, decklists  # noqa: E402

assert "vintage_bt16" in os.environ.get("VGSIM_EXTRA_MODS", "")
OUT = WORK / "sets" / "bt16" / "decks"
CORE = {
    "royal_paladin": ("BT16/032", 2, ["4 BT16/001", "2 BT16/002", "4 TD14/005", "4 BT16/029", "3 BT16/027", "4 BT16/014",
                                      "4 BT16/030", "3 BT16/062", "3 BT16/063", "1 BT16/032", "4 BT16/068",
                                      "4 BT16/069", "4 BT16/070"]),
    "gold_paladin": ("BT16/038", 6, ["4 BT16/004", "2 TD16/001", "4 TD16/006", "4 BT16/036", "3 BT16/037", "4 BT16/017",
                                     "4 BT16/078", "3 BT16/082", "3 TD16/009", "1 BT16/038", "4 BT16/084",
                                     "4 BT16/085", "4 TD16/014", "4 TD16/017"]),
    "narukami": ("BT16/045", 12, ["4 BT16/005", "2 BT16/018", "4 BT16/019", "3 BT16/040", "4 BT16/091", "4 BT16/021",
                                  "4 BT16/044", "3 BT16/100", "3 BT16/101", "1 BT16/045", "4 BT16/106",
                                  "4 BT16/107", "4 BT16/108", "4 BT16/111"]),
    "link_joker": ("BT16/050", 15, ["3 BT16/008", "3 BT16/009", "4 BT16/046", "4 BT16/120", "3 BT16/047", "4 BT16/022",
                                    "4 BT16/124", "3 BT16/048", "3 BT16/049", "1 BT16/050", "2 BT16/126", "4 BT16/127",
                                    "4 BT16/128", "4 BT16/129", "4 BT16/132"]),
    "spike_brothers": ("BT16/138", 16, ["3 BT16/023", "3 BT16/024", "4 BT16/051", "4 BT16/052", "3 BT16/136", "4 BT16/025",
                                        "4 BT16/053", "4 BT16/137", "1 BT16/138", "4 BT16/139", "4 BT16/140"]),
    "aqua_force": ("BT16/144", 22, ["4 BT16/010", "2 BT16/054", "4 BT16/056", "4 BT16/055", "4 BT16/026", "4 BT16/142",
                                    "4 BT16/143", "2 BT16/141", "1 BT16/144"]),
}
WANT = {3: 8, 2: 11, 1: 14}                                    # grades 3 / 2 / 1 (sentinels in grade 1), grade 0 = 17


def main():
    db = cdb.load_db()
    cards = db["cards"]
    by_code = {c.code: c.id for c in cards.values()}
    order = cdb_order = sorted((c for c in cards.values() if c.reg == cdb.VINTAGE and not c.mod and c.type in (1, 2)),
                               key=lambda c: -c.id)
    for clan, (first, clan_id, core) in CORE.items():
        counts = collections.Counter()
        for line in core:
            n, code = line.split()
            counts[by_code[code]] += int(n)
        def grade_n(g, trig=None):
            return sum(n for cid, n in counts.items() if cards[cid].grade == g and (trig is None or bool(cards[cid].trigger) == trig))
        trig_n = lambda: sum(n for cid, n in counts.items() if cards[cid].trigger)          # noqa: E731
        heal_n = lambda: sum(n for cid, n in counts.items() if cards[cid].trigger == cdb.TR_HEAL)   # noqa: E731
        pool = [c for c in order if c.clan == clan_id]
        for c in pool:                                         # triggers first: 16, at most 4 heal
            if trig_n() >= 16:
                break
            if c.trigger and c.grade == 0 and counts[c.id] == 0 and (c.trigger != cdb.TR_HEAL or heal_n() < 4) \
                    and c.trigger_power < 100000000:
                counts[c.id] = min(4, 16 - trig_n())
        for g, want in WANT.items():
            for c in pool:
                if grade_n(g) >= want:
                    break
                if c.grade == g and not c.trigger and counts[c.id] == 0 and "Sentinel" not in (c.text or ""):
                    counts[c.id] = min(4, want - grade_n(g))
        lines = [f"name: BT16 {clan.replace('_', ' ').title()} (vgsim set deck)", f"first: {first}"]
        lines += [f"{n} {cards[cid].code}  # {cards[cid].name}" for cid, n in sorted(counts.items(), key=lambda x: (-cards[x[0]].grade, cards[x[0]].code))]
        path = OUT / f"bt16_{clan}.txt"
        path.write_text("# BT16 set deck for the vgsim check fights (2026-11-07), core from BT16 / TD16, topped up with retail cards\n"
                        + "\n".join(lines) + "\n", encoding="utf-8")
        d = decklists.load(path, db, cdb.VINTAGE)
        print(path.name, sum(counts.values()), "cards, triggers", trig_n(), "problems", d.problems)


if __name__ == "__main__":
    main()
