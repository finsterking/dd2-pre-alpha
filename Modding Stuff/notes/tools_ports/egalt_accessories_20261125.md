# Energy Generator + Tokens art picker (Super mod [EgAlt]) - research 2026-11-25

User ask: the Super mod's CHANGE ACCESSORIES lets the player pick their own Energy Generator and token art;
we want the same in our mod, improved. Super mod = compiled MinGW dinput8.dll only (no source), so its
"code" was read from its log strings + byte patterns (F:\DD2 Super mod\dinput8.dll, strings 0x2b4600-0x2b4f10).

## Vanilla screen (menu::AccessoryCustom, vtable 0x140833290, our VGDD2.exe)

- 8 category lists at obj +0x4390 + list*0x28 (builder 0x1401c7d60: `cmp [obj+0x4388], 8`); +0x0C count,
  +0x18 records of 12 bytes. +0x44D0 is already another member -> no room for a 9th list in place.
- obj +0x4380 = format: 1 = Premium, 2 = Standard. Tab count (0x1401c94c8) = 7 + (format == 1).
- tab kind (obj +0x8fa8) -> list = kind + (kind >= 2 && format == 2) (catfn 0x1401c8d50, same inline in
  deck_accessory_pick 0x1401c95f0 and the apply switch 0x1401c9967).
- list -> deck setter on deck obj +0x4130 (jump table 0x1401c9cf4):
  0 Deck Holder 0x1402cfe60 | 1 Main Sleeves 0x1402d03e0 | 2 Sub Sleeves 0x1402d04b0 | 3 Playmat 0x1402d0450
  4 VC 0x1402d0520 | 5 RC 0x1402d0460 | 6 Key Card 0x14014a410 (pick again = off) | 7 Fighter 0x1402cfe80
- So Standard = 7 tabs (skips list 2, Sub Sleeves); Premium = 8. **Vanilla has NO Energy Generator tab.**
  The user's 8-tab screenshot with "Energy Generator" last is the Super mod with its Tokens tab off.
- Alloc size of the screen object 0x8FB8 (`mov edx, 0x8fb8` at 0x14036f039 and 0x140373cee).

## What the Super mod does (site names = its pattern labels; all match our exe once)

- Grows the object + relocates the list array ("reloc site", "%zu array sites", ctor8/dtor8, ncat
  0x1401c7d60) to fit 9 or 10 lists. Patches tab count (TokenTab 0x1401c94c8), catfn 0x1401c8d50,
  label row 0x1401cd810, grid id 0x1401cae16, detail id 0x1401cc0ec, tab step 0x1401cd212, tab mouse
  0x1401cd881, label 0x1401cda5e, layout/pitch so 10 rows fit ("setup row ... 9 slots").
- EG tab: "N alt printings (x2 normal/foil), max-1 limit"; Standard decks only.
- Tokens tab: "10 categories, Standard decks" (also turns Sub Sleeves on for Standard); one pick per token
  ("printing %u of token %u").
- Art swap in fight: crest instance face (0x140137a73 "crest", 0x1400e99c0 "cutin"), 3 face view sites,
  4 UI view sites (detail panel, card view, list, full view), CARD DATA open + face draw.
  One mode is a "[research id swap]"; their own [CpuFlair] notes say id swaps break AIs reading raw refs.
- Picks saved in VGDD2Mod_eg.ini, key = deck creation stamp (D%04u%02u%02u%02u%02u%02u):
  `[EnergyGenerator] D20250206110547=28807,730662501,20` / `[TokenAlt] ...=1,1771472719,2`.
  A deck with no stamp: "pick not stored" (silently lost).

## Ours today

- skins.c already wraps AccessoryCustom update/draw (slots 28/31) for Fighter outfits -> chain, don't clobber.
- prprint.c: our EG printings 13787-13790, 13807, 13890 (+ base 511) keep DZ-SD01/005's ability.
- buddyfight.c owns the token row choice (g_sl_tok_out, row 0 = EG 511 at pos 16).

## Design notes for ours (improvements over theirs)

- Art-only swap (draw face), never change the card id: AI, replays, online, prprint, buddyfight untouched.
- Standard leaves list 2 unused -> one new tab fits WITHOUT growing the object. Two tabs (EG + Tokens) in
  Standard, or anything in Premium, needs the Super-style object growth (the risky part).
- Store picks off the save (Super install shares Saved Games\VGDD2), with a fallback key for decks without
  a creation stamp.
- Status: research only, nothing built. Next: user picks scope, then build in an own bench (tools/lane.py).

## 2026-11-25 later: user chose TWO TABS like Super; Tokens tab only when the deck uses tokens (EG tab same rule)

Bench: Modding Stuff/bench_egalt (engine). RE scripts + full site dump: notes/tools_ports/egalt_re/
(sdll.py = Super DLL xrefs/.pdata/disasm helper, tables.py -> tables.txt). Super install fn 0x13a450-0x13dcf1.
Every Super site matches OUR exe at the same RVA (same 1.7.2 code).

- reloc table (Super 0x2d1a20): 52 disp32 sites of the list array (0x4390 / 0x439c / 0x43a8) -> moved to +0x8fd0
  (their stubs use 0x8fd0). Incl. ctor/dtor lea 0x36df5b / 0x36eeb5. skins.c reads lists at +0x4390: must follow!
- alloc 0x373cee (mov edx,0x8fb8), ctor8 0x36df77 / dtor8 0x36eec5 (mov r8d,8 = vector ctor count), ncat 0x1c7d60,
  catloop 0x1c7f97 (cmp esi,8), tabs 0x1c94de (add eax,7), tabrows 0x1c94c8, tabh 0x1c9450.
- 8 switches on list index (cmp reg,7 / ja / table): build 0x1c7ea7, count 0x1c8463, owned 0x1c8f74, select 0x1c9967,
  grid 0x1ca2ef, preview 0x1cb5d2, detail 0x1cbb3f, frame 0x1cd3f7 (tables at the 4th column of tables.txt).
- grid id 0x1cae16, detail id 0x1cc0ec, label 0x1cda5e (call labelfn 0x280070), limit fn 0x2773e0, owned fn 0x49980,
  c8510 0x1c8510, catfn 0x1c8d50, tabmouse 0x1c9526, tabstep 0x1cd881, rowend 0x1cd212, pitch x7 0x1ccb00..0x1cd0bf,
  labelrow 0x1cd810, crest 0x137a73, cutin 0xe99c0, card data open 0x19ad6a / draw 0x456be, ui views 0x19b3eb 0x195b73.
- Super callbacks (their C): build 0x47fe0, select/save 0x5d490 (writes the ini), preview 0x58480, frame 0x583f0,
  grid/detail 0xb1c80, owned 0xb1d40, fight crest 0x581e0, crest face 0xed40, ui view 0xee20, card data 0xeef0,
  token printing 0xef70, setup row 0x6070.
- Our mapping: inline tab->list = kind + (kind>=2 && fmt==2) already sends Standard tab 7 -> list 8, tab 8 -> list 9.
  Plan: list 8 = first extra tab, list 9 = second; which content (EG / Tokens) each holds is decided per deck.

## How Super's tabs work (from its callbacks, cb.asm in egalt_re/) - our build copies the behaviour

- Builder: for each category c < ncat: n = count(c) (count switch; case 0-5 = table row counts via 0x14006d030,
  6 = Key Card 0x1c8d80, 7 = 0x2f), keep index i if owned(c,i) (owned switch), record = i, sort key = build switch.
- EG list (Super list 8): n = 1 + 2*N (N alt printings), record i: 0 -> base 511, i>0 -> printing[(i-1)/2] with
  foil bit 31 when (i-1) odd. Tokens list (9): record i -> token table[i] of THIS deck (Super b17a0 builds it).
- Lists 8/9 run the KEY CARD case (6) bodies of grid/detail/preview; the sites where case 6 turns a record into a
  card through the deck card table (+0x4028 via 0x1c8510) are patched: gridid 0x1cae16, detailid 0x1cc0ec -> id from
  the record (Super b1c80). owned/frame/select/preview(top strip) get own code (b1d40, 583f0, 5d490, 58480).
- Labels: text table 0x8a section 0xc index 8/9 (labelfn 0x280070 hooked, Super 13b40) -> "Energy Generator"/"Tokens".
- Setup row (top strip) gets a 9th slot for the EG pick (Super 57f50 draws the card face there).
- Our plan: switch sites = 5-byte jmp to a near page -> mid-hook stub; idx<=7 resume site+5, idx 8/9 our code,
  else the ja default. Install all-or-nothing after memcmp of every site. Alloc 0x8fb8 also at the deleting dtor
  0x36f039 (same class, sized delete) -> new size there too.
- Slices: A = grow/move + 2 lists + tab count per deck + labels (user checks: screen opens, old tabs fine);
  B = list contents, select/save, check mark, strip slot; C = art in fight. Stop after 2 failed in-game tries.

## Status 2026-11-25 evening: SLICE A BUILT (bench_egalt), self test 0 failed, NOT installed, NOT pushed to main

- bench_egalt/engine/egalt.c (+ skins.c g_acc_list_base, vgdd2_engine.c proto/include/install/self test);
  bench_egalt/addon/make_addon_engine.py: OUR_FILES += egalt.c, egalt_files() wires it into the author engine and
  edits THEIR skins.c (Fighter list read at g_acc_list_base). Build: lane.py bench build egalt
  "I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.3.1" -> output/engines/bench_egalt/dinput8.dll (10.6.206+vt75).
- Near hooks: 5-byte jmp -> near page (stolen bytes + jmp back) -> engine mid_hook (callbacks always set resume).
- In-game check wanted for slice A: Standard D deck with token makers -> 9 tabs (EG + Tokens, both empty), Standard
  deck without tokens -> 8 (EG), Buddyfight crest deck -> 7, Premium -> 8; old tabs + Fighter outfits (F7) still work.
- Next: slice B (fill lists: EG printings x normal/foil, deck tokens; owned/select/frame/preview; pick store keyed
  per deck, NOT in the save), slice C (fight art). Then custom sleeves (user 2026-11-25: own picture, local only,
  opponent sees the default sleeve id).

## 2026-11-25 ~09:30: SLICE A IN MAIN + INSTALLED on I:\Dear Days 2 Author (user "Yes, install it")

- bench push egalt -> main (engine: egalt.c, skins.c, vgdd2_engine.c; addon: make_addon_engine.py). Real token path tested
  on a fake table (29 egalt checks). Detection cached per deck, log shows "token scan N ms".
- Tristen build: build_1_8_25_on_3_0.ps1 engine tristen -> output/addon/engine_vt74 = 10.6.206+vt74 sha1 8D0B9CA0..., self test 0 failed.
- Installed with output/addon/install_i_egalt_slice_a.ps1 (lane, target I:). Undo: copy I:\Dear Days 2 Author\dinput8.vt74.pre-egalt.bak.dll
  (sha1 9FF6886E..., the 08:58 1.8.25-T engine) back to dinput8.dll. The testers' vt75 / pack zips are NOT rebuilt.
- Waiting on the user's in-game check, then slice B.

## 2026-11-25 ~09:55: SLICE B IN MAIN + INSTALLED on I: (user "Checked, do slice B")

- FIX found before any in-game run: +0x4380 = record +0x1D4 regulation, 1 = Standard, 2 = Premium (the game copies it at
  0x14036e05c). Slice A had it reversed (EG tab on Premium). Now: Standard = 8 game tabs + EG + Tokens = up to 10; Premium 7 + Tokens.
  The user's I: log had no egalt line yet (the game had not run with slice A).
- Slice B: 8 switch hooks (5/9-byte jmp -> near page -> mid_hook), grid / detail card sites (0x1401cae16 / 0x1401cc0ec,
  mid_hook, the game's lookup emulated for other lists), items = same Japanese name (card info +0x40) printings, EG normal +
  foil, tokens per token; picks in <game>\vgdd2_accessory_art.txt ("KEY eg=ID t=BASE:ID", key = creation time +0x1F0 hex,
  else N+fnv(name)); select skips the "deck changed" flag (0x1401c9cd4).
- Tristen's G test gunits.c detours 0x1401c8510 (G key cards): egalt only CALLS it, so no byte check there (the first
  Tristen build said "game's code is not as expected" until that check was dropped). owned answers only for the live screen.
- Tristen vt74 sha1 1FC647AD..., self test 0 failed (56 egalt checks). Undo still = dinput8.vt74.pre-egalt.bak.dll.
- Next: slice C (picks drawn in fights: crest / Energy Generator face, token faces; Super sites crest 0x140137a73, cutin
  0x1400e99c0, card data 0x14019ad6a / 0x1404566be, ui views), the 9th setup-row slot, then custom sleeves.

## 2026-11-25 ~10:40: user's first in-game look -> tokens fix + SETTING UP 9th slot, INSTALLED on I: (vt74 74D3647A)

- User screenshot: Standard nation-5 deck, 9 tabs, EG list worked and saved picks, but NO Tokens tab ("will not let me
  chose"), and "should it not show what energy gen at the top like everything else shows".
- Cause: token + ability tables are fight data (0x140154170 returns 0 until +0x5C8 "loaded"), so the menu scan found 0.
  Now: tokens from card data (always loaded): token cards = master type 3 (+0x3C), once per JP name; a deck uses one when a
  card's JP text (info +0x60, 8 paragraphs) names it as 「name」 or name+トークン; union with the fight-table answer when loaded.
  Crest fallback without the table: nation 19 (Buddyfight) = no Energy Generator.
- SETTING UP 9th slot (Standard deck with the EG tab): 7 step sites 0x1401ccb00.. (movsx eax,[r12+0xc]) -> 7/8 width, row end
  0x1401cd212 draws frame 8 + the pick's face like the Key Card slot (0x14027ffb0(3) part 0x65, 0x14006a510 size, card
  0x140276700/0x140277b10/0x140277990/0x140276de0/0x1402c6880/0x140003200), then the game's 0x14028d370.
- eg_alloc_near now also searches ABOVE the image: the bench self test maps the exe LOW sometimes (0x22F0000) and then
  rooms / save slots / MS E1 / collabnat ... (their own "below only" near allocators wrap) fail 28 checks there. Not a game
  problem (the game's exe is high), but those allocators share the bug: team note.

## 2026-11-25 ~11:00: second look fixes, INSTALLED on I: (vt74 727AD4E2)

- User screenshot: SETTING UP steps 1-3 shrank (~160) but 4-7 did not (183), no 9th slot; still 0 tokens.
- 9th slot: the row reuses r13 at 0x1401ccc45 (mov r13d, eax) and r14 at 0x1401cd151: judge the screen at step 1, keep the
  answer for the row; step 7 keeps width + sheet (r14) for the slot drawn at the row end.
- Tokens: official JP wording is プラント「の」トークン -> name + の + トークン accepted; candidates = master types 3, 23 (token
  units), 28 (markers), 31 (token set orders) - author card db has only 9 type-3 cards.

## 2026-11-25 ~11:15: third round, INSTALLED on I: (vt74 E5592A8C)

- 9th slot WAS drawn (log "at x 1634") but clipped: 0x14028d370 closes the Fighter portrait's clip; now called first, slot after
  (the Super mod's order).
- Tokens: real JP text (read with egalt_re/jptext.py from I:'s data.lpkg) = "プ\uE001ラント・トークン": wrap marks 0xE001 inside
  words + ・ before トークン. Matcher drops 0xE001 and accepts の / ・. egalt_re/jpmatch.py (same rule in Python on the game's
  texts): 23 token names found in texts, Plant 88 cards, Shadow Army 66, Chronojet 17 ...

## 2026-11-25 ~12:10: SLICE C (picks in fights) INSTALLED on I: (vt74 B6AEC473), user OK'd tabs + slot ("Works, do slice C")

- Art only (ids untouched: abilities name tokens by id). fight_token_rows 0x140137900: at 0x140137a73 (mov edx,[r14-8]; mov
  [rsp+0x30],eax, redone in the callback) the new crest / token card rbx of deck [rsp+0x98] is noted when that deck has a
  pick (key = creation time). List emptied on a new fw_fight_no.
- 6 face sites (Super's list) answer the pick for noted cards: 0x1401a183c / 0x1401a1869 / 0x1401a4ef0 (getter 0x140276f70,
  rcx = card+0x18), 0x1401a4e97 (0x1402768c0 no foil), 0x14019b400 (card [rdi+0x85a8]), 0x140195c2d (card [view+0x5e98]).
  A swap needs card in the list AND still holding the noted id.
- NOT done yet: Super's cut-in site 0x1400e99c0, 5 UI view sites (0x1401dd3ae / 0x140253fc1 / 0x140253fc8 / 0x140240274 /
  0x140367513 -> 0x140043760 / 0x140043810 / 0x140043600), CARD DATA open/draw (0x14019ad6a / 0x1404566be). Add if the user
  sees the old art in those places.

## 2026-11-25 ~12:50: slice C redone as the Super mod's ID SWAP, INSTALLED on I: (vt74 F7F0F680)

- User fight test: capture worked ("card ... (511) ... will show printing 13790") but no face site ever fired: the board
  does not draw faces at the Super mod's 6 view sites (face paths come from a texture cache builder 0x14006a630 keyed by id,
  called through +0x258, no card context). Face hooks removed.
- Now: at 0x140137a73 card_init's id (edx) becomes the pick for a deck with picks, offline only (rp_is_online):
  Energy Generator always (prprint.c maps 13787-13790/13807/13890 to DZ-SD01/005's ability; cut-in test 0x1400e99d7
  cmp r8d,0x1FF counts printings as 511); tokens only when the printing's ability rows == the base's (fight ability
  table, cached per fight). Token calls use filter 1 = same NAME (vgsim token_print), so swapped Plant tokens still answer.
- Other ids-are-511 spots in the exe (0x1402d07d0, 0x1402f3080, ...) are index bounds checks, not Energy Generator logic.

## 2026-11-25 ~13:00: user "Works" - picked Energy Generator shows in a CPU fight. Feature done on I:.
- Still open: token swap not seen in game yet (their Plant pick = base 2890); testers' pack (vt75) not rebuilt; no PR;
  online keeps base ids; custom sleeves next (user ask: own picture, local only, opponent sees default sleeve id).
