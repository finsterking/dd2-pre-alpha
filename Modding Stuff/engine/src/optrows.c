/* ---- v10.6.78 / v10.6.83: Options rows "Foiling", "Fight Music" (FIGHT) and "Menu Music", "Deck Editor Music",
 * "Shop Music" (GENERAL), each DD2 / DD1 ---------------------------------------------------------------------------------------
 * #included from vgdd2_engine.c right after fpsoption.c (whose index / set detours call or_get / or_set).
 * User 2026-11-10: "add a new setting so users can change between DD1 and DD2 Foiling ... a similar setting for Fight Music",
 * then "settings for ost such as Deck Editor OST, Lobby OST" (v10.6.83: in both games the lobby, room and online screens
 * play the MENU track, so "Menu Music" covers them; deck editor and shop have their own tracks).
 *
 * The Options screen (class Option, vtable 0x1407aff60) lists the rows of table/option/option.tbb section 1 (flat section
 * 0x10; 6 x int16 {item, tab, type, vis, sort order, setup page}) whose tab is the selected tab and vis != 2, sorted by
 * order. Only the screen's resource wrappers read that table (OptionRes *(0x140c61118), alive while the screen is open):
 *   option_tbb_count 0x140239690(res, sec)          -> 17 rows in section 0x10: we answer 17 + ours
 *   option_tbb_row   0x1402397d0(res, sec, idx)     -> rows 17+ are ours (static: the screen keeps the pointers)
 *   option_text      0x140239710(res, sec, key)     -> mbb section 1 = label, 3 = help line, by item: ours for 21-25
 *   option_item_draw 0x140234160(self, ctx, a3, rect, row, sel): type 0 shows OFF / ON (mbb section 4); ours show
 *                    DD2 / DD1 through the game's label + value drawer 0x1402343a0(..., row, text, sel)
 * Items 21-25 (type 0 = two choices toggled by either arrow) are past every switch of the game (0..0x12 / 0x14, ja
 * default), so its own code does nothing with them; fpsoption.c's index / set detours (option_index 0x140238590,
 * option_set 0x140239230) hand them to or_get / or_set. 21 Foiling / 22 Fight Music: FIGHT tab 1, order 7 / 8 (after
 * Difficulty); 23 Menu Music / 24 Deck Editor Music / 25 Shop Music: GENERAL tab 0, order 13-15 (the end of the list).
 * Values: g_options 0x140cfb760 (0x20 bytes, saved with SV_000 at body+0x68610) has padding at +0x13..+0x17 that no game
 * code reads or writes: +0x13 = Foiling, +0x14 = Fight Music (byte 1 = DD1), +0x15 = the menu music bits (1 Menu,
 * 2 Deck Editor, 4 Shop: set = DD1); +0x16 = Vintage Rules (ours v10.6.144, vintrules.c: 1 = NEW); +0x17 stays free. 0 = DD2 (a new save, the game's full reset).
 * The game copies all 32 bytes when it saves and loads, so the choices are saved with the other options when the player
 * answers "Save the settings?" with Yes. For that the screen's "anything changed?" 0x140235330, its snapshot at open
 * 0x140235860 and its "No" restore 0x140235600 learn the bytes, and Reset to Default 0x1402387c0 (tab, item or 0x15 =
 * the whole tab) sets them back to DD2. The game without the engine never reads the bytes.
 * Installed all or nothing (rows without the text hooks would draw empty text). */

#define OR_ITEM_FOIL   21
#define OR_ITEM_MUSIC  22
#define OR_ITEM_MENU   23
#define OR_ITEM_DECK   24
#define OR_ITEM_SHOP   25
#define OR_ITEM_VRULES 26            /* ours v10.6.144: Vintage Rules OLD / NEW (vintrules.c) */
#define OR_BYTE_FOIL   0x13
#define OR_BYTE_MUSIC  0x14
#define OR_BYTE_MENUS  0x15
#define OR_BYTE_VRULES 0x16
#define OR_SNAP_FIRST  0x13          /* the bytes our rows use: +0x13..+0x16 */
#define OR_SNAP_N      4
#define OR_SEC_ITEMS   0x10
#define OR_ROWS        6

/* option.tbb rows {item, tab, type, vis, order, setup page} */
static int16_t g_or_rows[OR_ROWS][6] = {
    {OR_ITEM_FOIL, 1, 0, 0, 7, 0},
    {OR_ITEM_MUSIC, 1, 0, 0, 8, 0},
    {OR_ITEM_MENU, 0, 0, 0, 13, 0},
    {OR_ITEM_DECK, 0, 0, 0, 14, 0},
    {OR_ITEM_SHOP, 0, 0, 0, 15, 0},
    {OR_ITEM_VRULES, 1, 0, 0, 9, 0},
};
/* where each row keeps its value: byte, bit mask (0 = the whole byte, 1 = DD1) */
static const struct { uint8_t byte, mask; } g_or_val[OR_ROWS] = {
    {OR_BYTE_FOIL, 0}, {OR_BYTE_MUSIC, 0}, {OR_BYTE_MENUS, 1}, {OR_BYTE_MENUS, 2}, {OR_BYTE_MENUS, 4},
    {OR_BYTE_VRULES, 0},
};
static uint8_t g_or_snap[OR_SNAP_N];
static int g_or_on;

typedef int (*OrCountFn)(void *res, int sec);
typedef const int16_t *(*OrRowFn)(void *res, int sec, int idx);
typedef const wchar_t *(*OrTextFn)(void *res, int sec, int key);
typedef void (*OrDrawFn)(void *self, void *ctx, void *a3, void *rect, const int16_t *row, uint8_t sel);
typedef void (*OrLabelValueFn)(void *self, void *ctx, void *a3, void *rect, const int16_t *row, const wchar_t *value,
                               uint8_t sel);
typedef void (*OrResetFn)(int tab, int item);
typedef void (*OrSelfFn)(void *self);
typedef uint8_t (*OrChangedFn)(void *self);
static OrCountFn or_count_orig;
static OrRowFn or_row_orig;
static OrTextFn or_text_orig;
static OrDrawFn or_draw_orig;
static OrResetFn or_reset_orig;
static OrSelfFn or_snap_orig, or_restore_orig;
static OrChangedFn or_changed_orig;

static volatile uint8_t *or_opts(void) { return (volatile uint8_t *)RVA(0x140cfb760); }
static int or_row_of(int item) { return item >= OR_ITEM_FOIL && item < OR_ITEM_FOIL + OR_ROWS ? item - OR_ITEM_FOIL : -1; }
static int or_is_item(int item) { return or_row_of(item) >= 0; }

static uint8_t or_get(int item)
{
    int r = or_row_of(item);
    uint8_t b;
    if (r < 0) return 0;
    b = or_opts()[g_or_val[r].byte];
    return (uint8_t)(g_or_val[r].mask ? (b & g_or_val[r].mask) != 0 : b == 1);
}

static void or_set(int item, int index)
{
    int r = or_row_of(item);
    volatile uint8_t *p;
    if (r < 0) return;
    p = or_opts() + g_or_val[r].byte;
    if (!g_or_val[r].mask) *p = (uint8_t)(index ? 1 : 0);
    else if (index) *p = (uint8_t)(*p | g_or_val[r].mask);
    else *p = (uint8_t)(*p & ~g_or_val[r].mask);
}

/* for the foil / music code: 1 = the player picked DD1 (read live: a toggle runs no settings_apply) */
static int dd1_foil(void) { return or_get(OR_ITEM_FOIL); }
static int dd1_music(void) { return or_get(OR_ITEM_MUSIC); }
static int dd1_menu_music(void) { return or_get(OR_ITEM_MENU); }
static int dd1_deck_music(void) { return or_get(OR_ITEM_DECK); }
static int dd1_shop_music(void) { return or_get(OR_ITEM_SHOP); }

/* language g_options+0xC: 0 jp, 1 en, 2 zhtw (Traditional), 3 zhch (Simplified); only glyphs the game's own text uses
 * (checked against every .mbb and the card text of that language) */
static const wchar_t *const g_or_text[4][OR_ROWS][2] = {
    {   /* jp: label, help */
        {L"\u30D5\u30A9\u30A4\u30EB", L"\u30AB\u30FC\u30C9\u306E\u30D5\u30A9\u30A4\u30EB\u8868\u793A\u3092\u8A2D\u5B9A\u3057\u307E\u3059"},
        {L"\u30D5\u30A1\u30A4\u30C8BGM", L"\u30D5\u30A1\u30A4\u30C8\u4E2D\u306EBGM\u3092\u8A2D\u5B9A\u3057\u307E\u3059"},
        {L"\u30E1\u30CB\u30E5\u30FCBGM", L"\u30E1\u30CB\u30E5\u30FC\u753B\u9762\u3084\u30ED\u30D3\u30FC\u306EBGM\u3092\u8A2D\u5B9A\u3057\u307E\u3059"},
        {L"\u30C7\u30C3\u30AD\u7DE8\u96C6BGM", L"\u30C7\u30C3\u30AD\u7DE8\u96C6\u4E2D\u306EBGM\u3092\u8A2D\u5B9A\u3057\u307E\u3059"},
        {L"\u30B7\u30E7\u30C3\u30D7BGM", L"\u30B7\u30E7\u30C3\u30D7\u306EBGM\u3092\u8A2D\u5B9A\u3057\u307E\u3059"},
        {L"\u30F4\u30A3\u30F3\u30C6\u30FC\u30B8\u30EB\u30FC\u30EB", L"\u30F4\u30A3\u30F3\u30C6\u30FC\u30B8\u306E\u30EB\u30FC\u30EB\u3092\u8A2D\u5B9A\u3057\u307E\u3059"},
    },
    {   /* en */
        {L"Foiling", L"Set the foil style of cards: DD2 or DD1."},
        {L"Fight Music", L"Set the music played during fights: DD2 or DD1."},
        {L"Menu Music", L"Set the music of the menus, online lobby and rooms: DD2 or DD1."},
        {L"Deck Editor Music", L"Set the music of the deck editor: DD2 or DD1."},
        {L"Shop Music", L"Set the music of the shop: DD2 or DD1."},
        {L"Vintage Rules", L"Set the rules of Vintage fights: OLD (as now) or NEW (current)."},
    },
    {   /* zhtw */
        {L"\u9583\u5361\u6548\u679C", L"\u8A2D\u5B9A\u5361\u7247\u7684\u9583\u5361\u6548\u679C"},
        {L"\u5C0D\u6230\u80CC\u666F\u97F3", L"\u8A2D\u5B9A\u6230\u9B25\u4E2D\u7684\u80CC\u666F\u97F3"},
        {L"\u9078\u55AE\u80CC\u666F\u97F3", L"\u8A2D\u5B9A\u9078\u55AE\u548C\u623F\u9593\u7684\u80CC\u666F\u97F3"},
        {L"\u5361\u7D44\u7DE8\u8F2F\u80CC\u666F\u97F3", L"\u8A2D\u5B9A\u5361\u7D44\u7DE8\u8F2F\u4E2D\u7684\u80CC\u666F\u97F3"},
        {L"\u5546\u5E97\u80CC\u666F\u97F3", L"\u8A2D\u5B9A\u5546\u5E97\u7684\u80CC\u666F\u97F3"},
        {L"Vintage Rules", L"Set the rules of Vintage fights: OLD (as now) or NEW (current)."},
    },
    {   /* zhch */
        {L"\u95EA\u5361\u6548\u679C", L"\u8BBE\u7F6E\u5361\u7247\u7684\u95EA\u5361\u6548\u679C"},
        {L"\u5BF9\u6218BGM", L"\u8BBE\u7F6E\u6218\u6597\u4E2D\u7684BGM"},
        {L"\u83DC\u5355BGM", L"\u8BBE\u7F6E\u83DC\u5355\u548C\u623F\u95F4\u7684BGM"},
        {L"\u5361\u7EC4\u7F16\u8F91BGM", L"\u8BBE\u7F6E\u5361\u7EC4\u7F16\u8F91\u4E2D\u7684BGM"},
        {L"\u5546\u5E97BGM", L"\u8BBE\u7F6E\u5546\u5E97\u7684BGM"},
        {L"Vintage Rules", L"Set the rules of Vintage fights: OLD (as now) or NEW (current)."},
    },
};

static const wchar_t *or_text_of(int sec, int key)
{
    int lang = or_opts()[0xC], r = or_row_of(key);
    if (lang < 0 || lang > 3) lang = 1;
    return g_or_text[lang][r < 0 ? 0 : r][sec == 3];
}

static int or_count_hook(void *res, int sec)
{
    int n = or_count_orig(res, sec);
    return sec == OR_SEC_ITEMS && n > 0 ? n + OR_ROWS : n;
}

static const int16_t *or_row_hook(void *res, int sec, int idx)
{
    if (sec == OR_SEC_ITEMS) {
        int base = or_count_orig(res, sec);
        if (base > 0 && idx >= base && idx < base + OR_ROWS) return g_or_rows[idx - base];
    }
    return or_row_orig(res, sec, idx);
}

static const wchar_t *or_text_hook(void *res, int sec, int key)
{
    if ((sec == 1 || sec == 3) && or_is_item(key)) return or_text_of(sec, key);
    return or_text_orig(res, sec, key);
}

static void or_draw_hook(void *self, void *ctx, void *a3, void *rect, const int16_t *row, uint8_t sel)
{
    if (row && or_is_item(row[0])) {
        ((OrLabelValueFn)RVA(0x1402343a0))(self, ctx, a3, rect, row, row[0] == OR_ITEM_VRULES ?
                                           (or_get(row[0]) ? L"NEW" : L"OLD") : or_get(row[0]) ? L"DD1" : L"DD2", sel);
        return;
    }
    or_draw_orig(self, ctx, a3, rect, row, sel);
}

/* Reset to Default of a tab (item 0x15) or of one row: our rows of that tab back to DD2 */
static void or_reset_ours(int tab, int item)
{
    int r;
    for (r = 0; r < OR_ROWS; r++)
        if (g_or_rows[r][1] == tab && (item == 0x15 || item == g_or_rows[r][0])) or_set(g_or_rows[r][0], 0);
}

static void or_reset_hook(int tab, int item)
{
    or_reset_orig(tab, item);
    or_reset_ours(tab, item);
}

static void or_snap_hook(void *self)
{
    int i;
    or_snap_orig(self);
    for (i = 0; i < OR_SNAP_N; i++) g_or_snap[i] = or_opts()[OR_SNAP_FIRST + i];
}

static void or_restore_hook(void *self)
{
    int i;
    or_restore_orig(self);
    for (i = 0; i < OR_SNAP_N; i++) or_opts()[OR_SNAP_FIRST + i] = g_or_snap[i];
}

static int or_differs(void)
{
    int i;
    for (i = 0; i < OR_SNAP_N; i++)
        if (or_opts()[OR_SNAP_FIRST + i] != g_or_snap[i]) return 1;
    return 0;
}

static uint8_t or_changed_hook(void *self)
{
    uint8_t c = or_changed_orig(self);
    return (uint8_t)(c || or_differs());
}

static void install_option_rows(void)
{
    static const uint8_t count_b[17] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20,
                                        0x48, 0x8D, 0x99, 0xA8, 0x00, 0x00, 0x00};
    static const uint8_t row_b[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                      0x57, 0x48, 0x83, 0xEC, 0x20};               /* also option_text */
    static const uint8_t draw_b[19] = {0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                       0x57, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xEC, 0x60};
    static const uint8_t reset_b[20] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10,
                                        0x48, 0x89, 0x74, 0x24, 0x20, 0x57, 0x48, 0x83, 0xEC, 0x50};
    static const uint8_t snap_b[18] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                       0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xD9};  /* also restore */
    static const uint8_t changed_b[15] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x55, 0x56, 0x57, 0x48, 0x83,
                                          0xEC, 0x20, 0x48, 0x8B, 0xE9};
    static const uint8_t lv_b[8] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74};      /* 0x1402343a0 */
    struct { uint8_t *site; const uint8_t *b; size_t n; } chk[] = {
        {RVA(0x140239690), count_b, sizeof count_b}, {RVA(0x1402397d0), row_b, sizeof row_b},
        {RVA(0x140239710), row_b, sizeof row_b}, {RVA(0x140234160), draw_b, sizeof draw_b},
        {RVA(0x1402387c0), reset_b, sizeof reset_b}, {RVA(0x140235860), snap_b, sizeof snap_b},
        {RVA(0x140235600), snap_b, sizeof snap_b}, {RVA(0x140235330), changed_b, sizeof changed_b},
        {RVA(0x1402343a0), lv_b, sizeof lv_b},
    };
    size_t i;
    for (i = 0; i < sizeof chk / sizeof chk[0]; i++)
        if (memcmp(chk[i].site, chk[i].b, chk[i].n) != 0) {
            elog("v10.6.78 Options rows (Foiling / music): unexpected bytes at %p, NOT installed", (void *)chk[i].site);
            return;
        }
    if (!fo_get_orig || !fo_set_orig) {
        elog("v10.6.78 Options rows (Foiling / music): the option index / set detours (fpsoption.c) are off, NOT installed");
        return;
    }
    or_count_orig = (OrCountFn)hook("option rows: count", RVA(0x140239690), count_b, sizeof count_b, (void *)or_count_hook);
    or_row_orig = (OrRowFn)hook("option rows: row", RVA(0x1402397d0), row_b, sizeof row_b, (void *)or_row_hook);
    or_text_orig = (OrTextFn)hook("option rows: text", RVA(0x140239710), row_b, sizeof row_b, (void *)or_text_hook);
    or_draw_orig = (OrDrawFn)hook("option rows: draw", RVA(0x140234160), draw_b, sizeof draw_b, (void *)or_draw_hook);
    or_reset_orig = (OrResetFn)hook("option rows: reset", RVA(0x1402387c0), reset_b, sizeof reset_b, (void *)or_reset_hook);
    or_snap_orig = (OrSelfFn)hook("option rows: snapshot", RVA(0x140235860), snap_b, sizeof snap_b, (void *)or_snap_hook);
    or_restore_orig = (OrSelfFn)hook("option rows: restore", RVA(0x140235600), snap_b, sizeof snap_b, (void *)or_restore_hook);
    or_changed_orig = (OrChangedFn)hook("option rows: changed", RVA(0x140235330), changed_b, sizeof changed_b,
                                        (void *)or_changed_hook);
    g_or_on = or_count_orig && or_row_orig && or_text_orig && or_draw_orig && or_reset_orig && or_snap_orig &&
              or_restore_orig && or_changed_orig;
    elog("v10.6.83 Options rows: Foiling %s, Fight Music %s, Menu Music %s, Deck Editor Music %s, Shop Music %s (%s)",
         dd1_foil() ? "DD1" : "DD2", dd1_music() ? "DD1" : "DD2", dd1_menu_music() ? "DD1" : "DD2",
         dd1_deck_music() ? "DD1" : "DD2", dd1_shop_music() ? "DD1" : "DD2", g_or_on ? "rows added" : "PARTLY hooked");
}

static void self_test_option_rows(void)
{
    volatile uint8_t *o = or_opts();
    uint8_t keep[OR_SNAP_N], lang0 = o[0xC], b4;
    int i, ok;
    for (i = 0; i < OR_SNAP_N; i++) keep[i] = o[OR_SNAP_FIRST + i];
    elog("v10.6.83 Options rows (Foiling, Fight Music, Menu / Deck Editor / Shop Music):");
    CHECK(g_or_on, "all eight hooks installed");
    for (i = 0; i < OR_SNAP_N; i++) o[OR_SNAP_FIRST + i] = 0;
    ok = 1;
    for (i = 0; i < OR_ROWS; i++) ok &= ((FoGetFn)RVA(FO_GET_SITE))(OR_ITEM_FOIL + i) == 0;
    CHECK(ok && !dd1_foil() && !dd1_music() && !dd1_menu_music() && !dd1_deck_music() && !dd1_shop_music(),
          "new save: every row DD2 (index 0)");
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_FOIL, 1);
    CHECK(o[OR_BYTE_FOIL] == 1 && dd1_foil() && !dd1_music() && ((FoGetFn)RVA(FO_GET_SITE))(OR_ITEM_FOIL) == 1,
          "set item 21 index 1 -> g_options+0x13 = 1 (DD1), music untouched");
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_MUSIC, 1);
    CHECK(o[OR_BYTE_MUSIC] == 1 && dd1_music(), "set item 22 index 1 -> g_options+0x14 = 1");
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_DECK, 1);
    CHECK(o[OR_BYTE_MENUS] == 2 && dd1_deck_music() && !dd1_menu_music() && !dd1_shop_music(), "item 24 -> +0x15 bit 2 only");
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_MENU, 1);
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_SHOP, 1);
    CHECK(o[OR_BYTE_MENUS] == 7 && ((FoGetFn)RVA(FO_GET_SITE))(OR_ITEM_SHOP) == 1, "items 23 / 25 -> bits 1 / 4");
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_DECK, 0);
    CHECK(o[OR_BYTE_MENUS] == 5 && !dd1_deck_music() && dd1_menu_music() && dd1_shop_music(), "item 24 off: bit 2 cleared only");
    ((FoSetFn)RVA(FO_SET_SITE))(OR_ITEM_FOIL, 0);
    CHECK(o[OR_BYTE_FOIL] == 0 && dd1_music(), "set item 21 index 0 -> DD2");
    o[OR_BYTE_FOIL] = 7;
    CHECK(!dd1_foil() && ((FoGetFn)RVA(FO_GET_SITE))(OR_ITEM_FOIL) == 0, "any other Foiling byte reads as DD2");
    o[OR_BYTE_FOIL] = 0;
    CHECK(!or_is_item(20) && !or_is_item(27) && or_is_item(25) && or_is_item(OR_ITEM_VRULES), "items 21-26 are ours, 20 / 27 not");
    b4 = o[4];
    o[4] = 1;
    CHECK(((FoGetFn)RVA(FO_GET_SITE))(4) == 1, "item 4 index still the game's");
    o[4] = b4;
    o[0xC] = 1;
    CHECK(wcscmp(or_text_hook(NULL, 1, OR_ITEM_FOIL), L"Foiling") == 0 &&
          wcscmp(or_text_hook(NULL, 1, OR_ITEM_MUSIC), L"Fight Music") == 0 &&
          wcscmp(or_text_hook(NULL, 1, OR_ITEM_DECK), L"Deck Editor Music") == 0 &&
          wcsncmp(or_text_hook(NULL, 3, OR_ITEM_MENU), L"Set the music of the menus", 26) == 0, "English labels and help lines");
    o[0xC] = 0;
    CHECK(or_text_hook(NULL, 1, OR_ITEM_FOIL)[0] == 0x30D5 && or_text_hook(NULL, 1, OR_ITEM_SHOP)[0] == 0x30B7, "Japanese labels");
    o[0xC] = 3;
    CHECK(or_text_hook(NULL, 1, OR_ITEM_FOIL)[0] == 0x95EA && or_text_hook(NULL, 1, OR_ITEM_MENU)[0] == 0x83DC,
          "Simplified Chinese labels (zhch = 3)");
    o[0xC] = 2;
    CHECK(or_text_hook(NULL, 1, OR_ITEM_FOIL)[0] == 0x9583 && or_text_hook(NULL, 1, OR_ITEM_MENU)[0] == 0x9078,
          "Traditional Chinese labels (zhtw = 2)");
    o[0xC] = 9;
    CHECK(wcscmp(or_text_hook(NULL, 1, OR_ITEM_FOIL), L"Foiling") == 0, "unknown language: English");
    o[0xC] = lang0;
    /* Reset to Default: our rows of that tab only */
    o[OR_BYTE_FOIL] = 1; o[OR_BYTE_MUSIC] = 1; o[OR_BYTE_MENUS] = 7;
    or_reset_ours(0, 0x15);
    CHECK(o[OR_BYTE_MENUS] == 0 && o[OR_BYTE_FOIL] == 1 && o[OR_BYTE_MUSIC] == 1, "reset GENERAL: the three music rows only");
    or_reset_ours(1, OR_ITEM_MUSIC);
    CHECK(o[OR_BYTE_MUSIC] == 0 && o[OR_BYTE_FOIL] == 1, "reset of one FIGHT row: that row only");
    or_reset_ours(1, 0x15);
    CHECK(o[OR_BYTE_FOIL] == 0, "reset FIGHT: Foiling too");
    /* snapshot / changed / restore through our own halves (the game's halves need the screen) */
    for (i = 0; i < OR_SNAP_N; i++) g_or_snap[i] = o[OR_SNAP_FIRST + i];
    CHECK(!or_differs(), "unchanged after the snapshot");
    o[OR_BYTE_MENUS] = 4;
    CHECK(or_differs(), "a toggle counts as a change (Save the settings? is asked)");
    for (i = 0; i < OR_SNAP_N; i++) o[OR_SNAP_FIRST + i] = g_or_snap[i];
    CHECK(!or_differs() && o[OR_BYTE_MENUS] == 0, "No puts the snapshot back");
    CHECK(g_or_rows[0][1] == 1 && g_or_rows[0][2] == 0 && g_or_rows[0][3] != 2 && g_or_rows[1][4] == 8 &&
          g_or_rows[2][1] == 0 && g_or_rows[4][4] == 15, "rows: FIGHT tab after Difficulty, GENERAL tab at the end, shown");
    for (i = 0; i < OR_SNAP_N; i++) o[OR_SNAP_FIRST + i] = keep[i];
}
