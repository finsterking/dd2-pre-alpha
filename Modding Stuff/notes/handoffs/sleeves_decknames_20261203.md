# Custom SUB sleeves + our fighters' CPU deck names (2026-12-03, session sdn; credit Tristen)

User asked for both (via the commander). Built in bench `bench_sdn` (engine + addon copies), NOT in main, NOT installed,
nothing committed. The game was never started; everything below is checked by the tools (self test) only.

**2026-12-04 round 2 (same bench, see section 3):** vintage decks now get the Sub Sleeves tab too (user via the commander:
"they dont have the gzone yet so can we set it up for when they do"), and art picks (Energy Generator, tokens, sleeve, sub
sleeve) now follow a deck the game re-saves (user: "they apply the new tokens and energy gens and there not applaying").

## What is built

| | |
|---|---|
| Bench | `Modding Stuff/bench_sdn/` — `lane.py bench diff sdn`: engine `csleevesub.c` (new), `cpudecknames.c` (new), `cpuversion.c`; addon `make_addon_engine.py`, `addon_fighters.py` |
| DLLs (round 2, 2026-12-04 14:19) | `output/engines/bench_sdn_tristen/dinput8.dll` sha1 659FDB83... and `output/engines/bench_sdn_tester/dinput8.dll` sha1 87293ECD... (DZ-BT13.3.1 = his 10.6.293, labelled +vt107 / +vt108: NOT bumped) |
| Self test | `engine_g_test/build/selftest.exe` against `output/addon/selftest_exe/VGDD2.exe`: **0 failed** in both, 35 new checks (16 sub sleeves, 7 deck names, 6 picks carry, 6 vintage tab) |
| Build script | `bench_sdn/build_sdn.ps1` (lane heavy, both profiles, private output folders) |
| Names file sample | `output/engines/bench_sdn_names/cpu/cpu_versions.tsv` (main pack: 3 name lines, Leon) and `.../dlc_rp_cpu/cpu_versions.tsv` (RP DLC: 17 lines) |

To ship (commander): `lane.py bench push sdn` (3-way merge into engine/src + tools/addon; your vt bump in
make_addon_engine.py does not touch the same lines), bump ADDON_VERSION as usual, build the packs. **Both kinds must say
"pushed"**: push goes engine then addon one by one; if one says "NOT pushed", `bench pull sdn`, fix, push again before any
build (addon alone names csleevesub.c / cpudecknames.c in OUR_FILES, which then are missing from engine/src and stop the build).
Optional: add "csleeve sub" and "cpu deck names" to `selftest_lists_pieces`' required list. Check 4 below (panel name size /
place) may need one tweak round: next round would log the params + boxes once to fix it from numbers. **No installer change**: the
names ride in the existing `vgdd2_cpu_versions.tsv` (main pack copies it, RP DLC appends; `cv_parse` skips unknown lines in older
engines), so install-addon.exe needs no rebuild. A PR to the author only on the user's yes (his egalt.c gets 5 small hunks).

## 1. Custom SUB sleeves (csleevesub.c, after his csleeve.c)

- Deck record sub sleeve = **+0x148** (getter 0x140190530 = folded `mov eax,[rcx+0x148]; ret`, setter 0x1402d04b0; main = +0x144).
- CHANGE ACCESSORIES > Sub Sleeves = **list 2**. Count (0x1401c8490) and build (0x1401c7ede) cases are shared by lists 1-2,
  owned 0x1401c8f50 is the shared case 1-2 body csleeve.c already hooks, grid / detail case 2 (0x1401ca641 / 0x1401cbd0a) jump
  into case 1's bank-4 code, the preview name is the shared ui_text(0x90, 4, id) call 0x1401cb7fb. Only select differs
  (case 2 0x1401c9a02: the Main/Sub swap, then setter 0x1402d04b0).
- Same `custom_sleeves\*.png`, **same fake ids** (table_count(0x90,0x10) + index) as Main Sleeves: one picture = one id = one
  texture in the supply cache (key (bank, id)), so no clash. Picks are separate: `ss=<file>` next to `sl=` in
  `vgdd2_accessory_art.txt` (his egalt.c: EgPick.ss + parse + format; eg_sw_route sends v == 2 to css_sw). Record untouched
  (save shared with the Super install, online deck message = the record: the opponent sees the real sub sleeve).
- Reads answered with the pick: preview 0x1401cb68a, SETTING UP strip 0x1401ccbd1 (Standard decks only: `cmp [r13+0x4380],1`),
  check mark 0x1401cd43e; fight card backs **0x14033ee26** (card model setup 0x14033ebc0: zones 0x10 ride deck / 0x12 G zone),
  my fighter only (thinker +0x10C == 0), like the main sleeve.
- Left alone on purpose: 0x1400f9a92 / 0x140107e61 / 0x1401082d4 (fight UI cut-in objects, not deck records),
  deck_accessory_pick 0x1401c99b9 / 0x1401c9a23, deckinfo 0x140285c7c, 0x14025740a / 0x140257549, name text 0x14037b95c.
- Round 1 limit (vintage decks had no Sub Sleeves tab): fixed in round 2, section 3.

## 2. Deck names on the CPU FIGHT screen (cpudecknames.c + cpuversion.c "name" lines)

- Labels = text `table/menu/fight_menu/fight_menu` (ui_text table 0x97) section 10: 0 EASY, 1 NORMAL, 2 HARD, 3 VERY HARD.
- CPU list entry (0xA0 B, menu+0x24F30): +0xC character, +0x10 + 0x24*slot recipe header (slot 0 VERY HARD .. 3 EASY =
  achievement.tbb columns 7..10). Two places show the label:
  - **Change Difficulty popup** (update state 3, sub_1401F0A10, opened when a fighter is chosen): item text =
    ui_text(0x97, 10, 3 - slot) at **0x1401F0C7E** (r15 = that slot's header, rbp-0x10 = entry copy). Hook returns our name
    (static wchar_t, the popup keeps the pointer).
  - **Opponent panel**: picture sprite 0x99 + slot in frame 0x98, ui_sprite_draw at **0x1401EEF28** in the screen draw
    sub_1401ECEA0 (r13 = menu, slot = menu+0x254BC). Deck = the one the fight takes: cpu_fight_build 0x1401EC696 reads the entry
    at menu+0x4CA0 and slot menu+0x254BC. With a name the picture is skipped and the name drawn with cpubutton.c's cb_text,
    centred on the picture's sprite box, ~62 % of its height, shrunk to fit (room = the picture or 90 % of the frame), dark shadow.
- Names: `name<TAB>character<TAB>recipe<TAB>label` lines in vgdd2_cpu_versions.tsv, keyed (character, recipe) (297 is Yuki's
  Angelica in the live tables and Tristen's GoldenKnight in RP_EXTRA). Engine: up to 31 characters, a later line wins (RP DLC
  appended last). Generated by `addon_fighters.export_cpu` from `DECK_NAMES` (max 14 characters, checked) for every CPU row we
  ship; a 57+ fighter's deck without a name is printed and keeps the game's label. Author's fighters: not listed = unchanged.
- Names now: Matt Greedon (std) / Sparking / Altmile / Kouen / Claret Sword; Tristen Silhouette (std) / GoldenKnight / Battle
  Sisters / Big Belly / Fenrir; Hao Shojodoji (std) / Nubatama / Blaukluger / Bluish Flame / Luard; Harvey Alestiel (std) /
  Dungaree; Leon Maelstrom / Tetra-drive / Anger-boil; Reverse Kai Chaos Breaker / THE BLOOD (only if we ship his row; in
  Tristen's pack his row is the author's, so not written).
- His randcpu.c (RANDOM fighter) hooks other call sites on this screen (0x1401EB9DB, 0x1401ED66F, 0x1401ED741 ...): no overlap.

## 3. Round 2 (2026-12-04): vintage Sub Sleeves tab + picks follow a re-saved deck (all in csleevesub.c)

**Picks follow a re-saved deck (the "tokens / energy gens not applying" report).** egalt's picks file is keyed by the deck
record's **+0x1F0** stamp, and the game rewrites that stamp with the save time (stamp writer **0x1402d04d0**, 5 callers) when
CHANGE ACCESSORIES closes with a real change (a sleeve, playmat ...) and on every deck editor save. The picks stayed under the
old key, so the fight found none. Evidence: testers' H: log 2026-12-01 picked Energy Generator -> 13807 at 14:16 on deck
...0E0010002500; the 16:41:37 offline CPU replay's deck has stamp 16:41:21 (re-saved 16 s before) and no "made as printing"
line. On 11-25 (user: "Works") the deck's stamp never changed. Fix: hooks on the three in-place stores
deck_slot_store(slots, slot, record) **0x1402cfcf0** at **0x1401c9c74** (CHANGE ACCESSORIES closes), **0x14036c92a** /
**0x14036c97d** (editor saves). The slot (slots + slot * 0x258) still holds the old record, so its pick is COPIED to the new key (a
deck-list copy keeps the stamp, so two decks can share an entry; moving would strip the other). Table full (512): renamed instead.
Picks orphaned before this fix must be picked once more. Online fights still use the base printings (by design), and a token
pick only swaps when the printing's ability rows match the base's (log: "kept (its ability rows differ ...)").
Not checked: the editor's ax==9 / ax==2 store paths' slot containers; a NEW deck stored over a slot that held a deck with picks
would get those picks (the game uses a free slot).

**Vintage Sub Sleeves tab.** The game maps tab k -> list k + (k >= 2) for a Premium deck (screen +0x4380 == 2). Now tab k = list
k for every deck: the 10 compares get imm8 2 -> 0x7F (never equal), each instruction compared first, all or nothing, only with
egalt's tab count on (g_eg_tabs_on):
`cmp dword [reg+0x4380],2` at 0x1401c82e5 (tab input), 0x1401c8d5d (the list-of-tab function, 8 callers), deck_accessory_pick
0x1401c9622 / 986b / 98b5 / 992f / 995a / 9b67 / 9baa; the label `cmp [r13+0x4304],2` (record regulation) at 0x1401cd81a.
Plus `g_acc_vsub` (declared in HIS skins.c by make_addon_engine.py) read by his egalt.c (eg_layout 8 tabs, eg_tabs_cb fallback,
eg_list_of) and his skins.c (Fighter list = tab 7). His self_test_skins / self_test_egalt run with the flag off (their checks
are the game's 7-tab vintage mapping). A game sub sleeve picked on a vintage deck goes into record +0x148 through the game's own
setter (like Standard); a custom picture goes to `ss=`. Vintage decks' +0x148 is 42 in every replay (the game's default sub
sleeve), so the check mark shows 42 from the start. The fight read 0x14033ee26 already answers any deck, so a vintage G zone
shows the pick when it exists, and nothing reads it when it doesn't. SETTING UP strip: still no sub sleeve slot on vintage decks
(0x1401ccb6f, not asked for).
New hunks for a PR (user's yes only): his egalt.c 3 lines, his skins.c 2 lines, his vgdd2_engine.c 2 self-test wraps.

## 4. Item 8 (2026-12-04): the player picks the Legion heart (bench_heart, port of the Super mod's FIX44-1)

User said yes (via the new commander). Replaces the 11-22 stopgap (patch_legion_heart_pick_auto_20261122.py, already baked into
gunits.c) for the HUMAN player only; the CPU keeps the rule pick (higher original power, tie = leader) exactly as today.
- **Why it softlocked:** the hidden heart-pick row (g_grants.legion_heart_row, event 186, select zone 0x360000 -> action 1948)
  opened a board-click select, and a heart under a G unit cannot be clicked. user_ctrl_open_request **0x14015bbc0** (only
  FighterThinkUser calls it, never the CPU) copies the request to ctrl +0x148 (r14); at **0x14015bc90** `cmp byte [r14+0x2AA],0`:
  set = the popup card list (ctrl +0x3CC = 1). The Super mod sets +0x2AA; their data has only the changelog line, so this is our
  own hook, address checked in our exe.
- **Hook:** mid_hook at 0x14015bc90 (the cmp + the two stack saves after it, 18 bytes, nothing RIP-relative, run unchanged after
  the callback). When every candidate is a heart (request +0x338 count, 8-byte cards from +0x340; empty -> the list at +0x4ED0,
  the game's own order), +0x2AA = 1 -> the game's own clickable list. Any select with a non-heart card is untouched.
- **Row:** gu_heart_row_off (vf15 wrap) keeps a Legion pair heart's AUTO rows off, EXCEPT the heart-pick row (action 1948 at
  ability +0x554 = FightTableAbility row copy +0x48 + step 0 effects +0x3C4 + action +0x68; object 0x1C30 B, ability_row_lookup
  0x1402f43e8) when its owner is human AND the list hook is installed (without the hook the row stays off: no softlock).
  The pick then runs action 1948 (gu_heart_effect, unchanged): that card gives the G unit its name and power.
- **Two gunits.c files:** testers build from engine/src/gunits.c (bench_heart/engine), Tristen's profile from
  output/engines/engine_g_test/gunits.c (addon_gpieces G_FILES; private copy bench_heart/gtest, DD2_GTEST_SRC). Both got the same
  pieces. Both mains were unchanged since the bench copies were taken (2026-12-04 ~19:00).
- **Built:** bench_heart/build_heart.ps1 -> output/engines/bench_heart_tristen (sha1 d89fdc98) / bench_heart_tester (067ac3e3),
  labelled +vt107 / +vt108 (not bumped), self test 0 failed both, 10 new checks ("heart pick: ...").
- **To ship:** `lane.py bench push heart` (engine kind: gunits.c) AND copy bench_heart/gtest/gunits.c over
  output/engines/engine_g_test/gunits.c (no lane kind for it; only if that file still equals bench_heart/.base_gtest/gunits.c,
  else merge the 5 pieces: gu_heart_pick_row + gu_heart_row_off, the gu_hp_* block + install_gu_heart_list,
  self_test_gu_heart_list, and the two calls). The stopgap script is obsolete (do not re-run it).
- **vgsim mirror (bench_hvg, 2026-12-05):** game_features.HEART_PICK_MARK (the self-test line "heart pick: the human player's
  hidden heart-pick row (1948)"), engine.heart_pick_row(a) + Game.heart_pick_by_player(i) (human = not in cpu_players, and
  engine_piece(HEART_PICK_MARK)); _trigger_check lets only that row through. test_heart_pick_list_20261204: 1.8.43-T DLL
  (output/addon/engine_vt107) = stopgap / rule pick, bench DLL = human picks, CPU rule pick, other heart AUTO rows off; the
  human-pick test FAILS with VGSIM_HEART_DLL = the vt107 DLL. test_heart_rows_20261120's stopgap check now pins the 1.8.43
  model. Ship: `lane.py bench push hvg` (main pulled in at 2026-12-05 ~00:40, conflict in game_features.py resolved).
- **In-game check (Tristen's pack):** Stride onto your Legion vanguard pair: a card list with the 2 hearts opens, pick one -> the
  G unit has that card's name and power (log: "Stride onto Legion: the heart select (2 hearts) opens the card list", then
  "player 0 picked heart N ... (action 1948)"). A CPU doing it: no prompt, rule pick (log: no "picked" line for it).

## What the user should check in game (Tristen's pack, after the install)

1. Standard deck > CHANGE ACCESSORIES > Sub Sleeves: the custom_sleeves pictures are the last entries; pick one -> check mark +
   preview + the SETTING UP strip show it; Main Sleeves keeps its own pick.
2. A CPU fight with that Standard deck: ride deck backs show the custom sub sleeve (your side only; the CPU's are normal).
3. CPU FIGHT, choose Tristen / Matt / Hao / Harvey / Leon: the Change Difficulty popup lists deck names (GoldenKnight, Battle
   Sisters ...) instead of VERY HARD / HARD ...; an author fighter still shows the difficulty words.
4. After choosing, the opponent panel shows the deck name where the difficulty picture was: size, place and colour readable?
   (geometry is the picture's own box: if it is too small / off-centre, say so: one number each to change)
5. With a deck chosen, flip the fighter's version (L1 / R1 / F7): the panel name follows the deck the fight will use.
6. (round 2) A vintage deck > CHANGE ACCESSORIES: 8 tabs, tab 3 = Sub Sleeves (label right), the other tabs show their own
   items (Fighter still opens the fighters, Energy Generator / Tokens tabs where the deck has them). Pick a game sub sleeve and a
   custom one; a vintage G deck's G zone backs show it in a CPU fight.
7. (round 2) Pick an Energy Generator printing, then change a real sleeve or edit a card and save: a CPU fight still makes the
   picked Energy Generator (log line "csleeve: deck saved with a new stamp, art picks ... -> ...", then "egalt: fight N: Energy
   Generator ... made as printing").
If something does not show, the log lines to send: `csleeve:` and `cpu deck names:` in vgdd2_engine.log.
