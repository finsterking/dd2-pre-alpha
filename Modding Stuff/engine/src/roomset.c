/* ---- v10.6.97 room settings after the room is made (#included by vgdd2_engine.c after exfmt.c) ---------------------
 *
 * User (2026-11-13): "Can we make it so we can change room settings once the room has been created? It's pretty
 * annoying needing to create a new room if you wanna change a single setting."
 *
 * ---- what the game keeps, and where (research 2026-11-13, names.txt "Room settings after creation") --------------
 * One settings block, 0x1B bytes, the same layout everywhere: +0 byte (1), +4 Welcome Message (index into fight_room
 * section 6), +8 Capacity, +0xC Fight Regulation (0 STANDARD, 1 VINTAGE, 2 D SKILL STANDARD), +0x10 Time Limit
 * (seconds, values from fight_room tbb section 14), +0x14 Damage at the Start (section 15), +0x18 room open (shown in
 * the Room list), +0x19 "watching game" (Private Hands, inverted: privhands.c), +0x1A "watching replay" (off = One Clan
 * on VINTAGE / Sneak Preview on STANDARD: clanfmt.c, sealed.c). Copies:
 *   - menu::RoomCreateWin +0x8750 (+0x87B0 = cancelled); RoomFight state 1 (0x140223510) copies it to RoomFight +0x150
 *     every frame while the window lives, then state 2 (0x1402231A0) starts the room with it;
 *   - RoomTask +0x3F0 (host: the create params; joiners: room_read_lobby_data 0x140065B40 reads the lobby ONCE).
 *     room_settings 0x140060950 (RoomTask vf56 0x140062F20 while RoomTask +0x388 == 9) is what the room screen,
 *     Room Info, the deck picker and EVERY FIGHT START (room state 23, 0x14022232A) read: each player's own copy;
 *   - the network client *(0x140BFD240) +0x188 (net_client_start 0x14003AF40 copied RoomTask +0x3A0 to +0x138);
 *   - host only: SteamNetworkServer +0x398 (net_server_start 0x14003E1C0), which lobby_set_data 0x14003FA30 writes to
 *     the lobby EVERY FRAME: room_comment +0x39C, room_regulation +0x3A4, room_fighttime +0x3A8, room_startdamage
 *     +0x3AC, room_open +0x3B0, room_watchinggame +0x3B1, room_watchingreplay +0x3B2 (the Room list, people joining
 *     later, and the engine's own room kinds read these keys). The server = client +0x9D8 (task handle, weak ref).
 *   The EXTREME pick is not in the block: g_ex_pick (clanfmt.c), written by the host as lobby key dd2fan_extreme.
 *
 * ---- the host: Room Settings ------------------------------------------------------------------------------------------
 * A 4th item "Room Settings" under Disband in the room's own side menu (v10.6.97 first had an overlay button; user
 * 2026-11-14: "make room setting a proper UI button ... under disband"; see "the side menu's 4th item"). Picked: the
 * screen fades out (fade_out_start 0x140288890(7), as the room does before its own child screens), the room goes to
 * state 19 (the Room Info state; its handler 0x140224300 is detoured: while editing it runs rs_edit_frame instead),
 * which opens the game's own create window (menu::RoomCreateWin, ctor 0x1402200C0, made as a child task the way state
 * 1 makes it). Its defaults (vf12 0x140218AB0; mid hook at its end 0x140218BA1) get the room's current settings and
 * EXTREME pick. Each frame the window lives its block / cancel flag / g_ex_pick are copied; when it is gone (its own
 * close: fade out, task_kill) the room goes back to state 8 (which fades in), and an OK is applied:
 *   - Capacity stays (the tables, the Steam member limit and the 6-slot arrays are set up once per room);
 *   - a switch into or out of D SKILL STANDARD is not taken (the Skill Select panel is built at room start,
 *     room_tables_setup 0x14021F4F4);
 *   - refused while a table has both seats taken (a fight is starting or running there: both fighters must read the
 *     same settings at their fight start); also checked when the button is pressed, with the host seated, during a
 *     Sneak Preview vote / build;
 *   - written to the host's RoomTask / client / server / RoomFight copies (the lobby follows on the next frame),
 *     g_ex_pick set (exfmt.c writes the key), and sent to every member over the room hub (kind 0, 'VGRS', SET).
 * While the window is open, g_ex_room_hold keeps the lobby key at the room's value (the window's EXTREME pick changes
 * g_ex_pick as the host scrolls the popup).
 * Every member must follow a change (their fights read their own copy: a member who keeps the old time limit, damage
 * or regulation would start a different fight = desync), so a member's engine says HELLO to the owner every
 * RS_HELLO_MS; the button and the apply refuse while a member in the room (client member table +0x30F + slot * 0x117,
 * +0x4C present) has not said it within RS_CAP_MS (an older engine never does), naming that player.
 * ---- members -------------------------------------------------------------------------------------------------------
 * A SET from the room's owner (negotiator record with the owner flag) is applied to the member's RoomTask and client
 * copies at once, or when the member's own fight ends; the room screen re-enters state 8 (its first frame re-checks the
 * selected deck for the table cells); a line on the room screen says what changed. The room kinds the engine reads
 * from the lobby (One Clan, Sneak Preview, EXTREME, Private Hands) follow the lobby as before.
 */

#define RS_FIGHT_STATE      0x13                /* RoomFight state 19 (Room Info) hosts the window */
#define RS_NOTICE_MS        9000
#define RS_HELLO_MS         3000                /* a member's "I follow room changes" to the owner */
#define RS_CAP_MS           10000               /* the host counts a member as able for this long after a HELLO */
#define RS_X1               1904.0f

enum { RS_IDLE, RS_FADE, RS_OPEN };
enum { RS_SET = 1, RS_HELLO = 2 };
enum { RS_CH_REG = 1, RS_CH_TIME = 2, RS_CH_DMG = 4, RS_CH_OPEN = 8, RS_CH_WATCH = 16, RS_CH_COMMENT = 32 };

typedef struct RsSet {
    int32_t comment, capacity, reg, time, damage;
    uint8_t open, watch, replay, extreme;
} RsSet;

typedef struct RsMsg {
    uint32_t magic;                             /* RS_MAGIC 'VGRS' (spectate.c routes it here) */
    uint8_t type, from;
    uint16_t len;                               /* bytes after this header */
    uint32_t seq;
    int32_t comment, reg, time, damage;
    uint8_t open, watch, replay, extreme;
    uint8_t changed, pad[3];                    /* RS_CH_* (what the member's line names) */
} RsMsg;

typedef uint8_t *(*RsRfObjFn)(uint8_t *rf);
typedef uint8_t *(*RsObjFn)(void);
typedef int (*RsTxFn)(uint8_t *rf, int slot, const void *msg, uint32_t size);
typedef void (*RsFadeStartFn)(int kind);
typedef uint8_t (*RsFadeDoneFn)(void);
typedef uint8_t *(*RsCtorFn)(void *mem, int arg);

static int rs_hooked, rs_overlay;
static RsRfObjFn rs_task_of;                    /* the room's RoomTask (in the room), or NULL (tests swap it) */
static RsObjFn rs_server_of;                    /* the host's SteamNetworkServer, or NULL */
static RsRfObjFn rs_make_window;                /* a new menu::RoomCreateWin under the room, or NULL */
static RsTxFn rs_tx;
static RsFadeStartFn rs_fade_start;
static RsFadeDoneFn rs_fade_done;
static RpAliveFn rs_alive;
static SpObjFn rs_info_orig;                    /* room state 19 handler 0x140224300 */
static RsCtorFn rs_ctor_fn;

static volatile int g_rs_phase;
static uint8_t *g_rs_rf;                        /* the room being edited / the room the member state belongs to */
static uint8_t *g_rs_win;                       /* the create window while editing */
static uint8_t g_rs_win_slot[24];               /* its handle (+0xA8) and weak ref (+0xB0) */
static int g_rs_prefilled, g_rs_read, g_rs_cancel;
static RsSet g_rs_before, g_rs_edit;
static uint32_t g_rs_seq;                       /* host: SETs sent */
static uint32_t g_rs_seen_seq;                  /* member: last SET taken */
static int g_rs_pending;                        /* member: a SET waits for my fight to end */
static RsSet g_rs_pending_set;
static int g_rs_pending_mask;
static volatile LONG g_rs_req = -1;             /* 1 = Room Settings picked in the side menu (taken next frame) */
static volatile ULONGLONG g_rs_tick;            /* last room-screen (state 8) frame */
static int g_rs_applied, g_rs_member_applied;   /* counts (log + tests) */
static ULONGLONG g_rs_cap_at[RM_SLOTS];         /* host: last HELLO of each slot (v10.6.106: 16) */
static ULONGLONG g_rs_hello_at;                 /* member: last HELLO sent */

/* what the draw thread shows (under rp_lock) */
typedef struct RsView { char notice[200]; ULONGLONG notice_at; } RsView;
static RsView g_rs_view;

/* ---- the settings block ------------------------------------------------------------------------------------------- */

static void rs_read_block(const uint8_t *b, RsSet *s)
{
    s->comment = *(const int32_t *)(b + 4);
    s->capacity = *(const int32_t *)(b + 8);
    s->reg = *(const int32_t *)(b + 0xC);
    s->time = *(const int32_t *)(b + 0x10);
    s->damage = *(const int32_t *)(b + 0x14);
    s->open = b[0x18];
    s->watch = b[0x19];
    s->replay = b[0x1A];
    s->extreme = 0;
}

/* everything but +0 and (unless asked) the capacity */
static void rs_write_block(uint8_t *b, const RsSet *s, int with_capacity)
{
    *(int32_t *)(b + 4) = s->comment;
    if (with_capacity) *(int32_t *)(b + 8) = s->capacity;
    *(int32_t *)(b + 0xC) = s->reg;
    *(int32_t *)(b + 0x10) = s->time;
    *(int32_t *)(b + 0x14) = s->damage;
    b[0x18] = s->open;
    b[0x19] = s->watch;
    b[0x1A] = s->replay;
}

/* what differs (RS_CH_*), 0 = the same */
static int rs_changes(const RsSet *a, const RsSet *b)
{
    int m = 0;
    if (a->reg != b->reg || !a->replay != !b->replay || !a->extreme != !b->extreme) m |= RS_CH_REG;
    if (a->time != b->time) m |= RS_CH_TIME;
    if (a->damage != b->damage) m |= RS_CH_DMG;
    if (!a->open != !b->open) m |= RS_CH_OPEN;
    if (!a->watch != !b->watch) m |= RS_CH_WATCH;
    if (a->comment != b->comment) m |= RS_CH_COMMENT;
    return m;
}

/* the Fight Regulation as the create window's popup names it */
static const char *rs_reg_name(const RsSet *s)
{
    if (s->reg == 0) return s->replay ? "STANDARD" : "STANDARD (SNEAK PREVIEW)";
    if (s->reg == 1) return !s->replay ? "VINTAGE (ONE CLAN)" : s->extreme ? "EXTREME" : "VINTAGE";
    if (s->reg == 2) return "D SKILL STANDARD";
    return "?";
}

/* "Fight Regulation: VINTAGE, Time Limit: 300 s" (the RS_CH_* in `mask`, with the values of `s`) */
static void rs_describe(int mask, const RsSet *s, char *out, size_t cap)
{
    char part[96];
    out[0] = 0;
#define RS_ADD(...) do { sprintf_s(part, sizeof part, __VA_ARGS__); if (out[0]) strcat_s(out, cap, ", "); strcat_s(out, cap, part); } while (0)
    if (mask & RS_CH_REG) RS_ADD("Fight Regulation: %s", rs_reg_name(s));
    if (mask & RS_CH_TIME) RS_ADD("Time Limit: %d s", s->time);
    if (mask & RS_CH_DMG) RS_ADD("Damage at the Start: %d", s->damage);
    if (mask & RS_CH_OPEN) RS_ADD("%s", s->open ? "listed in the Room list" : "private (join by ID)");
    if (mask & RS_CH_WATCH) RS_ADD("Private Hands: %s", s->watch ? "OFF" : "ON");
    if (mask & RS_CH_COMMENT) RS_ADD("%s", "new Welcome Message");
    if (!out[0]) strcpy_s(out, cap, "Room settings");
#undef RS_ADD
}

static void rs_notice(const char *text)
{
    rp_lock_on();
    strncpy_s(g_rs_view.notice, sizeof g_rs_view.notice, text, _TRUNCATE);
    g_rs_view.notice_at = GetTickCount64();
    rp_lock_off();
}

/* ---- the room's pieces --------------------------------------------------------------------------------------------- */

static uint8_t *rs_task_game(uint8_t *rf)
{
    uint8_t *t = ((uint8_t *(*)(void *))RVA(0x140060370))(rf + 0x1E8 + 0x38);   /* room_connect_task */
    if (!t || *(void **)t != (void *)RVA(0x1406b1618) || *(const int32_t *)(t + 0x388) != 9) return NULL;
    return t;
}

static uint8_t *rs_server_game(void)
{
    uint8_t *cl = *(uint8_t **)RVA(0x140bfd240), *s;
    if (!cl || !rp_task_alive(cl + 0x9D8)) return NULL;
    s = ((uint8_t *(*)(void *))RVA(0x1404ea640))(*(void **)(cl + 0x9D8));          /* handle_resolve */
    return s && *(void **)s == (void *)RVA(0x1406acd68) ? s : NULL;                 /* SteamNetworkServer */
}

static int rs_tx_game(uint8_t *rf, int slot, const void *msg, uint32_t size)
{
    uint8_t *hub = rf + 0x2F0;
    void *sock = *(void **)(hub + 0x80);
    int me = sp_my_slot(rf);
    if (size > 990 || slot < 0 || slot >= rm_slots() || slot == me || me < 0 || !sock || *(int32_t *)(hub + 0x488) != 1) return 0;
    if (sp_disc(hub, slot) || !sp_handshaked(sock, slot)) return 0;
    return sp_send(hub, 0, msg, size, slot) != 0;
}

/* the room's owner (negotiator record with the owner flag +0xE), -1 = unknown */
static int rs_owner_slot(uint8_t *rf)
{
    const uint8_t *e = *(const uint8_t *const *)(rf + 0x298);
    int32_t i, n = *(const int32_t *)(rf + 0x28C);
    if (rf[0x268]) return sp_my_slot(rf);
    for (i = 0; e && i < n && i < RM_SLOTS; i++)
        if (*(const int32_t *)(e + i * 0x18) && e[i * 0x18 + 0xE]) return *(const int32_t *)(e + i * 0x18 + 4);
    return -1;
}

/* a table with both seats taken (a fight starting or running there): its number 1..8, else 0 */
static int rs_busy_table(uint8_t *rf)
{
    const uint8_t *e = *(const uint8_t *const *)(rf + 0x298);
    int32_t i, n = *(const int32_t *)(rf + 0x28C);
    unsigned seats = 0;
    int t;
    for (i = 0; e && i < n && i < RM_SLOTS; i++) {
        int32_t seat = *(const int32_t *)(e + i * 0x18 + 8);
        if (*(const int32_t *)(e + i * 0x18) && seat > 0 && seat <= 2 * RM_TABLES) seats |= 1u << seat;
    }
    for (t = 0; t < RM_TABLES; t++)
        if ((seats >> (2 * t + 1) & 1) && (seats >> (2 * t + 2) & 1)) return t + 1;
    return 0;
}

static int rs_is_host(uint8_t *rf) { return rf[0x268] && rf[0x1B1]; }

/* host: a member in the room whose engine has not said HELLO lately (its name in `name`), -1 = everyone follows */
static int rs_deaf_member(uint8_t *rf, char *name, size_t cap)
{
    const uint8_t *cl = *(const uint8_t *const *)RVA(0x140bfd240);
    ULONGLONG now = GetTickCount64();
    int me = sp_my_slot(rf), slot;
    if (!cl) return -1;
    for (slot = 0; slot < rm_slots(); slot++) {
        const uint8_t *m = rm_member((uint8_t *)cl, slot);
        if (slot == me || !m[0x4C]) continue;
        if (g_rs_cap_at[slot] && now - g_rs_cap_at[slot] <= RS_CAP_MS) continue;
        strncpy_s(name, cap, m[4] ? (const char *)m + 4 : "a player", _TRUNCATE);
        return slot;
    }
    return -1;
}

/* ---- the host's edit ------------------------------------------------------------------------------------------------ */

/* NULL = the button may open the window, else why not */
static const char *rs_why_not(uint8_t *rf, int idle)
{
    static char why[96];
    int t;
    if (!rs_is_host(rf)) return "Only the room's host can change its settings.";
    if (*(const int32_t *)(rf + 0x2AC) != 0) return "Leave your table first, then change the settings.";
    if (g_slv_state != SLV_IDLE || g_slv_hold) return "Not while a Sneak Preview starts or decks are being built.";
    if ((t = rs_busy_table(rf)) != 0) {
        sprintf_s(why, sizeof why, "Not while a fight starts or runs (table %d).", t);
        return why;
    }
    if (!idle || !rs_task_of(rf) || !rs_server_of()) return "The room is busy: try again in a moment.";
    {
        char name[0x41];
        if (rs_deaf_member(rf, name, sizeof name) >= 0) {
            sprintf_s(why, sizeof why, "%s's game cannot follow setting changes (needs engine 10.6.97).", name);
            return why;
        }
    }
    return NULL;
}

static void rs_reset_edit(void)
{
    g_rs_phase = RS_IDLE;
    g_rs_win = NULL;
    memset(g_rs_win_slot, 0, sizeof g_rs_win_slot);
    g_rs_prefilled = g_rs_read = g_rs_cancel = 0;
    g_ex_room_hold = -1;
}

/* the room's current settings (RoomTask), the host's EXTREME pick */
static int rs_current(uint8_t *rf, RsSet *s)
{
    uint8_t *t = rs_task_of(rf);
    if (!t) return 0;
    rs_read_block(t + 0x3F0, s);
    s->extreme = (uint8_t)(s->reg == 1 && s->replay && g_ex_pick ? 1 : 0);
    return 1;
}

/* the window was closed with its OK button: what may change goes everywhere */
static void rs_host_apply(uint8_t *rf, const RsSet *was, const RsSet *edit)
{
    RsSet s = *edit;
    RsMsg m;
    uint8_t *t, *cl, *srv;
    char what[160], line[200], note[120];
    int busy, i, n, sent = 0, me, mask;
    const uint8_t *e;
    note[0] = 0;
    s.extreme = (uint8_t)(s.reg == 1 && s.replay && s.extreme ? 1 : 0);
    if (s.capacity != was->capacity) {
        sprintf_s(note, sizeof note, " (Capacity stays %d: it is fixed once the room is made)", was->capacity);
        s.capacity = was->capacity;
    }
    if ((was->reg == 2) != (s.reg == 2)) {
        strcpy_s(note, sizeof note, " (D SKILL STANDARD only when creating a room: the regulation stays)");
        s.reg = was->reg; s.replay = was->replay; s.extreme = was->extreme;
    }
    if ((busy = rs_busy_table(rf)) != 0) {
        sprintf_s(line, sizeof line, "A fight started at table %d meanwhile: the settings were NOT changed.", busy);
        rs_notice(line);
        elog("room settings: refused, table %d has both seats taken", busy);
        g_ex_pick = was->extreme;
        return;
    }
    {
        char name[0x41];
        if (rs_deaf_member(rf, name, sizeof name) >= 0) {
            sprintf_s(line, sizeof line, "%s's game cannot follow setting changes: the settings were NOT changed.", name);
            rs_notice(line);
            elog("room settings: refused, %s has no HELLO (older engine?)", name);
            g_ex_pick = was->extreme;
            return;
        }
    }
    t = rs_task_of(rf);
    srv = rs_server_of();
    cl = *(uint8_t **)RVA(0x140bfd240);
    if (!t || !srv || !cl) {
        rs_notice("The room could not take the change: the settings were NOT changed.");
        elog("room settings: refused, room task %p server %p client %p", (void *)t, (void *)srv, (void *)cl);
        g_ex_pick = was->extreme;
        return;
    }
    if ((mask = rs_changes(was, &s)) == 0) {
        g_ex_pick = was->extreme;
        if (note[0]) { sprintf_s(line, sizeof line, "Nothing changed%s.", note); rs_notice(line); }
        elog("room settings: closed with no change");
        return;
    }
    rs_describe(mask, &s, what, sizeof what);
    rs_write_block(t + 0x3F0, &s, 0);           /* what this room's fights, Room Info and deck picker read */
    rs_write_block(cl + 0x188, &s, 0);          /* the network client's copy */
    rs_write_block(srv + 0x398, &s, 0);         /* the lobby (every frame) */
    rs_write_block(rf + 0x150, &s, 0);          /* the room screen's own copy (made by state 1) */
    g_ex_pick = s.extreme;                      /* exfmt.c writes dd2fan_extreme */
    g_rs_applied++;
    memset(&m, 0, sizeof m);
    m.magic = RS_MAGIC; m.type = RS_SET; m.len = (uint16_t)(sizeof m - 8);
    me = sp_my_slot(rf);
    m.from = (uint8_t)(me < 0 ? 0 : me);
    m.seq = ++g_rs_seq;
    m.comment = s.comment; m.reg = s.reg; m.time = s.time; m.damage = s.damage;
    m.open = s.open; m.watch = s.watch; m.replay = s.replay; m.extreme = s.extreme;
    m.changed = (uint8_t)mask;
    e = *(const uint8_t *const *)(rf + 0x298);
    n = *(const int32_t *)(rf + 0x28C);
    for (i = 0; e && i < n && i < RM_SLOTS; i++) {
        int32_t slot = *(const int32_t *)(e + i * 0x18 + 4);
        if (!*(const int32_t *)(e + i * 0x18) || slot == me || slot < 0 || slot >= rm_slots()) continue;
        if (rs_tx(rf, slot, &m, sizeof m)) sent++;
        else elog("room settings: slot %d not reachable now (it reads the lobby)", slot);
    }
    sprintf_s(line, sizeof line, "Room settings changed: %s%s", what, note);
    rs_notice(line);
    elog("room settings: CHANGED (%s) -> regulation %d%s%s, time %d, damage %d, open %d, watch %d, replay %d; sent to %d member(s)%s",
         what, s.reg, s.extreme ? " EXTREME" : "", s.reg == 1 && !s.replay ? " ONE CLAN" : s.reg == 0 && !s.replay ? " SNEAK PREVIEW" : "",
         s.time, s.damage, s.open, s.watch, s.replay, sent, note);
}

/* a new create window under the room (as RoomFight state 1 0x140223510 makes it) */
static uint8_t *rs_make_window_game(uint8_t *rf)
{
    uint8_t tmp[64], *node, *obj = NULL;
    void *alloc, *mem;
    const char *name = "RoomCreateWin", *p;
    uint32_t crc;
    memset(tmp, 0, sizeof tmp);
    alloc = ((void *(*)(void))RVA(0x1403a41f0))();
    node = ((uint8_t *(*)(void *, void *, void *))RVA(0x1404ed860))(tmp, *(void **)(rf + 0xE8), alloc);   /* task_node_new */
    if (!node) return NULL;
    ((void (*)(void *, const char *))RVA(0x140036940))(node + 0x18, name);
    crc = (uint32_t)strlen(name);               /* the game's node-name CRC (its table 0x1407C0780) */
    for (p = name; *p; p++) crc = (crc >> 8) ^ ((const uint32_t *)RVA(0x1407c0780))[(crc ^ (uint8_t)*p) & 0xFF];
    *(uint32_t *)(node + 0xA0) = crc;
    alloc = ((void *(*)(void))RVA(0x1403a41f0))();
    mem = (*(void *(**)(void *, size_t, void *))(*(uint8_t **)alloc + 8))(alloc, 0x8848, tmp);
    if (mem) obj = rs_ctor_fn(mem, 0);
    if (!obj) return NULL;
    g_rs_win = obj;                             /* before its init: the defaults hook knows it */
    ((void (*)(uint8_t *, void *, void *, void *))RVA(0x1404eee80))(node, obj, tmp, alloc);   /* task_add */
    ((void (*)(uint8_t *, void *))RVA(0x1404ef0f0))(node, obj);                                 /* task_start */
    return obj;
}

/* room_create_defaults end (0x140218BA1, rbx = the window): our window starts with the room's settings */
static void rs_defaults_cb(Regs *r)
{
    uint8_t *win = (uint8_t *)r->rbx;
    if (!win) return;
    if (win == g_rs_win && g_rs_phase == RS_OPEN && !g_rs_prefilled) {
        rs_write_block(win + 0x8750, &g_rs_before, 1);
        g_ex_pick = g_rs_before.extreme;        /* the regulation row / popup show EXTREME */
        g_rs_prefilled = 1;
        elog("room settings: the window shows the room's settings (regulation %d, time %d, damage %d)",
             g_rs_before.reg, g_rs_before.time, g_rs_before.damage);
    } else if (win != g_rs_win && g_rs_phase != RS_IDLE) {
        elog("room settings: another create window (a new room): the edit is dropped");
        rs_reset_edit();
    }
}

/* room state 19 while editing (instead of Room Info) */
static void rs_edit_frame(uint8_t *rf)
{
    if (*(const int32_t *)(rf + 0x128) == 0) {  /* first frame: the window */
        uint8_t *w = NULL;
        g_rs_win = NULL;
        GUARDED("room settings: window", w = rs_make_window(rf));
        if (!w) {
            elog("room settings: the window could not be made");
            rs_notice("The settings window could not open.");
            rs_reset_edit();
            *(int32_t *)(rf + 0x11C) = 8; rf[0x124] = 1;
            return;
        }
        g_rs_win = w;
        memcpy(g_rs_win_slot, w + 0xA8, 8);
        memcpy(g_rs_win_slot + 8, w + 0xB0, 16);
        elog("room settings: window open");
        return;
    }
    if (g_rs_win && rs_alive(g_rs_win_slot)) {  /* open: keep what it shows */
        if (g_rs_prefilled) {
            rs_read_block(g_rs_win + 0x8750, &g_rs_edit);
            g_rs_edit.extreme = (uint8_t)(g_ex_pick ? 1 : 0);
            g_rs_cancel = g_rs_win[0x87B0];
            g_rs_read = 1;
        }
        return;
    }
    /* closed (its own fade-out ran): back to the room screen, which fades in */
    {
        RsSet was = g_rs_before, edit = g_rs_edit;
        int read = g_rs_read, ok = g_rs_read && !g_rs_cancel;
        rs_reset_edit();
        if (ok) { GUARDED("room settings: apply", rs_host_apply(rf, &was, &edit)); }
        else { g_ex_pick = was.extreme; elog("room settings: window closed (%s)", read ? "cancelled" : "never filled"); }
    }
    *(int32_t *)(rf + 0x11C) = 8;
    rf[0x124] = 1;
}

static void rs_info_hook(uint8_t *rf)
{
    if (g_rs_phase == RS_OPEN && rf == g_rs_rf) { GUARDED("room settings", rs_edit_frame(rf)); return; }
    rs_info_orig(rf);
}

/* ---- members ------------------------------------------------------------------------------------------------------ */

/* spectate.c: a 'VGRS' message on the room hub */
static void rs_on_msg(uint8_t *rf, uint8_t *hub, const uint8_t *p, uint32_t n)
{
    const RsMsg *m = (const RsMsg *)p;
    int owner;
    (void)hub;
    if (!rs_hooked || n < sizeof *m || m->magic != RS_MAGIC || m->len < sizeof *m - 8) return;
    if (m->type == RS_HELLO) {                  /* host: that member's engine follows changes */
        if (rs_is_host(rf) && m->from < rm_slots()) {
            if (!g_rs_cap_at[m->from]) elog("room settings: slot %d follows setting changes", m->from);
            g_rs_cap_at[m->from] = GetTickCount64();
        }
        return;
    }
    if (m->type != RS_SET || rs_is_host(rf)) return;
    owner = rs_owner_slot(rf);
    if (owner >= 0 && m->from != owner) { elog("room settings: a SET from slot %d (owner %d) ignored", m->from, owner); return; }
    if (rf == g_rs_rf && m->seq <= g_rs_seen_seq) return;   /* an old one */
    if (rf != g_rs_rf) { g_rs_rf = rf; g_rs_seen_seq = 0; }
    g_rs_seen_seq = m->seq;
    memset(&g_rs_pending_set, 0, sizeof g_rs_pending_set);
    g_rs_pending_set.comment = m->comment; g_rs_pending_set.reg = m->reg; g_rs_pending_set.time = m->time;
    g_rs_pending_set.damage = m->damage; g_rs_pending_set.open = m->open; g_rs_pending_set.watch = m->watch;
    g_rs_pending_set.replay = m->replay; g_rs_pending_set.extreme = m->extreme;
    g_rs_pending_mask = m->changed;
    g_rs_pending = 1;
    elog("room settings: the host sent new settings (#%u)", m->seq);
}

static void rs_member_apply(uint8_t *rf)
{
    uint8_t *t = rs_task_of(rf), *cl = *(uint8_t **)RVA(0x140bfd240);
    char what[160], line[200];
    if (!t || !cl) return;                      /* not in the room (yet): keep it */
    rs_describe(g_rs_pending_mask, &g_rs_pending_set, what, sizeof what);   /* the host's list (it knows EXTREME) */
    rs_write_block(t + 0x3F0, &g_rs_pending_set, 0);
    rs_write_block(cl + 0x188, &g_rs_pending_set, 0);
    g_rs_pending = 0;
    g_rs_member_applied++;
    sprintf_s(line, sizeof line, "The host changed the room settings: %s", what);
    rs_notice(line);
    elog("room settings: taken (%s): regulation %d, time %d, damage %d, open %d, watch %d, replay %d", what,
         g_rs_pending_set.reg, g_rs_pending_set.time, g_rs_pending_set.damage, g_rs_pending_set.open,
         g_rs_pending_set.watch, g_rs_pending_set.replay);
    if (*(const int32_t *)(rf + 0x118) == 8 && !rf[0x124]) {   /* the room screen re-checks my deck for the tables */
        *(int32_t *)(rf + 0x11C) = 8;
        rf[0x124] = 1;
    }
}

/* spectate.c: once per room pump (game thread, every room state) */
static void rs_frame(uint8_t *rf, uint8_t *hub)
{
    (void)hub;
    if (!rs_hooked) return;
    if (g_rs_phase != RS_IDLE && rf != g_rs_rf) { elog("room settings: another room: the edit is dropped"); rs_reset_edit(); }
    if (g_rs_pending && rf == g_rs_rf && !(sp_watch == 0 && rp_task_alive(rf + 0xB80)))
        GUARDED("room settings: take", rs_member_apply(rf));
    if (*(const int32_t *)(rf + 0x118) != 8) InterlockedExchange(&g_rs_req, -1);   /* a click from before: dropped */
    if (!rs_is_host(rf) && GetTickCount64() - g_rs_hello_at >= RS_HELLO_MS) {
        int owner = rs_owner_slot(rf), me = sp_my_slot(rf);
        if (owner >= 0 && me >= 0 && owner != me) {
            RsMsg h;
            memset(&h, 0, sizeof h);
            h.magic = RS_MAGIC; h.type = RS_HELLO; h.from = (uint8_t)me; h.len = (uint16_t)(sizeof h - 8);
            if (rs_tx(rf, owner, &h, sizeof h)) g_rs_hello_at = GetTickCount64();
        }
    }
}

/* spectate.c: the room screen (state 8, not watching); 1 = skip the game's state-8 handler this frame */
static int rs_room(uint8_t *rf, int idle)
{
    LONG req;
    if (!rs_hooked) return 0;
    g_rs_tick = GetTickCount64();
    if (rf != g_rs_rf) {                        /* a new room */
        if (g_rs_phase != RS_IDLE) rs_reset_edit();
        g_rs_rf = rf; g_rs_seen_seq = 0; g_rs_pending = 0; g_rs_hello_at = 0;
        memset(g_rs_cap_at, 0, sizeof g_rs_cap_at);
    }
    req = InterlockedExchange(&g_rs_req, -1);
    if (g_rs_phase == RS_IDLE && req == 1) {
        const char *why = rs_why_not(rf, idle);
        if (why) { rs_notice(why); elog("room settings: button: %s", why); return 0; }
        if (!rs_current(rf, &g_rs_before)) return 0;
        g_rs_edit = g_rs_before;
        g_ex_room_hold = g_rs_before.extreme;   /* the lobby key keeps the room's value while the window is open */
        g_rs_phase = RS_FADE;
        rs_fade_start(7);
        elog("room settings: opening (regulation %d%s, time %d, damage %d, open %d, watch %d, replay %d)", g_rs_before.reg,
             g_rs_before.extreme ? " EXTREME" : "", g_rs_before.time, g_rs_before.damage, g_rs_before.open,
             g_rs_before.watch, g_rs_before.replay);
        return 1;
    }
    if (g_rs_phase == RS_FADE) {
        if (!rs_fade_done()) return 1;
        g_rs_phase = RS_OPEN;
        *(int32_t *)(rf + 0x11C) = RS_FIGHT_STATE;
        rf[0x124] = 1;
        return 1;
    }
    return g_rs_phase != RS_IDLE;
}

/* ---- the side menu's 4th item (host) ---------------------------------------------------------------------------------
 * room_tables_setup (0x14021F0D0) builds the room's side menu (Room Info / Room Member / Disband: fight_room section 9,
 * keys from the table 0x140ABAB10 {0, 1, 3, 4}) as menu panel 1 (rf+0x5A00), a 1-column ScrollList: rows [rsp+0x20] = 3
 * and visible rows [rsp+0x28] = 3 (0x14021F3E2), view height [rsp+0x54] = 3 x the row part 0x205's height (0x14021F403),
 * rows placed from parts 0x200 / 0x205 (r12 = rf+0x1E8 there). The host's room (rf+0x1B1) gets 4 (mid hook 0x14021F447,
 * before the list is made at 0x14021F463), except D SKILL STANDARD rooms (their Skill Select panel is built in the same
 * pass; a 4th row could meet it). The draw 0x14021BE70 loops over the list's rows but skips index 3 (`cmp r14, 3` at
 * 0x14021C002: immediate 3 -> 0x40) and takes each text from ui_text(0xA7, 9, table[i]) (mid hook 0x14021C00C: index 3 =
 * "Room Settings", the call skipped). State 8's decide on panel 1 (0x140224156, eax = item - 2): item 2 is Disband / Exit
 * (state 9, as the game), item 3 did nothing in the game -> the settings request, taken by rs_room on the next frame. */

#define RS_MENU_ROWS_AT     0x14021f447
#define RS_MENU_SKIP_IMM    0x14021c005
#define RS_MENU_TEXT_AT     0x14021c00c
#define RS_MENU_PICK_AT     0x140224156

static const wchar_t g_rs_menu_text[] = L"Room Settings";
static uint8_t *volatile g_rs_menu_rf;          /* the room whose side menu has the 4th item */
static int rs_menu_ok;

/* 0x14021F447 (r12 = rf+0x1E8, rsp = the list parameters): 4 rows for the host */
static void rs_menu_rows_cb(Regs *r)
{
    uint8_t *rf = (uint8_t *)r->r12 - 0x1E8, *sp = (uint8_t *)r->rsp, *t;
    int32_t h;
    if (!rs_hooked || !rs_menu_ok || !r->r12 || *(void **)rf != (void *)RVA(0x1407c25d0) || !rf[0x1B1]) return;
    if (*(const int32_t *)(sp + 0x20) != 3 || *(const int32_t *)(sp + 0x28) != 3) return;   /* not the game's 3-row menu */
    t = rs_task_of(rf);
    if (t && *(const int32_t *)(t + 0x3FC) == 2) {
        elog("room settings: a D SKILL STANDARD room: no Room Settings item (its Skill Select panel)");
        return;
    }
    h = *(const int32_t *)(sp + 0x54) / 3;
    *(int32_t *)(sp + 0x20) = 4;
    *(int32_t *)(sp + 0x28) = 4;
    *(int32_t *)(sp + 0x54) = 4 * h;
    g_rs_menu_rf = rf;
    elog("room settings: the side menu got its 4th item, Room Settings (row height %d)", h);
}

/* 0x14021C00C (r14 = the item): item 3 is ours */
static void rs_menu_text_cb(Regs *r)
{
    if (r->r14 != 3) return;
    r->rax = (uint64_t)g_rs_menu_text;
    r->resume = (uint64_t)RVA(0x14021c01f);
}

/* 0x140224156 (rdi = the room, eax = item - 2; replaces `cmp eax, 1; jne exit; jmp state 9`) */
static void rs_menu_pick_cb(Regs *r)
{
    uint8_t *rf = (uint8_t *)r->rdi;
    int32_t e = (int32_t)r->rax;
    if (e == 1) { r->resume = (uint64_t)RVA(0x1402242cf); return; }    /* Disband / Exit, as the game */
    if (e == 2 && rf && rf == g_rs_menu_rf) {
        InterlockedExchange(&g_rs_req, 1);
        elog("room settings: Room Settings picked");
    }
    r->resume = (uint64_t)RVA(0x1402242e0);
}

/* ---- the notice line (draw thread) ---------------------------------------------------------------------------------- */

#define RS_NOTE_X       1561.0f                 /* the side menu's centre */
#define RS_NOTE_Y       452.0f                  /* under its 4th row, above the deck panel */
#define RS_NOTE_W       500.0f
#define RS_NOTE_H       24.0f

static int (*rs_prev_visible)(void);
static void (*rs_prev_ui)(void);

static int rs_screen(void)
{
    return rs_hooked && g_rs_rf && GetTickCount64() - g_rs_tick < 250 && !sp_watch && rp_mode == RP_OFF;
}

static int rs_notice_on(void) { return g_rs_view.notice[0] && GetTickCount64() - g_rs_view.notice_at < RS_NOTICE_MS; }

static int rs_visible(void) { return rs_screen() && rs_notice_on(); }

/* `text` in lines of at most `w` wide (by words); returns the line count */
static int rs_wrap(const char *text, float h, float w, char lines[][200], int max)
{
    char word[200];
    const char *p = text;
    int n = 0;
    lines[0][0] = 0;
    while (*p && n < max) {
        size_t k = 0;
        char trial[200];
        while (*p == ' ') p++;
        while (*p && *p != ' ' && k + 1 < sizeof word) word[k++] = *p++;
        word[k] = 0;
        if (!k) break;
        sprintf_s(trial, sizeof trial, "%s%s%s", lines[n], lines[n][0] ? " " : "", word);
        if (lines[n][0] && df_text_w(trial, h) > w) {
            if (++n >= max) break;
            strcpy_s(lines[n], 200, word);
        } else {
            strcpy_s(lines[n], 200, trial);
        }
    }
    return n < max ? n + 1 : max;
}

static void rs_ui(void)
{
    RsView v;
    char lines[5][200];
    float w = 0, y;
    int n, i;
    rp_lock_on();
    v = g_rs_view;
    rp_lock_off();
    if (!v.notice[0] || GetTickCount64() - v.notice_at >= RS_NOTICE_MS) return;
    n = rs_wrap(v.notice, RS_NOTE_H, RS_NOTE_W, lines, 5);
    for (i = 0; i < n; i++) { float lw = df_text_w(lines[i], RS_NOTE_H); if (lw > w) w = lw; }
    df_rect(RS_NOTE_X - w / 2 - 14, RS_NOTE_Y, RS_NOTE_X + w / 2 + 14, RS_NOTE_Y + n * 30 + 10, DF_RGBA(10, 12, 18, 225),
            DF_RGBA(10, 12, 18, 225));
    for (i = 0, y = RS_NOTE_Y + 6; i < n; i++, y += 30)
        df_text(RS_NOTE_X, y, RS_NOTE_H, lines[i], DF_RGBA(255, 214, 90, 255), 2);
}

static int rs_ext_visible(void) { return rs_visible() || (rs_prev_visible && rs_prev_visible()); }
static void rs_ext_ui(void)
{
    if (rs_prev_ui && rs_prev_visible && rs_prev_visible()) rs_prev_ui();
    if (rs_visible()) GUARDED("room settings notice", rs_ui());
    rp_lock_release_mine();
}

/* ---- install --------------------------------------------------------------------------------------------------------- */

static int rs_patch(const char *what, uint8_t *at, uint8_t old, uint8_t nw)
{
    DWORD prot;
    if (*at != old) { elog("room settings: %s: unexpected byte, not changed", what); return 0; }
    if (!VirtualProtect(at, 1, PAGE_EXECUTE_READWRITE, &prot)) return 0;
    *at = nw;
    VirtualProtect(at, 1, prot, &prot);
    FlushInstructionCache(GetCurrentProcess(), at, 1);
    return 1;
}

static void install_roomset(void)
{
    static const uint8_t info_b[] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x6C, 0x24, 0x20, 0x56, 0x57, 0x41, 0x56};   /* 0x140224300 */
    static const uint8_t defaults_end_b[] = {0x90, 0x48, 0x8B, 0x9C, 0x24, 0x50, 0x10, 0x00, 0x00, 0x48, 0x81, 0xC4, 0x40,
                                             0x10, 0x00, 0x00};                                                       /* 0x140218BA1 */
    static const uint8_t ctor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x20, 0x48, 0x89, 0x4C};                                   /* 0x1402200C0 */
    static const uint8_t win_size_b[] = {0xBA, 0x48, 0x88, 0x00, 0x00};       /* mov edx, 0x8848 at 0x140223633 */
    static const uint8_t state19_b[] = {0xE8};                                /* call 0x140224300 at 0x14022205C */
    static const uint8_t defaults_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0xB8, 0x40, 0x10, 0x00, 0x00};   /* vf12 0x140218AB0 */
    /* the side menu */
    static const uint8_t r12_b[] = {0x4C, 0x8D, 0xA3, 0xE8, 0x01, 0x00, 0x00};                                         /* 0x14021F136 */
    static const uint8_t rows3_b[] = {0xC7, 0x44, 0x24, 0x28, 0x03, 0, 0, 0, 0xC7, 0x44, 0x24, 0x20, 0x03, 0, 0, 0};   /* 0x14021F3E2 */
    static const uint8_t rows_b[] = {0x89, 0x54, 0x24, 0x64, 0x44, 0x89, 0x44, 0x24, 0x68, 0x44, 0x89, 0x4C, 0x24, 0x6C};   /* 0x14021F447 */
    static const uint8_t skip_b[] = {0x49, 0x83, 0xFE, 0x03, 0x0F, 0x84};                                              /* 0x14021C002 */
    static const uint8_t text_b[] = {0x46, 0x8B, 0x04, 0xB0, 0xBA, 0x09, 0, 0, 0, 0xB9, 0xA7, 0, 0, 0};               /* 0x14021C00C */
    static const uint8_t pick_b[] = {0x83, 0xF8, 0x01, 0x0F, 0x85, 0x81, 0x01, 0, 0, 0xE9, 0x6B, 0x01, 0, 0};         /* 0x140224156 */
    rs_task_of = rs_task_game;
    rs_server_of = rs_server_game;
    rs_make_window = rs_make_window_game;
    rs_tx = rs_tx_game;
    rs_fade_start = (RsFadeStartFn)RVA(0x140288890);
    rs_fade_done = (RsFadeDoneFn)RVA(0x140288870);
    rs_alive = rp_task_alive;
    rs_ctor_fn = (RsCtorFn)RVA(0x1402200c0);
    rs_reset_edit();
    if (!sp_hooked || !g_cf_room_ok) { elog("room settings: need the spectate room hooks and the One Clan room hooks, NOT installed"); return; }
    if (memcmp(RVA(0x1402200c0), ctor_b, sizeof ctor_b) != 0 || memcmp(RVA(0x140223633), win_size_b, sizeof win_size_b) != 0 ||
        memcmp(RVA(0x14022205c), state19_b, 1) != 0 ||
        *(const int32_t *)(RVA(0x14022205c) + 1) != (int32_t)(RVA(0x140224300) - (RVA(0x14022205c) + 5)) ||
        memcmp(RVA(0x140218ab0), defaults_b, sizeof defaults_b) != 0 ||
        memcmp(RVA(0x14021f136), r12_b, sizeof r12_b) != 0 || memcmp(RVA(0x14021f3e2), rows3_b, sizeof rows3_b) != 0 ||
        memcmp(RVA(0x14021c002), skip_b, sizeof skip_b) != 0) {
        elog("room settings: the game is not as expected, NOT installed");
        return;
    }
    if (!mid_hook("room settings: create window defaults", RVA(0x140218ba1), defaults_end_b, sizeof defaults_end_b, rs_defaults_cb))
        return;
    rs_info_orig = (SpObjFn)hook("room settings: room state 19", RVA(0x140224300), info_b, sizeof info_b, (void *)rs_info_hook);
    if (!rs_info_orig) return;
    rs_hooked = 1;
    /* the item: pick and text first, the 4th row last (without them it would be an empty row) */
    rs_menu_ok = mid_hook("room settings: side menu pick", RVA(RS_MENU_PICK_AT), pick_b, sizeof pick_b, rs_menu_pick_cb) &&
                 mid_hook("room settings: side menu text", RVA(RS_MENU_TEXT_AT), text_b, sizeof text_b, rs_menu_text_cb) &&
                 rs_patch("side menu item 3 drawn", RVA(RS_MENU_SKIP_IMM), 0x03, 0x40) &&
                 mid_hook("room settings: side menu rows", RVA(RS_MENU_ROWS_AT), rows_b, sizeof rows_b, rs_menu_rows_cb);
    if (df_hooked && rp_overlay) {
        rs_prev_visible = df_ext_visible; rs_prev_ui = df_ext_ui;
        df_ext_visible = rs_ext_visible; df_ext_ui = rs_ext_ui;
        rs_overlay = 1;
    }
    elog("room settings: installed (Room Settings item in the side menu %s, notice line %s)", rs_menu_ok ? "on" : "OFF",
         rs_overlay ? "on" : "OFF");
}

/* ---- self test ------------------------------------------------------------------------------------------------------- */

static uint8_t *t_rs_task, *t_rs_srv, *t_rs_winmem;
static int t_rs_fade_started, t_rs_fade_ok, t_rs_win_alive, t_rs_made, t_rs_txn, t_rs_fight;
static RsMsg t_rs_out[8];
static int t_rs_out_to[8];
static uint8_t *t_rs_task_of(uint8_t *rf) { (void)rf; return t_rs_task; }
static uint8_t *t_rs_server_of(void) { return t_rs_srv; }
static void t_rs_fade_start(int k) { if (k == 7) t_rs_fade_started++; }
static uint8_t t_rs_fade_done(void) { return (uint8_t)t_rs_fade_ok; }
static uint8_t t_rs_alive(void *h) { return (uint8_t)(h == g_rs_win_slot ? t_rs_win_alive : t_rs_fight); }
static int t_rs_tx(uint8_t *rf, int slot, const void *msg, uint32_t size)
{
    (void)rf;
    if (size != sizeof(RsMsg) || t_rs_txn >= 8) return 0;
    memcpy(&t_rs_out[t_rs_txn], msg, size);
    t_rs_out_to[t_rs_txn++] = slot;
    return 1;
}
/* the window as the game makes it: the object, then its init (the defaults + our hook at their end) */
static uint8_t *t_rs_make(uint8_t *rf)
{
    Regs r;
    (void)rf;
    memset(t_rs_winmem, 0, 0x8848);
    *(uint64_t *)(t_rs_winmem + 0xA8) = 0x1234;
    g_rs_win = t_rs_winmem;
    t_rs_made++;
    t_rs_winmem[0x8750] = 1;                    /* room_create_defaults */
    *(int32_t *)(t_rs_winmem + 0x8758) = 4;
    *(int32_t *)(t_rs_winmem + 0x8760) = 180;
    t_rs_winmem[0x8768] = t_rs_winmem[0x8769] = t_rs_winmem[0x876A] = 1;
    g_ex_pick = 0;                              /* exfmt.c's defaults hook */
    memset(&r, 0, sizeof r);
    r.rbx = (uint64_t)t_rs_winmem;
    rs_defaults_cb(&r);
    t_rs_win_alive = 1;
    return t_rs_winmem;
}
static void t_rs_block(uint8_t *b, int comment, int cap, int reg, int time, int dmg, int open, int watch, int replay)
{
    b[0] = 1;
    *(int32_t *)(b + 4) = comment; *(int32_t *)(b + 8) = cap; *(int32_t *)(b + 0xC) = reg;
    *(int32_t *)(b + 0x10) = time; *(int32_t *)(b + 0x14) = dmg;
    b[0x18] = (uint8_t)open; b[0x19] = (uint8_t)watch; b[0x1A] = (uint8_t)replay;
}
static void t_rs_put(uint8_t *rf, int i, int slot, int seat, int owner)
{
    uint8_t *e = *(uint8_t **)(rf + 0x298);
    *(int32_t *)(e + i * 0x18) = 1;
    *(int32_t *)(e + i * 0x18 + 4) = slot;
    *(int32_t *)(e + i * 0x18 + 8) = seat;
    e[i * 0x18 + 0xE] = (uint8_t)owner;
    if (*(int32_t *)(rf + 0x28C) <= i) *(int32_t *)(rf + 0x28C) = i + 1;
}
/* the room screen: state 8 frames (rs_room before the game's handler, the state machine's change) */
static void t_rs_room_frames(uint8_t *rf, int n)
{
    int k;
    for (k = 0; k < n; k++) {
        if (rf[0x124]) {
            *(int32_t *)(rf + 0x120) = *(int32_t *)(rf + 0x118);
            *(int32_t *)(rf + 0x118) = *(int32_t *)(rf + 0x11C);
            *(int32_t *)(rf + 0x128) = 0;
            rf[0x124] = 0;
        } else {
            (*(int32_t *)(rf + 0x128))++;
        }
        if (*(int32_t *)(rf + 0x118) == 8) (void)rs_room(rf, 1);
        else if (*(int32_t *)(rf + 0x118) == RS_FIGHT_STATE) rs_info_hook(rf);
        rs_frame(rf, rf + 0x2F0);
    }
}

static void self_test_roomset(void)
{
    RsRfObjFn task0 = rs_task_of, make0 = rs_make_window;
    RsObjFn srv0 = rs_server_of;
    RsTxFn tx0 = rs_tx;
    RsFadeStartFn fs0 = rs_fade_start;
    RsFadeDoneFn fd0 = rs_fade_done;
    RpAliveFn al0 = rs_alive, ral0 = rp_task_alive;
    SpObjFn info0 = rs_info_orig;
    int ex0 = g_ex_pick, slv0 = g_slv_state, hooked0 = rs_hooked, menu0 = rs_menu_ok;
    uint8_t *menu_rf0 = g_rs_menu_rf, *stack = (uint8_t *)calloc(1, 0x100);
    Regs rg;
    uint8_t **pcl = (uint8_t **)RVA(0x140bfd240), *cl0 = *pcl;
    uint8_t *cl = (uint8_t *)calloc(1, CL_SIZE), *rf = (uint8_t *)calloc(1, 0x6200), *e = (uint8_t *)calloc(RM_SLOTS, 0x18);
    uint8_t *mrf = (uint8_t *)calloc(1, 0x6200), *me = (uint8_t *)calloc(RM_SLOTS, 0x18), *mtask = (uint8_t *)calloc(1, 0x480);
    uint8_t *htask = (uint8_t *)calloc(1, 0x480);
    RsSet a, b;
    RsMsg set_tpl;
    char d[160];
    int ok;
    memset(&set_tpl, 0, sizeof set_tpl);
    elog("room settings self test");
    CHECK(rs_hooked && RVA(0x140224300)[0] == 0xFF && RVA(0x140218ba1)[0] == 0xFF,
          "room settings: room state 19 detoured, the create window's defaults end hooked");
    CHECK(rs_menu_ok && RVA(RS_MENU_ROWS_AT)[0] == 0xFF && RVA(RS_MENU_TEXT_AT)[0] == 0xFF && RVA(RS_MENU_PICK_AT)[0] == 0xFF &&
          RVA(RS_MENU_SKIP_IMM)[0] == 0x40, "room settings: the side menu's rows / text / pick hooked, item 3 no longer skipped");
    t_rs_task = htask;
    t_rs_srv = (uint8_t *)calloc(1, SV_SIZE);
    t_rs_winmem = (uint8_t *)calloc(1, 0x8848);
    if (!cl || !rf || !e || !mrf || !me || !mtask || !htask || !t_rs_srv || !t_rs_winmem || !stack) goto done;

    /* the block */
    t_rs_block(t_rs_task + 0x3F0, 3, 4, 1, 300, 2, 1, 0, 1);
    rs_read_block(t_rs_task + 0x3F0, &a);
    CHECK(a.comment == 3 && a.capacity == 4 && a.reg == 1 && a.time == 300 && a.damage == 2 && a.open == 1 && a.watch == 0 &&
          a.replay == 1, "room settings: the block reads +4 / +8 / +0xC / +0x10 / +0x14 / +0x18..+0x1A");
    b = a; b.capacity = 6; b.reg = 0;
    rs_write_block(t_rs_srv + 0x398, &b, 0);
    CHECK(*(int32_t *)(t_rs_srv + 0x398 + 8) == 0 && *(int32_t *)(t_rs_srv + 0x3A4) == 0 && *(int32_t *)(t_rs_srv + 0x3A8) == 300 &&
          t_rs_srv[0x3B1] == 0 && t_rs_srv[0x398] == 0, "room settings: written without the capacity and the +0 byte (server +0x3A4 regulation, +0x3B1 watch)");
    b = a; b.reg = 1; b.replay = 0;
    CHECK(strcmp(rs_reg_name(&b), "VINTAGE (ONE CLAN)") == 0 && (b.replay = 1, b.extreme = 1, strcmp(rs_reg_name(&b), "EXTREME") == 0) &&
          (b.reg = 0, b.replay = 0, strcmp(rs_reg_name(&b), "STANDARD (SNEAK PREVIEW)") == 0), "room settings: regulation names as the popup's");
    b = a; b.time = 180; b.watch = 1;
    rs_describe(rs_changes(&a, &b), &b, d, sizeof d);
    CHECK(rs_changes(&a, &b) == (RS_CH_TIME | RS_CH_WATCH) && strcmp(d, "Time Limit: 180 s, Private Hands: OFF") == 0,
          "room settings: the notice names what changed");
    b = a; b.extreme = 1;
    CHECK(rs_changes(&a, &b) == RS_CH_REG, "room settings: VINTAGE -> EXTREME is a regulation change");

    /* the host's room */
    rs_task_of = t_rs_task_of; rs_server_of = t_rs_server_of; rs_make_window = t_rs_make; rs_tx = t_rs_tx;
    rs_fade_start = t_rs_fade_start; rs_fade_done = t_rs_fade_done; rs_alive = t_rs_alive; rp_task_alive = t_rs_alive;
    rs_info_orig = NULL;
    rs_hooked = 1; rs_menu_ok = 1;
    g_slv_state = SLV_IDLE;
    *pcl = cl;
    *(void **)rf = (void *)RVA(0x1407c25d0);
    rf[0x268] = 1; rf[0x1B1] = 1;               /* host and owner */
    *(int32_t *)(rf + 0x278) = 0;
    *(uint8_t **)(rf + 0x298) = e;
    t_rs_put(rf, 0, 0, 0, 1);                  /* me (slot 0), Kai (slot 2), Ren (slot 3) at seat 0 */
    t_rs_put(rf, 1, 2, 0, 0);
    t_rs_put(rf, 2, 3, 0, 0);
    *(int32_t *)(rf + 0x118) = 8; *(int32_t *)(rf + 0x128) = 5;
    t_rs_block(t_rs_task + 0x3F0, 0, 4, 0, 180, 0, 1, 1, 1);   /* STANDARD, 180 s, open */
    t_rs_block(cl + 0x188, 0, 4, 0, 180, 0, 1, 1, 1);
    t_rs_block(t_rs_srv + 0x398, 0, 4, 0, 180, 0, 1, 1, 1);
    g_ex_pick = 0; g_rs_seq = 0; t_rs_txn = 0; t_rs_fade_started = 0; t_rs_fade_ok = 0; t_rs_made = 0; t_rs_fight = 0;
    rs_reset_edit(); g_rs_rf = NULL;
    /* the side menu: 4 rows for the host's room (room_tables_setup), item 3's text, its pick */
    g_rs_menu_rf = NULL;
    memset(&rg, 0, sizeof rg);
    rg.r12 = (uint64_t)(rf + 0x1E8); rg.rsp = (uint64_t)stack;
    *(int32_t *)(stack + 0x20) = 3; *(int32_t *)(stack + 0x28) = 3; *(int32_t *)(stack + 0x54) = 3 * 62;
    rs_menu_rows_cb(&rg);
    CHECK(*(int32_t *)(stack + 0x20) == 4 && *(int32_t *)(stack + 0x28) == 4 && *(int32_t *)(stack + 0x54) == 4 * 62 &&
          g_rs_menu_rf == rf, "room settings: the host's side menu gets 4 rows (view 4 rows high)");
    memset(&rg, 0, sizeof rg);
    rg.r14 = 3;
    rs_menu_text_cb(&rg);
    CHECK(rg.rax == (uint64_t)g_rs_menu_text && rg.resume == (uint64_t)RVA(0x14021c01f), "room settings: item 3 reads Room Settings");
    rg.r14 = 2; rg.rax = 0; rg.resume = 0;
    rs_menu_text_cb(&rg);
    CHECK(rg.rax == 0 && rg.resume == 0, "room settings: items 0-2 keep the game's texts");
    memset(&rg, 0, sizeof rg);
    rg.rdi = (uint64_t)rf; rg.rax = 1;
    InterlockedExchange(&g_rs_req, -1);
    rs_menu_pick_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x1402242cf) && g_rs_req == -1, "room settings: item 2 is still Disband");
    t_rs_room_frames(rf, 1);
    rm_member(cl, 0)[0x4C] = 1;                 /* the client's member table: me, Kai, Ren present (v10.6.106: rm_member) */
    rm_member(cl, 2)[0x4C] = 1; strcpy_s((char *)rm_member(cl, 2) + 4, 0x40, "Kai");
    rm_member(cl, 3)[0x4C] = 1; strcpy_s((char *)rm_member(cl, 3) + 4, 0x40, "Ren");
    {
        RsMsg h;
        memset(&h, 0, sizeof h);
        h.magic = RS_MAGIC; h.type = RS_HELLO; h.from = 2; h.len = (uint16_t)(sizeof h - 8);
        rs_on_msg(rf, rf + 0x2F0, (const uint8_t *)&h, sizeof h);   /* Kai's engine follows; Ren's is older */
        InterlockedExchange(&g_rs_req, 1);
        t_rs_room_frames(rf, 2);
        CHECK(g_rs_phase == RS_IDLE && t_rs_fade_started == 0 && strstr(g_rs_view.notice, "Ren's game") != NULL,
              "room settings: refused while a member's engine never said HELLO (an older engine), naming them");
        h.from = 3;
        rs_on_msg(rf, rf + 0x2F0, (const uint8_t *)&h, sizeof h);
        CHECK(g_rs_cap_at[2] && g_rs_cap_at[3], "room settings: HELLOs from both members noted");
    }

    *(int32_t *)(rf + 0x2AC) = 1;               /* seated: refused */
    InterlockedExchange(&g_rs_req, 1);
    t_rs_room_frames(rf, 2);
    CHECK(g_rs_phase == RS_IDLE && t_rs_fade_started == 0 && strstr(g_rs_view.notice, "Leave your table") != NULL,
          "room settings: not while the host sits at a table");
    *(int32_t *)(rf + 0x2AC) = 0;
    t_rs_put(rf, 1, 2, 3, 0); t_rs_put(rf, 2, 3, 4, 0);    /* Kai and Ren at table 2 */
    InterlockedExchange(&g_rs_req, 1);
    t_rs_room_frames(rf, 2);
    CHECK(g_rs_phase == RS_IDLE && strstr(g_rs_view.notice, "table 2") != NULL, "room settings: not while a table has both seats taken");
    t_rs_put(rf, 2, 3, 0, 0);                  /* Ren stands up: Kai waits alone at seat 3 */
    g_slv_state = SLV_ASK;
    InterlockedExchange(&g_rs_req, 1);
    t_rs_room_frames(rf, 2);
    CHECK(g_rs_phase == RS_IDLE && strstr(g_rs_view.notice, "Sneak Preview") != NULL, "room settings: not during a Sneak Preview vote");
    g_slv_state = SLV_IDLE;

    /* open (picked in the side menu): fade, state 19, the window with the room's settings */
    memset(&rg, 0, sizeof rg);
    rg.rdi = (uint64_t)rf; rg.rax = 2;
    rs_menu_pick_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x1402242e0) && g_rs_req == 1, "room settings: item 3 picked = the settings request");
    t_rs_room_frames(rf, 3);
    CHECK(g_rs_phase == RS_FADE && t_rs_fade_started == 1 && *(int32_t *)(rf + 0x118) == 8 && g_ex_room_hold == 0,
          "room settings: a lone waiting player is fine: the screen fades out, the lobby key is held");
    t_rs_fade_ok = 1;
    t_rs_room_frames(rf, 3);
    CHECK(g_rs_phase == RS_OPEN && *(int32_t *)(rf + 0x118) == RS_FIGHT_STATE && t_rs_made == 1 && g_rs_prefilled &&
          *(int32_t *)(t_rs_winmem + 0x8760) == 180 && *(int32_t *)(t_rs_winmem + 0x8758) == 4 && t_rs_winmem[0x876A] == 1,
          "room settings: state 19 opens the create window with the room's settings (capacity too)");
    /* the host picks EXTREME, 300 s, 2 damage, private, Private Hands ON, capacity 6 */
    *(int32_t *)(t_rs_winmem + 0x875C) = 1; t_rs_winmem[0x876A] = 1; g_ex_pick = 1;
    *(int32_t *)(t_rs_winmem + 0x8760) = 300; *(int32_t *)(t_rs_winmem + 0x8764) = 2;
    t_rs_winmem[0x8768] = 0; t_rs_winmem[0x8769] = 0; *(int32_t *)(t_rs_winmem + 0x8758) = 6;
    t_rs_room_frames(rf, 2);
    CHECK(g_ex_room_hold == 0 && g_rs_read && g_rs_edit.time == 300 && g_rs_edit.extreme == 1,
          "room settings: while the window is open the lobby key stays (hold 0), the window's choices are kept");
    t_rs_win_alive = 0;                         /* OK pressed: the window closes itself */
    t_rs_room_frames(rf, 2);
    ok = *(int32_t *)(t_rs_task + 0x3FC) == 1 && *(int32_t *)(t_rs_task + 0x400) == 300 && *(int32_t *)(t_rs_task + 0x404) == 2 &&
         t_rs_task[0x408] == 0 && t_rs_task[0x409] == 0 && *(int32_t *)(t_rs_task + 0x3F8) == 4 &&
         *(int32_t *)(cl + 0x194) == 1 && *(int32_t *)(cl + 0x198) == 300 && *(int32_t *)(t_rs_srv + 0x3A4) == 1 &&
         *(int32_t *)(t_rs_srv + 0x3A8) == 300 && t_rs_srv[0x3B0] == 0 && *(int32_t *)(t_rs_srv + 0x3A0) == 4 &&
         *(int32_t *)(rf + 0x15C) == 1;
    CHECK(ok && g_ex_pick == 1 && g_ex_room_hold == -1 && g_rs_phase == RS_IDLE && *(int32_t *)(rf + 0x118) == 8,
          "room settings: OK -> RoomTask / client / server / room copies changed, capacity kept 4, EXTREME key, back to the room");
    CHECK(t_rs_txn == 2 && t_rs_out_to[0] == 2 && t_rs_out_to[1] == 3 && t_rs_out[0].magic == RS_MAGIC && t_rs_out[0].reg == 1 &&
          t_rs_out[0].time == 300 && t_rs_out[0].extreme == 1 && t_rs_out[0].from == 0 && t_rs_out[0].seq == 1 &&
          t_rs_out[0].changed == (RS_CH_REG | RS_CH_TIME | RS_CH_DMG | RS_CH_OPEN | RS_CH_WATCH),
          "room settings: the SET goes to both other members");
    CHECK(strstr(g_rs_view.notice, "EXTREME") != NULL && strstr(g_rs_view.notice, "Capacity stays 4") != NULL,
          "room settings: the host's line says what changed and that the capacity stays");

    /* cancel: nothing changes, the EXTREME pick is the room's again */
    t_rs_txn = 0;
    InterlockedExchange(&g_rs_req, 1);
    t_rs_room_frames(rf, 3);
    t_rs_room_frames(rf, 3);
    CHECK(g_rs_phase == RS_OPEN && g_ex_pick == 1 && *(int32_t *)(t_rs_winmem + 0x875C) == 1 && g_rs_before.extreme == 1,
          "room settings: the window opens on EXTREME again");
    *(int32_t *)(t_rs_winmem + 0x875C) = 0; g_ex_pick = 0;   /* picks STANDARD ... */
    t_rs_winmem[0x87B0] = 1;                    /* ... then cancels */
    t_rs_room_frames(rf, 1);
    t_rs_win_alive = 0;
    t_rs_room_frames(rf, 2);
    CHECK(*(int32_t *)(t_rs_task + 0x3FC) == 1 && g_ex_pick == 1 && t_rs_txn == 0 && *(int32_t *)(rf + 0x118) == 8,
          "room settings: cancel changes nothing (EXTREME stays)");

    /* D SKILL STANDARD is not taken; someone sat down at both seats of a table meanwhile = refused */
    InterlockedExchange(&g_rs_req, 1);
    t_rs_room_frames(rf, 6);
    *(int32_t *)(t_rs_winmem + 0x875C) = 2; g_ex_pick = 0; *(int32_t *)(t_rs_winmem + 0x8760) = 120;
    t_rs_room_frames(rf, 1);
    t_rs_win_alive = 0;
    t_rs_room_frames(rf, 2);
    CHECK(*(int32_t *)(t_rs_task + 0x3FC) == 1 && *(int32_t *)(t_rs_task + 0x400) == 120 && g_ex_pick == 1 && t_rs_txn == 2 &&
          t_rs_out[0].reg == 1 && t_rs_out[0].seq == 2 && strstr(g_rs_view.notice, "D SKILL") != NULL,
          "room settings: a switch to D SKILL STANDARD keeps the regulation, the time limit still changes");
    set_tpl = t_rs_out[0];
    t_rs_txn = 0;
    InterlockedExchange(&g_rs_req, 1);
    t_rs_room_frames(rf, 6);
    *(int32_t *)(t_rs_winmem + 0x8764) = 3;
    t_rs_room_frames(rf, 1);
    t_rs_put(rf, 2, 3, 4, 0);                  /* Ren sits across from Kai while the window is open */
    t_rs_win_alive = 0;
    t_rs_room_frames(rf, 2);
    CHECK(*(int32_t *)(t_rs_task + 0x404) == 2 && t_rs_txn == 0 && strstr(g_rs_view.notice, "NOT changed") != NULL,
          "room settings: a fight starting at a table meanwhile = nothing changed");
    t_rs_put(rf, 1, 2, 0, 0); t_rs_put(rf, 2, 3, 0, 0);

    /* a member's room: the host's SET is taken, the room screen re-checks the deck */
    *pcl = cl;                                  /* the member's client (same test buffer) */
    *(void **)mrf = (void *)RVA(0x1407c25d0);
    *(int32_t *)(mrf + 0x278) = 2;
    *(uint8_t **)(mrf + 0x298) = me;
    t_rs_put(mrf, 0, 0, 0, 1);                 /* the host = slot 0 */
    t_rs_put(mrf, 1, 2, 0, 0);
    *(int32_t *)(mrf + 0x118) = 8; *(int32_t *)(mrf + 0x128) = 9;
    t_rs_task = mtask;
    t_rs_block(mtask + 0x3F0, 0, 4, 0, 180, 0, 1, 1, 1);
    t_rs_block(cl + 0x188, 0, 4, 0, 180, 0, 1, 1, 1);
    rs_reset_edit(); g_rs_rf = NULL; g_rs_pending = 0; g_rs_view.notice[0] = 0;
    t_rs_txn = 0;
    t_rs_room_frames(mrf, 1);
    memset(&rg, 0, sizeof rg);
    rg.r12 = (uint64_t)(mrf + 0x1E8); rg.rsp = (uint64_t)stack;
    *(int32_t *)(stack + 0x20) = 3; *(int32_t *)(stack + 0x28) = 3; *(int32_t *)(stack + 0x54) = 3 * 62;
    rs_menu_rows_cb(&rg);
    CHECK(*(int32_t *)(stack + 0x20) == 3 && g_rs_menu_rf == rf, "room settings: a member's side menu keeps 3 rows");
    rg.rdi = (uint64_t)mrf; rg.rax = 2; rg.resume = 0;
    rs_menu_pick_cb(&rg);
    CHECK(g_rs_req == -1 && rg.resume == (uint64_t)RVA(0x1402242e0), "room settings: an item 3 in another room does nothing");
    mrf[0x1B1] = 1;                             /* a D SKILL STANDARD host room: no item */
    *(int32_t *)(mtask + 0x3FC) = 2;
    rs_menu_rows_cb(&rg);
    CHECK(*(int32_t *)(stack + 0x20) == 3 && g_rs_menu_rf == rf, "room settings: a D SKILL STANDARD room keeps 3 rows");
    mrf[0x1B1] = 0;
    *(int32_t *)(mtask + 0x3FC) = 0;
    CHECK(t_rs_txn == 1 && t_rs_out_to[0] == 0 && t_rs_out[0].type == RS_HELLO && t_rs_out[0].from == 2,
          "room settings: a member's engine says HELLO to the owner");
    t_rs_room_frames(mrf, 3);
    CHECK(t_rs_txn == 1, "room settings: not again before 3 s");
    {
        RsMsg m = set_tpl;
        m.from = 3;                             /* not the owner */
        rs_on_msg(mrf, mrf + 0x2F0, (const uint8_t *)&m, sizeof m);
        CHECK(!g_rs_pending, "room settings: a SET from a member who is not the owner is ignored");
        m = set_tpl; m.seq = 5; m.time = 240; m.reg = 1; m.replay = 0;   /* VINTAGE (ONE CLAN), 240 s */
        m.changed = RS_CH_REG | RS_CH_TIME;
        t_rs_fight = 1;                         /* my fight runs: it waits */
        rs_on_msg(mrf, mrf + 0x2F0, (const uint8_t *)&m, sizeof m);
        t_rs_room_frames(mrf, 2);
        CHECK(g_rs_pending && *(int32_t *)(mtask + 0x400) == 180, "room settings: a member in a fight takes it after the fight");
        t_rs_fight = 0;
        t_rs_room_frames(mrf, 1);
        CHECK(!g_rs_pending && *(int32_t *)(mtask + 0x400) == 240 && *(int32_t *)(mtask + 0x3FC) == 1 && mtask[0x40A] == 0 &&
              *(int32_t *)(cl + 0x198) == 240 && *(int32_t *)(mtask + 0x3F8) == 4,
              "room settings: then RoomTask and client copies change (capacity kept)");
        CHECK(strstr(g_rs_view.notice, "VINTAGE (ONE CLAN)") != NULL && strstr(g_rs_view.notice, "240 s") != NULL,
              "room settings: the member's line says what changed");
        t_rs_room_frames(mrf, 2);
        CHECK(*(int32_t *)(mrf + 0x118) == 8 && *(int32_t *)(mrf + 0x128) == 1, "room settings: the room screen started state 8 again");
        m.time = 60;                            /* the same number again = old */
        rs_on_msg(mrf, mrf + 0x2F0, (const uint8_t *)&m, sizeof m);
        CHECK(!g_rs_pending, "room settings: an old SET is ignored");
    }

done:
    *pcl = cl0;
    rs_task_of = task0; rs_server_of = srv0; rs_make_window = make0; rs_tx = tx0;
    rs_fade_start = fs0; rs_fade_done = fd0; rs_alive = al0; rp_task_alive = ral0; rs_info_orig = info0;
    rs_hooked = hooked0; rs_menu_ok = menu0; g_rs_menu_rf = menu_rf0;
    g_ex_pick = ex0; g_slv_state = slv0;
    rs_reset_edit(); g_rs_rf = NULL; g_rs_pending = 0; g_rs_seq = 0; g_rs_seen_seq = 0; g_rs_hello_at = 0;
    memset(g_rs_cap_at, 0, sizeof g_rs_cap_at);
    memset(&g_rs_view, 0, sizeof g_rs_view);
    free(cl); free(rf); free(e); free(mrf); free(me); free(mtask); free(htask);
    free(t_rs_srv); free(t_rs_winmem); free(stack);
    t_rs_task = t_rs_srv = t_rs_winmem = NULL;
}
