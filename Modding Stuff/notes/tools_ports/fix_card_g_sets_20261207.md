# fix_card.py: one-card hot fixes on I: for G cards (2026-12-07, pack-2 session)

User: "i thought it was supost to be easy to do card bug fixes with out redoing the hole mod?" The Gyze fix (one set) had
gone through a full re-pack + install (~40 min pack/checks + 1100 s install). `tools/addon/fix_card.py` (2026-11-18) was
meant for this but had fallen behind: it skipped every per-card step the pack gained since (badge shift, name part / race
remaps, Legion heart row, end-of-turn rows, GB / Counter Charge pins) and set up the author's modtool the 11-18 way.

## Use

    C:/Python314/python.exe -E -X utf8 tools/addon/fix_card.py CODE --dry-run    # ~15-20 s, game may be open
    C:/Python314/python.exe -E -X utf8 tools/addon/fix_card.py CODE              # game CLOSED; writes only that card
    C:/Python314/python.exe -E -X utf8 tools/addon/fix_card.py --parity          # ~60 s, no game access

Flow for a card bug: fix the spec in sets/<set>/cards -> rebuild the set (its test mod: the remaps and pins read its built
rows; fix_card refuses a spec newer than the built rows) -> vgsim tests -> `fix_card CODE --dry-run` -> game closed ->
`fix_card CODE`. The next pack picks the fix up from source (nothing to carry over).

## What changed

- `make_tester_addon.py`: main()'s per-card steps moved verbatim into `card_conv(...)`; `built_rows_of(mod)` and
  `badges_of(author)` split out the same way. Each pack now writes `Tristen's Install/build_env_<version>.json` (author package
  + every VGDD2_ADDON_* env except OUT) beside the zip (not shipped). 1.8.50-T's file was written by hand from
  build_1_8_50.ps1 + run_1_8_50_T.ps1 (trap found by --parity: HEART_MODS = the literal list + "," + C3_READY).
- `fix_card.py`: `Packer` loads make_tester_addon with that env and calls card_conv; install folder pinned to Tristen's
  Install; the build runs inside `addon_install.run_theirs_here` with `fanmod_install.main` swapped for the one-card build,
  so the installer's own setup (badge widths, super / token rows, pair lookup, bundle map, atlas + nav limits) applies with
  no private copy; `--dry-run` builds the NEW spec from a `_dry_` copy beside it (removed after) and prints how many
  rebuilt files are byte-identical to the installed ones; `--parity` regenerates every shipped add-on card.
- Backups of both files before the change: output/backups/fix_card_upgrade_20261207/.

## Proofs (2026-12-07, I: = 1.8.50-T with g_bt14 0.1.20)

- `--parity`: 3931 same, 11 differ, 1 skipped (G-BT14B/001, Gyze's back face). The 11 are cards other sessions edited
  16:26-16:29 and rebuilt after the pack (G-TD09/001, G-BT09/037, G-CHB01/040, G-FC04/036, G-BT12/009, G-BT12/S07,
  G-BT13/073, G-BT14/005 Heritage, G-CB07/002, /013, /S01): new work for 1.8.51-T, not a conversion difference.
- Dry runs of unchanged cards G-BT08/018 (super / badge / EOT), G-BT13/015 (super / badge / CC), G-BT11/028 (Legion heart
  row): every rebuilt file byte-identical except the ability table, which holds the same 11025 rows in another order (the
  author's build_card places a rebuilt card's rows anew; his in-place update does the same).
- Side pack (main() after the split, into H:\claude\side_pack_1_8_50_T, 16:48-17:21) vs the frozen 1.8.50-T: 12156 files, none
  only on one side; 17 differ = 12 cards edited after the pack + ADDON-README (new set versions) + part_moves.txt / super_rows.json
  (rows of those late cards) + G-CHB01/002, G-FC04/003 (their sets' first cards: name part 534 Blademaster added in the 16:36
  rebuilds). All from post-pack rebuilds; the split changed nothing. The RP DLC: 39 files, all the same.
- Name-part guard (added after the side pack): put_spec refuses a card whose set's mod declares a part no installed spec
  declares (a one-card fix carries the installed name parts only). Self-check: passes 534 (already declared by G-BT12/104 ...),
  flags it once removed from the installed set.

## Limits

Our add-on cards only (not his cards, not addon/replace, not flip faces); a card needing a newer engine than the installed one
waits for the pack; the shareable zip is not rebuilt; each fix appends tables to the mod pack until the next full install.
