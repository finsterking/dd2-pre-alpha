/* Booster Pack filter past 64 packs (v10.6.25), included by vgdd2_engine.c.
 *
 * The deck builder's card filter (menu::CustomFilterObj, 0x180 bytes, vtable 0x1407b0568) keeps one u64 mask
 * per filter category at +8 + 8*cat (12 categories), 5 option masks at +0x68, an "enabled" byte at +0x90
 * (0 only in the constructor state), the name text at +0x92 (0xe2 bytes) and a card list at +0x178.
 * Category 8 = Booster Pack: bit p = supply_list booster row / pack_list.tbb section p. The masks sit side by
 * side and the game indexes them as one bit array (cat + bit/64), so pack 64 would land in category 9's mask
 * (+0x50): that is the 64-pack limit. The game touches the masks only through (checked: every write to a
 * filter object's +0x48 and every [x + i*8 + 8] / [x + i*8 + 0x48] access in the exe):
 *   0x1401cea70 test(f, cat, bit)      tiles drawn, menu copies, the filter compare 0x140365f90
 *   0x1401cebe0 set(f, cat, bit, on)   FilterMenu tile toggle 0x1401d8700, copy out 0x1401d87d0, copy in 0x1401d9000
 *   0x1401cead0 reset(f, keep_masks)   "clear" (the menu's 0x1401d97c0) and the deck editor's resets
 *   0x1401ce2f0 check(f, card)         case 8 at 0x1401ce5d9 reads +0x48 inline; its only caller is 0x1401cea20
 *   the constructors (inline in the owners' constructors: masks zeroed, enabled 0)
 * Nothing copies a filter's masks raw: the menu copies tile by tile through test/set.
 *
 * Here packs 64..PF_MAX-1 are kept in a side table keyed by the filter object; test, set and reset are
 * replaced (the game's code for every other category and bit: the self test runs the game's own test/set
 * side by side with ours), and the check's wrapper 0x1401cea20 decides the Booster Pack category itself when
 * a filter has packs 64+: the card is in a selected pack (0-63 from +0x48, 64+ from the table) -> the game's
 * check runs with +0x48 cleared for that call (category already passed), else the card is filtered out.
 * Filters without packs 64+ run the game's check untouched. A filter in the constructor state (+0x90 == 0)
 * has no packs 64+: set/reset forget what an earlier filter at the same address had. */
#define PF_CAT          8        /* filter category: Booster Pack */
#define PF_MAX          256      /* pack numbers 0..255 (modtool MAX_PACK_INDEX = 255) */
#define PF_WORDS        ((PF_MAX - 64) / 64)
#define PF_SLOTS        32
#define PF_PACK_TABLE   0x98     /* pack_list.tbb: section p = the card ids of pack p */
#define PF_TEST         0x1401cea70
#define PF_TEST_LEN     0x24
#define PF_SET          0x1401cebe0
#define PF_SET_LEN      0x97
#define PF_RESET        0x1401cead0
#define PF_CHECK_WRAP   0x1401cea20

typedef struct PfExt { uint8_t *obj; uint64_t used; uint64_t bits[PF_WORDS]; } PfExt;
static PfExt g_pf[PF_SLOTS];
static uint64_t g_pf_clock;
static int g_pf_hooked, g_pf_evict_logs, g_pf_check_logs;

typedef uint8_t (*PfTestFn)(uint8_t *f, int cat, int bit);
typedef uint8_t (*PfSetFn)(uint8_t *f, int cat, int bit, uint8_t on);
typedef void (*PfResetFn)(uint8_t *f, uint8_t keep);
typedef uint8_t (*PfCheckFn)(uint8_t *f, uint32_t card);
typedef int (*PfSectionsFn)(int table);
static PfCheckFn pf_check_orig;            /* trampoline of 0x1401cea20 */
static PfSectionsFn pf_sections;           /* 0x140280170: section count of a global table */
static uint8_t *g_pf_game_code;            /* copies of the game's test and set (self test only compares) */

static int pf_in_pack(int pack, uint32_t id)
{
    int r, n = table_count(PF_PACK_TABLE, pack);
    for (r = 0; r < n; r++) {
        const uint32_t *row = (const uint32_t *)table_row(PF_PACK_TABLE, pack, r);
        if (row && *row == id) return 1;
    }
    return 0;
}
static int (*pf_in_pack_fn)(int pack, uint32_t id) = pf_in_pack;
static int pf_section_count(void) { return pf_sections(PF_PACK_TABLE); }
static int (*pf_section_count_fn)(void) = pf_section_count;

static int pf_none(const PfExt *e)
{
    int i;
    for (i = 0; i < PF_WORDS; i++) if (e->bits[i]) return 0;
    return 1;
}

/* the entry of filter f; create: a free one (no bits) or the least recently used */
static PfExt *pf_find(uint8_t *f, int create)
{
    int i, pick = -1;
    for (i = 0; i < PF_SLOTS; i++)
        if (g_pf[i].obj == f) { g_pf[i].used = ++g_pf_clock; return &g_pf[i]; }
    if (!create) return NULL;
    for (i = 0; i < PF_SLOTS; i++)
        if (!g_pf[i].obj || pf_none(&g_pf[i])) { pick = i; break; }
    if (pick < 0) {
        pick = 0;
        for (i = 1; i < PF_SLOTS; i++) if (g_pf[i].used < g_pf[pick].used) pick = i;
        if (g_pf_evict_logs++ < 5) elog("pack filter: %d filters hold packs 64+, the oldest one forgets them", PF_SLOTS);
    }
    memset(&g_pf[pick], 0, sizeof g_pf[pick]);
    g_pf[pick].obj = f;
    g_pf[pick].used = ++g_pf_clock;
    return &g_pf[pick];
}

static void pf_drop(uint8_t *f)
{
    PfExt *e = pf_find(f, 0);
    if (e) memset(e, 0, sizeof *e);
}

/* packs 64+ of a live filter (NULL: none) */
static PfExt *pf_live(uint8_t *f)
{
    PfExt *e;
    if (!f || !f[0x90] || !(e = pf_find(f, 0)) || pf_none(e)) return NULL;
    return e;
}

/* the game's mask word for (cat, bit): base + 8 * (cat + (u64)(i64)bit >> 6) */
static uint64_t *pf_word(uint8_t *f, int base, int cat, int bit)
{
    uint64_t i = (uint64_t)(int64_t)cat + ((uint64_t)(int64_t)bit >> 6);
    return (uint64_t *)(f + base + i * 8);
}

static int pf_ext_bit(int cat, int bit) { return cat == PF_CAT && bit >= 64 && bit < PF_MAX; }

static uint8_t pf_test_hook(uint8_t *f, int cat, int bit)
{
    if (pf_ext_bit(cat, bit)) {
        PfExt *e = pf_live(f);
        return e ? (uint8_t)((e->bits[(bit - 64) >> 6] >> (bit & 63)) & 1) : 0;
    }
    return (uint8_t)((*pf_word(f, 8, cat, bit) >> (bit & 63)) & 1);
}

/* the game's rule after a bit is cleared: enabled unless the text is empty, every category mask is non-zero,
 * there is no card list and every option mask is non-zero (packs 64+ count as category 8 bits) */
static void pf_recompute(uint8_t *f)
{
    int k;
    PfExt *e = pf_live(f);
    uint8_t en = 1;
    if (*(uint16_t *)(f + 0x92) == 0) {
        for (k = 0; k < 12; k++)
            if (*(uint64_t *)(f + 8 + 8 * k) == 0 && !(k == PF_CAT && e)) goto done;
        if (*(void **)(f + 0x178)) goto done;
        for (k = 0; k < 5; k++)
            if (*(uint64_t *)(f + 0x68 + 8 * k) == 0) goto done;
        en = 0;
    }
done:
    f[0x90] = en;
}

static uint8_t pf_set_hook(uint8_t *f, int cat, int bit, uint8_t on)
{
    if (!f[0x90]) pf_drop(f);              /* constructor state: an earlier filter's packs 64+ are not this one's */
    if (pf_ext_bit(cat, bit)) {
        PfExt *e = pf_find(f, on);
        if (e) {
            uint64_t m = 1ull << (bit & 63);
            if (on) e->bits[(bit - 64) >> 6] |= m;
            else e->bits[(bit - 64) >> 6] &= ~m;
        }
    } else {
        uint64_t *w = pf_word(f, 8, cat, bit), m = 1ull << (bit & 63);
        if (on) *w |= m;
        else *w &= ~m;
    }
    if (on) f[0x90] = 1;
    else pf_recompute(f);
    return f[0x90];
}

static void pf_reset_hook(uint8_t *f, uint8_t keep)
{
    if (!keep || !f[0x90]) pf_drop(f);
    if (!keep) memset(f + 8, 0, 0x60);      /* the 12 category masks */
    memset(f + 0x92, 0, 0xE2);              /* name text */
    *(void **)(f + 0x178) = NULL;
    memset(f + 0x70, 0, 0x20);              /* option masks 1-4 */
    *(uint64_t *)(f + 0x68) = 1;
    f[0x90] = 1;
}

/* is card `id` in one of the filter's packs (0-63: mask m8, 64+: e)? */
static int pf_card_selected(uint64_t m8, const PfExt *e, uint32_t id)
{
    int p, n = pf_section_count_fn();
    if (n > PF_MAX) n = PF_MAX;
    for (p = 0; p < n; p++) {
        int on = p < 64 ? (int)((m8 >> p) & 1) : (int)((e->bits[(p - 64) >> 6] >> (p & 63)) & 1);
        if (on && pf_in_pack_fn(p, id)) return 1;
    }
    return 0;
}

static uint8_t pf_check_hook(uint8_t *f, uint32_t card)
{
    uint64_t m8 = 0;
    int mode = 0;   /* 0 the game's check, 1 not in a selected pack, 2 in one: the game's check without category 8 */
    uint8_t r = 0;
    GUARDED("pack filter check", {
        PfExt *e = pf_live(f);
        if (e) {
            m8 = *(uint64_t *)(f + 0x48);
            mode = pf_card_selected(m8, e, card & 0x7FFFFFFFu) ? 2 : 1;
            if (g_pf_check_logs < 3) {
                g_pf_check_logs++;
                elog("pack filter: filter %p has packs 64+, card %u %s", (void *)f, card & 0x7FFFFFFFu,
                     mode == 2 ? "is in a selected pack" : "is in none of the selected packs");
            }
        }
    })
    if (mode == 1) return 0;
    if (mode == 0) return pf_check_orig(f, card);
    *(uint64_t *)(f + 0x48) = 0;
    __try {
        r = pf_check_orig(f, card);
    } __finally {
        *(uint64_t *)(f + 0x48) = m8;
    }
    return r;
}

static void install_pack_filter(void)
{
    /* 0x1401cea70 test: movsxd r9,r8d; movzx eax,r9b; shr r9,6; and al,0x3f; movzx r8d,al */
    static const uint8_t test_bytes[] = {0x4D, 0x63, 0xC8, 0x41, 0x0F, 0xB6, 0xC1, 0x49, 0xC1, 0xE9, 0x06, 0x24, 0x3F,
                                         0x44, 0x0F, 0xB6, 0xC0};
    /* 0x1401cebe0 set: mov r10,rcx; movsxd rax,edx; movsxd rcx,r8d; mov r8,rcx; and ecx,0x3f; shr r8,6 */
    static const uint8_t set_bytes[] = {0x4C, 0x8B, 0xD1, 0x48, 0x63, 0xC2, 0x49, 0x63, 0xC8, 0x4C, 0x8B, 0xC1, 0x83,
                                        0xE1, 0x3F, 0x49, 0xC1, 0xE8, 0x06};
    /* 0x1401cead0 reset: push rbx; sub rsp,0x20; mov rbx,rcx; test dl,dl; jne +0x1b; xorps xmm0,xmm0 */
    static const uint8_t reset_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xD9, 0x84, 0xD2, 0x75, 0x1B,
                                          0x0F, 0x57, 0xC0};
    /* 0x1401cea20 check wrapper: push rbx; sub rsp,0x20; mov rbx,rcx; lea rcx,[rsp+0x40] */
    static const uint8_t wrap_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xD9, 0x48, 0x8D, 0x4C, 0x24,
                                         0x40};
    /* layout guards: check case 8 (0x1401ce5e4 mov ecx,0x98 = pack_list; 0x1401ce611 mov rcx,[r13+r8*8+0x48]),
     * the test's mask read at +8 (0x1401cea87 mov rax,[rcx+r9*8+8]) and the set's ends */
    static const uint8_t case8_table[] = {0xB9, 0x98, 0x00, 0x00, 0x00};
    static const uint8_t case8_mask[] = {0x4B, 0x8B, 0x4C, 0xC5, 0x48};
    static const uint8_t test_read[] = {0x4A, 0x8B, 0x44, 0xC9, 0x08, 0x4C, 0x0F, 0xA3, 0xC0, 0x0F, 0x92, 0xC0, 0xC3};
    static const uint8_t set_end[] = {0xB0, 0x01, 0x41, 0x88, 0x82, 0x90, 0x00, 0x00, 0x00, 0xC3};
    if (memcmp(RVA(0x1401ce5e4), case8_table, sizeof case8_table) != 0 ||
        memcmp(RVA(0x1401ce611), case8_mask, sizeof case8_mask) != 0 ||
        memcmp(RVA(0x1401cea87), test_read, sizeof test_read) != 0 ||
        memcmp(RVA(PF_SET + PF_SET_LEN - sizeof set_end), set_end, sizeof set_end) != 0 ||
        memcmp(RVA(PF_TEST), test_bytes, sizeof test_bytes) != 0 || memcmp(RVA(PF_SET), set_bytes, sizeof set_bytes) != 0 ||
        memcmp(RVA(PF_RESET), reset_bytes, sizeof reset_bytes) != 0 ||
        memcmp(RVA(PF_CHECK_WRAP), wrap_bytes, sizeof wrap_bytes) != 0) {
        elog("pack filter: unexpected bytes in the card filter, NOT installed (64 packs at most)");
        return;
    }
    pf_sections = (PfSectionsFn)RVA(0x140280170);
    /* the game's test and set have no calls and only jumps inside themselves: copies run as they are */
    g_pf_game_code = (uint8_t *)VirtualAlloc(NULL, 0x100, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (g_pf_game_code) {
        memcpy(g_pf_game_code, RVA(PF_TEST), PF_TEST_LEN);
        memcpy(g_pf_game_code + 0x40, RVA(PF_SET), PF_SET_LEN);
    }
    pf_check_orig = (PfCheckFn)hook("pack filter check", RVA(PF_CHECK_WRAP), wrap_bytes, sizeof wrap_bytes,
                                    (void *)pf_check_hook);
    if (!pf_check_orig) return;
    g_pf_hooked = hook("pack filter test", RVA(PF_TEST), test_bytes, sizeof test_bytes, (void *)pf_test_hook) != NULL &&
                  hook("pack filter set", RVA(PF_SET), set_bytes, sizeof set_bytes, (void *)pf_set_hook) != NULL &&
                  hook("pack filter reset", RVA(PF_RESET), reset_bytes, sizeof reset_bytes, (void *)pf_reset_hook) != NULL;
    elog("pack filter: %s", g_pf_hooked ? "on (Booster Pack filter takes packs 0-255)" : "PARTLY installed");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static int t_pf_sections = 100;
static int t_pf_in_pack(int pack, uint32_t id) { return (pack == 70 && id == 1234) || (pack == 5 && id == 55) || (pack == 200 && id == 7); }
static int t_pf_section_count(void) { return t_pf_sections; }
static uint8_t t_pf_seen_m8_set, t_pf_check_calls;
static uint64_t t_pf_seen_m8;
static uint8_t t_pf_check(uint8_t *f, uint32_t card) { (void)card; t_pf_check_calls++; t_pf_seen_m8 = *(uint64_t *)(f + 0x48); t_pf_seen_m8_set = 1; return 1; }

static uint32_t t_pf_rand_state = 12345;
static uint32_t t_pf_rand(void) { t_pf_rand_state = t_pf_rand_state * 1103515245u + 12345u; return t_pf_rand_state >> 8; }

static void self_test_pack_filter(void)
{
    static uint8_t f[0x180], g[0x180], h[0x180];
    PfTestFn test = (PfTestFn)RVA(PF_TEST);
    PfSetFn set = (PfSetFn)RVA(PF_SET);
    PfResetFn reset = (PfResetFn)RVA(PF_RESET);
    PfCheckFn check = (PfCheckFn)RVA(PF_CHECK_WRAP);
    PfCheckFn orig0 = pf_check_orig;
    int (*inpack0)(int, uint32_t) = pf_in_pack_fn;
    int (*count0)(void) = pf_section_count_fn;
    int i, same;

    CHECK(g_pf_hooked && RVA(PF_TEST)[0] == 0xFF && RVA(PF_SET)[0] == 0xFF && RVA(PF_RESET)[0] == 0xFF &&
          RVA(PF_CHECK_WRAP)[0] == 0xFF && g_pf_game_code, "pack filter: test/set/reset replaced, check wrapped");
    memset(g_pf, 0, sizeof g_pf);

    /* the game's own test/set (copies) against ours: random bits of every category, packs < 64 */
    same = 1;
    if (g_pf_game_code) {
        PfTestFn gtest = (PfTestFn)g_pf_game_code;
        PfSetFn gset = (PfSetFn)(g_pf_game_code + 0x40);
        memset(f, 0, sizeof f); memset(g, 0, sizeof g);
        reset(f, 0); reset(g, 0);
        for (i = 0; i < 4000 && same; i++) {
            int cat = (int)(t_pf_rand() % 12), bit = (int)(t_pf_rand() % 64);
            uint8_t on = (uint8_t)(t_pf_rand() & 1);
            if (i % 500 == 250) {   /* text, card list and options also count in the enabled rule */
                *(uint16_t *)(f + 0x92) = *(uint16_t *)(g + 0x92) = (uint16_t)(t_pf_rand() & 1);
                *(void **)(f + 0x178) = *(void **)(g + 0x178) = (t_pf_rand() & 1) ? (void *)f : NULL;
                for (cat = 0; cat < 5; cat++)
                    *(uint64_t *)(f + 0x68 + 8 * cat) = *(uint64_t *)(g + 0x68 + 8 * cat) = t_pf_rand() & 3;
                cat = 3;
            }
            if (i % 997 == 500) {   /* every category non-zero: the case where the game turns the filter off */
                int k;
                for (k = 0; k < 12; k++) *(uint64_t *)(f + 8 + 8 * k) = *(uint64_t *)(g + 8 + 8 * k) = 1ull << k;
                memset(f + 0x92, 0, 2); memset(g + 0x92, 0, 2);
                *(void **)(f + 0x178) = *(void **)(g + 0x178) = NULL;
                for (k = 0; k < 5; k++) *(uint64_t *)(f + 0x68 + 8 * k) = *(uint64_t *)(g + 0x68 + 8 * k) = 1;
                cat = 0; bit = 63; on = 0;
            }
            set(f, cat, bit, on);
            gset(g, cat, bit, on);
            if (memcmp(f, g, sizeof f) != 0 || test(f, cat, bit) != gtest(g, cat, bit) ||
                test(f, (cat + 1) % 12, bit) != gtest(g, (cat + 1) % 12, bit)) {
                elog("  pack filter: differs from the game after set(%d, %d, %d)", cat, bit, on);
                same = 0;
            }
        }
        /* reset: masks kept / cleared exactly like the game's (from a dirty object) */
        memset(h, 0x5A, sizeof h);
        *(uint64_t *)(h + 0x48) = 0x30;
        reset(h, 1);
        same = same && *(uint64_t *)(h + 0x48) == 0x30 && h[0x92] == 0 && h[0x173] == 0 && h[0x174] == 0x5A &&
               *(void **)(h + 0x178) == NULL && *(uint64_t *)(h + 0x68) == 1 && *(uint64_t *)(h + 0x70) == 0 &&
               *(uint64_t *)(h + 0x88) == 0 && h[0x90] == 1 && h[0x91] == 0x5A && *(uint64_t *)(h + 0) == 0x5A5A5A5A5A5A5A5Aull;
        reset(h, 0);
        same = same && *(uint64_t *)(h + 8) == 0 && *(uint64_t *)(h + 0x48) == 0 && *(uint64_t *)(h + 0x60) == 0;
    }
    CHECK(same, "pack filter: test/set/reset = the game's for packs 0-63 and every other category (4000 random sets)");

    /* packs 64+ */
    memset(f, 0, sizeof f);
    reset(f, 0);
    set(f, PF_CAT, 5, 1);
    set(f, PF_CAT, 70, 1);
    set(f, PF_CAT, 255, 1);
    CHECK(*(uint64_t *)(f + 0x48) == (1ull << 5) && *(uint64_t *)(f + 0x50) == 0 && *(uint64_t *)(f + 0x58) == 0 &&
          *(uint64_t *)(f + 0x60) == 0 && *(uint64_t *)(f + 0x68) == 1,
          "pack filter: packs 70 / 255 leave categories 9-11 and the options alone");
    CHECK(test(f, PF_CAT, 5) && test(f, PF_CAT, 70) && test(f, PF_CAT, 255) && !test(f, PF_CAT, 71) &&
          !test(f, PF_CAT, 6) && !test(f, 9, 6) && !test(f, 11, 63), "pack filter: test sees packs 5, 70, 255 only");
    set(f, PF_CAT, 70, 0);
    CHECK(!test(f, PF_CAT, 70) && test(f, PF_CAT, 255) && f[0x90] == 1, "pack filter: pack 70 cleared, 255 kept");
    set(f, PF_CAT, 255, 0);
    CHECK(pf_live(f) == NULL, "pack filter: no packs 64+ left -> the game's own path");

    /* the check wrapper (game check and pack_list replaced by stubs) */
    pf_check_orig = t_pf_check;
    pf_in_pack_fn = t_pf_in_pack;
    pf_section_count_fn = t_pf_section_count;
    t_pf_check_calls = 0; t_pf_seen_m8_set = 0;
    CHECK(check(f, 1234) == 1 && t_pf_check_calls == 1 && t_pf_seen_m8 == (1ull << 5),
          "pack filter: no packs 64+ -> the game's check with its own mask");
    set(f, PF_CAT, 70, 1);
    t_pf_check_calls = 0;
    CHECK(check(f, 1234) == 1 && t_pf_check_calls == 1 && t_pf_seen_m8 == 0 && *(uint64_t *)(f + 0x48) == (1ull << 5),
          "pack filter: card in pack 70 -> the game's check without category 8, mask restored");
    t_pf_check_calls = 0;
    CHECK(check(f, 55) == 1 && t_pf_check_calls == 1, "pack filter: card in pack 5 (with pack 70 selected) passes");
    t_pf_check_calls = 0;
    CHECK(check(f, 999) == 0 && t_pf_check_calls == 0, "pack filter: card in no selected pack -> filtered out");
    CHECK(check(f, 0x80000000u | 1234) == 1, "pack filter: the card id's top bit is ignored (as the game's id getter)");
    set(f, PF_CAT, 200, 1);
    t_pf_sections = 150;
    t_pf_check_calls = 0;
    CHECK(check(f, 7) == 0 && t_pf_check_calls == 0, "pack filter: pack 200 past the pack_list sections -> ignored");
    t_pf_sections = 256;
    CHECK(check(f, 7) == 1, "pack filter: pack 200 with 256 sections -> passes");
    f[0x90] = 0;
    t_pf_check_calls = 0;
    CHECK(check(f, 999) == 1 && t_pf_check_calls == 1, "pack filter: filter off (+0x90 = 0) -> the game's check");
    f[0x90] = 1;

    /* reset: keep_masks keeps packs 64+, a full reset drops them */
    reset(f, 1);
    CHECK(test(f, PF_CAT, 70) && test(f, PF_CAT, 5), "pack filter: reset keeping masks keeps packs 64+");
    reset(f, 0);
    CHECK(!test(f, PF_CAT, 70) && !test(f, PF_CAT, 5) && pf_live(f) == NULL, "pack filter: full reset drops packs 64+");

    /* a new filter at the same address (constructor state: enabled 0) does not get the old packs 64+ */
    set(f, PF_CAT, 90, 1);
    memset(f, 0, sizeof f);                     /* what an owner's constructor leaves */
    CHECK(!test(f, PF_CAT, 90), "pack filter: constructor state -> no packs 64+");
    set(f, 2, 3, 1);
    f[0x90] = 1;
    CHECK(!test(f, PF_CAT, 90), "pack filter: first set on a new filter forgets the old one's packs 64+");

    /* the menu's working copy: copy in tile by tile (as 0x1401d9000), then copy out (as 0x1401d87d0) */
    memset(g, 0, sizeof g); memset(h, 0, sizeof h);
    reset(g, 0);
    set(g, PF_CAT, 3, 1); set(g, PF_CAT, 64, 1); set(g, PF_CAT, 130, 1);
    for (i = 0; i < 160; i++) set(h, PF_CAT, i, test(g, PF_CAT, i));
    CHECK(test(h, PF_CAT, 3) && test(h, PF_CAT, 64) && test(h, PF_CAT, 130) && !test(h, PF_CAT, 65) &&
          *(uint64_t *)(h + 0x48) == 8 && h[0x90] == 1, "pack filter: tile-by-tile copy carries packs 64+");
    set(h, PF_CAT, 130, 0);
    for (i = 0; i < 160; i++) set(g, PF_CAT, i, test(h, PF_CAT, i));
    CHECK(!test(g, PF_CAT, 130) && test(g, PF_CAT, 64) && !test(h, PF_CAT, 130), "pack filter: copy back, each filter its own");

    /* the side table: freed slots are reused, the least recently used filter gives way when all hold packs */
    memset(g_pf, 0, sizeof g_pf);
    {
        static uint8_t many[PF_SLOTS + 1][0x180];
        int kept = 1;
        for (i = 0; i <= PF_SLOTS; i++) { reset(many[i], 0); set(many[i], PF_CAT, 100, 1); }
        CHECK(!test(many[0], PF_CAT, 100) && test(many[PF_SLOTS], PF_CAT, 100),
              "pack filter: 33rd filter with packs 64+ -> the oldest forgets them");
        for (i = 1; i <= PF_SLOTS; i++) if (!test(many[i], PF_CAT, 100)) kept = 0;
        CHECK(kept, "pack filter: the other 32 keep theirs");
        set(many[5], PF_CAT, 100, 0);
        set(many[0], PF_CAT, 101, 1);
        CHECK(test(many[0], PF_CAT, 101) && test(many[6], PF_CAT, 100), "pack filter: an emptied slot is reused first");
    }

    memset(g_pf, 0, sizeof g_pf);
    pf_check_orig = orig0;
    pf_in_pack_fn = inpack0;
    pf_section_count_fn = count0;
    t_pf_sections = 100;
}
