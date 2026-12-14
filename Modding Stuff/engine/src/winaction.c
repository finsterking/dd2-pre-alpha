/* ---- v10.6.87: "you win the game" (winaction.c, ours) ---------------------------------------------------------------
 * #included from vgdd2_engine.c after nounlock.c (uses game, RVA, GUARDED, CHECK, elog, g_test_game, LIVE, FC_ID,
 * FC_PLAYER, CARD_ZONE, game_allocator; replay.c's rp_turbo / rp_turbo_ok / rp_loop_app; bigrooms.c's rm_near_stub /
 * rm_write).
 *
 * BT15/000 Star-vader, "Omega" Glendios #0: {AUTO}(VC) LB5: at the beginning of your main phase (event 58), if the number of
 * locked cards your opponent has is five or more (step condition kind 7 on zone 0x10065: zone low 0x65 = the opponent's
 * locked cards, qualifier case 0x1400b7d59), you win the game. Text only until 10.6.87 (user 2026-11-06).
 *   action 901   the effect's player wins: the opponent's fighter gets the game's lost flag (fighter +0x99E0, all that set_lost
 *                0x140136720 writes; written here directly, so replay.c's set_lost replacement does not record it as a loss
 *                outside the rules: a replay repeats it through the same ability) and the end reason g+0x33CE the way the
 *                rules judge writes it (0x1400d7f2d: from player 0's side, 1 WinDamage when player 0 wins, 8 LoseDamage when
 *                player 0 loses). The fight then ends the way a surrender does: the fight's state 4 (0x1402d4c9c) sees the flag.
 *                Fighters: the player handle table g+0x620 (0x38 each), fighter_of 0x1400549b0 (as the menu surrender
 *                0x1401a7508 and replay.c). Give the effect a target that always exists (0x210000 this unit) so it runs.
 *
 * v10.6.123 (user 2026-11-15: "can we add an animation when glendios activates its AUTO win to show that same animation that
 * plays when you attack with vanguard when the opponent is at 5 damage and no guards?"): the win waits for a finishing
 * attack. What a lethal, unguarded vanguard hit shows (RE 2026-11-15, details in cards/bt15/_data/glendios_win_animation.md):
 *   - FightBtlDamageStep state 5 (0x1400d1ba0) queues the hit exactly as for any other hit: anim_queue 0x14034b060(
 *     anim_mgr 0x1400c51e0(), kind, req), req +0x3C = card_attack_type 0x140276870 (master +0x58), +0x40 the attacker,
 *     +0x48 the attacked card (+0x00 / +0x24 / +0x54 = -1, the rest 0); kind 0 = hit with no guardian
 *     (FightAnimActAttackNoGuard, vtable 0x14072d958, vf37 0x1400fe0c0), 2 = hit through guardians (GuardFailed, vf37
 *     0x1400fd4e0), 1 = not hit (GuardSuccess). The kind comes from the hit flag (0x14014d840) and the defender's guardian
 *     count (zone 7, 0x140133b60) only: nothing there looks at the damage.
 *   - the one lethal-only piece is the fighter's FINISHING CUT-IN: both hit acts call 0x1400fcd00 on their first update
 *     (VC attacker on a VC target), which asks the fighter line table (game +0x5B0, 0x28 per player) through 0x140113780 /
 *     0x1401135a0 for an attack line; for an attack request only "finishing" rows (+0x84 set) can match, and only when the
 *     attacking card is the deck's cover copy (card id bit 31 and the deck cover 0x1402ce620 = its number) AND the
 *     defender's damage (fighter +0x65C, 0x140134540) == fighter_damage_limit 0x140135750 - 1 (the test at 0x140113709).
 *     Then the cut-in (portrait + voice line, FightUI 0x1401acec0 -> 0x140193930) shows and the hit waits for it.
 *   - nothing else: no other camera, slow motion or anim kind. After the hit come the damage check (its trigger effect is
 *     skipped at limit - 1, 0x1401328ca), the rule check (FightActPhaseCheckTiming 0x1400d7e9c: damage >= limit -> set_lost
 *     + end reason 0x1400d7f2d) and the fight's end (Fight state 4, the result screen). The "pinch" fight music at
 *     damage >= limit - 1 is picked at a phase start (0x1400de727), not by the hit.
 * Action 901 now:
 *   1. makes an act of its own as a child of the resolving ability's task node (the dispatcher's first argument; the game's
 *      own effect acts are made the same way, e.g. FightActDraw 0x1402fb560): node task_parent 0x1400c23d0, 0x1A0 bytes
 *      from the game allocator, behavior_ctor 0x1400c6a00 (fight::FightActBehavior), vtable = a copy of FightActBehavior's
 *      (0x1406ea3f8: 39 slots and its RTTI locator) whose slot 38 (pure virtual there) is wa_act_update, task_add
 *      0x1404eee80, task_start 0x1404ef0f0. The act goes back to the dispatcher: FightActAbilityActivate state 7
 *      (0x14031c238) keeps its handle and waits while it lives (task_alive 0x1400c03c0 / the node has children), so the
 *      ability holds until the act ends. Its deleting dtor (slot 3 0x1400c6e20) is FightActBehavior's (frees 0x1A0).
 *   2. the act waits until the anim manager is idle (anim_busy(mgr, 1) == 0, at most WA_PRE_SECONDS), then queues the
 *      request state 5 builds, kind 0 (no guardian): attacker = the card running the ability (target 0x210000 = this unit,
 *      on VC; else the player's vanguard), attacked = the opponent's vanguard (vanguard_of 0x140135ed0, live card +0xD0).
 *      While it runs, the finishing cut-in's damage test passes for that opponent: the call at 0x140113710 goes (near stub)
 *      to wa_cutin_limit = damage + 1 for that fighter while the animation runs, else the game's limit. So the cut-in
 *      shows exactly when the same attack for game would show it (the attacking card is the deck's cover copy).
 *   3. when the manager is idle again (at most WA_MAX_SECONDS of logic steps, rate from app +0x16C) the win is applied
 *      (win_effect: the same two writes) and the act ends itself (vf36 = task_kill of its node); the ability resolves on and
 *      the fight ends as before.
 * Fallback = v10.6.122's immediate win: a layout check failed at start-up, a turbo frame (replay seek / speed MAX,
 * self-play at speed: rp_turbo / rp_turbo_ok), no anim manager, no vanguard on either side, the act cannot be made, or a
 * fault (GUARDED). A fighter that has already lost when the act ends (surrender, replay restart) = nothing is written.
 * Online / replays / spectating: both peers, a replay and a watcher resolve the same ability and run the same act; no
 * decision is asked while it waits (the ability holds the flow), and the win is the same writes at the same point of the
 * flow, so every side ends the fight the same way. Per-fight state: win_fight_reset (engine_fight_reset). */

#define WIN_ACTION 901
#define WIN_REASON_WIN_DAMAGE 1
#define WIN_REASON_LOSE_DAMAGE 8
#define WIN_FIGHTER_LOST 0x99E0
#define WIN_END_REASON 0x33CE

/* v10.6.123 */
#define WA_ACT_SIZE       0x1A0     /* fight::FightActBehavior; its deleting dtor frees this size (0x1400c6e9e) */
#define WA_ACT_FLAGS      0x280     /* act +0x198, as the dispatcher's own FightActDraw */
#define WA_VT_SLOTS       39
#define WA_VT_KILL        36        /* 0x1400c1f20: task_kill(act +0xE8) */
#define WA_VT_UPDATE      38        /* called by act_base_update 0x1400c7120 (slot 28) */
#define WA_REQ_SIZE       0xA0      /* anim request: state 5 fills 0x99 bytes, 0x1400f6960 copies up to +0x98 */
#define WA_KIND_NO_GUARD  0
#define WA_DAMAGE         0x65C     /* fighter: damage count (0x140134540) */
#define WA_PRE_SECONDS    3
#define WA_MAX_SECONDS    10

typedef void *(*WinFighterOfFn)(void *handle);
static WinFighterOfFn win_fighter_of;

typedef void *(*WaMgrFn)(void);
typedef uint8_t (*WaBusyFn)(void *mgr, uint8_t acts);
typedef void (*WaQueueFn)(void *mgr, int32_t kind, uint8_t *req);
typedef void *(*WaViewFn)(void *card);
typedef int32_t (*WaTypeFn)(void *card_id);
typedef uint8_t *(*WaVcFn)(void *fighter);
typedef void *(*WaMakeFn)(void *parent, uint16_t player);
typedef void (*WaKillFn)(uint8_t *act);
typedef int32_t (*WaLimitFn)(void *fighter);
typedef int (*WaTurboFn)(void);
typedef void *(*WaParentFn)(void **tmp, void *parent, const char *name);
typedef void *(*WaCtorFn)(void *mem, uint16_t player, uint32_t flags);
typedef void (*WaAddFn)(void *parent, void *child, void **tmp, void *alloc);
typedef void (*WaStartFn)(void *parent, void *child);
typedef void (*WaNodeKillFn)(void *node);

static int g_wa_ok;                         /* every layout checked: action 901 waits for the animation */
static int g_wa_cutin_ok;                   /* the finishing cut-in's limit call goes through wa_cutin_limit */
static void *g_wa_vt[1 + WA_VT_SLOTS];      /* [0] FightActBehavior's RTTI locator, [1..39] its slots, slot 38 ours */
static WaMgrFn wa_mgr;                      /* 0x1400c51e0 anim_mgr */
static WaBusyFn wa_busy;                    /* 0x14034aa60 anim_busy */
static WaQueueFn wa_queue;                  /* 0x14034b060 anim_queue */
static WaViewFn wa_view;                    /* 0x1400f8ee0 card_view */
static WaTypeFn wa_type;                    /* 0x140276870 card_attack_type(card +0x18) */
static WaVcFn wa_vc;                        /* 0x140135ed0 vanguard_of -> record (live card +0xD0) */
static WaMakeFn wa_make;                    /* wa_make_game (self test: a fake act) */
static WaKillFn wa_kill;                    /* wa_kill_game */
static WaLimitFn wa_limit;                  /* 0x140135750 fighter_damage_limit (as hooked by sealed.c) */
static WaTurboFn wa_turbo;                  /* wa_turbo_game */
static WaParentFn wa_parent;                /* 0x1400c23d0 */
static WaCtorFn wa_ctor;                    /* 0x1400c6a00 */
static WaAddFn wa_add;                      /* 0x1404eee80 */
static WaStartFn wa_start;                  /* 0x1404ef0f0 */
static WaNodeKillFn wa_node_kill;           /* 0x1404ea620 */

/* the one win waiting for its animation (the ability holds the flow, so there is never a second one) */
static struct {
    uint8_t *act;                           /* the wait act; NULL = nothing pending */
    uint8_t *attacker, *target;             /* live cards: the card running the ability, the opponent's vanguard */
    uint8_t *opp;                           /* the opponent's fighter (cut-in test) */
    uint16_t player;                        /* the effect's player = the winner */
    int phase;                              /* 0 waiting for the field to settle, 1 animation queued */
    int steps, pre_max, max;                /* logic steps in this phase, limits */
    int forcing;                            /* the finishing cut-in's damage test passes for `opp` */
} g_wa;

static uint8_t *win_fighter(uint8_t *g, uint16_t player)
{
    return g && win_fighter_of && player < 2 ? (uint8_t *)win_fighter_of(g + 0x620 + player * 0x38) : NULL;
}

/* the two writes; `player` = the effect's player (eff_hook's second argument); returns 1 when it applied */
static int win_effect(uint16_t player)
{
    int done = 0;
    GUARDED("action 901", {
        uint8_t *g = game();
        uint16_t opp = (uint16_t)((player & 1) ^ 1);
        uint8_t *loser = win_fighter(g, opp);
        if (g && loser) {
            loser[WIN_FIGHTER_LOST] = 1;
            *(uint16_t *)(g + WIN_END_REASON) = (uint16_t)(opp == 0 ? WIN_REASON_LOSE_DAMAGE : WIN_REASON_WIN_DAMAGE);
            elog("win the game: player %u wins by a card's ability (action 901), player %u lost", player & 1, opp);
            done = 1;
        } else {
            elog("win the game: no fighter for player %u (action 901 did nothing)", opp);
        }
    })
    return done;
}

/* ---- v10.6.123: the finishing animation first ------------------------------------------------------------------ */

static void win_fight_reset(void)                    /* engine_fight_reset */
{
    memset(&g_wa, 0, sizeof g_wa);
}

static int wa_fight_over(uint8_t *g)
{
    int k;
    for (k = 0; k < 2; k++) {
        uint8_t *f = win_fighter(g, (uint16_t)k);
        if (f && f[WIN_FIGHTER_LOST]) return 1;
    }
    return 0;
}

/* logic steps a second (app +0x16C, the rate the game loop runs the fight at) */
static int wa_rate(void)
{
    uint8_t *app = rp_loop_app;
    int r = 60;
    if (app) {
        float f = *(float *)(app + 0x16C);
        if (f > 0.0f && f < 1000.0f) r = (int)(f + 0.5f);
    }
    return r < 30 ? 30 : r > 240 ? 240 : r;
}

static int wa_turbo_game(void) { return rp_turbo || rp_turbo_ok(); }

static void wa_kill_game(uint8_t *act) { ((void (*)(uint8_t *))(*(void ***)act)[WA_VT_KILL])(act); }

static void wa_act_update(uint8_t *act);

/* the wait act under the resolving ability's node, the way the dispatcher makes FightActDraw (0x1402fb560) */
static void *wa_make_game(void *parent, uint16_t player)
{
    static const char name[] = "FightActWinAnimation";
    void *tmp = NULL, *node, *alloc = NULL, *mem = NULL;
    int made = 0;
    if (!parent) return NULL;
    node = wa_parent(&tmp, parent, name);
    if (!node) return NULL;
    __try {
        alloc = game_allocator();
        mem = alloc ? ((void *(*)(void *, size_t, void **))(*(void ***)alloc)[1])(alloc, WA_ACT_SIZE, &tmp) : NULL;
        if (mem) {
            wa_ctor(mem, player, WA_ACT_FLAGS);
            *(void **)mem = &g_wa_vt[1];
            g_wa.act = (uint8_t *)mem;               /* before task_start: an update from it is already ours */
            wa_add(node, mem, &tmp, alloc);
            wa_start(node, mem);
            made = 1;
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { made = 0; elog("win the game: a fault while making the wait act"); }
    if (!made) {                                     /* a child node left behind would hold the ability for ever */
        g_wa.act = NULL;
        wa_node_kill(node);
        return NULL;
    }
    return mem;
}

/* action 901 with its animation: the act (the dispatcher returns it, the ability waits for it) or NULL = not possible */
static void *wa_begin(void *parent, uint16_t player, uint8_t *targets)
{
    uint8_t *g = game(), *me, *opp, *rec, *atk = NULL, *tgt;
    void *act;
    int nt;
    if (!g_wa_ok || !g || player > 1) return NULL;
    if (wa_turbo()) { elog("win the game: fast-forward, no animation"); return NULL; }
    me = win_fighter(g, player);
    opp = win_fighter(g, (uint16_t)(player ^ 1));
    if (!me || !opp) return NULL;
    nt = targets ? *(int32_t *)(targets + 0xC) : 0;
    if (nt > 0 && *(uint8_t ***)(targets + 0x18)) atk = (*(uint8_t ***)(targets + 0x18))[0];
    if (!atk || CARD_ZONE(atk) != 1 || FC_PLAYER(atk) != player) {    /* this unit, on VC; else the vanguard */
        rec = wa_vc(me);
        atk = rec ? (uint8_t *)LIVE(rec) : NULL;
    }
    rec = wa_vc(opp);
    tgt = rec ? (uint8_t *)LIVE(rec) : NULL;
    if (!atk || !tgt || !wa_mgr()) { elog("win the game: no vanguard or no animation manager, the win at once"); return NULL; }
    if (g_wa.act) elog("win the game: an older wait act was gone, forgotten");
    memset(&g_wa, 0, sizeof g_wa);
    g_wa.player = player;
    g_wa.attacker = atk;
    g_wa.target = tgt;
    g_wa.opp = opp;
    g_wa.pre_max = WA_PRE_SECONDS * wa_rate();
    g_wa.max = WA_MAX_SECONDS * wa_rate();
    act = wa_make(parent, player);
    if (!act) { memset(&g_wa, 0, sizeof g_wa); elog("win the game: the wait act could not be made, the win at once"); return NULL; }
    g_wa.act = (uint8_t *)act;
    elog("win the game: player %u's card %u attacks the opponent's vanguard (card %u) first, the win when it has ended",
         player, FC_ID(atk), FC_ID(tgt));
    return act;
}

/* from eff_hook for action 901 (`parent` = the dispatcher's first argument, the ability's task node) */
static void *win_begin(void *parent, uint16_t player, uint8_t *targets)
{
    void *act = NULL;
    GUARDED("action 901 animation", act = wa_begin(parent, player, targets));
    if (!act) {
        g_wa.act = NULL;                             /* an act made before a fault ends itself unapplied */
        g_wa.forcing = 0;
        win_effect(player);
    }
    return act;
}

/* the win now (once): nothing is written when a fighter has already lost (surrender, replay restart) */
static void wa_apply(const char *why)
{
    uint8_t *g = game();
    uint16_t player = g_wa.player;
    g_wa.act = NULL;
    g_wa.forcing = 0;
    if (!g) return;
    if (wa_fight_over(g)) { elog("win the game: the fight is already decided (%s): action 901 writes nothing", why); return; }
    elog("win the game: %s", why);
    win_effect(player);
}

/* the hit request FightBtlDamageStep state 5 builds (0x1400d1c64..0x1400d1e4e), kind 0: hit with no guardian */
static void wa_play(void *mgr)
{
    uint8_t req[WA_REQ_SIZE];
    int32_t type = wa_type(g_wa.attacker + 0x18);    /* card_id_ref 0x140116540 = card +0x18 */
    memset(req, 0, sizeof req);
    *(int32_t *)(req + 0x00) = -1;
    *(int32_t *)(req + 0x24) = -1;
    *(int32_t *)(req + 0x3C) = type;
    *(uint8_t **)(req + 0x40) = g_wa.attacker;
    *(uint8_t **)(req + 0x48) = g_wa.target;
    *(int32_t *)(req + 0x54) = -1;
    wa_view(g_wa.target);
    g_wa.forcing = g_wa_cutin_ok;
    wa_queue(mgr, WA_KIND_NO_GUARD, req);
    elog("win the game: attack animation %d queued (card %u on card %u)", type, FC_ID(g_wa.attacker), FC_ID(g_wa.target));
}

/* one logic step of the wait act; 1 = done (the act ends) */
static int wa_step(uint8_t *act)
{
    uint8_t *g = game();
    void *mgr;
    if (!act || act != g_wa.act) return 1;           /* stale (fight reset, a fault at its start): end, write nothing */
    if (!g || wa_fight_over(g)) { wa_apply("a fighter lost while the animation waited"); return 1; }
    mgr = wa_mgr();
    if (!mgr) { wa_apply("the animation manager is gone, the win at once"); return 1; }
    g_wa.steps++;
    if (g_wa.phase == 0) {
        if (wa_busy(mgr, 1)) {
            if (g_wa.steps < g_wa.pre_max) return 0;
            wa_apply("the field did not settle in time, the win without the animation");
            return 1;
        }
        wa_play(mgr);
        g_wa.phase = 1;
        g_wa.steps = 0;
        return 0;
    }
    if (!wa_busy(mgr, 1)) { wa_apply("the attack animation has ended"); return 1; }
    if (g_wa.steps < g_wa.max) return 0;
    wa_apply("the animation ran past its time limit, the win at once");
    return 1;
}

/* vtable slot 38 of the wait act (act_base_update calls it once a logic step) */
static void wa_act_update(uint8_t *act)
{
    int done = 1;
    GUARDED("action 901 animation act", done = wa_step(act));
    if (!done) return;
    if (act && act == g_wa.act) wa_apply("a fault in the animation wait, the win at once");
    GUARDED("action 901 animation act end", wa_kill(act));
}

/* the call at 0x140113710 (finishing cut-in test of 0x1401135a0: damage == limit - 1): while the win's animation runs,
   the opponent's limit reads as damage + 1, so that test passes for that fighter only */
static int32_t wa_cutin_limit(void *fighter)
{
    int32_t lim = wa_limit(fighter);
    if (g_wa.forcing && g_wa.act && fighter && (uint8_t *)fighter == g_wa.opp)
        GUARDED("action 901 finishing cut-in", lim = *(int32_t *)((uint8_t *)fighter + WA_DAMAGE) + 1);
    return lim;
}

static int wa_call_to(uint64_t site, uint64_t target)
{
    uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_winaction(void)
{
    static const uint8_t fighter_of_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20};   /* 0x1400549b0 */
    /* v10.6.123: what the wait needs. FightBtlDamageStep state 5: the request stores (+0x40 attacker, +0x3C type,
       +0x48 attacked, base rbp-0x59), card_view, the queue call and the busy wait */
    static const uint8_t s5_atk[] = {0x48, 0x89, 0x45, 0xE7};                                    /* 0x1400d1cdf */
    static const uint8_t s5_type[] = {0x89, 0x45, 0xE3};                                         /* 0x1400d1cfe */
    static const uint8_t s5_tgt[] = {0x4C, 0x89, 0x7D, 0xEF};                                    /* 0x1400d1d01 */
    static const uint8_t s5_req[] = {0x4C, 0x8D, 0x45, 0xA7, 0x48, 0x8B, 0xC8};                  /* 0x1400d1e47 */
    static const uint8_t s5_busy[] = {0xB2, 0x01, 0x48, 0x8B, 0xC8};                             /* 0x1400d1e68 */
    static const uint8_t mgr_b[] = {0x40, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0x3D, 0x03, 0x82, 0xB3, 0x00};      /* 0x1400c51e0 */
    static const uint8_t busy_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};   /* 0x14034aa60 */
    static const uint8_t view_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20};   /* 0x1400f8ee0 */
    static const uint8_t type_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x19};          /* 0x140276870 */
    static const uint8_t idref_b[] = {0x48, 0x8D, 0x41, 0x18, 0xC3};                             /* 0x140116540 */
    static const uint8_t vc_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xD9, 0xB9, 0x01, 0x00, 0x00, 0x00};  /* 0x140135ed0 */
    /* making the act: task node, FightActBehavior ctor (+0x198 flags, +0x194 player), its vtable, delete size, task add / start */
    static const uint8_t parent_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x56, 0x57, 0x41, 0x56};   /* 0x1400c23d0 */
    static const uint8_t ctor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x4C, 0x24, 0x08, 0x55, 0x56, 0x57, 0x41, 0x56,
                                     0x41, 0x57};                                                 /* 0x1400c6a00 */
    static const uint8_t ctor_st[] = {0x89, 0xAF, 0x98, 0x01, 0x00, 0x00, 0x66, 0x44, 0x89, 0xB7, 0x94, 0x01, 0x00, 0x00};   /* 0x1400c6b20 */
    static const uint8_t dtor_sz[] = {0xBA, 0xA0, 0x01, 0x00, 0x00};                             /* 0x1400c6e9e */
    static const uint8_t add_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};    /* 0x1404eee80 */
    static const uint8_t start_b[] = {0x48, 0x8B, 0x0D, 0xA9, 0xC1, 0xE3, 0x0C, 0xE9, 0x84, 0xEB, 0x01, 0x00};          /* 0x1404ef0f0 */
    static const uint8_t nkill_b[] = {0x48, 0x85, 0xC9, 0x74, 0x0F, 0x48, 0x8B, 0xD1, 0x48, 0x8B, 0x0D, 0x71, 0x0C, 0xE4, 0x0C};  /* 0x1404ea620 */
    static const uint8_t akill_b[] = {0x48, 0x85, 0xC9, 0x74, 0x0C, 0x48, 0x8B, 0x89, 0xE8, 0x00, 0x00, 0x00};          /* 0x1400c1f20 */
    /* the ability waits for the act the dispatcher returns: activate state 7 (node = act +0xE8 as the parent, the act's
       handle -> +0x128 / +0x130, task_alive), effect_act_build and table_effect_dispatch hand rax back unchanged */
    static const uint8_t st7_node[] = {0x49, 0x8B, 0x96, 0xE8, 0x00, 0x00, 0x00};                 /* 0x14031c213 */
    static const uint8_t st7_wait[] = {0x48, 0x85, 0xC0, 0x74, 0x1D, 0x48, 0x8B, 0x88, 0xA8, 0x00, 0x00, 0x00, 0x49, 0x89,
                                       0x8E, 0x28, 0x01, 0x00, 0x00, 0x0F, 0x10, 0x80, 0xB0, 0x00, 0x00, 0x00, 0x41, 0x0F,
                                       0x11, 0x86, 0x30, 0x01, 0x00, 0x00, 0x49, 0x8D, 0x8E, 0x28, 0x01, 0x00, 0x00};   /* 0x14031c238 */
    static const uint8_t eab_call[] = {0xFF, 0x90, 0x50, 0x01, 0x00, 0x00, 0x4C, 0x8B, 0xF0};    /* 0x1400aba01 */
    static const uint8_t eab_ret[] = {0x49, 0x8B, 0xC6};                                         /* 0x1400abb12 */
    static const uint8_t ted_ret[] = {0x48, 0x8B, 0x5C, 0x24, 0x50};                             /* 0x1400afdb0 */
    /* the finishing cut-in's damage test in 0x1401135a0 (0x140113709..0x140113728) */
    static const uint8_t cut_b[] = {0x48, 0x8B, 0x4E, 0x10, 0x48, 0x8B, 0x09, 0xE8, 0x3B, 0x20, 0x02, 0x00, 0x48, 0x8B, 0x4E,
                                    0x10, 0x8D, 0x58, 0xFF, 0x48, 0x8B, 0x09, 0xE8, 0x1C, 0x0E, 0x02, 0x00, 0x3B, 0xC3, 0x74,
                                    0xA5};
    static const uint8_t dmg_b[] = {0x8B, 0x81, 0x5C, 0x06, 0x00, 0x00, 0xC3};                    /* 0x140134540 */
    uint8_t **vt = (uint8_t **)RVA(0x1406ea3f8), *lea = RVA(0x1400c6a25);
#define WA_SAME(a, b) (memcmp(RVA(a), (b), sizeof(b)) == 0)

    win_fighter_of = (WinFighterOfFn)RVA(0x1400549b0);
    if (memcmp(RVA(0x1400549b0), fighter_of_bytes, sizeof fighter_of_bytes) != 0) {
        elog("v10.6.87 win action: unexpected bytes at fighter_of 0x1400549b0, action 901 OFF");
        win_fighter_of = NULL;
        return;
    }
    wa_mgr = (WaMgrFn)RVA(0x1400c51e0);
    wa_busy = (WaBusyFn)RVA(0x14034aa60);
    wa_queue = (WaQueueFn)RVA(0x14034b060);
    wa_view = (WaViewFn)RVA(0x1400f8ee0);
    wa_type = (WaTypeFn)RVA(0x140276870);
    wa_vc = (WaVcFn)RVA(0x140135ed0);
    wa_limit = (WaLimitFn)RVA(0x140135750);
    wa_parent = (WaParentFn)RVA(0x1400c23d0);
    wa_ctor = (WaCtorFn)RVA(0x1400c6a00);
    wa_add = (WaAddFn)RVA(0x1404eee80);
    wa_start = (WaStartFn)RVA(0x1404ef0f0);
    wa_node_kill = (WaNodeKillFn)RVA(0x1404ea620);
    wa_make = wa_make_game;
    wa_kill = wa_kill_game;
    wa_turbo = wa_turbo_game;
    g_wa_ok = WA_SAME(0x1400d1cdf, s5_atk) && WA_SAME(0x1400d1cfe, s5_type) && WA_SAME(0x1400d1d01, s5_tgt) &&
              WA_SAME(0x1400d1e47, s5_req) && WA_SAME(0x1400d1e68, s5_busy) &&
              wa_call_to(0x1400d1cf6, 0x140276870) && wa_call_to(0x1400d1d05, 0x1400f8ee0) &&
              wa_call_to(0x1400d1e4e, 0x14034b060) && wa_call_to(0x1400d1e63, 0x1400c51e0) &&
              wa_call_to(0x1400d1e6d, 0x14034aa60) && wa_call_to(0x1400d1cee, 0x140116540) &&
              WA_SAME(0x1400c51e0, mgr_b) && WA_SAME(0x14034aa60, busy_b) && WA_SAME(0x1400f8ee0, view_b) &&
              WA_SAME(0x140276870, type_b) && RVA(0x140276870)[0x45] == 0x8B && RVA(0x140276870)[0x46] == 0x41 &&
              RVA(0x140276870)[0x47] == 0x58 && WA_SAME(0x140116540, idref_b) && WA_SAME(0x140135ed0, vc_b) &&
              WA_SAME(0x1400c23d0, parent_b) && WA_SAME(0x1400c6a00, ctor_b) && WA_SAME(0x1400c6b20, ctor_st) &&
              WA_SAME(0x1400c6e9e, dtor_sz) && WA_SAME(0x1404eee80, add_b) && WA_SAME(0x1404ef0f0, start_b) &&
              WA_SAME(0x1404ea620, nkill_b) && WA_SAME(0x1400c1f20, akill_b) &&
              lea[0] == 0x48 && lea[1] == 0x8D && lea[2] == 0x05 && lea + 7 + *(int32_t *)(lea + 3) == (uint8_t *)vt &&
              vt[3] == RVA(0x1400c6e20) && vt[28] == RVA(0x1400c7120) && vt[WA_VT_KILL] == RVA(0x1400c1f20) &&
              vt[37] == RVA(0x1400c8570) && vt[WA_VT_UPDATE] == RVA(0x140602824) && vt[-1] != NULL &&
              WA_SAME(0x14031c213, st7_node) && wa_call_to(0x14031c233, 0x1400ab600) && WA_SAME(0x14031c238, st7_wait) &&
              wa_call_to(0x14031c261, 0x1400c03c0) && WA_SAME(0x1400aba01, eab_call) && WA_SAME(0x1400abb12, eab_ret) &&
              wa_call_to(0x1400afdab, 0x1402f5140) && WA_SAME(0x1400afdb0, ted_ret);
    if (g_wa_ok) {
        memcpy(g_wa_vt, vt - 1, sizeof g_wa_vt);
        g_wa_vt[1 + WA_VT_UPDATE] = (void *)wa_act_update;
    }
    if (g_wa_ok && WA_SAME(0x140113709, cut_b) && WA_SAME(0x140134540, dmg_b)) {
        uint8_t *stub = rm_near_stub((void *)wa_cutin_limit), call[5] = {0xE8};
        uint8_t *site = RVA(0x140113710);
        if (stub) {
            *(int32_t *)(call + 1) = (int32_t)(stub - (site + 5));
            g_wa_cutin_ok = rm_write(site, call, sizeof call);
        }
    }
#undef WA_SAME
    elog("v10.6.87 win action: action 901 on; v10.6.123 finishing animation %s, finishing cut-in %s",
         g_wa_ok ? "on" : "OFF (the game's code differs: the win at once)", g_wa_cutin_ok ? "on" : "off");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static uint8_t t_win_f0[0x9A00], t_win_f1[0x9A00];
static void *t_win_fighter_of(void *handle)
{
    uint8_t *g = g_test_game;
    if (!g) return NULL;
    if ((uint8_t *)handle == g + 0x620) return t_win_f0;
    if ((uint8_t *)handle == g + 0x620 + 0x38) return t_win_f1;
    return NULL;
}

static uint8_t t_wa_act[0x200], t_wa_rec0[0xE0], t_wa_rec1[0xE0], t_wa_c0[0x100], t_wa_c1[0x100], t_wa_mgr[0x10];
static uint8_t t_wa_req[WA_REQ_SIZE];
static int t_wa_busy_v, t_wa_queued, t_wa_kind, t_wa_made, t_wa_kills, t_wa_turbo_v, t_wa_make_fails, t_wa_no_mgr;
static void *t_wa_parent_seen;
static void *t_wa_mgr_fn(void) { return t_wa_no_mgr ? NULL : t_wa_mgr; }
static uint8_t t_wa_busy_fn(void *mgr, uint8_t acts) { (void)mgr; (void)acts; return (uint8_t)t_wa_busy_v; }
static void t_wa_queue_fn(void *mgr, int32_t kind, uint8_t *req)
{
    (void)mgr;
    t_wa_queued++; t_wa_kind = kind;
    memcpy(t_wa_req, req, sizeof t_wa_req);
}
static void *t_wa_view_fn(void *card) { return card; }
static int32_t t_wa_type_fn(void *id) { return *(uint32_t *)id == 17600u ? 147 : 1; }
static uint8_t *t_wa_vc_fn(void *fighter) { return fighter == t_win_f0 ? t_wa_rec0 : fighter == t_win_f1 ? t_wa_rec1 : NULL; }
static void *t_wa_make_fn(void *parent, uint16_t player)
{
    (void)player;
    t_wa_parent_seen = parent;
    if (t_wa_make_fails) return NULL;
    t_wa_made++;
    return t_wa_act;
}
static void t_wa_kill_fn(uint8_t *act) { if (act == t_wa_act) t_wa_kills++; }
static int32_t t_wa_limit_fn(void *fighter) { (void)fighter; return 6; }
static int t_wa_turbo_fn(void) { return t_wa_turbo_v; }

static void self_test_winaction(void)
{
    static uint8_t g[0x4000], targets[0x20], parent[8];
    WinFighterOfFn f0 = win_fighter_of;
    uint8_t *tg0 = g_test_game, *list[1];
    int ok0 = g_wa_ok, cut0 = g_wa_cutin_ok, i, okq;
    WaMgrFn m0 = wa_mgr; WaBusyFn b0 = wa_busy; WaQueueFn q0 = wa_queue; WaViewFn v0 = wa_view; WaTypeFn ty0 = wa_type;
    WaVcFn vc0 = wa_vc; WaMakeFn mk0 = wa_make; WaKillFn k0 = wa_kill; WaLimitFn l0 = wa_limit; WaTurboFn tu0 = wa_turbo;
    uint8_t *site = RVA(0x140113710), *stub;
    elog("win action self test");
    /* start-up: the layouts of this exe are as expected, the act's vtable, the cut-in call */
    CHECK(g_wa_ok, "v10.6.123: every layout the finishing animation needs is as expected");
    CHECK(g_wa_vt[1 + WA_VT_UPDATE] == (void *)wa_act_update && g_wa_vt[1 + 28] == (void *)RVA(0x1400c7120) &&
          g_wa_vt[1 + WA_VT_KILL] == (void *)RVA(0x1400c1f20) && g_wa_vt[1 + 3] == (void *)RVA(0x1400c6e20) &&
          g_wa_vt[0] == ((void **)RVA(0x1406ea3f8))[-1],
          "v10.6.123: the wait act = FightActBehavior's vtable (+ RTTI locator) with slot 38 ours");
    stub = site[0] == 0xE8 ? site + 5 + *(int32_t *)(site + 1) : NULL;
    CHECK(g_wa_cutin_ok && stub && stub[0] == 0xFF && stub[1] == 0x25 && *(void **)(stub + 6) == (void *)wa_cutin_limit,
          "v10.6.123: the finishing cut-in's limit call (0x140113710) goes to wa_cutin_limit");

    memset(g, 0, sizeof g); memset(t_win_f0, 0, sizeof t_win_f0); memset(t_win_f1, 0, sizeof t_win_f1);
    g_test_game = g; win_fighter_of = t_win_fighter_of;
    CHECK(win_effect(0) == 1 && t_win_f1[WIN_FIGHTER_LOST] == 1 && t_win_f0[WIN_FIGHTER_LOST] == 0 &&
          *(uint16_t *)(g + WIN_END_REASON) == WIN_REASON_WIN_DAMAGE,
          "action 901 by player 0: player 1 lost, reason 1 (WinDamage, player 0's side)");
    memset(t_win_f1, 0, sizeof t_win_f1);
    CHECK(win_effect(1) == 1 && t_win_f0[WIN_FIGHTER_LOST] == 1 && t_win_f1[WIN_FIGHTER_LOST] == 0 &&
          *(uint16_t *)(g + WIN_END_REASON) == WIN_REASON_LOSE_DAMAGE,
          "action 901 by player 1: player 0 lost, reason 8 (LoseDamage, player 0's side)");
    win_fighter_of = NULL;
    CHECK(win_effect(0) == 0, "no fighter_of: nothing happens");
    win_fighter_of = t_win_fighter_of;

    /* v10.6.123: the wait, with fake game functions. Glendios (17600) on player 0's VC, the opponent's vanguard 5000 */
    wa_mgr = t_wa_mgr_fn; wa_busy = t_wa_busy_fn; wa_queue = t_wa_queue_fn; wa_view = t_wa_view_fn; wa_type = t_wa_type_fn;
    wa_vc = t_wa_vc_fn; wa_make = t_wa_make_fn; wa_kill = t_wa_kill_fn; wa_limit = t_wa_limit_fn; wa_turbo = t_wa_turbo_fn;
    g_wa_ok = 1; g_wa_cutin_ok = 1;
#define T_WA_RESET() do { memset(t_win_f0, 0, sizeof t_win_f0); memset(t_win_f1, 0, sizeof t_win_f1); \
        *(uint16_t *)(g + WIN_END_REASON) = 0; win_fight_reset(); t_wa_busy_v = 0; t_wa_queued = 0; t_wa_kind = -1; \
        t_wa_made = 0; t_wa_kills = 0; t_wa_turbo_v = 0; t_wa_make_fails = 0; t_wa_no_mgr = 0; t_wa_parent_seen = NULL; \
        memset(t_wa_req, 0, sizeof t_wa_req); } while (0)
    memset(t_wa_c0, 0, sizeof t_wa_c0); memset(t_wa_c1, 0, sizeof t_wa_c1);
    memset(t_wa_rec0, 0, sizeof t_wa_rec0); memset(t_wa_rec1, 0, sizeof t_wa_rec1);
    *(uint32_t *)(t_wa_c0 + 0x18) = 17600; *(uint16_t *)(t_wa_c0 + 0x20) = 1; *(uint16_t *)(t_wa_c0 + 0xC) = 0;
    *(uint32_t *)(t_wa_c1 + 0x18) = 5000; *(uint16_t *)(t_wa_c1 + 0x20) = 1; *(uint16_t *)(t_wa_c1 + 0xC) = 1;
    *(void **)(t_wa_rec0 + 0xD0) = t_wa_c0; *(void **)(t_wa_rec1 + 0xD0) = t_wa_c1;
    list[0] = t_wa_c0;
    memset(targets, 0, sizeof targets);
    *(int32_t *)(targets + 0xC) = 1; *(uint8_t ***)(targets + 0x18) = list;

    T_WA_RESET();
    t_wa_turbo_v = 1;
    CHECK(win_begin(parent, 0, targets) == NULL && t_wa_made == 0 && t_win_f1[WIN_FIGHTER_LOST] == 1 &&
          *(uint16_t *)(g + WIN_END_REASON) == WIN_REASON_WIN_DAMAGE, "fast-forward: no act, the win at once");
    T_WA_RESET();
    g_wa_ok = 0;
    CHECK(win_begin(parent, 0, targets) == NULL && t_wa_made == 0 && t_win_f1[WIN_FIGHTER_LOST] == 1,
          "layout check failed: the win at once (v10.6.122)");
    g_wa_ok = 1;
    T_WA_RESET();
    t_wa_make_fails = 1;
    CHECK(win_begin(parent, 0, targets) == NULL && t_win_f1[WIN_FIGHTER_LOST] == 1 && !g_wa.act,
          "the act cannot be made: the win at once");
    T_WA_RESET();
    t_wa_no_mgr = 1;
    CHECK(win_begin(parent, 0, targets) == NULL && t_wa_made == 0 && t_win_f1[WIN_FIGHTER_LOST] == 1,
          "no anim manager: the win at once");
    T_WA_RESET();
    *(void **)(t_wa_rec1 + 0xD0) = NULL;
    CHECK(win_begin(parent, 0, targets) == NULL && t_wa_made == 0 && t_win_f1[WIN_FIGHTER_LOST] == 1,
          "the opponent has no vanguard: the win at once");
    *(void **)(t_wa_rec1 + 0xD0) = t_wa_c1;

    /* the normal path: the act is returned, the win waits for the field, the animation, then comes */
    T_WA_RESET();
    *(int32_t *)(t_win_f1 + WA_DAMAGE) = 2;          /* the opponent has 2 damage */
    t_wa_busy_v = 1;
    CHECK(win_begin(parent, 0, targets) == t_wa_act && t_wa_made == 1 && t_wa_parent_seen == parent &&
          g_wa.act == t_wa_act && g_wa.attacker == t_wa_c0 && g_wa.target == t_wa_c1 && g_wa.opp == t_win_f1 &&
          t_win_f1[WIN_FIGHTER_LOST] == 0 && *(uint16_t *)(g + WIN_END_REASON) == 0,
          "action 901: the wait act is made under the ability's node and returned, nothing written yet");
    g_wa.pre_max = 4; g_wa.max = 6;
    wa_act_update(t_wa_act); wa_act_update(t_wa_act);
    CHECK(t_wa_queued == 0 && t_win_f1[WIN_FIGHTER_LOST] == 0 && t_wa_kills == 0 && g_wa.phase == 0,
          "the anim manager is busy: the attack waits, no win yet");
    CHECK(wa_cutin_limit(t_win_f1) == 6, "no forced cut-in before the animation is queued");
    t_wa_busy_v = 0;
    wa_act_update(t_wa_act);
    okq = t_wa_queued == 1 && t_wa_kind == WA_KIND_NO_GUARD && *(int32_t *)(t_wa_req + 0x3C) == 147 &&
          *(uint8_t **)(t_wa_req + 0x40) == t_wa_c0 && *(uint8_t **)(t_wa_req + 0x48) == t_wa_c1 &&
          *(int32_t *)(t_wa_req + 0x00) == -1 && *(int32_t *)(t_wa_req + 0x24) == -1 && *(int32_t *)(t_wa_req + 0x54) == -1 &&
          t_wa_req[0x50] == 0 && *(int32_t *)(t_wa_req + 0x98) == 0;
    CHECK(okq && g_wa.phase == 1 && t_win_f1[WIN_FIGHTER_LOST] == 0 && t_wa_kills == 0,
          "idle: the hit request is queued (kind 0, attack type of 17600, Glendios on the opponent's vanguard), no win yet");
    CHECK(wa_cutin_limit(t_win_f1) == 3 && wa_cutin_limit(t_win_f0) == 6,
          "while it runs the opponent's limit reads damage + 1 (finishing cut-in), the other fighter's stays");
    t_wa_busy_v = 1;
    for (i = 0; i < 3; i++) wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 0 && t_wa_kills == 0 && g_wa.act == t_wa_act, "the animation runs: no win yet");
    t_wa_busy_v = 0;
    wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 1 && t_win_f0[WIN_FIGHTER_LOST] == 0 &&
          *(uint16_t *)(g + WIN_END_REASON) == WIN_REASON_WIN_DAMAGE && t_wa_kills == 1 && !g_wa.act && !g_wa.forcing,
          "the animation has ended: the win (player 1 lost, reason 1) and the act ends itself");
    CHECK(wa_cutin_limit(t_win_f1) == 6, "the cut-in limit is the game's again");
    wa_act_update(t_wa_act);
    CHECK(t_wa_kills == 2 && t_wa_queued == 1, "a late update of the ended act: it only ends again, nothing is queued");

    /* limits and fallbacks inside the wait */
    T_WA_RESET();
    t_wa_busy_v = 1;
    win_begin(parent, 0, targets);
    g_wa.pre_max = 3; g_wa.max = 5;
    for (i = 0; i < 2; i++) wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 0, "the field busy: still waiting below its limit");
    wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 1 && t_wa_queued == 0 && t_wa_kills == 1 && !g_wa.act,
          "the field never settles: the win without the animation at the limit");
    T_WA_RESET();
    win_begin(parent, 1, NULL);                      /* player 1's turn, no target list: the vanguard attacks */
    g_wa.pre_max = 3; g_wa.max = 5;
    wa_act_update(t_wa_act);
    CHECK(t_wa_queued == 1 && *(uint8_t **)(t_wa_req + 0x40) == t_wa_c1 && *(uint8_t **)(t_wa_req + 0x48) == t_wa_c0 &&
          *(int32_t *)(t_wa_req + 0x3C) == 1, "player 1's win, no targets: its vanguard attacks player 0's vanguard");
    t_wa_busy_v = 1;
    for (i = 0; i < 4; i++) wa_act_update(t_wa_act);
    CHECK(t_win_f0[WIN_FIGHTER_LOST] == 0, "a stuck animation: still waiting below the limit");
    wa_act_update(t_wa_act);
    CHECK(t_win_f0[WIN_FIGHTER_LOST] == 1 && *(uint16_t *)(g + WIN_END_REASON) == WIN_REASON_LOSE_DAMAGE &&
          t_wa_kills == 1 && !g_wa.act, "a stuck animation: the win at the time limit (player 0 lost, reason 8)");
    T_WA_RESET();
    list[0] = t_wa_c1;                               /* a target that is not the player's own VC card: the vanguard */
    win_begin(parent, 0, targets);
    wa_act_update(t_wa_act);
    CHECK(*(uint8_t **)(t_wa_req + 0x40) == t_wa_c0, "a target not on the player's VC: the player's vanguard attacks");
    list[0] = t_wa_c0;
    T_WA_RESET();
    t_wa_busy_v = 1;
    win_begin(parent, 0, targets);
    wa_act_update(t_wa_act);
    t_win_f0[WIN_FIGHTER_LOST] = 1; *(uint16_t *)(g + WIN_END_REASON) = 14;   /* player 0 conceded meanwhile */
    wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 0 && *(uint16_t *)(g + WIN_END_REASON) == 14 && t_wa_kills == 1 && !g_wa.act,
          "a fighter lost while waiting (concede): nothing is written, the act ends");
    T_WA_RESET();
    t_wa_busy_v = 1;
    win_begin(parent, 0, targets);
    t_wa_no_mgr = 1;
    wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 1 && t_wa_kills == 1, "the anim manager is gone: the win at once");
    T_WA_RESET();
    win_begin(parent, 0, targets);
    win_fight_reset();
    wa_act_update(t_wa_act);
    CHECK(t_win_f1[WIN_FIGHTER_LOST] == 0 && t_wa_kills == 1 && !g_wa.act && wa_cutin_limit(t_win_f1) == 6,
          "fight setup forgets the wait: a stale act ends without writing");
#undef T_WA_RESET
    win_fight_reset();
    g_wa_ok = ok0; g_wa_cutin_ok = cut0;
    wa_mgr = m0; wa_busy = b0; wa_queue = q0; wa_view = v0; wa_type = ty0; wa_vc = vc0; wa_make = mk0; wa_kill = k0;
    wa_limit = l0; wa_turbo = tu0;
    g_test_game = tg0; win_fighter_of = f0;
}
