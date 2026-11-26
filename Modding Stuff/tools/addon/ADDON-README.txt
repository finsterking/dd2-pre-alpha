VGDD2 Vintage add-on {version}  (for testers)
=============================================
An add-on to the VGDD2 Fan Mod by its original author: it adds the card sets, fighters and CPU opponents the author's
package does not have yet, so testers can play them before the author merges them. Made by Tristen. Not made or supported
by the original author: report add-on problems to Tristen, not to them.

Made for the author's package {author_version}.

WHAT IT ADDS ({total} cards)
{counts}
  Shop: booster packs BT15, FC02, BT16, EB10, EB11, EB12, BT17, G-BT01, DZ-TB01, DZ-TB03 and the trial decks TD14,
  TD16, TD17 and the G trial decks G-TD01, G-TD02, G-TD03.
{whats_new}
  NEW in 1.8.15 (for the author's DZ-BT12.1.6.1):
    - Stride onto a Legion vanguard: you choose which of the two is the heart; at the end of the turn both are a Legion
      vanguard again (engine vt49). Legion leaders of BT15-BT17, EB11, EB12, FC02, G-BT01, G-BT02, G-EB01 got the pick.
  NEW in 1.8.14 (for the author's DZ-BT12.1.6.1):
    - Sets: G-LD01 The Dark "Ren Suzugamori" (legend deck, shop deck after MT01), G-FC01 G Fighters Collection 2015 and
      G-BT03 Sovereign Star Dragon (shop packs G-FC01 and G-BT03); each is its own switch in Tester Switches.
    - Engine: the author's 10.6.152 + the add-on's parts (vt48): Time Leap-style bind and call back (G-FC01/008), "a face up
      damage card with your heart card's name" (G-FC01/009), "your rear-guard put into your deck by your card" (G-BT03/016).
      Window title "Tester add-on 1.8.14".
    - Known: Cray Elementals "of every clan" (G-FC01/049, 050, G-BT03/044, 104) count only as Cray Elemental in the Clan
      Fight deck check; G-FC01/005 Turbo is not "Big Bang Knuckle" for BT16/020's vanguard check.
  NEW in 1.8.13 (for the author's DZ-BT12.1.6.1):
    - Card fixes: Star-vader, Venom Dancer (BT17/007, S10) pays Counter Blast 1 as printed (it took 2); White Snake
      Witch, Mint (EB12/002, S02) and Purification Regalia, Pure Angel (EB12/022) give their power only while the
      ability says so; Phoeniciax (G-BT02/033) retires the called units at the end of the turn; Bigbelly (G-BT02/008,
      S07) draws only for attacks from its own column; 27 G cards show the [1/Turn] icon in their text.
    - CPU: Leon with two decks (Tetra-drive, Maelstrom) and trained AI tweaks for several CPU decks; Ren attacks with
      his rear-guards before a Raging Form vanguard (his AI no longer retires the units that had not attacked yet).
    - Engine: the author's 10.6.152 + the add-on's parts (vt47), window title "Tester add-on 1.8.13".
  NEW in 1.8.7 (for the author's DZ-BT12.1.3):
    - Fighter voices: the added fighters speak at the base game's loudness (they were much louder), and Emi Sendou has
      her Vanguard ZERO voice. Only the changed voice files are in the add-on; they go over the author's.
    - The window title shows the add-on version after the lobby tag, e.g. "(dd2fan.64) Tester add-on 1.8.7".
    - A game folder outside Steam's own folder (a copy on another drive, e.g. H:\...) gets steam_appid.txt next to
      VGDD2.exe: without it Steam closed that copy at start-up and started its own install (no add-on) instead. Steam
      still has to be running.
    - Buddyfight: Zagan's "next order costs gauge less" and "discard a card from hand to stay" (DZ-TB01 119 of 132 cards).
    - Engine 10.6.140+vt34.
  NEW in 1.8.6 (for the author's DZ-BT12.1.3):
    - The author's package now has Misaki Tokura 57, Reverse Kai 61, the EX fighters and their outfits, and the CPU
      opponents Chrono, Ren, Kai, Misaki and Reverse Kai: the add-on leaves all of those to the author. The EX FIGHTER
      PACK is not needed any more (install-addon.bat skips it if it is still in the folder).
    - The paralysis lightning is gone (it never showed properly); the author's Love and Berry H / D / F badges use
      those fight sheet places now.
    - Photon (BT17/L06) has the corrected card picture; DZ-TB03 Disaster Force has its HD pack and logo.
    - Engine 10.6.140+vt32 (the author's DZ-BT12.1.3 engine: save slots, Ranked disconnect fix, Aiden fix + the
      add-on's parts).
    - FIXED: "unknown card super:4554 in 'super:4554#1'" at card 3227 = the author's install.exe was run on a folder
      that has the add-on. Run install-addon.bat instead (see INSTALL); it works from where that stopped.
  NEW in 1.8.5:
    - Buddyfight (EXPERIMENTAL, never played on an add-on install yet): the Future Card Buddyfight collab sets DZ-TB01 and
      DZ-TB03 and their promos as nation 19 "Buddyfight" (new-deck page, its own flag). Packs DZ-TB01 / DZ-TB03 (300 VP,
      DZ-SS tab). A deck with a <Flag> card makes you a Buddyfighter: Gauge Zone, gauge, Call Cost, Buddy Call, Buddy Soul,
      Soulguard, Items, Link Attack. 116 of DZ-TB01's 132 cards work fully; Final Phase, the Flags' World lock and a few
      other lines are text only for now.
    - G-BT01 Generation Stride booster pack.
    - Engine 10.6.127+vt31 (the author's engine + the add-on's parts + Buddyfight).
  Fighters (navigators, deck Fighters): Misaki Tokura 57, Matt 58, Tristen 59, Hao 60, Reverse Kai 61, Harvey 62.
    NEW in 1.1.0: Matt, Tristen, Hao and Harvey. Reverse Kai moved from 58 to 61: a deck or navigator that used him on
    1.0.x now shows Matt; pick Reverse Kai again.
    FIXED in 1.1.1: their CPU FIGHT plates show the whole head (1.1.0 cut it off at the eyes).
    FIXED in 1.8.1: Fighter's Note crashed when the save's navigator was a fighter this game does not have (for example a
    save shared with another install that has more fighters); that fighter's picture is now Aichi's stand-in instead.
    NEW in 1.8.2: the separate EX FIGHTER PACK (47 more fighters: Vanguard EX 63-93, Reverse 94-99 / 110-117 / 151-152): see FIGHTER PACK.
    NEW in 1.8.3: fighter OUTFITS for fighter pack 1.1.0 (F7 / R1 switches a fighter to its Reverse look): see FIGHTER PACK.
  CPU fight list: everything this project has. Chrono Shindou, Matt, Tristen, Hao and Harvey (standard), Ren Suzugamori,
  Misaki Tokura, Reverse Kai and Harvey (vintage), the retail vintage opponents on our difficulty columns, and CPU
  VERSIONS: a fighter with more than one version (Yuki: ORIGINAL / UPDATED with her own AI; Kai / Reverse Kai) switches
  with F7, L1 / R1 or the VERSION button left of REPLAYS on the CPU FIGHT screen. The add-on's CPU AI also stops vintage
  CPUs from freezing on a stand trigger.
    NEW in 1.1.2: trained CPU AI for every CPU deck, standard and vintage (tested in our fight simulator): every CPU
    guards more sensibly, and several vintage decks boost and use their abilities better.
  NEW in 1.8.0 (for the author's DZ-BT12.0.0, lobby dd2fan.60):
    - DZ-BT12 is the AUTHOR'S now (233 cards, their numbers 18201+): the add-on's own DZ-BT12 (30101+) is gone, and so is
      its pack (the author's DZ-BT12 pack takes its place). Only the promo D-PR/1002 Festival Cannon Dragon, Dinofest stays
      in the add-on. DZ-BT12 cards you had from the add-on are not in your collection any more: take them out of your decks,
      then get the author's from their pack.
    - install-addon.bat / uninstall-addon.bat now look for every Dear Days 2 on this PC (Steam libraries and every drive)
      and ask which one to use; you can also type or paste another folder that has VGDD2.exe. A game set up with the Mod
      Loader is marked: do not install the add-on there.
    - Engine 10.6.115+vt25 (the author's DZ-BT12.0.0 engine + the add-on's parts).
  NEW in 1.7.2 (for the author's DZ-LBT02.3.1, lobby dd2fan.58): same cards as 1.7.1.
    - G trial decks (G-TD01-03): a bought G-TD deck now comes with its G units in the G deck (before, you had to add them
      in the deck editor). Decks bought before this update are not changed. Vintage CPU decks keep their G units too.
    - Deck editor: adding a 5th copy of a vintage G unit just beeps, like any card at its limit (it showed the
      "ride deck combination" message).
    - G-TD01/001 Interdimensional Dragon, Mystery-flare Dragon: its "you get an additional turn" ability works now
      (reveal four, four different grades, Counter Blast 4); before it was text only.
    - Engine 10.6.101+vt23 (+ the extra-turn action).
  NEW in 1.7.1 (for the author's DZ-LBT02.3.1, lobby dd2fan.58): same cards as 1.7.0.
    - Engine 10.6.101+vt22: the author's 3.1 engine (ROOM SETTINGS, the main menu REPLAY row, story replays, Fern and
      Mushiking fixes) + the add-on's parts. Install the author's 3.1 first, then this add-on.
    - CPU AI: the CPUs now call their grade 3 units to rear-guard circles when it helps (they never did before).
  NEW in 1.7.0 (for the author's DZ-LBT02.3.0, lobby dd2fan.57):
    - BT14, EB06 and EB09 are the author's own sets now (3.0): the add-on no longer adds them. Its own versions of eight
      BT14 "Reverse" cards (Ashlei, Dauntless Dominate Dragon, Hyakki Vogue, Maiden of Venus Trap, with their SP prints)
      replace the author's, only to add the hidden "also Link Joker" rows that BT15 / FC02 cards look for.
    - The author's collab sets (Mushiking, Quintessential Quintuplets, Love and Berry) took card numbers 18001-18141, so
      the add-on's FC02 and DZ-BT12 cards MOVED to 30001-30610 (ADDON-CARDS.txt). FC02 / DZ-BT12 cards you owned on
      1.6.x and decks with them are NOT converted: those cards show as the author's collab cards or as empty slots. Remove
      FC02 / DZ-BT12 cards from your decks BEFORE you update, or rebuild those decks after it, and buy the packs again.
    - The author's own 3.0 fixes of Gadriel (our version), Chaos Breaker Dragon and Palladium are used.
    - Engine 10.6.96+vt21: the author's 3.0 engine (collab cards) + the add-on's parts; Venus Luquier's "total grade" choice
      moved to a new number (the collabs took the old one).
  NEW in 1.6.6 (for the author's DZ-LBT02.2.1 / 2.2.2, lobby dd2fan.56; 1.6.5 was never shared, so this lists both):
    - FIRST INSTALL: use the author's DZ-LBT02.2.2 (2.2.1's installer stopped at its fan AI on a fresh folder). 2.2.1 and
      2.2.2 have the same cards, engine and lobby: a folder already on 2.2.1 is fine.
    - FAN AI versions (experimental): Chrono Shindou, Ren Suzugamori, Misaki Tokura (all three decks), Matt, Tristen, Hao
      and Harvey (standard and vintage) get a second version "FAN AI" (F7, L1 / R1 or the VERSION button on CPU FIGHT):
      the same decks played by the author's new fan CPU AI on top of our trained AI. The first version stays our trained
      AI. Please tell Tristen how the FAN AI versions play (they were never played by anyone yet).
    - The author's own 2.2.1 fixes of Emergency Celestial, Danielle (both turns, face up only), Honorary Professor,
      Chatnoir and Beast Deity, Riot Horn are used now (the add-on's own versions of those three left).
    - FIXED (tester report): Bluish Flame Liberator, Prominence Core's AUTO ability (+3000 / +1 critical when a unit with the
      name of a unit on your VC is called from the deck) never triggered; the same fault in Brawler, Wild Rush Dragon,
      Blue Storm Marine General, Zaharias (BT16) and Machining Tarantula mk II (FC02 promo): their "drive check reveals
      a card with the same name as a unit on your VC" now works.
    - FIXED (tester report): Puncture Celestial, Gadriel (BT13/048) never returned a damage card to the deck at the end of
      the turn it was used. It no longer hangs that return on the card itself, so it also works if Gadriel left the soul
      later that turn, and two Gadriels used in one turn return two cards (add-on engine 10.6.94+vt19).
    - FIXED: Shura Stealth Dragon, Kabukicongo returns the bound cards at the end of turn only with three or more bound
      (official Q485); Brawler, Igo (official Q776); deleting an already deleted vanguard does nothing
      (Q857 / Q880); Blaster Joker's Legion break plays the retire animation (new, please check); Energy Seeker, Maddan counts each of your
      units incl. the vanguard and its Legion mate; cost icons in 45 ability texts; more abilities that were close but not
      exact now play as printed (our APPROX audit); three card-text fixes (BT15/001 + S01, BT17/052, EB08/027).
    - Engine: our BT17 / front-row markers moved to new numbers (the author's 2.2.1 engine took the old ones).
    - NEW (experimental): G units in vintage and the first G trial decks, G-TD01 Awakening of the Interdimensional Dragon
      (Gear Chronicle), G-TD02 Divine Swordsman of the Shiny Star (Royal Paladin) and G-TD03 Flower Maiden of Purity
      (Neo Nectar), each 50 cards + 2 G units, in the shop's trial decks. Vintage decks get a G DECK tab in the deck
      editor (no ride deck needed), you can Stride in vintage fights, and you can call G guardians: press G or click the
      G GUARD button when you are asked to guard. The CPU does not Stride yet. Never played in the game yet (only in
      our fight simulator): please tell Tristen what works and what does not.
    - NEW setting: Options > FIGHT > Vintage Rules, OLD (the default: vintage plays as it always did) or NEW (today's
      official rules for vintage fights): any grade can guard, triggers work without a unit of their clan, and the
      rock-paper-scissors winner chooses to go first or second (a CPU winner still just goes first). Standard fights
      never change. Room Fights use the HOST's setting; Free and Rank Fights always play OLD; replays play back with the
      rules they were recorded with. Everyone in a room with NEW must have this add-on (engine 10.6.94+vt20), or the
      fight goes out of sync. Not played by anyone yet: please tell Tristen how it works.
  NEW in 1.6.2: eleven DZ-BT12 abilities that did nothing now work: Knight of Sustenance, Aiden; Deeplands,
    Reguregnus (rides a different Reguregnus from the drop; the trigger power / critical are not carried over);
    Deeplands, Reguregnus Athanasios; Knight of Sword Force, Caerdif; Divine Sister, Crostata; Valgrowth of Expansive
    Summer; Water Slash Nebula Knight, Kanacus; Liegaon; Brisk Mustelid; Call of Deep Lands; Altruism Eagle.
    Dragontree Wretch, Eleme Daat's drop ability still does nothing.
  NEW in 1.6.1: Cruel Dragon (EB09) rides with the game's own ride-from-hand pattern. How it works: FIRST use its
    ability from your hand (reveal it, rest your vanguard), THEN retire an opponent's rear-guard with an effect in that
    same main phase: Cruel Dragon rides. Retiring first and revealing after does not ride. Also: Phoenixraizer
    Drill-wing only stands rear-guards with a unit behind them, Impassive Brave Shooter (DZ-BT12) needs the fourth battle,
    17 FC02 promo faces replaced with newer images.
  NEW in 1.6.0 (for the author's DZ-LBT02.2.0):
    - BT17 Blazing Perdition (with the SP and LR prints) and the trial deck TD17 Will of the Locked Dragon (Link
      Joker), vintage. Engine: "opponent's rear-guard in the same column", chosen cards stay locked (Osmium, Volt Line,
      Bravefang), Vortex Dragonewt's nullified damage check, Blaster Joker (the opponent's Legion mate leaves at the
      end of that turn, not at once), "during your battle phase", and the units that turn Limit Break 4 on at three or
      less damage (BT16 and BT17).
    - EB11 Requiem at Dusk (Shadow Paladin) and EB12 Waltz of the Goddess (Genesis), vintage.
    New and not yet played by anyone: please report what does not work.
    - FIXED: a deleted vanguard (Link Joker delete, BT16) is face down but you can now look at it, like a locked card.
  NEW in 1.5.0 (for the author's DZ-LBT02.2.0): no new cards. BT13 and TD13 are part of the author's package now, so
    they left the add-on (same cards, same decks keep working; the BT13 pack is the author's tile). Our packs moved
    one tile down the list. The author's new things come from their package: EXTREME format, Options > FIGHT Foiling /
    Fight Music (Dear Days 1), sharper card pictures, HIDE RESULTS after a fight, the REPLAYS button in the top bar
    (our VERSION button sits left of it).
  FIXED in 1.4.1: install-addon.bat no longer needs Python installed (it runs install-addon.exe, which carries its own).
    Also new in 1.4.1: sharp English faces for 21 FC02 / Legion Campaign / Limit Break promos (PR/0086EN-0128EN, PR/0130-0144).
  NEW in 1.4.0 (for the author's DZ-LBT02.1.2):
    - BT16 Legion of Dragons & Blades (with the SP and LR prints) and the trial deck TD16 Divine Judgment of the Bluish
      Flames (Gold Paladin), vintage. Link Joker's delete: the opponent's vanguard turns face down, has 0 power, loses its
      abilities (ACT too) and turns face up at the end of its owner's turn.
    - EB10 Divas Duet (vintage Bermuda Triangle), both prints of every card: B and W share one 4-copy limit.
  NEW in 1.3.3 (for the author's DZ-LBT02.1.2): no new cards. The add-on now runs on the author's 1.1.2 engine: their
    Crowind fix (each bound card counts with the grade it had on the field) and the room join sounds.
  NEW in 1.3.2: the last Legion Campaign abilities that were text only now work: Tester Fox (PR/0140), Ohirume's declaration
    (PR/0142), Ezzell's grade 2 / 1 / 0 call and "cannot be boosted" (PR/0144), Mandoracongo's binding (PR/0161), Daranicongo's
    bind-zone clear (PR/0162), True Great Daikaiser's guardian retire (PR/0163) and Astaroth's critical per ten soul (PR/0164).
    FC02/026 Minette's end-of-turn draw and retire now hits the chosen rear-guard.
  NEW in 1.3.1:
    - Every card added in 1.3.0 now has working abilities: Izaya, Venus Trap Muse, Costume Idol Alk (rides from the hand as rest)
      and Planet Idol Pacifica (its ride bonus, the ability it gives your vanguard and its soul ability). Julia calls as many Jewel
      Knights as her critical, Gelee draws for her Legion mate too, Coral's Aurora Star bonus works on both turns, and Gust Blaster
      counts every Blaster card in the soul.
    - Sharp English card faces for all Legion Campaign and Legion pair promos (they were blurry or Japanese); the Japanese faces
      keep the Japanese printings.
    - Paralysis lightning: brighter bolts that show on any card art, and also on units that are standing when they are made
      unable to stand (Machining Papilio and similar).
  NEW in 1.3.0 (for the author's DZ-LBT02.1.0): FC02 grows to 90 cards, all in the FC02 shop pack:
    - The Lock Break Campaign promos (PR/0102EN-0107EN): Brightness Dragon, Bernardo, Justitia, Georgette, Gravity Bolt Dragon and
      Metamorfox. Their "choose one of your locked cards, and unlock it" abilities work. Their codes end in EN because the game already
      has Japanese promos under PR/0102 and so on.
    - The Legion pairs PR/0146-0149 (Hadar / Izaya, Gelee / Pudding), PR/0166-0167 (Yvain / Swordmy), PR/0211 + 0217 (Madre / Dios)
      and the Bermuda Triangle supports PR/0218 (Lorens) and PR/0219 (Urmia).
    - The Limit Break 4 vanguard promos PR/0086EN, 0089EN, 0098EN, 0101EN, 0108EN, 0109EN, 0115EN-0117EN, 0119EN, 0121EN, 0122EN,
      0124EN, 0126EN-0128EN.
  NEW in 1.2.0 (for the author's DZ-LBT02.1.0):
    - FC02 "Fighters Collection 2014": 58 cards = 28 vintage cards of 22 clans (mostly Limit Break 4 vanguards), 8 SP prints,
      and the 21 Legion Campaign promos (PR/0130-0144 and 0159-0164, the Legion leader / mate pairs), all in the FC02 shop pack
      (Extra Booster tab). Their Japanese faces are the Japanese cards' where a scan exists; PR/0159-0162 have only a small
      English picture.
    - Edict Star-vader, Halcion (FC02/018) now works: every unit with "Я" in its name (BT12-BT15) gets Boost, Intercept, the
      5000 Shield on guarding and is also a Link Joker. Kasumi Rogue (FC02/013) reacts to ANY unit you guard with from your
      hand (new engine event 910). Weathercloth (FC02/010) makes your opponent look at four cards and call two grade 2 units.
    - Paralysis lightning: a unit that cannot stand next turn (Megacolony, Link Joker...) shows yellow lightning (the Cardfight!!
      Vanguard ZERO effect). Display only: it cannot desync online.
    - The shop no longer crashes with many extra packs (the game's pack list held only 64 packs).
  NEW in 1.1.3 (for the author's DZ-LBT02.1.0): install-addon.bat UPDATES IN PLACE when the add-on is already installed:
    the card pictures and fighter files already in the game are kept and only the tables are rebuilt, so an update
    takes minutes instead of the full build (which renders and writes every card picture again, 30-60 minutes on
    many PCs). A first install, new cards or cards gone from the package still do the full build. install-addon-full.bat
    forces the full build (the author's way: the mod pack is deleted and everything is built again from the unmodded
    game files; an in-place update lets that pack grow a little with every run).
    The author's own DZ-LBT02.1.0 fixes (Hop Lop Heart, Schenheit Rotovisor, Kaisergrader / Dailander) and the new
    STANDARD (SNEAK PREVIEW) room type come from their package.
  Engine: the author's engine plus what these cards, fighters and CPU versions need (unlock targets for Chaos Breaker /
  Palladium, Nouvelle Vague, Blast Bulk Dragon, Cruel Dragon, vintage Legion for TD14, Omega Glendios' "cannot be
  unlocked" and "you win the game", Cold Death Dragon's face-down lock, Rubidium's attack redirect, Stealth Dragon,
  Kokujyo's "opponent's card put into the bind zone" and Sunlight Goddess, Yatagarasu's once per battle, "another of
  your units" / "your card from the soul" triggers for Dolgal Liberator, Upright Lion and the Myth Guards, "different card
  names" counts, Master Wisteria's "each chosen card's name", Venus Luquier's "total grade 6 or less", fighters 58-62).
  FIXED in 1.1.2:
    - BT13 Star-vader, Chaos Breaker Dragon and Prison Gate Star-vader, Palladium: you now CHOOSE which unlocked unit to
      retire (Chaos Breaker) or lock again (Palladium) when several unlock at once;
    - BT13 Colony Maker, Devastation Star-vader, Tungsten and Star-vader, Chaos Beat Dragon: "your opponent has a locked
      card" looked at YOUR locked cards; Emergency Celestial, Danielle could call itself;
    - BT14 Grand Ezel Scissors unlocks all your locked cards (no choice); Maiden of Cherry Stone's cost; Sanctuary of
      Light, Little Storm checks the riding unit is a Royal Paladin; Scarlet Lion Cub, Caria only with your Ezel vanguard
      in the battle; Stealth Beast, Deathly Dagger's +3000 only with another unit of the boosted unit's name; Deep Green
      Lord, Master Wisteria finds a card for EACH chosen rear-guard's name (it only ever found the second one);
    - BT15 Liberator, Monarch Sanctuary Alfred also handles your locked cards; Starry Skies Liberator, Guinevere counts
      five rear-guards; Star-vader, Ruin Magician, Planet Collapse Star-vader, Erbium and Engraving Star-vader,
      Praseodymium count DIFFERENT names, up to five; Yearning Liberator, Arum's search; Venus Luquier's call of total
      grade 6 or less from the soul now works in the add-on (its engine part was missing);
    - EB06 PR♥ISM-Smile, Coro triggers on any return of your other rear-guard to hand; EB09 Dragonic Nouvelle Vague's
      power only when attacking the vanguard; Nouvellecritic Dragon really reveals its card.
  FIXED in 1.1.1 (they now play as printed): BT13 Stealth Dragon, Kokujyo and Earnest Star-vader, Selenium; BT14 Salvation
  Lion, Grand Ezel Scissors (unlocks only your own cards) and Sunlight Goddess, Yatagarasu (one guardian per battle);
  BT15 Star-vader, Freezeray Dragon; BT14 Myth Guard, Denebola and Myth Guard, Achernar (never triggered), Dolgal
  Liberator (no longer triggers off its own hit); BT15 Silver Thorn, Upright Lion (no longer triggers off itself).
  The BT13 / BT14 / BT15 pack descriptions are the game-style ones again.
  Card-text icons: the vintage Legion seals (Legion 20000 / 21000 / 22000 / 23000 / 26000) after the author's own icons.
  Two rules fixes that ALSO change how some of the author's / retail cards play (see ONLINE):
    - a unit called from among looked-at cards counts as "placed on RC from your deck" (BT15 Physical Force Liberator,
      Zorron triggers off Gancelot Zenith / Alfred);
    - Lord sees every clan a unit has ("is also a <<clan>>" / "becomes <<clan>>"): Omega Glendios' Reverse units attack.
  Our fixes to 8 of the author's own cards (the add-on builds these instead of theirs; same card ids):
    - BT12 "Reverse" units Amon, Vowing Saber Dragon, Luquier (+ their SP printings): they become Link Joker under Omega
      Glendios / Reverse Cradle, like the add-on's BT13 / BT14 / BT15 "Reverse" units;
    - D-PR/1441 and D-PR/1442 Dimensional Robo, Daicrawler.
  Shop texts: our packs and trial decks are described like the game's own ("Included card examples: ...").
  Disk: the install joins the fighters into one file of about 1.5 GB (data/addon/chars), next to the author's.

INSTALL
  1. Download the author's package {author_version} and extract it (do not install it yet, or install it: both work).
  2. Extract this add-on's zip INTO that same folder (next to install.exe). It only adds files (data/addon/, source/
     addon_install.py, the .bat files below); nothing of the author's is overwritten.
  3. Close the game. Double-click install-addon.bat. No Python needed (install-addon.exe carries its own, since 1.4.1).
     ALWAYS install-addon.bat, NEVER the author's install.exe / install-with-python.bat in a folder with the add-on:
     theirs cannot build the add-on's G-BT01 and Buddyfight cards and stops with "unknown card super:...".
     It lists every Dear Days 2 it finds on this PC: type the number of the one to install into (or paste a folder).
     It merges the add-on into the package and then runs the author's own installer, which builds every card
     (a first install renders every card picture: 30-60 minutes on many PCs; a later install-addon.bat over it
     updates in place in minutes) and prints the Mod fingerprint. It also writes vgdd2_cpu_versions.tsv next to VGDD2.exe.
  Uninstall: uninstall-addon.bat puts the author's package back alone (it removes everything, then reinstalls theirs).
  A new author version: extract it over the folder, then run install-addon.bat of the matching add-on version.
  Coming from add-on 1.8.0 / 1.8.1: extract the author's DZ-BT12.0.1 update over the folder, then the small 1.8.x-to-1.8.2
  update zip, then run install-addon.bat.
  Coming from add-on 1.7.x: extract the author's DZ-BT12.0.0 over the folder, then this zip (or the 1.7.3-to-1.8.0 update),
  then run install-addon.bat (NOT the author's install.exe: over a 1.7.x install it stops with "DZ-BT12/001 already exists
  with id 30101"; if you already saw that, install-addon.bat still works). The DZ-BT12 numbers changed, so this is a full
  build (30-60 minutes).
  Coming from add-on 1.6.x: extract the author's DZ-LBT02.3.0 over the folder, then this zip, then run install-addon.bat
  (NOT the author's install.exe: over a 1.6.x install it stops with "id 18001 already belongs to FC02/001"; if you already
  saw that, install-addon.bat still works). The add-on's card numbers changed, so this is a full build (30-60 minutes).
  Coming from add-on 1.3.x: extract the author's DZ-LBT02.1.2 update over the folder first, then the small add-on update
  zip for your version and run install-addon.bat: it updates in place.
  Coming from add-on 1.1.2 or 1.1.3: extract the author's DZ-LBT02.1.0 update over the folder first (1.1.3: already there), then
  the small add-on update zip for your version (it has the new engine and installer) and run install-addon.bat: it updates in place.
  Coming from add-on 1.1.0 or 1.1.1: the same, with the update zip for your version.
  Coming from add-on 1.0.x: use this full zip (the author's packs moved: DZ-LBT02 took tile 64, so ours moved up by one).

FIGHTER PACK (optional, add-on 1.8.2 or newer)
  VGDD2-Fighter-Pack-<version>.zip adds 46 fighters (47 in pack 1.0.0): the Vanguard EX characters (63-93) and Reverse versions (94-99,
  110-117, 151; 1.0.0 also 152), as navigators and deck Fighters, with voices where the games had them. Extract it INTO this same folder (it adds
  data/addon/fighter_pack/), then run install-addon.bat again. Install it once: add-on updates keep it.
  Disk: about 6 GB in the pack folder, plus as much again while the install joins it with the other fighters. The first
  install with the pack takes longer (the fighters' files are written into the game).
  Outfits (pack 1.1.0 with add-on 1.8.3+): Tetsu, Asaka, Leon, Gouki, Taishi, Naoki, Shingo, Kourin, Suiko, Rekka, Kamui,
  Kenji and Kai wear their Reverse look as a second outfit, with its own voice lines. On Fighter's Note >
  NAVIGATOR CHANGE or the deck's CHANGE ACCESSORIES > Fighter, put the cursor on the fighter and press F7 or R1 (L1 = back).
  The choice is kept in vgdd2_skins.txt next to VGDD2.exe. Those Reverse fighters are no longer on the lists themselves.
  Add-on 1.8.2 refuses pack 1.1.0 (update the add-on first).
  Notes: they are plain fighters (no CPU decks). Against a player WITHOUT the pack, or with another pack version, do not pick
  a pack fighter in a fight: their game does not have that fighter or outfit.
  Remove: delete data/addon/fighter_pack and run install-addon-full.bat.

ONLINE
  You stay in the author's lobbies: you meet everyone who has the author's package {author_version}, add-on or not.
  IMPORTANT: a deck with add-on cards (BT15, TD14, FC02, BT16, TD16, EB10, EB11, EB12, BT17, TD17, DZ-BT13/088, D-PR/1002) only works against another
  add-on player. The other player's game does not have those cards, so the fight breaks (freeze or desync). Against a
  player without the add-on, use decks of the author's cards only. Ask your opponent first.
  Also against a player WITHOUT the add-on: the two rules fixes above make some cards play differently on your side (a
  unit called from looked-at cards with a "placed on RC from your deck" ability, Lord units next to "is also a <<clan>>"
  units). If such a card comes up, the fight can desync. Add-on against add-on is fine.
  The Mod fingerprint of an add-on install differs from the author's (the engine and card data differ); that is expected.
  Two add-on players should compare fingerprints: theirs must match each other.

WHAT TO REPORT (to Tristen)
  A card of these sets that does nothing, asks the wrong thing, or does something its text does not say; a fighter's
  picture / voice / CPU deck that is wrong; any crash or freeze (send vgdd2_engine.log, vgdd2_engine.prev.log and
  vgdd2_freeze.log from the game folder). ADDON-CARDS.txt lists every added card with its id.
