/* ---- "that unit" for abilities on event 242, a locked card is unlocked (v10.6.52, BT13/007 Chaos Breaker Dragon, BT13/081 Palladium) ----------
 * The unlock act (0x1400eaf6a) fires event 242 from its card list, then clears the lock (state 2, 0x140119800). The abilities resolve after the act, and
 * target zone 0x2e0000 finds nothing for them then: both cards paid their cost and no unit changed (log, 2026-11-02, select and direct target alike).
 * So the trigger marker 0x101 path notes the live unit here for each card whose ability matched, and a retire (15) or lock (242) with target 0x2e0000
 * gets that unit in its target list: oldest first per card name, as a second activation means a second unlocked unit. Only for the same turn. */
#define UNLOCK_MAX 16
static struct { uint32_t source, turn, ver, zone, id; void *unit; } g_unlocked[UNLOCK_MAX];
static int g_unlocked_n;
static int g_unlock_remember_logs;                     /* v10.6.94 */

static void unlock_note(uint8_t *self, uint8_t *extra)
{
    uint8_t *g = game();
    void *unit = extra ? LIVE(extra) : NULL;
    if (!g || !unit || !self) return;
    if (g_unlocked_n && g_unlocked[0].turn != *(uint32_t *)(g + 0x33DC)) g_unlocked_n = 0;
    if (g_unlocked_n < UNLOCK_MAX) {
        g_unlocked[g_unlocked_n].source = *(uint32_t *)self & 0x7FFFFFFFu;
        g_unlocked[g_unlocked_n].turn = *(uint32_t *)(g + 0x33DC);
        g_unlocked[g_unlocked_n].ver = FC_VERSION(unit);
        g_unlocked[g_unlocked_n].zone = CARD_ZONE(unit);
        g_unlocked[g_unlocked_n].id = FC_ID(unit);
        g_unlocked[g_unlocked_n].unit = unit;
        g_unlocked_n++;
    }
}

static void unlock_fill_targets(uint8_t *eff, uint8_t *targets)
{
    uint8_t *g = game();
    void *src = current_source();
    uint32_t id = src ? FC_ID(src) : 0;
    int i, j, n;
    void **d;
    if (*(uint16_t *)(eff + 0x42) != 0x2E || !g || !targets) return;
    n = *(int32_t *)(targets + 0xC);
    d = *(void ***)(targets + 0x18);
    /* v10.6.94: action 174 (remember) on target 0x2e0000 = EVERY unit noted for this card's unlock that can still be reached
     * (on its circle, not locked again), so a select on the remembered cards (zone 0x3F) lets the player choose which one to
     * retire / lock again (BT13/007 Chaos Breaker, BT13/081 Palladium; user 2026-11-07: "ask the player what unit they want to
     * retire with cbd and relock with pall"). The entries stay: the chosen unit leaves its circle or is locked, so it drops out
     * by itself for the next activation. The list is effect_act_build's (0x1400ab600), capacity 184 (+0x10). */
    if (*(int16_t *)(eff + 0x68) == 174) {
        int cap = *(int32_t *)(targets + 0x10), k, before = n;
        if (!d) {
            elog("unlock remember: card %u: no target list", id);
            return;
        }
        for (i = 0; i < g_unlocked_n && n < cap; i++) {
            uint8_t *u = (uint8_t *)g_unlocked[i].unit;
            if (g_unlocked[i].source != id || g_unlocked[i].turn != *(uint32_t *)(g + 0x33DC)) continue;
            if (CARD_ZONE(u) != g_unlocked[i].zone || FC_ID(u) != g_unlocked[i].id) continue;   /* left its circle */
            if (*(uint32_t *)(u + 0x5C) & 0x400u) continue;                                      /* locked again */
            for (k = 0; k < n && d[k] != u; k++) ;
            if (k < n) continue;                                     /* noted twice (two copies of the card matched) */
            d[n++] = u;
        }
        *(int32_t *)(targets + 0xC) = n;
        if (n != before && g_unlock_remember_logs++ < 60)        /* other rows' 174 on 0x2e0000 stay quiet */
            elog("unlock remember: card %u: %d unit(s) to choose from (%d before, %d noted)", id, n, before, g_unlocked_n);
        return;
    }
    for (i = 0; i < g_unlocked_n; i++) {
        if (g_unlocked[i].source != id || g_unlocked[i].turn != *(uint32_t *)(g + 0x33DC)) continue;
        /* not the version: every lock and unlock raises it (log, 2026-11-02: 3 -> 4 on a unit that stayed) */
        if (CARD_ZONE(g_unlocked[i].unit) != g_unlocked[i].zone || FC_ID(g_unlocked[i].unit) != g_unlocked[i].id) {
            elog("unlock target: card %u: unit %u has left its circle (zone %u, was %u; version %u, was %u)", id, FC_ID(g_unlocked[i].unit),
                 CARD_ZONE(g_unlocked[i].unit), g_unlocked[i].zone, FC_VERSION(g_unlocked[i].unit), g_unlocked[i].ver);
            continue;
        }
        /* v10.6.54: another ability on the same unlock locked it again (Palladium before Chaos Breaker): a locked card is out of reach, this
           effect does nothing to it. Bit 10 of +0x5C, as 0x1401189e0 reads it. v10.6.68: the entry is dropped and the next unit is tried, so a
           re-locked unit no longer uses up an activation meant for another one (condition 1062 keeps the ability from being offered for it). */
        if (*(uint32_t *)((uint8_t *)g_unlocked[i].unit + 0x5C) & 0x400u) {
            elog("unlock target: card %u, action %d: unit %u is locked again, skipped", id, *(int16_t *)(eff + 0x68), FC_ID(g_unlocked[i].unit));
            for (j = i + 1; j < g_unlocked_n; j++) g_unlocked[j - 1] = g_unlocked[j];
            g_unlocked_n--;
            i--;
            continue;
        }
        if (!d) {
            elog("unlock target: card %u: no target list (%d targets)", id, n);
            return;
        }
        elog("unlock target: card %u, action %d, unit %u (%d targets before, zone %u, version %u, was %u, flags %08x)", id, *(int16_t *)(eff + 0x68),
             FC_ID(g_unlocked[i].unit), n, CARD_ZONE(g_unlocked[i].unit), FC_VERSION(g_unlocked[i].unit), g_unlocked[i].ver,
             *(uint32_t *)((uint8_t *)g_unlocked[i].unit + 0x5C));
        d[0] = g_unlocked[i].unit;
        *(int32_t *)(targets + 0xC) = 1;
        for (j = i + 1; j < g_unlocked_n; j++) g_unlocked[j - 1] = g_unlocked[j];
        g_unlocked_n--;
        return;
    }
    elog("unlock target: card %u: nothing noted (%d targets, %d noted)", id, n, g_unlocked_n);
}

/* v10.6.68, condition 1062: a unit noted for this card's unlock ability can still be reached (BT13/007 Chaos Breaker, BT13/081 Palladium, user
 * 2026-11-05: after Palladium locked the unit again, Chaos Breaker still asked for its cost). Used as a step-0 condition, so it is read when the
 * ability is checked at the event, before the unlock flips the card: then the unit's version is still the noted one and it counts. After the flip
 * it counts only while it is on the same circle and not locked (bit 10 of +0x5C; every lock and unlock raises the version). */
static int g_unlock_cond_logs;
/* their v10.6.81 merge fix: the notes hold live card pointers, so a new fight starts with none (engine_fight_reset) */
static void unlock_fight_reset(void) { g_unlocked_n = 0; g_unlock_remember_logs = 0; g_unlock_cond_logs = 0; }
static uint8_t unlock_condition(void *ctx)
{
    uint8_t r = 0;
    GUARDED("condition 1062", {
        uint8_t *g = game();
        uint32_t id = ctx ? *(uint32_t *)ctx & 0x7FFFFFFFu : 0;
        int i, n = 0;
        for (i = 0; g && id && i < g_unlocked_n && !r; i++) {
            uint8_t *u = (uint8_t *)g_unlocked[i].unit;
            if (g_unlocked[i].source != id || g_unlocked[i].turn != *(uint32_t *)(g + 0x33DC)) continue;
            n++;
            if (CARD_ZONE(u) != g_unlocked[i].zone || FC_ID(u) != g_unlocked[i].id) continue;
            r = (uint8_t)(FC_VERSION(u) == g_unlocked[i].ver || !(*(uint32_t *)(u + 0x5C) & 0x400u));
        }
        if (g_unlock_cond_logs++ < 40) elog("condition 1062 for card %u: %d noted unit(s) -> %u", id, n, r);
    })
    return r;
}

/* ---- self test (v10.6.94: action 174 remembers every reachable noted unit) ------------------------------------------- */
static void t_ut_note(int k, uint32_t source, uint32_t turn, uint32_t zone, uint32_t id, void *unit)
{
    g_unlocked[k].source = source; g_unlocked[k].turn = turn; g_unlocked[k].ver = 0;
    g_unlocked[k].zone = zone; g_unlocked[k].id = id; g_unlocked[k].unit = unit;
}

static void self_test_unlocktarget(void)
{
    static uint8_t g[0x4000], src[0x80], u1[0x80], u2[0x80], u3[0x80], eff[0x80], targets[0x20];
    static void *data[8];
    uint8_t *tg0 = g_test_game;
    int n0 = g_unlocked_n;
    elog("self test: unlock remember (unlocktarget.c)");
    memset(g, 0, sizeof g); memset(src, 0, sizeof src); memset(eff, 0, sizeof eff); memset(targets, 0, sizeof targets);
    memset(u1, 0, sizeof u1); memset(u2, 0, sizeof u2); memset(u3, 0, sizeof u3); memset(data, 0, sizeof data);
    g_test_game = g;
    *(uint32_t *)(g + 0x33DC) = 9;                                   /* turn */
    *(void **)(EFFECT_SRC(g) + 0xD0) = src;                          /* the resolving ability's card */
    *(uint32_t *)(src + 0x18) = 14837;
    *(uint32_t *)(u1 + 0x18) = 501; CARD_ZONE(u1) = 3;
    *(uint32_t *)(u2 + 0x18) = 502; CARD_ZONE(u2) = 4;
    *(uint32_t *)(u3 + 0x18) = 503; CARD_ZONE(u3) = 5;
    g_unlocked_n = 0;
    unlock_note(src, NULL);                                          /* no unit: nothing noted */
    CHECK(g_unlocked_n == 0, "unlock note: no unlocked unit -> nothing noted");
    t_ut_note(0, 14837, 9, 3, 501, u1);
    t_ut_note(1, 14837, 9, 4, 502, u2);
    t_ut_note(2, 14837, 9, 3, 501, u1);                             /* a second copy of the card noted u1 too */
    t_ut_note(3, 14911, 9, 5, 503, u3);                             /* another card's note */
    t_ut_note(4, 14837, 8, 5, 503, u3);                             /* last turn's */
    g_unlocked_n = 5;
    *(uint16_t *)(eff + 0x42) = 0x2E; *(int16_t *)(eff + 0x68) = 174;
    *(int32_t *)(targets + 0x10) = 8; *(void ***)(targets + 0x18) = data;
    unlock_fill_targets(eff, targets);
    CHECK(*(int32_t *)(targets + 0xC) == 2 && data[0] == u1 && data[1] == u2 && g_unlocked_n == 5,
          "action 174 on 0x2e0000: this card's two reachable units, once each, the notes kept");
    *(uint32_t *)(u2 + 0x5C) = 0x400u;                               /* u2 locked again (Palladium) */
    *(int32_t *)(targets + 0xC) = 0; memset(data, 0, sizeof data);
    unlock_fill_targets(eff, targets);
    CHECK(*(int32_t *)(targets + 0xC) == 1 && data[0] == u1, "action 174: a unit locked again is left out");
    CARD_ZONE(u1) = 11;                                              /* u1 retired (drop) */
    *(int32_t *)(targets + 0xC) = 0; memset(data, 0, sizeof data);
    unlock_fill_targets(eff, targets);
    CHECK(*(int32_t *)(targets + 0xC) == 0, "action 174: a unit that left its circle is left out");
    *(int32_t *)(targets + 0x10) = 1; CARD_ZONE(u1) = 3; *(uint32_t *)(u2 + 0x5C) = 0;
    *(int32_t *)(targets + 0xC) = 0; memset(data, 0, sizeof data);
    unlock_fill_targets(eff, targets);
    CHECK(*(int32_t *)(targets + 0xC) == 1 && data[0] == u1, "action 174: never more than the list's capacity");
    *(int16_t *)(eff + 0x68) = 15; *(int32_t *)(targets + 0x10) = 8;
    *(int32_t *)(targets + 0xC) = 0; memset(data, 0, sizeof data);
    unlock_fill_targets(eff, targets);
    CHECK(*(int32_t *)(targets + 0xC) == 1 && data[0] == u1 && g_unlocked_n == 4,
          "action 15 on 0x2e0000 (older rows): the oldest unit, its note used up");
    g_unlocked_n = n0; g_test_game = tg0;
}
