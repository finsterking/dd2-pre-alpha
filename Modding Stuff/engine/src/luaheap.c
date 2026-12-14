/* v10.6.85: the fight Lua states (the CPU players' AI scripts) get ordinary Windows memory.
 *
 * The game builds every fight Lua state (Lua::lua_mgr<GameLuaAllocater>, constructor 0x14028f2e0) on a fixed pool of
 * 0x700000 bytes (lc::LcAllocatorHeapAuto, made in 0x140173950) with a 0x28-byte header per block, and its free
 * (0x1403a77b0) walks an address-sorted list of free blocks: the more small blocks, the slower every free. The
 * game's own AI scripts allocate little, so this never shows. The fan AI's planners (packs/cpus/ai) make about a
 * hundred thousand small tables per decision: the pool fills, Lua answers every refused allocation with a full
 * emergency collection, and each of those sweeps the slow list (2026-11-11: "not enough memory" in the AI log,
 * then the game hung in 0x1403a77b0 for minutes; vgdd2_freeze.log).
 *
 * The state's allocation callback sub_14028f680(ud, ptr, osize, nsize) is replaced: blocks come from a private
 * Windows heap, each with a 16-byte header {magic, size}. A block that is not ours (a state made before this hook
 * was in place) still goes to the game's pool functions, so both kinds can live side by side; the state's
 * destructor calls lua_close (0x1402a8df0), which frees every block through this callback. LH_CAP stops a runaway
 * script (Lua then raises its ordinary "not enough memory" error). */

#define LH_MAGIC 0x5041454841554C46ull          /* "FLUAHEAP" */
#define LH_CAP ((size_t)768 << 20)

typedef struct LhHdr { uint64_t magic; uint64_t size; } LhHdr;
typedef void *(*LhPoolReallocFn)(void *alloc, void *ptr, size_t nsize);
typedef void (*LhPoolFreeFn)(void *alloc, void *ptr);

static HANDLE lh_heap;
static LhPoolReallocFn lh_pool_realloc;         /* 0x14028efe0 */
static LhPoolFreeFn lh_pool_free;               /* 0x14028f050 */
static size_t lh_now, lh_peak, lh_logged;       /* bytes in our blocks now / at most / peak already written to the log */
static uint64_t lh_blocks, lh_refused, lh_foreign;
static int g_lua_heap_ok;

static void *lh_alloc(void *ud, void *ptr, size_t osize, size_t nsize)
{
    LhHdr *h = ptr ? (LhHdr *)ptr - 1 : NULL;
    int ours = h && h->magic == LH_MAGIC;
    LhHdr *n;
    if (ptr && !ours) {                          /* a block of the game's pool */
        void *alloc = (uint8_t *)ud + 0x48;
        lh_foreign++;
        if (nsize == 0) { lh_pool_free(alloc, ptr); return NULL; }
        n = (LhHdr *)HeapAlloc(lh_heap, 0, nsize + sizeof(LhHdr));
        if (!n) return lh_pool_realloc(alloc, ptr, nsize);
        n->magic = LH_MAGIC; n->size = nsize;
        memcpy(n + 1, ptr, osize < nsize ? osize : nsize);
        lh_pool_free(alloc, ptr);
        lh_now += nsize; lh_blocks++;
        if (lh_now > lh_peak) lh_peak = lh_now;
        return n + 1;
    }
    if (nsize == 0) {
        if (h) {
            lh_now -= (size_t)h->size; lh_blocks--;
            h->magic = 0;
            HeapFree(lh_heap, 0, h);
        }
        return NULL;
    }
    if (lh_now - (h ? (size_t)h->size : 0) + nsize > LH_CAP && (!h || nsize > h->size)) { lh_refused++; return NULL; }
    n = h ? (LhHdr *)HeapReAlloc(lh_heap, 0, h, nsize + sizeof(LhHdr))
          : (LhHdr *)HeapAlloc(lh_heap, 0, nsize + sizeof(LhHdr));
    if (!n) { lh_refused++; return NULL; }       /* the old block is untouched, as Lua expects */
    if (h) lh_now -= (size_t)n->size; else lh_blocks++;
    n->magic = LH_MAGIC; n->size = nsize;
    lh_now += nsize;
    if (lh_now > lh_peak) {
        lh_peak = lh_now;
        if (lh_peak >= lh_logged + ((size_t)32 << 20)) {     /* a line per 32 MB of growth: a leak or a runaway shows */
            lh_logged = lh_peak;
            elog("lua heap: %u MB in %llu blocks (fight Lua states)", (unsigned)(lh_peak >> 20), (unsigned long long)lh_blocks);
        }
    }
    return n + 1;
}

static void install_lua_heap(void)
{
    static const uint8_t alloc_b[] = {0x48, 0x83, 0xEC, 0x28, 0x48, 0x83, 0xC1, 0x48, 0x4D, 0x85, 0xC9, 0x75, 0x0C, 0xE8,
                                      0xBE, 0xF9, 0xFF, 0xFF, 0x33, 0xC0, 0x48, 0x83, 0xC4, 0x28, 0xC3, 0x4D, 0x8B, 0xC1,
                                      0x48, 0x83, 0xC4, 0x28, 0xE9, 0x3B, 0xF9, 0xFF, 0xFF};
    static const uint8_t realloc_b[] = {0x48, 0x83, 0xEC, 0x28, 0x48, 0x8B, 0x09, 0x49, 0x8B, 0xC0, 0x4D, 0x85, 0xC0};
    static const uint8_t free_b[] = {0x48, 0x85, 0xD2, 0x74, 0x0D, 0x48, 0x8B, 0x09, 0x45, 0x33, 0xC0};
    if (memcmp(RVA(0x14028EFE0), realloc_b, sizeof realloc_b) != 0 || memcmp(RVA(0x14028F050), free_b, sizeof free_b) != 0) {
        elog("lua heap: OFF (the game's pool functions are not where expected)");
        return;
    }
    lh_pool_realloc = (LhPoolReallocFn)RVA(0x14028EFE0);
    lh_pool_free = (LhPoolFreeFn)RVA(0x14028F050);
    lh_heap = HeapCreate(0, 1 << 20, 0);
    if (!lh_heap) { elog("lua heap: OFF (no heap)"); return; }
    /* the whole 37-byte function is replaced: the copy hook() keeps of it is never run */
    if (!hook("lua heap: fight Lua states on Windows memory", RVA(0x14028F680), alloc_b, sizeof alloc_b, (void *)lh_alloc)) {
        elog("lua heap: OFF (the Lua allocation callback is not where expected)");
        return;
    }
    g_lua_heap_ok = 1;
}

static void self_test_lua_heap(void)
{
    uint8_t *a, *b;
    size_t before = lh_now;
    int i, same = 1;
    elog("lua heap self test");
    CHECK(g_lua_heap_ok && RVA(0x14028F680)[0] == 0xFF, "lua heap: the allocation callback 0x14028f680 is ours");
    a = (uint8_t *)lh_alloc(NULL, NULL, 5, 100);              /* osize of a new block = Lua's type tag */
    CHECK(a && ((LhHdr *)a - 1)->magic == LH_MAGIC && lh_now == before + 100 && ((uintptr_t)a & 15) == 0,
          "lua heap: a new block is ours, counted, 16-aligned");
    for (i = 0; i < 100; i++) a[i] = (uint8_t)i;
    b = (uint8_t *)lh_alloc(NULL, a, 100, 70000);
    for (i = 0; b && i < 100; i++) same &= b[i] == (uint8_t)i;
    CHECK(b && same && lh_now == before + 70000, "lua heap: growing a block keeps its bytes");
    b = (uint8_t *)lh_alloc(NULL, b, 70000, 40);
    for (i = 0; b && i < 40; i++) same &= b[i] == (uint8_t)i;
    CHECK(b && same && lh_now == before + 40, "lua heap: shrinking too");
    CHECK(lh_alloc(NULL, b, 40, 0) == NULL && lh_now == before && lh_alloc(NULL, NULL, 0, 0) == NULL,
          "lua heap: free gives the bytes back; freeing nothing is fine");
    CHECK(lh_alloc(NULL, NULL, 0, LH_CAP + 1) == NULL && lh_refused > 0, "lua heap: a request over the cap is refused");
}
