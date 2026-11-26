# G units and G guard in vintage: first look (2026-10-30, read only, nothing tried in game)
Exe has Stride (FightStrideStep, FightActStride, FightStrideUI, eCardType_GUnit, zone_gzone_prefab), G assist (FightGAssistStep) and G zone counts. Retail: 44 grade 4 cards in
standard, 0 in vintage; 11 standard recipes have 58 cards (50 + 8), all vintage recipes 50. No "G guard" name in the exe, though many other rules have enum names.
Not known: whether the exe or the deck builder blocks Stride / a G deck when the rule is vintage. AI Stride hooks exist only in some deck scripts (0098), not generic 0099.

# CPU AI: Dear Days 2 vs the 3DS game (2026-10-30)
User asked if the 3DS game's AI (I:\Emulators\Emulators\3DS\Roms\VGG.cci, read only) could help add new vintage CPU decks, and
guessed its scripts use names like GetCardId / SetWeight. Confirmed: same idea, its own names.

Tools in tools/re: cci_romfs.py (list/extract ROM files), cci_code_decompress.py (.code BLZ), rts_decompile.py (3DS AI scripts),
luadump.py (Dear Days 2 Lua bytecode). Output: output/rom_research/vgg_ai_decompiled/000-101.txt + _native_names.txt (game-derived, keep local).

## 3DS scripts (engine "ratonga", CTR-P-BCFJ, not encrypted)
- ai/NNN.rtz = u32 size + gzip. Stack VM, interpreter 0x760ad0, 105 opcodes (table 0x760ae0).
- File: u8, u8 count + source names; type table (crc32, index); fields; function table (varint count; [crc32][0 native | 1 + crc32 + 00 +
  locals + 01 + varint length + code]); global init; strings as [crc32][varint length][UTF-8 for op 0d / UTF-16 for op 0e].
- Result: 25,964 functions across 102 scripts, all end on an instruction boundary, 192 named game functions.
- Script functions keep only hashes except entry points (think_main...), so they show as sub_N.
- Certain from the interpreter: load/store, call, method call, jumps, return, literals. INFERRED from usage: operators.
- Not decoded: <op57> (13,959 uses, looks like a static object), <op29>, <op56>, <op25>, <op19>, <op27>, <op23>, <op26>.
  <op00> appears 707 times and <opcc>/<opa2> once each, which should not happen: some instruction lengths around them are wrong.
- Deck-specific logic names cards by Japanese name (card_t.check_name), which could be matched to Dear Days 2's card table.

## Name comparison
| 3DS | Dear Days 2 |
| think_ride, think_main, think_attack, think_guard, think_cost | FightLuaUpdate_Ride, _SelectMainPhase, _Attacker, _Guard, _Cost |
| card_t.get_card_id, get_grade | GetCardId, grade |
| ai_set_card, ai_set_call, ai_set_ride (direct picks) | SetWeight + LuaCardList (scores), Command |
Decision model differs: 3DS picks directly with ai_set_*, Dear Days 2 scores cards with weights. Rules port by hand, not 1:1.

## Dear Days 2 (project "vg3")
- FighterThinkAI runs Lua 5.3 (compiled, debug info kept, so function names survive).
- table/fight/fight_ai_comfiles.tbb lists 22 shared files lua/common/*.bla: function_ride, function_guard, function_call...
- Per deck: lua/fight_ai/fight_ai_NNNN.bla (hooks such as Call_Special, IsSkill_BlasterBlade) + fight_ai_var_NNNN.bla (DeckCardTbl: id,
  no, grade, prio, guardPrio, Skl0-2_prio; ComPrioList; UniquePrioList). 127 files.
- Loader 0x1401726d0: builds both names from the id; if the file is missing it uses fight_ai_0099 (generic, its table is D-SD01).
- deck_recipe_*.tbb row field 14 (u16, 0-based) looks like the AI id: every nonzero value has a file (vintage 18 of 26, e.g.
  recipe 130 -> 110 Royal Paladin). INFERRED from the data: the caller passing it was not traced.
- 0 = no file, so falls back to 0099. Vintage recipes with 0: 24-29, 150, 147.
- global_killprio_list has KillPrioTable_Standard / _Vintage (id, killprio); nationcard_priority.tbb per nation.

## How to add a vintage CPU deck
1. Recipe row + deck section (deck_recipe_vintage) + achievement sec 1 row (CPU list). Tools: fanchars.py, modtool pack code.
2. AI: field 14 = 0 (generic), an existing same-clan script, or a new fight_ai_NNNN + var pair (3DS scripts as a guide to the rules).

## Test deck installed (2026-10-30, tools/mod_pipeline/add_cpu_deck.py + make_ai_table.py; add_cpu_deck.py --remove undoes the deck)
First try on Yuki (AI 0): user report "not playing any cards, just skipping her turn". Cause: the AI scores cards from DeckCardTbl, and
a card that is not in it has weight 0 ("already weight 0"), so the generic table (D-SD01 only) could not play the deck.
Fix: fight_ai_var_0099.bla replaced through the loader, retail bytecode with 14 rows added to TableSetInit. Only 0099 is free (no recipe
points at it), and new file names fail the exists check 0x1403a6fa0, which does not see overrides. Lua loads through ResourceGet at
0x14028f6f8, which the loader hooks. No Lua on this PC, so the file was only checked by parsing it back.
Now: recipe 170 = Revengers (FR Champ, TL2014_FR_1), AI 99, first vanguard BT12/023, on a new last vintage achievement row 72 = character 13
Taiji Arakawa (retail, standard list only until now, not a fan fighter), no unlock conditions. Yuki is back to her one deck.
Live selection only: needs vintage_td10_td11, vintage_bt12 and fighters on. Make the tables per selection before a full preset build:
with those card mods off, the row would point at missing cards. Backup: output/backups/before_cpu_test_20261030.
Generic AI has no card-specific skill logic.
Second report "still passing": DeckCardTbl alone is not enough. ComPrioList and UniquePrioList are indexed by the card's table row, so a
new card without a row raised a Lua error in RidePhase_Special (fight_ai_0099.lua:609) and the CPU passed. Reproduced in real Lua 5.3 (pip lupa,
lupa.lua53): cards 1-15 ok, 16+ error. make_ai_table.py now adds rows to all three tables. Check: tools/re/check_ai_table.py FILE (expects
lupa on the path and the retail 0099 logic extracted). That check only covers loading and the ride hook, not a whole fight.
Third report "he still skipping": real root cause found by a read-only memory scan of the running game: Card13501 was only in the loader's
stored copy, so Lua ran the retail files. The game loads Lua under an alias, "<file>.bla_<counter>" ("%s_%04d", 0x1401727af, 14028f6d0 uses
the alias), so resource_hook missed every lua/ override. Everything before this was never live, so the earlier fixes are themselves untested.
Fix in dd2_modloader.cpp resource_hook: strip the alias. Built only by the next quick_install, which needs the game closed.
Logger: tools/mod_pipeline/ai_debug.py on|off LUPA_FOLDER writes vgdd2_ai_debug.log next to the exe (still on).
RESULT 2026-10-30: user confirmed "he is riding and playing". Log so far: 0 Lua errors in 29 AI calls, covering ride, main phase, call, attack, auto
ability and targets (first turns only). Example: ride chose 13510 (weight 12) over 13511 (11). DeckCardTbl shows 30 rows against 29 ComPrioList:
CreatePrisonInDeckCardList adds one, and retail has the same one-row gap.
Still to do: guard and later turns unchecked; make the recipe + opponent rows per selection before a full preset build; logger off.

## Deck rules for Taiji (user: "Improve Taiji first", "make him smarter")
The generic AutoAbility_Special says yes to every payable skill. ai_debug.py now wraps the hooks by card id (other decks untouched; a failing rule falls back to retail):
Raging Form retire: 3+ rear-guards AND a spare Raging in hand. Raging +3000: 2+ CB. Tartu: 2+ CB and a free circle. Blaster Dark Revenger: 2+ CB and a
rival front rear-guard. Baal-berith: 4+ CB. Claudas ACT: 3+ CB and grade 3 vanguard. Ride: Mordred first, Raging over it at 4+ damage, otherwise stay.
Source: card text; ride order and the idea from the 3DS AI's Mordred decks (script 084), not a translation. No 3DS script names Raging Form.
Tested: tools/re/check_ai_rules.py, 22 of 22 decisions right in Lua 5.3 with a FAKE game. Not yet seen in the real game.
UNCONFIRMED: Fight.GetDamageNum() is taken to be the AI's own damage (the log prints it as "dmg"); abilityIdx taken as 0-based row index.
User report "the ai dont call the 0 from soul": the generic AbilityCallCard_Special leaves every offered card at weight 0, which means call nothing.
Logs: AbilityCall_Card lists all at 0 and no AbilityCall_Position ever follows, so forerunner never happened and paid Mordred / Tartu deck searches called no one.
Fix: ai_debug.py scores the targets when the source is Claudas, Mordred or Tartu. Whether placing the unit then works is unconfirmed: AbilityCall_Position has
never run in a log yet. Other decks on this AI would have the same weight-0 problem; each needs CALL_SOURCES / CALL_SCORE.
Not handled yet: attack order, guard decisions, power thresholds for +3000.
Built into mods/shared/resources only: quick_install still needed, game was open.

## Not tested
- Whether the loader's resource_hook serves lua/*.bla, and whether the missing-file check sees overrides.
- Whether a generic AI plays our custom cards' abilities well.
- The old crash: scrolling to the end of the CPU list with fan fighters listed (cause never found; see vgdd2-characters memory).
- Compiling new scripts needs a matching Lua 5.3 luac (64-bit, 8-byte integers); none is on this PC.

2026-10-31: recipe 170 now uses character 50 Ren Suzugamori (user asked) instead of 13 Taiji; deck and AI unchanged. Fan fighters were taken off the CPU list on 2026-10-26 after a crash with all 8 listed (cause not found; Chrono alone had worked). Not seen in game yet.

2026-10-31: user: Ren not riding to grade 3 or G assisting. Log: he rides when a grade 3 is in hand (weight 33); no ride line means none in hand. No GAssist call in any log: retail 0099 has no FightLuaUpdate_GAssist* (retail 0097 has). FightGAssistStep vf38 0x1400d96c0: state 0 runs it outside format 1 when list 0x10 is empty; 0x140165f60 = vanguard under grade 3 and no next grade in hand; request 0x1b, answer index 0 = assist, 1 = no. Added the three functions to the wrapper. Not seen in game yet. Assumption: the step only asks through Lua if the function exists; a log line "call FightLuaUpdate_GAssistPlaying" will prove it.

2026-10-31: user: Ren's plate on the CPU list is blank, VS screen fine. Retail has ui/supply/chr_picture/chara/chr_picture_chrNNN.tpc (2048x1024) and ui/supply/chara_mini/chara/chara_mini_NNN.tpc (plain TGA, chibi) for chars 1-36 except 12 and 29; fanchars.py never made them. make_cpu_art.py builds both for Ren from his VS art into mods/fighters/assets.lpkg. Which one the plate uses was NOT proven (path builder 0x14006d2c0 is called indirectly); the mini is not a chibi. Retail 37-46 have neither in the base archive, so a missing file may not be the cause.

2026-10-31, plate follow-up: user's plate still blank after make_cpu_art. The plate is drawn in 0x1401ed049: background sprite, name text (0x14027fe60 = text table 1, row = character), clan emblem (0x14027cb60, rect 0x369, vintage) or nation emblem (0x14027d6c0, rect 0x35c, standard). No character art found in that part. Retail vintage rows also hold one recipe (achievement sec 1). Working theory, not confirmed: nothing is missing and every vintage plate looks like this. Lower half (flag at rbp+0x4f8) not fully read. Waiting on a screenshot of another opponent's plate.

User confirmed: Yuki's vintage plate looks the same as Ren's. Nothing is missing on the plate. chr_picture / chara_mini for Ren remain in the fighters package, unused by the plate.

2026-11-01: the "nothing is missing on the plate" conclusion above was wrong: the user's CPU list screenshot shows portraits on retail plates, Ren's has none. make_cpu_art.py now adds intro_char and intro_char_up (the only per-character art retail 1, 2, 36, 37 have and 50 did not) and converts all DD1 TGA art to 2NBF + DDS. Which file the plate draws is still not traced.

2026-11-01: plate portrait traced. Sprite 0xB9 + character - 1 of ui/menu/fightmenu/fightmenu.gtx (exe 0x1401ed652), faces on pages fightmenuface0-2. The sheet ends at 0xE7 (232 sprites, 0xE7 is not a face), so characters above 46 draw nothing. intro_char and the supply art are not what the plate uses (art trace: no per-character request from the list). tools/mod_pipeline/make_cpu_plate.py adds a page and sprites as overrides in mods/fighters. Character 47 lands on 0xE7 and needs an engine remap. Running past the sprite list may be related to the old CPU list crash: not tested.

2026-11-01: user confirmed Ren's portrait shows on the plate. The sheet replaces retail files, so it must go through mods/fighters/resources + build_presets.py FIGHTERS_ORDER: asset packages only add new paths, they did not win over the retail fightmenu. Recipe for a further fan fighter: CROPS entry in make_cpu_plate.py, recipe + achievement row (add_cpu_deck.py), AI table (make_ai_table.py). Number 47 still needs a remap.

2026-11-01, engine 10.6.45: fightmenu sprite list extended to 242 (0xF1). Chrono (47) would land on 0xE7, which is not a face, so mid hook fan_plate_sprite_cb at 0x1401ed4b0 (15 bytes: mid_hook needs at least 14; no jumps into them) makes 47 draw 0xF1. Ren stays 0xEA, his rect moved to row 2 of the fan page (now 512x1024, room for 7 faces). 0xE8-0xF0 other than Ren are empty sprites until those fighters get a CROPS entry. Chrono is not on the CPU list, so his plate has not been seen in game.

2026-11-01: Chrono (47) on the vintage CPU list, recipe 172, Ren's deck, Hard slot (tools/mod_pipeline/add_cpu_chrono.py). User confirmed his portrait shows, so the engine remap to sprite 0xF1 works. Two fan fighters are listed now; scrolling past them not reported on.

2026-11-01: Chrono moved from vintage to the standard CPU list: recipe 247 (Dear Days 1 recipe 75, D-SS03 Chronojet, numbers as the donor converted them, 50 + 8 G units), Hard slot, AI 99 (no Stride hooks). tools/mod_pipeline/add_cpu_chrono.py, make_ai_table.py revengers_fr chrono_standard. Backup output/backups/before_chrono_standard_20261101.

2026-11-01: Chrono's recipe 247 now uses AI 98, the retail Chronojet script of recipe 31 (Stride rules for Nextage and Faterider); its table holds all his cards, so his rows left the 0099 table. Tip from the user: retail deck scripts Stride (Gaku 1700-1702, also 98). A fan fighter with a deck close to a retail one can reuse that AI id instead of 99.

2026-11-01: deck_recipe lists are the main deck only: 50 cards with the 4 ride cards on top, 54 in all (the G0-G2 ride cards are mostly not listed; 92 of 130 recipes list none). The DD1 lists in the donor's chars.json count them inside the 50, so a fan fighter's recipe doubles its ride line. Remove them before adding a fan fighter. Chrono's recipe 247 is now the same list as retail recipe 31.

## All game decks (2026-11-01)
tools/extract_all_decks.py -> decks/from_games/<Clan>/*.txt + INDEX.csv: Dear Days 1 + 2, Vanguard EX, 3 3DS games. 3DS decks live in the game code: record = name ptr, description ptr, first vanguard, then pairs summing to 50 (Ride to Victory: count<<28|id + 0x1111; Lock On Victory, VGG: id + flags with count in the low byte). Card id at name pointer - 8. tools/re/extract_3ds_ai.py pulls output/rom_research/rtv_rom, lov_rom, vgg_rom. Descriptions name anime users, so Misaki's real decks are listed (INDEX Fighter column).
Lock On Victory also has ai/clan/NN_<clan>.rtz, ai/chara/NNN.rtz, ai/recipe/NNN.rtz in an older format: rts_decompile.py cannot read them yet ("function table not found"), the strings are readable UTF-16. ai/chara/008 names Amaterasu and Tsukuyomi. Ride to Victory has no ai/ folder. Game-derived: keep local.

## Lock On Victory AI format, how far (2026-11-01)
File = name table ([varint count]([crc32][u8 len][name])) + the G game's layout minus byte 0. rts_decompile.named_prefix reads that, and the names are real. Function table found (first record varies, no wputs). Native record = h, 0. Scripted record = h, 1, h2, k, then for k=1: u32 0, 07, u24 line, u8, u8 locals, varint length; records with k=3 (with parameters?) differ and derail the walk at record 76 of chara/008, so nothing past it decodes. rts_decompile stops there rather than print rubbish. Next: read the records with k>1, or trace the loader in lov_rom/code_dec.bin. Strings at the end are readable as in VGG: [crc32][varint chars][UTF-16].

## Lock On Victory AI decoded (2026-11-01, replaces "how far" above)
rts_decompile.py reads all of it: output/rom_research/lov_ai_decompiled/{clan,chara,recipe,common}. Format: name table prefix; function record = h, 1, h2, k, k pairs (u32 type, u32 position), u8 params, u8 locals, varint length; table ends at a record with flag > 1, which is the init block: h, count, count pairs, u8, u8, varint length. Calls: 0-22 built-in methods (3 size, 5 push_back, others unnamed), else table index + 23. Check: is_rest = !is_stand, is_favorite_card calls check_name. Hooks: calc_ride_value, calc_auto_ability_value, calc_act_ability_value, calc_call_circle_value, calc_guard_value, calc_exchange_value, calc_addsoul_value. ai/chara/NNN = favourite-card lists (008 = Misaki's cards, by content; the number-to-character link is not traced). Known gap: some constant weights do not show in the output (goto with no visible value), 23 unknown ops in recipe/037, 13 functions flagged. Ride to Victory has no AI scripts: card name lists sit among ARM code (output/rom_research/rtv_ai_native.txt), not disassembled. Index: output/rom_research/ai_3ds_index.csv (tools/re/index_3ds_ai.py).

## Ride to Victory AI (2026-11-01)
No AI scripts: compiled Thumb/ARM in .code. Ghidra 12.1.3 (E:\ReverseEngineering, IDA 9.1 is there too) headless over the whole program: tools/re/rtv_seeds.py -> RtvAiExport.java -> output/rom_research/rtv_ai_decompiled/all_functions.c, 15,517 functions, project output/rom_research/ghidra_rtv. rtv_ai_label.py adds card names (all_functions_named.c, card_functions.csv); rtv_ai_extract.py pulls AI candidates (ai_functions.c/.csv) with constants filled in. Everything named here is INFERRED: no symbols. Scoring function example 00157a0a: adds and subtracts weights, -0x80000000 = never. FUN_003300dc = string from wide text, FUN_003188ac(list, name, 1) looks like counting cards by name. 00124648 is an engine object factory, not AI. Not traced: which function answers which decision (ride, guard, ...).
