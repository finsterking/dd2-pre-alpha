# Energy Generator + token art printings, Tokens tab type fix (2026-12-14)

User: "fix the token's and add more of them like plant token and get the rest of the energy gens from online and add
them then push the bug fix/new ones to the authers git".

PR: https://github.com/IyakoKumoko/VGDD2-Fan-Mod/pull/27 (#27, OPEN + mergeable; the repo moved from Shonagon-Sei to IyakoKumoko, old URLs redirect; branch `egalt-token-eg-printings`, worktree `authors_repo/wt-tokeg`, off his caabda8a = DZ-BT14.0.1).
PR text: `notes/upstream/pr_eg_token_printings_20261214.md`. Builder: `tools/mod_pipeline/make_upstream_tokeg.py`
(`cards`, `engine VERSION`, `check`). Sources (DingDongDB pages, scans, dry-run logs): `output/tokeg_sources/`.

## The bug fix
The Zerith deck's Tokens tab offered the DZ-BT14/016 unit arts for the D-PR/1673 token. The cause: eg_printings
listed every card with the same name, so a unit could become the token's art. Now a printing must have the same name
AND the same master type.
- Our engine/src/egalt.c and the add-on build (make_addon_engine.egalt_files, adopt-1400) have the one line.
- The PR also fixes the self test, whose fakes 600 / 700 are real units. The add-on build does not have that test edit,
  so it shows 2-3 FAIL lines; only the test is wrong. Note: side-session-notes/egalt_selftest_note_20261214.md.

## Cards added (ids 27766-27797, all art-only printings of the game's own card)
**Energy Generator, 24 (base DZ-SD01/005).** The game had 7; it now has 31.

| JP promo | EN face |
|---|---|
| D-PR/851 | BCS2425/VGS04 |
| D-PR/852 | BSF2025/02A |
| D-PR/853 | BSF2025/02B |
| D-PR/854 | BCS2425/VGS08 |
| D-PR/855 | BCS2425/VGS03 |
| D-PR/856 | BSF2025/05 |
| D-PR/907-912 (撃墜王 2024; scans only 350x240 everywhere) | JP print |
| D-PR/1552, 1553, 1685, 1686 (DELUXE 2025 characters) | JP print |
| D-PR/1557-1562 (撃墜王 2026) | JP print |
| D-PR/1671, 1892 (VG 15th) | JP print |

**Tokens, 8:**

| Card | Base | EN face |
|---|---|---|
| D-PR/516 Plant | D-BT05/T02 | D-PR/249EN (248EN has a SAMPLE stamp) |
| D-PR/1438 Plant | D-BT05/T02 | JP print |
| DZ-SS08/T02 Plant | D-BT05/T02 | DZ-SS10/T02EN |
| DZ-PS03/T02 Plant | D-BT05/T02 | DZ-PS03/T02EN |
| V-EB03/T02 Plant | D-BT05/T02 | V-EB03/T02EN |
| V-EB10/T02 Plant | D-BT05/T02 | V-EB10/T02EN |
| D-PR/1240 Shadow Army | D-BT01/T01 (texture_base DZ-BT07/T02) | JP print |
| D-PR/1677 SYSTEM CODE: X-ceed | DZ-BT04/T02 | JP print |

Sources:
- DingDongDB card pages (all printings of DZ-SD01/005 and of each token the game knows).
- JP faces: official cf-vanguard.com scans. EN faces: en.cf-vanguard.com, except BCS2425/VGS03 / VGS04, which come from
  the DingDongDB CDN.
- Same-art prints (start deck / foil / SP reprints) were skipped; the list is in `_data/registry.json`.

**Left out:**
- D-PR/485 Dragontree and D-PR/1241 Infinity Eyes: the exe counts these markers by id (4401 / 7533), so a swapped art
  would stop counting.
- D-PR/1408 Destined Timepiece: its base has a row, and egalt only swaps a token whose rows equal the base's, so the art
  would show in the menu only.

## Engine v10.6.378 in the PR
- egalt.c: the type fix, EG_PMAX 24 -> 64, self-test stubs + a new check.
- replay.c: RP_ART_PMAX 24 -> 64.
- prprint.c: 25 rows (the Energy Generators -> 511 / set 40, D-PR/1677 -> 7532 / set 49).
- landscape_table.h: + 24 crests.
- cards/relations.json: 32 entries.
- make_package.py: the card folder.

## Checks
- His modtool dry-run: 32 cards, 172 files, 0 rows each, no warnings.
- pr_check: PASS.
- His engine build + self test on the retail exe: 0 failed.
- Cold review: run twice, its findings fixed.
- Not checked in game; nothing installed.

## Should our packs carry the new cards until he merges?
Recommendation: no. Carrying them needs the add-on engine to get EG_PMAX, the prprint rows, the replay cap and the
landscape entries as well (the list is in the side-session note). The ids are ours and stay the same after his merge,
so saved picks keep working. The type fix itself is already in the add-on.

## Later the same day: D-EX01/001 EX "Holy Shit! It's An Energy Generator" (user's picture)
The user sent this card as "missing from the energy gens". It is NOT an official card: there is no D-EX01 set on
DingDongDB or the official lists, and no web hit, so it is a fan-made custom (URR, 2023, artist unknown). It was built as
Energy Generator printing id 27798 from the user's 2000x1371 picture (halved to 1000x686, same face for every language):
prprint row, landscape entry, relations [[11162, 3]]. The dry-run is clean (33 cards). Local commit 613bccb2 is NOT
pushed: it waits for the user's choice whether a fan-made card goes into the author's PR 27.

## Decision (user, relayed 2026-12-14): "Wait for his merge"
Our packs do NOT carry the new Energy Generator / token cards until the author merges PR 27; no add-on change for them now.

## Pushed (user: "Add it to PR 27")
D-EX01/001 went into PR 27 as commit 613bccb2, after self test 0 failed (heavy lane 2) and pr_check PASS with 33 cards.
The PR description is updated: 33 cards (ids 27766-27798), 32 Energy Generators, the card is marked fan-made, and the author can drop it.
