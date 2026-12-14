/* ---- v10.6.120: a D-Legion vanguard has BOTH names for "the same / a different card name as your vanguard" ---------
 * #included from vgdd2_engine.c after approxfix.c (uses mid_hook, Regs, RVA, GUARDED, CHECK, elog, vanguard_record, LIVE,
 * dl_mate_of (D-Legion), ns_same_name / NsSameNameFn (namesel.c), t_ns_same / t_ns_* (namesel.c self test)).
 *
 * User 2026-11-15: DZ-BT12/023 Threatening Brawler, Kohmei #1 "choose up to one card with the same card name as your
 * vanguard" could only take the leader (Brawler, Big Bang Knuckle Dragon) while D-Legioned, never the mate (Big Bang
 * Slash Dragon): "when legioned your vanguard is considered as having 2 names, so anything asking for the vanguard name
 * gets 2 name options" (CR 6.4.3.2: the Legion Leader and the Legion Mate are both vanguards).
 *
 * The game's zone-low qualifiers (zone_low_qualifiers 0x1400b5f50, called by build_card_query for selects / conditions /
 * effect targets and by cost_req_extra 0x1402ded80 and sub_14030f7b0 for costs) build the name criteria from
 * vanguard_of(fighter) = the leader only:
 *   0x2E "the same name as your vanguard"      0x1400b64ea: query_add_same_name(q, vg, 1, 2)  (each name, joined OR)
 *   0x46 "a different name from your vanguard" 0x1400b66d4: query_add_same_name(q, vg, 3, 0)  (each name, joined AND)
 * Two mid hooks (the arguments' movs before each call: 18 / 15 bytes, position independent) add the attached D-Legion
 * mate's names first with the SAME mode / join through query_add_same_name_live 0x1400bf740 (namesel.c's ns_same_name),
 * so the chain reads "mate OR leader (OR ...)" for 0x2E and "not mate AND not leader (AND ...)" for 0x46. No D-Legion
 * (no attached mate: dl_mate_of) = nothing added, the game's criteria exactly as before. r14 = the query's player
 * (movsx r14, cx at the top), rdi = the query, rax = vanguard_of's result (left alone).
 * Cards: Kohmei DZ-BT12/023 (+ FR04 / SR08); every real 0x2E / 0x46 row (Desire Devil Yaada D-BT04/083, Miroslava
 * D-BT07/004, Araserith D-BT07/013, Bellnoir DZ-BT11/035 cost, Scarlet Flamme D-PR/1214 ...) follows the same rule. The
 * contributor's unwired zone low 0xE0 (approxfix.c, same idea per row) stays unused. */

#define LN_SITE_SAME 0x1400b64ea
#define LN_SITE_DIFF 0x1400b66d4

static uint8_t *ln_vg_live_real(uint16_t player)
{
    uint8_t *rec = vanguard_record(player);
    return rec ? (uint8_t *)LIVE(rec) : NULL;
}
static uint8_t *(*ln_vg_live)(uint16_t player) = ln_vg_live_real;
static uint8_t *(*ln_mate_of)(uint8_t *leader) = dl_mate_of;
static int g_ln_logs, g_ln_hooked;

static void legionname_fight_reset(void) { g_ln_logs = 0; }

/* add the D-Legion mate's names of `player`'s vanguard to query q with the game's mode / join; 1 = added */
static int legionname_add(int64_t player, uint8_t *q, int mode, int join)
{
    uint8_t *vg, *mate;
    if (player < 0 || player > 1 || !q || !ns_same_name) return 0;
    vg = ln_vg_live((uint16_t)player);
    mate = vg ? ln_mate_of(vg) : NULL;
    if (!mate) return 0;
    ns_same_name(q, mate, mode, join);
    if (g_ln_logs++ < 30)
        elog("v10.6.120 legion name: zone low 0x%X of player %d also names the D-Legion mate %u (leader %u)",
             mode == 1 ? 0x2E : 0x46, (int)player, FC_ID(mate), FC_ID(vg));
    return 1;
}

static void ln_same_cb(Regs *r) { GUARDED("legion name 0x2E", legionname_add((int64_t)r->r14, (uint8_t *)r->rdi, 1, 2)); }
static void ln_diff_cb(Regs *r) { GUARDED("legion name 0x46", legionname_add((int64_t)r->r14, (uint8_t *)r->rdi, 3, 0)); }

static void install_legionname(void)
{
    /* mov r9d, 2 ; mov r8d, 1 ; mov rdx, rax ; mov rcx, rdi   (then call query_add_same_name 0x1400bf8f0) */
    static const uint8_t same[] = {0x41, 0xB9, 0x02, 0x00, 0x00, 0x00, 0x41, 0xB8, 0x01, 0x00, 0x00, 0x00,
                                   0x48, 0x8B, 0xD0, 0x48, 0x8B, 0xCF};
    /* xor r9d, r9d ; mov r8d, 3 ; mov rdx, rax ; mov rcx, rdi */
    static const uint8_t diff[] = {0x45, 0x33, 0xC9, 0x41, 0xB8, 0x03, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xD0, 0x48, 0x8B, 0xCF};
    g_ln_hooked = mid_hook("legion name 0x2E", RVA(LN_SITE_SAME), same, sizeof same, ln_same_cb);
    g_ln_hooked += mid_hook("legion name 0x46", RVA(LN_SITE_DIFF), diff, sizeof diff, ln_diff_cb);
    elog("v10.6.120 legion name: D-Legion mate's names for zone lows 0x2E / 0x46 (%d of 2 hooks)", g_ln_hooked);
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static uint8_t *t_ln_vg, *t_ln_mate;
static uint8_t *t_ln_vg_live(uint16_t player) { return player == 0 ? t_ln_vg : NULL; }
static uint8_t *t_ln_mate_of(uint8_t *leader) { return leader == t_ln_vg ? t_ln_mate : NULL; }

static void self_test_legionname(void)
{
    static uint8_t q[0x700], vg[0x40], mate[0x40];
    NsSameNameFn s0 = ns_same_name;
    Regs r;
    elog("self test: D-Legion mate names for zone lows 0x2E / 0x46 (legionname.c)");
    ln_vg_live = t_ln_vg_live; ln_mate_of = t_ln_mate_of; ns_same_name = t_ns_same;
    t_ln_vg = vg; t_ln_mate = mate; t_ns_n = 0;
    memset(&r, 0, sizeof r); r.r14 = 0; r.rdi = (uint64_t)q;
    ln_same_cb(&r);
    CHECK(t_ns_n == 1 && t_ns_card == mate && t_ns_a == 1 && t_ns_b == 2 && r.resume == 0,
          "0x2E: D-Legion -> the mate's names added with the game's 0x2E arguments (1, 2 = OR); the leader's stay the game's");
    t_ns_n = 0;
    ln_diff_cb(&r);
    CHECK(t_ns_n == 1 && t_ns_card == mate && t_ns_a == 3 && t_ns_b == 0 && r.resume == 0,
          "0x46: D-Legion -> the mate's names added with the game's 0x46 arguments (3, 0 = AND: different from both)");
    t_ln_mate = NULL; t_ns_n = 0;
    ln_same_cb(&r); ln_diff_cb(&r);
    CHECK(t_ns_n == 0, "0x2E / 0x46: no D-Legion -> nothing added (the game's leader name only)");
    t_ln_mate = mate; t_ln_vg = NULL;
    ln_same_cb(&r);
    CHECK(t_ns_n == 0, "0x2E: no vanguard -> nothing added");
    t_ln_vg = vg; r.r14 = 1;
    ln_same_cb(&r);
    CHECK(t_ns_n == 0, "0x2E: the other player's vanguard is asked (player in r14)");
    r.r14 = (uint64_t)(int64_t)-1; r.rdi = (uint64_t)q;
    ln_same_cb(&r);
    r.r14 = 0; r.rdi = 0;
    ln_same_cb(&r);
    CHECK(t_ns_n == 0, "0x2E: a player outside 0-1 or no query -> nothing added");
    ln_vg_live = ln_vg_live_real; ln_mate_of = dl_mate_of; ns_same_name = s0;
    legionname_fight_reset();
}
