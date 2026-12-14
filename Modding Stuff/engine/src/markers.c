/* ---- Bomb markers (fan set D-IB01) ---------------------------------------------------------------------
 * #included by vgdd2_engine.c after deckfilter.c.
 *
 * The game's marker system (Dragontree, Infinity Eyes): a marker is a card of fight type 4 that the fight
 * creates in each player's token zone (table/fight/fight_token_card.tbb) and FightActPutMarker (action 221,
 * 0x1402fecf0) moves onto a circle's marker list: fighter + 0x470 + 0x28 x marker position (0x140133f90;
 * marker position = circle position + 26, 0x140125b40), list +0xC count, +0x18 FightCard pointers (id at
 * card +0x18). A select with number mode 0x16 asks for the marker card and its circle at once (request kind
 * 0x19). Its circles come from a place query of 0x40 bytes (+0 player, 2 = both sides; +8 card; +0x10 zone
 * count, +0x14 zones; +0x28..+0x3A criteria flags 0..0x12; +0x3B..+0x3F unused), built by the select place
 * resolver 0x1400b8690, evaluated per circle by 0x140120060(query, fighter, player, position) and copied whole
 * into the request (+0x5778). The game's own place 12 ("your RC without a Dragontree marker") is hard-coded
 * to card 4401 (criterion 0xF, 0x1401273f0).
 *
 * The Bomb marker (D-IB01/T01, card id 11010) adds:
 *   place 30        one of your opponent's RC with no Bomb marker: place 0 (the RC zone) for the opponent's
 *                   side, criterion 0xE (a circle) and BOMB_PLACE_TAG at query +0x3C, checked by the
 *                   criteria hook.
 *   event 478       a unit was put on a circle with your Bomb marker: RC placed events 0x140315350(player,
 *                   record, flag) (one call per card placed on RC), the record's circle has a Bomb.
 *   event 479       at the end of your opponent's turn, a unit is on a circle with your Bomb marker: after the
 *                   game's "end of turn" event 70 for the turn player (0x1400d9fac).
 *                   Both events go to the Bomb's owner, the opponent of the circle's player (Bombs are only
 *                   put on the opponent's side), with the unit as the event card, and to the Bomb card itself:
 *                   marker lists are not among the zones the event core 0x140313200 visits, so its hook
 *                   passes the event to the per-card dispatcher 0x140314d10(record, player, event, event card,
 *                   list) for that Bomb. The Bomb's own AUTOs remove it (action 164, FightActRemoval);
 *                   Lethal Bomb, Runaway Explosion and Chain Detonation have order zone AUTOs on them.
 *   condition 1008  the Bomb markers on your opponent's circles, compared with `count` (count_compare 1 or
 *                   more, 2 or less, 3 more, 4 less, 5 equal, 6 not equal).
 *   number 134      5000 x the Bomb markers on your opponent's circles (Blastina's power).
 *   action 443      remove up to `amount` Bomb markers from your opponent's circles (action 164 with them
 *                   as its targets; the effect's own targets are ignored).
 *   action 444      remove this Bomb (the resolving ability's card), the Bomb's own AUTOs (v10.4.4): "this card"
 *                   (target 0x230000) found nothing for a card on a marker position, so action 164 removed
 *                   nothing and the Bomb stayed (2026-10-26 user test on v10.4.3).
 *   event 471       a Bomb marker was removed from one of your opponent's circles (v10.6.53, Runaway Explosion's
 *                   errata): fired ONCE per removal by actions 443 / 444 (four at once = one event; the card's
 *                   AUTO is 1/Turn anyway) to the player who put it, the opponent of the side it is on (Bomb
 *                   +0xE), with an empty event card. Fired when the removal act is made: the AUTO waits in the
 *                   pending list until the removing ability has finished, and by then the Bomb is gone.
 */
#define BOMB_ID         11010u
#define BOMB_PLACE      30
#define BOMB_PLACE_TAG  0x424D4F42u        /* "BOMB" at place query +0x3C */
#define EV_BOMB_PUT     478
#define EV_BOMB_END     479
#define EV_BOMB_GONE    471
#define EV_TURN_END     70
#define COND_BOMBS      1008
#define NUM_BOMB_POWER  134
#define ACT_REMOVE_N    443
#define ACT_REMOVE_SELF 444

typedef void *(*MarkerListFn)(void *fighter, uint16_t pos);
typedef uint8_t *(*AbilityCardFn)(void *ability, int32_t index);   /* 0x1400abb50: an ability's card */
static AbilityCardFn ability_card;
typedef int32_t (*FieldCountFn)(void *fighter, uint16_t pos);
typedef uint8_t *(*FieldRecFn)(void *fighter, uint16_t pos, int32_t i);
typedef uint8_t (*PlaceCritFn)(uint8_t *q, void *fighter, uint16_t player, uint16_t pos);
typedef uint64_t (*RcPlacedFn)(uint16_t player, uint8_t *rec, uint8_t flag);
typedef uint64_t (*FireCoreFn)(uint16_t player, uint16_t ev, uint8_t *card, void *list);
typedef uint8_t (*CardDispatchFn)(uint8_t *rec, uint16_t player, uint16_t ev, uint8_t *card, void *list);

static MarkerListFn marker_list;
static FieldCountFn field_count;
static FieldRecFn field_rec;
static PlaceCritFn placecrit_orig;
static RcPlacedFn rcplaced_orig;
static FireCoreFn firecore_orig;
static CardDispatchFn card_dispatch;
static uint8_t *g_mk_pending;              /* Bomb card the next fired event also goes to */
static uint16_t g_mk_pending_ev;
static int g_mk_logs;

static uint16_t other_player(uint16_t p) { return p == 1 ? 0 : 1; }

static void *mk_fighter(uint16_t player)
{
    uint8_t *g = game();
    return g && player <= 1 ? fighter_of(g + (player + 0x1C) * 0x38) : NULL;
}

/* The Bomb marker on `player`'s circle `pos` (2-6 = RC), or NULL. */
static uint8_t *bomb_at(uint16_t player, uint16_t pos)
{
    void *f = mk_fighter(player);
    uint8_t *l = f ? (uint8_t *)marker_list(f, pos) : NULL;
    int i, n = l ? *(int32_t *)(l + 0xC) : 0;
    uint8_t **d = l ? *(uint8_t ***)(l + 0x18) : NULL;
    for (i = 0; i < n && d; i++)
        if (d[i] && FC_ID(d[i]) == BOMB_ID) return d[i];
    return NULL;
}

/* Bomb markers on `player`'s rear-guard circles; up to `max` of them into out (if not NULL). */
static int bombs_on(uint16_t player, uint8_t **out, int max)
{
    uint16_t pos;
    int n = 0;
    for (pos = 2; pos <= 6; pos++) {
        uint8_t *b = bomb_at(player, pos);
        if (!b) continue;
        if (out && n < max) out[n] = b;
        n++;
    }
    return n;
}

/* The unit record on `player`'s circle `pos`, or NULL. */
static uint8_t *unit_at(uint16_t player, uint16_t pos)
{
    void *f = mk_fighter(player);
    if (!f || field_count(f, pos) <= 0) return NULL;
    return field_rec(f, pos, 0);
}

/* Fire `ev` for the Bomb on `side`'s circle: to its owner (side's opponent) with `unit_rec` as the event
 * card, and through the event core hook to the Bomb card itself. */
static void mk_fire(uint16_t side, uint8_t *bomb, uint16_t ev, uint8_t *unit_rec)
{
    g_mk_pending = bomb;
    g_mk_pending_ev = ev;
    fire_event(other_player(side), ev, unit_rec);
    if (g_mk_pending) {
        g_mk_pending = NULL;
        elog("Bomb marker: event %u was not passed to the marker", ev);
    }
    if (g_mk_logs++ < 100)
        elog("Bomb marker: event %u for player %u's circle %u (unit %u)", ev, side, POS(unit_rec),
             LIVE(unit_rec) ? FC_ID(LIVE(unit_rec)) : 0);
}

/* place 30 (from place_hook): returns 1 and the resolver's result in *ret when it handled the place. */
static int mk_place(uint16_t player, int16_t *place, uint8_t *cs, uint64_t *ret)
{
    int16_t p = 0;                          /* place 0: the RC zone */
    if (!place || *place != BOMB_PLACE || !cs) return 0;
    *ret = place_orig(player, &p, cs);
    GUARDED("place 30", {
        *(uint16_t *)cs = other_player(player);
        cs[0x28 + 0xE] = 1;                     /* criterion 0xE: a circle */
        *(uint32_t *)(cs + 0x3C) = BOMB_PLACE_TAG;
    })
    return 1;
}

static uint8_t placecrit_hook(uint8_t *q, void *fighter, uint16_t player, uint16_t pos)
{
    uint8_t r = placecrit_orig(q, fighter, player, pos);
    if (r && q && *(uint32_t *)(q + 0x3C) == BOMB_PLACE_TAG)
        GUARDED("place 30 check", r = (uint8_t)(pos >= 2 && pos <= 6 && !bomb_at(player, pos)));
    return r;
}

/* v10.6.77: the RC-placed events fire 210 "this unit is placed on RC from your deck" (and 234 / 256 with it) only when
 * the record's previous position is the deck (8, 0x140315584). A card called from among looked-at cards ("look at the
 * top N, call one": action 9 then a select on 0x1a0000) comes from the Look zone 21, so BT15/054 Zorron called by
 * Gancelot Zenith never triggered (user 2026-11-06). Looked-at cards never left the deck (CR 7.7): for an RC placement
 * from the Look zone the game's function runs with the previous position read as the deck, then it is put back.
 * v10.6.122 review: the exe's ePosition table (0x14076b7a8) has ePosition_Look = 20 and ePosition_TokenZone = 21 (the
 * token pool, fight_token_card.tbb position 21; token home zone test 0x14033ee01). 21 turned every TOKEN called to RC
 * into "placed from your deck" (210 / 234 / 256 / 276 / 180 / 196, no 273) for the game's own token cards. FightActLook
 * (0x1400eb340) only sets card flag 0x40 and moves nothing: a card called from among looked-at cards is taken out of
 * the deck itself (card_set_zone 0x140119760 -> previous position 8), so the game already fires 210 for it. Kept on
 * the real Look position 20, which no game code moves a card to: inert unless a card ever reaches RC from there. */
#define LOOK_ZONE_POS 20   /* ePosition_Look (was 21 = ePosition_TokenZone in the PR) */
#define DECK_POS 8
static int g_look_calls;

static int facedown_take(uint8_t *rec);   /* v10.6.87, facedown.c: action 902 (Cold Death Dragon) */
static uint64_t rcplaced_hook(uint16_t player, uint8_t *rec, uint8_t flag)
{
    uint64_t r;
    int from_look = rec && PREV_POS(rec) == LOOK_ZONE_POS && POS(rec) >= 2 && POS(rec) <= 6;
    {
        int skip = 0;
        GUARDED("put face down", skip = facedown_take(rec));
        if (skip) return 0;                      /* put, not called: no placement events (callers ignore the result) */
    }
    if (from_look) {
        PREV_POS(rec) = DECK_POS;
        if (g_look_calls++ < 40)
            elog("placed on RC %u from the Look zone: card %u counts as from the deck (event 210)", POS(rec),
                 LIVE(rec) ? FC_ID(LIVE(rec)) : 0);
    }
    r = rcplaced_orig(player, rec, flag);
    if (from_look) PREV_POS(rec) = LOOK_ZONE_POS;
    GUARDED("DZ-BT11 E2 placed on RC", b11e2_placed(rec));   /* DZ-BT11 E2: event 552 */
    GUARDED("Bomb marker: unit placed", {
        uint16_t pos = rec ? POS(rec) : 0;
        if (pos >= 2 && pos <= 6 && LIVE(rec)) {
            uint16_t side = OWNER(rec);
            uint8_t *bomb = bomb_at(side, pos);
            if (bomb) mk_fire(side, bomb, EV_BOMB_PUT, rec);
        }
    })
    return r;
}

static uint64_t firecore_hook(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    uint64_t r = firecore_orig(player, ev, card, list);
    GUARDED("DZ-BT10 E1 events", dzbt10_e1_event(player, ev, card, list));   /* event 481 after 359 (dzbt10_e1.c) */
    GUARDED("DZ-BT11 E5 events", dzbt11_e5_event(player, ev, card, list));   /* DZ-BT11 E5: 580-582 after 301 / 124 / 6 (dzbt11_e5.c) */
    GUARDED("BT12 E1 events", bt12_e1_event(player, ev, card, list));   /* v10.6.44 BT12 E1: 591 after 119 (bt12_e1.c) */
    GUARDED("DZ-LBT02 E2 events", lbt02_e2_event(player, ev, card, list));   /* DZ-LBT02 E2: 610/611/612/613 after 6 / 26 / 264 (lbt02_e2.c) */
    GUARDED("events 905-907", otherev_event(player, ev, card, list));   /* v10.6.95: 905 / 906 / 907 after 307 / 395 / 192 (otherev.c) */
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    GUARDED("gc1 event 919", gc1_event(player, ev, card, list));   /* 919 after 58 (gc1.c) */
#endif
    if (g_mk_pending && ev == g_mk_pending_ev) {
        uint8_t *bomb = g_mk_pending;
        g_mk_pending = NULL;
        GUARDED("Bomb marker: its own event", {
            uint8_t rec[0xBA0];
            rec_init(rec, bomb);
            card_dispatch(rec, OWNER(rec), ev, card, list);
        })
    }
    return r;
}

/* After event 70 (end of `player`'s turn): event 479 for every Bomb on their circles with a unit. */
static void mk_turn_end(uint16_t player)
{
    uint16_t pos;
    for (pos = 2; pos <= 6; pos++) {
        uint8_t *bomb = bomb_at(player, pos);
        uint8_t *unit = bomb ? unit_at(player, pos) : NULL;
        if (unit && LIVE(unit)) {
            uint8_t rec[0xBA0];
            rec_init(rec, LIVE(unit));
            mk_fire(player, bomb, EV_BOMB_END, rec);
        }
    }
}

static uint8_t mk_condition(void *ctx, int count, uint16_t cmp)
{
    uint8_t r = 0;
    GUARDED("condition 1008", {
        int n = bombs_on(other_player(*(uint16_t *)((uint8_t *)ctx + 4)), NULL, 0);
        switch (cmp) {
        case 2: r = n <= count; break;
        case 3: r = n > count; break;
        case 4: r = n < count; break;
        case 5: r = n == count; break;
        case 6: r = n != count; break;
        default: r = n >= count; break;
        }
    })
    return r;
}

static int mk_number(void *ctx)
{
    int n = 0;
    GUARDED("number 134", n = bombs_on(other_player(*(uint16_t *)((uint8_t *)ctx + 4)), NULL, 0));
    return 5000 * n;
}

/* action 443 (from eff_hook): the game's removal (action 164) on up to `amount` Bomb markers of the
 * opponent of player `a` (the effect dispatcher's acting player). */
static void *mk_remove(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    uint8_t *bombs[5];
    CardList list;
    void *r;
    int16_t action = *(int16_t *)(eff + 0x68);
    int n;
    if (action == ACT_REMOVE_SELF) {
        uint8_t *g = game(), *src = g ? (uint8_t *)LIVE(EFFECT_SRC(g)) : NULL;
        if ((!src || FC_ID(src) != BOMB_ID) && g && *(void **)EFFECT_CTX(g) && ability_card)
            src = ability_card(*(void **)EFFECT_CTX(g), 0);
        n = src && FC_ID(src) == BOMB_ID;
        bombs[0] = src;
        elog("action 444: removing this Bomb: %s (zone %u, side %u)", n ? "found" : "NOT a Bomb", src ? CARD_ZONE(src) : 0,
             src ? *(uint16_t *)(src + 0xE) : 0);
    } else {
        int want = *(int32_t *)(eff + 0x6C);
        n = bombs_on(other_player(a), bombs, 5);
        if (n > 5) n = 5;
        if (want > 0 && n > want) n = want;
        elog("action 443: removing %d Bomb marker(s) (player %u)", n, a);
    }
    if (n <= 0) return NULL;
    memset(&list, 0, sizeof list);
    if (targets) memcpy(&list, targets, sizeof list);   /* keep the game list's allocator */
    list.count = n;
    list.cap = n;
    list.data = (void **)bombs;
    *(int16_t *)(eff + 0x68) = 164;
    r = eff_orig(x, a, b, c, row, eff, (uint8_t *)&list, addl);
    *(int16_t *)(eff + 0x68) = action;
    if (g_mk_logs++ < 100) elog("action %d: removal act %p", action, r);
    if (r) GUARDED("Bomb marker: removed event", {
        uint16_t side = *(uint16_t *)(bombs[0] + 0xE);
        if (side <= 1) {
            fire_empty(other_player(side), EV_BOMB_GONE);
            if (g_mk_logs++ < 100)
                elog("Bomb marker: event %u (removed from player %u's circle) to player %u", EV_BOMB_GONE, side,
                     other_player(side));
        }
    })
    return r;
}

/* ---- card query list guard (v10.4.2) ----------------------------------------------------------------------
 * query_zone_cards 0x14011c870 appends each matching card to the caller's output list (+0xC count, +0x10
 * capacity, +0x18 data) without checking the capacity; most callers allocate 0xB8 = 184 entries. Query zone 0x29
 * (all of a player's cards: many screens and abilities ask for it) overflowed once a player had more cards than
 * that, token-zone tokens included: two crashes on 2026-10-26 (dumps: player 1's token zone held 140 cards =
 * 54 of row 0 + 30 Bombs + 56 Stoicheia tokens, on top of 56 other cards; write at 0x14011ca83). Both append
 * sites now skip the card when the list is full (capacity > 0 and count >= capacity), which only changes queries
 * that used to write past their list. */
static int g_qlist_hooked, g_qlist_full_logs;

static void qlist_guard(Regs *r, uint64_t skip_to)
{
    GUARDED("card query list guard", {
        int32_t cap = *(int32_t *)((uint8_t *)r->rsi + 0x10);
        if (cap > 0 && (int64_t)r->r8 >= cap) {
            r->resume = skip_to;
            if (g_qlist_full_logs++ < 5)
                elog("card query: result list full (%d cards), card skipped instead of writing past the list", cap);
        }
    })
}
static void qlist_guard_field_cb(Regs *r) { qlist_guard(r, (uint64_t)RVA(0x14011c9a5)); }
static void qlist_guard_zone_cb(Regs *r) { qlist_guard(r, (uint64_t)RVA(0x14011ca87)); }

static void install_qlist_guard(void)
{
    /* lea eax,[r8+1]; mov [rsi+0xC],eax; mov rax,[rsi+0x18]; mov [rax+r8*8],r9 (field) / rbx (zone) */
    static const uint8_t field_bytes[] = {0x41, 0x8d, 0x40, 0x01, 0x89, 0x46, 0x0c, 0x48, 0x8b, 0x46, 0x18, 0x4e, 0x89,
                                          0x0c, 0xc0};
    static const uint8_t zone_bytes[] = {0x41, 0x8d, 0x40, 0x01, 0x89, 0x46, 0x0c, 0x48, 0x8b, 0x46, 0x18, 0x4a, 0x89,
                                         0x1c, 0xc0};
    g_qlist_hooked = mid_hook("card query append (field)", RVA(0x14011c996), field_bytes, sizeof field_bytes,
                              qlist_guard_field_cb);
    g_qlist_hooked += mid_hook("card query append (zone)", RVA(0x14011ca78), zone_bytes, sizeof zone_bytes,
                               qlist_guard_zone_cb);
}

/* ---- Bomb abilities without the activation animation (v10.4.3) ------------------------------------------
 * The cost payment act shows "skill activated" for every ability (skill_activate_anim_request 0x14031dd00, frame
 * 0 of its state): it refreshes the card's zone views by (card_owner, zone) and queues FightAnimActSkillActivate,
 * whose update 0x140107ce0 reads the card object's position (0x14033f310). For a Bomb (a marker on the OTHER
 * player's circle) that object was gone by then: crash at 0x14033f310 with NULL (2026-10-26 22:59, the Bomb's
 * own "remove this marker" AUTO; Lethal Bomb / Runaway Explosion, in the order zone, were fine). The game has a
 * no-animation path in that function (loc_14031dd5e: next state 6, used for ability kind 8 / some cards); Bomb
 * abilities take it. And 0x14033f310 (card object -> position, 34 callers) answers 0x15 (token zone: animations
 * skip the card) for a NULL object instead of reading address 0x638. */
typedef uint64_t (*SkillAnimFn)(uint8_t *act);
static SkillAnimFn skillanim_orig;
static int g_skillanim_hooked, g_objpos_replaced, g_objpos_null_logs;

static uint64_t skillanim_hook(uint8_t *act)
{
    int skip = 0;
    GUARDED("Bomb ability animation", {
        if (*(int32_t *)(act + 0x120) == 0 && *(int32_t *)(act + 0xDB0) <= 0) {
            uint8_t *card = ability_card(*(void **)(act + 0x210), 0);
            skip = card && FC_ID(card) == BOMB_ID;
        }
    })
    if (skip) {
        typedef uint64_t (*NextFn)(uint8_t *act, int32_t state);
        NextFn next = *(NextFn *)(*(uint8_t **)act + 0x128);
        if (g_mk_logs++ < 100) elog("Bomb marker: its ability activates without the animation");
        return next(act, 6);
    }
    return skillanim_orig(act);
}

static uint16_t objpos_hook(uint8_t *obj)
{
    if (!obj) {
        if (g_objpos_null_logs++ < 20) elog("card object position asked for a missing object: answered token zone");
        return 0x15;
    }
    return *(void **)(obj + 0x638) ? *(uint16_t *)(obj + 0x146) : 0;
}

static void install_bomb_anim_fix(void)
{
    static const uint8_t anim_bytes[] = {0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7c, 0x24, 0x18, 0x4c, 0x89, 0x74,
                                         0x24, 0x20};
    static const uint8_t pos_bytes[] = {0x48, 0x83, 0xb9, 0x38, 0x06, 0x00, 0x00, 0x00, 0x75, 0x03, 0x33, 0xc0, 0xc3,
                                        0x0f, 0xb7, 0x81, 0x46, 0x01, 0x00, 0x00, 0xc3};
    ability_card = (AbilityCardFn)RVA(0x1400abb50);
    skillanim_orig = (SkillAnimFn)hook("skill activation animation", RVA(0x14031dd00), anim_bytes, sizeof anim_bytes,
                                       (void *)skillanim_hook);
    g_skillanim_hooked = skillanim_orig != NULL;
    /* full replacement: the whole 21-byte function is checked, the trampoline is never used */
    g_objpos_replaced = hook("card object position", RVA(0x14033f310), pos_bytes, sizeof pos_bytes,
                             (void *)objpos_hook) != NULL;
}

/* ---- a Bomb belongs to the side it is on (v10.4.3) --------------------------------------------------------
 * A card keeps its owner at +0xC and the player whose zones hold it at +0xE (zone_insert 0x1401323c0 sets +0xE
 * from the fighter, +0x440). card_owner 0x140117590 (268 callers) returns +0xC (or the other player for flag
 * 0x1000, overDress), and the game finds a card's zone, view and lists through it: removal (FightActRemoveCard ->
 * 0x140116a10 -> fighter_of(card_owner)), the "skill activated" view refresh, card views. A Bomb put on the
 * opponent's circle keeps its owner, so all of those looked in the wrong player's lists (the 22:59 crash). The
 * game never meets this: its markers on the other side (Infinity Eyes) have no abilities and are never removed.
 * card_owner is replaced: unchanged for every card except a Bomb, which answers +0xE (the side it is on) while
 * that is 0 or 1. Who put a Bomb is still known: always the opponent of the circle's player (markers.c). */
static int g_owner_replaced;

static uint16_t cardowner_hook(uint8_t *card)
{
    uint16_t p = *(uint16_t *)(card + 0xC);
    if (*(uint32_t *)(card + 0x5C) & 0x1000) p = p != 1 ? 1 : 0;      /* the game's own rule (0x140126e60) */
    if (FC_ID(card) == BOMB_ID) {
        uint16_t side = *(uint16_t *)(card + 0xE);
        if (side <= 1) p = side;
    }
    return p;
}

static void install_bomb_owner(void)
{
    static const uint8_t owner_bytes[] = {0x8b, 0x41, 0x5c, 0x0f, 0xb7, 0x51, 0x0c, 0xc1, 0xe8, 0x0c, 0xa8, 0x01, 0x74,
                                          0x08, 0x0f, 0xb7, 0xca, 0xe9, 0xba, 0xf8, 0x00, 0x00, 0x0f, 0xb7, 0xc2, 0xc3};
    /* full replacement of the 26-byte leaf (it ends in a rel32 jmp, so the trampoline is never used) */
    g_owner_replaced = hook("card owner", RVA(0x140117590), owner_bytes, sizeof owner_bytes, (void *)cardowner_hook) != NULL;
}

/* ---- Bomb circle badge (v10.4.5, icon drawn directly since v10.4.6) -------------------------------------------
 * The field view 0x14034eac0 draws, per circle, the Dragontree badge (a small model, list entry 8 = this side /
 * 9 = the other, drawn at 0x14034ef27) plus the marker count as 3D text (formatted by 0x1402c8910("%d") at
 * 0x14034f09c, drawn by 0x1402c6920 at 0x14034f0fb), when 0x140126d00(side, circle) counts Dragontree markers
 * there; Infinity Eyes has its own badge. Other markers get nothing. For a circle with a Bomb and no Dragontree
 * marker: the count function answers 1, the badge model is skipped (mid hook before its draw call) and, in place
 * of the count text (mid hook after the formatting; resumes past the text draw), the Bomb icon is drawn: sprite
 * 245 of the card-text sheet 0xd (= badge code 51 at normal size, the user's explosion icon from icons/icons.json)
 * as a 3D sprite the way 0x1402c6920 draws text: [ctx+0x3808] = 1 (3D), push (matrix x diag(0.01)), sprite_draw,
 * pop ([ctx+0x1804]--), restore. The matrix is the count text's (rsp+0x50, 4 rows, from 0x14034c710: scale 0.5,
 * tilted 20 degrees to the camera) with its translation moved back to the badge model's ([rbp], row 3 of the model
 * matrix; the text sits +0.17/0.05/0.21 from it), so the icon is centred where the Dragontree icon is. Only one
 * Bomb fits on a circle, so no count. (v10.4.5 put the icon tag into the count text: the count font is digits
 * only, so it read "00031".) */
#define BADGE_BOMB_SPRITE 245          /* 243 + 2 * (51 - 50): badge code 51, normal size (atlas.py) */
#define BADGE_BOMB_SCALE 1.6f          /* 35 px sprite -> ~56 px, about the Dragontree icon next to 3D digits */
typedef int32_t (*DtCountFn)(uint16_t side, uint16_t pos);
typedef uint8_t *(*SheetByIdFn)(int32_t id);
typedef float *(*MatMulFn)(const float *a, float *out, const float *b);
typedef void (*MatPushFn)(uint8_t *ctx, const float *m);
typedef void (*SpriteDrawFn)(uint8_t *ctx, uint32_t flags, uint8_t *sheet, int32_t sprite, int32_t x, int32_t y,
                             float sx, float sy, int32_t rot, float alpha, uint32_t color);
static DtCountFn dtcount_orig;
static SheetByIdFn bb_sheet;
static MatMulFn bb_mul;
static MatPushFn bb_push;
static SpriteDrawFn bb_draw;
static int g_badge_bomb, g_badge_hooked, g_badge_logs;

static int32_t dtcount_hook(uint16_t side, uint16_t pos)
{
    int32_t n = dtcount_orig(side, pos);
    g_badge_bomb = 0;
    if (n <= 0)
        GUARDED("Bomb badge", {
            if (pos >= 2 && pos <= 6 && bomb_at(side, pos)) {
                n = 1;
                g_badge_bomb = 1;
            }
        })
    return n;
}

/* Draw the Bomb icon centred on `pos` (x, y, z) with the rotation/scale rows of `text_m`. 0 = sheet without it. */
static int bomb_badge_draw(uint8_t *ctx, const float *text_m, const float *pos)
{
    static const float scale[16] = {0.01f, 0, 0, 0, 0, 0.01f, 0, 0, 0, 0, 0.01f, 0, 0, 0, 0, 1.0f};
    float m[16], out[16], *top;
    uint8_t *sheet, *rec;
    const uint8_t *gtsh;
    int32_t save;
    if (!ctx || !text_m || !pos || !(sheet = bb_sheet(0xd))) return 0;
    gtsh = *(const uint8_t *const *)(sheet + 0x18);
    rec = *(uint8_t **)(sheet + 0x20);
    if (!gtsh || !rec || memcmp(gtsh, "GTSH", 4) != 0 || *(const uint32_t *)(gtsh + 0xC) <= BADGE_BOMB_SPRITE)
        return 0;
    rec += 12 * BADGE_BOMB_SPRITE;                         /* {parts, offset, pivot x, pivot y} */
    memcpy(m, text_m, sizeof m);
    m[12] = pos[0];
    m[13] = pos[1];
    m[14] = pos[2];
    m[15] = 1.0f;
    save = *(int32_t *)(ctx + 0x3808);
    *(int32_t *)(ctx + 0x3808) = 1;
    top = bb_mul(m, out, scale);
    bb_push(ctx, top ? top : out);
    /* the pivot (the sprite's centre) lands on x + pivot, y + pivot: put it on the badge point */
    bb_draw(ctx, 1, sheet, BADGE_BOMB_SPRITE, -*(int16_t *)(rec + 8), -*(int16_t *)(rec + 10), BADGE_BOMB_SCALE,
            BADGE_BOMB_SCALE, 0, 1.0f, 0xFFFFFFFFu);
    (*(int32_t *)(ctx + 0x1804))--;
    *(int32_t *)(ctx + 0x3808) = save;
    return 1;
}

static void badge_model_cb(Regs *r)          /* before the Dragontree badge model's draw call */
{
    if (g_badge_bomb) r->resume = (uint64_t)RVA(0x14034ef2c);
}

static void badge_text_cb(Regs *r)           /* right after the count was formatted: draw the icon, skip the text */
{
    if (!g_badge_bomb) return;
    g_badge_bomb = 0;
    r->resume = (uint64_t)RVA(0x14034f100);
    GUARDED("Bomb badge icon", {
        int drawn = bomb_badge_draw((uint8_t *)r->rdi, (const float *)(r->rsp + 0x50), (const float *)r->rbp);
        if (g_badge_logs++ < 5) elog(drawn ? "Bomb badge icon drawn" : "Bomb badge: no icon sprite %d in the "
                                     "card-text sheet (run modtool build-icons)", BADGE_BOMB_SPRITE);
    })
}

static void install_bomb_badge(void)
{
    static const uint8_t count_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57, 0x48, 0x83,
                                          0xec, 0x20};
    static const uint8_t model_bytes[] = {0x44, 0x8b, 0x85, 0x60, 0x04, 0x00, 0x00, 0x45, 0x33, 0xc9, 0x48, 0x8b, 0xd7,
                                          0x49, 0x8b, 0xcf};
    static const uint8_t text_bytes[] = {0xc6, 0x44, 0x24, 0x48, 0x00, 0x48, 0x8d, 0x4c, 0x24, 0x50, 0xc7, 0x44, 0x24,
                                         0x40, 0xff, 0xff, 0xff, 0xff};
    /* all three or none: a half-installed badge could hide the Dragontree badge or the count */
    if (memcmp(RVA(0x140126d00), count_bytes, sizeof count_bytes) != 0 ||
        memcmp(RVA(0x14034ef17), model_bytes, sizeof model_bytes) != 0 ||
        memcmp(RVA(0x14034f0a1), text_bytes, sizeof text_bytes) != 0) {
        elog("Bomb badge: unexpected bytes at a field view site, NOT installed");
        return;
    }
    bb_sheet = (SheetByIdFn)RVA(0x14027ffb0);
    bb_mul = (MatMulFn)RVA(0x14004abf0);
    bb_push = (MatPushFn)RVA(0x1402c64e0);
    bb_draw = (SpriteDrawFn)RVA(0x1403b6f80);
    dtcount_orig = (DtCountFn)hook("Dragontree count", RVA(0x140126d00), count_bytes, sizeof count_bytes,
                                   (void *)dtcount_hook);
    g_badge_hooked = dtcount_orig != NULL &&
        mid_hook("marker badge model", RVA(0x14034ef17), model_bytes, sizeof model_bytes, badge_model_cb) &&
        mid_hook("marker badge count", RVA(0x14034f0a1), text_bytes, sizeof text_bytes, badge_text_cb);
}

static int g_markers_hooked;

static void install_markers(void)
{
    static const uint8_t crit_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x56, 0x57,
                                         0x41, 0x54};
    static const uint8_t placed_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89,
                                           0x74, 0x24, 0x18};
    static const uint8_t core_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x4c, 0x89, 0x4c, 0x24, 0x20, 0x4c, 0x89,
                                         0x44, 0x24, 0x18};
    marker_list = (MarkerListFn)RVA(0x140133f90);
    field_count = (FieldCountFn)RVA(0x140133f30);
    field_rec = (FieldRecFn)RVA(0x140133de0);
    card_dispatch = (CardDispatchFn)RVA(0x140314d10);
    install_qlist_guard();                 /* v10.4.2: independent of the Bomb hooks */
    install_bomb_anim_fix();               /* v10.4.3 */
    install_bomb_owner();                  /* v10.4.3 */
    install_bomb_badge();                  /* v10.4.5 */
    /* all three or none: a Bomb that can be put but never leaves would be worse than no Bomb */
    if (memcmp(RVA(0x140120060), crit_bytes, sizeof crit_bytes) != 0 ||
        memcmp(RVA(0x140315350), placed_bytes, sizeof placed_bytes) != 0 ||
        memcmp(RVA(0x140313200), core_bytes, sizeof core_bytes) != 0) {
        elog("Bomb markers: unexpected bytes at a hook site, NOT installed");
        return;
    }
    placecrit_orig = (PlaceCritFn)hook("place criteria", RVA(0x140120060), crit_bytes, sizeof crit_bytes,
                                       (void *)placecrit_hook);
    rcplaced_orig = (RcPlacedFn)hook("RC placed events", RVA(0x140315350), placed_bytes, sizeof placed_bytes,
                                     (void *)rcplaced_hook);
    firecore_orig = (FireCoreFn)hook("event core", RVA(0x140313200), core_bytes, sizeof core_bytes,
                                     (void *)firecore_hook);
    g_markers_hooked = placecrit_orig && rcplaced_orig && firecore_orig;
}

/* ---- self test ------------------------------------------------------------------------------------------ */

static uint8_t t_mk_game[0x2000];
static uint8_t t_mk_lists[2][8][0x20];        /* [player][pos] marker list: +0xC count, +0x18 data */
static uint8_t *t_mk_list_data[2][8][2];
static uint8_t t_mk_bomb[2][8][0x40];          /* fake Bomb cards (id at +0x18) */
static uint8_t t_mk_other[0x40];               /* a Dragontree marker */
static uint8_t t_mk_units[2][8][REC_SIZE];     /* field records */
static uint8_t t_mk_live[2][8][0x40];
static int t_mk_has_unit[2][8];
static int t_mk_fires, t_mk_dispatches;
static uint16_t t_mk_fire_player, t_mk_fire_ev, t_mk_disp_ev;
static uint8_t *t_mk_disp_card;
static int16_t t_mk_eff_action;
static int t_mk_eff_count;

static int t_mk_player_of(void *slot) { return (int)(((uint8_t *)slot - t_mk_game) / 0x38) - 0x1C; }
static void *t_mk_fighter(void *slot) { return slot; }
static void *t_mk_marker_list(void *f, uint16_t pos) { return pos < 8 ? t_mk_lists[t_mk_player_of(f)][pos] : NULL; }
static int32_t t_mk_field_count(void *f, uint16_t pos) { return pos < 8 && t_mk_has_unit[t_mk_player_of(f)][pos]; }
static uint8_t *t_mk_field_rec(void *f, uint16_t pos, int32_t i) { (void)i; return t_mk_units[t_mk_player_of(f)][pos]; }
static void t_mk_fire(uint16_t p, uint16_t ev, uint8_t *card)
{
    uint8_t list[0x20] = {0};
    t_mk_fires++; t_mk_fire_player = p; t_mk_fire_ev = ev;
    firecore_hook(p, ev, card, list);
}
static uint64_t t_mk_core(uint16_t p, uint16_t ev, uint8_t *card, void *list) { (void)p; (void)ev; (void)card; (void)list; return 0; }
static uint8_t t_mk_dispatch(uint8_t *rec, uint16_t p, uint16_t ev, uint8_t *card, void *list)
{
    (void)p; (void)card; (void)list;
    t_mk_dispatches++; t_mk_disp_ev = ev; t_mk_disp_card = (uint8_t *)LIVE(rec);
    return 1;
}
static void *t_mk_rec_init(uint8_t *dst, void *live) { memset(dst, 0, REC_SIZE); LIVE(dst) = live; return dst; }
static uint64_t t_mk_place_orig(uint16_t pl, int16_t *place, uint8_t *cs) { (void)pl; cs[0x10] = (uint8_t)(*place + 1); return 9; }
static uint8_t t_mk_crit_true(uint8_t *q, void *f, uint16_t p, uint16_t pos) { (void)q; (void)f; (void)p; (void)pos; return 1; }
static uint16_t t_mk_placed_prev;
static uint64_t t_mk_placed_orig(uint16_t p, uint8_t *rec, uint8_t flag) { (void)p; (void)flag; t_mk_placed_prev = rec ? PREV_POS(rec) : 0; return 3; }
static void *t_mk_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)ad;
    t_mk_eff_action = *(int16_t *)(eff + 0x68);
    t_mk_eff_count = tg ? *(int32_t *)(tg + 0xC) : -1;
    return (void *)5;
}

static int32_t t_mk_dt;
static int32_t t_mk_dtcount(uint16_t side, uint16_t pos) { (void)side; (void)pos; return t_mk_dt; }
/* Bomb badge drawing stand-ins: a sheet with sprites 0..t_bb_sprites-1, sprite 245 pivot (18, 16) */
static uint8_t t_bb_gtsh[32], t_bb_recs[12 * 247], t_bb_sheet_obj[0x28], t_bb_ctx[0x3810];
static uint32_t t_bb_sprites;
static int t_bb_pushes, t_bb_draws, t_bb_mode_at_draw, t_bb_depth_at_draw;
static float t_bb_pushed[16];
static int32_t t_bb_args[4];
static float t_bb_scale;
static uint8_t *t_bb_sheet(int32_t id)
{
    if (id != 0xd) return NULL;
    memcpy(t_bb_gtsh, "GTSH", 4);
    *(uint32_t *)(t_bb_gtsh + 0xC) = t_bb_sprites;
    *(int16_t *)(t_bb_recs + 12 * 245 + 8) = 18;
    *(int16_t *)(t_bb_recs + 12 * 245 + 10) = 16;
    *(uint8_t **)(t_bb_sheet_obj + 0x18) = t_bb_gtsh;
    *(uint8_t **)(t_bb_sheet_obj + 0x20) = t_bb_recs;
    return t_bb_sheet_obj;
}
static float *t_bb_mul(const float *a, float *out, const float *b)
{
    int i, j, k;
    for (i = 0; i < 4; i++)
        for (j = 0; j < 4; j++) {
            float v = 0;
            for (k = 0; k < 4; k++) v += b[4 * i + k] * a[4 * k + j];
            out[4 * i + j] = v;
        }
    return out;
}
static void t_bb_push(uint8_t *ctx, const float *m)
{
    memcpy(t_bb_pushed, m, sizeof t_bb_pushed);
    (*(int32_t *)(ctx + 0x1804))++;
    t_bb_pushes++;
}
static void t_bb_draw(uint8_t *ctx, uint32_t flags, uint8_t *sheet, int32_t sprite, int32_t x, int32_t y, float sx,
                      float sy, int32_t rot, float alpha, uint32_t color)
{
    (void)sy; (void)rot; (void)alpha; (void)color;
    t_bb_draws++;
    t_bb_args[0] = (int32_t)flags; t_bb_args[1] = sprite; t_bb_args[2] = x; t_bb_args[3] = y;
    t_bb_scale = sx;
    t_bb_mode_at_draw = *(int32_t *)(ctx + 0x3808);
    t_bb_depth_at_draw = *(int32_t *)(ctx + 0x1804);
    (void)sheet;
}

static void t_mk_reset(void)
{
    int p, pos;
    memset(t_mk_lists, 0, sizeof t_mk_lists);
    memset(t_mk_has_unit, 0, sizeof t_mk_has_unit);
    for (p = 0; p < 2; p++)
        for (pos = 0; pos < 8; pos++) {
            *(uint8_t ***)(t_mk_lists[p][pos] + 0x18) = t_mk_list_data[p][pos];
            *(uint32_t *)(t_mk_bomb[p][pos] + 0x18) = BOMB_ID;
            *(uint16_t *)(t_mk_bomb[p][pos] + 0xE) = (uint16_t)p;     /* the side it is on */
            memset(t_mk_units[p][pos], 0, REC_SIZE);
            OWNER(t_mk_units[p][pos]) = (uint16_t)p;
            POS(t_mk_units[p][pos]) = (uint16_t)pos;
            *(uint32_t *)(t_mk_live[p][pos] + 0x18) = 9000 + p * 10 + pos;
            LIVE(t_mk_units[p][pos]) = t_mk_live[p][pos];
        }
    *(uint32_t *)(t_mk_other + 0x18) = 4401;
    t_mk_fires = t_mk_dispatches = 0;
    t_mk_disp_card = NULL;
}

static void t_mk_put(int p, int pos, uint8_t *card)
{
    int n = *(int32_t *)(t_mk_lists[p][pos] + 0xC);
    t_mk_list_data[p][pos][n] = card;
    *(int32_t *)(t_mk_lists[p][pos] + 0xC) = n + 1;
}

static void self_test_markers(void)
{
    MarkerListFn ml0 = marker_list; FieldCountFn fc0 = field_count; FieldRecFn fr0 = field_rec;
    FighterFn fo0 = fighter_of; FireFn f0 = fire_event; FireCoreFn core0 = firecore_orig;
    CardDispatchFn cd0 = card_dispatch; RecInitFn ri0 = rec_init; PlaceFn pl0 = place_orig;
    PlaceCritFn pc0 = placecrit_orig; RcPlacedFn rp0 = rcplaced_orig; EffFn e0 = eff_orig;
    uint8_t ctx[0x10] = {0}, q[0x40], eff[0x8C];
    uint64_t ret = 0;
    int16_t place;
    elog("card query list guard:");
    {
        Regs r;
        uint8_t list[0x20] = {0};
        CHECK(g_qlist_hooked == 2 && RVA(0x14011c996)[0] == 0xFF && RVA(0x14011ca78)[0] == 0xFF,
              "both card query append sites hooked");
        memset(&r, 0, sizeof r);
        r.rsi = (uint64_t)list;
        *(int32_t *)(list + 0x10) = 184;
        r.r8 = 183; qlist_guard_zone_cb(&r);
        CHECK(r.resume == 0, "room left: the card is appended");
        r.r8 = 184; qlist_guard_zone_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x14011ca87), "zone walk: a full list skips the card");
        r.resume = 0; r.r8 = 200; qlist_guard_field_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x14011c9a5), "field walk: a full list skips the card");
        r.resume = 0; *(int32_t *)(list + 0x10) = 0; r.r8 = 5; qlist_guard_zone_cb(&r);
        CHECK(r.resume == 0, "a list without a capacity is left alone");
    }
    elog("Bomb ability animation:");
    {
        uint8_t obj[0x700];
        memset(obj, 0, sizeof obj);
        CHECK(g_skillanim_hooked && g_objpos_replaced && RVA(0x14031dd00)[0] == 0xFF && RVA(0x14033f310)[0] == 0xFF,
              "skill activation animation hooked, card object position replaced");
        CHECK(objpos_hook(NULL) == 0x15, "missing card object -> token zone (the animation skips it)");
        *(uint16_t *)(obj + 0x146) = 29;
        CHECK(objpos_hook(obj) == 0, "object without +0x638 -> 0, as the game");
        *(void **)(obj + 0x638) = obj;
        CHECK(objpos_hook(obj) == 29, "object with +0x638 -> its position, as the game");
    }
    elog("Bomb owner:");
    {
        uint8_t c[0x70];
        memset(c, 0, sizeof c);
        CHECK(g_owner_replaced && RVA(0x140117590)[0] == 0xFF, "card owner replaced");
        *(uint16_t *)(c + 0xC) = 0; *(uint16_t *)(c + 0xE) = 1; *(uint32_t *)(c + 0x18) = 4401;
        CHECK(cardowner_hook(c) == 0, "other cards: the owner (+0xC), wherever they are");
        *(uint32_t *)(c + 0x5C) = 0x1000;
        CHECK(cardowner_hook(c) == 1, "flag 0x1000: the other player, as the game");
        *(uint32_t *)(c + 0x5C) = 0; *(uint32_t *)(c + 0x18) = BOMB_ID;
        CHECK(cardowner_hook(c) == 1, "a Bomb on the opponent's side: that side");
        *(uint16_t *)(c + 0xE) = 0;
        CHECK(cardowner_hook(c) == 0, "a Bomb in its owner's token zone: the owner");
        *(uint16_t *)(c + 0xE) = 2;
        CHECK(cardowner_hook(c) == 0, "a Bomb with no side (+0xE 2): the owner");
    }
    elog("Bomb markers:");
    CHECK(g_markers_hooked && RVA(0x140120060)[0] == 0xFF && RVA(0x140315350)[0] == 0xFF &&
          RVA(0x140313200)[0] == 0xFF, "marker hooks installed (place criteria, RC placed events, event core)");
    marker_list = t_mk_marker_list; field_count = t_mk_field_count; field_rec = t_mk_field_rec;
    fighter_of = t_mk_fighter; fire_event = t_mk_fire; firecore_orig = t_mk_core; card_dispatch = t_mk_dispatch;
    rec_init = t_mk_rec_init; place_orig = t_mk_place_orig; placecrit_orig = t_mk_crit_true;
    rcplaced_orig = t_mk_placed_orig; eff_orig = t_mk_eff_orig;
    g_test_game = t_mk_game;

    /* counts: Bombs on player 1's RC 2 and 4, a Dragontree on 3, a Bomb on player 0's 5 */
    t_mk_reset();
    t_mk_put(1, 2, t_mk_bomb[1][2]); t_mk_put(1, 3, t_mk_other); t_mk_put(1, 4, t_mk_other);
    t_mk_put(1, 4, t_mk_bomb[1][4]); t_mk_put(0, 5, t_mk_bomb[0][5]);
    CHECK(bomb_at(1, 2) == t_mk_bomb[1][2] && bomb_at(1, 4) == t_mk_bomb[1][4] && !bomb_at(1, 3) &&
          !bomb_at(1, 5), "a Bomb is found on its circle only, also behind another marker");
    CHECK(bombs_on(1, NULL, 0) == 2 && bombs_on(0, NULL, 0) == 1, "Bombs counted per side");
    *(uint16_t *)(ctx + 4) = 0;                               /* player 0: the opponent (1) has 2 */
    CHECK(mk_condition(ctx, 2, 1) && !mk_condition(ctx, 3, 1) && mk_condition(ctx, 2, 2) &&
          !mk_condition(ctx, 1, 2) && mk_condition(ctx, 2, 5) && mk_condition(ctx, 1, 3) &&
          mk_condition(ctx, 3, 4) && mk_condition(ctx, 1, 6), "condition 1008 compares the opponent's Bombs");
    CHECK(mk_number(ctx) == 10000, "number 134 = 5000 x the opponent's Bombs");
    *(uint16_t *)(ctx + 4) = 1;
    CHECK(mk_number(ctx) == 5000 && mk_condition(ctx, 1, 5), "...seen from the other player");

    /* place 30: the opponent's RC, criterion 0xE, the tag; other places untouched */
    memset(q, 0, sizeof q);
    place = BOMB_PLACE;
    CHECK(mk_place(0, &place, q, &ret) && ret == 9 && q[0x10] == 1 && *(uint16_t *)q == 1 && q[0x36] == 1 &&
          *(uint32_t *)(q + 0x3C) == BOMB_PLACE_TAG, "place 30 = place 0 for the opponent + tag");
    place = 12;
    CHECK(!mk_place(0, &place, q, &ret), "place 12 is left to the game");
    CHECK(placecrit_hook(q, NULL, 1, 2) == 0 && placecrit_hook(q, NULL, 1, 3) == 1 &&
          placecrit_hook(q, NULL, 1, 1) == 0, "place 30 check: no Bomb there, RC only");
    *(uint32_t *)(q + 0x3C) = 0;
    CHECK(placecrit_hook(q, NULL, 1, 2) == 1, "untagged queries keep the game's answer");

    /* a unit put on player 1's RC 2 (Bomb): 478 to player 0 with the unit, and to the Bomb itself */
    CHECK(rcplaced_hook(1, t_mk_units[1][2], 0) == 3 && t_mk_fires == 1 && t_mk_fire_player == 0 &&
          t_mk_fire_ev == EV_BOMB_PUT && t_mk_dispatches == 1 && t_mk_disp_ev == EV_BOMB_PUT &&
          t_mk_disp_card == t_mk_bomb[1][2] && !g_mk_pending, "unit on a Bomb's circle: event 478 to its owner and the Bomb");
    t_mk_fires = t_mk_dispatches = 0;
    CHECK(rcplaced_hook(1, t_mk_units[1][3], 0) == 3 && t_mk_fires == 0, "no Bomb there: nothing fired");
    CHECK(rcplaced_hook(1, t_mk_units[1][1], 0) == 3 && t_mk_fires == 0, "VC placements ignored");
    {   /* v10.6.77: an RC placement from the Look zone runs the game's events as from the deck, then the record is put back */
        uint8_t *u = t_mk_units[1][3];
        uint16_t p0 = PREV_POS(u);
        PREV_POS(u) = LOOK_ZONE_POS;
        CHECK(rcplaced_hook(1, u, 0) == 3 && t_mk_placed_prev == DECK_POS && PREV_POS(u) == LOOK_ZONE_POS,
              "v10.6.77: called from the Look zone (20): the game sees the deck (event 210), the record keeps zone 20");
        PREV_POS(u) = 9;
        CHECK(rcplaced_hook(1, u, 0) == 3 && t_mk_placed_prev == 9, "v10.6.77: from the hand: unchanged");
        PREV_POS(u) = 21;
        CHECK(rcplaced_hook(1, u, 0) == 3 && t_mk_placed_prev == 21 && PREV_POS(u) == 21,
              "v10.6.122 review: a token from the token zone (21) is not 'placed from your deck'");
        PREV_POS(u) = 9;
        CHECK(rcplaced_hook(1, u, 0) == 3 && t_mk_placed_prev == 9, "v10.6.77: from the hand: unchanged");
        PREV_POS(u) = p0;
    }

    /* end of player 1's turn: units on 2 (Bomb) and 3 (no Bomb), Bomb on 4 without a unit */
    t_mk_has_unit[1][2] = t_mk_has_unit[1][3] = 1;
    t_mk_fires = t_mk_dispatches = 0;
    mk_turn_end(1);
    CHECK(t_mk_fires == 1 && t_mk_fire_player == 0 && t_mk_fire_ev == EV_BOMB_END && t_mk_dispatches == 1 &&
          t_mk_disp_card == t_mk_bomb[1][2], "end of turn: event 479 for the Bomb with a unit only");
    t_mk_fires = 0;
    mk_turn_end(0);
    CHECK(t_mk_fires == 0, "end of turn: the other side's Bombs are not checked");

    /* other events through the core are not passed to a marker */
    t_mk_dispatches = 0;
    firecore_hook(0, 3, t_mk_units[0][1], NULL);
    CHECK(t_mk_dispatches == 0, "event core: nothing extra without a pending Bomb");

    /* action 443: 3 Bombs on player 1's side, remove up to 2 (player 0 acting) through action 164 */
    t_mk_put(1, 6, t_mk_bomb[1][6]);
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = ACT_REMOVE_N;
    *(int32_t *)(eff + 0x6C) = 2;
    t_mk_fires = 0; t_mk_fire_ev = 0;
    CHECK(mk_remove(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)5 && t_mk_eff_action == 164 &&
          t_mk_eff_count == 2 && *(int16_t *)(eff + 0x68) == ACT_REMOVE_N, "action 443 removes up to N Bombs with action 164");
    CHECK(t_mk_fires == 1 && t_mk_fire_ev == EV_BOMB_GONE && t_mk_fire_player == 0,
          "...and fires event 471 once (two Bombs) to the player who put them");
    *(int32_t *)(eff + 0x6C) = 4;
    t_mk_eff_count = 0;
    mk_remove(NULL, 0, 0, NULL, NULL, eff, NULL, NULL);
    CHECK(t_mk_eff_count == 3, "...and all of them when there are fewer");
    {
        CardList game_list;
        memset(&game_list, 0, sizeof game_list);
        game_list.alloc = (void *)0x1234;
        game_list.count = 7;
        t_mk_eff_count = -2;
        CHECK(mk_remove(NULL, 1, 0, NULL, NULL, eff, (uint8_t *)&game_list, NULL) == (void *)5 &&
              t_mk_eff_count == 1 && game_list.count == 7, "...seen from the other player; the game's list is not changed");
    }

    /* action 444: the resolving ability's card (EFFECT_SRC record +0xD0) is the Bomb */
    {
        AbilityCardFn ac0 = ability_card;
        ability_card = NULL;
        memset(eff, 0, sizeof eff);
        *(int16_t *)(eff + 0x68) = ACT_REMOVE_SELF;
        LIVE(EFFECT_SRC(t_mk_game)) = t_mk_bomb[1][2];
        t_mk_eff_count = 0; t_mk_eff_action = 0;
        t_mk_fires = 0; t_mk_fire_ev = 0; t_mk_fire_player = 9;
        CHECK(mk_remove(NULL, 1, 0, NULL, NULL, eff, NULL, NULL) == (void *)5 && t_mk_eff_action == 164 &&
              t_mk_eff_count == 1 && *(int16_t *)(eff + 0x68) == ACT_REMOVE_SELF, "action 444 removes the resolving Bomb");
        CHECK(t_mk_fires == 1 && t_mk_fire_ev == EV_BOMB_GONE && t_mk_fire_player == 0,
              "...event 471 to the player who put it (the other side), whoever resolves the removal");
        LIVE(EFFECT_SRC(t_mk_game)) = t_mk_other;
        t_mk_eff_count = -3;
        t_mk_fires = 0;
        CHECK(mk_remove(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_mk_eff_count == -3 && t_mk_fires == 0,
              "action 444 does nothing (no event) when the resolving card is not a Bomb");
        LIVE(EFFECT_SRC(t_mk_game)) = NULL;
        ability_card = ac0;
    }
    /* circle badge: a Bomb circle without Dragontree reports 1 and asks for the Bomb badge */
    {
        DtCountFn dc0 = dtcount_orig;
        Regs r;
        CHECK(g_badge_hooked && RVA(0x140126d00)[0] == 0xFF && RVA(0x14034ef17)[0] == 0xFF && RVA(0x14034f0a1)[0] == 0xFF,
              "Bomb badge hooks installed (count, badge model, count text)");
        dtcount_orig = t_mk_dtcount;
        t_mk_dt = 0;
        CHECK(dtcount_hook(1, 2) == 1 && g_badge_bomb, "Bomb circle: count 1, Bomb badge wanted");
        memset(&r, 0, sizeof r);
        badge_model_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x14034ef2c), "...the Dragontree badge model is skipped");
        {
            SheetByIdFn s0 = bb_sheet; MatMulFn m0 = bb_mul; MatPushFn p0 = bb_push; SpriteDrawFn d0 = bb_draw;
            float frame[0x40];                       /* stands for the field view's frame: rsp+0x50 = text matrix */
            float model_pos[4] = {1.5f, 0.25f, -2.0f, 1.0f};
            int k;
            bb_sheet = t_bb_sheet; bb_mul = t_bb_mul; bb_push = t_bb_push; bb_draw = t_bb_draw;
            memset(frame, 0, sizeof frame);
            for (k = 0; k < 16; k++) frame[0x50 / 4 + k] = (float)(k + 1);
            memset(t_bb_ctx, 0, sizeof t_bb_ctx);
            *(int32_t *)(t_bb_ctx + 0x3808) = 7;
            *(int32_t *)(t_bb_ctx + 0x1804) = 2;
            t_bb_sprites = 247; t_bb_pushes = t_bb_draws = 0;
            memset(&r, 0, sizeof r);
            r.rdi = (uint64_t)t_bb_ctx; r.rsp = (uint64_t)frame; r.rbp = (uint64_t)model_pos;
            badge_text_cb(&r);
            CHECK(!g_badge_bomb && r.resume == (uint64_t)RVA(0x14034f100), "...the count text is skipped");
            CHECK(t_bb_draws == 1 && t_bb_pushes == 1 && t_bb_args[1] == BADGE_BOMB_SPRITE && t_bb_args[2] == -18 &&
                  t_bb_args[3] == -16 && t_bb_scale == BADGE_BOMB_SCALE && t_bb_mode_at_draw == 1 &&
                  t_bb_depth_at_draw == 3, "...the Bomb icon (sprite 245) is drawn centred, in 3D, on a pushed matrix");
            CHECK(*(int32_t *)(t_bb_ctx + 0x3808) == 7 && *(int32_t *)(t_bb_ctx + 0x1804) == 2,
                  "...3D mode and the matrix stack are restored");
            CHECK(t_bb_pushed[0] == 0.01f && t_bb_pushed[5] > 0.0599f && t_bb_pushed[5] < 0.0601f && t_bb_pushed[12] == 1.5f &&
                  t_bb_pushed[13] == 0.25f && t_bb_pushed[14] == -2.0f && t_bb_pushed[15] == 1.0f,
                  "...at the badge model's point with the text matrix's rows, scaled 0.01");
            t_bb_sprites = 243; t_bb_draws = 0;
            g_badge_bomb = 1;
            memset(&r, 0, sizeof r);
            r.rdi = (uint64_t)t_bb_ctx; r.rsp = (uint64_t)frame; r.rbp = (uint64_t)model_pos;
            badge_text_cb(&r);
            CHECK(t_bb_draws == 0 && r.resume == (uint64_t)RVA(0x14034f100) && *(int32_t *)(t_bb_ctx + 0x1804) == 2,
                  "...no icon sprite in the sheet: nothing drawn, still no count");
            bb_sheet = s0; bb_mul = m0; bb_push = p0; bb_draw = d0;
        }
        CHECK(dtcount_hook(1, 3) == 0 && !g_badge_bomb, "no Bomb: count 0, nothing changed");
        t_mk_dt = 2;
        CHECK(dtcount_hook(1, 2) == 2 && !g_badge_bomb, "Dragontree markers there: the game's badge");
        memset(&r, 0, sizeof r);
        badge_model_cb(&r);
        r.rax = 77;
        badge_text_cb(&r);
        CHECK(r.resume == 0 && r.rax == 77, "...model and count text left alone");
        dtcount_orig = dc0;
    }
    marker_list = ml0; field_count = fc0; field_rec = fr0; fighter_of = fo0; fire_event = f0;
    firecore_orig = core0; card_dispatch = cd0; rec_init = ri0; place_orig = pl0; placecrit_orig = pc0;
    rcplaced_orig = rp0; eff_orig = e0;
    g_test_game = NULL;
}
