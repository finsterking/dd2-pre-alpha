/* ---- v10.6.142: condition 1350 "look back": an AUTO's step-0 conditions are checked when it TRIGGERS ---------------
 * #included from vgdd2_engine.c after grantchoice.c.
 *
 * Report (user 2026-11-17): Solitary Knight, Gancelot DZ-BT12/012 (+ FFR12 18472 / SR25 18505)
 *   {CONT}: If you have a vanguard with only <<Royal Paladin>> for its clan, and your G zone has no cards, this card
 *   gets all of the following. - {AUTO}: When this card is discarded from hand during your turn, {COST}[put this card
 *   on the bottom of the deck], search your deck for ... "Blaster Blade" ...
 * Ride from the ride deck = discard first, then ride. Royal Paladin grade 0 -> Tranquilia: Gancelot HAS the ability when
 * it is discarded (vanguard still only Royal Paladin), so it triggers and resolves although the new vanguard is not
 * only Royal Paladin. Tranquilia -> Blaster Blade: it does NOT have the ability when discarded, so it never triggers,
 * although the new vanguard is only Royal Paladin. The game did the opposite in both cases.
 *
 * Why: the discard AUTO cannot be granted by the CONT (its cost moves its own card: the Driveout crash rule), so it is
 * an innate AUTO (row #1) with the CONT's two conditions in step 0. The game never looks at conditions when an AUTO
 * triggers: trigger_check_ability 0x140313a80 (fire_event -> event_core_walk -> trigger_check_card) only asks the
 * trigger loop (vf28 0x1400b04f0) and queues the wait; step 0's conditions are first read when the AUTO resolves
 * (ability_can_activate vf19 0x1400ac6d0 and activate_next_step 0x14031ae80, both through vf29), i.e. after the ride.
 *
 * Condition 1350 (step condition kind, as conditions[0] of STEP 0 of an AUTO; the real conditions follow it) means
 * "the other step-0 conditions are the 'this card has the ability' check of a CONT grant: test them when the ability
 * triggers, and not again when it resolves" (an ability that triggered resolves even if the card lost it since):
 *   - trigger time: tloop_hook (vgdd2_engine.c) calls lb_trigger_check after a match; it evaluates step 0 with the
 *     game's own condition_list_eval 0x1400aff90 (vf29; the trigger's card record as card_ref, no wait records, like
 *     the game's ACT path 0x14031af30). False = the AUTO does not trigger.
 *   - resolution: FightTableAbility vtable slot 29 (0x140802718) is wrapped; for a marked row and step 0 it answers
 *     "true" without evaluating (every caller: vf19 can-activate, activate_next_step, Fan.CanUse of the AI bridge).
 *   - 1350 itself is true (cond_hook), so the list still reads normally at trigger time.
 * Only step 0 and only conditions[0] count as the marker. Conditions that read the triggering card / the wait records
 * (zone 0x2e, a4 lists) cannot be used behind it (NULL there at trigger time). Costs and later steps are unchanged.
 * Rows: Gancelot #1 x3 (DZ-BT12/012, FFR12, SR25). */

#define LB_COND_KIND      1350
#define LB_TABLE_VTBL     0x140802630ull     /* fight::FightTableAbility vtable */
#define LB_SLOT           0x140802718ull     /* vtable slot 29 = condition_list_eval */
#define LB_LIST_FN        0x1400aff90ull     /* condition_list_eval(ability, card_ref, a3, a4, int step) */
#define LB_AB_ROW         0x48               /* ability object: copy of its row (+0 card id, +4 ability number) */
#define LB_AB_STEPS       0x124              /* = row +0xDC number of steps */
#define LB_AB_STEP0       0x128              /* = row +0xE0 step 0: +0 conditions count, entries 0x50 from +4 */
#define LB_COND_KIND_OFF  0x3C               /* condition entry: kind */
#define LB_LOG_MAX        300

typedef uint8_t (*LbListFn)(void *ab, void *ref, void *a3, void *a4, int step);

static LbListFn g_lb_list_orig;
static int g_lb_on;          /* slot wrapped: both halves active */
static int g_lb_checking;    /* inside a trigger-time evaluation */
static int g_lb_logs;
static long g_lb_triggered, g_lb_refused, g_lb_skipped;

/* 1 = this ability object is a table ability whose step `step` (0 only) starts with condition 1350 */
static int lb_marked(const uint8_t *ab, int step)
{
    if (!ab || step != 0) return 0;
    if (*(void *const *)ab != (void *)RVA(LB_TABLE_VTBL)) return 0;
    if (*(const int32_t *)(ab + LB_AB_STEPS) <= 0) return 0;
    if (*(const int32_t *)(ab + LB_AB_STEP0) <= 0) return 0;
    return *(const uint16_t *)(ab + LB_AB_STEP0 + 4 + LB_COND_KIND_OFF) == LB_COND_KIND;
}

static uint32_t lb_card(const uint8_t *ab) { return *(const uint32_t *)(ab + LB_AB_ROW) & 0x7FFFFFFFu; }
static int32_t lb_number(const uint8_t *ab) { return *(const int32_t *)(ab + LB_AB_ROW + 4); }

/* vtable slot 29: a marked step 0 was checked when the AUTO triggered */
static uint8_t lb_list_hook(void *ab, void *ref, void *a3, void *a4, int step)
{
    int skip = 0;
    if (!g_lb_checking) {
        __try { skip = lb_marked((const uint8_t *)ab, step); } __except (EXCEPTION_EXECUTE_HANDLER) { skip = 0; }
    }
    if (skip) {
        g_lb_skipped++;
        if (g_lb_logs < LB_LOG_MAX) {
            g_lb_logs++;
            elog("look-back (1350): card %u #%d step 0 conditions not checked again (they were when it triggered)",
                 lb_card((const uint8_t *)ab), lb_number((const uint8_t *)ab));
        }
        return 1;
    }
    return g_lb_list_orig(ab, ref, a3, a4, step);
}

/* tloop_hook, after the game's trigger loop: r = its result for this ability and event; returns the result to use */
static uint8_t lb_trigger_check(uint8_t *ab, uint16_t ev, uint8_t *self, uint8_t r)
{
    uint8_t ok = 1;
    int faulted = 0;
    if (!r || !g_lb_on || !lb_marked(ab, 0)) return r;
    g_lb_checking++;
    __try { ok = g_lb_list_orig(ab, self, NULL, NULL, 0); }
    __except (EXCEPTION_EXECUTE_HANDLER) { ok = 1; faulted = 1; }
    g_lb_checking--;
    if (ok) g_lb_triggered++; else g_lb_refused++;
    if (g_lb_logs < LB_LOG_MAX) {
        g_lb_logs++;
        elog("look-back (1350): card %u #%d event %u: step 0 conditions %s now -> %s", lb_card(ab), lb_number(ab), ev,
             faulted ? "FAULTED" : ok ? "true" : "false", ok ? "triggers" : "does not trigger (it lacks the ability)");
    }
    return ok ? r : 0;
}

static void install_lookback(void)
{
    static const uint8_t head[] = {0x40, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x57, 0x48, 0x83, 0xEC, 0x38};   /* vf29 entry */
    void **slot = (void **)RVA(LB_SLOT);
    DWORD old;
    if (*slot == (void *)RVA(LB_LIST_FN) && memcmp(RVA(LB_LIST_FN), head, sizeof head) == 0 &&
        VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) {
        g_lb_list_orig = (LbListFn)RVA(LB_LIST_FN);
        *slot = (void *)lb_list_hook;
        VirtualProtect(slot, sizeof *slot, old, &old);
        g_lb_on = 1;
    }
    elog("v10.6.142 look-back conditions (1350): %s", g_lb_on ? "on (checked when the AUTO triggers)"
                                                            : "OFF (vf29 slot / entry bytes differ)");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int t_lb_calls, t_lb_step;
static uint8_t t_lb_answer;
static void *t_lb_ref;
static uint8_t t_lb_list(void *ab, void *ref, void *a3, void *a4, int step)
{
    (void)ab; (void)a3; (void)a4;
    t_lb_calls++; t_lb_step = step; t_lb_ref = ref;
    return t_lb_answer;
}

static void self_test_lookback(void)
{
    uint8_t *ab = (uint8_t *)calloc(1, 0x2000), self[16] = {0};
    LbListFn keep = g_lb_list_orig;
    int keep_on = g_lb_on;
    elog("v10.6.142 look-back conditions (1350):");
    if (g_base)
        CHECK(g_lb_on && *(void **)RVA(LB_SLOT) == (void *)lb_list_hook && g_lb_list_orig == (LbListFn)RVA(LB_LIST_FN),
              "FightTableAbility slot 29 (condition_list_eval) wrapped");
    CHECK(cond_hook(NULL, NULL, NULL, NULL, LB_COND_KIND, NULL, NULL, 0, 0) == 1, "condition 1350 itself is true");
    if (!ab || !g_base) { free(ab); return; }
    *(void **)ab = (void *)RVA(LB_TABLE_VTBL);
    *(uint32_t *)(ab + LB_AB_ROW) = 18212;                      /* Gancelot #1 */
    *(int32_t *)(ab + LB_AB_ROW + 4) = 1;
    *(int32_t *)(ab + LB_AB_STEPS) = 1;
    *(int32_t *)(ab + LB_AB_STEP0) = 3;
    *(uint32_t *)(ab + LB_AB_STEP0 + 4 + LB_COND_KIND_OFF) = LB_COND_KIND;
    *(uint32_t *)(ab + LB_AB_STEP0 + 4 + 0x50 + LB_COND_KIND_OFF) = 85;
    CHECK(lb_marked(ab, 0) == 1 && lb_marked(ab, 1) == 0, "marked: step 0 conditions[0] = 1350 (step 1 never)");
    *(uint32_t *)(ab + LB_AB_STEP0 + 4 + LB_COND_KIND_OFF) = 85;
    CHECK(lb_marked(ab, 0) == 0, "conditions[0] another kind: not marked (1350 later in the list does not count)");
    *(uint32_t *)(ab + LB_AB_STEP0 + 4 + LB_COND_KIND_OFF) = LB_COND_KIND;
    *(int32_t *)(ab + LB_AB_STEP0) = 0;
    CHECK(lb_marked(ab, 0) == 0, "no conditions counted: not marked");
    *(int32_t *)(ab + LB_AB_STEP0) = 3;
    *(void **)ab = (void *)RVA(0x140802758ull);
    CHECK(lb_marked(ab, 0) == 0, "not a FightTableAbility: not marked");
    *(void **)ab = (void *)RVA(LB_TABLE_VTBL);

    g_lb_list_orig = t_lb_list;
    g_lb_on = 1;
    t_lb_calls = 0; t_lb_answer = 0;
    CHECK(lb_list_hook(ab, self, NULL, NULL, 0) == 1 && t_lb_calls == 0,
          "resolution, step 0 of a marked row: true without evaluating (vanguard changed since it triggered)");
    CHECK(lb_list_hook(ab, self, NULL, NULL, 1) == 0 && t_lb_calls == 1 && t_lb_step == 1,
          "step 1 of a marked row: evaluated as before");
    t_lb_answer = 0; t_lb_calls = 0;
    CHECK(lb_trigger_check(ab, 22, self, 1) == 0 && t_lb_calls == 1 && t_lb_step == 0 && t_lb_ref == self,
          "trigger time, conditions false (Tranquilia -> Blaster Blade): does not trigger");
    t_lb_answer = 1; t_lb_calls = 0;
    CHECK(lb_trigger_check(ab, 22, self, 1) == 1 && t_lb_calls == 1,
          "trigger time, conditions true (Royal Paladin G0 -> Tranquilia): triggers");
    t_lb_calls = 0;
    CHECK(lb_trigger_check(ab, 22, self, 0) == 0 && t_lb_calls == 0, "no trigger match: nothing evaluated");
    g_lb_checking = 1;
    CHECK(lb_list_hook(ab, self, NULL, NULL, 0) == 1 && t_lb_calls == 1, "inside a trigger-time check: evaluated");
    g_lb_checking = 0;
    *(uint32_t *)(ab + LB_AB_STEP0 + 4 + LB_COND_KIND_OFF) = 85;
    t_lb_answer = 0; t_lb_calls = 0;
    CHECK(lb_trigger_check(ab, 22, self, 1) == 1 && t_lb_calls == 0, "unmarked row: the game's result, nothing evaluated");
    CHECK(lb_list_hook(ab, self, NULL, NULL, 0) == 0 && t_lb_calls == 1, "unmarked row at resolution: evaluated as before");
    g_lb_on = 0;
    *(uint32_t *)(ab + LB_AB_STEP0 + 4 + LB_COND_KIND_OFF) = LB_COND_KIND;
    t_lb_calls = 0;
    CHECK(lb_trigger_check(ab, 22, self, 1) == 1 && t_lb_calls == 0, "slot not wrapped: trigger check off too");
    g_lb_list_orig = keep;
    g_lb_on = keep_on;
    g_lb_logs = 0; g_lb_triggered = g_lb_refused = g_lb_skipped = 0;
    free(ab);
}
