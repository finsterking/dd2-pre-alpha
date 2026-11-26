# CPU deck upgrades: who can get one (2026-11-06)
**Built the same day as the Updated_Fighters mod** (notes/ai/updated_fighters_20261106.md): the 46 Very Hard standard decks with hand-picked swaps, each fighter's own AI taught the new cards.
**Superseded the same day by the whole-pool check** (user: "all the cards, that includes DLC, and do deck list checking"):
`tools/re/cpu_deck_check.py` -> `output/reports/cpu_deck_check.xlsx` (sheets Deck check / Upgrades / Upgrade cards). It reads every
CPU recipe from the live recipe tables (119 recipes, 72 decks) and the whole pool (9011 cards: retail sets 1-84 incl. DLC +
the mods that are on). Deck check: 118 OK; Kuon Aikawa Very Hard (rcp 127) runs Azure Sky White Scale, Aspronia&Sapphira
(DZ-SS01/014, Keter in the game's data) in a Stoicheia deck - the game's own list. Partner cards ({i:27}-name, D-BT05/D-BT08)
and 8-card G zones (D-SS decks) are legal. The list below is the first pass (mods only).

Source: output/reports/cpu_fighter_decks.xlsx (Standard / Vintage sheets = the game's CPU recipes, Fighter Deck History = anime decks).
New cards checked: standard = DZ-BT09, DZ-BT10, DZ-BT11 (+ Frieren EX), DZ-BT12 (ours), the 2025 promos, D-IB01 (mods dzbt09,
dzbt10, dzbt11, dzbt12, pr, customs); vintage = BT10-BT15, TD08-TD14, EB06-EB09 (our vintage mods). Retail CPU decks only use the
game's own sets (standard up to DZ-BT08, vintage up to BT09 / EB05 / TD07). Standard matched by the key card's archetype word in a
new card's name or text; vintage by clan. Script: scratchpad upgrades.py; raw output kept there. A first pass: "support" means
the text names the archetype, not that it fits the list.

## Standard
New version of their own boss (strongest upgrade):
- Akina Myodo: Fated One of Miracles, Rezael (new printing) + 8 support (DZ-BT10/11)
- Nao Inabe, Sybilt-Nao: Fated One of Unparalleled, Varga Dragres (DZ-BT11) + Blazembar / Boulder Axe / Rockbound Edge, Asma
- Mikoto Saito: Krysrain Cadenza (DZ-BT11) + Rinlijk, Tive, Marylise, Armelle, Placie, Ephemere
- Michiru Hazama: Demonic Jewel Dragon Emperor, Drajeweled Magnus (DZ-BT11) + Geodrahl, Lavenajader, Jewelneel "Luster"
- Urara Haneyama: Bandmaster of Blooming Dreams, Lianorn Traumend (DZ-BT11) + Gracia, Rektina, Eumil
- Tomari Seto: Aurora Battle Princess, Seraph Clearlight (DZ-BT11) + Kyanite Cobalt, Risatt Peach, Truncheon Orlain
- Otowa Dosaki: Captain of the Northern Magic Regiment, Wirbel (DZ-BT11) + Dragritter Azhaar / Daliyah / Nahala / Sadiq
- Zero Tendo: Rewrite the Star, Vyrgilla (2025 promo)
- Danji Momoyama: Diabolos Boys, Hines (2025 promo)
Support cards that name their deck:
- Kisato Kuga (Majesty Lord Blaster): Solitary Knight, Gancelot (DZ-BT12)
- Roh Nijo (Shiranui "Oboro"): Stealth Beast, Tamahagane "Metsu" (DZ-BT12)
- Shiki Otei (Estacion): Fredure of Spring Joy, Valgrowth of Expansive Summer (DZ-BT12)
- Yuki Ichidoji (Gramgrace): Soaring Slash Knight, Esmeree (promo)
- Gosetsu Katsushika (Flagburg): Tear Knight, Steno (DZ-BT10)
- Kanji Meguro (Favrneel): Avidity Slurper (DZ-BT09)
- Masaru Kita (Baromagnes): Saosi, Sanguinary Tamer, Sneak Stalker
- Doshi Nakano (Eugene): Roanoad, Thruston of Dust Storm
- Yu-yu Kondo (Nirvana Jheva): Blaze Maiden Artolay / Eesure, Buzzsaw
- Tohya Ebata (Bastion): Armingal, Illtyyd, Balancy, Ascelael
- Megumi Okura (Magnolia): Sylvan Horned Beast Cathair Cheile / Marghor
- Zakusa Ishigame (Orfist): Cardinal Noid, Excessivm; Twilight Boundary
- Mirei Minae (Bavsargra): Sealed Blaze Dragon Halibadra Balaht / Namorkahr Anui / Samupadru
- Raika Koshiba (Youthberk): Beslutein, Ednyfed, Squire of Spear Streaks, Youth
- Masanori Iseki (Zorga): Vigilar, Carrion Crush, Nectar of Sensationalism
- Taizo Kiyokura (Welstra): Blitz Neo Mobile, Heldentatt
- Suo Yobitsugi (Blangdmire): Bombing Juggler, Noxious Hurler
- Jinki Mukae (Alden): Soudios, Rience, Aval, Illtyyd, Ascelael
- Senka Kanae (Impauldio): Ad Vorefront, Dras Evolia, Inno Progrett, Splashy Outstander
- Kyohma Kurosaki (Aelquilibra): Feuer Frei, Gatling Kanone, Leidenschaft, Raketenwerfer Dragon, Metwalli
- Yuna Saionji (Lisciafael): Ulmeria, Lutikca, Ansitif
- Kuon Aikawa (Levidras): Woltis, Growing Dracokid, Mantiscythe Dragon, Donola
- Kagetsu Yakumo (Veissrugr): Helgvarr, Ravnorowg, Fresnel, Alfini Svatobogi
- Suzune Rokuoin (Artisaria): Eastiera, Eerlis, Kressel, Lifel, Ispal
Nothing new that names their deck (only general nation cards): Rasen (Rorowa), Tatsuki (Kheios), Mika (Kairi), Kana (Fortia),
Yui (Loronerol), Haru (Thegrea), Kuro (Hexaorb), Taiji (Eva), Noi (Tamayura), Gaku (Luard), Hikari Myodo both (Liael).

## Vintage (every one of the 17 CPU decks has new cards of its clan)
- Gaku Nijo (Kagero, Overlord the End): BT15 Dragonic Overlord break ride + "The Яe-birth" = the direct Overlord upgrade
- Otowa Dosaki (Kagero, Vortex Dragon): 90 Kagero cards (BT11, BT14 Dauntless Drive Dragon, BT15, EB09 Nouvelle Vague / Cruel)
- Roh Nijo (Shadow Paladin, Phantom Blaster Overlord): TD10 / BT12 / BT15 Revengers (Mordred, Raging Form, Dragruler)
- Ren Suzugamori (Shadow Paladin, Mordred): BT15 Revenger, Dragruler Phantom = his last Link Joker fight deck
- Tatsuki Bunkyo (Megacolony, Giraffa): BT15 Machining Spark Hercules, Cyclomatooth break ride
- Mika Shibuya (Pale Moon): BT12 Luquier "Яeverse", BT15 Venus Luquier, Nightmare Dolls
- Doshi Nakano (Dimension Police): TD12 Daikaiser, BT13 Daiyusha "Яeverse", Cosmogreat
- Rasen Ichidoji (Nova Grappler): BT10 Immortal Asura Kaiser / Ethics Buster, EB08 Blaukluger, BT13 Ethics Buster "Яeverse"
- Kana Aoyama (Bermuda Triangle): EB06 Eternal Idol Pacifica, PR♥ISM, Coral
- Yuki Ichidoji, Kisato Kuga (Royal Paladin): BT10 Jewel Knights (Salome), BT14 Ashlei, TD14 Seekers (Legion)
- Haru Shinagawa (Tachikaze): BT11 Ancient Dragons (Tyrannolegend, Spinodriver), Battlerex
- Kuro Minato (Murakumo): BT14 Hyakki Vogue "Яeverse", Kagura Bloome
- Yui Itabashi (Neo Nectar): BT14 Master Wisteria, Venus Trap "Яeverse"
- Kanji Meguro (Dark Irregulars): BT12 Amon "Яeverse", Dantarian
- Masaru Kita (Spike Brothers): BT10 Bad End Dragger
- Gosetsu Katsushika (Granblue): BT13 Nightmist, Cocytus "Яeverse", Barbaros (only 7 new cards)
No vintage CPU deck yet but their anime decks are now ours: Aichi Sendou (Liberators: Gancelot Zenith BT14, Monarch Sanctuary
Alfred BT15; Seekers TD14), Toshiki Kai (Overlord "The Яe-birth" BT15, Chaos Breaker BT13, Seeker TD14). The BT15 library decks
(decks/top_bt15_*.txt) are ready-made lists for several of these.
Changing a CPU deck = its recipe rows (add_cpu_*.py style) + the cards in the generic AI's table (make_ai_table.py).
