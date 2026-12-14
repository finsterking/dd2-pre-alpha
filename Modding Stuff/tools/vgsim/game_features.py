"""Which vgsim rules the INSTALLED game has (2026-11-14, user: test everything without ever booting the game, so vgsim
must play what the game plays).

vgsim has private rules the engine DLL may not have yet.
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
# 2026-12-02 cut-over: no ModLoader game any more: the engine is the play install's (I:\Dear Days 2 Author\dinput8.dll)
DLLS = (Path(os.environ.get("VGSIM_AUTHOR_GAME", r"I:\Dear Days 2 Author")) / "dinput8.dll",)

# feature -> (engine version that has it or None, what it is)
FEATURES = {
    "p4_front_orig": (None, "action 1966 (pr04.c, ours 2026-11-24): the targets get the sum of the ORIGINAL power of your front-row "
                            "units of clan replace_value (VZ/001 Blaster Blade Burst)"),
    "p4_shuffle_hist": (None, "history 370 (pr04.c, ours 2026-11-24): your deck was shuffled by your card's effect this turn "
                              "(condition 1000 subject 370; PR/0236 Mirkka)"),
    "qq_nohit_667": ("10.6.178", "collab_qq.c event 667: the attack of your unit did not hit"),
    "ability_pool_skip_empty": ("10.6.177", "a mod card's empty placeholder row makes no ability (512-slot fight pool, abilitypool.c)"),
    "kw45_strike_shot": ("10.6.198", "header keyword 45 [Strike Shot] active (his monstrike_e3.c ms3_kw_active; the exe's gate "
                                      "0x140319200 answers 'never' above 34)"),
    "kw47_rebirth": ("10.6.231", "header keyword 47 [Rebirth] active (his vgr_flip.c, fan set VGR-BT01 / D-VGR01; author first: our "
                                  "Harmony marker moved 47 -> 147, 2026-11-27)"),
    "kw46_fantome": ("10.6.213", "header keyword 46 [Fantome Skill] active as keyword 0 (his dzbt13_e1.c kw_as0, DZ-BT13; "
                                  "author first: our Super Harmony mark moved 46 -> 146, 2026-11-27)"),
    "kw_gate_open": (None, "header keywords 50-99 / 146-255 (the Super keyword marks: Rescue, Blaze, Unite, Wave ...) tested as "
                           "keyword 0 by our hunk in ms3_kw_active (bug-desk 2026-11-26); without it those rows are never active. "
                           "Follows the MODELLED engine (kw_gate_open()), not a version"),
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
    for dll in [d for d in (modelled_dll(),) if d] + list(DLLS):   # 2026-12-01: the author install's DLL in author mode
        if not dll.is_file():
            continue
        if dll.exists():
            m = re.search(rb"VGDD2 engine v(\d+\.\d+\.\d+)", dll.read_bytes())
            if m:
                return m.group(1).decode()
    return None


KW_GATE_MARK = b": keyword 56 (Rescue) is tested as keyword 0"   # make_addon_engine.kw_gate's self-test line, in the DLL
# engine pieces known by a self-test line the DLL carries (2026-12-01 reset: model what the installed DLL HAS, not a version)
P2_OWNER_KEY_MARK = b"P2: option 1's owner key"                  # gc1.c g-gaps-9 Chronojet fix (not in vt99 / 1.8.38-T)
NUM971_MARK = b"number 971 (opponent's rear-guards)"           # gc1.c card-fixer 2026-12-01 (bug 10): number 971
# gc1.c card-fixer 2026-12-05: action 918 took the player from the executor (+4 = a pointer's high half, I: log "player 32758")
# -> every AUTO / ACT 918 did nothing in game up to vt107 (Great Flash Iseult, Abd Salam); the fixed DLL holds this line
AZ918_CTX_MARK = b"918: player from a, context = c"
# gc1.c card-fixer 2026-12-05: the P2 offer skipped every Heartblaze-layout Stride row (all G units on I:) up to vt107
P2_HB_MARK = b"P2: a plain Heartblaze row + a live 623"
# gunits.c 2026-12-04 (bench_heart, 1.8.44-T): the player picks the Legion heart from the game's card list (not in 1.8.43 / vt107)
HEART_PICK_MARK = b"heart pick: the human player's hidden heart-pick row (1948)"
SUCCESS_TRIGGER_MARK = b"no raise seen (power %d -> %d, act raise %d)"   # vt109 Success hook: trigger power counts
# card-fixer's fixed hook (vt111+, 1.8.45-T): its self-test text; with it the hook reads before / after correctly again
SUCCESS_FIXED_MARK = b"946: 20000 read with a +5000 act = 15000 -> 20000, not 20000 -> 25000"
GC1_GGUARD_MARK = b"G guardian package: event 1963 / filter 919"   # gc1.c self test (installed by 1.8.43-T, 085416 #144)
# delete.c card-fixer 2026-12-05 (Super fix list): Stride over a deleted vanguard -> the heart loses the delete (not in vt109)
DELETE_HEART_MARK = b"delete: a deleted vanguard that becomes a heart loses the delete"
# gc1.c g-text-only 2026-12-07 (not in vt123 / 1.8.49-T): their self-test lines
NO_MOVE_MARK = b"1974: the kind-5 card is cut out of a put-into-soul act"      # 1974 / status 625 cannot be locked / put into soul
RITUAL_X_MARK = b"972: CB 4 - 1 grade 1 card in the drop = 3"                  # number 972 (Luard Ritual X)
TRIG_ALL_MARK = b"1975: a status that is not a trigger's (cause 1) is not copied"   # 1975 trigger power / critical to all units
P2_TABLE_MARK = b"P2 table row: card 26414 row #2 found by id + index"   # gc1.c 2026-12-07: P2 offer from the ability table
#   (user game 1.8.50-T / vt125: Chronojet Dragon Z's 623 was seen but no Stride asked for the cost; engines without this line)
GYZE_MARK = b"Gyze: ready -> Ultimate Stride offered"                          # gunits.c Gyze gate 1096 + Neon Gyze Strides
KALEB_CLAN_MARK = b"kaleb: a TD01 card is also Tetsugai (28)"   # kaleb_clan.c (Kaleb's Customs DLC 2026-12-10): card_clan_list hook
KALEB_931_MARK = b"kaleb: filter 931 NOT printed clan V"   # kaleb_clan.c filter 931 (Kaleb's "different clan than this unit")
KALEB_FORERUNNER_MARK = b"kaleb: Forerunner - a Tetsugai rides a Tetsugai of another printed clan: event 330"   # kaleb_clan.c 0x14033B0C0 (2026-12-10 user bug)
KALEB_SOUL_MARK = b"kaleb: action 2793 clears the soul log"   # kaleb_clan.c number 2794 + soul log (condition / action 2793) 2026-12-10
KALEB_LOWEST_MARK = b"kaleb: filter 932 - the lowest power among its owner's rear-guards (ties pass)"   # kaleb_clan.c 2026-12-10
KALEB_POINTS_MARK = b"kaleb: point counters (hit +1, max 5, cleared at the end of your turn)"   # kaleb_points.c
# 2026-12-12 Kaleb report: the exe fires event 24 (attack hits) through fire_event_list; engines before this mark counted it in
# fire_hook only, so a hit never added a Point Counter in the game
KALEB_HIT_MARK = b"kaleb: event 24 (attack hits) counted from fire_list_hook (the live attacker's owner)"
KALEB_KEEPERS_MARK = b"kaleb: two point keepers hold up to 10 Point Counters"   # 2026-12-12: cap = 5 x keepers in the order zone
KALEB_XACCESS_MARK = b"kaleb: X-Access skips the Stride act (event 2798 to the card)"   # kaleb_xaccess.c
KALEB_XACCESS_GB_MARK = b"kaleb: X-Access units on RC count for Generation Break"   # kaleb_xaccess.c via gc1_gb_hook
KALEB_CLANS_MARK = b"kaleb: condition 2794 - units with different clans (a retail Gold Paladin differs from a Tetsugai one)"   # kaleb_clan.c 2026-12-11 (TD01/020)
KALEB_GORDER_MARK = b"kaleb: action 2795 - one G Order a turn"   # kaleb_clan.c G Orders: condition / action 2795 (2026-12-11)
KALEB_GORDER_DROP_MARK = b"kaleb: action 2796 unhomes only the face-up G Order (then the game's action 20 keeps it in the drop)"   # 2026-12-12
KALEB_GORDER_GB_MARK =b"kaleb: a face-up G Order does not count for Generation Break (gc1_gb_hook extra -= 1)"   # kaleb_clan.c via gc1_gb_hook
T1B_MARK = b"1976: Neon Gyze in the G zone -> the trigger [Power] is replaced"  # gc1.c Neon Gyze trigger replacement + Gyze stays
# gc1.c 2026-12-07 (user game vt125: Neon Gyze dropped the trigger [Power] but bound nothing): 1976 keyed on the trigger zone card
T1B_KEY_MARK = b"1976: a trigger status without a granting card is keyed on the trigger zone card"
# gc1.c 2026-12-07 (user: G-BT13/003 The Purge had drive 0 at GB3, vt125): action 918 in a CONT also for stat 23 (drive)
PZ_DRIVE_MARK = b"918 CONT: drive (stat 23) = 3 cards x 1, G-BT13/003 The Purge"
# gc1.c 2026-12-07 G-BT14/005 Chronovisor Heritage: action 1977 (additional turn, ride phase skipped) + condition 1097
HERITAGE_MARK = b"1977: the queued turn skips its ride phase (+0x29 = 1), condition 1097 on that turn only"
# gc1.c 2026-12-07 (High Flame follow-up): status 168 asked with the striding G unit at the exe's four Stride sites, so a filtered
# free Stride (312 + replace pair) matches the named G unit (engines without it: a filtered 168 never matches)
FS_CARD_MARK = b"168: a filtered free Stride is asked with the striding G unit (G-BT13/073 High Flame, Overlord)"
# vgdd2_engine.c circle_hook 2026-12-07: header circle 24 = face down in the G zone (G-EB03/019 Gaoield's CONT; was circle 6 = hand)
GZ_DOWN_MARK = b"circle 24: a face-down G zone card's CONT works (G-EB03/019 Gaoield)"
# bt17.c 2026-12-07 (parked rows round): G-CB05/S52B / S52W Loretta in the LB4-with-3-or-less list (checked in gc1.c's self test)
LORETTA_S52_MARK = b"LB4 enabler: G-CB05/S52B / S52W Loretta (bt17.c, = G-CB01/031B)"
# gc1.c 2026-12-07 (Zeroth Dragons' "remove your G zone"): FightActRemoval puts G units out of the game (card_valid_in_zone
# detour); engines without it put a removed G unit back into the G zone face up (its home, AppendCard 0x14032c120)
ZEROTH_OUT_MARK = b"164: a G unit removed from the game goes out (ePosition 15), not back to the G zone face up"
GYZE_LIST_MARK = b"Gyze: Neon Gyze is added to the Stride select list once (the game's can-activate still checks it)"   # gunits.c 2026-12-08
GYZE_COND_MARK = b"1096: the Gyze gate answers the Stride row's condition (the Stride list's can-activate asks it)"   # gc1.c 2026-12-08
RACE_NOT_MARK = b"930: NOT race V - a Zeroth Dragon fails, any other card passes (701 call ban refuses it)"   # gc1.c 2026-12-08 (Gyze call ban)
GZONE_BIND_MARK = b"49: a G unit bound goes to the bind zone (ePosition 14), not back to the G zone face up"   # gc1.c 2026-12-08 (Neon Gyze #4)
VALEOS_LOCK_MARK = b"1992 Valeos: a live 636 -> power / boost / attach sums 0, guard kept (G-BT13/013)"


def engine_piece(mark: bytes) -> bool:
    """a G engine piece with self-test line `mark`: in a modelled DLL (author install / VGSIM_ENGINE_DLL) only when the DLL holds
    the line; without one, the G test engine source (VGSIM_G_TEST=1) has every piece"""
    if os.environ.get("VGSIM_ENGINE_DLL") or os.environ.get("VGSIM_POOL", "").strip().lower() == "author":
        return _dll_has(str(modelled_dll()), mark)
    from . import interp                                 # (tests patch interp.g_test)
    return interp.g_test()


@lru_cache(maxsize=None)
def dll_version(path: str) -> int:
    """the highest "10.6.N" in a DLL (N), per path: unlike interp.engine_at_least it follows VGSIM_ENGINE_DLL switches
    within one process (the oracle replays each recording on the engine of its day)"""
    import re
    p = Path(path)
    try:
        return max(int(x) for x in re.findall(rb"10\.6\.(\d+)", p.read_bytes())) if p.is_file() else 0
    except ValueError:
        return 0


def modelled_version() -> int:
    d = modelled_dll()
    return dll_version(str(d)) if d else 0


@lru_cache(maxsize=None)
def _dll_has(path: str, mark: bytes) -> bool:
    p = Path(path)
    return p.is_file() and mark in p.read_bytes()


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
    """keywords 50-99 / 146-255 active (bug-desk 2026-11-26): the G test engine (VGSIM_G_TEST=1: g-engine's gc1_kw_active)
    or a modelled DLL built with make_addon_engine.kw_gate; closed otherwise, as the game (0x140319200: > 34 never active)"""
    if os.environ.get("VGSIM_G_TEST", "") not in ("", "0"):
        on, why = True, "G test engine (gc1_kw_active)"
    else:
        dll = modelled_dll()
        on = bool(dll and dll.is_file() and KW_GATE_MARK in dll.read_bytes())
        why = f"{dll}" if dll else "no engine DLL"
    import sys
    print(f"vgsim keyword gate: {'OPEN' if on else 'CLOSED'} for keywords 50-99 / 146-255 ({why})", file=sys.stderr)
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
