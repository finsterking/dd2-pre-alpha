"""'{CONT}:This card is from all clans and nations.' (G-era Cray Elementals, 2026-11-14) with exe pieces only: CONT rows like
retail BT09/019 Blaster Blade Spirit #2 (kind 1, any zone, action 382 = status 209 TreatAlsoSpecifyClan on 0x230000 this card,
amount = the clan), one effect per clan, 3 effects x 4 steps (the exe applies 4 CONT steps) = 12 per row: the printed paragraph holds clans 2-13, a hidden
CONT row the rest. Clan filters (filter 16 / "<<X>>") then count the card in every clan (vgsim: Game.extra_clans).
Deck building (Clan Fight) reads the card's Japanese text instead: engine clanfmt.c cf_card_mask (DD2_G_TEST).
Nations are not covered (no exe status for them; no G effect read so far filters on a nation).

    from all_clans import all_clans_rows, is_all_clans
    printed, hidden = all_clans_rows()
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "donor_modtool"))
import modtool  # noqa: E402

BASE = "BT09/019#2"
CLAN_IDS = sorted(set(modtool.CLANS.values()))          # 2 royal paladin ... 25 neo nectar
PER_ROW = 12                                            # the exe applies only 4 CONT steps (vgsim Game._apply_cont): 3 x 4


def is_all_clans(text):
    return bool(re.search(r"from all clans and nations", text or ""))


def _row(clans, note):
    s = {"steps": (len(clans) + 2) // 3}
    for n, clan in enumerate(clans):
        k, j = divmod(n, 3)
        s.update({f"steps[{k}].effects_count": min(3, len(clans) - 3 * k), f"steps[{k}].effects[{j}].index": j,
                  f"steps[{k}].effects[{j}].action": 382, f"steps[{k}].effects[{j}].target": "0x230000",
                  f"steps[{k}].effects[{j}].amount": clan})
    return {"from": BASE, "set": s, "_note": note}


def all_clans_rows():
    a, b = CLAN_IDS[:PER_ROW], CLAN_IDS[PER_ROW:]
    return (_row(a, f"all clans (all_clans.py): status 209 TreatAlsoSpecifyClan x {len(a)} (clans {a[0]}-{a[-1]}), "
                    "the rest in a hidden CONT row; nations not covered"),
            _row(b, f"all clans, part 2 (all_clans.py): clans {b[0]}-{b[-1]}"))


if __name__ == "__main__":
    p, h = all_clans_rows()
    assert len(CLAN_IDS) == 24 and p["set"]["steps"] == 4 and h["set"]["steps"] == 4
    assert p["set"]["steps[3].effects[2].amount"] == CLAN_IDS[11] and h["set"]["steps[3].effects[2].amount"] == CLAN_IDS[23]
    assert is_all_clans("{CONT}:This card is from all clans and nations.") and not is_all_clans("{CONT}:Sentinel")
    print("all_clans self check ok")
