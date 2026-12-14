"""g-gaps-5 2026-11-30: rows for the P2 alternative Stride cost (gc1.c action 1972 -> status 623, see NEW_PIECES / the hand-off
"P2 - DESIGN"). Each offering card gets: its CONT row = the Super's own 936 row with action 1972 (amount = the hidden row index,
the importer's flagged remaps restated: the G-unit pair as OUR filter 8 keyword, GB2 = header keyword 16), the Super's hidden
one-entry cost row (already in the sets, except Gyoonmy's), and a `choices` label row on that hidden row's step 0 (the engine's
vf34 hook reads the OFFERING card's hidden row choice row; option 0 = the discard, option 1 = the alternative cost).

    python -E -X utf8 bench_ggaps/rows/p2_rows.py [--apply]     (only after the commander's "packed" and the P2 push)
Forced tests: bench_ggaps/vgsim/tests/test_g_gaps_p2_rows_20261130.py
"""
import json
import pathlib
import shutil
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
DISCARD = {"en": "Discard cards from hand with a total\ngrade of 3 or greater.", "jp": "手札からグレードの合計が3以上に\nなるようにカードを捨てる"}
CLOSE = "exact (gc1.c P2 1972 / 623: the Stride asks which cost to pay; checked by the tools, not seen in game)"


def cont(super_key, amount, **extra):
    return {"from": f"super:{super_key}", "set": {"steps[0].effects[0].action": 1972, "steps[0].effects[0].amount": amount,
                                                   "steps[0].effects[0].amount2": 0, **extra}, "_close": CLOSE}


RESCUE = {"steps[0].effects[0].replace": 8, "steps[0].effects[0].replace_value": 56, "keyword": 16,
          "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0}
# code: (set folder, CONT row index, CONT row, hidden row index, hidden row to APPEND or None, option 1 label)
P2 = {
    "G-BT13/006": ("g_bt13_ultimate_stride", 1, cont("17048#1", 2, **RESCUE), 2, None,
                   {"en": "Counter Blast 1 (a card with\nthe rescue ability).", "jp": "{CB:1}-救援能力を持つカード"}),
    "G-BT14/014": ("g_bt14_divine_dragon_apocrypha", 0, cont("17533#0", 2), 2, None,
                   {"en": "Bind a grade 3 <<Zodiac Time Beast>>\nfrom your drop face up.", "jp": "ドロップゾーンからグレード３の\n〈十二支刻獣〉を表でバインドする"}),
    "G-BT14/054": ("g_bt14_divine_dragon_apocrypha", 0, cont("17573#0", 1), 1,
                   {"from": "super:17573#1", "set": {"steps[0].costs[0].filter": 1, "steps[0].costs[0].filter_value": 26454},
                    "_note": "Super 17573#1: P2's hidden alternative cost (retire a Gyoonmy from RC; their name part 780 -> filter 1 = the "
                             "card's own name)", "text": "", "text_jp": ""},
                   {"en": "Retire a \"Gyoonmy\" from your RC.", "jp": "{RC}の「ぎゅーんみー」を退却させる"}),
    "G-EB02/046": ("g_eb02_the_awakening_zoo", 1, cont("17215#1", 2, **{"steps[0].effects[0].replace": 8, "steps[0].effects[0].replace_value": 67}),
                   2, None, {"en": "Retire a \"Vulgar Blister\"\nfrom your RC.", "jp": "{RC}の「ヴァルガー・ブリスター」を\n退却させる"}),
    "G-BT11/005": ("g_bt11_demonic_advent", 1, cont("16166#1", 3), 3, None,
                   {"en": "Soul Blast 3 (cards with\nthe revelation ability).", "jp": "{SB:3}-天啓能力を持つカード"}),
}
TWINS = {"G-BT13/S02": "G-BT13/006", "G-BT14/S09": "G-BT14/014", "G-BT11/S03": "G-BT11/005"}


def card_path(folder, code):
    hits = list((ROOT / "sets" / folder / "cards").glob(f"*/{code.replace('/', '_')}_*.json"))
    assert len(hits) == 1, (code, hits)
    return hits[0]


def own(prefix):
    """hand_encodings OWN entries {code: {row index: row}} of one set (code prefix 'G-BT13/'), twins included"""
    return {c: {P2[TWINS.get(c, c)][1]: P2[TWINS.get(c, c)][2]} for c in list(P2) + list(TWINS) if c.startswith(prefix)}


def hidden(prefix):
    """hand_encodings HIDDEN_OWN entries (indexed by ROW number, None = keep the Super row) for rows the import does not give"""
    out = {}
    for c in list(P2) + list(TWINS):
        folder, ci, row, hi, append, label = P2[TWINS.get(c, c)]
        if append and c.startswith(prefix):
            out[c] = [None] * hi + [append]
    return out


def choice(code):
    folder, ci, row, hi, append, label = P2[TWINS.get(code, code)]
    return {"ability": hi, "step": 0, "options": [DISCARD, label]}


def main(apply):
    """--apply writes only the `choices` label rows into the card files (apply_hand keeps them); the rows go in through each
    set's hand_encodings.py block (own() / hidden() of this module copied to sets/<set>/_data/g_gaps_p2_rows.py)"""
    stamp = time.strftime("%Y%m%d_%H%M%S")
    for code in list(P2) + list(TWINS):
        folder = P2[TWINS.get(code, code)][0]
        p = card_path(folder, code)
        d = json.loads(p.read_text(encoding="utf8"))
        ch = choice(code)
        print(code, folder, "choice on row", ch["ability"], ch["options"][1]["en"].replace("\n", " "))
        if apply:
            bk = ROOT / "output" / "backups" / f"g_gaps5_p2_{stamp}"
            bk.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, bk / p.name)
            d["choices"] = [c for c in d.get("choices", []) if c.get("ability") != ch["ability"]] + [ch]
            nl = "\r\n" if b"\r\n" in p.read_bytes() else "\n"
            with open(p, "w", encoding="utf8", newline=nl) as fh:
                fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print("applied" if apply else "dry run (--apply to write)")


if __name__ == "__main__":
    main("--apply" in sys.argv)
