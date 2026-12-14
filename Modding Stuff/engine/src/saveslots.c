/* ---- v10.6.129 / v10.6.132: save slots (#included by vgdd2_engine.c after logscreen.c; uses deckfilter.c's overlay
 * and file reader, ranked.c's rk_box / rk_in / rk_name, cpubutton.c's game sprite / text calls, mainrow.c's MrSeFn,
 * bigrooms.c's rm_near_stub / rm_write) -----------------------------------------------------------------------------
 *
 * User 2026-11-15: "make a save slot feature so people can make a new save while keeping their old one. New save will
 * start completely new without any cards including mod cards, also make it so DLCs don't give cards for the new save".
 * User 2026-11-16 (v10.6.132): "I think it's better to have it in the title screen no? and make it look like a
 * official button" -> the SAVE SLOTS button moved from the main menu to the title screen, drawn with the game's art.
 *
 * The game already has 11 save slots; the PC game only ever uses slot 0 (2026-11-15 research, re/names.txt "save slots"):
 *  - SAVELOAD\SV_%03d.dat (+ .dat2) = slot 0-10, written by BackUpMgr (load 0x140272460, save 0x1402721B0);
 *    slot 0 = SV_000.dat = everybody's save (the MAIN SAVE here).
 *  - SAVELOAD\SV_S01.dat = the system data (0x594-byte body, in memory at 0x140C92BB0): slot records 0x80 apart from
 *    +0xC (0x1402D12D0(slot)): u16 used, u16, u32 play time in seconds, u16 year, month, day, hour, minute, second,
 *    wchar[6] (a story label, not the player name); u16 +0x58C = the slot the next start loads (every save of a
 *    slot writes its number: BackUpTask start 0x140272F70, mode 1).
 *  - the slot in play = int 0x140C93144 (get 0x1402D1170, set 0x1402D12B0); a save (save_request(1, -1) = BackUpTask
 *    slot -1) writes that slot's SV_%03d and its record; a load (save_request(3, -1)) reads SV_S01 again, then that
 *    slot's SV_%03d.
 *  - start-up 0x1402D27F0 state 3, after SV_S01 is read: set_slot(sys +0x58C) (call 0x1402D2AA7), then
 *    record(sys +0x58C).used ? BackUpTask mode 3 (load that SV_%03d) : nothing - the save stays new and LogoMgr vf17
 *    0x140359E80 goes on to scene 4 (the first start) instead of 5. After the load: settings_apply(options),
 *    card data links 0x140049BA0, banned words 0x140289300.
 *  - the title screen (TitleMgr, vtable 0x1407CA398; update vf28 0x14025C080, draw vf31 0x14025ADB0): state +0x140 /
 *    next +0x144 / change +0x14C; 1 PRESS ANY BUTTON, 2 the menu (sub-state +0x160 / next +0x164 / change +0x16C:
 *    0 rows coming in, 1 browse), 5 "overwrite?" window, 6 fade out, 7 the work (sub 0 new game, 1 save, 2 load),
 *    8 end. Rows (+0x108 count, +0x10C items): 0 NEW GAME (sprite 45), 1 LOAD GAME (46, only when the slot in play
 *    has a save), 2 QUIT (48). Decided (0x14025D3A3): SE 0x1000037, anims 0xF / 0x10 / 0xE; NEW GAME -> 5 if there is
 *    a save, else 7 sub 0; others -> 6, whose fade ends in 7 sub 1 (item 0) / 7 sub 2 (item 1) / quit (item 2).
 *    7 sub 0 = new_game_reset 0x1402D0F70(SLOT, keep) (memset of the save, Options kept when keep == 0, g_cur_slot =
 *    SLOT, save header "SLT<n>") + save_request(1, -1) + card data 0x140048DD0 / 0x140049BA0 -> state 4 (the new
 *    game). 7 sub 2 = save_request(3, -1), then 8. The title calls new_game_reset with slot 0 always (0x14025C58D,
 *    its only caller).
 * What this file does:
 *  - start-up: the call at 0x1402D2AA7 goes to sv_boot_slot: the slot in Saved Games\VGDD2\SaveSlot.txt replaces
 *    sys +0x58C, so the game itself loads the save played last. Slots 1-10: the file decides whether there is a save
 *    (DELETE moves it away; a file put there by hand loads). A new save gets the main save's Options.
 *  - NEW GAME into the slot in play: the title's call at 0x14025C58D goes to sv_newgame_reset, which passes the slot in
 *    play instead of 0 (else NEW GAME while playing SAVE 3 would have reset and saved over the MAIN SAVE).
 *  - the SAVE SLOTS button on the title menu (state 2 browse): the game's key_button plate (ui sheet 5: 2 / 3 / 4,
 *    red 5 / 6 / 7 under the mouse), the keyboard F5 key (sprite 61) and "Save Slots" in the game's font, drawn in the
 *    title's own draw step (cpubutton.c's calls; the overlay draws a stand-in only when the game's art is missing).
 *    F5 or a click opens the panel (overlay): the 11 slots with player name, play time, last save and cards.
 *    LOAD THIS SAVE: the slot becomes the slot in play, then the title's own LOAD GAME (the decided step with item 1
 *    at the cursor -> 6 fade -> 7 sub 2 load); when the load is done (next state 8) the start-up's after-load steps run
 *    again (card data 0x140048DD0 + 0x140049BA0, banned words, settings_apply). START NEW SAVE (empty slot, after a
 *    question): the slot becomes the slot in play, then the title's own NEW GAME without a save (7 sub 0). Both write
 *    SaveSlot.txt and forget the old slot's deck library and Sneak Preview folder. DELETE (slots 1-10, not the save
 *    loaded) moves the slot's files to Saved Games\VGDD2\SaveSlots\deleted\<time>_slotNN\ and clears its record.
 *  - DLC cards: a save in slot 1-10 never gets the cards of the game's DLC "content received" window. Its step
 *    0x140038E70 is detoured (depth count); inside it the card-set list 0x140034B90 comes back empty and the
 *    obtained-cards builder 0x14023D780 returns 0 cards (every grant loop adds only that builder's cards with
 *    0x140049910). The DLC's other content (sleeves, playmats) and its booster packs in the shop stay.
 *  - fan cards: install.exe gives cards only to SV_000 (savedata.save_paths(0)).
 *  - per-save engine files for slots 1-10: DeckLibrary\slotNN\ (deckfilter.c), SneakPreview\slotNN\ (sealed.c), via
 *    sv_subdir(). Replays and the ranked files stay shared.
 * Place: vgdd2_ui.ini (cpubutton.c's file) titleslots_x / titleslots_y = the button's top left (1920 x 1080). */

#define SV_SLOTS        11                  /* SV_000 .. SV_010 */
#define SV_SYS          0x140C92BB0         /* the system data = SV_S01.dat body */
#define SV_SYS_SIZE     0x594
#define SV_SYS_NEXT     0x58C               /* u16: the slot the start-up loads */
#define SV_REC(s)       (0xC + 0x80 * (s))  /* slot record */
#define SV_CUR          0x140C93144         /* int: the slot in play */
#define SV_SET_SLOT     0x1402D12B0
#define SV_BOOT_CALL    0x1402D2AA7         /* start-up state 3: call set_slot(sys +0x58C) */
#define SV_RESET_CALL   0x14025C58D         /* title state 7 sub 0: call new_game_reset(0, keep) */
#define SV_RESET        0x1402D0F70
#define SV_BUF          0x140C93150         /* the save body in memory */
#define SV_BODY         0x7D010
#define SV_OPT          0x68610             /* Options (g_options 0x140CFB760), 32 bytes */
#define SV_OPT_SIZE     0x20
#define SV_COLL         0x13010             /* collection: 8-byte records (u32 id, u8 copies, ...), id 0 ends */
#define SV_COLL_END     0x3FB90
#define SV_NAME         (0x13010 + 0x4000C) /* player name, wchar[14] */
#define SV_TRAILER      0x20040624u
#define SV_DLC_STEP     0x140038E70
#define SV_DLC_LIST     0x140034B90
#define SV_OBTAINED     0x14023D780
#define SV_CHOICE_FILE  "SaveSlot.txt"
/* the title (TitleMgr) */
#define SV_T_VT_UPDATE  0x1407CA478         /* vtable 0x1407CA398 + 28 * 8 */
#define SV_T_VT_DRAW    0x1407CA490         /* + 31 * 8 */
#define SV_T_UPDATE     0x14025C080
#define SV_T_DRAW       0x14025ADB0
#define TT_ROWS         0x108
#define TT_ITEMS        0x10C               /* int[3] */
#define TT_STATE        0x140
#define TT_NEXT         0x144
#define TT_CHANGE       0x14C
#define TT_SUB          0x160
#define TT_SUBNEXT      0x164
#define TT_SUBCHANGE    0x16C
#define TT_IDLE         0x178
#define TT_ATTRACT      0x17C
#define TT_ANIM         0x5E8               /* the layout / anim control */
#define TT_LIST_ORIENT  0x638
#define TT_LIST_A       0x66C
#define TT_LIST_B       0x670
#define TT_LIST_COL     0x680
#define TT_LIST_ROW     0x684
#define TT_LIST_LOCK1   0x6AE
#define TT_LIST_LOCK2   0x6B8
#define SV_F5_KEY       61                  /* keyboard key sheet: F1 = 57 ... F8 = 64 */
/* v10.6.134: the SAVE SLOTS row in the title menu, between LOAD GAME and QUIT */
#define SV_T_LISTN      0x14025BBDC         /* vf16: r14d = the rows, just before the row list's config */
#define SV_T_ROWS_DRAW  0x14025C7A0         /* (title, ctx, sheet): the menu rows */
#define SV_T_DECIDE     0x14025D39B         /* state 2 browse: test eax, eax (decided?) ; je end ; xor edx, edx ; mov ecx, SE */
#define SV_T_DECIDE_SE  0x14025D3AA         /* ... call SE(0x1000037): the game's decided step */
#define SV_T_DECIDE_END 0x14025D580
#define SV_T_LABELS     0x1407CA360         /* label sprite per item: 45 NEW GAME, 46 LOAD GAME, 48 QUIT */
#define SV_T_SPRITE     63                  /* the SAVE SLOTS label: appended by build-icons (icons.json title_labels) */
/* v10.6.135: state 6 (after its fade) acts on the item under the cursor: movsxd rcx, edx ; mov edx, items[rcx] ;
   test edx, edx ; je -> item 0 = 7 sub 1 (save, then on), 1 = 7 sub 2 (load), 2 = quit. The new game's start (state 4)
   ends in state 6 too, so a new save started from the SAVE SLOTS row read that row's item (QUIT): the game closed. */
#define SV_T_ITEM_READ  0x14025C48C
#define SV_T_GO_ON      0x14025C4DD         /* item 0 */
#define SV_T_GO_LOAD    0x14025C4B9         /* item 1 */
#define SV_T_GO_QUIT    0x14025C4A8         /* item 2 */
#define SV_T_GO_NONE    0x14025C5E7
#define SV_T_OURS       (-1)

typedef void (*SvSetSlotFn)(int slot);
typedef uint64_t (*SvFn4)(void *a, void *b, void *c, void *d);
typedef void (*SvResetFn)(int slot, uint8_t keep_flag);
typedef void (*SvTitleFn)(uint8_t *t);
typedef void (*SvTitleDrawFn)(uint8_t *t, void *ctx);
typedef void (*SvAnimFn)(uint8_t *ctl, int slot, uint8_t on);
typedef void (*SvAnim2Fn)(uint8_t *ctl, int slot, uint8_t on, int a4);
typedef void (*SvCardDataFn)(void *card_data);
typedef void (*SvVoidFn)(void);
typedef uint8_t *(*SvOptionsFn)(void);
typedef void (*SvSettingsFn)(uint8_t *options, int a2);
typedef uint8_t *(*SvGtixFn)(void *gtix, int index);
typedef void (*SvRowsFn)(uint8_t *t, void *ctx, uint8_t *sheet);
typedef void (*SvGlowFn)(void *params, void *ctx, uint8_t *ctl, int slot);
typedef void (*SvFadeFn)(int a, int frames);
typedef uint8_t (*SvBoolFn)(void);
typedef void (*SvBgmStopFn)(int a, int frames);
typedef void (*SvQuitFn)(void *framework);
typedef struct SvAP { float x, y, sx, sy, rot, opacity; int32_t a; uint32_t colour; } SvAP;   /* anim frame params */

static int sv_boot_hooked, sv_dlc_hooked, sv_reset_hooked, sv_title_hooked, sv_row_hooked, sv_overlay;
static uint8_t *volatile sv_t_built;        /* the title whose row list has the SAVE SLOTS row (NULL: none) */
static int sv_t_n, sv_t_ins, sv_t_items[3]; /* that title's own rows (items as built), our row's place (before QUIT) */
static int sv_quit_phase;                   /* QUIT one row lower: 1 fade asked for, 2 fading, 3 quit asked for */
static int sv_t_art_logged;
static SvRowsFn sv_rows_orig;
static int sv_started = -1;                 /* the slot the start-up (or the title) loaded (-1: not yet / not hooked) */
static int sv_started_new;                  /* ... and it had no save: a new game */
static volatile LONG sv_dlc_depth;          /* inside the DLC window's step */
static int sv_dlc_logged;
static SvFn4 sv_dlc_step_orig, sv_dlc_list_orig, sv_obtained_orig;
static SvTitleFn sv_title_update_orig;
static SvTitleDrawFn sv_title_draw_orig;
static char g_sv_test_root[MAX_PATH];       /* self test: a scratch "Saved Games\VGDD2\" */
static void sl_dir_forget(void);            /* sealed.c */

/* ---- paths ---------------------------------------------------------------------------------------------------- */

static int sv_root(char *out)               /* ...\Saved Games\VGDD2\ */
{
    char prof[MAX_PATH];
    DWORD n;
    if (g_sv_test_root[0]) { strcpy_s(out, MAX_PATH, g_sv_test_root); return 1; }
    n = GetEnvironmentVariableA("USERPROFILE", prof, MAX_PATH);
    if (!n || n >= MAX_PATH - 96) return 0;
    sprintf_s(out, MAX_PATH, "%s\\Saved Games\\VGDD2\\", prof);
    return 1;
}

static int sv_save_path(char *out, int slot, int second)   /* SAVELOAD\SV_%03d.dat / .dat2 (the game's names) */
{
    char root[MAX_PATH];
    if (slot < 0 || slot >= SV_SLOTS || !sv_root(root)) return 0;
    sprintf_s(out, MAX_PATH, "%sSAVELOAD\\SV_%03d.dat%s", root, slot, second ? "2" : "");
    return 1;
}

static int sv_exists(const char *path) { return GetFileAttributesA(path) != INVALID_FILE_ATTRIBUTES; }

static int sv_has_file(int slot)
{
    char p[MAX_PATH];
    return sv_save_path(p, slot, 0) && sv_exists(p);
}

static void sv_subdir_of(int slot, char *out, size_t n)
{
    if (slot <= 0 || slot >= SV_SLOTS) out[0] = 0;
    else sprintf_s(out, n, "slot%02d\\", slot);
}

/* deckfilter.c / sealed.c: this run's subfolder for per-save files ("" = the main save) */
static const char *sv_subdir(void)
{
    static char s[16];
    sv_subdir_of(sv_started, s, sizeof s);
    return s;
}

/* the subfolder is known (the start-up picked the slot, or slots are not hooked) */
static int sv_dirs_final(void) { return !sv_boot_hooked || sv_started >= 0; }

static const char *sv_label(int slot, char *buf, size_t n)
{
    if (slot == 0) strcpy_s(buf, n, "MAIN SAVE");
    else sprintf_s(buf, n, "SAVE %d", slot + 1);
    return buf;
}

/* ---- SaveSlot.txt ---------------------------------------------------------------------------------------------- */

/* "slot=N" at a line start (spaces, case, comments, CRLF allowed); N 0-10, else -1 */
static int sv_parse_choice(const char *t)
{
    const char *p = t;
    while (p && *p) {
        const char *e = p, *q;
        while (*e && *e != '\n') e++;
        while (p < e && (*p == ' ' || *p == '\t')) p++;
        if (e - p >= 4 && _strnicmp(p, "slot", 4) == 0) {
            q = p + 4;
            while (q < e && (*q == ' ' || *q == '\t')) q++;
            if (q < e && *q == '=') {
                char *end;
                long v;
                q++;
                v = strtol(q, &end, 10);
                if (end != q && end <= e && v >= 0 && v < SV_SLOTS) return (int)v;
                return -1;
            }
        }
        p = *e ? e + 1 : e;
    }
    return -1;
}

static int sv_read_choice(void)
{
    char root[MAX_PATH], path[MAX_PATH], buf[512];
    FILE *f = NULL;
    size_t n;
    if (!sv_root(root)) return -1;
    sprintf_s(path, MAX_PATH, "%s%s", root, SV_CHOICE_FILE);
    if (fopen_s(&f, path, "rb") != 0 || !f) return -1;
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    return sv_parse_choice(buf);
}

static int sv_write_choice(int slot)
{
    char root[MAX_PATH], path[MAX_PATH], tmp[MAX_PATH], text[256];
    HANDLE f;
    DWORD wr = 0;
    int n, ok;
    if (slot < 0 || slot >= SV_SLOTS || !sv_root(root)) return 0;
    CreateDirectoryA(root, NULL);
    sprintf_s(path, MAX_PATH, "%s%s", root, SV_CHOICE_FILE);
    sprintf_s(tmp, MAX_PATH, "%s.tmp", path);
    n = sprintf_s(text, sizeof text, "# The save the game loads at the start: 0 = main save, 1-10 = SAVE 2-11 (fan mod SAVE SLOTS on the title screen).\r\n"
                                     "slot=%d\r\n", slot);
    f = CreateFileA(tmp, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    ok = f != INVALID_HANDLE_VALUE && n > 0 && WriteFile(f, text, (DWORD)n, &wr, NULL) && wr == (DWORD)n;
    if (f != INVALID_HANDLE_VALUE) CloseHandle(f);
    ok = ok && MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH);
    if (!ok) DeleteFileA(tmp);
    elog("save slots: %s %s = slot %d", ok ? "wrote" : "could NOT write", path, slot);
    return ok;
}

/* ---- save files (savedata.py's format) ------------------------------------------------------------------------- */

static uint32_t sv_hash31(const uint8_t *p, size_t n)
{
    uint32_t h = 0;
    while (n--) h = h * 31 + *p++;
    return h;
}

/* a whole SV_%03d file, checked (header, size, inner hash, end marker); returns the malloc'd body or NULL */
static uint8_t *sv_read_body(const char *path)
{
    size_t got = 0;
    uint8_t *b = df_file_read(path, 0, 0, &got), *body;
    int ok = b && got == 16 + SV_BODY && memcmp(b, "LCSL", 4) == 0 && *(uint32_t *)(b + 8) == SV_BODY;
    if (ok) {
        const uint8_t *d = b + 16;
        ok = *(const uint32_t *)d == SV_BODY && *(const uint32_t *)(d + 4) == sv_hash31(d + 8, SV_BODY - 8) &&
             *(const uint32_t *)(d + SV_BODY - 4) == SV_TRAILER;
    }
    if (!ok) { free(b); return NULL; }
    body = (uint8_t *)malloc(SV_BODY);
    if (body) memcpy(body, b + 16, SV_BODY);
    free(b);
    return body;
}

/* a new save at the start-up gets the main save's Options (the slot's own are all 0 = the first-start values) */
static int sv_copy_main_options(void)
{
    char path[MAX_PATH];
    uint8_t *body;
    if (!sv_save_path(path, 0, 0)) return 0;
    body = sv_read_body(path);
    if (!body) { elog("save slots: main save not readable: the new save keeps the first-start options"); return 0; }
    memcpy(RVA(SV_BUF) + SV_OPT, body + SV_OPT, SV_OPT_SIZE);
    free(body);
    elog("save slots: the new save got the main save's options (refresh rate %d)", RVA(SV_BUF)[SV_OPT + 0xF]);
    return 1;
}

/* ---- start-up --------------------------------------------------------------------------------------------------- */

static int sv_boot_pick(int slot)
{
    uint8_t *sys = RVA(SV_SYS);
    int want = sv_read_choice(), from = slot;
    char what[24];
    if (want >= 0) slot = want;
    if (slot < 0 || slot >= SV_SLOTS) slot = 0;
    if (slot > 0) {                                 /* slots 1-10: the file decides */
        uint16_t *used = (uint16_t *)(sys + SV_REC(slot));
        int have = sv_has_file(slot);
        if (!have && *used) { elog("save slots: slot %d has a record but no file: a new game", slot); *used = 0; }
        else if (have && !*used) { elog("save slots: slot %d has a file but no record: loaded", slot); *used = 1; }
    }
    *(uint16_t *)(sys + SV_SYS_NEXT) = (uint16_t)slot;
    sv_started = slot;
    sv_started_new = slot > 0 && !*(uint16_t *)(sys + SV_REC(slot));
    if (sv_started_new) sv_copy_main_options();
    elog("save slots: starting %s (slot %d%s; the game's own choice was %d, SaveSlot.txt %d)", sv_label(slot, what, sizeof what),
         slot, sv_started_new ? ", NEW: no cards, DLC cards held back" : slot ? ", DLC cards held back" : "", from, want);
    return slot;
}

static void sv_boot_slot(int slot)
{
    int s = slot;
    GUARDED("save slots: start-up slot", s = sv_boot_pick(slot));
    ((SvSetSlotFn)RVA(SV_SET_SLOT))(s);
}

/* the title's NEW GAME (its only call of new_game_reset): the slot in play, not always 0 */
static int sv_reset_slot(void)
{
    int s = *(volatile int32_t *)RVA(SV_CUR);
    return s >= 0 && s < SV_SLOTS ? s : 0;
}

static void sv_newgame_reset(int slot, uint8_t keep_flag)
{
    int s = slot;
    GUARDED("save slots: new game slot", s = sv_reset_slot());
    elog("save slots: NEW GAME resets slot %d (the title asked for %d)", s, slot);
    ((SvResetFn)RVA(SV_RESET))(s, keep_flag);
}

/* ---- DLC cards held back in slots 1-10 --------------------------------------------------------------------------- */

static int sv_new_save_now(void)
{
    int s = *(volatile int32_t *)RVA(SV_CUR);
    return s > 0 && s < SV_SLOTS;
}

static int sv_dlc_blocked(void) { return sv_dlc_depth > 0 && sv_new_save_now(); }

static uint64_t sv_dlc_step_hook(void *w, void *b, void *c, void *d)
{
    uint64_t r;
    InterlockedIncrement(&sv_dlc_depth);
    r = sv_dlc_step_orig(w, b, c, d);
    InterlockedDecrement(&sv_dlc_depth);
    return r;
}

static uint64_t sv_dlc_list_hook(void *list, void *dlc, void *c, void *d)
{
    uint64_t r = sv_dlc_list_orig(list, dlc, c, d);
    if (list && sv_dlc_blocked()) {
        int32_t *n = (int32_t *)list;
        if (*n > 0) elog("save slots: DLC %d: %d card(s) held back (slot %d)", (int)(intptr_t)dlc, *n, *(int32_t *)RVA(SV_CUR));
        *n = 0;
        r &= ~(uint64_t)0xFF;                       /* al = 0: no cards */
    }
    return r;
}

static uint64_t sv_obtained_hook(void *out, void *in, void *c, void *d)
{
    if (out && sv_dlc_blocked()) {
        if (!sv_dlc_logged++) elog("save slots: DLC grant with no cards (slot %d)", *(int32_t *)RVA(SV_CUR));
        *(int32_t *)out = 0;
        return 0;
    }
    return sv_obtained_orig(out, in, c, d);
}

/* ---- v10.6.136: no "DLC purchased" popups (every save) -------------------------------------------------------------
 * The main menu's DlContentWindow (vtable 0x1406ABA80, made by 0x140035F60) runs a state machine in its update (slot 28
 * = 0x1400369F0; state +0x110, wanted state +0x114, change flag +0x11C):
 *   0  dlc_window_step 0x140038E70: the first owned DLC not received yet -> marked received, its supply flags (table
 *      0x90), its cards (kind 1, dlc_grant_card_set) or promo decks (kind 2, dlc_grant_promo), then a message box;
 *      al = 1, or al = 0 when none is left -> state 4
 *   1  wait for the message box -> 0          2  card-set names + ShopPackDetail screen -> 0
 *   3  promo deck screen -> 0                 4  task_kill (the window ends)
 * 2 and 3 only SHOW what state 0 gave (they read the window's list +0x1F50, which each grant resets). Here state 0 runs
 * the step until none is left, with the step's message box opens skipped (its 4 call sites go through dq_msgbox), then
 * asks for state 4: everything is given in one frame, nothing is shown. The step still goes through the detour above,
 * so new saves (slots 1-10) still get no DLC cards. */
#define DQ_VT_UPDATE   0x1406ABB60          /* DlContentWindow vtable 0x1406ABA80 slot 28 */
#define DQ_UPDATE      0x1400369F0
#define DQ_STEP_CALL   0x140036AC7          /* state 0: call dlc_window_step */
#define DQ_MSGBOX      0x1402CAA80          /* message box open (box, params); no caller reads its return */
#define DQ_MAX_STEPS   200                  /* DLC ids 1-141, each step marks one received */
typedef void (*DqUpdateFn)(uint8_t *w);
typedef void (*DqMsgFn)(void *box, void *params);
typedef uint64_t (*DqStepFn)(void *w);
/* the step's message boxes: card set (end of dlc_grant_card_set), promo (end of dlc_grant_promo), other kinds x 2 */
static const uint64_t dq_msg_sites[] = {0x140038078, 0x140038964, 0x140039138, 0x140039156};
static DqUpdateFn dq_update_orig;
static DqMsgFn dq_msg_open;
static DqStepFn dq_step;
static volatile LONG dq_silent;
static int dq_hooked, dq_given;

static void dq_msgbox(void *box, void *params)
{
    if (dq_silent) return;                      /* inside the silent run: no "DLC purchased" box */
    if (dq_msg_open) dq_msg_open(box, params);
}

static int dq_run(uint8_t *w)
{
    int n = 0;
    while (n < DQ_MAX_STEPS && (dq_step(w) & 0xFF)) n++;
    return n;
}

static void dq_update_hook(uint8_t *w)
{
    int st, n = -1;
    if (!w) return;
    st = w[0x11C] ? *(int32_t *)(w + 0x114) : *(int32_t *)(w + 0x110);
    if (st != 0 || !dq_step) { dq_update_orig(w); return; }
    InterlockedIncrement(&dq_silent);
    GUARDED("DLC popups", n = dq_run(w));
    InterlockedDecrement(&dq_silent);
    if (n > 0) {
        dq_given += n;
        elog("DLC popups: %d DLC(s) given without a popup (save slot %d)", n, *(int32_t *)RVA(SV_CUR));
    }
    *(int32_t *)(w + 0x114) = 4;                /* next frame the window's own update applies it: state 4 = task_kill */
    w[0x11C] = 1;
}

static int sv_redirect(uint64_t site, void *to);
static int sv_slot_swap(uint64_t va, void *fn, void **orig, uint64_t expect);

static void dq_install(void)
{
    /* update: mov [rsp+8], rbx ; mov [rsp+0x10], rsi ; push rdi ; sub rsp, 0x20 ; xor esi, esi ; lea rdi, [rcx+0x114] ;
       mov rbx, rcx ; cmp [rcx+0x11C], sil ; je ; mov eax, [rcx+0x110] */
    static const uint8_t upd_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20,
                                    0x33, 0xF6, 0x48, 0x8D, 0xB9, 0x14, 0x01, 0x00, 0x00, 0x48, 0x8B, 0xD9, 0x40, 0x38, 0xB1,
                                    0x1C, 0x01, 0x00, 0x00, 0x74, 0x23, 0x8B, 0x81, 0x10, 0x01, 0x00, 0x00};
    size_t i;
    int ok = sv_dlc_hooked && !memcmp(RVA(DQ_UPDATE), upd_b, sizeof upd_b) && mr_call_to(DQ_STEP_CALL, SV_DLC_STEP) &&
             *(void **)RVA(DQ_VT_UPDATE) == (void *)RVA(DQ_UPDATE);
    for (i = 0; ok && i < sizeof dq_msg_sites / sizeof *dq_msg_sites; i++) ok = mr_call_to(dq_msg_sites[i], DQ_MSGBOX);
    if (!ok) { elog("DLC popups: unexpected DLC window code: popups stay"); return; }
    dq_msg_open = (DqMsgFn)RVA(DQ_MSGBOX);
    dq_step = (DqStepFn)RVA(SV_DLC_STEP);       /* through the detour: new saves still get no DLC cards */
    /* a site left unredirected keeps its box; redirected ones open it as before outside the silent run */
    for (i = 0; ok && i < sizeof dq_msg_sites / sizeof *dq_msg_sites; i++) ok = sv_redirect(dq_msg_sites[i], (void *)dq_msgbox);
    if (ok) dq_hooked = sv_slot_swap(DQ_VT_UPDATE, (void *)dq_update_hook, (void **)&dq_update_orig, DQ_UPDATE);
    elog("DLC popups: %s", dq_hooked ? "off (DLC content given without the DLC purchased boxes / screens)" : "NOT hooked: popups stay");
}

/* self test stand-ins: a step with 3 pending DLCs, each opening its message box */
static int dq_t_steps, dq_t_msgs, dq_t_orig;
static uint8_t dq_t_win[0x200];
static uint64_t dq_t_step(void *w) { dq_msgbox(w, NULL); return ++dq_t_steps <= 3; }
static void dq_t_msg(void *box, void *params) { (void)box; (void)params; dq_t_msgs++; }
static void dq_t_update(uint8_t *w) { (void)w; dq_t_orig++; }

/* ---- slot list for the panel ---------------------------------------------------------------------------------- */

typedef struct SvInfo {
    int file, used, cards, bad;
    uint32_t seconds;
    uint16_t date[6];
    char name[48];
} SvInfo;

static SvInfo sv_info[SV_SLOTS];            /* under sv_lock */
static SRWLOCK sv_lock = SRWLOCK_INIT;

static int sv_cur_slot(void)                /* the save the game has loaded */
{
    int s = sv_started >= 0 ? sv_started : *(volatile int32_t *)RVA(SV_CUR);
    return s >= 0 && s < SV_SLOTS ? s : 0;
}

static void sv_body_info(const uint8_t *body, SvInfo *si)
{
    wchar_t wn[15];
    char u8[64];
    int o;
    memcpy(wn, body + SV_NAME, 14 * sizeof(wchar_t));
    wn[14] = 0;
    u8[0] = 0;
    if (!WideCharToMultiByte(CP_UTF8, 0, wn, -1, u8, sizeof u8, NULL, NULL)) u8[0] = 0;
    rk_name(si->name, sizeof si->name, u8);
    si->cards = 0;
    for (o = SV_COLL; o < SV_COLL_END && *(const uint32_t *)(body + o); o += 8) si->cards++;
}

static void sv_scan(void)
{
    SvInfo tmp[SV_SLOTS];
    const uint8_t *sys = RVA(SV_SYS);
    char path[MAX_PATH];
    int s;
    memset(tmp, 0, sizeof tmp);
    for (s = 0; s < SV_SLOTS; s++) {
        SvInfo *si = &tmp[s];
        const uint8_t *rec = sys + SV_REC(s);
        si->used = *(const uint16_t *)rec != 0;
        si->seconds = *(const uint32_t *)(rec + 4);
        memcpy(si->date, rec + 8, sizeof si->date);
        si->cards = -1;
        if (sv_save_path(path, s, 0) && sv_exists(path)) {
            uint8_t *body = sv_read_body(path);
            si->file = 1;
            if (body) { sv_body_info(body, si); free(body); }
            else { si->bad = 1; strcpy_s(si->name, sizeof si->name, "(file not readable)"); }
        }
    }
    AcquireSRWLockExclusive(&sv_lock);
    memcpy(sv_info, tmp, sizeof tmp);
    ReleaseSRWLockExclusive(&sv_lock);
}

static SvInfo sv_info_of(int s)
{
    SvInfo r;
    AcquireSRWLockShared(&sv_lock);
    r = sv_info[s];
    ReleaseSRWLockShared(&sv_lock);
    return r;
}

/* ---- DELETE: the slot's files to SaveSlots\deleted\ ---------------------------------------------------------------- */

static int sv_move_into(const char *src, const char *dst_dir, const char *name)
{
    char dst[MAX_PATH];
    if (!sv_exists(src)) return 1;
    sprintf_s(dst, MAX_PATH, "%s%s", dst_dir, name);
    if (MoveFileExA(src, dst, MOVEFILE_COPY_ALLOWED | MOVEFILE_WRITE_THROUGH)) return 1;
    elog("save slots: could not move %s (error %lu)", src, GetLastError());
    return 0;
}

static int sv_delete(int slot)
{
    char root[MAX_PATH], dir[MAX_PATH], src[MAX_PATH], name[32], sub[16];
    uint8_t *rec;
    SYSTEMTIME st;
    int ok = 1;
    if (slot <= 0 || slot >= SV_SLOTS || slot == sv_cur_slot() || !sv_root(root)) return 0;
    GetLocalTime(&st);
    sprintf_s(dir, MAX_PATH, "%sSaveSlots\\", root);
    CreateDirectoryA(dir, NULL);
    strcat_s(dir, MAX_PATH, "deleted\\");
    CreateDirectoryA(dir, NULL);
    sprintf_s(dir + strlen(dir), MAX_PATH - strlen(dir), "%04d%02d%02d_%02d%02d%02d_slot%02d\\", st.wYear, st.wMonth, st.wDay,
              st.wHour, st.wMinute, st.wSecond, slot);
    if (!CreateDirectoryA(dir, NULL) && GetLastError() != ERROR_ALREADY_EXISTS) { elog("save slots: cannot make %s", dir); return 0; }
    sprintf_s(name, sizeof name, "SV_%03d.dat", slot);
    if (sv_save_path(src, slot, 0)) ok &= sv_move_into(src, dir, name);
    strcat_s(name, sizeof name, "2");
    if (sv_save_path(src, slot, 1)) ok &= sv_move_into(src, dir, name);
    if (!ok) return 0;                              /* the save is still there: nothing else changes */
    sv_subdir_of(slot, sub, sizeof sub);
    sub[strlen(sub) - 1] = 0;                       /* "slotNN" */
    sprintf_s(src, MAX_PATH, "%sDeckLibrary\\%s", root, sub);
    sv_move_into(src, dir, "DeckLibrary");
    sprintf_s(src, MAX_PATH, "%sSneakPreview\\%s", root, sub);
    sv_move_into(src, dir, "SneakPreview");
    rec = RVA(SV_SYS) + SV_REC(slot);               /* the next save of the game writes SV_S01 with it cleared */
    *(uint16_t *)rec = 0;
    *(uint32_t *)(rec + 4) = 0;
    memset(rec + 8, 0, 12);
    if (sv_read_choice() == slot) sv_write_choice(sv_cur_slot());
    elog("save slots: slot %d deleted (files in %s)", slot, dir);
    return 1;
}

/* ---- the title screen ------------------------------------------------------------------------------------------ */

static uint8_t *volatile sv_title;
static volatile ULONGLONG sv_title_tick;
static volatile int sv_title_idle, sv_panel, sv_hold;
enum { SV_C_NONE, SV_C_NEW, SV_C_DELETE };
static volatile int sv_confirm, sv_confirm_slot;
enum { SV_GO_NONE, SV_GO_LOAD, SV_GO_NEW };
static volatile int sv_go, sv_go_slot;      /* asked for by the panel (window thread), carried out by the title frame */
enum { SV_PH_NONE, SV_PH_LOAD, SV_PH_NEW };
static int sv_phase, sv_phase_slot;         /* game thread: the title is loading / starting this slot */
static int sv_sel, sv_press = -1;
static char sv_status[200];
static int sv_fake_mouse;
static float sv_fake_mx, sv_fake_my;
static float sv_btn[4];                     /* the native button's box, written by the title's draw */
static volatile ULONGLONG sv_btn_tick;
static ULONGLONG sv_btn_since;
static int sv_btn_logged, sv_btn_fail_logged;
static float sv_bx = 1610, sv_by = 36;      /* vgdd2_ui.ini titleslots_x / titleslots_y */
static ULONGLONG sv_ini_check;
static FILETIME sv_ini_time;
static DWORD sv_ini_size;
static int sv_ini_seen;

static int sv_keys_down(void)
{
    static const int keys[] = {VK_RETURN, VK_ESCAPE, VK_SPACE, VK_BACK, VK_UP, VK_DOWN, VK_LEFT, VK_RIGHT, VK_F5,
                               VK_DELETE, 'Z', 'X', VK_LBUTTON, VK_RBUTTON};
    int i;
    for (i = 0; i < (int)(sizeof keys / sizeof keys[0]); i++)
        if (GetAsyncKeyState(keys[i]) & 0x8000) return 1;
    return 0;
}

/* the title menu waiting for a choice: state 2, browse, nothing changing, the row list not locked */
static int sv_title_is_idle(const uint8_t *t)
{
    return *(const int32_t *)(t + TT_STATE) == 2 && *(const int32_t *)(t + TT_SUB) == 1 && !t[TT_CHANGE] &&
           !t[TT_SUBCHANGE] && !t[TT_ATTRACT] && !t[TT_LIST_LOCK1] && !t[TT_LIST_LOCK2] &&
           *(const int32_t *)(t + TT_ROWS) > 0 && *(const int32_t *)(t + TT_ROWS) <= 3;
}

/* the row under the cursor, as the title's state 6 reads it (0x14025C43F); -1 = none. With the SAVE SLOTS row the
   list has one row more than the title's items (v10.6.134). */
static int sv_title_cursor(const uint8_t *t)
{
    int i, rows = t == sv_t_built ? sv_t_n + 1 : *(const int32_t *)(t + TT_ROWS);
    if (t[TT_LIST_LOCK2] || t[TT_LIST_LOCK1]) return -1;
    if (*(const int32_t *)(t + TT_LIST_ORIENT) == 0)
        i = (*(const int32_t *)(t + TT_LIST_ROW) + 1) * *(const int32_t *)(t + TT_LIST_A) + *(const int32_t *)(t + TT_LIST_B);
    else
        i = (*(const int32_t *)(t + TT_LIST_COL) + 1) * *(const int32_t *)(t + TT_LIST_B) + *(const int32_t *)(t + TT_LIST_A);
    return i >= 0 && i < rows && i < 4 ? i : -1;
}

/* the title item shown on list row r: the game's own rows, SAVE SLOTS (SV_T_OURS) before the last one (QUIT);
   -2 = no such row */
static int sv_t_item_at(int r)
{
    if (r < 0) return -2;
    if (!sv_t_built) return r < sv_t_n ? sv_t_items[r] : -2;
    if (r > sv_t_n) return -2;
    if (r < sv_t_ins) return sv_t_items[r];
    if (r == sv_t_ins) return SV_T_OURS;
    return sv_t_items[r - 1];
}

/* the title's own "decided" fields (0x14025D425..): LOAD -> 6 (fade, then the item read sv_t_item_cb answers 1 =
   7 sub 2 load); NEW = 7 sub 0 (the new game without a save; its start, state 4, ends in state 6, answered 0 = 7 sub 1).
   Nothing is written into the title's items (v10.6.135: before, LOAD wrote item 1 at the cursor). */
static int sv_title_set(uint8_t *t, int load)
{
    *(int32_t *)(t + TT_NEXT) = load ? 6 : 7;
    *(int32_t *)(t + TT_SUBNEXT) = 0;
    t[TT_SUBCHANGE] = 1;
    t[TT_CHANGE] = 1;
    *(int32_t *)(t + TT_IDLE) = 0;
    return 1;
}

/* the slot becomes the one in play: the game's slot, the start-up's choice, the engine's per-save folders */
static void sv_select_slot(int slot, int is_new)
{
    uint8_t *sys = RVA(SV_SYS);
    ((SvSetSlotFn)RVA(SV_SET_SLOT))(slot);
    *(uint16_t *)(sys + SV_SYS_NEXT) = (uint16_t)slot;
    sv_write_choice(slot);
    if (sv_started != slot) {
        if (!df_lib_forget()) elog("save slots: deck library NOT reset (a deck list is open?)");
        sl_dir_forget();
    }
    sv_started = slot;
    sv_started_new = is_new;
}

/* game thread, the title idle: carry out what the panel asked for */
static void sv_title_go(uint8_t *t)
{
    int kind = sv_go, slot = sv_go_slot;
    uint8_t *ctl = t + TT_ANIM;
    char lb[24];
    sv_go = SV_GO_NONE;
    if (slot < 0 || slot >= SV_SLOTS) return;
    sv_select_slot(slot, kind == SV_GO_NEW);
    ((MrSeFn)RVA(0x140077330))(0x1000037, 0);              /* the decide sound, then the rows go (as the game's) */
    ((SvAnimFn)RVA(0x1402BC540))(ctl, 0xF, 1);  ((SvAnim2Fn)RVA(0x1402BC7A0))(ctl, 0xF, 1, 0);
    ((SvAnimFn)RVA(0x1402BC540))(ctl, 0x10, 1); ((SvAnim2Fn)RVA(0x1402BC7A0))(ctl, 0x10, 1, 0);
    ((SvAnimFn)RVA(0x1402BC540))(ctl, 0xE, 1);  ((SvAnim2Fn)RVA(0x1402BC7A0))(ctl, 0xE, 1, 0);
    sv_title_set(t, kind == SV_GO_LOAD);
    sv_phase = kind == SV_GO_LOAD ? SV_PH_LOAD : SV_PH_NEW;
    sv_phase_slot = slot;
    elog("save slots: title %s %s (slot %d)", kind == SV_GO_LOAD ? "loads" : "starts a new game in", sv_label(slot, lb, sizeof lb), slot);
}

/* after the title's update: a load of another slot is done (state 7 sub 2 asked for state 8) -> the start-up's
   after-load steps again: card data links, banned words, settings */
static void sv_title_after(uint8_t *t)
{
    int next = *(int32_t *)(t + TT_NEXT), state = *(int32_t *)(t + TT_STATE);
    if (sv_phase == SV_PH_LOAD && (state == 8 || (next == 8 && t[TT_CHANGE]))) {
        void *cd = *(void **)RVA(0x140BFD220);
        sv_phase = SV_PH_NONE;
        if (cd) { ((SvCardDataFn)RVA(0x140048DD0))(cd); ((SvCardDataFn)RVA(0x140049BA0))(cd); }
        ((SvVoidFn)RVA(0x140289300))();
        ((SvSettingsFn)RVA(0x140083A00))(((SvOptionsFn)RVA(0x1402D11D0))(), 0);
        elog("save slots: slot %d loaded at the title (slot in play %d): card data, settings applied", sv_phase_slot,
             *(int32_t *)RVA(SV_CUR));
    } else if (sv_phase == SV_PH_NEW && (state == 8 || (next == 8 && t[TT_CHANGE]))) {   /* after 4 -> 6 -> 7 sub 1 */
        sv_phase = SV_PH_NONE;
        elog("save slots: new game in slot %d started (slot in play %d)", sv_phase_slot, *(int32_t *)RVA(SV_CUR));
    } else if (sv_phase != SV_PH_NONE && state == 2 && !t[TT_CHANGE] && *(int32_t *)(t + TT_SUB) == 1) {
        elog("save slots: the title went back to its menu (phase %d)", sv_phase);
        sv_phase = SV_PH_NONE;
    }
}

/* before the title's update: 1 = the title waits this frame (the panel is open, or its keys are still down) */
static int sv_title_frame(uint8_t *t)
{
    sv_title = t;
    sv_title_tick = GetTickCount64();
    if (sv_quit_phase) {                            /* QUIT under SAVE SLOTS: the title's state 6 for item 2, here */
        sv_title_idle = 0;
        if (sv_quit_phase == 1) { ((SvFadeFn)RVA(0x1402888B0))(0, 0x1E); sv_quit_phase = 2; }
        else if (sv_quit_phase == 2 && ((SvBoolFn)RVA(0x1402887F0))()) {
            ((SvBgmStopFn)RVA(0x140076DF0))(0, 0x3C);
            ((SvQuitFn)RVA(0x140509C20))(*(void **)RVA(0x14D32B010));
            sv_quit_phase = 3;
            elog("save slots: QUIT (the title's own quit, one row lower)");
        }
        return 1;
    }
    sv_title_idle = sv_title_is_idle(t);
    if (sv_go != SV_GO_NONE) {
        if (!sv_title_idle) { sv_go = SV_GO_NONE; return 0; }
        if (sv_keys_down()) return 1;
        sv_title_go(t);
        return 0;
    }
    if (sv_panel) return 1;
    if (sv_hold) {
        if (sv_keys_down()) return 1;
        sv_hold = 0;
    }
    return 0;
}

static void sv_title_update_hook(uint8_t *t)
{
    int hold = 0;
    GUARDED("save slots: title", hold = sv_title_frame(t));
    if (hold) return;
    sv_title_update_orig(t);
    GUARDED("save slots: title after", sv_title_after(t));
}

static int sv_visible(void)
{
    return sv_overlay && sv_title && GetTickCount64() - sv_title_tick < 250 && (sv_title_idle || sv_panel);
}

/* ---- v10.6.134: the SAVE SLOTS row in the title menu ----------------------------------------------------------------
 * User 2026-11-16 (a screenshot of NEW GAME / LOAD GAME / QUIT): "I was more thinking a button like this".
 *  - vf16 0x14025BAD0 builds the row list (+0x610) for r14d rows from parts 74 (box 1163, 658) / 76 (row pitch 90):
 *    the mid hook at 0x14025BBDC asks for one row more when the title sheet has the label (sprite 63) and notes the
 *    title's items; the title's own count (+0x108) and items stay as they are.
 *  - the rows draw 0x14025C7A0 is replaced (same calls: anim params of slot item + 0xA, red bar sprite 0x31 / glow
 *    slots 0xF 0xE 0x10 under the cursor, the label, the context tint +0x380C..+0x3818 for a coloured frame) and draws
 *    the rows in list order: the title's rows with SAVE SLOTS before the last one (QUIT), which takes QUIT's slide-in.
 *  - the decided check (state 2, 0x14025D39B) goes through sv_t_decide_cb: SAVE SLOTS -> SE + the panel; QUIT one row
 *    lower -> its own steps here (the game's would read the 4th item = the window pointer +0x118): SE, rows out,
 *    fade 30, bgm stop, framework quit; any other row -> the game's decided step. */

static int sv_t_has_art(uint8_t *t)
{
    uint8_t *sheet = ((SvGtixFn)RVA(0x14028E840))(t + 0x180, 0);
    return cb_sheet_ok(sheet, SV_T_SPRITE);
}

/* v10.6.135: the item state 6 acts on: the panel's choice while the title carries it out (LOAD 1; NEW 0: the new
   game's start ends in state 6 and must go on into the game), else the item on the cursor's row (with the SAVE SLOTS
   row: the list order; without: the game's own read). -1 = none (state 6 does nothing). */
static int sv_t_state6_item(const uint8_t *t, int idx)
{
    if (sv_phase == SV_PH_LOAD) return 1;
    if (sv_phase == SV_PH_NEW) return 0;
    if (t == sv_t_built) {
        int it = sv_t_item_at(idx);
        return it >= 0 && it <= 2 ? it : -1;
    }
    if (idx >= -1 && idx <= 3) return *(const int32_t *)(t + TT_ITEMS + 4 * idx);   /* as the game reads it */
    return -1;
}

static void sv_t_item_cb(Regs *r)
{
    uint8_t *t = (uint8_t *)(uintptr_t)r->rsi;
    int idx = (int32_t)(uint32_t)r->rdx, item = -1;
    GUARDED("save slots: title state 6 item", item = sv_t_state6_item(t, idx));
    r->rcx = (uint64_t)(int64_t)idx;                /* the movsxd this hook covers */
    r->rdx = (uint32_t)item;
    r->resume = (uint64_t)(uintptr_t)RVA(item == 0 ? SV_T_GO_ON : item == 1 ? SV_T_GO_LOAD : item == 2 ? SV_T_GO_QUIT : SV_T_GO_NONE);
}

static void sv_t_listn(uint8_t *t, Regs *r)
{
    int n = (int)(uint32_t)r->r14;
    sv_t_built = NULL;
    sv_phase = SV_PH_NONE;                          /* a new title menu: nothing of an earlier one goes on */
    if (!sv_overlay || !sv_row_hooked || n < 1 || n > 3) return;
    if (!sv_t_has_art(t)) {
        if (!sv_t_art_logged++) elog("save slots: the title sheet has no SAVE SLOTS label (sprite %d, build-icons): the button instead", SV_T_SPRITE);
        return;
    }
    memcpy(sv_t_items, t + TT_ITEMS, sizeof sv_t_items);
    sv_t_n = n;
    sv_t_ins = n - 1;                               /* before the last row, QUIT */
    sv_t_built = t;
    r->r14 = (uint64_t)(uint32_t)(n + 1);
    elog("save slots: title menu with %d rows + SAVE SLOTS as row %d", n, sv_t_ins);
}

static void sv_t_listn_cb(Regs *r)
{
    GUARDED("save slots: title row list", sv_t_listn((uint8_t *)(uintptr_t)r->rdi, r));
}

static void sv_t_sprite(void *ctx, uint8_t *sheet, int sprite, const SvAP *p)
{
    uint32_t *tint = (uint32_t *)((uint8_t *)ctx + 0x380C);
    if (p->colour != 0xFFFFFFFFu) tint[0] = tint[1] = tint[2] = tint[3] = p->colour;
    ((MrSheetDrawFn)RVA(0x1403B7630))(ctx, 1, sheet, sprite, p->x, p->y, p->sx, p->sy, p->rot, p->opacity, p->a, 1);
    if (p->colour != 0xFFFFFFFFu) tint[0] = tint[1] = tint[2] = tint[3] = 0xFFFFFFFFu;
}

/* 0x14025C7A0 in list order, with the SAVE SLOTS row; 0 = not this title's (the game's own draw runs) */
static int sv_rows_draw(uint8_t *t, void *ctx, uint8_t *sheet)
{
    uint8_t *ctl = t + TT_ANIM, *box = *(uint8_t **)(sheet + 0x28) + 0x34 * 0x4A, *row = *(uint8_t **)(sheet + 0x28) + 0x34 * 0x4C;
    const int32_t *labels = (const int32_t *)RVA(SV_T_LABELS);
    float x0 = *(int16_t *)(box + 8), y = *(int16_t *)(box + 0xA), pitch = *(int16_t *)(row + 0xE);
    int r, n = sv_t_n + 1, cur = sv_title_cursor(t), last = sv_t_items[sv_t_n - 1];
    if (!cb_sheet_ok(sheet, SV_T_SPRITE)) return 0;
    for (r = 0; r < n; r++) {
        int item = sv_t_item_at(r);
        if (item != SV_T_OURS && (item < 0 || item > 2)) return 0;
    }
    if (last < 0 || last > 2) return 0;
    for (r = 0; r < n; r++) {
        int item = sv_t_item_at(r);
        SvAP p = {0, 0, 1, 1, 0, 1, 0, 0xFFFFFFFFu};
        ((MrAnimParamsFn)RVA(0x1402BD3E0))(ctl, (item == SV_T_OURS ? last : item) + 0xA, (float *)&p, 0);
        p.x += x0;
        p.y += y;
        if (r == cur) {
            if (((MrAnimBusyFn)RVA(0x1402BD760))(ctl, 0xF)) sv_t_sprite(ctx, sheet, 0x31, &p);
            else ((SvGlowFn)RVA(0x1402C60C0))(&p, ctx, ctl, 0xF);
            ((SvGlowFn)RVA(0x1402C60C0))(&p, ctx, ctl, 0xE);
            ((SvGlowFn)RVA(0x1402C60C0))(&p, ctx, ctl, 0x10);
        }
        sv_t_sprite(ctx, sheet, item == SV_T_OURS ? SV_T_SPRITE : labels[item], &p);
        y += pitch;
    }
    return 1;
}

static void sv_rows_hook(uint8_t *t, void *ctx, uint8_t *sheet)
{
    int done = 0;
    if (t && t == sv_t_built && ctx && sheet) GUARDED("save slots: title rows", done = sv_rows_draw(t, ctx, sheet));
    if (!done) sv_rows_orig(t, ctx, sheet);
}

/* what a decided row does: 0 = the game's step, 1 = SAVE SLOTS (the panel), 2 = QUIT one row lower (here) */
static int sv_t_decide_kind(const uint8_t *t)
{
    int c, item;
    if (!t || t != sv_t_built) return 0;
    c = sv_title_cursor(t);
    item = sv_t_item_at(c);
    if (item == SV_T_OURS) return 1;
    if (c > sv_t_ins && item >= 0) return 2;
    return 0;
}

static void sv_t_rows_out(uint8_t *t)              /* the decided step's sound and rows leaving (0x14025D3A3..) */
{
    uint8_t *ctl = t + TT_ANIM;
    ((MrSeFn)RVA(0x140077330))(0x1000037, 0);
    *(int32_t *)(t + TT_IDLE) = 0;
    ((SvAnimFn)RVA(0x1402BC540))(ctl, 0xF, 1);  ((SvAnim2Fn)RVA(0x1402BC7A0))(ctl, 0xF, 1, 0);
    ((SvAnimFn)RVA(0x1402BC540))(ctl, 0x10, 1); ((SvAnim2Fn)RVA(0x1402BC7A0))(ctl, 0x10, 1, 0);
    ((SvAnimFn)RVA(0x1402BC540))(ctl, 0xE, 1);  ((SvAnim2Fn)RVA(0x1402BC7A0))(ctl, 0xE, 1, 0);
}

static void sv_open(void);

static void sv_t_decide(uint8_t *t, Regs *r)
{
    int kind = sv_t_decide_kind(t);
    if (kind == 1) {
        ((MrSeFn)RVA(0x140077330))(0x1000037, 0);
        sv_open();
        r->resume = (uint64_t)(uintptr_t)RVA(SV_T_DECIDE_END);
    } else if (kind == 2) {
        sv_t_rows_out(t);
        sv_quit_phase = 1;
        r->resume = (uint64_t)(uintptr_t)RVA(SV_T_DECIDE_END);
    }
}

static void sv_t_decide_cb(Regs *r)
{
    if (!(uint32_t)r->rax) { r->resume = (uint64_t)(uintptr_t)RVA(SV_T_DECIDE_END); return; }   /* not decided */
    r->rdx = 0;                                     /* the game's decided step: the two instructions this covers */
    r->rcx = 0x1000037;
    r->resume = (uint64_t)(uintptr_t)RVA(SV_T_DECIDE_SE);
    GUARDED("save slots: title decide", sv_t_decide((uint8_t *)(uintptr_t)r->rbx, r));
}

/* ---- the button, drawn by the game in the title's draw step ------------------------------------------------------- */

static void sv_tune_poll(void)
{
    WIN32_FILE_ATTRIBUTE_DATA a;
    ULONGLONG now = GetTickCount64();
    int seen;
    if (!cb_ini_path[0] || now - sv_ini_check < 500) return;
    sv_ini_check = now;
    seen = GetFileAttributesExA(cb_ini_path, GetFileExInfoStandard, &a) != 0;
    if (seen && sv_ini_seen && !CompareFileTime(&a.ftLastWriteTime, &sv_ini_time) && a.nFileSizeLow == sv_ini_size) return;
    if (!seen && !sv_ini_seen) return;
    sv_ini_seen = seen;
    sv_bx = 1610; sv_by = 36;
    if (seen) {
        char buf[4096], *p;
        FILE *f = NULL;
        size_t n;
        sv_ini_time = a.ftLastWriteTime; sv_ini_size = a.nFileSizeLow;
        if (fopen_s(&f, cb_ini_path, "rb") == 0 && f) {
            n = fread(buf, 1, sizeof buf - 1, f);
            fclose(f);
            buf[n] = 0;
            for (p = buf; *p; p++) *p = (char)tolower((unsigned char)*p);
            if ((p = strstr(buf, "titleslots_x")) && (p = strchr(p, '='))) sv_bx = strtof(p + 1, NULL);
            if ((p = strstr(buf, "titleslots_y")) && (p = strchr(p, '='))) sv_by = strtof(p + 1, NULL);
            if (sv_bx < 0 || sv_bx > 1920 - 270) sv_bx = 1610;
            if (sv_by < 0 || sv_by > 1080 - 60) sv_by = 36;
        }
    }
    elog("save slots: title button at %.0f, %.0f (%s)", sv_bx, sv_by, seen ? CB_INI : "built-in");
}

static int sv_mouse(float *x, float *y)
{
    if (sv_fake_mouse) { *x = sv_fake_mx; *y = sv_fake_my; return 1; }
    return df_mouse(x, y);
}

static void sv_title_draw(uint8_t *t, void *ctx)
{
    uint8_t *kb, *keys;
    ULONGLONG now = GetTickCount64();
    float x, y, w = 270, h = 60, cap, mx, my, a;
    int hot, red, tw;
    uint32_t col;
    if (!ctx || t != sv_title || !sv_overlay || !sv_title_is_idle(t) || t == sv_t_built) { sv_btn_since = 0; return; }   /* the row is the way in */
    sv_tune_poll();
    kb = cb_sheet(5, 7);
    if (!kb || cb_fh(0) <= 0) {
        if (!sv_btn_fail_logged) {
            sv_btn_fail_logged = 1;
            elog("save slots: title has no key_button art / font (%p, %d): the overlay draws the button", (void *)kb, cb_fh(0));
        }
        return;
    }
    if (!sv_btn_since) sv_btn_since = now;
    keys = cb_keyboard();
    x = sv_bx; y = sv_by;
    cap = 30.0f * h / 60.0f;                        /* the end pieces keep their shape */
    a = (float)(now - sv_btn_since) / 150.0f;
    if (a > 1) a = 1;
    col = 0xFFFFFF00u | (uint32_t)(a * 255.0f + 0.5f);
    hot = !sv_panel && sv_mouse(&mx, &my) && mx >= x && mx <= x + w && my >= y && my <= y + h;
    red = !sv_panel && (hot || sv_press == 0);
    cb_put(ctx, kb, red ? 5 : 2, x, y, cap, h, col);
    cb_put(ctx, kb, red ? 6 : 3, x + cap, y, w - 2 * cap, h, col);
    cb_put(ctx, kb, red ? 7 : 4, x + w - cap, y, cap, h, col);
    if (!(keys && cb_put(ctx, keys, SV_F5_KEY, x + 20, y + 12, 36, 36, col)))
        cb_text(ctx, x + 20, y + h / 2 - 35 * 0.3f, 35 * 0.6f, L"F5", col);
    tw = cb_text(ctx, x + 67, y + h / 2 - 35 / 2.0f + 1, 35, L"Save Slots", col);
    sv_btn[0] = x; sv_btn[1] = y; sv_btn[2] = x + w; sv_btn[3] = y + h;
    sv_btn_tick = now;
    if (!sv_btn_logged) {
        sv_btn_logged = 1;
        elog("save slots: title button drawn by the game (keys %s, label width %d)", keys ? "keyboard F5" : "text", tw);
    }
}

static void sv_title_draw_hook(uint8_t *t, void *ctx)
{
    sv_title_draw_orig(t, ctx);
    GUARDED("save slots: title button", sv_title_draw(t, ctx));
}

/* ---- the panel ---------------------------------------------------------------------------------------------------- */

static void sv_set_status(const char *s) { strcpy_s(sv_status, sizeof sv_status, s ? s : ""); }

static void sv_open(void)
{
    sv_scan();
    sv_sel = sv_cur_slot();
    sv_confirm = SV_C_NONE;
    sv_set_status("");
    sv_panel = 1;
    elog("save slots: panel opened at the title (save loaded: slot %d)", sv_cur_slot());
}

static void sv_close(void)
{
    sv_panel = 0;
    sv_confirm = SV_C_NONE;
    sv_hold = 1;
}

static void sv_move(int d)
{
    int s = sv_sel + d;
    if (s < 0) s = 0;
    if (s >= SV_SLOTS) s = SV_SLOTS - 1;
    sv_sel = s;
}

static int sv_can_delete(int s) { return s > 0 && s < SV_SLOTS && s != sv_cur_slot() && sv_info_of(s).file; }

static void sv_ask_go(int kind, int s)      /* the title carries it out once the panel is shut and the keys are up */
{
    sv_go_slot = s;
    sv_go = kind;
    sv_close();
}

/* LOAD THIS SAVE / START NEW SAVE */
static void sv_choose(int s)
{
    SvInfo si;
    if (s < 0 || s >= SV_SLOTS) return;
    si = sv_info_of(s);
    if (si.file && si.bad) { sv_set_status("This save file cannot be read (see vgdd2_engine.log)."); return; }
    if (si.file) { sv_ask_go(SV_GO_LOAD, s); return; }
    sv_confirm_slot = s;
    sv_confirm = SV_C_NEW;
}

static void sv_confirm_yes(void)
{
    char lb[24], msg[200];
    int s = sv_confirm_slot;
    if (sv_confirm == SV_C_NEW) {
        sv_confirm = SV_C_NONE;
        sv_ask_go(SV_GO_NEW, s);
    } else if (sv_confirm == SV_C_DELETE) {
        sv_confirm = SV_C_NONE;
        sv_label(s, lb, sizeof lb);
        if (sv_delete(s)) sprintf_s(msg, sizeof msg, "%s deleted (its files are in Saved Games\\VGDD2\\SaveSlots\\deleted).", lb);
        else sprintf_s(msg, sizeof msg, "%s could not be deleted (see vgdd2_engine.log).", lb);
        sv_scan();
        sv_set_status(msg);
    }
}

static void sv_confirm_no(void) { sv_confirm = SV_C_NONE; }

static void sv_ask_delete(int s)
{
    if (!sv_can_delete(s)) {
        sv_set_status(s == 0 ? "The main save cannot be deleted here." :
                      s == sv_cur_slot() ? "This is the save the game loaded: load another one first." : "This slot is empty.");
        return;
    }
    sv_confirm_slot = s;
    sv_confirm = SV_C_DELETE;
}

/* drawing and input (1920 x 1080 reference) */
#define SV_X0 280.f
#define SV_X1 1640.f
#define SV_Y0 60.f
#define SV_Y1 1020.f
#define SV_ROW_Y 202.f
#define SV_ROW_P 62.f
enum { SV_HIT_OPEN = 0, SV_HIT_CLOSE, SV_HIT_PLAY, SV_HIT_DELETE, SV_HIT_YES, SV_HIT_NO, SV_HIT_ROW,
       SV_HITS = SV_HIT_ROW + SV_SLOTS };
static float sv_rect[SV_HITS][4];

static int sv_hit(float x, float y)
{
    int i;
    if (sv_panel && sv_confirm) {                   /* the question box is modal */
        for (i = SV_HIT_YES; i <= SV_HIT_NO; i++) if (rk_in(sv_rect[i], x, y)) return i;
        return -1;
    }
    for (i = 0; i < SV_HITS; i++) if (rk_in(sv_rect[i], x, y)) return i;
    return -1;
}

static void sv_button(int id, float x0, float y0, float x1, float y1, const char *label, float th, int enabled, int red,
                      float mx, float my)
{
    int hot;
    sv_rect[id][0] = x0; sv_rect[id][1] = y0; sv_rect[id][2] = x1; sv_rect[id][3] = y1;
    hot = enabled && rk_in(sv_rect[id], mx, my);
    if (!enabled) rk_box(x0, y0, x1, y1, DF_RGBA(40, 42, 50, 230), DF_RGBA(24, 25, 30, 230), 1.2f, DF_RGBA(80, 84, 96, 255));
    else if (red) rk_box(x0, y0, x1, y1, hot ? DF_RGBA(236, 56, 56, 250) : DF_RGBA(200, 30, 36, 245),
                         hot ? DF_RGBA(150, 20, 24, 250) : DF_RGBA(112, 12, 16, 245), hot ? 2.0f : 1.4f,
                         hot ? DF_RGBA(255, 220, 220, 255) : DF_RGBA(255, 90, 90, 255));
    else rk_box(x0, y0, x1, y1, hot ? DF_RGBA(70, 76, 92, 245) : DF_RGBA(46, 50, 62, 240),
                hot ? DF_RGBA(30, 33, 42, 245) : DF_RGBA(18, 20, 26, 240), hot ? 2.0f : 1.4f,
                hot ? DF_RGBA(235, 238, 245, 255) : DF_RGBA(130, 136, 152, 255));
    df_text((x0 + x1) / 2, (y0 + y1) / 2 - th / 2, th, label, enabled ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(120, 124, 136, 255), 2);
    if (!enabled) memset(sv_rect[id], 0, sizeof sv_rect[id]);
}

static void sv_play_time(uint32_t sec, char *out, size_t n)
{
    if (!sec) { out[0] = 0; return; }
    sprintf_s(out, n, "%uh %02um played", sec / 3600, sec / 60 % 60);
}

static void sv_draw_row(int s, const SvInfo *si, int cur, float mx, float my)
{
    char lb[24], buf[200], t[48], d[48];
    float y0 = SV_ROW_Y + s * SV_ROW_P, y1 = y0 + SV_ROW_P - 6, x0 = SV_X0 + 24, x1 = SV_X1 - 24;
    int on = s == sv_sel, hot, has = si->file;
    float *r = sv_rect[SV_HIT_ROW + s];
    r[0] = x0; r[1] = y0; r[2] = x1; r[3] = y1;
    hot = !sv_confirm && rk_in(r, mx, my);
    rk_box(x0, y0, x1, y1, on ? DF_RGBA(96, 18, 24, 240) : hot ? DF_RGBA(52, 56, 68, 240) : DF_RGBA(32, 35, 44, 235),
           on ? DF_RGBA(28, 6, 9, 240) : DF_RGBA(12, 13, 18, 235), on ? 2.0f : 1.2f,
           on ? DF_RGBA(255, 52, 52, 255) : hot ? DF_RGBA(214, 218, 228, 255) : DF_RGBA(72, 78, 94, 255));
    df_text(x0 + 20, y0 + 9, 36, sv_label(s, lb, sizeof lb), has ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(150, 154, 166, 255), 0);
    if (has) {
        df_text(x0 + 250, y0 + 2, 30, si->name[0] ? si->name : "(no name)", DF_RGBA(255, 255, 255, 255), 0);
        sv_play_time(si->used ? si->seconds : 0, t, sizeof t);
        if (si->used && si->date[0]) sprintf_s(d, sizeof d, "last saved %04u-%02u-%02u  %02u:%02u", si->date[0], si->date[1], si->date[2],
                                                si->date[3], si->date[4]);
        else d[0] = 0;
        if (si->cards >= 0) sprintf_s(buf, sizeof buf, "%s%s%s%s%d different card%s", t, t[0] ? "     " : "", d, d[0] ? "     " : "",
                                      si->cards, si->cards == 1 ? "" : "s");
        else sprintf_s(buf, sizeof buf, "%s%s%s", t, t[0] ? "     " : "", d);
        df_text(x0 + 250, y0 + 31, 22, buf, DF_RGBA(176, 182, 198, 255), 0);
    } else
        df_text(x0 + 250, y0 + 13, 28, "Empty: start a new save here", DF_RGBA(130, 136, 150, 255), 0);
    if (s == cur) df_text(x1 - 20, y0 + 16, 26, "LAST PLAYED", DF_RGBA(120, 220, 140, 255), 1);
}

static void sv_draw_confirm(float mx, float my)
{
    char lb[24], buf[200];
    float x0 = 520, x1 = 1400, y0 = 360, y1 = 720;
    df_rect(SV_X0, SV_Y0, SV_X1, SV_Y1, DF_RGBA(0, 0, 0, 120), DF_RGBA(0, 0, 0, 120));
    rk_box(x0, y0, x1, y1, DF_RGBA(34, 38, 52, 252), DF_RGBA(14, 16, 22, 252), 2.0f, DF_RGBA(200, 206, 222, 255));
    sv_label(sv_confirm_slot, lb, sizeof lb);
    if (sv_confirm == SV_C_NEW) {
        sprintf_s(buf, sizeof buf, "Start a new game in %s?", lb);
        df_text((x0 + x1) / 2, y0 + 30, 38, buf, DF_RGBA(255, 255, 255, 255), 2);
        df_text((x0 + x1) / 2, y0 + 100, 26, "A new game with no cards at all (no fan-mod cards, no DLC cards):", DF_RGBA(255, 214, 90, 255), 2);
        df_text((x0 + x1) / 2, y0 + 132, 26, "pull them from packs. Your other saves stay as they are.", DF_RGBA(255, 214, 90, 255), 2);
        sv_button(SV_HIT_YES, x0 + 120, y1 - 100, x0 + 420, y1 - 36, "START", 32, 1, 1, mx, my);
        sv_button(SV_HIT_NO, x1 - 420, y1 - 100, x1 - 120, y1 - 36, "CANCEL", 32, 1, 0, mx, my);
    } else {
        sprintf_s(buf, sizeof buf, "Delete %s?", lb);
        df_text((x0 + x1) / 2, y0 + 30, 38, buf, DF_RGBA(255, 255, 255, 255), 2);
        df_text((x0 + x1) / 2, y0 + 100, 26, "Its save files, deck library and Sneak Preview pools move to", DF_RGBA(200, 204, 214, 255), 2);
        df_text((x0 + x1) / 2, y0 + 132, 26, "Saved Games\\VGDD2\\SaveSlots\\deleted (you can put them back).", DF_RGBA(200, 204, 214, 255), 2);
        sv_button(SV_HIT_YES, x0 + 120, y1 - 100, x0 + 420, y1 - 36, "DELETE", 32, 1, 1, mx, my);
        sv_button(SV_HIT_NO, x1 - 420, y1 - 100, x1 - 120, y1 - 36, "CANCEL", 32, 1, 0, mx, my);
    }
}

static void sv_draw_panel(float mx, float my)
{
    SvInfo info[SV_SLOTS];
    int s, cur = sv_cur_slot();
    const char *play;
    AcquireSRWLockShared(&sv_lock);
    memcpy(info, sv_info, sizeof info);
    ReleaseSRWLockShared(&sv_lock);
    df_rect(0, 0, 1920, 1080, DF_RGBA(0, 0, 0, 170), DF_RGBA(0, 0, 0, 170));
    rk_box(SV_X0, SV_Y0, SV_X1, SV_Y1, DF_RGBA(26, 30, 42, 248), DF_RGBA(10, 12, 18, 248), 2.0f, DF_RGBA(150, 156, 172, 255));
    df_rect(SV_X0 + 2, SV_Y0 + 2, SV_X1 - 2, SV_Y0 + 78, DF_RGBA(150, 24, 30, 235), DF_RGBA(70, 8, 12, 235));
    df_text(SV_X0 + 32, SV_Y0 + 12, 50, "SAVE SLOTS", DF_RGBA(255, 255, 255, 255), 0);
    df_text(SV_X1 - 32, SV_Y0 + 24, 30, "Choose the save to play", DF_RGBA(235, 210, 210, 255), 1);
    df_text(SV_X0 + 32, SV_Y0 + 84, 24, "Every save has its own cards, decks, story and options. A new save starts from nothing:",
            DF_RGBA(190, 196, 210, 255), 0);
    df_text(SV_X0 + 32, SV_Y0 + 108, 24, "no fan-mod cards and no DLC cards (pull them from packs). DLC sleeves and playmats still come.",
            DF_RGBA(190, 196, 210, 255), 0);
    for (s = 0; s < SV_SLOTS; s++) sv_draw_row(s, &info[s], cur, mx, my);
    play = info[sv_sel].file ? "LOAD THIS SAVE" : "START NEW SAVE";
    if (sv_status[0]) df_text(SV_X0 + 32, SV_Y1 - 122, 26, sv_status, DF_RGBA(255, 214, 90, 255), 0);
    df_text(SV_X0 + 32, SV_Y1 - 70, 24, "Up/Down: choose   Enter: load / start   Del: delete   Esc: close", DF_RGBA(140, 146, 162, 255), 0);
    sv_button(SV_HIT_PLAY, SV_X1 - 770, SV_Y1 - 88, SV_X1 - 420, SV_Y1 - 28, play, 32,
              !sv_confirm && !(info[sv_sel].file && info[sv_sel].bad), 1, mx, my);
    sv_button(SV_HIT_DELETE, SV_X1 - 400, SV_Y1 - 88, SV_X1 - 220, SV_Y1 - 28, "DELETE", 32, sv_can_delete(sv_sel) && !sv_confirm, 0, mx, my);
    sv_button(SV_HIT_CLOSE, SV_X1 - 200, SV_Y1 - 88, SV_X1 - 32, SV_Y1 - 28, "CLOSE", 34, !sv_confirm, 0, mx, my);
    if (sv_confirm) sv_draw_confirm(mx, my);
}

static void sv_ui(void)
{
    float mx = -1000, my = -1000;
    memset(sv_rect, 0, sizeof sv_rect);
    if (!sv_mouse(&mx, &my)) mx = my = -1000;
    if (sv_panel) { sv_draw_panel(mx, my); return; }
    if (sv_title && sv_title == sv_t_built) return;                     /* the SAVE SLOTS row is the way in */
    if (GetTickCount64() - sv_btn_tick < 250) memcpy(sv_rect[SV_HIT_OPEN], sv_btn, sizeof sv_btn);   /* the game drew it */
    else sv_button(SV_HIT_OPEN, sv_bx, sv_by, sv_bx + 270, sv_by + 60, "SAVE SLOTS  (F5)", 32, 1, 0, mx, my);
}

static void sv_click(int hit)
{
    if (hit == SV_HIT_OPEN) { if (!sv_panel) sv_open(); }
    else if (hit == SV_HIT_CLOSE) sv_close();
    else if (hit == SV_HIT_PLAY) sv_choose(sv_sel);
    else if (hit == SV_HIT_DELETE) sv_ask_delete(sv_sel);
    else if (hit == SV_HIT_YES) sv_confirm_yes();
    else if (hit == SV_HIT_NO) sv_confirm_no();
    else if (hit >= SV_HIT_ROW && hit < SV_HIT_ROW + SV_SLOTS) {
        int s = hit - SV_HIT_ROW;
        if (s == sv_sel) sv_choose(s); else sv_sel = s;
    }
}

static int sv_on_message(UINT msg, WPARAM wp, LPARAM lp)     /* 1 = swallow */
{
    float x, y;
    int hit, sw;
    if (sv_panel && !sv_visible()) { sv_panel = 0; sv_confirm = SV_C_NONE; }   /* the title went away */
    if (!sv_visible() || sv_go != SV_GO_NONE) { sv_press = -1; return 0; }
    switch (msg) {
    case WM_INPUT: {
        RAWINPUT ri;
        UINT sz = sizeof ri;
        USHORT f;
        if (GetRawInputData((HRAWINPUT)lp, RID_INPUT, &ri, &sz, sizeof(RAWINPUTHEADER)) == (UINT)-1) return 0;
        if (ri.header.dwType != RIM_TYPEMOUSE) return 0;
        f = ri.data.mouse.usButtonFlags;
        if (sv_panel && (f & RI_MOUSE_WHEEL)) { if (!sv_confirm) sv_move((short)ri.data.mouse.usButtonData > 0 ? -1 : 1); return 1; }
        if (!(f & (RI_MOUSE_LEFT_BUTTON_DOWN | RI_MOUSE_LEFT_BUTTON_UP)))
            return sv_panel && (f & (RI_MOUSE_RIGHT_BUTTON_DOWN | RI_MOUSE_RIGHT_BUTTON_UP | RI_MOUSE_MIDDLE_BUTTON_DOWN | RI_MOUSE_MIDDLE_BUTTON_UP));
        hit = sv_mouse(&x, &y) ? sv_hit(x, y) : -1;
        if (f & RI_MOUSE_LEFT_BUTTON_DOWN) { sv_press = hit; return sv_panel || hit >= 0; }
        sw = sv_panel || sv_press >= 0;
        if (sv_press >= 0 && hit == sv_press) sv_click(hit);
        sv_press = -1;
        return sw;
    }
    case WM_LBUTTONDOWN: case WM_LBUTTONUP: case WM_LBUTTONDBLCLK:
    case WM_RBUTTONDOWN: case WM_RBUTTONUP: case WM_MOUSEWHEEL:
        return sv_panel || (msg != WM_MOUSEWHEEL && sv_mouse(&x, &y) && sv_hit(x, y) >= 0);
    case WM_KEYDOWN:
        if (GetForegroundWindow() != df_hwnd) return 0;
        if (wp == VK_F5) {
            if (!(lp & (1 << 30))) { if (sv_panel) sv_close(); else sv_open(); }
            return 1;
        }
        if (!sv_panel) return 0;
        if (sv_confirm) {
            if (lp & (1 << 30)) return 1;
            if (wp == VK_RETURN || wp == VK_SPACE || wp == 'Z') sv_confirm_yes();
            else if (wp == VK_ESCAPE || wp == VK_BACK || wp == 'X') sv_confirm_no();
            return 1;
        }
        switch (wp) {
        case VK_UP: sv_move(-1); break;
        case VK_DOWN: sv_move(1); break;
        case VK_RETURN: case VK_SPACE: case 'Z': if (!(lp & (1 << 30))) sv_choose(sv_sel); break;
        case VK_DELETE: if (!(lp & (1 << 30))) sv_ask_delete(sv_sel); break;
        case VK_ESCAPE: case VK_BACK: case 'X': sv_close(); break;
        }
        return 1;
    case WM_KEYUP: case WM_CHAR:
        return sv_panel;
    }
    return 0;
}

/* chained in front of the overlays before it (deckfilter.c has one extension slot) */
static int (*sv_prev_visible)(void);
static void (*sv_prev_ui)(void);
static int (*sv_prev_message)(UINT msg, WPARAM wp, LPARAM lp);
static int sv_ext_visible(void) { return sv_visible() || (sv_prev_visible && sv_prev_visible()); }
static void sv_ext_ui(void)
{
    if (sv_prev_ui && sv_prev_visible && sv_prev_visible()) sv_prev_ui();
    if (sv_visible()) GUARDED("save slots overlay", sv_tune_poll(); sv_ui());
}
static int sv_ext_message(UINT msg, WPARAM wp, LPARAM lp)
{
    int r = 0;
    GUARDED("save slots input", r = sv_on_message(msg, wp, lp));
    if (r) return 1;
    return sv_prev_message ? sv_prev_message(msg, wp, lp) : 0;
}

/* ---- install ------------------------------------------------------------------------------------------------------ */

static int sv_redirect(uint64_t site, void *to)
{
    uint8_t *stub = rm_near_stub(to), call[5] = {0xE8};
    if (!stub) return 0;
    *(int32_t *)(call + 1) = (int32_t)(stub - (RVA(site) + 5));
    return rm_write(RVA(site), call, sizeof call);
}

static int sv_slot_swap(uint64_t va, void *fn, void **orig, uint64_t expect)
{
    void **slot = (void **)RVA(va);
    DWORD old;
    if (*slot != (void *)RVA(expect) || !VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) return 0;
    *orig = *slot;
    *slot = fn;
    VirtualProtect(slot, sizeof *slot, old, &old);
    return 1;
}

static void install_save_slots(void)
{
    /* push rbx (REX) ; push rbp ; push rsi ; sub rsp, 0x70 ; mov esi, 1 ; mov rbp, rcx */
    static const uint8_t step_b[] = {0x40, 0x53, 0x55, 0x56, 0x48, 0x83, 0xEC, 0x70, 0xBE, 0x01, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xE9};
    /* mov [rsp+8], rbx ; mov [rsp+0x10], rbp ; mov [rsp+0x18], rsi */
    static const uint8_t list_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    /* mov [rsp+0x10], rdx ; mov [rsp+8], rcx ; push rbp ; push rbx ; push rsi ; push rdi */
    static const uint8_t obt_b[] = {0x48, 0x89, 0x54, 0x24, 0x10, 0x48, 0x89, 0x4C, 0x24, 0x08, 0x55, 0x53, 0x56, 0x57};
    /* start-up state 3: call sys_get ; movsx ecx, word [rax+0x58C] ; call set_slot ; call sys_get ; movsx ... ;
       call record ; cmp word [rax], bx */
    static const uint8_t boot_b[] = {0xE8, 0x20, 0xE8, 0xFF, 0xFF, 0x0F, 0xBF, 0x88, 0x8C, 0x05, 0x00, 0x00, 0xE8, 0x04, 0xE8, 0xFF,
                                     0xFF, 0xE8, 0x0F, 0xE8, 0xFF, 0xFF, 0x0F, 0xBF, 0x88, 0x8C, 0x05, 0x00, 0x00, 0xE8, 0x13, 0xE8,
                                     0xFF, 0xFF, 0x66, 0x39, 0x18};
    /* set_slot: mov [0x140C93144], ecx ; ret / get: mov eax, [0x140C93144] ; ret / sys_get: lea rax, [0x140C92BB0] ; ret */
    static const uint8_t set_b[] = {0x89, 0x0D, 0x8E, 0x1E, 0x9C, 0x00, 0xC3};
    static const uint8_t get_b[] = {0x8B, 0x05, 0xCE, 0x1F, 0x9C, 0x00, 0xC3};
    static const uint8_t sys_b[] = {0x48, 0x8D, 0x05, 0xE9, 0x18, 0x9C, 0x00, 0xC3};
    /* title state 7 sub 0: xor ecx, ecx ; call new_game_reset ; mov edx, -1 ; mov ecx, 1 ; call save_request */
    static const uint8_t reset_b[] = {0x33, 0xC9, 0xE8, 0xDE, 0x49, 0x07, 0x00, 0xBA, 0xFF, 0xFF, 0xFF, 0xFF, 0xB9, 0x01, 0x00, 0x00,
                                      0x00, 0xE8, 0x3F, 0xF2, 0x02, 0x00};
    /* new_game_reset: mov [rsp+8], rbx ; push rdi ; sub rsp, 0x50 ; movaps xmm0, [g_options] */
    static const uint8_t reset_fn_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x50, 0x0F, 0x28, 0x05};
    /* the title's decided step: SE 0x1000037 ; rows 0xF / 0x10 / 0xE ; and its state 6 cursor read */
    static const uint8_t decide_b[] = {0x33, 0xD2, 0xB9, 0x37, 0x00, 0x00, 0x01, 0xE8};
    static const uint8_t cursor_b[] = {0x40, 0x38, 0xAE, 0xB8, 0x06, 0x00, 0x00};   /* cmp [rsi+0x6B8], bpl */
    uint8_t *stub, call[5] = {0xE8};
    if (memcmp(RVA(0x1402D2A9B), boot_b, sizeof boot_b) || memcmp(RVA(SV_SET_SLOT), set_b, sizeof set_b) ||
        memcmp(RVA(0x1402D1170), get_b, sizeof get_b) || memcmp(RVA(0x1402D12C0), sys_b, sizeof sys_b)) {
        elog("save slots: unexpected start-up code, NOT installed (every start loads the game's own slot)");
    } else if ((stub = rm_near_stub((void *)sv_boot_slot)) != NULL) {
        *(int32_t *)(call + 1) = (int32_t)(stub - (RVA(SV_BOOT_CALL) + 5));
        sv_boot_hooked = rm_write(RVA(SV_BOOT_CALL), call, sizeof call);
    }
    if (!memcmp(RVA(SV_RESET_CALL - 2), reset_b, sizeof reset_b) && !memcmp(RVA(SV_RESET), reset_fn_b, sizeof reset_fn_b))
        sv_reset_hooked = sv_redirect(SV_RESET_CALL, (void *)sv_newgame_reset);
    else elog("save slots: unexpected title NEW GAME code: NEW GAME may reset slot 0");
    sv_dlc_step_orig = (SvFn4)hook("save slots: DLC window step", RVA(SV_DLC_STEP), step_b, sizeof step_b, (void *)sv_dlc_step_hook);
    sv_dlc_list_orig = sv_dlc_step_orig ? (SvFn4)hook("save slots: DLC card list", RVA(SV_DLC_LIST), list_b, sizeof list_b, (void *)sv_dlc_list_hook) : NULL;
    sv_obtained_orig = sv_dlc_list_orig ? (SvFn4)hook("save slots: obtained cards", RVA(SV_OBTAINED), obt_b, sizeof obt_b, (void *)sv_obtained_hook) : NULL;
    sv_dlc_hooked = sv_obtained_orig != NULL;
    dq_install();                                   /* v10.6.136: no "DLC purchased" popups */
    /* v10.6.135 state 6 item read: movsxd rcx, edx ; mov edx, [rsi+rcx*4+0x10C] ; test edx, edx ; je +0x43 (always resumed);
       its targets: mov dword [r14], 7 (item 0 / 1) ; mov rcx, [g_framework] (item 2) */
    static const uint8_t item_b[] = {0x48, 0x63, 0xCA, 0x8B, 0x94, 0x8E, 0x0C, 0x01, 0x00, 0x00, 0x85, 0xD2, 0x74, 0x43};
    static const uint8_t go7_b[] = {0x41, 0xC7, 0x06, 0x07, 0x00, 0x00, 0x00};
    static const uint8_t goq_b[] = {0x48, 0x8B, 0x0D};
    int item_ok = !memcmp(RVA(SV_T_GO_ON), go7_b, sizeof go7_b) && !memcmp(RVA(SV_T_GO_LOAD), go7_b, sizeof go7_b) &&
                  !memcmp(RVA(SV_T_GO_QUIT), goq_b, sizeof goq_b) && mr_call_to(SV_T_GO_QUIT + 7, 0x140509C20);
    if (sv_boot_hooked && sv_reset_hooked && item_ok && !memcmp(RVA(0x14025D3A3), decide_b, sizeof decide_b) &&
        !memcmp(RVA(0x14025C43F), cursor_b, sizeof cursor_b) &&
        mid_hook("save slots: title state 6 item", RVA(SV_T_ITEM_READ), item_b, sizeof item_b, sv_t_item_cb) &&
        sv_slot_swap(SV_T_VT_UPDATE, (void *)sv_title_update_hook, (void **)&sv_title_update_orig, SV_T_UPDATE)) {
        if (sv_slot_swap(SV_T_VT_DRAW, (void *)sv_title_draw_hook, (void **)&sv_title_draw_orig, SV_T_DRAW)) sv_title_hooked = 1;
        else elog("save slots: title draw slot not the expected one: no game-drawn button");
    }
    if (sv_title_hooked) {                          /* v10.6.134: the SAVE SLOTS row */
        /* vf16: lea rcx, [rbp-0x39] ; movdqa [rbp-0x39], xmm0 ; xorps xmm0, xmm0 ; movdqa [rbp+7], xmm0 */
        static const uint8_t listn_b[] = {0x48, 0x8D, 0x4D, 0xC7, 0x66, 0x0F, 0x7F, 0x45, 0xC7, 0x0F, 0x57, 0xC0, 0x66, 0x0F, 0x7F,
                                          0x45, 0x07};
        /* rows draw: mov rax, rsp ; mov [rax+0x18], r8 ; push rbp ; push rdi ; push r12 ; push r14 ; lea rbp, [rax-0x5F] */
        static const uint8_t rows_b[] = {0x48, 0x8B, 0xC4, 0x4C, 0x89, 0x40, 0x18, 0x55, 0x57, 0x41, 0x54, 0x41, 0x56, 0x48, 0x8D,
                                         0x68, 0xA1};
        /* decided?: test eax, eax ; je 0x14025D580 ; xor edx, edx ; mov ecx, 0x1000037 (always resumed: the je is never run) */
        static const uint8_t dec_b[] = {0x85, 0xC0, 0x0F, 0x84, 0xDD, 0x01, 0x00, 0x00, 0x33, 0xD2, 0xB9, 0x37, 0x00, 0x00, 0x01};
        /* the rows draw's own calls / data this file copies */
        static const uint8_t lab_b[] = {45, 0, 0, 0, 46, 0, 0, 0, 48, 0, 0, 0};
        if (!memcmp(RVA(SV_T_LABELS), lab_b, sizeof lab_b) && mr_call_to(0x14025C8D3, 0x1402BD3E0) &&
            mr_call_to(0x14025C915, 0x1402BD760) && mr_call_to(0x14025C9E0, 0x1402C60C0) && mr_call_to(0x14025C9AA, 0x1403B7630) &&
            mr_call_to(0x14025C7CE, 0x1403B82A0) && mr_call_to(0x14025BC49, 0x14028E840) && mr_call_to(0x14025C3F8, 0x1402888B0) &&
            mr_call_to(0x14025C3FD, 0x1402887F0) && mr_call_to(0x14025C411, 0x140076DF0) && mr_call_to(0x14025C4AF, 0x140509C20) &&
            mid_hook("save slots: title row list", RVA(SV_T_LISTN), listn_b, sizeof listn_b, sv_t_listn_cb)) {
            sv_rows_orig = (SvRowsFn)hook("save slots: title rows draw", RVA(SV_T_ROWS_DRAW), rows_b, sizeof rows_b, (void *)sv_rows_hook);
            if (sv_rows_orig && mid_hook("save slots: title decide", RVA(SV_T_DECIDE), dec_b, sizeof dec_b, sv_t_decide_cb))
                sv_row_hooked = 1;
        }
        if (!sv_row_hooked) elog("save slots: title row hooks missing: no SAVE SLOTS row (the corner button instead)");
    }
    if (sv_title_update_orig && df_hooked && rp_overlay) {
        sv_prev_visible = df_ext_visible; sv_prev_ui = df_ext_ui; sv_prev_message = df_ext_message;
        df_ext_visible = sv_ext_visible; df_ext_ui = sv_ext_ui; df_ext_message = sv_ext_message;
        sv_overlay = 1;
    }
    elog("save slots: start-up %s, title NEW GAME %s, DLC cards %s, SAVE SLOTS %s", sv_boot_hooked ? "hooked" : "NOT hooked",
         sv_reset_hooked ? "into the slot in play" : "NOT fixed", sv_dlc_hooked ? "held back in new saves" : "NOT held back (hook missing)",
         sv_overlay ? (sv_title_hooked ? "on the title screen (game-drawn button, F5)" : "on the title screen (overlay button, F5)") : "off");
}

/* ---- preview (development): the panel over a 1920 x 1080 BMP, through ReplayPreview --------------------------------
 * which 20 = the overlay stand-in button, 21 = the panel, 22 = the new-save question, 23 = the delete question */
static int sv_preview_visible(void) { return 1; }

__declspec(noinline) int SaveSlotsPreview(const char *bg_bmp, const char *out_bmp, int which, int mouse_x, int mouse_y, HMODULE game)
{
    static const char *const names[] = {"Iyako", "Kai", "\xE3\x82\x88\xE3\x81\xA4\xE3\x81\xB0"};
    int r, s, ov = sv_overlay, started = sv_started;
    AcquireSRWLockExclusive(&sv_lock);
    memset(sv_info, 0, sizeof sv_info);
    for (s = 0; s < 3; s++) {
        sv_info[s].file = sv_info[s].used = 1;
        sv_info[s].seconds = s == 0 ? 250450u : 5400u * s;
        sv_info[s].date[0] = 2026; sv_info[s].date[1] = 11; sv_info[s].date[2] = (uint16_t)(15 - s);
        sv_info[s].date[3] = 19; sv_info[s].date[4] = 39;
        sv_info[s].cards = s == 0 ? 7614 : 40 * s;
        strcpy_s(sv_info[s].name, sizeof sv_info[s].name, names[s]);
    }
    ReleaseSRWLockExclusive(&sv_lock);
    sv_overlay = 1;
    sv_started = 0;
    sv_panel = which != 20;
    sv_sel = which == 23 ? 2 : which == 22 ? 3 : 1;
    sv_confirm = which == 22 ? SV_C_NEW : which == 23 ? SV_C_DELETE : SV_C_NONE;
    sv_confirm_slot = sv_sel;
    sv_set_status("");
    sv_btn_tick = 0;
    sv_fake_mouse = 1; sv_fake_mx = (float)mouse_x; sv_fake_my = (float)mouse_y;
    rp_preview_ext_visible = sv_preview_visible;
    rp_preview_ext_ui = sv_ui;
    r = ReplayPreview(bg_bmp, out_bmp, 10, mouse_x, mouse_y, game);
    sv_fake_mouse = 0; sv_panel = 0; sv_confirm = SV_C_NONE; sv_overlay = ov; sv_started = started;
    return r;
}

/* ---- self test ------------------------------------------------------------------------------------------------------ */

static void sv_test_rmtree(const char *dir)
{
    char pat[MAX_PATH], p[MAX_PATH];
    WIN32_FIND_DATAA fd;
    HANDLE h;
    sprintf_s(pat, MAX_PATH, "%s*", dir);
    h = FindFirstFileA(pat, &fd);
    if (h != INVALID_HANDLE_VALUE) {
        do {
            if (!strcmp(fd.cFileName, ".") || !strcmp(fd.cFileName, "..")) continue;
            if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) {
                sprintf_s(p, MAX_PATH, "%s%s\\", dir, fd.cFileName);
                sv_test_rmtree(p);
            } else {
                sprintf_s(p, MAX_PATH, "%s%s", dir, fd.cFileName);
                DeleteFileA(p);
            }
        } while (FindNextFileA(h, &fd));
        FindClose(h);
    }
    RemoveDirectoryA(dir);
}

/* a save file as the game writes it (savedata.py): name, `cards` collection records, options = 0x40 + i */
static int sv_test_write_save(int slot, const wchar_t *name, int cards)
{
    char path[MAX_PATH];
    uint8_t *f = (uint8_t *)calloc(1, 16 + SV_BODY), *d;
    FILE *o = NULL;
    int i, ok;
    if (!f || !sv_save_path(path, slot, 0)) { free(f); return 0; }
    d = f + 16;
    *(uint32_t *)d = SV_BODY;
    *(uint32_t *)(d + SV_BODY - 4) = SV_TRAILER;
    memcpy(d + SV_NAME, name, wcslen(name) * sizeof(wchar_t));
    for (i = 0; i < cards; i++) { *(uint32_t *)(d + SV_COLL + 8 * i) = 1000u + (uint32_t)i; d[SV_COLL + 8 * i + 4] = 4; }
    for (i = 0; i < SV_OPT_SIZE; i++) d[SV_OPT + i] = (uint8_t)(0x40 + i);
    *(uint32_t *)(d + 4) = sv_hash31(d + 8, SV_BODY - 8);
    memcpy(f, "LCSL", 4);
    *(uint32_t *)(f + 8) = SV_BODY;
    ok = fopen_s(&o, path, "wb") == 0 && o && fwrite(f, 1, 16 + SV_BODY, o) == 16 + SV_BODY;
    if (o) fclose(o);
    free(f);
    return ok;
}

static void self_test_save_slots(void)
{
    static uint8_t sys_keep[SV_SYS_SIZE], opt_keep[SV_OPT_SIZE];
    char tmp[MAX_PATH], path[MAX_PATH], sub[16], dir[MAX_PATH];
    int cur_keep, started_keep = sv_started, new_keep = sv_started_new, r;
    int32_t out[4] = {7, 1, 2, 3};
    uint8_t *t;
    elog("save slots self test");
    CHECK(sv_boot_hooked && RVA(SV_BOOT_CALL)[0] == 0xE8, "save slots: the start-up's set_slot call goes to the engine");
    {
        uint8_t *s = RVA(SV_BOOT_CALL) + 5 + *(int32_t *)(RVA(SV_BOOT_CALL) + 1);
        CHECK(sv_boot_hooked && s[0] == 0xFF && s[1] == 0x25 && *(void **)(s + 6) == (void *)sv_boot_slot,
              "save slots: through a near stub to sv_boot_slot");
        s = RVA(SV_RESET_CALL) + 5 + *(int32_t *)(RVA(SV_RESET_CALL) + 1);
        CHECK(sv_reset_hooked && s[0] == 0xFF && s[1] == 0x25 && *(void **)(s + 6) == (void *)sv_newgame_reset,
              "save slots: the title's NEW GAME reset goes to sv_newgame_reset (the slot in play, not 0)");
    }
    CHECK(sv_dlc_hooked, "save slots: DLC window step, card list and obtained cards detoured");
    CHECK(sv_title_hooked && *(void **)RVA(SV_T_VT_UPDATE) == (void *)sv_title_update_hook &&
          *(void **)RVA(SV_T_VT_DRAW) == (void *)sv_title_draw_hook && sv_title_update_orig == (SvTitleFn)RVA(SV_T_UPDATE) &&
          sv_title_draw_orig == (SvTitleDrawFn)RVA(SV_T_DRAW), "save slots: TitleMgr update / draw wrapped, the game's kept");
    CHECK(sv_parse_choice("slot=3") == 3 && sv_parse_choice("# x\r\n  SLOT = 10\r\n") == 10 && sv_parse_choice("slot=11") == -1 &&
          sv_parse_choice("") == -1 && sv_parse_choice("myslot=2\nslot=x\n") == -1 && sv_parse_choice("a=1\nslot=0") == 0,
          "save slots: SaveSlot.txt read (slot=N, 0-10)");
    sv_subdir_of(0, sub, sizeof sub);
    r = sub[0] == 0;
    sv_subdir_of(3, sub, sizeof sub);
    r = r && !strcmp(sub, "slot03\\");
    sv_subdir_of(10, sub, sizeof sub);
    CHECK(r && !strcmp(sub, "slot10\\") && sv_started < 0 && sv_subdir()[0] == 0 && !sv_dirs_final(),
          "save slots: per-save subfolders slotNN\\, none before the start-up picked a slot");

    /* scratch Saved Games\VGDD2 */
    if (!GetTempPathA(MAX_PATH, tmp)) tmp[0] = 0;
    sprintf_s(g_sv_test_root, MAX_PATH, "%svgdd2_sv_test_%lu\\", tmp, GetCurrentProcessId());
    sv_test_rmtree(g_sv_test_root);
    CreateDirectoryA(g_sv_test_root, NULL);
    sprintf_s(dir, MAX_PATH, "%sSAVELOAD", g_sv_test_root);
    CreateDirectoryA(dir, NULL);
    memcpy(sys_keep, RVA(SV_SYS), SV_SYS_SIZE);
    memcpy(opt_keep, RVA(SV_BUF) + SV_OPT, SV_OPT_SIZE);
    cur_keep = *(int32_t *)RVA(SV_CUR);

    CHECK(sv_read_choice() == -1 && sv_write_choice(4) && sv_read_choice() == 4, "save slots: SaveSlot.txt written and read back");
    CHECK(sv_test_write_save(0, L"Kai", 3), "save slots: test main save written");
    {
        uint8_t *b;
        SvInfo si;
        FILE *f = NULL;
        sv_save_path(path, 0, 0);
        b = sv_read_body(path);
        memset(&si, 0, sizeof si);
        if (b) sv_body_info(b, &si);
        CHECK(b && !strcmp(si.name, "Kai") && si.cards == 3, "save slots: a save file read (checksums, name, cards)");
        free(b);
        if (fopen_s(&f, path, "r+b") == 0 && f) { fseek(f, 16 + 0x5000, SEEK_SET); fputc(0x77, f); fclose(f); }
        b = sv_read_body(path);
        CHECK(!b, "save slots: a damaged save file is refused");
        free(b);
        sv_scan();
        CHECK(sv_info_of(0).file && sv_info_of(0).bad && !sv_info_of(1).file, "save slots: the panel marks it unreadable");
        sv_test_write_save(0, L"Kai", 3);
    }
    /* start-up: SaveSlot.txt 4, no SV_004 -> a new game with the main save's options */
    memset(RVA(SV_SYS), 0, SV_SYS_SIZE);
    *(uint16_t *)(RVA(SV_SYS) + SV_REC(0)) = 1;
    *(uint16_t *)(RVA(SV_SYS) + SV_REC(4)) = 1;     /* a record without a file (deleted) */
    memset(RVA(SV_BUF) + SV_OPT, 0, SV_OPT_SIZE);
    r = sv_boot_pick(0);
    CHECK(r == 4 && sv_started == 4 && sv_started_new && *(uint16_t *)(RVA(SV_SYS) + SV_SYS_NEXT) == 4 &&
          *(uint16_t *)(RVA(SV_SYS) + SV_REC(4)) == 0, "save slots: start-up takes SaveSlot.txt; no file = a new game (record cleared)");
    CHECK(RVA(SV_BUF)[SV_OPT] == 0x40 && RVA(SV_BUF)[SV_OPT + SV_OPT_SIZE - 1] == 0x40 + SV_OPT_SIZE - 1,
          "save slots: the new save got the main save's 32 option bytes");
    CHECK(sv_dirs_final() && !strcmp(sv_subdir(), "slot04\\"), "save slots: this run's files go to slot04\\");
    sv_test_write_save(4, L"New", 0);
    r = sv_boot_pick(0);
    CHECK(r == 4 && !sv_started_new && *(uint16_t *)(RVA(SV_SYS) + SV_REC(4)) == 1, "save slots: a file without a record loads");
    sv_write_choice(0);
    r = sv_boot_pick(7);
    CHECK(r == 0 && sv_started == 0 && !sv_started_new && sv_subdir()[0] == 0, "save slots: slot 0 = the main save, shared folders");
    {
        char root[MAX_PATH];
        sv_root(root);
        sprintf_s(path, MAX_PATH, "%s%s", root, SV_CHOICE_FILE);
        DeleteFileA(path);
    }
    r = sv_boot_pick(2);
    CHECK(r == 2, "save slots: no SaveSlot.txt = the game's own choice");
    r = sv_boot_pick(40);
    CHECK(r == 0, "save slots: a slot out of range = the main save");

    /* NEW GAME reset slot */
    *(int32_t *)RVA(SV_CUR) = 5;
    CHECK(sv_reset_slot() == 5, "save slots: NEW GAME resets the slot in play");
    *(int32_t *)RVA(SV_CUR) = 77;
    CHECK(sv_reset_slot() == 0, "save slots: ... or slot 0 when the slot in play is out of range");

    /* DLC cards */
    *(int32_t *)RVA(SV_CUR) = 3;
    sv_dlc_depth = 0;
    CHECK(!sv_dlc_blocked(), "save slots: outside the DLC window nothing is held back (shop packs, rewards)");
    sv_dlc_depth = 1;
    CHECK(sv_dlc_blocked() && sv_obtained_hook(out, out + 2, NULL, NULL) == 0 && out[0] == 0,
          "save slots: in a new save the DLC window's obtained cards list is empty");
    *(int32_t *)RVA(SV_CUR) = 0;
    CHECK(!sv_dlc_blocked(), "save slots: the main save gets its DLC cards");
    sv_dlc_depth = 0;

    /* v10.6.136: DLC popups */
    CHECK(dq_hooked && *(void **)RVA(DQ_VT_UPDATE) == (void *)dq_update_hook && dq_update_orig == (DqUpdateFn)RVA(DQ_UPDATE) &&
          dq_step == (DqStepFn)RVA(SV_DLC_STEP) && dq_msg_open == (DqMsgFn)RVA(DQ_MSGBOX),
          "DLC popups: the DLC window's update goes to the engine, the step still through the save slots detour");
    {
        size_t i;
        int all = 1;
        for (i = 0; i < sizeof dq_msg_sites / sizeof *dq_msg_sites; i++) {
            uint8_t *c = RVA(dq_msg_sites[i]), *s = c + 5 + *(int32_t *)(c + 1);
            all &= c[0] == 0xE8 && s[0] == 0xFF && s[1] == 0x25 && *(void **)(s + 6) == (void *)dq_msgbox;
        }
        CHECK(all, "DLC popups: the step's 4 message box opens go through dq_msgbox");
    }
    {
        DqUpdateFn uo = dq_update_orig;
        DqMsgFn mo = dq_msg_open;
        DqStepFn so = dq_step;
        int given = dq_given;
        dq_update_orig = dq_t_update; dq_msg_open = dq_t_msg; dq_step = dq_t_step;
        dq_t_steps = dq_t_msgs = dq_t_orig = 0;
        memset(dq_t_win, 0, sizeof dq_t_win);
        dq_t_win[0x11C] = 1;                        /* as made by 0x140035F60: change to state 0 pending */
        dq_update_hook(dq_t_win);
        CHECK(dq_t_steps == 4 && dq_t_msgs == 0 && dq_t_orig == 0 && *(int32_t *)(dq_t_win + 0x114) == 4 && dq_t_win[0x11C] == 1 &&
              dq_silent == 0, "DLC popups: state 0 gives all 3 pending DLCs in one frame, no message box, then asks for state 4");
        dq_update_hook(dq_t_win);
        CHECK(dq_t_orig == 1 && dq_t_steps == 4, "DLC popups: ... and state 4 is the window's own (task_kill)");
        *(int32_t *)(dq_t_win + 0x110) = 2; dq_t_win[0x11C] = 0;
        dq_update_hook(dq_t_win);
        CHECK(dq_t_orig == 2 && dq_t_steps == 4, "DLC popups: other states stay the game's");
        dq_msgbox(NULL, NULL);
        CHECK(dq_t_msgs == 1, "DLC popups: outside the silent run the message box opens as before");
        dq_update_orig = uo; dq_msg_open = mo; dq_step = so; dq_given = given;
    }

    /* DELETE */
    sv_started = 0;
    *(int32_t *)RVA(SV_CUR) = 0;
    sv_test_write_save(3, L"Old", 2);
    sv_save_path(path, 3, 1);                       /* path = SV_003.dat2, the game's second copy */
    {
        char p2[MAX_PATH], lib[MAX_PATH];
        FILE *f = NULL;
        sv_save_path(p2, 3, 0);
        CopyFileA(p2, path, FALSE);
        sprintf_s(lib, MAX_PATH, "%sDeckLibrary", g_sv_test_root);
        CreateDirectoryA(lib, NULL);
        strcat_s(lib, MAX_PATH, "\\slot03");
        CreateDirectoryA(lib, NULL);
        strcat_s(lib, MAX_PATH, "\\library.bin");
        if (fopen_s(&f, lib, "wb") == 0 && f) { fputs("VGDL", f); fclose(f); }
        *(uint16_t *)(RVA(SV_SYS) + SV_REC(3)) = 1;
        sv_write_choice(3);
        CHECK(!sv_delete(0) && sv_has_file(0), "save slots: the main save is never deleted");
        sv_started = 3;
        CHECK(!sv_delete(3) && sv_has_file(3), "save slots: the save loaded is never deleted");
        sv_started = 0;
        r = sv_delete(3);
        CHECK(r && !sv_has_file(3) && !sv_exists(path) && !sv_exists(lib) && *(uint16_t *)(RVA(SV_SYS) + SV_REC(3)) == 0 &&
              sv_read_choice() == 0, "save slots: DELETE moves the slot's files and deck library away, clears its record and the choice");
        sprintf_s(lib, MAX_PATH, "%sSaveSlots\\deleted\\*_slot03", g_sv_test_root);
        {
            WIN32_FIND_DATAA fd;
            HANDLE h = FindFirstFileA(lib, &fd);
            int found = 0;
            if (h != INVALID_HANDLE_VALUE) {
                char d2[MAX_PATH];
                sprintf_s(d2, MAX_PATH, "%sSaveSlots\\deleted\\%s\\SV_003.dat", g_sv_test_root, fd.cFileName);
                found = sv_exists(d2);
                sprintf_s(d2, MAX_PATH, "%sSaveSlots\\deleted\\%s\\DeckLibrary\\library.bin", g_sv_test_root, fd.cFileName);
                found = found && sv_exists(d2);
                FindClose(h);
            }
            CHECK(found, "save slots: ... into SaveSlots\\deleted\\<time>_slot03\\ (save + DeckLibrary)");
        }
    }

    /* the title (a fake TitleMgr: only the fields this file reads and writes) */
    t = (uint8_t *)calloc(1, 0x1000);
    if (t) {
        int was_panel = sv_panel, was_go = sv_go;
        *(int32_t *)(t + TT_STATE) = 2; *(int32_t *)(t + TT_SUB) = 1; *(int32_t *)(t + TT_ROWS) = 3;
        ((int32_t *)(t + TT_ITEMS))[0] = 0; ((int32_t *)(t + TT_ITEMS))[1] = 1; ((int32_t *)(t + TT_ITEMS))[2] = 2;
        *(int32_t *)(t + TT_LIST_ORIENT) = 0; *(int32_t *)(t + TT_LIST_ROW) = -1; *(int32_t *)(t + TT_LIST_A) = 1;
        *(int32_t *)(t + TT_LIST_B) = 2;            /* (row + 1) * a + b = 2: the cursor on QUIT */
        CHECK(sv_title_is_idle(t) && sv_title_cursor(t) == 2, "save slots: title menu idle, cursor read as state 6 reads it");
        t[TT_LIST_LOCK1] = 1;
        CHECK(!sv_title_is_idle(t) && sv_title_cursor(t) == -1, "save slots: a locked row list is not idle, no cursor");
        t[TT_LIST_LOCK1] = 0;
        r = sv_title_set(t, 1);
        CHECK(r && ((int32_t *)(t + TT_ITEMS))[2] == 2 && *(int32_t *)(t + TT_NEXT) == 6 && t[TT_CHANGE] && t[TT_SUBCHANGE] &&
              *(int32_t *)(t + TT_SUBNEXT) == 0, "save slots: LOAD = the title's fade (state 6), its items untouched");
        memset(t + TT_NEXT, 0, 0x40);
        r = sv_title_set(t, 0);
        CHECK(r && *(int32_t *)(t + TT_NEXT) == 7 && *(int32_t *)(t + TT_SUBNEXT) == 0 && t[TT_CHANGE] && t[TT_SUBCHANGE],
              "save slots: NEW = state 7 sub 0, the title's own new game");
        memset(t + TT_NEXT, 0, 0x40);
        *(int32_t *)(t + TT_LIST_B) = 7;
        CHECK(sv_title_set(t, 1) && *(int32_t *)(t + TT_NEXT) == 6, "save slots: LOAD does not need the cursor on a row");
        memset(t + TT_NEXT, 0, 0x40);
        *(int32_t *)(t + TT_LIST_B) = 0;
        *(int32_t *)(t + TT_SUB) = 1;               /* the memsets above cleared the browse sub-state */
        sv_panel = 0; sv_hold = 0; sv_go = SV_GO_NONE;
        CHECK(sv_title_frame(t) == 0 && sv_title_idle && sv_title == t, "save slots: title frame notes the idle menu");
        sv_panel = 1;
        CHECK(sv_title_frame(t) == 1, "save slots: the title waits while the panel is open");
        sv_panel = 0;
        sv_phase = SV_PH_NEW; *(int32_t *)(t + TT_STATE) = 4;
        sv_title_after(t);
        CHECK(sv_phase == SV_PH_NEW && sv_t_state6_item(t, 2) == 0,
              "save slots: the new game's start (state 4) keeps the phase: its state 6 goes on into the game (v10.6.135)");
        *(int32_t *)(t + TT_STATE) = 8;
        sv_title_after(t);
        CHECK(sv_phase == SV_PH_NONE, "save slots: the title's end ends the new game's phase");
        sv_phase = SV_PH_LOAD;
        CHECK(sv_t_state6_item(t, 2) == 1, "save slots: a LOAD's state 6 loads, whatever the cursor");
        sv_phase = SV_PH_NONE;
        CHECK(sv_t_state6_item(t, 1) == 1 && sv_t_state6_item(t, 2) == 2, "save slots: without the row state 6 reads the game's items");
        CHECK(RVA(SV_T_ITEM_READ)[0] == 0xFF && RVA(SV_T_ITEM_READ)[1] == 0x25, "save slots: state 6 item read hooked");
        *(int32_t *)(t + TT_STATE) = 6;
        CHECK(!sv_title_is_idle(t), "save slots: not idle while the title fades out");
        /* v10.6.134: the SAVE SLOTS row */
        CHECK(sv_row_hooked && RVA(SV_T_LISTN)[0] == 0xFF && RVA(SV_T_ROWS_DRAW)[0] == 0xFF && RVA(SV_T_DECIDE)[0] == 0xFF,
              "save slots: title row list, rows draw and decided check hooked");
        {
            uint8_t *keep_built = sv_t_built;
            int keep_n = sv_t_n, keep_ins = sv_t_ins, keep_items[3];
            memcpy(keep_items, sv_t_items, sizeof keep_items);
            *(int32_t *)(t + TT_STATE) = 2; *(int32_t *)(t + TT_SUB) = 1;
            sv_t_built = t; sv_t_n = 3; sv_t_ins = 2; sv_t_items[0] = 0; sv_t_items[1] = 1; sv_t_items[2] = 2;
            CHECK(sv_t_item_at(0) == 0 && sv_t_item_at(1) == 1 && sv_t_item_at(2) == SV_T_OURS && sv_t_item_at(3) == 2 &&
                  sv_t_item_at(4) == -2, "save slots: list rows NEW GAME, LOAD GAME, SAVE SLOTS, QUIT");
            *(int32_t *)(t + TT_LIST_ORIENT) = 0; *(int32_t *)(t + TT_LIST_ROW) = -1; *(int32_t *)(t + TT_LIST_A) = 1;
            *(int32_t *)(t + TT_LIST_B) = 2;
            CHECK(sv_title_cursor(t) == 2 && sv_t_decide_kind(t) == 1, "save slots: decided on SAVE SLOTS = the panel");
            *(int32_t *)(t + TT_LIST_B) = 3;
            CHECK(sv_title_cursor(t) == 3 && sv_t_decide_kind(t) == 2, "save slots: decided on QUIT (row 3) = its own steps here");
            *(int32_t *)(t + TT_LIST_B) = 1;
            CHECK(sv_t_decide_kind(t) == 0, "save slots: decided on LOAD GAME = the game's own step");
            *(int32_t *)(t + TT_LIST_B) = 3;
            memset(t + TT_NEXT, 0, 0x30);
            *(int32_t *)(t + TT_SUB) = 1;
            ((int32_t *)(t + TT_ITEMS))[0] = 0; ((int32_t *)(t + TT_ITEMS))[1] = 1; ((int32_t *)(t + TT_ITEMS))[2] = 2;
            r = sv_title_set(t, 1);
            CHECK(r && *(int32_t *)(t + TT_NEXT) == 6 && *(uint32_t *)(t + 0x118) == 0 && ((int32_t *)(t + TT_ITEMS))[2] == 2,
                  "save slots: a load with the cursor on row 3: the fade, nothing written past the 3 items (+0x118 = window pointer)");
            CHECK(sv_t_state6_item(t, 0) == 0 && sv_t_state6_item(t, 1) == 1 && sv_t_state6_item(t, 2) == -1 &&
                  sv_t_state6_item(t, 3) == 2, "save slots: state 6 on the list rows: NEW GAME 0, LOAD GAME 1, SAVE SLOTS none, QUIT 2");
            sv_phase = SV_PH_NEW;
            CHECK(sv_t_state6_item(t, 2) == 0, "save slots: a new save started from the SAVE SLOTS row goes on into the game, "
                  "not QUIT (the v10.6.134 bug: the game closed)");
            sv_phase = SV_PH_NONE;
            sv_t_n = 2; sv_t_ins = 1; sv_t_items[0] = 0; sv_t_items[1] = 2;
            CHECK(sv_t_item_at(0) == 0 && sv_t_item_at(1) == SV_T_OURS && sv_t_item_at(2) == 2 && sv_t_item_at(3) == -2,
                  "save slots: without a save: NEW GAME, SAVE SLOTS, QUIT");
            sv_t_built = NULL;
            CHECK(sv_t_item_at(2) == -2 && sv_t_decide_kind(t) == 0, "save slots: a title without the row is the game's");
            sv_t_built = keep_built; sv_t_n = keep_n; sv_t_ins = keep_ins;
            memcpy(sv_t_items, keep_items, sizeof keep_items);
        }
        sv_panel = was_panel; sv_go = was_go; sv_title = NULL; sv_title_idle = 0; sv_phase = SV_PH_NONE;
        free(t);
    }

    memcpy(RVA(SV_SYS), sys_keep, SV_SYS_SIZE);
    memcpy(RVA(SV_BUF) + SV_OPT, opt_keep, SV_OPT_SIZE);
    *(int32_t *)RVA(SV_CUR) = cur_keep;
    sv_started = started_keep;
    sv_started_new = new_keep;
    sv_test_rmtree(g_sv_test_root);
    g_sv_test_root[0] = 0;
}
