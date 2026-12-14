/* ---- v10.6.83: Dear Days 1's sleeves and playmat (ids past Dear Days 2's own) -------------------------------------------
 * #included from vgdd2_engine.c. User 2026-11-10: "import all the playmats and sleeves from DD1 that DOESN'T EXIST in DD2"
 * (sold in the shop). modding/dd1supply.py adds 65 sleeves (ids 278-342) and the "VGDD" playmat (id 22) as
 * supply_list.tbb rows (section 2 sleeves / 3 playmats, row index = id), names in supply_list.mbb and shop_buy rows; the
 * menus (deck editor, shop, collection) take any number of rows. Two things in the exe do not:
 *
 * 1. Playmats in fights. 0x140125270 (once per side) turns the deck's playmat id (deck +0x1DC, 0x140135b80) into a
 *    resource index through a 22-entry table on the stack (copied from 0x14074d530: id -> 14 + id) at 0x140125343 /
 *    0x1401253fb, and 0x140153b90(.., index, out) loads entry `index` of the 44-entry resource table 0x140758060
 *    ({u32 kind 2, char *path, char *""}; 14-35 = bg_playmat00-21; `cmp r8d, 0x2b` at 0x140153ba2). Id 22 read past the
 *    stack table. Mid hooks at both lookups map ids 22+ to indices 44+, and one at the bound check hands out our own
 *    entries for those (environment/fight/prefab/bg_playmatNN_0.lcprefab, made by dd1supply.py from playmat 12 with
 *    Dear Days 1's mat texture). The three callbacks ALWAYS resume past what they replace (the stolen bytes end in a
 *    relative je / hold RIP-relative leas and are never run), for every id, emulating the game's own code.
 * 2. The deck list's sleeve picker (SleeveSelect, DeckMenu) keeps sleeve rows in one byte: 0x14028e190 (id -> row)
 *    returns `movzx eax, bl`, 0x14037c690 passes it on as a byte three times, 0x14037d02c hands the apply function
 *    0x14037caf0 `movzx edx, al`, which takes `movzx esi, dl`; 0x14028e210 (row -> id) starts with `movzx ebx, cl` and its
 *    list builder 0x14035c500 calls it with `movzx ecx, bl`. So rows 256+ (Dear Days 2's own 256-277 too) showed and
 *    picked row - 256. Nine 3-byte patches widen them to 32 bits (every caller passes a full value: 0x140257411 /
 *    0x140257550 the deck's +0x148 / +0x144 sleeve ids, the others loop counters). All or nothing. */

#define SUP_EXTRA_MATS  8             /* playmat ids 22-29 get resource indices 44-51 */
#define SUP_FIRST_MAT   22
#define SUP_FIRST_RES   44

typedef struct { uint32_t kind, pad; const char *path; const char *none; } SupRes;
static SupRes g_sup_res[SUP_EXTRA_MATS];
static char g_sup_paths[SUP_EXTRA_MATS][64];
static int g_sup_mats_on, g_sup_sleeves_on;

/* playmat id -> resource index (0 = none: the game skips the mat) */
static uint32_t sup_mat_index(int id, const uint8_t *table)
{
    if (id >= 0 && id < SUP_FIRST_MAT) return *(const uint32_t *)(table + (size_t)id * 8);
    if (id >= SUP_FIRST_MAT && id < SUP_FIRST_MAT + SUP_EXTRA_MATS) return (uint32_t)(SUP_FIRST_RES + id - SUP_FIRST_MAT);
    return 15;                                          /* an unknown id: playmat 01 (the game's reset default) */
}

/* 0x14012533d: movsx rcx, ax ; xor edi, edi ; mov r14d, [rsp + rcx*8 + 0x20] ; test r14d, r14d ; je 0x1401253dc */
static void sup_mat_a_cb(Regs *r)
{
    int id = (int16_t)r->rax;
    uint32_t v = sup_mat_index(id, (const uint8_t *)(r->rsp + 0x20));
    r->rcx = (uint64_t)(int64_t)id;
    r->rdi = 0;
    r->r14 = v;
    r->resume = (uint64_t)RVA(v ? 0x140125351 : 0x1401253dc);
}

/* 0x1401253f7: movsx rcx, ax ; mov r14d, [rsp + rcx*8 + 0x24] ; test r14d, r14d ; je 0x140125494 (the other side) */
static void sup_mat_b_cb(Regs *r)
{
    int id = (int16_t)r->rax;
    uint32_t v = sup_mat_index(id, (const uint8_t *)(r->rsp + 0x24));
    r->rcx = (uint64_t)(int64_t)id;
    r->r14 = v;
    r->resume = (uint64_t)RVA(v ? 0x140125409 : 0x140125494);
}

/* 0x140153ba2: cmp r8d, 0x2b ; ja 0x140153e59 ; movsxd rax, r8d ; lea r12, [__ImageBase] ; lea rdi, [r12 + 0x758060] ;
 * lea rcx, [rax + rax*2] ; lea rdi, [rdi + rcx*8]   -> resume at the `test rdi, rdi` 0x140153bc6 */
static void sup_res_cb(Regs *r)
{
    int32_t idx = (int32_t)r->r8;
    uint8_t *base = RVA(0x140000000);
    if ((uint32_t)idx <= 0x2B) {
        r->rdi = (uint64_t)(base + 0x758060 + (size_t)idx * 24);
    } else if (idx >= SUP_FIRST_RES && idx < SUP_FIRST_RES + SUP_EXTRA_MATS) {
        r->rdi = (uint64_t)&g_sup_res[idx - SUP_FIRST_RES];
    } else {
        r->resume = (uint64_t)RVA(0x140153e59);         /* the game's "no such entry" */
        return;
    }
    r->rax = (uint64_t)(int64_t)idx;
    r->rcx = (uint64_t)(int64_t)idx * 3;
    r->r12 = (uint64_t)base;
    r->resume = (uint64_t)RVA(0x140153bc6);
}

static const struct { uint64_t va; uint8_t from[3], to[3]; } g_sup_widen[] = {
    {0x14028e1f3, {0x0F, 0xB6, 0xC3}, {0x8B, 0xC3, 0x90}},   /* id -> row: movzx eax, bl  -> mov eax, ebx */
    {0x14037c6d4, {0x0F, 0xB6, 0xC0}, {0x90, 0x90, 0x90}},   /* movzx eax, al (x3) */
    {0x14037c701, {0x0F, 0xB6, 0xC0}, {0x90, 0x90, 0x90}},
    {0x14037c71a, {0x0F, 0xB6, 0xC0}, {0x90, 0x90, 0x90}},
    {0x14037d02c, {0x0F, 0xB6, 0xD0}, {0x8B, 0xD0, 0x90}},   /* movzx edx, al -> mov edx, eax */
    {0x14037cb11, {0x0F, 0xB6, 0xF2}, {0x8B, 0xF2, 0x90}},   /* apply: movzx esi, dl -> mov esi, edx */
    {0x14028e216, {0x0F, 0xB6, 0xD9}, {0x8B, 0xD9, 0x90}},   /* row -> id: movzx ebx, cl -> mov ebx, ecx */
    {0x14035c5de, {0x0F, 0xB6, 0xCB}, {0x8B, 0xCB, 0x90}},   /* list builder: movzx ecx, bl -> mov ecx, ebx */
    {0x14035c602, {0x0F, 0xB6, 0xCB}, {0x8B, 0xCB, 0x90}},
};
#define SUP_WIDEN ((int)(sizeof g_sup_widen / sizeof g_sup_widen[0]))

static void install_dd1_supply(void)
{
    static const uint8_t a_b[20] = {0x48, 0x0F, 0xBF, 0xC8, 0x33, 0xFF, 0x44, 0x8B, 0x74, 0xCC, 0x20, 0x45, 0x85, 0xF6,
                                    0x0F, 0x84, 0x8B, 0x00, 0x00, 0x00};
    static const uint8_t b_b[18] = {0x48, 0x0F, 0xBF, 0xC8, 0x44, 0x8B, 0x74, 0xCC, 0x24, 0x45, 0x85, 0xF6,
                                    0x0F, 0x84, 0x8B, 0x00, 0x00, 0x00};
    static const uint8_t r_b[36] = {0x41, 0x83, 0xF8, 0x2B, 0x0F, 0x87, 0xAD, 0x02, 0x00, 0x00, 0x49, 0x63, 0xC0,
                                    0x4C, 0x8D, 0x25, 0x4A, 0xC4, 0xEA, 0xFF, 0x49, 0x8D, 0xBC, 0x24, 0x60, 0x80,
                                    0x75, 0x00, 0x48, 0x8D, 0x0C, 0x40, 0x48, 0x8D, 0x3C, 0xCF};
    static const uint8_t table0[16] = {14, 0, 0, 0, 14, 0, 0, 0, 15, 0, 0, 0, 15, 0, 0, 0};   /* 0x14074d530 */
    const SupRes *r35 = (const SupRes *)(RVA(0x140758060) + 35 * 24);
    int i, ok;
    DWORD old;
    for (i = 0; i < SUP_EXTRA_MATS; i++) {
        sprintf_s(g_sup_paths[i], sizeof g_sup_paths[i], "environment/fight/prefab/bg_playmat%02d_0.lcprefab", SUP_FIRST_MAT + i);
        g_sup_res[i].kind = 2;
        g_sup_res[i].path = g_sup_paths[i];
        g_sup_res[i].none = "";
    }
    if (memcmp(RVA(0x14012533d), a_b, sizeof a_b) == 0 && memcmp(RVA(0x1401253f7), b_b, sizeof b_b) == 0 &&
        memcmp(RVA(0x140153ba2), r_b, sizeof r_b) == 0 && memcmp(RVA(0x14074d530), table0, sizeof table0) == 0 &&
        r35->kind == 2 && r35->path && strcmp(r35->path, "environment/fight/prefab/bg_playmat21_0.lcprefab") == 0)
        g_sup_mats_on = mid_hook("dd1 playmats: resource entry", RVA(0x140153ba2), r_b, sizeof r_b, sup_res_cb) &&
                        mid_hook("dd1 playmats: side 1 id", RVA(0x14012533d), a_b, sizeof a_b, sup_mat_a_cb) &&
                        mid_hook("dd1 playmats: side 2 id", RVA(0x1401253f7), b_b, sizeof b_b, sup_mat_b_cb);
    ok = 1;
    for (i = 0; i < SUP_WIDEN; i++) ok &= memcmp(RVA(g_sup_widen[i].va), g_sup_widen[i].from, 3) == 0;
    if (ok) {
        for (i = 0; i < SUP_WIDEN; i++) {
            uint8_t *p = RVA(g_sup_widen[i].va);
            if (!VirtualProtect(p, 3, PAGE_EXECUTE_READWRITE, &old)) { ok = 0; continue; }
            memcpy(p, g_sup_widen[i].to, 3);
            VirtualProtect(p, 3, old, &old);
            FlushInstructionCache(GetCurrentProcess(), p, 3);
        }
        g_sup_sleeves_on = ok;
    }
    elog("v10.6.83 Dear Days 1 supply: playmat ids %d-%d in fights %s; sleeve picker rows past 255 %s",
         SUP_FIRST_MAT, SUP_FIRST_MAT + SUP_EXTRA_MATS - 1, g_sup_mats_on ? "ok" : "NOT installed (unexpected bytes)",
         g_sup_sleeves_on ? "widened" : "NOT widened (unexpected bytes)");
}

static void self_test_dd1_supply(void)
{
    uint8_t stack[0x200];
    Regs r;
    int i, ok;
    elog("v10.6.83 Dear Days 1 sleeves / playmat:");
    CHECK(g_sup_mats_on, "playmat hooks installed (2 id lookups + resource entry)");
    CHECK(g_sup_sleeves_on, "sleeve picker widened (9 sites)");
    ok = 1;
    for (i = 0; i < SUP_WIDEN; i++) ok &= memcmp(RVA(g_sup_widen[i].va), g_sup_widen[i].to, 3) == 0;
    CHECK(ok, "widened bytes in place");
    /* id lookups on a fake stack table (as 0x14074d530 copies it: id k -> 14 + k for both sides) */
    memset(stack, 0, sizeof stack);
    for (i = 0; i < 22; i++) { *(uint32_t *)(stack + 0x20 + i * 8) = 14 + i; *(uint32_t *)(stack + 0x24 + i * 8) = 14 + i; }
    memset(&r, 0, sizeof r);
    r.rsp = (uint64_t)stack; r.rax = 0x12340005; r.rdi = 77;
    sup_mat_a_cb(&r);
    CHECK(r.r14 == 19 && r.rcx == 5 && r.rdi == 0 && r.resume == (uint64_t)RVA(0x140125351), "side 1: id 5 -> 19 as the game");
    r.rax = 22; r.resume = 0;
    sup_mat_a_cb(&r);
    CHECK(r.r14 == 44 && r.resume == (uint64_t)RVA(0x140125351), "side 1: id 22 -> resource 44");
    r.rax = 0xFFFF; r.resume = 0;                       /* -1 */
    sup_mat_a_cb(&r);
    CHECK(r.r14 == 15 && r.rcx == (uint64_t)-1, "side 1: unknown id -> playmat 01");
    *(uint32_t *)(stack + 0x20 + 3 * 8) = 0;
    r.rax = 3; r.resume = 0;
    sup_mat_a_cb(&r);
    CHECK(r.r14 == 0 && r.resume == (uint64_t)RVA(0x1401253dc), "side 1: index 0 -> the game's 'no mat' branch");
    r.rax = 23; r.resume = 0;
    sup_mat_b_cb(&r);
    CHECK(r.r14 == 45 && r.rcx == 23 && r.resume == (uint64_t)RVA(0x140125409), "side 2: id 23 -> resource 45");
    r.rax = 21; r.resume = 0;
    sup_mat_b_cb(&r);
    CHECK(r.r14 == 35, "side 2: id 21 -> 35 as the game");
    /* resource entries */
    memset(&r, 0, sizeof r);
    r.r8 = 15;
    sup_res_cb(&r);
    CHECK(r.rdi == (uint64_t)(RVA(0x140758060) + 15 * 24) && r.r12 == (uint64_t)RVA(0x140000000) && r.rcx == 45 &&
          r.resume == (uint64_t)RVA(0x140153bc6), "resource 15: the game's entry (bg_playmat01)");
    memset(&r, 0, sizeof r);
    r.r8 = 44;
    sup_res_cb(&r);
    CHECK(r.rdi == (uint64_t)&g_sup_res[0] && strcmp(g_sup_res[0].path, "environment/fight/prefab/bg_playmat22_0.lcprefab") == 0 &&
          g_sup_res[0].kind == 2 && r.resume == (uint64_t)RVA(0x140153bc6), "resource 44: our bg_playmat22_0 entry");
    memset(&r, 0, sizeof r);
    r.r8 = 0x2C + SUP_EXTRA_MATS;
    sup_res_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x140153e59), "resource past ours: the game's 'no such entry'");
    memset(&r, 0, sizeof r);
    r.r8 = (uint64_t)(uint32_t)-1;
    sup_res_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x140153e59), "negative resource index: 'no such entry'");
}
