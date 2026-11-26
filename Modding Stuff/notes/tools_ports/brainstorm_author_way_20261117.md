# Brainstorm: moving to the author's package + installer, with sets on/off (2026-11-17)

**Recommended path (short):** gradual. First a second game folder (`I:\Dear Days 2 Author`) with the author's latest package.
Then our own small set-picker wrapper around his installer, offline only. Later, a PR to him if he wants it. Online stays on
"all sets on" (= his normal package). Port the engine pieces and sets one PR at a time, and keep the loader install until the
end.

**Decisions for the user:**
1. Online: is "all sets on" the only online mode (simplest), or do we ask the author for a lobby tag that depends on the set
   choice?
2. Set picker: our own wrapper first, or ask the author for a PR into his installer straight away?
3. Gradual (two installs side by side for weeks) or one big switch?

Read only. No files changed except this note.

---

## What the code says (facts that shape the options)
- `fanmod_install.py install` loops over `pkg['cards']` (one entry per card, with its code and pinned id). A set filter is just
  "drop the entries whose code starts with BT16/ ..." before that loop. That is easy.
- Card **ids are pinned** in each spec (`build_card` uses `args.id`), so leaving a set out does not move other cards' ids. Good.
- **Choice labels are NOT all pinned.** They are handed out from what is free (`LABEL_REUSE_IDS`, modtool.py:935). Only some
  sets pin a range (the collabs at 3000-3119). Leaving a set out can therefore shift the labels of later sets. Then the
  **mod fingerprint** (fanmod_install.py:408, hashes labels + rows + engine) differs from a friend who has all sets on.
- **One lobby tag per package** (`pkg['tag']`). Two players with different sets would meet in the same lobby with different
  card tables: desync. So per-set on/off is only safe **offline**, unless the tag or fingerprint follows the set choice.
- **Every toggle is a full rebuild on a normal install.** It restores the original files (`restore_pristine`), then builds
  every card again (about 1,700+ cards; it once crashed at 7 GB of RAM before the texture spill fix). Plan on minutes per
  toggle, not seconds. A "dev" folder (`is_dev`: the folder is not named `fanmod`) never wipes the mod pack and builds in
  place. That is the author's own fast path, and it is the basis for one-card fixes.
- **Packs:** `pack_updates` only takes cards that are not installed in dry runs. A pack or tile that lists a switched-off
  set's cards must be filtered out too, or the install fails.
- **Every install writes to the save** (free copies in slot 0, refresh rate, Deck Bank import). Both installs share
  `Saved Games\VGDD2`. A switched-off set leaves its free copies, and maybe decks, pointing at ids that are not installed. His
  uninstall has clean-up logic for this (`take_back_free_copies`, `plain_game_settings`), but it works for the whole package,
  not per set.

---

## A. Ways to get per-set on/off on the author's side
| Idea | Pro | Con |
|---|---|---|
| A1. **Our wrapper** `install_sets.py` / `sets.bat`: reads a set list, filters `pkg['cards']` + packs, calls his install code | no PR or wait; his code is untouched | breaks when his installer changes; offline only (labels + fingerprint) |
| A2. **PR into his installer**: `install.exe sets on/off X`, saved in `fanmod_settings.json` | one tool for everyone; testers get it too | his choice and his timing; he must agree on what online does |
| A3. **A launcher window** (like Start-Set-Mods) with ticks per group, on top of A1 or A2 | same feel as our loader | one more thing to keep working; still minutes per change |
| A4. **Presets** ("All", "Vintage only", "Vintage + G", "Online = All") instead of single ticks | few, tested combinations; a preset can be the online one | less freedom than ticks |
| A5. **Pinned label ranges for every set** (claimed in registry.json, like the collabs) | any combination is stable; also fixes label shifts in his own updates | means renumbering labels: his call, and a large PR |
| A6. **Lobby tag / fingerprint from the set choice** (e.g. tag + short hash of the sets) | mixed sets online, and you only meet matching players | splits the lobby; must be in his exe patch + engine; his decision |
| A7. **Several full packages** (e.g. "Vintage pack", "G pack") | nothing new to code | a full install each time; same online problem |
| A8. **No toggles at all**: everything always on; "switch off" = hide the set's tile/pack | no rebuilds, no online risk | not really "off"; cards stay in the deck builder |

My pick: **A1 + A4** now, offline only, with the "All" preset as the online one. Ask the author about A2, A5 and A6.

## B. Keeping one-card fixes fast
| Idea | Pro | Con |
|---|---|---|
| B1. His `modtool build-card` in the dev test folder (dev mode = no wipe) | seconds; his own tool, so it really is the same build | the dev folder slowly drifts from a clean install, so do a clean reinstall before sharing |
| B2. `fix_card.py CODE`: vgsim check first, then build-card, then a vgsim check of the built row | one command; catches a wrong row before the user plays | small new script |
| B3. **vgsim first, game second** (as now) | most fixes never need a game test | vgsim must read his format first (C1) |
| B4. Full package build only when sharing (`make_package.py` + update zip) | slow work happens once per release | a fix is not shared until the next package |

## C. How vgsim and our tools carry over
- C1. vgsim reads rows from his `cards/<set>` specs + his engine numbers, instead of `mods/<id>/data`. Pro: one source.
  Con: needs the **number map** (our action / event / condition / filter numbers vs his) first.
- C2. vgsim "installed game" mode pointed at the test folder's exe + his dinput8.dll. Pro: tests what testers run.
  Con: one more path setting.
- C3. One generic `export_set.py SET` (our specs to his format), checked byte-identical against our mod build, as
  check_upstream_bt15 did (411/411). Pro: ends the per-set make_upstream_* scripts. Con: only useful while two formats exist.
  Once specs live in his repo it can go.
- C4. Name-part rules: Japanese only (his install). The English case rule and name_parts_en.c go away with the loader. Pro:
  removes a whole class of bugs.
- C5. Tools that stay as they are: card_tags analyser, learn loop, mate_audit / cost_check, oracle, AI tools (they work on
  rows and Lua, not on the install format).
- C6. Tools that retire: the loader presets and quick_install, the tester add-on and its missing-only rule,
  apply_token_rows, fight_tables.c.

## D. Order to move things, gradual vs big switch
**Gradual (recommended):**
1. Test folder + his latest package, all on. The user plays it once.
2. The number map, then the engine pieces as PRs (smallest first: perf.c, approxfix, optrows ... then legion, extraturn,
   vintrules, then the G engine). Sets cannot go before the engine numbers they use.
3. Sets in release order, each its own PR: TD14, FC02, BT16+TD16, EB10, EB11, EB12, BT17+TD17, MT01, promos, then the G era
   (G-TD01-03, G-BT01, G-EB01, G-TD04, G-BT02, G-TD05).
4. Fighters / CPUs / AI that are still ours only (EX/ZERO pack, skins, voices, trained AI). RP friends' fighters stay a
   private extra, always last.
5. Decks: convert ids, add only, never overwrite.
6. Retire the loader once the user is happy.
- Pro: always one working install; each PR is small. Con: two installs for weeks; for a while every change is made twice
  (the port-as-you-go rule stays until the end).

**Big switch:** freeze our work, export everything at once, one huge PR. Pro: the double work ends fast. Con: a huge
untested change, the author gets a wall of PRs, no fallback if it goes wrong.

**Hybrid:** new work goes only to his format from day X; old sets are ported in the background. Pro: the double work stops
for new sets right away. Con: until the old sets are ported, testing a new set together with an old one needs both
installs.

## E. What to ask the author
1. Does he want per-set switching in his installer (A2)? What should online do: all on only, or a tag per set choice (A6)?
2. Would he take pinned label ranges for every set (A5)?
3. Does he want all our sets, including the G era and the user's own D-IB01 / Bomb cards?
4. The number map: which of our engine numbers clash with his, and who renumbers? (His numbers win, by our rule.)
5. Is `build-card` on a dev folder his own fix loop? Is there a faster way he uses?
6. Will he ship our engine pieces (perf.c, the G engine) in his dinput8.dll, or should some stay optional?

## F. Risks
- **Online desync** from set choices (see the facts above). This is the biggest risk.
- **Label shifts** when a set is left out: fingerprint mismatch even with the same cards.
- **Shared save + deck library**: both installs write to `Saved Games\VGDD2`. Back it up before every switch between
  installs. Decks using cards that are not installed show up broken. Card ids differ between the installs for some sets (our
  G 20000+, the DZ-BT12 history).
- **Disk space**: a second game copy, plus his mod pack, plus `fanmod\backup`. Check free space on I: first.
- **RAM**: a full install has hit 7 GB before; the PC froze before on our runs. Run it alone, never next to vgsim.
- **Steam game**: his tools patch in place. Point them only at the test folder, never E:.
- **His installer changes** under a wrapper (A1): pin the wrapper to a package version, and refuse to run on others.

## G. Quick wins (doable now, small)
- G1. **CPU AI debug logging OFF** (likely in-game lag: it opens the log file on every AI call). The command needs the lupa
  folder as its second argument:
  `python -E -X utf8 tools/mod_pipeline/ai_debug.py off <LUPA_FOLDER>`, then `quick_install.py --changed shared`.
  This fixes the **loader install only** (it writes `mods/shared/resources`). Also check that the add-on / author package
  does not ship the logging-on 0099 (Phase 8).
- G2. Make the test folder + install his latest package, no changes (checks disk + RAM + time per install).
- G3. Time a `build-card` one-card fix in that folder (answers "is the fast loop fast?").
- G4. Start the number map (read only, from both engine sources).
- G5. Back up `Saved Games\VGDD2` now.
