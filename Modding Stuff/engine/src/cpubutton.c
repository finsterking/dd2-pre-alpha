/* v10.6.82: the CPU FIGHT screen's REPLAYS button drawn by the game itself (included by vgdd2_engine.c after
 * resulthide.c; uses replay.c's state).
 *
 * User 2026-11-10: "i was more so talking about buttons like Replay in CPU Fight Screen" -> "Native + screenshots".
 * Until now replay.c drew the button with deckfilter.c's D3D11 overlay on top of the finished frame. Now it is a
 * header button like the deck list's "[C] Preview Deck": the game's 3-piece plate (ui/common/keyassign/key_button,
 * ui sheet 5: 2 / 3 / 4 = left end, 1-pixel middle, right end, 30 x 60 drawn at 48 high; 5 / 6 / 7 the red one under
 * the mouse), the keyboard key sheet's F8 (sprite 64, 36 x 36) and "Replays" in the game's font, drawn inside
 * menu::CpuFight's own draw step (vf31 0x1401EAF60, vtable slot 0x1407BBBA8) after the game's: it sits in the
 * screen's layer, so the screen's popups and fades cover it like the rest.
 * Clicks and F8 stay in replay.c (rp_on_message): this file hands it the button's box (rp_native_rect) every frame
 * it draws, and replay.c draws its old overlay button only when this file drew nothing in the last 250 ms (hook
 * not installed, art missing, a fault).
 * The keys: the device key sheets 0x140C8F110 are xbox / ps4 / ps5 / switch / keyboard (entries 0-4, loaded from the
 * paths at 0x140ACA270); ui_sheet_by_id 6 only ever gives a pad's (entry 0-3 by the pad type), the keyboard's comes
 * from 0x14027FE40 (entry 4). F8 shows with a pad too: the panel opens with F8 or a click only.
 * First seen in game 2026-11-10 ~17:41 (user screenshot): plate drawn, label far too big at text_h 46 (capitals ~34
 * px, 157 wide), F8 as text (entry 0 = xbox was read), the button on top of the screen's format plate (Standard /
 * Vintage, x 1645-1902 y 57-117): now left of it, the same height. Second look (~18:05): the keys are drawn
 * centred on their point (part byte +0x14, cb_box); lined up live from screenshots: plate 1432,57 205 x 60, F8 at
 * its own size 36 (+20,+12), "Replays" at 35 (+67, +1) like the deck list's header buttons.
 * Place and size: vgdd2_ui.ini next to VGDD2.exe when it exists (checked twice a second, read again when it
 * changes: lined up from screenshots of the running game), else the built-in values below. */

#define CB_DRAW        0x1401EAF60      /* menu::CpuFight vf31 (this, draw context) */
#define CB_VT_SLOT     0x1407BBBA8      /* vtable 0x1407BBAB0 + 31 * 8 */
#define CB_SPRITE      0x140043A20      /* ui_sprite_draw */
#define CB_SHEET       0x14027FFB0      /* ui_sheet_by_id */
#define CB_ALLOC       0x1403A41F0      /* game_alloc */
#define CB_TXT_CTOR    0x1403B8F40
#define CB_TXT_SET     0x1403B9D00
#define CB_TXT_DRAW    0x1403B92A0
#define CB_TXT_DTOR    0x1403B9040
#define CB_FONT_H      0x1403F7480
#define CB_FONTS       0x140BD1A00      /* font manager; +0x28 its fonts (0x60 B each, +0 = 1 registered), +0x1C count */
#define CB_KEYBOARD    0x14027FE40      /* () -> the keyboard key sheet (device key sheets entry 4) or NULL */
#define CB_SHEET_TABLE 0x140AC52C0      /* ui sheet table, 0x78 B per id: +0x40 kind (3 = per language), +0x48 holder */
#define CB_UI_MGR      0x140D10E20      /* the CPU FIGHT draw needs its +0x120 */
#define CB_INI         "vgdd2_ui.ini"

#define CB_LEFT  0x09                   /* text align: left, top at y (the game's own value) */

typedef struct CbParams { float x, y, sx, sy, rot, opacity; int32_t zero; uint32_t colour; } CbParams;
typedef void (*CbDrawFn)(uint8_t *menu, void *ctx);
typedef void (*CbSpriteFn)(const CbParams *p, void *ctx, void *sheet, int sprite, uint32_t colour);
typedef uint8_t *(*CbSheetFn)(int id);
typedef uint8_t *(*CbKeyboardFn)(void);
typedef void *(*CbAllocFn)(void);
typedef void (*CbTxtCtorFn)(void *obj, int a, int b, void *alloc);
typedef void (*CbTxtSetFn)(void *obj, const wchar_t *text, int a, int b);
typedef int (*CbTxtDrawFn)(void *obj, void *ctx, int x, int y, int a5, float sx, float sy, float rot, uint32_t colour,
                           int a10, int align, int a12);
typedef void (*CbTxtDtorFn)(void *obj);
typedef int (*CbFontHFn)(void *mgr, int font);

/* the button's place (1920 x 1080), pieces relative to its top-left */
typedef struct CbTune {
    float x, y, w, h;                   /* the plate */
    float key_dx, key_dy, key;          /* the F8 key (square) */
    float text_dx, text_dy, text_h;     /* "Replays": left edge, offset from centred, height */
    float fade_ms;                      /* fade in when the screen settles */
    int hover;                          /* 1 = the red plate under the mouse */
} CbTune;

static const CbTune cb_default = {1432, 57, 205, 60, 20, 12, 36, 67, 1, 35, 150, 1};
static CbTune cb_t;
static CbDrawFn cb_draw_orig;
static int cb_hooked, cb_logged, cb_fail_logged;
static int cb_font_h[4];                /* 0 = not read yet, -1 = missing */
static ULONGLONG cb_since;              /* when the button began to show (fade in) */
static ULONGLONG cb_ini_check;
static FILETIME cb_ini_time;
static DWORD cb_ini_size;
static int cb_ini_seen;                 /* 1 = the file was there at the last check */
static char cb_ini_path[MAX_PATH];

/* ---- vgdd2_ui.ini ------------------------------------------------------------------------------------------ */

/* "key = value" lines, # or ; comments; unknown keys are ignored. 1 = something was set */
static int cb_parse(const char *text, CbTune *t)
{
    static const struct { const char *key; size_t off; } fl[] = {
        {"replays_x", offsetof(CbTune, x)}, {"replays_y", offsetof(CbTune, y)},
        {"replays_w", offsetof(CbTune, w)}, {"replays_h", offsetof(CbTune, h)},
        {"replays_key_dx", offsetof(CbTune, key_dx)}, {"replays_key_dy", offsetof(CbTune, key_dy)},
        {"replays_key", offsetof(CbTune, key)}, {"replays_text_dx", offsetof(CbTune, text_dx)},
        {"replays_text_dy", offsetof(CbTune, text_dy)}, {"replays_text_h", offsetof(CbTune, text_h)},
        {"replays_fade_ms", offsetof(CbTune, fade_ms)},
    };
    const char *p = text;
    int any = 0;
    while (*p) {
        char key[40], *end;
        const char *e = p, *v;
        size_t n = 0, i;
        while (*e && *e != '\n') e++;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        while (p < e && n < sizeof key - 1 && (isalnum((unsigned char)*p) || *p == '_')) key[n++] = (char)tolower((unsigned char)*p++);
        key[n] = 0;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        if (n && p < e && *p == '=') {
            float f;
            v = p + 1;
            f = strtof(v, &end);
            if (end != v && end <= e) {
                for (i = 0; i < sizeof fl / sizeof fl[0]; i++)
                    if (!strcmp(key, fl[i].key)) { *(float *)((uint8_t *)t + fl[i].off) = f; any = 1; }
                if (!strcmp(key, "replays_hover")) { t->hover = f != 0; any = 1; }
            }
        }
        p = *e ? e + 1 : e;
    }
    /* sizes the drawing can live with */
    if (t->h < 8) t->h = 8;
    if (t->w < t->h) t->w = t->h;
    if (t->key < 0) t->key = 0;
    if (t->text_h < 4) t->text_h = 4;
    if (t->fade_ms < 0) t->fade_ms = 0;
    return any;
}

static void cb_tune_read(void)
{
    char buf[4096];
    FILE *f = NULL;
    size_t n;
    cb_t = cb_default;
    if (fopen_s(&f, cb_ini_path, "rb") != 0 || !f) { elog("cpu button: %s gone: built-in place", CB_INI); return; }
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    cb_parse(buf, &cb_t);
    elog("cpu button: %s read: plate %.1f,%.1f %.1fx%.1f key +%.1f+%.1f %.1f text +%.1f%+.1f h %.1f fade %.0f ms hover %d",
         CB_INI, cb_t.x, cb_t.y, cb_t.w, cb_t.h, cb_t.key_dx, cb_t.key_dy, cb_t.key, cb_t.text_dx, cb_t.text_dy,
         cb_t.text_h, cb_t.fade_ms, cb_t.hover);
}

/* twice a second: read the file again when it appeared, changed or went away */
static void cb_tune_poll(ULONGLONG now)
{
    WIN32_FILE_ATTRIBUTE_DATA a;
    int seen;
    if (!cb_ini_path[0] || now - cb_ini_check < 500) return;
    cb_ini_check = now;
    seen = GetFileAttributesExA(cb_ini_path, GetFileExInfoStandard, &a) != 0;
    if (seen && cb_ini_seen && !CompareFileTime(&a.ftLastWriteTime, &cb_ini_time) && a.nFileSizeLow == cb_ini_size) return;
    if (!seen && !cb_ini_seen) return;
    cb_ini_seen = seen;
    if (seen) { cb_ini_time = a.ftLastWriteTime; cb_ini_size = a.nFileSizeLow; }
    cb_tune_read();
}

/* ---- the game's sprites and text --------------------------------------------------------------------------- */

static int cb_sheet_ok(const uint8_t *s, int need)
{
    const uint8_t *gtsh = s && *(const uint8_t *const *)(s + 0x20) ? *(const uint8_t *const *)(s + 0x18) : NULL;
    return gtsh && memcmp(gtsh, "GTSH", 4) == 0 && (int)*(const uint32_t *)(gtsh + 0xC) > need;
}

static int cb_count(const uint8_t *s) { return (int)*(const uint32_t *)(*(const uint8_t *const *)(s + 0x18) + 0xC); }

/* ui sheet `id` (not 6) with more than `need` sprites, else NULL; ui_sheet_by_id reads its holder unchecked */
static uint8_t *cb_sheet(int id, int need)
{
    uint8_t *e = RVA(CB_SHEET_TABLE) + 0x78 * id, *s;
    if (*(int32_t *)(e + 0x40) == 3 || !*(uint8_t **)(e + 0x48)) return NULL;
    s = ((CbSheetFn)RVA(CB_SHEET))(id);
    return cb_sheet_ok(s, need) ? s : NULL;
}

/* the keyboard's key sheet (224 sprites, F8 = 64) whatever the device; 0x14027FE40 checks the entry, not that the
   list 0x140C8F110 exists */
static uint8_t *cb_keyboard(void)
{
    uint8_t *s;
    if (!*(uint8_t **)RVA(0x140C8F110)) return NULL;
    s = ((CbKeyboardFn)RVA(CB_KEYBOARD))();
    return cb_sheet_ok(s, 64) && cb_count(s) == 224 ? s : NULL;
}

/* the box (x0, y0, x1, y1) of what sprite i draws (its parts with a page) and its pivot; 0 = no such sprite.
   A part with byte +0x14 set is drawn centred on its x, y (the quad builder 0x1403B8490 turns it into quad flags
   0x1400): the keyboard key sheet's keys are (seen in game 2026-11-10: F8 asked at 1477,72 drew at 1462..1492) */
static int cb_box(const uint8_t *s, int i, float *box, float *piv)
{
    const uint8_t *gtsh = *(const uint8_t *const *)(s + 0x18), *rec = *(const uint8_t *const *)(s + 0x20) + 12 * i;
    uint32_t n, off, k;
    int any = 0;
    if (i < 0 || i >= cb_count(s)) return 0;
    n = *(const uint32_t *)rec;
    off = *(const uint32_t *)(rec + 4);
    if (n == 0 || n > 64) return 0;
    for (k = 0; k < n; k++) {
        const uint8_t *p = gtsh + off + 52 * k;
        float x = *(const int16_t *)(p + 8), y = *(const int16_t *)(p + 10);
        float w = *(const uint16_t *)(p + 12), h = *(const uint16_t *)(p + 14);
        if (*(const int32_t *)p < 0 || w <= 0 || h <= 0) continue;
        if (p[0x14]) { x -= w / 2; y -= h / 2; }
        if (!any || x < box[0]) box[0] = x;
        if (!any || y < box[1]) box[1] = y;
        if (!any || x + w > box[2]) box[2] = x + w;
        if (!any || y + h > box[3]) box[3] = y + h;
        any = 1;
    }
    piv[0] = *(const int16_t *)(rec + 8);
    piv[1] = *(const int16_t *)(rec + 10);
    return any;
}

/* draw parameters that put `box` (sprite pivot `piv`) on X, Y, W, H: the game scales around the pivot,
   screen = pos + pivot + (part - pivot) * scale (sheet_sprite_draw 0x1403B7630) */
static void cb_place(const float *box, const float *piv, float X, float Y, float W, float H, CbParams *p)
{
    memset(p, 0, sizeof *p);
    p->sx = W / (box[2] - box[0]);
    p->sy = H / (box[3] - box[1]);
    p->x = X - piv[0] - (box[0] - piv[0]) * p->sx;
    p->y = Y - piv[1] - (box[1] - piv[1]) * p->sy;
    p->opacity = 1.0f;
}

static int cb_put(void *ctx, uint8_t *s, int i, float X, float Y, float W, float H, uint32_t colour)
{
    float box[4], piv[2];
    CbParams p;
    if (!s || W <= 0 || H <= 0 || !cb_box(s, i, box, piv)) return 0;
    cb_place(box, piv, X, Y, W, H, &p);
    p.colour = colour;
    ((CbSpriteFn)RVA(CB_SPRITE))(&p, ctx, s, i, 0xFFFFFFFFu);
    return 1;
}

static int cb_fh(int font)
{
    if (font < 0 || font > 3) return -1;
    if (!cb_font_h[font]) {
        uint8_t *mgr = RVA(CB_FONTS), *arr = *(uint8_t **)(mgr + 0x28);
        int h;
        if (!arr || *(int32_t *)(mgr + 0x1C) <= 0) return -1;              /* not loaded yet: ask again next time */
        if (font >= *(int32_t *)(mgr + 0x1C) || *(int32_t *)(arr + 0x60 * font) != 1) { cb_font_h[font] = -1; return -1; }
        h = ((CbFontHFn)RVA(CB_FONT_H))(mgr, font);
        cb_font_h[font] = h > 0 ? h : -1;
    }
    return cb_font_h[font];
}

/* the smallest font at least `h` high (scaled down = sharp), else the biggest */
static int cb_font_for(float h)
{
    int f, best = -1;
    for (f = 0; f < 4; f++) {
        int fh = cb_fh(f);
        if (fh <= 0) continue;
        best = f;
        if (fh >= h * 0.95f) break;
    }
    return best;
}

/* s at height h, top-left at (x, y); returns the game's width (layout units) */
static int cb_text(void *ctx, float x, float y, float h, const wchar_t *s, uint32_t colour)
{
    __declspec(align(16)) uint8_t obj[0x200];       /* the game's TextObj uses up to +0xD0 */
    int f = cb_font_for(h), w;
    float k;
    if (f < 0 || !s[0]) return 0;
    k = h / (float)cb_fh(f);
    memset(obj, 0, sizeof obj);
    ((CbTxtCtorFn)RVA(CB_TXT_CTOR))(obj, 0, 0, ((CbAllocFn)RVA(CB_ALLOC))());
    *(int32_t *)(obj + 0x20) = f;
    ((CbTxtSetFn)RVA(CB_TXT_SET))(obj, s, 1, 0);
    w = ((CbTxtDrawFn)RVA(CB_TXT_DRAW))(obj, ctx, (int)(x + 0.5f), (int)(y + 0.5f), 0, k, k, 0.0f, colour, -1, CB_LEFT, 0);
    ((CbTxtDtorFn)RVA(CB_TXT_DTOR))(obj);
    return w;
}

/* ---- the button -------------------------------------------------------------------------------------------- */

/* the game drew the screen this frame (its own early returns in 0x1401EAF60) and replay.c shows the button */
static int cb_should_draw(uint8_t *m)
{
    uint8_t *ui = *(uint8_t **)RVA(CB_UI_MGR);
    if (!m || m != rp_cpu_menu || !rp_menu_visible() || rp_bar_visible()) return 0;
    if (!m[0x108] || !ui || !ui[0x120]) return 0;
    if (rp_task_alive && rp_task_alive(m + 0x49E8)) return 0;
    return 1;
}

static void cb_draw(uint8_t *m, void *ctx)
{
    static const wchar_t label[] = L"Replays";
    uint8_t *kb, *keys;
    ULONGLONG now = GetTickCount64();
    float x, y, w, h, cap, mx, my, a;
    int hot, red, tw;
    uint32_t col;
    cb_tune_poll(now);
    if (!ctx || !cb_should_draw(m)) { cb_since = 0; return; }
    kb = cb_sheet(5, 7);
    if (!kb || cb_fh(0) <= 0) {
        if (!cb_fail_logged) {
            cb_fail_logged = 1;
            elog("cpu button: game art or fonts missing (key_button %p, font %d): the overlay draws REPLAYS", (void *)kb, cb_fh(0));
        }
        return;
    }
    if (!cb_since) cb_since = now;
    keys = cb_keyboard();
    x = cb_t.x; y = cb_t.y; w = cb_t.w; h = cb_t.h;
    cap = 30.0f * h / 60.0f;                        /* the end pieces keep their shape */
    a = cb_t.fade_ms > 0 ? (float)(now - cb_since) / cb_t.fade_ms : 1.0f;
    if (a > 1) a = 1;
    col = 0xFFFFFF00u | (uint32_t)(a * 255.0f + 0.5f);
    hot = !rp_panel && rp_mouse(&mx, &my) && mx >= x && mx <= x + w && my >= y && my <= y + h;
    red = cb_t.hover && !rp_panel && (hot || rp_press == RP_HIT_OPEN);
    cb_put(ctx, kb, red ? 5 : 2, x, y, cap, h, col);
    cb_put(ctx, kb, red ? 6 : 3, x + cap, y, w - 2 * cap, h, col);
    cb_put(ctx, kb, red ? 7 : 4, x + w - cap, y, cap, h, col);
    if (!(keys && cb_put(ctx, keys, 64, x + cb_t.key_dx, y + cb_t.key_dy, cb_t.key, cb_t.key, col)))
        cb_text(ctx, x + cb_t.key_dx, y + h / 2 - cb_t.text_h * 0.3f, cb_t.text_h * 0.6f, L"F8", col);
    tw = cb_text(ctx, x + cb_t.text_dx, y + h / 2 - cb_t.text_h / 2 + cb_t.text_dy, cb_t.text_h, label, col);
    rp_native_rect[0] = x; rp_native_rect[1] = y; rp_native_rect[2] = x + w; rp_native_rect[3] = y + h;
    rp_native_tick = now;
    if (!cb_logged) {
        cb_logged = 1;
        elog("cpu button: first frame drawn by the game (CpuFight %p, keys %s, fonts %d/%d/%d/%d px, label width %d)",
             (void *)m, keys ? "keyboard F8" : "text", cb_fh(0), cb_fh(1), cb_fh(2), cb_fh(3), tw);
    }
}

static void cb_draw_hook(uint8_t *m, void *ctx)
{
    cb_draw_orig(m, ctx);
    GUARDED("cpu button", cb_draw(m, ctx));
}

/* the call sites' first bytes, as the game ships them; the vtable slot still the game's (or, after install, ours) */
static void lr_cpu_draw_hook(uint8_t *m, void *ctx);   /* v10.6.105 logscreen.c (the replay screen) */
static int cb_sites_ok(int installed_ok)
{
    static const struct { uint64_t va; uint8_t n, b[17]; } sites[] = {
        {CB_DRAW, 17, {0x48, 0x89, 0x74, 0x24, 0x20, 0x57, 0x48, 0x83, 0xec, 0x70, 0x80, 0xb9, 0x08, 0x01, 0x00, 0x00, 0x00}},
        {CB_SPRITE, 10, {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x6c, 0x24, 0x10}},
        {CB_SHEET, 12, {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x63, 0xc1, 0x48, 0x6b, 0xd8}},
        {CB_ALLOC, 4, {0x48, 0x83, 0xec, 0x28}},
        {CB_TXT_CTOR, 10, {0x48, 0x89, 0x5c, 0x24, 0x08, 0x57, 0x48, 0x83, 0xec, 0x40}},
        {CB_TXT_SET, 12, {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x6c, 0x24, 0x18, 0x48, 0x89}},
        {CB_TXT_DRAW, 11, {0x48, 0x83, 0xec, 0x78, 0x8b, 0x84, 0x24, 0xa0, 0x00, 0x00, 0x00}},
        {CB_TXT_DTOR, 11, {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57}},
        {CB_FONT_H, 11, {0x48, 0x63, 0xc2, 0x48, 0x8d, 0x14, 0x40, 0x48, 0x8b, 0x41, 0x28}},
        {CB_KEYBOARD, 12, {0x48, 0x8b, 0x0d, 0xc9, 0xf2, 0xa0, 0x00, 0xba, 0x04, 0x00, 0x00, 0x00}},
        {0x14028E840, 12, {0x80, 0x79, 0x0c, 0x00, 0x74, 0x2a, 0x85, 0xd2, 0x78, 0x26, 0x3b, 0x51}},
    };
    size_t i;
    for (i = 0; i < sizeof sites / sizeof sites[0]; i++)
        if (memcmp(RVA(sites[i].va), sites[i].b, sites[i].n) != 0) return 0;
    return *(uint8_t **)RVA(CB_VT_SLOT) == RVA(CB_DRAW) ||
           (installed_ok && (*(void **)RVA(CB_VT_SLOT) == (void *)cb_draw_hook ||
                             *(void **)RVA(CB_VT_SLOT) == (void *)lr_cpu_draw_hook));   /* v10.6.105 wraps ours */
}

static void install_cpu_button(void)
{
    void **slot = (void **)RVA(CB_VT_SLOT);
    char *slash;
    DWORD old;
    cb_t = cb_default;
    if (GetModuleFileNameA(NULL, cb_ini_path, MAX_PATH) && (slash = strrchr(cb_ini_path, '\\')) != NULL)
        strcpy_s(slash + 1, MAX_PATH - (slash + 1 - cb_ini_path), CB_INI);
    else
        cb_ini_path[0] = 0;
    if (!rp_hooked || !rp_overlay) { elog("cpu button: replay menu hook or overlay missing: no REPLAYS button in the screen"); return; }
    if (!cb_sites_ok(0)) { elog("cpu button: unexpected bytes at a call site: REPLAYS stays an overlay"); return; }
    if (!VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) { elog("cpu button: vtable not writable"); return; }
    cb_draw_orig = (CbDrawFn)*slot;
    *slot = (void *)cb_draw_hook;
    VirtualProtect(slot, sizeof *slot, old, &old);
    cb_hooked = 1;
    elog("cpu button: CpuFight draw wrapped (vtable slot 31): the game draws REPLAYS (place from %s when it exists)", CB_INI);
}

/* ---- self test --------------------------------------------------------------------------------------------- */

static int t_cb_orig_calls;
static void t_cb_orig(uint8_t *m, void *ctx) { (void)m; (void)ctx; t_cb_orig_calls++; }

static void self_test_cpu_button(void)
{
    float box[4] = {0, 0, 30, 60}, piv[2] = {15, 30}, r[4];
    CbParams p;
    CbTune t = cb_default;
    CbDrawFn orig0 = cb_draw_orig;
    float sx0, sy0, sx1, sy1;
    elog("cpu button self test");
    CHECK(cb_sites_ok(1), "cpu button: CpuFight draw is vtable slot 31; sprite, sheet, text, font and key sheet calls are in the exe");
    CHECK(cb_hooked && (*(void **)RVA(CB_VT_SLOT) == (void *)cb_draw_hook || *(void **)RVA(CB_VT_SLOT) == (void *)lr_cpu_draw_hook) &&
          cb_draw_orig == (CbDrawFn)RVA(CB_DRAW),
          "cpu button: installed (the game's draw first, then REPLAYS)");
    CHECK(sizeof(CbParams) == 0x20, "cpu button: draw parameters are 0x20 bytes like the game's");
    /* the red end piece (pivot 15, 30) put on the plate's left end at 0.8 */
    cb_place(box, piv, 1689, 38, 24, 48, &p);
    sx0 = p.x + piv[0] + (box[0] - piv[0]) * p.sx; sy0 = p.y + piv[1] + (box[1] - piv[1]) * p.sy;
    sx1 = p.x + piv[0] + (box[2] - piv[0]) * p.sx; sy1 = p.y + piv[1] + (box[3] - piv[1]) * p.sy;
    CHECK(fabsf(sx0 - 1689) < 0.01f && fabsf(sy0 - 38) < 0.01f && fabsf(sx1 - 1713) < 0.01f && fabsf(sy1 - 86) < 0.01f &&
          fabsf(p.sx - 0.8f) < 1e-5f && p.opacity == 1.0f, "cpu button: a sprite's box lands on the target (scaled around its pivot)");
    {   /* a fake sheet: sprite 0 a top-left part 30 x 60, sprite 1 a centred key part 36 x 36 (byte +0x14 = 1) */
        static uint8_t gtsh[16 + 2 * 52], recs[24], sheet[0x28];
        float b0[4], p0[2];
        memset(gtsh, 0, sizeof gtsh); memset(recs, 0, sizeof recs); memset(sheet, 0, sizeof sheet);
        memcpy(gtsh, "GTSH", 4); *(uint32_t *)(gtsh + 12) = 2;
        *(uint32_t *)recs = 1; *(uint32_t *)(recs + 4) = 16;
        *(uint32_t *)(recs + 12) = 1; *(uint32_t *)(recs + 16) = 16 + 52;
        *(uint16_t *)(gtsh + 16 + 12) = 30; *(uint16_t *)(gtsh + 16 + 14) = 60;
        *(uint16_t *)(gtsh + 68 + 12) = 36; *(uint16_t *)(gtsh + 68 + 14) = 36; gtsh[68 + 0x14] = 1;
        *(uint8_t **)(sheet + 0x18) = gtsh; *(uint8_t **)(sheet + 0x20) = recs;
        CHECK(cb_sheet_ok(sheet, 1) && cb_box(sheet, 0, b0, p0) && b0[0] == 0 && b0[1] == 0 && b0[2] == 30 && b0[3] == 60,
              "cpu button: a top-left part's box is where it is");
        CHECK(cb_box(sheet, 1, b0, p0) && b0[0] == -18 && b0[1] == -18 && b0[2] == 18 && b0[3] == 18,
              "cpu button: a centred part (byte +0x14, the keyboard keys) is boxed around its point");
        cb_place(b0, p0, 1452, 69, 36, 36, &p);
        CHECK(p.x == 1470 && p.y == 87 && p.sx == 1.0f, "cpu button: so F8 asked at 1452,69 is drawn from its centre 1470,87");
    }
    /* vgdd2_ui.ini */
    CHECK(cb_parse("# REPLAYS\r\nreplays_x = 1500.5\r\n  REPLAYS_W=200\nreplays_text_dy = -3 ; up\nreplays_hover=0\nnonsense\nreplays_key=\n", &t) &&
          t.x == 1500.5f && t.w == 200 && t.text_dy == -3 && t.hover == 0 && t.y == cb_default.y && t.key == cb_default.key,
          "cpu button: vgdd2_ui.ini lines read (case, spaces, comments, CRLF; junk and empty values ignored)");
    t = cb_default;
    CHECK(!cb_parse("", &t) && !memcmp(&t, &cb_default, sizeof t), "cpu button: an empty file keeps the built-in place");
    t = cb_default;
    cb_parse("replays_h = 2\nreplays_w = 1\nreplays_text_h = 0\nreplays_fade_ms = -5", &t);
    CHECK(t.h == 8 && t.w == 8 && t.text_h == 4 && t.fade_ms == 0, "cpu button: sizes the drawing cannot use are raised");
    CHECK(cb_default.x + cb_default.w <= 1920 && cb_default.y + cb_default.h <= 1080 && cb_default.text_dx > cb_default.key_dx + cb_default.key,
          "cpu button: the built-in place is on the screen and the label starts after the key");
    CHECK(cb_default.x + cb_default.w < 1645, "cpu button: the built-in place is left of the screen's format plate (x 1645-1902)");
    CHECK(cb_keyboard() == NULL, "cpu button: no keyboard key sheet before the game loads it (0x14027FE40 checks the list)");
    /* the hook: no draw context = only the game's draw */
    cb_draw_orig = t_cb_orig; t_cb_orig_calls = 0;
    rp_native_tick = 0;
    cb_draw_hook(NULL, NULL);
    CHECK(t_cb_orig_calls == 1 && rp_native_tick == 0, "cpu button: the game's draw always runs; nothing drawn without the screen");
    cb_draw_orig = orig0;
    /* replay.c: the overlay button steps aside while the game draws REPLAYS, and the click box is the game's */
    memset(rp_rect, 0, sizeof rp_rect);
    rp_native_rect[0] = 1700; rp_native_rect[1] = 40; rp_native_rect[2] = 1870; rp_native_rect[3] = 88;
    rp_native_tick = GetTickCount64();
    rp_draw_open_button(-1000, -1000);
    memcpy(r, rp_rect[RP_HIT_OPEN], sizeof r);
    CHECK(r[0] == 1700 && r[1] == 40 && r[2] == 1870 && r[3] == 88 && rp_hit(1800, 60) == RP_HIT_OPEN && rp_hit(1680, 60) < 0,
          "cpu button: clicks go to the game-drawn button's box (the overlay button is not drawn)");
    rp_native_tick = 0;
    memset(rp_rect, 0, sizeof rp_rect);
}
