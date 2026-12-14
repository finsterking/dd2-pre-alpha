/* ---- v10.6.64: EB09 (vintage, ours): Nouvelle Vague's trigger nullify, Blast Bulk Dragon's critical check (eb09.c) --------
 * #included from vgdd2_engine.c after markers.c (uses game(), vanguard_record(), GUARDED, CHECK).
 * THIS REPO: merged in v10.6.95 (GitHub PR 4 by Tristen, reviewed 2026-11-13). The other version labels in this file are
 * the contributor's own engine numbers, not this repo's.
 * Nouvelle Vague works through the TRIGGER CHECK hook below (FightActPhaseTriggerCheck vtable slot +0x128 -> ptc_set_state:
 * trigger states 8-13 become 0xe); the action 226 intercept is only a fallback for trigger effects run as an ability.
 * Condition 1061 is NOT wired in this repo (no row uses it: Cruel Dragon uses approxfix.c's action 909 / condition 1069).
 *
 * User 2026-11-04: make the three text-only EB09 abilities work.
 *
 *  action 226  the trigger effect of a checked trigger unit (effect dispatcher 0x1402f5140 case 0x1402f5ced ->
 *              0x140301700, which reads the first target's trigger type and queues FightActAbilityCritical / Draw /
 *              Heal / Stand / Front / OverTrigger; it returns NULL when it queues nothing). EB09/001 Transcendence
 *              Dragon, Dragonic Nouvelle Vague #1 "{CONT}{VC}: During your turn, all of your opponent's trigger effects
 *              are nullified": eff_hook returns NULL for action 226 when the checked card's owner is not the turn player
 *              and the turn player's vanguard is Nouvelle Vague (EB09/001 or its SP EB09/S01). The card itself stays
 *              revealed and goes where the check puts it; only its effect (power, critical, draw, heal, stand) is lost.
 *              The CONT row of the card is a text row (D-BT05/039#1, keyword 0): the engine reads the vanguard's id.
 *  cond 1060   this unit's critical (live, 0x1401167d0: printed + statuses of kind 2) compared with count
 *              (count_compare 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=, as condition 1008). EB09/003 Blast Bulk Dragon #1.
 *  cond 1061   (v10.6.65) your vanguard is {REST}: live card +0x5C bit 0 clear (card_stand 0x1401197f0 sets it,
 *              card_rest 0x140119780 clears it). EB09/002 Cruel Dragon: its hand AUTO (Yaksha's event 27) rides only while
 *              your vanguard is rested, i.e. after its ACT paid [REST your grade 2+ Kagero vanguard]. The ACT used to GRANT
 *              that AUTO (action 88 on the card in the hand), which never fired (user 2026-11-04).
 */

#define EB09_COND_CRIT 1060
#define EB09_COND_VC_REST 1061
#define EB09_ACT_TRIGGER_EFFECT 226
static const uint32_t g_eb09_nv_ids[] = {17521, 17561};   /* EB09/001, EB09/S01 (cards/eb09/_data/registry.json: 17520+N, 17560+nn) */

typedef int32_t (*CritFn)(void *card);
static CritFn card_critical;
static int g_eb09_ok;          /* 1 = the critical reader's bytes matched */
static int g_eb09_nullified;   /* log the first few */
static int g_eb09_seen;          /* v10.6.65: action 226 calls logged (diagnostic) */
static int g_eb09_rest_logs;     /* v10.6.67: condition 1061 calls logged (diagnostic) */

static int eb09_is_nv(uint32_t id)
{
    size_t i;
    for (i = 0; i < sizeof g_eb09_nv_ids / sizeof g_eb09_nv_ids[0]; i++)
        if (g_eb09_nv_ids[i] == id) return 1;
    return 0;
}

static int eb09_compare(int n, int count, uint16_t cmp)
{
    switch (cmp) {
    case 2: return n <= count;
    case 3: return n > count;
    case 4: return n < count;
    case 5: return n == count;
    case 6: return n != count;
    default: return n >= count;
    }
}

static uint8_t eb09_condition(void *ctx, int count, uint16_t cmp)
{
    uint8_t r = 0;
    GUARDED("condition 1060", {
        void *card = ctx ? LIVE((uint8_t *)ctx) : NULL;
        if (card && g_eb09_ok) r = (uint8_t)eb09_compare(card_critical(card), count, cmp);
    })
    return r;
}

static uint8_t eb09_vc_rest(void *ctx)
{
    uint8_t r = 0;
    GUARDED("condition 1061", {
        uint8_t *rec = ctx ? vanguard_record(OWNER((uint8_t *)ctx)) : NULL;
        uint8_t *vc = rec ? (uint8_t *)LIVE(rec) : NULL;
        if (vc) r = (uint8_t)((*(uint32_t *)(vc + 0x5C) & 1u) == 0);
        if (g_eb09_rest_logs++ < 30)       /* v10.6.67 diagnostic (user: Cruel Dragon still did not ride) */
            elog("condition 1061 (vanguard REST) for card %u: vanguard %u, +0x5C %#x -> %u",
                 ctx ? *(uint32_t *)ctx & 0x7FFFFFFFu : 0, rec ? *(uint32_t *)rec & 0x7FFFFFFFu : 0,
                 vc ? *(uint32_t *)(vc + 0x5C) : 0, r);
    })
    return r;
}

/* 1 = this checked card's trigger effect is nullified: its owner is not the turn player, whose vanguard is Nouvelle Vague */
static int eb09_nullify_card(void *card, const char *where)
{
    uint8_t *g = game();
    uint16_t turn;
    uint8_t *vc;
    if (!g || !card) return 0;
    turn = TURN_PLAYER(g);
    vc = FC_PLAYER(card) != turn ? vanguard_record(turn) : NULL;
    if (!vc || !eb09_is_nv(*(uint32_t *)vc & 0x7FFFFFFFu)) return 0;
    if (g_eb09_nullified++ < 20)
        elog("%s: trigger effect of card %u (player %u) nullified by Nouvelle Vague (player %u's vanguard)",
             where, FC_ID(card), FC_PLAYER(card), turn);
    return 1;
}

static int eb09_nullify(uint8_t *targets)
{
    int r = 0;
    GUARDED("action 226 (Nouvelle Vague)", {
        uint8_t *g = game();
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        void **d = targets ? *(void ***)(targets + 0x18) : NULL;
        void *card = NULL;
        int i;
        for (i = 0; i < n && !card; i++) card = d[i];
        if (g_eb09_seen++ < 40)             /* v10.6.65 diagnostic (user: Kai's draw trigger still worked under NV) */
            elog("action 226: %d target(s), card %u owner %u (rec owner %u), turn player %u, that player's vanguard %u",
                 n, card ? FC_ID(card) : 0, card ? FC_PLAYER(card) : 0, card ? *(uint16_t *)((uint8_t *)card + 4) : 0,
                 g ? TURN_PLAYER(g) : 0xFFFF,
                 g && vanguard_record(TURN_PLAYER(g)) ? *(uint32_t *)vanguard_record(TURN_PLAYER(g)) & 0x7FFFFFFFu : 0);
        r = eb09_nullify_card(card, "action 226");
    })
    return r;
}

/* v10.6.67: trigger checks do not use action 226 (user: Kai's damage-check draw trigger still drew under Nouvelle Vague; the
 * log showed no action 226 at all). FightActPhaseTriggerCheck (vtable 0x1406f2918; update 0x1400cb720) reads the checked
 * card's trigger type at 0x1400cbeff (act +0x1a0 = the checked FightCard) and picks the next state: types 1-6 -> 8-13
 * (the trigger effect states), none -> 0xe; then calls its vf +0x128 (0x1400c8570: [act+0x114] = state, two flags; shared by
 * 112 classes) at 0x1400cbf99. This class's slot +0x128 (0x1406f2a40) now points at ptc_set_state: from that one call
 * (return address 0x1400cbf9f) a trigger state becomes 0xe when Nouvelle Vague nullifies the card. The card itself is
 * revealed and goes where the check puts it; only the effect (power, critical, draw, heal, stand) is skipped. */
#define PTC_SLOT      0x1406f2a40
#define PTC_SET_STATE 0x1400c8570
#define PTC_CALL      0x1400cbf99
#define PTC_RET       0x1400cbf9f
typedef void (*PtcSetFn)(void *act, int state);
static PtcSetFn g_ptc_set_orig;
static int g_ptc_hooked;

__declspec(noinline) static void ptc_set_state(uint8_t *act, int state)
{
    if (act && (uint8_t *)_ReturnAddress() == RVA(PTC_RET)) {
        int nul = 0, once = 0;
        GUARDED("trigger check (action 907)", once = bt17_null_check(*(void **)(act + 0x1a0)));   /* v10.6.127: used up by any check */
        if (state >= 8 && state <= 13) {
            GUARDED("trigger check (Nouvelle Vague)", nul = eb09_nullify_card(*(void **)(act + 0x1a0), "trigger check"));
            if (nul || once) state = 0xe;
        }
    }
    g_ptc_set_orig(act, state);
}

static void install_ptc_hook(void)
{
    /* 0x1400c8570: mov [rcx+0x114],edx; mov byte [rcx+0x11c],1; mov byte [rcx+0x19c],1; ret */
    static const uint8_t set_bytes[] = {0x89, 0x91, 0x14, 0x01, 0x00, 0x00, 0xC6, 0x81, 0x1C, 0x01, 0x00, 0x00, 0x01,
                                        0xC6, 0x81, 0x9C, 0x01, 0x00, 0x00, 0x01, 0xC3};
    static const uint8_t call_bytes[] = {0xFF, 0x90, 0x28, 0x01, 0x00, 0x00};       /* 0x1400cbf99: call [rax+0x128] */
    void **slot = (void **)RVA(PTC_SLOT);
    DWORD old;
    if (memcmp(RVA(PTC_SET_STATE), set_bytes, sizeof set_bytes) != 0 || memcmp(RVA(PTC_CALL), call_bytes, sizeof call_bytes) != 0 ||
        *slot != (void *)RVA(PTC_SET_STATE)) {
        elog("v10.6.95 EB09 trigger check hook: unexpected bytes, NOT installed (Nouvelle Vague cannot nullify damage-check triggers)");
        return;
    }
    g_ptc_set_orig = (PtcSetFn)RVA(PTC_SET_STATE);
    if (VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) {
        *slot = (void *)ptc_set_state;
        VirtualProtect(slot, sizeof *slot, old, &old);
        g_ptc_hooked = 1;
    }
    elog("v10.6.95 EB09 trigger check hook (FightActPhaseTriggerCheck vf +0x128): %s", g_ptc_hooked ? "on" : "FAILED");
}

static void install_eb09(void)
{
    /* 0x1401167d0 card_critical: push rbx; sub rsp,0x20; mov eax,[rcx+0x5c]; mov rbx,rcx; shr eax,0xa; test al,1 */
    static const uint8_t crit_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x41, 0x5C, 0x48, 0x8B, 0xD9, 0xC1, 0xE8, 0x0A,
                                         0xA8, 0x01};
    /* 0x1402f5ced: the action 226 case: mov r8,[rbp+0x11b0]; mov rcx,rbx; call 0x140301700 */
    static const uint8_t case_bytes[] = {0x4C, 0x8B, 0x85, 0xB0, 0x11, 0x00, 0x00, 0x48, 0x8B, 0xCB, 0xE8};
    card_critical = (CritFn)RVA(0x1401167d0);
    g_eb09_ok = memcmp(RVA(0x1401167d0), crit_bytes, sizeof crit_bytes) == 0 &&
                memcmp(RVA(0x1402f5ced), case_bytes, sizeof case_bytes) == 0;
    elog("v10.6.95 EB09: condition 1060 (this unit's critical) + action 226 nullify (Nouvelle Vague) %s",
         g_eb09_ok ? "on" : "OFF (unexpected bytes)");
    install_ptc_hook();
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static void self_test_eb09(void)
{
    elog("EB09 self test");
    CHECK(g_eb09_ok, "EB09: card_critical 0x1401167d0 and the action 226 case 0x1402f5ced have the expected bytes");
    CHECK(eb09_is_nv(17521) && eb09_is_nv(17561) && !eb09_is_nv(17522), "EB09: Nouvelle Vague ids 17521 / 17561");
    CHECK(eb09_compare(2, 2, 1) && !eb09_compare(1, 2, 1) && eb09_compare(1, 2, 2) && eb09_compare(2, 2, 5) &&
          !eb09_compare(2, 2, 6), "EB09: condition 1060 compares like condition 1008");
    CHECK(g_ptc_hooked && *(void **)RVA(PTC_SLOT) == (void *)ptc_set_state, "EB09: trigger check act slot +0x128 hooked");
    CHECK(eb09_condition(NULL, 2, 1) == 0 && eb09_nullify(NULL) == 0 && eb09_vc_rest(NULL) == 0,
          "EB09: no card / no targets -> false");
}
