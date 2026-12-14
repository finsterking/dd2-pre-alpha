/* ---- Room list keeps itself up to date (roomlist.c, #included by vgdd2_engine.c) -------------------------------
 *
 * Report (user, 2026-11-03): "Sometimes a public room doesn't show up and you need its ID to search for it."
 * How the Room list works (menu::RoomList, update vf28 0x140228510; states +0x118: 1 search, 2 browse, 3 ID input,
 * 4 join, 5 leave): entering the list, the Refresh button (0x162) and the ID search (0x163) all start the SAME
 * fresh Steam lobby search (RoomTask state 3, 0x140064bb9: gamemode == 4, app_version == the lobby tag,
 * dbg_matching == "RELEASE", aging_matching == "false", worldwide since lobbypatch.py). The rows are then filtered
 * locally (0x140228e20): with an ID typed, the room whose short_roomid matches (public or private); without one,
 * every room whose room_open is exactly "true". Nothing else differs, and the list is never refreshed on its own.
 * A host's lobby only becomes searchable once its room screen is up (LobbyCreated 0x140063b10 makes it unjoinable,
 * the room screen 0x1402234eb makes it joinable again; Steam leaves unjoinable and full lobbies out of searches),
 * and Steam takes a few seconds to list it. So a list opened a little too early stays empty, and the ID search
 * "works" because it is simply a newer search. Steam searches also fail now and then (timeouts), and other
 * developers report search results with lobby keys missing; a missing room_open hid the room.
 * Fix (joiner side only; hosts need nothing):
 *  1. While the list is idle (browsing, no ID typed), the engine runs the same Steam search itself every
 *     RL_PERIOD_MS. When Steam lists other rooms than the list shows (one appeared or went away), the list is
 *     refreshed the way the Refresh button does it (state 1). A change in member counts only refreshes at most
 *     every RL_MEMBERS_MS (a refresh puts the cursor back at the top). Two refreshes in a row that did not bring
 *     the game's own search in line with the engine's -> checks slow down to RL_SLOW_MS (no refresh loop).
 *  2. A room whose search result has no room_open key is shown (only an explicit "false" = private hides it).
 *  3. Every list the game gets is logged ("room list: ..." in vgdd2_engine.log: short ID, open / private,
 *     members), so tester reports can be checked.
 * The engine's search never runs while the game's own search is pending (Steam keeps one search at a time and the
 * newest wins): only in state 2 after the game's result; leaving state 2 drops the engine's search. Steam's flat API
 * is looked up in steam_api64.dll at run time; the call is polled with ISteamUtils (no callback objects). */
#define RL_PERIOD_MS     6000u      /* next engine search this long after the last one ended */
#define RL_SLOW_MS      30000u      /* after 2 refreshes that did not match */
#define RL_MEMBERS_MS   20000u      /* member-count-only changes refresh at most this often */
#define RL_TIMEOUT_MS   25000u      /* Steam answers a search within 20 s */
#define RL_IDLE_FRAMES     30       /* browsing at least this many frames */
#define RL_MAX             64       /* rooms compared (Steam returns 50 by default) */

#define RL_STATE       0x118        /* menu::RoomList fields */
#define RL_NEXT        0x11c
#define RL_CHANGE      0x124
#define RL_FRAMES      0x128
#define RL_ID_TEXT     0x8458       /* char* of the typed room ID (string object +0x8450) */
#define RL_TASK_LIST   0x228        /* RoomTask: first node of its lobby list; node +8 next, +0x10 lobby id, +0xa0 open */
#define RL_NODE_OPEN   0xa0

#define RL_TAG_AT      0x1406b1498  /* the room search's app_version value (lobbypatch.py writes the fan tag) */
#define RL_SEARCH_SITE 0x140064cbd  /* RequestLobbyList call of the room search; lobbypatch: call 0x1406929d2 */
#define RL_LOBBY_LIST_ID 510        /* LobbyMatchList_t {uint32 m_nLobbiesMatching} */

typedef struct { uint64_t lobby; int32_t members; } RlRoom;
typedef struct { int n; RlRoom r[RL_MAX]; } RlSet;

typedef struct {
    void *(*mm)(void);
    void *(*utils)(void);
    void (*str_filter)(void *mm, const char *key, const char *value, int cmp);
    void (*num_filter)(void *mm, const char *key, int value, int cmp);
    void (*dist_filter)(void *mm, int distance);
    uint64_t (*request)(void *mm);
    uint64_t (*by_index)(void *mm, int i);
    const char *(*data)(void *mm, uint64_t lobby, const char *key);
    int (*members)(void *mm, uint64_t lobby);
    int (*limit)(void *mm, uint64_t lobby);
    uint8_t (*done)(void *u, uint64_t call, uint8_t *failed);
    uint8_t (*result)(void *u, uint64_t call, void *out, int n, int id, uint8_t *failed);
} RlSteam;

typedef uint64_t (*RlUpdateFn)(uint8_t *list);
typedef uint64_t (*RlListFn)(uint8_t *task, uint32_t *res, uint64_t failure);

static RlSteam g_rl_steam;
static int g_rl_steam_tried, g_rl_steam_ok;
static RlUpdateFn g_rl_update_orig;
static RlListFn g_rl_list_orig;
static char g_rl_tag[16];
static int g_rl_worldwide;
static RlSet g_rl_game;                 /* what the game's last search found (the list shows these) */
static RlSet g_rl_trigger;              /* the engine's search that made the last auto refresh */
static int g_rl_auto;                   /* an auto refresh is waiting for the game's result */
static int g_rl_misses;                 /* auto refreshes in a row whose game result differed */
static uint8_t *g_rl_screen;            /* the RoomList being watched */
static uint64_t g_rl_call;              /* the engine's pending search, 0 = none */
static ULONGLONG g_rl_call_at, g_rl_next_at, g_rl_last_refresh;
static int g_rl_test;
static ULONGLONG g_rl_test_now;

static ULONGLONG rl_now(void) { return g_rl_test ? g_rl_test_now : GetTickCount64(); }

static int rl_steam(void)
{
    HMODULE m;
    if (g_rl_test || g_rl_steam_tried) return g_rl_steam_ok;
    g_rl_steam_tried = 1;
    m = GetModuleHandleA("steam_api64.dll");
    if (!m) { elog("room list: steam_api64.dll not loaded: no background checks"); return 0; }
#define RL_PROC(field, name) *(FARPROC *)&g_rl_steam.field = GetProcAddress(m, name)
    RL_PROC(mm, "SteamAPI_SteamMatchmaking_v009");
    RL_PROC(utils, "SteamAPI_SteamUtils_v010");
    RL_PROC(str_filter, "SteamAPI_ISteamMatchmaking_AddRequestLobbyListStringFilter");
    RL_PROC(num_filter, "SteamAPI_ISteamMatchmaking_AddRequestLobbyListNumericalFilter");
    RL_PROC(dist_filter, "SteamAPI_ISteamMatchmaking_AddRequestLobbyListDistanceFilter");
    RL_PROC(request, "SteamAPI_ISteamMatchmaking_RequestLobbyList");
    RL_PROC(by_index, "SteamAPI_ISteamMatchmaking_GetLobbyByIndex");
    RL_PROC(data, "SteamAPI_ISteamMatchmaking_GetLobbyData");
    RL_PROC(members, "SteamAPI_ISteamMatchmaking_GetNumLobbyMembers");
    RL_PROC(limit, "SteamAPI_ISteamMatchmaking_GetLobbyMemberLimit");
    RL_PROC(done, "SteamAPI_ISteamUtils_IsAPICallCompleted");
    RL_PROC(result, "SteamAPI_ISteamUtils_GetAPICallResult");
#undef RL_PROC
    g_rl_steam_ok = g_rl_steam.mm && g_rl_steam.utils && g_rl_steam.str_filter && g_rl_steam.num_filter &&
                    g_rl_steam.dist_filter && g_rl_steam.request && g_rl_steam.by_index && g_rl_steam.data &&
                    g_rl_steam.members && g_rl_steam.limit && g_rl_steam.done && g_rl_steam.result;
    elog("room list: Steam search functions %s", g_rl_steam_ok ? "found" : "MISSING (no background checks)");
    return g_rl_steam_ok;
}

/* a room the list shows: room_open "true", or no room_open at all (v1 fix 2); "false" = private */
static int rl_visible(const char *open)
{
    return !open || !*open || strcmp(open, "true") == 0;
}

/* the visible rooms of Steam's current search result (count = m_nLobbiesMatching), sorted by lobby id */
static void rl_read_set(RlSet *s, uint32_t count)
{
    void *mm = g_rl_steam.mm();
    uint32_t i;
    s->n = 0;
    if (!mm) return;
    for (i = 0; i < count && s->n < RL_MAX; i++) {
        uint64_t lobby = g_rl_steam.by_index(mm, (int)i);
        int j;
        if (!lobby || !rl_visible(g_rl_steam.data(mm, lobby, "room_open"))) continue;
        for (j = s->n; j > 0 && s->r[j - 1].lobby > lobby; j--) s->r[j] = s->r[j - 1];
        s->r[j].lobby = lobby;
        s->r[j].members = g_rl_steam.members(mm, lobby);
        s->n++;
    }
}

/* 0 same, 1 other rooms, 2 same rooms but other member counts */
static int rl_compare(const RlSet *a, const RlSet *b)
{
    int i, members = 0;
    if (a->n != b->n) return 1;
    for (i = 0; i < a->n; i++) {
        if (a->r[i].lobby != b->r[i].lobby) return 1;
        if (a->r[i].members != b->r[i].members) members = 1;
    }
    return members ? 2 : 0;
}

/* one log line per list the game gets: "9942PS 2/4", private rooms marked */
static void rl_log_list(uint32_t count, int shown)
{
    char line[600];
    size_t at = 0;
    void *mm = g_rl_steam.mm();
    uint32_t i;
    if (!mm) return;
    line[0] = 0;
    for (i = 0; i < count && i < 12 && at < sizeof line - 64; i++) {
        uint64_t lobby = g_rl_steam.by_index(mm, (int)i);
        const char *id = g_rl_steam.data(mm, lobby, "short_roomid");
        const char *open = g_rl_steam.data(mm, lobby, "room_open");
        int n = _snprintf_s(line + at, sizeof line - at, _TRUNCATE, "%s%.12s %d/%d%s", i ? ", " : "",
                            id && *id ? id : "?", g_rl_steam.members(mm, lobby), g_rl_steam.limit(mm, lobby),
                            !open || !*open ? " (no room_open: shown)" : rl_visible(open) ? "" : " private");
        if (n < 0) break;
        at += (size_t)n;
    }
    elog("room list: Steam found %u room(s), %d shown%s%s", count, shown, count ? ": " : "", line);
}

/* after the game read its search result (room_list_read_lobby_data 0x140063de0, Steam's list is still its own) */
static void rl_after_list(uint8_t *task, const uint32_t *res)
{
    void *mm;
    uint32_t count = res ? *res : 0;
    uint8_t *node;
    int guard = 0;
    if (!rl_steam() || !(mm = g_rl_steam.mm())) return;
    /* fix 2: no room_open in the result -> shown */
    for (node = *(uint8_t **)(task + RL_TASK_LIST); node && guard < 512; node = *(uint8_t **)(node + 8), guard++) {
        if (!node[RL_NODE_OPEN]) {
            const char *open = g_rl_steam.data(mm, *(uint64_t *)(node + 0x10), "room_open");
            if (!open || !*open) node[RL_NODE_OPEN] = 1;
        }
    }
    rl_read_set(&g_rl_game, count);
    rl_log_list(count, g_rl_game.n);
    if (g_rl_auto) {
        g_rl_auto = 0;
        if (rl_compare(&g_rl_game, &g_rl_trigger) == 1) {
            g_rl_misses++;
            elog("room list: the game's own search still differs from the engine's (%d in a row)", g_rl_misses);
        }
        else g_rl_misses = 0;
    }
    g_rl_next_at = rl_now() + (g_rl_misses >= 2 ? RL_SLOW_MS : RL_PERIOD_MS);
}

static uint64_t rl_start_search(void)
{
    void *mm = g_rl_steam.mm();
    if (!mm || !g_rl_tag[0]) return 0;
    /* the room search's filters (0x140064bb9), in its order; 0 = k_ELobbyComparisonEqual */
    g_rl_steam.num_filter(mm, "gamemode", 4, 0);
    g_rl_steam.str_filter(mm, "app_version", g_rl_tag, 0);
    g_rl_steam.str_filter(mm, "dbg_matching", "RELEASE", 0);
    g_rl_steam.str_filter(mm, "aging_matching", "false", 0);
    if (g_rl_worldwide) g_rl_steam.dist_filter(mm, 3);     /* k_ELobbyDistanceFilterWorldwide, as lobbypatch.py */
    return g_rl_steam.request(mm);
}

/* once a frame, before the list's own update */
static void rl_tick(uint8_t *list)
{
    ULONGLONG now = rl_now();
    const char *id = *(const char **)(list + RL_ID_TEXT);
    uint8_t failed = 0, got;
    uint32_t count = 0;
    RlSet now_set;
    int diff;
    if (list != g_rl_screen) { g_rl_screen = list; g_rl_call = 0; g_rl_misses = 0; g_rl_next_at = now + RL_PERIOD_MS; }
    if (*(int32_t *)(list + RL_STATE) != 2 || list[RL_CHANGE] || *(int32_t *)(list + RL_FRAMES) < RL_IDLE_FRAMES ||
        (id && *id) || !rl_steam()) {
        g_rl_call = 0;                         /* the game searches, joins or shows an ID search: drop ours */
        if (g_rl_next_at < now + 1000) g_rl_next_at = now + 1000;
        return;
    }
    if (!g_rl_call) {
        if (now < g_rl_next_at) return;
        g_rl_call = rl_start_search();
        g_rl_call_at = now;
        if (!g_rl_call) g_rl_next_at = now + RL_PERIOD_MS;
        return;
    }
    if (!g_rl_steam.done(g_rl_steam.utils(), g_rl_call, &failed)) {
        if (now - g_rl_call_at > RL_TIMEOUT_MS) { g_rl_call = 0; g_rl_next_at = now + RL_PERIOD_MS; }
        return;
    }
    failed = 0;
    got = g_rl_steam.result(g_rl_steam.utils(), g_rl_call, &count, sizeof count, RL_LOBBY_LIST_ID, &failed);
    g_rl_call = 0;
    g_rl_next_at = now + (g_rl_misses >= 2 ? RL_SLOW_MS : RL_PERIOD_MS);
    if (!got || failed) return;
    rl_read_set(&now_set, count);
    diff = rl_compare(&g_rl_game, &now_set);
    if (diff == 1 || (diff == 2 && now - g_rl_last_refresh >= RL_MEMBERS_MS)) {
        elog("room list: Steam now has %d open room(s), the list shows %d%s: refreshing it", now_set.n, g_rl_game.n,
             diff == 2 ? " (member counts changed)" : "");
        g_rl_trigger = now_set;
        g_rl_auto = 1;
        g_rl_last_refresh = now;
        *(int32_t *)(list + RL_NEXT) = 1;      /* what the Refresh button does (0x140229e44), the ID kept empty */
        list[RL_CHANGE] = 1;
    }
}

static uint64_t rl_update_hook(uint8_t *list)
{
    GUARDED("room list refresh", rl_tick(list));
    return g_rl_update_orig(list);
}

static uint64_t rl_list_hook(uint8_t *task, uint32_t *res, uint64_t failure)
{
    uint64_t r = g_rl_list_orig(task, res, failure);
    GUARDED("room list result", rl_after_list(task, res));
    return r;
}

/* the exe's room search tag and whether its search is worldwide (lobbypatch.py) */
static void rl_read_exe(void)
{
    const uint8_t *t = RVA(RL_TAG_AT), *s = RVA(RL_SEARCH_SITE);
    int i;
    for (i = 0; i < (int)sizeof g_rl_tag - 1 && t[i] >= 0x21 && t[i] < 0x7F; i++) g_rl_tag[i] = (char)t[i];
    g_rl_tag[i] = 0;
    if (t[i] != 0) g_rl_tag[0] = 0;            /* not a plain tag: no background search */
    g_rl_worldwide = s[0] == 0xE8 && s + 5 + *(const int32_t *)(s + 1) == RVA(0x1406929d2) &&
                     memcmp(RVA(0x1406929d2), "\x48\x8b\x08\x51", 4) == 0;
}

static void install_room_list(void)
{
    /* 0x140228510 menu::RoomList vf28: mov [rsp+0x10],rbx; mov [rsp+0x18],rsi; push rbp; push rdi; push r12 */
    static const uint8_t upd_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x55, 0x57, 0x41, 0x54};
    /* 0x140063de0 room_list_read_lobby_data: mov [rsp+0x18],rbx; mov [rsp+8],rcx; push rbp; push rsi; push rdi; push r12 */
    static const uint8_t list_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x4C, 0x24, 0x08, 0x55, 0x56, 0x57, 0x41, 0x54};
    rl_read_exe();
    g_rl_list_orig = (RlListFn)hook("room list result", RVA(0x140063de0), list_bytes, sizeof list_bytes, (void *)rl_list_hook);
    g_rl_update_orig = (RlUpdateFn)hook("room list refresh", RVA(0x140228510), upd_bytes, sizeof upd_bytes, (void *)rl_update_hook);
    elog("room list: background checks %s (tag \"%s\", %s search), rooms without room_open %s",
         g_rl_update_orig && g_rl_list_orig && g_rl_tag[0] ? "on" : "OFF", g_rl_tag,
         g_rl_worldwide ? "worldwide" : "default-distance", g_rl_list_orig ? "shown" : "hidden (hook missing)");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static uint64_t t_rl_lobby[6];
static const char *t_rl_open[6];
static int t_rl_mem[6], t_rl_count, t_rl_done, t_rl_requests, t_rl_dist, t_rl_filters;
static char t_rl_tag_seen[16];

static int t_rl_index(uint64_t lobby) { int i; for (i = 0; i < 6; i++) if (t_rl_lobby[i] == lobby) return i; return -1; }
static void *t_rl_iface(void) { return (void *)&t_rl_count; }
static void t_rl_str(void *mm, const char *k, const char *v, int c)
{
    (void)mm; (void)c; t_rl_filters++;
    if (strcmp(k, "app_version") == 0) strcpy_s(t_rl_tag_seen, sizeof t_rl_tag_seen, v);
}
static void t_rl_num(void *mm, const char *k, int v, int c) { (void)mm; (void)c; if (strcmp(k, "gamemode") == 0 && v == 4) t_rl_filters += 10; }
static void t_rl_distf(void *mm, int d) { (void)mm; t_rl_dist = d; }
static uint64_t t_rl_request(void *mm) { (void)mm; return 0x5000 + (uint64_t)++t_rl_requests; }
static uint64_t t_rl_by_index(void *mm, int i) { (void)mm; return i >= 0 && i < 6 ? t_rl_lobby[i] : 0; }
static const char *t_rl_data(void *mm, uint64_t lobby, const char *key)
{
    int i = t_rl_index(lobby);
    (void)mm;
    if (i < 0) return "";
    if (strcmp(key, "room_open") == 0) return t_rl_open[i];
    if (strcmp(key, "short_roomid") == 0) return "TEST01";
    return "";
}
static int t_rl_members(void *mm, uint64_t lobby) { int i = t_rl_index(lobby); (void)mm; return i < 0 ? 0 : t_rl_mem[i]; }
static int t_rl_limit(void *mm, uint64_t lobby) { (void)mm; (void)lobby; return 4; }
static uint8_t t_rl_isdone(void *u, uint64_t call, uint8_t *failed) { (void)u; (void)call; *failed = 0; return (uint8_t)t_rl_done; }
static uint8_t t_rl_result(void *u, uint64_t call, void *out, int n, int id, uint8_t *failed)
{
    (void)u; (void)call;
    if (n != 4 || id != RL_LOBBY_LIST_ID) return 0;
    *(uint32_t *)out = (uint32_t)t_rl_count; *failed = 0;
    return 1;
}

static void self_test_room_list(void)
{
    RlSteam saved = g_rl_steam;
    int ok_saved = g_rl_steam_ok, tried_saved = g_rl_steam_tried;
    RlSet a, b;
    uint8_t *list, *nodes;
    uint32_t res;
    elog("room list self test");
    CHECK(g_rl_update_orig && g_rl_list_orig && RVA(0x140228510)[0] == 0xFF && RVA(0x140228510)[1] == 0x25 &&
          RVA(0x140063de0)[0] == 0xFF && RVA(0x140063de0)[1] == 0x25, "room list: list update + search result hooked");
    CHECK(g_rl_tag[0] && (strcmp(g_rl_tag, "ver.1.7.2") == 0 || strncmp(g_rl_tag, "dd2fan.", 7) == 0 || strncmp(g_rl_tag, "dd2m.", 5) == 0),
          "room list: the room search tag is read from the exe");
    CHECK(g_rl_worldwide == (RVA(RL_SEARCH_SITE)[0] == 0xE8), "room list: worldwide exactly when lobbypatch.py patched the search");
    CHECK(rl_visible("true") && rl_visible("") && rl_visible(NULL) && !rl_visible("false"),
          "room list: shown = room_open \"true\" or missing, \"false\" = private");

    g_rl_test = 1; g_rl_test_now = 100000;
    g_rl_steam_ok = 1;
    g_rl_steam.mm = t_rl_iface; g_rl_steam.utils = t_rl_iface;
    g_rl_steam.str_filter = t_rl_str; g_rl_steam.num_filter = t_rl_num; g_rl_steam.dist_filter = t_rl_distf;
    g_rl_steam.request = t_rl_request; g_rl_steam.by_index = t_rl_by_index; g_rl_steam.data = t_rl_data;
    g_rl_steam.members = t_rl_members; g_rl_steam.limit = t_rl_limit;
    g_rl_steam.done = t_rl_isdone; g_rl_steam.result = t_rl_result;

    /* sets and comparison */
    t_rl_lobby[0] = 30; t_rl_open[0] = "true"; t_rl_mem[0] = 2;
    t_rl_lobby[1] = 10; t_rl_open[1] = "false"; t_rl_mem[1] = 1;
    t_rl_lobby[2] = 20; t_rl_open[2] = ""; t_rl_mem[2] = 1;
    rl_read_set(&a, 3);
    CHECK(a.n == 2 && a.r[0].lobby == 20 && a.r[1].lobby == 30 && a.r[1].members == 2,
          "room list: visible rooms of a result, private left out, sorted");
    b = a;
    CHECK(rl_compare(&a, &b) == 0, "room list: same rooms -> no change");
    b.r[1].members = 3;
    CHECK(rl_compare(&a, &b) == 2, "room list: member count only -> 2");
    b = a; b.n = 1;
    CHECK(rl_compare(&a, &b) == 1, "room list: a room went away -> 1");
    b = a; b.r[0].lobby = 25;
    CHECK(rl_compare(&a, &b) == 1, "room list: another room -> 1");

    /* the game's result: missing room_open -> shown; the set is recorded */
    nodes = (uint8_t *)calloc(3, 0x120);
    list = (uint8_t *)calloc(1, 0x28000);
    if (!nodes || !list) { CHECK(0, "room list: scratch memory"); free(nodes); free(list); g_rl_steam = saved; g_rl_test = 0; return; }
    {
        uint8_t task[0x240];
        int i;
        memset(task, 0, sizeof task);
        *(uint8_t **)(task + RL_TASK_LIST) = nodes;
        for (i = 0; i < 3; i++) {
            uint8_t *n = nodes + i * 0x120;
            *(uint8_t **)(n + 8) = i < 2 ? n + 0x120 : NULL;
            *(uint64_t *)(n + 0x10) = t_rl_lobby[i];
            n[RL_NODE_OPEN] = (uint8_t)(i == 0);
        }
        res = 3;
        g_rl_auto = 0; g_rl_misses = 0;
        rl_after_list(task, &res);
        CHECK(nodes[RL_NODE_OPEN] == 1 && nodes[0x120 + RL_NODE_OPEN] == 0 && nodes[0x240 + RL_NODE_OPEN] == 1,
              "room list: result without room_open -> shown, \"false\" stays private");
        CHECK(g_rl_game.n == 2 && g_rl_next_at == g_rl_test_now + RL_PERIOD_MS, "room list: the game's result is recorded, next check in 6 s");
    }

    /* the list screen: browsing, no ID typed -> engine search after the period; a new room -> refresh */
    *(int32_t *)(list + RL_STATE) = 2; *(int32_t *)(list + RL_FRAMES) = 100;
    g_rl_screen = list; g_rl_call = 0; t_rl_requests = 0; t_rl_done = 0;
    g_rl_next_at = g_rl_test_now + RL_PERIOD_MS;
    rl_tick(list);
    CHECK(t_rl_requests == 0, "room list: no search before the period");
    g_rl_test_now += RL_PERIOD_MS;
    t_rl_filters = 0; t_rl_dist = -1; t_rl_tag_seen[0] = 0;
    rl_tick(list);
    CHECK(t_rl_requests == 1 && g_rl_call == 0x5001 && t_rl_filters == 13 && strcmp(t_rl_tag_seen, g_rl_tag) == 0 &&
          t_rl_dist == (g_rl_worldwide ? 3 : -1), "room list: background search with the room list's filters");
    rl_tick(list);
    CHECK(t_rl_requests == 1 && list[RL_CHANGE] == 0, "room list: waits for Steam");
    t_rl_lobby[3] = 40; t_rl_open[3] = "true"; t_rl_mem[3] = 1;
    t_rl_count = 4; t_rl_done = 1;
    rl_tick(list);
    CHECK(g_rl_call == 0 && *(int32_t *)(list + RL_NEXT) == 1 && list[RL_CHANGE] == 1 && g_rl_auto,
          "room list: a new room on Steam -> list refreshed (state 1)");

    /* the refresh's own result matches -> no miss */
    res = 4;
    {
        uint8_t task[0x240];
        memset(task, 0, sizeof task);
        rl_after_list(task, &res);
    }
    CHECK(!g_rl_auto && g_rl_misses == 0 && g_rl_game.n == 3, "room list: refresh brought the new room in");

    /* same rooms -> nothing; member change soon after a refresh -> nothing; later -> refresh */
    list[RL_CHANGE] = 0; *(int32_t *)(list + RL_NEXT) = 0;
    g_rl_test_now += RL_PERIOD_MS;
    rl_tick(list); rl_tick(list);
    CHECK(list[RL_CHANGE] == 0 && t_rl_requests == 2, "room list: same rooms -> no refresh");
    t_rl_mem[3] = 2;
    g_rl_test_now += RL_PERIOD_MS;
    rl_tick(list); rl_tick(list);
    CHECK(list[RL_CHANGE] == 0 && t_rl_requests == 3, "room list: member change 12 s after a refresh -> not yet");
    g_rl_test_now += RL_MEMBERS_MS;
    rl_tick(list); rl_tick(list);
    CHECK(list[RL_CHANGE] == 1 && t_rl_requests == 4, "room list: member change later -> refresh");

    /* ID typed or another state: no search, a pending one is dropped */
    list[RL_CHANGE] = 0;
    g_rl_test_now += RL_SLOW_MS;
    t_rl_done = 0;
    rl_tick(list);
    CHECK(g_rl_call != 0, "room list: search pending");
    *(int32_t *)(list + RL_STATE) = 1;
    rl_tick(list);
    CHECK(g_rl_call == 0, "room list: the game's own search drops the engine's");
    *(int32_t *)(list + RL_STATE) = 2;
    *(const char **)(list + RL_ID_TEXT) = "9942PS";
    g_rl_test_now += RL_SLOW_MS;
    rl_tick(list);
    CHECK(g_rl_call == 0 && t_rl_requests == 5, "room list: no background search while an ID search is shown");
    *(const char **)(list + RL_ID_TEXT) = NULL;

    /* no refresh loop: two refreshes the game's search did not follow -> slow checks */
    g_rl_misses = 0;
    {
        uint8_t task[0x240];
        memset(task, 0, sizeof task);
        g_rl_auto = 1; g_rl_trigger.n = 5; res = 1;
        rl_after_list(task, &res);
        g_rl_auto = 1; g_rl_trigger.n = 5;
        rl_after_list(task, &res);
    }
    CHECK(g_rl_misses == 2 && g_rl_next_at == g_rl_test_now + RL_SLOW_MS, "room list: 2 misses -> checks every 30 s");

    free(nodes); free(list);
    g_rl_steam = saved; g_rl_steam_ok = ok_saved; g_rl_steam_tried = tried_saved;
    g_rl_test = 0; g_rl_screen = NULL; g_rl_call = 0; g_rl_auto = 0; g_rl_misses = 0;
    g_rl_game.n = 0; g_rl_next_at = 0; g_rl_last_refresh = 0;
}
