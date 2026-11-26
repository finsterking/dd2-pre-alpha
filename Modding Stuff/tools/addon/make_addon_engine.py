"""Engine for the tester add-on: the original author's engine (their package's source/engine) plus what our sets, fighters and
CPU versions need, on THEIR numbering. Our own engine (mods/shared/native/donor_bt10_111) is not usable on their install: its
shop tiles, fan-navigator pictures and lobby tag follow this project's ModLoader numbering.

Added to their source (each hunk asserted, so a changed author source stops the build):
  - unlocktarget.c (our v10.6.52-54, 68: condition 1062, a re-locked unit gets no activation; v10.6.94: action 174 remembers
    every unlocked unit, the player chooses): "that unit" for abilities on event 242 (BT13/007 Chaos Breaker, BT13/081 Palladium)
  - event 242 with marker 0x101 only in the opponent's end phase (our v10.6.61)
  - eb09.c (our v10.6.64-65): action 226 trigger nullify (Nouvelle Vague), conditions 1060 (critical) / 1061 (vanguard REST)
  - legion.c (our v10.6.73-74): vintage Legion for TD14 on their D-Legion code: event 483 "this unit performed Legion" (fired from
    dl_mate_placed, dispatched BEFORE their E1 range 480-489) and condition 1093 "your vanguard is in Legion" (1013 until 2026-11-23)
  - BT15 (our v10.6.78-88, numbers since our 10.6.89): nounlock.c action 900 (Omega Glendios #1), winaction.c 901 (Glendios #0
    win), facedown.c 902 (Cold Death Dragon, through our markers.c rcplaced_hook), redirect.c 903 (Rubidium)
  - oppbind.c (our v10.6.91: event 900 "during your turn, your opponent's card is bound", through their DZ-BT11 E1 bind
    listener; BT13/050 Kokujyo) and oncebattle.c (our v10.6.91: condition 1063 / action 904 once per battle; BT14/004 + S04
    Yatagarasu)
  - otherev.c (our v10.6.92: events 905 / 906 / 907 run after the game's 307 / 395 / 192 through our markers.c event core
    hook; BT14/056 Dolgal Liberator, BT15/078 Upright Lion, BT14/069 / 072 Myth Guards)
  - diffnames.c (our v10.6.93: condition 1064, different card names; BT15/033 / 070 / 072) and namesel.c (our v10.6.93: zone
    low 0xF6, the first chosen card's name; BT14/019 Master Wisteria)
  - our dzbt11_e5.c = theirs + zone low 0xFD (our v10.6.86: total-grade select with a fixed X; BT15/007 Venus Luquier)
  - approxfix.c (our v10.6.137-138, APPROX audit): action 909 + conditions 1068-1070 (turn / battle slots), zone lows 0xE0 / 0xE1
    (same name as a VC unit or its Legion mate / the opponent's units not in this battle: one mid hook at 0x14011d3e5), filters
    901 / 902, trigger marker 0x111 (0x104 until DZ-LBT02.2.1 took it), and one line in their dzbt11_e3.c attack-list hook (Knuckle Buster)
    (vt19 = our v10.6.142: a turn slot notes every card that marked it, so 1069 passes for each; BT13/048 Gadriel)
  - gunits.c (vt20 = our v10.6.126, user 2026-11-12: "add the G trial decks and G engine parts to the tester add-on"): G units in
    vintage (no ride deck needed in the deck builder, G DECK tab, Stride in vintage fights, G guardians on circle 22 with the
    G key / G GUARD button; vt56 Tristen: native, no button) + approxfix.c zone low 0xE2 (our v10.6.143, G-TD03/004 Full Bloom Dragon)
  - vintrules.c (vt20 = our v10.6.144): Options > FIGHT "Vintage Rules" OLD / NEW. Our optrows.c (theirs + row 26) and
    exfmt.c (theirs + the host's lobby key) are copied whole; our replay.c already calls it. Every player in a NEW room
    needs this engine
  - lord.c (our v10.6.76, Lord with "also a <<clan>>" units) and our markers.c (v10.6.77: a unit called from among looked-at
    cards gets "placed on RC from your deck"). These change how some of the author's / retail cards play; the user chose to
    keep sharing the author's lobbies anyway (2026-11-07), the README says so.
  - fan fighters 47-62 (the add-on's 58 Reverse Kai, 59 Matt, 60 Tristen, 61 Hao, 62 Harvey): FAN_LAST / FAN_MAX, our
    navlimit.c (navigator lists past 58 entries), their navpic.c range raised
  - cpuversion.c (our v10.6.79-85: CPU opponent versions, F7 / L1 R1 / VERSION button) + our replay.c (the button); its list
    is vgdd2_cpu_versions.tsv next to the game exe (written by addon_install.py) when there is no ModLoader runtime
  - skins.c (vt28 = our v10.6.151-160): fighter outfits of fighter pack 1.1.0, F7 / L1 / R1 on NAVIGATOR CHANGE and the deck's
    Fighter list; vgdd2_skins.tsv (addon_install.py) + vgdd2_skins.txt next to the game exe; fan layout / voice / unlock hooks
  - g_extra_shop rows for our packs (DZ-BT12, BT13, BT14, EB06, EB09, BT15), inserted after their sold packs and before their
    filter-only tiles (see make_tester_addon.py PACKS)

python -E -X utf8 make_addon_engine.py AUTHOR_PACKAGE_DIR OUT_DIR     -> OUT_DIR/src (patched source) + OUT_DIR/dinput8.dll
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# DD2_ENGINE_SRC: a bench's private copy of our engine source (tools/lane.py bench build)
OURS = Path(os.environ.get("DD2_ENGINE_SRC") or HERE.parents[2] / "mods" / "shared" / "native" / "donor_bt10_111")
# 1.8.16 / 1.8.16-T (user 2026-11-20: "G-CB01 + G-BT04" for the testers; "for testers that is fine for Tristen's Pack install
# eveything"): VGDD2_ADDON_PROFILE=tester (default) builds the testers' pack, =tristen the I: pack with every built G set.
PROFILE = os.environ.get("VGDD2_ADDON_PROFILE", "tester").strip().lower()
if PROFILE not in ("tester", "tristen"):
    raise SystemExit(f"VGDD2_ADDON_PROFILE={PROFILE!r}: tester or tristen")
TRISTEN = PROFILE == "tristen"
ADDON_VERSION = "vt76" if TRISTEN else "vt77"   # vt76 / vt77 (2026-11-26, bug-desk): his ms3_kw_active opens our Super keyword marks 46-99 / 200-255 (kw_gate, Rescue and 221 more rows) + the author-first keyword guard; vt74 / vt75 (2026-11-24, donor DZ-BT12.3.0 = their v10.6.196: their legion.c (our FC02 PR) wired by them, our legion hunks skipped; FC02 is theirs (tile 72), D-TB02 73 / D-TB06 74, ours from 75; our G-EB01 ... G-CMB01 ids +11000 (31241-31965)); vt73 (2026-11-23, Tristen only): gunits.c CPU G guard (311 re-fire for a CPU defender) + fight line 142 "Generation Guard!"; vt71 / vt72 (2026-11-23): gunits.c G GUARD badge tab (pick) + G units as vintage key cards; vt69 / vt70 (2026-11-23): our Legion condition 1013 -> 1093 (his v10.6.185 Bomb GC is 1013); vt67 / vt68 (2026-11-23, donor DZ-BT12.2.8 = their v10.6.189: stuckmotion.c call in our replay.c; vt67 = G guard from the G zone + green); vt65 / vt66: vt65 / vt66 (2026-11-23, donor DZ-BT12.2.7 = their v10.6.186: accel.c / vfmt.c calls in our replay.c / exfmt.c; our G-TD01-05 / G-BT01 / FC02 ids moved); vt63 / vt64 (2026-11-22, donor DZ-BT12.2.4 = their v10.6.176 + paraicon.c): vt62 / vt58 rebased (testers take vt64: vt59 was a Tristen build); vt62 (2026-11-22, Tristen only, gfix-engine-5): vt61 + gunits.c actions 963 / 964 (place a card as a heart, the other hearts to the drop; G-BT09/020 Artiom #2); vt61 (2026-11-21, Tristen only, gfix-engine-4): vt60 + gc1.c Dogetts Legion cost to the deck top (pay pair 0xC -> 0xB) + Fenrir printed-Revelation veto (table_ability_can_trigger 0x1400b0270 detour); vt60 (2026-11-21, Tristen only): vt59 + gc1.c action 961 / status 594 (G-CB04/040 deck immunity, effect_put_deck detour); vt59 (2026-11-21, Tristen only): vt57 + gfix round 2 dispatch (conditions 1085-1092, numbers 956 / 957, zone lows 0x1A0-0x1A4, event 962, Dogetts cost trim) + DD2_GFIX on (addon_gpieces.GFIX) + shop row 97 VINTAGE-PR04; vt57 / vt58 (2026-11-21, donor DZ-BT12.2.3 = their v10.6.175): vt56 / vt55 rebased (their shoplist.c pack list cap 256, EB10 shop row 71, BanG Dream / battle log / nation bar calls kept in our whole-file copies, their clanfmt.c Cray Elemental rule instead of our hunk); vt56 (2026-11-21, Tristen only: engine_g_test gunits.c via addon_gpieces G_FILES): vt54 + native G guard (G guardian rows offered at the start of the non-turn player's guard step, CR 4.45 face-up G guardian count; no G GUARD button, kept behind DD2_GGUARD_BUTTON); testers stay vt55 (mainline gunits.c unchanged); vt54 / vt55 (2026-11-21 user bug on I:): vt52 / vt53 + the Legion stride fix (a heart mate is not unattached); vt52 / vt53 (2026-11-20 tester reports): vt51 / vt50 + a heart's CONT / ACT rows off (gunits.c vf15 gate) + Cray Elementals in every One Clan builder (clanfmt.c hunk below); vt50 = 1.8.16 testers: vt49 + the G test pieces G-BT04 uses; vt51 = 1.8.16-T Tristen's pack: vt49 + every G test piece the 23 sets use
TESTER_VERSION = "1.8.27-T" if TRISTEN else "1.8.27"   # 1.8.27(-T) = the keyword gate (vt76 / vt77) + G-BT03/029 Barbtruc text (2026-11-26); 1.8.25(-T) = on the author's DZ-BT12.3.0 (2026-11-24; -T also Leon's G deck 722); 1.8.23-T = 1.8.22-T + vt73 + Tristen 59 on ZERO Taiyou skin 003 + his vintage G CPU GoldenKnight (recipe 297, AI 6297, RP DLC); 1.8.22 = 1.8.21 + Flotia G-FC03/045 battle number + vt71/vt72 (2026-11-23); 1.8.21 = 1.8.20 + condition 1093 (2026-11-23); 1.8.20 / 1.8.20-T = 1.8.19 on the author's DZ-BT12.2.8 (2026-11-23); 1.8.19 / 1.8.19-T = 1.8.18 / 1.8.18-T on the author's DZ-BT12.2.7 (2026-11-23); 1.8.18 / 1.8.18-T = 1.8.17 / 1.8.17-T + the gfix fixes on the author's DZ-BT12.2.4 (2026-11-22); 1.8.17 / 1.8.17-T = 1.8.16 / 1.8.16-T on the author's DZ-BT12.2.3 (EB10 + MT01 are his); before: 1.8.16 = 1.8.15 + G-CB01 + G-BT04 (testers); 1.8.16-T = Tristen's pack: 1.8.15 + the C1 remainder + C2 (I:; user named it, 2026-11-20). Both on the author's DZ-BT12.1.7
TESTER_NUMBER = "1.8.27"   # 1.8.27 (2026-11-26, bug-desk): the keyword gate;1.8.23: Tristen only so far; the version in addon.json / dlc.json: the installer compares them as dotted integers (RP DLC needs_addon)
# (vt49 was 1.8.15) ADDON_VERSION is bumped with every add-on engine change; shown as ENGINE_VERSION "<theirs>+vt10"
# TESTER_VERSION history: the add-on package (make_tester_addon.py); 1.8.15 = 1.8.14 + vt49 + the Legion heart row in 9 sets (user 2026-11-19, I: only); vt49 = ours 10.6.200 (gunits.c Stride onto Legion, user bug report 2026-11-19; built, NOT installed); vt48 = 1.8.14: ours 10.6.199 (tleap.c action 914 / filter 905, gc1_live.c condition 1076, gbt01.c event 913) for G-LD01 / G-FC01 / G-BT03; vt47 = 1.8.13 for DZ-BT12.1.6.1 (title only; their engine unchanged); vt46 = speed.c F3 game speed; vt45 = shop rows find packs by code (DLC-style switches); vt44 = 1.8.12 for DZ-BT12.1.5 (their 10.6.152): vt41-vt43 hunks in this script at last + their Gadriel fix kept in our approxfix.c; vt43 = ours 10.6.198 (gc1_live.c, gpower.c, G-EB01 / G-BT02 packs, G-TD04 / G-TD05; vt41 / vt42 = ours 10.6.196 / 197 were hand-patched into output/addon/engine/src only, NOT in this script); vt40 = 1.8.11 Buddyfight parked (our collabnat.c: nation 19 showcase empty); vt34: shown in the game's window title; vt35 = 1.8.8 title only (MT01); vt36 = 1.8.9 title; vt37 = + "First check!" line 141 in their skins.c; vt38 = voice base for fighters 58+ (ace / cut-in voices); vt39 = 1.8.10 for DZ-BT12.1.4 (their 10.6.147 / 148 = our PR 12 collabnat.c / PR 13 voices: those hunks out)
# tile, code, price, shop tab: the order make_tester_addon.py puts the packs in (their 56-68 sold, then ours, then
# their filter-only tiles D-PR-2025 / CUSTOM, which must stay after every sold pack)
# vt74 / vt75 (DZ-BT12.3.0): his sold rows end at 74 (72 FC02 = ours merged upstream, 73 D-TB02, 74 D-TB06): ours from 75
SHOP_ROWS = [(75, "EB11", 200, 10),   # 1.8.17: EB10 is their row 71 (DZ-BT12.2.0)
             (76, "EB12", 200, 10),   # English release (FC02 is his since 3.0)
             (77, "BT16", 200, 9), (78, "BT17", 200, 9), (79, "G-BT01", 200, 9),          # order (user 2026-11-18)
             (80, "G-EB01", 200, 10), (81, "G-BT02", 200, 9),
             (82, "G-FC01", 200, 10), (83, "G-BT03", 200, 9),   # vt48 (1.8.14)
             (84, "G-CB01", 200, 10), (85, "G-BT04", 200, 9)]   # vt50 (1.8.16)
if TRISTEN:   # vt51 (1.8.16-T): the rest of C1 + C2, English release order (BT tab 9, the others tab 10)
    SHOP_ROWS += [(86, "G-CMB01", 200, 10), (87, "G-CB02", 200, 10), (88, "G-BT05", 200, 9), (89, "G-FC02", 200, 10),
                  (90, "G-TCB01", 200, 10), (91, "G-BT06", 200, 9), (92, "G-FC03", 200, 10), (93, "G-BT07", 200, 9),
                  (94, "G-CB03", 200, 10), (95, "G-TCB02", 200, 10), (96, "G-BT08", 200, 9), (97, "G-CB04", 200, 10),
                  (98, "G-BT09", 200, 9),   # vt45: the engine finds each by code; tiles = install order
                  (99, "VINTAGE-PR04", 300, 11), (100, "VINTAGE-PR05", 300, 11), (101, "VINTAGE-PR06", 300, 11)]   # 1.8.25 promo packs
else:   # 1.8.25 testers (user 2026-11-24): + G-CMB01 and the three vintage promo packs (DD2 Original tab 11)
    SHOP_ROWS += [(86, "G-CMB01", 200, 10), (87, "VINTAGE-PR04", 300, 11), (88, "VINTAGE-PR05", 300, 11), (89, "VINTAGE-PR06", 300, 11)]
# vt40 (1.8.11): Buddyfight parked, its rows (78, "DZ-TB01", 300, 6), (79, "DZ-TB03", 300, 6) out
THEIR_LAST_SOLD = '    {74, "D-TB06", 300, 1},'  # DZ-BT12.3.0: their Monster Strike Vol.2 (72 FC02 = our PR, 73 D-TB02)
THEIR_SHOP_MAX = 25
FAN_LAST = 199                  # vt27: the EX / ZERO fighter pack (63-99, 110-152); 100-109 are story characters
# whole files of ours: theirs + only our additions (markers.c: look-zone + face-down; replay.c: the VERSION button)
# vt29 (DZ-BT12.1.1): their lord.c / winaction.c (+ finishing animation) / facedown.c / redirect.c / diffnames.c / markers.c
# (look zone 20) / dzbt11_e5.c (0xE3) / skins.c (+ pad L1 / R1) are used as they are; our nounlock.c (+ BT17's action 906) and
# otherev.c (+ event 910 for FC02/013) stay ours
OUR_FILES = ("unlocktarget.c", "eb09.c", "legion.c", "nounlock.c",
             "cpuversion.c", "replay.c", "oppbind.c", "oncebattle.c",   # navlimit.c / voicegroups.c: FAN_FILES
             "otherev.c", "namesel.c", "delete.c",   # vt32: paralyze.c gone (removed from ours)
             "autoplay.c", "bt17.c", "approxfix.c",   # autoplay.c only so our replay.c links: not installed, so inert
             "optrows.c", "exfmt.c", "vintrules.c",   # theirs + our Vintage Rules row / lobby key, and vintrules.c itself
             "gunits.c", "extraturn.c", "gbt01.c", "gc1_live.c", "gc1_legion_ids.h", "gpower.c",   # vt43
             "tleap.c",  # vt48: Time Leap action 914 / filter 905 (G-FC01/008); gbt01.c (913) and gc1_live.c (1076) ride the copies above
             "perf.c",   # vt44: our speed fixes (10.6.162)
             "speed.c",  # vt46: F3 game speed (the loader's F5 speed / DD2-Speed-Watcher, in the engine)
            
             "buddyfight.c", "bf_buddy_ids.h", "abilitypool.c",   # vt57 / vt58: collabnat.c is THEIRS again (theirs = ours + BanG Dream showcase)
             "pr04.c",   # ours 2026-11-24 (VINTAGE-PR04): action 966 (VZ/001), history 370 (PR/0236); hunks before p.write_bytes in patch()
             "egalt.c",   # ours 2026-11-25: Energy Generator / Tokens tabs on CHANGE ACCESSORIES (egalt_files edits their skins.c)
             "csleeve.c",   # ours 2026-11-25: custom sleeve pictures in Main Sleeves + fights, my side only (wired by egalt_files)
             "dzbt10_e3.c")   # vt31: Buddyfight (our 10.6.165-178); dzbt10_e3.c = theirs + the paid cards for Link Attack (our 10.6.170)   # vt30: G-BT01 filter 903 + event 911; extraturn.c: action 910 (vt23, G-TD01/001 Mystery-flare's extra turn)


def patch(src: Path):
    p = src / "vgdd2_engine.c"
    t = p.read_bytes().decode("utf-8").replace("\r\n", "\n")
    V = ADDON_VERSION

    def sub(old, new, count=1):
        nonlocal t
        if t.count(old) != count:
            raise SystemExit(f"author engine changed, anchor not found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)

    import re
    m = re.search(r'#define ENGINE_VERSION "([^"]+)"', t)
    theirs = m.group(1)
    sub(m.group(0), f'#define ENGINE_VERSION "{theirs}+{V}"')
    sub(" * Every custom code path runs under __try (GUARDED): a fault is logged and the game's own code runs.\n",   # (12.0.0: no " */" after it)
        " *  +" + V + " (tester add-on by Tristen, not the author's): unlocktarget.c (+ action 174: choose the unlocked unit),\n"
        " *  event 242 end-phase check, eb09.c, legion.c,\n"
        " *  nounlock.c / winaction.c / facedown.c / redirect.c (actions 900-903, BT15), oppbind.c (event 900) + oncebattle.c\n"
        " *  (condition 1063 / action 904), otherev.c (events 905-907), diffnames.c (condition 1064), namesel.c (zone low\n"
        " *  0xF6), zone low 0xFD (dzbt11_e5.c), lord.c, markers.c look-zone fix, fan fighters\n"
        " *  up to 62 (navlimit.c), cpuversion.c + replay.c VERSION button, g_extra_shop rows for vintage BT14 /\n"
        " *  EB06 / EB09 / BT15 / FC02 / BT16 / EB10; delete.c (action 905, event 909, condition 1065) + legion.c event 908 /\n"
        " *  condition 1066 (BT16); bt17.c (marker 0x110, actions 906-908,\n"
        " *  condition 1067, Limit Break 4 enablers; BT17) + rows for EB11 / EB12 / BT17. Built by Modding Stuff/tools/addon/make_addon_engine.py.\n"
        " * Every custom code path runs under __try (GUARDED): a fault is logged and the game's own code runs.\n")
    # shop rows: after their last sold pack's row (its comment runs over 3 lines), before the table's end
    i = t.index(THEIR_LAST_SOLD)
    j = t.index("};", i)
    rows = "".join(f'    {{{n}, "{c}", {price}, {tab}}},   /* +{V}: tester add-on */\n' for n, c, price, tab in SHOP_ROWS)
    t = t[:j] + rows + t[j:]
    sub(f"#define EXTRA_SHOP_MAX {THEIR_SHOP_MAX}\n", f"#define EXTRA_SHOP_MAX {THEIR_SHOP_MAX + len(SHOP_ROWS)}\n")
    # prototypes (before disp_hook / cond_hook / eff_hook use them)
    anchor = "static uint8_t declare_condition(void *ctx, uint16_t kind);   /* v10.6.43 declare.c: conditions 1050-1053 */\n"
    # (their 3.0 = our PR 4 declares and wires eb09.c, oncebattle.c, otherev.c, namesel.c and approxfix.c's turn slots itself)
    sub(anchor, anchor +
        f"static uint8_t eb09_vc_rest(void *ctx);                           /* +{V}, eb09.c: condition 1061 (theirs is not wired) */\n"
        f"static void legion_fire(uint8_t *leader, uint8_t *rec);           /* +{V}, legion.c: event 483 */\n"
        f"static uint8_t legion_vc_condition(void *ctx);                     /* +{V}, legion.c: condition 1093 */\n"
        f"static int extra_turn_effect(uint16_t player);                     /* +{V}, extraturn.c: action 910 */\n"
        f"static uint8_t legion_vg_dispatch(uint8_t *self, uint8_t *extra);    /* +{V}, legion.c: event 908 */\n"
        f"static uint8_t legion_turn_condition(void *ctx);                     /* +{V}, legion.c: condition 1066 */\n"
        f"static void delete_effect(uint16_t player, uint8_t *targets);        /* +{V}, delete.c: action 905 */\n"
        f"static uint8_t delete_condition(void *ctx);                          /* +{V}, delete.c: condition 1065 */\n"
        f"static uint8_t delete_dispatch(uint8_t *self, uint8_t *extra);       /* +{V}, delete.c: event 909 */\n"
        f"static void delete_turn_end(uint16_t player);                       /* +{V}, delete.c: face up again */\n"
        "static int ap_fighting(void);\nstatic int ap_swap(uint8_t *m, uint8_t *s);\nstatic void ap_menu_frame(uint8_t *m);\n"
        "static void ap_decided(void);\nstatic void ap_fight_end(uint8_t *g, int lost);\nstatic void ap_tick(uint8_t *g);\n"
        "static int bt17_card_stays_locked(uint8_t *live, int32_t turn);\nstatic int bt17_null_check(void *card);\n"
        "static uint8_t bt17_behind_filter(void *card, int32_t value);\n"
        f"static uint8_t bt17_marker_column(uint8_t *self, uint8_t *extra);   /* +{V}, bt17.c: trigger marker 0x110 */\n"
        "static void bt17_break_effect(uint16_t player, uint8_t *targets);\nstatic int bt17_break_noted(uint8_t *mate);\n"
        "static uint8_t bt17_battle_phase(void *ctx);\nstatic void bt17_stay_locked_effect(uint8_t *targets);\n"
        "static void bt17_null_check_effect(uint16_t player);\nstatic void install_bt17(void);\n"
        "static void self_test_bt17(void);\nstatic void bt17_fight_reset(void);\n"
        "static void approxfix_vc_names(uint16_t player, uint8_t *q);\nstatic void approxfix_not_battle(uint16_t player, uint8_t *q);\n"
        "static void approxfix_unit_names(uint16_t player, uint8_t *q);\n"
        f"static void install_gunits(void);                                   /* +{V}, gunits.c: G units in vintage */\n"
        "static void self_test_gunits(void);\nstatic uint8_t gunit_first_face_down(void *card);\n"
        "static uint8_t gbt01_filter(void *card, int32_t type, int32_t value);\nstatic void gbt01_history(uint8_t *list, uint8_t *rec);\n"
        "static uint8_t gbt01_dispatch(uint8_t *self, uint8_t *extra);\nstatic void gbt01_fight_reset(void);\nstatic void self_test_gbt01(void);\n"
        "static uint8_t approxfix_filter(void *card, int32_t type, int32_t value);\n"
        "static uint8_t approxfix_marker_front(uint8_t *self, uint8_t *extra);\nstatic int approxfix_multibattle(uint8_t *attacker);\n"
        # vt31 Buddyfight (our 10.6.165-178: buddyfight.c, collabnat.c, abilitypool.c)
        "static uint8_t bf_buddy_filter(void *card);\n"
        "static uint8_t bf_set_filter(void *card, int32_t value);\n"
        "static uint8_t bf_filter(void *card, int32_t type, int32_t value);\n"
        "static void bf_arms_fire(uintptr_t ret, uint16_t player, uint16_t ev, uint8_t *card);\n"
        "static uint8_t bf_arms_dispatch(uint8_t *self, uint8_t *extra);\n"
        "static void *bf_link_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n"
        "static void *bf_bsoul_effect(int16_t action, void *x, uint16_t player, uint8_t *eff, uint8_t *targets);\n"
        "static int bf_play_blocked(uint8_t *card);\n"
        "static void bf_fight_reset(void);\n"
        "static void bf_tm_notice(uint16_t player, uint8_t *targets);\n"
        "static void bf_only_order_effect(uint16_t player, const uint8_t *eff);\n"
        "static void bf_order_cut_effect(uint16_t player, const uint8_t *eff);\n"   # vt33 = our 10.6.180: action 933
        "static void bf_bsoul_drop_effect(const uint8_t *eff, uint8_t *targets);\n"   # vt33: action 935
        "static void bf_dmg_cut_effect(uint16_t player);\n"                          # our 10.6.181: action 938 + the 26 cut
        "static void bf_bsoul_zero_scan(void);\n"                                    # our 10.6.181: event 940
        "static void bf_note_grade_effect(uint16_t player, uint8_t *targets);\n"     # our 10.6.181: actions 941 / 942
        "static void *bf_gauge_crest_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n"
        "static void *bf_retire_same_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n"
        "static void *bf_name_power_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n"
        "static int bf_damage_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl, void **act);\n"
        "static void bf_cost_setup(uint8_t *self, void *ctx, int32_t step, int32_t index, uint8_t *entry, uint8_t *out, void *ret);\n"
        "static void install_buddyfight(void);\n"
        "static void install_abilitypool(void);\n"
        "static void self_test_buddyfight(void);\n"
        "static void self_test_abilitypool(void);\n")
    # zone lows: theirs has 0xF9-0xFC (DZ-BT11 E5) and 0xF6 / 0xF7 (namesel.c); collab_mk.c owns 0xFD, so our fixed-X total
    # grade (BT15/007 Venus Luquier, our dzbt11_e5.c) is 0xE3 since our 10.6.145
    line = "        if (sel && q && *(uint16_t *)sel == 0xF7) GUARDED(\"zone low 0xF7\", namesel_zone_low_every(q));   /* v10.6.95: any chosen card's name, Master Wisteria (namesel.c) */\n"
    sub(line, line +
        '        if (sel && q && *(uint16_t *)sel == 0xE0) GUARDED("zone low 0xE0", approxfix_vc_names(player, q));   /* +' + V + ': approxfix.c */\n'
        '        if (sel && q && *(uint16_t *)sel == 0xE1) GUARDED("zone low 0xE1", approxfix_not_battle(player, q));   /* +' + V + ': approxfix.c */\n'
        '        if (sel && q && *(uint16_t *)sel == 0xE2) GUARDED("zone low 0xE2", approxfix_unit_names(player, q));   /* +' + V + ': approxfix.c, G-TD03/004 */\n')
    # G guardians (gunits.c): circle code 22 = the first face-down copy in the G zone while a G guard is asked for
    sub("        return r;\n    }\n    return circle_orig(card, code, a3, a4);\n}",
        "        return r;\n    }\n"
        "    if (code == 22) {   /* +" + V + ": gunits.c, face down in the G zone, first such copy, while a G guard is asked for */\n"
        "        uint8_t *live = *(uint8_t **)((uint8_t *)card + 0xD0);\n"
        "        return *(int16_t *)((uint8_t *)card + 0x10) == 0x12 && live && !(*(uint32_t *)(live + 0x5C) & 2) && gunit_first_face_down(live);\n"
        "    }\n    return circle_orig(card, code, a3, a4);\n}")
    line = '#include "sealed.c"      /* v10.6.71: Sneak Preview Sealed (offline): pool, editor, deck rules, CPU deck, fight rules */\n'
    sub(line, line + '#include "gunits.c"      /* +' + V + ': G units in vintage (deck builder, Stride, G guardians on circle 22) */\n'
        '#include "buddyfight.c"   /* +' + V + ': Buddyfight, after sealed.c (token rows) */\n#include "abilitypool.c"\n')
    line = "    install_sealed();         /* v10.6.71: Sneak Preview Sealed (sealed.c), needs clanfmt.c's popup / editor / check hooks */\n"
    sub(line, line + "    install_gunits();         /* +" + V + ": G units in vintage (gunits.c), on deckfilter.c's overlay */\n"
        "    install_buddyfight();     /* +" + V + ": Buddyfight, on sealed.c's token-row hooks */\n    install_abilitypool();\n")
    line = "    self_test_sealed();      /* v10.6.71 */\n"
    sub(line, line + "    self_test_gunits();      /* +" + V + " */\n")
    # vintage Legion: event 483 from dl_mate_placed, dispatched before their E1 range, condition 1013, the self test's fake
    his_legion = '#include "legion.c"' in t    # vt74: their v10.6.192 (our FC02 PR) wires legion.c themselves
    if not his_legion: sub('    elog("D-Legion: mate %u placed on VC (vanguard placed events)", FC_ID(mate));\n}',
        '    elog("D-Legion: mate %u placed on VC (vanguard placed events)", FC_ID(mate));\n'
        '    legion_fire(leader, rec);                   /* +' + V + ': "when this unit Legions" (event 483, legion.c) */\n}')
    if not his_legion: sub("    if (ev >= 480 && ev <= 489)                  /* DZ-BT10 E1 (dzbt10_e1.c) */\n",
        "    if (ev == 483) return subj_this_card(self, trig, extra, list);   /* +" + V + ": Legion (legion.c), before the E1 range */\n"
        "    if (ev >= 480 && ev <= 489)                  /* DZ-BT10 E1 (dzbt10_e1.c) */\n")
    if not his_legion: sub("    if (kind == 1006 || kind == 1007)\n        return dl_condition(ctx, kind);",
        "    if (kind == 1093) return legion_vc_condition(ctx);           /* +" + V + ": your vanguard is in Legion (legion.c; 1013 is his Bomb GC) */\n"
        "    if (kind == 1006 || kind == 1007)\n        return dl_condition(ctx, kind);")
    if not his_legion: sub("    AttackerFn ba0 = battle_attacker;\n    battle_attacker = t_attacker;\n",
        "    AttackerFn ba0 = battle_attacker;\n    FireFn fe0 = fire_event;\n    battle_attacker = t_attacker;\n"
        "    fire_event = t_fire;                 /* +" + V + ": dl_mate_placed fires event 483 (legion.c) */\n")
    if not his_legion: sub("    battle_attacker = ba0;\n", "    fire_event = fe0;\n    battle_attacker = ba0;\n")
    # BT17 (bt17.c, our v10.6.127-128): trigger marker 0x110 (theirs since DZ-LBT02.2.1: 0x103 / 0x104), a Legion mate noted by action 908 leaves to the drop zone
    sub("            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);\n",
        "            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);\n"
        "            if (hi == 0x110) r = r && bt17_marker_column(self, extra);   /* +" + V + ": the opponent's card from this unit's column (bt17.c) */\n"
        "            if (hi == 0x111) r = r && approxfix_marker_front(self, extra);   /* +" + V + ": the opponent's front-row card, your turn (approxfix.c) */\n")
    sub("        if (dl_is_mate(card)) r->resume = (uint64_t)RVA(0x1400da4b7);\n",
        "        if (dl_is_mate(card) && !bt17_break_noted(card)) r->resume = (uint64_t)RVA(0x1400da4b7);   /* +" + V + ": action 908 */\n")
    sub("                *(uint16_t *)(act + 0xD42) = 10;            /* soul */\n",
        "                *(uint16_t *)(act + 0xD42) = bt17_break_noted(mate) ? 11 : 10;   /* soul; +" + V + ": drop for action 908 */\n")
    sub("                dest[i] = (uint32_t)FC_PLAYER(card) | (10u << 16);\n",
        "                dest[i] = (uint32_t)FC_PLAYER(card) | ((bt17_break_noted(card) ? 11u : 10u) << 16);   /* +" + V + ": action 908 */\n")
    # filter 900 (bt17.c, our v10.6.135): a unit behind this unit (BT17/017 Drill-wing), next to their filter 130
    sub("    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n",
        "    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n"
        "    if (type == 900) return bt17_behind_filter(rec ? LIVE(rec) : NULL, value);   /* +" + V + " */\n"
        "    if (type == 903) return gbt01_filter(rec ? LIVE(rec) : NULL, type, value);   /* +" + V + ": G-BT01 (gbt01.c) */\n"
        "    if (type == 920) return bf_buddy_filter(rec ? LIVE(rec) : NULL);   /* +" + V + ": Buddy Monster (buddyfight.c) */\n"
        "    if (type >= 921 && type <= 924) return bf_filter(rec ? LIVE(rec) : NULL, type, value);   /* +" + V + ": buddyfight.c */\n"
        "    if (type == 901 || type == 902) return approxfix_filter(rec ? LIVE(rec) : NULL, type, value);   /* +" + V + ": approxfix.c */\n")
    sub("    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n",
        "    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n"
        "    if (*(int16_t *)pair == 900) { add_criterion(query, 900, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + " */\n"
        "    if (*(int16_t *)pair == 903) { add_criterion(query, 903, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": gbt01.c */\n"
        "    if (*(int16_t *)pair >= 920 && *(int16_t *)pair <= 924) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": buddyfight.c */\n"
        "    if (*(int16_t *)pair == 901 || *(int16_t *)pair == 902) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": approxfix.c */\n")
    sub("    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n",
        "    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n"
        "    if (crit && crit[0] == 900) return bt17_behind_filter(card, crit[2]);   /* +" + V + " */\n"
        "    if (crit && crit[0] == 903) return gbt01_filter(card, crit[0], crit[2]);   /* +" + V + ": gbt01.c */\n"
        "    if (crit && crit[0] == 920) return bf_buddy_filter(card);   /* +" + V + ": buddyfight.c */\n"
        "    if (crit && crit[0] >= 921 && crit[0] <= 924) return bf_filter(card, crit[0], crit[2]);   /* +" + V + ": buddyfight.c */\n"
        "    if (crit && (crit[0] == 901 || crit[0] == 902)) return approxfix_filter(card, crit[0], crit[2]);   /* +" + V + ": approxfix.c */\n")
    # conditions
    sub("    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);",
        "    if (kind == 1061) return eb09_vc_rest(ctx);                  /* +" + V + ": your vanguard is REST (eb09.c) */\n"
        "    if (kind == 1065) return delete_condition(ctx);              /* +" + V + ": your opponent has a deleted vanguard (delete.c) */\n"
        + ("" if his_legion else "    if (kind == 1066) return legion_turn_condition(ctx);         /* +" + V + ": you performed Legion this turn (legion.c) */\n") +
        "    if (kind == 1067) return bt17_battle_phase(ctx);             /* +" + V + ": your battle phase (bt17.c) */\n"
        "    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);")
    # effects (ours before their DZ-LBT02 E3 560/561: different numbers, no overlap)
    sub("    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
        "    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n"
        "    if (action == 910) { extra_turn_effect(a); return NULL; } /* +" + V + ": Mystery-flare, additional turn (extraturn.c) */\n"
        "    if (action == 928) { GUARDED(\"Buddyfight Thunder Mine notice (928)\", bf_tm_notice(a, targets)); return NULL; }   /* +" + V + ": buddyfight.c */\n"
        "    if (action == 927) { GUARDED(\"Buddyfight only order (927)\", bf_only_order_effect(a, eff)); return NULL; }\n"
        "    if (action == 933) { GUARDED(\"Buddyfight next order gauge cut (933)\", bf_order_cut_effect(a, eff)); return NULL; }\n"
        "    if (action == 935) { GUARDED(\"Buddyfight Buddy Soul to drop (935)\", bf_bsoul_drop_effect(eff, targets)); return NULL; }\n"
        "    if (action == 938) { GUARDED(\"Buddyfight ability damage cut (938)\", bf_dmg_cut_effect(a)); return NULL; }\n"
        "    if (action == 941) { GUARDED(\"Buddyfight note grade (941)\", bf_note_grade_effect(a, targets)); return NULL; }\n"
        "    if (action == 943) { void *rg = NULL; GUARDED(\"Buddyfight gauge on the crest (943)\", rg = bf_gauge_crest_effect(x, a, b, c, row, eff, targets, addl)); return rg; }\n"
        "    if (action == 942) { void *rr = NULL; GUARDED(\"Buddyfight retire same grade (942)\", rr = bf_retire_same_effect(x, a, b, c, row, eff, targets, addl)); return rr; }\n"
        "    if (action == 939) { void *rn = NULL; GUARDED(\"Buddyfight power per name (939)\", rn = bf_name_power_effect(x, a, b, c, row, eff, targets, addl)); return rn; }\n"
        "    if (action == 26) { void *rd = NULL; int h = 0; GUARDED(\"Buddyfight ability damage cut (26)\", h = bf_damage_effect(x, a, b, c, row, eff, targets, addl, &rd)); if (h) return rd; }\n"
        "    if (action == 924 || action == 925) { void *rb = NULL; GUARDED(\"Buddyfight Buddy Soul (924/925)\", rb = bf_bsoul_effect(action, x, a, eff, targets)); return rb; }\n"
        "    if (action == 922) return bf_link_effect(x, a, b, c, row, eff, targets, addl);   /* +" + V + ": Link Attack (buddyfight.c) */\n"
        "    if (action == 905) { delete_effect(a, targets); return NULL; }  /* +" + V + ": delete the opponent's vanguards (delete.c) */\n"
        "    if (action == 906) { bt17_stay_locked_effect(targets); return NULL; }   /* +" + V + ": chosen cards stay locked (bt17.c) */\n"
        "    if (action == 907) { bt17_null_check_effect(a); return NULL; }          /* +" + V + ": the next check's trigger effect is nullified */\n"
        "    if (action == 908) { bt17_break_effect(a, targets); return NULL; }      /* +" + V + ": the opponent's Legion mate leaves */\n")
    # event 900: ours, after their last range (no overlap)
    sub("    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n",
        "    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n"
        + ("" if his_legion else "    if (ev == 908) return legion_vg_dispatch(self, extra);   /* +" + V + ": your vanguard performed Legion (legion.c) */\n") +
        "    if (ev == 909) return delete_dispatch(self, extra);      /* +" + V + ": your opponent's vanguard is deleted (delete.c) */\n"
        "    if (ev == 911) return gbt01_dispatch(self, extra);       /* +" + V + ": opponent's RG to their deck by your other card (gbt01.c) */\n"
        "    if (ev == 920 || ev == 921) return bf_arms_dispatch(self, extra);   /* +" + V + ": Buddyfight Arms events (buddyfight.c) */\n"
        "    if (ev == 923) return subj_this_card(self, trig, extra, list);   /* +" + V + ": becomes in the Link Attack state */\n"
        "    if (ev == 929 || ev == 931 || ev == 932) return 1;               /* +" + V + ": Buddyfight player-wide events */\n"
        "    if (ev == 934) return subj_this_card(self, trig, extra, list);   /* +" + V + ": stayed by discarding (buddyfight.c) */\n"
        "    if (ev == 936) return subj_this_card(self, trig, extra, list);   /* +" + V + ": this drop card keeps a unit (buddyfight.c) */\n"
        "    if (ev == 940) return subj_this_card(self, trig, extra, list);   /* +" + V + ": this card's Buddy Soul became zero (buddyfight.c) */\n"
        )   # their otherev line (905-907, 910) and oppbind line (900-909) come after
    sub('    GUARDED("collab LB history", collab_lb_history(list, rec));   /* COLLAB LB: event 680 */\n',
        '    GUARDED("collab LB history", collab_lb_history(list, rec));   /* COLLAB LB: event 680 */\n'
        '    GUARDED("G-BT01 event 911", gbt01_history(list, rec));   /* +' + V + ': gbt01.c */\n')
    # deleted vanguards turn face up at the end of their owner's turn (delete.c)
    sub('    if (ev == 70) GUARDED("Bomb markers at end of turn", mk_turn_end(player));   /* markers.c */\n',
        '    if (ev == 70) GUARDED("Bomb markers at end of turn", mk_turn_end(player));   /* markers.c */\n'
        '    if (ev == 70) GUARDED("delete: end of turn", delete_turn_end(player));        /* +' + V + ': delete.c */\n')
    line = '    if (ev == 322 && card) GUARDED("DZ-BT11 E3 damage check", bt11e3_damage_check(player, card));   /* DZ-BT11 E3 */\n'
    sub(line, line + '    if (card && (ev == 3 || ev == 11 || ev == 98)) GUARDED("Buddyfight Arms events", bf_arms_fire(ret, player, ev, card));   /* +' + V + ': buddyfight.c */\n'
        '    GUARDED("Buddyfight Buddy Soul zero", bf_bsoul_zero_scan());   /* +' + V + ': event 940 (buddyfight.c) */\n')
    # Vintage Rules (vintrules.c, our v10.6.144): prototypes for replay.c / exfmt.c, include after exfmt.c, install, self test
    sub("static void ex_fight_setup_begin(uint8_t *setup);        /* v10.6.77 exfmt.c (replay.c fight_setup detour) */\n",
        "static void ex_fight_setup_begin(uint8_t *setup);        /* v10.6.77 exfmt.c (replay.c fight_setup detour) */\n"
        f"static void install_vintage_rules(void);                 /* +{V}: vintrules.c, Options > FIGHT Vintage Rules */\n"
        "static void vr_fight_setup_end(uint8_t *g, int playing);\nstatic uint8_t vr_replay_mark(void);\nstatic void vr_write_key(void);\n")
    line = '#include "exfmt.c"       /* v10.6.77: EXTREME format: Standard + Vintage cards, no nation / clan restriction */\n'
    sub(line, line + '#include "vintrules.c"   /* +' + V + ': Vintage Rules OLD / NEW */\n')
    line = "    install_extreme();        /* v10.6.77: EXTREME format (exfmt.c), on clanfmt.c's hooks too */\n"
    sub(line, line + "    install_vintage_rules();  /* +" + V + ": vintrules.c, needs optrows.c's row */\n")
    line = "    self_test_extreme();     /* v10.6.77 */\n"
    sub(line, line + "    self_test_vintage_rules(); /* +" + V + " */\n")
    # files, install, self test
    sub('#include "replay.c"', '#include "cpuversion.c"   /* +' + V + ': before replay.c, which calls it */\n#include "replay.c"')
    sub('#include "roomlist.c"', ('' if his_legion else '#include "legion.c"       /* +' + V + ' */\n') + '#include "delete.c"\n'
        '#include "extraturn.c"\n'
        '#include "autoplay.c"\n#include "bt17.c"\n#include "gbt01.c"\n'
        '#include "roomlist.c"')
    sub("static void install_room_list(void);",
        "static void install_legion(void);\nstatic void self_test_legion(void);\n"
        "static void legion_fight_reset(void);\nstatic void install_delete(void);\nstatic void self_test_delete(void);\nstatic void delete_fight_reset(void);\n"
        "static void install_extraturn(void);\nstatic void self_test_extraturn(void);\n"
        "static void oppbind_fight_reset(void);\n"
        "static void install_cpu_versions(void);\nstatic void self_test_cpu_versions(void);\n"
        "static void install_room_list(void);")
    sub("    install_replay();", "    install_cpu_versions();  /* +" + V + ": before replay.c draws its button */\n    install_replay();")
    # their 3.0 installs eb09.c / namesel.c but leaves approxfix.c's mid hook out (zone lows 0xE0 / 0xE1, our later sets use them)
    sub("    (void)install_approxfix;  /* its in-battle mid hook (zone low 0xE1) is not installed: no row of this version uses it */\n",
        "    install_approxfix();      /* +" + V + ": zone lows 0xE0 / 0xE1 (our BT16-BT17 rows) */\n")
    sub("    install_room_list();", ("" if his_legion else "    install_legion();        /* +" + V + " */\n") + "    install_delete();\n"
        "    install_extraturn();\n"
        "    install_bt17();\n"
        "    install_room_list();")
    sub("    b11e2_fight_reset();   /* dzbt11_e2.c */\n", "    b11e2_fight_reset();   /* dzbt11_e2.c */\n"
        + ("" if his_legion else "    legion_fight_reset();   /* +" + V + " */\n") + "    delete_fight_reset();\n"
        "    bt17_fight_reset();\n    gbt01_fight_reset();\n    bf_fight_reset();\n")
    sub("    self_test_room_list();", "    /* +" + V + " */\n"
        + ("" if his_legion else "    self_test_legion();\n") + "    self_test_delete();\n"
        "    self_test_extraturn();\n"
        "    self_test_cpu_versions();\n    self_test_bt17();\n    self_test_gbt01();\n"
        "    self_test_buddyfight();\n    self_test_abilitypool();\n    self_test_room_list();")
    # the shop's pack list held 64 packs (ShopPackSearch ctor 0x1402444c9, capacity at +0x108); ours made it 128 (2026-11-08, our
    # game: the 65th sold pack crashed the shop). vt57 / vt58: their v10.6.174 shoplist.c makes it 256 (their "Shop crash" fix of
    # DZ-BT12.2.2) and checks the game's bytes first, so our 128 patch is gone (author first; with it their check failed)
    if "install_shoplist();" not in t:
        raise SystemExit("their shoplist.c (v10.6.174, shop pack list 256) is not installed: put our 128 patch back")
    # vt32: their DZ-BT12.1.3 engine (10.6.133 = our PR 10) has the fan fighter hunks, navlimit.c, voicegroups.c and navpic.c's
    # range; fan_hunks / fan_files stay for make_upstream_fighters.py
    # skins.c: their DZ-BT12.1.1 engine has it wired (our PR #8 + their pad L1 / R1); skins_hunks stays for make_upstream_skins.py
    # vt33 (our 10.6.180): action 933's next-order gauge cut, after their own cost reductions in costsetup_hook
    line = "            dzbt12_e4_cost_setup(self, ctx, step, index, e, out, _ReturnAddress());   /* DZ-BT12 E4: actions 670/671 reductions, action 672 bind candidates */\n"
    sub(line, line + "            bf_cost_setup(self, ctx, step, index, e, out, _ReturnAddress());   /* +" + V + ": action 933 (buddyfight.c) */\n")
    # vt44 (2026-11-18): ours 10.6.196-198, until then hand-patched into output/addon/engine/src only (vt41-vt43)
    # 10.6.198: gc1_live.c (filters 906 / 909, action 917; buddyfight.c calls gc1_retire_refused) + gpower.c (event 912, G-EB01)
    sub("static void self_test_gbt01(void);\nstatic uint8_t approxfix_filter(",
        "static void self_test_gbt01(void);\n"
        "static uint8_t gc1_rec_filter(uint8_t *rec, int32_t value);     /* +" + V + ": gc1_live.c */\n"
        "static uint8_t gc1_legion_filter(void *card);\n"
        "static void gpower_status_appended(uint8_t *act);              /* +" + V + ": gpower.c */\n"
        "static void gpower_fight_reset(void);\nstatic void self_test_gpower(void);\nstatic void self_test_gc1_live(void);\n"
        "static uint8_t approxfix_filter(")
    line = "    if (ev == 909) return delete_dispatch(self, extra);      /* +" + V + ": your opponent's vanguard is deleted (delete.c) */\n"
    sub(line, line + "    if (ev == 912) return subj_this_card(self, trig, extra, list);   /* +" + V + ": this unit's power up (gpower.c) */\n")
    line = "    r = append_exec_orig(act);\n"
    sub(line, line + '    GUARDED("G-EB01 event 912", gpower_status_appended(act));   /* +' + V + ': gpower.c */\n')
    line = "    if (type == 900) return bt17_behind_filter(rec ? LIVE(rec) : NULL, value);   /* +" + V + " */\n"
    sub(line, line + "    if (type == 906) return gc1_rec_filter(rec, value);   /* +" + V + ": previous position row (gc1_live.c) */\n"
        "    if (type == 909) return gc1_legion_filter(rec ? LIVE(rec) : NULL);   /* +" + V + ": has a Legion ACT (gc1_live.c) */\n")
    line = "    if (*(int16_t *)pair == 900) { add_criterion(query, 900, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + " */\n"
    sub(line, line + "    if (*(int16_t *)pair == 909) { add_criterion(query, 909, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": gc1_live.c */\n")
    line = "    if (crit && crit[0] == 900) return bt17_behind_filter(card, crit[2]);   /* +" + V + " */\n"
    sub(line, line + "    if (crit && crit[0] == 909) return gc1_legion_filter(card);   /* +" + V + ": gc1_live.c */\n")
    line = '#include "gunits.c"      /* +' + V + ': G units in vintage (deck builder, Stride, G guardians on circle 22) */\n'
    sub(line, line + '#include "gc1_live.c"     /* +' + V + ': ours 10.6.198 G filters 906 / 909, action 917 */\n'
        '#include "gpower.c"       /* +' + V + ': ours 10.6.198 event 912 (G-EB01) */\n')
    sub("    approxfix_fight_reset();\n", "    approxfix_fight_reset();\n    gpower_fight_reset();       /* +" + V + ": gpower.c */\n")
    sub("    self_test_bt17();\n    self_test_gbt01();\n",
        "    self_test_bt17();\n    self_test_gbt01();\n    self_test_gpower();         /* +" + V + " */\n    self_test_gc1_live();\n")
    # 10.6.196 / 197: the Legion mate also gets "this unit's attack hits" (24), "... hits a rear-guard" (268), "... hits a
    # vanguard" (14 / 209) and 29 ({i:23} state) from the damage step
    sub("    0x1400d0590};",
        "    0x1400d0590,\n    0x1400d1655};   /* +" + V + " (ours 10.6.196): 268 this unit's attack hits a rear-guard */")
    sub("    {0x1400ce401, 370, DLG_NONE}};",
        "    {0x1400ce401, 370, DLG_NONE},                                                            /* fire_event_list */\n"
        "    {0x1400d175d, 24, DLG_NONE},   /* +" + V + " (ours 10.6.196 / 197): damage step hits */\n"
        "    {0x1400d14d1, 14, DLG_NONE}, {0x1400d1516, 209, DLG_NONE}, {0x1400d1694, 29, DLG_23}};")
    sub("#define DL_ATK_DECL(ret) ((ret) >= 0x1400cdad0 && (ret) < 0x1400ce85c)   /* attack_declared_events */",
        "#define DL_ATK_DECL(ret) (((ret) >= 0x1400cdad0 && (ret) < 0x1400ce85c) || ((ret) >= 0x1400d1350 && (ret) < 0x1400d19dd))"
        "   /* attack_declared_events; +" + V + ": + the damage step 0x1400d1350 */")
    line = "        t_fires9 = 0; LIVE(lrec) = other; fire_hook(0, 150, lrec);\n"
    sub(line, "        t_fires9 = 0; fire_hook(0, 268, lrec);\n"
        '        CHECK(t_fires9 == 1, "v10.6.196: 268 from another call site only once");\n'
        "        CHECK(dl_site_mate(0x1400d175d, 24, leader) == mate && dl_site_mate(0x1400d175d, 307, leader) == NULL &&\n"
        "              dl_attacker_fire(0x1400d1655) && !dl_attacker_fire(0x1400d16d7),\n"
        '              "v10.6.196: 24 / 268 \'this unit\'s attack hits\' go to the mate, 307 / 40 do not");\n'
        "        CHECK(dl_site_mate(0x1400d14d1, 14, leader) == mate && dl_site_mate(0x1400d1516, 209, leader) == mate &&\n"
        "              dl_site_mate(0x1400d14d1, 209, leader) == NULL && DL_ATK_DECL(0x1400d1516) && DL_ATK_DECL(0x1400d14d1) &&\n"
        '              !DL_ATK_DECL(0x1400d19dd), "v10.6.197: 14 / 209 \'this unit\'s attack hits a vanguard\' go to the mate");\n'
        + line)
    # vt45 (user 2026-11-18: "it should work like how steam does the dlc"): a shop row finds its pack by CODE in the supply list
    # and takes that row's tile, so a switched-off set (tester-pack switches) shifts later packs without hiding them
    sub("static int supply_has(uint16_t index, const char *code)\n{\n",
        "static int supply_index(const char *code)   /* +" + V + ": the pack's tile in the supply list, -1 = not installed */\n{\n"
        "    int i, n = table_count(0x90, 0xE);\n"
        "    for (i = 0; i < n; i++) {\n"
        "        const uint8_t *row = (const uint8_t *)table_row(0x90, 0xE, i);\n"
        "        if (row && strncmp((const char *)row, code, 32) == 0) return *(const uint16_t *)(row + 0x20);\n"
        "    }\n    return -1;\n}\n\n"
        "static int supply_has(uint16_t index, const char *code)\n{\n")
    sub("            if (!supply_has(g_extra_shop[i].index, g_extra_shop[i].code)) continue;\n",
        "            int tile = supply_index(g_extra_shop[i].code);   /* +" + V + ": by code (DLC-style sets) */\n"
        "            if (tile < 0) continue;\n")
    sub("            *(uint32_t *)(g_shop_vrow[n] + 0) = g_extra_shop[i].index;\n",
        "            *(uint32_t *)(g_shop_vrow[n] + 0) = (uint32_t)tile;\n")
    sub("            g_shop_extra_index[n] = g_extra_shop[i].index;\n", "            g_shop_extra_index[n] = tile;\n")
    # vt44 (user 2026-11-18: "can we have our speed mod?"): our perf.c (10.6.162: 1 ms timer, no power throttling, exact GPU
    # poll wait); no card rules, so lobbies are unaffected
    line = "static void install_fastfwd(void);"
    sub(line, "static void install_perf(void);          /* +" + V + ", perf.c */\nstatic void self_test_perf(void);\n" + line)
    line = '#include "fastfwd.c"'
    sub(line, line + '\n#include "perf.c"        /* +' + V + ': ours 10.6.162 speed fixes, after fastfwd.c (bigrooms.c rm_near_stub) */')
    line = "    install_fastfwd();"
    sub(line, line + "\n    install_perf();           /* +" + V + ": timer / power throttling / GPU poll wait (perf.c) */")
    sub("    self_test_gc1_live();\n", "    self_test_gc1_live();\n    self_test_perf();\n")
    # vt46 (user 2026-11-18: "fix our DD2-Speed-Watcher.exe to work with everything"): speed.c, F3 1x / 2x / 4x / 5x
    sub("    self_test_perf();\n", "    self_test_perf();\n    self_test_speed();\n")
    line = "static void install_perf(void);          /* +" + V + ", perf.c */"
    sub(line, line + "\nstatic void install_speed(void);         /* +" + V + ", speed.c */\nstatic void self_test_speed(void);")
    line = '#include "perf.c"        /* +' + V + ': ours 10.6.162 speed fixes, after fastfwd.c (bigrooms.c rm_near_stub) */'
    sub(line, line + '\n#include "speed.c"       /* +' + V + ': F3 game speed (needs of_active) */')
    line = "    install_perf();           /* +" + V + ": timer / power throttling / GPU poll wait (perf.c) */"
    sub(line, line + "\n    install_speed();          /* +" + V + ": F3 game speed (speed.c) */")
    # vt48 (ours 10.6.199, user 2026-11-19: G-LD01 / G-FC01 / G-BT03): tleap.c action 914 + filter 905 (G-FC01/008), condition 1076
    # (gc1_live.c, G-FC01/009), event 913 (gbt01.c, G-BT03/016: your RG to your deck by your card; gbt01_history fires it)
    sub("static void gpower_fight_reset(void);\nstatic void self_test_gpower(void);\nstatic void self_test_gc1_live(void);\n",
        "static void gpower_fight_reset(void);\nstatic void self_test_gpower(void);\nstatic void self_test_gc1_live(void);\n"
        "static void tleap_fight_reset(void);   /* +" + V + ": tleap.c */\nstatic void tleap_remember(void);\n"
        "static uint8_t tleap_filter(void *card);\nstatic void self_test_tleap(void);\n"
        "static uint8_t gc1_live_condition(void *ctx, uint16_t kind, int count, uint16_t cmp);   /* +" + V + ": gc1_live.c 1076 */\n")
    line = "    if (kind == 1060) return eb09_condition(ctx, count, cmp);   /* v10.6.95: this unit's critical (eb09.c) */\n"
    sub(line, line + "    if (kind == 1076) return gc1_live_condition(ctx, kind, count, cmp);   /* +" + V + ": heart name in damage (gc1_live.c) */\n")
    line = "    if (ev == 911) return gbt01_dispatch(self, extra);       /* +" + V + ": opponent's RG to their deck by your other card (gbt01.c) */\n"
    sub(line, line + "    if (ev == 913) return (uint8_t)(self && extra && OWNER(self) <= 1 && OWNER(self) == OWNER(extra));   /* +" + V + ": your RG to your deck by your card (gbt01.c) */\n")
    line = "    if (action == 909) { approxfix_mark(a, eff, targets); return NULL; }    /* v10.6.95: turn slot used (approxfix.c) */\n"
    sub(line, line + "    if (action == 914) { tleap_remember(); return NULL; }   /* +" + V + ": Time Leap remembers select 0 (tleap.c) */\n")
    line = "    if (type == 909) return gc1_legion_filter(rec ? LIVE(rec) : NULL);   /* +" + V + ": has a Legion ACT (gc1_live.c) */\n"
    sub(line, line + "    if (type == 905) return tleap_filter(rec ? LIVE(rec) : NULL);   /* +" + V + ": tleap.c */\n")
    line = "    if (*(int16_t *)pair == 909) { add_criterion(query, 909, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": gc1_live.c */\n"
    sub(line, line + "    if (*(int16_t *)pair == 905) { add_criterion(query, 905, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": tleap.c */\n")
    line = "    if (crit && crit[0] == 909) return gc1_legion_filter(card);   /* +" + V + ": gc1_live.c */\n"
    sub(line, line + "    if (crit && crit[0] == 905) return tleap_filter(card);   /* +" + V + ": tleap.c */\n")
    line = '#include "gpower.c"       /* +' + V + ': ours 10.6.198 event 912 (G-EB01) */\n'
    sub(line, line + '#include "tleap.c"        /* +' + V + ': ours 10.6.199 Time Leap action 914 / filter 905 (G-FC01) */\n')
    sub("    gpower_fight_reset();       /* +" + V + ": gpower.c */\n",
        "    gpower_fight_reset();       /* +" + V + ": gpower.c */\n    tleap_fight_reset();        /* +" + V + ": tleap.c */\n")
    sub("    self_test_speed();\n", "    self_test_speed();\n    self_test_tleap();          /* +" + V + " */\n")
    # vt49 (ours 10.6.200, user bug report 2026-11-19): Stride onto a vanguard in Legion (gunits.c, copied whole): a Legion mate
    # that is a heart under a G unit (card flag 0x8000) is not one of "your vanguards"
    line = "    if (!card || !(FC_FLAGS(card) & ATTACHED_FLAG) || !FC_LINKS(card)) return 0;\n    for (i = 0; i < FC_LINKS_N(card) && i < 8; i++)"
    sub(line, line.replace("return 0;\n", "return 0;\n    if (FC_FLAGS(card) & 0x8000) return 0;   /* +" + V
                                      + ": a heart under a G unit (Stride onto Legion, gunits.c) is no vanguard */\n"))
    # vt49: action 948 (gunits.c), the chosen card is the G unit's heart (the hidden Legion-leader row, g_grants.legion_heart_row)
    line = "static void self_test_gunits(void);\nstatic uint8_t gunit_first_face_down(void *card);\n"
    sub(line, line + "static void gu_heart_effect(uint8_t *targets);   /* +" + V + ": gunits.c action 948 */\n")
    line = "    if (action == 902) { facedown_effect(targets); return NULL; }   /* v10.6.122 BT15: Cold Death Dragon (facedown.c) */\n"
    sub(line, "    if (action == 948) { gu_heart_effect(targets); return NULL; }   /* +" + V + ": the chosen card is the G unit's heart (gunits.c) */\n" + line)
    # vt54 / vt55 (2026-11-21, user bug on I: "it dint let me select the heart the mate went in to soul and at the end of the turn
    # i became gr 2"): the Stride's unattach of the old vanguard's attached cards sent the D-Legion mate, already a HEART of the
    # G unit (gunits.c flag 0x8000), to the soul. Ours mainline / engine_g_test have the same fix (vgdd2_engine.c unattach_hook).
    for old, new in [('            uint8_t *mate = *(uint8_t **)(act + 0x278);\n            if (dl_is_mate(mate)) {\n                int i;\n', '            uint8_t *mate = *(uint8_t **)(act + 0x278), *ldr = *(uint8_t **)(act + 0x1A0);\n            if (dl_is_mate(mate) && (FC_FLAGS(mate) & 0x8000)) {\n                /* 2026-11-21 (user bug, 1.8.16-T: "the mate went in to soul and at the end of the turn i became gr 2"): Stride\n                 * onto Legion made the mate a HEART of the G unit (gunits.c gu_lg_hearts, flag 0x8000); the Stride\'s unattach of\n                 * the old vanguard\'s attached cards must leave it: no unlink, no move (state 0 skips both when +0x278 is NULL and\n                 * ends the act). CR 10.27.4: the pair returns as a Legion at end of turn. */\n                *(uint8_t **)(act + 0x278) = NULL;\n                elog("D-Legion mate %u kept: a heart of the G unit (Legion heart mate kept); leader %u heart %d", FC_ID(mate),\n                     ldr ? FC_ID(ldr) : 0, ldr ? (FC_FLAGS(ldr) & 0x8000) != 0 : 0);\n            } else if (dl_is_mate(mate)) {\n                int i;\n'), ('                elog("D-Legion mate %u leaves with its leader: to soul", FC_ID(mate));\n', '                elog("D-Legion mate %u leaves with its leader: to soul; leader %u heart %d", FC_ID(mate), ldr ? FC_ID(ldr) : 0,\n                     ldr ? (FC_FLAGS(ldr) & 0x8000) != 0 : 0);\n'), ('                elog("D-Legion mate %u leaves with its leader: to soul, no call prompt", FC_ID(card));\n', '                if (FC_FLAGS(card) & 0x8000)   /* a heart mate: soul only so no call prompt; unattach_hook keeps it (no move) */\n                    elog("D-Legion mate %u is a heart: no call prompt, kept by the unattach (Legion heart mate kept)", FC_ID(card));\n                else\n                    elog("D-Legion mate %u leaves with its leader: to soul, no call prompt", FC_ID(card));\n'), ('    /* leader leaves: the unattach sends the mate to soul */\n', '    /* 2026-11-21: Stride onto Legion: the mate is a heart (0x8000) -> not unattached, the pair record kept */\n    {\n        DlRecord keep = g_dl_mate[0];\n        uint32_t f0 = FC_FLAGS(mate);\n        memset(act, 0, sizeof act); *(void **)(act + 0x278) = mate; FC_STATUS_N(leader) = 0;\n        FC_FLAGS(mate) |= 0x8000;\n        CHECK(dl_is_mate(mate), "Legion stride: the test mate is a D-Legion mate");\n        unattach_hook(act);\n        CHECK(*(void **)(act + 0x278) == NULL && *(uint16_t *)(act + 0xD42) == 0 && g_dl_mate[0].mate == keep.mate,\n              "Legion stride: a heart mate is not unattached (no move, pair record kept)");\n        FC_FLAGS(mate) = f0; g_dl_mate[0] = keep;\n    }\n    /* leader leaves: the unattach sends the mate to soul */\n')]:
        sub(old, new.replace("2026-11-21 (user bug", "+" + V + " (user bug"))
    # vt50 / vt51 (1.8.16 / 1.8.16-T, user 2026-11-20): the G test engine pieces the shipped sets' rows use (addon_gpieces.py)
    import addon_gpieces
    t, g_used = addon_gpieces.apply(t, V, PROFILE)
    # ours 2026-11-24 (pr04-promos, VINTAGE-PR04): pr04.c action 966 (front-row original power, VZ/001 Blaster Blade Burst) +
    # synthetic history 370 (deck shuffled by your card's effect, PR/0236 Mirkka; written from aibridge.c's shuffle detour, below)
    line = "static void lockleave_on_insert(uint8_t *card, int zone);   /* v10.6.144, from aibridge.c ai_insert_hook */\n"
    sub(line, line + "static void install_pr04(void);           /* +" + V + ": pr04.c action 966, history 370 */\n"
        "static void self_test_pr04(void);\nstatic void pr04_fight_reset(void);\n"
        "static void pr04_on_shuffle(uint8_t *fighter, int zone);   /* +" + V + ": pr04.c, from aibridge.c ai_shuffle_hook */\n"
        "static void *pr04_front_orig_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n")
    line = "    if (action == 909) { approxfix_mark(a, eff, targets); return NULL; }    /* v10.6.95: turn slot used (approxfix.c) */\n"
    sub(line, line + "    if (action == 966) { void *r4 = NULL; GUARDED(\"pr04 front-row original power (966)\", r4 = pr04_front_orig_effect(x, a, b, c, row, eff, targets, addl)); return r4; }   /* +" + V + ": pr04.c (VZ/001) */\n")
    line = '#include "aibridge.c"'
    sub(line, '#include "pr04.c"        /* +' + V + ': ours VINTAGE-PR04 action 966 / history 370 */\n' + line)
    line = "    install_lockleave();"
    sub(line, "    install_pr04();           /* +" + V + ": pr04.c */\n" + line)
    line = "    lockleave_fight_reset();    /* v10.6.144 */\n"
    sub(line, line + "    pr04_fight_reset();         /* +" + V + " */\n")
    line = "    self_test_lockleave();   /* v10.6.144 */\n"
    sub(line, line + "    self_test_pr04();        /* +" + V + " */\n")
    p.write_bytes(t.replace("\n", "\r\n").encode("utf-8"))
    # their approxfix.c is replaced by ours (OUR_FILES); their DZ-BT12.1.5 fix (10.6.152, BT13/048 Gadriel: "this card" that
    # moved for its own cost notes the resolving card) is carried over so their card keeps working
    theirs_af = (src / "approxfix.c").read_bytes().decode("utf-8")
    gadriel = "current_source();" in theirs_af
    for f in OUR_FILES:
        shutil.copyfile(OURS / f, src / f)
    ab = src / "aibridge.c"                  # ours 2026-11-24: their aibridge.c's shuffle detour also feeds pr04.c's history 370
    raw = ab.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    c = raw.replace("\r\n", "\n")
    old = '    if (fighter) GUARDED("ai notes shuffle", ai_on_shuffle(fighter, (int)(int16_t)zone));\n'
    if "pr04_on_shuffle" not in c:
        if c.count(old) != 1:
            raise SystemExit("aibridge.c: the shuffle detour line is gone (pr04.c history 370)")
        c = c.replace(old, old + '    if (fighter) GUARDED("pr04 history 370", pr04_on_shuffle(fighter, (int)(int16_t)zone));   /* +' + V + ': pr04.c */\n')
        ab.write_bytes(c.replace("\n", nl).encode("utf-8"))
    g_taken = addon_gpieces.apply_files(src, V, PROFILE)   # vt50 / vt51: gc1.c (+ the G test copies for Tristen's pack)
    if PROFILE == "tester" and not addon_gpieces.TESTER_ALL_G:   # (until 1.8.25) vt58 = vt55 rebased: the testers keep vt55's gc1.c (engine_g_test's moves with the gfix round, and
        # its gc1.c now needs the G test tleap.c, which only Tristen's profile takes). shortcut: a gfix piece the testers' sets need
        # is pinned here by copying a newer, profile-checked gc1.c; upgrade when the next testers' set batch is chosen
        pinned = HERE.parents[1] / "output" / "addon" / "engine_vt55" / "src" / "gc1.c"
        if not pinned.exists():
            raise SystemExit(f"testers' gc1.c pin missing: {pinned}")
        shutil.copyfile(pinned, src / "gc1.c")
        g_taken["gc1.c"] = "pinned to engine_vt55/src/gc1.c (G test source sha1 009362a92921)"
    egalt_files(src, V)            # ours 2026-11-25: egalt.c wired + their skins.c reads the moved accessory lists
    author_calls_in_ours(src, V)   # vt57 / vt58: their DZ-BT12.2.x calls into the files of ours copied over theirs
    kw_gate(src, V)                # ours 2026-11-26: the Super keyword marks 46-99 / 200-255 active (his ms3_kw_active)
    if TRISTEN:
        gguard_green(src, V)   # vt67 (user 2026-11-23): G guard from the G zone, green border (testers keep the button)
    (src / "gpieces.txt").write_text(f"{V} profile {PROFILE}\n" + "".join(f"piece: {n}: {c}\n" for n, c in g_used)
                                     + "".join(f"file: {f} sha1 {h}\n" for f, h in g_taken.items()), encoding="utf-8")
    if gadriel:
        af = src / "approxfix.c"
        c = af.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in c else "\n"
        c = c.replace("\r\n", "\n")
        old = "            g_af_slot[player][slot].card = n > 0 && d ? d[0] : NULL;\n"
        if c.count(old) != 1 or "current_source()" in c:
            raise SystemExit("our approxfix.c changed: Gadriel anchor found %dx (or it has their fix already)" % c.count(old))
        c = c.replace(old, old +
            "            /* +" + V + ": the author's v10.6.152 (BT13/048 Gadriel): \"this card\" / \"this unit\" that moved for this\n"
            "             * ability's own cost is not found; note the resolving ability's own card instead. */\n"
            "            if (!g_af_slot[player][slot].card && eff &&\n"
            "                (*(const uint16_t *)(eff + 0x42) == 0x23 || *(const uint16_t *)(eff + 0x42) == 0x21))\n"
            "                g_af_slot[player][slot].card = current_source();\n")
        af.write_bytes(c.replace("\n", nl).encode("utf-8"))
    # BT16/006 Knuckle Buster (our v10.6.138): their status-513 attack-list hook also serves the unit noted in approxfix.c's slot 3
    e3 = src / "dzbt11_e3.c"
    c = e3.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in c else "\n"
    old = "    if (me > 1 || !b3_has_part(attacker, B3_PART_SUPERBIA)) return;"
    if c.replace("\r\n", "\n").count(old) != 1:
        raise SystemExit("author engine changed: dzbt11_e3.c attack-list anchor not found")
    new = ("    if (me > 1 || !(b3_has_part(attacker, B3_PART_SUPERBIA) || approxfix_multibattle(attacker))) return;   /* +" + V +
           ": Knuckle Buster (approxfix.c) */")
    e3.write_bytes(c.replace("\r\n", "\n").replace(old, new).replace("\n", nl).encode("utf-8"))
    # a deleted vanguard is face down but public (our v10.6.131): their privhands.c owns the card_visible_to detour
    ph = src / "privhands.c"
    c = ph.read_bytes().decode("utf-8")
    old = "static uint8_t ph_vis_hook(int16_t viewer, uint8_t *card)\n{\n    __try {\n"
    nl = "\r\n" if "\r\n" in c else "\n"
    if c.replace("\r\n", "\n").count(old) != 1:
        raise SystemExit("author engine changed: privhands.c ph_vis_hook anchor not found")
    new = ("static int delete_noted(const void *card);   /* +" + V + ": delete.c */\n" + old +
           "        if (delete_noted(card)) return 1;   /* +" + V + ": a deleted vanguard can be looked at */\n")
    ph.write_bytes(c.replace("\r\n", "\n").replace(old, new).replace("\n", nl).encode("utf-8"))
    # vt31 Buddyfight, the same lines as ours: sealed.c (10.6.169) no Energy Generator for a deck whose own nation token row has
    # a ride-deck crest; dzbt11_e2.c (10.6.178) action 927 "only order X this turn" in the play check
    for name, old, new, head in (
            ("sealed.c", "            sl_tok_choose(deck);\n            on = g_sl_tok_ready;\n",
             "            sl_tok_choose(deck);\n            on = g_sl_tok_ready;\n"
             "        } else if (deck && bf_tok_choose(deck)) {\n"
             "            on = 1;                         /* +" + V + ": own nation row has a ride-deck crest: no Energy Generator */\n",
             "static int bf_tok_choose(const uint8_t *d);   /* +" + V + " buddyfight.c */\n"),
            ("dzbt11_e2.c", "card)) r = 0);   /* COLLAB MK: status 550 */\n",
             "card)) r = 0);   /* COLLAB MK: status 550 */\n"
             "    if (r && card) GUARDED(\"Buddyfight play check\", if (bf_play_blocked(card)) r = 0);   /* +" + V + ": action 927 */\n",
             "")):
        f = src / name
        c = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in c else "\n"
        c = c.replace("\r\n", "\n")
        if c.count(old) != 1:
            raise SystemExit(f"author engine changed: {name} anchor found {c.count(old)}x")
        f.write_bytes((head + c.replace(old, new)).replace("\n", nl).encode("utf-8"))
    # cpuversion.c: no ModLoader runtime on the author's install -> the add-on's list next to the game exe
    cv = src / "cpuversion.c"
    c = cv.read_bytes().decode("utf-8")
    old = '    if (fopen_s(&f, path, "rb") != 0 || !f) return;\n'
    nl = "\r\n" if "\r\n" in c else "\n"
    if c.replace("\r\n", "\n").count(old) != 1:
        raise SystemExit("cpuversion.c changed: cv_load anchor not found")
    new = ('    if (fopen_s(&f, path, "rb") != 0 || !f) {   /* +' + V + ': the tester add-on writes the list next to the game exe */\n'
           '        f = NULL;\n'
           '        slash[1] = 0;\n'
           '        strcat_s(path, MAX_PATH, "vgdd2_cpu_versions.tsv");\n'
           '        if (fopen_s(&f, path, "rb") != 0 || !f) return;\n'
           '    }\n')
    cv.write_bytes(c.replace("\r\n", "\n").replace(old, new).replace("\n", nl).encode("utf-8"))
    # vt52 / vt53 (2026-11-20 tester report: Cray Elementals missing from One Clan builders) had our own clanfmt.c hunk; vt57 / vt58:
    # their v10.6.159 has the same rule (CF_EVERY_CLAN = clans 2..31 for clan 1, CR 2.2.4), so theirs is used (author first)
    if "if (c == CF_CRAY) return CF_EVERY_CLAN;" not in (src / "clanfmt.c").read_text(encoding="utf-8"):
        raise SystemExit("clanfmt.c: their v10.6.159 Cray Elemental rule is gone: put our vt52 hunk back")
    # vt34 (user 2026-11-16: "add what version of the tester pack it is next to (dd2fan)"): the window title only; the lobby tag
    # in the exe stays the author's. Set on the window's own thread (its wrapped window procedure), once.
    df = src / "deckfilter.c"
    raw = df.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    d = raw.replace("\r\n", "\n")
    old = "    int swallow = 0;\n    __try { swallow = df_on_message(msg, wp, lp); }"
    if d.count(old) != 1:
        raise SystemExit("deckfilter.c changed: df_wndproc anchor not found")
    d = d.replace(old, "    static int titled;   /* +" + V + ": the tester add-on's version after the lobby tag in the title */\n"
                  "    int swallow = 0;\n"
                  "    if (!titled && msg != WM_SETTEXT && msg != WM_GETTEXT) {\n"
                  "        wchar_t title[256];\n"
                  "        titled = 1;\n"
                  "        if (GetWindowTextW(h, title, 200) > 0 && !wcsstr(title, L\"Tester add-on\")) {\n"
                  "            wcscat_s(title, 256, L\" Tester add-on " + TESTER_VERSION + "\");\n"
                  "            SetWindowTextW(h, title);\n"
                  "        }\n"
                  "    }\n"
                  "    __try { swallow = df_on_message(msg, wp, lp); }")
    df.write_bytes(d.replace("\n", nl).encode("utf-8"))
    # vt37 / vt38 (First check! line 141, voice base for fighters 58+) are in their DZ-BT12.1.4 engine (10.6.148 = our PR 13);
    # collabnat.c is wired by them too (10.6.147 = our PR 12): OUR_FILES copies ours over theirs (Buddyfight showcase cards)
    return theirs


# bug-desk 2026-11-26 (user: "I could not get Rescue to work"): the game's ability-active test 0x140319200 answers "never" for
# a header keyword above 34; his monstrike_e3.c ms3_kw_active (vf20's tail jump 0x1400b048d) opens 45 only. Our imported Super
# rows keep their keyword marks (Rescue 56, Blaze 53, Unite 59, Wave 50, ... and our state markers 201-203) and hold the
# text's own condition in their steps (notes/bugs/rescue_20261126.md, keyword audit), so they are tested as keyword 0.
KW_OPEN = ((46, 99), (200, 255))


def kw_gate(src: Path, V):
    ms = src / "monstrike_e3.c"
    c = ms.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in c else "\n"
    c = c.replace("\r\n", "\n")
    cond = " || ".join(f"(kw >= {a} && kw <= {b})" for a, b in KW_OPEN)
    for old, new in (
        ("    if (kw == MS3_KW_STRIKE_SHOT) kw = 0;                  /* no condition of its own: active as keyword 0 */\n",
         f"    if ({cond}) kw = 0;   /* +{V}: the Super keyword marks (Rescue 56 ...): their condition is in the steps */\n"),
        ('        CHECK(ms3_kw_active(0, ab, row) == 0 && t_ms3_kw_seen == 43, "v10.6.198: keyword 43 (text-only [Pick-up Gacha] row) unchanged");\n',
         '        *(uint16_t *)(row + 0x18) = 56; t_ms3_kw_seen = 99;   /* +' + V + ' */\n'
         '        CHECK(ms3_kw_active(1, ab, row) == 1 && t_ms3_kw_seen == 0, "+' + V + ': keyword 56 (Rescue) is tested as keyword 0");\n'
         '        *(uint16_t *)(row + 0x18) = 100; t_ms3_kw_seen = 99;   /* +' + V + ' */\n'
         '        CHECK(ms3_kw_active(0, ab, row) == 0 && t_ms3_kw_seen == 100, "+' + V + ': keyword 100 (outside our ranges) unchanged");\n')):
        if c.count(old) != 1:
            raise SystemExit(f"author engine changed: monstrike_e3.c anchor not found: {old.strip()[:70]!r}")
        c = c.replace(old, old + new)
    ms.write_bytes(c.replace("\n", nl).encode("utf-8"))


def his_keywords_in_our_ranges(package: Path):
    """Author first: our hunk would open a keyword of HIS without its gate. Fail when a card of his package uses one."""
    import re
    hits = []
    for f in sorted((package / "data" / "cards").glob("*.json")):
        for k in {int(x) for x in re.findall(r'"keyword"\s*:\s*(\d+)', f.read_text(encoding="utf-8-sig", errors="replace"))}:
            if any(a <= k <= b for a, b in KW_OPEN):
                hits.append(f"{f.name}: keyword {k}")
    if hits:
        raise SystemExit("author's package uses a header keyword in our open ranges "
                         f"{KW_OPEN} (make_addon_engine.kw_gate would open it without its gate):\n  " + "\n  ".join(hits))


def gguard_green(src: Path, V):
    """vt67 (Tristen, user 2026-11-23 "make it glow green"): gunits.c's G guard by pick (DD2_GGUARD_PICK: the G zone glows in your
    guard step; choose the G zone or press G, pick a G guardian, pay the cost) and his effcolor.c with our "G guard green" palette
    (rows 186-189 -> frames 9002 / 9012, written into the archive by the add-on's effcolor.py at install; without them the game's
    blue border shows). Each anchor must be there once."""
    import re
    e = src / "vgdd2_engine.c"
    t = e.read_bytes().decode("utf-8")
    if "#define DD2_GGUARD_PICK" not in t:
        e.write_bytes(("#define DD2_GGUARD_PICK 1   /* +" + V + ": G guard from the G zone (gunits.c), Tristen's pack */\r\n" + t).encode("utf-8"))
    f = src / "effcolor.c"
    raw = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    c = raw.replace("\r\n", "\n")
    if "G guard green" in c:
        return

    def sub(old, new):
        nonlocal c
        if c.count(old) != 1:
            raise SystemExit(f"effcolor.c: anchor found {c.count(old)}x: {old[:70]!r}")
        c = c.replace(old, new)
    pal = re.search(r"static const EcPalette g_ec_palettes\[\] = \{\n[^\n]*\n", c) or re.search(r"g_ec_palettes\[\] = \{\n[^\n]*\n", c)
    if not pal:
        raise SystemExit("effcolor.c: the palette table is gone")
    rows = ("/* +" + V + ": G guard by pick (gunits.c DD2_GGUARD_PICK): the usable border of a card in the G zone (place 0x12) in green\n"
            "   (effcolor.py JOBS frame 9002 / 9012, copies of the red frames with the green of eff_fight_skill_0003) */\n"
            "static const EcRow g_ec_gz_rows[] = {\n"
            "    {186, \"effect/prefab/fight/eff_fight_frame_9002.lcprefab\"}, {187, \"effect/prefab/fight/eff_fight_frame_9002.lcprefab\"},\n"
            "    {188, \"effect/prefab/fight/eff_fight_frame_9012.lcprefab\"}, {189, \"effect/prefab/fight/eff_fight_frame_9012.lcprefab\"},\n"
            "};\n#define EC_PAL_GZONE 1\n#define EC_PLACE_GZONE 0x12\n")
    start = c.rfind("\n", 0, pal.start()) + 1
    c = c[:start] + rows + c[start:pal.end()] + \
        '    {"G guard green", g_ec_gz_rows, (int)(sizeof g_ec_gz_rows / sizeof g_ec_gz_rows[0])},\n' + c[pal.end():]
    sub("    __try { p = ec_palette_of_id(FC_ID(card)); } __except (EXCEPTION_EXECUTE_HANDLER) { p = -1; }\n",
        "    __try {\n        p = ec_palette_of_id(FC_ID(card));\n"
        "        if (p < 0 && *(uint16_t *)(card + 0x20) == EC_PLACE_GZONE) p = EC_PAL_GZONE;   /* +" + V + ": live card +0x20 = place */\n"
        "    } __except (EXCEPTION_EXECUTE_HANDLER) { p = -1; }\n")
    sub("    ec_border_set_orig(mgr, card, on);\n",
        "    (ec_border_set_orig ? ec_border_set_orig : (EcBorderSetFn)RVA(EC_BORDER_SET))(mgr, card, on);   /* +" + V + ": gunits.c calls it too */\n")
    f.write_bytes(c.replace("\n", nl).encode("utf-8"))


def egalt_files(src: Path, V):
    """egalt.c (ours 2026-11-25): CHANGE ACCESSORIES lists move from +0x4390 to +0x8fd0 (10 lists) for the Energy Generator /
    Tokens tabs. Their skins.c reads the Fighter list there, so it reads g_acc_list_base instead (egalt.c sets it)."""
    LF, CRLF = chr(10), chr(13) + chr(10)
    def edit(name, pairs):
        f = src / name
        raw = f.read_bytes().decode("utf-8")
        nl = CRLF if CRLF in raw else LF
        c = raw.replace(CRLF, LF)
        for old, new in pairs:
            if c.count(old) != 1:
                raise SystemExit(f"egalt: {name}: anchor not found once: {old[:60]!r}")
            c = c.replace(old, new, 1)
        f.write_bytes(c.replace(LF, nl).encode("utf-8"))
    edit("skins.c", [
        ("#define SK_ACC_INIT      0x1401c7c20ull" + LF,
         "#define SK_ACC_INIT      0x1401c7c20ull" + LF +
         "static int g_acc_list_base = 0x4390;   /* +" + V + ": egalt.c moves the category lists to +0x8fd0 */" + LF),
        ("e = s + 0x4390 + (size_t)k * 0x28;", "e = s + g_acc_list_base + (size_t)k * 0x28;"),
        ("uint8_t *e = self + 0x4390 + SK_ACC_FIGHTER * 0x28;", "uint8_t *e = self + g_acc_list_base + SK_ACC_FIGHTER * 0x28;"),
        ("uint8_t *s = (uint8_t *)calloc(1, 0x9000), *list", "uint8_t *s = (uint8_t *)calloc(1, 0x9200), *list"),
        ("uint8_t *e = s + 0x4390 + 7 * 0x28;", "uint8_t *e = s + g_acc_list_base + 7 * 0x28;")])
    edit("vgdd2_engine.c", [
        ("static void install_buddyfight(void);" + LF,
         "static void install_buddyfight(void);" + LF + "static void install_egalt(void);   /* +" + V + ": egalt.c */" + LF +
         "static void self_test_egalt(void);" + LF + "static void install_csleeve(void);   /* +" + V + ": csleeve.c */" + LF +
         "static void self_test_csleeve(void);" + LF),
        ('#include "abilitypool.c"' + LF, '#include "abilitypool.c"' + LF + '#include "egalt.c"   /* +' + V + ': Energy Generator / Tokens tabs */' + LF +
         '#include "csleeve.c"   /* +' + V + ': custom sleeve pictures */' + LF),
        ("    install_abilitypool();" + LF, "    install_abilitypool();" + LF + "    install_egalt();          /* +" + V + ": egalt.c, after sealed.c's token readers */" + LF +
         "    install_csleeve();        /* +" + V + ": csleeve.c, after egalt.c and skins.c */" + LF),
        ("    self_test_abilitypool();" + LF, "    self_test_abilitypool();" + LF + "    self_test_egalt();" + LF + "    self_test_csleeve();" + LF)])


def author_calls_in_ours(src: Path, V):
    """vt57 / vt58 (donor DZ-BT12.2.3 = their v10.6.175): our whole-file copies (OUR_FILES, the G test copies) lack the calls their
    DZ-BT12.2.x files make into their new pieces; without them those pieces are silently cut (their self test cannot see it):
    replay.c bl_frame_watchdog / bl_on_message (battlelog.c, v10.6.158 / 163) + nb_on_message (nationbar.c, v10.6.175),
    nounlock.c bang_e3_unlock_act (BanG Dream E3 action 721), dzbt11_e4.c g_x4_order_keep_extra (musicrc.c, v10.6.153: a music
    on its back-centre RC stays). Each anchor must be there once; a line that is already there (their own file) is left."""
    def put(name, old, new, marker):
        f = src / name
        raw = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        c = raw.replace("\r\n", "\n")
        if marker in c:
            return
        if c.count(old) != 1:
            raise SystemExit(f"{name}: anchor for {marker!r} found {c.count(old)}x: {old[:70]!r}")
        f.write_bytes(c.replace(old, new).replace("\n", nl).encode("utf-8"))
    put("replay.c", "    int32_t *steps;\n    int k = 1;\n    rp_loop_app = (uint8_t *)r->rdi;\n",
        "    int32_t *steps;\n    bl_frame_watchdog();   /* +" + V + ": their v10.6.163 battlelog.c (the pad's input lock never outlives the panel) */\n"
        "    int k = 1;\n    rp_loop_app = (uint8_t *)r->rdi;\n", "bl_frame_watchdog();")
    f6 = "    if (msg == WM_KEYDOWN && wp == VK_F6 && GetForegroundWindow() == df_hwnd && sc_on_key(wp, lp)) return 1;"
    c = (src / "replay.c").read_text(encoding="utf-8")
    line = next((ln for ln in c.splitlines() if ln.startswith(f6)), None)
    if line is None:
        raise SystemExit("replay.c: the F6 scenario key line is gone (anchor for bl_on_message / nb_on_message)")
    put("replay.c", line + "\n", line + "\n"
        "    if (bl_on_message(msg, wp, lp)) return 1;   /* +" + V + ": their v10.6.158 battlelog.c: the BATTLE LOG panel */\n"
        "    if (nb_on_message(msg, wp, lp)) return 1;   /* +" + V + ": their v10.6.175 nationbar.c: the nation row's scroll bar */\n",
        "bl_on_message(msg")
    put("nounlock.c", "    return unlock_act_orig(act);\n",
        "    return bang_e3_unlock_act(act, unlock_act_orig);   /* +" + V + ": their BanG Dream E3 (action 721) */\n",
        "bang_e3_unlock_act(act")
    put("dzbt11_e4.c", "static long g_x4_arms_logs, g_x4_order_logs;\n",
        "static long g_x4_arms_logs, g_x4_order_logs;\n"
        "static int (*g_x4_order_keep_extra)(uint8_t *rec);   /* +" + V + ": their v10.6.153 musicrc.c */\n", "(*g_x4_order_keep_extra)")
    if (src / "accel.c").exists():   # their v10.6.181 (DZ-BT12.2.6): accel.c's fight-setup call in replay.c
        put("replay.c", "        if (sc) sc_setup_end(g, r);\n",
            "        if (sc) sc_setup_end(g, r);\n        ac_fight_setup_end(g, r);              /* +" + V + ": their v10.6.181 accel.c */\n",
            "ac_fight_setup_end(g, r);")
    if "vf_deck_v(" in (src / "vfmt.c").read_text(encoding="utf-8", errors="replace") if (src / "vfmt.c").exists() else False:
        # their v10.6.204 (DZ-BT12.3.1): a V SERIES deck gets its Imaginary Gift tokens too (exfmt.c token step)
        put("exfmt.c", '    GUARDED("extreme: tokens", ext = ex_rec_extreme(d));\n',
            '    GUARDED("extreme: tokens", ext = ex_rec_extreme(d) ? 1 : vf_deck_v(d) ? 2 : 0);   /* +' + V + ': their v10.6.204 */\n',
            "vf_deck_v(d) ? 2 : 0")
        put("exfmt.c", '        elog("extreme: tokens for an Extreme deck (%u)", n);\n',
            '        elog("extreme: tokens for %s deck (%u)", ext == 2 ? "a V SERIES" : "an Extreme", n);\n', "a V SERIES\" : \"an Extreme")
    if (src / "stuckmotion.c").exists():   # their v10.6.189 (DZ-BT12.2.8): the paused-slide fix runs from replay.c's game loop
        line = "    fw_frame((uint8_t *)r->rdi);                /* v10.6.40 freeze recorder: a frame went by (freezewatch.c) */\n"
        put("replay.c", line,
            line + "    GUARDED(\"stuck slides\", sm_frame());        /* +" + V + ": their v10.6.189 stuckmotion.c */\n", "sm_frame());")
    if (src / "vfmt.c").exists():    # their v10.6.180 (DZ-BT12.2.6): V SERIES rooms next to EXTREME in exfmt.c
        put("exfmt.c", '#define EX_LOBBY_KEY    "dd2fan_extreme"\n',
            '#define EX_LOBBY_KEY    "dd2fan_extreme"\n#define VF_LOBBY_KEY_EX "dd2fan_vseries"    /* +' + V + ': their v10.6.180 vfmt.c */\n',
            "VF_LOBBY_KEY_EX")
        put("exfmt.c", "(g_cf_edit && ed == g_cf_edit)) return;\n",
            "(g_cf_edit && ed == g_cf_edit) || (g_vf_edit && ed == g_vf_edit)) return;\n", "(g_vf_edit && ed == g_vf_edit)")
        put("exfmt.c", "    int want = g_ex_room_hold >= 0 ? g_ex_room_hold : g_ex_pick ? 1 : 0;   /* v10.6.97: held while the room settings window is open */\n",
            "    int want = g_ex_room_hold >= 0 ? g_ex_room_hold : g_ex_pick;   /* v10.6.97; their v10.6.180: 1 EXTREME / 2 V SERIES */\n",
            "g_ex_room_hold : g_ex_pick;")
        put("exfmt.c", '    if (ex_set_lobby(mm, lobby, EX_LOBBY_KEY, want ? "1" : "0"))\n'
            '        elog("extreme: this room is %s (lobby key %s = %d)", want ? "EXTREME" : "not EXTREME", EX_LOBBY_KEY, want);\n',
            '    if (ex_set_lobby(mm, lobby, EX_LOBBY_KEY, want == 1 ? "1" : "0") &&\n'
            '        ex_set_lobby(mm, lobby, VF_LOBBY_KEY_EX, want == VF_PICK ? "1" : "0"))\n'
            '        elog("extreme: this room is %s (lobby keys %s / %s = %d / %d)", want == 1 ? "EXTREME" : want == VF_PICK ? "V SERIES" :\n'
            '             "neither EXTREME nor V SERIES", EX_LOBBY_KEY, VF_LOBBY_KEY_EX, want == 1, want == VF_PICK);\n',
            "VF_LOBBY_KEY_EX, want == VF_PICK ?")
        put("exfmt.c", '*(int32_t *)(frame + 0x80 - 0x79 + 0xC) == 6, "v10.6.77 extreme: the room popup\'s cursor on EXTREME");\n',
            '*(int32_t *)(frame + 0x80 - 0x79 + 0xC) == (g_vf_room_ok ? 7 : 6),\n'
            '                  "v10.6.77 extreme: the room popup\'s cursor on EXTREME (their v10.6.180: V SERIES after it)");\n',
            "(g_vf_room_ok ? 7 : 6)")
    c = (src / "dzbt11_e4.c").read_text(encoding="utf-8")
    keep = "        if (!keep && g_x4_order_keep_extra && g_x4_order_keep_extra(rec)) keep = 1;"
    if keep not in c:
        old = "            if (g_x4_order_logs++ < 40) elog(\"order card %u stays: it is an originalDress of card %u\", FC_ID(card), FC_ID(x4_rc_outer(card)));\n        }\n"
        put("dzbt11_e4.c", old, old + keep + "   /* +" + V + ": their v10.6.153 musicrc.c */\n", keep)


def fan_hunks(t, V):
    """Fan fighters 47-99 / 110-199 (our v10.6.148) into an author vgdd2_engine.c text: one slot each, the number in range,
    no slot in the 58-entry menu voice table, a missing fighter drawn as character 1. Shared with make_upstream_fighters.py."""
    def sub(old, new):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit(f"author engine changed, anchor not found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)
    sub("#define FAN_MAX 11\n", f"#define FAN_LAST {FAN_LAST}                        /* +{V}: fighters 58-62 + the fighter pack (our v10.6.148) */\n"
        "#define FAN_MAX 160\n#define FAN_NUMBER_OK(n) ((n) >= 47 && (n) <= FAN_LAST && !((n) >= 100 && (n) <= 109))\n")
    sub('fan_merge("# test\\r\\n57 46\\r\\n99 1\\r\\n', 'fan_merge("# test\\r\\n57 46\\r\\n100 1\\r\\n')   # 99 is a fighter now: 100 = story
    sub("        if (n >= 47 && n <= 57) {", "        if (FAN_NUMBER_OK(n)) {   /* +" + V + ": 100-109 are story characters */")
    sub("        int id = g_fans[i].id;\n",
        "        int id = g_fans[i].id;\n"
        "        if (id >= 58) { if (id + 1 > top) top = id + 1; continue; }   /* +" + V + ": past the 58-slot table */\n")
    sub("*(uint32_t *)(count + 2) >= 47 && *(uint32_t *)(count + 2) <= 58) {",
        "*(uint32_t *)(count + 2) >= 47 && *(uint32_t *)(count + 2) <= FAN_LAST + 1) {   /* +" + V + " */")
    # vt26: a save shared with our bigger game (navigator 96) made Fighter's Note load ui/adv/chf/96: missing file -> crash
    sub("static uint8_t chara_paths_hook(int id, int kind, char *out)\n{\n",
        "static uint8_t chara_paths_hook(int id, int kind, char *out)\n{\n"
        "    if (id > 46 && !fan_char(id)) id = 1;   /* +" + V + ": a fighter this game lacks: character 1 stands in */\n")
    return t


FAN_FILES = ("navlimit.c", "voicegroups.c")   # navigator lists past 58 entries; always-loaded voice groups 116-127 (vt27)


def fan_files(src: Path, V):
    """navpic.c's range raised to FAN_LAST (each file keeps its line endings) and our FAN_FILES copied in."""
    nav = src / "navpic.c"
    raw = nav.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    n = raw.replace("\r\n", "\n")
    old = "    if (v <= 57 && nav_is_picture(sheet, NAV_FAN_SPRITE + v - 47)) {"
    if n.count(old) != 1:
        raise SystemExit("author engine changed: navpic.c anchor not found")
    n = n.replace(old, "    if (v <= FAN_LAST && nav_is_picture(sheet, NAV_FAN_SPRITE + v - 47)) {   /* +" + V + ": fan fighters past 57 */")
    old = "        if (!(g_nav_logged & (1u << (v - 32)))) {"     # its log mask holds 32-63: past 63 the shift is undefined
    if n.count(old) != 1:
        raise SystemExit("author engine changed: navpic.c log anchor not found")
    n = n.replace(old, "        if (v < 64 && !(g_nav_logged & (1u << (v - 32)))) {   /* +" + V + ": the mask holds 32-63 */")
    nav.write_bytes(n.replace("\n", nl).encode("utf-8"))
    for f in FAN_FILES:
        shutil.copyfile(OURS / f, src / f)


def skins_hunks(t, V):
    """skins.c (our v10.6.151-160) into an author vgdd2_engine.c text: fan layout as the outfit's character (fan_char_drawn), voice
    moments (fight_voice_hook), outfit-only characters off the deck Fighter list (acc_unlock_hook), include / install / self test.
    Shared with make_upstream_skins.py (the author's repo), so every anchor is one their own engine has."""
    def sub(old, new):
        nonlocal t
        if t.count(old) != 1:
            raise SystemExit(f"author engine changed, anchor not found {t.count(old)}x: {old[:80]!r}")
        t = t.replace(old, new)
    sub('#include "replay.c"', '#include "skins.c"        /* +' + V + ': fighter outfits */\n#include "replay.c"')
    sub("/* Table mid hooks: the index register holds the character; fan characters get slot 0. */\n"
        "static void fan_float_slot(Regs *r, uint64_t *reg, size_t field)\n{\n    const FanChar *c = fan_char((int32_t)*reg);\n",
        "/* Table mid hooks: the index register holds the character; fan characters get slot 0. +" + V + ": a fighter in another\n"
        "   outfit is laid out like that outfit's character (skins.c) */\n"
        "static int sk_dressed(int character);\nstatic void install_skins(void);\nstatic void self_test_skins(void);\n"
        "static const FanChar *fan_char_drawn(int64_t id)\n{\n    const FanChar *c = fan_char(sk_dressed((int)id));\n    return c ? c : fan_char(id);\n}\n"
        "static void fan_float_slot(Regs *r, uint64_t *reg, size_t field)\n{\n    const FanChar *c = fan_char_drawn((int32_t)*reg);\n")
    sub("static void fan_pair_slot(uint64_t *reg, size_t field, uint8_t *table)\n{\n    const FanChar *c = fan_char((int32_t)*reg);\n",
        "static void fan_pair_slot(uint64_t *reg, size_t field, uint8_t *table)\n{\n    const FanChar *c = fan_char_drawn((int32_t)*reg);\n")
    sub("    const FanChar *c = fan_char((int32_t)r->r8);\n", "    const FanChar *c = fan_char_drawn((int32_t)r->r8);\n")
    sub("static int32_t fight_voice_hook(int chara, int line, uint8_t alt)\n{\n    const FanChar *c = fan_char(chara);\n",
        "static int sk_voice_line(int chara, int index);   /* +" + V + ", skins.c: voice moments, 2nd / 3rd drive check line */\n"
        "static volatile int sk_saying;\n"
        "static int32_t fight_voice_hook(int chara, int line, uint8_t alt)\n{\n    const FanChar *c = fan_char(chara);\n"
        "    if (!c && sk_saying) return -1;\n"
        "    if (c && line >= 0) GUARDED(\"fan voice moment\", line = sk_voice_line(chara, line));\n")
    sub("static uint8_t acc_unlock_hook(void *self, int kind, int index)\n{\n",
        "static int sk_hidden(int character);         /* +" + V + ", skins.c: a character that is only another fighter's outfit */\n"
        "static uint8_t acc_unlock_hook(void *self, int kind, int index)\n{\n    if (kind == 7 && sk_hidden(index)) return 0;\n")
    sub("    install_replay();", "    install_skins();         /* +" + V + ": fighter outfits (skins.c) */\n    install_replay();")
    sub("    install();\n    CHECK(cond_orig && circle_orig && resolve_orig, \"v1 hooks installed\");\n",
        "    install();\n    sk_chara_of = NULL;                         /* +" + V + ": tests never reach the game's fight_say */\n"
        "    CHECK(cond_orig && circle_orig && resolve_orig, \"v1 hooks installed\");\n"
        "    self_test_skins();                          /* +" + V + " */\n")
    return t


def skins_file(src: Path, V):
    """Our skins.c copied into src with no ModLoader: the outfit list and the player's choices next to the game exe (the tester
    add-on's installer writes vgdd2_skins.tsv; sk_save fails without a modloader folder: F7 would switch but never remember)."""
    c = (OURS / "skins.c").read_bytes().decode("utf-8")
    for old, new, count in (('"modloader\\\\cache\\\\runtime\\\\skins.tsv"', '"vgdd2_skins.tsv"', 1),
                            ('"modloader\\\\skins.txt"', '"vgdd2_skins.txt"', 2)):     # install_skins reads, sk_save writes
        if c.count(old) != count:
            raise SystemExit(f"skins.c changed: {old} found {c.count(old)}x")
        c = c.replace(old, new)
    (src / "skins.c").write_bytes(c.encode("utf-8"))
    return src / "skins.c"


def build(src: Path, out: Path):
    vswhere = Path(r"C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe")
    vs = subprocess.run([str(vswhere), "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                         "-property", "installationPath"], capture_output=True, text=True).stdout.strip()
    vcvars = Path(vs) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
    cmd = (f'call "{vcvars}" >nul 2>&1 && cl.exe /nologo /LD /O2 /W4 /MT /GS /Fo:"{out}\\\\" /Fe:"{out}\\dinput8.dll" '
           f'vgdd2_engine.c /link /DEF:dinput8.def /NOLOGO /Brepro')
    # g-engine's gc1_kw_active (engine_g_test) sits on the same tail jump as his ms3_kw_active and installs first: the add-on
    # must never compile it (bug-desk 2026-11-26)
    if "GC1_KW_GATE" in cmd or any("#define GC1_KW_GATE" in f.read_text(encoding="utf-8", errors="replace")
                                     for f in src.glob("*.[ch]")):
        raise SystemExit("GC1_KW_GATE is set for the add-on engine: gc1_kw_active would take his ms3_kw_active's jump")
    r = subprocess.run(f'cmd /d /s /c "{cmd}"', cwd=src, capture_output=True, text=True)
    text = (r.stdout or "") + (r.stderr or "")
    errors = [line for line in text.splitlines() if " error " in line or "fatal error" in line]
    if r.returncode or errors:
        raise SystemExit("engine build failed:\n" + "\n".join(errors or text.splitlines()[-20:]))
    warnings = [line for line in text.splitlines() if "warning" in line and any(f in line for f in OUR_FILES + FAN_FILES)]
    for line in warnings:
        print(line)


def main():
    package, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    his_keywords_in_our_ranges(package)
    out.mkdir(parents=True, exist_ok=True)
    src = out / "src"
    if src.exists():
        shutil.rmtree(src)
    shutil.copytree(package / "source" / "engine", src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    if (src / "bigrooms.c").exists() and not (src / "bigrooms_sites.h").exists():
        # DZ-LBT02.3.2's package left out this generated header: theirs from the upstream commit of that release
        import subprocess
        repo = Path(__file__).resolve().parents[2] / "authors_repo" / "VGDD2-Fan-Mod"
        (src / "bigrooms_sites.h").write_bytes(subprocess.run(["git", "show", "29e8b4c:engine/bigrooms_sites.h"], cwd=repo,
                                                              capture_output=True, check=True).stdout)
    theirs = patch(src)
    build(src, out)
    for f in out.glob("*.obj"):
        f.unlink()
    print(f"add-on engine {theirs}+{ADDON_VERSION} -> {out / 'dinput8.dll'}")


if __name__ == "__main__":
    main()
