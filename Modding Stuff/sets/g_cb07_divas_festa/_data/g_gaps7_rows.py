"""g-gaps-7 2026-11-30: G-CB07/040 #1 Chouchou, Sonia on the P2 alternative Stride cost (gc1.c action 1972 -> status 623).

"{CONT}(RC)/Hand: If your vanguard is "Chouchou Debut Stage, Tirua", you may put this card into your drop zone as the cost for
Stride." = the Super's own 936 row (17706#1, circles hand + RC) with action 1972, amount = 2 (the hidden row index on Sonia),
vanguard check = condition 5 on 0x20001 + filter 1 = the name of G-TD14/003 (24703; G-CB05/S17 has the same name).
Hidden row 2 (Super 17706#2) = ONE cost entry: type 12 (into the drop zone; exe pay kind 0xD, the query-based payer of types 17 /
32 / 37 / 38). P2 copies that entry into the G unit's Stride row, where 0x230000 "this card" would be the G UNIT, so the entry
names Sonia by query instead: zone 0x7D0001 (RC + hand) + filter 1 = Sonia (26740).
Forced test: tools/vgsim/tests/test_g_gaps7_sonia_20261130.py.
"""
SONIA, TIRUA_DEBUT = 26740, 24703
CLOSE = ("near: any \"Chouchou, Sonia\" on your RC or in your hand pays (the text: this card); every Sonia offers it, so only "
         "which copy goes differs (gc1.c P2 1972 / 623; checked by the tools, not seen in game)")

ROWS = {"G-CB07/040": {1: {
    "from": "super:17706#1",
    "set": {"steps[0].effects[0].action": 1972, "steps[0].effects[0].amount": 2, "steps[0].effects[0].amount2": 0,
            "steps[0].effects[0].replace": 0, "steps[0].effects[0].replace_value": 0,
            "steps[0].conditions[0].filter": 1, "steps[0].conditions[0].filter_value": TIRUA_DEBUT},
    "_note": "Super 17706#1 (CONT hand + RC): 936 -> our 1972 (alt Stride cost = hidden row 2), vanguard named as G-TD14/003",
    "_close": CLOSE}}}
HIDDEN = {"G-CB07/040": [None, None, {
    "from": "super:17706#2",
    "set": {"steps[0].costs[0].zone": "0x7d0001", "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 1,
            "steps[0].costs[0].filter_value": SONIA},
    "_note": "Super 17706#2: the alternative cost, type 12 into the drop zone on RC + hand (0x7D0001) + filter 1 = Sonia",
    "text": "", "text_jp": ""}]}
CHOICES = {"G-CB07/040": {"ability": 2, "step": 0, "options": [
    {"en": "Discard cards from hand with a total\ngrade of 3 or greater.", "jp": "手札からグレードの合計が3以上に\nなるようにカードを捨てる"},
    {"en": "Put a \"Chouchou, Sonia\" from your\nRC or hand into your drop zone.", "jp": "{RC}か手札の「Chouchou ソニア」を\nドロップゾーンに置く"}]}}
