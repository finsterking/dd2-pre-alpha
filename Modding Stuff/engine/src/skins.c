/* ---- ours v10.6.151: fighter skins, the outfit chosen per fighter (skins.c, user 2026-11-13: "i wanna be able to it in game") --
 * #included from vgdd2_engine.c after cpuversion.c (uses hook, RVA, elog, CHECK).
 *
 * Every file the game reads from a package is looked up by two hashes of its path: path_hash 0x1403b03b0(path, &full, &stem)
 * (CRC of the whole normalised path, CRC of the file name without extension; callers: archive size 0x1403af4f0, exists
 * 0x1403af5d0, open 0x1403af730; checked in the exe oracle against make_mod.path_hash). The other outfits of a fighter are
 * stored at "skins/<outfit>/<the normal path>" (mods/skins/<outfit>/assets.lpkg, build_skins.py): same stem, other full hash.
 * The hook runs the game's hash, then a file of a skinned fighter whose chosen outfit is not the default gets that outfit's
 * full hash, so the game reads the outfit's file in place of the normal one. Nothing else changes.
 *   modloader/cache/runtime/skins.tsv   (build_presets.py, only while the outfit packages are mounted)
 *       <outfit index> TAB <fighter> TAB <full> TAB <stem> TAB <outfit full>      hex hashes, one line per file and outfit
 *   modloader/skins.txt                 the choices, "<fighter> <outfit index>" per line (launcher "S. Skins"); 0 = default
 * Read once at start-up (phase 1). Lock-free: the hook may run on loader threads. */

#define SK_MAX_ROWS     4096          /* v10.6.160 (was 2048; 1518 used before Kai / Aichi) */
#define SK_MAX_FIGHTER  256

typedef struct SkRow { uint32_t full, stem, alt; uint16_t fighter, outfit; } SkRow;
static SkRow sk_rows[SK_MAX_ROWS];
static int sk_nrows, sk_hooked;
static volatile uint8_t sk_choice[SK_MAX_FIGHTER];           /* outfit index per fighter, 0 = default */
static volatile LONG sk_redirects;
static uint16_t sk_alias[SK_MAX_FIGHTER][4];                 /* the character whose pictures show this fighter's outfit 1-3 */
static uint8_t sk_last[SK_MAX_FIGHTER];                      /* "l" rows: listed after everyone else on the deck Fighter list */
static uint16_t sk_lines[SK_MAX_FIGHTER][4];                 /* v10.6.160 "v" rows: bit (file line - 136) = a real voice line */
#define SK_LINE_FIRST 136

typedef void (*SkHashFn)(const char *path, uint32_t *full, uint32_t *stem);
static SkHashFn sk_hash_orig;

static int sk_parse_rows(const char *text)
{
    const char *p = text;
    sk_nrows = 0;
    memset(sk_alias, 0, sizeof sk_alias);
    memset(sk_last, 0, sizeof sk_last);
    memset(sk_lines, 0, sizeof sk_lines);
    while (*p && sk_nrows < SK_MAX_ROWS) {
        unsigned outfit, fighter, full, stem, alt, character, line;
        if (p[0] == 'l' && sscanf_s(p + 1, "%u", &character) == 1 && character < SK_MAX_FIGHTER)
            sk_last[character] = 1;                                   /* "l <character>" */
        else if (p[0] == 'v' && sscanf_s(p + 1, "%u\t%u\t%u", &fighter, &outfit, &line) == 3 && fighter < SK_MAX_FIGHTER &&
            outfit < 4 && line >= SK_LINE_FIRST && line < SK_LINE_FIRST + 16)
            sk_lines[fighter][outfit] |= (uint16_t)(1u << (line - SK_LINE_FIRST));   /* "v <fighter> <outfit> <file line>" */
        else if (p[0] == 'a' && sscanf_s(p + 1, "%u\t%u\t%u", &fighter, &outfit, &character) == 3 && fighter < SK_MAX_FIGHTER &&
            outfit > 0 && outfit < 4 && character < SK_MAX_FIGHTER)
            sk_alias[fighter][outfit] = (uint16_t)character;          /* "a <fighter> <outfit> <character>" */
        else if (sscanf_s(p, "%u\t%u\t%x\t%x\t%x", &outfit, &fighter, &full, &stem, &alt) == 5 && fighter < SK_MAX_FIGHTER &&
            outfit > 0 && outfit < 256) {
            SkRow *r = &sk_rows[sk_nrows++];
            r->full = full; r->stem = stem; r->alt = alt; r->fighter = (uint16_t)fighter; r->outfit = (uint16_t)outfit;
        }
        while (*p && *p != '\n') p++;
        if (*p) p++;
    }
    return sk_nrows;
}

static int sk_parse_choices(const char *text)
{
    const char *p = text;
    int n = 0;
    while (*p) {
        unsigned fighter, outfit;
        if (sscanf_s(p, "%u %u", &fighter, &outfit) == 2 && fighter < SK_MAX_FIGHTER && outfit < 256) {
            sk_choice[fighter] = (uint8_t)outfit;
            n++;
        }
        while (*p && *p != '\n') p++;
        if (*p) p++;
    }
    return n;
}

static void sk_redirect(uint32_t *full, const uint32_t *stem)
{
    int i;
    for (i = 0; i < sk_nrows; i++) {
        const SkRow *r = &sk_rows[i];
        if (r->full == *full && r->stem == *stem && sk_choice[r->fighter] == r->outfit) {
            *full = r->alt;
            InterlockedIncrement(&sk_redirects);
            return;
        }
    }
}

static void sk_hash_hook(const char *path, uint32_t *full, uint32_t *stem)
{
    sk_hash_orig(path, full, stem);
    if (sk_nrows && full && stem) sk_redirect(full, stem);
}

/* v10.6.160: the character a fighter is drawn as (its outfit's, "a" rows), for the fan layout hooks of vgdd2_engine.c */
static int sk_dressed(int character)
{
    int o;
    if (character <= 0 || character >= SK_MAX_FIGHTER) return character;
    o = sk_choice[character];
    return o > 0 && o < 4 && sk_alias[character][o] ? sk_alias[character][o] : character;
}

/* ---- v10.6.160: fight voice moments the game has no line for (notes/tools_ports/zero_voice_lines_20261113.md) ------------------
 * Fan fighters have voice files 1-147 (fanchars.FIGHT_LINES); 136-147 had no moment. skins.tsv "v <fighter> <outfit> <file line>"
 * (build_skins.py: a real staged line, not a silent placeholder) says who has one; an outfit's own lines play through the path
 * redirect, the rest are the fighter's. fight_say 0x14016c400(side, index, alt) is the game's "player says line" (voice option,
 * g_game, the mouth timing's line; index = file line - 1; alt 1 stops the voice playing first, as the game's own calls do).
 * fight_voice_hook (vgdd2_engine.c) asks sk_voice_line for every fan line: our lines only for a fighter that has them, and the
 * drive check line (index 59 / 60, trigger_check_update 0x1400cbb66) of a battle's 2nd / 3rd check becomes 139 / 140:
 * drive_checks_done (battle +0xC48) is counted in drive_step state 2, before state 3's check speaks. */
#define SK_LINE_LEGION   136
#define SK_LINE_SOUL     138
#define SK_LINE_CHECK2   139
#define SK_LINE_CHECK3   140
#define SK_LINE_CHECK1   141                     /* v10.6.187: "First check!" (ZERO fv07100) on the 1st check of a drive of 2+ */
#define SK_BATTLE_ATTACKER 0x14014df00ull        /* (battle, 1) -> the attacking card, as the drive step asks it */
#define SK_CARD_DRIVE    0x140116af0ull          /* (card) -> its drive (legiondrive.c hooks it: the value the drive step counts) */
#define SK_FIGHT_SAY     0x14016c400ull
#define SK_SOUL_CHARGE   0x140300a30ull          /* (parent, side, effect record, count): makes one FightActSoulCharge */
#define SK_FIGHTER_CHARA 0x140133da0ull          /* (fighter) -> the character it shows, as fight_say asks it */
typedef int32_t (*SkSayFn)(int16_t side, int index, uint8_t alt);
typedef void *(*SkSoulFn)(void *parent, int16_t side, void *rec, int32_t count);
typedef int (*SkCharaFn)(void *fighter);
static SkSayFn sk_say_fn;
static SkCharaFn sk_chara_of;                     /* NULL in the self test unless a test stubs it: no real fight_say there */
static SkSoulFn sk_soul_orig;
/* sk_saying (declared in vgdd2_engine.c): the file line we asked fight_say for; 0 = the game's own line */
static int sk_says;

static int sk_has_line(int chara, int line)
{
    int o;
    if (chara <= 0 || chara >= SK_MAX_FIGHTER || line < SK_LINE_FIRST || line >= SK_LINE_FIRST + 16) return 0;
    o = sk_choice[chara] < 4 ? sk_choice[chara] : 0;
    return ((sk_lines[chara][0] | sk_lines[chara][o]) >> (line - SK_LINE_FIRST)) & 1;
}

/* the drive of the card attacking in this battle (0 = none): what the drive step counts its checks against */
static int32_t sk_attacker_drive_game(uint8_t *battle)
{
    uint8_t *card = ((void *(*)(void *, uint8_t))RVA(SK_BATTLE_ATTACKER))(battle, 1);
    return card ? ((int32_t (*)(void *))RVA(SK_CARD_DRIVE))(card) : 0;
}
static int32_t (*sk_attacker_drive)(uint8_t *battle) = sk_attacker_drive_game;    /* the self test stubs it */
static int32_t sk_t_drive1(uint8_t *battle) { (void)battle; return 1; }
static int32_t sk_t_drive2(uint8_t *battle) { (void)battle; return 2; }

/* fan characters only: the index to play, or -1 = silent */
static int sk_voice_line(int chara, int index)
{
    uint8_t *g;
    if (sk_saying) return sk_has_line(chara, sk_saying) ? index : -1;
    if ((index == 59 || index == 60) && (g = game()) != NULL) {
        int done = *(int32_t *)(g + 0x6B0 + 0x60 + 0xC48);
        int32_t drive = 0;
        if (done >= 3) return sk_has_line(chara, SK_LINE_CHECK3) ? SK_LINE_CHECK3 - 1 : index;   /* never "Second check" on the 3rd */
        if (done == 2 && sk_has_line(chara, SK_LINE_CHECK2)) return SK_LINE_CHECK2 - 1;
        if (done == 1 && sk_has_line(chara, SK_LINE_CHECK1)) {      /* a single drive keeps the plain "Drive check!" */
            GUARDED("fighter voices: attacker's drive", drive = sk_attacker_drive(g + 0x6B0 + 0x60));
            if (drive >= 2) return SK_LINE_CHECK1 - 1;
        }
    }
    return index;
}

/* fight_say stores side and line for the mouth timing before the voice hook runs, so the speaker is checked first */
static void sk_say(int side, int line)
{
    uint8_t *g = game();
    void *f;
    int chara = 0;
    if (!sk_say_fn || !sk_chara_of || !fighter_of || side < 0 || side > 1 || !g) return;
    GUARDED("fighter voice moment speaker", {
        f = fighter_of(g + (side + 0x1c) * 0x38);
        chara = f ? sk_chara_of(f) : 0;
    })
    if (!fan_char(chara) || !sk_has_line(chara, line)) return;
    sk_saying = line;
    GUARDED("fighter voice moment", sk_say_fn((int16_t)side, line - 1, 1));
    sk_saying = 0;
    if (sk_says++ < 20) elog("fighter voices: player %d, line %d", side, line);
}

static void *sk_soul_hook(void *parent, int16_t side, void *rec, int32_t count)
{
    void *r = sk_soul_orig(parent, side, rec, count);
    if (count > 0) sk_say(side, SK_LINE_SOUL);
    return r;
}

/* ---- switch in game on Fighter's Note > NAVIGATOR CHANGE ------------------------------------------------------------------------
 * v10.6.153-155 wrapped menu::FightersNoteAvatar: the live game has no such object (read 2026-11-13), so F7 never fired. The page is
 * part of menu::FightersNoteMenu (vtable 0x140835e98; update slot 28 0x1401e3780 -> 0x1401e6d90, draw slot 31 0x1401e2c10 -> grid
 * 0x1401e4dc0). Its fighters are navlimit.c's "second list": count +0x4d40, int data +0x4d48 (filled by 0x1401e5870). The game's
 * decide (0x1401e7061): save_set_navigator(data[scroll_list_selected(*(menu + 0x4a90) + 0x320)]); scroll_list_selected 0x140194a40
 * is pure (it reads the list only), so the engine calls it too. Live read with the cursor on Leon: page +0x4d28 = 1, state
 * +0x14c = 2, selected 64 = 69. v10.6.156: F7, L1 or R1 (as the CPU FIGHT version switch, cpuversion.c's pad latch) on a skinned
 * fighter picks its next / previous outfit, saves modloader/skins.txt and plays the decide sound (se_play 0x140077370(0x1000036,
 * 1, 1.0f, 0)). The grid shows it at once: the draw takes every face (0x1402c5e50 at 0x1401e54dc) from data[], so for the draw
 * only the ids of fighters in another outfit become that outfit's character (skins.tsv "a" rows: Tetsu 66 outfit 1 = Reverse
 * Tetsu 116, a fighter with every picture of its own); the update, which saves the navigator, sees the real ids. */
#define SK_NAV_VT        0x140835e98ull
#define SK_NAV_UPDATE    0x1401e3780ull
#define SK_NAV_DRAW      0x1401e2c10ull
#define SK_LIST_SELECTED 0x140194a40ull
#define SK_SE_PLAY       0x140077370ull
#define SK_SE_DECIDE     0x1000036u
#define SK_NAV_PAGE      0x4d28
#define SK_NAV_STATE     0x14c
#define SK_NAV_LIST      0x4a90
#define SK_NAV_COUNT     0x4d40
#define SK_NAV_DATA      0x4d48
typedef uint64_t (*SkNavUpdateFn)(uint8_t *self, uint64_t a, uint64_t b, uint64_t c);
typedef void (*SkSeFn)(uint32_t id, int a, float volume, int b);
typedef uint64_t (*SkNavDrawFn)(uint8_t *self, void *ctx);
typedef int (*SkListSelectedFn)(const uint8_t *list);
static SkNavUpdateFn sk_nav_orig;
static SkNavDrawFn sk_nav_draw_orig;
static int sk_nav_hooked, sk_f7_was, sk_nav_seen, sk_acc_seen;      /* seen: one log line when a wrapped update first runs */
static uint32_t sk_pad_was;
static const uint8_t *cv_pad_object(void);                   /* cpuversion.c: the game's latched pad buttons */
static uint32_t cv_pad_held(const uint8_t *pad);

/* the fighter under the cursor on NAVIGATOR CHANGE, or -1 */
static int sk_nav_character(const uint8_t *s)
{
    const uint8_t *list = *(const uint8_t *const *)(s + SK_NAV_LIST);
    const int32_t *data = *(const int32_t *const *)(s + SK_NAV_DATA);
    int n = *(const int32_t *)(s + SK_NAV_COUNT), idx;
    if (*(const int32_t *)(s + SK_NAV_PAGE) != 1 || *(const int32_t *)(s + SK_NAV_STATE) != 2 || !list || !data) return -1;
    idx = ((SkListSelectedFn)RVA(SK_LIST_SELECTED))(list + 0x320);
    return idx >= 0 && idx < n ? data[idx] : -1;
}

static int sk_outfits(int fighter)           /* outfits besides the default */
{
    int i, n = 0;
    for (i = 0; i < sk_nrows; i++)
        if (sk_rows[i].fighter == fighter && sk_rows[i].outfit > n) n = sk_rows[i].outfit;
    return n;
}

static void sk_save(void)
{
    char path[MAX_PATH], *slash;
    FILE *f = NULL;
    int c, done[SK_MAX_FIGHTER] = {0}, i;
    if (!GetModuleFileNameA(NULL, path, MAX_PATH) || (slash = strrchr(path, '\\')) == NULL) return;
    slash[1] = 0;
    strcat_s(path, MAX_PATH, "modloader\\skins.txt");
    if (fopen_s(&f, path, "wb") != 0 || !f) { elog("fighter skins: cannot write %s", path); return; }
    for (i = 0; i < sk_nrows; i++) {
        c = sk_rows[i].fighter;
        if (!done[c]) { done[c] = 1; fprintf(f, "%d %d\r\n", c, sk_choice[c]); }
    }
    fclose(f);
}

/* `fighter`'s next (step 1) or previous (step -1) outfit; 0 = not skinned */
static int sk_flip(int fighter, int step)
{
    int n = fighter > 0 && fighter < SK_MAX_FIGHTER ? sk_outfits(fighter) : 0;
    if (!n) return 0;
    sk_choice[fighter] = (uint8_t)((sk_choice[fighter] + step + n + 1) % (n + 1));
    sk_save();
    elog("fighter skins: %d -> outfit %d", fighter, sk_choice[fighter]);
    return 1;
}

/* this frame's outfit button: 1 = next (F7 or R1), -1 = previous (L1), 0 = none (one screen updates at a time).
 * v10.6.157: the game's window is known by its process. df_hwnd (deckfilter.c) is NULL until the deck list or the CPU FIGHT
 * overlay was first drawn, so up to 10.6.156 F7 was dead on a Fighter's Note opened before those. */
static int sk_button(void)
{
    DWORD pid = 0;
    int down = (GetAsyncKeyState(VK_F7) & 0x8000) && (GetWindowThreadProcessId(GetForegroundWindow(), &pid), pid == GetCurrentProcessId()), step = 0;
    uint32_t held = cv_pad_held(cv_pad_object()), pressed = held & ~sk_pad_was;
    if (down && !sk_f7_was) step = 1;
    else if (pressed & 0x20000u) step = 1;          /* R1 (cpuversion.c CV_PAD_R) */
    else if (pressed & 0x10000u) step = -1;         /* L1 */
    sk_f7_was = down;
    sk_pad_was = held;
    return step;
}

static uint64_t sk_nav_update(uint8_t *self, uint64_t a, uint64_t b, uint64_t c)
{
    int step = sk_button();
    if (!sk_nav_seen) { sk_nav_seen = 1; elog("fighter skins: Fighter's Note update reached"); }
    if (step) {
        int ch = -1;
        GUARDED("fighter skins navigator", ch = sk_nav_character(self); if (sk_flip(ch, step)) ((SkSeFn)RVA(SK_SE_PLAY))(SK_SE_DECIDE, 1, 1.0f, 0));
        elog("fighter skins: button %d on Fighter's Note, page %d state %d, fighter %d", step, *(int32_t *)(self + SK_NAV_PAGE),
             *(int32_t *)(self + SK_NAV_STATE), ch);
    }
    return sk_nav_orig(self, a, b, c);
}

/* data[] as the draw shows it: a fighter in another outfit shows that outfit's character; `undo` puts the real ids back */
static int sk_nav_alias(uint8_t *self, int32_t *saved, int undo)
{
    int32_t *ids = *(int32_t **)(self + SK_NAV_DATA), n = *(int32_t *)(self + SK_NAV_COUNT), i;
    if (!ids || n <= 0 || n > 256) return 0;
    for (i = 0; i < n; i++) {
        if (undo) { ids[i] = saved[i]; continue; }
        saved[i] = ids[i];
        if (ids[i] > 0 && ids[i] < SK_MAX_FIGHTER && sk_choice[ids[i]] > 0 && sk_choice[ids[i]] < 4 && sk_alias[ids[i]][sk_choice[ids[i]]])
            ids[i] = sk_alias[ids[i]][sk_choice[ids[i]]];
    }
    return 1;
}

static uint64_t sk_nav_draw(uint8_t *self, void *ctx)
{
    int32_t saved[256];
    int swapped = 0;
    uint64_t r;
    GUARDED("fighter skins navigator draw", swapped = sk_nav_alias(self, saved, 0));
    r = sk_nav_draw_orig(self, ctx);
    if (swapped) GUARDED("fighter skins navigator draw", sk_nav_alias(self, saved, 1));
    return r;
}

/* ---- the same on the deck's CHANGE ACCESSORIES > Fighter (menu::AccessoryCustom, vtable 0x140833290) --------------------------
 * Update slot 28 0x1401c8150, draw slot 31 0x1401c9d20 (-> 0x1401c9ea0, faces 0x1402c5e50 at 0x1401caf8e from the record's first
 * int). Accessory kind on screen +0x8fa8 (Fighter = 7); its list = entry +0x4390 + k * 0x28 with k = kind, + 1 when kind >= 2 and
 * +0x4380 == 2 (deck_accessory_pick 0x1401c95f0): +0xC count, +0x18 records of 12 bytes {character, index, character}. Cursor =
 * scroll_list_selected(*(screen + 0x8578) + 0x190). Read live 2026-11-13 with the cursor on Tetsu: kind 7, entry 7, 140 records
 * 1..150, selected 65 = {66, 65, 66}. The draw sees each record's first int as the outfit's character; the update keeps the real
 * ones (the deck's Fighter is chosen there). */
#define SK_ACC_VT        0x140833290ull
#define SK_ACC_UPDATE    0x1401c8150ull
#define SK_ACC_DRAW      0x1401c9d20ull
#define SK_ACC_KIND      0x8fa8
#define SK_ACC_FIGHTER   7
#define SK_ACC_FOCUS     0x8658
#define SK_ACC_INIT      0x1401c7c20ull
static int g_acc_list_base = 0x4390;   /* the 8 category lists; egalt.c moves them to +0x8fd0 (10 lists) */
static SkNavUpdateFn sk_acc_orig;
static SkNavDrawFn sk_acc_draw_orig;
static int sk_acc_hooked;

static int32_t *sk_acc_records(const uint8_t *s, int *n)
{
    int kind = *(const int32_t *)(s + SK_ACC_KIND), k;
    const uint8_t *e;
    /* v10.6.157: Fighter is ENTRY 7; on a screen with +0x4380 == 2 that is kind 6 (up to 10.6.156 "kind == 7": nobody there) */
    k = kind + (kind >= 2 && *(const int32_t *)(s + 0x4380) == 2);
    if (k != SK_ACC_FIGHTER) return NULL;
    e = s + g_acc_list_base + (size_t)k * 0x28;
    *n = *(const int32_t *)(e + 0xC);
    return *n > 0 && *n <= 256 ? *(int32_t *const *)(e + 0x18) : NULL;
}

static int sk_acc_character(const uint8_t *s)
{
    const uint8_t *list = *(const uint8_t *const *)(s + 0x8578);
    int n = 0, idx;
    int32_t *r = sk_acc_records(s, &n);
    if (!r || !list || *(const int32_t *)(s + SK_ACC_FOCUS) != 1) return -1;       /* 1 = the cursor is on the items (decide 0x1401c989f) */
    idx = ((SkListSelectedFn)RVA(SK_LIST_SELECTED))(list + 0x190);
    return idx >= 0 && idx < n ? r[idx * 3] : -1;
}

static int sk_acc_alias(uint8_t *self, int32_t *saved, int undo)
{
    int n = 0, i;
    int32_t *r = sk_acc_records(self, &n);
    if (!r) return 0;
    for (i = 0; i < n; i++) {
        int32_t *c = r + i * 3;
        if (undo) { *c = saved[i]; continue; }
        saved[i] = *c;
        if (*c > 0 && *c < SK_MAX_FIGHTER && sk_choice[*c] > 0 && sk_choice[*c] < 4 && sk_alias[*c][sk_choice[*c]])
            *c = sk_alias[*c][sk_choice[*c]];
    }
    return 1;
}

static uint64_t sk_acc_update(uint8_t *self, uint64_t a, uint64_t b, uint64_t c)
{
    int step = sk_button();
    if (!sk_acc_seen) { sk_acc_seen = 1; elog("fighter skins: CHANGE ACCESSORIES update reached"); }
    if (step) {
        int ch = -1;
        GUARDED("fighter skins accessories", ch = sk_acc_character(self); if (sk_flip(ch, step)) ((SkSeFn)RVA(SK_SE_PLAY))(SK_SE_DECIDE, 1, 1.0f, 0));
        elog("fighter skins: button %d on CHANGE ACCESSORIES, kind %d mode %d focus %d state %d, fighter %d", step,
             *(int32_t *)(self + SK_ACC_KIND), *(int32_t *)(self + 0x4380), *(int32_t *)(self + SK_ACC_FOCUS), *(int32_t *)(self + 0x118), ch);
    }
    return sk_acc_orig(self, a, b, c);
}

static uint64_t sk_acc_draw(uint8_t *self, void *ctx)
{
    int32_t saved[256];
    int swapped = 0;
    uint64_t r;
    GUARDED("fighter skins accessories draw", swapped = sk_acc_alias(self, saved, 0));
    r = sk_acc_draw_orig(self, ctx);
    if (swapped) GUARDED("fighter skins accessories draw", sk_acc_alias(self, saved, 1));
    return r;
}

/* v10.6.157 (user 2026-11-13): the deck Fighter list as the navigator list has it. The game fills each entry in the screen's init
 * (slot 13 0x1401c7c20): every number the unlock check 0x1401c8ef0 passes becomes a record {character, running index, sort key =
 * the character}, then qsort by key; every reader takes the record by its place and reads its first int (draw 0x1401c9ea0, decide
 * 0x1401c98e9 -> deck_set_fighter), and the list's size is set from the count when its page opens. So:
 *   - a character that is only another fighter's outfit (an alias of skins.tsv) fails the unlock check for kind 7: no record
 *     (acc_unlock_hook; a deck that already has it as Fighter keeps it);
 *   - after the init the "l" characters' records (the friends' fighters) move behind the others, order kept. */
static int sk_hidden(int character)
{
    int f, o;
    for (f = 0; f < SK_MAX_FIGHTER; f++)
        for (o = 1; o < 4; o++)
            if (sk_alias[f][o] && sk_alias[f][o] == character) return 1;
    return 0;
}

static void sk_acc_friends_last(uint8_t *self)
{
    uint8_t *e = self + g_acc_list_base + SK_ACC_FIGHTER * 0x28;
    int32_t n = *(int32_t *)(e + 0xC), *r = *(int32_t **)(e + 0x18), tmp[256 * 3];
    int i, pass, m = 0;
    if (!r || n <= 0 || n > 256) return;
    for (pass = 0; pass < 2; pass++)
        for (i = 0; i < n; i++)
            if ((r[i * 3] > 0 && r[i * 3] < SK_MAX_FIGHTER && sk_last[r[i * 3]]) == pass) { memcpy(tmp + m * 3, r + i * 3, 12); m++; }
    memcpy(r, tmp, (size_t)n * 12);
}

typedef uint64_t (*SkAccInitFn)(uint8_t *self);
static SkAccInitFn sk_acc_init_orig;
static uint64_t sk_acc_init(uint8_t *self)
{
    uint64_t r = sk_acc_init_orig(self);
    GUARDED("fighter skins accessories list", sk_acc_friends_last(self));
    return r;
}

static void install_skins_acc(void)
{
    void **slot = (void **)RVA(SK_ACC_VT + 28 * 8), **draw = (void **)RVA(SK_ACC_VT + 31 * 8), **init = (void **)RVA(SK_ACC_VT + 13 * 8);
    DWORD old;
    if ((uint8_t *)*init == RVA(SK_ACC_INIT) && VirtualProtect(init, sizeof *init, PAGE_READWRITE, &old)) {
        sk_acc_init_orig = (SkAccInitFn)*init;
        *init = (void *)sk_acc_init;
        VirtualProtect(init, sizeof *init, old, &old);
    } else
        elog("fighter skins: CHANGE ACCESSORIES init not as expected, the friends' fighters stay in number order");
    if ((uint8_t *)*slot != RVA(SK_ACC_UPDATE) || (uint8_t *)*draw != RVA(SK_ACC_DRAW) ||
        !VirtualProtect(slot, 4 * sizeof *slot, PAGE_READWRITE, &old)) {
        elog("fighter skins: CHANGE ACCESSORIES update / draw not as expected, no outfit switch there");
        return;
    }
    sk_acc_orig = (SkNavUpdateFn)*slot;
    sk_acc_draw_orig = (SkNavDrawFn)*draw;
    *slot = (void *)sk_acc_update;
    *draw = (void *)sk_acc_draw;
    VirtualProtect(slot, 4 * sizeof *slot, old, &old);
    sk_acc_hooked = 1;
}

static void install_skins_nav(void)
{
    void **slot = (void **)RVA(SK_NAV_VT + 28 * 8), **draw = (void **)RVA(SK_NAV_VT + 31 * 8);
    static const uint8_t se_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57};
    static const uint8_t sel_bytes[] = {0x80, 0xB9, 0xA8, 0x00, 0x00, 0x00, 0x00};        /* scroll_list_selected: cmp byte [rcx+0xa8], 0 */
    DWORD old;
    if ((uint8_t *)*slot != RVA(SK_NAV_UPDATE) || (uint8_t *)*draw != RVA(SK_NAV_DRAW) || memcmp(RVA(SK_SE_PLAY), se_bytes, sizeof se_bytes) ||
        memcmp(RVA(SK_LIST_SELECTED), sel_bytes, sizeof sel_bytes) || !VirtualProtect(slot, 4 * sizeof *slot, PAGE_READWRITE, &old)) {
        elog("fighter skins: NAVIGATOR CHANGE update / draw not as expected, no outfit switch there");
        return;
    }
    sk_nav_orig = (SkNavUpdateFn)*slot;
    sk_nav_draw_orig = (SkNavDrawFn)*draw;
    *slot = (void *)sk_nav_update;
    *draw = (void *)sk_nav_draw;
    VirtualProtect(slot, 4 * sizeof *slot, old, &old);
    sk_nav_hooked = 1;
    install_skins_acc();       /* only after the shared checks above (se_play, scroll_list_selected) passed */
}

static char *sk_read(const char *rel)
{
    char path[MAX_PATH], *slash, *text = NULL;
    FILE *f = NULL;
    long size;
    if (!GetModuleFileNameA(NULL, path, MAX_PATH) || (slash = strrchr(path, '\\')) == NULL) return NULL;
    slash[1] = 0;
    strcat_s(path, MAX_PATH, rel);
    if (fopen_s(&f, path, "rb") != 0 || !f) return NULL;
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (size > 0 && size < 1 << 20 && (text = (char *)calloc(1, (size_t)size + 1)) != NULL &&
        fread(text, 1, (size_t)size, f) != (size_t)size) {
        free(text);
        text = NULL;
    }
    fclose(f);
    return text;
}

static void install_skins(void)
{
    static const uint8_t hash_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57};
    char *rows = sk_read("modloader\\cache\\runtime\\skins.tsv"), *choices = sk_read("modloader\\skins.txt");
    int n = rows ? sk_parse_rows(rows) : 0, c = choices ? sk_parse_choices(choices) : 0;
    free(rows);
    free(choices);
    sk_hash_orig = (SkHashFn)hook("fighter skins path hash", RVA(0x1403b03b0), hash_bytes, sizeof hash_bytes, (void *)sk_hash_hook);
    sk_hooked = sk_hash_orig != NULL;
    {   /* v10.6.160 voice moments */
        static const uint8_t say_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x6C, 0x24, 0x18, 0x57, 0x48, 0x83, 0xEC, 0x20};
        static const uint8_t soul_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x55, 0x56, 0x57, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xEC, 0x20};
        if (memcmp(RVA(SK_FIGHT_SAY), say_bytes, sizeof say_bytes) == 0) {
            sk_say_fn = (SkSayFn)RVA(SK_FIGHT_SAY);
            sk_chara_of = (SkCharaFn)RVA(SK_FIGHTER_CHARA);
            sk_soul_orig = (SkSoulFn)hook("fighter voices soul charge", RVA(SK_SOUL_CHARGE), soul_bytes, sizeof soul_bytes, (void *)sk_soul_hook);
        } else
            elog("fighter voices: fight_say not as expected, no Legion / Soul Charge lines");
    }
    install_skins_nav();
    elog("fighter skins: %d outfit files (skins.tsv), %d choices (skins.txt), F7 / L1 / R1 on NAVIGATOR CHANGE %s, "
         "on CHANGE ACCESSORIES > Fighter %s", n, c, sk_nav_hooked ? "on" : "OFF", sk_acc_hooked ? "on" : "OFF");
}

static void self_test_skins(void)
{
    static const char tsv[] = "1\t66\t89afa85f\tb386fba8\t78fd18f3\r\n1\t67\t1\t2\t3\nbad line\na\t66\t1\t116\r\n";
    uint32_t full, stem;
    elog("fighter skins self test");
    CHECK(sk_hooked && RVA(0x1403b03b0)[0] == 0xFF, "fighter skins: path hash hooked");
    CHECK(sk_parse_rows(tsv) == 2 && sk_rows[0].fighter == 66 && sk_rows[0].alt == 0x78fd18f3 && sk_alias[66][1] == 116,
          "fighter skins: skins.tsv rows + alias a 66 1 116");
    CHECK(sk_parse_choices("66 1\r\n67 0\n") == 2 && sk_choice[66] == 1 && sk_choice[67] == 0, "fighter skins: skins.txt choices");
    /* the game's own hash can't run here (the test maps the exe without its imports); these are its results for
     * ui/vs/vs_char_66.tpc and skins/reverse/ui/vs/vs_char_66.tpc, run in the exe oracle (Unicorn) 2026-11-13 */
    full = 0x89afa85f; stem = 0xb386fba8;
    sk_redirect(&full, &stem);
    CHECK(full == 0x78fd18f3 && stem == 0xb386fba8, "fighter skins: ui/vs/vs_char_66.tpc -> skins/reverse/... (outfit 1 chosen)");
    sk_choice[66] = 0;
    full = 0x89afa85f;
    sk_redirect(&full, &stem);
    CHECK(full == 0x89afa85f, "fighter skins: default outfit = the normal file");
    full = 0x89afa85f; stem = 0x12345678;
    sk_choice[66] = 1;
    sk_redirect(&full, &stem);
    CHECK(full == 0x89afa85f, "fighter skins: both hashes must match");
    {   /* NAVIGATOR CHANGE: cursor -> character through the game's own scroll_list_selected, F7 flips a skinned fighter only */
        uint8_t *s = (uint8_t *)calloc(1, 0x5000), *list = (uint8_t *)calloc(1, 0x400);
        int32_t ids[10] = {1, 2, 3, 4, 5, 6, 67, 66, 9, 10}, saved[256];
        CHECK(sk_nav_hooked && *(void **)RVA(SK_NAV_VT + 28 * 8) == (void *)sk_nav_update && *(void **)RVA(SK_NAV_VT + 31 * 8) == (void *)sk_nav_draw,
              "fighter skins: FightersNoteMenu update (slot 28) and draw (slot 31) wrapped");
        if (s && list) {
            *(uint8_t **)(s + SK_NAV_LIST) = list;
            *(int32_t **)(s + SK_NAV_DATA) = ids;
            *(int32_t *)(s + SK_NAV_COUNT) = 10;
            *(int32_t *)(s + SK_NAV_PAGE) = 1;
            *(int32_t *)(s + SK_NAV_STATE) = 2;
            /* as read live on Leon: +0x28 1, +0x60 21 rows... here: (row 1 + 1) * 3 columns + column 1 = 7 */
            *(int32_t *)(list + 0x320 + 0x28) = 1; *(int32_t *)(list + 0x320 + 0x70) = 1;
            *(int32_t *)(list + 0x320 + 0x60) = 3; *(int32_t *)(list + 0x320 + 0x5c) = 1;
            CHECK(sk_nav_character(s) == 66, "fighter skins: NAVIGATOR CHANGE cursor (scroll_list_selected = 7) -> character 66");
            *(int32_t *)(s + SK_NAV_PAGE) = 0;
            CHECK(sk_nav_character(s) == -1, "fighter skins: another Fighter's Note page -> nobody");
            *(int32_t *)(s + SK_NAV_PAGE) = 1;
            *(int32_t *)(s + SK_NAV_STATE) = 5;
            CHECK(sk_nav_character(s) == -1, "fighter skins: not browsing -> nobody");
            sk_parse_rows(tsv);
            sk_choice[66] = 1; sk_choice[67] = 1;
            sk_nav_alias(s, saved, 0);
            CHECK(ids[7] == 116 && ids[6] == 67, "fighter skins: draw shows Reverse Tetsu 116 for 66 in outfit 1 (67 has no alias: unchanged)");
            sk_nav_alias(s, saved, 1);
            CHECK(ids[7] == 66, "fighter skins: real ids back after the draw");
            sk_choice[66] = 0; sk_choice[67] = 0;
        }
        free(s); free(list);
    }
    {   /* CHANGE ACCESSORIES > Fighter: records {character, index, character}, cursor from the list at +0x8578 + 0x190 */
        uint8_t *s = (uint8_t *)calloc(1, 0x9200), *list = (uint8_t *)calloc(1, 0x400);
        int32_t rec[30], saved[256], i;
        CHECK(sk_acc_hooked && *(void **)RVA(SK_ACC_VT + 28 * 8) == (void *)sk_acc_update && *(void **)RVA(SK_ACC_VT + 31 * 8) == (void *)sk_acc_draw,
              "fighter skins: AccessoryCustom update (slot 28) and draw (slot 31) wrapped");
        for (i = 0; i < 10; i++) { rec[i * 3] = 60 + i; rec[i * 3 + 1] = 59 + i; rec[i * 3 + 2] = 60 + i; }
        if (s && list) {
            uint8_t *e = s + g_acc_list_base + 7 * 0x28;
            *(int32_t *)(s + SK_ACC_KIND) = 7;
            *(int32_t *)(e + 0xC) = 10;
            *(int32_t **)(e + 0x18) = rec;
            *(uint8_t **)(s + 0x8578) = list;
            /* as read live on Tetsu: +0x28 1, (+0x70 + 1) * +0x60 + +0x5c; here (0 + 1) * 5 + 1 = 6 -> record 6 = 66 */
            *(int32_t *)(list + 0x190 + 0x28) = 1; *(int32_t *)(list + 0x190 + 0x60) = 5; *(int32_t *)(list + 0x190 + 0x5c) = 1;
            CHECK(sk_acc_character(s) == -1, "fighter skins: cursor on the kinds, not the items -> nobody");
            *(int32_t *)(s + SK_ACC_FOCUS) = 1;
            CHECK(sk_acc_character(s) == 66, "fighter skins: CHANGE ACCESSORIES cursor (selected 6) -> record {66, 65, 66}");
            *(int32_t *)(s + SK_ACC_KIND) = 3;
            CHECK(sk_acc_character(s) == -1, "fighter skins: another accessory (Playmat) -> nobody");
            *(int32_t *)(s + SK_ACC_KIND) = 6; *(int32_t *)(s + 0x4380) = 2;
            CHECK(sk_acc_character(s) == 66, "fighter skins: screen mode 2: Fighter is kind 6, still entry 7");
            *(int32_t *)(s + SK_ACC_KIND) = 7;
            CHECK(sk_acc_character(s) == -1, "fighter skins: screen mode 2: kind 7 = no entry");
            *(int32_t *)(s + 0x4380) = 0;
            sk_parse_rows(tsv);
            sk_choice[66] = 1;
            sk_acc_alias(s, saved, 0);
            CHECK(rec[18] == 116 && rec[20] == 66 && rec[21] == 67, "fighter skins: deck list draws 116 for 66 (first int only), others unchanged");
            sk_acc_alias(s, saved, 1);
            CHECK(rec[18] == 66, "fighter skins: deck list real ids back after the draw");
            sk_choice[66] = 0;
            sk_parse_rows("a\t66\t1\t116\nl\t61\nl\t63\n");
            CHECK(sk_hidden(116) && !sk_hidden(66) && !sk_hidden(0) && sk_last[61] && sk_last[63] && !sk_last[62],
                  "fighter skins: 116 is only an outfit (off the deck list), l rows 61 and 63");
            sk_acc_friends_last(s);       /* 60 61 62 63 64 ... 69 -> 60 62 64 ... 69 61 63, whole records */
            CHECK(rec[0] == 60 && rec[3] == 62 && rec[4] == 61 && rec[6] == 64 && rec[21] == 69 && rec[24] == 61 && rec[25] == 60 &&
                  rec[27] == 63 && rec[29] == 63, "fighter skins: deck list, the l characters last, order kept");
            sk_acc_friends_last(s);
            CHECK(rec[3] == 62 && rec[24] == 61 && rec[27] == 63, "fighter skins: deck list, a second pass changes nothing");
        }
        free(s); free(list);
        sk_parse_rows(tsv);
        sk_choice[66] = 0;
        CHECK(sk_flip(66, 1) && sk_choice[66] == 1 && sk_flip(66, 1) && sk_choice[66] == 0 && sk_flip(66, -1) && sk_choice[66] == 1 &&
              sk_flip(66, -1) && sk_choice[66] == 0, "fighter skins: next / previous outfit of 66 (default <-> reverse)");
        CHECK(!sk_flip(70, 1) && !sk_flip(-1, 1) && !sk_flip(400, 1), "fighter skins: an unskinned or bad number is left alone");
    }
    {   /* v10.6.160: outfit layout, voice moments */
        uint8_t *g = (uint8_t *)calloc(1, 0x2000), *saved_game = g_test_game;
        int32_t *done = g ? (int32_t *)(g + 0x6B0 + 0x60 + 0xC48) : NULL;
        CHECK(sk_say_fn && RVA(SK_SOUL_CHARGE)[0] == 0xFF, "fighter voices: fight_say found, soul charge 0x140300a30 hooked");
        CHECK(!sk_chara_of, "fighter voices: no real fight_say in the self test (EngineSelfTest clears the speaker lookup)");
        CHECK(sk_parse_rows("a\t49\t1\t61\nv\t66\t0\t136\nv\t66\t1\t139\nv\t66\t1\t140\nv\t67\t0\t135\nv\t67\t4\t136\n") == 0 &&
              sk_lines[66][0] == 1 && sk_lines[66][1] == 0x18 && sk_lines[67][0] == 0, "fighter voices: v rows (bad line / outfit skipped)");
        sk_choice[49] = 1;
        CHECK(sk_dressed(49) == 61 && sk_dressed(66) == 66 && sk_dressed(0) == 0 && sk_dressed(999) == 999,
              "fighter skins: Kai 49 in outfit 1 is drawn as 61");
        CHECK(fan_char_drawn(49) == (fan_char(61) ? fan_char(61) : fan_char(49)), "fighter skins: 49's layout line = 61's while dressed");
        sk_choice[49] = 0;
        CHECK(sk_dressed(49) == 49, "fighter skins: Kai 49 in the default outfit is 49");
        CHECK(sk_has_line(66, 136) && !sk_has_line(66, 139) && !sk_has_line(67, 136) && !sk_has_line(66, 200),
              "fighter voices: 66 has Legion, not the outfit's 2nd check in the default outfit");
        if (g) {
            g_test_game = g;
            *done = 2;
            CHECK(sk_voice_line(66, 59) == 59, "fighter voices: no 2nd check line -> the game's drive check line");
            sk_choice[66] = 1;
            CHECK(sk_voice_line(66, 59) == 138 && sk_voice_line(66, 60) == 138 && sk_voice_line(66, 61) == 61,
                  "fighter voices: 2nd drive check (done 2) -> file 139, damage check untouched");
            *done = 3;
            CHECK(sk_voice_line(66, 60) == 139, "fighter voices: 3rd drive check -> file 140");
            *done = 1;
            CHECK(sk_voice_line(66, 59) == 59, "fighter voices: 1st drive check -> the game's line");
            {   /* v10.6.187: "First check!" only with the line and a drive of 2+ */
                int32_t (*drive0)(uint8_t *) = sk_attacker_drive;
                sk_lines[66][1] |= 1u << (SK_LINE_CHECK1 - SK_LINE_FIRST);
                sk_attacker_drive = sk_t_drive2;
                CHECK(sk_voice_line(66, 59) == SK_LINE_CHECK1 - 1 && sk_voice_line(66, 60) == SK_LINE_CHECK1 - 1,
                      "fighter voices: 1st check of a twin drive -> file 141");
                sk_attacker_drive = sk_t_drive1;
                CHECK(sk_voice_line(66, 59) == 59, "fighter voices: 1st check of a single drive -> the game's line");
                sk_attacker_drive = drive0;
                sk_lines[66][1] &= ~(1u << (SK_LINE_CHECK1 - SK_LINE_FIRST));
            }
            sk_saying = 136;
            CHECK(sk_voice_line(66, 135) == 135 && sk_voice_line(67, 135) == -1, "fighter voices: our Legion line only for who has it");
            sk_saying = 0;
            sk_choice[66] = 0;
            g_test_game = saved_game;
        }
        free(g);
    }
    memset((void *)sk_choice, 0, sizeof sk_choice);
    memset(sk_alias, 0, sizeof sk_alias);
    memset(sk_last, 0, sizeof sk_last);
    memset(sk_lines, 0, sizeof sk_lines);
    sk_nrows = 0;
    sk_redirects = 0;
}
