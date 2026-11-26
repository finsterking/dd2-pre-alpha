VGE-MT01 **Rise to Royalty** (EN print of DG01), Royal Paladin Mega Trial Deck. Fan contribution by Tristen.

**What's in it**
- `cards/mt01`: the 7 cards the game lacks (MT01/001, 006, 007, 010, 011, 012, 013), ids 29901-29913, rows in BT09's table. No new name parts, no choices, no pinned labels. `_data/registry.json` claims the ids.
- `art/mt01/printed`: official EN card images (LFS).
- `packs/packs.json`: shop trial deck **MT01**, index 132 (= 100 + its vintage recipe row, after TD13), vintage recipe 171, 500 VP, tab 5. The 50 cards are the 7 new ones plus 10 reprints by their retail / BT10 codes. Box art `packs/mt01_deck.png`.
- No engine change.

**How the abilities were made**
They are encodings of the DD2 Super mod's DG01 rows, hand-checked against the card text. Here each one is a retail `from` + `set`, built byte-equal to that row with `modtool.build_ability`. The 10 base rows are unpatched retail rows (same in the retail game and in a DZ-BT12.1.5 install, and in none of `cards/` or `text_fixes.json`). These are the rows our testers have played in the tester pack.

**Checks (no game launched)**
- `modtool.py build-card cards/mt01 --dry-run` on the retail game: 7 cards, 45 files built, nothing written.
- Deck: 26 retail vintage recipes + TD08-TD13 → index 132; 50 cards, every code known, recipe 171 unique.
- Not run: `make_package.py` / `install.exe check`. They need a game with the cards installed.

**Note on deck order**
In English release order, TD14, TD16, TD17 and G-TD01-05 came before MT01. Their PRs still have to choose where they go in the deck list: before MT01 (release order, but MT01's shop row moves) or after it (saves stay put).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
