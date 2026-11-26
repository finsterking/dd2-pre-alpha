# Custom sleeves (user ask 2026-11-25) - start notes

User: "is it possible we can do a custom sleeve option where the player uploads their sleeve and they see it but online
the opponent sees the default ones?" -> yes; started after the Energy Generator / Tokens picker was done
(notes/tools_ports/egalt_accessories_20261125.md, engine egalt.c, user confirmed in game 2026-11-25).

## Rules that carry over (from the egalt work)

- Picks live OFF the save: `<game>\vgdd2_accessory_art.txt`, one line per deck, key = deck record creation time
  (+0x1F0, 12 bytes hex) else "N"+fnv(name). Add a field (e.g. `sl=<file name>`); the deck record's sleeve id stays a
  real vanilla sleeve, so the save and the network never see the custom one (opponent online = default sleeve).
- The DD2 Super mod install shares Saved Games\VGDD2: never write custom ids into deck records.
- Engine pieces: bench (tools/lane.py bench), egalt.c pattern (near hooks via eg_near_hook, all-or-nothing site checks,
  self tests), add-on via tools/addon/make_addon_engine.py (egalt_files()), Tristen build
  output/addon/build_1_8_25_on_3_0.ps1 engine tristen, install output/addon/install_i_egalt_slice_a.ps1 (copies
  engine_vt74\dinput8.dll to I:\Dear Days 2 Author, backup dinput8.vt74.pre-egalt.bak.dll = pre-egalt). Never launch the game.
- Lesson from egalt slice C: the board's card faces come from a texture cache keyed by id / path with NO card context
  (face path builder 0x14006a630, called through a manager's +0x258 slot); guessed draw sites never fired. Check the
  real path with one logging build before building UI.

## What is known about sleeves (2026-11-25)

- Strings: "/ui/supply/sleeve/sleeve_%s.tpc" (rva 0x6b3528) used by 0x14006d2c0 (a path builder like the face one);
  "ui/supply/sleeve/%s/sleeve_default.tpc" (0x6b1868) used inside the face path builder 0x14006a630 (card id -1 =
  card back / default sleeve). Classes: menu::SleeveSelect (0x140832a80 / 0x140373577), SleeveMenu, SleeveDetail.
- CHANGE ACCESSORIES: Main Sleeves = list 1 (deck setter 0x1402d03e0 = record +? ; getter 0x140190530), Sub Sleeves =
  list 2 (setter 0x1402d04b0, getter 0x1402cec20); the two swap if picking the other's value. egalt moved the lists to
  screen +0x8fd0 (g_acc_list_base), 10 lists.
- Engine already has: D3D11 texture creation (deckfilter.c df_make_tex, df_dev/df_ctx), a data.lpkg reader that reads
  a .tpc (deckfilter.c ~1046-1300, "icon.tpc read from its pack"), texture objects (facehq.c: path at +0x70, size
  +0x11C/+0x120, three load completions 0x1404865d6 / 0x14048660c / 0x140486744 mid-hooked with rbx = texture).

## Open questions (answer BEFORE building, advisor 2026-11-25)

1. Where each fighter's sleeve is read at fight setup (the sleeve counterpart of 0x140137a73) and whether that value is
   ever sent over the network. A local per-fighter value there = clean "my side only".
2. How sleeve textures are cached (by sleeve code / path?) -> can my side differ from an opponent on the SAME sleeve?
   If not: state the limit (same sleeve on both sides -> your art on both, on your screen only).
3. The .tpc format of a real sleeve (BC / RGBA, size, mips) -> runtime PNG swap (WIC decode + df_make_tex-style texture,
   swap the texture object's GPU resource after load; find the SRV field from the load wrapper, hook via facehq.c's fh_cb,
   not a second hook) vs install-time (patch_mod_faces.py tools + skins.c path redirect).
4. UX (ask the user once after 1-3): (a) PNGs in `custom_sleeves\` next to the game appear as extra Main Sleeves entries
   (recommended if list 1 extra items can draw through the game's sleeve path), or (b) an 11th tab "Custom Sleeves".
- First build should LOG which sleeve paths / texture objects load per side during a fight.

## 2026-11-25 RE answers to questions 1-3 (exe = I:\Dear Days 2 Author\VGDD2.exe; scripts + dumps in sleeve_re/)

Tools: `sleeve_re/vg.sh <vgre args>` (author's vgre on I:'s exe), `sleeve_re/tpcread.py` (reads sleeve .tpc from data.lpkg),
dumps `animfield_vf12.asm`, `card_model_setup.asm`, `tex_create.asm`.

### Two texture caches (both class at 0x140068de0 init, request queue +0x60 16-B {id, bank, sub, flag}, path fn at cache+0xE0)
- Card-face manager `[0x140bfd268]`, cache at +0x178, path fn 0x14006a630 (bank 0/1/2 = 256/512/1024; id -1 = generic back
  "ui/supply/sleeve/<size>/sleeve_default.tpc", LTXF format, not a real sleeve).
- **Supply manager `[0x140bfd270]`, cache at +8, path fn supply_texture_path 0x14006d2c0 stored at mgr+0xE8**
  (set by 0x14006d260 from system_init_steps). Bank = kind: 3 playmat, **4 and 5 = sleeve** (both:
  `"/ui/supply/sleeve/sleeve_%s.tpc"` with table_row(0x90, 0x10, id)+4 = "001".."342"), 12 deck holder ...
- Cache API (rcx = mgr+8): 0x1400693d0 request(id, bank, 0, ...), 0x140069380 loaded?(id, bank, 0), 0x140069260 get(id, bank, out
  texture*), 0x140069500 release(id, bank). Loader 0x140069b10 calls path_fn(id, bank, sub, buf, 0x80) then 0x140066a10 loads it.
- **Key = (bank, sleeve id). Two decks on the same sleeve id share ONE texture object.** So swapping the GPU texture of a real
  sleeve would also paint the opponent's cards on MY screen whenever they use the same sleeve (very common: 0x58 default).
  -> use a FAKE sleeve id for my side (own cache entry), never a real one.

### Q1: where each fighter's sleeve is read in a fight; network
- Every fight read goes through the deck record of the fighter: fighter_of(side)+0x118 = deck record (save layout),
  main sleeve getter 0x1402cec20 = record+0x144, sub sleeve getter 0x140190530 = +0x148 (setters 0x1402d03e0 / 0x1402d04b0).
- **Card backs**: card model setup 0x14033ebc0 (callers 0x14034b325 / 0x14034b74f): owner -> fighter_of -> zone 0x1401174a0:
  0x10/0x12 -> sub sleeve (0x14033ee26), 0x15 -> fixed 0x114, else main (call at **0x14033ee18**); value at [rsp+0x28] ->
  [cardview+0x14c] and CardModel wanted +0x1ec (0x1402813c0). CardModel vf13 0x140281000 requests supply bank **4** id +0x1f8,
  texture -> +0x218, bound to material ".*card_back.lcmtl" (0x14006cb10).
- **Deck pile**: FightAnimField vf12 0x14034cb80: fighter_of(side)->+0x118 -> main getter (call at **0x14034d168**) ->
  FightAnimDeck +0x198 (0x14010fa10); FightAnimDeck vf13 0x14010f6f0 loads bank 4 id +0x19c -> +0x190.
- Network: the online kind-2 message is player_record_to_flat 0x140358a10 = the whole deck record (save format) incl. +0x144 /
  +0x148, so the opponent's game draws whatever id the record holds. Compact decks (fighter log / ranking, 0x1402b66f0) reset
  sleeves to 0x58 / 0x2a. -> **Never change the record; swap only at the two local read sites above** (a fake id there never
  leaves this PC). The opponent's own screen is then untouched by construction.
- Do NOT substitute at: 0x14037b8d0 (sleeve NAME text = 0x4b0 + id), deck_accessory_pick 0x1401c99cb/0x1401c9a11 (swap logic),
  0x140285c6e (deckinfo for lists, also used by room screens 0x140207b50..0x14021c160 -> could reach the room negotiation).
  Menu sleeve pictures come from other supply requests (bank 4: 0x14035be61, 0x1401e9258, story 0x1403882c0; bank 5:
  0x14035ab9c / 0x14035ae13 = sleeve menu list via +0x42b0 records) -> menu work depends on the UX choice.

### Q3: .tpc of a real sleeve + the texture object
- `/ui/supply/sleeve/sleeve_001.tpc` (343 files, 000-342): 2NBF with one page `sleeve_001.dds` = **uncompressed RGBA8 DDS
  1024x1024, 1 mip** (4,194,592 B). No BC compression, no mips -> a PNG maps 1:1 (resize to 1024x1024, R8G8B8A8_UNORM).
- Texture object lgx::LgxTextureWin (vtable 0x140861638): path text +0x70 (facehq), format +0x118, w/h +0x11C/+0x120,
  **ID3D11Texture2D +0x150**, **SRV +0x170** (device slot 7 CreateShaderResourceView at 0x140484e27), UAV +0x178; created
  in 0x140484b30 under the lgx lock [g_lgx_system+0x6c0]; facehq's three completion sites (rbx = texture) see it after.
- Files come only from packages: path_hash 0x1403b03b0 (skins.c sk_hash_hook) -> (full, stem) lookup. No loose files.

### Plan this gives (runtime PNG, no rebuild of packages)
1. Fake ids SL_BASE+n for `custom_sleeves\*.png` (n = file index). Call-site redirects (rel32 -> near thunk -> C fn with the
   getter ABI) at 0x14033ee18 and 0x14034d168: record has `sl=<png>` in vgdd2_accessory_art.txt -> fake id, else +0x144.
   **Gate by side too**: only when that fighter is ME = fighter+0x10C thinker type 0 (User; 1 AI, 2 Net; replays and
   spectating = Net) AND the key matches. The N+fnv(name) fallback key alone would match an opponent deck with the same name.
2. supply_texture_path wrapper (swap the pointer at [0x140bfd270]+0xE8 or hook entry): bank 4/5 + fake id ->
   "/ui/supply/sleeve/custom/<n>.tpc"; sk_hash_hook gets one more step: that path -> hashes of sleeve_000.tpc (real file loads).
3. facehq's fh_cb (chain, no 2nd hook): texture path "*/supply/sleeve/custom/<n>.tpc" -> create Texture2D + SRV from the PNG
   (WIC decode once, cached), release + replace +0x150 / +0x170, keep w/h 1024.
4. First build logs: every bank-4/5 request with a fake id, every custom path load (texture ptr, w/h, swap ok), per side at
   the two read sites (side, record key, real id -> fake id).

### Costs of the two UX options (advisor 2026-11-25, for the user question)
- (a) extra entries in Main Sleeves (list 1): a pick goes through deck_accessory_pick -> deck_set_setting1 = record+0x144 ->
  the save (shared with the Super install) and player_record_to_flat (online). So list 1 needs a select intercept (store
  `sl=` in vgdd2_accessory_art.txt, keep the real id), the Main/Sub swap code 0x1401c99cb-0x1401c9a49 handled, and the
  screen readers 0x1401cb666 / 0x1401ccb58 / 0x1401cd42d answering the pick (check mark, preview, SETTING UP strip).
- (b) an 11th tab "Custom Sleeves": egalt grew the screen object and the list relocation for exactly 10 lists -> a second
  round of object growth (+0x8fd0 array to 11, all switch hooks idx 10) - the risky part of egalt.
- Scope: main sleeve only first (sub sleeve +0x148 is used by zones 0x10/0x12 at 0x14033ee26).
- Later checks (after the choice): xref cardview+0x14c, CardModel +0x1e4..+0x1f8, FightAnimDeck +0x198/+0x19c for other
  table_row(0x90,0x10,id) users (fake id past the table end); LgxTextureWin slot 4 passes [rdx+0x38]/[rdx+0x40] (DDS bytes?)
  -> maybe a memcpy of the PNG pixels before creation instead of a GPU swap; deckinfo +0xc0 (0x140285c6e) network or not.

## 2026-11-25 user chose (a) extra Main Sleeves entries -> BUILT in bench_sleeves (engine csleeve.c), self test 0 failed, NOT pushed / installed

- Files: bench_sleeves/engine/csleeve.c (new), egalt.c (EgPick.sl + " sl=" in vgdd2_accessory_art.txt; eg_sw_route calls cs_sw for list 1),
  vgdd2_engine.c (proto / include after egalt.c / install after install_egalt / self test); bench_sleeves/addon/make_addon_engine.py
  (OUR_FILES += csleeve.c, egalt_files() wires it). Bench build on DZ-BT12.3.2: 10.6.208+vt75, sha1 B4B7F916..., 0 failed
  (one earlier run had the exe mapped LOW: 28 known near-allocator FAILs of other files, see egalt note).
- Player: PNGs in <game>\custom_sleeves\ (any size/WIC format; scaled to the sleeve texture 1024x1024), sorted by name, read
  once per game start. They are the last entries of Main Sleeves; pick = `sl=<file>` (spaces as '|'); a real sleeve pick drops it.
- Fake id = table_count(0x90,0x10) (343 on this package) + file index. Hooks: supply_texture_path entry (hook, 16 B),
  sk_hash_orig chained (custom path -> sleeve_000.tpc hashes), LgxTextureWin slot 4 entry mid hook (17 B; memcpy PNG pixels into
  [load+0x38] when size == w*h*4), owned list 1 0x1401c8f50, preview name call 0x1401cb7fb, getter calls 0x1401cb666 /
  0x1401ccb58 / 0x1401cd42d (screen) + 0x14033ee18 / 0x14034d168 (fight, thinker +0x10C == 0 only) - all near/mid hooks
  (registers kept: LTCG callers may keep values in volatile regs across the getter).
- WIC lesson: the Fant scaler hands back BGRA -> scale FIRST, convert to 32bppRGBA LAST (self test caught the R/B swap).
- Not covered yet: deck list thumbnails / other menus outside CHANGE ACCESSORIES; sub sleeves; Detail panel name.
- Guesses the first in-game run must confirm (log lines "csleeve: ..."): +0x70 holds the requested custom path when slot 4
  runs ("sleeve texture ... loads"), the sleeve .tpc goes through slot 4 ("drawn into texture"), fight reads per side.
- Review round (same day): fake-id fields checked: cardview +0x14c (written 0x14033ee66; no FightAnimCard vtable fn reads it),
  CardModel +0x1ec/+0x1f8/+0x204 and FightAnimDeck +0x198/+0x19c/+0x1a0 are read only by their own vf13 / release / compare
  fns -> supply cache only (no table_row on them). CHANGE ACCESSORIES calls no save-flag setter (only owned/DLC reads).
  sleeve_000.tpc = same 1024x1024 RGBA 1 mip. cs_fill also takes a whole .dds load buffer (pixels after the 128/148 B header).
  Logs: custom/sleeve_000 texture loads own counter (40), hash redirect lines, fight reads 3 per site x side.
  Rebuilt: 10.6.208+vt75 sha1 1C72A4D3..., self test 0 failed. Install script for I: = output/addon/install_i_csleeve.ps1
  (backs up the CURRENT I: dll as dinput8.vt74.pre-csleeve.bak.dll, makes I:\Dear Days 2 Author\custom_sleeves\).

## 2026-11-25 ~14:45: IN MAIN + INSTALLED on I: (user "Yes, install it")
- lane.py bench push sleeves -> main (engine csleeve.c, egalt.c, vgdd2_engine.c; addon make_addon_engine.py).
- build_1_8_25_on_3_0.ps1 engine tristen (lane heavy) -> output/addon/engine_vt74 sha1 109B1997..., self test 0 failed.
- install_i_csleeve.ps1 (lane light, target I:): I:\Dear Days 2 Author\dinput8.dll = 109B1997...; backup
  dinput8.vt74.pre-csleeve.bak.dll = F7F0F680 (egalt slice C engine); empty I:\Dear Days 2 Author\custom_sleeves\ made.
- Testers' vt75 / pack zips NOT rebuilt. Waiting on the user's in-game check: drop a PNG in custom_sleeves, restart, pick it at the end
  of Main Sleeves, fight; send vgdd2_engine.log ("csleeve:" lines) if it does not show.

## 2026-11-25 ~15:20: round 2 ("-No Data-" fix) INSTALLED on I: (vt74 FE6BAF7F)
- User screenshot: the entry showed + check mark, picture "-No Data-". Log: path built, hash redirected 4x, but NO texture line at
  LgxTextureWin slot 4 (not even real sleeves) -> sleeves don't load through slot 4 / +0x70 had no "supply/sleeve".
- Cause: a loaded 2NBF registers each page as a global resource under its PAGE name (0x14025f7e0, 0x1403ad1f0 = data+0x10+0x8C*i);
  the cache finds the picture as "<file stem>.dds". sleeve_000.tpc read as sleeve_c00.tpc still had page "sleeve_000.dds".
- Fix: hook 0x14025e6f7 (cmp [rax],'2NBF'; rbx = file resource record, name at +0; rax = data): for our file, rename the page to
  sleeve_cNN.dds (same length) and copy the PNG pixels after the DDS header, in the loaded buffer. Slot-4 texture hook removed.
  Bench + Tristen self test 0 failed. Undo still dinput8.vt74.pre-csleeve.bak.dll (F7F0F680).

## 2026-11-25 ~15:40: round 3 ("it cuts off some of the image") INSTALLED on I: (vt74 C7B9B4F8)
- Round 2 worked (picture shows) but cropped: a real sleeve texture is 1024x1024 with the card only in the top-left 698x1016
  (alpha > 0, rounded corners; same on 000/001/088/200; rest alpha 0). Round 2 stretched the PNG over the whole 1024^2.
- Now: the card area = bbox of alpha > 0 in the loaded sleeve_000 pixels; the whole PNG is scaled (WIC Fant) into that area,
  RGB = PNG, alpha = PNG alpha x the original's alpha (keeps the corners); outside untouched. A square PNG is stretched to the
  card shape (offline preview in the scratchpad looked right). Self test 0 failed; undo still pre-csleeve (F7F0F680).

## 2026-11-25 ~15:50: user "yea that works" - custom sleeve shows in game (round 3, vt74 C7B9B4F8). Online (opponent sees the
default) not tested by the user yet; by design the record keeps the real sleeve. Testers' vt75 / pack not rebuilt.
