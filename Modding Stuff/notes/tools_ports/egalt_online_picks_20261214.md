# Energy Generator and token picks in ONLINE fights: proposal (2026-12-14)

BUILT 2026-12-14 (user: "build the PR"), NOT pushed: engine v10.6.380, branch `egalt-online-picks` (worktree
`authors_repo/wt-eg-online`, commit 1d0ca8a5 off his DZ-BT14.0.1 main caabda8a). Builder
`tools/mod_pipeline/make_upstream_egonline.py`, gates `pr_egonline_allow.json`, PR text
`notes/upstream/pr_egalt_online_picks_20261214.md`. Self test 0 failed (15 `egalt net:` checks).
The cold review changed the design below in these ways:
- the check is ONE value over the same data in both games: seed + Energy Generator list + a fingerprint of every card
  named like a token card (not the lists of the tokens a mark names: that let the two games disagree);
- tokens carry raw ids, 2 picks (replays can find them);
- no mark while this game's swap or prprint is off;
- the seat is found by stamp + mark;
- marks the game compacted are cleared anywhere;
- the check halves avoid the Extreme / V tags too;
- a token pick counts only when its base is a token card.

Status: PROPOSAL ONLY. Nothing built, installed or pushed. It needs the user's yes, and it only works once it is in
the AUTHOR's engine (egalt.c + ftmusic.c live there since DZ-BT13.3.0 / v10.6.312), because BOTH players need it.
Our private engine (`Modding Stuff/engine/src`) has no ftmusic.c and is not the target.

Ask: players say the Energy Generator they picked on CHANGE ACCESSORIES never shows in Ranked. Today that is by design.
`eg_fight_id` gives base ids whenever `rp_eg_base_ids()` is true (online, or a replay of an online fight), because each
game made our crest from its own data and the picks lived only in the local `vgdd2_accessory_art.txt`.

## Answer in one paragraph

The pick can ride the same channel ftmusic.c v10.6.321 already uses for the Final Turn song: the 30 "problem code"
slots of the deck record inside the flat player record. Those bytes reach the opponent (kind-2 message), every fighter,
every replay header and every watcher unchanged. If each game also sends a check value computed from its own list of
valid Energy Generator printings, plus this fight's seed, both games can apply the same rule to the same two flats.
They then make the crest as the same printing, or both fall back to the base 511. Token picks ride the same mark
(slots 11..20) under the same rule, plus the ability-rows test egalt already does offline (one residual risk, see
"Tokens").

## The model: ftmusic.c v10.6.321 (user: "the final turn music works for online ... close to the same")

The path is ftmusic's, step for step:

| | Final Turn Music (works online today) | Energy Generator / tokens (this proposal) |
|---|---|---|
| where the pick rides | deck record problem codes, slots 26..27 `{0xF7A0, song code}` | slots 21..25 (EG) and 11..20 (tokens) |
| who writes | `ft_flat_cb`, mid hook 0x140358a94 at the end of `player_record_to_flat`; only my own record (type 0 User); Net records keep what they carry | the same callback: one added call `eg_flat_mark(rec, flat)` |
| how it reaches the opponent | to_flat for the kind-2 send (0x140359590), `from_flat` keeps all 30 codes, fight_setup's to_flat keeps them | unchanged: the same bytes, the same trip |
| who reads | `ft_mark_of(fighter+0x118)`, else the local picks file | `eg_net_id` at token creation (0x140137a73), else today's code |
| replays / watchers | the recorded flats carry the mark | the same |
| values never mistaken for tags | the song code avoids 0xF7A0 / 0x5EA1 / 0xC1A0 and is >= 0x100 | every value is in 0x100..0x3FFF, the check halves avoid the tags |

One thing is added, and it is the reason the path cannot be copied 1:1. A song is local sound. If the opponent's game
lacks the song, it plays the deck's own music, the two games disagree, and nothing breaks. A crest or token is a CARD:
both games must make the same card id, or the two fights differ without either game noticing. So each mark also
carries a check value: a hash of the sender's own printing list and this fight's seed. Each game makes the pick only
when the checks prove that both games hold the same list; otherwise both make the base id. ftmusic needs no check,
and the Energy Generator / tokens cannot do without one.

## 1. What the online match sends (RE, exe 1.7.2)

- `0x140359590` (NetworkFight) zero-fills a 0x338-byte flat. It calls `player_record_to_flat 0x140358a10` for MY
  record and sends the whole flat with `fight_hub_send(kind 2, flat, 0x338, slot)`. The receiver `0x140359480`
  takes it with `hub_pop(kind 2)` and passes it to `player_record_from_flat 0x140358490`, which makes the opponent's
  FightSetup record.
- Flat layout: +0 side, +4 thinker type (0 User / 2 Net), +8 AI, +0xC RNG seed, +0x10..+0x25F deck record in save
  format, +0x260.. character / names / D Skill, +0x2B8 flag. +0x2B9..+0x337 (127 bytes) are zero and never read.
- Inside the deck record:
  - +0x1F0 is the 12-byte creation stamp (egalt's pick key), and it is sent.
  - +0x1FC is never written.
  - +0x210 holds the 30 u16 problem codes (0x1D = none). Every game reader stops at the first 0x1D.
  - `recipe_to_record 0x1402855f0` and `deckinfo_fill -> 0x140285ad0` copy all 30 codes both ways, so codes survive
    record -> flat -> wire -> record -> flat.
- No other free field survives. The trailer bytes +0x2B9.. reach the receiver, but `from_flat` drops them, so they
  would need extra receive and setup hooks. The codes need none.
- The slots already in use: ftmusic 26..27 (tag 0xF7A0), One Clan 28..29 (0xC1A0) and Sneak Preview (0x5EA1).
  clanfmt.c, deckcopy.c and sealed.c scan every slot for their tags.
- Which modes: `network_fight_ctor 0x140358ae0` is built by rank_fight_start (Ranked), room_fight_update (rooms)
  and three more menu builders (0x1401fb550, 0x1402096c0, 0x14020de90; Free / quick match, by inference). Its state
  machine 0x140359050 is the only caller of the kind-2 send 0x140359590. So every online mode exchanges this flat.
  Hub kind 1 is `player_info_exchange` (0x308 bytes: SteamID + a Fighter Log entry for the VS screen and history).
  It does not build the fight.
- Field proof, read only from the user's own recordings (`Saved Games\VGDD2\Replays`, header flats at 0xD8). In all
  3 online Ranked recordings, both flats have codes[0] = 0x1D and slots 21..25 all 0x1D. Only Ranked is seen in the
  field; Free and rooms rest on the RE above.
  `20261207-082324_Ranked.vgr` slot 1 (the opponent, type 2) arrived with `0xF7A0, 0x2DB5` at 26..27, so the channel
  works in real Ranked. Each record has its own seed, different per fight. The flat order differs between the two games
  (s0 = the recorder, its side 0 or 1), so the rule must not depend on slot order.
- fight_setup `0x14016e8b0`:
  - its loop at 0x14016e8e1 writes BOTH flats to g+0x2D54 (to_flat at 0x14016e9cc) before any fighter is built;
  - then, per fighter, to_flat at 0x14016edfb fills a stack flat, `0x140136640` copies it to fighter+0x108, and
    `fighter_zone_setup(fighter, flat+0x10)` -> `fight_token_rows` makes the crest from that deck record at site
    0x140137a73 (egalt's `[rsp+0x98]`);
  - fight_token_rows reads g_game itself, so g+0x2D54 is valid at that point.
- What a mismatch would break: the kind-4 sync is `{step, 0, time64, 2 floats}` (`0x1401704c0`), with no state hash.
  GV commands name cards by {part, owner slot, uid}. A trailing list of raw u32 values ([cmd+0x70] at 0x140149cc9)
  was not decoded (vgr_dump calls them counts / options). A card-id disagreement would therefore not be detected by
  the game; it would only cause silent divergence wherever an id matters. Our own code also checks the replay card
  hash. That is why the rule must give the same id on both sides, never a one-sided swap.

## 2. The change (SUPERSEDED by the build: see the BUILT list at the top and the PR's engine/README entry)

Mark (written into the flat's codes, slots 11..25, only when codes[0] = 0x1D and 11..25 are 0x1D; all 30 slots
except the opponent's song mark are 0x1D in every online flat recorded here):
```
codes[11] = EG_TOK_TAG 0xE6A1                  token block (left 0x1D when the deck has no token picks)
codes[12..19] = up to 4 token picks, 2 slots each:
              0x100 | (base >> 8)               base = the token's base id
              0x100 | (base & 0xFF) | idx << 9  idx = the pick's place in eg_printings(base), 1..31; <= 0x3FFF
codes[20] = 0x1D (spare)
codes[21] = EG_NET_TAG 0xE6A0                  Energy Generator block (always written)
codes[22] = 0x100 | (id >> 8)                  id = the picked printing (<= 0x7FFF), 511 when no pick
codes[23] = 0x100 | (id & 0xFF) | foil << 9    every data value is in 0x100..0x3FFF: never a tag, never <= 0x1D
codes[24] = check lo, codes[25] = check hi    each half forced >= 0x100 and != a tag
check = FNV32(seed of this flat, L, then for each token base in this mark in order: eg_printings(base))
L = this game's Energy Generator list: 511, then every eg_printings(511) id (same JP name + same master type)
    that has a prprint.c g_pp_map row with src 511; at most EG_PMAX
```
The other game recomputes the check from ITS OWN card data, over the token bases named in the mark. So the check is
equal only when both games hold the same Energy Generator list AND the same printing list for each token in the mark.
- WRITE: `eg_flat_mark(rec, flat)` in egalt.c, called from ftmusic.c `ft_flat_cb` (the existing mid hook at
  0x140358a94, the end of to_flat). It is one added line in its User branch (+0x204 == 0); no new hook site.
  - It always writes for User records, even with no pick (id 511). The mark also tells the other game "I can do this".
  - It first clears an old EG mark at 21..25.
  - The five slots must be byte-identical in the sent copy and in my own fight_setup flats, because my game re-marks my
    flat on every to_flat. The seed is the same by necessity: both games seed FightRand from flat+0xC
    (0x140136640 -> fight_rand_seed), or lockstep itself would break. The pick is not guaranteed the same, so the
    writer keeps the first mark it made per {stamp, seed} and reuses it (3 lines). A picks file edited between the
    send and the fight then cannot split the two games.
  - Net / AI / Replay records keep what they carry, so both games build the same flats.
  - to_flat callers this reaches: the wire send 0x140359590, fight_setup (both sites), the record copies
    0x140358580 / 0x140358750, and sealed.c / selfplay.c / scenario.c / replay.c launch. Only type-0 records are
    written.
- READ: `eg_net_id(deck, id)`, called first in `eg_fight_id`, for base 511 only. It reads exactly slots 21..25 and
  validates all five: the tag, both id halves in range, both check halves.
  - The seat is found by content: `deck` is fight_setup's STACK flat + 0x10, not g+0x2D54. memcmp its 0x250 bytes with
    each g+0x2D54 flat's deck record; that flat gives X, the check and the seed (flat+0xC). No match gives 0, so the
    self test's bare deck buffers keep today's results.
  - It returns `X | foil` when ALL of these hold, else 0:
    - both g+0x2D54 flats carry a valid mark;
    - each one's check == FNV32(L_local, that flat's seed);
    - X is in L_local.

  On 0, today's code runs: base online, the picks file offline (a CPU record has no mark, so offline is unchanged).
- READ for tokens: the same seat lookup and the same two checks. When the deck's token block names this base, the pick
  is `eg_printings(base)[idx]` from the local list (idx below the local count). It is made only when
  `eg_rows_same_c(base, pick)` also holds, the test egalt already runs offline at this site (the fight's ability
  table is loaded here). A base not named, or 4 picks used up, gives the base id on both sides, because the mark itself
  is what both games read.
- Why both games agree: game A tests check_A = H(L_A, s_A) (true) and check_B = H(L_B, s_B) against H(L_A, s_B).
  Game B does the mirror test. Both pass exactly when L_A == L_B, so both make X, or both make 511.
- Fallbacks, all "both base":
  - the opponent's engine is older (no mark);
  - the opponent's package lacks X or has another EG list (older author package, our add-on cards not merged);
  - a stale mark (a deck copied from the Fighter Log carries the old fight's seed);
  - a deck with real problem codes (no free slots);
  - a missing ftmusic hook.
  The receiver never passes an id to `card_init` that is not in its own L (the input is untrusted).
- Size: about 120 lines in egalt.c (about 40 of them tokens), 1 line in ftmusic.c, about 10 in replay.c
  (section 3), plus self tests.
  Version bump and README entry as usual.

## Desync risks left

- A 32-bit check collision with different lists (about 1 in 4e9 per such fight). Each game tests the OTHER flat's
  check separately, so a single collision passes on one game only: a one-sided swap (X there, 511 here). The guard
  X ∈ L_local means it is still a valid EG printing with 511's prprint ability, and the game would not detect it.
- All EG printings must behave as 511. That holds offline today (prprint {id,511,40} + the cut-in hook 0x1400e99d7).
  The other `cmp ..,0x1FF` sites are index bounds (egalt notes, 2026-11-25). A new EG printing without a g_pp_map row
  is left out of L, so it is never sent or accepted online.
- Tokens: the rows test is the one local input the checks do not cover. The ability table is fight data, empty when
  the record is sent, so it cannot go into the check. If two packages have the same printing list for a token but
  different ability rows for the picked printing, one game makes the pick and the other the base. In practice token
  picks only work for rowless tokens (Plant, Shadow Army, X-ceed: printing and base both have 0 rows), so this needs
  a package that GIVES rows to such a printing. (A rowless-only allowlist would close this; the user chose the full
  rule, 2026-12-14.)
- Any new problem-code user must keep clear of slots 11..25 and tags 0xE6A0 / 0xE6A1. Note it in ftmusic / clanfmt comments.
  The reader uses fixed slots, so a song code at 27 can never be read as our tag.
- The add-on engine: after the author merges, `make_addon_engine.py` `egalt_files()` must carry the same change.
  Otherwise testers silently stay on base ids.

## 3. Replays and spectators

- The replay header stores both g+0x2D54 flats (replay.c line 688). `rp_fill_setup` rebuilds them through
  `from_flat` as Net records, so the marks survive and fight_setup's to_flat keeps them.
  - Per livewatch.c's header, livewatch (`lw_launch`, rp_live) and room spectating (spectate.c) play the streamed
    recording through CPU FIGHT's replay launch. spectate.c itself was not traced (no `rp_fill_setup` hit there).
  - So a replay or a watcher of a NEW online fight makes the same printing as the live fight, and the card hash
    matches. Today such replays force base ids.
- Old online recordings have no marks, so the result is base, as now. `rp_eg_base_ids` stays as it is, and no
  existing self-test check flips (egalt.c 1631 and replay.c 4178-4184 use unmarked decks).
- A watcher whose L differs from the fighters' list fails the check and makes base. The recorded hash then had X, and
  `rp_art_search` only tries the watcher's own printings, so today that replay would stop ("does not match").
  Proposed fix (about 10 lines): `rp_art_search` also tries the X decoded from that seat's flat mark. The hash only
  uses the number, so the replay plays on with the base card on screen.
- Recording, Fighter Log copy and deckcopy need no change: the seed binding makes copied marks inert.

## Tokens

Tokens ride the same ftmusic path (slots 11..20, section 2), and the check covers their printing lists. The remaining
gap is the rows test (see "Desync risks left").

DECIDED (user 2026-12-14): v1 uses the FULL rule: both checks + the local rows test, for every token, as offline. The
rows-differ risk is accepted; no rowless allowlist.

## How to test it without the game

1. Engine self test (egalt.c slice C block, existing stubs `t_eg_type_b`, `t_eg_online`, `t_rp_from_flat`). Build two
   flats with marks from "game A" (L_A) and "game B" (L_B), then evaluate `eg_fight_id` for both decks from A's view,
   B's view and a watcher's view (L_W). Assert equal ids in every view for every case:
   - new/new with the same L: the pick on both sides;
   - new/new with different L: base on both;
   - new/old (no mark): base on both;
   - a stale seed: base on both;
   - a CPU record (offline): the file pick as today;
   - foil;
   - tokens: the same token list on both sides gives the pick; a different list for one named base gives base on
     both; a 5th token pick gives base; a pick whose rows differ gives base (offline test, kept).
   Writer checks:
   - it only writes into free slots after a 0x1D;
   - it never touches 26..29 marks (FT / One Clan / Sneak Preview);
   - no data value or check half ever equals 0xF7A0 / 0xC1A0 / 0x5EA1 / 0xE6A0 / 0xE6A1 or is <= 0x1D (loop all ids
     1..0x7FFF, foil on and off, idx 1..31);
   - the marks survive a to_flat -> from_flat -> to_flat round trip.
   Then rp_art_search with the extra candidate.
2. `tools` script (mirror of the scratchpad `codes_peek.py`): reads .vgr headers and prints each flat's mark and
   whether the two checks agree. Users' shared recordings (`shared_*_Ranked.vgr`) then prove it in the field with no
   launch from us. The key field test: take BOTH fighters' recordings of one fight (paired as livewatch's `lw_key`
   does, both seed blocks) and check that each seat's five slots and seed are equal in both files.
3. vgsim does not model the network. The rules side (a printing acts as 511) is already covered by the offline swap.
   The real test is one Ranked / Free fight between two players on the new engine, played by the user. Never launched
   by us.
