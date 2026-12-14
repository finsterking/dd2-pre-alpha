/* cardfilter.c (ours, 2026-11-30, user: "token rembu isnt in here"): Cray Elemental (clan 1) and Touken Ranbu (clan 27)
 * buttons in the card filter's Clan section, after Neo Nectar.
 * #included after deckplus.c (his near layout g_dp_near, dp_near_data, dp_call_redirect) and collabnat.c (g_cn_sheet,
 * CnSheetFn). install_cardfilter() runs after install_deckplus(). Read in the exe (notes/handoffs/
 * handoff-card-filter-ui-20261130.md):
 *   - section 8 (Clan) = category 11, 3 x 8 cells, 24 entries; entry -> clan bit through the int[24] 0x1407B71B0 (clans
 *     2..25), read only by tile_bit 0x1401D8460 case 10 (disp32 at 0x1401D8520) and FilterMenu copy-out (0x1401D88D4).
 *     Ours: a near int[26] {2..25, 1, 27}; his near layout's section 8 -> 3 x 9 cells, 26 entries.
 *   - the cell picture: call 0x1401D6603 -> 0x14027C8A0 (clan sprite on sheet 9 from a 26-entry stack array: clan 26+
 *     = garbage) -> 0x14027F8B0 (ctx, sprite, pos, colour*: draws a sprite of sheet 9 = ui/common/icon/icon_language).
 *     Ours: clans 0..25 = the game's; clan 27 = our Touken Ranbu clan logo through 0x14027F8B0 (2026-11-30, user: "make it
 *     match the other"): the add-on appends it to every language copy of sheet 9 after the author's grade icon sets
 *     (addon_install.clan_logo_step), so its number is not fixed: the first single-part 246 x 48 sprite past the game's
 *     194 (= the clan logos' size; grade icons are two parts). No such sprite = nothing drawn.
 *   - the card test (filter_check case 11, 0x1401CE90A) is `bt [mask +0x60], card clan`: any clan < 64 works as it is.
 *   - the deck editor's "filter changed" compare 0x140365F90 walks filter.mbb section 8 (the 24 clans) for category 11,
 *     so a click on clan 1 / 27 alone would not rebuild the list: mid hook 0x14036621C compares the two masks whole.
 * Any byte that differs leaves the feature off (logged; the self test fails). */

#define CFL_N          26
#define CFL_TOUKEN     27
#define CFL_TABLE      0x1407b71b0ull
#define CFL_CLAN_DRAW  0x14027c8a0ull
#define CFL_SHEET_DRAW 0x14027f8b0ull   /* sheet 9 sprite draw, called by CFL_CLAN_DRAW at 0x14027C91B */
#define CFL_SHEET      9
#define CFL_GAME_SPRITES 194            /* sheet 9 unmodded (atlas.GRADE_FIRST_SPRITE) */
#define CFL_ED_A       0xc978           /* deck editor: its filter, and the copy it compares against */
#define CFL_ED_B       0xcaf8
#define CFL_CLAN_MASK  0x60             /* filter + 8 + 8 * 11 */

typedef uint64_t (*CflClanDrawFn)(void *ctx, int clan, void *pos, const float *colour);
typedef int (*CflTileBitFn)(uint8_t *menu, int cat, int entry);
static const int32_t g_cfl_clans[CFL_N] = {2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23,
                                           24, 25, 1, CFL_TOUKEN};
static int32_t *g_cfl_table;            /* near copy of g_cfl_clans */
static int g_cfl_on;
static CflClanDrawFn cfl_game_draw, cfl_sheet_draw;   /* the self test points these and cfl_sheet at stubs */
static CnSheetFn cfl_sheet;

/* the Touken Ranbu logo's sprite in a sheet's GTSH (the raw block: size +4, sprites +0xC, records of 12 bytes from +24
 * {parts, part offset, pivot}, part = {page, rect, x, y, u16 w, u16 h}), -1 = none */
static int cfl_logo_in(const uint8_t *gtsh)
{
    uint32_t size, ns, s;
    if (!gtsh || memcmp(gtsh, "GTSH", 4) != 0) return -1;
    size = *(const uint32_t *)(gtsh + 4);
    ns = *(const uint32_t *)(gtsh + 0xC);
    if (size < 24 || ns > (size - 24) / 12) return -1;
    for (s = CFL_GAME_SPRITES; s < ns; s++) {
        const uint8_t *rec = gtsh + 24 + 12 * s;
        uint32_t off = *(const uint32_t *)(rec + 4);
        if (*(const uint32_t *)rec == 1 && off <= size - 16 &&
            *(const uint16_t *)(gtsh + off + 12) == 246 && *(const uint16_t *)(gtsh + off + 14) == 48) return (int)s;
    }
    return -1;
}

static int cfl_touken_sprite(void)
{
    const uint8_t *sh = cfl_sheet ? cfl_sheet(CFL_SHEET) : NULL;   /* GTSH at sheet +0x18 once +0x20 is set (cn_sheet_has) */
    return sh && *(const uint8_t *const *)(sh + 0x20) ? cfl_logo_in(*(const uint8_t *const *)(sh + 0x18)) : -1;
}

static uint64_t cfl_clan_draw(void *ctx, int clan, void *pos, const float *colour)
{
    float c[4];
    int s;
    if (clan >= 0 && clan <= 25) return cfl_game_draw(ctx, clan, pos, colour);
    if (clan != CFL_TOUKEN || (s = cfl_touken_sprite()) < 0) return 0;
    memcpy(c, colour, sizeof c);   /* the game's clan draw passes its own copy too */
    return cfl_sheet_draw(ctx, s, pos, c);
}

/* 0x14036621C (case 11 of the editor's compare, r13 = editor): changed = the clan masks differ */
static void cfl_compare_cb(Regs *r)
{
    const uint8_t *ed = (const uint8_t *)r->r13;
    uint64_t a = *(const uint64_t *)(ed + CFL_ED_A + CFL_CLAN_MASK), b = *(const uint64_t *)(ed + CFL_ED_B + CFL_CLAN_MASK);
    r->resume = (uint64_t)RVA(a != b ? 0x1403662ddull : 0x140366288ull);    /* mov al, 1 (changed) / next category */
}

/* 2026-12-01 (tester crash after a fight with a Touken Ranbu deck, WER VGDD2.exe+0x3b769c): sheet_sprite_draw
   0x1403B7630 (ctx, 1, sheet, sprite, ...) only skips sprite -1; records at sheet+0x20, GTSH at sheet+0x18 with the
   sprite count at +0xC (mpbadge.c / navpic.c: "no bound"). A number past the sheet read past its records. Now any
   number the sheet does not have returns the way -1 does (the je at the entry goes to a plain ret).
   Same day (the patch moved the crash to +0x3b8234): the other routines that index the records got the same bound:
   sprite size 0x1403B81E0 (sheet, sprite, rect*) -> empty rect; part count 0x1403B82D0 -> 0; part pointer 0x1403B82B0
   (sheet, sprite, part) -> sprite 0's. The first 32 refusals are logged with the caller, so a missing picture can be
   traced to its screen. */
#define CFL_SPR_DRAW 0x1403b7630ull
#define CFL_SPR_RET  0x1403b7cb4ull     /* a plain ret (the draw's -1 exit) */
static uint8_t *g_cfl_spr_cont;
static int g_cfl_bad_logged;
static int cfl_bad_sprite(const char *what, const Regs *r, const uint8_t *sh, int32_t s)
{
    const uint8_t *g = sh && *(const uint8_t *const *)(sh + 0x20) ? *(const uint8_t *const *)(sh + 0x18) : NULL;
    int bad = s < 0 || (g && memcmp(g, "GTSH", 4) == 0 && (uint32_t)s >= *(const uint32_t *)(g + 0xC));
    if (bad && s != -1 && g_cfl_bad_logged < 32) {
        g_cfl_bad_logged++;
        elog("sprite bound: %s refused sprite %d (sheet has %u), called from exe+0x%llx", what, s,
             g ? *(const uint32_t *)(g + 0xC) : 0u, r->rsp ? (unsigned long long)(*(const uint64_t *)r->rsp - (uint64_t)g_base) : 0ull);
    }
    return bad;
}
static void cfl_sprite_bound_cb(Regs *r)
{
    int bad = cfl_bad_sprite("draw", r, (const uint8_t *)r->r8, (int32_t)r->r9);
    r->resume = bad ? (uint64_t)RVA(CFL_SPR_RET) : (uint64_t)g_cfl_spr_cont;   /* the entry's ret / the stolen prologue */
}
static void cfl_sprite_size_cb(Regs *r)          /* 0x1403B81E0: rcx sheet, edx sprite, r8 rect {4 x int} */
{
    if (!cfl_bad_sprite("size", r, (const uint8_t *)r->rcx, (int32_t)r->rdx)) return;
    if (r->r8) memset((void *)r->r8, 0, 16);
    r->rax = r->r8;
    r->resume = (uint64_t)RVA(CFL_SPR_RET);
}
static void cfl_sprite_parts_cb(Regs *r)         /* 0x1403B82D0: rcx sheet, edx sprite -> eax = part count */
{
    if (!cfl_bad_sprite("part count", r, (const uint8_t *)r->rcx, (int32_t)r->rdx)) return;
    r->rax = 0;
    r->resume = (uint64_t)RVA(CFL_SPR_RET);
}
static void cfl_sprite_part_cb(Regs *r)          /* 0x1403B82B0: rcx sheet, edx sprite, r8d part -> part pointer */
{
    if (cfl_bad_sprite("part", r, (const uint8_t *)r->rcx, (int32_t)r->rdx)) { r->rdx = 0; r->r8 = 0; }   /* sprite 0, part 0 */
}
static int g_cfl_bound_on;

static void install_sprite_bound(void)
{
    /* cmp r9d, -1; je ret; mov rax, rsp; push rbp (mid_hook takes 14 bytes; the je is relative, so the stolen bytes never
       run: the callback always resumes, at the ret or at g_cfl_spr_cont = mov rax, rsp; push rbp; jmp 0x1403B763E) */
    static const uint8_t spr_b[] = {0x41, 0x83, 0xF9, 0xFF, 0x0F, 0x84, 0x7A, 0x06, 0x00, 0x00, 0x48, 0x8B, 0xC4, 0x55};
    uint8_t *c;
    if (*RVA(0x1403b7cb4) != 0xC3 || memcmp(RVA(CFL_SPR_DRAW), spr_b, sizeof spr_b) != 0 ||
        !(c = (uint8_t *)VirtualAlloc(NULL, 32, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE))) {
        elog("sprite draw: 0x1403B7630 differs from ver.1.7.2: sprite numbers stay unbounded");
        return;
    }
    memcpy(c, "\x48\x8B\xC4\x55\xFF\x25\x00\x00\x00\x00", 10);
    *(uint64_t *)(c + 10) = (uint64_t)RVA(0x1403b763eull);
    g_cfl_spr_cont = c;
    {   /* stolen bytes all position independent: they run on the good path (the part count's include its ret) */
        static const uint8_t size_b[] = {0x48, 0x89, 0x6C, 0x24, 0x18, 0x48, 0x89, 0x74, 0x24, 0x20, 0x57, 0x33, 0xF6, 0x8B, 0xC2};
        static const uint8_t parts_b[] = {0x8B, 0xC2, 0x48, 0x8D, 0x14, 0x40, 0x48, 0x8B, 0x41, 0x20, 0x8B, 0x04, 0x90, 0xC3};
        static const uint8_t part_b[] = {0x8B, 0xC2, 0x48, 0x8D, 0x14, 0x40, 0x48, 0x8B, 0x41, 0x20, 0x8B, 0x44, 0x90, 0x04};
        g_cfl_bound_on = mid_hook("sprite draw: bound the sprite number", RVA(CFL_SPR_DRAW), spr_b, sizeof spr_b, cfl_sprite_bound_cb) &&
                         mid_hook("sprite size: bound the sprite number", RVA(0x1403b81e0), size_b, sizeof size_b, cfl_sprite_size_cb) &&
                         mid_hook("sprite part count: bound the sprite number", RVA(0x1403b82d0), parts_b, sizeof parts_b, cfl_sprite_parts_cb) &&
                         mid_hook("sprite part: bound the sprite number", RVA(0x1403b82b0), part_b, sizeof part_b, cfl_sprite_part_cb);
    }
    if (!g_cfl_bound_on) elog("sprite bound: a sprite routine differs from ver.1.7.2: sprite numbers stay (partly) unbounded");
}

static void cfl_install_clans(void)
{
    static const uint8_t cmp_b[] = {0xBA, 0x08, 0x00, 0x00, 0x00, 0xB9, 0x95, 0x00, 0x00, 0x00, 0xE8, 0x85,
                                    0x9E, 0xF1, 0xFF};   /* 0x14036621C */
    static const uint8_t chk_b[] = {0xE8};                                                                 /* 0x1401CE90D */
    static const uint8_t bt_b[] = {0x49, 0x8B, 0x44, 0xD5, 0x60, 0x48, 0x0F, 0xA3, 0xC8};                  /* 0x1401CE921 */
    int32_t *lay = (int32_t *)g_dp_near;
    uint32_t rva = (uint32_t)(CFL_TABLE - 0x140000000ull);
    int64_t d;
    int ok;
    if (!g_dp_msf_on || !lay) { elog("card filter: deckplus.c's near filter layout is off: no extra clan buttons"); return; }
    ok = lay[8 * 8] == 11 && lay[8 * 8 + 1] == 3 && lay[8 * 8 + 2] == 8 && lay[8 * 8 + 3] == 24 &&
         *(const uint32_t *)RVA(0x1401d8520) == rva && *(const uint32_t *)RVA(0x1401d88d4) == rva &&
         memcmp(RVA(0x1401d851c), "\x44\x8B\x8C\x81", 4) == 0 && memcmp(RVA(0x1401d88d1), "\x8B\x9C\x17", 3) == 0 &&
         mr_call_to(0x1401d6603, CFL_CLAN_DRAW) && mr_call_to(0x14027c91b, CFL_SHEET_DRAW) && memcmp(RVA(0x14036621c), cmp_b, sizeof cmp_b) == 0 &&
         mr_call_to(0x14036622b - 5, 0x1402800b0) && memcmp(RVA(0x1401ce90d), chk_b, 1) == 0 &&
         mr_call_to(0x1401ce90d, 0x140276a80) && memcmp(RVA(0x1401ce921), bt_b, sizeof bt_b) == 0;
    if (ok) {
        int i;
        for (i = 0; i < 24 && ok; i++) ok = *(const int32_t *)RVA(CFL_TABLE + 4 * i) == g_cfl_clans[i];
    }
    if (!ok) { elog("card filter: the Clan section differs from ver.1.7.2 + deckplus.c: no extra clan buttons"); return; }
    g_cfl_table = (int32_t *)dp_near_data(4096);
    d = g_cfl_table ? (int64_t)((uint8_t *)g_cfl_table - g_base) : 0;
    if (!g_cfl_table || d < INT32_MIN || d > INT32_MAX - 4096) { elog("card filter: no memory near the exe for the clan table"); return; }
    memcpy(g_cfl_table, g_cfl_clans, sizeof g_cfl_clans);
    cfl_game_draw = (CflClanDrawFn)RVA(CFL_CLAN_DRAW);
    cfl_sheet_draw = (CflClanDrawFn)RVA(CFL_SHEET_DRAW);
    cfl_sheet = (CnSheetFn)RVA(0x14027ffb0);
    {
        int32_t disp = (int32_t)d;
        ok = rm_write(RVA(0x1401d8520), &disp, 4) && rm_write(RVA(0x1401d88d4), &disp, 4);
    }
    if (ok) {   /* the table first, then the cells: until both are in, 24 entries read the game's table */
        lay[8 * 8 + 2] = 9;
        lay[8 * 8 + 3] = CFL_N;
        ok = dp_call_redirect(0x1401d6603, CFL_CLAN_DRAW, (void *)cfl_clan_draw) &&
             mid_hook("card filter: editor clan compare", RVA(0x14036621c), cmp_b, sizeof cmp_b, cfl_compare_cb);
    }
    if (!ok) { elog("card filter: a Clan section patch failed (the section may look wrong)"); return; }
    g_cfl_on = 1;
    elog("card filter: Clan section = 24 clans + Cray Elemental + Touken Ranbu");
}

static void install_cardfilter(void)
{
    install_sprite_bound();   /* first: it does not depend on the Clan section */
    cfl_install_clans();
}

/* ---- self test ------------------------------------------------------------------------------------------------------ */

static int t_cfl_game_clan, t_cfl_sheet_sprite;
static uint64_t t_cfl_game(void *ctx, int clan, void *pos, const float *colour) { (void)ctx; (void)pos; (void)colour; t_cfl_game_clan = clan; return 1; }
static uint64_t t_cfl_draw9(void *ctx, int sprite, void *pos, const float *colour) { (void)ctx; (void)pos; (void)colour; t_cfl_sheet_sprite = sprite; return 2; }
/* a fake sheet 9: 203 sprites, 194-200 = grade icons (2 parts), 201 = a 246 x 48 one-part sprite; 202 = 88 x 28 */
static uint8_t t_cfl_gtsh[24 + 12 * 203 + 52 * 16], t_cfl_sheet_obj[0x28];
static int t_cfl_sheet_id;
static uint8_t *t_cfl_sheet(int id) { t_cfl_sheet_id = id; return t_cfl_sheet_obj; }
static void t_cfl_make_sheet(int logo_w)
{
    uint8_t *g = t_cfl_gtsh, *rec;
    uint32_t s, part = 24 + 12 * 203, size = sizeof t_cfl_gtsh, n = 203;
    memset(g, 0, sizeof t_cfl_gtsh);
    memcpy(g, "GTSH", 4);
    memcpy(g + 4, &size, 4);
    memcpy(g + 0xC, &n, 4);
    for (s = 0; s < 203; s++) {             /* sprites 0..193 point at part 0 (one part, 246 x 48: must be skipped) */
        uint32_t parts = s >= 194 && s <= 200 ? 2 : 1, off = part + 52 * (s < 194 ? 0 : s - 193);
        rec = g + 24 + 12 * s;
        memcpy(rec, &parts, 4);
        memcpy(rec + 4, &off, 4);
    }
    for (s = 0; s <= 9; s++) {              /* part k: 88 x 88, part 8 (sprite 201) = logo_w x 48, part 0 = 246 x 48 */
        uint16_t w = s == 0 ? 246 : s == 8 ? (uint16_t)logo_w : 88, h = s == 0 || s == 8 ? 48 : s == 9 ? 28 : 88;
        memcpy(g + part + 52 * s + 12, &w, 2);
        memcpy(g + part + 52 * s + 14, &h, 2);
    }
    *(uint8_t **)(t_cfl_sheet_obj + 0x18) = g;
    *(uint8_t **)(t_cfl_sheet_obj + 0x20) = g;
}

static void self_test_cardfilter(void)
{
    static uint8_t f[0x180], ed[0xcc00];
    const int32_t *lay = (const int32_t *)g_dp_near;
    CflTileBitFn tile_bit = (CflTileBitFn)RVA(0x1401d8460);
    PfSetFn set = (PfSetFn)RVA(PF_SET);
    PfTestFn test = (PfTestFn)RVA(PF_TEST);
    PfResetFn reset = (PfResetFn)RVA(PF_RESET);
    CflClanDrawFn d0 = cfl_game_draw, d9 = cfl_sheet_draw;
    CnSheetFn sh0 = cfl_sheet;
    float col[4] = {1, 1, 1, 1}, pos[4] = {0};
    Regs r;
    int i, bits = 1, menu_ok = 1;

    /* the sprite bound: a fake sheet of 203 sprites (t_cfl_gtsh, GTSH count 203) */
    t_cfl_make_sheet(246);
    *(uint8_t **)(t_cfl_sheet_obj + 0x18) = t_cfl_gtsh;
    *(uint8_t **)(t_cfl_sheet_obj + 0x20) = t_cfl_gtsh + 24;
    CHECK(g_cfl_bound_on && RVA(CFL_SPR_DRAW)[0] == 0xFF, "sprite draw: 0x1403B7630 bound hook in");
    memset(&r, 0, sizeof r); r.r8 = (uint64_t)t_cfl_sheet_obj; r.r9 = 202; cfl_sprite_bound_cb(&r);
    CHECK(r.resume == (uint64_t)g_cfl_spr_cont && g_cfl_spr_cont, "sprite draw: the sheet's last sprite (202 of 203) is drawn");
    memset(&r, 0, sizeof r); r.r8 = (uint64_t)t_cfl_sheet_obj; r.r9 = 219; cfl_sprite_bound_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1403b7cb4), "sprite draw: sprite 219 on a 203-sprite sheet returns (was the crash)");
    memset(&r, 0, sizeof r); r.r8 = (uint64_t)t_cfl_sheet_obj; r.r9 = 0xFFFFFFFFull; cfl_sprite_bound_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1403b7cb4), "sprite draw: -1 returns as before");
    memset(&r, 0, sizeof r); r.r8 = (uint64_t)t_cfl_sheet_obj; r.r9 = 5;
    *(uint8_t **)(t_cfl_sheet_obj + 0x20) = NULL; cfl_sprite_bound_cb(&r);
    CHECK(r.resume == (uint64_t)g_cfl_spr_cont, "sprite draw: a sheet with no GTSH loaded is left to the game");
    t_cfl_make_sheet(246);
    {
        int32_t rect[4] = {7, 7, 7, 7};
        CHECK(RVA(0x1403b81e0)[0] == 0xFF && RVA(0x1403b82d0)[0] == 0xFF && RVA(0x1403b82b0)[0] == 0xFF,
              "sprite bound: size / part count / part hooks in");
        memset(&r, 0, sizeof r); r.rcx = (uint64_t)t_cfl_sheet_obj; r.rdx = 219; r.r8 = (uint64_t)rect; cfl_sprite_size_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(CFL_SPR_RET) && !rect[0] && !rect[3] && r.rax == (uint64_t)rect,
              "sprite size: sprite 219 on a 203-sprite sheet -> empty rect, returns (was the second crash)");
        memset(&r, 0, sizeof r); r.rcx = (uint64_t)t_cfl_sheet_obj; r.rdx = 202; r.r8 = (uint64_t)rect; cfl_sprite_size_cb(&r);
        CHECK(!r.resume, "sprite size: a sprite the sheet has goes to the game");
        memset(&r, 0, sizeof r); r.rcx = (uint64_t)t_cfl_sheet_obj; r.rdx = 219; r.rax = 5; cfl_sprite_parts_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(CFL_SPR_RET) && r.rax == 0, "sprite part count: sprite 219 -> 0 parts");
        memset(&r, 0, sizeof r); r.rcx = (uint64_t)t_cfl_sheet_obj; r.rdx = 219; r.r8 = 3; cfl_sprite_part_cb(&r);
        CHECK(!r.resume && r.rdx == 0 && r.r8 == 0, "sprite part: sprite 219 -> sprite 0, part 0 (a real part)");
        memset(&r, 0, sizeof r); r.rcx = (uint64_t)t_cfl_sheet_obj; r.rdx = 202; r.r8 = 1; cfl_sprite_part_cb(&r);
        CHECK(!r.resume && r.rdx == 202 && r.r8 == 1, "sprite part: a sprite the sheet has is left alone");
    }

    CHECK(g_cfl_on, "card filter: on (Clan section patched)");
    if (!g_cfl_on) return;
    CHECK(lay[8 * 8] == 11 && lay[8 * 8 + 1] == 3 && lay[8 * 8 + 2] == 9 && lay[8 * 8 + 3] == CFL_N,
          "card filter: Clan section = category 11, 3 x 9 cells, 26 entries");
    for (i = 0; i < CFL_N; i++) if (tile_bit(NULL, 11, i) != g_cfl_clans[i]) bits = 0;
    CHECK(bits && tile_bit(NULL, 11, 24) == 1 && tile_bit(NULL, 11, 25) == CFL_TOUKEN && tile_bit(NULL, 11, 23) == 25,
          "card filter: the game's tile_bit gives clans 2..25, then 1 (Cray Elemental) and 27 (Touken Ranbu)");
    CHECK(*(const uint32_t *)RVA(0x1401d88d4) == *(const uint32_t *)RVA(0x1401d8520) &&
          g_base + *(const int32_t *)RVA(0x1401d8520) == (uint8_t *)g_cfl_table, "card filter: copy-out reads the same table");
    /* a click: the menu sets the tile's bit (copy-out = set(cat 11, tile_bit)), the card test reads bit `clan` of +0x60 */
    memset(f, 0, sizeof f);
    reset(f, 0);
    set(f, 11, tile_bit(NULL, 11, 25), 1);
    menu_ok = test(f, 11, CFL_TOUKEN) && !test(f, 11, 1) && *(const uint64_t *)(f + CFL_CLAN_MASK) == (1ull << 27);
    set(f, 11, tile_bit(NULL, 11, 24), 1);
    menu_ok = menu_ok && test(f, 11, 1) && *(const uint64_t *)(f + CFL_CLAN_MASK) == ((1ull << 27) | 2);
    CHECK(menu_ok && memcmp(RVA(0x1401ce921), "\x49\x8B\x44\xD5\x60\x48\x0F\xA3\xC8", 9) == 0 && mr_call_to(0x1401ce90d, 0x140276a80),
          "card filter: clicking Touken Ranbu / Cray Elemental sets clan bits 27 / 1, which filter_check tests against the card's clan");
    /* the editor's compare */
    memset(ed, 0, sizeof ed);
    memset(&r, 0, sizeof r);
    r.r13 = (uint64_t)ed;
    *(uint64_t *)(ed + CFL_ED_A + CFL_CLAN_MASK) = 1ull << 27;
    cfl_compare_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1403662dd), "card filter: Touken Ranbu chosen in the menu only -> the editor sees a change");
    *(uint64_t *)(ed + CFL_ED_B + CFL_CLAN_MASK) = 1ull << 27;
    r.resume = 0;
    cfl_compare_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x140366288) && RVA(0x14036621c)[0] == 0xFF,
          "card filter: same clans -> next category (mid hook at 0x14036621C)");
    /* the cell picture */
    CHECK(cfl_sheet_draw == (CflClanDrawFn)RVA(CFL_SHEET_DRAW) && mr_call_to(0x14027c91b, CFL_SHEET_DRAW) &&
          cfl_sheet == (CnSheetFn)RVA(0x14027ffb0), "card filter: Touken Ranbu goes through the game's sheet 9 sprite draw (0x14027F8B0)");
    cfl_game_draw = t_cfl_game; cfl_sheet_draw = t_cfl_draw9; cfl_sheet = t_cfl_sheet;
    t_cfl_make_sheet(246);
    t_cfl_game_clan = -1; t_cfl_sheet_sprite = -1;
    CHECK(cfl_clan_draw(NULL, 1, pos, col) == 1 && t_cfl_game_clan == 1 && cfl_clan_draw(NULL, 25, pos, col) == 1 &&
          t_cfl_game_clan == 25 && t_cfl_sheet_sprite == -1, "card filter: clans 1..25 keep the game's pictures");
    t_cfl_sheet_id = -1;
    CHECK(cfl_clan_draw(NULL, CFL_TOUKEN, pos, col) == 2 && t_cfl_sheet_sprite == 201 && t_cfl_sheet_id == CFL_SHEET,
          "card filter: Touken Ranbu draws the sheet 9 clan logo past the author's grade icons (sprite 201 here)");
    t_cfl_make_sheet(88); t_cfl_sheet_sprite = -1;
    CHECK(cfl_clan_draw(NULL, CFL_TOUKEN, pos, col) == 0 && t_cfl_sheet_sprite == -1,
          "card filter: no 246 x 48 sprite past 193 (grade icons only) -> Touken Ranbu draws nothing");
    *(uint8_t **)(t_cfl_sheet_obj + 0x20) = NULL;
    CHECK(cfl_clan_draw(NULL, CFL_TOUKEN, pos, col) == 0 && t_cfl_sheet_sprite == -1 && cfl_logo_in(NULL) == -1,
          "card filter: sheet 9 not loaded -> nothing drawn");
    t_cfl_make_sheet(246);
    CHECK(cfl_clan_draw(NULL, 26, pos, col) == 0 && cfl_clan_draw(NULL, 40, pos, col) == 0 && cfl_clan_draw(NULL, -1, pos, col) == 0 &&
          t_cfl_sheet_sprite == -1 && t_cfl_game_clan == 25, "card filter: unknown clans draw nothing (no stack read)");
    CHECK(!mr_call_to(0x1401d6603, CFL_CLAN_DRAW), "card filter: the cell's clan picture call is redirected");
    cfl_game_draw = d0; cfl_sheet_draw = d9; cfl_sheet = sh0;
}
