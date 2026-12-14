/* ---- Steam Cloud test (only in a build with /DVG_DIAG_CLOUD; the normal engine does not have it) ----------
 * 2026-11-03, ranked seasons / match history plan: can each player publish a file (their match history, maybe
 * recent ranked replays) through Steam Cloud that other players can download by its share handle? The game (app
 * 2457540) uses Steam Auto-Cloud for SAVELOAD, so the app has a Cloud quota, but it never writes files through
 * ISteamRemoteStorage itself. This test, once per start, from its own thread, about 10 s after Steam is up:
 *   1. logs Cloud on for account / app, the quota and the files the API sees;
 *   2. writes a 16 KB test file (about one replay), shares it (FileShare -> share handle);
 *   3. downloads it back by that handle (UGCDownload, what another player would do) and compares the bytes;
 *   4. deletes the test file again.
 * Everything goes to vgdd2_engine.log as "cloud test:" lines, ending with one RESULT line. Call results are polled
 * with ISteamUtils IsAPICallCompleted / GetAPICallResult (no callback objects). Nothing in the game is hooked.
 * Build: cl ... /DVG_DIAG_CLOUD into a separate folder (never over engine/dinput8.dll: the game DLL's hash is part
 * of the online fingerprint), copy it into the game, start the game, wait for RESULT, copy the normal DLL back. */
#ifdef VG_DIAG_CLOUD
typedef int32_t (*DcHUserFn)(void);
typedef void *(*DcIfaceFn)(void);
typedef uint8_t (*DcQuotaFn)(void *rs, uint64_t *total, uint64_t *avail);
typedef uint8_t (*DcBoolFn)(void *rs);
typedef int32_t (*DcCountFn)(void *rs);
typedef const char *(*DcNameFn)(void *rs, int32_t i, int32_t *size);
typedef uint8_t (*DcWriteFn)(void *rs, const char *name, const void *data, int32_t n);
typedef uint8_t (*DcNameOpFn)(void *rs, const char *name);
typedef uint64_t (*DcShareFn)(void *rs, const char *name);
typedef uint64_t (*DcDownFn)(void *rs, uint64_t handle, uint32_t priority);
typedef int32_t (*DcReadFn)(void *rs, uint64_t handle, void *data, int32_t n, uint32_t offset, int32_t action);
typedef uint8_t (*DcDoneFn)(void *u, uint64_t call, uint8_t *failed);
typedef uint8_t (*DcResultFn)(void *u, uint64_t call, void *data, int32_t n, int32_t id, uint8_t *failed);
typedef int32_t (*DcWhyFn)(void *u, uint64_t call);

#define DC_FILE "vgdd2fan_cloudtest.bin"
#define DC_TEST_SIZE 16384

#pragma pack(push, 8)                       /* Steam callback structs on Windows (VALVE_CALLBACK_PACK_LARGE) */
typedef struct { int32_t result; uint64_t file; char name[260]; } DcShareResult;                     /* id 1307 */
typedef struct { int32_t result; uint64_t file; uint32_t app; int32_t size; char name[260];
                 uint64_t owner; } DcDownResult;                                                       /* id 1317 */
#pragma pack(pop)

static FARPROC dc_proc(const char *name)
{
    HMODULE m = GetModuleHandleA("steam_api64.dll");
    FARPROC p = m ? GetProcAddress(m, name) : NULL;
    if (!p) elog("cloud test: steam_api64.dll has no %s", name);
    return p;
}

static const char *dc_eresult(int32_t r)
{
    switch (r) {
    case 1: return "OK";
    case 2: return "Fail";
    case 3: return "NoConnection";
    case 8: return "InvalidParam";
    case 9: return "FileNotFound";
    case 10: return "Busy";
    case 15: return "AccessDenied";
    case 16: return "Timeout";
    case 20: return "ServiceUnavailable";
    case 25: return "LimitExceeded";
    case 29: return "DuplicateRequest";
    case 34: return "TooManyPending";
    case 44: return "DiskFull";
    case 84: return "RateLimitExceeded";
    default: return "?";
    }
}

/* waits up to secs for a call result; 1 = got it (data filled), 0 = failed / timed out (logged) */
static int dc_wait(void *u, uint64_t call, void *data, int32_t n, int32_t id, int secs, const char *what)
{
    DcDoneFn done = (DcDoneFn)dc_proc("SteamAPI_ISteamUtils_IsAPICallCompleted");
    DcResultFn get = (DcResultFn)dc_proc("SteamAPI_ISteamUtils_GetAPICallResult");
    DcWhyFn why = (DcWhyFn)dc_proc("SteamAPI_ISteamUtils_GetAPICallFailureReason");
    int i;
    uint8_t failed = 0;
    if (!done || !get || !call) { elog("cloud test: %s: no call (handle 0)", what); return 0; }
    for (i = 0; i < secs * 4; i++) {
        failed = 0;
        if (done(u, call, &failed)) {
            failed = 0;
            if (get(u, call, data, n, id, &failed) && !failed) return 1;
            elog("cloud test: %s: call finished but its result could not be read (failed %u, reason %d)", what,
                 failed, why ? why(u, call) : -99);
            return 0;
        }
        Sleep(250);
    }
    elog("cloud test: %s: no answer after %d s (reason %d)", what, secs, why ? why(u, call) : -99);
    return 0;
}

static void dc_run(void)
{
    DcHUserFn huser = (DcHUserFn)dc_proc("SteamAPI_GetHSteamUser");
    DcIfaceFn rs_get = (DcIfaceFn)dc_proc("SteamAPI_SteamRemoteStorage_v016");
    DcIfaceFn ut_get = (DcIfaceFn)dc_proc("SteamAPI_SteamUtils_v010");
    DcQuotaFn quota = (DcQuotaFn)dc_proc("SteamAPI_ISteamRemoteStorage_GetQuota");
    DcBoolFn on_acct = (DcBoolFn)dc_proc("SteamAPI_ISteamRemoteStorage_IsCloudEnabledForAccount");
    DcBoolFn on_app = (DcBoolFn)dc_proc("SteamAPI_ISteamRemoteStorage_IsCloudEnabledForApp");
    DcCountFn count = (DcCountFn)dc_proc("SteamAPI_ISteamRemoteStorage_GetFileCount");
    DcNameFn fname = (DcNameFn)dc_proc("SteamAPI_ISteamRemoteStorage_GetFileNameAndSize");
    DcWriteFn fwrite_ = (DcWriteFn)dc_proc("SteamAPI_ISteamRemoteStorage_FileWrite");
    DcNameOpFn fexists = (DcNameOpFn)dc_proc("SteamAPI_ISteamRemoteStorage_FileExists");
    DcNameOpFn fdelete = (DcNameOpFn)dc_proc("SteamAPI_ISteamRemoteStorage_FileDelete");
    DcShareFn share = (DcShareFn)dc_proc("SteamAPI_ISteamRemoteStorage_FileShare");
    DcDownFn down = (DcDownFn)dc_proc("SteamAPI_ISteamRemoteStorage_UGCDownload");
    DcReadFn readugc = (DcReadFn)dc_proc("SteamAPI_ISteamRemoteStorage_UGCRead");
    void *rs, *u;
    uint64_t total = 0, avail = 0, call;
    int32_t i, n, size, got;
    uint8_t *data = NULL, *back = NULL;
    DcShareResult sr;
    DcDownResult dr;
    const char *verdict = "FAILED";
    char step[96] = "setup";

    for (i = 0; i < 360 && !(huser && huser()); i++) Sleep(500);       /* Steam up (game called SteamAPI_Init) */
    if (!huser || !huser()) { elog("cloud test: RESULT: FAILED, Steam never came up (3 min)"); return; }
    Sleep(10000);                                                         /* let start-up and Auto-Cloud settle */
    rs = rs_get ? rs_get() : NULL;
    u = ut_get ? ut_get() : NULL;
    if (!rs || !u || !quota || !on_acct || !on_app || !count || !fname || !fwrite_ || !fexists || !fdelete || !share
        || !down || !readugc) {
        elog("cloud test: RESULT: FAILED, Steam interfaces missing (remote storage %p, utils %p)", rs, u);
        return;
    }
    elog("cloud test: Steam Cloud on for this account: %s, for this game: %s", on_acct(rs) ? "yes" : "NO",
         on_app(rs) ? "yes" : "NO");
    if (quota(rs, &total, &avail))
        elog("cloud test: quota %llu bytes, free %llu bytes (%.1f MB of %.1f MB)", total, avail,
             avail / 1048576.0, total / 1048576.0);
    else
        elog("cloud test: GetQuota failed");
    n = count(rs);
    elog("cloud test: the API sees %d cloud file(s)", n);
    for (i = 0; i < n && i < 20; i++) {
        const char *nm;
        size = 0;
        nm = fname(rs, i, &size);
        elog("cloud test:   %s (%d bytes)", nm ? nm : "?", size);
    }

    data = (uint8_t *)malloc(DC_TEST_SIZE);
    back = (uint8_t *)malloc(DC_TEST_SIZE);
    if (!data || !back) { elog("cloud test: RESULT: FAILED, out of memory"); free(data); free(back); return; }
    {
        SYSTEMTIME st;
        uint32_t x = GetTickCount() | 1;
        GetLocalTime(&st);
        for (i = 0; i < DC_TEST_SIZE; i++) { x ^= x << 13; x ^= x >> 17; x ^= x << 5; data[i] = (uint8_t)x; }
        _snprintf_s((char *)data, 128, _TRUNCATE, "VGDD2 fan mod Steam Cloud test %04u-%02u-%02u %02u:%02u:%02u",
                    st.wYear, st.wMonth, st.wDay, st.wHour, st.wMinute, st.wSecond);
    }

    strcpy_s(step, sizeof step, "write");
    if (!fwrite_(rs, DC_FILE, data, DC_TEST_SIZE)) { elog("cloud test: FileWrite of %d bytes failed", DC_TEST_SIZE); goto out; }
    elog("cloud test: wrote %s (%d bytes), exists: %s", DC_FILE, DC_TEST_SIZE, fexists(rs, DC_FILE) ? "yes" : "NO");

    strcpy_s(step, sizeof step, "share");
    memset(&sr, 0, sizeof sr);
    call = share(rs, DC_FILE);
    if (!dc_wait(u, call, &sr, (int32_t)sizeof sr, 1307, 60, "FileShare")) goto del;
    elog("cloud test: FileShare: %d %s, share handle %llu", sr.result, dc_eresult(sr.result), sr.file);
    if (sr.result != 1 || !sr.file) goto del;

    strcpy_s(step, sizeof step, "download by share handle");
    memset(&dr, 0, sizeof dr);
    call = down(rs, sr.file, 0);
    if (!dc_wait(u, call, &dr, (int32_t)sizeof dr, 1317, 60, "UGCDownload")) goto del;
    elog("cloud test: UGCDownload: %d %s, %d bytes, name %s, app %u, owner %llu", dr.result, dc_eresult(dr.result),
         dr.size, dr.name, dr.app, dr.owner);
    if (dr.result != 1) goto del;

    strcpy_s(step, sizeof step, "read back");
    memset(back, 0, DC_TEST_SIZE);
    got = readugc(rs, sr.file, back, DC_TEST_SIZE, 0, 2 /* k_EUGCRead_Close */);
    elog("cloud test: UGCRead: %d bytes, %s", got, (got == DC_TEST_SIZE && !memcmp(back, data, DC_TEST_SIZE))
         ? "same bytes as written" : "DIFFERENT from what was written");
    if (got == DC_TEST_SIZE && !memcmp(back, data, DC_TEST_SIZE)) verdict = "WORKS";

del:
    if (fdelete(rs, DC_FILE)) elog("cloud test: test file deleted again");
    else elog("cloud test: FileDelete failed (file %s still there: %s)", DC_FILE, fexists(rs, DC_FILE) ? "yes" : "no");
out:
    if (quota(rs, &total, &avail)) elog("cloud test: free afterwards %llu bytes", avail);
    if (!strcmp(verdict, "WORKS"))
        elog("cloud test: RESULT: WORKS, a 16 KB file was shared and downloaded back by its share handle");
    else
        elog("cloud test: RESULT: FAILED at step \"%s\"", step);
    free(data);
    free(back);
}

static DWORD WINAPI dc_thread(LPVOID p)
{
    (void)p;
    GUARDED("cloud test", dc_run());
    return 0;
}

static void install_diag_cloud(void)
{
    HANDLE t;
    if (fw_no_thread) return;                   /* self test harness: no Steam, no thread */
    t = CreateThread(NULL, 0, dc_thread, NULL, 0, NULL);
    if (t) CloseHandle(t);
    elog("cloud test: %s (debug build, /DVG_DIAG_CLOUD)", t ? "will run about 10 s after Steam is up" : "thread NOT started");
}
#endif
