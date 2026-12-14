/* ---- v10.6.71 diagnostic: "cannot intercept" on a chosen unit (action 71 -> status 0x27) ------------------------------------
 * User 2026-11-05: Desert Gunner, Raien (retail BT06/039#0: choose an opponent's rear-guard, action 71 target 0x1b0000 duration 1)
 * chose a unit that could still intercept. The game's intercept checks (0x14011867f.., 0x140119304..) refuse a card with an active
 * status 0x27 (0x140112a30(card + 0x68, 0x27, NULL, 1)), and the row is right, so this logs where it goes wrong:
 *  - every action 71 effect (eff_hook): source card, targets (id, zone, status 0x27 before), duration; the targets are remembered;
 *  - every placement on GC (DZ-BT11 E2's hook on 0x140315fd0, which also sees intercepts): each card's id, zone, intercept flag
 *    (+0x5C bit 0x100) and status 0x27, then the status of every unit action 71 chose this turn.
 * Log lines start "intercept:" in vgdd2_engine.log, 80 at most per fight. No game behaviour changes. */
#define ICEPT_MAX 8
static struct { void *unit; uint32_t id, source; int32_t turn; } g_icept[ICEPT_MAX];
static int g_icept_n, g_icept_logs;

static int icept_status(uint8_t *card)
{
    return card && status_has ? (int)status_has(card + 0x68, 0x27, NULL, 1) : -1;
}

static void icept_reset(void)                   /* engine_fight_reset */
{
    memset(g_icept, 0, sizeof g_icept);
    g_icept_n = 0;
    g_icept_logs = 0;
}

static void icept_effect(uint8_t *eff, uint8_t *targets)
{
    uint8_t *g = game();
    void *src = current_source();
    int i, n = targets ? *(int32_t *)(targets + 0xC) : 0;
    void **d = targets ? *(void ***)(targets + 0x18) : NULL;
    if (g_icept_logs++ >= 80) return;
    elog("intercept: action 71 by card %u, target zone %#x, duration %d, %d target(s), turn %d", src ? FC_ID(src) : 0,
         *(uint32_t *)(eff + 0x40), *(int32_t *)(eff + 0x7C), n, g ? TURN_NO(g) : -1);
    for (i = 0; d && i < n && i < 8; i++) {
        uint8_t *u = (uint8_t *)d[i];
        if (!u) continue;
        elog("intercept:   target unit %u, zone %u, flags %08x, status 0x27 before: %d", FC_ID(u), CARD_ZONE(u),
             *(uint32_t *)(u + 0x5C), icept_status(u));
        if (g_icept_n < ICEPT_MAX) {
            g_icept[g_icept_n].unit = u;
            g_icept[g_icept_n].id = FC_ID(u);
            g_icept[g_icept_n].source = src ? FC_ID(src) : 0;
            g_icept[g_icept_n].turn = g ? TURN_NO(g) : -1;
            g_icept_n++;
        }
    }
}

static void icept_placed(uint8_t *list, uint8_t flag)
{
    uint8_t *g = game();
    int i, n = list ? *(int32_t *)(list + 0xC) : 0;
    if (g_icept_logs++ >= 80) return;
    elog("intercept: %d card(s) put on GC (by ability %u), turn %d", n, flag, g ? TURN_NO(g) : -1);
    for (i = 0; i < n && i < 8; i++) {
        uint8_t *rec = *(uint8_t **)(list + 0x18) + (size_t)i * REC_SIZE;
        uint8_t *u = (uint8_t *)LIVE(rec);
        if (!u) continue;
        elog("intercept:   GC card %u, zone %u, intercepted %d, status 0x27 %d", FC_ID(u), CARD_ZONE(u),
             (*(uint32_t *)(u + 0x5C) & INTERCEPTED_FLAG) != 0, icept_status(u));
    }
    for (i = 0; i < g_icept_n; i++) {
        uint8_t *u = (uint8_t *)g_icept[i].unit;
        if (g && g_icept[i].turn != TURN_NO(g)) continue;
        elog("intercept:   chosen by card %u on turn %d: unit %u now id %u, zone %u, status 0x27 %d", g_icept[i].source,
             g_icept[i].turn, g_icept[i].id, FC_ID(u), CARD_ZONE(u), icept_status(u));
    }
}
