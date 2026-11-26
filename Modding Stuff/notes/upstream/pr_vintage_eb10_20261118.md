Vintage **EB10 Divas Duet** (Aug 2014). Fan contribution by Tristen.

**What's in it**
- `cards/eb10` + `cards/eb10_sp`: 86 cards, ids 16801-16968. That is 35 cards in B and W prints (same name, so one 4-copy limit) plus S01-S08 in B/W. Rows go in BT09's table. `_data/registry.json` claims the ids and the name part; `_data/coverage_eb10.md` says how each ability is built.
- Name part **407 "Duo"**, declared on EB10/001B. It is the only part EB10's rows use. 404-406 are kept for FC02 / BT16 (our tester pack already uses those numbers); build-card fills them with fillers until then.
- `art/eb10/printed`: official EN + JP card images (LFS).
- `packs/packs.json`: EB10 booster, tile 71, after BT15. It sells for 200 VP on tab 10 (like EB06-EB09), with rates copied from EB05 and the logo + pack art. D-PR-2025 / CUSTOM move to 72 / 73.
- Engine **v10.6.153**: `g_extra_shop {71, "EB10", 200, 10}`, `EXTRA_SHOP_MAX` 21 → 22, plus a README paragraph. No new engine code: the only engine number in the rows is condition 1064 (`diffnames.c`, already here since BT15).

**Checks (no game launched)**
- All 128 ability rows, built with `modtool.build_ability` on the retail game, are byte-equal to the rows our testers have installed (tester pack 1.8.12 on DZ-BT12.1.5).
- `modtool.py build-card cards/eb10 cards/eb10_sp --dry-run`: 86 cards, 440 files built, nothing written.
- `engine/build.bat test` in a scratch copy: 3457 ok, 1 failed. The failure is "deck filter: index inflated, icon.tpc read from its pack", which needs the game's data.lpkg next to the dll.
- Not run: `make_package.py` / `install.exe check`. They need a game with the cards installed.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
