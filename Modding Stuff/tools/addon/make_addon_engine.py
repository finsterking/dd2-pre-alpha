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
  - csleevesub.c (ours 2026-12-03): custom_sleeves\*.png also at the end of CHANGE ACCESSORIES > Sub Sleeves (Standard decks),
    picks " ss=" in his egalt.c's vgdd2_accessory_art.txt; ride deck / G zone backs in fights (my fighter only)
  - cpudecknames.c + cpuversion.c "name" lines (ours 2026-12-03): our fighters' deck names instead of EASY ... VERY HARD on the
    CPU FIGHT screen (Change Difficulty popup + opponent panel); names = vgdd2_cpu_versions.tsv (addon_fighters.DECK_NAMES)
  - g_extra_shop rows for our packs (DZ-BT12, BT13, BT14, EB06, EB09, BT15), inserted after their sold packs and before their
    filter-only tiles (see make_tester_addon.py PACKS)

python -E -X utf8 make_addon_engine.py AUTHOR_PACKAGE_DIR OUT_DIR     -> OUT_DIR/src (patched source) + OUT_DIR/dinput8.dll
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# DD2_ENGINE_SRC: a bench's private copy of our engine source (tools/lane.py bench build)
OURS = Path(os.environ.get("DD2_ENGINE_SRC") or HERE.parents[2] / "Modding Stuff" / "engine" / "src")
# 1.8.16 / 1.8.16-T (user 2026-11-20: "G-CB01 + G-BT04" for the testers; "for testers that is fine for Tristen's Pack install
# eveything"): VGDD2_ADDON_PROFILE=tester (default) builds the testers' pack, =tristen the I: pack with every built G set.
PROFILE = os.environ.get("VGDD2_ADDON_PROFILE", "tester").strip().lower()
if PROFILE not in ("tester", "tristen"):
    raise SystemExit(f"VGDD2_ADDON_PROFILE={PROFILE!r}: tester or tristen")
TRISTEN = PROFILE == "tristen"
ADDON_VERSION = "vt153" if TRISTEN else "vt154"   # vt153 / vt154 (2026-12-14, gsub_edits: his vintage Sub Sleeves tab per deck, only vintage decks with G units; PR v10.6.379 make_upstream_gsub.py); vt151 / vt152 (2026-12-14, adopt-1400: DZ-BT14.0.1 on his 10.6.377: dzbt14_e1-e10 / iconfilt / deckcopy / touchpool; fastfwd.c 10.6.361 coexists with our abilitypool.c + gunits.c vf15 (fastfwd_vf15); his shop row 85 DZ-BT14, ours from 86; Touken ids 27501+, Hanamaru 26801+ in gc1.c; Tristen with Kaleb); vt149 / vt150 (2026-12-13, adopt-1357: DZ-BT13.5.7 on his 10.6.358: degrees / vsname / racefilt / dresslock; our gc1.c Fenrir detour installs after his install_dresslock (addon_gpieces); Tristen with Kaleb's 12-12 pieces); vt148 (2026-12-11, thuria-915, testers only): vt147's source + title 1.8.55 (action 915 rows made text only / emptied; Tristen keeps vt146 / 1.8.54-T, fixes via fix_card.py); vt146 / vt147 (2026-12-11, adopt-1355: DZ-BT13.5.5 on his 10.6.353; Tristen with Kaleb's pieces); vt144 / vt145 (2026-12-10, adopt-1352: DZ-BT13.5.2 on his 10.6.344); vt143 (2026-12-09, F3 gx_events.c events 1978-1981 / conditions 1265-1267, Tristen only); vt142 (2026-12-09, adopt-1351: DZ-BT13.5.1 on his 10.6.343; his sold row 84 DZ-TBP01, ours from 85); vt137 (2026-12-08, Tristen only, user game): vt136 + gunits.c adds Neon Gyze to the Stride select list after the G zone query (the matcher drops the normal unit); the can-activate filter still checks it; vt136 (2026-12-08, Tristen only): vt135 + log lines: the exe Stride list filter's cards + face up/down per G zone card; vt135 (2026-12-08, Tristen only, user game): vt134 + gc1.c condition 1096 answered (the Stride list's can-activate reads it: Neon Gyze dropped) + Gyze cost log; vt134 (2026-12-08, Tristen only, user game): vt133 + Gyze gate reads the LIVE vanguard (vanguard_of gives the VC record: grade 0, Gyze never offered); vt133 (2026-12-08, Tristen only): vt132 + gunits.c log lines: why Neon Gyze is or is not in the Stride list (Gyze gate + list kept); vt132 (2026-12-08, Tristen only, user "Yes, fix it"): vt131 + scenario.c never swaps out a grade 0 card (CPU recipe starter; scenario crash); vt131 (2026-12-08, Tristen only, user "Yes, build it"): vt130 + gc1.c filter 930 (NOT race V, the pair of Gyze's 701 call ban); vt130 (2026-12-08, Tristen only, user bug): vt129 + card_valid_in_zone lets a G-home card stay in the bind zone (Neon Gyze binds Zeroth Dragons); vt129 (2026-12-08, Tristen only, user bug): vt127 + gc1.c 1976 fires with a source record (NULL src = memcpy fault, Neon Gyze never bound); vt128 (2026-12-07 night, testers, user "yes"): testers' engine on the same G pieces as vt127 (TESTER_ALL_G), title 1.8.51, for the G-BT03/077 gc-grant fix; vt127 (2026-12-07 night, Tristen only): vt126 + the Free Stride session's gc1.c install_gc1_free_stride (status 168 asked with the striding G unit, 4 sites) + circle 24 (face down in the G zone, Gaoield); vt126 never shipped (1.8.51-T stopped at gate 4); vt126 (2026-12-07, Tristen only, G Super-rows session): vt125 + P2 table-row fallback (Chronojet Z), 918 CONT drive (stat 23), Heritage action 1977 / condition 1097, Neon Gyze T1b (1976 keyed on the trigger zone card), title 1.8.51-T; vt125 (2026-12-07, Tristen only, user "build it so we can test gyze"): vt123 + the Super session's g-text-only pieces (actions 1974 -> status 625, 1975, 1976, number 972) + Gyze swap FLIP_PAIRS (26400, 26401), title 1.8.50-T; testers stay vt124 / 1.8.49; vt123 / vt124 (2026-12-07, adopt-1335): on the author's DZ-BT13.3.5 (his 10.6.324: replay art-pick fix in merged_his/replay.c, randdeck.c / rankqueue.c / lcd1guard.c his), title 1.8.49(-T); vt121 / vt122 (2026-12-06, adopt-1334): on the author's DZ-BT13.3.4 (his 10.6.317: bt17.c / pr04.c / csleevesub.c wired by him = our PR 24, our hunks skipped; his shop rows 80-83 EB11 / EB12 / BT17 / VINTAGE-PR04, ours from 84), title 1.8.48(-T); vt119 / vt120 (2026-12-06, adopt-1333): vt117 / vt118 rebuilt on the author's DZ-BT13.3.3 (his 10.6.310 cpushare.c calls in merged_his/replay.c); vt117 / vt118 (2026-12-06, card-fixer): on vt115 / vt116 + gc1.c check-window text for new cards (alpha B3 / B13) + Taroutachi -Hanamaru- 28419 in 1971 (B5), title 1.8.47(-T); vt115 / vt116 (2026-12-06, bf-removal): vt113 / vt114 with Buddyfight REMOVED (buddyfight.c / bf_buddy_ids.h gone, action 917 own retire_allowed detour in gc1_live.c, approxfix slots 8, his dzbt10_e3.c), title still 1.8.46(-T); vt113 / vt114 (2026-12-05, card-fixer): gc1.c condition 1095 (GB count), title 1.8.46(-T); vt111 / vt112 (2026-12-05, card-fixer): gc1.c Success / 918 / Chronojet alt Stride + gu_delete_heart, title 1.8.45(-T); vt109 / vt110 (2026-12-05, adopt-1332): on the author's DZ-BT13.3.2, title 1.8.44(-T); vt107 / vt108 (2026-12-03 night): title 1.8.43(-T); vt105 / vt106 (2026-12-03 morning): title 1.8.42(-T); vt103 / vt104 (2026-12-03): both on DZ-BT13.2.4, title 1.8.41(-T); vt102 (2026-12-02, Tristen only): vt101 on the author's DZ-BT13.2.4 (his 10.6.276-278: accel / paraicon / vfmt / whatsnew.c) + title 1.8.40-T; vt101 (2026-12-02, Tristen only): vt99 + card-fixer number 971 (the opponent's rear-guards) + cost-part trace + g-gaps-9 (event 1967, 915 marker 0x103, P2 owner key) + full sprite guard + title 1.8.39-T; vt100 (2026-12-01, testers): vt97 + the sprite-number bound (cardfilter.c, tester crash after a fight with a Touken deck) + Cray Elemental logo + title 1.8.37; vt99 (2026-12-01, Tristen only): vt98 + Wakahirume trace (DD2_TRACE_WAKA) + title 1.8.38-T; vt98 (2026-11-30, Tristen only): vt96 + Touken Ranbu clan logo (cardfilter.c sheet 9) + title 1.8.37-T; vt96 / vt97 (2026-11-30): vt94 / vt95 + card filter (cardfilter.c) in both + title 1.8.36; vt94 / vt95 (2026-11-30, donor-13.2.1): on the author's DZ-BT13.2.3 (replay.c via merged_his; 13.2.2 = his 10.6.270: replay.c Open Folder carried; 13.2.1 = his 10.6.264: delete.c + approxfix 901 / 902 / 0x111 / Knuckle Buster wired by him (our BT16 PR), his BT16 shop row 76, our BT16 row out, EB11 / EB12 77 / 78) + title 1.8.35; vt92 / vt93 (2026-11-30, commander): main at 02:35 (Lock 951, 913 IS testers, Magus declare lookup fix UNTESTED) + title 1.8.34; vt90 / vt91 (2026-11-29, commander): g-gaps-3 pieces (cond 1094, R / P6 / P7, 1971 touken) + Touken shop rows (Tristen 117 / 118, testers 91 / 92) + title 1.8.33; vt88 / vt89 (2026-11-29, commander): on the author's DZ-BT13.1.2 (his 10.6.255: padnav.c calls carried into our replay.c, title hunk re-anchored) + FLIP_PAIRS (Gyze <-> Neon Gyze, Tristen) + window title 1.8.32; vt86 / vt87 (2026-11-28, pack-lead-6): vt84 / vt85 + window title 1.8.31 (C4 + shop decks); vt84 / vt85 (2026-11-28, pack-lead-6): his FC02 row onto tab 10 (user bug 3), G-RC01 tile out (bug 4), C4 rows 113-116; vt82 / vt83 (2026-11-28, g-engine-3): + partalt.c (Witch 2nd spelling); vt80 / vt81 (2026-11-28, g-engine-3 / adopt-13-b): on the author's DZ-BT13.1.0 (his 10.6.241) + C3 pieces (Tristen only); vt78 / vt79 (2026-11-27, adopt-13 / g-engine-2): on the author's DZ-BT13.0.5 (his 10.6.229): our numbers out of his DZ-BT13 blocks (+1000 map), SHOP_ROWS from 76, badge 64, KW_OPEN 50-99 / 146-255, declare.c Magus fix; vt76 / vt77 (2026-11-26, bug-desk): his ms3_kw_active opens our Super keyword marks 46-99 / 200-255 (kw_gate, Rescue and 221 more rows) + the author-first keyword guard; vt74 / vt75 (2026-11-24, donor DZ-BT12.3.0 = their v10.6.196: their legion.c (our FC02 PR) wired by them, our legion hunks skipped; FC02 is theirs (tile 72), D-TB02 73 / D-TB06 74, ours from 75; our G-EB01 ... G-CMB01 ids +11000 (31241-31965)); vt73 (2026-11-23, Tristen only): gunits.c CPU G guard (311 re-fire for a CPU defender) + fight line 142 "Generation Guard!"; vt71 / vt72 (2026-11-23): gunits.c G GUARD badge tab (pick) + G units as vintage key cards; vt69 / vt70 (2026-11-23): our Legion condition 1013 -> 1093 (his v10.6.185 Bomb GC is 1013); vt67 / vt68 (2026-11-23, donor DZ-BT12.2.8 = their v10.6.189: stuckmotion.c call in our replay.c; vt67 = G guard from the G zone + green); vt65 / vt66: vt65 / vt66 (2026-11-23, donor DZ-BT12.2.7 = their v10.6.186: accel.c / vfmt.c calls in our replay.c / exfmt.c; our G-TD01-05 / G-BT01 / FC02 ids moved); vt63 / vt64 (2026-11-22, donor DZ-BT12.2.4 = their v10.6.176 + paraicon.c): vt62 / vt58 rebased (testers take vt64: vt59 was a Tristen build); vt62 (2026-11-22, Tristen only, gfix-engine-5): vt61 + gunits.c actions 963 / 964 (place a card as a heart, the other hearts to the drop; G-BT09/020 Artiom #2); vt61 (2026-11-21, Tristen only, gfix-engine-4): vt60 + gc1.c Dogetts Legion cost to the deck top (pay pair 0xC -> 0xB) + Fenrir printed-Revelation veto (table_ability_can_trigger 0x1400b0270 detour); vt60 (2026-11-21, Tristen only): vt59 + gc1.c action 961 / status 594 (G-CB04/040 deck immunity, effect_put_deck detour); vt59 (2026-11-21, Tristen only): vt57 + gfix round 2 dispatch (conditions 1085-1092, numbers 956 / 957, zone lows 0x1A0-0x1A4, event 962, Dogetts cost trim) + DD2_GFIX on (addon_gpieces.GFIX) + shop row 97 VINTAGE-PR04; vt57 / vt58 (2026-11-21, donor DZ-BT12.2.3 = their v10.6.175): vt56 / vt55 rebased (their shoplist.c pack list cap 256, EB10 shop row 71, BanG Dream / battle log / nation bar calls kept in our whole-file copies, their clanfmt.c Cray Elemental rule instead of our hunk); vt56 (2026-11-21, Tristen only: engine_g_test gunits.c via addon_gpieces G_FILES): vt54 + native G guard (G guardian rows offered at the start of the non-turn player's guard step, CR 4.45 face-up G guardian count; no G GUARD button, kept behind DD2_GGUARD_BUTTON); testers stay vt55 (mainline gunits.c unchanged); vt54 / vt55 (2026-11-21 user bug on I:): vt52 / vt53 + the Legion stride fix (a heart mate is not unattached); vt52 / vt53 (2026-11-20 tester reports): vt51 / vt50 + a heart's CONT / ACT rows off (gunits.c vf15 gate) + Cray Elementals in every One Clan builder (clanfmt.c hunk below); vt50 = 1.8.16 testers: vt49 + the G test pieces G-BT04 uses; vt51 = 1.8.16-T Tristen's pack: vt49 + every G test piece the 23 sets use
TESTER_VERSION = "1.8.57-T" if TRISTEN else "1.8.57"   # 1.8.57(-T) (2026-12-14, adopt-1400: DZ-BT14.0.1 (hotfix of 14.0.0); Touken ids -1500, races 139-145, Kaleb parts 398 / 399); 1.8.56(-T) (2026-12-13, adopt-1357: DZ-BT13.5.6 + 13.5.7; his Trickstar & Suendi / Raise a suilen fixes, Race filter); testers 1.8.55 (2026-12-11, thuria-915: action 915 crash fix, testers only); 1.8.54(-T) (2026-12-11, adopt-1355: DZ-BT13.5.5; his EB11 Witch fix replaces ours); 1.8.53(-T) (2026-12-10, adopt-1352: DZ-BT13.5.2); testers 1.8.51 (2026-12-07 night) = 1.8.49 + vt128 + G-BT03/077 (vintage_g_bt03 0.1.10, gc-grant review); 1.8.51-T (2026-12-07, Tristen only) = 1.8.50-T + vt126 + Huang-long / Gearnext / High Flame / Heritage / Dudley Jetter / Tatiana fixes (g_td09 0.1.6, g_bt12 0.1.17, g_bt13 0.1.18, g_bt14 0.1.22, g_bt09 0.1.27, g_chb01 0.1.15; final night list: g_td09 0.1.6, g_bt12 0.1.17, g_bt14 0.1.22, g_bt03 0.1.10, g_bt06 0.1.14, g_bt10 0.1.18, g_fc03 0.1.23, g_fc04 0.1.9, g_bt13 0.1.19, g_bt09 0.1.28, g_chb01 0.1.16, g_eb03 0.1.12: gc-grant review + free Stride name filters); 1.8.50-T (2026-12-07, Tristen only) = 1.8.49-T + Gyze swap + 18 G text-only cards (Super rows) + Legion 1093 sets; 1.8.49(-T) (2026-12-07) = 1.8.48 on DZ-BT13.3.5 (random deck button, ranked queue, replay art-pick fix, AI multi-target guard); 1.8.48(-T) (2026-12-06) = 1.8.47 on DZ-BT13.3.4 (his EB11 / EB12 / BT17 + TD17 / VINTAGE-PR04 = our PR 24 replace ours); 1.8.47(-T) (2026-12-06) = 1.8.46 + Buddyfight removed + alpha Touken round (boost trigger filters, CC selects, GB gates, 1973, 303, check-window text); 1.8.46(-T) (2026-12-05) = 1.8.45 + end-of-turn rows in the add-on build + GB condition 1095; 1.8.45(-T) (2026-12-05) = 1.8.44 + end-of-turn retire rows + Success / 918 / Chronojet / Stride over a deleted vanguard; 1.8.44(-T) (2026-12-05) = 1.8.43 on DZ-BT13.3.2 + card fixes + sub sleeves / CPU deck names + Legion heart pick + AI crash fix / pg_target; 1.8.43(-T) (2026-12-03 night) = 1.8.42 + player-like AI rules + G-BT11/043 + EB11 grade-low; 1.8.42(-T) (2026-12-03 morning) = 1.8.41 + the 2-hour push (cards, vgsim guards, player-like AI); 1.8.41(-T) (2026-12-03) = 1.8.40-T + card-fixer-2 fixes + G race rows + HD promo faces + deck trainer decks / AI + RP fighter VS fix; testers move to 13.2.4; 1.8.40-T = 1.8.39-T on DZ-BT13.2.4 + re-cut RP faceplates (2026-12-02); 1.8.39-T = 1.8.38-T + card-fixer bugs 1/4/6/7/10 + choices rows + 971 + trace + name-part remap fix + badge fix + RP fighters on ZERO (2026-12-02); testers 1.8.37 (2026-12-01) = 1.8.36 + crash fix (sprite bound) + Cray Elemental logo; 1.8.38-T = 1.8.37-T + g-gaps-7/8/9 (GB gate, Counter Charge, 23 un-parks) + Cray Elemental logo (2026-12-01); 1.8.37-T = 1.8.36-T + Touken Ranbu clan logo (2026-11-30, user quick fix); 1.8.36(-T) = 1.8.35 on DZ-BT13.2.3 + card filter + FC02 heart rows + g-gaps-6 rebuilds (2026-11-30); 1.8.35(-T) = on the author's DZ-BT13.2.3 (13.2.1 adopted, 13.2.2 + 13.2.3 out mid-adoption); his TD14 / BT16 / TD16 replace ours (2026-11-30, donor-13.2.1); 1.8.34(-T) = g-gaps-4 overnight (97 abilities) + Hanamaru G-THD01 / G-THD02 + Magus fix (untested) (2026-11-30); 1.8.33(-T) = g-gaps round 1 (BT13 / BT14 / EB02 / EB03, 109 abilities built) + Touken Ranbu (both packs) + Gyze JP faces (2026-11-29); 1.8.32(-T) = on the author's DZ-BT13.1.2 + Ultimate Stride badge words / HD badge pictures + Gyze flip face (2026-11-29, user); 1.8.31(-T) = 1.8.30 + C4 + the C3 shop decks (2026-11-28, user: all of G tonight); 1.8.30(-T) = G-BT13 + FC04 0.1.4 + CB06 0.1.4 + C4 + user bugs 1-4 (2026-11-28, pack-lead-6); 1.8.29(-T) = on the author's DZ-BT13.1.0 (vt80 / vt81, 2026-11-28); 1.8.28(-T) = on the author's DZ-BT13.0.5 (vt78 / vt79, 2026-11-27, adopt-13); 1.8.27(-T) =the keyword gate (vt76 / vt77) + G-BT03/029 Barbtruc text (2026-11-26); 1.8.25(-T) = on the author's DZ-BT12.3.0 (2026-11-24; -T also Leon's G deck 722); 1.8.23-T = 1.8.22-T + vt73 + Tristen 59 on ZERO Taiyou skin 003 + his vintage G CPU GoldenKnight (recipe 297, AI 6297, RP DLC); 1.8.22 = 1.8.21 + Flotia G-FC03/045 battle number + vt71/vt72 (2026-11-23); 1.8.21 = 1.8.20 + condition 1093 (2026-11-23); 1.8.20 / 1.8.20-T = 1.8.19 on the author's DZ-BT12.2.8 (2026-11-23); 1.8.19 / 1.8.19-T = 1.8.18 / 1.8.18-T on the author's DZ-BT12.2.7 (2026-11-23); 1.8.18 / 1.8.18-T = 1.8.17 / 1.8.17-T + the gfix fixes on the author's DZ-BT12.2.4 (2026-11-22); 1.8.17 / 1.8.17-T = 1.8.16 / 1.8.16-T on the author's DZ-BT12.2.3 (EB10 + MT01 are his); before: 1.8.16 = 1.8.15 + G-CB01 + G-BT04 (testers); 1.8.16-T = Tristen's pack: 1.8.15 + the C1 remainder + C2 (I:; user named it, 2026-11-20). Both on the author's DZ-BT12.1.7
TESTER_NUMBER = "1.8.57"   # 1.8.57 (2026-12-14): both packs, DZ-BT14.0.1; 1.8.56 (2026-12-13): both packs, DZ-BT13.5.7; 1.8.55 (2026-12-11): testers only (action 915 crash fix), Tristen stays 1.8.54-T; 1.8.54 (2026-12-11): DZ-BT13.5.5; 1.8.53 (2026-12-10): DZ-BT13.5.2/13.5.3; 1.8.52 (2026-12-09): DZ-BT13.5.1; 1.8.51 (2026-12-07): Tristen only; 1.8.50 (2026-12-07): Tristen only; 1.8.49 (2026-12-07): both packs, DZ-BT13.3.5; 1.8.48 (2026-12-06): both packs, DZ-BT13.3.4; 1.8.47 (2026-12-06): both packs; 1.8.46 (2026-12-05): both packs; 1.8.45 (2026-12-05): both packs; 1.8.44 (2026-12-05): both packs; 1.8.43 (2026-12-03 night): both packs; 1.8.42 (2026-12-03 morning): both packs; 1.8.41 (2026-12-03): both packs; 1.8.40 (2026-12-02): Tristen only; 1.8.39 (2026-12-02): Tristen only; 1.8.38 (2026-12-01): Tristen only; 1.8.37 (2026-11-30): Tristen only, Touken clan logo; 1.8.36 (2026-11-30): card filter, FC02 heart rows, g-gaps-6; 1.8.35 (2026-11-30): DZ-BT13.2.1, his vintage TD14 / BT16 / TD16; 1.8.34 (2026-11-30): g-gaps-4 overnight + Hanamaru; 1.8.33 (2026-11-29): g-gaps round 1 + Touken; 1.8.32 (2026-11-29): DZ-BT13.1.2 + badges + Gyze flip; 1.8.31 (2026-11-28): + C4 + shop decks; 1.8.30 (2026-11-28): C4 + user bugs; 1.8.29 (2026-11-28): DZ-BT13.1.0; 1.8.28 (2026-11-27, adopt-13): DZ-BT13.0.5; 1.8.27 (2026-11-26, bug-desk): the keyword gate;1.8.23: Tristen only so far; the version in addon.json / dlc.json: the installer compares them as dotted integers (RP DLC needs_addon)
# (vt49 was 1.8.15) ADDON_VERSION is bumped with every add-on engine change; shown as ENGINE_VERSION "<theirs>+vt10"
# TESTER_VERSION history: the add-on package (make_tester_addon.py); 1.8.15 = 1.8.14 + vt49 + the Legion heart row in 9 sets (user 2026-11-19, I: only); vt49 = ours 10.6.200 (gunits.c Stride onto Legion, user bug report 2026-11-19; built, NOT installed); vt48 = 1.8.14: ours 10.6.199 (tleap.c action 914 / filter 905, gc1_live.c condition 1076, gbt01.c event 913) for G-LD01 / G-FC01 / G-BT03; vt47 = 1.8.13 for DZ-BT12.1.6.1 (title only; their engine unchanged); vt46 = speed.c F3 game speed; vt45 = shop rows find packs by code (DLC-style switches); vt44 = 1.8.12 for DZ-BT12.1.5 (their 10.6.152): vt41-vt43 hunks in this script at last + their Gadriel fix kept in our approxfix.c; vt43 = ours 10.6.198 (gc1_live.c, gpower.c, G-EB01 / G-BT02 packs, G-TD04 / G-TD05; vt41 / vt42 = ours 10.6.196 / 197 were hand-patched into output/addon/engine/src only, NOT in this script); vt40 = 1.8.11 Buddyfight parked (our collabnat.c: nation 19 showcase empty); vt34: shown in the game's window title; vt35 = 1.8.8 title only (MT01); vt36 = 1.8.9 title; vt37 = + "First check!" line 141 in their skins.c; vt38 = voice base for fighters 58+ (ace / cut-in voices); vt39 = 1.8.10 for DZ-BT12.1.4 (their 10.6.147 / 148 = our PR 12 collabnat.c / PR 13 voices: those hunks out)
# tile, code, price, shop tab: the order make_tester_addon.py puts the packs in (their 56-68 sold, then ours, then
# their filter-only tiles D-PR-2025 / CUSTOM, which must stay after every sold pack)
# vt74 / vt75 (DZ-BT12.3.0): his sold rows end at 74 (72 FC02 = ours merged upstream, 73 D-TB02, 74 D-TB06): ours from 75
# DZ-BT13 (g-engine-2 2026-11-27): his row 75 = DZ-BT13 (76 D-PR-2025, 77 CUSTOM): ours +1, from 76
# DZ-BT13.2.1 (his 10.6.264, donor-13.2.1 2026-11-30): his row 76 = BT16 (our BT16 PR; 77 D-PR-2025, 78 CUSTOM): our BT16 row
# out, EB11 / EB12 one later, BT17 on stays
SHOP_ROWS = [(77, "EB11", 200, 10),   # 1.8.17: EB10 is their row 71 (DZ-BT12.2.0)
             (78, "EB12", 200, 10),   # English release (FC02 is his since 3.0)
             (79, "BT17", 200, 9), (80, "G-BT01", 200, 9),          # order (user 2026-11-18)
             (81, "G-EB01", 200, 10), (82, "G-BT02", 200, 9),
             (83, "G-FC01", 200, 10), (84, "G-BT03", 200, 9),   # vt48 (1.8.14)
             (85, "G-CB01", 200, 10), (86, "G-BT04", 200, 9)]   # vt50 (1.8.16)
if TRISTEN:   # vt51 (1.8.16-T): the rest of C1 + C2, English release order (BT tab 9, the others tab 10)
    SHOP_ROWS += [(87, "G-CMB01", 200, 10), (88, "G-CB02", 200, 10), (89, "G-BT05", 200, 9), (90, "G-FC02", 200, 10),
                  (91, "G-TCB01", 200, 10), (92, "G-BT06", 200, 9), (93, "G-FC03", 200, 10), (94, "G-BT07", 200, 9),
                  (95, "G-CB03", 200, 10), (96, "G-TCB02", 200, 10), (97, "G-BT08", 200, 9), (98, "G-CB04", 200, 10),
                  (99, "G-BT09", 200, 9),   # vt45: the engine finds each by code; tiles = install order
                  (100, "VINTAGE-PR04", 300, 11), (101, "VINTAGE-PR05", 300, 11), (102, "VINTAGE-PR06", 300, 11),   # 1.8.25 promo packs
                  # C3 (g-engine-2 2026-11-28, commander): pack sets in English release order from 103 (BT tab 9, the others 10);
                  # trial decks / G-LD03 get no tile; G-RC01 since 2026-11-28 (the user sent its art, grc01_pack.png)
                  # 1.8.30 (user bug 4, 2026-11-28): G-RC01 is no pack any more (reprints; its new cards are in VINTAGE-PR06)
                  (103, "G-CHB01", 200, 10), (104, "G-CHB02", 200, 10), (105, "G-BT10", 200, 9),
                  (106, "G-CHB03", 200, 10), (107, "G-FC04", 200, 10), (108, "G-CB05", 200, 10), (109, "G-BT11", 200, 9),
                  (110, "G-BT12", 200, 9), (111, "G-CB06", 200, 10), (112, "G-BT13", 200, 9),
                  # C4 (1.8.30-T): English release order
                  (113, "G-EB02", 200, 10), (114, "G-EB03", 200, 10), (115, "G-BT14", 200, 9), (116, "G-CB07", 200, 10),
                  # 1.8.33 (user 2026-11-29): Touken Ranbu title boosters, last (after every existing tile: no per-pack save record moves)
                  (117, "G-TB01", 200, 10), (118, "G-TB02", 200, 10)]
else:   # 1.8.25 testers (user 2026-11-24): + G-CMB01 and the three vintage promo packs (DD2 Original tab 11)
    SHOP_ROWS += [(87, "G-CMB01", 200, 10), (88, "VINTAGE-PR04", 300, 11), (89, "VINTAGE-PR05", 300, 11), (90, "VINTAGE-PR06", 300, 11),
                  (91, "G-TB01", 200, 10), (92, "G-TB02", 200, 10)]   # 1.8.33 (user 2026-11-29: "wire touken in to the testers pack as well")
# vt40 (1.8.11): Buddyfight parked, its rows (78, "DZ-TB01", 300, 6), (79, "DZ-TB03", 300, 6) out
# DZ-BT13.3.0 (his 10.6.285): his promo packs are sold rows 77 D-PR-2025 / 78 D-PR-2021-24 / 79 D-PR-2026 (80 CUSTOM): ours +3, from 80
SHOP_ROWS = [(n + 3, c, price, tab) for n, c, price, tab in SHOP_ROWS]
# DZ-BT13.3.4 (his 10.6.316-317, our PR 24): his sold rows 80 EB11 / 81 EB12 / 82 BT17 / 83 VINTAGE-PR04 (84 CUSTOM): ours out,
# the rest from 84 in the same order (the engine finds a row by code, vt45; make_tester_addon numbers by position too)
HIS_PACKS_1334 = {"EB11", "EB12", "BT17", "VINTAGE-PR04"}
# DZ-BT13.5.1 (his 10.6.332): his sold row 84 = DZ-TBP01 (tab 4); our rows from 85 (anchor on the DZ-TBP01 line)
# DZ-BT14.0.0 (his 10.6.367, adopt-1400): his sold row 85 = DZ-BT14 (tab 4, 86 CUSTOM); our rows from 86 (anchor on his DZ-BT14 line)
SHOP_ROWS = [(86 + i, c, price, tab) for i, (_, c, price, tab) in enumerate(r for r in SHOP_ROWS if r[1] not in HIS_PACKS_1334)]
THEIR_LAST_SOLD = '    {85, "DZ-BT14", 300, 4},'  # was {84, "DZ-TBP01", 300, 4} (DZ-BT13.5.1)
THEIR_SHOP_MAX = 32
THEIR_SHOP_MAX_TAIL = "   /* DZ-BT14: 30 rows used, the other dev's 2 spare rows kept */"   # his define's comment (14.0.0), part of the anchor
FAN_LAST = 199                  # vt27: the EX / ZERO fighter pack (63-99, 110-152); 100-109 are story characters
# whole files of ours: theirs + only our additions (markers.c: look-zone + face-down; replay.c: the VERSION button)
# vt29 (DZ-BT12.1.1): their lord.c / winaction.c (+ finishing animation) / facedown.c / redirect.c / diffnames.c / markers.c
# (look zone 20) / dzbt11_e5.c (0xE3) / skins.c (+ pad L1 / R1) are used as they are; our nounlock.c (+ BT17's action 906) and
# otherev.c (+ event 910 for FC02/013) stay ours
# g-engine-2 2026-11-27 (DZ-BT13.0.5): legion.c and exfmt.c are HIS now (his legion.c = ours + v10.6.212 cut-in voice claim;
# his exfmt.c = ours + v10.6.221 custom cards out of Rank Fight; our one exfmt.c line goes in by author_calls_in_ours)
# DZ-BT13.3.4 (his 10.6.316, our PR 24): his pr04.c (newer: 1966 / 915 statuses, filter 907) and csleevesub.c (carry in his
# egalt.c, vintage Sub Sleeves tab off) are used as they are; bt17.c stays ours (his + the G-era Limit Break 4 ids)
HIS_PR24_FILES = ("pr04.c", "csleevesub.c")
OUR_FILES = ("unlocktarget.c", "eb09.c", "nounlock.c",
             "cpuversion.c", "replay.c", "oppbind.c", "oncebattle.c",   # navlimit.c / voicegroups.c: FAN_FILES
             "otherev.c", "namesel.c", "delete.c",   # vt32: paralyze.c gone (removed from ours)
             "autoplay.c", "bt17.c", "approxfix.c",   # autoplay.c only so our replay.c links: not installed, so inert
             # DZ-BT13.3.0: optrows.c / vintrules.c / egalt.c / csleeve.c are HIS (our PR 20 = his 10.6.279-280): not copied
             "gunits.c", "extraturn.c", "gbt01.c", "gc1_live.c", "gc1_legion_ids.h", "gpower.c",   # vt43
             "tleap.c",  # vt48: Time Leap action 914 / filter 905 (G-FC01/008); gbt01.c (913) and gc1_live.c (1076) ride the copies above
             "perf.c",   # vt44: our speed fixes (10.6.162)
             "speed.c",  # vt46: F3 game speed (the loader's F5 speed / DD2-Speed-Watcher, in the engine)
            
             "abilitypool.c",   # vt57 / vt58: collabnat.c is THEIRS again (theirs = ours + BanG Dream showcase); 2026-12-06: buddyfight.c / bf_buddy_ids.h REMOVED
             "pr04.c",   # ours 2026-11-24 (VINTAGE-PR04): action 966 (VZ/001), history 370 (PR/0236); hunks before p.write_bytes in patch()
             # egalt.c: his since DZ-BT13.3.0 (was ours 2026-11-25)
             "declare.c",   # bug-desk-3 2026-11-27: Magus declare shows one card per name (author asked; until his source has it)
             # csleeve.c: his since DZ-BT13.3.0 (was ours 2026-11-25)
             "csleevesub.c", "cpudecknames.c",   # ours 2026-12-03: custom SUB sleeves, our fighters' CPU deck names (csleeve_sub_files)
             "partalt.c",   # ours 2026-11-28 (g-engine-3): Witch 魔女 also matches ウィッチ names (wired by egalt_files)
             "cardfilter.c",   # ours 2026-11-30: Cray Elemental + Touken Ranbu buttons in the card filter's Clan section (cardfilter_files)
             "kaleb_clan.c", "kaleb_points.c", "kaleb_xaccess.c")   # ours 2026-12-10: Kaleb's Customs, GS-TD01 cards also <<Tetsugai>> (28) (kaleb_files)
# 2026-12-06: dzbt10_e3.c left OUR_FILES: ours was his + Link Attack's paid cards only (Buddyfight REMOVED), his is used


# 2026-12-06 (user: "also remove all the buddyfight code from our stuff as well so it dont happen agion"): Buddyfight is
# REMOVED, not parked. buddyfight.c / bf_buddy_ids.h are deleted from engine/src, every hunk that wired them is gone, action
# 917's retire_allowed detour lives in gc1_live.c (install_gc1_live). no_buddyfight() stops a build that has any of it left.
def no_buddyfight(src: Path):
    left = sorted(f.name for f in src.iterdir() if f.name.lower() in ("buddyfight.c", "bf_buddy_ids.h"))
    code = [f"{f.name}: {line.strip()[:90]}" for f in sorted(src.glob("*.[ch]"))
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines()
            if not line.lstrip().startswith(("/*", "*"))
            and re.search(r'\bbf_[a-z]\w*\s*\(|"buddyfight\.c"|"bf_buddy_ids\.h"|install_buddyfight', line.split("/*")[0])]
    if left or code:
        raise SystemExit("Buddyfight code in the add-on engine (REMOVED 2026-12-06):\n  " + "\n  ".join(left + code))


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
    # vt121 (DZ-BT13.3.4, his 10.6.316 = our PR 24): bt17.c / pr04.c / csleevesub.c and approxfix.c's zone lows 0xE0 / 0xE1
    # (+ its mid hook) are wired by him: our hunks for them are skipped (his files: pr04.c / csleevesub.c his, bt17.c ours + G ids)
    his_bt17 = '#include "bt17.c"' in t
    his_pr04 = '#include "pr04.c"' in t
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
    sub(f"#define EXTRA_SHOP_MAX {THEIR_SHOP_MAX}{THEIR_SHOP_MAX_TAIL}\n",
        f"#define EXTRA_SHOP_MAX {THEIR_SHOP_MAX + len(SHOP_ROWS)}   /* +{V}: his {THEIR_SHOP_MAX} + our {len(SHOP_ROWS)} rows */\n")
    # vt84 (user bug 3): his FC 2014 sits on the BT tab 9, where its sort 1112 puts it after every 10NN booster; on tab 10
    # (with our G-FC01-04) 1112 falls between EB12 1111 and G-EB01 1113 = English release order
    sub('    {72, "FC02", 200, 9},', '    {72, "FC02", 200, 10},  /* +' + V + ': tab 10 (release order, user bug 3) */')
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
        + ("" if his_bt17 else   # vt121: his 10.6.316 declares these (addon_gpieces anchors on his install_bt17 line)
        "static int bt17_card_stays_locked(uint8_t *live, int32_t turn);\nstatic int bt17_null_check(void *card);\n"
        "static uint8_t bt17_behind_filter(void *card, int32_t value);\n"
        f"static uint8_t bt17_marker_column(uint8_t *self, uint8_t *extra);   /* +{V}, bt17.c: trigger marker 0x110 */\n"
        "static void bt17_break_effect(uint16_t player, uint8_t *targets);\nstatic int bt17_break_noted(uint8_t *mate);\n"
        "static uint8_t bt17_battle_phase(void *ctx);\nstatic void bt17_stay_locked_effect(uint8_t *targets);\n"
        "static void bt17_null_check_effect(uint16_t player);\nstatic void install_bt17(void);\n"
        "static void self_test_bt17(void);\nstatic void bt17_fight_reset(void);\n") +
        "static void approxfix_vc_names(uint16_t player, uint8_t *q);\nstatic void approxfix_not_battle(uint16_t player, uint8_t *q);\n"
        "static void approxfix_unit_names(uint16_t player, uint8_t *q);\n"
        f"static void install_gunits(void);                                   /* +{V}, gunits.c: G units in vintage */\n"
        "static void self_test_gunits(void);\nstatic uint8_t gunit_first_face_down(void *card);\n"
        "static uint8_t gbt01_filter(void *card, int32_t type, int32_t value);\nstatic void gbt01_history(uint8_t *list, uint8_t *rec);\n"
        "static uint8_t gbt01_dispatch(uint8_t *self, uint8_t *extra);\nstatic void gbt01_fight_reset(void);\nstatic void self_test_gbt01(void);\n"
        "static uint8_t approxfix_filter(void *card, int32_t type, int32_t value);\n"
        "static uint8_t approxfix_marker_front(uint8_t *self, uint8_t *extra);\nstatic int approxfix_multibattle(uint8_t *attacker);\n"
        "static void install_abilitypool(void);\n"
        "static void install_abilitypool_lookup(void);\nstatic void abilitypool_lookup_after(void);\n"   # adopt-1400
        "static void self_test_abilitypool(void);\n")
    # zone lows: theirs has 0xF9-0xFC (DZ-BT11 E5) and 0xF6 / 0xF7 (namesel.c); collab_mk.c owns 0xFD, so our fixed-X total
    # grade (BT15/007 Venus Luquier, our dzbt11_e5.c) is 0xE3 since our 10.6.145
    line = "        if (sel && q && *(uint16_t *)sel == 0xF7) GUARDED(\"zone low 0xF7\", namesel_zone_low_every(q));   /* v10.6.95: any chosen card's name, Master Wisteria (namesel.c) */\n"
    sub(line, line + ('' if his_bt17 else
        '        if (sel && q && *(uint16_t *)sel == 0xE0) GUARDED("zone low 0xE0", approxfix_vc_names(player, q));   /* +' + V + ': approxfix.c */\n'
        '        if (sel && q && *(uint16_t *)sel == 0xE1) GUARDED("zone low 0xE1", approxfix_not_battle(player, q));   /* +' + V + ': approxfix.c */\n') +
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
        '#include "abilitypool.c"\n')
    line = "    install_sealed();         /* v10.6.71: Sneak Preview Sealed (sealed.c), needs clanfmt.c's popup / editor / check hooks */\n"
    sub(line, line + "    install_gunits();         /* +" + V + ": G units in vintage (gunits.c), on deckfilter.c's overlay */\n"
        "    install_gc1_live();       /* +" + V + ": action 917 retire_allowed detour (gc1_live.c) */\n"
        "    abilitypool_lookup_after();   /* +" + V + ": its row lookup detour goes in after fastfwd.c (adopt-1400) */\n"
        "    install_abilitypool();\n")
    line = "    self_test_sealed();      /* v10.6.71 */\n"
    sub(line, line + "    self_test_gunits();      /* +" + V + " */\n")
    # vintage Legion: event 483 from dl_mate_placed, dispatched before their E1 range, condition 1013, the self test's fake
    his_legion = '#include "legion.c"' in t    # vt74: their v10.6.192 (our FC02 PR) wires legion.c themselves
    his_delete = '#include "delete.c"' in t    # vt94: their v10.6.264 (our BT16 PR) wires delete.c + approxfix 901 / 902 / 0x111 themselves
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
    if not his_bt17: sub("            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);\n",
        "            if (hi == 0x101) r = r && extra && OWNER(extra) != OWNER(self);\n"
        "            if (hi == 0x110) r = r && bt17_marker_column(self, extra);   /* +" + V + ": the opponent's card from this unit's column (bt17.c) */\n"
        + ("" if his_delete else "            if (hi == 0x111) r = r && approxfix_marker_front(self, extra);   /* +" + V + ": the opponent's front-row card, your turn (approxfix.c) */\n"))
    if not his_bt17: sub("        if (dl_is_mate(card)) r->resume = (uint64_t)RVA(0x1400da4b7);\n",
        "        if (dl_is_mate(card) && !bt17_break_noted(card)) r->resume = (uint64_t)RVA(0x1400da4b7);   /* +" + V + ": action 908 */\n")
    if not his_bt17: sub("                *(uint16_t *)(act + 0xD42) = 10;            /* soul */\n",
        "                *(uint16_t *)(act + 0xD42) = bt17_break_noted(mate) ? 11 : 10;   /* soul; +" + V + ": drop for action 908 */\n")
    if not his_bt17: sub("                dest[i] = (uint32_t)FC_PLAYER(card) | (10u << 16);\n",
        "                dest[i] = (uint32_t)FC_PLAYER(card) | ((bt17_break_noted(card) ? 11u : 10u) << 16);   /* +" + V + ": action 908 */\n")
    # filter 900 (bt17.c, our v10.6.135): a unit behind this unit (BT17/017 Drill-wing), next to their filter 130
    sub("    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n",
        "    if (type == 130) return b12_filter(rec ? LIVE(rec) : NULL, value);   /* v10.6.44 BT12 E1: not attacking / boosting */\n"
        + ("" if his_bt17 else "    if (type == 900) return bt17_behind_filter(rec ? LIVE(rec) : NULL, value);   /* +" + V + " */\n") +
        "    if (type == 903) return gbt01_filter(rec ? LIVE(rec) : NULL, type, value);   /* +" + V + ": G-BT01 (gbt01.c) */\n"
        + ("" if his_delete else "    if (type == 901 || type == 902) return approxfix_filter(rec ? LIVE(rec) : NULL, type, value);   /* +" + V + ": approxfix.c */\n"))
    sub("    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n",
        "    if (*(int16_t *)pair == 130) { add_criterion(query, 130, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* v10.6.44 BT12 E1 */\n"
        + ("" if his_bt17 else "    if (*(int16_t *)pair == 900) { add_criterion(query, 900, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + " */\n") +
        "    if (*(int16_t *)pair == 903) { add_criterion(query, 903, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": gbt01.c */\n"
        + ("" if his_delete else "    if (*(int16_t *)pair == 901 || *(int16_t *)pair == 902) { add_criterion(query, *(int16_t *)pair, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": approxfix.c */\n"))
    sub("    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n",
        "    if (crit && crit[0] == 130) return b12_filter(card, crit[2]);   /* v10.6.44 BT12 E1 */\n"
        + ("" if his_bt17 else "    if (crit && crit[0] == 900) return bt17_behind_filter(card, crit[2]);   /* +" + V + " */\n") +
        "    if (crit && crit[0] == 903) return gbt01_filter(card, crit[0], crit[2]);   /* +" + V + ": gbt01.c */\n"
        + ("" if his_delete else "    if (crit && (crit[0] == 901 || crit[0] == 902)) return approxfix_filter(card, crit[0], crit[2]);   /* +" + V + ": approxfix.c */\n"))
    # conditions
    sub("    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);",
        "    if (kind == 1061) return eb09_vc_rest(ctx);                  /* +" + V + ": your vanguard is REST (eb09.c) */\n"
        + ("" if his_delete else "    if (kind == 1065) return delete_condition(ctx);              /* +" + V + ": your opponent has a deleted vanguard (delete.c) */\n")
        + ("" if his_legion else "    if (kind == 1066) return legion_turn_condition(ctx);         /* +" + V + ": you performed Legion this turn (legion.c) */\n")
        + ("" if his_bt17 else "    if (kind == 1067) return bt17_battle_phase(ctx);             /* +" + V + ": your battle phase (bt17.c) */\n") +
        "    if (kind >= 1050 && kind <= 1053) return declare_condition(ctx, kind);")
    # effects (ours before their DZ-LBT02 E3 560/561: different numbers, no overlap)
    sub("    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n",
        "    int16_t action = eff ? *(int16_t *)(eff + 0x68) : 0;\n"
        "    if (action == 910) { extra_turn_effect(a); return NULL; } /* +" + V + ": Mystery-flare, additional turn (extraturn.c) */\n"
        + ("" if his_delete else "    if (action == 905) { delete_effect(a, targets); return NULL; }  /* +" + V + ": delete the opponent's vanguards (delete.c) */\n")
        + ("" if his_bt17 else
        "    if (action == 906) { bt17_stay_locked_effect(targets); return NULL; }   /* +" + V + ": chosen cards stay locked (bt17.c) */\n"
        "    if (action == 907) { bt17_null_check_effect(a); return NULL; }          /* +" + V + ": the next check's trigger effect is nullified */\n"
        "    if (action == 908) { bt17_break_effect(a, targets); return NULL; }      /* +" + V + ": the opponent's Legion mate leaves */\n"))
    # event 900: ours, after their last range (no overlap)
    sub("    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n",
        "    if (ev >= 630 && ev <= 639) return lbt02_e4_dispatch(self, trig, ev, extra, list);   /* DZ-LBT02 E4: 630 is resolved by the trigger check, never as an event */\n"
        + ("" if his_legion else "    if (ev == 908) return legion_vg_dispatch(self, extra);   /* +" + V + ": your vanguard performed Legion (legion.c) */\n") +
        ("" if his_delete else "    if (ev == 909) return delete_dispatch(self, extra);      /* +" + V + ": your opponent's vanguard is deleted (delete.c) */\n") +
        "    if (ev == 911) return gbt01_dispatch(self, extra);       /* +" + V + ": opponent's RG to their deck by your other card (gbt01.c) */\n"
        )   # their otherev line (905-907, 910) and oppbind line (900-909) come after
    sub('    GUARDED("collab LB history", collab_lb_history(list, rec));   /* COLLAB LB: event 680 */\n',
        '    GUARDED("collab LB history", collab_lb_history(list, rec));   /* COLLAB LB: event 680 */\n'
        '    GUARDED("G-BT01 event 911", gbt01_history(list, rec));   /* +' + V + ': gbt01.c */\n')
    # deleted vanguards turn face up at the end of their owner's turn (delete.c)
    if not his_delete: sub('    if (ev == 70) GUARDED("Bomb markers at end of turn", mk_turn_end(player));   /* markers.c */\n',
        '    if (ev == 70) GUARDED("Bomb markers at end of turn", mk_turn_end(player));   /* markers.c */\n'
        '    if (ev == 70) GUARDED("delete: end of turn", delete_turn_end(player));        /* +' + V + ': delete.c */\n')
    # Vintage Rules (vintrules.c, our v10.6.144): prototypes for replay.c / exfmt.c, include after exfmt.c, install, self test
    his_pr20 = '#include "vintrules.c"' in t   # DZ-BT13.3.0: his 10.6.280 wires it himself (our PR 20)
    if not his_pr20: sub("static void ex_fight_setup_begin(uint8_t *setup);        /* v10.6.77 exfmt.c (replay.c fight_setup detour) */\n",
        "static void ex_fight_setup_begin(uint8_t *setup);        /* v10.6.77 exfmt.c (replay.c fight_setup detour) */\n"
        f"static void install_vintage_rules(void);                 /* +{V}: vintrules.c, Options > FIGHT Vintage Rules */\n"
        "static void vr_fight_setup_end(uint8_t *g, int playing);\nstatic uint8_t vr_replay_mark(void);\nstatic void vr_write_key(void);\n")
    line = '#include "exfmt.c"       /* v10.6.77: EXTREME format: Standard + Vintage cards, no nation / clan restriction */\n'
    if not his_pr20: sub(line, line + '#include "vintrules.c"   /* +' + V + ': Vintage Rules OLD / NEW */\n')
    line = "    install_extreme();        /* v10.6.77: EXTREME format (exfmt.c), on clanfmt.c's hooks too */\n"
    if not his_pr20: sub(line, line + "    install_vintage_rules();  /* +" + V + ": vintrules.c, needs optrows.c's row */\n")
    line = "    self_test_extreme();     /* v10.6.77 */\n"
    if not his_pr20: sub(line, line + "    self_test_vintage_rules(); /* +" + V + " */\n")
    # files, install, self test
    sub('#include "replay.c"', '#include "cpuversion.c"   /* +' + V + ': before replay.c, which calls it */\n#include "replay.c"')
    sub('#include "roomlist.c"', ('' if his_legion else '#include "legion.c"       /* +' + V + ' */\n') + ('' if his_delete else '#include "delete.c"\n') +
        '#include "extraturn.c"\n'
        '#include "autoplay.c"\n' + ('' if his_bt17 else '#include "bt17.c"\n') + '#include "gbt01.c"\n'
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
    if not his_bt17: sub("    (void)install_approxfix;  /* its in-battle mid hook (zone low 0xE1) is not installed: no row of this version uses it */\n",
        "    install_approxfix();      /* +" + V + ": zone lows 0xE0 / 0xE1 (our BT16-BT17 rows) */\n")
    sub("    install_room_list();", ("" if his_legion else "    install_legion();        /* +" + V + " */\n") + ("" if his_delete else "    install_delete();\n") +
        "    install_extraturn();\n"
        + ("" if his_bt17 else "    install_bt17();\n") +
        "    install_room_list();")
    sub("    b11e2_fight_reset();   /* dzbt11_e2.c */\n", "    b11e2_fight_reset();   /* dzbt11_e2.c */\n"
        + ("" if his_legion else "    legion_fight_reset();   /* +" + V + " */\n") + ("" if his_delete else "    delete_fight_reset();\n")
        + ("" if his_bt17 else "    bt17_fight_reset();\n") + "    gbt01_fight_reset();\n")
    sub("    self_test_room_list();", "    /* +" + V + " */\n"
        + ("" if his_legion else "    self_test_legion();\n") + ("" if his_delete else "    self_test_delete();\n") +
        "    self_test_extraturn();\n"
        "    self_test_cpu_versions();\n" + ("" if his_bt17 else "    self_test_bt17();\n") + "    self_test_gbt01();\n"
        "    self_test_abilitypool();\n    self_test_room_list();")
    # the shop's pack list held 64 packs (ShopPackSearch ctor 0x1402444c9, capacity at +0x108); ours made it 128 (2026-11-08, our
    # game: the 65th sold pack crashed the shop). vt57 / vt58: their v10.6.174 shoplist.c makes it 256 (their "Shop crash" fix of
    # DZ-BT12.2.2) and checks the game's bytes first, so our 128 patch is gone (author first; with it their check failed)
    if "install_shoplist();" not in t:
        raise SystemExit("their shoplist.c (v10.6.174, shop pack list 256) is not installed: put our 128 patch back")
    # vt32: their DZ-BT12.1.3 engine (10.6.133 = our PR 10) has the fan fighter hunks, navlimit.c, voicegroups.c and navpic.c's
    # range; fan_hunks / fan_files stay for make_upstream_fighters.py
    # skins.c: their DZ-BT12.1.1 engine has it wired (our PR #8 + their pad L1 / R1); skins_hunks stays for make_upstream_skins.py
    # vt44 (2026-11-18): ours 10.6.196-198, until then hand-patched into output/addon/engine/src only (vt41-vt43)
    # 10.6.198: gc1_live.c (filters 906 / 909, action 917: its own retire_allowed detour since 2026-12-06) + gpower.c (event 912, G-EB01)
    sub("static void self_test_gbt01(void);\nstatic uint8_t approxfix_filter(",
        "static void self_test_gbt01(void);\n"
        "static uint8_t gc1_rec_filter(uint8_t *rec, int32_t value);     /* +" + V + ": gc1_live.c */\n"
        "static uint8_t gc1_legion_filter(void *card);\n"
        "static void gpower_status_appended(uint8_t *act);              /* +" + V + ": gpower.c */\n"
        "static void gpower_fight_reset(void);\nstatic void self_test_gpower(void);\nstatic void self_test_gc1_live(void);\n"
        "static void install_gc1_live(void);   /* +" + V + ": gc1_live.c, action 917 retire_allowed detour */\n"
        "static uint8_t approxfix_filter(")
    line = "    if (ev == 911) return gbt01_dispatch(self, extra);       /* +" + V + ": opponent's RG to their deck by your other card (gbt01.c) */\n"
    sub(line, line + "    if (ev == 912) return subj_this_card(self, trig, extra, list);   /* +" + V + ": this unit's power up (gpower.c) */\n")
    line = "    r = append_exec_orig(act);\n"
    sub(line, line + '    GUARDED("G-EB01 event 912", gpower_status_appended(act));   /* +' + V + ': gpower.c */\n')
    line = "    if (type == 903) return gbt01_filter(rec ? LIVE(rec) : NULL, type, value);   /* +" + V + ": G-BT01 (gbt01.c) */\n"
    sub(line, line + "    if (type == 906) return gc1_rec_filter(rec, value);   /* +" + V + ": previous position row (gc1_live.c) */\n"
        "    if (type == 909) return gc1_legion_filter(rec ? LIVE(rec) : NULL);   /* +" + V + ": has a Legion ACT (gc1_live.c) */\n")
    line = "    if (*(int16_t *)pair == 903) { add_criterion(query, 903, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": gbt01.c */\n"
    sub(line, line + "    if (*(int16_t *)pair == 909) { add_criterion(query, 909, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); return; }   /* +" + V + ": gc1_live.c */\n")
    line = "    if (crit && crit[0] == 903) return gbt01_filter(card, crit[0], crit[2]);   /* +" + V + ": gbt01.c */\n"
    sub(line, line + "    if (crit && crit[0] == 909) return gc1_legion_filter(card);   /* +" + V + ": gc1_live.c */\n")
    line = '#include "gunits.c"      /* +' + V + ': G units in vintage (deck builder, Stride, G guardians on circle 22) */\n'
    sub(line, line + '#include "gc1_live.c"     /* +' + V + ': ours 10.6.198 G filters 906 / 909, action 917 */\n'
        '#include "gpower.c"       /* +' + V + ': ours 10.6.198 event 912 (G-EB01) */\n')
    sub("    approxfix_fight_reset();\n", "    approxfix_fight_reset();\n    gpower_fight_reset();       /* +" + V + ": gpower.c */\n")
    st = ("" if his_bt17 else "    self_test_bt17();\n") + "    self_test_gbt01();\n"
    sub(st,
        st + "    self_test_gpower();         /* +" + V + " */\n    self_test_gc1_live();\n")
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
    sub(line, line + "\n    install_abilitypool_lookup();   /* +" + V + ": abilitypool.c's row lookup detour AFTER his fastfwd.c rows index "
        "(10.6.361 hashes ability_row_lookup's first 0xB5 bytes at install; adopt-1400) */"
        "\n    install_perf();           /* +" + V + ": timer / power throttling / GPU poll wait (perf.c) */")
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
    sub(line, "    if (action == 1948) { gu_heart_effect(targets); return NULL; }   /* +" + V + ": the chosen card is the G unit's heart (gunits.c) */\n" + line)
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
    if not his_pr04:   # vt121: his pr04.c (10.6.316, our PR 24: 1966 / 915 statuses, filter 907) is wired by him
        line = "static void lockleave_on_insert(uint8_t *card, int zone);   /* v10.6.144, from aibridge.c ai_insert_hook */\n"
        sub(line, line + "static void install_pr04(void);           /* +" + V + ": pr04.c action 966, history 370 */\n"
            "static void self_test_pr04(void);\nstatic void pr04_fight_reset(void);\n"
            "static void pr04_on_shuffle(uint8_t *fighter, int zone);   /* +" + V + ": pr04.c, from aibridge.c ai_shuffle_hook */\n"
            "static void *pr04_front_orig_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl);\n")
        line = "    if (action == 909) { approxfix_mark(a, eff, targets); return NULL; }    /* v10.6.95: turn slot used (approxfix.c) */\n"
        sub(line, line + "    if (action == 1966) { void *r4 = NULL; GUARDED(\"pr04 front-row original power (966)\", r4 = pr04_front_orig_effect(x, a, b, c, row, eff, targets, addl)); return r4; }   /* +" + V + ": pr04.c (VZ/001) */\n")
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
        if f == "delete.c" and (src / f).exists():
            continue
        if f in HIS_PR24_FILES and his_bt17:
            continue               # vt121: his pr04.c / csleevesub.c (DZ-BT13.3.4, our PR 24 merged) are used as they are               # vt94: his v10.6.264 delete.c (= ours, our BT16 PR) is used as it is
        # DZ-BT13.2.3: merged_his/<f> = ours already merged with his newer file (diff3 + checked), used in place of OURS/<f>
        shutil.copyfile(HERE / "merged_his" / f if (HERE / "merged_his" / f).exists() else OURS / f, src / f)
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
    csleeve_sub_files(src, V)      # ours 2026-12-03: csleevesub.c (Sub Sleeves list 2, ss= picks) + cpudecknames.c
    if (src / "cpushare.c").exists():   # DZ-BT13.3.3 (adopt-1333): his row.engine is char[12]; "10.6.310+vtNNN" is cut to 11 chars
        egalt_edit(src, "cpushare.c", [("!strcmp(cs_spool[0].row.engine, ENGINE_VERSION)",
                                        "!strncmp(cs_spool[0].row.engine, ENGINE_VERSION, sizeof cs_spool[0].row.engine - 1)")])
    cardfilter_files(src, V)       # ours 2026-11-30: cardfilter.c wired after his deckplus.c (both profiles)
    if os.environ.get("VGDD2_ADDON_KALEB") == "1":   # ours 2026-12-10: Kaleb's Customs (kaleb_clan.c); test builds only
        kaleb_files(src, V)        # (tools/kaleb/build_engine.ps1) until the user okays it for an installed engine
    author_calls_in_ours(src, V)   # vt57 / vt58: their DZ-BT12.2.x calls into the files of ours copied over theirs
    kw_gate(src, V)                # ours 2026-11-26: the Super keyword marks 46-99 / 200-255 active (his ms3_kw_active)
    if TRISTEN:
        flip_pairs(src, V)         # ours 2026-11-29 (1.8.32): G-BT14/001 Gyze <-> Neon Gyze on his flip-pair table (vgr_flip.c)
    gguard_green(src, V)   # vt67 (user 2026-11-23): G guard from the G zone, green border; vt110 (adopt-1332 2026-12-05): testers too, to match I:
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
    if "approxfix_multibattle" in c:
        old = None             # vt94: his v10.6.264 has the Knuckle Buster line
    elif c.replace("\r\n", "\n").count(old) != 1:
        raise SystemExit("author engine changed: dzbt11_e3.c attack-list anchor not found")
    new = ("    if (me > 1 || !(b3_has_part(attacker, B3_PART_SUPERBIA) || approxfix_multibattle(attacker))) return;   /* +" + V +
           ": Knuckle Buster (approxfix.c) */")
    if old:
        e3.write_bytes(c.replace("\r\n", "\n").replace(old, new).replace("\n", nl).encode("utf-8"))
    # a deleted vanguard is face down but public (our v10.6.131): their privhands.c owns the card_visible_to detour
    ph = src / "privhands.c"
    c = ph.read_bytes().decode("utf-8")
    old = "static uint8_t ph_vis_hook(int16_t viewer, uint8_t *card)\n{\n    __try {\n"
    nl = "\r\n" if "\r\n" in c else "\n"
    if "delete_noted" in c:
        old = None             # vt94: his v10.6.264 has it
    elif c.replace("\r\n", "\n").count(old) != 1:
        raise SystemExit("author engine changed: privhands.c ph_vis_hook anchor not found")
    if old:
        new = ("static int delete_noted(const void *card);   /* +" + V + ": delete.c */\n" + old +
               "        if (delete_noted(card)) return 1;   /* +" + V + ": a deleted vanguard can be looked at */\n")
        ph.write_bytes(c.replace("\r\n", "\n").replace(old, new).replace("\n", nl).encode("utf-8"))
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
    # DZ-BT13.1.2 (his v10.6.244 puts the keyboard / mouse tick between "int swallow" and the __try): anchor on the __try alone
    old = "    __try { swallow = df_on_message(msg, wp, lp); }"
    if d.count(old) != 1 or "df_wndproc(HWND h, UINT msg, WPARAM wp, LPARAM lp)\n{\n    int swallow = 0;\n" not in d:
        raise SystemExit("deckfilter.c changed: df_wndproc anchor not found")
    d = d.replace(old, "    {   /* +" + V + ": the tester add-on's version after the lobby tag in the title */\n"
                  "        static int titled;\n"
                  "        if (!titled && msg != WM_SETTEXT && msg != WM_GETTEXT) {\n"
                  "            wchar_t title[256];\n"
                  "            titled = 1;\n"
                  "            if (GetWindowTextW(h, title, 200) > 0 && !wcsstr(title, L\"Tester add-on\")) {\n"
                  "                wcscat_s(title, 256, L\" Tester add-on " + TESTER_VERSION + "\");\n"
                  "                SetWindowTextW(h, title);\n"
                  "            }\n"
                  "        }\n"
                  "    }\n"
                  "    __try { swallow = df_on_message(msg, wp, lp); }")
    df.write_bytes(d.replace("\n", nl).encode("utf-8"))
    # vt37 / vt38 (First check! line 141, voice base for fighters 58+) are in their DZ-BT12.1.4 engine (10.6.148 = our PR 13);
    # collabnat.c is wired by them too (10.6.147 = our PR 12) and is HIS (vt57 / vt58), not copied
    return theirs


# bug-desk 2026-11-26 (user: "I could not get Rescue to work"): the game's ability-active test 0x140319200 answers "never" for
# a header keyword above 34; his monstrike_e3.c ms3_kw_active (vf20's tail jump 0x1400b048d) opens 45 only. Our imported Super
# rows keep their keyword marks (Rescue 56, Blaze 53, Unite 59, Wave 50, ... and our state markers 201-203) and hold the
# text's own condition in their steps (notes/bugs/rescue_20261126.md, keyword audit), so they are tested as keyword 0.
# g-engine-2 2026-11-27 (DZ-BT13: his 46 = [Fantome Skill], 47 his next; commander GO): our Harmony 46 -> 146 (ids-sprites
# map), 48 / 49 unused by us, 100-145 closed (self test checks 100). vgsim _gates_ok mirrors: 50 <= kw <= 99 or 146 <= kw <= 255
KW_OPEN = ((50, 99), (146, 255))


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
         '        CHECK(ms3_kw_active(0, ab, row) == 0 && t_ms3_kw_seen == 100, "+' + V + ': keyword 100 (outside our ranges) unchanged");\n'
         '        *(uint16_t *)(row + 0x18) = 146; t_ms3_kw_seen = 99;   /* +' + V + ' */\n'
         '        CHECK(ms3_kw_active(1, ab, row) == 1 && t_ms3_kw_seen == 0, "+' + V + ': keyword 146 (our Harmony since DZ-BT13) is tested as keyword 0");\n')):
        if c.count(old) != 1:
            raise SystemExit(f"author engine changed: monstrike_e3.c anchor not found: {old.strip()[:70]!r}")
        c = c.replace(old, old + new)
    ms.write_bytes(c.replace("\n", nl).encode("utf-8"))


# 1.8.32 (user 2026-11-29: "gyze is a double sided card so we should be able to flip him in the deck viewer"): our rows on the
# author's flip-pair table (vgr_flip.c g_vgrb_pairs; his faceview.c = the CARD DATA Flip button, W / pad RT, and back faces
# left out of the card lists). {front id, back id, note}: the FRONT is the card that is listed and put in decks.
# TRAPS (his vgrb_on_insert turns a BACK id into its front whenever it is put anywhere but a circle): a back id must never be a
# deck card (make_tester_addon ships it with copies 0 / deck_limit 0 / no pack, from sets/<set>/flip_faces).
# 2026-12-07 user "Yes, swap them" (g-text-only): the real card - Neon Gyze 26400 is the deck card (front, carries both faces' rows),
# Gyze 26401 the back face shown on VC after its Ultimate Stride (gunits.c / gc1.c Gyze pieces). Was (26401, 26400) view-only.
FLIP_PAIRS = ((26400, 26401, "G-BT14/001 Neon Gyze <-> G-BT14B/001 Dragon Deity of Destruction, Gyze (Ultimate Stride flip)"),)


def flip_pairs(src: Path, V):
    if not (src / "faceview.c").exists():
        raise SystemExit("author engine has no faceview.c (DZ-BT13.1.1+, his 10.6.243): no CARD DATA Flip button for FLIP_PAIRS")
    f = src / "vgr_flip.c"
    c = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in c else "\n"
    c = c.replace("\r\n", "\n")
    for a, b, _ in FLIP_PAIRS:      # author first: an id of ours must not already sit in his table
        if f"{a}u" in c or f"{b}u" in c:
            raise SystemExit(f"vgr_flip.c: flip pair id {a} / {b} is already in the author's table (renumber ours)")
    rows = "".join(f"    {{{a}u, {b}u}},       /* +{V}: {note} */\n" for a, b, note in FLIP_PAIRS)
    checks = "".join(f"    CHECK(vgrb_back_of({a}) == {b} && vgrb_front_of({b}) == {a} && vgrb_back_of({b}) == 0 && "
                     f'vgrb_front_of({a}) == 0, "+{V}: flip pair {a} -> {b} (ours)");\n' for a, b, _ in FLIP_PAIRS)
    for old, new in (
        ("    {11105u, 11106u},       /* D-VGR01/005 The Lonely Blade, Mira -> Spark of Light in Pitch Black, Mira (D-VGR01/005B) */\n",
         rows),
        ('          vgrb_front_of(11105) == 0 && vgrb_back_of(11104) == 0, "VGR B: flip pair 11105 -> 11106 only");\n', checks)):
        if c.count(old) != 1:
            raise SystemExit(f"author engine changed: vgr_flip.c anchor not found: {old.strip()[:70]!r}")
        c = c.replace(old, old + new)
    f.write_bytes(c.replace("\n", nl).encode("utf-8"))


def our_badge_code(package: Path, ours: int) -> int:
    """the code our badge `ours` ships with: make_tester_addon's badge_map (his badges first, ours after his last one, a
    same-name badge of his is his)"""
    sys.path.insert(0, str(HERE.parents[1] / "tools" / "mod_pipeline"))   # main (tools/addon) and benches (bench_x/addon) alike
    import build_text_icons
    his = json.loads((package / "data" / "icons" / "icons.json").read_text(encoding="utf-8")).get("badges", [])
    by_name, nxt, out = {b.get("name"): b["code"] for b in his}, max([b["code"] for b in his], default=49) + 1, {}
    for code, bname, src in build_text_icons.BADGES:
        if src.parent == build_text_icons.DONOR:
            continue
        if bname in by_name:
            out[code] = by_name[bname]
        else:
            out[code], nxt = nxt, nxt + 1
    return out.get(ours, ours)


def fastfwd_vf15(src: Path, V):
    """adopt-1400 (DZ-BT14.0.0, his 10.6.361 fastfwd.c `lazy` / `zones`): our gunits.c heart rows wrap FightTableAbility's vf15
    vtable slot (gu_zone_hook -> cont_zone_check 0x1400b03f0, which his `zones` part now detours, so the chain is slot -> ours ->
    his -> the game). Like the game's function, our wrapper never reads the record (gu_zone_orig(ability)), so his `lazy` loop may
    skip building it for our wrapper too, and his install note / self test accept the slot when it routes through ours to
    0x1400b03f0. Without this his self test fails "cont_zone_check (FightTableAbility vf15) is ours" and `lazy` builds every
    record. Author first: all his parts stay on; each anchor once (his file changed -> the build stops)."""
    if not (src / "fastfwd.c").exists():
        return
    p = src / "fastfwd.c"
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    c = raw.replace("\r\n", "\n")
    ours = "(check == (void *)gu_zone_hook && gu_zone_orig == (GuZoneFn)ffx_zone_fn)"
    for old, new in (
            ("            if (!built && check != ffx_zone_fn) { ffx_ref_init(rec, card); built = 1; }\n",
             f"            if (!built && check != ffx_zone_fn && !{ours}) {{ ffx_ref_init(rec, card); built = 1; }}   /* +{V}: gunits.c's vf15 wrapper reads no record either */\n"),
            ("    if (*(void **)RVA(0x1408026a8) != ffx_zone_fn)\n",
             "    if (*(void **)RVA(0x1408026a8) != ffx_zone_fn && *(void **)RVA(0x1408026a8) != (void *)gu_zone_hook)   /* +" + V + ": gunits.c heart rows */\n"),
            ('          *(void **)RVA(0x1408026a8) == (void *)RVA(0x1400b03f0), "card records v10.6.361: cont_zone_check (FightTableAbility vf15) is ours");\n',
             "          (*(void **)RVA(0x1408026a8) == (void *)RVA(0x1400b03f0) || (*(void **)RVA(0x1408026a8) == (void *)gu_zone_hook &&\n"
             "           gu_zone_orig == (GuZoneFn)RVA(0x1400b03f0))),   /* +" + V + ": behind gunits.c's heart-row wrapper */\n"
             '          "card records v10.6.361: cont_zone_check (FightTableAbility vf15) is ours");\n')):
        if c.count(old) != 1:
            raise SystemExit(f"fastfwd.c: anchor found {c.count(old)}x: {old[:80]!r}")
        c = c.replace(old, new)
    p.write_bytes(c.replace("\n", nl).encode("utf-8"))


def gguard_fixes(src: Path, V, package: Path):
    """bug-desk 2026-11-26 (user: "the g-guard icon is now force", "my g-guard is broken all together"):
    1. his v10.6.193 (DZ-BT12.3.0) made header circle 22 "in the Monster BOX" (monstrike_ab.c ms_ab_circle, never a G unit) as
       circle_hook's FIRST test, so our circle-22 block below it (gunits.c: a G guardian in the G zone while a G guard is asked
       for) was dead code: no G guardian row was ever in its zone (player pick and CPU alike). His test now answers for non-G
       cards only; G units fall through to ours (his test refuses G units itself, so his Monster BOX cards play as before).
    2. gunits.c's G tab label is text badge 60; his badges took 50-62 (60-62 Imaginary Gift: Force), ours ship after his."""
    p = src / "vgdd2_engine.c"
    c = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in c else "\n"
    c = c.replace("\r\n", "\n")
    old = "    if (code == 22) return ms_ab_circle(card);   /* v10.6.193 MS E2: header circle 22 = in its owner's Monster BOX (monstrike_ab.c) */\n"
    if c.count(old) != 1 or c.count("gunit_first_face_down(live)") != 1:
        raise SystemExit("author engine changed: circle_hook circle 22 anchor not found")
    c = c.replace(old, "    if (code == 22 && !msab_id_is_g(*(uint32_t *)card)) return ms_ab_circle(card);   /* v10.6.193 MS E2: header circle 22 = "
                       "in its owner's Monster BOX (monstrike_ab.c); +" + V + ": a G unit (G guardian) goes on to gunits.c's circle 22 below */\n")
    proto = "static uint8_t ms_ab_circle(void *rec);"
    if c.count(proto) != 1:
        raise SystemExit("author engine changed: ms_ab_circle prototype not found")
    c = c.replace(proto, proto + "\nstatic int msab_id_is_g(uint32_t id);   /* +" + V + ": monstrike_ab.c, a G unit by card id (circle 22 split) */", 1)
    p.write_bytes(c.replace("\n", nl).encode("utf-8"))
    code = our_badge_code(package, 60)
    g = src / "gunits.c"
    t = g.read_bytes().decode("utf-8")
    nlg = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    if "gp_tab_label[] = {0xE06E, 0x003C, 0};" not in t:      # the testers' pinned gunits.c has no tab label (button)
        print("G guard fixes: circle 22 split (G units -> gunits.c); no G tab label in this gunits.c")
        return
    for old, new in (("static const wchar_t gp_tab_label[] = {0xE06E, 0x003C, 0};",
                      f"static const wchar_t gp_tab_label[] = {{0xE06E, 0x{code:04X}, 0}};   /* +{V}: our G Guardian badge as shipped ({code}) */"),
                     ("gp_tab_label[1] == 0x3C &&", f"gp_tab_label[1] == 0x{code:X} &&")):
        if t.count(old) != 1:
            raise SystemExit(f"gunits.c changed: G tab anchor not found: {old[:60]!r}")
        t = t.replace(old, new)
    g.write_bytes(t.replace("\n", nlg).encode("utf-8"))
    print(f"G guard fixes: circle 22 split (G units -> gunits.c), G tab badge {code}")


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


# Port trap (g-engine-2 2026-11-27: DZ-BT13 changed his exfmt.c / legion.c / dzbt11_e4.c and our whole-file copies would
# have dropped the ranked ban, the cut-in voice claim and his action 963). Every file we copy whole over his (OUR_FILES,
# FAN_FILES, addon_gpieces.G_FILES) is pinned to the sha1 (LF) of HIS version we last read; a changed file of his stops
# the build until someone carries his change over (author_calls_in_ours) or takes his file, then updates the pin.
HIS_REVIEWED = {   # DZ-BT13.0.5 (his engine 10.6.229)
    "approxfix.c": "6bf87a2b5298", "bt12_e1.c": "cbfd11b8d730", "dzbt10_e3.c": "d4f9bdce4e61", "dzbt11_e4.c": "d0d5bd5c913f",
    "eb09.c": "313f7328d7f8", "namesel.c": "9fe0c64ba506", "navlimit.c": "a5e42c36a464", "nounlock.c": "b43d2f368035",
    "oncebattle.c": "5be0e1813c6f", "oppbind.c": "9fb57e323338", "optrows.c": "ec45fc436257", "otherev.c": "25dce65cc08e",
    "declare.c": "b63ae69c3399", "replay.c": "e9ae13e2945a",   # DZ-BT14.0.0 (adopt-1400 2026-12-14): his 10.6.363-365 (study.c live boards, kind-0 concede, seek timing) merged into merged_his/replay.c by git merge-file, 0 conflicts (was 0d21db0a3799); DZ-BT13.5.5 (adopt-1355 2026-12-11): his 10.6.351 roomfast.c rf_frame() line carried into merged_his/replay.c by git merge-file, 0 conflicts; was 9b1cd453d9c3.  # DZ-BT13.5.3 (adopt-1353 2026-12-10): his 10.6.348 livewatch.c (lw_watch, rp_lw_launch, rp_lw_rearm, lw_frame) carried into merged_his/replay.c by git merge-file; was 99ac746546f0. (adopt-1335 2026-12-07): his 10.6.324 replay art-pick search (rp_art_search / rp_eg_base_ids + self test) carried into merged_his/replay.c by diff3, 0 conflicts; was 58419c659a89.  # DZ-BT13.3.4 (adopt-1334 2026-12-06): his 10.6.311 nettime.c nt_frame + 10.6.312 ftmusic.c ft_frame (2 prototypes, 2 GUARDED lines) carried into merged_his/replay.c; was 10a95f949ef8.  # DZ-BT13.3.3 (adopt-1333 2026-12-06): his 10.6.310 cpushare.c calls (3 prototypes, cs_fight_setup / cs_decision / cs_fight_end) carried into merged_his/replay.c; was 3b8eb2f55f30.  # DZ-BT13.3.2 (adopt-1332 2026-12-05): his 10.6.306/307 fastfwd.c hooks (ff_loop_begin / ff_frame_end / ff_vol_frame) carried into merged_his/replay.c by diff3, 1 conflict (our ap_fighting check kept); was 4b41be1fcdcd.  # DZ-BT13.3.1 (adopt-13.3.1): his declare.c = ours byte for byte (he took our Magus fix; was a02380d59de6); his replay.c 10.6.280 vintrules lines (ours had them) + 10.6.290 randcpu rc_is_random / rc_menu_frame carried into merged_his/replay.c (was 1dcf5f7abb5e).   # DZ-BT13.2.3 (his 10.6.271 Discord dr_frame + 10.6.274 bar fold): merged_his/replay.c = our 13.2.2 build (vt94 src) diff3 his 13.2.2 -> 13.2.3, 4 conflicts resolved by hand; was b029ab382373   # replay.c: DZ-BT13.2.2 (his 10.6.267 Open Folder: 2 lines carried by author_calls_in_ours); DZ-BT13.1.2 (his 10.6.244 padnav.c calls, carried by author_calls_in_ours)
    "unlocktarget.c": "abc648b5e330", "voicegroups.c": "9340767d3c9c",
    # DZ-BT13.2.1 (his 10.6.264, donor-13.2.1 2026-11-30): approxfix.c / oppbind.c = comment changes only (ours already says
    # 909 = delete.c); delete.c = his (our BT16 PR: not copied, his wiring); dzbt11_e4.c = his 10.6.256-258 (G_FILES copy from engine_g_test)
    "delete.c": "ffbf539fbecc",   # DZ-BT14.0.0: + his dzbt14_e6_act_usable (status 757) in ab_usable; his file used as it is (was 4415ce537ca5)
    # DZ-BT13.3.4 (his 10.6.316, our PR 24): eb09.c / nounlock.c = comments + his bt17 labels (ours have the calls); bt17.c = ours
    # minus our G-era Limit Break 4 ids, his "if (!l) return 0;" guard taken into engine/src/bt17.c
    "bt17.c": "bb9ebeff776b"}
# DZ-BT14.0.0: dzbt11_e4.c his dzbt14_e6_perx line merged into engine_g_test/dzbt11_e4.c (was 55dd26811ad0)
# DZ-BT13.3.2: dzbt11_e4.c his v10.6.294 (dzbt13_e5_perx before dzbt12_e5_perx) merged into engine_g_test/dzbt11_e4.c (our gc1 call kept); was 478393f8f17c


def his_whole_files_reviewed(package: Path):
    import hashlib
    import addon_gpieces
    eng = package / "source" / "engine"
    bad = []
    his_pr24 = '#include "bt17.c"' in (eng / "vgdd2_engine.c").read_text(encoding="utf-8", errors="replace")
    for f in sorted(set(OUR_FILES) | set(FAN_FILES) | set(addon_gpieces.G_FILES)):
        p = eng / f
        if not p.exists() or (his_pr24 and f in HIS_PR24_FILES):   # DZ-BT13.3.4: his pr04.c / csleevesub.c are used, not ours
            continue
        h = hashlib.sha1(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]
        if HIS_REVIEWED.get(f) != h:
            bad.append(f"{f}: his {h}, reviewed {HIS_REVIEWED.get(f)}")
    # DZ-BT13.2.1: his dzbt11_e4.c 10.6.256-258 must be in the G test copy we ship (addon_gpieces.GTEST)
    if "g_x4_rdlist_ok" not in (addon_gpieces.GTEST / "dzbt11_e4.c").read_text(encoding="utf-8", errors="replace"):
        bad.append(f"dzbt11_e4.c: {addon_gpieces.GTEST} lacks his 10.6.256-258 (g_x4_rdlist_ok): merge it there first")
    if bad:
        raise SystemExit("author changed files we copy whole over his (carry his change over, then update HIS_REVIEWED):\n  "
                         + "\n  ".join(bad))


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
    LF = chr(10)
    if '#include "egalt.c"' in (src / "vgdd2_engine.c").read_text(encoding="utf-8", errors="replace"):
        # DZ-BT13.3.0: egalt.c / csleeve.c + the skins.c list base are HIS (our PR 20, his 10.6.279): partalt.c only
        egalt_edit(src, "vgdd2_engine.c", [
            ("static void install_abilitypool(void);" + LF, "static void install_abilitypool(void);" + LF +
             "static void install_partalt(void);   /* +" + V + ": partalt.c */" + LF + "static void self_test_partalt(void);" + LF),
            ('#include "abilitypool.c"' + LF, '#include "abilitypool.c"' + LF +
             '#include "partalt.c"   /* +' + V + ': a 2nd Japanese spelling for an add-on name part (Witch) */' + LF),
            ("    install_abilitypool();" + LF, "    install_abilitypool();" + LF +
             "    install_partalt();        /* +" + V + ": partalt.c (name compares 0x1401257e0 / 0x140119a80) */" + LF),
            ("    self_test_abilitypool();" + LF, "    self_test_abilitypool();" + LF + "    self_test_partalt();" + LF)])
        # adopt-1400 (user 2026-12-14 screenshot: Tokens tab of a Zerith deck listed the unit printings DZ-BT14/016, FFR16, SR32,
        # SEC08, DSR01): his D-PR/1673 TOKEN has the same name as those units, and eg_printings took every card of the name. The
        # pick is an id swap at token creation, so a unit printing would make the token that grade 3 unit. Same master type only.
        egalt_edit(src, "egalt.c", [
            ("            if (m && wcscmp(m, nm) == 0) out[n++] = id;" + LF,
             "            if (m && wcscmp(m, nm) == 0 && eg_type_fn(id) == eg_type_fn(base)) out[n++] = id;   /* +" + V +
             ": same master type only (a token never takes a unit printing of its name) */" + LF)])
        return
    egalt_skins(src, V)
    egalt_edit(src, "vgdd2_engine.c", [
        ("static void install_abilitypool(void);" + LF,
         "static void install_abilitypool(void);" + LF + "static void install_egalt(void);   /* +" + V + ": egalt.c */" + LF +
         "static void self_test_egalt(void);" + LF + "static void install_csleeve(void);   /* +" + V + ": csleeve.c */" + LF +
         "static void self_test_csleeve(void);" + LF + "static void install_partalt(void);   /* +" + V + ": partalt.c */" + LF +
         "static void self_test_partalt(void);" + LF),
        ('#include "abilitypool.c"' + LF, '#include "abilitypool.c"' + LF + '#include "egalt.c"   /* +' + V + ': Energy Generator / Tokens tabs */' + LF +
         '#include "csleeve.c"   /* +' + V + ': custom sleeve pictures */' + LF +
         '#include "partalt.c"   /* +' + V + ': a 2nd Japanese spelling for an add-on name part (Witch) */' + LF),
        ("    install_abilitypool();" + LF, "    install_abilitypool();" + LF + "    install_egalt();          /* +" + V + ": egalt.c, after sealed.c's token readers */" + LF +
         "    install_csleeve();        /* +" + V + ": csleeve.c, after egalt.c and skins.c */" + LF +
         "    install_partalt();        /* +" + V + ": partalt.c (name compares 0x1401257e0 / 0x140119a80) */" + LF),
        ("    self_test_abilitypool();" + LF, "    self_test_abilitypool();" + LF + "    self_test_egalt();" + LF + "    self_test_csleeve();" + LF +
         "    self_test_partalt();" + LF)])


def csleeve_sub_files(src: Path, V):
    """ours 2026-12-03 (user: custom sub sleeves; our fighters' deck names instead of EASY ... VERY HARD): csleevesub.c and
    cpudecknames.c go in after his csleeve.c (DZ-BT13.3.0+: egalt.c / csleeve.c are his = our PR 20). His egalt.c gets the
    " ss=" pick (EgPick.ss, parse, format) and routes CHANGE ACCESSORIES list 2 (Sub Sleeves) to csleevesub.c's css_sw.
    2026-12-04: vintage decks get the Sub Sleeves tab (g_acc_vsub in his skins.c, read by egalt.c's tab count / eg_list_of
    and skins.c's Fighter list; his self tests run with it off); csleevesub.c also carries the picks to a re-saved deck."""
    LF = chr(10)
    if '#include "egalt.c"' not in (src / "vgdd2_engine.c").read_text(encoding="utf-8", errors="replace"):
        raise SystemExit("csleeve_sub_files: his egalt.c / csleeve.c are not in this author engine (DZ-BT13.3.0+ needed)")
    if '#include "csleevesub.c"' in (src / "vgdd2_engine.c").read_text(encoding="utf-8", errors="replace"):
        # DZ-BT13.3.4 (his 10.6.316, our PR 24): csleevesub.c + its egalt.c / skins.c edits are HIS (vintage Sub Sleeves tab off:
        # CSS_VINTAGE_TAB 0, it shares the tab layout with his ftmusic.c tab): only our cpudecknames.c goes in, after his csleevesub.c
        egalt_edit(src, "vgdd2_engine.c", [
            ("static void self_test_csleeve_sub(void);" + LF, "static void self_test_csleeve_sub(void);" + LF +
             "static void install_cpu_decknames(void);   /* +" + V + ": cpudecknames.c */" + LF + "static void self_test_cpu_decknames(void);" + LF),
            ('#include "csleevesub.c"   /* v10.6.316 vintage Legion PR (Tristen): custom SUB sleeve pictures (after csleeve.c) */' + LF,
             '#include "csleevesub.c"   /* v10.6.316 vintage Legion PR (Tristen): custom SUB sleeve pictures (after csleeve.c) */' + LF +
             '#include "cpudecknames.c" /* +' + V + ': our fighters\' deck names on the CPU FIGHT screen (after cpuversion.c, cpubutton.c, csleevesub.c) */' + LF),
            ("    install_csleeve_sub();    /* v10.6.316 vintage Legion PR (Tristen): csleevesub.c, after csleeve.c */" + LF,
             "    install_csleeve_sub();    /* v10.6.316 vintage Legion PR (Tristen): csleevesub.c, after csleeve.c */" + LF +
             "    install_cpu_decknames();  /* +" + V + ": cpudecknames.c (near hooks 0x1401F0C7E / 0x1401EEF28: after egalt.c) */" + LF),
            ("    self_test_csleeve_sub(); /* v10.6.316 vintage Legion PR (Tristen) */" + LF,
             "    self_test_csleeve_sub(); /* v10.6.316 vintage Legion PR (Tristen) */" + LF + "    self_test_cpu_decknames();   /* +" + V + " */" + LF)])
        gsub_edits(src, "+" + V)   # 2026-12-14: vintage decks with G units get his Sub Sleeves tab (until he merges it, v10.6.379)
        return
    egalt_edit(src, "vgdd2_engine.c", [
        ("static void self_test_csleeve(void);" + LF, "static void self_test_csleeve(void);" + LF +
         "static void install_csleeve_sub(void);   /* +" + V + ": csleevesub.c */" + LF + "static void self_test_csleeve_sub(void);" + LF +
         "static void install_cpu_decknames(void);   /* +" + V + ": cpudecknames.c */" + LF + "static void self_test_cpu_decknames(void);" + LF),
        ('#include "csleeve.c"      /* v10.6.279: custom sleeve pictures (after egalt.c) */' + LF,
         '#include "csleeve.c"      /* v10.6.279: custom sleeve pictures (after egalt.c) */' + LF +
         '#include "csleevesub.c"   /* +' + V + ': custom SUB sleeve pictures (after csleeve.c) */' + LF +
         '#include "cpudecknames.c" /* +' + V + ': our fighters\' deck names on the CPU FIGHT screen (after cpuversion.c, cpubutton.c, csleevesub.c) */' + LF),
        ("    install_csleeve();        /* v10.6.279: csleeve.c, after egalt.c */" + LF,
         "    install_csleeve();        /* v10.6.279: csleeve.c, after egalt.c */" + LF +
         "    install_csleeve_sub();    /* +" + V + ": csleevesub.c, after csleeve.c */" + LF +
         "    install_cpu_decknames();  /* +" + V + ": cpudecknames.c (near hooks 0x1401F0C7E / 0x1401EEF28: after egalt.c) */" + LF),
        ("    self_test_csleeve();" + LF, "    self_test_csleeve();" + LF + "    self_test_csleeve_sub();" + LF +
         "    self_test_cpu_decknames();" + LF)])
    egalt_edit(src, "egalt.c", [
        ("char sl[64]; } EgPick;", "char sl[64]; char ss[64]; } EgPick;"),   # +V: ss = csleevesub.c's sub sleeve picture
        ("                k->sl[j] = 0;" + LF + "                p--;" + LF + "            }" + LF,
         "                k->sl[j] = 0;" + LF + "                p--;" + LF + "            }" + LF +
         "            else if (strncmp(p + 1, \"ss=\", 3) == 0) {   /* +" + V + " csleevesub.c: custom SUB sleeve file */" + LF +
         "                size_t j = 0;" + LF +
         "                for (p += 4; *p && *p != ' ' && j + 1 < sizeof k->ss; p++) k->ss[j++] = *p;" + LF +
         "                k->ss[j] = 0;" + LF + "                p--;" + LF + "            }" + LF),
        ('        if (k->sl[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " sl=%s", k->sl);' + LF,
         '        if (k->sl[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " sl=%s", k->sl);' + LF +
         '        if (k->ss[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " ss=%s", k->ss);   /* +' + V + ' csleevesub.c */' + LF),
        ("static int cs_sw(Regs *r, int sw);", "static int css_sw(Regs *r, int sw);   /* +" + V + " csleevesub.c: Sub Sleeves (list 2) */" + LF +
         "static int cs_sw(Regs *r, int sw);"),
        ("    if (v == 1 && cs_sw(r, sw)) return 0;" + LF, "    if (v == 1 && cs_sw(r, sw)) return 0;" + LF +
         "    if (v == 2 && css_sw(r, sw)) return 0;   /* +" + V + " csleevesub.c */" + LF),
        # 2026-12-04 vintage decks get the Sub Sleeves tab: tab k = list k when csleevesub.c set g_acc_vsub (skins.c below)
        ("    return 7 + (fmt == 1) + n;", "    return 7 + (fmt == 1 || g_acc_vsub) + n;   /* +" + V + " csleevesub.c: vintage Sub Sleeves tab */"),
        ("    return k + (k >= 2 && *(const int32_t *)(obj + EG_FMT) == 2);",
         "    return k + (!g_acc_vsub && k >= 2 && *(const int32_t *)(obj + EG_FMT) == 2);   /* +" + V + " */"),
        ("    int n = 7 + (*(const int32_t *)(obj + EG_FMT) == 1);",
         "    int n = 7 + (*(const int32_t *)(obj + EG_FMT) == 1 || g_acc_vsub);   /* +" + V + " */")])
    egalt_edit(src, "skins.c", [
        ("static int g_acc_list_base = 0x4390;", "static int g_acc_vsub;   /* +" + V + " csleevesub.c: vintage decks get the Sub Sleeves tab too (tab k = list k) */" +
         LF + "static int g_acc_list_base = 0x4390;"),
        ("    k = kind + (kind >= 2 && *(const int32_t *)(s + 0x4380) == 2);",
         "    k = kind + (!g_acc_vsub && kind >= 2 && *(const int32_t *)(s + 0x4380) == 2);   /* +" + V + " csleevesub.c vintage tab */")])
    egalt_edit(src, "vgdd2_engine.c", [   # his checks are the game's 7-tab vintage mapping: run them with the flag off
        ("self_test_skins();", "{ int vs0 = g_acc_vsub; g_acc_vsub = 0; self_test_skins(); g_acc_vsub = vs0; }"),
        ("    self_test_egalt();" + LF, "    { int vs0 = g_acc_vsub; g_acc_vsub = 0; self_test_egalt(); g_acc_vsub = vs0; }   /* +" + V + " */" + LF)])


def gsub_edits(src: Path, T):
    """2026-12-14 (user: "now that there is gunits can they do the second sleeves for their gunits?"): his csleevesub.c's vintage
    Sub Sleeves tab (CSS_VINTAGE_TAB 0 since his 10.6.316) comes back PER DECK: only a vintage deck with G units in its G deck
    (record +0x15C) gets it, switched at egalt.c's eg_screen_setup. T = the comment tag ("+vt153" here, "v10.6.379" in the PR:
    tools/mod_pipeline/make_upstream_gsub.py). Skipped when his source has it already."""
    LF = chr(10)
    if "css_vsub_for" in (src / "csleevesub.c").read_text(encoding="utf-8", errors="replace"):
        return
    egalt_edit(src, "csleevesub.c", [
        (" * (CSS_VINTAGE_TAB 0), the custom sub sleeves are for Standard decks. The deck record's sub sleeve is" + LF,
         " * (CSS_VINTAGE_TAB 0); since " + T + " a vintage deck WITH G units gets it (its G zone card backs), others still not." + LF +
         " * The deck record's sub sleeve is" + LF),
        ("#define CSS_VINTAGE_TAB 0   /* v10.6.316 (at the merge): OFF. Every player's vintage decks would get a Sub Sleeves tab that no vintage" + LF +
         "                             * fight reads (no ride deck / G zone there), and it reshapes the same tab layout as ftmusic.c's tab." + LF +
         "                             * 1 = install_vintage_sub_tab as the PR had it (for when vintage decks get a ride deck or G zone). */" + LF,
         "#define CSS_VINTAGE_TAB 1   /* v10.6.316 (at the merge): 0 = OFF, every player's vintage decks got a Sub Sleeves tab that no vintage" + LF +
         "                             * fight read, and it reshapes the same tab layout as ftmusic.c's tab. " + T + ": 1 = per deck" + LF +
         "                             * (css_vsub_for): only a vintage deck with G units gets the tab, the others keep the game's 7 tabs. */" + LF),
        ("static int install_vintage_sub_tab(void)" + LF + "{" + LF +
         "    uint8_t v = CSS_VS_NEVER;" + LF + "    int i, ok = 1;" + LF + "    if (!g_eg_tabs_on) return 0;" + LF +
         "    for (i = 0; i < 10; i++) if (memcmp(RVA(css_vs[i].va), css_vs[i].b, css_vs[i].len) != 0) return 0;" + LF +
         "    for (i = 0; i < 10; i++) ok &= eg_write(css_vs[i].va + css_vs[i].len - 1, &v, 1) != 0;" + LF +
         "    g_acc_vsub = 1;   /* the patched compares never match: egalt / skins.c read tab k as list k too */" + LF +
         "    return ok;" + LF + "}" + LF,
         "static int g_css_vs_ok, g_css_vs_logs;   /* " + T + ": the 10 compares are the game's, css_vsub_set switches them per deck */" + LF + LF +
         "static int install_vintage_sub_tab(void)" + LF + "{" + LF + "    int i;" + LF + "    if (!g_eg_tabs_on) return 0;" + LF +
         "    for (i = 0; i < 10; i++) if (memcmp(RVA(css_vs[i].va), css_vs[i].b, css_vs[i].len) != 0) return 0;" + LF +
         "    return g_css_vs_ok = 1;" + LF + "}" + LF + LF +
         "/* " + T + ": on = tab k = list k (the 10 compares never match; egalt.c / skins.c read g_acc_vsub), off = the game's 7 vintage tabs */" + LF +
         "static int css_vsub_set(int on)" + LF + "{" + LF +
         "    uint8_t v = on ? CSS_VS_NEVER : 2;" + LF + "    int i, ok = 1;" + LF + "    if (!g_css_vs_ok) return 0;" + LF +
         "    if (on == g_acc_vsub) return 1;                /* no code write while the state stays (every Standard deck) */" + LF +
         "    for (i = 0; i < 10; i++) ok &= eg_write(css_vs[i].va + css_vs[i].len - 1, &v, 1) != 0;" + LF +
         "    g_acc_vsub = on;" + LF +
         "    if (!ok) elog(\"csleeve: vintage Sub Sleeves tab: a code write failed (the compares are mixed)\");" + LF +
         "    return ok;" + LF + "}" + LF + LF +
         "/* " + T + ", from egalt.c's eg_screen_setup (once per screen + deck, before the tab count; CHANGE ACCESSORIES' setup vf13" + LF +
         " * 0x1401c7c20 runs it before its update / draw read the compares): the Sub Sleeves tab for a vintage deck only when it has" + LF +
         " * G units. Its fights fill the G zone (0x12) from record +0x15C in every format (0x140136fb1 -> 0x140137760: 16 slots," + LF +
         " * 0 = empty) and draw those card backs from +0x148 (0x14033ee26 above). */" + LF +
         "static int css_has_g(const uint8_t *rec)" + LF + "{" + LF +
         "    const uint32_t *s = (const uint32_t *)(rec + 0x15C);" + LF + "    int i;" + LF +
         "    for (i = 0; i < 16; i++) if (s[i]) return 1;" + LF + "    return 0;" + LF + "}" + LF + LF +
         "static void css_vsub_for(const uint8_t *obj)" + LF + "{" + LF +
         "    int vint = *(const int32_t *)(obj + EG_FMT) == 2, on = vint && css_has_g(obj + EG_DECK);" + LF +
         "    if (css_vsub_set(on) && vint && g_css_vs_logs++ < 20)" + LF +
         "        elog(\"csleeve: vintage deck %s G units: Sub Sleeves tab %s\", on ? \"with\" : \"without\", on ? \"on\" : \"off\");" + LF +
         "}" + LF),
        ("         !CSS_VINTAGE_TAB ? \"off (CSS_VINTAGE_TAB 0)\" : i ? \"on (tab k = list k for every deck)\" :" + LF +
         "         g_acc_vsub ? \"OFF (a write failed: mixed)\" : \"OFF (the game's code is not as expected)\");" + LF,
         "         !CSS_VINTAGE_TAB ? \"off (CSS_VINTAGE_TAB 0)\" : i ? \"per deck (a vintage deck with G units: tab k = list k)\" :" + LF +
         "         \"OFF (the game's code is not as expected)\");" + LF),
        ("static void self_test_csleeve_carry(void)" + LF + "{" + LF,
         "#if CSS_VINTAGE_TAB" + LF +
         "static int css_vs_all(int never)   /* " + T + ": the 10 compares all patched (never) / all the game's */" + LF + "{" + LF +
         "    int i, all = 1;" + LF +
         "    for (i = 0; i < 10; i++)" + LF +
         "        all &= never ? RVA(css_vs[i].va)[css_vs[i].len - 1] == CSS_VS_NEVER : memcmp(RVA(css_vs[i].va), css_vs[i].b, css_vs[i].len) == 0;" + LF +
         "    return all;" + LF + "}" + LF + LF +
         "/* " + T + ": the tab follows the deck (egalt.c's tab count hook -> eg_screen_setup -> css_vsub_for), and the game reads it */" + LF +
         "static void self_test_css_vsub(void)" + LF + "{" + LF +
         "    static const uint8_t gz[6] = {0x66, 0x83, 0xF8, 0x12, 0x74, 0x26}, rd[7] = {0x48, 0x8D, 0x8D, 0x18, 0x01, 0x00, 0x00};" + LF +
         "    uint8_t *obj = (uint8_t *)calloc(1, EG_NEW_SIZE), stack[0x100];" + LF +
         "    uint32_t *g;" + LF +
         "    EgDetectFn d0 = eg_detect_fn;" + LF +
         "    int mb0 = g_eg_mus_block, fd0 = g_ft_data, k0[3];" + LF +
         "    Regs r;" + LF +
         "    CHECK(memcmp(RVA(0x14033edf3), gz, 6) == 0 && memcmp(RVA(0x14033ee1f), rd, 7) == 0 && cs_calls(0x140136fb1, 0x140137760) &&" + LF +
         "          cs_calls(0x1401377a5, 0x1402ce5f0), \"vintage Sub Sleeves tab: the game fills the G zone from record +0x15C in every format, \"" + LF +
         "          \"its card backs (zone 0x12) are the sub sleeve read 0x14033ee26\");" + LF +
         "    if (!obj) return;" + LF +
         "    g = (uint32_t *)(obj + EG_DECK + 0x15C);" + LF +
         "    memcpy(k0, g_eg_kind, sizeof k0);" + LF +
         "    eg_detect_fn = t_eg_detect; t_eg_has_eg = 0; t_eg_ntok = 0;" + LF +
         "    g_eg_mus_block = 1;" + LF +
         "    memset(&r, 0, sizeof r); memset(stack, 0, sizeof stack);" + LF +
         "    r.r12 = (uint64_t)obj; r.rsp = (uint64_t)stack;" + LF +
         "    *(int32_t *)(obj + EG_FMT) = 2; *(int32_t *)(obj + EG_KIND) = 2;" + LF +
         "    g[5] = 4242;                                   /* a G unit in G deck slot 5 */" + LF +
         "    g_eg_obj = NULL; eg_tabs_cb(&r);" + LF +
         "    CHECK(r.rax == 8 && g_acc_vsub && css_vs_all(1) && eg_list_of(obj) == 2," + LF +
         "          \"vintage Sub Sleeves tab: a vintage deck with a G unit -> 8 tabs, tab 2 = Sub Sleeves (list 2), the 10 compares never match\");" + LF +
         "    g[5] = 0;" + LF +
         "    g_eg_obj = NULL; eg_tabs_cb(&r);" + LF +
         "    CHECK(r.rax == 7 && !g_acc_vsub && css_vs_all(0) && eg_list_of(obj) == 3," + LF +
         "          \"vintage Sub Sleeves tab: a vintage deck without G units -> the game's 7 tabs, tab 2 = list 3, the compares back\");" + LF +
         "    *(int32_t *)(obj + EG_FMT) = 1; g[0] = 4242;" + LF +
         "    g_eg_obj = NULL; eg_tabs_cb(&r);" + LF +
         "    CHECK(r.rax == 8 && !g_acc_vsub && css_vs_all(0) && eg_list_of(obj) == 2," + LF +
         "          \"vintage Sub Sleeves tab: a Standard deck with a G deck -> the game's 8 tabs, the compares untouched\");" + LF +
         "    if (g_ft_screen_on) {                          /* Final Turn Music stays the last tab */" + LF +
         "        g_eg_mus_block = 0; g_ft_data = 1;" + LF +
         "        *(int32_t *)(obj + EG_FMT) = 2; *(int32_t *)(obj + EG_KIND) = 8;" + LF +
         "        g_eg_obj = NULL; eg_tabs_cb(&r);" + LF +
         "        CHECK(r.rax == 9 && g_eg_kind[0] == EG_K_MUS && eg_list_of(obj) == 8," + LF +
         "              \"vintage Sub Sleeves tab: a vintage G deck + Final Turn Music -> 9 tabs, tab 8 = the music (list 8)\");" + LF +
         "        g[0] = 0; *(int32_t *)(obj + EG_KIND) = 7;" + LF +
         "        g_eg_obj = NULL; eg_tabs_cb(&r);" + LF +
         "        CHECK(r.rax == 8 && g_eg_kind[0] == EG_K_MUS && eg_list_of(obj) == 8," + LF +
         "              \"vintage Sub Sleeves tab: a vintage deck without G units + Final Turn Music -> 8 tabs, tab 7 = the music (list 8)\");" + LF +
         "    } else elog(\"self test: vintage Sub Sleeves tab: Final Turn Music checks skipped (ftmusic.c's tab is off)\");" + LF +
         "    css_vsub_set(0);" + LF +
         "    g_eg_obj = NULL; eg_detect_fn = d0; g_eg_mus_block = mb0; g_ft_data = fd0;" + LF +
         "    memcpy(g_eg_kind, k0, sizeof k0);" + LF +
         "    free(obj);" + LF + "}" + LF +
         "#endif" + LF + LF +
         "static void self_test_csleeve_carry(void)" + LF + "{" + LF),
        ("    for (i = 0; i < 10; i++) all &= RVA(css_vs[i].va)[css_vs[i].len - 1] == CSS_VS_NEVER;" + LF +
         "    CHECK(g_acc_vsub && all, \"vintage Sub Sleeves tab: the 10 tab -> list compares patched (vintage = Standard)\");" + LF,
         "    for (i = 0; i < 10; i++) all &= memcmp(RVA(css_vs[i].va), css_vs[i].b, css_vs[i].len) == 0;" + LF +
         "    CHECK(g_css_vs_ok && !g_acc_vsub && all, \"vintage Sub Sleeves tab (" + T + "): the game's 10 tab -> list compares found, as they are \"" + LF +
         "          \"until a vintage deck with G units opens\");" + LF +
         "    self_test_css_vsub();" + LF),
        ("        CHECK(css_fight(fighter + 0x118) == 42, \"csleeve sub: fight card backs, a CPU -> 42\");" + LF,
         "        CHECK(css_fight(fighter + 0x118) == 42, \"csleeve sub: fight card backs, a CPU -> 42\");" + LF +
         "        *(int32_t *)(fighter + 0x118 + 0x1D4) = 2; *(int32_t *)(fighter + 0x10C) = 0;   /* " + T + ": a vintage deck */" + LF +
         "        CHECK(css_fight(fighter + 0x118) == 344, \"csleeve sub: fight card backs, my vintage deck (its G zone) -> 344, no format test\");" + LF)])
    egalt_edit(src, "egalt.c", [
        ("/* the screen's deck is (re)read: at count(8) (the list builder, first) and at the tab setup; once per screen + deck */" + LF,
         "static void css_vsub_for(const uint8_t *obj);   /* " + T + " csleevesub.c: the vintage Sub Sleeves tab, per deck */" + LF + LF +
         "/* the screen's deck is (re)read: at count(8) (the list builder, first) and at the tab setup; once per screen + deck */" + LF),
        ("    if (fmt == 1 || fmt == 2) has_eg = eg_detect_fn(obj + EG_DECK, fmt, g_eg_tok, &ntok);" + LF,
         "    if (fmt == 1 || fmt == 2) has_eg = eg_detect_fn(obj + EG_DECK, fmt, g_eg_tok, &ntok);" + LF +
         "    css_vsub_for(obj);   /* " + T + " csleevesub.c: a vintage deck with G units gets the Sub Sleeves tab (before eg_layout) */" + LF)])


def egalt_edit(src: Path, name, pairs):
    """Each anchor once, the file's own line endings kept (egalt_files, make_upstream_egalt.py)."""
    LF, CRLF = chr(10), chr(13) + chr(10)
    f = src / name
    raw = f.read_bytes().decode("utf-8")
    nl = CRLF if CRLF in raw else LF
    c = raw   # 2026-12-14: first as the bytes are, so a mixed file (his egalt.c) keeps every line's own ending
    for old, new in pairs:
        if c.count(old.replace(LF, nl)) != 1:
            break
        c = c.replace(old.replace(LF, nl), new.replace(LF, nl), 1)
    else:
        f.write_bytes(c.encode("utf-8"))
        return
    c = raw.replace(CRLF, LF)
    for old, new in pairs:
        if c.count(old) != 1:
            raise SystemExit(f"egalt: {name}: anchor not found once: {old[:60]!r}")
        c = c.replace(old, new, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))


def egalt_skins(src: Path, V):
    """Their skins.c reads the accessory lists through g_acc_list_base (egalt.c moves them to +0x8fd0)."""
    LF = chr(10)
    egalt_edit(src, "skins.c", [
        ("#define SK_ACC_INIT      0x1401c7c20ull" + LF,
         "#define SK_ACC_INIT      0x1401c7c20ull" + LF +
         "static int g_acc_list_base = 0x4390;   /* +" + V + ": egalt.c moves the category lists to +0x8fd0 */" + LF),
        ("e = s + 0x4390 + (size_t)k * 0x28;", "e = s + g_acc_list_base + (size_t)k * 0x28;"),
        ("uint8_t *e = self + 0x4390 + SK_ACC_FIGHTER * 0x28;", "uint8_t *e = self + g_acc_list_base + SK_ACC_FIGHTER * 0x28;"),
        ("uint8_t *s = (uint8_t *)calloc(1, 0x9000), *list", "uint8_t *s = (uint8_t *)calloc(1, 0x9200), *list"),
        ("uint8_t *e = s + 0x4390 + 7 * 0x28;", "uint8_t *e = s + g_acc_list_base + 7 * 0x28;")])


def cardfilter_files(src: Path, V):
    """cardfilter.c (ours 2026-11-30, user: Touken Ranbu missing from the card filter's Clan section): Cray Elemental (1) and
    Touken Ranbu (27) after Neo Nectar (its clan logo = our sheet 9 sprite, addon_install.clan_logo_step). It patches his
    deckplus.c near layout (section 8) and uses collabnat.c's sheet getter type:
    when his pieces it relies on change, the build stops here instead of patching blind (the engine also byte-checks)."""
    need = {"deckplus.c": ["static uint8_t *g_dp_near;", "static int g_dp_msf_on;", "static void *dp_near_data(size_t size)",
                           "static int dp_call_redirect(uint64_t site, uint64_t target, void *fn)", "newlay = (int32_t *)g_dp_near;",
                           "memcpy(newlay, lay, 9 * 32);", "lay[8 * 8] != 11"],
            "collabnat.c": ["typedef uint8_t *(*CnSheetFn)(int id);"],   # 2026-11-30: our sheet 9 clan logo, no longer his flag
            "packfilter.c": ["typedef uint8_t (*PfSetFn)(uint8_t *f, int cat, int bit, uint8_t on);", "#define PF_SET "]}
    for name, anchors in need.items():
        t = (src / name).read_text(encoding="utf-8", errors="replace")
        for x in anchors:
            if x not in t:
                raise SystemExit(f"cardfilter: his {name} changed ({x!r} not found): check cardfilter.c against it before building")
    LF, CRLF = chr(10), chr(13) + chr(10)
    f = src / "vgdd2_engine.c"
    raw = f.read_bytes().decode("utf-8")
    nl = CRLF if CRLF in raw else LF
    c = raw.replace(CRLF, LF)
    for prefix, add in (("static void install_collabnat(void);", "static void install_cardfilter(void);   /* +" + V + ": cardfilter.c */" + LF +
                         "static void self_test_cardfilter(void);"),
                        ('#include "deckplus.c"', '#include "cardfilter.c"    /* +' + V + ': Cray Elemental + Touken Ranbu clan buttons (after deckplus.c / collabnat.c) */'),
                        ("    install_deckplus();", "    install_cardfilter();     /* +" + V + ": cardfilter.c, after install_deckplus (its near filter layout) */"),
                        ("    self_test_deckplus();", "    self_test_cardfilter();")):
        lines = [ln for ln in c.split(LF) if ln.startswith(prefix)]
        if len(lines) != 1 or c.count(lines[0] + LF) != 1:
            raise SystemExit(f"cardfilter: vgdd2_engine.c anchor {prefix!r} found {len(lines)}x")
        c = c.replace(lines[0] + LF, lines[0] + LF + add + LF, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))


def kaleb_files(src: Path, V):
    """kaleb_clan.c (ours 2026-12-10, Kaleb's Customs on the tester pack): wired right after cardfilter.c's lines
    (cardfilter_files runs first). Hooks card_clan_list 0x140126490 only for ids 27901-27920; filter 931 (NOT printed clan V) beside 909;
    kaleb_points.c (GS-TD02 Point Counters): events 24/70, condition 2790, numbers 2795-2797, actions 2790/2791."""
    LF = chr(10)
    egalt_edit(src, "vgdd2_engine.c", [
        ("static void self_test_cardfilter(void);" + LF, "static void self_test_cardfilter(void);" + LF +
         "static void install_kaleb_clan(void);   /* +" + V + ": kaleb_clan.c */" + LF + "static void self_test_kaleb_clan(void);" + LF),
        ('#include "cardfilter.c"', '#include "kaleb_clan.c"    /* +' + V + ': Kaleb\'s Customs: GS-TD01 also <<Tetsugai>> (28) */' + LF +
         '#include "cardfilter.c"'),
        ("    install_cardfilter();", "    install_kaleb_clan();     /* +" + V + ": kaleb_clan.c (card_clan_list 0x140126490) */" + LF +
         "    install_cardfilter();"),
        ("    self_test_cardfilter();" + LF, "    self_test_cardfilter();" + LF + "    self_test_kaleb_clan();" + LF),
        ("static void self_test_kaleb_clan(void);" + LF, "static void self_test_kaleb_clan(void);" + LF +
         "static uint8_t kaleb_not_clan(void *card, int32_t value);   /* +" + V + ": kaleb_clan.c filter 931 */" + LF +
         "static int kaleb_clan_number(void *ctx);   /* +" + V + ": kaleb_clan.c number 2794 */" + LF +
         "static uint8_t kaleb_lowest(void *card);   /* +" + V + ": kaleb_clan.c filter 932 */" + LF +
         "static void kaleb_soul_reset(uint16_t player);   /* +" + V + ": kaleb_clan.c action 2793 */" + LF +
         "static void kaleb_soul_event(uint8_t *rec);" + LF +
         "static uint8_t kaleb_soul_condition(void *ctx, int count, uint16_t cmp);   /* +" + V + ": kaleb_clan.c condition 2793 */" + LF +
         "static uint8_t kaleb_clans_condition(void *ctx, int count, uint16_t cmp);   /* +" + V + ": kaleb_clan.c condition 2794 */" + LF +
         "static uint8_t kaleb_gorder_condition(void *ctx);   /* +" + V + ": kaleb_clan.c G Orders: condition / action 2795, GB */" + LF +
         "static void kaleb_gorder_mark(uint16_t player);" + LF +
         "static int kaleb_gorder_gb(void *fighter);" + LF +
         "static int kaleb_is_gorder(uint32_t id);   /* +" + V + ": kaleb_clan.c (gunits.c: a G Order is not a G guardian) */" + LF +
         "static void *kaleb_gorder_drop_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, "
         "void *addl);   /* +" + V + ": kaleb_clan.c action 2796 */" + LF +
         "static void install_kaleb_points(void);   /* +" + V + ": kaleb_points.c Point Counters */" + LF +
         "static void self_test_kaleb_points(void);" + LF +
         "static void kaleb_points_event(uint16_t player, uint16_t ev, uint8_t *rec);" + LF +
         "static void kaleb_points_hit(uint8_t *live);   /* +" + V + ": kaleb_points.c event 24 (fire_list_hook) */" + LF +
         "static uint8_t kaleb_points_condition(void *ctx, int count, uint16_t cmp);" + LF +
         "static int kaleb_points_number(void *ctx, int value);" + LF +
         "static void kaleb_points_action(uint16_t player, int16_t action);" + LF +
         "static int32_t kaleb_points_status_kind(uint8_t *eff);" + LF +
         "static int32_t kaleb_points_perx(void *rec, void *ab, void *eff, int32_t r);" + LF +
         "static void kaleb_points_draw(void *ctx);   /* +" + V + ": kaleb_points.c the POINT COUNTERS label */" + LF +
         "static void install_kaleb_xaccess(void);   /* +" + V + ": kaleb_xaccess.c X-Access */" + LF +
         "static void self_test_kaleb_xaccess(void);" + LF +
         "static int kaleb_xaccess_step(uint8_t *step);" + LF +
         "static void kaleb_xaccess_event(uint16_t player, uint16_t ev, uint8_t *rec);" + LF +
         "static int kaleb_xaccess_gb(void *fighter);" + LF),
        ('#include "cardfilter.c"', '#include "kaleb_points.c"  /* +' + V + ': Kaleb\'s Customs: GS-TD02 Point Counters */' + LF +
         '#include "kaleb_xaccess.c" /* +' + V + ': Kaleb\'s Customs: X-Access */' + LF + '#include "cardfilter.c"'),
        ("    install_cardfilter();", "    install_kaleb_points();   /* +" + V + ": kaleb_points.c */" + LF +
         "    install_kaleb_xaccess();  /* +" + V + ": kaleb_xaccess.c */" + LF + "    install_cardfilter();"),
        ("    self_test_kaleb_clan();" + LF, "    self_test_kaleb_clan();" + LF + "    self_test_kaleb_points();" + LF +
         "    self_test_kaleb_xaccess();" + LF)])
    # filter 931 (NOT printed clan V) beside 909 on the three filter paths (lines our earlier hunks added: matched by prefix)
    f = src / "vgdd2_engine.c"
    raw = f.read_bytes().decode("utf-8")
    nl = chr(13) + LF if chr(13) + LF in raw else LF
    c = raw.replace(chr(13) + LF, LF)
    for prefix, add in (("    if (type == 909) return gc1_legion_filter(rec ? LIVE(rec) : NULL);",
                         "    if (type == 931) return kaleb_not_clan(rec ? LIVE(rec) : NULL, value);   /* +" + V + ": kaleb_clan.c */"),
                        ("    if (*(int16_t *)pair == 909) { add_criterion(query, 909,",
                         "    if (*(int16_t *)pair == 931) { add_criterion(query, 931, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); "
                         "return; }   /* +" + V + ": kaleb_clan.c */"),
                        ("    if (crit && crit[0] == 909) return gc1_legion_filter(card);",
                         "    if (crit && crit[0] == 931) return kaleb_not_clan(card, crit[2]);   /* +" + V + ": kaleb_clan.c */"),
                        # 2026-12-10 user report: filter 932 (the lowest power among its owner's rear-guards), beside 931
                        ("    if (type == 931) return kaleb_not_clan(",
                         "    if (type == 932) return kaleb_lowest(rec ? LIVE(rec) : NULL);   /* +" + V + ": kaleb_clan.c */"),
                        ("    if (*(int16_t *)pair == 931) { add_criterion(query, 931,",
                         "    if (*(int16_t *)pair == 932) { add_criterion(query, 932, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0); "
                         "return; }   /* +" + V + ": kaleb_clan.c */"),
                        ("    if (crit && crit[0] == 931) return kaleb_not_clan(",
                         "    if (crit && crit[0] == 932) return kaleb_lowest(card);   /* +" + V + ": kaleb_clan.c */"),
                        # kaleb_points.c: events 24 / 70, condition 2790, numbers 2795-2797, actions 2790 / 2791 (the author's lines)
                        # 2026-12-12 Kaleb report: only 70 here; event 24 (attack hits) is fired through fire_event_list
                        # (exe_fire_sites.json: 0x1400d1758), so fire_list_hook counts it (kaleb_points_hit, below)
                        ('    if (ev == 70) GUARDED("delete: end of turn", delete_turn_end(player));',
                         '    if (ev == 70) GUARDED("kaleb points", kaleb_points_event(player, ev, card));   /* +' + V + ': kaleb_points.c */'),
                        ('    if (ev == 70) GUARDED("kaleb points"',
                         '    if (ev == 186 || ev == 2) GUARDED("kaleb X-Access", kaleb_xaccess_event(player, ev, card));   /* +' + V +
                         ': kaleb_xaccess.c 2799 */'),
                        ("    if (ev == 1976) return subj_this_card(self, trig, extra, list);",
                         "    if (ev == 2798) return subj_this_card(self, trig, extra, list);   /* +" + V + ": kaleb_xaccess.c X-Access */"),
                        ("    if (ev == 1951 || ev == 1952 || ev == 1953) return 1;",
                         "    if (ev == 2799) return 1;   /* +" + V + ": kaleb_xaccess.c your G unit placed in your Stride Step (player-wide) */"),
                        ("    if (value == 134) return mk_number(ctx);",
                         "    if (value >= 2795 && value <= 2797) return kaleb_points_number(ctx, value);   /* +" + V + ": kaleb_points.c */"),
                        ("    if (kind == 1008)                          /* Bomb markers on your opponent's circles (markers.c) */",
                         "    if (kind == 2790) return kaleb_points_condition(ctx, count, cmp);   /* +" + V + ": kaleb_points.c */"),
                        ("    if (a == 918) {             /* +vt",
                         "    if (a == 2792) return kaleb_points_status_kind(eff);   /* +" + V + ": kaleb_points.c CONT per Point Counter */"),
                        ("    if (action == 443 || action == 444) {      /* remove Bomb markers (markers.c) */",
                         '    if (action == 2790 || action == 2791) { GUARDED("kaleb points action", kaleb_points_action(a, action)); '
                         "return NULL; }   /* +" + V + ": kaleb_points.c */"),
                        # 2026-12-10 user report: kaleb_clan.c number 2794 (001 #0), condition / action 2793 (017 #1's soul log)
                        ("    if (value >= 2795 && value <= 2797) return kaleb_points_number(ctx, value);",
                         "    if (value == 2794) return kaleb_clan_number(ctx);   /* +" + V + ": kaleb_clan.c */"),
                        ("    if (kind == 2790) return kaleb_points_condition(ctx, count, cmp);",
                         "    if (kind == 2793) return kaleb_soul_condition(ctx, count, cmp);   /* +" + V + ": kaleb_clan.c */"),
                        ('    if (action == 2790 || action == 2791) { GUARDED("kaleb points action"',
                         '    if (action == 2793) { GUARDED("kaleb soul action", kaleb_soul_reset(a)); return NULL; }   /* +' + V +
                         ': kaleb_clan.c */'),
                        # 2026-12-11 G Orders (piece G): condition 2794 (units with different clans), condition / action 2795
                        ("    if (kind == 2793) return kaleb_soul_condition(ctx, count, cmp);",
                         "    if (kind == 2794) return kaleb_clans_condition(ctx, count, cmp);   /* +" + V + ": kaleb_clan.c */"),
                        ("    if (kind == 2794) return kaleb_clans_condition(ctx, count, cmp);",
                         "    if (kind == 2795) return kaleb_gorder_condition(ctx);   /* +" + V + ": kaleb_clan.c G Order released */"),
                        ('    if (action == 2793) { GUARDED("kaleb soul action"',
                         '    if (action == 2795) { GUARDED("kaleb G Order action", kaleb_gorder_mark(a)); return NULL; }   /* +' + V +
                         ': kaleb_clan.c */'),
                        # 2026-12-12 Kaleb report: a used G Order goes to the drop (its home cleared, then the game's action 20)
                        ('    if (action == 2795) { GUARDED("kaleb G Order action"',
                         '    if (action == 2796) return kaleb_gorder_drop_effect(x, a, b, c, row, eff, targets, addl);   /* +' + V +
                         ': kaleb_clan.c G Order to the drop */')):
        lines = [ln for ln in c.split(LF) if ln.startswith(prefix)]
        if len(lines) != 1:
            raise SystemExit(f"kaleb: vgdd2_engine.c anchor {prefix!r} found {len(lines)}x")
        # an anchor that opens a block or has its body on the next line ("if (...)" / "{") gets our line BEFORE it
        before = lines[0].rstrip().endswith("{") or "return" not in lines[0] and "GUARDED" not in lines[0]
        c = c.replace(lines[0] + LF, (add + LF + lines[0] + LF) if before else (lines[0] + LF + add + LF), 1)
    # event 427 (a card put into your soul by an effect, any phase) is fired through fire_event_source: kaleb_clan.c's soul log
    anchor = "    uint64_t r = fire_src_orig(player, ev, card, src);" + LF
    if c.count(anchor) != 1:
        raise SystemExit("kaleb: fire_src_hook anchor not found once")
    c = c.replace(anchor, anchor + '    if (ev == 427 && card) GUARDED("kaleb soul", kaleb_soul_event(card));   /* +' + V + ': kaleb_clan.c */' + LF, 1)
    # 2026-12-12 Kaleb report (Tap The Hyper's on-hit counter never came): event 24 is fired through fire_event_list, whose
    # card is the LIVE attacker (dl_site_mate reads FC_FLAGS of it)
    anchor = "    r = fire_list_orig(player, ev, card, list);" + LF
    if c.count(anchor) != 1:
        raise SystemExit("kaleb: fire_list_hook anchor not found once")
    c = c.replace(anchor, anchor + '    if (ev == 24 && card) GUARDED("kaleb points hit", kaleb_points_hit(card));   /* +' + V + ': kaleb_points.c */' + LF, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))
    # action 2792 in a CONT: the per-x amount chain, right after gc1.c's 918 (outside its #ifdef)
    f = src / "dzbt11_e4.c"
    raw = f.read_bytes().decode("utf-8")
    nl = chr(13) + LF if chr(13) + LF in raw else LF
    c = raw.replace(chr(13) + LF, LF)
    anchor = "    r = gc1_per_zone_perx(a, b, c, r);   /* gc1.c: action 918 in a CONT (per card in a zone) */" + LF + "#endif" + LF
    if c.count(anchor) != 1:
        raise SystemExit("kaleb: dzbt11_e4.c per-x anchor (gc1.c's 918 line + #endif) not found once")
    c = c.replace(anchor, anchor + "    r = kaleb_points_perx(a, b, c, r);   /* +" + V + ": kaleb_points.c action 2792 in a CONT */" + LF, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))
    # X-Access units on RC count for Generation Break: gc1.c's GB count hook (DD2_G_TEST builds; Kaleb 2026-12-10)
    f = src / "gc1.c"
    raw = f.read_bytes().decode("utf-8")
    nl = chr(13) + LF if chr(13) + LF in raw else LF
    c = raw.replace(chr(13) + LF, LF)
    anchor = '    GUARDED("GB regarded G units", extra = gc1_regarded_gunits(fighter));' + LF
    if c.count(anchor) != 1:
        raise SystemExit("kaleb: gc1.c GB count anchor not found once")
    c = c.replace(anchor, anchor + '    GUARDED("kaleb X-Access GB", extra += kaleb_xaccess_gb(fighter));   /* +' + V + ': kaleb_xaccess.c */' + LF +
                  '    GUARDED("kaleb G Order GB", extra -= kaleb_gorder_gb(fighter));   /* +' + V + ': kaleb_clan.c: a face-up G Order is not a G unit */' + LF, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))
    # 2026-12-11 (user picked "B"): the POINT COUNTERS label, drawn inside the battle log's per-frame draw (after its HUD /
    # font checks); battlelog.c is the author's: one line
    f = src / "battlelog.c"
    raw = f.read_bytes().decode("utf-8")
    nl = chr(13) + LF if chr(13) + LF in raw else LF
    c = raw.replace(chr(13) + LF, LF)
    anchor = "    if (cb_fh(0) <= 0) return;" + LF
    if c.count(anchor) != 1:
        raise SystemExit("kaleb: battlelog.c bl_draw font-check anchor not found once")
    c = c.replace(anchor, anchor + '    GUARDED("kaleb points label", kaleb_points_draw(ctx));   /* +' + V + ': kaleb_points.c */' + LF, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))
    # X-Access: gunits.c's Stride step hook asks kaleb_xaccess_step before the game's update
    f = src / "gunits.c"
    raw = f.read_bytes().decode("utf-8")
    nl = chr(13) + LF if chr(13) + LF in raw else LF
    c = raw.replace(chr(13) + LF, LF)
    anchor = "    result = gunit_step_game(step, a2, a3, a4);" + LF
    if c.count(anchor) != 1:
        raise SystemExit("kaleb: gunits.c Stride step anchor not found once")
    c = c.replace(anchor, '    GUARDED("kaleb X-Access", kaleb_xaccess_step(step));   /* +' + V + ': kaleb_xaccess.c */' + LF + anchor, 1)
    # 2026-12-12 Kaleb report (Counter Sweep listed in the G GUARDIAN pick): gunits.c takes every G zone card without a Stride
    # row for a G guardian; a G Order has none either. Skip it in the offer (gb_available), the pick (gp_candidates) and the
    # "Generation Guard!" line (gp_voice_tick)
    skip = "kaleb_is_gorder(FC_ID({0}))"
    for old, new in (
            ("        if (((void *(*)(void *, int, void *))RVA(0x140115710))(list[i], 8, NULL)) continue;   /* a Stride unit */" + LF,
             "        if (((void *(*)(void *, int, void *))RVA(0x140115710))(list[i], 8, NULL)) continue;   /* a Stride unit */" + LF +
             "        if (" + skip.format("list[i]") + ") continue;   /* +" + V + ": kaleb_clan.c a G Order is not a G guardian */" + LF),
            ("        if (((void *(*)(void *, int, void *))RVA(0x140115710))(c, 8, NULL)) continue;  /* a Stride unit */" + LF,
             "        if (((void *(*)(void *, int, void *))RVA(0x140115710))(c, 8, NULL)) continue;  /* a Stride unit */" + LF +
             "        if (" + skip.format("c") + ") continue;   /* +" + V + ": kaleb_clan.c a G Order is not a G guardian */" + LF),
            ("        if (list[i] && !((void *(*)(void *, int, void *))RVA(0x140115710))(list[i], 8, NULL) && gp_place(list[i]) != GP_PLACE_GZONE)" + LF,
             "        if (list[i] && !((void *(*)(void *, int, void *))RVA(0x140115710))(list[i], 8, NULL) && gp_place(list[i]) != GP_PLACE_GZONE" +
             " && !" + skip.format("list[i]") + ")   /* +" + V + ": kaleb_clan.c */" + LF)):
        if c.count(old) != 1:
            raise SystemExit(f"kaleb: gunits.c G guardian anchor found {c.count(old)}x: {old.strip()[:70]!r}")
        c = c.replace(old, new, 1)
    f.write_bytes(c.replace(LF, nl).encode("utf-8"))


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
    # g-engine-2 2026-11-27: exfmt.c is his now (v10.6.221 ranked ban): our Vintage Rules room key (vintrules.c v10.6.144)
    # ours 2026-12-08 (user: "crashed my game", then "Yes, fix it"): a scenario that names CPU cards swapped the CPU recipe's
    # grade 0 starter out (no first-vanguard slot to skip in a CPU recipe) -> no first vanguard, stand up read an empty VC
    put("scenario.c", "            if (claimed[i] || !(*s & 0x7FFFFFFFu) || (uint32_t)i == fv) continue;\n",
        "            if (claimed[i] || !(*s & 0x7FFFFFFFu) || (uint32_t)i == fv) continue;\n"
        "            if (sl_grade(*s & 0x7FFFFFFFu) == 0) continue;   /* +" + V + ": ours: never a grade 0 card (the starter of a deck "
        "without a first-vanguard slot, a CPU recipe) */\n", "sl_grade(*s & 0x7FFFFFFFu) == 0")
    put("exfmt.c", '    GUARDED("extreme: room key", ex_write_key());\n',
        '    GUARDED("extreme: room key", ex_write_key());\n'
        '    GUARDED("vintage rules: room key", vr_write_key());   /* +' + V + ': ours v10.6.144 vintrules.c */\n', "vr_write_key());")
    if (src / "dzbt13_e5.c").exists():   # his v10.6.213 (DZ-BT13 E5): action 963 shield per grade, through DZ-BT11 E4's per_x hook
        line = "    r = dzbt12_e5_perx(a, b, c, r);   /* DZ-BT12 E5: action 680, a noted card's CONT [Power] increase +N */\n"
        put("dzbt11_e4.c", line, line + "    r = dzbt13_e5_perx(a, b, c, d, e, f, r);   /* +" + V +
            ": his DZ-BT13 E5 action 963, shield per grade (the game's 240 per_x) */\n", "dzbt13_e5_perx(")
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
    if (src / "padnav.c").exists():   # his v10.6.244 (DZ-BT13.1.1 / 13.1.2): the controller in the engine's panels; replay.c's 5 places
        put("replay.c", "    int k = 1;\n    rp_loop_app = (uint8_t *)r->rdi;\n",
            "    GUARDED(\"pad\", pn_frame());                 /* +" + V + ": his v10.6.244 padnav.c: the engine's panels read the pad (once a frame) */\n"
            "    int k = 1;\n    rp_loop_app = (uint8_t *)r->rdi;\n", "pn_frame());")
        put("replay.c", "        if (GetAsyncKeyState(keys[i]) & 0x8000) return 1;\n    return 0;\n}\n",
            "        if (GetAsyncKeyState(keys[i]) & 0x8000) return 1;\n"
            "    return pn_any_held();                           /* +" + V + ": his v10.6.244: a pad button too (padnav.c) */\n}\n\n"
            "/* +" + V + ": his v10.6.244 the pad (padnav.c, every frame). The playback bar: key 4 (the game's Confirm, unused while a replay plays)\n"
            "   gives it the pad pointer: left / right over its buttons, Decide presses, Cancel or key 4 hands the pad back to the\n"
            "   field. CPU FIGHT: RT = REPLAYS (F8). The old overlay list (no Fighter Log screen): like its keys */\n"
            "static int rp_padbar;                           /* the bar has the pad pointer */\n"
            "static int rp_pad_bar(void)\n{\n"
            "    static const int ids[] = {RP_HIT_RESTART, RP_HIT_BACK, RP_HIT_PLAY, RP_HIT_STEP, RP_HIT_FWD, RP_HIT_SPEED, RP_HIT_VIEW,\n"
            "                              RP_HIT_STOP};\n"
            "    PnItem it[8];\n"
            "    int n = 0, i, hit;\n"
            "    if (!pn_live) { if (rp_padbar) { rp_padbar = 0; pn_ptr_off(); } return 0; }\n"
            "    if (!rp_padbar) {\n"
            "        if (bl_pad_focus() || !pn_free() || !pn_tap(PN_K4)) return 0;\n"
            "        rp_padbar = 1;\n"
            "        pn_ptr_off();\n"
            "    }\n"
            "    pn_focus(PN_O_RP);\n"
            "    if (pn_tap(PN_K4 | PN_CANCEL)) { rp_padbar = 0; pn_ptr_off(); return 1; }\n"
            "    for (i = 0; i < (int)(sizeof ids / sizeof ids[0]); i++) pn_item(it, &n, ids[i], rp_rect[ids[i]]);\n"
            "    hit = pn_ptr_step(it, n, RP_HIT_PLAY);\n"
            "    if (hit >= 0) rp_click(hit);\n"
            "    return 1;\n}\n\n"
            "static int rp_pad(void)\n{\n"
            "    if (rp_bar_visible()) return rp_pad_bar();\n"
            "    if (rp_padbar) { rp_padbar = 0; pn_ptr_off(); }\n"
            "    if (!rp_menu_visible() || lr_busy()) return 0;\n"
            "    if (rp_panel) {\n"
            "        if (lr_native()) return 0;              /* the Fighter Log screen has the list (and the pad) */\n"
            "        pn_focus(PN_O_RP);\n"
            "        if (pn_dir(PN_UP)) rp_move(-1);\n"
            "        if (pn_dir(PN_DOWN)) rp_move(1);\n"
            "        if (pn_dir(PN_LEFT | PN_L1)) rp_turn_page(-1);\n"
            "        if (pn_dir(PN_RIGHT | PN_R1)) rp_turn_page(1);\n"
            "        if (pn_tap(PN_DECIDE)) rp_watch();\n"
            "        else if (pn_tap(PN_CANCEL)) rp_close();\n"
            "        return 1;\n"
            "    }\n"
            "    if (!lr_cpu_hidden(rp_cpu_menu) && pn_menu_free() && pn_tap(PN_RT)) rp_open();\n"
            "    return 0;\n}\n", "pn_any_held();")
        stop = "    rp_button(RP_HIT_STOP, x, y0 + 8, x1 - 10, y1 - 8, \"STOP\", 32, playing, 1, mx, my);\n"
        put("replay.c", stop, stop +
            "    {   /* +" + V + ": his v10.6.244: with a pad in use, the button that hands the bar the pad (padnav.c, rp_pad_bar) */\n"
            "        PnHint h[1];\n"
            "        float hw;\n"
            "        h[0].key = rp_padbar ? PN_G_CANCEL : PN_G_K4;\n"
            "        h[0].label = rp_padbar ? \"back to the field\" : \"replay controls\";\n"
            "        hw = pn_ov_hints_w(24, h, 1);\n"
            "        if (hw > 0) {\n"
            "            df_rect(x0, y1 + 6, x0 + hw + 24, y1 + 40, DF_RGBA(10, 12, 18, 220), DF_RGBA(10, 12, 18, 220));\n"
            "            pn_ov_hints(x0 + 12, y1 + 11, 24, h, 1, DF_RGBA(210, 214, 226, 255), 0);\n"
            "        }\n"
            "    }\n", "pn_ov_hints_w(24, h, 1);")
        put("replay.c", "        df_ext_message = rp_on_message;\n        rp_overlay = 1;\n",
            "        df_ext_message = rp_on_message;\n        rp_overlay = 1;\n"
            "        pn_add(\"replays\", 40, rp_pad);                 /* +" + V + ": his v10.6.244 padnav.c */\n", "pn_add(\"replays\"")
    # DZ-BT13.2.2 (his v10.6.267, logscreen.c): the replay screen's Open Folder button gets the clicks while his Fighter Log is up
    if "static int lr_on_message(" in (src / "logscreen.c").read_text(encoding="utf-8", errors="replace"):
        put("replay.c", "static int lr_busy(void);\n",
            "static int lr_busy(void);\n"
            "static int lr_on_message(UINT msg, WPARAM wp, LPARAM lp);      /* +" + V + ": his v10.6.267 Open Folder button */\n",
            "static int lr_on_message(")
        put("replay.c", "    if (lr_busy() && !rp_bar_visible()) { rp_press = -1; return 0; }   /* v10.6.105: the game's Fighter Log has the keys */\n",
            "    if (lr_busy() && !rp_bar_visible()) {                       /* v10.6.105: the game's Fighter Log has the keys */\n"
            "        rp_press = -1;\n"
            "        return lr_on_message(msg, wp, lp);                      /* +" + V + ": his v10.6.267 Open Folder button */\n"
            "    }\n", "return lr_on_message(msg, wp, lp);")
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
    his_whole_files_reviewed(package)
    out.mkdir(parents=True, exist_ok=True)
    src = out / "src"
    if src.exists():
        shutil.rmtree(src)
    shutil.copytree(package / "source" / "engine", src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll"))
    # generated headers his packages leave out: theirs from the upstream commit of that release (DZ-LBT02.3.2 bigrooms,
    # DZ-BT13.0.3 searchfold, same table in 13.0.4 / 13.0.5 (7035e1cd); g-engine-2 2026-11-27)
    repo = Path(__file__).resolve().parents[2] / "authors_repo" / "VGDD2-Fan-Mod"
    # 2026-11-29: from PowerShell a bare "git" can be devkitPro's msys2 copy, which crashed ("add_item ... failed, errno 1",
    # exit 256) and stopped the testers' vt89 build: Git for Windows first when it is installed
    git = next((g for g in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe") if os.path.exists(g)), "git")
    # DZ-BT13.3.1 (adopt-13.3.1): his landscape.c (10.6.283) needs landscape_table.h (gen_landscape.py), from his 13.3.1 commit 4d314e82
    for c_file, header, commit in (("bigrooms.c", "bigrooms_sites.h", "29e8b4c"), ("searchfold.c", "searchfold_table.h", "3299818b"),
                                   # adopt-1355 2026-12-11: landscape_table.h from his DZ-BT13.5.5 commit b395aebd (= the package byte
                                   # for byte): it changed in 13.5.0 (DZ-TBP01 musics) and 13.5.4 (musics LS_CW, v10.6.350); was 4d314e82
                                   ("landscape.c", "landscape_table.h", "b395aebd"),
                                   # DZ-BT13.3.1: his ranked.c 10.6.289 reads season_titles.h / season_decks.h by __has_include: without
                                   # them nobody gets a Season 1 title and there is no diversity bonus (his self test "Champion" FAILs)
                                   ("ranked.c", "season_titles.h", "4d314e82"), ("ranked.c", "season_decks.h", "4d314e82"),
                                   # adopt-1400 (DZ-BT14.0.0 / 14.0.1, his commits cf1fa2b7 / caabda8a): iconfilt.c includes iconpics_table.h (gen_iconpics.py,
                                   # the Fighter Icon pictures); ranked.c reads ranked_penalties.h by __has_include (his RP penalty
                                   # pairs, v10.6.360): without it the list is silently empty
                                   ("iconfilt.c", "iconpics_table.h", "caabda8a"), ("ranked.c", "ranked_penalties.h", "caabda8a")):   # 14.0.1 commit (same as 14.0.0 cf1fa2b7)
        if (src / c_file).exists() and not (src / header).exists():
            (src / header).write_bytes(subprocess.run([git, "show", f"{commit}:engine/{header}"], cwd=repo,
                                                      capture_output=True, check=True).stdout)
    # DZ-BT13.3.4 (adopt-1334): his fightmusic.c / ftmusic.c (10.6.312) include ftmusic_table.h, which his package leaves out;
    # it is what his source/ftmusic.py "header" writes: the same text, into our build copy only (no .pyc into his base)
    if (src / "ftmusic.c").exists() and not (src / "ftmusic_table.h").exists():
        sys.dont_write_bytecode, dwb = True, sys.dont_write_bytecode
        sys.path.insert(0, str(package / "source"))
        try:
            import ftmusic
            (src / "ftmusic_table.h").write_bytes(ftmusic._header_text().encode("ascii"))
        finally:
            sys.path.remove(str(package / "source"))
            sys.dont_write_bytecode = dwb
    theirs = patch(src)
    no_buddyfight(src)
    if (src / "gunits.c").exists():
        gguard_fixes(src, ADDON_VERSION, package)
        fastfwd_vf15(src, ADDON_VERSION)
    our_numbers_outside_his_blocks(package, src, ADDON_VERSION)
    build(src, out)
    for f in out.glob("*.obj"):
        f.unlink()
    selftest_lists_pieces(out)
    print(f"add-on engine {theirs}+{ADDON_VERSION} -> {out / 'dinput8.dll'}")


# g-engine-2 2026-11-27 (commander): his card-set workers declare whole number blocks ("Numbers of E1: events 950-959,
# conditions ..., actions 920-929, ..." in dzbt13_e1.c etc.) and dispatch them as ranges, so a number of ours inside one is
# dead or answered by his code. Our dispatch lines (the "+vtNN" lines in vgdd2_engine.c) and the action / event / history
# #defines of our whole files must stay outside every declared block.
HIS_SPACES = {"actions": "action", "events": "event", "history": "history", "conditions": "condition", "filters": "filter"}
_BLOCK = re.compile(r"\b(actions|events|history|conditions|filters)\s+(\d+)-(\d+)")
_OURS = (("action", re.compile(r"\b(?:action|a) == (\d+)")), ("event", re.compile(r"\bev == (\d+)")),
         ("condition", re.compile(r"\bkind == (\d+)")),
         ("filter", re.compile(r"\b(?:type|crit\[0\]|\*\(int16_t \*\)pair) == (\d+)")))
_DEFINE = re.compile(r"^#define \w*_(ACT|EV|HIST)_\w* +(\d+)\b", re.M)


def his_blocks(package: Path):
    blocks = []
    for p in sorted((package / "source" / "engine").glob("*.c")):
        head = p.read_text(encoding="utf-8", errors="replace")[:6000]
        i = head.find("Numbers of ")   # "Numbers of E1:" (DZ-BT13 workers), "Numbers of worker B:" (13.1.0 vgr_flip.c)
        if i < 0:
            continue
        j = head.find("*/", i)
        for space, lo, hi in _BLOCK.findall(head[i:j].replace("\n *", " ")):
            blocks.append((HIS_SPACES[space], int(lo), int(hi), p.name))
    return blocks


def our_numbers_outside_his_blocks(package: Path, src: Path, V):
    blocks = his_blocks(package)
    if not any(f == "dzbt13_e1.c" for *_, f in blocks) and (src / "dzbt13_e1.c").exists():
        raise SystemExit("his-blocks guard: dzbt13_e1.c has no 'Numbers of E' header any more (parser out of date)")
    hits = set()
    for line in (src / "vgdd2_engine.c").read_text(encoding="utf-8", errors="replace").splitlines():
        if f"+{V}" not in line:
            continue
        code = line.split("/*")[0]
        for space, rx in _OURS:
            hits.update((space, int(n), "vgdd2_engine.c") for n in rx.findall(code))
    kinds = {"ACT": "action", "EV": "event", "HIST": "history"}
    for f in set(OUR_FILES) | {"gc1.c", "gc1_live.c"}:
        if (src / f).exists() and f.endswith(".c"):
            hits.update((kinds[k], int(n), f) for k, n in _DEFINE.findall((src / f).read_text(encoding="utf-8", errors="replace")))
    bad = sorted({f"{space} {n} ({where}) in his {blk}" for space, n, where in hits
                  for s2, lo, hi, blk in blocks if s2 == space and lo <= n <= hi})
    if bad:
        raise SystemExit("our numbers inside the author's declared blocks (author first: renumber ours):\n  " + "\n  ".join(bad))


def selftest_lists_pieces(out: Path):
    """commander 2026-11-27: every DLL for I: (G in-game test DLLs too) comes from this build with all of our pieces; the
    self test must show each piece's lines"""
    work = HERE.parents[1]
    log = out / "selftest_pieces.log"
    subprocess.run([str(work / "output" / "addon" / "engine" / "selftest.exe"), str(out / "dinput8.dll"),
                    str(work.parent / "VGDD2.exe"), str(log)], capture_output=True)
    text = log.read_text(encoding="utf-8", errors="replace").lower() if log.is_file() else ""
    missing = [p for p in ("csleeve", "egalt", "pr04", "speed") if p not in text]
    if "self test:" not in text or missing:
        raise SystemExit(f"self test of {out / 'dinput8.dll'} does not list our pieces {missing or '(no self test line)'}")


if __name__ == "__main__":
    main()
