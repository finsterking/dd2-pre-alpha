/* ---- v10.6.130 study run: fights between people played back for the fan AI to learn from ----------------------
 * (#included by vgdd2_engine.c after fightlog.c)
 *
 * User (2026-11-16): "to make the AI learn faster it should learn from rank matches: how people pilot decks, the
 * logic between guarding, attacking, rushing, trigger effects" - and never from CPU fights. A recording (.vgr) holds
 * the decisions only, not the board they were made on, so the fights are played back in the game (replay.c) and the
 * board is written down at every decision.
 *
 * Use: put .vgr files in %USERPROFILE%\Saved Games\VGDD2\Study\ (modding/ranked_harvest.py downloads every player's
 * shared ranked replays there; any recording between people can be copied in). On the CPU FIGHT screen Ctrl+F9
 * plays them one after the other at speed MAX, nothing to press; Ctrl+F9 again stops after the current one. A text
 * file with the same name and the ending .vgs is written next to each (modding/study.py reads them):
 *
 *   V 1
 *   H <file> <decisions in the recording> <kind> <online> <player type 0> <player type 1>
 *   D <n> <seat> <side> <request kind> <turn> <phase> <turn player> [a=<side>:<idx>] [t=<side>:<idx>,...]
 *        decision n (file order), who decides (seat = recording slot, side = fighter index the answer's owner bytes
 *        use), the attacking unit and the attacked unit(s) while a battle is on
 *   Z <side> <deck> <hand> <soul> <drop> <damage> <bind> <order zone>       card counts
 *   K <side> <idx>:<id>:<zone>:<flags>[:<power>:<critical>] ...
 *        every card that is not in the deck (zone codes = the Lua API's ePosition: 1 VC, 2-6 RC, 7 (G), 9 hand,
 *        10 soul, 11 drop, 12 damage, 13 trigger, 14 bind, 16 ride deck, 17 order zone, 20 look); power and critical
 *        on circles 1-6; flags 1 standing, 2 face down, 4 cannot be hit (status 7 / 43), 8 locked (+0x5C 0x400).
 *        idx = the card's place in its fighter's list = the uid in answers
 *   W <cmd> <nA> <nE> <nD> <nB> <part>:<owner>:<uid> ...     the recorded answer (GV entries, replay.c)
 *   R <n> <owner> <card id> <ability index>     an ability began to resolve after n decisions (fightlog.c's act hook)
 *   E <outcome> <reason> <turns> <decisions fed>               played to its end
 *   M <n>                                    replay.c's check hash differed first at decision n (the board may be off)
 *   L        v10.6.131: recorded on other card data: only the decks and seeds matched (token pool differs), no check hash
 *            per decision; study.py checks each answer against the board instead. v10.6.132: such a replay stops
 *            (X "names card N ... not a deck card") before an answer naming a card past the decks and the energy
 *            cards (uid 64+: tokens, crests, Energy Generator ...) is handed over: such answers hung the game in an
 *            act loop twice (2026-11-16, freeze log 09:26 and 10:02). uids 54-63 are the 10 energy cards (card
 *            6351, zone 26) on every card data version, so energy payments are handed over.
 *   D ... c=<n>   v10.6.131: drive checks done in this battle (battle +0xC48, drive_checks_done 0x14014e250)
 *   X <why>                                                    not played (to the end); the lines before it hold
 *
 * A file whose .vgs already ends in E or X is skipped (a stopped run goes on where it was). Recordings with a CPU
 * player are skipped (X a CPU fight). Fairness is the reader's job: both hands are written, the AI may only learn
 * from what the deciding player could see.
 *
 * How: the first replay starts the way the REPLAYS panel starts one (rp_launch_file: fade, menu state 8 -> 9 builds
 * the fight); the result screen is skipped (rp_skip_result) and when menu::CpuFight (state 11) sees the fight task
 * gone, the next file is loaded into replay.c's player and the builder called again (as a replay restart does).
 * Speed MAX = replay.c's turbo frames (cut-ins / effects / voice off). The board is written in rp_feed, just
 * before the recorded answer is handed over: the state the player decided on. A replay that goes out of sync or asks
 * nothing for ST_STALL_MS is stopped with an X line; a check-hash difference is only noted (M). Ctrl+F9 during a
 * replay deletes its unfinished .vgs (played again next time).
 */

#define ST_MAX_FILES  8192
#define ST_STALL_MS   60000
#define ST_EOF_MS     15000

enum { ST_OFF, ST_STARTING, ST_FIGHT, ST_BETWEEN, ST_LAST };
typedef int32_t (*StStatFn)(void *card);
typedef uint8_t (*StStandFn)(void *card, uint8_t flag);
typedef uint8_t (*StFaceFn)(void *card);
typedef void *(*StAttackerFn)(void *battle, uint8_t flag);
typedef uint8_t *(*StAttackedFn)(void *battle);

static volatile LONG st_state, st_start_req, st_stop_req;
static char st_dir[MAX_PATH], st_test_dir[MAX_PATH];
static char (*st_files)[MAX_PATH];
static int st_nfiles, st_next, st_played, st_failed, st_skipped, st_fed, st_hooked, st_mism;
static FILE *st_fp;
static char st_cur[MAX_PATH], st_msg[220];
static ULONGLONG st_last_ms, st_eof_ms, st_msg_tick;
static uint8_t *st_menu;
static RpReplay st_probe;
static StStatFn st_power, st_crit;
static StStandFn st_stand;
static StFaceFn st_face_down;
static StAttackerFn st_attacker;
static StAttackedFn st_attacked;

static int st_on(void) { return st_fp != NULL; }
static int st_active(void) { LONG s = st_state; return s == ST_STARTING || s == ST_FIGHT || s == ST_BETWEEN; }

static void st_set_msg(const char *s) { strcpy_s(st_msg, sizeof st_msg, s); st_msg_tick = GetTickCount64(); }

static void st_folder(void)
{
    if (st_test_dir[0]) { strcpy_s(st_dir, sizeof st_dir, st_test_dir); return; }
    if (!st_dir[0] && rp_dir[0]) {              /* ...\Saved Games\VGDD2\Replays\ -> ...\Saved Games\VGDD2\Study\ */
        size_t n = strlen(rp_dir);
        strcpy_s(st_dir, sizeof st_dir, rp_dir);
        if (n > 8 && _stricmp(st_dir + n - 8, "Replays\\") == 0) st_dir[n - 8] = 0;
        strcat_s(st_dir, sizeof st_dir, "Study\\");
    }
}

static void st_vgs_path(const char *vgr, char *out, size_t n)
{
    size_t k = strlen(vgr);
    strcpy_s(out, n, vgr);
    if (k > 4 && k < n) out[k - 1] = 's';
}

/* the .vgs of `vgr` ends in an E or X line (that file is done) */
static int st_done_already(const char *vgr)
{
    char path[MAX_PATH], tail[260];
    FILE *f = NULL;
    long size;
    size_t got;
    int i;
    st_vgs_path(vgr, path, sizeof path);
    if (fopen_s(&f, path, "rb") != 0 || !f) return 0;
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, size > 256 ? size - 256 : 0, SEEK_SET);
    got = fread(tail, 1, 256, f);
    fclose(f);
    tail[got] = 0;
    for (i = (int)got - 2; i > 0 && tail[i] != '\n'; i--) { }
    if (i > 0) i++;
    return got >= 2 && (tail[i] == 'E' || tail[i] == 'X') && tail[i + 1] == ' ';
}

static int st_cmp(const void *a, const void *b) { return strcmp((const char *)a, (const char *)b); }

/* every .vgr of the folder that has no finished .vgs yet, in name order */
static int st_scan(void)
{
    WIN32_FIND_DATAA fd;
    HANDLE h;
    char pat[MAX_PATH];
    st_folder();
    st_nfiles = st_next = st_skipped = 0;
    if (!st_dir[0]) return 0;
    if (!st_files) st_files = (char (*)[MAX_PATH])calloc(ST_MAX_FILES, MAX_PATH);
    if (!st_files) return 0;
    _snprintf_s(pat, sizeof pat, _TRUNCATE, "%s*.vgr", st_dir);
    h = FindFirstFileA(pat, &fd);
    if (h == INVALID_HANDLE_VALUE) return 0;
    do {
        char path[MAX_PATH];
        if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
        _snprintf_s(path, sizeof path, _TRUNCATE, "%s%s", st_dir, fd.cFileName);
        if (st_done_already(path)) { st_skipped++; continue; }
        if (st_nfiles < ST_MAX_FILES) strcpy_s(st_files[st_nfiles++], MAX_PATH, path);
    } while (FindNextFileA(h, &fd));
    FindClose(h);
    qsort(st_files, (size_t)st_nfiles, MAX_PATH, st_cmp);
    return st_nfiles;
}

static void st_close(void)
{
    if (st_fp) { fclose(st_fp); st_fp = NULL; }
}

static void st_write_x(const char *vgr, const char *why)
{
    char path[MAX_PATH];
    FILE *f = NULL;
    st_vgs_path(vgr, path, sizeof path);
    f = _fsopen(path, "wb", _SH_DENYWR);
    if (!f) return;
    fprintf(f, "V 1\nX %s\n", why);
    fclose(f);
}

/* the current file stops here: an X line, and replay.c ends the fight (both lost = a draw) */
static void st_abort(const char *why)
{
    if (st_fp) {
        fprintf(st_fp, "X %s\n", why);
        st_close();
    }
    st_failed++;
    elog("study: %s: %s", st_cur, why);
    rp_stop = 1;
}

/* a recording with a CPU player, or one replay.c refuses: why, else NULL */
static const char *st_refuse(const char *path, char *why, size_t n)
{
    int ok, k;
    rp_free(&st_probe);
    ok = rp_load(path, &st_probe, why, n) && rp_playable(&st_probe, why, n);
    if (ok) {
        for (k = 0; k < 2; k++)
            if (*(int32_t *)(st_probe.h.flat[k] + 0x4) == 1) { strcpy_s(why, n, "a CPU fight"); ok = 0; break; }
    }
    rp_free(&st_probe);
    return ok ? NULL : why;
}

/* the next file worth playing (refused ones get their X line); 0 = none left */
static int st_pick(char *out)
{
    char why[200];
    while (st_next < st_nfiles) {
        const char *p = st_files[st_next++];
        if (st_refuse(p, why, sizeof why)) {
            st_write_x(p, why);
            st_failed++;
            elog("study: %s skipped (%s)", p, why);
            continue;
        }
        strcpy_s(out, MAX_PATH, p);
        return 1;
    }
    return 0;
}

static void st_begin_file(const char *path)
{
    char vgs[MAX_PATH];
    const char *name = strrchr(path, '\\');
    st_close();
    strcpy_s(st_cur, sizeof st_cur, path);
    st_vgs_path(path, vgs, sizeof vgs);
    st_fp = _fsopen(vgs, "wb", _SH_DENYWR);
    st_fed = 0;
    st_mism = 0;
    st_last_ms = GetTickCount64();
    st_eof_ms = 0;
    if (st_fp) fprintf(st_fp, "V 1\nH %s %d %d %d %d %d\n", name ? name + 1 : path, rp.decisions, rp.h.kind, rp.h.online,
                       *(int32_t *)(rp.h.flat[0] + 4), *(int32_t *)(rp.h.flat[1] + 4));
}

static void st_off(const char *why)
{
    if (st_state != ST_OFF)
        elog("study: off (%s): %d played, %d not played, %d done before", why, st_played, st_failed, st_skipped);
    st_close();
    if (st_state == ST_BETWEEN) rp_skip_result = 0;
    InterlockedExchange(&st_start_req, 0);
    InterlockedExchange(&st_stop_req, 0);
    InterlockedExchange(&st_state, ST_OFF);
}

/* ---- the board at a decision ----------------------------------------------------------------------------- */

static uint8_t *st_side_fighter(uint8_t *g, int side)
{
    void *h = g ? *(void **)(g + 0x690 + side * 8) : NULL;
    return h ? (uint8_t *)rp_fighter_of(h) : NULL;
}

static int st_find(uint8_t **fs, const void *card, int *side, int *idx)
{
    int s, n;
    for (s = 0; s < 2; s++) {
        uint8_t *arr;
        if (!fs[s]) continue;
        n = *(int32_t *)(fs[s] + 0x454);
        arr = *(uint8_t **)(fs[s] + 0x460);
        if (!arr || n <= 0 || n > 400) continue;
        if ((const uint8_t *)card >= arr && (const uint8_t *)card < arr + (size_t)n * 0xE8 &&
            ((const uint8_t *)card - arr) % 0xE8 == 0) {
            *side = s; *idx = (int)(((const uint8_t *)card - arr) / 0xE8);
            return 1;
        }
    }
    return 0;
}

static int st_cannot_hit(uint8_t *c)
{
    int i, n = FC_STATUS_N(c);
    uint8_t *st = FC_STATUS(c);
    if (!st || n <= 0 || n > 512) return 0;
    for (i = 0; i < n; i++) {
        int32_t kind = *(int32_t *)(st + (size_t)i * STATUS_SIZE + 0x1C);
        if (kind == 7 || kind == 43) return 1;
    }
    return 0;
}

static void st_cards(uint8_t *f, int side)
{
    uint8_t *arr;
    int i, n;
    if (!f) return;
    n = *(int32_t *)(f + 0x454);
    arr = *(uint8_t **)(f + 0x460);
    if (!arr || n <= 0 || n > 400) return;
    fprintf(st_fp, "Z %d %d %d %d %d %d %d %d\nK %d", side, sf_zone_count(f, 8), sf_zone_count(f, 9), sf_zone_count(f, 10),
            sf_zone_count(f, 11), sf_zone_count(f, 12), sf_zone_count(f, 14), sf_zone_count(f, 17), side);
    for (i = 0; i < n; i++) {
        uint8_t *c = arr + (size_t)i * 0xE8;
        int z = CARD_ZONE(c), flags = 0;
        if (z == 0 || z == 8 || z == 21 || z == 22 || z > 26) continue;   /* deck, token pool, fighter, nowhere */
        __try {
            if (st_stand(c, 0)) flags |= 1;
            if (st_face_down(c)) flags |= 2;
            if (z >= 1 && z <= 7 && st_cannot_hit(c)) flags |= 4;
            if (FC_FLAGS(c) & 0x400) flags |= 8;
            if (z >= 1 && z <= 6) fprintf(st_fp, " %d:%u:%d:%d:%d:%d", i, FC_ID(c), z, flags, st_power(c), st_crit(c));
            else fprintf(st_fp, " %d:%u:%d:%d", i, FC_ID(c), z, flags);
        } __except (EXCEPTION_EXECUTE_HANDLER) { fprintf(st_fp, " %d:%u:%d:-1", i, FC_ID(c), z); }
    }
    fputc('\n', st_fp);
}

/* replay.c rp_feed: the recorded answer `d` is about to be handed to `think` */
static void st_decision(uint8_t *g, uint8_t *think, const RpDecision *d)
{
    uint8_t *fs[2], *df;
    int s, side = -1, i, n;
    const uint8_t *gv = d->gv;
    if (!st_fp || !g) return;
    st_last_ms = GetTickCount64();
    if (rp_mismatch && !st_mism) { fprintf(st_fp, "M %d\n", st_fed); st_mism = 1; }   /* replay.c's check hash differs */
    fs[0] = st_side_fighter(g, 0); fs[1] = st_side_fighter(g, 1);
    df = rp_think_fighter(think);
    for (s = 0; s < 2; s++) if (fs[s] && fs[s] == df) side = s;
    fprintf(st_fp, "D %d %u %d %d %d %d %u", st_fed, d->slot, side, d->req_kind, TURN_NO(g), PHASE(g), (unsigned)TURN_PLAYER(g));
    if (PHASE(g) == 5) {
        __try {
            uint8_t *battle = g + 0x6B0 + 0x60, *list;
            void *atk = st_attacker(battle, 1);
            int as, ai;
            fprintf(st_fp, " c=%d", *(int32_t *)(battle + 0xC48));   /* v10.6.131: drive checks done in this battle */
            if (atk && st_find(fs, atk, &as, &ai)) fprintf(st_fp, " a=%d:%d", as, ai);
            list = st_attacked(battle);
            n = list ? *(int32_t *)(list + 0xC) : 0;
            if (n > 0 && n <= 8) {
                uint8_t *data = *(uint8_t **)(list + 0x18);
                int first = 1;
                for (i = 0; data && i < n; i++) {
                    void *card = *(void **)(data + (size_t)i * 0xB98 + 0xD0);
                    int ts, ti;
                    if (card && st_find(fs, card, &ts, &ti)) { fprintf(st_fp, "%s%d:%d", first ? " t=" : ",", ts, ti); first = 0; }
                }
            }
        } __except (EXCEPTION_EXECUTE_HANDLER) { fputs(" battle=?", st_fp); }
    }
    fputc('\n', st_fp);
    st_cards(fs[0], 0);
    st_cards(fs[1], 1);
    n = d->gv_len >= 0xC ? (d->gv_len - 0xC) / 4 : 0;
    fprintf(st_fp, "W %u %u %u %u %u", d->gv_len > 8 ? gv[4] : 0, d->gv_len > 8 ? gv[5] : 0, d->gv_len > 8 ? gv[6] : 0,
            d->gv_len > 8 ? gv[7] : 0, d->gv_len > 8 ? gv[8] : 0);
    for (i = 0; i < n && i < 128; i++) {
        const uint8_t *q = gv + 0xC + i * 4;
        fprintf(st_fp, " %u:%u:%u", q[0], q[1], (unsigned)*(const uint16_t *)(q + 2));
    }
    fputc('\n', st_fp);
    st_fed++;
}

/* replay.c rp_feed, v10.6.132: in a replay on other card data (rp_loose) only the deck cards (uids 0-53) were checked;
   the energy cards (uids 54-63, card 6351) are the same on every version; an answer naming a later card of either
   fighter (tokens, crests ...) stops the replay with an X line; 1 = stopped */
static int st_refuse_answer(const RpDecision *d)
{
    unsigned i, n;
    char why[120];
    if (!st_fp || d->gv_len < 0xC) return 0;
    n = (d->gv_len - 0xC) / 4u;
    for (i = 0; i < n && i < 128; i++) {
        const uint8_t *q = d->gv + 0xC + i * 4;
        unsigned uid = *(const uint16_t *)(q + 2);
        if (q[1] <= 1 && uid >= 64 && uid != 0xFFFF) {
            _snprintf_s(why, sizeof why, _TRUNCATE, "decision %d names card %u of side %u, not a deck card (other card data)",
                        st_fed, uid, (unsigned)q[1]);
            st_abort(why);
            return 1;
        }
    }
    return 0;
}

/* fightlog.c: an ability began to resolve */
static void st_act(unsigned owner, unsigned id, int index)
{
    if (st_fp) fprintf(st_fp, "R %d %u %u %d\n", st_fed, owner, id, index);
}

/* ---- the run ---------------------------------------------------------------------------------------------- */

/* replay.c rp_flow_hook: the fight's flow has started */
static void st_flow(uint8_t *g)
{
    if (st_state != ST_FIGHT && st_state != ST_STARTING) return;
    InterlockedExchange(&st_state, ST_FIGHT);
    if (rp_loose && st_fp) fputs("L\n", st_fp);   /* v10.6.131: only the decks and seeds were checked (other card data) */
    rp_speed = rp_turbo_budget ? RP_SPEED_MAX : 8;
    rp_fx_off = 0;
    rp_fx(g, 1);
    st_last_ms = GetTickCount64();
}

/* replay.c rp_fight_end_cb */
static void st_fight_end(uint8_t *g, int outcome)
{
    int more;
    if (st_state != ST_FIGHT && st_state != ST_STARTING) return;
    if (st_fp) {
        if (rp_bad_setup) {
            fputs("X does not match the cards in this game\n", st_fp);
            st_failed++;
        } else {                                /* as recorded, or a recorded loss (surrender, disconnect) */
            fprintf(st_fp, "E %d %u %d %d\n", outcome, g ? (unsigned)*(uint16_t *)(g + 0x33CE) : 0u, g ? TURN_NO(g) : 0, st_fed);
            st_played++;
        }
        st_close();
    }
    elog("study: %s over (%d decisions written; %d played, %d not)", st_cur, st_fed, st_played, st_failed);
    more = !st_stop_req && st_next < st_nfiles;
    if (more) {
        rp_skip_result = 1;
        InterlockedExchange(&st_state, ST_BETWEEN);
    } else {
        _snprintf_s(st_msg, sizeof st_msg, _TRUNCATE, "STUDY done: %d replays written, %d not playable, %d done before (Study folder)",
                    st_played, st_failed, st_skipped);
        st_msg_tick = GetTickCount64();
        InterlockedExchange(&st_state, ST_LAST);
    }
}

/* menu::CpuFight update, every frame (replay.c rp_menu_frame) */
static void st_menu_frame(uint8_t *m, int state, int changing)
{
    LONG st = st_state;
    char path[MAX_PATH];
    uint8_t *g = game();
    if (st == ST_OFF) return;
    if (st == ST_STARTING && st_start_req) {
        if (state != 0 || changing || g || !rp_cpu_idle) return;
        InterlockedExchange(&st_start_req, 0);
        st_menu = m;
        if (!st_pick(path)) { st_set_msg("STUDY: nothing left to play in the Study folder."); st_off("nothing to play"); return; }
        rp_launch_file(m, path);
        if (rp_mode != RP_ARMED) { st_write_x(path, "replay.c refused it"); st_failed++; st_off("the first replay did not start"); return; }
        st_begin_file(path);
        return;
    }
    if (st == ST_BETWEEN && m == st_menu && state == 11 && !changing && !rp_task_alive(m + 0x49B8)) {
        char why[200];
        rp_skip_result = 0;
        if (!st_pick(path)) { st_off("all played"); return; }
        rp_free(&rp);
        if (!rp_load(path, &rp, why, sizeof why) || !rp_playable(&rp, why, sizeof why)) {
            st_write_x(path, why);
            st_failed++;
            st_off("a replay could not be loaded");
            return;
        }
        rp_tag_warn = 0;
        rp_menu = m;
        rp_rs_kind = 0; rp_view_pending = 0; rp_live = 0; rp_paused = 0; rp_seek_kind = 0; rp_rewinding = 0;
        memset(rp_turn_first, 0xFF, sizeof rp_turn_first);
        rp_rearm_state();                       /* replay.c: counters reset, mode ARMED */
        st_begin_file(path);
        InterlockedExchange(&st_state, ST_STARTING);
        rp_cpu_launch(m);                       /* the launch hook swaps the records in (mode -> LAUNCHING) */
        if (rp_mode == RP_ARMED) { st_abort("the builder did not reach the launch hook"); rp_reset("study relaunch failed"); st_off("relaunch failed"); }
        return;
    }
    if ((st == ST_FIGHT || st == ST_STARTING) && g && st_fp) {
        ULONGLONG now = GetTickCount64();
        char why[96];
        if (st_stop_req) {                      /* the file is played again next time: no X line, no file */
            char vgs[MAX_PATH];
            st_close();
            st_vgs_path(st_cur, vgs, sizeof vgs);
            DeleteFileA(vgs);
            elog("study: stopped during %s", st_cur);
            rp_stop = 1;
        }
        else if (rp_stuck) { _snprintf_s(why, sizeof why, _TRUNCATE, "out of sync at decision %d", st_fed); st_abort(why); }
        else if (rp_eof && !rp_end_applied) {
            if (!st_eof_ms) st_eof_ms = now;
            else if (now - st_eof_ms > ST_EOF_MS) { _snprintf_s(why, sizeof why, _TRUNCATE, "the recording stops at decision %d", st_fed); st_abort(why); }
        } else if (st == ST_FIGHT && now - st_last_ms > ST_STALL_MS) {
            _snprintf_s(why, sizeof why, _TRUNCATE, "nothing asked for %d s after decision %d", ST_STALL_MS / 1000, st_fed);
            st_abort(why);
        }
    }
    if (m == st_menu && state == 0 && !changing && st != ST_STARTING) st_off(st == ST_LAST ? "run finished" : "back on the CPU FIGHT screen");
}

/* ---- window: Ctrl+F9, the line at the top ----------------------------------------------------------------- */

static int st_visible(void)
{
    LONG st = st_state;
    if (!rp_overlay) return 0;
    if (st == ST_OFF || st == ST_LAST) return st_msg[0] && GetTickCount64() - st_msg_tick < 10000;
    return 1;
}

static void st_draw(void)
{
    char buf[260];
    float w, y0 = 6, y1 = 46;
    LONG st = st_state;
    if (st == ST_OFF || st == ST_LAST) strcpy_s(buf, sizeof buf, st_msg);
    else _snprintf_s(buf, sizeof buf, _TRUNCATE, "STUDY %d / %d   written %d, not playable %d   %s   Ctrl+F9: stop",
                     st_next, st_nfiles, st_played, st_failed, st_stop_req ? "stopping after this one..." : "");
    w = df_text_w(buf, 24);
    rp_box(960 - w / 2 - 18, y0, 960 + w / 2 + 18, y1, DF_RGBA(22, 34, 30, 230), DF_RGBA(8, 14, 12, 230), 1.4f, DF_RGBA(120, 160, 140, 255));
    df_text(960, y0 + 8, 24, buf, DF_RGBA(150, 240, 190, 255), 2);
}

/* WM_KEYDOWN in the game's window (replay.c rp_on_message): Ctrl+F9; 1 = the key is ours */
static int st_on_key(WPARAM wp, LPARAM lp)
{
    LONG st = st_state;
    int repeat = (lp & (1 << 30)) != 0;
    if (wp != VK_F9 || GetKeyState(VK_CONTROL) >= 0) return 0;
    if (repeat) return 1;
    if (st == ST_OFF || st == ST_LAST) {
        if (!st_hooked || rp_panel || rp_mode != RP_OFF || sf_active() || !rp_menu_visible() || !rp_cpu_idle) return 1;
        st_played = st_failed = 0;
        if (st_scan() <= 0) {
            _snprintf_s(st_msg, sizeof st_msg, _TRUNCATE, st_skipped ? "STUDY: every replay in %s is done already (%d)."
                                                                      : "STUDY: no .vgr files in %s", st_dir, st_skipped);
            st_msg_tick = GetTickCount64();
            InterlockedExchange(&st_state, ST_OFF);
            return 1;
        }
        sf_off("a study run was started");
        InterlockedExchange(&st_stop_req, 0);
        InterlockedExchange(&st_start_req, 1);
        InterlockedExchange(&st_state, ST_STARTING);
        elog("study: %d replay(s) to play from %s (%d done before)", st_nfiles, st_dir, st_skipped);
        return 1;
    }
    InterlockedExchange(&st_stop_req, 1);
    return 1;
}

static void install_study(void)
{
    if (!rp_hooked || !rp_controls) { elog("study: NOT installed (replay.c's hooks are missing)"); return; }
    st_power = (StStatFn)RVA(0x1401173e0);
    st_crit = (StStatFn)RVA(0x1401167d0);
    st_stand = (StStandFn)RVA(0x140119390);
    st_face_down = (StFaceFn)RVA(0x1401184e0);
    st_attacker = (StAttackerFn)RVA(0x14014df00);
    st_attacked = (StAttackedFn)RVA(0x14014def0);
    {   /* the getters are called, not hooked: check their first bytes (battle_attacker 0x14014df00 is legiondrive.c's
           replacement by now: the game's own callers go there too, so it is called as it is) */
        static const uint8_t list_b[] = {0x48, 0x8D, 0x81, 0xC8, 0x0B, 0x00, 0x00, 0xC3};
        static const uint8_t face_b[] = {0x8B, 0x41, 0x5C, 0xD1, 0xE8, 0xF6, 0xD0, 0x24, 0x01, 0xC3};
        static const uint8_t stand_b[] = {0x84, 0xD2, 0x74, 0x0D, 0x8B, 0x41, 0x5C};
        static const uint8_t crit_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x41, 0x5C};
        st_hooked = memcmp(RVA(0x14014def0), list_b, sizeof list_b) == 0 && memcmp(RVA(0x1401184e0), face_b, sizeof face_b) == 0 &&
                    memcmp(RVA(0x140119390), stand_b, sizeof stand_b) == 0 && memcmp(RVA(0x1401167d0), crit_b, sizeof crit_b) == 0;
        if (!st_hooked)
            elog("study: getter bytes: list %d face %d stand %d crit %d", memcmp(RVA(0x14014def0), list_b, sizeof list_b) == 0,
                 memcmp(RVA(0x1401184e0), face_b, sizeof face_b) == 0, memcmp(RVA(0x140119390), stand_b, sizeof stand_b) == 0,
                 memcmp(RVA(0x1401167d0), crit_b, sizeof crit_b) == 0);
    }
    st_folder();
    elog("study: %s", st_hooked ? "installed (Ctrl+F9 on the CPU FIGHT screen plays the Study folder's replays, .vgs next to each)"
                                : "NOT installed (unexpected bytes at a card getter)");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */

static int32_t t_st_power(void *c) { return 10000 + (int32_t)(((uint8_t *)c)[0x30]) * 1000; }
static int32_t t_st_crit(void *c) { (void)c; return 1; }
static uint8_t t_st_stand(void *c, uint8_t flag) { (void)flag; return (uint8_t)(FC_FLAGS(c) & 1); }
static uint8_t t_st_face_down(void *c) { return (uint8_t)(!((FC_FLAGS(c) >> 1) & 1)); }
static void *t_st_atk;
static uint8_t t_st_list[0x40];
static void *t_st_attacker(void *battle, uint8_t flag) { (void)battle; (void)flag; return t_st_atk; }
static uint8_t *t_st_attacked(void *battle) { (void)battle; return t_st_list; }

static void self_test_study(void)
{
    char dir[MAX_PATH], vgr[MAX_PATH], vgs[MAX_PATH], text[4096];
    uint8_t *think = (uint8_t *)calloc(1, 0x380), *cards0 = (uint8_t *)calloc(6, 0xE8), *cards1 = (uint8_t *)calloc(6, 0xE8);
    uint8_t *f0 = (uint8_t *)calloc(1, 0x9AA0), *f1 = (uint8_t *)calloc(1, 0x9AA0), *recs = (uint8_t *)calloc(1, 0xB98 * 2);
    uint8_t *status = (uint8_t *)calloc(1, STATUS_SIZE);
    RpDecision *d = (RpDecision *)calloc(1, sizeof(RpDecision));
    StStatFn p0 = st_power, c0 = st_crit;
    StStandFn s0 = st_stand;
    StFaceFn fd0 = st_face_down;
    StAttackerFn a0 = st_attacker;
    StAttackedFn l0 = st_attacked;
    RpFighterOfFn fo0 = rp_fighter_of;
    RpThinkFighterFn tf0 = rp_think_fighter;
    uint8_t *g0 = g_test_game;
    FILE *f = NULL;
    size_t n;
    int i;
    elog("study self test");
    CHECK(st_hooked, "study: card getters as expected (installed)");
    if (!think || !cards0 || !cards1 || !f0 || !f1 || !recs || !status || !d) { CHECK(0, "study: scratch memory"); goto done; }
    GetTempPathA(MAX_PATH, dir);
    _snprintf_s(vgr, sizeof vgr, _TRUNCATE, "%svgdd2_study_selftest.vgr", dir);
    st_vgs_path(vgr, vgs, sizeof vgs);
    CHECK(_stricmp(vgs + strlen(vgs) - 4, ".vgs") == 0, "study: the board file is <name>.vgs");
    memset(t_rp_game, 0, sizeof t_rp_game);
    g_test_game = t_rp_game;
    *(int32_t *)(t_rp_game + 0x33DC) = 4; *(int32_t *)(t_rp_game + 0x33E0) = 5; *(uint16_t *)(t_rp_game + 0x33D8) = 1;
    *(void **)(t_rp_game + 0x690) = t_rp_game + 0x620;
    *(void **)(t_rp_game + 0x698) = t_rp_game + 0x620 + 0x38;
    *(int32_t *)(f0 + 0x454) = 6; *(uint8_t **)(f0 + 0x460) = cards0;
    *(int32_t *)(f1 + 0x454) = 6; *(uint8_t **)(f1 + 0x460) = cards1;
    for (i = 0; i < 6; i++) {                  /* side 0: VC (stand), RC 3, two in hand, deck, damage face down */
        static const uint16_t z0[6] = {1, 3, 9, 9, 8, 12}, z1[6] = {1, 4, 7, 9, 8, 12};
        uint8_t *a = cards0 + (size_t)i * 0xE8, *b = cards1 + (size_t)i * 0xE8;
        *(uint16_t *)(a + 0x20) = z0[i]; *(uint32_t *)(a + 0x18) = 100u + (unsigned)i; a[0x30] = (uint8_t)i;
        *(uint16_t *)(b + 0x20) = z1[i]; *(uint32_t *)(b + 0x18) = 200u + (unsigned)i; b[0x30] = (uint8_t)i;
        FC_FLAGS(a) = 2u | (i < 2 ? 1u : 0u);  /* face up (bit 1), standing on circles */
        FC_FLAGS(b) = 2u;
    }
    FC_FLAGS(cards0 + 5 * 0xE8) = 0;           /* the damage card face down */
    *(int32_t *)(status + 0x1C) = 7;           /* side 1's vanguard cannot be hit */
    FC_STATUS_N(cards1) = 1; FC_STATUS(cards1) = status;
    t_rp_fighters[0] = f0; t_rp_fighters[1] = f1;
    rp_fighter_of = t_rp_fighter_of;
    rp_think_fighter = t_rp_think_fighter;
    st_power = t_st_power; st_crit = t_st_crit; st_stand = t_st_stand; st_face_down = t_st_face_down;
    st_attacker = t_st_attacker; st_attacked = t_st_attacked;
    t_st_atk = cards0;                          /* side 0's vanguard attacks side 1's vanguard */
    memset(t_st_list, 0, sizeof t_st_list);
    *(int32_t *)(t_st_list + 0xC) = 1; *(uint8_t **)(t_st_list + 0x18) = recs;
    *(void **)(recs + 0xD0) = cards1;
    st_fp = _fsopen(vgs, "wb", _SH_DENYWR);
    CHECK(st_fp != NULL, "study: the board file opens");
    if (!st_fp) goto done;
    st_fed = 0;
    *(uint16_t *)(think + 0x280) = 1;           /* seat 1 = side 1 decides (a guard) */
    d->slot = 1; d->req_kind = 9; d->gv_len = 0xC + 8;
    d->gv[0] = 'G'; d->gv[1] = 'V'; d->gv[4] = 0xA; d->gv[5] = 2;
    d->gv[0xC] = 0; d->gv[0xD] = 1; *(uint16_t *)(d->gv + 0xE) = 0;           /* the guarded unit: side 1 uid 0 */
    d->gv[0x10] = 1; d->gv[0x11] = 1; *(uint16_t *)(d->gv + 0x12) = 3;        /* the guardian: side 1 uid 3 */
    st_decision(t_rp_game, think, d);
    st_act(0, 100, 2);
    st_close();
    text[0] = 0;
    if (fopen_s(&f, vgs, "rb") == 0 && f) { n = fread(text, 1, sizeof text - 1, f); text[n] = 0; fclose(f); }
    CHECK(strcmp(text,
                 "D 0 1 1 9 4 5 1 c=0 a=0:0 t=1:0\n"
                 "Z 0 1 2 0 0 1 0 0\nK 0 0:100:1:1:10000:1 1:101:3:1:11000:1 2:102:9:0 3:103:9:0 5:105:12:2\n"
                 "Z 1 1 1 0 0 1 0 0\nK 1 0:200:1:4:10000:1 1:201:4:0:11000:1 2:202:7:0 3:203:9:0 5:205:12:0\n"
                 "W 10 2 0 0 0 0:1:0 1:1:3\n"
                 "R 1 0 100 2\n") == 0,
          "study: decision line (seat, side, battle), counts, every card but the deck (power / critical on circles, face down, "
          "cannot be hit), the recorded answer, resolved abilities");
    {   /* a finished file is skipped by the next run, an unfinished one is played again */
        CHECK(!st_done_already(vgr), "study: a file without an E / X line is not done");
        if (fopen_s(&f, vgs, "ab") == 0 && f) { fputs("E 2 1 9 1\n", f); fclose(f); }
        CHECK(st_done_already(vgr), "study: a file ending in E is done (skipped next time)");
        st_write_x(vgr, "a CPU fight");
        CHECK(st_done_already(vgr), "study: a refused file gets an X line (skipped next time)");
    }
    {   /* v10.6.132: on other card data an answer naming a card past the decks and energy (uid 64+) stops the replay */
        RpDecision *e = (RpDecision *)calloc(1, sizeof(RpDecision));
        int stop0 = rp_stop, failed0 = st_failed;
        if (e) {
            st_fp = _fsopen(vgs, "wb", _SH_DENYWR);
            e->gv_len = 0xC + 8;
            e->gv[0xC] = 0; e->gv[0xD] = 1; *(uint16_t *)(e->gv + 0xE) = 3;       /* a hand card: fine */
            e->gv[0x10] = 0; e->gv[0x11] = 0; *(uint16_t *)(e->gv + 0x12) = 63;   /* the last energy card: fine */
            CHECK(st_fp && !st_refuse_answer(e) && st_fp != NULL && !rp_stop, "study: deck and energy cards (uids 0-63) are handed over");
            *(uint16_t *)(e->gv + 0x12) = 70;                                      /* a token / crest card */
            CHECK(st_refuse_answer(e) && st_fp == NULL && rp_stop && st_failed == failed0 + 1,
                  "study: a card past the decks on other card data stops the replay (X line, file closed)");
            *(uint16_t *)(e->gv + 0x12) = 0xFFFF; rp_stop = 0;
            st_fp = _fsopen(vgs, "wb", _SH_DENYWR);
            CHECK(!st_refuse_answer(e), "study: 'no card' (0xFFFF) is not a card past the decks");
            st_close();
        }
        rp_stop = stop0; st_failed = failed0;
        free(e);
    }
    {   /* v10.6.131: replay.c's deck check for recordings on other card data: list index = uid, 50-53 = flat 60-63 */
        uint8_t *arr = (uint8_t *)calloc(60, 0xE8), *fake = (uint8_t *)calloc(1, 0x9AA0), flat[0x338];
        memset(flat, 0, sizeof flat);
        if (arr && fake) {
            int k;
            *(int32_t *)(fake + 0x454) = 60; *(uint8_t **)(fake + 0x460) = arr;
            for (k = 0; k < 54; k++) {
                uint32_t id = 5000u + (uint32_t)k;
                *(uint32_t *)(arr + (size_t)k * 0xE8 + 0x18) = id | (k == 7 ? 0x80000000u : 0);
                *(uint32_t *)(flat + 0x10 + 4 * (k < 50 ? k : k + 10)) = id;
            }
            for (k = 54; k < 60; k++) *(uint32_t *)(arr + (size_t)k * 0xE8 + 0x18) = 9999;   /* tokens: not compared */
            CHECK(rp_decks_match(fake, flat), "study: decks as recorded (main 0-49, ride 50-53; tokens after them not compared)");
            *(uint32_t *)(flat + 0x10 + 4 * 61) = 1234;                                       /* ride deck card 51 differs */
            CHECK(!rp_decks_match(fake, flat), "study: a different deck card is a different fight");
        }
        free(arr); free(fake);
    }
    {   /* the folder: Saved Games\VGDD2\Replays\ -> Saved Games\VGDD2\Study\ */
        char keep[MAX_PATH], keep_st[MAX_PATH];
        strcpy_s(keep, sizeof keep, rp_dir); strcpy_s(keep_st, sizeof keep_st, st_dir);
        strcpy_s(rp_dir, sizeof rp_dir, "C:\\Users\\X\\Saved Games\\VGDD2\\Replays\\");
        st_dir[0] = 0;
        st_folder();
        CHECK(strcmp(st_dir, "C:\\Users\\X\\Saved Games\\VGDD2\\Study\\") == 0, "study: the Study folder sits next to Replays");
        strcpy_s(rp_dir, sizeof rp_dir, keep); strcpy_s(st_dir, sizeof st_dir, keep_st);
    }
    DeleteFileA(vgs);
done:
    st_close();
    st_power = p0; st_crit = c0; st_stand = s0; st_face_down = fd0; st_attacker = a0; st_attacked = l0;
    rp_fighter_of = fo0; rp_think_fighter = tf0;
    t_rp_fighters[0] = t_rp_fighters[1] = NULL;
    g_test_game = g0;
    free(think); free(cards0); free(cards1); free(f0); free(f1); free(recs); free(status); free(d);
}
