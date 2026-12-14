"""GATE: a shipped G set may not hold a text-only / _fallback / _todo ability unless it is PARKED with a reason
(gfix round 2, 2026-11-21, user: "make sure none of the cards come back as text only").

Parked list: Modding Stuff/notes/sets/g_parked_abilities.json ({"CODE#i": "reason"}; an empty reason does not count).
The rules for "text only" / "TODO" are the ones tools/missing_effects.py uses (it imports gap_kinds from here).

    python -E -X utf8 text_only_gate.py --set g_bt08_absolute_judgment     (run_set step "text_gate", G sets only)
    python -E -X utf8 text_only_gate.py --cards <data/addon/cards>         (add-on precheck: check_addon_build.py, G-* files)
Exit 1 + one line per unparked row; exit 0 otherwise.
shortcut: G cards only (codes starting "G-"); vintage sets keep their own text-only rows, extend PREFIX to gate them too.
"""
import argparse
import glob
import json
import os
import re
import sys

MS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))       # Modding Stuff
# 1.8.30 (pack-lead-6): VGDD2_PARKED_FILE = the copy frozen at pack time, so park edits after the freeze cannot change the check
PARKED = os.environ.get("VGDD2_PARKED_FILE") or os.path.join(MS, "notes", "sets", "g_parked_abilities.json")
PREFIX = "G-"
_BT17 = os.path.join(MS, "output", "addon", "engine_vt74", "src", "bt17.c")   # the shipped engine (vt74 since 2026-11-24, DZ-BT12.3.0: G-EB01..G-BT04 LB4 ids +11000 again)


def lb4_ids():
    """LB4 enablers work by card id in the shipped engine (bt17.c g_bt17_lb_ids): their text-only row is exact"""
    t = open(_BT17, encoding="utf8").read()
    return {int(x) for x in re.findall(r"\d{5}", t.split("g_bt17_lb_ids[] = {", 1)[1].split("};", 1)[0])}


def gap_kinds(spec, lb4=frozenset()):
    """[(ability index, "TODO" | "text only" | "rough: ...")] of one card spec"""
    out = []
    lb4_card = spec.get("id") in lb4
    for i, a in enumerate(spec.get("abilities", [])):
        if lb4_card and "LB4 enabler" in str(a.get("_note", "")) + str(a.get("_close", "")):
            continue                                       # exact by card id
        close = str(a.get("_close", ""))
        if a.get("_todo") and str(a.get("text", "")).startswith("("):
            continue                                       # reminder text only (heal limit, stride, ride deck rules)
        if a.get("_todo"):
            out.append((i, "TODO"))
        elif a.get("_fallback") or close.startswith("text") or "text only" in close:
            out.append((i, "text only"))
        elif close.startswith("INEXACT"):
            out.append((i, "rough: " + close[8:90].strip(": ")))
    return out


def load_parked(path=PARKED):
    d = json.load(open(path, encoding="utf8")) if os.path.exists(path) else {}
    return {k: v for k, v in d.items() if not k.startswith("_") and str(v).strip()}


def unparked(files, parked, lb4, seen_parked=None):
    """[(code#i, kind, name)] text-only / TODO rows of the G cards in `files` that are not parked with a reason; the parked
    ones found go to `seen_parked` (a list) when given, so every report can show them on their own lines"""
    out = []
    for f in sorted(files):
        try:
            spec = json.load(open(f, encoding="utf8"))
        except Exception as e:                             # a broken shipped file is a gate failure too
            out.append((os.path.basename(f), f"unreadable: {e}", ""))
            continue
        code = spec.get("code", "")
        if not code.startswith(PREFIX):
            continue
        for i, kind in gap_kinds(spec, lb4):
            if kind.startswith("rough"):
                continue
            if f"{code}#{i}" in parked:
                if seen_parked is not None:
                    seen_parked.append((f"{code}#{i}", kind, spec.get("name", "")))
            else:
                out.append((f"{code}#{i}", kind, spec.get("name", "")))
    return out


def report_parked(seen, parked):
    """the parked rows, one line each, in every report (coordinator: the remaining list stays visible)"""
    for key, kind, name in seen:
        print(f"  PARKED {key} {name}: {kind} - {parked[key]}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--set", help="folder under Modding Stuff/sets")
    g.add_argument("--cards", help="a folder of shipped card specs (add-on data/addon/cards)")
    a = ap.parse_args(argv)
    files = (glob.glob(os.path.join(MS, "sets", a.set, "cards", "**", "*.json"), recursive=True) if a.set
             else glob.glob(os.path.join(a.cards, "*.json")))
    parked = load_parked()
    seen = []
    bad = unparked(files, parked, lb4_ids(), seen)
    report_parked(seen, parked)
    for key, kind, name in bad:
        print(f"  {key} {name}: {kind}, not parked (park it with a reason in notes/sets/g_parked_abilities.json + a board post)")
    print(f"text-only gate: {len(bad)} unparked text-only / TODO row(s) in {len(files)} card file(s); {len(seen)} parked here "
          f"({len(parked)} on the list)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
