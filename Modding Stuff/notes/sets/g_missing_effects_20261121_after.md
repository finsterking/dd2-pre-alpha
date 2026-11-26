# G sets: cards with missing or rough effects, AFTER the gfix round (2026-11-21, 11:14)

Same scan as `g_missing_effects_20261121.md` (tools/missing_effects.py over the card files of all 32 G sets in `sets/g_*`), rerun by
gfix-checker-2 after the gfix team's builds (checked by the tools: vgsim fights / scenario / probes, verdicts on gfix_board.md).

| | before (morning list) | after |
|---|---|---|
| cards listed | 171 | 97 |
| text only | 107 | 51 |
| rough (INEXACT) | 61 | 45 |
| TODO | 3 | 2 |

- 76 cards left the list; 2 joined it, both expected: **G-BT05/SR02** Pentagonal Magus #0 (text only, waits on promo piece E-P1) and
  **G-BT05/SR04** #2 TODO (Lord line copied from BT13/007, which has the same flag; G-BT09/Re:03 #2 = the same from BT12/001).
- "rough" rows are built and work, not as printed; each line says why. "text only" rows do nothing in game yet (parked pieces:
  see gfix_engine_groups_20261121.md and the board's P / PARKED notes).
- Found by the checker outside this scan: **G-SD01/001 #3** Thunderbolt never triggered in SD01 0.1.2 (circle 22 instead of 23);
  FIXED in SD01 0.1.3 (3669 triggers, 2948 completed in 600 fights). Ilya G-CB03/024B/W + Chanomai G-CB04/024 stay text only.
- Rescanned 11:35 after the SD01 0.1.3 build: scan output unchanged.
- 12:00 scan fix (coordinator): DingDongDB 'NNNEN-B/-W' = our 'NNNB/W', so the 24 Duo B/W prints of G-CB01 / G-CB03 are NOT
  missing (the old 'NOT BUILT' lines were a scan bug).
- Not built at all: G-BT05/SR02 is built text only now; the SR03-SR05 and Re:03-Re:05 reprints exist (BT05 0.1.6, BT09 0.1.5).

## Scan output
## g_bt02_soaring_ascent_of_gale_and_blossom  (115 card files)
  G-BT02/012 Dragonic Kaiser Crimson: #1 text only
  G-BT02/S10 Dragonic Kaiser Crimson: #1 text only

## g_bt03_sovereign_star_dragon  (116 card files)
  G-BT03/018 Mixed Deletor, Keios: #1 text only

## g_bt05_moonlit_dragonfang  (121 card files)
  G-BT05/044 Earth Elemental, Dogetts: #0 text only
  G-BT05/040 Fiery March Colossus: #1 rough: action 101's grade read point / duration 2 not checked in game (vgsim models it)
  G-BT05/095 Lost City Dragon: #0 text only
  G-BT05/007 Death Star-vader, Chaos Universe: #1 rough: until E10 (gfix-engine: facedown.c action 902 on an opponent's deck-top select): t
  G-BT05/S05 Death Star-vader, Chaos Universe: #1 rough: until E10 (gfix-engine: facedown.c action 902 on an opponent's deck-top select): t
  G-BT05/SR04 Star-vader, Chaos Breaker Dragon: #2 TODO
  G-BT05/029 One Strike Two Hits Djinn: #0 rough: the rear-guard is chosen when the ACT resolves, not at the attack; an attack on a
  G-BT05/004 One Who Views the Planet, Globe Magus: #1 rough: Super row 7536#1 on events 42 / 52 / 104 (+ hidden #2 on 560 damage check)
  G-BT05/S02 One Who Views the Planet, Globe Magus: #1 rough: Super row 7536#1 on events 42 / 52 / 104 (+ hidden #2 on 560 damage check)
  G-BT05/SR02 Pentagonal Magus: #0 text only
  G-BT05/086 Nightmare Doll, Leslie: #0 rough: event 427 = into soul by your card's ability (a rule move would not fire it)
  G-BT05/088 Dreaming Bicorn: #1 rough: Super row 8137#1 on event 427 + 0x103, filter 908 0x7C (from RC)
  G-BT05/090 Prankster Girl of Mirrorland: #0 rough: Super row 8139#0 on events 212 / 264 (this card into soul from deck / RC / hand)

## g_bt06_transcension_of_blade_and_blossom  (121 card files)
  G-BT06/104 Air Elemental, Twitterun: #1 rough: (shortcut): only Generation Break sees it as a G unit
  G-BT06/019 Witch Doctor of Languor, Negrolazy: #3 rough: (shortcut): a hollowed unit retired by any other effect counts too
  G-BT06/021 Ideal Maiden, Thuria: #0 rough: applies after the placement, not 'when it would be placed'; Thuria keeps its own

## g_bt07_glorious_bravery_of_radiant_sword  (139 card files)
  G-BT07/039 Nine-break Hustler: #0 rough: no 'up to one per name' cap (three cards of one chosen name pass), as the engine'
  G-BT07/058 Holy Mage, Connor: #0 rough: RC half exact (retail 210); GC half = filter 908 previous position deck, checked

## g_bt08_absolute_judgment  (141 card files)
  G-BT08/001 Mythical Hellsky Beast, Fenrir: #1 text only; #2 rough: the Soul Charge is not optional ('up to one'); exact otherwise
  G-BT08/030 Secret Elsie: #2 rough: calls at most four; reveal + call shape to probe
  G-BT08/009 Tempest-calling Pirate King, Goauche: #1 text only
  G-BT08/091 Witch Doctor of the Seven Seas, Raistutor: #0 text only
  G-BT08/S07 Tempest-calling Pirate King, Goauche: #1 text only
  G-BT08/006 Genesis Dragon, Flageolet Messiah: #1 text only
  G-BT08/031 Star-vader, Infinite Distarv: #0 text only
  G-BT08/066 Drill Monk of the Fierce Foot: #0 text only
  G-BT08/068 Star-vader, Gemingar Dragon: #0 text only
  G-BT08/S04 Genesis Dragon, Flageolet Messiah: #1 text only
  G-BT08/010 Flower Princess of Balmy Breeze, Ilmatar: #1 text only
  G-BT08/021 Flower Princess of Autumn Scenery, Verna: #1 rough: the chosen unit itself also counts (+5000)
  G-BT08/041 Summer's Height Flower Maiden, Marjukka: #0 text only
  G-BT08/043 Sunwheel Maiden, Rauni: #1 text only
  G-BT08/095 Arboros Compost Dragon: #0 rough: draws up to four (five same-name rear-guards would draw five)
  G-BT08/098 Screen of Arboros, Aila: #0 text only
  G-BT08/S08 Flower Princess of Balmy Breeze, Ilmatar: #1 text only
  G-BT08/S12 Flower Princess of Autumn Scenery, Verna: #1 rough: the chosen unit itself also counts (+5000)
  G-BT08/008 Carnivorous Megatrick, Prana: #1 text only
  G-BT08/080 Redstar Dualhorn: #1 rough: any placement on RC from the soul counts, not only one by a magia ability
  G-BT08/081 Magical Boxtreamer: #0 text only
  G-BT08/S06 Carnivorous Megatrick, Prana: #1 text only
  G-BT08/025 Stilling Jewel Knight, Estelle: #1 rough: calls at most four (five or more other Jewel Knight units would call more); revea

## g_bt09_divine_dragon_caper  (135 card files)
  G-BT09/002 Storm of Lament, Wailing Thavas: #1 text only; #2 text only
  G-BT09/020 Blue Wave Brave General, Artiom: #2 text only
  G-BT09/104 Light Elemental, Honoly: #0 text only
  G-BT09/009 Metapulsar, Split Pegasus: #2 text only
  G-BT09/S07 Metapulsar, Split Pegasus: #2 text only
  G-BT09/001 Conquering Supreme Dragon, Dragonic Vanquisher "VMAX": #2 rough: the count is read when this unit is placed on VC (not at each attack), and caps a
  G-BT09/065 Groundbreaking General, Bisham: #0 text only
  G-BT09/004 True Revenger, Raging Rapt Dragon: #1 text only
  G-BT09/029 Abyssal Owl: #0 text only
  G-BT09/058 Revenger, Weitgore Dragon: #0 rough: any of your rear-guards retired counts (not only another unit, by your card's eff
  G-BT09/Re:03 Revenger, Raging Form Dragon: #2 TODO
  G-BT09/S02 True Revenger, Raging Rapt Dragon: #1 text only
  G-BT09/S14 Abyssal Owl: #0 text only

## g_cb03_blessing_of_divas  (63 card files)
  G-CB03/001 Celebrate Voice, Lauris: #4 rough: only your rear-guards are checked (zone 0x30001, gfix-engine 07:12: the vanguard
  G-CB03/003 Frontier Star, Coral: #1 text only
  G-CB03/004 Peaceful Voice, Raindear: #1 text only
  G-CB03/008 Great Ascent, Liddy: #2 text only
  G-CB03/024B Duo Create Quill, Ilya: #1 text only
  G-CB03/024W Duo Create Quill, Ilya: #1 text only
  G-CB03/026 PR♥ISM-Image, Sunshine Clear: #0 text only
  G-CB03/040 Brand-New-PR♥ISM, Sapphire: #1 rough: the CURRENT name is read (a G unit striding over a PR♥ISM heart also counts)
  G-CB03/S01 Celebrate Voice, Lauris: #4 rough: only your rear-guards are checked (zone 0x30001, gfix-engine 07:12: the vanguard
  G-CB03/S03 Frontier Star, Coral: #1 text only
  G-CB03/S04 Peaceful Voice, Raindear: #1 text only
  G-CB03/S08 Great Ascent, Liddy: #2 text only

## g_cb04_gear_of_fate  (62 card files)
  G-CB04/002 Chronotiger Rebellion: #2 rough: the hand-card bind is a later-step cost (not checked before you pay the rest; unp
  G-CB04/003 Chronodragon Gear Groovy: #1 rough: the FIRST AUTO of each chosen card is given (no choice of which AUTO; 960 shortcu
  G-CB04/016 Slow Divider Dragon: #1 text only; #2 text only
  G-CB04/024 Chanomai Idea-drone: #1 text only
  G-CB04/040 Progress Second Dragon: #0 text only
  G-CB04/S01 Chronotiger Rebellion: #2 rough: the hand-card bind is a later-step cost (not checked before you pay the rest; unp
  G-CB04/S02 Chronodragon Gear Groovy: #1 rough: the FIRST AUTO of each chosen card is given (no choice of which AUTO; 960 shortcu

## g_fc01_g_fighters_collection_2015  (50 card files)
  G-FC01/042 Interdimensional Beast, Upheaval Pegasus: #1 rough: the opponent does not call the deck-top cards back - no number counts 'cards this
  G-FC01/006 Death Star-vader "Omega Loop" Glendios: #1 text only

## g_fc02_g_fighters_collection_2015_winter  (48 card files)
  G-FC02/002 Bluish Flame True Liberator, Holy Flame: #1 rough: at most two repetitions (5-step limit); a third / fourth face-up Holy Flame adds
  G-FC02/009 Floral Witch Master, MiMi: #1 text only
  G-FC02/041 Nightmare Doll Master, Brenda: #1 text only

## g_fc03_g_fighters_collection_2016  (51 card files)
  G-FC03/049 Air Element, Sebreeze: #1 rough: (E22: offered in the Stride step, not as a main-phase G zone ACT)
  G-FC03/006 Interdimensional Dragon, Warp Drive Dragon: #1 text only
  G-FC03/007 Demon Sea Queen, Maread: #1 text only
  G-FC03/008 Flower Princess of Perpetual Summer, Verano: #1 rough: the drop-to-deck cost is a later step (gfix-engine: split OK); no one-per-name ca

## g_ld01_the_dark_ren_suzugamori  (15 card files)
  G-LD01/003 Blaster Dark "Diablo": #0 rough: the striding G unit's 'Blaster' name is not checked (956 shortcut; G test engine)

## g_sd01_odyssey_of_the_interspatial_dragon  (16 card files)
  G-SD01/001 Thunderbolt Shockwave Colossus: #3 rough: the choice may also be this card itself (gfix-engine: no 'other than this card' l

## g_tcb01_the_reckless_rampage  (87 card files)
  G-TCB01/040 Frog Raider: #0 rough: a normal call from hand also triggers it (no 'due to an effect' check)

## g_tcb02_the_genius_strategy  (87 card files)
  G-TCB02/009 Special Appointment Professor, Arusha: #2 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/S06 Special Appointment Professor, Arusha: #2 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/002 Lawless Mutant Deity, Obtirandus: #1 text only
  G-TCB02/006 Merciless Mutant Deity, Darkface: #1 rough: 'cannot be chosen by its owner's card effects and costs' (their 934) left out (wa
  G-TCB02/035 Childhood Command, Rosenberg: #1 rough: 'cannot be chosen by its owner's card effects and costs' (their 934) left out (wa
  G-TCB02/S03 Merciless Mutant Deity, Darkface: #1 rough: 'cannot be chosen by its owner's card effects and costs' (their 934) left out (wa
  G-TCB02/001 Ambush Demon Stealth Dragon, Shibarakku Buster: #1 rough: the drop-card-to-deck part is a later-step cost (unpaid it is skipped, the rest s
  G-TCB02/005 Covert Demonic Dragon, Aragoto Spark: #0 rough: no 'one per chosen name' cap (up to three of one name pass), as the engine's 0xF7
  G-TCB02/S02 Covert Demonic Dragon, Aragoto Spark: #0 rough: no 'one per chosen name' cap (up to three of one name pass), as the engine's 0xF7

