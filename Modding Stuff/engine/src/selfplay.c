/* ---- v10.6.88 - v10.6.93 self-play: the CPU plays both sides of a CPU fight, unattended (#included last by vgdd2_engine.c) ----
 *
 * User (2026-11-12): "if we need to do these heavy fine tunes for every deck it's gonna take a while. Can't we do
 * some more research and learning to reduce the fine tune process?" -> "Build it". Until now the fan AI (packs/cpus/ai)
 * could only be judged by the user playing a fight against it. This module lets a CPU fight run with an AI player in
 * BOTH seats, many fights in a row, as fast as the game can step, and writes one line per fight to a file, so a
 * change to the AI can be measured (win rate, turns, failed decisions) without anybody playing.
 *
 * The game supports it by itself: a FightSetup record's type (+0x204: User 0, AI 1, Net 2) decides the thinker
 * (fighter_think_create 0x140170e80), an AI thinker gets its own Lua state (FightLua slot 0-3, sub_1401731a0) and its
 * script number from record +0x20c. replay.c already has the rest: the launch hook in the CPU FIGHT builder, fight
 * kind 8 (no rewards, saves, stats or history; the field is view-only), the fast stepping of a seek, the skipped
 * result screen and the "build the fight again" of a restart.
 *
 * Use (a development tool: nothing happens without the file)
 *   vgdd2_selfplay.ini next to VGDD2.exe:
 *     fights = 20      fights in a batch
 *     ai = 0           AI script number for YOUR deck's seat (0 = the same script as the CPU deck's)
 *     cpu_ai = 0       AI script number for the CPU deck's seat (0 = that deck's own)
 *     speed = fast     fast, or 1 / 2 / 4 / 8 / 16 (logic steps per frame); F during a batch: fast -> 1 -> 4 -> fast
 *     record = 1       every fight is recorded like any other (Replays folder, "..._Auto.vgr": watch it with REPLAYS)
 *     stall = 180      seconds without a decision before a fight is given up as a draw
 *     mirror = 0       v10.6.89: 1 = YOUR seat plays a copy of the CPU deck too (the same deck on both sides, so only
 *                      the two AI scripts differ; the deck you pick does not matter then)
 *     mirror = 2       v10.6.93: both seats play YOUR deck (a deck nobody has played yet learns from itself); the
 *                      CPU deck's seat then runs cpu_ai, or ai when cpu_ai is 0
 *     trial = 1        v10.6.93: Fan.Self().trial is true for the scripts: the fan AI tries its learned numbers a
 *                      little differently each fight and says so in its log (modding/learn.py trial reads it)
 *     after = <command line>, every = 20   v10.6.93: run this program (hidden) after every `every` fights and at
 *                      the end of the batch, e.g. the learner: python -E D:\...\modding\learn.py auto
 *     decks = 114 34 38   v10.6.91, a TOUR: these CPU decks (recipe ids of the CPU list on screen), `fights` fights
 *                      each, both seats on that deck (mirror is forced). `decks = all` = every deck of the list whose
 *                      own AI script is not a handicapped one (number ending in 3) or a fan one (9000+). With a
 *                      tour F9 starts at once: nothing is picked by hand.
 *   On the CPU FIGHT screen F9 arms it (a line at the top says so; F9 again: off). Then start a CPU fight the
 *   usual way: opponent, its deck, your deck. That fight and the next ones run by themselves; F9 stops the batch
 *   (the running fight ends as a draw and is not counted). The last fight shows its result screen as usual.
 *   Results: vgdd2_selfplay.csv next to VGDD2.exe (modding/cpus.py selfplay reads it); the AI's own log lines
 *   are in vgdd2_ai.log under the same fight number ("game_fight").
 *
 * How
 *  - launch hook (replay.c rp_launch_cb, CPU builder 0x1401ec410 just before fight::Fight copies its FightParam):
 *    an armed batch turns the plain CPU fight (record 0 User, record 1 AI, kind 0) into record 0 AI + kind 8, with
 *    the AI script numbers of the ini. The seeds stay the game's (player_record_ctor draws them).
 *  - fight_setup (replay.c rp_setup_hook): option byte 9 (Difficulty) is 2 during the call, so nobody starts with
 *    2 damage; fight_difficulty 0x14016f5b0 answers 2 while a self-play fight is set up or runs, so the trigger
 *    handicap 0x140136050 (an AI player at Difficulty 0 never checks a trigger) stays off. AI script numbers that
 *    end in 3 are the game's handicapped ones (same function): the ini's numbers are refused when they do.
 *  - flow start .. fight end: with speed = fast the frame runs up to RP_TURBO_MAX logic steps inside replay.c's
 *    time budget, cut-ins / effects / voice off (rp_turbo_ok, rp_fx), as a replay seek does.
 *  - fight end (Fight state 4): the result line is written; unless it was the last fight the result screen is
 *    skipped (rp_skip_result) and, when menu::CpuFight (state 11) sees the fight task gone, the builder is called
 *    again (as replay.c's restart does): no menu reload in between.
 *  - a fight that asks nobody anything for `stall` seconds, or passes turn SF_TURN_LIMIT, ends as a draw
 *    ("stalled" / "turn limit" in the file); three stalls end the batch.
 *  - mirror (v10.6.89; first 30-fight batch 2026-11-12: the game's script 0099 on a deck it has no card table for
 *    answered 1413 decisions with a script error and lost 0 - 30, so "the game's AI" can only be measured on a deck
 *    of its own): record 1 is written to its flat form (player_record_to_flat 0x140358a10), its deck record
 *    (flat +0x10, 0x250 bytes, save format) is put into record 0's flat form, and record 0 is read back from that
 *    (player_record_from_flat 0x140358490, as a replay does for both records).
 *  - tour (v10.6.91): menu::CpuFight keeps its list at +0x24f30 (count +0x24f24), 0xa0 bytes an entry: +0x10 + 0x24 *
 *    slot = that deck's recipe header (18 x u16: [0] recipe id, [14] AI script, as in deck_recipe_*.tbb). The builder
 *    reads the chosen entry +0x4ca0 and slot +0x254bc, so the tour only sets those two before every build. F9 starts
 *    it the way replay.c starts a replay: fade out, menu state 8 (-> 9 builds the fight).
 *  - Fan.Self().auto is true for the AI scripts in such a fight, and Fan.Random(n) gives 1..n: the fan AI picks its
 *    rock-paper-scissors hand at random there (two fixed hands would tie five times = a lost fight).
 */

#define SF_INI         "vgdd2_selfplay.ini"
#define SF_CSV         "vgdd2_selfplay.csv"
#define SF_TURN_LIMIT  120
#define SF_MAX_STALLS  3                        /* in a row */
#define SF_MAX_DECKS   256
#define SF_LOWER(ch)   ((char)((ch) >= 'A' && (ch) <= 'Z' ? (ch) + 32 : (ch)))

enum { SF_OFF, SF_ARMED, SF_LAUNCHING, SF_FIGHT, SF_BETWEEN, SF_LAST };
typedef struct SfCfg {                          /* speed 0 = fast, else steps x N */
    int fights, ai, cpu_ai, speed, record, stall, mirror;
    int all, ndecks, decks[SF_MAX_DECKS];       /* a tour: every deck of the list / these recipe ids */
    int trial, every;                           /* scripts may try things; run `after` every N fights */
    char after[400];
} SfCfg;
typedef int (*SfSpawnFn)(const char *command);
typedef struct SfTour { int entry, slot, recipe, script; } SfTour;
typedef void (*SfToFlatFn)(void *record, void *flat);
typedef int (*SfDiffFn)(uint8_t *g);

static SfCfg sf_cfg = {10, 0, 0, 0, 1, 180, 0};
static SfToFlatFn sf_to_flat;                   /* player_record_to_flat 0x140358a10; NULL = no mirror */
static volatile LONG sf_state;
static volatile LONG sf_stop;                   /* F9 during a batch (window thread -> game thread) */
static volatile LONG sf_speed_req;              /* F during a batch */
static uint8_t *sf_menu;                        /* the CPU FIGHT menu that started the batch */
static int sf_hooked;                           /* the difficulty hook is in place (and replay.c's controls) */
static SfDiffFn sf_diff_orig;
static int sf_flowing;                          /* the fight's flow has started (fast stepping allowed) */
static int sf_skip_set;                         /* rp_skip_result was set by this module */
static int sf_batch, sf_no, sf_won[3];          /* batch id (time), fights started, results: seat 0 / seat 1 / draw */
static int sf_stalls;
static SfTour sf_tour[SF_MAX_DECKS];            /* the tour's decks as found in the menu's CPU list */
static int sf_tour_n, sf_total, sf_recipe;      /* decks; fights of the whole batch; the recipe being played (tour) */
static volatile LONG sf_tour_req;               /* F9 with a tour in the ini: start it (window thread -> game thread) */
static char sf_msg[160];                        /* why a tour did not start, shown for a few seconds */
static HANDLE sf_after_proc;                    /* the `after` program still running, or NULL */
static int sf_after_runs;
static ULONGLONG sf_msg_tick;
static int sf_ai[2], sf_first, sf_dec[2];
static uint32_t sf_deck[2], sf_seed[2];
static ULONGLONG sf_t0, sf_last_ms;
static const char *sf_note = "";                /* "" a fight played to its end; else why it was cut short */
static char sf_dir[MAX_PATH];                   /* self test: where the ini and the result file are */

static void sf_path(char *out, size_t n, const char *name)
{
    if (sf_dir[0]) _snprintf_s(out, n, _TRUNCATE, "%s%s", sf_dir, name);
    else ai_path(out, n, name);
}

/* ---- settings --------------------------------------------------------------------------------------------- */

static void sf_parse(const char *text, SfCfg *c)
{
    const char *p = text;
    while (*p) {
        char key[32], val[32];
        size_t k = 0, v = 0;
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (*p == ';' || *p == '#' || *p == '[') { while (*p && *p != '\n') p++; continue; }
        while (*p && *p != '=' && *p != '\n' && *p != ' ' && *p != '\t' && k + 1 < sizeof key) key[k++] = SF_LOWER(*p), p++;
        key[k] = 0;
        while (*p == ' ' || *p == '\t') p++;
        if (*p != '=') { while (*p && *p != '\n') p++; continue; }
        p++;
        while (*p == ' ' || *p == '\t') p++;
        if (strcmp(key, "after") == 0) {             /* the rest of the line: a command line */
            size_t m = 0;
            while (*p && *p != '\n' && *p != '\r' && m + 1 < sizeof c->after) c->after[m++] = *p++;
            while (m > 0 && (c->after[m - 1] == ' ' || c->after[m - 1] == '\t')) m--;
            c->after[m] = 0;
            while (*p && *p != '\n') p++;
            continue;
        }
        if (strcmp(key, "decks") == 0) {             /* a list: recipe ids apart by spaces / commas, or "all" */
            c->ndecks = 0;
            c->all = 0;
            while (*p && *p != '\n' && *p != '\r' && *p != ';' && *p != '#') {
                if (*p >= '0' && *p <= '9') {
                    int id = 0;
                    while (*p >= '0' && *p <= '9') { if (id < 100000) id = id * 10 + (*p - '0'); p++; }
                    if (id > 0 && id <= 0xFFFF && c->ndecks < SF_MAX_DECKS) c->decks[c->ndecks++] = id;
                } else if ((p[0] == 'a' || p[0] == 'A') && (p[1] == 'l' || p[1] == 'L') && (p[2] == 'l' || p[2] == 'L')) {
                    c->all = 1;
                    p += 3;
                } else p++;
            }
            while (*p && *p != '\n') p++;
            continue;
        }
        while (*p && *p != '\n' && *p != '\r' && *p != ' ' && *p != '\t' && *p != ';' && *p != '#' && v + 1 < sizeof val)
            val[v++] = SF_LOWER(*p), p++;
        val[v] = 0;
        while (*p && *p != '\n') p++;
        if (!k || !v) continue;
        if (strcmp(key, "fights") == 0) c->fights = atoi(val);
        else if (strcmp(key, "ai") == 0) c->ai = atoi(val);
        else if (strcmp(key, "cpu_ai") == 0) c->cpu_ai = atoi(val);
        else if (strcmp(key, "speed") == 0) c->speed = strcmp(val, "fast") == 0 ? 0 : atoi(val);
        else if (strcmp(key, "record") == 0) c->record = atoi(val) != 0;
        else if (strcmp(key, "stall") == 0) c->stall = atoi(val);
        else if (strcmp(key, "mirror") == 0) c->mirror = atoi(val) == 2 ? 2 : atoi(val) != 0;
        else if (strcmp(key, "trial") == 0) c->trial = atoi(val) != 0;
        else if (strcmp(key, "every") == 0) c->every = atoi(val);
    }
    if (c->fights < 1) c->fights = 1;
    if (c->fights > 100000) c->fights = 100000;
    if (c->ai < 0 || c->ai > 9999) c->ai = 0;
    if (c->cpu_ai < 0 || c->cpu_ai > 9999) c->cpu_ai = 0;
    if (c->speed < 0 || c->speed > 16) c->speed = 0;
    if (c->stall < 20) c->stall = 20;
    if (c->stall > 3600) c->stall = 3600;
    if (c->every < 0 || c->every > 100000) c->every = 0;
}

/* 1 = the file is there (and c holds its settings over the defaults) */
static int sf_read_ini(SfCfg *c)
{
    static const SfCfg def = {10, 0, 0, 0, 1, 180, 0};
    static char buf[8192];
    char path[MAX_PATH];
    FILE *f = NULL;
    size_t n;
    *c = def;
    sf_path(path, sizeof path, SF_INI);
    if (!path[0] || fopen_s(&f, path, "rb") != 0 || !f) return 0;
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    sf_parse(buf, c);
    return 1;
}

/* ---- state ------------------------------------------------------------------------------------------------ */

static int sf_active(void) { LONG s = sf_state; return s == SF_LAUNCHING || s == SF_FIGHT || s == SF_BETWEEN; }
static int sf_in_fight(void) { LONG s = sf_state; return s == SF_LAUNCHING || s == SF_FIGHT; }   /* aibridge.c: Fan.Self().auto */
static int sf_recording(void) { return sf_cfg.record != 0; }
static int sf_trial(void) { return sf_in_fight() && sf_cfg.trial != 0; }   /* aibridge.c: Fan.Self().trial */

/* the `after` program (the learner): hidden, not waited for; not started again while the last one still runs */
static int sf_spawn_real(const char *command)
{
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    char cmd[420];
    if (sf_after_proc) {
        if (WaitForSingleObject(sf_after_proc, 0) == WAIT_TIMEOUT) return 0;
        CloseHandle(sf_after_proc);
        sf_after_proc = NULL;
    }
    memset(&si, 0, sizeof si);
    si.cb = sizeof si;
    strcpy_s(cmd, sizeof cmd, command);
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW, NULL, NULL, &si, &pi)) {
        elog("selfplay: the `after` program did not start (error %lu): %s", GetLastError(), command);
        return 0;
    }
    CloseHandle(pi.hThread);
    sf_after_proc = pi.hProcess;
    return 1;
}
static SfSpawnFn sf_spawn = sf_spawn_real;

static void sf_off(const char *why)
{
    if (sf_state != SF_OFF)
        elog("selfplay: off (%s) after %d fight(s): seat 0 won %d, seat 1 won %d, %d draw(s)", why, sf_no, sf_won[0], sf_won[1], sf_won[2]);
    if (sf_skip_set) { rp_skip_result = 0; sf_skip_set = 0; }
    sf_flowing = 0;
    sf_tour_n = 0;
    InterlockedExchange(&sf_tour_req, 0);
    InterlockedExchange(&sf_stop, 0);
    InterlockedExchange(&sf_speed_req, 0);
    InterlockedExchange(&sf_state, SF_OFF);
}

static int sf_arm(void)
{
    SfCfg c;
    if (!sf_hooked) { elog("selfplay: not available (its hooks are not installed)"); return 0; }
    if (!sf_read_ini(&c)) return 0;             /* no file: F9 does nothing */
    if ((c.ai && c.ai % 10 == 3) || (c.cpu_ai && c.cpu_ai % 10 == 3)) {
        elog("selfplay: AI numbers that end in 3 are the game's handicapped ones (no triggers): not armed");
        return 0;
    }
    if ((c.all || c.ndecks) && !sf_to_flat) {
        elog("selfplay: a tour needs both seats on the CPU deck, and that is not available (unexpected bytes): not armed");
        return 0;
    }
    sf_cfg = c;
    sf_no = sf_stalls = 0;
    sf_won[0] = sf_won[1] = sf_won[2] = 0;
    sf_batch = (int)(_time64(NULL) & 0x7FFFFFFF);
    sf_menu = NULL;
    sf_tour_n = 0;
    sf_recipe = 0;
    sf_total = c.fights;
    sf_msg[0] = 0;
    InterlockedExchange(&sf_stop, 0);
    if (c.mirror && !sf_to_flat) { elog("selfplay: mirror is not available (unexpected bytes): each seat keeps its own deck"); sf_cfg.mirror = 0; }
    if (c.all || c.ndecks) sf_cfg.mirror = 1;   /* a tour: the game's script only plays its own deck */
    InterlockedExchange(&sf_tour_req, (c.all || c.ndecks) ? 1 : 0);   /* the menu's update (game thread) starts it */
    InterlockedExchange(&sf_state, SF_ARMED);
    elog("selfplay: armed (%d fights, ai %d, cpu_ai %d, speed %d, record %d, stall %d s, mirror %d%s)", c.fights, c.ai, c.cpu_ai, c.speed,
         c.record, c.stall, sf_cfg.mirror, c.all ? ", tour: every deck of the list" : c.ndecks ? ", tour" : "");
    return 1;
}

/* ---- launch and setup -------------------------------------------------------------------------------------- */

/* replay.c's launch hook: the CPU builder's FightParam, just before fight::Fight copies it */
static void sf_swap_setup(uint8_t *m, uint8_t *s)
{
    LONG st = sf_state;
    int32_t own;
    if (rp_mode != RP_OFF || (st != SF_ARMED && st != SF_BETWEEN)) return;
    if (st == SF_BETWEEN && m != sf_menu) return;
    if (*(int32_t *)(s + 0x4D0) != 0 || *(int32_t *)(s + 0x204) != 0 || *(int32_t *)(s + 0x268 + 0x204) != 1) {
        elog("selfplay: not a plain CPU fight (kind %d, players %d / %d): left alone", *(int32_t *)(s + 0x4D0),
             *(int32_t *)(s + 0x204), *(int32_t *)(s + 0x268 + 0x204));
        if (st == SF_BETWEEN) sf_off("the next fight was not a CPU fight");
        return;
    }
    own = *(int32_t *)(s + 0x268 + 0x20C);
    if (!sf_cfg.cpu_ai && own % 10 == 3)
        elog("selfplay: note: this CPU deck's own AI script %d is a handicapped one (it never checks a trigger)", own);
    if (sf_cfg.mirror && sf_to_flat) {                              /* both seats on one deck */
        uint8_t f0[RP_FLAT], f1[RP_FLAT];
        memset(f0, 0, sizeof f0); memset(f1, 0, sizeof f1);
        sf_to_flat(s, f0);
        sf_to_flat(s + 0x268, f1);
        if (sf_cfg.mirror == 2) {                                   /* ... mine: the CPU's seat gets a copy of it */
            memcpy(f1 + 0x10, f0 + 0x10, 0x250);
            rp_from_flat(s + 0x268, f1);
            own = sf_cfg.ai ? sf_cfg.ai : own;                      /* (its own script does not know my deck) */
        } else {                                                    /* ... the CPU's: my seat gets a copy of it */
            memcpy(f0 + 0x10, f1 + 0x10, 0x250);                    /* the deck record (save format) */
            rp_from_flat(s, f0);
        }
    }
    *(int32_t *)(s + 0x204) = 1;                                    /* seat 0: an AI player too */
    *(int32_t *)(s + 0x20C) = sf_cfg.ai ? sf_cfg.ai : own;
    if (sf_cfg.cpu_ai) *(int32_t *)(s + 0x268 + 0x20C) = sf_cfg.cpu_ai;
    else if (sf_cfg.mirror == 2) *(int32_t *)(s + 0x268 + 0x20C) = own;
    *(int32_t *)(s + 0x4D0) = 8;                                    /* no rewards, saves, stats or history */
    *(uint8_t *)(s + 0x56C) = 0;                                    /* no clock */
    sf_menu = m;
    InterlockedExchange(&sf_state, SF_LAUNCHING);
    elog("selfplay: fight %d of %d: seat 0 on AI %d, seat 1 on AI %d%s, recipe %d", sf_no + 1, sf_total,
         *(int32_t *)(s + 0x20C), *(int32_t *)(s + 0x268 + 0x20C), sf_cfg.mirror ? " (both on the CPU deck)" : "", sf_recipe);
}

/* replay.c's fight_setup hook, before the game's code: 1 = this fight is ours */
static int sf_setup_begin(uint8_t *param)
{
    LONG st = sf_state;
    if (st == SF_OFF) return 0;
    if (st == SF_LAUNCHING && rp_mode == RP_OFF && *(int32_t *)(param + 0x4D0) == 8) return 1;
    sf_off("another fight was set up");
    return 0;
}

static void sf_setup_end(uint8_t *g, int ok)
{
    int k;
    if (!ok) { sf_off("the fight could not be set up"); return; }
    sf_no++;
    sf_flowing = 0;
    sf_first = -1;
    sf_note = "";
    sf_t0 = sf_last_ms = GetTickCount64();
    for (k = 0; k < 2; k++) {
        const uint8_t *flat = g + 0x2D54 + k * RP_FLAT;
        uint32_t id = *(const uint32_t *)(flat + 0x10 + 63 * 4) & 0x7FFFFFFFu;     /* the ride deck's last card */
        if (!id) id = *(const uint32_t *)(flat + 0x10) & 0x7FFFFFFFu;             /* no ride deck: the first card */
        sf_ai[k] = *(const int32_t *)(flat + 8);
        sf_seed[k] = *(const uint32_t *)(flat + 0xC);
        sf_deck[k] = id;
        sf_dec[k] = 0;
    }
    InterlockedExchange(&sf_state, SF_FIGHT);
}

/* flow start (replay.c rp_flow_hook, before the game's code): from here the fight may be stepped fast */
static void sf_flow(uint8_t *g)
{
    if (sf_state != SF_FIGHT) return;
    sf_flowing = 1;
    sf_last_ms = GetTickCount64();
    rp_fx_off = 0;                              /* a new FightMgr: nothing saved from the last one */
    if (sf_cfg.speed == 0) rp_fx(g, 1);
}

/* every decision of every thinker (replay.c rp_deliver_hook) */
static void sf_decision(uint8_t *think)
{
    uint16_t slot;
    uint8_t *g;
    if (sf_state != SF_FIGHT) return;
    slot = *(uint16_t *)(think + 0x280);
    if (slot < 2) sf_dec[slot]++;
    sf_last_ms = GetTickCount64();
    g = game();
    if (sf_first < 0 && g && PHASE(g) >= 3 && PHASE(g) <= 5 && TURN_PLAYER(g) < 2) sf_first = TURN_PLAYER(g);
}

/* ---- the running fight -------------------------------------------------------------------------------------- */

static void sf_end_now(uint8_t *g, const char *why)
{
    int k;
    if (sf_note[0]) return;                     /* already being ended */
    sf_note = why;
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (f) f[0x99E0] = 1;                   /* both lost = a draw, the game's own end path */
    }
    *(uint16_t *)(g + 0x33CE) = 15;
    elog("selfplay: fight %d cut short (%s) in turn %d", sf_no, why, TURN_NO(g));
}

/* the game loop, every frame (replay.c rp_loop_cb): the frame's step multiplier */
static int sf_loop_k(void)
{
    uint8_t *g = game();
    LONG st = sf_state;
    if (InterlockedExchange(&sf_speed_req, 0)) {
        sf_cfg.speed = sf_cfg.speed == 0 ? 1 : sf_cfg.speed < 4 ? 4 : 0;
        if (st == SF_FIGHT && sf_flowing && g) rp_fx(g, sf_cfg.speed == 0);
    }
    if (st == SF_FIGHT && sf_flowing && g) {
        ULONGLONG now = GetTickCount64();
        if (sf_stop) sf_end_now(g, "stopped");
        else if (now - sf_last_ms > (ULONGLONG)sf_cfg.stall * 1000) { if (!sf_note[0]) sf_stalls++; sf_end_now(g, "stalled"); }
        else if (TURN_NO(g) > SF_TURN_LIMIT) sf_end_now(g, "turn limit");
    }
    if (st == SF_LAUNCHING || st == SF_FIGHT || st == SF_BETWEEN) return sf_cfg.speed == 0 ? RP_SEEK_SPEED : sf_cfg.speed;
    return 1;
}

static int sf_turbo_ok(void)
{
    uint8_t *g;
    if (sf_state != SF_FIGHT || !sf_flowing || sf_cfg.speed != 0) return 0;
    g = game();
    return g && *(int32_t *)(g + 0x6A0) == 8;
}

static int sf_zone_count(uint8_t *f, int zone)
{
    uint8_t *arr;
    int i, n, c = 0;
    if (!f) return -1;
    n = *(int32_t *)(f + 0x454);
    arr = *(uint8_t **)(f + 0x460);
    if (n < 0 || n > 400 || (n && !arr)) return -1;
    for (i = 0; i < n; i++) if (CARD_ZONE(arr + (size_t)i * 0xE8) == zone) c++;
    return c;
}

static void sf_csv_line(char *out, size_t n, uint8_t *g, int winner)
{
    SYSTEMTIME t;
    const char *file = strrchr(rp_out_path, '\\');
    uint8_t *f0 = rp_fighter(g, 0), *f1 = rp_fighter(g, 1);
    GetLocalTime(&t);
    _snprintf_s(out, n, _TRUNCATE,
                "%04d-%02d-%02d,%02d:%02d:%02d,%d,%d,%d,%d,%d,%d,%u,%u,%d,%d,%u,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.1f,%d,%s,%s,%u,%u,%d\r\n",
                t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute, t.wSecond, sf_batch, sf_no, sf_total, fw_fight_no,
                sf_ai[0], sf_ai[1], sf_deck[0], sf_deck[1], sf_first, winner, (unsigned)*(uint16_t *)(g + 0x33CE), TURN_NO(g),
                sf_zone_count(f0, 12), sf_zone_count(f1, 12), sf_zone_count(f0, 9), sf_zone_count(f1, 9),
                sf_zone_count(f0, 8), sf_zone_count(f1, 8), sf_dec[0], sf_dec[1],
                (double)(GetTickCount64() - sf_t0) / 1000.0, g_ai_errors, sf_note,
                sf_cfg.record && file ? file + 1 : "", sf_seed[0], sf_seed[1], sf_recipe);
}

static void sf_csv_write(const char *line)
{
    static const char head[] = "date,time,batch,fight,of,game_fight,ai0,ai1,deck0,deck1,first,winner,reason,turns,damage0,damage1,"
                               "hand0,hand1,deck_left0,deck_left1,decisions0,decisions1,seconds,ai_errors,note,replay,seed0,seed1,recipe\r\n";
    char path[MAX_PATH], old[MAX_PATH], first[sizeof head + 8];
    FILE *f = NULL;
    int fresh;
    sf_path(path, sizeof path, SF_CSV);
    if (!path[0]) return;
    fresh = GetFileAttributesA(path) == INVALID_FILE_ATTRIBUTES;
    if (!fresh && fopen_s(&f, path, "rb") == 0 && f) {      /* a file of an older engine (other columns) is put aside */
        size_t n = fread(first, 1, sizeof head - 1, f);
        fclose(f);
        f = NULL;
        first[n] = 0;
        if (strcmp(first, head) != 0) {
            char name[64];
            _snprintf_s(name, sizeof name, _TRUNCATE, "vgdd2_selfplay.before_%d.csv", sf_batch);
            sf_path(old, sizeof old, name);
            if (MoveFileExA(path, old, MOVEFILE_REPLACE_EXISTING)) { fresh = 1; elog("selfplay: the result file had other columns: kept as %s", name); }
        }
    }
    if (fopen_s(&f, path, "ab") != 0 || !f) { elog("selfplay: cannot write %s", path); return; }
    if (fresh) fputs(head, f);
    fputs(line, f);
    fclose(f);
}

/* Fight state 4 (replay.c rp_fight_end_cb, after the recording was closed): outcome 1 = seat 0 lost, 2 = seat 1 lost */
static void sf_fight_end(uint8_t *g, int outcome)
{
    char line[512];
    int winner = outcome == 2 ? 0 : outcome == 1 ? 1 : -1, last;
    if (sf_state != SF_FIGHT || !g) return;
    sf_csv_line(line, sizeof line, g, winner);
    sf_csv_write(line);
    if (!sf_note[0]) sf_won[winner < 0 ? 2 : winner]++;
    elog("selfplay: fight %d of %d over: %s (turn %d, %d + %d decisions, %.1f s)%s%s", sf_no, sf_cfg.fights,
         winner == 0 ? "seat 0 won" : winner == 1 ? "seat 1 won" : "draw", TURN_NO(g), sf_dec[0], sf_dec[1],
         (double)(GetTickCount64() - sf_t0) / 1000.0, sf_note[0] ? ", " : "", sf_note);
    sf_flowing = 0;
    rp_fx(g, 0);
    last = sf_stop || sf_no >= sf_total || sf_stalls >= SF_MAX_STALLS;
    if (strcmp(sf_note, "stalled") != 0) sf_stalls = 0;     /* (counted in a row) */
    if (sf_cfg.after[0] && (last || (sf_cfg.every > 0 && sf_no % sf_cfg.every == 0))) {
        if (sf_spawn(sf_cfg.after)) { sf_after_runs++; elog("selfplay: after fight %d: %s", sf_no, sf_cfg.after); }
    }
    if (last) {
        if (sf_stalls >= SF_MAX_STALLS) elog("selfplay: %d fights in a row stalled: the batch ends here", sf_stalls);
        InterlockedExchange(&sf_state, SF_LAST);        /* its result screen shows as usual */
    } else {
        rp_skip_result = 1;
        sf_skip_set = 1;
        InterlockedExchange(&sf_state, SF_BETWEEN);
    }
}

/* menu::CpuFight update, every frame (replay.c rp_menu_frame) */
/* the tour's decks: the ini's recipe ids (or every deck worth it) looked up in the menu's CPU list */
static void sf_tour_resolve(uint8_t *m)
{
    int32_t n = *(int32_t *)(m + 0x24F24);
    const uint8_t *list = *(uint8_t *const *)(m + 0x24F30);
    int i, v, k;
    sf_tour_n = 0;
    if (!list || n <= 0 || n > 4096) return;
    if (sf_cfg.all) {
        for (i = 0; i < n; i++) {
            for (v = 0; v < 4 && sf_tour_n < SF_MAX_DECKS; v++) {
                const uint16_t *h = (const uint16_t *)(list + (size_t)i * 0xA0 + 0x10 + v * 0x24);
                if (h[0] && h[14] % 10 != 3 && h[14] < 9000) {
                    SfTour t = {i, v, h[0], h[14]};
                    sf_tour[sf_tour_n++] = t;
                }
            }
        }
        return;
    }
    for (k = 0; k < sf_cfg.ndecks; k++) {
        int found = 0;
        for (i = 0; i < n && !found; i++) {
            for (v = 0; v < 4 && !found; v++) {
                const uint16_t *h = (const uint16_t *)(list + (size_t)i * 0xA0 + 0x10 + v * 0x24);
                if (h[0] == sf_cfg.decks[k] && sf_tour_n < SF_MAX_DECKS) {
                    SfTour t = {i, v, h[0], h[14]};
                    sf_tour[sf_tour_n++] = t;
                    found = 1;
                    if (h[14] % 10 == 3) elog("selfplay: note: recipe %d plays on the handicapped script %d (no triggers)", (int)h[0], (int)h[14]);
                }
            }
        }
        if (!found) elog("selfplay: recipe %d is not in this CPU list (other format, or its opponent is still locked): left out", sf_cfg.decks[k]);
    }
}

/* the deck of the next fight: what the builder reads (chosen entry, slot) */
static void sf_tour_pick(uint8_t *m)
{
    int k;
    if (sf_tour_n <= 0) return;
    k = sf_no / (sf_cfg.fights > 0 ? sf_cfg.fights : 1);
    if (k >= sf_tour_n) k = sf_tour_n - 1;
    *(int32_t *)(m + 0x4CA0) = sf_tour[k].entry;
    *(int32_t *)(m + 0x254BC) = sf_tour[k].slot;
    sf_recipe = sf_tour[k].recipe;
}

static void sf_menu_frame(uint8_t *m, int state, int changing)
{
    LONG st = sf_state;
    if (st == SF_OFF) return;
    if (st == SF_ARMED) {                       /* a tour starts by itself, the way replay.c starts a replay */
        if (!sf_tour_req || state != 0 || changing || game() || !*(uint8_t *)(m + 0x108) || *(int32_t *)(m + 0x128) <= 0) return;
        InterlockedExchange(&sf_tour_req, 0);
        sf_tour_resolve(m);
        if (sf_tour_n <= 0) {
            strcpy_s(sf_msg, sizeof sf_msg, "AUTO FIGHT: none of the tour's decks is in this CPU list (other format, or still locked).");
            sf_msg_tick = GetTickCount64();
            sf_off("no deck of the tour is in this CPU list");
            return;
        }
        sf_total = sf_cfg.fights * sf_tour_n;
        sf_menu = m;
        sf_tour_pick(m);
        rp_fade_out(1);
        *(int32_t *)(m + 0x11C) = 8;            /* wait for the fade, then state 9 builds the fight */
        *(uint8_t *)(m + 0x124) = 1;
        elog("selfplay: tour of %d deck(s), %d fight(s) each: starting with recipe %d (script %d)", sf_tour_n, sf_cfg.fights,
             sf_tour[0].recipe, sf_tour[0].script);
        return;
    }
    if (st == SF_BETWEEN && m == sf_menu && state == 11 && !changing && !rp_task_alive(m + 0x49B8)) {
        rp_skip_result = 0;
        sf_skip_set = 0;
        sf_tour_pick(m);
        rp_cpu_launch(m);                       /* the launch hook makes it ours again (-> SF_LAUNCHING) */
        if (sf_state == SF_BETWEEN) sf_off("the next fight could not be started");
        return;
    }
    if (m == sf_menu && state == 0 && !changing) sf_off(st == SF_LAST ? "batch finished" : "back on the CPU FIGHT screen");
}

/* fight_difficulty 0x14016f5b0 (FightMgr) -> option byte 9, or 2 where the option does not apply */
static int sf_difficulty(uint8_t *g)
{
    if (sf_in_fight() || sc_in_fight()) return 2;   /* v10.6.124: scenario fights too */
    return sf_diff_orig(g);
}

/* ---- window: the line at the top, F9 / F -------------------------------------------------------------------- */

static int sf_visible(void)
{
    LONG st = sf_state;
    if (!rp_overlay) return 0;
    if (st == SF_OFF) return sf_msg[0] && GetTickCount64() - sf_msg_tick < 8000 && rp_cpu_menu && GetTickCount64() - rp_cpu_tick < 250;
    if (st == SF_ARMED) return rp_cpu_menu && GetTickCount64() - rp_cpu_tick < 250;
    return 1;
}

static void sf_text(char *buf, size_t n)
{
    LONG st = sf_state;
    char a[24], b[40];
    const char *s0 = sf_cfg.mirror ? "seat 1" : "your deck", *s1 = sf_cfg.mirror ? "seat 2" : "CPU deck";
    if (st == SF_OFF) { strcpy_s(buf, n, sf_msg); return; }
    if (sf_tour_n > 0 && st != SF_LAST) {
        int k = (sf_no > 0 ? sf_no - 1 : 0) / (sf_cfg.fights > 0 ? sf_cfg.fights : 1);
        _snprintf_s(buf, n, _TRUNCATE, "AUTO FIGHT %d / %d   deck %d of %d (recipe %d)   AI %d  %d - %d  the deck's own   %s   F9: stop   F: speed (%s)",
                    sf_no ? sf_no : 1, sf_total, (k < sf_tour_n ? k : sf_tour_n - 1) + 1, sf_tour_n, sf_recipe, sf_cfg.ai, sf_won[0], sf_won[1],
                    sf_stop ? "stopping..." : "", sf_cfg.speed == 0 ? "fast" : sf_cfg.speed == 1 ? "1x" : "4x");
        return;
    }
    if (st == SF_ARMED && sf_tour_req) { _snprintf_s(buf, n, _TRUNCATE, "AUTO FIGHT: starting the tour..."); return; }
    if (sf_cfg.ai) _snprintf_s(a, sizeof a, _TRUNCATE, "AI %d", sf_cfg.ai); else strcpy_s(a, sizeof a, "the CPU deck's AI");
    if (sf_cfg.cpu_ai) _snprintf_s(b, sizeof b, _TRUNCATE, "the CPU deck on AI %d", sf_cfg.cpu_ai); else strcpy_s(b, sizeof b, "the CPU deck");
    if (st == SF_ARMED && sf_cfg.mirror)
        _snprintf_s(buf, n, _TRUNCATE, "AUTO FIGHT armed: %d fights, the CPU deck on %s against %s. Start a CPU fight (any deck of yours).  (F9: off)",
                    sf_cfg.fights, a, sf_cfg.cpu_ai ? b + 16 : "its own AI");
    else if (st == SF_ARMED)
        _snprintf_s(buf, n, _TRUNCATE, "AUTO FIGHT armed: %d fights, your deck on %s against %s. Start a CPU fight.  (F9: off)",
                    sf_cfg.fights, a, b);
    else if (st == SF_LAST)
        _snprintf_s(buf, n, _TRUNCATE, "AUTO FIGHT done: %s %d - %d %s, %d draw(s)  (" SF_CSV ")", s0, sf_won[0], sf_won[1], s1, sf_won[2]);
    else
        _snprintf_s(buf, n, _TRUNCATE, "AUTO FIGHT %d / %d   %s %d - %d %s   %s   F9: stop   F: speed (%s)", sf_no ? sf_no : 1,
                    sf_total, s0, sf_won[0], sf_won[1], s1, sf_stop ? "stopping..." : "", sf_cfg.speed == 0 ? "fast" : sf_cfg.speed == 1 ? "1x" : "4x");
}

static void sf_draw(void)
{
    char buf[220];
    float w, y0 = 6, y1 = 46;
    sf_text(buf, sizeof buf);
    w = df_text_w(buf, 24);
    rp_box(960 - w / 2 - 18, y0, 960 + w / 2 + 18, y1, DF_RGBA(26, 30, 42, 230), DF_RGBA(10, 12, 18, 230), 1.4f, DF_RGBA(130, 136, 152, 255));
    df_text(960, y0 + 8, 24, buf, DF_RGBA(255, 214, 90, 255), 2);
}

/* WM_KEYDOWN in the game's window (replay.c rp_on_message); 1 = the key is ours */
static int sf_on_key(WPARAM wp, LPARAM lp)
{
    LONG st = sf_state;
    int repeat = (lp & (1 << 30)) != 0;
    if (wp == VK_F9) {
        if (st == SF_OFF) {
            if (repeat || rp_panel || rp_mode != RP_OFF || !rp_menu_visible() || !rp_cpu_idle) return 0;
            return sf_arm();
        }
        if (repeat) return 1;
        if (st == SF_ARMED) sf_off("F9");
        else if (st != SF_LAST) InterlockedExchange(&sf_stop, 1);
        return 1;
    }
    if (wp == 'F' && sf_active() && GetKeyState(VK_CONTROL) >= 0 && GetKeyState(VK_MENU) >= 0) {
        if (!repeat) InterlockedExchange(&sf_speed_req, 1);
        return 1;
    }
    return 0;
}

/* ---- install ------------------------------------------------------------------------------------------------ */

static const uint8_t sf_diff_bytes[] = {0x48, 0x83, 0xEC, 0x28, 0x48, 0x8B, 0x81, 0x48, 0x2D, 0x00, 0x00, 0x48, 0x85, 0xC0};

static void install_selfplay(void)
{
    if (!rp_hooked || !rp_controls) { elog("selfplay: NOT installed (replay.c's hooks are missing)"); return; }
    sf_diff_orig = (SfDiffFn)hook("selfplay difficulty", RVA(0x14016f5b0), sf_diff_bytes, sizeof sf_diff_bytes, (void *)sf_difficulty);
    sf_hooked = sf_diff_orig != NULL;
    {   /* v10.6.89 mirror: player_record_to_flat, checked byte for byte (it is called, not hooked) */
        static const uint8_t flat_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xFA, 0x48, 0x8B, 0xD9,
                                             0x48, 0x83, 0xC2, 0x10, 0xE8};
        if (memcmp(RVA(0x140358a10), flat_bytes, sizeof flat_bytes) == 0) sf_to_flat = (SfToFlatFn)RVA(0x140358a10);
        else elog("selfplay: player_record_to_flat not as expected: no mirror fights");
    }
    elog("selfplay: %s", sf_hooked ? "installed (F9 on the CPU FIGHT screen, only with " SF_INI ")" : "NOT installed (unexpected bytes)");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */

static int t_sf_launches, t_sf_diff_calls;
static uint8_t *t_sf_param;
static void t_sf_cpu_launch(uint8_t *menu)
{
    /* the builder: a plain CPU fight's FightParam, then the launch hook */
    t_sf_launches++;
    memset(t_sf_param, 0, 0x678);
    *(int32_t *)(t_sf_param + 0x268 + 0x200) = 1;
    *(int32_t *)(t_sf_param + 0x268 + 0x204) = 1;
    *(int32_t *)(t_sf_param + 0x268 + 0x20C) = 3100;
    *(uint8_t *)(t_sf_param + 0x56C) = 1;
    sf_swap_setup(menu, t_sf_param);
}
static uint8_t t_sf_dead(void *handle) { (void)handle; return 0; }
static int t_sf_spawned;
static char t_sf_spawn_cmd[400];
static int t_sf_spawn(const char *command) { t_sf_spawned++; strcpy_s(t_sf_spawn_cmd, sizeof t_sf_spawn_cmd, command); return 1; }
/* fake flat forms: byte 0 of a record stands for its deck */
static void t_sf_to_flat(void *record, void *flat)
{
    const uint8_t *r = (const uint8_t *)record;
    uint8_t *f = (uint8_t *)flat;
    f[0x10] = r[0]; f[0x10 + 0x24F] = r[1];
    memcpy(f, r + 0x200, 4); memcpy(f + 4, r + 0x204, 4); memcpy(f + 8, r + 0x20C, 4); memcpy(f + 0x260, r + 0x214, 4);
}
static void t_sf_from_flat(void *record, const void *flat)
{
    uint8_t *r = (uint8_t *)record;
    const uint8_t *f = (const uint8_t *)flat;
    r[0] = f[0x10]; r[1] = f[0x10 + 0x24F];
    memcpy(r + 0x200, f, 4); memcpy(r + 0x204, f + 4, 4); memcpy(r + 0x20C, f + 8, 4); memcpy(r + 0x214, f + 0x260, 4);
}
static int t_sf_diff(uint8_t *g) { (void)g; t_sf_diff_calls++; return 0; }

static void self_test_selfplay(void)
{
    SfCfg c, keep = sf_cfg;
    RpMenuLaunchFn launch0 = rp_cpu_launch;
    RpAliveFn alive0 = rp_task_alive;
    RpFighterOfFn fo0 = rp_fighter_of;
    SfDiffFn diff0 = sf_diff_orig;
    SfToFlatFn tf0 = sf_to_flat;
    RpFromFlatFn ff0 = rp_from_flat;
    uint8_t *g0 = g_test_game, *fgame = t_rp_game, *menu, *cards[2] = {NULL, NULL}, *fighters[2] = {NULL, NULL}, think[0x380];
    char path[MAX_PATH], text[4096], line[220];
    FILE *f = NULL;
    int k, i, hooked0 = sf_hooked, overlay0 = rp_overlay, fno0 = fw_fight_no;
    size_t n;
    elog("selfplay self test");
    CHECK(sf_hooked && RVA(0x14016f5b0)[0] == 0xFF, "selfplay: difficulty hook installed");
    CHECK(sf_to_flat == (SfToFlatFn)RVA(0x140358a10), "selfplay: player_record_to_flat found (mirror fights)");

    /* settings */
    memset(&c, 0, sizeof c);
    c.fights = 10; c.record = 1; c.stall = 180;
    sf_parse("; comment\r\nfights = 25\r\nAI=9002 ; mine\r\n cpu_ai = 99\nspeed = FAST\nrecord=0\nstall = 5\nbogus = 7\nnoequals\nmirror = 1\n", &c);
    CHECK(c.fights == 25 && c.ai == 9002 && c.cpu_ai == 99 && c.speed == 0 && c.record == 0 && c.stall == 20 && c.mirror == 1,
          "selfplay: ini lines, comments, capitals; stall kept to at least 20 s");
    sf_parse("fights = 0\nspeed = 4\nai = -5\ncpu_ai = 123456\nstall = 99999", &c);
    CHECK(c.fights == 1 && c.speed == 4 && c.ai == 0 && c.cpu_ai == 0 && c.stall == 3600, "selfplay: values out of range are put right");

    /* scratch folder with an ini; a fake menu, game and fighters */
    GetTempPathA(MAX_PATH, sf_dir);
    strcat_s(sf_dir, MAX_PATH, "vgdd2_selfplay_selftest\\");
    CreateDirectoryA(sf_dir, NULL);
    sf_path(path, sizeof path, SF_CSV);
    DeleteFileA(path);
    sf_path(path, sizeof path, SF_INI);
    DeleteFileA(path);
    menu = (uint8_t *)calloc(1, 0x25720);
    t_sf_param = (uint8_t *)calloc(1, 0x678);
    for (k = 0; k < 2; k++) { cards[k] = (uint8_t *)calloc(60, 0xE8); fighters[k] = (uint8_t *)calloc(1, 0x9AA0); }
    if (!menu || !t_sf_param || !cards[0] || !cards[1] || !fighters[0] || !fighters[1]) { CHECK(0, "selfplay: scratch memory"); goto done; }
    sf_off("self test");
    CHECK(!sf_arm() && sf_state == SF_OFF, "selfplay: without the ini file F9 arms nothing");
    if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 2\nai = 9003\n", f); fclose(f); }
    CHECK(!sf_arm() && sf_state == SF_OFF, "selfplay: an AI number ending in 3 (the game's no-trigger handicap) is refused");
    if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 2\nai = 9002\nspeed = fast\nrecord = 0\n", f); fclose(f); }
    CHECK(sf_arm() && sf_state == SF_ARMED && sf_cfg.fights == 2 && sf_cfg.ai == 9002, "selfplay: armed from the ini");

    memset(fgame, 0, sizeof t_rp_game);     /* replay.c's fake game: t_rp_fighter_of reads its fighter handles */
    g_test_game = fgame;
    for (k = 0; k < 2; k++) {
        uint8_t *flat = fgame + 0x2D54 + k * RP_FLAT;
        *(int32_t *)(flat + 8) = k ? 3100 : 9002;
        *(uint32_t *)(flat + 0xC) = 1000u + (uint32_t)k;
        *(uint32_t *)(flat + 0x10 + 63 * 4) = (700u + (uint32_t)k) | 0x80000000u;
        *(int32_t *)(fighters[k] + 0x454) = 60;
        *(uint8_t **)(fighters[k] + 0x460) = cards[k];
        for (i = 0; i < 60; i++) *(uint16_t *)(cards[k] + (size_t)i * 0xE8 + 0x20) = (uint16_t)(i < 4 + k ? 12 : i < 10 ? 9 : 8);
    }
    t_rp_fighters[0] = fighters[0]; t_rp_fighters[1] = fighters[1];
    rp_fighter_of = t_rp_fighter_of;
    rp_cpu_launch = t_sf_cpu_launch;
    rp_task_alive = t_sf_dead;
    sf_diff_orig = t_sf_diff;
    rp_overlay = 1;

    /* launch: a plain CPU fight becomes AI against AI, kind 8 */
    t_sf_launches = 0;
    t_sf_cpu_launch(menu);
    CHECK(sf_state == SF_LAUNCHING && *(int32_t *)(t_sf_param + 0x204) == 1 && *(int32_t *)(t_sf_param + 0x20C) == 9002 &&
          *(int32_t *)(t_sf_param + 0x268 + 0x20C) == 3100 && *(int32_t *)(t_sf_param + 0x4D0) == 8 && t_sf_param[0x56C] == 0,
          "selfplay: launch: seat 0 an AI player on the ini's script, seat 1 keeps its own, kind 8, no clock");
    CHECK(sf_difficulty(fgame) == 2 && t_sf_diff_calls == 0, "selfplay: Difficulty reads 2 while the fight is set up");
    CHECK(sf_setup_begin(t_sf_param) == 1, "selfplay: the fight setup is recognised as ours");
    *(int32_t *)(fgame + 0x6A0) = 8;
    sf_setup_end(fgame, 1);
    CHECK(sf_state == SF_FIGHT && sf_no == 1 && sf_ai[0] == 9002 && sf_ai[1] == 3100 && sf_deck[0] == 700 && sf_deck[1] == 701 &&
          sf_seed[1] == 1001, "selfplay: fight 1 running: scripts, deck marks and seeds noted");
    CHECK(!sf_turbo_ok() && sf_loop_k() == RP_SEEK_SPEED, "selfplay: before the flow starts: 16 steps a frame, no time-budget stepping");
    sf_flow(fgame);
    CHECK(sf_turbo_ok() && sf_flowing && rp_fx_off, "selfplay: from the flow start: stepped fast, cut-ins / effects / voice off");
    memset(think, 0, sizeof think);
    *(int32_t *)(fgame + 0x33E0) = 3; *(uint16_t *)(fgame + 0x33D8) = 1; *(int32_t *)(fgame + 0x33DC) = 1;
    *(uint16_t *)(think + 0x280) = 1; sf_decision(think);
    *(uint16_t *)(think + 0x280) = 0; sf_decision(think); sf_decision(think);
    CHECK(sf_dec[0] == 2 && sf_dec[1] == 1 && sf_first == 1, "selfplay: decisions counted per seat, the first turn player noted");

    /* fight 1 ends: seat 1 lost; the result screen is skipped and the menu builds fight 2 */
    *(int32_t *)(fgame + 0x33DC) = 9; *(uint16_t *)(fgame + 0x33CE) = 3;
    fw_fight_no = 41;
    sf_fight_end(fgame, 2);
    CHECK(sf_state == SF_BETWEEN && rp_skip_result == 1 && sf_won[0] == 1 && !rp_fx_off && !sf_turbo_ok(),
          "selfplay: fight 1 over (seat 0 won): result screen skipped, effects back, waiting for the fight task to go");
    *(int32_t *)(menu + 0x118) = 11;
    sf_menu_frame(menu, 11, 0);
    CHECK(t_sf_launches == 2 && sf_state == SF_LAUNCHING && rp_skip_result == 0, "selfplay: the menu builds the next fight itself");
    CHECK(sf_setup_begin(t_sf_param) == 1, "selfplay: fight 2 set up");
    sf_setup_end(fgame, 1);
    sf_flow(fgame);
    InterlockedExchange(&sf_speed_req, 1);
    CHECK(sf_loop_k() == 1 && sf_cfg.speed == 1 && !rp_fx_off && !sf_turbo_ok(), "selfplay: F: fast -> 1x (effects on again)");
    InterlockedExchange(&sf_speed_req, 1);
    CHECK(sf_loop_k() == 4 && sf_cfg.speed == 4, "selfplay: F: 1x -> 4x");
    InterlockedExchange(&sf_speed_req, 1);
    CHECK(sf_loop_k() == RP_SEEK_SPEED && sf_cfg.speed == 0 && rp_fx_off && sf_turbo_ok(), "selfplay: F: 4x -> fast");

    /* the last fight: a draw by the turn limit; its result screen shows; back on the menu the batch is over */
    *(int32_t *)(fgame + 0x33DC) = SF_TURN_LIMIT + 1;
    sf_loop_k();
    CHECK(fighters[0][0x99E0] == 1 && fighters[1][0x99E0] == 1 && *(uint16_t *)(fgame + 0x33CE) == 15 && strcmp(sf_note, "turn limit") == 0,
          "selfplay: past the turn limit the fight ends as a draw");
    fw_fight_no = 42;
    sf_fight_end(fgame, 0);
    CHECK(sf_state == SF_LAST && rp_skip_result == 0 && sf_won[0] == 1 && sf_won[2] == 0, "selfplay: last fight: result screen kept, a cut-short fight is not counted");
    sf_text(line, sizeof line);
    CHECK(strstr(line, "AUTO FIGHT done: your deck 1 - 0 CPU deck") != NULL && sf_visible(), "selfplay: the line at the top says how it went");
    CHECK(sf_difficulty(fgame) == 0 && t_sf_diff_calls == 1, "selfplay: afterwards Difficulty is the game's own again");
    sf_menu_frame(menu, 0, 0);
    CHECK(sf_state == SF_OFF && !sf_visible(), "selfplay: back on the CPU FIGHT screen: off");

    /* the result file */
    sf_path(path, sizeof path, SF_CSV);
    text[0] = 0;
    if (fopen_s(&f, path, "rb") == 0 && f) { n = fread(text, 1, sizeof text - 1, f); text[n] = 0; fclose(f); }
    CHECK(strncmp(text, "date,time,batch,fight,of,game_fight,ai0,ai1,deck0,deck1,first,winner,", 69) == 0 &&
          strstr(text, ",1,2,41,9002,3100,700,701,1,0,3,9,4,5,6,5,50,50,2,1,") != NULL &&
          strstr(text, ",2,2,42,9002,3100,700,701,-1,-1,15,121,") != NULL && strstr(text, ",turn limit,,1000,1001,0\r\n") != NULL,
          "selfplay: result file: a heading, then one line per fight (winner, reason, turns, damage, hand, deck, decisions)");

    /* a stop, another fight in between, a fight that is not a CPU fight */
    sf_arm();
    t_sf_cpu_launch(menu);
    sf_setup_begin(t_sf_param);
    sf_setup_end(fgame, 1);
    sf_flow(fgame);
    fighters[0][0x99E0] = fighters[1][0x99E0] = 0;
    CHECK(sf_on_key(VK_F9, 0) == 1 && sf_stop == 1, "selfplay: F9 during a batch asks for a stop");
    sf_loop_k();
    CHECK(fighters[0][0x99E0] == 1 && strcmp(sf_note, "stopped") == 0, "selfplay: the running fight ends as a draw");
    sf_fight_end(fgame, 0);
    CHECK(sf_state == SF_LAST && sf_won[2] == 0, "selfplay: a stopped batch ends with that fight (not counted)");
    sf_menu_frame(menu, 0, 0);
    sf_arm();
    *(int32_t *)(t_sf_param + 0x4D0) = 0;
    CHECK(sf_setup_begin(t_sf_param) == 0 && sf_state == SF_OFF, "selfplay: armed, but another fight was set up: off");
    /* mirror: seat 0 gets a copy of the CPU deck, and stays seat 0 */
    sf_path(path, sizeof path, SF_INI);
    if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 1\nai = 9001\nmirror = 1\nrecord = 0\n", f); fclose(f); }
    sf_to_flat = t_sf_to_flat;
    rp_from_flat = t_sf_from_flat;
    sf_arm();
    memset(t_sf_param, 0, 0x678);
    t_sf_param[0] = 0x11; t_sf_param[1] = 0x12;                     /* my deck */
    *(int32_t *)(t_sf_param + 0x214) = 7;                           /* my character */
    t_sf_param[0x268] = 0xAB; t_sf_param[0x268 + 1] = 0xCD;         /* the CPU deck */
    *(int32_t *)(t_sf_param + 0x268 + 0x200) = 1;
    *(int32_t *)(t_sf_param + 0x268 + 0x204) = 1;
    *(int32_t *)(t_sf_param + 0x268 + 0x20C) = 3100;
    *(int32_t *)(t_sf_param + 0x268 + 0x214) = 31;
    sf_swap_setup(menu, t_sf_param);
    CHECK(sf_state == SF_LAUNCHING && t_sf_param[0] == 0xAB && t_sf_param[1] == 0xCD && *(int32_t *)(t_sf_param + 0x200) == 0 &&
          *(int32_t *)(t_sf_param + 0x204) == 1 && *(int32_t *)(t_sf_param + 0x20C) == 9001 && *(int32_t *)(t_sf_param + 0x214) == 7 &&
          t_sf_param[0x268] == 0xAB && *(int32_t *)(t_sf_param + 0x268 + 0x20C) == 3100,
          "selfplay: mirror: seat 0 plays a copy of the CPU deck (its side, character and AI script stay its own)");
    sf_text(line, sizeof line);
    sf_off("self test");
    sf_arm();
    sf_text(line, sizeof line);
    CHECK(strstr(line, "the CPU deck on AI 9001 against its own AI") != NULL, "selfplay: mirror: the armed line says so");
    sf_off("self test");
    sf_to_flat = NULL;
    sf_arm();
    CHECK(sf_state == SF_ARMED && sf_cfg.mirror == 0, "selfplay: mirror asked for but not available: armed without it");
    sf_off("self test");
    sf_arm();
    memset(t_sf_param, 0, 0x678);
    *(int32_t *)(t_sf_param + 0x4D0) = 2;
    sf_swap_setup(menu, t_sf_param);
    CHECK(sf_state == SF_ARMED && *(int32_t *)(t_sf_param + 0x204) == 0 && *(int32_t *)(t_sf_param + 0x4D0) == 2,
          "selfplay: a fight that is not a plain CPU fight is left alone");
    sf_off("self test");

    /* v10.6.93: my deck on both seats, the trial flag, the program run between fights */
    {
        SfSpawnFn spawn0 = sf_spawn;
        sf_parse("mirror = 2\ntrial = 1\nevery = 2\nafter = python -E \"D:\\a b\\learn.py\" auto  \nfights = 3\n", &c);
        CHECK(c.mirror == 2 && c.trial == 1 && c.every == 2 && strcmp(c.after, "python -E \"D:\\a b\\learn.py\" auto") == 0 && c.fights == 3,
              "selfplay: ini: mirror = 2, trial, every, after (the whole command line)");
        sf_path(path, sizeof path, SF_INI);
        if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 3\nai = 9001\nmirror = 2\ntrial = 1\nrecord = 0\nevery = 2\nafter = learner now\n", f); fclose(f); }
        sf_to_flat = t_sf_to_flat;
        rp_from_flat = t_sf_from_flat;
        sf_spawn = t_sf_spawn;
        t_sf_spawned = 0;
        sf_arm();
        memset(t_sf_param, 0, 0x678);
        t_sf_param[0] = 0x11; t_sf_param[1] = 0x12;                     /* my deck */
        t_sf_param[0x268] = 0xAB; t_sf_param[0x268 + 1] = 0xCD;         /* the CPU deck */
        *(int32_t *)(t_sf_param + 0x268 + 0x200) = 1;
        *(int32_t *)(t_sf_param + 0x268 + 0x204) = 1;
        *(int32_t *)(t_sf_param + 0x268 + 0x20C) = 3100;
        sf_swap_setup(menu, t_sf_param);
        CHECK(sf_state == SF_LAUNCHING && t_sf_param[0] == 0x11 && t_sf_param[0x268] == 0x11 && t_sf_param[0x268 + 1] == 0x12 &&
              *(int32_t *)(t_sf_param + 0x20C) == 9001 && *(int32_t *)(t_sf_param + 0x268 + 0x20C) == 9001 &&
              *(int32_t *)(t_sf_param + 0x268 + 0x200) == 1 && *(int32_t *)(t_sf_param + 0x268 + 0x204) == 1,
              "selfplay: mirror = 2: the CPU's seat plays a copy of my deck, on my AI script (its own does not know the deck)");
        CHECK(sf_trial() == 1, "selfplay: trial: the scripts are told they may try things");
        sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
        sf_fight_end(fgame, 2);
        CHECK(t_sf_spawned == 0, "selfplay: after fight 1 of `every = 2` nothing is run");
        sf_menu_frame(menu, 11, 0);
        sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
        sf_fight_end(fgame, 2);
        CHECK(t_sf_spawned == 1 && strcmp(t_sf_spawn_cmd, "learner now") == 0, "selfplay: after fight 2 the `after` program is run");
        sf_menu_frame(menu, 11, 0);
        sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
        sf_fight_end(fgame, 1);
        CHECK(t_sf_spawned == 2 && sf_state == SF_LAST, "selfplay: ... and once more when the batch ends");
        sf_menu_frame(menu, 0, 0);
        CHECK(sf_trial() == 0, "selfplay: no trial outside a self-play fight");
        sf_spawn = spawn0;
        sf_off("self test");
    }

    /* a tour: the ini names recipes, the menu's CPU list says where they are; F9 starts it without a pick */
    {
        uint8_t *list = (uint8_t *)calloc(3, 0xA0);
        RpFadeFn fade0 = rp_fade_out;
        int launches0;
        if (list) {
            uint16_t *h;
            h = (uint16_t *)(list + 0 * 0xA0 + 0x10 + 0 * 0x24); h[0] = 32; h[14] = 100;      /* entry 0: recipes 32 / 33 */
            h = (uint16_t *)(list + 0 * 0xA0 + 0x10 + 1 * 0x24); h[0] = 33; h[14] = 103;      /* (33 on a handicapped script) */
            h = (uint16_t *)(list + 1 * 0xA0 + 0x10 + 3 * 0x24); h[0] = 114; h[14] = 3100;    /* entry 1, slot 3 */
            h = (uint16_t *)(list + 2 * 0xA0 + 0x10 + 2 * 0x24); h[0] = 292; h[14] = 9002;    /* entry 2: a fan script */
            memset(menu, 0, 0x25720);
            *(int32_t *)(menu + 0x24F24) = 3;
            *(uint8_t **)(menu + 0x24F30) = list;
            *(uint8_t *)(menu + 0x108) = 1; *(int32_t *)(menu + 0x128) = 5;
            *(int32_t *)(menu + 0x4CA0) = 2; *(int32_t *)(menu + 0x254BC) = 0;
            sf_to_flat = t_sf_to_flat;
            rp_from_flat = t_sf_from_flat;
            rp_fade_out = t_rp_fade;
            t_rp_fade_kind = -1;
            sf_parse("decks = 114, 32 999\nfights = 2\n", &c);
            CHECK(c.ndecks == 3 && c.decks[0] == 114 && c.decks[1] == 32 && c.decks[2] == 999 && !c.all, "selfplay: tour: the ini's deck list (spaces or commas)");
            sf_parse("decks = ALL\n", &c);
            CHECK(c.all == 1 && c.ndecks == 0, "selfplay: tour: decks = all");
            sf_path(path, sizeof path, SF_INI);
            if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 2\nai = 9001\nrecord = 0\ndecks = 114 32 999\n", f); fclose(f); }
            CHECK(sf_arm() && sf_state == SF_ARMED && sf_tour_req == 1 && sf_cfg.mirror == 1, "selfplay: tour: armed, both seats on the CPU deck");
            sf_menu_frame(menu, 0, 0);
            CHECK(sf_tour_req == 1 && *(int32_t *)(menu + 0x11C) == 0, "selfplay: tour: waits while a fight object is still there");
            g_test_game = NULL;
            sf_menu_frame(menu, 0, 0);
            g_test_game = fgame;
            CHECK(sf_tour_n == 2 && sf_total == 4 && *(int32_t *)(menu + 0x4CA0) == 1 && *(int32_t *)(menu + 0x254BC) == 3 && sf_recipe == 114 &&
                  *(int32_t *)(menu + 0x11C) == 8 && *(uint8_t *)(menu + 0x124) == 1 && t_rp_fade_kind == 1,
                  "selfplay: tour: 2 of the 3 recipes found, the first one chosen (entry 1, slot 3), the menu told to build a fight");
            launches0 = t_sf_launches;
            t_sf_cpu_launch(menu);
            CHECK(sf_state == SF_LAUNCHING && *(int32_t *)(t_sf_param + 0x20C) == 9001, "selfplay: tour: the built fight is taken over");
            sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
            *(int32_t *)(fgame + 0x33DC) = 8; fighters[0][0x99E0] = fighters[1][0x99E0] = 0;
            sf_fight_end(fgame, 2);
            sf_menu_frame(menu, 11, 0);
            CHECK(sf_no == 1 && sf_state == SF_LAUNCHING && *(int32_t *)(menu + 0x4CA0) == 1 && sf_recipe == 114, "selfplay: tour: the second fight is on the same deck");
            sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
            sf_fight_end(fgame, 1);
            sf_menu_frame(menu, 11, 0);
            CHECK(sf_no == 2 && *(int32_t *)(menu + 0x4CA0) == 0 && *(int32_t *)(menu + 0x254BC) == 0 && sf_recipe == 32 && t_sf_launches == launches0 + 3,
                  "selfplay: tour: after its fights the next deck (entry 0, slot 0)");
            sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
            sf_text(line, sizeof line);
            CHECK(strstr(line, "AUTO FIGHT 3 / 4   deck 2 of 2 (recipe 32)") != NULL, "selfplay: tour: the line at the top names the deck");
            sf_fight_end(fgame, 2);
            sf_menu_frame(menu, 11, 0);
            sf_setup_begin(t_sf_param); sf_setup_end(fgame, 1); sf_flow(fgame);
            sf_fight_end(fgame, 2);
            CHECK(sf_state == SF_LAST && sf_no == 4 && sf_won[0] == 3 && sf_won[1] == 1, "selfplay: tour: over after fights x decks");
            sf_path(path, sizeof path, SF_CSV);
            text[0] = 0;
            if (fopen_s(&f, path, "rb") == 0 && f) { n = fread(text, 1, sizeof text - 1, f); text[n] = 0; fclose(f); }
            CHECK(strstr(text, ",seed0,seed1,recipe\r\n") != NULL && strstr(text, ",1000,1001,114\r\n") != NULL && strstr(text, ",1000,1001,32\r\n") != NULL,
                  "selfplay: tour: the result lines carry the recipe");
            sf_menu_frame(menu, 0, 0);
            /* every deck of the list: not the handicapped script, not the fan one */
            sf_path(path, sizeof path, SF_INI);
            if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 1\ndecks = all\nrecord = 0\n", f); fclose(f); }
            sf_arm();
            g_test_game = NULL;
            sf_menu_frame(menu, 0, 0);
            g_test_game = fgame;
            CHECK(sf_tour_n == 2 && sf_tour[0].recipe == 32 && sf_tour[1].recipe == 114, "selfplay: tour: 'all' leaves out handicapped and fan scripts");
            sf_off("self test");
            /* none of the decks in the list: not started, a line says why */
            sf_path(path, sizeof path, SF_INI);
            if (fopen_s(&f, path, "wb") == 0 && f) { fputs("fights = 1\ndecks = 777\n", f); fclose(f); }
            sf_arm();
            *(int32_t *)(menu + 0x11C) = 0;
            rp_cpu_menu = menu; rp_cpu_tick = GetTickCount64();
            g_test_game = NULL;
            sf_menu_frame(menu, 0, 0);
            g_test_game = fgame;
            sf_text(line, sizeof line);
            CHECK(sf_state == SF_OFF && *(int32_t *)(menu + 0x11C) == 0 && sf_visible() && strstr(line, "none of the tour's decks") != NULL,
                  "selfplay: tour: no deck of the ini in this list: nothing starts, the line says why");
            rp_cpu_menu = NULL;
            sf_msg[0] = 0;
            /* an old result file (other columns) is put aside */
            sf_path(path, sizeof path, SF_CSV);
            if (fopen_s(&f, path, "wb") == 0 && f) { fputs("date,time,old\r\n1,2,3\r\n", f); fclose(f); }
            sf_batch = 777;
            sf_csv_write("x\r\n");
            text[0] = 0;
            if (fopen_s(&f, path, "rb") == 0 && f) { n = fread(text, 1, sizeof text - 1, f); text[n] = 0; fclose(f); }
            sf_path(path, sizeof path, "vgdd2_selfplay.before_777.csv");
            CHECK(strncmp(text, "date,time,batch,", 16) == 0 && strstr(text, ",recipe\r\nx\r\n") != NULL && GetFileAttributesA(path) != INVALID_FILE_ATTRIBUTES,
                  "selfplay: a result file with other columns is kept under another name, a new one begun");
            DeleteFileA(path);
        } else CHECK(0, "selfplay: scratch memory (tour)");
        rp_fade_out = fade0;
        free(list);
        sf_off("self test");
    }
done:
    sf_path(path, sizeof path, SF_CSV); DeleteFileA(path);
    sf_path(path, sizeof path, SF_INI); DeleteFileA(path);
    RemoveDirectoryA(sf_dir);
    sf_dir[0] = 0;
    sf_cfg = keep;
    rp_cpu_launch = launch0; rp_task_alive = alive0; rp_fighter_of = fo0; sf_diff_orig = diff0;
    sf_to_flat = tf0; rp_from_flat = ff0;
    sf_hooked = hooked0; rp_overlay = overlay0; fw_fight_no = fno0;
    rp_skip_result = 0; rp_fx_off = 0;
    t_rp_fighters[0] = t_rp_fighters[1] = NULL;
    g_test_game = g0;
    for (k = 0; k < 2; k++) { free(cards[k]); free(fighters[k]); }
    free(menu); free(t_sf_param);
    t_sf_param = NULL;
}
