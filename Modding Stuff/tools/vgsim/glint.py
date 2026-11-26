"""Static lint for row patterns that broke in game (2026-11-18, G-BT02/033 Phoeniciax and G-BT02/008 Bigbelly; 2026-11-10
BT13/020 Chatnoir). Reads the card cache of the current pool; no fights.

    python -E -X utf8 -m vgsim.glint [CODE_REGEX]          (VGSIM_POOL / VGSIM_EXTRA_MODS pick the pool)

L1 a G unit schedules a delayed row (action 25 / 65) on "this card" (0x23): lost in game when it returns to the G zone.
L2 the attacker zone (0x20) with a qualifier low: the game IGNORES it (2026-11-18 user: G-BT02/008 #3 "same column"
   drew for a left-RC unit), so the row does less checking than its text says. 0xE (opponent's) not listed: unproven.
L3 a GIVEN row (another row hands it out with action 88) schedules a delayed row that targets 0x86 "those chosen": empty in game.
L4 the text promises something "at the end of (that) turn", outside a quoted ability, but no row of the card can
   run then (no action 25 / 65, no event 35 / 70 / end-of-battle row).
L5 a row another row GIVES (action 88) is not hidden (kind != 0): it is also a live AUTO / CONT of the card itself, with
   no cost or condition of its giver (2026-11-18 EB12/002 #3 "+5000 to front-row Witch" applied without the SB6;
   every other given row in both pools is kind 0).
L6 a condition that counts this ability's results (interp.RESULT_COUNT) with a count but compare 0: always true, the
   printed "if N ..." is lost (2026-11-18 G-BT04/082, G-LD01/001: the Super import kept their 227).
L7 condition kind 5 with a compare other than >= (low word 2-6): kind 5 only tests ">= count", so e.g. their compare 5
   (== 0, "if you do NOT") is lost and the branch runs with its opposite (2026-11-18 G-FC01/012 / 014; kind 6 = none).
L8 the text gives an "{ACT}" but the row gives it with action 88 (AUTO grant): the game gives ACTs with 363 (status 154
   AppendStartupAbility, retail BT06/059); with 88 the ACT is never offered (2026-11-18 G-BT04/010 / 035, G-BT06/103).
"""
import re
import sys

from . import carddb as cdb
from . import codebook as cb
from . import interp as ip

END = re.compile(r"at the (?:end|beginning) of (?:(?:that|the) )?(?:turn|end phase)", re.I)   # end-of-battle triggers
#                                                   use their own battle-end events (11 / 21 / 123 / 160 / 305): not here
END_EVENTS = {35, 70, 36, 37}


def given_rows(card):
    return {e["amount"] for a in card.abilities for s in a.st for e in s["effects"] if e.get("action") == 88}


def lint(card):
    out = []
    texts = cb.ability_texts(card)
    given = given_rows(card)
    rows = {a.index: a for a in card.abilities}
    for a in card.abilities:
        if a.index in given and a.kind != 0 and card.type in (cdb.T_UNIT, cdb.T_TRIGGER, cdb.T_G) and                 any(s["effects"] for s in a.st):              # an empty marker row (G-TCB01 Engorge) does nothing; an order
            #                                                      (retail DZ-BT04/058 #1) is never on a circle
            out.append(("L5", a.index, f"given row (action 88) has kind {a.kind}: live on this card itself; set kind 0"))
        for s in a.st:
            for e in s["effects"]:
                hi = e.get("target", 0) >> 16
                if e.get("action") in (25, 65):
                    if card.type == cdb.T_G and hi == 0x23:
                        out.append(("L1", a.index, "G unit schedules a delayed row on 'this card' (0x23): lost when it "
                                                   "returns to the G zone"))
                    d = rows.get(e.get("amount"))
                    if a.index in given and d is not None and any(x.get("target", 0) >> 16 == 0x86
                                                                  for st in d.st for x in st["effects"]):
                        out.append(("L3", a.index, f"given row schedules #{d.index}, which targets 0x86 'those chosen' "
                                                   "(empty in game for a given scheduler)"))
            for c in s["conditions"]:
                k, cc = c.get("kind", 0), c.get("count_compare", 0) & 0xFFFF
                if k in ip.RESULT_COUNT and c.get("count", 0) and cc == 0:
                    out.append(("L6", a.index, f"condition {k} counts results with count {c.get('count')} but compare 0: "
                                               "always true"))
                if k == 5 and cc in (2, 3, 4, 5, 6):
                    out.append(("L7", a.index, f"condition kind 5 with compare {cc}: ignored (kind 5 = '>= count'); "
                                               "'none' is kind 6"))
            for part in ("conditions", "selects", "effects", "costs"):
                for e in s[part]:
                    for f in ("zone", "target"):
                        z = e.get(f, 0)
                        if z >> 16 == 0x20 and z & 0xFFFF not in (0, 1, 0xE):
                            out.append(("L2", a.index, f"attacker zone {hex(z)} in {part}: the game ignores qualifier {hex(z & 0xFFFF)}"))
    for i, t in texts.items():
        if re.search(r'gets? "(?:\w+-)?\{ACT\}', t or "") and rows.get(i) is not None and \
                any(e.get("action") == 88 for s in rows[i].st for e in s["effects"]):
            out.append(("L8", i, "text gives an {ACT} but the row uses action 88 (AUTO grant): the game needs 363"))
        own = re.sub(r'"\{(AUTO|ACT|CONT)\}.*?"', '"GRANT"', t or "")
        own = re.sub(r"\([^)]*\)", " ", own)                 # reminder text: (... At the end of the turn, return it face up)
        if END.search(own):
            can = any(e.get("action") in (25, 65) for a in card.abilities for s in a.st for e in s["effects"]) or \
                any((ev & 0xFFFF) in END_EVENTS for a in card.abilities for ev in a.events)
            if not can:
                out.append(("L4", i, "text acts at the end of the turn / battle, but no row of the card runs then"))
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    pat = re.compile(argv[0] if argv else r"^G-")
    db = cdb.load_db()
    n = 0
    for c in sorted(db["cards"].values(), key=lambda c: c.code):
        if not pat.search(c.code):
            continue
        for rule, idx, why in lint(c):
            n += 1
            print(f"{rule}  {c.code} #{idx}  {c.name}: {why}")
    print(f"{n} findings", file=sys.stderr)


if __name__ == "__main__":
    main()
