/* ---- v10.6.76: a granted bind is the receiving unit's effect (BT12/029 Exorcist Mage, Dan Dan) ----------------------
 * #included by vgdd2_engine.c after retirebatch.c. No new numbers and no new hook: dzbt11_e1.c's bind act detour
 * (e11_bind_hook, FightActBind state 3 0x1400e34e0) calls gb_bind_begin() before the game's code and gb_bind_end()
 * right after it.
 *
 * Dan Dan: "{CONT}{RC}: If you have a <<Narukami>> vanguard, all your other units with "Dungaree" in its card name get
 * '{AUTO}: When this unit is placed on {VC} or {RC}, bind one card face up from the top of your deck.'" is encoded as
 * Dan Dan's OWN AUTO (events 119 / 120, trigger filter name part 251 = the placed unit), so the bind is done with
 * Dan Dan as the resolving ability's card. The bind act writes, per bound card, a record of type 0x14 into the
 * whole-fight store hist+0x2640 (game+0x6B0; 0x1400e39e8 -> 0x1400c7bb0 -> 0x1400c78e0 -> 0x1400c7ab0 ->
 * history_append): +0 type, +8 copy of the resolving ability's card record (+0xD8 its live card, +0x14 its version),
 * +0xBAC / +0xBB8 the bound cards, +0xBD0 the ability. Sealed Demon Dragon, Dungaree (BT08/008, BT08/S08) reads it
 * through zone 0x89 = "cards bound with this card's effect" (target_collect case 0x89 0x1400b476d: type 0x14 records
 * whose source live card is this card and has not moved since (0x14011a090 on the copy: +0xC == live +0x60), cards
 * now in the bind zone 0xE). So its CONT ("if you do not have any cards in your bind zone that was bound with this
 * card's effect, this unit gets -2000") and its ACT cost ("choose a card bound with this card's effect") never saw the
 * card Dan Dan's ability bound for it. An ability a card gets is that card's ability, so the card it binds is bound
 * with that card's effect (user report 2026-11-10).
 *
 * Fix: after the game's code, every type 0x14 record the bind act ADDED to that store (index >= the count before)
 * whose source is a granter below gets the resolving ability's triggering card as its source: trigger records
 * game+0x6B0+0xD80+0x1818 (+0xC count, +0x18 records; retirebatch.c reads the same list), record 0 = the placed
 * Dungaree, if it is another card of the same player. The snapshot itself when it is current (same version as the
 * live card), else, if the live card is on VC/RC now, a fresh record of it (rec_init); a card that left the field
 * keeps the old snapshot, which never matches again (a new card, CR 4.1.8). history_append merges a new record into
 * an older one with the same source live card + version + type + flags + ability: a rewritten record no longer has
 * Dan Dan as its source, so the next bind of that Dan Dan gets a record of its own (and is rewritten in turn).
 * The game code it relies on is byte-checked at install (g_gb_ok; off + logged on a mismatch). */
#define GB_TYPE_BOUND_BY   0x14
#define GB_STORE(g)        ((g) + 0x6B0 + 0x2640)             /* +0xC count, +0x10 capacity, +0x18 record pointers */
#define GB_TRIG(g)         ((g) + 0x6B0 + 0xD80 + 0x1818)     /* resolving ability's trigger records */
#define GB_SRC_COPY        8                                  /* record +8: source card record (REC_SIZE) */
#define GB_MAX_REC         4096

static const uint32_t g_gb_granters[] = {
    14229,   /* BT12/029 Exorcist Mage, Dan Dan: the bind of the AUTO it gives to "Dungaree" units */
};

static int g_gb_ok, g_gb_logs;

static int gb_is_granter(void *live)
{
    size_t i;
    if (!live) return 0;
    for (i = 0; i < sizeof g_gb_granters / sizeof g_gb_granters[0]; i++)
        if (FC_ID(live) == g_gb_granters[i]) return 1;
    return 0;
}

static int gb_store_count(uint8_t *g)
{
    int n = *(int32_t *)(GB_STORE(g) + 0xC);
    return n < 0 ? 0 : n > GB_MAX_REC ? GB_MAX_REC : n;
}

/* The resolving ability's triggering card record (record 0), or NULL. */
static uint8_t *gb_trigger_record(uint8_t *g)
{
    uint8_t *trig = GB_TRIG(g), *recs = *(uint8_t **)(trig + 0x18);
    int n = *(int32_t *)(trig + 0xC);
    if (n <= 0 || n > 0xB8 || !recs || !LIVE(recs)) return NULL;
    return recs;
}

static int gb_bind_begin(void)
{
    uint8_t *g = game();
    int n = -1;
    if (!g_gb_ok || !g) return -1;
    __try { n = gb_store_count(g); } __except (guard_filter("granted bind (count)", GetExceptionInformation())) { n = -1; }
    return n;
}

static void gb_bind_end(int before)
{
    uint8_t *g = game(), **recs, *trig;
    int i, n;
    if (!g_gb_ok || !g || before < 0) return;
    n = gb_store_count(g);
    recs = *(uint8_t ***)(GB_STORE(g) + 0x18);
    if (n <= before || !recs) return;
    for (i = before; i < n; i++) {
        uint8_t *rec = recs[i], *src, *tlive;
        void *slive;
        if (!rec || *(uint16_t *)rec != GB_TYPE_BOUND_BY) continue;
        src = rec + GB_SRC_COPY;
        slive = LIVE(src);
        if (!gb_is_granter(slive)) continue;
        trig = gb_trigger_record(g);
        tlive = trig ? (uint8_t *)LIVE(trig) : NULL;
        if (!tlive || tlive == slive || gb_is_granter(tlive) || OWNER(trig) != OWNER(src)) {
            if (g_gb_logs++ < 40)
                elog("granted bind: source %u kept (no triggering card of that player)", FC_ID(slive));
            continue;
        }
        if (*(uint32_t *)(trig + 0xC) == FC_VERSION(tlive)) {
            memcpy(src, trig, REC_SIZE);
        } else {
            uint16_t z = CARD_ZONE(tlive);
            if (z >= 1 && z <= 6) {                           /* still on VC / RC: the card as it is now */
                uint8_t fresh[0xBA0];
                rec_init(fresh, tlive);
                memcpy(src, fresh, REC_SIZE);
            } else memcpy(src, trig, REC_SIZE);               /* it left the field: the old card did it */
        }
        if (g_gb_logs++ < 40)
            elog("granted bind: bound by %u's ability -> credited to %u (player %u, version %u)", FC_ID(slive),
                 FC_ID(tlive), OWNER(src), *(uint32_t *)(src + 0xC));
    }
}

static void install_grantbind(void)
{
    static const uint8_t write_site[] = {0xBA, 0x14, 0x00, 0x00, 0x00, 0x44, 0x8B, 0xCE, 0x4C, 0x8B, 0xC3,
                                         0x48, 0x8B, 0xCF};                       /* 0x1400e39da, then call */
    static const uint8_t store_site[] = {0x48, 0x8D, 0xAA, 0x40, 0x26, 0x00, 0x00};  /* 0x1400c7b69 lea rbp,[rdx+0x2640] */
    static const uint8_t read_site[]  = {0xB8, 0x14, 0x00, 0x00, 0x00, 0x66, 0x89, 0x44, 0x24, 0x42};   /* 0x1400b47b4 */
    static const uint8_t read_store[] = {0xB9, 0x40, 0x26, 0x00, 0x00};           /* 0x1400b47cc mov ecx,0x2640 */
    g_gb_ok = memcmp(RVA(0x1400e39da), write_site, sizeof write_site) == 0 && e11_call_to(0x1400e39e8, 0x1400c7bb0) &&
              memcmp(RVA(0x1400c7b69), store_site, sizeof store_site) == 0 &&
              memcmp(RVA(0x1400b47b4), read_site, sizeof read_site) == 0 &&
              memcmp(RVA(0x1400b47cc), read_store, sizeof read_store) == 0 && g_e11_bind_ok;
    if (g_gb_ok) elog("granted bind: Dan Dan's bind counts as the Dungaree's effect (bound-by records)");
    else elog("granted bind: OFF (game code differs or the bind act detour is missing)");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static uint8_t *t_gb_fresh_live;
static void *t_gb_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, REC_SIZE);
    LIVE(dst) = live;
    t_gb_fresh_live = live;
    if (live) { *(uint32_t *)(dst + 0xC) = FC_VERSION(live); POS(dst) = CARD_ZONE(live); OWNER(dst) = 0; }
    return dst;
}

static void self_test_grantbind(void)
{
    static uint8_t g[0x4000], live[4][0x100], trig[REC_SIZE];
    static uint8_t hrec[3][0xBD8];
    uint8_t *ptrs[3];
    uint8_t *saved_game = g_test_game;
    RecInitFn r0 = rec_init;
    int saved_ok = g_gb_ok, before;
    elog("self test: granted bind credit (v10.6.76, Dan Dan -> Dungaree)");
    memset(g, 0, sizeof g); memset(live, 0, sizeof live); memset(trig, 0, sizeof trig); memset(hrec, 0, sizeof hrec);
    g_test_game = g;
    g_gb_ok = 1;
    rec_init = (RecInitFn)t_gb_rec_init;
    *(uint32_t *)(live[0] + 0x18) = 14229;   /* Dan Dan on RC */
    *(uint32_t *)(live[1] + 0x18) = 16407;   /* Sealed Demon Dragon, Dungaree on VC */
    *(uint32_t *)(live[2] + 0x18) = 16407;   /* the opponent's */
    *(uint32_t *)(live[3] + 0x18) = 5555;    /* a card that bound with its own ability */
    CARD_ZONE(live[0]) = 3; CARD_ZONE(live[1]) = 1; CARD_ZONE(live[2]) = 1; CARD_ZONE(live[3]) = 2;
    FC_VERSION(live[0]) = 4; FC_VERSION(live[1]) = 9; FC_VERSION(live[2]) = 2; FC_VERSION(live[3]) = 1;
    ptrs[0] = hrec[0]; ptrs[1] = hrec[1]; ptrs[2] = hrec[2];
    *(uint8_t ***)(GB_STORE(g) + 0x18) = ptrs;
    /* an older record of Dan Dan, written before this bind: left alone */
    *(uint16_t *)hrec[0] = GB_TYPE_BOUND_BY; LIVE(hrec[0] + 8) = live[0]; *(uint32_t *)(hrec[0] + 8 + 0xC) = 4;
    *(int32_t *)(GB_STORE(g) + 0xC) = 1;
    before = gb_bind_begin();
    CHECK(before == 1, "begin: store count noted");
    /* the bind act adds Dan Dan's record; the trigger record = the placed Dungaree (current) */
    *(uint16_t *)hrec[1] = GB_TYPE_BOUND_BY; LIVE(hrec[1] + 8) = live[0]; *(uint32_t *)(hrec[1] + 8 + 0xC) = 4;
    *(int32_t *)(GB_STORE(g) + 0xC) = 2;
    LIVE(trig) = live[1]; OWNER(trig) = 0; *(uint32_t *)(trig + 0xC) = 9; POS(trig) = 1;
    *(int32_t *)(GB_TRIG(g) + 0xC) = 1; *(uint8_t **)(GB_TRIG(g) + 0x18) = trig;
    gb_bind_end(before);
    CHECK(LIVE(hrec[1] + 8) == live[1] && *(uint32_t *)(hrec[1] + 8 + 0xC) == 9 && POS(hrec[1] + 8) == 1,
          "new Dan Dan record: source = the triggering Dungaree (its snapshot, current version)");
    CHECK(LIVE(hrec[0] + 8) == live[0], "older Dan Dan record (before this bind): untouched");
    /* stale snapshot, card still on the field: fresh record */
    *(uint16_t *)hrec[2] = GB_TYPE_BOUND_BY; LIVE(hrec[2] + 8) = live[0]; *(uint32_t *)(hrec[2] + 8 + 0xC) = 4;
    *(int32_t *)(GB_STORE(g) + 0xC) = 3;
    *(uint32_t *)(trig + 0xC) = 8; t_gb_fresh_live = NULL;
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[1] && t_gb_fresh_live == live[1] && *(uint32_t *)(hrec[2] + 8 + 0xC) == 9,
          "stale snapshot of a card still on VC/RC: fresh record of it (version current)");
    /* the Dungaree left the field before the bind: the old snapshot */
    LIVE(hrec[2] + 8) = live[0]; CARD_ZONE(live[1]) = 11; t_gb_fresh_live = NULL;
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[1] && t_gb_fresh_live == NULL && *(uint32_t *)(hrec[2] + 8 + 0xC) == 8,
          "triggering card left the field: its old snapshot (never matches the new card)");
    CARD_ZONE(live[1]) = 1; *(uint32_t *)(trig + 0xC) = 9;
    /* the triggering card is the opponent's: kept */
    LIVE(hrec[2] + 8) = live[0]; LIVE(trig) = live[2]; OWNER(trig) = 1; *(uint32_t *)(trig + 0xC) = 2;
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[0], "triggering card of the other player: source kept");
    /* no trigger records: kept */
    LIVE(trig) = live[1]; OWNER(trig) = 0; *(uint32_t *)(trig + 0xC) = 9;
    *(int32_t *)(GB_TRIG(g) + 0xC) = 0;
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[0], "no triggering card: source kept");
    *(int32_t *)(GB_TRIG(g) + 0xC) = 1;
    /* another card's own bind: untouched */
    LIVE(hrec[2] + 8) = live[3];
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[3], "a bind by a card that is not a granter: untouched");
    /* other record types: untouched */
    LIVE(hrec[2] + 8) = live[0]; *(uint16_t *)hrec[2] = 0x26;
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[0], "a record of another type: untouched");
    *(uint16_t *)hrec[2] = GB_TYPE_BOUND_BY;
    /* off: nothing */
    g_gb_ok = 0;
    CHECK(gb_bind_begin() == -1, "off: begin returns -1");
    gb_bind_end(2);
    CHECK(LIVE(hrec[2] + 8) == live[0], "off: nothing rewritten");
    g_gb_ok = saved_ok;
    CHECK(saved_ok, "installed: the game code matched (bind act store write, zone 0x89 read)");
    rec_init = r0;
    g_test_game = saved_game;
}
