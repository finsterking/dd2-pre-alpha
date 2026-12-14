/* ---- v10.6.177: the fight's 512 ability slots --------------------------------------------------------------------------
 * #included from vgdd2_engine.c after sealed.c / gunits.c.
 *
 * FightAbilityMgr keeps every ability object of a fight in ONE pool of 512 slots (0x320 bytes each at mgr +0x108, ring
 * index mgr +0x64108): free_slot 0x1402f4ad0 returns -1 when all are used and ability_instantiate 0x1402f4da0 then makes
 * nothing, silently. Both players' cards and tokens share it, the CPU's side first. A deck of mod cards with many
 * text-only rows filled it (2026-11-15), so the last cards made had no abilities.
 *   1. ability_row_lookup 0x1402f42f0(mgr, card, index, x) is detoured: a MOD card's (id >= 8721) row that does nothing -
 *      CONT kind 1, no steps, no keyword, no continuous kind, no circles, no trigger, no flags (the text-only placeholders the
 *      importers write per printed paragraph) - makes no object (NULL, as for an id with no
 *      row; both callers test it). Retail rows are left alone. Same linear search as the game (rows mgr +0x75838, count
 *      +0x7582c, row +0 id, +4 index).
 *   2. free_slot is wrapped to log a full pool, so a deck that still overflows shows in the engine log.
 * shortcut: the pool itself stays 512 (it is inline in the manager); upgrade to a moved, larger pool if a fight still
 * logs "full". */

#define AP_MOD_FIRST   8721                 /* first id no retail card uses (vgdd2-data-formats: free 8721-11999) */
#define AP_ROWS        0x75838
#define AP_ROW_COUNT   0x7582c

typedef void *(*ApLookupFn)(uint8_t *mgr, void *card, uint32_t index, void *x);
typedef int32_t (*ApSlotFn)(uint8_t *mgr);
typedef uint32_t *(*ApCardIdFn)(void *card);
static ApLookupFn ap_lookup_orig;
static ApSlotFn ap_slot_orig;
static ApCardIdFn ap_card_id;               /* card_id_ref 0x140116540 */
static int g_ap_skipped, g_ap_full;

/* a row that does nothing: offsets as vgsim carddb / donor abilities.py (kind +8, circle_count +0xC, keyword +0x18,
 * active_kind +0x1C, flags +0x38, triggers[0].event +0x4C, steps +0xDC) */
static int ap_row_empty(const uint8_t *r)
{
    return *(const int32_t *)(r + 8) == 1 && *(const int32_t *)(r + 0xDC) == 0 && (*(const uint32_t *)(r + 0x18) & 0xFFFF) == 0 &&
           *(const int32_t *)(r + 0x1C) == 0 && *(const int32_t *)(r + 0xC) == 0 && *(const uint32_t *)(r + 0x4C) == 0 &&
           *(const int32_t *)(r + 0x38) == 0;
}

static void *ap_lookup_hook(uint8_t *mgr, void *card, uint32_t index, void *x)
{
    int skip = 0;
    GUARDED("ability pool (row lookup)", {
        uint32_t id = mgr && card && ap_card_id ? *ap_card_id(card) & 0x7FFFFFFFu : 0;
        if (id >= AP_MOD_FIRST && id != 99999) {
            int32_t i, n = *(int32_t *)(mgr + AP_ROW_COUNT);
            uint8_t **rows = *(uint8_t ***)(mgr + AP_ROWS);
            for (i = 0; rows && i < n; i++)
                if (rows[i] && *(uint32_t *)rows[i] == id && *(uint32_t *)(rows[i] + 4) == index) {
                    skip = ap_row_empty(rows[i]);
                    break;
                }
        }
    })
    if (skip) { g_ap_skipped++; return NULL; }
    return ap_lookup_orig(mgr, card, index, x);
}

static int32_t ap_slot_hook(uint8_t *mgr)
{
    int32_t r = ap_slot_orig(mgr);
    if (r < 0 && g_ap_full++ < 5)
        elog("ability pool: all 512 ability slots of this fight are in use, an ability was NOT made (%d empty mod rows "
             "skipped so far)", g_ap_skipped);
    return r;
}

/* the row lookup detour is installed by install_abilitypool_lookup, which the add-on build calls right AFTER the author's
 * install_fastfwd (adopt-1400, his 10.6.361 fastfwd.c "rows": it hashes ability_row_lookup's first 0xB5 bytes and mid-hooks
 * 0x1402f430d; ours rewrites only the first 16 bytes, so after his install both stay on). Without a call to it (an engine
 * without fastfwd's rows part) install_abilitypool does it itself. */
static int g_ap_lookup_later;
static void abilitypool_lookup_after(void) { g_ap_lookup_later = 1; }   /* the add-on build, before install_abilitypool */

static void install_abilitypool_lookup(void)
{
    static const uint8_t lk[16] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57};
    ap_lookup_orig = (ApLookupFn)hook("ability pool: row lookup (empty mod rows)", RVA(0x1402f42f0), lk, sizeof lk, (void *)ap_lookup_hook);
    elog("ability pool: empty mod rows %s", ap_lookup_orig ? "make no ability" : "OFF");
}

static void install_abilitypool(void)
{
    static const uint8_t fs[16] = {0x45, 0x33, 0xc9, 0x0f, 0x1f, 0x40, 0x00, 0x66, 0x0f, 0x1f, 0x84, 0x00, 0x00, 0x00, 0x00, 0x00};
    ap_card_id = (ApCardIdFn)RVA(0x140116540);
    if (!g_ap_lookup_later) install_abilitypool_lookup();
    ap_slot_orig = (ApSlotFn)hook("ability pool: free slot (full log)", RVA(0x1402f4ad0), fs, sizeof fs, (void *)ap_slot_hook);
    elog("ability pool: full-pool log %s%s", ap_slot_orig ? "on" : "OFF", g_ap_lookup_later ? " (row lookup after fastfwd.c)" : "");
}

static uint32_t t_ap_id;
static int t_ap_orig_calls;
static uint32_t *t_ap_card_id(void *card) { (void)card; return &t_ap_id; }
static void *t_ap_lookup(uint8_t *mgr, void *card, uint32_t index, void *x) { (void)mgr; (void)card; (void)index; (void)x; t_ap_orig_calls++; return (void *)1; }

static void self_test_abilitypool(void)
{
    static uint8_t mgr[AP_ROWS + 16], empty_row[0x1BE8], real_row[0x1BE8], card[8];
    static uint8_t *rows[2];
    ApLookupFn l0 = ap_lookup_orig;
    ApCardIdFn c0 = ap_card_id;
    elog("self test: ability pool (v10.6.177)");
    CHECK(ap_lookup_orig && RVA(0x1402f42f0)[0] == 0xFF && ap_slot_orig && RVA(0x1402f4ad0)[0] == 0xFF, "ability pool hooks installed");
    *(uint32_t *)empty_row = 11316; *(uint32_t *)(empty_row + 4) = 0; *(int32_t *)(empty_row + 8) = 1;
    *(uint32_t *)real_row = 11316; *(uint32_t *)(real_row + 4) = 1; *(int32_t *)(real_row + 8) = 2; *(int32_t *)(real_row + 0xDC) = 3;
    rows[0] = empty_row; rows[1] = real_row;
    *(uint8_t ***)(mgr + AP_ROWS) = rows; *(int32_t *)(mgr + AP_ROW_COUNT) = 2;
    ap_lookup_orig = t_ap_lookup; ap_card_id = t_ap_card_id; t_ap_orig_calls = 0;
    t_ap_id = 11316;
    CHECK(ap_lookup_hook(mgr, card, 0, NULL) == NULL && t_ap_orig_calls == 0, "an empty mod row (Gauge Zone #0) makes no ability");
    CHECK(ap_lookup_hook(mgr, card, 1, NULL) != NULL && t_ap_orig_calls == 1, "a mod row with steps goes to the game");
    *(uint32_t *)(empty_row + 0x18) = 4;
    CHECK(ap_lookup_hook(mgr, card, 0, NULL) != NULL && t_ap_orig_calls == 2, "a keyword-only row (a marker) is kept");
    *(uint32_t *)(empty_row + 0x18) = 0;
    t_ap_id = 511; *(uint32_t *)empty_row = 511;
    CHECK(ap_lookup_hook(mgr, card, 0, NULL) != NULL && t_ap_orig_calls == 3, "retail rows are left alone");
    ap_lookup_orig = l0; ap_card_id = c0;
}
