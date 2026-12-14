"""Kaleb's Customs (private DLC on top of the tester pack, user 2026-12-10): GS-TD01 / GS-TD02 card records + faces.

Writes, for each deck, the set folder's _data/dingdongdb.json (the record format make_specs.py reads; "txt" is already in the
game's markup, Kaleb's own wording with spelling fixes, plus a few lines reworded where his was unclear: TD01/006 "different
card name", TD01/011 the Soul Charge clause, the G guardian HEAL cost, the 017 / 018 G-zone flip cost; those are questions for
him, see the plan note) and art/printed/<SET>_<NNN>_en.png (his card images, 350x510).
Source: B:/Cardfight Vanguard/Hd Cardfight logos/Cards/Kaleb's Customs/Starter Deck (read-only). Transcription + plan:
references/kaleb_customs_20261210/cards.md, notes/sets/kaleb_customs_plan_20261210.md.

TD01 clan = the printed OFFICIAL clan (base picking needs one); "tetsugai": True marks the second clan for step 2 (piece B).
No Japanese text exists: make_specs copies the English into the JP slot. Card names stay as printed (Advancment, Memorey, Tetgua).

python -X utf8 make_records.py
"""
import json
from pathlib import Path
from PIL import Image

MS = Path(__file__).resolve().parents[2]
SRC = Path("B:/Cardfight Vanguard/Hd Cardfight logos/Cards/Kaleb's Customs/Starter Deck")
SETS = {"GS-TD01": ("kaleb_gstd01_wings_that_guide_home", "GS-TD01_ The Wings That Guide Home"),
        "GS-TD02": ("kaleb_gstd02_fist_of_a_mans_truth", "GS-TD02_ Fist Of A Man_s Truth")}
NATION = {"Gold Paladin": "United Sanctuary", "Kagero": "Dragon Empire", "Dark Irregulars": "Dark Zone", "Nova Grappler": "Star Gate"}
MINUS = "{i:11}\ue071"          # the game's power-minus sign (tools/vintage_text.py MINUS)

STRIDE = ("{i:30}(Released when both fighters' vanguards are grade 3 or greater!)-Stride Step-[Choose cards from your hand with a "
          "total grade sum of 3 or greater, and discard them] {i:30} this card on your {VC} from face down. (When this card strides, "
          "it gains the power and card name of one heart card. At the end of the turn, return this unit face up)")
X_ACCESS = ("[X-Access](Released when both fighters' vanguards are grade 3 or greater!)-Stride Step-[Choose a card from your hand, "
            "and discard it] Call this card to a front row {RC} from face down. (At the end of the turn, or when this unit leaves "
            "the field, return this unit to your G zone face up)")
G_GUARD = ("{i:60}(Released when both fighters' vanguards are grade 3 or greater and the number of face up G guardians in your G "
           "zone is three or less!)-Opponent Turn's Guard Step-[Choose a card with \"{i:4}HEAL\" from your hand, and discard it] "
           "Call this card to your {GC} from face down. (When this unit is retired from {GC}, return it to your G zone face up.)")
G_ORDER = ("[G Order](Released when both fighters' vanguards are grade 3 or greater! You can only play one G Order a turn. When a "
           "G Order would be put into your deck, it is put into your G zone face up instead.)")
SENTINEL = "{CONT}:Sentinel (You may only have up to four cards with \"{CONT}:Sentinel\" in a deck.)"
HEAL = "(You may only have up to four cards with \"{i:4}HEAL\" in a deck.)"
PERFECT = ("{AUTO}:When this unit is placed on {GC}, {COST}[Choose a card from your hand, and discard it], choose one of your "
           "units that is being attacked, and that unit cannot be hit until end of that battle.")
VC_DRAW = "{AUTO}:When this unit is placed on {VC}, draw a card."
PC_STAND = ("{AUTO}{{RC}}{1/TURN}{GB:1}:When your vanguard attacks, if you have one or more Point Counters, {COST}[{CB:1}], "
            "{STAND} this unit.")
X_TRIPLE = "Then during your vanguard's first battle this turn, one of your vanguards gets {POWER}5000/\"Triple Drive!!!\"."

FLAG = {"gp": "light-blue/white flag, yellow sun", "kg": "red/yellow flag", "di": "purple flag, dark-red cross",
        "ng": "yellow flag, blue triangle, red star"}

# (num, name, type, grade, power, shield, skill, trigger, clan, races, sentinel, illustrator, paragraphs)
TD01 = [
    (1, "The Unprepared Prince, Sora", "Normal Unit", 3, "11000", "0", "Twin Drive", None, "Gold Paladin", ["Angel"], False, "Mooshra", [
        "{AUTO}{{VC}}{GB:2}:When this unit attacks, {COST}[{CB:1}], look at four cards from the top of your deck, call up to one card "
        "from among them to {RC}, that unit gets {POWER}2000 for each of your <<Tetsugai>> units with one or more different clans "
        "from each other until end of turn, and shuffle your deck.",
        "{AUTO}{{VC}}{1/TURN}:When this unit is placed on {VC} or when your G unit is placed on your circles during your Stride "
        "Step, {COST}[{SB:2}], look at three cards from the top of your deck, call up to one from among them to {RC}, and shuffle "
        "your deck."]),
    (2, "Reckless Prince, Sora", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Gold Paladin", ["Angel"], False, "Mooshra", [
        "{CONT}{{VC}/{RC}}:During your turn, if you have a vanguard with \"Sora\" in its card name, this unit gets {POWER}2000. If you "
        f"do not, this unit gets {MINUS}1000.",
        "{AUTO}{{RC}}{GB:1}:When this unit attacks while boosted, {COST}[{CB:1}], look at four cards from the top of your deck, call "
        "up to one <<Tetsugai>> from among them to {RC}, and shuffle your deck."]),
    (3, "Young Impatient Prince, Sora", "Normal Unit", 1, "7000", "5000", "Boost", None, "Gold Paladin", ["Angel"], False, "Mooshra", [
        "{AUTO}{{VC}}:When placed, look at the top four cards of your deck, call up to one grade 2 or less <<Tetsugai>> from among "
        "them to {RC} as {REST}, and shuffle your deck.",
        "{AUTO}{{RC}}:When this unit attacks or boosts, if you have a <<Tetsugai>> vanguard, you may have this unit get "
        "{POWER}2000. If you do, at the end of the battle, put this unit into your soul."]),
    (4, "Dreaming Prince, Sora", "Normal Unit", 0, "5000", "10000", "Boost", None, "Gold Paladin", ["Angel"], False, "Mooshra", [
        "(This card is both <<Tetsugai>> and <<Gold Paladin>>, so it can be played in either clan!)",
        "{AUTO}:Forerunner (When a unit of the same clan rides this unit, you may call this unit to {RC})",
        "{ACT}{{RC}}:{COST}[Put this unit into your soul], choose one of your units, and it gets {POWER}1000 for each of your units "
        "until end of turn. If that unit gained 4000 or more power, choose a <<Tetsugai>> in your drop zone, and put it into your "
        "soul."]),
    (5, "Tetsuga Royal Arms", "Normal Unit", 3, "11000", "0", "Twin Drive", None, "Kagero", ["Angel"], False, "Mooshra", [
        "{AUTO}{{VC}}{GB:1}:When this unit attacks, this unit gets {POWER}2000 for every rear-guard you have more than your "
        "opponent until end of turn.",
        "{AUTO}:During your turn, when this unit is placed on {VC} or {RC}, {COST}[{CB:1}], choose one of your opponent's "
        "rear-guards in the same column as this unit, and retire it. Then if you have a vanguard with a different clan than this "
        "unit, this unit gets {POWER}5000 until end of turn."]),
    (6, "Oración Blade, Kiki", "Normal Unit", 3, "11000", "0", "Twin Drive", None, "Dark Irregulars", ["Angel"], False, "Mooshra", [
        "{AUTO}{{VC}/{RC}}:When this unit attacks, {COST}[{CB:1}], {SC:1}, and this unit gets {POWER}2000 for each card with "
        "\"Sora\" in its card name with a different card name in your soul until end of battle. If this unit is on {VC}, it gets "
        "{POWER}3000 for each instead, and if you have three or more, this unit gets {CRIT}1 until end of battle."]),
    (7, "Blazing Blade, Nina", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Kagero", ["Angel"], False, "Mooshra", [
        "{CONT}{{VC}/{RC}}:During your turn, if your opponent has one or less rear-guards, this unit gets {POWER}3000.",
        "{AUTO}{{VC}}:When placed, {COST}[{CB:1}], your opponent may choose one of their rear-guards, and retire it. If a "
        "rear-guard was not retired, draw a card."]),
    (8, "Royal Instructor, Yuma", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Nova Grappler", ["Angel"], False, "Mooshra", [
        "{CONT}{{VC}/{RC}}:During your turn, if you have a rear-guard with \"Sora\" in its card name, this unit gets {POWER}2000.",
        "{AUTO}{{RC}}{GB:1}:At the end of the battle this unit attacked a vanguard, if the attack did not hit, {COST}[Retire this "
        "unit], if you have three or more face down cards in your damage zone, {CC:1}."]),
    (9, "Sakura Blade, Hinata", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Dark Irregulars", ["Angel"], False, "Mooshra", [
        "{AUTO}{{RC}}{GB:1}:At the end of the battle this unit attacked, {COST}[Put this unit into your soul], choose one of your "
        "units, and it gets {POWER}3000 until end of turn."]),
    (10, "Support Blade, Ino", "Normal Unit", 1, "7000", "5000", "Boost", None, "Nova Grappler", ["Angel"], False, "Mooshra", [
        "{AUTO}{Back Row {RC}}:At the end of the battle your vanguard attacked, {COST}[{CB:1}], {STAND} this unit, and it gets "
        "{POWER}1000 for each of your other units with a different clan than this unit until end of turn."]),
    (11, "Overcoming Blade, Enma", "Normal Unit", 1, "7000", "5000", "Boost", None, "Dark Irregulars", ["Angel"], False, "Mooshra", [
        "{CONT}{{RC}}:If you have a <<Tetsugai>> vanguard, this unit gets \"Intercept\".",
        "{AUTO}:When this unit is put on {GC}, you may {SC:1}. If a trigger unit or a card with \"Sora\" in its card name was put "
        "into your soul by Soul Charge, this unit gets {SHIELD}5000 until end of battle. (When put on {GC} abilities also work when "
        "you Intercept!)"]),
    (12, "Counter Blade, Izo", "Normal Unit", 1, "7000", "0", "Boost", None, "Gold Paladin", ["Angel"], True, "Mooshra", [
        SENTINEL, PERFECT, VC_DRAW]),
    (13, "Medical Blade, Kari", "Trigger Unit", 0, "5000", "10000", "Boost", "Heal", "Dark Irregulars", ["Angel"], False, "Mooshra", [HEAL]),
    (14, "Advancment Blade, Aiko", "Trigger Unit", 0, "5000", "5000", "Boost", "Draw", "Kagero", ["Angel"], False, "Mooshra", []),
    (15, "Critical Strike Blade, Yui", "Trigger Unit", 0, "5000", "10000", "Boost", "Critical", "Gold Paladin", ["Angel"], False, "Mooshra", []),
    (16, "Multi Strike Blade, Chiyo", "Trigger Unit", 0, "5000", "10000", "Boost", "Stand", "Nova Grappler", ["Angel"], False, "Mooshra", []),
    (17, "Young Tetgua King of the Sakura Kingdom, Ryuma", "G Unit", 4, "15000+", "0", "Triple Drive!!!", None, "Dark Irregulars", ["Angel"], False, "Mooshra", [
        STRIDE,
        "{ACT}{{VC}}{1/TURN}:{COST}[{CB:1} & Choose a face down card from your G zone, and turn it face up], look at five cards "
        "from the top of your deck, put up to two cards from among them into your soul, and shuffle your deck. If you put two cards "
        "with one or more different clans from each other, draw a card.",
        "{CONT}{{VC}}:When a <<Tetsugai>> with a different clan than this unit is put into your soul, this unit gets "
        "\"{CONT}{{VC}}:All of your front row units get {POWER}2000.\" until end of turn."]),
    (18, "\"X\" Visions Kirin", "G Unit", 4, "15000", "0", None, None, "Gold Paladin", ["Angel"], False, "Mooshra", [
        X_ACCESS,
        "{ACT}{{RC}}{1/TURN}:{COST}[{CB:1} & Choose a face down card from your G zone, and turn it face up], look at four cards "
        "from the top of your deck, call up to one from among them to {RC}, it gets {POWER}5000 until end of turn, and put the rest "
        "of the cards on the bottom of your deck in any order. " + X_TRIPLE]),
    (19, "The Last Tetsugai, Yoshimitsu", "G Unit", 4, "0", "15000", None, None, "Kagero", ["Angel"], False, "Mooshra", [
        G_GUARD,
        "{AUTO}:When this unit is placed on {GC}, {COST}[{SB:1}], your opponent chooses one of their rear-guards, and retires it."]),
    (20, "Evocation Of Memories", "G Order", 4, "0", "0", None, None, "Nova Grappler", [], False, "Mooshra", [
        G_ORDER,
        "Play this during your main phase with {COST}[{REST} one of your rear-guards & Choose a card from your hand, and discard "
        "it]!!! Draw a card. Then if you have three or more units with one or more different clans from each other, choose one of "
        "your rear-guards, and {STAND} it."]),
]

TD02 = [
    (1, "Fighting Fist Dragon, God Hand Dragon", "Normal Unit", 3, "11000", "0", "Twin Drive", None, "Nova Grappler", ["Space Dragon"], False, "DaisukeIzuka", [
        "{CONT}{{VC}}{GB:2}:During your turn, all of your front row units get {POWER}2000 for each of your Point Counters.",
        "{AUTO}{{VC}}:When this unit attacks, {COST}[{CB:1} & Choose a card from your hand, and discard it], put a Point Counter on "
        "one of your point keepers, and this unit gets {POWER}3000 for each of your Point Counters until end of battle. If your "
        "opponent's vanguard is grade 3 or greater, this unit gets {CRIT}1 until end of battle.",
        "{AUTO}{{VC}}{1/TURN}:When this unit is placed on {VC} or when your G unit is placed on your circles during your Stride "
        "Step, {COST}[{SB:1}], draw a card, and if your vanguard is grade 4 or greater, put a Point Counter on one of your point "
        "keepers."]),
    (2, "Ice Fist Gaiss", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Nova Grappler", ["Alien", "Hero"], False, "オンダカツキ", [
        "{AUTO}:When this unit is placed on {VC}, look at seven cards from the top of your deck, reveal up to one grade 3 or "
        "greater card with \"God Hand\" in its card name, put it into your hand, and shuffle your deck. If you put a card, choose a "
        "card from your hand, and discard it.",
        PC_STAND]),
    (3, "Dividing Rose", "Normal Unit", 1, "7000", "5000", "Boost", None, "Nova Grappler", ["Battleroid", "Hero"], False, "天城望", [
        "{AUTO}{{RC}}:When this unit's attack hits a vanguard, choose one of your opponent's rear-guards with the lowest power, and "
        "retire it. If a unit was retired, at the end of the turn, retire this unit.",
        PC_STAND]),
    (4, "Tap The Hyper", "Normal Unit", 0, "5000", "10000", "Boost", None, "Nova Grappler", ["Human", "Hero"], False, "kaworu", [
        "{AUTO}:When this unit is rode upon by a grade 1, set this card into your order zone, and this card becomes a point keeper "
        "until end of fight.",
        "{CONT}{Order Zone}:You can have up to five Point Counters on this card.",
        "{AUTO}{Order Zone}:When your unit's attack hits, put a Point Counter on this card.",
        "{AUTO}{Order Zone}:At the end of your turn, remove all Point Counters from your cards."]),
    (5, "Battledore Fighter", "Normal Unit", 3, "11000", "0", "Twin Drive", None, "Nova Grappler", ["Human", "Hero"], False, "オンダカツキ", [
        "{AUTO}{{VC}/{RC}}:When this unit attacks, {COST}[{CB:1}], put a Point Counter on one of your point keepers, and during this "
        "battle, when calling guardians from hand, your opponent must call two or more at the same time. Then this unit gets "
        "{POWER}1000 for each of your Point Counters. If this unit is on {VC}, it gets {POWER}3000 for each instead."]),
    (6, "Death Army Point Capture", "Normal Unit", 3, "11000", "0", "Twin Drive", None, "Nova Grappler", ["Battleroid", "Hero"], False, "Houli Passix", [
        "{ACT}{{VC}/{RC}}{1/TURN}:{COST}[{REST} this unit], put a Point Counter on one of your point keepers. Then if there is "
        "another \"Death Army\" unit in the same column as this unit, {STAND} this unit. Then if this unit is on {VC}, draw a card."]),
    (7, "Brute the Beast", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Nova Grappler", ["Warbeast", "Hero"], False, "Bushiroad", [
        "{AUTO}{{RC}}{GB:1}:At the end of the battle this unit attacked a vanguard, if the attack did not hit, {COST}[Retire this "
        "unit], draw a card. Then if you have two or less Point Counters, put a Point Counter on one of your point keepers."]),
    (8, "Death Army That Lady", "Normal Unit", 2, "9000", "5000", "Intercept", None, "Nova Grappler", ["Battleroid", "Hero"], False, "コガラツ", [
        "{AUTO}{{RC}}{1/TURN}:When your other rear-guard with \"Death Army\" in its card name is placed in the same column as this "
        "unit, {COST}[{CB:1}], {STAND} this unit, and it gets {POWER}1000 for each of your Point Counters until end of turn. If that "
        "rear-guard is placed during your main phase, you do not pay the cost for this ability."]),
    (9, "Death Army Fort", "Normal Unit", 2, "11000", "5000", "Intercept", None, "Nova Grappler", ["Battleroid", "Hero"], False, "Mooshra", [
        "{CONT}{{VC}/{RC}}:Restraint (This unit cannot attack)",
        "{ACT}{{VC}/{RC}}{1/TURN}:{COST}[{REST} one of your units], this unit loses \"Restraint\" until end of turn. Then put a "
        "Point Counter on one of your point keepers."]),
    (10, "Death Army That Guy", "Normal Unit", 1, "7000", "5000", "Boost", None, "Nova Grappler", ["Battleroid", "Hero"], False, "Hirokorin", [
        "{AUTO}{GB:1}:During your turn, when this card is discarded from your hand, {COST}[Remove one of your Point Counters], call "
        "this card to a back row {RC} as {REST}. If you have a unit with \"Death Army\" in its card name in the same column as this "
        "unit, {STAND} this unit."]),
    (11, "Stylish Announcer, Lightness Cool", "Normal Unit", 1, "7000", "5000", "Boost", None, "Nova Grappler", ["Warbeast", "Hero"], False, "筒井海砂", [
        "{AUTO}{{RC}}:At the end of the battle this unit boosted, {COST}[Put this unit into your soul], put a Point Counter on one "
        "of your point keepers. Then if your vanguard is grade 3 or greater, and the number of cards in your hand is four or less, "
        "draw a card."]),
    (12, "Underling of the God Hand, Nocurve Sei", "Normal Unit", 1, "7000", "0", "Boost", None, "Nova Grappler", ["Warbeast"], True, "月見里大樹", [
        SENTINEL, PERFECT, VC_DRAW]),
    (13, "Wall Boy Second Wall", "Trigger Unit", 0, "5000", "10000", "Boost", "Heal", "Nova Grappler", ["Battleroid"], False, "Hirokorin", [HEAL]),
    (14, "Memorey Bot, Aldale", "Trigger Unit", 0, "5000", "5000", "Boost", "Draw", "Nova Grappler", ["Battleroid"], False, "とりゆふ", []),
    (15, "Old Anchor", "Trigger Unit", 0, "5000", "10000", "Boost", "Critical", "Nova Grappler", ["Battleroid"], False, "ろぼみすちゃ", []),
    (16, "Cannon Ball Rush", "Trigger Unit", 0, "5000", "10000", "Boost", "Stand", "Nova Grappler", ["Battleroid"], False, "田所哲平", []),
    (17, "Uncanny Dragon King, Azhdabalk", "G Unit", 4, "15000+", "0", "Triple Drive!!!", None, "Nova Grappler", ["Space Dragon"], False, "羽山晃平", [
        STRIDE,
        "{AUTO}{{VC}}{1/TURN}:When your rear-guard attacks, {COST}[{CB:1} & Choose a face down card from your G zone, and turn it "
        "face up], put a Point Counter on one of your point keepers for each of your {REST} front row rear-guards. Then choose one "
        "of your attacking rear-guards, {STAND} it, and it gets {POWER}3000 for each of your Point Counters until end of battle."]),
    (18, "Powered Trooper, Singh", "G Unit", 4, "15000", "0", None, None, "Nova Grappler", ["Battleroid"], False, "とりゆふ", [
        X_ACCESS,
        "{AUTO}:When this unit is placed on {RC}, {COST}[{CB:1} & Choose a face down card from your G zone, and turn it face up], "
        "this unit gets \"{AUTO}{{RC}}{1/TURN}:At the end of the battle this unit attacked, {STAND} this unit.\" until end of turn. "
        + X_TRIPLE]),
    (19, "Meteokaiser, Stiffneid", "G Unit", 4, "0", "15000", None, None, "Nova Grappler", ["Battleroid"], False, "石田バル", [
        G_GUARD,
        "{AUTO}:When this unit is placed on {GC}, put a Point Counter on one of your point keepers. Then if the number of cards in "
        "your hand is four or less, {COST}[{CB:1}], draw a card."]),
    (20, "Counter Sweep", "G Order", 4, "0", "0", None, None, "Nova Grappler", [], False, "葛谷荘人", [
        G_ORDER,
        "Play this when your opponent's card with \"Sentinel\" is placed on {GC}, with {COST}[Choose a card from your hand, and "
        "discard it]!!! Put a Point Counter on one of your point keepers. Then choose one of your units, and it gets {POWER}1000 for "
        "each of your {REST} units until end of turn."]),
]


def record(set_code, row, tetsugai):
    num, name, typ, g, pw, sh, skill, trig, clan, races, sentinel, ill, paras = row
    rec = {"id": f"{set_code}/{num:03d}EN", "n": name, "nj": name, "lang": "en", "set": set_code, "setName": "", "img": "",
           "rar": "TD", "type": typ, "g": g, "pow": pw, "sh": sh, "crit": 1, "skills": [skill] if skill else [],
           "nation": NATION[clan], "clan": clan, "race": races, "reg": "G-Regulation", "txt": "\n".join(paras) or None,
           "ill": ill, "_src": {"en": "kaleb", "jp": "none (English copied)"}}
    if trig:
        rec["trig"] = trig
    if sentinel:
        rec["sent"] = True
    if tetsugai:
        rec["tetsugai"] = True            # second clan, step 2 (piece B)
    return rec


def face(src_dir: Path, num: int, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        Image.open(src_dir / "Card Images" / f"{num:03d}.jpg").convert("RGB").resize((350, 510), Image.LANCZOS).save(out)


def main():
    for set_code, rows, tets in (("GS-TD01", TD01, True), ("GS-TD02", TD02, False)):
        folder, src = SETS[set_code]
        recs = {f"{set_code}/{r[0]:03d}EN": [record(set_code, r, tets)] for r in rows}
        assert len(recs) == 20, set_code
        data = MS / "sets" / folder / "_data"
        (data / "dingdongdb.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        for r in rows:
            face(SRC / src, r[0], MS / "sets" / folder / "art" / "printed" / f"{set_code}_{r[0]:03d}_en.png")
        print(f"{set_code}: {len(recs)} records, faces in sets/{folder}/art/printed")


if __name__ == "__main__":
    main()
