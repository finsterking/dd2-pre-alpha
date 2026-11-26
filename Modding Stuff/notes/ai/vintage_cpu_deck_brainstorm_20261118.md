# Vintage CPU deck ideas — 2026-11-18

Research and assignment shortlist only. No CPU recipe, AI, or live game data changed.

## What is available

- The retail vintage CPU list has 17 recipes across 16 fighters: Yuki, Rasen, Gosetsu, Kanji, Tatsuki, Masaru, Mika, Doshi, Kana, Yui, Haru, Kuro, Otowa, Kisato (two Soul Saver slots), Gaku, and Roh. Source: `output/reports/cpu_fighter_decks.xlsx`, Vintage sheet.
- Added vintage CPU opponents already include Ren (Mordred/Raging Form), Misaki (Tsukuyomi, Minerva, Yggdrasil), Kai (THE BLOOD), Reverse Kai (Chaos Breaker), and Harvey (Dungaree). Tristen and Hao have standard CPU decks. Source: `notes/ai/vintage_cpu_ai_20261110.md`, `mods/updated_fighters/data/versions.json`, `mods/dd2_rp_fighters/data/characters.json`.
- `mods/ex_fighters/data/characters.json` has many more selectable vintage fighter characters and outfits. Most have no CPU recipe. Eleven normal/Reverse pairs are skins; a new opponent would need a CPU row, recipe, and AI, not just the art. Source: `notes/tools_ports/fighter_skins_20261113.md`.
- Active vintage card mods in `modloader/set_mods.json`: BT10–BT17, FC02, EB06–EB12, TD10–TD16, MT01, G-TD01–05, G-BT01–02, G-EB01. Later G releases in `output/test_mods` are drafts and should wait for installation and effect audit. Source: `notes/sets/g_era_status.md`.
- Existing deck text files under `decks/` include BT15, BT16, BT17, FC02, EB10–12, and early G lists. They are starting points, not proof of CPU readiness.

## First wave: one alternate for every original vintage NPC with a deck

| Fighter | Current vintage CPU deck | Proposed alternate | Ready list / hook | AI behavior to check |
|---|---|---|---|---|
| Yuki Ichidoji | Majesty Lord Blaster | Seeker Thing Saver / Alfred Exiv Legion | `decks/top_bt16_royal_paladin.txt` | Legion then Thing Saver re-ride; preserve soul |
| Rasen Ichidoji | Asura Kaiser | Immortal Asura Kaiser or Ethics Buster Reverse | `decks/top_ethics_reverse.txt` for Reverse | Rear-guard attack and restand order |
| Gosetsu Katsushika | Basskirk | Nightmist break ride / Granblue drop recursion | `decks/good_nightmist.txt` | Call targets from drop; avoid decking out |
| Kanji Meguro | Amon | Amon Reverse / Dantarian | `decks/top_fc02_dark_irregulars.txt` is a starting shell | Soul threshold and lock cost |
| Tatsuki Bunkyo | Giraffa | Machining Cyclomatooth → Spark Hercules | `decks/top_bt15_megacolony.txt` | Break ride timing, rest targets, counterblast reserve |
| Masaru Kita | General Seifried | Bad End Dragger → Bloody Ogle Legion | `decks/top_bt16_spike_brothers.txt` | Attack sequence and end-of-battle calls |
| Mika Shibuya | Golden Beast Tamer | Venus Luquier Silver Thorn | `decks/top_bt15_pale_moon.txt` | Soul setup and multi-attack placement |
| Doshi Nakano | Enigman Storm | Great Daikaiser / Dimensional Robo | `decks/top_fc02_dimensional_robo.txt` | Power thresholds and Legion mate choices |
| Kana Aoyama | Pacifica | Duo Iori / Meer | `decks/top_eb10_duo_iori.txt` | Return-to-hand targets and same-name checks |
| Yui Itabashi | Maiden of Trailing Rose | Maiden of Venus Trap Reverse | `decks/bt14_venus_trap.txt` | Lock own rear-guards only when payoff works |
| Haru Shinagawa | Gigarex | Ancient Dragon Spinodriver / Tyrannolegend | Build from BT11/BT17 pool | Retire fodder before attack; refill board |
| Kuro Minato | Mandala Lord | Hyakki Vogue Reverse | `decks/bt14_hyakki_vogue.txt` | Same-name copying and self-lock timing |
| Otowa Dosaki | Vortex Dragon | Dauntless Drive / Dauntless Reverse | `decks/bt14_dauntless_reverse.txt` | Break ride, then vanguard restand |
| Kisato Kuga | Soul Saver Dragon | Jewel Knight Ashlei / Salome | `decks/top_fc02_jewel_knight.txt` | Jewel Knight count and superior calls |
| Gaku Nijo | Dragonic Overlord the End | Perdition Overlord the Great Legion | `decks/top_bt17_kagero.txt` | Attack rear-guard before Legion restand |
| Roh Nijo | Phantom Blaster Overlord | Revenger Dragruler / Phantom shell | `decks/top_bt15_shadow_paladin.txt`; distinguish from Ren | Retire cost and finisher timing |

Kisato already has two Soul Saver slots. Treat this as one new version, not another duplicate slot. Keep each fighter's old deck available as an era version.

## Second wave: existing added CPU opponents

| Fighter | Current | Distinct idea | State |
|---|---|---|---|
| Ren Suzugamori | Mordred / Raging Form | Dragruler Phantom as a separate break ride build | Ready cards; keep Raging Form as the current version. G-LD01 Diablo is staged, so a later wave. |
| Misaki Tokura | Tsukuyomi, Minerva, Yggdrasil | Floral Magus / Oracle Think Tank G | Early G cards active; `decks/top_fc02_magus.txt` provides a pre-G base. |
| Toshiki Kai | THE BLOOD | Perdition Overlord the Great | Ready `decks/top_bt17_kagero.txt`; use the ordinary Kai art. |
| Reverse Kai | Chaos Breaker | Omega Glendios lock deck | `decks/top_bt15_link_joker.txt`; **lower priority**: Glendios alternate win and no-unlock text do not run in the current engine. |
| Harvey | Dungaree Unlimited | Eradicator Gauntlet Buster / Vowing Sword | Ready BT10–BT17 pool; needs a new list and distinct AI. |
| Tristen | Standard Silhouette | No vintage identity established | Keep on standard unless a specific vintage concept is chosen. |
| Hao | Standard Shojodoji | No vintage identity established | Keep on standard unless a specific vintage concept is chosen. |

## Fighter roster: strongest new CPU candidates

These characters exist as selectable fighters, but most lack CPU decks. Pairing uses the project's `Fighter Deck History` sheet and matching deck files. A Reverse outfit can be the visual version of the same opponent where the skin switch supports it.

| Fighter(s) | Deck concept | Reuse / distinction |
|---|---|---|
| Aichi Sendou | Liberator Gancelot Zenith / Monarch Sanctuary Alfred; separate Seeker Thing Saver | `top_bt15_gold_paladin`, `top_bt16_royal_paladin`; keep two eras distinct |
| Katsumi Morikawa | Deliberately grade-3-heavy Juggernaut / Seifried; a stronger Gold Rutile challenge version | Characterful joke deck vs real challenge deck |
| Kamui Katsuragi | Ultimate Raizer Mega-flare Legion; later Exxtreme Battler Victor | `top_fc02_raizer`; early G-BT01 supports Victor |
| Tetsu Shinjou | Amon Reverse | His Dark Irregulars identity; distinct from Kanji's Dantarian option |
| Asaka Narumi | Silver Thorn Luquier Reverse | Use Reverse outfit; Mika can keep Venus Luquier |
| Kyou Yahagi | Bad End Dragger Spike Brothers | Aggressive break ride; distinct from Masaru's Ogle Legion |
| Leon Soryu | Blue Storm Maelstrom Reverse / Tetra-burst Legion | `top_bt15_aqua_force`, `top_bt16_aqua_force` |
| Gouki Daimonji | Cocytus Reverse | `good_cocytus_reverse`; distinct from Gosetsu's Nightmist |
| Nagisa Daimonji | Beast Deity Ethics Buster Reverse | `top_ethics_reverse`; let Rasen keep Immortal Asura |
| Kenji Mitsusada / Reverse Koutei | Metalborg Sin Buster / Daikaiser Reverse | `top_bt17_dimension_police`, `top_daiyusha_reverse` |
| Taishi Miwa / Reverse Miwa | Perdition / Dauntless Reverse | `bt14_dauntless_reverse`; alternate art is already present |
| Kouji Ibuki | Deletor Zaele / Gaele; later Alter Ego Messiah | `top_bt16_link_joker` is ready; Messiah uses active G-TD05 |
| Naoki Ishida / Reverse Naoki | Brawler Big Bang Knuckle Legion / Vowing Saber Reverse | `top_bt16_narukami`, `bt14_eradicator` |
| Shingo Komoi / Reverse Shingo | Magatsu / Hyakki Vogue Reverse | Avoid duplicating Kuro's Hyakki by assigning Shingo Magatsu first |
| Kourin Tatsunagi / Reverse Kourin | Jewel Knight Ashlei Reverse | `bt14_ashlei_reverse`; Kisato gets Salome instead |
| Suiko Tatsunagi | Celestial Zerachiel | Angel Feather identity; fresh list needed |
| Rekka Tatsunagi | Metatron / Ramiel Reverse | `top_ramiel_reverse` for Reverse option |
| Emi Sendou | PRISM / Pacifica | `eb06_labrador_prism`; Kana gets Duo |
| Maki Nagashiro | Maiden of Trailing Rose | Preserve this older Neo Nectar style while Yui gets Reverse |
| Christopher Lo / Reverse Christopher | Chatnoir / Leo-pald Reverse | G-BT02 Great Nature active; `good_leopald_reverse` for Reverse |
| Takuto Tatsunagi | Grand Ezel / Liberator | `bt14_grand_ezel`; separate from Aichi's Gancelot |
| Matt, Sophie, Samuel, Shinobu, Haruka and other original/additional fighters | Hold for a character-specific deck brief | Do not assign a clan from art alone. Their existing standard recipes or history should drive a later proposal. |

## Assignment order

1. Reuse existing lists for six varied vintage NPCs: Gaku / The Great, Tatsuki / Machining, Mika / Venus Luquier, Masaru / Ogle, Yuki / Seekers, Kana / Duo. This covers Legion, break ride, soul, control, and bounce AI behavior.
2. Add character pairs: Aichi / Liberator, Leon / Maelstrom Reverse, Kouji / Deletor, Kenji / Metalborg, Gouki / Cocytus Reverse, Naoki / Brawler.
3. Complete the other original vintage NPC alternates, then the remaining verified character decks.
4. Add staged G concepts only after their set is installed and the effects used by the deck are audited. Candidates: Ren / Diablo, Asaka / Harri, Gouki / Nightrose, Tetsu / Scharhrot, Kazumi / Shiranui.

For each CPU assignment: validate 50-card main deck, trigger and heal counts, copy limits, clan/regulation, all card codes in the **active** pool, actual effect support, and whether the AI rides, pays costs, attacks in the right order, and guards. Compare against the existing CPU deck before replacing or adding a version.

## External reference points

- Bushiroad tournament recipe archive: https://en.cf-vanguard.com/deckrecipe/past/
- Bushiroad BT17 product and clan coverage: https://en.cf-vanguard.com/products/bt17/
- Bushiroad G-BT01 product and clan coverage: https://en.cf-vanguard.com/products/gbt01/
- Bushiroad G-BT02 product and clan coverage: https://en.cf-vanguard.com/products/gbt02/
- Bushiroad FC02 product and clan coverage: https://en.cf-vanguard.com/products/fc02/

The historical recipes are research leads, not automatically compatible with this game's card pool or engine. Card counts and game behavior still require local checks.
