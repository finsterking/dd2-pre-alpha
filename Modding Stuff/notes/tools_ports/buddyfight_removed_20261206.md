# Buddyfight REMOVED from our engine (2026-12-06, bf-removal session)

User 2026-12-06: "also remove all the buddyfight code from our stuff as well so it dont happen agion". This came after PR 23
shipped our tester engine and broke the author's Monster Strike collab. Buddyfight is now **REMOVED, not parked**. Before
this, the dispatch was cut since 1.8.11, but buddyfight.c was still compiled and installed: Soulguard / retire / move
hooks, gauge keep, Arms events, the Buddy Soul scan and the sealed.c token hunk all ran in every shipped DLL.

## What changed
- `engine/src`: `buddyfight.c` and `bf_buddy_ids.h` are deleted.
  - `vgdd2_engine.c`: every `bf_*` prototype, dispatch line, include, install, reset and self-test line is gone (59 lines).
  - `sealed.c`: `bf_tok_choose` and `bf_edit_codes` are gone.
  - `dzbt11_e2.c`: the action 927 play check is gone.
  - `dzbt10_e3.c`: now the author's file (ours only added Link Attack's paid cards).
  - `approxfix.c`: `AF_SLOTS` is back to 8, as in the author's file. Slots 8-31 and the 26+ "fight slot" were Buddyfight-only;
    no row in sets/ or source/mods uses a slot above 7.
  - `abilitypool.c`: kept. It is a general rule for mod ids from 8721 up; only its header was reworded.
  - `egalt.c`: the `BF_RIDE_DECK` fallback define is the same as the author's.
- **Action 917** (G-BT02/051, "cannot be retired by your card effects") used to ride on buddyfight.c's Soulguard
  retire_allowed hook. `gc1_live.c` now has its own detour on 0x140115110 (`install_gc1_live`) and self tests through it
  (`917: retire_allowed detour installed / refuses your own effect / lets the opponent's effect retire it`).
- `output/engines/engine_g_test`: same changes.
  - The scratch compile is clean.
  - The link still fails on `dzbt11_e4.c` -> `dzbt13_e5_perx`, the author's function, which that tree has never had. This
    is older than this change.
- `tools/addon/make_addon_engine.py`:
  - Removed: the `BUDDYFIGHT` / `BF_DISPATCH` switch, all Buddyfight hunks (prototypes, include, install, reset, self
    test, filters 920-924, actions 922-943 / 26, events 920-940, Arms / Buddy Soul event-core lines, bf_cost_setup, the
    sealed.c / dzbt11_e2.c hunks), and buddyfight.c, bf_buddy_ids.h and dzbt10_e3.c from OUR_FILES.
  - The partalt / egalt anchors now sit on the abilitypool prototype.
  - New `no_buddyfight(src)` guard after `patch()`: the build stops if any buddyfight file or `bf_*()` call is back.
- `tools/vgsim`: the private Buddyfight model is removed (see the vgsim section of the hand-over).

## Builds (vt115 Tristen / vt116 testers, title still 1.8.46(-T))
- vt115 sha1 `2D7CF5EBBB46BAC9F9C905D1B02C9EC7BBDC8F01`, vt116 sha1 `0EF9D17ACA701D1BC83FCA7E4F6833FDF7F4D12A`.
  Both self tests: 0 failed.
- Self-test lines compared with vt113 / vt114:
  - lost: the 39 `buddyfight:` lines and the old fight-slot line;
  - new: the 3 action-917 detour lines.
- "buddy" in the DLL: 9 hits (was 100). They are all in the author's own files: collabnat.c and ranked.c are byte-identical
  to his, and egalt.c's Buddyfight self-test strings are his lines. They can't reach 0 without editing his code.
- Testers' zip `Tester Pack\Testers Install\VGDD2-Vintage-Addon-1.8.46.zip` (the 07:05 build) and its folder: engine vt114 ->
  vt116, addon.json `engine_version` and README updated. Tool: `output/addon/refresh_engine_zip_20261206.py`; the old
  files are in `output/addon/engine_backup_*`.
- Tristen's `VGDD2-Vintage-Addon-1.8.46-T.zip` + folder: vt113 -> vt115 the same way, so a re-install does not bring it back.

## Not done (follow-ups, need a pack + exe rebuild)
- `make_tester_addon.py` ~1119-1142 still ships the 80 nation-19 text fixes (Buddyfight name, races 99-240).
- `addon_install.py` still has the Buddyfight flag / emblem icon step and the third-race notes.
- `name_part_mod_jp.h` still holds the Buddyfight name parts 600+ (data rows, not code).
- `collabnat.c` (nation 19 entry): that file is the author's now, so it was left alone.
