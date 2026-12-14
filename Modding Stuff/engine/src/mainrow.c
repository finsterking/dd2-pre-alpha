/* ---- v10.6.100 the main menu's REPLAY row (#included by vgdd2_engine.c after cpubutton.c; uses replay.c's state) ----
 *
 * User 2026-11-13: "Is it possible to add another option in the main menu for opening replays" -> "Real 8th row".
 * The main menu (menu::MainMenuTop, vtable 0x140834EE8) gets an 8th row under OPTION: REPLAY. Choosing it opens the
 * CPU FIGHT screen with its replay list already open (replay.c's panel); closing the list goes straight back to the
 * main menu, and after a replay the list opens again.
 *
 * How the game's 7 rows work (2026-11-13 research, re/names.txt "main menu"):
 *  - vf13 setup 0x140381E90 sets up the row list (+0x4438) with 7 rows: `mov dword [rbp-0x11], 7` (rows per column)
 *    at 0x140381FA7 and `mov dword [rbp-0x19], 7` (count) at 0x140381FAE; geometry from main menu sheet parts 200
 *    (list box) and 204 (one row: 528 x 104 = the row pitch, list +0x58 = menu +0x4490). This file sets both to 8
 *    when the sheet has the REPLAY label (sprites 80-82, modtool build-icons from icons/icons.json "menu_labels",
 *    made by menulabels.py), else leaves 7: without the art there is no 8th row.
 *  - update vf28 0x140382150: state 2 enables each row's mouse button (0x140070310(list, 1, row), rows 0-6 only) ->
 *    this file enables row 7's when state 2 hands over to 3; state 6 = launch 0x1403836B0.
 *  - the rows are drawn by 0x1403828B0(menu, ctx) (from vf31): per row the AnimControl +0x4410 slot 0x11 + row gives
 *    the slide-in params, + part 200's x, y, + pitch * row; the row under the cursor gets the red bar (anim slot 7 or
 *    8, whichever is not playing), its white label (sprite 2 + 3 * row) and its subtitle (ui text 0xA6 key row + 1,
 *    text control +0x4048 slot 0); the others their grey label (1 + 3 * row). The game draws rows 0-6 (and no cursor
 *    when it is on row 7); this file draws row 7 after it the same way, with OPTION's slide-in (there is no slot
 *    0x18) and sprites 80 (grey) / 81 (white), subtitle "Watch the fights you recorded."
 *  - launch 0x1403836B0 (first frame: menu +0x128 == 0): the row from the list (+0x44E0 / +0x44D6 = no row; +0x4460
 *    picks the formula), rows' buttons off, then a switch 0-6 (FIGHT makes menu::FightMenuMgr -> FightSelect ->
 *    CpuFight). Row 7 here: the same first-frame steps, then menu::CpuFight made directly as FightSelect's state 4
 *    makes it (0x1401F68CF: node "CpuFight" under the menu's task, 0x25720 bytes, ctor 0x1401F44D0(obj, 0), task_add,
 *    task_start), its handle in menu +0x130 like FIGHT's. CpuFight needs nothing from FightMenuMgr / FightSelect
 *    (menu sheets are MenuResMgr's); the main menu skips its update / draw while the child lives and, when it is gone,
 *    builds itself again (state 6 wait path -> 7 -> 2), so CPU FIGHT's own back (state 19 -> 18 -> 16 fade -> 20 kill)
 *    lands on the main menu.
 *  - the replay list: while that CpuFight idles (replay.c rp_menu_visible) this file opens the panel (rp_open); when
 *    the player closes it (Esc / BACK: panel shut, keys up, no watch request, no replay running, the status line as
 *    it was) CPU FIGHT is sent back as its cancel does (SE 0x1000032, state 19); a replay started from it returns to
 *    the CPU FIGHT list (state 0 after 10-13) and the panel opens again on the same entry; a replay that cannot start
 *    changes the status line, and the panel opens again with it.
 * Place: vgdd2_ui.ini (cpubutton.c's file, read again when it changes) mainrow_dx / mainrow_dy move row 7's label and
 * subtitle (default 0: the list's own pitch under OPTION). */

#define MR_VT_SETUP     0x140834F50     /* vtable 0x140834EE8 + 13 * 8 */
#define MR_VT_UPDATE    0x140834FC8     /* + 28 * 8 */
#define MR_SETUP        0x140381E90
#define MR_UPDATE       0x140382150
#define MR_ROWS_DRAW    0x1403828B0
#define MR_LAUNCH       0x1403836B0
#define MR_ROWS_IMM     0x140381FAA     /* imm32 of `mov dword [rbp-0x11], 7` (0x140381FA7) */
#define MR_COUNT_IMM    0x140381FB1     /* imm32 of `mov dword [rbp-0x19], 7` (0x140381FAE) */
#define MR_ROW          7               /* the REPLAY row */
#define MR_GREY         80              /* its sprites in the main menu sheet: grey, white (82 = white again) */
#define MR_WHITE        81
#define MR_SUBTITLE     L"Watch the fights you recorded."

typedef void (*MrMenuFn)(uint8_t *menu);
typedef void (*MrDrawFn)(uint8_t *menu, void *ctx);
typedef uint8_t *(*MrMgrFn)(void *holder);
typedef uint8_t *(*MrSheetFn)(uint8_t *mgr, int index);
typedef void (*MrRowBtnFn)(uint8_t *list, uint8_t on, int row);
typedef void (*MrAnimParamsFn)(uint8_t *ctl, int slot, float *out, int raw);
typedef uint8_t (*MrAnimBusyFn)(uint8_t *ctl, int slot);
typedef void (*MrAnimPlaceFn)(uint8_t *ctl, int slot, float *params);
typedef void (*MrAnimDrawFn)(uint8_t *ctl, void *ctx, int slot, int flag);
typedef void (*MrSheetDrawFn)(void *ctx, int flags, uint8_t *sheet, int sprite, float x, float y, float sx, float sy,
                              float rot, float opacity, int32_t a11, uint8_t a12);
typedef uint32_t (*MrColourFn)(int kind, float k);
typedef uint32_t (*MrColourMulFn)(float *params, uint32_t c1, uint32_t c2);
typedef int (*MrSubTextFn)(uint8_t *tc, void *ctx, const wchar_t *text, int slot, uint32_t colour, float opacity,
                           int32_t a7, int x, int y, float sx, float sy);
typedef void (*MrVoidMenuFn)(uint8_t *obj, uint8_t on);
typedef void (*MrKeyGuideFn)(uint8_t *obj, int id);
typedef void (*MrSeFn)(uint32_t id, int a2);
typedef uint8_t (*MrAliveFn)(void *handle);
typedef uint8_t *(*MrCtorFn)(void *mem, int mode);

static MrMenuFn mr_setup_orig, mr_update_orig, mr_launch_orig;
static MrDrawFn mr_rows_orig;
static int mr_hooked, mr_rows8, mr_draw_logged, mr_fail_logged;
static float mr_dx, mr_dy;
static ULONGLONG mr_ini_check;
static FILETIME mr_ini_time;
static DWORD mr_ini_size;
static int mr_ini_seen;

enum { MR_NONE, MR_WAIT_LIST, MR_LISTING, MR_WATCHING, MR_LEAVING };
static uint8_t *mr_menu, *mr_cpu;       /* the main menu that made it, the CPU FIGHT our row made */
static int mr_phase;
static char mr_status_seen[160];        /* replay.c's status line while the list was open */

/* ---- vgdd2_ui.ini (the CPU FIGHT button's file) ------------------------------------------------------------ */

static int mr_parse(const char *text, float *dx, float *dy)
{
    const char *p = text;
    int any = 0;
    while (*p) {
        char key[40], *end;
        const char *e = p;
        size_t n = 0;
        while (*e && *e != '\n') e++;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        while (p < e && n < sizeof key - 1 && (isalnum((unsigned char)*p) || *p == '_')) key[n++] = (char)tolower((unsigned char)*p++);
        key[n] = 0;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        if (n && p < e && *p == '=') {
            float f = strtof(p + 1, &end);
            if (end != p + 1 && end <= e) {
                if (!strcmp(key, "mainrow_dx")) { *dx = f; any = 1; }
                if (!strcmp(key, "mainrow_dy")) { *dy = f; any = 1; }
            }
        }
        p = *e ? e + 1 : e;
    }
    if (*dx < -1920 || *dx > 1920) *dx = 0;
    if (*dy < -1080 || *dy > 1080) *dy = 0;
    return any;
}

static void mr_tune_poll(void)
{
    WIN32_FILE_ATTRIBUTE_DATA a;
    ULONGLONG now = GetTickCount64();
    int seen;
    if (!cb_ini_path[0] || now - mr_ini_check < 500) return;
    mr_ini_check = now;
    seen = GetFileAttributesExA(cb_ini_path, GetFileExInfoStandard, &a) != 0;
    if (seen && mr_ini_seen && !CompareFileTime(&a.ftLastWriteTime, &mr_ini_time) && a.nFileSizeLow == mr_ini_size) return;
    if (!seen && !mr_ini_seen) return;
    mr_ini_seen = seen;
    mr_dx = mr_dy = 0;
    if (seen) {
        char buf[4096];
        FILE *f = NULL;
        size_t n;
        mr_ini_time = a.ftLastWriteTime; mr_ini_size = a.nFileSizeLow;
        if (fopen_s(&f, cb_ini_path, "rb") == 0 && f) {
            n = fread(buf, 1, sizeof buf - 1, f);
            fclose(f);
            buf[n] = 0;
            mr_parse(buf, &mr_dx, &mr_dy);
        }
    }
    elog("main menu REPLAY row: place %+.1f, %+.1f (%s)", mr_dx, mr_dy, seen ? CB_INI : "built-in");
}

/* ---- the sheet ---------------------------------------------------------------------------------------------- */

/* the main menu sheet the rows are drawn from (MenuResMgr sheet 0), NULL before it is loaded */
static uint8_t *mr_sheet(void)
{
    uint8_t *holder = *(uint8_t **)RVA(0x140D10E20), *mgr;
    if (!holder) return NULL;
    mgr = ((MrMgrFn)RVA(0x140380F50))(holder);
    return mgr ? ((MrSheetFn)RVA(0x14035C690))(mgr, 0) : NULL;
}

/* part `i` (52 bytes) of a sheet object (+0x28, as 0x1403B82A0 reads it) */
static const uint8_t *mr_part(const uint8_t *sheet, int i) { return *(const uint8_t *const *)(sheet + 0x28) + 0x34 * i; }

static int mr_art(const uint8_t *sheet) { return sheet && cb_sheet_ok(sheet, MR_WHITE + 1); }

/* ---- the row the list points at (the launch / draw formula) ------------------------------------------------- */

static int mr_cursor(const uint8_t *m)
{
    if (m[0x44E0] || m[0x44D6]) return -1;
    if (*(const int32_t *)(m + 0x4460) == 0)
        return (*(const int32_t *)(m + 0x44AC) + 1) * *(const int32_t *)(m + 0x4494) + *(const int32_t *)(m + 0x4498);
    return (*(const int32_t *)(m + 0x44A8) + 1) * *(const int32_t *)(m + 0x4498) + *(const int32_t *)(m + 0x4494);
}

/* ---- setup: 8 rows when the art is there ---------------------------------------------------------------------- */

static void mr_set_rows(int n)
{
    uint8_t *a = RVA(MR_ROWS_IMM), *b = RVA(MR_COUNT_IMM);
    DWORD old;
    if (*(int32_t *)a == n && *(int32_t *)b == n) return;
    if (!VirtualProtect(a, 12, PAGE_EXECUTE_READWRITE, &old)) return;
    *(int32_t *)a = n;
    *(int32_t *)b = n;
    VirtualProtect(a, 12, old, &old);
    FlushInstructionCache(GetCurrentProcess(), a, 12);
}

static void mr_setup_hook(uint8_t *m)
{
    int want = 7;
    GUARDED("main menu rows", want = mr_art(mr_sheet()) ? 8 : 7);
    if (want != 8 && !mr_fail_logged && mr_sheet()) {
        mr_fail_logged = 1;
        elog("main menu REPLAY row: the main menu sheet has no REPLAY label (sprites %d-%d; build-icons): 7 rows", MR_GREY, MR_WHITE + 1);
    }
    mr_set_rows(want);
    mr_setup_orig(m);
    if (m[0x108] && want == 8 && mr_rows8 != 2) {
        elog("main menu REPLAY row: 8 rows (list count %d, mouse buttons %d, pitch %d)", *(int32_t *)(m + 0x4438 + 8),
             *(int32_t *)(m + 0x4438 + 0xCC), *(int32_t *)(m + 0x4490));
        mr_rows8 = 2;
    }
}

/* ---- drawing row 7 (as 0x1403828B0 draws a row) ----------------------------------------------------------------- */

static void mr_draw_row(uint8_t *m, void *ctx)
{
    uint8_t *sheet = mr_sheet(), *ctl = m + 0x4410, *list = m + 0x4438;
    const uint8_t *box;
    float a[8] = {0, 0, 1, 1, 0, 1, 0, 0}, b[8] = {0, 0, 1, 1, 0, 1, 0, 0};
    int32_t *ai = (int32_t *)a, *bi = (int32_t *)b;
    int sel, sprite;
    float pitch;
    if (!ctx || !mr_art(sheet) || *(int32_t *)(list + 8) <= MR_ROW) return;
    mr_tune_poll();
    ai[6] = bi[6] = 0;
    ai[7] = bi[7] = -1;
    ((MrAnimParamsFn)RVA(0x1402BD3E0))(ctl, 0x11 + 6, a, 0);       /* OPTION's slide-in (there is no slot 0x18) */
    ((MrAnimParamsFn)RVA(0x1402BD3E0))(ctl, 0x11 + 6, b, 0);
    box = mr_part(sheet, 0xC8);
    pitch = (float)*(int32_t *)(m + 0x4490);
    a[0] += *(const int16_t *)(box + 8) + mr_dx;
    a[1] += *(const int16_t *)(box + 10) + pitch * MR_ROW + mr_dy;
    b[0] += *(const int16_t *)(box + 8) + mr_dx;
    b[1] += *(const int16_t *)(box + 10) + pitch * MR_ROW + mr_dy;
    sel = mr_cursor(m) == MR_ROW;
    if (sel) {
        int slot = ((MrAnimBusyFn)RVA(0x1402BD760))(ctl, 8) ? 7 : 8;
        ((MrAnimPlaceFn)RVA(0x1402BDBB0))(ctl, slot, a);
        ((MrAnimDrawFn)RVA(0x1402BD1A0))(ctl, ctx, slot, 0);
    }
    sprite = sel ? MR_WHITE : MR_GREY;
    if (ai[7] != -1) {
        int32_t *c = (int32_t *)((uint8_t *)ctx + 0x380C);
        c[0] = c[1] = c[2] = c[3] = ai[7];
    }
    ((MrSheetDrawFn)RVA(0x1403B7630))(ctx, 1, sheet, sprite, a[0], a[1], a[2], a[3], a[4], a[5], ai[6], 1);
    if (ai[7] != -1) memset((uint8_t *)ctx + 0x380C, 0xFF, 16);
    if (sel) {
        uint32_t c = ((MrColourFn)RVA(0x14028C140))(1, 1.0f);
        c = ((MrColourMulFn)RVA(0x1400426B0))(b, (uint32_t)bi[7], c);
        if (*(int32_t *)(m + 0x4048 + 0x3AC) > 0)
            ((MrSubTextFn)RVA(0x1402622D0))(m + 0x4048, ctx, MR_SUBTITLE, 0, c, b[5], bi[6], (int)b[0], (int)b[1], b[2], b[3]);
    }
    if (!mr_draw_logged) {
        mr_draw_logged = 1;
        elog("main menu REPLAY row: first drawn at %.0f, %.0f (pitch %.0f, list count %d)", a[0], a[1], pitch,
             *(int32_t *)(list + 8));
    }
}

static void mr_rows_hook(uint8_t *m, void *ctx)
{
    mr_rows_orig(m, ctx);
    GUARDED("main menu REPLAY row", mr_draw_row(m, ctx));
}

/* ---- choosing it: CPU FIGHT with the replay list -------------------------------------------------------------- */

static uint8_t *mr_make_cpu_fight(uint8_t *m)
{
    uint8_t tmp[64], *node, *obj = NULL;
    void *alloc, *mem;
    const char *name = "CpuFight", *p;
    uint32_t crc;
    memset(tmp, 0, sizeof tmp);
    alloc = ((void *(*)(void))RVA(0x1403A41F0))();
    node = ((uint8_t *(*)(void *, void *, void *))RVA(0x1404ED860))(tmp, *(void **)(m + 0xE8), alloc);   /* task_node_new */
    if (!node) return NULL;
    ((void (*)(void *, const char *))RVA(0x140036940))(node + 0x18, name);
    crc = (uint32_t)strlen(name);               /* the game's node-name CRC (FightSelect uses its copy 0x1407BB3A0) */
    for (p = name; *p; p++) crc = (crc >> 8) ^ ((const uint32_t *)RVA(0x1407C0780))[(crc ^ (uint8_t)*p) & 0xFF];
    *(uint32_t *)(node + 0xA0) = crc;
    alloc = ((void *(*)(void))RVA(0x1403A41F0))();
    mem = (*(void *(**)(void *, size_t, void *))(*(uint8_t **)alloc + 8))(alloc, 0x25720, tmp);
    if (mem) obj = ((MrCtorFn)RVA(0x1401F44D0))(mem, 0);
    if (!obj) return NULL;
    ((void (*)(uint8_t *, void *, void *, void *))RVA(0x1404EEE80))(node, obj, tmp, alloc);   /* task_add */
    ((void (*)(uint8_t *, void *))RVA(0x1404EF0F0))(node, obj);                                 /* task_start */
    memcpy(m + 0x130, obj + 0xA8, 8);           /* the child handle the main menu waits on, as FIGHT stores it */
    memcpy(m + 0x138, obj + 0xB0, 16);
    return obj;
}

/* the launch's first frame for row 7 (0x1403836B0 up to its switch); 1 = done here */
static int mr_launch(uint8_t *m)
{
    uint8_t *cpu;
    int i;
    if (*(int32_t *)(m + 0x128) != 0) return 0;
    if (*(int32_t *)(m + 0x4438 + 8) <= MR_ROW || mr_cursor(m) != MR_ROW) {
        ((MrRowBtnFn)RVA(0x140070310))(m + 0x4438, 0, MR_ROW);      /* another row: REPLAY's button off with the rest */
        return 0;
    }
    ((MrVoidMenuFn)RVA(0x14004AB90))(m + 0x45C8, 0);
    ((MrVoidMenuFn)RVA(0x1402C02E0))(m + 0x160, 0);
    ((MrKeyGuideFn)RVA(0x1402BEBC0))(m + 0x160, 0x15E);
    for (i = 0; i <= MR_ROW; i++) ((MrRowBtnFn)RVA(0x140070310))(m + 0x4438, 0, i);
    cpu = mr_make_cpu_fight(m);
    if (!cpu) {
        elog("main menu REPLAY row: CPU FIGHT could not be made: the main menu comes back");
        return 0;                               /* the game's switch: no case 7 = its default (back to the menu) */
    }
    mr_menu = m;
    mr_cpu = cpu;
    mr_phase = MR_WAIT_LIST;
    mr_status_seen[0] = 0;
    elog("main menu REPLAY row: CPU FIGHT %p made for the replay list", (void *)cpu);
    return 1;
}

static void mr_launch_hook(uint8_t *m)
{
    int done = 0;
    GUARDED("main menu REPLAY launch", done = mr_launch(m));
    if (!done) mr_launch_orig(m);
}

/* ---- every main menu frame (also while CPU FIGHT runs as its child) ------------------------------------------- */

static int mr_cpu_idle(void) { return rp_cpu_menu == mr_cpu && rp_menu_visible() && rp_cpu_idle; }

static void mr_status_copy(char *out)
{
    rp_lock_on();
    strcpy_s(out, sizeof mr_status_seen, rp_status);
    rp_lock_off();
}

static void mr_frame(uint8_t *m, int state_before)
{
    if (state_before == 2 && *(int32_t *)(m + 0x118) == 3 && *(int32_t *)(m + 0x4438 + 8) > MR_ROW)
        ((MrRowBtnFn)RVA(0x140070310))(m + 0x4438, 1, MR_ROW);      /* the rows came back: REPLAY's button on */
    if (m != mr_menu || mr_phase == MR_NONE) return;
    if (!((MrAliveFn)RVA(0x1400C03C0))(m + 0x130)) {
        elog("main menu REPLAY row: CPU FIGHT closed (%s)", mr_phase == MR_LEAVING ? "list closed" : "left");
        mr_phase = MR_NONE; mr_cpu = NULL; mr_menu = NULL;
        return;
    }
    switch (mr_phase) {
    case MR_WAIT_LIST:
        if (mr_cpu_idle() && !rp_panel && rp_mode == RP_OFF && !rp_hold && !rp_keys_down()) {   /* not the menu's Enter */
            rp_open();
            mr_status_copy(mr_status_seen);
            mr_phase = MR_LISTING;
            elog("main menu REPLAY row: replay list opened");
        }
        break;
    case MR_LISTING:
        if (rp_panel) { mr_status_copy(mr_status_seen); break; }
        if (rp_watch_req >= 0 || rp_mode != RP_OFF) { mr_phase = MR_WATCHING; break; }
        if (rp_hold || !mr_cpu_idle()) break;
        {
            char now[sizeof mr_status_seen];
            mr_status_copy(now);
            if (now[0] && strcmp(now, mr_status_seen)) {         /* a replay that could not start: show why */
                rp_scan();
                rp_panel = 1;
                mr_status_copy(mr_status_seen);
                elog("main menu REPLAY row: list open again (%s)", now);
                break;
            }
        }
        ((MrSeFn)RVA(0x140077330))(0x1000032, 0);                 /* CPU FIGHT's own back: cancel sound, state 19 */
        *(int32_t *)(mr_cpu + 0x11C) = 19;
        mr_cpu[0x124] = 1;
        mr_phase = MR_LEAVING;
        elog("main menu REPLAY row: list closed: back to the main menu");
        break;
    case MR_WATCHING:
        if (rp_mode == RP_OFF && rp_watch_req < 0 && mr_cpu_idle() && !rp_panel && !rp_hold) {
            rp_scan();                                              /* the list again, on the same entry */
            rp_panel = 1;
            mr_status_copy(mr_status_seen);
            mr_phase = MR_LISTING;
            elog("main menu REPLAY row: back from the replay: list open again");
        }
        break;
    }
}

static int (*mr_ext_frame)(uint8_t *m);    /* v10.6.129 saveslots.c: 1 = its panel is over the menu, the menu waits */

static void mr_update_hook(uint8_t *m)
{
    int before = *(int32_t *)(m + 0x118), hold = 0;
    if (mr_ext_frame) GUARDED("main menu save slots", hold = mr_ext_frame(m));
    if (hold) return;
    mr_update_orig(m);
    GUARDED("main menu REPLAY frame", mr_frame(m, before));
}

/* ---- install ---------------------------------------------------------------------------------------------------- */

/* `call target` at site (E8 rel32) */
static int mr_call_to(uint64_t site, uint64_t target)
{
    const uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(const int32_t *)(p + 1) == RVA(target);
}

/* the game code this file copies, as it ships: the bytes it reads or patches and every call it makes itself,
   checked at a call site of the game's own (so each address is the function the game calls there) */
static int mr_sites_ok(void)
{
    static const struct { uint64_t va; uint8_t n, b[16]; } sites[] = {
        {MR_SETUP, 16, {0x40, 0x55, 0x56, 0x48, 0x8d, 0x6c, 0x24, 0xb1, 0x48, 0x81, 0xec, 0xa8, 0x00, 0x00, 0x00, 0x48}},
        {MR_UPDATE, 16, {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7c, 0x24, 0x20, 0x55}},
        {0x140381FA7, 14, {0xc7, 0x45, 0xef, 0x07, 0x00, 0x00, 0x00, 0xc7, 0x45, 0xe7, 0x07, 0x00, 0x00, 0x00}},
        {0x140382374, 3, {0x83, 0xfb, 0x07}},                    /* state 2's row loop: 7 rows, so row 7 is ours */
        {0x140382CDE, 3, {0x83, 0xfe, 0x07}},                    /* the row draw loop */
        {0x140383723, 3, {0x83, 0xfb, 0x07}},                    /* the launch's buttons-off loop */
        {0x140383776, 3, {0x83, 0xf8, 0x06}},                    /* the launch switch: rows 0-6 */
        {0x140383728, 7, {0x40, 0x38, 0xb7, 0xe0, 0x44, 0x00, 0x00}},   /* the launch reads +0x44E0, +0x44D6, +0x4460 */
        {0x140383735, 7, {0x40, 0x38, 0xb7, 0xd6, 0x44, 0x00, 0x00}},
        {0x14038374A, 15, {0x8b, 0x87, 0xac, 0x44, 0x00, 0x00, 0xff, 0xc0, 0x0f, 0xaf, 0x87, 0x94, 0x44, 0x00, 0x00}},
        {0x140383761, 15, {0x8b, 0x87, 0xa8, 0x44, 0x00, 0x00, 0xff, 0xc0, 0x0f, 0xaf, 0x87, 0x98, 0x44, 0x00, 0x00}},
        {0x140382A6A, 9, {0xf2, 0x41, 0x0f, 0x10, 0x8e, 0x8c, 0x44, 0x00, 0x00}},   /* the draw: pitch from +0x448C */
        {0x14038298F, 6, {0x41, 0xbd, 0x11, 0x00, 0x00, 0x00}},  /* first row's anim slot 0x11 */
        {0x140382978, 7, {0x4c, 0x8d, 0x25, 0x2d, 0x2c, 0x4b, 0x00}},   /* sprite pairs 0x1408355A8: grey 1 + 3r */
        {0x1401F694E, 5, {0xba, 0x20, 0x57, 0x02, 0x00}},        /* FightSelect: CpuFight is 0x25720 bytes */
        {0x1401EB966, 5, {0xb9, 0x32, 0x00, 0x00, 0x01}},        /* CPU FIGHT's back: SE 0x1000032 */
        {0x1401EB970, 10, {0xc7, 0x83, 0x1c, 0x01, 0x00, 0x00, 0x13, 0x00, 0x00, 0x00}},   /* state 19 */
    };
    static const uint64_t calls[][2] = {
        {0x1403829CD, 0x1402BD3E0}, {0x140382AD6, 0x1402BD760}, {0x140382AEF, 0x1402BDBB0}, {0x140382B05, 0x1402BD1A0},
        {0x140382B8B, 0x1403B7630}, {0x140382BC6, 0x14028C140}, {0x140382BD5, 0x1400426B0}, {0x140382C2A, 0x1402622D0},
        {0x1403829F0, 0x1403B82A0}, {0x1403828EE, 0x14035C690}, {0x1403828E4, 0x140380F50},
        {0x1403836E0, 0x14004AB90}, {0x1403836EE, 0x1402C02E0}, {0x1403836FF, 0x1402BEBC0}, {0x14038371C, 0x140070310},
        {0x1403837B7, 0x1403A41F0}, {0x1403837C6, 0x1404ED860}, {0x140383982, 0x1404EEE80}, {0x14038398D, 0x1404EF0F0},
        {0x14038217A, 0x1400C03C0}, {0x1401EB96B, 0x140077330}, {0x1401F6975, 0x1401F44D0}, {0x1401F68F9, 0x140036940},
        {0x140382514, MR_LAUNCH}, {0x140381D9A, MR_ROWS_DRAW},
    };
    size_t i;
    for (i = 0; i < sizeof sites / sizeof sites[0]; i++)
        if (memcmp(RVA(sites[i].va), sites[i].b, sites[i].n) != 0) {
            elog("main menu REPLAY row: unexpected bytes at %p", (void *)(uintptr_t)sites[i].va);
            return 0;
        }
    for (i = 0; i < sizeof calls / sizeof calls[0]; i++)
        if (!mr_call_to(calls[i][0], calls[i][1])) {
            elog("main menu REPLAY row: no call to %p at %p", (void *)(uintptr_t)calls[i][1], (void *)(uintptr_t)calls[i][0]);
            return 0;
        }
    return *(uint8_t **)RVA(MR_VT_SETUP) == RVA(MR_SETUP) && *(uint8_t **)RVA(MR_VT_UPDATE) == RVA(MR_UPDATE);
}

static int mr_slot(uint64_t va, void *fn, void **orig)
{
    void **slot = (void **)RVA(va);
    DWORD old;
    if (!VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) return 0;
    *orig = *slot;
    *slot = fn;
    VirtualProtect(slot, sizeof *slot, old, &old);
    return 1;
}

static void install_main_row(void)
{
    static const uint8_t rows_bytes[] = {0x48, 0x8b, 0xc4, 0x48, 0x89, 0x58, 0x10, 0x48, 0x89, 0x70, 0x18, 0x48, 0x89, 0x78, 0x20};
    static const uint8_t launch_bytes[] = {0x40, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x56, 0x41, 0x57, 0x48, 0x8d, 0x6c, 0x24, 0xd9};
    if (!rp_hooked || !rp_overlay) { elog("main menu REPLAY row: replay hooks or overlay missing: no REPLAY row"); return; }
    if (!mr_sites_ok()) { elog("main menu REPLAY row: not the expected game code: no REPLAY row"); return; }
    mr_rows_orig = (MrDrawFn)hook("main menu rows draw", RVA(MR_ROWS_DRAW), rows_bytes, sizeof rows_bytes, (void *)mr_rows_hook);
    if (!mr_rows_orig) return;
    mr_launch_orig = (MrMenuFn)hook("main menu launch", RVA(MR_LAUNCH), launch_bytes, sizeof launch_bytes, (void *)mr_launch_hook);
    if (!mr_launch_orig) { elog("main menu REPLAY row: launch hook missing: the row is drawn but stays 7 rows"); return; }
    if (!mr_slot(MR_VT_SETUP, (void *)mr_setup_hook, (void **)&mr_setup_orig) ||
        !mr_slot(MR_VT_UPDATE, (void *)mr_update_hook, (void **)&mr_update_orig)) {
        elog("main menu REPLAY row: vtable not writable");
        return;
    }
    mr_hooked = 1;
    elog("main menu REPLAY row: installed (8 rows when the main menu sheet has the REPLAY label, sprites %d-%d)", MR_GREY, MR_WHITE + 1);
}

/* ---- self test ---------------------------------------------------------------------------------------------- */

static void self_test_main_row(void)
{
    uint8_t *m = (uint8_t *)calloc(1, 0x8500);
    float dx = 0, dy = 0;
    elog("main menu REPLAY row self test");
    CHECK(mr_hooked, "main menu REPLAY row: installed (rows draw + launch detours, setup / update vtable slots)");
    CHECK(*(void **)RVA(MR_VT_SETUP) == (void *)mr_setup_hook && *(void **)RVA(MR_VT_UPDATE) == (void *)mr_update_hook &&
          mr_setup_orig == (MrMenuFn)RVA(MR_SETUP) && mr_update_orig == (MrMenuFn)RVA(MR_UPDATE),
          "main menu REPLAY row: MainMenuTop vf13 / vf28 wrapped, the game's run first");
    CHECK(*(int32_t *)RVA(MR_ROWS_IMM) == 7 && *(int32_t *)RVA(MR_COUNT_IMM) == 7,
          "main menu REPLAY row: the setup still says 7 rows before the sheet is loaded");
    mr_set_rows(8);
    CHECK(*(int32_t *)RVA(MR_ROWS_IMM) == 8 && *(int32_t *)RVA(MR_COUNT_IMM) == 8 && *(uint8_t *)RVA(0x140381FA7) == 0xC7 &&
          *(uint8_t *)RVA(0x140381FAE) == 0xC7, "main menu REPLAY row: 8 rows patched into the two immediates only");
    mr_set_rows(7);
    CHECK(*(int32_t *)RVA(MR_ROWS_IMM) == 7 && *(int32_t *)RVA(MR_COUNT_IMM) == 7, "main menu REPLAY row: and back to 7");
    CHECK(mr_sheet() == NULL && !mr_art(NULL), "main menu REPLAY row: no sheet, no art, before the menus load");
    {   /* the cursor formula of 0x1403836B0 / 0x1403828B0 */
        if (m) {
            *(int32_t *)(m + 0x4460) = 0; *(int32_t *)(m + 0x44AC) = 6; *(int32_t *)(m + 0x4494) = 1; *(int32_t *)(m + 0x4498) = 0;
            CHECK(mr_cursor(m) == 7, "main menu REPLAY row: cursor = (row + 1) * [+0x4494] + [+0x4498] (orientation 0)");
            *(int32_t *)(m + 0x4460) = 1; *(int32_t *)(m + 0x44A8) = 2; *(int32_t *)(m + 0x4498) = 2; *(int32_t *)(m + 0x4494) = 1;
            CHECK(mr_cursor(m) == 7, "main menu REPLAY row: cursor = (col + 1) * [+0x4498] + [+0x4494] (orientation 1)");
            m[0x44D6] = 1;
            CHECK(mr_cursor(m) == -1, "main menu REPLAY row: no cursor while the list is locked");
            m[0x44D6] = 0;
            *(int32_t *)(m + 0x128) = 3;
            CHECK(mr_launch(m) == 0, "main menu REPLAY row: only the launch's first frame is ours");
        }
    }
    CHECK(mr_parse("# main menu\r\nmainrow_dx = -12.5\r\n MAINROW_DY=40\nmainrow_q=3\n", &dx, &dy) && dx == -12.5f && dy == 40,
          "main menu REPLAY row: vgdd2_ui.ini mainrow_dx / mainrow_dy read");
    dx = dy = 0;
    CHECK(!mr_parse("replays_x = 10\n", &dx, &dy) && dx == 0 && dy == 0, "main menu REPLAY row: the CPU button's keys are not ours");
    mr_parse("mainrow_dy = 99999", &dx, &dy);
    CHECK(dy == 0, "main menu REPLAY row: an offset off the screen is dropped");
    free(m);
}
