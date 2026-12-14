/* privhands.c (v10.6.60): Room Fight setting "Private Hands" (user 2026-11-06: "a new setting for rooms called
 * 'make hands private': when cards are in hand, the spectator can't see the cards' content").
 * Included at the end of spectate.c (uses its watch state and replay.c's); install / self test from there.
 *
 * ---- the setting: the game's hidden row 6 "Spectating Permission", relabelled ------------------------------
 * The exe carries a complete, unused room flag end to end (research 2026-11-06, scratchpad private_hands/
 * room_setting.md): RoomCreateWin row 6 toggles +0x8769 (update 0x140218d50 state 0, 0x140218ea1; default ON from
 * `mov word [rcx+0x8768], 0x101` at 0x140218aeb) -> RoomFight +0x169 -> RoomTask +0x409 -> net client +0x1a1 ->
 * server +0x3b1, which the host's lobby_set_data 0x14003fa30 writes EVERY frame as lobby key `room_watchinggame`
 * "true"/"false" (0x14003fce4); joiners read it back once (room_read_lobby_data 0x140065b40, RoomTask +0x409) and
 * the room list keeps it (node +0x91). Nothing in the exe acts on it. Rows 6/7 were only hidden: the create window's
 * rows are two ScrollLists from the .data table 0x140abaa70 {columns, rows, origin part, cell part} x 2, both 1 x 3;
 * the second list's row count (dword 0x140abaa84) 3 -> 4 shows row 6 (y 814-874, above the key guide at 1015).
 * Room Info (menu::RoomInformation, rows 0x140226c30) skips rows 4 and 5 (`sub ecx, 4; je` at 0x140226d55, `cmp ecx,
 * 1; je` at 0x140226d5b); the first `je` NOPped shows row 4 (= the watch byte +0x8631, captured when it opens).
 * Meaning kept as the game's: byte 1 / "true" = spectators may see hands (public, the default and what every older
 * host writes), 0 / "false" = private. The row is relabelled "Private Hands" (text_fixes.json, fight_room.mbb
 * section 1 key 6 and section 4 key 4, 4 languages), so its value is shown the other way round: ON = byte 0.
 * Both value draws call text(0xa7 = fight_room, section 8 = OFF/ON, byte) via 0x140280070:
 *   create window 0x140219130: every value case joins at 0x1402197ae with r10 = the text, r14d = row, r15 = window
 *     -> mid hook (16 B) for row 6 makes r10 = text(0xa7, 8, !byte +0x8769);
 *   Room Info: row 4's case 0x14022717d (`movzx r8d, byte [rsi+0x8631]; mov edx, 8; mov ecx, 0xa7`, 18 B, then the
 *     call at 0x14022718f) -> mid hook sets r8 = !byte and the two arguments, resumes at the call.
 * The flag used by the fight: the lobby's `room_watchinggame` (lobby id = net client *(0x140bfd240) +0x138, flat
 * Steam API), read on the room pump about twice a second and when a watch starts. Missing key / empty / Steam
 * not there = public.
 */

#define PH_ROWS_AT      0x140abaa84     /* second create-window row list: rows (3 -> 4) */
#define PH_CREATE_ROW   6               /* the create window's row (+0x8769) */

typedef void *(*PhMmFn)(void);
typedef const char *(*PhLobbyDataFn)(void *mm, uint64_t lobby, const char *key);
typedef void *(*PhTextFn)(int table, int section, int key);

static PhMmFn ph_mm;
static PhLobbyDataFn ph_lobby_data;
static PhTextFn ph_text;                        /* 0x140280070 */
static int ph_steam_tried;
static int ph_row_ok, ph_info_ok;               /* the create window row / the Room Info row are shown (relabelled) */
static volatile int ph_private;                 /* the room I am in says: hands private */
static uint64_t ph_lobby_seen;
static const char *(*ph_lobby_value)(void) ;    /* tests swap it */

/* lobby data `key` of the room I am in (NULL outside a room / without Steam); clanfmt.c reads its own key */
static const char *ph_lobby_key(const char *key)
{
    const uint8_t *cl = *(uint8_t *const *)RVA(0x140bfd240);
    uint64_t lobby;
    void *mm;
    if (!ph_steam_tried) {
        HMODULE m = GetModuleHandleA("steam_api64.dll");
        ph_steam_tried = 1;
        if (m) {
            ph_mm = (PhMmFn)GetProcAddress(m, "SteamAPI_SteamMatchmaking_v009");
            ph_lobby_data = (PhLobbyDataFn)GetProcAddress(m, "SteamAPI_ISteamMatchmaking_GetLobbyData");
        }
        elog("private hands: Steam lobby data %s", ph_mm && ph_lobby_data ? "found" : "MISSING (hands stay public)");
    }
    if (!cl || !ph_mm || !ph_lobby_data) return NULL;
    lobby = *(const uint64_t *)(cl + 0x138);
    if (!lobby || !(mm = ph_mm())) return NULL;
    ph_lobby_seen = lobby;
    return ph_lobby_data(mm, lobby, key);
}

static const char *ph_lobby_value_steam(void) { return ph_lobby_key("room_watchinggame"); }

/* "false" = private; anything else (missing, empty, "true") = public */
static int ph_is_private_value(const char *v) { return v && strcmp(v, "false") == 0; }

static void ph_refresh(void)
{
    const char *v = ph_lobby_value ? ph_lobby_value() : ph_lobby_value_steam();
    int p = ph_is_private_value(v);
    if (p != ph_private) elog("private hands: the room says hands are %s", p ? "PRIVATE" : "public");
    ph_private = p;
}

/* create window value draw (0x1402197ae): row 6 shows ON when the byte is 0 (private) */
static void ph_create_value_cb(Regs *r)
{
    const uint8_t *win = (const uint8_t *)r->r15;
    cf_room_create_value(r);                    /* v10.6.66 clanfmt.c: row 2 "VINTAGE (ONE CLAN)" */
    if ((uint32_t)r->r14 != PH_CREATE_ROW || !win) return;
    r->r10 = (uint64_t)ph_text(0xA7, 8, win[0x8769] ? 0 : 1);
}

/* Room Info row 4 value (0x14022717d): the same, from +0x8631 */
static void ph_info_value_cb(Regs *r)
{
    const uint8_t *ri = (const uint8_t *)r->rsi;
    r->r8 = ri[0x8631] ? 0 : 1;
    r->rdx = 8;
    r->rcx = 0xA7;
    r->resume = (uint64_t)RVA(0x14022718f);
}

static int ph_patch(const char *what, uint8_t *at, const uint8_t *old, const uint8_t *nw, size_t n)
{
    DWORD prot;
    if (memcmp(at, old, n) != 0) { elog("private hands: %s: unexpected bytes, not changed", what); return 0; }
    if (!VirtualProtect(at, n, PAGE_EXECUTE_READWRITE, &prot)) return 0;
    memcpy(at, nw, n);
    VirtualProtect(at, n, prot, &prot);
    FlushInstructionCache(GetCurrentProcess(), at, n);
    return 1;
}

static void install_privhands_room(void)
{
    static const uint8_t rows_old[] = {0x01, 0, 0, 0, 0x03, 0, 0, 0, 0xA6, 0x01, 0, 0, 0xA7, 0x01, 0, 0};
    static const uint8_t rows3[] = {0x03, 0, 0, 0}, rows4[] = {0x04, 0, 0, 0};
    static const uint8_t create_val[] = {0x44, 0x8B, 0x45, 0xE3, 0xF3, 0x44, 0x0F, 0x2C, 0x4D, 0xCB, 0xF3, 0x44, 0x0F, 0x2C, 0x5D, 0xC7};
    static const uint8_t case6[] = {0x45, 0x0F, 0xB6, 0x87, 0x69, 0x87, 0x00, 0x00};   /* movzx r8d, byte [r15+0x8769] at 0x140219785 */
    static const uint8_t skip_old[] = {0x0F, 0x84, 0x1E, 0x05, 0x00, 0x00}, skip_new[] = {0x90, 0x90, 0x90, 0x90, 0x90, 0x90};
    static const uint8_t skip5[] = {0x83, 0xF9, 0x01, 0x0F, 0x84};                  /* cmp ecx, 1; je (row 5 stays hidden) */
    static const uint8_t info_val[] = {0x44, 0x0F, 0xB6, 0x86, 0x31, 0x86, 0x00, 0x00, 0xBA, 0x08, 0x00, 0x00, 0x00,
                                       0xB9, 0xA7, 0x00, 0x00, 0x00};
    ph_text = (PhTextFn)RVA(0x140280070);
    if (memcmp(RVA(0x140abaa80), rows_old, sizeof rows_old) == 0 && memcmp(RVA(0x140219785), case6, sizeof case6) == 0 &&
        mid_hook("private hands: create window value", RVA(0x1402197ae), create_val, sizeof create_val, ph_create_value_cb))
        ph_row_ok = ph_patch("create window row 6", RVA(PH_ROWS_AT), rows3, rows4, 4);
    if (!ph_row_ok) elog("private hands: the Create Room window has no Private Hands row (hands stay public)");
    if (memcmp(RVA(0x140226d5b), skip5, sizeof skip5) == 0 &&
        mid_hook("private hands: Room Info value", RVA(0x14022717d), info_val, sizeof info_val, ph_info_value_cb))
        ph_info_ok = ph_patch("Room Info row 4", RVA(0x140226d55), skip_old, skip_new, sizeof skip_old);
    if (!ph_info_ok) elog("private hands: Room Info does not show the setting");
}

/* ---- hiding the hand while a spectator watches a private room ---------------------------------------------
 * Research 2026-11-06 (scratchpad private_hands/hand_hide.md). Presentation only: nothing here is fight state,
 * RNG or animation timing, so the lockstep watch stays in sync. Only slot 0's hand needs it (slot 1's hand is
 * already turned away from the camera, and card_visible_to refuses it).
 *   3D: every card is a FightAnimCard with a two-sided CardModel (front = art, back = the fighter's sleeve); the
 *     side facing the camera is only the rotation. zone_rotation 0x140355bc0 (out {pitch, yaw, roll} degrees;
 *     settled views every frame) gives slot 0's hand pitch 20 at 0x140355c3a (`movss xmm2, [rip -> 20.0
 *     0x1407c29c8]; movss [rcx], xmm2; jmp 0x140355c66`, reached only from the jne at 0x140355c12); roll 180 there
 *     turns the card over in place (DirectXMath RollPitchYaw: roll first), so the sleeve faces the camera with the
 *     same layout, cursor raise and mouse picking (face-down field cards use the same roll 180). The mid hook
 *     ALWAYS resumes at 0x140355c66 (its stolen bytes are rip-relative / rel8 and never run): the callback does
 *     what they did. card_transform 0x140355ca0 (the matrix when a card's view is made, vf16 0x140342266) gets
 *     the same turn as a matrix: rows 0 and 1 negated (detour), else a new hand card shows its face for a frame.
 *   detail panel: card_visible_to 0x1401271e0 has 5 callers, all UI (hover detail 0x14019ac4e, zoomed detail
 *     0x14019ace9 / 0x14019add2, the option menu's triggers-left panel 0x1401b6df5 / 0x1401b7028): for a slot-0 hand
 *     card asked by viewer 0 it answers as for viewer 1 (hidden unless revealed). The triggers-left panel then
 *     counts the hand as unknown too (else it would give the hand's triggers away).
 *   numbers: FightAnimCard vf32 0x14033efe0 draws power / shield and badges over the cursor's hand card (owner != 1,
 *     0x140346c12): skipped for slot 0 hand views (view +0x638 card, +0x144 slot, +0x146 zone).
 *   choice windows (mulligan, search, look at the top, choose from hand) open only for a User thinker, never in a
 *     watch; looked-at cards sit in zone 0x22, which is never drawn; draws rise into the hand as sleeves.
 * In force: a live watch (spectate.c sp_watch == 2, fight kind 8) of a room whose `room_watchinggame` is "false".
 * Replays and saved watches (_Watched.vgr) show the hands; the fighters' own fights never take these paths.
 * Cosmetic privacy only: the stream carries both decks, RNG seeds and every decision. */

typedef float *(*PhXformFn)(float *m, uint16_t slot, int16_t zone, void *card);
typedef uint8_t (*PhVisFn)(int16_t viewer, uint8_t *card);
typedef void (*PhOvlFn)(uint8_t *view, void *ctx);
typedef uint16_t (*PhOwnerFn)(const uint8_t *card);
static PhXformFn ph_xform_orig;
static PhVisFn ph_vis_orig;
static PhOvlFn ph_ovl_orig;
static PhOwnerFn ph_card_owner;                 /* 0x140117590 */
static int ph_hand_ok;                          /* all four hand hooks in place */

static int ph_hide_now(void)
{
    __try {
        uint8_t *g;
        if (!ph_private || sp_watch != 2) return 0;
        g = game();
        return g && *(int32_t *)(g + 0x6A0) == 8;
    } __except (EXCEPTION_EXECUTE_HANDLER) { return 0; }
}

/* zone_rotation, slot 0's hand (0x140355c3a): pitch 20 as the game; roll 180 while hidden */
static void ph_zrot_cb(Regs *r)
{
    float *o = (float *)r->rcx;
    o[0] = *(const float *)RVA(0x1407c29c8);
    if (ph_hide_now()) o[2] = 180.0f;
    r->resume = (uint64_t)RVA(0x140355c66);
}

static float *ph_xform_hook(float *m, uint16_t slot, int16_t zone, void *card)
{
    float *r = ph_xform_orig(m, slot, zone, card);
    if (slot == 0 && zone == 9 && m && ph_hide_now()) {
        int i;
        for (i = 0; i < 3; i++) { m[i] = -m[i]; m[4 + i] = -m[4 + i]; }   /* = roll + 180 */
    }
    return r;
}

static int delete_noted(const void *card);   /* ours v10.6.131, delete.c: a deleted vanguard is face down but public */
static uint8_t ph_vis_hook(int16_t viewer, uint8_t *card)
{
    __try {
        if (delete_noted(card)) return 1;
        if (viewer == 0 && card && *(const int16_t *)(card + 0x20) == 9 && ph_hide_now() && ph_card_owner(card) == 0)
            return ph_vis_orig(1, card);
    } __except (EXCEPTION_EXECUTE_HANDLER) {}
    return ph_vis_orig(viewer, card);
}

static void ph_ovl_hook(uint8_t *view, void *ctx)
{
    if (view && *(void **)(view + 0x638) && *(const uint16_t *)(view + 0x144) == 0 && *(const uint16_t *)(view + 0x146) == 9 &&
        ph_hide_now())
        return;
    ph_ovl_orig(view, ctx);
}

static void install_privhands(void)
{
    static const uint8_t prologue[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t zrot[] = {0xF3, 0x0F, 0x10, 0x15, 0x86, 0xCD, 0x46, 0x00, 0xF3, 0x0F, 0x11, 0x11, 0xEB, 0x1E};
    static const uint8_t zrot_in[] = {0x66, 0x83, 0xFA, 0x01, 0x75, 0x26};             /* cmp dx, 1; jne 0x140355c3a */
    static const uint8_t zrot_at[] = {0x66, 0x83, 0xFA, 0x01};                         /* 0x140355c66: cmp dx, 1 */
    ph_lobby_value = NULL;
    ph_card_owner = (PhOwnerFn)RVA(0x140117590);
    install_privhands_room();
    if (memcmp(RVA(0x140355c0e), zrot_in, sizeof zrot_in) || memcmp(RVA(0x140355c66), zrot_at, sizeof zrot_at) ||
        *(const float *)RVA(0x1407c29c8) != 20.0f ||
        !mid_hook("private hands: hand rotation", RVA(0x140355c3a), zrot, sizeof zrot, ph_zrot_cb)) {
        elog("private hands: hand rotation not hooked: hands are never hidden");
        return;
    }
    ph_xform_orig = (PhXformFn)hook("private hands: card transform", RVA(0x140355ca0), prologue, sizeof prologue, (void *)ph_xform_hook);
    ph_vis_orig = (PhVisFn)hook("private hands: card visible to", RVA(0x1401271e0), prologue, sizeof prologue, (void *)ph_vis_hook);
    ph_ovl_orig = (PhOvlFn)hook("private hands: hand card numbers", RVA(0x14033efe0), prologue, sizeof prologue, (void *)ph_ovl_hook);
    ph_hand_ok = ph_xform_orig && ph_vis_orig && ph_ovl_orig;
    elog("private hands: room row %s, Room Info %s, hand hooks %s", ph_row_ok ? "on" : "OFF", ph_info_ok ? "on" : "OFF",
         ph_hand_ok ? "on" : "INCOMPLETE");
}

/* ---- self test (called from self_test_spectate) ----------------------------------------------------------- */
static const char *t_ph_value;
static const char *t_ph_lobby(void) { return t_ph_value; }
static int t_ph_text_key = -1, t_ph_vis_viewer = -1, t_ph_ovl_calls;
static uint8_t t_ph_text_buf[4];
static void *t_ph_text(int table, int section, int key) { t_ph_text_key = table == 0xA7 && section == 8 ? key : -2; return t_ph_text_buf; }
static float *t_ph_xform(float *m, uint16_t slot, int16_t zone, void *card)
{
    int i;
    (void)slot; (void)zone; (void)card;
    for (i = 0; i < 16; i++) m[i] = (float)(i + 1);
    return m;
}
static uint8_t t_ph_vis(int16_t viewer, uint8_t *card) { (void)card; t_ph_vis_viewer = viewer; return viewer == 0; }
static void t_ph_ovl(uint8_t *view, void *ctx) { (void)view; (void)ctx; t_ph_ovl_calls++; }
static uint16_t t_ph_owner(const uint8_t *card) { return *(const uint16_t *)(card + 0xC); }

static void self_test_privhands(void)
{
    static const uint8_t jmp[] = {0xFF, 0x25, 0x00, 0x00, 0x00, 0x00};
    static const uint8_t nops[] = {0x90, 0x90, 0x90, 0x90, 0x90, 0x90};
    const char *(*lv)(void) = ph_lobby_value;
    PhTextFn tx = ph_text; PhXformFn xo = ph_xform_orig; PhVisFn vo = ph_vis_orig; PhOvlFn oo = ph_ovl_orig; PhOwnerFn ow = ph_card_owner;
    uint8_t *gs = g_test_game, *g = (uint8_t *)calloc(1, 0x8000), *win = (uint8_t *)calloc(1, 0x9000), card[0x80], view[0x700];
    int sw = sp_watch, pv = ph_private;
    float out[3], m[16];
    Regs rg;
    CHECK(ph_row_ok && *(const uint32_t *)RVA(PH_ROWS_AT) == 4 && memcmp(RVA(0x1402197ae), jmp, sizeof jmp) == 0,
          "private hands: the Create Room window shows row 6 (Private Hands) and its value draw is hooked");
    CHECK(ph_info_ok && memcmp(RVA(0x140226d55), nops, sizeof nops) == 0 && RVA(0x140226d5b)[0] == 0x83 &&
          memcmp(RVA(0x14022717d), jmp, sizeof jmp) == 0, "private hands: Room Info shows row 4 (row 5 stays hidden), value hooked");
    CHECK(ph_hand_ok && memcmp(RVA(0x140355c3a), jmp, sizeof jmp) == 0 && memcmp(RVA(0x140355ca0), jmp, sizeof jmp) == 0 &&
          memcmp(RVA(0x1401271e0), jmp, sizeof jmp) == 0 && memcmp(RVA(0x14033efe0), jmp, sizeof jmp) == 0,
          "private hands: hand rotation, card transform, card visible to and hand card numbers hooked");
    CHECK(!ph_is_private_value(NULL) && !ph_is_private_value("") && !ph_is_private_value("true") && ph_is_private_value("false"),
          "private hands: only room_watchinggame 'false' is private (missing / empty / 'true' = public, every older host)");
    ph_lobby_value = t_ph_lobby;
    t_ph_value = "false"; ph_refresh();
    CHECK(ph_private == 1, "private hands: the lobby's 'false' makes the room private");
    t_ph_value = NULL; ph_refresh();
    CHECK(ph_private == 0, "private hands: ... and no lobby value makes it public again");

    g_test_game = g;
    *(int32_t *)(g + 0x6A0) = 8; sp_watch = 2; ph_private = 1;
    CHECK(ph_hide_now() == 1, "private hands: hidden in a live watch (kind 8) of a private room");
    sp_watch = 0;
    CHECK(ph_hide_now() == 0, "private hands: ... not in a replay (no live watch)");
    sp_watch = 2; *(int32_t *)(g + 0x6A0) = 2;
    CHECK(ph_hide_now() == 0, "private hands: ... not in a fighter's own fight");
    *(int32_t *)(g + 0x6A0) = 8; ph_private = 0;
    CHECK(ph_hide_now() == 0, "private hands: ... not in a public room");

    ph_private = 1;
    memset(out, 0, sizeof out); memset(&rg, 0, sizeof rg); rg.rcx = (uint64_t)out;
    ph_zrot_cb(&rg);
    CHECK(out[0] == 20.0f && out[1] == 0.0f && out[2] == 180.0f && rg.resume == (uint64_t)RVA(0x140355c66),
          "private hands: slot 0's hand gets pitch 20 and roll 180 (sleeve to the camera), resume after the stolen bytes");
    ph_private = 0;
    memset(out, 0, sizeof out); memset(&rg, 0, sizeof rg); rg.rcx = (uint64_t)out;
    ph_zrot_cb(&rg);
    CHECK(out[0] == 20.0f && out[2] == 0.0f && rg.resume == (uint64_t)RVA(0x140355c66), "private hands: ... and exactly the game's pitch 20 otherwise");

    ph_xform_orig = t_ph_xform;
    ph_private = 1;
    ph_xform_hook(m, 0, 9, NULL);
    CHECK(m[0] == -1 && m[1] == -2 && m[2] == -3 && m[3] == 4 && m[4] == -5 && m[6] == -7 && m[7] == 8 && m[8] == 9 && m[12] == 13,
          "private hands: a new hand card's matrix is turned over (rows 0 and 1 negated = roll 180, position kept)");
    ph_xform_hook(m, 1, 9, NULL);
    CHECK(m[0] == 1 && m[4] == 5, "private hands: ... not slot 1's hand");
    ph_xform_hook(m, 0, 1, NULL);
    CHECK(m[0] == 1 && m[4] == 5, "private hands: ... not a card on the field");
    ph_private = 0; ph_xform_hook(m, 0, 9, NULL);
    CHECK(m[0] == 1 && m[4] == 5, "private hands: ... not in a public room");

    ph_vis_orig = t_ph_vis; ph_card_owner = t_ph_owner;
    memset(card, 0, sizeof card); *(int16_t *)(card + 0x20) = 9; *(uint16_t *)(card + 0xC) = 0;
    ph_private = 1;
    CHECK(ph_vis_hook(0, card) == 0 && t_ph_vis_viewer == 1, "private hands: a hand card's detail is asked as the opponent sees it (hidden unless revealed)");
    *(int16_t *)(card + 0x20) = 3;
    CHECK(ph_vis_hook(0, card) == 1 && t_ph_vis_viewer == 0, "private hands: ... a rear-guard's detail as before");
    *(int16_t *)(card + 0x20) = 9; *(uint16_t *)(card + 0xC) = 1;
    CHECK(ph_vis_hook(0, card) == 1 && t_ph_vis_viewer == 0, "private hands: ... the opponent's hand card as before (the game hides it)");
    *(uint16_t *)(card + 0xC) = 0; ph_private = 0;
    CHECK(ph_vis_hook(0, card) == 1 && t_ph_vis_viewer == 0, "private hands: ... and everything as before in a public room");

    ph_ovl_orig = t_ph_ovl; t_ph_ovl_calls = 0;
    memset(view, 0, sizeof view); *(void **)(view + 0x638) = card; *(uint16_t *)(view + 0x146) = 9;
    ph_private = 1; ph_ovl_hook(view, NULL);
    CHECK(t_ph_ovl_calls == 0, "private hands: no power / shield numbers over a hidden hand card");
    *(uint16_t *)(view + 0x146) = 3; ph_ovl_hook(view, NULL);
    *(uint16_t *)(view + 0x146) = 9; ph_private = 0; ph_ovl_hook(view, NULL);
    CHECK(t_ph_ovl_calls == 2, "private hands: ... units on the field and public rooms draw them as before");

    ph_text = t_ph_text;
    memset(&rg, 0, sizeof rg); rg.r14 = 6; rg.r15 = (uint64_t)win; rg.r10 = 0x1234; win[0x8769] = 1;
    ph_create_value_cb(&rg);
    CHECK(t_ph_text_key == 0 && rg.r10 == (uint64_t)t_ph_text_buf && rg.resume == 0,
          "private hands: Create Room row 6 with the game's default (spectators see hands) reads OFF");
    win[0x8769] = 0; ph_create_value_cb(&rg);
    CHECK(t_ph_text_key == 1, "private hands: ... and ON once the owner turns Private Hands on (byte 0 = lobby 'false')");
    t_ph_text_key = -1; rg.r14 = 5; rg.r10 = 0x1234; ph_create_value_cb(&rg);
    CHECK(t_ph_text_key == -1 && rg.r10 == 0x1234, "private hands: ... other rows draw their own value");
    memset(&rg, 0, sizeof rg); rg.rsi = (uint64_t)win; win[0x8631] = 1;
    ph_info_value_cb(&rg);
    CHECK(rg.r8 == 0 && rg.rdx == 8 && rg.rcx == 0xA7 && rg.resume == (uint64_t)RVA(0x14022718f), "private hands: Room Info reads OFF for a public room");
    win[0x8631] = 0; ph_info_value_cb(&rg);
    CHECK(rg.r8 == 1, "private hands: ... and ON for a private one");

    ph_lobby_value = lv; ph_text = tx; ph_xform_orig = xo; ph_vis_orig = vo; ph_ovl_orig = oo; ph_card_owner = ow;
    g_test_game = gs; sp_watch = sw; ph_private = pv;
    free(g); free(win);
}
