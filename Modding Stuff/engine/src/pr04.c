/* ---- ours (pr04-promos, 2026-11-24): VINTAGE-PR04 promos (pr04.c) -------------------------------------------------
 * #included from vgdd2_engine.c before aibridge.c (uses game, fighter_of, clan_of, eff_orig, hist_write, g_hist_synth,
 * EFFECT_CTX / EFFECT_SRC, LIVE, OWNER, FC_ID, CARD_FLAGS, GUARDED, CHECK, elog). Numbers claimed in the promo group's
 * pr04_claims.md (free in ours, engine_g_test, the author's DZ-BT12.3.0 engine, vgsim, our cards and the Super pool).
 *
 *   action 966  the targets get [Power] + the sum of the ORIGINAL power (0x1401163a0: the printed power, 0 for a card
 *               flagged +0x5C bit 10) of the effect player's front-row rear-guards (fighter zone lists 3 front-left and
 *               4 front-right, entry 0 = the unit; a locked card, +0x5C bit 0x400, is not a unit) whose clan
 *               (card_clan_of 0x140276a80, master +0x2C) is the effect's replace_value (+0x78 low half; 0 = any clan).
 *               Handed to the game as its own action 1 (status Power, the row's target / duration, default end of that
 *               battle) from a copy of the effect; a sum of 0 queues nothing.
 *               VZ/001 Blaster Blade Burst #1 ("increase this unit's power by the total original power of all of your
 *               <<Royal Paladin>> rear-guards in your front row").
 *   history 370 (synthetic) "this player's deck was shuffled by an effect of this player's card": aibridge.c's zone_shuffle
 *               detour (0x1401370D0(fighter, a2, zone)) calls pr04_on_shuffle after the game's shuffle. A deck (zone 8)
 *               shuffle while an ability resolves (EFFECT_CTX ability set, EFFECT_SRC = its card's record) whose card's
 *               owner is the deck's player writes history 370 to that player's turn list (flags 3 = an ability's effect),
 *               cleared by the game at turn change like every turn record. Read with condition 1000 subject 370
 *               subject_value 1 (by your card). PR/0236 Dandelion Musketeer, Mirkka.
 *               shortcut: "an ability resolves" = EFFECT_CTX holds an ability; the game's rule shuffles (the mulligan)
 *               run outside any ability. If a rule shuffle ever runs with a stale context, read the act flags instead.
 */
#define P4_ACT_FRONT_ORIG   1966
#define P4_HIST_SHUFFLED    1370
#define P4_ZONE_DECK        8
#define P4_EFF_SIZE         0x8C

typedef int32_t (*P4OrigFn)(void *card);
static P4OrigFn p4_orig_power;
static uint8_t g_p4_eff[2][P4_EFF_SIZE];
static int g_p4_logs, g_p4_on;

static void install_pr04(void)
{
    p4_orig_power = (P4OrigFn)RVA(0x1401163a0);
    g_p4_on = 1;
    elog("pr04.c: action 966 (front-row original power), history 370 (deck shuffled by your card's effect) on");
}

static void pr04_fight_reset(void) { g_p4_logs = 0; }

/* the sum of the original power of player a's front-row units of `clan` (0 = any) */
static int32_t p4_front_orig_sum(uint16_t a, int32_t clan)
{
    uint8_t *g = game(), *f;
    int32_t sum = 0;
    int z;
    if (!g || a > 1 || !fighter_of || !p4_orig_power || !(f = (uint8_t *)fighter_of(g + (a + 0x1C) * 0x38))) return 0;
    for (z = 3; z <= 4; z++) {
        uint8_t *l = f + 0x470 + z * 0x28, *u;
        uint32_t id;
        if (*(int32_t *)(l + 0xC) < 1 || !*(uint8_t ***)(l + 0x18) || !(u = (*(uint8_t ***)(l + 0x18))[0])) continue;
        if (CARD_FLAGS(u) & 0x400) continue;                     /* locked: not a unit */
        id = FC_ID(u);
        if (clan && (!clan_of || clan_of((uint8_t *)&id) != clan)) continue;
        sum += p4_orig_power(u);
    }
    return sum;
}

/* action 966 from eff_hook */
static void *pr04_front_orig_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    uint8_t *copy;
    int32_t clan, n;
    if (!eff || a > 1 || !eff_orig) return NULL;
    clan = *(int32_t *)(eff + 0x78) & 0xFFFF;
    n = p4_front_orig_sum(a, clan);
    if (g_p4_logs < 30) { g_p4_logs++; elog("pr04: 966 player %u: front-row original power of clan %d = %+d", a, clan, n); }
    if (n <= 0) return NULL;
    copy = g_p4_eff[a];
    memcpy(copy, eff, P4_EFF_SIZE);
    *(int16_t *)(copy + 0x68) = 1;
    *(int32_t *)(copy + 0x6C) = n;
    *(int32_t *)(copy + 0x74) = 0;
    *(int32_t *)(copy + 0x78) = 0;
    if (!*(int32_t *)(copy + 0x7C)) *(int32_t *)(copy + 0x7C) = 2;   /* until end of that battle */
    return eff_orig(x, a, b, c, row, copy, targets, addl);
}

/* from aibridge.c's zone_shuffle detour, after the game's shuffle */
static void pr04_on_shuffle(uint8_t *fighter, int zone)
{
    uint8_t *g = game(), *src;
    uint16_t player;
    if (!g_p4_on || !g || !fighter || zone != P4_ZONE_DECK || !hist_write) return;
    if (!*(void **)EFFECT_CTX(g)) return;                       /* no ability resolving: a rule shuffle */
    src = EFFECT_SRC(g);
    if (!LIVE(src)) return;
    player = *(const uint16_t *)(fighter + 0x440);              /* the fighter's slot (aibridge.c AIF_SLOT) */
    if (player > 1 || OWNER(src) != player) return;
    if (g_p4_logs < 30) { g_p4_logs++; elog("pr04: 370 player %u's deck shuffled by card %u's effect", player, FC_ID(LIVE(src))); }
    g_hist_synth++;
    __try { hist_write(NULL, player, P4_HIST_SHUFFLED, src, 3); } __finally { g_hist_synth--; }
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static uint8_t t_p4_fighter[0x900];
static void *t_p4_fighter_of(void *slot) { (void)slot; return t_p4_fighter; }
static int32_t t_p4_orig(void *card) { return *(int32_t *)((uint8_t *)card + 0x100); }
static int32_t t_p4_clan(uint8_t *idp) { return (int32_t)(*(uint32_t *)idp / 1000); }   /* test ids: clan = id / 1000 */
static int16_t t_p4_action;
static int32_t t_p4_amount, t_p4_dur;
static int t_p4_calls, t_p4_hw;
static uint16_t t_p4_hw_player, t_p4_hw_type;
static void *t_p4_eff(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)targets; (void)addl;
    t_p4_calls++; t_p4_action = *(int16_t *)(eff + 0x68); t_p4_amount = *(int32_t *)(eff + 0x6C); t_p4_dur = *(int32_t *)(eff + 0x7C);
    return (void *)0x66;
}
static void t_p4_hist_write(void *u, uint16_t p, uint16_t t, uint8_t *c, uint32_t f)
{
    (void)u; (void)c; (void)f; t_p4_hw++; t_p4_hw_player = p; t_p4_hw_type = t;
}

static void self_test_pr04(void)
{
    static uint8_t g[0x4000], eff[P4_EFF_SIZE], fl[0x200], fr[0x200], bc[0x200], src_card[0x100];
    static uint8_t *zl[3], *zr[1], *zb[1];
    FighterFn fo0 = fighter_of; P4OrigFn o0 = p4_orig_power; ClanFn cl0 = clan_of; EffFn e0 = eff_orig;
    HistWriteFn hw0 = hist_write; uint8_t *tg0 = g_test_game; int on0 = g_p4_on;
    elog("self test: action 966 / history 370 (pr04.c)");
    memset(g, 0, sizeof g); memset(t_p4_fighter, 0, sizeof t_p4_fighter); memset(eff, 0, sizeof eff);
    memset(fl, 0, sizeof fl); memset(fr, 0, sizeof fr); memset(bc, 0, sizeof bc);
    g_test_game = g; fighter_of = t_p4_fighter_of; p4_orig_power = t_p4_orig; clan_of = t_p4_clan; eff_orig = t_p4_eff;
    hist_write = t_p4_hist_write; g_p4_on = 1;
    /* front-left: Royal Paladin (clan 2) 10000 printed; front-right: Royal Paladin 9000; back centre: Royal Paladin 7000 */
    *(uint32_t *)(fl + 0x18) = 2001; *(int32_t *)(fl + 0x100) = 10000; CARD_FLAGS(fl) = 0x2;
    *(uint32_t *)(fr + 0x18) = 2002; *(int32_t *)(fr + 0x100) = 9000;  CARD_FLAGS(fr) = 0x2;
    *(uint32_t *)(bc + 0x18) = 2003; *(int32_t *)(bc + 0x100) = 7000;  CARD_FLAGS(bc) = 0x2;
    zl[0] = fl; zr[0] = fr; zb[0] = bc;
    *(int32_t *)(t_p4_fighter + 0x470 + 3 * 0x28 + 0xC) = 1; *(uint8_t ***)(t_p4_fighter + 0x470 + 3 * 0x28 + 0x18) = zl;
    *(int32_t *)(t_p4_fighter + 0x470 + 4 * 0x28 + 0xC) = 1; *(uint8_t ***)(t_p4_fighter + 0x470 + 4 * 0x28 + 0x18) = zr;
    *(int32_t *)(t_p4_fighter + 0x470 + 6 * 0x28 + 0xC) = 1; *(uint8_t ***)(t_p4_fighter + 0x470 + 6 * 0x28 + 0x18) = zb;
    *(int16_t *)(eff + 0x68) = P4_ACT_FRONT_ORIG; *(int32_t *)(eff + 0x74) = 16; *(int32_t *)(eff + 0x78) = 2;
    t_p4_calls = 0;
    CHECK(pr04_front_orig_effect(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)0x66 && t_p4_calls == 1 &&
          t_p4_action == 1 && t_p4_amount == 19000 && t_p4_dur == 2,
          "966: action 1 with +19000 (front-left 10000 + front-right 9000, back row left out), until end of that battle");
    CHECK(*(int16_t *)(eff + 0x68) == P4_ACT_FRONT_ORIG && *(int32_t *)(eff + 0x78) == 2, "966: the row's own entry is unchanged");
    *(uint32_t *)(fr + 0x18) = 5002;                            /* front-right is another clan */
    CHECK(pr04_front_orig_effect(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)0x66 && t_p4_amount == 10000,
          "966: a front-row unit of another clan is not counted");
    CARD_FLAGS(fl) = 0x400;                                     /* front-left locked */
    t_p4_calls = 0;
    CHECK(pr04_front_orig_effect(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == NULL && t_p4_calls == 0,
          "966: a locked card is no unit; nothing counted -> nothing queued");
    CARD_FLAGS(fl) = 0x2; *(int32_t *)(eff + 0x78) = 0;
    CHECK(pr04_front_orig_effect(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)0x66 && t_p4_amount == 19000,
          "966: replace_value 0 = any clan");
    /* history 370 */
    *(uint16_t *)(t_p4_fighter + 0x440) = 0;
    *(void **)EFFECT_CTX(g) = (void *)eff;                      /* an ability resolves */
    LIVE(EFFECT_SRC(g)) = src_card; OWNER(EFFECT_SRC(g)) = 0;
    t_p4_hw = 0;
    pr04_on_shuffle(t_p4_fighter, P4_ZONE_DECK);
    CHECK(t_p4_hw == 1 && t_p4_hw_player == 0 && t_p4_hw_type == P4_HIST_SHUFFLED, "370: your card's effect shuffled your deck");
    pr04_on_shuffle(t_p4_fighter, 10);
    CHECK(t_p4_hw == 1, "370: not for another zone (soul)");
    OWNER(EFFECT_SRC(g)) = 1;
    pr04_on_shuffle(t_p4_fighter, P4_ZONE_DECK);
    CHECK(t_p4_hw == 1, "370: not when your opponent's card shuffled your deck");
    OWNER(EFFECT_SRC(g)) = 0; *(void **)EFFECT_CTX(g) = NULL;
    pr04_on_shuffle(t_p4_fighter, P4_ZONE_DECK);
    CHECK(t_p4_hw == 1, "370: not for a rule shuffle (no ability resolving)");
    g_test_game = tg0; fighter_of = fo0; p4_orig_power = o0; clan_of = cl0; eff_orig = e0; hist_write = hw0; g_p4_on = on0;
    pr04_fight_reset();
}
