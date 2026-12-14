/* ---- v10.6.15 netguard: online rooms and fights survive short connection hiccups (#included by vgdd2_engine.c) ----
 *
 * What ended online matches early (Room Fight, Free / Ranked share the same transport):
 *  1. Steam logon blips. hub_pump 0x1402b6140 (every frame of an online room, also during its fights) asks
 *     SteamUser()->BLoggedOn() (wrapper 0x1402b6940 -> 0x14003d420, ISteamUser023 slot 1). One frame of "not logged
 *     on" -> every peer of the hub is dropped (sub_1402b74b0) and the hub fails (+0x488 = 2), even though the match
 *     traffic runs over ISteamNetworkingSockets P2P connections that do not need the Steam login once they are up.
 *     If it is the host, the whole room goes. Only the "communication unstable" popup machine (static
 *     SteamNetworkDisconnect 0x140aa6090, update 0x14003d5a0) can delay it, and only while its popup is open.
 *     FIX: the wrapper is replaced (16-byte slot: 5-byte jmp + int3s); called from hub_pump (return address
 *     0x1402b6349) it answers "logged on" until Steam has been logged off for NG_LOGON_GRACE_MS; every other caller
 *     (31 sites: menus entering online modes, the popup machine) gets the real answer.
 *  2. Steam's own connection timeout. The game never sets any ISteamNetworkingSockets config, so
 *     k_ESteamNetworkingConfig_TimeoutConnected (25) stays at Steam's default 10 s: 10 s without a packet ->
 *     ProblemDetectedLocally (client callback 0x14003bd40 closes it, +0xc49 = 1; the server 0x14003f6b0 only
 *     handles ClosedByPeer). FIX: NG_STEAM_TIMEOUT_MS, set globally (flat API from steam_api64.dll, looked up at
 *     run time) and on each connection when its status callback reports connecting / connected.
 *  3. The game's own reliable layer (SocketBase, per-peer entries 0x34 bytes from socket+0x38: +0xc state (3 = gave
 *     up), +0x28 frame counter, +0x30 max resends; unacked messages in the vector [0x140c8f250, 0x140c8f258) as
 *     {+0 last send frame, +4 resends, +8 entry index}). Receive/update sub_1402b79f0 resends an unanswered message
 *     every 90 pump frames, shows the "communication unstable" popup from 10 resends (~15 s) and gives the peer up
 *     after 15 (~22.5 s). FIX: max resends 15 -> NG_MAX_RESENDS (add-peer sub_1402b73e0 writes it: imm32 at
 *     0x1402b749a), ~60 s.
 *  4. Steam lobby "member disconnected". SteamNetworkClient's LobbyChatUpdate handler 0x14003c770 (room mode,
 *     gamemode +0x140 == 4) drops a member whose lobby state changed with Left|Disconnected|Kicked|Banned (0x1E).
 *     Disconnected (0x04) = that member's Steam login dropped, not that they left: their game link may be fine.
 *     FIX: mask 0x1E -> 0x1A (byte 0x14003c79e); a member who really quits closes the game link too (ClosedByPeer,
 *     or the timeouts above).
 * Diagnostics: every connection status change (state, end reason, Steam's debug text), Steam logon changes, lobby
 * member departures, the hub's link state (+0x488 0 starting / 1 connected / 2 failed, +0x48c error kind) and
 * unanswered resends per peer (every 5) go to vgdd2_engine.log as "net: ...". The pump watch is called from
 * spectate.c's hub pump detour.
 * Limits: every player needs this engine (each side applies its own rules); a crashed or unplugged player is now
 * noticed after ~60 s instead of 10-22 s; a link that is really gone is not rebuilt (no reconnect).
 *
 * v10.6.139 who dropped (user 2026-11-16: "if it's due to someone disconnected, the one who disconnected should get a
 * loss and the other should get a win"). The game decides a lost fight link with ONE value, the hub's error kind
 * (+0x48C, getter 0x1402b5fd0): 1 = the trouble is on this PC. fight_update state 4 (0x1402d4aae): opponent's link
 * down + kind 1 -> I lose "disconnected" (reason 12), else I win "opponent disconnected" (5); fight_result_history
 * (0x14018bd64) then charges the loser of kind 1 the -25 RP disconnect penalty. The game only writes kind 1 when
 * hub_pump's own logon check fails, which netguard's 60 s grace delays past the link give-up: a PC that lost its
 * internet also kept kind 0 and claimed the win. Now, while a fight runs (nobody lost yet) and the opponent's link
 * is down, ng_fight_verdict writes the kind itself: 1 if this PC had local trouble within NG_FAULT_WINDOW_MS (Steam
 * logged off, or Steam ended a link with a Local_* reason 3000-3999 = "we cannot reach the relays, the problem is on
 * our end"), else 2. Resends 40 -> 46 (~69 s) so Steam's own 60 s timeout, which carries that local/remote verdict,
 * normally comes first. onlinefps.c: FightActSync now waits 90 s (was 40 s, shorter than the 60 s link timeout, so a
 * drop at a sync point ended as a draw for both before anyone was found at fault).
 */

#define NG_LOGON_GRACE_MS   60000u      /* Steam may stay logged off this long before the game's rule applies */
#define NG_STEAM_TIMEOUT_MS 60000       /* ISteamNetworkingSockets TimeoutConnected (Steam default 10000) */
#define NG_MAX_RESENDS      46          /* game resends, 90 frames apart (game: 15, ~22.5 s) -> ~69 s (v10.6.139; was 40) */
#define NG_FAULT_WINDOW_MS  90000u      /* v10.6.139: local trouble this recent puts a lost fight link on this PC */
#define NG_LOBBY_MASK_OLD   0x1E
#define NG_LOBBY_MASK_NEW   0x1A        /* Left 0x02 | Kicked 0x08 | Banned 0x10, without Disconnected 0x04 */

#define NG_CFG_TIMEOUT_CONNECTED 25     /* k_ESteamNetworkingConfig_TimeoutConnected */
#define NG_CFG_SCOPE_GLOBAL      1      /* k_ESteamNetworkingConfig_Global */
#define NG_CFG_TYPE_INT32        1      /* k_ESteamNetworkingConfig_Int32 */

#define NG_RET_HUB_PUMP     0x1402b6349 /* return address of hub_pump's logon check (call 0x1402b6940) */
#define NG_PENDING_BEGIN    0x140c8f250
#define NG_PENDING_END      0x140c8f258

typedef uint8_t (*NgBoolFn)(void);
typedef void (*NgCbFn)(void *self, uint8_t *data);
typedef void *(*NgUtilsFn)(void);
typedef uint8_t (*NgSetGlobalFn)(void *utils, int value, int32_t v);
typedef uint8_t (*NgSetConnFn)(void *utils, uint32_t conn, int value, int32_t v);
typedef int (*NgGetCfgFn)(void *utils, int value, int scope, intptr_t obj, int *type, void *out, size_t *size);

static NgBoolFn ng_steam_logged_on;             /* 0x14003d420: SteamUser()->BLoggedOn() */
static NgCbFn ng_client_status_orig, ng_server_status_orig, ng_lobby_orig;
static int ng_logon_hooked, ng_resends_patched, ng_lobby_patched;
static ULONGLONG ng_off_since;                  /* GetTickCount64 when Steam was first seen logged off, 0 = on */
static ULONGLONG ng_last_off;                   /* v10.6.139: the last time Steam was seen logged off (any caller) */
static ULONGLONG ng_local_end;                  /* v10.6.139: the last time Steam ended a link with a Local_* reason */
static int ng_local_reason;
static int ng_grace_said, ng_expired_said;
static int ng_global_set;                       /* 0 not tried, 1 set, -1 failed */
static int ng_test;                             /* self test: no Steam calls, fixed clock */
static ULONGLONG ng_test_now;

static ULONGLONG ng_now(void) { return ng_test ? ng_test_now : GetTickCount64(); }

/* ---- 1. Steam logon grace ------------------------------------------------------------------------------- */

/* The answer for one call: `on` = Steam's BLoggedOn, `from_pump` = called by hub_pump. */
static uint8_t ng_logon_answer(uint8_t on, int from_pump)
{
    ULONGLONG now = ng_now();
    if (on) {
        if (ng_off_since) elog("net: Steam logged on again after %.1f s", (double)(now - ng_off_since) / 1000.0);
        ng_off_since = 0; ng_grace_said = ng_expired_said = 0;
        return 1;
    }
    if (!ng_off_since) { ng_off_since = now ? now : 1; elog("net: Steam is logged off (lost its connection to Steam)"); }
    ng_last_off = now ? now : 1;
    if (!from_pump) return 0;
    if (now - ng_off_since < NG_LOGON_GRACE_MS) {
        if (!ng_grace_said) { ng_grace_said = 1; elog("net: keeping the room / fight links for up to %u s while Steam reconnects", NG_LOGON_GRACE_MS / 1000); }
        return 1;
    }
    if (!ng_expired_said) { ng_expired_said = 1; elog("net: Steam still logged off after %u s: the game closes the room links", NG_LOGON_GRACE_MS / 1000); }
    return 0;
}

static uint8_t ng_logged_on_hook(void)
{
    int from_pump = _ReturnAddress() == (void *)RVA(NG_RET_HUB_PUMP);
    uint8_t on = ng_steam_logged_on();
    uint8_t r = on;
    GUARDED("net logon", r = ng_logon_answer(on, from_pump));
    return r;
}

/* ---- 2. Steam connection timeout ------------------------------------------------------------------------ */

static FARPROC ng_steam_proc(const char *name)
{
    HMODULE m = ng_test ? NULL : GetModuleHandleA("steam_api64.dll");
    return m ? GetProcAddress(m, name) : NULL;
}

static void *ng_utils(void)
{
    NgUtilsFn f = (NgUtilsFn)ng_steam_proc("SteamAPI_SteamNetworkingUtils_SteamAPI_v004");
    return f ? f() : NULL;
}

static int32_t ng_get_timeout(void *u, int scope, intptr_t obj)
{
    NgGetCfgFn get = (NgGetCfgFn)ng_steam_proc("SteamAPI_ISteamNetworkingUtils_GetConfigValue");
    int32_t v = -1;
    int type = NG_CFG_TYPE_INT32;
    size_t size = sizeof v;
    if (!get || !u) return -1;
    return get(u, NG_CFG_TIMEOUT_CONNECTED, scope, obj, &type, &v, &size) > 0 ? v : -1;
}

/* once Steam is up: the global default for every connection made after it (and those inheriting it) */
static void ng_set_global_timeout(void)
{
    NgSetGlobalFn set;
    void *u;
    int32_t before;
    if (ng_global_set) return;
    set = (NgSetGlobalFn)ng_steam_proc("SteamAPI_ISteamNetworkingUtils_SetGlobalConfigValueInt32");
    u = ng_utils();
    if (!set || !u) return;                         /* Steam not up yet: try again later */
    before = ng_get_timeout(u, NG_CFG_SCOPE_GLOBAL, 0);
    ng_global_set = set(u, NG_CFG_TIMEOUT_CONNECTED, NG_STEAM_TIMEOUT_MS) ? 1 : -1;
    elog("net: Steam connection timeout %d ms -> %d ms (%s)", (int)before, (int)ng_get_timeout(u, NG_CFG_SCOPE_GLOBAL, 0),
         ng_global_set > 0 ? "set" : "FAILED");
}

#define NG_CONNS 16
static uint32_t ng_conn_done[NG_CONNS];
static int ng_conn_next;

static void ng_set_conn_timeout(uint32_t conn)
{
    NgSetConnFn set;
    void *u;
    int i;
    if (!conn) return;
    for (i = 0; i < NG_CONNS; i++) if (ng_conn_done[i] == conn) return;
    ng_conn_done[ng_conn_next] = conn; ng_conn_next = (ng_conn_next + 1) % NG_CONNS;
    set = (NgSetConnFn)ng_steam_proc("SteamAPI_ISteamNetworkingUtils_SetConnectionConfigValueInt32");
    u = ng_utils();
    if (!set || !u) return;
    if (!set(u, conn, NG_CFG_TIMEOUT_CONNECTED, NG_STEAM_TIMEOUT_MS)) elog("net: connection %u: timeout NOT set", conn);
}

static const char *ng_state_name(int s)
{
    switch (s) {
    case 0: return "none";
    case 1: return "connecting";
    case 2: return "finding route";
    case 3: return "connected";
    case 4: return "closed by the other side";
    case 5: return "LOST (problem detected here)";
    case -1: return "closing";
    case -2: return "lingering";
    case -3: return "dead";
    }
    return "?";
}

/* v10.6.52: the Steam account at the other end of each link. Ranked has no room member list with SteamIDs
 * (the SteamNetworkClient slots stay 0), so ranked.c takes the opponent from here: the one other account with a
 * connected link. Identity = SteamNetConnectionInfo_t +0 m_identityRemote: +0 type (16 = SteamID), +8 SteamID64. */
#define NG_PEERS 8
static struct { uint32_t conn; int32_t state; uint64_t id; ULONGLONG tick; } ng_peer[NG_PEERS];

static void ng_note_peer(const uint8_t *d)
{
    uint32_t conn = *(const uint32_t *)d;
    int state = *(const int32_t *)(d + 0xB8), i, slot = -1;
    uint64_t id = *(const int32_t *)(d + 0x08) == 16 ? *(const uint64_t *)(d + 0x10) : 0;
    for (i = 0; i < NG_PEERS; i++) if (ng_peer[i].tick && ng_peer[i].conn == conn) { slot = i; break; }
    if (slot < 0) {
        if (state != 3 || !id) return;              /* a new link counts once it is connected */
        slot = 0;
        for (i = 1; i < NG_PEERS; i++) if (ng_peer[i].tick < ng_peer[slot].tick) slot = i;   /* empty or oldest */
        ng_peer[slot].conn = conn;
        ng_peer[slot].id = id;
    }
    ng_peer[slot].state = state;
    ng_peer[slot].tick = GetTickCount64();
}

/* the one other Steam account with a connected link now (0 = none, or more than one) */
static uint64_t ng_connected_peer(uint64_t me)
{
    uint64_t found = 0;
    int i;
    for (i = 0; i < NG_PEERS; i++)
        if (ng_peer[i].tick && ng_peer[i].state == 3 && ng_peer[i].id && ng_peer[i].id != me) {
            if (found && found != ng_peer[i].id) return 0;
            found = ng_peer[i].id;
        }
    return found;
}

/* SteamNetConnectionStatusChangedCallback_t: +0 connection, +8 SteamNetConnectionInfo_t (+0x08 remote identity type,
 * +0x10 remote SteamID, +0xb8 state, +0xbc end reason, +0xc0 end debug text[128], +0x140 description[128]),
 * +0x2c0 old state */
static void ng_on_status(const char *side, const uint8_t *d)
{
    uint32_t conn = *(const uint32_t *)d;
    int state = *(const int32_t *)(d + 0xB8), reason = *(const int32_t *)(d + 0xBC), old = *(const int32_t *)(d + 0x2C0);
    char dbg[129], desc[129];
    ng_note_peer(d);
    memcpy(dbg, d + 0xC0, 128); dbg[128] = 0;
    memcpy(desc, d + 0x140, 128); desc[128] = 0;
    if (state >= 3 || state < 0 || old >= 3)
        elog("net: %s link %u (%s): %s -> %s, end reason %d%s%s", side, conn, desc, ng_state_name(old), ng_state_name(state),
             reason, dbg[0] ? ", " : "", dbg);
    /* v10.6.139: k_ESteamNetConnectionEnd_Local_* (3000-3999) = Steam found the trouble on this PC's side */
    if (state == 5 && reason >= 3000 && reason <= 3999) {
        ng_local_end = ng_now(); if (!ng_local_end) ng_local_end = 1;
        ng_local_reason = reason;
        elog("net: Steam says the problem is on this PC's connection (end reason %d)", reason);
    }
    if (state >= 1 && state <= 3) {
        ng_set_global_timeout();
        ng_set_conn_timeout(conn);
    }
}

/* ---- 5. v10.6.139: a lost fight link goes against the PC that had the trouble (header) ------------------------- */

typedef uint8_t (*NgHubDiscFn)(uint8_t *hub, int32_t slot);
static NgHubDiscFn ng_hub_disc;                 /* hub_disconnected 0x1402b6000: (hub, slot) -> not a live peer */
static uint8_t *ng_fault_said;                  /* the hub the verdict was logged for, and which one */
static int32_t ng_fault_said_kind;
static uint8_t *ng_fault_wrote;                 /* the hub this file last wrote an error kind into, and the kind */
static int32_t ng_fault_wrote_kind;

/* 1 = this PC had trouble with its own connection recently (`why` says which) */
static int ng_my_fault(ULONGLONG now, int32_t game_kind, const char **why)
{
    if (ng_off_since || (ng_last_off && now - ng_last_off <= NG_FAULT_WINDOW_MS)) {
        *why = "Steam lost its connection on this PC"; return 1;
    }
    if (ng_local_end && now - ng_local_end <= NG_FAULT_WINDOW_MS) {
        *why = "Steam could not reach its relays from this PC"; return 1;
    }
    if (game_kind == 1) { *why = "the game found this PC offline"; return 1; }
    *why = "this PC stayed connected";
    return 0;
}

/* After every hub pump and every link status change: while the fight on this hub is undecided (nobody has the lost
   flag yet) and the opponent's link is down, the hub's error kind says whose side the trouble was on: 1 this PC
   (fight_update state 4: I lose, reason 12, -25 RP in Ranked), 2 the opponent (I win, reason 5). */
static void ng_fight_verdict(uint8_t *hub)
{
    uint8_t *g = game(), *f0, *f1;
    int32_t kind, want;
    const char *why = "";
    if (!g || !hub || !ng_hub_disc || *(uint8_t **)(g + 0x2D48) != hub) return;
    f0 = rp_fighter(g, 0); f1 = rp_fighter(g, 1);
    if (!f0 || !f1 || f0[0x99E0] || f1[0x99E0]) return;       /* no fight, or it is decided already */
    if (!ng_hub_disc(hub, *(int32_t *)(g + 0x2D50))) {         /* the opponent's link is up */
        if (ng_fault_said == hub) ng_fault_said = NULL;
        return;
    }
    kind = *(int32_t *)(hub + 0x48C);
    /* the game's own value only: one this function wrote earlier is not the game finding this PC offline */
    want = ng_my_fault(ng_now(), hub == ng_fault_wrote && kind == ng_fault_wrote_kind ? 0 : kind, &why) ? 1 : 2;
    if (kind != want) { *(int32_t *)(hub + 0x48C) = want; ng_fault_wrote = hub; ng_fault_wrote_kind = want; }
    if (ng_fault_said != hub || ng_fault_said_kind != want) {
        ng_fault_said = hub; ng_fault_said_kind = want;
        elog("net: the fight link to the opponent is gone: %s -> %s (error kind %d -> %d)", why,
             want == 1 ? "this PC loses (disconnected)" : "this PC wins (opponent disconnected)", (int)kind, (int)want);
    }
}

static void ng_fight_verdict_now(void)
{
    uint8_t *g = game();
    if (g) ng_fight_verdict(*(uint8_t **)(g + 0x2D48));
}

static void ng_client_status_hook(void *self, uint8_t *data)
{
    GUARDED("net status", ng_on_status("room", data));
    ng_client_status_orig(self, data);
    GUARDED("net verdict", ng_fight_verdict_now());
}

static void ng_server_status_hook(void *self, uint8_t *data)
{
    GUARDED("net status", ng_on_status("host", data));
    ng_server_status_orig(self, data);
    GUARDED("net verdict", ng_fight_verdict_now());
}

/* ---- 4. lobby member changes (SteamNetworkClient +0x138 lobby, +0x140 game mode; LobbyChatUpdate_t +0 lobby,
 *         +8 member, +0x18 change flags) -------------------------------------------------------------------- */

static void ng_on_lobby(const uint8_t *client, const uint8_t *d)
{
    uint32_t f = *(const uint32_t *)(d + 0x18);
    if (*(const int32_t *)(client + 0x140) != 4 || *(const uint64_t *)(client + 0x138) != *(const uint64_t *)d || !(f & 0x1E)) return;
    if ((f & 0x1E) == 0x04 && ng_lobby_patched)
        elog("net: room member %016llx lost its Steam login (lobby says disconnected): kept, its game link decides",
             (unsigned long long)*(const uint64_t *)(d + 8));
    else
        elog("net: room member %016llx left the lobby (flags %#x)", (unsigned long long)*(const uint64_t *)(d + 8), f);
}

static void ng_lobby_hook(void *client, uint8_t *data)
{
    GUARDED("net lobby", ng_on_lobby((const uint8_t *)client, data));
    ng_lobby_orig(client, data);
}

/* ---- diagnostics: the room hub's link state and unanswered resends (called after every hub pump) ----------- */

static uint8_t *ng_hub;
static int32_t ng_hub_state = -1, ng_hub_err = -1;
static int ng_peer_said[RM_SLOTS];              /* resends already reported per peer entry (v10.6.106: 16 entries) */
static int32_t ng_peer_state[RM_SLOTS];

static void ng_pump_watch(uint8_t *hub)
{
    int32_t st = *(int32_t *)(hub + 0x488), err = *(int32_t *)(hub + 0x48C);
    uint8_t *sock = *(uint8_t **)(hub + 0x80);
    uint8_t **b, **e, **p;
    int most[RM_SLOTS] = {0}, i;
    if (!ng_global_set) ng_set_global_timeout();
    if (hub != ng_hub) {
        ng_hub = hub; ng_hub_state = ng_hub_err = -1;
        memset(ng_peer_said, 0, sizeof ng_peer_said); memset(ng_peer_state, 0, sizeof ng_peer_state);
    }
    if (st != ng_hub_state || err != ng_hub_err) {
        if (ng_hub_state != -1 || st == 2)
            elog("net: room link %s (state %d, error kind %d)", st == 1 ? "up" : st == 2 ? "FAILED" : "starting", st, err);
        ng_hub_state = st; ng_hub_err = err;
    }
    if (!sock) return;
    b = *(uint8_t ***)RVA(NG_PENDING_BEGIN); e = *(uint8_t ***)RVA(NG_PENDING_END);
    if (b && e > b && e - b < 4096)
        for (p = b; p < e; p++) {
            int idx, n;
            if (!*p) continue;
            idx = (*p)[8]; n = *(int32_t *)(*p + 4);
            if (idx < RM_SLOTS && n > most[idx]) most[idx] = n;
        }
    for (i = 0; i < rm_slots(); i++) {
        uint8_t *ent = sock + i * 0x34;
        int32_t slot = *(int32_t *)(ent + 0x38), pst = *(int32_t *)(ent + 0xC);
        if (!ent[0x3C]) { ng_peer_said[i] = 0; ng_peer_state[i] = 0; continue; }
        if (most[i] >= ng_peer_said[i] + 5) {
            ng_peer_said[i] = most[i] - most[i] % 5;
            elog("net: slot %d has not answered for ~%d s (%d resends, gives up after %d)", slot, most[i] * 3 / 2, most[i],
                 *(int32_t *)(ent + 0x30));
        } else if (!most[i] && ng_peer_said[i]) {
            elog("net: slot %d answers again", slot);
            ng_peer_said[i] = 0;
        }
        if (pst != ng_peer_state[i]) {
            if (pst == 3) elog("net: slot %d GIVEN UP (no answer to %d resends)", slot, *(int32_t *)(ent + 0x30));
            ng_peer_state[i] = pst;
        }
    }
    ng_fight_verdict(hub);                      /* v10.6.139 */
}

/* ---- install ---------------------------------------------------------------------------------------------- */

static int ng_patch(const char *what, uint8_t *at, const uint8_t *expect, const uint8_t *want, size_t n)
{
    DWORD old;
    if (memcmp(at, want, n) == 0) { elog("net: %s already set", what); return 1; }
    if (memcmp(at, expect, n) != 0) { elog("net: %s: unexpected bytes at %p, NOT changed", what, (void *)at); return 0; }
    if (!VirtualProtect(at, n, PAGE_EXECUTE_READWRITE, &old)) return 0;
    memcpy(at, want, n);
    VirtualProtect(at, n, old, &old);
    FlushInstructionCache(GetCurrentProcess(), at, n);
    elog("net: %s", what);
    return 1;
}

static void install_netguard(void)
{
    /* 0x1402b6940: jmp 0x14003d420 + int3 x11 (16-byte slot); the trampoline hook() makes is never used */
    static const uint8_t logon_bytes[] = {0xE9, 0xDB, 0x6A, 0xD8, 0xFF, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC};
    /* 0x14003d420 (the wrapper's target): sub rsp,0x28; lea rcx,[rip+0xa68be5] (= 0x140aa6010, SteamUser context) */
    static const uint8_t bloggedon_bytes[] = {0x48, 0x83, 0xEC, 0x28, 0x48, 0x8D, 0x0D, 0xE5, 0x8B, 0xA6, 0x00};
    /* 0x14003bd40 client status: push rbx; sub rsp,0x2f0; mov r10d,[rdx]; lea rbx,[rcx-0x118] */
    static const uint8_t client_bytes[] = {0x40, 0x53, 0x48, 0x81, 0xEC, 0xF0, 0x02, 0x00, 0x00, 0x44, 0x8B, 0x12,
                                           0x48, 0x8D, 0x99, 0xE8, 0xFE, 0xFF, 0xFF};
    /* 0x14003f6b0 server status: mov [rsp+0x18],rsi; push rdi; sub rsp,0x2f0; mov esi,[rdx] */
    static const uint8_t server_bytes[] = {0x48, 0x89, 0x74, 0x24, 0x18, 0x57, 0x48, 0x81, 0xEC, 0xF0, 0x02, 0x00, 0x00, 0x8B, 0x32};
    /* 0x14003c770 lobby: push rbx; push r15; sub rsp,0x38; cmp dword [rcx+0x140],4 */
    static const uint8_t lobby_bytes[] = {0x40, 0x53, 0x41, 0x57, 0x48, 0x83, 0xEC, 0x38, 0x83, 0xB9, 0x40, 0x01, 0x00, 0x00, 0x04};
    /* 0x1402b7496: mov dword [rcx+rdi+0x30], 15 (add-peer: max resends) */
    static const uint8_t resend_old[] = {0xC7, 0x44, 0x39, 0x30, 0x0F, 0x00, 0x00, 0x00};
    uint8_t resend_new[sizeof resend_old];
    /* 0x14003c79b: test byte [rdx+0x18], 0x1e */
    static const uint8_t mask_old[] = {0xF6, 0x42, 0x18, NG_LOBBY_MASK_OLD}, mask_new[] = {0xF6, 0x42, 0x18, NG_LOBBY_MASK_NEW};

    ng_steam_logged_on = (NgBoolFn)RVA(0x14003d420);
    if (memcmp(RVA(0x14003d420), bloggedon_bytes, sizeof bloggedon_bytes) == 0 &&
        hook("net Steam logon grace", RVA(0x1402b6940), logon_bytes, sizeof logon_bytes, (void *)ng_logged_on_hook))
        ng_logon_hooked = 1;
    else
        elog("net: Steam logon grace NOT installed");

    memcpy(resend_new, resend_old, sizeof resend_old);
    resend_new[4] = NG_MAX_RESENDS;
    ng_resends_patched = ng_patch("game resends before giving a player up: 15 -> 46 (~69 s)", RVA(0x1402b7496), resend_old, resend_new, sizeof resend_old);

    {   /* v10.6.139: hub_disconnected 0x1402b6000: mov [rsp+8],rbx; push rdi; sub rsp,0x20; cmp dword [rcx+0x488],3 */
        static const uint8_t disc_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20,
                                             0x83, 0xB9, 0x88, 0x04, 0x00, 0x00, 0x03};
        if (memcmp(RVA(0x1402b6000), disc_bytes, sizeof disc_bytes) == 0) ng_hub_disc = (NgHubDiscFn)RVA(0x1402b6000);
        else elog("net: hub_disconnected not found: a lost fight link keeps the game's own verdict");
    }

    ng_client_status_orig = (NgCbFn)hook("net room link status", RVA(0x14003bd40), client_bytes, sizeof client_bytes, (void *)ng_client_status_hook);
    ng_server_status_orig = (NgCbFn)hook("net host link status", RVA(0x14003f6b0), server_bytes, sizeof server_bytes, (void *)ng_server_status_hook);
    ng_lobby_orig = (NgCbFn)hook("net lobby members", RVA(0x14003c770), lobby_bytes, sizeof lobby_bytes, (void *)ng_lobby_hook);
    if (ng_lobby_orig)
        ng_lobby_patched = ng_patch("lobby 'member lost Steam' no longer drops that member", RVA(0x14003c79b), mask_old, mask_new, sizeof mask_old);
    elog("net: logon grace %s, resends %s, status logs %s/%s, lobby %s, who-dropped verdict %s", ng_logon_hooked ? "on" : "OFF",
         ng_resends_patched ? "46" : "15", ng_client_status_orig ? "on" : "OFF", ng_server_status_orig ? "on" : "OFF",
         ng_lobby_patched ? "on" : "OFF", ng_hub_disc ? "on" : "OFF");
}

/* ---- self test -------------------------------------------------------------------------------------------- */

static uint8_t t_ng_on;
static uint8_t t_ng_logged_on(void) { return t_ng_on; }
static uint8_t t_ng_disc;
static int32_t t_ng_disc_slot = -1;
static uint8_t t_ng_hub_disc(uint8_t *hub, int32_t slot) { (void)hub; t_ng_disc_slot = slot; return t_ng_disc; }
static uint8_t t_ng_fighters[2][0x99E8];
static void *t_ng_fighter_of(void *handle)
{
    ptrdiff_t k = ((uint8_t *)handle - g_test_game - 0x620) / 0x38;
    return k == 0 || k == 1 ? t_ng_fighters[k] : NULL;
}

static void self_test_netguard(void)
{
    NgBoolFn steam0 = ng_steam_logged_on;
    uint8_t *cl, *sv, *sock, *hub, *rec[3];
    uint8_t **b0, **e0, *pend[4];
    elog("netguard self test");
    ng_test = 1; ng_test_now = 1000000;
    CHECK(ng_logon_hooked && RVA(0x1402b6940)[0] == 0xFF && RVA(0x1402b6940)[1] == 0x25, "net: logon check replaced");
    CHECK(ng_resends_patched && *(uint32_t *)RVA(0x1402b749a) == NG_MAX_RESENDS, "net: max resends 46");
    CHECK(ng_lobby_patched && RVA(0x14003c79e)[0] == NG_LOBBY_MASK_NEW, "net: lobby mask 0x1A");
    CHECK(ng_client_status_orig && ng_server_status_orig && ng_lobby_orig && RVA(0x14003bd40)[0] == 0xFF &&
          RVA(0x14003f6b0)[0] == 0xFF && RVA(0x14003c770)[0] == 0xFF, "net: status and lobby hooks installed");

    /* grace: only hub_pump's calls are kept alive, and only for NG_LOGON_GRACE_MS */
    ng_off_since = 0; ng_grace_said = ng_expired_said = 0;
    CHECK(ng_logon_answer(1, 1) == 1 && ng_logon_answer(1, 0) == 1, "net: logged on -> yes");
    CHECK(ng_logon_answer(0, 1) == 1, "net: logged off, from the pump -> still yes");
    CHECK(ng_logon_answer(0, 0) == 0, "net: logged off, other callers -> no");
    ng_test_now += NG_LOGON_GRACE_MS - 1000;
    CHECK(ng_logon_answer(0, 1) == 1, "net: 59 s off, from the pump -> yes");
    ng_test_now += 2000;
    CHECK(ng_logon_answer(0, 1) == 0, "net: 61 s off -> the game's rule (no)");
    CHECK(ng_logon_answer(1, 1) == 1 && ng_off_since == 0, "net: back on -> grace reset");
    ng_test_now += 5000;
    CHECK(ng_logon_answer(0, 1) == 1, "net: a new blip gets a new grace");
    ng_logon_answer(1, 1);

    /* through the replaced wrapper itself (this caller is not hub_pump) */
    ng_steam_logged_on = t_ng_logged_on;
    t_ng_on = 1;
    CHECK(((NgBoolFn)RVA(0x1402b6940))() == 1, "net: wrapper -> hook -> Steam says yes");
    t_ng_on = 0;
    CHECK(((NgBoolFn)RVA(0x1402b6940))() == 0, "net: wrapper, Steam says no, not the pump -> no");
    t_ng_on = 1;
    ((NgBoolFn)RVA(0x1402b6940))();
    ng_steam_logged_on = steam0;

    /* add-peer writes 46 as the max resends */
    sock = (uint8_t *)calloc(1, SK_SIZE + 0x40);   /* v10.6.106: the socket's peer table holds 16 */
    hub = (uint8_t *)calloc(1, 0x4A0);
    cl = (uint8_t *)calloc(1, CL_SIZE);
    sv = (uint8_t *)calloc(1, SV_SIZE);
    if (!sock || !hub || !cl || !sv) { CHECK(0, "net: scratch memory"); free(sock); free(hub); free(cl); free(sv); ng_test = 0; return; }
    ((void (*)(void *, int32_t))RVA(0x1402b73e0))(sock, 4);
    CHECK(sock[0x3C] == 1 && *(int32_t *)(sock + 0x38) == 4 && *(int32_t *)(sock + 0x30) == NG_MAX_RESENDS,
          "net: a new peer gets 46 resends");

    /* status hooks: a 'connecting' change from nothing goes through the game's handlers untouched */
    {
        uint8_t d[0x2D0];
        memset(d, 0, sizeof d);
        *(uint32_t *)d = 77; *(int32_t *)(d + 0xB8) = 1; *(int32_t *)(d + 0x2C0) = 0;
        ((NgCbFn)RVA(0x14003bd40))(cl + 0x118, d);
        CHECK(*(int32_t *)(cl + 0xC18) == 1, "net: client status -> hook -> game handler (state stored)");
        ((NgCbFn)RVA(0x14003f6b0))(sv, d);
        CHECK(*(int32_t *)(sv + 0xA84) == 1, "net: host status -> hook -> game handler (state stored)");
        *(int32_t *)(d + 0xB8) = 5; *(int32_t *)(d + 0xBC) = 5001; *(int32_t *)(d + 0x2C0) = 2;
        memcpy(d + 0xC0, "Timed out", 10);
        ng_on_status("room", d);                    /* logged only: old state 2 is not one the game acts on */
    }

    /* lobby: another game mode returns at once; room mode + 'disconnected' stops at the patched mask */
    {
        uint8_t d[0x20];
        memset(d, 0, sizeof d);
        *(uint64_t *)d = 0x109000000000001ull; *(uint64_t *)(d + 8) = 0x110000100000002ull;
        *(int32_t *)(cl + 0x140) = 2;
        ((NgCbFn)RVA(0x14003c770))(cl, d);
        *(int32_t *)(cl + 0x140) = 4; *(uint64_t *)(cl + 0x138) = *(uint64_t *)d; *(uint32_t *)(d + 0x18) = 0x04;
        ((NgCbFn)RVA(0x14003c770))(cl, d);
        CHECK(cl[0xC1C] == 0, "net: lobby 'disconnected' -> the member is kept");
    }

    /* pump watch: hub state changes and unanswered resends per peer */
    b0 = *(uint8_t ***)RVA(NG_PENDING_BEGIN); e0 = *(uint8_t ***)RVA(NG_PENDING_END);
    rec[0] = (uint8_t *)calloc(1, 0x20); rec[1] = (uint8_t *)calloc(1, 0x20); rec[2] = (uint8_t *)calloc(1, 0x20);
    if (rec[0] && rec[1] && rec[2]) {
        pend[0] = rec[0]; pend[1] = rec[1]; pend[2] = rec[2]; pend[3] = NULL;
        rec[0][8] = 0; *(int32_t *)(rec[0] + 4) = 7;
        rec[1][8] = 0; *(int32_t *)(rec[1] + 4) = 11;
        rec[2][8] = 1; *(int32_t *)(rec[2] + 4) = 2;
        *(uint8_t ***)RVA(NG_PENDING_BEGIN) = pend; *(uint8_t ***)RVA(NG_PENDING_END) = pend + 4;
        *(uint8_t **)(hub + 0x80) = sock;
        ng_global_set = 1;                          /* no Steam here */
        *(int32_t *)(hub + 0x488) = 1;
        ng_pump_watch(hub);
        CHECK(ng_hub == hub && ng_hub_state == 1, "net: pump watch follows the hub");
        CHECK(ng_peer_said[0] == 10 && ng_peer_said[1] == 0, "net: peer 0 reported at 10 resends, peer 1 (2) not yet");
        *(int32_t *)(rec[1] + 4) = 0; *(int32_t *)(rec[0] + 4) = 0;
        ng_pump_watch(hub);
        CHECK(ng_peer_said[0] == 0, "net: peer 0 answers again");
        *(int32_t *)(sock + 0xC) = 3; *(int32_t *)(hub + 0x488) = 2; *(int32_t *)(hub + 0x48C) = 1;
        ng_pump_watch(hub);
        CHECK(ng_peer_state[0] == 3 && ng_hub_state == 2 && ng_hub_err == 1, "net: give-up and link failure seen");
        ng_global_set = 0;
    } else CHECK(0, "net: scratch memory (records)");
    *(uint8_t ***)RVA(NG_PENDING_BEGIN) = b0; *(uint8_t ***)RVA(NG_PENDING_END) = e0;
    ng_hub = NULL;
    free(rec[0]); free(rec[1]); free(rec[2]);
    free(sock); free(hub); free(cl); free(sv);

    /* v10.6.139 who dropped: the hub's error kind while the fight is undecided and the opponent's link is down */
    {
        uint8_t *g0 = g_test_game, *g = (uint8_t *)calloc(1, 0x3400), *h = (uint8_t *)calloc(1, 0x4A0);
        NgHubDiscFn disc0 = ng_hub_disc;
        RpFighterOfFn fo0 = rp_fighter_of;
        uint8_t d[0x2D0];
        CHECK(disc0 == (NgHubDiscFn)RVA(0x1402b6000), "net verdict: hub_disconnected found");
        CHECK(*(uint32_t *)RVA(0x1402b749a) == 46, "net verdict: the game gives a player up after 46 resends (~69 s)");
        if (g && h) {
            g_test_game = g;
            rp_fighter_of = t_ng_fighter_of;
            ng_hub_disc = t_ng_hub_disc;
            *(uint8_t **)(g + 0x2D48) = h; *(int32_t *)(g + 0x2D50) = 1;
            memset(t_ng_fighters, 0, sizeof t_ng_fighters);
            ng_off_since = ng_last_off = ng_local_end = 0; ng_fault_said = NULL;
            ng_test_now = 5000000;

            t_ng_disc = 0; *(int32_t *)(h + 0x48C) = 0;
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 0, "net verdict: the opponent's link is up -> nothing written");
            t_ng_disc = 1;
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 2 && t_ng_disc_slot == 1,
                  "net verdict: link down (asked for the opponent's slot), this PC stayed connected -> 2 (I win)");
            ng_test_now += 1000;
            ng_logon_answer(0, 0);                      /* Steam drops on this PC ... */
            ng_test_now += 3000;
            ng_logon_answer(1, 0);                      /* ... and comes back */
            ng_test_now += 30000;
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 1, "net verdict: Steam logged off here 30 s ago -> 1 (I lose)");
            ng_test_now += NG_FAULT_WINDOW_MS;
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 2, "net verdict: ... older than the window -> 2 again");
            ng_logon_answer(0, 0);
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 1, "net verdict: Steam logged off right now -> 1");
            ng_logon_answer(1, 0);
            ng_test_now += NG_FAULT_WINDOW_MS + 1;

            memset(d, 0, sizeof d);
            *(uint32_t *)d = 91; *(int32_t *)(d + 0xB8) = 5; *(int32_t *)(d + 0xBC) = 4001; *(int32_t *)(d + 0x2C0) = 3;
            ng_on_status("room", d);
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 2 && !ng_local_end, "net verdict: Steam's Remote_Timeout (4001) -> not this PC: 2");
            *(int32_t *)(d + 0xBC) = 3002;
            ng_on_status("room", d);
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 1 && ng_local_reason == 3002,
                  "net verdict: Steam's Local_ManyRelayConnectivity (3002) -> this PC: 1");
            ng_test_now += NG_FAULT_WINDOW_MS + 1;
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 2, "net verdict: ... older than the window -> 2");
            *(int32_t *)(h + 0x48C) = 1; ng_fault_wrote = NULL;      /* written by the game, not by netguard */
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 1, "net verdict: the game's own 'this PC is offline' (1) is kept");

            *(int32_t *)(h + 0x48C) = 0; t_ng_fighters[1][0x99E0] = 1;
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 0, "net verdict: the fight is decided already (a lost flag) -> nothing written");
            t_ng_fighters[1][0x99E0] = 0;
            *(uint8_t **)(g + 0x2D48) = h + 8;          /* another hub's pump */
            ng_fight_verdict(h);
            CHECK(*(int32_t *)(h + 0x48C) == 0, "net verdict: a different hub than the fight's -> nothing written");
            *(uint8_t **)(g + 0x2D48) = h;
            ng_fight_verdict_now();
            CHECK(*(int32_t *)(h + 0x48C) == 2, "net verdict: after a link status change (the fight's own hub) -> 2");
            g_test_game = NULL;
            ng_fight_verdict_now();                     /* no fight: nothing to do */
        } else CHECK(0, "net verdict: scratch memory");
        g_test_game = g0; rp_fighter_of = fo0; ng_hub_disc = disc0;
        ng_last_off = ng_local_end = 0; ng_local_reason = 0; ng_fault_said = ng_fault_wrote = NULL;
        free(g); free(h);
    }

    ng_off_since = 0; ng_grace_said = ng_expired_said = 0;
    memset(ng_conn_done, 0, sizeof ng_conn_done); ng_conn_next = 0;
    ng_test = 0;
}
