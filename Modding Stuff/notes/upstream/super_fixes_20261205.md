# Super mod fix list (pasted by the user 2026-12-05): which ones help us?

The user: "there is also more bug fixes to super im not sure if there any help to us". Owner of the triage: card-fixer.
Rule: the author's cards are NOT ours (memory feedback-author-cards-not-ours). Only fixes that hit OUR cards (vintage + G sets) or OUR engine
code count. For each item: search our pool / engine, say "we have the same bug" (red vgsim test first), "already fine", or "not ours".

## Commander's first guess from the names (unchecked)
Likely ours (G era / engine):
- Stride G-units stuck at flat 15000, no +15000 Heart power (Dragprincipal, Morfessa, Phantom Blaster "Diablo", Dirty Picaro, Gluttony Dogma + ~60 more).
- Morfessa: drop-zone triggers count as grade 1 for Ritual 10; front-row +15000 / Critical +1 / guard restriction.
- True Revenger, Raging Rapt Dragon: post-attack Stride fails when paying the Stride Crest replacement cost (retire three Revenger rear-guards); CPU AI for mid-battle effect-Stride prompts.
- Striding over a Deleted vanguard: the Heart card turns face up with printed Power and name (engine; see memory vgdd2-delete-visible).
- Death Star-vader, Glueball Avalanche: [CONT](G zone) with 2+ face-up copies: locked cards bind face down instead of unlocking.
- CR 8.1.5: Main Deck and G Deck same-name copy limits counted separately (4 in each), in the Deck Editor, legality checks, Auto-Fill and CPU deck conversion. 29 families incl. Chronotiger Rebellion, Chronodragon Nextage, Harmonics Messiah, Dragdriver Luard, Altmile, Ranunculus, Chronoscommand, Mystery-flare, Metallica Phoenix, Minerva, Gilles de Rais, Nociel, Vanargandr, Ange, Uluru, Olyvia, Asura Kaiser, Nectaria, all 8 Touken Ranbu pairs (our G-TB01/G-TB02!).
- Oracle Queen, Himiko / trigger-activating skills (choose a trigger from soul, activate it, bottom of deck), [Stand] / [Over] support; CPU: keep a trigger in soul for Himiko's Soul Blast (5), decline when soul has no trigger. Check which of these are G era.
- Grade +N modifiers seen by grade-sum Soul Blast costs (Nini, Dragwizard, Morfessa, Lambros; Uranus-type costs).
- CPU gives skill trigger buffs to standing attackers, not rested boosters; heals face-down damage first (general AI, may help ai-lead).

Likely not ours (V / D series, author's or not in our pool):
- Cray Elemental filter button, V Glendios / Alba / Elro, Valkerion SSR/ASR sync, Storm Element Cycloned, Light Elemental Honoly CPU spam,
  Destiny Sorcerer Ramonis (V-PR/0569), Spiral Arm, PR/0731 Altmile, 33 "call to (RC)" overcall cards + 152 promo races (V-PR/0551-0599, D-VS, D-PV01, DZ-PS),
  Plant tokens / Green Katrina / Untainted Holy Damsel (check era).

## Full pasted list
Stride, Delete, & Deck Editor Fixes
- True Revenger, Raging Rapt Dragon: post-attack Stride failing when paying the Stride Crest's replacement cost ("retire three Revenger rear-guards"); better CPU AI for mid-battle effect-Stride prompts.
- Dragprincipal, Morfessa & 64 Stride G-Units: restored +15000 Heart-power addition (power stuck at flat 15000); Morfessa counting drop-zone triggers as grade 1 for Ritual 10, front-row +15000 / [Critical]+1 & guard restriction.
- Striding over a Deleted vanguard: Heart card face up, printed Power and name restored.
- Cray Elemental Filter: missing clan button in the Deck Editor Card Filter.
Link Joker, Astral Poet, & Token Fixes
- Death Star-vader, Glueball Avalanche: [CONT](G Zone) with two or more face-up copies: opponent locked cards bind face down instead of unlocking.
- V-Series "Omega" Glendios & Hailing Deletor, Alba / Elro: "Я" placement timing, "Я" rear-guards losing [Critical] 1 at 18000 original Power, Omega Glendios End Phase no-unlock.
- Arcturus of Fervent Will & grade-sum Soul Blast: [CONT](Soul) grade +2 (plus non-(VC) grade modifiers on Nini, Dragwizard, Morfessa, Lambros) seen by grade-sum costs like Uranus.
- V-Series Valkerion: SSR / ASR printings synced (drive-checked cards no longer disappear; Astral Plane).
- Storm Element, Cycloned: revealing a Normal Unit without [CONT]/[ACT]/[AUTO] stands a rear-guard, +10000.
- Plant Tokens & Green Katrina: 23 Plant token variants add Power; Untainted Holy Damsel / Green Katrina printings synced.
Trigger-Activating Skills, CPU AI, & Repo-Wide Sweeps
- Destiny Sorcerer, Ramonis (V-PR/0569) + siblings (Oracle Queen, Himiko, Diviner, Kuroikazuchi, Lycoris Musketeer, Saul): choose [Critical]/[Draw] trigger from soul, activate, bottom of deck; [Stand] / [Over] support (Susanoo, Kuroikazuchi); Demise Queen, Himiko "Яeverse" tracking.
- CPU AI: no repeated Light Elemental, Honoly [ACT](RC) once the Sentinel guard tax is active; trigger buffs to standing attackers, not rested boosters; heal face-down damage first; keep a trigger in soul for Himiko's Soul Blast (5); decline Ramonis / Himiko with no trigger in soul.
- Spiral Arm (OR filter, triggers after boosting non-"Glendios" "Я") and PR/0731 Altmile (optional Brave Soul Blast (1) search, [GB2] Brave).
- 33 "call to (RC)" cards lost an unintended "open (RC) only" limit; 152 promo / collection printings got their printed races back.
Deck Editor & Rules Fixes
- CR 8.1.5: Main/Ride Deck and G Deck same-name copy limits tracked separately (4 in each) across the Deck Editor, legality checks, Auto-Fill and CPU deck conversion, for 29 same-named families (list above).

## Card-fixer triage 2026-12-05 (checked against our pool + engine)
- Stride heart power (flat 15000): ALREADY FINE. Our G unit power = the exe's heart pointer (gunits.c); user screenshot Kieltimka 26000 on VC = 15000 + heart 11000.
- Morfessa Ritual 10 / front row +15000: NOT OURS. Our pool has only Dragwizard, Morfessa (G-BT09/006, S04, G-BT14/Re:02: Ritual 3 + "(drop) grade -1"). Whether the game's Ritual count sees that drop-zone grade -1 is unchecked (same family as the grade-modifier item).
- True Revenger, Raging Rapt Dragon Stride Crest cost: NOT OURS. Our G-BT09/004 #1 is our own 2-step encoding (no new Stride, no replacement cost; INEXACT on purpose).
- Striding over a Deleted vanguard: LIKELY OURS. delete.c keeps the deleted card face down + power 0 until its owner's turn ends, also once it leaves VC; nothing in delete.c / gunits.c ends that when it becomes a heart (CR 6.5.2.2.2: a heart is no unit). Matters in BT16 Deletor vs G decks. Needs an engine fix (on Stride: drop the delete note, face up, power back) + vgsim mirror (bt16_mirror.py) + red test first. Not started.
- Death Star-vader, Glueball Avalanche: NOT OURS (not in our pool; ours is Glueball Dragon G-CB06/005, an ACT lock).
- Grade-sum Soul Blast costs seeing grade modifiers (Nini, Lambros, Uranus): NOT OURS (our Lambros G-BT02/006 and Uranus Blaukluger G-BT10/038 have no grade modifier / grade-sum cost; no Nini).
- CR 8.1.5 separate main / G deck copy limits: NOT OURS. 0 card names shared by a G unit and a main-deck card in the author pool.
- Oracle Queen, Himiko / trigger-activating skills: NOT OURS (10004 / 10204 are the author's; no Himiko in our sets).
- Plant tokens / Green Katrina: NOT OURS (ours is Pure Maiden, Katrina G-BT06/043).
- CPU AI items (trigger buffs to standing attackers, heal face-down damage first): for ai-lead to judge.
