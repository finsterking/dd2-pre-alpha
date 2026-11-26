"""Hand encodings for BT12 "Binding Force of the Black Rings" (same format as sets/bt11/_data/hand_encodings.py).
apply_hand.py writes them into the specs (the printed texts stay); they win over every automatic encoding.

Sources: tools/find_rows.py. Facts used here: soul count = kind 7 zone 0x80001 (BT03/006#1); power per <clan> in soul =
action 288 (BT03/002#0, BT07/005#0); cost "lock your rear-guard" = type 0x22 (D-SS04/001#1); lock = action 242; "with
{LB:4}" = filter 8 value 26 (a card with an ability of header keyword 26); bind the top card face up = action 49
(D-LBT01/002#0); any locked card = condition kind 162, locked cards = zone 0x10066 (DZ-BT06); event 64 another of
your units placed on RC, 210 this unit from the deck, 140 this unit from soul, 345 guard step of a battle this
unit was attacked in, 21 end of the battle this unit boosted, 295 placed in this unit's column, 4 this unit rides.
Other mods' cards are named through name parts, never by id: their mod may be switched off.
"""
SHADOW_PALADIN, GOLD_PALADIN, NARUKAMI, LINK_JOKER, DARK_IRREGULARS, PALE_MOON = 5, 6, 12, 15, 17, 18
LIBERATOR, ERADICATOR, STAR_VADER, REVENGER = 193, 194, 217, 218
AMON, DUNGAREE, SILVER_THORN, VOWING, VOWING_SWORD, BLASTER_BLADE_L, BLASTER_DARK_R = 250, 251, 252, 253, 254, 263, 264
# parts these specs use besides new_name_parts.json. The BT12 mod declares them too: its rows must not depend on
# the TD10 / TD11 mod being on (a key the loader does not know crashes the game).
EXTRA_PARTS = {"Vowing": VOWING, "Vowing Sword Dragon": VOWING_SWORD, "Blaster Blade Liberator": BLASTER_BLADE_L,
               "Blaster Dark Revenger": BLASTER_DARK_R, "Star-vader": STAR_VADER, "Revenger": REVENGER}
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
NO_LB = {"keyword": 0, "active_kind": 0, "active_value": 0}
MAY = {"flags": "0x10000"}
CB1, CB2, CB3 = "0x10001", "0x20001", "0x30001"
CLAN_AND = "0x10010"                                # filter 16 joined by AND to the next pair (PR/0083#0)
LB_KEYWORD = 26
LOCK_SELECT, LOCK = "D-SS04/001#1:steps[0].selects[0]", "D-SS04/001#1:steps[0].effects[0]"
LOCK_COST = "D-SS04/001#1:steps[0].costs[1]"         # cost type 0x22 zone 0x30001
SOUL_COUNT = "BT03/006#1:steps[1].conditions[0]"     # kind 7 zone 0x80001 clan count compare 1
VG_CLAN = "BT04/010#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 clan
VG_PART = "BT05/014#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 name part
SOUL_NAMED = "EB03/029#0:steps[0].conditions[0]"     # kind 5 zone 0x80001 filter 1
ANY_LOCKED = "DZ-BT06/088#0:steps[0].conditions[0]"  # kind 162 (its or-join is cleared with count_compare 0)
COUNT_RG = "EB03/007#1:steps[0].conditions[0]"       # kind 7 zone 0x3000e count compare
SC = "BT05/076#0:steps[0].effects[0]"                # Soul Charge: action 7 amount N
POWER_EOT = "BT09/007#0:steps[0].effects[0]"         # this unit +N until end of turn
POWER_EOB = "BT04/010#0:steps[0].effects[0]"         # this unit +N until end of battle
CRIT_EOT = "BT09/007#0:steps[0].effects[1]"          # this unit +1 crit until end of turn
DRAW = "BT09/012#1:steps[0].effects[0]"              # draw (amount N)
CB_COST = "BT02/057#0:steps[0].costs[0]"             # counter blast (cost value N)
SOUL_COST = "BT02/048#0:steps[0].costs[0]"           # put this unit into your soul
RETIRE_SELECT, RETIRE = "BT01/033#1:steps[0].selects[0]", "BT01/033#1:steps[0].effects[0]"
GRANT = "BT08/039#1:steps[0].effects[1]"             # action 88 on the chosen unit, until end of turn; amount = row


def cid(n):
    """Id of BT12/NNN."""
    return 14200 + n


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def perfect_guard(clan):
    return {"from": "BT09/016#1", "set": {"steps[0].costs[0].filter_value": clan,
                                          "steps[0].selects[0].filter_value": clan},
            "_note": f"BT09/016#1 (Narukami perfect guard) with clan {clan}"}


def lb_attacker(clan):
    """VC/RC attacks, a <clan> vanguard or rear-guard with LB4 -> +3000."""
    return {"from": "BT08/040#2",
            "set": {**at("steps[0].conditions[0]", zone="0x10001", filters=2, filter=CLAN_AND, filter_value=clan,
                         filter2=8, filter2_value=LB_KEYWORD),
                    "steps[0].effects[0].amount": 3000},
            "_note": f"BT08/040#2 (VC/RC attacks) +3000; condition: one of your units with clan {clan} and an ability "
                     "of keyword 26 (filter 8 = Limit Break)",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): selector filter 8 = has an ability with header keyword V (0x1400b9060); 26 = Limit Break"}


def lb_booster(clan):
    """[CB1] RC boosts a <clan> with LB4 -> boosted +3000."""
    return {"from": "TD06/012#0",
            "set": {"triggers[0].filters": 2, "triggers[0].filter": CLAN_AND, "triggers[0].filter_value": clan,
                    "triggers[0].filter2": 8, "triggers[0].filter2_value": LB_KEYWORD,
                    "steps[0].costs[0].cost": CB1, "steps[0].effects[0].amount": 3000},
            "_note": f"TD06/012#0 (boosts X -> boosted +5000) with trigger clan {clan} + filter 8 = 26, [CB1], +3000",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): trigger filter 8 = card_has_keyword on the event card's live card (0x1400b200b)"}


def lb_soul_draw(clan):
    """[soul] an attack hits a VG in the battle this boosted a <clan> with LB4 -> draw."""
    return {"from": "BT08/091#0",
            "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": DRAW},
            "set": {"triggers[0].filters": 2, "triggers[0].filter": CLAN_AND, "triggers[0].filter_value": clan,
                    "triggers[0].filter2": 8, "triggers[0].filter2_value": LB_KEYWORD,
                    "steps[0].effects[0].amount": 1},
            "_note": f"BT08/091#0 (event 30) with trigger clan {clan} + filter 8 = 26, cost soul, draw 1",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): trigger filter 8 = card_has_keyword on the event card's live card (0x1400b200b)"}


def paid_attack(clan):
    """[CB1-<clan>] VC/RC attacks, <clan> vanguard -> +4000."""
    return {"from": "PR/0005#0",
            "set": {"steps[0].conditions[0].filter_value": clan, "steps[0].costs[0].cost": CB1,
                    "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 16,
                    "steps[0].costs[0].filter_value": clan, "steps[0].effects[0].amount": 4000},
            "_note": f"PR/0005#0 with clan {clan}, [CB1] filtered to the clan, +4000",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)"}


def other_g3_placed(clan):
    return {"from": "BT03/041#0",
            "entries": {"steps[0].effects[0]": POWER_EOT},
            "set": {"flags": 0, "circle_count": 2, "circle": "0x20001", "triggers[0].filters": 2,
                    "triggers[0].filter": CLAN_AND, "triggers[0].filter_value": clan, "triggers[0].filter2": 18,
                    "triggers[0].filter2_value": 3, "steps[0].effects[0].amount": 3000},
            "_note": f"BT03/041#0 (event 64 another of your units placed on RC) with clan {clan} + grade >= 3, +3000 EOT"}


def g3_on_vc(clan):
    return {"from": "PR/0083#0", "set": {"triggers[0].filter_value": clan},
            "_note": f"PR/0083#0 (your grade 3 <<clan>> placed on VC -> +10000) with clan {clan}"}


def from_deck_ally(clan_part):
    """RC, your other GP placed on RC, Liberator vanguard -> +3000 EOT."""
    return {"from": "BT03/041#0",
            "entries": {"steps[0].effects[0]": POWER_EOT, "steps[0].conditions[0]": VG_PART},
            "set": {"flags": 0, "circle": 2, "triggers[0].filter_value": GOLD_PALADIN,
                    "steps[0].conditions[0].filter_value": clan_part, "steps[0].effects[0].amount": 3000},
            "_note": "BT03/041#0 (event 64) with clan 6, Liberator vanguard (part 193), +3000 EOT",
            "_close": "APPROX: any other Gold Paladin placed on RC, not only from the deck (no such event)"}


def lock_on_hit(circle, cost=None, vg=None):
    entries = {"steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[0]": LOCK}
    s = {"circle": circle}
    close = {}
    if cost:
        entries["steps[0].costs[0]"] = CB_COST
        s.update({"steps[0].costs[0].cost": cost, **MAY})
    if vg:
        entries["steps[0].conditions[0]"] = VG_CLAN
        entries["steps[0].conditions[1]"] = ANY_LOCKED
        s.update({"steps[0].conditions[0].filter_value": vg, "steps[0].conditions[1].count_compare": 0})
        close = {"_close": "APPROX: 'your opponent has a locked card' is any player's locked card (kind 162)"}
    return {"from": "BT08/061#0", "entries": entries, "set": s,
            "_note": "BT08/061#0 (attack hits a vanguard) with D-SS04/001#1's lock of an opponent's RG", **close}


def locked_bonus():
    return {"from": "EB03/029#0",
            "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": ANY_LOCKED},
            "set": {"circle": 2, "steps[0].conditions[0].filter_value": LINK_JOKER,
                    "steps[0].conditions[1].count_compare": 0, "steps[0].effects[0].amount": 2000,
                    "steps[0].effects[0].duration": "0x80000"},
            "_note": "CONT RC, your turn: Link Joker vanguard and a locked card -> +2000",
            "_close": "APPROX: no 'when locked' event exists: +2000 once while any card is locked on your turn, "
                      "instead of +2000 for each lock"}


def silver_thorn_call(event_part):
    """[CB1] choose up to one "Silver Thorn" from soul, call it; at the end of that turn it goes back to the soul."""
    return {"from": "BT03/003#0",
            "entries": {"steps[0].effects[1]": "BT07/016#0:steps[0].effects[1]"},
            "clear": ["steps[0].costs[1]"],
            "set": {**MAY, **event_part, "steps[0].conditions[0].filter_value": PALE_MOON,
                    **at("steps[0].selects[0]", zone="0x80001", filters=1, filter=2, filter_value=SILVER_THORN)},
            "_note": "BT03/003#0 ([CB1], call from soul) + BT07/016#0's effect 65 on 'this card' (0x230000), which schedules "
                     "hidden row #1"}


RETURN_TO_SOUL = {"from": "BT05/034#2", "set": {"steps[0].effects[0].action": 22},
                  "_note": "hidden row scheduled by effect 65: BT05/034#2 (rear-guard calls, return at end of that turn, target "
                           "0x6b0000 = the unit this ability called) into the soul (action 22) instead of the hand",
                  "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): target 0x6b (the unit this ability called) is retail BT05/034#2's; action 22 (0x1402ff500) - the action's handler takes the effect's target list (effect dispatcher 0x1402f5140: [rbp+0x11b0])"}


def look_to_soul():
    return {"entries": {}, "set": {"steps[0].effects[0].target_number": 2,
                                   **at("steps[1].selects[0]", filter=2, filter_value=SILVER_THORN),
                                   "steps[1].effects[0].action": 22, "steps[2].selects[0].number": 2}}


HAND = {
    # ---- Dark Irregulars ----
    "BT12/007": {0: {
        "from": "BT07/005#0",
        "entries": {"steps[0].costs[0]": LOCK_COST, "steps[0].effects[0]": "BT07/005#0:steps[0].effects[1]",
                    "steps[1].conditions[0]": SOUL_COUNT, "steps[1].effects[0]": CRIT_EOT},
        "clear": ["steps[0].effects[1]"],
        "set": {"flags": 1, "steps": 2, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 16,
                "steps[0].costs[0].filter_value": DARK_IRREGULARS, "steps[1].conditions[0].filter_value": DARK_IRREGULARS},
        "_note": "BT07/005#0 (ACT VC LB4, +1000 per DI in soul EOT, action 288) with the cost 'lock a DI RG' (type "
                 "0x22), once per turn (flags 1), soul >= 6 -> +1 crit EOT"}},
    "BT12/015": {
        0: {"from": "EB01/034#2",
            "steps": {"0": "PR/0067#2:0", "1": "EB01/034#2:0"},
            "entries": {"steps[0].effects[0]": GRANT},
            "clear": ["steps[0].costs[0]", "steps[1].effects[1]"],
            "set": {**LB4, "triggers[0].filter_value": DARK_IRREGULARS, "steps[0].selects[0].zone": "0x30001",
                    "steps[0].selects[0].filter_value": DARK_IRREGULARS, "steps[0].selects[0].number": "0x30001",
                    "steps[0].effects[0].amount": 3, "steps[1].effects[0].amount": 10000},
            "_note": "the author's Break Ride template (TD08/001): up to three DI RGs get hidden row #3 (action 88 "
                     "as BT08/039#1); your vanguard +10000"},
        1: {"from": "BT04/010#0",
            "entries": {"steps[0].effects[0]": SC, "steps[0].effects[1]": POWER_EOB},
            "clear": ["steps[0].conditions[0]"],
            "set": {"circle": 1, "steps[0].effects[0].amount": 1, "steps[0].effects[1].amount": 1000},
            "_note": "BT04/010#0 (attacks a vanguard) on VC: Soul Charge 1, +1000 EOB"},
    },
    "BT12/016": {
        0: {"from": "DZ-BT01/013#0",
            "set": {**LB4, "steps": 1, **at("steps[0].conditions[0]", zone="0x80001", filter=16,
                                            filter_value=DARK_IRREGULARS, count=10),
                    "steps[0].effects[0].target_filter": 16, "steps[0].effects[0].target_filter_value": DARK_IRREGULARS,
                    "steps[0].effects[0].amount": 3000},
            "_note": "DZ-BT01/013#0 (CONT VC your turn, all your units of a filter +N if a count holds): DI in soul >= "
                     "10, all your DI +3000"},
        1: {"from": "BT08/061#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": SC},
            "clear": ["steps[0].selects[0]"],
            "set": {**MAY, "circle": 1, "steps[0].effects[0].amount": 3},
            "_note": "BT08/061#0 (attack hits a vanguard) on VC, [CB1], Soul Charge 3"},
    },
    "BT12/017": {1: perfect_guard(DARK_IRREGULARS)},
    "BT12/036": {0: {
        "from": "BT07/048#0",
        "entries": {"steps[0].conditions[0]": SOUL_COUNT, "steps[0].effects[0]": SC, "steps[0].effects[1]": POWER_EOT},
        "set": {**MAY, "steps[0].conditions[0].filter_value": DARK_IRREGULARS, "steps[0].effects[0].amount": 1,
                "steps[0].effects[1].amount": 5000},
        "_note": "BT07/048#0 (placed on VC or RC, [CB1]) with DI in soul >= 6, Soul Charge 1, +5000 EOT"}},
    "BT12/038": {0: {
        "from": "BT07/006#0",
        "entries": {"steps[0].conditions[0]": SOUL_COUNT},
        "clear": ["steps[0].conditions[1]"],
        "set": {"steps[0].conditions[0].filter_value": DARK_IRREGULARS},
        "_note": "BT07/006#0 ([discard] placed on RC -> draw) with DI in soul >= 6"}},
    "BT12/075": {0: other_g3_placed(DARK_IRREGULARS)},
    **{code: {0: {"from": "D-BT08/067#1",
                  "set": {"steps[0].conditions[0].filter_value": AMON, "steps[0].effects[0].amount": 2},
                  "_note": "D-BT08/067#1 (placed on RC, vanguard name part -> may Soul Charge) with part Amon, SC 2"}}
       for code in ("BT12/076", "BT12/079")},
    "BT12/077": {0: lb_attacker(DARK_IRREGULARS)},
    "BT12/078": {0: paid_attack(DARK_IRREGULARS)},
    "BT12/081": {0: {
        "from": "BT08/048#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].effects[0]": SC},
        "clear": ["steps[0].selects[0]"],
        "set": {"steps[0].conditions[0].filter_value": DARK_IRREGULARS, "steps[0].effects[0].amount": 2},
        "_note": "BT08/048#0 (ACT in soul, [this card to the drop zone]) with a DI vanguard, Soul Charge 2"}},
    "BT12/082": {0: lb_booster(DARK_IRREGULARS)},
    "BT12/083": {1: {
        "from": "BT08/091#0",
        "entries": {"steps[0].conditions[0]": SOUL_COUNT, "steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": DRAW},
        "set": {"triggers[0].event": 21, "triggers[0].filter_value": DARK_IRREGULARS,
                "steps[0].conditions[0].filter_value": DARK_IRREGULARS, "steps[0].effects[0].amount": 1},
        "_note": "directly as an AUTO instead of a CONT grant: event 21 (end of the battle this unit boosted a DI), "
                 "DI in soul >= 6, [soul] draw 1"}},
    "BT12/084": {1: lb_soul_draw(DARK_IRREGULARS)},
    # ---- Gold Paladin ----
    "BT12/002": {
        0: {"from": "BT09/096#0",
            "steps": {"1": "BT09/096#0:2", "2": "BT09/096#0:1", "3": "BT09/096#0:2"},
            "entries": {"steps[0].effects[0]": "BT09/096#0:steps[1].effects[0]",
                        "steps[1].effects[1]": "BT09/096#0:steps[3].effects[0]",
                        "steps[3].effects[1]": "BT09/096#0:steps[3].effects[0]"},
            "clear": ["steps[0].costs[1]"],
            "set": {**LB4, "circle": 1, "steps": 4, "steps[0].costs[0].cost": CB3, "steps[0].costs[0].filters": 1,
                    "steps[0].costs[0].filter": 2, "steps[0].costs[0].filter_value": LIBERATOR},
            "_note": "BT09/096#0 (look at the top card, call a GP to an open RC, the rest to the bottom) twice on VC, "
                     "LB4, [CB3] filtered to Liberator",
            "_close": "APPROX: two looks (a row holds five steps), the second even if the first called nothing"},
        1: {"from": "BT04/010#0",
            "entries": {"steps[0].costs[0]": "BT07/007#0:steps[0].costs[0]"},
            "clear": ["steps[0].conditions[0]"],
            "set": {**MAY, "circle": 1, "steps[0].costs[0].filter": 2, "steps[0].costs[0].filter_value": LIBERATOR,
                    "steps[0].costs[0].cost": "0x1000b", "steps[0].effects[0].amount": 4000},
            "_note": "BT04/010#0 on VC with the cost 'a Liberator RG to the bottom of the deck' (type 0xB, BT07/007#0)"},
    },
    "BT12/012": {0: {
        "from": "BT05/031#0",
        "clear": ["steps[0].conditions[0]"],
        "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 30, "triggers[0].filters": 1,
                "triggers[0].filter": 2, "triggers[0].filter_value": BLASTER_BLADE_L,
                "steps[0].effects[0].target_number": 3, "steps[1].selects[0].filter": 2,
                "steps[1].selects[0].filter_value": LIBERATOR, "steps[1].selects[0].place": 1,
                "steps[1].selects[0].number": "0x10002", "steps[1].effects[0].action": 29},
        "_note": "BT05/031#0 (look at N, search, rest to the bottom) on event 30, boosted name part Blaster Blade "
                 "Liberator, look at 3, a Liberator called to an open RC as {REST} (action 29)"}},
    "BT12/024": {0: {
        "from": "BT07/020#0",
        "entries": {"steps[0].selects[0]": "BT07/007#0:steps[0].selects[0]", "steps[0].effects[0]": "BT07/007#0:steps[0].effects[0]"},
        "clear": ["steps[0].costs[0]"],
        "set": {"steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": LIBERATOR,
                "steps[0].selects[0].zone": "0x10006", "steps[0].selects[0].number": "0x20001",
                "steps[0].effects[0].amount": 2000},
        "_note": "BT07/020#0 (event 210 placed on RC from your deck) with a Liberator vanguard, up to two of your "
                 "other GP (zone 0x10006) +2000 EOT (BT07/007#0)"}},
    "BT12/052": {0: from_deck_ally(LIBERATOR)},
    "BT12/054": {0: from_deck_ally(LIBERATOR)},
    "BT12/056": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[1].selects[0]": "EB01/034#2:steps[0].selects[0]", "steps[1].effects[0]": GRANT},
        "clear": ["steps[1].conditions[0]"],
        "set": {"steps[1].selects[0].filters": 1, "steps[1].selects[0].filter": 2,
                "steps[1].selects[0].filter_value": LIBERATOR, "steps[1].effects[0].amount": 2},
        "_note": "BT02/048#0 (ACT RC [soul]); step 1: your vanguard with Liberator gets hidden row #2 (action 88)"}},
    # ---- Link Joker ----
    "BT12/005": {
        0: {"from": "DZ-BT01/013#0",
            "steps": {str(k): "DZ-BT01/013#0:0" for k in range(1, 5)},
            "set": {**LB4, "steps": 5,
                    **{key: value for k in range(5) for key, value in {
                        f"steps[{k}].conditions[0].zone": "0x10066", f"steps[{k}].conditions[0].filters": 0,
                        f"steps[{k}].conditions[0].filter": 0, f"steps[{k}].conditions[0].filter_value": 0,
                        f"steps[{k}].conditions[0].count": k + 1,
                        f"steps[{k}].effects[0].target": "0x10007",
                        f"steps[{k}].effects[0].target_filter": 16,
                        f"steps[{k}].effects[0].target_filter_value": LINK_JOKER,
                        f"steps[{k}].effects[0].amount": 3000}.items()}},
            "_note": "DZ-BT01/013#0 as five steps: locked cards (zone 0x10066) >= 1 .. 5 -> all your front row (0x10007) "
                     "Link Joker +3000 on your turn",
            "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 0x66 = any player's locked cards (0x1400b7d71); the row passes the exe condition check"},
        1: {"from": "BT02/057#0",
            "entries": {"steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[0]": LOCK},
            "set": {"circle_count": 1, "circle": 1, "steps[0].costs[0].cost": CB2,
                    "steps[0].selects[0].zone": "0x30010"},
            "_note": "BT02/057#0 (ACT) on VC, [CB2], lock an opponent's back row RG (0x30010)"},
    },
    "BT12/006": {
        0: {"from": "BT09/007#0",
            "entries": {"steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[2]": LOCK},
            "set": {"steps[0].costs[0].cost": CB3,
                    **at("steps[0].costs[1]", zone="0x40055", filters=0, filter=0, filter_value=0, cost="0x10003"),
                    "steps[0].selects[0].number": "0x30001", "steps[0].selects[0].chooser": 256},
            "_note": "BT09/007#0 (ACT VC LB4 +10000/+1 crit) with [CB3 & discard a card of this name] and up to three "
                     "of the opponent's RGs locked"},
        1: {"from": "EB03/015#0",
            "entries": {"steps[0].costs[0]": CB_COST},
            "set": {**MAY, "triggers[0].event": 1, "triggers[0].filters": 0, "triggers[0].filter": 0,
                    "triggers[0].filter_value": 0, "steps[0].effects[0].target_number": 5,
                    **at("steps[1].selects[0]", filters=1, filter=1, filter_value=cid(6), filter2=0, filter2_value=0)},
            "_note": "EB03/015#0 (look at N, search a named card, reveal, hand, shuffle) on event 1 (placed on VC), [CB1]"},
    },
    "BT12/014": {1: perfect_guard(LINK_JOKER)},
    "BT12/031": {1: {
        "from": "EB01/016#0",
        "entries": {"steps[0].conditions[0]": SOUL_NAMED, "steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[0]": LOCK},
        "set": {"triggers[0].filter": 1, "triggers[0].filter_value": cid(67),
                "steps[0].conditions[0].filter_value": cid(34), "steps[0].selects[0].number": "0x10001",
                "steps[0].selects[0].chooser": 256},
        "_note": "EB01/016#0 (event 4: this unit rides X) with Gravity Ball Dragon, Micro-hole Dracokid in soul, lock "
                 "up to one opponent's RG"}},
    "BT12/032": {0: {
        "from": "BT07/006#0",
        "entries": {"steps[0].conditions[1]": COUNT_RG},
        "set": {"steps[0].conditions[0].filter_value": LINK_JOKER},
        "_note": "BT07/006#0 ([discard] placed on RC -> draw) with a Link Joker vanguard and opponent's RGs <= 2"}},
    "BT12/033": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[1]": CB_COST, "steps[1].conditions[1]": ANY_LOCKED,
                    "steps[1].selects[0]": LOCK_SELECT, "steps[1].effects[0]": LOCK},
        "set": {"steps[1].conditions[0].filter_value": LINK_JOKER, "steps[1].conditions[1].count_compare": 0},
        "_note": "BT02/048#0 (ACT RC [soul]) + [CB1], Link Joker vanguard and a locked card -> lock an opponent's RG",
        "_close": "APPROX: 'your opponent has a locked card' is any player's locked card (kind 162)"}},
    "BT12/034": {
        0: {"from": "EB03/015#0",
            "set": {"triggers[0].filter_value": cid(67), "steps[1].selects[0].filter_value": cid(6),
                    "steps[1].selects[0].filter2_value": cid(31)},
            "_note": "EB03/015#0 (ridden by X -> look at 7, search Y or Z) with Gravity Ball / Schwarzschild / Gravity "
                     "Collapse"},
        1: {"from": "BT09/023#1",
            "set": {"triggers[0].filter_value": cid(67), "triggers[0].filter2_value": LINK_JOKER},
            "_note": "BT09/023#1 (ridden by a <<clan>> not named X -> may call this card)"},
    },
    "BT12/061": {0: g3_on_vc(LINK_JOKER)},
    "BT12/062": {0: lock_on_hit(1, cost=CB2)},
    "BT12/063": {0: locked_bonus()},
    "BT12/064": {0: lb_attacker(LINK_JOKER)},
    "BT12/065": {0: lock_on_hit(2, vg=LINK_JOKER)},
    "BT12/066": {0: paid_attack(LINK_JOKER)},
    "BT12/067": {1: {
        "from": "EB03/015#0",
        "entries": {"steps[0].conditions[0]": SOUL_NAMED, "steps[1].conditions[0]": SOUL_NAMED},
        "set": {"triggers[0].filters": 2, "triggers[0].filter": "0x10003", "triggers[0].filter_value": cid(31),
                "triggers[0].filter2": 22, "triggers[0].filter2_value": 2,
                "steps[0].conditions[0].filter_value": cid(34), "steps[1].conditions[0].filter_value": cid(34),
                **at("steps[1].selects[0]", filters=1, filter=1, filter_value=cid(31), filter2=0, filter2_value=0),
                "steps[1].effects[0].action": 132},
        "_note": "EB03/015#0 (ridden, look at 7) by a grade 2 not named Gravity Collapse, Micro-hole in soul, ride it "
                 "(action 132), shuffle",
        "_close": "APPROX: the rider's clan is not checked (a trigger holds two filter pairs)"}},
    "BT12/068": {0: locked_bonus()},
    "BT12/070": {0: lb_booster(LINK_JOKER)},
    "BT12/071": {1: lb_soul_draw(LINK_JOKER)},
    # ---- Narukami ----
    "BT12/003": {
        0: {"from": "BT09/007#0",
            "entries": {"steps[0].costs[1]": LOCK_COST, "steps[0].selects[0]": "BT03/002#1:steps[0].selects[0]",
                        "steps[0].effects[1]": "BT03/002#1:steps[0].effects[0]"},
            "set": {"steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 2,
                    "steps[0].costs[1].filter_value": ERADICATOR, "steps[0].costs[1].cost": "0x20022",
                    "steps[0].selects[0].number": "0x20001"},
            "_note": "BT09/007#0 (ACT VC LB4 +10000) with [CB2 & lock two Eradicator RGs] and BT03/002#1's 'your "
                     "opponent chooses (chooser 1) rear-guards and retires them', two"},
        1: {"from": "EB03/029#0",
            "set": {"steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": VOWING_SWORD,
                    "steps[0].effects[0].amount": 2000},
            "_note": "EB03/029#0 (CONT VC, a card in soul -> +N) with name part Vowing Sword Dragon, +2000"},
    },
    "BT12/004": {0: {
        "from": "BT04/010#0",
        "steps": {str(k): "BT09/007#0:0" for k in range(1, 5)},
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": "DZ-BT05/025#1:steps[0].costs[1]",
                    "steps[0].selects[0]": RETIRE_SELECT, "steps[0].effects[0]": RETIRE,
                    **{f"steps[{k}].conditions[0]": SOUL_COUNT for k in range(1, 5)}},
        "clear": ["steps[0].conditions[0]"] + [e for k in range(1, 5)
                                               for e in (f"steps[{k}].costs[1]", f"steps[{k}].costs[0]", f"steps[{k}].effects[1]")],
        "set": {**LB4, **MAY, "circle": 1, "steps": 5, "steps[0].costs[0].cost": CB2,
                "steps[0].costs[1].zone": "0x190001", "steps[0].selects[0].zone": "0x3000f",
                "steps[0].selects[0].number": "0x10001", "steps[0].selects[0].chooser": 256,
                **{key: value for k in range(1, 5) for key, value in {
                    f"steps[{k}].conditions[0].zone": "0x90001", f"steps[{k}].conditions[0].filter_value": NARUKAMI,
                    f"steps[{k}].conditions[0].count": k, f"steps[{k}].effects[0].amount": 2000}.items()}},
        "_note": "BT04/010#0 on VC, LB4, [CB2 & bind the top card] (bind cost type 9 on the deck top), retire up to one "
                 "opponent's front row RG; steps 1-4: Narukami in the bind zone >= 1 .. 4 -> +2000 EOT",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): every cost type takes its candidates from the cost selector (0x1402dcd80); zone high 0x19 = the top N of the deck"}},
    "BT12/026": {0: {
        "from": "BT02/005#0",
        "entries": {"steps[0].conditions[0]": VG_PART},
        "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 437,
                "steps[0].conditions[0].filter_value": ERADICATOR, "steps[0].effects[0].amount": 5000},
        "_note": "BT02/005#0 on RC, event 437 (opponent's RG retired by your card effects), Eradicator vanguard, +5000",
        "_close": "APPROX: 'put into the drop zone due to your effect' = event 437 'retired by your card effects'"}},
    "BT12/029": {1: {
        "from": "BT03/041#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN,
                    "steps[0].effects[0]": "D-LBT01/002#0:steps[0].effects[1]"},
        "set": {"flags": 0, "circle": 2, "triggers[0].filter": 2, "triggers[0].filter_value": DUNGAREE,
                "steps[0].conditions[0].filter_value": NARUKAMI, "steps[0].effects[0].cond_kind": 0},
        "_note": "on this unit instead of a CONT grant: event 64 (another unit placed on RC) with part Dungaree, "
                 "Narukami vanguard, bind the top card face up (action 49)",
        "_close": "APPROX: only for a Dungaree placed on RC, not one placed on VC"}},
    "BT12/058": {0: {
        "from": "BT06/007#0",
        "entries": {"steps[0].costs[0]": CB_COST},
        "set": {**MAY, "triggers[0].join": 1, "triggers[0].event": 2, "triggers[1].event": 0, "triggers[1].join": 0,
                "steps[0].costs[0].zone": "0x210000", "steps[0].costs[0].cost": "0x10006",
                "steps[0].selects[0].number": "0x20001", "steps[0].selects[0].chooser": 256},
        "_note": "BT06/007#0 (cannot intercept until end of turn, action 71) on event 2 only, cost {REST} this unit "
                 "(type 6), up to two"}},
    "BT12/059": {1: {
        "from": "BT02/005#0",
        "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].selects[0]": "EB01/034#2:steps[0].selects[0]",
                    "steps[0].effects[0]": "EB01/034#2:steps[0].effects[0]", "steps[0].effects[1]": "EB01/034#2:steps[0].effects[1]"},
        "set": {**MAY, "circle_count": 1, "circle": 2, "triggers[0].event": 437, "steps[0].selects[0].filters": 1,
                "steps[0].selects[0].filter": 2, "steps[0].selects[0].filter_value": VOWING,
                "steps[0].effects[0].amount": 3000},
        "_note": "BT02/005#0 on RC, event 437, [soul], your vanguard with part Vowing +3000/+1 crit EOT (EB01/034#2)",
        "_close": "APPROX: any of your cards' effects, not only those with \"Eradicator\" in the name"}},
    # ---- Pale Moon ----
    "BT12/008": {0: {
        "from": "BT09/007#0",
        "entries": {"steps[0].costs[1]": LOCK_COST, "steps[0].selects[0]": "BT03/003#0:steps[0].selects[0]",
                    "steps[0].effects[0]": "BT03/003#0:steps[0].effects[0]", "steps[0].effects[1]": POWER_EOT},
        "set": {"steps[0].costs[0].cost": CB1, "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 16,
                "steps[0].costs[1].filter_value": PALE_MOON,
                **at("steps[0].selects[0]", zone="0x80001", filters=1, filter=16, filter_value=PALE_MOON, number="0x10002"),
                "steps[0].effects[1].target": "0x1f0000", "steps[0].effects[1].amount": 5000},
        "_note": "BT09/007#0 (ACT VC LB4) with [CB1 & lock a PM RG]: a PM from soul called (BT03/003#0), +5000 EOT on 0x1f0000 = the card the call just moved (D-BT01/024#0; 0x6b0000 was every unit this ACT called this turn, so each new call powered the earlier ones again: user, 2026-11-03)"}},
    "BT12/018": {
        0: {"from": "EB01/034#2",
            "entries": {"steps[0].effects[1]": GRANT},
            "set": {**LB4, "triggers[0].filter_value": PALE_MOON, "steps[0].effects[0].amount": 10000,
                    "steps[0].effects[1].amount": 3},
            "_note": "Break Ride template, crit entry replaced by the grant (action 88) of hidden row #3"},
        1: {"from": "BT04/010#0",
            "entries": {"steps[0].effects[0]": SC, "steps[0].effects[1]": POWER_EOB},
            "clear": ["steps[0].conditions[0]"],
            "set": {"circle": 1, "steps[0].effects[0].amount": 1, "steps[0].effects[1].amount": 1000},
            "_note": "BT04/010#0 (attacks a vanguard) on VC: Soul Charge 1, +1000 EOB"},
    },
    "BT12/019": {0: {
        "from": "BT05/005#2",
        "entries": {"steps[0].selects[0]": "BT03/003#0:steps[0].selects[0]", "steps[0].effects[0]": "BT03/003#0:steps[0].effects[0]"},
        "set": {**LB4, "triggers[0].event": 11,
                **at("steps[0].selects[0]", zone="0x80001", filters=1, filter=16, filter_value=PALE_MOON, number="0x20002")},
        "_note": "BT05/005#2 ([CB2 & discard a card of this name]) on event 11 (end of the battle it attacked), LB4, up "
                 "to two PM from soul called",
        "_close": "APPROX: any attacked unit, not only a vanguard"}},
    "BT12/020": {1: perfect_guard(PALE_MOON)},
    "BT12/041": {0: silver_thorn_call({"circle_count": 2, "circle": "0x20001", "triggers[0].event": 14})},
    "BT12/089": {0: other_g3_placed(PALE_MOON)},
    "BT12/090": {0: paid_attack(PALE_MOON)},
    "BT12/091": {0: lb_attacker(PALE_MOON)},
    "BT12/092": {0: {
        "from": "BT05/031#0",
        "entries": {"steps[0].conditions[0]": VG_PART},
        "set": {"circle_count": 0, "circle": 0, "triggers[0].join": 2, "triggers[0].event": 1, "triggers[1].join": 2,
                "triggers[1].event": 2, "steps[0].conditions[0].filter_value": SILVER_THORN,
                "steps[0].effects[0].target_number": 2, "steps[1].selects[0].filter": 2,
                "steps[1].selects[0].filter_value": SILVER_THORN, "steps[1].effects[0].action": 22},
        "_note": "BT05/031#0 (look at N, search, the rest to the bottom) on events 1 + 2, Silver Thorn vanguard, look "
                 "at 2, a Silver Thorn into the soul (action 22, BT09/102#1)"}},
    "BT12/093": {0: silver_thorn_call({"circle_count": 1, "circle": 2, "triggers[0].event": 30, "triggers[0].filters": 1,
                                       "triggers[0].filter": 16, "triggers[0].filter_value": PALE_MOON})},
    "BT12/095": {0: {
        "from": "BT07/039#1",
        "entries": {"steps[0].effects[0]": SC},
        "clear": ["steps[0].costs[0]"],
        "set": {**MAY, "steps[0].conditions[0].filter_value": PALE_MOON, "steps[0].effects[0].amount": 2},
        "_note": "BT07/039#1 (event 140 placed on RC from your soul, clan vanguard), may Soul Charge 2"}},
    "BT12/096": {0: lb_booster(PALE_MOON)},
    "BT12/097": {1: {
        "from": "BT05/031#0",
        "clear": ["steps[0].conditions[0]"],
        "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 30, "triggers[0].filters": 1, "triggers[0].filter": 2,
                "triggers[0].filter_value": SILVER_THORN, "steps[0].effects[0].target_number": 2,
                "steps[1].selects[0].filter": 2, "steps[1].selects[0].filter_value": SILVER_THORN,
                "steps[1].effects[0].action": 22},
        "_note": "as BT12/092 on event 30 (boosted a unit with part Silver Thorn)",
        "_close": "APPROX: the boosted unit need not be the vanguard"}},
    "BT12/098": {1: lb_soul_draw(PALE_MOON)},
    # ---- Shadow Paladin ----
    "BT12/001": {
        0: {"from": "PR/0092#5",
            "steps": {"1": "EB01/034#2:0"},
            "entries": {"steps[0].costs[0]": "BT09/007#0:steps[0].costs[1]"},
            "clear": ["steps[0].effects[1]", "steps[1].effects[1]"],
            "set": {**LB4, **MAY, "steps[0].costs[0].filter": 2, "steps[0].costs[0].filter_value": REVENGER,
                    "steps[0].costs[0].cost": "0x30007",
                    **at("steps[0].selects[0]", zone="0x40055", filters=0, filter=0, filter_value=0, number="0x1000c"),
                    "steps[0].effects[0].action": 132, "steps[1].effects[0].amount": 10000},
            "_note": "PR/0092#5 (event 11, end of the battle it attacked, ride) with [retire three Revenger RGs], up to "
                     "one card of this name from hand ridden (action 132 needs number mode 0xC, as BT09/081#1: mode 2 CALLS the card "
                     "to a rear-guard circle, 2026-10-30 report); your vanguard +10000"},
        1: {"from": "EB02/008#0", "set": {"circle_count": 1, "circle": 1},
            "_note": "EB02/008#0 ([CB1] attacks, +3000) on VC only"},
    },
    "BT12/009": {0: {
        "from": "BT09/009#0",
        "entries": {"steps[0].costs[1]": "BT09/007#0:steps[0].costs[1]", "steps[0].selects[0]": RETIRE_SELECT,
                    "steps[0].effects[0]": RETIRE},
        "set": {**MAY, "steps[0].costs[0].cost": CB2, "steps[0].costs[1].filter_value": SHADOW_PALADIN,
                "steps[0].selects[0].zone": "0x3000e"},
        "_note": "BT09/009#0 (event 345 guard step, LB4) with [CB2 & retire two SP RGs], retire an opponent's RG",
        "_close": "APPROX: the attacker and its booster can also be chosen"}},
    "BT12/010": {0: {
        "from": "BT04/002#0",
        "set": {"steps[0].selects[0].filter": 2, "steps[0].selects[0].filter_value": REVENGER},
        "_note": "BT04/002#0 ([CB2] placed, SP vanguard, search a G1- to this column) with name part Revenger"}},
    "BT12/011": {1: perfect_guard(SHADOW_PALADIN)},
    "BT12/021": {0: {
        "from": "DZ-BT02/052#0",
        "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": "BT01/028#0:steps[1].selects[0]",
                    "steps[0].effects[0]": "BT01/028#0:steps[1].effects[0]"},
        "set": {"circle": 2, "triggers[0].filter": 2, "triggers[0].filter_value": BLASTER_DARK_R,
                "steps[0].conditions[0].filter_value": REVENGER},
        "_note": "DZ-BT02/052#0 (event 295: your X placed in this unit's column) with part Blaster Dark Revenger, "
                 "Revenger vanguard, choose a damage zone card and turn it face up (BT01/028#0)",
        "_close": "APPROX: only for a card placed on RC, not on VC"}},
    "BT12/022": {0: {
        "from": "BT04/002#0",
        "set": {"steps[0].costs[0].cost": CB1, "steps[0].selects[0].filter": 2,
                "steps[0].selects[0].filter_value": REVENGER, "steps[0].selects[0].grade": 0,
                "steps[0].selects[0].place": 1, "steps[0].effects[0].action": 29},
        "_note": "BT04/002#0 with [CB1], a G0- with part Revenger, called to an open RC as {REST} (action 29)"}},
    "BT12/023": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[1]": CB_COST, "steps[1].selects[0]": "BT08/074#0:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT08/074#0:steps[0].effects[0]",
                    "steps[1].effects[1]": "BT08/074#0:steps[0].effects[1]"},
        "set": {"steps[1].conditions[0].filter_value": SHADOW_PALADIN, "steps[1].conditions[0].zone": "0x20009",
                "steps[1].conditions[0].grade": 3, "steps[1].conditions[0].grade_compare": 1,
                "steps[1].selects[0].filter": 2, "steps[1].selects[0].filter_value": BLASTER_DARK_R},
        "_note": "BT02/048#0 (ACT RC [soul]) + [CB1], a grade 3+ SP vanguard, search part Blaster Dark Revenger, call, "
                 "shuffle (BT08/074#0)"}},
    "BT12/043": {0: g3_on_vc(SHADOW_PALADIN)},
    "BT12/044": {0: lb_attacker(SHADOW_PALADIN)},
    "BT12/045": {0: paid_attack(SHADOW_PALADIN)},
    "BT12/047": {0: lb_booster(SHADOW_PALADIN)},
    "BT12/048": {1: lb_soul_draw(SHADOW_PALADIN)},
}

# hidden rows (kind 0, no printed text), appended after the printed abilities; the index is what action 65 / 88 uses
HIDDEN = {
    # Dantarian's grant: {CONT}{{RC}} +1000 for each Dark Irregulars in your soul (BT03/002#0, action 288)
    "BT12/015": [{"from": "BT03/002#0", "set": {"kind": 0, "circle": 2},
                  "_note": "hidden row #3 granted to the rear-guards: per soul power on RC, your turn"}],
    # Cheer Up Trumpeter's grant: your Gold Paladin placed on RC -> +3000 EOT
    "BT12/056": [{"from": "BT03/041#0",
                  "entries": {"steps[0].effects[0]": POWER_EOT},
                  "set": {"kind": 0, "flags": 0, "triggers[0].filter_value": GOLD_PALADIN, "steps[0].effects[0].amount": 3000},
                  "_note": "hidden row #2 granted to the vanguard (event 64, clan 6, +3000 EOT)",
                  "_close": "APPROX: any Gold Paladin placed on RC, not only from the deck"}],
    # Eva's grant: [two PM RGs into soul] attacks -> up to two PM from soul to separate RCs
    "BT12/018": [{"from": "BT03/003#0",
                  "clear": ["steps[0].conditions[0]", "steps[0].costs[1]"],
                  "set": {"kind": 0, "circle": 1, "triggers[0].event": 3,
                          **at("steps[0].costs[0]", zone="0x30001", filters=1, filter=16, filter_value=PALE_MOON, cost="0x20004"),
                          **at("steps[0].selects[0]", zone="0x80001", filters=1, filter=16, filter_value=PALE_MOON, number="0x20002")},
                  "_note": "hidden row #3 granted by #0 (BT03/003#0 call from soul; cost type 4 on two PM RGs)"}],
    "BT12/041": [RETURN_TO_SOUL],
    "BT12/093": [RETURN_TO_SOUL],
}

# Я units under Star-vader, "Omega" Glendios (BT15/000 #3) or Star-vader, "Яeverse" Cradle (BT15/006 #1) on VC: "your
# rear-guards with Я are also a <<Link Joker>>". Their own rows used action 382 on 0x30001 + filter, and the game put that
# status on ONE unit only (engine log 2026-11-06: Leo-pald had it, Cocytus and Venus Trap did not, so Lord kept them from
# attacking). Here every Я unit carries retail BT09/019#2's own-card form (382 on this card), on RC, while your vanguard is
# named Omega Glendios (id 17600) or Яeverse Cradle (id 17606; filter 1 = same name, so the SPs count). Hidden: no text.
REVERSE_VG = (17600, 17606)


def also_link_joker(vanguard_id):
    return {"from": "BT09/019#2",
            "entries": {"steps[0].conditions[0]": "BT05/014#0:steps[0].conditions[0]"},
            "set": {"circle_count": 1, "circle": 2, "steps[0].effects[0].amount": 15,
                    **at("steps[0].conditions[0]", filter=1, filter_value=vanguard_id)},
            "_note": f"hidden: on RC, this unit is also a <<Link Joker>> (BT09/019#2, action 382 on this card) while your "
                     f"vanguard is named as card {vanguard_id} (Omega Glendios / Яeverse Cradle grant it to Я rear-guards)"}


for _code in ['BT12/007', 'BT12/003', 'BT12/008']:
    HIDDEN.setdefault(_code, []).extend(also_link_joker(v) for v in REVERSE_VG)

# Edict Star-vader, Halcion (FC02/018): the same units get Boost / Intercept / a 5000 Shield auto and are also Link Joker
# while Halcion is your vanguard (tools/mod_pipeline/halcion_rows.py; the three hidden rows come after the Omega / Cradle ones)
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from halcion_rows import HALCION_ROWS  # noqa: E402
for _code in ['BT12/007', 'BT12/003', 'BT12/008']:
    HIDDEN.setdefault(_code, []).extend(HALCION_ROWS)


STATS = {}
