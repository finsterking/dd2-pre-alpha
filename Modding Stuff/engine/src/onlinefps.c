/* ---- v10.6.48: online fights at 90 ticks, the network at 60 a second ---------------------------------------------------
 * #included from vgdd2_engine.c after fpsoption.c (uses replay.c's step counter and spectate.c's room update hook).
 *
 * Refresh Rate 90 / 120 runs the game logic at 90 / 120 ticks a second (fpsoption.c). Online it was held at 60
 * (v10.6.22, replay.c rp_online_ticks), because the game's network code counts logic ticks, not time:
 *   - hub_pump / socket_peer_update: keepalive and resend every 90, give up after 40 resends (netguard.c);
 *   - RoomFight / RoomNegotiator: owner table broadcast every 60, table handshake resends / gives up after 60 / 180;
 *   - fight::NetworkFight (the online fight's wrapper): 300 / 900-tick waits for the opponent's records;
 *   - fight::FightActSync (a sync point inside the fight): gives up after 2400 ticks (40 s) and ends the match
 *     (v10.6.139: the engine makes it 90 s, longer than netguard.c's ~60-69 s link timeouts, so a player who really
 *     dropped is found by the link first: the game then gives the loss to the side with the trouble, not a draw).
 * All but the last are updated by these tasks (vf28 = update, called once per logic step with `this` only):
 *   menu::RoomFight 0x140221580 (detoured by spectate.c), menu::FreeFight 0x14020b7f0, menu::RankFight 0x140213d50,
 *   menu::LocalFight 0x1401fb550, menu::DSkillFight 0x140207090, MatchMakeTask 0x14005e200, RoomTask 0x140064aa0,
 *   fight::NetworkFight 0x140359050.
 * Now an online fight (FightMgr present and online-connected 0x14016fe90) runs at the player's rate, at most 90
 * (OF_FIGHT_FPS); the room, lobby and matchmaking screens stay at 60. While it does, those tasks are updated on
 * 60 of every 90 logic steps (2 of 3; a step counter from replay.c's step hook 0x1403c87c1 decides once per step),
 * so every tick-counted network timer keeps real time, and FightActSync's limit (cmp imm32 at 0x1400f635e) is set
 * to 90 s worth of the current rate (v10.6.139; was 40 s). The fight itself only waits on decisions (lockstep on decisions, not frames)
 * and its turn timer is wall-clock (FightTimerUI uses QueryPerformanceCounter), so the opponent may run at another
 * rate: a faster side just waits for the slower side's next decision. Without every hook it stays at 60. */

#define OF_FIGHT_FPS   90.0f                    /* online fights run at most this many logic ticks a second */
#define OF_SYNC_SITE   0x1400f6358              /* FightActSync: cmp dword ptr [rdi+0x1b8], 0x960 */
#define OF_SYNC_TICKS  5400                     /* v10.6.139: 90 s at 60 ticks (the game's limit: 2400 = 40 s) */

typedef void (*OfTaskFn)(uint8_t *task);
static int of_hooked;                           /* every task throttle + the step counter: online fights may run at 90 */
static int of_sync_ok;                          /* FightActSync's limit can be set */
/* of_active (declared in vgdd2_engine.c, set by replay.c rp_online_ticks): an online fight runs above 60 now */
static uint32_t of_step_seen = 0xFFFFFFFFu;     /* rp_steps_done of the step decided last */
static int of_step_run = 1, of_acc;

/* 1 = the network tasks are updated on this logic step (decided once per step) */
static int of_net_step(void)
{
    uint8_t *app = rp_loop_app;
    int rate;
    /* rp_loop_k > 1: a live watch catching up / at 2x / 4x: spectate.c already updates the room on a frame's
       first step only (v10.6.57) */
    if (!of_active || !app || rp_loop_k > 1) return 1;
    rate = (int)(*(float *)(app + 0x16C) + 0.5f);
    if (rate <= 60) return 1;
    if (rp_steps_done != of_step_seen) {
        of_step_seen = rp_steps_done;
        of_acc += 60;
        of_step_run = of_acc >= rate;
        if (of_step_run) of_acc -= rate;
    }
    return of_step_run;
}

/* the logic rate while online (replay.c rp_online_ticks): `cfg` = the rate the player chose */
static float of_online_rate(float cfg)
{
    uint8_t *g;
    if (cfg <= 61.0f) return cfg;
    if (!of_hooked) return 60.0f;
    g = game();
    if (!g) return 60.0f;
    /* v10.6.57: a live Room Fight watch (spectate.c: a kind-8 fight fed by the stream, no hub of its own) runs at
       the fighters' rate too; the room stays at 60 updates a second like during one's own fight */
    if ((!rp_online || !rp_online(g)) && sp_watch != 2) return 60.0f;
    return cfg < OF_FIGHT_FPS ? cfg : OF_FIGHT_FPS;
}

/* FightActSync gives up after 90 s at any logic rate (v10.6.139; 40 s before) */
static void of_sync_limit(float rate)
{
    uint8_t *imm;
    int32_t want;
    DWORD old;
    if (!of_sync_ok) return;
    want = rate > 61.0f ? (int32_t)(OF_SYNC_TICKS * rate / 60.0f + 0.5f) : OF_SYNC_TICKS;
    imm = RVA(OF_SYNC_SITE) + 6;
    if (*(int32_t *)imm == want) return;
    if (!VirtualProtect(imm, 4, PAGE_EXECUTE_READWRITE, &old)) return;
    *(int32_t *)imm = want;
    VirtualProtect(imm, 4, old, &old);
    FlushInstructionCache(GetCurrentProcess(), imm, 4);
}

/* v10.6.49: ranked.c keeps the save's Rank Points right in every online menu (game thread, every frame) */
static void (*of_menu_pre)(void);
#define OF_TASK(id) \
    static OfTaskFn of_orig_##id; \
    static void of_hook_##id(uint8_t *task) { \
        if (of_menu_pre) GUARDED("online menu pre", of_menu_pre()); \
        if (of_net_step()) of_orig_##id(task); }
OF_TASK(free)
OF_TASK(local)

/* v10.6.52: ranked.c's HISTORY panel over the RANK FIGHT menu. That menu's update cannot simply be skipped like the
 * other ranked screens: its first part runs the network (hub_pump 0x1402b6140 on menu +0x1a0). While of_rank_hold
 * says so, only that pump runs; the menu's input and state machine wait. */
static int (*of_rank_hold)(uint8_t *menu);
static int of_rank_pump_ok;                 /* 0x140213db0: lea rcx, [rdi+0x1a0]; call hub_pump (checked at install) */
static OfTaskFn of_orig_rank;
static void of_hook_rank(uint8_t *task)
{
    int hold = 0;
    if (of_menu_pre) GUARDED("online menu pre", of_menu_pre());
    if (of_rank_hold && of_rank_pump_ok) GUARDED("ranked menu hold", hold = of_rank_hold(task));
    if (!of_net_step()) return;
    if (hold && *(uint8_t *)(task + 0x108)) ((OfTaskFn)RVA(0x1402B6140))(task + 0x1A0);
    else of_orig_rank(task);
}
OF_TASK(dskill)
OF_TASK(matchmake)
OF_TASK(roomtask)
OF_TASK(netfight)

static void install_online_fps(void)
{
    static const uint8_t free_b[16] = {0x48, 0x8B, 0xC4, 0x55, 0x57, 0x48, 0x8D, 0x68, 0xA1, 0x48, 0x81, 0xEC, 0x98, 0x00, 0x00, 0x00};
    static const uint8_t rank_b[15] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7C, 0x24, 0x20};
    static const uint8_t local_b[16] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56, 0x41, 0x57};
    static const uint8_t dskill_b[18] = {0x48, 0x8B, 0xC4, 0x57, 0x48, 0x81, 0xEC, 0x90, 0x00, 0x00, 0x00,
                                         0x80, 0xB9, 0x08, 0x01, 0x00, 0x00, 0x00};
    static const uint8_t mm_b[19] = {0x48, 0x89, 0x5C, 0x24, 0x20, 0x55, 0x56, 0x57, 0x41, 0x56, 0x41, 0x57,
                                     0x48, 0x81, 0xEC, 0x50, 0x04, 0x00, 0x00};
    static const uint8_t rt_b[19] = {0x40, 0x53, 0x57, 0x41, 0x56, 0x48, 0x83, 0xEC, 0x50, 0x33, 0xFF,
                                     0x4C, 0x89, 0xBC, 0x24, 0x88, 0x00, 0x00, 0x00};
    static const uint8_t nf_b[18] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57,
                                     0x48, 0x81, 0xEC, 0xB0, 0x00, 0x00, 0x00};
    static const uint8_t sync_b[16] = {0xFF, 0x87, 0xB8, 0x01, 0x00, 0x00,                 /* inc dword [rdi+0x1b8] */
                                       0x81, 0xBF, 0xB8, 0x01, 0x00, 0x00, 0x60, 0x09, 0x00, 0x00};   /* cmp ..., 0x960 */
    /* the vtables still point at these updates (slot 28, +0xe0) */
    static const struct { uint64_t vt, fn; } slots[] = {
        {0x1407c2728, 0x14020b7f0}, {0x1407c2478, 0x140213d50}, {0x1407bb960, 0x1401fb550}, {0x1407c2880, 0x140207090},
        {0x1406b0c48, 0x14005e200}, {0x1406b1618, 0x140064aa0}, {0x140831ab8, 0x140359050}};
    size_t i;
    for (i = 0; i < sizeof slots / sizeof slots[0]; i++)
        if (*(uint64_t *)(RVA(slots[i].vt) + 0xE0) != (uint64_t)RVA(slots[i].fn)) {
            elog("v10.6.48 online fights at 90: vtable %llx slot 28 is not %llx, NOT installed (online stays at 60)",
                 (unsigned long long)slots[i].vt, (unsigned long long)slots[i].fn);
            return;
        }
    {
        static const uint8_t pump_b[12] = {0x48, 0x8D, 0x8F, 0xA0, 0x01, 0x00, 0x00, 0xE8, 0x84, 0x23, 0x0A, 0x00};
        of_rank_pump_ok = memcmp(RVA(0x140213DB0), pump_b, sizeof pump_b) == 0;
    }
    if (memcmp(RVA(0x1400f6352), sync_b, sizeof sync_b) == 0) {
        of_sync_ok = 1;
        of_sync_limit(60.0f);
    }
    if (!rp_step_hooked || !sp_room_update_orig || !of_sync_ok) {
        elog("v10.6.48 online fights at 90: NOT installed (step hook %d, room update hook %d, sync limit %d): online stays at 60",
             rp_step_hooked, sp_room_update_orig != NULL, of_sync_ok);
        return;
    }
    of_orig_free = (OfTaskFn)hook("online FreeFight update", RVA(0x14020b7f0), free_b, sizeof free_b, (void *)of_hook_free);
    of_orig_rank = (OfTaskFn)hook("online RankFight update", RVA(0x140213d50), rank_b, sizeof rank_b, (void *)of_hook_rank);
    of_orig_local = (OfTaskFn)hook("online LocalFight update", RVA(0x1401fb550), local_b, sizeof local_b, (void *)of_hook_local);
    of_orig_dskill = (OfTaskFn)hook("online DSkillFight update", RVA(0x140207090), dskill_b, sizeof dskill_b, (void *)of_hook_dskill);
    of_orig_matchmake = (OfTaskFn)hook("online MatchMakeTask update", RVA(0x14005e200), mm_b, sizeof mm_b, (void *)of_hook_matchmake);
    of_orig_roomtask = (OfTaskFn)hook("online RoomTask update", RVA(0x140064aa0), rt_b, sizeof rt_b, (void *)of_hook_roomtask);
    of_orig_netfight = (OfTaskFn)hook("online NetworkFight update", RVA(0x140359050), nf_b, sizeof nf_b, (void *)of_hook_netfight);
    of_hooked = of_orig_free && of_orig_rank && of_orig_local && of_orig_dskill && of_orig_matchmake && of_orig_roomtask &&
                of_orig_netfight;
    elog("v10.6.48 online fights at up to %.0f ticks, network tasks at 60 a second (%s)", OF_FIGHT_FPS,
         of_hooked ? "ok" : "PARTLY: online stays at 60");
}

static int t_of_runs;
static void t_of_task(uint8_t *task) { (void)task; t_of_runs++; }
static uint8_t t_of_online(uint8_t *g) { (void)g; return 1; }

static void self_test_online_fps(void)
{
    uint8_t app[0x200], *saved_app = rp_loop_app;
    float *fps = (float *)(app + 0x16C);
    uint32_t steps0 = rp_steps_done;
    int active0 = of_active, i, n, k_saved;
    elog("v10.6.48 online fights at 90:");
    CHECK(of_hooked && of_sync_ok, "task throttles, step counter and sync limit installed");
    CHECK(RVA(0x14020b7f0)[0] == 0xFF && RVA(0x140213d50)[0] == 0xFF && RVA(0x1401fb550)[0] == 0xFF &&
          RVA(0x140207090)[0] == 0xFF && RVA(0x14005e200)[0] == 0xFF && RVA(0x140064aa0)[0] == 0xFF &&
          RVA(0x140359050)[0] == 0xFF, "7 task updates detoured (+ RoomFight by spectate.c)");
    of_sync_limit(90.0f);
    CHECK(*(int32_t *)(RVA(OF_SYNC_SITE) + 6) == 8100 && RVA(OF_SYNC_SITE)[0] == 0x81, "FightActSync limit 8100 at 90 ticks (90 s)");
    of_sync_limit(60.0f);
    CHECK(*(int32_t *)(RVA(OF_SYNC_SITE) + 6) == OF_SYNC_TICKS, "... 5400 at 60 (90 s; the game's was 2400 = 40 s)");
    memset(app, 0, sizeof app);
    rp_loop_app = app;
    /* the step throttle (one logic step a frame, as rp_loop_cb sets it every frame outside replay seeks) */
    k_saved = rp_loop_k; rp_loop_k = 1;
    of_active = 1; of_acc = 0; *fps = 90.0f;
    for (i = n = 0; i < 90; i++) { rp_steps_done++; n += of_net_step(); }
    CHECK(n == 60, "90 ticks: the network tasks run on 60 of 90 steps");
    rp_steps_done++;
    CHECK(of_net_step() == of_net_step(), "one decision per step (two tasks in a step agree)");
    *fps = 120.0f; of_acc = 0;
    for (i = n = 0; i < 120; i++) { rp_steps_done++; n += of_net_step(); }
    CHECK(n == 60, "120 ticks: 60 of 120");
    *fps = 60.0f;
    for (i = n = 0; i < 60; i++) { rp_steps_done++; n += of_net_step(); }
    CHECK(n == 60, "60 ticks: every step");
    of_active = 0; *fps = 90.0f;
    for (i = n = 0; i < 90; i++) { rp_steps_done++; n += of_net_step(); }
    CHECK(n == 90, "offline (no online fight): every step, even at 90");
    {   /* a detour skips the game's update on the skipped steps */
        OfTaskFn o = of_orig_free;
        of_orig_free = t_of_task; t_of_runs = 0; of_active = 1; of_acc = 0;
        for (i = 0; i < 9; i++) { rp_steps_done++; of_hook_free(app); }
        CHECK(t_of_runs == 6, "FreeFight update: 6 of 9 steps at 90");
        of_orig_free = o;
    }
    {   /* RoomFight goes through spectate.c's detour */
        SpObjFn ru = sp_room_update_orig;
        sp_room_update_orig = t_of_task; t_of_runs = 0; of_acc = 0;
        for (i = 0; i < 9; i++) { rp_steps_done++; sp_room_update_hook(app); }
        CHECK(t_of_runs == 6, "RoomFight update: 6 of 9 steps at 90");
        sp_room_update_orig = ru;
    }
    {   /* v10.6.57: a watch catching up (several steps a frame): spectate.c's first-step rule alone */
        int k0 = rp_loop_k;
        rp_loop_k = 16;
        for (i = n = 0; i < 9; i++) { rp_steps_done++; n += of_net_step(); }
        CHECK(n == 9, "v10.6.57: catch-up / 2x / 4x (k > 1): no extra skips, spectate.c's first-step rule applies");
        rp_loop_k = k0;
    }
    of_active = active0; rp_steps_done = steps0; rp_loop_app = saved_app; rp_loop_k = k_saved;
    /* the online rate */
    {
        RpGameBoolFn on0 = rp_online;
        uint8_t *g0 = g_test_game, fake_g[16];
        uint8_t **pcl = (uint8_t **)RVA(0x140bfd240), *cl0 = *pcl, fake_cl[16];
        float held0 = rp_fps_saved, want0 = g_logic_want;
        g_logic_want = 0.0f;
        g_test_game = NULL;
        CHECK(of_online_rate(90.0f) == 60.0f && of_online_rate(60.0f) == 60.0f, "no fight: online menus at 60");
        rp_online = t_of_online; g_test_game = fake_g;
        CHECK(of_online_rate(90.0f) == 90.0f && of_online_rate(120.0f) == 90.0f && of_online_rate(60.0f) == 60.0f,
              "online fight: 90 for 90 / 120, 60 stays 60");
        memset(app, 0, sizeof app);
        rp_fps_saved = 0.0f; *pcl = fake_cl; g_test_game = NULL; *fps = 90.0f; of_active = 0;
        rp_online_ticks(app);
        CHECK(*fps == 60.0f && rp_fps_saved == 90.0f && !of_active, "room / lobby: held at 60");
        g_test_game = fake_g;
        rp_online_ticks(app);
        CHECK(*fps == 90.0f && rp_fps_saved == 90.0f && of_active, "online fight starts: 90, network throttled");
        CHECK(*(int32_t *)(RVA(OF_SYNC_SITE) + 6) == 8100, "... FightActSync limit 8100 ticks (90 s at 90)");
        g_test_game = NULL;
        rp_online_ticks(app);
        CHECK(*fps == 60.0f && !of_active && *(int32_t *)(RVA(OF_SYNC_SITE) + 6) == OF_SYNC_TICKS,
              "fight over, back in the room: 60, limit 5400");
        rp_fps_saved = 120.0f; g_test_game = fake_g;
        rp_online_ticks(app);
        CHECK(*fps == 90.0f && rp_fps_saved == 120.0f, "Refresh Rate 120: online fights at 90");
        rp_fps_saved = 60.0f;
        rp_online_ticks(app);
        CHECK(*fps == 60.0f && !of_active, "Refresh Rate changed to 60 mid-fight: 60 at once");
        rp_fps_saved = 90.0f;
        rp_online_ticks(app);
        *pcl = NULL;
        rp_online_ticks(app);
        CHECK(*fps == 90.0f && of_active, "online fight connected without the room client: still 90 (Free / Ranked)");
        rp_online = (RpGameBoolFn)t_rp_online;
        rp_online_ticks(app);
        CHECK(*fps == 90.0f && rp_fps_saved == 0.0f && !of_active, "offline again: the chosen 90");
        {   /* v10.6.57: watching a Room Fight live (kind-8 fight, no hub of its own) */
            int w0 = sp_watch;
            *pcl = fake_cl; g_test_game = NULL; sp_watch = 0;
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && !of_active, "v10.6.57: in a room, nobody watched: 60");
            sp_watch = 1; g_test_game = fake_g;
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && !of_active, "v10.6.57: WATCH pressed, screen fading out: still 60");
            sp_watch = 2;
            rp_online_ticks(app);
            CHECK(*fps == 90.0f && of_active, "v10.6.57: watching live: 90 like the fighters, room at 60 a second");
            rp_fps_saved = 60.0f;
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && !of_active, "v10.6.57: a spectator on Refresh Rate 60 watches at 60");
            rp_fps_saved = 90.0f; sp_watch = 0; g_test_game = NULL;
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && !of_active, "v10.6.57: watch over, back in the room: 60");
            *pcl = NULL;
            rp_online_ticks(app);
            sp_watch = w0;
        }
        rp_online = on0; g_test_game = g0; *pcl = cl0; rp_fps_saved = held0; of_active = active0; g_logic_want = want0;
        of_sync_limit(60.0f);
    }
}
