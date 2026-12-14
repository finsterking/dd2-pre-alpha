Energy Generator + token art printings, and a fix for the Tokens tab listing unit cards (engine v10.6.378, Tristen)

## The bug (Tokens tab)
A deck with Great Magick Caster of Transitory, Zerith "Fantôme" got a Tokens tab that offered the DZ-BT14/016 unit
printings (016, FFR16, SR32, SEC08, DSR01) as art for the D-PR/1673 token. `eg_printings` listed every card with the
base's Japanese name, and D-PR/1673 is a token (master type 3) with the units' name. The pick is an id swap at token
creation (0x140137a73), so choosing a unit art would have made the token that grade 3 unit.

Fix (`engine/egalt.c`, one line): a printing must have the base's name **and** master type
(`eg_type_fn(id) == eg_type_fn(base)`, master +0x3C).

## More art choices
New folder `cards/eg_token_printings` (ids 27766-27798, `_data/registry.json`), added last in `make_package.py`'s card list.
Every card is an art-only printing of the game's own card: the base is that card, so it has the same name, type and rows
(build-card: 0 rows of their own). There are no new name parts, no labels and no token rows.

**Energy Generator (24, base DZ-SD01/005, rarity PR, copies 4 like D-PR/1199):**
- D-PR/851-856: VANGUARD CHAMPIONSHIP DELUXE 2024 characters. Their EN prints are BCS2425/VGS04, BSF2025/02A, BSF2025/02B, BCS2425/VGS08, BCS2425/VGS03 and BSF2025/05.
- D-PR/907-912: 撃墜王, one per nation, 2024. The scans are only 350x240 (the official site, DingDongDB and the Cardfight wiki all have that size), so the illustration crop is scaled to it.
- D-PR/1552, D-PR/1553, D-PR/1685, D-PR/1686: DELUXE 2025 characters.
- D-PR/1557-1562: 撃墜王, one per nation, 2026.
- D-PR/1671 and D-PR/1892: VG 15th anniversary prints.
- D-EX01/001 EX "Holy Shit! It's An Energy Generator" (id 27798): a **fan-made** custom card, not an official print (no D-EX01 set exists). The face is the picture the card was shared as, for every language. It is in the game as an Energy Generator printing (same name and rows). Drop `D-EX01_001_*` if you don't want it.

With the game's card and the six 2025 promos, the Energy Generator tab now has 32 arts.

**Tokens (8, copies 0):**
- Plant (base D-BT05/T02), 6 prints:
  - D-PR/516 (EN print D-PR/248EN)
  - D-PR/1438
  - DZ-SS08/T02 (EN print DZ-SS10/T02EN)
  - DZ-PS03/T02 (EN print DZ-PS03/T02EN)
  - V-EB03/T02 (EN print V-EB03/T02EN)
  - V-EB10/T02 (EN print V-EB10/T02EN)
- Shadow Army D-PR/1240 (base D-BT01/T01; `texture_base` DZ-BT07/T02 because the base has DD1 LTXF faces).
- SYSTEM CODE: X-ceed D-PR/1677 (base DZ-BT04/T02).

Cards with no EN print use the JP print for every language, as in D-PR/1496. The JP faces are the official
cf-vanguard.com scans. The EN faces are the en.cf-vanguard.com scans, except BCS2425/VGS03 and VGS04, which come from the
DingDongDB CDN because the official site has no copy. Energy Generator faces are rotated like `make_reprints.py` does.
`_data/registry.json` lists the source of every card and every print that was skipped because it reuses an art the game
already has.

**Left out on purpose:**
- The Dragontree promo D-PR/485 (EN D-PR/230EN) and the Infinity Eyes promo D-PR/1241. The exe tests these two markers by card id: 4401 and 7533 in `field_marker_badges`' counts 0x140126d00 / 0x140126db0, and at 0x1400ee630, 0x140127490, 0x140127600, 0x1402d70f0 and 0x1402e1460. A printing made in their place would stop counting.
- The Destined Timepiece promo D-PR/1408. Its base has a row (CONT, with self-references), and egalt.c makes a token as the picked printing only when the printing's rows in the fight token table equal the base's. It would show in the menu only.

No id tests were found for Shadow Army 1120 or X-ceed 7532 (only the AUTO-order case your T02X note names). For Plant, the exe passes 2890 to calls such as 0x140168840 (a name taken from id 2890, then compared), so printings with the same name match, as with DZ-BT10/T02.

## Engine v10.6.378
- `egalt.c`:
  - Same-type printings (the fix above).
  - `EG_PMAX` goes from 24 to 64. The id scan stopped at the cap, and there are now 32 Energy Generators.
  - Self test: the slice B and cut-in fakes get master types (`t_eg_type_b`), because 600 / 700 are real type-1 units and
    the type check would drop them. A new check confirms that a unit named "Plant" (fake id 800) is not a printing of the Plant token.
- `replay.c`: `RP_ART_PMAX` goes from 24 to 64, the literal value of `EG_PMAX`, because replay.c is included before egalt.c.
  Without this, a replay of a deck with one of the later Energy Generators would not find its pick. And if a replay asked
  first, it would leave the printings cache cut at 24 for the rest of the session.
- `prprint.c`: 26 rows. The 25 new Energy Generators map to {511, set 40}, and D-PR/1677 maps to {7532, set 49}, like
  DZ-BT14/T02X. These cards have no rows; their abilities are the hard-coded ones.
- `landscape_table.h`: the 25 new crests were added (75 -> 100 cards, all `cw`). `gen_landscape.py` computed them from the
  new folder, and its header entries for your cards were kept. Please run `gen_landscape.py --check` once with your full
  art, because this worktree only had your art as LFS pointers.
- `vgdd2_engine.c` version 10.6.378 and its note, plus the `engine/README.md` note.

If 10.6.378 is already taken on your side, relabel it. Nothing else depends on the number. The DLL is not rebuilt in
this branch (source only): `engine\build.bat test` before packaging, because make_package checks that
`landscape_table.h` is not newer than the DLL.

## Checks
- Your modtool (unpatched) `build-card --dry-run --show` of the whole folder on the pristine app: 33 cards, 177 files,
  0 rows each, no warnings.
- Engine: your build line + the self test on the retail exe: 0 failed, including the new egalt check.
- Only the PR's paths changed, and no private words were added.
- Not checked in game here. The Tokens-tab swap of a token in a fight was not seen in game before either (only the Energy
  Generator swap was).

`cards/relations.json`: the 33 codes are added by hand, because `generate` needs an installed game. Each follows the
reprint rule (same name and text, so same tags as the card it reprints):
- The Energy Generators get D-PR/1199's `[[11162, 3]]`. Tag 11162 now covers 32 cards.
- D-PR/1677 gets DZ-BT14/T02X's tags. Tag 11483 now covers 3 cards.
- The Plants and Shadow Army get `[]`, like DZ-BT10/T02 and the game's own cards.

A `relations.py generate` on your side may refine them.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
