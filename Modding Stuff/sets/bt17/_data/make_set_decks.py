"""Six BT17 "set decks" (one per clan: a Legion leader + its mate + the set's support) for the vgsim check fights, written to
sets/bt17/decks/bt17_<clan>.txt. Each core list is topped up to 50 cards / 16 triggers (at most 4 heal) / at most 4
sentinels from the game's retail vintage cards of the same clan (newest set first). Needs VGSIM_EXTRA_MODS=vintage_bt17.

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_bt17 python -E -X utf8 ../sets/bt17/_data/make_set_decks.py
"""
import collections
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WORK / "tools"))
from vgsim import carddb as cdb, decklists  # noqa: E402

assert "vintage_bt17" in os.environ.get("VGSIM_EXTRA_MODS", "")
OUT = WORK / "sets" / "bt17" / "decks"
CORE = {
    "dimension_police": ("BT17/042", 14, ["4 BT17/005", "3 BT17/019", "4 BT17/039", "4 BT17/040", "4 BT17/020", "4 BT17/041", "3 BT17/105", "3 BT17/108", "1 BT17/042", "4 BT17/112", "4 BT17/113", "4 BT17/114", "4 BT17/115"]),
    "granblue": ("BT17/133", 20, ["4 BT17/023", "3 BT17/051", "4 BT17/052", "4 BT17/053", "4 BT17/024", "4 BT17/130", "3 BT17/132", "1 BT17/133", "4 BT17/134", "4 BT17/135", "4 BT17/136"]),
    "kagero": ("BT17/031", 8, ["4 BT17/001", "2 BT17/002", "2 BT17/003", "4 BT17/011", "3 BT17/012", "2 BT17/030", "4 BT17/013", "4 BT17/068", "3 BT17/067", "1 BT17/031", "4 BT17/074", "4 BT17/076", "4 BT17/078", "4 BT17/079"]),
    "link_joker": ("BT17/050", 15, ["4 BT17/009", "2 BT17/008", "2 TD17/001", "4 TD17/005", "3 BT17/044", "3 BT17/045", "4 BT17/022", "4 BT17/021", "3 BT17/048", "1 BT17/050", "4 BT17/118", "4 BT17/128", "4 BT17/129", "4 TD17/015", "4 TD17/017"]),
    "neo_nectar": ("BT17/143", 25, ["4 BT17/010", "4 BT17/025", "4 BT17/055", "4 BT17/054", "4 BT17/026", "4 BT17/056", "3 BT17/141", "1 BT17/143", "4 BT17/144"]),
    "nova_grappler": ("BT17/038", 13, ["4 BT17/004", "4 BT17/017", "4 BT17/036", "4 BT17/037", "4 BT17/018", "4 BT17/094", "3 BT17/095", "1 BT17/038", "4 BT17/098", "4 BT17/099", "4 BT17/100", "4 BT17/101"]),
    "tachikaze": ("BT17/084", 10, ["4 BT17/015", "4 BT17/033", "4 BT17/034", "4 BT17/035", "4 BT17/016", "3 BT17/083", "2 BT17/082", "1 BT17/084", "4 BT17/085", "4 BT17/086"]),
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
        lines = [f"name: BT17 {clan.replace('_', ' ').title()} (vgsim set deck)", f"first: {first}"]
        lines += [f"{n} {cards[cid].code}  # {cards[cid].name}" for cid, n in sorted(counts.items(), key=lambda x: (-cards[x[0]].grade, cards[x[0]].code))]
        path = OUT / f"bt17_{clan}.txt"
        path.write_text("# BT17 set deck for the vgsim check fights (2026-11-07), core from BT17 / TD17, topped up with retail cards\n"
                        + "\n".join(lines) + "\n", encoding="utf-8")
        d = decklists.load(path, db, cdb.VINTAGE)
        print(path.name, sum(counts.values()), "cards, triggers", trig_n(), "problems", d.problems)


if __name__ == "__main__":
    main()
