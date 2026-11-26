# G sets: cards with missing or rough effects (2026-11-21)

From the card files of all 32 G sets in `sets/g_*` (what's on I: as 1.8.16-T). Made by the coordinator's scan.

- **text only**: the card shows the text but the ability does NOTHING in game (no engine piece yet).
- **rough**: the ability works but not exactly as printed (the reason follows).
- **TODO**: flagged as not finished in the card file.
- Reminder lines (heal limit 4, "cannot be in your main deck", stride reminder) are left out: they are rules text, not effects.

**Not built at all** (no card in the game):
- G-BT05/SR02-SR05 (Pentagonal Magus, Gauntlet Buster, Chaos Breaker, Nightmare Doll Alice): special-rare prints of vintage promo/retail cards (SR02 = PR/0080, which we don't have).
- G-BT09/Re:03-Re:05 (Raging Form, Dragonic Descendant, Glory Maelstrom): reprints of vintage retail cards, not made.
- Every other card in all 32 sets exists (the G-CB01/CB03 Duo B/W prints are there as 003B/003W etc.).

## g_bt01  (115 card files)
  G-BT01/088 Beast Deity, Frog Master: #0 text only
  G-BT01/059 Battle Sister, Lollipop: #0 text only

## g_bt02_soaring_ascent_of_gale_and_blossom  (115 card files)
  G-BT02/086 Paint Otter: #0 text only
  G-BT02/012 Dragonic Kaiser Crimson: #1 text only
  G-BT02/S10 Dragonic Kaiser Crimson: #1 text only
  G-BT02/097 Snowdrop Musketeer, Pilkko: #0 text only

## g_bt03_sovereign_star_dragon  (116 card files)
  G-BT03/094 Amon's Follower, Mad Eye: #0 text only
  G-BT03/030 Heroic Saga Dragon: #0 rough: the granted damage-step row is left out - no event 'at the beginning of the damag
  G-BT03/031 Dragon Knight, Imahd: #0 rough: the granted damage-step row is left out - no event 'at the beginning of the damag
  G-BT03/018 Mixed Deletor, Keios: #1 text only
  G-BT03/078 Stealth Fiend, Yunayuki: #0 text only
  G-BT03/048 Tempting Revenger, Finegas: #0 text only

## g_bt04_soul_strike_against_the_supreme  (122 card files)
  G-BT04/054 Confidence Celestial, Rumjal: #0 text only
  G-BT04/035 Steam Fighter, Balih: #1 rough: the granted ACT is left out - no action places a deck card on your VC as a heart
  G-BT04/073 Regalia of Reflection, Mirror Angel: #0 text only
  G-BT04/092 Machining Yellowjacket: #0 text only

## g_bt05_moonlit_dragonfang  (117 card files)
  G-BT05/044 Earth Elemental, Dogetts: #0 text only
  G-BT05/040 Fiery March Colossus: #1 rough: action 101's grade read point / duration 2 not checked in game (vgsim models it)
  G-BT05/041 Steam Battler, Kug-Bau: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT05/095 Lost City Dragon: #0 text only
  G-BT05/007 Death Star-vader, Chaos Universe: #1 rough: the opponent picks the RC (not 'one of your opponent's open RC' you choose)
  G-BT05/016 Arrester Messiah: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT05/S05 Death Star-vader, Chaos Universe: #1 rough: the opponent picks the RC (not 'one of your opponent's open RC' you choose)
  G-BT05/S11 Arrester Messiah: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT05/005 Conquering Supreme Dragon, Dragonic Vanquisher "VOLTAGE": #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT05/029 One Strike Two Hits Djinn: #0 rough: the rear-guard is chosen when the ACT resolves, not at the attack; an attack on a
  G-BT05/S03 Conquering Supreme Dragon, Dragonic Vanquisher "VOLTAGE": #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT05/004 One Who Views the Planet, Globe Magus: #1 rough: Super row 7536#1 on events 42 / 52 / 104 (+ hidden #2 on 560 damage check)
  G-BT05/S02 One Who Views the Planet, Globe Magus: #1 rough: Super row 7536#1 on events 42 / 52 / 104 (+ hidden #2 on 560 damage check)
  G-BT05/084 Silver Thorn Puppet Master, Euphemia: #0 text only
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
  G-BT08/001 Mythical Hellsky Beast, Fenrir: #1 text only; #2 text only
  G-BT08/014 Regalia of the Present Age, Verthandi: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT08/030 Secret Elsie: #2 text only
  G-BT08/056 Battle Maiden, Azusa: #1 text only
  G-BT08/057 Battle Maiden, Kotonoha: #1 text only
  G-BT08/061 Fetter Creator, Van: #1 text only
  G-BT08/009 Tempest-calling Pirate King, Goauche: #1 text only
  G-BT08/091 Witch Doctor of the Seven Seas, Raistutor: #0 text only
  G-BT08/S07 Tempest-calling Pirate King, Goauche: #1 text only
  G-BT08/006 Genesis Dragon, Flageolet Messiah: #1 text only
  G-BT08/031 Star-vader, Infinite Distarv: #0 text only
  G-BT08/032 Punishment Deletor, Gieron: #1 text only
  G-BT08/066 Drill Monk of the Fierce Foot: #0 text only
  G-BT08/068 Star-vader, Gemingar Dragon: #0 text only
  G-BT08/S04 Genesis Dragon, Flageolet Messiah: #1 text only
  G-BT08/010 Flower Princess of Balmy Breeze, Ilmatar: #1 text only
  G-BT08/021 Flower Princess of Autumn Scenery, Verna: #1 rough: the chosen unit itself also counts (+5000)
  G-BT08/041 Summer's Height Flower Maiden, Marjukka: #0 text only
  G-BT08/042 Warden of Arboros, Airi: #0 text only
  G-BT08/043 Sunwheel Maiden, Rauni: #1 text only
  G-BT08/095 Arboros Compost Dragon: #0 text only
  G-BT08/096 Battle Maiden of the South Wind, Plume: #1 text only
  G-BT08/098 Screen of Arboros, Aila: #0 text only
  G-BT08/099 Pleasant-sound Maiden, Imarlute: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT08/S08 Flower Princess of Balmy Breeze, Ilmatar: #1 text only
  G-BT08/S12 Flower Princess of Autumn Scenery, Verna: #1 rough: the chosen unit itself also counts (+5000)
  G-BT08/008 Carnivorous Megatrick, Prana: #1 text only
  G-BT08/080 Redstar Dualhorn: #1 rough: any placement on RC from the soul counts, not only one by a magia ability
  G-BT08/081 Magical Boxtreamer: #0 text only
  G-BT08/S06 Carnivorous Megatrick, Prana: #1 text only
  G-BT08/025 Stilling Jewel Knight, Estelle: #1 text only

## g_bt09_divine_dragon_caper  (132 card files)
  G-BT09/011 Holy Celestial, Anafiel: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT09/024 Absorb Celestial, Bahariya: #0 rough: hand cards count as grade 3 while paying for Stride (row 3), not grade +2 (same f; #2 rough: counted as grade 3 (action 206), not grade +2
  G-BT09/046 Artistic Celestial Machariel: #0 text only
  G-BT09/002 Storm of Lament, Wailing Thavas: #1 text only; #2 text only
  G-BT09/020 Blue Wave Brave General, Artiom: #2 text only
  G-BT09/104 Light Elemental, Honoly: #0 text only; #1 text only
  G-BT09/009 Metapulsar, Split Pegasus: #2 text only
  G-BT09/S07 Metapulsar, Split Pegasus: #2 text only
  G-BT09/001 Conquering Supreme Dragon, Dragonic Vanquisher "VMAX": #2 text only
  G-BT09/033 Trainee Monk Dragon: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT09/034 Ascetic Dracokid: #2 text only
  G-BT09/065 Groundbreaking General, Bisham: #0 text only
  G-BT09/Re:02 Conquering Supreme Dragon, Dragonic Vanquisher "VOLTAGE": #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT09/S16 Conquering Supreme Dragon, Dragonic Vanquisher "VOLTAGE": #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT09/004 True Revenger, Raging Rapt Dragon: #1 text only
  G-BT09/028 Revenger, Detonate Heat Dragon: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-BT09/029 Abyssal Owl: #0 text only
  G-BT09/058 Revenger, Weitgore Dragon: #0 rough: any of your rear-guards retired counts (not only another unit, by your card's eff
  G-BT09/S02 True Revenger, Raging Rapt Dragon: #1 text only
  G-BT09/S14 Abyssal Owl: #0 text only
  G-BT09/079 Mayhem Tiger: #1 text only
  G-BT09/080 Airforce Eliza: #1 text only
  G-BT09/083 Mecha Coach: #1 text only

## g_cb01_academy_of_divas  (60 card files)
  G-CB01/031B PR♥ISM-Duo, Loretta: #0 text only
  G-CB01/031W PR♥ISM-Duo, Loretta: #0 text only

## g_cb03_blessing_of_divas  (63 card files)
  G-CB03/001 Celebrate Voice, Lauris: #2 text only
  G-CB03/003 Frontier Star, Coral: #1 text only
  G-CB03/004 Peaceful Voice, Raindear: #1 text only
  G-CB03/008 Great Ascent, Liddy: #2 text only
  G-CB03/012 Garland Blossom, Ayna: #2 text only
  G-CB03/024B Duo Create Quill, Ilya: #1 text only
  G-CB03/024W Duo Create Quill, Ilya: #1 text only
  G-CB03/026 PR♥ISM-Image, Sunshine Clear: #0 text only
  G-CB03/035 Piping Hot, Suifa: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-CB03/040 Brand-New-PR♥ISM, Sapphire: #1 rough: the CURRENT name is read (a G unit striding over a PR♥ISM heart also counts)
  G-CB03/S01 Celebrate Voice, Lauris: #2 text only
  G-CB03/S03 Frontier Star, Coral: #1 text only
  G-CB03/S04 Peaceful Voice, Raindear: #1 text only
  G-CB03/S08 Great Ascent, Liddy: #2 text only
  G-CB03/S12 Garland Blossom, Ayna: #2 text only

## g_cb04_gear_of_fate  (62 card files)
  G-CB04/002 Chronotiger Rebellion: #2 text only
  G-CB04/003 Chronodragon Gear Groovy: #1 text only
  G-CB04/010 Diaperno Idea-drone: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-CB04/016 Slow Divider Dragon: #1 text only; #2 text only
  G-CB04/021 Causality Dragon: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-CB04/024 Chanomai Idea-drone: #1 text only
  G-CB04/025 Steam Maiden, Ishme: #0 rough: action 330 (status 180) attacks from the back CENTER circle only; the text says a
  G-CB04/040 Progress Second Dragon: #0 text only
  G-CB04/041 Voltaro Idea-drone: #0 text only
  G-CB04/S01 Chronotiger Rebellion: #2 text only
  G-CB04/S02 Chronodragon Gear Groovy: #1 text only

## g_eb01_cosmic_roar  (39 card files)
  G-EB01/025 Dimensional Robo, Dailion: #0 text only

## g_fc01_g_fighters_collection_2015  (50 card files)
  G-FC01/042 Interdimensional Beast, Upheaval Pegasus: #1 rough: the opponent does not call the deck-top cards back - no number counts 'cards this
  G-FC01/006 Death Star-vader "Omega Loop" Glendios: #1 text only

## g_fc02_g_fighters_collection_2015_winter  (48 card files)
  G-FC02/007 Interdimensional Dragon, Chronoscommand Revolution: #1 rough: with Chronoscommand Dragon face up you keep all rear-guards (text: up to two)
  G-FC02/002 Bluish Flame True Liberator, Holy Flame: #1 text only
  G-FC02/003 Helldeity Seal Dragon, Crossorigin: #1 text only
  G-FC02/009 Floral Witch Master, MiMi: #1 text only
  G-FC02/041 Nightmare Doll Master, Brenda: #1 text only
  G-FC02/017 Divine Hand, Good End Dragger: #1 rough: two searches in turn (call, then ride) instead of one search of two

## g_fc03_g_fighters_collection_2016  (51 card files)
  G-FC03/049 Air Element, Sebreeze: #1 rough: (E22: offered in the Stride step, not as a main-phase G zone ACT)
  G-FC03/006 Interdimensional Dragon, Warp Drive Dragon: #1 text only
  G-FC03/007 Demon Sea Queen, Maread: #1 text only
  G-FC03/008 Flower Princess of Perpetual Summer, Verano: #1 text only
  G-FC03/003 Meteokaiser, Bustered: #1 rough: counts the units chosen, a chosen unit that was already {STAND} also counts

## g_ld01_the_dark_ren_suzugamori  (15 card files)
  G-LD01/003 Blaster Dark "Diablo": #0 text only

## g_sd01_odyssey_of_the_interspatial_dragon  (16 card files)
  G-SD01/001 Thunderbolt Shockwave Colossus: #3 text only

## g_tcb01_the_reckless_rampage  (87 card files)
  G-TCB01/001 Rikudo Stealth Dragon, Tsukumorakan: #1 text only
  G-TCB01/025 Shura Stealth Dragon, Murasamecongo: #0 rough: the +2000 also comes when the opponent's bind zone was empty but their drop is no
  G-TCB01/028 Stealth Rogue of the Wintry Wind, Kamojigusa: #2 rough: the Counter Charge also comes when the opponent's bind zone was empty but their d
  G-TCB01/046 Stealth Beast, Kurosakazuki: #0 text only
  G-TCB01/053 Stealth Dragon, Onibidoshi: #1 text only
  G-TCB01/003 Great Villain, Dirty Picaro: #1 text only
  G-TCB01/040 Frog Raider: #0 rough: no same-column / by-your-card's-effect check
  G-TCB01/069 Cheer Girl, Elza: #0 text only
  G-TCB01/030 Rage Dragon, Tyrannobrute: #1 rough: counts up to four (five retired rear-guards would give +25000)
  G-TCB01/060 Savage Heroine: #1 text only

## g_tcb02_the_genius_strategy  (87 card files)
  G-TCB02/008 Sage-saint Professor, Bigbelly: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/009 Special Appointment Professor, Arusha: #2 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/018 Head of the Bastion, Ardillo: #1 text only
  G-TCB02/019 Hammsuke's Rival, Fountain Pen Hammkichi: #1 text only
  G-TCB02/S05 Sage-saint Professor, Bigbelly: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/S06 Special Appointment Professor, Arusha: #2 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/S11 Head of the Bastion, Ardillo: #1 text only
  G-TCB02/002 Lawless Mutant Deity, Obtirandus: #1 text only
  G-TCB02/006 Merciless Mutant Deity, Darkface: #1 text only
  G-TCB02/014 Mutant Deity Fortification, Grysfort: #1 text only
  G-TCB02/035 Childhood Command, Rosenberg: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/S03 Merciless Mutant Deity, Darkface: #1 text only
  G-TCB02/S09 Mutant Deity Fortification, Grysfort: #1 text only
  G-TCB02/001 Ambush Demon Stealth Dragon, Shibarakku Buster: #1 text only
  G-TCB02/004 Ambush Demon Stealth Rogue, Yasuie Tenma: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/005 Covert Demonic Dragon, Aragoto Spark: #0 rough: no 'one per chosen name' cap (up to three of one name pass), as the engine's 0xF7
  G-TCB02/025 Stealth Dragon, Yashabayashi: #1 rough: action 330 (status 180) attacks from the back CENTER circle only; the text says a
  G-TCB02/046 Stealth Fiend, Awakohime: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/047 Stealth Beast, Dron Shifter: #0 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/S01 Ambush Demon Stealth Rogue, Yasuie Tenma: #1 rough: the granted / scheduled row is left out (its Super row was flagged)
  G-TCB02/S02 Covert Demonic Dragon, Aragoto Spark: #0 rough: no 'one per chosen name' cap (up to three of one name pass), as the engine's 0xF7

## g_td01_td03  (57 card files)
  G-TD01/003 Smithereen Colossus: #0 TODO
  G-TD03/003 Jungle Lord Dragon: #0 TODO
  G-TD02/004 Profound Sage, Kunron: #0 TODO

## g_td09_true_zodiac_time_beasts  (19 card files)
  G-TD09/014 Chrono Dran G: #1 rough: trigger = event 139 + 0x103 (your other rear-guard placed by a card's ability, D-

