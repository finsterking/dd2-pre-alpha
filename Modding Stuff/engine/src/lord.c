/* ---- v10.6.76: Lord with "is also a <<clan>>" (lord.c, ours) ------------------------------------------------------
 * #included from vgdd2_engine.c after legion.c (uses LIVE, OWNER, FC_STATUS*, STATUS_SIZE, clan_of, vanguard_record,
 * unit_at (markers.c), GUARDED, CHECK, elog and the fakes of the D-Legion / markers self tests).
 *
 * Lord is the game's own row BT09/002#2: CONT, condition kind 5 on zone 0x10095 ("your units without a same clan as this
 * unit"), effect 52 "cannot attack". The game answers qualifier 0x95 in the candidate matcher (0x14011e779): a unit's clans
 * come from its printed card (0x140126490) or from a "becomes <<clan>>" status (kind 174, 0x140116700), never from the
 * "is also a <<clan>>" status (kind 209, action 382); it then compares every unit against the candidate's LAST clan. So
 * Star-vader "Omega" Glendios' CONT (BT15/000 #3: your Я rear-guards are also <<Link Joker>>) left their Lord in force
 * and they could not attack (user 2026-11-06). Here, when a status 174 or 209 is in play among the player's units, the
 * condition is answered with full clan sets: a unit's clans = {174 value} if it has one, else {printed clan}, plus every
 * 209 value; "cannot attack" when one of your units (VC and RCs, this unit excluded) shares no clan with this unit.
 * Without such a status the game's own answer stands. */

#define LORD_ZONE 0x10095
#define K_CLAN_BECOMES 174
#define K_CLAN_ALSO 209
#define LORD_MAX_CLANS 8

static int g_lord_logs;

/* A live card's clans into out (at most LORD_MAX_CLANS); *granted = 1 when a 174 / 209 status contributed. */
static int lord_clans(uint8_t *card, int32_t *out, int *granted)
{
    int n = 0, i, cnt, became = 0;
    uint8_t *e;
    if (!card) return 0;
    cnt = FC_STATUS_N(card);
    e = FC_STATUS(card);
    for (i = 0; e && i < cnt && n < LORD_MAX_CLANS; i++, e += STATUS_SIZE) {
        int32_t kind = *(int32_t *)(e + 0x1C), v;
        if (!e[0x38] || (kind != K_CLAN_BECOMES && kind != K_CLAN_ALSO)) continue;
        v = *(int32_t *)(e + 0x20);                 /* the status value (0x140112140 reads +0x20 for a plain status) */
        if (kind == K_CLAN_BECOMES) { if (became) continue; became = 1; }
        if (granted) *granted = 1;
        out[n++] = v;
    }
    if (!became && n < LORD_MAX_CLANS && clan_of)
        out[n++] = clan_of(card + 0x18);            /* the printed clan (master row), as the game's callers pass it */
    return n;
}

static int lord_share(const int32_t *a, int na, const int32_t *b, int nb)
{
    int i, j;
    for (i = 0; i < na; i++)
        for (j = 0; j < nb; j++)
            if (a[i] == b[j]) return 1;
    return 0;
}

/* Kind 5 on zone 0x10095 for the ability's unit: 1 = handled, *r = the condition's answer (1: a unit without a same clan). */
static int lord_condition(void *ctx, uint8_t *r)
{
    int handled = 0;
    GUARDED("Lord condition", {
        uint8_t *self = ctx ? (uint8_t *)LIVE((uint8_t *)ctx) : NULL;
        uint16_t player = ctx ? OWNER((uint8_t *)ctx) & 1 : 0;
        int32_t mine[LORD_MAX_CLANS], theirs[LORD_MAX_CLANS];
        int nm, nt, granted = 0, blocked = 0, pos;
        uint8_t *others[6];
        int no = 0, i;
        if (self) {
            uint8_t *vc = vanguard_record(player);
            if (vc && LIVE(vc)) others[no++] = (uint8_t *)LIVE(vc);
            for (pos = 2; pos <= 6; pos++) {
                uint8_t *rec = unit_at(player, (uint16_t)pos);
                if (rec && LIVE(rec)) others[no++] = (uint8_t *)LIVE(rec);
            }
            int compared = 0;
            nm = lord_clans(self, mine, &granted);
            for (i = 0; i < no; i++)
                if (others[i] != self) {
                    compared++;
                    nt = lord_clans(others[i], theirs, &granted);
                    if (nt && !lord_share(mine, nm, theirs, nt)) blocked = 1;
                }
            if (granted) {                          /* only then: the game's own answer stands otherwise */
                handled = 1;
                *r = (uint8_t)blocked;
                if (g_lord_logs++ < 40)
                    elog("Lord: card %u clans %d %d %d (%d of them), %d other unit(s): %s", FC_ID(self), mine[0],
                         nm > 1 ? mine[1] : -1, nm > 2 ? mine[2] : -1, nm, compared,
                         blocked ? "a unit without a same clan -> cannot attack" : "every unit shares a clan");
            }
        }
    })
    return handled;
}

static void install_lord(void)
{
    elog("v10.6.76 Lord: condition kind 5 on zone 0x10095 counts \"is also a <<clan>>\" (status 209) and \"becomes\" (174) clans");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static int32_t t_lord_clan_of(uint8_t *id) { return (int32_t)(*(uint32_t *)id & 0xFF); }   /* fake: the clan is the card id's low byte */
static uint8_t *t_lord_vc_rec;
static uint8_t *t_lord_vanguard(void *f) { (void)f; return t_lord_vc_rec; }
static int32_t t_lord_field_count(void *f, uint16_t pos) { (void)f; (void)pos; return 0; }

static void self_test_lord(void)
{
    static uint8_t a[0x100], b[0x100], st[2 * STATUS_SIZE], ctx[REC_SIZE], vcrec[REC_SIZE], g[0x4000];
    int32_t clans[LORD_MAX_CLANS];
    int granted = 0, n;
    uint8_t r = 9;
    ClanFn cl0 = clan_of; FighterFn fo0 = fighter_of; VcFn vo0 = vanguard_of; FieldCountFn fc0 = field_count;
    elog("Lord self test");
    memset(a, 0, sizeof a); memset(b, 0, sizeof b); memset(st, 0, sizeof st); memset(ctx, 0, sizeof ctx);
    memset(vcrec, 0, sizeof vcrec); memset(g, 0, sizeof g);
    *(uint32_t *)(a + 0x18) = 0x1022;          /* a: printed clan 0x22 (Aqua Force) */
    *(uint32_t *)(b + 0x18) = 0x100F;          /* b: printed clan 0x0F (Link Joker) */
    clan_of = t_lord_clan_of; g_test_game = g; fighter_of = lg_t_fighter; vanguard_of = t_lord_vanguard; field_count = t_lord_field_count;
    n = lord_clans(a, clans, &granted);
    CHECK(n == 1 && clans[0] == 0x22 && !granted, "clans: the printed clan alone");
    *(int32_t *)(st + 0x1C) = K_CLAN_ALSO; *(int32_t *)(st + 0x20) = 0x0F; st[0x38] = 1;
    FC_STATUS_N(a) = 1; FC_STATUS(a) = st;
    granted = 0; n = lord_clans(a, clans, &granted);
    CHECK(n == 2 && clans[0] == 0x0F && clans[1] == 0x22 && granted, "clans: status 209 adds a clan");
    *(int32_t *)(st + STATUS_SIZE + 0x1C) = K_CLAN_BECOMES; *(int32_t *)(st + STATUS_SIZE + 0x20) = 0x05; st[STATUS_SIZE + 0x38] = 1;
    FC_STATUS_N(a) = 2;
    n = lord_clans(a, clans, &granted);
    CHECK(n == 2 && clans[0] == 0x0F && clans[1] == 0x05, "clans: status 174 replaces the printed clan");
    st[STATUS_SIZE + 0x38] = 0; FC_STATUS_N(a) = 1;
    /* a (Aqua Force + also Link Joker) on RC, b (Link Joker) the vanguard: Lord does not block */
    OWNER(ctx) = 0; LIVE(ctx) = a; LIVE(vcrec) = b; t_lord_vc_rec = vcrec;
    CHECK(lord_condition(ctx, &r) == 1 && r == 0, "Lord: Я rear-guard also Link Joker beside a Link Joker vanguard -> may attack");
    st[0x38] = 0;                               /* the 209 status gone: nothing granted, the game decides */
    r = 9;
    CHECK(lord_condition(ctx, &r) == 0, "Lord: no granted clan anywhere -> the game's own answer");
    st[0x38] = 1; *(int32_t *)(st + 0x20) = 0x07;   /* also clan 7: shares nothing with the Link Joker vanguard */
    CHECK(lord_condition(ctx, &r) == 1 && r == 1, "Lord: a unit without a same clan -> cannot attack");
    CHECK(lord_condition(NULL, &r) == 0, "Lord: no context -> not handled");
    clan_of = cl0; fighter_of = fo0; vanguard_of = vo0; field_count = fc0; g_test_game = NULL; t_lord_vc_rec = NULL;
}
