# Magus declare from a fake zone (Tristen's idea, 2026-11-27) - research plan

Idea (Tristen): a zone made for this mechanic only. At fight start it gets one copy of every card name in the deck plus
one card that is not in the deck. A "declare a card name" pick chooses from this zone; that card is the reference for the
name match. User: "Quick fix, then zone" (the one-card-per-name deck hiding ships first in 1.8.28).

Why better than hiding the deck: the deck is never touched (no restore, no lost cards if a chain breaks), and it gives the
full 3DS list incl. "a card that isn't in the deck" (EB07/004's miss branch becomes playable).

## What the engine already has
- Token zone filled at fight start: fight_token_rows 0x140137900(fighter, deck record, create) reads
  table/fight/fight_token_card.tbb rows (id, count, position, kind), run twice by fighter_zone_setup 0x140136DA0
  (count, then create). sealed.c (v10.6.115) already detours it to choose its own list (Sneak Preview / Extreme).
- Zone limit: deck + tokens <= 184 per fighter (sealed.c note).
- Bomb markers live there; markers.c guards "all of a player's cards" query lists.

## Open questions (in order)
1. Vintage records get NO tokens (zone setup only for Standard, 0x140136F8D); exfmt.c already has a mid hook there for
   Extreme decks -> extend for a deck with a declare card. All Magus cards are vintage (EB07, FC02, G-BT05).
2. Which select zone code reads the token zone, and how to keep the pick to OUR copies (filter on id list / kind /
   a new zone low like dzbt11_e5.c's 0x64-0x66)?
3. Does the pick screen draw token-zone cards correctly (faces, positions)?
4. Keep the copies out of every other effect: token calls, "all your cards" counts, deck viewers, CPU AI.
5. Online / replay: the "not in the deck" card must be the same on both clients with no RNG (e.g. a fixed card per
   nation not in the deck).
6. Rows: every Magus card's step-1 select changes zone (FC02 Floral Magus = the author's card -> PR on the user's yes).
7. vgsim: the zone + the miss option, same turn as the engine.
