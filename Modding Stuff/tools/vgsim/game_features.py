"""Which vgsim rules the INSTALLED game has (2026-11-14, user: test everything without ever booting the game, so vgsim
must play what the game plays).

vgsim has private rules the engine DLL may not have yet (the Buddyfight model: Gauge Zone crest, Call Cost, Buddy Soul ...).
By default ("installed game" mode) such a rule runs only when the installed engine has it: FEATURES gives the engine
version that brought it (None = no engine has it yet). VGSIM_PRIVATE=1 turns every private rule on (design work: what the
set will do once the engine has them). gaps() lists the rules that are off, so a report can say "vgsim only".
The installed engine version is read from the DLL the loader uses (its "VGDD2 engine v<version> loaded" string).
"""
from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

GAME = Path(__file__).resolve().parents[3]
DLLS = (GAME / "mods" / "fighters" / "native" / "dinput8_test.dll", GAME / "mods" / "shared" / "native" / "dinput8_test.dll")

# feature -> (engine version that has it or None, what it is)
FEATURES = {
    "p4_front_orig": (None, "action 966 (pr04.c, ours 2026-11-24): the targets get the sum of the ORIGINAL power of your front-row "
                            "units of clan replace_value (VZ/001 Blaster Blade Burst)"),
    "p4_shuffle_hist": (None, "history 370 (pr04.c, ours 2026-11-24): your deck was shuffled by your card's effect this turn "
                              "(condition 1000 subject 370; PR/0236 Mirkka)"),
    "bf_gauge_zone": (None, "Buddyfight Gauge Zone crest (ride-deck crest, gauge fill, hand -> gauge each turn)"),
    "bf_no_energy_generator": ("10.6.169", "no Energy Generator for a deck whose nation token row has a ride-deck crest "
                                           "(row 19: Gauge Zone; buddyfight.c)"),
    "bf_gauge_keep": ("10.6.169", "Buddyfight gauge keep: a Gauge Zone player's ownerless kind 2 gauges survive the exe's check-timing "
                            "rule (sub_1400d5df0 drops them)"),
    "bf_gauge_keep_all": ("10.6.178", "every kind 2 gauge of a Buddyfighter (Gauge Zone in the crest zone) stays at the check-timing "
                                      "rule's drop decision 0x1400d5f3a (gauges of orders / discarded / soul cards were dropped)"),
    "bf_id_sets": ("10.6.178", "filter 921: the card is (not) in an id set made by import_super (Super extended filters: <Dragon> race, "
                                "Thunder Mine, Call Cost, <Buddyfighter>, Worlds)"),
    "bf_ride_deck_five": ("10.6.186", "deck rules: a ride deck of exactly five cards with a <Flag> (id set 37) is legal (Flag, G1-G3, Buddy Monster)"),
    "bf_flag_gauge_badge": ("10.6.185", "display only: a Buddyfighter's <Flag> (id set 37) badge counts its Gauge Zone crest's gauges (no 10 cap)"),
    "bf_crest_gauge_view": ("10.6.184", "display only: a Buddyfighter's Gauge Zone crest shows its kind-2 gauge count in the energy circles (no rule change)"),
    "bf_gauge_crest": ("10.6.181", "action 943: like the game's 314 (kind-2 gauge) but linked to your Gauge Zone crest, else this card"),
    "bf_same_grade": ("10.6.181", "actions 941 (note the target's grade) / 942 (retire the targets of that grade) (DZ-TB01/040)"),
    "bf_bsoul_zero": ("10.6.181", "event 940: a set-36 order-zone card whose Buddy Soul went from some to zero (scanned after each event; DZ-TB03/108)"),
    "bf_name_power": ("10.6.181", "action 939: the target gets amount x the different cards of id set replace_value on your RCs and in your drop (DZ-TB03/077)"),
    "bf_dmg_cut": ("10.6.181", "action 938: until the end of your opponent's next turn, ability damage (action 26) to your vanguard is one less (DZ-TB03/100)"),
    "bf_bsoul3_stay": ("10.6.181", "id set 34: on the back center RC with 3+ Buddy Soul cards the unit stays, three of them are unlinked (DZ-TB03/010 #4)"),
    "bf_drop_bind": ("10.6.181", "id sets 32 / 33: a set-33 unit that would leave an RC stays while a set-32 card is in its owner's drop; event 936 binds that card (DZ-TB03/043)"),
    "bf_bsoul_drop": ("10.6.181", "action 935: N (0 = all) of the target card's Buddy Soul into the drop (the Super's 671; DZ-TB03/057, 042)"),
    "bf_discard_stay": ("10.6.180", "id set 31: in the opponent's turn a unit that would leave an RC stays, event 934 makes its owner discard a card (013 / 030)"),
    "bf_order_cut": ("10.6.180", "action 933: the next order you play this turn costs N gauge(s) less (DZ-TB01/099, the Super's 481)"),
    "bf_bsoul_other": ("10.6.178", "actions 924 / 925: cards into ANOTHER card's Buddy Soul (the Super's 474 / 473)"),
    "bf_tm_events": ("10.6.178", "events 929 opponent's VG attacks / 931 Thunder Mine reduced (action 928) / 932 opponent's normal "
                                  "order, filter 924 Link Attack state; collab_qq.c 667 (attack did not hit) mirrored"),
    "bf_call_cost": (None, "Buddyfight Call Cost paid on a normal call"),
    "bf_buddy_soul": (None, "Buddy Soul under a unit + [Soulguard]"),
    "bf_buddyfighter": ("10.6.171", "Buddy Monster filter 920 (rows: Gauge Zone step 2 puts it into the order "
                                    "zone, its hidden ACT there = Buddy Call)"),
    "bf_soulguard": ("10.6.172", "[Soulguard]: a retire (not for a cost) is refused, one Buddy Soul (kind-6 gauge) card goes"),
    "ability_pool_skip_empty": ("10.6.177", "a mod card's empty placeholder row makes no ability (512-slot fight pool, abilitypool.c)"),
    "bf_soulguard_leave": ("10.6.174", "[Soulguard] against the opponent's bind / deck / hand / drop / damage moves"),
    "bf_buddy_call": (None, "Buddy Call (1/Fight) from the order zone, buddies in the ride deck"),
    "bf_items": ("10.6.0", "one Item at a time: exe fact (every Buddyfight Item's Arms row has keyword 4, equipment_deity_arms_rule drops the earlier)"),
    "bf_arms_events": ("10.6.170", "events 'the unit armed with this card attacks' / 'end of that battle'"),
    "bf_link_attack": ("10.6.170", "Link Attack (action 922 = power + the cards paid for this cost, event 923)"),
    "kw45_strike_shot": ("10.6.198", "header keyword 45 [Strike Shot] active (his monstrike_e3.c ms3_kw_active; the exe's gate "
                                      "0x140319200 answers 'never' above 34)"),
    "kw_gate_open": (None, "header keywords 46-99 / 200-255 (the Super keyword marks: Rescue, Blaze, Unite, Wave ...) tested as "
                           "keyword 0 by our hunk in ms3_kw_active (bug-desk 2026-11-26); without it those rows are never active. "
                           "Follows the MODELLED engine (kw_gate_open()), not a version"),
    "bf_gc_orders": (None, "orders called to GC as guardians by the PRIVATE text rule (mod 1.0.2+ does it with rows: Game.gc_order)"),
}


def private_mode() -> bool:
    return os.environ.get("VGSIM_PRIVATE", "") not in ("", "0")


def _ver(s: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


@lru_cache(maxsize=1)
def installed_engine() -> str | None:
    """the version string of the installed engine DLL, or None when no DLL is there; VGSIM_ENGINE=169 plays a built
    engine before it is installed (what the game will do after the install)"""
    if os.environ.get("VGSIM_ENGINE"):                   # the same switch as interp.engine_at_least: 10.6.N, N given
        return f"10.6.{int(os.environ['VGSIM_ENGINE'])}"
    for dll in DLLS:
        if dll.exists():
            m = re.search(rb"VGDD2 engine v(\d+\.\d+\.\d+)", dll.read_bytes())
            if m:
                return m.group(1).decode()
    return None


KW_GATE_MARK = b": keyword 56 (Rescue) is tested as keyword 0"   # make_addon_engine.kw_gate's self-test line, in the DLL


def modelled_dll() -> Path | None:
    """the engine DLL vgsim plays: VGSIM_ENGINE_DLL (a built pack engine, before its install), the author install's in
    VGSIM_POOL=author mode, else the loader's"""
    if os.environ.get("VGSIM_ENGINE_DLL"):
        return Path(os.environ["VGSIM_ENGINE_DLL"])
    if os.environ.get("VGSIM_POOL", "").strip().lower() == "author":
        return Path(os.environ.get("VGSIM_AUTHOR_GAME", r"I:\Dear Days 2 Author")) / "dinput8.dll"
    return next((d for d in DLLS if d.exists()), None)


@lru_cache(maxsize=1)
def kw_gate_open() -> bool:
    """keywords 46-99 / 200-255 active (bug-desk 2026-11-26): the G test engine (VGSIM_G_TEST=1: g-engine's gc1_kw_active)
    or a modelled DLL built with make_addon_engine.kw_gate; closed otherwise, as the game (0x140319200: > 34 never active)"""
    if os.environ.get("VGSIM_G_TEST", "") not in ("", "0"):
        on, why = True, "G test engine (gc1_kw_active)"
    else:
        dll = modelled_dll()
        on = bool(dll and dll.is_file() and KW_GATE_MARK in dll.read_bytes())
        why = f"{dll}" if dll else "no engine DLL"
    import sys
    print(f"vgsim keyword gate: {'OPEN' if on else 'CLOSED'} for keywords 46-99 / 200-255 ({why})", file=sys.stderr)
    return on


def has(feature: str) -> bool:
    if feature == "kw_gate_open":                        # the modelled engine decides, not a version or VGSIM_PRIVATE
        return kw_gate_open()
    if private_mode():
        return True
    since = FEATURES[feature][0]
    inst = installed_engine()
    return since is not None and inst is not None and _ver(inst) >= _ver(since)


def gaps() -> list[str]:
    """the private rules the installed game does not have (empty in VGSIM_PRIVATE mode)"""
    return [f"{k}: {what}" for k, (_since, what) in FEATURES.items() if not has(k)]


if __name__ == "__main__":
    print(f"installed engine {installed_engine()}, mode {'PRIVATE (all rules on)' if private_mode() else 'installed game'}")
    for g in gaps():
        print("  vgsim only, NOT in the game:", g)
