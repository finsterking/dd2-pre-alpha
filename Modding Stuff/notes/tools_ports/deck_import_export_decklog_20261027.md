# Deck import/export mod — Decklog codes (2026-10-27)

## Game side
Source: `modloader/native/donor_v20_deckfilter.c`.
- 100 deck slots at 0x140C97160 (= save body +0x4010), record 0x258:
  +0x000 main deck, +0x0F0 ride deck (u32 entries to +0x118), +0x118 name,
  +0x150 nation, +0x1D4 regulation (1 std / 2 vintage), +0x1F0 creation time (12 B, identity).
- Extra decks: %USERPROFILE%\Saved Games\VGDD2\DeckLibrary\library.bin
  ("VGDL", u32 ver 1, count, next id, rec size 0x258, slot hash; records with ids; history\).
  Engine appends unknown records at startup, never drops.
- To confirm: main-deck entry format, record id header, name encoding.

## Decklog (checked in the browser pane)
- Codes (<=10 chars) are keys to decks on Bushiroad's server; EN and JP sites have separate codes.
- Bare curl gets CloudFront 403; requests from the page work. Don't bypass.
- Import: POST /system/app/api/view/<CODE> body {} -> JSON deck_id, title, game_title_id,
  deck_param1 (VG: D Standard, V V Premium, P Premium, O Other), list / sub_list / p_list,
  entries {card_number, num, name, id (Decklog card id), rare, img}. Empty array = no such code.
- Export: POST /system/app/api/publish/<game_title_id> with {title, memo, deck_param1/2,
  no[], num[], sub_no[], sub_num[], p_no[], p_num[], p_slot[], token_id, token, ...} -> status OK + deck_id.
  no/p_no = Decklog card ids (via /api/search/<game>); token from create-page session (/api/create/).
  VG Standard ride deck = p_list, p_slot grade_0..grade_3. Other: check, draft, cardparam, suggest, edit, fork.
- VG game_title_id likely 1 (create?c=1); confirm.

## Design
- Import first: code -> view JSON -> card_number -> game id from current cache -> warn missing/mod-off -> append to library.bin (game closed).
- Export: publishes a PUBLIC deck on Bushiroad's server each time; ask per export; refuse decks with cards Decklog lacks (D-IB01, made-up codes).
- Delivery: external tool first, in-game buttons later.

## Import tool built (2026-10-27)
`Modding Stuff/tools/deck_import/` (README there): bookmarklet copies the view JSON in the browser
(plain Python requests get `[]`; mimicking a browser was refused as bot-check circumvention), then
`decklog_import.py` maps cards and appends to library.bin (backup to history\, game must be closed).
Confirmed with real deck 50Y33 (Dark States "HLL"): VG game_title_id 1; `list` = 50-card main deck;
`p_list` = ride deck in slots grade_3..grade_0 plus grade_p2 Energy Generator (skipped); numbers end
in `EN`, art variants `-R`. All 54 cards resolved (7 reprints by name). Game deck = 50 main u32 ids at
+0 and 4 ride ids at +0xF0 (G3..G0), high bit on ids = unknown flag (not set on imports); name max 21
UTF-16 chars; +0x1F0/+0x200 = 6 u16 time (y m d h min s); +0x1D8 accessories 0x27,1,1,1 default.
Written file passes the engine's load checks; old records byte-identical. User confirmed 2026-10-27: deck 50Y33 "HLL" shows in the game's deck list (real library, deck 38).

## In-game IMPORT built (2026-10-27, staged, not installed)
User wanted: paste a code in game. Built as: IMPORT button + Ctrl+V in the deck list (donor engine
`deckimport.c`, hooks in deckfilter.c) -> ShellExecute opens `https://<site>/view/CODE#dd2import[-any]` ->
Tampermonkey userscript `tools/deck_import/dd2-decklog-import.user.js` fetches the view API in the page and
puts `{"_dd2":"deck",...}` (or `{"_dd2":"error",...}`) on the clipboard -> the game polls
GetClipboardSequenceNumber (120 s), matches deck_id, maps cards (retail cardinfo_new.tbb + EN/JP card_text by
path hash 0x97545034 / 0x16138098 + modloader/cache/runtime/card_registry.bin), appends to df_lib, writes
library.bin, shows ALL last page. JP decks (505LH) work: JP numbers have no EN suffix, names matched against the
game's Japanese card names. Engine + loader rebuilt (loader pins engine hashes in donor_bt10_111_engines.h).
Staged and INSTALLED 2026-10-27: `output/staged_deck_import_20261027/` (backups in output/backups/before_deck_import_20261027/).

## Replaced by a program (2026-10-27)
User: "make a program that will do it instead and remove the import button". In-game IMPORT removed (all
three DLLs and sources back to before; verified by byte-identical rebuilds). New: window program
`tools/deck_import/dd2_deck_import.pyw` (tkinter, launcher `DD2 Deck Import.cmd`): code/link -> opens the
browser with `#dd2import[-any]` -> waits up to 120 s for the userscript's clipboard JSON (matching deck_id)
-> decklog_import.py build_deck / deck_record / Library -> library.bin. Game must be closed. Tested
headless on a library copy: 505LH added, duplicate refused, Decklog error shown, unrelated clipboard ignored.

## Program crash fixed (2026-10-27)
User: "when i import it crashes the program". Cause: Tk 9.0 `clipboard_get` segfaults on the userscript's
deck JSON (Japanese text) - reproduced in isolation (exit 139). The program now reads the clipboard through
Win32 (ctypes OpenClipboard / GetClipboardData CF_UNICODETEXT) and polls GetClipboardSequenceNumber; errors
and hard crashes go to `tools/deck_import/dd2_deck_import.log` (faulthandler). Full loop retested with the deck
put on the clipboard by another process (PowerShell): 505LH and 50Y33 added to a library copy, re-import
refused. Duplicate check now compares +0x000..+0x143 (cards + name): the game rewrites +0x144/+0x148.

## No Tampermonkey, no browser (2026-10-27)
User: "when i press import it opens the browser i dont want tempermonkey at all". Now
`tools/deck_import/decklog_fetch.py` (pywebview 6.1 + pythonnet 3.1.0, already in the user's Python 3.14 user
site, hence `-E`; Edge WebView2 runtime) shows the real deck page in a small visible window, runs the view
fetch inside the page, writes the deck JSON to a temp file and closes; the program reads that file. Profile
kept in %LOCALAPPDATA%\DD2DeckImport\webview. Timing: page ready ~4 s; end to end 50Y33 5 s, 505LH 13 s (EN
miss then JP), missing code 6 s. Userscript deleted. Visible window on purpose: it is the user looking at
Decklog's own page, not a hidden scraper.

## 2026-10-28 fixes
- WinError 32 on the temp deck file: decklog_fetch.py writes `<out>.part` then os.replace; dd2_deck_import.pyw deletes it
  quietly (remove_quietly; sweeps dd2_decklog_* older than 1 h). Tested with 2MS9F.
- G ZONE: deck record +0x15C = G zone card ids (u32, no count, zero-padded; 16 slots kept, +0x1AC held another value in
  a vintage deck). Found from a deck the user saved in game with 4x D-SS09/017 + 4x D-SS09/018. decklog "sub_list"
  cards that are G units (master +0x3C = 22) go there; other side cards are reported. Tested with JP deck 3VQTC
  (12 G cards: Mujinlord x4 incl. SEC01, Mukuro x4, Maguntenbu x4).
- Mod cards' JP names: the registry only has English text, so decklog_import reads mods/*/data/cards.json text.jp.name;
  make_mod.py now writes text.jp (name/reading/flavor) from the specs (tools only; presets/registry unchanged).
  mods/dzbt12/data/cards.json got them added in place (22 cards).
- mod.json "decklog_aliases" {other printing: card number}: dzbt12 maps JP D-PR/1386 -> D-PR/1002 (Dinofest; the JP
  D-PR/1002 is a different card).
- Not importable: DZ-SS04/GCR25 (Buddyfight collab card, not in the game).

2026-10-31, deck 704XX: resolve() now compares names: card numbers are not unique across printings (English DZ-BT11/EX31 = our DZ-BT09/EX31; English D-PR/388 = our D-PR/541). Name mismatch -> the card with that name, else the number with a "check this card" note. DZ-BT13/088 Durable Pacifist added to mods/pr as id 17201 (sets/pr/_data/build_mod.py), rows from DZ-BT01/054. The rest of DZ-BT13 is not in the game.
