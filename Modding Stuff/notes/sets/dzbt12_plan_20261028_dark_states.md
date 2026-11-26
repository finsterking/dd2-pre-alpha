# DZ-BT12 Dark States encoding (started 2026-10-28, after the Dragon Empire test build)

Data file: sets/dzbt12/_data/abilities_dark_states.py (same layout as Dragon Empire). Matches: _data/matches_dark_states.md.
Always regenerate before applying: make_specs.py --force, then apply_abilities.py dragon_empire AND dark_states.

## New mechanics / values
- Alcasal deck is new to the game: name parts 207 "Alcasal" (owner 085), 208 "Lielua" (owner 047).
- "Queen's Order" = an order TRIBE (JP tribe クイーンズオーダー, EN race empty); the game's order categories are fixed card
  types (Lunarite 38 etc.), so Queen's Order cards get a HIDDEN marker row: CONT from D-BT05/039#1 with header keyword 41
  (like the donor's Happy Toys = 40); "Queen's Order card" = select filter 8 value 41. 049 and 050 carry it; check T01.
- [Happy Toys] paragraph = D-BT05/039#1 with keyword 40 (donor DZ-BT09/005).
- Normal/blitz orders: the "Play this ..." paragraph is joined to the effect paragraph (_join_next); one kind-4 row.
- "you may" Yes/No prompts (select 0x10020) show an EMPTY panel on new cards (text tied to real card ids): use a
  two-option choice (0x10004) with labels (050: labels 1104/1105).
- event 9 = beginning of your ride phase (BT03/036); header circle 4 = front-row RC; event 4 = placed by riding from
  card X (trigger filter 1).
- Exact matches: 085 (DZ-SS08/004), 027#1 (DZ-BT03/031).

## Status
Fully encoded + dry-run clean (7): 049, 050, 078, 079, 080, 081, 085. Partly: 005 (#0 search), 007 (#2 Happy Toys),
025 (#1), 027 (#1), 048 (#1).
To do: 005#1 (soul call x1/x2 + put replaced unit into soul), 006 (CONT grants 3 abilities with Alcasal), 007#0/#1,
024 (Chronojet crest CONT grants 3), 025#0 (choice: call / bind + search order), 026 (Arma Arms gauge - new mechanic),
027#0 (order: soul + look 3), 047 Lielua (Mate Unit; D-PR/888#0 has the keyword row, keyword 24), 048#0, 082 (soul AUTO,
EB3 call, put into soul at end of turn), 083 (cost: 2 Queen's Order from soul to deck bottom), 084 (put Idealize Queen's
Fort token in order zone: T01 = 11310), 086 set order with gauge.

## Batch 2 (2026-10-28): 15/20 fully encoded, dry-run clean
New: 005 (both: persona-rode second search; attack: call 1 from soul, or up to 2 different names vs grade 3+ VG),
007 (ride-phase discard reveal Heartluru -> draw, CB1 only; ACT bind this -> call a Happy Toys from drop), 027 (order),
047 Lielua (D-PR/888 mate row, part 207), 048, 082 (event 443 + EB3 call + end-of-turn soul helper), 083 (cost: 2 Queen's
Order from soul to deck bottom, 0x2000b + filter 8 = 41), 084 (Idealize Queen's Fort token 11310 via action 84).
Values: event 443 your other unit placed on RC from soul during your turn (DZ-BT07/110); event 132 ride-phase discard;
event 403 put into soul by your card's ability during your turn; action 84 token into order zone (target 0x280001 +
target filter 1 = token id); action 20 put this card into drop (DZ-BT03/006); action 314 put face down as this card's
(undercover) gauge (DZ-BT03/078); D-PR/888#0 = mate row (keyword 24, action 77 cannot be ridden, 343 = name part).
Tool gotcha: "clear" runs AFTER "entries" - never clear a slot you just filled with entries.
Left: 006 (CONT grants 3 abilities, DZ-DD2/005 pattern: action 88 per granted row, 18 for a CONT), 024 (Chronojet crest
card 313 grants 3), 025#0 (choice call / bind + search order), 026#1/#2 ARMA ARMS (new DZ-BT11 mechanic: needs engine
work), 086 set order with gauge (action 314; choosing from 'this card's gauge' has no real precedent: engine zone 0xF0?),
and the T01 token spec (no_nation) itself (it is needed in the token table, like Rosarossa).
