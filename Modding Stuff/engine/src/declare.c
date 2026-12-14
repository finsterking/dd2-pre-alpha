/* ---- v10.6.43: "declare a card name, and reveal the top card of your deck" (EB07/004 Stellar Magus, EB07/014 Crescent
 * Magus) --------------------------------------------------------------------------------------------------------------
 * From the BT12/TD12/EB07/EB08 fan contribution (Finster, 2026-11-01; their engine numbering kept so their later sets
 * merge): conditions 1050-1053, action 520 (taken from DZ-BT11 E5's unused reserve 520-529), plus a note on action 8.
 * The game has no declaring. A step picks one card of the deck instead: a name that is not in the deck can never be right,
 * so the choice is the same as declaring. Rows (EB07/004, EB07/014):
 *   condition 1050  starts a declaration: forgets the last one, sorts the deck list by card id (the picking screen must not
 *                   show the deck order, the top card would be known). Always true.
 *   action 520      the chosen card is the declared one; the deck goes back in its real order
 *   condition 1051  the deck is back in its real order (also when nothing could be chosen). Always true. Then action 8.
 *   condition 1052  the revealed card has the declared name; 1053 it does not
 * eff_hook notes the card that action 8 reveals. None of these reads the subject block. Names are compared as the table has
 * them: a mod reprint (English) and a retail printing (Japanese) of a card do not count as the same name.
 * If the deck list is not found the deck stays as it is: only the hiding is lost.
 * Ours (v10.6.43): decl_fight_reset (engine_fight_reset) drops a pending sort without writing into the old fight.
 * Ours 2026-11-27 (testers: the pick still showed the deck in order and every copy): 1050 now also leaves ONE card per name
 * in the list (fixed order by id), so neither the top card nor the copy counts show. The restore puts every card back with
 * its count; if the game changed the short list meanwhile, the real order is rebuilt from the cards still in the deck.
 * Hide / restore each write one elog line (offset, counts, why). */
#define DECLARE_ACTION  520
#define DECK_POSITION   8
#define DECLARE_MAX     128

static uint32_t g_decl_id[2];
static void *g_decl_shown[2];
static void *g_decl_saved[2][DECLARE_MAX];
static int g_decl_count[2];
static uint8_t *g_decl_list[2];
static int g_decl_short[2];          /* cards left in the list while it is hidden */
static void **g_decl_data[2];        /* the list's data while it is hidden */

static int decl_same_name(uint32_t a, uint32_t b);

/* The fighter's deck list {+0xC count, +0x18 data}. Zone lists sit at fighter + 0x470 + position * 0x28 (0x140133b60,
   collab_qq.c checks its bytes); the deck is position 8 = +0x5B0. Fix 2026-11-29: the old scan stepped 0x20 from +0x400
   and only ever landed on positions 2, 6, 10 ... so the deck was never found and nothing was hidden ("always the top
   card"). The content check stays: every card in the deck of this player, else the deck is left as it is. */
#define DECL_ZONE_LISTS 0x470
#define DECL_ZONE_STEP  0x28
static uint8_t *decl_deck_list_of(uint8_t *f, uint16_t player)
{
    uint8_t *l;
    int i, n;
    void **d;
    if (!f) return NULL;
    l = f + DECL_ZONE_LISTS + DECK_POSITION * DECL_ZONE_STEP;
    n = *(int32_t *)(l + 0xC);
    d = *(void ***)(l + 0x18);
    if (n <= 0 || n > DECLARE_MAX || !d) return NULL;
    for (i = 0; i < n; i++)
        if (!d[i] || CARD_ZONE(d[i]) != DECK_POSITION || FC_PLAYER(d[i]) != player) return NULL;
    return l;
}

static uint8_t *decl_deck_list(uint16_t player)
{
    return decl_deck_list_of((uint8_t *)mk_fighter(player), player);
}

static void decl_restore(uint16_t player, const char *why)
{
    uint8_t *l = g_decl_list[player];
    void **d, *tmp[DECLARE_MAX];
    int i, k, m = 0, n = g_decl_count[player], cur;
    if (!l) return;
    g_decl_list[player] = NULL;
    d = *(void ***)(l + 0x18);
    cur = *(int32_t *)(l + 0xC);
    /* always rebuilt, never copied back blind (a draw + an insert would keep the count but bring the drawn card back):
       the saved order of the cards still in this deck, then any the game added to the short list (at the bottom).
       Fits: zone lists hold 184 (sealed.c), and the result is at most the saved deck plus the short list. */
    for (i = 0; i < n; i++)
        if (CARD_ZONE(g_decl_saved[player][i]) == DECK_POSITION && FC_PLAYER(g_decl_saved[player][i]) == player)
            tmp[m++] = g_decl_saved[player][i];
    for (i = 0; d && i < cur && m < DECLARE_MAX; i++) {
        for (k = 0; k < m && tmp[k] != d[i]; k++) {}
        if (k == m) tmp[m++] = d[i];
    }
    if (d) memcpy(d, tmp, m * sizeof(void *));
    *(int32_t *)(l + 0xC) = d ? m : cur;
    elog("declare: player %u deck restored (%s): %d cards -> %d shown -> %d back%s", player, why, n,
         g_decl_short[player], m, m == n && cur == g_decl_short[player] ? "" : " (the game changed it while hidden)");
}

/* Sort by id, keep one card per name: the pick shows neither the top card nor how many copies are left. */
static void decl_hide_list(uint16_t player, uint8_t *l)
{
    void **d = *(void ***)(l + 0x18);
    int i, k, m = 0, n = *(int32_t *)(l + 0xC);
    memcpy(g_decl_saved[player], d, n * sizeof(void *));
    g_decl_count[player] = n;
    g_decl_list[player] = l;
    for (i = 1; i < n; i++) {
        void *c = d[i];
        for (k = i; k > 0 && FC_ID(d[k - 1]) > FC_ID(c); k--) d[k] = d[k - 1];
        d[k] = c;
    }
    for (i = 0; i < n; i++) {
        for (k = 0; k < m && !decl_same_name(FC_ID(d[k]), FC_ID(d[i])); k++) {}
        if (k == m) d[m++] = d[i];
    }
    *(int32_t *)(l + 0xC) = m;
    g_decl_short[player] = m;
    g_decl_data[player] = d;
}

static void decl_hide_order(uint16_t player)
{
    uint8_t *l = decl_deck_list(player), *f = (uint8_t *)mk_fighter(player);
    if (!l) {
        elog("declare: deck list of player %u not found, the order is not hidden", player);
        return;
    }
    decl_hide_list(player, l);
    elog("declare: player %u deck hidden (list +0x%X): %d cards -> %d names, first ids %u %u", player,
         (unsigned)(l - f), g_decl_count[player], g_decl_short[player],
         g_decl_short[player] > 0 ? FC_ID(g_decl_data[player][0]) : 0,
         g_decl_short[player] > 1 ? FC_ID(g_decl_data[player][1]) : 0);
}

/* v10.6.43: a new fight starts: a sort still pending (an ability that never reached 520 / 1051) belongs to the old fight's
   objects, so it is dropped, never restored into them. */
static void decl_fight_reset(void)
{
    int p;
    for (p = 0; p < 2; p++) {
        g_decl_list[p] = NULL;
        g_decl_count[p] = 0;
        g_decl_id[p] = 0;
        g_decl_shown[p] = NULL;
        g_decl_short[p] = 0;
        g_decl_data[p] = NULL;
    }
}

static int decl_same_name(uint32_t a, uint32_t b)
{
    const wchar_t *x, *y;
    if (a == b) return 1;
    x = card_name_of(&a);
    y = card_name_of(&b);
    return x && y && wcscmp(x, y) == 0;
}

static uint8_t declare_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 1;
    GUARDED("condition 1050-1053", {
        uint16_t me = OWNER((uint8_t *)ctx);
        if (me > 1) me = 0;
        if (kind == 1050) {
            decl_restore(me, "new declare");
            g_decl_id[me] = 0;
            g_decl_shown[me] = NULL;
            decl_hide_order(me);
        } else if (kind == 1051) {
            decl_restore(me, "condition 1051");
        } else {
            int same = g_decl_id[me] && g_decl_shown[me] && decl_same_name(g_decl_id[me], FC_ID(g_decl_shown[me]));
            r = (uint8_t)(same == (kind == 1052));
            elog("declare: player %u declared %u, revealed %u: %s", me, g_decl_id[me],
                 g_decl_shown[me] ? FC_ID(g_decl_shown[me]) : 0, same ? "right" : "wrong");
        }
    })
    return r;
}

static void declare_effect(uint8_t *targets)
{
    int n = targets ? *(int32_t *)(targets + 0xC) : 0;
    void **d = targets ? *(void ***)(targets + 0x18) : NULL;
    if (n > 0 && d && d[0]) {
        uint16_t p = FC_PLAYER(d[0]);
        if (p > 1) p = 0;
        g_decl_id[p] = FC_ID(d[0]);
        decl_restore(p, "action 520");
    }
}

/* From eff_hook on action 8 (reveal the top card): remember it for 1052/1053. */
static void declare_note_reveal(uint8_t *targets)
{
    int n = targets ? *(int32_t *)(targets + 0xC) : 0;
    void **d = targets ? *(void ***)(targets + 0x18) : NULL;
    if (n > 0 && d && d[0]) {
        uint16_t p = FC_PLAYER(d[0]);
        if (p <= 1) g_decl_shown[p] = d[0];
    }
}

static const wchar_t *t_decl_name(uint32_t *id)
{
    return *id == 1 || *id == 9 ? L"Same" : *id == 3 ? L"Three" : L"Seven";
}

static int t_decl_ids(void **d, int n, const uint32_t *want)
{
    int i;
    for (i = 0; i < n; i++)
        if (FC_ID(d[i]) != want[i]) return 0;
    return 1;
}

static void self_test_declare(void)
{
    static uint8_t cards[7][0x100], rec[0x100], lst[0x20], dl[0x20];
    static void *deck[8], *one[1];
    static const uint32_t ids[6] = {9, 3, 7, 1, 3, 9};
    static const uint32_t names[3] = {1, 3, 7}, real[6] = {9, 3, 7, 1, 3, 9}, drawn[5] = {3, 7, 1, 3, 9},
                          swapped[5] = {3, 7, 3, 9, 5};
    CardNameFn cn0 = card_name_of;
    int i;
    for (i = 0; i < 6; i++) {
        memset(cards[i], 0, sizeof cards[i]);
        *(uint32_t *)(cards[i] + 0x18) = ids[i];
        *(uint16_t *)(cards[i] + 0x20) = DECK_POSITION;
        deck[i] = cards[i];
    }
    memset(dl, 0, sizeof dl);
    *(int32_t *)(dl + 0xC) = 6;
    *(void ***)(dl + 0x18) = deck;
    card_name_of = t_decl_name;
    {
        static uint8_t fighter[0xA00];
        static void *decoy[1];
        memset(fighter, 0, sizeof fighter);
        decoy[0] = cards[0];
        *(int32_t *)(fighter + 0x5A0 + 0xC) = 1;                      /* old grid: a list of deck cards at +0x5A0 */
        *(void ***)(fighter + 0x5A0 + 0x18) = decoy;
        CHECK(decl_deck_list_of(fighter, 0) == NULL, "declare: no deck list at +0x5B0 -> not found (no decoy on the old grid)");
        *(int32_t *)(fighter + 0x5A0 + 0xC) = 0;
        *(int32_t *)(fighter + 0x5B0 + 0xC) = 6;
        *(void ***)(fighter + 0x5B0 + 0x18) = deck;
        CHECK(decl_deck_list_of(fighter, 0) == fighter + 0x5B0, "declare: the deck list is found at fighter + 0x470 + 8 * 0x28");
        *(uint16_t *)(cards[2] + 0x20) = 0;
        CHECK(decl_deck_list_of(fighter, 0) == NULL, "declare: a list holding a card out of the deck is not taken");
        *(uint16_t *)(cards[2] + 0x20) = DECK_POSITION;
        CHECK(decl_deck_list_of(fighter, 1) == NULL, "declare: the other player's deck list is not taken");
    }
    memset(rec, 0, sizeof rec);
    /* the hide itself (decl_hide_order's fighter scan needs a game object, so the list is handed over directly) */
    decl_hide_list(0, dl);
    CHECK(*(int32_t *)(dl + 0xC) == 3 && t_decl_ids(deck, 3, names),
          "declare: the pick shows one card per name in id order (no deck order, no copy count)");
    *(int32_t *)(lst + 0xC) = 1;
    one[0] = deck[2];
    *(void ***)(lst + 0x18) = one;
    declare_effect(lst);
    CHECK(g_decl_id[0] == 7 && *(int32_t *)(dl + 0xC) == 6 && t_decl_ids(deck, 6, real) && !g_decl_list[0],
          "declare: action 520 keeps the card and puts the whole deck back, counts included");
    one[0] = cards[3];
    g_decl_id[0] = 9;
    declare_note_reveal(lst);
    CHECK(declare_condition(rec, 1052) == 1 && declare_condition(rec, 1053) == 0, "declare: same name in another printing is right");
    one[0] = cards[1];
    declare_note_reveal(lst);
    CHECK(declare_condition(rec, 1052) == 0 && declare_condition(rec, 1053) == 1, "declare: another name is wrong");
    /* the game takes a card off the short list while it is hidden (top card drawn): rebuilt from the cards still in the deck */
    decl_hide_list(0, dl);
    *(uint16_t *)(cards[0] + 0x20) = 0;
    deck[0] = deck[1];
    deck[1] = deck[2];
    *(int32_t *)(dl + 0xC) = 2;
    declare_condition(rec, 1051);
    CHECK(*(int32_t *)(dl + 0xC) == 5 && t_decl_ids(deck, 5, drawn) && !g_decl_list[0],
          "declare: a deck changed while hidden is rebuilt in its real order, no card lost");
    /* same count, other cards: the drawn id 1 must not come back, the inserted id 5 must stay */
    memset(cards[6], 0, sizeof cards[6]);
    *(uint32_t *)(cards[6] + 0x18) = 5;
    *(uint16_t *)(cards[6] + 0x20) = DECK_POSITION;
    decl_hide_list(0, dl);
    *(uint16_t *)(cards[3] + 0x20) = 0;
    deck[0] = cards[6];
    declare_condition(rec, 1051);
    CHECK(*(int32_t *)(dl + 0xC) == 5 && t_decl_ids(deck, 5, swapped),
          "declare: a draw + an insert at the same count does not bring the drawn card back");
    declare_condition(rec, 1051);
    CHECK(*(int32_t *)(dl + 0xC) == 5, "declare: a second restore does nothing");
    g_decl_id[0] = 0;
    g_decl_shown[0] = NULL;
    card_name_of = cn0;
}
