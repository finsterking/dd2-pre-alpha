/* ---- v10.6.78: Fight Music DD1 = Dear Days 1's fight tracks ---------------------------------------------------------------
 * #included from vgdd2_engine.c after optrows.c (dd1_music() = Options > FIGHT > Fight Music is DD1).
 *
 * How Dear Days 2 plays fight music: fight_bgm_change 0x140123f90(music object, kind 1-4, player) picks a key
 * (0x1000000 + snddata_win section 0 id): kind 1 once per fight at fight_update state 2 (FIGHT1-4 0x17-0x1A drawn with
 * fight_rand_a, or LAST_FIGHT 0x21), kinds 2-4 the vanguard nation's track 1-3 from fight_common.tbb section 0 (grade 3+
 * ride / stride, stand phase at the opponent's last damage, Chara Link). It stops the old channel and calls
 * bgm_play 0x140076bc0(channel, key, fade 6, 0) at 0x14012442c (returns to 0x140124431); the turn-end restore after a
 * Chara Link replays the previous key at 0x1401244e9 (-> 0x1401244ee); the result jingles WINNER 0x28 / LOSER 0x22 are
 * bgm_play(0, key, 0, 0) at 0x14018c2a7 / 0x14018c31c (-> 0x14018c2ac / 0x14018c321). bgm_play looks the key up in the
 * row list registered at boot (pointer 0x14d31bca8, int count 0x14d31bcb8, 76-byte rows {u32 key, char name[64], u32
 * volume %, u32 0}) and plays "sound/bgm/" + name (RIFF PCM WAV with an smpl loop) from the archive.
 *
 * Dear Days 1 has the same player and format: its 18 fight tracks are copied unchanged into the archive as
 * sound/bgm/BGM_DD1_<NAME>.wav (modding/dd1music.py; the package carries them) and get rows with keys 0x1000080 | DD1 id,
 * added in memory to the game's list. bgm_play is detoured: only when it is called from those four places and the
 * option says DD1, the key becomes its Dear Days 1 counterpart (FIGHT1-3 -> DD1 FIGHT1-3, FIGHT4 -> one of them picked
 * here, LAST_FIGHT, WINNER, LOSER, each nation's track 1 -> DD1 track 1, tracks 2 / 3 -> DD1 track 2; DD1 has no
 * track 3 and no DRAW jingle: DRAW stays). Nothing else changes: the fight still draws its random number, and the music
 * object keeps Dear Days 2's keys, so its skip / priority / LAST_FIGHT lock / restore rules work as before. Pure sound,
 * so players, spectators and replays may each use either setting. A track whose row or file is missing plays the
 * Dear Days 2 one. The option is read at every call: a change applies from the next track. */

#define FM_PLAY_SITE   0x140076bc0
#define FM_ROWS_PTR    0x14d31bca8
#define FM_ROWS_COUNT  0x14d31bcb8
#define FM_ROW_SIZE    76
#define FM_VOLUME      51            /* Dear Days 1's tracks are ~5.7 dB louder than Dear Days 2's (BS.1770: -20.2 vs -25.9
                                        LUFS; -5.8 dB = 51 %; v10.6.78 used 56 %) */
#define FM_IFNEW_SITE  0x140076c60   /* v10.6.83: bgm_play_if_new(channel, key, fade, 0): plays only when the channel's key
                                        differs (menus; DeckMenu calls it every frame) */
#define FM_SOUND_ON    0x140bff1d0   /* int: 0 = no sound device (bgm_play / if_new return 0 without playing) */
#define FM_KEY(id)     (0x1000000u | (id))

typedef int64_t (*FmPlayFn)(int ch, int key, int fade, int a4);
static FmPlayFn fm_play_orig;

static const struct { uint8_t id; const char *name; } g_fm_tracks[] = {
    {0x87, "BGM_DD1_FIGHT1.wav"}, {0x88, "BGM_DD1_FIGHT2.wav"}, {0x89, "BGM_DD1_FIGHT3.wav"},
    {0x8a, "BGM_DD1_WINNER.wav"}, {0x8b, "BGM_DD1_LOSER.wav"}, {0x8c, "BGM_DD1_LAST_FIGHT.wav"},
    {0x8d, "BGM_DD1_DRAGON1.wav"}, {0x8e, "BGM_DD1_DRAGON2.wav"}, {0x8f, "BGM_DD1_ANIMAL1.wav"},
    {0x90, "BGM_DD1_ANIMAL2.wav"}, {0x91, "BGM_DD1_DARKNESS1.wav"}, {0x92, "BGM_DD1_DARKNESS2.wav"},
    {0x93, "BGM_DD1_DEMONS1.wav"}, {0x94, "BGM_DD1_DEMONS2.wav"}, {0x95, "BGM_DD1_KNIGHT1.wav"},
    {0x96, "BGM_DD1_KNIGHT2.wav"}, {0x97, "BGM_DD1_FLOWER1.wav"}, {0x98, "BGM_DD1_FLOWER2.wav"},
    /* v10.6.83: menu music (DD1 ids 0x00 TITLE, 0x01 MENU, 0x04 SHOP, 0x06 DECKEDIT) */
    {0x80, "BGM_DD1_TITLE.wav"}, {0x81, "BGM_DD1_MENU.wav"}, {0x84, "BGM_DD1_SHOP.wav"}, {0x86, "BGM_DD1_DECKEDIT.wav"},
};
#define FM_TRACKS ((int)(sizeof g_fm_tracks / sizeof g_fm_tracks[0]))

/* Dear Days 2 id -> Dear Days 1 track (0 = keep) */
static uint8_t fm_dd1_of(int id)
{
    switch (id) {
    case 0x17: return 0x87;  case 0x18: return 0x88;  case 0x19: return 0x89;             /* FIGHT1-3 */
    case 0x21: return 0x8c;  case 0x28: return 0x8a;  case 0x22: return 0x8b;             /* LAST_FIGHT, WINNER, LOSER */
    case 0x13: return 0x8d;  case 0x14: case 0x15: return 0x8e;                           /* DRAGON 1 / 2-3 */
    case 0x0c: return 0x91;  case 0x0d: case 0x0e: return 0x92;                           /* DARKNESS */
    case 0x10: return 0x93;  case 0x11: case 0x12: return 0x94;                           /* DEMONS */
    case 0x1e: return 0x95;  case 0x1f: case 0x20: return 0x96;                           /* KNIGHT */
    case 0x09: return 0x8f;  case 0x0a: case 0x0b: return 0x90;                           /* ANIMAL */
    case 0x1b: return 0x97;  case 0x1c: case 0x1d: return 0x98;                           /* FLOWER */
    }
    return 0;
}

enum { FM_SITE_CHANGE, FM_SITE_RESTORE, FM_SITE_WIN, FM_SITE_LOSE, FM_SITES };
static const uint64_t g_fm_ret[FM_SITES] = {0x140124431, 0x1401244ee, 0x14018c2ac, 0x14018c321};
static int g_fm_site_ok[FM_SITES];
static uint8_t *g_fm_rows;           /* our copy of the game's row list + the Dear Days 1 rows */
static uint8_t g_fm_fight4;          /* the DD1 track FIGHT4 plays in this fight */
static uint32_t g_fm_rand = 0x9E3779B9u;
static int g_fm_swaps;
static uint32_t g_fm_bad;            /* v10.6.83: DD1 keys 0x80-0x9F that failed to play this session (bit id - 0x80) */
static FmPlayFn fm_ifnew_orig;

/* v10.6.83: menu music by key (each key belongs to one context in both games): MENU 0x25 = main menu, fight menus,
 * online lobby / rooms, deck list (+ TITLE 0x27 with it), DECKEDIT 0x0F = deck editor, SHOP 0x26 = shop */
static int fm_menu_map(int key)
{
    uint8_t d = 0;
    switch (key) {
    case 0x1000025: d = dd1_menu_music() ? 0x81 : 0; break;
    case 0x1000027: d = dd1_menu_music() ? 0x80 : 0; break;
    case 0x100000f: d = dd1_deck_music() ? 0x86 : 0; break;
    case 0x1000026: d = dd1_shop_music() ? 0x84 : 0; break;
    }
    if (!d || (g_fm_bad >> (d - 0x80) & 1)) return key;
    return (int)FM_KEY(d);
}

static void fm_mark_bad(int mapped, int key)
{
    int b = (mapped & 0xFF) - 0x80;
    if (b < 0 || b > 31 || (g_fm_bad >> b & 1)) return;
    g_fm_bad |= 1u << b;
    elog("dd1 music: track 0x%x did not play (missing file?), Dear Days 2's 0x%x from now on", mapped, key);
}

static uint8_t fm_pick_fight4(void)
{
    g_fm_rand ^= (uint32_t)__rdtsc();
    g_fm_rand ^= g_fm_rand << 13; g_fm_rand ^= g_fm_rand >> 17; g_fm_rand ^= g_fm_rand << 5;   /* never the fight RNG */
    return (uint8_t)(0x87 + g_fm_rand % 3);
}

/* The key bgm_play should play instead of `key` when called from `site` (key itself = no change). */
static int fm_map(int key, int site)
{
    int id;
    uint8_t d;
    if ((key & 0xFF000000) != 0x1000000) return key;
    id = key & 0xFFFFFF;
    if (id == 0x1a) {                                    /* FIGHT4: DD1 has three fight tracks */
        if (site == FM_SITE_CHANGE || !g_fm_fight4) g_fm_fight4 = fm_pick_fight4();
        return (int)FM_KEY(g_fm_fight4);
    }
    d = fm_dd1_of(id);
    return d ? (int)FM_KEY(d) : key;
}

/* Our rows go into the game's list once (and again should the game ever register another list). */
static void fm_ensure_rows(void)
{
    uint8_t **pptr = (uint8_t **)RVA(FM_ROWS_PTR), *rows = *pptr, *mine, *p;
    int32_t *pcount = (int32_t *)RVA(FM_ROWS_COUNT), n = *pcount, i, j, add = 0;
    if (rows == g_fm_rows || !rows || n <= 0 || n > 4096) return;
    mine = (uint8_t *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, (size_t)(n + FM_TRACKS) * FM_ROW_SIZE);
    if (!mine) return;
    memcpy(mine, rows, (size_t)n * FM_ROW_SIZE);
    for (i = 0; i < FM_TRACKS; i++) {
        uint32_t key = FM_KEY(g_fm_tracks[i].id);
        for (j = 0; j < n; j++)
            if (*(uint32_t *)(rows + (size_t)j * FM_ROW_SIZE) == key) break;
        if (j < n) continue;                             /* the game has a row with that key already: leave it */
        p = mine + (size_t)(n + add) * FM_ROW_SIZE;
        *(uint32_t *)p = key;
        strncpy_s((char *)p + 4, 64, g_fm_tracks[i].name, _TRUNCATE);
        *(uint32_t *)(p + 0x44) = FM_VOLUME;
        add++;
    }
    g_fm_rows = mine;
    *pptr = mine;                                        /* pointer first, then the larger count */
    MemoryBarrier();
    *pcount = n + add;
    elog("fight music: %d Dear Days 1 rows added to the game's %d music rows", add, n);
}

static int64_t fm_play_hook(int ch, int key, int fade, int a4)
{
    uintptr_t ret = (uintptr_t)_ReturnAddress();
    int site, mapped = key;
    int64_t r;
    for (site = 0; site < FM_SITES; site++)
        if (g_fm_site_ok[site] && ret == (uintptr_t)RVA(g_fm_ret[site])) break;
    if (site < FM_SITES) {
        if (dd1_music()) GUARDED("fight music", (fm_ensure_rows(), mapped = fm_map(key, site)));
    } else {
        GUARDED("menu music", (fm_ensure_rows(), mapped = fm_menu_map(key)));   /* v10.6.83: shop, title (always restart) */
    }
    if (mapped == key) return fm_play_orig(ch, key, fade, a4);
    g_fm_swaps++;
    r = fm_play_orig(ch, mapped, fade, a4);
    if (!r && *(volatile int *)RVA(FM_SOUND_ON)) {       /* no row / no file: Dear Days 2's track */
        fm_mark_bad(mapped, key);
        r = fm_play_orig(ch, key, fade, a4);
    }
    return r;
}

/* v10.6.83: menu, lobby / room and deck-editor music. The game compares the key with the one the channel really plays
 * (0x1403bd1e0, set only after a successful load), so passing it the Dear Days 1 key keeps it seamless: back and forth
 * between screens does not restart it, and a changed option switches the track at the next call (MainMenuTop's when
 * Options closes). A key that fails is marked, or DeckMenu's per-frame call would restart Dear Days 2's track forever. */
static int64_t fm_ifnew_hook(int ch, int key, int fade, int a4)
{
    int mapped = key;
    int64_t r;
    GUARDED("menu music", (fm_ensure_rows(), mapped = fm_menu_map(key)));
    if (mapped == key) return fm_ifnew_orig(ch, key, fade, a4);
    r = fm_ifnew_orig(ch, mapped, fade, a4);
    if (!r && *(volatile int *)RVA(FM_SOUND_ON)) {
        fm_mark_bad(mapped, key);
        r = fm_ifnew_orig(ch, key, fade, a4);
    }
    return r;
}

static void install_fight_music(void)
{
    static const uint8_t play_b[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                       0x57, 0x48, 0x83, 0xEC, 0x30};
    /* the code right before each return address: the bgm_play calls */
    static const uint8_t change_b[23] = {0x45, 0x33, 0xC9, 0x41, 0xB8, 0x06, 0x00, 0x00, 0x00, 0x8B, 0xD6, 0x41,
                                         0x8B, 0x8D, 0x40, 0x02, 0x00, 0x00, 0xE8, 0x8F, 0x27, 0xF5, 0xFF};
    static const uint8_t restore_b[26] = {0x45, 0x33, 0xC9, 0x8B, 0x93, 0x50, 0x02, 0x00, 0x00, 0x41, 0xB8, 0x06, 0x00,
                                          0x00, 0x00, 0x8B, 0x8B, 0x40, 0x02, 0x00, 0x00, 0xE8, 0xD2, 0x26, 0xF5, 0xFF};
    static const uint8_t win_b[12] = {0xBA, 0x28, 0x00, 0x00, 0x01, 0x33, 0xC9, 0xE8, 0x14, 0xA9, 0xEE, 0xFF};
    static const uint8_t lose_b[12] = {0xBA, 0x22, 0x00, 0x00, 0x01, 0x33, 0xC9, 0xE8, 0x9F, 0xA8, 0xEE, 0xFF};
    static const uint8_t *const site_b[FM_SITES] = {change_b, restore_b, win_b, lose_b};
    static const size_t site_n[FM_SITES] = {sizeof change_b, sizeof restore_b, sizeof win_b, sizeof lose_b};
    int i, n = 0;
    for (i = 0; i < FM_SITES; i++) {
        g_fm_site_ok[i] = memcmp(RVA(g_fm_ret[i]) - site_n[i], site_b[i], site_n[i]) == 0;
        n += g_fm_site_ok[i];
    }
    if (!n) {
        elog("v10.6.78 Fight Music DD1: unexpected bytes at the music calls, NOT installed");
        return;
    }
    fm_play_orig = (FmPlayFn)hook("fight music: bgm_play", RVA(FM_PLAY_SITE), play_b, sizeof play_b, (void *)fm_play_hook);
    fm_ifnew_orig = (FmPlayFn)hook("menu music: bgm_play_if_new", RVA(FM_IFNEW_SITE), play_b, sizeof play_b,
                                   (void *)fm_ifnew_hook);
    elog("v10.6.78 Fight Music DD1: %s (%d of 4 music calls: change %d, restore %d, win %d, lose %d), now %s",
         fm_play_orig ? "ok" : "NOT installed", n, g_fm_site_ok[0], g_fm_site_ok[1], g_fm_site_ok[2], g_fm_site_ok[3],
         dd1_music() ? "DD1" : "DD2");
    elog("v10.6.83 Menu / Deck Editor / Shop Music DD1: %s", fm_ifnew_orig && fm_play_orig ? "ok" : "NOT installed");
}

static void self_test_fight_music(void)
{
    uint8_t **pptr = (uint8_t **)RVA(FM_ROWS_PTR);
    int32_t *pcount = (int32_t *)RVA(FM_ROWS_COUNT);
    uint8_t *ptr0 = *pptr, *mine0 = g_fm_rows, fake[3 * FM_ROW_SIZE];
    int32_t count0 = *pcount, i;
    elog("v10.6.78 Fight Music DD1:");
    CHECK(fm_play_orig && g_fm_site_ok[0] && g_fm_site_ok[1] && g_fm_site_ok[2] && g_fm_site_ok[3],
          "bgm_play hooked, all four music calls recognised");
    CHECK(fm_map(FM_KEY(0x17), FM_SITE_CHANGE) == (int)FM_KEY(0x87) && fm_map(FM_KEY(0x19), FM_SITE_CHANGE) == (int)FM_KEY(0x89),
          "FIGHT1 / FIGHT3 -> DD1 FIGHT1 / FIGHT3");
    CHECK(fm_map(FM_KEY(0x21), FM_SITE_CHANGE) == (int)FM_KEY(0x8c) && fm_map(FM_KEY(0x28), FM_SITE_WIN) == (int)FM_KEY(0x8a) &&
          fm_map(FM_KEY(0x22), FM_SITE_LOSE) == (int)FM_KEY(0x8b), "LAST_FIGHT, WINNER, LOSER");
    CHECK(fm_map(FM_KEY(0x2b), FM_SITE_WIN) == (int)FM_KEY(0x2b), "DRAW stays Dear Days 2's (DD1 has none)");
    CHECK(fm_map(FM_KEY(0x13), FM_SITE_CHANGE) == (int)FM_KEY(0x8d) && fm_map(FM_KEY(0x15), FM_SITE_CHANGE) == (int)FM_KEY(0x8e) &&
          fm_map(FM_KEY(0x1d), FM_SITE_RESTORE) == (int)FM_KEY(0x98), "nation tracks: 1 -> DD1 1, 2 / 3 -> DD1 2");
    {
        int a = fm_map(FM_KEY(0x1a), FM_SITE_CHANGE), b = fm_map(FM_KEY(0x1a), FM_SITE_RESTORE);
        CHECK(a >= (int)FM_KEY(0x87) && a <= (int)FM_KEY(0x89) && a == b, "FIGHT4 -> one DD1 fight track, the same at the restore");
    }
    CHECK(fm_map(0x100003f, FM_SITE_CHANGE) == 0x100003f && fm_map(-1, FM_SITE_CHANGE) == -1, "other keys untouched");
    {   /* v10.6.83 menu music: by key, each with its own option bit (g_options +0x15) */
        volatile uint8_t *o = (volatile uint8_t *)RVA(0x140cfb760);
        uint8_t m0 = o[OR_BYTE_MENUS];
        uint32_t bad0 = g_fm_bad;
        g_fm_bad = 0;
        CHECK(fm_ifnew_orig != NULL, "bgm_play_if_new hooked (menus)");
        o[OR_BYTE_MENUS] = 0;
        CHECK(fm_menu_map(0x1000025) == 0x1000025 && fm_menu_map(0x100000f) == 0x100000f && fm_menu_map(0x1000026) == 0x1000026,
              "all three DD2: menu keys untouched");
        o[OR_BYTE_MENUS] = 1;
        CHECK(fm_menu_map(0x1000025) == 0x1000081 && fm_menu_map(0x1000027) == 0x1000080 && fm_menu_map(0x100000f) == 0x100000f,
              "Menu Music DD1: MENU -> DD1 MENU, TITLE -> DD1 TITLE, deck editor untouched");
        o[OR_BYTE_MENUS] = 2;
        CHECK(fm_menu_map(0x100000f) == 0x1000086 && fm_menu_map(0x1000025) == 0x1000025, "Deck Editor Music DD1: DECKEDIT only");
        o[OR_BYTE_MENUS] = 4;
        CHECK(fm_menu_map(0x1000026) == 0x1000084 && fm_menu_map(0x1000017) == 0x1000017, "Shop Music DD1: SHOP only, fight keys not");
        fm_mark_bad(0x1000084, 0x1000026);
        CHECK(fm_menu_map(0x1000026) == 0x1000026 && (g_fm_bad & (1u << 4)), "a DD1 track that failed is not asked for again");
        o[OR_BYTE_MENUS] = m0;
        g_fm_bad = bad0;
    }
    /* rows: a fake game list of 3 rows, one of them already holding DD1 key 0x88 */
    memset(fake, 0, sizeof fake);
    *(uint32_t *)fake = FM_KEY(0x17);
    *(uint32_t *)(fake + FM_ROW_SIZE) = FM_KEY(0x88);
    *(uint32_t *)(fake + 2 * FM_ROW_SIZE) = FM_KEY(0x30);
    *pptr = fake; *pcount = 3; g_fm_rows = NULL;
    fm_ensure_rows();
    CHECK(*pptr == g_fm_rows && *pptr != fake && *pcount == 3 + FM_TRACKS - 1, "rows added after the game's (one key already there)");
    CHECK(memcmp(*pptr, fake, sizeof fake) == 0, "the game's rows first, unchanged");
    {
        uint8_t *r = *pptr + 3 * FM_ROW_SIZE;
        CHECK(*(uint32_t *)r == FM_KEY(0x87) && strcmp((char *)r + 4, "BGM_DD1_FIGHT1.wav") == 0 &&
              *(uint32_t *)(r + 0x44) == FM_VOLUME && *(uint32_t *)(r + 0x48) == 0, "row layout {key, name, volume, 0}");
        for (i = 0; i < *pcount; i++)
            if (*(uint32_t *)(*pptr + (size_t)i * FM_ROW_SIZE) == FM_KEY(0x98)) break;
        CHECK(i < *pcount, "the last DD1 track has its row");
    }
    {
        uint8_t *before = *pptr;
        fm_ensure_rows();
        CHECK(*pptr == before && *pcount == 3 + FM_TRACKS - 1, "second call: nothing added again");
    }
    if (g_fm_rows) HeapFree(GetProcessHeap(), 0, g_fm_rows);
    *pptr = ptr0; *pcount = count0; g_fm_rows = mine0;
}
