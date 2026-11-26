# Unit ride lines ("ace lines") plan, 2026-11-16 (user: "set up everyone with their ace lines for when people ride those units")

Goal: when a fan fighter rides a unit that their ZERO character has a line for, the fight says THAT line ("Rise up, my avatar!
Ride, Blaster Blade!") instead of the generic ride line.

## Data (DONE as a table, not wired in)
- `tools/voices/unit_ride_lines.py` -> `output/unit_ride_lines/unit_ride_lines.csv`: every ZERO skin-001 line fv02001+ (ride calls)
  and fv10xxx / fv11xxx (Legion / Stride calls), 616 lines. The unit is matched to our card pool on the JAPANESE text (whole name
  after the last ライド, fuzzy score >= 76, kanji-with-reading names like 解放者 = リベレーター mapped), else the English line against
  English card names (>= 90). Columns: fighters (our numbers), zero_char, cue, japanese, english, unit_jp, unit_en, score, heard,
  card_ids (every printing), file.
- Result: 258 lines matched to a card; 169 belong to one of our fighters (20 characters: Aichi 21, Kai 20, Ren 20, Taishi 18,
  Misaki 13, Kamui 11, Naoki 10, Emi 8, ...). The rest are units not in our pool (mostly G-era Stride) or ZERO characters we
  don't have as fighters (118-150 parked).
- Review: scores 76-85 are worth a look (58 rows); the matcher keeps only the whole name after the call, so a short piece can't
  match a longer card (アルフレッド -> Alfred Early was the bug before).
- Fighter map: same name as a sets/fighters fighter (Reverse / Season / Link Joker pictures included), plus OTHER: Aichi 48,
  Kai 49 + 61, Ren 50, Misaki 57, Chrono 47 (DD1 fighters, mods/fighters).

## Voice files
- Each matched line becomes a fighter voice file. Fight lines 141-147 are free and keys allow up to 199 per fighter
  (fanchars.FIGHT_LINES = 147 today; sound group rows max 1024 per group: check before adding ~20 lines x 30 fighters).
- apply_zero_vomap converts ZERO ogg -> DD2 wav (cache output/cache/zero_wav), voice_level.py levels them, lip-sync rows come from
  the wav. Line numbers: one per (fighter, cue), 148+ (needs FIGHT_LINES raised, sound rows, lip-sync section length).

## Engine (NOT started; needs RE)
- Hook point: skins.c sk_voice_line(chara, index) already swaps the drive-check line; fight_voice_hook (vgdd2_engine.c) calls it
  for every fan line. Ride lines = index 37-40 (file 38-41) and 129-131 (file 130-132).
- Missing: (1) the SIDE speaking (fight_say 0x14016c400 gets side; the voice hook only chara: keep side from a fight_say hook or
  read g_game's "mouth timing" side that fight_say stores), (2) the card id now on that side's vanguard circle at ride time
  (offset in the game / player struct), (3) which game code chooses ride lines 38-41 / 130-132 (not found 2026-11-13).
- Table: skins.tsv rows "r <fighter> <card id> <file line>" (build_skins writes them from the CSV), loaded like the "v" rows.
- vgsim: presentation only (no rules change), but the user's rule is to mirror engine changes: add the table to vgsim's voice
  log if it has one; no game launch for tests.
- Port to the add-on engine (output/addon/engine/src/skins.c) in the same change.

## 2026-11-16 later: the game ALREADY has per-card voice lines as DATA (checked in the exe with vgre.py)
- Ride voice chain: anim_ride_update 0x140106BC0 -> 0x140107250 (event kind esi: 13 = ride, 16 = [rbx+0x138] ride (default index
  45), 51 = [rbx+0x178] ride (default 97); kind 13 default index 37 / 38 / 39 by the new and old vanguard grade) -> 0x140113E60 ->
  0x140114510 -> fight_say (tail jmp 0x1401147BB).
- 0x140114510(side, ..., card id list r8, event kind r9): walks the side's row list (obj+0x60[side], count +0xC, rows +0x18), a row
  matches when s16 row+4 == kind (kind 0x12 also checks s16 row+6) and one of its 5 card ids (row+8..+0x18) is in the event's card
  list; then picks at random one of the nonzero voice ids row+0x1C..+0x28 and plays index = voice id - (0x14016c050(chara) - 0x1000000).
- Those rows = table/fight/fight_cardlink/fight_cardlink.tbb section 2 ("UniqueVoice", stride 44, 248 retail rows):
  u32 character, s16 kind, s16 sub (-1), u32 card[5], i32 voice[4]. Loaded by fight_loader (string ref 0x140157A87).
  Retail kinds: 0 (201 rows), 19, 38, 18, 49, 15, 51, ... NO kind-13 rows: retail's signature rides use other paths.
- Fan voice base (engine hook 0x14016c11d): 0x10000000 + (N - 47) * 256, so a fan row's voice id = 0x0F000000 + (N - 47) * 256 + (line - 1).
- fight_say stores the speaking side at 0x140AB67CC (int16) before the voice function: usable from the voice hook if ever needed.
- PLAN (data, maybe no engine code): append kind-13 UniqueVoice rows (character N, card ids of the unit, voice ids of its ZERO line
  files at lines 148+). STILL TO CHECK: where fight_loader builds obj+0x60 per side (does it keep rows for character >= 47?) and
  that sound rows / lip-sync exist for lines past 147 (fanchars.FIGHT_LINES). If the loader filters fan characters out, a small
  engine hook adds them.
- CHECKED 2026-11-16: the per-side lists are built by 0x1401140b0 (second loop 0x140114369-0x140114460): chara =
  0x140133da0(fighter_of(side)), every row of the table whose u32 character == chara goes into obj+0x60[side]; no range test, so
  rows for fan characters 47+ load. => ACE RIDES ARE DATA ONLY: add kind-13 rows (ride) and kind-49 rows (stride: default index 95 =
  file 96 "Stride Generation", 0x1401096a2 / 0x1401be53d) to a fight_cardlink.tbb override in mods/ex_fighters
  (mod.json resource_overrides, like fight_voice.tbb). No mod overrides fight_cardlink yet. Other kinds seen at the 17 callers of
  0x140113e60: 0x27 lock (default 85), 0x28 unlock (86), 0x20 / 0x21 / 0x1d-0x1f / 0x23 / 0x3d not named yet.
- Build steps: voice files at lines 148+ per fighter (fanchars.FIGHT_LINES 147 -> enough for the longest list: Aichi 21 + Kai 20
  + Ren 20 ride/stride lines; sound rows + lip-sync rows follow FIGHT_LINES), then the rows (voice id = 0x0F000000 + (N - 47) * 256
  + line - 1). DD1 fighters 47-50 and Misaki 57 live in mods/fighters (their voices too): rows for them go in the same table but
  their line files need the fighters mod rebuilt.
- 2026-11-16 engine 10.6.187 (skins.c): line 141 "First check!" (fv07100) on the 1st check when the attacker drives 2+.
