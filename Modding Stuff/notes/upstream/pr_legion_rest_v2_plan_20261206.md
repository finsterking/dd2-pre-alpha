# Legion PR v2: plan and checklist (2026-12-06)

PR 23 was closed by the author. It carried our whole tester engine: F3 speed (private), inert Buddyfight, perf, autoplay, sleeves,
G units and changes to his own files (Monster Strike). The Vol.4 rows also lived in `cards/super_rows.json`, which his package build
does not pick up. Nobody reviewed the diff before the push. This list is the order for v2. No step is skipped.

## 0. Clean up (nothing outward)
- [ ] `authors_repo/wt-legion`: the checkout to his main was stopped partway. Put it back clean (the old PR commit 8dbbb581 stays in git).
- [ ] Remove the half-made `authors_repo/wt-legion2` worktree and its branch.

## 1. Agree the scope with the user (before any building)
IN:
- Cards: EB11, EB12, BT17 ver.E + TD17, PR Card Pack Vintage Vol.4, with EN + JP faces.
- Shop packs EB11 / EB12 / BT17 / VINTAGE-PR04, and the TD17 deck.
- Engine:
  - `bt17.c`: actions 906/907/908, filter 900, condition 1067, marker 0x110.
  - `pr04.c`: action 1966, history 1370, plus action 915 and filter 907 moved into it from gc1.c (Vol.4 cards PR/0153, PR/0327, FC01/003).
  - `csleevesub.c` custom SUB sleeves: user 2026-12-06, "the sub-sleeves are fine to stay in". It needs the `#ifndef EG_STORE_FN` guard copy, since PR 22's egalt.c is merged.
  - Only the wiring lines for those files.
OUT:
- Engine: F3 speed, perf, autoplay, Buddyfight, sleeves, CPU versions / deck names, card filter, G units, gc1, approxfix changes.
- Edits to any of his other files.
- Legion heart rows: they only work with Stride in vintage, which his game does not have.
- Vol.5; the modtool patch; `super_rows.json`.

## 2. Build on his newest main (2b766217, engine 10.6.310)
- [ ] New branch off origin/main.
- [ ] Cards: copy the four sets. Turn the 44 Super rows into plain specs his modtool builds unpatched; this is already proven byte-identical (scratch `super_to_spec.py`). Drop the heart rows. His own cards are not touched.
- [ ] Engine: add bt17.c and pr04.c. Wire them in vgdd2_engine.c (+1 line in aibridge.c). Add the 4 shop rows and bump ENGINE_VERSION.

## 3. Automatic checks (all must pass)
- [ ] Numbers: every engine number our rows use is handled by the PR engine, and the PR adds no handler that no row uses.
- [ ] His files: everything is byte-identical to his main except the allowed list: vgdd2_engine.c, aibridge.c, package/make_package.py (lists only), packs/packs.json, plus the new card / art / deck folders. His Monster Strike files must show no change.
- [ ] Private words: grep the diff for speed / F3 / perf / buddy / autoplay / gunits / gc1 / csleeve / cpuversion. Must be 0.
- [ ] Engine: compiles, self test 0 failed.
- [ ] Package: build his package from the branch with his own tools, no add-on. Every new card has its rows (show-abilities), and no card of his changes versus his main.
- [ ] Rows: our rows equal our built mods' rows (proof()).

## 4. Review (the step that was missing)
- [ ] A fresh reviewer agent reads the diff cold (no hints) and lists anything outside the scope.
- [ ] One-page summary for the user: file list, line counts, what each engine change does. The user reads it and says yes or no.

## 5. Only after the user's yes
- [ ] Push the new branch and open the new PR. The description gives the scope and the "OUT" list.
- [ ] Ask the user whether to delete the old branch `vintage-legion-rest`. It still shows speed.c publicly.

## 6. After (so it cannot happen again)
- [ ] Turn the checks in 3 into one script (tools/mod_pipeline/pr_check.py) that every future PR must pass.
- [ ] Memory rule `feedback-pr-no-private-engine`: a PR carries only what its rows need, and is reviewed by the user before the push.

## Separate, running now
- bf-removal session: removes all Buddyfight code from OUR engine, vgsim, I: and the testers' zip.
