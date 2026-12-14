/* sealed.c (v10.6.71): Sneak Preview Sealed, offline (Bushiroad's "Sneak Preview Tournament Recommended Rules",
 * booster sealed, for D-series products).
 * User 2026-11-08: "a special mode similar to this ... a room for this mode ... a UI for drafting ... a temporary
 * inventory for the deck build"; first stage picked: offline Sealed vs CPU. #included by vgdd2_engine.c after
 * clanfmt.c (shares its create popup, owned-card list, editor save and deck check hooks).
 * v10.6.72, user 2026-11-08: "the pack pulls and deck creation only ... when the room is created and everyone in the
 * room agreed to start": a STANDARD (SNEAK PREVIEW) Room Fight room, the host starts it, everyone confirms, everyone
 * opens their packs and builds the deck inside the room (the room's own deck list), table fights by these rules; the
 * decks are deleted when the player leaves the room. The DECK BUILD item and CPU FIGHT with these decks are off
 * (g_sl_offline_create, g_sl_cpu_fights; code kept).
 *
 * ---- the rules (PDF of 2021-05-11) --------------------------------------------------------------------------------
 *   5 packs of one booster are opened. Card pool = those cards + a vanilla grade 0 ("Sunrise Egg") and the 5 basic
 *   trigger units, as many as wanted. Deck = ride deck (that grade 0 + 1 grade 1 + 1 grade 2 + 1 grade 3 of the
 *   pool) + 26 cards; at most 9 trigger units, at most 2 heal and 1 over among them. No 4-copies-of-a-name limit.
 *   In the fight: 4 or more cards in the damage zone loses; every card belongs to every nation (abilities and
 *   trigger effects always work). Sentinel limit (4) is not lifted by the PDF, so it stays.
 *
 * ---- the pool and the mark ----------------------------------------------------------------------------------------
 * A Sneak Preview deck is a Standard deck (regulation +0x1D4 == 1) with mark SL_MAGIC | pool id at +0x1FC (the u32
 * clanfmt.c also uses, for Vintage decks only; see its header for why the game never touches it). The pool lives in
 * Saved Games\VGDD2\SneakPreview\pool_NNNNN.bin (SlPool below), so editing the deck later lists the same cards;
 * a copy of the deck shares the pool. The cards never enter the collection.
 */

#define SL_MARK         0x1FC
#define SL_MAGIC        0x5EA10000u
#define SL_PACKS        5
#define SL_PER_PACK     7
#define SL_POOL_MAX     40
#define SL_RIDE         4
#define SL_MAIN         26
#define SL_MAX_TRIG     9
#define SL_MAX_HEAL     2
#define SL_MAX_OVER     1
#define SL_MAX_SENT     4
#define SL_RATE_MAX     512                 /* rows of one rate section */

/* card master fields (modtool RAW_STATS): +0x18 low16 regulation, +0x1C nation, +0x3C type (1 unit, 2 trigger,
 * 4 order ...), +0x3D grade, +0x40 rarity, +0x42 u16 trigger type, +0x48 power, +0x54 sentinel */
#define SL_M_REG        0x18
#define SL_M_NATION     0x1C
#define SL_M_TYPE       0x3C
#define SL_M_GRADE      0x3D
#define SL_M_TRIGGER    0x42
#define SL_M_POWER      0x48
#define SL_M_SENTINEL   0x54
/* trigger types (master +0x42; the deck check 0x140284DD0 counts type t at deck info +0xBC + 4t: 1 critical,
 * 2 draw, 3 front, 4 heal <= 4, 5 over <= 1) */
#define SL_TRIG_CRIT    1
#define SL_TRIG_DRAW    2
#define SL_TRIG_FRONT   3
#define SL_TRIG_HEAL    4
#define SL_TRIG_OVER    5

typedef struct SlPool {
    char magic[4];                          /* "VGSL" */
    uint32_t version;                       /* 1 */
    uint32_t id;                            /* 1..0xFFFF = the deck mark's low half */
    uint32_t seed;
    char booster[32];                       /* supply code, e.g. "DZ-BT11" */
    uint32_t n;                             /* cards opened (SL_PACKS * SL_PER_PACK) */
    uint32_t cards[SL_POOL_MAX];
    uint8_t group[SL_POOL_MAX];             /* rarity group of the rate file (0 top .. 5 common) */
    uint32_t sum;                           /* FNV-1a of everything before it */
} SlPool;

typedef struct SlRate { uint32_t id, group, weight; } SlRate;

static int g_sl_ok;                         /* the create item, editor and deck check are hooked */
static int g_sl_cpu_fights;                 /* 0: CPU FIGHT with a Sneak Preview deck is off (user 2026-11-08) */

/* the free cards of each Standard nation 1-6 (the starter decks D-SD01..): grade 0 "Sunrise Egg" and its clones,
 * then the over (nationless Olbaria D-SD01/010, shared), critical, draw, front and heal trigger units; identical
 * stats across nations (checked 2026-11-08 with modtool search-text / show-abilities) */
static const uint32_t g_sl_free[7][6] = {
    {4, 10, 11, 12, 13, 14},                /* (no nation: Dragon Empire's) */
    {4, 10, 11, 12, 13, 14},                /* 1 Dragon Empire D-SD01 */
    {33, 10, 39, 40, 41, 42},               /* 2 Dark States */
    {123, 10, 129, 130, 131, 132},          /* 3 Brandt Gate */
    {63, 10, 69, 70, 71, 72},               /* 4 Keter Sanctuary */
    {93, 10, 99, 100, 101, 102},            /* 5 Stoicheia */
    {183, 10, 189, 190, 191, 192}};         /* 6 Lyrical Monasterio */
static const uint32_t *sl_free_of(int nation) { return g_sl_free[nation >= 1 && nation <= 6 ? nation : 0]; }

/* ---- cards ------------------------------------------------------------------------------------------------------ */

static uint8_t *sl_master(uint32_t id)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint8_t *info;
    id &= 0x7FFFFFFFu;
    if (!id || !data || !card_known(data, id) || !(info = card_info(data, id))) return NULL;
    return *(uint8_t **)(info + 0x10);
}

static int sl_grade(uint32_t id) { const uint8_t *m = sl_master(id); return m ? m[SL_M_GRADE] : -1; }
static int sl_is_trigger(uint32_t id) { const uint8_t *m = sl_master(id); return m && m[SL_M_TYPE] == 2; }
static int sl_trigger(uint32_t id) { const uint8_t *m = sl_master(id); return m ? *(const uint16_t *)(m + SL_M_TRIGGER) : 0; }
static int sl_sentinel(uint32_t id) { const uint8_t *m = sl_master(id); return m && *(const uint32_t *)(m + SL_M_SENTINEL) != 0; }
static int sl_power(uint32_t id) { const uint8_t *m = sl_master(id); return m ? *(const int32_t *)(m + SL_M_POWER) : 0; }
static int sl_type(uint32_t id) { const uint8_t *m = sl_master(id); return m ? m[SL_M_TYPE] : 0; }

/* ---- random packs ----------------------------------------------------------------------------------------------- */

static uint32_t sl_rand(uint32_t *s)                    /* xorshift32 */
{
    uint32_t x = *s ? *s : 0x9E3779B9u;
    x ^= x << 13; x ^= x >> 17; x ^= x << 5;
    return *s = x;
}

/* one card of a rate section by weight, groups <= max_group, not already in the pack (the shop's pick
 * 0x14023A540: a card already in the pack is drawn again, at most 1000 times); 0 when nothing can be drawn */
static uint32_t sl_draw(const SlRate *rows, int n, uint32_t max_group, const uint32_t *pack, int have, uint32_t *rng,
                        uint8_t *group)
{
    uint64_t total = 0;
    int i, k, tries;
    for (i = 0; i < n; i++)
        if (rows[i].group <= max_group) total += rows[i].weight;
    if (!total) return 0;
    for (tries = 0; tries < 1000; tries++) {
        uint64_t r = ((uint64_t)sl_rand(rng) << 32 | sl_rand(rng)) % total;
        for (i = 0; i < n; i++) {
            if (rows[i].group > max_group) continue;
            if (r < rows[i].weight) break;
            r -= rows[i].weight;
        }
        if (i == n) continue;
        for (k = 0; k < have && pack[k] != rows[i].id; k++) {}
        if (k == have || tries == 999) {
            if (group) *group = (uint8_t)rows[i].group;
            return rows[i].id;
        }
    }
    return 0;
}

/* packs of SL_PER_PACK cards: 6 from section 0 (groups 0-5), 1 from section 1 (groups 0-4; 5 only when 0-4 have
 * nothing), as the shop's shop_pick_pack 0x140239FC0; returns the cards written */
static int sl_open_packs(const SlRate *s0, int n0, const SlRate *s1, int n1, int packs, uint32_t seed, uint32_t *out,
                         uint8_t *grp, int cap)
{
    uint32_t rng = seed;
    int p, k, n = 0;
    uint64_t low = 0;
    for (k = 0; k < n1; k++)
        if (s1[k].group <= 4) low += s1[k].weight;
    for (p = 0; p < packs && n + SL_PER_PACK <= cap; p++) {
        uint32_t *pack = out + n;
        int have = 0;
        for (k = 0; k < SL_PER_PACK - 1; k++) {
            uint32_t id = sl_draw(s0, n0, 5, pack, have, &rng, grp ? grp + n + have : NULL);
            if (id) pack[have++] = id;
        }
        {
            uint32_t id = sl_draw(s1, n1, low ? 4 : 5, pack, have, &rng, grp ? grp + n + have : NULL);
            if (id) pack[have++] = id;
        }
        n += have;
    }
    return n;
}

/* ---- pool files --------------------------------------------------------------------------------------------------- */

static char g_sl_dir[MAX_PATH];             /* ...\Saved Games\VGDD2\SneakPreview\ (self test: a scratch folder) */

static int sl_dir(void)
{
    char prof[MAX_PATH], dir[MAX_PATH];
    DWORD n;
    if (g_sl_dir[0]) return 1;
    if (!sv_dirs_final()) return 0;                 /* v10.6.129: no pools before the start-up picked the save slot */
    n = GetEnvironmentVariableA("USERPROFILE", prof, MAX_PATH);
    if (!n || n >= MAX_PATH - 80) return 0;
    sprintf_s(dir, MAX_PATH, "%s\\Saved Games\\VGDD2\\SneakPreview\\", prof);
    if (sv_subdir()[0]) {                           /* saveslots.c: slot 1-10 -> SneakPreview\slotNN\ */
        CreateDirectoryA(dir, NULL);
        strcat_s(dir, MAX_PATH, sv_subdir());
    }
    strcpy_s(g_sl_dir, MAX_PATH, dir);
    return 1;
}

static void sl_dir_forget(void) { g_sl_dir[0] = 0; }   /* v10.6.132 saveslots.c: another save slot loaded at the title */

static void sl_pool_path(char *out, uint32_t id) { sprintf_s(out, MAX_PATH, "%spool_%05u.bin", g_sl_dir, id); }

static uint32_t sl_pool_sum(const SlPool *p) { return df_fnv((const uint8_t *)p, offsetof(SlPool, sum)); }

static int sl_pool_load(uint32_t id, SlPool *p)
{
    char path[MAX_PATH];
    size_t got = 0;
    uint8_t *b;
    int ok;
    memset(p, 0, sizeof *p);
    if (!id || id > 0xFFFF || !sl_dir()) return 0;
    sl_pool_path(path, id);
    b = df_file_read(path, 0, 0, &got);
    ok = b && got == sizeof *p;
    if (ok) memcpy(p, b, sizeof *p);
    free(b);
    ok = ok && memcmp(p->magic, "VGSL", 4) == 0 && p->version == 1 && p->id == id && p->n <= SL_POOL_MAX &&
         p->sum == sl_pool_sum(p);
    if (!ok) { memset(p, 0, sizeof *p); elog("sealed: pool %u missing or damaged", id); }
    return ok;
}

/* a free pool id: one more than the highest file there (wraps to the first unused) */
static uint32_t sl_pool_new_id(void)
{
    char pat[MAX_PATH], path[MAX_PATH];
    WIN32_FIND_DATAA fd;
    HANDLE h;
    uint32_t top = 0, id;
    if (!sl_dir()) return 0;
    sprintf_s(pat, MAX_PATH, "%spool_*.bin", g_sl_dir);
    h = FindFirstFileA(pat, &fd);
    if (h != INVALID_HANDLE_VALUE) {
        do {
            unsigned v = 0;
            if (sscanf_s(fd.cFileName, "pool_%u.bin", &v) == 1 && v > top && v <= 0xFFFF) top = v;
        } while (FindNextFileA(h, &fd));
        FindClose(h);
    }
    if (top < 0xFFFF) return top + 1;
    for (id = 1; id <= 0xFFFF; id++) {
        sl_pool_path(path, id);
        if (GetFileAttributesA(path) == INVALID_FILE_ATTRIBUTES) return id;
    }
    return 0;
}

static int sl_pool_save(SlPool *p)
{
    char path[MAX_PATH], tmp[MAX_PATH];
    HANDLE f;
    DWORD wr = 0;
    int ok;
    if (!sl_dir() || !p->id) return 0;
    memcpy(p->magic, "VGSL", 4);
    p->version = 1;
    p->sum = sl_pool_sum(p);
    CreateDirectoryA(g_sl_dir, NULL);
    sl_pool_path(path, p->id);
    sprintf_s(tmp, MAX_PATH, "%s.tmp", path);
    f = CreateFileA(tmp, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    ok = f != INVALID_HANDLE_VALUE && WriteFile(f, p, (DWORD)sizeof *p, &wr, NULL) && wr == sizeof *p;
    if (f != INVALID_HANDLE_VALUE) CloseHandle(f);
    ok = ok && MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING);
    if (!ok) { DeleteFileA(tmp); elog("sealed: cannot write %s", path); }
    return ok;
}

/* the pool id of a deck record, 0 = not a Sneak Preview deck: the mark at +0x1FC, or {0x5EA1, pool id} in its 30
 * problem codes (record +0x210, u16; written at codes[28..29], found after the first code wherever compaction put it;
 * a real code is <= 0x1D) - the codes survive the deck list's rebuilds, +0x1FC does not (see the editor session) */
static uint32_t sl_deck_pool(const uint8_t *rec)
{
    const uint16_t *codes;
    uint32_t m;
    int k;
    if (!rec || *(const int32_t *)(rec + 0x1D4) != 1) return 0;
    m = *(const uint32_t *)(rec + SL_MARK);
    if ((m & 0xFFFF0000u) == SL_MAGIC && (m & 0xFFFF)) return m & 0xFFFF;
    codes = (const uint16_t *)(rec + 0x210);
    for (k = 1; k < 29; k++)
        if (codes[k] == 0x5EA1 && codes[k + 1] && codes[k + 1] != 0x1D) return codes[k + 1];
    return 0;
}

/* ---- deck rules ------------------------------------------------------------------------------------------------- */

typedef struct SlCount {
    int main, ride, trig, heal, over, sent;
    int ride_grade[4];                      /* ride deck cards of grades 0-3 */
    int ride_bad;                           /* ride deck cards of another grade */
} SlCount;

static void sl_count(const uint8_t *rec, SlCount *c)
{
    int i;
    memset(c, 0, sizeof *c);
    for (i = 0; i < 60; i++) {
        uint32_t id = *(const uint32_t *)(rec + 4 * i) & 0x7FFFFFFFu;
        if (!id) continue;
        c->main++;
        if (sl_is_trigger(id)) {
            int t = sl_trigger(id);
            c->trig++;
            if (t == SL_TRIG_HEAL) c->heal++;
            if (t == SL_TRIG_OVER) c->over++;
        }
        if (sl_sentinel(id)) c->sent++;
    }
    for (i = 0; i < 10; i++) {
        uint32_t id = *(const uint32_t *)(rec + 0xF0 + 4 * i) & 0x7FFFFFFFu;
        int g;
        if (!id) continue;
        c->ride++;
        g = sl_grade(id);
        if (g >= 0 && g <= 3) c->ride_grade[g]++;
        else c->ride_bad++;
        if (sl_sentinel(id)) c->sent++;
    }
}

/* the Sneak Preview deck rules; why = the first rule broken */
static int sl_deck_ok(const uint8_t *rec, const char **why)
{
    SlCount c;
    int g;
    const char *w = NULL;
    sl_count(rec, &c);
    if (c.main != SL_MAIN) w = "main deck is not 26 cards";
    else if (c.ride != SL_RIDE || c.ride_bad) w = "ride deck is not 4 cards of grades 0-3";
    else if (c.trig > SL_MAX_TRIG) w = "more than 9 trigger units";
    else if (c.heal > SL_MAX_HEAL) w = "more than 2 heal triggers";
    else if (c.over > SL_MAX_OVER) w = "more than 1 over trigger";
    else if (c.sent > SL_MAX_SENT) w = "more than 4 sentinels";
    else
        for (g = 0; g < 4 && !w; g++)
            if (c.ride_grade[g] != 1) w = "ride deck needs one card of each grade 0-3";
    if (why) *why = w;
    return w == NULL;
}

/* ---- the CPU's deck from its own 5 packs -------------------------------------------------------------------------- */

/* higher = better pick: rarity group (0 top) first, then power; units before orders */
static int sl_score(uint32_t id, int group)
{
    int s = (6 - (group > 5 ? 5 : group)) * 100000 + sl_power(id) / 1000;
    if (sl_type(id) != 1) s -= 50000;
    return s;
}

static int sl_take_best(const uint32_t *pool, const uint8_t *grp, int n, uint8_t *used, int grade, int want_trigger)
{
    int i, best = -1, bs = 0;
    for (i = 0; i < n; i++) {
        int s;
        if (used[i] || !pool[i]) continue;
        if (sl_is_trigger(pool[i]) != want_trigger) continue;
        if (grade >= 0 && sl_grade(pool[i]) != grade) continue;
        s = sl_score(pool[i], grp ? grp[i] : 5);
        if (best < 0 || s > bs) { best = i; bs = s; }
    }
    if (best >= 0) used[best] = 1;
    return best;
}

/* free[0] = grade 0, free[1..5] = over, critical, draw, front, heal trigger; ride[4], main[26] out; returns cards */
static int sl_build_deck(const uint32_t *pool, const uint8_t *grp, int n, const uint32_t *free_cards, uint32_t *ride,
                         uint32_t *main_deck)
{
    static const int want_grade[4] = {0, 7, 6, 4};      /* non-trigger cards of grades 1-3 in the main deck */
    uint8_t used[SL_POOL_MAX];
    int i, g, k = 0, trig = 0, heal = 0, over = 0, sent = 0, have[4] = {0};
    memset(used, 0, sizeof used);
    if (n > SL_POOL_MAX) n = SL_POOL_MAX;
    memset(ride, 0, SL_RIDE * 4);
    memset(main_deck, 0, SL_MAIN * 4);
    ride[0] = free_cards[0];
    for (g = 1; g <= 3; g++) {
        i = sl_take_best(pool, grp, n, used, g, 0);
        ride[g] = i >= 0 ? pool[i] : 0;
    }
    /* the pool's triggers within the limits */
    for (i = 0; i < n && k < SL_MAIN; i++) {
        int t;
        if (used[i] || !pool[i] || !sl_is_trigger(pool[i]) || trig >= SL_MAX_TRIG) continue;
        t = sl_trigger(pool[i]);
        if ((t == SL_TRIG_HEAL && heal >= SL_MAX_HEAL) || (t == SL_TRIG_OVER && over >= SL_MAX_OVER)) continue;
        used[i] = 1;
        main_deck[k++] = pool[i];
        trig++;
        heal += t == SL_TRIG_HEAL;
        over += t == SL_TRIG_OVER;
    }
    /* free triggers up to 9: an over, 2 heals, then criticals and fronts */
    while (trig < SL_MAX_TRIG && k < SL_MAIN) {
        uint32_t id;
        if (over < SL_MAX_OVER && free_cards[1]) { id = free_cards[1]; over++; }
        else if (heal < SL_MAX_HEAL && free_cards[5]) { id = free_cards[5]; heal++; }
        else if (trig < SL_MAX_TRIG - 2 && free_cards[2]) id = free_cards[2];
        else if (free_cards[4]) id = free_cards[4];
        else if (free_cards[2]) id = free_cards[2];
        else break;
        main_deck[k++] = id;
        trig++;
    }
    /* non-trigger cards by grade, best first (at most 4 sentinels in the whole deck) */
    for (i = 0; i < SL_RIDE; i++) sent += ride[i] && sl_sentinel(ride[i]);
    for (g = 1; g <= 3; g++)
        while (have[g] < want_grade[g] && k < SL_MAIN) {
            i = sl_take_best(pool, grp, n, used, g, 0);
            if (i < 0) break;
            if (sl_sentinel(pool[i]) && sent >= SL_MAX_SENT) continue;
            sent += sl_sentinel(pool[i]);
            main_deck[k++] = pool[i];
            have[g]++;
        }
    /* short of a grade: the best of the rest (any grade), then vanilla grade 0s */
    while (k < SL_MAIN) {
        i = sl_take_best(pool, grp, n, used, -1, 0);
        if (i < 0) break;
        if (sl_sentinel(pool[i]) && sent >= SL_MAX_SENT) continue;
        sent += sl_sentinel(pool[i]);
        main_deck[k++] = pool[i];
    }
    while (k < SL_MAIN && free_cards[0]) main_deck[k++] = free_cards[0];
    return k;
}

/* ---- boosters a Sneak Preview can use -------------------------------------------------------------------------- */
/* supply_list booster rows (table 0x90 section 0xE: char code[32], u16 index at +0x20) whose pack_list section
 * (table 0x98, section = index, rows = card ids) holds Standard cards; nation packs (ORIGINAL_xx) are left out.
 * Grouped by series (the code before its number: D-BT, DZ-BT, D-LBT ...) in chunks of SL_STEP_MAX for the popup. */

#define SL_BOOST_MAX    128
#define SL_STEP_MAX     7                   /* items per popup step (+ Cancel) */
#define SL_CHUNK_MAX    24

typedef struct SlBooster { char code[32]; int index; } SlBooster;
typedef struct SlChunk { int first, count; wchar_t label[48]; } SlChunk;
static uint8_t (*sl_dlc_owned)(int content);   /* dlc_content_owned 0x14025DE80 */
static int sl_rate_exists(const char *code);    /* below */
static SlBooster g_sl_boost[SL_BOOST_MAX];
static SlChunk g_sl_chunk[SL_CHUNK_MAX];
static int g_sl_nboost, g_sl_nchunk, g_sl_scanned;

/* "DZ-BT11" -> series "DZ-BT" (letters and dashes before the first digit) */
static size_t sl_series_len(const char *code)
{
    size_t i = 0;
    while (code[i] && !(code[i] >= '0' && code[i] <= '9')) i++;
    return i;
}

static int sl_boost_cmp(const void *a, const void *b)
{
    const SlBooster *x = (const SlBooster *)a, *y = (const SlBooster *)b;
    size_t lx = sl_series_len(x->code), ly = sl_series_len(y->code);
    int c;
    /* D-BT, DZ-BT, D-LBT, DZ-LBT, then the rest: by series name length then name, then number */
    if (lx != ly) return lx < ly ? -1 : 1;
    if ((c = strncmp(x->code, y->code, lx)) != 0) return c;
    return strcmp(x->code, y->code);
}

/* is pack_list section idx a pack of Standard cards (most of its cards regulation 1)? */
static int sl_pack_standard(int idx)
{
    int i, n = table_count ? table_count(0x98, idx) : 0, std = 0, all = 0;
    for (i = 0; i < n && i < 64; i++) {
        const uint32_t *row = (const uint32_t *)table_row(0x98, idx, i);
        const uint8_t *m = row ? sl_master(*row) : NULL;
        if (!m) continue;
        all++;
        std += (*(const int32_t *)(m + SL_M_REG) & 0xFFFF) == 1;
    }
    return all > 0 && std * 2 > all;
}

static void sl_scan_boosters(void)
{
    int i, n, c;
    if (g_sl_scanned) return;
    g_sl_scanned = 1;
    g_sl_nboost = g_sl_nchunk = 0;
    n = table_count ? table_count(0x90, 0xE) : 0;
    for (i = 0; i < n && g_sl_nboost < SL_BOOST_MAX; i++) {
        const uint8_t *row = (const uint8_t *)table_row(0x90, 0xE, i);
        char code[32];
        if (!row) continue;
        memcpy(code, row, 31);
        code[31] = 0;
        /* boosters only: not the nation / promo packs (ORIGINAL_xx) or the special series (D-SS, DZ-SS: festival
           collections without commons) */
        if (!code[0] || strncmp(code, "ORIGINAL", 8) == 0 || (sl_series_len(code) >= 2 &&
            strncmp(code + sl_series_len(code) - 2, "SS", 2) == 0) || !sl_pack_standard(*(const uint16_t *)(row + 0x20)))
            continue;
        /* a paid DLC booster (content id = high half of the index field, DZ-BT04-08: 61-67) only when owned, as the
           shop's list 0x14023A890 */
        if (*(const uint16_t *)(row + 0x22) && sl_dlc_owned && !sl_dlc_owned(*(const uint16_t *)(row + 0x22))) continue;
        /* only boosters with pack odds (the fan filter tiles D-PR-2025 / CUSTOM have Standard cards but no rate file:
           first in-game test 2026-11-08 listed them) */
        if (!sl_rate_exists(code)) continue;
        strcpy_s(g_sl_boost[g_sl_nboost].code, sizeof g_sl_boost[0].code, code);
        g_sl_boost[g_sl_nboost].index = *(const uint16_t *)(row + 0x20);
        g_sl_nboost++;
    }
    qsort(g_sl_boost, (size_t)g_sl_nboost, sizeof g_sl_boost[0], sl_boost_cmp);
    /* chunks: one series, at most SL_STEP_MAX boosters, split evenly */
    for (i = 0; i < g_sl_nboost && g_sl_nchunk < SL_CHUNK_MAX;) {
        size_t len = sl_series_len(g_sl_boost[i].code);
        int j = i, parts, size, k;
        while (j < g_sl_nboost && sl_series_len(g_sl_boost[j].code) == len &&
               strncmp(g_sl_boost[j].code, g_sl_boost[i].code, len) == 0)
            j++;
        parts = (j - i + SL_STEP_MAX - 1) / SL_STEP_MAX;
        size = (j - i + parts - 1) / parts;
        for (k = i; k < j && g_sl_nchunk < SL_CHUNK_MAX; k += size) {
            SlChunk *ch = &g_sl_chunk[g_sl_nchunk++];
            ch->first = k;
            ch->count = k + size <= j ? size : j - k;
            if (ch->count == 1)
                swprintf_s(ch->label, 48, L"%hs", g_sl_boost[k].code);
            else
                swprintf_s(ch->label, 48, L"%hs \x2013 %hs", g_sl_boost[k].code, g_sl_boost[k + ch->count - 1].code);
        }
        i = j;
    }
    for (c = 0; c < g_sl_nchunk; c++)
        elog("sealed: boosters %s .. %s", g_sl_boost[g_sl_chunk[c].first].code,
             g_sl_boost[g_sl_chunk[c].first + g_sl_chunk[c].count - 1].code);
    elog("sealed: %d Standard booster(s) in %d group(s)", g_sl_nboost, g_sl_nchunk);
}

/* rate file of a booster -> section 0 / 1 rows; 0 when it cannot be read */
static int sl_read_rates(const char *code, SlRate *s0, int *n0, SlRate *s1, int *n1);

/* TBB1 (modding/tbb.py): 'TBB1', u32 16, u32 sections, u32 size, u32 absolute section offsets; a TBL1 section =
 * 'TBL1', u32 16, u32 data size, u32 row stride, rows. Returns the rows of section sec, -1 if it is not there. */
static int sl_tbb_rows(const uint8_t *b, size_t size, uint32_t sec, const uint8_t **rows, uint32_t *stride)
{
    uint32_t n, off, dsz, st;
    const uint8_t *t;
    if (!b || size < 16 || memcmp(b, "TBB1", 4) != 0) return -1;
    n = *(const uint32_t *)(b + 8);
    if (sec >= n || 16 + 4 * (size_t)n > size) return -1;
    off = *(const uint32_t *)(b + 16 + 4 * (size_t)sec);
    if ((size_t)off + 16 > size) return -1;
    t = b + off;
    if (memcmp(t, "TBL1", 4) != 0) return -1;
    dsz = *(const uint32_t *)(t + 8);
    st = *(const uint32_t *)(t + 12);
    if (!st || (size_t)off + 16 + dsz > size) return -1;
    *rows = t + 16;
    *stride = st;
    return (int)(dsz / st);
}

static int sl_rate_section(const uint8_t *b, size_t size, uint32_t sec, SlRate *out)
{
    const uint8_t *rows;
    uint32_t st;
    int i, n = sl_tbb_rows(b, size, sec, &rows, &st), k = 0;
    if (n < 0 || st < 12) return 0;
    for (i = 0; i < n && k < SL_RATE_MAX; i++) {
        const uint32_t *r = (const uint32_t *)(rows + (size_t)i * st);
        if (!r[0] || !r[2]) continue;
        out[k].id = r[0];
        out[k].group = r[1];
        out[k].weight = r[2];
        k++;
    }
    return k;
}

static const uint8_t *(*g_sl_test_rates)(const char *path, size_t *size);   /* self test: a fake archive */

static void sl_rate_path(char *path, size_t cap, const char *code)
{
    char under[32];
    size_t k;
    strncpy_s(under, sizeof under, code, _TRUNCATE);
    for (k = 0; under[k]; k++) if (under[k] == '-') under[k] = '_';
    sprintf_s(path, cap, "table/shop/pack/rate/%s/rate_%s.tbb", code, under);
}

/* does the booster have a rate file with both sections? */
static int sl_rate_exists(const char *code)
{
    char path[160];
    size_t size = 0;
    uint8_t *b = NULL;
    const uint8_t *data, *rows;
    uint32_t st;
    int ok;
    sl_rate_path(path, sizeof path, code);
    if (g_sl_test_rates) data = g_sl_test_rates(path, &size);
    else data = b = df_archive_read(path, &size);
    ok = data && sl_tbb_rows(data, size, 0, &rows, &st) > 0 && sl_tbb_rows(data, size, 1, &rows, &st) > 0;
    free(b);
    return ok;
}

static int sl_read_rates(const char *code, SlRate *s0, int *n0, SlRate *s1, int *n1)
{
    char path[160], under[32];
    size_t size = 0, k;
    uint8_t *b = NULL;
    const uint8_t *data;
    strncpy_s(under, sizeof under, code, _TRUNCATE);
    for (k = 0; under[k]; k++) if (under[k] == '-') under[k] = '_';
    sprintf_s(path, sizeof path, "table/shop/pack/rate/%s/rate_%s.tbb", code, under);
    if (g_sl_test_rates) data = g_sl_test_rates(path, &size);
    else data = b = df_archive_read(path, &size);
    *n0 = data ? sl_rate_section(data, size, 0, s0) : 0;
    *n1 = data ? sl_rate_section(data, size, 1, s1) : 0;
    free(b);
    if (!*n0 || !*n1) { elog("sealed: no pack odds for %s (%s)", code, path); return 0; }
    return 1;
}

/* ---- the pack opening: the shop's own shop::ShopPackOpen, hosted by the deck list (v10.6.71) ---------------------
 * User 2026-11-08: "Yes, add it" (the shop's pack-opening screen for the 5 packs). Research: session b72d8b49 scratchpad
 * sealed_re/pack_open.md. ShopPackOpen (ctor 0x140240570(mem 0xB210, supply index, art variant, 0x28)) shows the 3D pack
 * of the first pack (OPEN prompt, tear), then for every pack the 7 cards face down to flip (decide / mouse swipe, card
 * detail), "k/N" on screen, SKIP ends it; it never touches VP, the collection, the save or the shop seeds (the buy
 * window 0x140242810 does all that before it). Its one need is a loaded ShopRes (g_shop_res 0x140C62950: UI set 1
 * ui/shop/pack_open + the rate tables for the rarity glow, engine v8 adds the fan packs' rate files).
 * Flow:
 *   booster picked (sl_popup_result) -> the pool is opened at once (pending for the editor) and, when ShopRes can be
 *   made: ShopRes as a child task of the DeckMenu (node 0x1404ED860 + name 0x140036940 + CRC, 0x14024B9C0, task_add
 *   0x1404EEE80 / task_start 0x1404EF0F0, as ShopMgr 0x14024C830), the popup closes (result 4). sl_on_menu_update
 *   (deckfilter.c's DeckMenu update hook, every frame): loads it on the next frame (shopres_load 0x14023BDB0) and polls
 *   0x14028E900(res+0x108) / 0x1402BBC00(res+0x1A8); loaded and the list idle (state 1) -> DeckMenu child kind
 *   SL_OPEN_KIND, state 10. The child launcher 0x140373720 is detoured: for that kind it does what the game does for
 *   its own children (fade_out_start 7 on the state's first frame, wait fade_out_done, hide the list UI) and spawns
 *   ShopPackOpen with our 5 packs ({u32 count; 99 x {u32 0; 7 x {id, 1, u8 0, 0, X}}} at +0x391C, X = 1 for the 7th
 *   card = rate section 1), its handle in DeckMenu +0x128, state 2: the list waits for it, fades in, back to state 1.
 *   Then ShopRes is killed (0x1404EA620(node), never before ShopPackOpen ends) and the game's own Standard Create New
 *   starts (kind 6 NationSelect, state 10): nation select, then the editor with the pending pool. Anything that does
 *   not work out (no ShopRes, load timeout, allocation) goes straight on to Standard Create New with the same pool. */

#define SL_OPEN_KIND    0x5EA               /* DeckMenu +0x11140 child kind for the opening (the game's: 0-8) */
#define SL_DM_KIND      0x11140
#define SL_DM_STATE     0x10DB8
#define SL_DM_FRAME     0x10DC8             /* frames in the current state (the launcher fades out on frame 0) */
#define SL_OPEN_TIMEOUT 1800                /* frames to wait for ShopRes / the launch */
#define SL_POOL_MS      1800000             /* a pool opened for a new deck counts for an editor this soon after */

typedef void *(*SlAllocFn)(void);
typedef uint8_t *(*SlNodeNewFn)(void *tmp, void *parent, void *alloc);
typedef void (*SlNameFn)(void *str, const char *name);
typedef void (*SlTaskAddFn)(uint8_t *node, void *obj, void *tmp, void *alloc);
typedef void (*SlTaskStartFn)(uint8_t *node, void *obj);
typedef uint8_t (*SlAliveFn)(void *handle);
typedef void (*SlKillFn)(void *node);
typedef uint8_t *(*SlResNewFn)(void *alloc, void *tmp);
typedef void (*SlResLoadFn)(uint8_t *res);
typedef uint8_t (*SlLoadedFn)(uint8_t *mgr);
typedef uint8_t *(*SlOpenCtorFn)(void *mem, int pack, int variant, int arg);
typedef void (*SlFadeStartFn)(int kind);
typedef uint8_t (*SlFadeDoneFn)(void);
typedef void (*SlShowFn)(void *ui, uint8_t on);
typedef uint64_t (*SlLaunchFn)(uint8_t *dm);

static SlAllocFn sl_alloc_fn;
static SlNodeNewFn sl_node_fn;
static SlNameFn sl_name_fn;
static SlTaskAddFn sl_add_fn;
static SlTaskStartFn sl_start_fn;
static SlAliveFn sl_alive_fn;
static SlKillFn sl_kill_fn;
static SlResNewFn sl_resnew_fn;
static SlResLoadFn sl_resload_fn;
static SlLoadedFn sl_gtix_fn, sl_tbbc_fn;
static SlOpenCtorFn sl_openctor_fn;
static SlFadeStartFn sl_fadeout_fn;
static SlFadeDoneFn sl_fadedone_fn;
static SlShowFn sl_show1_fn, sl_show2_fn, sl_show3_fn;
static SlLaunchFn sl_launch_orig;
static uint8_t **sl_shopres_ptr;            /* &g_shop_res */
static const uint32_t *sl_crc_table;        /* the game's CRC-32 table 0x140832AA0 (task node names) */

enum { SL_OPEN_IDLE, SL_OPEN_LOADING, SL_OPEN_LAUNCH, SL_OPEN_RUNNING };
static int g_sl_open, g_sl_open_ok, g_sl_open_frames, g_sl_open_pack;
static uint8_t *g_sl_open_dm, *g_sl_open_res;
static SlPool g_sl_open_pool;               /* the packs opened at the booster pick (shown, then the editor's) */
static uint32_t g_sl_new_pool;              /* pool opened for the deck the next editor creates */
static ULONGLONG g_sl_new_pool_at;

/* v10.6.72: this player's deck build in a Sneak Preview room (see "the deck build in the room") */
enum { SLB_NONE, SLB_WAIT, SLB_OPENING, SLB_PICKER, SLB_EDIT, SLB_LIST, SLB_CLOSING, SLB_RETRY, SLB_DONE };
static volatile int g_slb_state;
static uint32_t g_slb_pool;                 /* this room session's pool (0 = none yet) */
static uint8_t *g_slb_dm;                   /* the room's deck list (DeckMenu mode 4) of this build */
static int g_slb_tries, g_slb_pack;
static ULONGLONG g_slb_t0;
static void slb_menu_update(uint8_t *dm);   /* the room build section */

/* a child task node of `owner` (a task object: its node at +0xE8) named `name`, as the game makes them */
static uint8_t *sl_node(uint8_t *owner, const char *name, uint8_t *tmp, void **alloc)
{
    uint8_t *node;
    const char *p;
    uint32_t crc;
    *alloc = sl_alloc_fn();
    node = sl_node_fn(tmp, *(void **)(owner + 0xE8), *alloc);
    if (!node) return NULL;
    sl_name_fn(node + 0x18, name);
    crc = (uint32_t)strlen(name);               /* the game starts its CRC at the length */
    for (p = name; *p; p++) crc = (crc >> 8) ^ sl_crc_table[(crc ^ (uint8_t)*p) & 0xFF];
    *(uint32_t *)(node + 0xA0) = crc;
    return node;
}

static int sl_res_alive(void) { return g_sl_open_res && sl_shopres_ptr && *sl_shopres_ptr == g_sl_open_res; }

static void sl_res_kill(void)
{
    if (sl_res_alive()) {
        sl_kill_fn(*(void **)(g_sl_open_res + 0xE8));
        elog("sealed: pack opening: shop resources released");
    }
    g_sl_open_res = NULL;
}

/* the game's Standard Create New (nation select, then the editor that takes the pending pool) */
static void sl_create_standard(uint8_t *dm)
{
    *(int32_t *)(dm + SL_DM_KIND) = 6;
    *(int32_t *)(dm + CF_DM_NEXT) = 10;
    dm[CF_DM_CHANGE] = 1;
}

/* booster picked: ShopRes under the DeckMenu; 1 = the opening is on its way */
static int sl_open_begin(uint8_t *dm, int pack)
{
    uint8_t tmp[64];
    void *alloc;
    uint8_t *node, *res;
    if (!g_sl_open_ok || !dm || !sl_shopres_ptr || *sl_shopres_ptr || g_sl_open != SL_OPEN_IDLE) return 0;
    memset(tmp, 0, sizeof tmp);
    node = sl_node(dm, "ShopRes", tmp, &alloc);
    if (!node) return 0;
    alloc = sl_alloc_fn();
    res = sl_resnew_fn(alloc, tmp);
    if (!res) return 0;
    sl_add_fn(node, res, tmp, alloc);
    sl_start_fn(node, res);
    if (*sl_shopres_ptr != res) { elog("sealed: pack opening: ShopRes did not register"); return 0; }
    g_sl_open_res = res;
    g_sl_open_dm = dm;
    g_sl_open_pack = pack;
    g_sl_open_frames = 0;
    g_sl_open = SL_OPEN_LOADING;
    elog("sealed: pack opening: loading the shop resources (pack %d)", pack);
    return 1;
}

/* our 5 packs into ShopPackOpen (+0x391C: u32 count, then 0x90-byte packs {u32 0; 7 x 0x14 {id, 1, u8 0, 0, X}}) */
static int sl_fill_packs(uint8_t *obj, const SlPool *p)
{
    uint8_t *pk = obj + 0x391C;
    int np = (int)(p->n / SL_PER_PACK), i, k;
    if (np > 99) np = 99;
    memset(pk, 0, 4 + 99 * 0x90);
    *(uint32_t *)pk = (uint32_t)np;
    for (i = 0; i < np; i++)
        for (k = 0; k < SL_PER_PACK; k++) {
            uint8_t *e = pk + 4 + (size_t)i * 0x90 + 4 + (size_t)k * 0x14;
            *(uint32_t *)e = p->cards[i * SL_PER_PACK + k] & 0x7FFFFFFFu;
            *(uint32_t *)(e + 4) = 1;
            *(uint32_t *)(e + 0x10) = k == SL_PER_PACK - 1;
        }
    return np;
}

/* the child launcher for SL_OPEN_KIND; 1 = handled (wait or spawned), 0 = give the game's Standard Create New */
static int sl_launch_open(uint8_t *dm)
{
    uint8_t tmp[64], *node, *obj = NULL;
    void *alloc, *mem;
    int variant = 0, np = 0;
    if (dm != g_sl_open_dm || g_sl_open != SL_OPEN_LAUNCH || !sl_res_alive()) return 0;
    if (*(const int32_t *)(dm + SL_DM_FRAME) == 0) { sl_fadeout_fn(7); return 1; }
    if (!sl_fadedone_fn()) return 1;
    sl_show1_fn(dm + 0x11148, 0);
    sl_show2_fn(dm + 0x188, 0);
    sl_show3_fn(dm + 0x10DD0, 0);
    {   /* pack art: "%s_%02d_ListPack" when the supply row's u16 +0x24 is set (supply_texture_path 0x14006D2C0):
           variant 1 always exists there */
        int i, n = table_count ? table_count(0x90, 0xE) : 0;
        for (i = 0; i < n; i++) {
            const uint8_t *row = (const uint8_t *)table_row(0x90, 0xE, i);
            if (row && *(const uint16_t *)(row + 0x20) == g_sl_open_pack) { variant = *(const uint16_t *)(row + 0x24) ? 1 : 0; break; }
        }
    }
    memset(tmp, 0, sizeof tmp);
    node = sl_node(dm, "shop::ShopPackOpen", tmp, &alloc);
    alloc = sl_alloc_fn();
    mem = node && alloc ? (*(void *(**)(void *, size_t, void *))(*(uint8_t **)alloc + 8))(alloc, 0xB210, tmp) : NULL;
    if (mem) obj = sl_openctor_fn(mem, g_sl_open_pack, variant, 0x28);
    if (obj) {
        sl_add_fn(node, obj, tmp, alloc);
        sl_start_fn(node, obj);
        np = sl_fill_packs(obj, &g_sl_open_pool);
        memcpy(dm + 0x128, obj + 0xA8, 8);
        memcpy(dm + 0x130, obj + 0xB0, 16);
    }
    dm[CF_DM_CHANGE] = 1;                      /* state 2: wait for it (no child: straight back to the list) */
    *(int32_t *)(dm + CF_DM_NEXT) = 2;
    g_sl_open = SL_OPEN_RUNNING;
    elog("sealed: pack opening: %s (%d packs, art variant %d)", obj ? "started" : "could not start", np, variant);
    return 1;
}

static uint64_t sl_launch_hook(uint8_t *dm)
{
    if (dm && *(const int32_t *)(dm + SL_DM_KIND) == SL_OPEN_KIND) {
        int handled = 0;
        GUARDED("sealed: pack opening launch", handled = sl_launch_open(dm));
        if (handled) return 0;
        GUARDED("sealed: pack opening launch", sl_res_kill());
        g_sl_open = SL_OPEN_IDLE;
        *(int32_t *)(dm + SL_DM_KIND) = 6;      /* not ready: the game's Standard Create New right away */
        elog("sealed: pack opening skipped: straight to the new deck");
    }
    return sl_launch_orig(dm);
}

/* deckfilter.c's DeckMenu update hook, every frame */
static void sl_on_menu_update(uint8_t *dm)
{
    int idle;
    slb_menu_update(dm);                        /* v10.6.72: the deck build in a Sneak Preview room */
    if (g_sl_open == SL_OPEN_IDLE || !dm || dm != g_sl_open_dm) return;
    g_sl_open_frames++;
    idle = *(const int32_t *)(dm + SL_DM_STATE) == 1 && !dm[CF_DM_CHANGE];
    switch (g_sl_open) {
    case SL_OPEN_LOADING:
        if (!sl_res_alive() || g_sl_open_frames > SL_OPEN_TIMEOUT) {
            elog("sealed: pack opening: shop resources %s: straight to the new deck", sl_res_alive() ? "too slow" : "gone");
            sl_res_kill();
            g_sl_open = SL_OPEN_IDLE;
            if (idle) sl_create_standard(dm);
            else g_sl_open = SL_OPEN_RUNNING;   /* start it once the list is idle */
            break;
        }
        if (g_sl_open_frames == 2) sl_resload_fn(g_sl_open_res);
        if (g_sl_open_frames > 2 && idle && sl_gtix_fn(g_sl_open_res + 0x108) && sl_tbbc_fn(g_sl_open_res + 0x1A8)) {
            *(int32_t *)(dm + SL_DM_KIND) = SL_OPEN_KIND;
            *(int32_t *)(dm + CF_DM_NEXT) = 10;
            dm[CF_DM_CHANGE] = 1;
            g_sl_open = SL_OPEN_LAUNCH;
            g_sl_open_frames = 0;
        }
        break;
    case SL_OPEN_LAUNCH:
        if (g_sl_open_frames > SL_OPEN_TIMEOUT) { sl_res_kill(); g_sl_open = SL_OPEN_RUNNING; }
        break;
    case SL_OPEN_RUNNING:                       /* the opening ended and the list is back: on to the new deck */
        if (idle && !sl_alive_fn(dm + 0x128)) {
            sl_res_kill();
            g_sl_open = SL_OPEN_IDLE;
            sl_create_standard(dm);
            elog("sealed: pack opening done: nation select for the new deck");
        }
        break;
    }
}

static void sl_open_closed(uint8_t *dm)
{
    if (dm && dm == g_sl_open_dm) {             /* its child tasks (ShopRes, ShopPackOpen) go with its node */
        g_sl_open = SL_OPEN_IDLE;
        g_sl_open_dm = NULL;
        g_sl_open_res = NULL;
    }
}

static int sl_new_pool(int b, SlPool *p);    /* the editor section */

/* ---- the create popup: "{Std} Create New (Sneak Preview)", then booster group, then booster ------------------------
 * Runs inside clanfmt.c's popup hooks (cf_create_items_hook / cf_create_result_hook call these first / after), with
 * the same mechanics (see clanfmt.c's header): the item goes in right after the game's Standard Create New; a step =
 * the popup state again (+0x10DBC = 9, +0x10DC4 = 1) whose items become ours, the game's Cancel last; the booster
 * picked -> the game's own Standard Create New result (nation select, then the editor), the booster kept for the
 * editor that opens next. */

#define SL_NEW_MS       300000              /* a booster picked counts for an editor opening this soon after */

enum { SL_POP_NONE, SL_POP_CREATE, SL_POP_SERIES, SL_POP_BOOSTER };
static int g_sl_pop, g_sl_next, g_sl_ins, g_sl_std, g_sl_items, g_sl_chunk_sel;
static uint8_t *g_sl_pop_dm, *g_sl_next_dm;
static int g_sl_item[SL_STEP_MAX];
static int g_sl_new_booster = -1;           /* g_sl_boost index for the deck the next editor creates */
static ULONGLONG g_sl_new_at;
static wchar_t g_sl_create_text[96];
static const wchar_t g_sl_series_title[] = L"Sneak Preview Sealed: select a booster series.";
static const wchar_t g_sl_booster_title[] = L"Open 5 packs of which booster?";

static void sl_reopen(Regs *r, uint8_t *dm, int step)
{
    g_sl_next = step;
    g_sl_next_dm = dm;
    *(int32_t *)(dm + CF_DM_NEXT) = 9;
    dm[CF_DM_CHANGE] = 1;
    r->resume = (uint64_t)RVA(CF_POPUP_END);
}

/* the group or booster step: the game's items (Cancel last) become ours; 0 = not one of our steps */
static int sl_step_items(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi, *list = (uint8_t *)r->rsp + 0x20;
    int32_t *count = (int32_t *)(list + 0xC);
    int step = dm && dm == g_sl_next_dm ? g_sl_next : SL_POP_NONE, n = *count, k = 0, i;
    const wchar_t *cancel;
    g_sl_pop = SL_POP_NONE;
    g_sl_next = SL_POP_NONE;
    g_sl_next_dm = NULL;
    if (step == SL_POP_NONE || n < 1 || n > 8) return 0;
    __try {
        cancel = cf_item_text(list, n - 1);
        if (step == SL_POP_SERIES)
            for (i = 0; i < g_sl_nchunk && k < SL_STEP_MAX; i++) g_sl_item[k++] = i;
        else if (g_sl_chunk_sel >= 0 && g_sl_chunk_sel < g_sl_nchunk)
            for (i = 0; i < g_sl_chunk[g_sl_chunk_sel].count && k < SL_STEP_MAX; i++)
                g_sl_item[k++] = g_sl_chunk[g_sl_chunk_sel].first + i;
        if (!k) return 0;
        cf_list_realloc(list, k + 1);
        for (i = 0; i < k; i++) {
            static wchar_t names[SL_STEP_MAX][96];
            const wchar_t *t;
            if (step == SL_POP_SERIES) t = g_sl_chunk[g_sl_item[i]].label;
            else {
                /* the booster's name in the current language (supply_list.mbb section 0, "[D-BT01] Genesis of the
                   Five Greats"; U+E001 line breaks -> spaces), else its code */
                const SlBooster *bo = &g_sl_boost[g_sl_item[i]];
                const wchar_t *nm = cf_text(0x90, 0, bo->index);
                size_t j, o = 0;
                if (nm && nm[0]) {
                    for (j = 0; nm[j] && o + 1 < 96; j++) {
                        wchar_t ch = nm[j] == 0xE001 ? L' ' : nm[j];
                        if (ch == L' ' && (o == 0 || names[i][o - 1] == L' ')) continue;
                        names[i][o++] = ch;
                    }
                    names[i][o] = 0;
                } else {
                    swprintf_s(names[i], 96, L"%hs", bo->code);
                }
                t = names[i];
            }
            cf_item_set(list, i, t);
        }
        cf_item_set(list, k, cancel);
        *count = k + 1;
        g_sl_items = k;
        *(const wchar_t **)((uint8_t *)r->rsp + 0x70) = step == SL_POP_SERIES ? g_sl_series_title : g_sl_booster_title;
        r->rax = 0;
        g_sl_pop = step;
        g_sl_pop_dm = dm;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        g_sl_pop = SL_POP_NONE;
        elog("sealed: fault while building a popup step");
    }
    return 1;
}

/* after clanfmt.c made the create popup: our item right after the game's Standard Create New */
static int g_sl_offline_create;             /* 0: no DECK BUILD item (user 2026-11-08: Sneak Preview rooms only) */

static void sl_add_create(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi, *list = (uint8_t *)r->rsp + 0x20;
    int32_t *count = (int32_t *)(list + 0xC);
    int n = *count;
    if (!g_sl_offline_create || !g_sl_ok || !dm || n < 2 || n > 8 || g_cf_pop == CF_POP_NATION || g_cf_pop == CF_POP_CLAN) return;
    __try {
        const wchar_t *std = cf_text(0x8A, 5, 0);
        uint8_t *items;
        if (*(const int32_t *)(dm + CF_DM_FILTER) == 2 || !std || cf_item_text(list, 0) != std) return;
        sl_scan_boosters();
        if (!g_sl_nchunk) return;
        g_sl_new_booster = -1;                  /* a fresh choice */
        g_sl_new_pool = 0;
        swprintf_s(g_sl_create_text, 96, L"%ls (Sneak Preview)", std);
        cf_list_realloc(list, n + 1);
        items = *(uint8_t **)(list + 0x18);
        memmove(items + 2 * 16, items + 1 * 16, (size_t)(n - 1) * 16);
        cf_item_set(list, 1, g_sl_create_text);
        *count = n + 1;
        if ((int32_t)r->rax >= 1) r->rax = (uint32_t)((int32_t)r->rax + 1);
        g_sl_pop = SL_POP_CREATE;
        g_sl_pop_dm = dm;
        g_sl_ins = 1;
        g_sl_std = 0;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        g_sl_pop = SL_POP_NONE;
        elog("sealed: fault while adding the create item");
    }
}

/* the popup's result (eax = 5 + item): 1 = handled here, 0 = clanfmt.c / the game go on (item shifted back) */
static int sl_popup_result(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi;
    int pop = g_sl_pop, code = (int32_t)r->rax, it = code - 5;
    g_sl_pop = SL_POP_NONE;
    if (pop == SL_POP_NONE || !dm || dm != g_sl_pop_dm) return 0;
    switch (pop) {
    case SL_POP_CREATE:
        if (it == g_sl_ins) {
            g_cf_pop = CF_POP_GAME;
            sl_reopen(r, dm, g_sl_nchunk > 1 ? SL_POP_SERIES : SL_POP_BOOSTER);
            g_sl_chunk_sel = 0;
            return 1;
        }
        if (it > g_sl_ins && it < 100) r->rax = (uint32_t)(code - 1);
        return 0;
    case SL_POP_SERIES:
        if (it >= 0 && it < g_sl_items) {
            g_sl_chunk_sel = g_sl_item[it];
            sl_reopen(r, dm, SL_POP_BOOSTER);
        } else {
            r->rax = 4;                         /* Cancel / B: back to the list */
        }
        return 1;
    case SL_POP_BOOSTER:
        if (it >= 0 && it < g_sl_items) {
            int b = g_sl_item[it], opening = 0;
            elog("sealed: new Sneak Preview deck, booster %s", g_sl_boost[b].code);
            /* the packs are opened now; the shop's opening shows them, then the game's Standard Create New
               (sl_on_menu_update); without the opening: Standard Create New at once, same pool */
            if (sl_new_pool(b, &g_sl_open_pool)) {
                g_sl_new_pool = g_sl_open_pool.id;
                g_sl_new_pool_at = GetTickCount64();
                GUARDED("sealed: pack opening", opening = sl_open_begin(dm, g_sl_boost[b].index));
            } else {
                g_sl_new_booster = b;           /* the editor tries again */
                g_sl_new_at = GetTickCount64();
            }
            r->rax = opening ? 4u : (uint32_t)(5 + g_sl_std);   /* 4 = back to the list; 5 + std = Standard Create New */
        } else if (it == g_sl_items && g_sl_nchunk > 1) {
            sl_reopen(r, dm, SL_POP_SERIES);    /* Cancel: back to the groups */
        } else {
            r->rax = 4;
        }
        return 1;
    }
    return 0;
}

static void sl_menu_closed(uint8_t *dm)
{
    sl_open_closed(dm);
    if (dm && dm == g_slb_dm) g_slb_dm = NULL;  /* v10.6.72: the room's state-8 step sees what it left */
    if (dm == g_sl_pop_dm) { g_sl_pop = SL_POP_NONE; g_sl_pop_dm = NULL; }
    if (dm == g_sl_next_dm) { g_sl_next = SL_POP_NONE; g_sl_next_dm = NULL; }
}

/* ---- the deck editor: the pool is the card list ------------------------------------------------------------------
 * clanfmt.c's editor init / rebuild / owned-list / save hooks call these. The owned-card list 0x14035C760(list,
 * regulation, nation) fills 8-byte entries {card id, copies owned} at list +0x20 (count +0x14, room +0x18 = twice the
 * card data's size), two per card: the id, and id | 0x80000000 (the per-copy flag) with its own count; sorted at the
 * end. For a Sneak Preview editor it becomes the pool's cards with their counts + the free cards of the editor's
 * nation (SL_FREE_COPIES each), and nothing else. */

#define SL_FREE_COPIES  16

static uint8_t *g_sl_edit;                  /* the deck editor working on a Sneak Preview deck */
static SlPool g_sl_pool;                    /* its pool */
static int g_sl_build;                      /* the next owned-card list is the pool */

/* open 5 packs of booster b into a new pool file */
static int sl_new_pool(int b, SlPool *p)
{
    static SlRate s0[SL_RATE_MAX], s1[SL_RATE_MAX];
    int n0, n1;
    memset(p, 0, sizeof *p);
    if (b < 0 || b >= g_sl_nboost || !sl_read_rates(g_sl_boost[b].code, s0, &n0, s1, &n1)) return 0;
    p->seed = (uint32_t)(GetTickCount64() ^ __rdtsc() ^ ((uint64_t)GetCurrentProcessId() << 16));
    strcpy_s(p->booster, sizeof p->booster, g_sl_boost[b].code);
    p->n = (uint32_t)sl_open_packs(s0, n0, s1, n1, SL_PACKS, p->seed, p->cards, p->group, SL_POOL_MAX);
    p->id = sl_pool_new_id();
    if (!p->n || !p->id || !sl_pool_save(p)) { memset(p, 0, sizeof *p); return 0; }
    elog("sealed: opened %d packs of %s: %u cards, pool %u (seed %08X)", SL_PACKS, p->booster, p->n, p->id, p->seed);
    return 1;
}

/* editor init (rsi = menu::DeckCustom), after clanfmt.c's: a marked deck's pool, or a new deck right after a
 * booster was picked -> open the packs */
static void sl_editor_init(uint8_t *ed)
{
    int b = g_sl_new_booster, fresh = b >= 0 && GetTickCount64() - g_sl_new_at < SL_NEW_MS;
    uint32_t np = g_sl_new_pool && GetTickCount64() - g_sl_new_pool_at < SL_POOL_MS ? g_sl_new_pool : 0;
    g_sl_edit = NULL;
    g_sl_build = 0;
    if (!ed) return;
    GUARDED("sealed: editor", {
        int slot = *(const int32_t *)(ed + CF_ED_SLOT), reg = *(const int32_t *)(ed + CF_ED_REG);
        const uint8_t *rec;
        uint32_t pool;
        if (reg == 1 && slot >= 0 && slot < DF_SLOTS) {
            rec = df_live() + (size_t)slot * DF_REC;
            pool = sl_deck_pool(rec);
            if (pool) {
                if (!sl_pool_load(pool, &g_sl_pool)) g_sl_pool.id = pool;     /* lost file: free cards only */
                g_sl_edit = ed;
            } else if (np && !df_used(rec)) {   /* the pool opened at the booster pick (and shown) */
                g_sl_new_pool = 0;
                g_sl_new_booster = -1;
                if (!sl_pool_load(np, &g_sl_pool)) g_sl_pool.id = np;
                g_sl_edit = ed;
            } else if (fresh && !df_used(rec)) {
                g_sl_new_booster = -1;
                if (sl_new_pool(b, &g_sl_pool)) g_sl_edit = ed;
            }
        }
    });
    if (g_sl_edit) {
        g_sl_build = 1;
        elog("sealed: the deck editor lists pool %u (%s, %u cards) + free cards", g_sl_pool.id, g_sl_pool.booster,
             g_sl_pool.n);
    }
}

static void sl_editor_rebuild(uint8_t *ed)
{
    if (ed && ed == g_sl_edit) g_sl_build = 1;
}

static int sl_entry_cmp(const void *a, const void *b)
{
    uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
    return x < y ? -1 : x > y;
}

/* the owned-card list = the pool + free cards; 1 = done (clanfmt.c skips its own filter) */
static int sl_owned(uint8_t *list, int reg, int nation)
{
    uint32_t ids[SL_POOL_MAX + 6], cnt[SL_POOL_MAX + 6];
    const uint32_t *fr;
    int build = g_sl_build, n = 0, i, k, cap;
    uint8_t *a;
    g_sl_build = 0;
    if (!build || reg != 1) return 0;
    a = *(uint8_t **)(list + 0x20);
    cap = *(const int32_t *)(list + 0x18);
    if (!a || cap <= 0) return 0;
    fr = sl_free_of(nation);
    for (i = 0; i < (int)g_sl_pool.n && i < SL_POOL_MAX; i++) {
        uint32_t id = g_sl_pool.cards[i] & 0x7FFFFFFFu;
        if (!id || !sl_master(id)) continue;
        for (k = 0; k < n && ids[k] != id; k++) {}
        if (k == n) { ids[n] = id; cnt[n] = 0; n++; }
        cnt[k]++;
    }
    for (i = 0; i < 6; i++) {
        uint32_t id = fr[i];
        if (!sl_master(id)) continue;
        for (k = 0; k < n && ids[k] != id; k++) {}
        if (k == n) { ids[n] = id; cnt[n] = 0; n++; }
        cnt[k] += SL_FREE_COPIES;
    }
    if (n > cap) n = cap;
    for (i = 0; i < n; i++) {
        *(uint32_t *)(a + 8 * i) = ids[i];
        *(uint32_t *)(a + 8 * i + 4) = cnt[i];
    }
    qsort(a, (size_t)n, 8, sl_entry_cmp);
    *(int32_t *)(list + 0x14) = n;
    return 1;
}

/* the editor's save: the record gets the mark */
static void sl_stamp(const uint8_t *ed, uint8_t *rec)
{
    if (ed && ed == g_sl_edit && g_sl_pool.id && rec && *(const int32_t *)(rec + 0x1D4) == 1) {
        *(uint32_t *)(rec + SL_MARK) = SL_MAGIC | (g_sl_pool.id & 0xFFFF);
        *(uint16_t *)(rec + 0x210 + 2 * 28) = 0x5EA1;                    /* codes[28..29]: survives the deck list */
        *(uint16_t *)(rec + 0x210 + 2 * 29) = (uint16_t)g_sl_pool.id;
    }
}

/* ---- deck checks ------------------------------------------------------------------------------------------------
 * The deck check 0x140284DD0(info, flag) reads a deck info the game fills from a record with 0x140285290(info, record,
 * flag) (counts at +0xA8 main, +0xBC + 4t triggers of type t, +0xF4 sentinels ...). The fill is detoured: a Sneak
 * Preview record's info is noted (with a copy of the record), and the check of a noted info applies sl_deck_ok. */

#define SL_NOTES        8
typedef struct SlNote { const uint8_t *info; uint8_t rec[0x250]; } SlNote;
static SlNote g_sl_notes[SL_NOTES];
static int g_sl_note_next;

static void sl_note_fill(const uint8_t *info, const uint8_t *rec)
{
    int i;
    for (i = 0; i < SL_NOTES; i++)
        if (g_sl_notes[i].info == info) break;
    if (!sl_deck_pool(rec)) {                   /* a plain deck now fills this info */
        if (i < SL_NOTES) g_sl_notes[i].info = NULL;
        return;
    }
    if (i == SL_NOTES) { i = g_sl_note_next; g_sl_note_next = (g_sl_note_next + 1) % SL_NOTES; }
    g_sl_notes[i].info = info;
    memcpy(g_sl_notes[i].rec, rec, sizeof g_sl_notes[i].rec);
}

static int sl_check_fight(const uint8_t *info);

/* a Sneak Preview room: STANDARD with the unused Replay Watch Permission off (clanfmt.c's room popup item 5) */
static int (*g_sl_test_room)(void);         /* self test */
static int sl_room_sealed(void)
{
    if (g_sl_test_room) return g_sl_test_room();
    return cf_room_flag_off() && cf_room_regulation() == 0;
}

static int slb_sit_check(const uint8_t *info);    /* the room build section */

/* the deck check (clanfmt.c's detour, ret = its return address): -1 = not a Sneak Preview deck info (the game's
 * check), else 0 / 1. In fight_setup: by shape (sl_check_fight). Sitting down in a Sneak Preview room (the selected
 * deck check 0x14028C3F0, return 0x14028C6EE): slb_sit_check. In deck lists: Sneak Preview decks are usable in DECK
 * BUILD (DeckMenu mode 0) and a Sneak Preview room's picker (mode 4) - there only the decks of this room session's
 * pool (v10.6.72); other pickers show them as "Cannot Use", and a Sneak Preview room's picker shows plain decks so. */
static int sl_check_info(const uint8_t *info, const void *ret)
{
    int i;
    const char *why = NULL;
    if (!g_sl_ok || !info) return -1;
    if (ret == (const void *)RVA(0x14016e8f6)) return sl_check_fight(info);
    if (ret == (const void *)RVA(0x14028c6ee)) {
        int sit = slb_sit_check(info);
        if (sit >= 0) return sit;
    }
    for (i = 0; i < SL_NOTES; i++)
        if (g_sl_notes[i].info == info) {
            static const char *last;
            int ok;
            if (g_cf_row_list) {
                int mode = *(const int32_t *)(g_cf_row_list - CF_DM_LIST + 0x14FC8);
                if (mode != 0 && !(mode == 4 && sl_room_sealed())) return 0;
                if (mode == 4 && sl_deck_pool(g_sl_notes[i].rec) != g_slb_pool) return 0;   /* another session's */
            }
            ok = sl_deck_ok(g_sl_notes[i].rec, &why);
            if (!ok && why != last) elog("sealed: deck not ready: %s", why);
            last = ok ? NULL : why;
            return ok;
        }
    /* a plain deck in a Sneak Preview room's picker: Cannot Use */
    if (g_cf_row_list && *(const int32_t *)(g_cf_row_list - CF_DM_LIST + 0x14FC8) == 4 && sl_room_sealed()) return 0;
    return -1;
}

typedef uint8_t (*SlFillFn)(uint8_t *info, const uint8_t *rec, uint8_t flag);   /* 0x140285290 */
static SlFillFn sl_fill_orig;

static volatile LONG g_sl_fill_depth;       /* inside a fill of a Sneak Preview record (copy limit 60) */

static uint8_t sl_fill_hook(uint8_t *info, const uint8_t *rec, uint8_t flag)
{
    uint8_t ret;
    int sealed = 0;
    GUARDED("sealed: deck info", sealed = sl_deck_pool(rec) != 0);
    if (sealed) InterlockedIncrement(&g_sl_fill_depth);
    ret = sl_fill_orig(info, rec, flag);
    if (sealed) InterlockedDecrement(&g_sl_fill_depth);
    GUARDED("sealed: deck info", sl_note_fill(info, rec));
    return ret;
}

/* ---- CPU FIGHT with a Sneak Preview deck ---------------------------------------------------------------------------
 * cpu_fight_launch 0x1401EC410 (rsi = menu::CpuFight, rbp = frame): the deck record the player picked is a 0x250 copy
 * at rbp+0xA80 (its +0x1FC = our mark), FightSetup at rbp+0x400, CPU record 1 at rbp+0x668 (0x268 = recipe 0x200 +
 * player fields; +0x20C AI script). Mid hook 0x1401ECA84 (both records built, before fight_setup_options): the CPU
 * gets its own 5 packs of the same booster, a deck built from them (sl_build_deck), and AI script 99 (the generic
 * D-SD01 logic) whose card table fight_ai_var_0099 is swapped for one listing its cards (sl_ai_build, below).
 * The record is rebuilt the way replay.c does: player_record_to_flat 0x140358A10 -> edit the deck part (flat+0x10,
 * save format) -> player_record_from_flat 0x140358490. The mark itself never reaches fight records (to_flat does not
 * write +0x1FC), so fights recognise Sneak Preview decks by their shape (sl_shape_ok). */

#define SL_CPU_AI       99                  /* fight_ai_0099 / fight_ai_var_0099 (D-SD01): always in the archive */

typedef void (*SlFlatFn)(void *record, void *flat);
static SlFlatFn sl_to_flat, sl_from_flat;
static int g_sl_cpu_armed;                  /* the next fight setup is a Sneak Preview CPU fight */
static int g_sl_ai_live;                    /* this fight's CPU reads g_sl_ai_text */
static char *g_sl_ai_text;                  /* generated fight_ai_var (Lua source) */
static size_t g_sl_ai_len;

/* the nation most cards of a pool belong to (1-6; 0 = none) */
static int sl_pool_nation(const uint32_t *ids, int n)
{
    int cnt[8] = {0}, i, best = 0;
    for (i = 0; i < n; i++) {
        const uint8_t *m = sl_master(ids[i]);
        int na = m ? *(const int32_t *)(m + SL_M_NATION) : 0;
        if (na >= 1 && na <= 6) cnt[na]++;
    }
    for (i = 1; i <= 6; i++)
        if (cnt[i] > cnt[best]) best = i;
    return best;
}

/* ---- the CPU card table (Lua source for fight_ai_var_0099) ------------------------------------------------------
 * Same shape as the game's var scripts (decompiled var_0099, session 92b954ac scratchpad ai_c/dis): TableSetInit()
 * returns DeckCardTbl = {id, no, grade, prio, guardPrio, Skl0-2_prio, Commonflag, name} per card (then
 * CreatePrisonInDeckCardList), eCardName = Enum(names in row order), eValueName / ValueList, eComPrioName = Enum(Ride,
 * NCall, PayCostRideDeck, RemovePrison, Heal, CBCost, SBCost, HandCost) with one 8-number ComPrioList row per card,
 * eUniquePrioName = Enum("OverDress") with a {0} row per card. The 15 rows of var_0099 come first unchanged (the
 * 0099 logic names those cards), then every other card of the deck: the AI looks cards up by id, and a card
 * missing there made it cancel whole decisions (never ride or call). */

typedef struct SlAiRow { uint32_t id; int grade, prio, guard, skl0, skl1, skl2, com[8]; char name[20]; } SlAiRow;
static const SlAiRow g_sl_ai_0099[15] = {
    {1, 3, 32, 0, 1, 1, 0, {4, 0, 3, 0, 1, 0, 0, 0}, "Nirvana"},
    {5, 3, 31, 0, 1, 1, 0, {1, 13, 10, 0, 1, 0, 0, 0}, "InfernoSword"},
    {2, 2, 22, 10, 1, 3, 0, {3, 11, 10, 0, 1, 0, 0, 0}, "Reiyu"},
    {6, 2, 21, 12, 1, 1, 0, {0, 12, 8, 0, 1, 0, 0, 0}, "Vairina"},
    {3, 1, 12, 22, 6, 0, 0, {2, 9, 9, 0, 1, 0, 0, 0}, "Rino"},
    {7, 1, 11, 20, 7, 1, 0, {0, 10, 11, 0, 1, 0, 0, 0}, "Ankybowler"},
    {8, 1, 0, 21, 1, 1, 1, {0, 0, 2, 0, 1, 0, 0, 0}, "HayashiKaze"},
    {9, 0, 4, 0, 1, 1, 0, {0, 0, 14, 0, 3, 0, 0, 0}, "Trickstar"},
    {10, 0, 3, 30, 0, 0, 0, {0, 0, 1, 0, 2, 0, 0, 0}, "Olbaria"},
    {11, 0, 2, 31, 0, 0, 0, {0, 0, 12, 0, 2, 0, 0, 0}, "Zonne"},
    {12, 0, 1, 32, 0, 0, 0, {0, 0, 15, 0, 2, 0, 0, 0}, "ChoKuuSha"},
    {13, 0, 1, 32, 0, 0, 0, {0, 0, 12, 0, 2, 0, 0, 0}, "Nikko"},
    {14, 0, 1, 32, 0, 0, 0, {0, 0, 12, 0, 2, 0, 0, 0}, "Rona"},
    {4, 0, 1, 0, 0, 0, 0, {0, 0, 15, 0, 1, 0, 0, 0}, "SunriseEgg"},
    {15, 2, 1, 0, 0, 0, 0, {0, 0, 13, 0, 1, 0, 0, 0}, "SunburstEvo"}};

/* priorities for a card the game's tables do not know, in the style of the starter's: grade 3 rides and calls first,
 * grade 0 triggers guard first and go first for the ride deck cost, sentinels stay in hand */
static void sl_ai_row(uint32_t id, SlAiRow *o)
{
    int g = sl_grade(id), trig = sl_is_trigger(id), sent = sl_sentinel(id), unit = sl_type(id) == 1;
    int pw = sl_power(id) / 1000;
    if (g < 0) g = 0;
    memset(o, 0, sizeof *o);
    o->id = id;
    o->grade = g;
    o->prio = trig ? 2 : g * 10 + 2 + (pw > 9 ? 9 : pw < 0 ? 0 : pw) / 3;
    o->guard = trig ? 31 : g == 0 ? 25 : g == 1 ? 20 + (sent ? 1 : 0) : g == 2 ? 11 : 0;
    o->skl0 = o->skl1 = 1;
    o->com[0] = g >= 3 ? 2 : g >= 1 ? 1 : 0;                          /* Ride */
    o->com[1] = trig || sent || !unit || g == 0 ? 0 : g * 2 + 7;      /* NCall: G1 9, G2 11, G3 13 */
    o->com[2] = trig ? (sl_trigger(id) == SL_TRIG_OVER ? 1 : 12) : sent ? 2 : g == 0 ? 13 : 8 + g;   /* ride cost */
    o->com[4] = trig ? 2 : 1;                                         /* Heal */
    sprintf_s(o->name, sizeof o->name, "C%u", id);
}

static void sl_ai_build(const uint32_t *ride, const uint32_t *main_deck)
{
    SlAiRow rows[15 + SL_RIDE + SL_MAIN];
    int n = 0, i, k;
    size_t cap = 24576, o = 0;
    char *t;
    for (i = 0; i < 15; i++) rows[n++] = g_sl_ai_0099[i];
    for (i = 0; i < SL_RIDE + SL_MAIN; i++) {
        uint32_t id = (i < SL_RIDE ? ride[i] : main_deck[i - SL_RIDE]) & 0x7FFFFFFFu;
        if (!id) continue;
        for (k = 0; k < n && rows[k].id != id; k++) {}
        if (k == n) sl_ai_row(id, &rows[n++]);
    }
    free(g_sl_ai_text);
    g_sl_ai_text = t = (char *)malloc(cap);
    g_sl_ai_len = 0;
    if (!t) return;
#define SL_PUT(...) do { int w_ = _snprintf_s(t + o, cap - o, _TRUNCATE, __VA_ARGS__); if (w_ > 0) o += (size_t)w_; } while (0)
    SL_PUT("-- VGDD2 engine: Sneak Preview CPU card table (sealed.c)\nfunction TableSetInit()\nDeckCardTbl = {\n");
    for (i = 0; i < n; i++)
        SL_PUT("{id=%u, no=\"SP\", grade=%d, prio=%d, guardPrio=%d, Skl0_prio=%d, Skl1_prio=%d, Skl2_prio=%d, "
               "Commonflag=0, name=\"%s\"},\n", rows[i].id, rows[i].grade, rows[i].prio, rows[i].guard, rows[i].skl0,
               rows[i].skl1, rows[i].skl2, rows[i].name);
    SL_PUT("}\nDeckCardTbl = CreatePrisonInDeckCardList(DeckCardTbl)\nreturn DeckCardTbl\nend\neCardName = Enum(");
    for (i = 0; i < n; i++) SL_PUT("%s\"%s\"", i ? ", " : "", rows[i].name);
    SL_PUT(")\neValueName = Enum(\"Turn\")\nValueList = {{eWentSelect_First}}\n"
           "eComPrioName = Enum(\"Ride\", \"NCall\", \"PayCostRideDeck\", \"RemovePrison\", \"Heal\", \"CBCost\", "
           "\"SBCost\", \"HandCost\")\nComPrioList = {\n");
    for (i = 0; i < n; i++)
        SL_PUT("{%d, %d, %d, %d, %d, %d, %d, %d},\n", rows[i].com[0], rows[i].com[1], rows[i].com[2], rows[i].com[3],
               rows[i].com[4], rows[i].com[5], rows[i].com[6], rows[i].com[7]);
    SL_PUT("}\neUniquePrioName = Enum(\"OverDress\")\nUniquePrioList = {\n");
    for (i = 0; i < n; i++) SL_PUT("{0},\n");
    SL_PUT("}\n");
#undef SL_PUT
    g_sl_ai_len = o < cap - 1 ? o : 0;          /* a cut-off table is no table */
}

/* the CPU's deck from 5 packs of `booster`; 1 = done */
static int sl_cpu_deck(const char *booster, uint32_t seed, uint32_t *ride, uint32_t *main_deck, int *nation)
{
    static SlRate s0[SL_RATE_MAX], s1[SL_RATE_MAX];
    uint32_t pool[SL_POOL_MAX];
    uint8_t grp[SL_POOL_MAX];
    int n0, n1, n;
    if (!sl_read_rates(booster, s0, &n0, s1, &n1)) return 0;
    n = sl_open_packs(s0, n0, s1, n1, SL_PACKS, seed, pool, grp, SL_POOL_MAX);
    *nation = sl_pool_nation(pool, n);
    return sl_build_deck(pool, grp, n, sl_free_of(*nation), ride, main_deck) == SL_MAIN;
}

/* the CPU record (0x268) gets that deck and AI script 99 */
static void sl_cpu_record(uint8_t *rec1, const char *booster, const uint32_t *ride, const uint32_t *main_deck, int nation)
{
    static uint8_t flat[0x338];
    uint8_t *d = flat + 0x10;
    int i;
    memset(flat, 0, sizeof flat);
    sl_to_flat(rec1, flat);
    memset(d, 0, 0x118);                                    /* main[60] + ride[10] */
    memset(d + 0x15C, 0, 0x50);                             /* G / extra [20] */
    memset(d + 0x1AC, 0, 0x28);                             /* Vintage first vanguard [10] */
    for (i = 0; i < SL_MAIN; i++) ((uint32_t *)d)[i] = main_deck[i];
    for (i = 0; i < SL_RIDE; i++) ((uint32_t *)(d + 0xF0))[i] = ride[i];
    swprintf_s((wchar_t *)(d + 0x118), 22, L"Sealed %hs", booster);
    *(int32_t *)(d + 0x1D4) = 1;
    *(int32_t *)(d + 0x150) = nation ? nation : 1;
    *(uint32_t *)(d + 0x1E8) = ride[3];
    *(int32_t *)(flat + 8) = SL_CPU_AI;
    sl_from_flat(rec1, flat);
}

/* 0x1401ECA84 in cpu_fight_launch */
static void sl_cpu_launch_cb(Regs *r)
{
    uint8_t *m = (uint8_t *)r->rsi, *bp = (uint8_t *)r->rbp;
    g_sl_cpu_armed = 0;
    if (!g_sl_cpu_fights || !g_sl_ok || !m || !bp || rp_mode == RP_ARMED) return;   /* a replay owns this launch */
    GUARDED("sealed: CPU deck", {
        uint8_t *setup = bp + 0x400, *pd = bp + 0xA80;
        uint32_t id = sl_deck_pool(pd), ride[SL_RIDE], main_deck[SL_MAIN], seed;
        int nation = 0;
        SlPool p;
        if (id && *(const int32_t *)(setup + 0x4D0) == 0 && *(const int32_t *)(m + 0x4A48) == 1) {
            seed = (uint32_t)(GetTickCount64() ^ __rdtsc());
            if (!sl_pool_load(id, &p) || !sl_cpu_deck(p.booster, seed, ride, main_deck, &nation)) {
                elog("sealed: CPU keeps its own deck (pool %u or its booster unreadable)", id);
            } else {
                sl_cpu_record(setup + 0x268, p.booster, ride, main_deck, nation);
                sl_ai_build(ride, main_deck);
                g_sl_cpu_armed = 1;
                elog("sealed: CPU opened %d packs of %s (seed %08X), nation %d, ride %u/%u/%u/%u, AI table %u bytes",
                     SL_PACKS, p.booster, seed, nation, ride[0], ride[1], ride[2], ride[3], (unsigned)g_sl_ai_len);
            }
        }
    });
}

/* ---- the card table swap: Lua chunk loader 0x1402B4D60(self, buffer, size, chunk name = archive path) ------------- */
typedef uint64_t (*SlLuaLoadFn)(void *self, const char *buf, int size, const char *name);
static SlLuaLoadFn sl_lua_load_orig;
static int g_sl_ai_swaps;

static uint64_t sl_lua_load_hook(void *self, const char *buf, int size, const char *name)
{
    int swap = 0;
    __try {
        swap = g_sl_ai_live && g_sl_ai_text && g_sl_ai_len && name && strstr(name, "fight_ai_var_0099") != NULL;
    } __except (EXCEPTION_EXECUTE_HANDLER) { swap = 0; }
    if (swap) {
        if (g_sl_ai_swaps++ < 3) elog("sealed: CPU card table swapped in (%s)", name);
        return sl_lua_load_orig(self, g_sl_ai_text, (int)g_sl_ai_len, name);
    }
    return sl_lua_load_orig(self, buf, size, name);
}

/* ---- the fight -----------------------------------------------------------------------------------------------------
 * A fight is a Sneak Preview fight when it is a CPU fight (kind 0) or a replay / watch (kind 8) and a player record
 * has the Sneak Preview shape (a plain Standard deck is always 50 cards, so 26 + 4 is unambiguous). Decided in
 * replay.c's fight_setup detour right before the game's own fight_setup (sl_fight_setup_begin), so the rules are on
 * before the game checks the decks and creates the thinkers (the guard AI reads the damage limit when its script
 * loads), and the same for a replay of that fight: its flats hold the 26-card decks.
 *   - damage limit: fighter_damage_limit 0x140135750 (status 55 "lose at N" or 6) is detoured: 2 less (6 -> 4; a
 *     card's "lose at 7" -> 5). Every user goes through it (rule check state 4 at 0x1400D7E9C, the AI's
 *     GetLoseDamageNum, the damage counter, the lethal hint) except the damage check's trigger skip in 0x140132640,
 *     which has its own copy (mid hook 0x1401328CA).
 *   - nations: card_has_nation 0x1401272F0(card, N), the only nation test in fight code (filter 13 in selectors,
 *     conditions, costs, targets; trigger / history filters), is detoured: every card has every nation. Abilities and
 *     trigger effects of another nation than the vanguard's are never blocked in Standard (only Vintage clan gates).
 *   - tokens: each deck gets the token rows (table/fight/fight_token_card.tbb, 0x140137900) of nation 0 and of its
 *     deck nation +0x150 only. A Sneak Preview deck gets its own token list instead (see "tokens" below, v10.6.115):
 *     every token its cards name, then the rows of its cards' nations. */

static int g_sl_fight;                      /* this fight plays by the Sneak Preview rules */
static int g_sl_fights;
typedef int (*SlLimitFn)(void *fighter);
typedef uint8_t (*SlNationFn)(void *card, int nation);
static SlLimitFn sl_limit_orig;
static SlNationFn sl_nation_orig;

/* a player record / deck info (recipe stats: +0xA8 main, +0xAC G, +0xB0 ride (Standard), +0xBC triggers, +0xCC heal,
 * +0xD0 over, +0xF4 sentinels, +0x178 regulation) with the Sneak Preview shape; legal = within its limits too */
static int sl_shape(const uint8_t *info, int *legal)
{
    int shape = *(const int32_t *)(info + 0x178) == 1 && *(const int32_t *)(info + 0xA8) == SL_MAIN &&
                *(const int32_t *)(info + 0xAC) == 0 && *(const int32_t *)(info + 0xB0) == SL_RIDE;
    if (legal)
        *legal = shape && *(const int32_t *)(info + 0xBC) <= SL_MAX_TRIG && *(const int32_t *)(info + 0xCC) <= SL_MAX_HEAL &&
                 *(const int32_t *)(info + 0xD0) <= SL_MAX_OVER && *(const int32_t *)(info + 0xF4) <= SL_MAX_SENT;
    return shape;
}

/* replay.c rp_setup_hook, before the game's fight_setup(g, setup) */
static void sl_fight_setup_begin(const uint8_t *setup)
{
    int kind, s0 = 0, s1 = 0;
    g_sl_fight = 0;
    g_sl_ai_live = g_sl_cpu_armed;          /* the CPU card table belongs to the fight just launched */
    g_sl_cpu_armed = 0;
    g_sl_ai_swaps = 0;
    if (!g_sl_ok || !setup) { g_sl_ai_live = 0; return; }
    GUARDED("sealed: fight setup", {
        kind = *(const int32_t *)(setup + 0x4D0);
        s0 = sl_shape(setup, NULL);
        s1 = sl_shape(setup + 0x268, NULL);
        g_sl_fight = (kind == 8 || (kind == 2 && sl_room_sealed()) || (kind == 0 && g_sl_cpu_fights)) && (s0 || s1);
        if (!g_sl_fight) g_sl_ai_live = 0;
        if (g_sl_fight)
            elog("sealed: Sneak Preview fight (kind %d, decks %d/%d): lose at 4 damage, every card is every nation%s",
                 kind, s0, s1, g_sl_ai_live ? ", CPU card table on" : "");
        if (g_sl_fight) g_sl_fights++;
    });
}

/* the deck check called from fight_setup (return 0x14016E8F6): a Sneak Preview record of this fight -> its limits */
static int sl_check_fight(const uint8_t *info)
{
    int legal = 0;
    if (!g_sl_fight || !sl_shape(info, &legal)) return -1;
    if (!legal) elog("sealed: a Sneak Preview deck breaks its limits at fight setup");
    return legal;
}

static int sl_limit_hook(void *fighter)
{
    int n = sl_limit_orig(fighter);
    return g_sl_fight && n > 2 ? n - 2 : n;
}

static uint8_t sl_nation_hook(void *card, int nation)
{
    if (g_sl_fight && nation != 0) return 1;
    return sl_nation_orig(card, nation);
}

/* 0x1401328CA in the damage check's trigger step (rdi = fighter): its inlined limit -> the real one */
static void sl_trigger_limit_cb(Regs *r)
{
    if (!g_sl_fight || !r->rdi) return;
    r->rax = (uint32_t)((SlLimitFn)RVA(0x140135750))((void *)r->rdi);
    r->resume = (uint64_t)RVA(0x140132905);
}

/* ---- tokens (v10.6.115) ---------------------------------------------------------------------------------------------
 * The game: fight_token_rows 0x140137900(fighter, deck record, create) reads every row of table/fight/fight_token_card.tbb
 * with fight_table_row 0x140154250(fight res, 2, row) (call at 0x1401379DE, return 0x1401379E3), skips a row whose nation
 * (+0) is neither 0 nor the deck nation +0x150, and makes `count` copies of each entry (+4 + 16 * k: id, count, position,
 * kind; at most 11 per row, id 0 ends the row). fighter_zone_setup runs it twice per fighter: count (create 0, the card
 * array is sized from it) then create, so both runs must see the same entries.
 * A Sneak Preview deck (every card is every nation) and an Extreme / mixed deck (exfmt.c ex_rec_mixed) get their own list:
 * fight_token_rows is detoured to choose it, and fight_table_row answers it to that call site as rows of nation 0.
 *   1. row 0 (every deck gets it);
 *   2. every token a card of the deck names: any dword of the card's ability rows equal to the token's id (the cards
 *      that call or count Momokke D-BT05/T01 name it in a filter), at the largest count any row gives it (Momokke: 10 in
 *      Dragon Empire, 5 in Stoicheia). The fight's ability tables are loaded by then: FightAbilityMgr::vf16 0x1402F3F90
 *      reads them from the same fight res (0x1400861F0) +0x308, 88 flat sections (tbbctl_count 0x1402BBA10 / tbbctl_row
 *      0x1402BB870), rows of 0x1BE8 bytes, card id in the first dword;
 *   3. the rest of the rows of the deck's nations, most cards first (own nation first on a tie), entry by entry while the
 *      entry fits: first the tokens no card of the game names by id (Plant DZ-BT10/T02, DZ-BT07/T02, DZ-BT11/EX34, ...:
 *      made by hard-coded cards, which have no rows), then the others (a hard-coded maker of a named token).
 * Each token once, deck + tokens within 184 cards: all 36 zone lists of a fighter hold 184 (0x140131E60 reserves 0xB8;
 * zone_insert 0x1401323C0 never checks) and so do the "all of a player's cards" query lists (markers.c guard).
 * Before: whole rows within 113 tokens (v10.6.71). Fan cards made row 0 56 tokens and Stoicheia 59, so a Sneak Preview
 * deck never got Stoicheia's row and got Dragon Empire's only when no two other nations had more cards: Momokke (user
 * 2026-11-14 "Players cannot call momokke token in sealed draft mode") and other nations' tokens were missing. */

#define SL_TOK_ZONE      184                 /* cards a fighter's zone lists / "all cards" query lists hold */
#define SL_TOK_TROWS     16                  /* token table rows read (the game has 7) */
#define SL_TOK_TENTS     10                  /* entries per token table row (164-byte rows; modtool TOKEN_ENTRIES) */
#define SL_TOK_RENTS     11                  /* entries fight_token_rows reads per row */
#define SL_TOK_MAX       (SL_TOK_TROWS * SL_TOK_TENTS)
#define SL_TOK_ABSECS    0x58                /* ability table flat sections (FightAbilityMgr::vf16) */
#define SL_TOK_ABROW     0x1BE8              /* ability row size (ability_row_lookup copies this much) */
#define SL_TOK_DECK      86                  /* record slots: main 60 (+0), ride 10 (+0xF0), G 16 (+0x15C) */

typedef struct SlTokEnt { uint32_t id, count, pos, kind; } SlTokEnt;
typedef struct SlTokRow { uint32_t nation; SlTokEnt e[SL_TOK_RENTS]; } SlTokRow;    /* a fight_token_card row */
typedef void *(*SlResFn)(void);
typedef int (*SlTabCountFn)(void *res, int table);
typedef const uint8_t *(*SlTabRowFn)(void *res, int table, int row);
typedef int (*SlCtlCountFn)(void *ctl, int sec);
typedef const uint8_t *(*SlCtlRowFn)(void *ctl, int sec, int row);
typedef uint32_t (*SlTokRowsFn)(void *fighter, const uint8_t *deck, uint8_t create);

static SlTabRowFn sl_tabrow_orig;           /* trampolines */
static SlTokRowsFn sl_tokrows_orig;
static SlResFn sl_tok_res;                  /* game functions (install; the self test swaps them) */
static SlTabCountFn sl_tok_tabcount;
static SlCtlCountFn sl_tok_ctlcount;
static SlCtlRowFn sl_tok_ctlrow;
static const uint8_t *g_sl_tok_deck;        /* the deck record whose list was chosen last */
static uint32_t g_sl_tok_sum;
static int g_sl_tok_ready;                  /* g_sl_tok_out holds that deck's list */
static int g_sl_tok_on;                     /* fight_token_rows of such a deck is running */
static SlTokRow g_sl_tok_out[SL_TOK_TROWS];
static int g_sl_tok_rows;                   /* rows the game reads (its table's row count) */
static int g_sl_tok_kinds, g_sl_tok_total, g_sl_tok_named;

/* a deck record (save format) of the Sneak Preview shape: Standard, 26 main, 4 ride */
static int sl_deck_shape(const uint8_t *d)
{
    int i, m = 0, rd = 0;
    if (*(const int32_t *)(d + 0x1D4) != 1) return 0;
    for (i = 0; i < 60; i++) m += (*(const uint32_t *)(d + 4 * i) & 0x7FFFFFFFu) != 0;
    for (i = 0; i < 10; i++) rd += (*(const uint32_t *)(d + 0xF0 + 4 * i) & 0x7FFFFFFFu) != 0;
    return m == SL_MAIN && rd == SL_RIDE;
}

/* a deck record's card in slot i (main, ride, G; the first vanguard +0x1AC of a Vintage record last) */
static uint32_t sl_tok_slot(const uint8_t *d, int i)
{
    int off = i < 60 ? 4 * i : i < 70 ? 0xF0 + 4 * (i - 60) : i < 86 ? 0x15C + 4 * (i - 70) : 0x1AC;
    if (i >= 86 && *(const int32_t *)(d + 0x1D4) != 2) return 0;
    return *(const uint32_t *)(d + off) & 0x7FFFFFFFu;
}

/* add token e to the list (once per id; a larger count raises it). partial: take what still fits, else all or nothing */
static void sl_tok_add(SlTokEnt *out, int *nout, int *sum, const SlTokEnt *e, int budget, int partial)
{
    int j, c = (int)e->count;
    if (!e->id || c <= 0) return;
    for (j = 0; j < *nout; j++)
        if (out[j].id == e->id) {
            int extra = c - (int)out[j].count;
            if (extra <= 0) return;
            if (*sum + extra > budget) extra = partial ? budget - *sum : 0;
            if (extra > 0) { out[j].count += (uint32_t)extra; *sum += extra; }
            return;
        }
    if (*sum + c > budget) {
        if (!partial) return;
        c = budget - *sum;
    }
    if (c <= 0 || *nout >= SL_TOK_MAX) return;
    out[*nout] = *e;
    out[*nout].count = (uint32_t)c;
    (*nout)++;
    *sum += c;
}

/* the list for a deck: tab[n] = the token table's entries (their row's nation in trow), need[i] = a card of the deck names
 * tab[i]'s token, named[i] = some card of the game names it, cnt[1..6] = the deck's cards per nation, own = its deck
 * nation; at most `budget` tokens */
static int sl_tok_pick(const SlTokEnt *tab, const int *trow, const uint8_t *need, const uint8_t *named, int n,
                       const int *cnt, int own, int budget, SlTokEnt *out, int *total)
{
    int i, j, k, pass, nout = 0, sum = 0, used[7] = {0}, order[6], no = 0, any = 0;
    if (budget < 0) budget = 0;
    for (i = 0; i < n; i++)
        if (trow[i] == 0) sl_tok_add(out, &nout, &sum, &tab[i], budget, 1);
    for (i = 0; i < n; i++)
        if (need[i]) sl_tok_add(out, &nout, &sum, &tab[i], budget, 1);
    for (k = 1; k <= 6; k++) any |= cnt[k] > 0;
    for (;;) {                                  /* nations, most cards first; no nation card: the deck's own */
        int best = 0;
        for (k = 1; k <= 6; k++)
            if (!used[k] && (any ? cnt[k] > 0 : k == own) &&
                (!best || cnt[k] > cnt[best] || (cnt[k] == cnt[best] && k == own)))
                best = k;
        if (!best) break;
        used[best] = 1;
        order[no++] = best;
    }
    for (pass = 0; pass < 2; pass++)            /* tokens nobody names (hard-coded makers) first */
        for (j = 0; j < no; j++)
            for (i = 0; i < n; i++)
                if (trow[i] == order[j] && (named[i] != 0) == (pass != 0))
                    sl_tok_add(out, &nout, &sum, &tab[i], budget, 0);
    *total = sum;
    return nout;
}

/* need[i] = 1 when an ability row of one of the deck's cards (ids[nids]) holds tab[i]'s id, named[i] = 1 when any card's
 * row does (a row naming its own card does not count); returns the rows read */
static int sl_tok_named(void *res, const uint32_t *ids, int nids, const SlTokEnt *tab, int n, uint8_t *need, uint8_t *named)
{
    static uint8_t bits[0x2000];                /* token ids lo.. lo + 0xFFFF */
    SlCtlCountFn count = sl_tok_ctlcount;
    SlCtlRowFn row = sl_tok_ctlrow;
    void *ctl = (uint8_t *)res + 0x308;
    uint32_t lo = 0xFFFFFFFFu, hi = 0;
    int sec, r, i, k, t, rows = 0, use_bits;
    if (!count || !row || n <= 0) return 0;
    for (t = 0; t < n; t++) {
        if (tab[t].id < lo) lo = tab[t].id;
        if (tab[t].id > hi) hi = tab[t].id;
    }
    use_bits = hi - lo < sizeof bits * 8;
    if (use_bits) {
        memset(bits, 0, sizeof bits);
        for (t = 0; t < n; t++) bits[(tab[t].id - lo) >> 3] |= (uint8_t)(1u << ((tab[t].id - lo) & 7));
    }
    for (sec = 0; sec < SL_TOK_ABSECS; sec++) {
        int nr = count(ctl, sec);
        for (r = 0; r < nr; r++) {
            const uint32_t *w = (const uint32_t *)row(ctl, sec, r);
            uint32_t id;
            int mine;
            if (!w) continue;
            rows++;
            id = w[0] & 0x7FFFFFFFu;
            for (i = 0; i < nids && ids[i] != id; i++) {}
            mine = i < nids;
            for (k = 1; k < SL_TOK_ABROW / 4; k++) {
                uint32_t v = w[k];
                if (v < lo || v > hi || v == id) continue;
                if (use_bits && !(bits[(v - lo) >> 3] & (1u << ((v - lo) & 7)))) continue;
                for (t = 0; t < n; t++)
                    if (tab[t].id == v) {
                        named[t] = 1;
                        if (mine) need[t] = 1;
                    }
            }
        }
    }
    return rows;
}

/* choose deck d's list into g_sl_tok_out (the same list for its count and create runs) */
static void sl_tok_choose(const uint8_t *d)
{
    static SlTokEnt tab[SL_TOK_MAX], out[SL_TOK_MAX];
    static int trow[SL_TOK_MAX];
    static uint8_t need[SL_TOK_MAX], named[SL_TOK_MAX];
    uint32_t ids[SL_TOK_DECK + 1], sum;
    int cnt[7] = {0}, own = *(const int32_t *)(d + 0x150), i, k, n = 0, nids = 0, cards = 0, nout, total = 0, nrows, abrows;
    void *res;
    sum = df_fnv(d, 0x1B0) ^ (uint32_t)own ^ (uint32_t)*(const int32_t *)(d + 0x1D4);
    if (d == g_sl_tok_deck && sum == g_sl_tok_sum) return;      /* both runs (count, create) see the same list */
    g_sl_tok_deck = d;
    g_sl_tok_sum = sum;
    g_sl_tok_ready = 0;
    res = sl_tok_res ? sl_tok_res() : NULL;
    nrows = res && sl_tok_tabcount ? sl_tok_tabcount(res, 2) : 0;
    if (nrows <= 0 || !sl_tabrow_orig) { elog("sealed: tokens: no token table (the game's rows are used)"); return; }
    if (nrows > SL_TOK_TROWS) nrows = SL_TOK_TROWS;
    for (i = 0; i < nrows; i++) {
        const uint8_t *p = sl_tabrow_orig(res, 2, i);
        if (!p) continue;
        for (k = 0; k < SL_TOK_TENTS && n < SL_TOK_MAX; k++) {
            const SlTokEnt *e = (const SlTokEnt *)(p + 4 + 16 * k);
            if (!e->id) break;
            tab[n] = *e;
            trow[n] = *(const int32_t *)p;
            need[n] = named[n] = 0;
            n++;
        }
    }
    for (i = 0; i < SL_TOK_DECK + 1; i++) {
        uint32_t id = sl_tok_slot(d, i);
        const uint8_t *m;
        if (!id) continue;
        cards++;
        m = sl_master(id);
        k = m ? *(const int32_t *)(m + SL_M_NATION) : 0;
        if (k >= 1 && k <= 6) cnt[k]++;
        for (k = 0; k < nids && ids[k] != id; k++) {}
        if (k == nids) ids[nids++] = id;
    }
    abrows = sl_tok_named(res, ids, nids, tab, n, need, named);
    nout = sl_tok_pick(tab, trow, need, named, n, cnt, own, SL_TOK_ZONE - cards, out, &total);
    if (nout > nrows * SL_TOK_RENTS) {
        elog("sealed: tokens: %d kinds, only %d fit the game's %d rows", nout, nrows * SL_TOK_RENTS, nrows);
        nout = nrows * SL_TOK_RENTS;
    }
    memset(g_sl_tok_out, 0, sizeof g_sl_tok_out);               /* nation 0: no deck nation test */
    for (i = 0; i < nout; i++) g_sl_tok_out[i / SL_TOK_RENTS].e[i % SL_TOK_RENTS] = out[i];
    for (i = 0, total = 0; i < nout; i++) total += (int)out[i].count;
    g_sl_tok_rows = nrows;
    g_sl_tok_kinds = nout;
    g_sl_tok_total = total;
    for (i = 0, g_sl_tok_named = 0; i < n; i++) g_sl_tok_named += need[i];
    g_sl_tok_ready = 1;
    elog("sealed: tokens for a %d-card %s deck: %d kinds, %d tokens (%d table entries named by its cards, %d ability rows "
         "read; cards per nation %d/%d/%d/%d/%d/%d)", cards, g_sl_fight ? "Sneak Preview" : "Extreme / mixed", nout, total,
         g_sl_tok_named, abrows, cnt[1], cnt[2], cnt[3], cnt[4], cnt[5], cnt[6]);
}

/* fight_table_row(res, table, row) as asked from ret: the chosen list's rows at fight_token_rows' row read */
static const uint8_t *sl_tabrow_answer(void *res, int table, int row, const void *ret)
{
    if (table == 2 && g_sl_tok_on && g_sl_tok_ready && ret == (const void *)RVA(0x1401379e3))
        return row >= 0 && row < g_sl_tok_rows && row < SL_TOK_TROWS ? (const uint8_t *)&g_sl_tok_out[row] : NULL;
    return sl_tabrow_orig(res, table, row);
}

static const uint8_t *sl_tabrow_hook(void *res, int table, int row)
{
    return sl_tabrow_answer(res, table, row, _ReturnAddress());
}

/* fight_token_rows: a Sneak Preview / Extreme deck reads its own list (both runs) */
static uint32_t sl_tokrows_hook(void *fighter, const uint8_t *deck, uint8_t create)
{
    uint32_t n;
    int on = 0;
    GUARDED("sealed: tokens", {
        /* v10.6.77: an Extreme deck (exfmt.c: Vintage cards or Standard cards of several nations) the same way */
        if (deck && (g_sl_fight ? sl_deck_shape(deck) : ex_rec_mixed(deck))) {
            sl_tok_choose(deck);
            on = g_sl_tok_ready;
        }
    });
    g_sl_tok_on = on;
    n = sl_tokrows_orig(fighter, deck, create);
    g_sl_tok_on = 0;
    if (on && create) elog("sealed: %u tokens made", n);
    return n;
}

/* ---- the editor session (from a Sneak Preview editor's init until menu::DeckCustom's destructor) -----------------
 * RE of the editor (session b72d8b49 scratchpad sealed_re/deck_editor.md):
 *   - card_copy_limit 0x1402773E0 (master +0x64, 0 = 4) caps adds (0x140366B30 ">=", main add 0x14035CF70 ">"), and the
 *     editor stats 0x140284CE0 / the record stats 0x140285AD0 SKIP a card with more copies than it. Replaced whole
 *     (its 4th instruction is rip-relative, as deckname.c's 0x140276940): 60 instead of the usual 4 during the session
 *     and while a Sneak Preview record is filled (sl_fill_hook); a card's own limit (1 "one per deck", 16) stays.
 *   - owned count 0x140049980(card data, id, variant flag) (collection byte +4 / +5): the editor re-reads it when a card
 *     is removed (0x14035D6A0, overwriting the pool counts of its entries) and shows it ("owned N"). Replaced whole
 *     (a jae rel8 in its first 14 bytes): the pool count during the session, else the game's code.
 *   - the editor's problem list 0x140362750(editor, first code) returns deck_menu section 0 keys (0x1D = fine) and is
 *     saved with the deck (record +0x210 codes[30], +0x159 cannot-use = codes[0] != 0x1D); the deck list's row
 *     refresh 0x14036D3F0 and the selected-deck load 0x14028C3F0 refuse a deck whose codes[0] != 0x1D whatever the deck
 *     check says. Detoured for the Sneak Preview editor: 0/1 main < / > 26, the game's 2-6 (ride count, sentinels,
 *     copies beyond the pool = 6 "cards you don't own"), 8 triggers > 9, 9 heal > 2, 13 over > 1, the game's 14-24
 *     (ride deck grades 0-3 ...), never the restricted lists 25-28. Texts are the game's ("16" / "4" stay in them),
 *     except the card count: mid hook 0x14036A5B8 sets text variable 5 to 26 instead of 50.
 *   - destructor body 0x1401F24C0 (only caller 0x1401F27CF, vtable slot 3) ends the session.
 * The mark: +0x1FC does not survive the deck list (decklist_sort 0x14036D980 and DeckMenu copy / move rebuild every
 * record from its recipe through 0x1402855F0, which never writes +0x1FC); the 30 codes do. So the editor save also
 * writes codes[28..29] = {0x5EA1, pool id} (record +0x248): no deck has 29 problems at once and every reader stops at
 * the first 0x1D. sl_deck_pool reads either, anywhere in the codes after the first (a code-6 removal 0x1402D0530
 * compacts them). */

#define SL_CODE_MARK    0x5EA1
#define SL_ED_S_MAIN    0xC580              /* editor deck info (S at +0xC578): main count */
#define SL_ED_S_TRIG    0xC594
#define SL_ED_S_HEAL    0xC5A4
#define SL_ED_S_OVER    0xC5A8
#define SL_ED_NATION    0xC570

typedef uint16_t (*SlCodesFn)(uint8_t *ed, int16_t first);
typedef uint64_t (*SlDtorFn)(uint8_t *ed);
static SlCodesFn sl_codes_orig;
static SlDtorFn sl_dtor_orig;
static int g_sl_session_ok;

static int32_t sl_copy_limit_hook(const uint32_t *card)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint32_t id = *card & 0x7FFFFFFFu;
    uint8_t *info, *m;
    int32_t lim;
    if (!card_known(data, id) || !(info = card_info(data, id)) || !(m = *(uint8_t **)(info + 0x10))) return 0;
    lim = *(const int32_t *)(m + 0x64);
    if (!lim) lim = 4;
    if (lim == 4 && (g_sl_edit || g_sl_fill_depth)) return 60;
    return lim;
}

/* copies of `id` the Sneak Preview editor may use: the pool's, + SL_FREE_COPIES for a free card of its nation */
static int32_t sl_pool_count(uint32_t id, int variant)
{
    const uint32_t *fr;
    int32_t n = 0;
    uint32_t i;
    id &= 0x7FFFFFFFu;
    if (variant || !id) return 0;
    for (i = 0; i < g_sl_pool.n && i < SL_POOL_MAX; i++) n += (g_sl_pool.cards[i] & 0x7FFFFFFFu) == id;
    fr = sl_free_of(g_sl_edit ? *(const int32_t *)(g_sl_edit + SL_ED_NATION) : 0);
    for (i = 0; i < 6; i++)
        if (fr[i] == id) { n += SL_FREE_COPIES; break; }
    return n;
}

static int32_t sl_owned_count_hook(uint8_t *data, uint32_t id, uint8_t variant)
{
    const uint8_t *e;
    if (g_sl_edit) return sl_pool_count(id, variant);
    id &= 0x7FFFFFFFu;
    if (id >= 0x8000) return 0;
    e = *(const uint8_t *const *)(data + 0x10 + (size_t)id * 0x128 + 0x18);
    if (!e) return 0;
    return (int8_t)e[variant ? 5 : 4];
}

static uint16_t sl_codes_hook(uint8_t *ed, int16_t c)
{
    int main_n, trig, heal, over;
    uint16_t r;
    if (ed && ed != g_sl_edit && ex_is_editor(ed)) return ex_codes(ed, c);   /* v10.6.77: Extreme over-trigger limit */
    if (!ed || ed != g_sl_edit) return sl_codes_orig(ed, c);
    main_n = *(const int32_t *)(ed + SL_ED_S_MAIN);
    trig = *(const int32_t *)(ed + SL_ED_S_TRIG);
    heal = *(const int32_t *)(ed + SL_ED_S_HEAL);
    over = *(const int32_t *)(ed + SL_ED_S_OVER);
    if (c <= 0 && main_n < SL_MAIN) return 0;
    if (c <= 1 && main_n > SL_MAIN) return 1;
    if (c <= 6) { r = sl_codes_orig(ed, (int16_t)(c < 2 ? 2 : c)); if (r <= 6) return r; }
    if (c <= 8 && trig > SL_MAX_TRIG) return 8;
    if (c <= 9 && heal > SL_MAX_HEAL) return 9;
    if (c <= 13 && over > SL_MAX_OVER) return 13;
    if (c <= 24) { r = sl_codes_orig(ed, (int16_t)(c < 14 ? 14 : c)); if (r <= 24) return r; }
    return 0x1D;
}

static uint64_t sl_dtor_hook(uint8_t *ed)
{
    if (ed && ed == g_sl_edit) {
        g_sl_edit = NULL;
        g_sl_build = 0;
        elog("sealed: the Sneak Preview editor closed");
    }
    return sl_dtor_orig(ed);
}

/* 0x14036A5B8 (rdi = editor): the problem list's card count text -> 26 */
static void sl_count_text_cb(Regs *r)
{
    if (!g_sl_edit || r->rdi != (uint64_t)g_sl_edit) return;
    r->rcx = 5;
    r->rdx = SL_MAIN;
    r->resume = (uint64_t)RVA(0x14036a5d0);
}

/* v10.6.72, user 2026-11-08: "show the proper deck limits when saving ... it just saying too many triggers, too many
 * heals is not really useful when you don't know the amount". The problem list 0x14036A3D0 (shown when saving a deck
 * with problems) takes each code's text from deck_menu section 0 (ui_text(0x8A, 0, code)) and stores it in its item
 * at 0x14036A5D8 (mid hook: rbp+0x77 = the text, r12 -> the code, rdi = the editor). For a Sneak Preview editor the
 * texts of its rules become sentences with the limit and the deck's count now (editor deck info S at +0xC578: +8 main,
 * +0x10 ride, +0x1C triggers, +0x2C heal, +0x30 over, +0x54 sentinels; 0x140284CE0 fills it); the other codes keep
 * the game's text, and so does a game text that is not English (other languages keep theirs). The game's English
 * texts 16 / 17 name the wrong grade (3 / 4 for grades 2 / 3); ours say the right one. */
#define SL_ED_S_RIDE    0xC588
#define SL_ED_S_SENT    0xC5CC
static wchar_t g_sl_err[30][104];

/* the Sneak Preview text of a problem code; 0 = the game's text stays */
static int sl_err_text(const uint8_t *ed, int code, wchar_t *out, size_t cap)
{
    int main_n = *(const int32_t *)(ed + SL_ED_S_MAIN), ride = *(const int32_t *)(ed + SL_ED_S_RIDE);
    int trig = *(const int32_t *)(ed + SL_ED_S_TRIG), heal = *(const int32_t *)(ed + SL_ED_S_HEAL);
    int over = *(const int32_t *)(ed + SL_ED_S_OVER), sent = *(const int32_t *)(ed + SL_ED_S_SENT);
    switch (code) {
    case 0: swprintf_s(out, cap, L"Main deck: %d of %d cards. A Sneak Preview deck needs exactly %d.", main_n, SL_MAIN, SL_MAIN); break;
    case 1: swprintf_s(out, cap, L"Main deck: %d cards. A Sneak Preview deck needs exactly %d.", main_n, SL_MAIN); break;
    case 2: swprintf_s(out, cap, L"Ride deck: %d of %d cards (the free grade 0 + a grade 1, 2 and 3).", ride, SL_RIDE); break;
    case 3: swprintf_s(out, cap, L"Ride deck: %d cards. It takes exactly %d (grades 0, 1, 2 and 3).", ride, SL_RIDE); break;
    case 5: swprintf_s(out, cap, L"Sentinels: %d. A deck may have at most %d.", sent, SL_MAX_SENT); break;
    case 6: swprintf_s(out, cap, L"Some cards have more copies than your packs gave you."); break;
    case 8: swprintf_s(out, cap, L"Trigger units: %d. A Sneak Preview deck allows at most %d.", trig, SL_MAX_TRIG); break;
    case 9: swprintf_s(out, cap, L"Heal triggers: %d. A Sneak Preview deck allows at most %d.", heal, SL_MAX_HEAL); break;
    case 13: swprintf_s(out, cap, L"Over triggers: %d. A Sneak Preview deck allows at most %d.", over, SL_MAX_OVER); break;
    case 14: swprintf_s(out, cap, L"The ride deck needs a grade 0 (the free grade 0 card)."); break;
    case 15: case 16: case 17:
        swprintf_s(out, cap, L"The ride deck needs a grade %d card from your packs.", code - 14); break;
    default: return 0;
    }
    return 1;
}

static void sl_err_text_cb(Regs *r)
{
    const wchar_t **slot, *orig;
    int code, i;
    if (!g_sl_edit || r->rdi != (uint64_t)g_sl_edit || !r->r12) return;
    code = *(const int16_t *)r->r12;
    if (code < 0 || code >= 30) return;
    slot = (const wchar_t **)(r->rbp + 0x77);
    orig = *slot;
    for (i = 0; orig && orig[i] && i < 400; i++)    /* CJK text: another language, keep the game's */
        if (orig[i] >= 0x2E80 && (orig[i] < 0xE000 || orig[i] > 0xF8FF)) return;
    if (sl_err_text(g_sl_edit, code, g_sl_err[code], sizeof g_sl_err[code] / sizeof(wchar_t))) *slot = g_sl_err[code];
}

/* ---- v10.6.72: Sneak Preview decks are temporary ------------------------------------------------------------------
 * User 2026-11-08 (decks after a room: "Deleted on leaving"): a Sneak Preview deck is built in a Sneak Preview room
 * (the room build below) and removed when the player leaves the room (sl_room_left, from the RoomFight destructor,
 * game thread); decks left over (a crash, the game closed in the room) go at the next start (install_sealed ->
 * df_purge before the library is loaded, carried out at its first load). deckfilter.c's df_purge does the decks
 * (library, the game's slots, the save); the pool files go here once a purge has been carried out (df_after_purge).
 * Design: session b72d8b49 scratchpad sealed_re/deck_purge.md. */

static int sl_is_temp(const uint8_t *rec) { return sl_deck_pool(rec) != 0; }

/* delete every pool file that no deck (library, the game's slots), open editor, pack opening, room build or recent
   booster pick uses (also pools opened and then never saved into a deck) */
static void sl_pool_sweep(void)
{
    enum { CAP = 1024 };
    static uint32_t ids[CAP];
    char pat[MAX_PATH], path[MAX_PATH], want[64];
    WIN32_FIND_DATAA fd;
    HANDLE h;
    const uint8_t *live = df_live();
    int n = 0, i, p, gone = 0, kept = 0;
    if (!sl_dir()) return;
    if (g_sl_new_pool && GetTickCount64() - g_sl_new_pool_at >= SL_POOL_MS) g_sl_new_pool = 0;   /* a stale pick */
    sprintf_s(pat, MAX_PATH, "%spool_*.bin", g_sl_dir);
    h = FindFirstFileA(pat, &fd);
    if (h == INVALID_HANDLE_VALUE) return;
    do {                                             /* names first, deletes after the walk */
        unsigned v = 0;
        if (sscanf_s(fd.cFileName, "pool_%u.bin", &v) != 1 || !v || v > 0xFFFF) continue;
        sprintf_s(want, sizeof want, "pool_%05u.bin", v);
        if (_stricmp(want, fd.cFileName) == 0 && n < CAP) ids[n++] = v;
    } while (FindNextFileA(h, &fd));
    FindClose(h);
    for (i = 0; i < n; i++) {
        int used = (g_sl_edit && g_sl_pool.id == ids[i]) || g_sl_new_pool == ids[i] ||
                   (g_sl_open && g_sl_open_pool.id == ids[i]) || (g_slb_state != SLB_NONE && g_slb_pool == ids[i]);
        for (p = 0; !used && p < df_lib.n; p++) used = sl_deck_pool(df_lib.rec + (size_t)p * DF_REC) == ids[i];
        for (p = 0; !used && p < DF_SLOTS; p++) used = sl_deck_pool(live + (size_t)p * DF_REC) == ids[i];
        if (used) { kept++; continue; }
        sl_pool_path(path, ids[i]);
        if (DeleteFileA(path)) gone++;
    }
    if (gone || kept) elog("sealed: pool files: %d deleted, %d in use", gone, kept);
}

/* the selected Standard deck (+0xEA64, the one the room loads at a table) is this room session's deck */
static int slb_has_deck(void)
{
    const uint8_t *live = df_live();
    int32_t slot = *(const int32_t *)(live + DF_ARRAY + 4);
    return g_slb_pool && slot >= 0 && slot < DF_SLOTS && sl_deck_pool(live + (size_t)slot * DF_REC) == g_slb_pool;
}

/* ---- the room's start vote (v10.6.71) ---------------------------------------------------------------------------
 * User 2026-11-08: pack pulls and deck building only in a Sneak Preview room, once everyone agreed; the host picks the
 * booster when starting; the host presses START and every member confirms. Messages ride the room hub as kind 0 (as
 * spectate.c's 'VGSP' ones) with their own magic 'VGSL':
 *   START   host -> each member: {session, supply index, booster code}  -> the member's Ready / Not now prompt
 *   READY / DECLINE   member -> host: {session}
 *   GO      host -> each member: {session, supply index, booster code}   once every member present at START is ready
 *   CANCEL  host -> each member: {session}   a decline, a member gone, or SLV_ASK_MS without all answers
 * Everyone (host included) then opens their own 5 packs of that booster and builds a deck (sl_room_build_begin). The
 * vote itself only uses slv_send / slv_members / slv_me / slv_host (the room transport, set in install; fakes in the
 * self test). */

#define SLV_MAGIC       0x4C534756u         /* 'VGSL' */
#define SLV_ASK_MS      60000
#define SLV_SLOTS       RM_SLOTS            /* v10.6.106: rooms of up to 16 (bigrooms.c) */

enum { SLV_START = 1, SLV_READY, SLV_DECLINE, SLV_GO, SLV_CANCEL };
enum { SLV_IDLE, SLV_PICK, SLV_ASK, SLV_PROMPT, SLV_WAIT, SLV_BUILD };

#pragma pack(push, 1)
typedef struct SlvMsg {
    uint32_t magic;
    uint8_t type, from;
    uint16_t len;                           /* bytes after the header (= sizeof SlvMsg - 8) */
    uint32_t session;
    int32_t pack;                           /* supply index */
    char booster[32];
} SlvMsg;
#pragma pack(pop)

static int (*slv_send)(int slot, const void *msg, uint32_t size);  /* 1 = queued */
static uint32_t (*slv_members)(void);       /* bit per member slot present in the room (me included) */
static int (*slv_me)(void);                 /* my slot */
static int (*slv_host)(void);               /* the owner's slot (-1 unknown) */
static void (*slv_build)(int pack, const char *booster);   /* everyone: open the packs, build the deck */

static int (*slv_accept)(const SlvMsg *m);  /* a member can take part (idle, has the booster); NULL = yes */

static volatile int g_slv_state;
static uint32_t g_slv_session, g_slv_asked, g_slv_ready;
static SlvMsg g_slv_pend[SLV_SLOTS];        /* one outgoing message per member, sent as soon as the hub takes it */
static int g_slv_pend_on[SLV_SLOTS];
static int g_slv_pack, g_slv_from;
static char g_slv_booster[32];
static ULONGLONG g_slv_t0;
static wchar_t g_slv_status[128];           /* one line for the overlay ("Waiting for 2 of 4 players ...") */
static volatile ULONGLONG g_slv_status_at;

static void slv_msg(SlvMsg *m, int type)
{
    memset(m, 0, sizeof *m);
    m->magic = SLV_MAGIC;
    m->type = (uint8_t)type;
    m->from = (uint8_t)(slv_me ? slv_me() : 0);
    m->len = (uint16_t)(sizeof *m - 8);
    m->session = g_slv_session;
    m->pack = g_slv_pack;
    memcpy(m->booster, g_slv_booster, sizeof m->booster);
}

/* queue a message for a slot and try it now; slv_flush retries every frame (a member that just joined is not
   handshaked yet); a newer message replaces one still waiting */
static void slv_queue(int slot, const SlvMsg *m)
{
    if (slot < 0 || slot >= SLV_SLOTS) return;
    g_slv_pend[slot] = *m;
    g_slv_pend_on[slot] = 1;
    if (slv_send && slv_send(slot, m, sizeof *m)) g_slv_pend_on[slot] = 0;
}

static void slv_flush(void)
{
    int s;
    for (s = 0; s < SLV_SLOTS; s++)
        if (g_slv_pend_on[s] && slv_send && slv_send(s, &g_slv_pend[s], sizeof g_slv_pend[s])) g_slv_pend_on[s] = 0;
}

/* to every present member but me */
static void slv_broadcast(int type)
{
    SlvMsg m;
    uint32_t mem = slv_members ? slv_members() : 0;
    int s, me = slv_me ? slv_me() : -1;
    slv_msg(&m, type);
    for (s = 0; s < SLV_SLOTS; s++)
        if ((mem >> s & 1) && s != me) slv_queue(s, &m);
}

static int slv_count(uint32_t mask) { int n = 0; while (mask) { n += mask & 1; mask >>= 1; } return n; }

static void slv_set_status(const wchar_t *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    _vsnwprintf_s(g_slv_status, 128, _TRUNCATE, fmt, ap);
    va_end(ap);
    g_slv_status_at = GetTickCount64();
}

static void slv_reset(const wchar_t *why)
{
    g_slv_state = SLV_IDLE;
    g_slv_asked = g_slv_ready = 0;
    if (why) slv_set_status(L"%ls", why); else g_slv_status[0] = 0;
}

/* host: START pressed and a booster picked */
static int slv_host_start(int pack, const char *booster)
{
    uint32_t mem;
    int me;
    if (!slv_send || !slv_members || !slv_me || (g_slv_state != SLV_IDLE && g_slv_state != SLV_PICK)) return 0;
    me = slv_me();
    if (slv_host && slv_host() != me) return 0;
    mem = slv_members();
    g_slv_session = (uint32_t)(GetTickCount64() ^ __rdtsc()) | 1u;
    g_slv_pack = pack;
    strncpy_s(g_slv_booster, sizeof g_slv_booster, booster, _TRUNCATE);
    g_slv_asked = mem;
    g_slv_ready = 1u << me;
    g_slv_from = me;
    g_slv_t0 = GetTickCount64();
    g_slv_state = SLV_ASK;
    slv_broadcast(SLV_START);
    slv_set_status(L"Waiting for %d of %d players to get ready ...", slv_count(g_slv_asked & ~g_slv_ready), slv_count(g_slv_asked));
    elog("sealed: room start asked: %s, %d member(s), session %08X", booster, slv_count(mem), g_slv_session);
    return 1;
}

/* member: the prompt answered */
static void slv_answer(int yes)
{
    SlvMsg m;
    if (g_slv_state != SLV_PROMPT) return;
    slv_msg(&m, yes ? SLV_READY : SLV_DECLINE);
    slv_queue(g_slv_from, &m);
    if (yes) { g_slv_state = SLV_WAIT; slv_set_status(L"Ready. Waiting for the others ..."); }
    else slv_reset(L"You declined the Sneak Preview.");
}

static void slv_go(void)
{
    g_slv_state = SLV_BUILD;
    slv_set_status(L"Opening your packs ...");
    elog("sealed: room start: GO (%s, session %08X)", g_slv_booster, g_slv_session);
    if (slv_build) slv_build(g_slv_pack, g_slv_booster);
}

/* a 'VGSL' message popped from the room hub; 1 = it was one of ours */
static int slv_on_msg(const uint8_t *data, uint32_t size)
{
    const SlvMsg *m = (const SlvMsg *)data;
    int me;
    if (size < sizeof *m || m->magic != SLV_MAGIC) return 0;
    me = slv_me ? slv_me() : -1;
    switch (m->type) {
    case SLV_START:
        if (m->from == me) break;
        if (g_slv_state == SLV_ASK) break;                     /* I am asking myself: ignore */
        if (g_slv_state == SLV_BUILD || g_slv_state == SLV_PICK) {   /* v10.6.72: still building: Not now */
            SlvMsg d;
            slv_msg(&d, SLV_DECLINE);
            d.session = m->session;
            slv_queue(m->from, &d);
            elog("sealed: a new Sneak Preview start declined: still building the last one");
            break;
        }
        g_slv_session = m->session;
        g_slv_pack = m->pack;
        memcpy(g_slv_booster, m->booster, sizeof g_slv_booster);
        g_slv_booster[sizeof g_slv_booster - 1] = 0;
        g_slv_from = m->from;
        g_slv_t0 = GetTickCount64();
        g_slv_state = SLV_PROMPT;
        slv_set_status(L"The host wants to start Sneak Preview: %hs. Ready?", g_slv_booster);
        if (slv_accept && !slv_accept(m)) {        /* busy (at a table, watching) or no such booster here */
            slv_answer(0);
            slv_set_status(L"A Sneak Preview with %hs was declined (busy or booster missing).", g_slv_booster);
        }
        break;
    case SLV_READY:
    case SLV_DECLINE:
        if (g_slv_state != SLV_ASK || m->session != g_slv_session || m->from >= SLV_SLOTS) break;
        if (m->type == SLV_DECLINE) {
            slv_broadcast(SLV_CANCEL);
            slv_reset(L"A player said Not now: Sneak Preview cancelled.");
            break;
        }
        g_slv_ready |= 1u << m->from;
        if ((g_slv_ready & g_slv_asked) == g_slv_asked) { slv_broadcast(SLV_GO); slv_go(); }
        else slv_set_status(L"Waiting for %d of %d players to get ready ...", slv_count(g_slv_asked & ~g_slv_ready),
                            slv_count(g_slv_asked));
        break;
    case SLV_GO:
        if ((g_slv_state == SLV_WAIT || g_slv_state == SLV_PROMPT) && m->session == g_slv_session) {
            memcpy(g_slv_booster, m->booster, sizeof g_slv_booster);
            g_slv_booster[sizeof g_slv_booster - 1] = 0;
            g_slv_pack = m->pack;
            if (g_slv_state == SLV_WAIT) slv_go();
            else slv_reset(L"The Sneak Preview started without you.");
        }
        break;
    case SLV_CANCEL:
        if ((g_slv_state == SLV_PROMPT || g_slv_state == SLV_WAIT) && m->session == g_slv_session)
            slv_reset(L"The host cancelled the Sneak Preview.");
        break;
    }
    return 1;
}

/* every frame while in the room: timeouts, members gone */
static void slv_tick(void)
{
    ULONGLONG now = GetTickCount64();
    if (g_slv_state == SLV_ASK) {
        uint32_t mem = slv_members ? slv_members() : 0;
        if ((g_slv_asked & ~mem) || now - g_slv_t0 > SLV_ASK_MS) {
            slv_broadcast(SLV_CANCEL);
            slv_reset((g_slv_asked & ~mem) ? L"A player left: Sneak Preview cancelled." : L"Not everyone answered: Sneak Preview cancelled.");
        }
    } else if ((g_slv_state == SLV_PROMPT || g_slv_state == SLV_WAIT) && now - g_slv_t0 > SLV_ASK_MS + 10000) {
        slv_reset(L"No answer from the host.");
    }
}

/* ---- the room: transport, frame, overlay (v10.6.71) ---------------------------------------------------------------
 * Built from the engine's room pieces (guide: session b72d8b49 scratchpad sealed_re/overlay_guide.md):
 *   - game thread: spectate.c's pump calls sp_ext_msg for other message magics (slv_ext_msg) and sp_ext_frame once per
 *     pump (slv_frame: room type every 30 pumps, booster list, sends, timeouts, the view for the draw thread); its
 *     state-8 detour calls sp_ext_room (slv_room: requests from clicks, idle / owner, and 1 = hold the room's input
 *     while the picker or the prompt is open);
 *   - hub sends to live, handshaked peers only (sp_disc / sp_handshaked), my slot = rf+0x278, the other members =
 *     RoomNegotiator entries (count rf+0x28C, array rf+0x298, 0x18 each: +4 slot, +8 seat, +0xE owner flag), "I own
 *     the room" = rf[0x268];
 *   - draw thread (deckfilter.c's overlay chain df_ext_*, in front of ranked.c / replay.c): START button, booster
 *     picker, Ready prompt, status line, from a snapshot under rp_lock; window thread: clicks post requests
 *     (InterlockedExchange) that the game thread re-checks. */

#define SLR_X1          1904.0f

static uint8_t *volatile g_slv_rf;          /* the room screen I am in (game thread) */
static volatile ULONGLONG g_slv_tick;       /* last state-8 frame */
static volatile int g_slv_idle, g_slv_owner, g_slv_room, g_slv_hold;
static int g_slv_frames;
static volatile LONG g_slr_req = -1;        /* window -> game: SLR_REQ_* | booster << 8 */
enum { SLR_REQ_START = 1, SLR_REQ_PICK, SLR_REQ_CANCEL, SLR_REQ_READY, SLR_REQ_NOTNOW, SLR_REQ_BUILD };

/* what the draw thread shows (copied under rp_lock) */
typedef struct SlrView {
    int state, owner, nboost, nchunk, prompt_left, retry;
    char status[160], host[48], booster[96], hint[128];
} SlrView;
static SlrView g_slr_view;
static char g_slr_bname[SL_BOOST_MAX][72];  /* booster names (UTF-8), groups (ASCII): filled once, then read-only */
static char g_slr_gname[SL_CHUNK_MAX][48];
static volatile int g_slr_names_ok;
static volatile int g_slr_group, g_slr_boost = -1;   /* the picker's cursor (window thread) */

/* ---- transport (game thread) ---- */
static int slv_tx_rf(int slot, const void *msg, uint32_t size)
{
    uint8_t *rf = g_slv_rf, *hub;
    void *sock;
    int me;
    if (!rf) return 0;
    hub = rf + 0x2F0;
    sock = *(void **)(hub + 0x80);
    me = sp_my_slot(rf);
    if (size > 990 || slot < 0 || slot >= rm_slots() || slot == me || me < 0 || !sock || *(int32_t *)(hub + 0x488) != 1) return 0;
    if (sp_disc(hub, slot) || !sp_handshaked(sock, slot)) return 0;
    return sp_send(hub, 0, msg, size, slot) != 0;
}

static uint32_t slv_members_rf(void)
{
    uint8_t *rf = g_slv_rf, *e;
    uint32_t m = 0;
    int32_t i, n, me;
    if (!rf) return 0;
    n = *(const int32_t *)(rf + 0x28C);
    e = *(uint8_t **)(rf + 0x298);
    me = sp_my_slot(rf);
    if (me >= 0) m |= 1u << me;
    for (i = 0; e && i < n && i < RM_SLOTS; i++) {
        int32_t s = *(const int32_t *)(e + i * 0x18 + 4);
        if (*(const int32_t *)(e + i * 0x18) && s >= 0 && s < rm_slots() && s != me && !sp_disc(rf + 0x2F0, s)) m |= 1u << s;
    }
    return m;
}

static int slv_me_rf(void) { return g_slv_rf ? sp_my_slot(g_slv_rf) : -1; }

static int slv_host_rf(void)
{
    uint8_t *rf = g_slv_rf, *e;
    int32_t i, n;
    if (!rf) return -1;
    if (rf[0x268]) return sp_my_slot(rf);
    n = *(const int32_t *)(rf + 0x28C);
    e = *(uint8_t **)(rf + 0x298);
    for (i = 0; e && i < n && i < RM_SLOTS; i++)
        if (*(const int32_t *)(e + i * 0x18) && e[i * 0x18 + 0xE]) return *(const int32_t *)(e + i * 0x18 + 4);
    return -1;
}

static int slv_booster_index(const char *code)
{
    int i;
    for (i = 0; i < g_sl_nboost; i++)
        if (strcmp(g_sl_boost[i].code, code) == 0) return i;
    return -1;
}

static int slv_accept_rf(const SlvMsg *m)
{
    if (!g_slv_idle || GetTickCount64() - g_slv_tick > 1000) return 0;   /* v10.6.72: on the room screen now */
    if (!g_sl_scanned) sl_scan_boosters();
    return slv_booster_index(m->booster) >= 0;
}

/* a member's name (UTF-8, cleaned) */
static void slv_name(int slot, char *out, size_t cap)
{
    const uint8_t *e = rm_member(*(uint8_t *const *)RVA(0x140bfd240), slot);   /* v10.6.106 */
    char raw[0x41];
    out[0] = 0;
    if (!e || !e[0x4C] || !e[4]) return;
    memcpy(raw, e + 4, 0x40);
    raw[0x40] = 0;
    rk_name(out, (int)cap, raw);
}

/* booster labels for the picker: group "D-BT01 - D-BT07" (ASCII), booster name in the current language */
static void slr_names_build(void)
{
    int i;
    if (g_slr_names_ok) return;
    for (i = 0; i < g_sl_nchunk; i++) {
        const SlChunk *c = &g_sl_chunk[i];
        if (c->count == 1) sprintf_s(g_slr_gname[i], sizeof g_slr_gname[i], "%s", g_sl_boost[c->first].code);
        else sprintf_s(g_slr_gname[i], sizeof g_slr_gname[i], "%s - %s", g_sl_boost[c->first].code,
                       g_sl_boost[c->first + c->count - 1].code);
    }
    for (i = 0; i < g_sl_nboost; i++) {
        const wchar_t *nm = cf_text ? cf_text(0x90, 0, g_sl_boost[i].index) : NULL;
        wchar_t w[72];
        size_t j, o = 0;
        if (nm && nm[0]) {
            for (j = 0; nm[j] && o + 1 < 72; j++) {
                wchar_t ch = nm[j] == 0xE001 ? L' ' : nm[j];
                if (ch == L' ' && (o == 0 || w[o - 1] == L' ')) continue;
                w[o++] = ch;
            }
            w[o] = 0;
            if (!WideCharToMultiByte(CP_UTF8, 0, w, -1, g_slr_bname[i], (int)sizeof g_slr_bname[i], NULL, NULL))
                strcpy_s(g_slr_bname[i], sizeof g_slr_bname[i], g_sl_boost[i].code);
        } else {
            strcpy_s(g_slr_bname[i], sizeof g_slr_bname[i], g_sl_boost[i].code);
        }
    }
    g_slr_names_ok = 1;
}

static void slr_view_update(void)
{
    SlrView v;
    memset(&v, 0, sizeof v);
    v.state = g_slv_state;
    v.owner = g_slv_owner;
    v.nboost = g_slr_names_ok ? g_sl_nboost : 0;
    v.nchunk = g_slr_names_ok ? g_sl_nchunk : 0;
    if (g_slv_status[0]) WideCharToMultiByte(CP_UTF8, 0, g_slv_status, -1, v.status, (int)sizeof v.status, NULL, NULL);
    v.retry = g_slb_state == SLB_RETRY;
    if (g_slv_state == SLV_IDLE && !v.retry && !slb_has_deck())   /* v10.6.72: why the tables are closed */
        strcpy_s(v.hint, sizeof v.hint, g_slv_owner ? "Plain decks cannot sit here: start a Sneak Preview to build decks."
                                                    : "Plain decks cannot sit here: wait for the host to start a Sneak Preview.");
    if (g_slv_state == SLV_PROMPT) {
        int b = slv_booster_index(g_slv_booster);
        ULONGLONG age = GetTickCount64() - g_slv_t0;
        slv_name(g_slv_from, v.host, sizeof v.host);
        if (!v.host[0]) strcpy_s(v.host, sizeof v.host, "The host");
        strcpy_s(v.booster, sizeof v.booster, b >= 0 && g_slr_names_ok ? g_slr_bname[b] : g_slv_booster);
        v.prompt_left = age < SLV_ASK_MS ? (int)((SLV_ASK_MS - age) / 1000) : 0;
    }
    rp_lock_on();
    g_slr_view = v;
    rp_lock_off();
}

/* spectate.c sp_ext_msg: a non-'VGSP' message popped from the room hub */
static void slv_ext_msg(uint8_t *rf, uint8_t *hub, const uint8_t *p, uint32_t n)
{
    (void)hub;
    g_slv_rf = rf;
    if (!g_slv_room) return;
    slv_on_msg(p, n);
}

/* spectate.c sp_ext_frame: once per pump of the room I am in */
static void slv_frame(uint8_t *rf, uint8_t *hub, int connected)
{
    int was = g_slv_room;
    (void)hub;
    g_slv_rf = rf;
    if (g_slv_frames++ % 30 == 0) g_slv_room = sl_room_sealed();
    if (g_slv_room && !was) {
        elog("sealed: this is a Sneak Preview room (I am %s, slot %d, owner slot %d)",
             rf[0x268] ? "the owner" : "a member", sp_my_slot(rf), slv_host_rf());
        GUARDED("sealed: room entered", df_keep_selection());   /* v10.6.72: what a removed selected deck falls back to */
    }
    if (!g_slv_room) {
        if (g_slv_state != SLV_IDLE && g_slv_state != SLV_BUILD) slv_reset(NULL);
        return;
    }
    if (!g_sl_scanned) sl_scan_boosters();
    slr_names_build();
    if (connected) slv_flush();
    slv_tick();
    slr_view_update();
}

static int slb_room_step(uint8_t *rf);      /* the room build section */

/* spectate.c sp_ext_room: the state-8 handler is about to run; 1 = hold it (our modal has the input) */
static int slv_room(uint8_t *rf, int idle)
{
    LONG req = InterlockedExchange(&g_slr_req, -1);
    int type = req >= 0 ? (int)(req & 0xFF) : 0, arg = req >= 0 ? (int)(req >> 8) : -1;
    (void)idle;
    g_slv_rf = rf;
    g_slv_tick = GetTickCount64();
    g_slv_owner = rf[0x268] != 0;
    g_slv_idle = sp_watch == 0 && rp_mode == RP_OFF && !rf[0x124] && *(const int32_t *)(rf + 0x128) > 0 &&
                 *(const int32_t *)(rf + 0x2AC) == 0 && sp_room_ok(rf);
    if (!g_slv_room) return 0;
    switch (type) {
    case SLR_REQ_START:
        if (g_slv_owner && g_slv_idle && g_slv_state == SLV_IDLE && g_slr_names_ok && g_sl_nboost > 0) {
            g_slv_state = SLV_PICK;
            g_slr_group = 0;
            g_slr_boost = -1;
            slv_set_status(L"Choose the booster for this Sneak Preview.");
        }
        break;
    case SLR_REQ_PICK:
        if (g_slv_state == SLV_PICK && arg >= 0 && arg < g_sl_nboost) {
            g_slv_hold = 1;
            if (!slv_host_start(g_sl_boost[arg].index, g_sl_boost[arg].code)) slv_reset(L"The Sneak Preview could not start.");
        }
        break;
    case SLR_REQ_CANCEL:
        if (g_slv_state == SLV_PICK) { g_slv_hold = 1; slv_reset(NULL); }
        break;
    case SLR_REQ_READY:
    case SLR_REQ_NOTNOW:
        if (g_slv_state == SLV_PROMPT) { g_slv_hold = 1; slv_answer(type == SLR_REQ_READY); }
        break;
    case SLR_REQ_BUILD:                         /* v10.6.72: BUILD MY DECK after the deck list closed without one */
        if (g_slb_state == SLB_RETRY && g_slv_state == SLV_IDLE) {
            g_slv_hold = 1;
            g_slb_state = SLB_WAIT;
            g_slb_tries = 0;
            g_slv_state = SLV_BUILD;
            slv_set_status(L"Opening the deck list ...");
        }
        break;
    }
    if (g_slv_hold && !rp_keys_down()) g_slv_hold = 0;
    if (slb_room_step(rf)) { slr_view_update(); return 1; }
    slr_view_update();
    return g_slv_state == SLV_PICK || g_slv_state == SLV_PROMPT || g_slv_hold;
}

/* ---- overlay (draw thread) and clicks (window thread) ---- */
enum { SLR_HIT_START, SLR_HIT_GROUP, SLR_HIT_BOOST = SLR_HIT_GROUP + SL_CHUNK_MAX, SLR_HIT_GO = SLR_HIT_BOOST + SL_STEP_MAX,
       SLR_HIT_CANCEL, SLR_HIT_READY, SLR_HIT_NOTNOW, SLR_HIT_BUILD, SLR_HITS };
static float slr_rect[SLR_HITS][4];
static int slr_press = -1;
static int (*slr_prev_visible)(void);
static void (*slr_prev_ui)(void);
static int (*slr_prev_message)(UINT msg, WPARAM wp, LPARAM lp);

static int slr_visible(void)
{
    return g_slv_room && g_slv_rf && GetTickCount64() - g_slv_tick < 250 && !sp_watch && rp_mode == RP_OFF &&
           (g_slv_idle || g_slv_state == SLV_PICK || g_slv_state == SLV_PROMPT || g_slv_state == SLV_ASK ||
            g_slv_state == SLV_WAIT);
}

static int slr_modal(void) { return g_slv_state == SLV_PICK || g_slv_state == SLV_PROMPT; }

static int slr_in(const float *r, float x, float y) { return r[2] > r[0] && x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]; }

static int slr_button(int id, float x0, float y0, float x1, float y1, const char *label, float th, int enabled, int red,
                      float mx, float my)
{
    int hot;
    slr_rect[id][0] = x0; slr_rect[id][1] = y0; slr_rect[id][2] = x1; slr_rect[id][3] = y1;
    hot = enabled && slr_in(slr_rect[id], mx, my);
    if (!enabled) rp_box(x0, y0, x1, y1, DF_RGBA(40, 42, 50, 230), DF_RGBA(24, 25, 30, 230), 1.2f, DF_RGBA(80, 84, 96, 255));
    else if (red) rp_box(x0, y0, x1, y1, hot ? DF_RGBA(236, 56, 56, 250) : DF_RGBA(200, 30, 36, 245),
                         hot ? DF_RGBA(150, 20, 24, 250) : DF_RGBA(112, 12, 16, 245), hot ? 2.0f : 1.4f,
                         hot ? DF_RGBA(255, 220, 220, 255) : DF_RGBA(255, 90, 90, 255));
    else rp_box(x0, y0, x1, y1, hot ? DF_RGBA(70, 76, 92, 245) : DF_RGBA(46, 50, 62, 240),
                hot ? DF_RGBA(30, 33, 42, 245) : DF_RGBA(18, 20, 26, 240), hot ? 2.0f : 1.4f,
                hot ? DF_RGBA(235, 238, 245, 255) : DF_RGBA(130, 136, 152, 255));
    df_text((x0 + x1) / 2, (y0 + y1) / 2 - th / 2, th, label, enabled ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(120, 124, 136, 255), 2);
    if (!enabled) memset(slr_rect[id], 0, sizeof slr_rect[id]);
    return hot;
}

static void slr_row(int id, float x0, float y0, float x1, float y1, const char *label, int sel, float mx, float my)
{
    int hot;
    slr_rect[id][0] = x0; slr_rect[id][1] = y0; slr_rect[id][2] = x1; slr_rect[id][3] = y1;
    hot = slr_in(slr_rect[id], mx, my);
    if (sel) rp_box(x0, y0, x1, y1, DF_RGBA(96, 18, 24, 240), DF_RGBA(28, 6, 9, 240), 2.0f, DF_RGBA(255, 52, 52, 255));
    else if (hot) rp_box(x0, y0, x1, y1, DF_RGBA(52, 56, 68, 240), DF_RGBA(12, 13, 18, 235), 1.2f, DF_RGBA(214, 218, 228, 255));
    else rp_box(x0, y0, x1, y1, DF_RGBA(32, 35, 44, 235), DF_RGBA(12, 13, 18, 235), 1.2f, DF_RGBA(72, 78, 94, 255));
    df_text(x0 + 16, (y0 + y1) / 2 - 15, 30, label, DF_RGBA(235, 238, 245, 255), 0);
}

static void slr_ui(void)
{
    SlrView v;
    float mx = -1000, my = -1000, y0 = 18;
    memset(slr_rect, 0, sizeof slr_rect);
    if (!df_mouse(&mx, &my)) mx = my = -1000;
    rp_lock_on();
    v = g_slr_view;
    rp_lock_off();
    if (sp_panel_visible()) {                   /* under LIVE FIGHTS */
        int n;
        rp_lock_on(); n = sp_nrows; rp_lock_off();
        y0 += 56 + n * 62 + 12;
    }
    if (v.retry && v.state == SLV_IDLE) {      /* v10.6.72: the deck list closed without a deck */
        slr_button(SLR_HIT_BUILD, SLR_X1 - 340, y0, SLR_X1, y0 + 56, "BUILD MY DECK", 34, 1, 1, mx, my);
        y0 += 64;
    }
    if (v.state == SLV_IDLE && v.owner && v.nboost > 0) {
        slr_button(SLR_HIT_START, SLR_X1 - 340, y0, SLR_X1, y0 + 56, "START SNEAK PREVIEW", 34, 1, 1, mx, my);
        y0 += 64;
    }
    if (v.status[0] && (v.state == SLV_ASK || v.state == SLV_WAIT || v.state == SLV_BUILD ||
                        (v.state == SLV_IDLE && (v.retry || GetTickCount64() - g_slv_status_at < 8000)))) {
        float w = df_text_w(v.status, 26);
        df_rect(SLR_X1 - w - 24, y0, SLR_X1, y0 + 36, DF_RGBA(10, 12, 18, 220), DF_RGBA(10, 12, 18, 220));
        df_text(SLR_X1 - 12, y0 + 4, 26, v.status, DF_RGBA(255, 214, 90, 255), 1);
    } else if (v.hint[0] && v.state == SLV_IDLE) {
        float w = df_text_w(v.hint, 24);
        df_rect(SLR_X1 - w - 24, y0, SLR_X1, y0 + 34, DF_RGBA(10, 12, 18, 200), DF_RGBA(10, 12, 18, 200));
        df_text(SLR_X1 - 12, y0 + 4, 24, v.hint, DF_RGBA(200, 204, 214, 255), 1);
    }
    if (v.state == SLV_PICK) {                  /* the host's booster picker */
        float x0 = 330, x1 = 1590, py0 = 110, py1 = 970, gy;
        int i, g = g_slr_group, b = g_slr_boost;
        df_rect(0, 0, 1920, 1080, DF_RGBA(0, 0, 0, 170), DF_RGBA(0, 0, 0, 170));
        rp_box(x0, py0, x1, py1, DF_RGBA(26, 30, 42, 235), DF_RGBA(10, 12, 18, 235), 1.4f, DF_RGBA(130, 136, 152, 255));
        df_rect(x0 + 2, py0 + 2, x1 - 2, py0 + 78, DF_RGBA(150, 24, 30, 235), DF_RGBA(70, 8, 12, 235));
        df_text(x0 + 24, py0 + 12, 52, "SNEAK PREVIEW: CHOOSE A BOOSTER", DF_RGBA(255, 255, 255, 255), 0);
        df_text(x0 + 24, py0 + 92, 28, "Everyone in the room opens 5 packs of it.", DF_RGBA(150, 152, 160, 255), 0);
        if (g < 0 || g >= v.nchunk) g = 0;
        for (i = 0; i < v.nchunk && i < SL_CHUNK_MAX; i++) {
            gy = py0 + 140 + i * 74;
            if (gy + 64 > py1 - 100) break;
            slr_row(SLR_HIT_GROUP + i, x0 + 24, gy, x0 + 440, gy + 64, g_slr_gname[i], i == g, mx, my);
        }
        if (g < v.nchunk)
            for (i = 0; i < g_sl_chunk[g].count && i < SL_STEP_MAX; i++) {
                int bi = g_sl_chunk[g].first + i;
                gy = py0 + 140 + i * 74;
                slr_row(SLR_HIT_BOOST + i, x0 + 470, gy, x1 - 24, gy + 64, g_slr_bname[bi], bi == b, mx, my);
            }
        slr_button(SLR_HIT_GO, x1 - 420, py1 - 88, x1 - 220, py1 - 28, "START", 36, b >= 0, 1, mx, my);
        slr_button(SLR_HIT_CANCEL, x1 - 200, py1 - 88, x1 - 32, py1 - 28, "CANCEL", 36, 1, 0, mx, my);
        df_text(x0 + 24, py1 - 72, 26, "Pick a group, then a booster.   Enter: start   Esc: cancel", DF_RGBA(140, 146, 162, 255), 0);
    }
    if (v.state == SLV_PROMPT) {                /* a member's Ready prompt */
        float x0 = 520, x1 = 1400, py0 = 340, py1 = 700;
        char line[200];
        df_rect(0, 0, 1920, 1080, DF_RGBA(0, 0, 0, 140), DF_RGBA(0, 0, 0, 140));
        rp_box(x0, py0, x1, py1, DF_RGBA(26, 30, 42, 240), DF_RGBA(10, 12, 18, 240), 1.4f, DF_RGBA(130, 136, 152, 255));
        df_rect(x0 + 2, py0 + 2, x1 - 2, py0 + 60, DF_RGBA(150, 24, 30, 235), DF_RGBA(70, 8, 12, 235));
        df_text(x0 + 24, py0 + 8, 44, "SNEAK PREVIEW", DF_RGBA(255, 255, 255, 255), 0);
        sprintf_s(line, sizeof line, "%s wants to start a Sneak Preview:", v.host);
        df_text(x0 + 24, py0 + 84, 32, line, DF_RGBA(235, 238, 245, 255), 0);
        df_text(x0 + 24, py0 + 128, 38, v.booster, DF_RGBA(255, 214, 90, 255), 0);
        sprintf_s(line, sizeof line, "Everyone opens 5 packs and builds a deck here. (%d s)", v.prompt_left);
        df_text(x0 + 24, py0 + 182, 26, line, DF_RGBA(150, 152, 160, 255), 0);
        slr_button(SLR_HIT_READY, x0 + 24, py1 - 92, x0 + 420, py1 - 28, "READY", 38, 1, 1, mx, my);
        slr_button(SLR_HIT_NOTNOW, x1 - 420, py1 - 92, x1 - 24, py1 - 28, "NOT NOW", 38, 1, 0, mx, my);
    }
}

static int slr_hit(float x, float y)
{
    int i;
    for (i = 0; i < SLR_HITS; i++)
        if (slr_in(slr_rect[i], x, y)) return i;
    return -1;
}

static void slr_post(int type, int arg) { InterlockedExchange(&g_slr_req, (LONG)(type | arg << 8)); }

static void slr_click(int hit)
{
    if (hit == SLR_HIT_START) slr_post(SLR_REQ_START, 0);
    else if (hit >= SLR_HIT_GROUP && hit < SLR_HIT_GROUP + SL_CHUNK_MAX) { g_slr_group = hit - SLR_HIT_GROUP; g_slr_boost = -1; }
    else if (hit >= SLR_HIT_BOOST && hit < SLR_HIT_BOOST + SL_STEP_MAX) {
        int g = g_slr_group;
        if (g >= 0 && g < g_sl_nchunk && hit - SLR_HIT_BOOST < g_sl_chunk[g].count) g_slr_boost = g_sl_chunk[g].first + hit - SLR_HIT_BOOST;
    }
    else if (hit == SLR_HIT_GO && g_slr_boost >= 0) slr_post(SLR_REQ_PICK, g_slr_boost);
    else if (hit == SLR_HIT_CANCEL) slr_post(SLR_REQ_CANCEL, 0);
    else if (hit == SLR_HIT_READY) slr_post(SLR_REQ_READY, 0);
    else if (hit == SLR_HIT_NOTNOW) slr_post(SLR_REQ_NOTNOW, 0);
    else if (hit == SLR_HIT_BUILD) slr_post(SLR_REQ_BUILD, 0);
}

static int slr_on_message(UINT msg, WPARAM wp, LPARAM lp)
{
    float x, y;
    int hit, sw, modal;
    if (!slr_visible()) { slr_press = -1; return 0; }
    modal = slr_modal();
    switch (msg) {
    case WM_INPUT: {
        RAWINPUT ri;
        UINT sz = sizeof ri;
        USHORT f;
        if (GetRawInputData((HRAWINPUT)lp, RID_INPUT, &ri, &sz, sizeof(RAWINPUTHEADER)) == (UINT)-1) return 0;
        if (ri.header.dwType != RIM_TYPEMOUSE) return 0;
        f = ri.data.mouse.usButtonFlags;
        if (!(f & (RI_MOUSE_LEFT_BUTTON_DOWN | RI_MOUSE_LEFT_BUTTON_UP)))
            return modal && (f & (RI_MOUSE_RIGHT_BUTTON_DOWN | RI_MOUSE_RIGHT_BUTTON_UP | RI_MOUSE_MIDDLE_BUTTON_DOWN |
                                  RI_MOUSE_MIDDLE_BUTTON_UP | RI_MOUSE_WHEEL));
        hit = df_mouse(&x, &y) ? slr_hit(x, y) : -1;
        if (f & RI_MOUSE_LEFT_BUTTON_DOWN) { slr_press = hit; return modal || hit >= 0; }
        sw = modal || slr_press >= 0;
        if (slr_press >= 0 && hit == slr_press) slr_click(hit);
        slr_press = -1;
        return sw;
    }
    case WM_LBUTTONDOWN: case WM_LBUTTONUP: case WM_LBUTTONDBLCLK:
    case WM_RBUTTONDOWN: case WM_RBUTTONUP: case WM_MOUSEWHEEL:
        return modal || (msg != WM_MOUSEWHEEL && df_mouse(&x, &y) && slr_hit(x, y) >= 0);
    case WM_KEYDOWN:
        if (!modal || GetForegroundWindow() != df_hwnd || (lp & (1 << 30))) return modal;
        if (wp == VK_ESCAPE || wp == VK_BACK) slr_post(g_slv_state == SLV_PICK ? SLR_REQ_CANCEL : SLR_REQ_NOTNOW, 0);
        else if (wp == VK_RETURN) {
            if (g_slv_state == SLV_PICK && g_slr_boost >= 0) slr_post(SLR_REQ_PICK, g_slr_boost);
            else if (g_slv_state == SLV_PROMPT) slr_post(SLR_REQ_READY, 0);
        }
        return 1;
    case WM_KEYUP: case WM_CHAR:
        return modal;
    }
    return 0;
}

static int g_slr_overlay;

/* GO: everyone opens their 5 packs and builds a deck in the room (filled in by the in-room build below) */
static void sl_room_build_begin(int pack, const char *booster);
static void slv_build_rf(int pack, const char *booster)
{
    (void)pack;
    sl_room_build_begin(slv_booster_index(booster), booster);
}

/* ---- the deck build in the room (v10.6.72) ------------------------------------------------------------------------
 * Research: session b72d8b49 scratchpad sealed_re/room.md. On GO every player (host included):
 *   1. opens their 5 packs at once (sl_new_pool -> a pool file; g_slb_pool = this room session's pool);
 *   2. the room's own deck list opens (slb_room_step from the state-8 handler: rf+0x5B00 = 3 deck panel, next state
 *      15 = the game's fade, then state 17 = room_open_deck_picker 0x1402238F0, a DeckMenu mode 4; clanfmt.c's mid hook
 *      0x140223A47 says which DeckMenu it is: sl_room_picker). The room keeps pumping its network meanwhile (its update
 *      tail runs in every state), so the vote messages and the member list go on;
 *   3. in that DeckMenu (slb_menu_update, from deckfilter.c's DeckMenu update hook): on the list's first idle frame
 *      the pack opening (sl_open_begin, the shop's ShopPackOpen), then the game's Standard Create New (nation select;
 *      the editor lists the pool, its save stamps the mark); back on the list with the deck saved: deck_select
 *      0x1402D0110(slots, slot) and close the list as its own decide does (BGM call 0x14028B7E0(1, -1), state 0x16).
 *      The editor's save selects only decks with problems, hence the call. Backed out of the nation select / editor:
 *      Create New once more, then the list stays with the pool armed ("+" -> Create New takes it);
 *   4. back on the room screen (slb_after_picker): the selected Standard deck (+0xEA64, what room state 23 loads at a
 *      table) is the pool's deck -> done; else one in the slots is selected; none -> BUILD MY DECK (overlay) opens the
 *      list again.
 * Sitting down in a Sneak Preview room (slb_sit_check: the room's selected-deck check 0x14028C3F0, which state 8 runs
 * on its first frame for the table cells and again on decide) takes only a deck of this session's pool, and nothing
 * while a vote or a build runs. Both clients of a table run fight_setup with both records and decide the rules from
 * both (sl_fight_setup_begin), so the verdict is the same on both sides. Leaving: sl_room_left (RoomFight deleting
 * destructor 0x14022DEB0) ends everything and removes the decks (df_purge). */

typedef void (*SlbSelectFn)(void *slots, int slot);
typedef void (*SlbSoundFn)(int kind, int arg);
typedef uint64_t (*SlRoomDtorFn)(uint8_t *rf, uint32_t flags);
static SlbSelectFn slb_select_fn;           /* deck_select 0x1402D0110(slots 0x140C97160, slot) */
static SlbSoundFn slb_sound_fn;             /* 0x14028B7E0: the deck list's decide / cancel call it with (1, -1) */
static SlRoomDtorFn sl_room_dtor_orig;

static void sl_room_build_begin(int b, const char *booster)
{
    g_slb_dm = NULL;
    g_slb_tries = 0;
    if (b < 0 || b >= g_sl_nboost || !sl_new_pool(b, &g_sl_open_pool)) {
        g_slb_state = SLB_NONE;
        g_slb_pool = 0;
        slv_reset(L"Your packs could not be opened (booster files missing).");
        elog("sealed: room build: cannot open packs of %s", booster);
        return;
    }
    g_slb_pool = g_sl_open_pool.id;
    g_slb_pack = g_sl_boost[b].index;
    g_slb_state = SLB_WAIT;
    g_slb_t0 = GetTickCount64();
    slv_set_status(L"Opening your packs: %hs", booster);
    elog("sealed: room build: pool %u (%s); the deck list opens on the room screen", g_slb_pool, booster);
}

/* clanfmt.c's 0x140223A47 mid hook: the room makes its deck list (rax = the DeckMenu, not built yet) */
static void sl_room_picker(uint8_t *dm)
{
    if (g_slb_state != SLB_OPENING || !dm) return;
    g_slb_dm = dm;
    g_slb_state = SLB_PICKER;
    elog("sealed: room build: the room's deck list is up");
}

static int slb_find(const uint8_t *slots)
{
    int s;
    for (s = 0; g_slb_pool && s < DF_SLOTS; s++)
        if (sl_deck_pool(slots + (size_t)s * DF_REC) == g_slb_pool) return s;
    return -1;
}

/* the deck list of this build, every frame (sl_on_menu_update) */
static void slb_menu_update(uint8_t *dm)
{
    uint8_t *live;
    int slot, s, free_slot = 0, opening = 0;
    if (!dm || dm != g_slb_dm || g_slb_state < SLB_PICKER || g_slb_state > SLB_LIST) return;
    if (g_sl_open != SL_OPEN_IDLE) return;      /* the pack opening runs (it starts Create New when it ends) */
    if (*(const int32_t *)(dm + SL_DM_STATE) != 1 || dm[CF_DM_CHANGE] || sl_alive_fn(dm + 0x128)) return;
    live = df_live();
    slot = slb_find(live);
    if (slot >= 0) {                            /* the deck is saved: it becomes the room deck, the list closes */
        slb_select_fn(live, slot);
        if (slb_sound_fn) slb_sound_fn(1, -1);
        *(int32_t *)(dm + CF_DM_NEXT) = 0x16;
        dm[CF_DM_CHANGE] = 1;
        g_slb_state = SLB_CLOSING;
        elog("sealed: room build: the new deck (slot %d) is picked, the deck list closes", slot);
        return;
    }
    g_sl_new_pool = g_slb_pool;                 /* the editor of the next new deck takes the pool */
    g_sl_new_pool_at = GetTickCount64();
    for (s = 0; s < DF_SLOTS && !free_slot; s++) free_slot = !df_used(live + (size_t)s * DF_REC);
    switch (g_slb_state) {
    case SLB_PICKER:                            /* first idle frame: the packs, then Create New */
        if (!free_slot) {
            g_slb_state = SLB_LIST;
            elog("sealed: room build: no free deck slot in the list");
            break;
        }
        GUARDED("sealed: pack opening", opening = sl_open_begin(dm, g_slb_pack));
        if (!opening) sl_create_standard(dm);
        g_slb_state = SLB_EDIT;
        elog("sealed: room build: %s", opening ? "pack opening" : "no pack opening: straight to the nation select");
        break;
    case SLB_EDIT:                              /* back without a deck: once more, then the list is theirs */
        if (free_slot && g_slb_tries++ < 1) {
            sl_create_standard(dm);
            elog("sealed: room build: no deck saved: nation select again");
        } else {
            g_slb_state = SLB_LIST;
            elog("sealed: room build: the list stays (\"+\" -> Create New builds from the pool)");
        }
        break;
    }
}

/* back on the room screen after the deck list (or it never opened): done, or BUILD MY DECK */
static void slb_after_picker(void)
{
    uint8_t *live = df_live();
    int slot = -1;
    g_slb_dm = NULL;
    if (!slb_has_deck()) {
        slot = slb_find(live);
        if (slot >= 0) slb_select_fn(live, slot);
    }
    if (g_slv_state == SLV_BUILD) g_slv_state = SLV_IDLE;
    if (slb_has_deck()) {
        g_slb_state = SLB_DONE;
        slv_set_status(L"Your Sneak Preview deck is ready: sit at a table to fight.");
        elog("sealed: room build: done (pool %u%s)", g_slb_pool, slot >= 0 ? ", selected here" : "");
    } else {
        g_slb_state = SLB_RETRY;
        slv_set_status(L"No Sneak Preview deck yet: press BUILD MY DECK.");
        elog("sealed: room build: the deck list closed without a deck (pool %u kept)", g_slb_pool);
    }
}

/* slv_room, the room's state-8 handler about to run; 1 = skip it this frame */
static int slb_room_step(uint8_t *rf)
{
    int st = g_slb_state;
    if (st == SLB_WAIT) {
        if (!g_slv_idle || g_slv_hold) return 0;
        *(int32_t *)(rf + 0x5B00) = 3;          /* the deck panel: state 15 fades out, then 17 makes the deck list */
        *(int32_t *)(rf + 0x11C) = 15;
        rf[0x124] = 1;
        g_slb_state = SLB_OPENING;
        g_slb_t0 = GetTickCount64();
        elog("sealed: room build: opening the room's deck list");
        return 1;
    }
    if (st >= SLB_OPENING && st <= SLB_CLOSING && !rf[0x124]) slb_after_picker();
    return 0;
}

/* sl_check_info for the selected-deck check (return 0x14028C6EE): -1 = not in a Sneak Preview room's state 8 */
static int slb_sit_check(const uint8_t *info)
{
    int i;
    const char *why = NULL;
    if (!g_slv_room || !g_slv_rf || GetTickCount64() - g_slv_tick > 1000 || !sl_room_sealed()) return -1;
    if (g_slv_state != SLV_IDLE) return 0;      /* a vote or a deck build runs */
    for (i = 0; i < SL_NOTES; i++)
        if (g_sl_notes[i].info == info)
            return g_slb_pool && sl_deck_pool(g_sl_notes[i].rec) == g_slb_pool && sl_deck_ok(g_sl_notes[i].rec, &why);
    return 0;                                   /* a plain deck */
}

/* the player left the room (its deleting destructor, game thread): everything ends, the decks go */
static void sl_room_left(uint8_t *rf)
{
    int had = g_slv_room || g_slb_pool || g_slb_state != SLB_NONE;
    if (rf != g_slv_rf && !had) return;
    slv_reset(NULL);
    memset(g_slv_pend_on, 0, sizeof g_slv_pend_on);
    g_slv_rf = NULL;
    g_slv_room = g_slv_idle = g_slv_owner = g_slv_hold = 0;
    g_slv_frames = 0;
    g_slb_state = SLB_NONE;
    g_slb_pool = 0;
    g_slb_dm = NULL;
    if (had) {
        int n = df_purge(sl_is_temp, "left the Sneak Preview room");
        elog("sealed: left the Sneak Preview room: %d deck(s) removed%s", n > 0 ? n : 0, n < 0 ? " (later)" : "");
    }
}

static uint64_t sl_room_dtor_hook(uint8_t *rf, uint32_t flags)
{
    GUARDED("sealed: room closed", sl_room_left(rf));
    return sl_room_dtor_orig(rf, flags);
}

static int slr_ext_visible(void) { return slr_visible() || (slr_prev_visible && slr_prev_visible()); }
static void slr_ext_ui(void)
{
    if (slr_prev_ui && slr_prev_visible && slr_prev_visible()) slr_prev_ui();
    if (slr_visible()) GUARDED("sealed room overlay", slr_ui());
    rp_lock_release_mine();
}
static int slr_ext_message(UINT msg, WPARAM wp, LPARAM lp)
{
    int sw = 0;
    GUARDED("sealed room input", sw = slr_on_message(msg, wp, lp));
    if (sw) return 1;
    return slr_prev_message ? slr_prev_message(msg, wp, lp) : 0;
}

/* ---- install ------------------------------------------------------------------------------------------------------ */

static int g_sl_cpu_ok, g_sl_trig_ok, g_sl_tok_ok;

static void install_sealed(void)
{
    static const uint8_t fill_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t nation_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t limit_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xD9, 0x41, 0xB1, 0x01, 0x48, 0x8B,
                                      0x89, 0x18, 0x9A, 0x00, 0x00};
    static const uint8_t trig_b[] = {0x48, 0x8B, 0x8F, 0x18, 0x9A, 0x00, 0x00, 0x48, 0x83, 0xC1, 0x68, 0x41, 0xB1, 0x01};
    static const uint8_t trig_tail_b[] = {0xFF, 0xC8, 0x39, 0x87, 0x5C, 0x06, 0x00, 0x00};  /* 0x140132905 dec eax; cmp */
    static const uint8_t tokrows_b[] = {0x48, 0x89, 0x54, 0x24, 0x10, 0x55, 0x56, 0x41, 0x54, 0x41, 0x55, 0x41, 0x57, 0x48,
                                        0x83, 0xEC, 0x60};                      /* fight_token_rows 0x140137900 */
    static const uint8_t tabrow_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC,
                                       0x20};                                   /* fight_table_row 0x140154250 */
    static const uint8_t tokcall_b[] = {0xE8, 0x6D, 0xC8, 0x01, 0x00, 0x4C, 0x8B, 0xF0};   /* 0x1401379DE call it; mov r14, rax */
    static const uint8_t launch_b[] = {0x44, 0x89, 0xA5, 0xD0, 0x08, 0x00, 0x00, 0x48, 0x8D, 0x8D, 0x00, 0x04, 0x00, 0x00};
    static const uint8_t lua_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x30, 0x48, 0x8B, 0xD9, 0x4D, 0x63, 0xC0, 0x48, 0x8B,
                                    0x49, 0x28};
    sl_dlc_owned = (uint8_t (*)(int))RVA(0x14025de80);
    sl_to_flat = (SlFlatFn)RVA(0x140358a10);
    sl_from_flat = (SlFlatFn)RVA(0x140358490);
    if (!g_cf_deck_ok || !cf_valid_orig) {
        elog("sealed: OFF (needs clanfmt.c's create popup, editor and deck check hooks)");
        return;
    }
    /* the fight rules first: a Sneak Preview fight must never run without them */
    if (memcmp(RVA(0x140135750), limit_b, sizeof limit_b) != 0 || memcmp(RVA(0x1401272f0), nation_b, sizeof nation_b) != 0 ||
        memcmp(RVA(0x140285290), fill_b, sizeof fill_b) != 0) {
        elog("sealed: OFF (unexpected bytes at the damage limit, nation test or deck info fill)");
        return;
    }
    sl_limit_orig = (SlLimitFn)hook("sealed: damage limit", RVA(0x140135750), limit_b, sizeof limit_b, (void *)sl_limit_hook);
    sl_nation_orig = (SlNationFn)hook("sealed: card nation", RVA(0x1401272f0), nation_b, sizeof nation_b, (void *)sl_nation_hook);
    if (!sl_limit_orig || !sl_nation_orig) { elog("sealed: OFF (fight rule hooks failed)"); return; }
    g_sl_trig_ok = memcmp(RVA(0x140132905), trig_tail_b, sizeof trig_tail_b) == 0 &&
                   mid_hook("sealed: trigger damage limit", RVA(0x1401328ca), trig_b, sizeof trig_b, sl_trigger_limit_cb);
    /* v10.6.115: tokens = every token the deck's cards name + its nations' rows (was: a mid hook on the deck nation
       getter 0x1401BA480 choosing whole rows within 113 tokens); the row read call site must be the one we answer */
    sl_tok_res = (SlResFn)RVA(0x1400861f0);
    sl_tok_tabcount = (SlTabCountFn)RVA(0x140154170);
    sl_tok_ctlcount = (SlCtlCountFn)RVA(0x1402bba10);
    sl_tok_ctlrow = (SlCtlRowFn)RVA(0x1402bb870);
    if (memcmp(RVA(0x1401379de), tokcall_b, sizeof tokcall_b) == 0 &&
        memcmp(RVA(0x140137900), tokrows_b, sizeof tokrows_b) == 0 && memcmp(RVA(0x140154250), tabrow_b, sizeof tabrow_b) == 0) {
        sl_tabrow_orig = (SlTabRowFn)hook("sealed: token table row", RVA(0x140154250), tabrow_b, sizeof tabrow_b,
                                          (void *)sl_tabrow_hook);
        if (sl_tabrow_orig)
            sl_tokrows_orig = (SlTokRowsFn)hook("sealed: token rows", RVA(0x140137900), tokrows_b, sizeof tokrows_b,
                                                (void *)sl_tokrows_hook);
        g_sl_tok_ok = sl_tabrow_orig && sl_tokrows_orig;
    }
    /* the CPU's deck and card table */
    if (memcmp(RVA(0x1402b4d60), lua_b, sizeof lua_b) == 0 && memcmp(RVA(0x1401eca84), launch_b, sizeof launch_b) == 0) {
        sl_lua_load_orig = (SlLuaLoadFn)hook("sealed: Lua chunk load", RVA(0x1402b4d60), lua_b, sizeof lua_b,
                                             (void *)sl_lua_load_hook);
        g_sl_cpu_ok = sl_lua_load_orig &&
                      mid_hook("sealed: CPU deck", RVA(0x1401eca84), launch_b, sizeof launch_b, sl_cpu_launch_cb);
    }
    /* the editor session: copy limit, pool counts, problem list, end; without them a Sneak Preview deck would save as
       Cannot Use, so they are required */
    {
        static const uint8_t limit2_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x19, 0x48, 0x8B,
                                           0x3D, 0x2D, 0x5E, 0x98, 0x00};
        static const uint8_t owned_b[] = {0x0F, 0xBA, 0xF2, 0x1F, 0x81, 0xFA, 0x00, 0x80, 0x00, 0x00, 0x73, 0x2A, 0x8B, 0xC2};
        static const uint8_t codes_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56};
        static const uint8_t dtor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20};
        static const uint8_t text_b[] = {0xB9, 0x05, 0x00, 0x00, 0x00, 0x83, 0xBF, 0xA8, 0xD2, 0x00, 0x00, 0x01, 0xBA, 0x32, 0x00,
                                         0x00, 0x00};
        static const uint8_t text_tail_b[] = {0x41, 0xB0, 0x01};                         /* 0x14036A5D0 mov r8b, 1 */
        if (memcmp(RVA(0x1402773e0), limit2_b, sizeof limit2_b) == 0 && memcmp(RVA(0x140049980), owned_b, sizeof owned_b) == 0 &&
            memcmp(RVA(0x140362750), codes_b, sizeof codes_b) == 0 && memcmp(RVA(0x1401f24c0), dtor_b, sizeof dtor_b) == 0) {
            sl_dtor_orig = (SlDtorFn)hook("sealed: editor end", RVA(0x1401f24c0), dtor_b, sizeof dtor_b, (void *)sl_dtor_hook);
            sl_codes_orig = (SlCodesFn)hook("sealed: editor problem list", RVA(0x140362750), codes_b, sizeof codes_b,
                                            (void *)sl_codes_hook);
            /* replaced whole: their trampolines are never called */
            g_sl_session_ok = sl_dtor_orig && sl_codes_orig &&
                              hook("sealed: copy limit (replaced)", RVA(0x1402773e0), limit2_b, sizeof limit2_b,
                                   (void *)sl_copy_limit_hook) &&
                              hook("sealed: owned count (replaced)", RVA(0x140049980), owned_b, sizeof owned_b,
                                   (void *)sl_owned_count_hook);
        }
        if (g_sl_session_ok && memcmp(RVA(0x14036a5d0), text_tail_b, sizeof text_tail_b) == 0)
            mid_hook("sealed: card count text", RVA(0x14036a5b8), text_b, sizeof text_b, sl_count_text_cb);
        if (g_sl_session_ok) {                  /* v10.6.72: the problem texts with the limits and the counts */
            static const uint8_t err_b[] = {0x48, 0x8B, 0x45, 0x6F, 0x48, 0x8B, 0x4D, 0x77, 0x4A, 0x89, 0x4C, 0xF8, 0xF8,
                                            0x42, 0xC6, 0x44, 0xF8, 0xF0, 0x01};
            mid_hook("sealed: problem texts", RVA(0x14036a5d8), err_b, sizeof err_b, sl_err_text_cb);
        }
    }
    if (!g_sl_session_ok) {
        elog("sealed: OFF (editor session hooks: unexpected bytes or not installed)");
        return;
    }
    /* the pack opening (optional: without it a booster pick goes straight on to the new deck) */
    {
        static const uint8_t launch2_b[] = {0x40, 0x57, 0x48, 0x83, 0xEC, 0x40, 0x83, 0xB9, 0xC8, 0x0D, 0x01, 0x00, 0x00, 0x48,
                                            0x8B, 0xF9};
        static const uint8_t ctor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x6C};          /* 0x140240570 */
        static const uint8_t resnew_b[] = {0x40, 0x53, 0x56, 0x57, 0x48, 0x83, 0xEC, 0x30};        /* 0x14024B9C0 */
        static const uint8_t resload_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x55, 0x48, 0x8D};       /* 0x14023BDB0 */
        static const uint8_t node_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83};          /* 0x1404ED860 */
        static const uint8_t crc_b[] = {0x00, 0x00, 0x00, 0x00, 0x96, 0x30, 0x07, 0x77};           /* 0x140832AA0 */
        sl_alloc_fn = (SlAllocFn)RVA(0x1403a41f0);
        sl_node_fn = (SlNodeNewFn)RVA(0x1404ed860);
        sl_name_fn = (SlNameFn)RVA(0x140036940);
        sl_add_fn = (SlTaskAddFn)RVA(0x1404eee80);
        sl_start_fn = (SlTaskStartFn)RVA(0x1404ef0f0);
        sl_alive_fn = (SlAliveFn)RVA(0x1400c03c0);
        sl_kill_fn = (SlKillFn)RVA(0x1404ea620);
        sl_resnew_fn = (SlResNewFn)RVA(0x14024b9c0);
        sl_resload_fn = (SlResLoadFn)RVA(0x14023bdb0);
        sl_gtix_fn = (SlLoadedFn)RVA(0x14028e900);
        sl_tbbc_fn = (SlLoadedFn)RVA(0x1402bbc00);
        sl_openctor_fn = (SlOpenCtorFn)RVA(0x140240570);
        sl_fadeout_fn = (SlFadeStartFn)RVA(0x140288890);
        sl_fadedone_fn = (SlFadeDoneFn)RVA(0x140288870);
        sl_show1_fn = (SlShowFn)RVA(0x14004ab90);
        sl_show2_fn = (SlShowFn)RVA(0x1402c02e0);
        sl_show3_fn = (SlShowFn)RVA(0x140376970);
        sl_shopres_ptr = (uint8_t **)RVA(0x140c62950);
        sl_crc_table = (const uint32_t *)RVA(0x140832aa0);
        if (memcmp(RVA(0x140240570), ctor_b, sizeof ctor_b) == 0 && memcmp(RVA(0x14024b9c0), resnew_b, sizeof resnew_b) == 0 &&
            memcmp(RVA(0x14023bdb0), resload_b, sizeof resload_b) == 0 && memcmp(RVA(0x1404ed860), node_b, sizeof node_b) == 0 &&
            memcmp(RVA(0x140832aa0), crc_b, sizeof crc_b) == 0 && memcmp(RVA(0x140373720), launch2_b, sizeof launch2_b) == 0) {
            sl_launch_orig = (SlLaunchFn)hook("sealed: deck list child launch", RVA(0x140373720), launch2_b, sizeof launch2_b,
                                              (void *)sl_launch_hook);
            g_sl_open_ok = sl_launch_orig != NULL;
        }
        elog("sealed: pack opening %s", g_sl_open_ok ? "on (the shop's ShopPackOpen)" : "OFF (packs go straight to the editor)");
    }
    /* last: the deck info notes (deck checks of Sneak Preview decks); with them the create item appears */
    sl_fill_orig = (SlFillFn)hook("sealed: deck info fill", RVA(0x140285290), fill_b, sizeof fill_b, (void *)sl_fill_hook);
    g_sl_ok = sl_fill_orig != NULL;
    elog("sealed: %s (CPU deck %s, trigger step %s, token rows %s, editor session on)", g_sl_ok ? "on" : "OFF",
         g_sl_cpu_ok ? "on" : "OFF", g_sl_trig_ok ? "on" : "OFF", g_sl_tok_ok ? "on" : "OFF");
    /* v10.6.72: the decks are temporary: removed on leaving the room, left-overs at this start */
    if (g_sl_ok) {
        static const uint8_t rdtor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0xDA, 0x48, 0x8B, 0xF9};
        static const uint8_t select_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x81, 0xEC, 0x70, 0x02, 0x00, 0x00};
        static const uint8_t sound_b[] = {0x48, 0x83, 0xEC, 0x38, 0xC6, 0x44, 0x24, 0x28, 0x00};
        if (memcmp(RVA(0x1402d0110), select_b, sizeof select_b) == 0) slb_select_fn = (SlbSelectFn)RVA(0x1402d0110);
        if (memcmp(RVA(0x14028b7e0), sound_b, sizeof sound_b) == 0) slb_sound_fn = (SlbSoundFn)RVA(0x14028b7e0);
        if (memcmp(RVA(0x14022deb0), rdtor_b, sizeof rdtor_b) == 0)
            sl_room_dtor_orig = (SlRoomDtorFn)hook("sealed: room closed", RVA(0x14022deb0), rdtor_b, sizeof rdtor_b,
                                                   (void *)sl_room_dtor_hook);
        df_after_purge = sl_pool_sweep;
        if (!fw_no_thread)                      /* never in the self test: it would sweep the real pool folder */
            df_purge(sl_is_temp, "left over from the last game");
        elog("sealed: temporary decks: %s", sl_room_dtor_orig ? "removed when leaving the room" :
             "room destructor hook FAILED: removed at the next start only");
    }
    /* the room: start vote messages, the per-pump step, the state-8 input hold, the overlay */
    if (g_sl_ok && sp_hooked && slb_select_fn) {
        slv_send = slv_tx_rf; slv_members = slv_members_rf; slv_me = slv_me_rf; slv_host = slv_host_rf;
        slv_accept = slv_accept_rf; slv_build = slv_build_rf;
        sp_ext_msg = slv_ext_msg; sp_ext_frame = slv_frame; sp_ext_room = slv_room;
        if (df_hooked && rp_overlay) {
            slr_prev_visible = df_ext_visible; slr_prev_ui = df_ext_ui; slr_prev_message = df_ext_message;
            df_ext_visible = slr_ext_visible; df_ext_ui = slr_ext_ui; df_ext_message = slr_ext_message;
            g_slr_overlay = 1;
        }
    }
    elog("sealed: Sneak Preview rooms %s (overlay %s)", g_sl_ok && sp_hooked ? "on" : "OFF", g_slr_overlay ? "on" : "OFF");
}
/* ---- sealed.c self test, core: packs, pool files, deck rules, the CPU's deck (#included by sealed.c) -------------- */

/* fake cards: 2000 vanilla grade 0; 2001-2005 free over / critical / draw / front / heal triggers; pool cards
 * 2101-2110 grade 1 (2105 sentinel), 2201-2208 grade 2, 2301-2305 grade 3, 2401 heal, 2402 critical, 2403 over,
 * 2404 heal, 2501 grade 1 order */
static uint8_t t_sl_master[64][0x80];
static uint8_t t_sl_info[64][0xB0];
static int t_sl_slot(uint32_t id)
{
    if (id == 2000) return 0;
    if (id >= 2001 && id <= 2005) return (int)(id - 2000);
    if (id >= 2101 && id <= 2110) return (int)(id - 2101 + 6);
    if (id >= 2201 && id <= 2208) return (int)(id - 2201 + 16);
    if (id >= 2301 && id <= 2305) return (int)(id - 2301 + 24);
    if (id >= 2401 && id <= 2404) return (int)(id - 2401 + 29);
    if (id == 2501) return 33;
    return -1;
}
/* the real free cards of every nation (g_sl_free) stand in for 2000-2005 */
static uint32_t t_sl_role(uint32_t id)
{
    int r, k;
    for (r = 1; r <= 6; r++)
        for (k = 0; k < 6; k++)
            if (g_sl_free[r][k] == id) return 2000 + (uint32_t)k;
    return id;
}
static uint8_t t_sl_known(void *data, uint32_t id) { (void)data; return t_sl_slot(t_sl_role(id)) >= 0; }
static uint8_t *t_sl_info_of(void *data, uint32_t real)
{
    static const int free_trig[5] = {SL_TRIG_OVER, SL_TRIG_CRIT, SL_TRIG_DRAW, SL_TRIG_FRONT, SL_TRIG_HEAL};
    static const int pool_trig[4] = {SL_TRIG_HEAL, SL_TRIG_CRIT, SL_TRIG_OVER, SL_TRIG_HEAL};
    uint32_t id = t_sl_role(real);
    int s = t_sl_slot(id), grade = 0, type = 1, trig = 0;
    uint8_t *m;
    (void)data;
    if (s < 0) return NULL;
    if (real != id) s += 40;                    /* own slots for the stand-ins */
    m = t_sl_master[s];
    memset(m, 0, sizeof t_sl_master[s]);
    if (id >= 2001 && id <= 2005) { type = 2; trig = free_trig[id - 2001]; }
    else if (id >= 2401 && id <= 2404) { type = 2; trig = pool_trig[id - 2401]; }
    else if (id / 100 == 21) grade = 1;
    else if (id / 100 == 22) grade = 2;
    else if (id / 100 == 23) grade = 3;
    else if (id == 2501) { grade = 1; type = 4; }
    *(uint32_t *)m = real;
    *(int32_t *)(m + SL_M_REG) = 1;
    *(int32_t *)(m + SL_M_NATION) = 1 + (int)(id % 6);
    m[SL_M_TYPE] = (uint8_t)type;
    m[SL_M_GRADE] = (uint8_t)grade;
    *(uint16_t *)(m + SL_M_TRIGGER) = (uint16_t)trig;
    *(int32_t *)(m + SL_M_POWER) = 5000 + grade * 4000 + (int)(id % 7) * 1000;
    *(uint32_t *)(m + SL_M_SENTINEL) = id == 2105;
    *(int32_t *)(m + 0x64) = id == 2001 ? 1 : 0;              /* Olbaria: one per deck */
    memset(t_sl_info[s], 0, sizeof t_sl_info[s]);
    *(uint8_t **)(t_sl_info[s] + 0x10) = m;
    return t_sl_info[s];
}

/* a rate file: section 0 = every grade 1-3 unit + the 4 pool triggers + the order, section 1 = grade 3s + 2 grade 2s */
static uint8_t t_sl_tbb[0x1000];
static size_t t_sl_tbb_size;
static const uint8_t *t_sl_rates(const char *path, size_t *size)
{
    if (strcmp(path, "table/shop/pack/rate/D-BT99/rate_D_BT99.tbb") != 0) { *size = 0; return NULL; }
    *size = t_sl_tbb_size;
    return t_sl_tbb;
}
static void t_sl_make_tbb(void)
{
    uint32_t s0[40][3], s1[8][3];
    int n0 = 0, n1 = 0, i;
    size_t o;
    for (i = 2101; i <= 2110; i++) { s0[n0][0] = i; s0[n0][1] = i == 2101 ? 1 : 5; s0[n0][2] = 1000; n0++; }
    for (i = 2201; i <= 2208; i++) { s0[n0][0] = i; s0[n0][1] = 4; s0[n0][2] = 500; n0++; }
    for (i = 2301; i <= 2305; i++) { s0[n0][0] = i; s0[n0][1] = i == 2301 ? 0 : 2; s0[n0][2] = 200; n0++; }
    for (i = 2401; i <= 2404; i++) { s0[n0][0] = i; s0[n0][1] = 3; s0[n0][2] = 300; n0++; }
    s0[n0][0] = 2501; s0[n0][1] = 5; s0[n0][2] = 800; n0++;
    s0[n0][0] = 2502; s0[n0][1] = 5; s0[n0][2] = 0; n0++;              /* weight 0: never drawn, left out */
    for (i = 2301; i <= 2305; i++) { s1[n1][0] = i; s1[n1][1] = 2; s1[n1][2] = 100; n1++; }
    s1[n1][0] = 2201; s1[n1][1] = 4; s1[n1][2] = 300; n1++;
    s1[n1][0] = 2202; s1[n1][1] = 5; s1[n1][2] = 9000; n1++;          /* group 5: only when 0-4 have nothing */
    memset(t_sl_tbb, 0, sizeof t_sl_tbb);
    memcpy(t_sl_tbb, "TBB1", 4);
    *(uint32_t *)(t_sl_tbb + 4) = 16; *(uint32_t *)(t_sl_tbb + 8) = 2;
    o = 32;
    *(uint32_t *)(t_sl_tbb + 16) = (uint32_t)o;
    memcpy(t_sl_tbb + o, "TBL1", 4); *(uint32_t *)(t_sl_tbb + o + 4) = 16;
    *(uint32_t *)(t_sl_tbb + o + 8) = (uint32_t)(n0 * 12); *(uint32_t *)(t_sl_tbb + o + 12) = 12;
    memcpy(t_sl_tbb + o + 16, s0, (size_t)n0 * 12);
    o += 16 + (size_t)n0 * 12; o = (o + 15) & ~(size_t)15;
    *(uint32_t *)(t_sl_tbb + 20) = (uint32_t)o;
    memcpy(t_sl_tbb + o, "TBL1", 4); *(uint32_t *)(t_sl_tbb + o + 4) = 16;
    *(uint32_t *)(t_sl_tbb + o + 8) = (uint32_t)(n1 * 12); *(uint32_t *)(t_sl_tbb + o + 12) = 12;
    memcpy(t_sl_tbb + o + 16, s1, (size_t)n1 * 12);
    o += 16 + (size_t)n1 * 12; o = (o + 15) & ~(size_t)15;
    *(uint32_t *)(t_sl_tbb + 12) = (uint32_t)o;
    t_sl_tbb_size = o;
}

static void t_sl_put(uint8_t *rec, const uint32_t *ride, int nr, const uint32_t *main_deck, int nm)
{
    int i;
    memset(rec, 0, 0x258);
    for (i = 0; i < nr && i < 10; i++) *(uint32_t *)(rec + 0xF0 + 4 * i) = ride[i];
    for (i = 0; i < nm && i < 60; i++) *(uint32_t *)(rec + 4 * i) = main_deck[i];
    *(int32_t *)(rec + 0x1D4) = 1;
}

/* v10.6.115 tokens: the fight token table as of 2026-11-14 (rows 0-6, 164 bytes) and three ability rows in section 5 */
static const uint32_t t_tok_tab[7][41] = {
    {0, 6351, 10, 21, 0, 4401, 20, 21, 4, 511, 1, 16, 0, 5657, 4, 21, 0, 8328, 20, 21, 0, 18071, 1, 21, 0},
    {1, 2889, 10, 21, 0, 463, 1, 21, 0, 2890, 20, 21, 0},
    {2, 313, 1, 21, 0, 7836, 1, 21, 0, 703, 1, 21, 0, 18341, 1, 21, 0},
    {3, 1120, 10, 21, 0, 343, 1, 21, 0, 7532, 1, 21, 0, 11010, 16, 21, 4, 9082, 1, 21, 0, 9083, 1, 21, 0},
    {4, 493, 1, 21, 0, 11654, 20, 21, 0, 11655, 1, 21, 0, 18136, 1, 21, 0},
    {5, 2890, 20, 21, 0, 2889, 5, 21, 0, 4400, 5, 21, 0, 7533, 20, 21, 4, 733, 1, 21, 0, 789, 5, 21, 0, 10621, 2, 21, 0,
     18020, 1, 21, 0},
    {6, 8326, 10, 21, 0, 10622, 20, 21, 0}};
static uint32_t t_tok_ab[4][SL_TOK_ABROW / 4];
static uint8_t t_tok_resbuf[0x400];
static int t_tok_orig_on, t_tok_orig_calls;
static uint32_t t_tok_orig_sum;
static void *t_tok_res(void) { return t_tok_resbuf; }
static int t_tok_tabcount(void *res, int table) { return res == t_tok_resbuf && table == 2 ? 7 : 0; }
static const uint8_t *t_tok_tabrow(void *res, int table, int row)
{
    return res == t_tok_resbuf && table == 2 && row >= 0 && row < 7 ? (const uint8_t *)t_tok_tab[row] : NULL;
}
static int t_tok_ctlcount(void *ctl, int sec) { return ctl == t_tok_resbuf + 0x308 && sec == 5 ? 4 : 0; }
static const uint8_t *t_tok_ctlrow(void *ctl, int sec, int row)
{
    return ctl == t_tok_resbuf + 0x308 && sec == 5 && row >= 0 && row < 4 ? (const uint8_t *)t_tok_ab[row] : NULL;
}
/* fight_token_rows stand-in: the tokens its row reads would make */
static uint32_t t_tok_rows(void *fighter, const uint8_t *deck, uint8_t create)
{
    int i, k;
    (void)fighter; (void)deck; (void)create;
    t_tok_orig_calls++;
    t_tok_orig_on = g_sl_tok_on;
    t_tok_orig_sum = 0;
    for (i = 0; i < 7; i++) {
        const SlTokRow *r = (const SlTokRow *)sl_tabrow_answer(t_tok_resbuf, 2, i, (const void *)RVA(0x1401379e3));
        if (r && r->nation == 0)
            for (k = 0; k < SL_TOK_RENTS && r->e[k].id; k++) t_tok_orig_sum += r->e[k].count;
    }
    return t_tok_orig_sum;
}

static void self_test_sealed_core(void)
{
    static SlRate s0[SL_RATE_MAX], s1[SL_RATE_MAX], e0[SL_RATE_MAX], e1[SL_RATE_MAX];
    static const uint32_t free_cards[6] = {2000, 2001, 2002, 2003, 2004, 2005};
    static uint8_t fake_data[8];
    CardKnownFn k0 = card_known; CardInfoFn i0 = card_info;
    uint8_t *data0 = *(uint8_t **)RVA(0x140bfd220), rec[0x258];
    uint32_t pool[SL_POOL_MAX], ride[SL_RIDE], main_deck[SL_MAIN], ids[SL_POOL_MAX];
    uint8_t grp[SL_POOL_MAX];
    int n0, n1, n, i, k, ok, dup, g1top, e0n = 0, e1n = 0;
    const char *why = NULL;
    SlPool p, q;
    SlCount c;

    card_known = t_sl_known; card_info = t_sl_info_of;
    *(uint8_t **)RVA(0x140bfd220) = fake_data;

    /* the rate file */
    t_sl_make_tbb();
    g_sl_test_rates = t_sl_rates;
    ok = sl_read_rates("D-BT99", s0, &n0, s1, &n1);
    CHECK(ok && n0 == 28 && n1 == 7 && s0[0].id == 2101 && s0[0].group == 1 && s0[27].id == 2501 &&
          s1[6].id == 2202 && s1[6].group == 5, "sealed: rate file sections 0 / 1 read (weight-0 row left out)");
    CHECK(!sl_read_rates("D-BT98", e0, &e0n, e1, &e1n) && e0n == 0, "sealed: a booster without a rate file opens nothing");
    CHECK(sl_rate_exists("D-BT99") && !sl_rate_exists("CUSTOM") && !sl_rate_exists("D-PR-2025"),
          "sealed: only boosters with a rate file are offered (not the filter tiles CUSTOM / D-PR-2025)");

    /* 5 packs */
    n = sl_open_packs(s0, n0, s1, n1, SL_PACKS, 12345, pool, grp, SL_POOL_MAX);
    for (dup = 0, k = 0; k < SL_PACKS; k++)
        for (i = 0; i < SL_PER_PACK; i++) {
            int j;
            for (j = 0; j < i; j++) dup += pool[k * 7 + i] == pool[k * 7 + j];
        }
    for (ok = 1, k = 0; k < SL_PACKS; k++) {
        uint32_t last = pool[k * 7 + 6];
        ok &= last >= 2201 && last <= 2305 && last != 2202;      /* slot 7 from section 1, never its group 5 */
    }
    CHECK(n == 35 && dup == 0 && ok, "sealed: 5 packs of 7, no card twice in a pack, slot 7 from section 1 groups 0-4");
    memcpy(ids, pool, sizeof pool);
    CHECK(sl_open_packs(s0, n0, s1, n1, SL_PACKS, 12345, pool, grp, SL_POOL_MAX) == 35 && memcmp(ids, pool, 35 * 4) == 0,
          "sealed: the same seed opens the same packs");
    CHECK(sl_open_packs(s0, n0, s1, n1, SL_PACKS, 777, pool, grp, SL_POOL_MAX) == 35 && memcmp(ids, pool, 35 * 4) != 0,
          "sealed: another seed opens other packs");
    for (ok = 1, i = 0; i < 35; i++) ok &= pool[i] != 2502;
    CHECK(ok, "sealed: a weight-0 card is never in a pack");

    /* deck rules */
    {
        static const uint32_t r_ok[4] = {2000, 2101, 2201, 2301};
        static const uint32_t r_bad[4] = {2000, 2101, 2102, 2301};
        static const uint32_t r_three[3] = {2000, 2101, 2301};
        uint32_t m[30];
        for (i = 0; i < 26; i++) m[i] = 2102 + (uint32_t)(i % 3);       /* the same grade 1 many times: no copy limit */
        t_sl_put(rec, r_ok, 4, m, 26);
        CHECK(sl_deck_ok(rec, &why) && !why, "sealed: 4 ride + 26 main, no triggers, 9 copies of a name is fine");
        t_sl_put(rec, r_ok, 4, m, 25);
        CHECK(!sl_deck_ok(rec, &why) && why, "sealed: 25 main cards fail");
        for (i = 0; i < 9; i++) m[i] = 2002;
        m[0] = 2001; m[1] = 2005; m[2] = 2401;
        t_sl_put(rec, r_ok, 4, m, 26);
        sl_count(rec, &c);
        CHECK(sl_deck_ok(rec, NULL) && c.trig == 9 && c.heal == 2 && c.over == 1, "sealed: 9 triggers (2 heal, 1 over) pass");
        m[9] = 2004;
        t_sl_put(rec, r_ok, 4, m, 26);
        CHECK(!sl_deck_ok(rec, NULL), "sealed: 10 triggers fail");
        m[9] = 2109; m[3] = 2404;
        t_sl_put(rec, r_ok, 4, m, 26);
        CHECK(!sl_deck_ok(rec, NULL), "sealed: 3 heal triggers fail");
        m[3] = 2403;
        t_sl_put(rec, r_ok, 4, m, 26);
        CHECK(!sl_deck_ok(rec, NULL), "sealed: 2 over triggers fail");
        m[3] = 2002;
        t_sl_put(rec, r_ok, 4, m, 26);
        CHECK(sl_deck_ok(rec, NULL), "sealed: back to 9 legal triggers");
        t_sl_put(rec, r_bad, 4, m, 26);
        CHECK(!sl_deck_ok(rec, NULL), "sealed: ride deck of grades 0/1/1/3 fails");
        t_sl_put(rec, r_three, 3, m, 26);
        CHECK(!sl_deck_ok(rec, NULL), "sealed: a 3-card ride deck fails");
        for (i = 10; i < 15; i++) m[i] = 2105;
        t_sl_put(rec, r_ok, 4, m, 26);
        CHECK(!sl_deck_ok(rec, NULL), "sealed: 5 sentinels fail");
    }

    /* the CPU's deck */
    n = sl_open_packs(s0, n0, s1, n1, SL_PACKS, 4242, pool, grp, SL_POOL_MAX);
    k = sl_build_deck(pool, grp, n, free_cards, ride, main_deck);
    t_sl_put(rec, ride, 4, main_deck, 26);
    sl_count(rec, &c);
    for (g1top = 0, i = 0; i < n; i++) g1top |= pool[i] == 2101;
    CHECK(k == 26 && ride[0] == 2000 && sl_grade(ride[1]) == 1 && sl_grade(ride[2]) == 2 && sl_grade(ride[3]) == 3 &&
          (!g1top || ride[1] == 2101), "sealed: CPU ride deck = free grade 0 + the best grade 1 / 2 / 3 of its pool");
    CHECK(sl_deck_ok(rec, &why) && c.trig == 9 && c.over == 1 && c.heal == 2, "sealed: CPU deck passes the rules, 9 triggers");
    {
        uint32_t tiny[3] = {2101, 2201, 2301};
        k = sl_build_deck(tiny, NULL, 3, free_cards, ride, main_deck);
        t_sl_put(rec, ride, 4, main_deck, 26);
        CHECK(k == 26 && sl_deck_ok(rec, NULL), "sealed: a tiny pool is filled up with free triggers and grade 0s");
    }

    /* pool files */
    {
        char tmp[MAX_PATH], dir0[MAX_PATH], path[MAX_PATH];
        FILE *f;
        strcpy_s(dir0, MAX_PATH, g_sl_dir);
        GetTempPathA(MAX_PATH, tmp);
        sprintf_s(g_sl_dir, MAX_PATH, "%svgdd2_sealed_test_%lu\\", tmp, GetCurrentProcessId());
        CreateDirectoryA(g_sl_dir, NULL);
        memset(&p, 0, sizeof p);
        p.id = sl_pool_new_id();
        p.seed = 4242;
        strcpy_s(p.booster, sizeof p.booster, "D-BT99");
        p.n = (uint32_t)n;
        memcpy(p.cards, pool, sizeof pool);
        memcpy(p.group, grp, sizeof grp);
        ok = p.id == 1 && sl_pool_save(&p) && sl_pool_load(1, &q) && memcmp(&p, &q, sizeof p) == 0;
        CHECK(ok && sl_pool_new_id() == 2, "sealed: pool file saved and read back, next id 2");
        sl_pool_path(path, 1);
        if (fopen_s(&f, path, "r+b") == 0 && f) { fseek(f, 60, SEEK_SET); fputc(0x55, f); fclose(f); }
        CHECK(!sl_pool_load(1, &q) && q.n == 0, "sealed: a damaged pool file is refused");
        DeleteFileA(path);
        RemoveDirectoryA(g_sl_dir);
        strcpy_s(g_sl_dir, MAX_PATH, dir0);
    }
    memset(rec, 0, sizeof rec);
    *(int32_t *)(rec + 0x1D4) = 1;
    *(uint32_t *)(rec + SL_MARK) = SL_MAGIC | 77;
    CHECK(sl_deck_pool(rec) == 77, "sealed: mark -> pool 77");
    *(int32_t *)(rec + 0x1D4) = 2;
    CHECK(sl_deck_pool(rec) == 0, "sealed: a Vintage deck is never a Sneak Preview deck");
    *(int32_t *)(rec + 0x1D4) = 1;
    *(uint32_t *)(rec + SL_MARK) = 0xC1A0AD08u;
    CHECK(sl_deck_pool(rec) == 0 && sl_deck_pool(NULL) == 0, "sealed: a One Clan mark is not a pool");

    g_sl_test_rates = NULL;
    card_known = k0; card_info = i0;
    *(uint8_t **)RVA(0x140bfd220) = data0;
}

/* ---- self test, hooks: popup steps, editor pool, deck checks, fight rules, tokens, CPU deck and card table -------- */

static int t_sl_room_val;
static int t_sl_room(void) { return t_sl_room_val; }
static int t_sl_code_lo, t_sl_code_hi;
static uint64_t t_sl_dtor(uint8_t *ed) { (void)ed; return 77; }
/* fake problem list: codes 2-6 -> t_sl_code_lo, codes 7-24 -> t_sl_code_hi (<= 24 = a problem), else 0x1D */
static uint16_t t_sl_codes(uint8_t *ed, int16_t c) { (void)ed; return (uint16_t)(c <= 6 ? t_sl_code_lo : c <= 24 ? t_sl_code_hi : 0x1D); }
static int t_sl_limit_val;
static int t_sl_limit(void *f) { (void)f; return t_sl_limit_val; }
static int t_sl_nation_calls;
static uint8_t t_sl_nation(void *c, int n) { (void)c; t_sl_nation_calls++; return n == 0; }
static const wchar_t *t_sl_text(int table, int sec, int key)
{
    if (table == 0x90) return NULL;             /* no booster names: the codes are shown */
    return t_cf_text(table, sec, key);
}

/* fakes for the pack opening's game calls (tasks, ShopRes, ShopPackOpen, fades, the list UI, the supply table) */
enum { T_SL_ADD, T_SL_START, T_SL_LOAD, T_SL_KILL, T_SL_FADE, T_SL_SHOW, T_SL_CTOR, T_SL_ORIG, T_SL_N };
static int t_sl_n[T_SL_N], t_sl_loaded, t_sl_fade_done, t_sl_alive, t_sl_ctor_pack, t_sl_ctor_variant;
static uint8_t t_sl_res[0x4400], t_sl_obj[0xB210], t_sl_node[0x100], t_sl_resnode[0x10];
static uint8_t *t_sl_shopres;
static void *t_sl_alloc_mem(void *a, size_t n, void *tmp) { (void)a; (void)tmp; return n <= sizeof t_sl_obj ? memset(t_sl_obj, 0, sizeof t_sl_obj) : NULL; }
static void *t_sl_alloc_vt[2] = {NULL, (void *)t_sl_alloc_mem};
static void *t_sl_allocator = t_sl_alloc_vt;
static void *t_sl_alloc(void) { return &t_sl_allocator; }
static uint8_t *t_sl_node_new(void *tmp, void *parent, void *alloc) { (void)tmp; (void)parent; (void)alloc; memset(t_sl_node, 0, sizeof t_sl_node); return t_sl_node; }
static void t_sl_name(void *str, const char *name) { *(const char **)str = name; }
static void t_sl_add(uint8_t *node, void *obj, void *tmp, void *alloc) { (void)node; (void)obj; (void)tmp; (void)alloc; t_sl_n[T_SL_ADD]++; }
static void t_sl_start(uint8_t *node, void *obj) { (void)node; (void)obj; t_sl_n[T_SL_START]++; }
static uint8_t t_sl_alive_f(void *h) { (void)h; return (uint8_t)t_sl_alive; }
static void t_sl_kill(void *node) { t_sl_n[T_SL_KILL]++; if (node == t_sl_resnode) t_sl_shopres = NULL; }
static uint8_t *t_sl_resnew(void *alloc, void *tmp)
{
    (void)alloc; (void)tmp;
    memset(t_sl_res, 0, sizeof t_sl_res);
    *(void **)(t_sl_res + 0xE8) = t_sl_resnode;
    t_sl_shopres = t_sl_res;
    return t_sl_res;
}
static void t_sl_resload(uint8_t *res) { (void)res; t_sl_n[T_SL_LOAD]++; }
static uint8_t t_sl_loaded_f(uint8_t *m) { (void)m; return (uint8_t)t_sl_loaded; }
static uint8_t *t_sl_ctor(void *mem, int pack, int variant, int arg)
{
    (void)arg;
    t_sl_n[T_SL_CTOR]++;
    t_sl_ctor_pack = pack;
    t_sl_ctor_variant = variant;
    memset((uint8_t *)mem + 0xA8, 0x11, 8);
    memset((uint8_t *)mem + 0xB0, 0x22, 16);
    return (uint8_t *)mem;
}
static void t_sl_fadeout(int k) { (void)k; t_sl_n[T_SL_FADE]++; }
static uint8_t t_sl_fadedone(void) { return (uint8_t)t_sl_fade_done; }
static void t_sl_show(void *ui, uint8_t on) { (void)ui; (void)on; t_sl_n[T_SL_SHOW]++; }
static uint64_t t_sl_launch(uint8_t *dm) { (void)dm; t_sl_n[T_SL_ORIG]++; return 0; }
static int t_sl_tcount(int t, int sec) { (void)t; (void)sec; return 0; }
static uint32_t t_sl_crc[256];

static void t_sl_open_fakes(int on)
{
    static SlAllocFn a0; static SlNodeNewFn nn0; static SlNameFn na0; static SlTaskAddFn ad0; static SlTaskStartFn st0;
    static SlAliveFn al0; static SlKillFn ki0; static SlResNewFn rn0; static SlResLoadFn rl0; static SlLoadedFn gx0, tb0;
    static SlOpenCtorFn oc0; static SlFadeStartFn fo0; static SlFadeDoneFn fd0; static SlShowFn s10, s20, s30;
    static SlLaunchFn la0; static uint8_t **sp0; static const uint32_t *ct0; static TableCountFn tc0; static int ok0;
    if (on) {
        a0 = sl_alloc_fn; nn0 = sl_node_fn; na0 = sl_name_fn; ad0 = sl_add_fn; st0 = sl_start_fn; al0 = sl_alive_fn;
        ki0 = sl_kill_fn; rn0 = sl_resnew_fn; rl0 = sl_resload_fn; gx0 = sl_gtix_fn; tb0 = sl_tbbc_fn; oc0 = sl_openctor_fn;
        fo0 = sl_fadeout_fn; fd0 = sl_fadedone_fn; s10 = sl_show1_fn; s20 = sl_show2_fn; s30 = sl_show3_fn;
        la0 = sl_launch_orig; sp0 = sl_shopres_ptr; ct0 = sl_crc_table; tc0 = table_count; ok0 = g_sl_open_ok;
        sl_alloc_fn = t_sl_alloc; sl_node_fn = t_sl_node_new; sl_name_fn = t_sl_name; sl_add_fn = t_sl_add;
        sl_start_fn = t_sl_start; sl_alive_fn = t_sl_alive_f; sl_kill_fn = t_sl_kill; sl_resnew_fn = t_sl_resnew;
        sl_resload_fn = t_sl_resload; sl_gtix_fn = sl_tbbc_fn = t_sl_loaded_f; sl_openctor_fn = t_sl_ctor;
        sl_fadeout_fn = t_sl_fadeout; sl_fadedone_fn = t_sl_fadedone; sl_show1_fn = sl_show2_fn = sl_show3_fn = t_sl_show;
        sl_launch_orig = t_sl_launch; sl_shopres_ptr = &t_sl_shopres; sl_crc_table = t_sl_crc; table_count = t_sl_tcount;
        g_sl_open_ok = 1;
        t_sl_shopres = NULL;
        memset(t_sl_n, 0, sizeof t_sl_n);
        t_sl_loaded = t_sl_fade_done = t_sl_alive = 0;
        g_sl_open = SL_OPEN_IDLE;
    } else {
        sl_alloc_fn = a0; sl_node_fn = nn0; sl_name_fn = na0; sl_add_fn = ad0; sl_start_fn = st0; sl_alive_fn = al0;
        sl_kill_fn = ki0; sl_resnew_fn = rn0; sl_resload_fn = rl0; sl_gtix_fn = gx0; sl_tbbc_fn = tb0; sl_openctor_fn = oc0;
        sl_fadeout_fn = fo0; sl_fadedone_fn = fd0; sl_show1_fn = s10; sl_show2_fn = s20; sl_show3_fn = s30;
        sl_launch_orig = la0; sl_shopres_ptr = sp0; sl_crc_table = ct0; table_count = tc0; g_sl_open_ok = ok0;
        g_sl_open = SL_OPEN_IDLE; g_sl_open_dm = NULL; g_sl_open_res = NULL; g_sl_new_pool = 0;
    }
}

static void self_test_sealed_hooks(void)
{
    static const uint32_t free_cards[6] = {2000, 2001, 2002, 2003, 2004, 2005};
    static uint8_t fake_data[8], frame[0x100], items[16 * 16], decks[DF_SLOTS * DF_REC], setup[0x678];
    CardKnownFn k0 = card_known; CardInfoFn i0 = card_info;
    CfListFn lr0 = cf_list_realloc; CfTextFn tx0 = cf_text;
    SlLimitFn lim0 = sl_limit_orig; SlNationFn nat0 = sl_nation_orig;
    uint8_t *data0 = *(uint8_t **)RVA(0x140bfd220), *decks0 = g_df_test_decks;
    uint8_t *dm = (uint8_t *)calloc(1, 0x15400), *ed = (uint8_t *)calloc(1, 0xD400);
    uint8_t rec[DF_REC], owned[0x30], *arr = (uint8_t *)calloc(64, 8), info[0x200];
    int ok0 = g_sl_ok, nb0 = g_sl_nboost, nc0 = g_sl_nchunk, sc0 = g_sl_scanned, i, ok, n;
    char dir0[MAX_PATH], tmp[MAX_PATH];
    uint32_t ride[SL_RIDE], main_deck[SL_MAIN];
    Regs rg;

    CHECK(g_sl_ok && RVA(0x140135750)[0] == 0xFF && RVA(0x1401272f0)[0] == 0xFF && RVA(0x140285290)[0] == 0xFF,
          "sealed: damage limit, card nation and deck info fill hooked");
    CHECK(g_sl_cpu_ok && g_sl_trig_ok && g_sl_tok_ok && RVA(0x1402b4d60)[0] == 0xFF && RVA(0x1401eca84)[0] == 0xFF &&
          RVA(0x1401328ca)[0] == 0xFF && RVA(0x140137900)[0] == 0xFF && RVA(0x140154250)[0] == 0xFF &&
          RVA(0x1401ba480)[0] == 0x8B, "sealed: CPU deck, Lua load, trigger step, token rows + token table row hooked "
          "(v10.6.115: the deck nation getter is no longer)");
    if (!dm || !ed || !arr) { free(dm); free(ed); free(arr); return; }

    card_known = t_sl_known; card_info = t_sl_info_of;
    *(uint8_t **)RVA(0x140bfd220) = fake_data;
    cf_list_realloc = t_cf_list_realloc; cf_text = t_sl_text;
    t_sl_make_tbb();
    g_sl_test_rates = t_sl_rates;
    memset(decks, 0, sizeof decks);
    g_df_test_decks = decks;
    g_sl_ok = 1;
    /* boosters: D-BT01..D-BT09 in two groups, D-BT99 (the fake rate file) in a third */
    g_sl_scanned = 1;
    g_sl_nboost = 10;
    for (i = 0; i < 9; i++) { sprintf_s(g_sl_boost[i].code, 32, "D-BT%02d", i + 1); g_sl_boost[i].index = i; }
    strcpy_s(g_sl_boost[9].code, 32, "D-BT99");
    g_sl_boost[9].index = 99;
    g_sl_nchunk = 3;
    g_sl_chunk[0].first = 0; g_sl_chunk[0].count = 5; wcscpy_s(g_sl_chunk[0].label, 48, L"D-BT01 \x2013 D-BT05");
    g_sl_chunk[1].first = 5; g_sl_chunk[1].count = 4; wcscpy_s(g_sl_chunk[1].label, 48, L"D-BT06 \x2013 D-BT09");
    g_sl_chunk[2].first = 9; g_sl_chunk[2].count = 1; wcscpy_s(g_sl_chunk[2].label, 48, L"D-BT99");

    /* create popup: Std / Sneak Preview / Vin / (One Clan if any) / Recipe / Cancel (the item is off in the game since
       the room version; tested with it on) */
    memset(&rg, 0, sizeof rg);
    t_cf_popup(frame, items, 0);
    rg.rdi = (uint64_t)dm; rg.rsp = (uint64_t)frame; rg.rax = 2;
    g_cf_pop = CF_POP_GAME;
    sl_add_create(&rg);
    CHECK(g_sl_pop == SL_POP_NONE && *(int32_t *)(frame + 0x20 + 0xC) == 4, "sealed: DECK BUILD has no Sneak Preview item (rooms only)");
    g_sl_offline_create = 1;
    memset(&rg, 0, sizeof rg);
    t_cf_popup(frame, items, 0);
    rg.rdi = (uint64_t)dm; rg.rsp = (uint64_t)frame; rg.rax = 2;
    g_cf_pop = CF_POP_GAME;
    sl_add_create(&rg);
    {
        uint8_t *list = frame + 0x20;
        ok = *(int32_t *)(list + 0xC) == 5 && cf_item_text(list, 0) == t_cf_text(0x8A, 5, 0) &&
             wcscmp(cf_item_text(list, 1), L"S Create New (Sneak Preview)") == 0 && cf_item_text(list, 2) == t_cf_text(0x8A, 5, 1);
    }
    CHECK(ok && g_sl_pop == SL_POP_CREATE && rg.rax == 3, "sealed: create item right after Standard Create New (cursor follows)");
    rg.rax = 5 + 3; rg.resume = 0;                  /* Load a Recipe: shifted back for One Clan / the game */
    CHECK(sl_popup_result(&rg) == 0 && rg.rax == 7 && g_sl_pop == SL_POP_NONE, "sealed: a later item is shifted back by one");
    g_sl_pop = SL_POP_CREATE; rg.rax = 5;
    CHECK(sl_popup_result(&rg) == 0 && rg.rax == 5, "sealed: the game's Standard Create New passes unchanged");
    g_sl_pop = SL_POP_CREATE; rg.rax = 6;
    CHECK(sl_popup_result(&rg) == 1 && rg.resume == (uint64_t)RVA(CF_POPUP_END) && g_sl_next == SL_POP_SERIES &&
          *(int32_t *)(dm + CF_DM_NEXT) == 9 && dm[CF_DM_CHANGE] == 1, "sealed: Sneak Preview -> the popup again, booster groups");
    t_cf_popup(frame, items, 0);
    rg.resume = 0; rg.rax = 2;
    CHECK(sl_step_items(&rg) && *(int32_t *)(frame + 0x20 + 0xC) == 4 &&
          wcscmp(cf_item_text(frame + 0x20, 1), L"D-BT06 \x2013 D-BT09") == 0 && cf_item_text(frame + 0x20, 3) == t_cf_text(0x8A, 5, 3) &&
          *(const wchar_t **)(frame + 0x70) == g_sl_series_title && rg.rax == 0 && g_sl_pop == SL_POP_SERIES,
          "sealed: group step lists 3 groups + Cancel");
    rg.rax = 5 + 2;                                 /* the D-BT99 group */
    CHECK(sl_popup_result(&rg) == 1 && g_sl_chunk_sel == 2 && g_sl_next == SL_POP_BOOSTER, "sealed: a group -> booster step");
    t_cf_popup(frame, items, 0);
    rg.resume = 0;
    CHECK(sl_step_items(&rg) && *(int32_t *)(frame + 0x20 + 0xC) == 2 && wcscmp(cf_item_text(frame + 0x20, 0), L"D-BT99") == 0,
          "sealed: booster step lists D-BT99 (code when there is no name) + Cancel");
    rg.rax = 5 + 1;                                 /* Cancel -> groups */
    CHECK(sl_popup_result(&rg) == 1 && g_sl_next == SL_POP_SERIES && rg.resume == (uint64_t)RVA(CF_POPUP_END),
          "sealed: Cancel in the booster step -> groups");
    g_sl_pop = SL_POP_SERIES; g_sl_pop_dm = dm; g_sl_items = 3; rg.rax = 5 + 3;
    CHECK(sl_popup_result(&rg) == 1 && rg.rax == 4, "sealed: Cancel in the group step -> back to the list");
    *(int32_t *)(dm + CF_DM_FILTER) = 2;
    t_cf_popup(frame, items, 2);
    g_sl_pop = SL_POP_NONE; rg.rax = 0;
    sl_add_create(&rg);
    CHECK(g_sl_pop == SL_POP_NONE && *(int32_t *)(frame + 0x20 + 0xC) == 3, "sealed: a Vintage-only list gets no item");
    g_sl_offline_create = 0;
    *(int32_t *)(dm + CF_DM_FILTER) = 0;
    /* booster picked: the packs are opened at once and the shop's opening starts (fakes for every game call) */
    strcpy_s(dir0, MAX_PATH, g_sl_dir);
    GetTempPathA(MAX_PATH, tmp);
    sprintf_s(g_sl_dir, MAX_PATH, "%svgdd2_sealed_hooks_%lu\\", tmp, GetCurrentProcessId());
    CreateDirectoryA(g_sl_dir, NULL);
    t_sl_open_fakes(1);
    g_sl_next = SL_POP_NONE; g_sl_pop = SL_POP_BOOSTER; g_sl_pop_dm = dm; g_sl_items = 1; g_sl_item[0] = 9;
    rg.resume = 0; rg.rax = 5;
    CHECK(sl_popup_result(&rg) == 1 && rg.rax == 4 && rg.resume == 0 && g_sl_new_pool >= 1 && g_sl_open_pool.n == 35 &&
          g_sl_open == SL_OPEN_LOADING && t_sl_shopres == t_sl_res && g_sl_open_res == t_sl_res && g_sl_open_pack == 99 &&
          *(const char **)(t_sl_node + 0x18) && strcmp(*(const char **)(t_sl_node + 0x18), "ShopRes") == 0 &&
          t_sl_n[T_SL_ADD] == 1 && t_sl_n[T_SL_START] == 1, "sealed: D-BT99 picked -> its 5 packs opened, shop resources as a child task, popup closed");
    *(int32_t *)(dm + SL_DM_STATE) = 1; dm[CF_DM_CHANGE] = 0; *(int32_t *)(dm + SL_DM_KIND) = 0;
    *(int32_t *)(dm + CF_DM_NEXT) = 0;
    sl_on_menu_update(dm);
    sl_on_menu_update(dm);
    ok = t_sl_n[T_SL_LOAD] == 1 && g_sl_open == SL_OPEN_LOADING;
    t_sl_loaded = 1;
    sl_on_menu_update(dm);
    CHECK(ok && g_sl_open == SL_OPEN_LAUNCH && *(int32_t *)(dm + SL_DM_KIND) == SL_OPEN_KIND && *(int32_t *)(dm + CF_DM_NEXT) == 10 &&
          dm[CF_DM_CHANGE] == 1, "sealed: loaded on the next frame, then the list launches the opening (its child, state 10)");
    *(int32_t *)(dm + SL_DM_FRAME) = 0;
    sl_launch_hook(dm);
    ok = t_sl_n[T_SL_FADE] == 1 && g_sl_open == SL_OPEN_LAUNCH && t_sl_n[T_SL_ORIG] == 0;
    *(int32_t *)(dm + SL_DM_FRAME) = 1; t_sl_fade_done = 0;
    sl_launch_hook(dm);
    ok = ok && g_sl_open == SL_OPEN_LAUNCH && t_sl_n[T_SL_CTOR] == 0;
    t_sl_fade_done = 1;
    sl_launch_hook(dm);
    {
        const uint8_t *pk = t_sl_obj + 0x391C;
        ok = ok && g_sl_open == SL_OPEN_RUNNING && t_sl_n[T_SL_CTOR] == 1 && t_sl_n[T_SL_SHOW] == 3 && t_sl_n[T_SL_ORIG] == 0 &&
             t_sl_ctor_pack == 99 && t_sl_ctor_variant == 0 && *(const uint32_t *)pk == 5 &&
             *(const uint32_t *)(pk + 8) == (g_sl_open_pool.cards[0] & 0x7FFFFFFFu) && *(const uint32_t *)(pk + 8 + 4) == 1 &&
             *(const uint32_t *)(pk + 8 + 5 * 0x14 + 0x10) == 0 && *(const uint32_t *)(pk + 8 + 6 * 0x14 + 0x10) == 1 &&
             *(const uint32_t *)(pk + 4 + 4 * 0x90 + 4 + 6 * 0x14) == (g_sl_open_pool.cards[34] & 0x7FFFFFFFu) &&
             memcmp(dm + 0x128, t_sl_obj + 0xA8, 8) == 0 && memcmp(dm + 0x130, t_sl_obj + 0xB0, 16) == 0 &&
             *(int32_t *)(dm + CF_DM_NEXT) == 2 && dm[CF_DM_CHANGE] == 1;
    }
    CHECK(ok, "sealed: launch = fade out, hide the list, ShopPackOpen with the 5 packs (7th card = rate section 1), list waits (state 2)");
    *(int32_t *)(dm + SL_DM_STATE) = 2; dm[CF_DM_CHANGE] = 0; t_sl_alive = 1;
    sl_on_menu_update(dm);
    *(int32_t *)(dm + SL_DM_STATE) = 1;
    sl_on_menu_update(dm);
    ok = g_sl_open == SL_OPEN_RUNNING && t_sl_n[T_SL_KILL] == 0;
    t_sl_alive = 0;
    sl_on_menu_update(dm);
    CHECK(ok && g_sl_open == SL_OPEN_IDLE && t_sl_n[T_SL_KILL] == 1 && t_sl_shopres == NULL && *(int32_t *)(dm + SL_DM_KIND) == 6 &&
          *(int32_t *)(dm + CF_DM_NEXT) == 10 && dm[CF_DM_CHANGE] == 1,
          "sealed: opening over and the list back -> shop resources released, the game's Standard Create New");
    sl_launch_hook(dm);
    CHECK(t_sl_n[T_SL_ORIG] == 1, "sealed: the game's own children launch as before");
    *(int32_t *)(dm + SL_DM_KIND) = SL_OPEN_KIND;
    sl_launch_hook(dm);
    CHECK(t_sl_n[T_SL_ORIG] == 2 && *(int32_t *)(dm + SL_DM_KIND) == 6, "sealed: an opening that is not ready -> straight to the new deck");
    /* the editor of that new deck takes the pool that was shown */
    *(int32_t *)(ed + CF_ED_REG) = 1; *(int32_t *)(ed + CF_ED_SLOT) = 7;
    i = (int)g_sl_new_pool;
    sl_editor_init(ed);
    CHECK(g_sl_edit == ed && g_sl_build && g_sl_pool.id == (uint32_t)i && g_sl_pool.n == 35 &&
          memcmp(g_sl_pool.cards, g_sl_open_pool.cards, sizeof g_sl_pool.cards) == 0 && g_sl_new_pool == 0,
          "sealed: the new deck's editor lists the packs just opened");
    /* without the opening: Standard Create New at once, same pool; a pool that could not be opened: the editor tries */
    g_sl_open_ok = 0;
    g_sl_pop = SL_POP_BOOSTER; g_sl_pop_dm = dm; rg.resume = 0; rg.rax = 5;
    CHECK(sl_popup_result(&rg) == 1 && rg.rax == 5 && g_sl_new_pool > (uint32_t)i && g_sl_open == SL_OPEN_IDLE,
          "sealed: no opening -> the game's Standard Create New with the pool pending");
    g_sl_open_ok = 1;
    t_sl_shopres = t_sl_res;                    /* a ShopRes is already there: no second one */
    g_sl_pop = SL_POP_BOOSTER; g_sl_pop_dm = dm; rg.rax = 5;
    CHECK(sl_popup_result(&rg) == 1 && rg.rax == 5 && g_sl_open == SL_OPEN_IDLE, "sealed: never a second ShopRes");
    t_sl_shopres = NULL;
    g_sl_new_pool = 0;
    g_sl_new_booster = 9; g_sl_new_at = GetTickCount64();
    *(int32_t *)(ed + CF_ED_SLOT) = 6;
    sl_editor_init(ed);
    CHECK(g_sl_edit == ed && g_sl_pool.n == 35 && strcmp(g_sl_pool.booster, "D-BT99") == 0 && g_sl_new_booster == -1,
          "sealed: a booster without its pool yet -> the editor opens the packs");
    /* the list closing during the opening forgets it (its child tasks go with it) */
    g_sl_open = SL_OPEN_RUNNING; g_sl_open_dm = dm; g_sl_open_res = t_sl_res;
    sl_menu_closed(dm);
    CHECK(g_sl_open == SL_OPEN_IDLE && g_sl_open_res == NULL, "sealed: the list closing ends the opening's steps");
    t_sl_open_fakes(0);
    /* its card list: the pool's cards with counts + the 6 free cards of Dragon Empire x16 (4, 10-14 stand in here) */
    memset(owned, 0, sizeof owned);
    *(uint8_t **)(owned + 0x20) = arr;
    *(int32_t *)(owned + 0x18) = 64;
    *(int32_t *)(owned + 0x14) = 3;
    n = sl_owned(owned, 1, 1);
    {
        int cnt = *(int32_t *)(owned + 0x14), total = 0, sorted = 1, free16 = 0;
        for (i = 0; i < cnt; i++) {
            uint32_t id = *(uint32_t *)(arr + 8 * i), c = *(uint32_t *)(arr + 8 * i + 4);
            total += (int)c;
            if (i && id <= *(uint32_t *)(arr + 8 * (i - 1))) sorted = 0;
            if ((id == 4 || (id >= 10 && id <= 14)) && c == SL_FREE_COPIES) free16++;
        }
        CHECK(n == 1 && sorted && free16 == 6 && total == 35 + 6 * SL_FREE_COPIES && !g_sl_build,
              "sealed: card list = 35 pool cards (counted per id) + 6 free cards x16, sorted");
    }
    CHECK(sl_owned(owned, 1, 1) == 0, "sealed: the list is replaced once per build");
    /* the editor session: copy limit 60 (a card's own limit stays), pool counts, problem list, count text, end */
    {
        uint32_t c2101 = 2101, c_olb = 10, flagged = 2101u | 0x80000000u, in_pool = 0, k;
        int32_t want = 0;
        *(int32_t *)(ed + SL_ED_NATION) = 1;
        CHECK(g_sl_session_ok && RVA(0x1402773e0)[0] == 0xFF && RVA(0x140049980)[0] == 0xFF && RVA(0x140362750)[0] == 0xFF &&
              RVA(0x1401f24c0)[0] == 0xFF && RVA(0x14036a5b8)[0] == 0xFF, "sealed: editor session hooks in");
        CHECK(sl_copy_limit_hook(&c2101) == 60 && sl_copy_limit_hook(&flagged) == 60 && sl_copy_limit_hook(&c_olb) == 1,
              "sealed: in the session the copy limit is 60, Olbaria keeps its own 1");
        for (k = 0; k < g_sl_pool.n; k++) if (g_sl_pool.cards[k] != 4) { in_pool = g_sl_pool.cards[k]; break; }
        for (k = 0; k < g_sl_pool.n; k++) want += g_sl_pool.cards[k] == in_pool;
        CHECK(in_pool && sl_owned_count_hook(NULL, in_pool, 0) == want && sl_owned_count_hook(NULL, in_pool, 1) == 0 &&
              sl_owned_count_hook(NULL, 4, 0) == SL_FREE_COPIES && sl_owned_count_hook(NULL, 39, 0) == 0 &&
              sl_owned_count_hook(NULL, 9999, 0) == 0, "sealed: owned counts in the session = pool counts + free cards of its nation");
        /* the problem list */
        {
            SlCodesFn co = sl_codes_orig;
            sl_codes_orig = t_sl_codes;
            *(int32_t *)(ed + SL_ED_S_MAIN) = 26; *(int32_t *)(ed + SL_ED_S_TRIG) = 9;
            *(int32_t *)(ed + SL_ED_S_HEAL) = 2; *(int32_t *)(ed + SL_ED_S_OVER) = 1;
            t_sl_code_lo = 7; t_sl_code_hi = 25;
            ok = sl_codes_hook(ed, 0) == 0x1D && sl_codes_hook(ed, 5) == 0x1D;
            *(int32_t *)(ed + SL_ED_S_MAIN) = 25;
            ok = ok && sl_codes_hook(ed, 0) == 0 && sl_codes_hook(ed, 1) == 0x1D;
            *(int32_t *)(ed + SL_ED_S_MAIN) = 27;
            ok = ok && sl_codes_hook(ed, 0) == 1;
            *(int32_t *)(ed + SL_ED_S_MAIN) = 26;
            CHECK(ok, "sealed: problem list: 26 main fine (the game's 50 / 16 triggers / restricted not asked), 25 -> 0, 27 -> 1");
            *(int32_t *)(ed + SL_ED_S_TRIG) = 10;
            ok = sl_codes_hook(ed, 0) == 8;
            *(int32_t *)(ed + SL_ED_S_TRIG) = 9; *(int32_t *)(ed + SL_ED_S_HEAL) = 3;
            ok = ok && sl_codes_hook(ed, 0) == 9 && sl_codes_hook(ed, 10) == 0x1D;
            *(int32_t *)(ed + SL_ED_S_HEAL) = 2; *(int32_t *)(ed + SL_ED_S_OVER) = 2;
            ok = ok && sl_codes_hook(ed, 0) == 13;
            *(int32_t *)(ed + SL_ED_S_OVER) = 1;
            CHECK(ok, "sealed: problem list: 10 triggers -> 8, 3 heals -> 9, 2 overs -> 13");
            t_sl_code_lo = 3;
            ok = sl_codes_hook(ed, 0) == 3;
            t_sl_code_lo = 7; t_sl_code_hi = 15;
            ok = ok && sl_codes_hook(ed, 0) == 15 && sl_codes_hook(ed, 16) == 15;
            CHECK(ok, "sealed: problem list: the game's ride count / sentinel / pool codes and ride grade codes pass through");
            t_sl_code_hi = 25;
            CHECK(sl_codes_hook(ed + 8, 0) == 7, "sealed: another editor's problem list is the game's");
            sl_codes_orig = co;
        }
        memset(&rg, 0, sizeof rg);
        rg.rdi = (uint64_t)ed; rg.rcx = 9; rg.rdx = 50;
        sl_count_text_cb(&rg);
        ok = rg.rcx == 5 && rg.rdx == 26 && rg.resume == (uint64_t)RVA(0x14036a5d0);
        memset(&rg, 0, sizeof rg);
        rg.rdi = (uint64_t)(ed + 8);
        sl_count_text_cb(&rg);
        CHECK(ok && rg.resume == 0, "sealed: the card count text says 26 in this editor only");
        {
            SlDtorFn d0 = sl_dtor_orig;
            uint32_t c4 = 2102;
            sl_dtor_orig = t_sl_dtor;
            ok = sl_dtor_hook(ed + 8) == 77 && g_sl_edit == ed;
            ok = ok && sl_dtor_hook(ed) == 77 && g_sl_edit == NULL && sl_copy_limit_hook(&c4) == 4;
            CHECK(ok, "sealed: the editor closing ends the session (copy limit 4 again)");
            sl_dtor_orig = d0;
            g_sl_edit = ed;
        }
    }
    sl_editor_rebuild(ed);
    CHECK(g_sl_build == 1 && sl_owned(owned, 2, 1) == 0, "sealed: the rebuild lists the pool again (a Vintage list never)");
    g_sl_build = 0;
    memset(rec, 0, sizeof rec);
    *(int32_t *)(rec + 0x1D4) = 1;
    sl_stamp(ed, rec);
    CHECK(sl_deck_pool(rec) == g_sl_pool.id, "sealed: the editor's save gets the mark");
    {
        uint8_t r2[DF_REC];
        memcpy(r2, rec, DF_REC);
        *(uint32_t *)(r2 + SL_MARK) = 0;                  /* the deck list rebuilt it from its recipe */
        ok = sl_deck_pool(r2) == g_sl_pool.id;
        memmove(r2 + 0x210 + 2 * 27, r2 + 0x210 + 2 * 28, 4);  /* a code-6 removal compacted the codes */
        *(uint16_t *)(r2 + 0x210 + 2 * 29) = 0x1D;
        ok = ok && sl_deck_pool(r2) == g_sl_pool.id;
        memset(r2 + 0x210, 0, 60);
        CHECK(ok && sl_deck_pool(r2) == 0, "sealed: the pool link survives in the problem codes (+0x1FC cleared, codes compacted)");
    }
    /* a marked deck opened later loads its pool; a plain one is left alone */
    memcpy(decks + 3 * DF_REC, rec, DF_REC);
    *(uint32_t *)(decks + 3 * DF_REC) = 2101;
    i = (int)g_sl_pool.id;
    memset(&g_sl_pool, 0, sizeof g_sl_pool);
    *(int32_t *)(ed + CF_ED_SLOT) = 3;
    sl_editor_init(ed);
    CHECK(g_sl_edit == ed && g_sl_pool.id == (uint32_t)i && g_sl_pool.n == 35, "sealed: a marked deck's editor lists its pool");
    *(int32_t *)(ed + CF_ED_SLOT) = 8;
    sl_editor_init(ed);
    CHECK(g_sl_edit == NULL && !g_sl_build, "sealed: a plain new Standard deck is the game's");
    {
        char path[MAX_PATH];
        int id;
        (void)i;
        for (id = 1; id <= 8; id++) { sl_pool_path(path, (uint32_t)id); DeleteFileA(path); }
        RemoveDirectoryA(g_sl_dir);
        strcpy_s(g_sl_dir, MAX_PATH, dir0);
    }

    /* deck checks: a noted info -> the rules; a deck list other than DECK BUILD / CPU FIGHT -> Cannot Use */
    {
        static const uint32_t r4[4] = {2000, 2101, 2201, 2301};
        uint32_t m[26];
        for (i = 0; i < 26; i++) m[i] = 2102 + (uint32_t)(i % 3);
        t_sl_put(rec, r4, 4, m, 26);
        *(uint32_t *)(rec + SL_MARK) = SL_MAGIC | 5;
        sl_note_fill(info, rec);
        CHECK(sl_check_info(info, NULL) == 1, "sealed: a noted 26 + 4 deck passes the deck check");
        g_cf_row_list = dm + CF_DM_LIST;
        g_sl_test_room = t_sl_room; t_sl_room_val = 0;
        *(int32_t *)(dm + 0x14FC8) = 4;
        CHECK(sl_check_info(info, NULL) == 0, "sealed: in another room's / the D Skill picker it is Cannot Use");
        *(int32_t *)(dm + 0x14FC8) = 2;
        CHECK(sl_check_info(info, NULL) == 0, "sealed: in the CPU FIGHT picker it is Cannot Use (rooms only)");
        *(int32_t *)(dm + 0x14FC8) = 4; t_sl_room_val = 1;
        CHECK(sl_check_info(info, NULL) == 0, "sealed: in a Sneak Preview room's picker, not this session's pool: Cannot Use");
        g_slb_pool = 5;
        CHECK(sl_check_info(info, NULL) == 1, "sealed: in a Sneak Preview room's picker this session's deck can be used");
        CHECK(sl_check_info(info + 0x100, NULL) == 0, "sealed: a plain deck there is Cannot Use");
        g_slb_pool = 0;
        t_sl_room_val = 0;
        g_cf_row_list = NULL;
        t_sl_put(rec, r4, 4, m, 25);
        *(uint32_t *)(rec + SL_MARK) = SL_MAGIC | 5;
        sl_note_fill(info, rec);
        CHECK(sl_check_info(info, NULL) == 0, "sealed: 25 cards fail it");
        *(uint32_t *)(rec + SL_MARK) = 0;
        sl_note_fill(info, rec);
        CHECK(sl_check_info(info, NULL) == -1, "sealed: the info filled from a plain deck is the game's again");
    }

    /* fight setup: decided from the records' shape */
    memset(setup, 0, sizeof setup);
    *(int32_t *)(setup + 0x178) = 1; *(int32_t *)(setup + 0xA8) = 26; *(int32_t *)(setup + 0xB0) = 4;
    *(int32_t *)(setup + 0xBC) = 9; *(int32_t *)(setup + 0xCC) = 2; *(int32_t *)(setup + 0xD0) = 1;
    *(int32_t *)(setup + 0x268 + 0x178) = 1; *(int32_t *)(setup + 0x268 + 0xA8) = 50; *(int32_t *)(setup + 0x268 + 0xB0) = 4;
    g_sl_cpu_armed = 1;
    sl_fight_setup_begin(setup);
    CHECK(!g_sl_fight && !g_sl_ai_live, "sealed: a CPU fight is never a Sneak Preview fight now (rooms only)");
    g_sl_cpu_fights = 1; g_sl_cpu_armed = 1;
    sl_fight_setup_begin(setup);
    CHECK(g_sl_fight && g_sl_ai_live && !g_sl_cpu_armed, "sealed: (with CPU fights on) a 26 + 4 deck = Sneak Preview fight, card table on");
    g_sl_cpu_fights = 0;
    CHECK(sl_check_info(setup, (const void *)RVA(0x14016e8f6)) == 1 &&
          sl_check_info(setup + 0x268, (const void *)RVA(0x14016e8f6)) == -1, "sealed: fight setup's check: shape -> pass, 50 -> the game's");
    *(int32_t *)(setup + 0xBC) = 10;
    CHECK(sl_check_info(setup, (const void *)RVA(0x14016e8f6)) == 0, "sealed: fight setup's check: 10 triggers fail");
    *(int32_t *)(setup + 0xBC) = 9;
    *(int32_t *)(setup + 0x4D0) = 2;
    t_sl_room_val = 0;
    sl_fight_setup_begin(setup);
    CHECK(!g_sl_fight && !g_sl_ai_live, "sealed: a table fight in another room is never a Sneak Preview fight");
    t_sl_room_val = 1;
    sl_fight_setup_begin(setup);
    CHECK(g_sl_fight && !g_sl_ai_live, "sealed: a table fight in a Sneak Preview room is one");
    t_sl_room_val = 0;
    *(int32_t *)(setup + 0x4D0) = 8;
    sl_fight_setup_begin(setup);
    CHECK(g_sl_fight && !g_sl_ai_live, "sealed: its replay is one too (no card table: the CPU replays its decisions)");

    /* damage limit and nations */
    sl_limit_orig = t_sl_limit; sl_nation_orig = t_sl_nation;
    t_sl_limit_val = 6;
    CHECK(sl_limit_hook(NULL) == 4, "sealed: lose at 4 damage");
    t_sl_limit_val = 7;
    CHECK(sl_limit_hook(NULL) == 5, "sealed: a card's \"lose at 7\" becomes 5");
    t_sl_nation_calls = 0;
    CHECK(sl_nation_hook(NULL, 3) == 1 && sl_nation_hook(NULL, 0) == 1 && t_sl_nation_calls == 1,
          "sealed: every card has every nation (nation 0 asks the game)");
    g_sl_fight = 0;
    t_sl_limit_val = 6;
    CHECK(sl_limit_hook(NULL) == 6 && sl_nation_hook(NULL, 3) == 0, "sealed: plain fights keep 6 damage and real nations");
    sl_limit_orig = lim0; sl_nation_orig = nat0;

    /* v10.6.115 tokens: every token the deck's cards name + its nations' rows, each once, deck + tokens <= 184 */
    g_sl_fight = 1;
    {
        static const uint32_t r4[4] = {2000, 2101, 2201, 2301};
        SlResFn res0 = sl_tok_res; SlTabCountFn tc0 = sl_tok_tabcount; SlCtlCountFn cc0 = sl_tok_ctlcount;
        SlCtlRowFn cr0 = sl_tok_ctlrow; SlTabRowFn tr0 = sl_tabrow_orig; SlTokRowsFn to0 = sl_tokrows_orig;
        uint32_t m[26], got;
        int dup = 0, row0 = 1, moms = 0, s313 = 0, s4400 = 0, plant = 0, k, total = 0, rows_nat0 = 1;
        /* nations 1 + id % 6: 2102 Dark States (3) x10, 2104 Stoicheia (5) x8, 2105 Lyrical (6) x4, 2103 Brandt (4) x2,
           2101 Keter (2) x2; ride 2000 (3), 2101 (2), 2201 (6), 2301 (4): no Dragon Empire card at all */
        for (i = 0; i < 26; i++) m[i] = i < 10 ? 2102 : i < 18 ? 2104 : i < 22 ? 2105 : i < 24 ? 2103 : 2101;
        t_sl_put(rec, r4, 4, m, 26);
        *(int32_t *)(rec + 0x150) = 4;
        memset(t_tok_ab, 0, sizeof t_tok_ab);
        t_tok_ab[0][0] = 2103; t_tok_ab[0][64] = 2889;          /* a Brandt Gate card naming Momokke D-BT05/T01 */
        t_tok_ab[1][0] = 2999; t_tok_ab[1][100] = 4400;          /* a card not in the deck naming D-BT09/T01 */
        t_tok_ab[2][0] = 2104; t_tok_ab[2][300] = 313;           /* a deck card naming D-SS03/T03 */
        t_tok_ab[3][0] = 2999; t_tok_ab[3][9] = 1120; t_tok_ab[3][10] = 11010; t_tok_ab[3][11] = 2890; t_tok_ab[3][12] = 7533;
        t_tok_ab[3][13] = 343; t_tok_ab[3][14] = 7532; t_tok_ab[3][15] = 9082; t_tok_ab[3][16] = 9083; t_tok_ab[3][17] = 789;
        sl_tok_res = t_tok_res; sl_tok_tabcount = t_tok_tabcount; sl_tok_ctlcount = t_tok_ctlcount; sl_tok_ctlrow = t_tok_ctlrow;
        sl_tabrow_orig = t_tok_tabrow; sl_tokrows_orig = t_tok_rows;
        g_sl_tok_deck = NULL;
        t_tok_orig_calls = 0;
        got = sl_tokrows_hook(NULL, rec, 0);
        for (i = 0; i < g_sl_tok_kinds; i++) {
            const SlTokEnt *e = &g_sl_tok_out[i / SL_TOK_RENTS].e[i % SL_TOK_RENTS];
            total += (int)e->count;
            for (k = 0; k < i; k++) dup |= g_sl_tok_out[k / SL_TOK_RENTS].e[k % SL_TOK_RENTS].id == e->id;
            if (e->id == 2889) moms = (int)e->count;
            if (e->id == 313) s313 = 1;
            if (e->id == 4400) s4400 = 1;
            if (e->id == 10622) plant = (int)e->count;
        }
        for (k = 1; k < 25; k += 4) {
            int found = 0;
            for (i = 0; i < g_sl_tok_kinds; i++)
                found |= g_sl_tok_out[i / SL_TOK_RENTS].e[i % SL_TOK_RENTS].id == t_tok_tab[0][k] &&
                         g_sl_tok_out[i / SL_TOK_RENTS].e[i % SL_TOK_RENTS].count == t_tok_tab[0][k + 1];
            row0 &= found;
        }
        for (i = 0; i < SL_TOK_TROWS; i++) rows_nat0 &= g_sl_tok_out[i].nation == 0;
        CHECK(t_tok_orig_calls == 1 && t_tok_orig_on && g_sl_tok_ready && !g_sl_tok_on && got == (uint32_t)total &&
              total == g_sl_tok_total, "sealed: tokens: fight_token_rows reads the chosen list (rows of nation 0)");
        CHECK(moms == 10 && s313, "sealed: tokens: Momokke (named by a deck card, no Dragon Empire card) x10, D-SS03/T03 too");
        CHECK(total <= SL_TOK_ZONE - 30 && !dup && row0 && rows_nat0,
              "sealed: tokens: row 0 whole, each token once, 30 cards + tokens within 184");
        CHECK(plant == 20, "sealed: tokens: Plant (no card names it: hard-coded makers) comes before named tokens");
        CHECK(sl_tabrow_answer(t_tok_resbuf, 2, 0, (const void *)0x1234) == (const uint8_t *)t_tok_tab[0],
              "sealed: tokens: other row reads get the game's rows");
        (void)s4400;
        g_sl_tok_deck = NULL;
        t_tok_orig_calls = 0;
        got = sl_tokrows_hook(NULL, rec, 0);
        CHECK(sl_tokrows_hook(NULL, rec, 1) == got && t_tok_orig_calls == 2 && got == (uint32_t)total,
              "sealed: tokens: the count and create runs make the same list");
        m[0] = 0;
        t_sl_put(rec, r4, 4, m, 26);
        t_tok_orig_calls = 0;
        sl_tokrows_hook(NULL, rec, 0);
        CHECK(t_tok_orig_calls == 1 && !t_tok_orig_on, "sealed: tokens: a 25-card deck keeps the game's token rows");
        sl_tok_res = res0; sl_tok_tabcount = tc0; sl_tok_ctlcount = cc0; sl_tok_ctlrow = cr0;
        sl_tabrow_orig = tr0; sl_tokrows_orig = to0;
        g_sl_tok_deck = NULL; g_sl_tok_ready = 0;
    }
    g_sl_fight = 0;

    /* the CPU's deck and card table */
    ok = sl_cpu_deck("D-BT99", 99, ride, main_deck, &n);
    memset(rec, 0, sizeof rec);
    t_sl_put(rec, ride, 4, main_deck, 26);
    CHECK(ok && sl_deck_ok(rec, NULL), "sealed: the CPU's deck from its own 5 packs passes the rules");
    sl_ai_build(ride, main_deck);
    {
        int rows = 0, ids_ok = 1;
        const char *p = g_sl_ai_text;
        while (p && (p = strstr(p, "{id=")) != NULL) { rows++; p += 4; }
        for (i = 0; i < SL_MAIN && g_sl_ai_text; i++) {
            char want[24];
            sprintf_s(want, sizeof want, "{id=%u,", main_deck[i]);
            if (!strstr(g_sl_ai_text, want)) ids_ok = 0;
        }
        CHECK(g_sl_ai_len > 1000 && rows > 15 && ids_ok && strstr(g_sl_ai_text, "function TableSetInit()") &&
              strstr(g_sl_ai_text, "CreatePrisonInDeckCardList(DeckCardTbl)") && strstr(g_sl_ai_text, "\"Nirvana\"") &&
              strstr(g_sl_ai_text, "UniquePrioList = {"), "sealed: CPU card table = var_0099's 15 rows + every card of its deck");
        {
            int c1 = 0, c2 = 0;
            for (p = g_sl_ai_text; (p = strstr(p, "Commonflag=0")) != NULL; p++) c1++;
            for (p = strstr(g_sl_ai_text, "ComPrioList = {"); p && (p = strchr(p + 1, '\n')) != NULL && p[1] == '{';) c2++;
            CHECK(c1 == rows && c2 == rows, "sealed: one ComPrioList row per card");
        }
    }
    g_sl_ai_live = 0;

    g_sl_test_room = NULL;
    g_sl_ok = ok0; g_sl_nboost = nb0; g_sl_nchunk = nc0; g_sl_scanned = sc0;
    g_sl_edit = NULL; g_sl_build = 0; g_sl_pop = SL_POP_NONE; g_sl_next = SL_POP_NONE; g_sl_new_booster = -1;
    memset(g_sl_notes, 0, sizeof g_sl_notes);
    g_sl_test_rates = NULL;
    g_df_test_decks = decks0;
    cf_list_realloc = lr0; cf_text = tx0;
    card_known = k0; card_info = i0;
    *(uint8_t **)RVA(0x140bfd220) = data0;
    free(dm); free(ed); free(arr);
}

/* ---- self test: the start vote with a fake room of 3 members (slots 0 = host, 1, 2) ---------------------------- */
static SlvMsg t_slv_out[16];
static int t_slv_to[16], t_slv_nout, t_slv_me_val, t_slv_built;
static uint32_t t_slv_mem;
static int t_slv_send(int slot, const void *msg, uint32_t size)
{
    if (t_slv_nout < 16 && size == sizeof(SlvMsg)) { memcpy(&t_slv_out[t_slv_nout], msg, size); t_slv_to[t_slv_nout++] = slot; }
    return 1;
}
static uint32_t t_slv_members(void) { return t_slv_mem; }
static int t_slv_me(void) { return t_slv_me_val; }
static int t_slv_host(void) { return 0; }
static void t_slv_build(int pack, const char *booster) { (void)pack; (void)booster; t_slv_built++; }

static void self_test_sealed_vote(void)
{
    int (*s0)(int, const void *, uint32_t) = slv_send; uint32_t (*m0)(void) = slv_members; int (*me0)(void) = slv_me;
    int (*h0)(void) = slv_host; void (*b0)(int, const char *) = slv_build;
    int (*a0)(const SlvMsg *) = slv_accept;   /* the real one asks the room (and scans game tables) */
    SlvMsg reply;
    int ok;
    slv_send = t_slv_send; slv_members = t_slv_members; slv_me = t_slv_me; slv_host = t_slv_host; slv_build = t_slv_build;
    slv_accept = NULL;
    t_slv_mem = 0x7; t_slv_me_val = 0; t_slv_nout = 0; t_slv_built = 0;
    slv_reset(NULL);

    /* host asks */
    ok = slv_host_start(60, "DZ-BT11") && g_slv_state == SLV_ASK && t_slv_nout == 2 && t_slv_to[0] == 1 && t_slv_to[1] == 2 &&
         t_slv_out[0].type == SLV_START && t_slv_out[0].pack == 60 && strcmp(t_slv_out[0].booster, "DZ-BT11") == 0 &&
         t_slv_out[0].session == g_slv_session && t_slv_out[0].magic == SLV_MAGIC;
    CHECK(ok, "sealed vote: the host's START goes to the 2 other members with the booster");
    t_slv_me_val = 1;
    CHECK(!slv_host_start(60, "X"), "sealed vote: only the host can start");
    t_slv_me_val = 0;
    /* one ready, then the second: GO to both, build here */
    reply = t_slv_out[0]; reply.type = SLV_READY; reply.from = 1;
    t_slv_nout = 0;
    slv_on_msg((const uint8_t *)&reply, sizeof reply);
    ok = g_slv_state == SLV_ASK && t_slv_nout == 0 && !t_slv_built;
    reply.from = 2;
    slv_on_msg((const uint8_t *)&reply, sizeof reply);
    CHECK(ok && g_slv_state == SLV_BUILD && t_slv_built == 1 && t_slv_nout == 2 && t_slv_out[0].type == SLV_GO &&
          t_slv_out[1].type == SLV_GO, "sealed vote: everyone ready -> GO to all, the host opens its packs");
    /* a decline cancels */
    slv_reset(NULL); t_slv_nout = 0; t_slv_built = 0;
    slv_host_start(60, "DZ-BT11");
    reply = t_slv_out[0]; reply.type = SLV_DECLINE; reply.from = 2; t_slv_nout = 0;
    slv_on_msg((const uint8_t *)&reply, sizeof reply);
    CHECK(g_slv_state == SLV_IDLE && t_slv_nout == 2 && t_slv_out[0].type == SLV_CANCEL && !t_slv_built,
          "sealed vote: one Not now -> CANCEL to all");
    /* a member leaving cancels; an old session's reply is ignored */
    slv_reset(NULL); t_slv_nout = 0;
    slv_host_start(60, "DZ-BT11");
    reply = t_slv_out[0]; reply.type = SLV_READY; reply.from = 1; reply.session ^= 0x10;
    slv_on_msg((const uint8_t *)&reply, sizeof reply);
    ok = g_slv_ready == 1;
    t_slv_mem = 0x5; t_slv_nout = 0;
    slv_tick();
    CHECK(ok && g_slv_state == SLV_IDLE && t_slv_nout == 1 && t_slv_out[0].type == SLV_CANCEL,
          "sealed vote: a reply of another session counts nothing; a member leaving cancels");
    /* a member's side: prompt, ready, GO */
    slv_reset(NULL); t_slv_mem = 0x7; t_slv_me_val = 2; t_slv_nout = 0; t_slv_built = 0;
    memset(&reply, 0, sizeof reply);
    reply.magic = SLV_MAGIC; reply.type = SLV_START; reply.from = 0; reply.session = 0x1234; reply.pack = 58;
    strcpy_s(reply.booster, sizeof reply.booster, "DZ-BT10");
    ok = slv_on_msg((const uint8_t *)&reply, sizeof reply) && g_slv_state == SLV_PROMPT && g_slv_pack == 58;
    slv_answer(1);
    ok = ok && g_slv_state == SLV_WAIT && t_slv_nout == 1 && t_slv_to[0] == 0 && t_slv_out[0].type == SLV_READY &&
         t_slv_out[0].session == 0x1234 && t_slv_out[0].from == 2;
    reply.type = SLV_GO;
    slv_on_msg((const uint8_t *)&reply, sizeof reply);
    CHECK(ok && g_slv_state == SLV_BUILD && t_slv_built == 1, "sealed vote: a member gets the prompt, says Ready, opens on GO");
    slv_reset(NULL);
    reply.type = SLV_START;
    slv_on_msg((const uint8_t *)&reply, sizeof reply);
    slv_answer(0);
    CHECK(g_slv_state == SLV_IDLE && t_slv_out[1].type == SLV_DECLINE, "sealed vote: Not now -> DECLINE to the host");
    reply.magic = 0x50534756u;                      /* spectate.c's 'VGSP' */
    CHECK(slv_on_msg((const uint8_t *)&reply, sizeof reply) == 0, "sealed vote: other messages are not ours");

    slv_reset(NULL);
    slv_send = s0; slv_members = m0; slv_me = me0; slv_host = h0; slv_build = b0;
    slv_accept = a0;
}

/* ---- self test: the deck build in the room, the sit check, temporary decks (v10.6.72) ------------------------- */
static int t_slb_sounds;
static void t_slb_select(void *slots, int slot) { *(int32_t *)((uint8_t *)slots + DF_ARRAY + 4) = slot; }
static void t_slb_sound(int k, int a) { (void)k; (void)a; t_slb_sounds++; }
static uint8_t t_slb_alive(void *h) { (void)h; return 0; }

static void self_test_sealed_room(void)
{
    static uint8_t decks[DF_ARRAY + 16], info[0x200], info2[0x200];
    int32_t *sel = (int32_t *)(decks + DF_ARRAY);
    uint8_t *rf = (uint8_t *)calloc(1, 0x61C0), *dm = (uint8_t *)calloc(1, 0x15400), *dm2 = (uint8_t *)calloc(1, 0x15400);
    uint8_t *decks0 = g_df_test_decks, *row0 = g_cf_row_list, rec[DF_REC];
    SlbSelectFn sel0 = slb_select_fn; SlbSoundFn snd0 = slb_sound_fn; RpAliveFn al0 = rp_task_alive;
    int (*room0)(void) = g_sl_test_room;
    int (*s0)(int, const void *, uint32_t) = slv_send; int (*me0)(void) = slv_me;
    SlvMsg m;
    int s, ok;
    if (!rf || !dm || !dm2) { free(rf); free(dm); free(dm2); CHECK(0, "sealed room: test memory"); return; }
    CHECK(!g_sl_ok || df_after_purge == sl_pool_sweep, "sealed room: pool files are swept after a purge");
    t_sl_open_fakes(1);
    rp_task_alive = t_slb_alive;
    g_sl_test_room = t_sl_room; t_sl_room_val = 1;
    slb_select_fn = t_slb_select; slb_sound_fn = t_slb_sound; t_slb_sounds = 0;
    for (s = 0; s < DF_SLOTS; s++) df_clear_rec(decks + (size_t)s * DF_REC);
    sel[0] = sel[1] = sel[2] = -1;
    g_df_test_decks = decks;
    /* the room screen, idle (state 8, settled, not seated, nothing running) */
    *(int32_t *)(rf + 0x118) = 8; *(int32_t *)(rf + 0x128) = 5; *(int32_t *)(rf + 0x210) = 3; *(int32_t *)(rf + 0x278) = 1;
    g_slr_req = -1; g_slv_hold = 0;
    g_slv_room = 1; g_slv_rf = rf;
    /* GO happened: the pool is open (sl_new_pool: core test), the deck list opens on the next state-8 frame */
    memset(&g_sl_open_pool, 0, sizeof g_sl_open_pool);
    g_sl_open_pool.id = 41; g_sl_open_pool.n = 35;
    for (s = 0; s < 35; s++) g_sl_open_pool.cards[s] = 3000 + s;
    g_slv_state = SLV_BUILD; g_slb_state = SLB_WAIT; g_slb_pool = 41; g_slb_pack = 60; g_slb_tries = 0; g_slb_dm = NULL;
    ok = slv_room(rf, 1) == 1 && *(int32_t *)(rf + 0x5B00) == 3 && *(int32_t *)(rf + 0x11C) == 15 && rf[0x124] == 1 &&
         g_slb_state == SLB_OPENING;
    CHECK(ok, "sealed room: GO -> the room's own deck list opens (deck panel, fade state 15)");
    sl_room_picker(dm);
    CHECK(g_slb_dm == dm && g_slb_state == SLB_PICKER, "sealed room: the room's deck list is noted");
    g_slb_state = SLB_DONE;
    sl_room_picker(dm2);
    CHECK(g_slb_dm == dm, "sealed room: a deck list opened later by the player is not the build's");
    g_slb_state = SLB_PICKER;
    /* the list's first idle frame: the pack opening, the pool armed for the editor */
    *(int32_t *)(dm + SL_DM_STATE) = 0;
    sl_on_menu_update(dm);
    ok = g_sl_open == SL_OPEN_IDLE && g_slb_state == SLB_PICKER;
    *(int32_t *)(dm + SL_DM_STATE) = 1;
    sl_on_menu_update(dm);
    CHECK(ok && g_sl_open == SL_OPEN_LOADING && g_sl_open_dm == dm && g_slb_state == SLB_EDIT && g_sl_new_pool == 41,
          "sealed room: on the idle list: the pack opening starts, the editor will take the pool");
    g_sl_open = SL_OPEN_IDLE; g_sl_open_dm = NULL; g_sl_open_res = NULL; t_sl_shopres = NULL;   /* (opening tested above) */
    g_sl_new_pool = 0;
    /* back from the nation select / editor without a deck: Create New once more, then the list */
    sl_on_menu_update(dm);
    ok = *(int32_t *)(dm + SL_DM_KIND) == 6 && *(int32_t *)(dm + CF_DM_NEXT) == 10 && dm[CF_DM_CHANGE] == 1 &&
         g_slb_state == SLB_EDIT && g_sl_new_pool == 41;
    sl_on_menu_update(dm);                      /* changing: nothing */
    dm[CF_DM_CHANGE] = 0; *(int32_t *)(dm + CF_DM_NEXT) = 0;
    sl_on_menu_update(dm);
    CHECK(ok && g_slb_state == SLB_LIST && *(int32_t *)(dm + CF_DM_NEXT) == 0,
          "sealed room: no deck saved -> nation select once more, then the list stays (pool armed)");
    /* the deck is saved (slot 3): picked, the list closes as its own decide does */
    df_fake_deck(decks + 3 * DF_REC, 3001, 1, 2);
    *(uint16_t *)(decks + 3 * DF_REC + 0x210 + 2 * 28) = 0x5EA1;
    *(uint16_t *)(decks + 3 * DF_REC + 0x210 + 2 * 29) = 41;
    df_fake_deck(decks + 1 * DF_REC, 3002, 1, 2);                  /* another session's deck */
    *(uint32_t *)(decks + 1 * DF_REC + SL_MARK) = SL_MAGIC | 40;
    sl_on_menu_update(dm);
    CHECK(sel[1] == 3 && *(int32_t *)(dm + CF_DM_NEXT) == 0x16 && dm[CF_DM_CHANGE] == 1 && t_slb_sounds == 1 &&
          g_slb_state == SLB_CLOSING, "sealed room: the saved deck becomes the room deck, the list closes");
    /* the room picker: this session's deck usable, another session's and a plain deck Cannot Use */
    *(int32_t *)(dm2 + 0x14FC8) = 4;
    g_cf_row_list = dm2 + CF_DM_LIST;
    sl_note_fill(info, decks + 1 * DF_REC);
    sl_note_fill(info2, decks + 3 * DF_REC);
    ok = sl_check_info(info, NULL) == 0 && sl_check_info(info2, NULL) == sl_deck_ok(decks + 3 * DF_REC, NULL);
    df_fake_deck(rec, 3003, 1, 2);
    sl_note_fill(info, rec);
    ok = ok && sl_check_info(info, NULL) == 0;
    g_cf_row_list = row0;
    CHECK(ok, "sealed room: the room picker takes only this session's Sneak Preview decks");
    /* back on the room screen (frame 0): done, before the game's table check */
    sl_menu_closed(dm);
    rf[0x124] = 0; *(int32_t *)(rf + 0x118) = 8; *(int32_t *)(rf + 0x128) = 0;
    ok = slv_room(rf, 0) == 0 && g_slb_state == SLB_DONE && g_slv_state == SLV_IDLE && !g_slb_dm;
    CHECK(ok, "sealed room: back in the room with the deck: done, the vote is idle again");
    /* sitting down (selected-deck check): this session's deck by its rules; plain deck, other pool, a vote: no */
    sl_note_fill(info2, decks + 3 * DF_REC);
    ok = sl_check_info(info2, RVA(0x14028c6ee)) == sl_deck_ok(decks + 3 * DF_REC, NULL);
    sl_note_fill(info, rec);
    ok = ok && sl_check_info(info, RVA(0x14028c6ee)) == 0;
    sl_note_fill(info, decks + 1 * DF_REC);
    ok = ok && sl_check_info(info, RVA(0x14028c6ee)) == 0;
    g_slv_state = SLV_PROMPT;
    ok = ok && sl_check_info(info2, RVA(0x14028c6ee)) == 0;
    g_slv_state = SLV_IDLE;
    t_sl_room_val = 0;
    sl_note_fill(info, rec);
    ok = ok && sl_check_info(info, RVA(0x14028c6ee)) == -1;
    t_sl_room_val = 1;
    CHECK(ok, "sealed room: sitting down takes this session's deck only, nothing during a vote; other rooms: the game's");
    /* the list closed without a deck: BUILD MY DECK opens it again */
    sel[1] = -1;
    df_clear_rec(decks + 3 * DF_REC);
    g_slv_state = SLV_BUILD; g_slb_state = SLB_CLOSING;
    slv_room(rf, 0);
    ok = g_slb_state == SLB_RETRY && g_slv_state == SLV_IDLE;
    *(int32_t *)(rf + 0x128) = 5;
    g_slr_req = SLR_REQ_BUILD;
    slv_room(rf, 1);
    if (g_slb_state == SLB_WAIT) { g_slv_hold = 0; slv_room(rf, 1); }   /* a key was down while testing */
    CHECK(ok && g_slb_state == SLB_OPENING && g_slv_state == SLV_BUILD && rf[0x124] == 1,
          "sealed room: no deck -> BUILD MY DECK -> the deck list opens again");
    /* while building, a new START is declined (the build goes on) */
    slv_send = t_slv_send; slv_me = t_slv_me; t_slv_me_val = 1; t_slv_nout = 0;
    memset(&m, 0, sizeof m);
    m.magic = SLV_MAGIC; m.type = SLV_START; m.from = 0; m.session = 0x777; m.len = (uint16_t)(sizeof m - 8);
    slv_on_msg((const uint8_t *)&m, sizeof m);
    CHECK(g_slv_state == SLV_BUILD && t_slv_nout == 1 && t_slv_to[0] == 0 && t_slv_out[0].type == SLV_DECLINE &&
          t_slv_out[0].session == 0x777, "sealed room: a START while building gets Not now, the build goes on");
    slv_send = s0; slv_me = me0;
    memset(g_slv_pend_on, 0, sizeof g_slv_pend_on);
    /* leaving: everything ends; the library not loaded -> the purge waits for its first load */
    df_doom_pred = NULL;
    if (!df_lib_ready && !df_view_on) {
        sl_room_left(rf);
        CHECK(!g_slv_rf && !g_slv_room && g_slb_state == SLB_NONE && !g_slb_pool && g_slv_state == SLV_IDLE &&
              df_doom_pred == sl_is_temp, "sealed room: leaving ends the session and asks for the decks to go");
        df_doom_pred = NULL;
    }
    /* sl_is_temp */
    memset(rec, 0, sizeof rec);
    *(int32_t *)(rec + 0x1D4) = 1;
    ok = !sl_is_temp(rec);
    *(uint32_t *)(rec + SL_MARK) = SL_MAGIC | 5;
    ok = ok && sl_is_temp(rec);
    *(int32_t *)(rec + 0x1D4) = 2;
    ok = ok && !sl_is_temp(rec);
    *(int32_t *)(rec + 0x1D4) = 1; *(uint32_t *)(rec + SL_MARK) = 0;
    *(uint16_t *)(rec + 0x210 + 2 * 28) = 0x5EA1; *(uint16_t *)(rec + 0x210 + 2 * 29) = 6;
    CHECK(ok && sl_is_temp(rec), "sealed room: temporary = a Standard deck with the mark (+0x1FC or the codes)");
    /* the pool sweep, in a scratch folder */
    {
        char tmp[MAX_PATH], dir0[MAX_PATH], path[MAX_PATH], other[2][MAX_PATH];
        SlPool q;
        int n0 = df_lib.n, i;
        uint32_t np0 = g_sl_new_pool;
        ULONGLONG at0 = g_sl_new_pool_at;
        HANDLE h;
        strcpy_s(dir0, MAX_PATH, g_sl_dir);
        GetTempPathA(MAX_PATH, tmp);
        sprintf_s(g_sl_dir, MAX_PATH, "%svgdd2_sealed_sweep_%lu\\", tmp, GetCurrentProcessId());
        CreateDirectoryA(g_sl_dir, NULL);
        for (i = 1; i <= 4; i++) {
            memset(&q, 0, sizeof q);
            q.id = (uint32_t)i; q.n = 1; q.cards[0] = 3000;
            sl_pool_save(&q);
        }
        sprintf_s(other[0], MAX_PATH, "%spool_00002.bin.tmp", g_sl_dir);
        sprintf_s(other[1], MAX_PATH, "%spool_x.bin", g_sl_dir);
        for (i = 0; i < 2; i++) {
            h = CreateFileA(other[i], GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
            if (h != INVALID_HANDLE_VALUE) CloseHandle(h);
        }
        for (s = 0; s < DF_SLOTS; s++) df_clear_rec(decks + (size_t)s * DF_REC);
        df_lib.n = 0;
        df_fake_deck(rec, 3100, 1, 1);
        *(uint32_t *)(rec + SL_MARK) = SL_MAGIC | 2;
        ok = df_lib_add(&df_lib, 0, rec) != 0;
        g_sl_new_pool = 3; g_sl_new_pool_at = GetTickCount64();
        g_slb_state = SLB_DONE; g_slb_pool = 4;
        sl_pool_sweep();
#define T_SL_HAS(id) (sl_pool_path(path, id), GetFileAttributesA(path) != INVALID_FILE_ATTRIBUTES)
        ok = ok && !T_SL_HAS(1) && T_SL_HAS(2) && T_SL_HAS(3) && T_SL_HAS(4);
        g_sl_new_pool_at = GetTickCount64() - SL_POOL_MS - 1;
        g_slb_state = SLB_NONE; g_slb_pool = 0;
        sl_pool_sweep();
        ok = ok && !T_SL_HAS(3) && !T_SL_HAS(4) && T_SL_HAS(2) && g_sl_new_pool == 0 &&
             GetFileAttributesA(other[0]) != INVALID_FILE_ATTRIBUTES && GetFileAttributesA(other[1]) != INVALID_FILE_ATTRIBUTES;
#undef T_SL_HAS
        CHECK(ok, "sealed room: the sweep deletes pools no deck / editor / build / recent pick uses, nothing else");
        for (i = 1; i <= 4; i++) { sl_pool_path(path, (uint32_t)i); DeleteFileA(path); }
        DeleteFileA(other[0]); DeleteFileA(other[1]);
        RemoveDirectoryA(g_sl_dir);
        strcpy_s(g_sl_dir, MAX_PATH, dir0);
        df_lib.n = n0;
        g_sl_new_pool = np0; g_sl_new_pool_at = at0;
    }
    /* restore */
    slv_reset(NULL);
    g_slv_rf = NULL; g_slv_room = 0; g_slv_idle = 0; g_slv_hold = 0; g_slr_req = -1;
    g_slb_state = SLB_NONE; g_slb_pool = 0; g_slb_dm = NULL; g_slb_tries = 0;
    memset(g_sl_notes, 0, sizeof g_sl_notes);
    t_sl_open_fakes(0);
    rp_task_alive = al0;
    g_sl_test_room = room0;
    slb_select_fn = sel0; slb_sound_fn = snd0;
    g_df_test_decks = decks0;
    free(rf); free(dm); free(dm2);
}

/* ---- self test: the problem texts (v10.6.72) ---------------------------------------------------------------- */
static void self_test_sealed_texts(void)
{
    uint8_t *ed = (uint8_t *)calloc(1, 0xD400), frame[0x100];
    uint8_t *edit0 = g_sl_edit;
    int16_t code;
    Regs r;
    const wchar_t *t;
    static const wchar_t en[] = L"The deck has too many triggers.", jp[] = L"\xE074\x30C8\x30EA\x30AC\x30FC";
    int ok;
    if (!ed) { CHECK(0, "sealed texts: test memory"); return; }
    *(int32_t *)(ed + SL_ED_S_MAIN) = 24; *(int32_t *)(ed + SL_ED_S_RIDE) = 3; *(int32_t *)(ed + SL_ED_S_TRIG) = 11;
    *(int32_t *)(ed + SL_ED_S_HEAL) = 3; *(int32_t *)(ed + SL_ED_S_OVER) = 2; *(int32_t *)(ed + SL_ED_S_SENT) = 5;
    g_sl_edit = ed;
    memset(&r, 0, sizeof r);
    r.rdi = (uint64_t)ed; r.r12 = (uint64_t)&code; r.rbp = (uint64_t)frame;
#define T_SL_TEXT(c, orig) (code = (int16_t)(c), *(const wchar_t **)(frame + 0x77) = (orig), sl_err_text_cb(&r), \
                            *(const wchar_t **)(frame + 0x77))
    t = T_SL_TEXT(8, en);
    ok = t != en && wcsstr(t, L"11") && wcsstr(t, L"at most 9");
    t = T_SL_TEXT(9, en); ok = ok && wcsstr(t, L"Heal triggers: 3") && wcsstr(t, L"at most 2");
    t = T_SL_TEXT(13, en); ok = ok && wcsstr(t, L"Over triggers: 2") && wcsstr(t, L"at most 1");
    t = T_SL_TEXT(0, en); ok = ok && wcsstr(t, L"24 of 26");
    t = T_SL_TEXT(2, en); ok = ok && wcsstr(t, L"3 of 4");
    t = T_SL_TEXT(5, en); ok = ok && wcsstr(t, L"Sentinels: 5");
    t = T_SL_TEXT(16, en); ok = ok && wcsstr(t, L"grade 2 card");
    CHECK(ok, "sealed texts: the problem list says the Sneak Preview limit and the count (triggers 11 / 9 ...)");
    ok = T_SL_TEXT(7, en) == en && T_SL_TEXT(25, en) == en && T_SL_TEXT(8, jp) == jp;
    g_sl_edit = NULL;
    ok = ok && T_SL_TEXT(8, en) == en;
#undef T_SL_TEXT
    CHECK(ok, "sealed texts: other codes, other languages and plain editors keep the game's text");
    g_sl_edit = edit0;
    free(ed);
}

static void self_test_sealed(void)
{
    self_test_sealed_core();
    self_test_sealed_hooks();
    self_test_sealed_vote();
    self_test_sealed_room();
    self_test_sealed_texts();
}
