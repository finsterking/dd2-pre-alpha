# Updated_Fighters mod (2026-11-06)
Mod id `updated_fighters`, launcher label Updated_Fighters, priority 45 (between Promos 40 and Fighters 50), on by default.

## History (same day)
1. User: "make me a mod that updates all there very hard decks with new ai and decks but if that mod is turned off it returns to
   normal", "name the mod Updated_Fighters". First pass: 1-2 swaps per Very Hard deck (46 decks), each fighter's retail AI taught
   the new cards. Installed, then rejected: "i dont see the changes?", "thats why i asked for an ai change as well i wanted them
   all overhalled", "Taiji's Eva deck needs to stay eva", "make nao and sybilt-nao different", "u fotgot all the dlc fighters"
   (= the Dear Days 1 DLC characters 47-56, see below).
   First-pass data kept, not applied: mods/updated_fighters/data/first_pass_upgrades.json, its outputs in
   output/_archive_20261106/updated_fighters_first_pass/.
2. User asked for alternate deck lists per CPU ("hey I want to play breakride format ... Ren ... a break ride and a legion
   deck"), then "have 2 of the same person", then "2 kai the dd2 one and reverse ... a toggle button", then
   "try it with yuki for standard: her now and her with the new deck and ai changes". -> VERSIONS (below), Yuki first.

## Versions (engine 10.6.79, cpuversion.c)
- A version = another row of the fighter in the CPU list (achievement.tbb section 1), APPENDED at the table's end (the Fighter
  accessory reads rows 0..N-1 by character). Each row has 4 deck slots (VH/H/N/E buttons) per regulation tab.
- The engine keeps one version per fighter on the list (at the original's place) and switches with F7, the VERSION button
  (top bar, left of REPLAYS since 10.6.80) or a controller's L1 / R1 (previous / next, 10.6.81, XInput pads) (shown only when the cursor is on a fighter with 2+ versions). The rebuild reuses the menu's own STANDARD /
  VINTAGE switch (state 1, button 1, regulation pre-flipped). Linked characters (Kai 49 / Reverse Kai 61) work the same way
  (a "v" line per character): Kai / Reverse Kai built, see the section at the end.
- Each version has its own AI number 5000+ (all 127 archive AI pairs are used by recipes): the engine tells the AI loader
  those files exist, the mod loader serves them. AI = the fighter's retail AI (its rules name cards by eCardName = table rows)
  + rows for the new cards (copied from the card each one plays like / the old ride card of its slot / a same-grade row of the
  same kind) + wrapper: alias (placement / call / attack hooks treat a new card as an old one, e.g. Esmeree as Ffernbael),
  gates (abilities only above a counter-blast minimum), defaults (a NEW card's choice left at weight 0 gets a grade score).
- Off = no version rows, no recipes, no AI files, no cpu_versions.tsv: the game's own list. On and off share one loader pin
  (no cards in the mod); build_presets.pins_unique / loader_header handle that, quick_install builds each target with and
  without the mod.

## Yuki Ichidoji (standard) - the prototype, installed 2026-11-06 ~11:50, NOT seen in game yet
- ORIGINAL = her row (VH 32, H 33). UPDATED = recipe 432 (VH slot only), AI 5032 (from her retail AI 0100, 19 + 10 rows).
- Deck: Bushiroad's official "Yuki Ichidoji's Gramgrace deck in Dear Days" (en.cf-vanguard.com/deckrecipe/detail/dz-bt06-gramgrace)
  with 2 Soaring Slash Knight, Esmeree (D-PR/1081) for 2 Tolpaz and a 4th Palladium Zeal Dragon for Elementaria Sanctitude
  (blitz-order sentinel the CPU may not play). Ride deck Starlily / Tranquilia / Soudios / Sieg. Retail cards only.
- Alias Esmeree -> Ffernbael; gate Solda Saakab both abilities at CB >= 2.

## Files
- mods/updated_fighters/data/versions.json (hand-written per version: deck, ride, key, ai_base, alias, gates, source, plan)
- tools/mod_pipeline/make_updated_fighters.py -> data/recipes.json, data/achievement_rows.json, data/cpu_versions.tsv ("@" =
  the original row's first deck, filled in by preset_data.updated_versions_tsv from the CPU list the preset uses),
  decks/*.txt, resources/lua/fight_ai/fight_ai_5NNN.bla + var, mod.json resource_overrides, output/reports/updated_fighters.xlsx.
- tools/re/check_updated_fighters_ai.py: Lua 5.3 check of every version's AI (functions kept, rows, alias, gates, defaults).
- preset_data.updated_recipe_table / updated_achievement_table / updated_versions_tsv / updated_resources; build_presets.
- Engine: mods/shared/native/donor_bt10_111/cpuversion.c (+ replay.c button / F7 / frame call), README v10.6.79.
- Official recipe index for the rest: references/official_deck_recipes_index_20261106.md.

## Next (waiting on the user's test of Yuki)
- Every fighter: an UPDATED version on the archetype's newest official recipe (keep the archetype), Nao and Sybilt-Nao on
  different builds; DLC fighters 47-56 (Chrono, Aichi, Kai, Ren, Sophie, Samuel, Shinobu, Haruka, Yu-yu DD1, Tohya DD1) get CPU
  rows (most need a plate face, make_cpu_plate.py); era decks (vintage Classic / Limit Break / Breakride / Legion) in the
  four slots; Kai <-> Reverse Kai as linked versions.
- Not checked in game: the toggle, the list order after a switch (cursor), the version row's unlock state, AI 5032 in a fight.

## Fix 2026-11-06 afternoon: updated Yuki stopped calling ("on turn 3 when she rode she just passed")
Replay 20261106-115748_CPU.vgr (decoded with the session's vgr_dump.py: decision events slot / request kind / GV payload): after
calling three units she looped ~25 times "main phase: call" (request 16) -> "no card chosen" (request 17), then ended the main
phase and declared no attack; the next turn the loop started at once. Cause: her retail table's UniquePrioList rows hold FOUR
values read by name (eUniquePrioName SuperiorCall / PutDeckTopPrio / AddHandGrade3UnitCard / CallPrioCB); make_ai_table gave
new cards ONE. Her call rule CallList_Special compares UniquePrioList[card][CallPrioCB] for every card in hand: nil ->
"attempt to compare number with nil" (fight_ai_0100.lua:715, reproduced in Lua 5.3 with the installed table; the fixed table
gets past it). Fix: new rows copy the template's WHOLE ComPrioList / UniquePrioList rows (make_ai_table per_card_rows takes a
tuple); make_updated_fighters refuses a table whose rows differ in width, check_updated_fighters_ai.py checks it too. AI 99's
table (one-value rows) came out identical. Installed with engine 10.6.81 (L1 / R1); not seen in game yet.

## Linked fighters: Kai / Reverse Kai on VINTAGE (2026-11-06 afternoon)
User: "do kai for vintage as an example use his dd2 skin as one and his reverse as another giving the first one the blood deck and
the second one link joker". versions.json "links": one CPU list entry, two characters, no engine change (cpuversion.c groups
match regulation + character + first deck, so members may be different characters).
- KAI (shown first) = character 49 (fighters mod). He had no vintage row: an own row is APPENDED with recipe 691 in the Easy
  column. 691 = Reverse Kai's BLOOD recipe 291 (Vermillion "THE BLOOD", Lee Hon Keong's WC2013 list) copied under character 49:
  recipe header fields 4 and 8 = character, 15 = character << 8 | deck number (0x3101), 16 = DLC << 8 | character.
- REVERSE KAI = character 61 (dd2_rp_fighters): his own row (index 80) has its deck columns REPLACED in place -> Link Joker
  290 in Normal only. Mod off: his row is back to 290 normal + 291 easy, Kai 49 off the vintage list.
- Difficulties kept as the user set them on 2026-11-03 (Link Joker normal, BLOOD easy). Both play with AI 99 (its ai_debug
  rules hold both decks: Link Joker ride / guard, Raien / Shiden rival targets).
- Plate: Kai 49 already has a CPU plate face (donor navigator picture nav_49 in make_cpu_plate's sheet); no art needed.
- The entry stands at Reverse Kai's place on the vintage list (the group's first row on the list), before Harvey.
- Needs: Kai's row fighters + customs (TD09 cards); Reverse Kai's dd2_rp_fighters + vintage_bt12 / bt13 / td10_td11.
- Code: make_updated_fighters.link_members, preset_data.updated_achievement_table ("own_row": replace in place, else append),
  check_updated_fighters_ai.py skips recipes with a shared AI.

## Engine 10.6.82 (2026-11-06 evening): L1 / R1 on a PS4 pad, cursor kept after a switch
User: "im pressing l1 and r1 nothing is happening and when i press f7 it brings me to the top of the page".
- The user's pad is a PS4 DualShock 4 over Bluetooth (Sony 054C:05C4). The game reads it through Steam Input
  (ISteamController008 digital actions, 0x1403c3810), never through XInputGetState: in the running game XInput saw no pad
  (pad manager slots all -1), so the 10.6.81 XInput hook never fired. Both pad paths end in the pad object
  lc::input::LcInputPadWin = [0x140bff1f0] + 0x10, latched once a frame (0x1403cb8d0) into 5 entries 0x2f8 apart at +0xee0
  (+0 held, +8 pressed) as the game's bits: L 0x8000, R 0x4000. cv_menu_frame now reads that (read only).
- F7 did switch (log: "cpu versions: character 49 -> KAI" ...) but the rebuild (0x1401efb70) puts the list cursor on the first
  plate. The first idle frame after a switch moves it back with the list's own setter 0x14006ff60(grid, index, 1).
- Engine self test: fighters 0 failed, core only the known fan-characters check. Installed; not seen in game yet. The log
  line "cpu versions: character N -> LABEL (L1 / R1 / F7 / button)" shows which input switched.

## Engine 10.6.84 (2026-11-06 evening): both 10.6.82 fixes corrected from a live read
User: "still goes to top of the screen and l1 r1 do not work". A read-only live watch of the running game (scratchpad
livewatch.py: the pad object's 5 latched entries + the CPU FIGHT list's grid fields, sampled every 20 ms while the user
pressed buttons) showed:
- L1 / R1 on the user's PS4 pad (through Steam) = bits 0x10000 / 0x20000 (the default pad assignment's buttons 8 / 9, XInput's
  LB / RB numbers). 10.6.82 listened to 0x8000 / 0x4000 (face buttons). D-pad 1/2/4/8 moves the grid, 0x2000 decides,
  0x1000 goes back; the list ignores 0x10000 / 0x20000, so reading them changes nothing else.
- The switch reuses the STANDARD / VINTAGE button, and the menu keeps its FOCUS on that tab afterwards (list +0x100 =
  m+0x238, the focused list item; the fighter grid is item 0). 10.6.82 rewrote only the grid's cursor fields; the next
  press then moved as from the top (left gave the top of column 2). 10.6.84 refocuses with the list's own select
  0x140073cd0(list, 0, index) and F7 / L1 / R1 act only while the grid has focus.
Self test: fighters 0 failed, core the known 1. Installed with the loader; not seen in game yet. Engine log lines
"cpu versions: character N -> LABEL (L1 / R1 / F7 / button)" and "focus back on the fighter list, plate N".

## Engine 10.6.85: the flip is in place (seamless)
User (after 10.6.84; L1 / R1 confirmed working): "why cant it just flip without going to the top of the page like seemless".
The CPU FIGHT draw (vf31 0x1401eaf60 -> plate loop 0x1401ecea0) copies each plate's 0xa0-byte entry out of menu+0x24f30
every frame, so the builder hook now keeps every group member's entry (cv_entry / cv_saved) and F7 / L1 / R1 copy the next
member's entry over the shown plate: no rebuild, no STANDARD / VINTAGE flip, cursor and focus stay. The 10.6.79-84 rebuild
path is only a fallback (member never built). Self test: fighters 0 failed. Installed with the loader; not seen in game.
If the plate's name or the info beside the list does not follow the swap in game, those parts are cached at relayout:
then refresh them, not the whole list.
