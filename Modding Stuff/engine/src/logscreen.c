/* v10.6.102: the ranked match history in the game's own FIGHTER LOG screen (included by vgdd2_engine.c right after
 * ranked.c; uses ranked.c's history view and cpubutton.c's text helpers).
 *
 * User 2026-11-14 (screenshot of the FIGHTER LOG): "Can we make the rank history (and maybe replays) look something
 * like this screen". Until now MY HISTORY / HISTORY (F9) opened ranked.c's overlay panel. Now they open the game's
 * real Fighter Log screen, menu::ReplayRoom (vtable 0x1407BBBF8, 0x86C0 bytes, ctor 0x1401F4DA0), as a child task of
 * the screen the button was on (Ranking 0x14020FB40 / rank info 0x1402182B0 / RANK FIGHT 0x140213D50), with its rows
 * filled from the history being viewed: same background, header, row plates, WIN / LOSE, names, fighter pictures,
 * nation colours, scroll bar, cursor, keys, pad and sounds. What the game's rows do not show is drawn on top in the
 * screen's own draw step with the game's font: per row the Rank Points change (between the WIN / LOSE labels) and
 * the date and confirmation (under VS); left of the list the season, Rank Points, wins / losses and the win-trading
 * warnings; right of the list the chosen fight (date, RP before -> after, turns, end, nations, confirmation,
 * replay) and the status line. Z / Enter on a row = get its shared replay (as GET REPLAY did).
 *
 * How the game's Fighter Log works (2026-11-14 research, re/names.txt "Fighter Log"):
 *  - FightSelect state 4 makes it (0x1401F681F, node "ReplayRoom", ctor(obj, FightSelect +0x164) -> obj +0x134).
 *    vf13 0x1401FFC30: 0x1402024D0 (GameWindow child +0x8458, key guide +0x4610, fill 0x140202B80, selected deck
 *    0x1402006A0, scroll list +0x138 with count +0x8484, row pool +0x2C8) and state 7.
 *  - vf28 0x1401FFCC0, states (+0x118 now, +0x11C next, +0x124 change, +0x128 frames in the state): 7 fade in
 *    (0x140288770 / 0x140288810) -> 9 slide in -> 0 browse (decide: +0x8474 = scroll_list_selected(+0x138), SE
 *    0x1000035, anim slot 3, state 1; back (CommonBG +0x738): SE 0x1000032, state 11) -> 1 popup (view / copy the
 *    opponent's deck: states 2 / 4) ... 11 -> 10 slide out -> 8 fade out (0x140288890(7)) -> 12 task_kill.
 *  - rows: vector +0x8478 (+0xC count, +0x10 capacity, +0x18 data; reserve 0x1401F6440, resize 0x1401F63B0) of
 *    0x2B8-byte entries {i32 index, pad, 0x2B0-byte log entry}. The save keeps 50 log entries (0x140CF1160, 0x2D8
 *    apart = save body +0x5E010) written by fight_result_history 0x14018BCFF. Log entry (checked on the user's save,
 *    2026-11-14): +0x00 opponent SteamID, +0x08 opponent name (UTF-16, 13 letters + 0), +0x24 opponent fighter,
 *    +0x2C result (0 draw, 1 the opponent won, 2 I won; table 0x1407BD730 -> sprites DRAW 0x6F / WIN 0x6D / LOSE
 *    0x6E for the right side), +0x30 opponent deck record (0x258: +0x150 nation = the right half's colour unless
 *    +0x29C != 0, +0x1E8 cover, +0x1EC fighter), +0x288 date (u16 year, month, day, hour, minute, second), +0x298 1,
 *    +0x29C flag, +0x2A8 u16 my nation (the left half's colour), +0x2AA u16 my fighter. The left name is the save's
 *    player name (0x1402CCC50).
 *  - vf31 0x1401FFA00: CommonBG, the title (fight menu sheet sprite 0xF "FIGHTER LOG", `mov r9d, 0xF` 0x1401FFB70),
 *    rows 0x140200970 (per list item: position 0x140072880(+0x2C8, out, a, b); the row's top-left = out x, y; sheet
 *    parts 0x224 / 0x225 = the left / right WIN-LOSE boxes 381,29 / 700,29 129x35, 0x226 = the top row 353,135
 *    1223x238, 0x227 h = the pitch 260, 0x228 = the scroll bar 1615,133 12x922, 0x229 = the list 327,127 1273x953),
 *    the key guide.
 *  - fighter pictures: sprite 0xB8 + fighter (0x1402014FC / 0x140201782, navpic.c maps fan fighters), but only
 *    when fighter - 1 <= 0x14025DA90() = 47: fan fighters 49+ had no picture in the Fighter Log (MAX 52 and
 *    SWPruchan 49 in the user's screenshot). Both calls (0x14020139A / 0x140201625) are now `mov eax, 56`, so
 *    navpic.c gets characters up to 57 (picture or none).
 * What this file hooks: ReplayRoom vf28 / vf31 (vtable slots), the fill 0x140202B80 (detour; ours fills our rows),
 * mid hooks 0x1401FFB76 (title sprite) and 0x140201A18 (the left name of another player's history), the host
 * screens' vf31 (not drawn while our Fighter Log covers them). Ours = obj +0x134 == LS_MAGIC (the ctor's mode).
 * Fades: the host fades out (kind 7) before the child is made; the child fades out itself before it ends; then the
 * host fades in. While anything of this runs the host's update is held (ranked.c host frames call ls_host_frame).
 * Title: "RANK HISTORY" when the fight menu sheet has it (sprite LS_TITLE_SPRITE, modtool build-icons), else the
 * game's "RANKING" (sprite 4).
 * Place of the drawn text: vgdd2_ui.ini (cpubutton.c's file) rankhist_* keys, read again when it changes. */

#define LS_VT_UPDATE   0x1407BBCD8      /* menu::ReplayRoom vtable 0x1407BBBF8 + 28 * 8 */
#define LS_VT_DRAW     0x1407BBCF0      /* + 31 * 8 */
#define LS_UPDATE      0x1401FFCC0
#define LS_DRAW        0x1401FFA00
#define LS_CTOR        0x1401F4DA0
#define LS_SIZE        0x86C0
#define LS_FILL        0x140202B80
#define LS_RESERVE     0x1401F6440
#define LS_RESIZE      0x1401F63B0
#define LS_DECK_INIT   0x1402CECF0
#define LS_LISTPOS     0x140072880
#define LS_LIST_SEL    0x140194A40      /* scroll_list_selected */
#define LS_TITLE_SITE  0x1401FFB76      /* after `mov r9d, 0xF` (the title sprite) */
#define LS_LNAME_SITE  0x140201A18      /* after `mov r8, rdi` (the left name) */
#define LS_FAN_L       0x14020139A      /* call 0x14025DA90 (fighter count 47) for the left picture */
#define LS_FAN_R       0x140201625      /* the same for the right picture */
#define LS_FIGHTERS    0x14025DA90
#define LS_FAN_MAX     56               /* fighter - 1 up to this gets a picture (navpic.c: characters up to 57) */
#define LS_MAGIC       0x52484953u      /* obj +0x134 of our Fighter Log ("SIHR") */
#define LS_ENTRY       0x2B8
#define LS_TITLE_GAME  4                /* "RANKING" */
#define LS_TITLE_SPRITE 243             /* "RANK HISTORY" appended by build-icons after the fan pictures 232-242 */
#define LS_UI_MGR      0x140D10E20
#define LS_BGM_KEY     0x1403BD1E0      /* (channel) -> the key playing (set after a load) */
#define LS_BGM_IFNEW   0x140076C60      /* bgm_play_if_new(channel, key, fade, 0): the Fighter Log plays 0x1000025 */

/* the screens the history opens from (vf31 slots, the draw skipped while our Fighter Log covers them) */
#define LS_VT_RANKING_DRAW 0x1407BF5E8  /* menu::FightRanking 0x1407BF4F0 + 31 * 8 -> 0x14020F4A0 */
#define LS_VT_INFO_DRAW    0x1407BF490  /* menu::RankFightInfo 0x1407BF398 + 31 * 8 -> 0x140217FA0 */
#define LS_VT_HUB_DRAW     0x1407C2570  /* menu::RankFight 0x1407C2478 + 31 * 8 -> 0x140213370 */

typedef void (*LsObjFn)(uint8_t *obj);
typedef void (*LsDrawFn)(uint8_t *obj, void *ctx);
typedef void (*LsVecFn)(void *vec, int n);
typedef void (*LsDeckInitFn)(void *rec);
typedef uint8_t (*LsListPosFn)(void *list, float *out, int a, int b);
typedef int32_t (*LsListSelFn)(void *list);
typedef uint8_t *(*LsCtorFn)(void *mem, uint32_t mode);
typedef void (*LsFadeKindFn)(int kind);
typedef void (*LsFadeFn)(void);
typedef uint8_t (*LsBoolFn)(void);
typedef uint8_t (*LsAliveFn)(void *handle);
typedef int32_t (*LsBgmKeyFn)(int channel);
typedef int (*LsBgmFn)(int channel, int32_t key, int fade, int a4);

enum { LS_OFF = 0, LS_WAIT, LS_FADE_OUT, LS_OPEN, LS_FADE_IN, LS_CPU, LS_LEAVE };   /* LS_CPU: CPU FIGHT plays a row's
                                                                    replay; LS_LEAVE: RANK FIGHT ends after one */
enum { LS_CPU_START = 0, LS_CPU_ASKED, LS_CPU_WATCHING, LS_CPU_LEAVING };

typedef struct {                        /* one row (newest first), a copy of the view's record */
    RkMatch m;
    int rec;                            /* its index in rk_view.m */
} LsRow;

typedef struct {                        /* vgdd2_ui.ini rankhist_* (1920 x 1080 units, row values from its top-left) */
    float rp_dx, rp_dy, rp_h;           /* the RP change: centre of the row's gap between the labels */
    float info_lx, info_rx;             /* the row's top band: left text starts at lx, right text ends at rx */
    float info_y, info_h;               /* first line (date / turns and length) */
    float info_y2, info_h2;             /* second line (confirmation / how it ended) */
    float left_x, left_y, left_w;       /* the season column left of the list */
    float right_x, right_y, right_w;    /* the chosen fight right of the list */
    float head_x, head_y, head_h;       /* another player's name next to the title */
    float text_h;                       /* the columns' line height */
} LsTune;

/* user 2026-11-14 (screenshot of the first version): "turns and time can definitely fit in the row" -> the row's
   top band left of WIN / LOSE (x 27-381) and right of them (829-1197) holds two lines each; the date had sat on
   VS's diagonals */
static const LsTune ls_default = {
    605, 32, 28,                        /* labels end at 510 / start at 700, their middle at y 46 */
    44, 1180,
    14, 25,
    44, 20,
    22, 140, 300,
    1640, 140, 262,
    640, 40, 40,
    23,
};

static LsTune ls_t;
static volatile int ls_phase, ls_src;
static int ls_hooked, ls_fan_patched, ls_title_hooked, ls_lname_hooked;
static uint8_t *ls_host, *ls_obj;
static uint8_t ls_handle[24];
static volatile ULONGLONG ls_tick;      /* the host's last frame */
static ULONGLONG ls_since;              /* when the phase began */
static LsRow *ls_rows;                  /* game thread only */
static int ls_n, ls_own, ls_sel, ls_logged;
static uint32_t ls_gen;                 /* rk_view.gen the rows came from */
static int32_t ls_bgm;                  /* the host's music key, played again after the Fighter Log's */
static wchar_t ls_who[48];              /* another player's name (left name, header) */
static uint8_t *ls_cpu;                 /* LS_CPU: the CPU FIGHT made to play a replay */
static uint8_t ls_cpu_handle[24];
static int ls_cpu_step;
/* A fight (a row's replay) unloads the menu art and CPU FIGHT loads it again afterwards (its states 10-12:
   MenuResMgr vf12 0x14035C640, then it rebuilds itself 0x1401EF790). The screens that stayed alive under it (the host
   and RANK FIGHT) keep pointers into the old art: the user's game crashed on leaving the history after a replay
   (2026-11-14, freeze log: RankFight draw 0x1402134B3 -> text control 0x140261DB0; FightRanking update 0x14020FF4F ->
   anim control 0x1403BF1D3). WORLD FIGHT (0x14022E730, RANK FIGHT's parent) rebuilds itself when RANK FIGHT ends (its
   state 2 -> 9 / 11, the path it takes after RANK FIGHT's own ranked fights). So once a replay ran: the host and RANK
   FIGHT are never drawn or updated again (RANK FIGHT: network pump only) and leaving the history ends RANK FIGHT
   (task_kill from its own update, as its state 20 does) instead of fading back in: back on WORLD FIGHT. */
static int ls_replayed, ls_kill_rf;

/* v10.6.110: the art is not freed at all (user 2026-11-14: "it still crashes btw after watching other people's history
   replay and exiting": ending RANK FIGHT only moved the crash up, WORLD FIGHT's draw 0x14022DFC3 -> text control
   0x140261DB0 had stale art too). Who frees it: CPU FIGHT itself, state 10 (the fight just made) calls MenuResMgr vf20
   0x1401CE2E0 (add rcx, 0x108; jmp 0x14028ED80 = release every menu sheet) and state 11 (the fight over) vf12
   0x14035C640 (load them again), then rebuilds itself. RANK FIGHT's own online fights never free the menu art, so a
   fight runs fine with it loaded. Both functions are replaced (14-byte jump at their entry, same work in C); called
   from CPU FIGHT's state 10 / 11 (return addresses 0x1401EBF14 / 0x1401EBF5B) while our CPU FIGHT trip runs
   (ls_keep_art), they do nothing: the art stays where the host, RANK FIGHT and WORLD FIGHT point, and leaving the
   history after a replay fades back to the host as without one. ls_replayed (the RANK FIGHT ending above) is only
   set if the art was freed anyway (it should not be); without the replacement Select does not start the trip. */
#define LS_ART_RELEASE   0x1401CE2E0
#define LS_ART_LOAD      0x14035C640
#define LS_ART_RET_REL   0x1401EBF14
#define LS_ART_RET_LOAD  0x1401EBF5B
static volatile int ls_keep_art;
static int ls_art_patched, ls_art_skipped;

/* 1 = skip this call (which 0 = release, 1 = load) coming back to `ret` */
static int ls_art_skip(int which, const void *ret)
{
    if (!ls_keep_art) return 0;
    if (which == 0) return ret == (const void *)RVA(LS_ART_RET_REL);
    return ret == (const void *)RVA(LS_ART_RET_LOAD) && (ls_art_skipped & 1);
}

static __declspec(noinline) uint64_t ls_art_release(uint8_t *mgr)
{
    if (ls_art_skip(0, _ReturnAddress())) {
        ls_art_skipped |= 1;
        elog("rank history screen: CPU FIGHT's replay fight keeps the menu art (release skipped)");
        return 0;
    }
    if (ls_keep_art) ls_replayed = 1;                           /* freed during our trip after all: the old way out */
    return ((uint64_t (*)(void *))RVA(0x14028ED80))(mgr + 0x108);
}

static __declspec(noinline) uint64_t ls_art_load(uint8_t *mgr)
{
    if (ls_art_skip(1, _ReturnAddress())) { ls_art_skipped |= 2; return 0; }   /* still loaded: nothing to load */
    mgr[0x1F8] = 0;
    return ((uint64_t (*)(void *, const void *, int, int))RVA(0x14028EAD0))(mgr + 0x108, RVA(0x140BCDE50), 10, 0);
}
static char ls_watch[MAX_PATH];         /* the replay to play once our Fighter Log has closed */
static uint64_t ls_dl_match;            /* waiting for this shared replay's download, then watch it */
static LONG ls_dl_seq0;
static int ls_guide_on = -1;            /* what we last told the key guide (-1 = not yet, a new Fighter Log) */
static LsObjFn ls_update_orig, ls_fill_orig;
static LsDrawFn ls_draw_orig, ls_rank_draw_orig, ls_info_draw_orig, ls_hub_draw_orig;
static ULONGLONG ls_ini_check;
static FILETIME ls_ini_time;
static DWORD ls_ini_size;
static int ls_ini_seen;

static int ls_ours(const uint8_t *o) { return o && *(const uint32_t *)(o + 0x134) == LS_MAGIC; }
/* v10.6.105: the replay list in the same screen (below) */
static int lr_ours(const uint8_t *o);
static void lr_fill(uint8_t *o);
static void lr_select_flag(uint8_t *o, int after);
static void lr_after_update(uint8_t *o);
static void lr_draw(uint8_t *o, void *ctx);
static RpEntry *lr_rows;
static int lr_n;
static const wchar_t *lr_name(const RpEntry *e, int k);
static int ls_usable(void) { return ls_hooked; }
static int ls_waiting(void) { return ls_phase == LS_WAIT; }
static ULONGLONG ls_wait_age(void) { return GetTickCount64() - ls_since; }

/* the host stopped calling (its screen went away, and our Fighter Log with it) */
static void ls_check_stale(void)
{
    ULONGLONG now = GetTickCount64();
    if (ls_phase == LS_CPU && rp_cpu_menu == ls_cpu && now - rp_cpu_tick < 3000) return;   /* CPU FIGHT / a replay runs */
    if (ls_phase == LS_LEAVE && !ls_kill_rf && now - ls_tick > 300) {   /* RANK FIGHT ended: its frames stopped */
        elog("rank history screen: RANK FIGHT ended after the replay: back on WORLD FIGHT");
        ls_phase = LS_OFF;
        ls_replayed = 0;
        ls_obj = NULL;
        ls_host = NULL;
        return;
    }
    if (ls_phase != LS_OFF && now - ls_tick > 3000) {
        elog("rank history screen: its screen went away (phase %d): closed", ls_phase);
        ls_phase = LS_OFF;
        ls_replayed = ls_kill_rf = ls_keep_art = 0;
        ls_obj = NULL;
        ls_host = NULL;
    }
}

static int ls_covering(void)
{
    ls_check_stale();
    return ls_phase >= LS_FADE_OUT;
}

/* MY HISTORY / HISTORY pressed (any thread): ranked.c already asked for the view */
static void ls_request(int src, const char *name)
{
    if (ls_phase != LS_OFF) return;
    ls_who[0] = 0;
    if (name && name[0] && src == RK_SRC_RANKING)
        MultiByteToWideChar(CP_UTF8, 0, name, -1, ls_who, (int)(sizeof ls_who / sizeof ls_who[0]) - 1);
    ls_who[sizeof ls_who / sizeof ls_who[0] - 1] = 0;
    ls_src = src;
    ls_tick = GetTickCount64();
    ls_since = ls_tick;
    ls_phase = LS_WAIT;
}

static void ls_cancel_wait(void)
{
    if (ls_phase == LS_WAIT) { ls_phase = LS_OFF; rk_hold = 1; }
}

/* ---- the rows ------------------------------------------------------------------------------------------------ */

/* rows from the view (newest first, no Rank Point adjustments: they are not fights); under rk_lock */
static void ls_take_rows_locked(void)
{
    int i, k = 0;
    free(ls_rows);
    ls_rows = NULL;
    ls_n = 0;
    ls_own = rk_view.own;
    ls_gen = rk_view.gen;
    if (rk_view.state != RK_V_READY || rk_view.n <= 0 || !rk_view.m) return;
    ls_rows = (LsRow *)calloc((size_t)rk_view.n, sizeof *ls_rows);
    if (!ls_rows) return;
    for (i = rk_view.n - 1; i >= 0; i--) {
        if (rk_view.m[i].result == RK_ADJUST) continue;
        ls_rows[k].m = rk_view.m[i];
        ls_rows[k].rec = i;
        k++;
    }
    ls_n = k;
}

/* UTF-8 -> UTF-16, at most `max` letters (a pair is not cut) */
static void ls_wide(wchar_t *dst, int max, const char *src)
{
    wchar_t tmp[64];
    int n;
    dst[0] = 0;
    if (!src || !src[0]) return;
    n = MultiByteToWideChar(CP_UTF8, 0, src, -1, tmp, (int)(sizeof tmp / sizeof tmp[0]));
    if (n <= 0) return;
    tmp[63] = 0;
    n = (int)wcslen(tmp);
    if (n > max) {
        n = max;
        if (tmp[n - 1] >= 0xD800 && tmp[n - 1] <= 0xDBFF) n--;   /* a high surrogate without its pair */
    }
    memcpy(dst, tmp, (size_t)n * sizeof(wchar_t));
    dst[n] = 0;
}

static int ls_result_code(int result) { return result == RK_WIN ? 2 : result == RK_LOSS ? 1 : 0; }

/* one 0x2B0-byte log entry from a history record (deck record already initialised at +0x30) */
static void ls_entry(uint8_t *log, const RkMatch *m)
{
    __time64_t tt = (__time64_t)m->time;
    struct tm lt;
    uint8_t *deck = log + 0x30;
    *(uint64_t *)log = m->opp;
    ls_wide((wchar_t *)(log + 0x08), 13, m->opp_name);
    *(int32_t *)(log + 0x24) = m->opp_fighter;
    *(int32_t *)(log + 0x2C) = ls_result_code(m->result);
    *(int32_t *)(deck + 0x150) = m->opp_nation == 0xFF ? 0 : m->opp_nation;
    *(uint32_t *)(deck + 0x1E8) = m->opp_cover;
    *(int32_t *)(deck + 0x1EC) = m->opp_fighter;
    if (m->time && _localtime64_s(&lt, &tt) == 0) {
        uint16_t *d = (uint16_t *)(log + 0x288);
        d[0] = (uint16_t)(lt.tm_year + 1900); d[1] = (uint16_t)(lt.tm_mon + 1); d[2] = (uint16_t)lt.tm_mday;
        d[3] = (uint16_t)lt.tm_hour; d[4] = (uint16_t)lt.tm_min; d[5] = (uint16_t)lt.tm_sec;
    }
    *(int32_t *)(log + 0x298) = 1;
    *(int32_t *)(log + 0x29C) = 0;
    *(uint16_t *)(log + 0x2A8) = (uint16_t)(m->my_nation == 0xFF ? 0 : m->my_nation);
    *(uint16_t *)(log + 0x2AA) = m->my_fighter;
}

/* the fill 0x140202B80 for our Fighter Log: the rows instead of the save's 50 */
static void ls_fill(uint8_t *o)
{
    uint8_t *vec = o + 0x8478, *data;
    int i;
    ((LsVecFn)RVA(LS_RESERVE))(vec, ls_n > 0 ? ls_n : 1);
    ((LsVecFn)RVA(LS_RESIZE))(vec, 0);
    data = *(uint8_t **)(o + 0x8490);
    if (!data) return;
    for (i = 0; i < ls_n; i++) {
        uint8_t *e = data + (size_t)LS_ENTRY * i;
        memset(e, 0, LS_ENTRY);
        *(int32_t *)e = i;
        ((LsDeckInitFn)RVA(LS_DECK_INIT))(e + 8 + 0x30);
        ls_entry(e + 8, &ls_rows[i].m);
        *(int32_t *)(o + 0x8484) = i + 1;
    }
    elog("rank history screen: %d row%s (%s)", ls_n, ls_n == 1 ? "" : "s", ls_own ? "my history" : "another player's");
}

static void ls_fill_hook(uint8_t *o)
{
    int done = 0;
    if (ls_ours(o)) ls_guide_on = -1;
    if (ls_ours(o)) { GUARDED("rank history rows", { ls_fill(o); done = 1; }); }
    else if (lr_ours(o)) { GUARDED("replay screen rows", { lr_fill(o); done = 1; }); }
    if (!done) ls_fill_orig(o);
}

/* ---- making it, the host's frames ----------------------------------------------------------------------------- */

/* a menu task `name` (ctor(mem, mode), `size` bytes) as a child of `host`, as FightSelect makes its screens */
static uint8_t *ls_make_task(uint8_t *host, const char *name, size_t size, uint64_t ctor, uint32_t mode, uint8_t *handle)
{
    uint8_t tmp[64], *node, *obj = NULL;
    void *alloc, *mem;
    const char *p;
    uint32_t crc;
    memset(tmp, 0, sizeof tmp);
    alloc = ((void *(*)(void))RVA(0x1403A41F0))();
    node = ((uint8_t *(*)(void *, void *, void *))RVA(0x1404ED860))(tmp, *(void **)(host + 0xE8), alloc);   /* task_node_new */
    if (!node) return NULL;
    ((void (*)(void *, const char *))RVA(0x140036940))(node + 0x18, name);
    crc = (uint32_t)strlen(name);
    for (p = name; *p; p++) crc = (crc >> 8) ^ ((const uint32_t *)RVA(0x1407C0780))[(crc ^ (uint8_t)*p) & 0xFF];
    *(uint32_t *)(node + 0xA0) = crc;
    alloc = ((void *(*)(void))RVA(0x1403A41F0))();
    mem = (*(void *(**)(void *, size_t, void *))(*(uint8_t **)alloc + 8))(alloc, size, tmp);
    if (mem) obj = ((LsCtorFn)RVA(ctor))(mem, mode);
    if (!obj) return NULL;
    ((void (*)(uint8_t *, void *, void *, void *))RVA(0x1404EEE80))(node, obj, tmp, alloc);   /* task_add */
    ((void (*)(uint8_t *, void *))RVA(0x1404EF0F0))(node, obj);                                 /* task_start */
    memcpy(handle, obj + 0xA8, 8);
    memcpy(handle + 8, obj + 0xB0, 16);
    return obj;
}

static uint8_t *ls_make(uint8_t *host) { return ls_make_task(host, "ReplayRoom", LS_SIZE, LS_CTOR, LS_MAGIC, ls_handle); }

/* the Fighter Log (again) after CPU FIGHT; 0 = could not: fade back to the host */
static int ls_reopen(uint8_t *m, ULONGLONG now)
{
    ls_cpu = NULL;
    ls_watch[0] = 0;
    ls_dl_match = 0;
    ls_obj = ls_make(m);
    ls_since = now;
    if (ls_obj) { ls_phase = LS_OPEN; return 1; }
    elog("rank history screen: the Fighter Log could not be made again: back");
    if (ls_bgm > 0 && ((LsBgmKeyFn)RVA(LS_BGM_KEY))(0) != ls_bgm) ((LsBgmFn)RVA(LS_BGM_IFNEW))(0, ls_bgm, 0, 0);
    ((LsFadeFn)RVA(0x140288770))();
    ls_phase = LS_FADE_IN;
    return 0;
}

/* CPU FIGHT back to where it came from, as its own back does (it fades out and ends) */
static void ls_cpu_leave(void)
{
    ((void (*)(uint32_t, int))RVA(0x140077330))(0x1000032, 0);
    *(int32_t *)(ls_cpu + 0x11C) = 19;
    ls_cpu[0x124] = 1;
    ls_cpu_step = LS_CPU_LEAVING;
}

/* LS_CPU: the CPU FIGHT made after our Fighter Log closed for a replay (replay.c plays replays only through it) */
static void ls_cpu_frame(uint8_t *m, ULONGLONG now)
{
    int idle;
    if (!((LsAliveFn)RVA(0x1400C03C0))(ls_cpu_handle)) {
        elog("rank history screen: CPU FIGHT closed: the Fighter Log again (menu art %s)",
             ls_replayed ? "was freed: RANK FIGHT ends when the history closes" : (ls_art_skipped & 1) ? "kept" : "untouched");
        ls_keep_art = 0;
        ls_reopen(m, now);
        return;
    }
    idle = rp_cpu_menu == ls_cpu && rp_cpu_idle && !game();
    switch (ls_cpu_step) {
    case LS_CPU_START:                                  /* its list is up: ask replay.c to play the file */
        if (idle && rp_mode == RP_OFF && !rp_panel) {
            strcpy_s(rp_watch_file, sizeof rp_watch_file, ls_watch);
            InterlockedExchange(&rp_watch_file_req, 1);
            ls_cpu_step = LS_CPU_ASKED;
            ls_since = now;
        }
        break;
    case LS_CPU_ASKED:
        if (rp_mode != RP_OFF) { ls_cpu_step = LS_CPU_WATCHING; break; }
        if (!rp_watch_file_req && idle) {               /* replay.c refused it: say why in the history */
            char why[160];
            rp_lock_on();
            strcpy_s(why, sizeof why, rp_status);
            rp_lock_off();
            rk_set_status("%s", why[0] ? why : "The replay could not start.");
            elog("rank history screen: replay refused (%s)", why);
            ls_cpu_leave();
        }
        break;
    case LS_CPU_WATCHING:                               /* back on CPU FIGHT's list after the replay */
        if (rp_mode == RP_OFF && rp_watch_req < 0 && !rp_watch_file_req && idle && !rp_panel) ls_cpu_leave();
        break;
    case LS_CPU_LEAVING:
        break;
    }
}

/* every frame of the screen the history was asked on (game thread); 1 = hold that screen's update */
static int ls_host_frame_body(uint8_t *m, int src)
{
    ULONGLONG now = GetTickCount64();
    int state;
    if (ls_phase == LS_OFF || ls_src != src) return 0;
    ls_tick = now;
    switch (ls_phase) {
    case LS_WAIT:
        rk_lock_on();
        state = rk_view.state;
        if (state == RK_V_READY) ls_take_rows_locked();
        rk_lock_off();
        if (state == RK_V_READY) {
            ls_host = m;
            ls_sel = 0;
            ls_watch[0] = 0;
            ls_dl_match = 0;
            ls_replayed = ls_kill_rf = 0;
            ls_bgm = ((LsBgmKeyFn)RVA(LS_BGM_KEY))(0);
            ((LsFadeKindFn)RVA(0x140288890))(7);
            ls_phase = LS_FADE_OUT;
            ls_since = now;
            elog("rank history screen: %d fights ready: fading out", ls_n);
        } else if (state == RK_V_NONE || state == RK_V_ERROR || now - ls_since > 30000) {
            ls_phase = LS_OFF;                                  /* the panel says why */
            if (state != RK_V_NONE && state != RK_V_ERROR) rk_set_status("The history did not load in time.");
            rk_panel = 1;
        }
        return 1;
    case LS_FADE_OUT:
        if (!((LsBoolFn)RVA(0x140288870))() && now - ls_since < 3000) return 1;
        ls_obj = ls_make(m);
        if (!ls_obj) {
            elog("rank history screen: the Fighter Log could not be made: back");
            ((LsFadeFn)RVA(0x140288770))();
            ls_phase = LS_FADE_IN;
            ls_since = now;
            return 1;
        }
        ls_phase = LS_OPEN;
        ls_since = now;
        if (!ls_logged) { ls_logged = 1; elog("rank history screen: Fighter Log %p made under %p", (void *)ls_obj, (void *)m); }
        return 1;
    case LS_OPEN:
        if (((LsAliveFn)RVA(0x1400C03C0))(ls_handle)) {
            /* the screen never started (its setup waits for the menu art): end it rather than stay black */
            if (ls_obj && !ls_obj[0x108] && now - ls_since > 6000 && *(void **)(ls_obj + 0xE8)) {
                elog("rank history screen: the Fighter Log did not start in 6 s: ended");
                ((void (*)(void *))RVA(0x1404EA620))(*(void **)(ls_obj + 0xE8));   /* task_kill, as its state 12 */
                ls_since = now;
            }
            return 1;
        }
        ls_obj = NULL;
        ls_dl_match = 0;
        if (ls_watch[0]) {                                      /* closed to play a row's replay */
            ls_art_skipped = 0;
            ls_keep_art = 1;                                    /* its fight keeps the menu art */
            ls_cpu = ls_make_task(m, "CpuFight", 0x25720, 0x1401F44D0, 0, ls_cpu_handle);
            if (ls_cpu) {
                ls_cpu_step = LS_CPU_START;
                ls_phase = LS_CPU;
                ls_since = now;
                elog("rank history screen: CPU FIGHT %p made to play %s", (void *)ls_cpu, ls_watch);
                return 1;
            }
            ls_keep_art = 0;
            elog("rank history screen: CPU FIGHT could not be made: the Fighter Log again");
            rk_set_status("The replay could not start (CPU FIGHT could not open).");
            ls_reopen(m, now);
            return 1;
        }
        if (ls_replayed) {                                      /* the screens under it have stale art: end RANK FIGHT */
            ls_kill_rf = 1;
            ls_phase = LS_LEAVE;
            ls_since = now;
            elog("rank history screen: closed after a replay: ending RANK FIGHT (WORLD FIGHT rebuilds itself)");
            return 1;
        }
        if (ls_bgm > 0 && ((LsBgmKeyFn)RVA(LS_BGM_KEY))(0) != ls_bgm) ((LsBgmFn)RVA(LS_BGM_IFNEW))(0, ls_bgm, 0, 0);
        ((LsFadeFn)RVA(0x140288770))();
        ls_phase = LS_FADE_IN;
        ls_since = now;
        elog("rank history screen: closed: fading in");
        return 1;
    case LS_CPU:
        ls_cpu_frame(m, now);
        return 1;
    case LS_LEAVE:                                              /* held until RANK FIGHT (and this screen) are gone */
        if (ls_kill_rf && now - ls_since > 1500 && *(void **)(m + 0xE8)) {   /* RANK FIGHT never came: end the host */
            ls_kill_rf = 0;
            elog("rank history screen: RANK FIGHT did not end itself: ending its screen %p instead", (void *)m);
            ((void (*)(void *))RVA(0x1404EA620))(*(void **)(m + 0xE8));
        }
        return 1;
    case LS_FADE_IN:
        if (!((LsBoolFn)RVA(0x140288810))() && now - ls_since < 3000) return 1;
        ls_phase = LS_OFF;
        ls_host = NULL;
        rk_hold = 1;                                            /* the Back key is not the screen's Back too */
        return 1;
    }
    return 0;
}

static int ls_host_frame(uint8_t *m, int src)
{
    int r = 0;
    __try { r = ls_host_frame_body(m, src); } __except (EXCEPTION_EXECUTE_HANDLER) { r = 0; ls_phase = LS_OFF; }
    rk_lock_release_mine();
    return r;
}

/* RANK FIGHT's every frame (ranked.c rk_hub_frame, whatever the host): after a replay only its network pump runs
   (1), and it ends itself when the history closes */
static int ls_rankfight_frame(uint8_t *m)
{
    if (!ls_replayed || ls_phase == LS_OFF || !m) return 0;
    if (ls_kill_rf && *(void **)(m + 0xE8)) {
        ls_kill_rf = 0;
        ls_tick = GetTickCount64();
        elog("rank history screen: RANK FIGHT %p ends itself", (void *)m);
        ((void (*)(void *))RVA(0x1404EA620))(*(void **)(m + 0xE8));   /* task_kill, as its own state 20 */
    }
    return 1;
}

/* the host's draw: nothing while our Fighter Log or its CPU FIGHT covers it; after a replay neither the host nor
   RANK FIGHT is drawn again (stale art) */
static int ls_hide_host(const uint8_t *m)
{
    if (!m || ls_phase == LS_OFF) return 0;
    if (m == ls_host && (ls_phase == LS_OPEN || ls_phase == LS_CPU || ls_phase == LS_LEAVE || ls_replayed)) return 1;
    return ls_replayed && m == rk_hub_menu;
}
static void ls_rank_draw_hook(uint8_t *m, void *ctx) { if (!ls_hide_host(m)) ls_rank_draw_orig(m, ctx); }
static void ls_info_draw_hook(uint8_t *m, void *ctx) { if (!ls_hide_host(m)) ls_info_draw_orig(m, ctx); }
static void ls_hub_draw_hook(uint8_t *m, void *ctx) { if (!ls_hide_host(m)) ls_hub_draw_orig(m, ctx); }

/* ---- choosing a row: watch its replay -------------------------------------------------------------------------
 * User 2026-11-14: "You can't seem to access replays from the rank history though" (Select only said where the file
 * was / downloaded it). Now Select plays it: my own recording (Replays\<stamp>_Ranked[-N].vgr), else a shared
 * replay already downloaded (shared_<match id>_Ranked.vgr), else the shared one is downloaded first (ranked.c's
 * worker, rk_dl_seq) and then played. Playing = our Fighter Log closes (its own Back: slide out, fade out), a CPU
 * FIGHT is made under the host (replays play only through its fight builder, as the main menu's REPLAY row), replay.c
 * plays the file (rp_watch_file_req), CPU FIGHT goes back after it and the Fighter Log opens again. */

static int ls_file_ok(const char *path)
{
    DWORD a = GetFileAttributesA(path);
    return a != INVALID_FILE_ATTRIBUTES && !(a & FILE_ATTRIBUTE_DIRECTORY);
}

/* the replay file of row d on this PC, or "" */
static void ls_row_file(int d, char *path, size_t n)
{
    const RkMatch *m = &ls_rows[d].m;
    const char *dir = rp_folder();
    path[0] = 0;
    if (!dir) return;
    if (ls_own && (m->flags & RK_MF_REPLAY_LOCAL) && m->rstamp[0]) {
        char sfx[8] = "";
        if (m->rsuffix) _snprintf_s(sfx, sizeof sfx, _TRUNCATE, "-%u", m->rsuffix);
        _snprintf_s(path, n, _TRUNCATE, "%s%.15s_Ranked%s.vgr", dir, m->rstamp, sfx);
        if (ls_file_ok(path)) return;
    }
    if (m->match_id) {
        _snprintf_s(path, n, _TRUNCATE, "%sshared_%016llx_Ranked.vgr", dir, (unsigned long long)m->match_id);
        if (ls_file_ok(path)) return;
    }
    path[0] = 0;
}

/* row d has its replay file on this PC (looked up again when the row or a download changes) */
static int ls_hint_sel = -1, ls_hint_file;
static LONG ls_hint_seq;
static int ls_has_file(int d)
{
    if (d < 0 || d >= ls_n || !ls_rows) return 0;
    if (d != ls_hint_sel || ls_hint_seq != rk_dl_seq) {
        char path[MAX_PATH];
        ls_row_file(d, path, sizeof path);
        ls_hint_file = path[0] != 0;
        ls_hint_sel = d;
        ls_hint_seq = rk_dl_seq;
    }
    return ls_hint_file;
}

static int ls_can_select(int d)
{
    return d >= 0 && d < ls_n && ls_rows && (ls_has_file(d) || rk_ugc_ok(ls_rows[d].m.replay));
}

/* The game lets Select through (state 0 -> 1) only when +0x86B8 is set: 0x140202D70 sets it on every cursor move to
   "this entry's deck can be copied" (0x1402006A0: deck_is_valid, not already in a slot) and greys the key guide's
   Select (0x1402BFFD0(+0x4610, 0x65, on)); our rows have no deck, so every press buzzed (user 2026-11-14: "the select
   button won't work"). Ours: set = the row has a replay to play (file or shared), before and after the game's update. */
static void ls_select_flag(uint8_t *o, int after)
{
    int want = ls_can_select(ls_sel);
    if (!after) { o[0x86B8] = (uint8_t)want; return; }
    if (o[0x86B8] != want || ls_guide_on != want) {
        o[0x86B8] = (uint8_t)want;
        ((void (*)(void *, int, uint8_t))RVA(0x1402BFFD0))(o + 0x4610, 0x65, (uint8_t)want);
        ls_guide_on = want;
    }
}

/* close our Fighter Log as its Back does; the host frame then makes CPU FIGHT for `path` */
static void ls_watch_start(uint8_t *o, const char *path)
{
    if (!ls_art_patched) {                                      /* the trip would leave stale art behind */
        rk_set_status("The replay is on this PC: watch it from CPU FIGHT > Replays.");
        return;
    }
    strcpy_s(ls_watch, sizeof ls_watch, path);
    ls_dl_match = 0;
    rk_set_status("");
    *(int32_t *)(o + 0x11C) = 11;
    o[0x124] = 1;
    elog("rank history screen: row replay %s: closing for CPU FIGHT", path);
}

static void ls_select(uint8_t *o, int d)
{
    const RkMatch *m;
    char path[MAX_PATH];
    if (d < 0 || d >= ls_n || !ls_rows) return;
    m = &ls_rows[d].m;
    ls_row_file(d, path, sizeof path);
    if (path[0]) { ls_watch_start(o, path); return; }
    if (!rk_ugc_ok(m->replay)) {
        if (ls_own) rk_set_status("This fight was not recorded on this PC and has no shared replay.");
        else rk_set_status("No shared replay for this fight (only the last %d are shared).", RK_REPLAYS);
        return;
    }
    ls_dl_match = m->match_id;
    ls_dl_seq0 = rk_dl_seq;
    rk_request_replay(m->replay, m->match_id);
}

/* a shared replay asked for by Select finished downloading: play it */
static void ls_download_check(uint8_t *o)
{
    char path[MAX_PATH];
    const char *dir;
    if (!ls_dl_match || rk_dl_seq == ls_dl_seq0) return;
    if (!rk_dl_ok || *(int32_t *)(o + 0x118) != 0 || o[0x124] || !(dir = rp_folder())) { ls_dl_match = 0; return; }
    _snprintf_s(path, sizeof path, _TRUNCATE, "%sshared_%016llx_Ranked.vgr", dir, (unsigned long long)ls_dl_match);
    ls_dl_match = 0;
    if (ls_file_ok(path)) ls_watch_start(o, path);
}

static void ls_update_hook(uint8_t *o)
{
    int ours = ls_ours(o), rep = lr_ours(o);
    if (ours) GUARDED("rank history select flag", ls_select_flag(o, 0));
    if (rep) GUARDED("replay screen select flag", lr_select_flag(o, 0));
    ls_update_orig(o);
    if (rep) GUARDED("replay screen", lr_after_update(o));
    if (!ours) return;
    GUARDED("rank history screen", {
        if (*(int32_t *)(o + 0x118) == 0 && o[0x124] && *(int32_t *)(o + 0x11C) == 1) {
            o[0x124] = 0;                                       /* no deck popup: the replay instead */
            *(int32_t *)(o + 0x11C) = 0;
            ls_select(o, *(int32_t *)(o + 0x8474));
        }
        ls_download_check(o);
        if (*(int32_t *)(o + 0x8484) > 0) ls_sel = ((LsListSelFn)RVA(LS_LIST_SEL))(o + 0x138);
        if (*(int32_t *)(o + 0x118) == 0) ls_select_flag(o, 1);
    });
}

/* ---- vgdd2_ui.ini rankhist_* ---------------------------------------------------------------------------------- */

static int ls_parse(const char *text, LsTune *t)
{
    static const struct { const char *key; size_t off; } fl[] = {
        {"rankhist_rp_dx", offsetof(LsTune, rp_dx)}, {"rankhist_rp_dy", offsetof(LsTune, rp_dy)},
        {"rankhist_rp_h", offsetof(LsTune, rp_h)}, {"rankhist_info_lx", offsetof(LsTune, info_lx)},
        {"rankhist_info_rx", offsetof(LsTune, info_rx)}, {"rankhist_info_y", offsetof(LsTune, info_y)},
        {"rankhist_info_h", offsetof(LsTune, info_h)}, {"rankhist_info_y2", offsetof(LsTune, info_y2)},
        {"rankhist_info_h2", offsetof(LsTune, info_h2)},
        {"rankhist_left_x", offsetof(LsTune, left_x)}, {"rankhist_left_y", offsetof(LsTune, left_y)},
        {"rankhist_left_w", offsetof(LsTune, left_w)}, {"rankhist_right_x", offsetof(LsTune, right_x)},
        {"rankhist_right_y", offsetof(LsTune, right_y)}, {"rankhist_right_w", offsetof(LsTune, right_w)},
        {"rankhist_head_x", offsetof(LsTune, head_x)}, {"rankhist_head_y", offsetof(LsTune, head_y)},
        {"rankhist_head_h", offsetof(LsTune, head_h)}, {"rankhist_text_h", offsetof(LsTune, text_h)},
    };
    const char *p = text;
    int any = 0;
    size_t i;
    while (*p) {
        char key[40], *end;
        const char *e = p;
        size_t n = 0;
        while (*e && *e != '\n') e++;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        while (p < e && n < sizeof key - 1 && (isalnum((unsigned char)*p) || *p == '_')) key[n++] = (char)tolower((unsigned char)*p++);
        key[n] = 0;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        if (n && p < e && *p == '=') {
            float f = strtof(p + 1, &end);
            if (end != p + 1 && end <= e && f > -4000 && f < 4000)
                for (i = 0; i < sizeof fl / sizeof fl[0]; i++)
                    if (!strcmp(key, fl[i].key)) { *(float *)((uint8_t *)t + fl[i].off) = f; any = 1; }
        }
        p = *e ? e + 1 : e;
    }
    if (t->rp_h < 6) t->rp_h = 6;
    if (t->info_h < 6) t->info_h = 6;
    if (t->info_h2 < 6) t->info_h2 = 6;
    if (t->text_h < 8) t->text_h = 8;
    if (t->head_h < 8) t->head_h = 8;
    if (t->left_w < 60) t->left_w = 60;
    if (t->right_w < 60) t->right_w = 60;
    return any;
}

static void ls_tune_poll(void)
{
    WIN32_FILE_ATTRIBUTE_DATA a;
    ULONGLONG now = GetTickCount64();
    int seen;
    if (!cb_ini_path[0] || now - ls_ini_check < 500) return;
    ls_ini_check = now;
    seen = GetFileAttributesExA(cb_ini_path, GetFileExInfoStandard, &a) != 0;
    if (seen && ls_ini_seen && !CompareFileTime(&a.ftLastWriteTime, &ls_ini_time) && a.nFileSizeLow == ls_ini_size) return;
    if (!seen && !ls_ini_seen) return;
    ls_ini_seen = seen;
    ls_t = ls_default;
    if (seen) {
        char buf[8192];
        FILE *f = NULL;
        size_t n;
        ls_ini_time = a.ftLastWriteTime; ls_ini_size = a.nFileSizeLow;
        if (fopen_s(&f, cb_ini_path, "rb") == 0 && f) {
            n = fread(buf, 1, sizeof buf - 1, f);
            fclose(f);
            buf[n] = 0;
            ls_parse(buf, &ls_t);
        }
    }
    elog("rank history screen: text places %s", seen ? "from " CB_INI : "built-in");
}

/* ---- text in the game's font ----------------------------------------------------------------------------------- */

#define LS_WHITE  0xFFFFFFFFu
#define LS_GREY   0xC8CCD6FFu
#define LS_DIM    0x9AA0AEFFu
#define LS_GOLD   0xFFD648FFu
#define LS_BLUE   0x82B4FFFFu
#define LS_GREEN  0x78DC8CFFu
#define LS_RED    0xFF6464FFu
#define LS_YELLOW 0xFFD25AFFu
#define LS_SHADOW 0x000000C8u

typedef struct { uint32_t hash; float h, w; } LsWidth;
static LsWidth ls_widths[512];

static uint32_t ls_hash(const wchar_t *s, float h)
{
    uint32_t x = 2166136261u ^ (uint32_t)(h * 16.0f);
    while (*s) { x ^= (uint32_t)*s++; x *= 16777619u; }
    return x ? x : 1;
}

/* the width the game gives s at height h (drawn once invisibly, then remembered) */
static float ls_measure(void *ctx, const wchar_t *s, float h)
{
    uint32_t k = ls_hash(s, h);
    LsWidth *e = &ls_widths[k % 512];
    if (e->hash == k && e->h == h) return e->w;
    e->hash = k;
    e->h = h;
    e->w = (float)cb_text(ctx, -4000.0f, -4000.0f, h, s, 0xFFFFFF00u);
    return e->w;
}

/* left (align 0), centred (1) or right (2) on x; top at y; a soft shadow under it */
static void ls_text(void *ctx, float x, float y, float h, const wchar_t *s, uint32_t colour, int align)
{
    float w;
    if (!s || !s[0]) return;
    if (align) {
        w = ls_measure(ctx, s, h);
        x -= align == 1 ? w / 2 : w;
    }
    cb_text(ctx, x + h * 0.07f, y + h * 0.07f, h, s, (LS_SHADOW & 0xFFFFFF00u) | (colour & 0xFF) * 0xC8 / 0xFF);
    cb_text(ctx, x, y, h, s, colour);
}

static void ls_textf(void *ctx, float x, float y, float h, uint32_t colour, int align, const char *fmt, ...)
{
    char b[256];
    wchar_t w[256];
    va_list ap;
    va_start(ap, fmt);
    _vsnprintf_s(b, sizeof b, _TRUNCATE, fmt, ap);
    va_end(ap);
    if (MultiByteToWideChar(CP_UTF8, 0, b, -1, w, 256) <= 0) return;
    w[255] = 0;
    ls_text(ctx, x, y, h, w, colour, align);
}

/* s (UTF-8) word-wrapped into width w from (x, y); returns the y under it */
static float ls_wrap(void *ctx, float x, float y, float w, float h, uint32_t colour, const char *s)
{
    wchar_t all[300], line[300];
    int i = 0, n;
    if (!s || !s[0]) return y;
    n = MultiByteToWideChar(CP_UTF8, 0, s, -1, all, 300);
    if (n <= 0) return y;
    all[299] = 0;
    n = (int)wcslen(all);
    while (i < n) {
        int j = i, best = -1, k;
        while (all[i] == L' ') i++;
        if (i >= n) break;
        j = i;
        for (;;) {                                  /* the longest run of words that fits */
            int e = j;
            while (e < n && all[e] != L' ') e++;
            memcpy(line, all + i, (size_t)(e - i) * sizeof(wchar_t));
            line[e - i] = 0;
            if (best >= 0 && ls_measure(ctx, line, h) > w) break;
            best = e;
            if (e >= n) break;
            j = e + 1;
        }
        k = best - i;
        if (k <= 0) break;
        memcpy(line, all + i, (size_t)k * sizeof(wchar_t));
        line[k] = 0;
        ls_text(ctx, x, y, h, line, colour, 0);
        y += h * 1.18f;
        i = best;
    }
    return y;
}

/* ---- drawing what the rows do not say ------------------------------------------------------------------------- */

typedef struct {                        /* read under rk_lock once a frame */
    int ok, own, confirming, flags_n, past_n, n;
    RkHistHead head;
    RkPast past;
    char flag[RK_FLAGS][120];
    uint8_t flag_red[RK_FLAGS];
    char status[160];
} LsLive;

static void ls_live(LsLive *v)
{
    memset(v, 0, sizeof *v);
    rk_lock_on();
    if (rk_view.gen == ls_gen && rk_view.state == RK_V_READY) {
        int i;
        v->ok = 1;
        v->own = rk_view.own;
        v->confirming = rk_view.confirming;
        v->head = rk_view.head;
        v->n = rk_view.n;
        v->flags_n = rk_view.flags_n;
        for (i = 0; i < rk_view.flags_n && i < RK_FLAGS; i++) {
            strcpy_s(v->flag[i], sizeof v->flag[i], rk_view.flag[i]);
            v->flag_red[i] = rk_view.flag_red[i];
        }
        v->past_n = rk_view.past_n;
        if (rk_view.past_n > 0) v->past = rk_view.past[rk_view.past_n - 1];
    }
    strcpy_s(v->status, sizeof v->status, rk_status);
    rk_lock_off();
}

static int ls_conf_of(int rec)
{
    int c = RK_C_WAIT;
    rk_lock_on();
    if (rk_view.gen == ls_gen && rk_view.conf && rec >= 0 && rec < rk_view.n) c = rk_view.conf[rec];
    rk_lock_off();
    return c;
}

static uint32_t ls_result_colour(int r) { return r == RK_WIN ? LS_GOLD : r == RK_LOSS ? LS_BLUE : LS_GREY; }

/* how the fight ended, from the history owner's side (eFightEndReason: 1-7 won by, 8-14 lost by, 15 draw) */
static const char *ls_end_text(const RkMatch *m)
{
    static const char *const won[7] = {"by damage", "opponent decked out", "opponent had no vanguard", "opponent's penalty",
                                       "opponent disconnected", "opponent's time ran out", "opponent surrendered"};
    static const char *const lost[7] = {"by damage", "decked out", "no vanguard", "penalty", "disconnected",
                                        "time ran out", "surrendered"};
    if (m->end >= 1 && m->end <= 7) return won[m->end - 1];
    if (m->end >= 8 && m->end <= 14) return lost[m->end - 8];
    if (m->end == 15) return "draw";
    if (m->end == RK_END_QUIT) return "left the fight (game closed)";
    return "";
}

/* user 2026-11-14: "turns and time can definitely fit in the row": per row, in the top band beside WIN / LOSE,
   left: the date / the confirmation, right: turns and length / how it ended; between the labels the RP change */
static void ls_draw_rows(uint8_t *o, void *ctx)
{
    int i, items = *(int32_t *)(o + 0x140);
    for (i = 0; i < items; i++) {
        float out[8], x, y;
        int a, b, d, conf;
        const RkMatch *m;
        __time64_t tt;
        struct tm lt;
        if (*(int32_t *)(o + 0x160) == 0) {
            int k = *(int32_t *)(o + 0x1AC) + 1;
            a = i / k; b = i % k; d = b;
        } else {
            int k = *(int32_t *)(o + 0x1A8) + 1;
            a = i % k; b = i / k; d = b;
        }
        memset(out, 0, sizeof out);
        if (!((LsListPosFn)RVA(LS_LISTPOS))(o + 0x2C8, out, a, b)) continue;
        if (d < 0 || d >= ls_n) continue;
        m = &ls_rows[d].m;
        x = out[0];
        y = out[1];
        ls_textf(ctx, x + ls_t.rp_dx, y + ls_t.rp_dy, ls_t.rp_h, ls_result_colour(m->result), 1, "%+d RP",
                 m->rp_after - m->rp_before);
        tt = (__time64_t)m->time;
        if (m->time && _localtime64_s(&lt, &tt) == 0)
            ls_textf(ctx, x + ls_t.info_lx, y + ls_t.info_y, ls_t.info_h, LS_GREY, 0, "%02d/%02d  %02d:%02d",
                     lt.tm_mon + 1, lt.tm_mday, lt.tm_hour, lt.tm_min);
        conf = rk_sid_ok(m->opp) ? ls_conf_of(ls_rows[d].rec) : -1;     /* v10.6.140: game server ids too */
        ls_textf(ctx, x + ls_t.info_lx, y + ls_t.info_y2, ls_t.info_h2,
                 conf == RK_C_OK ? LS_GREEN : conf == RK_C_DISPUTED ? LS_RED : LS_DIM, 0, "%s",
                 conf < 0 ? "OPPONENT NOT RECORDED" : conf == RK_C_OK ? "CONFIRMED" : conf == RK_C_DISPUTED ? "NOT CONFIRMED" :
                 conf == RK_C_UNKNOWN ? "NO OPPONENT HISTORY" : "checking...");
        if (m->end == RK_END_QUIT)
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y, ls_t.info_h, LS_GREY, 2, "%s", "no result");
        else if (m->turns)
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y, ls_t.info_h, LS_WHITE, 2, "%u turn%s   %um %02us", m->turns,
                     m->turns == 1 ? "" : "s", m->seconds / 60, m->seconds % 60);
        else if (m->seconds)
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y, ls_t.info_h, LS_WHITE, 2, "%um %02us", m->seconds / 60,
                     m->seconds % 60);
        ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y2, ls_t.info_h2, LS_GREY, 2, "%s", ls_end_text(m));
    }
}

static void ls_draw_left(void *ctx, const LsLive *v)
{
    float x = ls_t.left_x, y = ls_t.left_y, w = ls_t.left_w, h = ls_t.text_h;
    int i;
    if (!v->ok) return;
    ls_textf(ctx, x, y, h, LS_DIM, 0, "SEASON %s", v->head.season);
    y += h * 1.4f;
    ls_textf(ctx, x, y, h * 1.9f, LS_GOLD, 0, "%d RP", v->head.rp);
    y += h * 2.2f;
    ls_textf(ctx, x, y, h, LS_GREY, 0, "Best %d RP", v->head.best_rp);
    y += h * 1.3f;
    ls_textf(ctx, x, y, h * 1.1f, LS_WHITE, 0, "%u W   %u L", v->head.wins, v->head.losses);
    y += h * 1.4f;
    if (v->head.draws) { ls_textf(ctx, x, y, h, LS_GREY, 0, "%u draw%s", v->head.draws, v->head.draws == 1 ? "" : "s"); y += h * 1.3f; }
    if (v->own && v->past_n > 0) {
        y += h * 0.3f;
        ls_textf(ctx, x, y, h * 0.9f, LS_DIM, 0, "Last season %s", v->past.season);
        y += h * 1.1f;
        ls_textf(ctx, x, y, h * 0.9f, LS_DIM, 0, "%d RP, %u W %u L", v->past.final_rp, v->past.wins, v->past.losses);
        y += h * 1.2f;
    }
    y += h * 0.8f;
    if (!v->flags_n) {
        ls_text(ctx, x, y, h, v->confirming ? L"Checking opponents..." : L"No warnings.", v->confirming ? LS_DIM : LS_GREEN, 0);
        return;
    }
    for (i = 0; i < v->flags_n; i++) {
        y = ls_wrap(ctx, x, y, w, h * 0.95f, v->flag_red[i] ? LS_RED : LS_YELLOW, v->flag[i]);
        y += h * 0.35f;
    }
    if (v->confirming) ls_text(ctx, x, y, h * 0.9f, L"Checking opponents...", LS_DIM, 0);
}

static void ls_draw_right(void *ctx, const LsLive *v)
{
    float x = ls_t.right_x, y = ls_t.right_y, w = ls_t.right_w, h = ls_t.text_h;
    const RkMatch *m;
    char buf[200], name[48];
    int conf;
    if (ls_sel >= 0 && ls_sel < ls_n && ls_rows) {
        m = &ls_rows[ls_sel].m;
        rk_name(name, sizeof name, m->opp_name);
        _snprintf_s(buf, sizeof buf, _TRUNCATE, "vs %s", name[0] ? name : "?");
        y = ls_wrap(ctx, x, y, w, h * 1.1f, LS_WHITE, buf);
        y += h * 0.1f;
        ls_textf(ctx, x, y, h, ls_result_colour(m->result), 0, "%d -> %d RP", m->rp_before, m->rp_after);
        y += h * 1.5f;
        _snprintf_s(buf, sizeof buf, _TRUNCATE, "%s vs %s", rk_nation_name(m->my_nation), rk_nation_name(m->opp_nation));
        y = ls_wrap(ctx, x, y, w, h, LS_GREY, buf);
        y += h * 0.5f;
        conf = ls_conf_of(ls_rows[ls_sel].rec);
        /* v10.6.140: the cause is a SteamID the engine could not get (10.6.49-139 Ranked), not the player's version */
        if (!rk_sid_ok(m->opp)) y = ls_wrap(ctx, x, y, w, h, LS_DIM, "The opponent's SteamID was not recorded in this fight, so it cannot be checked");
        else if (conf == RK_C_OK) y = ls_wrap(ctx, x, y, w, h, LS_GREEN, "Confirmed by the opponent's own history");
        else if (conf == RK_C_DISPUTED) y = ls_wrap(ctx, x, y, w, h, LS_RED, "NOT confirmed by the opponent's own history");
        else if (conf == RK_C_UNKNOWN) y = ls_wrap(ctx, x, y, w, h, LS_DIM, "The opponent has no published history");
        else y = ls_wrap(ctx, x, y, w, h, LS_DIM, "Checking the opponent's history...");
        y += h * 0.5f;
        if (ls_dl_match == m->match_id && m->match_id) y = ls_wrap(ctx, x, y, w, h, LS_GOLD, "Downloading the replay...");
        else if (ls_has_file(ls_sel)) y = ls_wrap(ctx, x, y, w, h, LS_GOLD, "Select: watch the replay");
        else if (rk_ugc_ok(m->replay)) y = ls_wrap(ctx, x, y, w, h, LS_GOLD, "Select: download and watch the replay");
        else y = ls_wrap(ctx, x, y, w, h, LS_DIM, "No replay of this fight");
        y += h * 0.6f;
    } else if (!ls_n) {
        y = ls_wrap(ctx, x, y, w, h, LS_GREY, "No ranked fights this season yet.");
    }
    if (v->status[0]) ls_wrap(ctx, x, y, w, h * 0.95f, LS_YELLOW, v->status);
}

static void ls_draw(uint8_t *o, void *ctx)
{
    uint8_t *ui = *(uint8_t **)RVA(LS_UI_MGR);
    int state = *(int32_t *)(o + 0x118);
    LsLive v;
    if (!ctx || !o[0x108] || !ui || !ui[0x120] || cb_fh(0) <= 0) return;
    if (state != 0 && state != 1 && state != 3 && state != 5) return;   /* fading / sliding: the rows move */
    ls_tune_poll();
    ls_live(&v);
    if (!ls_own && ls_who[0]) ls_text(ctx, ls_t.head_x, ls_t.head_y, ls_t.head_h, ls_who, LS_WHITE, 0);
    ls_draw_rows(o, ctx);
    ls_draw_left(ctx, &v);
    ls_draw_right(ctx, &v);
}

static void ls_draw_hook(uint8_t *o, void *ctx)
{
    ls_draw_orig(o, ctx);
    if (ls_ours(o)) { GUARDED("rank history draw", ls_draw(o, ctx)); }
    else if (lr_ours(o)) { GUARDED("replay screen draw", lr_draw(o, ctx)); }
}

/* ---- the title and the left name ------------------------------------------------------------------------------ */

/* the fight menu sheet's "RANK HISTORY" (build-icons): one or two parts on a page, 52 high like the game's titles */
static int ls_title_art(const uint8_t *sheet)
{
    const uint8_t *rec, *gtsh;
    uint32_t n, k;
    if (!nav_sheet_has(sheet, LS_TITLE_SPRITE)) return 0;
    rec = *(const uint8_t *const *)(sheet + 0x20) + 12 * (size_t)LS_TITLE_SPRITE;
    gtsh = *(const uint8_t *const *)(sheet + 0x18);
    n = *(const uint32_t *)rec;
    if (n < 1 || n > 4) return 0;
    for (k = 0; k < n; k++) {
        const uint8_t *p = gtsh + *(const uint32_t *)(rec + 4) + 52 * k;
        if (*(const int32_t *)p < 0 || *(const uint16_t *)(p + 14) != 52) return 0;
    }
    return 1;
}

static void ls_title_cb(Regs *r)
{
    GUARDED("rank history title", {
        if (ls_ours((const uint8_t *)r->r14))
            r->r9 = ls_title_art((const uint8_t *)r->rsi) ? LS_TITLE_SPRITE : LS_TITLE_GAME;
        else if (lr_ours((const uint8_t *)r->r14)) r->r9 = 12;   /* the game's REPLAY */
    });
}

static void ls_lname_cb(Regs *r)
{
    GUARDED("rank history left name", {
        if (ls_ours((const uint8_t *)r->r13) && !ls_own && ls_who[0]) r->r8 = (uint64_t)(uintptr_t)ls_who;
        else if (lr_ours((const uint8_t *)r->r13)) {            /* the recorder: row in the entry's +0x00 (rbp+0x20) */
            uint64_t row = *(const uint64_t *)(r->rbp + 0x20);
            if (row < (uint64_t)lr_n && lr_rows) r->r8 = (uint64_t)(uintptr_t)lr_name(&lr_rows[row], 0);
        }
    });
}

/* ---- v10.6.105: the replay list as the game's Fighter Log screen ----------------------------------------------
 * User 2026-11-14: "Can we also make the replay screen something along the same lines (so that it's now a separate
 * screen instead of an overlay on top of CPU FIGHT)". The list is still CPU FIGHT's (replays play only through its
 * fight builder, replay.c), but whatever opens it (F8 / the REPLAYS button: rp_open; the main menu's REPLAY row:
 * mainrow.c rp_open / rp_panel = 1) now shows the game's own Fighter Log screen (ours = ctor mode LR_MAGIC) as a child
 * of that CPU FIGHT, one row per recording (rp_scan's list: newest first, both players' names, Fighters and nations
 * from the recording's flat records, WIN / LOSE from the recorder's side), the date and mode left in the row's top
 * band, turns / decisions and how it ended (or why it can't play) right of it; left of the list the count, right of
 * it the chosen recording. rp_panel stays the "the list is open" flag (CPU FIGHT is held while it is set, mainrow.c
 * reads it). Select = the Fighter Log closes as its Back does, then (CPU FIGHT idle) replay.c plays the file
 * (rp_watch_file_req); after the replay CPU FIGHT is back on its list and the Fighter Log opens again. Back = CPU
 * FIGHT fades in (opened from the main menu: it stays black and mainrow.c sends CPU FIGHT back to the main menu).
 * CPU FIGHT itself survives fights (it rebuilds after them), so nothing goes stale here. Title: the game's REPLAY
 * (fight menu sheet sprite 12). */

#define LR_MAGIC        0x52504C52u     /* "RLPR" */
#define LR_TITLE        12              /* fight menu sheet: "REPLAY" */
#define LR_VT_CPU_DRAW  0x1407BBBA8     /* menu::CpuFight vtable 0x1407BBAB0 + 31 * 8 (cpubutton.c wraps it first) */

enum { LR_OFF = 0, LR_FADE_OUT, LR_OPEN, LR_WATCH, LR_FADE_IN };
enum { LR_W_ASKED = 0, LR_W_PLAYING };

static volatile int lr_phase;
static int lr_hooked, lr_wstep, lr_sel, lr_guide_on = -1, lr_logged, lr_again;
static uint8_t *lr_host, *lr_obj;
static uint8_t lr_handle[24];
static ULONGLONG lr_since;
static char lr_watch[MAX_PATH];
static int32_t lr_bgm;
static LsDrawFn lr_cpu_draw_orig;

static int lr_native(void) { return lr_hooked; }
static int lr_busy(void) { return lr_phase != LR_OFF; }
static int lr_ours(const uint8_t *o) { return o && *(const uint32_t *)(o + 0x134) == LR_MAGIC; }

static void lr_take_rows(void)
{
    free(lr_rows);
    lr_rows = NULL;
    lr_n = 0;
    rp_lock_on();
    if (rp_list && rp_list_n > 0) {
        lr_rows = (RpEntry *)malloc((size_t)rp_list_n * sizeof *lr_rows);
        if (lr_rows) { memcpy(lr_rows, rp_list, (size_t)rp_list_n * sizeof *lr_rows); lr_n = rp_list_n; }
    }
    rp_lock_off();
}

/* the name a recording shows for slot k */
static const wchar_t *lr_name(const RpEntry *e, int k)
{
    if (e->name[k][0]) return e->name[k];
    if (e->cpu[k]) return L"CPU";
    return k == 0 ? L"You" : L"Opponent";
}

/* a log entry (+0x30 deck record initialised) from a recording; +0x00 = the row (the left name hook reads it) */
static void lr_entry(uint8_t *log, const RpEntry *e, int row)
{
    __time64_t tt = (__time64_t)e->started;
    struct tm lt;
    uint8_t *deck = log + 0x30;
    const wchar_t *right = lr_name(e, 1);
    size_t n = wcslen(right);
    *(uint64_t *)log = (uint64_t)row;
    if (n > 13) n = 13;
    memcpy(log + 0x08, right, n * sizeof(wchar_t));
    ((wchar_t *)(log + 0x08))[n] = 0;
    *(int32_t *)(log + 0x24) = e->fighter[1];
    *(int32_t *)(log + 0x2C) = e->outcome == 2 ? 2 : e->outcome == 1 ? 1 : 0;
    *(int32_t *)(deck + 0x150) = e->nation[1];
    *(int32_t *)(deck + 0x1EC) = e->fighter[1];
    if (e->started && _localtime64_s(&lt, &tt) == 0) {
        uint16_t *d = (uint16_t *)(log + 0x288);
        d[0] = (uint16_t)(lt.tm_year + 1900); d[1] = (uint16_t)(lt.tm_mon + 1); d[2] = (uint16_t)lt.tm_mday;
        d[3] = (uint16_t)lt.tm_hour; d[4] = (uint16_t)lt.tm_min; d[5] = (uint16_t)lt.tm_sec;
    }
    *(int32_t *)(log + 0x298) = 1;
    *(uint16_t *)(log + 0x2A8) = e->nation[0];
    *(uint16_t *)(log + 0x2AA) = e->fighter[0];
}

static void lr_fill(uint8_t *o)
{
    uint8_t *vec = o + 0x8478, *data;
    int i;
    lr_guide_on = -1;
    ((LsVecFn)RVA(LS_RESERVE))(vec, lr_n > 0 ? lr_n : 1);
    ((LsVecFn)RVA(LS_RESIZE))(vec, 0);
    data = *(uint8_t **)(o + 0x8490);
    if (!data) return;
    for (i = 0; i < lr_n; i++) {
        uint8_t *e = data + (size_t)LS_ENTRY * i;
        memset(e, 0, LS_ENTRY);
        *(int32_t *)e = i;
        ((LsDeckInitFn)RVA(LS_DECK_INIT))(e + 8 + 0x30);
        lr_entry(e + 8, &lr_rows[i], i);
        *(int32_t *)(o + 0x8484) = i + 1;
    }
    elog("replay screen: %d recording%s", lr_n, lr_n == 1 ? "" : "s");
}

static int lr_can_select(int d) { return d >= 0 && d < lr_n && lr_rows && lr_rows[d].ok; }

/* +0x86B8 = the chosen row can be played (the game's Select test), as for the rank history */
static void lr_select_flag(uint8_t *o, int after)
{
    int want = lr_can_select(lr_sel);
    if (!after) { o[0x86B8] = (uint8_t)want; return; }
    if (o[0x86B8] != want || lr_guide_on != want) {
        o[0x86B8] = (uint8_t)want;
        ((void (*)(void *, int, uint8_t))RVA(0x1402BFFD0))(o + 0x4610, 0x65, (uint8_t)want);
        lr_guide_on = want;
    }
}

static void lr_after_update(uint8_t *o)
{
    if (*(int32_t *)(o + 0x118) == 0 && o[0x124] && *(int32_t *)(o + 0x11C) == 1) {
        int d = *(int32_t *)(o + 0x8474);
        o[0x124] = 0;                                           /* no deck popup: play it */
        *(int32_t *)(o + 0x11C) = 0;
        if (lr_can_select(d)) {
            strcpy_s(lr_watch, sizeof lr_watch, lr_rows[d].path);
            *(int32_t *)(o + 0x11C) = 11;                       /* close as its Back does */
            o[0x124] = 1;
            elog("replay screen: %s chosen: closing for CPU FIGHT", lr_watch);
        }
    }
    if (*(int32_t *)(o + 0x8484) > 0) lr_sel = ((LsListSelFn)RVA(LS_LIST_SEL))(o + 0x138);
    if (*(int32_t *)(o + 0x118) == 0) lr_select_flag(o, 1);
}

static void lr_bgm_back(void)
{
    if (lr_bgm > 0 && ((LsBgmKeyFn)RVA(LS_BGM_KEY))(0) != lr_bgm) ((LsBgmFn)RVA(LS_BGM_IFNEW))(0, lr_bgm, 0, 0);
}

/* the Fighter Log over CPU FIGHT `m` (fade out first); again = after a replay / a refused one (CPU FIGHT not shown) */
static void lr_begin(uint8_t *m, ULONGLONG now, int again)
{
    lr_again = again;
    lr_take_rows();
    lr_host = m;
    lr_sel = 0;
    lr_watch[0] = 0;
    ((LsFadeKindFn)RVA(0x140288890))(7);
    lr_phase = LR_FADE_OUT;
    lr_since = now;
}

/* every CPU FIGHT frame (replay.c rp_menu_frame, game thread); 1 = hold CPU FIGHT's update */
static int lr_cpu_frame_body(uint8_t *m)
{
    ULONGLONG now = GetTickCount64();
    int idle = rp_cpu_menu == m && rp_cpu_idle && !game();
    if (!lr_hooked) return 0;
    switch (lr_phase) {
    case LR_OFF:
        if (!rp_panel || !idle) return 0;                       /* nobody asked for the list */
        lr_bgm = ((LsBgmKeyFn)RVA(LS_BGM_KEY))(0);
        lr_begin(m, now, 0);
        return 1;
    case LR_FADE_OUT:
        if (m != lr_host) return 0;
        if (!((LsBoolFn)RVA(0x140288870))() && now - lr_since < 3000) return 1;
        lr_obj = ls_make_task(m, "ReplayRoom", LS_SIZE, LS_CTOR, LR_MAGIC, lr_handle);
        lr_since = now;
        if (!lr_obj) {
            elog("replay screen: the Fighter Log could not be made: CPU FIGHT again");
            rp_panel = 0;
            rp_hold = 1;
            ((LsFadeFn)RVA(0x140288770))();
            lr_phase = LR_FADE_IN;
            return 1;
        }
        if (!lr_logged) { lr_logged = 1; elog("replay screen: Fighter Log %p made under CPU FIGHT %p", (void *)lr_obj, (void *)m); }
        lr_phase = LR_OPEN;
        return 1;
    case LR_OPEN:
        if (m != lr_host) return 0;
        if (((LsAliveFn)RVA(0x1400C03C0))(lr_handle)) {
            if (lr_obj && !lr_obj[0x108] && now - lr_since > 6000 && *(void **)(lr_obj + 0xE8)) {
                elog("replay screen: the Fighter Log did not start in 6 s: ended");
                ((void (*)(void *))RVA(0x1404EA620))(*(void **)(lr_obj + 0xE8));
                lr_since = now;
            }
            return 1;
        }
        lr_obj = NULL;
        if (lr_watch[0]) {                                      /* chosen: replay.c plays it this very frame */
            strcpy_s(rp_watch_file, sizeof rp_watch_file, lr_watch);
            InterlockedExchange(&rp_watch_file_req, 1);
            lr_wstep = LR_W_ASKED;
            lr_phase = LR_WATCH;
            lr_since = now;
            return 0;
        }
        rp_panel = 0;                                           /* Back: the list is closed */
        rp_hold = 1;
        lr_bgm_back();
        if (m == mr_cpu) {                                      /* the main menu's row: CPU FIGHT goes back (black) */
            lr_phase = LR_OFF;
            lr_host = NULL;
            elog("replay screen: closed (main menu REPLAY row: back to the main menu)");
            return 1;
        }
        ((LsFadeFn)RVA(0x140288770))();
        lr_phase = LR_FADE_IN;
        lr_since = now;
        elog("replay screen: closed: CPU FIGHT fades in");
        return 1;
    case LR_WATCH:
        if (m != lr_host) return 0;
        if (lr_wstep == LR_W_ASKED) {
            if (rp_watch_file_req) return 0;                    /* not taken yet */
            if (rp_mode != RP_OFF) { lr_wstep = LR_W_PLAYING; rp_panel = 0; return 0; }   /* the fight runs */
            if (idle) {                                         /* replay.c refused it (status says why): the list */
                elog("replay screen: replay refused: the list again");
                lr_begin(m, now, 1);
                return 1;
            }
            return 0;
        }
        if (rp_mode == RP_OFF && idle && !rp_watch_file_req && rp_watch_req < 0) {   /* back from the replay */
            rp_panel = 1;
            lr_begin(m, now, 1);
            elog("replay screen: back from the replay: the list again");
            return 1;
        }
        return 0;
    case LR_FADE_IN:
        if (m != lr_host) return 0;
        if (!((LsBoolFn)RVA(0x140288810))() && now - lr_since < 3000) return 0;
        lr_phase = LR_OFF;
        lr_host = NULL;
        return 0;
    }
    return 0;
}

static int lr_cpu_frame(uint8_t *m)
{
    int r = 0;
    __try { r = lr_cpu_frame_body(m); } __except (EXCEPTION_EXECUTE_HANDLER) { r = 0; lr_phase = LR_OFF; rp_panel = 0; }
    return r;
}

/* CPU FIGHT not drawn (user 2026-11-14: the main menu's REPLAY "goes to the cpu fight screen and freezes for a bit
   before going to the new screen"): the main menu row's CPU FIGHT only carries the list (black until the list fades
   in, and while it goes back to the main menu); any CPU FIGHT while our list covers it, while a replay is being
   started, and after a replay until the list is back. During the replay's fight it draws as usual. */
static int lr_cpu_hidden(const uint8_t *m)
{
    if (!m || !lr_hooked || game()) return 0;
    if (m == mr_cpu && mr_phase != MR_NONE) return 1;
    if (m != lr_host) return 0;
    return lr_phase == LR_OPEN || lr_phase == LR_WATCH || (lr_phase == LR_FADE_OUT && lr_again);
}

static void lr_cpu_draw_hook(uint8_t *m, void *ctx)
{
    int hide = 0;
    GUARDED("replay screen CPU FIGHT draw", hide = lr_cpu_hidden(m));
    if (!hide) lr_cpu_draw_orig(m, ctx);
}

/* ---- the replay rows' text ---- */

static const char *lr_end_text(int reason)
{
    RkMatch m;
    if (reason < 0) return "";
    memset(&m, 0, sizeof m);
    m.end = (uint8_t)reason;
    return ls_end_text(&m);
}

static const char *lr_kind_short(int kind)
{
    switch (kind) {
    case 0: return "CPU FIGHT";
    case 1: return "RANKED";
    case 2: return "FREE / ROOM";
    case 3: case 4: case 5: return "STORY";
    case 9: return "D SKILL";
    }
    return "FIGHT";
}

static void lr_draw_rows(uint8_t *o, void *ctx)
{
    int i, items = *(int32_t *)(o + 0x140);
    for (i = 0; i < items; i++) {
        float out[8], x, y;
        int a, b, d;
        const RpEntry *e;
        __time64_t tt;
        struct tm lt;
        if (*(int32_t *)(o + 0x160) == 0) {
            int k = *(int32_t *)(o + 0x1AC) + 1;
            a = i / k; b = i % k; d = b;
        } else {
            int k = *(int32_t *)(o + 0x1A8) + 1;
            a = i % k; b = i / k; d = b;
        }
        memset(out, 0, sizeof out);
        if (!((LsListPosFn)RVA(LS_LISTPOS))(o + 0x2C8, out, a, b)) continue;
        if (d < 0 || d >= lr_n) continue;
        e = &lr_rows[d];
        x = out[0];
        y = out[1];
        if (!e->read) {
            ls_textf(ctx, x + ls_t.info_lx, y + ls_t.info_y, ls_t.info_h, LS_RED, 0, "%s", e->line1);
            ls_textf(ctx, x + ls_t.info_lx, y + ls_t.info_y2, ls_t.info_h2, LS_RED, 0, "%s", e->line2);
            continue;
        }
        tt = (__time64_t)e->started;
        if (e->started && _localtime64_s(&lt, &tt) == 0)
            ls_textf(ctx, x + ls_t.info_lx, y + ls_t.info_y, ls_t.info_h, LS_GREY, 0, "%02d/%02d  %02d:%02d",
                     lt.tm_mon + 1, lt.tm_mday, lt.tm_hour, lt.tm_min);
        ls_textf(ctx, x + ls_t.info_lx, y + ls_t.info_y2, ls_t.info_h2, LS_GOLD, 0, "%s", lr_kind_short(e->kind));
        if (e->turns)
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y, ls_t.info_h, LS_WHITE, 2, "%d turn%s   %d decisions", e->turns,
                     e->turns == 1 ? "" : "s", e->decisions);
        else
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y, ls_t.info_h, LS_WHITE, 2, "%s%d decisions",
                     e->outcome < 0 ? "unfinished   " : "", e->decisions);
        /* user 2026-11-14: the reasons did not fit in the row: only "Outdated results may differ" (yellow) / "Unplayable"
           (red) here, the reason in the column on the right */
        if (!e->ok)
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y2, ls_t.info_h2, LS_RED, 2, "%s", "Unplayable");
        else if (e->ok == 2)
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y2, ls_t.info_h2, LS_YELLOW, 2, "%s", "Outdated results may differ");
        else
            ls_textf(ctx, x + ls_t.info_rx, y + ls_t.info_y2, ls_t.info_h2, LS_GREY, 2, "%s", lr_end_text(e->end_reason));
    }
}

static void lr_draw(uint8_t *o, void *ctx)
{
    uint8_t *ui = *(uint8_t **)RVA(LS_UI_MGR);
    int state = *(int32_t *)(o + 0x118), i, cpu = 0, ranked = 0, other = 0;
    float x, y, w, h;
    char status[160];
    if (!ctx || !o[0x108] || !ui || !ui[0x120] || cb_fh(0) <= 0) return;
    if (state != 0 && state != 1 && state != 3 && state != 5) return;
    ls_tune_poll();
    lr_draw_rows(o, ctx);
    /* left: what is in the folder */
    x = ls_t.left_x; y = ls_t.left_y; w = ls_t.left_w; h = ls_t.text_h;
    for (i = 0; i < lr_n; i++) {
        if (!lr_rows[i].read) continue;
        if (lr_rows[i].kind == 0) cpu++; else if (lr_rows[i].kind == 1) ranked++; else other++;
    }
    ls_textf(ctx, x, y, h * 1.9f, LS_GOLD, 0, "%d", lr_n);
    y += h * 2.1f;
    ls_textf(ctx, x, y, h, LS_GREY, 0, "recording%s, newest first", lr_n == 1 ? "" : "s");
    y += h * 1.6f;
    ls_textf(ctx, x, y, h, LS_WHITE, 0, "%d CPU FIGHT", cpu); y += h * 1.25f;
    ls_textf(ctx, x, y, h, LS_WHITE, 0, "%d RANKED", ranked); y += h * 1.25f;
    ls_textf(ctx, x, y, h, LS_WHITE, 0, "%d other", other); y += h * 1.8f;
    if (lr_n >= RP_MAX_LIST) y = ls_wrap(ctx, x, y, w, h * 0.9f, LS_DIM, "Only the newest recordings are listed.");
    ls_wrap(ctx, x, y, w, h * 0.9f, LS_DIM, "Saved Games\\VGDD2\\Replays");
    /* right: the chosen recording */
    x = ls_t.right_x; y = ls_t.right_y; w = ls_t.right_w;
    if (lr_sel >= 0 && lr_sel < lr_n && lr_rows) {
        const RpEntry *e = &lr_rows[lr_sel];
        const char *base = strrchr(e->path, '\\');
        char names[96], a[48], b[48];
        if (e->read) {
            WideCharToMultiByte(CP_UTF8, 0, lr_name(e, 0), -1, a, sizeof a, NULL, NULL);
            WideCharToMultiByte(CP_UTF8, 0, lr_name(e, 1), -1, b, sizeof b, NULL, NULL);
            _snprintf_s(names, sizeof names, _TRUNCATE, "%s vs %s", a, b);
            y = ls_wrap(ctx, x, y, w, h * 1.1f, LS_WHITE, names);
            y += h * 0.2f;
            y = ls_wrap(ctx, x, y, w, h, LS_GREY, e->line1);
            y += h * 0.2f;
            ls_textf(ctx, x, y, h * 1.1f, e->outcome == 2 ? LS_GOLD : e->outcome == 1 ? LS_BLUE : LS_GREY, 0, "%s", e->result);
            y += h * 1.5f;
            _snprintf_s(names, sizeof names, _TRUNCATE, "%s vs %s", rk_nation_name(e->nation[0]), rk_nation_name(e->nation[1]));
            y = ls_wrap(ctx, x, y, w, h, LS_GREY, names);
            y += h * 0.4f;
        }
        if (e->note[0]) { y = ls_wrap(ctx, x, y, w, h, e->ok ? LS_YELLOW : LS_RED, e->note); y += h * 0.4f; }
        {   /* the file name: one word, so cut to the column with "..." (it ran off the screen) */
            char fn[96];
            wchar_t wf[96];
            size_t k;
            strncpy_s(fn, sizeof fn, base ? base + 1 : e->path, _TRUNCATE);
            for (k = strlen(fn); k > 4; k--) {
                MultiByteToWideChar(CP_UTF8, 0, fn, -1, wf, 96);
                wf[95] = 0;
                if (ls_measure(ctx, wf, h * 0.85f) <= w) break;
                fn[k - 4] = '.'; fn[k - 3] = '.'; fn[k - 2] = '.'; fn[k - 1] = 0;
            }
            ls_textf(ctx, x, y, h * 0.85f, LS_DIM, 0, "%s", fn);
            y += h * 0.85f * 1.18f;
        }
        y += h * 0.5f;
        y = ls_wrap(ctx, x, y, w, h, e->ok ? LS_GOLD : LS_DIM, e->ok ? "Select: watch the replay" : "This replay can't be played");
        y += h * 0.6f;
    } else if (!lr_n) {
        y = ls_wrap(ctx, x, y, w, h, LS_GREY, "No recordings yet. Fights are recorded as you play them.");
    }
    rp_lock_on();
    strcpy_s(status, sizeof status, rp_status);
    rp_lock_off();
    if (status[0]) ls_wrap(ctx, x, y, w, h * 0.95f, LS_YELLOW, status);
}

/* ---- install ---------------------------------------------------------------------------------------------------- */

static int ls_call_to(uint64_t site, uint64_t target)
{
    const uint8_t *p = RVA(site);
    return p[0] == 0xE8 && p + 5 + *(const int32_t *)(p + 1) == RVA(target);
}

/* the game code this file relies on, as it ships */
static int ls_sites_ok(void)
{
    static const struct { uint64_t va; uint8_t n, b[16]; } sites[] = {
        {0x1401F4E60, 6, {0x89, 0x91, 0x34, 0x01, 0x00, 0x00}},                 /* ctor: mode -> +0x134 */
        {0x1401F68BC, 6, {0x8B, 0x97, 0x64, 0x01, 0x00, 0x00}},                 /* FightSelect passes +0x164 */
        {0x1401F689E, 5, {0xBA, 0xC0, 0x86, 0x00, 0x00}},                       /* 0x86C0 bytes */
        {0x140202B9A, 5, {0xBA, 0x32, 0x00, 0x00, 0x00}},                       /* fill: reserve 50 */
        {0x140202C81, 7, {0x48, 0x63, 0x8D, 0x84, 0x84, 0x00, 0x00}},           /* count +0x8484 */
        {0x140202C8A, 7, {0x48, 0x69, 0xD9, 0xB8, 0x02, 0x00, 0x00}},           /* entry 0x2B8 */
        {0x140202C9A, 7, {0x48, 0x03, 0x9D, 0x90, 0x84, 0x00, 0x00}},           /* data +0x8490 */
        {0x140201168, 7, {0x83, 0xBD, 0xBC, 0x02, 0x00, 0x00, 0x00}},           /* draw: +0x29C flag */
        {0x14020138E, 7, {0x0F, 0xBF, 0x9D, 0xCA, 0x02, 0x00, 0x00}},           /* my fighter +0x2AA */
        {0x14020161D, 3, {0x8B, 0x5D, 0x44}},                                   /* opponent fighter +0x24 */
        {0x140201C16, 4, {0x48, 0x63, 0x45, 0x4C}},                             /* result +0x2C */
        {0x140200FE9, 7, {0x0F, 0xBF, 0x8D, 0xC8, 0x02, 0x00, 0x00}},           /* my nation +0x2A8 */
        {0x1401FFB70, 6, {0x41, 0xB9, 0x0F, 0x00, 0x00, 0x00}},                 /* title sprite 0xF */
        {0x140201A15, 3, {0x4C, 0x8B, 0xC7}},                                   /* left name in rdi */
        {0x140201A0E, 7, {0x4C, 0x8B, 0xAD, 0xB0, 0x03, 0x00, 0x00}},           /* r13 = this */
        {0x1402030DC, 5, {0xE8, 0x5F, 0x19, 0xF9, 0xFF}},                       /* decide: scroll_list_selected */
        {0x140202F88, 5, {0xBA, 0x25, 0x00, 0x00, 0x01}},                       /* state 0 plays BGM 0x1000025 */
        {0x1401F694E, 5, {0xBA, 0x20, 0x57, 0x02, 0x00}},                       /* CpuFight is 0x25720 bytes */
        {0x1402030CC, 7, {0x80, 0xBF, 0xB8, 0x86, 0x00, 0x00, 0x00}},           /* decide needs +0x86B8 */
        {0x140202D9A, 6, {0x88, 0x9F, 0xB8, 0x86, 0x00, 0x00}},                 /* cursor move sets it */
        {0x1401EB966, 5, {0xB9, 0x32, 0x00, 0x00, 0x01}},                       /* CPU FIGHT's back: SE 0x1000032 */
        {0x1401EB970, 10, {0xC7, 0x83, 0x1C, 0x01, 0x00, 0x00, 0x13, 0x00, 0x00, 0x00}},   /* state 19 */
    };
    static const uint64_t calls[][2] = {
        {0x1401F68C5, LS_CTOR}, {0x140202BA6, LS_RESERVE}, {0x140202BB4, LS_RESIZE}, {0x140202C68, LS_DECK_INIT},
        {0x140200B3D, LS_LISTPOS}, {0x140202759, LS_FILL}, {0x140201163, 0x1401BA480}, {0x1402019F1, 0x1402CCC50},
        {0x1401FFDE5, 0x140288770}, {0x14020048F, 0x140288890}, {0x140200499, 0x140288870}, {0x14020045B, 0x140288810},
        {0x1401F6836, 0x1404ED860}, {0x1401F6894, 0x1403A41F0}, {0x14038217A, 0x1400C03C0}, {0x1403837C6, 0x1404ED860},
        {0x140076C76, LS_BGM_KEY}, {0x1402005F5, 0x1404EA620}, {0x1401F6975, 0x1401F44D0}, {0x1401EB96B, 0x140077330}, {0x140202D95, 0x1402BFFD0}, {0x140202D7D, 0x1402006A0},
        {0x140383982, 0x1404EEE80}, {0x14038398D, 0x1404EF0F0}, {0x1401F6849, 0x140036940},
    };
    size_t i;
    for (i = 0; i < sizeof sites / sizeof sites[0]; i++)
        if (memcmp(RVA(sites[i].va), sites[i].b, sites[i].n) != 0) {
            elog("rank history screen: unexpected bytes at %p", (void *)(uintptr_t)sites[i].va);
            return 0;
        }
    for (i = 0; i < sizeof calls / sizeof calls[0]; i++)
        if (!ls_call_to(calls[i][0], calls[i][1])) {
            elog("rank history screen: no call to %p at %p", (void *)(uintptr_t)calls[i][1], (void *)(uintptr_t)calls[i][0]);
            return 0;
        }
    return *(uint8_t **)RVA(LS_VT_UPDATE) == RVA(LS_UPDATE) && *(uint8_t **)RVA(LS_VT_DRAW) == RVA(LS_DRAW) &&
           *(uint8_t **)RVA(LS_VT_RANKING_DRAW) == RVA(0x14020F4A0) && *(uint8_t **)RVA(LS_VT_INFO_DRAW) == RVA(0x140217FA0) &&
           *(uint8_t **)RVA(LS_VT_HUB_DRAW) == RVA(0x140213370) && *(uint8_t **)RVA(0x1407BBBA8) != NULL;
}

static int ls_slot(uint64_t va, void *fn, void **orig)
{
    void **slot = (void **)RVA(va);
    DWORD old;
    if (!VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) return 0;
    *orig = *slot;
    *slot = fn;
    VirtualProtect(slot, sizeof *slot, old, &old);
    return 1;
}

/* fan fighters' pictures in every Fighter Log: the two count calls become `mov eax, LS_FAN_MAX` */
static int ls_patch_fan(void)
{
    static const uint64_t at[2] = {LS_FAN_L, LS_FAN_R};
    uint8_t b[5] = {0xB8, LS_FAN_MAX, 0x00, 0x00, 0x00};
    DWORD old;
    int i;
    for (i = 0; i < 2; i++) if (!ls_call_to(at[i], LS_FIGHTERS)) return 0;
    for (i = 0; i < 2; i++) {
        uint8_t *p = RVA(at[i]);
        if (!VirtualProtect(p, 5, PAGE_EXECUTE_READWRITE, &old)) return 0;
        memcpy(p, b, 5);
        VirtualProtect(p, 5, old, &old);
        FlushInstructionCache(GetCurrentProcess(), p, 5);
    }
    return 1;
}

/* a 14-byte absolute jump at `site` (bytes checked first) */
static int ls_jump(uint64_t site, const uint8_t *expect, size_t n, void *target)
{
    uint8_t *p = RVA(site);
    DWORD old;
    if (n < 14 || memcmp(p, expect, n) != 0) return 0;
    if (!VirtualProtect(p, 14, PAGE_EXECUTE_READWRITE, &old)) return 0;
    p[0] = 0xFF; p[1] = 0x25; memset(p + 2, 0, 4);
    *(uint64_t *)(p + 6) = (uint64_t)(uintptr_t)target;
    VirtualProtect(p, 14, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, 14);
    return 1;
}

static int ls_patch_art(void)
{
    /* add rcx, 0x108; jmp 0x14028ED80; int3 x4 */
    static const uint8_t rel_b[16] = {0x48, 0x81, 0xC1, 0x08, 0x01, 0x00, 0x00, 0xE9, 0x94, 0x0A, 0x0C, 0x00, 0xCC, 0xCC, 0xCC, 0xCC};
    /* mov byte [rcx+0x1F8], 0; lea rdx, [0x140BCDE50]; add rcx, 0x108; xor r9d, r9d; mov r8d, 10; jmp 0x14028EAD0 */
    static const uint8_t load_b[35] = {0xC6, 0x81, 0xF8, 0x01, 0x00, 0x00, 0x00, 0x48, 0x8D, 0x15, 0x02, 0x18, 0x87, 0x00,
                                       0x48, 0x81, 0xC1, 0x08, 0x01, 0x00, 0x00, 0x45, 0x33, 0xC9, 0x41, 0xB8, 0x0A, 0x00,
                                       0x00, 0x00, 0xE9, 0x6D, 0x24, 0xF3, 0xFF};
    static const uint64_t calls[][2] = {{0x1401EBF0F, LS_ART_RELEASE}, {0x1401EBF56, LS_ART_LOAD}};
    size_t i;
    for (i = 0; i < 2; i++) if (!ls_call_to(calls[i][0], calls[i][1])) return 0;
    if (memcmp(RVA(LS_ART_RELEASE), rel_b, sizeof rel_b) || memcmp(RVA(LS_ART_LOAD), load_b, sizeof load_b)) return 0;
    return ls_jump(LS_ART_RELEASE, rel_b, sizeof rel_b, (void *)ls_art_release) &&
           ls_jump(LS_ART_LOAD, load_b, sizeof load_b, (void *)ls_art_load);
}

static void install_log_screen(void)
{
    static const uint8_t fill_b[15] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t title_b[14] = {0x89, 0x5C, 0x24, 0x20, 0x4C, 0x8B, 0xC6, 0x48, 0x8D, 0x4D, 0xB0, 0x49, 0x8B, 0xD7};
    static const uint8_t lname_b[16] = {0xF3, 0x0F, 0x11, 0x7C, 0x24, 0x50, 0x48, 0x8B, 0xD6, 0xF3, 0x44, 0x0F, 0x11, 0x64, 0x24, 0x48};
    ls_t = ls_default;
    if (!ls_sites_ok()) { elog("rank history screen: not the expected game code: the history stays the overlay panel"); return; }
    ls_fan_patched = ls_patch_fan();
    ls_art_patched = ls_patch_art();
    if (!ls_art_patched) elog("rank history screen: menu art release / load not as expected: Select does not play replays here");
    if (!ls_fan_patched) elog("rank history screen: fan fighter pictures: count calls not found (left as they were)");
    {
        int rank_ok = rk_hooked && rk_overlay, rep_ok = rp_hooked && rp_overlay;
        if (!rank_ok && !rep_ok) { elog("rank history screen: ranked.c and replay.c not active: no Fighter Log lists"); return; }
        ls_fill_orig = (LsObjFn)hook("rank history: Fighter Log fill", RVA(LS_FILL), fill_b, sizeof fill_b, (void *)ls_fill_hook);
        if (!ls_fill_orig) return;
        ls_title_hooked = mid_hook("rank history: title", RVA(LS_TITLE_SITE), title_b, sizeof title_b, ls_title_cb);
        ls_lname_hooked = mid_hook("rank history: left name", RVA(LS_LNAME_SITE), lname_b, sizeof lname_b, ls_lname_cb);
        if (!ls_slot(LS_VT_UPDATE, (void *)ls_update_hook, (void **)&ls_update_orig) ||
            !ls_slot(LS_VT_DRAW, (void *)ls_draw_hook, (void **)&ls_draw_orig)) {
            elog("rank history screen: vtables not writable");
            return;
        }
        if (rank_ok) {
            if (ls_slot(LS_VT_RANKING_DRAW, (void *)ls_rank_draw_hook, (void **)&ls_rank_draw_orig) &&
                ls_slot(LS_VT_INFO_DRAW, (void *)ls_info_draw_hook, (void **)&ls_info_draw_orig) &&
                ls_slot(LS_VT_HUB_DRAW, (void *)ls_hub_draw_hook, (void **)&ls_hub_draw_orig)) ls_hooked = 1;
        } else elog("rank history screen: ranked.c not active: no Fighter Log history");
        if (rep_ok && ls_slot(LR_VT_CPU_DRAW, (void *)lr_cpu_draw_hook, (void **)&lr_cpu_draw_orig)) {
            lr_hooked = 1;
            if (!fw_no_thread) rp_prefetch_start();             /* the list's recordings read in the background */
        }
    }
    elog("rank history screen: installed (MY HISTORY / HISTORY %s; replays list %s; fan fighter pictures %s; "
         "title %s, left name %s)", ls_hooked ? "open the game's Fighter Log" : "stay the overlay",
         lr_hooked ? "in the Fighter Log too" : "stays the overlay", ls_fan_patched ? "on" : "off",
         ls_title_hooked ? "ours" : "FIGHTER LOG", ls_lname_hooked ? "ours" : "the save's");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */

static void self_test_log_screen(void)
{
    uint8_t log[0x2B0];
    RkMatch m;
    LsTune t;
    wchar_t w[16];
    elog("rank history screen self test");
    CHECK(ls_hooked, "rank history screen: installed (fill detour, ReplayRoom vf28 / vf31, host vf31 x3)");
    CHECK(lr_hooked && *(void **)RVA(LR_VT_CPU_DRAW) == (void *)lr_cpu_draw_hook && lr_cpu_draw_orig != NULL,
          "replay screen: installed (CPU FIGHT draw wrapped over cpubutton.c's)");
    CHECK(ls_fan_patched && RVA(LS_FAN_L)[0] == 0xB8 && RVA(LS_FAN_L)[1] == LS_FAN_MAX && RVA(LS_FAN_R)[0] == 0xB8 &&
          *(int32_t *)(RVA(LS_FAN_R) + 1) == LS_FAN_MAX, "rank history screen: both fighter count calls are mov eax, 56");
    CHECK(ls_art_patched && RVA(LS_ART_RELEASE)[0] == 0xFF && *(void **)(RVA(LS_ART_RELEASE) + 6) == (void *)ls_art_release &&
          RVA(LS_ART_LOAD)[0] == 0xFF && *(void **)(RVA(LS_ART_LOAD) + 6) == (void *)ls_art_load,
          "rank history screen: menu art release / load replaced (jump at both entries)");
    ls_keep_art = 0; ls_art_skipped = 0;
    CHECK(!ls_art_skip(0, RVA(LS_ART_RET_REL)) && !ls_art_skip(1, RVA(LS_ART_RET_LOAD)),
          "rank history screen: outside our CPU FIGHT trip the art is freed and loaded as the game does");
    ls_keep_art = 1;
    CHECK(ls_art_skip(0, RVA(LS_ART_RET_REL)) && !ls_art_skip(0, RVA(0x1401FC05A)) && !ls_art_skip(1, RVA(LS_ART_RET_LOAD)),
          "rank history screen: on our trip only CPU FIGHT's state-10 release is skipped (load only after a skipped release)");
    ls_art_skipped = 1;
    CHECK(ls_art_skip(1, RVA(LS_ART_RET_LOAD)) && !ls_art_skip(1, RVA(0x1401FC132)),
          "rank history screen: ... and then its state-11 load (LOCAL FIGHT's calls never)");
    ls_keep_art = 0; ls_art_skipped = 0;
    CHECK(ls_title_hooked && ls_lname_hooked && RVA(LS_TITLE_SITE)[0] == 0xFF && RVA(LS_LNAME_SITE)[0] == 0xFF,
          "rank history screen: title and left name mid hooks in");
    CHECK(*(void **)RVA(LS_VT_UPDATE) == (void *)ls_update_hook && *(void **)RVA(LS_VT_DRAW) == (void *)ls_draw_hook &&
          ls_update_orig == (LsObjFn)RVA(LS_UPDATE) && ls_draw_orig == (LsDrawFn)RVA(LS_DRAW),
          "rank history screen: ReplayRoom update / draw wrapped, the game's kept");
    CHECK(*(void **)RVA(LS_VT_RANKING_DRAW) == (void *)ls_rank_draw_hook && ls_rank_draw_orig == (LsDrawFn)RVA(0x14020F4A0) &&
          *(void **)RVA(LS_VT_INFO_DRAW) == (void *)ls_info_draw_hook && ls_info_draw_orig == (LsDrawFn)RVA(0x140217FA0) &&
          *(void **)RVA(LS_VT_HUB_DRAW) == (void *)ls_hub_draw_hook && ls_hub_draw_orig == (LsDrawFn)RVA(0x140213370),
          "rank history screen: the three host screens' draws wrapped");
    /* a history record as a log entry */
    memset(&m, 0, sizeof m);
    memset(log, 0xCC, sizeof log);
    memset(log + 0x30, 0, 0x258);
    m.opp = 0x110000116D867F0ull;
    strcpy_s(m.opp_name, sizeof m.opp_name, "\xE3\x82\x88\xE3\x81\xA4\xE3\x81\xB0 and a long name");   /* yotsuba ... */
    m.result = RK_LOSS; m.my_nation = 11; m.opp_nation = 0xFF; m.my_fighter = 15; m.opp_fighter = 52;
    m.opp_cover = 8332; m.time = 1794600000ull;
    ls_entry(log, &m);
    CHECK(*(uint64_t *)log == m.opp && *(int32_t *)(log + 0x24) == 52 && *(int32_t *)(log + 0x2C) == 1 &&
          *(int32_t *)(log + 0x30 + 0x150) == 0 && *(uint32_t *)(log + 0x30 + 0x1E8) == 8332 &&
          *(int32_t *)(log + 0x30 + 0x1EC) == 52 && *(uint16_t *)(log + 0x2A8) == 11 && *(uint16_t *)(log + 0x2AA) == 15 &&
          *(int32_t *)(log + 0x298) == 1 && *(int32_t *)(log + 0x29C) == 0,
          "rank history screen: a loss = result 1 (the opponent's WIN), fighters, nations (0xFF -> 0), cover");
    CHECK(((wchar_t *)(log + 8))[0] == 0x3088 && wcslen((wchar_t *)(log + 8)) == 13 && ((wchar_t *)(log + 8))[13] == 0,
          "rank history screen: the name as UTF-16, 13 letters and a 0 (the game's room)");
    CHECK(*(uint16_t *)(log + 0x288) >= 2026 && *(uint16_t *)(log + 0x28A) >= 1 && *(uint16_t *)(log + 0x28A) <= 12,
          "rank history screen: the date (year, month, ...)");
    CHECK(ls_result_code(RK_WIN) == 2 && ls_result_code(RK_DRAW) == 0, "rank history screen: win = 2, draw = 0");
    ls_wide(w, 3, "AB\xF0\x9F\x98\x80");                        /* A B + an emoji (a surrogate pair) */
    CHECK(wcslen(w) == 2 && w[0] == L'A' && w[1] == L'B', "rank history screen: a cut never splits a surrogate pair");
    /* rows: newest first, no adjustments */
    rk_lock_on();
    rk_view_clear_locked();
    rk_view.state = RK_V_READY;
    rk_view.own = 1;
    rk_view.m = (RkMatch *)calloc(3, sizeof(RkMatch));
    if (rk_view.m) {
        rk_view.n = 3;
        rk_view.m[0].result = RK_WIN; rk_view.m[0].match_id = 1;
        rk_view.m[1].result = RK_ADJUST; rk_view.m[1].match_id = 2;
        rk_view.m[2].result = RK_LOSS; rk_view.m[2].match_id = 3;
    }
    ls_take_rows_locked();
    rk_view_clear_locked();
    rk_view.state = RK_V_EMPTY;
    rk_lock_off();
    CHECK(ls_n == 2 && ls_rows && ls_rows[0].m.match_id == 3 && ls_rows[0].rec == 2 && ls_rows[1].m.match_id == 1 &&
          ls_rows[1].rec == 0 && ls_own == 1, "rank history screen: rows newest first, Rank Point adjustments left out");
    free(ls_rows); ls_rows = NULL; ls_n = 0;
    t = ls_default;
    CHECK(ls_parse("# rank history\nrankhist_rp_dy = 40\n RANKHIST_LEFT_X=10.5\nrankhist_text_h = 2\nreplays_x = 9\n", &t) &&
          t.rp_dy == 40 && t.left_x == 10.5f && t.text_h == 8 && t.rp_dx == ls_default.rp_dx,
          "rank history screen: vgdd2_ui.ini rankhist_* read (too small a text kept readable)");
    t = ls_default;
    CHECK(ls_parse("rankhist_info_rx = 1150\nrankhist_info_h2 = 1\n", &t) && t.info_rx == 1150 && t.info_h2 == 6,
          "rank history screen: the row's band places read (info_rx, info_h2 kept readable)");
    memset(&m, 0, sizeof m);
    m.end = 7;
    CHECK(!strcmp(ls_end_text(&m), "opponent surrendered"), "rank history screen: a win by surrender reads 'opponent surrendered'");
    m.end = 8;
    CHECK(!strcmp(ls_end_text(&m), "by damage"), "rank history screen: a loss by damage reads 'by damage'");
    m.end = RK_END_QUIT;
    CHECK(strstr(ls_end_text(&m), "left the fight") != NULL, "rank history screen: a closed game reads 'left the fight'");
    {   /* Select on a row with a replay closes the Fighter Log as its Back does */
        uint8_t *o = (uint8_t *)calloc(1, 0x200);
        if (o) {
            ls_watch_start(o, "C:/x/a_Ranked.vgr");
            CHECK(*(int32_t *)(o + 0x11C) == 11 && o[0x124] == 1 && !strcmp(ls_watch, "C:/x/a_Ranked.vgr") && !ls_dl_match,
                  "rank history screen: Select with a replay -> state 11 (slide out, fade out), the file kept for CPU FIGHT");
            ls_watch[0] = 0;
            free(o);
        }
    }
    rk_lock_on(); rk_status[0] = 0; rk_lock_off();
    {   /* v10.6.105 replay screen: a recording as a row */
        RpEntry e;
        uint8_t lg[0x2B0];
        memset(&e, 0, sizeof e);
        memset(lg, 0, sizeof lg);
        e.read = 1; e.ok = 1; e.outcome = 1; e.kind = 1; e.started = 1794600000; e.fighter[0] = 15; e.fighter[1] = 52;
        e.nation[0] = 11; e.nation[1] = 1; e.cpu[1] = 0;
        wcscpy_s(e.name[0], 15, L"Iyako");
        wcscpy_s(e.name[1], 15, L"AyOsasLongName");   /* 14 letters: longer than the game's 13 */
        lr_entry(lg, &e, 7);
        CHECK(*(uint64_t *)lg == 7 && *(int32_t *)(lg + 0x24) == 52 && *(int32_t *)(lg + 0x2C) == 1 &&
              *(int32_t *)(lg + 0x30 + 0x150) == 1 && *(uint16_t *)(lg + 0x2A8) == 11 && *(uint16_t *)(lg + 0x2AA) == 15 &&
              wcslen((wchar_t *)(lg + 8)) == 13, "replay screen: a recording as a log entry (row, Fighters, nations, LOSE, 13 letters)");
        e.name[1][0] = 0; e.cpu[1] = 1; e.outcome = -1;
        lr_entry(lg, &e, 0);
        CHECK(!wcscmp((wchar_t *)(lg + 8), L"CPU") && *(int32_t *)(lg + 0x2C) == 0,
              "replay screen: a CPU without a name reads CPU, an unfinished fight shows as a draw");
        CHECK(!strcmp(lr_kind_short(1), "RANKED") && !strcmp(lr_kind_short(4), "STORY") && !strcmp(lr_end_text(14), "surrendered"),
              "replay screen: mode and end texts");
        {   /* v10.6.109: newest first by when it was recorded, not by name */
            uint64_t nov08 = 1794139200ull * 10000000ull + 116444736000000000ull;   /* 2026-11-08 file time */
            int64_t a = rp_found_key("20261114-001258_Free.vgr", 11, 22), b = rp_found_key("20261107-235115_Ranked.vgr", 11, 22),
                    c = rp_found_key("shared_5eb12b66a4e8a382_Ranked.vgr", 11, nov08);
            CHECK(a > c && c > b && c == 1794139200, "replay screen: sorted by the name's date, a shared replay by its file time");
        }
    }
    {   /* the CPU FIGHT draw is skipped only while our replay Fighter Log covers it */
        uint8_t *cpu = (uint8_t *)calloc(1, 0x200);
        if (cpu) {
            lr_host = cpu; lr_phase = LR_OPEN;
            CHECK(lr_busy() && lr_native() == lr_hooked, "replay screen: busy while open");
            lr_phase = LR_OFF; lr_host = NULL;
            CHECK(!lr_busy(), "replay screen: not busy when closed");
            free(cpu);
        }
    }
    {   /* the game's "can select" flag follows the row's replay, not its (missing) deck */
        uint8_t *o = (uint8_t *)calloc(1, 0x8700);
        LsRow rows[2];
        memset(rows, 0, sizeof rows);
        rows[0].m.replay = 0x1234;                  /* shared: download and watch */
        rows[1].m.replay = ~0ull;                   /* nothing attached, not recorded here */
        if (o) {
            ls_rows = rows; ls_n = 2; ls_own = 0; ls_hint_sel = -1;
            ls_sel = 0; ls_select_flag(o, 0);
            CHECK(o[0x86B8] == 1, "rank history screen: a row with a shared replay can be selected (+0x86B8 = 1)");
            ls_sel = 1; ls_select_flag(o, 0);
            CHECK(o[0x86B8] == 0, "rank history screen: a row with no replay buzzes like the game's");
            ls_rows = NULL; ls_n = 0; ls_sel = 0; ls_hint_sel = -1;
            free(o);
        }
    }
    {   /* ours = the ctor's mode */
        uint8_t *o = (uint8_t *)calloc(1, 0x200);
        if (o) {
            *(uint32_t *)(o + 0x134) = LS_MAGIC;
            CHECK(ls_ours(o) && !ls_ours(NULL), "rank history screen: ours by the mode at +0x134");
            *(uint32_t *)(o + 0x134) = 3;
            CHECK(!ls_ours(o), "rank history screen: the game's own Fighter Log is not ours");
            free(o);
        }
    }
    ls_phase = LS_WAIT; ls_tick = GetTickCount64() - 5000;
    CHECK(!ls_covering() && ls_phase == LS_OFF, "rank history screen: a host that stopped calling ends it");
    ls_request(RK_SRC_RANKING, "Toshiki");
    CHECK(ls_phase == LS_WAIT && ls_src == RK_SRC_RANKING && !wcscmp(ls_who, L"Toshiki") && ls_waiting() && !ls_covering(),
          "rank history screen: HISTORY on the Ranking screen waits for the view, with the player's name");
    CHECK(ls_host_frame((uint8_t *)1, RK_SRC_INFO) == 0, "rank history screen: another screen is not held");
    ls_cancel_wait();
    CHECK(ls_phase == LS_OFF && rk_hold == 1, "rank history screen: Esc while waiting cancels (keys held up)");
    {   /* after a replay: the host and RANK FIGHT are not drawn, RANK FIGHT only pumps, and leaving ends it */
        uint8_t *host = (uint8_t *)calloc(1, 0x200), *rf = (uint8_t *)calloc(1, 0x200), *keep = rk_hub_menu;
        if (host && rf) {
            rk_hub_menu = rf;
            ls_host = host; ls_phase = LS_OPEN; ls_tick = GetTickCount64(); ls_replayed = 0;
            CHECK(ls_hide_host(host) && !ls_hide_host(rf) && !ls_rankfight_frame(rf),
                  "rank history screen: without a replay RANK FIGHT runs and draws as usual");
            ls_replayed = 1;
            CHECK(ls_hide_host(host) && ls_hide_host(rf) && ls_rankfight_frame(rf),
                  "rank history screen: after a replay the host and RANK FIGHT are not drawn, RANK FIGHT only pumps");
            ls_phase = LS_LEAVE; ls_kill_rf = 0; ls_tick = GetTickCount64() - 1000;
            CHECK(!ls_covering() && ls_phase == LS_OFF && !ls_replayed,
                  "rank history screen: once RANK FIGHT stops calling, it is over (back on WORLD FIGHT)");
        }
        rk_hub_menu = keep; ls_host = NULL; ls_phase = LS_OFF; ls_replayed = ls_kill_rf = 0;
        free(host); free(rf);
    }
    rk_hold = 0;
    ls_who[0] = 0;
}
