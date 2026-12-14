/* ---- v10.6.143: "choose a card on your circles" may take a locked card (lockpick.c, ours) ---------------------------
 * #included from vgdd2_engine.c after dzbt12_e1.c (uses RVA, GUARDED, CHECK, elog).
 *
 * DZ-BT11/EX29 Magic That Removes Rust From Bronze Statues (Frieren collab set order): "When this card is put in the order
 * zone, choose a card on your circles, turn it face up, and {STAND} it." A locked card is a card on your circles, and
 * turning it face up unlocks it (CR 7.31.3). The row chose only units (zone 0x10001), so a locked card could not be
 * picked (user 2026-11-17: "must be able to be used for unlocking").
 *
 * The game's query has ONE locked-card flag, q+0x633, written 1 by zone lows 0x64 / 0x65 / 0x66 (your / opponent's /
 * both players' locked cards: zone_low_qualifiers 0x1400b7d4d / 0x1400b7d65 / 0x1400b7d76; the only other writer is the
 * stack query of sub_1400bd000, also 1; the two movups at 0x14011e0a6 / 0x14011e2f1 copy whole queries). It is read in
 * two places:
 *   query_zone_match  0x14011bfd9  card in a lock circle (record_in_zone 4) and flag == 0 -> refused
 *   query_flag_checks 0x14011e287  flag != 0 -> the card must be locked (sub_1401189e0: card +0x5C bit 0x400)
 * So a query takes either units or locked cards, never both.
 *   zone low 0xED  flag = 2: locked cards are let through AND not required. The second test is patched from
 *                  "cmp byte [r13+0x633], 0 ; je skip" to "cmp byte [r13+0x633], 1 ; jne skip" (bytes 0x14011e28e
 *                  00 -> 01 and 0x14011e28f 74 -> 75): 0 and 1 behave exactly as before, 2 skips the "must be locked"
 *                  test while the first test (flag != 0) already lets locked cards in. Set from zonehigh_hook:
 *                  zone_high_resolve runs before zone_low_qualifiers in the selector build 0x1400b9740, and the latter's
 *                  default case (0xED is past the game's 2..0xA4) leaves the flag alone. Without the patch (unexpected
 *                  bytes) 0xED does nothing, i.e. units only, as the row did before.
 * The row then runs the game's own unlock (action 247 on the chosen list 0x1b0000: FightActUnlock state 0 drops every
 * card that is not locked, state 2 turns the rest face up and stands them, events 242 / 233 as for any unlock by an
 * ability) and stand (action 17 on 0x1b0000, for a unit that was face up). */

#define LP_ZONE_LOW 0xED
#define LP_PATCH_AT 0x14011e287
#define LP_FLAG 0x633

static int g_lp_patched;
static int g_lp_logs;

static void lockpick_fight_reset(void) { g_lp_logs = 0; }

/* zone low 0xED from zonehigh_hook: q = the card query being built */
static void lockpick_zone_low(uint8_t *q)
{
    if (!g_lp_patched) return;                      /* no patch: flag 2 would mean "locked only"; stay units only */
    q[LP_FLAG] = 2;
    if (g_lp_logs++ < 20) elog("zone low 0xED: locked cards allowed (query flag +0x633 = 2)");
}

static int lp_patch(uint8_t *at, const uint8_t *old, const uint8_t *nw, size_t n)
{
    DWORD prot;
    if (memcmp(at, old, n) != 0) return 0;
    if (!VirtualProtect(at, n, PAGE_EXECUTE_READWRITE, &prot)) return 0;
    memcpy(at, nw, n);
    VirtualProtect(at, n, prot, &prot);
    FlushInstructionCache(GetCurrentProcess(), at, n);
    return 1;
}

static void install_lockpick(void)
{
    /* cmp byte ptr [r13+0x633], 0 ; je +0x10   ->   cmp byte ptr [r13+0x633], 1 ; jne +0x10 */
    static const uint8_t old_b[] = {0x41, 0x80, 0xBD, 0x33, 0x06, 0x00, 0x00, 0x00, 0x74, 0x10};
    static const uint8_t new_b[] = {0x41, 0x80, 0xBD, 0x33, 0x06, 0x00, 0x00, 0x01, 0x75, 0x10};
    g_lp_patched = lp_patch(RVA(LP_PATCH_AT), old_b, new_b, sizeof old_b);
    if (!g_lp_patched && memcmp(RVA(LP_PATCH_AT), new_b, sizeof new_b) == 0) g_lp_patched = 1;   /* already applied */
    elog("v10.6.143 lock pick: zone low 0xED (cards on circles, locked ones included) %s",
         g_lp_patched ? "on" : "OFF (unexpected bytes at 0x14011e287)");
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static void self_test_lockpick(void)
{
    static uint8_t q[0x700];
    static const uint8_t new_b[] = {0x41, 0x80, 0xBD, 0x33, 0x06, 0x00, 0x00, 0x01, 0x75, 0x10};
    int was = g_lp_patched;
    elog("self test: zone low 0xED, locked cards allowed (lockpick.c)");
    CHECK(g_lp_patched && memcmp(RVA(LP_PATCH_AT), new_b, sizeof new_b) == 0,
          "query_flag_checks 0x14011e287: \"must be locked\" only when the flag is 1 (cmp 1 / jne)");
    CHECK(RVA(0x14011bfd9)[0] == 0x41 && RVA(0x14011bfd9)[1] == 0x38 && RVA(0x14011bfd9)[2] == 0x9E &&
          *(uint32_t *)(RVA(0x14011bfd9) + 3) == LP_FLAG,
          "query_zone_match 0x14011bfd9 still refuses locked cards only when the flag is 0 (cmp [r14+0x633], bl)");
    memset(q, 0, sizeof q);
    lockpick_zone_low(q);
    CHECK(q[LP_FLAG] == 2, "zone low 0xED: query flag +0x633 = 2 (locked or not)");
    memset(q, 0, sizeof q);
    g_lp_patched = 0;
    lockpick_zone_low(q);
    CHECK(q[LP_FLAG] == 0, "zone low 0xED without the patch: flag untouched (units only, never locked only)");
    g_lp_patched = was;
    lockpick_fight_reset();
}
