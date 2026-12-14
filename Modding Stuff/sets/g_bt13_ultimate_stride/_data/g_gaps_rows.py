"""g-gaps 2026-11-29 (helper h-bt13): hand rows for the parked G-BT13 keys, as sets/g_bt13_ultimate_stride/_data/
hand_encodings.py takes them (ROWS -> OWN, HIDDEN -> HIDDEN_OWN). Forced tests: bench_ggaps/vgsim/tests/
test_g_gaps_bt13_20261129.py; status per key: g_bt13_ultimate_stride_report.md.

IMPORTANT for the paste: hand_encodings._with_remaps puts the importer's remaps of a flagged Super row UNDER an OWN entry that
starts from it (and adds its __clear__). Every row here names each remapped field itself, so the merge changes nothing; the
tests build the rows through the same merge (bench importer out, else the set's super_hand.json).

Numbers used (the exe's own, or ours in the add-on / G test engine):
  events   426 your unit is placed on VC, 199 this unit is retired by your card's effect (filters on the SOURCE card), 367 this
           unit is retired from RC by a card's effect during your turn, 34 this unit is retired for the cost of your card,
           202 / 122 this unit is retired from RC by your vanguard's ability / for the cost of it, 33 your other unit {STAND}s by
           an ability (filters on the standing unit), 945 ours this card damage zone -> drop, 915 ours this unit becomes engorged,
           1 placed on VC, 9 beginning of your ride phase, 37 / 123 / 11 / 446 / 3 / 7 / 12 as the Super rows have them
  conds    1125 ours battle number <cmp> N, 1077 ours the attack did not hit, 1011 ours your turn, 1000 subject 50 ours Unite
           (cards called this turn), 45 this ability called a card, 28 this ability put a card into the deck, 269 this card is
           your vanguard, 1085 ours this ability's unlocks <cmp> N, 1090 ours this ability's calls <cmp> N, 1094 (g-gaps piece R)
           this ability's results of a type, 7 count of a zone, 5 a card of the zone exists
  filters  8 has a row with header keyword V (56 rescue, 62 engorge, 54 blazing), 3 different name from card id, 907 ours
           position mask (2 = VC), 908 ours previous position mask (0x200 = hand), 910 ours same name as a unit on your VC,
           911 ours face down, 913 ours NOT a card chosen in select V, 914 ours put into the drop zone by a Rescue row this turn
  numbers  954 ours face-up cards in your G zone, 963 ours two per face-up G zone card, 1903 (piece R) cards you called in this
           ability
  zones    high 0x5E RC + drop, 0x1F the units this ability called, 0x23 this card, 0x36 low 6 the heart; low 0x5D not the
           same name as this card, 0x1F same name as the last card chosen in select 0, 0x64 your locked cards, 0x19 both players'
  actions  907 ours the opponent's next trigger check has no effect, 26 damage (with a check), 23 drive, 918 ours stat per count
           (g-gaps P7: 23 drive), 299 FightActCallGuardian, 319 deck top face down into the damage zone, 31 heal, 281 cannot
           call grade == amount from hand to GC, 247 unlock, 128 turn face up, 20 put into the drop zone, 65 / 25 schedule a
           hidden row, 88 + 919 become engorged (as the built G-BT13 engorge rows), 182 exchange
Name parts (ours): 450 Blue Wave, 441 Gurguit, 442 Yasuie, 424 Thavas, 214 Celestial, 193 Liberator, 2 Overlord.
"""
BLUE_WAVE, GURGUIT, YASUIE, THAVAS, CELESTIAL, LIBERATOR = 450, 441, 442, 424, 214, 193
KW_RESCUE, KW_ENGORGE, KW_BLAZING, GB1, GB2, GB3_CONT = 56, 62, 54, 15, 16, 31
CALLED = "0x1f0000"
THIS = "0x210000"
THIS_CARD = "0x230000"


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def cond(step, i, **f):
    """a whole condition entry (every field named, so a base row's leftovers go)"""
    base = dict(kind=0, zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0, subject=0, subject_value=0,
                count=0, count_compare=0)
    return at(f"steps[{step}].conditions[{i}]", **{**base, **f})


def eff(step, i, **f):
    base = dict(cond_zone=0, cond_filters=0, cond_filter=0, cond_filter_value=0, cond_kind=0, cond_count=0, target=0,
                target_filters=0, target_filter=0, target_filter_value=0, target_filter2=0, target_filter2_value=0,
                target_number=0, action=0, amount=0, amount2=0, replace=0, replace_value=0, duration=0)
    return at(f"steps[{step}].effects[{i}]", **{**base, **f})


def sel(step, i, **f):
    base = dict(zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0, filter3=0, filter3_value=0, grade=0,
                grade_compare=0, place=0, number=0, chooser=0)
    return at(f"steps[{step}].selects[{i}]", **{**base, **f})


def trig(i, event, n=None, **f):
    """trigger record i on `event` with no filter (n = the number of triggers, written on record 0; later records join 2)"""
    base = dict(event=event, grade=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0)
    return at(f"triggers[{i}]", join=(n if i == 0 else 2), **{**base, **f})


GB_OFF = cond(0, 0)                   # the Super's condition 699 (Generation Break) slot emptied: the header keyword does it
ROWS, HIDDEN, TWINS = {}, {}, {}

# ---- 003 Dragonic Overlord "The Purge" ---------------------------------------------------------------------------------------
ROWS["G-BT13/003"] = {
    1: {"from": "super:17045#1",
        "set": {"steps[1].effects_count": 2,
                **eff(1, 0, target=1, action=907),
                **eff(1, 1, target="0x1b0000", action=26, amount=1)},
        "_note": "Super row 17045#1 by hand. ACT VC 1/turn, cost: turn a face-down G zone card face up (0x1001c on 0x470003) + a "
                 "hand card with Overlord (part 2) into the soul (0x10004). Step 1: the opponent's damage zone has four or less "
                 "(kind 7 on 0x7000e <= 4), choose one of their vanguards; 'during that damage check all trigger effects are "
                 "nullified' = our 907 (their next trigger check this turn has no effect, bt17.c) placed BEFORE 'deal one "
                 "damage' = 26 (their 964 came after it)"},
}

# ---- 005 / S01 Fanatic Seraph, Gavrail Eden ----------------------------------------------------------------------------------
def _eden(key):
    return {"from": f"super:{key}", "clear": ["steps[0].effects[0]"],
            "set": {"steps[0].effects_count": 0,
                    "steps[1].selects[0].number": (954 << 16) | 2, "steps[1].effects_count": 2,
                    **eff(1, 2),
                    **cond(2, 0, kind=45),
                    **eff(2, 0, target="0x190001", target_number=1903, action=319)},
            "_note": f"Super row {key} by hand. AUTO VC, this unit attacks: choose up to (number 954 = face-up cards in your G "
                     "zone) cards from your damage zone, call them to separate RC (4), +3000 until end of turn on the units "
                     "this ability called (0x6b); if a card was called (45), put as many deck-top cards as you called (number "
                     "1903 = this ability's Call results, g-gaps piece R; their 938) into the damage zone face down (319)"}


ROWS["G-BT13/005"] = {2: _eden("17047#2")}
ROWS["G-BT13/S01"] = {2: _eden("17158#2")}
TWINS["G-BT13/S01"] = "G-BT13/005"

# ---- 008 / S04 Dragonic Overlord "The Destiny" -------------------------------------------------------------------------------
def _destiny(key):
    return {"from": f"super:{key}",
            "set": {**trig(0, 1, n=2, filters=1, filter=908, filter_value=0x200), **trig(1, 9),
                    "steps[0].selects_count": 1, **sel(0, 0, zone="0x30019", number=0x10001),
                    "steps[0].effects_count": 1, **eff(0, 0, target="0x1b0000", action=20)},
            "_note": f"Super row {key} by hand. AUTO VC [SB1], you may: placed on VC (event 1) from hand (our trigger filter 908, "
                     "previous position 9 = hand) or at the beginning of your ride phase (event 9). 'Choose any circle other than "
                     "VC and put all the cards on it into the drop zone' = choose one card on a rear-guard circle of either "
                     "player (0x30019) and put it into the drop zone (20; their 1058)",
            "_close": "near: a circle is chosen through the card on it, so a locked card (not a unit) cannot be chosen and an "
                      "empty circle cannot be chosen (which would do nothing)"}


ROWS["G-BT13/008"] = {0: _destiny("17050#0")}
ROWS["G-BT13/S04"] = {0: _destiny("17161#0")}
TWINS["G-BT13/S04"] = "G-BT13/008"

# ---- 009 / S05 New Destruction Emperor, Gaia Devastate -----------------------------------------------------------------------
def _devastate(key, own):
    return {"from": f"super:{key}", "clear": ["steps[0].conditions[0]"],
            "set": {**trig(0, 915, n=1), "steps[0].conditions_count": 0,
                    "steps[0].costs[1].filter_value": own,
                    "steps[0].effects_count": 1, **eff(0, 1),
                    "steps": 3,
                    "steps[1].conditions_count": 0, **cond(1, 0),
                    "steps[1].selects_count": 1, **sel(1, 0, zone="0x30019", number=(963 << 16) | 1, chooser=256),
                    "steps[1].effects_count": 1, **eff(1, 0, target="0x1b0000", action=20), **eff(1, 1), **eff(1, 2),
                    "steps[2].conditions_count": 1, **cond(2, 0, kind=1094, count=0x803, count_compare=1),
                    "steps[2].effects_count": 3,
                    **eff(2, 0, target=THIS, action=1, amount=10000, duration=1),
                    **eff(2, 1, target=THIS, action=3, amount=1, duration=1),
                    **eff(2, 2, target=THIS, action=23, amount=1, duration=1)},
            "_note": f"Super row {key} by hand. AUTO VC [CB1 + turn a face-down G zone card named as this unit face up], you may: "
                     "this unit becomes engorged (our event 915). Draw 1 (5). 'Choose up to two circles other than VC per face-up "
                     "G zone card, all cards on them into the drop zone' = choose up to (number 963 = two per face-up G zone "
                     "card) cards on the rear-guard circles of either player (0x30019), put them into the drop zone (20; their "
                     "1334). 'If three or more of YOUR cards were put': condition 1094 (g-gaps piece R) type 8 (action 20 on a field "
                     "unit is the game's FightActRetreat, store type 8), side 0 yours, >= 3 (their 1344) -> +10000 / critical +1 / drive +1 until end of turn",
            "_close": "near: a circle is chosen through the card on it, so locked cards cannot be chosen"}


ROWS["G-BT13/009"] = {2: _devastate("17051#2", 25809)}
ROWS["G-BT13/S05"] = {2: _devastate("17162#2", 25925)}
TWINS["G-BT13/S05"] = "G-BT13/009"

# ---- 010 / S06 Dharma Deity of the Five Precepts, Yasuie Genma ---------------------------------------------------------------
def _genma(key):
    return {"from": f"super:{key}", "clear": ["steps[0].effects[0]"],
            "set": {"steps[0].costs[1].filter": 911, "steps[0].costs[1].filter_value": 0, "steps[0].effects_count": 0,
                    "steps[1].selects[0].zone": "0x5e0001"},
            "_note": f"Super row {key} by hand. ACT VC 1/turn [SB1 + turn a face-down (our filter 911) G zone card named as this "
                     "unit face up]. Step 1: choose a card from your RC or drop zone (zone high 0x5E = RC + drop on the select "
                     "itself; their 905 -7 mask 40). Step 2: up to one deck card with the same name as that card (0x5001f), call "
                     "(4), shuffle (12), and the called unit (0x6b) is scheduled (65, hidden row 3): at the end of that turn it "
                     "returns to your hand"}


ROWS["G-BT13/010"] = {1: _genma("17052#1")}
ROWS["G-BT13/S06"] = {1: _genma("17163#1")}
TWINS["G-BT13/S06"] = "G-BT13/010"

# ---- 014 Black Prepare, Arakiba ----------------------------------------------------------------------------------------------
_did = lambda step: cond(step, 0, kind=45)        # noqa: E731  "If you do" = this ability called a card (to GC)
ROWS["G-BT13/014"] = {
    2: {"from": "super:17056#2",
        "set": {"steps[0].conditions[0].filter": 8, "steps[0].conditions[0].filter_value": KW_RESCUE,
                **eff(0, 0, target="0x1b0000", action=299),
                **eff(0, 1, target=CALLED, action=2, amount=15000, duration=2),
                **_did(1), **_did(2), **_did(3)},
        "_note": "Super row 17056#2 by hand. Rescue 1 AUTO in the damage zone (circle 19), event 446 (your unit is attacked, guard "
                 "step), the attacked unit of yours (0x1002c) has the rescue ability (filter 8 = 56). You may choose this face-up "
                 "card (0x230002): it is called to GC (the game's 299 FightActCallGuardian; their 136 only calls revealed deck "
                 "cards) and the called card (0x1f) gets shield +15000 until end of that battle. 'If you do' on steps 1-3 = "
                 "condition 45 (this ability called a card; their filter 0x29000000 on the GC): deck top face down into the "
                 "damage zone (319), choose a damage zone card and heal it (31), choose one of your vanguards and deal one "
                 "damage (26)"},
}

# ---- 024 / S12 Blue Storm Breaking Dragon, Engulf Maelstrom ------------------------------------------------------------------
def _engulf(key, part):
    def soul(n):
        return dict(kind=7, zone="0x80001", filters=1, filter=2, filter_value=part, count=n, count_compare=1)
    s = {"steps": 4, "steps[0].conditions_count": 2,
         **cond(0, 0, kind=1125, count=4, count_compare=5), **cond(0, 1, **soul(1)),
         "steps[0].effects_count": 1, **eff(0, 0, target="0x26000e", action=281, amount=0, duration=0x20000)}
    for k in (1, 2, 3):
        s.update({f"steps[{k}].conditions_count": 1, **cond(k, 0, **soul(k + 1)),
                  f"steps[{k}].effects_count": 1, **eff(k, 0, target="0x26000e", action=281, amount=k, duration=0x20000)})
    return {"from": f"super:{key}", "set": s,
            "_note": f"Super row {key} by hand. CONT VC, Wave 4th battle only = our condition 1125 (battle number == 4; their 892 "
                     f"mask 8). 'The opponent cannot call from hand to GC cards with grade less than the number of Maelstrom "
                     f"(part {part}) cards in your soul during the battle this unit attacked' = four steps, each 'N or more such "
                     "cards in your soul' (kind 7 on 0x80001) -> the game's 281 (cannot call grade == N - 1 from hand to GC, "
                     "status 150, during the battle this unit attacks) on the opponent (their 1337)",
            "_close": "near: with five or more Maelstrom cards in your soul the grade 4 cards (G guardians from the G zone) are "
                      "not stopped (281 is hand only, four steps)"}


# (ROWS for 024 / S12 are filled in below once the Maelstrom name part is known: MAELSTROM)
MAELSTROM = 60
ROWS["G-BT13/024"] = {1: _engulf("17066#1", MAELSTROM)}
ROWS["G-BT13/S12"] = {1: _engulf("17169#1", MAELSTROM)}
TWINS["G-BT13/S12"] = "G-BT13/024"

# ---- 043 Stealth Rogue of Revenge, Ooboshi -----------------------------------------------------------------------------------
ROWS["G-BT13/043"] = {
    1: {"from": "super:17085#1",
        "set": {"keyword": GB2, **GB_OFF, **cond(0, 1, kind=1077),
                "steps[0].conditions[2].filter_value": YASUIE,
                **eff(0, 0, target=THIS, action=18, amount=2, duration=1)},
        "_note": "Super row 17085#1 by hand. Shadowstitch AUTO RC 1/turn GB2 (keyword 16), event 37 (end of the battle your "
                 "other unit attacked a vanguard), 'that attack did not hit' = our condition 1077 (their 1340, which is another "
                 "thing in ours), a vanguard with Yasuie (part 442): this unit gets the hidden CONT row 2 until end of turn "
                 "(18; their row put the CONT-only status 21 straight into the AUTO) and +7000 until end of turn"},
}
HIDDEN["G-BT13/043"] = [
    {"from": "super:17109#2", "set": {**eff(0, 0, target=THIS, action=21)},
     "_note": "hidden row 2, granted by #1 (18): [CONT](RC) this unit can attack from the back row (21 GetAttackBackRow); base = "
              "the Super's hidden CONT row 17109#2 (RC, one effect on this unit)"}]

# ---- 055 Thermic Shot Nurse --------------------------------------------------------------------------------------------------
ROWS["G-BT13/055"] = {
    0: {"from": "super:17097#0",
        "set": {**trig(0, 945, n=1), "keyword": GB1, **GB_OFF,
                **cond(1, 0, kind=5, zone=THIS_CARD, filters=1, filter=914, filter_value=1)},
        "_note": "Super row 17097#0 by hand. AUTO GB1 (keyword 15), our event 945 (this card is put into the drop zone from your "
                 "damage zone; their 0x2FA sub 42): Soul Charge 1 (7). Step 1: 'if it is due to the effect of your card with the "
                 "rescue ability' = this card (0x23) passes our filter 914 (put into the drop zone by a Rescue row this turn; "
                 "their 802 cause 4): you may call this card to RC (4)"},
}

# ---- 059 Initial Celestial, Ruhiel -------------------------------------------------------------------------------------------
ROWS["G-BT13/059"] = {
    1: {"from": "super:17101#1",
        "set": {**trig(0, 426, n=1, filters=1, filter=2, filter_value=CELESTIAL),
                **cond(1, 0, kind=7, zone="0x70002", filters=1, filter=910, filter_value=1, count=1, count_compare=1),
                "steps[0].selects_count": 1, "steps[0].selects[0].number": 0x10001, "steps[0].selects[0].chooser": 0,
                **eff(0, 0, target="0x1b0000", action=6)},
        "entries": {"steps[0].selects[0]": "BT02/048#0:steps[1].selects[0]"},
        "_note": "Super row 17101#1 by hand. AUTO RC [put this unit into your soul], you may: the game's event 426 (your unit is "
                 "placed on VC) with the trigger filter name part Celestial (214) (their 0x2FA sub 8, carrier in slot 2): "
                 "Counter Charge 1 = choose a face-down damage card (BT02/048's select) + the game's 6 FightActCounterCharge on it (the Super's '6 on you' form charges nothing). Step 1: a face-up damage zone card (0x70002) with the same name as a unit on your VC "
                 "(our filter 910; their 805) -> draw 1",
        "_close": "NOT PROVEN: the draw branch did not draw in vgsim (see the report); do not paste before it is checked"},
}

# ---- 062 Nutrient Angel ------------------------------------------------------------------------------------------------------
ROWS["G-BT13/062"] = {
    0: {"from": "super:17104#0", "clear": ["steps[0].effects[0]"],
        "entries": {"steps[1].selects[0]": "BT09/011#0:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT02/048#0:steps[1].effects[0]",
                    "steps[2].selects[0]": "BT09/011#0:steps[0].selects[0]",
                    "steps[2].effects[0]": "BT02/048#0:steps[1].effects[0]"},
        "set": {"keyword": GB1, **GB_OFF, "steps": 3,
                "steps[0].selects_count": 1, **sel(0, 0, zone="0x10064", number=0x20001, chooser=256),
                "steps[0].effects_count": 1, **eff(0, 0, target="0x1b0000", action=247),
                "steps[1].conditions_count": 1, **cond(1, 0, kind=1085, count=2, count_compare=4),
                "steps[1].selects_count": 1, "steps[1].selects[0].number": 0x10001, "steps[1].selects[0].chooser": 256,
                "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1b0000",
                "steps[2].conditions_count": 1, **cond(2, 0, kind=1085, count=1, count_compare=4),
                "steps[2].selects_count": 1, "steps[2].selects[0].number": 0x10001, "steps[2].selects[0].chooser": 256,
                "steps[2].effects_count": 1, "steps[2].effects[0].target": "0x1b0000"},
        "_note": "Super row 17104#0 by hand. ACT RC GB1 [CB1 + put this unit into your soul]: 'choose up to two cards in total on "
                 "your circles or in your damage zone and turn them face up' (their 905 -7 mask 0x810): step 0 = up to two of "
                 "your locked cards (0x10064) are unlocked (247 = turned face up on a circle); step 1, fewer than two unlocked "
                 "(our 1085 < 2): up to one face-down damage zone card face up (128, BT09/011's select); step 2, none unlocked "
                 "(1085 < 1): up to one more"},
}

# ---- 067 Knight of Insolation, Carinus ---------------------------------------------------------------------------------------
ROWS["G-BT13/067"] = {
    1: {"from": "super:17109#1", "clear": ["steps[0].selects[1]"],
        "set": {"keyword": GB1, **GB_OFF, **cond(0, 1, kind=1000, subject=50, count=2, count_compare=1),
                "steps[0].selects_count": 1,
                "steps[1].conditions[0].filter_value": GURGUIT,
                **sel(1, 0, zone="0x3005d", number=0x10001, chooser=256),
                **cond(2, 0, kind=28),
                "steps[2].selects_count": 1, "steps[2].selects[0].number": 0x10001, "steps[2].selects[0].chooser": 0,
                **eff(2, 1, target="0x1b0000", action=6)},
        "entries": {"steps[2].selects[0]": "BT02/048#0:steps[1].selects[0]"},
        "_note": "Super row 17109#1 by hand. ACT RC GB1 (keyword 15) Unite = our condition 1000 subject 50 >= 2 (cards called this "
                 "turn) [REST this unit]: choose one of your units, +4000 until end of turn. Step 1: a vanguard with Gurguit "
                 "(441): you may choose one of your rear-guards with a different name from this unit (zone low 0x5D; their "
                 "filter 0x29810100), it goes to the bottom of your deck (41). Step 2: 'if you do' = condition 28 (this ability "
                 "put a card into the deck): draw 1, Counter Charge 1 (a face-down damage card chosen, BT02/048's select, + 6 on it)"},
}

# ---- 080 Gliding Dragon, Dimorglide ------------------------------------------------------------------------------------------
ROWS["G-BT13/080"] = {
    1: {"from": "super:17122#1", "clear": ["steps[0].conditions[0]"],
        "set": {**trig(0, 199, n=1, filters=1, filter=8, filter_value=KW_ENGORGE), "steps[0].conditions_count": 0,
                "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 8, "steps[0].selects[0].filter_value": KW_ENGORGE,
                "steps[0].effects_count": 2,
                **eff(0, 0, target="0x1b0000", action=88, amount=2, duration=1),
                **eff(0, 1, target="0x1b0000", action=919)},
        "_note": "Super row 17122#1 by hand. AUTO [SB1 + put this card on the bottom of your deck], you may: the game's event 199 "
                 "(this unit is retired by your card's effect) with the trigger filter 'the SOURCE card has an engorge row' "
                 "(filter 8 = 62; their 144 + 802 cause 10 pair (8, 62)). Choose any number of your units with the engorge "
                 "ability (filter 8 = 62): they become engorged until end of turn = 88 grants this card's engorged marker row "
                 "(hidden row 2, keyword 201) + our 919 (event 915 for them), as the built engorge rows"},
}

# ---- 081 Buckshot Dragon, Spread Amarga --------------------------------------------------------------------------------------
ROWS["G-BT13/081"] = {
    0: {"from": "super:17123#0", "clear": ["steps[0].conditions[2]"],
        "set": {**trig(0, 367, n=1), "keyword": GB1, **GB_OFF, **cond(0, 1, kind=1011),
                "steps[0].conditions_count": 2},
        "_note": "Super row 17123#0 by hand. AUTO GB1 [CB1], you may: 'retired from RC for the effect or cost of any card during "
                 "your turn' = the game's 367 (retired from RC by a card, FightActRetreat with a source: fired for costs too, "
                 "as vgsim reads the exe; a second trigger on 34 made it trigger twice for a cost), + our condition 1011 (it is your turn; their 369 count 4 and 802 cause 20): "
                 "draw 1, then call a card from your hand"},
}

# ---- 082 Black Wing Dragon, Raven Ptera / 084 Child Dragon, Little Tyranno ---------------------------------------------------
_VG_ENGORGE = dict(kind=5, zone="0x20001", filters=1, filter=8, filter_value=KW_ENGORGE)
_BY_VG = trig(0, 202, n=1)
ROWS["G-BT13/082"] = {
    1: {"from": "super:17124#1",
        "set": {**_BY_VG, "keyword": GB1, **cond(0, 0, **_VG_ENGORGE),
                "steps[0].selects_count": 1, **sel(0, 0, zone=THIS_CARD, number=0x10002, chooser=256),
                **eff(0, 0, target="0x1b0000", action=4),
                **cond(1, 0, kind=7, zone="0x70002", count=1, count_compare=2),
                "steps[1].selects_count": 1, "steps[1].selects[0].number": 0x10001, "steps[1].selects[0].chooser": 0,
                **eff(1, 0, target="0x1b0000", action=6)},
        "entries": {"steps[1].selects[0]": "BT02/048#0:steps[1].selects[0]"},
        "_note": "Super row 17124#1 by hand. AUTO GB1 [SB1], you may: 'retired from RC for the effect or cost of your vanguard with "
                 "the engorge ability' (their timing 795) = the game's 202 (retired from RC by your vanguard's ability: "
                 "FightActRetreat fires it for a cost too, 122 only adds 'it was a cost'), + condition 'your vanguard has an engorge row' (kind 5 on 0x20001, "
                 "filter 8 = 62). Call this card (0x23, with the circle choice) to RC (4). Step 1: one or less face-up damage "
                 "zone cards (kind 7 on 0x70002 <= 1): Counter Charge 1 (6; the Super row has 7 Soul Charge, the printed text "
                 "says Counter Charge)"},
}
ROWS["G-BT13/084"] = {
    1: {"from": "super:17126#1",
        "set": {**_BY_VG, "keyword": GB1, **cond(0, 0, **_VG_ENGORGE),
                "steps[1].selects[0].filters": 1, "steps[1].selects[0].filter": 3, "steps[1].selects[0].filter_value": 25884},
        "_note": "Super row 17126#1 by hand. AUTO GB1 [CB1 + put this card into your soul], you may: trigger 202 and the "
                 "'your vanguard has an engorge row' condition as G-BT13/082 (their timing 795). Look at four (9), call up to "
                 "two with a different name from this card (filter 3 = own id; their 0x38 form) to RC, the rest to the bottom "
                 "of your deck (41)"},
}

# ---- 085 Furious Hair Stealth Rogue, Ikkaku ----------------------------------------------------------------------------------
ROWS["G-BT13/085"] = {
    1: {"from": "super:17127#1", "clear": ["steps[0].effects[0]"],
        "set": {"keyword": GB1, **GB_OFF, **cond(0, 1, kind=1077), "steps[0].effects_count": 0,
                "steps[1].selects[0].place": 37},
        "_note": "Super row 17127#1 by hand. Shadowstitch AUTO VC / RC GB1 [CB1], you may: event 123 (end of the battle this unit "
                 "attacked a vanguard), 'that attack did not hit' = our 1077. Choose a grade 1 or 2 card from your drop zone; "
                 "up to one deck card with the same name (0x5001f) is called to an RC this unit is not on (our select place 37; "
                 "their 905 hi 2), shuffle, the called unit (0x6b) is scheduled (65, hidden row 2): at the end of that turn it "
                 "goes to the bottom of your deck"},
}

# ---- 088 Stealth Rogue of Entertainment, Senbei ------------------------------------------------------------------------------
ROWS["G-BT13/088"] = {
    0: {"from": "super:17130#0",
        "set": {"steps": 2,
                "steps[0].conditions_count": 1, **cond(0, 0, kind=7, zone="0x10001", count=2, count_compare=1),
                "steps[0].selects_count": 1, **sel(0, 0, zone="0x10001", number=0x10001),
                "steps[0].effects_count": 1, **eff(0, 0, target="0x1b0000", action=1, amount=-5000, duration=1),
                "steps[1].selects_count": 1, **sel(1, 0, zone="0x10001", filters=1, filter=913, filter_value=0, number=0x10001),
                "steps[1].effects_count": 2,
                **eff(1, 0, target="0x1b0000", action=1, amount=5000, duration=1),
                **eff(1, 1, target=THIS, action=65, amount=2)},
        "_note": "Super row 17130#0 by hand. ACT RC 1/turn [CB1 + a drop zone card to the bottom of your deck]: 'choose two of your "
                 "units, one gets -5000 and another +5000 until end of turn' = with two or more units (kind 7 on 0x10001 >= 2), "
                 "step 0 choose one of your units: -5000; step 1 choose one of your units that is NOT the one chosen in step 0 "
                 "(our filter 913 value 0; their 0x29 references): +5000. This unit is scheduled (65, hidden row 2): at the end "
                 "of that turn it returns to your hand"},
}

# ---- 092 Power Flicker -------------------------------------------------------------------------------------------------------
ROWS["G-BT13/092"] = {
    0: {"from": "super:17134#0",
        "set": {"keyword": GB1, **GB_OFF, **cond(1, 0, kind=269)},
        "_note": "Super row 17134#0 by hand. AUTO VC / RC GB1 [CB1], you may: event 11 (end of the battle this unit attacked): call "
                 "up to one card from your hand to an open RC, the called unit (0x6b) +2000 until end of turn. Step 1: 'if this "
                 "unit is on your VC' = the game's condition 269 (this card is your vanguard; their filter 0x2000002): the "
                 "called unit +2000"},
}

# ---- 102 Blue Wave Dragon, Arsenal Fleet Dragon ------------------------------------------------------------------------------
ROWS["G-BT13/102"] = {
    1: {"from": "super:17144#1", "clear": ["steps[0].conditions[0]"],
        "set": {**trig(0, 33, n=1, filters=2, filter=2, filter_value=BLUE_WAVE, filter2=907, filter2_value=2),
                "steps[0].conditions_count": 0},
        "_note": "Super row 17144#1 by hand. AUTO in the drop zone (circle 9) [SB1], you may: the game's event 33 (your other unit "
                 "{STAND}s by an ability; the trigger filters test the standing unit): name part Blue Wave (450) AND on VC (our "
                 "filter 907 mask 2; their 0x2000002). Return this card (0x23) to your hand (28). 'Due to the effect of your "
                 "card' (their 802 cause 6) is not tested",
        "_close": "near: an opponent's effect that {STAND}s your Blue Wave vanguard would trigger it too (no such card in the pool)"},
}

# ---- 103 Battle Siren, Cipla / 106 Dragon Rider, Dinos (Wave) ----------------------------------------------------------------
ROWS["G-BT13/103"] = {
    1: {"from": "super:17145#1",
        "set": {"keyword": GB1,
                **cond(0, 0, kind=1125, count=2, count_compare=1), **cond(0, 1, kind=1125, count=4, count_compare=2),
                "steps[0].conditions[2].filter_value": THAVAS},
        "_note": "Super row 17145#1 by hand. AUTO RC GB1 (keyword 15) Wave 2nd to 4th battle = our condition 1125 twice (battle "
                 "number >= 2 AND <= 4; their 892 mask 14) [CB1], you may: this unit attacks a vanguard (12), a vanguard with "
                 "Thavas (424): draw 1, +3000 until end of that battle"},
}
ROWS["G-BT13/106"] = {
    1: {"from": "super:17148#1",
        "set": {"keyword": GB1,
                **cond(0, 0, kind=5, zone="0x20001", filters=1, filter=2, filter_value=THAVAS),
                **cond(0, 1, kind=1125, count=1, count_compare=0x20005), **cond(0, 2, kind=1125, count=4, count_compare=0x20005),
                "steps[0].selects[0].zone": "0x30018"},
        "_note": "Super row 17148#1 by hand. AUTO RC GB1 (keyword 15) Wave 1st or 4th battle [SB1], you may: this unit boosts (7). "
                 "Conditions = a vanguard with Thavas (424) AND (battle number == 1 OR == 4): our 1125 twice with the game's OR "
                 "join (count_compare high half 2; their 892 mask 9). Your opponent chooses one of their rear-guards (zone 0x30018 + chooser 1, retail "
                 "BT03/002#1; the Super's 0x3000e made it one of yours) and retires it"},
}
