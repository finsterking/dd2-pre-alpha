# PR draft: the rest of vintage Legion (2026-12-05, commander)

User 2026-12-05: "we need the pr for the rest of legion all the engine work code card faces from our fixed files for english and jap";
"80% have bin tested in game by alpha testers". Screenshots: shop tiles EB11 Requiem at Dusk, EB12 Waltz of the Goddess, BT17 Blazing
Perdition ver.E, TD17 Will of the Locked Dragon, PR Card Pack Vintage Vol.4.

## Scope (from evidence)
| set | our folder | built mod | ids | notes |
|---|---|---|---|---|
| EB11 | sets/eb11 | vintage_eb11 0.1.11 | 9501-9582 | decks revenger / witch |
| EB12 | sets/eb12 | vintage_eb12 0.1.9 | 9701-9782 | decks regalia / witch |
| BT17 ver.E + TD17 | sets/bt17 | vintage_bt17 0.1.15 (STALE: BT17/015 + S05 fix needs 0.1.16, card-fixer) | 12661-12876 | 7 clan decks, td17_deck.png |
| PR Vol.4 | sets/pr04_vintage_promos | vintage_pr04 0.1.5 | 27101-27135 | Origins / LB / Break Ride promos |
| PR Vol.5 | sets/pr05_vintage_promos | vintage_pr05 | 27201-27229 | the Legion promos |
Already his (merged): TD14, BT16 ver.E, TD16 (PR 18), BT16 JP faces (PR 19), egalt/sleeves engine (PR 20), 1032 EN faces (PR 21).

## His side now
origin/main c3e474ad = DZ-BT13.3.2, engine 10.6.307. Template make_upstream_bt16.py targets 10.6.260 and old paths (mods/, app): copy to
make_upstream_legion.py, repoint, new worktree authors_repo/wt-legion off origin/main (leave VGDD2-Fan-Mod detached checkout alone).

## Findings 2026-12-05 evening
- Worktree authors_repo/wt-legion, branch vintage-legion-rest off origin/main c3e474ad (checkout was slow, LFS skip smudge).
- Card ids: NO clash with his card specs (12854-12876 hits were DB ids in his cards/d_pr_more/_data/jp_lists.json). Ids stay.
- Promos already his (our FC02 PR, cards/fc02_pr): PR/0116, 0117, 0121, 0122 (pr04) and PR/0211 (pr05) -> pack lists use his
  PR/xxxxEN codes, no new specs for them.
- Shop: his rows 72-79 (76 BT16, 77-79 D-PR packs), 80 CUSTOM. New rows from 80 (EB11, EB12, BT17, PR Vol.4, PR Vol.5), CUSTOM after.
- Decks: TD17 index 137 / recipe 165 free (same as the tester pack). CLASH for adopt-1332 (told): his DZ-SS13/14 decks took index
  148/149, recipes 190/191 = our G shop decks' numbers.
- Faces: all 331 specs have art + art_jp, files present.
- Engine numbers our rows use that his 10.6.307 lacks: action 1948 (heart rows, gunits.c, eb11/eb12/bt17/pr05), action 1966
  (pr04.c), action 915 + filter 907 (gc1.c, pr04), condition 1067 + filter 900 + action 907 (bt17.c), condition 1000 (check),
  zone qualifiers 224/225 (approxfix mid hook: his has it, check it is on). His already: 441/442/1006/1007, legion.c 483/908/1093/1066,
  1062, 1065 delete.c, 1068 approxfix, event 590, markers 0x101/0x110, nounlock 906.
  Our sizes: bt17.c 343, pr04.c 169, gc1.c 781, gunits.c 882 lines.

- The engine the game runs = his engine + our files hunked in by tools/addon/make_addon_engine.py (OUR_FILES, patch()). gc1.c is
  DD2_G_TEST only in engine/src; the add-on uses gc1_live.c / tleap.c etc. So the PR engine part = a subset of make_addon_engine's
  patch() applied to his 10.6.307 in the worktree. Scope question to the user: Legion pieces only (bt17.c, pr04.c, the 915/907 bits,
  the heart pick + rows 1948 from gunits.c) or the whole add-on engine (G units in vintage, G guardians, gc1_live, ...).

- USER 2026-12-05: "All our add-on engine" -> PR engine = make_addon_engine.py (tester profile) on his 10.6.307, built into my
  scratch (pkg13332 = git archive origin/main engine + 13.3.0 data/cards + 13.3.2 icons.json). Trim g_extra_shop to the PR's packs.
- Cards: reuse adopt-1332's 13.3.2 TESTERS add-on output (asked for its folder); never run make_tester_addon into output/addon myself
  (shared with adopt-1332). Heart rows also go on HIS Legion leaders (TD14 / BT16 / TD16 / FC02, add-on "heart" replacements):
  user asked for all Legion engine work; say so in the PR summary.

## Steps / status
- [ ] id / tile / deck index / recipe / name part / badge clashes vs his tree (his number wins; tell the user if ids move)
- [ ] engine numbers our rows use that 10.6.307 lacks; heart rows (action 1948) + heart pick: in engine/src or bench_heart only? (adopt-1332 pushes benches)
- [ ] every spec has art + art_jp from the fixed scans
- [ ] builder for EB11 / EB12 / PR04 / PR05 first, BT17 after card-fixer's 0.1.16
- [ ] proof: his build_ability == our rows; engine self test; vgsim on his package + PR without our add-on
- [ ] summary to the user, push only on yes

## New commander, 2026-12-05 evening
- Engine re-run in my scratch (pr_engine): identical to output/upstream_legion_engine (sdn + heart benches already in), self test 0 failed.
- Builder: tools/mod_pipeline/make_upstream_legion.py ADDON ENGINE_SRC (ADDON = a testers build's data/addon). Writes into wt-legion:
  343 cards (eb11, eb11_sp, eb12, eb12_sp, bt17, bt17_sp, td17, pr04_vintage, pr05_vintage), faces = our sets PNGs, 87 new name parts
  (his equal ones dropped, clash stops), heart row on every Legion leader + 39 of HIS (TD14 / BT16 / TD16 / FC02: heart row only),
  cards/super_rows.json (82 DD2 Super mod rows) + modtool.find_ability 'super:' patch, packs EB11 / EB12 / BT17 / VINTAGE-PR04 / 05
  before CUSTOM + TD17 deck, make_package.py lines, engine = pr_engine/src with shop rows trimmed (80-84) + ENGINE_VERSION 10.6.308.
- Test run on 1.8.43 testers: proof 521 identical + 40 equal-but-part/race-moves, 5 differ = stale 1.8.43 specs (BT17/015, S05, 042
  fixed 13:35 today; PR/0076 Silvest 0.1.6). Rerun on 1.8.44 must be 0 differ. Worktree engine builds, self test 0 failed.
- Engine numbers used by PR rows: all dispatched in the PR engine (1948 gunits, 1966 pr04, 915/907 gc1 under DD2_G_TEST 1, 907/900/1067 bt17).
- OPEN: BT17 141 cards art_jp = the EN scan (sets/bt17 has JP only for TD17 / SP / LR). 112 JP scans on B:\Cardfight Vanguard\Cardfight
  Vanguard Jap Faces\BT17 + BT16 (DingDongDB jp records). illust_crop is measured on the JP face, so adding them needs crop re-measure.
- To do: rerun on adopt-1332's 1.8.44 testers data/addon (reset wt-legion first: checkout -- . + clean -fd), summary to user, push on yes.
- User 2026-12-05: "Yes, add JP scans" -> 112 BT17 JP prints (tools/mod_pipeline/legion_bt17_jp_scans.json, matcher legion_bt17_jp_match.py;
  same 350x510 size so the fixed illust_crop holds); 29 have no JP print (EN kept).
- User 2026-12-05: "u cant do vol.5 they dont have strides yet!" -> PR05 OUT. PR = 310 cards (EB11, EB12, BT17+TD17, PR Vol.4).
- Engine 10.6.309 (308 = PR 22 sleeves picks). Shop rows 80-83 + CUSTOM 84; his FC02 row kept with our tab 10. csleevesub.c from
  bench_sdn (EG_STORE_FN guard). Worktree engine self test 0 failed (room-link probe only).
- card-fixer's Delete+Stride fix goes into gunits.c -> rebuild pr_engine when it lands. Then final run on 1.8.44.
- FINAL RUN 2026-12-05 ~16:20 on testers 1.8.44 (data/addon) + pr_engine rebuilt with card-fixer's Delete+Stride gunits.c fix:
  proof 480 identical + 39 part/race moves, 0 differ; worktree engine self test 0 failed; his line endings kept (22 CRLF files);
  diff 62 files +2147 -162 + 934 new files; his 39 cards +27 lines each (heart row only). READY: summary to user, push on yes.
- PUSHED on the user's yes 2026-12-05: commit 8dbbb581 on vintage-legion-rest, PR https://github.com/Shonagon-Sei/VGDD2-Fan-Mod/pull/23
  (574 LFS objects). PR 22 (picks, 10.6.308) also touches egalt.c: second merge may need a rebase.
