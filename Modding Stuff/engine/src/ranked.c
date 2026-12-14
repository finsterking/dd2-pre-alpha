/* ---- v10.6.49: rank seasons, sealed Rank Points and public match history (ranked.c) ---------------------------
 * User 2026-11-03: "is it possible to do rank resets and rank seasons?" + "how do we prevent users of cheating and
 * editing their save file for RP?" + "a ui to see matches history and it will be clear people are win trading".
 *
 * How the plain game does Ranked: Rank Points (RP, 0..99999) are one u32 in the LOCAL save (save+0x40028, getter
 * 0x1402ccc60, setter 0x1402ccf60); the rank tier comes from a data table; after a ranked fight the game uploads RP
 * to ONE Steam leaderboard "ranked-match" (ForceUpdate) shared with every unmodded player. No server, no seasons.
 *
 * What this module adds:
 *  1. Seasons: RK_SEASON (the package's latest booster). The game's leaderboard name pointer is repointed to
 *     "ranked-match-<season>" so every season has its own ranking list (and modded players their own list).
 *     The first start in a new season applies a rank reset (higher ranks lose more) and keeps a summary of the
 *     old season. A player's very first start with the engine is 0 RP (v10.6.51, user: "for this 1st rank reset
 *     everyone should start at 0"); rank files of v10.6.49-50 (first start = the save's RP) start again at 0.
 *  2. Sealed rank: the engine keeps its own rank file, Saved Games\VGDD2\Ranked\<SteamID>.dat, sealed with an
 *     HMAC-SHA256 keyed by ranked_key.h and bound to the SteamID. The engine's value is written over the save's RP;
 *     editing the save does nothing, editing the file breaks the seal (rank back to 0).
 *  3. Match history: every ranked fight adds a record (opponent, result, RP change, turns, how it ended, decks,
 *     match id both sides compute alike). The history (sealed with the same key) is written to Steam Cloud,
 *     shared, and attached to the player's entry on the season board (AttachLeaderboardUGC). The last
 *     RK_REPLAYS ranked replays are shared too. Anyone can open a player's history from the Ranking screen; each
 *     row is checked against the OPPONENT's own published history (only the owner's Steam account can write an
 *     entry), and warning tags point at win trading (same opponent, very short fights, early surrenders,
 *     unconfirmed results, points that changed outside fights, broken seal).
 *  A determined cheater can still take the DLL apart (the key is inside); nothing without a server stops that.
 *
 * Threads: hooks run on the game thread; Steam Cloud / leaderboard work runs on rk_worker (call results polled
 * with ISteamUtils IsAPICallCompleted / GetAPICallResult, proven by diagcloud.c on 2026-11-03); the overlay draws on
 * the Present thread. Shared state is behind rk_lock. */

#include <bcrypt.h>
#pragma comment(lib, "bcrypt.lib")
/* the sealing key lives in ranked_key.h, which packages do not ship (make_package copies only *.c); a build
   without it uses a dummy key, so its rank files and histories show as "seal broken" to everyone else */
#if defined(__has_include)
#if __has_include("ranked_key.h")
#include "ranked_key.h"
#define RK_HAVE_KEY 1
#endif
#endif
#ifndef RK_HAVE_KEY
static const uint8_t rk_key_raw[32] = {0};
#define RK_HAVE_KEY 0
#endif

#ifndef RK_SEASON
#define RK_SEASON "DZ-BT11"                 /* the package's latest booster; a new value starts a new season */
#endif
#define RK_BOARD_PREFIX "ranked-match-"
#define RK_MAX_MATCHES 2000                 /* per season, local and published */
#define RK_MAX_PAST 32                      /* old season summaries kept */
#define RK_REPLAYS 10                       /* ranked replays kept shared */
#define RK_START_RULE 1                     /* v10.6.51: a first start is 0 RP (user: "for this 1st rank reset everyone
                                               should start at 0"); 0 = rank files / histories of v10.6.49-50, whose
                                               first start took the save's RP: started again at 0, never adopted */
#define RK_RP_MAX 99999

enum { RK_WIN = 1, RK_LOSS = 2, RK_DRAW = 3, RK_ADJUST = 4 /* RP changed outside a fight: no win or loss */ };
/* how a fight ended = the game's eFightEndReason from MY side (strings at 0x140787d68): 1-7 win by damage, deck out,
   no vanguard, penalty, disconnect, time out, surrender; 8-14 lose by the same; 15 draw; + 16 = I left the fight
   (game closed or killed: the game's -25 penalty at the next online menu) */
#define RK_END_WIN_SURRENDER 7
#define RK_END_QUIT 16
#define RK_END_FLOOR 17                     /* RK_ADJUST: the game raised RP to its rank floor */

#pragma pack(push, 1)
typedef struct {                            /* one ranked fight, 128 bytes, same in the rank file and the history */
    uint64_t match_id;                      /* same value on both sides (rk_match_id) */
    uint64_t time;                          /* Unix seconds (UTC) at the end */
    uint64_t opp;                           /* opponent SteamID */
    char opp_name[40];                      /* UTF-8 at the time of the fight */
    uint8_t result;                         /* RK_WIN / RK_LOSS / RK_DRAW */
    uint8_t end;                            /* eFightEndReason (my side), RK_END_QUIT */
    uint8_t my_nation, opp_nation;          /* nation numbers as the game stores them (0xFF unknown) */
    uint16_t turns;
    uint16_t seconds;                       /* fight length, capped at 65535 */
    int32_t rp_before, rp_after;
    uint32_t my_cover, opp_cover;           /* cover card ids (0 unknown) */
    uint64_t replay;                        /* UGC handle of the shared replay, 0 = none */
    uint32_t flags;                         /* RK_MF_* */
    char rstamp[16];                        /* local replay file: Replays\<rstamp>_Ranked[-<rsuffix>].vgr */
    uint8_t rsuffix;                        /* 0 = none, else the "-N" replay.c added */
    uint8_t my_fighter, opp_fighter;        /* v10.6.102: the decks' Fighters (deck record +0x1EC), 0 = unknown */
    uint8_t pad[9];
} RkMatch;
#define RK_MF_REPLAY_LOCAL 2                /* this fight was recorded (rstamp / rsuffix name the file) */

/* v10.6.140: a player account's SteamID64 = universe 1 (public), account type 1 (individual), account number != 0.
   10.6.52-139 recorded other ids as the opponent: 0x0140... = an anonymous game server (the identity Steam gives the
   Ranked matchmaking host's socket), e.g. 90297517384302605. Such a row counts as "opponent not recorded". */
static int rk_sid_ok(uint64_t id)
{
    return (id >> 56) == 1 && ((id >> 52) & 0xF) == 1 && (uint32_t)id != 0;
}

typedef struct {                            /* an old season, 48 bytes */
    char season[16];
    int32_t final_rp, best_rp;
    uint32_t wins, losses, draws, matches;
    uint8_t pad[8];
} RkPast;

typedef struct {                            /* published history header, 96 bytes; then count RkMatch, then HMAC */
    char magic[4];                          /* "VGRH" */
    uint32_t version;                       /* 1 */
    uint64_t steamid;
    char season[16];
    char engine[16];
    int32_t rp, best_rp, start_rp;          /* now, best this season, after the season's reset */
    uint32_t wins, losses, draws;
    uint32_t count;
    uint64_t updated;                       /* Unix seconds */
    uint64_t pend_id;                       /* a ranked fight still in progress (or left by closing the game) */
    uint32_t start_rule;                    /* RK_START_RULE of the rank file it came from (0 = v10.6.49-50) */
} RkHistHead;

typedef struct {                            /* local rank file header; then count RkMatch, then HMAC */
    char magic[4];                          /* "VGRK" */
    uint32_t version;                       /* 1 */
    uint64_t steamid;
    char season[16];
    int32_t rp, best_rp, start_rp;
    uint32_t wins, losses, draws;
    uint32_t count;
    uint32_t past_n;
    RkPast past[RK_MAX_PAST];
    /* a ranked fight in progress: set at its start, cleared at its end; still set at start-up = a loss */
    uint64_t pend_id, pend_opp, pend_time;
    int32_t pend_rp_before, pend_rp_loss;
    char pend_name[40];
    uint8_t pend_my_nation, pend_opp_nation;
    uint8_t pend_my_fighter, pend_opp_fighter;   /* v10.6.102 (were padding) */
    uint32_t pend_my_cover, pend_opp_cover;
    uint32_t game_rp_seen;                  /* the save's RP when the engine last wrote it (edits show up) */
    uint32_t migrated;                      /* 1 once the first start set the RP (0 RP since v10.6.51) */
    uint32_t start_rule;                    /* RK_START_RULE when this file was started (0 = v10.6.49-50) */
    uint8_t pad[28];
} RkLocal;
#pragma pack(pop)

typedef char rk_check_match[sizeof(RkMatch) == 128 ? 1 : -1];
typedef char rk_check_past[sizeof(RkPast) == 48 ? 1 : -1];
typedef char rk_check_head[sizeof(RkHistHead) == 96 ? 1 : -1];

static CRITICAL_SECTION rk_lock;
static int rk_lock_ready;
static RkLocal rk_loc;                      /* under rk_lock */
static RkMatch *rk_matches;                 /* rk_loc.count records, under rk_lock */
static int rk_loaded;                       /* 1 = rk_loc is this player's (SteamID known) */
static int rk_test;                         /* self test: no Steam, no files outside g_rk_test_dir */
static char g_rk_test_dir[MAX_PATH];
static uint64_t rk_test_steamid;

static volatile DWORD rk_lock_tid;          /* the thread holding rk_lock and how deep (fault recovery, as replay.c) */
static int rk_lock_depth;
static void rk_lock_on(void)
{
    if (!rk_lock_ready) { InitializeCriticalSection(&rk_lock); rk_lock_ready = 1; }
    EnterCriticalSection(&rk_lock);
    rk_lock_tid = GetCurrentThreadId();
    rk_lock_depth++;
}
static void rk_lock_off(void)
{
    if (--rk_lock_depth <= 0) { rk_lock_depth = 0; rk_lock_tid = 0; }
    LeaveCriticalSection(&rk_lock);
}
/* a fault while drawing with rk_lock held would leave it held (the worker would then wait forever) */
static void rk_lock_release_mine(void)
{
    int n = 0;
    while (rk_lock_ready && rk_lock_tid == GetCurrentThreadId() && rk_lock_depth > 0 && n < 8) { rk_lock_off(); n++; }
    if (n) elog("ranked: overlay lock released after a fault (%d)", n);
}

static uint64_t rk_now(void)
{
    FILETIME ft;
    ULARGE_INTEGER u;
    GetSystemTimeAsFileTime(&ft);
    u.LowPart = ft.dwLowDateTime; u.HighPart = ft.dwHighDateTime;
    return u.QuadPart / 10000000ull - 11644473600ull;
}

/* ---- sealing: HMAC-SHA256 (Windows CNG) -------------------------------------------------------------------- */

static int rk_hmac(const void *data, size_t n, uint64_t steamid, uint8_t out[32])
{
    BCRYPT_ALG_HANDLE alg = NULL;
    BCRYPT_HASH_HANDLE h = NULL;
    uint8_t key[40];
    int ok = 0;
    /* the key is bound to the SteamID: a file copied from another player does not verify */
    memcpy(key, rk_key_raw, 32);
    memcpy(key + 32, &steamid, 8);
    if (BCryptOpenAlgorithmProvider(&alg, BCRYPT_SHA256_ALGORITHM, NULL, BCRYPT_ALG_HANDLE_HMAC_FLAG) == 0 &&
        BCryptCreateHash(alg, &h, NULL, 0, key, sizeof key, 0) == 0 &&
        BCryptHashData(h, (PUCHAR)data, (ULONG)n, 0) == 0 &&
        BCryptFinishHash(h, out, 32, 0) == 0)
        ok = 1;
    if (h) BCryptDestroyHash(h);
    if (alg) BCryptCloseAlgorithmProvider(alg, 0);
    SecureZeroMemory(key, sizeof key);
    return ok;
}

/* ---- Steam (flat API, looked up by name; only from the worker thread or after Steam is up) ------------------- */

typedef int32_t (*RkHUserFn)(void);
typedef void *(*RkIfaceFn)(void);
typedef uint64_t (*RkU64SelfFn)(void *self);
typedef uint8_t (*RkWriteFn)(void *rs, const char *name, const void *data, int32_t n);
typedef uint8_t (*RkNameOpFn)(void *rs, const char *name);
typedef uint64_t (*RkShareFn)(void *rs, const char *name);
typedef uint64_t (*RkDownFn)(void *rs, uint64_t handle, uint32_t priority);
typedef int32_t (*RkReadFn)(void *rs, uint64_t handle, void *data, int32_t n, uint32_t offset, int32_t action);
typedef uint8_t (*RkDoneFn)(void *u, uint64_t call, uint8_t *failed);
typedef uint8_t (*RkResultFn)(void *u, uint64_t call, void *data, int32_t n, int32_t id, uint8_t *failed);
typedef uint64_t (*RkFindFn)(void *us, const char *name, int32_t sort, int32_t display);
typedef uint64_t (*RkFindOnlyFn)(void *us, const char *name);
typedef uint64_t (*RkAttachFn)(void *us, uint64_t board, uint64_t ugc);
typedef uint64_t (*RkForUsersFn)(void *us, uint64_t board, uint64_t *ids, int32_t n);
typedef uint8_t (*RkEntryFn)(void *us, uint64_t entries, int32_t i, void *entry, int32_t *details, int32_t max);
typedef const char *(*RkPersonaFn)(void *fr, uint64_t id);
typedef uint8_t (*RkReqInfoFn)(void *fr, uint64_t id, uint8_t name_only);

static struct {
    int bound;
    void *rs, *ut, *us, *user, *fr;
    RkU64SelfFn steam_id;
    RkWriteFn write;
    RkNameOpFn exists, del;
    RkShareFn share;
    RkDownFn down;
    RkReadFn read;
    RkDoneFn done;
    RkResultFn result;
    RkFindFn find_or_create;
    RkAttachFn attach;
    RkForUsersFn for_users;
    RkEntryFn entry;
    RkPersonaFn persona;
    RkReqInfoFn req_info;
} rk_st;

#pragma pack(push, 8)                       /* Steam callback structs (VALVE_CALLBACK_PACK_LARGE on Windows) */
typedef struct { int32_t result; uint64_t file; char name[260]; } RkShareResult;                        /* 1307 */
typedef struct { int32_t result; uint64_t file; uint32_t app; int32_t size; char name[260]; uint64_t owner; } RkDownResult; /* 1317 */
typedef struct { uint64_t board; uint8_t found; } RkFindResult;                                          /* 1104 */
typedef struct { uint64_t board; uint64_t entries; int32_t count; } RkScoresResult;                       /* 1105 */
typedef struct { int32_t result; uint64_t board; } RkUgcSetResult;                                       /* 1111 */
typedef struct { uint64_t user; int32_t rank, score, details; uint64_t ugc; } RkEntry;                    /* LeaderboardEntry_t */
#pragma pack(pop)

static FARPROC rk_proc(const char *name)
{
    HMODULE m = rk_test ? NULL : GetModuleHandleA("steam_api64.dll");
    FARPROC p = m ? GetProcAddress(m, name) : NULL;
    if (!p && m) elog("ranked: steam_api64.dll has no %s", name);
    return p;
}

static int rk_steam_up(void)
{
    RkHUserFn h = (RkHUserFn)rk_proc("SteamAPI_GetHSteamUser");
    return h && h() != 0;
}

static int rk_bind(void)
{
    RkIfaceFn rs, ut, us, user, fr;
    if (rk_st.bound) return rk_st.bound > 0;
    if (!rk_steam_up()) return 0;
    rs = (RkIfaceFn)rk_proc("SteamAPI_SteamRemoteStorage_v016");
    ut = (RkIfaceFn)rk_proc("SteamAPI_SteamUtils_v010");
    us = (RkIfaceFn)rk_proc("SteamAPI_SteamUserStats_v012");
    user = (RkIfaceFn)rk_proc("SteamAPI_SteamUser_v023");
    fr = (RkIfaceFn)rk_proc("SteamAPI_SteamFriends_v017");
    rk_st.steam_id = (RkU64SelfFn)rk_proc("SteamAPI_ISteamUser_GetSteamID");
    rk_st.write = (RkWriteFn)rk_proc("SteamAPI_ISteamRemoteStorage_FileWrite");
    rk_st.exists = (RkNameOpFn)rk_proc("SteamAPI_ISteamRemoteStorage_FileExists");
    rk_st.del = (RkNameOpFn)rk_proc("SteamAPI_ISteamRemoteStorage_FileDelete");
    rk_st.share = (RkShareFn)rk_proc("SteamAPI_ISteamRemoteStorage_FileShare");
    rk_st.down = (RkDownFn)rk_proc("SteamAPI_ISteamRemoteStorage_UGCDownload");
    rk_st.read = (RkReadFn)rk_proc("SteamAPI_ISteamRemoteStorage_UGCRead");
    rk_st.done = (RkDoneFn)rk_proc("SteamAPI_ISteamUtils_IsAPICallCompleted");
    rk_st.result = (RkResultFn)rk_proc("SteamAPI_ISteamUtils_GetAPICallResult");
    rk_st.find_or_create = (RkFindFn)rk_proc("SteamAPI_ISteamUserStats_FindOrCreateLeaderboard");
    rk_st.attach = (RkAttachFn)rk_proc("SteamAPI_ISteamUserStats_AttachLeaderboardUGC");
    rk_st.for_users = (RkForUsersFn)rk_proc("SteamAPI_ISteamUserStats_DownloadLeaderboardEntriesForUsers");
    rk_st.entry = (RkEntryFn)rk_proc("SteamAPI_ISteamUserStats_GetDownloadedLeaderboardEntry");
    rk_st.persona = (RkPersonaFn)rk_proc("SteamAPI_ISteamFriends_GetFriendPersonaName");
    rk_st.req_info = (RkReqInfoFn)rk_proc("SteamAPI_ISteamFriends_RequestUserInformation");
    rk_st.rs = rs ? rs() : NULL;
    rk_st.ut = ut ? ut() : NULL;
    rk_st.us = us ? us() : NULL;
    rk_st.user = user ? user() : NULL;
    rk_st.fr = fr ? fr() : NULL;
    if (!rk_st.rs || !rk_st.ut || !rk_st.us || !rk_st.user || !rk_st.fr || !rk_st.steam_id || !rk_st.write ||
        !rk_st.exists || !rk_st.del || !rk_st.share || !rk_st.down || !rk_st.read || !rk_st.done || !rk_st.result ||
        !rk_st.find_or_create || !rk_st.attach || !rk_st.for_users || !rk_st.entry || !rk_st.persona || !rk_st.req_info) {
        elog("ranked: Steam interfaces missing, history publishing is off");
        rk_st.bound = -1;
        return 0;
    }
    rk_st.bound = 1;
    return 1;
}

static uint64_t rk_my_id(void)
{
    if (rk_test) return rk_test_steamid;
    return rk_bind() ? rk_st.steam_id(rk_st.user) : 0;
}

/* waits (worker thread only) up to secs for a call result; 1 = data filled */
static int rk_wait(uint64_t call, void *data, int32_t n, int32_t id, int secs, const char *what)
{
    int i;
    uint8_t failed = 0;
    if (!call) { elog("ranked: %s: no call", what); return 0; }
    for (i = 0; i < secs * 10; i++) {
        failed = 0;
        if (rk_st.done(rk_st.ut, call, &failed)) {
            failed = 0;
            if (rk_st.result(rk_st.ut, call, data, n, id, &failed) && !failed) return 1;
            elog("ranked: %s: result could not be read", what);
            return 0;
        }
        Sleep(100);
    }
    elog("ranked: %s: no answer after %d s", what, secs);
    return 0;
}

/* ---- the rank file (local, sealed) ------------------------------------------------------------------------ */

static const char *rk_folder(void)
{
    static char dir[MAX_PATH];
    char prof[MAX_PATH];
    DWORD n;
    if (g_rk_test_dir[0]) return g_rk_test_dir;
    if (dir[0]) return dir;
    n = GetEnvironmentVariableA("USERPROFILE", prof, MAX_PATH);
    if (!n || n >= MAX_PATH - 64) return NULL;
    _snprintf_s(dir, MAX_PATH, _TRUNCATE, "%s\\Saved Games\\VGDD2\\Ranked\\", prof);
    return dir;
}

static int rk_file_path(uint64_t steamid, char *path, size_t n)
{
    const char *d = rk_folder();
    if (!d || !steamid) return 0;
    CreateDirectoryA(d, NULL);
    _snprintf_s(path, n, _TRUNCATE, "%s%llu.dat", d, (unsigned long long)steamid);
    return 1;
}

/* writes rk_loc + rk_matches (caller holds rk_lock); temp file + rename, so a crash never leaves half a file */
static int rk_save_locked(void)
{
    char path[MAX_PATH], tmp[MAX_PATH + 8];
    uint8_t *buf, mac[32];
    size_t n;
    FILE *f = NULL;
    int ok = 0;
    if (!rk_loaded || !rk_file_path(rk_loc.steamid, path, sizeof path)) return 0;
    n = sizeof rk_loc + (size_t)rk_loc.count * sizeof(RkMatch);
    buf = (uint8_t *)malloc(n + 32);
    if (!buf) return 0;
    memcpy(buf, &rk_loc, sizeof rk_loc);
    if (rk_loc.count) memcpy(buf + sizeof rk_loc, rk_matches, (size_t)rk_loc.count * sizeof(RkMatch));
    if (rk_hmac(buf, n, rk_loc.steamid, mac)) {
        memcpy(buf + n, mac, 32);
        _snprintf_s(tmp, sizeof tmp, _TRUNCATE, "%s.tmp", path);
        if (fopen_s(&f, tmp, "wb") == 0 && f) {
            ok = fwrite(buf, 1, n + 32, f) == n + 32;
            ok = (fclose(f) == 0) && ok;
            ok = ok && MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH);
        }
    }
    free(buf);
    if (!ok) elog("ranked: could not write %s", path);
    return ok;
}

static void rk_fresh_locked(uint64_t steamid)
{
    free(rk_matches);
    rk_matches = NULL;
    memset(&rk_loc, 0, sizeof rk_loc);
    memcpy(rk_loc.magic, "VGRK", 4);
    rk_loc.version = 1;
    rk_loc.steamid = steamid;
    rk_loc.start_rule = RK_START_RULE;
    strcpy_s(rk_loc.season, sizeof rk_loc.season, RK_SEASON);
}

/* 1 = loaded and sealed right, 0 = no file, -1 = file there but broken / not sealed / another player's */
static void rk_terminate(RkMatch *m, uint32_t n)        /* strings from a file or a download */
{
    uint32_t i;
    for (i = 0; m && i < n; i++) { m[i].opp_name[sizeof m[i].opp_name - 1] = 0; m[i].rstamp[sizeof m[i].rstamp - 1] = 0; }
}

/* reads and checks a rank file (v10.6.128: split from rk_load_file_locked, also read by rk_early_rp on the game
   thread): 1 = sealed right (*out filled; *m = its fights, malloc'd, when m is given), 0 = no file,
   -1 = file there but broken / not sealed / another player's,
   -2 = could not be read just now (locked by another program...): try again later, never overwrite it */
static int rk_read_rank_file(uint64_t steamid, RkLocal *out, RkMatch **m, int quiet)
{
    char path[MAX_PATH];
    FILE *f = NULL;
    long sz;
    uint8_t *buf = NULL, mac[32];
    RkLocal h;
    int r = -1;
    DWORD attr, err;
    if (m) *m = NULL;
    if (!rk_file_path(steamid, path, sizeof path)) return -2;
    attr = GetFileAttributesA(path);
    if (attr == INVALID_FILE_ATTRIBUTES) {
        err = GetLastError();
        if (err == ERROR_FILE_NOT_FOUND || err == ERROR_PATH_NOT_FOUND) return 0;
        if (!quiet) elog("ranked: %s cannot be checked (error %lu), trying again later", path, err);
        return -2;
    }
    if (fopen_s(&f, path, "rb") != 0 || !f) {
        if (!quiet) elog("ranked: %s cannot be opened now, trying again later", path);
        return -2;
    }
    fseek(f, 0, SEEK_END);
    sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (sz >= (long)(sizeof h + 32) && sz <= (long)(sizeof h + 32 + RK_MAX_MATCHES * sizeof(RkMatch))) {
        buf = (uint8_t *)malloc((size_t)sz);
        if (!buf || fread(buf, 1, (size_t)sz, f) != (size_t)sz) r = -2;
        else {
            memcpy(&h, buf, sizeof h);
            if (!memcmp(h.magic, "VGRK", 4) && h.version == 1 && h.steamid == steamid && h.count <= RK_MAX_MATCHES &&
                (size_t)sz == sizeof h + (size_t)h.count * sizeof(RkMatch) + 32 && h.past_n <= RK_MAX_PAST &&
                rk_hmac(buf, (size_t)sz - 32, steamid, mac) && !memcmp(mac, buf + sz - 32, 32)) {
                h.season[sizeof h.season - 1] = 0;
                h.pend_name[sizeof h.pend_name - 1] = 0;
                if (m && h.count) {
                    *m = (RkMatch *)malloc((size_t)h.count * sizeof(RkMatch));
                    if (*m) { memcpy(*m, buf + sizeof h, (size_t)h.count * sizeof(RkMatch)); rk_terminate(*m, h.count); }
                    else h.count = 0;
                }
                *out = h;
                r = 1;
            }
        }
    }
    fclose(f);
    free(buf);
    if (!quiet && r == -1) elog("ranked: %s is broken or its seal does not match", path);
    if (!quiet && r == -2) elog("ranked: %s could not be read now, trying again later", path);
    return r;
}

/* 1 = loaded and sealed right, 0 = no file, -1 = file there but broken / not sealed / another player's,
   -2 = could not be read just now (locked by another program...): try again later, never overwrite it */
static int rk_load_file_locked(uint64_t steamid)
{
    RkLocal h;
    RkMatch *m = NULL;
    int r = rk_read_rank_file(steamid, &h, &m, 0);
    if (r == 1) {
        free(rk_matches);
        rk_matches = m;
        rk_loc = h;
    }
    return r;
}

static int rk_add_match_locked(const RkMatch *m)
{
    RkMatch *p;
    if (rk_loc.count >= RK_MAX_MATCHES) {            /* full: drop the oldest */
        memmove(rk_matches, rk_matches + 1, (size_t)(rk_loc.count - 1) * sizeof(RkMatch));
        rk_loc.count--;
    }
    p = (RkMatch *)realloc(rk_matches, (size_t)(rk_loc.count + 1) * sizeof(RkMatch));
    if (!p) return 0;
    rk_matches = p;
    rk_matches[rk_loc.count++] = *m;
    if (m->result == RK_WIN) rk_loc.wins++;
    else if (m->result == RK_LOSS) rk_loc.losses++;
    else if (m->result == RK_DRAW) rk_loc.draws++;
    return 1;
}

/* ---- published history (built from the rank file; parsed and checked from anyone's) ------------------------- */

static uint8_t *rk_hist_build_locked(size_t *len)
{
    RkHistHead h;
    size_t n = sizeof h + (size_t)rk_loc.count * sizeof(RkMatch);
    uint8_t *buf = (uint8_t *)malloc(n + 32);
    if (!buf) return NULL;
    memset(&h, 0, sizeof h);
    memcpy(h.magic, "VGRH", 4);
    h.version = 1;
    h.steamid = rk_loc.steamid;
    strcpy_s(h.season, sizeof h.season, rk_loc.season);
    strcpy_s(h.engine, sizeof h.engine, ENGINE_VERSION);
    h.rp = rk_loc.rp; h.best_rp = rk_loc.best_rp; h.start_rp = rk_loc.start_rp;
    h.wins = rk_loc.wins; h.losses = rk_loc.losses; h.draws = rk_loc.draws;
    h.count = rk_loc.count;
    h.updated = rk_now();
    h.pend_id = rk_loc.pend_id;
    h.start_rule = rk_loc.start_rule;
    memcpy(buf, &h, sizeof h);
    if (rk_loc.count) memcpy(buf + sizeof h, rk_matches, (size_t)rk_loc.count * sizeof(RkMatch));
    if (!rk_hmac(buf, n, h.steamid, buf + n)) { free(buf); return NULL; }
    *len = n + 32;
    return buf;
}

enum { RK_HIST_OK = 0, RK_HIST_BAD = 1, RK_HIST_SEAL = 2, RK_HIST_OWNER = 3 };

/* checks a downloaded history: layout, owner (= the leaderboard entry's SteamID) and seal.
   On RK_HIST_OK / RK_HIST_SEAL *head and *matches are filled (matches malloc'd, caller frees). */
static int rk_hist_parse(const uint8_t *buf, size_t n, uint64_t owner, RkHistHead *head, RkMatch **matches)
{
    RkHistHead h;
    uint8_t mac[32];
    int r = RK_HIST_OK;
    *matches = NULL;
    if (n < sizeof h + 32) return RK_HIST_BAD;
    memcpy(&h, buf, sizeof h);
    if (memcmp(h.magic, "VGRH", 4) || h.version != 1 || h.count > RK_MAX_MATCHES ||
        n != sizeof h + (size_t)h.count * sizeof(RkMatch) + 32)
        return RK_HIST_BAD;
    if (h.steamid != owner) return RK_HIST_OWNER;
    if (!rk_hmac(buf, n - 32, h.steamid, mac) || memcmp(mac, buf + n - 32, 32)) r = RK_HIST_SEAL;
    h.season[sizeof h.season - 1] = 0;
    h.engine[sizeof h.engine - 1] = 0;
    *head = h;
    if (h.count) {
        *matches = (RkMatch *)malloc((size_t)h.count * sizeof(RkMatch));
        if (!*matches) return RK_HIST_BAD;
        memcpy(*matches, buf + sizeof h, (size_t)h.count * sizeof(RkMatch));
        rk_terminate(*matches, h.count);
    }
    return r;
}

static void rk_cloud_name(char *out, size_t n, const char *season)
{
    _snprintf_s(out, n, _TRUNCATE, "vgdd2fan_%s_history.bin", season);
}

static void rk_board_name(char *out, size_t n)
{
    _snprintf_s(out, n, _TRUNCATE, "%s%s", RK_BOARD_PREFIX, RK_SEASON);
}

/* ---- viewing a player's history (worker fills, overlay reads; under rk_lock) --------------------------------- */

enum { RK_V_EMPTY = 0, RK_V_LOADING, RK_V_READY, RK_V_NONE, RK_V_ERROR };
enum { RK_C_WAIT = 0, RK_C_OK, RK_C_DISPUTED, RK_C_UNKNOWN };
#define RK_FLAGS 8                          /* v10.6.128: was 6 (7 kinds could already be found, + the board score) */

typedef struct {
    uint64_t id;                            /* whose history */
    uint32_t gen;                           /* bumped at every new request: a stale worker result is dropped */
    int state;                              /* RK_V_* */
    int seal;                               /* RK_HIST_* */
    int own;                                /* 1 = my own (from the rank file, not downloaded) */
    char name[48];
    RkHistHead head;
    RkMatch *m;
    int n;
    uint8_t *conf;                          /* RK_C_* per record */
    int confirming;                         /* 1 while opponents' histories are being checked */
    RkPast past[RK_MAX_PAST];               /* own view only */
    int past_n;
    int flags_n;
    char flag[RK_FLAGS][120];
    uint8_t flag_red[RK_FLAGS];
    int has_board;                          /* v10.6.128: 1 = board holds this player's score (downloaded view) */
    int32_t board;                          /* ... that score, checked against the history's RP */
} RkView;

static RkView rk_view;                      /* under rk_lock */
static volatile LONG rk_view_req;           /* rk_view.gen of the request the worker should do, 0 = none */
static char rk_status[160];                 /* last message for the panel (under rk_lock) */

static void rk_set_status(const char *fmt, ...)
{
    char b[160];
    va_list ap;
    va_start(ap, fmt);
    _vsnprintf_s(b, sizeof b, _TRUNCATE, fmt, ap);
    va_end(ap);
    rk_lock_on();
    strcpy_s(rk_status, sizeof rk_status, b);
    rk_lock_off();
    if (b[0]) elog("ranked: %s", b);
}

static void rk_view_clear_locked(void)
{
    free(rk_view.m);
    free(rk_view.conf);
    rk_view.m = NULL;
    rk_view.conf = NULL;
    rk_view.n = 0;
    rk_view.flags_n = 0;
    rk_view.past_n = 0;
    rk_view.confirming = 0;
    rk_view.has_board = 0;
    rk_view.board = 0;
    memset(&rk_view.head, 0, sizeof rk_view.head);
}

/* warning tags for win trading and edited data (on the view's own records + confirmations) */
static void rk_name(char *dst, size_t n, const char *src);   /* below, with the menus */

static void rk_flags_locked(RkView *v)
{
    int i, j, wins = 0, losses = 0, shortw = 0, surr = 0, disputed = 0, breaks = 0, best = 0, bestl = 0;
    const char *best_name = "", *bestl_name = "";
    v->flags_n = 0;
#define RK_FLAG(red, ...) do { if (v->flags_n < RK_FLAGS) { _snprintf_s(v->flag[v->flags_n], sizeof v->flag[0], _TRUNCATE, __VA_ARGS__); \
                                v->flag_red[v->flags_n++] = (uint8_t)(red); } } while (0)
    if (v->seal == RK_HIST_SEAL) RK_FLAG(1, "Seal broken: this history was edited outside the game");
    if (v->has_board && v->board != v->head.rp)       /* v10.6.128: the score did not come from this history */
        RK_FLAG(1, "The board shows %d RP, this sealed history %d RP", v->board, v->head.rp);
    if (!v->n && v->head.rp != v->head.start_rp) breaks++;   /* v10.6.128: points with no fight at all */
    for (i = 0; i < v->n; i++) {
        const RkMatch *m = &v->m[i];
        if (m->result == RK_WIN) {
            wins++;
            if (m->turns && m->turns <= 3) shortw++;
            if (m->end == RK_END_WIN_SURRENDER && m->turns <= 4) surr++;
        } else if (m->result == RK_LOSS) losses++;
        if (v->conf && v->conf[i] == RK_C_DISPUTED && m->result != RK_ADJUST) disputed++;
        if (i == 0 ? (v->n < RK_MAX_MATCHES && m->rp_before != v->head.start_rp)
                   : m->rp_before != v->m[i - 1].rp_after) breaks++;
    }
    if (v->n && v->head.rp != v->m[v->n - 1].rp_after) breaks++;
    for (i = 0; i < v->n; i++) {                  /* most wins / losses against one opponent */
        int w = 0, l = 0, seen = 0;
        if (v->m[i].result == RK_ADJUST || !rk_sid_ok(v->m[i].opp)) continue;   /* v10.6.140: game server ids too */
        for (j = 0; j < i; j++) if (v->m[j].opp == v->m[i].opp) { seen = 1; break; }
        if (seen) continue;
        for (j = i; j < v->n; j++)
            if (v->m[j].opp == v->m[i].opp) { if (v->m[j].result == RK_WIN) w++; else if (v->m[j].result == RK_LOSS) l++; }
        if (w > best) { best = w; best_name = v->m[i].opp_name; }
        if (l > bestl) { bestl = l; bestl_name = v->m[i].opp_name; }
    }
    if (disputed) RK_FLAG(1, "%d result%s not confirmed by the opponent's own history", disputed, disputed == 1 ? "" : "s");
    if (breaks) RK_FLAG(1, "Rank Points changed outside ranked fights (%d time%s)", breaks, breaks == 1 ? "" : "s");
    if (best >= 5 && best * 2 >= wins) {
        char nm[48];
        rk_name(nm, sizeof nm, best_name);
        RK_FLAG(0, "%d of %d wins against the same player (%s)", best, wins, nm[0] ? nm : "?");
    }
    if (bestl >= 5 && bestl * 2 >= losses) {
        char nm[48];
        rk_name(nm, sizeof nm, bestl_name);
        RK_FLAG(0, "%d of %d losses against the same player (%s)", bestl, losses, nm[0] ? nm : "?");
    }
    if (shortw >= 3 && shortw * 3 >= wins) RK_FLAG(0, "%d wins in 3 turns or less", shortw);
    if (surr >= 3) RK_FLAG(0, "%d opponents surrendered by turn 4", surr);
#undef RK_FLAG
}

/* ---- worker thread ----------------------------------------------------------------------------------------- */

static HANDLE rk_wake;                      /* auto-reset: something to do */
static volatile LONG rk_publish_req;        /* 1 = publish my history (+ replays) */
static volatile LONGLONG rk_publish_at;     /* GetTickCount64 not before which to publish */
static void rk_request_publish(int delay_ms);
static uint64_t rk_dl_ugc;                  /* replay download request (under rk_lock) */
static char rk_dl_name[64];
static volatile LONG rk_dl_seq;             /* v10.6.102: +1 when a download ended (logscreen.c watches it then) */
static volatile LONG rk_dl_ok;              /* 1 = the last one was saved */
static void rk_dl_end(int ok) { InterlockedExchange(&rk_dl_ok, ok); InterlockedIncrement(&rk_dl_seq); }
static uint64_t rk_board;                   /* season board handle (worker only) */

static int rk_get_board(void)
{
    char name[64];
    RkFindResult fr;
    if (rk_board) return 1;
    rk_board_name(name, sizeof name);
    memset(&fr, 0, sizeof fr);
    /* same sort (descending) and display (numeric) as the game's own FindOrCreateLeaderboard (0x140040c30) */
    if (!rk_wait(rk_st.find_or_create(rk_st.us, name, 2, 1), &fr, (int32_t)sizeof fr, 1104, 30, "find board") ||
        !fr.found || !fr.board) {
        elog("ranked: board %s not found", name);
        return 0;
    }
    rk_board = fr.board;
    return 1;
}

/* downloads a shared file by handle; returns malloc'd bytes (caller frees) or NULL */
static uint8_t *rk_fetch(uint64_t ugc, size_t *len, int max)
{
    RkDownResult dr;
    uint8_t *buf;
    int32_t got;
    memset(&dr, 0, sizeof dr);
    if (!rk_wait(rk_st.down(rk_st.rs, ugc, 0), &dr, (int32_t)sizeof dr, 1317, 60, "download") || dr.result != 1 ||
        dr.size <= 0 || dr.size > max)
        return NULL;
    buf = (uint8_t *)malloc((size_t)dr.size);
    if (!buf) return NULL;
    got = rk_st.read(rk_st.rs, ugc, buf, dr.size, 0, 2 /* k_EUGCRead_Close */);
    if (got != dr.size) { free(buf); return NULL; }
    *len = (size_t)got;
    return buf;
}

/* writes a Steam Cloud file and shares it; returns the share handle or 0 */
static uint64_t rk_put(const char *name, const void *data, size_t n)
{
    RkShareResult sr;
    if (!rk_st.write(rk_st.rs, name, data, (int32_t)n)) { elog("ranked: FileWrite %s failed", name); return 0; }
    memset(&sr, 0, sizeof sr);
    if (!rk_wait(rk_st.share(rk_st.rs, name), &sr, (int32_t)sizeof sr, 1307, 60, "share") || sr.result != 1) {
        elog("ranked: FileShare %s failed (%d)", name, sr.result);
        return 0;
    }
    return sr.file;
}

/* the entries (SteamID + attached history handle) of up to 100 players on the season board */
static int rk_ugc_ok(uint64_t h) { return h != 0 && h != ~0ull; }   /* Steam: all ones = nothing attached */

/* the entries (SteamID + attached history handle) of up to 100 players on the season board;
   -1 = Steam did not answer (not the same as "not on the board", 0) */
static int rk_entries(uint64_t *ids, int n, RkEntry *out)
{
    RkScoresResult sr;
    int i, got = 0;
    int32_t details[64];
    if (n <= 0) return 0;
    if (!rk_get_board()) return -1;
    memset(&sr, 0, sizeof sr);
    if (!rk_wait(rk_st.for_users(rk_st.us, rk_board, ids, n), &sr, (int32_t)sizeof sr, 1105, 60, "entries"))
        return -1;
    for (i = 0; i < sr.count && i < n; i++)
        if (rk_st.entry(rk_st.us, sr.entries, i, &out[got], details, 64)) got++;
    return got;
}

static void rk_cloud_replay_name(char *out, size_t n, uint64_t match_id)
{
    _snprintf_s(out, n, _TRUNCATE, "vgdd2fan_%s_%016llx.vgr", RK_SEASON, (unsigned long long)match_id);
}

static int rk_local_replay_path(const RkMatch *m, char *path, size_t n)
{
    const char *dir = rp_folder();
    if (!dir || !(m->flags & RK_MF_REPLAY_LOCAL) || !m->rstamp[0]) return 0;
    if (m->rsuffix) _snprintf_s(path, n, _TRUNCATE, "%s%.15s_Ranked-%d.vgr", dir, m->rstamp, m->rsuffix);
    else _snprintf_s(path, n, _TRUNCATE, "%s%.15s_Ranked.vgr", dir, m->rstamp);
    return 1;
}

static uint8_t *rk_read_file(const char *path, size_t *len, long max)
{
    FILE *f = NULL;
    long sz;
    uint8_t *buf = NULL;
    if (fopen_s(&f, path, "rb") != 0 || !f) return NULL;
    fseek(f, 0, SEEK_END);
    sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (sz > 0 && sz <= max && (buf = (uint8_t *)malloc((size_t)sz)) != NULL) {
        if (fread(buf, 1, (size_t)sz, f) != (size_t)sz) { free(buf); buf = NULL; }
        else *len = (size_t)sz;
    }
    fclose(f);
    return buf;
}

/* 1 = history shared and attached to my entry */
static int rk_do_publish(void)
{
    int i, first, count;
    uint64_t ugc;
    uint8_t *blob;
    size_t n = 0;
    char name[96];
    RkUgcSetResult us;
    int mig;
    if (!rk_loaded || !rk_get_board()) return 0;
    /* the first start's RP is set on the game thread (rk_game_sync): until then rk_loc is a fresh 0 RP file,
       and sharing it would let another PC (or this one, if the game closes first) take 0 RP from it (v10.6.50) */
    rk_lock_on();
    mig = rk_loc.migrated;
    rk_lock_off();
    if (!mig) { rk_request_publish(5000); return 1; }
    /* 1. replays: share the last RK_REPLAYS recorded fights, stop sharing older ones */
    rk_lock_on();
    first = (int)rk_loc.count - RK_REPLAYS;
    if (first < 0) first = 0;
    rk_lock_off();
    for (i = 0; ; i++) {
        RkMatch m;
        char path[MAX_PATH];
        uint8_t *rb;
        size_t rn = 0;
        int have;
        memset(&m, 0, sizeof m);
        rk_lock_on();
        have = i < (int)rk_loc.count;
        if (have) m = rk_matches[i];
        rk_lock_off();
        if (!have) break;
        rk_cloud_replay_name(name, sizeof name, m.match_id);
        if (i < first) {
            if (rk_ugc_ok(m.replay)) {
                rk_st.del(rk_st.rs, name);
                rk_lock_on();
                if (i < (int)rk_loc.count && rk_matches[i].match_id == m.match_id) rk_matches[i].replay = 0;
                rk_lock_off();
            }
            continue;
        }
        if (m.result == RK_ADJUST || rk_ugc_ok(m.replay) || !rk_local_replay_path(&m, path, sizeof path)) continue;
        rb = rk_read_file(path, &rn, 4 << 20);
        if (!rb) continue;
        ugc = rk_put(name, rb, rn);
        free(rb);
        if (!ugc) continue;
        rk_lock_on();
        if (i < (int)rk_loc.count && rk_matches[i].match_id == m.match_id) rk_matches[i].replay = ugc;
        rk_lock_off();
    }
    /* 2. the history itself */
    rk_lock_on();
    rk_save_locked();
    blob = rk_hist_build_locked(&n);
    count = (int)rk_loc.count;
    rk_lock_off();
    if (!blob) return 0;
    rk_cloud_name(name, sizeof name, RK_SEASON);
    ugc = rk_put(name, blob, n);
    free(blob);
    if (!ugc) return 0;
    /* 3. attach it to my entry on the season board (needs an entry: the game uploads it after a ranked fight) */
    memset(&us, 0, sizeof us);
    if (rk_wait(rk_st.attach(rk_st.us, rk_board, ugc), &us, (int32_t)sizeof us, 1111, 60, "attach") && us.result == 1) {
        elog("ranked: history published (%d fights, %zu bytes)", count, n);
        return 1;
    }
    elog("ranked: history shared but not attached (%d): no entry on the season board yet?", us.result);
    return 0;
}

/* own view: a copy of the rank file; other players: their published history */
/* one row of a player's history against the opponent's own history (oh / om, sealed OK):
   CONFIRMED = the opponent has this fight (same match id, else the same opponent with the opposite result ending within
   15 minutes; each of the opponent's rows confirms one fight), NO OPPONENT HISTORY when the opponent cannot have it
   yet (published before the fight ended, it is their unfinished fight, or it is older than all they keep),
   NOT CONFIRMED otherwise. used[] marks the opponent's rows already taken.
   v10.6.140: an opponent's row without a player id (0 or a game server id, 10.6.49-139 Ranked) still confirms: by the
   same match id (no SteamIDs in it since 10.6.140), else by the opposite result within 15 minutes. */
static int rk_confirm(const RkMatch *x, uint64_t id, const RkHistHead *oh, const RkMatch *om, uint8_t *used)
{
    int j, want = x->result == RK_WIN ? RK_LOSS : x->result == RK_LOSS ? RK_WIN : RK_DRAW;
    for (j = 0; j < (int)oh->count; j++)
        if (!used[j] && om[j].match_id == x->match_id && (om[j].opp == id || !rk_sid_ok(om[j].opp)) && om[j].result == want) {
            used[j] = 1; return RK_C_OK;
        }
    for (j = 0; j < (int)oh->count; j++) {
        int64_t dt = (int64_t)om[j].time - (int64_t)x->time;
        if (!used[j] && om[j].opp == id && om[j].result == want && dt > -900 && dt < 900) { used[j] = 1; return RK_C_OK; }
    }
    for (j = 0; j < (int)oh->count; j++) {      /* their row lost the id: the same fight by time and result */
        int64_t dt = (int64_t)om[j].time - (int64_t)x->time;
        if (!used[j] && !rk_sid_ok(om[j].opp) && om[j].result == want && om[j].result != RK_ADJUST && dt > -900 && dt < 900) {
            used[j] = 1; return RK_C_OK;
        }
    }
    if (oh->updated < x->time + 120 || (oh->pend_id && oh->pend_id == x->match_id) ||
        (oh->count >= RK_MAX_MATCHES && om && x->time < om[0].time))
        return RK_C_UNKNOWN;
    return RK_C_DISPUTED;
}

/* own view: a copy of the rank file; other players: their published history */
static void rk_do_view(uint32_t gen)
{
    uint64_t id, my, opps[100];
    static RkEntry e[100];
    RkHistHead h;
    RkMatch *m = NULL;
    uint8_t *buf;
    size_t n = 0;
    int r, i, j, k, nopp = 0, ne, own;
    int32_t board = -1;                         /* v10.6.128: the player's score on the board, -1 = not known */
    rk_lock_on();
    if (rk_view.gen != gen) { rk_lock_off(); return; }
    id = rk_view.id;
    my = rk_loaded ? rk_loc.steamid : 0;
    rk_view.state = RK_V_LOADING;
    own = id == my && rk_loaded;
    buf = own ? rk_hist_build_locked(&n) : NULL;
    rk_lock_off();
    memset(&h, 0, sizeof h);
    if (own) {
        r = buf ? rk_hist_parse(buf, n, id, &h, &m) : RK_HIST_BAD;
        free(buf);
    } else {
        int got = rk_entries(&id, 1, e);
        if (got > 0) board = e[0].score;
        if (got <= 0 || !rk_ugc_ok(e[0].ugc)) {
            rk_lock_on();
            if (rk_view.gen == gen) {
                rk_view.state = got < 0 ? RK_V_ERROR : RK_V_NONE;
                rk_view.has_board = board >= 0;           /* the panel says the points have no fights behind them */
                rk_view.board = board >= 0 ? board : 0;
            }
            rk_lock_off();
            if (got < 0) rk_set_status("Steam did not answer. Close and open the history to try again.");
            return;
        }
        buf = rk_fetch(e[0].ugc, &n, 1 << 20);
        r = buf ? rk_hist_parse(buf, n, id, &h, &m) : RK_HIST_BAD;
        free(buf);
        if (!buf) rk_set_status("The history could not be downloaded. Close and open it to try again.");
    }
    rk_lock_on();
    if (rk_view.gen != gen) { rk_lock_off(); free(m); return; }
    rk_view_clear_locked();
    if (r == RK_HIST_BAD || r == RK_HIST_OWNER) {
        rk_view.state = RK_V_ERROR;
        rk_lock_off();
        free(m);
        return;
    }
    rk_view.seal = r;
    rk_view.own = own;
    rk_view.has_board = board >= 0;
    rk_view.board = board >= 0 ? board : 0;
    rk_view.head = h;
    rk_view.m = m;
    rk_view.n = (int)h.count;
    rk_view.conf = (uint8_t *)calloc((size_t)(h.count ? h.count : 1), 1);
    if (own) {
        rk_view.past_n = (int)rk_loc.past_n;
        memcpy(rk_view.past, rk_loc.past, sizeof rk_view.past);
    }
    rk_view.confirming = 1;
    rk_view.state = RK_V_READY;
    rk_flags_locked(&rk_view);
    for (i = rk_view.n - 1; i >= 0 && nopp < 100; i--) {      /* opponents, newest fights first, each once */
        if (m[i].result == RK_ADJUST || !rk_sid_ok(m[i].opp)) continue;   /* v10.6.140: no lookup of game server ids */
        for (j = 0; j < nopp; j++) if (opps[j] == m[i].opp) break;
        if (j == nopp) opps[nopp++] = m[i].opp;
    }
    rk_lock_off();
    ne = nopp ? rk_entries(opps, nopp, e) : 0;
    for (k = 0; k < nopp; k++) {
        RkHistHead oh;
        RkMatch *om = NULL;
        uint8_t *used = NULL;
        int orr = RK_HIST_BAD, have = 0;
        memset(&oh, 0, sizeof oh);
        for (j = 0; j < ne; j++)
            if (e[j].user == opps[k] && rk_ugc_ok(e[j].ugc)) {
                uint8_t *ob = rk_fetch(e[j].ugc, &n, 1 << 20);
                if (ob) { orr = rk_hist_parse(ob, n, opps[k], &oh, &om); free(ob); }
                have = 1;
                break;
            }
        if (have && orr == RK_HIST_OK) used = (uint8_t *)calloc((size_t)(oh.count ? oh.count : 1), 1);
        rk_lock_on();
        if (rk_view.gen != gen) { rk_lock_off(); free(om); free(used); return; }
        for (i = rk_view.n - 1; i >= 0; i--) {
            const RkMatch *x = &rk_view.m[i];
            if (x->opp != opps[k] || x->result == RK_ADJUST) continue;
            rk_view.conf[i] = (uint8_t)(used ? rk_confirm(x, id, &oh, om, used) : RK_C_UNKNOWN);
        }
        rk_flags_locked(&rk_view);
        rk_lock_off();
        free(om);
        free(used);
    }
    rk_lock_on();
    if (rk_view.gen == gen) {
        for (i = 0; i < rk_view.n; i++) if (rk_view.conf[i] == RK_C_WAIT) rk_view.conf[i] = RK_C_UNKNOWN;
        rk_view.confirming = 0;
        rk_flags_locked(&rk_view);
    }
    rk_lock_off();
}

static void rk_do_replay_download(void)
{
    uint64_t ugc;
    char name[64], path[MAX_PATH];
    const char *dir = rp_folder();
    uint8_t *buf;
    size_t n = 0;
    FILE *f = NULL;
    rk_lock_on();
    ugc = rk_dl_ugc;
    strcpy_s(name, sizeof name, rk_dl_name);
    rk_dl_ugc = 0;
    rk_lock_off();
    if (!ugc || !dir) return;
    buf = rk_fetch(ugc, &n, 4 << 20);
    if (!buf) { rk_set_status("Could not download that replay (no longer shared?)."); rk_dl_end(0); return; }
    {   /* someone else's file: it must parse as a ranked replay (replay.c's bounds-checked parser) */
        RpReplay rr;
        char why[96];
        int ok = rp_load_mem(buf, n, &rr, why, sizeof why) && rr.h.kind == 1;
        rp_free(&rr);
        if (!ok) { free(buf); rk_set_status("That replay is not a ranked replay this game can read."); rk_dl_end(0); return; }
    }
    CreateDirectoryA(dir, NULL);
    _snprintf_s(path, sizeof path, _TRUNCATE, "%s%s", dir, name);
    if (fopen_s(&f, path, "wb") == 0 && f) {
        int ok = fwrite(buf, 1, n, f) == n;
        ok = (fclose(f) == 0) && ok;
        rk_set_status(ok ? "Replay saved: watch it in CPU FIGHT > REPLAYS." : "Could not save the replay.");
        rk_dl_end(ok);
    } else { rk_set_status("Could not save the replay."); rk_dl_end(0); }
    free(buf);
}

static int rk_publish_tries;                /* worker: attach retries left for the current change */
static void rk_do_checks(void);             /* v10.6.128 Ranking screen check (below, with the menus) */

static void rk_worker_body(void)
{
    uint32_t gen;
    int dl;
    if (!rk_bind()) return;
    gen = (uint32_t)InterlockedExchange(&rk_view_req, 0);
    if (gen) rk_do_view(gen);
    rk_lock_on();
    dl = rk_dl_ugc != 0;
    rk_lock_off();
    if (dl) rk_do_replay_download();
    if (rk_publish_req && GetTickCount64() >= (ULONGLONG)rk_publish_at) {
        if (InterlockedExchange(&rk_publish_req, 0) == 2) rk_publish_tries = 3;   /* a new request */
        if (!rk_do_publish() && rk_publish_tries-- > 0) {                        /* again in a minute, 3 times */
            InterlockedExchange64(&rk_publish_at, (LONGLONG)(GetTickCount64() + 60000));
            InterlockedCompareExchange(&rk_publish_req, 1, 0);
        }
    }
    rk_do_checks();
}

static int rk_startup(void);                /* rank file + season, once Steam is up (below); 0 = try again later */

static volatile LONG rk_stop;               /* (never set in the game; the thread ends with the process) */

static DWORD WINAPI rk_worker(LPVOID p)
{
    int started = 0, first = 1;
    ULONGLONG next_try = 0;
    (void)p;
    while (!rk_stop) {
        WaitForSingleObject(rk_wake, 1000);
        if (!started) {
            if (!rk_steam_up() || GetTickCount64() < next_try) continue;
            if (first) { Sleep(3000); first = 0; }     /* let the game's own Steam start-up settle */
            GUARDED("ranked start", started = rk_startup());
            rk_lock_release_mine();
            if (!started) { next_try = GetTickCount64() + 30000; continue; }
        }
        GUARDED("ranked worker", rk_worker_body());
        rk_lock_release_mine();
    }
    return 0;
}

static void rk_request_publish(int delay_ms)
{
    InterlockedExchange64(&rk_publish_at, (LONGLONG)(GetTickCount64() + (ULONGLONG)delay_ms));
    InterlockedExchange(&rk_publish_req, 2);            /* 2 = new: retries start again */
    if (rk_wake) SetEvent(rk_wake);
}

static void rk_request_view(uint64_t id, const char *name)
{
    uint32_t gen;
    rk_lock_on();
    rk_view_clear_locked();
    rk_view.id = id;
    rk_view.gen++;
    if (!rk_view.gen) rk_view.gen = 1;
    gen = rk_view.gen;
    rk_view.state = RK_V_LOADING;
    strcpy_s(rk_view.name, sizeof rk_view.name, name ? name : "");
    rk_status[0] = 0;
    rk_lock_off();
    InterlockedExchange(&rk_view_req, (LONG)gen);
    if (rk_wake) SetEvent(rk_wake);
}

static void rk_request_replay(uint64_t ugc, uint64_t match_id)
{
    rk_lock_on();
    rk_dl_ugc = ugc;
    _snprintf_s(rk_dl_name, sizeof rk_dl_name, _TRUNCATE, "shared_%016llx_Ranked.vgr", (unsigned long long)match_id);
    rk_lock_off();
    rk_set_status("Downloading the replay...");
    if (rk_wake) SetEvent(rk_wake);
}

/* ---- menus: the Ranking screen (menu::FightRanking) and the rank info screen (menu::RankFightInfo) ------------
 * Both updates are detoured (this only). The game reads the keyboard through DirectInput, so while the panel is
 * open the menu's update is skipped (as replay.c does for CPU FIGHT) and stays skipped until every key is up. */

typedef void (*RkMenuFn)(uint8_t *m);
typedef int32_t (*RkListSelFn)(void *list);
static RkMenuFn rk_rank_orig, rk_info_orig;
static RkListSelFn rk_list_selected;
static uint8_t *volatile rk_rank_menu, *volatile rk_info_menu;
static volatile ULONGLONG rk_rank_tick, rk_info_tick;
static volatile int rk_rank_idle, rk_info_idle;
static volatile int rk_panel, rk_hold;      /* panel open; menu held until the keys are up */
/* v10.6.52: the RANK FIGHT menu (menu::RankFight, through onlinefps.c of_rank_hold) shows MY HISTORY too */
static uint8_t *volatile rk_hub_menu;
static volatile ULONGLONG rk_hub_tick;
static volatile int rk_hub_idle;
enum { RK_SRC_RANKING = 1, RK_SRC_INFO, RK_SRC_HUB };
static volatile int rk_panel_src;           /* the screen the panel was opened on */
static int rk_overlay;                      /* overlay chained into deckfilter.c */
static struct {                             /* the Ranking screen's selected row (game thread writes, under rk_lock) */
    uint64_t id;
    int32_t rp, rank;
    char name[48];
} rk_sel;

/* ---- v10.6.128: Ranking screen check ------------------------------------------------------------------------
 * Every player listed on the Ranking screen: their score on the board against their own sealed history, checked by
 * the worker in the background (one board download for the whole list, then each history, the selected row first).
 * The selected row's finding shows under the HISTORY button. 2026-11-15 board audit (rankprobe.py): #1 sat at 3226 RP
 * with no fight and nothing published, and neither the screen nor the history said so (user: "Yes, both fixes"). */
enum { RK_K_NEW = 0, RK_K_ENTRY, RK_K_DONE };
enum { RK_VD_OK = 0, RK_VD_NOHIST, RK_VD_MISMATCH, RK_VD_SEAL, RK_VD_BAD, RK_VD_NOFIGHT };
#define RK_CHK_MAX 100                      /* one DownloadLeaderboardEntriesForUsers call */
typedef struct {
    uint64_t id, ugc;
    int32_t shown;                          /* RP on the Ranking screen row */
    int32_t board;                          /* RP from the board download */
    int32_t hist_rp;                        /* RP in their history */
    uint8_t state, verdict;                 /* RK_K_*, RK_VD_* */
} RkChk;
static RkChk rk_chk[RK_CHK_MAX];            /* under rk_lock */
static int rk_chk_n, rk_chk_pending;        /* rows; 1 = the worker has work */
static uint32_t rk_chk_gen;                 /* +1 whenever the listed players change */
static uint8_t *rk_chk_menu;                /* the Ranking screen the rows came from */
static ULONGLONG rk_chk_retry;              /* worker: no board download before this (Steam did not answer) */

/* what a history says about the board score (r = rk_hist_parse result) */
static int rk_chk_verdict(int r, int32_t board, const RkHistHead *h)
{
    if (r == RK_HIST_BAD || r == RK_HIST_OWNER) return RK_VD_BAD;
    if (r == RK_HIST_SEAL) return RK_VD_SEAL;
    if (h->rp != board) return RK_VD_MISMATCH;
    if (!h->count && h->rp != h->start_rp) return RK_VD_NOFIGHT;
    return RK_VD_OK;
}

static void rk_chk_text(int vd, int32_t board, int32_t hist, char *out, size_t n)
{
    switch (vd) {
    case RK_VD_NOHIST: _snprintf_s(out, n, _TRUNCATE, "No match history: %d RP not backed by any recorded ranked fight", board); break;
    case RK_VD_MISMATCH: _snprintf_s(out, n, _TRUNCATE, "Board %d RP, but their sealed match history says %d RP", board, hist); break;
    case RK_VD_SEAL: _snprintf_s(out, n, _TRUNCATE, "Their match history was edited outside the game (seal broken)"); break;
    case RK_VD_BAD: _snprintf_s(out, n, _TRUNCATE, "Their match history is unreadable or not theirs"); break;
    case RK_VD_NOFIGHT: _snprintf_s(out, n, _TRUNCATE, "%d RP with no ranked fight in their match history", hist); break;
    default: if (n) out[0] = 0; break;
    }
}

/* game thread, Ranking screen idle: the listed players (rows +0x85A8, next +8, SteamID +0x20, RP +0x18); a new
   screen or a changed list starts the checks again */
static void rk_chk_note_list(uint8_t *m)
{
    uint64_t ids[RK_CHK_MAX];
    int32_t rps[RK_CHK_MAX];
    int n = 0, i, same, count = *(int32_t *)(m + 0x859C);
    uint8_t *node = *(uint8_t **)(m + 0x85A8);
    while (node && n < count && n < RK_CHK_MAX) {
        ids[n] = *(uint64_t *)(node + 0x20);
        rps[n] = *(int32_t *)(node + 0x18);
        n++;
        node = *(uint8_t **)(node + 8);
    }
    rk_lock_on();
    same = m == rk_chk_menu && n == rk_chk_n;
    for (i = 0; same && i < n; i++) same = rk_chk[i].id == ids[i] && rk_chk[i].shown == rps[i];
    if (!same) {
        memset(rk_chk, 0, sizeof rk_chk);
        for (i = 0; i < n; i++) { rk_chk[i].id = ids[i]; rk_chk[i].shown = rk_chk[i].board = rps[i]; }
        rk_chk_n = n;
        rk_chk_menu = m;
        rk_chk_gen++;
        rk_chk_pending = n > 0;
    }
    rk_lock_off();
    if (!same && n > 0 && rk_wake) SetEvent(rk_wake);
}

/* the finding for one player (RK_VD_OK while unknown or still being checked) */
static int rk_chk_find_locked(uint64_t id, int32_t *board, int32_t *hist)
{
    int i;
    for (i = 0; id && i < rk_chk_n; i++)
        if (rk_chk[i].id == id) {
            if (rk_chk[i].state != RK_K_DONE) return RK_VD_OK;
            *board = rk_chk[i].board;
            *hist = rk_chk[i].hist_rp;
            return rk_chk[i].verdict;
        }
    return RK_VD_OK;
}

/* worker: one board download for the new rows, then histories (the selected row first) for up to 3 s a call */
static void rk_do_checks(void)
{
    static RkEntry e[RK_CHK_MAX];
    uint64_t ids[RK_CHK_MAX], id = 0, ugc = 0;
    int n = 0, i, k, got, pick, pending;
    int32_t board = 0;
    uint32_t gen;
    ULONGLONG t0 = GetTickCount64();
    rk_lock_on();
    pending = rk_chk_pending;
    gen = rk_chk_gen;
    for (i = 0; pending && i < rk_chk_n; i++) if (rk_chk[i].state == RK_K_NEW) ids[n++] = rk_chk[i].id;
    rk_lock_off();
    if (!pending) return;
    if (n) {
        if (t0 < rk_chk_retry) return;
        got = rk_entries(ids, n, e);
        if (got < 0) { rk_chk_retry = GetTickCount64() + 15000; return; }
        rk_lock_on();
        if (rk_chk_gen == gen)
            for (i = 0; i < rk_chk_n; i++) {
                if (rk_chk[i].state != RK_K_NEW) continue;
                rk_chk[i].state = RK_K_DONE;                    /* not on the board any more: nothing to say */
                for (k = 0; k < got; k++)
                    if (e[k].user == rk_chk[i].id) {
                        rk_chk[i].board = e[k].score;
                        rk_chk[i].ugc = e[k].ugc;
                        if (rk_ugc_ok(e[k].ugc)) rk_chk[i].state = RK_K_ENTRY;
                        else rk_chk[i].verdict = (uint8_t)(e[k].score > 0 ? RK_VD_NOHIST : RK_VD_OK);
                        break;
                    }
            }
        rk_lock_off();
    }
    while (GetTickCount64() - t0 < 3000 && !rk_view_req) {
        RkHistHead h;
        RkMatch *m = NULL;
        uint8_t *buf;
        size_t len = 0;
        int r;
        rk_lock_on();
        if (rk_chk_gen != gen) { rk_lock_off(); return; }      /* the list changed: the next call starts over */
        pick = -1;
        for (i = 0; i < rk_chk_n; i++)
            if (rk_chk[i].state == RK_K_ENTRY && (pick < 0 || rk_chk[i].id == rk_sel.id)) {
                pick = i;
                if (rk_chk[i].id == rk_sel.id) break;
            }
        if (pick < 0) rk_chk_pending = 0;                       /* all checked */
        else { id = rk_chk[pick].id; ugc = rk_chk[pick].ugc; board = rk_chk[pick].board; }
        rk_lock_off();
        if (pick < 0) return;
        memset(&h, 0, sizeof h);
        buf = rk_fetch(ugc, &len, 1 << 20);
        r = buf ? rk_hist_parse(buf, len, id, &h, &m) : -1;
        free(buf);
        free(m);
        rk_lock_on();
        if (rk_chk_gen == gen && rk_chk[pick].id == id) {
            rk_chk[pick].state = RK_K_DONE;
            rk_chk[pick].verdict = (uint8_t)(r < 0 ? RK_VD_OK : rk_chk_verdict(r, board, &h));   /* no download: no claim */
            rk_chk[pick].hist_rp = h.rp;
        }
        rk_lock_off();
    }
}

/* a player name for the overlay, kept in UTF-8 (v10.6.52: deckfilter.c draws any letters; before, everything but
   ASCII was one '?'): full-width ASCII folds to ASCII (the overlay's own font), control characters go, broken UTF-8
   becomes '?', and a name that does not fit is cut between two letters */
static void rk_name(char *dst, size_t n, const char *src)
{
    size_t o = 0, el, k;
    const unsigned char *s = (const unsigned char *)(src ? src : "");
    unsigned char enc[4];
    if (!n) return;
    while (*s) {
        unsigned c = *s, cp = '?', len = 1;
        if (c < 0x80) cp = c;
        else if ((c & 0xE0) == 0xC0 && (s[1] & 0xC0) == 0x80) { cp = ((c & 0x1F) << 6) | (s[1] & 0x3F); len = 2; }
        else if ((c & 0xF0) == 0xE0 && (s[1] & 0xC0) == 0x80 && (s[2] & 0xC0) == 0x80) {
            cp = ((c & 0x0F) << 12) | ((s[1] & 0x3F) << 6) | (s[2] & 0x3F); len = 3;
        } else if ((c & 0xF8) == 0xF0 && (s[1] & 0xC0) == 0x80 && (s[2] & 0xC0) == 0x80 && (s[3] & 0xC0) == 0x80) {
            cp = ((c & 0x07) << 18) | ((s[1] & 0x3F) << 12) | ((s[2] & 0x3F) << 6) | (s[3] & 0x3F); len = 4;
        }
        s += len;
        if ((len == 2 && cp < 0x80) || (len == 3 && cp < 0x800) || (len == 4 && cp < 0x10000) || cp > 0x10FFFF ||
            (cp >= 0xD800 && cp <= 0xDFFF)) cp = '?';                       /* overlong / surrogate / out of range */
        if (cp >= 0xFF01 && cp <= 0xFF5E) cp -= 0xFEE0;                      /* full-width ASCII */
        else if (cp == 0x3000) cp = ' ';
        if (cp < 32 || cp == 127 || (cp >= 0x80 && cp < 0xA0)) continue;
        if (cp < 0x80) { enc[0] = (unsigned char)cp; el = 1; }
        else if (cp < 0x800) { enc[0] = (unsigned char)(0xC0 | (cp >> 6)); enc[1] = (unsigned char)(0x80 | (cp & 0x3F)); el = 2; }
        else if (cp < 0x10000) {
            enc[0] = (unsigned char)(0xE0 | (cp >> 12)); enc[1] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F));
            enc[2] = (unsigned char)(0x80 | (cp & 0x3F)); el = 3;
        } else {
            enc[0] = (unsigned char)(0xF0 | (cp >> 18)); enc[1] = (unsigned char)(0x80 | ((cp >> 12) & 0x3F));
            enc[2] = (unsigned char)(0x80 | ((cp >> 6) & 0x3F)); enc[3] = (unsigned char)(0x80 | (cp & 0x3F)); el = 4;
        }
        if (o + el + 1 > n) break;
        for (k = 0; k < el; k++) dst[o++] = (char)enc[k];
    }
    dst[o] = 0;
}

/* v10.6.102 logscreen.c (included after this file): the history in the game's own Fighter Log screen */
static int ls_usable(void);
static int ls_waiting(void);
static int ls_covering(void);
static void ls_request(int src, const char *name);
static void ls_cancel_wait(void);
static int ls_host_frame(uint8_t *m, int src);
static int ls_rankfight_frame(uint8_t *m);
static ULONGLONG ls_wait_age(void);

/* the overlay shows nothing while the Fighter Log history fades in, runs or fades out */
static int rk_rank_visible(void) { return rk_overlay && !ls_covering() && rk_rank_menu && GetTickCount64() - rk_rank_tick < 250 && (rk_rank_idle || rk_panel || ls_waiting()); }
static int rk_info_visible(void) { return rk_overlay && !ls_covering() && rk_info_menu && GetTickCount64() - rk_info_tick < 250 && (rk_info_idle || rk_panel || ls_waiting()); }
static int rk_hub_visible(void) { return rk_overlay && !ls_covering() && rk_hub_menu && GetTickCount64() - rk_hub_tick < 250 && (rk_hub_idle || rk_panel || ls_waiting()); }
static int rk_visible(void) { return rk_rank_visible() || rk_info_visible() || rk_hub_visible(); }

static int rk_keys_down(void)
{
    static const int keys[] = {VK_RETURN, VK_ESCAPE, VK_SPACE, VK_BACK, VK_UP, VK_DOWN, VK_LEFT, VK_RIGHT,
                               VK_PRIOR, VK_NEXT, VK_F9, 'Y', 'Z', 'X', VK_LBUTTON, VK_RBUTTON};
    int i;
    for (i = 0; i < (int)(sizeof keys / sizeof keys[0]); i++)
        if (GetAsyncKeyState(keys[i]) & 0x8000) return 1;
    return 0;
}

static void rk_game_sync(void);             /* below: the save's RP = the sealed value */

/* menu::FightRanking update 0x14020fb40: notes the selected row (SteamID, name, RP) for the HISTORY button */
static int rk_rank_frame(uint8_t *m)
{
    int state = *(int32_t *)(m + 0x118), changing = *(uint8_t *)(m + 0x124), count = *(int32_t *)(m + 0x859C);
    rk_game_sync();
    rk_rank_menu = m;
    rk_rank_tick = GetTickCount64();
    rk_rank_idle = *(uint8_t *)(m + 0x108) && state == 4 && !changing && *(int32_t *)(m + 0x128) > 0 && count > 0;
    if (ls_host_frame(m, RK_SRC_RANKING)) return 1;
    if (rk_rank_idle) rk_chk_note_list(m);                  /* v10.6.128: check the listed players' points */
    if (rk_rank_idle && !rk_panel) {
        int32_t i = rk_list_selected(m + 0x7E00);
        uint8_t *n = *(uint8_t **)(m + 0x85A8);
        if (i < 0) i = 0;
        while (n && i-- > 0) n = *(uint8_t **)(n + 8);
        rk_lock_on();
        if (n) {
            rk_sel.id = *(uint64_t *)(n + 0x20);
            rk_sel.rp = *(int32_t *)(n + 0x18);
            rk_sel.rank = *(int32_t *)(n + 0x10);
            rk_name(rk_sel.name, sizeof rk_sel.name, *(const char **)(n + 0x30));
        } else rk_sel.id = 0;
        rk_lock_off();
    }
    if (rk_panel) return 1;
    if (rk_hold) {
        if (rk_keys_down()) return 1;
        rk_hold = 0;
    }
    return 0;
}

static void rk_rank_hook(uint8_t *m)
{
    int pause = 0;
    GUARDED("ranked ranking screen", pause = rk_rank_frame(m));
    rk_lock_release_mine();
    if (!pause) rk_rank_orig(m);
}

/* menu::RankFightInfo update 0x1402182b0: idle in state 1 (Back is its only input) */
static int rk_info_frame(uint8_t *m)
{
    rk_game_sync();
    rk_info_menu = m;
    rk_info_tick = GetTickCount64();
    rk_info_idle = *(uint8_t *)(m + 0x108) && *(int32_t *)(m + 0x118) == 1 && !*(uint8_t *)(m + 0x124);
    if (ls_host_frame(m, RK_SRC_INFO)) return 1;
    if (rk_panel) return 1;
    if (rk_hold) {
        if (rk_keys_down()) return 1;
        rk_hold = 0;
    }
    return 0;
}

static void rk_info_hook(uint8_t *m)
{
    int pause = 0;
    GUARDED("ranked info screen", pause = rk_info_frame(m));
    rk_lock_release_mine();
    if (!pause) rk_info_orig(m);
}

/* menu::RankFight (the RANK FIGHT menu: Ranked Fight / Leaderboards / deck / FIGHT), every frame through onlinefps.c
   (of_rank_hold): idle in state 3, its menu list. 1 = only its network pump runs (the panel is open over it, or a key
   is still down after closing); the Ranking and rank info screens are its children (state != 3 then). */
static int rk_hub_frame(uint8_t *m)
{
    rk_hub_menu = m;
    rk_hub_tick = GetTickCount64();
    rk_hub_idle = *(uint8_t *)(m + 0x108) && *(int32_t *)(m + 0x118) == 3 && !*(uint8_t *)(m + 0x124);
    if (ls_host_frame(m, RK_SRC_HUB)) { ls_rankfight_frame(m); return 1; }
    if (ls_rankfight_frame(m)) return 1;            /* after a replay from the history: network pump only */
    if (rk_panel) return rk_panel_src == RK_SRC_HUB;
    if (rk_hold && rk_panel_src == RK_SRC_HUB) {
        if (rk_keys_down()) return 1;
        rk_hold = 0;
    }
    return 0;
}

static int rk_hub_hold(uint8_t *m)
{
    int r = 0;
    __try { r = rk_hub_frame(m); } __except (EXCEPTION_EXECUTE_HANDLER) { r = 0; }
    rk_lock_release_mine();
    return r;
}

/* ---- the HISTORY panel --------------------------------------------------------------------------------------- */

#define RK_ROWS 6
enum { RK_HIT_OPEN = 0, RK_HIT_CLOSE, RK_HIT_PREV, RK_HIT_NEXT, RK_HIT_WATCH, RK_HIT_ROW, RK_HITS = RK_HIT_ROW + RK_ROWS };
static float rk_rect[RK_HITS][4];
static int rk_sel_row, rk_page, rk_press = -1;   /* rows are shown newest first: row r = record n-1-r */
static int rk_fake_mouse;
static float rk_fake_mx, rk_fake_my;

static int rk_in(const float *r, float x, float y) { return r[2] > r[0] && x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]; }

static int rk_hit(float x, float y)
{
    int i;
    for (i = 0; i < RK_HITS; i++) if (rk_in(rk_rect[i], x, y)) return i;
    return -1;
}

static int rk_mouse(float *x, float *y)
{
    if (rk_fake_mouse) { *x = rk_fake_mx; *y = rk_fake_my; return 1; }
    return df_mouse(x, y);
}

static void rk_open(void)
{
    uint64_t id = 0;
    char name[48] = "";
    if (rk_rank_visible()) {
        rk_lock_on();
        id = rk_sel.id;
        strcpy_s(name, sizeof name, rk_sel.name);
        rk_lock_off();
        rk_panel_src = RK_SRC_RANKING;
    } else if (rk_info_visible() || rk_hub_visible()) {
        rk_panel_src = rk_info_visible() ? RK_SRC_INFO : RK_SRC_HUB;
        rk_lock_on();
        id = rk_loaded ? rk_loc.steamid : 0;
        rk_lock_off();
        strcpy_s(name, sizeof name, "Your history");
        if (!id) rk_set_status("Your rank file is not loaded yet (Steam not ready?).");
    }
    if (!id) return;
    rk_sel_row = 0;
    rk_page = 0;
    rk_request_view(id, name);
    if (ls_usable()) { ls_request(rk_panel_src, name); return; }   /* v10.6.102: the game's Fighter Log screen */
    rk_panel = 1;
}

static void rk_close(void)
{
    rk_panel = 0;
    rk_hold = 1;
}

static int rk_view_n(void)
{
    int n;
    rk_lock_on();
    n = rk_view.state == RK_V_READY ? rk_view.n : 0;
    rk_lock_off();
    return n;
}

static void rk_move(int d)
{
    int n = rk_view_n(), s = rk_sel_row + d;
    if (n <= 0) return;
    if (s < 0) s = 0;
    if (s >= n) s = n - 1;
    rk_sel_row = s;
    rk_page = s / RK_ROWS;
}

static void rk_turn_page(int d)
{
    int n = rk_view_n(), pages = n > 0 ? (n + RK_ROWS - 1) / RK_ROWS : 1;
    rk_page = (rk_page + d + pages) % pages;
    rk_sel_row = rk_page * RK_ROWS;
}

static void rk_watch(void)
{
    uint64_t ugc = 0, mid = 0;
    rk_lock_on();
    if (rk_view.state == RK_V_READY && rk_sel_row >= 0 && rk_sel_row < rk_view.n) {
        const RkMatch *m = &rk_view.m[rk_view.n - 1 - rk_sel_row];
        ugc = rk_ugc_ok(m->replay) ? m->replay : 0;
        mid = m->match_id;
    }
    rk_lock_off();
    if (!ugc) { rk_set_status("No shared replay for this fight (only the last %d are shared).", RK_REPLAYS); return; }
    rk_request_replay(ugc, mid);
}

static void rk_click(int hit)
{
    if (hit == RK_HIT_OPEN) { if (!rk_panel && rk_visible()) rk_open(); }
    else if (hit == RK_HIT_CLOSE) rk_close();
    else if (hit == RK_HIT_PREV) rk_turn_page(-1);
    else if (hit == RK_HIT_NEXT) rk_turn_page(1);
    else if (hit == RK_HIT_WATCH) rk_watch();
    else if (hit >= RK_HIT_ROW && hit < RK_HIT_ROW + RK_ROWS) {
        int i = rk_page * RK_ROWS + (hit - RK_HIT_ROW);
        if (i < rk_view_n()) { if (i == rk_sel_row) rk_watch(); else rk_sel_row = i; }
    }
}

static int rk_on_message(UINT msg, WPARAM wp, LPARAM lp)     /* 1 = swallow */
{
    float x, y;
    int hit, sw;
    if (rk_panel && !rk_visible()) rk_panel = 0;            /* the screen went away */
    if (!rk_visible()) { rk_press = -1; return 0; }
    switch (msg) {
    case WM_INPUT: {
        RAWINPUT ri;
        UINT sz = sizeof ri;
        USHORT f;
        if (GetRawInputData((HRAWINPUT)lp, RID_INPUT, &ri, &sz, sizeof(RAWINPUTHEADER)) == (UINT)-1) return 0;
        if (ri.header.dwType != RIM_TYPEMOUSE) return 0;
        f = ri.data.mouse.usButtonFlags;
        if (rk_panel && (f & RI_MOUSE_WHEEL)) { rk_move((short)ri.data.mouse.usButtonData > 0 ? -1 : 1); return 1; }
        if (!(f & (RI_MOUSE_LEFT_BUTTON_DOWN | RI_MOUSE_LEFT_BUTTON_UP)))
            return rk_panel && (f & (RI_MOUSE_RIGHT_BUTTON_DOWN | RI_MOUSE_RIGHT_BUTTON_UP | RI_MOUSE_MIDDLE_BUTTON_DOWN | RI_MOUSE_MIDDLE_BUTTON_UP));
        if (ls_waiting()) return 1;
        hit = rk_mouse(&x, &y) ? rk_hit(x, y) : -1;
        if (f & RI_MOUSE_LEFT_BUTTON_DOWN) { rk_press = hit; return rk_panel || hit >= 0; }
        sw = rk_panel || rk_press >= 0;
        if (rk_press >= 0 && hit == rk_press) rk_click(hit);
        rk_press = -1;
        return sw;
    }
    case WM_LBUTTONDOWN: case WM_LBUTTONUP: case WM_LBUTTONDBLCLK:
    case WM_RBUTTONDOWN: case WM_RBUTTONUP: case WM_MOUSEWHEEL:
        return rk_panel || ls_waiting() || (msg != WM_MOUSEWHEEL && rk_mouse(&x, &y) && rk_hit(x, y) >= 0);
    case WM_KEYDOWN:
        if (GetForegroundWindow() != df_hwnd) return 0;
        if (ls_waiting()) {                                     /* the history is loading for the Fighter Log */
            if (wp == VK_ESCAPE || wp == VK_BACK || wp == 'X' || wp == VK_F9) ls_cancel_wait();
            return 1;
        }
        if (wp == VK_F9 || (wp == 'Y' && !rk_panel)) {
            if (!(lp & (1 << 30))) { if (rk_panel) rk_close(); else rk_open(); }
            return 1;
        }
        if (!rk_panel) return 0;
        switch (wp) {
        case VK_UP: rk_move(-1); break;
        case VK_DOWN: rk_move(1); break;
        case VK_LEFT: case VK_PRIOR: rk_turn_page(-1); break;
        case VK_RIGHT: case VK_NEXT: rk_turn_page(1); break;
        case VK_RETURN: case VK_SPACE: case 'Z': if (!(lp & (1 << 30))) rk_watch(); break;
        case VK_ESCAPE: case VK_BACK: case 'X': rk_close(); break;
        }
        return 1;
    case WM_KEYUP: case WM_CHAR:
        return rk_panel || ls_waiting();
    }
    return 0;
}

static void rk_box(float x0, float y0, float x1, float y1, uint32_t top, uint32_t bot, float w, uint32_t edge)
{
    float xy[8];
    xy[0] = x0; xy[1] = y0; xy[2] = x1; xy[3] = y0; xy[4] = x1; xy[5] = y1; xy[6] = x0; xy[7] = y1;
    df_rect(x0, y0, x1, y1, top, bot);
    if (w > 0) df_outline(xy, 4, w, edge);
}

static void rk_button(int id, float x0, float y0, float x1, float y1, const char *label, float th, int enabled,
                      int red, float mx, float my)
{
    int hot;
    rk_rect[id][0] = x0; rk_rect[id][1] = y0; rk_rect[id][2] = x1; rk_rect[id][3] = y1;
    hot = enabled && rk_in(rk_rect[id], mx, my);
    if (!enabled) rk_box(x0, y0, x1, y1, DF_RGBA(40, 42, 50, 230), DF_RGBA(24, 25, 30, 230), 1.2f, DF_RGBA(80, 84, 96, 255));
    else if (red) rk_box(x0, y0, x1, y1, hot ? DF_RGBA(236, 56, 56, 250) : DF_RGBA(200, 30, 36, 245),
                         hot ? DF_RGBA(150, 20, 24, 250) : DF_RGBA(112, 12, 16, 245), hot ? 2.0f : 1.4f,
                         hot ? DF_RGBA(255, 220, 220, 255) : DF_RGBA(255, 90, 90, 255));
    else rk_box(x0, y0, x1, y1, hot ? DF_RGBA(70, 76, 92, 245) : DF_RGBA(46, 50, 62, 240),
                hot ? DF_RGBA(30, 33, 42, 245) : DF_RGBA(18, 20, 26, 240), hot ? 2.0f : 1.4f,
                hot ? DF_RGBA(235, 238, 245, 255) : DF_RGBA(130, 136, 152, 255));
    df_text((x0 + x1) / 2, (y0 + y1) / 2 - th / 2, th, label, enabled ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(120, 124, 136, 255), 2);
    if (!enabled) memset(rk_rect[id], 0, sizeof rk_rect[id]);
}

static const char *rk_end_name(int e)
{
    switch (e) {
    case 1: case 8: return "damage";
    case 2: case 9: return "deck out";
    case 3: case 10: return "no vanguard";
    case 4: case 11: return "penalty";
    case 5: return "opponent disconnected";
    case 12: return "disconnected";
    case 6: case 13: return "time out";
    case 7: return "opponent surrendered";
    case 14: return "surrendered";
    case 15: return "draw";
    case RK_END_QUIT: return "left the fight";
    case RK_END_FLOOR: return "raised to the rank floor";
    default: return "ended";
    }
}

static const char *rk_nation_name(int n);   /* below, with the fight hooks */

static void rk_when(uint64_t t, char *out, size_t n)
{
    __time64_t tt = (__time64_t)t;
    struct tm lt;
    if (!t || _localtime64_s(&lt, &tt) != 0) { strcpy_s(out, n, "?"); return; }
    _snprintf_s(out, n, _TRUNCATE, "%04d-%02d-%02d  %02d:%02d", lt.tm_year + 1900, lt.tm_mon + 1, lt.tm_mday, lt.tm_hour, lt.tm_min);
}

static void rk_draw_open_button(float mx, float my)
{
    rk_button(RK_HIT_OPEN, 1620, 20, 1900, 72, rk_rank_visible() ? "HISTORY  (F9)" : "MY HISTORY  (F9)", 34, 1, 0, mx, my);
}

/* v10.6.128: under the HISTORY button, what the check found about the selected row's points (nothing when fine) */
static void rk_draw_check_line(void)
{
    char buf[160];
    int32_t board = 0, hist = 0;
    int vd;
    float w;
    if (!rk_rank_visible()) return;
    rk_lock_on();
    vd = rk_chk_find_locked(rk_sel.id, &board, &hist);
    rk_lock_off();
    if (vd == RK_VD_OK) return;
    rk_chk_text(vd, board, hist, buf, sizeof buf);
    w = df_text_w(buf, 26);
    rk_box(1900 - w - 36, 80, 1900, 122, DF_RGBA(96, 14, 18, 235), DF_RGBA(48, 6, 9, 235), 1.4f, DF_RGBA(255, 90, 90, 255));
    df_text(1882, 88, 26, buf, DF_RGBA(255, 220, 220, 255), 1);
}

static void rk_draw_panel(float mx, float my)
{
    char buf[256], when[40], name[48], status[160];
    float x0 = 150, x1 = 1770, y0 = 60, y1 = 1020, fy;
    int i, n, pages, page, sel, state, conf, fl;
    df_rect(0, 0, 1920, 1080, DF_RGBA(0, 0, 0, 170), DF_RGBA(0, 0, 0, 170));
    rk_box(x0, y0, x1, y1, DF_RGBA(26, 30, 42, 248), DF_RGBA(10, 12, 18, 248), 2.0f, DF_RGBA(150, 156, 172, 255));
    df_rect(x0 + 2, y0 + 2, x1 - 2, y0 + 78, DF_RGBA(150, 24, 30, 235), DF_RGBA(70, 8, 12, 235));
    rk_lock_on();
    state = rk_view.state;
    n = state == RK_V_READY ? rk_view.n : 0;
    strcpy_s(name, sizeof name, rk_view.name[0] ? rk_view.name : "Player");
    _snprintf_s(buf, sizeof buf, _TRUNCATE, "MATCH HISTORY  -  %s", name);
    df_text(x0 + 32, y0 + 12, 50, buf, DF_RGBA(255, 255, 255, 255), 0);
    if (state == RK_V_READY) {
        _snprintf_s(buf, sizeof buf, _TRUNCATE, "Season %s   %d RP (best %d)   %u W  %u L%s", rk_view.head.season,
                    rk_view.head.rp, rk_view.head.best_rp, rk_view.head.wins, rk_view.head.losses,
                    rk_view.confirming ? "   checking opponents..." : "");
        df_text(x1 - 32, y0 + 26, 28, buf, DF_RGBA(235, 210, 210, 255), 1);
    }
    /* warnings */
    fy = y0 + 92;
    if (state == RK_V_READY) {
        if (!rk_view.flags_n)
            df_text(x0 + 40, fy, 28, rk_view.confirming ? "Checking..." : "No warnings.",
                    rk_view.confirming ? DF_RGBA(170, 176, 190, 255) : DF_RGBA(120, 220, 140, 255), 0);
        for (fl = 0; fl < rk_view.flags_n && fl < 6; fl++)     /* 3 lines of room (the most serious come first) */
            df_text(x0 + 40 + (fl % 2) * 800, fy + (fl / 2) * 34, 28, rk_view.flag[fl],
                    rk_view.flag_red[fl] ? DF_RGBA(255, 96, 96, 255) : DF_RGBA(255, 210, 90, 255), 0);
        if (rk_view.own && rk_view.past_n) {
            const RkPast *p = &rk_view.past[rk_view.past_n - 1];
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "Last season %s: %d RP, %u W %u L", p->season, p->final_rp, p->wins, p->losses);
            df_text(x1 - 40, fy, 26, buf, DF_RGBA(170, 176, 190, 255), 1);
        }
    }
    fy += 3 * 34 + 8;
    if (state != RK_V_READY || n == 0) {
        const char *msg = state == RK_V_LOADING ? "Loading..." :
                          state == RK_V_NONE ? "This player has no published history this season." :
                          state == RK_V_ERROR ? "This player's history could not be read." :
                          "No ranked fights this season yet.";
        df_text((x0 + x1) / 2, 480, 38, msg, DF_RGBA(235, 238, 245, 255), 2);
        if (state == RK_V_NONE)
            df_text((x0 + x1) / 2, 534, 28, "Histories are published by the fan mod's engine after each ranked fight.",
                    DF_RGBA(170, 176, 190, 255), 2);
        if (state == RK_V_NONE && rk_view.has_board && rk_view.board > 0) {   /* v10.6.128 */
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "The %d RP on the board are not backed by any recorded ranked fight.",
                        rk_view.board);
            df_text((x0 + x1) / 2, 590, 30, buf, DF_RGBA(255, 96, 96, 255), 2);
        }
    }
    pages = n > 0 ? (n + RK_ROWS - 1) / RK_ROWS : 1;
    page = rk_page < pages ? rk_page : pages - 1;
    sel = rk_sel_row;
    for (i = 0; i < RK_ROWS; i++) {
        int k = page * RK_ROWS + i, hot, on;
        float ry0 = fy + i * 104, ry1 = ry0 + 96;
        const RkMatch *m;
        uint32_t rc;
        const char *res, *cf;
        memset(rk_rect[RK_HIT_ROW + i], 0, sizeof rk_rect[0]);
        if (k >= n) continue;
        m = &rk_view.m[n - 1 - k];
        conf = rk_view.conf ? rk_view.conf[n - 1 - k] : RK_C_WAIT;
        rk_rect[RK_HIT_ROW + i][0] = x0 + 24; rk_rect[RK_HIT_ROW + i][1] = ry0;
        rk_rect[RK_HIT_ROW + i][2] = x1 - 24; rk_rect[RK_HIT_ROW + i][3] = ry1;
        hot = rk_in(rk_rect[RK_HIT_ROW + i], mx, my);
        on = k == sel;
        rk_box(x0 + 24, ry0, x1 - 24, ry1,
               on ? DF_RGBA(96, 18, 24, 240) : hot ? DF_RGBA(52, 56, 68, 240) : DF_RGBA(32, 35, 44, 235),
               on ? DF_RGBA(28, 6, 9, 240) : DF_RGBA(12, 13, 18, 235), on ? 2.0f : 1.2f,
               on ? DF_RGBA(255, 52, 52, 255) : hot ? DF_RGBA(214, 218, 228, 255) : DF_RGBA(72, 78, 94, 255));
        res = m->result == RK_WIN ? "WIN" : m->result == RK_LOSS ? "LOSE" : m->result == RK_ADJUST ? "ADJUST" : "DRAW";
        rc = m->result == RK_WIN ? DF_RGBA(255, 214, 72, 255) : m->result == RK_LOSS ? DF_RGBA(120, 170, 255, 255) : DF_RGBA(200, 204, 214, 255);
        df_text(x0 + 44, ry0 + 8, 40, res, rc, 0);
        _snprintf_s(buf, sizeof buf, _TRUNCATE, "%+d RP", m->rp_after - m->rp_before);
        df_text(x0 + 300, ry0 + 14, 32, buf, rc, 1);
        rk_name(name, sizeof name, m->opp_name);
        if (m->result == RK_ADJUST) _snprintf_s(buf, sizeof buf, _TRUNCATE, "Rank Points: %s", rk_end_name(m->end));
        else _snprintf_s(buf, sizeof buf, _TRUNCATE, "vs %s", name[0] ? name : "?");
        df_text(x0 + 330, ry0 + 10, 36, buf, DF_RGBA(255, 255, 255, 255), 0);
        rk_when(m->time, when, sizeof when);
        df_text(x1 - 44, ry0 + 12, 30, when, DF_RGBA(200, 204, 214, 255), 1);
        if (m->result == RK_ADJUST)
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "%d -> %d RP", m->rp_before, m->rp_after);
        else if (m->end == RK_END_QUIT)
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "left the fight (game closed)     %s vs %s     %d -> %d RP",
                        rk_nation_name(m->my_nation), rk_nation_name(m->opp_nation), m->rp_before, m->rp_after);
        else
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "%u turn%s, %s, %um %02us     %s vs %s     %d -> %d RP%s", m->turns,
                        m->turns == 1 ? "" : "s", rk_end_name(m->end), m->seconds / 60, m->seconds % 60,
                        rk_nation_name(m->my_nation), rk_nation_name(m->opp_nation), m->rp_before, m->rp_after,
                        rk_ugc_ok(m->replay) ? "     replay" : "");
        df_text(x0 + 44, ry0 + 56, 26, buf, DF_RGBA(176, 182, 198, 255), 0);
        cf = m->result == RK_ADJUST ? "" : !rk_sid_ok(m->opp) ? "OPPONENT NOT RECORDED" :   /* 10.6.49-139 Ranked rows */
             conf == RK_C_OK ? "CONFIRMED" : conf == RK_C_DISPUTED ? "NOT CONFIRMED" :
             conf == RK_C_UNKNOWN ? "NO OPPONENT HISTORY" : "checking...";
        df_text(x1 - 44, ry0 + 56, 26, cf, conf == RK_C_OK ? DF_RGBA(120, 220, 140, 255) : conf == RK_C_DISPUTED ? DF_RGBA(255, 96, 96, 255)
                                                                                          : DF_RGBA(150, 154, 166, 255), 1);
    }
    {
        int can = sel >= 0 && sel < n && rk_ugc_ok(rk_view.m[n - 1 - sel].replay);
        rk_lock_off();
        status[0] = 0;
        rk_lock_on();
        strcpy_s(status, sizeof status, rk_status);
        rk_lock_off();
        if (status[0]) df_text(x0 + 32, y1 - 124, 28, status, DF_RGBA(255, 214, 90, 255), 0);
        memset(rk_rect[RK_HIT_PREV], 0, sizeof rk_rect[0]);
        memset(rk_rect[RK_HIT_NEXT], 0, sizeof rk_rect[0]);
        if (pages > 1) {
            rk_button(RK_HIT_PREV, x0 + 32, y1 - 86, x0 + 92, y1 - 30, "<", 40, 1, 0, mx, my);
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "%d / %d", page + 1, pages);
            df_text(x0 + 160, y1 - 80, 38, buf, DF_RGBA(255, 255, 255, 255), 2);
            rk_button(RK_HIT_NEXT, x0 + 228, y1 - 86, x0 + 288, y1 - 30, ">", 40, 1, 0, mx, my);
        }
        df_text(x0 + 320, y1 - 72, 26, "Up/Down: choose   Enter: get replay   Esc: close", DF_RGBA(140, 146, 162, 255), 0);
        rk_button(RK_HIT_WATCH, x1 - 470, y1 - 88, x1 - 220, y1 - 28, "GET REPLAY", 34, can, 1, mx, my);
        rk_button(RK_HIT_CLOSE, x1 - 200, y1 - 88, x1 - 32, y1 - 28, "CLOSE", 38, 1, 0, mx, my);
    }
}

static void rk_ui(void)
{
    float mx = -1000, my = -1000;
    memset(rk_rect, 0, sizeof rk_rect);
    if (!rk_mouse(&mx, &my)) mx = my = -1000;
    if (ls_waiting()) {                                         /* v10.6.102: loading for the Fighter Log screen */
        if (ls_wait_age() < 250) return;
        rk_box(760, 500, 1160, 580, DF_RGBA(26, 30, 42, 240), DF_RGBA(10, 12, 18, 240), 2.0f, DF_RGBA(150, 156, 172, 255));
        df_text(960, 522, 34, "Loading the history...", DF_RGBA(235, 238, 245, 255), 2);
    } else if (rk_panel) rk_draw_panel(mx, my);
    else { rk_draw_open_button(mx, my); rk_draw_check_line(); }
}

/* chained in front of replay.c's overlay (deckfilter.c has one extension slot) */
static int (*rk_prev_visible)(void);
static void (*rk_prev_ui)(void);
static int (*rk_prev_message)(UINT msg, WPARAM wp, LPARAM lp);
static int rk_ext_visible(void) { return rk_visible() || (rk_prev_visible && rk_prev_visible()); }
static void rk_ext_ui(void)
{
    if (rk_prev_ui && rk_prev_visible && rk_prev_visible()) rk_prev_ui();
    if (rk_visible()) GUARDED("ranked overlay", rk_ui());
    rk_lock_release_mine();
}
static int rk_ext_message(UINT msg, WPARAM wp, LPARAM lp)
{
    if (rk_on_message(msg, wp, lp)) return 1;
    return rk_prev_message ? rk_prev_message(msg, wp, lp) : 0;
}

/* ---- the game side: Rank Points, stats, the ranked fight -------------------------------------------------------
 * Every RP change goes through the setter 0x1402ccf60 (save, rp); its return address tells which path:
 *   fight result 0x14018be11 -> the game's change is applied to the SEALED value (delta), a history row is added;
 *   killed-game penalty (DSkillFight / FreeFight / RankFight / WorldFight) -> delta applied; a pending ranked
 *     fight becomes a "left the fight" loss in the history;
 *   WorldFight one-time floor fix 0x1402303ce -> delta applied;
 *   board reconcile (via 0x1402ccdd0) and anything else -> the sealed value is kept.
 * The upload 0x14005fa90 (rr, score) always sends the sealed value; after it the history is published.
 * Game data (flow.md / ranking_screen.md, 2026-11-03): save +0x40028 RP; stats object 0x1402d11a0: record 1 = best
 * rank (the RP floor), flag 50 = uploaded once, flag 4005 = RP change not confirmed by the board. */

typedef void (*RkSetterFn)(uint8_t *save, int32_t rp);
typedef void (*RkUploadFn)(uint8_t *rr, int32_t score);
typedef uint8_t *(*RkObjFn)(void);
typedef int32_t (*RkRankOfFn)(int32_t rp);
typedef int32_t (*RkStatGetFn)(uint8_t *stats, int32_t id);
typedef void (*RkStatSetFn)(uint8_t *stats, int32_t id, int32_t v);
typedef void (*RkFlagSetFn)(uint8_t *stats, int32_t id, uint8_t v);
static RkSetterFn rk_setter_orig;
static RkUploadFn rk_upload_orig;
static RkObjFn rk_save_get, rk_stats_get;
static RkRankOfFn rk_rank_of;
static RkStatGetFn rk_stat_get;
static RkStatSetFn rk_stat_set;
static RkFlagSetFn rk_flag_set;
static int rk_hooked;
static volatile LONG rk_season_apply;       /* worker -> game thread: set best rank / clear the upload flags */
static volatile LONG rk_publish_after_upload;   /* history changed: publish after the game's next upload */
static volatile LONG rk_resync;             /* v10.6.128 worker -> game thread: my board score is not my sealed RP */
static int rk_edit_logged;
static char rk_board_str[64];               /* "ranked-match-<season>" (the game's board name pointer points here) */

/* rank tiers = table fight_match (0x99) section 2 (0x14028cb50): rank r = first row whose top >= RP */
static const int32_t rk_tier_top[7] = {100, 500, 1000, 1500, 2000, 3000, 99999};
static int rk_tier(int32_t pts)
{
    int i;
    for (i = 0; i < 7; i++) if (pts <= rk_tier_top[i]) return i + 1;
    return 7;
}
static int32_t rk_tier_floor(int r) { return r <= 1 ? 0 : rk_tier_top[r - 2] + 1; }

/* season reset (user 2026-11-03: "high rank players lose a lot of RP and low rank players lose only a little"):
   a player of rank r goes to the floor of rank rk_reset_to[r] (never up); ranks 1-2 keep their points.
   rank:  1  2  3    4    5     6     7
   to:    -  -  3    3    4     4     5     e.g. 5000 RP -> 1501, 2500 -> 1001, 1800 -> 1001, 1200 -> 501, 700 -> 501 */
static const int rk_reset_to[8] = {0, 1, 2, 3, 3, 4, 4, 5};
static int32_t rk_reset_rp(int32_t pts)
{
    int r = rk_tier(pts);
    int32_t f;
    if (r <= 2) return pts;
    f = rk_tier_floor(rk_reset_to[r]);
    return pts < f ? pts : f;
}

static int32_t rk_clamp(int64_t v) { return v < 0 ? 0 : v > RK_RP_MAX ? RK_RP_MAX : (int32_t)v; }

static const char *rk_nation_name(int n)
{
    static const char *const names[] = {"?", "Dragon Empire", "Dark States", "Brandt Gate", "Keter Sanctuary",
                                        "Stoicheia", "Lyrical Monasterio", "Touken Ranbu", "Monster Strike",
                                        "Shaman King", "Record of Ragnarok", "United Sanctuary", "Star Gate",
                                        "Dark Zone", "Magallanica", "Zoo"};
    return n >= 0 && n < (int)(sizeof names / sizeof names[0]) ? names[n] : "?";
}

/* a deck's Fighter number as a byte (the game has 1-46, the fan mod 47-57); 0 = unknown */
static uint8_t rk_fighter_byte(int32_t f) { return (uint8_t)(f > 0 && f < 256 ? f : 0); }

/* the fight in progress (game thread) */
static struct {
    int active, ended;
    uint64_t match_id, opp, start_tick, end_tick;
    char opp_name[40];
    uint8_t my_nation, opp_nation, my_fighter, opp_fighter;
    uint32_t my_cover, opp_cover;
    int outcome, reason, turns;
    char rstamp[16];
    uint8_t rsuffix, have_replay;
} rk_cur;

static uint64_t rk_fnv(uint64_t h, const void *p, size_t n)
{
    const uint8_t *b = (const uint8_t *)p;
    while (n--) { h ^= *b++; h *= 0x100000001B3ull; }
    return h;
}

/* the same on both sides: every value comes in a pair (mine, the opponent's) and is hashed smaller first.
   v10.6.140: no SteamIDs in it any more. 10.6.52-139 hashed both, so a side that missed the opponent's id (0, or a
   game server id) got another match id than the other side; the seeds, Rank Points and both fighters' RNG states
   already make every fight's id unique, and both games see the same values. */
static uint64_t rk_match_id(uint32_t seed0, uint32_t seed1, int32_t rp0, int32_t rp1, const uint8_t *rng0, const uint8_t *rng1)
{
    uint64_t h = 0xCBF29CE484222325ull;
    uint32_t s[2];
    int32_t r[2];
    s[0] = seed0 < seed1 ? seed0 : seed1; s[1] = seed0 < seed1 ? seed1 : seed0;
    r[0] = rp0 < rp1 ? rp0 : rp1; r[1] = rp0 < rp1 ? rp1 : rp0;
    h = rk_fnv(h, s, sizeof s);
    h = rk_fnv(h, r, sizeof r);
    if (rng0 && rng1) {
        int c = memcmp(rng0, rng1, 36);
        h = rk_fnv(h, c <= 0 ? rng0 : rng1, 36);
        h = rk_fnv(h, c <= 0 ? rng1 : rng0, 36);
    }
    return h ? h : 1;
}

static void rk_wide_to_utf8(const uint16_t *w, int max, char *out, size_t n)
{
    wchar_t tmp[64];
    char big[256];
    int i;
    for (i = 0; i < max && i < 63 && w[i]; i++) tmp[i] = (wchar_t)w[i];
    tmp[i] = 0;
    if (WideCharToMultiByte(CP_UTF8, 0, tmp, -1, big, (int)sizeof big, NULL, NULL) <= 0) big[0] = 0;
    rk_name(out, n, big);                   /* cut between letters (v10.6.52: a long name used to come out empty) */
}

/* v10.6.140: the opponent's SteamID as the game itself has it. Before a Ranked fight the two games swap a 0x308-byte
   player info message (hub kind 1; exchange object at menu::RankFight +0x648: start 0x14037f4c0, send 0x14037ff10,
   +0x58 = the opponent's message). The message's +0x58 is a Fighter Log entry (0x2B0) whose +0 is the SENDER's own
   SteamID, so RankFight +0x6F8 = the opponent's account. 0x140216ad0 (RankFight state 11) copies that entry into the
   fight result (RankFight +0x9D0, entry at +0x68) and fight_result_history files it in the FIGHTER LOG, where every
   online fight shows the right player account (checked in the user's save 2026-11-16). menu = rk_hub_menu (onlinefps.c
   runs rk_hub_hold every RankFight frame, the fight's frames too); its vtable must be menu::RankFight's. */
#define RK_VT_RANKFIGHT   0x1407C2478
#define RK_RF_OPP_ENTRY   0x6F8              /* RankFight: the opponent's Fighter Log entry (+0 SteamID) */
#define RK_RF_RESULT      0x9D0              /* RankFight: the fight result, its entry at +0x68 */
static uint64_t rk_menu_opponent(const uint8_t *menu, uint64_t self)
{
    uint64_t id;
    if (!menu || (uintptr_t)menu < 0x10000 || *(const uintptr_t *)menu != (uintptr_t)RVA(RK_VT_RANKFIGHT)) return 0;
    id = *(const uint64_t *)(menu + RK_RF_OPP_ENTRY);
    if (!rk_sid_ok(id)) id = *(const uint64_t *)(menu + RK_RF_RESULT + 0x68);
    return rk_sid_ok(id) && id != self ? id : 0;
}

/* v10.6.140: the one other PLAYER account with a connected game link (netguard.c's list). In Ranked the matchmaking
   host's socket answers as an anonymous game server (0x0140...): ng_connected_peer gave the joining side that id and
   the host side 0 (its own loopback to that server + the opponent = two "other" accounts). Only individual ids count. */
static uint64_t rk_link_peer(uint64_t self)
{
    uint64_t found = 0;
    int i;
    for (i = 0; i < NG_PEERS; i++)
        if (ng_peer[i].tick && ng_peer[i].state == 3 && rk_sid_ok(ng_peer[i].id) && ng_peer[i].id != self) {
            if (found && found != ng_peer[i].id) return 0;
            found = ng_peer[i].id;
        }
    return found;
}

/* the opponent's SteamID for this fight, 0 = none to be found; *src says where it came from */
static uint64_t rk_find_opponent(const uint8_t *menu, ULONGLONG menu_age, const uint64_t *slot_ids, int32_t slot,
                                 uint64_t self, uint64_t *my, const char **src)
{
    uint64_t opp = menu_age < 30000 ? rk_menu_opponent(menu, self) : 0;
    *my = self;
    if (opp) { *src = "game's player info"; return opp; }
    if (slot_ids && (slot == 0 || slot == 1) && rk_sid_ok(slot_ids[1 - slot]) && slot_ids[1 - slot] != self) {
        if (rk_sid_ok(slot_ids[slot])) *my = slot_ids[slot];
        *src = "room client";
        return slot_ids[1 - slot];
    }
    opp = rk_link_peer(self);
    *src = opp ? "game link" : "none found";
    return opp;
}

/* replay.c fight setup detour, after the game set the fight up (and replay.c opened its recording) */
static void rk_fight_setup_body(uint8_t *g, int kind)
{
    uint8_t *me, *op, *cl, *f0, *f1, *menu;
    uint64_t ids[2] = {0, 0}, my = 0, opp = 0, self = 0;
    int32_t slot = -1;
    ULONGLONG age;
    const char *base, *src = "none found";
    memset(&rk_cur, 0, sizeof rk_cur);
    if (!rk_hooked || kind != 1 || !g || !rp_online(g)) return;
    me = g + 0x2D54;                         /* flat records: slot 0 = me, slot 1 = the opponent (on both sides) */
    op = g + 0x2D54 + 0x338;
    cl = *(uint8_t **)RVA(0x140BFD240);      /* SteamNetworkClient: SteamIDs per slot (filled in rooms, 0 in Ranked) */
    if (cl) {
        slot = *(int32_t *)(cl + 0x1F4);
        ids[0] = rm_member_id(cl, 0); ids[1] = rm_member_id(cl, 1);   /* v10.6.106: the table moved (bigrooms.c) */
    }
    rk_lock_on();
    if (rk_loaded) self = rk_loc.steamid;
    rk_lock_off();
    menu = rk_hub_menu;
    age = GetTickCount64() - rk_hub_tick;
    opp = rk_find_opponent(menu, age, cl ? ids : NULL, slot, self, &my, &src);
    f0 = rp_fighter(g, 0);
    f1 = rp_fighter(g, 1);
    rk_cur.match_id = rk_match_id(*(uint32_t *)(me + 0x0C), *(uint32_t *)(op + 0x0C), *(int32_t *)(me + 0x2AC),
                                  *(int32_t *)(op + 0x2AC), f0 ? f0 + 0xA18 : NULL, f1 ? f1 + 0xA18 : NULL);
    if (!opp)                                /* say what the sources held, for the next report */
        elog("ranked: no opponent SteamID (menu %p %llu ms ago, player info %llu, room %llu/%llu slot %d, link %llu)",
             (void *)menu, (unsigned long long)age,
             (unsigned long long)(menu && (uintptr_t)menu >= 0x10000 && *(const uintptr_t *)menu == (uintptr_t)RVA(RK_VT_RANKFIGHT)
                                  ? *(const uint64_t *)(menu + RK_RF_OPP_ENTRY) : 0),
             (unsigned long long)ids[0], (unsigned long long)ids[1], (int)slot, (unsigned long long)ng_connected_peer(self));
    rk_cur.opp = opp;
    rk_wide_to_utf8((const uint16_t *)(op + 0x280), 22, rk_cur.opp_name, sizeof rk_cur.opp_name);
    if (!rk_cur.opp_name[0]) rk_wide_to_utf8((const uint16_t *)(op + 0x264), 14, rk_cur.opp_name, sizeof rk_cur.opp_name);
    rk_cur.my_nation = (uint8_t)*(int32_t *)(me + 0x10 + 0x150);
    rk_cur.opp_nation = (uint8_t)*(int32_t *)(op + 0x10 + 0x150);
    rk_cur.my_cover = *(uint32_t *)(me + 0x10 + 0x1E8) & 0x7FFFFFFF;
    rk_cur.opp_cover = *(uint32_t *)(op + 0x10 + 0x1E8) & 0x7FFFFFFF;
    rk_cur.my_fighter = rk_fighter_byte(*(int32_t *)(me + 0x10 + 0x1EC));
    rk_cur.opp_fighter = rk_fighter_byte(*(int32_t *)(op + 0x10 + 0x1EC));
    rk_cur.start_tick = GetTickCount64();
    /* this fight's recording: Replays\<stamp>_Ranked[-N].vgr (replay.c) */
    base = rp_out ? strrchr(rp_out_path, '\\') : NULL;
    if (base && strlen(base + 1) >= 15 && strstr(base, "_Ranked")) {
        memcpy(rk_cur.rstamp, base + 1, 15);
        rk_cur.rstamp[15] = 0;
        if (base[1 + 15 + 7] == '-') rk_cur.rsuffix = (uint8_t)atoi(base + 1 + 15 + 8);
        rk_cur.have_replay = 1;
    }
    rk_cur.active = 1;
    rk_lock_on();
    if (rk_loaded) {                         /* pending: if the game is killed, the penalty becomes a history row */
        rk_loc.pend_id = rk_cur.match_id;
        rk_loc.pend_opp = opp;
        rk_loc.pend_time = rk_now();
        rk_loc.pend_rp_before = rk_loc.rp;
        strcpy_s(rk_loc.pend_name, sizeof rk_loc.pend_name, rk_cur.opp_name);
        rk_loc.pend_my_nation = rk_cur.my_nation;
        rk_loc.pend_opp_nation = rk_cur.opp_nation;
        rk_loc.pend_my_cover = rk_cur.my_cover;
        rk_loc.pend_opp_cover = rk_cur.opp_cover;
        rk_loc.pend_my_fighter = rk_cur.my_fighter;
        rk_loc.pend_opp_fighter = rk_cur.opp_fighter;
        rk_save_locked();
    }
    rk_lock_off();
    elog("ranked: fight %016llx vs %llu (%s); id from seeds %08x/%08x, SteamIDs %llu/%llu (%s), RP %d/%d, rng %016llx/%016llx",
         (unsigned long long)rk_cur.match_id, (unsigned long long)opp, rk_cur.opp_name, *(uint32_t *)(me + 0x0C),
         *(uint32_t *)(op + 0x0C), (unsigned long long)my, (unsigned long long)opp, src, *(int32_t *)(me + 0x2AC),
         *(int32_t *)(op + 0x2AC), (unsigned long long)(f0 ? rk_fnv(0xCBF29CE484222325ull, f0 + 0xA18, 36) : 0),
         (unsigned long long)(f1 ? rk_fnv(0xCBF29CE484222325ull, f1 + 0xA18, 36) : 0));
}

static void rk_fight_setup(uint8_t *g, int kind)
{
    __try { rk_fight_setup_body(g, kind); } __except (EXCEPTION_EXECUTE_HANDLER) { elog("ranked: fault at fight setup"); }
    rk_lock_release_mine();
}

/* replay.c fight end (fight state 4): outcome 2 = I won, 1 = I lost, 0 = draw */
static void rk_fight_end(uint8_t *g, int outcome)
{
    if (!rk_cur.active || rk_cur.ended || !g) return;
    rk_cur.ended = 1;
    rk_cur.outcome = outcome;
    rk_cur.reason = *(uint16_t *)(g + 0x33CE);   /* eFightEndReason, from my side */
    rk_cur.turns = *(int32_t *)(g + 0x33DC);
    rk_cur.end_tick = GetTickCount64();
    elog("ranked: fight %016llx ended: outcome %d, reason %d, turn %d", (unsigned long long)rk_cur.match_id, outcome,
         rk_cur.reason, rk_cur.turns);
}

static void rk_add_row_locked(int32_t before, int32_t after, int result, int end, uint64_t id, uint64_t opp,
                              const char *name, uint8_t myn, uint8_t opn, uint32_t myc, uint32_t opc, uint8_t myf,
                              uint8_t opf, int turns, uint64_t secs, const char *rstamp, uint8_t rsuffix)
{
    RkMatch m;
    memset(&m, 0, sizeof m);
    m.match_id = id;
    m.time = rk_now();
    m.opp = opp;
    strncpy_s(m.opp_name, sizeof m.opp_name, name ? name : "", _TRUNCATE);
    m.result = (uint8_t)result;
    m.end = (uint8_t)end;
    m.my_nation = myn; m.opp_nation = opn;
    m.turns = (uint16_t)(turns < 0 ? 0 : turns > 65535 ? 65535 : turns);
    m.seconds = (uint16_t)(secs > 65535 ? 65535 : secs);
    m.rp_before = before; m.rp_after = after;
    m.my_cover = myc; m.opp_cover = opc;
    m.my_fighter = myf; m.opp_fighter = opf;
    if (rstamp && rstamp[0]) {
        memcpy(m.rstamp, rstamp, 15);
        m.rsuffix = rsuffix;
        m.flags |= RK_MF_REPLAY_LOCAL;
    }
    rk_add_match_locked(&m);
}

/* end-reason codes kept as the game has them (eFightEndReason, my side) + 16 = left the fight (killed game) */

static int32_t rk_apply_delta_locked(int32_t game_old, int32_t game_new)
{
    int32_t before = rk_loc.rp, after = rk_clamp((int64_t)before + ((int64_t)game_new - game_old));
    rk_loc.rp = after;
    if (after > rk_loc.best_rp) rk_loc.best_rp = after;
    return after;
}

/* the value the setter really writes, by caller (ret = the call's return address in exe VAs) */
static int32_t rk_setter_value(uint64_t ret, int32_t old, int32_t pts)
{
    int32_t v = pts;
    rk_lock_on();
    if (rk_loaded && rk_loc.migrated) {
        if (ret == 0x14018BE11) {                                   /* ranked fight result */
            int32_t before = rk_loc.rp;
            v = rk_apply_delta_locked(old, pts);
            if (rk_cur.active && rk_cur.ended) {
                int res = rk_cur.outcome == 2 ? RK_WIN : rk_cur.outcome == 1 ? RK_LOSS : RK_DRAW;
                rk_add_row_locked(before, v, res, rk_cur.reason, rk_cur.match_id, rk_cur.opp, rk_cur.opp_name,
                                  rk_cur.my_nation, rk_cur.opp_nation, rk_cur.my_cover, rk_cur.opp_cover,
                                  rk_cur.my_fighter, rk_cur.opp_fighter, rk_cur.turns,
                                  (rk_cur.end_tick - rk_cur.start_tick) / 1000, rk_cur.have_replay ? rk_cur.rstamp : NULL,
                                  rk_cur.rsuffix);
            } else {
                rk_add_row_locked(before, v, pts > old ? RK_WIN : pts < old ? RK_LOSS : RK_DRAW, 0, rk_loc.pend_id,
                                  rk_loc.pend_opp, rk_loc.pend_name, rk_loc.pend_my_nation, rk_loc.pend_opp_nation,
                                  rk_loc.pend_my_cover, rk_loc.pend_opp_cover, rk_loc.pend_my_fighter,
                                  rk_loc.pend_opp_fighter, 0, 0, NULL, 0);
            }
            rk_loc.pend_id = 0;
            memset(&rk_cur, 0, sizeof rk_cur);
            rk_save_locked();
            InterlockedExchange(&rk_publish_after_upload, 1);
            elog("ranked: result %d -> %d RP (game %d -> %d)", before, v, old, pts);
        } else if (ret == 0x140208BF5 || ret == 0x14020D3A5 || ret == 0x140216005 || ret == 0x14022EAB8) {
            int32_t before = rk_loc.rp;                             /* killed game: -25 at the next online menu */
            v = rk_apply_delta_locked(old, pts);
            if (rk_loc.pend_id)                                     /* the fight it belongs to: a loss */
                rk_add_row_locked(before, v, RK_LOSS, RK_END_QUIT, rk_loc.pend_id, rk_loc.pend_opp, rk_loc.pend_name,
                                  rk_loc.pend_my_nation, rk_loc.pend_opp_nation, rk_loc.pend_my_cover,
                                  rk_loc.pend_opp_cover, rk_loc.pend_my_fighter, rk_loc.pend_opp_fighter, 0, 0, NULL, 0);
            else if (v != before)                                   /* no fight known (killed while loading): keep the chain */
                rk_add_row_locked(before, v, RK_ADJUST, RK_END_QUIT, 0, 0, "", 0xFF, 0xFF, 0, 0, 0, 0, 0, 0, NULL, 0);
            rk_loc.pend_id = 0;
            InterlockedExchange(&rk_publish_after_upload, 1);
            rk_save_locked();
            elog("ranked: left-fight penalty %d -> %d RP", before, v);
        } else if (ret == 0x1402303CE) {                            /* WorldFight floor fix (flag 600, once) */
            int32_t before = rk_loc.rp;
            v = rk_apply_delta_locked(old, pts);
            if (v != before) {
                rk_add_row_locked(before, v, RK_ADJUST, RK_END_FLOOR, 0, 0, "", 0xFF, 0xFF, 0, 0, 0, 0, 0, 0, NULL, 0);
                InterlockedExchange(&rk_publish_after_upload, 1);
            }
            rk_save_locked();
        } else {
            v = rk_loc.rp;                                          /* board reconcile / anything else */
        }
    }
    rk_lock_off();
    return v;
}

static void rk_setter_hook(uint8_t *save, int32_t pts)
{
    uint64_t ret = (uint64_t)(uintptr_t)_ReturnAddress() - (uint64_t)(uintptr_t)g_base + 0x140000000ull;
    int32_t v = pts;
    __try {
        v = rk_setter_value(ret, *(int32_t *)(save + 0x40028), pts);
    } __except (EXCEPTION_EXECUTE_HANDLER) { rk_lock_release_mine(); elog("ranked: fault in the RP setter"); v = pts; }
    rk_setter_orig(save, v);
}

/* v10.6.128: what an upload sends before the ranked start-up is done (the worker has not read my rank file yet, or
   the first start is not made): the sealed rank file's RP when that file is started (after this season's reset if
   it is from an older season), else 0 (a first start is 0 RP; a lost file comes back from the published history
   and is uploaded again then). NEVER the save's value: until v10.6.127 it went through here, so a player who
   reached an online menu before the start-up put the plain game's rank (or an edited save) on the season board
   (2026-11-15 board audit, rankprobe.py: #1 at 3226 RP with no fight and no history, 3231 on the plain board). */
static int32_t rk_early_rp(void)
{
    RkLocal h;
    uint64_t me = rk_my_id();
    if (!me || rk_read_rank_file(me, &h, NULL, 1) != 1 || !h.migrated || h.start_rule < RK_START_RULE) return 0;
    return strcmp(h.season, RK_SEASON) ? rk_reset_rp(h.rp) : h.rp;
}

/* the RP an upload sends: the sealed value once the start-up is done (*ready = 1), else rk_early_rp() */
static int32_t rk_upload_value(int *ready)
{
    int32_t s = -1;
    rk_lock_on();
    if (rk_loaded && rk_loc.migrated) s = rk_loc.rp;
    rk_lock_off();
    *ready = s >= 0;
    return s >= 0 ? s : rk_early_rp();
}

static void rk_upload_hook(uint8_t *rr, int32_t score)
{
    int32_t s = 0;
    int loaded = 0;
    __try {
        s = rk_upload_value(&loaded);
    } __except (EXCEPTION_EXECUTE_HANDLER) { rk_lock_release_mine(); s = 0; loaded = 0; }   /* never the save's value */
    if (!loaded) elog("ranked: upload before the ranked start-up is done: %d RP (the save had %d)", s, score);
    else if (s != score) elog("ranked: upload %d RP (the save had %d)", s, score);
    rk_upload_orig(rr, s);
    /* after the score is in: (re)attach the history (an upload may drop the attachment) */
    if (loaded) { InterlockedExchange(&rk_publish_after_upload, 0); rk_request_publish(10000); }
}

/* game thread, every online menu frame (onlinefps.c task hooks) + the Ranking / rank info screens:
   first-run migration, a new season's game-side reset, and the save's RP kept equal to the sealed value */
static void rk_game_sync_body(void)
{
    uint8_t *save, *stats;
    int32_t have, want = -1, mig = 0;
    if (!rk_hooked || !rk_loaded) return;
    save = rk_save_get();
    stats = rk_stats_get();
    if (!save || !stats) return;
    have = *(int32_t *)(save + 0x40028);
    rk_lock_on();
    if (!rk_loc.migrated) {
        /* first start with this engine: 0 RP whatever the save had (v10.6.51; the first season starts everyone at 0) */
        rk_loc.rp = rk_loc.best_rp = rk_loc.start_rp = 0;
        rk_loc.start_rule = RK_START_RULE;
        strcpy_s(rk_loc.season, sizeof rk_loc.season, RK_SEASON);
        rk_loc.migrated = 1;
        rk_save_locked();
        mig = 1;
        InterlockedExchange(&rk_season_apply, 1);
        elog("ranked: first start: 0 RP (the save had %d)", have);
    }
    if (rk_loc.migrated) want = rk_loc.rp;
    rk_lock_off();
    (void)mig;
    if (want < 0) return;
    if (InterlockedExchange(&rk_season_apply, 0)) {
        rk_setter_orig(save, want);
        rk_stat_set(stats, 1, rk_rank_of(want));     /* best rank = the reset rank (the RP floor follows it) */
        rk_flag_set(stats, 50, 0);                   /* not uploaded yet: the next Ranked menu creates the entry */
        rk_flag_set(stats, 4005, 0);
        InterlockedExchange(&rk_publish_after_upload, 1);
        elog("ranked: season %s: %d RP, best rank %d", RK_SEASON, want, rk_rank_of(want));
    } else if (have != want) {
        if (!rk_edit_logged++) elog("ranked: the save had %d RP, the rank file %d: the rank file wins", have, want);
        rk_setter_orig(save, want);
    }
    if (InterlockedExchange(&rk_resync, 0)) {
        /* v10.6.128: my board entry differs from the sealed RP: the next Ranked menu uploads again (the hook sends
           the sealed value), as after a season start */
        rk_flag_set(stats, 50, 0);
        rk_flag_set(stats, 4005, 0);
        elog("ranked: my board entry is uploaded again at the next Ranked menu (%d RP)", want);
    }
}

static void rk_game_sync(void)
{
    __try { rk_game_sync_body(); } __except (EXCEPTION_EXECUTE_HANDLER) { elog("ranked: fault in the RP sync"); }
    rk_lock_release_mine();
}

/* worker, once Steam is up: my rank file, a new season, my own published history */
/* my own published history of this season (another PC may have played since): 1 = got one (head/m filled),
   0 = none published, -1 = Steam did not answer; *board = my score on the season board, -1 = no entry (v10.6.128) */
static int rk_own_cloud(uint64_t me, RkHistHead *head, RkMatch **m, int32_t *board)
{
    RkEntry e;
    uint8_t *buf;
    size_t n = 0;
    int got = rk_entries(&me, 1, &e), r;
    *m = NULL;
    *board = -1;
    if (got < 0) return -1;
    if (got > 0) *board = e.score;
    if (got == 0 || !rk_ugc_ok(e.ugc)) return 0;
    buf = rk_fetch(e.ugc, &n, 1 << 20);
    if (!buf) return -1;
    r = rk_hist_parse(buf, n, me, head, m);
    free(buf);
    if (r != RK_HIST_OK || strcmp(head->season, RK_SEASON) != 0) { free(*m); *m = NULL; return 0; }
    return 1;
}

static void rk_adopt_locked(const RkHistHead *h, RkMatch *m)     /* takes m */
{
    free(rk_matches);
    rk_matches = m;
    strcpy_s(rk_loc.season, sizeof rk_loc.season, RK_SEASON);
    rk_loc.rp = h->rp; rk_loc.best_rp = h->best_rp; rk_loc.start_rp = h->start_rp;
    rk_loc.wins = h->wins; rk_loc.losses = h->losses; rk_loc.draws = h->draws;
    rk_loc.count = h->count;
    rk_loc.pend_id = 0;
    rk_loc.migrated = 1;
    rk_loc.start_rule = h->start_rule;
}

/* worker, once Steam is up: my rank file, a new season, the first start. 0 = try again later (nothing decided) */
static int rk_startup(void)
{
    uint64_t me = rk_my_id();
    RkHistHead ch;
    RkMatch *cm = NULL;
    int r, cloud;
    int32_t board = -1;
    if (!me) { elog("ranked: no SteamID yet"); return 0; }
    memset(&ch, 0, sizeof ch);
    rk_lock_on();
    r = rk_load_file_locked(me);
    rk_lock_off();
    if (r == -2) return 0;
    cloud = rk_own_cloud(me, &ch, &cm, &board);
    rk_lock_on();
    if (r == 1 && rk_loc.start_rule < RK_START_RULE) {
        /* a rank file of v10.6.49-50: its first start took the save's RP; this season starts everyone at 0 */
        if (!strcmp(rk_loc.season, RK_SEASON)) {
            elog("ranked: rank file from before the 0 RP start (%d RP, %u fights): starting again at 0", rk_loc.rp,
                 rk_loc.count);
            rk_fresh_locked(me);
        } else rk_loc.start_rule = RK_START_RULE;
    }
    if (cloud == 1 && ch.start_rule < RK_START_RULE) {
        elog("ranked: my published history is from before the 0 RP start (%d RP): not used", ch.rp);
        free(cm);
        cm = NULL;
        cloud = 0;
    }
    if (r == 1 && strcmp(rk_loc.season, RK_SEASON) != 0) {
        if (!rk_loc.migrated) strcpy_s(rk_loc.season, sizeof rk_loc.season, RK_SEASON);   /* not started yet */
        else {
            /* a new season: keep a summary, reset the points, start a new history */
            RkPast pst;
            int32_t old = rk_loc.rp;
            memset(&pst, 0, sizeof pst);
            strcpy_s(pst.season, sizeof pst.season, rk_loc.season);
            pst.final_rp = rk_loc.rp; pst.best_rp = rk_loc.best_rp;
            pst.wins = rk_loc.wins; pst.losses = rk_loc.losses; pst.draws = rk_loc.draws; pst.matches = rk_loc.count;
            if (rk_loc.past_n >= RK_MAX_PAST) { memmove(rk_loc.past, rk_loc.past + 1, sizeof(RkPast) * (RK_MAX_PAST - 1)); rk_loc.past_n--; }
            rk_loc.past[rk_loc.past_n++] = pst;
            free(rk_matches);
            rk_matches = NULL;
            rk_loc.count = rk_loc.wins = rk_loc.losses = rk_loc.draws = 0;
            rk_loc.pend_id = 0;
            strcpy_s(rk_loc.season, sizeof rk_loc.season, RK_SEASON);
            rk_loc.rp = rk_loc.best_rp = rk_loc.start_rp = rk_reset_rp(old);
            InterlockedExchange(&rk_season_apply, 1);
            elog("ranked: new season %s: %d -> %d RP", RK_SEASON, old, rk_loc.rp);
        }
    }
    if (cloud == 1 && (r != 1 || !rk_loc.migrated || ch.count > rk_loc.count)) {
        /* no / broken rank file here, or another PC played more this season: its published history wins */
        if (r != 1) rk_fresh_locked(me);
        elog("ranked: rank taken from my published history (%u fights, %d RP; here %d fights)", ch.count, ch.rp,
             r == 1 ? (int)rk_loc.count : -1);
        rk_adopt_locked(&ch, cm);
        cm = NULL;
        InterlockedExchange(&rk_season_apply, 1);
    } else if (r != 1) {
        if (cloud < 0) {                     /* Steam did not answer: decide nothing yet */
            rk_lock_off();
            free(cm);
            return 0;
        }
        rk_fresh_locked(me);
        if (r < 0) {                         /* edited or broken rank file, nothing published: back to 0 */
            rk_loc.migrated = 1;
            InterlockedExchange(&rk_season_apply, 1);
        }
    }
    if (board >= 0 && rk_loc.migrated && board != rk_loc.rp) {
        /* v10.6.128: my entry on the board is not my sealed RP (an upload of v10.6.127 or older before the start-up,
           or a rank file that started again): the game thread makes the next Ranked menu upload again */
        InterlockedExchange(&rk_resync, 1);
        elog("ranked: my board score %d RP is not my rank file's %d RP", board, rk_loc.rp);
    }
    rk_lock_off();
    free(cm);
    /* not started yet (no rank file, nothing published): the game thread's first start sets 0 RP */
    rk_lock_on();
    rk_loaded = 1;
    rk_save_locked();
    rk_lock_off();
    rk_request_publish(15000);               /* attach this season's history (no-op without an entry yet) */
    return 1;
}

/* ---- install ----------------------------------------------------------------------------------------------- */

static void install_ranked(void)
{
    static const uint8_t setter_b[14] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x89, 0x91, 0x28, 0x00, 0x04, 0x00, 0x85, 0xD2};
    static const uint8_t upload_b[20] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24,
                                         0x18, 0x57, 0x41, 0x56, 0x41, 0x57};
    static const uint8_t rank_b[19] = {0x48, 0x8B, 0xC4, 0x55, 0x57, 0x48, 0x8B, 0xEC, 0x48, 0x83, 0xEC, 0x78,
                                       0x80, 0xB9, 0x08, 0x01, 0x00, 0x00, 0x00};
    static const uint8_t info_b[16] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x80, 0xB9, 0x08, 0x01, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xD9};
    uint64_t *name_ptr = (uint64_t *)RVA(0x140AA62C0);
    if (!rk_lock_ready) { InitializeCriticalSection(&rk_lock); rk_lock_ready = 1; }
    rk_save_get = (RkObjFn)RVA(0x1402D1180);
    rk_stats_get = (RkObjFn)RVA(0x1402D11A0);
    rk_rank_of = (RkRankOfFn)RVA(0x14028CB50);
    rk_stat_get = (RkStatGetFn)RVA(0x1402D0800);
    rk_stat_set = (RkStatSetFn)RVA(0x1402D0860);
    rk_flag_set = (RkFlagSetFn)RVA(0x1402D0880);
    rk_list_selected = (RkListSelFn)RVA(0x140194A40);
    if (!rp_hooked) { elog("ranked: replay.c hooks missing (fight capture), NOT installed"); return; }
    if (*name_ptr != (uint64_t)(uintptr_t)RVA(0x1406ACFE0) && *name_ptr != 0x1406ACFE0ull) {
        elog("ranked: board name pointer is not \"ranked-match\", NOT installed");
        return;
    }
    if (memcmp(RVA(0x1402CCF60), setter_b, sizeof setter_b) || memcmp(RVA(0x14005FA90), upload_b, sizeof upload_b) ||
        memcmp(RVA(0x14020FB40), rank_b, sizeof rank_b) || memcmp(RVA(0x1402182B0), info_b, sizeof info_b)) {
        elog("ranked: unexpected bytes at a hook site, NOT installed");
        return;
    }
    rk_setter_orig = (RkSetterFn)hook("ranked RP setter", RVA(0x1402CCF60), setter_b, sizeof setter_b, (void *)rk_setter_hook);
    rk_upload_orig = rk_setter_orig ? (RkUploadFn)hook("ranked upload", RVA(0x14005FA90), upload_b, sizeof upload_b, (void *)rk_upload_hook) : NULL;
    rk_rank_orig = rk_upload_orig ? (RkMenuFn)hook("ranked Ranking screen", RVA(0x14020FB40), rank_b, sizeof rank_b, (void *)rk_rank_hook) : NULL;
    rk_info_orig = rk_rank_orig ? (RkMenuFn)hook("ranked rank info screen", RVA(0x1402182B0), info_b, sizeof info_b, (void *)rk_info_hook) : NULL;
    if (!rk_info_orig) { elog("ranked: a hook failed, ranked seasons NOT active"); return; }
    rk_board_name(rk_board_str, sizeof rk_board_str);
    *name_ptr = (uint64_t)(uintptr_t)rk_board_str;          /* every board find of the game now uses the season board */
    rp_ext_setup = rk_fight_setup;
    rp_ext_end = rk_fight_end;
    of_menu_pre = rk_game_sync;
    if (of_orig_rank && of_rank_pump_ok) of_rank_hold = rk_hub_hold;   /* MY HISTORY on the RANK FIGHT menu */
    rk_hooked = 1;
    if (df_hooked && rp_overlay) {
        rk_prev_visible = df_ext_visible; rk_prev_ui = df_ext_ui; rk_prev_message = df_ext_message;
        df_ext_visible = rk_ext_visible; df_ext_ui = rk_ext_ui; df_ext_message = rk_ext_message;
        rk_overlay = 1;
    }
    if (!fw_no_thread) {
        HANDLE t;
        rk_wake = CreateEventA(NULL, FALSE, FALSE, NULL);
        t = CreateThread(NULL, 0, rk_worker, NULL, 0, NULL);
        if (t) CloseHandle(t);
    }
    elog("ranked: season %s on board \"%s\"%s%s%s", RK_SEASON, rk_board_str, rk_overlay ? ", HISTORY panel on" : "",
         rk_overlay && of_rank_hold ? " (RANK FIGHT menu too)" : "", RK_HAVE_KEY ? "" : " (NO sealing key: a test build)");
}

/* ---- preview (development): the HISTORY button / panel over a 1920 x 1080 BMP, through ReplayPreview ------------
 * which 10 = Ranking screen with the HISTORY button, 11 = a player's history with warnings, 12 = loading,
 * 13 = my history (rank info screen, last season line), 14 = nothing published */
static int rk_preview_visible(void) { return 1; }

static void rk_preview_fill(int which)
{
    static const char *const names[] = {"Kai", "\xE3\x82\x88\xE3\x81\xA4\xE3\x81\xB0", "\xE0\xB8\x99\xE0\xB9\x89\xE0\xB8\xB3\xE0\xB9\x83\xE0\xB8\xAA", "\xEA\xB9\x80\xEC\xB2\xA0\xEC\x88\x98", "\xE5\xB0\x8F\xE6\x98\x8E", "\xD0\xA1\xD0\xB5\xD1\x80\xD0\xB3\xD0\xB5\xD0\xB9"};   /* Kai, yotsuba, Thai, Korean,
                                                                                    Chinese, Cyrillic (v10.6.52) */
    int i, n = which == 13 ? 6 : 9;
    rk_lock_on();
    rk_view_clear_locked();
    rk_view.state = which == 12 ? RK_V_LOADING : which == 14 ? RK_V_NONE : RK_V_READY;
    rk_view.own = which == 13;
    strcpy_s(rk_view.name, sizeof rk_view.name, which == 13 ? "Your history" : "Toshiki");
    if (rk_view.state == RK_V_READY) {
        int32_t pts = 1501;
        memcpy(rk_view.head.magic, "VGRH", 4);
        strcpy_s(rk_view.head.season, sizeof rk_view.head.season, RK_SEASON);
        rk_view.head.start_rp = pts;
        rk_view.m = (RkMatch *)calloc((size_t)n, sizeof(RkMatch));
        rk_view.conf = (uint8_t *)calloc((size_t)n, 1);
        for (i = 0; rk_view.m && i < n; i++) {
            RkMatch *m = &rk_view.m[i];
            int win = which == 13 ? (i % 2 == 0) : (i % 4 != 3);
            m->match_id = 0x1234567800000000ull + (uint64_t)i;
            m->time = 1793700000ull + (uint64_t)i * 1500;
            m->opp = 76561198000000000ull + (uint64_t)(which == 13 ? i : i % 2);
            strcpy_s(m->opp_name, sizeof m->opp_name, names[which == 13 ? i % 6 : i % 2]);
            m->result = (uint8_t)(win ? RK_WIN : RK_LOSS);
            m->end = (uint8_t)(win ? (i % 3 == 0 ? 7 : 1) : 8);
            m->turns = (uint16_t)(win && i % 3 == 0 ? 2 : 9 + i % 4);
            m->seconds = (uint16_t)(win && i % 3 == 0 ? 95 : 900 + 37 * i);
            m->my_nation = 1; m->opp_nation = (uint8_t)(2 + i % 5);
            m->rp_before = pts;
            pts += win ? 32 : -20;
            m->rp_after = pts;
            m->replay = i >= n - 3 ? 99 : 0;
            rk_view.conf[i] = (uint8_t)(i == 2 && which == 11 ? RK_C_DISPUTED : i % 3 == 1 ? RK_C_UNKNOWN : RK_C_OK);
            if (m->result == RK_WIN) rk_view.head.wins++; else rk_view.head.losses++;
        }
        rk_view.n = n;
        rk_view.head.count = (uint32_t)n;
        rk_view.head.rp = pts;
        rk_view.head.best_rp = pts + 40;
        if (which == 13) {
            rk_view.past_n = 1;
            strcpy_s(rk_view.past[0].season, sizeof rk_view.past[0].season, "DZ-BT10");
            rk_view.past[0].final_rp = 4630; rk_view.past[0].wins = 112; rk_view.past[0].losses = 81;
        }
        rk_flags_locked(&rk_view);
    }
    strcpy_s(rk_status, sizeof rk_status, which == 11 ? "Replay saved: watch it in CPU FIGHT > REPLAYS." : "");
    rk_lock_off();
}

__declspec(noinline) int RankedPreview(const char *bg_bmp, const char *out_bmp, int which, int mouse_x, int mouse_y, HMODULE game)
{
    int r, ov = rk_overlay;
    rk_preview_fill(which);
    rk_overlay = 1;
    rk_panel = which != 10 && which != 15;
    rk_sel_row = 1;
    rk_page = 0;
    if (which == 13) { rk_info_menu = (uint8_t *)1; rk_info_tick = GetTickCount64() + 60000; rk_info_idle = 1; }
    else if (which == 15) { rk_hub_menu = (uint8_t *)1; rk_hub_tick = GetTickCount64() + 60000; rk_hub_idle = 1; }
    else { rk_rank_menu = (uint8_t *)1; rk_rank_tick = GetTickCount64() + 60000; rk_rank_idle = 1; }
    rk_fake_mouse = 1; rk_fake_mx = (float)mouse_x; rk_fake_my = (float)mouse_y;
    rp_preview_ext_visible = rk_preview_visible;
    rp_preview_ext_ui = rk_ui;
    r = ReplayPreview(bg_bmp, out_bmp, which, mouse_x, mouse_y, game);
    rp_preview_ext_visible = NULL; rp_preview_ext_ui = NULL;
    rk_lock_on();
    rk_view_clear_locked();
    rk_view.state = RK_V_EMPTY;
    rk_status[0] = 0;
    rk_lock_off();
    rk_overlay = ov; rk_panel = 0; rk_fake_mouse = 0;
    rk_rank_menu = rk_info_menu = rk_hub_menu = NULL; rk_rank_idle = rk_info_idle = rk_hub_idle = 0;
    return r;
}

/* ---- self test --------------------------------------------------------------------------------------------- */

static void self_test_ranked(void)
{
    char dir[MAX_PATH], path[MAX_PATH];
    uint8_t a[32], b[32], *blob, rng0[36], rng1[36];
    size_t n = 0;
    RkHistHead h;
    RkMatch *m = NULL;
    RkView v;
    int i, r;
    uint64_t id1 = 76561198000000001ull, id2 = 76561198000000002ull;
    FILE *f = NULL;
    memset(&h, 0, sizeof h);
    elog("v10.6.49 rank seasons + match history:");
    CHECK(rk_hooked && RVA(0x1402CCF60)[0] == 0xFF && RVA(0x14005FA90)[0] == 0xFF && RVA(0x14020FB40)[0] == 0xFF &&
          RVA(0x1402182B0)[0] == 0xFF, "RP setter, upload, Ranking screen and rank info screen detoured");
    CHECK(*(char **)RVA(0x140AA62C0) == rk_board_str && !strcmp(rk_board_str, "ranked-match-" RK_SEASON),
          "the game's board name points at the season board");
    CHECK(rp_ext_setup == rk_fight_setup && rp_ext_end == rk_fight_end && of_menu_pre == rk_game_sync,
          "fight setup / end (replay.c) and online menu frames (onlinefps.c) call ranked.c");
    if (RK_HAVE_KEY) elog("  ok   the sealing key (ranked_key.h) is built in");
    else elog("  NOTE no ranked_key.h: a dummy sealing key (this build's rank files show as seal broken to others)");
    /* sealing */
    CHECK(rk_hmac("abc", 3, id1, a) && rk_hmac("abc", 3, id1, b) && !memcmp(a, b, 32), "HMAC is stable");
    CHECK(rk_hmac("abc", 3, id2, b) && memcmp(a, b, 32) != 0, "... and bound to the SteamID");
    /* reset table */
    CHECK(rk_reset_rp(50) == 50 && rk_reset_rp(300) == 300 && rk_reset_rp(501) == 501 && rk_reset_rp(700) == 501 &&
          rk_reset_rp(1200) == 501 && rk_reset_rp(1800) == 1001 && rk_reset_rp(2500) == 1001 && rk_reset_rp(5000) == 1501 &&
          rk_reset_rp(99999) == 1501, "season reset: ranks 1-2 keep, 3-4 -> 501, 5-6 -> 1001, 7 -> 1501");
    CHECK(rk_tier(100) == 1 && rk_tier(101) == 2 && rk_tier(3000) == 6 && rk_tier(3001) == 7, "rank tiers as table 0x99 sec 2");
    /* match id: the same from both sides */
    for (i = 0; i < 36; i++) { rng0[i] = (uint8_t)i; rng1[i] = (uint8_t)(200 - i); }
    CHECK(rk_match_id(5, 9, 1000, 1200, rng0, rng1) == rk_match_id(9, 5, 1200, 1000, rng1, rng0),
          "match id is the same on both sides");
    CHECK(rk_match_id(5, 9, 1000, 1200, rng0, rng1) != rk_match_id(6, 9, 1000, 1200, rng0, rng1) &&
          rk_match_id(5, 9, 1000, 1200, rng0, rng1) != rk_match_id(5, 9, 1000, 1201, rng0, rng1) &&
          rk_match_id(5, 9, 1000, 1200, rng0, rng1) != rk_match_id(5, 9, 1000, 1200, rng1, rng1),
          "... and changes with the fight (seeds, Rank Points, RNG states)");
    /* v10.6.140: opponent SteamIDs. Real values from the season board 2026-11-16 (PunnawitK, StopKillingMe, and the
       game server id StopKillingMe's 10.6.127 recorded for their 11/15 19:22 fight) */
    {
        uint64_t pk = 76561198156636931ull, skm = 76561199639143654ull, gs = 90297517384302605ull, my = 0, got;
        uint64_t slots[2];
        uint8_t st[0x2C8], *rf = (uint8_t *)calloc(1, 0xA80);
        const char *src = "";
        CHECK(rk_sid_ok(pk) && rk_sid_ok(skm) && rk_sid_ok(id1), "player SteamIDs: universe 1, individual account");
        CHECK(!rk_sid_ok(0) && !rk_sid_ok(gs) && !rk_sid_ok(0x0186000000000123ull) && !rk_sid_ok(0x0110000100000000ull) &&
              !rk_sid_ok(0x0010000112345678ull) && !rk_sid_ok(0x0130000112345678ull),
              "... not 0, a game server (0x0140...), a lobby (0x0186...), account 0, universe 0 or account type 3");
        if (rf) {
            *(uintptr_t *)rf = (uintptr_t)RVA(RK_VT_RANKFIGHT);
            *(uint64_t *)(rf + RK_RF_OPP_ENTRY) = skm;
            CHECK(rk_menu_opponent(rf, pk) == skm, "RankFight +0x6F8: the opponent's own SteamID from the player info swap");
            CHECK(rk_menu_opponent(rf, skm) == 0, "... never my own account");
            *(uint64_t *)(rf + RK_RF_OPP_ENTRY) = gs;
            *(uint64_t *)(rf + RK_RF_RESULT + 0x68) = skm;
            CHECK(rk_menu_opponent(rf, pk) == skm, "... a bad entry: the copy in the fight result (+0x9D0 +0x68)");
            *(uint64_t *)(rf + RK_RF_RESULT + 0x68) = 0;
            CHECK(rk_menu_opponent(rf, pk) == 0, "... game server ids and 0 are nobody");
            *(uint64_t *)(rf + RK_RF_OPP_ENTRY) = skm;
            *(uintptr_t *)rf = (uintptr_t)RVA(0x1407BB960);           /* menu::LocalFight */
            CHECK(rk_menu_opponent(rf, pk) == 0 && rk_menu_opponent((const uint8_t *)1, pk) == 0 && rk_menu_opponent(NULL, pk) == 0,
                  "... only from a menu::RankFight");
            *(uintptr_t *)rf = (uintptr_t)RVA(RK_VT_RANKFIGHT);
        }
        /* the 11/15 19:22 links: the joining side saw only the host's game server, the host its own loopback to
           that server (game server id) and the joiner (player id) */
        memset(ng_peer, 0, sizeof ng_peer);
        memset(st, 0, sizeof st);
        *(uint32_t *)st = 90; *(int32_t *)(st + 0x08) = 16; *(uint64_t *)(st + 0x10) = gs; *(int32_t *)(st + 0xB8) = 3;
        ng_note_peer(st);
        CHECK(ng_connected_peer(skm) == gs && rk_link_peer(skm) == 0,
              "game link: the joiner's only link is the host's game server -> not a player (10.6.127 recorded that id)");
        *(uint32_t *)st = 91; *(uint64_t *)(st + 0x10) = skm;
        ng_note_peer(st);
        CHECK(ng_connected_peer(pk) == 0 && rk_link_peer(pk) == skm,
              "game link: host with loopback + joiner -> the joiner (10.6.127 recorded 0)");
        got = rk_find_opponent(rf, 100, NULL, -1, pk, &my, &src);
        CHECK(rf && got == skm && my == pk && !strcmp(src, "game's player info"), "opponent: the game's player info first");
        got = rk_find_opponent(rf, 60000, NULL, -1, pk, &my, &src);
        CHECK(got == skm && !strcmp(src, "game link"), "... a RankFight not seen for 30 s: the game link");
        slots[0] = pk; slots[1] = id2;
        got = rk_find_opponent(NULL, 0, slots, 0, pk, &my, &src);
        CHECK(got == id2 && my == pk && !strcmp(src, "room client"), "... else the room client's slots");
        slots[1] = gs;
        got = rk_find_opponent(NULL, 0, slots, 0, pk, &my, &src);
        CHECK(got == skm && !strcmp(src, "game link"), "... a game server id in a slot is skipped");
        memset(ng_peer, 0, sizeof ng_peer);
        got = rk_find_opponent(NULL, 0, NULL, -1, pk, &my, &src);
        CHECK(got == 0 && !strcmp(src, "none found"), "... nothing anywhere: 0 (the match id does not need it)");
        free(rf);
    }
    /* names for the overlay (v10.6.52: kept in UTF-8) */
    {
        char o[32], cut8[8];
        static const uint16_t yotsuba[] = {0x3088, 0x3064, 0x3070, 0};
        uint16_t longjp[23];
        rk_name(o, sizeof o, "\xEF\xBC\xB4\xEF\xBD\x85st \xE5\x90\x8D\xE5\x89\x8D!");   /* full-width "Te", "st ", 2 kanji, "!" */
        CHECK(!strcmp(o, "Test \xE5\x90\x8D\xE5\x89\x8D!"), "UTF-8 names: full-width ASCII folds, other letters are kept");
        rk_name(o, sizeof o, "a\x01\x1F" "b\xFF" "c\xC3");
        CHECK(!strcmp(o, "ab?c?"), "names: control characters dropped, broken UTF-8 becomes '?'");
        rk_name(cut8, sizeof cut8, "\xE5\x90\x8D\xE5\x89\x8D\xE5\x90\x8D");       /* 3 kanji = 9 bytes into 8 */
        CHECK(!strcmp(cut8, "\xE5\x90\x8D\xE5\x89\x8D"), "names: a long name is cut between two letters");
        rk_wide_to_utf8(yotsuba, 22, o, sizeof o);
        CHECK(!strcmp(o, "\xE3\x82\x88\xE3\x81\xA4\xE3\x81\xB0"), "names: the fight's wide name -> UTF-8 (yotsuba)");
        for (i = 0; i < 22; i++) longjp[i] = 0x3042;                                  /* 22 x 'a' in hiragana = 66 bytes */
        longjp[22] = 0;
        rk_wide_to_utf8(longjp, 22, o, sizeof o);
        CHECK(strlen(o) == 30 && (unsigned char)o[0] == 0xE3, "names: a long Japanese name is cut, not lost (was empty)");
    }
    /* v10.6.52: the opponent from the game link (Ranked has no room slots) */
    {
        uint8_t st[0x2C8];
        memset(ng_peer, 0, sizeof ng_peer);
        memset(st, 0, sizeof st);
        *(uint32_t *)st = 77; *(int32_t *)(st + 0x08) = 16; *(uint64_t *)(st + 0x10) = id2; *(int32_t *)(st + 0xB8) = 3;
        ng_note_peer(st);
        CHECK(ng_connected_peer(id1) == id2, "game link: the connected other account is the opponent");
        *(uint32_t *)st = 78; *(uint64_t *)(st + 0x10) = id1;                           /* my own pipe / loopback */
        ng_note_peer(st);
        CHECK(ng_connected_peer(id1) == id2, "game link: my own account is not an opponent");
        *(uint32_t *)st = 77; *(uint64_t *)(st + 0x10) = id2; *(int32_t *)(st + 0xB8) = 4;
        ng_note_peer(st);
        CHECK(ng_connected_peer(id1) == 0, "game link: a closed link is nobody");
        *(uint32_t *)st = 79; *(int32_t *)(st + 0x08) = 1; *(uint64_t *)(st + 0x10) = 123; *(int32_t *)(st + 0xB8) = 3;
        ng_note_peer(st);
        CHECK(ng_connected_peer(id1) == 0, "game link: a link without a SteamID identity is nobody");
        memset(ng_peer, 0, sizeof ng_peer);
    }
    /* the rank file: round trip, edit detection */
    GetTempPathA(MAX_PATH, dir);
    strcat_s(dir, MAX_PATH, "vgdd2_ranked_test\\");
    CreateDirectoryA(dir, NULL);
    strcpy_s(g_rk_test_dir, MAX_PATH, dir);
    rk_test = 1;
    rk_test_steamid = id1;
    rk_lock_on();
    rk_fresh_locked(id1);
    rk_loc.rp = rk_loc.best_rp = rk_loc.start_rp = 1000;
    rk_loc.migrated = 1;
    rk_loaded = 1;
    rk_add_row_locked(1000, 1032, RK_WIN, 1, 11, id2, "Aichi", 1, 2, 100, 200, 15, 52, 9, 600, "20261103-223444", 0);
    rk_add_row_locked(1032, 1012, RK_LOSS, 8, 12, id2, "Aichi", 1, 2, 100, 200, 0, 0, 11, 700, NULL, 0);
    rk_loc.rp = 1012;
    CHECK(rk_save_locked(), "rank file written");
    rk_fresh_locked(id1);
    r = rk_load_file_locked(id1);
    CHECK(r == 1 && rk_loc.count == 2 && rk_loc.rp == 1012 && rk_loc.wins == 1 && rk_loc.losses == 1 &&
          rk_matches && rk_matches[0].match_id == 11 && !strcmp(rk_matches[0].rstamp, "20261103-223444"),
          "rank file read back (sealed)");
    CHECK(r == 1 && rk_loc.start_rule == RK_START_RULE, "a new rank file carries the 0 RP start rule (v10.6.51)");
    rk_loc.start_rule = 0;                       /* as v10.6.49-50 wrote it */
    rk_save_locked();
    CHECK(rk_load_file_locked(id1) == 1 && rk_loc.start_rule == 0 && rk_loc.rp == 1012,
          "a v10.6.49-50 rank file still loads (the startup then starts it again at 0)");
    rk_lock_off();
    rk_file_path(id1, path, sizeof path);
    if (fopen_s(&f, path, "r+b") == 0 && f) {           /* edit the RP in the file */
        int32_t big = 99999;
        fseek(f, (long)offsetof(RkLocal, rp), SEEK_SET);
        fwrite(&big, 4, 1, f);
        fclose(f);
    }
    rk_lock_on();
    CHECK(rk_load_file_locked(id1) == -1, "an edited rank file does not load (seal)");
    CHECK(rk_load_file_locked(id2) == 0, "another player's SteamID: no file");
    /* published history: owner and seal */
    rk_fresh_locked(id1);
    rk_loc.rp = rk_loc.start_rp = 1000;
    rk_loc.migrated = 1;
    rk_add_row_locked(1000, 1032, RK_WIN, 7, 21, id2, "Aichi", 1, 2, 0, 0, 0, 0, 2, 90, NULL, 0);
    rk_loc.rp = 1032;
    blob = rk_hist_build_locked(&n);
    rk_lock_off();
    CHECK(blob && n == sizeof(RkHistHead) + sizeof(RkMatch) + 32, "history built");
    r = blob ? rk_hist_parse(blob, n, id1, &h, &m) : -1;
    CHECK(r == RK_HIST_OK && h.count == 1 && m && m[0].match_id == 21 && h.rp == 1032, "history parses, seal OK");
    CHECK(r == RK_HIST_OK && h.start_rule == RK_START_RULE, "the history carries the 0 RP start rule (v10.6.51)");
    free(m); m = NULL;
    CHECK(blob && rk_hist_parse(blob, n, id2, &h, &m) == RK_HIST_OWNER, "someone else's entry: refused");
    free(m); m = NULL;
    if (blob) blob[sizeof(RkHistHead) + offsetof(RkMatch, result)] = RK_LOSS;
    CHECK(blob && rk_hist_parse(blob, n, id1, &h, &m) == RK_HIST_SEAL, "an edited history: seal broken");
    free(m); m = NULL;
    CHECK(blob && rk_hist_parse(blob, n - 1, id1, &h, &m) == RK_HIST_BAD, "a cut history: unreadable");
    free(m); m = NULL;
    free(blob);
    /* warnings */
    memset(&v, 0, sizeof v);
    v.n = 7;
    v.m = (RkMatch *)calloc(7, sizeof(RkMatch));
    v.conf = (uint8_t *)calloc(7, 1);
    v.head.start_rp = 1000;
    for (i = 0; v.m && i < 7; i++) {
        v.m[i].opp = id2; strcpy_s(v.m[i].opp_name, sizeof v.m[i].opp_name, "Aichi");
        v.m[i].result = RK_WIN; v.m[i].end = 7; v.m[i].turns = 2;
        v.m[i].rp_before = 1000 + 30 * i; v.m[i].rp_after = 1030 + 30 * i;
        v.conf[i] = RK_C_OK;
    }
    if (v.m) { v.head.rp = v.m[6].rp_after; v.m[4].rp_before += 500; v.conf[3] = RK_C_DISPUTED; }
    rk_flags_locked(&v);
    {
        int same = 0, shortw = 0, surr = 0, disp = 0, brk = 0;
        for (i = 0; i < v.flags_n; i++) {
            if (strstr(v.flag[i], "7 of 7 wins against the same player")) same = 1;
            if (strstr(v.flag[i], "7 wins in 3 turns")) shortw = 1;
            if (strstr(v.flag[i], "7 opponents surrendered")) surr = 1;
            if (strstr(v.flag[i], "1 result not confirmed") && v.flag_red[i]) disp = 1;
            if (strstr(v.flag[i], "outside ranked fights (1 time)") && v.flag_red[i]) brk = 1;
        }
        CHECK(same && shortw && surr && disp && brk && v.flags_n == 5,
              "warnings: same opponent, short wins, early surrenders, unconfirmed (red), points outside fights (red)");
    }
    free(v.m); free(v.conf);
    /* the setter's choices */
    rk_lock_on();
    rk_fresh_locked(id1);
    rk_loc.rp = rk_loc.best_rp = rk_loc.start_rp = 1000;
    rk_loc.migrated = 1;
    rk_lock_off();
    memset(&rk_cur, 0, sizeof rk_cur);
    rk_cur.active = rk_cur.ended = 1; rk_cur.outcome = 2; rk_cur.reason = 1; rk_cur.match_id = 77; rk_cur.opp = id2;
    rk_cur.turns = 10;
    strcpy_s(rk_cur.opp_name, sizeof rk_cur.opp_name, "Aichi");
    CHECK(rk_setter_value(0x14018BE11, 5000, 5040) == 1040 && rk_loc.count == 1 && rk_matches[0].match_id == 77 &&
          rk_matches[0].rp_before == 1000 && rk_matches[0].rp_after == 1040 && rk_matches[0].result == RK_WIN && !rk_cur.active,
          "fight result: the game's +40 goes on the sealed 1000 (an edited save's 5000 is ignored), one history row");
    CHECK(rk_setter_value(0x140212690 - 2, 1040, 3000) == 1040 && rk_setter_value(0x1402163FF, 1040, 3000) == 1040 && rk_loc.rp == 1040,
          "board reconcile / unknown callers keep the sealed value");
    rk_lock_on();
    rk_loc.pend_id = 88; rk_loc.pend_opp = id2;
    strcpy_s(rk_loc.pend_name, sizeof rk_loc.pend_name, "Ren");
    rk_lock_off();
    CHECK(rk_setter_value(0x140216005, 1040, 1015) == 1015 && rk_loc.count == 2 && rk_matches[1].match_id == 88 &&
          rk_matches[1].end == RK_END_QUIT && rk_matches[1].result == RK_LOSS && !rk_loc.pend_id,
          "killed-game penalty: -25 and a 'left the fight' loss for the pending fight");
    CHECK(rk_setter_value(0x1402303CE, 1015, 1020) == 1020 && rk_loc.count == 3 && rk_matches[2].result == RK_ADJUST &&
          rk_matches[2].end == RK_END_FLOOR && rk_matches[2].rp_before == 1015 && rk_loc.wins == 1 && rk_loc.losses == 1,
          "floor fix: applied as a change, an ADJUST row (no win / loss), the chain stays whole");
    CHECK(rk_setter_value(0x140208BF5, 1020, 995) == 995 && rk_loc.count == 4 && rk_matches[3].result == RK_ADJUST &&
          rk_matches[3].end == RK_END_QUIT, "a penalty with no pending fight: an ADJUST row");
    {
        RkView cv;
        memset(&cv, 0, sizeof cv);
        rk_lock_on();
        cv.n = (int)rk_loc.count;
        cv.m = rk_matches;
        cv.head.start_rp = 1000;
        cv.head.rp = rk_loc.rp;
        rk_flags_locked(&cv);
        rk_lock_off();
        CHECK(cv.flags_n == 0, "a history with adjustments has no warnings (chain whole)");
    }
    rk_lock_on();
    rk_loc.migrated = 0;
    rk_lock_off();
    CHECK(rk_setter_value(0x14018BE11, 10, 50) == 50, "before the first start (not migrated) the game's value passes");
    /* confirmations against the opponent's own history */
    {
        RkHistHead oh;
        RkMatch x, om[3];
        uint8_t used[3] = {0, 0, 0};
        memset(&oh, 0, sizeof oh);
        memset(&x, 0, sizeof x);
        memset(om, 0, sizeof om);
        x.match_id = 500; x.opp = id2; x.result = RK_WIN; x.time = 1000000;
        oh.count = 3; oh.updated = 1000500;
        om[0].match_id = 500; om[0].opp = id1; om[0].result = RK_LOSS; om[0].time = 1000010;
        om[1].match_id = 999; om[1].opp = id1; om[1].result = RK_LOSS; om[1].time = 1000300;
        om[2].match_id = 501; om[2].opp = id1; om[2].result = RK_WIN; om[2].time = 1000400;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_OK && used[0], "confirmed by the same match id");
        x.match_id = 777;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_OK && used[1], "... or by the same pairing within 15 minutes (ids differ)");
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_DISPUTED, "each of the opponent's rows confirms one fight");
        x.time = 1000450;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_UNKNOWN, "a fight after the opponent last published: not known yet");
        x.time = 1000000; oh.pend_id = 777;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_UNKNOWN, "the opponent's unfinished fight: not known yet");
    }
    /* v10.6.140: the opponent's row without my id (10.6.49-139 Ranked recorded 0 or a game server id) */
    {
        RkHistHead oh;
        RkMatch x, om[3];
        uint8_t used[3] = {0, 0, 0};
        RkView v2;
        memset(&oh, 0, sizeof oh);
        memset(&x, 0, sizeof x);
        memset(om, 0, sizeof om);
        x.match_id = 600; x.opp = id2; x.result = RK_WIN; x.time = 2000000;
        oh.count = 3; oh.updated = 2000900;
        om[0].match_id = 600; om[0].opp = 0; om[0].result = RK_LOSS; om[0].time = 2000005;
        om[1].match_id = 601; om[1].opp = 90297517384302605ull; om[1].result = RK_LOSS; om[1].time = 2000200;
        om[2].match_id = 602; om[2].opp = 0; om[2].result = RK_LOSS; om[2].time = 2000000 + 1800;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_OK && used[0], "their row has no id: the same match id confirms");
        x.match_id = 888;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_OK && used[1],
              "... a game server id + other match id (10.6.127): the opposite result within 15 minutes confirms");
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_DISPUTED, "... but not a row 30 minutes away");
        memset(used, 0, sizeof used);
        om[0].opp = id2 + 5;                                        /* a row against somebody else */
        om[1].opp = id2 + 5;
        CHECK(rk_confirm(&x, id1, &oh, om, used) == RK_C_DISPUTED, "... a row naming another player never confirms");
        /* the panel: game server ids are "not recorded", not 5 wins against one player */
        memset(&v2, 0, sizeof v2);
        v2.m = (RkMatch *)calloc(6, sizeof(RkMatch));
        if (v2.m) {
            int k;
            for (k = 0; k < 6; k++) {
                v2.m[k].opp = 90297517384302605ull; v2.m[k].result = RK_WIN; v2.m[k].turns = 9;
                v2.m[k].rp_before = k * 30; v2.m[k].rp_after = (k + 1) * 30;
            }
            v2.n = 6; v2.head.count = 6; v2.head.rp = 180; v2.head.wins = 6;
            rk_flags_locked(&v2);
            for (k = 0; k < v2.flags_n; k++) if (strstr(v2.flag[k], "same player")) break;
            CHECK(k == v2.flags_n, "6 wins whose opponent id is a game server: no 'same player' warning");
            free(v2.m);
        }
    }
    {
        uint8_t *b2;
        size_t n2 = 0;
        rk_lock_on();
        rk_fresh_locked(id1);
        rk_loc.migrated = 1;
        rk_add_row_locked(0, 32, RK_WIN, 1, 31, id2, "", 1, 2, 0, 0, 0, 0, 9, 600, NULL, 0);
        memset(rk_matches[0].opp_name, 'A', sizeof rk_matches[0].opp_name);   /* no terminator */
        rk_loc.rp = 32;
        b2 = rk_hist_build_locked(&n2);
        rk_lock_off();
        r = b2 ? rk_hist_parse(b2, n2, id1, &h, &m) : -1;
        CHECK(r == RK_HIST_OK && m && strlen(m[0].opp_name) == sizeof m[0].opp_name - 1, "downloaded names always end inside their field");
        free(m); m = NULL;
        free(b2);
    }
    /* v10.6.128: an upload before the ranked start-up never sends the save's value */
    elog("v10.6.128 uploads before the ranked start-up, board score checks:");
    {
        int ready = 1;
        int32_t up;
        rk_lock_on();
        rk_fresh_locked(id1);
        rk_loaded = 0;
        rk_lock_off();
        rk_file_path(id1, path, sizeof path);
        DeleteFileA(path);
        up = rk_upload_value(&ready);
        CHECK(up == 0 && !ready, "upload before the start-up, no rank file: 0 RP (never the save's value)");
        rk_lock_on();
        rk_loaded = 1;                               /* rk_save_locked writes only once loaded */
        rk_fresh_locked(id1);
        rk_loc.rp = 1234;
        rk_loc.migrated = 1;
        rk_save_locked();
        rk_loaded = 0;
        rk_lock_off();
        up = rk_upload_value(&ready);
        CHECK(up == 1234 && !ready, "... a started rank file of this season: its sealed RP");
        rk_lock_on();
        rk_loaded = 1;
        strcpy_s(rk_loc.season, sizeof rk_loc.season, "OLD-SEASON");
        rk_loc.rp = 2500;
        rk_save_locked();
        rk_loaded = 0;
        rk_lock_off();
        CHECK(rk_upload_value(&ready) == 1001, "... a rank file of an older season: its RP after the season reset");
        rk_lock_on();
        rk_loaded = 1;
        strcpy_s(rk_loc.season, sizeof rk_loc.season, RK_SEASON);
        rk_loc.migrated = 0;
        rk_save_locked();
        rk_loaded = 0;
        rk_lock_off();
        CHECK(rk_upload_value(&ready) == 0, "... a rank file whose first start is not made yet: 0 RP");
        rk_lock_on();
        rk_loaded = 1;
        rk_loc.migrated = 1;
        rk_save_locked();
        rk_loaded = 0;
        rk_lock_off();
        if (fopen_s(&f, path, "r+b") == 0 && f) {       /* edit the RP in the file */
            int32_t big = 99999;
            fseek(f, (long)offsetof(RkLocal, rp), SEEK_SET);
            fwrite(&big, 4, 1, f);
            fclose(f);
        }
        CHECK(rk_upload_value(&ready) == 0, "... an edited rank file: 0 RP");
        rk_lock_on();
        rk_loaded = 1;
        rk_fresh_locked(id1);
        rk_loc.rp = 777;
        rk_loc.migrated = 1;
        rk_lock_off();
        up = rk_upload_value(&ready);
        CHECK(up == 777 && ready, "after the start-up: the sealed value, as before");
        rk_lock_on();
        rk_loaded = 0;
        rk_lock_off();
        DeleteFileA(path);
    }
    {                                                /* the history view's warnings about the board score */
        RkView bv;
        memset(&bv, 0, sizeof bv);
        bv.head.rp = bv.board = 3226;
        bv.has_board = 1;
        rk_flags_locked(&bv);
        CHECK(bv.flags_n == 1 && strstr(bv.flag[0], "outside ranked fights") && bv.flag_red[0],
              "a history with points and no fight: 'points outside fights' (red)");
        bv.head.rp = 0;
        rk_flags_locked(&bv);
        CHECK(bv.flags_n == 1 && strstr(bv.flag[0], "The board shows 3226 RP, this sealed history 0 RP") && bv.flag_red[0],
              "a board score that is not the history's RP (red)");
        bv.board = 0;
        rk_flags_locked(&bv);
        CHECK(bv.flags_n == 0, "a fresh 0 RP history matching the board: no warning");
        bv.has_board = 0;
        bv.board = 3226;
        rk_flags_locked(&bv);
        CHECK(bv.flags_n == 0, "no board score known (my own history): no board warning");
    }
    {                                                /* Ranking screen check: findings */
        RkHistHead vh;
        char txt[160];
        memset(&vh, 0, sizeof vh);
        vh.rp = 141; vh.count = 3;
        CHECK(rk_chk_verdict(RK_HIST_OK, 141, &vh) == RK_VD_OK, "check: the board score is the sealed history's: fine");
        CHECK(rk_chk_verdict(RK_HIST_OK, 3226, &vh) == RK_VD_MISMATCH, "check: a board score the history does not have");
        CHECK(rk_chk_verdict(RK_HIST_SEAL, 141, &vh) == RK_VD_SEAL && rk_chk_verdict(RK_HIST_OWNER, 141, &vh) == RK_VD_BAD &&
              rk_chk_verdict(RK_HIST_BAD, 141, &vh) == RK_VD_BAD, "check: seal broken / unreadable / someone else's history");
        vh.count = 0;
        CHECK(rk_chk_verdict(RK_HIST_OK, 141, &vh) == RK_VD_NOFIGHT, "check: points with no fight behind them");
        vh.rp = vh.start_rp = 501;
        CHECK(rk_chk_verdict(RK_HIST_OK, 501, &vh) == RK_VD_OK, "check: a season's reset points before any fight: fine");
        rk_chk_text(RK_VD_NOHIST, 3226, 0, txt, sizeof txt);
        CHECK(strstr(txt, "3226 RP not backed by any recorded ranked fight") != NULL, "check: the line names the points");
        rk_chk_text(RK_VD_OK, 0, 0, txt, sizeof txt);
        CHECK(txt[0] == 0, "check: nothing to say when fine");
    }
    {                                                /* Ranking screen check: the listed rows */
        uint8_t *fm = (uint8_t *)calloc(1, 0x85F8), *n1 = (uint8_t *)calloc(1, 0x2A0), *n2 = (uint8_t *)calloc(1, 0x2A0);
        uint32_t g0 = 0;
        int32_t bd = 0, hs = 0, bd2 = 0, hs2 = 0;
        int noted = 0, vd1 = -1, vd2 = -1;
        if (fm && n1 && n2) {
            *(uint64_t *)(n1 + 0x20) = id1; *(int32_t *)(n1 + 0x18) = 3226; *(uint8_t **)(n1 + 8) = n2;
            *(uint64_t *)(n2 + 0x20) = id2; *(int32_t *)(n2 + 0x18) = 141;
            *(uint8_t **)(fm + 0x85A8) = n1;
            *(int32_t *)(fm + 0x859C) = 2;
            rk_chk_note_list(fm);
            rk_lock_on();
            g0 = rk_chk_gen;
            noted = rk_chk_n == 2 && rk_chk_pending && rk_chk[0].id == id1 && rk_chk[0].shown == 3226 && rk_chk[1].id == id2;
            rk_lock_off();
            CHECK(noted, "Ranking screen check: the listed players are noted for the worker");
            rk_chk_note_list(fm);
            CHECK(rk_chk_gen == g0, "... the same list next frame: not started again");
            *(int32_t *)(n2 + 0x18) = 181;
            rk_chk_note_list(fm);
            CHECK(rk_chk_gen == g0 + 1, "... a changed score on the list: checked again");
            rk_lock_on();
            rk_chk[0].state = RK_K_DONE; rk_chk[0].verdict = RK_VD_NOHIST; rk_chk[0].board = 3226;
            vd1 = rk_chk_find_locked(id1, &bd, &hs);
            vd2 = rk_chk_find_locked(id2, &bd2, &hs2);
            rk_lock_off();
            CHECK(vd1 == RK_VD_NOHIST && bd == 3226 && vd2 == RK_VD_OK,
                  "... a checked row gives its finding, a row still being checked says nothing");
        } else CHECK(0, "Ranking screen check: test memory");
        rk_lock_on();
        memset(rk_chk, 0, sizeof rk_chk);
        rk_chk_n = rk_chk_pending = 0;
        rk_chk_menu = NULL;
        rk_lock_off();
        free(fm); free(n1); free(n2);
    }
    /* clean up: nothing of the test stays loaded */
    rk_lock_on();
    rk_fresh_locked(0);
    rk_loaded = 0;
    rk_lock_off();
    memset(&rk_cur, 0, sizeof rk_cur);
    InterlockedExchange(&rk_publish_after_upload, 0);
    DeleteFileA(path);
    rk_file_path(id1, path, sizeof path);
    DeleteFileA(path);
    RemoveDirectoryA(dir);
    g_rk_test_dir[0] = 0;
    rk_test = 0;
}
