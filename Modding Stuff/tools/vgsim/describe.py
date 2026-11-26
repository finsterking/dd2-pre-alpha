"""Row back to text (2026-11-09, user: "do all 4"): every mod row rendered as the plain things its effects do (draw, retire,
lock, call, stand, into the soul, into the hand, look at the top, ...) and diffed against the same things read from the
printed text. textcheck.py compares numbers and headers (costs, amounts, events, circles); this compares WHAT happens, the
class of bug where a row works perfectly but does something else ("a row that is consistent and wrong").
Each concept's mismatch rate on retail rows of the same regulation is printed with it: a mismatch retail never has is a strong
lead, one retail has all the time is a wording quirk.

    python -E -X utf8 -m vgsim describe [--mod MOD] [--card CODE]      (with VGSIM_EXTRA_MODS for mods that are not installed)
"""
import collections
import re

from . import carddb as cdb
from . import interp as ip
from . import textcheck as tc

# concept -> (actions that do it, text pattern on the effect part of the printed text)
CONCEPTS = {
    "draw": ({5, 208}, r"\bdraws?\b|activate persona ride"),        # 208 = activate persona ride (it draws)
    "soul charge": ({7}, r"\{SC:\d+\}|soul charge"),
    "power": ({1, 55, 56, 107, 208, 269, 380}, r"\{POWER\}|\[power\]|\{i:11\}(?! is \d)|activate persona ride"),   # "{i:11} is N or greater" = a condition
    # what a per-X amount counts (2026-11-11 user: Maddan's "each of your other units" was action 55 = rear-guards only)
    "per unit": (tc.UNIT_PERX, r"for each of your (?:other )?units"),
    "per rear-guard": (tc.RG_PERX, r"for each of your (?:other )?rear-guards"),
    # 2026-11-22 (G-FC01/005 Turbo: a fixed 254 amount on "for each of your heart cards" was not flagged): the row counts hearts
    # when a condition compares the number of cards in your VC circle (zone high 0x36, kind 7: 0x360006 = the hearts)
    "per heart card": (set(), r"for each of your heart cards?"),
    "critical": ({3}, r"\{CRIT\}|\[critical\]"),
    "drive": ({23}, r"\bdrive\b(?! check reveals)"),
    "retire": ({15, 908}, r"\bretire(?!d by)"),                          # "cannot be retired by card effects" = action 298
    "lock": ({242}, r"(?<!un)\block\b"),                                # the verb: "locked cards" / "unlocked" are conditions
    "call": ({4, 29, 136, 299, 902}, r"(?<!cannot )\bcalls?\b"),
    "stand": ({17, 132}, r"\{STAND\}(?! phase)|\bstand(?! phase)\b"),
    "rest": ({94, 29, 136}, r"\{REST\}(?! units you have)"),
    "into the soul": ({22}, r"into (?:your|the|his or her) soul"),
    "into the hand": ({10, 11, 28}, r"into (?:your|his or her|their) hand|return(?:s)? (?:it|them|this \w+) to"),
    "look at the top": ({9}, r"\blook at\b|\breveals? (?:\w+ ){0,3}cards? from the top"),
    "deck bottom": ({41}, r"bottom of (?:your|the|his or her) deck"),
    "face up": ({128}, r"face up"),
    "shuffle": ({12}, r"\bshuffle|search (?:your|the|his or her) deck"),
    "cannot stand": ({146}, r"(?:does not|cannot) \{?stand"),
    "cannot be hit": ({13}, r"cannot be hit"),
}


def text_effect_part(text):
    """The printed text without its header and cost bracket: what the ability does."""
    t = re.sub(r"^\{(?:AUTO|ACT|CONT)\}(?:\{\{[^}]*\}\}|\{[^}]*\}|\([^)]*\))*:?", "", text)
    t = re.sub(r"^(?:\[G Guardian\]|\{i:60\})\s*\([^)]*\)", "", t)   # {i:60} = the G Guardian badge (2026-11-21); the G guardian reminder says "face up G guardians"
    t = re.sub(r"^\s*\[[^\]]*\]\s*", "", t)                   # [cost]
    t = re.sub(r"\(The locked card is turned face down[^)]*\)", "", t)   # the lock reminder says "face up"
    t = re.sub(r"\(You may only have one \{i:24\}[^)]*\)", "", t)   # the over trigger reminder: the engine draws / gives power
    return t


def row_concepts(card, ab):
    rows = tc._ab_parts(card, ab)
    fx = tc._entries(rows, "effects")
    acts = {e.get("action") for e in fx}
    acts |= {{1: 1, 3: 3, 5: 5}.get(e.get("amount", 0) & 0xFF) for e in fx if e.get("action") == 918}   # gc1.c 918 = stat x count
    out = {c for c, (a, _p) in CONCEPTS.items() if acts & a}
    if any(x.get("kind") == 7 and (x.get("zone", 0) >> 16) == 0x36 for x in tc._entries(rows, "conditions")):
        out.add("per heart card")
    return out


def text_concepts(text):
    t = text_effect_part(text)
    return {c for c, (_a, p) in CONCEPTS.items() if re.search(p, t, re.I)}


def diff(card, ab, text, hidden=()):
    """(the text says it, neither the row nor the card's hidden rows do it), (the row does it, the text does not)."""
    r, t = row_concepts(card, ab), text_concepts(text)
    if "rest" in r - t and "{GC}" in text and not {94, 29} & {e.get("action") for e in tc._entries(tc._ab_parts(card, ab), "effects")}:
        r.discard("rest")                         # 136 calls to {GC} at rest; D cards do not print it (D-BT11/046)
    if card.code in tc.PERX_COMPENSATED:
        r.discard("per rear-guard"), t.discard("per unit")
    hid = set().union(*(row_concepts(card, h) for h in hidden)) if hidden else set()
    return sorted(t - r - hid), sorted(r - t)


def run(db=None, mod=None, code=None):
    db = db or cdb.load_db()
    texts, mods = tc.mod_texts()
    base, nret = collections.Counter(), collections.Counter()
    for c in db["cards"].values():
        if c.mod:
            continue
        for a, text in tc.rows_of(c):
            nret[c.reg] += 1
            miss, extra = diff(c, a, text)
            for x in miss:
                base[(c.reg, "missing", x)] += 1
            for x in extra:
                base[(c.reg, "extra", x)] += 1
    out = []
    for cid, abil_texts in texts.items():
        c = db["cards"].get(cid)
        if c is None or (mod and mods[cid] != mod) or (code and c.code != code):
            continue
        n = len(abil_texts)
        while n and not abil_texts[n - 1]:        # trailing empty paragraphs are not printed abilities
            n -= 1
                     # printed paragraphs = abilities 0..n-1; rows from n on are hidden rows
        hidden = [a for a in c.abilities if a.index >= n]
        # paragraphs no row has: an over trigger's "Additional Effect" follows its reminder, whose index the row takes (D-BT01/013)
        unrowed = " ".join(abil_texts[i] for i in range(n) if i not in {a.index for a in c.abilities if a.kind != 0})
        for a in sorted(c.abilities, key=lambda a: a.index):
            if a.index >= n or a.kind == 0 or not abil_texts[a.index]:
                continue
            text = abil_texts[a.index]
            if not text_effect_part(text).strip() and unrowed:
                text = unrowed
            miss, extra = diff(c, a, text, hidden)
            for kind, xs in (("missing", miss), ("extra", extra)):
                for x in xs:
                    rate = base[(c.reg, kind, x)] / max(1, nret[c.reg])
                    out.append({"mod": mods[cid], "code": c.code, "ability": a.index, "kind": kind, "concept": x,
                                "retail_rate": rate, "text": text})
    return out


def main(args):
    found = run(mod=args.mod, code=args.card)
    strong = [f for f in found if f["retail_rate"] < 0.01]
    print(f"describe: {len(found)} concept mismatches, {len(strong)} strong (retail rate under 1 %)")
    for f in sorted(found, key=lambda f: (f["retail_rate"], f["code"])):
        what = "text says it, row does not" if f["kind"] == "missing" else "row does it, text does not"
        print(f"  {'STRONG ' if f['retail_rate'] < 0.01 else ''}{f['code']} #{f['ability']}: {f['concept']} - {what} "
              f"(retail {100 * f['retail_rate']:.1f} %)")
    return 0
