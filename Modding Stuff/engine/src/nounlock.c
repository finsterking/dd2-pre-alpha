/* ---- v10.6.78: "your opponent's locked cards cannot be unlocked during their next end phase" (nounlock.c, ours) -------------
 * #included from vgdd2_engine.c after lord.c (uses game, TURN_NO, TURN_PLAYER, PHASE, OWNER, LIVE, FC_ID, REC_SIZE, ACT_COUNT,
 * ACT_CARDS, ACT_FLAGS, hook, GUARDED, CHECK, elog).
 *
 * BT15/000 Star-vader, "Omega" Glendios #1: [ACT](VC) LB4 [CB1 & discard a card with Я] All your opponent's locked cards cannot
 * be unlocked during his or her next end phase. Text only until 10.6.78 (user 2026-11-06: "isn't working").
 *   action 900   the effect: the effect's player's opponent keeps their locked cards in their next end phase. Noted as
 *                (player, turn number of that end phase): the opponent's current turn if it is theirs, else the next one.
 *   unlock act   FightActUnlock's update (vtable slot 38, 0x1400eae30): the end-of-turn unlock is an unlock act that is not
 *                by an ability (ACT_FLAGS bit 7 clear) in the end phase (6). Before the game's code runs, the noted player's
 *                records are taken out of its card list (+0x14C count, +0x158 records of REC_SIZE), so no event 242 fires
 *                for them and they stay locked; the others unlock as usual. Locks by abilities and other unlocks untouched. */

#define NOUNLOCK_ACTION 900
#define NOUNLOCK_END_PHASE 6

typedef uint64_t (*UnlockActFn)(uint8_t *act);
static UnlockActFn unlock_act_orig;
static int32_t g_nounlock_turn[2] = {-1, -1};   /* turn number whose end phase keeps that player's locked cards */
static int g_nounlock_logs;

/* action 900 from eff_hook: `player` = the effect's player (eff_hook's second argument) */
static void nounlock_effect(uint16_t player)
{
    GUARDED("action 900", {
        uint8_t *g = game();
        uint16_t opp = (uint16_t)((player & 1) ^ 1);
        if (g) {
            int32_t t = TURN_NO(g);
            g_nounlock_turn[opp] = TURN_PLAYER(g) == opp ? t : t + 1;
            elog("no unlock: player %u's locked cards stay locked in the end phase of turn %d (action 900, now turn %d)",
                 opp, g_nounlock_turn[opp], t);
        }
    })
}

/* Takes the noted player's records out of an end-phase unlock act; returns how many. */
static int nounlock_filter(uint8_t *act, int32_t turn, int32_t phase)
{
    int i, kept = 0, n, removed;
    uint8_t *recs;
    if (!act || phase != NOUNLOCK_END_PHASE || (ACT_FLAGS(act) & 0x80)) return 0;
    n = ACT_COUNT(act);
    recs = ACT_CARDS(act);
    if (n <= 0 || !recs) return 0;
    for (i = 0; i < n; i++) {
        uint8_t *r = recs + (size_t)i * REC_SIZE;
        uint16_t p = OWNER(r) & 1;
        if (g_nounlock_turn[p] == turn || bt17_card_stays_locked((uint8_t *)LIVE(r), turn)) continue;   /* stays locked (v10.6.127: or a chosen card, action 906) */
        if (kept != i) memmove(recs + (size_t)kept * REC_SIZE, r, REC_SIZE);
        kept++;
    }
    removed = n - kept;
    ACT_COUNT(act) = kept;
    return removed;
}

static uint64_t unlock_act_hook(uint8_t *act)
{
    GUARDED("no unlock", {
        uint8_t *g = game();
        if (g) {
            int removed = nounlock_filter(act, TURN_NO(g), PHASE(g));
            if (removed && g_nounlock_logs++ < 40)
                elog("no unlock: %d locked card(s) kept locked in turn %d's end phase (Omega Glendios)", removed, TURN_NO(g));
        }
    })
    return unlock_act_orig(act);
}

static void nounlock_fight_reset(void)
{
    g_nounlock_turn[0] = g_nounlock_turn[1] = -1;
}

static void install_nounlock(void)
{
    static const uint8_t unlock_bytes[] = {0x40, 0x55, 0x53, 0x41, 0x57, 0x48, 0x8d, 0x6c, 0x24, 0xb9,
                                           0x48, 0x81, 0xec, 0xd0, 0x00, 0x00, 0x00};   /* 0x1400eae30 */
    unlock_act_orig = (UnlockActFn)hook("unlock act (no unlock)", RVA(0x1400eae30), unlock_bytes, sizeof unlock_bytes,
                                        (void *)unlock_act_hook);
    elog("v10.6.78 no unlock: action 900 + the end-phase unlock act %s", unlock_act_orig ? "hooked" : "NOT hooked");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static void self_test_nounlock(void)
{
    static uint8_t act[0x200], recs[3 * REC_SIZE];
    elog("no unlock self test");
    memset(act, 0, sizeof act); memset(recs, 0, sizeof recs);
    OWNER(recs) = 1; OWNER(recs + REC_SIZE) = 0; OWNER(recs + 2 * REC_SIZE) = 1;
    *(uint32_t *)(recs + REC_SIZE + 0x40) = 0xAB;                 /* a marker on player 0's record */
    ACT_COUNT(act) = 3; ACT_CARDS(act) = recs;
    nounlock_fight_reset();
    CHECK(nounlock_filter(act, 9, NOUNLOCK_END_PHASE) == 0 && ACT_COUNT(act) == 3, "nothing noted: every card unlocks");
    g_nounlock_turn[1] = 9;
    CHECK(nounlock_filter(act, 9, 4) == 0, "not the end phase: untouched");
    ACT_FLAGS(act) = 0x80;
    CHECK(nounlock_filter(act, 9, NOUNLOCK_END_PHASE) == 0, "an unlock by an ability: untouched");
    ACT_FLAGS(act) = 0;
    CHECK(nounlock_filter(act, 8, NOUNLOCK_END_PHASE) == 0, "another turn's end phase: untouched");
    CHECK(nounlock_filter(act, 9, NOUNLOCK_END_PHASE) == 2 && ACT_COUNT(act) == 1 && OWNER(recs) == 0 &&
          *(uint32_t *)(recs + 0x40) == 0xAB, "noted player's two cards stay locked, player 0's card unlocks (moved to the front)");
    nounlock_fight_reset();
}
