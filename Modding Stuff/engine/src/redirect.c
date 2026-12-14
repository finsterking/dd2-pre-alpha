/* ---- v10.6.88: "the unit that is being attacked changes to that unit" (redirect.c, ours) ----------------------------
 * #included from vgdd2_engine.c after facedown.c (uses game, rec_init, LIVE, FC_ID, FC_PLAYER, CARD_ZONE, REC_SIZE,
 * STATUS_SIZE, GUARDED, CHECK, elog, g_test_game).
 *
 * BT15/032 Taboo Star-vader, Rubidium #0: [Retire this unit] when placed on GC, if your VC is "Star-vader, "Omega" Glendios":
 * choose one of your rear-guards with Я, the unit being attacked during that battle changes to that unit, and all of your
 * guardians guard that unit. No retail card changes an attack's target, so the game has no act for it. What the battle reads:
 *   battle       game+0x6B0+0x60 (0x14014def0 = battle+0xBC8): the attacked units as card records (+0xBD4 count, +0xBE0
 *                data, REC_SIZE each, live card at +0xD0), built by 0x14014dc80 from the attack's live cards with
 *                record_fill 0x140119920; one hit flag per entry (+0xBFC / +0xC08, getter 0x14014d840, setter 0x14014e640
 *                called only by the damage step's hit check 0x1400d1eb0). The hit events (0x1400d1350), the "battle
 *                opponent" qualifiers 0x2C / 0x93 (0x14011d3e5) and the hit check all read this list.
 *   hit check    0x140168ef0(attacker, defender) = not "cannot be hit" and (always hits, or power(attacker) >= power(defender)).
 *                power 0x1401173e0 = base + additionals of kind 1 Power, 3 Boost, 4 Guard and 141 (card +0x68 list: +0xC
 *                count, +0x10 capacity, +0x18 data, STATUS_SIZE each, +0 granter, +0x1C kind; eAdditionalKind_Guard = 4).
 *                So a guardian's shield reaches the unit it guards as a Guard additional on that unit, granted by the guardian.
 *   action 903   the target (the chosen rear-guard, 0x1B0000) becomes the unit being attacked: the defender's attacked
 *                record (its vanguard's, else the first) is refilled from the target with record_fill, and every Guard
 *                additional on the defender's other attacked units is copied into the target's list (granter, value,
 *                duration as they were) with the original's kind set to 0, so it adds nothing and still expires (as the
 *                cannot-be-hit nullify does). Nothing when there is no battle, or none of the target's owner's units is
 *                attacked. The attack arrow and the field's "attacked" highlight are not redrawn. */

#define RD_ACTION 903
#define RD_KIND_GUARD 4
#define RD_BATTLE(g)      ((g) + 0x6B0 + 0x60)
#define RD_ATK_COUNT(b)   (*(int32_t *)((b) + 0xBD4))
#define RD_ATK_DATA(b)    (*(uint8_t **)((b) + 0xBE0))
#define RD_ST_COUNT(c)    (*(int32_t *)((uint8_t *)(c) + 0x74))
#define RD_ST_CAP(c)      (*(int32_t *)((uint8_t *)(c) + 0x78))
#define RD_ST_DATA(c)     (*(uint8_t **)((uint8_t *)(c) + 0x80))

static int g_rd_logs;

/* Moves the Guard additionals of `from` to `to`; returns how many (-1 when `to` had no room for one). */
static int rd_move_guards(uint8_t *from, uint8_t *to)
{
    int k, moved = 0, n = RD_ST_COUNT(from);
    uint8_t *e = RD_ST_DATA(from);
    for (k = 0; e && k < n && k < 0x200; k++, e += STATUS_SIZE) {
        if (*(int32_t *)(e + 0x1C) != RD_KIND_GUARD) continue;
        if (!RD_ST_DATA(to) || RD_ST_COUNT(to) >= RD_ST_CAP(to)) return -1;
        memcpy(RD_ST_DATA(to) + (size_t)RD_ST_COUNT(to) * STATUS_SIZE, e, STATUS_SIZE);
        RD_ST_COUNT(to)++;
        *(int32_t *)(e + 0x1C) = 0;
        moved++;
    }
    return moved;
}

/* action 903 from eff_hook; returns 1 when the attack was redirected */
static int redirect_effect(uint8_t *targets)
{
    int done = 0;
    GUARDED("action 903", {
        uint8_t *g = game();
        int nt = targets ? *(int32_t *)(targets + 0xC) : 0;
        void **d = targets ? *(void ***)(targets + 0x18) : NULL;
        uint8_t *to = nt > 0 && d ? (uint8_t *)d[0] : NULL;
        uint8_t *b = g ? RD_BATTLE(g) : NULL;
        int n = b ? RD_ATK_COUNT(b) : 0, i, idx = -1, already = -1, moved = 0, full = 0;
        uint8_t *data = b ? RD_ATK_DATA(b) : NULL;
        if (!to || !b || n <= 0 || n > 16 || !data) {
            elog("redirect: no battle or no unit chosen (action 903 did nothing)");
        } else {
            uint16_t side = FC_PLAYER(to);
            for (i = 0; i < n; i++) {
                uint8_t *live = (uint8_t *)LIVE(data + (size_t)i * REC_SIZE);
                if (!live || FC_PLAYER(live) != side) continue;
                if (live == to) already = i;
                if (idx < 0 || CARD_ZONE(live) == 1) idx = i;
            }
            if (idx < 0) {
                elog("redirect: none of player %u's units is being attacked (action 903 did nothing)", side);
            } else {
                for (i = 0; i < n; i++) {
                    uint8_t *live = (uint8_t *)LIVE(data + (size_t)i * REC_SIZE);
                    int m;
                    if (!live || live == to || FC_PLAYER(live) != side) continue;
                    m = rd_move_guards(live, to);
                    if (m < 0) full = 1; else moved += m;
                }
                if (already < 0) rec_init(data + (size_t)idx * REC_SIZE, to);
                if (g_rd_logs++ < 40)
                    elog("redirect: card %u is now the unit being attacked (entry %d of %d%s), %d guard shield(s) moved%s",
                         FC_ID(to), idx, n, already >= 0 ? ", it was already attacked" : "", moved,
                         full ? ", its status list was FULL for some" : "");
                done = 1;
            }
        }
    })
    return done;
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static uint8_t t_rd_vc[0x100], t_rd_rg[0x100], t_rd_other[0x100];
static uint8_t t_rd_vc_st[4 * STATUS_SIZE], t_rd_rg_st[4 * STATUS_SIZE];
static void *t_rd_rec_init(uint8_t *dst, void *live)
{
    memset(dst, 0, 0x40);
    LIVE(dst) = live;
    return dst;
}

static void self_test_redirect(void)
{
    static uint8_t g[0x2000], recs[2 * REC_SIZE], tl[0x20];
    static void *dt[1];
    RecInitFn ri0 = rec_init;
    uint8_t *tg0 = g_test_game, *b = RD_BATTLE(g);
    elog("redirect self test");
    memset(g, 0, sizeof g); memset(recs, 0, sizeof recs);
    memset(t_rd_vc, 0, sizeof t_rd_vc); memset(t_rd_rg, 0, sizeof t_rd_rg); memset(t_rd_other, 0, sizeof t_rd_other);
    memset(t_rd_vc_st, 0, sizeof t_rd_vc_st); memset(t_rd_rg_st, 0, sizeof t_rd_rg_st);
    g_test_game = g; rec_init = t_rd_rec_init;
    FC_PLAYER(t_rd_vc) = 1; CARD_ZONE(t_rd_vc) = 1; FC_PLAYER(t_rd_rg) = 1; CARD_ZONE(t_rd_rg) = 3;
    FC_PLAYER(t_rd_other) = 0;
    RD_ST_DATA(t_rd_vc) = t_rd_vc_st; RD_ST_COUNT(t_rd_vc) = 3; RD_ST_CAP(t_rd_vc) = 4;
    *(int32_t *)(t_rd_vc_st + 0x1C) = 1;                                  /* a Power additional stays */
    *(int32_t *)(t_rd_vc_st + STATUS_SIZE + 0x1C) = RD_KIND_GUARD;        /* two guardians' shields */
    *(void **)(t_rd_vc_st + STATUS_SIZE) = t_rd_other;
    *(int32_t *)(t_rd_vc_st + 2 * STATUS_SIZE + 0x1C) = RD_KIND_GUARD;
    RD_ST_DATA(t_rd_rg) = t_rd_rg_st; RD_ST_COUNT(t_rd_rg) = 1; RD_ST_CAP(t_rd_rg) = 4;
    *(int32_t *)(t_rd_rg_st + 0x1C) = 1;
    dt[0] = t_rd_rg; *(int32_t *)(tl + 0xC) = 1; *(void ***)(tl + 0x18) = dt;
    CHECK(redirect_effect(tl) == 0, "903: no battle -> nothing");
    LIVE(recs) = t_rd_vc; RD_ATK_DATA(b) = recs; RD_ATK_COUNT(b) = 1;
    CHECK(redirect_effect(tl) == 1 && LIVE(recs) == t_rd_rg, "903: the attacked record is now the chosen rear-guard");
    CHECK(RD_ST_COUNT(t_rd_rg) == 3 && *(int32_t *)(t_rd_rg_st + STATUS_SIZE + 0x1C) == RD_KIND_GUARD &&
          *(void **)(t_rd_rg_st + STATUS_SIZE) == t_rd_other && *(int32_t *)(t_rd_rg_st + 2 * STATUS_SIZE + 0x1C) == RD_KIND_GUARD,
          "903: both Guard additionals copied to it (granter kept)");
    CHECK(*(int32_t *)(t_rd_vc_st + STATUS_SIZE + 0x1C) == 0 && *(int32_t *)(t_rd_vc_st + 2 * STATUS_SIZE + 0x1C) == 0 &&
          *(int32_t *)(t_rd_vc_st + 0x1C) == 1, "903: the vanguard's Guard additionals add nothing now, its Power stays");
    LIVE(recs) = t_rd_other;
    CHECK(redirect_effect(tl) == 0 && LIVE(recs) == t_rd_other, "903: the other player's unit is attacked -> nothing");
    rec_init = ri0; g_test_game = tg0;
}
