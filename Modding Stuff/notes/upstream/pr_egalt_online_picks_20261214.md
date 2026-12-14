Energy Generator + token art picks in online fights (engine v10.6.380, Tristen)

Players report that the Energy Generator picked on CHANGE ACCESSORIES never shows in Ranked. That was by design until
now: online fights (and replays of them) made every crest / token with its base id. The picks live in each player's
local `vgdd2_accessory_art.txt`, and the other game builds our crest from our deck record, which never carried them.

What changes:
- The picks travel the way the Final Turn song does since v10.6.321. They go in the deck record's problem codes, which
  the game sends to the other game (kind-2 player record) and keeps unchanged in both fighters, in replay headers and
  for watchers.
- `ftmusic.c` `ft_flat_cb` (end of `player_record_to_flat`, my own record only) now also calls `egalt.c`
  `eg_flat_mark`. It writes:
  - codes[11]: tag 0xE6A1, then up to 2 token picks (base id, picked id);
  - codes[21]: tag 0xE6A0, then the Energy Generator (511 when there is no pick; foil kept);
  - codes[24..25]: a check value, FNV-1a of the flat's seed, the sender's Energy Generator list (511 + printings with
    a `prprint.c` row to 511) and a fingerprint of every card named like a token card (id, master type, name).
  Ids are sent as 0x100 | byte. The check halves are kept >= 0x100 and off every deck tag (song, One Clan, Sneak
  Preview, Extreme, V), so no reader mistakes any value.
- A song is only sound, but a crest is a card, so both games must make the same id. At token creation (0x140137a73) a
  game makes the picks only when BOTH fight flats (g+0x2D54) carry a mark whose check it gets from its OWN data and
  that flat's seed. Both games test both marks over the same data, so they accept or refuse them together.
  - Refused means both make the base ids, as today. That covers an opponent on an older engine, another package with
    other Energy Generators or token printings, and a mark copied in with a deck (another fight's seed).
  - A token pick counts only for a token card, and also needs the same ability rows as its base in the fight table,
    as offline. Those rows are fight data, so no check can cover them.
- No mark is sent while this game's own swap or `prprint.c` is off. Marks the game moved left (a copied deck whose
  codes were compacted) are cleared and written again.
- The writer keeps the first mark per deck and seed, so the copy sent and the fight's own flats are byte-identical.
- Replays and watchers of these fights make the same printings. `replay.c`'s art search also tries the ids a recorded
  mark names, so a watcher who lacks that printing makes the base card and the replay plays on.
- The game's own code removal (0x1402D0530) runs only on saved decks in the deck list, never between the send and the
  fight, so a mark sits at the same slots in both games.
- Offline fights are unchanged (a CPU record carries no mark, so the picks file is used as before).

Merge order with PR 27 (v10.6.378, Energy Generator / token printings): independent. This branch is off main
(10.6.377); on PR 27's code it also builds and passes its self test. The only conflict is the ENGINE_VERSION line.

Both players need this engine: the opponent sees your picks, and you see theirs, only when both games run it.

Files: engine/egalt.c, engine/ftmusic.c (1 call + 1 self-test line), engine/replay.c (art search candidate),
engine/vgdd2_engine.c (version + note), engine/README.md.

Self test: 0 failed. The 16 new `egalt net:` checks cover:
- same data: both games make the picks;
- other Energy Generator lists, other token printings in one game, no mark, or a mark with another seed: both games
  make the base ids;
- this game's swap off: no mark sent; a pick for a card that is no token card: not sent;
- a deck that is not a fight flat;
- the writer's free-slot rule, song + Sneak Preview marks kept, a compacted mark moved back;
- every check half stays off the tags;
- replay.c's art search reads the mark's ids;
- the ftmusic flat test sees the mark ride along.
The two FAULT lines (soul blast, freeze watch) are not new: they appear in the self tests of every earlier PR
build too.
Not tested in a real online fight: that needs two players on this engine.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
