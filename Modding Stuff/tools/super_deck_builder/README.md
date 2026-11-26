# Super Deck Builder

Copy of `../deck_import` (2026-11-12) set up for the Super mod at `F:\DD2 Super mod`:
cards come from that install's own `app/data.lpkg` (28,895 cards, no mod loader).
Start it with `Super Deck Builder.cmd`; `--game` still picks another install.

**Shared deck library:** the Super mod and the main modded install both use
`Saved Games\VGDD2` (library.bin and SV_000), and their card numbers differ
(2,211 ids are other cards, ~19,900 Super cards don't exist in the main install).
A deck added here also shows in the main install's ALL tab, with wrong or
missing cards there. Play it only in the Super mod.

---

Puts a deck from Bushiroad's Deck Log (https://decklog-en.bushiroad.com, or the
Japanese site https://decklog.bushiroad.com) into Vanguard Dear Days 2 by its
deck code. The game itself is not changed: the program adds the deck to the
deck library file while the game is closed. No browser extension is needed.

## Importing a deck

1. Close the game.
2. Double-click `Super Deck Builder.cmd`.
3. Paste a Decklog code (`50Y33`) or deck link into the box (a code on the
   clipboard is filled in for you) and press Import.
4. A small Decklog window shows the deck for a few seconds and closes by
   itself. The program then lists every card, how it was matched and any
   problem, and adds the deck.
5. Start the game: the deck is at the end of the ALL tab (and in its nation's).

A bare code tries the English site first, then the Japanese one; paste the
link to pick the site.

Needs Python with `pywebview` (installed in this PC's user Python; elsewhere:
`python -m pip install --user pywebview`) and the Microsoft Edge WebView2
runtime (part of Windows 11).

## What it does

- Decklog's server answers only requests made from its own pages, so
  `decklog_fetch.py` opens the deck's real page in a visible window (Edge
  WebView2) and asks for the deck from inside that page, as the page itself
  does. Its browser profile (cookies, cache) is kept in
  `%LOCALAPPDATA%\DD2DeckImport\webview`.
- Matches card numbers to the game's cards: the retail card table in
  `app/data.lpkg`, plus the cards of the mods that are turned on
  (`modloader/cache/runtime/card_registry.bin`). `...EN` numbers and art
  variants (`-R`) map to the same card; reprints and printings the game lacks
  map to a card with the same English or Japanese name (shown as notes).
- Ride deck = Decklog's `grade_3`..`grade_0` slots. Other slots (the Energy
  Generator crest, `grade_p2`) are skipped: the game supplies them.
- Triggers the game lacks (collab EX cards, D-PR promos, 10th anniversary
  printings) get stand-ins: the card's DingDongDB page says which trigger it
  is, and the deck gets plain game triggers of that kind from its own nation
  (no ability text, at most 4 copies per name), shown as notes. Other missing
  cards stay problems, with DingDongDB's type and grade. Answers are cached
  in `dingdongdb_cache.json`.
- A deck that came in short (added with problems before the stand-ins
  existed): import its code again with "Replace my deck with the same name"
  ticked (command line: `--replace`). The library deck with that name gets the
  new cards and keeps its creation time; if it is in one of the game's 100
  deck slots, that slot in the save (SV_000) is replaced too, as
  `vintage_decks.py fix-first` does. Save + library are copied to
  `Modding Stuff/output/backups/decks_before_replace_*` first. In-game edits
  of that deck are lost. Without Replace, a second deck with the same name is
  refused unless "Add even with problems" is ticked.
- Vintage decks (no ride deck): the grade 0 that is not a trigger becomes the
  deck editor's FIRST VANGUARD (record +0x1AC) and the deck picture is its
  first grade 3. With several such grade 0s the first is used and a note says
  so. G units in Decklog's side list go to the G zone.
- The window shows the deck as a table (ride deck, main deck, G zone; the
  first vanguard is marked ★), notes in amber, problems in red. Colours are
  vgsim Studio's.
- Refuses a deck with problems (missing cards, not 50 main cards, ride deck not
  grades 3-2-1-0, a card whose mod is turned off) unless "Add even with
  problems" is ticked; refuses a deck that is already in the library.
- Appends the deck to `%USERPROFILE%\Saved Games\VGDD2\DeckLibrary\library.bin`
  (donor engine deck library). The old file is copied to `history\` first.
  The save file and the game archive are never written.
- Errors go to `super_deck_builder.log` next to the program.

Command line (same rules, deck JSON from a file or the clipboard):
`python -I decklog_import.py [deck.json] [--name NAME] [--dry-run] [--yes] [--force]`;
`python -I decklog_import.py list` lists the deck library.

## Files

| file | what |
| --- | --- |
| `Super Deck Builder.cmd` | starts the program |
| `super_deck_builder.pyw` | the program (window) |
| `decklog_fetch.py` | reads one deck in a small Decklog window (pywebview) |
| `decklog_import.py` | card matching, deck record, library file; also a command-line tool |
| `bookmarklet.txt`, `decklog_bookmarklet.js` | spare: a bookmark that copies a deck from its Decklog page; with deck JSON on the clipboard, Import uses it directly |

## Not done

- Export (making a Decklog code from a game deck): that publishes a public
  deck on Bushiroad's server; planned separately.
- Side cards in `sub_list` that are not G units are reported, not imported.

Notes: `../../notes/tools_ports/deck_import_export_decklog_20261027.md`. An in-game IMPORT
button and a Tampermonkey userscript were built and removed again on
2026-10-27 at the user's request.
