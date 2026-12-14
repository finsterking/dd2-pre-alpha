/* ---- ours 2026-11-25: custom sleeves (csleeve.c; user: "the player uploads their sleeve and they see it but online the
 * opponent sees the default ones") ----------------------------------------------------------------------------------------
 * #included from vgdd2_engine.c right after egalt.c (uses its picks file, near page and switch hooks).
 *
 * PNGs in <game>\custom_sleeves\ (sorted by name, read once at the first use) show as extra entries at the end of
 * CHANGE ACCESSORIES > Main Sleeves (list 1). Their sleeve ids are FAKE: base + file index, base = the sleeve table's row
 * count (table_count(0x90, 0x10)). A pick is kept in egalt's vgdd2_accessory_art.txt (" sl=<file>"), never in the deck
 * record: the save (shared with the Super install) and the online deck message (player_record_to_flat = the whole record)
 * keep the real sleeve, so the opponent's game draws a normal one. RE: notes/tools_ports/custom_sleeves_20261125.md.
 *   - list 1: count + N (egalt's count switch), build sort key last, owned (first owned switch, 0x1401c8f50), select ->
 *     the pick (record untouched), the preview name (0x1401cb7fb ui_text(0x90, 4, id)) = the file name.
 *   - the deck's main sleeve read 0x1402cec20 answers the pick at 3 screen sites (preview, SETTING UP strip, check mark) and
 *     2 fight sites (card backs 0x14033ee18, deck pile 0x14034d168); in fights only for MY fighter (thinker type +0x10C = 0
 *     User; AI 1, Net 2 = opponent online, replays, spectating), so an opponent deck with the same key never shows it.
 *   - pictures: the supply texture cache is keyed (bank, id), so a fake id gets its own texture. supply_texture_path
 *     0x14006d2c0 gives it "/ui/supply/sleeve/custom/sleeve_cNN.tpc"; the path hash (skins.c's sk_hash_orig, chained)
 *     reads sleeve_000.tpc for it (1024x1024 RGBA, 1 mip); when that file's data is parsed (0x14025e6f7) its page is
 *     renamed sleeve_cNN.dds and gets the PNG's pixels (WIC, scaled to the page's size). Nothing else in the game changes.
 * First build: logs every custom path, every fill and the first fight reads per side (to check the guesses in one fight). */
#include <wincodec.h>
#pragma comment(lib, "ole32.lib")

#define CS_MAX          64
#define CS_GETTER       0x1402cec20ull     /* deck record -> main sleeve (+0x144) */
#define CS_TCOUNT_FN    0x1402800b0ull     /* table_count(table, section) */
#define CS_TEXT_FN      0x140280070ull     /* ui_text(table, section, key) */
#define CS_SITE_PATH    0x14006d2c0ull     /* supply_texture_path(id, bank, sub, buf, cap) */
#define CS_SITE_HASH    0x1403b03b0ull     /* path_hash (skins.c hooks it) */
#define CS_SITE_NBF     0x14025e6f7ull     /* a loaded file's 2NBF check (resource record rbx, data rax) */
#define CS_NBF_YES      0x14025e6ffull
#define CS_NBF_NO       0x14025e726ull
#define CS_SITE_OWNED   0x1401c8f50ull     /* owned(), list 1: lea r10d,[r8+0x4b0]; jmp 0x1401c8f7d */
#define CS_OWNED_NEXT   0x1401c8f7dull
#define CS_OWNED_RET    0x1401c8f45ull     /* epilogue with al */
#define CS_SITE_NAME    0x1401cb7fbull     /* preview: call ui_text(0x90, 4, sleeve id) */
#define CS_BUILD_NEXT   0x1401c7f42ull
#define CS_SELECT_DONE  0x1401c9cd4ull     /* past the "deck changed" flag */
#define CS_REAL_PATH    "/ui/supply/sleeve/sleeve_000.tpc"
#define CS_TAG          "supply/sleeve/custom/sleeve_c"

typedef struct CsFile { wchar_t name[64], title[64]; char u8[64]; uint8_t *px; int w, h, bad; } CsFile;
static CsFile g_cs[CS_MAX];
static int g_cs_n = -1, g_cs_base;
static SRWLOCK g_cs_lock = SRWLOCK_INIT;
static int g_cs_screen_on, g_cs_fight_on, g_cs_tex_on, g_cs_path_logs, g_cs_fill_logs, g_cs_hash_logs;
static int g_cs_fight_logs[2][2];      /* [site card back / deck pile][side]: the first fight shows each pair */
typedef int (*CsCountFn)(int table, int sec);
typedef const wchar_t *(*CsTextFn)(int table, int sec, int key);
typedef uint8_t (*CsPathFn)(int32_t id, int32_t bank, int32_t sub, char *buf, int32_t cap);
static CsCountFn cs_count_fn;          /* the self test swaps it */
static CsTextFn cs_text_fn;
static CsPathFn cs_path_orig;
static SkHashFn cs_hash_prev;

/* ---- the pictures ---------------------------------------------------------------------------------------------------- */
static int cs_cmp(const void *a, const void *b) { return _wcsicmp(((const CsFile *)a)->name, ((const CsFile *)b)->name); }

static void cs_scan(void)
{
    wchar_t dir[MAX_PATH], pat[MAX_PATH], *slash;
    WIN32_FIND_DATAW fd;
    HANDLE h;
    int i;
    g_cs_n = 0;
    if (!GetModuleFileNameW(NULL, dir, MAX_PATH) || (slash = wcsrchr(dir, L'\\')) == NULL) return;
    slash[1] = 0;
    _snwprintf_s(pat, MAX_PATH, _TRUNCATE, L"%scustom_sleeves\\*.png", dir);
    if ((h = FindFirstFileW(pat, &fd)) == INVALID_HANDLE_VALUE) { elog("csleeve: no custom_sleeves\\*.png next to the game"); return; }
    do {
        CsFile *f = &g_cs[g_cs_n];
        wchar_t *dot;
        if ((fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) || wcslen(fd.cFileName) >= 64 || g_cs_n >= CS_MAX) continue;
        memset(f, 0, sizeof *f);
        wcscpy_s(f->name, 64, fd.cFileName);
        wcscpy_s(f->title, 64, fd.cFileName);
        if ((dot = wcsrchr(f->title, L'.')) != NULL) *dot = 0;
        if (!WideCharToMultiByte(CP_UTF8, 0, f->name, -1, f->u8, sizeof f->u8, NULL, NULL)) continue;
        for (i = 0; f->u8[i]; i++) if (f->u8[i] == ' ') f->u8[i] = '|';   /* the picks file is space separated */
        g_cs_n++;
    } while (FindNextFileW(h, &fd));
    FindClose(h);
    qsort(g_cs, (size_t)g_cs_n, sizeof g_cs[0], cs_cmp);
    elog("csleeve: %d custom sleeve picture(s) in custom_sleeves\\", g_cs_n);
}

static int cs_count(void) { if (g_cs_n < 0) cs_scan(); return g_cs_n; }

static int cs_base(void)
{
    if (g_cs_base <= 0 && cs_count_fn) {
        int n = cs_count_fn(0x90, 0x10);
        if (n > 0 && n < 0x4000) g_cs_base = n;
    }
    return g_cs_base;
}

/* custom index of sleeve id, -1 = a real sleeve */
static int cs_index(int32_t id)
{
    int b = cs_base();
    return b > 0 && id >= b && id < b + cs_count() ? id - b : -1;
}

static const GUID cs_clsid_wic = {0xcacaf262, 0x9370, 0x4615, {0xa1, 0x3b, 0x9f, 0x55, 0x39, 0xda, 0x4c, 0x0a}};
static const GUID cs_iid_wic = {0xec5ec8a9, 0xc395, 0x4314, {0x9c, 0x77, 0x54, 0xd7, 0xa9, 0x35, 0xff, 0x70}};
static const GUID cs_fmt_rgba = {0xf5c7ad2d, 0x6a8d, 0x43dd, {0xa7, 0xa8, 0xa2, 0x99, 0x35, 0x26, 0x1a, 0xe9}};

/* PNG (any WIC format) in memory -> w x h RGBA8 (malloc), NULL on failure */
static uint8_t *cs_decode(const void *data, DWORD n, int w, int h)
{
    HRESULT co = CoInitializeEx(NULL, COINIT_MULTITHREADED);
    IWICImagingFactory *f = NULL;
    IWICStream *s = NULL;
    IWICBitmapDecoder *d = NULL;
    IWICBitmapFrameDecode *fr = NULL;
    IWICFormatConverter *cv = NULL;
    IWICBitmapScaler *sc = NULL;
    uint8_t *px = NULL;
    HRESULT hr;
    int step = 0;
    if (SUCCEEDED(hr = CoCreateInstance(&cs_clsid_wic, NULL, CLSCTX_INPROC_SERVER, &cs_iid_wic, (void **)&f)) && ++step &&
        SUCCEEDED(hr = f->lpVtbl->CreateStream(f, &s)) && ++step && SUCCEEDED(hr = s->lpVtbl->InitializeFromMemory(s, (BYTE *)data, n)) && ++step &&
        SUCCEEDED(hr = f->lpVtbl->CreateDecoderFromStream(f, (IStream *)s, NULL, WICDecodeMetadataCacheOnDemand, &d)) && ++step &&
        SUCCEEDED(hr = d->lpVtbl->GetFrame(d, 0, &fr)) && ++step && SUCCEEDED(hr = f->lpVtbl->CreateBitmapScaler(f, &sc)) && ++step &&
        SUCCEEDED(hr = sc->lpVtbl->Initialize(sc, (IWICBitmapSource *)fr, (UINT)w, (UINT)h, WICBitmapInterpolationModeFant)) && ++step &&
        SUCCEEDED(hr = f->lpVtbl->CreateFormatConverter(f, &cv)) && ++step &&   /* last: the scaler may hand back BGRA */
        SUCCEEDED(hr = cv->lpVtbl->Initialize(cv, (IWICBitmapSource *)sc, &cs_fmt_rgba, WICBitmapDitherTypeNone, NULL, 0.0,
                                              WICBitmapPaletteTypeCustom)) && ++step &&
        (px = (uint8_t *)malloc((size_t)w * h * 4)) != NULL && ++step &&
        FAILED(hr = cv->lpVtbl->CopyPixels(cv, NULL, (UINT)w * 4, (UINT)(w * h * 4), px))) {
        free(px);
        px = NULL;
    }
    if (!px) elog("csleeve: picture decode failed at step %d (hr 0x%08lX, COM init 0x%08lX)", step, (unsigned long)hr, (unsigned long)co);
    if (cv) cv->lpVtbl->Release(cv);
    if (sc) sc->lpVtbl->Release(sc);
    if (fr) fr->lpVtbl->Release(fr);
    if (d) d->lpVtbl->Release(d);
    if (s) s->lpVtbl->Release(s);
    if (f) f->lpVtbl->Release(f);
    if (co == S_OK || co == S_FALSE) CoUninitialize();
    return px;
}

/* picture k at w x h, decoded once (kept); NULL if the file can't be read */
static const uint8_t *cs_pixels(int k, int w, int h)
{
    CsFile *f = &g_cs[k];
    const uint8_t *out;
    AcquireSRWLockExclusive(&g_cs_lock);
    if (!f->px && !f->bad) {
        wchar_t path[MAX_PATH], *slash;
        HANDLE fh = INVALID_HANDLE_VALUE;
        DWORD size = 0, got = 0;
        uint8_t *buf = NULL;
        if (GetModuleFileNameW(NULL, path, MAX_PATH) && (slash = wcsrchr(path, L'\\')) != NULL) {
            slash[1] = 0;
            wcscat_s(path, MAX_PATH, L"custom_sleeves\\");
            wcscat_s(path, MAX_PATH, f->name);
            fh = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
        }
        if (fh != INVALID_HANDLE_VALUE) {
            size = GetFileSize(fh, NULL);
            if (size > 0 && size < (64u << 20) && (buf = (uint8_t *)malloc(size)) != NULL && ReadFile(fh, buf, size, &got, NULL) && got == size)
                f->px = cs_decode(buf, size, w, h);
            CloseHandle(fh);
        }
        free(buf);
        if (f->px) { f->w = w; f->h = h; } else f->bad = 1;
        elog("csleeve: %ls %s (%dx%d)", f->name, f->px ? "decoded" : "could NOT be read as a picture", w, h);
    }
    out = f->px && f->w == w && f->h == h ? f->px : NULL;
    ReleaseSRWLockExclusive(&g_cs_lock);
    return out;
}

/* ---- picks ------------------------------------------------------------------------------------------------------------- */
static int cs_pick_of(const uint8_t *rec)     /* the custom picture this deck shows, -1 none */
{
    char key[28];
    const EgPick *p;
    int i;
    if (!rec || cs_count() <= 0) return -1;
    eg_deck_key(rec, key);
    if ((p = eg_pick(key, 0)) == NULL || !p->sl[0]) return -1;
    for (i = 0; i < g_cs_n; i++)
        if (strcmp(g_cs[i].u8, p->sl) == 0) return i;
    return -1;
}

static void cs_set_pick(const uint8_t *rec, int k)   /* k -1 = back to the deck's real sleeve */
{
    char key[28];
    EgPick *p;
    eg_deck_key(rec, key);
    if ((p = eg_pick(key, k >= 0)) == NULL) return;
    if (k < 0 && !p->sl[0]) return;
    snprintf(p->sl, sizeof p->sl, "%s", k >= 0 ? g_cs[k].u8 : "");
    eg_picks_save();
    elog("csleeve: deck %s main sleeve -> %s", key, k >= 0 ? g_cs[k].u8 : "its real sleeve");
}

/* the deck's main sleeve as the screen shows it: the pick's fake id, else record +0x144 */
static int32_t cs_main_screen(const uint8_t *rec)
{
    int32_t id = *(const int32_t *)(rec + 0x144);
    int k = cs_pick_of(rec);
    return k >= 0 ? cs_base() + k : id;
}

/* the same in a fight, only for my fighter (rec = fighter + 0x118; fighter +0x10C thinker type 0 = User) */
static int32_t cs_main_fight(const uint8_t *rec, int site)
{
    int32_t id = *(const int32_t *)(rec + 0x144), type = *(const int32_t *)(rec - 0x118 + 0x10C);
    int k = type == 0 ? cs_pick_of(rec) : -1, side = *(const int32_t *)(rec - 0x118 + 0x108) & 1;
    if (g_cs_fight_logs[site != 0][side] < 3) {
        char key[28];
        g_cs_fight_logs[site != 0][side]++;
        eg_deck_key(rec, key);
        elog("csleeve: fight %s, side %d (thinker %d), deck %s: sleeve %d -> %d%s", site ? "deck pile" : "card back",
             *(const int32_t *)(rec - 0x118 + 0x108), type, key, id, k >= 0 ? cs_base() + k : id, k >= 0 ? " (custom)" : "");
    }
    return k >= 0 ? cs_base() + k : id;
}

/* ---- CHANGE ACCESSORIES list 1 (from egalt's switch hooks) --------------------------------------------------------------- */
static int cs_sw_do(Regs *r, int sw)
{
    int b = cs_base(), n = cs_count(), k;
    const uint8_t *obj;
    if (b <= 0 || n <= 0) return 0;
    switch (sw) {
    case EG_SW_COUNT:     /* count(rcx screen, edx 1) -> r8d, ret at the default */
        r->r8 = (uint32_t)(b + n);
        r->resume = (uint64_t)RVA(eg_sw[EG_SW_COUNT].dflt);
        return 1;
    case EG_SW_BUILD:     /* r15 screen, edi item index -> ebx sort key: ours after every real sleeve */
        if ((int32_t)r->rdi < b) return 0;
        r->rbx = 0x7FFF0000u + (uint32_t)((int32_t)r->rdi - b);
        r->resume = (uint64_t)RVA(CS_BUILD_NEXT);
        return 1;
    case EG_SW_SELECT:    /* rdi screen, r14 = row * 3 */
        obj = (const uint8_t *)r->rdi;
        k = cs_index(eg_record(obj, 1, (int64_t)r->r14));
        cs_set_pick(obj + EG_DECK, k);
        if (k < 0) return 0;                       /* a real sleeve: the game sets it (and the custom pick is gone) */
        r->resume = (uint64_t)RVA(CS_SELECT_DONE);
        return 1;
    default:              /* grid / detail / preview / frame: the game's case 1 draws the fake id through the cache */
        return 0;
    }
}

static int cs_sw(Regs *r, int sw)
{
    int done = 0;
    if (!g_cs_screen_on) return 0;
    GUARDED("csleeve list", done = cs_sw_do(r, sw));
    return done;
}

static void cs_owned_cb(Regs *r)       /* owned(rcx screen, edx 1, r8d id) */
{
    int k = -1;
    GUARDED("csleeve owned", k = cs_index((int32_t)r->r8));
    if (k >= 0) {
        r->rax = (r->rax & ~0xFFull) | 1;
        r->resume = (uint64_t)RVA(CS_OWNED_RET);
        return;
    }
    r->r10 = (uint32_t)((uint32_t)r->r8 + 0x4b0);
    r->resume = (uint64_t)RVA(CS_OWNED_NEXT);
}

static void cs_name_cb(Regs *r)        /* call ui_text(rcx table, edx section, r8d key) -> rax */
{
    int k = -1;
    if ((uint32_t)r->rcx == 0x90 && (uint32_t)r->rdx == 4) GUARDED("csleeve name", k = cs_index((int32_t)r->r8));
    r->rax = k >= 0 ? (uint64_t)g_cs[k].title : (uint64_t)cs_text_fn((int)r->rcx, (int)r->rdx, (int)r->r8);
    r->resume = (uint64_t)RVA(CS_SITE_NAME + 5);
}

/* the 5 getter calls: eax = the answer, then past the call */
static const uint64_t cs_get_va[5] = {0x1401cb666ull, 0x1401ccb58ull, 0x1401cd42dull, 0x14033ee18ull, 0x14034d168ull};
static void cs_get_do(Regs *r, int i)
{
    const uint8_t *rec = (const uint8_t *)r->rcx;
    int32_t id = *(const int32_t *)(rec + 0x144);  /* the game reads it the same way */
    GUARDED("csleeve sleeve read", id = i < 3 ? cs_main_screen(rec) : cs_main_fight(rec, i == 4));
    r->rax = (uint32_t)id;
    r->resume = (uint64_t)RVA(cs_get_va[i] + 5);
}
#define CS_GET_CB(n) static void cs_get_cb##n(Regs *r) { cs_get_do(r, n); }
CS_GET_CB(0) CS_GET_CB(1) CS_GET_CB(2) CS_GET_CB(3) CS_GET_CB(4)
static const MidCb cs_get_cb[5] = {cs_get_cb0, cs_get_cb1, cs_get_cb2, cs_get_cb3, cs_get_cb4};

/* ---- the picture's path, its file, its pixels ------------------------------------------------------------------------ */
static uint8_t cs_path_hook(int32_t id, int32_t bank, int32_t sub, char *buf, int32_t cap)
{
    int k = -1;
    if (bank == 4 || bank == 5) GUARDED("csleeve path", k = cs_index(id));
    if (k >= 0 && buf) {
        snprintf(buf, cap > 0 && cap <= 0x100 ? (size_t)cap : 0x80, "/ui/" CS_TAG "%02d.tpc", k);
        if (g_cs_path_logs++ < 40) elog("csleeve: sleeve %d (bank %d) -> %s (%ls)", id, bank, buf, g_cs[k].name);
        return 1;
    }
    return cs_path_orig(id, bank, sub, buf, cap);
}

static int cs_is_custom_path(const char *p) { return p && strstr(p, CS_TAG) != NULL; }

static void cs_hash_wrap(const char *path, uint32_t *full, uint32_t *stem)
{
    int mine = cs_is_custom_path(path);
    if (mine && g_cs_hash_logs < 20) { g_cs_hash_logs++; elog("csleeve: file %s is read as " CS_REAL_PATH, path); }
    cs_hash_prev(mine ? CS_REAL_PATH : path, full, stem);
}

/* The loaded file (2NBF) registers each page as a resource under its PAGE name, and the cache finds the picture as
 * "<file stem>.dds". Our file is sleeve_000.tpc read under the name sleeve_cNN.tpc: its page is renamed sleeve_cNN.dds (same
 * length) and its pixels become the PNG's, in the loaded buffer, before 0x14025e6d0 parses it (in-game 2026-11-25: without the
 * rename the entry said "-No Data-"). */
static int cs_name_index(const char *name)          /* "...supply/sleeve/custom/sleeve_cNN..." -> NN, -1 */
{
    char s[0x81];
    const char *p;
    memcpy(s, name, 0x80);
    s[0x80] = 0;
    if ((p = strstr(s, CS_TAG)) == NULL) return -1;
    p += sizeof CS_TAG - 1;
    if (p[0] < '0' || p[0] > '9' || p[1] < '0' || p[1] > '9') return -1;
    return (p[0] - '0') * 10 + (p[1] - '0');
}

static int cs_patch_nbf(const char *name, uint8_t *nbf)   /* 1 = patched */
{
    int k = cs_name_index(name), w, h;
    uint8_t *page, *dds;
    uint32_t size;
    const uint8_t *px;
    char pname[0x80];
    if (k < 0 || k >= cs_count() || !nbf || memcmp(nbf, "2NBF", 4) != 0 || *(const uint32_t *)(nbf + 4) != 1) return 0;
    page = nbf + 0x10;
    dds = nbf + *(const uint32_t *)(nbf + 8) + *(const uint32_t *)(page + 0x80);
    size = *(const uint32_t *)(page + 0x88);
    h = *(const int32_t *)(dds + 12);
    w = *(const int32_t *)(dds + 16);
    if (memcmp(dds, "DDS ", 4) != 0 || w <= 0 || h <= 0 || w > 4096 || h > 4096 || size != 128u + (uint32_t)(w * h * 4) ||
        *(const uint32_t *)(dds + 88) != 32 || *(const uint32_t *)(dds + 92) != 0xFFu) {
        elog("csleeve: custom sleeve %d: the loaded file is not a 1-page RGBA .tpc (%dx%d, %u bytes), left alone", k, w, h, size);
        return 0;
    }
    /* a sleeve shows only its card-shaped area: the top-left part where alpha > 0 (698x1016 of 1024x1024, rounded corners).
     * The whole PNG is fitted into that area (user 2026-11-25: "it cuts off some of the image") and keeps the corners. */
    {
        uint8_t *pix = dds + 128;
        int x, y, aw = 0, ah = 0;
        for (y = 0; y < h; y++)
            for (x = 0; x < w; x++)
                if (pix[((size_t)y * w + x) * 4 + 3]) { if (x + 1 > aw) aw = x + 1; if (y + 1 > ah) ah = y + 1; }
        if (!aw || !ah) { aw = w; ah = h; }
        if ((px = cs_pixels(k, aw, ah)) == NULL) return 0;
        for (y = 0; y < ah; y++)
            for (x = 0; x < aw; x++) {
                uint8_t *d = pix + ((size_t)y * w + x) * 4;
                const uint8_t *sp = px + ((size_t)y * aw + x) * 4;
                d[0] = sp[0]; d[1] = sp[1]; d[2] = sp[2];
                d[3] = (uint8_t)(sp[3] * d[3] / 255);
            }
        memset(pname, 0, sizeof pname);
        snprintf(pname, sizeof pname, "sleeve_c%02d.dds", k);
        memcpy(page, pname, sizeof pname);
        if (g_cs_fill_logs++ < 40)
            elog("csleeve: custom sleeve %d (%ls) loaded as page %s (%dx%d, picture fitted to %dx%d)", k, g_cs[k].name, pname, w, h, aw, ah);
    }
    return 1;
}

/* 0x14025e6f7 cmp dword [rax], '2NBF'; jne 0x14025e726  (rbx = the file's resource record, name at +0, rax = its data) */
static void cs_nbf_cb(Regs *r)
{
    GUARDED("csleeve file", cs_patch_nbf((const char *)r->rbx, (uint8_t *)r->rax));
    r->resume = (uint64_t)RVA(*(const uint32_t *)r->rax == 0x46424E32u ? CS_NBF_YES : CS_NBF_NO);
}

/* ---- install ----------------------------------------------------------------------------------------------------------- */
static int cs_calls(uint64_t va, uint64_t target)   /* a 5-byte call rel32 to target */
{
    const uint8_t *s = RVA(va);
    return s[0] == 0xE8 && s + 5 + *(const int32_t *)(s + 1) == RVA(target);
}

static void install_csleeve(void)
{
    static const uint8_t entry16[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57};
    static const uint8_t nbf_b[] = {0x81, 0x38, 0x32, 0x4E, 0x42, 0x46, 0x75, 0x27};   /* cmp dword [rax],'2NBF'; jne +0x27 */
    static const uint8_t owned_b[] = {0x45, 0x8D, 0x90, 0xB0, 0x04, 0x00, 0x00, 0xEB, 0x24};
    int i, ok;
    cs_count_fn = (CsCountFn)RVA(CS_TCOUNT_FN);
    cs_text_fn = (CsTextFn)RVA(CS_TEXT_FN);
    /* pictures first (path + hash + pixels); the list and the reads only if they work */
    ok = g_eg_near && memcmp(RVA(CS_SITE_PATH), entry16, sizeof entry16) == 0 && memcmp(RVA(CS_SITE_NBF), nbf_b, sizeof nbf_b) == 0;
    if (ok && sk_hash_orig) { cs_hash_prev = sk_hash_orig; sk_hash_orig = cs_hash_wrap; }   /* skins.c's hook calls us */
    else if (ok) ok = (cs_hash_prev = (SkHashFn)hook("csleeve path hash", RVA(CS_SITE_HASH), entry16, sizeof entry16, (void *)cs_hash_wrap)) != NULL;
    ok = ok && (cs_path_orig = (CsPathFn)hook("csleeve sleeve path", RVA(CS_SITE_PATH), entry16, sizeof entry16, (void *)cs_path_hook)) != NULL;
    ok = ok && eg_near_hook("csleeve sleeve file", CS_SITE_NBF, nbf_b, sizeof nbf_b, cs_nbf_cb);
    g_cs_tex_on = ok;
    if (ok && g_eg_tabs_on) {   /* CHANGE ACCESSORIES: egalt's switches + owned + name + 3 reads */
        int s = memcmp(RVA(CS_SITE_OWNED), owned_b, sizeof owned_b) == 0 && cs_calls(CS_SITE_NAME, CS_TEXT_FN);
        for (i = 0; s && i < 3; i++) s = cs_calls(cs_get_va[i], CS_GETTER);
        s = s && eg_near_hook("csleeve owned", CS_SITE_OWNED, owned_b, sizeof owned_b, cs_owned_cb);
        s = s && eg_near_hook("csleeve name", CS_SITE_NAME, RVA(CS_SITE_NAME), 5, cs_name_cb);
        for (i = 0; s && i < 3; i++) s = eg_near_hook("csleeve screen sleeve read", cs_get_va[i], RVA(cs_get_va[i]), 5, cs_get_cb[i]);
        g_cs_screen_on = s;
    }
    if (ok) {                   /* fights: card backs + deck pile */
        int s = cs_calls(cs_get_va[3], CS_GETTER) && cs_calls(cs_get_va[4], CS_GETTER);
        for (i = 3; s && i < 5; i++) s = eg_near_hook("csleeve fight sleeve read", cs_get_va[i], RVA(cs_get_va[i]), 5, cs_get_cb[i]);
        g_cs_fight_on = s;
    }
    elog("csleeve: custom sleeves: pictures %s, CHANGE ACCESSORIES Main Sleeves entries %s, fights %s", ok ? "on" : "OFF (not as expected)",
         g_cs_screen_on ? "on" : "OFF", g_cs_fight_on ? "on (my fighter only)" : "OFF");
}

/* ---- self test --------------------------------------------------------------------------------------------------------- */
static int t_cs_count(int table, int sec) { return table == 0x90 && sec == 0x10 ? 343 : 0; }

static void self_test_csleeve(void)
{
    static const uint8_t png[] = {
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0x00, 0x00, 0x00, 0x0D, 0x49, 0x48, 0x44, 0x52, 0x00, 0x00, 0x00, 0x02,
        0x00, 0x00, 0x00, 0x02, 0x08, 0x06, 0x00, 0x00, 0x00, 0x72, 0xB6, 0x0D, 0x24, 0x00, 0x00, 0x00, 0x13, 0x49, 0x44, 0x41,
        0x54, 0x78, 0x9C, 0x63, 0xF8, 0xCF, 0xC0, 0xF0, 0x1F, 0x0C, 0x19, 0x18, 0xFE, 0x83, 0x01, 0x00, 0x49, 0xC8, 0x09, 0xF7,
        0x14, 0x63, 0x32, 0x9D, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82};   /* 2x2: red green / blue white */
    uint8_t *rec = (uint8_t *)calloc(1, 0x400), *obj = (uint8_t *)calloc(1, EG_NEW_SIZE), stack[0x40];
    char buf[0x80];
    uint8_t *px;
    int32_t recs[6] = {5, 0, 0, 344, 0, 0};
    CsCountFn c0 = cs_count_fn;
    int n0 = g_cs_n, b0 = g_cs_base, on0 = g_cs_screen_on;
    Regs r;
    elog("self test: custom sleeves (csleeve.c)");
    CHECK(g_cs_tex_on && g_cs_screen_on && g_cs_fight_on, "csleeve: installed (pictures, Main Sleeves entries, fights)");
    CHECK(RVA(CS_SITE_PATH)[0] == 0xFF && RVA(CS_SITE_NBF)[0] == 0xE9 && RVA(CS_SITE_OWNED)[0] == 0xE9 && RVA(CS_SITE_NAME)[0] == 0xE9 &&
          RVA(cs_get_va[0])[0] == 0xE9 && RVA(cs_get_va[4])[0] == 0xE9, "csleeve: path, pixels, owned, name and the 5 sleeve reads hooked");
    CHECK(cs_hash_prev != NULL && (sk_hash_orig == cs_hash_wrap || RVA(CS_SITE_HASH)[0] == 0xFF), "csleeve: path hash chained");
    px = cs_decode(png, sizeof png, 2, 2);
    CHECK(px && px[0] == 255 && px[1] == 0 && px[2] == 0 && px[3] == 255 && px[4] == 0 && px[5] == 255 && px[12] == 255 && px[15] == 255,
          "csleeve: PNG decoded to RGBA (WIC): red, green ... white");
    if (px) elog("csleeve: test pixels %02X%02X%02X%02X %02X%02X%02X%02X ... %02X%02X%02X%02X", px[0], px[1], px[2], px[3], px[4], px[5],
                 px[6], px[7], px[12], px[13], px[14], px[15]);
    if (rec && obj && px) {
        cs_count_fn = t_cs_count;
        g_cs_base = 0;
        g_cs_n = 2;
        memset(g_cs, 0, 2 * sizeof g_cs[0]);
        wcscpy_s(g_cs[0].name, 64, L"Blue.png"); wcscpy_s(g_cs[0].title, 64, L"Blue"); strcpy_s(g_cs[0].u8, 64, "Blue.png");
        wcscpy_s(g_cs[1].name, 64, L"My Red.png"); wcscpy_s(g_cs[1].title, 64, L"My Red"); strcpy_s(g_cs[1].u8, 64, "My|Red.png");
        g_cs[1].px = px; g_cs[1].w = g_cs[1].h = 2;
        CHECK(cs_base() == 343 && cs_index(343) == 0 && cs_index(344) == 1 && cs_index(345) == -1 && cs_index(342) == -1,
              "csleeve: fake ids 343 / 344 = the 2 pictures after the 343 real sleeves");
        CHECK(cs_path_hook(344, 4, 0, buf, 0x80) == 1 && strcmp(buf, "/ui/supply/sleeve/custom/sleeve_c01.tpc") == 0,
              "csleeve: fake sleeve 344 -> /ui/supply/sleeve/custom/sleeve_c01.tpc");
        CHECK(cs_is_custom_path(buf) && !cs_is_custom_path("/ui/supply/sleeve/sleeve_001.tpc"), "csleeve: the hash redirect knows our paths only");
        {   /* the loaded sleeve_000.tpc read as sleeve_c01.tpc: 2NBF, 1 page "sleeve_000.dds" = DDS 2x2 RGBA */
            static uint8_t nbf[0xB0 + 128 + 16];
            uint8_t *p12;
            uint8_t *dds = nbf + 0xB0;
            static char rn[0x80], real[0x80] = "/ui/supply/sleeve/sleeve_000.tpc";   /* record names are 0x80+ bytes */
            Regs n;
            strcpy_s(rn, sizeof rn, "/ui/supply/sleeve/custom/sleeve_c01.tpc");
            memset(nbf, 0, sizeof nbf);
            memcpy(nbf, "2NBF", 4); *(uint32_t *)(nbf + 4) = 1; *(uint32_t *)(nbf + 8) = 0xB0; *(uint32_t *)(nbf + 12) = 16;
            strcpy_s((char *)nbf + 0x10, 0x80, "sleeve_000.dds");
            *(uint32_t *)(nbf + 0x10 + 0x80) = 0; *(uint32_t *)(nbf + 0x10 + 0x88) = 128 + 16;
            memcpy(dds, "DDS ", 4); *(int32_t *)(dds + 12) = 2; *(int32_t *)(dds + 16) = 2;
            *(uint32_t *)(dds + 88) = 32; *(uint32_t *)(dds + 92) = 0xFF;
            memset(dds + 128, 0x77, 16);
            dds[128 + 3] = 255; dds[128 + 11] = 128;   /* the card area: column 0 (alpha 255 / 128), column 1 transparent */
            dds[128 + 7] = 0; dds[128 + 15] = 0;
            CHECK(cs_patch_nbf(real, nbf) == 0 && dds[128] == 0x77 &&
                  strcmp((char *)nbf + 0x10, "sleeve_000.dds") == 0, "csleeve: the real sleeve_000.tpc is left alone");
            memset(&n, 0, sizeof n);
            n.rbx = (uint64_t)rn; n.rax = (uint64_t)nbf;
            if ((p12 = cs_decode(png, sizeof png, 1, 2)) != NULL) {
                g_cs[1].px = p12; g_cs[1].w = 1; g_cs[1].h = 2;
                cs_nbf_cb(&n);
                CHECK(strcmp((char *)nbf + 0x10, "sleeve_c01.dds") == 0 && dds[0] == 'D' && n.resume == (uint64_t)RVA(CS_NBF_YES) &&
                      memcmp(dds + 128, p12, 3) == 0 && dds[128 + 3] == p12[3] && memcmp(dds + 136, p12 + 4, 3) == 0 &&
                      dds[136 + 3] == (uint8_t)(p12[7] * 128 / 255) && dds[132] == 0x77 && dds[140] == 0x77,
                      "csleeve: sleeve_c01.dds = the whole PNG fitted into the card area (1x2 of 2x2), corners' alpha kept, rest untouched");
                g_cs[1].px = px; g_cs[1].w = g_cs[1].h = 2;
                free(p12);
            }
            nbf[0] = 'X'; cs_nbf_cb(&n);
            CHECK(n.resume == (uint64_t)RVA(CS_NBF_NO), "csleeve: not a 2NBF -> the game's jne");
        }

        /* picks: deck record with a creation time; fighter = rec - 0x118 is not needed for the screen */
        g_eg_nosave = 1; g_eg_loaded = 1; g_eg_npicks = 0;
        memset(obj, 0, EG_NEW_SIZE);
        obj[EG_DECK + 0x1F0] = 0x20; obj[EG_DECK + 0x1F1] = 0x26;
        *(int32_t *)(obj + EG_DECK + 0x144) = 88;
        CHECK(cs_main_screen(obj + EG_DECK) == 88, "csleeve: no pick -> the deck's real sleeve 88");
        *(int32_t **)(obj + g_acc_list_base + 0x28 + 0x18) = recs;
        memset(&r, 0, sizeof r);
        g_cs_screen_on = 1;
        r.rcx = 1; r.rdi = (uint64_t)obj; r.r14 = 3;
        CHECK(cs_sw(&r, EG_SW_SELECT) == 1 && r.resume == (uint64_t)RVA(CS_SELECT_DONE) && cs_main_screen(obj + EG_DECK) == 344 &&
              *(int32_t *)(obj + EG_DECK + 0x144) == 88,
              "csleeve: picking 'My Red' keeps record +0x144 = 88, the screen shows 344");
        {
            char out[512];
            size_t n = eg_picks_format(out, sizeof out);
            CHECK(n > 0 && strstr(out, " sl=My|Red.png\n") != NULL, "csleeve: the pick is written as sl=My|Red.png");
            g_eg_npicks = 0;
            eg_picks_parse(strstr(out, "\n") + 1);
            CHECK(g_eg_npicks == 1 && strcmp(g_eg_picks[0].sl, "My|Red.png") == 0 && cs_pick_of(obj + EG_DECK) == 1,
                  "csleeve: ... and read back");
        }
        {   /* fight: my fighter (thinker 0) shows it, the opponent (2 Net) with the same deck does not */
            uint8_t *fighter = rec;
            memcpy(fighter + 0x118, obj + EG_DECK, 0x200);
            *(int32_t *)(fighter + 0x10C) = 0;
            CHECK(cs_main_fight(fighter + 0x118, 0) == 344, "csleeve: fight, my fighter -> 344");
            *(int32_t *)(fighter + 0x10C) = 2;
            CHECK(cs_main_fight(fighter + 0x118, 1) == 88, "csleeve: fight, the online opponent with the same key -> 88");
            *(int32_t *)(fighter + 0x10C) = 1;
            CHECK(cs_main_fight(fighter + 0x118, 1) == 88, "csleeve: fight, a CPU -> 88");
        }
        r.r14 = 0;    /* a real sleeve (5): the game sets it, the pick goes */
        r.resume = 0;
        CHECK(cs_sw(&r, EG_SW_SELECT) == 0 && r.resume == 0 && cs_main_screen(obj + EG_DECK) == 88, "csleeve: picking a real sleeve drops the pick");
        r.rdx = 1; r.r8 = 0;
        CHECK(cs_sw(&r, EG_SW_COUNT) == 1 && r.r8 == 345 && r.resume == (uint64_t)RVA(eg_sw[EG_SW_COUNT].dflt), "csleeve: Main Sleeves count 343 + 2");
        r.rdi = 344; r.rbx = 0;
        CHECK(cs_sw(&r, EG_SW_BUILD) == 1 && r.rbx == 0x7FFF0001u && r.resume == (uint64_t)RVA(CS_BUILD_NEXT), "csleeve: build: ours sort last");
        r.rdi = 10; r.resume = 0;
        CHECK(cs_sw(&r, EG_SW_BUILD) == 0 && r.resume == 0, "csleeve: build: a real sleeve is the game's");
        CHECK(cs_sw(&r, EG_SW_GRID) == 0, "csleeve: grid: the game's case 1 (the fake id draws through the cache)");
        r.r8 = 343; r.rax = 0; cs_owned_cb(&r);
        CHECK((r.rax & 0xFF) == 1 && r.resume == (uint64_t)RVA(CS_OWNED_RET), "csleeve: owned: a picture is always owned");
        r.r8 = 5; cs_owned_cb(&r);
        CHECK(r.r10 == 5 + 0x4b0 && r.resume == (uint64_t)RVA(CS_OWNED_NEXT), "csleeve: owned: a real sleeve -> the game's flag 0x4b0 + id");
        r.rcx = 0x90; r.rdx = 4; r.r8 = 344; r.rsp = (uint64_t)stack;
        cs_name_cb(&r);
        CHECK(r.rax == (uint64_t)g_cs[1].title && wcscmp((const wchar_t *)r.rax, L"My Red") == 0 && r.resume == (uint64_t)RVA(CS_SITE_NAME + 5),
              "csleeve: preview name = the file name");
        g_cs[1].px = NULL;
        g_eg_npicks = 0; g_eg_loaded = 0; g_eg_nosave = 0;
    }
    free(px);
    free(rec);
    free(obj);
    cs_count_fn = c0; g_cs_n = n0; g_cs_base = b0; g_cs_screen_on = on0;
}
