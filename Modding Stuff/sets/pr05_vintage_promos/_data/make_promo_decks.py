"""Fight decks that put the promos' conditions in play (2026-11-21, user: "have the sim run those tests with those stuff in
play"): the generated gen_vintage_pr_* decks have no G units (Generation Break never on), no Greion / Deletors, no Raizers.
Each deck = an existing G-era list of the clan (decks/test_gbt01_<clan>.txt, G zone incl. Atmos) with 4 copies of each promo
swapped in for the base's most-played non-starter card of the same grade (triggers for a trigger promo); the Raizer / Magus
decks are the FC02 lists + 4 Atmos (G-BT01/043) so Limit Break / Generation Break can happen; the Deletor deck is built
from G-CMB01 (Greion for Greidhol's cost + search) with Egorg + Atmos in the G zone.
-> ../decks/<name>.txt (vgsim_fights.py loads every list there as set_<name>)

VGSIM_EXTRA_MODS=vintage_g_td01_td03,vintage_g_bt01,vintage_g_cmb01,vintage_g_bt03,vintage_g_fc01,vintage_pr05 python -E make_promo_decks.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "decks"
DECKS = HERE.parents[2] / "decks"
ATMOS = "G-BT01/043"
# deck name: (base list, promos)
PLAN = {
    "pr_shadow_paladin": ("test_gbt01_shadow_paladin.txt", ["PR/0209", "PR/0299", "PR/0312"]),
    "pr_dimension_police": ("test_gbt01_dimension_police.txt", ["PR/0155", "PR/0301"]),
    "pr_link_joker": ("test_gb3_lj_amnesty_messiah.txt", ["PR/0302", "PR/0318"]),
    "pr_kagero": ("test_gbt01_kagero.txt", ["PR/0316", "KAD2/001"]),
    "pr_murakumo": ("test_gbt01_murakumo.txt", ["PR/0300"]),
    "pr_royal_paladin": ("test_gbt01_royal_paladin.txt", ["PR/0269", "KAD1/001"]),
    "pr_dark_irregulars": ("test_gbt01_dark_irregulars.txt", ["PR/0319"]),
    "pr_megacolony": ("test_gbt01_megacolony.txt", ["PR/0326"]),
    "pr_bermuda_triangle": ("test_gbt01_bermuda_triangle.txt", ["PR/0321"]),
    "pr_neo_nectar": ("test_gbt01_neo_nectar.txt", ["PR/0156", "PR/0196", "PR/0327"]),
    "pr_narukami": ("test_gbt01_narukami.txt", ["PR/0235"]),
    "pr_great_nature": ("test_gbt01_great_nature.txt", ["PR/0157"]),
    "pr_nubatama": ("test_gbt01_nubatama.txt", ["PR/0254"]),
    "pr_raizer": ("top_fc02_raizer.txt", ["PR/0154", "PR/0193"]),
    "pr_magus": ("top_fc02_magus.txt", ["PR/0080EN"]),
}
GRADE = {"PR/0154": 1, "PR/0155": 2, "PR/0156": 2, "PR/0157": 1, "PR/0193": 3, "PR/0196": 2, "PR/0209": 2, "PR/0235": 3,
         "PR/0254": 0, "PR/0269": 3, "PR/0299": 2, "PR/0300": 3, "PR/0301": 1, "PR/0302": 2, "PR/0312": 2, "PR/0316": 1,
         "PR/0318": 1, "PR/0319": 2, "PR/0321": 1, "PR/0326": 1, "PR/0327": 3, "KAD1/001": 3, "KAD2/001": 3, "PR/0080EN": 3}
DELETOR = """name: PR Deletor Greidhol
first: G-CMB01/025
1 G-CMB01/025
4 G-CMB01/042
4 G-CMB01/043
4 G-CMB01/044
4 G-CMB01/045
4 G-CMB01/011
4 G-CMB01/012
3 G-CMB01/023
3 G-CMB01/024
4 G-CMB01/009
4 G-CMB01/010
3 G-CMB01/020
4 PR/0337
4 G-CMB01/005
# G zone
4 G-CMB01/001
4 G-BT01/043
"""


def grades():
    """{code: (grade, trigger)} of the base decks' cards, from vgsim's card database"""
    import sys
    sys.path.insert(0, str(HERE.parents[2] / "tools"))
    from vgsim import carddb as cdb
    db = cdb.load_db()
    cards = db["cards"] if isinstance(db, dict) else db.cards
    return {c.code.upper(): (c.grade, c.trigger, c.type) for c in cards.values()}


def main():
    OUT.mkdir(exist_ok=True)
    info = grades()
    for name, (base, promos) in PLAN.items():
        text = (DECKS / base).read_text(encoding="utf-8-sig")
        first = re.search(r"^first:\s*(\S+)", text, re.M)
        first = first.group(1).upper() if first else None
        rows = [[int(m.group(1)), m.group(2)] for m in re.finditer(r"^(\d+)\s+(\S+)", text, re.M)]
        for p in promos:
            g = GRADE[p]
            trig = p == "PR/0254"
            cands = [r for r in rows if r[1].upper() in info and info[r[1].upper()][0] == g and r[1].upper() != first and r[1] not in promos
                     and info[r[1].upper()][2] == (2 if trig else 1) and (not trig or info[r[1].upper()][1] == 1)]
            assert cands, f"{name}: no grade {g} card to swap for {p}"
            avail = sum(r[0] for r in cands)
            want = need = min(4, avail)          # a deck short of same-grade slots (SP: 3 grade-2 promos) takes fewer copies
            assert want >= 2, f"{name}: only {avail} grade {g} copies to swap for {p}"
            for r in sorted(cands, key=lambda r: -r[0]):
                take = min(need, r[0])
                r[0] -= take
                need -= take
                if not need:
                    break
            rows.append([want, p])
        has_g = any(info.get(c.upper(), (0, 0, 0))[2] == 22 for n, c in rows if n)
        lines = [f"# {name}: {base} with {', '.join(promos)} swapped in (make_promo_decks.py)", f"name: {name.replace('_', ' ')}"]
        if first:
            lines.append(f"first: {first}")
        lines += [f"{n} {c}" for n, c in rows if n]
        if not has_g:
            lines.append(f"4 {ATMOS}   # G zone: Atmos, so Generation Break can turn on")
        (OUT / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(name, "ok")
    (OUT / "pr_deletor.txt").write_text("# Greidhol PR/0337 + Greion G-CMB01/005 + G-CMB01 Deletors (make_promo_decks.py)\n" + DELETOR,
                                        encoding="utf-8")
    print("pr_deletor ok")


if __name__ == "__main__":
    main()
