# How Lock On Victory's AI works (2026-11-01)
Read from output/rom_research/lov_ai_decompiled (tools/re/rts_decompile.py). Game-derived: keep local. Names are the game's own; the meaning of values is my reading.

## Layers
`common/ai.txt` runs every decision (think_ride, think_main, think_attack, think_guard, think_cost, think_ability, think_top_or_bottom...). For each choice it builds a value, then calls the same-named hook in the character script (chara/NNN) and the clan script (clan/NN_name), then the deck script (recipe/NNN). Highest value wins; a small rand(1,100) breaks ties.

## Values
- 9990000 cap = top priority. 2147483647 = always. -2147483648 = never. __value_reset sets, __value_add adds (ignored once always or never).
- Hooks: calc_ride_value, calc_act_ability_value, calc_auto_ability_value, calc_call_circle_value, calc_guard_value, calc_exchange_value, calc_addsoul_value.

## Rules worth porting
- Abilities with a cost are OFF by default (-2147483648); scripts turn them on with __value_reset(v, 0). No-cost ones are on. The opposite of Dear Days 2's generic AI, which says yes to anything payable.
- ACT abilities need a value above 0 to be used at all.
- Ride: same grade loses 100000, each grade up gains 100000, so it rides up; a Break Ride unit gets +10000 at grade 2 to set up.
- Top or bottom: a trigger stays on top (+10000), anything else goes to the bottom (-10000).
- Character files: fav_cards, a list of favourite cards, used in calc_ride_value through is_favorite_card. chara/008 holds Misaki's cards.

## Oracle Think Tank (clan/02), cards in Misaki's deck
- Ride: Goddess of the Sun +2000, Susanoo -2000, Sayorihime -2000, Maiden of Libra -1000, White Hare -1000, Dark Cat -1000, Chocolat -3000, Kaguya +5000, Lozenge +5000.
- Auto, turned on: CEO, Goddess, Libra. Perfect guards top priority.
- ACT: Kaguya and Psychic Bird get no value here, so never by default.
- Guard (higher = guard with it): Psychic Bird -1000, Lozenge -1000, Kaguya -1000.
- Call: Goddess -1000.

## Deck 037 (Tsukuyomi + CEO Amaterasu)
- CEO's draw 5 and Chocolat: top priority. Ride CEO +3000.
- Psychic Bird ACT 10000 only if check_psychic_bird_ability: a ride accident, or exactly 5 soul on Full Moon Tsukuyomi.
- Guard: Dream Eater +5000, Half Moon +3000, Wiseman +2000.

## What went into Dear Days 2 (ai_debug.py, Misaki only)
Ride offsets divided by 1000, Psychic Bird only on a ride accident, Kaguya's ACT off, guard offsets, top or bottom. Kept my own Libra rule (saves two counter blasts for Goddess), stricter than the 3DS, which just pays.
Checked in a real fight on 2026-11-02, see the end of this file.
Not ported: call positions, attack order, power-up targets, the rest of ai.txt.

## Checked against her real fight (log of 2026-11-02)
Working: no rule errors, ride order (Goddess over CEO at 4 damage), Kaguya's ACT stayed off, Kaguya called from forerunner, perfect guard used with a duplicate grade 3 discarded, guard offsets applied (higher weight is picked first: Alarmer 100 before Psychic Bird 99), Goddess's search took a card.
Fixed from that log: top or bottom was reversed (option 0 = top, from ONE observation: Libra stayed on top and was drawn at the drive check); Chocolat tied Dark Cat on the first ride, now -6; Goddess's search took a spare Goddess, now grade 3s score low when already on grade 3 with a spare, second Chocolat 29 at 4+ damage; Hare no longer buries CEO when one is in the soul.
No port needed: heal already prefers face-down damage in retail function_trigger (HEAL_CARD_ADD_WEIGHT); calls of sentinels and triggers already 0; discard picks duplicate grade 3s, like calc_discard_value.
Not ported, no visible problem: attack order (__think_attack_single), guard amounts (__think_guard_single, retail function_guard decides), power trigger targets. Psychic Bird's rule has not fired in a fight: the AI never called her.
Other AI 99 user: Ren. Everyone else runs retail scripts. Other clans can follow the same steps; each needs its deck on a CPU and a fight log.

## Reverse Kai (Lock On Victory, 2026-11-03)
User: Lock On Victory's Kai has a Chaos Breaker deck "to take his ai from". His normal deck is now LOV's Kai deck "Link Joker 1" (decks/top_kai_reverse_chaos.txt;
first vanguard White Night Fenrir). No recipe script plays that exact list: Kai = chara/018 (favourites Infinite Zero, Chaos Breaker, Dragonic Overlord,
The Re-birth: ride value x1.5) + clan/15 Link Joker. Ported to ai_debug.py: ride offsets (clan values / 1000; Infinite Zero 29, Chaos Breaker 28,
Nebula Lord 26 after the AI table's base weights 23/25/24), guard with triggers first (+10, recipe/052's rule). Not ported: Chaos Breaker's lock only
while the opponent has <= 2 locked cards (no rival lock count in DD2's AI calls: PosCardList.IsLock(pos, idx) is per circle), call values, Colony
Maker's hand check. make_ai_table.py: constants past 255 now load through LOADK (Kai's decks overflowed TableSetInit). check_ai_rules 96 of 96.
