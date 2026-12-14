/* ---- DZ-LBT02 worker E4 (engine v10.6.67): trigger check / power -----------------------------------------------------
 * #included by vgdd2_engine.c after the last card module. Numbers of this module: events 630-639, conditions 1190-1199,
 * actions 570-579, statuses 538-543, dynamic numbers 185-189, history 285-289, filters 165-169, event high half
 * 0x10C-0x10D. USED: action 570 / status 538, event 630, dynamic number 185. Everything else is reserved and keeps the
 * game's default (events 631-639 never match; actions 571-579 go to the game's effect dispatcher; conditions, filters,
 * history types and high halves of this range are not dispatched here at all).
 *
 *   action 570  status 538 on the targets (generic status case, like the game's 237): on your player card (target
 *               0x260001, CONT, e.g. duration 0x80000 "during your turn"): "the [Power] increase of the trigger effects
 *               of your trigger units of race R gets +N": N = effect amount (status +0x20), R = effect amount2 (status
 *               +0x24, status_build copies effect +0x70 there through 0x1402f9190; 0 = any race, i.e. the game's own 237).
 *               The game's trigger power is sub_1401270d0(card) = master +0x44 + status_sum(player card, 0x22) during
 *               the drive step + status_sum(player card, 0x78 = 120, action 237): no per-card test, so 237 raised every
 *               trigger. NEW mid hook at 0x140127161 (start of that function's second piece: both gates - trigger type
 *               != 0 and sub_1401333b0(fighter, type) - have passed, rsi = the trigger card (live), rbp = its owner's
 *               fighter, edi = the power so far): edi += the active 538 entries of the owner's player card whose race
 *               the card has (race / race2, sub_1402779a0 = the game's record filter 7). All 8 callers (critical, draw,
 *               heal, stand, front, over trigger acts, the UI / AI estimate) see it. DZ-LBT02/006 RaiZ:BlaZ, Folia #0
 *               (amount 5000, amount2 89 <Dragoroid>).
 *   event 630   "an additional trigger effect of the trigger units revealed for your drive check" (DZ-LBT02/024 Frigid
 *               Night Gospel, Heidemarie, the drop bullet): a {Drop} AUTO row (circle 9, kind 2) with trigger event 630
 *               is never triggered by an event (nothing fires 630; the dispatcher refuses it). Instead the trigger check
 *               resolves it AS one of the trigger's effects: fight::FightActPhaseTriggerCheck (update 0x1400cb720, 22
 *               states) state 7 picks, once per "resolve the trigger effects" round (act+0x1a8 < sub_140133770 = 1, or
 *               the value of status 53 "trigger effects twice"), the trigger type act (states 8-13: critical, draw,
 *               heal, stand, front, over), which resolves the trigger's own effects. NEW mid hook at 0x1400cbee2 (state 7,
 *               a round is left; act +0x120 = frames in this state): on the round's first frame, for a DRIVE check
 *               (act +0x19a bit 0: the drive step creates the act with flags 0x10000, the damage step with 0), a card in
 *               the trigger zone (act +0x1a0) with a trigger type (sub_140277520) whose effects are allowed
 *               (sub_1401333b0(fighter, type), as the trigger acts check), the hook looks through the checking
 *               player's drop (query zone 7) for a table ability (vtable 0x140802630) with trigger event 630 and circle 9
 *               whose step-0 conditions hold (vtable slot 29 condition_list_eval(ability, record, 0, 0, 0): first
 *               table_ability_can_trigger, then the conditions - exactly what activate_next_step asks for step 0). The
 *               first such ability is resolved right there, before the trigger's own effects, the way the over trigger
 *               resolves its "additional effect" (sub_140329ff0): clear the ability store (0x14014c350), spawn
 *               fight::FightActAbilityActivate (ctor 0x14031a390(mem 0x11c0, player, ability, card record), task setup
 *               0x1400c14b0 / 0x1400c23d0 "FightActAbilityActivate" / game_alloc slot 1 / 0x1404eee80 / 0x1404ef0f0,
 *               child handle -> act +0x128/+0x130), keep state 7 (resume at the function's exit 0x1400ccdff) while
 *               task_alive(act +0x128), then clear the store again and let state 7 continue to the trigger type act.
 *               Rules: the additional trigger effect is one of that trigger's effects (CR: trigger effects in any order,
 *               additional ones included); offering it FIRST, with "you may", gives every useful order (a Heidemarie
 *               called by it can get a front trigger's power and be chosen for the trigger's power; nothing a trigger
 *               effect does makes the call possible later). Several Heidemarie in the drop = one additional effect per
 *               round (the first eligible one; a second copy would fail "if you do not have Heidemarie on your RC"
 *               anyway once one is called). Damage checks never get it.
 *   number 185  the ORIGINAL Shield of the card discarded for this cost: the game's 170 ("the original Shield of the card
 *               put into the drop", per_x_amount case 170: ability store type 4, last card, sub_140116480 = master shield,
 *               0 for a card with flag 0x400) with the query of the game's dynamic 113 ("cards discarded for this cost":
 *               store type 2, flags 0x20) on the same store (hist+0xD80: +0x17CC count, +0x17D8 records; matcher
 *               0x140150910), last card of the last matching record. Use it as the AMOUNT of a plain power effect
 *               (action 1: per_x_amount returns resolve_number(amount) for action 1, like numbers 139/140): DZ-LBT02/053
 *               Snowdome Folklore, Irstoire. 186-189 reserved (0).
 * Every game structure used is memcmp-checked at install (g_l4_tp_ok / g_l4_tc_ok / g_l4_shield_ok); on a mismatch the
 * value is off and logged (538 adds nothing, 630 is never resolved, 185 reads 0). Everything runs under GUARDED. */

#define L4_ACT_TRIG_RACE    570
#define L4_K_TRIG_RACE      538
#define L4_EV_ADDITIONAL    630
#define L4_NUM_DISCARD_SHIELD 185
#define L4_CIRCLE_DROP      9
#define L4_QZONE_DROP       7         /* card query zone of the drop */
#define L4_ROW              0x48      /* FightTableAbility: the ability row is copied here */
#define L4_STORE_CTX        0xD80     /* game+0x6B0 +: the ability store (list +0x17C0: +0xC count, +0x18 records) */
#define L4_DROP_MAX         0x40

typedef uint8_t (*L4RaceFn)(void *id, int32_t race);                       /* 0x1402779a0: master race / race2 */
typedef int32_t (*L4TypeFn)(void *id);                                     /* 0x140277520: trigger type */
typedef uint8_t (*L4TrigOkFn)(void *fighter, int32_t type);                /* 0x1401333b0 */
typedef int32_t (*L4ShieldFn)(void *card);                                 /* 0x140116480: original Shield */
typedef void *(*L4AbilityAtFn)(void *card, int32_t index, uint8_t flag);   /* 0x1401156b0 card_ability_at */
typedef uint8_t (*L4CondEvalFn)(void *ability, uint8_t *rec, void *a3, void *a4, int32_t step);   /* vtable slot 29 */
typedef uint8_t (*L4AliveFn)(void *handle);                                /* 0x1400c03c0 task_alive */
typedef void (*L4ClearFn)(void *store);                                    /* 0x14014c350 ability_store_clear */
typedef void *(*L4RootFn)(void);                                           /* 0x1400c14b0 */
typedef void *(*L4ParentFn)(void **tmp, void *root, const char *name);     /* 0x1400c23d0 */
typedef void *(*L4CtorFn)(void *mem, uint16_t player, void *ability, uint8_t *card_ref);   /* 0x14031a390 */
typedef void (*L4AddFn)(void *parent, void *child, void **tmp, void *alloc);   /* 0x1404eee80 */
typedef void (*L4StartFn)(void *parent, void *child);                      /* 0x1404ef0f0 */
typedef int (*L4SpawnFn)(uint8_t *act, void *ability, void *card);
typedef int (*L4DropFn)(uint16_t player, void **out, int max);

static int g_l4_tp_ok, g_l4_tc_ok, g_l4_shield_ok, g_l4_logs;
static L4RaceFn l4_race;
static L4TypeFn l4_trig_type;
static L4TrigOkFn l4_trig_ok;
static L4ShieldFn l4_orig_shield;
static L4AbilityAtFn l4_ability_at;
static L4AliveFn l4_alive;
static L4ClearFn l4_store_clear_fn;
static L4RootFn l4_task_root;
static L4ParentFn l4_task_parent;
static L4CtorFn l4_activate_ctor;
static L4AddFn l4_task_add;
static L4StartFn l4_task_start;
static L4SpawnFn l4_spawn;
static L4DropFn l4_drop_cards;
static uint8_t *g_l4_table_vtbl;          /* fight::FightTableAbility vtable 0x140802630 */
static const char *g_l4_activate_name;    /* the game's "FightActAbilityActivate" 0x1408144c0 */
static uint8_t (*l4_step0_ok)(void *ability, uint8_t *rec);
static struct { uint8_t *act; int32_t round; int running; void *card; } g_l4_tc;

static void l4_log(const char *fmt, ...)
{
    char buf[256];
    va_list ap;
    if (g_l4_logs >= 200) return;
    g_l4_logs++;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    elog("%s", buf);
}

static void l4_fight_reset(void)                 /* engine_fight_reset */
{
    memset(&g_l4_tc, 0, sizeof g_l4_tc);
    g_l4_logs = 0;
}

/* ---- action 570 / status 538 ----------------------------------------------------------------------------------- */

static int32_t lbt02_e4_status_kind(int16_t action)
{
    return action == L4_ACT_TRIG_RACE ? L4_K_TRIG_RACE : 0;
}

/* the extra trigger power a trigger card gets from the active 538 entries on its owner's player card */
static int32_t l4_trigger_bonus(uint8_t *card, uint8_t *fighter)
{
    uint8_t *pc, *e;
    int i, n;
    int32_t s = 0;
    if (!card || !fighter || !g_l4_tp_ok) return 0;
    pc = PLAYER_CARD(fighter);
    if (!pc) return 0;
    n = FC_STATUS_N(pc);
    e = FC_STATUS(pc);
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE) {
        int32_t race;
        if (!e[0x38] || *(int32_t *)(e + 0x1C) != L4_K_TRIG_RACE) continue;
        race = *(int32_t *)(e + 0x24);
        if (race > 0 && !l4_race(card + 0x18, race)) continue;
        s += *(int32_t *)(e + 0x20);
    }
    return s;
}

static void l4_trigger_power_cb(Regs *r)
{
    static void *last_card;
    static int32_t last_add;
    GUARDED("DZ-LBT02 E4 trigger power (status 538)", {
        uint8_t *card = (uint8_t *)r->rsi;
        int32_t add = l4_trigger_bonus(card, (uint8_t *)r->rbp);
        if (add) {
            r->rdi = (uint64_t)(uint32_t)((int32_t)(uint32_t)r->rdi + add);
            if (card != last_card || add != last_add)   /* the UI asks every frame: log changes only */
                l4_log("DZ-LBT02 E4: status 538: trigger card %u gets %+d trigger power", FC_ID(card), add);
        }
        last_card = card; last_add = add;
    })
}

/* ---- number 185 ------------------------------------------------------------------------------------------------ */

/* the original Shield of the last card discarded for this cost (ability store type 2, flags 0x20), 0 if none */
static int l4_discard_shield(void *ctx)
{
    uint8_t *g = game(), *store, **recs, *last = NULL, q[0x58];
    int i, n;
    if (!g || !ctx || !g_l4_shield_ok) return 0;
    store = g + 0x6B0 + L4_STORE_CTX;
    n = *(int32_t *)(store + 0x17CC);
    recs = *(uint8_t ***)(store + 0x17D8);
    if (!recs || n <= 0 || n > 0x400) return 0;
    memset(q, 0, sizeof q);
    *(uint16_t *)q = OWNER((uint8_t *)ctx);           /* as the game's dynamic 113 */
    *(uint16_t *)(q + 2) = 2;                         /* record type 2: discarded */
    *(uint32_t *)(q + 0x10) = 0x20;                   /* for a cost */
    for (i = 0; i < n; i++) {
        int c;
        if (!recs[i] || !rec_match(recs[i], q)) continue;
        c = HREC_COUNT(recs[i]);
        if (c > 0 && c <= 0x40 && HREC_CARDS(recs[i])) last = HREC_CARDS(recs[i]) + (size_t)(c - 1) * REC_SIZE;
    }
    if (!last || !LIVE(last)) return 0;
    return l4_orig_shield(LIVE(last));
}

static int lbt02_e4_number(void *ctx, int value)
{
    int r = 0;
    if (value != L4_NUM_DISCARD_SHIELD) return 0;     /* 186-189 reserved */
    GUARDED("DZ-LBT02 E4 number 185", r = l4_discard_shield(ctx));
    l4_log("DZ-LBT02 E4: number 185 (original Shield of the card discarded for this cost) = %d", r);
    return r;
}

/* ---- event 630 ------------------------------------------------------------------------------------------------- */

/* From disp_hook for events 630-639: 630 is resolved by the trigger check itself, never through an event. */
static uint8_t lbt02_e4_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)ev; (void)extra; (void)list;
    return 0;
}

static uint8_t l4_step0_ok_game(void *ability, uint8_t *rec)
{
    L4CondEvalFn f = (L4CondEvalFn)(*(void ***)ability)[29];
    return f(ability, rec, NULL, NULL, 0);
}

/* the checking player's drop cards (live) through the game's card query */
static int l4_drop_cards_game(uint16_t player, void **out, int max)
{
    static uint8_t q[0x700];
    static void *buf[0xB8];
    CardList list;
    int i, n = 0;
    cq_init(q);
    *(uint16_t *)q = player;
    cq_zone(q, L4_QZONE_DROP, -1);
    memset(&list, 0, sizeof list);
    list.alloc = game_allocator();
    list.cap = 0xB8;
    list.data = buf;
    cq_collect(q, &list);
    for (i = 0; i < list.count && i < 0xB8 && n < max; i++)
        if (list.data[i]) out[n++] = list.data[i];
    return n;
}

/* is this ability object a table row "{Drop} AUTO with trigger event 630"? */
static int l4_is_additional_row(uint8_t *ab)
{
    int k, nt;
    if (!ab || *(uint8_t **)ab != g_l4_table_vtbl) return 0;
    if (*(int32_t *)(ab + L4_ROW + 0x0C) != 1 || *(uint32_t *)(ab + L4_ROW + 0x10) != L4_CIRCLE_DROP) return 0;
    nt = *(int32_t *)(ab + 0x84);
    if (nt <= 0 || nt > 3) return 0;
    for (k = 0; k < nt; k++)
        if (*(uint16_t *)(ab + 0x88 + 0x34 * k + 0xC) == L4_EV_ADDITIONAL) return 1;
    return 0;
}

/* the first additional-trigger-effect ability in `player`'s drop whose step 0 can run now; *card = its card */
static void *l4_find_additional(uint16_t player, void **card)
{
    void *cards[L4_DROP_MAX];
    int i, j, n = l4_drop_cards(player, cards, L4_DROP_MAX);
    for (i = 0; i < n; i++) {
        uint8_t *c = (uint8_t *)cards[i], rec[0xBA0];
        int na = *(int32_t *)(c + 0x9C);
        if (na <= 0 || na > 16) continue;
        for (j = 0; j < na; j++) {
            uint8_t *ab = (uint8_t *)l4_ability_at(c, j, 0);
            if (!l4_is_additional_row(ab)) continue;
            rec_init(rec, c);
            if (!l4_step0_ok(ab, rec)) {
                l4_log("DZ-LBT02 E4: event 630 row of card %u (ability %d): step 0 conditions false", FC_ID(c), j);
                continue;
            }
            *card = c;
            return ab;
        }
    }
    return NULL;
}

static void l4_store_clear(void)
{
    uint8_t *g = game();
    if (g) l4_store_clear_fn(g + 0x6B0 + L4_STORE_CTX);
}

/* fight::FightActAbilityActivate for `ability` of `card`, as the child task of the trigger check act (the over
   trigger's additional effect sub_140329ff0 does the same with its own card) */
static int l4_spawn_game(uint8_t *act, void *ability, void *card)
{
    uint8_t ref[0xBA0];
    void *tmp = NULL, *parent, *alloc, *mem, *child;
    rec_init(ref, card);
    parent = l4_task_parent(&tmp, l4_task_root(), g_l4_activate_name);
    alloc = game_allocator();
    if (!parent || !alloc) return 0;
    mem = ((void *(*)(void *, size_t, void **))(*(void ***)alloc)[1])(alloc, 0x11C0, &tmp);
    if (!mem) return 0;
    child = l4_activate_ctor(mem, ACT_PLAYER(act), ability, ref);
    if (!child) return 0;
    l4_task_add(parent, child, &tmp, alloc);
    l4_task_start(parent, child);
    *(uint64_t *)(act + 0x128) = *(uint64_t *)((uint8_t *)child + 0xA8);
    memcpy(act + 0x130, (uint8_t *)child + 0xB0, 16);
    return 1;
}

/* state 7 of the trigger check, a round left: 1 = stay in state 7 this frame (resume at the function's exit) */
static int l4_trigger_check_step(uint8_t *act)
{
    uint8_t *g = game(), *card, *f;
    int32_t frame, round, type;
    uint16_t player;
    void *ab, *src = NULL;
    if (!act || !g || !g_l4_tc_ok) return 0;
    frame = *(int32_t *)(act + 0x120);
    round = *(int32_t *)(act + 0x1A8);
    if (g_l4_tc.running && g_l4_tc.act == act) {
        if (frame > 0 && round == g_l4_tc.round) {
            if (l4_alive(act + 0x128)) return 1;
            g_l4_tc.running = 0;
            l4_store_clear();
            l4_log("DZ-LBT02 E4: event 630 (card %u) resolved, the trigger's own effects follow",
                   g_l4_tc.card ? FC_ID(g_l4_tc.card) : 0);
            return 0;
        }
        g_l4_tc.running = 0;                          /* stale (a new act at the same address) */
    }
    if (frame != 0) return 0;
    if (!(*(uint16_t *)(act + 0x19A) & 1)) return 0;  /* drive checks only */
    card = *(uint8_t **)(act + 0x1A0);
    player = ACT_PLAYER(act);
    if (!card || player > 1) return 0;
    type = l4_trig_type(card + 0x18);
    if (type < 1 || type > 6) return 0;
    f = (uint8_t *)fighter_of(g + (player + 0x1C) * 0x38);
    if (!f || !l4_trig_ok(f, type)) return 0;
    ab = l4_find_additional(player, &src);
    if (!ab) return 0;
    l4_store_clear();
    if (!l4_spawn(act, ab, src)) {
        l4_log("DZ-LBT02 E4: event 630 (card %u): the activation could not be created", FC_ID(src));
        return 0;
    }
    g_l4_tc.act = act; g_l4_tc.round = round; g_l4_tc.running = 1; g_l4_tc.card = src;
    l4_log("DZ-LBT02 E4: drive check trigger %u (type %d, round %d): additional trigger effect of card %u first",
           FC_ID(card), type, round, FC_ID(src));
    return 1;
}

static void l4_trigger_check_cb(Regs *r)
{
    int stay = 0;
    GUARDED("DZ-LBT02 E4 trigger check (event 630)", stay = l4_trigger_check_step((uint8_t *)r->r14));
    if (stay) r->resume = (uint64_t)RVA(0x1400ccdff);
}

/* ---- install -------------------------------------------------------------------------------------------------- */

static int l4_call_to(uint64_t at, uint64_t target)
{
    uint8_t *p = RVA(at);
    return p[0] == 0xE8 && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_lbt02_e4(void)
{
    /* trigger power 0x140127161: mov [rsp+0x30],r14; movzx ebx,word [rax+0x33d8]; mov r14d,[rax+0x33ec] */
    static const uint8_t tp_bytes[] = {0x4c, 0x89, 0x74, 0x24, 0x30, 0x0f, 0xb7, 0x98, 0xd8, 0x33, 0x00, 0x00, 0x44, 0x8b,
                                       0xb0, 0xec, 0x33, 0x00, 0x00};
    static const uint8_t tp_rsi[] = {0x48, 0x8b, 0xf1};                                  /* 0x1401270e4 mov rsi,rcx */
    static const uint8_t tp_rbp[] = {0x48, 0x8b, 0xe8};                                  /* 0x140127142 mov rbp,rax */
    static const uint8_t tp_120[] = {0x48, 0x8b, 0xcd, 0xe8, 0xcf, 0xc6, 0x00, 0x00, 0x45, 0x33, 0xc0, 0xba, 0x78, 0x00,
                                     0x00, 0x00};                                         /* 0x140127199 */
    static const uint8_t tp_end[] = {0x03, 0xf8, 0x8b, 0xc7};                            /* 0x1401271b6 add edi,eax; mov eax,edi */
    static const uint8_t race_bytes[] = {0x44, 0x8b, 0xc2, 0x8b, 0x11, 0x48, 0x8b, 0x0d};  /* 0x1402779a0 */
    /* trigger check state 7 0x1400cbee2: mov ebx,0xe; mov rcx,[r14+0x1a0]; test rcx,rcx  (then je 0x1400cbf91) */
    static const uint8_t tc_bytes[] = {0xbb, 0x0e, 0x00, 0x00, 0x00, 0x49, 0x8b, 0x8e, 0xa0, 0x01, 0x00, 0x00, 0x48, 0x85,
                                       0xc9};
    static const uint8_t tc_round[] = {0x41, 0x39, 0x86, 0xa8, 0x01, 0x00, 0x00, 0x7c, 0x0a};   /* 0x1400cbecf cmp [r14+0x1a8],eax; jl */
    static const uint8_t tc_next[] = {0x8b, 0xd3, 0x49, 0x8b, 0xce, 0xff, 0x90, 0x28, 0x01, 0x00, 0x00};   /* 0x1400cbf94 */
    static const uint8_t tc_exit[] = {0x48, 0x8b, 0x9c, 0x24, 0xd0, 0x17, 0x00, 0x00};   /* 0x1400ccdff */
    static const uint8_t ctor_vt[] = {0x48, 0x8d, 0x05, 0xe6, 0xe1, 0x4e, 0x00};         /* 0x14031a3bb lea rax,[vtbl Activate] */
    static const uint8_t over_n[] = {0x48, 0x8b, 0x89, 0xa0, 0x01, 0x00, 0x00, 0x39, 0xb9, 0x9c, 0x00, 0x00, 0x00};   /* 0x14032a00c */
    static const uint8_t alive_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xd9};   /* 0x1400c03c0 */
    /* activate_next_step asks step conditions as vtable slot 29 (+0xe8) (ability, record, 0, 0, step) */
    static const uint8_t step_cond[] = {0x48, 0x8b, 0x8b, 0xb0, 0x01, 0x00, 0x00, 0x45, 0x33, 0xc9, 0x45, 0x33, 0xc0, 0x48,
                                        0x8b, 0x01, 0x4c, 0x8b, 0x90, 0xe8, 0x00, 0x00, 0x00};   /* 0x14031af30 */
    static const char act_name[] = "FightActAbilityActivate";
    /* number 185: the store list and the game's dynamic 113 query (type 2, flags 0x20) */
    static const uint8_t st_n[] = {0x8b, 0x83, 0xcc, 0x17, 0x00, 0x00};                  /* 0x14014c79d */
    static const uint8_t st_r[] = {0x48, 0x8b, 0x83, 0xd8, 0x17, 0x00, 0x00};            /* 0x14014c7b9 */
    static const uint8_t q113[] = {0xb9, 0x02, 0x00, 0x00, 0x00, 0x66, 0x89, 0x4d, 0x92, 0xc7, 0x45, 0xa0, 0x20, 0x00,
                                   0x00, 0x00};                                           /* 0x140317c51 */
    static const uint8_t shield_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x41, 0x5c};   /* 0x140116480 */

    l4_race = (L4RaceFn)RVA(0x1402779a0);
    l4_trig_type = (L4TypeFn)RVA(0x140277520);
    l4_trig_ok = (L4TrigOkFn)RVA(0x1401333b0);
    l4_orig_shield = (L4ShieldFn)RVA(0x140116480);
    l4_ability_at = (L4AbilityAtFn)RVA(0x1401156b0);
    l4_alive = (L4AliveFn)RVA(0x1400c03c0);
    l4_store_clear_fn = (L4ClearFn)RVA(0x14014c350);
    l4_task_root = (L4RootFn)RVA(0x1400c14b0);
    l4_task_parent = (L4ParentFn)RVA(0x1400c23d0);
    l4_activate_ctor = (L4CtorFn)RVA(0x14031a390);
    l4_task_add = (L4AddFn)RVA(0x1404eee80);
    l4_task_start = (L4StartFn)RVA(0x1404ef0f0);
    l4_spawn = l4_spawn_game;
    l4_drop_cards = l4_drop_cards_game;
    l4_step0_ok = l4_step0_ok_game;
    g_l4_table_vtbl = RVA(0x140802630);
    g_l4_activate_name = (const char *)RVA(0x1408144c0);

    g_l4_tp_ok = memcmp(RVA(0x1401270e4), tp_rsi, sizeof tp_rsi) == 0 && memcmp(RVA(0x140127142), tp_rbp, sizeof tp_rbp) == 0 &&
                 memcmp(RVA(0x140127199), tp_120, sizeof tp_120) == 0 && memcmp(RVA(0x1401271b6), tp_end, sizeof tp_end) == 0 &&
                 memcmp(RVA(0x1402779a0), race_bytes, sizeof race_bytes) == 0;
    if (g_l4_tp_ok)
        g_l4_tp_ok = mid_hook("trigger power (DZ-LBT02 E4 status 538)", RVA(0x140127161), tp_bytes, sizeof tp_bytes,
                              l4_trigger_power_cb);
    if (!g_l4_tp_ok) elog("DZ-LBT02 E4: trigger power layout differs, status 538 (action 570) adds nothing");

    g_l4_tc_ok = memcmp(RVA(0x1400cbecf), tc_round, sizeof tc_round) == 0 &&
                 memcmp(RVA(0x1400cbf94), tc_next, sizeof tc_next) == 0 &&
                 memcmp(RVA(0x1400ccdff), tc_exit, sizeof tc_exit) == 0 &&
                 memcmp(RVA(0x14031a3bb), ctor_vt, sizeof ctor_vt) == 0 &&
                 memcmp(RVA(0x14032a00c), over_n, sizeof over_n) == 0 &&
                 memcmp(RVA(0x1400c03c0), alive_bytes, sizeof alive_bytes) == 0 &&
                 memcmp(RVA(0x14031af30), step_cond, sizeof step_cond) == 0 &&
                 memcmp(g_l4_activate_name, act_name, sizeof act_name) == 0 &&
                 l4_call_to(0x14032a0f0, 0x14031a390) && l4_call_to(0x14032a10e, 0x1404eee80) &&
                 l4_call_to(0x14032a119, 0x1404ef0f0) && l4_call_to(0x14032a09b, 0x1400c14b0) &&
                 l4_call_to(0x14032a0b2, 0x1400c23d0) && l4_call_to(0x14032a198, 0x14014c350) &&
                 l4_call_to(0x14032a054, 0x1401156b0);
    if (g_l4_tc_ok)
        g_l4_tc_ok = mid_hook("trigger check state 7 (DZ-LBT02 E4 event 630)", RVA(0x1400cbee2), tc_bytes, sizeof tc_bytes,
                              l4_trigger_check_cb);
    if (!g_l4_tc_ok) elog("DZ-LBT02 E4: trigger check layout differs, event 630 (additional trigger effects) is off");

    g_l4_shield_ok = memcmp(RVA(0x14014c79d), st_n, sizeof st_n) == 0 && memcmp(RVA(0x14014c7b9), st_r, sizeof st_r) == 0 &&
                     memcmp(RVA(0x140317c51), q113, sizeof q113) == 0 &&
                     memcmp(RVA(0x140116480), shield_bytes, sizeof shield_bytes) == 0 &&
                     rec_match == (RecMatchFn)RVA(0x140150910);
    if (!g_l4_shield_ok) elog("DZ-LBT02 E4: ability store layout differs, number 185 reads 0");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */

static uint8_t t_l4_race(void *id, int32_t race) { return (uint8_t)(*(uint32_t *)id == 17093u && (race == 89 || race == 57)); }
static int t_l4_alive_n, t_l4_spawn_n, t_l4_clear_n, t_l4_step0_r = 1, t_l4_drop_n, t_l4_trig_ok_r = 1;
static int32_t t_l4_type = 1;
static void *t_l4_spawn_ab, *t_l4_spawn_card, *t_l4_drop[4], *t_l4_fighter;
static uint8_t *t_l4_ab_of[4][2];
static int32_t t_l4_type_fn(void *id) { (void)id; return t_l4_type; }
static uint8_t t_l4_trig_ok_fn(void *f, int32_t type) { (void)f; (void)type; return (uint8_t)t_l4_trig_ok_r; }
static uint8_t t_l4_alive_fn(void *h) { (void)h; return (uint8_t)(t_l4_alive_n-- > 0); }
static void t_l4_clear(void *s) { (void)s; t_l4_clear_n++; }
static int t_l4_spawn_fn(uint8_t *act, void *ab, void *card) { (void)act; t_l4_spawn_n++; t_l4_spawn_ab = ab; t_l4_spawn_card = card; return 1; }
static int t_l4_drop_fn(uint16_t p, void **out, int max)
{
    int i;
    (void)p;
    for (i = 0; i < t_l4_drop_n && i < max; i++) out[i] = t_l4_drop[i];
    return i;
}
static void *t_l4_ability_at(void *card, int32_t idx, uint8_t flag)
{
    int i;
    (void)flag;
    for (i = 0; i < 4; i++) if (t_l4_drop[i] == card) return idx >= 0 && idx < 2 ? t_l4_ab_of[i][idx] : NULL;
    return NULL;
}
static uint8_t t_l4_step0(void *ab, uint8_t *rec) { (void)ab; (void)rec; return (uint8_t)t_l4_step0_r; }
static void *t_l4_fighter_of(void *slot) { (void)slot; return t_l4_fighter; }
static void *t_l4_rec_init(uint8_t *dst, void *live) { memset(dst, 0, REC_SIZE); LIVE(dst) = live; return dst; }
static uint8_t t_l4_rec_match(uint8_t *rec, uint8_t *q)
{
    return (uint8_t)(*(uint16_t *)rec == *(uint16_t *)(q + 2) && (*(uint32_t *)(rec + 0xBC8) & *(uint32_t *)(q + 0x10)) &&
                     *(uint16_t *)(rec + 0xC) == *(uint16_t *)q);
}
static int32_t t_l4_shield(void *card) { return *(int32_t *)((uint8_t *)card + 0x40); }

static void t_l4_row(uint8_t *ab, uint8_t *vt, int circle, uint16_t ev)
{
    memset(ab, 0, 0x200);
    *(uint8_t **)ab = vt;
    *(int32_t *)(ab + L4_ROW + 0x0C) = 1;
    *(uint32_t *)(ab + L4_ROW + 0x10) = (uint32_t)circle;
    *(int32_t *)(ab + 0x84) = 1;
    *(uint16_t *)(ab + 0x88 + 0xC) = ev;
}

static void self_test_lbt02_e4(void)
{
    static uint8_t g[0x4000], fighter[0x9A20], pc[0x100], st[4 * STATUS_SIZE], card[0x100], other[0x100], act[0x400],
        drop[3][0x100], ab[4][0x200], vt[8], ctx[REC_SIZE], hrec[3][0xBD8], dcard[2][REC_SIZE], live[2][0x100], eff[0x90];
    static uint8_t *recs[3];
    Regs r;
    int i;
    FighterFn fo0 = fighter_of; RecInitFn ri0 = rec_init; RecMatchFn rm0 = rec_match;
    L4RaceFn ra0 = l4_race; L4TypeFn ty0 = l4_trig_type; L4TrigOkFn to0 = l4_trig_ok; L4ShieldFn sh0 = l4_orig_shield;
    L4AbilityAtFn aa0 = l4_ability_at; L4AliveFn al0 = l4_alive; L4ClearFn cl0 = l4_store_clear_fn; L4SpawnFn sp0 = l4_spawn;
    L4DropFn dr0 = l4_drop_cards; uint8_t (*s00)(void *, uint8_t *) = l4_step0_ok; uint8_t *vt0 = g_l4_table_vtbl;
    int tp0 = g_l4_tp_ok, tc0 = g_l4_tc_ok, sh_ok0 = g_l4_shield_ok;
    elog("self test: DZ-LBT02 E4 (action 570 / status 538, event 630, number 185)");
    CHECK(g_l4_tp_ok && RVA(0x140127161)[0] == 0xFF, "DZ-LBT02 E4: trigger power mid hook 0x140127161 installed (layout matched)");
    CHECK(g_l4_tc_ok && RVA(0x1400cbee2)[0] == 0xFF, "DZ-LBT02 E4: trigger check state 7 mid hook 0x1400cbee2 installed (layout matched)");
    CHECK(g_l4_shield_ok, "DZ-LBT02 E4: ability store + dynamic 113 layout matched (number 185)");
    CHECK(lbt02_e4_status_kind(570) == 538 && lbt02_e4_status_kind(571) == 0 && lbt02_e4_status_kind(237) == 0,
          "570 -> status 538, 571-579 keep the game's dispatcher");
    {
        uint8_t e570[0x90];
        memset(e570, 0, sizeof e570); *(int16_t *)(e570 + 0x68) = 570;
        CHECK(status_of_effect(e570) == 538, "status_of_effect: action 570 builds status 538 (CONT path)");
    }

    l4_race = t_l4_race; l4_trig_type = t_l4_type_fn; l4_trig_ok = t_l4_trig_ok_fn; l4_orig_shield = t_l4_shield;
    l4_ability_at = t_l4_ability_at; l4_alive = t_l4_alive_fn; l4_store_clear_fn = t_l4_clear; l4_spawn = t_l4_spawn_fn;
    l4_drop_cards = t_l4_drop_fn; l4_step0_ok = t_l4_step0; g_l4_table_vtbl = vt; fighter_of = t_l4_fighter_of;
    rec_init = t_l4_rec_init; rec_match = t_l4_rec_match;
    g_l4_tp_ok = g_l4_tc_ok = g_l4_shield_ok = 1;
    memset(g, 0, sizeof g); g_test_game = g;

    /* 538: +amount for trigger cards of race amount2 (0 = any), active entries only, owner's player card */
    memset(fighter, 0, sizeof fighter); memset(pc, 0, sizeof pc); memset(st, 0, sizeof st);
    memset(card, 0, sizeof card); memset(other, 0, sizeof other);
    PLAYER_CARD(fighter) = pc; FC_STATUS_N(pc) = 4; FC_STATUS(pc) = st;
    *(uint32_t *)(card + 0x18) = 17093; *(uint32_t *)(other + 0x18) = 17024;
    st[0x38] = 1; *(int32_t *)(st + 0x1C) = 538; *(int32_t *)(st + 0x20) = 5000; *(int32_t *)(st + 0x24) = 89;
    st[STATUS_SIZE + 0x38] = 1; *(int32_t *)(st + STATUS_SIZE + 0x1C) = 120; *(int32_t *)(st + STATUS_SIZE + 0x20) = 10000;
    st[2 * STATUS_SIZE + 0x38] = 0; *(int32_t *)(st + 2 * STATUS_SIZE + 0x1C) = 538; *(int32_t *)(st + 2 * STATUS_SIZE + 0x20) = 7000;
    st[3 * STATUS_SIZE + 0x38] = 1; *(int32_t *)(st + 3 * STATUS_SIZE + 0x1C) = 538; *(int32_t *)(st + 3 * STATUS_SIZE + 0x20) = 1000;
    CHECK(l4_trigger_bonus(card, fighter) == 6000, "538: a <Dragoroid> trigger gets the race entry + the any-race entry (inactive / 120 not counted)");
    CHECK(l4_trigger_bonus(other, fighter) == 1000, "538: a trigger of another race gets only the any-race entry");
    memset(&r, 0, sizeof r); r.rsi = (uint64_t)card; r.rbp = (uint64_t)fighter; r.rdi = 0xFFFFFFFF00002710ull;
    l4_trigger_power_cb(&r);
    CHECK(r.rdi == 10000 + 6000 && !r.resume, "538: the mid hook adds to edi (the power so far), zero-extended, no resume");
    r.rsi = (uint64_t)other; r.rdi = 10000; *(int32_t *)(st + 3 * STATUS_SIZE + 0x1C) = 539;
    l4_trigger_power_cb(&r);
    CHECK(r.rdi == 10000, "538: nothing for a trigger of another race (status 539 is not 538)");
    r.rsi = 0; l4_trigger_power_cb(&r);
    CHECK(r.rdi == 10000, "538: no card -> unchanged");
    g_l4_tp_ok = 0; r.rsi = (uint64_t)card;
    l4_trigger_power_cb(&r);
    CHECK(r.rdi == 10000, "538: layout check failed -> unchanged");
    g_l4_tp_ok = 1;

    /* 185: original Shield of the last card discarded for this cost (type 2 + flag 0x20, owner = ability owner) */
    memset(ctx, 0, sizeof ctx); OWNER(ctx) = 1;
    memset(hrec, 0, sizeof hrec); memset(dcard, 0, sizeof dcard); memset(live, 0, sizeof live);
    for (i = 0; i < 3; i++) recs[i] = hrec[i];
    *(int32_t *)(g + 0x6B0 + L4_STORE_CTX + 0x17CC) = 3; *(uint8_t ***)(g + 0x6B0 + L4_STORE_CTX + 0x17D8) = recs;
    *(uint16_t *)hrec[0] = 4; *(uint16_t *)(hrec[0] + 0xC) = 1; *(uint32_t *)(hrec[0] + 0xBC8) = 0x20;   /* put into drop */
    HREC_COUNT(hrec[0]) = 1; HREC_CARDS(hrec[0]) = dcard[0];
    *(uint16_t *)hrec[1] = 2; *(uint16_t *)(hrec[1] + 0xC) = 1; *(uint32_t *)(hrec[1] + 0xBC8) = 0x25;   /* discarded, cost */
    HREC_COUNT(hrec[1]) = 1; HREC_CARDS(hrec[1]) = dcard[1];
    *(uint16_t *)hrec[2] = 2; *(uint16_t *)(hrec[2] + 0xC) = 1; *(uint32_t *)(hrec[2] + 0xBC8) = 0x8;    /* discarded, not cost */
    HREC_COUNT(hrec[2]) = 1; HREC_CARDS(hrec[2]) = dcard[0];
    LIVE(dcard[0]) = live[0]; *(int32_t *)(live[0] + 0x40) = 10000;
    LIVE(dcard[1]) = live[1]; *(int32_t *)(live[1] + 0x40) = 15000;
    CHECK(lbt02_e4_number(ctx, 185) == 15000, "185: the discarded-for-cost card's original Shield (not the drop record, not a plain discard)");
    CHECK(resolve_hook(ctx, 185, NULL, NULL) == 15000, "185: dispatched from the dynamic number hook");
    CHECK(lbt02_e4_number(ctx, 186) == 0, "186-189 reserved: 0");
    OWNER(ctx) = 0;
    CHECK(lbt02_e4_number(ctx, 185) == 0, "185: the other player's discard does not count");
    OWNER(ctx) = 1; *(int32_t *)(g + 0x6B0 + L4_STORE_CTX + 0x17CC) = 1;
    CHECK(lbt02_e4_number(ctx, 185) == 0, "185: nothing discarded for this cost -> 0");
    memset(eff, 0, sizeof eff); *(int16_t *)(eff + 0x68) = 1; *(int32_t *)(eff + 0x6C) = 185;
    CHECK(status_of_effect(eff) == 1, "185 is used as the amount of a plain power effect (action 1 = status 1)");

    /* event 630: dispatcher never matches */
    CHECK(lbt02_e4_dispatch(ctx, eff, 630, ctx, NULL) == 0 && lbt02_e4_dispatch(ctx, eff, 639, ctx, NULL) == 0,
          "630-639 never match as events");
    CHECK(disp_hook(ctx, eff, 630, ctx, NULL) == 0, "630: disp_hook refuses it (resolved by the trigger check only)");

    /* event 630: the trigger check resolves the drop row first */
    memset(act, 0, sizeof act); memset(drop, 0, sizeof drop);
    *(uint16_t *)(act + 0x19A) = 1; ACT_PLAYER(act) = 0; *(uint8_t **)(act + 0x1A0) = card;
    t_l4_fighter = fighter;
    t_l4_row(ab[0], vt, 2, 630);          /* {RC}: not a drop row */
    t_l4_row(ab[1], vt, 9, 23);           /* drop, other event */
    t_l4_row(ab[2], vt, 9, 630);          /* the additional effect row */
    t_l4_row(ab[3], vt + 1, 9, 630);      /* not a table ability */
    t_l4_drop[0] = drop[0]; t_l4_drop[1] = drop[1]; t_l4_drop[2] = drop[2]; t_l4_drop_n = 3;
    *(int32_t *)(drop[0] + 0x9C) = 2; t_l4_ab_of[0][0] = ab[0]; t_l4_ab_of[0][1] = ab[1];
    *(int32_t *)(drop[1] + 0x9C) = 1; t_l4_ab_of[1][0] = ab[3];
    *(int32_t *)(drop[2] + 0x9C) = 2; t_l4_ab_of[2][0] = ab[1]; t_l4_ab_of[2][1] = ab[2];
    t_l4_spawn_n = t_l4_clear_n = 0; t_l4_type = 1; t_l4_trig_ok_r = 1; t_l4_step0_r = 1; memset(&g_l4_tc, 0, sizeof g_l4_tc);
    memset(&r, 0, sizeof r); r.r14 = (uint64_t)act;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 1 && t_l4_spawn_ab == ab[2] && t_l4_spawn_card == drop[2] && t_l4_clear_n == 1 &&
          r.resume == (uint64_t)RVA(0x1400ccdff), "630: drive check, first frame of the round: the drop row is activated, state 7 waits");
    *(int32_t *)(act + 0x120) = 1; t_l4_alive_n = 1; r.resume = 0;
    l4_trigger_check_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1400ccdff) && t_l4_spawn_n == 1, "630: while the activation runs, state 7 keeps waiting");
    *(int32_t *)(act + 0x120) = 2; r.resume = 0;
    l4_trigger_check_cb(&r);
    CHECK(!r.resume && t_l4_clear_n == 2 && !g_l4_tc.running, "630: once it ended, the store is cleared and state 7 goes on to the trigger's effects");
    *(int32_t *)(act + 0x120) = 3; r.resume = 0;
    l4_trigger_check_cb(&r);
    CHECK(!r.resume && t_l4_spawn_n == 1, "630: no second activation in the same round");
    *(int32_t *)(act + 0x120) = 0; *(int32_t *)(act + 0x1A8) = 1;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && r.resume, "630: a second round (trigger effects resolved twice) offers it again");
    memset(&g_l4_tc, 0, sizeof g_l4_tc); r.resume = 0; *(int32_t *)(act + 0x1A8) = 0;
    *(uint16_t *)(act + 0x19A) = 0;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: damage checks do not get it");
    *(uint16_t *)(act + 0x19A) = 1; t_l4_type = 0;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: no trigger (type 0) -> nothing");
    t_l4_type = 5; t_l4_trig_ok_r = 0;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: the trigger's effects are not allowed (sub_1401333b0) -> nothing");
    t_l4_trig_ok_r = 1; t_l4_step0_r = 0;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: step-0 conditions false (Heidemarie on RC, VG not grade 3 ...) -> nothing");
    t_l4_step0_r = 1; t_l4_drop_n = 2;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: no event-630 {Drop} table row in the drop -> nothing");
    t_l4_drop_n = 3; g_l4_tc_ok = 0;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: layout check failed -> nothing");
    g_l4_tc_ok = 1; *(int32_t *)(act + 0x120) = 4;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 2 && !r.resume, "630: only on the round's first frame");
    g_l4_tc.act = act; g_l4_tc.running = 1; g_l4_tc.round = 0; *(int32_t *)(act + 0x120) = 0;
    l4_trigger_check_cb(&r);
    CHECK(t_l4_spawn_n == 3 && r.resume, "630: a stale running note (frame 0 again) is dropped and the round decides afresh");
    l4_fight_reset();
    CHECK(!g_l4_tc.running && !g_l4_tc.act, "630: fight reset clears the note");

    g_test_game = NULL; memset(&g_l4_tc, 0, sizeof g_l4_tc); g_l4_logs = 0;
    fighter_of = fo0; rec_init = ri0; rec_match = rm0; l4_race = ra0; l4_trig_type = ty0; l4_trig_ok = to0;
    l4_orig_shield = sh0; l4_ability_at = aa0; l4_alive = al0; l4_store_clear_fn = cl0; l4_spawn = sp0; l4_drop_cards = dr0;
    l4_step0_ok = s00; g_l4_table_vtbl = vt0; g_l4_tp_ok = tp0; g_l4_tc_ok = tc0; g_l4_shield_ok = sh_ok0;
}
