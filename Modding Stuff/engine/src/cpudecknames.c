/* ---- ours 2026-12-03 (tester add-on by Tristen): deck names on the CPU FIGHT screen for our own fighters (cpudecknames.c) ----
 * #included from vgdd2_engine.c after csleevesub.c (uses cpuversion.c's name table cv_name_of + CPU_* offsets, cpubutton.c's
 * CbParams / cb_sheet_ok / cb_box / cb_text, csleeve.c's cs_calls, egalt.c's eg_near_hook).
 *
 * User: our fighters' CPU decks should show their names instead of EASY / NORMAL / HARD / VERY HARD. The game has no deck
 * names: the four labels are text table/menu/fight_menu/fight_menu (ui_text table 0x97) section 10 keys 0..3
 * (EASY, NORMAL, HARD, VERY HARD). A CPU list entry (0xA0 bytes, menu+0x24F30) holds the character at +0xC and four recipe
 * headers at +0x10 + 0x24 * slot (slot 0 = VERY HARD ... 3 = EASY = achievement.tbb section 1 columns 7..10). They show at:
 *   - the "Change Difficulty" popup (update state 3, sub_1401F0A10), opened when a fighter is chosen: one item per slot whose
 *     recipe the screen's cache holds; item text = ui_text(0x97, 10, 3 - slot), the call at 0x1401F0C7E (r15 = that slot's
 *     recipe header, rbp - 0x10 = a copy of the entry). Our name goes into the item instead (a pointer the popup keeps).
 *   - the opponent panel: sprite 0x99 + slot (a picture of the word) in its frame 0x98, drawn by the screen's draw
 *     sub_1401ECEA0 with ui_sprite_draw at 0x1401EEF28 (r13 = the menu; slot = menu+0x254BC). The deck it shows is the one
 *     the fight takes: cpu_fight_build 0x1401EC696 reads the entry at menu+0x4CA0, slot menu+0x254BC (so a VERSION flip
 *     after the choice shows and fights the new version's deck). With our name the picture is not drawn and the name is
 *     drawn in the game's font (cb_text), centred on the picture's box, shrunk to fit, with a dark shadow.
 * Names come from vgdd2_cpu_versions.tsv "name" lines (cpuversion.c), keyed by (character, recipe): the author's fighters and
 * anything not listed keep the game's labels. */

#define CD_POPUP_CALL    0x1401F0C7Eull   /* call ui_text(0x97, 10, label) in the popup's slot loop */
#define CD_BADGE_CALL    0x1401EEF28ull   /* call ui_sprite_draw(params, ctx, sheet, 0x99 + slot, colour) */
#define CD_TEXT_FN       0x140280070ull   /* ui_text */
#define CD_SPRITE_FN     0x140043A20ull   /* ui_sprite_draw */
#define CD_M_PICKED      0x4CA0           /* menu: the chosen entry (-1 none) */
#define CD_M_SLOT        0x254BC          /* menu: the chosen slot (0 VERY HARD .. 3 EASY) */

typedef const wchar_t *(*CdTextFn)(uint32_t table, uint32_t sec, int32_t key);
typedef void (*CdSpriteFn)(const CbParams *p, void *ctx, void *sheet, int sprite, uint32_t colour);
typedef int (*CdDrawFn)(void *ctx, float cx, float cy, float bh, float bw, CvName *c, float op);
static CdTextFn cd_text_fn;              /* the self test swaps these three */
static CdSpriteFn cd_sprite_fn;
static int cd_draw_name(void *ctx, float cx, float cy, float bh, float bw, CvName *c, float op);
static CdDrawFn cd_draw_fn = cd_draw_name;
static int g_cd_popup, g_cd_badge, g_cd_logs;

/* the name for the entry's slot whose recipe header is at hdr */
static CvName *cd_name_at(const uint8_t *entry, const uint8_t *hdr)
{
    CvName *c = cv_nnames ? cv_name_of(*(const int32_t *)(entry + 0xC), *(const uint16_t *)hdr) : NULL;
    if (c && g_cd_logs < 12) { g_cd_logs++; elog("cpu deck names: character %d recipe %d -> %ls", c->chara, c->recipe, c->text); }
    return c;
}

static void cd_popup_cb(Regs *r)
{
    CvName *c = NULL;
    GUARDED("cpu deck names popup", c = cd_name_at((const uint8_t *)(r->rbp - 0x10), (const uint8_t *)r->r15));
    r->rax = c ? (uint64_t)c->text : (uint64_t)cd_text_fn((uint32_t)r->rcx, (uint32_t)r->rdx, (int32_t)r->r8);
    r->resume = (uint64_t)RVA(CD_POPUP_CALL + 5);
}

/* the name at height ~62 % of the picture's box, centred on it, shrunk to the room; 0 = not drawn (the font is not ready) */
static int cd_draw_name(void *ctx, float cx, float cy, float bh, float bw, CvName *c, float op)
{
    float h = bh * 0.62f, w;
    uint32_t a;
    if (h < 16) h = 16;
    if (c->wk <= 0) {                                /* measure once, invisibly (battlelog.c's way) */
        int m = cb_text(ctx, -4000, -4000, h, c->text, 0xFFFFFF00u);
        if (m <= 0) return 0;
        c->wk = (float)m / h;
    }
    w = c->wk * h;
    if (bw > 0 && w > bw) { h *= bw / w; w = bw; }
    a = (uint32_t)((op < 0 ? 0 : op > 1 ? 1 : op) * 255.0f + 0.5f);
    cb_text(ctx, cx - w / 2 + 2, cy - h / 2 + 2, h, c->text, (a * 3 / 4) & 0xFF);   /* shadow: black */
    cb_text(ctx, cx - w / 2, cy - h / 2, h, c->text, 0xFFFFFF00u | a);
    return 1;
}

/* the screen box (x0, y0, x1, y1) sprite i of sheet s gets with params p (screen = pos + pivot + (part - pivot) * scale) */
static int cd_screen_box(const CbParams *p, uint8_t *s, int i, float *out)
{
    float box[4], piv[2], sx = p->sx != 0 ? p->sx : 1.0f, sy = p->sy != 0 ? p->sy : 1.0f;
    if (!cb_sheet_ok(s, i) || !cb_box(s, i, box, piv)) return 0;
    out[0] = p->x + piv[0] + (box[0] - piv[0]) * sx;
    out[1] = p->y + piv[1] + (box[1] - piv[1]) * sy;
    out[2] = p->x + piv[0] + (box[2] - piv[0]) * sx;
    out[3] = p->y + piv[1] + (box[3] - piv[1]) * sy;
    return out[2] > out[0] && out[3] > out[1];
}

/* 1 = our name drawn in place of the slot picture */
static int cd_badge(const uint8_t *m, const CbParams *p, void *ctx, uint8_t *sheet, int sprite)
{
    int idx = *(const int32_t *)(m + CD_M_PICKED), n = *(const int32_t *)(m + CPU_COUNT), slot = *(const int32_t *)(m + CD_M_SLOT);
    const uint8_t *e = *(const uint8_t *const *)(m + CPU_ENTRIES), *x;
    float lb[4], fb[4], room;
    CvName *c;
    if (!cv_nnames || !e || idx < 0 || idx >= n || n > 256 || slot < 0 || slot > 3 || sprite != 0x99 + slot) return 0;
    x = e + (size_t)idx * CPU_ENTRY;
    if ((c = cd_name_at(x, x + 0x10 + 0x24 * slot)) == NULL || !cd_screen_box(p, sheet, sprite, lb)) return 0;
    room = lb[2] - lb[0];
    if (cd_screen_box(p, sheet, 0x98, fb) && (fb[2] - fb[0]) * 0.9f > room) room = (fb[2] - fb[0]) * 0.9f;   /* the frame's width */
    return cd_draw_fn(ctx, (lb[0] + lb[2]) / 2, (lb[1] + lb[3]) / 2, lb[3] - lb[1], room, c, p->opacity);
}

static void cd_badge_cb(Regs *r)
{
    const CbParams *p = (const CbParams *)r->rcx;
    int done = 0;
    GUARDED("cpu deck names panel", done = cd_badge((const uint8_t *)r->r13, p, (void *)r->rdx, (uint8_t *)r->r8, (int)r->r9));
    if (!done) cd_sprite_fn(p, (void *)r->rdx, (void *)r->r8, (int)r->r9, *(const uint32_t *)(r->rsp + 0x20));
    r->resume = (uint64_t)RVA(CD_BADGE_CALL + 5);
}

static void install_cpu_decknames(void)
{
    static const uint8_t pop_b[] = {0xBA, 0x0A, 0x00, 0x00, 0x00, 0xB9, 0x97, 0x00, 0x00, 0x00};   /* mov edx,10; mov ecx,0x97 */
    static const uint8_t badge_b[] = {0x45, 0x8B, 0x8D, 0xBC, 0x54, 0x02, 0x00, 0x41, 0x81, 0xC1, 0x99, 0x00, 0x00, 0x00};
    cd_text_fn = (CdTextFn)RVA(CD_TEXT_FN);
    cd_sprite_fn = (CdSpriteFn)RVA(CD_SPRITE_FN);
    g_cd_popup = !memcmp(RVA(CD_POPUP_CALL - 10), pop_b, sizeof pop_b) && cs_calls(CD_POPUP_CALL, CD_TEXT_FN) &&
                 eg_near_hook("cpu deck names popup", CD_POPUP_CALL, RVA(CD_POPUP_CALL), 5, cd_popup_cb);
    g_cd_badge = !memcmp(RVA(0x1401EEF07ull), badge_b, sizeof badge_b) && cs_calls(CD_BADGE_CALL, CD_SPRITE_FN) &&
                 eg_near_hook("cpu deck names panel", CD_BADGE_CALL, RVA(CD_BADGE_CALL), 5, cd_badge_cb);
    elog("cpu deck names: Change Difficulty popup %s, opponent panel %s (%d names)", g_cd_popup ? "on" : "OFF", g_cd_badge ? "on" : "OFF",
         cv_nnames);
}

/* ---- self test ------------------------------------------------------------------------------------------------------------ */
static const wchar_t *t_cd_text(uint32_t table, uint32_t sec, int32_t key) { return table == 0x97 && sec == 10 && key == 2 ? L"HARD" : L"?"; }
static int t_cd_sprites;
static void t_cd_sprite(const CbParams *p, void *ctx, void *sheet, int sprite, uint32_t colour)
{
    (void)p; (void)ctx; (void)sheet;
    if (sprite == 0x9A && colour == 0xFFFFFFFFu) t_cd_sprites++;
}
static float t_cd_drawn[4];
static CvName *t_cd_name;
static int t_cd_draw(void *ctx, float cx, float cy, float bh, float bw, CvName *c, float op)
{
    (void)ctx; (void)op;
    t_cd_drawn[0] = cx; t_cd_drawn[1] = cy; t_cd_drawn[2] = bh; t_cd_drawn[3] = bw; t_cd_name = c;
    return 1;
}

static void self_test_cpu_decknames(void)
{
    static const char tsv[] = "v\t1\t1\t1\t32\tORIGINAL\nname\t59\t297\tGoldenKnight\r\nname\t59\t723\tBattle Sisters\n"
                              "name\t1\t32\t\nname\t60\t730\t\xE5\x90\x8D\xE5\x89\x8D\nname\t59\t297\tGolden Knight\nai\t6297\n"
                              "name\t58\t726\tThis label is far too long for any button\n";
    uint8_t *m = (uint8_t *)calloc(1, CD_M_SLOT + 0x10), *e = (uint8_t *)calloc(2, CPU_ENTRY), buf[0x20 + CPU_ENTRY];
    uint8_t *sheet = (uint8_t *)calloc(1, 0x40), *gtsh = (uint8_t *)calloc(1, 0x200), *recs = (uint8_t *)calloc(0xA0, 12);
    CdTextFn t0 = cd_text_fn;
    CdSpriteFn s0 = cd_sprite_fn;
    CbParams p;
    Regs r;
    elog("self test: CPU deck names (cpudecknames.c)");
    CHECK(g_cd_popup && g_cd_badge && RVA(CD_POPUP_CALL)[0] == 0xE9 && RVA(CD_BADGE_CALL)[0] == 0xE9,
          "cpu deck names: popup item text and opponent panel picture hooked");
    CHECK(cv_parse(tsv) == 1 && cv_nai == 1 && cv_nnames == 3 && cv_name_of(59, 297) && !wcscmp(cv_name_of(59, 297)->text, L"Golden Knight") &&
          !wcscmp(cv_name_of(59, 723)->text, L"Battle Sisters") && !cv_name_of(1, 32) && !cv_name_of(58, 726) && !cv_name_of(59, 724) &&
          !wcscmp(cv_name_of(60, 730)->text, L"\x540D\x524D"),
          "cpu deck names: name lines parsed (UTF-8, a later line wins, empty / over 31 = the game's label), versions kept");
    if (m && e && sheet && gtsh && recs) {
        cd_text_fn = t_cd_text;
        cd_sprite_fn = t_cd_sprite;
        cd_draw_fn = t_cd_draw;
        /* the popup: rbp - 0x10 = the entry copy (character 59), r15 = slot 1's header (recipe 723) */
        memset(buf, 0, sizeof buf);
        *(int32_t *)(buf + 0xC) = 59;
        *(uint16_t *)(buf + 0x10 + 0x24) = 723;
        *(uint16_t *)(buf + 0x10 + 0x48) = 724;
        memset(&r, 0, sizeof r);
        r.rbp = (uint64_t)(buf + 0x10); r.r15 = (uint64_t)(buf + 0x10 + 0x24); r.rcx = 0x97; r.rdx = 10; r.r8 = 2;
        cd_popup_cb(&r);
        CHECK(r.rax == (uint64_t)cv_name_of(59, 723)->text && r.resume == (uint64_t)RVA(CD_POPUP_CALL + 5),
              "cpu deck names: popup item = 'Battle Sisters' for Tristen's recipe 723");
        r.r15 = (uint64_t)(buf + 0x10 + 0x48); r.resume = 0;
        cd_popup_cb(&r);
        CHECK(r.rax && !wcscmp((const wchar_t *)r.rax, L"HARD") && r.resume == (uint64_t)RVA(CD_POPUP_CALL + 5),
              "cpu deck names: a recipe without a name keeps the game's label");
        /* the panel: entry 1 chosen, slot 1 (HARD = picture 0x9A) at 100,50 200 x 40 in a 0x98 frame 300 wide */
        *(uint8_t **)(m + CPU_ENTRIES) = e;
        *(int32_t *)(m + CPU_COUNT) = 2;
        *(int32_t *)(m + CD_M_PICKED) = 1;
        *(int32_t *)(m + CD_M_SLOT) = 1;
        *(int32_t *)(e + CPU_ENTRY + 0xC) = 59;
        *(uint16_t *)(e + CPU_ENTRY + 0x10 + 0x24) = 723;
        memcpy(gtsh, "GTSH", 4); *(uint32_t *)(gtsh + 0xC) = 0xA0;
        *(uint8_t **)(sheet + 0x18) = gtsh; *(uint8_t **)(sheet + 0x20) = recs;
        *(uint32_t *)(recs + 12 * 0x9A) = 1; *(uint32_t *)(recs + 12 * 0x9A + 4) = 0x40;
        *(int16_t *)(gtsh + 0x40 + 8) = 100; *(int16_t *)(gtsh + 0x40 + 10) = 50;
        *(uint16_t *)(gtsh + 0x40 + 12) = 200; *(uint16_t *)(gtsh + 0x40 + 14) = 40;
        *(uint32_t *)(recs + 12 * 0x98) = 1; *(uint32_t *)(recs + 12 * 0x98 + 4) = 0x80;
        *(int16_t *)(gtsh + 0x80 + 8) = 40; *(int16_t *)(gtsh + 0x80 + 10) = 30;
        *(uint16_t *)(gtsh + 0x80 + 12) = 300; *(uint16_t *)(gtsh + 0x80 + 14) = 80;
        memset(&p, 0, sizeof p);
        p.x = 1000; p.y = 500; p.sx = 1; p.sy = 1; p.opacity = 1;
        memset(&r, 0, sizeof r);
        {
            uint32_t stack[16] = {0};
            stack[8] = 0xFFFFFFFFu;                                         /* [rsp + 0x20] = the colour */
            r.rsp = (uint64_t)stack;
            r.r13 = (uint64_t)m; r.rcx = (uint64_t)&p; r.r8 = (uint64_t)sheet; r.r9 = 0x9A;
            t_cd_sprites = 0; t_cd_name = NULL;
            cd_badge_cb(&r);
            CHECK(t_cd_sprites == 0 && t_cd_name == cv_name_of(59, 723) && t_cd_drawn[0] == 1200 && t_cd_drawn[1] == 570 &&
                  t_cd_drawn[2] == 40 && t_cd_drawn[3] == 270 && r.resume == (uint64_t)RVA(CD_BADGE_CALL + 5),
                  "cpu deck names: panel shows the name centred on the HARD picture's box (1200,570), room = 90 % of the frame");
            *(uint16_t *)(e + CPU_ENTRY + 0x10 + 0x24) = 999;            /* no name: the game's picture */
            t_cd_name = NULL;
            cd_badge_cb(&r);
            CHECK(t_cd_sprites == 1 && t_cd_name == NULL, "cpu deck names: panel without a name draws the game's picture");
            *(uint16_t *)(e + CPU_ENTRY + 0x10 + 0x24) = 723;
            *(int32_t *)(m + CD_M_PICKED) = -1;                           /* nothing chosen */
            cd_badge_cb(&r);
            CHECK(t_cd_sprites == 2 && t_cd_name == NULL, "cpu deck names: no chosen entry -> the game's picture");
        }
    }
    cd_text_fn = t0; cd_sprite_fn = s0; cd_draw_fn = cd_draw_name;
    cv_ngroups = 0; cv_nai = 0; cv_nnames = 0; g_cd_logs = 0;
    free(m); free(e); free(sheet); free(gtsh); free(recs);
}
