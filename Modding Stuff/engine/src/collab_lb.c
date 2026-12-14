/* ---- Collab LB (for v10.6.96): Love and Berry: Fashionable Witches, DZ-BT05/EX01-EX36 ----------------------------
 * #included by vgdd2_engine.c after lbt02_e5.c. Numbers of LB: events 680-694, conditions 1240-1254, actions 620-634,
 * statuses 560-564, dynamic 199, history 305-309, filters 185-189, select places 62-63, cost places 86-88, event high
 * half 0x110. USED: event 680, condition 1240, action 620, filters 185 / 186 / 187. Everything else is reserved and
 * keeps the game's default: events 681-694 never match, conditions 1241-1254 are false, actions 621-634 and filters
 * 188-189 go to the game's own code (unknown action = nothing, unknown pair = no criterion), and no status / number /
 * history / place code exists here.
 *
 * The cards. Each <Fashionable Witch> unit EX01-EX08 has three Fashion Magic Cards "written on" it (pictures on the
 * card, no ability text): g_lb_written = registry.json "fashion_magic_written.by_unit". Most of the set is plain game
 * data (the tiers "one / two / three or more different Fashion Magic Cards in your order zone match this card" are the
 * game's own "N or more cards with different card names" count, condition kind 72, on your order zone with the three
 * names OR-ed). The engine only adds what the tables cannot say:
 *
 *   filter 185  value 1: the card has the same card name as a Fashion Magic Card written on a card THIS resolution
 *               revealed (Magical Time Plus EX35: "search ... for up to one <Fashionable Witch>, reveal it and put it
 *               into hand. Then, search your deck or drop for up to one Fashion Magic Card written on the revealed
 *               card"). The revealed cards are the card records of the resolution store's kind-28 records (hist+0x2540,
 *               written by FightActReveal 0x14033a5dd, emptied when an ability starts resolving; action 11 "reveal and
 *               put into hand" reveals through that act, dzbt10_e1.c) of the candidate's player; they are read by card
 *               id, so the card having moved to the hand does not matter. Nothing revealed -> matches nothing.
 *               Value 0: not such a card.
 *   filter 186  value N: the order zone of the card's player has N or more different Fashion Magic Cards written on
 *               THIS (candidate) card: for each of its three written cards, "a card with that card name is at
 *               ePosition 17 of the fighter's zone lists" (the crest EX36: "choose up to two <Fashionable Witch> ...
 *               from your drop, and perform 'If your order zone has two or more different Fashion Magic Cards written
 *               on that card, call that card to (RC)' for each of them": each candidate is judged by itself). A card
 *               with nothing written on it (EX09 / EX10, any other card) never matches N >= 1.
 *   action 620  amount 1: note the targets (live cards) as "the card put into drop by this effect" for the effect's
 *               player and turn (the crest's ACT, second option: "Choose a card from your damage zone, put it into
 *               drop ... If the card put into drop by this effect is a Fashion Magic Card, you may put that card into
 *               the order zone"); amount 0: forget the note (the ACT's cost step, so a note never outlives its
 *               activation). Queues nothing.
 *   filter 187  value 1: the card is the one action 620 noted for its player this turn (the same live card, wherever
 *               it is now: the select's zone says "in your drop"); value 0: it is not.
 *   event 680   "this crest is put (into your crest zone) during your ride phase": FightActGetCrest (action 200,
 *               update 0x1400e9ad0: state 2 moves the card to ePosition 19 with FightActAppendCard, state 3 updates
 *               the CONT abilities, state 4 writes resolution-store kind 0x35 for its cards through 0x1400c7810) is
 *               followed in the history append hook: for each card of a kind-0x35 store record whose live card is now
 *               in zone 19, the event is fired to its player with a fresh record of the card. Dispatcher: it is that
 *               player's ride phase (phase 3, turn player = owner) AND "this card" (subject_this_card). The game has no
 *               event for a crest being got (no real crest needs one). FightActSoulCharge also writes store kind 0x35
 *               (0x14033da5c, for its soul cards): those are in zone 10 and are skipped.
 *   cond 1240   "that unit was placed from the ride deck" for the unit that just rode (EX09 / EX10: "When this unit
 *               is rode upon by a grade 1 ..., if that unit was placed from the ride deck"): your vanguard's live card
 *               came from ePosition `count` (0 = 16, the ride deck): its previous zone (live +0x22, written by
 *               card_set_zone 0x140119760) is that position, OR (count 16 only) a RideFromRideDeck record (turn
 *               history type 96, the one the game's kind 356 "you did not ride from the ride deck this turn" reads) of
 *               this turn holds that very card. Both tests name the unit itself, so a later ride from hand in the
 *               same turn is not mistaken for it. No subject block: usable as `cond_kind` too.
 *
 * No hook of its own: filters run from pairbuild_hook / criteval_hook / recpair_hook, the condition from cond_hook,
 * the action from eff_hook, the event from hist_append_hook + disp_hook. The game code the values rely on is
 * memcmp-checked at install (g_lb_store_ok, g_lb_crest_ok, g_lb_zone_ok, g_lb_prev_ok; a value whose check failed is
 * off: filters match nothing, the event is never fired, the condition is false) and everything runs under GUARDED. */

#define LB_EV_CREST_PUT          680
#define LB_EV_LAST               694
#define LB_COND_VG_FROM          1240
#define LB_COND_LAST             1254
#define LB_ACT_NOTE              620
#define LB_ACT_LAST              634
#define LB_FILTER_WRITTEN_REVEAL 185
#define LB_FILTER_WRITTEN_COUNT  186
#define LB_FILTER_NOTED          187
#define LB_FILTER_LAST           189
#define LB_STORE                 0x2540   /* resolution store list, relative to hist (game + 0x6B0) */
#define LB_KIND_REVEAL           28       /* FightActReveal's store kind */
#define LB_KIND_CREST            0x35     /* FightActGetCrest's store kind (FightActSoulCharge uses it too) */
#define LB_HIST_RIDE_DECK        96       /* eFightTurnDataKind_RideFromRideDeck */
#define LB_POS_RIDE_DECK         16
#define LB_POS_ORDER_ZONE        17
#define LB_POS_CREST             19
#define LB_POS_SOUL              10
#define LB_LIVE_PREV(c)          (*(uint16_t *)((uint8_t *)(c) + 0x22))
#define LB_ZONE_LIST(f, pos)     ((uint8_t *)(f) + 0x470 + (size_t)(pos) * 0x28)   /* +0xC count, +0x18 FightCard ** */
#define LB_UNITS                 8

/* the three Fashion Magic Cards written on each <Fashionable Witch> (registry.json fashion_magic_written.by_unit):
   Hair & Makeup, Dress Up, Footwear */
static const struct { uint32_t unit; uint32_t card[3]; } g_lb_written[LB_UNITS] = {
    {18101, {18111, 18121, 18130}},   /* EX01 Sparkling Ball, Berry: Princess Hair, Sparkly Pearl Dress, Jewelry Heels */
    {18102, {18116, 18120, 18132}},   /* EX02 Sparkling Ball, Love: Pretty Long Rolls, Cutie Pink Dress, Pink Ribbon Heels */
    {18103, {18118, 18122, 18127}},   /* EX03 Seaside Summer, Berry: Marine Hair, Dolphin Queen, Lace-Up Boots */
    {18104, {18115, 18125, 18133}},   /* EX04 Lovely Idol, Love: Petite Buns, Lovely Strawberry, Frilled Socks Low Heels */
    {18105, {18114, 18126, 18129}},   /* EX05 Disco, Love: Funky Afro, Retro Pleats, Shiny Planet */
    {18106, {18113, 18119, 18128}},   /* EX06 Fashion Street, Berry: Japanese Style Bangs, Lady Argyle, Olive Loafers */
    {18107, {18112, 18123, 18131}},   /* EX07 Cute Change, Love: Silky Long, Fitted Tee Girl, Pastel Love Sneakers */
    {18108, {18117, 18124, 18134}},   /* EX08 Cool Change, Berry: Pompadour Short, Baby Black Tee, Starry Diva Boots */
};

static struct { void *card; int32_t turn; } g_lb_note[2];      /* action 620 / filter 187, per player */
static int g_lb_store_ok, g_lb_crest_ok, g_lb_zone_ok, g_lb_prev_ok, g_lb_logs;

static void lb_log(const char *fmt, uint32_t a, uint32_t b, uint32_t c)
{
    if (g_lb_logs < 80) { g_lb_logs++; elog(fmt, a, b, c); }
}

/* Same card name: the same card id, or (reprints with another id) the same name string in the game's card data. */
static int lb_same_name(uint32_t a, uint32_t b)
{
    const wchar_t *na, *nb;
    uint32_t ia = a, ib = b;
    if (a == b) return 1;
    if (!a || !b || !card_name_of) return 0;
    na = card_name_of(&ia);
    nb = card_name_of(&ib);
    return na && nb && na != nb && na[0] && wcscmp(na, nb) == 0;
}

/* The g_lb_written row of a card (by name), -1 = nothing is written on it. */
static int lb_unit_row(uint32_t id)
{
    int i;
    if (!id) return -1;
    for (i = 0; i < LB_UNITS; i++)
        if (g_lb_written[i].unit == id) return i;
    for (i = 0; i < LB_UNITS; i++)
        if (lb_same_name(g_lb_written[i].unit, id)) return i;
    return -1;
}

static int lb_written_on(int row, uint32_t card_id)
{
    int k;
    if (row < 0 || row >= LB_UNITS || !card_id) return 0;
    for (k = 0; k < 3; k++)
        if (lb_same_name(g_lb_written[row].card[k], card_id)) return 1;
    return 0;
}

/* Which of the row's three written cards have a same-named card in `player`'s order zone: bit k = card[k]
   (bit 0 Hair & Makeup, bit 1 Dress Up, bit 2 Footwear). */
static int lb_order_zone_mask(uint16_t player, int row)
{
    uint8_t *g = game(), *f, *list, **data;
    int k, i, n, mask = 0;
    if (!g || player > 1 || row < 0 || row >= LB_UNITS || !g_lb_zone_ok || !fighter_of) return 0;
    f = (uint8_t *)fighter_of(g + (player + 0x1C) * 0x38);
    if (!f) return 0;
    list = LB_ZONE_LIST(f, LB_POS_ORDER_ZONE);
    n = *(int32_t *)(list + 0xC);
    data = *(uint8_t ***)(list + 0x18);
    if (!data || n <= 0) return 0;
    if (n > 256) n = 256;
    for (k = 0; k < 3; k++)
        for (i = 0; i < n; i++)
            if (data[i] && lb_same_name(g_lb_written[row].card[k], FC_ID(data[i]))) { mask |= 1 << k; break; }
    return mask;
}

/* How many of the row's three written cards have a same-named card in `player`'s order zone. */
static int lb_order_zone_count(uint16_t player, int row)
{
    int m = lb_order_zone_mask(player, row);
    return (m & 1) + (m >> 1 & 1) + (m >> 2 & 1);
}

/* v10.6.137 unit badge (mpbadge.c, user 2026-11-16: "The Love, Berry Units will show these icons when the correct
   order is in the order zone"): for a unit (FightCard) with Fashion Magic Cards written on it (EX01-EX08, or a
   same-named printing), the mask of its written cards that have a same-named card in its OWNER's order zone;
   0 = nothing to show (no written cards, none in the order zone, or the zone list check failed). The badge pass
   draws fight sheet sprite 668 + mask - 1 (icons.json "stack_badges": H / D / F stacked like the printed card). */
static int lbb_mask(uint8_t *card)
{
    int row;
    if (!card || !g_lb_zone_ok) return 0;
    row = lb_unit_row(FC_ID(card));
    return row < 0 ? 0 : lb_order_zone_mask(FC_PLAYER(card), row);
}

/* ---- filter 185: written on a card this resolution revealed --------------------------------------------------- */
static int lb_written_on_revealed(uint16_t player, uint32_t card_id)
{
    uint8_t *g = game(), *store, **recs;
    int i, j, n;
    if (!g || !g_lb_store_ok || !card_id) return 0;
    store = g + 0x6B0 + LB_STORE;
    n = *(int32_t *)(store + 0xC);
    recs = *(uint8_t ***)(store + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > 1024) n = 1024;
    for (i = 0; i < n; i++) {
        uint8_t *r = recs[i], *c;
        int k;
        if (!r || HREC_TYPE(r) != LB_KIND_REVEAL) continue;
        k = HREC_COUNT(r);
        c = HREC_CARDS(r);
        for (j = 0; c && j < k && j < 64; j++, c += REC_SIZE)
            if (OWNER(c) == player && lb_written_on(lb_unit_row(*(uint32_t *)c & 0x7FFFFFFFu), card_id)) return 1;
    }
    return 0;
}

static uint8_t lb_filter(int32_t type, uint16_t player, uint32_t id, void *live, int32_t value)
{
    if (type == LB_FILTER_WRITTEN_REVEAL)
        return (uint8_t)(g_lb_store_ok && (lb_written_on_revealed(player, id) != 0) == (value != 0));
    if (type == LB_FILTER_WRITTEN_COUNT) {
        int row = lb_unit_row(id);
        if (!g_lb_zone_ok) return 0;
        if (value <= 0) return 1;
        return (uint8_t)(row >= 0 && lb_order_zone_count(player, row) >= value);
    }
    if (type == LB_FILTER_NOTED) {
        uint8_t *g = game();
        int noted = g && live && player <= 1 && g_lb_note[player].card == live && g_lb_note[player].turn == TURN_NO(g);
        return (uint8_t)(noted == (value != 0));
    }
    return 0;
}

/* From pairbuild_hook: 1 = handled (the pair is filter 185 / 186 / 187). */
static int collab_lb_pair(uint8_t *pair, void *query)
{
    int16_t t = pair ? *(int16_t *)pair : 0;
    if (t < LB_FILTER_WRITTEN_REVEAL || t > LB_FILTER_NOTED) return 0;
    add_criterion(query, t, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0);
    return 1;
}

/* From criteval_hook for criteria 185-187 (card = the live card: +0xC player, +0x18 id). */
static uint8_t collab_lb_crit(uint8_t *card, int32_t *crit)
{
    uint8_t r = 0;
    if (!card || !crit) return 0;
    GUARDED("collab LB filter (query)", r = lb_filter(crit[0], FC_PLAYER(card), FC_ID(card), card, crit[2]));
    return r;
}

/* From recpair_hook for filters 185-187 (rec = a card record: +0 id, +4 owner, +0xD0 live card). */
static uint8_t collab_lb_rec_filter(uint8_t *rec, int16_t type, int32_t value)
{
    uint8_t r = 0;
    if (!rec) return 0;
    GUARDED("collab LB filter (record)", r = lb_filter(type, OWNER(rec), *(uint32_t *)rec & 0x7FFFFFFFu, LIVE(rec), value));
    return r;
}

/* ---- action 620: note / forget "the card put into drop by this effect" ---------------------------------------- */
/* From eff_hook for actions 620-634: 1 = handled (nothing is queued). */
static int collab_lb_effect(int16_t action, uint16_t player, const uint8_t *eff, uint8_t *targets)
{
    uint8_t *g = game();
    int32_t amount = eff ? *(const int32_t *)(eff + 0x6C) : 0;
    int n = targets ? *(int32_t *)(targets + 0xC) : 0;
    void **d = targets ? *(void ***)(targets + 0x18) : NULL;
    if (action != LB_ACT_NOTE) return 0;
    if (!g) return 1;
    if (amount == 0) {
        if (player <= 1) { g_lb_note[player].card = NULL; g_lb_note[player].turn = -1; }
        return 1;
    }
    if (n > 0 && d && d[0]) {
        uint16_t p = FC_PLAYER(d[0]);
        if (p <= 1) {
            g_lb_note[p].card = d[0];
            g_lb_note[p].turn = TURN_NO(g);
            lb_log("collab LB: action 620: card %u of player %u noted (turn %u)", FC_ID(d[0]), p, (uint32_t)TURN_NO(g));
        }
    }
    return 1;
}

/* ---- event 680: this crest is put during your ride phase ------------------------------------------------------ */
/* From hist_append_hook (after the game appended `rec` to `list`). */
static void collab_lb_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *c;
    int i, n;
    if (!g_lb_crest_ok || !g || !list || !rec || list != g + 0x6B0 + LB_STORE || HREC_TYPE(rec) != LB_KIND_CREST) return;
    n = HREC_COUNT(rec);
    c = HREC_CARDS(rec);
    for (i = 0; c && i < n && i < 16; i++, c += REC_SIZE) {
        uint8_t fresh[0xBA0];
        void *live = LIVE(c);
        if (!live || CARD_ZONE(live) != LB_POS_CREST) continue;       /* a soul charge's record: not a crest */
        rec_init(fresh, live);
        lb_log("collab LB: event 680 for crest %u (player %u, phase %u)", FC_ID(live), OWNER(fresh), (uint32_t)PHASE(g));
        fire_event(OWNER(fresh), LB_EV_CREST_PUT, fresh);
    }
}

/* From disp_hook for events 680-694. */
static uint8_t collab_lb_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (ev != LB_EV_CREST_PUT || !g_lb_crest_ok || !self || !trig) return 0;
    GUARDED("collab LB trigger 680", {
        uint8_t *g = game();
        r = (uint8_t)(g && PHASE(g) == 3 && TURN_PLAYER(g) == OWNER(self) && extra && subj_this_card(self, trig, extra, list));
    })
    return r;
}

/* ---- condition 1240: your vanguard was placed from the ride deck ---------------------------------------------- */
static int lb_ride_deck_record(uint16_t player, void *vg)
{
    uint8_t *g = game(), *list, **recs;
    int i, j, n;
    if (!g || player > 1 || !vg) return 0;
    list = g + 0x6B0 + 0x10 + 0x28 * player;                    /* this player's turn history */
    n = *(int32_t *)(list + 0xC);
    recs = *(uint8_t ***)(list + 0x18);
    if (!recs || n <= 0) return 0;
    if (n > 1024) n = 1024;
    for (i = 0; i < n; i++) {
        uint8_t *r = recs[i], *c;
        int k;
        if (!r || HREC_TYPE(r) != LB_HIST_RIDE_DECK) continue;
        k = HREC_COUNT(r);
        c = HREC_CARDS(r);
        for (j = 0; c && j < k && j < 16; j++, c += REC_SIZE)
            if (LIVE(c) == vg) return 1;
    }
    return 0;
}

/* From cond_hook for kinds 1240-1254 (ctx = record of the ability's card). */
static uint8_t collab_lb_condition(void *ctx, uint16_t kind, int count)
{
    uint8_t r = 0;
    if (!ctx || kind != LB_COND_VG_FROM) return 0;
    GUARDED("collab LB condition 1240", {
        uint16_t me = OWNER((uint8_t *)ctx);
        uint8_t *vc = vanguard_record(me);
        void *vg = vc ? LIVE(vc) : NULL;
        int pos = count > 0 ? count : LB_POS_RIDE_DECK;
        if (vg && g_lb_prev_ok) {
            r = (uint8_t)(CARD_ZONE(vg) == 1 && LB_LIVE_PREV(vg) == pos);
            if (!r && pos == LB_POS_RIDE_DECK) r = (uint8_t)(lb_ride_deck_record(me, vg) != 0);
            lb_log("collab LB: condition 1240: vanguard %u came from position %u -> %u", FC_ID(vg), LB_LIVE_PREV(vg), r);
        }
    })
    return r;
}

static void collab_lb_fight_reset(void)
{
    memset(g_lb_note, 0, sizeof g_lb_note);
    g_lb_note[0].turn = g_lb_note[1].turn = -1;
    g_lb_logs = 0;
}

/* ---- install (layout checks only) ------------------------------------------------------------------------------ */
static void install_collab_lb(void)
{
    /* FightActReveal: mov edx,0x1c; mov r8d,r15d; mov rcx,rdi; call 0x1400c7810 (store kind 28) */
    static const uint8_t reveal_bytes[] = {0xba, 0x1c, 0x00, 0x00, 0x00, 0x45, 0x8b, 0xc7, 0x48, 0x8b, 0xcf, 0xe8};   /* 0x14033a5dd */
    static const uint8_t store_bytes[] = {0x48, 0x8d, 0x8d, 0x40, 0x25, 0x00, 0x00};       /* 0x1400c753c lea rcx,[rbp+0x2540] */
    /* FightActGetCrest state 4: mov rcx,r14; call 0x1400c8730; mov edx,0x35; mov r8d,eax; mov rcx,r14; call 0x1400c7810 */
    static const uint8_t crest_bytes[] = {0x49, 0x8b, 0xce, 0xe8, 0xce, 0xe9, 0xfd, 0xff, 0xba, 0x35, 0x00, 0x00, 0x00,
                                          0x44, 0x8b, 0xc0, 0x49, 0x8b, 0xce, 0xe8, 0x9e, 0xda, 0xfd, 0xff};         /* 0x1400e9d5a */
    /* FightActGetCrest state 2: the cards go to ePosition 0x13: mov r8d,esi; mov r9d,[rdi+0x14c]; mov r10d,0x13 */
    static const uint8_t crest_pos_bytes[] = {0x44, 0x8b, 0xc6, 0x44, 0x8b, 0x8f, 0x4c, 0x01, 0x00, 0x00, 0x41, 0xba,
                                              0x13, 0x00, 0x00, 0x00};                                                 /* 0x1400e98a3 */
    /* zone list of a fighter: movsx rax,ax; lea rax,[rax+rax*4]; lea rax,[rax+0x8e]; lea rax,[rbx+rax*8] */
    static const uint8_t zone_bytes[] = {0x48, 0x0f, 0xbf, 0xc0, 0x48, 0x8d, 0x04, 0x80, 0x48, 0x8d, 0x80, 0x8e, 0x00,
                                         0x00, 0x00, 0x48, 0x8d, 0x04, 0xc3};                                          /* 0x140133fae */
    /* card_set_zone: movzx eax,word [rcx+0x20]; mov [rcx+0x20],dx; test ax,ax; je; cmp ax,0x17; je; mov [rcx+0x22],ax; ret */
    static const uint8_t prev_bytes[] = {0x0f, 0xb7, 0x41, 0x20, 0x66, 0x89, 0x51, 0x20, 0x66, 0x85, 0xc0, 0x74, 0x0a,
                                         0x66, 0x83, 0xf8, 0x17, 0x74, 0x04, 0x66, 0x89, 0x41, 0x22, 0xc3};            /* 0x140119760 */
    g_lb_store_ok = memcmp(RVA(0x14033a5dd), reveal_bytes, sizeof reveal_bytes) == 0 &&
                    memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0;
    g_lb_crest_ok = memcmp(RVA(0x1400e9d5a), crest_bytes, sizeof crest_bytes) == 0 &&
                    memcmp(RVA(0x1400e98a3), crest_pos_bytes, sizeof crest_pos_bytes) == 0 &&
                    memcmp(RVA(0x1400c753c), store_bytes, sizeof store_bytes) == 0;
    g_lb_zone_ok = memcmp(RVA(0x140133fae), zone_bytes, sizeof zone_bytes) == 0;
    g_lb_prev_ok = memcmp(RVA(0x140119760), prev_bytes, sizeof prev_bytes) == 0;
    collab_lb_fight_reset();
    elog("collab LB: filter 185 (written on the revealed card) %s, filter 186 (written cards in the order zone) %s, "
         "event 680 (crest put) %s, condition 1240 (vanguard from the ride deck) %s",
         g_lb_store_ok ? "on" : "OFF (reveal store records differ: matches nothing)",
         g_lb_zone_ok ? "on" : "OFF (fighter zone lists differ: matches nothing)",
         g_lb_crest_ok ? "on" : "OFF (FightActGetCrest differs: never fired)",
         g_lb_prev_ok ? "on" : "OFF (card_set_zone differs: false)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static const wchar_t *t_lb_name(uint32_t *id)
{
    static wchar_t buf[8][16];
    static int next;
    uint32_t v = *id & 0x7FFFFFFFu;
    wchar_t *b = buf[next++ & 7];
    if (v == 18190) v = 18111;                 /* a reprint of Princess Hair under another id */
    if (v == 18191) v = 18101;                 /* a reprint of Sparkling Ball, Berry */
    swprintf(b, 16, L"card%u", v);
    return b;
}
static uint8_t *t_lb_fighter_of[2];
static void *t_lb_fighter(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? t_lb_fighter_of[i] : NULL;
}
static uint8_t *t_lb_vc[2];
static uint8_t *t_lb_vanguard(void *fighter) { return fighter == t_lb_fighter_of[0] ? t_lb_vc[0] : fighter == t_lb_fighter_of[1] ? t_lb_vc[1] : NULL; }
static int32_t t_lb_crit[3], t_lb_join, t_lb_pair_orig_calls, t_lb_fires, t_lb_eff_orig_calls;
static uint16_t t_lb_fire_player, t_lb_fire_ev;
static void *t_lb_fire_live;
static void t_lb_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{
    (void)q; (void)sub; (void)flag; t_lb_crit[0] = kind; t_lb_crit[2] = value; t_lb_join = join;
}
static void t_lb_pair_orig(uint8_t *pair, void *query) { (void)pair; (void)query; t_lb_pair_orig_calls++; }
static uint8_t t_lb_crit_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 2; }
static uint8_t t_lb_rec_orig(uint8_t *rec, int16_t type, int32_t value) { (void)rec; (void)type; (void)value; return 3; }
static void *t_lb_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, REC_SIZE);
    LIVE(dst) = live;
    if (live) { *(uint32_t *)dst = FC_ID(live); OWNER(dst) = FC_PLAYER(live); POS(dst) = CARD_ZONE(live); }
    return dst;
}
static void t_lb_fire(uint16_t p, uint16_t ev, uint8_t *card) { t_lb_fires++; t_lb_fire_player = p; t_lb_fire_ev = ev; t_lb_fire_live = LIVE(card); }
static uint8_t t_lb_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list) { (void)trig; (void)list; return LIVE(extra) == LIVE(self); }
static uint8_t t_lb_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{ (void)self; (void)trig; (void)ev; (void)extra; (void)list; return 5; }
static void *t_lb_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)targets; (void)addl; t_lb_eff_orig_calls++; return (void *)9; }
static uint8_t t_lb_cond_orig(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp)
{ (void)ctx; (void)a2; (void)a3; (void)a4; (void)kind; (void)sel; (void)subj; (void)count; (void)cmp; return 4; }

static void self_test_collab_lb(void)
{
    static uint8_t g[0x4000], fighter[2][0x1000], cards[12][0x100], rec[REC_SIZE], ctx[0x40], vcrec[2][REC_SIZE];
    static uint8_t srec[3][0xBD8], scards[3][REC_SIZE], trec[1][0xBD8], tcards[1][REC_SIZE], trig[0x40], eff[0x100];
    static uint8_t *sptrs[3], *tptrs[1], *oz[2][8];
    static void *tgt_data[2];
    static uint8_t targets[0x40];
    CardNameFn nm0 = card_name_of; FighterFn fo0 = fighter_of; VcFn vo0 = vanguard_of; AddCritFn ac0 = add_criterion;
    PairBuildFn pb0 = pairbuild_orig; CritEvalFn ce0 = criteval_orig; RecPairFn rp0 = recpair_orig; RecInitFn ri0 = rec_init;
    FireFn f0 = fire_event; SubjFn s0 = subj_this_card; DispFn d0 = disp_orig; EffFn e0 = eff_orig; CondFn c0 = cond_orig;
    HistAppendFn ha0 = hist_append_orig;
    int sok = g_lb_store_ok, cok = g_lb_crest_ok, zok = g_lb_zone_ok, pok = g_lb_prev_ok, logs = g_lb_logs;
    uint8_t *store = g + 0x6B0 + LB_STORE, *turn0 = g + 0x6B0 + 0x10, pair[8];
    int32_t crit[3];
    int i;

    CHECK(g_lb_store_ok, "collab LB: FightActReveal writes store kind 28 to hist+0x2540 (filter 185 on)");
    CHECK(g_lb_crest_ok, "collab LB: FightActGetCrest moves its cards to ePosition 19 and writes store kind 0x35 in state 4 (event 680 on)");
    CHECK(g_lb_zone_ok, "collab LB: a fighter's zone lists are at +0x470 + 0x28 x position (filter 186 on)");
    CHECK(g_lb_prev_ok, "collab LB: card_set_zone keeps the zone a card came from at live +0x22 (condition 1240 on)");

    memset(g, 0, sizeof g); memset(fighter, 0, sizeof fighter); memset(cards, 0, sizeof cards);
    memset(g_lb_note, 0, sizeof g_lb_note);
    g_test_game = g;
    card_name_of = t_lb_name; fighter_of = t_lb_fighter; vanguard_of = t_lb_vanguard; add_criterion = t_lb_add_crit;
    pairbuild_orig = t_lb_pair_orig; criteval_orig = t_lb_crit_orig; recpair_orig = t_lb_rec_orig; rec_init = t_lb_rec_init;
    fire_event = t_lb_fire; subj_this_card = t_lb_subj; disp_orig = t_lb_disp_orig; eff_orig = t_lb_eff_orig; cond_orig = t_lb_cond_orig;
    g_lb_store_ok = g_lb_crest_ok = g_lb_zone_ok = g_lb_prev_ok = 1;
    t_lb_fighter_of[0] = fighter[0]; t_lb_fighter_of[1] = fighter[1];
    for (i = 0; i < 2; i++) {
        uint8_t *l = LB_ZONE_LIST(fighter[i], LB_POS_ORDER_ZONE);
        *(int32_t *)(l + 0xC) = 0; *(uint8_t ***)(l + 0x18) = oz[i];
    }
#define T_LB_CARD(n, id, player, zone) do { *(uint32_t *)(cards[n] + 0x18) = (id); FC_PLAYER(cards[n]) = (player); CARD_ZONE(cards[n]) = (zone); } while (0)
#define T_LB_OZ(p, n) (*(int32_t *)(LB_ZONE_LIST(fighter[p], LB_POS_ORDER_ZONE) + 0xC) = (n))

    /* ---- the table and names ---- */
    CHECK(lb_unit_row(18101) == 0 && lb_unit_row(18108) == 7 && lb_unit_row(18109) == -1 && lb_unit_row(18135) == -1 &&
          lb_unit_row(0) == -1 && lb_unit_row(6157) == -1,
          "written table: EX01-EX08 have a row; EX09, Magical Time Plus and other cards have nothing written");
    CHECK(lb_unit_row(18191) == 0, "written table: a reprint with the same card name as EX01 uses EX01's row");
    CHECK(lb_written_on(0, 18111) && lb_written_on(0, 18121) && lb_written_on(0, 18130) && !lb_written_on(0, 18116) &&
          lb_written_on(7, 18134) && !lb_written_on(7, 18111) && lb_written_on(0, 18190) && !lb_written_on(-1, 18111),
          "written table: Princess Hair / Sparkly Pearl Dress / Jewelry Heels are written on EX01 (a same-named reprint too), not on EX08");
    {
        int seen[24], bad = 0, k;
        memset(seen, 0, sizeof seen);
        for (i = 0; i < LB_UNITS; i++)
            for (k = 0; k < 3; k++) {
                uint32_t c = g_lb_written[i].card[k];
                if (c < 18111 || c > 18134 || seen[c - 18111]++) bad = 1;
                if (k == 0 && (c < 18111 || c > 18118)) bad = 1;      /* Hair & Makeup EX11-EX18 */
                if (k == 1 && (c < 18119 || c > 18126)) bad = 1;      /* Dress Up EX19-EX26 */
                if (k == 2 && (c < 18127 || c > 18134)) bad = 1;      /* Footwear EX27-EX34 */
            }
        CHECK(!bad, "written table: each of the 24 Fashion Magic Cards EX11-EX34 is written on exactly one unit, one of each kind per unit");
    }

    /* ---- filter 186: written cards in the order zone ---- */
    T_LB_CARD(0, 18101, 0, 11);                                     /* EX01 in player 0's drop */
    T_LB_CARD(1, 18111, 0, 17); T_LB_CARD(2, 18111, 0, 17); T_LB_CARD(3, 18121, 0, 17); T_LB_CARD(4, 18130, 0, 17);
    T_LB_CARD(5, 18116, 0, 17);                                     /* Pretty Long Rolls: written on EX02 */
    oz[0][0] = cards[1]; oz[0][1] = cards[2]; oz[0][2] = cards[5]; oz[0][3] = cards[3]; oz[0][4] = cards[4];
    T_LB_OZ(0, 0);
    CHECK(lb_order_zone_count(0, 0) == 0, "order zone count: empty order zone -> 0");
    T_LB_OZ(0, 2);
    CHECK(lb_order_zone_count(0, 0) == 1, "order zone count: two copies of Princess Hair are ONE different card");
    T_LB_OZ(0, 3);
    CHECK(lb_order_zone_count(0, 0) == 1 && lb_order_zone_count(0, 1) == 1,
          "order zone count: a card written on another unit does not count for EX01 (it counts for EX02)");
    T_LB_OZ(0, 4);
    CHECK(lb_order_zone_count(0, 0) == 2, "order zone count: Princess Hair + Sparkly Pearl Dress = 2");
    T_LB_OZ(0, 5);
    CHECK(lb_order_zone_count(0, 0) == 3 && lb_order_zone_count(1, 0) == 0,
          "order zone count: all three = 3; the other player's order zone is not counted");
    /* ---- v10.6.137 unit badge mask (mpbadge.c draws sprite 668 + mask - 1) ---- */
    T_LB_CARD(7, 18101, 0, 3);                                      /* EX01 on player 0's field */
    T_LB_CARD(8, 0x80000000u | 18191, 0, 3);                        /* a same-named printing of EX01 (flag bit set) */
    T_LB_CARD(9, 18101, 1, 3);                                      /* player 1's EX01 */
    T_LB_CARD(10, 18109, 0, 3);                                     /* EX09: nothing written */
    T_LB_CARD(11, 18102, 0, 3);                                     /* EX02: Pretty Long Rolls is written on it */
    CHECK(lbb_mask(cards[7]) == 7 && lbb_mask(cards[8]) == 7,
          "unit badge: EX01 (and a same-named printing) with Princess Hair, Sparkly Pearl Dress, Jewelry Heels in the order zone -> H+D+F (mask 7)");
    CHECK(lbb_mask(cards[9]) == 0, "unit badge: player 1's EX01 does not look at player 0's order zone");
    CHECK(lbb_mask(cards[10]) == 0 && lbb_mask(cards[1]) == 0, "unit badge: EX09 / a Fashion Magic Card itself -> no badge");
    CHECK(lbb_mask(cards[11]) == 1, "unit badge: EX02 with only its Hair & Makeup (Pretty Long Rolls) there -> H (mask 1)");
    oz[0][0] = cards[4]; T_LB_OZ(0, 1);                            /* only Jewelry Heels */
    CHECK(lbb_mask(cards[7]) == 4, "unit badge: EX01 with only Jewelry Heels (Footwear) -> F (mask 4)");
    oz[0][1] = cards[3]; T_LB_OZ(0, 2);                            /* + Sparkly Pearl Dress */
    CHECK(lbb_mask(cards[7]) == 6, "unit badge: EX01 with Jewelry Heels + Sparkly Pearl Dress -> D+F (mask 6)");
    oz[0][1] = cards[2];                                            /* Princess Hair instead */
    CHECK(lbb_mask(cards[7]) == 5, "unit badge: EX01 with Jewelry Heels + Princess Hair -> H+F (mask 5)");
    T_LB_OZ(0, 0);
    CHECK(lbb_mask(cards[7]) == 0 && lbb_mask(NULL) == 0, "unit badge: empty order zone / no card -> no badge");
    g_lb_zone_ok = 0; T_LB_OZ(0, 2);
    CHECK(lbb_mask(cards[7]) == 0, "unit badge: zone list check failed -> no badge");
    g_lb_zone_ok = 1;
    oz[0][0] = cards[1]; oz[0][1] = cards[2]; oz[0][2] = cards[5]; oz[0][3] = cards[3]; oz[0][4] = cards[4];
    T_LB_OZ(0, 5);
    memset(pair, 0, sizeof pair);
    *(int16_t *)pair = LB_FILTER_WRITTEN_COUNT; *(int16_t *)(pair + 2) = 1; *(int32_t *)(pair + 4) = 2;
    t_lb_crit[0] = -1; t_lb_pair_orig_calls = 0;
    pairbuild_hook(pair, NULL);
    CHECK(t_lb_crit[0] == LB_FILTER_WRITTEN_COUNT && t_lb_crit[2] == 2 && t_lb_join == 1 && t_lb_pair_orig_calls == 0,
          "filter 186: the pair becomes criterion 186 (value, join word kept), through the pair builder hook");
    *(int16_t *)pair = 188; t_lb_crit[0] = -1;
    pairbuild_hook(pair, NULL);
    *(int16_t *)pair = 189;
    pairbuild_hook(pair, NULL);
    CHECK(t_lb_crit[0] == -1 && t_lb_pair_orig_calls == 2, "filters 188 / 189 (reserved, unused): the game's pair builder");
    crit[0] = LB_FILTER_WRITTEN_COUNT; crit[1] = 0; crit[2] = 2;
    T_LB_OZ(0, 4);
    CHECK(criteval_hook(NULL, cards[0], crit) == 1, "filter 186 value 2: EX01 with two different written cards in its player's order zone matches");
    crit[2] = 3;
    CHECK(criteval_hook(NULL, cards[0], crit) == 0, "filter 186 value 3: ... but not three");
    T_LB_OZ(0, 2); crit[2] = 2;
    CHECK(criteval_hook(NULL, cards[0], crit) == 0, "filter 186 value 2: two copies of one written card are not two different cards");
    T_LB_OZ(0, 5);
    T_LB_CARD(6, 18109, 0, 11);                                     /* EX09: nothing written */
    CHECK(criteval_hook(NULL, cards[6], crit) == 0, "filter 186: a card with nothing written on it never matches");
    T_LB_CARD(7, 18101, 1, 11);                                     /* the opponent's EX01 */
    CHECK(criteval_hook(NULL, cards[7], crit) == 0, "filter 186: judged by the card's own player's order zone");
    CHECK(criteval_hook(NULL, NULL, crit) == 0, "filter 186: no card -> no");
    memset(rec, 0, sizeof rec);
    *(uint32_t *)rec = 18101; OWNER(rec) = 0;
    CHECK(recpair_hook(rec, LB_FILTER_WRITTEN_COUNT, 3) == 1 && recpair_hook(rec, LB_FILTER_WRITTEN_COUNT, 4) == 0,
          "filter 186 on a card record (trigger / history filters)");
    CHECK(recpair_hook(rec, 188, 1) == 3 && recpair_hook(rec, 189, 1) == 3, "record filters 188 / 189 (reserved, unused): the game's record-pair test");
    crit[0] = 188;
    CHECK(criteval_hook(NULL, cards[0], crit) == 2, "criterion 188 (reserved, unused): the game's evaluator");
    g_lb_zone_ok = 0; crit[0] = LB_FILTER_WRITTEN_COUNT; crit[2] = 1;
    CHECK(criteval_hook(NULL, cards[0], crit) == 0, "filter 186 with the zone-list check failed: matches nothing");
    g_lb_zone_ok = 1;

    /* ---- filter 185: written on the card this resolution revealed ---- */
    memset(srec, 0, sizeof srec); memset(scards, 0, sizeof scards);
    HREC_TYPE(srec[0]) = 0; HREC_COUNT(srec[0]) = 1; HREC_CARDS(srec[0]) = scards[0];        /* put into hand */
    *(uint32_t *)scards[0] = 18102; OWNER(scards[0]) = 0;
    HREC_TYPE(srec[1]) = LB_KIND_REVEAL; HREC_COUNT(srec[1]) = 1; HREC_CARDS(srec[1]) = scards[1];
    *(uint32_t *)scards[1] = 18103; OWNER(scards[1]) = 0; POS(scards[1]) = 9;                 /* EX03, now in hand */
    sptrs[0] = srec[0]; sptrs[1] = srec[1]; sptrs[2] = srec[2];
    *(int32_t *)(store + 0xC) = 2; *(uint8_t ***)(store + 0x18) = sptrs;
    T_LB_CARD(8, 18118, 0, 8);                                      /* Marine Hair in the deck: written on EX03 */
    T_LB_CARD(9, 18116, 0, 11);                                     /* Pretty Long Rolls: written on EX02 */
    crit[0] = LB_FILTER_WRITTEN_REVEAL; crit[2] = 1;
    CHECK(criteval_hook(NULL, cards[8], crit) == 1, "filter 185: Marine Hair is written on the revealed Seaside Summer, Berry (read from the reveal record: the card moved to hand)");
    CHECK(criteval_hook(NULL, cards[9], crit) == 0, "filter 185: a card written on a unit that was only put into hand (no reveal record) does not match");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, cards[8], crit) == 0 && criteval_hook(NULL, cards[9], crit) == 1, "filter 185 value 0: the opposite");
    crit[2] = 1;
    T_LB_CARD(10, 18118, 1, 8);
    CHECK(criteval_hook(NULL, cards[10], crit) == 0, "filter 185: the other player's cards do not match your reveal");
    *(uint32_t *)scards[1] = 18109;
    CHECK(criteval_hook(NULL, cards[8], crit) == 0, "filter 185: a revealed card with nothing written on it (EX09) -> nothing");
    *(uint32_t *)scards[1] = 18103;
    *(int32_t *)(store + 0xC) = 1;
    CHECK(criteval_hook(NULL, cards[8], crit) == 0, "filter 185: nothing revealed in this resolution -> nothing");
    *(int32_t *)(store + 0xC) = 2;
    *(uint32_t *)rec = 18127; OWNER(rec) = 0;
    CHECK(recpair_hook(rec, LB_FILTER_WRITTEN_REVEAL, 1) == 1, "filter 185 on a card record: Lace-Up Boots is written on the revealed EX03");
    g_lb_store_ok = 0;
    CHECK(criteval_hook(NULL, cards[8], crit) == 0 && recpair_hook(rec, LB_FILTER_WRITTEN_REVEAL, 0) == 0,
          "filter 185 with the store check failed: matches nothing (either value)");
    g_lb_store_ok = 1;

    /* ---- action 620 / filter 187 ---- */
    *(int32_t *)(g + 0x33DC) = 5;                                   /* turn number */
    memset(eff, 0, sizeof eff); memset(targets, 0, sizeof targets);
    *(int16_t *)(eff + 0x68) = LB_ACT_NOTE; *(int32_t *)(eff + 0x6C) = 1;
    T_LB_CARD(11, 18125, 1, 12);                                    /* Lovely Strawberry in player 1's damage zone */
    tgt_data[0] = cards[11];
    *(int32_t *)(targets + 0xC) = 1; *(void ***)(targets + 0x18) = tgt_data;
    t_lb_eff_orig_calls = 0;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, targets, NULL) == NULL && t_lb_eff_orig_calls == 0,
          "action 620: queues nothing and does not reach the game's dispatcher");
    crit[0] = LB_FILTER_NOTED; crit[2] = 1;
    CARD_ZONE(cards[11]) = 11;                                      /* it moved to the drop */
    CHECK(criteval_hook(NULL, cards[11], crit) == 1 && criteval_hook(NULL, cards[9], crit) == 0,
          "filter 187: the noted card (after it moved) matches, another card does not");
    crit[2] = 0;
    CHECK(criteval_hook(NULL, cards[11], crit) == 0 && criteval_hook(NULL, cards[9], crit) == 1, "filter 187 value 0: the opposite");
    crit[2] = 1;
    *(int32_t *)(g + 0x33DC) = 6;
    CHECK(criteval_hook(NULL, cards[11], crit) == 0, "filter 187: last turn's note is not used");
    *(int32_t *)(g + 0x33DC) = 5;
    *(int32_t *)(eff + 0x6C) = 0; *(int32_t *)(targets + 0xC) = 0;
    eff_hook(NULL, 1, 0, NULL, NULL, eff, targets, NULL);
    CHECK(criteval_hook(NULL, cards[11], crit) == 0, "action 620 amount 0: the note of the effect's player is forgotten");
    *(int32_t *)(eff + 0x6C) = 1;
    eff_hook(NULL, 1, 0, NULL, NULL, eff, targets, NULL);
    CHECK(criteval_hook(NULL, cards[11], crit) == 0, "action 620 amount 1 without a target notes nothing");
    *(int32_t *)(targets + 0xC) = 1;
    eff_hook(NULL, 1, 0, NULL, NULL, eff, targets, NULL);
    collab_lb_fight_reset();
    CHECK(criteval_hook(NULL, cards[11], crit) == 0, "fight reset: the notes are cleared");
    *(int16_t *)(eff + 0x68) = 621; t_lb_eff_orig_calls = 0;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, targets, NULL) == (void *)9 && t_lb_eff_orig_calls == 1,
          "action 621 (reserved, unused): the game's dispatcher");
    *(int16_t *)(eff + 0x68) = 634;
    CHECK(eff_hook(NULL, 1, 0, NULL, NULL, eff, targets, NULL) == (void *)9 && t_lb_eff_orig_calls == 2,
          "action 634 (reserved, unused): the game's dispatcher");

    /* ---- event 680 ---- */
    T_LB_CARD(6, 18136, 1, LB_POS_CREST);                           /* the crest, now in player 1's crest zone */
    memset(srec[2], 0, sizeof srec[2]); memset(scards[2], 0, sizeof scards[2]);
    HREC_TYPE(srec[2]) = LB_KIND_CREST; HREC_COUNT(srec[2]) = 1; HREC_CARDS(srec[2]) = scards[2];
    *(uint32_t *)scards[2] = 18136; OWNER(scards[2]) = 1; POS(scards[2]) = 21; LIVE(scards[2]) = cards[6];
    t_lb_fires = 0;
    collab_lb_history(store, srec[2]);
    CHECK(t_lb_fires == 1 && t_lb_fire_ev == LB_EV_CREST_PUT && t_lb_fire_player == 1 && t_lb_fire_live == cards[6],
          "680: fired to the crest's player for a card FightActGetCrest put into the crest zone (store kind 0x35, live zone 19)");
    CARD_ZONE(cards[6]) = LB_POS_SOUL; t_lb_fires = 0;
    collab_lb_history(store, srec[2]);
    CHECK(t_lb_fires == 0, "680: a soul charge's kind-0x35 record (card in the soul) fires nothing");
    CARD_ZONE(cards[6]) = LB_POS_CREST;
    collab_lb_history(turn0, srec[2]);
    HREC_TYPE(srec[2]) = LB_KIND_REVEAL;
    collab_lb_history(store, srec[2]);
    CHECK(t_lb_fires == 0, "680: only kind-0x35 records of the resolution store");
    HREC_TYPE(srec[2]) = LB_KIND_CREST; g_lb_crest_ok = 0;
    collab_lb_history(store, srec[2]);
    CHECK(t_lb_fires == 0, "680: never fired when the FightActGetCrest check failed");
    g_lb_crest_ok = 1;
    memset(trig, 0, sizeof trig);
    {
        uint8_t self[REC_SIZE], extra[REC_SIZE], other[REC_SIZE];
        t_lb_rec_init(self, cards[6]); t_lb_rec_init(extra, cards[6]); t_lb_rec_init(other, cards[11]);
        *(uint16_t *)(trig + 0xC) = LB_EV_CREST_PUT;
        TURN_PLAYER(g) = 1; PHASE(g) = 3;
        CHECK(disp_hook(self, trig, LB_EV_CREST_PUT, extra, NULL) == 1, "680 matches: this crest, its owner's ride phase (through disp_hook)");
        CHECK(disp_hook(self, trig, LB_EV_CREST_PUT, other, NULL) == 0, "680: another card's event -> no");
        PHASE(g) = 4;
        CHECK(disp_hook(self, trig, LB_EV_CREST_PUT, extra, NULL) == 0, "680: got in the main phase -> no (\"during your ride phase\")");
        PHASE(g) = 3; TURN_PLAYER(g) = 0;
        CHECK(disp_hook(self, trig, LB_EV_CREST_PUT, extra, NULL) == 0, "680: the opponent's ride phase -> no");
        TURN_PLAYER(g) = 1;
        CHECK(disp_hook(self, trig, 681, extra, NULL) == 0 && disp_hook(self, trig, 694, extra, NULL) == 0,
              "events 681 / 694 (reserved, unused) never match");
    }

    /* ---- condition 1240 ---- */
    memset(vcrec, 0, sizeof vcrec); memset(ctx, 0, sizeof ctx);
    T_LB_CARD(0, 18108, 0, 1);                                      /* Cool Change, Berry on player 0's VC */
    LB_LIVE_PREV(cards[0]) = LB_POS_RIDE_DECK;
    t_lb_vc[0] = vcrec[0]; LIVE(vcrec[0]) = cards[0]; OWNER(vcrec[0]) = 0;
    t_lb_vc[1] = NULL;
    OWNER(ctx) = 0;
    *(int32_t *)(turn0 + 0xC) = 0; *(uint8_t ***)(turn0 + 0x18) = tptrs;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 0, 0) == 1,
          "1240: your vanguard came from the ride deck (live +0x22 == 16), through cond_hook");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 16, 0) == 1 &&
          cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 9, 0) == 0, "1240: `count` = the position (16 yes, 9 hand no)");
    LB_LIVE_PREV(cards[0]) = 9;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 0, 0) == 0, "1240: ridden from hand -> no");
    memset(trec, 0, sizeof trec); memset(tcards, 0, sizeof tcards);
    HREC_TYPE(trec[0]) = LB_HIST_RIDE_DECK; HREC_COUNT(trec[0]) = 1; HREC_CARDS(trec[0]) = tcards[0];
    LIVE(tcards[0]) = cards[1]; tptrs[0] = trec[0];
    *(int32_t *)(turn0 + 0xC) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 0, 0) == 0,
          "1240: a RideFromRideDeck record of ANOTHER card this turn does not make a ride from hand count");
    LIVE(tcards[0]) = cards[0];
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 0, 0) == 1,
          "1240: the game's RideFromRideDeck record (type 96) of this very vanguard also counts");
    OWNER(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 0, 0) == 0, "1240: no vanguard record -> no");
    OWNER(ctx) = 0; LB_LIVE_PREV(cards[0]) = LB_POS_RIDE_DECK; g_lb_prev_ok = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, LB_COND_VG_FROM, NULL, NULL, 0, 0) == 0, "1240: off when the card_set_zone check failed");
    g_lb_prev_ok = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1241, NULL, NULL, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1254, NULL, NULL, 0, 0) == 0,
          "conditions 1241 / 1254 (reserved, unused) are false");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1255, NULL, NULL, 0, 0) == 4, "condition 1255 (not ours): the game's dispatcher");

#undef T_LB_CARD
#undef T_LB_OZ
    *(int32_t *)(store + 0xC) = 0; *(uint8_t ***)(store + 0x18) = NULL;
    *(int32_t *)(turn0 + 0xC) = 0; *(uint8_t ***)(turn0 + 0x18) = NULL;
    g_test_game = NULL;
    card_name_of = nm0; fighter_of = fo0; vanguard_of = vo0; add_criterion = ac0; pairbuild_orig = pb0; criteval_orig = ce0;
    recpair_orig = rp0; rec_init = ri0; fire_event = f0; subj_this_card = s0; disp_orig = d0; eff_orig = e0; cond_orig = c0;
    hist_append_orig = ha0;
    g_lb_store_ok = sok; g_lb_crest_ok = cok; g_lb_zone_ok = zok; g_lb_prev_ok = pok; g_lb_logs = logs;
    collab_lb_fight_reset();
}
