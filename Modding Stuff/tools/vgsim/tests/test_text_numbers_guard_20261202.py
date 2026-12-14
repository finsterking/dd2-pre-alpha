"""Text-vs-row number guard (2026-12-02, user: "make sure as many bugs are caught as possible"): the numbers printed in OUR cards'
text must be in their rows, as INSTALLED (VGSIM_POOL=author) or as the add-on ships the built test mods (+ VGSIM_EXTRA_MODS).
Per card (text segments are not mapped to rows: hidden / granted rows and keyword rows break the order; every row of the card counts):
  - costs: each Counter Blast / Soul Blast / Energy Blast amount the text prints ({CB:2}, {CB:2}-card .., "Counter-Blast 4",
    "SB2") must be a cost entry of that type in some row, and each such cost entry must be printed (cost types: interp.COSTS
    1 CB, 2 / 24 SB, 36 EB; a "Soul Blast 1 or more" entry (22) or a number >= 99 (number resolver) skips that check);
  - {POWER}N / {CRIT}N / {SHIELD}N amounts must appear as a number in some row (effect amounts, counts, numbers).
Reminder text in parentheses and quoted cost references ('cost "{CB:4}" or more') are ignored. A card is ours when a file in
sets/*/cards has its id AND its name (our test-mod ids overlap the author's cards). Most findings are abilities whose row is
empty or missing (cleared INEXACT rows): the printed numbers then exist nowhere. ALLOW holds proven-OK shapes with the reason.
2026-12-03 (card-fixer-2's triage of the 116, text_numbers_triage_20261202.md): (1) a number printed in an ability that is
PARKED (notes/sets/g_parked_abilities.json, a reason given) or closed "INEXACT" in its card file is a KNOWN gap, not a finding
(known_findings() lists them); (2) power filter values (filter types 26-31, also trigger filters) count as row numbers; (3) only
a cost printed inside [...] is a cost ("You may {CB:1}. If you do" / a granted AUTO's "{SB:2}." are effect steps).

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
    python -E -X utf8 lane.py run light --who NAME -- python -E -X utf8 -m unittest vgsim.tests.test_text_numbers_guard_20261202
"""
import json
import re
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip

COST_TYPES = {"CB": {1}, "SB": {2, 24}, "EB": {36}}
SKIP_TYPES = {"SB": {22}}                      # "Soul Blast 1 or more": any printed SB amount is fine
WORDS = {"CB": "Counter", "SB": "Soul", "EB": "Energy"}
STATS = ("POWER", "CRIT", "SHIELD")
ALLOW = {(14777, "cost", "SB1"): "EB08/027: the source text has no cost; SB1 kept on purpose (card-fixer close, eb07)"}
POWER_FILTERS = range(26, 32)                  # selector / trigger filter types whose value is a power (vgdd2-engine-selectors)


def known_texts():
    """{card id: [ability text]} of our abilities that are PARKED (a reason) or closed INEXACT: their numbers are known gaps"""
    parked = {}
    try:
        parked = json.loads((cdb.WORK / "notes" / "sets" / "g_parked_abilities.json").read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        pass
    parked = {k for k, v in parked.items() if not k.startswith("_") and str(v).strip()}
    out = {}
    for p in (cdb.WORK / "sets").glob("*/cards/*/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError):
            continue
        if not isinstance(d, dict) or not isinstance(d.get("id"), int):
            continue
        for i, a in enumerate(d.get("abilities") or []):
            if not isinstance(a, dict):
                continue
            close = str(a.get("_close", ""))            # INEXACT / PARKED closes, or "exact (the granted ... row is
            if f"{d.get('code')}#{i}" in parked or close.startswith(("INEXACT", "PARKED")) or (   # INEXACT)" (G-BT12/018)
                    "INEXACT" in close and "granted" in close):
                out.setdefault(d["id"], []).append(re.sub(r"\([^()]*\)", "", a.get("text") or ""))
    return out


def ours(db):
    """{card id} of our cards in db: a sets/*/cards file with that id and the same name"""
    out = set()
    for p in (cdb.WORK / "sets").glob("*/cards/*/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError):
            continue
        c = db["cards"].get(d.get("id")) if isinstance(d.get("id"), int) else None
        if c is not None and c.name == d.get("name"):
            out.add(c.id)
    return out


def _text(c):
    t = re.sub(r"\([^()]*\)", "", c.text or "")              # reminder text
    return re.sub(r'"\{[A-Z]+:\d+\}"', "", t)                 # quoted cost references (G-BT07/104 'cost "{CB:4}" or more')


def bracketed(text):
    """the cost brackets of a text: only a cost printed inside [...] is a cost (guard suggestion 3, 2026-12-03)"""
    return " ".join(re.findall(r"\[([^\[\]]*)\]", text))


def printed_costs(text, k):
    t = re.sub(r"reduced by \{" + k + r":\d+\}", "", text)
    n = {int(x) for x in re.findall(r"\{" + k + r":(\d+)\}", t)}
    n |= {int(x) for x in re.findall(WORDS[k] + r"[- ]Blast[ (]*(\d+)", t)}
    return n | {int(x) for x in re.findall(r"(?<![A-Za-z{])" + k + r" ?(\d+)(?!\d)", t)}   # BT15 "[{CB:3} & SB2]"


def row_costs(c, k):
    """amounts of the card's cost entries of type k; None = a dynamic entry (no check)"""
    out = set()
    for a in c.abilities:
        for st in a.st:
            for e in st["costs"]:
                t, n = ip.cost_parts(e)
                if t in SKIP_TYPES.get(k, ()) or (t in COST_TYPES[k] and n >= 99):
                    return None
                if t in COST_TYPES[k]:
                    out.add(n)
    return out


def row_numbers(c):
    out = set()
    for a in c.abilities:
        for t in getattr(a, "trig", None) or []:          # a trigger's power filter (G-CHB02/068: 20000)
            for f in ("filter", "filter2"):
                if isinstance(t.get(f), int) and t[f] & 0xFFFF in POWER_FILTERS and isinstance(t.get(f + "_value"), int):
                    out.add(t[f + "_value"])
        for st in a.st:
            for lst in st.values():
                for e in lst:
                    for f in ("amount", "amount2", "count", "number", "replace_value", "while_value"):
                        v = e.get(f)
                        if isinstance(v, int):
                            out |= {v, v & 0xFFFF, v >> 16}
                    for f, v in e.items():                # power filter values (types 26-31): G-BT14/029 7000
                        if re.search(r"filter\d?$", f) and isinstance(v, int) and v & 0xFFFF in POWER_FILTERS:
                            fv = e.get(f + "_value")
                            if isinstance(fv, int):
                                out.add(fv)
    return out


def _known(c, kind, tok, known):
    """the finding's number is printed in a parked / INEXACT ability of the card (a known gap)"""
    for t in known.get(c.id, ()):
        if kind == "cost" and int(re.sub(r"\D", "", tok)) in printed_costs(t, tok[:2]):
            return True
        if kind == "amount":
            stat, n = re.match(r"([A-Z]+)(\d+)", tok).groups()
            if re.search(r"\{" + stat + r"\}\+?" + n + r"(?!\d)", t):
                return True
    return False


def findings(db, mine, known=None, want_known=False):
    """the guard's findings; known = known_texts() (None: no known gaps); want_known: return the known ones instead"""
    known = known or {}
    bad = []
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.id not in mine or not c.text:
            continue
        text = _text(c)
        for k in COST_TYPES:
            have = row_costs(c, k)
            if have is None:
                continue
            want = printed_costs(bracketed(text), k)     # a printed COST = inside [...] (an unbracketed "you may {CB:1}"
            seen = printed_costs(text, k)                # is an effect step; a row may still pay it as a later step's cost:
            bad += [(c, "cost", f"{k}{n}", f"text prints {k} {n}, rows pay {k} {sorted(have)}") for n in sorted(want - have)]
            bad += [(c, "cost", f"{k}{n}", f"rows pay {k} {n}, text prints {k} {sorted(seen)}") for n in sorted(have - seen)]
            #                                              G-EB03/013, or the text lost its "[": G-BT14/009)
        nums = row_numbers(c)
        for tok in STATS:
            for n in sorted({int(x) for x in re.findall(r"\{" + tok + r"\}\+?(\d+)", text)} - nums):
                bad.append((c, "amount", f"{tok}{n}", f"text prints {{{tok}}}{n}, no row has {n} (ability not encoded?)"))
    return [f"{c.code} {c.id}: {why}" for c, kind, tok, why in bad
            if (c.id, kind, tok) not in ALLOW and _known(c, kind, tok, known) == want_known]


def known_findings(db=None):
    """the findings that are known gaps (parked / INEXACT abilities), for a report"""
    db = db or cdb.load_db()
    return findings(db, ours(db), known_texts(), want_known=True)


class TextNumbers(unittest.TestCase):
    def test_printed_numbers_are_in_the_rows(self):
        if cdb.POOL != "author":
            self.skipTest("run with VGSIM_POOL=author (the rows as installed / as the add-on ships them)")
        db = cdb.load_db()
        bad = findings(db, ours(db), known_texts())
        self.assertFalse(bad, f"{len(bad)} printed number(s) not in the card's rows:\n" + "\n".join(bad))

    def test_guard_bites(self):
        """self-check: G-BT04/032 Dione's shape (text {CB:1} & Soul Charge 3, row pays SB 3) is caught both ways; a {POWER}
        amount no row holds is caught; reminders, quoted references and 'SB2' are read right"""
        ab = type("A", (), {"index": 1, "st": [{"costs": [{"cost": 3 << 16 | 2}], "effects": [{"action": 1, "amount": 5000}]}]})()
        card = type("C", (), {"id": 1, "code": "X/001", "abilities": [ab],
                              "text": "{AUTO}:[{CB:1} & Soul Charge 3] this unit gets {POWER}5000 and {CRIT}1."})()
        db = {"cards": {1: card}}
        self.assertEqual(len(findings(db, {1})), 3)       # CB1 missing, SB3 not printed, CRIT1 nowhere
        ab.st[0]["costs"] = [{"cost": 1 << 16 | 1}]
        card.text = '{ACT}:[{CB:1}] gets {POWER}5000 (a reminder: {POWER}10000). Costs "{SB:6}" or more.'
        self.assertEqual(findings(db, {1}), [])
        ab.st[0]["costs"].append({"cost": 2 << 16 | 2})
        card.text = "{ACT}:[{CB:1} & SB2] gets {POWER}5000."
        self.assertEqual(findings(db, {1}), [])
        # 2026-12-03 rules: an unbracketed "{CB:1}" is an effect step, not a cost; a power filter value is a row number; a
        # number printed in a parked / INEXACT ability is a known gap (not a finding, listed by want_known)
        ab.st[0]["costs"] = []
        card.text = "{AUTO}:You may {CB:1}. If you do, this unit gets {POWER}5000."
        self.assertEqual(findings(db, {1}), [])
        ab.st[0]["selects"] = [{"filter": 26, "filter_value": 7000}]
        card.text = "{CONT}:Your units with {POWER}7000 or greater get {POWER}5000."
        self.assertEqual(findings(db, {1}), [])
        card.text = "{AUTO}:[{CB:2}] this unit gets {POWER}5000."
        self.assertEqual(len(findings(db, {1})), 1)
        known = {1: ["{AUTO}:[{CB:2}] this unit gets {POWER}5000."]}
        self.assertEqual(findings(db, {1}, known), [])
        self.assertEqual(len(findings(db, {1}, known, want_known=True)), 1)


if __name__ == "__main__":
    unittest.main()
