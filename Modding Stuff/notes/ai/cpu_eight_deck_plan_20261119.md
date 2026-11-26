# Plan: 8 CPU decks per anime fighter (2026-11-19)

User: "Easy (classic), Normal (LB or BR), Hard Legion, Very Hard G", 4 slots per version, F7 switches to a second
version (also for fighters without a Reverse skin). Only decks the fighter really played
(references/anime_fighter_decks_wiki_20261118.md). Every card name below was checked against the installed pool
(vgsim carddb) and, for G cards, against every G product in F:\DD2 Super Mod Data\sets\2_G_era (56 products).

## 1. Can the game do it? Yes

| Need | Status |
|---|---|
| 4 deck slots per CPU row | yes: achievement.tbb columns 7-10 = Very Hard / Hard / Normal / Easy |
| A 2nd version per fighter (F7 / L1 R1 / VERSION) | yes: engine cpuversion.c, up to **8 versions** per fighter (CV_MAX_MEMBERS), 128 fighters, 512 extra AI files. User-tested in game 2026-11-12 (Kai <-> Reverse Kai) |
| A version without a new character (no Reverse skin) | yes: a version is just another CPU row for the same character (Yuki prototype, versions.json) |
| Own AI per deck | yes: 6000 + recipe (own_cpu_ai) or 5000+ (Updated_Fighters). 25 fighters x 8 = 200 files, cap 512 |
| Classic / LB-BR / Legion decks | **yes, now**: every key grade 3 is installed (BT01-BT17, EB01-EB12, TD01-TD17, FC02) |
| G decks (Very Hard) | **not yet**. Three blockers, below |

### G slot blockers (all three before any G CPU deck)
1. **CPU Stride (schedule B3, never done).** Neither the game's vintage AI nor our own Strides. The game HAS a
   Stride hook for CPUs: `FightLuaUpdate_Stride` + `StrideCost_Special` / `StrideStep_Special` in retail AI 0098
   (Chrono, D era; dump in output/retail_ai). Build our G Stride from it.
2. **vgsim's CPU player has no Stride decision either** (lua_ai.py has no stride handler: it takes the first legal
   move). Add it so G decks can be trained and tested the usual way.
3. **G zone in our deck tools**: add_cpu_anime.py etc. only take 50 cards. Recipes CAN hold G units (Chrono 247 =
   50 + 8 G units; the author's spec allows +16), so this is a tool change, not an engine one.
Open question: whether the CPU can G guard (circle 22). Check in vgsim + one in-game look by the user.

## 2. Era rule

| Slot | Era | Products |
|---|---|---|
| Easy | Classic (anime Season 1) | BT01-BT04, TD01-TD04, EB01-EB02 |
| Normal | Limit Break / Break Ride (Seasons 2-3) | BT05-BT12, TD05-TD12, EB03-EB10 |
| Hard | Legion (+ Яeverse) (Seasons 3-4) | BT13-BT17, TD13-TD17, EB11-EB12, FC02 |
| Very Hard | G | G sets |

**Deck rule (user 2026-11-19: "real Clans ... lists from online, games, videos, winning decks as long as there best
possable for them"):** every slot is a real, single-clan deck of a clan the fighter plays (anime clans line in the
reference). The anime deck picks the ARCHETYPE when there is one; otherwise the clan's strongest archetype of that era.
The LIST is the strongest real one found, any source: tournament winners (en.cf-vanguard.com deck recipes, VGCS
reports) first, then the 3DS games, then video / online lists. Only cards printed by the end of the slot's era, so
Easy stays a classic-strength deck. Missing cards = nearest stand-in, noted in the deck header (as now).
Version 1 = the fighter's main clan. Version 2 = his second clan / Reverse self / other archetypes.
A slot stays **empty** only when the clan did not exist in that era: no classic deck for Aqua Force, Narukami,
Angel Feather, Gold Paladin, Genesis, Link Joker, Neo Nectar; no Legion deck for Oracle Think Tank, Dark Irregulars,
Bermuda Triangle (none printed BT13-BT17); Gear Chronicle exists only in G.

Status key: **now** = buildable with installed cards; **built** = CPU deck exists already;
**G now** = G sets installed, needs the 3 blockers; **G-XXX** = waits for that set (see section 4).

## 3. Fighters

| Fighter | Version | Easy (classic) | Normal (LB / BR) | Hard (Legion) | G, early option (the target pick is in 3b) |
|---|---|---|---|---|---|
| Kai 49 | 1 Kagero | Dragonic Overlord (S1) now | Vermillion "THE BLOOD" **built 691** | Perdition: Overlord the Great (BT17) now | Overlord "The X" (G-BT01) G now |
| | 2 = Reverse Kai 61 | Eradicator Vowing Sword (S3) now | Chaos Breaker **built 290** | Overlord "The Яe-birth" (BT15) now | Overlord "The Legend" (G-LD02) |
| Ren 50 | 1 Shadow Paladin | Phantom Blaster Dragon (S1) now | Mordred + Raging Form **built 170** | Phantom Blaster "Abyss" (EB11) now | Blaster Dark "Diablo" (G-LD01) |
| | 2 | Top Idol, Flores (borrowed Bermuda, S1) now | Spectral Duke Dragon (Gold Paladin, S2) now | Mordred + Dragruler Phantom (BT15) now | - |
| Misaki 57 | 1 Oracle | Tsukuyomi **built 173** | Goddess of the Sun, Amaterasu (S2) now | Yggdrasil **built 296** | Tsukuyomi + Susanoo (G-BT01) G now |
| | 2 Genesis | Scarlet Witch CoCo (S1-2) now | Artemis / Iwanagahime (S3) now | Minerva **built 292** | Angelica + Iouun (G-BT14) |
| Kamui 65 | 1 Nova Grappler | Asura Kaiser (S1) now | Perfect Raizer / Azure Dragon (S2) now | Mega-flare (BT17) now | Victor + Muscle Shriek (G-BT01) G now |
| | 2 (Reverse skin 151) | - | Ethics Buster (S3) now | Ethics Buster "Яeverse" (BT15) now | Exxcessive Battler Victor (G-BT10) |
| Leon 69 | 1 Aqua Force | - (no classic Aqua Force) | Maelstrom **built 720** | Tetra-drive **built 721** | Anger-boil Dragon (G-CB02) |
| | 2 = Reverse Leon 95 | - | - | Maelstrom "Яeverse" (BT15) now | - |
| Aichi 48 | 1 Royal Paladin | Blaster Blade / Alfred (S1) now | Liberator Gancelot (S3) now | Seekers: Thing Saver (BT16) now | Blaster Blade Exceed (G-LD03) |
| | 2 other clans | Phantom Blaster Dragon (S1 Shadow Paladin) now | Platina Ezel / Garmore (S2 Gold Paladin) now | Link Joker: Blaster Joker / Imaginary Plane (BT17) now | - |
| Chrono 47 | 1 Gear (G only: the clan starts in G) | G-TD01 Chronojet trial (S1) G now | Chronojet + Elul (G-BT01) G now | Chronojet + Dimension Expulsion Colossus (G-BT02) G now | Chronojet + Gear Eagle (G-FC02) |
| | 2 | Square-one Dragon (G-BT07) | Kug-Bau (G-BT05) | Chronojet Dragon G (G-TD09) | - |
| Asaka 67 | 1 Pale Moon | Nightmare Doll Alice (S1) now | Luquier (S2) now | Luquier "Яeverse" (BT14) now | Catherine (G-BT05) |
| Kyou 68 | 1 Spike / Megacolony | Dudley Emperor (Spike) now | Master Beetle (Megacolony, EB03) now | - | Rising Nova (G-TCB01) |
| | 2 | Seifried / Juggernaut (S1) now | Bad End Dragger (BT10) now | - | - |
| Katsumi 63 | 1 Kagero / Spike | Spike Brothers classic (his later clan) now | Kagero Dauntless Drive / the End (S3) now | Spike Brothers Legion era (BT13-BT17) now | Dudley Lucifer (FC02) + Spike G units (G-FC01 / G-TCB01) |
| Nagisa 71 | 1 Nova Grappler | Mr. Invincible (S1) now | Death Army Cosmo Lord (EB04) now | Ethics Buster "Яeverse" (BT15) now | Victor (G-BT01) G now |
| Taishi 73 | 1 Kagero | Overlord / Garnet Dragon Flash (S1) now | Blockade / Blockade Inferno (BT11) now | Dauntless "Яeverse" (BT14) now | Blockade Inferno + Kagero G units (G-BT01) G now |
| Ibuki 74 | 1 Link Joker | Kagero classic (his G S1 clan) now | Link Joker Infinite Zero (BT11-BT12) now | Movie Deletors: Oksizz / Zaele (BT16) now | Alter Ego Messiah (G-TD05) G now |
| | 2 | - | - | - | Lady Gunner (G-BT03) / Greion (G-CMB01) / Perdition Break Down (Kagero) |
| Naoki 75 | 1 Narukami | - (no classic Narukami) | Vowing Sword / Ignition (BT10 / BT14) now | Big Bang Knuckle (BT16) now | Angercharge Dragon (G-BT05) |
| | 2 = Reverse Naoki 98 | - | - | Vowing Saber "Яeverse" (BT15) now | - |
| Shingo 76 | 1 Murakumo | Murakumo classic (Mandala Lord line) now | Magatsu Storm (BT09) now | Kagura Bloome / Hyakki Vogue "Яeverse" (BT14) now | Magatsu Storm + Murakumo G units (G-BT03 / G-FC01) |
| Kenji 72 | 1 Dimension Police | Daiyusha / Enigman Storm (S1) now | Great Daiyusha (S2) now | Great Daikaiser (FC02) now | best Dimension Police G (G-EB01 Cosmic Roar) G now |
| | 2 | Enigman Storm only (S1) now | "Яeverse" Daiyusha (S3) now | - | - |
| Tetsu 66 | 1 Dark Irregulars | Amon / Edel Rose (S1) now | Dark Lord of Abyss (S2) now | Amon "Яeverse" (BT14) now (no Legion DI was printed) | best Dark Irregulars G (G-BT03) |
| Gouki 70 | 1 Granblue | Basskirk / Spirit Exceed (S1) now | Cocytus (BT06) now | Cocytus "Яeverse" (BT13) / Nightrose Legion era now | best Granblue G (G-FC01, then G-BT06 + G-TD08 being built) |
| Kourin 81 | 1 Royal Paladin / Angel Feather | Gancelot / Stardrive (S1) now | Ergodiel (S2 Angel Feather) now | Garnet Star Dragon, Link Joker (BT17) now | best Royal Paladin G (G-TD02 / G-BT01) G now |
| | 2 = Reverse Kourin 112 | - | Jewel Knights Salome (BT10) now | Ashlei "Яeverse" (BT15) now | - |
| Suiko 82 | 1 Angel Feather | - (no classic Angel Feather) | Shamsiel / Calamity Flame (S2) now | Ramiel / Assault Hospice (S3) now | best Angel Feather G (G-BT04) |
| Rekka 83 | 1 Angel Feather | - (no classic Angel Feather) | Kiriel / Metatron (S2) now | Ramiel (S3) now | another Angel Feather G archetype (G-BT04 / G-FC01) |
| | 2 = Reverse Rekka 99 | - | - | Ramiel "Яeverse" (BT15) now | - |
| Emi 84 | 1 Bermuda | Top Idol Pacifica (S1) now | PR♥ISM Labrador (S3, EB) now | - (no Legion Bermuda printed) | Planet Idol Pacifica + Bermuda G units (G-CB01; the vintage Pacifica printing: **check**) |
| Takuto 153 | 1 Gold Paladin | - (no classic Gold Paladin) | Garmore (S2) now | Blond Ezel / Grand Ezel Scissors (BT15) now | best Gold Paladin G (G-BT03) |
| | 2 = Reverse Takuto 115 | - | Link Joker LB era (BT11-BT12) now | "Omega" Glendios (BT15) now | best Link Joker G (G-TD05 / G-BT03) G now |
| Chris Lo 120 | 1 Great Nature | - (one classic Great Nature grade 3: too thin) | Leo-pald / Polaris (S2) now | Chatnoir (BT13) now | Chatnoir + Great Nature G units (G-BT02) G now |
| Maki 79 | 1 Neo Nectar | - (no classic Neo Nectar) | Deep Green Lord / Wisteria now | Venus Trap "Яeverse" (BT14) / Musketeers now | best Neo Nectar G (G-TD03 / G-BT02) G now |
| Mamoru 85 | 1 Kagero | Kagero classic, a different archetype than Kai's now | Kagero LB era now | Kagero Legion (Blademaster line, BT15-BT17) now | Dragonic Blademaster (G-BT01) G now; Heroic Saga (G-BT03); Sutherland (G-BT07) |
| Kazumi 86 | 1 Nubatama | - (one classic Nubatama grade 3) | Nubatama LB era (Shiranui line, BT/EB) **check** | Nubatama Legion era now | Shiranui / Kegareshinmyo (G-TCB01) |

Counts: about 70 classic / LB / Legion decks buildable **now** (7 already built), about 14 G decks buildable once
the blockers are done (sets already installed), the rest wait for sets.

## 3b. Very Hard: the best G deck from the WHOLE G era (planning, user 2026-11-19: "u can use stuff we dont have yet")

Card names and products from F:\DD2 Super Mod Data\sets\2_G_era (all 56 G products). Version 2 gets a second G line where the
fighter has one. Lists = the strongest real ones (BCS / regional winners first). "C2.x" etc. = position in the G schedule.

| Fighter | Version 1 Very Hard | Products | Version 2 Very Hard | Products |
|---|---|---|---|---|
| Kai 49 | Overlord "The Destiny" + "The Purge" (Ultimate Stride) | G-BT13 (C3.11) | Reverse Kai: Overlord "The Legend" + "the Ace" | G-LD02 (C2.4), G-FC01 |
| Ren 50 | Blaster Dark "Diablo" / Phantom Blaster "Diablo" | G-LD01 | Revenger Phantom Blaster "Abyss" G line | G-BT06 (C2.3) |
| Misaki 57 | Oracle: Tsukuyomi + Susanoo + Moon Deity Tsukuyomi | G-BT01, G-FC01 | Genesis: Angelica + Iouun + Ultimate Regalia Minerva | G-BT14 (C4.3) |
| Chrono 47 | Chronojet Dragon Z | G-BT14 (C4.3) | Chronojet Dragon G | G-TD09 (C2.10) |
| Kamui 65 | Exxcessive Battler Victor + Winning Champ Victor | G-BT10 (C3.4), G-EB03 (C4.2) | Ethics Buster Catastrophe | G-FC02 |
| Nagisa 71 | Vollmond Blaukluger (her G NEXT deck) | G-BT10 (C3.4) | Meteokaiser Victor | G-BT06 (C2.3) |
| Leon 69 | Lordly / Engulf Maelstrom + Admiral Maelstrom | G-BT13 (C3.11), G-FC01 | Anger-boil Dragon (his anime G deck) | G-CB02 |
| Aichi 48 | Blaster Blade Exceed + Gancelot Peace Saver | G-LD03 (C3.5), G-BT11 (C3.8) | - | |
| Asaka 67 | Venus Luquier / Mystique Luquier | G-CHB03 (C3.5), G-FC01 | Nightmare Doll Catherine (anime G deck) | G-BT05 |
| Kyou 68 | Rising Nova (anime G deck) | G-TCB01, G-BT09 (C2.11) | - | |
| Katsumi 63 | Dudley Caligula / Dudley Geronimo | G-BT09 (C2.11), G-BT13 | - | |
| Taishi 73 | Blockade Inferno + Blockade Ganga | G-BT10 (C3.4) | - | |
| Ibuki 74 | Alter Ego Messiah + Genesis Dragon Messiahs (Harmonics Neo) | G-TD05, G-CB06 (C3.10) | Ideal Ego Messiah | G-EB03 (C4.2) |
| Naoki 75 | Dragonic Descendant "Zillion" / "Sigma" | G-BT09 (C2.11), G-BT12 (C3.9) | Reverse Naoki: Big Bang Knuckle Turbo | G-FC01 |
| Shingo 76 | Hyakki Zora + Hyakki Vogue Nayuta | G-BT10 (C3.4), G-FC02 | Magatsu Typhoon | G-BT03 |
| Kenji 72 | Legendary Dimensional Robo, Daikaiser Leon | G-FC02, G-CHB02 (C3.3) | - | |
| Tetsu 66 | Amon line: Agares / Forneus | G-BT11 (C3.8) | - | |
| Gouki 70 | Cocytus Negative | G-FC01 | - | |
| Takuto 153 | Garmore Excel / Mithril Ezel | G-BT13, G-FC01 | Reverse Takuto: "Omega Loop" / "Omega Fall" Glendios | G-FC01, G-CB06 (C3.10) |
| Chris Lo 120 | Meilleur Chatnoir + Leo-pald Chaser | G-EB02 (C4.1), G-FC01 | - | |
| Emi 84 | Eternal Idol / Twinkle Happiness Pacifica | G-CB05 (C3.7) | - | |
| Mamoru 85 | Dragonic Blademaster "Taiten" / "Kouen" | G-BT07 (C2.6), G-BT11 | - | |
| Kazumi 86 | Shiranui "Mukuro" / "Rinne" / "Zanki" | G-BT12, G-BT14 | - | |
| Kourin 81 | Royal Paladin G, an archetype Aichi does not use (**check**) | | Link Joker G | G-TD05 + later |
| Suiko 82 / Rekka 83 | best Angel Feather G, two different archetypes (**check**) | G-BT04 + later | | |
| Maki 79 | best Neo Nectar G (**check**) | G-TD03 + later | | |

Engine parts these need beyond plain Stride (each set's new keywords, schedule part C): Ultimate Stride (G-BT13: Kai,
Leon, Takuto), Legion-era rules are already in. Check every product's new keywords before its deck is built.

## 4. G sets: who waits for what (early options; 3b adds G-BT06 ... G-BT14)

| G product | Status | Unlocks |
|---|---|---|
| G-TD01-05, G-BT01, G-BT02, G-EB01 | **installed** | Kai The X, Misaki Susanoo, Kamui / Nagisa Victor, Taishi, Chris, Ibuki Alter Ego, Mamoru Blademaster, Chrono x3, Kenji (DP, G-EB01), Kourin (RP, G-TD02), Maki (NN, G-TD03), Reverse Takuto (LJ, G-TD05) |
| G-LD01 The Dark "Ren Suzugamori" | built, test-ready | Ren Diablo |
| G-FC01 G Fighters Collection 2015 | built, test-ready | G units for EVERY clan (Spike, Murakumo, Bermuda, Granblue: Gouki ...) |
| G-BT03 Sovereign Star Dragon | built, test-ready | Shingo (Murakumo G), Ibuki Lady Gunner, Mamoru Heroic Saga, Tetsu (DI G), Takuto (GP G) |
| G-BT04 Soul Strike Against The Supreme | built, test-ready | Suiko / Rekka (Angel Feather G) |
| G-CB01 Academy of Divas | built, test-ready | Emi (Bermuda G) |
| G-CMB01 Vanguard and Deletor | built, test-ready | Ibuki Greion |
| G-CB02 Commander of the Incessant Waves | built, test-ready | Leon Anger-boil |
| G-BT05 Moonlit Dragonfang | built, test-ready | Asaka Catherine, Naoki Angercharge, Chrono Kug-Bau |
| G-FC02 G Fighters Collection 2015 Winter | built, test-ready | Chrono Gear Eagle |
| G-TCB01 The RECKLESS RAMPAGE | built, test-ready | Kyou Rising Nova, Kazumi Shiranui, Katsumi (Spike G) |
| G-LD02 The Overlord blaze "Toshiki Kai" | not built (C2.4) | Reverse Kai version: Overlord "The Legend" |
| G-BT07 Glorious Bravery of Radiant Sword | not built (C2.6) | Chrono Square-one, Mamoru Sutherland |
| G-TD09 True Zodiac Time Beasts | not built (C2.10) | Chrono Dragon G |
| G-BT10 Raging Clash of the Blade Fangs | not built (C3.4) | Kamui Exxcessive Victor (Nagisa Vollmond, NEXT) |
| G-LD03 The Blaster "Aichi Sendou" | not built (C3.5) | Aichi Blaster Blade Exceed |
| G-BT14 Divine Dragon Apocrypha | not built (C4.3) | Misaki Iouun |
| G-BT13 Ultimate Stride | not built (C3.11) | Kai "The Destiny" (later, needs its own engine part) |

## 5. Order of work

1. **Era decks, no G (start now).** For each fighter: real lists for the empty Easy / Normal / Hard slots
   (3DS game lists first, tournament lists of the same deck second, as before), version 2 rows through
   Updated_Fighters (versions.json), own AI per deck, vgsim learn + cross check vs the CPU decks, install in
   Tristen's pack first. Suggested batch order: Kai, Ren, Misaki (people know them), then Kamui, Aichi, Naoki,
   Chris, Ibuki, Asaka, Tetsu, Kenji, Gouki, then the rest.
2. **G groundwork (B3).** CPU Stride from retail 0098's hook, vgsim Stride decision, G zone in the deck tools,
   G guard check. Test on the "G now" decks: Kai The X, Misaki Susanoo, Kamui Victor, Chrono.
3. **G decks on installed sets.** The ~10 "G now" Very Hard slots.
4. **Install the test-ready G sets** (G-LD01, G-FC01, G-BT03, G-CB01, G-CMB01, G-CB02, G-BT05, G-FC02, G-TCB01;
   user's go-ahead), then their Very Hard decks (Ren, Leon, Asaka, Naoki, Shingo, Kyou, Kazumi, Katsumi, Emi, Ibuki 2).
5. **Later G sets** as the C2 / C3 / C4 schedule reaches them (Aichi G-LD03, Kai Legend G-LD02, Chrono G-BT07 /
   G-TD09, Kamui G-BT10, Misaki G-BT14).

## 6. Things to decide / check
- Several fighters share a clan (Kai / Taishi / Mamoru / Katsumi Kagero; Kamui / Nagisa Nova Grappler; Suiko / Rekka
  Angel Feather): give each a different archetype so no two CPUs play the same list.
- Story fighters (Yuki ... Roh, Taiji, Noi) are not in this plan: they have no anime decks. Same 4-era idea with
  their archetype (cpu_deck_ideas_20261118.md) if wanted.
- In Tristen's pack, Kai / Reverse Kai / Ren / Misaki use the AUTHOR's CPU rows (9170 / 9173 / 9292 / 9290 / 9691).
  Their new slots / versions reach his rows only through an upstream PR (user's OK), or as our own extra rows.
- Era edge cases: Bad End Dragger and Jewel Knight Salome are BT10 (LB era), so they sit in Normal of version 2.
- Emi's Planet Idol Pacifica: our pool only has the D-LBT04 (standard) printing; find its vintage G printing.
