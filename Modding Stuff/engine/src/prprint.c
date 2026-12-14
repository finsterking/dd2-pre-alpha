/* ---- v10.6.35: printings reuse the hard-coded abilities of the card they reprint -----------------------------------
 * #included from vgdd2_engine.c after opplook.c.
 *
 * A card with no ability rows gets its abilities from hardcoded_ability_create 0x1402f4560(x, card, ability, flag)
 * (called once per ability by ability_row_lookup 0x1402f4467): set = card_set_number(card + 0x18) (master +0x18 hi16),
 * id = *(u32 *)(card + 0x18) & 0x7fffffff, then switch(set - 6) (79 cases: jump index table 0x1402f47f4, jump table
 * 0x1402f478c, both relative to the image base) to a per-set factory(id, ability, flag) that `new`s
 * fight::FightAbility_<SET>_<NUM>_<n> by card id (+ the game's own reprint ids); the function returns its result.
 * Our printings have their own ids (the 2025 promos, e.g. D-PR/1199 Energy Generator = 13787), which no factory knows,
 * so a printing of a hard-coded card (Energy Generator, Trick & Treat!, ...) had no working ability.
 * This detour maps a printing id to the source card's (id, set) and calls the source set's factory, read off the
 * switch's case code at install (movzx r8d,sil; mov edx,ebp; mov ecx,eax; call factory). Every other id goes to the
 * game unchanged. The table lists only printings whose source has printed abilities but no rows (a build-card dry
 * run of the printing says "ability 0 row(s)"; listed for cards/d_pr2025_re on 2026-11-01). */

typedef struct PrintingMap { uint32_t id, src_id; uint16_t src_set; } PrintingMap;
static const PrintingMap g_pp_map[] = {
    {13739, 13179, 36},   /* D-PR/1084 <- D-PR/1083 Megacolony Battler+ "Type.N" */
    {13740, 13180, 36},   /* D-PR/1086 <- D-PR/1085 Earnescorrect Follower, Ortiimo */
    {13787, 511, 40},     /* D-PR/1199 <- DZ-SD01/005 Energy Generator */
    {13788, 511, 40},     /* D-PR/1200 <- DZ-SD01/005 Energy Generator */
    {13789, 511, 40},     /* D-PR/1210 <- DZ-SD01/005 Energy Generator */
    {13790, 511, 40},     /* D-PR/1211 <- DZ-SD01/005 Energy Generator */
    {13807, 511, 40},     /* D-PR/1246 <- DZ-SD01/005 Energy Generator */
    {13890, 511, 40},     /* D-PR/1496 <- DZ-SD01/005 Energy Generator */
    {13810, 6166, 46},    /* D-PR/1253 <- DZ-BT01/075 Crushing Dragon, Spinoassaulter */
    {13829, 5889, 35},    /* D-PR/1279 <- D-LBT04/092 Trick & Treat! */
    {13830, 5889, 35},    /* D-PR/1280 <- D-LBT04/092 Trick & Treat! */
    {17013, 6416, 47},    /* DZ-LBT02/013 <- DZ-BT02/017 Loving Pink, Francette (DZ-LBT02 E5) */
    {18321, 13162, 36},   /* DZ-BT12/Re01 <- D-PR/903 Blazing Warcry (v10.6.114 DZ-BT12) */
    {18325, 13196, 36},   /* DZ-BT12/Re05 <- D-PR/1239 Knight of Starry Skies, Zero (v10.6.114 DZ-BT12) */
};

#define PP_SITE        0x1402f4560
#define PP_INDEX_TABLE 0x1402f47f4    /* u8 per (set - 6), 79 entries */
#define PP_JUMP_TABLE  0x1402f478c    /* u32 image-relative case addresses */
#define PP_SETS        85             /* sets 6..84 */

typedef void *(*PpCreateFn)(void *x, void *card, uint32_t ability, uint8_t flag);
typedef void *(*PpFactoryFn)(uint32_t id, uint32_t ability, uint8_t flag);
static PpCreateFn pp_orig;                     /* trampoline: the game's hardcoded_ability_create */
static PpFactoryFn g_pp_factory[PP_SETS];      /* per set number, NULL = no factory (default case) */
static int g_pp_factories, g_pp_logged;

static const PrintingMap *pp_find(uint32_t id)
{
    size_t i;
    for (i = 0; i < sizeof g_pp_map / sizeof g_pp_map[0]; i++)
        if (g_pp_map[i].id == id) return &g_pp_map[i];
    return NULL;
}

static void *pp_hook(void *x, void *card, uint32_t ability, uint8_t flag)
{
    const PrintingMap *m = NULL;
    void *r = NULL;
    int done = 0;
    GUARDED("v10.6.35 printing abilities", {
        if (card) m = pp_find(*(const uint32_t *)((const uint8_t *)card + 0x18) & 0x7fffffffu);
        if (m && m->src_set < PP_SETS && g_pp_factory[m->src_set]) {
            r = g_pp_factory[m->src_set](m->src_id, ability, (uint8_t)flag);
            done = 1;
            if (g_pp_logged < 40) {
                g_pp_logged++;
                elog("v10.6.35 printing %u ability %u: hard-coded ability of card %u (set %u) -> %p",
                     m->id, ability, m->src_id, m->src_set, r);
            }
        }
    });
    return done ? r : pp_orig(x, card, ability, flag);
}

/* factory of every set, read off the switch: case code = movzx r8d,sil; mov edx,ebp; mov ecx,eax; call rel32 */
static int pp_read_factories(void)
{
    static const uint8_t case_head[9] = {0x44, 0x0F, 0xB6, 0xC6, 0x8B, 0xD5, 0x8B, 0xC8, 0xE8};
    const uint8_t *idx = RVA(PP_INDEX_TABLE);
    const uint32_t *jt = (const uint32_t *)RVA(PP_JUMP_TABLE);
    int s, n = 0;
    memset(g_pp_factory, 0, sizeof g_pp_factory);
    for (s = 6; s < PP_SETS; s++) {
        const uint8_t *c = RVA(0x140000000ull + jt[idx[s - 6]]);
        if (memcmp(c, case_head, sizeof case_head) == 0) {
            g_pp_factory[s] = (PpFactoryFn)(c + 13 + *(const int32_t *)(c + 9));
            n++;
        }
    }
    return n;
}

/* Over triggers: FightActAbilityOverTrigger (state 0, 0x14032a3b0+0x128) resolves the additional effect BEFORE the
 * 100 million power only for the card ids of a fixed list (12200 Valnout, 12401 Nyxlaszelia, 1024, 1145,
 * 12400 Meridzanblia: compare loop 0x14032a510 on card+0x18 -> act+0x1b0 = bpl); every other id gets the power
 * first. A card regarded as one of those (D-PR/1416 Lururatye = Valnout's additional effect) joins the list here:
 * mid hook right after the loop (0x14032a53f, both paths meet there; rbx = the act, act+0x1a0 = the card). */
static const uint32_t g_pp_over_first[] = {
    13690,   /* D-PR/1416 Beauteous Eternity, Lururatye (regarded as 12200 Valnout) */
};
static int g_pp_over_ok;

static void pp_over_first(uint8_t *act, uint8_t first)
{
    const uint8_t *card = *(uint8_t *const *)(act + 0x1a0);
    uint32_t id;
    size_t i;
    if (!card) return;
    id = *(const uint32_t *)(card + 0x18) & 0x7fffffffu;
    for (i = 0; i < sizeof g_pp_over_first / sizeof g_pp_over_first[0]; i++)
        if (g_pp_over_first[i] == id) {
            act[0x1b0] = first;
            if (g_pp_logged < 40) {
                g_pp_logged++;
                elog("v10.6.35 over trigger %u: additional effect first (as card 12200)", id);
            }
        }
}

static void pp_over_first_cb(Regs *r)
{
    GUARDED("v10.6.35 over trigger order", pp_over_first((uint8_t *)r->rbx, (uint8_t)r->rbp));
}

static void install_printing_abilities(void)
{
    {   /* mov rax,[rbx]; mov rcx,rbx; mov r8,[rax+0x128]; mov eax,[rbx+0x198] (after the list loop) */
        static const uint8_t over_bytes[19] = {0x48, 0x8B, 0x03, 0x48, 0x8B, 0xCB, 0x4C, 0x8B, 0x80, 0x28, 0x01, 0x00, 0x00,
                                               0x8B, 0x83, 0x98, 0x01, 0x00, 0x00};
        /* the loop: list[0] = 12200; cmp eax,[rdi]; je store; ...; jmp 0x14032a53f; store: mov [rbx+0x1b0], bpl */
        static const uint8_t first_bytes[8] = {0xC7, 0x44, 0x24, 0x20, 0xA8, 0x2F, 0x00, 0x00};
        static const uint8_t loop_bytes[10] = {0x3B, 0x07, 0x74, 0x10, 0x48, 0x83, 0xC7, 0x04, 0x48, 0x8D};
        static const uint8_t store_bytes[9] = {0xEB, 0x07, 0x40, 0x88, 0xAB, 0xB0, 0x01, 0x00, 0x00};
        if (memcmp(RVA(0x14032a4d8), first_bytes, sizeof first_bytes) == 0 &&
            memcmp(RVA(0x14032a524), loop_bytes, sizeof loop_bytes) == 0 &&
            memcmp(RVA(0x14032a536), store_bytes, sizeof store_bytes) == 0)
            g_pp_over_ok = mid_hook("over trigger order (v10.6.35)", RVA(0x14032a53f), over_bytes, sizeof over_bytes,
                                    pp_over_first_cb);
        if (!g_pp_over_ok) elog("v10.6.35: over trigger layout differs, Lururatye resolves power first");
    }
    /* entry (15 bytes): mov [rsp+8],rbx; mov [rsp+0x10],rbp; mov [rsp+0x18],rsi */
    static const uint8_t entry[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    /* the switch the factories are read from: add ebx,-6; cmp ebx,0x4e; ja; lea r8,[rip-0x2f45b3] (image base) */
    static const uint8_t sw[16] = {0x83, 0xC3, 0xFA, 0x83, 0xFB, 0x4E, 0x0F, 0x87, 0xC7, 0x01, 0x00, 0x00,
                                   0x4C, 0x8D, 0x05, 0x4D};
    if (memcmp(RVA(0x1402f45a0), sw, sizeof sw) != 0) {
        elog("v10.6.35 printing abilities: hardcoded_ability_create layout differs, NOT installed");
        return;
    }
    g_pp_factories = pp_read_factories();
    pp_orig = (PpCreateFn)hook("printing abilities (v10.6.35)", RVA(PP_SITE), entry, sizeof entry, (void *)pp_hook);
    elog("v10.6.35 printing abilities: %s, %d set factories, %u printings mapped", pp_orig ? "on" : "OFF",
         g_pp_factories, (unsigned)(sizeof g_pp_map / sizeof g_pp_map[0]));
}

static uint32_t t_pp_id, t_pp_ability;
static uint8_t t_pp_flag;
static int t_pp_orig_calls;
static void *t_pp_factory(uint32_t id, uint32_t ability, uint8_t flag)
{
    t_pp_id = id; t_pp_ability = ability; t_pp_flag = flag;
    return (void *)0x1234;
}
static void *t_pp_orig(void *x, void *card, uint32_t ability, uint8_t flag)
{
    (void)x; (void)card; (void)ability; (void)flag;
    t_pp_orig_calls++;
    return (void *)7;
}

static void self_test_printing_abilities(void)
{
    uint8_t card[0x40];
    PpCreateFn o = pp_orig;
    PpFactoryFn f40 = g_pp_factory[40];
    int logged = g_pp_logged;
    CHECK(pp_orig != NULL, "v10.6.35 printing abilities: hardcoded_ability_create 0x1402f4560 hooked");
    CHECK(g_pp_factories >= 20, "v10.6.35: set factories read off the switch (25 sets have one in 1.0.x; 20+)");
    CHECK(g_pp_factory[35] && g_pp_factory[36] && g_pp_factory[40] && g_pp_factory[46],
          "v10.6.35: D-LBT04 (35), D-PR (36), DZ-SD01 (40), DZ-BT01 (46) have factories");
    {   /* every mapped printing's source set has one (else that printing would silently have no ability) */
        size_t i;
        int all = 1;
        for (i = 0; i < sizeof g_pp_map / sizeof g_pp_map[0]; i++)
            all &= g_pp_map[i].src_set < PP_SETS && g_pp_factory[g_pp_map[i].src_set] != NULL;
        CHECK(all, "v10.6.35: every mapped printing's source set has a factory");
    }
    pp_orig = t_pp_orig;
    g_pp_factory[40] = t_pp_factory;
    memset(card, 0, sizeof card);
    *(uint32_t *)(card + 0x18) = 13787u | 0x80000000u;     /* D-PR/1199, high bit set as the game keeps it */
    t_pp_id = 0; t_pp_orig_calls = 0;
    CHECK(pp_hook(NULL, card, 2, 1) == (void *)0x1234 && t_pp_id == 511 && t_pp_ability == 2 && t_pp_flag == 1 &&
          t_pp_orig_calls == 0, "v10.6.35: Energy Generator printing 13787 builds DZ-SD01/005's ability 2");
    *(uint32_t *)(card + 0x18) = 511;                       /* the real card: the game's own path */
    CHECK(pp_hook(NULL, card, 0, 0) == (void *)7 && t_pp_orig_calls == 1, "v10.6.35: other ids go to the game");
    CHECK(pp_hook(NULL, NULL, 0, 0) == (void *)7 && t_pp_orig_calls == 2, "v10.6.35: no card -> the game");
    g_pp_factory[40] = NULL;
    *(uint32_t *)(card + 0x18) = 13787;
    CHECK(pp_hook(NULL, card, 0, 0) == (void *)7 && t_pp_orig_calls == 3, "v10.6.35: no factory for the set -> the game");
    g_pp_factory[40] = f40;
    pp_orig = o;
    CHECK(g_pp_over_ok, "v10.6.35: over trigger order hook at 0x14032a53f installed");
    {
        uint8_t act[0x1c0];
        memset(act, 0, sizeof act);
        *(uint8_t **)(act + 0x1a0) = card;
        *(uint32_t *)(card + 0x18) = 13690u | 0x80000000u;    /* D-PR/1416 Lururatye */
        pp_over_first(act, 1);
        CHECK(act[0x1b0] == 1, "v10.6.35: Lururatye 13690 resolves its additional effect first (act+0x1b0 = 1)");
        act[0x1b0] = 0;
        *(uint32_t *)(card + 0x18) = 1021;                     /* Amartinoa: power first, untouched */
        pp_over_first(act, 1);
        CHECK(act[0x1b0] == 0, "v10.6.35: other over triggers keep the game's order");
        *(uint8_t **)(act + 0x1a0) = NULL;
        pp_over_first(act, 1);
        CHECK(act[0x1b0] == 0, "v10.6.35: no card -> nothing");
    }
    g_pp_logged = logged;
}
