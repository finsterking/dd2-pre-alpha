/* ---- v10.6.113: autoplay - the game tests itself (autoplay.c, ours; user 2026-11-09) ----------------------------------
 * #included from vgdd2_engine.c after spectate.c (uses replay.c's launch, recording, turbo and result-skip machinery).
 *
 * User: "cant we test 100% in vgsim" -> "do this then": CPU-versus-CPU fights in the real game, unattended, with decks
 * from the deck library, at turbo speed, one after another, every fight recorded (.vgr) and summed up in a results file,
 * so the game's own fight engine confirms what vgsim can only model. OFF unless the game folder holds
 * vgdd2_autoplay.txt when the game starts.
 *
 * File (lines; # comments):
 *   auto=1          start by itself as soon as the CPU FIGHT screen idles (else F9 on that screen)
 *   quit=1          close the game when every fight is done (for a script that waits for it)
 *   turns=60        a fight still running at this turn ends as a draw ("cap")
 *   minutes=10      ... or after this many minutes
 *   ai=99           AI file for library decks (99 = the generic AI; its card table covers every registered mod card)
 *   headless=1      v10.6.114: no menus, no window - the fights are created directly from the title screen (as spectate.c
 *                   creates a live watch: FightSetup ctor 0x140212cf0, records from the library decks, display options
 *                   0x1403589a0, fight_task_create 0x1401c24f0 under the title's node), the game window is hidden, and with
 *                   quit=1 the game closes after the last fight. "*" decks are not possible here (no menu selection).
 *                   Names / characters of both records come from the newest recording in Replays (any kind), else defaults.
 *   A | B | N       N fights of library deck A (slot 0) against library deck B (slot 1); * = the menu's own record
 *                   (your selected deck / the chosen CPU with its AI); a deck is a library deck name (case-insensitive)
 *                   or id:N (library id N). Up to AP_MAX matches.
 *
 * Flat player record (replay.c / RE 2026-11-09): +0 slot, +4 thinker type (0 User, 1 AI, 2 Net), +8 AI file number
 * (the CPU's fight_ai_NNNN: recipe field 14, own_cpu_ai 6000 + recipe), +0xc seed, +0x10 = a 0x258 deck record exactly as
 * the deck library stores it (70 card ids, name +0x118, first vanguard +0x1ac, regulation +0x1d4), then +0x260 character,
 * +0x264 player name (0xe wchar), +0x280 (0x16 wchar), +0x2ac, +0x2b0, +0x2b4 D Skill, +0x2b8. from_flat 0x140358490
 * copies a flat into the FightParam record (0x268: +0x200 slot, +0x204 type, +0x208 D Skill, +0x20c AI number, +0x210 seed,
 * +0x214 character, +0x218 name, +0x234, +0x260, +0x264, +0x266); the fighter keeps the AI number at +0x6dac (written by
 * the AI thinker ctor 0x14016d790, read by the AI loader call 0x14013c75d -> 0x1401731a0 -> 0x1401726d0).
 *
 * Flow: CPU FIGHT idle -> fade-out + menu state 8 (as replay.c's rp_launch) -> the CPU builder's launch hook (rp_swap_setup)
 * hands the FightParam to ap_swap: each side's record rebuilt from the library deck (or kept), thinker type 1, AI number,
 * D Skill off; kind 8 (no rewards, saves, stats, unlocks, history), no clock, start damage 0. The fight runs at turbo
 * (replay.c's seek turbo: up to RP_TURBO_MAX logic steps a frame, cut-ins / effects / voice off). Fight end (state 4) ->
 * a results line; the result screen closes at once (rp_skip_result); menu state 11 with the fight task gone -> the CPU
 * builder again for the next fight. After the last fight: results summary, back to the CPU FIGHT screen (or quit).
 * Results: Saved Games\VGDD2\Autoplay\<date>-<time>.tsv (one line per fight) + the engine log; recordings
 * Saved Games\VGDD2\Replays\<date>-<time>_Auto.vgr (watch them with REPLAYS). */

#define AP_FILE  "vgdd2_autoplay.txt"
#define AP_MAX   64
#define AP_NAME  64

typedef struct { char a[AP_NAME], b[AP_NAME]; int n; } ApMatch;
enum { AP_IDLE, AP_ARMED, AP_FIGHT, AP_ENDED, AP_DONE };

static ApMatch ap_m[AP_MAX];
static int ap_nm, ap_on, ap_auto, ap_quit, ap_turn_cap = 60, ap_min_cap = 10, ap_ai = 99, ap_headless;   /* v10.6.122 kind= (fight kind of headless fights) */
static uint8_t ap_handle[0x18];                /* headless: the fight task's handle (task_alive) */
static int ap_hidden;
typedef void (*ApTitleFn)(uint8_t *title);
static ApTitleFn ap_title_orig;
static volatile int ap_state;
static int ap_cur_m, ap_cur_n, ap_fights, ap_wins[3], ap_caps, ap_errors;
static uint8_t *ap_menu;
static FILE *ap_res, *ap_fx;                    /* results; v10.6.115 the effect log of every autoplay fight */
static ULONGLONG ap_t0, ap_run_t0;
static int ap_faults0, ap_decisions, ap_capped;
static char ap_name[2][AP_NAME];                /* the two decks of the current fight, for the results */

static int ap_fighting(void) { return ap_state == AP_FIGHT; }

static void ap_trim(char *s)
{
    char *e;
    while (*s == ' ' || *s == '\t') memmove(s, s + 1, strlen(s));
    e = s + strlen(s);
    while (e > s && (e[-1] == ' ' || e[-1] == '\t' || e[-1] == '\r' || e[-1] == '\n')) *--e = 0;
}

/* parse vgdd2_autoplay.txt (next to the exe); 1 = autoplay is on */
static int ap_parse(const char *text)
{
    char line[512];
    const char *p = text;
    ap_nm = 0;
    while (*p) {
        size_t n = strcspn(p, "\n");
        char *bar1, *bar2;
        if (n >= sizeof line) n = sizeof line - 1;
        memcpy(line, p, n); line[n] = 0;
        p += n + (p[n] == '\n');
        if (strchr(line, '#')) *strchr(line, '#') = 0;
        ap_trim(line);
        if (!line[0]) continue;
        if (!strncmp(line, "auto=", 5)) { ap_auto = atoi(line + 5); continue; }
        if (!strncmp(line, "quit=", 5)) { ap_quit = atoi(line + 5); continue; }
        if (!strncmp(line, "turns=", 6)) { ap_turn_cap = atoi(line + 6); continue; }
        if (!strncmp(line, "minutes=", 8)) { ap_min_cap = atoi(line + 8); continue; }
        if (!strncmp(line, "ai=", 3)) { ap_ai = atoi(line + 3); continue; }
        if (!strncmp(line, "headless=", 9)) { ap_headless = atoi(line + 9); continue; }
        bar1 = strchr(line, '|');
        bar2 = bar1 ? strchr(bar1 + 1, '|') : NULL;
        if (!bar1 || ap_nm >= AP_MAX) continue;
        *bar1 = 0;
        if (bar2) *bar2 = 0;
        strncpy_s(ap_m[ap_nm].a, AP_NAME, line, _TRUNCATE);
        strncpy_s(ap_m[ap_nm].b, AP_NAME, bar1 + 1, _TRUNCATE);
        ap_trim(ap_m[ap_nm].a); ap_trim(ap_m[ap_nm].b);
        ap_m[ap_nm].n = bar2 ? atoi(bar2 + 1) : 1;
        if (ap_m[ap_nm].n <= 0) ap_m[ap_nm].n = 1;
        ap_nm++;
    }
    if (ap_turn_cap < 5) ap_turn_cap = 5;
    if (ap_min_cap < 1) ap_min_cap = 1;
    return ap_nm > 0;
}

static void ap_load(void)
{
    char path[MAX_PATH], *buf;
    FILE *f;
    long n;
    DWORD len = GetModuleFileNameA(NULL, path, MAX_PATH);
    char *slash;
    if (!len || len >= MAX_PATH) return;
    slash = strrchr(path, '\\');
    if (!slash) return;
    strcpy_s(slash + 1, MAX_PATH - (slash + 1 - path), AP_FILE);
    if (fopen_s(&f, path, "rb") || !f) return;
    fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET);
    if (n <= 0 || n > 65536) { fclose(f); return; }
    buf = (char *)calloc(1, (size_t)n + 1);
    if (buf && fread(buf, 1, (size_t)n, f) == (size_t)n) ap_on = ap_parse(buf);
    free(buf);
    fclose(f);
    elog("autoplay: %s (%d matches, auto %d, quit %d, turns %d, minutes %d, ai %d, headless %d)", ap_on ? "ON" : "file without matches",
         ap_nm, ap_auto, ap_quit, ap_turn_cap, ap_min_cap, ap_ai, ap_headless);
}

/* the deck library record (0x258 bytes) named `want` (or "id:N"); 1 = found */
static int ap_library_deck(const char *want, uint8_t *rec)
{
    char path[MAX_PATH], name[96];
    const char *dir = rp_folder();
    FILE *f;
    uint32_t hdr[9], i, id;
    int found = 0, by_id = !strncmp(want, "id:", 3);
    uint32_t want_id = by_id ? (uint32_t)atoi(want + 3) : 0;
    if (!dir) return 0;
    _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s..\\DeckLibrary\\library.bin", dir);
    if (fopen_s(&f, path, "rb") || !f) { elog("autoplay: no deck library (%s)", path); return 0; }
    if (fread(hdr, 4, 9, f) == 9 && !memcmp(hdr, "VGDL", 4) && hdr[4] == 0x258 && fseek(f, 4 * 100, SEEK_CUR) == 0) {
        for (i = 0; i < hdr[2] && !found; i++) {
            if (fread(&id, 4, 1, f) != 1 || fread(rec, 1, 0x258, f) != 0x258) break;
            if (by_id) { found = id == want_id; continue; }
            WideCharToMultiByte(CP_UTF8, 0, (const wchar_t *)(rec + 0x118), 0x16, name, sizeof name - 1, NULL, NULL);
            name[sizeof name - 1] = 0;
            ap_trim(name);
            found = _stricmp(name, want) == 0;
        }
    }
    fclose(f);
    if (!found) elog("autoplay: deck \"%s\" is not in the library", want);
    return found;
}

/* rebuild one FightParam record from a library deck: the builder's own record supplies slot, seed and names */
static void ap_rebuild(uint8_t *rec, const uint8_t *deck)
{
    uint8_t flat[RP_FLAT];
    memset(flat, 0, sizeof flat);
    *(int32_t *)(flat + 0x0) = *(int32_t *)(rec + 0x200);
    *(int32_t *)(flat + 0xC) = *(int32_t *)(rec + 0x210);
    memcpy(flat + 0x10, deck, 0x258);
    *(int32_t *)(flat + 0x260) = *(int32_t *)(rec + 0x214);
    memcpy(flat + 0x264, rec + 0x218, 0xE * 2);
    memcpy(flat + 0x280, rec + 0x234, 0x16 * 2);
    *(int32_t *)(flat + 0x2AC) = *(int32_t *)(rec + 0x260);
    *(uint16_t *)(flat + 0x2B0) = *(uint16_t *)(rec + 0x264);
    flat[0x2B8] = rec[0x266] ? 1 : 0;
    rp_from_flat(rec, flat);
}

static void ap_deck_name(const uint8_t *rec, char *out, size_t len)
{
    WideCharToMultiByte(CP_UTF8, 0, (const wchar_t *)(rec + 0x118), 0x16, out, (int)len - 1, NULL, NULL);
    out[len - 1] = 0;
    ap_trim(out);
}


/* v10.6.115: the effect dispatcher (eff_hook) in an autoplay fight: one line per executed effect entry */
static void ap_effect(void *row, const uint8_t *eff, const uint8_t *targets, uint16_t player)
{
    uint8_t *g;
    int n, i;
    void **d;
    (void)row;   /* v10.6.118: the dispatcher's 5th argument is not the ability row (often NULL); the entry's key is +0 card, +4 ability */
    if (!ap_fx || !ap_fighting() || !eff) return;
    g = game();
    n = targets ? *(const int32_t *)(targets + 0xC) : 0;
    d = targets ? *(void ***)(targets + 0x18) : NULL;
    fprintf(ap_fx, "%d\t%d\t%u\t%u\t%u\t%u\t%u\t%d\t%d\t%d\t", ap_fights + 1, g ? TURN_NO(g) : 0, player,
            *(const uint32_t *)eff, *(const uint32_t *)(eff + 4), *(const uint32_t *)(eff + 8),
            *(const uint32_t *)(eff + 0xC), *(const int16_t *)(eff + 0x68), *(const int32_t *)(eff + 0x6C), *(const int32_t *)(eff + 0x70));
    for (i = 0; d && i < n && i < 16; i++)
        if (d[i]) fprintf(ap_fx, "%s%u:%u", i ? " " : "", FC_ID(d[i]), CARD_ZONE(d[i]));
    fputc('\n', ap_fx);
}

/* the CPU builder's launch hook (replay.c rp_swap_setup); 1 = this fight is ours */
static int ap_swap(uint8_t *m, uint8_t *s)
{
    uint8_t deck[0x258];
    const ApMatch *mt;
    int k, reg = -1;
    if (ap_state != AP_ARMED || m != ap_menu) return 0;
    mt = &ap_m[ap_cur_m];
    for (k = 0; k < 2; k++) {
        uint8_t *rec = s + k * 0x268;
        const char *want = k ? mt->b : mt->a;
        if (strcmp(want, "*") != 0 && ap_library_deck(want, deck)) {
            ap_rebuild(rec, deck);
            *(int32_t *)(rec + 0x20C) = ap_ai;
            if (reg < 0) reg = *(int32_t *)(deck + 0x1D4);
            strncpy_s(ap_name[k], AP_NAME, want, _TRUNCATE);
        } else {
            if (!*(int32_t *)(rec + 0x20C)) *(int32_t *)(rec + 0x20C) = ap_ai;   /* your own deck has no AI number */
            _snprintf_s(ap_name[k], AP_NAME, _TRUNCATE, "%s", k ? "(chosen CPU)" : "(your deck)");
        }
        *(int32_t *)(rec + 0x204) = 1;          /* AI thinker on both sides */
        *(int32_t *)(rec + 0x208) = 0;          /* no D Skill */
    }
    *(int32_t *)(s + 0x4D0) = 8;                /* kind 8: no rewards, saves, stats, unlocks, history */
    if (reg == 1 || reg == 2) *(int32_t *)(s + 0x524) = reg;
    *(uint8_t *)(s + 0x56C) = 0;                /* no clock */
    *(int32_t *)(s + 0x670) = 0;                /* start damage */
    ap_state = AP_FIGHT;
    ap_t0 = GetTickCount64();
    ap_faults0 = g_faults;
    ap_decisions = ap_capped = 0;
    elog("autoplay: fight %d/%d of match %d: %s vs %s", ap_cur_n + 1, mt->n, ap_cur_m + 1, ap_name[0], ap_name[1]);
    return 1;
}

static void ap_results_open(void)
{
    char path[MAX_PATH], stamp[32];
    const char *dir = rp_folder();
    struct tm lt;
    __time64_t now = _time64(NULL);
    if (!dir) return;
    _localtime64_s(&lt, &now);
    strftime(stamp, sizeof stamp, "%Y%m%d-%H%M%S", &lt);
    _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s..\\Autoplay\\", dir);
    CreateDirectoryA(path, NULL);
    _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s..\\Autoplay\\%s.tsv", dir, stamp);
    if (fopen_s(&ap_res, path, "w") || !ap_res) { ap_res = NULL; elog("autoplay: cannot write %s", path); return; }
    fprintf(ap_res, "match\tfight\tdeck_a\tdeck_b\twinner\tturns\treason\tseconds\tdecisions\tfaults\tcapped\n");
    fflush(ap_res);
    elog("autoplay: results -> %s", path);
    /* v10.6.115: every effect the game executes in these fights, for vgsim's game-vs-vgsim diff (vgsim autoplay diff) */
    _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s..\\Autoplay\\%s_effects.tsv", dir, stamp);
    if (fopen_s(&ap_fx, path, "w") || !ap_fx) ap_fx = NULL;
    else fprintf(ap_fx, "fight\tturn\tplayer\tcard\tability\tstep\tentry\taction\tamount\tamount2\ttargets (card:zone)\n");
}

/* replay.c's deliver hook: a decision was made in our fight */
static void ap_decided(void) { if (ap_fighting()) ap_decisions++; }

/* fight state 4 (replay.c rp_fight_end_cb): esi 1 = slot 0 lost, 2 = slot 1 lost, 0 = neither / both */
static void ap_fight_end(uint8_t *g, int lost)
{
    int winner, turns, reason;
    double secs;
    if (!ap_fighting()) return;
    winner = lost == 1 ? 1 : lost == 2 ? 0 : -1;
    turns = g ? TURN_NO(g) : 0;
    reason = g ? *(uint16_t *)(g + 0x33CE) : 0;
    secs = (double)(GetTickCount64() - ap_t0) / 1000.0;
    ap_wins[winner + 1]++;
    if (ap_capped) ap_caps++;
    if (g_faults != ap_faults0) ap_errors++;
    ap_fights++;
    if (ap_res) {
        fprintf(ap_res, "%d\t%d\t%s\t%s\t%s\t%d\t%d\t%.1f\t%d\t%d\t%d\n", ap_cur_m + 1, ap_cur_n + 1, ap_name[0], ap_name[1],
                winner < 0 ? "draw" : winner ? "B" : "A", turns, reason, secs, ap_decisions, g_faults - ap_faults0, ap_capped);
        fflush(ap_res);
    }
    elog("autoplay: fight over: %s, turn %d, reason %d, %.1f s, %d decisions, %d faults%s", winner < 0 ? "draw" : winner ? "B won" : "A won",
         turns, reason, secs, ap_decisions, g_faults - ap_faults0, ap_capped ? " (capped)" : "");
    if (g) rp_fx(g, 0);
    if (ap_fx) fflush(ap_fx);
    ap_state = AP_ENDED;
}

/* every frame from replay.c's game-loop hook while our fight runs: the caps */
static void ap_tick(uint8_t *g)
{
    int k;
    if (!ap_fighting() || !g || ap_capped) return;
    if (TURN_NO(g) < ap_turn_cap && GetTickCount64() - ap_t0 < (ULONGLONG)ap_min_cap * 60000ull) return;
    ap_capped = 1;
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (f) f[0x99E0] = 1;                   /* both lose = a draw, the game's own end path */
    }
    *(uint16_t *)(g + 0x33CE) = 15;
    elog("autoplay: cap reached (turn %d), the fight ends as a draw", TURN_NO(g));
}

static void ap_finish(const char *why)
{
    double mins = (double)(GetTickCount64() - ap_run_t0) / 60000.0;
    elog("autoplay: done (%s): %d fights in %.1f min, A %d / B %d / draws %d, capped %d, fights with faults %d", why, ap_fights,
         mins, ap_wins[1], ap_wins[2], ap_wins[0], ap_caps, ap_errors);
    if (ap_res) {
        fprintf(ap_res, "# done (%s): %d fights in %.1f min, A %d, B %d, draws %d, capped %d, fights with faults %d\n", why,
                ap_fights, mins, ap_wins[1], ap_wins[2], ap_wins[0], ap_caps, ap_errors);
        fclose(ap_res);
        ap_res = NULL;
    }
    if (ap_fx) { fclose(ap_fx); ap_fx = NULL; }
    rp_skip_result = 0;
    ap_state = AP_DONE;
    if (ap_quit) { elog("autoplay: quit=1, closing the game"); TerminateProcess(GetCurrentProcess(), 0); }
}

/* the CPU FIGHT menu as replay.c's rp_launch does it: fade out, state 8 -> 9 builds the fight */
static int ap_launch(uint8_t *m)
{
    int32_t n = *(int32_t *)(m + 0x24F24), *chosen = (int32_t *)(m + 0x4CA0), hi = *(int32_t *)(m + 0x4C9C);
    int32_t *variant = (int32_t *)(m + 0x254BC);
    if (n <= 0) { ap_finish("the CPU list is empty"); return 0; }
    if (*chosen < 0 || *chosen >= n) *chosen = (hi >= 0 && hi < n) ? hi : 0;
    if (*variant < 0 || *variant > 3) *variant = 0;
    ap_menu = m;
    ap_state = AP_ARMED;
    rp_fade_out(1);
    *(int32_t *)(m + 0x11C) = 8;
    *(uint8_t *)(m + 0x124) = 1;
    return 1;
}

/* the next fight: 0 = all done */
static int ap_advance(void)
{
    if (++ap_cur_n < ap_m[ap_cur_m].n) return 1;
    ap_cur_n = 0;
    return ++ap_cur_m < ap_nm;
}

/* menu::CpuFight update (replay.c rp_menu_frame, first thing) */
static void ap_menu_frame(uint8_t *m)
{
    int state = *(int32_t *)(m + 0x118), changing = *(uint8_t *)(m + 0x124);
    if (!ap_on) return;
    if (ap_state == AP_IDLE) {
        if (rp_mode != RP_OFF || !rp_cpu_idle) return;
        if (!ap_auto && !(GetAsyncKeyState(VK_F9) & 0x8000)) return;
        ap_cur_m = ap_cur_n = ap_fights = ap_caps = ap_errors = 0;
        memset(ap_wins, 0, sizeof ap_wins);
        ap_run_t0 = GetTickCount64();
        ap_results_open();
        rp_skip_result = 1;
        ap_launch(m);
        return;
    }
    if (ap_state == AP_ENDED && m == ap_menu && state == 11 && !changing && !rp_task_alive(m + 0x49B8)) {
        if (!ap_advance()) { ap_finish("every fight played"); return; }
        ap_state = AP_ARMED;
        rp_cpu_launch(m);                       /* the launch hook (ap_swap) takes it */
        if (ap_state == AP_ARMED) ap_finish("the next fight did not reach the launch hook");
        return;
    }
    if ((ap_state == AP_ARMED || ap_state == AP_ENDED) && m == ap_menu && state == 0 && !changing && !game())
        ap_finish("back on the CPU FIGHT screen");
}

/* ---- headless (v10.6.114): fights straight from the title screen ------------------------------------------------- */

/* the two flat records' player parts (+0x260 character .. the end) from the newest recording, so names and characters exist */
static void ap_template(uint8_t tail[2][RP_FLAT])
{
    const char *dir = rp_folder();
    char pat[MAX_PATH], best[MAX_PATH] = "";
    WIN32_FIND_DATAA fd;
    FILETIME newest = {0, 0};
    HANDLE fh;
    int k;
    for (k = 0; k < 2; k++) {
        memset(tail[k], 0, RP_FLAT);
        *(int32_t *)(tail[k] + 0x260) = k ? 57 : 34;           /* Misaki / Yuki */
        memcpy(tail[k] + 0x264, k ? L"Auto B" : L"Auto A", 7 * 2);
    }
    if (!dir) return;
    _snprintf_s(pat, MAX_PATH, _TRUNCATE, "%s*.vgr", dir);
    fh = FindFirstFileA(pat, &fd);
    if (fh == INVALID_HANDLE_VALUE) return;
    do {
        if (CompareFileTime(&fd.ftLastWriteTime, &newest) > 0) {
            newest = fd.ftLastWriteTime;
            _snprintf_s(best, MAX_PATH, _TRUNCATE, "%s%s", dir, fd.cFileName);
        }
    } while (FindNextFileA(fh, &fd));
    FindClose(fh);
    if (best[0]) {
        FILE *f;
        RpHeader *h = (RpHeader *)calloc(1, sizeof *h);
        if (h && !fopen_s(&f, best, "rb") && f) {
            if (fread(h, 1, sizeof *h, f) == sizeof *h && !memcmp(h->magic, "VGRP", 4))
                for (k = 0; k < 2; k++) memcpy(tail[k] + 0x260, h->flat[k] + 0x260, RP_FLAT - 0x260);
            fclose(f);
        }
        free(h);
    }
}

/* one fight under the title's node (+0xe8): 1 = created */
static int ap_headless_fight(uint8_t *title)
{
    static uint8_t tail[2][RP_FLAT];
    uint8_t *setup = sp_setup_buf, tmp[0x100], *f, deck[0x258], flat[RP_FLAT];
    void *result = NULL, **impl;
    const ApMatch *mt = &ap_m[ap_cur_m];
    int k, reg = 2;
    if (ap_cur_m == 0 && ap_cur_n == 0) ap_template(tail);
    memset(tmp, 0, sizeof tmp);
    sp_setup_ctor(setup);
    for (k = 0; k < 2; k++) {
        const char *want = k ? mt->b : mt->a;
        if (!ap_library_deck(want, deck)) { elog("autoplay: headless needs library decks (\"%s\")", want); return 0; }
        if (!k) reg = *(int32_t *)(deck + 0x1D4);
        memcpy(flat, tail[k], RP_FLAT);
        *(int32_t *)(flat + 0x0) = k;
        *(int32_t *)(flat + 0x4) = 1;           /* AI thinker */
        *(int32_t *)(flat + 0x8) = ap_ai;
        *(int32_t *)(flat + 0xC) = (int32_t)((GetTickCount64() * 2654435761ull + (unsigned)k * 40503u) & 0xFFFF);
        memcpy(flat + 0x10, deck, 0x250);       /* the deck record up to the player part (+0x260 onward stays the template's) */
        *(int32_t *)(flat + 0x2B4) = 0;         /* no D Skill */
        rp_from_flat(setup + k * 0x268, flat);
        strncpy_s(ap_name[k], AP_NAME, want, _TRUNCATE);
    }
    *(int32_t *)(setup + 0x4D0) = 8;
    *(int32_t *)(setup + 0x524) = reg == 1 ? 1 : 2;
    *(uint8_t *)(setup + 0x56C) = 0;
    *(int32_t *)(setup + 0x670) = 0;
    *(int32_t *)(setup + 0x674) = 300;
    *(uint64_t *)(setup + 0x518) = 0;
    *(int32_t *)(setup + 0x520) = 0;
    sp_setup_opts(setup);
    ap_state = AP_FIGHT;
    ap_t0 = GetTickCount64();
    ap_faults0 = g_faults;
    ap_decisions = ap_capped = 0;
    elog("autoplay: headless fight %d/%d of match %d: %s vs %s", ap_cur_n + 1, mt->n, ap_cur_m + 1, ap_name[0], ap_name[1]);
    f = sp_task_create(tmp, *(void **)(title + 0xE8), "Fight", setup, &result);
    impl = *(void ***)(setup + 0x510);
    if (impl) ((void (*)(void *, int))(*(void ***)impl)[4])(impl, (uint8_t *)impl != setup + 0x4D8);
    sp_vec_dtor(setup, 0x268, 2, (void *)RVA(0x1400357e0));
    if (!f) { ap_state = AP_ENDED; elog("autoplay: headless fight could not be created"); return 0; }
    memcpy(ap_handle, f + 0xA8, 8);
    memcpy(ap_handle + 8, f + 0xB0, 16);
    return 1;
}

static void ap_hide_window(void)
{
    HWND w = NULL;
    DWORD me = GetCurrentProcessId(), p;
    while ((w = FindWindowExA(NULL, w, NULL, NULL)) != NULL) {
        GetWindowThreadProcessId(w, &p);
        if (p == me && IsWindowVisible(w) && GetWindowTextLengthA(w) > 0) { ShowWindow(w, SW_HIDE); ap_hidden = 1; }
    }
    if (ap_hidden) elog("autoplay: headless, game window hidden");
}


/* v10.6.116: headless runs have no window to show a crash, so the first access violations are logged (address as exe RVA or
   module+offset, the faulting data address, and return addresses into the exe found on the stack) */
static void ap_where(char *out, size_t n, DWORD64 a)
{
    HMODULE m = NULL;
    char path[MAX_PATH] = "?";
    if (a >= (DWORD64)g_base && a < (DWORD64)g_base + 0x1000000) { _snprintf_s(out, n, _TRUNCATE, "%llx", a - (DWORD64)g_base + 0x140000000ull); return; }
    if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, (LPCSTR)a, &m) && m) {
        const char *b;
        GetModuleFileNameA(m, path, MAX_PATH);
        b = strrchr(path, 0x5C);                /* last backslash */
        _snprintf_s(out, n, _TRUNCATE, "%s+%llx", b ? b + 1 : path, a - (DWORD64)m);
        return;
    }
    _snprintf_s(out, n, _TRUNCATE, "?%llx", a);
}

static LONG CALLBACK ap_veh(EXCEPTION_POINTERS *e)
{
    static volatile LONG count;
    char where[160], line[1200], a[64];
    CONTEXT *c = e->ContextRecord;
    DWORD64 *sp;
    int i, found = 0;
    if (e->ExceptionRecord->ExceptionCode != EXCEPTION_ACCESS_VIOLATION || InterlockedIncrement(&count) > 6) return EXCEPTION_CONTINUE_SEARCH;
    ap_where(where, sizeof where, c->Rip);
    elog("autoplay: access violation at %s (%s %llx), thread %lu, rax %llx rbx %llx rcx %llx rdx %llx rsi %llx rdi %llx r8 %llx",
         where, e->ExceptionRecord->ExceptionInformation[0] ? "write" : "read", (unsigned long long)e->ExceptionRecord->ExceptionInformation[1],
         GetCurrentThreadId(), c->Rax, c->Rbx, c->Rcx, c->Rdx, c->Rsi, c->Rdi, c->R8);
    line[0] = 0;
    sp = (DWORD64 *)c->Rsp;
    __try {
        for (i = 0; i < 0x300 && found < 16; i++)
            if (sp[i] >= (DWORD64)g_base && sp[i] < (DWORD64)g_base + 0x1000000) {
                ap_where(a, sizeof a, sp[i]);
                strncat_s(line, sizeof line, " ", _TRUNCATE);
                strncat_s(line, sizeof line, a, _TRUNCATE);
                found++;
            }
    } __except (EXCEPTION_EXECUTE_HANDLER) { }
    elog("autoplay:   stack (exe return addresses, nearest first):%s", line);
    return EXCEPTION_CONTINUE_SEARCH;
}


/* v10.6.119: a headless run is silent. The game's own audio sessions (this process only) are muted through the Windows
   audio session API: nothing in the save or the game's volume options changes, other programs keep their sound. The
   game opens its sessions after start-up, so a small thread mutes every session of this process every two seconds. */
#define COBJMACROS
#include <mmdeviceapi.h>
#include <audiopolicy.h>
#pragma comment(lib, "ole32.lib")
static const GUID ap_clsid_enum = {0xBCDE0395, 0xE52F, 0x467C, {0x8E, 0x3D, 0xC4, 0x57, 0x92, 0x91, 0x69, 0x2E}};
static const GUID ap_iid_enum = {0xA95664D2, 0x9614, 0x4F35, {0xA7, 0x46, 0xDE, 0x8D, 0xB6, 0x36, 0x17, 0xE6}};
static const GUID ap_iid_mgr2 = {0x77AA99A0, 0x1BD6, 0x484F, {0x8B, 0xC7, 0x2C, 0x65, 0x4C, 0x9A, 0x9B, 0x6F}};
static const GUID ap_iid_ctl2 = {0xBFB7FF88, 0x7239, 0x4FC9, {0x8F, 0xA2, 0x07, 0xC9, 0x50, 0xBE, 0x9C, 0x6D}};
static const GUID ap_iid_vol = {0x87CE5498, 0x68D6, 0x44E5, {0x92, 0x15, 0x6D, 0xA4, 0x7E, 0xF8, 0x83, 0xD8}};

/* mutes this process's sessions on every active output device; returns how many were newly muted */
static int ap_mute_pass(IMMDeviceEnumerator *en)
{
    IMMDeviceCollection *devs = NULL;
    UINT nd = 0, i;
    int muted = 0;
    DWORD me = GetCurrentProcessId();
    if (FAILED(IMMDeviceEnumerator_EnumAudioEndpoints(en, eRender, DEVICE_STATE_ACTIVE, &devs)) || !devs) return 0;
    IMMDeviceCollection_GetCount(devs, &nd);
    for (i = 0; i < nd; i++) {
        IMMDevice *dev = NULL;
        IAudioSessionManager2 *mgr = NULL;
        IAudioSessionEnumerator *ses = NULL;
        int n = 0, k;
        if (FAILED(IMMDeviceCollection_Item(devs, i, &dev)) || !dev) continue;
        if (SUCCEEDED(IMMDevice_Activate(dev, &ap_iid_mgr2, CLSCTX_ALL, NULL, (void **)&mgr)) && mgr &&
            SUCCEEDED(IAudioSessionManager2_GetSessionEnumerator(mgr, &ses)) && ses) {
            IAudioSessionEnumerator_GetCount(ses, &n);
            for (k = 0; k < n; k++) {
                IAudioSessionControl *ctl = NULL;
                IAudioSessionControl2 *ctl2 = NULL;
                ISimpleAudioVolume *vol = NULL;
                DWORD pid = 0;
                BOOL was = FALSE;
                if (FAILED(IAudioSessionEnumerator_GetSession(ses, k, &ctl)) || !ctl) continue;
                if (SUCCEEDED(IAudioSessionControl_QueryInterface(ctl, &ap_iid_ctl2, (void **)&ctl2)) && ctl2 &&
                    SUCCEEDED(IAudioSessionControl2_GetProcessId(ctl2, &pid)) && pid == me &&
                    SUCCEEDED(IAudioSessionControl_QueryInterface(ctl, &ap_iid_vol, (void **)&vol)) && vol) {
                    ISimpleAudioVolume_GetMute(vol, &was);
                    if (!was && SUCCEEDED(ISimpleAudioVolume_SetMute(vol, TRUE, NULL))) muted++;
                }
                if (vol) ISimpleAudioVolume_Release(vol);
                if (ctl2) IAudioSessionControl2_Release(ctl2);
                IAudioSessionControl_Release(ctl);
            }
        }
        if (ses) IAudioSessionEnumerator_Release(ses);
        if (mgr) IAudioSessionManager2_Release(mgr);
        IMMDevice_Release(dev);
    }
    IMMDeviceCollection_Release(devs);
    return muted;
}

static DWORD WINAPI ap_mute_thread(void *unused)
{
    IMMDeviceEnumerator *en = NULL;
    int total = 0, n;
    (void)unused;
    if (FAILED(CoInitializeEx(NULL, COINIT_MULTITHREADED))) { elog("autoplay: mute: COM not available"); return 0; }
    if (FAILED(CoCreateInstance(&ap_clsid_enum, NULL, CLSCTX_ALL, &ap_iid_enum, (void **)&en)) || !en) {
        elog("autoplay: mute: no audio device enumerator");
        CoUninitialize();
        return 0;
    }
    for (;;) {
        n = ap_mute_pass(en);
        if (n) { total += n; elog("autoplay: muted %d audio session(s) of the hidden game (%d so far)", n, total); }
        Sleep(2000);
    }
}

/* TitleMgr update (vf28 0x14025c080): in headless mode the whole run happens here */
static void ap_title_frame(uint8_t *title)
{
    if (!ap_on || !ap_headless || ap_state == AP_DONE) return;
    if (!ap_hidden) ap_hide_window();
    if (ap_state == AP_IDLE) {
        ap_cur_m = ap_cur_n = ap_fights = ap_caps = ap_errors = 0;
        memset(ap_wins, 0, sizeof ap_wins);
        ap_run_t0 = GetTickCount64();
        ap_results_open();
        rp_skip_result = 1;
        if (!ap_headless_fight(title)) ap_finish("the first fight could not be created");
        return;
    }
    if (ap_state == AP_ENDED && !rp_task_alive(ap_handle)) {
        if (!ap_advance()) { ap_finish("every fight played"); return; }
        if (!ap_headless_fight(title)) ap_finish("a fight could not be created");
    }
}

static void ap_title_hook(uint8_t *title)
{
    GUARDED("autoplay title", ap_title_frame(title));
    /* v10.6.117: the title screen's own update stays off during a headless run; with it running, the FightMgr (g_game) was
       gone by the Fight's flow state and FightSequence's start wrote through a null g_game (0x140171973) */
    if (ap_on && ap_headless && ap_state != AP_IDLE && ap_state != AP_DONE) return;
    ap_title_orig(title);
}

static void ap_install(void)
{
    static const uint8_t title_bytes[] = {0x48, 0x8B, 0xC4, 0x56, 0x48, 0x81, 0xEC, 0x90, 0x00, 0x00, 0x00, 0x48, 0x89, 0x68, 0x10};
    ap_load();
    if (!ap_on || !ap_headless) return;
    AddVectoredExceptionHandler(1, ap_veh);     /* v10.6.116: log crashes of the hidden game */
    CloseHandle(CreateThread(NULL, 0, ap_mute_thread, NULL, 0, NULL));   /* v10.6.119: silent */
    ap_title_orig = (ApTitleFn)hook("autoplay title (headless)", RVA(0x14025c080), title_bytes, sizeof title_bytes,
                                    (void *)ap_title_hook);
    elog("autoplay: headless mode %s", ap_title_orig ? "on (fights start from the title screen)" : "NOT available (title hook failed)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static uint8_t t_ap_flat[RP_FLAT];
static void t_ap_from_flat(void *rec, const void *flat) { (void)rec; memcpy(t_ap_flat, flat, RP_FLAT); }

static void self_test_autoplay(void)
{
    static const char txt[] = "# test\nauto=1\nheadless=1\nturns=40\nai=6294\n BT16 Seeker Legion | FC02 Floral Magus | 3 \n* | id:81\nbad line\n";
    int on0 = ap_on, nm0 = ap_nm, auto0 = ap_auto, turns0 = ap_turn_cap, ai0 = ap_ai, st0 = ap_state, hl0 = ap_headless;
    elog("autoplay self test");
    {
        static const uint8_t title_bytes[] = {0x48, 0x8B, 0xC4, 0x56, 0x48, 0x81, 0xEC, 0x90, 0x00, 0x00, 0x00, 0x48, 0x89, 0x68, 0x10};
        CHECK(!memcmp(RVA(0x14025c080), title_bytes, sizeof title_bytes), "autoplay: the title update (headless hook site) is as expected");
    }
    CHECK(ap_parse(txt) && ap_nm == 2 && ap_auto == 1 && ap_headless == 1 && ap_turn_cap == 40 && ap_ai == 6294, "autoplay: options parsed");
    CHECK(!strcmp(ap_m[0].a, "BT16 Seeker Legion") && !strcmp(ap_m[0].b, "FC02 Floral Magus") && ap_m[0].n == 3,
          "autoplay: a match line (names trimmed, count)");
    CHECK(!strcmp(ap_m[1].a, "*") && !strcmp(ap_m[1].b, "id:81") && ap_m[1].n == 1, "autoplay: * and id:N, count 1 by default");
    ap_cur_m = 0; ap_cur_n = 0;
    CHECK(ap_advance() && ap_advance() && ap_cur_m == 0 && ap_cur_n == 2, "autoplay: three fights of match 1");
    CHECK(ap_advance() && ap_cur_m == 1 && ap_cur_n == 0 && !ap_advance(), "autoplay: then match 2, then done");
    {
        uint8_t rec[0x268], deck[0x258];
        RpFromFlatFn ff0 = rp_from_flat;
        memset(rec, 0, sizeof rec); memset(deck, 0, sizeof deck);
        *(int32_t *)(rec + 0x200) = 1; *(int32_t *)(rec + 0x210) = 777; *(int32_t *)(rec + 0x214) = 57;
        rec[0x218] = 'M'; rec[0x266] = 1;
        *(uint32_t *)deck = 17801; deck[0x118] = 'B';
        rp_from_flat = t_ap_from_flat;
        ap_rebuild(rec, deck);
        rp_from_flat = ff0;
        CHECK(t_ap_flat[0] == 1 && *(int32_t *)(t_ap_flat + 0xC) == 777 && *(uint32_t *)(t_ap_flat + 0x10) == 17801 &&
              t_ap_flat[0x10 + 0x118] == 'B' && *(int32_t *)(t_ap_flat + 0x260) == 57 && t_ap_flat[0x264] == 'M' &&
              t_ap_flat[0x2B8] == 1, "autoplay: flat record = library deck + the builder's slot / seed / names");
    }
    ap_on = on0; ap_nm = nm0; ap_auto = auto0; ap_turn_cap = turns0; ap_ai = ai0; ap_state = st0; ap_headless = hl0;
    ap_cur_m = ap_cur_n = 0;
}
