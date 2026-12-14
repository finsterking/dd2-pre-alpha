"""card-fixer 2026-12-06 (commander, after EB11 Fianna / Rias): rows that call a card but do it in a looser way than the text.

Why vgsim missed Fianna / Rias: it plays every row as built (retire, look, "up to" pick, any RC) and nothing compared the
row with the card text ("reveals", "chooses" without "up to", "calls it to that RC").
Check, per ability with a call select (select number mode 2), against the text paragraph of that ability:
  reveal   text "your opponent reveals ... call" -> the ability reveals (action 8), not looks (action 9; retail
           itself looks for "you reveal", D-BT05/051)
  circle   text "to that {RC}" / "those {RC}" / "{RC} that ... is on" -> the call select lands on a chosen unit's RC
           (place 8 / 20-29 / 31-35), not any RC (place 0 / 1)
  forced   text "chooses a / chooses N" without "up to" in that sentence -> the call pick has no 0x100 ("up to") bit
           [only "your opponent ... chooses ... call" sentences without "up to" / "may call"]
    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"; python -E -X utf8 -m unittest vgsim.tests.test_text_call_shape_20261206
"""
import os
import re
import unittest

from vgsim import carddb as cdb

AUTHOR = os.environ.get("VGSIM_POOL", "").strip().lower() == "author"
CHOSEN_RC = re.compile(r"to (that|those) \{RC\}|\{RC\} (that|those) [^.]*? (is|are) on|over (that|those) ", re.I)


def paragraphs(text):
    return [p for p in re.split(r"(?=\{(?:ACT|AUTO|CONT)\})", text or "") if p.strip()]


def findings(db):
    out = []
    for c in db["cards"].values():
        paras = paragraphs(c.text)
        for a in c.abilities:
            calls = [s for st in a.st for s in st["selects"] if s.get("number", 0) & 0xFFFF == 2]
            if not calls or a.index >= len(paras):
                continue
            t = paras[a.index]
            tl = t.lower()
            if "call" not in tl:
                continue
            effs = [e.get("action") for st in a.st for e in st["effects"]]
            why = []
            if re.search(r"your opponent reveals [^.]*call", tl) and 8 not in effs and 9 in effs:   # retail itself looks for "you reveal"
                why.append("reveal: looks (9), text reveals")
            if CHOSEN_RC.search(t) and any(s.get("place", 0) in (0, 1) for s in calls):
                why.append("circle: any RC, text calls to the chosen RC")
            m = re.search(r"your opponent[^.]*?\bchooses ([^.]*)", tl)
            if (m and "call" in m.group(1) and "up to" not in m.group(0) and "may call" not in m.group(0)
                    and any(s.get("chooser", 0) & 0x100 for s in calls)):   # the opponent's pick of the card it calls
                why.append("forced: 'up to' pick, text says chooses")
            if why:
                out.append((c.code, a.index, why))
    return sorted(out)


@unittest.skipUnless(AUTHOR, "author pool only")
class TextCallShape(unittest.TestCase):
    def test_calls_as_strict_as_the_text(self):
        bad = findings(cdb.load_db())
        self.assertEqual(bad, [], f"{len(bad)} call rows looser than their text:\n" + "\n".join(map(str, bad)))


if __name__ == "__main__":
    for x in findings(cdb.load_db()):
        print(*x)
