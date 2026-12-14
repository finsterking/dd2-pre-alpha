/* ---- ours 2026-11-25: Energy Generator + Tokens tabs on CHANGE ACCESSORIES (egalt.c), slice A ------------------------
 * #included from vgdd2_engine.c after buddyfight.c (uses sealed.c's token table readers sl_tok_res / sl_tok_tabcount /
 * sl_tabrow_orig / sl_tok_named / sl_tok_slot, skins.c's g_acc_list_base, mid_hook, RVA,
 * GUARDED, CHECK, elog).
 *
 * User 2026-11-25: the DD2 Super mod lets the player pick their own Energy Generator and token art on CHANGE ACCESSORIES;
 * we want the same, two tabs like theirs, and "not all decks have tokens: it should only show up if a deck uses tokens"
 * (the Energy Generator tab the same way: only decks that get one). Research: notes/tools_ports/egalt_accessories_20261125.md.
 *
 * The screen (menu::AccessoryCustom, vtable 0x140833290, 0x8FB8 bytes) keeps 8 category lists of 0x28 bytes at +0x4390
 * (+0x0C count, +0x18 records of 12 bytes); +0x44D0 is the next member, so a 9th / 10th list does not fit there.
 * +0x4380 = the deck record's regulation (+0x1D4 copied at 0x14036e05c): 1 Standard, 2 Premium / Vintage. Tab k -> list
 * k + (k >= 2 && regulation == 2) (Premium has no Sub Sleeves: no ride deck); tab count = 7 + (regulation == 1). (Slice A as
 * first built read it the other way round and would have put the Energy Generator tab on Premium decks; fixed with slice B
 * before the user opened the screen.) Every site below is one the Super mod patches too (same 1.7.2 code, byte by byte).
 *
 * Slice A:
 *   - the screen object grows to 0x9160 (alloc 0x140373cee, sized delete 0x14036f039), the list array moves to +0x8FD0
 *     (52 disp32 sites, incl. the vector ctor / dtor bases) and holds 10 lists (ctor / dtor count 0x14036df77 /
 *     0x14036eec5, lazy list creation 0x1401c7d60, builder loop 0x1401c7f97);
 *   - lists 8 and 9 are the extra tabs of THIS deck, in order: Energy Generator (Standard deck whose nation row has no
 *     ride-deck crest) then Tokens (some card of the deck names a token of row 0 or its nation's row in an ability row);
 *   - tab count 0x1401c94c8 = 7 + (format == 1) + extras; 9 or 10 tabs squeeze the rows into the 8-row area (mouse row
 *     height 0x1401c9526, draw step 0x1401cd881); labels 8 / 9 from the label call 0x1401cda5e.
 * Slice B (the Super mod's way, in our own code): the 8 switches on the list index (cmp reg,7; ja) jump (rel32, near page)
 * to mid hooks that send lists 8 / 9 to:
 *   build 0x1401c7ea7   sort key = the record's index (the game's default 0 would let qsort shuffle them)
 *   count 0x1401c8463   the item count (lists are made at count(8), before the tab setup runs)
 *   owned 0x1401c8f74   every item can be picked
 *   select 0x1401c9967  the pick is stored (vgdd2_accessory_art.txt next to the game, per deck: NOT in the save, which the
 *                       DD2 Super mod install shares), no "deck changed" flag
 *   grid / detail       the Key Card case bodies (0x1401cac06 / 0x1401cc017): they draw a card face; the two places where
 *                       they turn a record into a card through the deck's card table (0x1401cae16 / 0x1401cc0ec) give our id
 *   preview 0x1401cb5d2 the item under the cursor, else the deck's pick
 *   frame 0x1401cd3f7   check mark = the deck's pick (default: the base printing, normal)
 * Items: Energy Generator = every card with 511's (Japanese) name, normal + foil (id bit 31); Tokens = every printing of
 * each token the deck uses, one pick per token. Slice C draws the picks in fights.
 * Install is all or nothing: every site is compared first; the tabs come last and only if everything else is in. */

#define EG_OLD_SIZE     0x8FB8
#ifndef BF_RIDE_DECK
#define BF_RIDE_DECK    16   /* token entry position: the ride deck */
#endif
#define EG_OLD_BASE     0x4390
#define EG_NEW_BASE     0x8FD0
#define EG_NLISTS       10
#define EG_NEW_SIZE     (EG_NEW_BASE + EG_NLISTS * 0x28)          /* 0x9160 */
#define EG_FMT          0x4380                                    /* screen: 1 Standard, 2 Premium (record +0x1D4) */
#define EG_KIND         0x8fa8                                    /* screen: the tab on screen */
#define EG_FOCUS        0x8658                                    /* screen: 1 = the cursor is on the items */
#define EG_CARDS        0x4028                                    /* screen: the deck's card table, 12-byte rows */
#define EG_FOIL         0x80000000u
#define EG_IMAX         256                                       /* items per list */
#define EG_PMAX         24                                        /* printings of one card */
#define EG_DECKS        512                                       /* decks with picks */
#define EG_TPICK        16                                        /* token picks per deck */
#define EG_FILE         "vgdd2_accessory_art.txt"
#define EG_DECK         0x4130                                    /* screen: the deck's save record */
#define EG_EG_ID        511                                       /* DZ-SD01/005 Energy Generator */
#define EG_TOKMAX       32

enum { EG_K_NONE = 0, EG_K_EG = 1, EG_K_TOK = 2 };

typedef const wchar_t *(*EgTextFn)(uint32_t table, uint32_t sec, int32_t idx);    /* 0x140280070 */
typedef int (*EgDetectFn)(const uint8_t *deck, int fmt, uint32_t *tok, int *ntok);

static const struct { uint64_t va; uint32_t old; } eg_reloc[] = {
    {0x1401c7d5cull, 0x4390}, {0x1401c7d7eull, 0x4390}, {0x1401c7d86ull, 0x439c}, {0x1401c7d92ull, 0x43a8},
    {0x1401c82ffull, 0x439c}, {0x1401c8375ull, 0x439c}, {0x1401c9640ull, 0x439c}, {0x1401c9891ull, 0x439c},
    {0x1401c98ccull, 0x439c}, {0x1401c98edull, 0x43a8}, {0x1401c9920ull, 0x43a8}, {0x1401c998aull, 0x43a8},
    {0x1401c99aeull, 0x43a8}, {0x1401c99e2ull, 0x43a8}, {0x1401c9a06ull, 0x43a8}, {0x1401c9a3aull, 0x43a8},
    {0x1401c9a5eull, 0x43a8}, {0x1401c9a82ull, 0x43a8}, {0x1401c9aa6ull, 0x43a8}, {0x1401c9af7ull, 0x43a8},
    {0x1401c9b7full, 0x439c}, {0x1401c9ba1ull, 0x43a8}, {0x1401c9f86ull, 0x439c}, {0x1401ca19bull, 0x43a8},
    {0x1401ca410ull, 0x43a8}, {0x1401ca623ull, 0x43a8}, {0x1401ca9a8ull, 0x43a8}, {0x1401caac8ull, 0x43a8},
    {0x1401cabe8ull, 0x43a8}, {0x1401cae0aull, 0x43a8}, {0x1401caf7aull, 0x43a8}, {0x1401cb2bdull, 0x439c},
    {0x1401cb5bfull, 0x439c}, {0x1401cb604ull, 0x43a8}, {0x1401cb649ull, 0x43a8}, {0x1401cb6b2ull, 0x43a8},
    {0x1401cb6f7ull, 0x43a8}, {0x1401cb73cull, 0x43a8}, {0x1401cb781ull, 0x43a8}, {0x1401cb7d9ull, 0x43a8},
    {0x1401cbb26ull, 0x439c}, {0x1401cbc04ull, 0x43a8}, {0x1401cbcf1ull, 0x43a8}, {0x1401cbe72ull, 0x43a8},
    {0x1401cbf38ull, 0x43a8}, {0x1401cbffeull, 0x43a8}, {0x1401cc0e5ull, 0x43a8}, {0x1401cc179ull, 0x43a8},
    {0x1401cc1dbull, 0x43a8}, {0x1401cc225ull, 0x43a8}, {0x14036df5bull, 0x4390}, {0x14036eeb5ull, 0x4390},
};

/* other sites: va, bytes the game has there, offset of the byte / dword we change */
static const uint8_t eg_b_alloc[]  = {0xBA, 0xB8, 0x8F, 0x00, 0x00};                          /* mov edx, 0x8fb8 */
static const uint8_t eg_b_vec8[]   = {0x41, 0xB8, 0x08, 0x00, 0x00, 0x00};                    /* mov r8d, 8 */
static const uint8_t eg_b_ncat[]   = {0x41, 0x83, 0xBF, 0x88, 0x43, 0x00, 0x00, 0x08};        /* cmp [r15+0x4388], 8 */
static const uint8_t eg_b_catloop[] = {0x83, 0xFE, 0x08};                                     /* cmp esi, 8 */
static const uint8_t eg_b_tabs[]   = {0xC7, 0x44, 0x24, 0x28, 0x08, 0x00, 0x00, 0x00,         /* mov [rsp+0x28], 8 */
                                      0x33, 0xC0,                                             /* xor eax, eax */
                                      0x41, 0x83, 0xBC, 0x24, 0x80, 0x43, 0x00, 0x00, 0x01,   /* cmp [r12+0x4380], 1 */
                                      0x0F, 0x94, 0xC0, 0x83, 0xC0, 0x07,                     /* sete al; add eax, 7 */
                                      0x89, 0x44, 0x24, 0x20};                                /* mov [rsp+0x20], eax */
static const uint8_t eg_b_mouse[]  = {0x89, 0x4C, 0x24, 0x70, 0x48, 0x8D, 0x54, 0x24, 0x20};  /* mov [rsp+0x70],ecx; lea rdx,[rsp+0x20] */
static const uint8_t eg_b_step[]   = {0x0F, 0xBF, 0x40, 0x0E, 0x41, 0x0F, 0xAF, 0xC7};        /* movsx eax,[rax+0xe]; imul eax,r15d */
static const uint8_t eg_b_label[]  = {0xE8, 0x0D, 0x26, 0x0B, 0x00};                          /* call 0x140280070 */

#define EG_SITE_ALLOC   0x140373ceeull
#define EG_SITE_DELETE  0x14036f039ull
#define EG_SITE_CTOR    0x14036df77ull
#define EG_SITE_DTOR    0x14036eec5ull
#define EG_SITE_NCAT    0x1401c7d60ull
#define EG_SITE_CATLOOP 0x1401c7f97ull
#define EG_SITE_TABS    0x1401c94c8ull
#define EG_SITE_MOUSE   0x1401c9526ull
#define EG_SITE_STEP    0x1401cd881ull
#define EG_SITE_LABEL   0x1401cda5eull
#define EG_TEXT_FN      0x140280070ull

static int g_eg_moved, g_eg_tabs_on, g_eg_strip_on;
static uint8_t *g_eg_near;                  /* a page within rel32 of the exe: hook entries + the label jump */
static size_t g_eg_near_used;
static EgTextFn eg_text_orig;

/* the screen being shown: which content lists 8 / 9 hold, and how many tabs it has */
static const uint8_t *g_eg_obj;
static int g_eg_kind[2], g_eg_ntabs;
static uint32_t g_eg_tok[EG_TOKMAX];
static int g_eg_ntok;
static int g_eg_logs;

/* ---- what this deck gets ---------------------------------------------------------------------------------------------- */

/* the deck record's tokens: entries of token table rows 0 and the deck's nation that some card of the deck names (sealed.c's
 * ability row scan); the Energy Generator and ride-deck crests are not tokens here. Sets *crest when the nation's own row
 * holds a ride-deck crest (Buddyfight: no Energy Generator). Returns the token count, -1 when the table cannot be read. */
static int eg_deck_tokens(const uint8_t *d, uint32_t *out, int max, int *crest)
{
    static SlTokEnt tab[SL_TOK_MAX];
    static uint8_t need[SL_TOK_MAX], named[SL_TOK_MAX];
    uint32_t ids[SL_TOK_DECK + 1];
    int own = *(const int32_t *)(d + 0x150), nrows, i, k, n = 0, nids = 0, nout = 0;
    void *res = sl_tok_res ? sl_tok_res() : NULL;
    *crest = 0;
    nrows = res && sl_tok_tabcount && sl_tabrow_orig ? sl_tok_tabcount(res, 2) : 0;
    if (nrows <= 0) return -1;
    if (nrows > SL_TOK_TROWS) nrows = SL_TOK_TROWS;
    for (i = 0; i < nrows; i++) {
        const uint8_t *p = sl_tabrow_orig(res, 2, i);
        int nation;
        if (!p) continue;
        nation = *(const int32_t *)p;
        if (nation != 0 && nation != own) continue;
        for (k = 0; k < SL_TOK_TENTS; k++) {
            const SlTokEnt *e = (const SlTokEnt *)(p + 4 + 16 * k);
            if (!e->id) break;
            if (e->pos == BF_RIDE_DECK) { if (nation == own && own != 0) *crest = 1; continue; }
            if ((e->id & 0x7FFFFFFFu) == EG_EG_ID || n >= SL_TOK_MAX) continue;
            tab[n] = *e;
            need[n] = named[n] = 0;
            n++;
        }
    }
    for (i = 0; i < SL_TOK_DECK + 1; i++) {
        uint32_t id = sl_tok_slot(d, i);
        if (!id) continue;
        for (k = 0; k < nids && ids[k] != id; k++) {}
        if (k == nids) ids[nids++] = id;
    }
    if (n && nids) sl_tok_named(res, ids, nids, tab, n, need, named);
    for (i = 0; i < n && nout < max; i++) {
        if (!need[i]) continue;
        for (k = 0; k < nout && out[k] != tab[i].id; k++) {}
        if (k == nout) out[nout++] = tab[i].id;
    }
    return nout;
}

/* ---- tokens from card texts (the menu's way) ---------------------------------------------------------------------------
 * The token table and the ability tables are fight data: outside a fight the row counter 0x140154170 answers 0 (its "loaded"
 * byte +0x5C8 is clear), so on CHANGE ACCESSORIES the ability row scan finds nothing (user 2026-11-25: no Tokens tab for a
 * Stoicheia deck that makes tokens). Card data is always there: token cards are master type 3 (+0x3C), and a card that makes
 * a token names it in its Japanese text (card info +0x60, 8 paragraphs) as 「name」, "name" + トークン or "name" + のトークン
 * (the official wording, e.g. プラントのトークン). The token table also holds token units (type 23, Chronojet Dragon), markers
 * (28, Dragontree / Bomb) and token set orders (31): all four types are candidates. */
typedef int (*EgTypeFn)(uint32_t id);                       /* card master type (3 = token), -1 = unknown card */
typedef const wchar_t *(*EgParaFn)(uint32_t id, int p);     /* Japanese text paragraph p (0..7) */
static int eg_type(uint32_t id) { const uint8_t *m = sl_master(id); return m ? m[SL_M_TYPE] : -1; }
static const wchar_t *eg_para(uint32_t id, int p)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint8_t *info;
    if (!data || !card_known || !card_info || !card_known(data, id) || !(info = card_info(data, id))) return NULL;
    return *(const wchar_t **)(info + 0x60 + 8 * (size_t)p);
}
static EgTypeFn eg_type_fn = eg_type;   /* the self test swaps them */
static EgParaFn eg_para_fn = eg_para;
static const wchar_t *eg_name(uint32_t id);
typedef const wchar_t *(*EgNameFn)(uint32_t id);
static EgNameFn eg_name_fn = eg_name;

#define EG_TOKC 512
static struct { uint32_t id; wchar_t nm[40]; } g_eg_tokc[EG_TOKC];   /* every token card once per name (lowest id) */
static int g_eg_ntokc = -1;

static void eg_token_names(void)
{
    uint32_t id;
    int k;
    g_eg_ntokc = 0;
    for (id = 1; id < 0x8000 && g_eg_ntokc < EG_TOKC; id++) {
        const wchar_t *nm;
        size_t len;
        int ty = eg_type_fn(id);
        if ((ty != 3 && ty != 23 && ty != 28 && ty != 31) || (nm = eg_name_fn(id)) == NULL || (len = wcslen(nm)) < 1 || len >= 40) continue;
        for (k = 0; k < g_eg_ntokc && wcscmp(g_eg_tokc[k].nm, nm) != 0; k++) {}
        if (k < g_eg_ntokc) continue;
        g_eg_tokc[g_eg_ntokc].id = id;
        memcpy(g_eg_tokc[g_eg_ntokc].nm, nm, (len + 1) * sizeof(wchar_t));
        g_eg_ntokc++;
    }
}

/* text t names token nm: 「nm」 or nm + トークン (or the name itself says トークン) */
/* The game's texts carry line-wrap marks (0xE001) inside words: "プ\xE001ラント・トークン" (DZ-BT03/082, read from the JP
 * text table 2026-11-25); they are dropped before matching (deckname.c skips them the same way). Accepted: 「name」, name +
 * トークン, name + の / ・ + トークン. */
static int eg_names_token(const wchar_t *raw, const wchar_t *nm)
{
    static const wchar_t tok[] = L"\x30C8\x30FC\x30AF\x30F3";    /* トークン */
    wchar_t t[1024];
    size_t len = wcslen(nm), n = 0;
    const wchar_t *p;
    if (!raw) return 0;
    for (; *raw && n + 1 < sizeof t / sizeof t[0]; raw++)
        if (*raw != 0xE001) t[n++] = *raw;
    t[n] = 0;
    for (p = wcsstr(t, nm); p; p = wcsstr(p + 1, nm)) {
        int open = p > t && p[-1] == 0x300C, close = p[len] == 0x300D;
        if ((open && close) || wcsncmp(p + len, tok, 4) == 0 ||
            ((p[len] == 0x306E || p[len] == 0x30FB) && wcsncmp(p + len + 1, tok, 4) == 0) || (len >= 4 && wcsstr(nm, tok))) return 1;
    }
    return 0;
}

static int eg_text_tokens(const uint8_t *d, uint32_t *out, int max)
{
    uint32_t ids[SL_TOK_DECK + 1];
    int i, k, p, nids = 0, n = 0;
    if (g_eg_ntokc < 0) eg_token_names();
    for (i = 0; i < SL_TOK_DECK + 1; i++) {
        uint32_t id = sl_tok_slot(d, i);
        if (!id) continue;
        for (k = 0; k < nids && ids[k] != id; k++) {}
        if (k == nids) ids[nids++] = id;
    }
    for (k = 0; k < g_eg_ntokc && n < max; k++)
        for (i = 0; i < nids; i++) {
            int hit = 0;
            for (p = 0; p < 8 && !hit; p++) hit = eg_names_token(eg_para_fn(ids[i], p), g_eg_tokc[k].nm);
            if (hit) { out[n++] = g_eg_tokc[k].id; break; }
        }
    return n;
}

/* 1 = the deck gets the Energy Generator tab; tok / *ntok = its tokens (0 = no Tokens tab). Card texts always; the fight
 * tables' answer too when they are loaded (union). Cached per deck. */
static uint32_t g_eg_sum;
static int g_eg_sum_ok, g_eg_crest_c, g_eg_ntok_c, g_eg_ms, g_eg_src;
static uint32_t g_eg_tok_c[EG_TOKMAX];
static int eg_detect(const uint8_t *d, int fmt, uint32_t *tok, int *ntok)
{
    uint32_t sum = df_fnv(d, 0x1B0) ^ (uint32_t)*(const int32_t *)(d + 0x1D4) * 0x9E3779B1u;
    if (!g_eg_sum_ok || sum != g_eg_sum) {
        ULONGLONG t0 = GetTickCount64();
        uint32_t txt[EG_TOKMAX];
        int crest = 0, n = eg_deck_tokens(d, g_eg_tok_c, EG_TOKMAX, &crest), m, i, k;
        g_eg_src = n >= 0;                            /* 1: the fight tables were readable */
        if (n < 0) {
            n = 0;
            crest = *(const int32_t *)(d + 0x150) == 19;
            /* shortcut: without the token table, Buddyfight (nation 19) is the ride-deck crest nation; upgrade if another gets one */
        }
        m = eg_text_tokens(d, txt, EG_TOKMAX);
        for (i = 0; i < m && n < EG_TOKMAX; i++) {
            for (k = 0; k < n && g_eg_tok_c[k] != txt[i]; k++) {}
            if (k == n) g_eg_tok_c[n++] = txt[i];
        }
        g_eg_crest_c = crest;
        g_eg_ntok_c = n;
        g_eg_ms = (int)(GetTickCount64() - t0);
        g_eg_sum = sum;
        g_eg_sum_ok = 1;
    }
    memcpy(tok, g_eg_tok_c, sizeof(uint32_t) * (size_t)g_eg_ntok_c);
    *ntok = g_eg_ntok_c;
    return fmt == 1 && !g_eg_crest_c;                /* Standard only */
}
static EgDetectFn eg_detect_fn = eg_detect;   /* the self test swaps it */

/* lists 8 / 9 in order (Energy Generator first), the tab count */
static int eg_layout(int fmt, int has_eg, int has_tok, int kind[2])
{
    int n = 0;
    kind[0] = kind[1] = EG_K_NONE;
    if (has_eg) kind[n++] = EG_K_EG;
    if (has_tok) kind[n++] = EG_K_TOK;
    return 7 + (fmt == 1) + n;
}

/* ---- slice B: items and picks ------------------------------------------------------------------------------------------ */

typedef struct EgItem { uint32_t id, tok; } EgItem;          /* tok: the token's base id, 0 = an Energy Generator item */
typedef struct EgPick { char key[28]; uint32_t eg; int nt; uint32_t tb[EG_TPICK], tp[EG_TPICK]; char sl[64]; } EgPick;   /* sl: csleeve.c's picture */
typedef int (*EgFindFn)(const uint8_t *obj, int32_t id);     /* 0x1401c8510: a card's row in the screen's deck table */

static EgItem g_eg_items[2][EG_IMAX];
static int g_eg_nitems[2];
static EgPick g_eg_picks[EG_DECKS];
static int g_eg_npicks, g_eg_loaded, g_eg_nosave;
static char g_eg_key[28];
static uint32_t g_eg_objsum;
static EgFindFn eg_find;
static struct { uint32_t base; int n; uint32_t ids[EG_PMAX]; } g_eg_pc[16];   /* printings cache */
static int g_eg_npc;

/* a card's Japanese name (the same in every language: printings share it), else its shown name */
static const wchar_t *eg_name(uint32_t id)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint8_t *info;
    const wchar_t *n;
    if (!data || !card_known || !card_info || !card_known(data, id) || !(info = card_info(data, id))) return NULL;
    n = *(const wchar_t **)(info + 0x40);
    if (!n || !*n) n = *(const wchar_t **)(info + 0xA0);
    return n;
}

/* base first, then every other card with its name (ids below 0x8000), cached */
static int eg_printings(uint32_t base, uint32_t *out, int max)
{
    const wchar_t *nm;
    uint32_t id;
    int n = 0, c;
    base &= 0x7FFFFFFFu;
    for (c = 0; c < g_eg_npc; c++)
        if (g_eg_pc[c].base == base) {
            n = g_eg_pc[c].n < max ? g_eg_pc[c].n : max;
            memcpy(out, g_eg_pc[c].ids, sizeof(uint32_t) * (size_t)n);
            return n;
        }
    out[n++] = base;
    nm = eg_name_fn(base);
    if (nm && *nm)
        for (id = 1; id < 0x8000 && n < max; id++) {
            const wchar_t *m;
            if (id == base) continue;
            m = eg_name_fn(id);
            if (m && wcscmp(m, nm) == 0 && eg_type_fn(id) == eg_type_fn(base)) out[n++] = id;   /* 2026-12-14: same master type only (a token never takes a unit printing of its name: D-PR/1673 vs DZ-BT14/016) */
        }
    c = g_eg_npc < 16 ? g_eg_npc++ : (int)(base % 16);
    g_eg_pc[c].base = base;
    g_eg_pc[c].n = n < EG_PMAX ? n : EG_PMAX;
    memcpy(g_eg_pc[c].ids, out, sizeof(uint32_t) * (size_t)g_eg_pc[c].n);
    return n;
}

static void eg_build_items(void)
{
    uint32_t pr[EG_PMAX];
    int l, i, k, np, n;
    for (l = 0; l < 2; l++) {
        n = 0;
        if (g_eg_kind[l] == EG_K_EG) {
            np = eg_printings(EG_EG_ID, pr, EG_PMAX);
            for (i = 0; i < np && n + 2 <= EG_IMAX; i++) {
                g_eg_items[l][n].id = pr[i]; g_eg_items[l][n++].tok = 0;
                g_eg_items[l][n].id = pr[i] | EG_FOIL; g_eg_items[l][n++].tok = 0;
            }
        } else if (g_eg_kind[l] == EG_K_TOK)
            for (k = 0; k < g_eg_ntok; k++) {
                np = eg_printings(g_eg_tok[k], pr, EG_PMAX);
                for (i = 0; i < np && n < EG_IMAX; i++) { g_eg_items[l][n].id = pr[i]; g_eg_items[l][n++].tok = g_eg_tok[k]; }
            }
        g_eg_nitems[l] = n;
    }
}

/* the deck's key: its creation time (record +0x1F0, 12 bytes; deckfilter.c's deck identity), else its name's hash */
static void eg_deck_key(const uint8_t *d, char *out)
{
    int i, z = 1;
    for (i = 0; i < 12; i++) z &= d[0x1F0 + i] == 0;
    if (!z) for (i = 0; i < 12; i++) snprintf(out + 2 * i, 3, "%02X", d[0x1F0 + i]);
    else snprintf(out, 28, "N%08X", df_fnv(d + 0x118, 0x38));
}

static int eg_path(char *path)
{
    char *slash;
    if (!GetModuleFileNameA(NULL, path, MAX_PATH) || (slash = strrchr(path, '\\')) == NULL ||
        (size_t)(slash + 1 - path) + sizeof EG_FILE > MAX_PATH) return 0;
    memcpy(slash + 1, EG_FILE, sizeof EG_FILE);
    return 1;
}

/* one line per deck: KEY eg=ID t=BASE:ID ... */
static void eg_picks_parse(const char *s)
{
    char line[512];
    g_eg_npicks = 0;
    while (*s && g_eg_npicks < EG_DECKS) {
        const char *e = strchr(s, '\n'), *p;
        size_t n = e ? (size_t)(e - s) : strlen(s);
        EgPick *k = &g_eg_picks[g_eg_npicks];
        unsigned a, b;
        if (n >= sizeof line) n = sizeof line - 1;
        memcpy(line, s, n); line[n] = 0;
        s += e ? (size_t)(e - s) + 1 : strlen(s);
        memset(k, 0, sizeof *k);
        if (sscanf(line, "%27s", k->key) != 1 || k->key[0] == '#') continue;
        for (p = strchr(line, ' '); p; p = strchr(p + 1, ' ')) {
            if (sscanf(p + 1, "eg=%u", &a) == 1) k->eg = a;
            else if (sscanf(p + 1, "t=%u:%u", &a, &b) == 2 && k->nt < EG_TPICK) { k->tb[k->nt] = a; k->tp[k->nt++] = b; }
            else if (strncmp(p + 1, "sl=", 3) == 0) {   /* csleeve.c: custom sleeve file (spaces stored as '|') */
                size_t j = 0;
                for (p += 4; *p && *p != ' ' && j + 1 < sizeof k->sl; p++) k->sl[j++] = *p;
                k->sl[j] = 0;
                p--;
            }
        }
        g_eg_npicks++;
    }
}

static size_t eg_picks_format(char *buf, size_t cap)
{
    size_t n = 0;
    int i, j;
    n += (size_t)snprintf(buf + n, cap - n, "# CHANGE ACCESSORIES art picks (engine egalt.c): deck key, eg=Energy Generator, t=token:printing\n");
    for (i = 0; i < g_eg_npicks && n < cap; i++) {
        const EgPick *k = &g_eg_picks[i];
        n += (size_t)snprintf(buf + n, cap - n, "%s eg=%u", k->key, k->eg);
        for (j = 0; j < k->nt && n < cap; j++) n += (size_t)snprintf(buf + n, cap - n, " t=%u:%u", k->tb[j], k->tp[j]);
        if (k->sl[0] && n < cap) n += (size_t)snprintf(buf + n, cap - n, " sl=%s", k->sl);
        if (n < cap) n += (size_t)snprintf(buf + n, cap - n, "\n");
    }
    return n < cap ? n : cap;
}

static void eg_picks_load(void)
{
    static char buf[EG_DECKS * 160];
    char path[MAX_PATH];
    FILE *f;
    size_t n;
    g_eg_loaded = 1;
    if (g_eg_nosave || !eg_path(path) || (f = fopen(path, "rb")) == NULL) return;
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    eg_picks_parse(buf);
    elog("egalt: %d deck(s) with art picks read from %s", g_eg_npicks, EG_FILE);
}

static void eg_picks_save(void)
{
    static char buf[EG_DECKS * 160];
    char path[MAX_PATH], tmp[MAX_PATH + 4];
    FILE *f;
    size_t n;
    if (g_eg_nosave || !eg_path(path)) return;
    n = eg_picks_format(buf, sizeof buf);
    snprintf(tmp, sizeof tmp, "%s.new", path);
    if ((f = fopen(tmp, "wb")) == NULL) { elog("egalt: cannot write %s", tmp); return; }
    if (fwrite(buf, 1, n, f) != n) { fclose(f); elog("egalt: write failed (%s)", tmp); return; }
    fclose(f);
    if (!MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING)) elog("egalt: cannot replace %s (error %lu)", path, GetLastError());
}

static EgPick *eg_pick(const char *key, int make)
{
    int i;
    if (!g_eg_loaded) eg_picks_load();
    for (i = 0; i < g_eg_npicks; i++)
        if (strcmp(g_eg_picks[i].key, key) == 0) return &g_eg_picks[i];
    if (!make || g_eg_npicks >= EG_DECKS) return NULL;
    memset(&g_eg_picks[g_eg_npicks], 0, sizeof g_eg_picks[0]);
    snprintf(g_eg_picks[g_eg_npicks].key, sizeof g_eg_picks[0].key, "%s", key);
    return &g_eg_picks[g_eg_npicks++];
}

/* the printing shown for the Energy Generator (tok 0) or token tok: the pick, else the base printing (normal) */
static uint32_t eg_want(const EgPick *p, uint32_t tok)
{
    int i;
    if (!tok) return p && p->eg ? p->eg : EG_EG_ID;
    for (i = 0; p && i < p->nt; i++)
        if (p->tb[i] == tok) return p->tp[i];
    return tok;
}

static const EgItem *eg_item(int list, int rec)
{
    return list >= 8 && list <= 9 && rec >= 0 && rec < g_eg_nitems[list - 8] ? &g_eg_items[list - 8][rec] : NULL;
}

static int eg_checked(int list, int rec)
{
    const EgItem *it = eg_item(list, rec);
    return it && it->id == eg_want(eg_pick(g_eg_key, 0), it->tok);
}

static void eg_select(int list, int rec)
{
    const EgItem *it = eg_item(list, rec);
    EgPick *p;
    int i;
    if (!it || (p = eg_pick(g_eg_key, 1)) == NULL) return;
    if (!it->tok) p->eg = it->id;
    else {
        for (i = 0; i < p->nt && p->tb[i] != it->tok; i++) {}
        if (i == p->nt) { if (p->nt >= EG_TPICK) return; p->tb[p->nt++] = it->tok; }
        p->tp[i] = it->id;
    }
    eg_picks_save();
    if (g_eg_logs++ < 60)
        elog("egalt: deck %s: %s %u -> printing %u%s", g_eg_key, it->tok ? "token" : "Energy Generator", it->tok ? it->tok : EG_EG_ID,
             it->id & 0x7FFFFFFFu, it->id & EG_FOIL ? " (foil)" : "");
}

/* the screen's deck is (re)read: at count(8) (the list builder, first) and at the tab setup; once per screen + deck */
static int eg_screen_setup(const uint8_t *obj)
{
    int fmt = *(const int32_t *)(obj + EG_FMT), has_eg = 0, ntok = 0;
    uint32_t sum = df_fnv(obj + EG_DECK, 0x1FC) ^ (uint32_t)fmt;
    if (obj == g_eg_obj && sum == g_eg_objsum) return g_eg_ntabs;
    if (fmt == 1 || fmt == 2) has_eg = eg_detect_fn(obj + EG_DECK, fmt, g_eg_tok, &ntok);
    g_eg_ntok = ntok;
    g_eg_obj = obj;
    g_eg_objsum = sum;
    g_eg_ntabs = eg_layout(fmt, has_eg, ntok > 0, g_eg_kind);
    eg_deck_key(obj + EG_DECK, g_eg_key);
    eg_build_items();
    if (g_eg_logs++ < 60)
        elog("egalt: CHANGE ACCESSORIES %s deck %s, nation %d: %d tabs (list 8 %s %d, list 9 %s %d; %d token kind(s) from card texts%s; "
             "%d ms)", fmt == 1 ? "Standard" : "Premium", g_eg_key, *(const int32_t *)(obj + EG_DECK + 0x150), g_eg_ntabs,
             g_eg_kind[0] == EG_K_EG ? "Energy Generator" : g_eg_kind[0] == EG_K_TOK ? "Tokens" : "-", g_eg_nitems[0],
             g_eg_kind[1] == EG_K_TOK ? "Tokens" : "-", g_eg_nitems[1], ntok, g_eg_src ? " + fight tables" : "", g_eg_ms);
    return g_eg_ntabs;
}

static int eg_list_of(const uint8_t *obj)
{
    int k = *(const int32_t *)(obj + EG_KIND);
    return k + (k >= 2 && *(const int32_t *)(obj + EG_FMT) == 2);
}

/* the record value (= item index) of list `list`, row r3 / 3 */
static int eg_record(const uint8_t *obj, int list, int64_t r3)
{
    const int32_t *recs = *(int32_t *const *)(obj + g_acc_list_base + (size_t)list * 0x28 + 0x18);
    return recs ? recs[r3] : -1;
}

/* row pitch when n tabs share the 8-row area */
static int eg_pitch(int h, int n) { return n > 8 ? h * 8 / n : h; }

/* ---- hooks ------------------------------------------------------------------------------------------------------------- */

/* 0x1401c94c8 (r12 = screen): rows [rsp+0x28], count [rsp+0x20] (and eax) */
static void eg_tabs_cb(Regs *r)
{
    const uint8_t *obj = (const uint8_t *)r->r12;
    int n = 7 + (*(const int32_t *)(obj + EG_FMT) == 1);
    GUARDED("egalt tabs", n = eg_screen_setup(obj));
    *(int32_t *)(r->rsp + 0x28) = n > 8 ? n : 8;
    *(int32_t *)(r->rsp + 0x20) = n;
    r->rax = (uint32_t)n;
    r->resume = (uint64_t)RVA(EG_SITE_TABS + sizeof eg_b_tabs);
}

/* 0x1401c9526: mouse row height [rsp+0x70] = ecx (the layout row height) */
static void eg_mouse_cb(Regs *r)
{
    int n = *(const int32_t *)(r->rsp + 0x20);
    *(int32_t *)(r->rsp + 0x70) = eg_pitch((int32_t)r->rcx, n);
    r->rdx = r->rsp + 0x20;
    r->resume = (uint64_t)RVA(EG_SITE_MOUSE + sizeof eg_b_mouse);
}

/* 0x1401cd881 (r13 = screen, r15 = tab row): eax = row height * row */
static void eg_step_cb(Regs *r)
{
    int h = *(const int16_t *)(r->rax + 0xE), n = (const uint8_t *)r->r13 == g_eg_obj ? g_eg_ntabs : 8;
    r->rax = (uint32_t)(eg_pitch(h, n) * (int32_t)r->r15);
    r->resume = (uint64_t)RVA(EG_SITE_STEP + sizeof eg_b_step);
}

/* the label call: text table 0x8A section 0xC = category names 0..7 */
static const wchar_t *eg_text(uint32_t table, uint32_t sec, int32_t idx)
{
    static const wchar_t en_eg[] = L"Energy Generator", en_tok[] = L"Tokens";
    static const wchar_t jp_eg[] = L"\x30A8\x30CA\x30B8\x30FC\x30B8\x30A7\x30CD\x30EC\x30FC\x30BF\x30FC",   /* エナジージェネレーター */
                         jp_tok[] = L"\x30C8\x30FC\x30AF\x30F3";                                          /* トークン */
    if (table == 0x8A && sec == 0xC && (idx == 8 || idx == 9)) {
        const wchar_t *key = eg_text_orig ? eg_text_orig(0x8A, 0xC, 6) : NULL;    /* Key Card: the game's language */
        int jp = 0, k = g_eg_kind[idx - 8];
        for (; key && *key; key++) jp |= *key > 0x7F;
        if (k == EG_K_EG) return jp ? jp_eg : en_eg;
        if (k == EG_K_TOK) return jp ? jp_tok : en_tok;
        return L"";
    }
    return eg_text_orig ? eg_text_orig(table, sec, idx) : L"";
}

/* ---- slice B hooks: the 8 switches (cmp reg,7; ja default) and the 2 record -> card sites -------------------------------- */

static const uint8_t eg_b_sw_esi[] = {0x83, 0xFE, 0x07, 0x0F, 0x87};    /* cmp esi,7; ja rel32 */
static const uint8_t eg_b_sw_edx5[] = {0x83, 0xFA, 0x07, 0x77, 0x77};   /* cmp edx,7; ja +0x77 (count) */
static const uint8_t eg_b_sw_edx[] = {0x83, 0xFA, 0x07, 0x0F, 0x87};
static const uint8_t eg_b_sw_ecx[] = {0x83, 0xF9, 0x07, 0x0F, 0x87};
static const uint8_t eg_b_sw_eax[] = {0x83, 0xF8, 0x07, 0x0F, 0x87};
static const uint8_t eg_b_gridid[] = {0x49, 0x8B, 0xCE, 0xE8, 0xF2, 0xD6, 0xFF, 0xFF, 0x48, 0x63, 0xC8, 0x48, 0x8D, 0x14, 0x49,
                                      0x49, 0x8B, 0x86, 0x28, 0x40, 0x00, 0x00, 0x8B, 0x1C, 0x90};
static const uint8_t eg_b_detailid[] = {0x48, 0x8B, 0xCF, 0xE8, 0x1C, 0xC4, 0xFF, 0xFF, 0x48, 0x63, 0xC8, 0x48, 0x8D, 0x04, 0x49,
                                        0x4C, 0x8B, 0x8F, 0x28, 0x40, 0x00, 0x00, 0x45, 0x8B, 0x0C, 0x81};
static const uint8_t eg_b_find[] = {0x89, 0x54, 0x24, 0x10, 0x48, 0x89, 0x4C, 0x24, 0x08};   /* 0x1401c8510 entry */

/* switch sites: va, cmp+ja length, ja target (the game's default), the first case's code after the ja */
typedef struct EgSw { const char *name; uint64_t va; const uint8_t *b; size_t blen, len; uint64_t dflt; } EgSw;
static const EgSw eg_sw[8] = {
    {"build",   0x1401c7ea7ull, eg_b_sw_esi, 5, 9, 0x1401c7f40ull},
    {"count",   0x1401c8463ull, eg_b_sw_edx5, 5, 5, 0x1401c84dfull},
    {"owned",   0x1401c8f74ull, eg_b_sw_edx, 5, 9, 0x1401c9131ull},
    {"select",  0x1401c9967ull, eg_b_sw_ecx, 5, 9, 0x1401c9b0bull},
    {"grid",    0x1401ca2efull, eg_b_sw_eax, 5, 9, 0x1401caf95ull},
    {"preview", 0x1401cb5d2ull, eg_b_sw_eax, 5, 9, 0x1401cb837ull},
    {"detail",  0x1401cbb3full, eg_b_sw_eax, 5, 9, 0x1401cc201ull},
    {"frame",   0x1401cd3f7ull, eg_b_sw_eax, 5, 9, 0x1401cd4d8ull}};
enum { EG_SW_BUILD, EG_SW_COUNT, EG_SW_OWNED, EG_SW_SELECT, EG_SW_GRID, EG_SW_PREVIEW, EG_SW_DETAIL, EG_SW_FRAME };
#define EG_SITE_GRIDID   0x1401cae16ull
#define EG_SITE_DETAILID 0x1401cc0ecull
#define EG_FIND_FN       0x1401c8510ull
#define EG_KEY_GRID      0x1401cac06ull     /* Key Card case bodies */
#define EG_KEY_DETAIL    0x1401cc017ull

static int cs_sw(Regs *r, int sw);   /* csleeve.c: custom sleeves at the end of Main Sleeves (list 1); 1 = handled */

/* the switch value v: 0..7 -> the game's table (site + len), 8 / 9 -> ours (*ours = 1), else the game's default */
static int eg_sw_route(Regs *r, int sw, uint32_t v)
{
    if (v == 1 && cs_sw(r, sw)) return 0;
    if (v <= 7) { r->resume = (uint64_t)RVA(eg_sw[sw].va + eg_sw[sw].len); return 0; }
    if (v <= 9) return 1;
    r->resume = (uint64_t)RVA(eg_sw[sw].dflt);
    return 0;
}

static void eg_build_cb(Regs *r)     /* r15 screen, esi list, edi item index: sort key ebx = the index (case 7's way) */
{
    if (!eg_sw_route(r, EG_SW_BUILD, (uint32_t)r->rsi)) return;
    r->rbx = (uint32_t)r->rdi;
    r->resume = (uint64_t)RVA(0x1401c7f42ull);
}

static void eg_count_cb(Regs *r)     /* count(rcx screen, edx list) -> r8d, ret at 0x1401c84df */
{
    uint32_t v = (uint32_t)r->rdx;
    if (!eg_sw_route(r, EG_SW_COUNT, v)) return;
    r->r8 = 0;
    GUARDED("egalt count", { if (v == 8) eg_screen_setup((const uint8_t *)r->rcx); r->r8 = (uint32_t)g_eg_nitems[v - 8]; });
    r->resume = (uint64_t)RVA(eg_sw[EG_SW_COUNT].dflt);
}

static void eg_owned_cb(Regs *r)     /* owned(rcx screen, edx list, r8d index) -> al; epilogue 0x1401c8f45 */
{
    uint32_t v = (uint32_t)r->rdx;
    if (!eg_sw_route(r, EG_SW_OWNED, v)) return;
    r->rax = (r->rax & ~0xFFull) | (uint64_t)(r->rcx && (const uint8_t *)r->rcx == g_eg_obj && eg_item((int)v, (int32_t)r->r8) != NULL);
    r->resume = (uint64_t)RVA(0x1401c8f45ull);
}

static void eg_select_cb(Regs *r)    /* rdi screen, ecx list, r14 = row * 3 */
{
    uint32_t v = (uint32_t)r->rcx;
    if (!eg_sw_route(r, EG_SW_SELECT, v)) return;
    GUARDED("egalt select", eg_select((int)v, eg_record((const uint8_t *)r->rdi, (int)v, (int64_t)r->r14)));
    r->resume = (uint64_t)RVA(0x1401c9cd4ull);    /* past the "deck changed" flag: the deck record is untouched */
}

static void eg_grid_cb(Regs *r)
{
    if (eg_sw_route(r, EG_SW_GRID, (uint32_t)r->rax)) r->resume = (uint64_t)RVA(EG_KEY_GRID);
}

static void eg_detail_cb(Regs *r)
{
    if (eg_sw_route(r, EG_SW_DETAIL, (uint32_t)r->rax)) r->resume = (uint64_t)RVA(EG_KEY_DETAIL);
}

static void eg_preview_cb(Regs *r)   /* rbx screen, eax list, edi = the row under the cursor; -> eax card at 0x1401cb7af */
{
    uint32_t v = (uint32_t)r->rax, id = EG_EG_ID;
    const uint8_t *obj = (const uint8_t *)r->rbx;
    if (!eg_sw_route(r, EG_SW_PREVIEW, v)) return;
    GUARDED("egalt preview", {
        const EgItem *it = *(const int32_t *)(obj + EG_FOCUS) ? eg_item((int)v, eg_record(obj, (int)v, (int64_t)(int32_t)r->rdi * 3)) : NULL;
        if (it) id = it->id;
        else id = eg_want(eg_pick(g_eg_key, 0), g_eg_kind[v - 8] == EG_K_TOK && g_eg_ntok ? g_eg_tok[0] : 0);
    });
    r->rax = id;
    r->resume = (uint64_t)RVA(0x1401cb7afull);
}

static void eg_frame_cb(Regs *r)     /* rdi screen, eax list, ebx record value -> sil = checked, at 0x1401cd4d8 */
{
    uint32_t v = (uint32_t)r->rax;
    int on = 0;
    if (!eg_sw_route(r, EG_SW_FRAME, v)) return;
    GUARDED("egalt frame", on = eg_checked((int)v, (int32_t)r->rbx));
    r->rsi = (r->rsi & ~0xFFull) | (uint64_t)(on != 0);
    r->resume = (uint64_t)RVA(eg_sw[EG_SW_FRAME].dflt);
}

/* record value edx -> card: ours for lists 8 / 9, else the game's own lookup in the deck's card table (registers as it leaves them) */
static uint32_t eg_card_of(const uint8_t *obj, int32_t rec, uint64_t *rcx, uint64_t *rlea, uint64_t *rtab)
{
    int list = eg_list_of(obj);
    const EgItem *it = eg_item(list, rec);
    int64_t idx;
    const uint8_t *tab;
    if (list >= 8) return it ? it->id : EG_EG_ID;
    idx = eg_find ? (int64_t)eg_find(obj, rec) : 0;
    tab = *(const uint8_t *const *)(obj + EG_CARDS);
    *rcx = (uint64_t)idx;
    *rlea = (uint64_t)(idx * 3);
    *rtab = (uint64_t)tab;
    return tab ? *(const uint32_t *)(tab + idx * 12) : 0;
}

static void eg_gridid_cb(Regs *r)    /* r14 screen, edx record -> ebx card, at 0x1401cae2f */
{
    uint32_t id = 0;
    GUARDED("egalt grid card", id = eg_card_of((const uint8_t *)r->r14, (int32_t)r->rdx, &r->rcx, &r->rdx, &r->rax));
    r->rbx = id;
    r->resume = (uint64_t)RVA(EG_SITE_GRIDID + sizeof eg_b_gridid);
}

static void eg_detailid_cb(Regs *r)  /* rdi screen, edx record -> r9d card, at 0x1401cc106 */
{
    uint32_t id = 0;
    uint64_t tab = 0;
    GUARDED("egalt detail card", id = eg_card_of((const uint8_t *)r->rdi, (int32_t)r->rdx, &r->rcx, &r->rax, &tab));
    r->r9 = id;
    r->resume = (uint64_t)RVA(EG_SITE_DETAILID + sizeof eg_b_detailid);
}

static const MidCb eg_sw_cb[8] = {eg_build_cb, eg_count_cb, eg_owned_cb, eg_select_cb, eg_grid_cb, eg_preview_cb, eg_detail_cb, eg_frame_cb};

/* ---- SETTING UP row: a 9th slot with the Energy Generator pick (user 2026-11-25 "should it not show what energy gen at
 * the top like everything else shows") ------------------------------------------------------------------------------------
 * The row (draw 0x1401cca60..0x1401cd21a; r13 screen, r12 the slot layout item, r14 the sheet, rsi the draw context,
 * [rbp-0x59] the slot rect, 32 bytes) draws Deck Holder at a fixed place, then 7 slots each one step right
 * (x += layout width, movsx eax,[r12+0xc] at the 7 sites below). With a 9th slot the step is 7/8 of the width, so the 9
 * slots fill the 8-slot row (the Super mod's default step too). At the row's end (0x1401cd212, before the game's
 * 0x14028d370(context)) the slot one step right of Fighter is drawn like the Key Card slot (0x1401ccf38..0x1401cd0bf):
 * frame 8, then the card face in layout part 0x65 of sheet 3 (0x14027ffb0(3)), sized by 0x14006a510. */
static const uint64_t eg_pitch_va[7] = {0x1401ccb00ull, 0x1401ccb79ull, 0x1401ccbe8ull, 0x1401ccd16ull, 0x1401cce27ull,
                                        0x1401ccf38ull, 0x1401cd0bfull};
static const uint8_t eg_b_pitch[] = {0x41, 0x0F, 0xBF, 0x44, 0x24, 0x0C};           /* movsx eax, word [r12+0xc] */
static const uint8_t eg_b_rowend[] = {0x48, 0x8B, 0xCE, 0xE8, 0x56, 0x01, 0x0C, 0x00};   /* mov rcx,rsi; call 0x14028d370 */
#define EG_SITE_ROWEND  0x1401cd212ull

typedef void (*EgFrameFn)(float *rect, void *ctx, void *sheet, int part, int a);      /* 0x140043a20 */
typedef void *(*EgSheetFn)(int which);                                                /* 0x14027ffb0 */
typedef const uint8_t *(*EgPartFn)(void *sheet, int part);                            /* 0x1403b82a0 */
typedef void (*EgSizeFn)(void *g, float *wh, int a);                                  /* 0x14006a510 */
typedef void (*EgCardFn)(void *c);                                                    /* ctor 0x140276700, dtor 0x140003200 */
typedef void (*EgCardSetFn)(void *c, uint32_t id);                                    /* 0x140277b10 */
typedef uint8_t (*EgCardHasFn)(void *c);                                              /* 0x140277990 */
typedef int16_t (*EgCardRarFn)(void *c);                                              /* 0x140276de0 */
typedef void (*EgCardDrawFn)(float *rect, void *ctx, uint32_t id, int a, int b);      /* 0x1402c6880 */
typedef void (*EgEndFn)(void *ctx);                                                   /* 0x14028d370 */

/* the screen shows the 9th slot: a Standard deck with the Energy Generator tab, on the screen being shown */
static int eg_strip9(const uint8_t *obj)
{
    return obj && obj == g_eg_obj && *(const int32_t *)(obj + EG_FMT) == 1 && g_eg_kind[0] == EG_K_EG;
}

/* The row reuses r13 after step 3 (0x1401ccc45 mov r13d, eax) and r14 after Fighter's frame (0x1401cd151): the screen is
 * judged at step 1 (r13 = the screen there) and kept for the rest of the row; step 7 keeps the width and the sheet (r14)
 * for the 9th slot. (The first build judged every step: steps 1-3 shrank, 4-7 did not, no 9th slot; user 2026-11-25.) */
static int g_eg_strip_now, g_eg_strip_w;
static void *g_eg_strip_sheet;
static void eg_pitch_do(Regs *r, int n)   /* -> eax = the step; resume after the movsx (6 bytes) */
{
    int w = *(const int16_t *)(r->r12 + 0xC);
    if (n == 0) g_eg_strip_now = eg_strip9((const uint8_t *)r->r13);
    if (n == 6) { g_eg_strip_w = w; g_eg_strip_sheet = (void *)r->r14; }
    r->rax = (uint32_t)(g_eg_strip_now ? w * 7 / 8 : w);
    r->resume = (uint64_t)RVA(eg_pitch_va[n] + sizeof eg_b_pitch);
}
#define EG_PITCH_CB(n) static void eg_pitch_cb##n(Regs *r) { eg_pitch_do(r, n); }
EG_PITCH_CB(0) EG_PITCH_CB(1) EG_PITCH_CB(2) EG_PITCH_CB(3) EG_PITCH_CB(4) EG_PITCH_CB(5) EG_PITCH_CB(6)
static const MidCb eg_pitch_cb[7] = {eg_pitch_cb0, eg_pitch_cb1, eg_pitch_cb2, eg_pitch_cb3, eg_pitch_cb4, eg_pitch_cb5, eg_pitch_cb6};

static int g_eg_strip_logs;
static void eg_strip_slot(Regs *r)
{
    uint8_t *rbp = (uint8_t *)r->rbp;
    void *ctx = (void *)r->rsi, *sheet;
    const uint8_t *part;
    float rect[8], sub[8], wh[2] = {1.0f, 1.0f};
    __declspec(align(16)) uint8_t card[0x100];
    uint32_t id;
    int w = g_eg_strip_w, extra = 0;
    if (w <= 0 || !g_eg_strip_sheet) return;
    memcpy(rect, rbp - 0x59, sizeof rect);                    /* Fighter's slot */
    rect[0] += (float)(w * 7 / 8);
    ((EgFrameFn)RVA(0x140043a20))(rect, ctx, g_eg_strip_sheet, 8, -1);
    sheet = ((EgSheetFn)RVA(0x14027ffb0))(3);
    part = sheet ? ((EgPartFn)RVA(0x1403b82a0))(sheet, 0x65) : NULL;
    if (!part) return;
    ((EgSizeFn)RVA(0x14006a510))(*(void **)RVA(0x140bfd268), wh, 1);
    if (wh[0] <= 0.0f || wh[1] <= 0.0f) return;
    memcpy(sub, rect, sizeof sub);
    sub[2] = rect[2] * ((float)*(const int16_t *)(part + 0xC) / wh[0]);
    sub[3] = rect[3] * ((float)*(const int16_t *)(part + 0xE) / wh[1]);
    sub[0] += (float)*(const int16_t *)(part + 8);
    sub[1] += (float)*(const int16_t *)(part + 0xA);
    id = eg_want(eg_pick(g_eg_key, 0), 0);
    memset(card, 0, sizeof card);
    ((EgCardFn)RVA(0x140276700))(card);
    ((EgCardSetFn)RVA(0x140277b10))(card, id);
    if (((EgCardHasFn)RVA(0x140277990))(card)) { id &= 0x7FFFFFFFu; extra = ((EgCardRarFn)RVA(0x140276de0))(card); }
    ((EgCardDrawFn)RVA(0x1402c6880))(sub, ctx, id, 0, extra);
    ((EgCardFn)RVA(0x140003200))(card);
    if (!g_eg_strip_logs++)
        elog("egalt: SETTING UP 9th slot drawn (Energy Generator %u, rarity %d) at x %.0f", id, extra, rect[0]);
}

static void eg_rowend_cb(Regs *r)    /* the game's 0x14028d370(context), then the 9th slot; resume after the call */
{
    /* the game's call first: it closes the Fighter portrait's clip (drawn before it, the 9th slot was clipped away: user
       2026-11-25, log "drawn at x 1634", nothing on screen); the Super mod draws its slot after it too */
    ((EgEndFn)RVA(0x14028d370))((void *)r->rsi);
    if (g_eg_strip_now) GUARDED("egalt SETTING UP slot", eg_strip_slot(r));
    g_eg_strip_now = 0;
    r->resume = (uint64_t)RVA(EG_SITE_ROWEND + sizeof eg_b_rowend);
}

/* ---- slice C: the picks in fights (user 2026-11-25 "but it dont change it in the fight") -------------------------------
 * First build (face hooks at the Super mod's 6 view sites, ids untouched) never fired for the crest: the board does not
 * draw faces there. Now the Super mod's own way: the card is MADE as the picked printing. fight_token_rows 0x140137900
 * makes every crest / token card of a fighter from its deck record (2nd argument, [rsp+0x98] in its body); at 0x140137a73
 * the id for card_init 0x140119600 is loaded (mov edx,[r14-8]). For a deck with a pick (key = creation time) edx becomes:
 *   - the Energy Generator pick (foil bit kept): prprint.c gives its printings (13787-13790, 13807, 13890) DZ-SD01/005's
 *     ability; the cut-in's "is it the Energy Generator" test (0x1400e99d7 cmp r8d,0x1FF) counts every printing as 511;
 *   - a token pick, only when that printing's ability rows equal the base's (checked in the fight's ability table, once
 *     per pair and fight): token calls select from the token zone with filter 1, which matches by card NAME (vgsim's
 *     token_print notes; the game's own table already holds several Plant printings), so "call a Plant token" still finds it.
 * Offline fights only (rp_is_online, replay.c): online the other game makes our crest / tokens with the base ids. */
#define EG_SITE_TOKMAKE 0x140137a73ull
#define EG_SITE_CUTIN   0x1400e99d7ull
static const uint8_t eg_b_tokmake[] = {0x41, 0x8B, 0x56, 0xF8, 0x89, 0x44, 0x24, 0x30};   /* mov edx,[r14-8]; mov [rsp+0x30],eax */
static const uint8_t eg_b_cutin[] = {0x41, 0x81, 0xF8, 0xFF, 0x01, 0x00, 0x00};           /* cmp r8d, 0x1FF */
static int g_eg_fight_on, g_eg_swap_logs, g_eg_swap_fight = -1;
typedef int (*EgOnlineFn)(void);
static EgOnlineFn eg_online_fn = rp_is_online;   /* the self test swaps it */
static struct { uint32_t a, b; int same; } g_eg_rs[16];
static int g_eg_nrs;

/* the printing deck d shows for card id (0 = none): its Energy Generator pick, or its pick for that token */
static uint32_t eg_deck_art(const uint8_t *d, uint32_t id)
{
    char key[28];
    const EgPick *p;
    uint32_t want;
    id &= 0x7FFFFFFFu;
    if (!d) return 0;
    eg_deck_key(d, key);
    if ((p = eg_pick(key, 0)) == NULL) return 0;
    want = eg_want(p, id == EG_EG_ID ? 0 : id);
    if (id == EG_EG_ID) return want != EG_EG_ID ? want : 0;
    return (want & 0x7FFFFFFFu) != id ? want : 0;
}

/* the ability rows of cards a and b (rows whose word 0 is the card) are the same, in the same order */
static int eg_rows_same(uint32_t a, uint32_t b)
{
    const uint32_t *ra[8], *rb[8];
    void *res = sl_tok_res ? sl_tok_res() : NULL, *ctl;
    int na = 0, nb = 0, sec, r, i, n;
    if (!res || !sl_tok_ctlcount || !sl_tok_ctlrow) return 0;
    ctl = (uint8_t *)res + 0x308;
    for (sec = 0; sec < SL_TOK_ABSECS; sec++) {
        n = sl_tok_ctlcount(ctl, sec);
        for (r = 0; r < n; r++) {
            const uint32_t *w = (const uint32_t *)sl_tok_ctlrow(ctl, sec, r);
            uint32_t id;
            if (!w) continue;
            id = w[0] & 0x7FFFFFFFu;
            if (id == a) { if (na >= 8) return 0; ra[na++] = w; }
            else if (id == b) { if (nb >= 8) return 0; rb[nb++] = w; }
        }
    }
    if (na != nb) return 0;
    for (i = 0; i < na; i++)
        if (memcmp(ra[i] + 1, rb[i] + 1, SL_TOK_ABROW - 4) != 0) return 0;
    return 1;
}

static int eg_rows_same_c(uint32_t a, uint32_t b)
{
    int i;
    if (g_eg_swap_fight != fw_fight_no) { g_eg_nrs = 0; g_eg_swap_fight = fw_fight_no; g_eg_swap_logs = 0; }
    for (i = 0; i < g_eg_nrs; i++)
        if (g_eg_rs[i].a == a && g_eg_rs[i].b == b) return g_eg_rs[i].same;
    i = g_eg_nrs < 16 ? g_eg_nrs++ : 15;
    g_eg_rs[i].a = a; g_eg_rs[i].b = b; g_eg_rs[i].same = eg_rows_same(a, b);
    return g_eg_rs[i].same;
}

/* the id card_init gets for a crest / token card of deck `deck` */
static uint32_t eg_fight_id(const uint8_t *deck, uint32_t id)
{
    uint32_t art = eg_deck_art(deck, id), base = id & 0x7FFFFFFFu;
    int same;
    if (!art || eg_online_fn()) return id;
    if (base == EG_EG_ID) {
        if (g_eg_swap_logs++ < 6) elog("egalt: fight %d: Energy Generator of deck %p made as printing %u%s", fw_fight_no,
                                       (const void *)deck, art & 0x7FFFFFFFu, art & EG_FOIL ? " (foil)" : "");
        return art;
    }
    same = eg_rows_same_c(base, art & 0x7FFFFFFFu);
    if (g_eg_swap_logs++ < 6)
        elog("egalt: fight %d: token %u of deck %p %s printing %u", fw_fight_no, base, (const void *)deck,
             same ? "made as" : "kept (its ability rows differ from)", art & 0x7FFFFFFFu);
    return same ? art : id;
}

static void eg_tokmake_cb(Regs *r)   /* rbx the new card, [r14-8] its id, [rsp+0x98] the deck record */
{
    uint32_t id = *(const uint32_t *)(r->r14 - 8), out = id;
    GUARDED("egalt fight card", out = eg_fight_id(*(const uint8_t *const *)(r->rsp + 0x98), id));
    r->rdx = out;
    *(uint32_t *)(r->rsp + 0x30) = (uint32_t)r->rax;
    r->resume = (uint64_t)RVA(EG_SITE_TOKMAKE + sizeof eg_b_tokmake);
}

/* the cut-in's Energy Generator test: an Energy Generator printing counts as 511 (the stolen cmp runs after this) */
static void eg_cutin_cb(Regs *r)
{
    uint32_t id = (uint32_t)r->r8, pr[EG_PMAX];
    int n, i;
    if (id == EG_EG_ID || id >= 0x8000) return;
    GUARDED("egalt cut-in", {
        n = eg_printings(EG_EG_ID, pr, EG_PMAX);
        for (i = 1; i < n; i++)
            if (pr[i] == id) { r->r8 = (r->r8 & ~0xFFFFFFFFull) | EG_EG_ID; break; }
    });
}

/* ---- install ----------------------------------------------------------------------------------------------------------- */

/* a page within rel32 of the exe: below it first, then above its image (a low image base must not wrap the search) */
static void *eg_alloc_near(void)
{
    uintptr_t base = (uintptr_t)g_base & ~(uintptr_t)0xFFFF, lo, hi, a;
    const IMAGE_NT_HEADERS *nt = (const IMAGE_NT_HEADERS *)(g_base + ((const IMAGE_DOS_HEADER *)g_base)->e_lfanew);
    void *p;
    lo = base > 0x70010000ull ? base - 0x70000000ull : 0x10000;
    for (a = base - 0x10000; a >= lo && a < base; a -= 0x10000)
        if ((p = VirtualAlloc((void *)a, 0x1000, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE)) != NULL) return p;
    a = (base + nt->OptionalHeader.SizeOfImage + 0xFFFF) & ~(uintptr_t)0xFFFF;
    for (hi = a + 0x70000000ull; a < hi; a += 0x10000)
        if ((p = VirtualAlloc((void *)a, 0x1000, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE)) != NULL) return p;
    return NULL;
}

static int eg_write(uint64_t va, const void *src, size_t len)
{
    uint8_t *p = RVA(va);
    DWORD old;
    if (!VirtualProtect(p, len, PAGE_EXECUTE_READWRITE, &old)) return 0;
    memcpy(p, src, len);
    VirtualProtect(p, len, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, len);
    return 1;
}

static int eg_jmp5(uint64_t va, const uint8_t *target, size_t len, uint8_t op)   /* op 0xE9 jmp / 0xE8 call; rest nop */
{
    uint8_t buf[64];
    int64_t rel = target - (RVA(va) + 5);
    if (rel != (int32_t)rel || len < 5 || len > sizeof buf) return 0;
    buf[0] = op;
    *(int32_t *)(buf + 1) = (int32_t)rel;
    memset(buf + 5, 0x90, len - 5);
    return eg_write(va, buf, len);
}

/* a mid hook on `len` (>= 5) bytes: the site jumps (rel32) to the near page, which holds the stolen bytes + a jump back and
 * gets the engine's normal mid_hook. cb must always set r->resume (the stolen bytes may hold a relative jump). */
static int eg_near_hook(const char *name, uint64_t va, const uint8_t *expect, size_t len, MidCb cb)
{
    uint8_t *site = RVA(va), *p;
    if (!g_eg_near || g_eg_near_used + 64 > 0x1000 || len < 5 || len > 40 || memcmp(site, expect, len) != 0) return 0;
    p = g_eg_near + g_eg_near_used;
    memcpy(p, site, len);
    p[len] = 0xFF; p[len + 1] = 0x25; memset(p + len + 2, 0, 4);          /* jmp [rip+0] -> site + len */
    *(uint64_t *)(p + len + 6) = (uint64_t)(site + len);
    if (!mid_hook(name, p, p, len + 14, cb)) return 0;
    g_eg_near_used += 64;
    return eg_jmp5(va, p, len, 0xE9);
}

static int eg_same(uint64_t va, const uint8_t *b, size_t n) { return memcmp(RVA(va), b, n) == 0; }

static void install_egalt(void)
{
    size_t i;
    int ok = 1, bad = -1;
    uint32_t v;
    uint8_t *lab;
    for (i = 0; i < sizeof eg_reloc / sizeof eg_reloc[0]; i++)
        if (*(const uint32_t *)RVA(eg_reloc[i].va) != eg_reloc[i].old) { ok = 0; if (bad < 0) bad = (int)i; }
    ok = ok && eg_same(EG_SITE_ALLOC, eg_b_alloc, sizeof eg_b_alloc) && eg_same(EG_SITE_DELETE, eg_b_alloc, sizeof eg_b_alloc) &&
         eg_same(EG_SITE_CTOR, eg_b_vec8, sizeof eg_b_vec8) && eg_same(EG_SITE_DTOR, eg_b_vec8, sizeof eg_b_vec8) &&
         eg_same(EG_SITE_NCAT, eg_b_ncat, sizeof eg_b_ncat) && eg_same(EG_SITE_CATLOOP, eg_b_catloop, sizeof eg_b_catloop) &&
         eg_same(EG_SITE_TABS, eg_b_tabs, sizeof eg_b_tabs) && eg_same(EG_SITE_MOUSE, eg_b_mouse, sizeof eg_b_mouse) &&
         eg_same(EG_SITE_STEP, eg_b_step, sizeof eg_b_step) && eg_same(EG_SITE_LABEL, eg_b_label, sizeof eg_b_label) &&
         eg_same(EG_SITE_GRIDID, eg_b_gridid, sizeof eg_b_gridid) && eg_same(EG_SITE_DETAILID, eg_b_detailid, sizeof eg_b_detailid);
    /* 0x1401c8510 is only called (the game's own lookup); Tristen's G test gunits.c detours it (G key cards), which is fine */
    (void)eg_b_find;
    for (i = 0; ok && i < 8; i++) {   /* cmp reg,7 + ja, and the ja goes where the table says */
        const uint8_t *s = RVA(eg_sw[i].va);
        uint64_t tgt = eg_sw[i].len == 5 ? (uint64_t)(s + 5 + (int8_t)s[4]) : (uint64_t)(s + 9 + *(const int32_t *)(s + 5));
        ok = eg_same(eg_sw[i].va, eg_sw[i].b, eg_sw[i].blen) && tgt == (uint64_t)RVA(eg_sw[i].dflt);
    }
    if (!ok) {
        elog("egalt: Energy Generator / Tokens tabs OFF: the game's code is not as expected%s", bad >= 0 ? " (list array sites)" : "");
        return;
    }
    if (!(g_eg_near = (uint8_t *)eg_alloc_near())) { elog("egalt: Energy Generator / Tokens tabs OFF: no memory near the game"); return; }

    /* 1. the move: 10 lists at +0x8fd0 in a 0x9160-byte screen (harmless on its own: lists 8 / 9 stay unused) */
    for (i = 0; i < sizeof eg_reloc / sizeof eg_reloc[0]; i++) {
        v = eg_reloc[i].old - EG_OLD_BASE + EG_NEW_BASE;
        eg_write(eg_reloc[i].va, &v, 4);
    }
    v = EG_NEW_SIZE;
    eg_write(EG_SITE_ALLOC + 1, &v, 4);
    eg_write(EG_SITE_DELETE + 1, &v, 4);
    v = EG_NLISTS;
    eg_write(EG_SITE_CTOR + 2, &v, 4);
    eg_write(EG_SITE_DTOR + 2, &v, 4);
    eg_write(EG_SITE_NCAT + 7, &v, 1);
    eg_write(EG_SITE_CATLOOP + 2, &v, 1);
    g_acc_list_base = EG_NEW_BASE;
    g_eg_moved = 1;

    /* 2. labels, row layout, then the tab count (no extra tab can show without its label and rows) */
    eg_text_orig = (EgTextFn)RVA(EG_TEXT_FN);
    lab = g_eg_near + g_eg_near_used;
    lab[0] = 0xFF; lab[1] = 0x25; memset(lab + 2, 0, 4);
    *(uint64_t *)(lab + 6) = (uint64_t)eg_text;
    g_eg_near_used += 16;
    ok = eg_jmp5(EG_SITE_LABEL, lab, sizeof eg_b_label, 0xE8);
    eg_find = (EgFindFn)RVA(EG_FIND_FN);
    for (i = 0; ok && i < 8; i++) {   /* slice B: the switches (their bytes were compared above) */
        char nm[40];
        snprintf(nm, sizeof nm, "egalt %s switch", eg_sw[i].name);
        ok = eg_near_hook(nm, eg_sw[i].va, RVA(eg_sw[i].va), eg_sw[i].len, eg_sw_cb[i]);
    }
    ok = ok && mid_hook("egalt grid card", RVA(EG_SITE_GRIDID), eg_b_gridid, sizeof eg_b_gridid, eg_gridid_cb);
    ok = ok && mid_hook("egalt detail card", RVA(EG_SITE_DETAILID), eg_b_detailid, sizeof eg_b_detailid, eg_detailid_cb);
    ok = ok && eg_near_hook("egalt tab mouse rows", EG_SITE_MOUSE, eg_b_mouse, sizeof eg_b_mouse, eg_mouse_cb);
    ok = ok && eg_near_hook("egalt tab draw step", EG_SITE_STEP, eg_b_step, sizeof eg_b_step, eg_step_cb);
    ok = ok && mid_hook("egalt tab count", RVA(EG_SITE_TABS), eg_b_tabs, sizeof eg_b_tabs, eg_tabs_cb);
    g_eg_tabs_on = ok;
    if (ok) {   /* SETTING UP 9th slot: its own sites, compared first; without them the tabs still work */
        int s = eg_same(EG_SITE_ROWEND, eg_b_rowend, sizeof eg_b_rowend);
        for (i = 0; s && i < 7; i++) s = eg_same(eg_pitch_va[i], eg_b_pitch, sizeof eg_b_pitch);
        for (i = 0; s && i < 7; i++) {
            char nm[40];
            snprintf(nm, sizeof nm, "egalt SETTING UP step %d", (int)i + 1);
            s = eg_near_hook(nm, eg_pitch_va[i], eg_b_pitch, sizeof eg_b_pitch, eg_pitch_cb[i]);
        }
        s = s && eg_near_hook("egalt SETTING UP row end", EG_SITE_ROWEND, eg_b_rowend, sizeof eg_b_rowend, eg_rowend_cb);
        g_eg_strip_on = s;
        if (!s) elog("egalt: SETTING UP 9th slot OFF (the row's code is not as expected)");
    }
    {   /* slice C: picks in fights; its own sites, compared first */
        int s = eg_same(EG_SITE_TOKMAKE, eg_b_tokmake, sizeof eg_b_tokmake) && eg_same(EG_SITE_CUTIN, eg_b_cutin, sizeof eg_b_cutin);
        s = s && eg_near_hook("egalt fight card made", EG_SITE_TOKMAKE, eg_b_tokmake, sizeof eg_b_tokmake, eg_tokmake_cb);
        s = s && eg_near_hook("egalt Energy Generator cut-in", EG_SITE_CUTIN, eg_b_cutin, sizeof eg_b_cutin, eg_cutin_cb);
        g_eg_fight_on = s;
        elog("egalt (slice C): picks in fights %s", s ? "on (your crest / tokens are made as the picked printings, offline fights)"
                                                      : "OFF (the fight's code is not as expected)");
    }
    elog("egalt (slice B): CHANGE ACCESSORIES lists moved to +0x%X (10 lists, screen 0x%X bytes); Energy Generator / Tokens "
         "tabs %s", EG_NEW_BASE, EG_NEW_SIZE, ok ? "on (shown per deck; picks in " EG_FILE ", not used in fights yet)"
                                                 : "OFF (a tab hook failed)");
}

/* ---- self test --------------------------------------------------------------------------------------------------------- */
static int t_eg_has_eg, t_eg_ntok;
static int t_eg_detect(const uint8_t *d, int fmt, uint32_t *tok, int *ntok)
{
    int i;
    (void)d;
    for (i = 0; i < t_eg_ntok; i++) tok[i] = i == 0 ? 2889 : 100 + i;
    *ntok = t_eg_ntok;
    return fmt == 1 && t_eg_has_eg;
}
static const wchar_t *t_eg_name(uint32_t id)
{
    if (id == 511 || id == 600 || id == 700) return L"EG";
    if (id == 2889 || id == 2890) return L"Plant";
    return NULL;
}

/* slice B on the 10-tab deck set up by self_test_egalt: EG items 511, 511F, 600, 600F, 700, 700F; tokens 2889, 2890, 101 */
static void self_test_egalt_b(uint8_t *obj)
{
    static int32_t recs[2][EG_IMAX * 3];
    static char buf[4096];
    uint8_t d[0x200];
    char key[28];
    Regs r;
    int i, l;
    EgPick *p;
    g_eg_nosave = 1; g_eg_loaded = 1; g_eg_npicks = 0;
    CHECK(g_eg_nitems[0] == 6 && g_eg_items[0][0].id == 511 && g_eg_items[0][1].id == (511 | EG_FOIL) &&
          g_eg_items[0][4].id == 700 && g_eg_items[0][3].tok == 0,
          "egalt B: Energy Generator list = every card with its name, normal + foil");
    CHECK(g_eg_nitems[1] == 3 && g_eg_items[1][0].id == 2889 && g_eg_items[1][1].id == 2890 && g_eg_items[1][1].tok == 2889 &&
          g_eg_items[1][2].id == 101 && g_eg_items[1][2].tok == 101, "egalt B: Tokens list = each token's printings, by token");
    for (l = 0; l < 2; l++) {
        for (i = 0; i < g_eg_nitems[l]; i++) recs[l][i * 3] = i;
        *(int32_t **)(obj + g_acc_list_base + (size_t)(8 + l) * 0x28 + 0x18) = recs[l];
    }
    memset(&r, 0, sizeof r);
    r.rcx = (uint64_t)obj; r.rdx = 8; eg_count_cb(&r);
    CHECK(r.r8 == 6 && r.resume == (uint64_t)RVA(0x1401c84dfull), "egalt B: count(8) = 6, returned at the game's ret");
    r.rdx = 9; eg_count_cb(&r);
    CHECK(r.r8 == 3, "egalt B: count(9) = 3");
    r.rdx = 3; eg_count_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1401c8468ull), "egalt B: count(3) -> the game's jump table");
    r.rdx = 11; r.r8 = 0; eg_count_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1401c84dfull) && r.r8 == 0, "egalt B: count(11) -> the game's default 0");
    r.rdx = 9; r.r8 = 2; r.rax = 0xAB00; eg_owned_cb(&r);
    CHECK(r.rax == 0xAB01 && r.resume == (uint64_t)RVA(0x1401c8f45ull), "egalt B: owned: an item can be picked (al = 1)");
    r.r8 = 3; eg_owned_cb(&r);
    CHECK((r.rax & 0xFF) == 0, "egalt B: owned: past the list's end -> no");
    r.rsi = 8; r.rdi = 4; eg_build_cb(&r);
    CHECK(r.rbx == 4 && r.resume == (uint64_t)RVA(0x1401c7f42ull), "egalt B: build: sort key = the item's index (order kept)");
    r.rsi = 2; eg_build_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1401c7eb0ull), "egalt B: build: Sub Sleeves -> the game's table");
    r.rax = 8; eg_grid_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(EG_KEY_GRID), "egalt B: grid: lists 8 / 9 draw through the Key Card case");
    r.rax = 9; eg_detail_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(EG_KEY_DETAIL), "egalt B: detail: through the Key Card case");
    r.rax = 7; eg_grid_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1401ca2f8ull), "egalt B: grid: Fighter stays the game's");

    r.rdi = (uint64_t)obj; r.rax = 8; r.rsi = 0xFF00; r.rbx = 0; eg_frame_cb(&r);
    CHECK(r.rsi == 0xFF01 && r.resume == (uint64_t)RVA(0x1401cd4d8ull), "egalt B: frame: no pick -> the base printing (normal) is checked");
    r.rbx = 1; eg_frame_cb(&r);
    CHECK((r.rsi & 0xFF) == 0, "egalt B: frame: its foil is not");
    r.rcx = 8; r.r14 = 3 * 3; eg_select_cb(&r);
    p = eg_pick(g_eg_key, 0);
    CHECK(p && p->eg == (600 | EG_FOIL) && r.resume == (uint64_t)RVA(0x1401c9cd4ull), "egalt B: select row 3 -> Energy Generator 600 foil, deck untouched");
    r.rax = 8; r.rbx = 3; eg_frame_cb(&r);
    i = (int)(r.rsi & 0xFF);
    r.rbx = 0; eg_frame_cb(&r);
    CHECK(i == 1 && (r.rsi & 0xFF) == 0, "egalt B: frame: the check mark moved to the pick");
    r.rcx = 9; r.r14 = 1 * 3; eg_select_cb(&r);
    r.rax = 9; r.rbx = 1; eg_frame_cb(&r);
    i = (int)(r.rsi & 0xFF);
    r.rbx = 0; eg_frame_cb(&r);
    l = (int)(r.rsi & 0xFF);
    r.rbx = 2; eg_frame_cb(&r);
    CHECK(i == 1 && l == 0 && (r.rsi & 0xFF) == 1 && p->nt == 1 && p->tb[0] == 2889 && p->tp[0] == 2890,
          "egalt B: a token pick is per token (2889 -> 2890; token 101 keeps its base)");

    *(int32_t *)(obj + EG_KIND) = 8;
    *(int32_t *)(obj + EG_FOCUS) = 0;
    r.rbx = (uint64_t)obj; r.rax = 8; r.rdi = 4; eg_preview_cb(&r);
    CHECK(r.rax == (600 | EG_FOIL) && r.resume == (uint64_t)RVA(0x1401cb7afull), "egalt B: preview off the items: the deck's pick");
    *(int32_t *)(obj + EG_FOCUS) = 1;
    r.rax = 8; eg_preview_cb(&r);
    CHECK(r.rax == 700, "egalt B: preview on the items: the item under the cursor");
    *(int32_t *)(obj + EG_FOCUS) = 0;
    r.rax = 9; eg_preview_cb(&r);
    CHECK(r.rax == 2890, "egalt B: Tokens preview: the first token's pick");

    *(int32_t *)(obj + EG_KIND) = 9;
    r.r14 = (uint64_t)obj; r.rdx = 1; eg_gridid_cb(&r);
    CHECK(r.rbx == 2890 && r.resume == (uint64_t)RVA(EG_SITE_GRIDID + 25), "egalt B: grid card of a Tokens record");
    *(int32_t *)(obj + EG_KIND) = 8;
    r.rdi = (uint64_t)obj; r.rdx = 1; eg_detailid_cb(&r);
    CHECK(r.r9 == (511 | EG_FOIL) && r.resume == (uint64_t)RVA(EG_SITE_DETAILID + 26), "egalt B: detail card of an Energy Generator record");

    i = (int)eg_picks_format(buf, sizeof buf);
    g_eg_npicks = 0;
    eg_picks_parse(buf);
    p = eg_pick(g_eg_key, 0);
    CHECK(i > 0 && g_eg_npicks == 1 && p && p->eg == (600 | EG_FOIL) && p->nt == 1 && p->tp[0] == 2890,
          "egalt B: picks file written and read back the same");
    memset(d, 0, sizeof d);
    d[0x1F0] = 0x07; d[0x1F0 + 11] = 0xEA;
    eg_deck_key(d, key);
    CHECK(strcmp(key, "0700000000000000000000EA") == 0, "egalt B: deck key = its creation time");
    memset(d + 0x1F0, 0, 12);
    eg_deck_key(d, key);
    CHECK(key[0] == 'N' && strlen(key) == 9, "egalt B: no creation time: the name's hash");

    *(int32_t *)(obj + EG_KIND) = 0;
    for (l = 0; l < 2; l++) *(int32_t **)(obj + g_acc_list_base + (size_t)(8 + l) * 0x28 + 0x18) = NULL;
    g_eg_npicks = 0; g_eg_loaded = 0; g_eg_nosave = 0; g_eg_nitems[0] = g_eg_nitems[1] = 0;
}
/* the real token test: rows {nation, {id, count, pos, kind} x 10}; ability rows in section 5 (word 0 = the ability's card) */
static const uint32_t t_eg_tab[3][41] = {
    {0, 6351, 10, 21, 0, 511, 1, 16, 0, 5657, 4, 21, 0},
    {1, 2889, 10, 21, 0, 463, 1, 21, 0},
    {19, 9500, 1, 16, 0, 9501, 5, 21, 0}};
static uint32_t t_eg_ab[3][SL_TOK_ABROW / 4];
static uint8_t t_eg_res[0x400];
static void *t_eg_resfn(void) { return t_eg_res; }
static int t_eg_tabcount(void *res, int table) { return res == t_eg_res && table == 2 ? 3 : 0; }
static const uint8_t *t_eg_tabrow(void *res, int table, int row)
{
    return res == t_eg_res && table == 2 && row >= 0 && row < 3 ? (const uint8_t *)t_eg_tab[row] : NULL;
}
static int t_eg_ctlcount(void *ctl, int sec) { return ctl == t_eg_res + 0x308 && sec == 5 ? 3 : 0; }
static const uint8_t *t_eg_ctlrow(void *ctl, int sec, int row)
{
    return ctl == t_eg_res + 0x308 && sec == 5 && row >= 0 && row < 3 ? (const uint8_t *)t_eg_ab[row] : NULL;
}
static int t_eg_tokens(int nation, uint32_t card, uint32_t *out, int *crest)
{
    static uint8_t d[0x200];
    memset(d, 0, sizeof d);
    *(int32_t *)(d + 0x150) = nation;
    *(uint32_t *)d = card;
    return eg_deck_tokens(d, out, EG_TOKMAX, crest);
}
/* menu token fakes: tokens 2889 / 2890 「プラント」, 9501 "X"; card 9000 says 「プラント」, card 9003 says "X" + トークン */
static int t_eg_type_none(uint32_t id) { (void)id; return -1; }
static int t_eg_type(uint32_t id) { return id == 2889 || id == 2890 || id == 9501 ? 3 : -1; }
static const wchar_t *t_eg_name_jp(uint32_t id)
{
    if (id == 2889 || id == 2890) return L"\x30D7\x30E9\x30F3\x30C8";
    return id == 9501 ? L"X" : NULL;
}
static const wchar_t *t_eg_para(uint32_t id, int p)
{
    if (id == 9000 && p == 0) return L"\x3010\x81EA\x3011\x300C\x30D7\x30E9\x30F3\x30C8\x300D\x306E\x30C8\x30FC\x30AF\x30F3";
    if (id == 9003 && p == 1) return L"X\x30C8\x30FC\x30AF\x30F3\x3092";
    return NULL;
}
static int t_eg_offline(void) { return 0; }
static int t_eg_online(void) { return 1; }
static const wchar_t *t_eg_text_en(uint32_t t, uint32_t s, int32_t i) { (void)t; (void)s; return i == 6 ? L"Key Card" : L"other"; }
static const wchar_t *t_eg_text_jp(uint32_t t, uint32_t s, int32_t i) { (void)t; (void)s; (void)i; return L"\x30AD\x30FC"; }

static void self_test_egalt(void)
{
    size_t i;
    int all = 1, kind[2];
    uint8_t *obj = (uint8_t *)calloc(1, EG_NEW_SIZE);
    uint8_t stack[0x100], lay[0x10];
    Regs r;
    EgDetectFn d0 = eg_detect_fn;
    EgTextFn t0 = eg_text_orig;
    elog("self test: Energy Generator / Tokens tabs on CHANGE ACCESSORIES (egalt.c, slice A)");
    CHECK(g_eg_moved && g_eg_tabs_on, "egalt: installed (list move + tab hooks)");
    for (i = 0; i < sizeof eg_reloc / sizeof eg_reloc[0]; i++)
        all &= *(const uint32_t *)RVA(eg_reloc[i].va) == eg_reloc[i].old - EG_OLD_BASE + EG_NEW_BASE;
    CHECK(all, "egalt: all 52 list array sites point at +0x8fd0 / +0x8fdc / +0x8fe8");
    CHECK(*(const uint32_t *)RVA(EG_SITE_ALLOC + 1) == EG_NEW_SIZE && *(const uint32_t *)RVA(EG_SITE_DELETE + 1) == EG_NEW_SIZE,
          "egalt: screen alloc and its sized delete are 0x9160");
    CHECK(*(const uint32_t *)RVA(EG_SITE_CTOR + 2) == 10 && *(const uint32_t *)RVA(EG_SITE_DTOR + 2) == 10 &&
          RVA(EG_SITE_NCAT)[7] == 10 && RVA(EG_SITE_CATLOOP)[2] == 10, "egalt: 10 lists built, made and filled");
    CHECK(EG_NEW_BASE >= EG_OLD_SIZE && (EG_NEW_BASE & 7) == 0 && g_acc_list_base == EG_NEW_BASE,
          "egalt: the array sits past the old object end, 8-aligned; skins.c reads it there");
    CHECK(RVA(EG_SITE_LABEL)[0] == 0xE8 && RVA(EG_SITE_MOUSE)[0] == 0xE9 && RVA(EG_SITE_STEP)[0] == 0xE9 &&
          RVA(EG_SITE_TABS)[0] == 0xFF, "egalt: label call, mouse rows, draw step and tab count hooked");

    CHECK(eg_layout(1, 1, 1, kind) == 10 && kind[0] == EG_K_EG && kind[1] == EG_K_TOK, "egalt: Standard + EG + tokens = 10 tabs (8 EG, 9 Tokens)");
    CHECK(eg_layout(1, 0, 1, kind) == 9 && kind[0] == EG_K_TOK && kind[1] == EG_K_NONE, "egalt: Standard, tokens only: list 8 = Tokens");
    CHECK(eg_layout(1, 1, 0, kind) == 9 && kind[0] == EG_K_EG, "egalt: Standard, no tokens: 9 tabs");
    CHECK(eg_layout(1, 0, 0, kind) == 8 && eg_layout(2, 0, 0, kind) == 7 && eg_layout(2, 0, 1, kind) == 8,
          "egalt: no extras = the game's 8 (Standard) / 7 (Premium) tabs; Premium + tokens = 8");
    CHECK(eg_pitch(40, 8) == 40 && eg_pitch(40, 9) == 35 && eg_pitch(40, 10) == 32, "egalt: 9 / 10 tabs share the 8-row area");

    if (obj) {
        eg_detect_fn = t_eg_detect;
        eg_name_fn = t_eg_name;
        g_eg_npc = 0;
        *(int32_t *)(obj + EG_FMT) = 1;
        t_eg_has_eg = 1; t_eg_ntok = 3;
        memset(&r, 0, sizeof r); memset(stack, 0, sizeof stack);
        r.r12 = (uint64_t)obj; r.rsp = (uint64_t)stack;
        g_eg_obj = NULL; eg_tabs_cb(&r);
        CHECK(*(int32_t *)(stack + 0x20) == 10 && *(int32_t *)(stack + 0x28) == 10 && r.rax == 10 &&
              r.resume == (uint64_t)RVA(EG_SITE_TABS + 29) && g_eg_obj == obj && g_eg_ntok == 3,
              "egalt: tab count hook: Standard deck with EG + 3 tokens -> 10 tabs, 10 rows");
        t_eg_has_eg = 0; t_eg_ntok = 0;
        g_eg_obj = NULL; eg_tabs_cb(&r);
        CHECK(*(int32_t *)(stack + 0x20) == 8 && *(int32_t *)(stack + 0x28) == 8, "egalt: tab count hook: Standard Buddyfight deck, no tokens -> the game's 8");
        *(int32_t *)(obj + EG_FMT) = 2; t_eg_has_eg = 1;
        g_eg_obj = NULL; eg_tabs_cb(&r);
        CHECK(*(int32_t *)(stack + 0x20) == 7 && g_eg_kind[0] == EG_K_NONE, "egalt: Premium deck never gets the Energy Generator tab");
        *(int32_t *)(obj + EG_FMT) = 1; t_eg_has_eg = 1; t_eg_ntok = 2;
        g_eg_obj = NULL; eg_tabs_cb(&r);
        CHECK(g_eg_ntabs == 10, "egalt: (the deck for the slice B tests: Standard, EG + 2 tokens)");

        *(int32_t *)(stack + 0x20) = 9;
        r.rcx = 40;
        eg_mouse_cb(&r);
        CHECK(*(int32_t *)(stack + 0x70) == 35 && r.rdx == (uint64_t)(stack + 0x20) && r.resume == (uint64_t)RVA(EG_SITE_MOUSE + 9),
              "egalt: mouse rows 40 -> 35 high with 9 tabs");
        memset(lay, 0, sizeof lay); *(int16_t *)(lay + 0xE) = 40;
        r.rax = (uint64_t)lay; r.r13 = (uint64_t)obj; r.r15 = 3;
        eg_step_cb(&r);
        CHECK(r.rax == 96 && r.resume == (uint64_t)RVA(EG_SITE_STEP + 8), "egalt: draw step with 10 tabs: row 3 at 3 * 32");

        self_test_egalt_b(obj);
        r.rax = (uint64_t)lay; r.r13 = 0;
        eg_step_cb(&r);
        CHECK(r.rax == 120, "egalt: draw step on another screen: the game's 3 * 40");

        eg_text_orig = t_eg_text_en;
        CHECK(wcscmp(eg_text(0x8A, 0xC, 8), L"Energy Generator") == 0 && wcscmp(eg_text(0x8A, 0xC, 9), L"Tokens") == 0 &&
              wcscmp(eg_text(0x8A, 0xC, 3), L"other") == 0 && wcscmp(eg_text(0x8B, 0xC, 8), L"other") == 0,
              "egalt: labels 8 / 9 (English), other texts from the game");
        eg_text_orig = t_eg_text_jp;
        CHECK(eg_text(0x8A, 0xC, 9)[0] == 0x30C8, "egalt: Japanese game -> Japanese label");
        g_eg_kind[1] = EG_K_NONE;
        CHECK(eg_text(0x8A, 0xC, 9)[0] == 0, "egalt: an unused list's label is empty");
        g_eg_obj = NULL; g_eg_logs = 0; g_eg_npc = 0;
        free(obj);
    }
    eg_detect_fn = d0; eg_text_orig = t0; eg_name_fn = eg_name;

    {   /* the real "does this deck use tokens" path (sealed.c's table readers on a fake table) */
        SlResFn r0 = sl_tok_res; SlTabCountFn c0 = sl_tok_tabcount; SlCtlCountFn cc0 = sl_tok_ctlcount;
        SlCtlRowFn cr0 = sl_tok_ctlrow; SlTabRowFn tr0 = sl_tabrow_orig;
        uint32_t tok[EG_TOKMAX];
        int crest = 0, n, ntok = 0;
        static uint8_t d[0x200];
        memset(t_eg_ab, 0, sizeof t_eg_ab);
        t_eg_ab[0][0] = 9000; t_eg_ab[0][7] = 2889;                       /* card 9000 names token 2889 (nation 1) */
        t_eg_ab[1][0] = 9001; t_eg_ab[1][3] = 511; t_eg_ab[1][9] = 6351;  /* 9001 names the Energy Generator and 6351 (row 0) */
        t_eg_ab[2][0] = 9002; t_eg_ab[2][5] = 9501;                       /* 9002 names 9501 (nation 19) */
        sl_tok_res = t_eg_resfn; sl_tok_tabcount = t_eg_tabcount; sl_tok_ctlcount = t_eg_ctlcount;
        sl_tok_ctlrow = t_eg_ctlrow; sl_tabrow_orig = t_eg_tabrow;
        eg_type_fn = t_eg_type_none; g_eg_ntokc = -1;                  /* the fight-table path alone first */
        n = t_eg_tokens(1, 9000, tok, &crest);
        CHECK(n == 1 && tok[0] == 2889 && !crest, "egalt: a deck whose card names a token of its nation's row gets that token");
        n = t_eg_tokens(1, 9001, tok, &crest);
        CHECK(n == 1 && tok[0] == 6351, "egalt: row 0 tokens count; the Energy Generator (511, ride deck) is not a token");
        n = t_eg_tokens(1, 1234, tok, &crest);
        CHECK(n == 0, "egalt: a deck whose cards name no token: no Tokens tab");
        n = t_eg_tokens(2, 9000, tok, &crest);
        CHECK(n == 0, "egalt: another nation's token is not this deck's");
        n = t_eg_tokens(19, 9002, tok, &crest);
        CHECK(n == 1 && tok[0] == 9501 && crest, "egalt: Buddyfight nation 19: its token, and a ride-deck crest (no Energy Generator)");
        memset(d, 0, sizeof d);
        *(int32_t *)(d + 0x150) = 19; *(uint32_t *)d = 9002;
        g_eg_sum_ok = 0;
        CHECK(eg_detect(d, 1, tok, &ntok) == 0 && ntok == 1, "egalt: detect: nation 19 Standard deck -> Tokens tab only");
        *(int32_t *)(d + 0x150) = 1; *(uint32_t *)d = 9000;
        CHECK(eg_detect(d, 1, tok, &ntok) == 1 && ntok == 1 && tok[0] == 2889, "egalt: detect: nation 1 deck -> EG + Tokens");
        sl_tok_ctlcount = NULL;                                           /* cached: the same deck is not scanned again */
        CHECK(eg_detect(d, 1, tok, &ntok) == 1 && ntok == 1, "egalt: detect: the same deck again comes from the cache");
        /* outside fights (no token table): the deck's card texts */
        sl_tok_res = NULL; g_eg_sum_ok = 0;
        eg_type_fn = t_eg_type; eg_name_fn = t_eg_name_jp; eg_para_fn = t_eg_para; g_eg_ntokc = -1;
        CHECK(eg_detect(d, 1, tok, &ntok) == 1 && ntok == 1 && tok[0] == 2889 && g_eg_src == 0 && g_eg_sum_ok,
              "egalt: menu (no token table): card 9000's text names 「プラント」 -> token 2889, Energy Generator tab too");
        CHECK(g_eg_ntokc == 2 && g_eg_tokc[0].id == 2889 && g_eg_tokc[1].id == 9501, "egalt: token cards once per name (2890 = 2889's name)");
        *(int32_t *)(d + 0x150) = 19; *(uint32_t *)d = 9003; g_eg_sum_ok = 0;
        CHECK(eg_detect(d, 1, tok, &ntok) == 0 && ntok == 1 && tok[0] == 9501,
              "egalt: menu: nation 19 deck naming \"X\" + トークン -> its token, no Energy Generator (Buddyfight)");
        *(int32_t *)(d + 0x150) = 1; *(uint32_t *)d = 1234; g_eg_sum_ok = 0;
        CHECK(eg_detect(d, 1, tok, &ntok) == 1 && ntok == 0, "egalt: menu: a deck whose texts name no token: no Tokens tab");
        CHECK(eg_names_token(L"\x300C\x30D7\x30E9\x30F3\x30C8\x300D\x3092", L"\x30D7\x30E9\x30F3\x30C8") &&
              eg_names_token(L"\x30D7\x30E9\x30F3\x30C8\x30C8\x30FC\x30AF\x30F3", L"\x30D7\x30E9\x30F3\x30C8") &&
              eg_names_token(L"\x30D7\x30E9\x30F3\x30C8\x306E\x30C8\x30FC\x30AF\x30F3\x3092", L"\x30D7\x30E9\x30F3\x30C8") &&
              eg_names_token(L"\x3053\x30D7\xE001\x30E9\x30F3\x30C8\x30FB\x30C8\x30FC\x30AF\x30F3\x3092", L"\x30D7\x30E9\x30F3\x30C8") &&
              !eg_names_token(L"\x30D7\x30E9\x30F3\x30C8\x306E", L"\x30D7\x30E9\x30F3\x30C8") && !eg_names_token(NULL, L"x"),
              "egalt: a text names a token as 「name」, name + トークン or name + のトークン (official), not a bare word");
        sl_tok_res = r0; sl_tok_tabcount = c0; sl_tok_ctlcount = cc0; sl_tok_ctlrow = cr0; sl_tabrow_orig = tr0;
        eg_type_fn = eg_type; eg_name_fn = eg_name; eg_para_fn = eg_para; g_eg_ntokc = -1;
        g_eg_sum_ok = 0;
    }

    {   /* SETTING UP 9th slot */
        uint8_t *o = (uint8_t *)calloc(1, EG_NEW_SIZE), lay[0x10] = {0};
        Regs r;
        int kind0 = g_eg_kind[0];
        const uint8_t *obj0 = g_eg_obj;
        CHECK(g_eg_strip_on && RVA(EG_SITE_ROWEND)[0] == 0xE9 && RVA(eg_pitch_va[0])[0] == 0xE9 && RVA(eg_pitch_va[6])[0] == 0xE9,
              "egalt: SETTING UP row: 7 steps + row end hooked");
        if (o) {
            *(int16_t *)(lay + 0xC) = 160;
            *(int32_t *)(o + EG_FMT) = 1;
            g_eg_obj = o; g_eg_kind[0] = EG_K_EG;
            memset(&r, 0, sizeof r);
            r.r12 = (uint64_t)lay; r.r13 = (uint64_t)o;
            eg_pitch_cb[0](&r);
            CHECK(r.rax == 140 && r.resume == (uint64_t)RVA(eg_pitch_va[0] + 6) && g_eg_strip_now,
                  "egalt: SETTING UP step 1 judges the screen: 160 -> 140 with the 9th slot");
            r.r13 = 0x1234; r.r14 = (uint64_t)lay;                  /* the row reuses r13 after step 3 */
            eg_pitch_cb[3](&r);
            CHECK(r.rax == 140 && r.resume == (uint64_t)RVA(eg_pitch_va[3] + 6), "egalt: SETTING UP step 4 keeps step 1's answer (r13 reused)");
            eg_pitch_cb[6](&r);
            CHECK(r.rax == 140 && g_eg_strip_w == 160 && g_eg_strip_sheet == (void *)lay,
                  "egalt: SETTING UP step 7: width and sheet kept for the 9th slot");
            g_eg_strip_now = 0;
            r.r13 = (uint64_t)o; g_eg_kind[0] = EG_K_TOK;
            eg_pitch_cb[0](&r);
            CHECK(r.rax == 160 && !g_eg_strip_now, "egalt: SETTING UP step: no Energy Generator tab -> the game's 160");
            g_eg_kind[0] = EG_K_EG; *(int32_t *)(o + EG_FMT) = 2;
            eg_pitch_cb[0](&r);
            eg_pitch_cb[6](&r);
            CHECK(r.rax == 160 && r.resume == (uint64_t)RVA(eg_pitch_va[6] + 6), "egalt: SETTING UP step: Premium -> the game's 160");
            g_eg_strip_now = 0; g_eg_strip_sheet = NULL; g_eg_strip_w = 0;
            free(o);
        }
        g_eg_obj = obj0; g_eg_kind[0] = kind0;
    }

    {   /* slice C: picks in fights */
        static uint8_t deck[0x200], other[0x200], stack[0x100];
        static char buf[512];
        char key[28];
        Regs r;
        uint32_t idcopy;
        int fight0 = fw_fight_no;
        SlResFn r0 = sl_tok_res; SlCtlCountFn cc0 = sl_tok_ctlcount; SlCtlRowFn cr0 = sl_tok_ctlrow;
        EgNameFn n0 = eg_name_fn;
        CHECK(g_eg_fight_on && RVA(EG_SITE_TOKMAKE)[0] == 0xE9 && RVA(EG_SITE_CUTIN)[0] == 0xE9, "egalt C: fight card made + cut-in test hooked");
        memset(deck, 0, sizeof deck); memset(other, 0, sizeof other);
        deck[0x1F0] = 0x11; other[0x1F0] = 0x22;
        eg_deck_key(deck, key);
        snprintf(buf, sizeof buf, "%s eg=%u t=2890:10622 t=2889:2888\n", key, 13790u | EG_FOIL);
        g_eg_nosave = 1; g_eg_loaded = 1; g_eg_npicks = 0;
        eg_picks_parse(buf);
        CHECK(eg_deck_art(deck, 511) == (13790u | EG_FOIL) && eg_deck_art(deck, 2890) == 10622 && eg_deck_art(deck, 789) == 0 &&
              eg_deck_art(other, 511) == 0, "egalt C: the deck's picks (EG foil, Plant), nothing for other cards / decks");
        /* ability rows: 2890 and 10622 the same, 2889 and 2888 differ (fake table in section 5) */
        memset(t_eg_ab, 0, sizeof t_eg_ab);
        t_eg_ab[0][0] = 2890; t_eg_ab[0][4] = 77;
        t_eg_ab[1][0] = 10622; t_eg_ab[1][4] = 77;
        t_eg_ab[2][0] = 2889; t_eg_ab[2][4] = 55;
        sl_tok_res = t_eg_resfn; sl_tok_ctlcount = t_eg_ctlcount; sl_tok_ctlrow = t_eg_ctlrow;
        eg_online_fn = t_eg_offline;
        fw_fight_no = 2000;
        memset(&r, 0, sizeof r); memset(stack, 0, sizeof stack);
        idcopy = 511;
        r.r14 = (uint64_t)&idcopy + 8; r.rsp = (uint64_t)stack; r.rax = 77;
        *(const uint8_t **)(stack + 0x98) = deck;
        eg_tokmake_cb(&r);
        CHECK(r.rdx == (13790u | EG_FOIL) && *(uint32_t *)(stack + 0x30) == 77 && r.resume == (uint64_t)RVA(EG_SITE_TOKMAKE + 8),
              "egalt C: the deck's Energy Generator is made as 13790 foil, the game's other move done");
        CHECK(eg_fight_id(deck, 2890) == 10622, "egalt C: Plant made as 10622 (same ability rows)");
        CHECK(eg_fight_id(deck, 2889) == 2889, "egalt C: a token whose picked printing has other rows stays the base");
        CHECK(eg_fight_id(other, 511) == 511, "egalt C: the opponent's Energy Generator (other deck) stays 511");
        eg_online_fn = t_eg_online;
        CHECK(eg_fight_id(deck, 511) == 511 && eg_fight_id(deck, 2890) == 2890, "egalt C: online fights make the base ids");
        eg_online_fn = t_eg_offline;
        eg_name_fn = t_eg_name; g_eg_npc = 0;                         /* 511 / 600 / 700 share a name */
        memset(&r, 0, sizeof r);
        r.r8 = 0xABCD00000000ull | 600; eg_cutin_cb(&r);
        idcopy = (uint32_t)r.r8;
        r.r8 = 1234; eg_cutin_cb(&r);
        CHECK(idcopy == 511 && r.r8 == 1234 && r.resume == 0, "egalt C: cut-in: an Energy Generator printing counts as 511, other cards not");
        eg_name_fn = n0; g_eg_npc = 0;
        sl_tok_res = r0; sl_tok_ctlcount = cc0; sl_tok_ctlrow = cr0; eg_online_fn = rp_is_online;
        fw_fight_no = fight0; g_eg_swap_fight = -1; g_eg_nrs = 0;
        g_eg_npicks = 0; g_eg_loaded = 0; g_eg_nosave = 0;
    }
}
