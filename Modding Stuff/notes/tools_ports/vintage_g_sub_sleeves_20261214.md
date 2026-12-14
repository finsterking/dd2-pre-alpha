# Vintage G decks: Sub Sleeves on their G units (2026-12-14)

User: "now that there is gunits can they do the second sleeves for their gunits?"

## Result

- Vintage decks **with G units** get the CHANGE ACCESSORIES > Sub Sleeves tab. The pick (a game sleeve, or a
  custom_sleeves picture) shows on the G zone's card backs in fights, for my fighter only (like Standard).
- Vintage decks **without** G units keep the game's 7 tabs. Standard is unchanged. Final Turn Music stays the last tab.
- PR engine **v10.6.379**. It is stacked on PR 26 (branch `vintage-g-sub-sleeves` off 37019922, worktree
  `authors_repo/wt-g-subsleeve`). It is **not committed, not pushed, no PR**: open it after PR 26 is merged.
- Gates: `pr_check.py` passed (4 files, all on the allow list, 0 private words). `pr_engine_check.py`: self test
  **0 failed**, and all 8 new checks are ok, Final Turn Music included.
- Add-on: `make_addon_engine.gsub_edits` puts the same hunks on his csleevesub.c / egalt.c. It skips itself once his
  source has `css_vsub_for`. ADDON_VERSION vt153 (Tristen) / vt154 (testers). The testers' add-on engine
  `10.6.377+vt154` was built from his DZ-BT14.0.1 package to `output/gsub_addon_engine` (heavy lane). Self test
  **0 failed**, and all the new checks are ok. The only FAILED line is the usual `net: room link` network probe.
  The Tristen engine `10.6.377+vt153` went to `output/gsub_addon_engine_t`; its self test run on its own (`selftest_alone.log`)
  was **0 failed**. Its first run, at the same time as the PR engine's self test, had 3 FAILs in `cpushare.c`: both self
  tests use the same `%TEMP%\vgdd2_cpushare_test\` folder, so never run two self tests at once. **Not installed.** Tester
  packs not rebuilt.
- **Not verified in the game.** Checked by the tools only (RE + engine self test).

## What the exe does (vgre.py, read-only on I:\Dear Days 2 Modded\VGDD2.exe)

- `fighter_zone_setup` 0x140136da0: Standard (record +0x1D4 == 1) loads the deck + ride deck. Vintage (== 2) loads the
  deck only. Then **both** run 0x140137520 and **0x140137760 = the G zone fill** (call at 0x140136fb1).
- 0x140137760: for 16 slots, id = 0x1402ce5f0(record, slot) = `[record + 0x15C + 4*slot]`. 0 is skipped, the rest go
  face down into zone 0x12. So "the deck has G units" = any of record +0x15C..+0x198 is non-zero. gunits.c fills the
  same slots for a vintage recipe (0x1402cfe90).
- Card model setup 0x14033ebc0 (callers 0x14034b150 / 0x14034b510, the 184-model pool, no zone or format test): the
  zone (0x1401174a0 = card +0x24) 0x10 or 0x12 -> `lea rcx,[fighter+0x118]` + **call 0x140190530 at 0x14033ee26** =
  `mov eax,[rcx+0x148]` (the sub sleeve). Zone 0x15 -> 0x114. Anything else -> 0x1402cec20 = +0x144 (main sleeve).
  There is no format test, so a vintage fight's G zone backs read +0x148, and csleevesub.c's fight hook answers that read.

## Design (his csleevesub.c / egalt.c)

- His v10.6.316 turned the tab off for everybody (`CSS_VINTAGE_TAB 0`). The 10 tab -> list compares
  (`cmp [reg+0x4380],2`) were patched once at install, so it was all decks or none.
- Now `CSS_VINTAGE_TAB 1` means per deck:
  - `install_vintage_sub_tab` only checks the 10 sites (`g_css_vs_ok`).
  - `css_vsub_set(on)` writes their last byte, 0x7F (never equal) or 0x02 (the game's), and sets `g_acc_vsub`, which
    egalt.c's tab count / eg_list_of and skins.c's Fighter list already read. Nothing is written while the state
    stays the same, so Standard decks never touch the code.
  - `css_vsub_for(obj)` = on for a screen with format 2 and any G slot.
- egalt.c `eg_screen_setup` calls `css_vsub_for` before `eg_layout`. It runs once per screen + deck, from
  AccessoryCustom vf13 0x1401c7c20 (count(8) and the tab setup 0x1401c93d0). That is before vf28 (input, 0x1401c8150)
  and vf31 (draw, 0x1401c9d20) read the compares. The deck checksum (0x1FC bytes) covers the G slots.
- Log: `csleeve: vintage deck with/without G units: Sub Sleeves tab on/off` (first 20 vintage screens). The install line
  now says `vintage decks' Sub Sleeves tab per deck (...)`.
- `egalt_edit` (make_addon_engine.py) now edits the bytes as they are first. His egalt.c has two LF-only lines in a CRLF
  file, and the old normalise-everything path changed them. It falls back to the old path when an anchor does not match.

## Self test (+7 checks, and his "off" check now says "found, as they are", in csleevesub.c)

- Pins the game's code: `cmp ax,0x12 / je` at 0x14033edf3, `lea rcx,[rbp+0x118]` at 0x14033ee1f, the G zone fill call
  0x140136fb1 -> 0x140137760, and its slot read 0x1401377a5 -> 0x1402ce5f0.
- Drives the tab count hook (`eg_tabs_cb` -> `eg_screen_setup`), using egalt's `t_eg_detect`:
  - vintage + G unit: 8 tabs, tab 2 = list 2, compares 0x7F
  - vintage without G units: 7 tabs, tab 2 = list 3, compares back to the game's
  - Standard with a G deck: 8 tabs, untouched
  - with Final Turn Music: vintage G = 9 tabs, tab 8 = the music (list 8); vintage without G = 8 tabs, tab 7 = the music
- At rest (startup): the compares are the game's and `g_acc_vsub` is 0. This replaces his "off" check.
- Fight: my fighter's vintage record (+0x1D4 = 2) answers the custom pick 344.

## Files

- `tools/addon/make_addon_engine.py`: `gsub_edits(src, tag)` (the one hunk list), called from `csleeve_sub_files`;
  `egalt_edit` keeps mixed line endings; ADDON_VERSION vt153 / vt154.
- `tools/mod_pipeline/make_upstream_gsub.py engine v10.6.379`: applies the hunks to the worktree, plus the version,
  changelog and README note. Its anchors are "his newest note", so it also works on his main (dry run on 10.6.377 OK).
- `tools/mod_pipeline/pr_gsub_allow.json`: the 4 paths, and the pr_tokeg words without `csleeve`.
- Build outputs: `output/gsub_pr_engine` (PR engine + selftest.log), `output/gsub_addon_engine` (add-on engine).

## After PR 26 is merged

1. Make a new worktree off his main (`GIT_LFS_SKIP_SMUDGE=1`).
2. Point `make_upstream_gsub.UP` at it, then run `engine v10.6.379`. First check that nobody took 379: PR 27 is 378,
   his main was 377.
3. Run `pr_check.py <wt> origin/main pr_gsub_allow.json`, then `pr_engine_check.py`.
4. Get a cold review. Push and open the PR only on the user's yes.

## Sweep for other format tests (vgre find, CHANGE ACCESSORIES code 0x1401c7c20-0x1401cde00)

- `+0x4380` compares: the 9 css_vs sites, the tab count `cmp [r12+0x4380],1` at 0x1401c94d2 (inside egalt's replaced
  tab-count block 0x1401c94c8) and the SETTING UP strip 0x1401ccb6f.
- `+0x4304`: the label compare 0x1401cd81a (css_vs) and two plain reads (0x1401c7a39, 0x1401c8510's card-table find).
- Nothing else tests the format on the Sub Sleeves list's count / build / grid / select path.

## Open / not checked

- Before any pick, a vintage deck's +0x148 is 42, the default sleeve (bench_sdn 12-04: "in every replay"). Since PR 26
  its G zone backs showed that.
- In the game, neither the all-decks vintage tab (12-04 bench_sdn, tab on for every deck) nor this per-deck one has been
  seen. The tab layout is the one his self tests and ours check.
- The SETTING UP strip draws its sub sleeve slot for Standard decks only (0x1401ccb6f). Not changed.
- Online: the opponent sees the real +0x148 sleeve, not the custom picture (same as Standard).

## 1.8.57-T rebuilt with vt153 (2026-12-14 13:08-13:47, user: "I'll install it")

I: ran 10.6.359+vt149 (DZ-BT13.5.7), so the 14.0.1-based vt153 DLL could not go in alone. 1.8.57-T was never installed,
so it was rebuilt under the same number: `output/addon/build_T_1_8_57_gsub.ps1` (= build_T_1_8_57.ps1 with vt153), log
`output/job_logs/gsub-1857T_*.log`. Engine vt153 sha1 073057359D0E348CB2CEA2D0B1606FB61E30D095: self test 0 failed,
47 Kaleb checks. No old numbers; RP faceplates 4/4; GATES, EOT/GB, CCGB OK; check_addon_build 9323 of 9323 cards
(17456 rows); preinstall 0 problems. The zip's dinput8.dll is vt153. Install (the user's): install_i_1_8_57_T_on_14_0_1.ps1
-AllowFresh, game closed (the script reads vt153 from make_addon_engine.py and checks the hash).
