"""The game's ONE pool of 512 ability objects per fight (engine abilitypool.c, 10.6.177): every row of every card of both
players, tokens included (the token table's row 0 for every deck + the deck nation's row), takes a slot; when the pool
is full the next abilities are silently not made. A Buddyfight deck's last token, the Gauge Zone, had none (2026-11-15).
Since 10.6.177 a mod card's empty placeholder row (CONT, no steps / keyword / continuous kind / circles / trigger / flags)
takes no slot. shortcut: hard-coded abilities (cards with no rows, e.g. the Energy Generator) are not counted, nor the
handful of rule abilities the manager makes first; upgrade if a count lands within ~20 of 512.

    from vgsim import abilitypool; abilitypool.slots(db, card_ids)
"""
from . import game_features as _gf

POOL = 512
MOD_FIRST = 8721            # abilitypool.c AP_MOD_FIRST
# the installed token table (modloader/cache/runtime/tokens fight_token_card_mod.tbb, 2026-11-15): row 0 for every deck
# (the Energy Generator 511 is hard-coded and a Buddyfight deck gets none) and the Buddyfight nation's row 19
TOKEN_ROWS = {0: [(6351, 10), (4401, 20), (5657, 4), (8328, 20), (18071, 1)],
              19: [(11314, 1), (11316, 1), (11315, 4)]}


def row_empty(a):
    return (a.kind == 1 and not a.steps and (a.hdr["keyword"] & 0xFFFF) == 0 and a.hdr["active_kind"] == 0
            and a.hdr["circle_count"] == 0 and not a.events and a.hdr["flags"] == 0)


def card_slots(card):
    skip = _gf.has("ability_pool_skip_empty") and card.id >= MOD_FIRST
    return sum(1 for a in card.abilities if not (skip and row_empty(a)))


def slots(db, card_ids, nation=0):
    """Ability objects one player's deck (+ its fight tokens) makes at fight start."""
    cards = db["cards"]
    tokens = [cid for row in {0, nation} for cid, n in TOKEN_ROWS.get(row, []) for _ in range(n)]
    return sum(card_slots(cards[c]) for c in list(card_ids) + tokens if c in cards)
