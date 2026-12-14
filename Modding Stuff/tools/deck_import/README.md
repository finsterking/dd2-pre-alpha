# Decklog deck import

Puts a deck from Bushiroad's Deck Log (https://decklog-en.bushiroad.com, or the
Japanese site https://decklog.bushiroad.com) into Vanguard Dear Days 2 by its
deck code. The game itself is not changed: the program adds the deck to the
deck library file while the game is closed. No browser extension is needed.

## Importing a deck

1. Close the game.
2. Double-click `DD2 Deck Import.cmd`.
3. Paste a Decklog code (`50Y33`), Decklog link, official recipe URL, or Decklog JSON into the box (a code or link on the
   clipboard is filled in for you).
4. Optionally pick a Decklog site (`Auto`, `EN`, `JP`), enter a custom deck name (up to 21 characters), or click **Preview**
   to inspect the deck before saving. Press **Import** to add it directly.
5. For Decklog codes, a small Decklog window shows the deck for a few seconds and closes by
   itself. The app then displays the deck's grade curve, trigger breakdown, card table, and any
   notes or problems, and adds the deck.
6. Switch to the **Library** tab anytime to browse, search, inspect, or safely delete decks already in your deck library.
7. Start the game: the deck is at the end of the ALL tab (and in its nation's).

A bare code tries the English site first, then the Japanese one; paste the
link to pick the site.

Official deck recipes work too, from both sites: paste a link like
`https://en.cf-vanguard.com/deckrecipe/detail/BSF2016_NAC_3` or
`https://cf-vanguard.com/deckrecipe/events/areacup2026_s2_kumamoto_1st`. No
window opens (the official sites serve plain JSON). A page can hold several
decks (team events have Player 1-3); each one is checked and added. G units
go to the G zone; the Energy Generator is left out (the game adds it).

Every imported deck is named after its ride line: the grade 3 of its ride
deck (vintage decks: their first grade 3, the deck picture too). A name over
the game's 21 characters keeps its part after the comma ("Fated One of
Unparalleled, Varga Dragres" -> "Varga Dragres"). Two decks on the same ride line get the same name: tick
"Add even with problems" to keep both. Replace also finds decks imported
before this under their Decklog title.

Cards are checked against Tristen's pack (`I:\Dear Days 2 Author`) when it is
there, otherwise against this Modded install. Both use the same deck library.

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
- The window is a native Edge WebView2 app (`pywebview`) with a local API server (`dd2_deck_import.pyw`) and a modern dark UI (`ui/index.html`, `ui/app.css`, `ui/app.js`) matching the `vgsim Studio` family. It shows the deck's grade curve, trigger breakdown, filterable card table (ride deck, main deck, G zone; ★ marks First Vanguard / Ace), notes in amber, problems in red, a multi-deck switcher for official team recipe pages, and a built-in Library browser with safe deletion.
- Refuses a deck with problems (missing cards, not 50 main cards, ride deck not
  grades 3-2-1-0, a card whose mod is turned off) unless "Add even with
  problems" is ticked; refuses a deck that is already in the library.
- Appends the deck to `%USERPROFILE%\Saved Games\VGDD2\DeckLibrary\library.bin`
  (donor engine deck library). The old file is copied to `history\` first.
  The save file and the game archive are never written.
- Errors go to `dd2_deck_import.log` next to the program.

Command line (same rules, deck JSON from a file or the clipboard):
`python -I decklog_import.py [deck.json] [--name NAME] [--dry-run] [--yes] [--force]`;
`python -I decklog_import.py list` lists the deck library.

## Files

| file | what |
| --- | --- |
| `DD2 Deck Import.cmd` | starts the program (`pythonw -E -X utf8`) |
| `dd2_deck_import.pyw` | native `pywebview` window + local HTTP API server + background worker |
| `ui/index.html`, `ui/app.css`, `ui/app.js` | modern dark frontend (Import workspace, Grade/Trigger analytics, Library browser) |
| `decklog_fetch.py` | reads one deck in a small Decklog window (pywebview) |
| `decklog_import.py` | card matching, deck record, library file, inspection & removal; also a command-line tool |
| `bookmarklet.txt`, `decklog_bookmarklet.js` | spare: a bookmark that copies a deck from its Decklog page; with deck JSON on the clipboard, Import uses it directly |

## Not done

- Export (making a Decklog code from a game deck): that publishes a public
  deck on Bushiroad's server; planned separately.
- Side cards in `sub_list` that are not G units are reported, not imported.
- Buddyfight (2026-11-14, mods/dz_tb_buddyfight): the buddy in Decklog slot `grade_p3` becomes a 5th ride card and the
  Gauge Zone (`grade_p2`) is left out, as the Super mod's deck list does; the deck gets nation 19 (no deck-list tab:
  it shows in ALL). Buddy Call itself is vgsim only so far (text in the game).
- Also from the Super Deck Builder copy: "10th anniv" names match "10th anniversary", a name that is both a Standard
  and a Vintage card keeps the entry's own format, and old 46 + 4 lists get the ride cards in the main deck too.

Notes: `../../notes/tools_ports/deck_import_export_decklog_20261027.md`. An in-game IMPORT
button and a Tampermonkey userscript were built and removed again on
2026-10-27 at the user's request.
