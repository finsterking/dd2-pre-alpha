"""Gear Chronicle fixes (user 2026-12-07 screenshots): apply after the pack session's 'install done'. cd Modding Stuff/sets"""
import json, glob

def load(pat):
    f = glob.glob(pat); assert len(f) == 1, (pat, f); f = f[0]
    return f, json.load(open(f, encoding="utf8"))

def save(f, d):
    open(f, "w", encoding="utf8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"); print("ok", f)

# G-TD09/001 Metapulsar, Huang-long: the AUTO paragraph had no row and no English text (card view "NO DATA"); the JP text
# already has it as paragraph #2 and puts the Stride reminder into #1
f, d = load("g_td09_*/cards/gear_chronicle/G-TD09_001_*.json")
ab = d["abilities"]
reminder = ab[2]["text"]
assert reminder.startswith("(When this card strides"), reminder
ab[1]["text"] = ab[1]["text"].rstrip() + reminder
ab[2] = {"from": "super:14591#2",   # super_rows key #2 = the AUTO (#1 is the Stride row, kind 8)
         "set": {"steps[0].effects_count": 1, "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].action": 174,
                 "steps[0].effects[0].amount": 0},
         "_note": "Super row 14591#2: VC AUTO, end of the battle this unit attacked a vanguard (123), may pay CB1: choose a grade 1+ face up "
                  "card of your bind zone (0x90002, filter 18 = 1), 174 remembers it; option 0 = put into hand (10), option 1 = call it to "
                  "RC (0x3F select, 4). 2026-12-07 user: the paragraph was missing (no row, text 'NO DATA')",
         "_close": "exact (retail numbers; checked by the tools, not seen in game)",
         "text": "{AUTO}{{VC}}:[{CB:1}] At the end of the battle that this unit attacked a vanguard, you may pay the cost. If you do, choose a "
                 "grade 1 or greater face up card from your bind zone, and put it into your hand or call it to {RC}.",
         "text_jp": ab[2]["text_jp"], "_hand": True}
# option select (s1, number mode 4) shows options only from a fight_ability_select row = the spec's "choices" (12-01 bug 7)
d["choices"] = [c for c in d.get("choices", []) if c.get("ability") != 2] + [
    {"ability": 2, "step": 1, "options": [{"en": "Put it into your hand.", "jp": "手札に加える"},
                                          {"en": "Call it to {RC}.", "jp": "{RC}にコールする"}]}]
save(f, d)

# G-BT12/009 Chronodragon Gearnext #1 grants hidden row #3 (Super 16811#1 effect 0 = action 88 amount 3, was cleared) and #3 is
# the granted AUTO (was a text row)
for code in ("009", "S07"):
    f, d = load(f"g_bt12_*/cards/*/G-BT12_{code}_*.json")
    ab = d["abilities"]
    ab[1].pop("clear", None)
    ab[1]["_close"] = "exact (grants hidden row #3 until end of turn, action 88)"
    ab[3] = {"from": "super:16811#3",
             "set": {"steps[0].conditions[0].kind": 5, "steps[0].conditions[0].zone": "0x360006",
                     "steps[0].effects_count": 0,
                     "steps[1].selects[0].zone": "0x7d0001", "steps[1].selects[0].filter_value": 127,   # ZTB = 127 in our sets (race2 of these cards)
                     "steps[3].conditions[0].kind": 1094, "steps[3].conditions[0].zone": 0,
                     "steps[3].conditions[0].subject_value": 0, "steps[3].conditions[0].count": (0x24 << 8) | 3,
                     "steps[3].conditions[0].count_compare": 5},
             "clear": ["steps[0].effects[0]"],
             "_note": "Super row 16811#3 (granted by #1): VC AUTO 1/turn, end of the battle this unit attacked (11): heart is a Gear Dragon "
                      "(their 733 -> kind 5 on 0x360006 + race 12); up to three Zodiac Time Beasts (race 127) in total from RC or hand "
                      "(their 905 -7 -> zone 0x7D = RC + hand), reveal (8), to the deck bottom (41); if three went to the deck (their 808 "
                      "subject 41 -> gc1.c 1094 type 0x24 ReturnDeck == 3): stand (17), drive -2",
             "_close": "exact (checked by the tools, not seen in game)", "text": "", "text_jp": "", "_hidden": True, "_hand": True}
    save(f, d)
