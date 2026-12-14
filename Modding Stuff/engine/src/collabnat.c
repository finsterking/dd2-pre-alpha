/* ---- v10.6.165: collab nations (nation 16+ on the new-deck page, flags, win statistics) ----------------------------
 * #included from vgdd2_engine.c after geb01.c. Built as a private test piece first (2026-11-14), installed the same day with
 * mods/dz_tb_buddyfight (user: "install the buddyfight as a mod"). Design + site map: Modding Stuff/notes/sets/
 * collab_nation_selector_20261114.md. Extra nations' sprites are drawn only when the loaded icon sheet has them (the
 * Buddyfight mod appends them), the page lists one only when its rows exist: with the mod off everything is retail.
 *
 * Why N1 first: the game draws a nation's flag / emblem through four helpers that look the sprite up in a 16-entry
 * table built on the stack, with NO bounds check:
 *   flag_draw   0x14027d6c0 (ctx, nation, pos, colour*)            -> sprite_draw 0x14027f980(ctx, sprite, pos, colour*)
 *   flag_size   0x14027e570 (out float[2], nation)                  -> sprite_size 0x14027fdd0(out, sprite); -1 -> {0,0}
 *   emblem_draw 0x14027d720 (ctx, nation, variant 0-2, pos, colour*) -> sprite_draw; sprite <= -1 or variant > 2: nothing
 *   emblem_size 0x14027e5e0 (out float[2], nation, variant)         -> sprite_size; -1 or variant > 2 -> {0,0}
 * Callers: the nation page (0x1403791eb, 0x140379782, 0x1403796eb, 0x1403798c5, 0x14037981a), 0x1401ed7be/0x1401ed84e
 * and 0x140047134/0x1400471f5. A deck or card of nation 16+ (Buddyfight = 19) would read past the table (stack garbage
 * = any sprite id). The four are replaced whole (hook() at the entry, trampoline unused): nations 0-15 give exactly
 * the retail tables below (copied from .rdata and byte-checked at install), 16-31 come from g_cn_ext, the rest = none.
 * v10.6.182: g_cn_ext also covers 7-10 (its sprites win while the sheet has them, else retail).
 * One difference: retail flag_draw draws sprite -1 for nations 7-10; here -1 draws nothing (no card has 7-10).
 *
 * N2, the page (menu::NationSelect, vtable 0x140833000). Its list (page +0x138, count at list +8 = page +0x140, 6 lines
 * shown) has one item per nation; item i stands for nation i+1 in six places, all mapped here:
 *   init vf13 0x140377640      count `mov [rbp-0x49],6` 0x14037777f, reserve(page+0x45d8, 6) `mov edx,6` 0x140377876
 *   item draw  0x140378dfb     lea rbx, int[6] 0x140bcefd8 (nation per item -> flag_draw)
 *   portrait   0x1403786e1 / 0x140378992  lea rcx, int[6] 0x140bceff0 (nation_chr base per item, < 0 = none)
 *   cursor -> nation  0x14037827d confirm (-> deck editor, 0 = cancel), 0x1403786b4 / 0x1403794be / 0x14037a3cd
 *              text 0x8A section 0x10 row = nation (description; NULL for a missing row and the callers read it)
 * Sites the item index reaches unchanged: text 0x8B (nationselect_cardlist) section = item index at 0x140379b82,
 * 0x14037a0f4 and 0x14037a512 (row read without a NULL check), detail panel name 0x1402800d0(nation) and 0x8E/5/nation.
 * Same sites as the Super mod's own table (their DLL lists 0x37827d / 0x3786b4 / 0x3794be / 0x37a3cd and the rest).
 * So an extra nation joins the page only when the game has all of its rows: 0x8A/0x10/n, the name, 0x8E/5/n and a
 * 0x8B block at its item position; otherwise the page stays the retail six, byte for byte the retail tables.
 * The count is written into the init code at each page open (vf13), before the game builds the list. Untested in the
 * game: whether 7+ items scroll in the 6-line list (the Super mod's 16-entry page suggests yes).
 *
 * N3, win statistics: 0x140041300(nation) (only caller 0x14018c434) bumps save counters nation+5 and nation+13 through
 * stat_bump 0x1402cc9b0(save 0x1402d1180(), id) (id clamped to -1..0x35, so no overrun, but nation 19 would count into
 * the unrelated stats 24 and 32). Replaced whole: nations 0-6 and 11-15 count as before, others are not counted (the
 * Super mod's rule; retail 7-10 would also bump other nations' counters). */

#define CN_FLAG_DRAW   0x14027d6c0
#define CN_FLAG_SIZE   0x14027e570
#define CN_EMBLEM_DRAW 0x14027d720
#define CN_EMBLEM_SIZE 0x14027e5e0
#define CN_SPRITE_DRAW 0x14027f980
#define CN_SPRITE_SIZE 0x14027fdd0
#define CN_FIRST_EXT   16
#define CN_LAST_EXT    31

typedef uint64_t (*CnSpriteDraw)(void *ctx, int sprite, void *pos, const float *colour);
typedef float *(*CnSpriteSize)(float *out, int sprite);

/* retail tables (ver.1.7.2): flag per nation, emblem per nation x variant (variants 0/1/2) */
static const int32_t g_cn_flag[16] = {52, 46, 47, 48, 49, 50, 51, -1, -1, -1, -1, 49, 48, 47, 51, 50};
static const int32_t g_cn_emblem[16][3] = {
    {-1, -1, -1}, {80, 68, 74}, {81, 69, 75}, {82, 70, 76}, {83, 71, 77}, {84, 72, 78}, {85, 73, 79},
    {-1, -1, -1}, {-1, -1, -1}, {-1, -1, -1}, {-1, -1, -1},
    {83, 71, 77}, {82, 70, 76}, {81, 69, 75}, {85, 73, 79}, {84, 72, 78}};

/* collab nations 7-10 and 16-21 (Super mod numbering, its card table and page order), in page order. Sprites = icon
 * sheet ids appended to the retail sheet (199 sprites) by sets/dz_tb_buddyfight/_data/nation_icons.py: flag, emblem
 * variants 0 / 1 / 2; drawn only while the loaded sheet has them. Showcase = 4 of OUR card ids shown behind the page;
 * {0} = no cards yet, so the nation is never listed (v10.6.182, user: "prep the rest of the collabs nation select even
 * if we dont have cards for them yet"). A nation goes live when its cards exist: put 4 of them here and rebuild. */
typedef struct CnNation { int nation; const wchar_t *name; int flag; int emblem[3]; uint32_t showcase[4]; } CnNation;
static CnNation g_cn_ext[] = {          /* not const: the self test lends nation 19 a showcase */
    {7, L"BanG Dream!", 203, {204, 205, 206}, {0}},
    {8, L"Monster Strike", 207, {208, 209, 210}, {0}},
    {9, L"SHAMAN KING", 211, {212, 213, 214}, {0}},
    {10, L"Record of Ragnarok", 215, {216, 217, 218}, {0}},
    {16, L"Touken Ranbu", 219, {220, 221, 222}, {0}},
    {17, L"CoroCoro", 223, {224, 225, 226}, {0}},
    {18, L"VSPO!", 227, {228, 229, 230}, {0}},
    /* mods/dz_tb_buddyfight PARKED 2026-11-17 (user: left for the other team; B:\Cardfight Vanguard\Buddyfight (parked)):
     * showcase {0} = not listed. With the mod back, restore DZ-TB01/001 /002 /009 /012 = {11011, 11012, 11019, 11022}. */
    {19, L"Buddyfight", 199, {200, 201, 202}, {0}},
    {20, L"Inazuma Eleven", 231, {232, 233, 234}, {0}},
    {21, L"Persona Series", 235, {236, 237, 238}, {0}},
};

static void install_collabnat_page(void);
static void install_collabnat_stats(void);
static CnSpriteDraw g_cn_draw;   /* the game's sprite helpers; the self test points them at stubs */
static CnSpriteSize g_cn_size;
static int g_cn_installed;       /* number of helpers replaced (4 = all) */

static const CnNation *cn_ext(int nation)
{
    size_t i;
    for (i = 0; i < sizeof g_cn_ext / sizeof g_cn_ext[0]; i++)
        if (g_cn_ext[i].nation == nation) return &g_cn_ext[i];
    return NULL;
}

/* the icon sheet (sheet id 8, getter 0x14027ffb0) has sprite s: the sprite routines do not bound the number, and the extra
 * nations' sprites exist only while the mod that appends them is on (GTSH at sheet +0x18, as cpubutton.c / markers.c) */
typedef uint8_t *(*CnSheetFn)(int id);
static CnSheetFn g_cn_sheet;
static int cn_sheet_has(int s)
{
    const uint8_t *sh = g_cn_sheet ? g_cn_sheet(8) : NULL;
    const uint8_t *gtsh = sh && *(const uint8_t *const *)(sh + 0x20) ? *(const uint8_t *const *)(sh + 0x18) : NULL;
    return s >= 0 && gtsh && memcmp(gtsh, "GTSH", 4) == 0 && s < (int)*(const uint32_t *)(gtsh + 0xC);
}

/* an extra nation's sprite when the sheet has it (7-10 too), else the retail table (none past it) */
static int cn_flag_sprite(int nation)
{
    const CnNation *e = nation >= 0 && nation <= CN_LAST_EXT ? cn_ext(nation) : NULL;
    if (e && cn_sheet_has(e->flag)) return e->flag;
    return nation >= 0 && nation < CN_FIRST_EXT ? g_cn_flag[nation] : -1;
}

static int cn_emblem_sprite(int nation, int variant)
{
    const CnNation *e = nation >= 0 && nation <= CN_LAST_EXT ? cn_ext(nation) : NULL;
    if (variant < 0 || variant > 2) return -1;
    if (e && cn_sheet_has(e->emblem[variant])) return e->emblem[variant];
    return nation >= 0 && nation < CN_FIRST_EXT ? g_cn_emblem[nation][variant] : -1;
}

static uint64_t cn_flag_draw(void *ctx, int nation, void *pos, const float *colour)
{
    float c[4];
    int s = cn_flag_sprite(nation);
    if (s < 0) return 0;
    memcpy(c, colour, sizeof c);   /* the game passes its own copy too */
    return g_cn_draw(ctx, s, pos, c);
}

static float *cn_flag_size(float *out, int nation)
{
    int s = cn_flag_sprite(nation);
    if (s < 0) { out[0] = out[1] = 0.0f; return out; }
    g_cn_size(out, s);
    return out;
}

static void cn_emblem_draw(void *ctx, int nation, int variant, void *pos, const float *colour)
{
    float c[4];
    int s = cn_emblem_sprite(nation, variant);
    if (s < 0) return;
    memcpy(c, colour, sizeof c);
    g_cn_draw(ctx, s, pos, c);
}

static float *cn_emblem_size(float *out, int nation, int variant)
{
    int s = cn_emblem_sprite(nation, variant);
    if (s < 0) { out[0] = out[1] = 0.0f; return out; }
    g_cn_size(out, s);
    return out;
}

/* the .rdata constants the four helpers build their tables from (rip-relative movdqa sources) */
static int cn_tables_ok(void)
{
    static const struct { uint64_t va; int32_t v[4]; } rd[] = {
        {0x1407f4de0, {52, 46, 47, 48}}, {0x1407f5100, {49, 50, 51, -1}}, {0x1407f4df0, {-1, -1, -1, 49}},
        {0x1407f4e00, {48, 47, 51, 50}}, {0x1407f4e90, {-1, -1, -1, 80}}, {0x1407f4e30, {68, 74, 81, 69}},
        {0x1407f4e60, {75, 82, 70, 76}}, {0x1407f4eb0, {83, 71, 77, 84}}, {0x1407f4e50, {72, 78, 85, 73}},
        {0x1407f5140, {79, -1, -1, -1}}, {0x1406b2ef0, {-1, -1, -1, -1}}, {0x1407f4e70, {-1, 83, 71, 77}},
        {0x1407f4ea0, {82, 70, 76, 81}}, {0x1407f4e40, {69, 75, 85, 73}}, {0x1407f4e80, {79, 84, 72, 78}}};
    size_t i;
    for (i = 0; i < sizeof rd / sizeof rd[0]; i++)
        if (memcmp(RVA(rd[i].va), rd[i].v, 16) != 0) return 0;
    return 1;
}

static void install_collabnat(void)
{
    static const uint8_t flag_draw[16] = {0x48, 0x83, 0xEC, 0x78, 0x66, 0x0F, 0x6F, 0x05, 0x14, 0x77, 0x57, 0x00,
                                          0x66, 0x0F, 0x6F, 0x0D};
    static const uint8_t emblem_draw[16] = {0x48, 0x8B, 0xC4, 0x48, 0x81, 0xEC, 0xF8, 0x00, 0x00, 0x00, 0x66, 0x0F,
                                            0x6F, 0x05, 0x5E, 0x77};
    static const uint8_t flag_size[16] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x60, 0x66, 0x0F, 0x6F, 0x05, 0x62, 0x68,
                                          0x57, 0x00, 0x48, 0x8B};
    static const uint8_t emblem_size[16] = {0x48, 0x8B, 0xC4, 0x53, 0x48, 0x81, 0xEC, 0xE0, 0x00, 0x00, 0x00, 0x66,
                                            0x0F, 0x6F, 0x05, 0x9D};
    if (!g_cn_sheet) g_cn_sheet = (CnSheetFn)RVA(0x14027ffb0);
    if (!g_cn_draw) g_cn_draw = (CnSpriteDraw)RVA(CN_SPRITE_DRAW);
    if (!g_cn_size) g_cn_size = (CnSpriteSize)RVA(CN_SPRITE_SIZE);
    if (!cn_tables_ok()) {
        elog("collab nations: flag / emblem tables differ from ver.1.7.2, NOT installed");
        return;
    }
    /* whole-function replacements: the trampolines hook() returns are never called (prologues are rip-relative) */
    g_cn_installed += hook("collab nations: flag draw", RVA(CN_FLAG_DRAW), flag_draw, 16, (void *)cn_flag_draw) != NULL;
    g_cn_installed += hook("collab nations: flag size", RVA(CN_FLAG_SIZE), flag_size, 16, (void *)cn_flag_size) != NULL;
    g_cn_installed += hook("collab nations: emblem draw", RVA(CN_EMBLEM_DRAW), emblem_draw, 16, (void *)cn_emblem_draw) != NULL;
    g_cn_installed += hook("collab nations: emblem size", RVA(CN_EMBLEM_SIZE), emblem_size, 16, (void *)cn_emblem_size) != NULL;
    elog("collab nations: %d of 4 flag / emblem helpers replaced, %d extra nation(s)", g_cn_installed,
         (int)(sizeof g_cn_ext / sizeof g_cn_ext[0]));
    install_collabnat_page();   /* needs N1: an extra nation's flag must not read past the tables */
    install_collabnat_stats();
}

/* ---- N2: the page ---- */
#define CN_SITE_COUNT   0x14037777f   /* mov dword [rbp-0x49],6 = the list's item count (after the init's load check) */
#define CN_RESERVE_IMM  0x140377877   /* imm32 of mov edx,6 at 0x140377876 */
#define CN_LEA_NATION   0x140378dfb   /* lea rbx, [0x140bcefd8] */
#define CN_LEA_CHR1     0x1403786e1   /* lea rcx, [0x140bceff0] */
#define CN_LEA_CHR2     0x140378992
#define CN_SITE_CONFIRM 0x14037826f
#define CN_SITE_CHR     0x1403786b4
#define CN_SITE_DETAIL  0x1403794be
#define CN_SITE_SIDE    0x14037a3cd
#define CN_MAX_ITEMS    16

typedef void *(*CnTextRow)(int table, int section, int row);     /* 0x140280150, NULL = no row */
typedef void *(*CnString)(int nation);                           /* 0x1402800d0: common.mbb section 4 (nation name) */
typedef void *(*CnString3)(int table, int section, int row);     /* 0x140280070 */
typedef int (*CnRows)(int table, int section);                   /* 0x1402800b0: rows in a section */

typedef struct CnNear { int32_t nation[CN_MAX_ITEMS]; int32_t chr[CN_MAX_ITEMS]; } CnNear;
static CnNear *g_cn_near;        /* within rel32 of the exe: the page's two leas point here */
static int g_cn_items[CN_MAX_ITEMS], g_cn_count = 6;   /* (cn_showcase reads the entry being tried, see cn_build_page) */
static int g_cn_page;            /* 1 = all N2 sites patched */
static CnTextRow g_cn_row;
static CnString g_cn_name;
static CnString3 g_cn_str3;
static CnRows g_cn_rows;

/* nationselect_cardlist (table 0x8B, section = page entry): the game loads it where the loader's file overrides are never
 * asked (10.6.166 log: "showcase rows 0" with the mod's block in its resources), so an extra nation's 4 showcase cards
 * come from g_cn_ext when the real table has no block at its entry. The table getters 0x140280150 (row) / 0x1402800b0
 * (rows) are replaced whole (the Super mod hooks the same two): same code for every other table and block. */
#define CN_TABLES     0x140ac5330   /* table registry, 0x78 per table id; +0 = the table object */
typedef void *(*CnCtlRow)(void *tbl, int section, int row);   /* 0x1402bb870 */
typedef int (*CnCtlRows)(void *tbl, int section);             /* 0x1402bba10 */
static CnCtlRow g_cn_ctl_row;
static CnCtlRows g_cn_ctl_rows;
static int g_cn_getters;          /* 1 = both getters replaced */

static void *cn_table(int table) { return *(void **)(RVA(CN_TABLES) + (int64_t)table * 0x78); }

/* the extra nation shown (or being tried) at page entry `section`, when the real table has no block there */
static const uint32_t *cn_showcase(int section)
{
    size_t e;
    if (section < 6 || section >= CN_MAX_ITEMS || g_cn_ctl_rows(cn_table(0x8B), section) > 0) return NULL;
    for (e = 0; e < sizeof g_cn_ext / sizeof g_cn_ext[0]; e++)
        if (g_cn_ext[e].nation == g_cn_items[section] && g_cn_ext[e].showcase[0]) return g_cn_ext[e].showcase;
    return NULL;
}

static void *cn_table_row(int table, int section, int row)
{
    const uint32_t *sc = table == 0x8B ? cn_showcase(section) : NULL;
    if (sc) return row >= 0 && row < 4 ? (void *)&sc[row] : NULL;
    return g_cn_ctl_row(cn_table(table), section, row);
}

static int cn_table_rows(int table, int section)
{
    if (table == 0x8B && cn_showcase(section)) return 4;
    return g_cn_ctl_rows(cn_table(table), section);
}

/* nation of page item i; -1 (no cursor) -> 0, as the game's idx+1 */
static int cn_nation_of(int i)
{
    if (i < 0) return 0;
    return i < g_cn_count ? g_cn_items[i] : i + 1;
}

/* the game has everything the page reads for nation n shown as item `item`; each check's result is logged when it changes
 * (10.6.166: 10.6.165 never listed Buddyfight in game and the log could not say why) */
static int cn_nation_ready(int n, int item)
{
    static int last[CN_LAST_EXT + 1];
    int desc = g_cn_row(0x8A, 0x10, n) != NULL, name = g_cn_name(n) != NULL, detail = g_cn_str3(0x8E, 5, n) != NULL;
    int rows = g_cn_rows(0x8B, item), show = rows > 0 && g_cn_row(0x8B, item, 0) != NULL;
    int key = 1 | desc << 1 | name << 2 | detail << 3 | show << 4 | (rows & 0xFF) << 5;
    if (n >= 0 && n <= CN_LAST_EXT && last[n] != key) {
        last[n] = key;
        elog("collab nations: nation %d as page entry %d: description %d, name %d, detail %d, showcase rows %d -> %s", n,
             item + 1, desc, name, detail, rows, desc && name && detail && show ? "listed" : "not listed");
    }
    return desc && name && detail && show;
}

/* the page's items: retail 1-6, then each ready extra nation; tables + the count in the init code follow */
static void cn_build_page(void)
{
    static const int32_t chr[6] = {0, 2, 4, 6, 8, 10};   /* = 0x140bceff0 */
    size_t e;
    int i, n = 0;
    DWORD old;
    for (i = 0; i < 6; i++) g_cn_items[n++] = i + 1;
    for (e = 0; e < sizeof g_cn_ext / sizeof g_cn_ext[0] && n < CN_MAX_ITEMS; e++) {
        g_cn_items[n] = g_cn_ext[e].nation;            /* tried at entry n: its showcase fallback answers for it */
        if (cn_nation_ready(g_cn_ext[e].nation, n)) n++;
    }
    if (n < CN_MAX_ITEMS) g_cn_items[n] = 0;
    for (i = 0; i < CN_MAX_ITEMS; i++) {
        g_cn_near->nation[i] = i < n ? g_cn_items[i] : 0;
        g_cn_near->chr[i] = i < 6 ? chr[i] : -1;          /* nation_chr has the six D portraits only */
    }
    if (n != g_cn_count) elog("collab nations: nation page has %d entries", n);
    g_cn_count = n;
    if (*(int32_t *)RVA(CN_RESERVE_IMM) == n) return;
    if (!VirtualProtect(RVA(CN_RESERVE_IMM), 4, PAGE_EXECUTE_READWRITE, &old)) return;
    *(int32_t *)RVA(CN_RESERVE_IMM) = n;            /* reserve(page+0x45d8, n): runs later in the same init call */
    VirtualProtect(RVA(CN_RESERVE_IMM), 4, old, &old);
    FlushInstructionCache(GetCurrentProcess(), RVA(CN_RESERVE_IMM), 4);
}

/* the page's item count, at the moment the init sets it (its tables are loaded by then: 10.6.165 built the list at the
 * init's entry, which the game calls every frame until the load check passes, so the rows were never there yet) */
static void cn_count_cb(Regs *r)        /* mov dword [rbp-0x49],6; lea rcx,[rbp-0x79]; mov [rbp-0x29],r12 */
{
    GUARDED("collab nations: nation page", cn_build_page());
    *(int32_t *)(r->rbp - 0x49) = g_cn_count;
    r->rcx = r->rbp - 0x79;
    *(uint64_t *)(r->rbp - 0x29) = r->r12;
    r->resume = (uint64_t)RVA(CN_SITE_COUNT + 15);
}

/* the stolen bytes are done here (with the nation) and the game resumes after them */
static void cn_confirm_cb(Regs *r)      /* mov rdx,[rbx+0xe8]; lea r9,[rbx+0x368]; inc eax */
{
    r->rdx = *(uint64_t *)(r->rbx + 0xE8);
    r->r9 = r->rbx + 0x368;
    r->rax = (uint32_t)cn_nation_of((int32_t)r->rax);
    r->resume = (uint64_t)RVA(CN_SITE_CONFIRM + 16);
}
static void cn_chr_cb(Regs *r)          /* lea r8d,[rbx+1]; mov edx,0x10; mov ecx,0x8a */
{
    r->r8 = (uint32_t)cn_nation_of((int32_t)r->rbx);
    r->rdx = 0x10; r->rcx = 0x8A;
    r->resume = (uint64_t)RVA(CN_SITE_CHR + 14);
}
static void cn_detail_cb(Regs *r)       /* lea r14d,[rax+1]; mov edx,0x10; mov r8d,r14d; mov ecx,0x8a */
{
    r->r14 = r->r8 = (uint32_t)cn_nation_of((int32_t)r->rax);
    r->rdx = 0x10; r->rcx = 0x8A;
    r->resume = (uint64_t)RVA(CN_SITE_DETAIL + 17);
}
static void cn_side_cb(Regs *r)         /* inc r8d; mov edx,0x10; mov ecx,0x8a; call 0x140280150 (done here) */
{
    int n = cn_nation_of((int32_t)r->r8);
    r->r8 = (uint32_t)n; r->rdx = 0x10; r->rcx = 0x8A;
    r->rax = (uint64_t)g_cn_row(0x8A, 0x10, n);
    r->resume = (uint64_t)RVA(CN_SITE_SIDE + 18);
}

/* a page of memory within rel32 of the exe (below it) */
static void *cn_alloc_near(void)
{
    uintptr_t a = ((uintptr_t)g_base & ~(uintptr_t)0xFFFF) - 0x10000;
    for (; a > (uintptr_t)g_base - 0x70000000ull; a -= 0x10000) {
        void *p = VirtualAlloc((void *)a, 0x1000, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
        if (p) return p;
    }
    return NULL;
}

static int cn_lea_point(uint64_t site, const uint8_t op[3], uint64_t old_target, void *target)
{
    uint8_t *p = RVA(site);
    int64_t d = (int64_t)((uint8_t *)target - (p + 7));
    int32_t rel;
    DWORD old;
    memcpy(&rel, p + 3, 4);
    if (memcmp(p, op, 3) != 0 || p + 7 + rel != RVA(old_target) || d != (int32_t)d) return 0;
    rel = (int32_t)d;
    if (!VirtualProtect(p, 7, PAGE_EXECUTE_READWRITE, &old)) return 0;
    memcpy(p + 3, &rel, 4);
    VirtualProtect(p, 7, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, 7);
    return 1;
}

static void install_collabnat_page(void)
{
    static const uint8_t count[15] = {0xC7, 0x45, 0xB7, 0x06, 0x00, 0x00, 0x00,    /* mov dword [rbp-0x49],6 */
                                      0x48, 0x8D, 0x4D, 0x87,                         /* lea rcx,[rbp-0x79] */
                                      0x4C, 0x89, 0x65, 0xD7};                        /* mov [rbp-0x29],r12 */
    static const uint8_t reserve[5] = {0xBA, 0x06, 0x00, 0x00, 0x00};
    static const uint8_t confirm[16] = {0x48, 0x8B, 0x93, 0xE8, 0x00, 0x00, 0x00, 0x4C, 0x8D, 0x8B, 0x68, 0x03, 0x00, 0x00,
                                        0xFF, 0xC0};
    static const uint8_t chr[14] = {0x44, 0x8D, 0x43, 0x01, 0xBA, 0x10, 0x00, 0x00, 0x00, 0xB9, 0x8A, 0x00, 0x00, 0x00};
    static const uint8_t detail[17] = {0x44, 0x8D, 0x70, 0x01, 0xBA, 0x10, 0x00, 0x00, 0x00, 0x45, 0x8B, 0xC6, 0xB9, 0x8A,
                                       0x00, 0x00, 0x00};
    static const uint8_t side[18] = {0x41, 0xFF, 0xC0, 0xBA, 0x10, 0x00, 0x00, 0x00, 0xB9, 0x8A, 0x00, 0x00, 0x00, 0xE8,
                                     0x71, 0x5D, 0xF0, 0xFF};    /* call 0x140280150 */
    static const uint8_t lea_rbx[3] = {0x48, 0x8D, 0x1D}, lea_rcx[3] = {0x48, 0x8D, 0x0D};
    static const int32_t nations[6] = {1, 2, 3, 4, 5, 6}, chrs[6] = {0, 2, 4, 6, 8, 10};
    int ok;
    static const uint8_t getter_row[16] = {0x48, 0x63, 0xC1, 0x48, 0x6B, 0xC8, 0x78, 0x48, 0x8D, 0x05, 0xD2, 0x51, 0x84, 0x00,
                                           0x48, 0x8B};     /* movsxd rax,ecx; imul rcx,rax,0x78; lea rax,[0x140ac5330]; mov rcx,.. */
    static const uint8_t getter_rows[16] = {0x48, 0x63, 0xC1, 0x48, 0x6B, 0xC8, 0x78, 0x48, 0x8D, 0x05, 0x72, 0x52, 0x84, 0x00,
                                            0x48, 0x8B};
    if (!g_cn_ctl_row) g_cn_ctl_row = (CnCtlRow)RVA(0x1402bb870);
    if (!g_cn_ctl_rows) g_cn_ctl_rows = (CnCtlRows)RVA(0x1402bba10);
    if (!g_cn_row) g_cn_row = (CnTextRow)RVA(0x140280150);
    if (!g_cn_name) g_cn_name = (CnString)RVA(0x1402800d0);
    if (!g_cn_str3) g_cn_str3 = (CnString3)RVA(0x140280070);
    if (!g_cn_rows) g_cn_rows = (CnRows)RVA(0x1402800b0);
    ok = memcmp(RVA(CN_SITE_COUNT), count, 15) == 0 && memcmp(RVA(CN_RESERVE_IMM - 1), reserve, 5) == 0 &&
         memcmp(RVA(CN_SITE_CONFIRM), confirm, 16) == 0 && memcmp(RVA(CN_SITE_CHR), chr, 14) == 0 &&
         memcmp(RVA(CN_SITE_DETAIL), detail, 17) == 0 && memcmp(RVA(CN_SITE_SIDE), side, 18) == 0 &&
         memcmp(RVA(0x140bcefd8), nations, 24) == 0 && memcmp(RVA(0x140bceff0), chrs, 24) == 0 &&
         g_cn_installed == 4;
    if (!ok || !(g_cn_near = (CnNear *)cn_alloc_near())) {
        elog("collab nations: nation page bytes differ%s, page NOT patched (retail six)", ok ? " / no memory" : "");
        return;
    }
    memcpy(g_cn_near->nation, nations, sizeof nations);
    memcpy(g_cn_near->chr, chrs, sizeof chrs);
    ok = cn_lea_point(CN_LEA_NATION, lea_rbx, 0x140bcefd8, g_cn_near->nation) &&
         cn_lea_point(CN_LEA_CHR1, lea_rcx, 0x140bceff0, g_cn_near->chr) &&
         cn_lea_point(CN_LEA_CHR2, lea_rcx, 0x140bceff0, g_cn_near->chr);
    ok = ok && mid_hook("collab nations: confirm", RVA(CN_SITE_CONFIRM), confirm, 16, cn_confirm_cb);
    ok = ok && mid_hook("collab nations: portrait text", RVA(CN_SITE_CHR), chr, 14, cn_chr_cb);
    ok = ok && mid_hook("collab nations: detail", RVA(CN_SITE_DETAIL), detail, 17, cn_detail_cb);
    ok = ok && mid_hook("collab nations: side text", RVA(CN_SITE_SIDE), side, 18, cn_side_cb);
    ok = ok && mid_hook("collab nations: item count", RVA(CN_SITE_COUNT), count, 15, cn_count_cb);
    /* whole-function replacements (the 23-byte getters hold a rip-relative lea: trampolines unused) */
    g_cn_getters = ok && hook("collab nations: table row", RVA(0x140280150), getter_row, 16, (void *)cn_table_row) != NULL &&
                   hook("collab nations: table rows", RVA(0x1402800b0), getter_rows, 16, (void *)cn_table_rows) != NULL;
    ok = ok && g_cn_getters;
    g_cn_page = ok;
    elog("collab nations: nation page %s", ok ? "patched (retail six until an extra nation has its rows)"
                                                     : "PARTLY patched - see the lines above");
}

/* ---- N3: win statistics ---- */
#define CN_WIN_STATS 0x140041300
typedef void *(*CnSave)(void);              /* 0x1402d1180 */
typedef void (*CnStatBump)(void *save, int id);   /* 0x1402cc9b0 */
static CnSave g_cn_save;
static CnStatBump g_cn_bump;
static int g_cn_stats;

static void cn_win_stats(int nation)
{
    if ((nation >= 0 && nation <= 6) || (nation >= 11 && nation <= 15)) {
        g_cn_bump(g_cn_save(), nation + 5);
        g_cn_bump(g_cn_save(), nation + 13);
    }
}

static void install_collabnat_stats(void)
{
    static const uint8_t win[16] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0xD9, 0xE8, 0x73, 0xFE, 0x28, 0x00, 0x8D,
                                    0x53, 0x05};   /* push rbx; sub rsp,0x20; mov ebx,ecx; call 0x1402d1180; lea edx,[rbx+5] */
    static const uint8_t tail[11] = {0x48, 0x8B, 0xC8, 0xE8, 0x98, 0xB6, 0x28, 0x00, 0xE8, 0x63, 0xFE};   /* +0x10 */
    if (!g_cn_save) g_cn_save = (CnSave)RVA(0x1402d1180);
    if (!g_cn_bump) g_cn_bump = (CnStatBump)RVA(0x1402cc9b0);
    if (memcmp(RVA(CN_WIN_STATS + 0x10), tail, sizeof tail) != 0) {
        elog("collab nations: win statistics bytes differ, NOT guarded");
        return;
    }
    g_cn_stats = hook("collab nations: win statistics", RVA(CN_WIN_STATS), win, 16, (void *)cn_win_stats) != NULL;
}

/* self test stubs: record the sprite asked for; a fake icon sheet with t_cn_sprites sprites */
static int t_cn_sprites = 203;
static uint8_t t_cn_gtsh[16], *t_cn_sheet_obj[8];
static uint8_t *t_cn_sheet(int id)
{
    (void)id;
    memcpy(t_cn_gtsh, "GTSH", 4);
    *(uint32_t *)(t_cn_gtsh + 0xC) = (uint32_t)t_cn_sprites;
    t_cn_sheet_obj[3] = t_cn_gtsh;                  /* +0x18 */
    t_cn_sheet_obj[4] = t_cn_gtsh;                  /* +0x20 (records: only tested for non-NULL) */
    return (uint8_t *)t_cn_sheet_obj;
}
static int t_cn_last;
static uint64_t t_cn_draw(void *ctx, int sprite, void *pos, const float *colour)
{
    (void)ctx; (void)pos; (void)colour;
    t_cn_last = sprite;
    return 1;
}
static float *t_cn_size(float *out, int sprite)
{
    out[0] = (float)sprite; out[1] = 1.0f;
    return out;
}

/* page stubs: which nations "have their rows" */
static int t_cn_ready19;
static void *t_cn_row(int table, int section, int row)
{
    static int dummy;
    if (table == 0x8A) return (row >= 1 && row <= 6) || (row == 19 && t_cn_ready19) ? &dummy : NULL;
    if (table == 0x8B) return section < 6 || (section == 6 && t_cn_ready19) ? &dummy : NULL;
    return NULL;
}
static void *t_cn_name(int nation) { static int s; return nation <= 6 || (nation == 19 && t_cn_ready19) ? &s : NULL; }
static void *t_cn_str3(int table, int section, int row) { (void)table; (void)section; return t_cn_name(row); }
static int t_cn_rows(int table, int section) { return t_cn_row(table, section, 0) ? 4 : 0; }

static int32_t cn_lea_target_ok(uint64_t site, const void *target)
{
    int32_t rel;
    memcpy(&rel, RVA(site) + 3, 4);
    return RVA(site) + 7 + rel == (const uint8_t *)target;
}

/* stubs for the game's table code: the real nationselect_cardlist has blocks 0-5 with 4 rows each */
static uint32_t t_cn_real_rows[4] = {1001, 1002, 1003, 1004};
static void *t_cn_ctl_row(void *tbl, int section, int row) { (void)tbl; return section < 6 && row < 4 ? &t_cn_real_rows[row] : NULL; }
static int t_cn_ctl_rows(void *tbl, int section) { (void)tbl; return section >= 0 && section < 6 ? 4 : 0; }

static void self_test_collabnat_getters(void)
{
    static const uint32_t t_sc[4] = {11011, 11012, 11019, 11022};
    CnCtlRow cr = g_cn_ctl_row; CnCtlRows cs = g_cn_ctl_rows;
    CnNation *bf = (CnNation *)cn_ext(19);
    uint32_t keep[4];
    int items6 = g_cn_items[6];
    const uint32_t *p;
    CHECK(g_cn_getters, "collab nations: table getters 0x140280150 / 0x1402800b0 replaced");
    if (!g_cn_getters || !bf) return;
    memcpy(keep, bf->showcase, sizeof keep);
    memcpy(bf->showcase, t_sc, sizeof t_sc);       /* whether or not this build has Buddyfight's cards */
    g_cn_ctl_row = t_cn_ctl_row; g_cn_ctl_rows = t_cn_ctl_rows;
    g_cn_items[6] = 19;
    p = (const uint32_t *)((CnTextRow)RVA(0x140280150))(0x8B, 6, 2);
    CHECK(((CnRows)RVA(0x1402800b0))(0x8B, 6) == 4 && p && *p == 11019 && !((CnTextRow)RVA(0x140280150))(0x8B, 6, 4),
          "collab nations: no real block at entry 7 -> Buddyfight's 4 showcase cards (DZ-TB01/009 third)");
    p = (const uint32_t *)((CnTextRow)RVA(0x140280150))(0x8B, 2, 1);
    CHECK(p == &t_cn_real_rows[1] && ((CnRows)RVA(0x1402800b0))(0x8B, 2) == 4 && ((CnRows)RVA(0x1402800b0))(0x8A, 6) == 0,
          "collab nations: real blocks and other tables go to the game's code");
    g_cn_items[6] = 7;
    CHECK(((CnRows)RVA(0x1402800b0))(0x8B, 6) == 0 && !((CnTextRow)RVA(0x140280150))(0x8B, 6, 0),
          "collab nations: BanG Dream (no cards yet) at entry 7 -> no showcase block, so never listed");
    g_cn_items[6] = 0;
    CHECK(((CnRows)RVA(0x1402800b0))(0x8B, 6) == 0, "collab nations: entry 7 not an extra nation -> no showcase block");
    g_cn_items[6] = items6; g_cn_ctl_row = cr; g_cn_ctl_rows = cs;
    memcpy(bf->showcase, keep, sizeof keep);
}

static void self_test_collabnat_page(void)
{
    CnTextRow row = g_cn_row; CnString name = g_cn_name; CnString3 str3 = g_cn_str3; CnRows rows = g_cn_rows;
    Regs r;
    uint64_t fake_page[0x40] = {0};
    CHECK(g_cn_page, "collab nations: nation page patched (count, reserve, 3 table leas, 4 cursor sites)");
    if (!g_cn_page) return;
    CHECK(cn_lea_target_ok(CN_LEA_NATION, g_cn_near->nation) && cn_lea_target_ok(CN_LEA_CHR1, g_cn_near->chr) &&
          cn_lea_target_ok(CN_LEA_CHR2, g_cn_near->chr), "collab nations: the page's table leas reach our near tables");
    g_cn_row = t_cn_row; g_cn_name = t_cn_name; g_cn_str3 = t_cn_str3; g_cn_rows = t_cn_rows;
    t_cn_ready19 = 0;
    cn_build_page();
    CHECK(g_cn_count == 6 && *(int32_t *)RVA(CN_RESERVE_IMM) == 6 &&
          memcmp(g_cn_near->nation, RVA(0x140bcefd8), 24) == 0 && memcmp(g_cn_near->chr, RVA(0x140bceff0), 24) == 0,
          "collab nations: Buddyfight without its text rows -> the retail six, retail tables");
    t_cn_ready19 = 1;
    cn_build_page();
    CHECK(g_cn_count == 7 && g_cn_items[6] == 19 && g_cn_near->nation[6] == 19 && g_cn_near->chr[6] == -1 &&
          *(int32_t *)RVA(CN_RESERVE_IMM) == 7,
          "collab nations: with its rows Buddyfight is entry 7 (no portrait), reserve 7 in the init code");
    {   /* the count site: the init's stack config gets 7, the two other stolen instructions are done, resume after them */
        uint8_t frame[0x100];
        memset(&r, 0, sizeof r); memset(frame, 0, sizeof frame);
        r.rbp = (uint64_t)(frame + 0x80); r.r12 = 0x55;
        cn_count_cb(&r);
        CHECK(*(int32_t *)(frame + 0x80 - 0x49) == 7 && r.rcx == (uint64_t)(frame + 0x80 - 0x79) &&
              *(uint64_t *)(frame + 0x80 - 0x29) == 0x55 && r.resume == (uint64_t)RVA(0x14037778e),
              "collab nations: item count site -> 7 entries when the page's rows are loaded");
    }
    memset(&r, 0, sizeof r);
    r.rbx = (uint64_t)fake_page; fake_page[0xE8 / 8] = 0x1234; r.rax = 6;
    cn_confirm_cb(&r);
    CHECK(r.rax == 19 && r.rdx == 0x1234 && r.r9 == (uint64_t)fake_page + 0x368 && r.resume == (uint64_t)RVA(0x14037827f),
          "collab nations: confirm on entry 7 -> nation 19 to the deck editor");
    r.rax = 0xFFFFFFFF; cn_confirm_cb(&r);
    CHECK(r.rax == 0, "collab nations: confirm without a cursor -> 0 (as the game's -1 + 1)");
    r.rax = 2; cn_confirm_cb(&r);
    CHECK(r.rax == 3, "collab nations: entry 3 -> nation 3 (retail order kept)");
    memset(&r, 0, sizeof r); r.rbx = 6; cn_chr_cb(&r);
    CHECK(r.r8 == 19 && r.rdx == 0x10 && r.rcx == 0x8A && r.rbx == 6 && r.resume == (uint64_t)RVA(0x1403786c2),
          "collab nations: portrait text row = nation 19, item index kept for the portrait table");
    memset(&r, 0, sizeof r); r.rax = 6; cn_detail_cb(&r);
    CHECK(r.r14 == 19 && r.r8 == 19 && r.rcx == 0x8A && r.resume == (uint64_t)RVA(0x1403794cf),
          "collab nations: detail panel nation (flag / emblem / name) = 19");
    memset(&r, 0, sizeof r); r.r8 = 6; cn_side_cb(&r);
    CHECK(r.r8 == 19 && r.rax != 0 && r.resume == (uint64_t)RVA(0x14037a3df), "collab nations: side text row 0x8A/0x10/19");
    t_cn_ready19 = 0;
    cn_build_page();   /* back to the retail six */
    g_cn_row = row; g_cn_name = name; g_cn_str3 = str3; g_cn_rows = rows;
}

static int t_cn_bumps[64], t_cn_save_obj;
static void *t_cn_save(void) { return &t_cn_save_obj; }
static void t_cn_bump(void *save, int id) { if (save == &t_cn_save_obj && id >= 0 && id < 64) t_cn_bumps[id]++; }

static void self_test_collabnat_stats(void)
{
    typedef void (*WinStats)(int);
    CnSave sv = g_cn_save; CnStatBump bp = g_cn_bump;
    int i, others = 0;
    CHECK(g_cn_stats, "collab nations: win statistics 0x140041300 replaced");
    if (!g_cn_stats) return;
    g_cn_save = t_cn_save; g_cn_bump = t_cn_bump;
    memset(t_cn_bumps, 0, sizeof t_cn_bumps);
    ((WinStats)RVA(CN_WIN_STATS))(3);
    CHECK(t_cn_bumps[8] == 1 && t_cn_bumps[16] == 1, "collab nations: a nation-3 win counts stats 8 and 16 (as retail)");
    ((WinStats)RVA(CN_WIN_STATS))(13);
    CHECK(t_cn_bumps[18] == 1 && t_cn_bumps[26] == 1, "collab nations: nation 13 (V) counts as retail");
    memset(t_cn_bumps, 0, sizeof t_cn_bumps);
    ((WinStats)RVA(CN_WIN_STATS))(19);
    ((WinStats)RVA(CN_WIN_STATS))(8);
    for (i = 0; i < 64; i++) others += t_cn_bumps[i];
    CHECK(others == 0, "collab nations: nation 19 / 8 wins count nothing (were stats 24/32 and 13/21)");
    g_cn_save = sv; g_cn_bump = bp;
}

static void self_test_collabnat(void)
{
    typedef uint64_t (*FlagDraw)(void *, int, void *, const float *);
    typedef float *(*FlagSize)(float *, int);
    typedef void (*EmblemDraw)(void *, int, int, void *, const float *);
    typedef float *(*EmblemSize)(float *, int, int);
    CnSpriteDraw d = g_cn_draw;
    CnSpriteSize s = g_cn_size;
    CnSheetFn sheet = g_cn_sheet;
    float colour[4] = {1, 1, 1, 1}, sz[2], pos[2] = {0, 0};
    int n, v, ok = 1;
    elog("v10.6.165 collab nations:");
    CHECK(g_cn_installed == 4, "collab nations: all 4 flag / emblem helpers replaced");
    CHECK(cn_tables_ok(), "collab nations: retail .rdata tables = our copy");
    if (g_cn_installed != 4) return;
    g_cn_draw = t_cn_draw; g_cn_size = t_cn_size; g_cn_sheet = t_cn_sheet; t_cn_sprites = 203;
    for (n = 0; n < 16; n++) {   /* nations 0-15: the retail table through the game's own entry points */
        t_cn_last = -2;
        ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, n, pos, colour);
        ok &= t_cn_last == (g_cn_flag[n] < 0 ? -2 : g_cn_flag[n]);
        ((FlagSize)RVA(CN_FLAG_SIZE))(sz, n);
        ok &= sz[0] == (g_cn_flag[n] < 0 ? 0.0f : (float)g_cn_flag[n]);
        for (v = 0; v < 3; v++) {
            t_cn_last = -2;
            ((EmblemDraw)RVA(CN_EMBLEM_DRAW))(NULL, n, v, pos, colour);
            ok &= t_cn_last == (g_cn_emblem[n][v] < 0 ? -2 : g_cn_emblem[n][v]);
            ((EmblemSize)RVA(CN_EMBLEM_SIZE))(sz, n, v);
            ok &= sz[0] == (g_cn_emblem[n][v] < 0 ? 0.0f : (float)g_cn_emblem[n][v]);
        }
    }
    CHECK(ok, "collab nations: nations 0-15 draw / size the retail sprites (D flags 46-52, emblems 68-85)");
    t_cn_last = -2;
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 19, pos, colour);
    v = t_cn_last;
    ((EmblemDraw)RVA(CN_EMBLEM_DRAW))(NULL, 19, 0, pos, colour);
    ((EmblemSize)RVA(CN_EMBLEM_SIZE))(sz, 19, 2);
    CHECK(v == 199 && t_cn_last == 200 && sz[0] == 202.0f,
          "collab nations: Buddyfight (19) draws flag 199, emblems 200-202 (was: past the 16-entry table)");
    t_cn_last = -2;
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 16, pos, colour);
    ((FlagSize)RVA(CN_FLAG_SIZE))(sz, 7);
    CHECK(t_cn_last == -2 && sz[0] == 0.0f && sz[1] == 0.0f,
          "collab nations: sheet with Buddyfight only: nations 16 / 7 draw nothing, size 0 (7 = retail -1)");
    t_cn_sprites = 239;                            /* the sheet with every collab nation's art */
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 7, pos, colour);
    v = t_cn_last;
    ((EmblemSize)RVA(CN_EMBLEM_SIZE))(sz, 21, 2);
    ((EmblemDraw)RVA(CN_EMBLEM_DRAW))(NULL, 16, 0, pos, colour);
    CHECK(v == 203 && sz[0] == 238.0f && t_cn_last == 220,
          "collab nations: full sheet: BanG Dream (7) flag 203, Persona (21) emblem v2 238, Touken Ranbu (16) emblem 220");
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 22, pos, colour);
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 1, pos, colour);
    CHECK(t_cn_last == 46, "collab nations: full sheet: nation 1 still retail, 22 (no row) draws nothing");
    t_cn_sprites = 203;
    t_cn_sprites = 199; t_cn_last = -2;            /* the retail sheet: the Buddyfight mod is off */
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 19, pos, colour);
    ((EmblemDraw)RVA(CN_EMBLEM_DRAW))(NULL, 19, 1, pos, colour);
    ((FlagSize)RVA(CN_FLAG_SIZE))(sz, 19);
    v = t_cn_last;
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 1, pos, colour);
    CHECK(v == -2 && sz[0] == 0.0f && t_cn_last == 46,
          "collab nations: sheet without sprites 199-202 (mod off): nation 19 draws nothing, nation 1 as retail");
    t_cn_sprites = 203;
    t_cn_last = -2;
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, 200, pos, colour);
    ((FlagDraw)RVA(CN_FLAG_DRAW))(NULL, -5, pos, colour);
    ((EmblemDraw)RVA(CN_EMBLEM_DRAW))(NULL, 1, 3, pos, colour);
    ((EmblemSize)RVA(CN_EMBLEM_SIZE))(sz, 1, 7);
    CHECK(t_cn_last == -2 && sz[0] == 0.0f, "collab nations: nation 200 / -5 / emblem variant 3+ draw nothing");
    CHECK(cn_ext(19) && wcscmp(cn_ext(19)->name, L"Buddyfight") == 0 && cn_ext(7) && !cn_ext(7)->showcase[0] &&
          sizeof g_cn_ext / sizeof g_cn_ext[0] == 10 && 6 + 10 <= CN_MAX_ITEMS && !cn_ext(11),
          "collab nations: extra table = 7-10 + 16-21 (fits the 16-entry page), BanG Dream has no showcase cards yet");
    g_cn_draw = d; g_cn_size = s; g_cn_sheet = sheet;
    self_test_collabnat_page();
    self_test_collabnat_getters();
    self_test_collabnat_stats();
}
