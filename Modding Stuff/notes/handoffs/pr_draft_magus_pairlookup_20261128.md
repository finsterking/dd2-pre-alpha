# PR draft for the author: Magus declare hides the deck + two files per h1 (2026-11-28, bug-desk-3)

> **2026-11-29 (magus session): part 1 had a bug, fix it before sending.** The user said on 2026-11-29 that this fix may go
> out without an in-game test. `decl_deck_list` scanned the fighter in 0x20 steps from +0x400. Zone lists are at
> `fighter + 0x470 + position * 0x28` (0x140133b60), so the deck (+0x5B0) was never found. The I: log shows
> `deck list of player 0 not found` on every declare. Swap in the fixed `decl_deck_list_of` / `decl_deck_list` and the
> 4 extra self checks from `notes/handoffs/declare_lookup_fix_20261129.diff` (the source file is
> `bench_magus/engine/declare.c`). Cause: `notes/handoffs/handoff-magus-declare-20261129.md`. In the body below, the
> line "Condition 1050 already sorted ..." should read: "Condition 1050 meant to sort the deck list, but its lookup
> never found it (0x20-step scan vs the 0x28 zone-list grid). This finds it at fighter + 0x470 + 8 * 0x28 and ...".

**WAITS FOR THE USER'S IN-GAME MAGUS PROOF + YES. NOT SENT.** Nothing goes to the author before the user has
(1) used a Magus "declare a card name" in game on 1.8.28-T and seen the pick show one copy per name (and
`vgdd2_engine.log` has a `declare: player N deck hidden (list +0x...)` line, not `deck list of player N not found`),
and (2) said yes to sending it. The commander asks the user.

Base: his DZ-BT13.0.5 package source (`source/engine/declare.c`, `source/lpkg.py`, `source/modtool.py`).
Credit: Tristen.

---

## Title

Declare a card name: hide the deck order + copy counts; let two archive files share an h1

## Body (to paste)

Two small fixes from Tristen's testers.

### 1. "Declare a card name" showed the deck in order (`engine/declare.c`)

Testers on Discord reported that the Magus declare pick (EB07/004 Stellar Magus, EB07/014 Crescent Magus, FC02/005
Floral Magus, PR/0142 Ohirume, G-BT05/050 ...) lists the deck in its real order, so the top card can be read off
the list and the declare always hits.

Condition 1050 already sorted the fighter's deck list by card id. This change:

- 1050 also keeps **one card per name** (same name test as condition 1052/1053), so the pick shows neither the top
  card nor how many copies are left. The list count is set to the number of names while the pick is open.
- The restore (action 520, condition 1051, or the next 1050) **always rebuilds** the list: the saved real order of
  every saved card still in that player's deck (zone 8), then any card the game added while it was hidden. It never
  copies the saved list back blind, so a draw plus an insert at the same count cannot bring back a drawn card. The full
  count comes back.
- Two log lines in the engine log:
  `declare: player P deck hidden (list +0xOFF): N cards -> M names, first ids A B` and
  `declare: player P deck restored (WHY): N cards -> M shown -> K back[ (the game changed it while hidden)]`.
- Self test: 7 declare checks on a fake list (one per name in id order, 520 restore, 1052 right / 1053 wrong, deck
  changed while hidden, draw + insert at the same count, double restore). 0 failed.

Note for online: the one-per-name pass uses `card_name_of`, the same as `diffnames.c` already does for game logic. If
names differ per client language, an EN and a JP client build different short lists while the pick is open. The pick
only reads the list on the declaring player's side, and the full deck is back before the reveal, so we have not
seen a desync. It is the same kind of risk diffnames.c already carries.

The full file: ours, `engine/declare.c` (based on his 13.0.5 declare.c, md5 of his LF copy
`8f213e8dee41c8aa76512644f9570b9d`). Changes: `decl_hide_list`, `decl_hide_order`, `decl_restore`, `decl_same_name`,
`g_decl_short` / `g_decl_data`, `decl_fight_reset`, `self_test_declare`.

### 2. Two archive files with the same h1 (`lpkg.py`, `modtool.py`)

`ui/cardillust/G-BT11/1024/G-BT11_102_ILLUST.tpc` has h1 0xD98AA8E4, the same h1 as a stock pack-44 file (h2
0x13C21D9D vs ours 0xC257B214). `entry_for` raised "hash collision for new path", so the card was built without
its illustration.

The game itself is fine with this: all three archive lookups in the exe (0x1403af4f0, archive_exists 0x1403af5d0,
0x1403af730) `bsearch` a 2-dword key {h1, h2} with comparator 0x1403aed00 (dword 0, then dword 1). The index is
sorted by (h1, h2), so both files are found exactly. The stock index has no duplicate h1 (96,130 entries), so this
had never come up before.

- `Archive.by_h1` keeps the first entry per h1 (it used to keep the last one) and also builds an exact (h1, h2) map.
- `Archive.by_path` looks up the exact (h1, h2) pair (the DD1 index version still matches h1 only, as before).
- `entry_for` no longer raises when only the h1 is taken.

Tested: a dry install with his 13.0.5 modtool + this change into a scratch copy of the archive (new pack): two
entries with h1 d98aa8e4 (stock pack 44 unmoved, ours in the new pack), the index written sorted, both found by an
(h1, h2) bisect. Unpatched, the same run stops with "hash collision". We have shipped it as an install-time patch
(`addon_install.pair_lookup_patch`) since 1.8.28-T.

```diff
--- a/lpkg.py
+++ b/lpkg.py
@@ -109,13 +109,17 @@
 
     def by_h1(self, h1):
         if self._by_h1 is None:
-            self._by_h1 = {e.h1: e for e in self.entries}
+            # two files may share h1 (different h2): the exe bsearches the (h1, h2) pair, so keep both
+            self._by_h1, self._by_key = {}, {}
+            for e in self.entries:
+                self._by_h1.setdefault(e.h1, e)
+                self._by_key[(e.h1, e.h2)] = e
         return self._by_h1.get(h1)
 
     def by_path(self, path):
         h1, h2 = path_hash(path)
         e = self.by_h1(h1)
-        return e if e and (self.version == INDEX_VERSION_DD1 or e.h2 == h2) else None
+        return e if self.version == INDEX_VERSION_DD1 else self._by_key.get((h1, h2))
 
     def _read_raw(self, entry, size):
         f = self._files.get(entry.pack)
--- a/modtool.py
+++ b/modtool.py
@@ -488,8 +488,8 @@
     if e:
         return e
     h1, h2 = path_hash(path)
-    if arc.by_h1(h1):
-        raise ValueError(f'hash collision for new path {path}')
+    # a file with the same h1 but another h2 is fine: every archive lookup in the exe (0x1403af4f0 /
+    # archive_exists 0x1403af5d0 / 0x1403af730) bsearches h1 AND h2 (comparator 0x1403aed00)
     e = Entry(h1, h2, 0, 0, 0, 0)
     arc.entries.append(e)
     arc._by_h1 = None
```

---

## Checklist before sending (bug-desk / commander)

- [ ] User played a Magus declare on 1.8.28-T: one copy per name shown; log line `deck hidden (list +0x...)` present.
      If the log says `deck list of player N not found` instead, do NOT send part 1: the deck scan needs fixing first.
- [ ] User said yes to sending.
- [ ] Re-check his latest package: declare.c md5 still `8f213e8d...` (else merge first), lpkg.py / modtool.py hunks
      still apply.
- [ ] His by_h1 used to return the LAST entry per h1, ours the FIRST. On 13.0.5 about 40 callers use `by_h1` (text
      tables, COMP bundles, master tables; plus `arc._by_h1 = None` resets in cpus/effcolor/fanchars/playmats/...). All
      pass stock h1s, which are unique, so nothing changes for them; only a doubled h1 differs, and there first = the
      stock file, which is what those callers mean. The resets still work (by_h1 rebuilds both maps). Re-grep his
      latest source before sending.
- [ ] Per the PR rule (feedback-pr-must-be-complete): test his package + this PR WITHOUT our add-on.
