/* ---- BT12 worker E1 (v10.6.44): "is locked", "placed on VC in this unit's column", "not attacking or boosting",
 * "repeat this effect" -----------------------------------------------------------------------------------------------
 * #included by vgdd2_engine.c after declare.c. Numbers of this module: events 590-599, filters 130-133, actions 530-539,
 * conditions 1150-1159. USED: events 590 591, filter 130, action 530. Everything else is reserved and keeps the game's
 * default (events 592-599 never match; filters 131-133 go to the game's pair builder; actions 531-539 to the game's
 * effect dispatcher).
 *
 *   event 590  "your opponent's rear-guard is locked due to an effect from one of your cards" (BT12/063 Niobium, 068
 *              Lanthanum). The game fires no event when a card is locked: FightActLock (vtable 0x140805b78, update =
 *              slot 38 0x1400eaaf0) locks in state 1 (first tick): for each record (+0x158, 0xB98 each, count +0x14C)
 *              with a live card: stand, lock, clear dominate. Detour of the update: when it runs state 1's first tick
 *              (+0x11C switching to +0x114 == 1), after the game's code, fire_event_source(opponent of the record's
 *              owner, 590, record, the resolving ability's card record game+0x1440) for every record with a live
 *              card that was on RC - exactly how the retire act fires 328 (0x140338e08). Dispatcher: the game's case
 *              328 itself (trigger word set to 328 for the call, as E5 does: the source must be the reacting player's
 *              card (0x1402d86f0), trigger filters / grade on the source, the event card is the opponent's
 *              (0x1402d8500)) AND the event card was on RC. A lock paid as a COST (your own rear-guard) goes to your
 *              opponent, whose units never match (the source is not theirs).
 *   event 591  "your other unit is placed on VC in the same column as this unit" (BT12/021 Dorint, with event 295 for
 *              the RC case): after the game's dispatch of 119 ("your other unit is placed on VC", subject handler
 *              0x1402d7b10) the event core runs again as 591 (markers.c firecore_hook). Dispatcher: case 119 itself AND
 *              this unit is on RC AND the event card is on VC AND the game's column test 0x140126260 (E5's
 *              e5_same_column: {1,2} {3,5} {4,6}): only a unit on the back-centre RC (2) is in the VC's column.
 *   filter 130 "not the attacking unit and not its booster" (BT12/009 Etain: "an opponent's rear-guard not attacking
 *              or boosting"), value 1 (value 0 = "is the attacker or its booster"): the attacker is battle_attacker
 *              (game+0x6B0+0x60, 1); its booster is the card of the attacker's active boost status (kind 3: +0 booster,
 *              +0x44 its version, the layout E3 checks, g_b3_boost_ok). Outside a battle every card passes value 1.
 *              Query criterion 130 (selects, conditions) and record pairs (trigger filters) alike.
 *   action 530 "repeat": continue this ability at step `amount` (2 or more, not after this step) if the card chosen by
 *              select 0 of THIS step (effect context list 0, E3's b3_slot0_list) is now on RC = "If you called, ...
 *              repeat this effect" (BT12/002 Garmore; the target step's own conditions decide the rest, e.g. "you have
 *              an open RC"). The effect context (game+0x1430) holds the resolving ability at +0 and its step at +8
 *              (activate_next_step 0x14031ae80 sets them through 0x14014ccc0); the action notes {ability, step,
 *              target}; the activate_next_step detour sets the activation act's step (+0xD50) to target - 1 before
 *              the game's increment when the act's ability (+0x1B0) and step are the noted ones. At most 8 repeats
 *              per activation (counted from its first step). No act is created for the action (returns NULL, as 440).
 * The game code the values rely on is memcmp-checked at install (g_b12_lock_ok / g_b12_repeat_ok, off + logged on a
 * mismatch: 590 is not fired, 530 does nothing). Everything runs under GUARDED. */

#define B12_EV_LOCKED          590
#define B12_EV_VC_COLUMN       591
#define B12_BASE_BY_YOUR_CARD  328     /* the game's "your opponent's rear-guard is retired by your card's effect" */
#define B12_BASE_PLACED_VC     119     /* the game's "your other unit is placed on VC" */
#define B12_FILTER_NOT_BATTLING 130
#define B12_ACT_REPEAT         530
#define B12_REPEAT_MAX         8
#define B12_K_BOOST            3

typedef uint64_t (*B12ActFn)(uint8_t *act);

static int g_b12_lock_ok, g_b12_repeat_ok, g_b12_logs;
static B12ActFn b12_lock_orig, b12_next_orig;
static struct { void *ability; int32_t from, to; int pending; void *act; int count; } g_b12_rep;

static void b12_log(const char *fmt, ...)
{
    char buf[256];
    va_list ap;
    if (g_b12_logs >= 200) return;
    g_b12_logs++;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    elog("%s", buf);
}

static void b12_fight_reset(void)                /* engine_fight_reset */
{
    memset(&g_b12_rep, 0, sizeof g_b12_rep);
    g_b12_logs = 0;
}

/* ---- event 590 ---------------------------------------------------------------------------------------------- */

static void b12_fire_locked(uint8_t *act)
{
    uint8_t *g = game(), *recs = act ? ACT_CARDS(act) : NULL;
    int i, n = act ? ACT_COUNT(act) : 0;
    if (!g || !recs || n <= 0 || n > 16) return;
    for (i = 0; i < n; i++) {
        uint8_t *rec = recs + (size_t)i * REC_SIZE;
        if (!LIVE(rec) || POS(rec) < 2 || POS(rec) > 6 || OWNER(rec) > 1) continue;
        b12_log("BT12 E1: event 590 for card %u (player %u, RC %u)", FC_ID(LIVE(rec)), OWNER(rec), POS(rec));
        fire_event_src(other_player(OWNER(rec)), B12_EV_LOCKED, rec, EFFECT_SRC(g));
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
        GUARDED("gc1 event 918", gc1_locked(rec));   /* any rear-guard locked, to both players (gc1.c) */
#endif
    }
}

static uint64_t b12_lock_hook(uint8_t *act)
{
    int locks = 0;
    uint64_t r;
    GUARDED("BT12 E1 lock act (before)", {
        if (act[0x11C]) locks = *(int32_t *)(act + 0x114) == 1;
        else locks = *(int32_t *)(act + 0x110) == 1 && *(int32_t *)(act + 0x120) == -1;
    })
    r = b12_lock_orig(act);
    if (locks && g_b12_lock_ok) GUARDED("BT12 E1 event 590", b12_fire_locked(act));
    return r;
}

/* ---- event 591 (from markers.c firecore_hook, after the game's own dispatch of `ev`) -------------------------- */

static void bt12_e1_event(uint16_t player, uint16_t ev, uint8_t *card, void *list)
{
    if (!g_e5_layout_ok || !card || !firecore_orig || ev != B12_BASE_PLACED_VC || POS(card) != 1) return;
    firecore_orig(player, B12_EV_VC_COLUMN, card, list);
}

/* From disp_hook for events 590-599 (trig = &trigger.card: +0xC event word, +0xE high half, +0x10 grade). */
static uint8_t bt12_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    uint16_t base = ev == B12_EV_LOCKED ? B12_BASE_BY_YOUR_CARD : ev == B12_EV_VC_COLUMN ? B12_BASE_PLACED_VC : 0;
    if (!self || !trig || !extra || !base) return 0;
    if ((ev == B12_EV_LOCKED && !g_b12_lock_ok) || (ev == B12_EV_VC_COLUMN && !g_e5_layout_ok)) return 0;
    GUARDED("BT12 E1 trigger", {
        uint16_t word = *(uint16_t *)(trig + 0xC);
        *(uint16_t *)(trig + 0xC) = base;              /* the game's case reads the trigger's event word */
        __try { r = (uint8_t)(disp_orig(self, trig, base, extra, list) != 0); }
        __finally { *(uint16_t *)(trig + 0xC) = word; }
        if (r && ev == B12_EV_LOCKED) r = (uint8_t)(POS(extra) >= 2 && POS(extra) <= 6);
        if (r && ev == B12_EV_VC_COLUMN)
            r = (uint8_t)(POS(extra) == 1 && POS(self) >= 2 && POS(self) <= 6 &&
                          e5_same_column(OWNER(self), POS(self), OWNER(extra), POS(extra)));
    })
    return r;
}

/* ---- filter 130 ----------------------------------------------------------------------------------------------- */

static void *b12_booster_of(uint8_t *atk)
{
    int i, n;
    uint8_t *e;
    if (!atk || !g_b3_boost_ok) return NULL;
    n = FC_STATUS_N(atk);
    e = FC_STATUS(atk);
    if (!e || n <= 0 || n > 0x400) return NULL;
    for (i = 0; i < n; i++, e += STATUS_SIZE) {
        uint8_t *b;
        if (!e[0x38] || *(int32_t *)(e + 0x1C) != B12_K_BOOST) continue;
        b = *(uint8_t **)e;
        if (b && *(uint32_t *)(e + 0x44) == FC_VERSION(b)) return b;
    }
    return NULL;
}

/* 1 = the card is neither the attacking unit nor its booster (no battle: 1) */
static uint8_t b12_not_battling(void *card)
{
    uint8_t *g = game(), *atk;
    if (!card || !g) return 1;
    atk = (uint8_t *)battle_attacker(g + 0x6B0 + 0x60, 1);
    if (!atk) return 1;
    return (uint8_t)(card != atk && card != b12_booster_of(atk));
}

static uint8_t b12_filter(void *card, int32_t value)
{
    uint8_t r = 1;
    GUARDED("BT12 E1 filter 130", r = b12_not_battling(card));
    return value ? r : (uint8_t)!r;
}

/* ---- action 530 ----------------------------------------------------------------------------------------------- */

static void b12_repeat_request(const uint8_t *eff)
{
    uint8_t *g = game(), *l, *first;
    void *ability, *chosen = NULL;
    int32_t from, to = eff ? *(const int32_t *)(eff + 0x6C) : 0;
    g_b12_rep.pending = 0;
    if (!g || !g_b12_repeat_ok || !g_b3_choice_ok) return;
    ability = *(void **)EFFECT_CTX(g);
    from = *(int32_t *)(EFFECT_CTX(g) + 8);
    l = b3_slot0_list();
    first = (l && *(int32_t *)(l + 0xC) > 0) ? *(uint8_t **)(l + 0x18) : NULL;
    if (first) chosen = LIVE(first);
    if (!ability || to < 2 || to > from || !chosen || CARD_ZONE(chosen) < 2 || CARD_ZONE(chosen) > 6) {
        b12_log("BT12 E1: action 530 at step %d -> %d: no repeat (%s)", from, to,
                !chosen ? "nothing chosen" : (to < 2 || to > from) ? "bad step" : !ability ? "no ability" : "not on RC");
        return;
    }
    g_b12_rep.ability = ability;
    g_b12_rep.from = from;
    g_b12_rep.to = to;
    g_b12_rep.pending = 1;
}

static uint64_t b12_next_hook(uint8_t *act)
{
    GUARDED("BT12 E1 repeat", {
        int32_t step = *(int32_t *)(act + 0xD50);
        if (act != g_b12_rep.act || step <= 0) { g_b12_rep.act = act; g_b12_rep.count = 0; }   /* a new activation */
        if (g_b12_rep.pending) {
            g_b12_rep.pending = 0;
            if (*(void **)(act + 0x1B0) == g_b12_rep.ability && step == g_b12_rep.from && g_b12_rep.count < B12_REPEAT_MAX) {
                g_b12_rep.count++;
                *(int32_t *)(act + 0xD50) = g_b12_rep.to - 1;
                b12_log("BT12 E1: action 530 repeats from step %d at step %d (%d)", step, g_b12_rep.to, g_b12_rep.count);
            } else {
                b12_log("BT12 E1: action 530 dropped (step %d, noted %d, count %d, ability %s)", step, g_b12_rep.from,
                        g_b12_rep.count, *(void **)(act + 0x1B0) == g_b12_rep.ability ? "same" : "other");
            }
        }
    })
    return b12_next_orig(act);
}

/* ---- install -------------------------------------------------------------------------------------------------- */

static void install_bt12_e1(void)
{
    static const uint8_t lock_bytes[] = {0x40, 0x55, 0x53, 0x41, 0x57, 0x48, 0x8d, 0x6c, 0x24, 0xb9, 0x48, 0x81, 0xec,
                                         0xd0, 0x00, 0x00, 0x00};                                    /* 0x1400eaaf0 */
    static const uint8_t lcount_bytes[] = {0x44, 0x8b, 0xb3, 0x4c, 0x01, 0x00, 0x00};               /* 0x1400ead5b */
    static const uint8_t lrecs_bytes[] = {0x48, 0x69, 0xc8, 0x98, 0x0b, 0x00, 0x00, 0x48, 0x8b, 0x83, 0x58, 0x01, 0x00,
                                          0x00, 0x48, 0x8b, 0xbc, 0x01, 0xd0, 0x00, 0x00, 0x00};     /* 0x1400ead78 */
    static const uint8_t src_bytes[] = {0x48, 0x8d, 0x41, 0x10, 0xc3};                               /* 0x1400b1c70 */
    static const uint8_t opp_bytes[] = {0x33, 0xc0, 0x66, 0x83, 0xf9, 0x01, 0x0f, 0x95, 0xc0, 0xc3}; /* 0x140126e60 */
    static const uint8_t next_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x30, 0xff, 0x81, 0x50, 0x0d, 0x00, 0x00, 0x48,
                                         0x8b, 0xd9};                                                /* 0x14031ae80 */
    static const uint8_t setctx_bytes[] = {0x44, 0x8b, 0x83, 0x50, 0x0d, 0x00, 0x00, 0x49, 0x8b, 0xc9, 0x48, 0x8b, 0x93,
                                           0xb0, 0x01, 0x00, 0x00, 0xe8};                            /* 0x14031aef6 */
    static const uint8_t ctx_bytes[] = {0x48, 0x89, 0x11, 0x44, 0x89, 0x41, 0x08, 0xc3};             /* 0x14014ccc0 */
    g_b12_lock_ok = memcmp(RVA(0x1400ead5b), lcount_bytes, sizeof lcount_bytes) == 0 &&
                    memcmp(RVA(0x1400ead78), lrecs_bytes, sizeof lrecs_bytes) == 0 &&
                    memcmp(RVA(0x1400b1c70), src_bytes, sizeof src_bytes) == 0 &&
                    memcmp(RVA(0x140126e60), opp_bytes, sizeof opp_bytes) == 0;
    if (g_b12_lock_ok) {
        b12_lock_orig = (B12ActFn)hook("BT12 E1 lock act (event 590)", RVA(0x1400eaaf0), lock_bytes, sizeof lock_bytes,
                                       (void *)b12_lock_hook);
        if (!b12_lock_orig) g_b12_lock_ok = 0;
    }
    if (!g_b12_lock_ok) elog("BT12 E1: event 590 (is locked) DISABLED: unexpected bytes in the game's lock act");
    g_b12_repeat_ok = memcmp(RVA(0x14031aef6), setctx_bytes, sizeof setctx_bytes) == 0 &&
                      memcmp(RVA(0x14014ccc0), ctx_bytes, sizeof ctx_bytes) == 0;
    if (g_b12_repeat_ok) {
        b12_next_orig = (B12ActFn)hook("BT12 E1 activate_next_step (action 530)", RVA(0x14031ae80), next_bytes,
                                       sizeof next_bytes, (void *)b12_next_hook);
        if (!b12_next_orig) g_b12_repeat_ok = 0;
    }
    if (!g_b12_repeat_ok) elog("BT12 E1: action 530 (repeat) DISABLED: unexpected bytes in activate_next_step");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */

static int t_b12_core_n, t_b12_disp_ev, t_b12_disp_word, t_b12_disp_r = 1, t_b12_src_n, t_b12_next_n;
static uint16_t t_b12_core_ev, t_b12_src_player, t_b12_src_ev;
static uint8_t *t_b12_src_card, *t_b12_src_src, *t_b12_attacker;
static uint64_t t_b12_core(uint16_t p, uint16_t ev, uint8_t *card, void *list)
{
    (void)p; (void)card; (void)list; t_b12_core_n++; t_b12_core_ev = ev; return 0;
}
static uint8_t t_b12_disp(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)extra; (void)list; t_b12_disp_ev = ev; t_b12_disp_word = *(uint16_t *)(trig + 0xC);
    return (uint8_t)t_b12_disp_r;
}
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
static int t_b12_other_n;          /* fires of other events (gc1.c 918 in the G test build) */
#endif
static void t_b12_fire_src(uint16_t player, uint16_t ev, uint8_t *card, uint8_t *src)
{
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    if (ev != B12_EV_LOCKED) { t_b12_other_n++; return; }
#endif
    t_b12_src_n++; t_b12_src_player = player; t_b12_src_ev = ev; t_b12_src_card = card; t_b12_src_src = src;
}
static void *t_b12_attacker_fn(void *battle, uint8_t check) { (void)battle; (void)check; return t_b12_attacker; }
static uint64_t t_b12_act_orig(uint8_t *act) { (void)act; t_b12_next_n++; return 0; }

static void self_test_bt12_e1(void)
{
    static uint8_t g[0x4000], self[REC_SIZE], extra[REC_SIZE], trig[0x40], list[0x20], act[0x1000], live[3][0x100],
        recs[3 * REC_SIZE], atk[0x100], boo[0x100], other[0x100], st[2 * STATUS_SIZE], l0[0x20], first[REC_SIZE],
        called[0x100], eff[0x80], ability[8], nact[0x1000];
    static uint8_t *lists[2];
    FireCoreFn fc0 = firecore_orig; DispFn dp0 = disp_orig; FireSrcFn fs0 = fire_event_src; AttackerFn ba0 = battle_attacker;
    B12ActFn lo0 = b12_lock_orig, no0 = b12_next_orig;
    int lock_ok0 = g_b12_lock_ok, rep_ok0 = g_b12_repeat_ok, e5ok0 = g_e5_layout_ok, boost0 = g_b3_boost_ok,
        choice0 = g_b3_choice_ok, i;
    elog("self test: BT12 E1 (events 590/591, filter 130, action 530)");
    CHECK(g_b12_lock_ok && g_b12_repeat_ok && RVA(0x1400eaaf0)[0] == 0xFF && RVA(0x14031ae80)[0] == 0xFF,
          "BT12 E1: lock act and activate_next_step checked and hooked");

    firecore_orig = t_b12_core; disp_orig = t_b12_disp; fire_event_src = t_b12_fire_src; battle_attacker = t_b12_attacker_fn;
    b12_lock_orig = t_b12_act_orig; b12_next_orig = t_b12_act_orig;
    g_b12_lock_ok = 1; g_b12_repeat_ok = 1; g_e5_layout_ok = 1; g_b3_boost_ok = 1; g_b3_choice_ok = 1;
    memset(g, 0, sizeof g); g_test_game = g;

    /* 590: fired after the lock tick, for live records on RC, to the opponent, with the effect source */
    memset(act, 0, sizeof act); memset(recs, 0, sizeof recs);
    ACT_COUNT(act) = 3; ACT_CARDS(act) = recs;
    for (i = 0; i < 3; i++) { OWNER(recs + i * REC_SIZE) = 1; POS(recs + i * REC_SIZE) = (uint16_t)(3 + i); }
    LIVE(recs) = live[0]; LIVE(recs + REC_SIZE) = NULL; LIVE(recs + 2 * REC_SIZE) = live[2];
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 1; t_b12_src_n = 0; t_b12_next_n = 0;
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    t_b12_other_n = 0;
#endif
    b12_lock_hook(act);
    CHECK(t_b12_next_n == 1 && t_b12_src_n == 2 && t_b12_src_ev == 590 && t_b12_src_player == 0 &&
          t_b12_src_card == recs + 2 * REC_SIZE && t_b12_src_src == EFFECT_SRC(g),
          "590: one per locked live card on RC, to the opponent of its owner, source = the resolving card's record");
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    CHECK(t_b12_other_n == 4, "918 (gc1.c): each locked live card on RC to both players");
#endif
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 2; t_b12_src_n = 0;
    b12_lock_hook(act);
    act[0x11C] = 0; *(int32_t *)(act + 0x110) = 1; *(int32_t *)(act + 0x120) = 3;
    b12_lock_hook(act);
    CHECK(t_b12_src_n == 0, "590: not on other states or later ticks of state 1");
    act[0x11C] = 1; *(int32_t *)(act + 0x114) = 1; POS(recs) = 1; POS(recs + 2 * REC_SIZE) = 7; t_b12_src_n = 0;
    b12_lock_hook(act);
    CHECK(t_b12_src_n == 0, "590: records not on RC are skipped");

    /* dispatch 590 / 591 */
    memset(self, 0, sizeof self); memset(extra, 0, sizeof extra); memset(trig, 0, sizeof trig);
    *(uint16_t *)(trig + 0xC) = 590; POS(extra) = 4; OWNER(extra) = 1; OWNER(self) = 0; POS(self) = 3; t_b12_disp_r = 1;
    CHECK(bt12_e1_dispatch(self, trig, 590, extra, list) == 1 && t_b12_disp_ev == 328 && t_b12_disp_word == 328 &&
          *(uint16_t *)(trig + 0xC) == 590, "590: case 328 with the trigger word 328, restored after");
    t_b12_disp_r = 0;
    CHECK(bt12_e1_dispatch(self, trig, 590, extra, list) == 0, "590: case 328 itself must match (your card's effect)");
    t_b12_disp_r = 1; POS(extra) = 7;
    CHECK(bt12_e1_dispatch(self, trig, 590, extra, list) == 0, "590: the event card must have been on RC");
    *(uint16_t *)(trig + 0xC) = 591; POS(extra) = 1; OWNER(extra) = 0; POS(self) = 2;
    CHECK(bt12_e1_dispatch(self, trig, 591, extra, list) == 1 && t_b12_disp_ev == 119 && t_b12_disp_word == 119,
          "591: case 119 + this unit on the back-centre RC = the VC's column");
    POS(self) = 5;
    CHECK(bt12_e1_dispatch(self, trig, 591, extra, list) == 0, "591: a unit in another column does not match");
    POS(self) = 2; POS(extra) = 3;
    CHECK(bt12_e1_dispatch(self, trig, 591, extra, list) == 0, "591: the event card must be on VC");
    POS(extra) = 1; t_b12_disp_r = 0;
    CHECK(bt12_e1_dispatch(self, trig, 591, extra, list) == 0, "591: case 119 itself must match");
    t_b12_disp_r = 1;
    POS(extra) = 1; t_b12_core_n = 0;
    bt12_e1_event(0, 119, extra, list);
    bt12_e1_event(0, 118, extra, list);
    POS(extra) = 3;
    bt12_e1_event(0, 119, extra, list);
    CHECK(t_b12_core_n == 1 && t_b12_core_ev == 591, "591 is fired after 119 for a card on VC only");

    /* filter 130 */
    memset(atk, 0, sizeof atk); memset(boo, 0, sizeof boo); memset(other, 0, sizeof other); memset(st, 0, sizeof st);
    FC_VERSION(boo) = 7; FC_STATUS_N(atk) = 2; FC_STATUS(atk) = st;
    st[0x38] = 1; *(int32_t *)(st + 0x1C) = 1;                                     /* another active status */
    st[STATUS_SIZE + 0x38] = 1; *(int32_t *)(st + STATUS_SIZE + 0x1C) = B12_K_BOOST;
    *(uint8_t **)(st + STATUS_SIZE) = boo; *(uint32_t *)(st + STATUS_SIZE + 0x44) = 7;
    t_b12_attacker = atk;
    CHECK(b12_filter(other, 1) == 1 && b12_filter(atk, 1) == 0 && b12_filter(boo, 1) == 0 && b12_filter(boo, 0) == 1,
          "filter 130: the attacker and its booster are excluded, other cards pass");
    FC_VERSION(boo) = 8;
    CHECK(b12_filter(boo, 1) == 1, "filter 130: a booster that moved since (new version) is not the booster");
    t_b12_attacker = NULL;
    CHECK(b12_filter(atk, 1) == 1, "filter 130: no battle -> every card passes");

    /* action 530 */
    memset(l0, 0, sizeof l0); memset(first, 0, sizeof first); memset(called, 0, sizeof called); memset(eff, 0, sizeof eff);
    lists[0] = l0; *(uint8_t ***)(g + 0x6B0 + 0xD80 + 0xBB0) = lists;
    *(int32_t *)(l0 + 0xC) = 1; *(uint8_t **)(l0 + 0x18) = first; LIVE(first) = called; CARD_ZONE(called) = 4;
    *(void **)EFFECT_CTX(g) = ability; *(int32_t *)(EFFECT_CTX(g) + 8) = 3; *(int32_t *)(eff + 0x6C) = 2;
    memset(nact, 0, sizeof nact); *(void **)(nact + 0x1B0) = ability; *(int32_t *)(nact + 0xD50) = 3;
    g_b12_rep.act = NULL; t_b12_next_n = 0;
    b12_repeat_request(eff);
    b12_next_hook(nact);
    CHECK(t_b12_next_n == 1 && *(int32_t *)(nact + 0xD50) == 1 && !g_b12_rep.pending,
          "530: a called card -> the act continues at step 2 (step index 1 before the game's increment)");
    CARD_ZONE(called) = 20; *(int32_t *)(nact + 0xD50) = 3;
    b12_repeat_request(eff);
    b12_next_hook(nact);
    CHECK(*(int32_t *)(nact + 0xD50) == 3, "530: the chosen card is not on RC (not called) -> no repeat");
    CARD_ZONE(called) = 4; *(int32_t *)(l0 + 0xC) = 0;
    b12_repeat_request(eff);
    b12_next_hook(nact);
    CHECK(*(int32_t *)(nact + 0xD50) == 3, "530: nothing chosen -> no repeat");
    *(int32_t *)(l0 + 0xC) = 1; *(void **)(nact + 0x1B0) = other;
    b12_repeat_request(eff);
    b12_next_hook(nact);
    CHECK(*(int32_t *)(nact + 0xD50) == 3 && !g_b12_rep.pending, "530: another ability's act does not take the repeat");
    *(void **)(nact + 0x1B0) = ability; *(int32_t *)(eff + 0x6C) = 4;
    b12_repeat_request(eff);
    b12_next_hook(nact);
    CHECK(*(int32_t *)(nact + 0xD50) == 3, "530: a target after this step is refused");
    *(int32_t *)(eff + 0x6C) = 2;
    for (i = 0; i < 12; i++) { *(int32_t *)(nact + 0xD50) = 3; b12_repeat_request(eff); b12_next_hook(nact); }
    CHECK(g_b12_rep.count == B12_REPEAT_MAX && *(int32_t *)(nact + 0xD50) == 3, "530: at most 8 repeats per activation");
    *(int32_t *)(nact + 0xD50) = 0;
    b12_next_hook(nact);
    CHECK(g_b12_rep.count == 0, "530: the repeat count starts again with a new activation");

    g_test_game = NULL; memset(&g_b12_rep, 0, sizeof g_b12_rep); g_b12_logs = 0;
    firecore_orig = fc0; disp_orig = dp0; fire_event_src = fs0; battle_attacker = ba0; b12_lock_orig = lo0; b12_next_orig = no0;
    g_b12_lock_ok = lock_ok0; g_b12_repeat_ok = rep_ok0; g_e5_layout_ok = e5ok0; g_b3_boost_ok = boost0;
    g_b3_choice_ok = choice0;
}
