# G era status board (one row per release; started 2026-11-13)

Order = `notes/tools_ports/mod_schedule_to_end_of_G_20261107.md` part C, then D (Touken Ranbu left out unless the user asks).
Every release has its own folder `sets/<set id>_<name slug>`, its own mod `vintage_<set id>` and, while it is test-only,
its build in `output/test_mods/vintage_<set id>` (never in `mods/`: build_presets turns every `mods/*/mod.json` into a preset).
New set folder: `tools/mod_pipeline/new_g_set.py SET FOLDER MOD_ID ID_BASE SP_BASE` (copies sets/g_bt01/_data, empties
G-BT01's own fixes). Id check: `tools/mod_pipeline/g_ids_free.py FIRST-LAST ...` (retail + author package + mods + test_mods + specs).

Columns: data = DingDongDB fetched + make_specs; Super = Super-mod drafts imported; hand = flagged rows hand-encoded;
faces = official images (placeholder until the user OKs the download); SP = special printings made; audit = forced line-by-line
audit (audit_lines.py + audit_verdicts.json); build = test build version in output/test_mods.

| set id | full English name | type | folder | id range | data | Super drafts | hand-encoded | faces | SP | pack art | audit | test build | installed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G-TD01 | Awakening of the Interdimensional Dragon | trial deck | sets/g_td01_td03 (shared, not renamed) | 20001-20019 | yes | - | yes | yes | - | - | vgsim | vintage_g_td01_td03 0.1.1 | **yes** (2026-11-12) |
| G-TD02 | Divine Swordsman of the Shiny Star | trial deck | sets/g_td01_td03 | 20021-20039 | yes | - | yes | yes | - | - | vgsim | vintage_g_td01_td03 0.1.1 | **yes** |
| G-TD03 | Flower Maiden of Purity | trial deck | sets/g_td01_td03 | 20041-20059 | yes | - | yes | yes | - | - | vgsim | vintage_g_td01_td03 0.1.1 | **yes** |
| G-BT01 | Generation Stride | booster | sets/g_bt01 (not renamed) | 20101-20215, SP 20221-20232 | yes | yes | yes | yes | yes (12) | staged | 159 ok / 0 INEXACT | 0.1.1 (mods/vintage_g_bt01) | **INSTALLED 2026-11-14** (engine 10.6.168, shop tile 79) |
| G-EB01 | Cosmic Roar | extra booster | sets/g_eb01_cosmic_roar | 20241-20275, SP 20281-20284 | yes | yes (34 + 9 hidden) | yes (engine 10.6.158) | yes | yes (4) | none in Legos / Packs | 63 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_eb01) | no (test-ready) |
| G-TD04 | Blue Cavalry of the Divine Marine Spirits | trial deck | sets/g_td04_blue_cavalry_of_the_divine_marine_spirits | 20061-20079 | yes (+ printed deck) | yes (16 + 2 hidden) | yes | yes | - | staged (deck box) | 23 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_td04) | no (test-ready) |
| G-BT02 | Soaring Ascent of Gale & Blossom | booster | sets/g_bt02_soaring_ascent_of_gale_and_blossom | 20301-20403, SP 20421-20432 | yes | yes (117 + 23 hidden) | yes | yes (011 / 016 / 023 / S09 / S12 = scans) | yes (12) | staged (pack) | 183 ok / 2 INEXACT | 0.1.0 (output/test_mods/vintage_g_bt02) | no (test-ready) |
| G-TD05 | Fateful Star Messiah | trial deck | sets/g_td05_fateful_star_messiah | 20081-20099 | yes (+ printed deck) | yes | yes | yes (001 = scan) | - | staged (deck box) | 21 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_td05) | no (test-ready) |
| G-LD01 | The Dark "Ren Suzugamori" | legend deck | sets/g_ld01_the_dark_ren_suzugamori | 20451-20465 | yes (+ printed deck) | yes | yes | yes | - | 20 ok / 1 INEXACT | 0.1.2 (output/test_mods/vintage_g_ld01) | **Tester Pack 1.8.14 on I: + H: 2026-11-19** (add-on engine vt48; not in the loader) |
| G-FC01 | G Fighters Collection 2015 | fighters collection | sets/g_fc01_g_fighters_collection_2015 | 20471-20520 | yes | yes | yes | yes (8 = scans) | - | 118 ok / 2 INEXACT | 0.1.4 (output/test_mods/vintage_g_fc01) | **Tester Pack 1.8.14 on I: + H: 2026-11-19** (add-on engine vt48; not in the loader) |
| G-BT03 | Sovereign Star Dragon | booster | sets/g_bt03_sovereign_star_dragon | 20531-20634, SP 20651-20662 | yes | yes | yes | yes (4 scans) | yes (12) | staged (pack) | 186 ok / 2 INEXACT | 0.1.2 (output/test_mods/vintage_g_bt03) | **Tester Pack 1.8.14 on I: + H: 2026-11-19** (add-on engine vt48; not in the loader) |
| G-CB01 | Academy of Divas | clan booster | sets/g_cb01_academy_of_divas | 20681-20720, SP 20727-20740, W prints 20960-20965 | yes (+ 6 B/W Duo pairs) | yes | yes (Harmony = retail pieces) | yes | yes (12) | 116 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_cb01) | no (test-ready) |
| G-BT04 | Soul Strike Against The Supreme | booster | sets/g_bt04_soul_strike_against_the_supreme | 20741-20886 (SP / SR in it) | yes | yes | yes | yes (3 scans) | yes (18) | 199 ok / 1 INEXACT | 0.1.0 (output/test_mods/vintage_g_bt04) | no (test-ready) |
| G-CMB01 | Vanguard and Deletor | comic booster | sets/g_cmb01_vanguard_and_deletor | 20901-20956 | yes | yes | yes | yes | yes (6) | 81 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_cmb01) | no (test-ready) |
| G-CB02 | Commander of the Incessant Waves | clan booster | sets/g_cb02_commander_of_the_incessant_waves | 21101-21156 | yes | yes | yes | yes (012 = scan) | yes (6) | 91 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_cb02) | no (test-ready) |
| G-TD06 | Rallying Call of the Interspectral Dragon | trial deck | sets/g_td06_rallying_call_of_the_interspectral_dragon | 21161-21179 | yes (no printed list) | yes | yes (Time Leap: time_leap.py + test engine tleap.c) | yes | - | 25 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_td06) | no (test-ready) |
| G-TD07 | Illusionist of the Crescent Moon | trial deck | sets/g_td07_illusionist_of_the_crescent_moon | 21181-21199 | yes (no printed list) | yes (003 Harri via G-CHB03/Re:01) | yes | yes | - | 23 ok / 0 INEXACT | 0.1.0 (output/test_mods/vintage_g_td07) | no (test-ready) |
| G-BT05 | Moonlit Dragonfang | booster | sets/g_bt05_moonlit_dragonfang | 22001-22117, SP 22121-22133 | yes | yes | yes (engine pieces: action 918, cond 1077, zone low 0xE4, event 914; vgsim action 101) | yes | yes (13; SR02 = PR/0080 skipped) | - | 191 ok / 15 INEXACT (11-17); 2026-11-25 card-file labels: 6 INEXACT (040, 007 + S05 P7, 029 P6, 054 #1, 090 = events 958/959 OFF) | 0.1.11 (2026-11-25 C2 cleanup: Leslie / Bicorn event 916, Oracle fixed): 7200 fights 0 crashes, 218/218, negatives 28 / 0 failed; 067 #0 + 103 #0 probe WORKS | no (test-ready) |
| G-FC02 | G Fighters Collection 2015 Winter | fighters collection | sets/g_fc02_g_fighters_collection_2015_winter | 22151-22198 | yes (2026-11-17) | yes (47 + 21 hidden; parts 456-469) | yes (engine filter 912; importer maps) | yes (001 JP = EN face) | - | - | 96 ok / 8 INEXACT | 0.1.0 (output/test_mods/vintage_g_fc02) | no (test-ready) |
| G-TCB01 | The RECKLESS RAMPAGE | trial clan booster | sets/g_tcb01_the_reckless_rampage | 22211-22285, SP 22301-22312 | yes (013 / 017 / 021 old text: scans #36 / #38 / #68) | yes (121 + 25 hidden; parts 470-473) | yes (Engorge: action 919, event 915, cond 1078; Charge / Afterimage on real cards) | yes (3 HD old-text scans) | yes (12) | - | 198 ok / 8 INEXACT | 0.1.0 (output/test_mods/vintage_g_tcb01) | no (test-ready) |
| G-BT06 | Transcension of Blade & Blossom | booster | sets/g_bt06_transcension_of_blade_and_blossom | 22321-22424, SP 22441-22465 | yes (015 old text = original JP face gbt06_015 + EN face: no grade 3, up to one, shield 10000; EN face has an UPDATED stamp) | yes (155 + 59 hidden; parts 474-477; Bloom + deck-mill cost = importer maps) | yes 2026-11-18 except text-only: 001 / 099 hidden (CONT 912), 007 / S05 hidden (443), 021 Thuria, 058, 079 #1 (983), 104 Twitterun; INEXACT: 016, 048, 077, 079 #0, 083, 090 (E15) | yes (015 JP = original print) | yes (17; SR04 / SR05 = EB11/002 / 003) | staged (logo + pack) | 2026-11-25 re-audit on 0.1.12: 282 ok / 3 INEXACT (019 #3, 021 #0, 104 #1 = one-off engine pieces) | 0.1.12 (labels only changed 11-25): 7800 fights 0 crashes, 285/285, negatives 32 / 0 failed (notes/sets/c2_cleanup_bt06_sd01_20261125.md) | no (test-ready) |
| G-TD08 | Vampire Princess of the Nether Hour | trial deck | sets/g_td08_vampire_princess_of_the_nether_hour | 22471-22489 | yes (001 old text = scan #22 + JP gtd08_001 original; 004 DDB nation Stoicheia -> Magallanica) | yes (21 + 3 hidden; 018 = BT02/055) | yes | yes | - | staged (deck box) | 27 ok / 0 INEXACT (2026-11-18) | 0.1.0: 2026-11-25 600 fights 0 crashes, 27/27, negatives 3 / 0 failed; 019 #0 probe WORKS | no (test-ready) |
| G-SD01 | Odyssey of the Interspatial Dragon | start deck (EN only) | sets/g_sd01_odyssey_of_the_interspatial_dragon | 22491-22506 | yes (JP names + texts from the reprinted G-TD01 / G-BT01 cards; 001 / 002 / 008 EN only) | yes (14 rows via POOL_ALIAS: reprints + PR/0440 / 0281 / 0271) | 001 #3 = event 955 + action 957 (gfix E3), select 0x470006 in 0.1.4 | yes | - | - | 2026-11-25 first audit: 19 ok / 0 INEXACT | 0.1.4: 900 fights 0 crashes, 19/19, never completed 0 | no (test-ready) |
| G-SD02 | Knight of the Sun | start deck (JP = G-FTD01) | sets/g_sd02_knight_of_the_sun | 22507-22525 | yes (JP faces / text = G-FTD01, same numbers; printed deck from prem-P9-G-FTD01) | yes (19 rows via POOL_ALIAS to G-FTD01, 019 = BT06/087) | yes 2026-11-19: Unite marker rows keyword 59 on 007 / 014 (GB + Unite rows), Candace select 0x250000 (retail BT01/011) | yes | - | - | 23 ok / 0 INEXACT (2026-11-19) | 0.1.0 (output/test_mods/vintage_g_sd02): 900 fights 0 crashes, coverage 23/23 | no |
| G-LD02 | The Overlord blaze "Toshiki Kai" | legend deck | sets/g_ld02_the_overlord_blaze_toshiki_kai | 22526-22541 | yes (+ printed deck prem-P9-G-LD02) | yes (16 + 4 hidden) | yes 2026-11-19: 001 granted rows = retail action 281 (grade == 1 to GC, duration 0xC0000) + test action 945 (gc1.c R2: opponent's triggers nullified); 002 granted = one retire per Flame Dragon on VC (heart via cond 5 0x360006) | yes | - | - | 26 ok / 0 INEXACT (2026-11-19; needs the G test engine for 945) | 0.1.0 (output/test_mods/vintage_g_ld02): 900 fights 0 crashes, coverage 26/26 | no |
| G-FC03 | G Fighters Collection 2016 | fighters collection | sets/g_fc03_g_fighters_collection_2016 | 22542-22592 (builder A block 22542-22999) | yes (51 G units, no errata) | yes (64 + 12 hidden; 24 G units + 27 first real G guardians: importer para_kind + _g_units fixed) | 2026-11-19: 012, 015, 016, 017, 024, 034, 044 (E18 0xE6), 047; 0.1.1 with c2-engine's pieces: 001 / 005 (number 951), 003 (951, INEXACT stood = chosen), 010 (952 / 1082), 014 (filter 913), 020 (947 / 1083), 019 (filter 913 + charging marker, 0.1.2); text-only: 006, 007, 008, 049 (E22 OK'd by the user 2026-11-19; ENCODED 0.1.4 as a 2nd kind-8 row, CB2 + discard 1, INEXACT: Stride step not main-phase ACT; encode when ready) | yes (102 official) | - | - | 0.1.1 record: 147 ok / 5 INEXACT (audit_verdicts.json; 041 / 042 / 019 fixed in 0.1.2, re-audit) | checker 0.1.2 CLEAN: 7500 fights 0 crashes, coverage 153/153, negatives 0; 0.1.3 CLEAN (7500 fights, 153/153); 0.1.4 (049 Sebreeze E22) CLEAN: 7500 fights 0 crashes, 153/153, 049 #1 10 completed + probe pays both costs; verdicts FINAL 148 ok / 5 INEXACT | no |
| G-CB03 | Blessing of Divas | clan booster | sets/g_cb03_blessing_of_divas | 22601-22645, SP 22651-22663, W prints 22665-22668 | yes (45 + 4 B/W Duo pairs, no errata) | yes (68 + 26 hidden; Harmony = their sub-event 11 -> EV2FA 159; parts 478-480) | 2026-11-19: 004 #0, 010, 018, 023, 034B/W, 039B/W (cond 72), 040 (INEXACT: current name), Duo 024 Sentinel; text-only waiting on c2-engine (C3-a..i): 001, 003, 004 #1, 008, 011, 012, 026, 035 h2, 024 #1 | yes (120 official + Re:01) | yes (13 + Re:01 22664) | - | 0.1.2 audit: 152 ok / 15 INEXACT | checker 0.1.0: 3000 fights 0 crashes, 0 negatives failed; 0.1.2 audit done 19:00; 0.1.2 fights 2026-11-20: 3000 fights 0 crashes, negatives 0; reviewed: 011 #1 works (probe), 034B/W Duo VG in battle phase rare as the game; Re:01 #1 Olyvia ok (rerun with 2 Olyvia copies: 10/10; was the deck); rerun 3000 fights 0 crashes 167/167; verdicts FINAL 152 ok / 15 INEXACT; 0.1.3 2026-11-20 CLEAN (3000 fights 0 crashes, 167/167, cc_probe flips with 2 face-down / none with 0, later steps still run; rebuilt same rows with the name-parts filter: 4 parts): CC rows in the retail shape (select 0x70003 + action 6 on 0x1b, alone in its step; BT07 0.1.6 fix): 006/S06 #3, 010/S10 #1, 022 #1, 025 #2, 034B/W #0 | no |
| G-BT08 | Absolute Judgment | booster | sets/g_bt08_absolute_judgment | 22671-22774, SP 22781-22816 | yes (015 / 020 old triggers + 104 Pichan old ACT: HD scans; JP = original faces without 'up') | yes (129 + 33 hidden; parts 481-482) | 2026-11-19: 061 #2, 076 #1, 090 #1 + old triggers; 0.1.2: 024 / 032 (918 CONT), 004 (954), Brave / Bloom marker rows (023 024 046 048 043 100), 043 #0 imported; ~30 rows text-only (P3 / P4) | yes (280: EN scans 015/020/104/S20/S24/S28/S32) | yes (36 + Re:01 22775 = G-BT03/002) | - | - | checker 0.1.2 CLEAN: 5700 fights 0 crashes, coverage 318/318, negatives 0; verdicts 283 ok / 35 INEXACT; checker 0.1.3 CLEAN (5700 fights 0 crashes, 318/318); 018 #1 Maja delayed row 0x23 -> 0x210000 in 0.1.4: row never ran (Maja back to G zone first); 0.1.5 = held by the CALLED RG (65 on 0x1f0000, hidden row 2 on 0x210000): checker 0.1.5 CLEAN (5700 fights 0 crashes, 318/318, 018 #2 496x / S10 #2 175x); 0.1.6 (036 #0 Barking Dragon Tamer: action 950 / number 952) CLEAN 2026-11-20: 5700 fights 0 crashes, 318/318, 036 #0 340x, power = 1000 x retired; verdicts FINAL 284 ok / 34 INEXACT; 0.1.7 2026-11-20 CLEAN (5700 fights 0 crashes, 318/318, cc_probe ok): CC rows in the retail shape: 004/S02 #1 (CC to s3), 007/S05 #0; 0.1.8 CLEAN 2026-11-20 (5700 fights 0 crashes, 324/324, negatives 40/0; Pichan probe OK, 007 #0 88/337 was 10/411); verdicts FINAL 291 ok / 33 INEXACT: 104 #0 Pichan = ACT RC GB1 CB1 action 952 (lose Resist in this column, test engine), Darkness keyword 55 marker rows on 002/007/017/035/075 (007/S05 #0 cost found only 034) | no |
| G-BT09 | Divine Dragon Caper | booster | sets/g_bt09_divine_dragon_caper | 22821-22924, SP 22929-22954 | yes (104 Honoly old text: HD scan; 004 JP = original face gbt09_006, DDB JP is an errata) | yes (118 + 18 hidden; parts 485-486) | 2026-11-19: 003 #1, 015 #2, 019 #1 (Time Leap), 024 (INEXACT: as grade 3), 040, 043, 093; 0.1.1: 087 (918 CONT), 005 (951 + 918), 008 (951 + charging marker); ~27 rows text-only waiting on c2-engine (P1-P4, Charge sub-events) | yes (EN scans 104/S19/S22/S26) | yes (26 + Re:01 22955 / Re:02 22956; Re:03-05 = vintage retail reprints, not made) | - | 0.1.0 audit: 237 ok / 36 INEXACT | checker 0.1.1: 5400 fights 0 crashes (vgsim delayed-row fix), coverage 276/276, negatives 0; 045 / 047 cancelled (914 asked); checker 0.1.3 CLEAN 2026-11-19: 5400 fights 0 crashes, coverage 280/281 (filter 33 has no vgsim description), every re-audit row completes (003 #2 1845, 025 217, 045 87, 047 102, 069 161, 058 75, 032 37); verdicts FINAL 250 ok / 31 INEXACT | no |
| G-TD10 | Ritual of Dragon Sorcery | trial deck | sets/g_td10_ritual_of_dragon_sorcery | 22961-22978 | yes (+ printed deck prem-P10-G-TD10; g_trial_deck.py reads P8-P12) | yes (18 + 1 hidden) | yes (001 #2 = kind 7 on select 0 <= 1, checker-confirmed) | yes (36) | - | - | 23 ok / 0 INEXACT | 0.1.0 CLEAN: 900 fights 0 crashes, coverage 23/23 | no |
| G-BT07 | Glorious Bravery of Radiant Sword | booster | sets/g_bt07_glorious_bravery_of_radiant_sword | 23001-23104, SP 23201-23235 (builder B block 23000-23999) | yes (013 / 015 / 021 + S16 / S20 / S33 old text = scans: shield 10000, one AUTO, "choose one"; JP numbers = EN + 2) | yes (124 + 26 hidden; importer now counts "[G Guardian]" + "Rescue 1-" paragraphs: 7 G guardians mapped) | partly 2026-11-19: 004 / 005 (number 951) / 008 / 013 / 015 / 021 / 032 / 040 / 043 / 054 (944) / 075 / 087 / 096 / 003 + 025 + 075 granted rows, Unite markers; WAITING on c2-engine: Rescue deal-damage (action 26), damage->drop events + rescue flag (026 / 048 / 051 / 052), "becomes blazing" (068 / 072), bind event (101), 069, 010, 104, 009 bind-count number, 050 result cond; 039 / 091 open | yes (083 EN = JP face: only a SAMPLE scan exists) | yes (35) | - | 286 ok / 11 INEXACT (0.1.3, 2026-11-19; 048 / 051 step 1 held for c2-engine) | 0.1.3 (output/test_mods/vintage_g_bt07): 5700 fights 0 crashes, coverage 299/299, negatives 34 / 0 failed (rerun 23:00: 048/051 Rescue +3000 lands); 0.1.4 (B12 010 #1 zone 0xEF, B13 039 #0 zone 0xF7) CHECKED: 5700 fights 0 crashes, 299/299, 0 new findings; 0.1.5 (item 8: 050 #0 condition 1084) CHECKED: 5700 fights 0 crashes, 299/299, negatives 35 / 0 failed; 0.1.6 (events 951 / 952 / 953 on 068 / 072 / 101, Doskin 069 on event 74) CHECKED: 6000 fights 0 crashes; found the Super CC shape flips nothing; 0.1.7 (12 CC rows in the retail shape) CHECKED: 6000 fights 0 crashes, 300/300; 0.1.8 (CC in its own step on 057 / 061 / 068 / 073 / 081) CHECKED: 6000 fights 0 crashes, 300/300, negatives 35 / 0 failed; verdicts 293 ok / 5 INEXACT (010 #0, 039 #0-1, 058 #0, 104 #0); 0.1.9 (Chronofang 010 #0 = test engine 951, Hyakko 104 #0 = 953, user approved) BUILT 2026-11-20 08:22 CHECKED: 6000 fights 0 crashes, 300/300, negatives 35 / 0 failed, cost probe OK (104 never completes in fights: needs 2 Hyakko on RC); verdicts 295 ok / 3 INEXACT (039 #0-1, 058 #0) | no |
| G-TCB02 | The GENIUS STRATEGY | trial clan booster | sets/g_tcb02_the_genius_strategy | 23301-23375, SP 23401-23412 | yes (013 / 017 / 021 old text: scans 013 / 021, 017 same print; parts 483 Hammsuke, 484 Dueling Dragon) | yes (72 + 27 hidden; importer: filter 9 0x2000002 in conditions -> cond 254) | partly 2026-11-19: 005 #1 / 010 / 013 / 017 / 021 / 025 / 040 (= BT08/042 + its row), Shadowstitch / Dark Device markers; WAITING on c2-engine: Success keyword (14 cards), 001 / 002 / 006 / 008 / 014 / 018 / 019 / 035 / 046 / 047 / 056 | yes | yes (12) | - | 192 ok / 19 INEXACT (0.1.1 records, 2026-11-19) | 0.1.2 (output/test_mods/vintage_g_tcb02): 3300 fights 0 crashes, negatives 20 / 0 failed, coverage 213/214; 0.1.3 (058 #0 duration 4): CHECKED 22:44, 3300 fights 0 crashes, coverage 214/214, negatives 20 / 0 failed; 0.1.4 (B13 005 #0 zone 0xF7) CHECKED: 3300 fights 0 crashes, 216/216, 0 new findings | no |
| G-CB04 | Gear of Fate | clan booster | sets/g_cb04_gear_of_fate | 23451-23495, SP 23531-23546, Re:01 23551 | yes (S12 old text = scan; part 487 Chronofang) | yes (43 + 4 hidden; importer: cond 382 -> 1011, "[Legion]" filter -> 1013) | partly 2026-11-19: Time Leap 006 / 028 / 029 / 040, 009 #1, 025, 036; WAITING on c2-engine: per-zone CONT power (002 / 009 / 043), 035 opponent time leap, 003, 010, 016, 021, 024, 041 | yes | yes (16 + Re:01) | - | 102 ok / 17 INEXACT (0.1.2 records 21:24, 2026-11-19; 006 #1 ok forced, rare in fights) | 0.1.2 (output/test_mods/vintage_g_cb04): 3000 fights 0 crashes, coverage 118/118, negatives 18 / 0 failed; 0.1.3 (B12 035 #0 zone 0xEE) CHECKED 23:44, 3000 fights 0 crashes, 118/118; 0.1.4 (item 15 filter 915 on 006 / 011 / 012 / 023) CHECKED: 3000 fights 0 crashes, 118/118; 915 rows: plain call does not trigger, time leap does (checker tleap_probe.py 2026-11-20); 0.1.5 (no own row change: SP S14 = BT07/010 now carries 0.1.9 Chronofang 010 #0, action 951) BUILT 2026-11-20 12:37 CHECKED (run 20261120_131707): 3000 fights 0 crashes, 118/118, negatives 0 failed, S14 cost probe OK; verdicts 107 ok / 12 INEXACT | no |
| G-TD09 | True Zodiac Time Beasts | trial deck | sets/g_td09_true_zodiac_time_beasts | 23561-23579 | yes (+ printed deck prem-P9-G-TD09, 50 + 2 G) | yes | yes 2026-11-19: Time Leap 002 #1 / 011 #0, 011 #1 (event 195), 002 #0 (918 per-zone CONT), 014 #1 (zone low 0xE7, trigger 139 + 0x103 INEXACT) | yes | - | - | 22 ok / 1 INEXACT (0.1.1 records 21:28, 2026-11-19: 014 #1 trigger also counts calls from hand) | 0.1.1 (output/test_mods/vintage_g_td09): 900 fights 0 crashes, negatives 6 / 0 failed, never completed 0 (014 #1 completes), coverage 22/23 (vgsim EVENTS has no name for 139) | no |
| C2 (G 2016) | G-BT05 ... G-TD10 (builder B owns 23000-23999; builder A: 22542-22999) | | | 22000-23999 | | | | | | | | | no |
| C3 (G 2017) | G-RC01 ... G-BT13 | | | 24000-25999 **RESERVED for C3 2026-11-25** (free: g_ids_free.py + author's DZ-BT12.3.2 package, top id 32100) | | | | | | | | | no |
| C3 builder A (c2-builder session) | G-RC01 -> G-CHB01 + G-CHB02 -> G-CHB03 + G-LD03 -> G-CB05 + G-TD14 -> G-BT12 | | | 24000-24999 | | | | | | | | | started 2026-11-25; G-RC01 0.1.1 DONE 2026-11-26; G-CHB01 0.1.2 fought (audit open); G-CHB02 building |
| C3 builder B (c2-checker session) | G-TD11 + G-TD12 -> G-BT10 -> G-FC04 -> G-BT11 + G-TD13 -> G-CB06 + G-TD15 -> G-BT13 (after Ultimate Stride) | | | 25000-25999 | | | | | | | | | started 2026-11-25; G-TD11 0.1.2 + G-TD12 0.1.1 DONE 2026-11-26; G-BT10 blocked (name parts) |
| C3 keywords (g-engine) | Engorge re-proven (gate OPEN) -> keyword sweep: Dominate (G-BT11/12, G-TD13, reuse standard rows) + rush ability (G-BT10) -> Harmony recheck (G-CB05 / CB06) -> Afterimage (G-BT12) -> Ultimate Stride + Zeroth (G-BT13) | | | engine numbers: g-engine only | | | | | | | | | P7 + gunits stopgap first |
| C4 (G 2018) | G-EB02 ... G-CB07 | | | 26000-26999 | | | | | | | | | no |
| D | G-RC02, V-SS01, V-SS05 (G cards), G promos | | | 27000-27999 | | | | | | | | | no |

**2026-11-24 renumber:** every C1 set that sat in 20000-20999 (G-EB01, G-BT02, G-LD01, G-FC01, G-BT03, G-CB01, G-BT04, G-CMB01)
moved +11000 to 31241-31965 for the author's DZ-BT12.3.0 (renumber_author_230.py); the id ranges in those rows above are the OLD ones.
g_ids_free.py reads references/donor_* only (newest there: DZ-BT12.2.1): also check the author's 3.x package by hand.

**2026-11-25 C2 cleanup -> C3 team** (user: "C2 cleanup, then C3"): only the commander session edits this board; helpers report.
- Real C2 INEXACT count = 49 rows (63 with SP), from the card files' `_close` labels via tools/missing_effects.py (g-engine,
  notes/sets/c2_inexact_by_piece_20261125.md); the per-set verdict counts in the rows above predate gfix round 2.
- **KEYWORD GATE BUG (bug-desk, 2026-11-26, notes/bugs/rescue_20261126.md):** the exe's ability-active test (vf 0xa0 ->
  0x140319200, `cmp ebx,0x22; ja` -> not active) kills EVERY ability whose header keyword is > 34, AUTO and ACT alike. The author
  opens only 45 (ms3_kw_active on 0x1400b048d). About 200 G rows with Super marks 55-69 / 201-202 (Rescue 56, Unite 59, ...) were
  dead in game; vgsim engine.py _gates_ok let them through. Fix in progress: one hunk extending his ms3_kw_active (add-on engine)
  + vgsim gate closed above 34 (bench first). Every G coverage number before this fix overstates the game.
  2026-11-26: engine_g_test has the same rule (gc1_kw_active, /DGC1_KW_GATE, test build ONLY; never in the add-on, which uses the
  ms3_kw_active line instead), dinput8 sha1 3ad7d0b747d8629567de13ca1fb7b4f6d694d388. Add-on 1.8.27 / 1.8.27-T (gate + Barbtruc
  text) being built by bug-desk, NOT installed.
- **C2 cleanup result 2026-11-25:** G-BT06 / G-SD01 / G-TD08 / G-BT05 done (rows above). Still open for C2: g-engine's P1/P2
  push (waits on bench fights), P4 / P5, then ONE re-audit pass over the sets whose rows changed. P3 parked. C3 STARTED 2026-11-25.
- 2026-11-26 g-engine P1-P5 PUSHED (BENCH-ONLY warning cleared): main vgsim has top_n / numbers 958-962 / action 918 draw + number
  mode / filter 918 (placed by magia); engine_g_test dinput8 sha1 0a8a55eb15a310d9cd7fb079f44a8832c5ff3007, self test 0 failed. Main
  checks: BT08 0.1.21, BT09 0.1.14, CB04 0.1.16, FC03 0.1.16, TCB02 0.1.13 all 0 crashes, full coverage; BT07 0.1.11 (039 = three per
  name) 6000-fight check running.
- **OPEN commander items (2026-11-25):** main vgsim suite has 6 standing failures (engine parity x4, test_fc02_new Ciao,
  coverage condition 1093) - find out who broke Ciao (was green 2026-11-25 morning). P3 "cannot be chosen by" BUILT 2026-11-26
  (flag GC1_P3, one hook at 0x140117d6e replaces Pichan's 0x140117dac; statuses 620 / 621 from actions 966 / 967; TCB02 0.1.14
  rows 006/S03 #1, 035 #1, 009/S06 #2). Push OK'd 2026-11-26 on these conditions: engine_g_test rebuilt with a new sha1,
  self test 0 failed, main suite = same 6 failures, 009/S06 fights rerun after the 621 mirror fix. Labels stay INEXACT: the unit
  can still be chosen, the effect just does nothing to it, and costs aren't covered. The add-on applies it to -T only, after
  the user tests sheet g_ingame_test_sheet_20261126.md T2a-T2c. Testers get nothing.
- **Name parts 488-501 RESERVED (2026-11-26):** add-on PART_REMAP targets; any mod/test mod using one blocks make_tester_addon.
  G-BT10 test build had 488 "Garmore" -> builder B moving it. 1.8.27 / 1.8.27-T: engines vt76 28088A96 / vt77 9C8EB522 built,
  self test 0 failed, Rescue WORKS on vt76 in vgsim (closed on I:'s vt74); packs rebuild after the part move (TESTER_NUMBER was
  still 1.8.25). NOT installed.
- **Author DZ-BT12.3.3 + 3.4 (2026-11-26, downloads in I:\Dear Days 2 Author Package):** bug-desk adopts 3.4 and rebuilds
  1.8.27(-T) on it. 3.3 carries "Tristen Fixes (Penta Magus, Legion)" = our PRs -> drop those overrides. Clash list first.
- **Keyword gap (user 2026-11-26):** Dominate (13 rows: G-BT11/12, G-TD13) and the "rush ability" (G-BT10, 7) are missing from
  g_keywords_basics.md; Ultimate Stride / Zeroth not found in the C3 Super texts. g-engine sweeps every C3 release for gaps;
  Dominate goes ahead of Afterimage.
- **OPEN commander item: G engine fork.** `output/engines/engine_g_test` (gc1.c 3735 lines, 951-957 + gfix) is a separate tree:
  it lacks main's csleeve.c / egalt.c / pr04.c / speed.c, and engine-6 edited its vgdd2_engine.c / gunits.c in place. Main's
  donor_bt10_111/gc1.c has 781 lines. Merge the fork back onto main before ANY G set is installed. New G pieces: bench_genginee/engine_g
  (private copy of engine_g_test, hash base file), pushed into engine_g_test only on the commander's OK.

**2026-11-26 commander handoff (new commander session local_c5dad974; old one went red):**
- **P3 PUSHED 2026-11-26:** engine_g_test dinput8 sha1 49a5bcde9493b0b5ea733fc996bc5124be75f019 (/DGC1_P3). Main suite 909 tests,
  the same 6 standing failures. TCB02 0.1.15: 3300 fights 0 crashes, 227/227. Add-on gets P3 for -T only after the user's
  in-game test (sheet g_ingame_test_sheet_20261126.md T2a-T2c).
- **Engorge re-proven with the keyword gate OPEN:** G-TCB01 3900 fights, 207/207.
- **g-engine queue:** P7 (BT05/007 + S05 only, flag GC1_P7) -> gunits.c gu_heart_row_off stopgap (TCB01/023 #4 Hokagecongo
  369 -> 0, CB04/016 #3) -> C3 keyword sweep -> P6 -> Rapt / Thuria -> Honoly.
- **Keyword rule (USER 2026-11-26):** "dominate, ritual, magia and hollow all exist in the game already in standard" -> REUSE the
  standard cards' rows, no new engine pieces for them; g-engine checks our Ritual / magia rows match the standard encoding.
- **C3 builder B:** G-TD11 0.1.2 and G-TD12 0.1.1 DONE (output/test_mods; notes/sets/g_td11_*, g_td12_* 20261126). Waiting on
  g-engine: TD11/013 #1 (Brave active this turn), TD12/013 #2 (two units swap names). vgsim main fix: a CONT row given by a CONT
  (action 18) now applies (engine.py _cont_granted / _cont second pass; tests/test_cont_grant_cont_20261126.py); it had hidden
  the INSTALLED G-TD03/002 Ahsha +5000. Bench copies (bench_genginee) must pull it.
- **G-BT10 blocks run_set:** name_parts FAILS (036 Tamanoi lacks ラブ, 014 Blockade Ganga lacks ブロケード) + part 488 "Garmore"
  sits in the reserved 488-501 range. c2-checker fixing both; then bug-desk rebuilds 1.8.27(-T).
- **NEW user in-game bugs 2026-11-26 (bug-desk, I: read-only first):** (1) G guard tab icon shows a FORCE badge; (2) "my g-guard
  is broken all together"; (3) CPU paid a Stride cost with Valeos G2 + Plato G1 + Dracokid G0 (known hand dump, stride.lua fix
  not installed, or his new AI). Likely cause: author's 3.3/3.4 installed over Tristen's Install on I:, replacing our dinput8
  vt74 + badges.
- Nothing installed. Tester Pack folder at 6 zips (recycle on the next build).
- **c2-checker reports 2026-11-26 (after handoff):** G-BT10 0.1.4: 5100 fights 0 crashes, 282/283, negatives 24 / 0 failed, gate
  OPEN; NOT release-ready (20 never-completed rows, e.g. 007 #2 cancelled 3784/3784, 082 #1 cost never payable; 19 text-only).
  0.1.5: Garmore 488 -> **502**; Love (036) / Blockade (014) green via _test_name_part_not.h (not those parts in JP). STILL BLOCKING
  the add-on: **489 "Swordsman of Light" / 490 "Wakahirume" = builder A's G-CHB01 parts** (every build copies g_era_parts.json),
  builder A asked to move them to 503+, then BT10 rebuilds. TD11 / TD12 notes carry the gate line + keyword>34 counts (4 / 2).
- **SHARED IMPORTER BUG (c2-checker 2026-11-26):** import_super.py STATE_ROWS engorged (201) / successful (203) markers are kind 1
  (copied from D-BT05/039 #1) = ALWAYS ON: every Engorge / Success card counts as engorged / successful all the time. Fixed
  ("kind": 0) in G-BT10 only. Still wrong in G-TCB01 (8 rows), G-TCB02 (11 rows) and the sets/g_bt01 template. So the
  "Engorge re-proven 207/207" and TCB02 Success coverage OVERSTATE the game until rebuilt. Also Super Engorge rows lacked chooser
  256 (retired every other RG), fixed in BT10. g-engine FIXED its sets (markers -> kind 0: TCB01 10 rows, TCB02 12, FC03 1).
  STILL OPEN: the sets/g_bt01 template STATE_ROWS (every new C3 set copies it) -> c2-checker (pending send); vintage_pr's
  marker rows -> bug-desk (pending send; installed-side, so rebuild only, install needs the user's yes).
- **Part block CLEAR 2026-11-26:** G-BT10 0.1.6 has nothing in 488-501 (Garmore 502, builder A's Swordsman of Light 503 /
  Wakahirume 504); builder A confirms no test mod of theirs uses 488-501.
- **NEW BLOCKER: name_parts red for EVERY set** (48 findings, all retail / author cards: D-TB06 15, D-TB02 12, DZ-BT09 6). Cause
  (builder A): `output/test_mods/author_3_4_alone` (bug-desk's 3.4 test) sits in test_mods, so check_name_parts reads it.
  c2-checker also saw uncommitted edits to tools/vgsim/carddb.py + tools/mod_pipeline/check_name_parts.py. Fix (pending send):
  bug-desk moves author_3_4_alone out of output/test_mods and confirms name_parts = 0 findings with no set.
- **Builder A 2026-11-26:** G-RC01 0.1.1 DONE (notes/sets/g_rc01_revival_collection_20261126.md). G-CHB01 0.1.2: 4200 fights 0
  crashes, 195/195, negatives 0 failed, text gate 0; audit review open. G-CHB02 0.1.0 building + fighting.
- **g-engine 2026-11-26 (after handoff):** **P7 PUSHED** (BT05/007 + S05: choose the opponent's open RC, they place a hand card
  there face down + locked; flag GC1_P7): engine_g_test self test 0 failed, dinput8 sha1 0937ca7e1dccccd07d11f71c304ae1ce715e31df;
  vgsim pushed; main suite 910 tests, same 6 standing failures, 0 errors; BT05 0.1.12: 7200 fights 0 crashes, 218/218,
  negatives 0 failed; user steps g_ingame_test_sheet_20261126.md T3.
  **Engorge + Success honestly re-proven (marker fix, gate as G test sees it):** TCB01 0.1.3: 3900 fights 0 crashes, 207/207,
  negatives 20 / 0 failed (007 #1 "if engorged" now 3378 applied / 69083 not, was always on); TCB02 0.1.16: 3300 fights 0
  crashes, 227/227, negatives 0 failed; FC03 0.1.17: 7500 fights 0 crashes, 154/154. Engine pieces 919 / 915 / 1078 / 949 / 947
  still NOT seen in game.
  **gunits.c gu_heart_row_off (TCB01/023 #4, CB04/016 #3) = BY DESIGN:** it turns off the hidden Legion heart-pick row (action
  948) for Legion pairs, whose prompt can't be answered there; no printed text lost. Keep until a real Legion heart prompt exists.
  Next: C3 keyword sweep + gap list (Dominate, rush ability; reuse standard rows for Dominate / Ritual / Magia / Hollow), report
  BEFORE building -> P6 -> Rapt / Thuria -> Honoly; plus builder B's Fullfire Elk (919 on a chosen unit) + Erasmo ("was engorged
  when it left").

Id plan C1 (checked free 2026-11-13 with g_ids_free.py): 20000-20999 + 21100-21999 (21000-21092 retail). C2-D rows get one row
per release when their block is planned.

## G keywords (2026-11-17)

User: break every keyword down to its basic steps and do ALL keywords of every clan before their sets come up. Catalogue:
`notes/sets/g_keywords_basics.md` (every G keyword, its steps, first set, card count, status ready / map / build, build order).
Build list: Hollow (G-BT06), G guardian map + Darkness + Unite + Blaze (G-BT07), Charge (G-BT09), Engorge (G-BT10), Dark
Device (G-EB02), Afterimage (G-BT12), plus the Super sub-events 4 / 5 / 7 / 14 / 17 / 18 (G-BT05).
G-BT05 (2026-11-17): faces downloaded (237), FIRST TEST BUILD 0.1.0 in output/test_mods/vintage_g_bt05 (117 specs, 13 SP;
SR02 Pentagonal Magus skipped = vintage promo PR/0080 we do not have). Wired: Time Leap x6 (time_leap.py pick), sub-events
4 / 5 / 7 / 14 / 17 / 18 (events 918 / 919 gc1.c test + exe events + 0x103), Magus declare (EB07's retail steps). vgsim: 2400
fights 0 crashes, 200 / 202 rows covered, negatives 0 failed, all exe checks 0; Time Leap rows complete in fights. 2026-11-17 later: all flagged rows done -> 0.1.1, audit 191 ok / 15 INEXACT (board row). Keyword build DONE 2026-11-17 (Dark Device zone low 0xE4, Afterimage event 914, test engine); Charge / Engorge mapped (importer STATES), untested on real cards.
Tool fixes today: make_sp (missing main / JP face), vgsim cache names (hash past 120 chars), importer G_GUARD + Blaze /
Darkness / Unite + EV2FA 7 / 17 / 18 in every set's import_super.py (C1 output unchanged: no C1 row uses them).

## C1 recheck (2026-11-17, before C2)

Logs: `output/c1_recheck_20261117/` (suite.log, g_tests.log, run_all.log + run_all.sh = the vgsim-only pass over all 15 C1 sets).
- Card ids: no clash in 20000-27999 with retail, ANY donor package, mods/ or test_mods. g_ids_free.py now reads every donor
  package (it read only `donor_dzlbt02_3_2`: folder names do not sort by release).
- Engine numbers: no clash between the DD2_G_TEST pieces and what came since (Buddyfight 920-943, extraturn 910, ...).
- **Fixed**: gc1.c action 917 and buddyfight.c Soulguard both detoured retire_allowed 0x140115110 -> in a G test build the
  second hook failed ("buddyfight: Soulguard hooks installed" FAIL). Now buddyfight.c's hook calls gc1_retire_refused under
  DD2_G_TEST; gc1.c has no hook of its own. Plain build = byte-identical to 10.6.191 (core 4f74922e, fighters ba36e91b).
  G test engine rebuilt from mainline: `output/engines/engine_g_test` (self test 0 failed; run selftest.exe with the game's
  VGDD2.exe, there is no backup\VGDD2.exe.orig here).
- **Fixed**: dz_tb_buddyfight part 623 "David" (ダビデ) also matched G-BT03/052 "Promising Knight, David" (ダヴィド) -> PRIVATE
  `output/test_mods/_test_name_part_not.h` (read by check_name_parts + vgsim carddb; move the line into name_part_not.h when
  G-BT03 is installed). g_new_parts.py now skips part numbers other mods use (Buddyfight 600-631) and warns on names another
  mod already declares.
- vgsim suite 690 tests: 1 FAIL = test_buddyfight TriggerOrderPower (not G; Buddyfight session's). G tests with all C1 mods
  loaded 32 / 32 OK.
- vgsim-only pass, 100 fights per deck, Legion pass too: 0 crashes in all 30 passes, 0 new scenario / negative / row
  findings. Hunt "never completed" additions are sample size (300 fights per deck before); G-CB02 Wave rows (009, 015, 022)
  trigger often but the 3rd/4th battle rarely comes: forced boards resolve them, condition 53 reads AttackNum correctly.
- No C1 rebuild was needed (no shared input changed after the builds).

## Where the run stands (2026-11-14)

- **C1 (2015) DONE as test builds**: every C1 release has its folder, a clean 0.1.0 build in output/test_mods and an audit
  (verdicts in each set's _data/audit_verdicts.json). Full vgsim suite 627 OK (2026-11-14) (5 skipped = the G tests, which pass with
  the C1 mods loaded: 15 / 15). Nothing installed.
- **Engine**: G pieces since 2026-11-14 are compiled only with DD2_G_TEST (Time Leap tleap.c: action 914, filter 905); test
  build output/engines/engine_g_test. The installed 10.6.160 (another session) already holds the earlier G pieces (geb01.c
  913, LB4 ids, G name parts) - inert without the G mods. Nothing goes into the game without the user's ok.
- **All clans** (2026-11-14): G Cray Elementals "from all clans and nations" = two CONT rows of retail action 382
  (tools/mod_pipeline/all_clans.py, applied by every apply_hand) + clanfmt.c Clan Fight deck rule (DD2_G_TEST); nations
  not covered. Rebuilt + re-audited G-BT01/02/03/04, G-CMB01, G-FC01 (all 10 rows ok).
- Audits (2026-11-14): no 'text' verdicts left; rows without an effect of their own that do their job are ok with the
  reason (Sentinel / heal-limit marker rows, LB4 enablers via bt17.c + tests/test_g_bt01.py, Harmony markers, Stride
  paragraphs, reminder paragraphs). INEXACT = text-only rows waiting for an engine piece (C1: 46 -> 22 on 2026-11-14, 19 without SP reprints; BT03/009 = 906 before 242, BT04/009 = event 74; EB01/012, 024, 028 = engine event 912 gpower.c (test build); TD07/007, 011, BT04/048 (OR
  condition list), 025 / 038 (promo ids by name), 006 / 077 (granted rows: event 476, EV499 code in filter2)).
- **vgsim and the G test pieces (2026-11-14)**: vgsim follows the INSTALLED engine (10.6.167; 159-167 = display / UI / perf / the author's DZ-BT12 fixes vgsim already played right). The DD2_G_TEST pieces are on only with VGSIM_G_TEST=1 (ip.g_test(); run_set.py sets it for g_* sets, the G tests set ip._G_TEST) - no more VGSIM_ENGINE=158 pins.
- **G test engine pieces (DD2_G_TEST only, output/engines/engine_g_test; none installed)**: tleap.c (Time Leap 914 / 905),
  gpower.c event 912 (power increased by your card), gc1.c conditions 1071-1076 (opponent RGs at REST, rested front / back
  row, previous position RC, soul -> drop this turn, heart name in damage), action 915 / 916 / 917 + filters 904, 909, 910,
  911, 906 (left a front / back row RC), 907 (current position mask),
  908 (previous position mask), gbt01.c event 913 (your RG to your deck by your card), clanfmt.c "all nations and clans".
  Importer maps: their 802 -> 1074, 0x210 -> 912, 0x316 -> 913, filter 9 0x02 / 0x04 -> 907, 0x01 -> 908, 0x27 -> filter 8.
- **C1 inexact pass 2 (2026-11-14)**: encoded BT02/051 Schub (gc1.c action 917 = retire_allowed detour), BT04/102
  Hollyhock (retail action 56 + gc1.c filter 910 same name as a VC unit), CMB01/001 Egorg (BT16 delete + filter 911 face
  down + winaction 901), CMB01/004 + S03 Ahmes (the game's action 157 on the called unit, amount 5), FC01/009 Mikhael (gc1.c
  condition 1076 heart name in damage), and earlier the same day CB02/002, 019, FC01/013, BT04/042, 104, EB01/011, TD06/010.
  **C1 left (7 rows, 8 with S10), each with a precise INEXACT label**: BT02/012 + S10 Kaiser (a Legion mate's ACT is never
  playable), BT03/030 + 031 (no "beginning of the damage step" event: state-4 0x1400d1eb0 starts with a RIP-relative load),
  BT04/035 Balih (no "place as heart"), FC01/006 Glendios (no "deck top face down on RC as locked"), FC01/042 Pegasus (no
  count of cards put into the deck), LD01/003 Diablo (stride-cost grade reader not located).
- **Next: C2** starting with G-BT05 (started: old text, parts 453-455, Magus OWN, Time Leap rows still to wire with
  time_leap.py). C2 folders exist with provisional bases (G-BT05 22000 ... G-LD02 22530). 2026-11-17: 22000-23999 free
  except G-BT05's own cards, 24000-27999 free; next G name part 456 (non-G parts sit at <= 412 and 600-631).
- Engine backlog by row count over all G sets: Super action 912 power per counted card (171), 905 (157), 832 + cond 732
  (131), cond 808 (127), cond 802 bound from RC (98); 0x2fa sub-events 11 (61) / 3 Bloom (28). Time Leap DONE (test).

## Log
- 2026-11-19/20 (c2-checker): C2 all checked by the tools, 0 crashes everywhere: G-FC03 0.1.4, G-CB03 0.1.2, G-BT08 0.1.5,
  G-BT09 0.1.3, G-TD10 0.1.0, G-BT07 0.1.4, G-TCB02 0.1.4, G-CB04 0.1.4, G-TD09 0.1.1 (verdict counts in rows 40-48, kept by
  the builders). Earlier sets rechecked with today's vgsim: G-BT05, G-FC02, G-TCB01, G-BT06, G-TD08, G-SD01, G-SD02, G-LD02 =
  0 crashes, 0 negatives failed. New never-completed rows that the deck generator shift brought out: BT05 067 #0 and 103 #0, TD08 019 #0.
  G-CB03 0.1.2: first fights since 0.1.0 (3000 / 0 crashes); new for A: 011/S11 #1, 039B/W #1 scenario gaps; 034W #0 and Re:01 #1 never complete.
  CB04 915 time-leap rows proven by output/c2_checker/scripts/tleap_probe.py.
  Table: output/c2_checker/recheck_20261119_night.md. Suite 765 OK (8 skipped) at 00:25.
  Fixed in game terms: BT08 Maja 018/S10 end-of-turn row (held by the called RG); BT07 048/051 Rescue +3000 now applies (filter 914);
  FC03 049 Sebreeze E22 pays CB2 + discard 1. vgsim checker changes: G guardian forcing (force.py), the scenario G-guardian call,
  own-circle calls, bind-zone origins, the CB log; 915 rows checked as 'a plain call does not trigger'; later_part cuts a following "If ..." branch; coverage keywords 51-69 + 203
  labelled; hunt decks start with 4 Heal triggers (this shifts every set's fight baseline). Tests: test_force_gguard_20261119.
- 2026-11-13: board started; G-EB01 + G-TD04 folders (split from the schedule's combined g_eb01_td04, user rule: one folder
  per release), DingDongDB fetched, specs made. Errata: G-EB01/008 Grandbeat (scan #75: shield 10000, RC AUTO only) and
  G-TD04/001 Tidal Bore Dragon (scan #4: main-deck line + Stride + the AUTO), both read full size.
- 2026-11-13: G-EB01 test-ready (0.1.0): 2400 fights 0 crashes, 63 / 63 rows, forced audit + 8 hand-board tests; vgsim suite 608 OK.
- 2026-11-13: G-TD04 test-ready (0.1.0): 1800 fights 0 crashes, 22 / 22 rows, audit + test_g_td04. G-BT02 built, audit running. C1.5 (G-TD05, G-LD01, G-FC01) data + hand rows done.
- 2026-11-13: G-BT02 test-ready (0.1.0): 9600 fights 0 crashes, 183 / 183 rows; vgsim got condition 140, zone low 0x9D, event 254, the heart in zone 0x36.
- 2026-11-13: C1.5 test-ready: G-TD05, G-LD01, G-FC01 (0 crashes; vgsim force picks matching hearts).

## Where the run stands (2026-11-13, evening)
- Test-ready: G-EB01, G-TD04, G-BT02, G-TD05, G-LD01, G-FC01 (all 0.1.0 in output/test_mods). G-BT03: built, final run going.
- Data + Super drafts done, hand rows / builds pending: G-CB01 (Harmony mechanic: needs an engine piece), G-BT04, G-CMB01
  (Vanish Delete), G-CB02, G-TD06, G-TD07 (faces downloading). Ids: G-CB01 SP base moved to 20726 (46 main + 14 SP).
- Importer (sets/*/_data/import_super.py, every copy patched the same way) now maps automatically: heart 733, Legion 393 /
  Legion ACT (hand_encodings._auto_legion), event 499 family (EV499), 717, 833 Stride grade, 817 / 818 text rows, retire-then-
  bind, call-then-power (+ reorder), same-name low 0x86, old-text triggers, event 25 grade, granted / scheduled row renumbering,
  remaps for flagged and whole-by-hand rows, empty CONT markers. New set folders get all of it from sets/g_bt01/_data.
- Tools: tools/mod_pipeline/new_g_set.py, g_ids_free.py, g_trial_deck.py (printed decks from the Super deck list),
  g_new_parts.py (name parts -> g_era_parts.json + set + name_part_mod_jp.h).
- vgsim cache: carddb.load_db now rebuilds an overlay cache older than its mods' rows (it served stale rows once).
- 2026-11-17 INSTALLED (user: "how abput grb gtd and gbt02?" / "sure do both"): mods/vintage_g_eb01, vintage_g_td04,
  vintage_g_bt02, vintage_g_td05 0.1.0 + engine 10.6.198 (core c02ce0ef, fighters 9ee305bf; pins OK, live mix_04b14376cc4906ec).
  Engine: gpower.c (event 912) + gc1_live.c (filters 906 / 909, action 917) out of DD2_G_TEST; shop rows 80 G-BT02 (tab 9) /
  81 G-EB01 (tab 10) on the parked Buddyfight tiles (DZ-TB01 / 03 rows deleted), EXTRA_SHOP_MAX 26; parts 413 / 416 / 420-426
  in name_part_mod_jp.h + lower-case "gallop" (G-EB01/003 Grandgallop). Trial decks: G-TD04 recipe 228, G-TD05 recipe 229 (2026-11-20: G-TD01..05 = 225-229, moved in place from 287-285 / 283 / 282 for the author's CPU 282)
  (Buy Deck VG-TD tab 5). Art: G-BT02 + TD04 / TD05 HD from B:\Cardfight Vanguard\Hd Cardfight logos; G-EB01 pack = the
  user's chat image cleaned by Codex image-gen (one-time OK, user: "that's just it making HD"), pack outline from G-BT01,
  pixel-only version kept as pack/geb01_pack_pixel.png; G-BT02 logo cropped from its pack. Launcher $labels fixed (G-BT01 /
  MT01 had none: labels after DZ-BT10 were 2 off). Add-on: vt43 hand-patched into output/addon/engine/src (like vt41 / vt42)
  + make_addon_engine.py / make_tester_addon.py (SETS, PACKS 78 G-EB01 / 79 G-BT02, G_DECKS_LATE 139 / 140); scratch build
  self test 0 failed; package NOT rebuilt; add-on still lacks the lower-case "gallop" part. Not seen in game yet.
- 2026-11-19 (tristen-1814): G-LD01 0.1.2 / G-FC01 0.1.4 / G-BT03 0.1.2 rerun (run_set --no-legion -j 4): 900 / 7500 / 4800 fights,
  0 crashes each; vgsim checks = recheck-c1c2's (3 / 12 / 17 flagged, 0 new); audits 20/1, 118/2, 186/2 ok/INEXACT (INEXACT =
  LD01/003 Diablo, FC01/006 Glendios, FC01/042 Pegasus, BT03/030 + 031 damage-step grants: text-only, no engine piece built).
  G pieces made LIVE (user OK): tleap.c 914 / 905 (FC01/008), condition 1076 (FC01/009, moved gc1.c -> gc1_live.c), event 913
  (BT03/016): ours 10.6.199 (built output/engines/engine_10_6_199, NOT installed in the loader) + add-on vt48. vgsim with
  VGSIM_G_TEST off + engine 199 gives the same results (nothing left on a test piece). Left test-only: clanfmt.c 'all nations
  and clans' (FC01/049, 050, BT03/044, 104 Cray Elementals; Clan Fight deck check only, G-BT01 / G-BT02 Elementals shipped
  without it too). INSTALLED on I:\Dear Days 2 Author as Tester Pack 1.8.14 (sandbox save), checked by the tools.
- 2026-11-22 01:05 (gfix round 2, gfix-sets-a + gfix-checker-3, checked by the tools): CLEAN with 0 text-only rows except the parks in g_parked_abilities.json:
  G-BT02 0.1.1, G-BT03 0.1.3, G-BT05 0.1.10, G-BT07 0.1.10, G-BT08 0.1.18, G-BT09 0.1.10, G-CB03 0.1.12 (output/test_mods, vt61 / engine_g_test).
  Parked: G-BT02/012#1 + S10#1 Kaiser (mate ACT never offered), G-BT09/020#2 Artiom (heart piece). Rough: CB03/004 + S04 #1 Raindear, BT09/104#0 Honoly.
  BT05 Time Leap flags (/010, /093, /S08, /041#1) = vgsim regression (engine-4 chosen-list purge), fix in engine-5, not data.
