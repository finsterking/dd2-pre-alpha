/* Navigator lists past 58 characters (v10.6.58), included by vgdd2_engine.c.
 *
 * The game keeps the characters of the navigator table (table 0xa1, one row per character) in two lists capped at 58
 * (0x3a): with Matt (58) the table is full, so fan characters 59-60 (mod dd2_rp_fighters: Tristen, Hao) need more room.
 *
 * 1. The navigator screen (class at vtable 0x1407b9488, constructor 0x1401e1ff0, one object of 0x8498 bytes allocated
 *    at 0x1401e6c8a): int count +0x8370, int ids[58] +0x8374 (filled by 0x1401e1270 from the rows that pass their
 *    unlock check, guard 0x1401e1410), u8 flags[58] +0x845c (one per table row), and the object ends there. The object
 *    is made 0x85d8 bytes and both arrays move to its new tail: ids[64] at +0x8498, flags[64] at +0x8598; every
 *    instruction that addresses them gets the new displacement (all are disp32, so only the four bytes change), the
 *    guard becomes 64 and the constructor's clears cover the new arrays. The count stays at +0x8370. The sized delete
 *    of the destructor (0x1401e2908, ignored by the allocator) gets the new size too.
 * 2. A second list (vector at +0x4d30 of another screen, filled by 0x1401e5870) is reserved at the table's row count,
 *    but its guard 0x1401e59e7 compares that capacity with 58, so at 58 rows it stayed empty: the guard becomes 64.
 * Characters 1-58 behave as before. Every site is checked byte for byte first; nothing is written unless all match. */

#define NAVL_OLD_SIZE   0x8498u
#define NAVL_NEW_SIZE   0x8998u          /* v10.6.148 (0x85d8 for 64, 0x8690 for 100) */
#define NAVL_IDS        0x8498u          /* ids[256]   (was +0x8374, 58 entries) */
#define NAVL_FLAGS      0x8898u          /* flags[256] right after ids (was +0x845c, 58 entries; v10.6.58 +0x8598) */
#define NAVL_CAP        0x100            /* entries the arrays hold (v10.6.148: 256; the table rows stay below it) */
/* v10.6.148: the guards were "cmp count, imm8 ; jge full", so at most 127. Now "cmp count, 0xFF (= -1) ; jae full": never
   full, and the arrays hold every row the navigator table has (character numbers stay below 200, so < 256 rows). */
#define NAVL_NEVER      0xff
#define NAVL_JAE        0x73             /* was 0x7d jge */

typedef struct NavlSite {
    uint64_t va;
    uint8_t len;                         /* instruction length */
    uint8_t bytes[8];                    /* the instruction as the game has it */
    uint8_t at, size;                    /* where the value sits in it, 1 or 4 bytes */
    uint32_t to;                         /* the new value */
} NavlSite;

static const NavlSite g_navl_sites[] = {
    /* navigator screen: ids */
    {0x1401e02c0, 8, {0x44, 0x8b, 0x84, 0x87, 0x74, 0x83, 0x00, 0x00}, 4, 4, NAVL_IDS},
    {0x1401e036f, 7, {0x4c, 0x8d, 0xbf, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},
    {0x1401e0a4c, 7, {0x48, 0x8d, 0x8f, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},
    {0x1401e0f10, 7, {0x8b, 0x9c, 0x87, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},
    {0x1401e0f81, 7, {0x8b, 0x9c, 0x87, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},
    {0x1401e1009, 7, {0x8b, 0x9c, 0x87, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},
    {0x1401e1419, 7, {0x89, 0x8c, 0x85, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},
    {0x1401e21af, 7, {0x48, 0x8d, 0x8f, 0x74, 0x83, 0x00, 0x00}, 3, 4, NAVL_IDS},     /* memset(ids, 0, ...) */
    {0x1401e21b8, 6, {0x41, 0xb8, 0xe8, 0x00, 0x00, 0x00}, 2, 4, NAVL_NEW_SIZE - NAVL_IDS}, /* ... 0xe8 -> ids AND flags (v10.6.146:
                                                                                          the clears below cover only 58 flags) */
    /* navigator screen: flags */
    {0x1401e0333, 8, {0x44, 0x38, 0x8c, 0x38, 0x5c, 0x84, 0x00, 0x00}, 4, 4, NAVL_FLAGS},
    {0x1401e0368, 7, {0x4c, 0x8d, 0xb7, 0x5c, 0x84, 0x00, 0x00}, 3, 4, NAVL_FLAGS},
    {0x1401e0548, 8, {0x80, 0xbc, 0x38, 0x5c, 0x84, 0x00, 0x00, 0x00}, 3, 4, NAVL_FLAGS},
    {0x1401e0def, 8, {0x0f, 0xb6, 0x9c, 0x38, 0x5c, 0x84, 0x00, 0x00}, 4, 4, NAVL_FLAGS},
    {0x1401e13e5, 8, {0x41, 0x88, 0x84, 0x2e, 0x5c, 0x84, 0x00, 0x00}, 4, 4, NAVL_FLAGS},
    /* constructor clears of the flags: 16 + 16 + 16 + 8 + 2 bytes, now from +0x8598 */
    {0x1401e21c8, 7, {0x0f, 0x11, 0x87, 0x5c, 0x84, 0x00, 0x00}, 3, 4, NAVL_FLAGS},
    {0x1401e21cf, 7, {0x0f, 0x11, 0x87, 0x6c, 0x84, 0x00, 0x00}, 3, 4, NAVL_FLAGS + 0x10},
    {0x1401e21d6, 7, {0x0f, 0x11, 0x87, 0x7c, 0x84, 0x00, 0x00}, 3, 4, NAVL_FLAGS + 0x20},
    {0x1401e21dd, 7, {0x48, 0x89, 0x87, 0x8c, 0x84, 0x00, 0x00}, 3, 4, NAVL_FLAGS + 0x30},
    {0x1401e21e4, 7, {0x66, 0x89, 0x87, 0x94, 0x84, 0x00, 0x00}, 3, 4, NAVL_FLAGS + 0x38},
    /* guard, object size, sized delete */
    {0x1401e1410, 3, {0x83, 0xf8, 0x3a}, 2, 1, NAVL_NEVER},
    {0x1401e1413, 2, {0x7d, 0x11}, 0, 1, NAVL_JAE},
    {0x1401e6c8a, 5, {0xba, 0x98, 0x84, 0x00, 0x00}, 1, 4, NAVL_NEW_SIZE},
    {0x1401e2908, 5, {0xba, 0x98, 0x84, 0x00, 0x00}, 1, 4, NAVL_NEW_SIZE},
    /* second list's guard */
    {0x1401e59e7, 8, {0x41, 0x83, 0xbf, 0x40, 0x4d, 0x00, 0x00, 0x3a}, 7, 1, NAVL_NEVER},
    {0x1401e59f3, 2, {0x7d, 0x1b}, 0, 1, NAVL_JAE},
};
#define NAVL_COUNT (sizeof g_navl_sites / sizeof g_navl_sites[0])

static int g_navl_done;

/* the site as it is now: 0 = the game's bytes, 1 = already ours, -1 = neither */
static int navl_state(const NavlSite *s)
{
    const uint8_t *p = RVA(s->va);
    uint8_t want[8];
    memcpy(want, s->bytes, s->len);
    if (s->size == 4) memcpy(want + s->at, &s->to, 4);
    else want[s->at] = (uint8_t)s->to;
    if (memcmp(p, s->bytes, s->len) == 0) return 0;
    if (memcmp(p, want, s->len) == 0) return 1;
    return -1;
}

static void install_nav_limit(void)
{
    size_t i;
    for (i = 0; i < NAVL_COUNT; i++) {
        if (navl_state(&g_navl_sites[i]) < 0) {
            elog("navigator lists: unexpected bytes at %p, limit stays 58", (void *)RVA(g_navl_sites[i].va));
            return;
        }
    }
    for (i = 0; i < NAVL_COUNT; i++) {
        const NavlSite *s = &g_navl_sites[i];
        uint8_t *p = RVA(s->va) + s->at;
        DWORD old;
        if (!VirtualProtect(p, s->size, PAGE_EXECUTE_READWRITE, &old)) {
            elog("navigator lists: cannot write %p (%u of %u done)", (void *)p, (unsigned)i, (unsigned)NAVL_COUNT);
            return;
        }
        if (s->size == 4) memcpy(p, &s->to, 4);
        else *p = (uint8_t)s->to;
        VirtualProtect(p, s->size, old, &old);
        FlushInstructionCache(GetCurrentProcess(), p, s->size);
    }
    g_navl_done = 1;
    elog("navigator lists: no cap, room for %d rows (%u sites, screen object 0x%x bytes)", NAVL_CAP, (unsigned)NAVL_COUNT, NAVL_NEW_SIZE);
}

static void selftest_nav_limit(void)
{
    size_t i;
    int all = 1;
    for (i = 0; i < NAVL_COUNT; i++) all &= navl_state(&g_navl_sites[i]) == 1;
    CHECK(g_navl_done && all, "navigator lists: every site patched (ids +0x8498, flags +0x8898, 256 rows, object 0x8998, guards never full)");
    CHECK(NAVL_IDS + 4 * NAVL_CAP <= NAVL_FLAGS && NAVL_FLAGS + NAVL_CAP <= NAVL_NEW_SIZE && NAVL_IDS >= NAVL_OLD_SIZE,
          "navigator lists: new arrays fit in the grown object, after the old end");
    CHECK(NAVL_FLAGS == NAVL_IDS + 4 * NAVL_CAP && NAVL_CAP > FAN_LAST,
          "navigator lists: flags follow ids (one memset clears both), room for a row per character number");
}
