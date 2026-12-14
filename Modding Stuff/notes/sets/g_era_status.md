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
| C3 builder A (c2-builder session) | G-RC01 -> G-CHB01 + G-CHB02 -> G-CHB03 + G-LD03 -> G-CB05 + G-TD14 -> G-BT12 | | | 24000-24999 | | | | | | | | | started 2026-11-25; G-RC01 0.1.1 DONE 2026-11-26; G-CHB01 0.1.3 test build (7 INEXACT); G-CHB02 0.1.2 NOT ready (text gate 4, negative 1); next CHB03 + LD03 |
| C3 builder B (c2-checker session) | G-TD11 + G-TD12 -> G-BT10 -> G-FC04 -> G-BT11 + G-TD13 -> G-CB06 + G-TD15 -> G-BT13 (after Ultimate Stride) | | | 25000-25999 | | | | | | | | | started 2026-11-25; G-TD11 0.1.2 + G-TD12 0.1.1 DONE 2026-11-26; G-BT10 0.1.9 2026-11-27 (15 rows to park, then done); next chooser round, FC04 |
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

**2026-11-27 ~17:00: commander #5 = local_b6ec9497-b398-4e86-ac63-da8d909a4aa4 (c3-commander-5); #4 went RED. Handoff notes/handoffs/handoff-commander-c3-20261127c.md.**
- ~19:40: Remote Control ON. All 6 helpers told the new id (adopt-13, ids-sprites, g-engine-2 busy = queued; bug-desk-3, A-2, B-2 delivered).
- Waiting on ids-sprites' map-applied report (next step 1). Builders + bug-desk-3 still HOLD engine.py / interp.py / import_super / hand_encodings.
- State found: map DATA applied on main ~17:55 (output/backups/renumber_author_1303_20261127_152516: number_map.json + rebuild_list.txt).
  vgsim side still in bench_idsprites; .c side not yet applied (g-engine-2).
- Commander #5 orders (~19:50):
  - ids-sprites: vgsim gate = KW_OPEN (50-99, 146-255) + marker 147. Its vgsim push + g-engine-2's .c push land BACK TO BACK, then
    ONE main suite by name vs 967 / 6 / 0 errors; the 3 bench-path errors must pass on main.
  - g-engine-2: given the map path; apply to .c + test_engine_parity, then push request.
  - adopt-13: shipped rebuild list = UNION (rebuild_list A + B Harmony + heart-948 mods + board list) INTERSECT what each pack ships;
    leftover -> builders. Scan BUILT packs for our values in actions 920-969 / events 950-999 / history 370-394 = must be 0.
    Install checklist adds rotate_shop_bought (75->76) + 18701->21288 save/deck convert, backups first, read back.
- adopt-13 status (~19:55): 28-mod rebuild list from a compiled-row scan (sent to #4, re-asked); script ready (never writes mods/);
  HOLDS until the .c + vgsim pushes land; checking the save's per-pack record body+0x68114+8*idx under tiles 75 -> 76.
  - CLOSED: the record is 0 for every tile >= 63 -> no rotation for pack tiles. rotate_shop_bought (deck flags) runs as a DRY RUN only.
  - 28-mod shipped rebuild list ACCEPTED (= union rule = compiled-row scan). Test-only leftovers -> B-2: g_bt10 / bt11 / cb05 / chb01-03 / rc01.
- **~20:00 PUSHES APPROVED:** g-engine-2 engine port + .c renumber (tristen b8af81a6 / tester 0cfc4aa0, self test 0, suite 970 = the 6 +
  clash test that goes green with it); then ids-sprites' vgsim renumber (gate aligned to 50-99 / 146-255), then ONE main suite by name.
- **USER ~20:05: "everything done and ready before I wake up at 6am".** The fixed faces now cover 85 sets to the end of G (5,345 files) and
  go in NOW (wait lifted), never over a face we already upgraded. Overnight plan:
  - A-2: fixed_faces.py widened to g_* + "skip already-upgraded" rule, apply (backup) ~1 h -> changed-mod lists; then G-BT13, BT12 rebuild + fights.
  - adopt-13 (heavy lane 1): 28 + face-changed shipped rebuilds -> scan gate 0 -> engine / pack T + testers -> checks -> install -T on I:.
  - B-2 (heavy lane 2): engine.py follow-ups, test-only renumber rebuilds (+ faces), BT07 heart fix, BT10 parks, CB06 + TD15, FC04 after G guardian.
  - g-engine-2: AUTO_KNOWN 950 -> G guardian package. bug-desk-3: Magus vgsim push, PR draft (NOT sent), then helps B-2.
- **ENGINE PUSHED (g-engine-2 ~21:30):** main make_addon_engine.py ba7dc532, addon_gpieces.py 0fbcf744; engine_g_test = bench engine_g
  (backup bench_genginee/engine_g_test_main_before_renumber13); test_number_clash_author green; parity = the 4 standing.
- **USER FINAL ORDERS ~23:40 (permission for whatever the job needs, user asleep):**
  - EVERY face upgraded: sources B:\Cardfight Vanguard\Cardfight Sets FIxed + B:\Cardfight Vanguard\Hd Cardfight logos\Updated Removed Erratas
    (109 files, index.csv; replaces the faces that had the "UPDATED" errata watermark). No "skip upgraded" rule.
  - ALL of C3 INSTALLED in Tristen's pack on I: by 06:00 (overrides "G test pieces stay out of the game").
  - PC shut down by 06:00: shutdown /s scheduled for 05:58 (cancel = shutdown /a). Installs must be read back by 05:30.
  - Plan: 1.8.28-T on I: ~02:00 (+ testers on H: built only), then 1.8.29-T (Tristen) adding every C3 set handed over by 04:30.
- ~00:10:
  - ids-sprites vgsim PUSH OK (map notes/donors/dzbt13_number_map.json; badge source {i:60} -> 64 at build, 0 text edits; 18701 -> 21288
    = install-time id_move tag "1303", backup Saved Games\VGDD2\backup_before_ids_1303). It sends PUSHED straight to the team = start signal.
  - g-engine-2 AUTO_KNOWN 950 in the template (29/29); OK'd to patch the 11 C3 import_super copies.
  - A-2 faces dry run: 1,252 change (vintage 1,248 = today's + g_bt05 / g_bt09 / g_tcb02); 33 errata faces were "kept" -> ordered APPLIED
    from Updated Removed Erratas (2nd pass).
  - B-2: BT07 0.1.13 = 050 #0 step 1 -> 0x360006 only (047 stays 0x20001, agreed). C3 renumber hits: BT10, CB05, CHB01-03, RC01, BT07, BT11.
  - C3 in Tristen's pack blockers (adopt-13): G pieces in the Tristen engine + C3 SHOP_ROWS from 103 -> g-engine-2 TOP priority;
    SETS / G_PACKS + release order -> adopt-13; pack art -> bug-desk-3; G-BT13 folder -> A-2.
- **~00:40 RENUMBER WINDOW OVER.** ids-sprites vgsim PUSHED (30 files, clean 3-way). Main suite: 973 ran, the standing 6 by name, 0 errors,
  number clash green vs 13.0.5, 3 bench-path tests pass (output/ids_sprites/suite_main_20261128_0040.txt). Step 0b = save_convert_1303.py.
- A-2 faces APPLIED 23:40: 1,252 `_en` (reports output/fixed_faces/report*.json); shipped-in-add-on = bt15/16/17, eb11/12 (in the 28) +
  g_bt05 / g_bt09 / g_tcb02. Faces reach the pack from sets/ at pack time. Errata 2nd pass ordered.
- adopt-13 01:00: engines from main vt78 Tristen 07675ed8 / vt79 testers 5a176465, self test 0 both. **GO for the 28 rebuilds ~01:05.**
- ~01:10 bug-desk-3 Magus vgsim PUSH OK (interp.py e7e489ba, 40 bench fights 0 errors, suite 974 = the 6 + 1 bench-path error). PR draft NOT sent.
- ~01:15 commander #5 RED (35 exchanges): handoff notes/handoffs/handoff-commander-c3-20261128.md written; the app refused starting #6 over Remote Control, so #5 KEEPS COMMANDING overnight (handoff ready if it fails).
- ~01:30 C3 ids clean vs 13.0.5 (ids-sprites; G-TD11/12/13 moved to it from B-2). C3 PACK ART done (bug-desk-3) for G-BT10, CHB01, BT11, CB05, FC04, BT12, CHB02, CB06, CHB03; G-BT13 staged in output/c3_pack_art/g_bt13. G-RC01: NO art on B:, so its cards ship WITHOUT a shop tile; no made-up art (ask the user in the morning). bug-desk-3 takes RC01 + CHB03 rebuilds once B-2 confirms. Magus vgsim pushed (interp.py e7e489ba, test 4886cdab).
- 2026-11-28 MORNING: the 05:58 shutdown ran with the work UNFINISHED (1.8.28-T not installed, C3 not in, testers not built; the rebuilds started 05:39). User gave ONE MORE HOUR at ~06:50. adopt-13 resumed 06:56: batch 1 (10 G/promo) done, batch 2 (5 vintage + 13 G) running, ETA install read-back ~07:50, CPU regression SKIPPED. g-engine-2: the C3 add-on pieces (flags, 1968 / 963-964 / 1969-1970, P3 / Ultimate hooks, tiles 103+) are NOT on main, 1.5-2 h, bench GO; push after adopt-13's RESULT + the gate fix v in (968, 1968). G-RC01 no tile.
- ~07:45 AUTHOR RELEASED DZ-BT13.1.0 (ACT Ability bubble acttip.c, Shirley / Mira VGR cards 11101-11107, 219 files changed / 20 added; no shop tile shift). Diff: notes/donors/dzbt13_1_0_diff_20261128.md. The download folder ...DZ-BT13.0.5 was overwritten with 13.1.0 (the clean base is OK). USER: 'Do 13.1.0 first' (before C3). 1.8.28-T on 13.0.5 finishes its install (28 rebuilds done, scan gate 0). Then: adopt-13 = clean base 13.1.0 + 1.8.29-T on 13.1.0 with C3; g-engine-2 = re-port onto 13.1.0 incl. C3 pieces (bench 818217 / b0e535 on 13.0.5); ids-sprites = clash check vs 13.1.0.
- ~08:00 1.8.28-T pack refused once: his DZ-BT13 SPECS declare name parts 430-438 = ours -> add-on PART_REMAP 430-438 -> 510-518 (adopt-13), re-running. 13.1.0 update package is PARTIAL -> clean base = 13.0.5 clean base + update on top (engine = his git 54d4a3bc). ids-sprites 13.1.0 check GREEN (ids 11101-11107, his numbers 970-979 / 1000-1009 / 1550-1559 / 685-689 / hist 398-399 / filters 290-292 / kw 47 Rebirth; our badge -> 65 by name). Decisions: race rows section 9 not shipped from 1.8.29-T (author first); G-TD12/013 #2 Ida PARKED. g-engine-2 13.1.0 re-port DONE in bench, self test 0 both: tristen 067affb9 / tester 778cea1b (all pieces + C3 + G guardian); push after adopt-13's RESULT.
- ~08:15 1.8.28-T pack OK (2722 cards, 27 packs, vt78 07675ed8, exe a086351c); save_convert_1303 done (0 x 18701 left); author installer doing a FULL 6694-card build (~70 min), GAME READY ~09:15-09:20. G-RC01 art from the user (logo + pack photo cut to 887x1774) -> tiles 103 RC01 ... 113 BT13 (tristen 13.1.0 c063e9b3, self test 0). 13.1.0 name parts 439/440 (Shirley/Mira) -> ours PART_REMAP 519/520. G-TD12 0.1.2 (Ida parked) handed over. User: keep HD G-BT07/083. NEW USER JOB -> bug-desk-3: add-on install misses music + DD1 faces; installer speed (full re-render).
- ~08:25 adopt-13 hit its limit -> adopt-13-b = local_100d15c7-0d81-49fa-82dc-b1796a0e0ed4 (handoff notes/handoffs/handoff-adopt-13.md); 1.8.28-T install keeps running in the old tab. Decision: no 1.8.28 testers zip; testers 1.8.29 on 13.1.0 after the -T read-back. User: 'DD1 faces' = the old mod's 'install Dear Days 1 card effects' option (+ music) -> bug-desk-3.
- ~08:30 ids-sprites handed over -> ids-sprites-2 = local_7ec65b85-e876-4820-ae19-fc1729e188ca (handoff notes/handoffs/handoff-ids-sprites-20261128.md). Open: id + name-part check per new C3 set; suite by name after the 13.1.0 engine push.
- ~08:35 g-engine-2 handed over -> g-engine-3 = local_f5b6e5d7-1c20-4cf6-9f1a-fdc9d7637890 (handoff notes/handoffs/handoff-g-engine-2-20261128.md). 13.1.0 bench build ready (c063e9b3 / 778cea1b), push after the 1.8.28-T RESULT.
- ~08:40 B-2: HANDED BT07 0.1.13, BT10 0.1.12, BT11 0.1.5, CB05 0.1.5, CHB01 0.1.7, CHB02 0.1.8 (JP titles notes/sets/g_c3_jp_titles_20261128.md); CHB03 0.1.7 + RC01 0.1.2 testing; CB06 / TD15 next; FC04 after the G guardian push. PARK OK (commander): G-RC01 002#0 + S02#0 (four-zone 'up to three' call select), 014#1 (Battle Sister count look), 017#0 (ride-from name + GC grade 1 + LB5), queued for g-engine-3. RC01 JP title = its EN title (EN-only set).
- ~08:45 bug-desk-3 (notes/bugs/addon_install_dd1_and_speed_20261128.md): SLOW INSTALL = OURS. addon_textures feeds prebuilt textures, so his TextureKeep never records tex (I: manifest tex 1 of 6396) -> every full build re-renders all, twice. GO plan A (skip addon_textures when his modtool has cards_ahead + TextureKeep) + seed tex/tex_crc from the 1.8.28 pack, benchmark first, make_addon_exe rebuild, for 1.8.29-T. DD1: data + hooks on I:, but every Options row reads DD2 (sandbox save); status check after GAME READY.
- **~08:34 1.8.28-T INSTALL FAILED on I:** after the full 6694-card build: his 13.0.5 modtool takes badge codes 50-63 only; our G Guardian 64 refused (the skipped pre-install check_addon_build = my call). I: reverted to original files, NOT playable (dinput8 still 283a071f). Real save untouched by the install (save_convert_1303 done before, backup output/backups/save_convert_1303_20261128_074449). **USER PICK ~09:00: A = 1.8.29-T on 13.1.0 + C3 NOW** (13.1.0 modtool takes 50-113, ours = 65). adopt-13-b: 13.1.0 base, pack, check_addon_build BEFORE install, install, RESULT. g-engine-3: gate fix done (3/3), source check + rebuild + push request. bug-desk-3: speed fix only if ready before the pack. DD1 'card effects': no installer of ours or his asks that; his installer adds dd1faces / dd1music / dd1foil / dd1supply automatically; Options rows on I: read DD2 -> asked the user where they saw the prompt.
- ~09:30 13.1.0 clean base READY (adopt-13-b: 13.0.5 renamed + update, 2 removed files recycled, manifest 11773 / 0 bad). g-engine-3 PUSH APPROVED (13.1.0 engine + C3 + G guardian; tristen c063e9b3 / tester 778cea1b before the vt80/vt81 + 1.8.29 bump; suite = 6 + test_no_name_part_clash, closed by adopt-13-b's PART_REMAP push). bug-desk-3 plan A (skip addon_textures; his 16 threads 20.9 vs today 7.8 cards/s) push approved before the pack; seed PARKED (unsafe, 1.8.30). USER: testers' zip gets NO C3 (testers only get sets the user approves). A-2: G-BT12 ~11:00, G-BT13 ~14:00 (session paused 00:30-09:09; faces pass 2 applied, 0 stamped faces). CUT-OFF: 1.8.29-T = every C3 set handed by ~11:00; G-BT13 + late sets = 1.8.30-T this afternoon.
- ~09:45 ENGINE PUSHED (g-engine-3): 13.1.0 + C3 + G guardian, tristen vt80 3ca005dd (C3 gate strings) / tester vt81 bcbbe1ab (no C3), self test 0 both; suite 981 = 6 + name-part clash (adopt-13-b closes). bug-desk-3 plan A PUSHED: addon_install c8de1cb2, install-addon.exe 9e3f811a (vs 13.1.0). B-2 HANDED all but FC04: BT07 0.1.13, BT10 0.1.12, BT11 0.1.5, CB05 0.1.5, CB06 0.1.3 (19 parked), CHB01 0.1.7, CHB02 0.1.8, CHB03 0.1.7, RC01 0.1.2 (4 parked), TD15 0.1.2, LD03 0.1.1, TD14 0.1.2 (+ TD11/12/13 from ids-sprites). FC04 now (~30-40 min). G-BT12 ~11:00 (A-2). import_super patches held until the pack.
- ~09:55 adopt-13-b bench PUSHED (C3 SETS / G_PACKS, race rows out, PART_REMAP 439/440; name-part clash test OK vs 13.1.0). Testers' 1.8.29 (no C3, vt81) building with check_addon_build + his load_icons / name-part check. 14 C3 handed + scan 0. FC04 0.1.3 (48 G guardian rows parked) as the safe copy, 0.1.4 unparked if green by ~10:50. bug-desk-3 handed over -> bug-desk-3-b = local_e166475b-fcb7-4206-a6d7-e575e4077040 (waits: user's DD1 answer + GAME READY).
- ~10:56 TESTERS 1.8.29 BUILT (no C3; Vintage-Addon 333,711,000 B + RP-Fighters 116,738,340 B; 1476 cards; vt81 bcbbe1ab; exe 9e3f811a; check_addon_build 5454/5454 rc 0; his load_icons 50-65 OK; name parts 0 clashes; 6 zips). **1.8.29-T STARTED 10:56** with 16 C3 sets: RC01 0.1.2, TD11 0.1.3, TD12 0.1.2, TD13 0.1.2, TD14 0.1.2, TD15 0.1.2, LD03 0.1.1, CHB01 0.1.7, CHB02 0.1.8, CHB03 0.1.7, BT10 0.1.12, BT11 0.1.5, BT12 0.1.4, CB05 0.1.5, CB06 0.1.3, FC04 0.1.3 (48 G guardian rows parked; 0.1.4 = 39 unparked rides 1.8.30-T). Out: G-BT13. 1.8.30 queue: FC04 0.1.4, CB06 Delete rows (6 by retail actions + 020 engine piece, g-engine-3 writes -> B-2), BADGE_PX[65] (ids-sprites-2, 134 px), Witch/ウィッチ part for CHB02/052, G-BT13. User asked: author 'avoid' number table -> ids-sprites-2.
- ~11:05 A-2: G-BT12 0.1.4 handed (245 rows 210 ok / 35 INEXACT, 6600 fights 0 crashes). G-BT13 0.1.1 building, hand-off ~12:15 (ids 25801-25910 / SP 25921-25932 / Re: 25941-25945, JP 究極超越, errata faces + printed text for 015/017-020/023/027, Ultimate Stride 001/002 #0 built with GU_ULTIMATE; 016/S10 'Liberator' only). **PARK OK (commander): 74 G-BT13 rows**, list with the exact numbers as reasons in output/c3_builder_a/g_bt13_parked_20261128.txt (Super-only actions 1328/1329/1334/1336/1337/1306/1058/1059/936/938/964, conds 1338/1340/1341/1344/369/892/1061/762, EV499 G-sentinel filters, filter 9 0x28000002, 905 counts, 808/802 subs, name part 773 Blademaster; 001/002 'return -> remove G zone') -> g-engine-3 queue after CB06.
- ~12:15 1.8.29-T packed 11:27 (3791 cards, 16 C3, vt80 3ca005dd, exe 9e3f811a, 6 zips); install STOPPED at the pre-install gate (B-2's 11:33 park-file edit unparked FC04 0.1.3's 39 rows) -> restored -> INSTALL RE-RUN started ~11:55. Lesson: park file is read at install time; 1.8.30 freezes a copy in the pack. G-BT13 0.1.1 HANDED 12:10 (305 rows 229 ok / 76 INEXACT, 5400 fights 0 crashes, 74 parked; Ultimate Stride probed OK but never strode in fights -> in-game check). FC04 0.1.4 GREEN for 1.8.30-T (7500 fights, 39 rows unparked). B-2 at RED -> A-2 takes CB06 Delete rows (g-engine-3: all 7 = retail encodings, 0 engine code). Witch/ウィッチ = known add-on limit (one JP text per part), 1.8.30 follow-up. AUTHOR TABLE done: notes/donors/our_reserved_numbers_for_author_20261128.md + SHORT version sent to the user (spot-checked ids + 19NN).
- **14:30 1.8.29-T INSTALLED on I: (adopt-13-b RESULT, commander verified):** dinput8 sha1 3CA005DD (vt80, read back by the commander), status: 11773/11773 files, cards 7769/7769, fan fighters 64/64, DD1 faces 4154/4154, music 22/22, supply 69/69, foil in, Omega Glendios recolour 14/16 (bug-desk-3-b looks). install-addon.exe 9e3f811a. Real saves 0 diff. 16 C3 sets in (BT13 -> 1.8.30-T). Pre-install check took ~1.5 h (11:55-13:33) -> adopt-13-b plans a faster one. Witch hook partalt.c PUSH OK (vt82 0a43b2fc / vt83 c6efe7c6). CB06 0.1.4 (Delete) handed for 1.8.30-T.
- ~15:05 USER: 'after all that is done ... archive all the chats, start a new commander ... C4 done by 10pm tonight and installed'. USER BUG: G-BT08 + G Guardian icons broken in game -> ids-sprites-2. User sent an ULTIMATE STRIDE badge (output/badges/ultimate_stride_from_user.webp) -> our 2nd badge. Author released DZ-BT13.1.1 (full, extracted) -> user's call for 1.8.30-T. **COMMANDER #6 = local_72e4aa49-ef94-428c-91a6-d8cb984153a6** (handoff notes/handoffs/handoff-commander-6-20261128.md). Commander #5 hands over here.

**2026-11-28 ~16:00: commander #6 = local_72e4aa49-ef94-428c-91a6-d8cb984153a6 (c3-commander-6). Commander #5 deleted. Briefs: notes/handoffs/team_briefs_commander6_20261128.md.**
- Remote Control ON. USER ORDER: new team, finish all the work, C4 installed on I: by 22:00.
- USER BUGS (16:00, exact): (1) GB8 = Generation Break 8 (not G-BT08): FC04/018 shows circled (2) after "1/Turn"; (2) FC04/029 Ellise shows plain "[G Guardian]", no badge (GB1 fine); (3) FC 2014 tile at end of VG-BT tab after G-BT12 -> release order / own tab; (4) G-RC01 stops being a pack, its new cards -> "vintage pack 06"; (5) shop decks missing.
- PLAN: ONE install. From logs: pack ~30 min, check 98 min, install 56 min = ~3 h. **CONTENT FREEZE 18:45** -> 1.8.30-T = 1.8.30 queue + C4 + bug fixes. Base 13.1.0 unless the user picks 13.1.1. Not ready by 18:45 = parked / next pack.
- NEW TEAM 16:10: pack-lead-6 local_52aaade9-60ea-4ca8-8e1b-9c63017d76c2 (pack/check/install, bugs 3+4, tile numbers by 17:00); icons-6 local_6d4990ef-5950-4216-a614-a4355348f204 (bugs 1+2, Ultimate Stride badge); c4-builder-x local_ab2c952e-6e02-431b-a68e-580c77986cd1 (G-EB02 26000-26199, G-EB03 26200-26399); c4-builder-y local_609eb76a-ab76-4063-ad68-c2b47812c2d5 (G-BT14 26400-26699); c4-builder-z local_0cdc864d-a206-4674-960a-a4df63452726 (G-CB07 26700-26799). decks-6 (shop decks) = proposed card, app cap.
- ~16:35 USER: base stays DZ-BT13.1.0 tonight (13.1.1 next pack). Old Claude scratch on H: (~23 GB, unused since 11-25) deleted on the user's yes.
- ~16:45 TILES FINAL (pack-lead-6): RC01 tile gone; C3 103 CHB01, 104 CHB02, 105 BT10, 106 CHB03, 107 FC04, 108 CB05, 109 BT11, 110 BT12, 111 CB06, 112 BT13; C4 113 G-EB02, 114 G-EB03, 115 G-BT14, 116 G-CB07 (engine rows in now). Bug 3 GO: FC02 -> tab 10, sort 1112 (vt84 Tristen). Bug 4 GO: RC01 new cards 001 / 013 / S01 -> VINTAGE-PR06 (tile 102), Tristen only; vintage_g_rc01 still ships its cards.
- ~16:50 icons-6 ROOT CAUSES, DATA ONLY (no engine): GB:N = E07C+N -> sprite N+74, only GB1-3 have pictures (GB8 = sprite 82 = circled 2; 48 GB8 + 4 GB4 rows) -> our badges 66 Ultimate Stride, 67 GB4, 68 GB8 by name; "[G Guardian]" plain text in 66 cards / 14 sets (only G-BT07..CB03 fix_texts converted) -> one shared conversion in make_tester_addon. Exe rebuild for BADGE_PX. Hand-over by 18:00.
- 18:28 c4-builder-x: G-EB02 + G-EB03 MISS the freeze (DDB 91/91 both, faces done, make_specs stops at errata 014s -> OLD_TEXT; nothing built). Keeps going for the next pack. Its fixed_faces run also replaced faces in td13/td14 source folders (17 each).
- 18:42 freeze 18:50 hard: BT14 / CB07 in only if handed by then. EB02/EB03 out of 1.8.30-T.
- 19:02 engine vt84 built, self test 0, sha1 6DB0D20E ({72,"FC02",200,10}, C4 rows 113-116, no RC01 row). icons-6 HANDED (badges 66 Ultimate Stride / 67 GB4 / 68 GB8 + [G Guardian] conversion in main make_tester_addon 18:56; 363 badge uses, 0 left; handoff notes/handoffs/handoff-icons-6-20261128.md).
- **19:36:26 1.8.30-T FINAL RUN started, NO C4** (none handed: EB02/EB03/BT14/CB07 all unbuilt at the freeze; builders continue for the next pack). 17 C3 mods, scan 0, exe 36acdc0a. Chain: pack -> recycle 1.8.27-T -> check (frozen park copy) -> load_icons / name parts -> install I: -> read-back. Log-based end ~22:40 at the earliest (NOT 22:00).
- Shop decks: 1.8.27-T = 1.8.29-T (13 shop decks, TD14 135 ... G-TD10 147); C3 trial decks G-TD11..15 / G-LD03 were never made shop decks -> decks helper next pack (index 148+, recipes 188+).
- 20:44 old Claude scratch deleted: H: 83 -> 107 GB free.
- **~20:50 USER ORDER: "shut down once everything is done and all of g is in tristen".** PC stays on until 1.8.31-T = 1.8.30-T + ALL 4 C4 sets + C3 shop decks is INSTALLED on I: and read back; THEN the commander (only) runs `shutdown /s /t 300` (cancel = shutdown /a). No early shutdown, no blind loops: if a step is blocked with no way forward, stop and tell the user.
  - icons-6 -> NEW JOB shop decks (G-TD11..15, G-LD03 + any other G trial decks; idx 148+, recipes 188+). decks-6 card withdrawn.
  - z helps x with G-EB03 after CB07. pack-lead-6 makes the 1.8.31-T scripts after the 1.8.30-T RESULT and packs when all C4 + decks are handed.
- 21:32 pack-lead-6: 1.8.30-T PACKED 19:36-20:36 (60 min; 3918 add-on cards; zip 846,118,921 B; vt84 6DB0D20E match; exe 36acdc0a). Icons fix CONFIRMED in the pack log (badges 65-68 shipped + 4 PNGs). Tiles 76-112, no RC01 pack, PR06 has RC01/001, /013, /S01. 1.8.27-T pair recycled (6 zips). Install stopped once on its own script bug (frozen park copy path), park file frozen by hand 21:23 (sha1 1f7226ca, unchanged since 14:46), install chain RESTARTED 21:28. **GAME READY ETA 23:45-00:15** (logs). Install holds heavy.lock.
- 21:42 x: EB02 0.1.2 / EB03 0.1.1 rebuilding (check_refs slip fixed), parks 32 + 31 (output/c4_builder_x/). z: CB07 0.1.0 building + vgsim, name parts 510/511 (asked to check vs PART_REMAP 510-518). y: BT14/047 needs a name_part_not line (Saver 505). icons-6 FINAL GB4/GB8 PNGs (game's own glyphs) -> 1.8.31-T.
- ~22:00 **G-BT14 0.1.1 BUILT + vgsim-tested** (y): output/test_mods/vintage_g_bt14, 115 cards, ids 26401-26643, rows 230 ok 154 / INEXACT 2 / park 74 (output/c4_builder_y/g_bt14_parked_20261128.json), 4500 fights 0 crashes, JP 竜神烈伝, tile 115. Open: 047 name_part_not line, 6 SP printings (DDB 429). For 1.8.31-T.
- 22:30 x STOPPED (2-cycle rule): EB02 0.1.2 1,377/4,500 crashes (26003#3 G-EB02/003 hidden row), EB03 0.1.1 9 crashes (26215#2). Handoff notes/handoffs/handoff-c4-builder-x-20261128.md -> y takes over (park crashing rows, refight).
- 23:12 pack-lead-6 CORRECTED times: install folder mirror 21:30-22:35 (65 min, reused 1.8.25 folder); check_addon_build started 22:35:07 -> ~00:15; **1.8.30-T GAME READY ~01:15** (logs). 1.8.31-T scripts ready (vt86 title build needed); no content cache tonight (unsafe: one make_mod over all cards). Missing for 1.8.31: CB07 art + 4 JP titles, all C4 HANDED, icons-6's decks change in main.
- ~23:30 **G-CB07 0.1.0 HANDED** (z) for 1.8.31-T: output/test_mods/vintage_g_cb07, 67 cards, 100 live / 1 INEXACT / 50 parked (output/c4_builder_z/g_cb07_parked_20261128.txt), 3300 fights 0 crashes. Split now: y = G-EB02 crash fix, z = G-EB03 crash fix. Asked user: run 1.8.31-T overnight or shut down after 1.8.30-T.
- 23:40 1.8.30-T checks GREEN: check_addon_build 22:35:07-23:08:33 (**33 min**, 7896/7896 cards, 14779 rows, gate 0 unparked / 180 parked); preinstall 23:08:39 load_icons 50-68 OK, name parts 0 problems. install-addon.exe running since ~23:09 -> **GAME READY ~00:05** (logs). 1.8.31-T budget ~3 h 40 from pack start (pack 60 + mirror into the 1.8.29-T folder + check ~35 + install 56).
- ~23:40 y: BT14 047 not-line added (name parts 0), 6 SPs fetched, 0.1.2 building on heavy2 (0.1.1 = fallback, tested).
- **00:08:11 1.8.30-T INSTALLED on I: (pack-lead-6 RESULT; commander read back dinput8 6DB0D20E = vt84 at 01:14).** Status DZ-BT13.1.0 + add-on 1.8.30, cards 7896/7896 (3918 add-on), fighters 64/64, files 11773, fingerprint CCD8-1EB3; real saves 0 diff; shop-deck rotate dry-run 52 rows / 0 changes; FC04/029 {i:65}, FC04/018 {i:68}; FC02 tab 10; no RC01 tile; PR06 has RC01/001, /013, /S01. No C4. 6 zips. 1.8.29-T folder kept.
- 00:18 **G-BT14 0.1.2 HANDED** (y): 121 cards, rows 245 ok 164 / INEXACT 2 / park 79, 4500 fights 0 crashes, name parts 0.
- 01:15 old chats: all 5 "not found" (already removed). 1.8.31-T packs once EB02 (y) + EB03 (z) are green; decks may follow later if late.
- 00:48 **G-EB03 0.1.2 HANDED** (x kept going after the 2-cycle stop): 4500 fights 0 crashes, 146 ok / 1 INEXACT / 32 parked (output/c4_builder_x/g_eb03_park_keys_20261129.json). EB02 0.1.4 (008 #0/#1 parked) fights since 00:47. 01:20: x owns EB02/EB03; y + z STOPPED on them (handoffs only). Commander chat at 35 exchanges: handoff-commander-7-20261128.md updated.
- **SHOP DECKS HANDED** (icons-6) for 1.8.31-T: 9 G decks G-TD06, 07, 08, 11-15, G-LD03 = shop idx 148-156, recipes 190-198 (188/189 = TD14 fillers), 0 clashes vs 13.1.0; G-SD01 PARKED (no printed list); G-LD03 tile = its 001 face (no box art). New rows after all existing -> no bought flag moves. 210 vgsim fights 0 crashes. Handoff notes/handoffs/handoff-icons-6-shopdecks-20261129.md.
- 01:50 **ALL 4 C4 HANDED**: G-EB02 0.1.4 (x, 4500 fights 0 crashes, 41 keys), G-EB03 0.1.2 (x, 35 keys), G-BT14 0.1.2 (y, 79), G-CB07 0.1.1 (z, 50; name parts moved 510/511 -> 521/522, PART_REMAP clash). vt86 BE2FE273 built 01:00 (self test 0). C4 JP titles in main G_PACKS (EB02/EB03 = EN, BT14 竜神烈伝, CB07 歌姫の祝祭 verified on DDB). GB4/GB8 redrawn PNGs in.
- 01:55 commander: park merge GO (new keys only, backup); pack 1.8.31-T with all 4 + 9 shop decks. Blocker check first: 510/511 still in BT14 / EB02 / EB03 mod.json -> pack-lead decides if y must rebuild those 3.
- **02:47 1.8.31-T CHAIN STARTED** (pack-lead-6, tab c1): all 4 C4 (EB02 0.1.4, EB03 0.1.2, BT14 0.1.2, CB07 0.1.1) + 9 shop decks + redone GB4/GB8 + vt86 BE2FE273. Park file 184 -> 389 keys (205 new; backup output/addon/g_parked_abilities.before_c4_20261129_024641.json), frozen from now. Install folder = the 1.8.29-T one. name_part_not lines stay vgsim-only (no add-on tool reads them). 02:50 asked: 510/511 in 3 mod.json files, pack source?
- ~03:00 1.8.31-T STOPPED at the scan gate (nothing packed): CB07 0.1.1 has old Harmony 47 (kw + filter 8) in ~11 super_rows -> must be 147. z fixes -> CB07 0.1.2. Commander: WAIT (all of G in one pack).
- ~03:10 name parts come from each mod.json (make_tester_addon stops on PART_REMAP 510-518): EB02 0.1.4 + CB07 OK (521/522); EB03 -> 0.1.3 (x), BT14 -> 0.1.3 (y), parts-only rebuilds. Chain restarts when CB07 0.1.2 + EB03 0.1.3 + BT14 0.1.3 land.
- 04:30 ALL READY: CB07 0.1.2 (Harmony 46/47 -> 146/147, 3300 fights 0 crashes), BT14 0.1.3 (y 04:19, parts 521/522, cards byte-identical), EB03 0.1.3 (x 04:25, 1500 fights 0 crashes), EB02 0.1.4. GO for the 1.8.31-T chain. --wide scan still flags vintage_g_bt01 (3) + g_eb01 (1), action 948 -> pack-lead judges.
- **~04:37 1.8.31-T PACK STARTED** (pack-lead-6, tab c1): scan gate 0 (z's BT01/EB01 948 hits were a scan without VGDD2_ADDON_FROM_TEST_MODS = old mods/ copies; 0 with the pack's env). vt86. C4 EB02 0.1.4 / EB03 0.1.3 / BT14 0.1.3 / CB07 0.1.2, all parts 521/522. Park file frozen (389). Budget: pack ~60 + mirror + check ~35 + install ~56.
- **05:42 1.8.31-T PACKED** (04:51:54-05:42:01, 50 min): 4287 add-on cards, zip 932,876,711 B, vt86, badges 65-68 (redone GB4/GB8), tiles 76-116, 22 shop decks (new idx 148-156), park copy frozen. 1.8.29-T pair recycled (6 zips); install folder = old 1.8.29-T folder renamed; 1.8.30-T folder = fallback. 05:42 robocopy mirror running (slow drives this morning), then check ~35 + install ~56. I: still 1.8.30-T (dinput8 6db0d20e at 05:58).
- 07:19 1.8.31-T check GREEN (8265/8265 cards, 15551 rows), 07:20 preinstall 0 problems (badges 50-68, 249 name parts). install-addon.exe running since ~07:21 -> GAME READY ~08:20 by the 56-min log. Helpers icons-6 / x / y / z ARCHIVED on the user's yes (~07:00).
- **08:14 1.8.31-T INSTALLED on I: = ALL OF G IN TRISTEN'S PACK.** Commander read back 08:16: dinput8 BE2FE273 = vt86; status DZ-BT13.1.0 + add-on 1.8.31, files 11773 current, cards 8265/8265 (4287 add-on), fighters 64/64, DD1 faces 4154, music 22, supply 69, foil in, Omega 14/16, fingerprint B91D-06D9; shop rotate dry run 0 bought marks change (new G decks 55-60 rows). Checks: cab 8265/8265 15551 rows; preinstall 0 problems (badges 50-68, 249 name parts). User is up, so no shutdown.
- 08:20 H:\claude = Windows TEMP (TEMP/TMP=H:\claude), 193 GB of tool temp leftovers since 11-14 (vgsim_lu* x4399, dz_tb_buddyfight 1.6 GB each, ...). Cleanup asked; delete needs the user's explicit OK.
- Old team NOT stopped (app refused stop_session): adopt-13-b, ids-sprites-2 may still run; new team reads their files only. Archive after the install.

**2026-11-27 ~12:20: commander #4 = local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf (c3-commander-4), runs the APPROVED plan notes/handoffs/plan_dzbt13_then_c3_20261127.md.**
- Remote Control ON. Team briefs: notes/handoffs/team_briefs_commander4_20261127.md (adopt-13, ids-sprites, g-engine-2,
  bug-desk-3, builder A-2, builder B-2). The app refused starts from the commander, so the user starts them by hand.
- Old builder B local_17a74100 is GONE (not in the session list) -> builder B-2 replacement (hand-over handoff_c3_builder_b_20261127.md).
- GATE: phase 1 waits for bug-desk-2's (local_be114d8e) 1.8.27-T I: install RESULT line (asked for sha1 283a071f, save diff 0,
  <= 6 zips). Until GO: read-only prep, builders on light lanes for vgsim-only work.
- **1.8.27-T INSTALLED on I: 07:13 (bug-desk-2 RESULT, verified by commander #4):**
  - `I:\Dear Days 2 Author\dinput8.dll` sha1 283a071f (read back).
  - status log: 10841/10841 package files, 6396/6396 cards, 64/64 fan fighters, fingerprint C503-5097.
  - Zips: 6 (1.8.25-T + 1.8.27-T x2 in Tristen's Install, 1.8.27 x2 in Testers Install). H: untouched.
  - The save-diff 0 line is bug-desk-2's word; the commander did not find it in the log files.
  - Install log note for ids-sprites: "Buddyfight flag: icon sheet sprites 199-238: 0 file(s) written (sheet 239 sprites, expected 199)".
  - bug-desk-2 stopped. **PHASE 1 GO.**
- **Team started by commander #4 (user: "you start them from here"):**
  - adopt-13 = local_3cd7e95e-b999-46c3-8013-9a1cb5053921
  - ids-sprites = local_bfafc52e-a69f-40d7-be2a-272494a7b065
  - g-engine-2 = local_52f6300e-1136-4467-988b-bdfc882f702d
  - bug-desk-3 = local_ab66152d-b6a6-4730-92c3-927f9f1281f2
  - c3-builder-a-2 = local_3bc6ee29-6d6d-4478-966e-82bf55584aee
  - c3-builder-b-2 = PROPOSED card task_e1ee4a32 (the app caps 5 at once); the user starts it.
- **adopt-13 STARTED** (donor notes -> clean base -> 3.4 vs 13.0.3 diff).
- **vgsim end-phase unlock edit REVIEWED OK (builder A-2):**
  - The change: engine.py `_phase_end` now calls `self.unlock(u)`, which also fires 233 + 231 (still the owner's turn).
  - result(0x1E) is a no-op there. keep_locked 560 / 906 untouched.
  - test_endphase_unlock 1 OK.
  - Left UNCOMMITTED on purpose: engine.py holds ~348 uncommitted lines from many sessions (last commit 11-18), and the same hunk also has D-BT02/086's fire(45). A 3-line partial commit gains nothing. It's live in the tree.
- **G-BT13 DDB fetched (builder A-2):**
  - 127 codes (110 + 12 SP + 5 Re:) -> 122 new ids, fit 25800-25999.
  - 28 G units, including the Ultimate Stride Zeroth Dragons 001 / 002.
  - Re:03 = G-CB02/002 and Re:05 = G-FC01/017 (reprints we already build).
  - 052 Colburn ck = DZ-PS01/029: not in the author's 13.0.3, so it's ours.
  - Waits on: c3-builder-b-2's 302 suite (card not started yet), then the commander's GO after the phase 1 id moves.
- **c3-builder-b-2 = local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4 (started by the user from the card).**
- **vgsim event 302 fix ACCEPTED:**
  - Full main suite: 967 tests (965 + 2 new), 6 failures = the baseline 6 BY NAME, 0 errors, 21 skipped. AttackEvents passes again.
  - Log: output/c3_builder_b/vgsim_tests_20261127_0834.txt.
  - **New baseline = 967 / the same 6.**
  - Follow-ups OK'd (B-2): drop the unreachable gated line in _attack_events, 2 docstrings, a retail D-SS09/002 test.
  - Builder A-2 reruns G-BT12 016 / 035 / 036 now.
- **ids-sprites INTERIM:**
  - Card ids clean: his D-PR 13942-13953 + DZ-BT13 21201-21561 are not ours. 25800-25999 still free.
  - **ENGINE CLASH:** his DZ-BT13 blocks are actions 920-969, events 950-999, history 370-394. Our Buddyfight 920-943, gc1 941-962, gunits 948/963-965, pr04 966 and history 370 sit inside them. Hard hits: actions 960 / 961 / 963, events 960 / 961.
  - **RULING:** move us out of his WHOLE blocks. ids-sprites owns ONE map file + script (sets JSON, templates, vgsim, benches). g-engine-2 applies the same map to the .c files. Builders make no vgsim engine.py / interp.py edits during the map window.
  - **BADGE:** his 63 = Fantome Skill (last code), 60-62 = Gift. Our G Guardian 63 moves (64+ needs an engine range raise, or share a 55-59 slot). ids-sprites + g-engine-2 decide.
  - **SHOP:** his DZ-BT13 = row 75, D-PR-2025 76, CUSTOM 77 -> our rows from 75 shift +1. The I: save needs rotate_shop_bought (backup + dry run first).
  - No card id moves -> no save / deck id convert so far.
- **G-BT12 016 / 035 / 036 302 probe OK (builder A-2):**
  - A dominated attack queues each row once and it resolves. A normal attack queues 0.
  - The old fight counts came from the wrong 302 and are void. In real fights these rows need 002 #1, the only Dominate.
  - BT12 rebuild + set_check fights AFTER phase 1 + the number map. 002's "battles all rear-guards" = single battle (INEXACT, old shortcut).
  - G-BT13: prep only (faces / text / Ultimate Stride draft). Template pull + build on GO after the map.
  - **G-BT13 prep DONE (builder A-2), output/c3_builder_a/g_bt13_prep/:**
    - 6 more reprints (032 / 040 / 044 / 050 / 051 / 108).
    - Ids: mains 25801-25910, SP 25921-25932, Re: 25941-25945.
    - ultimate_stride_draft.py: TO CHECK = event 955's new number after the map + the G-zone select-all fields.
    - Waits on the map + GO.
- **adopt-13: donor note DONE**, notes/donors/donor_dzbt13_0_3_adopted_20261127.md.
  - Clean base `Tester Pack\_clean_base_DZ-BT13.0.3`: 11764 files, 0 failed, matches the zips.
  - What's new, engine 10.6.221:
    - 299 new cards (13942-13953 + 21201-21561, free)
    - shop row 75 = DZ-BT13
    - badge 63 = Fantome Skill
    - ranked custom ban table in exfmt.c
    - searchfold deck search
    - name parts / CPU recipes / decks unchanged
  - Ours move:
    - shop tiles 75+ -> 78+
    - G Guardian badge 63 -> 64
    - KW_OPEN 46 -> 47
    - the gc1 / gunits / pr04 / history-370 numbers inside his reserved blocks
  - **HOOK CLASH:** his new hook on 0x1402dbad0 = our gc1 Hyakko hook -> g-engine-2 chains or moves ours (his wins), with a self-test line proving both run.
  - **g-engine-2 port on 13.0.3 (bench only):**
    - Every anchor applies, both profiles compile: tristen bf572078 / tester 0cd83788.
    - Self test 11 failed, all number clashes.
    - Deck search: no conflict (his searchfold.c only detours str_find).
    - His package lacks searchfold_table.h; it was taken from his upstream 3299818b.
    - Hook 0x1402dbad0: g-engine-2 chains it.
    - **COMMANDER GO:**
      1. All our numbers in his blocks -> our block: actions / events 2000+, history 370 -> 2000. ONE map, owned by ids-sprites (data / templates / vgsim / benches); g-engine-2 does the .c files.
      2. Harmony kw 46 -> 146; KW_OPEN drops 46 / 47.
      3. buddyfight.c out of the add-on (no card uses it; source kept; grep first).
      4. Port-trap guard on his "Numbers of E..." headers.
      - (b) No engine_g_test merge: the build-time combine is enough, but every I: DLL comes from the add-on path, with a guard on csleeve / egalt / pr04 / speed.
    - Rebuilds after the map, roughly: G-BT04 / 06 / 07 / 08 / 09, G-CB03 / 04, G-FC03, G-LD01 / 02, G-SD01, G-TCB02, MB, PR, VZ, plus every set with heart 948 (incl. vintage BT16 / 17, TD14 / 16 / 17, EB11 / 12).
  - **G-BT11 0.1.4 + G-TD13 0.1.1 release reports (builder B-2)**, notes/sets/g_bt11_demonic_advent_g_td13_evil_eye_sovereign_20261127.md:
    - BT11:
      - 6000 fights 0 crashes, 323 ok / 23 INEXACT, coverage 346/346, negatives 17 / 0, 15 never completed (parked).
      - 1 collision WARNING: 102 ILLUST (install blocker, bug-desk-3).
      - Probe 9/10: U020 dominated hit = vgsim gap (no battle record, cond 140) -> g-engine-2.
      - **Uses DZ-BT13-block numbers** (action 948, events 951 / 958 / 961) -> rebuild after the renumber.
    - TD13:
      - 900 fights 0 crashes, 25 ok / 1 INEXACT, coverage 26/26, no collisions, no clashes.
      - 007 Genkai never completes (needs a Shiranui dominator); probe G007 proves it.
    - FC04 re-import waits on the G guardian package. BT07/047 + 050 heart fix rides BT07's renumber rebuild.
  - **ids-sprites clash check DONE** (13.0.5 adds no new blocks):
    - Clean: card ids, 25800-25999, name parts, recipes, AI ids, shop decks, animations (cutin.tpc pages).
    - Badge: G Guardian -> 64 (engine takes 50-113), sheets match.
    - Buddyfight icons: his package has had them since 3.1, so make_tester_addon now skips nation_icons.
    - **FINAL RENUMBER (commander, replaces the 2000+ idea):** engine numbers +1000 (9NN -> 19NN, history 370 -> 1370), Buddyfight left out, Harmony kw 146 (his self test keeps 47 closed; g-engine-2 sets KW_OPEN).
    - ids-sprites runs one tool (backups + map json): specs, import_super, hand_encodings, vgsim. g-engine-2 applies it to the .c files.
    - Builders HOLD import_super / hand_encodings / engine.py / interp.py until done.
  - **bug-desk-3:**
    - Magus declare (one copy per name, fixed order): declare.c on bench_bugdesk, self test 0 failed (vt77 69a83360), vgsim mirrored.
      - Handed to g-engine-2 (OUR_FILES + md5 guard).
      - In-game proof needed: on the first Magus use after 1.8.28, check vgdd2_engine.log for "declare: ... deck hidden".
    - **BT11/102 FIXED:** the exe bsearches (h1, h2) pairs, so two files can share an h1.
      - lpkg.py / modtool.py in main (WARNING skip removed), test_two_files_one_h1.
      - addon_install pair_lookup_patch for his modtool.
      - B-2's G-BT11 rebuild gets 102's art.
    - Push split:
      - make_addon_engine via g-engine-2
      - vgsim HOLD until the renumber window ends, then Magus bench fights + suite by name
      - addon_install GO after a scratch dry install proves 102 + test -> then make_addon_exe
    - Dry install PASSED: 102 sits as a 2nd entry with h1 d98aa8e4 (pack 54), the stock pack-44 entry is unmoved, I: unchanged.
      - A stale hand-made heavy.lock (the 1.8.27-T install, 07:12:54, no pid) blocked lanes; the USER cleared it ~16:27.
      - addon_install push + install-addon.exe rebuild GO.
    - User (Tristen) picked "quick fix, then zone": notes/bugs/magus_declare_zone_research_20261127.md.
    - PR to the author (declare.c + pair lookup) only on the user's yes.
  - **g-engine-2 port on 13.0.5 (bench):**
    - Builds: tristen 4a2c1041 / tester fe4ee1b8. Self test 4 failed (945, 931-939, 961, kw 47); all go away with the renumber / Buddyfight drop / KW_OPEN.
    - PORT TRAPS fixed (our whole-file copies hid his changes):
      - exfmt.c ranked ban -> his + our Vintage Rules line
      - legion.c cut-in voice -> his
      - dzbt11_e4.c action 963 per_x call put back
    - New guard HIS_REVIEWED pins the sha1 of every his-file we replace.
    - gc1 cost hook chained behind his E5.
    - Consolidated GO resent.
    - **GO received; 19NN / 1370 / kw 146 SAFE in the exe** (actions int16, events low 16 bits, history uint16, header kw uint16). The map covers only actions / events / history (not dynamic numbers, filters or statuses; Super's own 950 key stays).
    - KW_OPEN = (50-99, 146-255) + self test. Harmony 47 marker -> 147 (commander YES).
    - Buddyfight row dispatch cut (no rows anywhere); the file stays compiled but unreachable.
    - "Numbers of E..." guard parses 119 blocks. The self-test guard runs after every compile (csleeve / egalt / pr04 / speed).
    - **Shop bug fixed:** our EB11 was ALSO tile 75 on 13.0.x -> ours start at 76, THEIR_LAST_SOLD = his DZ-BT13.
    - declare.c merged (HIS_REVIEWED pins his a02380d5). Badge: G Guardian 64 on our sheet; ids-sprites does the {i:63} -> {i:64} texts.
    - **Rebuild list:**
      - G-BT04 / 06 / 07 / 08 / 09 / 11, G-CB03 / 04, G-FC03, G-LD01 / 02, G-SD01, G-TCB02, MB, PR, VZ
      - heart 948: BT16 / 17, EB11 / 12, TD14 / 16 / 17, G-BT01 / 02 / 03, G-CB01 / 02, G-CMB01, G-EB01, G-TCB01
      - test builds with 968-970 (CHB02 / CB05)
  - **install-addon.exe rebuilt (bug-desk-3), sha1 a086351c (read back)**, 13.0.5 base, with the BT11/102 pair-lookup patch.
  - **adopt-13 RETARGETED to 13.0.5 (donor note section added):**
    - The 13.0.5 folder = 13.0.3 + the 13.0.4 / 13.0.5 updates. VERIFIED: 11755 files match its manifest, the update zip matches, install.exe is 13.0.5's.
    - **`_clean_base_DZ-BT13.0.5` VERIFIED:** 11755 / 0 bad vs his manifest, install.exe a3d181e2. The 13.0.3 base is in the Recycle Bin.
    - build_1_8_28.ps1 / cab_1_8_28.py / install_i_1_8_28_T_on_13_0_5.ps1 point at 13.0.5.
    - The pack build waits on ids-sprites + g-engine-2 + the user's ranked-ban answer.
    - Engine 10.6.221 -> 10.6.229: personatrace.c, fantcut.c, deckname.c, a markers.c hunk.
    - No new ids / numbers / badges / shop rows / recipes / name parts; ranked table unchanged; only his fan AI Lua changed; no hook clash. The map stands.
  - **Builder B-2:**
    - test_retail_dss09_002_still_fires added (both ways; 4 OK).
    - The 2 engine.py follow-ups (dead gated line, docstrings) HOLD until the renumber window ends.
    - vgsim Dominate gaps -> g-engine-2 queue: (1) dominated battle resolves before its 302 triggers (power boosts never count); (2) no battle record -> cond 140 false (U020).
    - B-2 idle until the rebuild list / G guardian package.
  - **Shop tiles:** ids-sprites said ours -> 78, adopt-13 corrected to 76 (+1). Being settled between them.
  - **USER ANSWER 2026-11-27 "do what auther has":** ranked-ban only our never-printed original / custom cards, in his g_rk_custom table. Real printed reproductions are not banned. adopt-13 lists them in the donor note + release notes.
    - **RESULT: our ranked-ban list is EMPTY.** All 2723 add-on cards are real printings, so his g_rk_custom is unchanged; release notes say "none".
  - **Code clash:** our promo DZ-BT13/088 Durable Pacifist (18701) = his DZ-BT13/088 (21288). Ours dropped from the add-on; ids-sprites converts 18701 -> 21288 in the save + user decks (backup first).
  - Rebuild split: adopt-13 = shipped sets (its 21 + check the heart-948 vintage / G sets); builders = test-only sets. Source of truth = the map tool's list.
  - (old) **QUESTION TO USER (adopt-13):** ranked ban list for our cards. His g_rk_custom bans only original designs (Blastina D-IB + D-PR/9002 / 9003), not his fan build of the real DZ-BT13. Recommendation: ban only our never-printed custom cards, not our real vintage / G reproductions.
  - **USER 2026-11-27: older-set fixed faces (`B:\Cardfight Vanguard\Cardfight Sets FIxed`, 1536 EN faces, 26 sets) = WAIT until after 1.8.28.** Then: `_en` only, backup first, rebuild the touched sets (builder A-2 suggested).
    - SLIP: the commander's "interrupted" message did reach builder A-2, which applied 1,248 `_en` faces to sets/ (no rebuilds).
      - **REVERTED + VERIFIED:** sha1 1,248 / 1,248 sets/ files = backup.
      - New faces kept in output/fixed_faces/applied_20261127/<set>/. Redo = copy back, or `output/fixed_faces/fixed_faces.py --apply`.
    - After-1.8.28 plan:
      - Rebuild only bt16 / bt17 / eb11 / eb12 (+ bt15 if it carries TD14).
      - The author already ships faces for BT10-15, EB06-10, FC02, MT01, TD08-13 -> those go as a possible PR (user's yes).
  - **RETARGET 2026-11-27 (user): the author shipped DZ-BT13.0.4 + DZ-BT13.0.5 -> 1.8.28 builds on 13.0.5.**
    - Full folder: `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.0.5`, plus 13.0.4 / 13.0.5 update-from-DZ-BT12.1.0 folders + zips.
    - 13.0.4 notes: Animus Activating Persona, AI improvements, Liael persona ride fix, Fantome cut-in on the cover card, Crimson Moon copy limit, Feline Whim / Vuja fix. No notes for 13.0.5.
    - adopt-13: new clean base + 13.0.3 -> 13.0.5 diff. ids-sprites: final clash check vs 13.0.5. g-engine-2: port onto 13.0.5's source.
  - adopt-13 couldn't see bug-desk's hand-over in local_9cb3100f (probably the MSIX AppData redirect); it used handoff-bug-desk-20261126.md + the build_1_8_27 scripts instead.

**2026-11-27: commander #3 = local_f3cccadf-a6e7-4476-acba-bf3de21d999c (c3-commander-3), handoff notes/handoffs/handoff-commander-c3-20261127.md; commander #2 went red.**
- **Commander #3 2026-11-27:** all four helpers told the new id. Reports forwarded from #2:
  - **Builder A C3 release (test_mods, gate OPEN; notes g_chb03_* / g_ld03_* / g_td14_* / g_cb05_* 20261127):** G-CHB03 0.1.4
    198 ok / 17 INEXACT, 4200 fights 0 crashes, 215/215, text gate 0, negatives 37 / 2 failed (006 #1 + S04 #1 = checker can't
    stage a call from drop, filter 908 -> labelled artifacts; force / scenario gap queued for bug-desk-2 after 1.8.27); G-LD03
    0.1.0 29 ok, 900 / 0, 29/29, negatives 8 / 0; G-TD14 0.1.1 25 ok / 1 INEXACT, 1350 / 0, 26/26, negatives 3 / 0; G-CB05 0.1.1
    176 ok / 37 INEXACT, 6000 / 0, 213/213, negatives 25 / 0, TEXT GATE 32 -> PARK with reason + piece (sent), keyword>34 29.
    name_parts skipped -> rerun for all four (sent). Builder A now on G-BT12 0.1.0 (Afterimage).
  - **g-engine piece 2 "units called by this effect" = NO ENGINE PART** (0x1F0000, 958-962 / 952, 918, target 0x87). 5 count
    rows: BT11/003 + S01 #1, FC04/004 #1 (builder B), CHB01/001 + SGR #1 (builder A); other 10 = delayed target 0x87, per row at
    import. OK'd: bench probe first, then template map "905 store + select" for REGULAR shapes only (odd stay flagged). Ranked
    list + "grade +N while paying Stride granted to every hand card" (CHB02/009, S06) after D. Piece A to state which per-count
    rows it covers (CHB03 013 / 017 / 023 / 031, CB05 001 / 003 / 004 / 005 / 008 / 015). BT06/100 was right (label only).
  - **bug-desk-2 CPU Stride fix:** Lua state is new per think -> "striding" mark moved into the ENGINE (Fan memory per fight + AI
    player; other FightLuaUpdate_* hooks clear it) = ADD-ON ENGINE CHANGE: vt76 / vt77 3.4 (283a071f / ac859c13) must be rebuilt
    + self-tested + new sha1 before packing. vgsim models it; test_stride_cost_stop old FAIL / new PASS, test_stride_cost_flag
    4/4, Stride / Legion 19 OK. Kaisergrader pr04 3800 fights 0 crashes (scenario covers MB/005). In bench_bugdesk, NOT pushed;
    CPU regression (844 x Tristen 6297 + Leon 722) running; push after regression + suite, report numbers first.
  - **g-engine piece A data step (905 on 0x470002 = count of face-up G zone):** template import_super.map_905_gzone -> gc1.c
    number 954 (already hand-proven) in the select's count word; byte-identical on G-BT08/004, 008, G-CB03/001, G-CHB02/008. C3: 14
    of 32 uses map (12 of 30 rows). Flagged: 9 "two for each", 2 "+1", 7 with a filter. Test GZoneCount905 (2) pushed with the
    template (suite count asked). OK'd: (a) filtered uses = data (958+step, always-true step-0 kind 7 cond) only where the step has
    no condition; (b) bench engine part 963 = 2 x face-up G, 964 = face-up + 1 (+ vgsim dyn_count, self tests), push on OK. Order:
    called probe + map -> (a) -> (b) -> C -> D -> grade +N every hand card -> rest.
  - **Builder B chooser-256 round DONE (test_mods, note notes/sets/c3_chooser_round_20261126.md):** G-BT03 0.1.6 (002 #1) 191/191,
    4800 fights 0 crashes, negatives 36 / 0 -> bug-desk-2 for 1.8.27 (build only); G-BT08 0.1.22 (030 #2 whole-soul dump, 006
    hidden #2 + S04 #2) 331/331, 6300 / 0, negatives 40 / 0; G-BT05 0.1.13 (001 #1) 218/218, 7200 / 0, negatives 28 / 0; G-BT07
    0.1.12 (009 #1 + S07, 020 #1 + S30, 042 #1) 300/300, 6000 / 0, negatives 33 / 0. Text gate passes, SP copies carry the
    chooser. Probe before -> after: 030 #2 5/5 soul dropped -> 2 chosen; BT07/009 3/3 bound -> 1; BT03/002 unlocks 1 of 3 with stop.
    name_parts skipped -> rerun asked (506 Chouchou is cleared in pr04 0.1.4). vgsim interp.py: action 247 stored Unlock twice
    (per_x 249 / cond 1085 doubled; vgsim only) -> main suite count asked. CC correction: NO Super-shape CC left in BT07 / BT08 /
    CB03 (stale hand entries); only G-CHB03's 4 (builder A). BT08/080 #1 802 = unread slot, no change. BT03/05/07/08 freed for
    g-engine. **BT03 regression (cards untouched):** 015 #4 / S10 #4, 040 #3 newly "condition false", 016 #1 scenario -> g-engine
    finds the vgsim change, before (b). Next builder B: BT10 0.1.10 (template re-import, 802 rows 032 / 074 / 011 / 064, 043 #0
    INEXACT, 14 rows parked in g_parked_abilities.json) -> G-FC04.
  - **g-engine counts round:** called-count probe 12/12 (bench_genginee/probes/probe_called_counts_20261126.py: BT11/003,
    CHB01/001, FC04/004). Template maps built in main: map_905_results (958+step on 0x1F0000 / 952 / 955; 4 mapped, 1 flagged),
    map_912_called (918 on 0x1F0000), map_905_gzone filtered (G-zone uses 21 of 32). Tests (23 in bench) PUSH OK'd. Main suite 936,
    7 failures, 0 errors: 7th = test_gfix_round2 test_unlock_writes_1e (source-text test broken by builder B's correct 247 fix ->
    builder B updates it). (b) 963 = 2 x face-up G / 964 = face-up + 1, flag GC1_GZ_COUNTS, built in bench, push after CB05 fights
    + CB05/005 probe + self test + sha1 + suite. Data extensions OK'd: CB05/003, 008, 015, CHB03/017. Not covered: CHB03/013 hollowed
    (reuse standard), 023, 031 + CB05/001 (soul / returned-to-hand result counts, small engine piece after grade +N every hand
    card). CHB01/006 never picked by a brave search in vgsim -> builder A.
  - **Template count tests PUSHED:** main suite 945, 7 failures (6 standing + builder B's test_unlock_writes_1e), 0 errors.
    **BT03 regression = right for the game, no fix:** 015 #4 / S10 #4 / 040 #3 = hidden Legion heart row (g_grants
    LEGION_HEART_ROW) dead by design under the 11-22 heart-AUTO stopgap (vgsim LEGION_HEART_AUTO_OFF = gunits.c gu_heart_row_off,
    in engine_g_test + -T vt77); BT03's old hunt was 11-21. 016 #1 = builder B's chooser 256 (player picks 0-2). Harness items ->
    bug-desk-2 after 1.8.27 + Magus: vgsim default picker takes only ONE on chooser-256 "up to N" (under-tests), force can't stage
    a call from drop. Stale scenario.json line G-BT03/016 old id 20546 -> builder B.
  - **G-BT10 0.1.10 = TEST BUILD DONE (builder B, test_mods; note g_bt10_raging_clash_of_the_blade_fangs_20261126.md):** 284/284,
    5100 fights 0 crashes, negatives 25 / 0, never completed 14 (explained), TEXT GATE PASSES, 250 ok / 25 INEXACT, probe 35 / 0.
    Template pulled + re-imported (Engorge choosers from importer; 101 #1 via filter 913 NOT step 0 = exact, un-parked -> BT10
    USES 913 IS = pack guard applies); 802: 032 #0 + 011 #1 cond 125 exact, 074 #0 125 + 1026 / filter 8 = 62 INEXACT (vanguard
    Engorge only), 064 #1 no conditions (event 144). 043 #0 INEXACT (GC from hand only, self-guard triggers). 14 rows parked in
    g_parked_abilities.json with pieces. name_parts NOT run yet (builder B saw the old 506 conflict; asked to run + send lines).
    vgsim note -> g-engine (low): Dynast #2 calls from hand if the card left the drop first. Next builder B: G-FC04.
  - **Builder A G-BT12 0.1.2 (test_mods; note g_bt12_dragon_kings_awakening_20261127.md):** 208 ok / 37 INEXACT, 22 decks 6600
    fights 0 crashes, 245/245, negatives 23 / 0, name_parts 0, never completed 11; TEXT GATE 26 unparked -> PARK (sent). 051 #1
    ride as STAND (retail 132), 050 #0 Tsukuyomi heart (0x20001 -> 0x360006, probe). **AFTERIMAGE PROVEN in vgsim** (037 / 070 /
    072 / 073 / 075 fire; test-only event 914 + kw 65 gate). kw>34 17. Finals: CHB03 0.1.5 197 ok / 18 INEXACT, 4200 / 0, 215/215
    (020 #0 Workeroid was mis-mapped 1074); LD03 0.1.0; TD14 0.1.1; CB05 0.1.1. name_parts 0 for all (BT12/098 not-list line).
    **HEART BUG 0x20001 ("on your VC") misses a heart under a G unit:** CB05/016, CHB01/015 #1 + 016 #0 -> CB05 0.1.2 (waits on
    g-engine's CB05 lock; + vintage_g_cb03 in its overlay, Harmony recheck) + CHB01 0.1.4. Scans asked: g-engine (template +
    its sets), builder B (its sets). New g-engine rows: retired by your card's effect or cost (065 / 067), Bloom from GC (095 /
    099 / 103), cannot call G guardians (004 #2). No Super-id leaks in builder A's 5 sets.
  - **963 / 964 PUSH OK'd (g-engine):** bench self test 0 failed, bench sha1 a7d318d3...; gzcounts.patch (gc1.c + vgdd2_engine.c,
    16 lines, flag GC1_GZ_COUNTS); probe CB05/005 real row 1 G -> 2 to deck, 2 -> 4 (its 2nd "any order" select stays flagged;
    vgsim mode 5 on 0x1B picks nothing = check vs exe later); CB05 bench 6000 fights 0 crashes, 213/213, never completed 29 = main.
    With it: template x2 -> 963 / +1 -> 964 (11 uses) + make_tester_addon port-trap guard ("963:" self test). Data extensions PUSH
    OK'd: zone counts any zone (41 C3 uses, was 21; CB05/008 maps, CB05/003 flagged = heart cond in step), map_938_count (4 mapped,
    18 flagged; Super 938 never passes = our Buddyfight damage cut, no built G set has 938), 912 -> 918 on 956 (5 mapped, 6 flagged;
    CHB03/017 maps). CHB03/023 = small engine piece (filtered result count, with soul / returned-to-hand). CHB03/013 hollowed ->
    standard DZ-SS03 cond 321 / action 379 first. Waiting: engine_g_test sha1 + suite after push.
  - **Builder A heart rebuilds (test_mods):** G-CB05 0.1.2 (016 #0 / S36 0x360006) 5700 fights 0 crashes, 213/213, negatives 25 / 0,
    176 ok / 37 INEXACT; G-CHB01 0.1.4 (015 #1 / 016 #0, fire 18 / 106) 3900 / 0, 195/195, negatives 19 / 0, text gate 0; G-CHB03
    0.1.5 (020 #0 INEXACT) 4200 / 0, 215/215 (006 / S04 negatives = checker gap). Builder A's C3 list DONE (RC01, CHB01-03, LD03,
    TD14, CB05, BT12) pending close-out: BT12 26 / CB05 32 / CHB02 4 parked?, CB05 overlay + Harmony recheck, heart scan.
    **REBALANCE:** G-CB06 + G-TD15 -> builder A (24000 block). Builder B: FC04 -> BT11 + TD13 -> BT13.
  - **MAIN SUITE BASELINE (2026-11-27, 945 tests, 0 errors) = 7 standing failures BY NAME:** engine_parity x4
    (built_addon_dlls_self_test, every_build_has_every_piece, marker_check_bites, tristen_pieces), fc02 Ciao
    returned_by_a_rear_guard_effect, 946_off_without_test_engine (failing since 11-26, see g_td12 note), interp Coverage
    every_implemented_code_has_a_test (cond 1093). Compare reports by name. Builder B's test_unlock_writes_1e rewritten as a
    behaviour test (passes). name_parts 0 over all test_mods (BT03 0.1.6 / BT05 0.1.13 / BT07 0.1.12 / BT08 0.1.22 / BT10 0.1.10).
    BT03 scenario.json: 147 stale pre-move keys removed. BT10 0.1.11 building: current template re-import changed only 049 #0 ->
    **template bug: map_905_results drops "lowest grade" (amount2 -9), 959 takes every revealed card** -> builder B pinned one card
    INEXACT; g-engine fixes the map. BT10 013 #2 + S09 #2 relabelled (no history 50 on a guard).
  - **963 / 964 + DATA EXTENSIONS PUSHED (g-engine):** engine_g_test dinput8 sha1 **29d26084740338f2eca32dd155dacd7d1c3b2bed**
    (/DGC1_GZ_COUNTS, self test 0 failed); vgsim dyn_count + tests; template 25 tests; add-on gate_gz_counts (+3 tests). Main suite
    954, 6 failures, 0 errors (names asked vs builder B's 7). C3 Super uses mapped: earlier-step 39/66, 905 zone counts 50/80, 905
    results 4/5, 938 4/22, 912 5/11, 833 29/33, VC-or-soul 5/5. **HEART BUG = importer:** template vc_or_soul_zones -> 0x360006
    (test VcOrSoul 2); C3 = 5 rows (builder A's, all fixed); g-engine's sets 0. No-soul "on your VC" left as is: BT12/051 = builder
    A's call; BT08/031 + TCB02/054 correctly 0x20001. Next g-engine: BT10/049 map fix -> C Stride by an effect.
  - **Suite baseline corrected:** 6 standing (engine_parity x4, fc02 Ciao, Coverage cond 1093). 946_off_without_test_engine is an
    ENV bug (fails when VGSIM_G_TEST=1 is set: interp.g_test() falls back to the env var after the mock stops) -> builder B patches
    the test. **map_905_gzone FIXED (test NotACount905, 26 template tests):** non-plain amount2 = select mode ("lowest grade"),
    now flagged. 10 C3 uses had been wrongly mapped: BT10/103, 049, FC04/010, 021, BT13/028 (builder B); BT12/011, 023, S09,
    CB05/031, 040 (builder A) -> owners re-import / check. 905 zone counts 40/80. CHB01/055 #0 Nagish rear-guard difference = data
    (5 steps kind 43) -> builder A.
  - **G-BT10 0.1.11 = TEST BUILD DONE (builder B, current template, test_mods):** name_parts 0, 284/284, negatives 26 / 0, 5100
    fights 0 crashes, never completed 14, TEXT GATE PASSES (12 parked: 002 #1, 004 #1, 010 #1, 022, 038, 069 #1, 077 #1, 092, 096
    #1, 103, S02 #1, S08 #1), 250 ok / 25 INEXACT, probe 36 / 0. 049 #0 = exactly one revealed card, INEXACT (lowest grade). Uses
    913 IS (pack guard). Builder B now on G-FC04.
  - **1.8.27-T + 1.8.27 BUILT on DZ-BT12.3.4, NOT installed (bug-desk-2; handoff-bug-desk-20261126.md "State ~23:15"):**
    CORRECTION: CPU Stride fix is LUA ONLY (ai_patches/stride.lua in AIs 6297 / 6722, author's aibridge.c Fan.Get/Set per AI side;
    no dll rebuild): dlls vt76 283a071f / vt77 ac859c13, self test 0 failed. test_stride_cost_stop old FAIL / new PASS,
    test_stride_cost_flag 4/4, Stride/Legion 19 OK; regression 852 fights paired: Tristen 60 % -> 75 %, Leon G 50 % -> 75 %, 0
    errors; pushed to main. check_addon_build: -T 6396 cards / 11471 rows, testers 5150 / 8779, GC1_913_IS guard passed. Contents:
    G-BT03 0.1.6, Kaisergrader MB/005, PR06 0.1.5, vintage_pr 0.1.4. Zips 6. CORRECTION 2: filter 917 is in BOTH engines (self test
    "gfix filters 916 / 917"), so G-BT02 0.1.5 is in BOTH packs -> asked the USER whether testers keep it (their earlier yes was
    -T only). Install target (I: only / I: + H:; H: has no current script, real save) asked by bug-desk-2 in its chat. PR/0448
    fixed -> pr06 0.1.6 test_mods only. Queued after install: Magus declare, 2 vgsim harness items.
  - **SUITE BASELINE CONFIRMED: 955 tests, 6 named standing failures, 0 errors** (builder B fixed 946_off: g_test patched False in
    the test, passes with and without VGSIM_G_TEST=1). Builder B heart scan: BT07/047 #0 + 050 #0 selects -> 0x360006 (next BT07
    rebuild); BT08/031 #1 stays 0x20001 (G unit name = vanguard only, g-engine ruling); TD11 / TD12 / BT10 / BT03 / BT05 none.
    "Vanguard with X" rows (TD11/006 #0, BT07/047 + 050 cond 0, BT08/044 #1) -> g-engine rules on heart-name vs exe.
  - **PR/0448 FIXED (bug-desk-2):** vintage_pr06 0.1.6 test_mods only, row 27393 #0 = hand CONT, kw 15 (GB1), action 206 amount 2
    (was amount 3, no GB). Run results asked; rides the next pack after 1.8.27.
  - **RULING "vanguard with X" on 0x20001 = RIGHT, no change (g-engine):** CR 4.45 6.5 (G unit takes ONE non-G heart's name +
    power); exe FightActStride heart pointer card +0xE4 read by power 0x1401163a0 + names card_extra_names 0x1403128b0; vgsim
    engine.names() adds the heart's names. TD11/006 #0, BT07/047 + 050 cond 0, BT08/044 #1 stay. Legion pair: only the chosen heart
    lends its name (exe, vgsim, rules agree). "A CARD on your VC" = 0x360006 (heart itself is no vanguard). g-engine now on C.
  - **vintage_pr06 0.1.6 READY for the pack after 1.8.27 (bug-desk-2):** name_parts 0, 234/236, negatives 38 / 0, 6200 fights 0
    crashes; PR/0578 #1 "nothing" in scenario = marker fix (only Engorge grants it; fights 949 applied when engorged). PR/0448
    27393 #0 Gororo grade 0 at GB0 / 2 at GB1. **vgsim fix:** interp.stride_grade now honours the header-keyword gate
    (g._gates_ok; exe gate 0x140319200 for a hand CONT INFERRED -> in-game test sheet); test_gororo_stride_grade_20261127.py. Suite
    by name + list of sets with gated Stride-grade CONT rows asked.
  - **BUILDER A C3 CLOSE-OUT (test_mods, name_parts 0 everywhere):** text gates PASS with parks in g_parked_abilities.json: BT12 26,
    CB05 29 (018 #1, 026 #0, S15 #1 live again: CB05's block had overwritten the Chouchou alias rows), CHB02 4 -> **CHB02 0.1.5
    DONE** (4200 fights 0 crashes, 281/281, 263 ok / 18 INEXACT; 040 #1 keeps 1074, 070 #0 cond cleared, INEXACT). **CB05 0.1.3**
    (overlay + vintage_g_cb03): 5700 / 0, 213/213, negatives 25 / 0, 179 ok / 34 INEXACT. **HARMONY PROVEN:** 14 kw46 rows fired
    2308 all completed, consumers 009 #1 69 / 024 #1 14 / 042 #1 3840; OPEN 046 #1 Subaru select (filter 8 = 47 AND 8 = 16) finds
    nothing 494/494 -> g-engine. **CHB03 0.1.6:** retail-shape CC (013 #1, 020 hidden, 039 #1 select 0x70003 + action 6; 025
    hidden own step), cc_probe2 flips; 029 #1 / 060 #2 event 412 INEXACT; 4200 / 0, 215/215, 195 ok / 20 INEXACT. **CHB01 0.1.5:**
    027 #0 map_833 206 abs grade 2 + Alfred cond; 3600 / 0, 195/195, negatives 19 / 0; 006 has no Brave (correct). Heart scan
    done: BT12/051 + 096 correct as is. Next rebuilds: 913 IS for CB05 049 / 050 / S37 + BT12 014 / S10; Nagish CHB01/055 (data,
    kind 43). Builder A now on G-CB06 + G-TD15.
  - **G-FC04 started (builder B):** sets/g_fc04_g_fighters_collection_2017, mod vintage_g_fc04, ids 25301-25375, 75 cards (51 G
    units + 24 units), no SP / errata, no clash. Import: 45 imported, 57 flagged, 14 + 6 hidden; 004 #1 = 952 then 960. **NEW
    PIECE (g-engine, after C, before D): 049-072 #1 (24 rows) "discarded from hand for the cost of calling <named G guardian>"**:
    Super event 499 + filter 9 0x780002d4; we have 187 (Stride cost) only. Builder B parks the 24, builds 0.1.0 for bench fights.
  - **stride_grade gate fix CLEAN (bug-desk-2):** main suite 956 (+ test_gororo, skips without the pr06 overlay), the 6 baseline
    names, 0 errors, 20 skipped. Scan: 56 Stride-grade 206 rows in test_mods + 9 in mods/, only PR/0448 27393 #0 has a header
    keyword -> no other re-runs. In-game check (INFERRED gate) in notes/bugs/pr0448_gororo_stride_grade_20261127.md: at GB0 Gororo
    must NOT count as grade 2 for a Stride cost, at GB1 it does; goes with the pack after 1.8.27.
  - **PIECE C STRIDE BY AN EFFECT, PUSH OK'd (g-engine):** gunits.c action 968 (flag GU_STRIDE_EFFECT + DD2_G_TEST) builds
    fight::FightActStride for select 0's card exactly like the Stride step (FightStrideStep vf38 0x1400de080; vtable 0x1406fd9e8);
    the act does G zone -> VC, heart, history 69, events 1 / 119 / 230 / 186 / 300, end-of-turn Unstride natively; construction
    sites byte-checked (off + logged on mismatch). Bench self test 0 failed (4 new), bench sha1 214338e6...; vgsim action 968 =
    g.stride + test; probe CHB02/019 real row 3/3; template 950 -> 968 (5 C3 rows: CHB02/019, S11, 061, CB05/007, S07). Push adds a
    968 add-on port-trap guard + action-space clash check. In-game proof only: sheet T5 (Tristen first). Real run = builder A's
    CHB02 + CB05 re-import. Next g-engine: G guardian cost discard event (FC04) -> D.
  - **FC04 G GUARDIAN PACKAGE (g-engine, after C, before D; 49 of 75 FC04 rows):** (1) 049-072 #1 cost-discard event (24); (2)
    025-048 #1 G guardian AUTO cost "turn a face-down G GUARDIAN face up" (25): Super filter 9 0x1e000002, ours 0x1001c on 0x470003
    lacks the G-guardian test -> reuse the exe G guard step's test as a filter (or a small new one) + template map + vgsim. OPTION A
    (exact) chosen. Builder B parks both, hand-fixes their other flags now; FC04 0.1.1 builds clean (021 scheduled row #3 INEXACT,
    006 / 013 / 037 text fixes); GB8 rows next. Note g_fc04_g_fighters_collection_2017_20261127.md.
  - **CB05/046 #1 Subaru = NOT a bug (g-engine probe):** marker lands before event 159 resolves, ANDed select filters are right;
    0/494 because only 6 CB05 cards have GB2. Builder A adds a probe board in the CB05 re-import and labels it exact.
  - **name_parts RED for every set (builder A found):** G-FC04/042 Uluru lacks メイデン for "Maiden of" (English-only match) ->
    builder B adds the not-list line, confirms 0. RULE: a new set's build runs name_parts before it lands in test_mods.
    **CLEARED:** check_name_parts over all test_mods = 0 findings (builder B, builder A told).
  - **PIECE C PUSHED:** engine_g_test dinput8 sha1 **96898855c32c5e44e460bc227a5304f869178173** (/DGU_STRIDE_EFFECT, self test 0
    failed); vgsim action 968 + test; template StrideByEffect950; add-on gate_stride_effect (+2 tests). Main suite 962, baseline 6,
    0 errors. 968 free in ours + author's 3.4. Builder A re-imports CHB02 + CB05. **CLASH ours vs ours: action 966** = add-on
    pr04.c (vt77, PR04 VZ/001, installed) AND g-engine's P3 (966 / 967, engine_g_test only) -> P3 MOVES to 969 / 970 (gc1.c, status
    map, vgsim, TCB02 006 / 035 / 009 + rebuild, sheet T2) + a new test that fails on any duplicate action / status number. G
    guardian package plan OK'd (discard_hook -> new event per hand card, source = G guardian; + 0x1e000002 G-guardian filter).
  - **G-FC04 0.1.2 (builder B, test_mods):** name_parts 0 (not-line Uluru 042 added), 199/199, 7500 fights 0 crashes, never
    completed 7 (GB8 gate), TEXT GATE PASSES with 56 parked: 025-048 #1 + 049-072 #1 (48) on the G guardian package; 003 / 006 /
    008 / 010 / 014 / 017 / 018 / 024 #1 on own pieces (938 heal count, SB any-number per-result power, EV499 sub 24 opponent
    guard from hand, 905 select modes, actions 911 / 985 / 688) -> g-engine ranks. 007 #1 exact (cond 1082 count 3); 021 #3, 012,
    013 INEXACT (012 "when this unit rests": 346 doesn't fire on the attack rest). Release report still to come (audit, kw>34,
    probes). g-engine bench-fights it for the package. Builder B then: G-BT11 + G-TD13.
    **Release report:** gate OPEN 46-99 / 200-255; audit 141 ok / 58 INEXACT (56 parked + 021 #3, 012, 013); kw>34 3 rows (50 /
    61 / 62) + 1 marker; probes 12 / 0 (007, 019, 005, GB8 rows resolve on forced boards). **Negatives 0 checks -> builder B adds
    them before FC04 counts as done.** Empty kind-0 condition on 16 GB8 rows (template GB8 header map) -> g-engine.
  - **P3 MOVED 966 / 967 -> 969 / 970, PUSHED:** engine_g_test dinput8 sha1 **4f5cc80c31f456aa66f21cb8ea7e0f9e0ecf4021** (status map
    969 -> 620, 970 -> 621; self test 0 failed); vgsim CONT flags 969 / 970, interp 966 = pr04.c again (P3 had overwritten its
    description); G-TCB02 0.1.17 3300 fights 0 crashes, 227/227, P3 rows complete (006 #1 1053, 035 #1 1039, 009 #2 124); sheet T2
    noted. NEW tests/test_number_clash_20261127.py (action numbers, own detector check) -> to be extended to filter / event /
    condition / status + the author's 3.4 source. Suite 964, baseline 6, 0 errors. Next: G guardian package (discard event via
    fire_event_src, filter 919 "is a G guardian" = gunits.c gb_available test).
  - **g-engine WENT RED 2026-11-27 ~02:00:** nothing half-done (all pushed up to the P3 move, bench = main). Hand-over in the
    shared notes g-engine_20261125.md "HAND-OVER 2026-11-27 ~02:00"; replacement reports as g-engine (new id to come).
  - **G-FC04 0.1.2 = TEST BUILD DONE (pending G guardian package re-import):** c3b_fc04_probe.py 29 checks / 0 failed, 20
    negatives (16 GB8 rows gate shut at GB7 / open at GB8; 007 2 retired -> nothing; 005 Unite 0 calls -> no rows; 019 GB7 calls
    nothing; 021 Wave 1st attack -> no +5000). Builder B now on G-BT11 + G-TD13.
  - **G-TD15 0.1.1 + G-CB06 0.1.2 = TEST BUILDS DONE (builder A, current template):** TD15 (24727-24744) 25 ok / 3 INEXACT, 1350
    fights 0 crashes, 28/28, negatives 3 / 0, name_parts 0, text gate 2 parked; CB06 (24893-24937, S 24941-24948, Re: 24961-24964)
    79 ok / 25 INEXACT, 2400 / 0, 104/104, negatives 5 / 0, text gate 19 parked; kw>34 0 both. CB06 = Link Joker, NOT Harmony.
    Pieces: **Delete keyword (CB06-D: 008 / 016 / 019 / 020 / 038 / 045 + hidden 025; their 717 / 1307 / 1316-1323 / 1332), SHARED
    with BT11 / TD13 -> top of g-engine's list after the G guardian package (check standard / author encoding first)**; locks L1-L5,
    not-clan filter, TD15 "cannot be locked" / "unlocked this turn by your card". Engine question: vgsim end-phase unlock fires
    only 242, not 233 / 231 (CB06/012 #0 unproven) -> g-engine. Decision: re-encode CB05 049 / 050 / S37 + BT12 014 / S10 with
    913 IS now; builder A order CHB02 0.1.6 -> CB05 0.1.4 (with piece C 968) -> BT12 0.1.3.
  - **G-CHB02 0.1.7 = TEST BUILD DONE (builder A):** 264 ok / 17 INEXACT, 4200 fights 0 crashes, 281/281, negatives 8 / 0, name_parts
    0, text gate 1 parked (037, piece 4). **PIECE C PROVEN in vgsim:** 019 #0 / S11 / 061 #1 = action 968, probe: 061 strides Final
    Daimax over Great Daiyusha, 019 Brahmananda over Chatsauvage (019 INEXACT: "cannot Stride" also when nothing chosen; neither
    fires in fights, probes stand in). **Template bug -> g-engine-2:** AUTO_KNOWN lacks ("action", 950), so 950 rows still flag
    (CHB02 hand-encoded, CB05/007 same). BT12/051 stays 0x20001. CB05 0.1.4 building (007 = 968; 049 / 050 WITHOUT 913 IS:
    list 0 purged / overwritten, INEXACT with reasons), then BT12 0.1.3, then Nagish.
  - **G-CB05 0.1.4 = TEST BUILD DONE (builder A):** 183 ok / 30 INEXACT, 5700 fights 0 crashes, 213/213, negatives 26 / 0, name_parts
    0, text gate 20 parked, kw>34 29 (Harmony). Template: 004 #1 = 963, 008 #1 = 959, Chouchou rows native. 007 #1 = piece C 968
    (probe: face-down Reit strides as STAND; INEXACT "loses all AUTO" their 921 no piece). 049 / S37 / 050: 913 IS not provable
    (chosen_step_filter refuses: list 0 purged / overwritten) -> INEXACT re-encodes (049 = ride from hand 132; 050 15 completed).
    046 #1 Subaru EXACT (probe). Parks removed: CB05 004 / S04 / 007 / S07 / 008 / S08 / 049 / S37 / 050, BT12 017 / 080. BT12 014 /
    S10 stay parked (step-3 select uses "not chosen in step 2"). BT12 0.1.3 + CHB01 0.1.6 (Nagish) building.
  - **G-BT12 0.1.3 + G-CHB01 0.1.6 = TEST BUILDS DONE (builder A):** BT12 210 ok / 35 INEXACT, 6600 fights 0 crashes, 245/245,
    negatives 23 / 0, text gate 24 parked, 017 #1 = 963 / 080 #0 = 959 (435 / 183 completed); CHB01 189 ok / 6 INEXACT, 3600 / 0,
    195/195, negatives 19 / 0, text gate 0, 055 Nagish EXACT (367 / 531). **REBALANCE: G-BT13 -> builder A** (24000 block, Ultimate
    Stride recipe sent). Builder B: BT11 + TD13 -> FC04 re-import -> BT07 heart rebuild.
  - **vgsim END-PHASE UNLOCK FIXED (builder A, on g-engine's RE):** engine._phase_end calls engine.unlock() -> fires 242 + 233 +
    231 like the exe's end_phase_unlock FightActUnlock; test_endphase_unlock_20261127.py; FULL main suite 965 tests (VGSIM_G_TEST=1),
    baseline 6 by name, 0 errors. Open: does the end-phase path skip state 5 (231)? -> g-engine-2. Rechecks: CB06
    0.1.2 2400 fights 0 crashes, 012 #0 fires 36/36 (was never), 009 #0 104; TD15 0.1.1 1350 / 0, 008 #1 EXACT (26 ok / 2 INEXACT).
    **Builder A at RED** -> replacement builder takes G-BT13 (hand-over: shared notes c3-builder-a_handover_20261127.md); NOT
    started yet (app refused the start). **G-BT13 ids = 25800-25999** (builder B confirming free; BT11 + TD13 in 25500-25799).
  - **G-BT11 + G-TD13 started (builder B):** BT11 25501-25604, SP 25621-25656, Re: 25661-25663; TD13 25701-25718; faces done
    (286 + 36); import BT11 132 / 37 flagged, TD13 12 / 5. **vgsim EVENT 302 BUG:** fires on every normal attack, never on a
    dominated one; exe gate needs the dominated bit (card +0x320 bit 12, dominate_act_update; retail D-SS09/002). Builder B fixes
    engine.py now (+ test + full suite). **G-BT12/016, 035, 036 (302 = dominated unit attacks) need a rerun after it** -> builder
    A's replacement.
  - **Commander #3 at RED too (35 exchanges):** hand-over notes/handoffs/handoff-commander-c3-20261127b.md.
  - **USER PICK 2026-11-27 Magus declare list = ONE COPY PER NAME, fixed order** (hides top card + counts; notes/bugs/
    magus_declare_order_20261126.md). bug-desk-2 builds declare.c after the 1.8.27 packs (decl_restore puts counts back, hide /
    restore elog lines, self test), both packs, install on the user's yes. Penta Magus PR/0080EN: in the author's 3.3+ (ours
    dropped).
  - **G-BT11 0.1.1 + G-TD13 0.1.0 BUILT (builder B)**, parts pre-check 0 both; TD13/002 Hermit not-line (JP 密言忍仙, as FC03/032).
    Audit / probes / fights next. **302 FIXED in vgsim** (engine.py _attack_events: dominated attacker only; dominated_attack
    fires 302(player=by)); test_dominated_302_20261127.py 2 OK; full suite BY NAME pending. **INSTALL BLOCKER (shared tool):**
    G-BT11/102 ILLUST path h1 0xD98AA8E4 = stock pack-44 file (other h2); modtool.py entry_for now SKIPS an ILLUST collision
    with a WARNING (other collisions still raise) -> 102 builds with no oval art. Before any BT11 install: archive writer must
    hold two entries per h1 or the game's lookup be checked (owner: g-engine-2 / bug-desk-2 later). Every build report must
    list its collision WARNING lines.
  - **name_parts RED for ALL sets ~05:15-06:05, FIXED (global 0):** G-BT11/012 + S13 Lien (JP 聖泉の巫女, no メイデン) -> not-line in
    output/test_mods/_test_name_part_not.h. Builder B's c3b_parts_precheck.py read only the main header; now main + TEST
    headers. Any run that failed name_parts in that window: just rerun. BT11 now 0.1.4, TD13 0.1.0; fights running.
  - **USER 2026-11-27: "keep 0.1.5 install on i only"** -> G-BT02 0.1.5 stays in both 1.8.27 packs; bug-desk-2 installs
    1.8.27-T on I: ONLY (H: not installed). Relayed. User starting commander #4 / g-engine-2 / c3-builder-a-2 by hand (app
    refused starts over Remote Control).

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
  STILL OPEN: the sets/g_bt01 template STATE_ROWS (every new C3 set copies it) -> c2-checker (SENT); vintage_pr's
  marker rows -> bug-desk (SENT; installed-side, so rebuild only, install needs the user's yes).
- **Part block CLEAR 2026-11-26:** G-BT10 0.1.6 has nothing in 488-501 (Garmore 502, builder A's Swordsman of Light 503 /
  Wakahirume 504); builder A confirms no test mod of theirs uses 488-501.
- **NEW BLOCKER: name_parts red for EVERY set** (48 findings, all retail / author cards: D-TB06 15, D-TB02 12, DZ-BT09 6). Cause
  (builder A): `output/test_mods/author_3_4_alone` (bug-desk's 3.4 test) sits in test_mods, so check_name_parts reads it.
  c2-checker also saw uncommitted edits to tools/vgsim/carddb.py + tools/mod_pipeline/check_name_parts.py. Fix (SENT 2026-11-26):
  bug-desk moves author_3_4_alone out of output/test_mods and confirms name_parts = 0 findings with no set.
- **g-engine later 2026-11-26:** TEMPLATE FIXED: sets/g_bt01/_data/import_super.py STATE_ROWS 1 / 3 = kind 0 (test
  tools/vgsim/tests/test_import_template_20261126.py, 2 OK); builders pull into their copies. DOMINATE needs NO importer map:
  the Super rows already use kw 21 + 290 / 291 (their 921 is unrelated; catalogue corrected); only G-BT11/008 + S06 stay
  flagged. **NEW C3 GAP: 49 rows use the Super's earlier-step refs (filter 9 0x29xxxxxx: 0x29000000 = card this ability bound /
  moved 22, 0x29000001 = chosen in step 1 18, 0x298000NN = not chosen = our 913, 6).** Commander call SENT: this piece FIRST
  (913 + "IS chosen" bit, gc1.c DD2_G_TEST + vgsim, importer maps 0x29000001 / 02, 0x29000000 only where a shape check
  proves it), then Harmony -> Afterimage -> Ultimate Stride -> P6 -> Rapt / Thuria -> Honoly. Builders leave 0x29 rows flagged.
  **Harmony + Afterimage READY, nothing to build** (g-engine): Harmony kw 46, in-harmony kw 47, sub-event 11 / EV499 0x319 ->
  event 159 (same shapes as CB01 / CB03; proof = builder A's CB05 / CB06 import + fights); Afterimage kw 65, sub-event 20 ->
  event 914 (G test engine), cond hand <= 6, return to hand 28 (proof = BT12 import). Ultimate Stride reading started in the
  bench, then PARKED on the commander's call: the earlier-step piece first.
  (Correction: g-engine hadn't read the park call yet.) **ULTIMATE STRIDE BUILT in the bench + PUSH OK'd 2026-11-26:** gunits.c
  flag GU_ULTIMATE, no new number, rides E22's hook 0x140115710; a Stride row whose step-0 condition is kind 7 on 0x470002 >= N
  is withheld (can-Stride loop, Stride step state 4, CPU list, human list) while face-up G zone < N. Bench self test 0 failed (5
  new checks), sha1 6e175a6b...; vgsim _stride_moves mirror + tests/test_genginee_ultimate_20261126.py; bench suite 910 = same
  6 + 2 bench-path errors; regression G-FC03 7500 fights 0 crashes 154/154. Push conditions: new sha1, self test 0 failed, main
  suite same 6 + 0 errors. engine_g_test only; add-on (Tristen first) after the user's in-game test. Data recipe for G-BT13/001 /
  002 + SP (builder B): kind-8 row, cost discard 1 zone 0x4002E + step-0 cond kind 7 / 0x470002 / 3 / cmp 1; hidden AUTO on
  event 955: select all G zone (number mode 5) + retail action 164 (remove). Next: the earlier-step piece, then P6.
- **Builder B 2026-11-26 (marker scan):** template g_bt01 import_super.py: STATE_ROWS 1 / 3 kind 0 (g-engine) + NEW block: in the
  engorged (916 amount 1) block every number -65535 select without a chooser gets chooser 256 (fires on Super 15577#1; not
  re-imported yet). Built cards: still kind 1 = **G-CHB02 7 successful (203) markers** -> builder A (sent); kind 0 OK: BT10 9,
  TCB01 10, TCB02 12, FC03 1; charging (202) rows fine. **G-FC03/015 #1 (Super 31113#1) Engorge has no chooser = retires every
  other RG** -> g-engine (sent). ~20 other chooser-less -65535 selects (BT03-09, CHB02 15373#3, TCB02 31410#0) -> builder B checks
  vs card text, read-only list. **RULE:** the other 35 set copies of import_super.py keep kind 1; any set RE-IMPORTED pulls the
  g_bt01 template STATE_ROWS + chooser block first. G-BT10/001 #1 Ritual 5 encoded (kw 22 1/5, number 952, zone 0x7D0018,
  action 20, cond 1082 count 3) -> BT10 0.1.7.
- **Filter 917 (g-engine):** DD2_GFIX piece in gc1.c, "same column as the event card"; separate number space from action 917 /
  event 917. LIVE in the -T add-on engines since vt60 (installed vt76 on I:\Dear Days 2 Author self-tests it); NOT in the loader
  engine / mods/shared/native, NOT in the testers' profile. G-BT02 lives in I:\Dear Days 2 Author via the author's installer
  (fanmod/custom_cards.json) -> **G-BT02 0.1.5 can ride a -T pack; testers would need DD2_GFIX or keep the old 008 #3.** USER YES
  2026-11-27 ("Yes, add it"): G-BT02 0.1.5 into 1.8.27-T ONLY (testers keep the old G-BT02); relayed to bug-desk-2. Guards write NO history 50 (Unite on GC needs a GC-call count piece). BT09 0.1.16:
  5400 fights 0 crashes, 064 granted row completes (21). 802 re-audit CLOSED for g-engine.
  **RANKED LIST v2 approved order:** B units called (5 count rows) -> A their 905 count helper (72 C3 rows; data step first:
  0x470002 = face-up G zone) -> C Stride by an effect (5) -> D does-not-retire (1) -> G GC-call count (2), E RC + drop select (4),
  F one-heart Legion search (3), H any-source filter condition (2), I successful unit retired (2), J retired-from-GC event (1), K
  Erasmo / Elk (2), L nullify cannot be hit (1), M BT10 one-offs.
- **g-engine 2026-11-27 (later):** 802 re-audit done: BT09 029 / S14 / 060 + TD10/013 exact (fights reject 17-81 retires not by
  your card), TD08/014 event 412 INEXACT; BT09/064 GRANTED row stays 144 + 1074 INEXACT (vgsim fires 199 / 34 only after the unit
  leaves RC). Builds: TD08 0.1.1 (600 fights 0 crashes), TD10 0.1.1 (900 / 0), BT09 0.1.15 (5400 / 0, 13 never completed);
  BT09 0.1.16 (064 revert) queued. **PIECE 1 PUSHED (template + test):** "+1" is only 2-4 rows, 25 are "+2"; the old template made
  EVERY 833 the grade-1 +2 row (conditions + amounts dropped) -> map_833 = retail 206 at the absolute grade. Flagged: granted to
  every hand card (CHB02/009, S06; small engine piece), limited to some G units (CB06/027, 029). Wrong-built rows routed: BT06/100
  (g-engine), CHB01/027 (builder A), PR/0448 (bug-desk-2, after 1.8.27), BT10/093 (builder B), BT12/041 (builder A's pull).
  Piece 2: only TD12/003 uses native 0x1F0000; 5 rows really count (BT11/003, S01, CHB01/001, SGR, FC04/004); per-row bench study.
- **1.8.27 progress (bug-desk-2 2026-11-27):** G guard fix PUSHED to main (tools/addon/make_addon_engine.py). Clean 3.4 base =
  Tester Pack\_clean_base_DZ-BT12.3.4. Engines on 3.4, self test 0 failed: vt76 Tristen 10.6.211 sha1
  283a071fcc989b152ff8d6bab45a6e80a56a3f36, vt77 testers ac859c139a50de5ad4ee4cfa795d33a8ef5ab688. pr06 0.1.5 built (0578 chooser
  checked). Packs NOT built: waiting on the Stride fix (OK'd, two OKs queued in its inbox) + builder B's G-BT03/002 version.
- **name_parts RED again 2026-11-27:** vintage_pr04 0.1.3 (built 20:32) caught part 506 Chouchou as シュシュ during builder A's
  6-minute wrong spelling in sets/g_era_parts.json (fixed 20:38 to Latin "Chouchou") -> bug-desk-2 rebuilds pr04 0.1.4 (plain
  rebuild + Kaisergrader scenario), confirms no-set name_parts = 0. **CLEARED:** pr04 0.1.4 rebuilt, no-set name_parts = 0
  findings; Kaisergrader scenario + negatives running, then the Stride fix.
- **G-BT10 0.1.9 (builder B 2026-11-27, test_mods):** name_parts 0, 284/284, 5100 fights 0 crashes, negatives 24 / 0 failed,
  never completed 14 (explained), gate OPEN, keyword>34 19 effect rows; audit 250 ok / 25 INEXACT. Fixed: 001 #1 Ritual 5, 007 #2
  Gaia Dynast (cond 55 on event 415), 054 / 076 / 011 #1 cond 125, **11 Super-shape Counter Charges flipped NOTHING -> retail
  shape**, 042 #1 Bloom filter 910, 046 Brave marker, 027 #1 Unite, 056. Text gate FAILED 15 -> commander: PARK the 15 with reasons
  + pieces (then BT10 = test build done). Piece questions (Unite on GC history 50, retired-from-GC event, any-source filter
  condition, Erasmo / Elk, 905 counts, "that unit", same row, ...) -> g-engine ranked list. **Super-shape CC still unconverted:**
  G-BT07 061 hidden, 081 #1, S05 hidden; G-BT08 S05 #0; G-CB03 022 #1 -> builder B's chooser round; G-CHB03 013 #1, 020 / 025
  hidden, 039 #1 -> builder A. Builder B order: chooser round (+CC, +802) BEFORE FC04; G-BT03 version -> bug-desk-2 fast.
- **EARLIER-STEP PIECE PUSHED 2026-11-27:** engine_g_test dinput8 sha1 83ea2f661f2546bae1ee592e97925d75b501809f (/DGC1_913_IS),
  self test 0 failed (4 IS checks); main suite 925, same 6 failures, 0 errors (an LF slip in interp.py restored to CRLF). PORT TRAP
  GUARD: tools/addon/make_tester_addon.py gate_913_is refuses a set with 913 IS rows unless the add-on dll holds the "913 IS:"
  self-test string (test_addon_913is_gate_20261126.py, 3). Builders told to pull the template. **802 re-audit (g-engine's sets):**
  BT06 7 OK, CB04 4 OK; BT09 029 / S14 / 060 / 064 + TD10/013 now events 199 + 34 join 2 + 1074 (exact); TD08/014 -> event 412
  (INEXACT shortcut as BT06/019 #3); rebuilding BT09 / TD08 / TD10 (test_mods). Next: piece 1 grade +1 while paying Stride.
- **EARLIER-STEP PIECE (g-engine 2026-11-27) PUSH OK'd:** their filter 9 0x29 S NN (low byte = step, 0x80 = NOT); importer
  import_super.chosen_step_filter maps only where list 0 provably still holds step N's pick. gc1.c filter 913 | 0x100 = IS (CL flag
  **GC1_913_IS**, fails closed); vgsim interp.filter_ok + tests/test_genginee_913is_20261126.py. C3: 66 uses / 49 rows -> 39
  mapped (34 IS, 5 NOT), 27 flagged. **PORT TRAP: an engine without GC1_913_IS passes EVERY card on IS rows** -> g-engine adds a
  fail-closed pack-time check. Importer bug (a): 802 = family by count, only count 5 = 1074; others flagged. **802 RE-AUDIT:**
  G-BT06 7, G-BT09 5, G-CB04 4, G-TD08 1, G-TD10 1 (g-engine); G-BT10 4, G-BT08 1 (builder B); G-CHB01 4, CHB02 2, CHB03 3 (builder
  A); PR06 3 (bug-desk-2). Bug (b): hidden-row slots close up (CHB02/009 collision fixed). Bench: FC03 7500 fights 0 crashes
  154/154, existing 913 rows unchanged, suite 924 = same 6 + 2 bench-path. PR/0578 #0 Engorge lacks chooser 256 + marker row 3
  unset -> bug-desk-2. FC03/015 #1 chooser added, FC03 0.1.18 running. **Piece order OK'd:** grade +1 while paying Stride (27
  cards, data) -> "units called by this effect" (15, mostly native 0x1F0000) -> Stride by an effect (5) -> does-not-retire (1)
  [3 + 4 unblock CHB02] -> RC + drop select (4), one-heart Legion search (3), successful unit retired (2), nullify cannot be hit (1).
- **bug-desk-2 2026-11-27 (later):** 3.4 engine self test (engine_3_4_check, 10.6.211 + vt77) 0 failed, sha1
  a9cbb2987ce9cb4cbdea0aebfc92b60228fdea7c. **Kaisergrader FIXED** in vintage_pr04 0.1.3 (test_mods): new MB/005 id 27135 (appended),
  Super row 4193#0 shape; D-PR/1347 out of PR04's KEPT list; vgsim scenario + main run still to do. PR06: PR/0578 #0 chooser 256;
  marker row 3 was already kw 201 kind 0; 3 cond-1074 rows (MB/039 hidden #4, PR/0477 #0, PR/0663 #0) kept + labelled INEXACT
  with what they really do; pr06 0.1.5 waiting for a heavy lane.
- **Builder A 2026-11-27:** G-CHB02 0.1.4: audit 263 ok / 18 INEXACT; 4200 fights 0 crashes, 281/281, negatives 8 / 0 failed,
  never completed 6; name parts 0 (003 / 045 / CHB03/004 = English-only matches -> test name_part_not lines); 203 markers kind 0
  (probe: state only after a grant; scenario "successful units +N" can't stage it = checker artifact, follow-up for force.py);
  15373#3 = all RGs as printed, SC1 set, INEXACT (one draw / CC / SC, not per unit); still NOT ready: text gate 4 (019 + S11, 037,
  061 #1). **G-BT02 0.1.5** (test_mods, 4800 fights 0 crashes, negatives 17 / 0 failed): 008 #3 same-column = cond kind 5 + "test
  filter 917" -> g-engine confirming 917 exists / live vs test-only (G-BT02 is INSTALLED; installed copy untouched, install only
  on the user's yes and only if 917 is live). vgsim engine.py mirror: action 188 as granted CONT (LD03/002). New parts Saver 505,
  Chouchou 506, Riviere 507, Shizuku 508, Tirua 509. Next: CHB03 0.1.1 -> LD03 -> CB05 + TD14.
- **CPU STRIDE COST (bug-desk-2 plan, notes/bugs/cpu_stride_cost_still_dumps_20261126.md) OK'd 2026-11-27:** the CPU was Leon (recipe
  722 / AI 6722) and the fix WAS installed, but stride_cost() returned early: its gate (GetAbilityKind == Stride / ride step 2 +
  AbilityPlayer side test) is false in the game's Stride cost (ai_debug: cost answers had base weights 3/0/22). Our file only
  (tools/vgsim/ai_patches/stride.lua; base / author AIs never Stride) -> no PR. Fix: a "striding" flag set in FightLuaUpdate_Stride,
  side test dropped; commander added: clear on cancel / Stride step end / turn change, tests (cancelled Stride -> base weights;
  opponent's Stride doesn't set it; test_stride_cost_stop fails old / passes new), CPU regression Leon 722 + Tristen 6297.
- **USER YES 2026-11-27 ("u have my yes") to INSTALL 1.8.27-T on I: + 1.8.27 testers on H:** (3.4 base, G guard fix, CPU
  Stride fix, Kaisergrader, G-BT03/002 chooser, PR06 fixes). Relayed to bug-desk-2 with conditions: Stride plan OK'd + checked
  (or ship without it and say so), self test 0 failed + sha1, check_addon_build clean (+ GC1_913_IS guard if landed), backups +
  the user's in-game decks kept, max 6 zips. NOT installed yet.
- **DZ-BT12.3.4 clash list = NO CLASH (bug-desk-2, notes/donors/donor_dzbt12_3_4_clash_20261126.md):** his PR/0080EN Penta Magus
  id 27025 = our PR (already out of the add-on's PRV_CODES); FC02 pack list PR/0130-0164 (his, no override left); engine
  10.6.208 -> 10.6.211 (Neo / perfect guard discard, GC Bomb + stacked badges in markers.c / gift.c); his AI lua only; no icon /
  char / deck / shop / part changes. Our engine patches apply: dry build output/addon/engine_3_4_check (10.6.211 + vt77) compiles,
  self test pending. Order: Stride cost plan -> Kaisergrader wrong-code bug -> self test -> 1.8.27(-T) rebuild on 3.4.
- **bug-desk-2 2026-11-27:** clean after restart; I: dinput8 sha1 5f979580 = vt76 (intact). Markers: 201 / 203 exist only in
  vintage_pr06 (27316, 27407, 27410) -> kind 0; pr06 0.1.4 + vintage_pr 0.1.3 rebuilt in output/test_mods, nothing installed;
  import_super STATE_ROWS kind 0 in pr / pr04 / pr05 / pr06. **CPU Stride cost bug CAUSE:** the installed 1.8.25-T has the
  stride.lua hand-dump fix ONLY in AIs 6297 (Tristen) + 6722 (Leon G); every other CPU uses the base cost AI. bug-desk-2: 3.4 clash
  list -> PLAN to fix it once for every Striding CPU (author's file -> tristen_ai override + PR) -> 1.8.27(-T) rebuild with it +
  G-BT03 chooser fix.
- **CHOOSER-256 SWEEP (builder B 2026-11-27, read-only result):** 9 player-chosen "any number" selects (number -65535, no
  chooser) take EVERY matching card: G-BT03/002 #1 (in Tester Pack 1.8.14 on I: + H:!), G-BT05/001 #1, G-BT07/009 #1 + S07,
  020 #1 + S30, 042 #1, G-BT08/006 #2 + S04 #2, **030 #2 (dumps the whole soul)**, G-FC03/015 #1 (g-engine). Fine: TCB02/033 #0,
  CHB02/003 #3 ("all"). Assigned: builder B fixes all but FC03 before BT10 0.1.7 (test_mods + main runs; G-BT03 version -> bug-desk-2
  for the 1.8.27 packs); g-engine keeps off those 4 sets meanwhile.
- **ULTIMATE STRIDE PUSHED 2026-11-26 (finished before the freeze; g-engine checked after restart):** engine_g_test dinput8 sha1
  07d1e7c12af7589e52683a5b549cc9ba6f2bdc4c, self test 0 failed (5 Ultimate checks ok); main suite 913 (= 910 + 1 Ultimate + 2
  template), same 6 failures, 0 errors. engine_g_test only; add-on after the user's in-game test. g-engine now on: earlier-step
  piece + builder A's 2 importer bugs -> FC03/015 #1 -> ranked piece list.
- **PC CRASH 2026-11-27 ~00:36:** all four helper sessions stopped mid-turn. Each checks its own half-done state (lane jobs,
  index.lock, partial builds in output/test_mods / bench) before going on. Restarted on the user's yes, Remote Control back on.
  Clean after restart: g-engine (above), builder A (RC01 0.1.1, CHB01 0.1.3, CHB02 0.1.2, CHB03 0.1.0, LD03 0.1.0 intact), builder B (BT10 0.1.6
  done before, template chooser block + Ritual 5 entry intact, all lanes free).
- **bug-desk 2026-11-26 (went red -> bug-desk-2 local_be114d8e-42c3-4953-bc3b-8bf01ec93e5d; notes/handoffs/handoff-bug-desk-20261126.md):**
  name_parts BLOCKER CLEARED: author_3_4_alone -> output/author_tests/ (alone_3_4.py writes there); no-set check = 2 findings,
  both builder A's G-CHB02 (003 Fernyiges lacks フェルン, 045 Berrymousse lacks ベリー) -> builder A. **G GUARD FIX** (user's G guard tab
  + "broken" bug): his circle-22 Monster BOX test ran first and killed our G guardian check; his badge 60 = Force, OURS NOW 63.
  Tristen vt76 self test passed and **INSTALLED on I: (user CONFIRMED to the commander 2026-11-26 "Yes, I approved it"; backup dinput8.vt74.bak.dll)**;
  testers vt77 self test passed, not installed. Neither pushed to main yet. Open for bug-desk-2: vintage_pr markers kind 0,
  3.4 clash list, 1.8.27(-T) rebuild, CPU Stride cost bug.
- **Builder A 2026-11-26 (later):** G-CHB01 0.1.3: audit 188 ok / 7 INEXACT; 4200 fights 0 crashes, 195/195, negatives 19 / 0
  failed, text gate 0, keyword>34 31 rows, gate OPEN. G-CHB02 0.1.2: audit 262 ok / 19 INEXACT; 4200 fights 0 crashes, 281/281;
  negatives 8 / **1 failed** (S24 #3 = G-BT02/008 #3: no same-column check; G-BT02 is INSTALLED -> builder A fixes source +
  test rebuild only, installed copy waits for the user's yes); **text gate FAIL 4** (019 + S11, 037, 061 #1); keyword>34 59 rows.
  NOT release-ready. Piece requests -> g-engine (ranked list before building).
  **Importer bugs (all set copies):** cond 802 -> 1074 for every count (10 = placed by your card's effect, 11 = time leap, 13 / 14
  = successful); STATE marker index collides with the Super's hidden rows (CHB02/009). g-engine folds both into its template
  push (one writer) and lists the built sets hit -> one re-audit pass. Builder A next: G-CHB03 + G-LD03.
- **C3 KEYWORD GAP LIST (g-engine 2026-11-26, notes/sets/g_keywords_basics.md last section), not built yet:** NATIVE, reuse
  standard rows: Ritual (kw 22 / GB 23; 28 built rows match; only G-BT10/001 #1 "Ritual 5" left -> kw 22 active 1/5), Magia (kw
  28; CHB03 12 rows), Hollow (kw 30 + action 379 + 65, cond 321; CHB03 9 rows), Dominate (D-SS09: kw 21, event 300, action 290 +
  291, cond 219; 13 rows BT11 / BT12 / TD13 = importer map of the Super's 921), Rush (already native in BT10: event 76 + kw 51
  marker). ONLY REAL GAP: **Ultimate Stride** (G-BT13/001, /002 + SP; "Zeroth" is only in card names): engine piece for the
  3+ face-up G zone offer gate (like E22), cost = data, "remove your G zone" on return = event 955 + a remove action. Proposed
  order: Dominate -> Harmony recheck -> Afterimage (BT12) -> Ultimate Stride (before builder B reaches BT13) -> P6 -> Rapt / Thuria
  -> Honoly. Commander answer SENT 2026-11-26: OK in that order; g-engine maps Dominate in the sets/g_bt01 template importer so
  every C3 copy gets it, builders pull it into their set copies.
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
- 2026-12-07 (cost-only fix, session started by local_4211bf78; checked by the tools): text_row_gate cost-only keys fixed.
  G-CB07/002 + S01 #1 Tirua (ACT -> 18 -> hidden CONT #3: front-row Chouchou +5000 per open RC, action 334) and G-CB07/013 #0
  Glister Emeral (88 -> hidden #2: attack, two rear-guards to hand, gc1.c 1094, call mode 2) BUILT: vintage_g_cb07 0.1.13.
  PARKED G-FC04/036#1 Gundreed (text only, pays nothing): a G guardian's 88 grant to the vanguard dies once it leaves the GC
  (replay 165938 Kundalini; vgsim grant_alive), before the close step's 417: vintage_g_fc04 0.1.8. Same dead shape, NOT
  fixed: PR/0316 Bellog #0 (closed exact, no cost). Report: notes/vgsim/text_row_gate_20261207.md.
- 2026-12-07 (Bellog gc-grant, session started by local_2a4c4fdd; checked by the tools): PR/0316 Bellog #0 FIXED, not
  parked: vintage_pr 0.1.5 (output/test_mods). It now uses retail shapes: placed on GC + your vanguard being attacked (D-BT07/076)
  -> 88 to ITSELF (DZ-BT06/048) -> #1 "put into the drop from GC" (event 47) + gc1.c 1077 -> retire an opponent's REST
  rear-guard. Close, not exact: it runs at the retire stage. vgsim retire() now runs a GC card's self-given rows on event 47
  (retail DZ-BT06/048 had never run). New text_row_gate clause gc-grant (retail 0): 10 OPEN on ours, gate red until their owners
  fix or baseline them: G-BT03/077, G-BT06/014, G-BT06/018 + S10, G-BT10/014, G-BT10/036, G-FC03/034, G-FC03/047,
  G-FC04/029, G-FC04/047 (theirs: DZ-BT09/067, report only). Rulen G-RC01/033 + PR/0379 #0 (same text; was INEXACT with
  no effect) got the same rows on event 26: vintage_g_rc01 0.1.11 + vintage_pr06 0.1.16. All three ship in the add-on. Report: notes/vgsim/text_row_gate_20261207.md.
- 2026-12-11 (user bug in game, 1.8.54-T; checked by the tools, not seen in game): G-BT10/008 Yasuie Gouma #1 calls "Yasuie" G
  units to RC and they STAYED there at the end of the turn. Exe: FightEndPhase 0x1400dac20 state 3 unstrides only the VC G unit
  (vanguard_of + record +0x324 == 1 / +0x328 == 4); nothing sends an RC G unit home. FIXED with a hidden row LAST on all 7 Yasuie
  G printings (Gouma G-BT10/008 + S06, Tenma G-TCB02/004 + S01 + G-BT10/S16, Genma G-BT13/010 + S06): retail D-BT13/067#1 (RC,
  end of your turn, this unit) with action 207 = gc1.c gc1_unstride_207_effect (a G unit off the VC -> G zone face up; NOT 1946:
  1946 tallies the card for GB as an extra G unit and moves only the first target). Built: vintage_g_tcb02 0.1.25, vintage_g_bt10
  0.1.21, vintage_g_bt13 0.1.23 (output/test_mods). vgsim: interp 207 now moves an RC G unit too (gc1_g207_off_vc = any position
  but VC); tests/test_yasuie_gouma_home_20261211 (red first: both called units stayed, as in game). The testers' 1.8.54 pack has
  none of these sets. Same day fix_card.py REPAIRED (user: "Repair fix_card"): it finds the install folder by content (addon.json = frozen -T
  pack, card count = I:'s), found ...Zips\VGDD2-Fan-Mod-DZ-BT13.5.5-T; --parity 3921 same / 14 differ (the 7 Yasuie + 7 G-BT06
  from the Thuria rebuild). The user runs fix_card.py for the 7 cards (game closed).
