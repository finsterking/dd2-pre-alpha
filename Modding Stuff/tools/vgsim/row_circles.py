"""Rows on circle 22 that can never hear their event (gfix-checker-2 2026-11-21).

Circle 22 = the FIRST FACE-DOWN copy in the G zone (gunits.c G guardians: the call row on event 311). Circle 23 = FACE UP in
the G zone (gc1.c, the G-zone AUTO's circle). A circle-22 row on any other event is heard only while the card is face down,
so a "when this card is put into the G zone (face up)" row never triggers. Caught: G-SD01/001 Thunderbolt #3 (SD01 0.1.2,
event 1955, inherited the Super row's 22): 3174 "not in its zone" in fights, thunderbolt_probe.py --c23 works.

    cd "Modding Stuff/tools" && python -E -X utf8 -m vgsim.row_circles      (VGSIM_EXTRA_MODS for the overlay)
shortcut: event 311 is the only event allowed on circle 22; add one here when a real face-down G zone row needs it.
"""
from __future__ import annotations

import sys

FACE_DOWN_OK = {311}


def bad_circle22(card):
    """[(ability index, events)] for circle-22 rows on an event other than the G guardian call"""
    return [(a.index, [e & 0xFFFF for e in a.events]) for a in card.abilities
            if 22 in (a.circles or ()) and a.events and {e & 0xFFFF for e in a.events} - FACE_DOWN_OK]


def main():
    from . import carddb as cdb
    n = 0
    for _cid, card in sorted(cdb.load_db()["cards"].items()):
        for i, evs in bad_circle22(card):
            n += 1
            print(f"{card.code}#{i}: circle 22 (face down in the G zone) on event(s) {evs}: heard only while face down; "
                  f"face up = circle 23")
    print(f"{n} finding(s)")
    return n


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
