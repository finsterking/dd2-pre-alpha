# CPU deck ideas for the author-way setup (2026-11-18)

Brainstorm only: nothing built yet. Pool = what is installed in Tristen's pack (`I:\Dear Days 2 Author`):
vintage up to BT17 / EB12 / FC02 + G-TD01-05, G-BT01-02, G-EB01, MT01. G-BT03+ decks wait for those sets.

## How to add or update a CPU (author's way)

One JSON per CPU list entry in `authors_repo/VGDD2-Fan-Mod/packs/cpus/` (README there = full spec):

1. Spec: `character`, `"regulation": "vintage"`, `"row": "game"` (change his own entry) or `"new"` (extra entry),
   `decks` = 4 slots (`"game"` keeps the game deck, `null` empty, `{"id": 2xx, "first_vanguard", "cover", "cards"}`).
   New deck ids 200-299. Copy `misaki.json` as the template.
2. Brain, per deck (`ai_script`):
   - our trained rules: `tristen_ai/<name>_logic.lua` over AI 0099 + `fan_var.lua` (how Misaki / Kai / Ren work), or
   - the author's fan AI: `ai/brain.lua` with params `LEVEL` 1-4 and `PERSONALITY`
     (`balanced` / `aggressive` / `cautious` / `hunter` / `gambler`) + optional `"plan": {"keep": [...], "discard": [...]}`.
     Easiest way to give one fighter Easy / Normal / Hard decks with different styles.
   - AI numbers 9000 + recipe; a number ending in 3 = no triggers (easy).
3. Check: `cpus.py audit <recipe>` (what the AI understands), `cpus.py build --dry-run`, then build into Tristen's pack
   (sandbox profile), vgsim author-mode fights, then the user plays it. H: and the PR only after that.
4. Updating an existing CPU = edit its spec + lua, same steps. Fan AI can also learn a deck by itself
   (`selfplay.py ini --own-deck --trial --learn 10`, needs the game: user runs it).

## Story fighters (vintage list has one deck each: slots 1, 2, 4 free)

Archetype kept ([[feedback-cpu-decks-keep-archetype]]). Files in `Modding Stuff/decks/`.

| # | Fighter | Game deck (slot 3) | Easy idea | Hard / updated idea |
|---|---|---|---|---|
| 1 | Yuki | Majesty Lord Blaster (RP) | 3DS-style Gancelot / Blaster Blade (from_games Yuki RP) | `top_fc02_majesty_lord`; also MT01 RP |
| 2 | Rasen | Asura Kaiser (NG) | game deck | `top_fc02_raizer` (Perfect Raizer + Asura Kaiser), `top_bt17_nova_grappler` |
| 3 | Gosetsu | Basskirk (Granblue) | game deck | `top_fc02_granblue` (Nightsnow), `good_nightmist` |
| 4 | Kanji | Amon (DI) | game deck | `top_fc02_dark_irregulars` (Amon Reverse + Echo of Nemesis) - best fit |
| 5 | Tatsuki | Giraffa (Megacolony) | game deck | `top_fc02_megacolony` (Machining), `top_bt15_megacolony` |
| 6 | Masaru | Seifried (Spike) | game deck | `top_bt16_spike_brothers` (Ogle Legion) |
| 7 | Mika | Golden Beast Tamer (Pale Moon) | game deck | `top_fc02_pale_moon` (Bunny Queen Beast Tamer) - best fit |
| 8 | Doshi | Enigman Storm (DP) | game deck | `top_bt17_dimension_police`, `top_fc02_dimensional_robo` |
| 9 | Kana | Pacifica (Bermuda) | game deck | `eb06_pacifica_return` (same idol), `top_eb10_duo_iori` |
| 10 | Yui | Trailing Rose (Neo Nectar) | game deck | `top_fc02_neo_nectar` (Musketeers), `bt14_venus_trap`, G-TD03 |
| 11 | Haru | Gigarex (Tachikaze) | game deck | `top_fc02_tachikaze` (Volcatops), `top_bt17_tachikaze` |
| 12 | Kuro | Mandala Lord (Murakumo) | game deck | `top_fc02_murakumo` (Kasumi Rogue), `bt14_hyakki_vogue` |
| 15 | Otowa | Vortex Dragon (Kagero) | game deck | `top_bt15_kagero`, `eb09_cruel_dragon` |
| 16 | Kisato | Soul Saver (RP) | (has 2 decks) | `top_bt16_royal_paladin` (Thing Saver = Soul Saver line), `bt14_sanctuary_of_light` |
| 17 | Gaku | Overlord the End (Kagero) | game deck | `top_fc02_kagero` (the End + Seal Dragons), `eb09_nouvelle_vague` |
| 18 | Roh | PBO (Shadow Paladin) | game deck | `top_fc02_pbo`, `top_bt15_shadow_paladin` |

Missing from the vintage list: Taiji (13) and Noi (14) - new rows; their vintage archetype is the user's call.

## Anime / EX fighters (new vintage rows; real decks from the 3DS games + tournament lists)

| Fighter | Deck 1 (anime, from_games) | Deck 2 (updated / tournament) |
|---|---|---|
| Kai 49 (has 271) | Overlord The Яe-birth (LoV) | `top_fc02_kagero` Overlord the End |
| Ren 50 (has 270) | PBO (RtV) | `top_fc02_revenger` / `top_eb11_revenger` |
| Aichi 48 | Blaster Blade RP (RtV) | `top_td14` -> `top_bt16_royal_paladin` Seekers; `bt14_gancelot_zenith` |
| Chrono 47 | - | G-TD01 Gear Chronicle (G era) |
| Katsumi 63 | Yaksha Kagero (RtV) | `bt14_dauntless_reverse` |
| Kamui 65 | Beast Deity Azure Dragon (RtV/LoV) | `top_bt17_nova_grappler` |
| Tetsu 66 | Dark Lord of Abyss (RtV) | `top_fc02_dark_irregulars` |
| Asaka 67 | Luquier (RtV) | Luquier Reverse (LoV) |
| Kyou 68 | Dudley Emperor (RtV) | Master Beetle Megacolony (LoV) |
| Leon 69 | Maelstrom (RtV) | `top_bt15_aqua_force`, `top_tetra_drive_sg` / `_de`, `top_bt16_aqua_force` |
| Gouki 70 | Cocytus (RtV) | `good_cocytus_reverse` |
| Nagisa 71 | Death Army Cosmo Lord (RtV) | - |
| Kenji 72 | Great Daiyusha (RtV) | `top_daiyusha_reverse` |
| Kourin 81 | Salome Jewel Knights (LoV) | `top_fc02_jewel_knight`, `bt14_ashlei_reverse` |
| Reverse fighters 94-117 | their Reverse unit | Reverse Leon -> Tetra-drive lists, Reverse Gouki -> Cocytus Reverse, Reverse Kamui -> `top_ethics_reverse`, Reverse Kourin -> Ashlei Reverse, Reverse Asaka -> Luquier Reverse, Reverse Tetsu -> Amon Reverse (others: check their anime deck first) |

## Fan AI personality ideas (fits the character)

Kai aggressive, Ren gambler, Leon hunter, Misaki cautious, Gouki aggressive, Kourin balanced,
Asaka hunter, Kyou aggressive. Easy slots = LEVEL 1-2, Hard = 3, the updated / tournament deck = 4.

## Internet lists to pull next

Already used: en.cf-vanguard.com/deckrecipe (WC2014 / TL2014 regionals), vanguardus.blogspot.com JP VGCS reports.
Next: the same pages for the BT16 / BT17 / G-BT01-02 formats (WC2015 regionals) so the G fighters (Chrono etc.)
get real lists too. Match cards by name to our pool; anything missing = stand-in, noted in the deck header.

## Done 2026-11-18 (evening)

- **Real route** (the how-to above was the author's spec way; OUR tester pack takes CPUs from the loader's live preset):
  deck file `decks/top_<key>.txt` -> `tools/mod_pipeline/add_cpu_anime.py` FIGHTERS entry -> `build_rp_fighters.py`
  (runs add_cpu_anime, make_ai_table with the new keys last, and now `build_ex_fighters.py --no-install`: ex_fighters' tables
  are a COPY of the fighters mod's, without that rebuild a new CPU row never reaches the game) -> `own_ai.py` DECKS += recipe,
  `own_ai.py build on` -> `quick_install.py --changed shared fighters dd2_rp_fighters ex_fighters own_cpu_ai` ->
  `tools/addon/fix_cpu.py` (new: in-place CPU update of I:\Dear Days 2 Author, ~1 min, instead of a full reinstall).
- **Leon 69** installed in the loader game AND Tristen's pack (fingerprint 949A-8A49): 721 Tetra-drive (hard, col 8,
  AI 6721), 720 Maelstrom (normal, col 9, AI 6720). Weak vs the other CPUs (720: 25/124 in cross tests).
- **vgsim learn** over our 15 CPU decks (runs/learn/*/notebook.md) + `vgsim/cross_patches.py` (general fixes shared across
  decks, kept only if not worse vs greedy AND vs the CPU decks). Kept + installed: 720 guard_enough5 / no_reride3 /
  pick BT08/093 #1; 721 guard_enough5 / no BT08/092 #0 / act_no BT13/096 #0; 291 no BT08/099 #0 / no BT06/020 #1 /
  no_reride3; 173 + 691 no_reride3; 170 guard_enough5; s294 pick D-BT11/077 #0; s248 call_front; s249 pick D-SS05/FFR07 #3.
  call_front2 (looser gates) lost and was deleted.
- **Trap**: in Tristen's pack Misaki 57 / Kai 49 / Reverse Kai 61 / Ren 50 are the AUTHOR's CPU rows (his AI 9173 / 9292 /
  9691 / 9290 / 9170 = our older training). Our new 6173 / 6691 / 6291 fixes reach them only through an upstream PR
  (make_upstream_fan_cpus.py regenerates tristen_ai/*.lua from plan.json) - user's OK first.

## Three decks per fighter + Reverse skin / F7 (RESEARCHED 2026-11-18, replaces the guessed table)

User: "u might need to do research ... r-kai never played glendios ... cris is a great nature player". Source: Cardfight wiki
character Data pages, every anime deck with its grade 3s: references/anime_fighter_decks_wiki_20261118.md. Rule: a fighter
only gets decks they really played (anime / movie / manga), in the order they played them; the F7 / Reverse skin version
gets the "Яeverse" deck. Files = decks/ (top_*, good_*, bt14_*, eb06_*) or decks/from_games 3DS lists. "C2" = needs G-BT03+.
"check" = list not built yet, pool check needed.

| Fighter | Deck 1 (earliest) | Deck 2 | Deck 3 (newest) | F7 / Reverse version |
|---|---|---|---|---|
| Aichi 48 | S1 Blaster Blade RP (RtV) | S3 Gancelot Zenith `bt14_gancelot_zenith` / Monarch Sanctuary `top_bt15_gold_paladin` | Movie Seekers `top_bt16_royal_paladin` | LJ Aichi 152: S4 Link Joker Imaginary Plane / Blaster Joker (check) |
| Kai 49 | S1 Overlord the End (LoV) | S2 Vermillion THE BLOOD (271) | S4 Perdition Dragons (BT17 Kagero, check) | Reverse Kai 61: Chaos Breaker (290) + Overlord "The Яe-birth" (LoV) |
| Ren 50 | S1 PBO `top_fc02_pbo` | S3 Revengers (270) | S4 Phantom Blaster "Abyss" (check) | - |
| Misaki 57 | Tsukuyomi (173) | Minerva (292) | Yggdrasil (296) | Season 3 skin 96: G Magus `top_fc02_magus` |
| Chrono 47 | Chronojet G game "覚醒の時空竜" | Chronojet "Gear Chronicle 2" | Chronojet "Gear Chronicle 3" | - |
| Kamui 65 | S1 Asura Kaiser (RtV) | S3 Ethics Buster Extreme (check) | S4 Raizer Mega-flare `top_bt17_nova_grappler` | Reverse Kamui 151: `top_ethics_reverse` |
| Leon 69 | S2 Maelstrom (720) | S3 Tetra-drive (721) | G Anger-boil Dragon (check) | Reverse Leon 95: Maelstrom "Яeverse" `top_bt15_aqua_force` |
| Gouki 70 | S1 Basskirk / Spirit Exceed (RtV) | Cocytus (LoV) | Nightmist `good_nightmist` | Reverse Gouki 111: `good_cocytus_reverse` |
| Kenji 72 | S1 Enigman / Daiyusha (RtV) | S2 Great Daiyusha (LoV) | S4 Great Daikaiser `top_fc02_dimensional_robo` | `top_daiyusha_reverse` |
| Tetsu 66 | S2 Dark Lord of Abyss (RtV) | S3 Amon / Dantarian (LoV) | - | Reverse Tetsu 116: Amon "Яeverse" `top_fc02_dark_irregulars` |
| Asaka 67 | S1 Nightmare Doll Alice (RtV) | S2 Luquier (RtV) | G Nightmare Doll Catherine (C2) | Reverse Asaka 110: Luquier "Яeverse" (LoV) |
| Kyou 68 | Dudley Emperor (RtV) | Master Beetle Megacolony (LoV) | S3 Bad End Dragger (check) | - |
| Katsumi 63 | Yaksha (RtV) | S3 Kai's Kagero: Dauntless Drive / Overlord the End (check) | G Dudley Lucifer (check) | - |
| Nagisa 71 | S2 Death Army Cosmo Lord (RtV) | S3 Ethics Buster "Яeverse" `top_ethics_reverse` | G Victor (C2) | - |
| Taishi 73 | S1 Overlord / Garnet Dragon, Flash | S3 Seal Dragon Blockade (check) | G Blockade Inferno (C2) | Reverse Miwa 97: `bt14_dauntless_reverse` |
| Ibuki 74 | Movie Deletors `top_bt16_link_joker` | G Alter Ego Messiah, G game "宿星の救世竜" (now) | Greion Deletors (C2) | - |
| Naoki 75 | S3 Vowing Sword `top_fc02_eradicator` | S3 Ignition / Tempest Bolt `bt14_eradicator` | S4 Big Bang Knuckle `top_bt16_narukami` | Reverse Naoki 98: Vowing Saber "Яeverse" (check) |
| Shingo 76 | S3 Magatsu Storm Murakumo (check) | Kagura Bloome (check) | G Magatsu Storm (C2) | Reverse Shingo 114: `bt14_hyakki_vogue` |
| Maki 79 | Deep Green Lord / Wisteria (check) | - | - | Venus Trap "Яeverse" `bt14_venus_trap` |
| Kourin 81 | S1 Gancelot / Stardrive (check) | S3 Jewel Knights `top_fc02_jewel_knight` | S4 Garnet Star Link Joker (TD17, check) | Reverse Kourin 112: `bt14_ashlei_reverse` |
| Suiko 82 | S2 Shamsiel / Calamity Flame (check) | S3 Ramiel / Assault Hospice (check) | - | Reverse Suiko 117: Infinite Zero Dragon (check) |
| Rekka 83 | S2 Kiriel / Metatron (check) | S3 Ramiel `top_fc02_angel_feather` | - | Reverse Rekka 99: `top_ramiel_reverse` |
| Emi 84 | S1 Pacifica `eb06_pacifica_return` | S3 PR♥ISM Labrador `eb06_labrador_prism` | G Planet Idol Pacifica (C2) | - |
| Takuto 153 | S2 Garmore (check) | S3 Blond Ezel / Grand Ezel Scissors (check) | - | Reverse Takuto 115: "Omega" Glendios `top_bt15_link_joker` |
| Chris Lo 120 | S2 Leo-pald / Polaris (check) | S3 Chatnoir `good_chatnoir` / `top_fc02_great_nature` | G Chatnoir, G game Great Nature (now) | Reverse Chris 94: `good_leopald_reverse` |
| Mamoru 85 / Kazumi 86 | Blademaster (C2) | Shiranui (C2) | - | - |

Ready now with real decks, best first batch: Kenji, Naoki, Chris Lo, Reverse Takuto (Glendios), Ibuki, Gouki.
