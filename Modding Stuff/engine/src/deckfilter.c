/* ---- v10: deck library and nation tabs (included by vgdd2_engine.c) -----------------------------
 *
 * Deck lists (menu::DeckMenu) get a column of tabs on the left: ALL, Standard (all, then the 6 nations)
 * and Vintage (all, then the 6 vintage nations: their flags since v10.6.68, else a flagship clan's emblem). Click a tab (the
 * shown one again = its next page), the page arrows in the header, or Q / E for the previous / next page
 * or tab. Any number of decks (up to DF_LIB_MAX) is kept: see "deck library" below.
 *
 * Game data: 100 deck slots at 0x140C97160 (0x258 bytes each: +0x000 main deck, +0x0F0 ride deck,
 * +0x118 name, +0x150 nation, +0x1D4 regulation 1 standard / 2 vintage, +0x1F0 creation time), followed
 * by 3 "selected deck" ints (+0xEA60); the same bytes are the save body at +0x4010. A tab shows a "view":
 * up to 99 library decks put in those slots, then the DeckMenu reloads its list the way it does around
 * the deck editor (df_refresh_list). Hooks: DeckMenu update 0x140370020 (views, switching), its deleting
 * dtor 0x1401EADB0 (fold the view back, home decks into the slots), the save body checksum 0x1402D1260
 * (the save always gets the home decks, the library file is written next to it).
 *
 * Drawing: lgx_present (0x1404659B0) finds the swap chain once and its vtable Present / ResizeBuffers
 * are wrapped; the tabs are drawn with D3D11 from the game's own art, read straight from data.lpkg
 * (ui/common/icon/icon.tpc: nation emblems nation01-06, clan emblems Clan00/Clan01, the mod's vintage flag pages
 * vflag01-06_mod_8888 from build-icons). Clicks arrive as
 * WM_INPUT (raw mouse, read in 0x1403C9C60, registered with INPUTSINK); a window procedure wrapper
 * swallows them over the tabs while the game window is in front.
 * Everything runs under GUARDED; a failure leaves the game's own deck list as it is.
 */
#include <d3d11.h>
#include <ctype.h>
#include <math.h>
#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")

#define DF_SLOTS   100
#define DF_REC     0x258
#define DF_ARRAY   (DF_SLOTS * DF_REC)              /* 0xEA60 */
#define DF_SEL     3                                /* selected-deck ints after the array */
#define DF_BODY    0x7D010                          /* main save body size */
#define DF_BODYOFF 0x4010                           /* deck array inside the body */
#define DF_NATION(r) (*(const int32_t *)((r) + 0x150))
#define DF_REG(r)    (*(const int32_t *)((r) + 0x1D4))
/* menu::DeckMenu (0x153F8 bytes) */
#define DM_CACHE   0x4398                           /* menu::DeckList: 100 row entries of 0x200 */
#define DM_CURSOR  0x10DA0                          /* 3 ints: cursor deck per selection mode */
#define DM_STATE   0x10DB8
#define DM_NEXT    0x10DBC
#define DM_CHANGED 0x10DC4                          /* byte: take DM_NEXT at the next update */
#define DM_MODE    0x14FC8                          /* 0 = DECK BUILD's list */

typedef struct DfTab { const char *name; int reg, nation, icon; } DfTab;
enum { DF_ALL = 0, DF_STD = 1, DF_SEAL = 8, DF_VIN = 9, DF_CLAN = 16, DF_EXT = 17, DF_TABS = 18 };
static const DfTab g_df_tabs[DF_TABS] = {
    {"ALL DECKS", 0, 0, -1},
    {"STANDARD", 1, 0, -1},
    {"DRAGON EMPIRE", 1, 1, 0}, {"DARK STATES", 1, 2, 1}, {"BRANDT GATE", 1, 3, 2},
    {"KETER SANCTUARY", 1, 4, 3}, {"STOICHEIA", 1, 5, 4}, {"LYRICAL MONASTERIO", 1, 6, 5},
    {"SNEAK PREVIEW", 1, 0, -1},                    /* v10.6.71: Sneak Preview Sealed decks (sealed.c mark) */
    {"VINTAGE", 2, 0, -1},
    {"UNITED SANCTUARY", 2, 11, 6}, {"DRAGON EMPIRE (V)", 2, 1, 7}, {"STAR GATE", 2, 12, 8},
    {"DARK ZONE", 2, 13, 9}, {"MAGALLANICA", 2, 14, 10}, {"ZOO", 2, 15, 11},
    {"ONE CLAN", 2, 0, -1},                         /* v10.6.66: Vintage One Clan decks (clanfmt.c mark) */
    {"EXTREME", 2, 0, -1},                          /* v10.6.77: Extreme decks (exfmt.c: mark or a Standard card) */
};

static uint8_t *g_df_test_decks;                    /* self test: a fake deck array */
static uint8_t *df_live(void) { return g_df_test_decks ? g_df_test_decks : RVA(0x140c97160); }

/* ---- deck library ------------------------------------------------------------------------------
 *
 * Every deck lives in the library (df_lib: records with a stable id each). It is written with every
 * save of the game to Saved Games\VGDD2\DeckLibrary\library.bin (the old file goes to history\ first).
 * Outside a deck list the game's 100 slots hold the "home" decks: the library's first 99 plus the
 * selected decks, slot 99 left free for decks the game adds by itself (shop trial decks, rewards).
 * Inside a deck list the slots hold a "view": up to 99 decks of one tab and page (opening a list starts
 * with the home decks as the view). What the player does in a view (edit, new, copy, delete, rearrange,
 * favourite) is folded back by df_lib_merge; what the game changes in the home slots outside a list is
 * picked up by df_lib_link. A deck leaves the library only when it is deleted in a deck list, or when df_purge removes it (temporary decks, v10.6.72).
 * Deck identity across changes: same bytes, or the same creation time (+0x1F0, 12 bytes: an in-place
 * edit). Everything not recognised is added, so a doubt gives a duplicate, never a lost deck. */

#define DF_PAGE    99                               /* decks per view: the "+" cell always has room */
#define DF_HOME    99                               /* decks in the home slots; slot 99 stays free */
#define DF_LIB_MAX 20000
#define DF_TS      0x1F0                            /* creation time */

typedef struct DfLib { uint8_t *rec; uint32_t *id; int n, cap; uint32_t next_id; uint32_t sel[DF_SEL]; } DfLib;

static int df_used(const uint8_t *r)                /* the game's first test in 0x1402CF340 */
{
    int i;
    if (*(const uint32_t *)r) return 1;
    for (i = 0xF0; i < 0x118; i += 4)
        if (*(const uint32_t *)(r + i)) return 1;
    return 0;
}

static int df_match(const uint8_t *r, int f)
{
    const DfTab *t;
    if (f <= 0 || f >= DF_TABS) return 1;
    if (f == DF_CLAN) return cf_deck_clan(r) != 0;
    if (f == DF_SEAL) return sl_deck_pool(r) != 0;
    if (f == DF_EXT) return ex_deck_extreme(r);
    t = &g_df_tabs[f];
    return DF_REG(r) == t->reg && (t->nation == 0 || DF_NATION(r) == t->nation);
}

static void df_clear_rec(uint8_t *r)                /* an empty slot as 0x1402CECF0 writes it */
{
    int i;
    memset(r, 0, DF_REC);
    *(uint32_t *)(r + 0x144) = 0x58;
    *(uint32_t *)(r + 0x148) = 0x2A;
    for (i = 0x210; i < 0x24C; i += 4) *(uint32_t *)(r + i) = 0x1D001D;
    r[0x24C] = 1;
}

static int df_ts_eq(const uint8_t *a, const uint8_t *b)
{
    static const uint8_t zero[12] = {0};
    return memcmp(a + DF_TS, b + DF_TS, 12) == 0 && memcmp(a + DF_TS, zero, 12) != 0;
}

static int df_lib_reserve(DfLib *L, int n)
{
    uint8_t *r;
    uint32_t *i;
    int cap;
    if (n <= L->cap) return 1;
    if (n > DF_LIB_MAX) return 0;
    cap = L->cap ? L->cap : 128;
    while (cap < n) cap *= 2;
    if (cap > DF_LIB_MAX) cap = DF_LIB_MAX;
    r = (uint8_t *)realloc(L->rec, (size_t)cap * DF_REC);
    if (!r) return 0;
    L->rec = r;
    i = (uint32_t *)realloc(L->id, (size_t)cap * sizeof(uint32_t));
    if (!i) return 0;
    L->id = i;
    L->cap = cap;
    return 1;
}

static int df_lib_find(const DfLib *L, uint32_t id)
{
    int p;
    if (!id) return -1;
    for (p = 0; p < L->n; p++)
        if (L->id[p] == id) return p;
    return -1;
}

static uint32_t df_lib_new_id(DfLib *L)
{
    if (!L->next_id) L->next_id = 1;
    return L->next_id++;
}

/* insert a deck with id `id` at position `at` (L->n = at the end); 0 if the library is full */
static int df_lib_insert(DfLib *L, int at, const uint8_t *rec, uint32_t id)
{
    if (!df_lib_reserve(L, L->n + 1)) return 0;
    if (at < 0 || at > L->n) at = L->n;
    memmove(L->rec + (size_t)(at + 1) * DF_REC, L->rec + (size_t)at * DF_REC, (size_t)(L->n - at) * DF_REC);
    memmove(L->id + at + 1, L->id + at, (size_t)(L->n - at) * sizeof(uint32_t));
    memcpy(L->rec + (size_t)at * DF_REC, rec, DF_REC);
    L->id[at] = id;
    L->n++;
    return 1;
}

/* insert a deck at position `at` (L->n = at the end); returns its new id, 0 if the library is full */
static uint32_t df_lib_add(DfLib *L, int at, const uint8_t *rec)
{
    uint32_t id;
    if (!df_lib_reserve(L, L->n + 1)) return 0;
    id = df_lib_new_id(L);
    df_lib_insert(L, at, rec, id);
    return id;
}

static int df_lib_copy(DfLib *d, const DfLib *s)
{
    if (!df_lib_reserve(d, s->n)) return 0;
    if (s->n) {
        memcpy(d->rec, s->rec, (size_t)s->n * DF_REC);
        memcpy(d->id, s->id, (size_t)s->n * sizeof(uint32_t));
    }
    d->n = s->n;
    d->next_id = s->next_id;
    memcpy(d->sel, s->sel, sizeof d->sel);
    return 1;
}

/* Which library deck is in each of the game's slots: ids[s] (0 = empty). hint[s] = the id slot s had
 * before. A slot keeps its hinted deck when it is the same deck or was edited in place (same creation
 * time: the library copy is updated); else an identical library deck not linked yet is used; else the
 * deck is new and added at the end. The game's selected ints become L->sel. Returns decks added. */
static int df_lib_link(DfLib *L, const uint8_t *slots, const uint32_t *hint_in, uint32_t *ids)
{
    static uint8_t linked[DF_LIB_MAX + DF_SLOTS];
    uint32_t hint[DF_SLOTS];
    const int32_t *sel = (const int32_t *)(slots + DF_ARRAY);
    int s, p, m, added = 0;
    if (hint_in) memcpy(hint, hint_in, sizeof hint);
    else memset(hint, 0, sizeof hint);
    memset(linked, 0, sizeof linked);
    for (s = 0; s < DF_SLOTS; s++) {
        const uint8_t *r = slots + (size_t)s * DF_REC;
        int at = -1;
        ids[s] = 0;
        if (!df_used(r)) continue;
        p = df_lib_find(L, hint[s]);
        if (p >= 0 && !linked[p] && (memcmp(L->rec + (size_t)p * DF_REC, r, DF_REC) == 0 || df_ts_eq(L->rec + (size_t)p * DF_REC, r))) {
            memcpy(L->rec + (size_t)p * DF_REC, r, DF_REC);   /* edited in place: keep the edit */
            at = p;
        }
        for (p = 0; at < 0 && p < L->n; p++)
            if (!linked[p] && memcmp(L->rec + (size_t)p * DF_REC, r, DF_REC) == 0) at = p;
        if (at < 0) {
            if (!df_lib_add(L, L->n, r)) continue;
            at = L->n - 1;
            added++;
        }
        linked[at] = 1;
        ids[s] = L->id[at];
    }
    for (m = 0; m < DF_SEL; m++) L->sel[m] = sel[m] >= 0 && sel[m] < DF_SLOTS ? ids[sel[m]] : 0;
    return added;
}

static int df_lib_count(const DfLib *L, int tab)
{
    int p, c = 0;
    for (p = 0; p < L->n; p++)
        if (df_match(L->rec + (size_t)p * DF_REC, tab)) c++;
    return c;
}

static int df_pages_of(int count) { return count > 0 ? (count + DF_PAGE - 1) / DF_PAGE : 1; }

/* the view of (tab, page) in the game's slots: up to DF_PAGE matching decks in library order */
static int df_lib_view(const DfLib *L, int tab, int page, uint8_t *slots, uint32_t *vids)
{
    int32_t *sel = (int32_t *)(slots + DF_ARRAY);
    int p, s, m, k = 0, seen = 0;
    for (s = 0; s < DF_SLOTS; s++) {
        vids[s] = 0;
        df_clear_rec(slots + (size_t)s * DF_REC);
    }
    for (p = 0; p < L->n && k < DF_PAGE; p++) {
        const uint8_t *r = L->rec + (size_t)p * DF_REC;
        if (!df_match(r, tab) || seen++ < page * DF_PAGE) continue;
        memcpy(slots + (size_t)k * DF_REC, r, DF_REC);
        vids[k++] = L->id[p];
    }
    for (m = 0; m < DF_SEL; m++) {
        sel[m] = -1;
        for (s = 0; s < k; s++)
            if (L->sel[m] && vids[s] == L->sel[m]) sel[m] = s;
    }
    return k;
}

/* the home decks in the game's slots: the first DF_HOME of the library, a selected deck from further
 * back replacing the last ones; slot 99 is always left empty */
static void df_lib_home(const DfLib *L, uint8_t *slots, uint32_t *ids)
{
    int32_t *sel = (int32_t *)(slots + DF_ARRAY);
    uint32_t list[DF_SLOTS];
    int n = 0, s, m, j, q, p;
    for (p = 0; p < L->n && n < DF_HOME; p++) list[n++] = L->id[p];
    for (m = 0; m < DF_SEL; m++) {
        uint32_t id = L->sel[m];
        int in = 0;
        if (!id || df_lib_find(L, id) < 0) continue;
        for (j = 0; j < n; j++)
            if (list[j] == id) in = 1;
        if (in) continue;
        if (n < DF_HOME) { list[n++] = id; continue; }
        for (j = n - 1; j >= 0; j--) {
            int other = 0;
            for (q = 0; q < DF_SEL; q++)
                if (L->sel[q] == list[j]) other = 1;
            if (!other) { list[j] = id; break; }
        }
    }
    for (s = 0; s < DF_SLOTS; s++) {
        ids[s] = 0;
        df_clear_rec(slots + (size_t)s * DF_REC);
    }
    for (s = 0; s < n; s++) {
        p = df_lib_find(L, list[s]);
        if (p < 0) continue;
        memcpy(slots + (size_t)s * DF_REC, L->rec + (size_t)p * DF_REC, DF_REC);
        ids[s] = list[s];
    }
    for (m = 0; m < DF_SEL; m++) {
        sel[m] = -1;
        for (s = 0; s < n; s++)
            if (L->sel[m] && ids[s] == L->sel[m]) sel[m] = s;
    }
}

/* Fold a view, as the game left it, back into the library. vids = the ids the view was built with.
 * The view's order is the tab's order: its decks, in slot order, take the library places of the decks
 * the view was built with that are still there (in library order); a deck more than those places
 * (a new deck) goes after the view's last place; places of decks no longer there (deleted) go.
 * front >= 0: the deck in that slot goes to the very front of the library instead (the game put it
 * first in the list: just made, edited or copied; see df_promoted). Identity (which old deck a slot
 * holds: same slot, identical, same creation time, same slot with both unmatched = edited in the
 * editor, which rewrites +0x1F0 with the save time) only decides ids and which places are kept, so a
 * doubt never changes the order on screen. ids_out (may be NULL): each slot's library id afterwards.
 * Returns the number of decks added (-1: library full, new decks beyond it were not kept). */
static int df_lib_merge(DfLib *L, const uint8_t *slots, const uint32_t *vids, int front, uint32_t *ids_out)
{
    const int32_t *vsel = (const int32_t *)(slots + DF_ARRAY);
    int opos[DF_SLOTS], oslot[DF_SLOTS], ouse[DF_SLOTS], rslot[DF_SLOTS], rmatch[DF_SLOTS], keep[DF_SLOTS];
    int spos[DF_SLOTS], seq[DF_SLOTS];
    uint32_t oid[DF_SLOTS], rid[DF_SLOTS];
    int no = 0, nr = 0, ns = 0, nseq = 0, i, o, k, t, pass, maxpos = -1, at, w, p, m, added = 0, full = 0, fi = -1;
    for (k = 0; k < DF_SLOTS; k++) {
        p = df_lib_find(L, vids[k]);
        if (p < 0) continue;
        for (o = 0; o < no && opos[o] != p; o++) {}
        if (o < no) continue;                        /* an id twice: one place */
        opos[no] = p; oslot[no] = k; ouse[no] = 0; oid[no] = vids[k];
        if (p > maxpos) maxpos = p;
        no++;
    }
    for (k = 0; k < DF_SLOTS; k++)
        if (df_used(slots + (size_t)k * DF_REC)) {
            if (k == front) fi = nr;
            rslot[nr] = k; rmatch[nr] = -1; rid[nr] = 0; keep[nr] = 1; nr++;
        }
    for (pass = 0; pass < 4; pass++)                 /* same slot, identical, same creation time, same slot */
        for (i = 0; i < nr; i++) {
            const uint8_t *r = slots + (size_t)rslot[i] * DF_REC;
            if (rmatch[i] >= 0) continue;
            for (o = 0; o < no; o++) {
                const uint8_t *q = L->rec + (size_t)opos[o] * DF_REC;
                int eq;
                if (ouse[o]) continue;
                eq = memcmp(q, r, DF_REC) == 0;
                if ((pass == 0 && oslot[o] == rslot[i] && (eq || df_ts_eq(q, r))) || (pass == 1 && eq) ||
                    (pass == 2 && df_ts_eq(q, r)) || (pass == 3 && oslot[o] == rslot[i])) {
                    rmatch[i] = o;
                    ouse[o] = 1;
                    rid[i] = oid[o];
                    break;
                }
            }
        }
    for (o = 0; o < no; o++)
        if (ouse[o]) spos[ns++] = opos[o];
    for (i = 1; i < ns; i++)
        for (k = i; k > 0 && spos[k - 1] > spos[k]; k--) { t = spos[k]; spos[k] = spos[k - 1]; spos[k - 1] = t; }
    for (i = 0; i < nr; i++)
        if (i != fi) seq[nseq++] = i;
    /* room for the decks beyond the kept places (+1 for the front deck); else keep only known decks,
       in view order, in their places (nothing is lost: there is a kept place for each of them) */
    if (!df_lib_reserve(L, L->n + (nseq > ns ? nseq - ns : 0) + (fi >= 0 ? 1 : 0))) {
        for (i = 0; i < nr; i++)
            if (rmatch[i] < 0) { keep[i] = 0; full++; }
        fi = -1;
        for (i = 0, nseq = 0; i < nr; i++)
            if (keep[i]) seq[nseq++] = i;
    }
    for (i = 0; i < nr; i++)                         /* ids for new decks */
        if (keep[i] && !rid[i]) { rid[i] = df_lib_new_id(L); added++; }
    for (o = 0; o < no; o++)                         /* every place of the view: emptied, refilled below */
        L->id[opos[o]] = 0;
    for (t = 0; t < ns && t < nseq; t++) {           /* the view's decks, in slot order, in the kept places */
        i = seq[t];
        p = spos[t];
        memcpy(L->rec + (size_t)p * DF_REC, slots + (size_t)rslot[i] * DF_REC, DF_REC);
        L->id[p] = rid[i];
    }
    at = maxpos >= 0 ? maxpos + 1 : L->n;
    for (; t < nseq; t++) {                          /* more decks than places: after the view's last place */
        i = seq[t];
        df_lib_insert(L, at++, slots + (size_t)rslot[i] * DF_REC, rid[i]);
    }
    for (p = 0, w = 0; p < L->n; p++) {              /* drop the emptied places */
        if (!L->id[p]) continue;
        if (w != p) {
            memcpy(L->rec + (size_t)w * DF_REC, L->rec + (size_t)p * DF_REC, DF_REC);
            L->id[w] = L->id[p];
        }
        w++;
    }
    L->n = w;
    if (fi >= 0) df_lib_insert(L, 0, slots + (size_t)rslot[fi] * DF_REC, rid[fi]);
    for (m = 0; m < DF_SEL; m++) {
        int v = vsel[m], found = 0;
        for (i = 0; i < nr; i++)
            if (keep[i] && rslot[i] == v) { L->sel[m] = rid[i]; found = 1; }
        if (!found)
            for (o = 0; o < no; o++)
                if (L->sel[m] == oid[o]) L->sel[m] = 0;
    }
    if (ids_out) {
        memset(ids_out, 0, DF_SLOTS * sizeof(uint32_t));
        for (i = 0; i < nr; i++)
            if (keep[i]) ids_out[rslot[i]] = rid[i];
    }
    return full ? -1 : added;
}

/* decks per tab of the library with the view folded in (without merging: counts only) */
static void df_lib_counts(const DfLib *L, const uint8_t *slots, const uint32_t *vids, int *counts)
{
    int p, t, k;
    memset(counts, 0, DF_TABS * sizeof(int));
    for (p = 0; p < L->n; p++)
        for (t = 0; t < DF_TABS; t++)
            if (df_match(L->rec + (size_t)p * DF_REC, t)) counts[t]++;
    if (!vids) return;
    for (k = 0; k < DF_SLOTS; k++) {
        p = df_lib_find(L, vids[k]);
        if (p >= 0)
            for (t = 0; t < DF_TABS; t++)
                if (df_match(L->rec + (size_t)p * DF_REC, t)) counts[t]--;
        if (df_used(slots + (size_t)k * DF_REC))
            for (t = 0; t < DF_TABS; t++)
                if (df_match(slots + (size_t)k * DF_REC, t)) counts[t]++;
    }
}

static uint8_t *df_file_read(const char *path, uint64_t off, size_t size, size_t *got);

/* ---- library file ------------------------------------------------------------------------------
 * "VGDL", u32 version 1, u32 count, u32 next id, u32 record size 0x258, u32 hash of the slots written
 * to the save, u32 selected ids[3], u32 home ids[100], then count x (u32 id, record), then u32 FNV-1a
 * of everything before it. */

#define DF_LIB_HDR (4 * 9 + 4 * DF_SLOTS)
static char df_lib_dir[MAX_PATH];                   /* ...\Saved Games\VGDD2\DeckLibrary\ */
static char g_df_test_dir[MAX_PATH];                /* self test: a scratch folder instead */

static uint32_t df_fnv(const uint8_t *p, size_t n)
{
    uint32_t h = 2166136261u;
    while (n--) { h ^= *p++; h *= 16777619u; }
    return h;
}

static uint32_t df_slots_hash(const uint8_t *slots) { return df_fnv(slots, DF_ARRAY + DF_SEL * 4); }

/* v10.6.129 saveslots.c: a save in slot 1-10 keeps its library in DeckLibrary\slotNN\ (sv_subdir() "slotNN\" or "");
   the folder is kept once the start-up has picked the slot (sv_dirs_final) */
static const char *sv_subdir(void);
static int sv_dirs_final(void);

static int df_lib_path(char *out, const char *name)
{
    if (!df_lib_dir[0]) {
        char prof[MAX_PATH], dir[MAX_PATH];
        DWORD n;
        if (g_df_test_dir[0]) strcpy_s(dir, MAX_PATH, g_df_test_dir);
        else {
            n = GetEnvironmentVariableA("USERPROFILE", prof, MAX_PATH);
            if (!n || n >= MAX_PATH - 80) return 0;
            sprintf_s(dir, MAX_PATH, "%s\\Saved Games\\VGDD2\\DeckLibrary\\", prof);
            if (sv_subdir()[0]) {                    /* the parent first: df_lib_write makes only the last folder */
                CreateDirectoryA(dir, NULL);
                strcat_s(dir, MAX_PATH, sv_subdir());
            }
            if (!sv_dirs_final()) { sprintf_s(out, MAX_PATH, "%s%s", dir, name); return 1; }
        }
        strcpy_s(df_lib_dir, MAX_PATH, dir);
    }
    sprintf_s(out, MAX_PATH, "%s%s", df_lib_dir, name);
    return 1;
}

static int df_lib_write(const DfLib *L, const uint32_t *home_ids, uint32_t home_hash)
{
    char path[MAX_PATH], tmp[MAX_PATH], hist[MAX_PATH], pat[MAX_PATH];
    size_t size = DF_LIB_HDR + (size_t)L->n * (4 + DF_REC) + 4, o = 0;
    uint8_t *buf;
    uint32_t *h;
    HANDLE f;
    DWORD wr = 0;
    int ok, p;
    SYSTEMTIME st;
    if (!df_lib_path(path, "library.bin") || !df_lib_path(tmp, "library.tmp") || !df_lib_path(hist, "history")) return 0;
    buf = (uint8_t *)malloc(size);
    if (!buf) return 0;
    memcpy(buf, "VGDL", 4);
    h = (uint32_t *)(buf + 4);
    h[0] = 1; h[1] = (uint32_t)L->n; h[2] = L->next_id; h[3] = DF_REC; h[4] = home_hash;
    memcpy(h + 5, L->sel, sizeof L->sel);
    memcpy(h + 8, home_ids, DF_SLOTS * 4);
    o = DF_LIB_HDR;
    for (p = 0; p < L->n; p++) {
        memcpy(buf + o, &L->id[p], 4);
        memcpy(buf + o + 4, L->rec + (size_t)p * DF_REC, DF_REC);
        o += 4 + DF_REC;
    }
    *(uint32_t *)(buf + o) = df_fnv(buf, o);
    CreateDirectoryA(df_lib_dir, NULL);
    f = CreateFileA(tmp, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    ok = f != INVALID_HANDLE_VALUE && WriteFile(f, buf, (DWORD)size, &wr, NULL) && wr == size && FlushFileBuffers(f);
    if (f != INVALID_HANDLE_VALUE) CloseHandle(f);
    free(buf);
    if (!ok) { DeleteFileA(tmp); elog("deck library: cannot write %s", tmp); return 0; }
    if (GetFileAttributesA(path) != INVALID_FILE_ATTRIBUTES) {   /* the previous file goes to history\ */
        char dst[MAX_PATH];
        WIN32_FIND_DATAA fd;
        HANDLE fh;
        char names[64][64];
        int n = 0, i, j;
        CreateDirectoryA(hist, NULL);
        GetLocalTime(&st);
        sprintf_s(dst, MAX_PATH, "%s\\library_%04d%02d%02d_%02d%02d%02d_%03d.bin", hist, st.wYear, st.wMonth, st.wDay,
                  st.wHour, st.wMinute, st.wSecond, st.wMilliseconds);
        CopyFileA(path, dst, FALSE);
        sprintf_s(pat, MAX_PATH, "%s\\library_*.bin", hist);
        fh = FindFirstFileA(pat, &fd);
        if (fh != INVALID_HANDLE_VALUE) {
            do { if (n < 64) strcpy_s(names[n++], 64, fd.cFileName); } while (FindNextFileA(fh, &fd));
            FindClose(fh);
        }
        for (i = 1; i < n; i++)                      /* oldest first (the names sort by time) */
            for (j = i; j > 0 && strcmp(names[j - 1], names[j]) > 0; j--) {
                char t[64];
                strcpy_s(t, 64, names[j]); strcpy_s(names[j], 64, names[j - 1]); strcpy_s(names[j - 1], 64, t);
            }
        for (i = 0; i + 40 < n; i++) {
            sprintf_s(dst, MAX_PATH, "%s\\%s", hist, names[i]);
            DeleteFileA(dst);
        }
    }
    if (!MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)) {
        elog("deck library: cannot replace %s (%lu)", path, GetLastError());
        return 0;
    }
    return 1;
}

/* 1 read, 0 no file, -1 damaged */
static int df_lib_read_file(const char *path, DfLib *L, uint32_t *home_ids, uint32_t *home_hash)
{
    size_t got = 0, need;
    uint8_t *buf = df_file_read(path, 0, 0, &got);
    const uint32_t *h;
    int p, n;
    if (!buf) return GetFileAttributesA(path) == INVALID_FILE_ATTRIBUTES ? 0 : -1;
    h = (const uint32_t *)(buf + 4);
    if (got < DF_LIB_HDR + 4 || memcmp(buf, "VGDL", 4) != 0 || h[0] != 1 || h[3] != DF_REC || h[1] > DF_LIB_MAX) { free(buf); return -1; }
    n = (int)h[1];
    need = DF_LIB_HDR + (size_t)n * (4 + DF_REC) + 4;
    if (got != need || *(const uint32_t *)(buf + need - 4) != df_fnv(buf, need - 4) || !df_lib_reserve(L, n)) { free(buf); return -1; }
    L->n = n;
    L->next_id = h[2];
    *home_hash = h[4];
    memcpy(L->sel, h + 5, sizeof L->sel);
    memcpy(home_ids, h + 8, DF_SLOTS * 4);
    for (p = 0; p < n; p++) {
        const uint8_t *e = buf + DF_LIB_HDR + (size_t)p * (4 + DF_REC);
        memcpy(&L->id[p], e, 4);
        memcpy(L->rec + (size_t)p * DF_REC, e + 4, DF_REC);
        if (L->id[p] >= L->next_id) L->next_id = L->id[p] + 1;
    }
    free(buf);
    return 1;
}

/* ---- library state ---------------------------------------------------------------------------- */

static DfLib df_lib, df_tmp_lib;
static int df_lib_ready;                            /* loaded and linked to the game's slots */
static int df_lib_disk = 1;                         /* 0: this session only (see df_lib_ensure) */
static uint32_t df_home_ids[DF_SLOTS];              /* library ids in the game's slots outside a view */
static int df_view_on, df_view_tab, df_view_page;   /* a view in the game's slots */
static int df_view_home;                            /* that view is the home decks (a list just opened) */
static uint32_t df_vids[DF_SLOTS];                  /* its ids, slot by slot */
static uint8_t *df_owner;                           /* the DeckMenu showing it */
static volatile int df_counts[DF_TABS];
static volatile int df_view_count;                  /* decks of the shown tab */
static volatile LONG df_pending = -1;               /* tab * 256 + page asked for by a click / key */
static uint8_t df_home_tmp[DF_ARRAY + DF_SEL * 4];

/* ---- v10.6.72: temporary decks (df_purge) ---------------------------------------------------------------------
 * Some decks live only for a while: Sneak Preview decks built in a Room Fight room (sealed.c) go when the player
 * leaves the room, any left over (crash, game closed in a room) at the next start. df_purge(is_temp) removes every
 * deck is_temp() says yes to from the library and from the game's slots the way a deletion in a deck list does, so
 * the save, library.bin and df_lib_link stay in step:
 *   - no deck list open (slots = home decks): outside changes linked first, the decks taken out of the library, the
 *     home slots rebuilt (df_lib_home: packed, slot 99 free, a removed selection -> df_sel_keep or -1, the game's
 *     own "none"). Nothing is written: the next save writes the save body and library.bin together (df_on_save).
 *   - a deck list open: its row cache (loaded from the slots by DeckMenu vf12 0x14036F7C0 before our first update,
 *     reloaded only in state 2) must keep matching the slots, so they are left alone: the view is folded in (as
 *     df_promoted does) and the decks' ids noted; they leave the library where the slots are rebuilt from it
 *     anyway: df_apply (tab / page switch) or df_close_view. A save before that leaves them out (df_on_save works
 *     on a copy).
 *   - library not loaded yet (DllMain: the save is not even read): the request waits for the first df_lib_ensure;
 *     the decks found then go at once (first load from a save) or as above (first load from a deck list; if one is
 *     on its first page the list switches to ALL page 1 once - the tab-click fade - to show the list without it).
 * Ids, not a later is_temp() test, decide: a deck made after the request (the next room's) is safe. Game thread
 * only (DeckMenu update / dtor, the save checksum in BackUpMgr's update, room tasks). Design: session b72d8b49
 * scratchpad sealed_re/deck_purge.md. */
#define DF_DOOM_MAX 512
static uint32_t df_doom[DF_DOOM_MAX];               /* library ids that go at the next rebuild of the slots */
static int df_doom_n;
static int df_doom_req;                             /* a df_purge request waits to be carried out */
static int (*df_doom_pred)(const uint8_t *rec);     /* a request made before the library was loaded */
static const char *df_doom_why = "";
static void (*df_after_purge)(void);                /* sealed.c: pool files no deck uses any more are deleted */
static uint32_t df_sel_keep[DF_SEL];                /* df_keep_selection: what a removed selected deck falls back to */

static int df_doomed(uint32_t id)
{
    int i;
    for (i = 0; id && i < df_doom_n; i++)
        if (df_doom[i] == id) return 1;
    return 0;
}

/* note the library decks is_temp() says yes to (df_lib must hold every deck: linked or merged just before) */
static void df_doom_note(int (*is_temp)(const uint8_t *rec))
{
    int p;
    df_doom_req = 1;
    for (p = 0; p < df_lib.n; p++) {
        if (!is_temp(df_lib.rec + (size_t)p * DF_REC) || df_doomed(df_lib.id[p])) continue;
        if (df_doom_n == DF_DOOM_MAX) {
            elog("deck library: more than %d temporary decks, the rest go next time", DF_DOOM_MAX);
            return;
        }
        df_doom[df_doom_n++] = df_lib.id[p];
    }
}

/* the noted decks out of L (order kept); a selection of one falls back to df_sel_keep if that deck is still there,
   else none (0: df_lib_home / df_lib_view then write -1). Returns the decks removed. */
static int df_doom_remove(DfLib *L)
{
    int p, w, m, n0 = L->n;
    for (p = 0, w = 0; p < L->n; p++) {
        if (df_doomed(L->id[p])) continue;
        if (w != p) {
            memcpy(L->rec + (size_t)w * DF_REC, L->rec + (size_t)p * DF_REC, DF_REC);
            L->id[w] = L->id[p];
        }
        w++;
    }
    L->n = w;
    for (m = 0; m < DF_SEL; m++)
        if (df_doomed(L->sel[m])) {
            uint32_t k = df_sel_keep[m];
            L->sel[m] = k && !df_doomed(k) && df_lib_find(L, k) >= 0 ? k : 0;
        }
    return n0 - L->n;
}

static int df_another_proxy(void)                   /* loaded under another name: a dinput8 mod chains us */
{
    HMODULE self = NULL;
    char path[MAX_PATH], *base;
    if (!GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
                            (LPCSTR)df_another_proxy, &self) || !GetModuleFileNameA(self, path, MAX_PATH))
        return 0;
    base = strrchr(path, '\\');
    base = base ? base + 1 : path;
    return _stricmp(base, "dinput8.dll") != 0 && _stricmp(base, "dinput8_test.dll") != 0;
}

/* v10.6.132 saveslots.c: the title screen loads another save slot: the library in memory goes (it was written with the
   last save of the old slot), the next df_lib_ensure reads the new slot's DeckLibrary folder. Not while a deck list
   shows a view (never at the title). */
static int df_lib_forget(void)
{
    if (df_view_on) return 0;
    df_lib_ready = 0;
    df_lib_disk = 1;
    df_lib_dir[0] = 0;
    memset(df_home_ids, 0, sizeof df_home_ids);
    return 1;
}

/* Load the library and link it to the game's slots, once (the slots must hold the home decks). */
static int df_lib_ensure(const uint8_t *slots)
{
    uint32_t file_ids[DF_SLOTS], file_hash = 0;
    char path[MAX_PATH];
    int r = 0, added;
    if (df_lib_ready) return 1;
    memset(file_ids, 0, sizeof file_ids);
    df_lib.n = 0;
    df_lib.next_id = 1;
    memset(df_lib.sel, 0, sizeof df_lib.sel);
    if (!g_df_test_dir[0] && df_another_proxy()) {
        df_lib_disk = 0;
        elog("deck library: another dinput8 mod loads this engine (DeckBank?); extra decks are NOT kept on disk");
    }
    if (df_lib_disk && df_lib_path(path, "library.bin")) {
        r = df_lib_read_file(path, &df_lib, file_ids, &file_hash);
        if (r < 0) {                                 /* damaged: never overwrite it */
            df_lib_disk = 0;
            df_lib.n = 0;
            df_lib.next_id = 1;
            memset(file_ids, 0, sizeof file_ids);
            elog("deck library: %s is damaged; it is left alone and decks beyond the game's 100 are NOT kept this session", path);
        }
    }
    added = df_lib_link(&df_lib, slots, file_ids, df_home_ids);
    df_lib_ready = 1;
    elog("deck library: %d deck(s)%s, %d new from the game's slots (slots %s the last save)", df_lib.n,
         r > 0 ? " from library.bin" : "", added, r > 0 && df_slots_hash(slots) == file_hash ? "match" : "differ from");
    if (df_doom_pred) {                              /* v10.6.72: a df_purge from before the load: decks left over */
        df_doom_note(df_doom_pred);
        df_doom_pred = NULL;
        elog("deck library: %d temporary deck(s) left over (%s)", df_doom_n, df_doom_why);
    }
    return 1;
}

static void df_refresh_counts(void)
{
    int c[DF_TABS], t;
    uint8_t *live = df_live();
    if (!df_lib_ready) return;
    df_lib_counts(&df_lib, live, df_view_on ? df_vids : df_home_ids, c);   /* the slots folded in */
    for (t = 0; t < DF_TABS; t++) df_counts[t] = c[t];
    df_view_count = c[df_view_tab];
}

/* v10.6.72: carry the waiting request out on df_lib (the caller rebuilds the slots, or they do not hold those decks) */
static int df_doom_run(const char *where)
{
    int n;
    if (!df_doom_req) return 0;
    n = df_doom_remove(&df_lib);
    df_doom_req = 0;
    df_doom_n = 0;
    elog("deck library: %d temporary deck(s) removed (%s; %s), %d deck(s) in the library", n, df_doom_why, where, df_lib.n);
    if (df_after_purge) GUARDED("deck library: after a purge", df_after_purge());
    return n;
}

/* no deck list open and df_lib linked to the slots: carry it out, rebuild the home slots. Returns decks removed. */
static int df_purge_home(const char *where)
{
    int n = df_doom_run(where);
    if (n > 0) {
        df_lib_home(&df_lib, df_live(), df_home_ids);   /* as after a deck list: packed, slot 99 free, ints mapped */
        df_refresh_counts();
    }
    return n;
}

/* Remove every deck is_temp() says yes to, from the library and the game's slots (see "temporary decks").
 * Game thread only. Returns the decks removed now, or -1 = later (library not loaded yet / a deck list open). */
static int df_purge(int (*is_temp)(const uint8_t *rec), const char *why)
{
    uint8_t *live = df_live();
    uint32_t ids[DF_SLOTS];
    if (!is_temp) return 0;
    df_doom_why = why ? why : "";
    if (!df_lib_ready) {                             /* engine start: at the first load (df_lib_ensure) */
        df_doom_pred = is_temp;
        elog("deck library: temporary decks (%s) go when the library is loaded", df_doom_why);
        return -1;
    }
    if (df_view_on) {                                /* a deck list is open: its slots / rows stay as they are */
        if (df_lib_merge(&df_lib, live, df_vids, -1, ids) < 0) elog("deck library: FULL, new decks beyond it were not kept");
        memcpy(df_vids, ids, sizeof df_vids);        /* as df_promoted: every deck on screen has an id now */
        df_doom_note(is_temp);
        df_refresh_counts();
        elog("deck library: %d temporary deck(s) (%s) go when the deck list switches or closes", df_doom_n, df_doom_why);
        return -1;
    }
    if (df_lib_link(&df_lib, live, df_home_ids, df_home_ids))     /* the room may have changed the selected ints */
        elog("deck library: decks the game added outside a deck list are now in the library");
    df_doom_note(is_temp);
    return df_purge_home("no deck list open");
}

/* Note the selected decks now (e.g. on entering a room) for a purge to fall back to. No deck list may be open.
   Also an early safe point for start-up leftovers (first load here: carried out at once). */
static void df_keep_selection(void)
{
    uint8_t *live = df_live();
    int m;
    if (df_view_on || !df_lib_ensure(live)) return;
    if (df_lib_link(&df_lib, live, df_home_ids, df_home_ids))
        elog("deck library: decks the game added outside a deck list are now in the library");
    if (df_doom_req) df_purge_home("noting the selection");
    for (m = 0; m < DF_SEL; m++) df_sel_keep[m] = df_lib.sel[m];
}

/* a DeckMenu shows the home decks: they become its view (nothing in the slots changes) */
static void df_open_view(uint8_t *dm)
{
    uint8_t *live = df_live();
    if (!df_lib_ensure(live)) return;
    if (df_lib_link(&df_lib, live, df_home_ids, df_home_ids))
        elog("deck library: decks the game added outside a deck list are now in the library");
    memcpy(df_vids, df_home_ids, sizeof df_vids);
    df_view_on = 1;
    df_view_home = 1;
    df_view_tab = 0;
    df_view_page = 0;
    df_owner = dm;
    df_refresh_counts();
    if (df_doom_req) {                               /* v10.6.72: left-over temporary decks (first load) */
        int s, shown = 0;
        for (s = 0; s < DF_SLOTS; s++) shown |= df_doomed(df_vids[s]);
        if (!shown) { df_doom_run("not on screen"); df_refresh_counts(); }
        else InterlockedCompareExchange(&df_pending, 0, -1);   /* ALL page 1 once: the list reloads without them */
    }
}

/* the deck list closes: fold the view in, the game's slots get the home decks */
static void df_close_view(void)
{
    uint8_t *live = df_live();
    if (!df_view_on) return;
    if (df_lib_merge(&df_lib, live, df_vids, -1, NULL) < 0) elog("deck library: FULL (%d decks); new decks beyond it were not kept", DF_LIB_MAX);
    if (df_doom_req) df_doom_run("deck list closed");          /* v10.6.72: the home slots are rebuilt next */
    df_lib_home(&df_lib, live, df_home_ids);
    df_view_on = 0;
    df_owner = NULL;
    elog("deck library: deck list closed, %d deck(s) in the library, home slots rebuilt", df_lib.n);
    if (!df_lib_disk && df_lib.n > DF_HOME) {       /* no library file: decks outside the slots go to a file */
        char path[MAX_PATH];
        FILE *f = NULL;
        int p, s, kept, n = 0;
        if (GetModuleFileNameA(NULL, path, MAX_PATH)) {
            char *slash = strrchr(path, '\\');
            if (slash) sprintf_s(slash + 1, MAX_PATH - (slash + 1 - path), "deckfilter_extra_%llu.bin", GetTickCount64());
            fopen_s(&f, path, "wb");
        }
        for (p = 0; p < df_lib.n; p++) {
            for (s = 0, kept = 0; s < DF_SLOTS; s++)
                if (df_home_ids[s] == df_lib.id[p]) kept = 1;
            if (kept) continue;
            if (f) fwrite(df_lib.rec + (size_t)p * DF_REC, DF_REC, 1, f);
            df_lib.id[p] = 0;
            n++;
        }
        if (f) fclose(f);
        for (p = 0, s = 0; p < df_lib.n; p++)
            if (df_lib.id[p]) {
                if (s != p) { memcpy(df_lib.rec + (size_t)s * DF_REC, df_lib.rec + (size_t)p * DF_REC, DF_REC); df_lib.id[s] = df_lib.id[p]; }
                s++;
            }
        df_lib.n = s;
        elog("deck library: no library file this session; %d deck(s) beyond the game's slots written to %s", n, f ? path : "(cannot write)");
    }
}

/* Reload DeckMenu dm's deck list exactly as the menu does around the deck editor. State 10 (0x140373720)
 * starts the screen fade-out (0x140288890, kind 7), waits until it is done (0x140288870), hides the
 * background (0x14004AB90), the header group (+0x188, 0x1402C02E0) and the grid (0x140376970), opens the
 * editor; state 2 then reloads the row cache (0x14036D220 / 0x14036D340, which also compacts the slots and
 * fixes the selected ints), puts the cursor at DM_CURSOR, fades in (0x140288770) and shows the three again.
 * df_on_update starts the fade-out and swaps the decks once the screen is covered; this does the hide and
 * hands over to state 2. (Tried first: state 2 alone left the screen grey, its fade-in had no fade-out
 * before it; reloading the rows in place left the grid empty. The background may still come back grey.) */
typedef void (*DfShowFn)(uint8_t *obj, uint8_t on);
typedef void (*DfFadeOutFn)(int kind);
typedef uint8_t (*DfFadeDoneFn)(void);
#define DM_BG      0x11148                          /* CommonBG */
#define DM_HEADER  0x188
#define DM_LIST    0x10DD0                          /* CommonDeckSlot grid */

static void df_refresh_list(uint8_t *dm, int cursor)
{
    int m;
    ((DfShowFn)RVA(0x14004ab90))(dm + DM_BG, 0);
    ((DfShowFn)RVA(0x1402c02e0))(dm + DM_HEADER, 0);
    ((DfShowFn)RVA(0x140376970))(dm + DM_LIST, 0);
    for (m = 0; m < DF_SEL; m++) *(int32_t *)(dm + DM_CURSOR + 4 * m) = cursor;
    *(int32_t *)(dm + DM_NEXT) = 2;
    dm[DM_CHANGED] = 1;
}

/* Show (tab, page) in DeckMenu dm (NULL: data only, self test) and reload its list. */
static void df_apply(uint8_t *dm, int tab, int page)
{
    uint8_t *live = df_live();
    int k, pages;
    if (!df_lib_ready) return;
    if (df_view_on && df_lib_merge(&df_lib, live, df_vids, -1, NULL) < 0) elog("deck library: FULL, new decks beyond it were not kept");
    if (df_doom_req) df_doom_run("deck list switched");        /* v10.6.72: the new view is built without them */
    pages = df_pages_of(df_lib_count(&df_lib, tab));
    if (page >= pages) page = pages - 1;
    if (page < 0) page = 0;
    k = df_lib_view(&df_lib, tab, page, live, df_vids);
    df_view_on = 1;
    df_view_home = 0;
    df_view_tab = tab;
    df_view_page = page;
    df_owner = dm;
    if (dm) df_refresh_list(dm, k > 0 ? 0 : -1);
    df_refresh_counts();
    elog("deck library: %s page %d/%d, %d deck(s) shown, %d in the library", g_df_tabs[tab].name, page + 1, pages, k, df_lib.n);
}

/* ---- game hooks ----------------------------------------------------------------------------- */

typedef uint64_t (*DmUpdateFn)(uint8_t *dm);
typedef void *(*DmDtorFn)(uint8_t *dm, uint32_t flags);
typedef void (*CksumFn)(uint8_t *body, uint32_t size);
typedef uint64_t (*LgxPresentFn)(uint8_t *sys, uint32_t a, uint32_t b);
static DmUpdateFn dm_update_orig;
static DmDtorFn dm_dtor_orig;
static CksumFn cksum_orig;
static LgxPresentFn lgx_present_orig;
static uint8_t *volatile df_menu;
static volatile ULONGLONG df_menu_tick;
static volatile int df_menu_state = -1, df_menu_mode = -1;
static volatile int df_menu_child;                  /* state 2 waits on a screen the list opened (deck editor) */
static int df_child_check;                          /* the game's check and its state-2 call are where expected */
typedef uint8_t (*DfTaskBusyFn)(void *handle);      /* 0x1400c03c0: that screen's task still running */
static int df_log_states;
static int df_frames;
static uint8_t *df_fading;                          /* DeckMenu fading out before a switch */
static int df_target;

static void df_on_update(uint8_t *dm)
{
    int state = *(int32_t *)(dm + DM_STATE), mode = *(int32_t *)(dm + DM_MODE);
    LONG want;
    if ((df_menu != dm || state != df_menu_state) && df_log_states < 400) {
        df_log_states++;
        elog("deck filter: DeckMenu %p mode %d state %d", (void *)dm, mode, state);
    }
    df_menu = dm;
    df_menu_tick = GetTickCount64();
    /* state 2 starts with "wait while the task at +0x128 runs" (the editor opened via states 9/10); the
       game makes the same call right after this hook, so it changes nothing */
    df_menu_child = state == 2 && df_child_check && ((DfTaskBusyFn)RVA(0x1400c03c0))(dm + 0x128);
    df_menu_state = state;
    df_menu_mode = mode;
    if (df_view_on && dm != df_owner) df_close_view();   /* another list while a view is up */
    if (!df_view_on) df_open_view(dm);
    if (!df_view_on) return;
    if (++df_frames % 15 == 1) df_refresh_counts();
    if (df_fading) {                                /* screen fading out for a switch */
        if (dm != df_fading || state != 1) { df_fading = NULL; return; }
        if (!((DfFadeDoneFn)RVA(0x140288870))()) return;
        df_fading = NULL;
        want = InterlockedExchange(&df_pending, -1);
        if (want < 0) want = df_target;
        df_apply(dm, (int)(want / 256), (int)(want % 256));
        return;
    }
    want = InterlockedExchange(&df_pending, -1);
    if (want >= 0 && want / 256 < DF_TABS && (want / 256 != df_view_tab || want % 256 != df_view_page || df_view_home)) {
        if (state == 1 && !dm[DM_CHANGED]) {
            df_target = (int)want;
            df_fading = dm;
            ((DfFadeOutFn)RVA(0x140288890))(7);
        } else {
            InterlockedCompareExchange(&df_pending, want, -1);        /* try again next update */
        }
    }
}

static uint64_t dm_update_hook(uint8_t *dm)
{
    GUARDED("deck filter update", df_on_update(dm));
    GUARDED("sealed: pack opening", sl_on_menu_update(dm));   /* v10.6.71 sealed.c: the pack opening's steps */
    return dm_update_orig(dm);
}

static void *dm_dtor_hook(uint8_t *dm, uint32_t flags)
{
    GUARDED("deck filter close",
            if (df_view_on && dm == df_owner) df_close_view();
            if (df_fading == dm) df_fading = NULL;
            if (df_menu == dm) df_menu = NULL;
            cf_menu_closed(dm));                    /* v10.6.66 clanfmt.c: a One Clan room's picker */
    return dm_dtor_orig(dm, flags);
}

/* v10.6.19: after the deck editor saves a new / edited / copied deck (DeckMenu state 2, and state 6's
 * new deck) the game sorts the list with that deck first (menu::DeckList 0x14036D690(list, slot) ->
 * 0x14036D980: qsort by used, then "is that slot", then old slot; the sorted rows are written back to
 * the slots and the selected ints follow). The plain game shows it at the top; the library used to
 * take the moved deck for a new one and put it after the tab's last deck. Now the view is folded in
 * right there with slot 0 sent to the front of the library (top of ALL and of its own tab), and the
 * view's ids follow the slots. dm = the DeckMenu (list - DM_CACHE); NULL in the self test. */
static void df_promoted(uint8_t *dm)
{
    uint8_t *live = df_live();
    uint32_t ids[DF_SLOTS];
    if (!df_lib_ready || !df_view_on || dm != df_owner || !df_used(live)) return;
    if (df_lib_merge(&df_lib, live, df_vids, 0, ids) < 0) elog("deck library: FULL, new decks beyond it were not kept");
    memcpy(df_vids, ids, sizeof df_vids);
    df_refresh_counts();
    elog("deck library: the deck the game put first is first in the library now, %d deck(s)", df_lib.n);
}

typedef void (*DfSortFn)(uint8_t *list, int first);
typedef uint64_t (*DfRowsFn)(uint8_t *list);
static int df_promote_replaced;

/* 0x14036D690 fully replaced: its 27 bytes are "sort(list, slot); jmp rows(list)" */
static uint64_t df_promote_hook(uint8_t *list, int slot)
{
    uint64_t r;
    ((DfSortFn)RVA(0x14036d980))(list, slot);
    r = ((DfRowsFn)RVA(0x14036dcf0))(list);
    GUARDED("deck filter put first", df_promoted(list - DM_CACHE));
    return r;
}

/* every save of the main body: the slots written are the home decks, the library goes to disk */
static void df_on_save(uint8_t *body, uint32_t size)
{
    uint8_t *live = df_live(), *decks;
    uint32_t ids[DF_SLOTS];
    if (size != DF_BODY || !body) return;
    decks = body + DF_BODYOFF;
    if (memcmp(decks, live, DF_ARRAY + DF_SEL * 4) != 0) {
        elog("deck library: a save body that is not the live deck slots, left alone");
        return;
    }
    if (!df_lib_ready && !df_view_on) df_lib_ensure(live);   /* may note start-up leftovers (df_doom_req) */
    if (!df_lib_ready) return;
    if (df_view_on) {
        if (!df_lib_copy(&df_tmp_lib, &df_lib)) return;
        df_lib_merge(&df_tmp_lib, live, df_vids, -1, NULL);
        if (df_doom_req) df_doom_remove(&df_tmp_lib);      /* v10.6.72: going at the next switch / close: not saved */
        df_lib_home(&df_tmp_lib, decks, ids);
        if (df_lib_disk) df_lib_write(&df_tmp_lib, ids, df_slots_hash(decks));
        elog("deck library: save gets the home decks, library %d deck(s) (view %s on screen)", df_tmp_lib.n,
             g_df_tabs[df_view_tab].name);
    } else {
        if (df_lib_link(&df_lib, live, df_home_ids, df_home_ids))
            elog("deck library: decks the game added outside a deck list are now in the library");
        if (df_doom_req && df_purge_home("at a save") > 0)  /* v10.6.72: start-up leftovers, first load at this save */
            memcpy(decks, live, DF_ARRAY + DF_SEL * 4);     /* the save gets the slots as they are now (checksummed after) */
        if (df_lib_disk) df_lib_write(&df_lib, df_home_ids, df_slots_hash(live));
        elog("deck library: saved, %d deck(s)", df_lib.n);
    }
}

static void cksum_hook(uint8_t *body, uint32_t size)
{
    GUARDED("deck filter save", df_on_save(body, size));
    cksum_orig(body, size);
}

/* ---- data.lpkg reader (index: LCD1 = "LCD1", u32 raw size, zlib) ------------------------------ */

typedef struct DfInf {
    const uint8_t *in; size_t inlen, inpos;
    uint8_t *out; size_t outlen, outpos;
    uint32_t bitbuf; int bitcnt, err;
} DfInf;
typedef struct DfHuff { int16_t count[16], symbol[288]; } DfHuff;

static int df_bits(DfInf *s, int need)
{
    uint64_t val = s->bitbuf;
    while (s->bitcnt < need) {
        if (s->inpos >= s->inlen) { s->err = 1; return 0; }
        val |= (uint64_t)s->in[s->inpos++] << s->bitcnt;
        s->bitcnt += 8;
    }
    s->bitbuf = (uint32_t)(val >> need);
    s->bitcnt -= need;
    return (int)(val & ((1u << need) - 1));
}

static int df_stored(DfInf *s)
{
    size_t len;
    s->bitbuf = 0;
    s->bitcnt = 0;
    if (s->inpos + 4 > s->inlen) return -1;
    len = s->in[s->inpos] | (s->in[s->inpos + 1] << 8);
    if ((s->in[s->inpos + 2] ^ 0xFF) != (len & 0xFF) || (s->in[s->inpos + 3] ^ 0xFF) != (len >> 8)) return -2;
    s->inpos += 4;
    if (s->inpos + len > s->inlen || s->outpos + len > s->outlen) return -3;
    memcpy(s->out + s->outpos, s->in + s->inpos, len);
    s->inpos += len;
    s->outpos += len;
    return 0;
}

static int df_decode(DfInf *s, const DfHuff *h)
{
    int len, code = 0, first = 0, index = 0, count;
    for (len = 1; len < 16; len++) {
        code |= df_bits(s, 1);
        if (s->err) return -1;
        count = h->count[len];
        if (code - count < first) return h->symbol[index + (code - first)];
        index += count;
        first += count;
        first <<= 1;
        code <<= 1;
    }
    return -10;
}

static int df_construct(DfHuff *h, const int16_t *length, int n)
{
    int sym, len, left;
    int16_t offs[16];
    for (len = 0; len < 16; len++) h->count[len] = 0;
    for (sym = 0; sym < n; sym++) h->count[length[sym]]++;
    if (h->count[0] == n) return 0;
    left = 1;
    for (len = 1; len < 16; len++) {
        left <<= 1;
        left -= h->count[len];
        if (left < 0) return left;
    }
    offs[1] = 0;
    for (len = 1; len < 15; len++) offs[len + 1] = (int16_t)(offs[len] + h->count[len]);
    for (sym = 0; sym < n; sym++)
        if (length[sym] != 0) h->symbol[offs[length[sym]]++] = (int16_t)sym;
    return left;
}

static int df_codes(DfInf *s, const DfHuff *lencode, const DfHuff *distcode)
{
    static const int16_t lbase[29] = {3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59,
                                      67, 83, 99, 115, 131, 163, 195, 227, 258};
    static const int16_t lext[29] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0};
    static const int16_t dbase[30] = {1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769,
                                      1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577};
    static const int16_t dext[30] = {0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11,
                                     12, 12, 13, 13};
    for (;;) {
        int symbol = df_decode(s, lencode), len, ds;
        size_t dist;
        if (symbol < 0) return symbol;
        if (symbol == 256) return 0;
        if (symbol < 256) {
            if (s->outpos >= s->outlen) return 2;
            s->out[s->outpos++] = (uint8_t)symbol;
            continue;
        }
        symbol -= 257;
        if (symbol >= 29) return -10;
        len = lbase[symbol] + df_bits(s, lext[symbol]);
        ds = df_decode(s, distcode);
        if (ds < 0) return ds;
        if (ds >= 30) return -11;
        dist = (size_t)(dbase[ds] + df_bits(s, dext[ds]));
        if (s->err || dist > s->outpos) return -11;
        if (s->outpos + (size_t)len > s->outlen) return 2;
        while (len--) { s->out[s->outpos] = s->out[s->outpos - dist]; s->outpos++; }
    }
}

static int df_fixed(DfInf *s)
{
    static int built;
    static DfHuff lencode, distcode;
    if (!built) {
        int16_t lengths[288];
        int sym;
        for (sym = 0; sym < 144; sym++) lengths[sym] = 8;
        for (; sym < 256; sym++) lengths[sym] = 9;
        for (; sym < 280; sym++) lengths[sym] = 7;
        for (; sym < 288; sym++) lengths[sym] = 8;
        df_construct(&lencode, lengths, 288);
        for (sym = 0; sym < 30; sym++) lengths[sym] = 5;
        df_construct(&distcode, lengths, 30);
        built = 1;
    }
    return df_codes(s, &lencode, &distcode);
}

static int df_dynamic(DfInf *s)
{
    static const int16_t order[19] = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15};
    int nlen, ndist, ncode, index, err;
    int16_t lengths[320];
    DfHuff lencode, distcode;
    nlen = df_bits(s, 5) + 257;
    ndist = df_bits(s, 5) + 1;
    ncode = df_bits(s, 4) + 4;
    if (s->err || nlen > 286 || ndist > 30) return -3;
    for (index = 0; index < ncode; index++) lengths[order[index]] = (int16_t)df_bits(s, 3);
    for (; index < 19; index++) lengths[order[index]] = 0;
    if (df_construct(&lencode, lengths, 19) != 0) return -4;
    index = 0;
    while (index < nlen + ndist) {
        int symbol = df_decode(s, &lencode), len = 0;
        if (symbol < 0) return symbol;
        if (symbol < 16) { lengths[index++] = (int16_t)symbol; continue; }
        if (symbol == 16) {
            if (index == 0) return -5;
            len = lengths[index - 1];
            symbol = 3 + df_bits(s, 2);
        } else if (symbol == 17) symbol = 3 + df_bits(s, 3);
        else symbol = 11 + df_bits(s, 7);
        if (s->err || index + symbol > nlen + ndist) return -6;
        while (symbol--) lengths[index++] = (int16_t)len;
    }
    if (lengths[256] == 0) return -9;
    err = df_construct(&lencode, lengths, nlen);
    if (err < 0 || (err > 0 && nlen - lencode.count[0] != 1)) return -7;
    err = df_construct(&distcode, lengths + nlen, ndist);
    if (err < 0 || (err > 0 && ndist - distcode.count[0] != 1)) return -8;
    return df_codes(s, &lencode, &distcode);
}

/* raw deflate -> bytes written, or -1 */
static long long df_inflate(const uint8_t *src, size_t slen, uint8_t *dst, size_t dlen)
{
    DfInf s;
    int last, type, err;
    memset(&s, 0, sizeof s);
    s.in = src; s.inlen = slen; s.out = dst; s.outlen = dlen;
    do {
        last = df_bits(&s, 1);
        type = df_bits(&s, 2);
        if (s.err) return -1;
        err = type == 0 ? df_stored(&s) : type == 1 ? df_fixed(&s) : type == 2 ? df_dynamic(&s) : -1;
        if (err != 0 || s.err) return -1;
    } while (!last);
    return (long long)s.outpos;
}

static uint32_t df_crc_tab[256];
static uint32_t df_crc(const char *p, size_t n)     /* CRC32 table walk seeded with the length, no xor */
{
    uint32_t h = (uint32_t)n;
    size_t i;
    if (!df_crc_tab[1]) {
        uint32_t k, c, b;
        for (k = 0; k < 256; k++) {
            for (c = k, b = 0; b < 8; b++) c = c & 1 ? (c >> 1) ^ 0xEDB88320u : c >> 1;
            df_crc_tab[k] = c;
        }
    }
    for (i = 0; i < n; i++) h = df_crc_tab[(h ^ (uint8_t)p[i]) & 0xFF] ^ (h >> 8);
    return h;
}

static void df_path_hash(const char *path, uint32_t *h1, uint32_t *h2)
{
    char norm[512], *base, *dot;
    size_t n = 0, i;
    for (i = 0; path[i] && n < sizeof norm - 1; i++) {
        char c = path[i] == '\\' ? '/' : (char)tolower((unsigned char)path[i]);
        if (c == '/' && n > 0 && norm[n - 1] == '/') continue;
        norm[n++] = c;
    }
    norm[n] = 0;
    base = norm;
    if (base[0] == '.' && base[1] == '/') base += 2;
    else if (base[0] == '/') base++;
    *h1 = df_crc(base, strlen(base));
    {
        char *slash = strrchr(base, '/');
        char tmp[256];
        strncpy_s(tmp, sizeof tmp, slash ? slash + 1 : base, _TRUNCATE);
        dot = strrchr(tmp, '.');
        if (dot) *dot = 0;
        *h2 = df_crc(tmp, strlen(tmp));
    }
}

static char df_app_dir[MAX_PATH];                   /* ...\VGDD2\app\ */
static uint8_t *df_index;                           /* "LCAC", version, count, packs, 32-byte entries */
static uint32_t df_index_n;

static uint8_t *df_file_read(const char *path, uint64_t off, size_t size, size_t *got)
{
    HANDLE h = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, 0, NULL);
    uint8_t *buf = NULL;
    LARGE_INTEGER li, fs;
    DWORD r = 0;
    *got = 0;
    if (h == INVALID_HANDLE_VALUE) return NULL;
    if (size == 0) {
        if (!GetFileSizeEx(h, &fs) || fs.QuadPart > 0x40000000) { CloseHandle(h); return NULL; }
        size = (size_t)fs.QuadPart;
    }
    li.QuadPart = (LONGLONG)off;
    buf = (uint8_t *)malloc(size ? size : 1);
    if (buf && SetFilePointerEx(h, li, NULL, FILE_BEGIN) && ReadFile(h, buf, (DWORD)size, &r, NULL) && r == size) *got = size;
    else { free(buf); buf = NULL; }
    CloseHandle(h);
    return buf;
}

/* LCD1 container -> plain bytes (takes ownership of data) */
static uint8_t *df_unpack(uint8_t *data, size_t size, size_t *out)
{
    uint32_t raw;
    uint8_t *buf;
    if (size < 10 || memcmp(data, "LCD1", 4) != 0) { *out = size; return data; }
    raw = *(uint32_t *)(data + 4);
    buf = (uint8_t *)malloc(raw ? raw : 1);
    if (!buf || df_inflate(data + 10, size - 10, buf, raw) != (long long)raw) {   /* zlib: skip the 2-byte header */
        free(buf);
        free(data);
        *out = 0;
        return NULL;
    }
    free(data);
    *out = raw;
    return buf;
}

static int df_find_app_dir(void)
{
    char path[MAX_PATH];
    int up;
    if (df_app_dir[0]) return 1;
    if (!GetModuleFileNameA((HMODULE)g_base, path, MAX_PATH)) return 0;
    for (up = 0; up < 4; up++) {
        char *slash = strrchr(path, '\\'), test[MAX_PATH];
        if (!slash) return 0;
        *slash = 0;
        sprintf_s(test, MAX_PATH, "%s\\app\\data.lpkg", path);
        if (GetFileAttributesA(test) != INVALID_FILE_ATTRIBUTES) {
            sprintf_s(df_app_dir, MAX_PATH, "%s\\app\\", path);
            return 1;
        }
    }
    return 0;
}

static int df_archive_open(void)
{
    char path[MAX_PATH];
    size_t got, raw;
    uint8_t *data;
    if (df_index) return 1;
    if (!df_find_app_dir()) { elog("deck filter: app\\data.lpkg not found"); return 0; }
    sprintf_s(path, MAX_PATH, "%sdata.lpkg", df_app_dir);
    data = df_file_read(path, 0, 0, &got);
    if (!data) { elog("deck filter: cannot read %s", path); return 0; }
    data = df_unpack(data, got, &raw);
    if (!data || raw < 16 || memcmp(data, "LCAC", 4) != 0 || *(uint32_t *)(data + 4) != 0x82 ||
        16 + (size_t)*(uint32_t *)(data + 8) * 32 > raw) {
        elog("deck filter: unexpected archive index");
        free(data);
        return 0;
    }
    df_index = data;
    df_index_n = *(uint32_t *)(data + 8);
    return 1;
}

static uint8_t *df_archive_read(const char *name, size_t *size)
{
    uint32_t h1, h2, lo = 0, hi;
    char path[MAX_PATH];
    *size = 0;
    if (!df_archive_open()) return NULL;
    df_path_hash(name, &h1, &h2);
    hi = df_index_n;
    while (lo < hi) {                               /* entries sorted by (h1, h2) */
        uint32_t mid = (lo + hi) / 2;
        const uint8_t *e = df_index + 16 + (size_t)mid * 32;
        uint32_t a = *(const uint32_t *)e, b = *(const uint32_t *)(e + 4);
        if (a < h1 || (a == h1 && b < h2)) lo = mid + 1;
        else hi = mid;
    }
    if (lo < df_index_n) {
        const uint8_t *e = df_index + 16 + (size_t)lo * 32;
        if (*(const uint32_t *)e == h1 && *(const uint32_t *)(e + 4) == h2) {
            size_t got;
            uint8_t *data;
            sprintf_s(path, MAX_PATH, "%sdata.lpkg.%u", df_app_dir, *(const uint32_t *)(e + 8));
            data = df_file_read(path, *(const uint64_t *)(e + 16), (size_t)*(const uint64_t *)(e + 24), &got);
            if (data) return df_unpack(data, got, size);
        }
    }
    elog("deck filter: %s not in the archive", name);
    return NULL;
}

/* 2NBF texture container: page `name` (a DDS file) */
static const uint8_t *df_nbf_page(const uint8_t *nbf, size_t size, const char *name, size_t *psize)
{
    uint32_t n, hdr, i;
    if (!nbf || size < 16 || memcmp(nbf, "2NBF", 4) != 0) return NULL;
    n = *(const uint32_t *)(nbf + 4);
    hdr = *(const uint32_t *)(nbf + 8);
    for (i = 0; i < n && 0x10 + 0x8C * (size_t)(i + 1) <= size; i++) {
        const uint8_t *e = nbf + 0x10 + 0x8C * (size_t)i;
        if (_strnicmp((const char *)e, name, 0x80) == 0) {
            uint32_t off = *(const uint32_t *)(e + 0x80), sz = *(const uint32_t *)(e + 0x88);
            if ((size_t)hdr + off + sz > size) return NULL;
            *psize = sz;
            return nbf + hdr + off;
        }
    }
    return NULL;
}

/* ---- overlay drawing ------------------------------------------------------------------------ */

typedef struct DfVtx { float x, y, u, v; uint32_t c; } DfVtx;
typedef struct DfCmd { ID3D11ShaderResourceView *srv; int ps, first, count; } DfCmd;
typedef struct DfGlyph { float x, y, w, adv; } DfGlyph;
#define DF_MAXV 12288
#define DF_RGBA(r, g, b, a) ((uint32_t)(r) | ((uint32_t)(g) << 8) | ((uint32_t)(b) << 16) | ((uint32_t)(a) << 24))
#define DF_FONT_W 1024
#define DF_FONT_H 512
#define DF_CELL 64                                  /* glyph cell height in the font texture */
#define DF_ICONS 12                                 /* 256 x 256 cells in a 1024 x 1024 atlas */

static DfVtx df_v[DF_MAXV];
static int df_nv;
static DfCmd df_cmd[512];
static int df_ncmd;
static float df_W, df_H, df_s, df_ox, df_oy;        /* target size; 1920 x 1080 reference -> pixels */
static DfGlyph df_glyph[96];

static ID3D11Device *df_dev;
static ID3D11DeviceContext *df_ctx;
static ID3D11VertexShader *df_vs;
static ID3D11PixelShader *df_ps[2];                 /* 0: alpha from .r (text, solid), 1: rgba (icons) */
static ID3D11InputLayout *df_il;
static ID3D11Buffer *df_vb;
static ID3D11SamplerState *df_samp;
static ID3D11BlendState *df_blend;
static ID3D11RasterizerState *df_rast;
static ID3D11DepthStencilState *df_dss;
static ID3D11ShaderResourceView *df_white, *df_font, *df_icons;
static int df_gpu_failed, df_icons_tried;

/* v10.6.52: text with letters the font atlas does not have (player names in Japanese, Thai, Korean, Chinese...):
   Uniscribe lays the whole string out once (font fallback, complex scripts) into its own coverage texture, cached
   by the string. Before, every byte past ASCII was drawn as '?'. */
#include <usp10.h>
#pragma comment(lib, "usp10.lib")
#define DF_UTEXT 48
typedef struct DfUText { char s[160]; ID3D11ShaderResourceView *srv; int bw; float adv; ULONGLONG used; } DfUText;
static DfUText df_utext[DF_UTEXT];
static wchar_t df_face[64];                         /* the atlas font (df_make_font) */
static int df_face_weight = FW_SEMIBOLD;

static const GUID df_IID_Device = {0xdb6f6ddb, 0xac77, 0x4e88, {0x82, 0x53, 0x81, 0x9d, 0xf9, 0xbb, 0xf1, 0x40}};
static const GUID df_IID_Tex2D = {0x6f15aaf2, 0xd208, 0x4e89, {0x9a, 0xb4, 0x48, 0x95, 0x35, 0xd3, 0x4f, 0x9c}};

#define DF_REL(p) do { if (p) { (p)->lpVtbl->Release(p); (p) = NULL; } } while (0)

static void df_release_gpu(void)
{
    int i;
    for (i = 0; i < DF_UTEXT; i++) { DF_REL(df_utext[i].srv); df_utext[i].used = 0; df_utext[i].s[0] = 0; }
    DF_REL(df_white); DF_REL(df_font); DF_REL(df_icons);
    DF_REL(df_vs); DF_REL(df_ps[0]); DF_REL(df_ps[1]); DF_REL(df_il); DF_REL(df_vb); DF_REL(df_samp);
    DF_REL(df_blend); DF_REL(df_rast); DF_REL(df_dss);
    DF_REL(df_ctx); DF_REL(df_dev);
    df_icons_tried = 0;
}

static void df_push(ID3D11ShaderResourceView *srv, int ps, const DfVtx *v, int n)
{
    if (df_nv + n > DF_MAXV) return;
    if (df_ncmd == 0 || df_cmd[df_ncmd - 1].srv != srv || df_cmd[df_ncmd - 1].ps != ps) {
        if (df_ncmd >= (int)(sizeof df_cmd / sizeof df_cmd[0])) return;
        df_cmd[df_ncmd].srv = srv; df_cmd[df_ncmd].ps = ps;
        df_cmd[df_ncmd].first = df_nv; df_cmd[df_ncmd].count = 0;
        df_ncmd++;
    }
    memcpy(df_v + df_nv, v, n * sizeof *v);
    df_nv += n;
    df_cmd[df_ncmd - 1].count += n;
}

static DfVtx df_pt(float x, float y, float u, float v, uint32_t c)   /* reference coords -> NDC */
{
    DfVtx o;
    o.x = (df_ox + x * df_s) / df_W * 2.0f - 1.0f;
    o.y = 1.0f - (df_oy + y * df_s) / df_H * 2.0f;
    o.u = u; o.v = v; o.c = c;
    return o;
}

static uint32_t df_lerp(uint32_t a, uint32_t b, float t)
{
    uint32_t o = 0;
    int i;
    if (t < 0) t = 0;
    if (t > 1) t = 1;
    for (i = 0; i < 32; i += 8) {
        float x = (float)((a >> i) & 0xFF), y = (float)((b >> i) & 0xFF);
        o |= (uint32_t)(x + (y - x) * t + 0.5f) << i;
    }
    return o;
}

static uint32_t df_fade(uint32_t c, float a)
{
    return (c & 0x00FFFFFFu) | ((uint32_t)(((c >> 24) & 0xFF) * a) << 24);
}

/* convex polygon, colour graded from ctop (at y0) to cbot (at y1) */
static void df_poly(const float *xy, int n, uint32_t ctop, uint32_t cbot, float y0, float y1)
{
    DfVtx v[3];
    int i;
    for (i = 1; i + 1 < n; i++) {
        int k[3] = {0, i, i + 1}, j;
        for (j = 0; j < 3; j++) {
            float y = xy[2 * k[j] + 1];
            v[j] = df_pt(xy[2 * k[j]], y, 0.5f, 0.5f, df_lerp(ctop, cbot, y1 > y0 ? (y - y0) / (y1 - y0) : 0));
        }
        df_push(df_white, 0, v, 3);
    }
}

static void df_rect(float x0, float y0, float x1, float y1, uint32_t ctop, uint32_t cbot)
{
    float xy[8] = {x0, y0, x1, y0, x1, y1, x0, y1};
    df_poly(xy, 4, ctop, cbot, y0, y1);
}

static void df_line(float x0, float y0, float x1, float y1, float w, uint32_t c)
{
    float dx = x1 - x0, dy = y1 - y0, len = sqrtf(dx * dx + dy * dy), nx, ny;
    DfVtx v[6];
    if (len <= 0) return;
    nx = -dy / len * w * 0.5f; ny = dx / len * w * 0.5f;
    v[0] = df_pt(x0 + nx, y0 + ny, .5f, .5f, c); v[1] = df_pt(x1 + nx, y1 + ny, .5f, .5f, c);
    v[2] = df_pt(x1 - nx, y1 - ny, .5f, .5f, c); v[3] = v[0]; v[4] = v[2];
    v[5] = df_pt(x0 - nx, y0 - ny, .5f, .5f, c);
    df_push(df_white, 0, v, 6);
}

static void df_outline(const float *xy, int n, float w, uint32_t c)
{
    int i;
    for (i = 0; i < n; i++) {
        int j = (i + 1) % n;
        df_line(xy[2 * i], xy[2 * i + 1], xy[2 * j], xy[2 * j + 1], w, c);
    }
}

static ID3D11ShaderResourceView *df_make_tex(int w, int h, DXGI_FORMAT fmt, const void *px, UINT pitch, int mips);

static int df_ascii(const char *s)
{
    for (; *s; s++) if ((unsigned char)*s >= 0x80) return 0;
    return 1;
}

/* the cached texture of a non-ASCII UTF-8 string (render thread only); NULL = draw it the old way */
static DfUText *df_utext_get(const char *s)
{
    wchar_t w[160];
    int i, n, slot = 0, bw;
    ULONGLONG now = GetTickCount64();
    HDC dc;
    HFONT font, oldf = NULL;
    HBITMAP bmp;
    BITMAPINFO bi;
    void *bits = NULL;
    SCRIPT_STRING_ANALYSIS ssa = NULL;
    const SIZE *sz;
    DfUText *e;
    if (!df_dev || strlen(s) >= sizeof df_utext[0].s) return NULL;
    for (i = 0; i < DF_UTEXT; i++)
        if (df_utext[i].used && !strcmp(df_utext[i].s, s)) { df_utext[i].used = now; return df_utext[i].srv ? &df_utext[i] : NULL; }
    n = MultiByteToWideChar(CP_UTF8, 0, s, -1, w, 160);      /* broken UTF-8 -> U+FFFD, never a failure */
    if (n <= 1) return NULL;
    n--;
    for (i = 1; i < DF_UTEXT; i++) if (df_utext[i].used < df_utext[slot].used) slot = i;   /* empty or least used */
    e = &df_utext[slot];
    DF_REL(e->srv);
    strcpy_s(e->s, sizeof e->s, s);
    e->used = now;                                            /* a failure is cached too: not retried every frame */
    e->bw = 0; e->adv = 0;
    dc = CreateCompatibleDC(NULL);
    if (!dc) return NULL;
    font = CreateFontW(-50, 0, 0, 0, df_face_weight, 0, 0, 0, DEFAULT_CHARSET, OUT_TT_PRECIS, CLIP_DEFAULT_PRECIS,
                       ANTIALIASED_QUALITY, DEFAULT_PITCH, df_face[0] ? df_face : NULL);
    if (font) oldf = (HFONT)SelectObject(dc, font);
    if (SUCCEEDED(ScriptStringAnalyse(dc, w, n, n * 3 / 2 + 16, -1, SSA_GLYPHS | SSA_FALLBACK | SSA_LINK, 0,
                                      NULL, NULL, NULL, NULL, NULL, &ssa)) && ssa && (sz = ScriptString_pSize(ssa)) != NULL) {
        bw = sz->cx + 12;
        if (bw > 4096) bw = 4096;
        memset(&bi, 0, sizeof bi);
        bi.bmiHeader.biSize = sizeof bi.bmiHeader; bi.bmiHeader.biWidth = bw; bi.bmiHeader.biHeight = -DF_CELL;
        bi.bmiHeader.biPlanes = 1; bi.bmiHeader.biBitCount = 32; bi.bmiHeader.biCompression = BI_RGB;
        bmp = CreateDIBSection(dc, &bi, DIB_RGB_COLORS, &bits, NULL, 0);
        if (bmp && bits) {
            HGDIOBJ oldb = SelectObject(dc, bmp);
            uint8_t *r8 = (uint8_t *)malloc((size_t)bw * DF_CELL);
            memset(bits, 0, (size_t)bw * DF_CELL * 4);
            SetTextColor(dc, RGB(255, 255, 255));
            SetBkMode(dc, TRANSPARENT);
            ScriptStringOut(ssa, 4, 2, 0, NULL, 0, 0, FALSE);   /* like the atlas glyphs: 4 px in, 2 px down */
            GdiFlush();
            if (r8) {
                for (i = 0; i < bw * DF_CELL; i++) r8[i] = ((uint8_t *)bits)[i * 4 + 1];   /* green = coverage */
                e->srv = df_make_tex(bw, DF_CELL, DXGI_FORMAT_R8_UNORM, r8, (UINT)bw, 1);
                free(r8);
            }
            e->bw = bw;
            e->adv = (float)sz->cx;
            SelectObject(dc, oldb);
        }
        if (bmp) DeleteObject(bmp);
    }
    if (ssa) ScriptStringFree(&ssa);
    if (oldf) SelectObject(dc, oldf);
    if (font) DeleteObject(font);
    DeleteDC(dc);
    return e->srv ? e : NULL;
}

static float df_text_w(const char *s, float h)
{
    float w = 0, k = h / DF_CELL;
    if (!df_ascii(s)) {
        DfUText *e = df_utext_get(s);
        if (e) return e->adv * k;
    }
    for (; *s; s++) {
        int i = (unsigned char)*s - 32;
        if (i < 0 || i >= 95) i = '?' - 32;
        w += df_glyph[i].adv * k;
    }
    return w;
}

/* text with its cell top at y, cell height h; align 0 left, 1 right of x, 2 centred on x */
static void df_text(float x, float y, float h, const char *s, uint32_t c, int align)
{
    float k = h / DF_CELL;
    if (!df_font) return;
    if (!df_ascii(s)) {                             /* v10.6.52: names in any language, one texture per string */
        DfUText *e = df_utext_get(s);
        if (e) {
            float gx, gw = e->bw * k;
            DfVtx v[6];
            if (align == 1) x -= e->adv * k;
            else if (align == 2) x -= e->adv * k / 2;
            gx = x - 4 * k;
            v[0] = df_pt(gx, y, 0, 0, c); v[1] = df_pt(gx + gw, y, 1, 0, c);
            v[2] = df_pt(gx + gw, y + h, 1, 1, c); v[3] = v[0]; v[4] = v[2];
            v[5] = df_pt(gx, y + h, 0, 1, c);
            df_push(e->srv, 0, v, 6);
            return;
        }
    }
    if (align == 1) x -= df_text_w(s, h);
    else if (align == 2) x -= df_text_w(s, h) / 2;
    for (; *s; s++) {
        int i = (unsigned char)*s - 32;
        const DfGlyph *g;
        if (i < 0 || i >= 95) i = '?' - 32;
        g = &df_glyph[i];
        if (*s != ' ') {
            float gx = x - 2 * k, gw = g->w * k;
            float u0 = g->x / DF_FONT_W, v0 = g->y / DF_FONT_H, u1 = (g->x + g->w) / DF_FONT_W, v1 = (g->y + DF_CELL) / DF_FONT_H;
            DfVtx v[6];
            v[0] = df_pt(gx, y, u0, v0, c); v[1] = df_pt(gx + gw, y, u1, v0, c);
            v[2] = df_pt(gx + gw, y + h, u1, v1, c); v[3] = v[0]; v[4] = v[2];
            v[5] = df_pt(gx, y + h, u0, v1, c);
            df_push(df_font, 0, v, 6);
        }
        x += g->adv * k;
    }
}

static void df_icon(int idx, float x, float y, float size, uint32_t c)
{
    float u0, v0, u1, v1;
    DfVtx v[6];
    if (!df_icons || idx < 0 || idx >= DF_ICONS) return;
    u0 = (idx % 4) * 0.25f; v0 = (idx / 4) * 0.25f; u1 = u0 + 0.25f; v1 = v0 + 0.25f;
    v[0] = df_pt(x, y, u0, v0, c); v[1] = df_pt(x + size, y, u1, v0, c);
    v[2] = df_pt(x + size, y + size, u1, v1, c); v[3] = v[0]; v[4] = v[2];
    v[5] = df_pt(x, y + size, u0, v1, c);
    df_push(df_icons, 1, v, 6);
}

/* ---- tab layout (reference 1920 x 1080; the deck grid starts at x ~ 149) ------------------------ */

#define DF_X0 10.0f
#define DF_X1 126.0f
#define DF_TILE_H 41.0f                             /* v10.6.77: 16 tiles + 2 headers end at y 970 (key hints at 986) */
static float df_tab_y0[DF_TABS], df_tab_y1[DF_TABS];

static void df_layout(void)
{
    float y = 148;
    int t;
    for (t = 0; t < DF_TABS; t++) {
        float h = (t == DF_STD || t == DF_VIN) ? 28.0f : DF_TILE_H;   /* 52 before ONE CLAN (v10.6.66), 48 before SNEAK PREVIEW, 44 before EXTREME */
        if (t == DF_STD || t == DF_VIN) y += 4;
        df_tab_y0[t] = y;
        df_tab_y1[t] = y + h;
        y += h + 6;
    }
}

static float df_pg_prev[4], df_pg_next[4];        /* page arrows in the header (x0, y0, x1, y1) */
#define DF_HIT_PREV 100
#define DF_HIT_NEXT 101

static int df_in(const float *r, float x, float y) { return r[2] > r[0] && x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]; }

static int df_hit(float x, float y)
{
    int t;
    if (df_in(df_pg_prev, x, y)) return DF_HIT_PREV;
    if (df_in(df_pg_next, x, y)) return DF_HIT_NEXT;
    if (x < DF_X0 || x > DF_X1) return -1;
    for (t = 0; t < DF_TABS; t++)
        if (y >= df_tab_y0[t] && y <= df_tab_y1[t]) return t;
    return -1;
}

/* outline of tab t grown by `grow`: a tile with its top-left corner cut (5 points), or for the
 * Standard / Vintage headers a strip with a slanted left edge (4 points); returns the point count */
static int df_shape(int t, float grow, float *xy)
{
    float x0 = DF_X0 - grow, x1 = DF_X1 + grow, y0 = df_tab_y0[t] - grow, y1 = df_tab_y1[t] + grow;
    if (t == DF_STD || t == DF_VIN) {
        xy[0] = x0 + 14; xy[1] = y0; xy[2] = x1; xy[3] = y0; xy[4] = x1; xy[5] = y1; xy[6] = x0; xy[7] = y1;
        return 4;
    }
    xy[0] = x0 + 10; xy[1] = y0; xy[2] = x1; xy[3] = y0; xy[4] = x1; xy[5] = y1;
    xy[6] = x0; xy[7] = y1; xy[8] = x0; xy[9] = y0 + 10;
    return 5;
}

static int df_hover = -1, df_press = -1;
static volatile int df_visible;
/* v10.4: other overlays (replay.c) share this renderer and window hook; their install sets these */
static int (*df_ext_visible)(void);                             /* anything to draw this frame? */
static void (*df_ext_ui)(void);                                 /* push quads (1920 x 1080 reference) */
static int (*df_ext_message)(UINT msg, WPARAM wp, LPARAM lp);   /* 1 = swallow the message */
static int df_draw_deck = 1;                                     /* df_render draws the tabs */

static int df_selected(void)                        /* tab shown or asked for */
{
    LONG p = df_pending;
    return p >= 0 && p / 256 < DF_TABS ? (int)(p / 256) : df_view_tab;
}

static int df_sel_page(void)
{
    LONG p = df_pending;
    return p >= 0 && p / 256 < DF_TABS ? (int)(p % 256) : df_view_page;
}

static void df_ui(void)
{
    int t, sel = df_selected();
    char buf[64];
    float xy[10];
    /* backing panel */
    df_rect(4, 140, 132, 1018, DF_RGBA(4, 8, 20, 150), DF_RGBA(4, 8, 20, 110));
    for (t = 0; t < DF_TABS; t++) {
        int header = t == DF_STD || t == DF_VIN, n = df_counts[t], on = t == sel, hot = t == df_hover;
        float y0 = df_tab_y0[t], y1 = df_tab_y1[t], cy = (y0 + y1) / 2;
        int np;
        if (on) {                                   /* red glow like the game's cursor frame */
            int g;
            for (g = 3; g >= 1; g--) {
                np = df_shape(t, 2.0f * g, xy);
                df_outline(xy, np, 2.5f, DF_RGBA(255, 30, 30, 34 * (4 - g)));
            }
        }
        np = df_shape(t, 0, xy);
        if (header) {
            uint32_t top = t == DF_STD ? DF_RGBA(82, 128, 238, 245) : DF_RGBA(232, 190, 56, 245);
            uint32_t bot = t == DF_STD ? DF_RGBA(28, 62, 156, 245) : DF_RGBA(126, 94, 14, 245);
            df_poly(xy, np, top, bot, y0, y1);
            df_outline(xy, np, on ? 2.0f : 1.0f, on ? DF_RGBA(255, 60, 60, 255) : hot ? DF_RGBA(235, 238, 245, 255) : DF_RGBA(0, 0, 0, 120));
            {
                const char *label = t == DF_STD ? "Standard" : "Vintage";
                float th = 30, need;
                sprintf_s(buf, sizeof buf, "%d", n);
                need = df_text_w(label, th) + 6 + df_text_w(buf, th);
                if (need > DF_X1 - 6 - (DF_X0 + 16)) th *= (DF_X1 - 6 - (DF_X0 + 16)) / need;
                df_text(DF_X0 + 16, y0 + 14 - th * 0.5f, th, label, DF_RGBA(255, 255, 255, 255), 0);
                df_text(DF_X1 - 6, y0 + 14 - th * 0.5f, th, buf, DF_RGBA(255, 255, 255, 215), 1);
            }
            continue;
        }
        df_poly(xy, np, on ? DF_RGBA(96, 18, 24, 240) : hot ? DF_RGBA(52, 56, 68, 240) : DF_RGBA(32, 35, 44, 235),
                on ? DF_RGBA(28, 6, 9, 240) : DF_RGBA(9, 10, 14, 235), y0, y1);
        df_outline(xy, np, on ? 2.0f : 1.2f,
                   on ? DF_RGBA(255, 52, 52, 255) : hot ? DF_RGBA(214, 218, 228, 255) : DF_RGBA(92, 98, 114, 255));
        /* v10.6.77: sizes follow the tile height (they were 46 / 44 / 42 for 44-pixel tiles) */
        if (t == DF_ALL) df_text(DF_X0 + 12, cy - 22, 43, "ALL", DF_RGBA(255, 255, 255, n ? 255 : 110), 0);
        else if (t == DF_CLAN) {                    /* two short lines where the emblem goes */
            df_text(DF_X0 + 29, cy - 20, 19, "ONE", DF_RGBA(255, 255, 255, n ? 255 : 110), 2);
            df_text(DF_X0 + 29, cy + 1, 19, "CLAN", DF_RGBA(255, 255, 255, n ? 255 : 110), 2);
        } else if (t == DF_SEAL) {                  /* v10.6.71: same two-line style */
            df_text(DF_X0 + 31, cy - 19, 17, "SNEAK", DF_RGBA(255, 255, 255, n ? 255 : 110), 2);
            df_text(DF_X0 + 31, cy + 1, 15, "PREVIEW", DF_RGBA(255, 255, 255, n ? 255 : 110), 2);
        } else if (t == DF_EXT) {                   /* v10.6.77: one word */
            df_text(DF_X0 + 31, cy - 10, 17, "EXTREME", DF_RGBA(255, 255, 255, n ? 255 : 110), 2);
        } else df_icon(g_df_tabs[t].icon, DF_X0 + 8, cy - 20.5f, 41, DF_RGBA(255, 255, 255, n ? 255 : 80));
        sprintf_s(buf, sizeof buf, "%d", n);
        df_text(DF_X1 - 8, cy - 20.5f, 39, buf, n ? DF_RGBA(242, 242, 248, 255) : DF_RGBA(105, 110, 124, 255), 1);
    }
    /* key hints: [Q] up, [E] down */
    {
        float y = 986;
        df_rect(16, y, 42, y + 26, DF_RGBA(240, 240, 244, 255), DF_RGBA(200, 202, 210, 255));
        df_text(29, y - 2, 30, "Q", DF_RGBA(16, 16, 20, 255), 2);
        xy[0] = 49; xy[1] = y + 20; xy[2] = 63; xy[3] = y + 20; xy[4] = 56; xy[5] = y + 6;
        df_poly(xy, 3, DF_RGBA(230, 230, 236, 255), DF_RGBA(230, 230, 236, 255), 0, 1);
        df_rect(76, y, 102, y + 26, DF_RGBA(240, 240, 244, 255), DF_RGBA(200, 202, 210, 255));
        df_text(89, y - 2, 30, "E", DF_RGBA(16, 16, 20, 255), 2);
        xy[0] = 109; xy[1] = y + 6; xy[2] = 123; xy[3] = y + 6; xy[4] = 116; xy[5] = y + 20;
        df_poly(xy, 3, DF_RGBA(230, 230, 236, 255), DF_RGBA(230, 230, 236, 255), 0, 1);
    }
    /* the tab shown, its deck count and page, in the header next to "DECK LIST" */
    {
        float x = 512, y = 44, h = 52, room, need, px;
        int page = df_sel_page(), pages = df_pages_of(df_counts[sel]);
        const char *name = g_df_tabs[sel].name;
        xy[0] = x - 4; xy[1] = y + 2; xy[2] = x + 4; xy[3] = y + 2; xy[4] = x - 2; xy[5] = y + 36; xy[6] = x - 10; xy[7] = y + 36;
        df_poly(xy, 4, DF_RGBA(255, 40, 40, 255), DF_RGBA(170, 16, 16, 255), y, y + 36);
        sprintf_s(buf, sizeof buf, "%d", df_counts[sel]);
        room = 786 - (x + 10) - (pages > 1 ? 124 : 0);
        need = df_text_w(name, h) + 10 + df_text_w(buf, h * 0.8f);
        if (need > room) h *= room / need;
        df_text(x + 10, y + 18 - h * 0.5f, h, name, DF_RGBA(255, 255, 255, 255), 0);
        px = x + 10 + df_text_w(name, h) + 10;
        df_text(px, y + 18 - h * 0.4f, h * 0.8f, buf, DF_RGBA(170, 176, 190, 255), 0);
        px += df_text_w(buf, h * 0.8f) + 16;
        memset(df_pg_prev, 0, sizeof df_pg_prev);
        memset(df_pg_next, 0, sizeof df_pg_next);
        if (pages > 1) {                            /* < 2/3 > */
            uint32_t on = DF_RGBA(255, 255, 255, 255), hot = DF_RGBA(255, 70, 70, 255);
            df_pg_prev[0] = px - 4; df_pg_prev[1] = y - 4; df_pg_prev[2] = px + 22; df_pg_prev[3] = y + 40;
            xy[0] = px + 16; xy[1] = y + 6; xy[2] = px + 16; xy[3] = y + 32; xy[4] = px + 2; xy[5] = y + 19;
            df_poly(xy, 3, df_hover == DF_HIT_PREV ? hot : on, df_hover == DF_HIT_PREV ? hot : on, 0, 1);
            sprintf_s(buf, sizeof buf, "%d/%d", page + 1, pages);
            df_text(px + 26, y - 2, 40, buf, DF_RGBA(255, 255, 255, 255), 0);
            px += 26 + df_text_w(buf, 40) + 6;
            df_pg_next[0] = px - 4; df_pg_next[1] = y - 4; df_pg_next[2] = px + 22; df_pg_next[3] = y + 40;
            xy[0] = px + 2; xy[1] = y + 6; xy[2] = px + 2; xy[3] = y + 32; xy[4] = px + 16; xy[5] = y + 19;
            df_poly(xy, 3, df_hover == DF_HIT_NEXT ? hot : on, df_hover == DF_HIT_NEXT ? hot : on, 0, 1);
        }
    }
    /* name of the hovered tab */
    if (df_hover >= 0 && df_hover < DF_TABS) {      /* (not for the page arrows) */
        const char *name = g_df_tabs[df_hover].name;
        float cy = (df_tab_y0[df_hover] + df_tab_y1[df_hover]) / 2, w = df_text_w(name, 40);
        df_rect(DF_X1 + 10, cy - 22, DF_X1 + 30 + w, cy + 22, DF_RGBA(10, 12, 18, 240), DF_RGBA(4, 5, 8, 240));
        xy[0] = DF_X1 + 10; xy[1] = cy - 22; xy[2] = DF_X1 + 30 + w; xy[3] = cy - 22;
        xy[4] = DF_X1 + 30 + w; xy[5] = cy + 22; xy[6] = DF_X1 + 10; xy[7] = cy + 22;
        df_outline(xy, 4, 1.2f, DF_RGBA(150, 156, 172, 255));
        df_text(DF_X1 + 20, cy - 21, 40, name, DF_RGBA(255, 255, 255, 255), 0);
    }
}

/* ---- GPU objects -------------------------------------------------------------------------------- */

static const char df_hlsl[] =
    "struct VI{float2 p:POSITION;float2 uv:TEXCOORD0;float4 c:COLOR0;};"
    "struct PI{float4 p:SV_POSITION;float2 uv:TEXCOORD0;float4 c:COLOR0;};"
    "Texture2D t:register(t0);SamplerState s:register(s0);"
    "PI vs(VI i){PI o;o.p=float4(i.p,0,1);o.uv=i.uv;o.c=i.c;return o;}"
    "float4 ps_a(PI i):SV_Target{return float4(i.c.rgb,i.c.a*t.Sample(s,i.uv).r);}"
    "float4 ps_rgba(PI i):SV_Target{return t.Sample(s,i.uv)*i.c;}";

typedef HRESULT(WINAPI *D3DCompileFn)(LPCVOID, SIZE_T, LPCSTR, const void *, void *, LPCSTR, LPCSTR, UINT, UINT,
                                      ID3DBlob **, ID3DBlob **);

static ID3D11ShaderResourceView *df_make_tex(int w, int h, DXGI_FORMAT fmt, const void *px, UINT pitch, int mips)
{
    D3D11_TEXTURE2D_DESC td;
    D3D11_SUBRESOURCE_DATA sd;
    ID3D11Texture2D *tex = NULL;
    ID3D11ShaderResourceView *srv = NULL;
    memset(&td, 0, sizeof td);
    td.Width = (UINT)w; td.Height = (UINT)h; td.MipLevels = mips ? 0 : 1; td.ArraySize = 1; td.Format = fmt;
    td.SampleDesc.Count = 1; td.Usage = D3D11_USAGE_DEFAULT;
    td.BindFlags = D3D11_BIND_SHADER_RESOURCE | (mips ? D3D11_BIND_RENDER_TARGET : 0);
    td.MiscFlags = mips ? D3D11_RESOURCE_MISC_GENERATE_MIPS : 0;
    sd.pSysMem = px; sd.SysMemPitch = pitch; sd.SysMemSlicePitch = 0;
    if (FAILED(df_dev->lpVtbl->CreateTexture2D(df_dev, &td, mips ? NULL : &sd, &tex)) || !tex) return NULL;
    df_dev->lpVtbl->CreateShaderResourceView(df_dev, (ID3D11Resource *)tex, NULL, &srv);
    if (srv && mips && px) {
        df_ctx->lpVtbl->UpdateSubresource(df_ctx, (ID3D11Resource *)tex, 0, NULL, px, pitch, 0);
        df_ctx->lpVtbl->GenerateMips(df_ctx, srv);
    }
    tex->lpVtbl->Release(tex);
    return srv;
}

/* glyphs 32..126 drawn white on black by GDI, one row of 64-pixel cells after another */
static void df_make_font(void)
{
    static const wchar_t *faces[] = {L"Bahnschrift SemiBold Condensed", L"Bahnschrift Condensed", L"Bahnschrift",
                                     L"Arial Narrow", L"Arial"};
    BITMAPINFO bi;
    void *bits = NULL;
    HDC dc = CreateCompatibleDC(NULL);
    HBITMAP bmp;
    HFONT font = NULL, oldf;
    uint8_t *r8;
    int i, x = 4, y = 4, f;
    wchar_t got[64];
    if (!dc) return;
    memset(&bi, 0, sizeof bi);
    bi.bmiHeader.biSize = sizeof bi.bmiHeader; bi.bmiHeader.biWidth = DF_FONT_W; bi.bmiHeader.biHeight = -DF_FONT_H;
    bi.bmiHeader.biPlanes = 1; bi.bmiHeader.biBitCount = 32; bi.bmiHeader.biCompression = BI_RGB;
    bmp = CreateDIBSection(dc, &bi, DIB_RGB_COLORS, &bits, NULL, 0);
    if (!bmp || !bits) { DeleteDC(dc); return; }
    SelectObject(dc, bmp);
    memset(bits, 0, DF_FONT_W * DF_FONT_H * 4);
    for (f = 0; f < (int)(sizeof faces / sizeof faces[0]); f++) {
        font = CreateFontW(-50, 0, 0, 0, f < 1 ? FW_NORMAL : FW_SEMIBOLD, 0, 0, 0, DEFAULT_CHARSET, OUT_TT_PRECIS,
                           CLIP_DEFAULT_PRECIS, ANTIALIASED_QUALITY, DEFAULT_PITCH, faces[f]);
        if (!font) continue;
        oldf = (HFONT)SelectObject(dc, font);
        if (GetTextFaceW(dc, 64, got) && _wcsicmp(got, faces[f]) == 0) break;
        SelectObject(dc, oldf);
        DeleteObject(font);
        font = NULL;
    }
    if (!font) {
        font = CreateFontW(-50, 0, 0, 0, FW_SEMIBOLD, 0, 0, 0, DEFAULT_CHARSET, OUT_TT_PRECIS, CLIP_DEFAULT_PRECIS,
                           ANTIALIASED_QUALITY, DEFAULT_PITCH, NULL);
        SelectObject(dc, font);
        got[0] = 0;
        GetTextFaceW(dc, 64, got);
    }
    elog("deck filter: font %ls", got);
    wcscpy_s(df_face, sizeof df_face / sizeof df_face[0], got);      /* v10.6.52: non-ASCII strings use it too */
    df_face_weight = f < 1 ? FW_NORMAL : FW_SEMIBOLD;
    SetTextColor(dc, RGB(255, 255, 255));
    SetBkMode(dc, TRANSPARENT);
    for (i = 0; i < 95; i++) {
        wchar_t ch = (wchar_t)(32 + i);
        SIZE sz;
        GetTextExtentPoint32W(dc, &ch, 1, &sz);
        if (x + sz.cx + 8 > DF_FONT_W) { x = 4; y += DF_CELL + 4; }
        if (y + DF_CELL > DF_FONT_H) break;
        TextOutW(dc, x + 2, y + 2, &ch, 1);
        df_glyph[i].x = (float)x; df_glyph[i].y = (float)y;
        df_glyph[i].w = (float)sz.cx + 4; df_glyph[i].adv = (float)sz.cx;
        x += sz.cx + 10;
    }
    GdiFlush();
    r8 = (uint8_t *)malloc(DF_FONT_W * DF_FONT_H);
    if (r8) {
        for (i = 0; i < DF_FONT_W * DF_FONT_H; i++) r8[i] = ((uint8_t *)bits)[i * 4 + 1];   /* green = coverage */
        df_font = df_make_tex(DF_FONT_W, DF_FONT_H, DXGI_FORMAT_R8_UNORM, r8, DF_FONT_W, 1);
        free(r8);
    }
    if (font) DeleteObject(font);
    DeleteObject(bmp);
    DeleteDC(dc);
}

/* DDS page -> texture (uncompressed 32-bit or BC1/BC3/BC7 behind a DX10 header) */
static ID3D11ShaderResourceView *df_dds(const uint8_t *dds, size_t size, int *w, int *h)
{
    DXGI_FORMAT fmt;
    const uint8_t *px;
    UINT pitch, rows, bpb = 0;
    if (!dds || size < 128 || memcmp(dds, "DDS ", 4) != 0) return NULL;
    *h = (int)*(const uint32_t *)(dds + 12);
    *w = (int)*(const uint32_t *)(dds + 16);
    if (memcmp(dds + 84, "DX10", 4) == 0) {
        if (size < 148) return NULL;
        fmt = (DXGI_FORMAT)*(const uint32_t *)(dds + 128);
        px = dds + 148;
    } else if (*(const uint32_t *)(dds + 88) == 32) {
        fmt = *(const uint32_t *)(dds + 92) == 0xFF ? DXGI_FORMAT_R8G8B8A8_UNORM : DXGI_FORMAT_B8G8R8A8_UNORM;
        px = dds + 128;
    } else return NULL;
    if (fmt == DXGI_FORMAT_BC7_UNORM || fmt == DXGI_FORMAT_BC7_UNORM_SRGB || fmt == DXGI_FORMAT_BC3_UNORM) bpb = 16;
    else if (fmt == DXGI_FORMAT_BC1_UNORM) bpb = 8;
    if (bpb) { pitch = (UINT)((*w + 3) / 4) * bpb; rows = (UINT)(*h + 3) / 4; }
    else if (fmt == DXGI_FORMAT_R8G8B8A8_UNORM || fmt == DXGI_FORMAT_B8G8R8A8_UNORM) { pitch = (UINT)*w * 4; rows = (UINT)*h; }
    else return NULL;
    if ((size_t)(px - dds) + (size_t)pitch * rows > size) return NULL;
    return df_make_tex(*w, *h, fmt, px, pitch, 0);
}

static void df_draw_cmds(void);
static void df_set_pipeline(ID3D11RenderTargetView *rtv, float w, float h);

/* v10.6.68: the vintage nations' own flags. modtool build-icons adds pages vflag01-06_mod_8888 (United
 * Sanctuary, Dragon Empire, Star Gate, Dark Zone, Magallanica, Zoo = icons 6-11) to the standalone icon.tpc:
 * 32-bit RGBA DDS, a 3:2 flag in a light frame (atlas.add_vintage_flags). Missing page = the clan emblem. */
static const char *const df_flag_pages[6] = {
    "vflag01_mod_8888.dds", "vflag02_mod_8888.dds", "vflag03_mod_8888.dds",
    "vflag04_mod_8888.dds", "vflag05_mod_8888.dds", "vflag06_mod_8888.dds"};
static const char *df_icon_file;                    /* preview only: read icon.tpc from this file */

/* Size of an uncompressed 32-bit DDS page that fits a flag icon (else 0): what df_dds reads, checked first
 * so a bad page falls back to the clan emblem. */
static int df_flag_size(const uint8_t *dds, size_t size, int *w, int *h)
{
    if (!dds || size < 128 || memcmp(dds, "DDS ", 4) != 0 || memcmp(dds + 84, "DX10", 4) == 0 ||
        *(const uint32_t *)(dds + 88) != 32) return 0;
    *h = (int)*(const uint32_t *)(dds + 12);
    *w = (int)*(const uint32_t *)(dds + 16);
    if (*w < 8 || *h < 8 || *w > 2048 || *h > 2048 || *h > *w) return 0;    /* a flag is wider than high */
    return 128 + (size_t)*w * *h * 4 <= size;
}

/* Nation emblems (pages nation01-06) and one clan emblem per vintage nation (Clan00/Clan01 pages; clan
 * emblem sprite = 84 + clan number), each drawn into a 256 x 256 cell of an RGBA atlas with mipmaps.
 * v10.6.68: a vintage nation's flag page, when there, replaces its clan emblem (fitted to the cell's width,
 * centred). */
static void df_make_icons(void)
{
    static const struct { const char *page; int x, y; } src[DF_ICONS] = {
        {"nation01_4444.dds", 0, 0}, {"nation02_4444.dds", 0, 0}, {"nation03_4444.dds", 0, 0},
        {"nation04_4444.dds", 0, 0}, {"nation05_4444.dds", 0, 0}, {"nation06_4444.dds", 0, 0},
        {"Clan00_4444.dds", 1536, 1536},             /* United Sanctuary: Royal Paladin */
        {"Clan00_4444.dds", 0, 0},                   /* Dragon Empire: Kagero */
        {"Clan00_4444.dds", 0, 1536},                /* Star Gate: Nova Grappler */
        {"Clan00_4444.dds", 1024, 512},              /* Dark Zone: Dark Irregulars */
        {"Clan00_4444.dds", 1536, 1024},             /* Magallanica: Aqua Force */
        {"Clan01_4444.dds", 1024, 512}};             /* Zoo: Great Nature */
    size_t size = 0, psize = 0;
    uint8_t *tpc;
    ID3D11Texture2D *atlas = NULL;
    ID3D11RenderTargetView *rtv = NULL;
    D3D11_TEXTURE2D_DESC td;
    int i, nflags = 0;
    df_icons_tried = 1;
    tpc = NULL;
    if (df_icon_file) {
        size_t got;
        tpc = df_file_read(df_icon_file, 0, 0, &got);
        if (tpc) tpc = df_unpack(tpc, got, &size);
    } else if (df_find_app_dir()) {
        /* ours (v10.6.89): the mod loader never changes app\data.lpkg; its preset puts the icon.tpc with the flag pages
         * (mods/shared/data/vintage_flags.tpc, build_text_icons.py) in modloader\cache\runtime, next to app\, where only
         * this engine reads it (v10.6.90: served to the game as ui/common/icon/icon.tpc, the title screen hung). Missing:
         * the archive's. */
        char path[MAX_PATH];
        size_t got, n = strlen(df_app_dir);
        if (n > 4 && n < MAX_PATH) {
            memcpy(path, df_app_dir, n - 4);              /* drop "app\" */
            strcpy_s(path + n - 4, MAX_PATH - (n - 4), "modloader\\cache\\runtime\\vintage_flags.tpc");
            tpc = df_file_read(path, 0, 0, &got);
            if (tpc) tpc = df_unpack(tpc, got, &size);
            if (tpc) elog("deck filter: vintage_flags.tpc from the mod loader's runtime (%u bytes)", (unsigned)size);
        }
    }
    if (!tpc) tpc = df_archive_read("ui/common/icon/icon.tpc", &size);
    if (!tpc) return;
    memset(&td, 0, sizeof td);
    td.Width = 1024; td.Height = 1024; td.MipLevels = 0; td.ArraySize = 1; td.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    td.SampleDesc.Count = 1; td.Usage = D3D11_USAGE_DEFAULT;
    td.BindFlags = D3D11_BIND_SHADER_RESOURCE | D3D11_BIND_RENDER_TARGET; td.MiscFlags = D3D11_RESOURCE_MISC_GENERATE_MIPS;
    if (SUCCEEDED(df_dev->lpVtbl->CreateTexture2D(df_dev, &td, NULL, &atlas)) && atlas) {
        D3D11_RENDER_TARGET_VIEW_DESC rd;
        float clear[4] = {0, 0, 0, 0};
        memset(&rd, 0, sizeof rd);
        rd.Format = DXGI_FORMAT_R8G8B8A8_UNORM; rd.ViewDimension = D3D11_RTV_DIMENSION_TEXTURE2D;
        df_dev->lpVtbl->CreateRenderTargetView(df_dev, (ID3D11Resource *)atlas, &rd, &rtv);
        df_dev->lpVtbl->CreateShaderResourceView(df_dev, (ID3D11Resource *)atlas, NULL, &df_icons);
        if (rtv && df_icons) {
            float sw = df_W, sh = df_H, ss = df_s, sx = df_ox, sy = df_oy;
            df_ctx->lpVtbl->ClearRenderTargetView(df_ctx, rtv, clear);
            df_W = 1024; df_H = 1024; df_s = 1; df_ox = 0; df_oy = 0;
            for (i = 0; i < DF_ICONS; i++) {
                const uint8_t *dds = NULL;
                int w = 0, h = 0, flag = 0;
                ID3D11ShaderResourceView *s;
                if (i >= 6) {                       /* v10.6.68: vintage nation flag */
                    dds = df_nbf_page(tpc, size, df_flag_pages[i - 6], &psize);
                    flag = df_flag_size(dds, dds ? psize : 0, &w, &h);
                    if (!flag) dds = NULL;
                }
                if (!dds) dds = df_nbf_page(tpc, size, src[i].page, &psize);
                s = df_dds(dds, psize, &w, &h);
                if (s) {
                    float cx = (float)(i % 4) * 256, cy = (float)(i / 4) * 256;
                    float u0 = (float)src[i].x / w, v0 = (float)src[i].y / h;     /* every emblem is 512 x 512 */
                    float u1 = u0 + 512.0f / w, v1 = v0 + 512.0f / h;
                    float y0 = cy + 4, y1 = cy + 252;
                    DfVtx v[6];
                    if (flag) {                     /* the whole page, 248 wide, centred in the cell */
                        float fh = 248.0f * h / w;
                        u0 = 0; v0 = 0; u1 = 1; v1 = 1;
                        y0 = cy + 128 - fh / 2; y1 = cy + 128 + fh / 2;
                    }
                    df_nv = 0; df_ncmd = 0;
                    v[0] = df_pt(cx + 4, y0, u0, v0, 0xFFFFFFFFu); v[1] = df_pt(cx + 252, y0, u1, v0, 0xFFFFFFFFu);
                    v[2] = df_pt(cx + 252, y1, u1, v1, 0xFFFFFFFFu); v[3] = v[0]; v[4] = v[2];
                    v[5] = df_pt(cx + 4, y1, u0, v1, 0xFFFFFFFFu);
                    df_push(s, 1, v, 6);
                    nflags += flag;
                    df_set_pipeline(rtv, 1024, 1024);
                    df_draw_cmds();
                    s->lpVtbl->Release(s);
                } else {
                    elog("deck filter: icon page %s missing or unreadable", src[i].page);
                }
            }
            df_ctx->lpVtbl->OMSetRenderTargets(df_ctx, 0, NULL, NULL);   /* unbind before reading it */
            df_ctx->lpVtbl->GenerateMips(df_ctx, df_icons);
            df_W = sw; df_H = sh; df_s = ss; df_ox = sx; df_oy = sy;
        }
        DF_REL(rtv);
        atlas->lpVtbl->Release(atlas);
    }
    free(tpc);
    df_nv = 0; df_ncmd = 0;
    elog("deck filter: emblems %s, %d vintage flag(s)", df_icons ? "loaded" : "NOT loaded", nflags);
}

static int df_gpu_init(ID3D11Device *dev)
{
    HMODULE dc = LoadLibraryA("d3dcompiler_47.dll");
    D3DCompileFn compile = dc ? (D3DCompileFn)GetProcAddress(dc, "D3DCompile") : NULL;
    ID3DBlob *vsb = NULL, *psb = NULL, *err = NULL;
    D3D11_INPUT_ELEMENT_DESC il[3];
    D3D11_BUFFER_DESC bd;
    D3D11_SAMPLER_DESC sm;
    D3D11_BLEND_DESC bl;
    D3D11_RASTERIZER_DESC rd;
    D3D11_DEPTH_STENCIL_DESC ds;
    uint8_t white = 255;
    int ok;
    df_dev = dev;
    dev->lpVtbl->AddRef(dev);
    dev->lpVtbl->GetImmediateContext(dev, &df_ctx);
    if (!compile) { elog("deck filter: d3dcompiler_47.dll not found, no tabs"); return 0; }
    if (FAILED(compile(df_hlsl, sizeof df_hlsl - 1, NULL, NULL, NULL, "vs", "vs_4_0", 0, 0, &vsb, &err))) {
        elog("deck filter: shader: %s", err ? (char *)err->lpVtbl->GetBufferPointer(err) : "?");
        DF_REL(err);
        return 0;
    }
    dev->lpVtbl->CreateVertexShader(dev, vsb->lpVtbl->GetBufferPointer(vsb), vsb->lpVtbl->GetBufferSize(vsb), NULL, &df_vs);
    memset(il, 0, sizeof il);
    il[0].SemanticName = "POSITION"; il[0].Format = DXGI_FORMAT_R32G32_FLOAT; il[0].AlignedByteOffset = 0;
    il[1].SemanticName = "TEXCOORD"; il[1].Format = DXGI_FORMAT_R32G32_FLOAT; il[1].AlignedByteOffset = 8;
    il[2].SemanticName = "COLOR"; il[2].Format = DXGI_FORMAT_R8G8B8A8_UNORM; il[2].AlignedByteOffset = 16;
    dev->lpVtbl->CreateInputLayout(dev, il, 3, vsb->lpVtbl->GetBufferPointer(vsb), vsb->lpVtbl->GetBufferSize(vsb), &df_il);
    DF_REL(vsb);
    if (SUCCEEDED(compile(df_hlsl, sizeof df_hlsl - 1, NULL, NULL, NULL, "ps_a", "ps_4_0", 0, 0, &psb, &err))) {
        dev->lpVtbl->CreatePixelShader(dev, psb->lpVtbl->GetBufferPointer(psb), psb->lpVtbl->GetBufferSize(psb), NULL, &df_ps[0]);
        DF_REL(psb);
    }
    DF_REL(err);
    if (SUCCEEDED(compile(df_hlsl, sizeof df_hlsl - 1, NULL, NULL, NULL, "ps_rgba", "ps_4_0", 0, 0, &psb, &err))) {
        dev->lpVtbl->CreatePixelShader(dev, psb->lpVtbl->GetBufferPointer(psb), psb->lpVtbl->GetBufferSize(psb), NULL, &df_ps[1]);
        DF_REL(psb);
    }
    DF_REL(err);
    memset(&bd, 0, sizeof bd);
    bd.ByteWidth = sizeof df_v; bd.Usage = D3D11_USAGE_DYNAMIC; bd.BindFlags = D3D11_BIND_VERTEX_BUFFER;
    bd.CPUAccessFlags = D3D11_CPU_ACCESS_WRITE;
    dev->lpVtbl->CreateBuffer(dev, &bd, NULL, &df_vb);
    memset(&sm, 0, sizeof sm);
    sm.Filter = D3D11_FILTER_MIN_MAG_MIP_LINEAR;
    sm.AddressU = sm.AddressV = sm.AddressW = D3D11_TEXTURE_ADDRESS_CLAMP;
    sm.MaxLOD = D3D11_FLOAT32_MAX;
    dev->lpVtbl->CreateSamplerState(dev, &sm, &df_samp);
    memset(&bl, 0, sizeof bl);
    bl.RenderTarget[0].BlendEnable = TRUE;
    bl.RenderTarget[0].SrcBlend = D3D11_BLEND_SRC_ALPHA; bl.RenderTarget[0].DestBlend = D3D11_BLEND_INV_SRC_ALPHA;
    bl.RenderTarget[0].BlendOp = D3D11_BLEND_OP_ADD;
    bl.RenderTarget[0].SrcBlendAlpha = D3D11_BLEND_ONE; bl.RenderTarget[0].DestBlendAlpha = D3D11_BLEND_INV_SRC_ALPHA;
    bl.RenderTarget[0].BlendOpAlpha = D3D11_BLEND_OP_ADD;
    bl.RenderTarget[0].RenderTargetWriteMask = D3D11_COLOR_WRITE_ENABLE_ALL;
    dev->lpVtbl->CreateBlendState(dev, &bl, &df_blend);
    memset(&rd, 0, sizeof rd);
    rd.FillMode = D3D11_FILL_SOLID; rd.CullMode = D3D11_CULL_NONE; rd.DepthClipEnable = TRUE;
    dev->lpVtbl->CreateRasterizerState(dev, &rd, &df_rast);
    memset(&ds, 0, sizeof ds);
    dev->lpVtbl->CreateDepthStencilState(dev, &ds, &df_dss);
    df_white = df_make_tex(1, 1, DXGI_FORMAT_R8_UNORM, &white, 1, 0);
    df_make_font();
    ok = df_vs && df_ps[0] && df_ps[1] && df_il && df_vb && df_samp && df_blend && df_rast && df_dss && df_white && df_font;
    elog("deck filter: renderer %s", ok ? "ready" : "FAILED");
    return ok;
}

static void df_set_pipeline(ID3D11RenderTargetView *rtv, float w, float h)
{
    ID3D11DeviceContext *c = df_ctx;
    D3D11_VIEWPORT vp;
    UINT stride = sizeof(DfVtx), off = 0;
    float bf[4] = {0, 0, 0, 0};
    vp.TopLeftX = 0; vp.TopLeftY = 0; vp.Width = w; vp.Height = h; vp.MinDepth = 0; vp.MaxDepth = 1;
    c->lpVtbl->RSSetViewports(c, 1, &vp);
    c->lpVtbl->RSSetState(c, df_rast);
    c->lpVtbl->OMSetRenderTargets(c, 1, &rtv, NULL);
    c->lpVtbl->OMSetBlendState(c, df_blend, bf, 0xFFFFFFFF);
    c->lpVtbl->OMSetDepthStencilState(c, df_dss, 0);
    c->lpVtbl->IASetInputLayout(c, df_il);
    c->lpVtbl->IASetVertexBuffers(c, 0, 1, &df_vb, &stride, &off);
    c->lpVtbl->IASetPrimitiveTopology(c, D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
    c->lpVtbl->VSSetShader(c, df_vs, NULL, 0);
    c->lpVtbl->GSSetShader(c, NULL, NULL, 0);
    c->lpVtbl->HSSetShader(c, NULL, NULL, 0);
    c->lpVtbl->DSSetShader(c, NULL, NULL, 0);
    c->lpVtbl->PSSetSamplers(c, 0, 1, &df_samp);
}

static void df_draw_cmds(void)
{
    D3D11_MAPPED_SUBRESOURCE m;
    int i;
    if (!df_nv) return;
    if (FAILED(df_ctx->lpVtbl->Map(df_ctx, (ID3D11Resource *)df_vb, 0, D3D11_MAP_WRITE_DISCARD, 0, &m))) return;
    memcpy(m.pData, df_v, df_nv * sizeof(DfVtx));
    df_ctx->lpVtbl->Unmap(df_ctx, (ID3D11Resource *)df_vb, 0);
    for (i = 0; i < df_ncmd; i++) {
        df_ctx->lpVtbl->PSSetShader(df_ctx, df_ps[df_cmd[i].ps], NULL, 0);
        df_ctx->lpVtbl->PSSetShaderResources(df_ctx, 0, 1, &df_cmd[i].srv);
        df_ctx->lpVtbl->Draw(df_ctx, (UINT)df_cmd[i].count, (UINT)df_cmd[i].first);
    }
}

/* the game's pipeline state around our drawing */
typedef struct DfState {
    UINT nvp, nsr;
    D3D11_VIEWPORT vp[D3D11_VIEWPORT_AND_SCISSORRECT_OBJECT_COUNT_PER_PIPELINE];
    D3D11_RECT sr[D3D11_VIEWPORT_AND_SCISSORRECT_OBJECT_COUNT_PER_PIPELINE];
    ID3D11RasterizerState *rs; ID3D11BlendState *bs; FLOAT bf[4]; UINT mask; ID3D11DepthStencilState *dss; UINT sref;
    ID3D11RenderTargetView *rtv[D3D11_SIMULTANEOUS_RENDER_TARGET_COUNT]; ID3D11DepthStencilView *dsv;
    ID3D11ShaderResourceView *srv; ID3D11SamplerState *samp;
    ID3D11VertexShader *vs; ID3D11PixelShader *ps; ID3D11GeometryShader *gs; ID3D11HullShader *hs; ID3D11DomainShader *ds;
    D3D11_PRIMITIVE_TOPOLOGY topo; ID3D11InputLayout *il; ID3D11Buffer *vb; UINT vbs, vbo; ID3D11Buffer *ib; DXGI_FORMAT ibf; UINT ibo;
} DfState;

static void df_backup(DfState *b)
{
    ID3D11DeviceContext *c = df_ctx;
    UINT n = 0;
    memset(b, 0, sizeof *b);
    b->nvp = b->nsr = D3D11_VIEWPORT_AND_SCISSORRECT_OBJECT_COUNT_PER_PIPELINE;
    c->lpVtbl->RSGetViewports(c, &b->nvp, b->vp);
    c->lpVtbl->RSGetScissorRects(c, &b->nsr, b->sr);
    c->lpVtbl->RSGetState(c, &b->rs);
    c->lpVtbl->OMGetBlendState(c, &b->bs, b->bf, &b->mask);
    c->lpVtbl->OMGetDepthStencilState(c, &b->dss, &b->sref);
    c->lpVtbl->OMGetRenderTargets(c, D3D11_SIMULTANEOUS_RENDER_TARGET_COUNT, b->rtv, &b->dsv);
    c->lpVtbl->PSGetShaderResources(c, 0, 1, &b->srv);
    c->lpVtbl->PSGetSamplers(c, 0, 1, &b->samp);
    n = 0; c->lpVtbl->VSGetShader(c, &b->vs, NULL, &n);
    n = 0; c->lpVtbl->PSGetShader(c, &b->ps, NULL, &n);
    n = 0; c->lpVtbl->GSGetShader(c, &b->gs, NULL, &n);
    n = 0; c->lpVtbl->HSGetShader(c, &b->hs, NULL, &n);
    n = 0; c->lpVtbl->DSGetShader(c, &b->ds, NULL, &n);
    c->lpVtbl->IAGetPrimitiveTopology(c, &b->topo);
    c->lpVtbl->IAGetInputLayout(c, &b->il);
    c->lpVtbl->IAGetVertexBuffers(c, 0, 1, &b->vb, &b->vbs, &b->vbo);
    c->lpVtbl->IAGetIndexBuffer(c, &b->ib, &b->ibf, &b->ibo);
}

static void df_restore_state(DfState *b)
{
    ID3D11DeviceContext *c = df_ctx;
    int i;
    c->lpVtbl->RSSetViewports(c, b->nvp, b->vp);
    c->lpVtbl->RSSetScissorRects(c, b->nsr, b->sr);
    c->lpVtbl->RSSetState(c, b->rs);
    c->lpVtbl->OMSetBlendState(c, b->bs, b->bf, b->mask);
    c->lpVtbl->OMSetDepthStencilState(c, b->dss, b->sref);
    c->lpVtbl->OMSetRenderTargets(c, D3D11_SIMULTANEOUS_RENDER_TARGET_COUNT, b->rtv, b->dsv);
    c->lpVtbl->PSSetShaderResources(c, 0, 1, &b->srv);
    c->lpVtbl->PSSetSamplers(c, 0, 1, &b->samp);
    c->lpVtbl->VSSetShader(c, b->vs, NULL, 0);
    c->lpVtbl->PSSetShader(c, b->ps, NULL, 0);
    c->lpVtbl->GSSetShader(c, b->gs, NULL, 0);
    c->lpVtbl->HSSetShader(c, b->hs, NULL, 0);
    c->lpVtbl->DSSetShader(c, b->ds, NULL, 0);
    c->lpVtbl->IASetPrimitiveTopology(c, b->topo);
    c->lpVtbl->IASetInputLayout(c, b->il);
    c->lpVtbl->IASetVertexBuffers(c, 0, 1, &b->vb, &b->vbs, &b->vbo);
    c->lpVtbl->IASetIndexBuffer(c, b->ib, b->ibf, b->ibo);
    DF_REL(b->rs); DF_REL(b->bs); DF_REL(b->dss); DF_REL(b->dsv); DF_REL(b->srv); DF_REL(b->samp);
    DF_REL(b->vs); DF_REL(b->ps); DF_REL(b->gs); DF_REL(b->hs); DF_REL(b->ds); DF_REL(b->il); DF_REL(b->vb); DF_REL(b->ib);
    for (i = 0; i < D3D11_SIMULTANEOUS_RENDER_TARGET_COUNT; i++) DF_REL(b->rtv[i]);
}

/* draw the tabs into rtv (w x h pixels) with df_dev / df_ctx */
static void df_render(ID3D11RenderTargetView *rtv, float w, float h)
{
    DfState st;
    df_W = w; df_H = h;
    df_s = (w / h > 16.0f / 9.0f) ? h / 1080.0f : w / 1920.0f;          /* 16:9 area, centred */
    df_ox = (w - 1920.0f * df_s) / 2; df_oy = (h - 1080.0f * df_s) / 2;
    df_layout();
    df_backup(&st);
    if (!df_icons && !df_icons_tried) df_make_icons();
    df_nv = 0; df_ncmd = 0;
    if (df_draw_deck) df_ui();
    if (df_ext_ui && df_ext_visible && df_ext_visible()) df_ext_ui();
    df_set_pipeline(rtv, w, h);
    df_draw_cmds();
    df_restore_state(&st);
}

/* ---- swap chain, window ------------------------------------------------------------------------ */

typedef HRESULT(STDMETHODCALLTYPE *PresentFn)(IDXGISwapChain *, UINT, UINT);
typedef HRESULT(STDMETHODCALLTYPE *ResizeFn)(IDXGISwapChain *, UINT, UINT, UINT, DXGI_FORMAT, UINT);
static PresentFn df_present_orig;
static ResizeFn df_resize_orig;
static HWND df_hwnd;
static WNDPROC df_oldproc;
static int df_unicode;
static ULONGLONG df_last_draw;

/* cursor in reference coordinates; only while the game window is in front and under the cursor (the
 * game registers raw mouse input with RIDEV_INPUTSINK, so clicks in other windows arrive too) */
static int df_mouse(float *rx, float *ry)
{
    POINT p;
    RECT cr;
    if (!df_hwnd || df_s <= 0 || GetForegroundWindow() != df_hwnd || !GetCursorPos(&p) ||
        GetAncestor(WindowFromPoint(p), GA_ROOT) != df_hwnd || !ScreenToClient(df_hwnd, &p) ||
        !GetClientRect(df_hwnd, &cr) || cr.right <= 0 || cr.bottom <= 0 || p.x < 0 || p.y < 0 ||
        p.x >= cr.right || p.y >= cr.bottom)
        return 0;
    *rx = ((float)p.x * df_W / cr.right - df_ox) / df_s;
    *ry = ((float)p.y * df_H / cr.bottom - df_oy) / df_s;
    return 1;
}

static void df_request(int t, int page, const char *how)
{
    if (t < 0 || t >= DF_TABS || page < 0 || page > 255) return;
    InterlockedExchange(&df_pending, t * 256 + page);
    elog("deck filter: %s asks for %s page %d", how, g_df_tabs[t].name, page + 1);
}

/* a click: a tab (the shown one again = its next page) or a page arrow */
static void df_clicked(int hit)
{
    int t = df_selected(), p = df_sel_page(), pages = df_pages_of(df_counts[t]);
    if (hit == DF_HIT_PREV) df_request(t, (p + pages - 1) % pages, "page arrow");
    else if (hit == DF_HIT_NEXT) df_request(t, (p + 1) % pages, "page arrow");
    else if (hit == t) df_request(t, (p + 1) % pages, "click");
    else df_request(hit, 0, "click");
}

static void df_step(int dir)                         /* Q / E: previous / next page, then tab */
{
    int t = df_selected(), p = df_sel_page(), i;
    if (dir > 0 && p + 1 < df_pages_of(df_counts[t])) { df_request(t, p + 1, "E"); return; }
    if (dir < 0 && p > 0) { df_request(t, p - 1, "Q"); return; }
    for (i = 0; i < DF_TABS; i++) {
        t = (t + dir + DF_TABS) % DF_TABS;
        if (t == DF_ALL || t == DF_STD || t == DF_VIN || df_counts[t] > 0) break;
    }
    df_request(t, dir < 0 ? df_pages_of(df_counts[t]) - 1 : 0, dir < 0 ? "Q" : "E");
}

static int df_on_message(UINT msg, WPARAM wp, LPARAM lp)   /* 1 = swallow */
{
    float x, y;
    int t;
    if (df_ext_message && df_ext_message(msg, wp, lp)) { df_press = -1; return 1; }
    if (!df_visible) { df_press = -1; return 0; }
    switch (msg) {
    case WM_INPUT: {
        RAWINPUT ri;
        UINT sz = sizeof ri;
        USHORT f;
        if (GetRawInputData((HRAWINPUT)lp, RID_INPUT, &ri, &sz, sizeof(RAWINPUTHEADER)) == (UINT)-1) return 0;
        if (ri.header.dwType != RIM_TYPEMOUSE) return 0;
        f = ri.data.mouse.usButtonFlags;
        if (!(f & (RI_MOUSE_LEFT_BUTTON_DOWN | RI_MOUSE_LEFT_BUTTON_UP))) return 0;
        if (!df_mouse(&x, &y)) return 0;
        t = df_hit(x, y);
        if (f & RI_MOUSE_LEFT_BUTTON_DOWN) {
            if (t < 0) return 0;
            df_press = t;
            return 1;
        }
        if (df_press >= 0) {
            if (t == df_press) df_clicked(t);
            df_press = -1;
            return 1;
        }
        return 0;
    }
    case WM_LBUTTONDOWN: case WM_LBUTTONUP: case WM_LBUTTONDBLCLK:
        return df_mouse(&x, &y) && df_hit(x, y) >= 0;
    case WM_KEYDOWN:
        if ((lp & (1 << 30)) || GetForegroundWindow() != df_hwnd) return 0;   /* auto-repeat */
        if (wp == 'Q') df_step(-1);
        else if (wp == 'E') df_step(1);
        return 0;
    }
    return 0;
}

static LRESULT CALLBACK df_wndproc(HWND h, UINT msg, WPARAM wp, LPARAM lp)
{
    int swallow = 0;
    __try { swallow = df_on_message(msg, wp, lp); } __except (EXCEPTION_EXECUTE_HANDLER) { swallow = 0; }
    if (swallow) {
        if (msg == WM_INPUT) return df_unicode ? DefWindowProcW(h, msg, wp, lp) : DefWindowProcA(h, msg, wp, lp);
        return 0;
    }
    return df_unicode ? CallWindowProcW(df_oldproc, h, msg, wp, lp) : CallWindowProcA(df_oldproc, h, msg, wp, lp);
}

static void df_frame(IDXGISwapChain *sc)
{
    ULONGLONG now = GetTickCount64();
    ID3D11Device *dev = NULL;
    ID3D11Texture2D *bb = NULL;
    ID3D11RenderTargetView *rtv = NULL;
    D3D11_TEXTURE2D_DESC td;
    D3D11_RENDER_TARGET_VIEW_DESC rd;
    float rx, ry;
    /* the list itself is on screen: browsing (1) or reloading (2), but not state 2 waiting on a screen it
       opened (the deck editor: the list sits in 2 until the editor closes) */
    int vis = df_menu && df_view_on && now - df_menu_tick < 250 &&
              (df_menu_state == 1 || (df_menu_state == 2 && !df_menu_child));
    int ext = df_ext_visible && df_ext_visible();
    df_visible = vis;
    df_draw_deck = vis;
    if (!vis && !ext) {
        df_hover = -1;
        if (df_dev && now - df_last_draw > 2000) df_release_gpu();
        return;
    }
    df_last_draw = now;
    if (!df_hwnd) {
        DXGI_SWAP_CHAIN_DESC d;
        if (SUCCEEDED(sc->lpVtbl->GetDesc(sc, &d)) && d.OutputWindow) {
            df_hwnd = d.OutputWindow;
            df_unicode = IsWindowUnicode(df_hwnd);
            df_oldproc = (WNDPROC)(df_unicode ? SetWindowLongPtrW(df_hwnd, GWLP_WNDPROC, (LONG_PTR)df_wndproc)
                                              : SetWindowLongPtrA(df_hwnd, GWLP_WNDPROC, (LONG_PTR)df_wndproc));
            elog("deck filter: window %p wrapped (%s)", (void *)df_hwnd, df_oldproc ? "ok" : "FAILED");
            if (!df_oldproc) df_hwnd = NULL;
        }
    }
    if (df_gpu_failed) return;
    if (FAILED(sc->lpVtbl->GetDevice(sc, &df_IID_Device, (void **)&dev)) || !dev) return;
    if (df_dev && df_dev != dev) df_release_gpu();
    if (!df_dev && !df_gpu_init(dev)) { df_release_gpu(); df_gpu_failed = 1; }
    dev->lpVtbl->Release(dev);
    if (df_gpu_failed) return;
    if (FAILED(sc->lpVtbl->GetBuffer(sc, 0, &df_IID_Tex2D, (void **)&bb)) || !bb) return;
    bb->lpVtbl->GetDesc(bb, &td);
    memset(&rd, 0, sizeof rd);
    rd.Format = td.Format == DXGI_FORMAT_R8G8B8A8_TYPELESS ? DXGI_FORMAT_R8G8B8A8_UNORM
              : td.Format == DXGI_FORMAT_B8G8R8A8_TYPELESS ? DXGI_FORMAT_B8G8R8A8_UNORM
              : td.Format == DXGI_FORMAT_R10G10B10A2_TYPELESS ? DXGI_FORMAT_R10G10B10A2_UNORM : td.Format;
    rd.ViewDimension = td.SampleDesc.Count > 1 ? D3D11_RTV_DIMENSION_TEXTURE2DMS : D3D11_RTV_DIMENSION_TEXTURE2D;
    df_dev->lpVtbl->CreateRenderTargetView(df_dev, (ID3D11Resource *)bb, &rd, &rtv);
    if (rtv) {
        df_W = (float)td.Width; df_H = (float)td.Height;
        df_s = (df_W / df_H > 16.0f / 9.0f) ? df_H / 1080.0f : df_W / 1920.0f;
        df_ox = (df_W - 1920.0f * df_s) / 2; df_oy = (df_H - 1080.0f * df_s) / 2;
        df_layout();
        df_hover = vis && df_mouse(&rx, &ry) ? df_hit(rx, ry) : -1;
        df_render(rtv, df_W, df_H);
        rtv->lpVtbl->Release(rtv);
    }
    bb->lpVtbl->Release(bb);
}

static HRESULT STDMETHODCALLTYPE df_present_hook(IDXGISwapChain *sc, UINT sync, UINT flags)
{
    if (!(flags & DXGI_PRESENT_TEST)) GUARDED("deck filter overlay", df_frame(sc));
    rp_lock_release_mine();                     /* v10.6.40: a fault in the replay list draw kept its lock */
    return df_present_orig(sc, sync, flags);
}

static HRESULT STDMETHODCALLTYPE df_resize_hook(IDXGISwapChain *sc, UINT n, UINT w, UINT h, DXGI_FORMAT f, UINT fl)
{
    GUARDED("deck filter resize", df_release_gpu());
    return df_resize_orig(sc, n, w, h, f, fl);
}

static void df_patch_swapchain(uint8_t *sys)
{
    uint8_t *node = *(uint8_t **)(sys + 0x810);
    IDXGISwapChain *sc;
    void **vt;
    DWORD old;
    if (!node) return;
    sc = *(IDXGISwapChain **)(node + 0x70);
    if (!sc) return;
    vt = *(void ***)sc;
    if (!VirtualProtect(&vt[8], 6 * sizeof(void *), PAGE_EXECUTE_READWRITE, &old)) return;
    df_resize_orig = (ResizeFn)vt[13];
    vt[13] = (void *)df_resize_hook;
    df_present_orig = (PresentFn)vt[8];
    vt[8] = (void *)df_present_hook;
    VirtualProtect(&vt[8], 6 * sizeof(void *), old, &old);
    elog("deck filter: swap chain %p Present / ResizeBuffers wrapped", (void *)sc);
}

static uint64_t lgx_present_hook(uint8_t *sys, uint32_t a, uint32_t b)
{
    if (!df_present_orig) GUARDED("deck filter swap chain", df_patch_swapchain(sys));
    return lgx_present_orig(sys, a, b);
}

static int df_hooked;

/* DeckMenu state 2 starts with "lea rcx, [rdi+0x128]; call 0x1400c03c0": wait while the screen the list
   opened (the deck editor) runs. The overlay asks the same question to stay off that screen. */
static int df_child_site_ok(void)
{
    static const uint8_t busy_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xd9, 0x48, 0x8b, 0x09};
    static const uint8_t site_bytes[] = {0x48, 0x8d, 0x8f, 0x28, 0x01, 0x00, 0x00, 0xe8, 0x36, 0x02, 0xd5, 0xff};
    return memcmp(RVA(0x1400c03c0), busy_bytes, sizeof busy_bytes) == 0 &&
           memcmp(RVA(0x14037017e), site_bytes, sizeof site_bytes) == 0;
}

static void install_deck_filter(void)
{
    static const uint8_t update_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                           0x48, 0x89, 0x7c, 0x24, 0x20};
    static const uint8_t dtor_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                         0x57, 0x48, 0x83, 0xec, 0x20};
    static const uint8_t cksum_bytes[] = {0x8b, 0xc2, 0x4c, 0x8d, 0x41, 0x08, 0x89, 0x11, 0x4c, 0x8b,
                                          0xd1, 0x83, 0xc2, 0xf8};
    static const uint8_t present_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x6c, 0x24, 0x18,
                                            0x48, 0x89, 0x74, 0x24, 0x20};
    /* all four or none: a view without the save / close hooks could lose decks */
    if (memcmp(RVA(0x140370020), update_bytes, sizeof update_bytes) != 0 ||
        memcmp(RVA(0x1401eadb0), dtor_bytes, sizeof dtor_bytes) != 0 ||
        memcmp(RVA(0x1402d1260), cksum_bytes, sizeof cksum_bytes) != 0 ||
        memcmp(RVA(0x1404659b0), present_bytes, sizeof present_bytes) != 0) {
        elog("deck filter: unexpected bytes at a hook site, NOT installed");
        return;
    }
    df_child_check = df_child_site_ok();
    if (!df_child_check) elog("deck filter: deck editor check not found; the tabs may show over the editor");
    cksum_orig = (CksumFn)hook("deck filter save body", RVA(0x1402d1260), cksum_bytes, sizeof cksum_bytes, (void *)cksum_hook);
    dm_dtor_orig = (DmDtorFn)hook("deck filter list close", RVA(0x1401eadb0), dtor_bytes, sizeof dtor_bytes, (void *)dm_dtor_hook);
    if (cksum_orig && dm_dtor_orig)
        dm_update_orig = (DmUpdateFn)hook("deck filter list update", RVA(0x140370020), update_bytes, sizeof update_bytes, (void *)dm_update_hook);
    if (dm_update_orig)
        lgx_present_orig = (LgxPresentFn)hook("deck filter present", RVA(0x1404659b0), present_bytes, sizeof present_bytes, (void *)lgx_present_hook);
    df_hooked = cksum_orig && dm_dtor_orig && dm_update_orig && lgx_present_orig;
    elog("deck filter: %s", df_hooked ? "installed" : "INCOMPLETE");
    if (df_hooked) {   /* v10.6.19: a deck the game puts first goes first in the library (whole 27 bytes checked:
                          its call / jmp targets are the sort and the row count we call) */
        static const uint8_t first_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xec, 0x20, 0x48, 0x8b, 0xd9, 0xe8, 0xe2, 0x02, 0x00, 0x00,
                                              0x48, 0x8b, 0xcb, 0x48, 0x83, 0xc4, 0x20, 0x5b, 0xe9, 0x45, 0x06, 0x00, 0x00};
        df_promote_replaced = hook("deck filter put first", RVA(0x14036d690), first_bytes, sizeof first_bytes,
                                   (void *)df_promote_hook) != NULL;
        if (!df_promote_replaced) elog("deck filter: new / edited decks stay at the top of their tab only");
    }
}

/* ---- preview (development): draw the tabs over a 1920 x 1080 BMP with a WARP device ------------- */

typedef HRESULT(WINAPI *D3D11CreateDeviceFn)(void *, D3D_DRIVER_TYPE, HMODULE, UINT, const D3D_FEATURE_LEVEL *, UINT, UINT,
                                              ID3D11Device **, D3D_FEATURE_LEVEL *, ID3D11DeviceContext **);

/* v10.6.68, preview only: draw the icons from an icon.tpc file (e.g. one modtool built, not yet installed)
 * instead of the game archive's; NULL = the archive again. Call before DeckFilterPreview. */
__declspec(noinline) void DeckFilterPreviewIcons(const char *tpc_file)
{
    df_icon_file = tpc_file;
}

__declspec(noinline) int DeckFilterPreview(const char *bg_bmp, const char *out_bmp, int selected, int hover, HMODULE game)
{
    HMODULE d3d = LoadLibraryA("d3d11.dll");
    D3D11CreateDeviceFn create = d3d ? (D3D11CreateDeviceFn)GetProcAddress(d3d, "D3D11CreateDevice") : NULL;
    ID3D11Device *dev = NULL;
    ID3D11DeviceContext *ctx = NULL;
    ID3D11Texture2D *rt = NULL, *stg = NULL;
    ID3D11RenderTargetView *rtv = NULL;
    D3D11_TEXTURE2D_DESC td;
    D3D11_MAPPED_SUBRESOURCE m;
    const int W = 1920, H = 1080;
    uint8_t *px = (uint8_t *)calloc((size_t)W * H, 4);
    int y, t, ok = 0;
    FILE *f = NULL;
    if (game) g_base = (uint8_t *)game;
    if (!create || !px) return 1;
    if (bg_bmp && fopen_s(&f, bg_bmp, "rb") == 0 && f) {   /* 24-bit bottom-up BMP, 1920 x 1080 */
        uint8_t hdr[54];
        if (fread(hdr, 1, 54, f) == 54 && *(int32_t *)(hdr + 18) == W && *(int32_t *)(hdr + 22) == H && hdr[28] == 24) {
            fseek(f, *(int32_t *)(hdr + 10), SEEK_SET);
            for (y = H - 1; y >= 0; y--) {
                uint8_t row[1920 * 3];
                int x;
                if (fread(row, 1, sizeof row, f) != sizeof row) break;
                for (x = 0; x < W; x++) {
                    uint8_t *d = px + ((size_t)y * W + x) * 4;
                    d[0] = row[x * 3 + 2]; d[1] = row[x * 3 + 1]; d[2] = row[x * 3]; d[3] = 255;
                }
            }
        }
        fclose(f);
        f = NULL;
    }
    if (FAILED(create(NULL, D3D_DRIVER_TYPE_WARP, NULL, 0, NULL, 0, D3D11_SDK_VERSION, &dev, NULL, &ctx))) return 2;
    memset(&td, 0, sizeof td);
    td.Width = W; td.Height = H; td.MipLevels = 1; td.ArraySize = 1; td.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    td.SampleDesc.Count = 1; td.Usage = D3D11_USAGE_DEFAULT; td.BindFlags = D3D11_BIND_RENDER_TARGET;
    {
        D3D11_SUBRESOURCE_DATA sd;
        sd.pSysMem = px; sd.SysMemPitch = W * 4; sd.SysMemSlicePitch = 0;
        dev->lpVtbl->CreateTexture2D(dev, &td, &sd, &rt);
    }
    dev->lpVtbl->CreateRenderTargetView(dev, (ID3D11Resource *)rt, NULL, &rtv);
    for (t = 0; t < DF_TABS; t++) df_counts[t] = (t * 37 + 3) % 61;
    df_counts[DF_ALL] = 250; df_counts[DF_STD] = 214; df_counts[DF_VIN] = 36; df_counts[5] = 0;
    df_draw_deck = 1;
    df_view_tab = selected;
    df_view_page = selected == DF_ALL ? 1 : 0;
    df_pending = -1;
    df_hover = hover;
    if (df_gpu_init(dev)) {
        df_render(rtv, (float)W, (float)H);
        td.Usage = D3D11_USAGE_STAGING; td.BindFlags = 0; td.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
        dev->lpVtbl->CreateTexture2D(dev, &td, NULL, &stg);
        ctx->lpVtbl->CopyResource(ctx, (ID3D11Resource *)stg, (ID3D11Resource *)rt);
        if (SUCCEEDED(ctx->lpVtbl->Map(ctx, (ID3D11Resource *)stg, 0, D3D11_MAP_READ, 0, &m)) &&
            fopen_s(&f, out_bmp, "wb") == 0 && f) {
            uint8_t hdr[54];
            memset(hdr, 0, sizeof hdr);
            hdr[0] = 'B'; hdr[1] = 'M'; *(int32_t *)(hdr + 2) = 54 + W * H * 3; *(int32_t *)(hdr + 10) = 54;
            *(int32_t *)(hdr + 14) = 40; *(int32_t *)(hdr + 18) = W; *(int32_t *)(hdr + 22) = H;
            *(int16_t *)(hdr + 26) = 1; *(int16_t *)(hdr + 28) = 24;
            fwrite(hdr, 1, 54, f);
            for (y = H - 1; y >= 0; y--) {
                const uint8_t *s = (const uint8_t *)m.pData + (size_t)y * m.RowPitch;
                uint8_t row[1920 * 3];
                int x;
                for (x = 0; x < W; x++) { row[x * 3] = s[x * 4 + 2]; row[x * 3 + 1] = s[x * 4 + 1]; row[x * 3 + 2] = s[x * 4]; }
                fwrite(row, 1, sizeof row, f);
            }
            fclose(f);
            ctx->lpVtbl->Unmap(ctx, (ID3D11Resource *)stg, 0);
            ok = 1;
        }
    }
    df_release_gpu();
    DF_REL(stg); DF_REL(rtv); DF_REL(rt); DF_REL(ctx); DF_REL(dev);
    free(px);
    df_view_tab = 0;
    df_view_page = 0;
    return ok ? 0 : 3;
}

/* ---- self test -------------------------------------------------------------------------------- */

static void df_fake_deck(uint8_t *r, uint32_t first_card, int reg, int nation)
{
    df_clear_rec(r);
    *(uint32_t *)r = first_card;
    *(uint32_t *)(r + 0xF0) = first_card;
    *(int32_t *)(r + 0x150) = nation;
    *(int32_t *)(r + 0x1D4) = reg;
    *(uint32_t *)(r + DF_TS) = first_card;          /* a creation time of its own */
}

static uint32_t df_card_at(const uint8_t *slots, int s)
{
    return df_used(slots + (size_t)s * DF_REC) ? *(const uint32_t *)(slots + (size_t)s * DF_REC) : 0;
}

static int df_lib_first_cards(const DfLib *L, const uint32_t *want, int n)   /* library order check */
{
    int p;
    if (L->n != n) return 0;
    for (p = 0; p < n; p++)
        if (*(const uint32_t *)(L->rec + (size_t)p * DF_REC) != want[p]) return 0;
    return 1;
}

/* v10.6.72: temporary decks (df_purge) */
static int t_df_after;
static void t_df_after_cb(void) { t_df_after++; }
static int t_df_temp(const uint8_t *r) { return sl_deck_pool(r) != 0; }
static void t_df_mark(uint8_t *r, uint32_t pool) { *(uint32_t *)(r + 0x1FC) = 0x5EA10000u | pool; }
static int t_df_has(const uint8_t *slots, uint32_t card)
{
    int s;
    for (s = 0; s < DF_SLOTS; s++) if (df_card_at(slots, s) == card) return 1;
    return 0;
}
static int t_df_home_ok(const uint8_t *slots)        /* every used slot = its df_home_ids record, byte for byte */
{
    int s, p;
    for (s = 0; s < DF_SLOTS; s++) {
        const uint8_t *r = slots + (size_t)s * DF_REC;
        if (!df_used(r)) { if (df_home_ids[s]) return 0; continue; }
        p = df_lib_find(&df_lib, df_home_ids[s]);
        if (p < 0 || memcmp(df_lib.rec + (size_t)p * DF_REC, r, DF_REC) != 0) return 0;
    }
    return 1;
}

static void self_test_deck_filter(void)
{
    static uint8_t decks[DF_ARRAY + 16];
    int32_t *sel = (int32_t *)(decks + DF_ARRAY);
    char tmpdir[MAX_PATH], path[MAX_PATH];
    int s, ok;
    uint8_t *body;
    CHECK(df_child_site_ok(), "deck filter: the list's 'wait for the deck editor' check (0x1400c03c0 from state 2) is in the exe");
    /* a scratch library folder, never the player's */
    GetTempPathA(MAX_PATH, tmpdir);
    sprintf_s(g_df_test_dir, MAX_PATH, "%svgdd2_decklib_selftest_%lu\\", tmpdir, GetCurrentProcessId());
    CreateDirectoryA(g_df_test_dir, NULL);
    df_lib_dir[0] = 0;
    df_lib_path(path, "library.bin");
    DeleteFileA(path);
    /* the game's slots: 0 DE, 1 Keter, 2 DE, 3 vintage US, 4 vintage DE, 5 Keter */
    for (s = 0; s < DF_SLOTS; s++) df_clear_rec(decks + s * DF_REC);
    df_fake_deck(decks + 0 * DF_REC, 1000, 1, 1);
    df_fake_deck(decks + 1 * DF_REC, 1001, 1, 4);
    df_fake_deck(decks + 2 * DF_REC, 1002, 1, 1);
    df_fake_deck(decks + 3 * DF_REC, 1003, 2, 11);
    df_fake_deck(decks + 4 * DF_REC, 1004, 2, 1);
    df_fake_deck(decks + 5 * DF_REC, 1005, 1, 4);
    sel[0] = 2; sel[1] = 1; sel[2] = 3;
    g_df_test_decks = decks;
    df_lib_ready = 0; df_lib_disk = 1; df_view_on = 0; df_owner = NULL;
    df_open_view(NULL);                               /* no library file yet: the slots become the library */
    CHECK(df_lib_ready && df_lib.n == 6 && df_view_on && df_view_home && df_home_ids[0] && df_home_ids[6] == 0 &&
          df_lib.sel[0] == df_home_ids[2] && df_lib.sel[2] == df_home_ids[3], "deck library: first run takes the game's 6 decks");
    df_refresh_counts();
    CHECK(df_counts[DF_ALL] == 6 && df_counts[DF_STD] == 4 && df_counts[2] == 2 && df_counts[5] == 2 && df_counts[DF_VIN] == 2 &&
          df_counts[DF_VIN + 1] == 1 && df_counts[DF_VIN + 2] == 1 && df_counts[3] == 0 && df_counts[DF_SEAL] == 0,
          "deck library: counts per tab (vintage Dragon Empire apart)");
    {                                                 /* v10.6.71: a Sneak Preview deck is in SNEAK PREVIEW and Standard */
        uint8_t sp[DF_REC];
        df_fake_deck(sp, 1006, 1, 2);
        CHECK(!df_match(sp, DF_SEAL), "deck library: a plain Standard deck is not in SNEAK PREVIEW");
        *(uint32_t *)(sp + 0x1FC) = 0x5EA10000u | 12;
        CHECK(df_match(sp, DF_SEAL) && df_match(sp, DF_STD) && df_match(sp, 3) && !df_match(sp, DF_VIN),
              "deck library: a marked deck shows in SNEAK PREVIEW, Standard and its nation");
    }
    df_apply(NULL, 2, 0);                             /* Dragon Empire */
    CHECK(df_view_tab == 2 && df_card_at(decks, 0) == 1000 && df_card_at(decks, 1) == 1002 && !df_card_at(decks, 2) &&
          sel[0] == 1 && sel[1] == -1 && sel[2] == -1, "deck library: Dragon Empire view, packed, selection mapped");
    /* in the view: edit 1000, delete 1002 (selected), add a Brandt Gate and a Dragon Empire deck */
    *(uint32_t *)(decks + 4) = 777;
    df_fake_deck(decks + 1 * DF_REC, 2000, 1, 3);
    df_fake_deck(decks + 2 * DF_REC, 2001, 1, 1);
    sel[0] = 2;
    body = (uint8_t *)calloc(1, DF_BODY);            /* a save now: home decks + library file */
    if (body) {
        uint8_t *bd = body + DF_BODYOFF;
        DfLib L2;
        uint32_t ids[DF_SLOTS], hh = 0;
        memset(&L2, 0, sizeof L2);
        memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);
        df_on_save(body, DF_BODY);
        ok = df_card_at(bd, 0) == 1000 && *(uint32_t *)(bd + 4) == 777 && df_card_at(bd, 1) == 1001 && df_card_at(bd, 2) == 2000 &&
             df_card_at(bd, 3) == 2001 && df_card_at(bd, 4) == 1003 && df_card_at(bd, 6) == 1005 && !df_card_at(bd, 7) &&
             *(int32_t *)(bd + DF_ARRAY) == 3 && *(int32_t *)(bd + DF_ARRAY + 4) == 1 && *(int32_t *)(bd + DF_ARRAY + 8) == 4 &&
             df_card_at(decks, 0) == 1000 && df_card_at(decks, 1) == 2000;      /* the view stays on screen */
        CHECK(ok, "deck library: a save during a view writes the home decks (edit, delete, 2 new after the view)");
        ok = df_lib_read_file(path, &L2, ids, &hh) == 1 && L2.n == 7 && hh == df_slots_hash(bd) && ids[3] && !ids[7];
        CHECK(ok, "deck library: library.bin written with the save and reads back");
        memset(bd, 0xAB, 16);
        df_on_save(body, DF_BODY);                    /* not a copy of the live slots: left alone */
        CHECK(bd[0] == 0xAB, "deck library: a save body that is not the live slots is left alone");
        free(L2.rec);
        free(L2.id);
        free(body);
    }
    df_apply(NULL, 0, 0);
    {
        static const uint32_t want[] = {1000, 1001, 2000, 2001, 1003, 1004, 1005};
        CHECK(df_lib_first_cards(&df_lib, want, 7) && *(uint32_t *)(df_lib.rec + 4) == 777 && df_card_at(decks, 2) == 2000 &&
              sel[0] == 3, "deck library: library order: deleted deck gone, new decks after the view's last deck");
    }
    /* rearrange in a view sticks; deleting a selected deck clears that selection */
    df_apply(NULL, 5, 0);                             /* Keter: 1001, 1005 */
    {
        uint8_t t[DF_REC];
        memcpy(t, decks, DF_REC);
        memcpy(decks, decks + DF_REC, DF_REC);
        memcpy(decks + DF_REC, t, DF_REC);
    }
    df_apply(NULL, DF_VIN, 0);                        /* vintage: 1003 (selected [2]), 1004 */
    CHECK(df_card_at(decks, 0) == 1003 && sel[2] == 0, "deck library: vintage view with its selection");
    df_clear_rec(decks);
    df_clear_rec(decks + DF_REC);
    df_fake_deck(decks, 1004, 2, 1);                  /* the game compacted after deleting 1003 */
    sel[2] = -1;
    df_apply(NULL, 0, 0);
    {
        static const uint32_t want[] = {1000, 1005, 2000, 2001, 1004, 1001};
        CHECK(df_lib_first_cards(&df_lib, want, 6) && df_lib.sel[2] == 0, "deck library: rearrange kept, deleted selection cleared");
    }
    /* close: the slots get the home decks; outside changes are picked up next time */
    df_close_view();
    CHECK(!df_view_on && df_card_at(decks, 0) == 1000 && df_card_at(decks, 5) == 1001 && !df_card_at(decks, 6) &&
          !df_card_at(decks, 99), "deck library: closing puts the home decks in the slots");
    *(uint32_t *)(decks + 2 * DF_REC + 8) = 4242;     /* edited in place by another screen (same creation time) */
    df_fake_deck(decks + 6 * DF_REC, 3000, 1, 6);     /* a shop trial deck in the first free slot */
    df_open_view(NULL);
    CHECK(df_lib.n == 7 && *(uint32_t *)(df_lib.rec + 2 * DF_REC + 8) == 4242 && *(uint32_t *)(df_lib.rec + 6 * DF_REC) == 3000,
          "deck library: an outside edit updates the deck, an outside new deck is added");
    df_close_view();
    /* many decks: pages of 99, home = first 99 + a selected deck from further back, slot 99 free */
    for (s = 0; s < 250; s++) {
        uint8_t r[DF_REC];
        df_fake_deck(r, 5000 + s, 1, 2);
        df_lib_add(&df_lib, df_lib.n, r);
    }
    df_open_view(NULL);
    df_apply(NULL, 3, 2);                             /* Dark States page 3 */
    CHECK(df_lib_count(&df_lib, 3) == 250 && df_pages_of(250) == 3 && df_card_at(decks, 0) == 5000 + 198 &&
          df_card_at(decks, 51) == 5000 + 249 && !df_card_at(decks, 52), "deck library: 250 decks, page 3 of 3 shows 52");
    df_apply(NULL, 3, 9);
    CHECK(df_view_page == 2, "deck library: a page past the end shows the last page");
    sel[1] = 10;                                      /* select a deck on that page: 5000 + 208 */
    df_close_view();
    CHECK(df_card_at(decks, 98) == 5000 + 208 && !df_card_at(decks, 99) && sel[1] == 98 && df_card_at(decks, 0) == 1000,
          "deck library: home = first 99, a selected deck from further back in the last slot, slot 99 free");
    /* the library file comes back after a restart, linked to the saved slots */
    body = (uint8_t *)calloc(1, DF_BODY);
    if (body) {
        int n = df_lib.n;
        memcpy(body + DF_BODYOFF, decks, DF_ARRAY + DF_SEL * 4);
        df_on_save(body, DF_BODY);
        df_lib.n = 0;
        df_lib_ready = 0;
        memset(df_home_ids, 0, sizeof df_home_ids);
        df_open_view(NULL);
        CHECK(df_lib.n == n && df_view_home && df_lib.sel[1] && df_home_ids[98] == df_lib.sel[1],
              "deck library: after a restart the file is read and linked, nothing added");
        df_close_view();
        free(body);
    }
    df_view_on = 0; df_owner = NULL; df_lib_ready = 0; df_lib.n = 0;
    {   /* v10.6.19: a deck the game sorts first (new / edited / copied) goes first in the library */
        static const uint32_t want1[] = {1102, 1100, 1101, 1103, 1104};
        static const uint32_t want2[] = {1105, 1102, 1100, 1101, 1103, 1104};
        static const uint32_t want3[] = {1101, 1105, 1102, 1100, 1101, 1103, 1104};
        uint8_t c[DF_REC];
        uint32_t idA, before[7];
        DeleteFileA(path);
        for (s = 0; s < DF_SLOTS; s++) df_clear_rec(decks + s * DF_REC);
        df_fake_deck(decks + 0 * DF_REC, 1100, 1, 1);   /* A Dragon Empire */
        df_fake_deck(decks + 1 * DF_REC, 1101, 1, 4);   /* B Keter */
        df_fake_deck(decks + 2 * DF_REC, 1102, 1, 1);   /* C Dragon Empire */
        df_fake_deck(decks + 3 * DF_REC, 1103, 1, 4);   /* D Keter */
        df_fake_deck(decks + 4 * DF_REC, 1104, 1, 1);   /* E Dragon Empire */
        sel[0] = 0; sel[1] = 0; sel[2] = -1;
        df_open_view(NULL);
        df_apply(NULL, 2, 0);                             /* Dragon Empire: A C E */
        idA = df_vids[0];
        memcpy(c, decks + DF_REC, DF_REC);                /* the editor saved C: a card and the save time changed */
        *(uint32_t *)(c + 4) = 888;
        *(uint32_t *)(c + DF_TS + 4) = 77;
        memcpy(decks + DF_REC, decks, DF_REC);            /* sorted with C first: C' A E */
        memcpy(decks, c, DF_REC);
        sel[0] = 0; sel[1] = 1;
        df_promoted(NULL);
        CHECK(df_lib_first_cards(&df_lib, want1, 5) && *(uint32_t *)(df_lib.rec + 4) == 888 && df_vids[0] == df_lib.id[0] &&
              df_vids[1] == idA && df_lib.sel[0] == df_lib.id[0] && df_lib.sel[1] == idA,
              "deck library: an edited deck the game sorts first (in a nation tab) is first in the library");
        df_apply(NULL, 0, 0);
        CHECK(df_lib_first_cards(&df_lib, want1, 5) && df_card_at(decks, 0) == 1102 && df_card_at(decks, 4) == 1104 &&
              !df_card_at(decks, 5), "deck library: ALL shows that deck first, the others as before");
        memmove(decks + DF_REC, decks, 5 * DF_REC);       /* a new deck, sorted first: F C' A B D E */
        df_fake_deck(decks, 1105, 1, 4);
        df_promoted(NULL);
        CHECK(df_lib_first_cards(&df_lib, want2, 6), "deck library: a new deck the game sorts first is first in the library");
        df_apply(NULL, 5, 0);                             /* Keter: F B D */
        memmove(decks + DF_REC, decks, 3 * DF_REC);       /* B copied byte for byte, the copy sorted first: B F B D */
        memcpy(decks, decks + 2 * DF_REC, DF_REC);
        df_promoted(NULL);
        CHECK(df_lib_first_cards(&df_lib, want3, 7), "deck library: an identical copy sorted first: first in the library, its deck stays");
        df_apply(NULL, 0, 0);
        CHECK(df_lib_first_cards(&df_lib, want3, 7) && df_card_at(decks, 0) == 1101 && df_card_at(decks, 1) == 1105,
              "deck library: ALL after the copy");
        idA = df_vids[3];                                 /* edited in place with a new save time, not sorted: keeps its place */
        *(uint32_t *)(decks + 3 * DF_REC + 8) = 4343;
        *(uint32_t *)(decks + 3 * DF_REC + DF_TS + 4) = 99;
        df_apply(NULL, 0, 0);
        CHECK(df_lib_first_cards(&df_lib, want3, 7) && df_lib.id[3] == idA && *(uint32_t *)(df_lib.rec + 3 * DF_REC + 8) == 4343,
              "deck library: a deck edited in place (new save time) keeps its place and id");
        memcpy(before, df_lib.id, sizeof before);
        df_promoted((uint8_t *)decks);                    /* not the list showing the view: nothing */
        CHECK(memcmp(before, df_lib.id, sizeof before) == 0, "deck library: a sort in another list changes nothing");
        df_close_view();
        df_view_on = 0; df_owner = NULL; df_lib_ready = 0; df_lib.n = 0;
    }
    {   /* v10.6.72: temporary decks (df_purge) */
        uint8_t before[DF_ARRAY + DF_SEL * 4], *bd;
        uint32_t ids[DF_SLOTS], hh = 0;
        void (*after0)(void) = df_after_purge;
        DfLib L2;
        int n;
        df_doom_pred = NULL; df_doom_req = 0; df_doom_n = 0;      /* install_sealed's start-up request: not here */
        df_after_purge = t_df_after_cb; t_df_after = 0;
        memset(df_sel_keep, 0, sizeof df_sel_keep);
        memset(&L2, 0, sizeof L2);
        df_pending = -1;
        DeleteFileA(path);
        df_view_on = 0; df_owner = NULL; df_lib_ready = 0; df_lib.n = 0;
        for (s = 0; s < DF_SLOTS; s++) df_clear_rec(decks + s * DF_REC);
        df_fake_deck(decks + 0 * DF_REC, 1200, 1, 1);              /* A */
        df_fake_deck(decks + 1 * DF_REC, 1201, 1, 2);              /* S1 Sneak Preview (+0x1FC), selected [0] */
        t_df_mark(decks + 1 * DF_REC, 7);
        df_fake_deck(decks + 2 * DF_REC, 1202, 1, 4);              /* B, selected [1] */
        df_fake_deck(decks + 3 * DF_REC, 1203, 1, 3);              /* S2: mark only in the problem codes */
        *(uint16_t *)(decks + 3 * DF_REC + 0x210 + 2 * 28) = 0x5EA1;
        *(uint16_t *)(decks + 3 * DF_REC + 0x210 + 2 * 29) = 8;
        df_fake_deck(decks + 4 * DF_REC, 1204, 2, 11);             /* V: Vintage with that mark: stays */
        t_df_mark(decks + 4 * DF_REC, 7);
        sel[0] = 1; sel[1] = 2; sel[2] = -1;
        df_open_view(NULL);
        df_close_view();                                           /* library A S1 B S2 V = home */
        df_sel_keep[0] = df_home_ids[0];                           /* "before the room" A was selected */
        df_fake_deck(decks + 5 * DF_REC, 1205, 1, 6);              /* T: added by the game outside a list */
        /* (a) no list open */
        n = df_purge(t_df_temp, "self test room");
        CHECK(n == 2 && df_lib.n == 4 && df_card_at(decks, 0) == 1200 && df_card_at(decks, 1) == 1202 &&
              df_card_at(decks, 2) == 1204 && df_card_at(decks, 3) == 1205 && !df_card_at(decks, 4) &&
              sel[0] == 0 && sel[1] == 1 && sel[2] == -1 && t_df_after == 1 && !df_doom_req,
              "deck library: purge, no list open: both Sneak Preview decks gone, packed, selection back to A, outside deck kept");
        CHECK(t_df_home_ok(decks) && df_lib_link(&df_lib, decks, df_home_ids, ids) == 0 && memcmp(ids, df_home_ids, sizeof ids) == 0,
              "deck library: after a purge the slots are the home decks, the next link adds nothing");
        memcpy(before, decks, sizeof before);
        CHECK(df_purge(t_df_temp, "again") == 0 && memcmp(before, decks, sizeof before) == 0,
              "deck library: nothing to remove: the slots are not touched");
        body = (uint8_t *)calloc(1, DF_BODY);
        if (body) {
            bd = body + DF_BODYOFF;
            memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);              /* the next save writes save + library together */
            df_on_save(body, DF_BODY);
            ok = df_lib_read_file(path, &L2, ids, &hh) == 1 && L2.n == 4 && hh == df_slots_hash(bd) &&
                 memcmp(ids, df_home_ids, sizeof ids) == 0 && memcmp(bd, decks, DF_ARRAY + DF_SEL * 4) == 0;
            for (s = 0; s < L2.n; s++) ok = ok && !t_df_temp(L2.rec + (size_t)s * DF_REC);
            CHECK(ok, "deck library: the save after a purge: library.bin and the save slots agree, no Sneak Preview deck");
            /* (c) a list open: deferred */
            df_open_view(NULL);
            df_fake_deck(decks + 4 * DF_REC, 1206, 1, 5);          /* S3 made in this list */
            t_df_mark(decks + 4 * DF_REC, 9);
            memcpy(before, decks, sizeof before);
            n = df_purge(t_df_temp, "self test room");
            CHECK(n == -1 && memcmp(before, decks, sizeof before) == 0 && df_doom_req && df_doom_n == 1 && df_lib.n == 5 &&
                  df_vids[4] == df_doom[0], "deck library: purge with a list open waits, the slots are not touched");
            memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);
            df_on_save(body, DF_BODY);
            CHECK(!t_df_has(bd, 1206) && df_card_at(decks, 4) == 1206 && df_lib_read_file(path, &L2, ids, &hh) == 1 && L2.n == 4,
                  "deck library: a save while it waits: neither the save nor library.bin has it, the list still shows it");
            df_fake_deck(decks + 5 * DF_REC, 1207, 1, 5);          /* S4 made after the request: stays */
            t_df_mark(decks + 5 * DF_REC, 10);
            df_apply(NULL, 0, 0);
            CHECK(!df_doom_req && df_lib.n == 5 && !t_df_has(decks, 1206) && t_df_has(decks, 1207) && t_df_after == 3,
                  "deck library: the switch carries it out; a deck made after the request stays");
            n = df_purge(t_df_temp, "self test room 2");
            df_close_view();
            CHECK(n == -1 && !df_doom_req && df_lib.n == 4 && !t_df_has(decks, 1207) && t_df_home_ok(decks),
                  "deck library: closing the list carries a waiting purge out, home slots rebuilt");
            /* (b) start-up, first load from a save */
            df_fake_deck(decks + 4 * DF_REC, 1208, 1, 2);          /* left in the save's slots (crash in the room) */
            t_df_mark(decks + 4 * DF_REC, 11);
            memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);
            df_on_save(body, DF_BODY);                             /* library.bin + save with it */
            df_lib.n = 0; df_lib_ready = 0; memset(df_home_ids, 0, sizeof df_home_ids);   /* restart */
            n = df_purge(t_df_temp, "self test start-up");
            memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);
            df_on_save(body, DF_BODY);
            CHECK(n == -1 && !df_doom_pred && !df_doom_req && !t_df_has(decks, 1208) && !t_df_has(bd, 1208) &&
                  memcmp(bd, decks, DF_ARRAY + DF_SEL * 4) == 0 && df_lib_read_file(path, &L2, ids, &hh) == 1 && L2.n == 4 &&
                  hh == df_slots_hash(bd), "deck library: start-up, first load at a save: leftover out of slots, save and file");
            /* (b) start-up, first load from a list that shows the leftover */
            df_fake_deck(decks + 4 * DF_REC, 1209, 1, 2);
            t_df_mark(decks + 4 * DF_REC, 12);
            memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);
            df_on_save(body, DF_BODY);
            df_lib.n = 0; df_lib_ready = 0; memset(df_home_ids, 0, sizeof df_home_ids);
            df_purge(t_df_temp, "self test start-up");
            memcpy(before, decks, sizeof before);
            df_open_view(NULL);
            CHECK(df_doom_req && df_pending == 0 && memcmp(before, decks, sizeof before) == 0,
                  "deck library: start-up, first load from a list showing it: slots kept, ALL page 1 asked for");
            df_pending = -1;
            df_apply(NULL, 0, 0);
            CHECK(!df_doom_req && !t_df_has(decks, 1209) && df_lib.n == 4, "deck library: ... and that switch removes it");
            df_close_view();
            /* (b) start-up, leftover only further back: removed at once, no switch */
            for (s = 0; s < 120; s++) { uint8_t r[DF_REC]; df_fake_deck(r, 6000 + s, 1, 1); df_lib_add(&df_lib, df_lib.n, r); }
            { uint8_t r[DF_REC]; df_fake_deck(r, 1210, 1, 1); t_df_mark(r, 13); df_lib_add(&df_lib, df_lib.n, r); }
            df_lib_home(&df_lib, decks, df_home_ids);
            memcpy(bd, decks, DF_ARRAY + DF_SEL * 4);
            df_on_save(body, DF_BODY);
            df_lib.n = 0; df_lib_ready = 0; memset(df_home_ids, 0, sizeof df_home_ids);
            df_purge(t_df_temp, "self test start-up");
            df_open_view(NULL);
            CHECK(!df_doom_req && df_pending == -1 && df_lib.n == 124 && df_lib_count(&df_lib, DF_SEAL) == 0,
                  "deck library: start-up, a leftover not on screen goes at once (no switch)");
            df_close_view();
            free(body);
        }
        free(L2.rec);
        free(L2.id);
        df_after_purge = after0;                                   /* install_sealed's (sealed.c's test checks it) */
        df_doom_pred = NULL; df_doom_req = 0; df_doom_n = 0;
        memset(df_sel_keep, 0, sizeof df_sel_keep);
        df_view_on = 0; df_owner = NULL; df_lib_ready = 0; df_lib.n = 0; df_pending = -1;
    }
    CHECK(df_promote_replaced && RVA(0x14036d690)[0] == 0xFF, "deck filter: the list's 'this deck first' sort is replaced");
    g_df_test_decks = NULL;
    {   /* clean the scratch folder */
        char pat[MAX_PATH], f[MAX_PATH];
        WIN32_FIND_DATAA fd;
        HANDLE h;
        DeleteFileA(path);
        sprintf_s(pat, MAX_PATH, "%shistory\\*.bin", g_df_test_dir);
        h = FindFirstFileA(pat, &fd);
        if (h != INVALID_HANDLE_VALUE) {
            do {
                sprintf_s(f, MAX_PATH, "%shistory\\%s", g_df_test_dir, fd.cFileName);
                DeleteFileA(f);
            } while (FindNextFileA(h, &fd));
            FindClose(h);
        }
        sprintf_s(f, MAX_PATH, "%shistory", g_df_test_dir);
        RemoveDirectoryA(f);
        RemoveDirectoryA(g_df_test_dir);
        g_df_test_dir[0] = 0;
        df_lib_dir[0] = 0;
    }
    /* archive: hashes and the icon pages */
    {
        uint32_t h1, h2;
        size_t size = 0, psize = 0;
        uint8_t *tpc;
        df_path_hash("ui/common/icon/icon.tpc", &h1, &h2);
        CHECK(h1 == 0x46661b2bu && h2 == 0xcbb26190u, "deck filter: archive path hash");
        tpc = df_archive_read("UI\\Common\\icon\\icon.tpc", &size);
        /* unmodded size, or with the v10.6.68 vintage flag pages build-icons adds */
        CHECK(tpc && (size == 17567680 || df_nbf_page(tpc, size, df_flag_pages[0], &psize)),
              "deck filter: index inflated, icon.tpc read from its pack");
        if (tpc) {
            const uint8_t *p = df_nbf_page(tpc, size, "nation03_4444.dds", &psize);
            const uint8_t *q = df_nbf_page(tpc, size, "Clan01_4444.dds", &psize);
            int k, nflag = 0, good = 0, w, h;
            CHECK(p && *(const uint32_t *)(p + 16) == 512 && *(const uint32_t *)(p + 128) == 98 &&
                  q && *(const uint32_t *)(q + 16) == 2048 && *(const uint32_t *)(q + 12) == 1024,
                  "deck filter: nation and clan emblem pages are BC7 of the expected sizes");
            for (k = 0; k < 6; k++) {               /* v10.6.68: all six flags or none (clan emblems) */
                const uint8_t *f = df_nbf_page(tpc, size, df_flag_pages[k], &psize);
                if (f) { nflag++; good += df_flag_size(f, psize, &w, &h) && w == 252 && h == 172; }
            }
            CHECK((nflag == 0 || nflag == 6) && good == nflag, "deck filter: vintage flag pages all there and readable, or none");
            free(tpc);
        }
    }
    /* v10.6.68: flag page checks on made-up DDS headers */
    {
        static uint8_t dds[128 + 12 * 8 * 4];
        int w = 0, h = 0;
        memset(dds, 0, sizeof dds);
        memcpy(dds, "DDS ", 4);
        *(uint32_t *)(dds + 12) = 8; *(uint32_t *)(dds + 16) = 12; *(uint32_t *)(dds + 88) = 32;
        CHECK(df_flag_size(dds, sizeof dds, &w, &h) && w == 12 && h == 8, "deck filter: flag page 12 x 8 RGBA accepted");
        CHECK(!df_flag_size(dds, sizeof dds - 1, &w, &h), "deck filter: truncated flag page refused");
        *(uint32_t *)(dds + 12) = 12; *(uint32_t *)(dds + 16) = 8;
        CHECK(!df_flag_size(dds, sizeof dds, &w, &h), "deck filter: flag page higher than wide refused");
        *(uint32_t *)(dds + 12) = 8; *(uint32_t *)(dds + 16) = 12; memcpy(dds + 84, "DX10", 4);
        CHECK(!df_flag_size(dds, sizeof dds, &w, &h), "deck filter: compressed (DX10) flag page refused");
    }
    CHECK(df_hooked && RVA(0x140370020)[0] == 0xFF && RVA(0x1401eadb0)[0] == 0xFF && RVA(0x1402d1260)[0] == 0xFF &&
          RVA(0x1404659b0)[0] == 0xFF, "deck filter: list update, list close, save body and present hooked");
    {   /* the save-body hook still computes the game's checksum through its trampoline */
        uint8_t cbuf[64];
        uint32_t want = 0;
        int i;
        memset(cbuf, 0, sizeof cbuf);
        cbuf[8] = 1; cbuf[9] = 2;
        ((CksumFn)RVA(0x1402d1260))(cbuf, 64);
        for (i = 8; i < 64; i++) want = want * 31 + cbuf[i];   /* the trailer it wrote is hashed too */
        CHECK(*(uint32_t *)cbuf == 64 && *(uint32_t *)(cbuf + 60) == 0x20040624 && *(uint32_t *)(cbuf + 4) == want,
              "deck filter: save checksum still computed through the trampoline");
    }
}
