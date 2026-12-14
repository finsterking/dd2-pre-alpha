/* ---- v10.6.79: CPU opponent versions (cpuversion.c, included by vgdd2_engine.c before replay.c) ---------------------
 *
 * The CPU FIGHT list (menu::CpuFight, update 0x1401eb7d0, hooked by replay.c) shows one plate per row of the achievement
 * table's section 1 for the chosen regulation. List builder 0x1401f0230: entries of 0xa0 bytes at menu+0x24f30, count
 * +0x24f24; entry +0x0c = character, +0x10 / +0x34 / +0x58 / +0x7c = copies of the four recipe rows (36 bytes, recipe id
 * first) behind Very Hard / Hard / Normal / Easy. A fighter can have several VERSIONS: another row of the same character
 * (four other decks, appended at the end of the table: the Fighter accessory reads rows 0..N-1 by character) or a
 * linked character (Kai / Reverse Kai). modloader/cache/runtime/cpu_versions.tsv (mod Updated_Fighters, written by
 * build_presets.py) lists them:
 *     v <TAB> group <TAB> regulation <TAB> character <TAB> first recipe id of the row <TAB> label
 *     ai <TAB> N          an AI file pair lua/fight_ai/fight_ai_NNNN.bla + fight_ai_var_NNNN.bla served by the mod loader
 *     name <TAB> character <TAB> recipe id <TAB> label (UTF-8)   (2026-12-03, tester add-on by Tristen: the deck's name,
 *                         shown instead of EASY / NORMAL / HARD / VERY HARD by cpudecknames.c; written by addon_fighters.py
 *                         for our own fighters' decks only)
 * The builder hook keeps one version per group (the chosen one), at the place of the group's first row on the list.
 * F7, L1 / R1 or the VERSION button (drawn by replay.c, left of REPLAYS) switch the fighter under the cursor: the menu rebuilds
 * its list the way the STANDARD / VINTAGE switch does. That is state 1 with button 1 (0x1401f1620, case 1: flip the
 * regulation, rebuild, 0x1401efb70 relays the plates, back to state 0), so the regulation is flipped first and the
 * game flips it back. The AI loader 0x1401726d0 asks 0x1403a6fa0 whether lua/fight_ai/fight_ai_NNNN.bla is in the
 * archive and loads fight_ai_0099 when it is not; for a listed N the hook answers yes and the mod loader's resource hook
 * serves the file. Without the file nothing changes. Everything runs under GUARDED.
 */

#define CV_MAX_GROUPS   128
#define CV_MAX_MEMBERS  8
#define CV_MAX_AI       512
#define CPU_ENTRY       0xa0
#define CPU_ENTRIES     0x24f30
#define CPU_COUNT       0x24f24
#define CPU_REG         0x4a48
#define CPU_LIST        0x138
#define CPU_VISIBLE     0x108
#define CPU_STATE       0x118
#define CPU_NEXT        0x11c
#define CPU_CHANGING    0x124
#define CPU_FRAMES      0x128
#define CPU_BUTTON      0x238

typedef struct CvMember { int reg, chara, sig; char label[32]; } CvMember;
typedef struct CvGroup { int key, n; CvMember m[CV_MAX_MEMBERS]; } CvGroup;
static CvGroup cv_groups[CV_MAX_GROUPS];
static int cv_ngroups;
static int cv_ai[CV_MAX_AI], cv_nai;
static volatile int cv_active[CV_MAX_GROUPS];
static volatile unsigned cv_present[CV_MAX_GROUPS][3];       /* per regulation (1, 2): members seen in the last build */
/* v10.6.85: each member's list entry as the last build made it. The draw (CpuFight vf31 0x1401eaf60 -> 0x1401ecea0) copies
 * every plate's entry out of menu+0x24f30 each frame, so writing another member's entry over the shown one flips the plate
 * in place: no rebuild, no cursor or focus change (user: "why cant it just flip without going to the top ... seamless"). */
static uint8_t cv_entry[CV_MAX_GROUPS][CV_MAX_MEMBERS][CPU_ENTRY];
static volatile unsigned cv_saved[CV_MAX_GROUPS];                /* members whose entry is in cv_entry */
static volatile LONG cv_req;                                  /* +1 / -1 = next / previous version of the fighter under the cursor */
static volatile int cv_cursor_group = -1, cv_cursor_member = -1;
static int cv_hooked, cv_ai_hooked;
#define CV_MAX_NAMES    256
typedef struct CvName { int chara, recipe; float wk; wchar_t text[32]; } CvName;   /* wk: cpudecknames.c's width per unit of height */
static CvName cv_names[CV_MAX_NAMES];
static int cv_nnames;

/* our deck name for (character, recipe), NULL = the game's label */
static CvName *cv_name_of(int chara, int recipe)
{
    int i;
    for (i = 0; i < cv_nnames; i++)
        if (cv_names[i].chara == chara && cv_names[i].recipe == recipe) return &cv_names[i];
    return NULL;
}

typedef void (*CvBuildFn)(uint8_t *menu);
typedef uint8_t *(*CvListItemFn)(uint8_t *list, int index);
typedef int (*CvGridIndexFn)(uint8_t *grid);
typedef int (*CvExistsFn)(const char *path);
static CvBuildFn cv_build_orig;
static CvExistsFn cv_exists_orig;

/* first recipe id of an entry (or of a row's four ids): the version's signature */
static int cv_sig(const uint8_t *entry)
{
    int k;
    for (k = 0; k < 4; k++) {
        int id = *(const int16_t *)(entry + 0x10 + 0x24 * k);
        if (id > 0) return id;
    }
    return 0;
}

static int cv_find(int reg, int chara, int sig, int *member)
{
    int g, k;
    for (g = 0; g < cv_ngroups; g++)
        for (k = 0; k < cv_groups[g].n; k++) {
            const CvMember *m = &cv_groups[g].m[k];
            if (m->reg == reg && m->chara == chara && m->sig == sig) { if (member) *member = k; return g; }
        }
    return -1;
}

/* the text of cpu_versions.tsv; returns the number of groups */
static int cv_parse(const char *text)
{
    const char *p = text;
    cv_ngroups = 0; cv_nai = 0; cv_nnames = 0;
    while (p && *p) {
        char line[256], *t[6], *ctx = NULL;
        const char *nl = strchr(p, '\n');
        size_t len = nl ? (size_t)(nl - p) : strlen(p);
        int n = 0;
        if (len >= sizeof line) len = sizeof line - 1;
        memcpy(line, p, len);
        line[len] = 0;
        if (len && line[len - 1] == '\r') line[len - 1] = 0;
        p = nl ? nl + 1 : NULL;
        t[0] = strtok_s(line, "\t", &ctx);
        while (t[n] && n < 5) { n++; t[n] = strtok_s(NULL, "\t", &ctx); }
        if (n == 5 && t[5]) n = 6;                                    /* n = the number of fields read */
        if (!t[0]) continue;
        if (!strcmp(t[0], "ai") && n >= 2) {
            if (cv_nai < CV_MAX_AI) cv_ai[cv_nai++] = atoi(t[1]);
        } else if (!strcmp(t[0], "name") && n >= 4) {
            wchar_t w[32];
            CvName *c;
            if (MultiByteToWideChar(CP_UTF8, 0, t[3], -1, w, 32) > 1) {          /* empty / over 31: the game's label */
                if ((c = cv_name_of(atoi(t[1]), atoi(t[2]))) == NULL && cv_nnames < CV_MAX_NAMES) c = &cv_names[cv_nnames++];
                if (c) { c->chara = atoi(t[1]); c->recipe = atoi(t[2]); c->wk = 0; wcscpy_s(c->text, 32, w); }   /* a later line wins */
            }
        } else if (!strcmp(t[0], "v") && n >= 5) {
            int key = atoi(t[1]), g;
            for (g = 0; g < cv_ngroups && cv_groups[g].key != key; g++) {}
            if (g == cv_ngroups) {
                if (cv_ngroups >= CV_MAX_GROUPS) continue;
                memset(&cv_groups[g], 0, sizeof cv_groups[g]);
                cv_groups[g].key = key;
                cv_active[g] = 0;
                cv_ngroups++;
            }
            if (cv_groups[g].n < CV_MAX_MEMBERS) {
                CvMember *m = &cv_groups[g].m[cv_groups[g].n++];
                m->reg = atoi(t[2]); m->chara = atoi(t[3]); m->sig = atoi(t[4]);
                strcpy_s(m->label, sizeof m->label, n >= 6 && t[5] ? t[5] : "");
            }
        }
    }
    return cv_ngroups;
}

static void cv_load(void)
{
    char path[MAX_PATH], *slash, *text;
    FILE *f = NULL;
    long size;
    if (!GetModuleFileNameA(NULL, path, MAX_PATH) || (slash = strrchr(path, '\\')) == NULL) return;
    slash[1] = 0;
    strcat_s(path, MAX_PATH, "modloader\\cache\\runtime\\cpu_versions.tsv");
    if (fopen_s(&f, path, "rb") != 0 || !f) return;
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (size > 0 && size < 1 << 20 && (text = (char *)calloc(1, (size_t)size + 1)) != NULL) {
        if (fread(text, 1, (size_t)size, f) == (size_t)size) cv_parse(text);
        free(text);
    }
    fclose(f);
    elog("cpu versions: %d fighters with versions, %d AI files, %d deck names (cpu_versions.tsv)", cv_ngroups, cv_nai, cv_nnames);
}

/* keep the chosen version of every group, at the place of the group's first entry */
static void cv_filter(uint8_t *m)
{
    static uint8_t buf[256 * CPU_ENTRY];
    int gi[256], mi[256], placed[CV_MAX_GROUPS];
    int reg = *(int32_t *)(m + CPU_REG), n = *(int32_t *)(m + CPU_COUNT), i, j, out = 0;
    uint8_t *e = *(uint8_t **)(m + CPU_ENTRIES);
    if (!cv_ngroups || !e || n <= 0 || n > 256 || reg < 1 || reg > 2) return;
    memset(placed, 0, sizeof placed);
    for (i = 0; i < cv_ngroups; i++) cv_present[i][reg] = 0;
    for (i = 0; i < n; i++) {
        uint8_t *x = e + (size_t)i * CPU_ENTRY;
        mi[i] = 0;
        gi[i] = cv_find(reg, *(int32_t *)(x + 0xc), cv_sig(x), &mi[i]);
        if (gi[i] >= 0) {
            cv_present[gi[i]][reg] |= 1u << mi[i];
            memcpy(cv_entry[gi[i]][mi[i]], x, CPU_ENTRY);
            cv_saved[gi[i]] |= 1u << mi[i];
        }
    }
    for (i = 0; i < n; i++) {
        int g = gi[i], pick = i;
        if (g < 0) { memcpy(buf + (size_t)out++ * CPU_ENTRY, e + (size_t)i * CPU_ENTRY, CPU_ENTRY); continue; }
        if (placed[g]) continue;
        for (j = 0; j < n; j++)
            if (gi[j] == g && mi[j] == cv_active[g]) { pick = j; break; }
        if (gi[pick] != g || mi[pick] != cv_active[g]) cv_active[g] = mi[i];   /* the chosen one is not on this list */
        memcpy(buf + (size_t)out++ * CPU_ENTRY, e + (size_t)pick * CPU_ENTRY, CPU_ENTRY);
        placed[g] = 1;
    }
    memcpy(e, buf, (size_t)out * CPU_ENTRY);
    *(int32_t *)(m + CPU_COUNT) = out;
}

static void cv_build_hook(uint8_t *m)
{
    cv_build_orig(m);
    GUARDED("cpu versions list", cv_filter(m));
}

/* the next (dir 1) or previous (dir -1) version of group g on the list of regulation reg from member k (k if it is alone) */
static int cv_next_member(int g, int k, int reg, int dir)
{
    int i, n = cv_groups[g].n;
    unsigned seen = cv_present[g][reg];
    for (i = 1; i <= n; i++) {
        int c = ((k + dir * i) % n + n) % n;
        if (seen & (1u << c)) return c;
    }
    return k;
}

/* ---- controller: L1 / R1 while the cursor is on a fighter with versions (v10.6.82) ----------------------------------------
 * Pads reach the game two ways: XInput (Xbox pads) and Steam Input (ISteamController008 digital actions, 0x1403c3810: a
 * PlayStation pad through Steam). Both end in the pad object lc::input::LcInputPadWin ([0x140bff1f0] + 0x10, vtable
 * 0x14083dd50) as the game's own button bits, and 0x1403cb8d0 latches them once a frame into 5 entries of 0x2f8 bytes at
 * +0xee0 (+0 held, +8 pressed). L1 = 0x10000, R1 = 0x20000: the default pad assignment 0x1403a2b50 gives pad buttons 8 / 9
 * (XInput's LB / RB bit numbers) those bits, and a live read of the user's PS4 pad through Steam Input showed the same
 * (2026-11-06; 10.6.82 listened to 0x8000 / 0x4000, which are face buttons: "l1 r1 do not work"). D-pad 1 / 2 / 4 / 8,
 * decide 0x2000, back 0x1000. 10.6.81 hooked XInputGetState, which a PS4 pad through Steam never passes. The game does
 * nothing with L1 / R1 on this list (seen live), so they are only read. */
#define CV_PAD_GLOBAL   0x140bff1f0ull
#define CV_PAD_VTABLE   0x14083dd50ull
#define CV_PAD_LATCHED  0xee0
#define CV_PAD_STRIDE   0x2f8
#define CV_PAD_L        0x10000u
#define CV_PAD_R        0x20000u
static uint32_t cv_pad_prev;
static int cv_pad_ok;                                           /* the latch code is as expected (install_cpu_versions) */

/* the game's pad object, or NULL */
static const uint8_t *cv_pad_object(void)
{
    const uint8_t *app, *pad;
    if (!cv_pad_ok) return NULL;
    app = *(const uint8_t *const *)RVA(CV_PAD_GLOBAL);
    if (!app) return NULL;
    pad = *(const uint8_t *const *)(app + 0x10);
    return pad && *(const uint8_t *const *)pad == RVA(CV_PAD_VTABLE) ? pad : NULL;
}

/* the buttons held on any pad entry this frame */
static uint32_t cv_pad_held(const uint8_t *pad)
{
    uint32_t held = 0;
    int k;
    if (!pad) return 0;
    for (k = 0; k < 5; k++) held |= *(const uint32_t *)(pad + CV_PAD_LATCHED + k * CV_PAD_STRIDE);
    return held;
}

/* one frame of buttons: -1 = L pressed (previous version), 1 = R pressed (next), 0 = neither */
static LONG cv_pad_request(uint32_t held)
{
    uint32_t down = held & ~cv_pad_prev;
    cv_pad_prev = held;
    return (down & CV_PAD_L) ? -1 : (down & CV_PAD_R) ? 1 : 0;
}

static int cv_count_present(int g, int reg)
{
    int c = 0;
    unsigned seen = cv_present[g][reg];
    while (seen) { c += seen & 1; seen >>= 1; }
    return c;
}

/* the plate the cursor was on when a switch was asked for. The rebuild reuses the STANDARD / VINTAGE switch, which leaves the
 * menu's FOCUS on that tab at the top of the screen (list +0x100 = CPU_BUTTON = 1: the list's focused item; the fighter grid
 * is item 0) and the grid's cursor on its first plate (user: "still goes to top of the screen"; 10.6.82 moved only the
 * grid's cursor, the focus stayed on the tab, seen live 2026-11-06). The first idle frame after the rebuild focuses the grid
 * at that plate with the list's own select 0x140073cd0(list, item 0, index): focus, cursor + scroll into view (0x14006ff60)
 * and the plates' focus look (0x140076850). */
static int cv_restore = -1;
typedef void (*CvListSelectFn)(uint8_t *list, int item, int index);

/* every frame of the CPU FIGHT menu (replay.c's update hook, before the menu's own update); 1 = skip that update */
static int cv_menu_frame(uint8_t *m)
{
    int reg, n, idx = -1, g = -1, mem = -1;
    LONG req, pad;
    uint32_t held;
    uint8_t *e, *grid;
    if (!cv_ngroups || !cv_hooked) return 0;
    held = cv_pad_held(cv_pad_object());
    if (!*(uint8_t *)(m + CPU_VISIBLE) || *(int32_t *)(m + CPU_STATE) != 0 || *(uint8_t *)(m + CPU_CHANGING) ||
        *(int32_t *)(m + CPU_FRAMES) <= 0) {
        cv_cursor_group = -1;
        cv_pad_prev = held;                                           /* a press during the rebuild does not count later */
        InterlockedExchange(&cv_req, 0);
        return 0;
    }
    reg = *(int32_t *)(m + CPU_REG);
    n = *(int32_t *)(m + CPU_COUNT);
    e = *(uint8_t **)(m + CPU_ENTRIES);
    grid = ((CvListItemFn)RVA(0x140073930))(m + CPU_LIST, 0);          /* as 0x1401f1620 case 0 finds the chosen plate */
    if (grid && *(int32_t *)(m + CPU_LIST + 0x14) > 0) idx = ((CvGridIndexFn)RVA(0x140194a40))(grid);
    if (cv_restore >= 0) {
        int want = cv_restore;
        cv_restore = -1;
        if (grid && *(int32_t *)(m + CPU_LIST + 0x14) > 0 && want < n) {
            ((CvListSelectFn)RVA(0x140073cd0))(m + CPU_LIST, 0, want);
            idx = ((CvGridIndexFn)RVA(0x140194a40))(grid);
            elog("cpu versions: focus back on the fighter list, plate %d", idx);
        }
    }
    if (*(int32_t *)(m + CPU_BUTTON) != 0) idx = -1;                   /* focus on a button (tab, REPLAYS ...): no fighter */
    if (e && idx >= 0 && idx < n && reg >= 1 && reg <= 2) {
        uint8_t *x = e + (size_t)idx * CPU_ENTRY;
        g = cv_find(reg, *(int32_t *)(x + 0xc), cv_sig(x), &mem);
        if (g >= 0 && cv_count_present(g, reg) < 2) g = -1;
    }
    cv_cursor_member = g >= 0 ? mem : -1;
    cv_cursor_group = g;
    pad = cv_pad_request(held);
    req = InterlockedExchange(&cv_req, 0);
    if (!req) req = pad;
    if (req && g >= 0) {
        int next = cv_next_member(g, mem, reg, req < 0 ? -1 : 1);
        if (next != mem && (cv_saved[g] & (1u << next))) {          /* in place: the plate is drawn from its entry */
            memcpy(e + (size_t)idx * CPU_ENTRY, cv_entry[g][next], CPU_ENTRY);
            cv_active[g] = next;
            cv_cursor_member = next;
            elog("cpu versions: character %d -> %s (%s, in place)", cv_groups[g].m[next].chara, cv_groups[g].m[next].label,
                 pad && req == pad ? (pad < 0 ? "L1" : "R1") : "F7 / button");
            return 0;
        }
        if (next != mem) {                                            /* no saved entry (cannot happen after a build): rebuild */
            cv_active[g] = next;
            cv_restore = idx;                                         /* the group keeps its place on the rebuilt list */
            *(int32_t *)(m + CPU_REG) = reg == 1 ? 2 : 1;               /* state 1 / button 1 flips it back and rebuilds */
            *(int32_t *)(m + CPU_BUTTON) = 1;
            *(int32_t *)(m + CPU_NEXT) = 1;
            *(uint8_t *)(m + CPU_CHANGING) = 1;
            elog("cpu versions: character %d -> %s (%s)", cv_groups[g].m[next].chara, cv_groups[g].m[next].label,
                 pad && req == pad ? (pad < 0 ? "L1" : "R1") : "F7 / button");
            return 1;                                                 /* state 0 must not run with the flipped regulation */
        }
    }
    return 0;
}

static void cv_request(void) { InterlockedExchange(&cv_req, 1); }     /* F7 / the button: the next version */

/* the VERSION button's text for the fighter under the cursor, or NULL: no button */
static const char *cv_button_label(char *out, size_t len)
{
    int g = cv_cursor_group, k = cv_cursor_member;
    if (g < 0 || g >= cv_ngroups || k < 0 || k >= cv_groups[g].n) return NULL;
    _snprintf_s(out, len, _TRUNCATE, "VERSION: %s  (L1 / R1, F7)", cv_groups[g].m[k].label[0] ? cv_groups[g].m[k].label : "?");
    return out;
}

/* "lua/fight_ai/fight_ai_NNNN.bla" or "..._var_NNNN.bla" with a listed N */
static int cv_ai_listed(const char *path)
{
    const char *p;
    int n, i;
    if (!path || !cv_nai) return 0;
    p = strstr(path, "fight_ai_");
    if (!p) return 0;
    p += 9;
    if (!strncmp(p, "var_", 4)) p += 4;
    if (p[0] < '0' || p[0] > '9') return 0;
    n = atoi(p);
    while (*p >= '0' && *p <= '9') p++;
    if (_stricmp(p, ".bla") != 0) return 0;      /* the plain name only (the load alias "...bla_NNNN" is not asked) */
    for (i = 0; i < cv_nai; i++) if (cv_ai[i] == n) return 1;
    return 0;
}

static int cv_exists_hook(const char *path)
{
    int r = cv_exists_orig(path);
    if (!r) { GUARDED("cpu versions ai", r = cv_ai_listed(path)); }
    return r;
}

/* the file check's prologue has 12 movable bytes before a rel32 call: "mov rax, detour; jmp rax" (rax is free there) */
static void *cv_hook12(const char *name, uint8_t *site, const uint8_t *expect, void *detour)
{
    uint8_t *tramp;
    DWORD old;
    if (memcmp(site, expect, 12) != 0) { elog("hook %s: unexpected bytes at %p, NOT installed", name, (void *)site); return NULL; }
    tramp = (uint8_t *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    if (!tramp) return NULL;
    memcpy(tramp, site, 12);
    tramp[12] = 0xFF; tramp[13] = 0x25; memset(tramp + 14, 0, 4);              /* jmp [rip+0] -> site + 12 */
    *(uint64_t *)(tramp + 18) = (uint64_t)(site + 12);
    if (!VirtualProtect(site, 12, PAGE_EXECUTE_READWRITE, &old)) return NULL;
    site[0] = 0x48; site[1] = 0xB8; *(uint64_t *)(site + 2) = (uint64_t)detour;  /* mov rax, imm64 */
    site[10] = 0xFF; site[11] = 0xE0;                                           /* jmp rax */
    VirtualProtect(site, 12, old, &old);
    FlushInstructionCache(GetCurrentProcess(), site, 12);
    elog("hook %s installed at %p", name, (void *)site);
    return tramp;
}

static void install_cpu_versions(void)
{
    static const uint8_t build_bytes[] = {0x40, 0x53, 0x55, 0x56, 0x57, 0x41, 0x55, 0x41, 0x56, 0x48, 0x83, 0xEC, 0x28,
                                          0x48, 0x8B, 0xF9};
    static const uint8_t exists_bytes[] = {0x40, 0x53, 0x48, 0x81, 0xEC, 0x20, 0x08, 0x00, 0x00, 0x48, 0x8B, 0xD9};
    static const uint8_t item_bytes[] = {0x85, 0xD2, 0x78, 0x14, 0x3B, 0x51, 0x14, 0x7D, 0x0F};
    static const uint8_t index_bytes[] = {0x80, 0xB9, 0xA8, 0x00, 0x00, 0x00, 0x00};
    static const uint8_t select_bytes[] = {0x85, 0xD2, 0x78, 0x7C, 0x48, 0x89, 0x5C, 0x24, 0x08, 0x57};    /* 0x140073cd0 */
    /* the pad latch: [0x140bff1f0] + 0x10 (0x1403bca10), entries at +0x1064 - 0x184 = +0xee0, 0x2f8 apart */
    static const uint8_t latch_ptr[] = {0x48, 0x8B, 0x0D, 0xD9, 0x27, 0x84, 0x00, 0x48, 0x8B, 0x49, 0x10};
    static const uint8_t latch_first[] = {0x48, 0x8D, 0x99, 0x64, 0x10, 0x00, 0x00};
    static const uint8_t latch_held[] = {0x8B, 0x8B, 0x7C, 0xFE, 0xFF, 0xFF};
    static const uint8_t latch_next[] = {0x48, 0x81, 0xC3, 0xF8, 0x02, 0x00, 0x00};
    if (memcmp(RVA(0x140073930), item_bytes, sizeof item_bytes) != 0 || memcmp(RVA(0x140194a40), index_bytes, sizeof index_bytes) != 0 ||
        memcmp(RVA(0x140073cd0), select_bytes, sizeof select_bytes) != 0) {
        elog("cpu versions: list cursor functions not as expected, NOT installed");
        return;
    }
    cv_pad_ok = !memcmp(RVA(0x1403bca10), latch_ptr, sizeof latch_ptr) && !memcmp(RVA(0x1403cb8eb), latch_first, sizeof latch_first) &&
                !memcmp(RVA(0x1403cb93b), latch_held, sizeof latch_held) && !memcmp(RVA(0x1403cbce2), latch_next, sizeof latch_next);
    elog(cv_pad_ok ? "cpu versions: L1 / R1 read from the game's pad state (Xbox and Steam pads)"
                   : "cpu versions: pad latch not as expected, L1 / R1 off (F7 and the button still work)");
    cv_build_orig = (CvBuildFn)hook("cpu versions list builder", RVA(0x1401f0230), build_bytes, sizeof build_bytes, (void *)cv_build_hook);
    cv_hooked = cv_build_orig != NULL;
    cv_exists_orig = (CvExistsFn)cv_hook12("cpu versions ai files", RVA(0x1403a6fa0), exists_bytes, (void *)cv_exists_hook);
    cv_ai_hooked = cv_exists_orig != NULL;
    cv_load();                                   /* the self test runs from build\: no file there, nothing loaded */
}

static void self_test_cpu_versions(void)
{
    static const char tsv[] = "v\t1\t1\t1\t32\tORIGINAL\r\nv\t1\t1\t1\t432\tUPDATED\r\nv\t7\t2\t49\t150\tKAI\r\n"
                              "v\t7\t2\t61\t290\tREVERSE KAI\r\nai\t5032\n";
    uint8_t *m = (uint8_t *)calloc(1, CPU_ENTRIES + 0x100), *e = (uint8_t *)calloc(8, CPU_ENTRY), *items = (uint8_t *)calloc(2, 0x190);
    static const int chara[5] = {1, 2, 1, 3, 4}, sig[5] = {32, 34, 432, 38, 0};
    int i, ok;
    elog("cpu versions self test");
    CHECK(cv_hooked && RVA(0x1401f0230)[0] == 0xFF, "cpu versions: list builder hooked");
    CHECK(cv_ai_hooked && RVA(0x1403a6fa0)[0] == 0x48 && RVA(0x1403a6fa0)[1] == 0xB8 && RVA(0x1403a6fa0)[10] == 0xFF,
          "cpu versions: AI file check hooked (12-byte jump)");
    CHECK(cv_parse(tsv) == 2 && cv_groups[0].n == 2 && cv_groups[1].n == 2 && cv_nai == 1 && cv_ai[0] == 5032 &&
          !strcmp(cv_groups[1].m[1].label, "REVERSE KAI"), "cpu versions: file parsed (2 fighters, 1 AI file)");
    CHECK(cv_ai_listed("lua/fight_ai/fight_ai_5032.bla") && cv_ai_listed("lua/fight_ai/fight_ai_var_5032.bla") &&
          !cv_ai_listed("lua/fight_ai/fight_ai_0100.bla") && !cv_ai_listed("lua/fight_ai/fight_ai_5032.bla_0003") &&
          !cv_ai_listed("ui/fight/fight_ai_5032.png"), "cpu versions: only the listed AI files are reported present");
    /* a fake CPU FIGHT menu: Yuki (original), 2, Yuki (updated), 3, 4 (no decks) on the standard list */
    *(uint8_t **)(m + CPU_ENTRIES) = e;
    for (i = 0; i < 5; i++) {
        *(int32_t *)(e + i * CPU_ENTRY + 0xc) = chara[i];
        *(int16_t *)(e + i * CPU_ENTRY + 0x10 + (i == 4 ? 0x24 : 0)) = (int16_t)(i == 4 ? 99 : sig[i]);
    }
    *(int32_t *)(m + CPU_COUNT) = 5;
    *(int32_t *)(m + CPU_REG) = 1;
    cv_filter(m);
    ok = *(int32_t *)(m + CPU_COUNT) == 4 && cv_sig(e) == 32 && *(int32_t *)(e + CPU_ENTRY + 0xc) == 2 &&
         *(int32_t *)(e + 2 * CPU_ENTRY + 0xc) == 3 && cv_present[0][1] == 3;
    CHECK(ok, "cpu versions: one Yuki on the list (the original), the others kept in order");
    /* the cursor on Yuki, F7: the regulation is pre-flipped and state 1 / button 1 asked for */
    *(uint8_t *)(m + CPU_VISIBLE) = 1;
    *(int32_t *)(m + CPU_FRAMES) = 3;
    *(int32_t *)(m + CPU_LIST + 0x14) = 1;
    *(uint8_t **)(m + CPU_LIST + 0x20) = items;
    *(int32_t *)(items + 0x74) = -1; *(int32_t *)(items + 0x5c) = 2; *(int32_t *)(items + 0x60) = 0;   /* index 0 */
    cv_request();
    i = cv_menu_frame(m);
    CHECK(i == 0 && cv_active[0] == 1 && cv_sig(e) == 432 && *(int32_t *)(e + 0xc) == 1 && *(int32_t *)(m + CPU_COUNT) == 4 &&
          *(int32_t *)(m + CPU_REG) == 1 && *(int32_t *)(m + CPU_BUTTON) == 0 && *(int32_t *)(m + CPU_NEXT) == 0 &&
          *(uint8_t *)(m + CPU_CHANGING) == 0 && *(int32_t *)(e + CPU_ENTRY + 0xc) == 2,
          "cpu versions: F7 on Yuki flips her plate in place (no rebuild, the menu untouched)");
    cv_request();
    i = cv_menu_frame(m);
    CHECK(i == 0 && cv_active[0] == 0 && cv_sig(e) == 32, "cpu versions: F7 again flips her back in place");
    /* without a saved entry the switch falls back to the rebuild (state 1 / button 1, regulation pre-flipped) */
    cv_saved[0] &= ~2u;
    cv_request();
    i = cv_menu_frame(m);
    CHECK(i == 1 && cv_active[0] == 1 && *(int32_t *)(m + CPU_REG) == 2 && *(int32_t *)(m + CPU_BUTTON) == 1 &&
          *(int32_t *)(m + CPU_NEXT) == 1 && *(uint8_t *)(m + CPU_CHANGING) == 1,
          "cpu versions: no saved entry: the switch asks for the list rebuild");
    /* the rebuild (builder output again, regulation flipped back) shows the updated Yuki in her place */
    for (i = 0; i < 5; i++) {
        memset(e + i * CPU_ENTRY, 0, CPU_ENTRY);
        *(int32_t *)(e + i * CPU_ENTRY + 0xc) = chara[i];
        *(int16_t *)(e + i * CPU_ENTRY + 0x10 + (i == 4 ? 0x24 : 0)) = (int16_t)(i == 4 ? 99 : sig[i]);
    }
    *(int32_t *)(m + CPU_COUNT) = 5;
    *(int32_t *)(m + CPU_REG) = 1;
    cv_filter(m);
    CHECK(*(int32_t *)(m + CPU_COUNT) == 4 && cv_sig(e) == 432 && *(int32_t *)(e + 0xc) == 1,
          "cpu versions: after the rebuild the updated Yuki stands first");
    {
        char label[64];
        *(uint8_t *)(m + CPU_CHANGING) = 0;
        *(int32_t *)(m + CPU_STATE) = 0;
        cv_menu_frame(m);
        CHECK(cv_button_label(label, sizeof label) && !strcmp(label, "VERSION: UPDATED  (L1 / R1, F7)"),
              "cpu versions: the button shows the shown version");
    }
    /* controller: the game's latched pad state (5 entries 0x2f8 apart at +0xee0); L = previous, R = next, once per press */
    CHECK(cv_pad_ok, "cpu versions: the game's pad latch is where expected (L1 / R1 on)");
    {
        uint8_t *pad = (uint8_t *)calloc(1, CV_PAD_LATCHED + 5 * CV_PAD_STRIDE);
        LONG a, b, c, d;
        cv_pad_prev = 0;
        *(uint32_t *)(pad + CV_PAD_LATCHED + 2 * CV_PAD_STRIDE) = CV_PAD_L | 1;      /* pad 2: L + A */
        a = cv_pad_request(cv_pad_held(pad));
        b = cv_pad_request(cv_pad_held(pad));                                     /* still held: no second request */
        *(uint32_t *)(pad + CV_PAD_LATCHED + 2 * CV_PAD_STRIDE) = 0;
        *(uint32_t *)(pad + CV_PAD_LATCHED) = CV_PAD_R;                             /* pad 0 (a Steam pad lands here): R */
        c = cv_pad_request(cv_pad_held(pad));
        *(uint32_t *)(pad + CV_PAD_LATCHED) = 0;
        d = cv_pad_request(cv_pad_held(pad));
        CHECK(a == -1 && b == 0 && c == 1 && d == 0 && cv_pad_held(NULL) == 0,
              "cpu versions: L asks for the previous version, R for the next, once per press, on any pad");
        free(pad);
        cv_pad_prev = 0;
    }
    /* after a switch the rebuilt list has its focus on the STANDARD / VINTAGE tab and the grid's cursor on the first plate:
       both go back (focus = the fighter grid, item 0; cursor on the plate it was on) */
    *(int32_t *)(items + 8) = 4; *(int32_t *)(items + 0x74) = 3; *(int32_t *)(items + 0x5c) = 0; *(int32_t *)(items + 0x60) = 0;
    *(int32_t *)(m + CPU_BUTTON) = 1;
    cv_restore = 2;
    cv_menu_frame(m);
    CHECK(cv_restore == -1 && *(int32_t *)(m + CPU_BUTTON) == 0 && ((CvGridIndexFn)RVA(0x140194a40))(items) == 2 &&
          *(int32_t *)(items + 0x60) == 2, "cpu versions: after the rebuild focus and cursor go back to the plate (list select)");
    /* focus on a button, not on the fighter grid: F7 / L1 / R1 do nothing */
    *(int32_t *)(m + CPU_BUTTON) = 1;
    cv_request();
    i = cv_menu_frame(m);
    CHECK(i == 0 && cv_cursor_group == -1 && *(int32_t *)(m + CPU_BUTTON) == 1, "cpu versions: focus on a button: no switch");
    *(int32_t *)(m + CPU_BUTTON) = 0;
    cv_req = 0;
    *(int32_t *)(items + 8) = 0; *(int32_t *)(items + 0x74) = -1; *(int32_t *)(items + 0x5c) = 2; *(int32_t *)(items + 0x60) = 0;
    /* a fighter without versions: no button, F7 does nothing */
    *(int32_t *)(items + 0x60) = 1;                                       /* cursor on character 2 */
    cv_request();
    i = cv_menu_frame(m);
    CHECK(i == 0 && cv_cursor_group == -1 && *(int32_t *)(m + CPU_REG) == 1, "cpu versions: other fighters untouched");
    cv_ngroups = 0; cv_nai = 0; cv_cursor_group = -1;
    free(m); free(e); free(items);
}
