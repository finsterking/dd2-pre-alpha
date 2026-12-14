/* ---- v10.6.14 live spectating for Room Fight (#included by vgdd2_engine.c after replay.c) ------------
 *
 * A fight is lockstep: its recording (replay.c: header + FLOW + DECISION / LOSS / END events) rebuilds it.
 * So each fighter's DLL streams its recording, byte for byte as it is written (replay.c keeps a copy in
 * rp_mem), to the room members who are not seated (seat 0), over the room's own network hub, and a
 * waiting member watches it as a local kind-8 fight fed by replay.c's playback, live.
 *
 * Transport: the room hub ("Msger", menu::RoomFight +0x2f0) carries messages of kind 0, which the game
 * never sends or reads. Pump detour 0x1402b6140 (the game calls it once per frame from RoomFight's update
 * tail while the room state < 28, also during the fighters' own fights): after the pump, pop every kind-0
 * message (hub_pop 0x1402b5cd0 with game_alloc, freed through its vtbl[6]) and send what is due
 * (hub_send 0x1402b60b0(hub, 0, data, size, slot), only to live handshaked peers: 0x1402b6000 /
 * 0x1402b7870). A hub message holds at most 990 bytes (more is dropped and resent forever, or overflows
 * the game's send buffer), the receiver reads one message per sender per frame and keeps 32 per kind:
 * so 16-byte header + at most 944 bytes, one chunk per spectator per frame. Messages are reliable and
 * ordered per sender; a popped message has no sender, so the header carries it.
 *   header {u32 "VGSP", u8 type, u8 sender slot, u16 length, u32 session, u32 offset}
 *   BEACON (fighter -> every waiting member, every 90 frames, during the fight and 2 min after it):
 *          {version, my seat, opponent slot, done, turn, decisions, bytes so far}
 *   WANT   (waiting member -> fighter): send me the stream `session` from byte `offset` (also = subscribe)
 *   DATA   (fighter -> subscriber): bytes [offset, offset + length) of the stream
 * Waiting members subscribe to every stream they hear about (a fight is 10-30 KB), keep a buffer per
 * stream, ask again from the first missing byte on a gap or a stall, and save a finished stream to
 * Saved Games\VGDD2\Replays\<date>_Watched.vgr.
 *
 * Watching (menu::RoomFight, a waiting member sits in state 8): the state-8 handler 0x140223f90 is
 * detoured. LIVE FIGHTS panel (top right) while the room idles in state 8 with my seat (+0x2ac) 0; WATCH:
 * fade-out 0x140288890(1), then the handler is skipped; once faded, a FightSetup (ctor 0x140212cf0) is
 * filled by replay.c (both records Net, kind 8, no hub), display options 0x1403589a0, and fight::Fight is
 * created under the room's node with fight_task_create 0x1401c24f0; its handle goes into +0xb80, where
 * the room keeps its own fights: the room draws nothing meanwhile (vf31) and any room error is deferred
 * (+0xed4). RoomFight stays in state 8, so its tail keeps the member list, the owner's broadcasts and the
 * hub pump going. When the fight task is gone: back to state 8 (or 28 after a deferred error). A restart
 * (rewind) builds the fight again in place. The watch catches up at 16x to the newest decision, then plays
 * as the fighters decide; the bar says LIVE.
 * A faster watch (catch-up 16x, 2x / 4x) runs more logic steps per frame; RoomFight's update (detour
 * 0x140221580) then runs only on the frame's first step (game loop app +0x15c = step index), so the
 * room, its owner broadcasts and the hub's per-pump timers keep real time (faster pumping made the
 * socket layer resend and give up on peers in a fraction of the time, and could get members kicked).
 *
 * v10.6.20 the fighters see who watches: a watching member sends WATCH {on, its name} to both fighters of
 * the fight (the stream's `from` and `opp` slots; session = that fighter's own stream when known, else 0)
 * when it starts and then every SP_WATCH_EVERY frames, and {on = 0} when it stops. A fighter keeps the
 * watchers of its current fight (session = its own stream, or 0) and drops one not heard for
 * SP_WATCH_TTL frames or gone from the room. While it fights, the overlay shows "Spectating (X)" under the
 * opponent's avatar; a click opens / closes the list of names.
 */

#define SP_MAGIC    0x50534756u                 /* "VGSP" */
#define SP_CHUNK    944
#define SP_STREAMS  (2 * RM_SLOTS)              /* both fighters of every table stream their side (v10.6.106: 16 slots) */
#define SP_SUBS     RM_SLOTS                    /* v10.6.106: rooms of 16 */
#define SP_ROWS     RP_LIVE_ROWS
enum { SP_BEACON = 1, SP_WANT = 2, SP_DATA = 3, SP_WATCH = 4 };
#define SP_NAME         14                      /* UTF-16 units, like a flat player record's name (+0x264) */
#define SP_WATCH_EVERY  1000                    /* ms between a watcher's WATCH messages */
#define SP_WATCH_TTL    6000                    /* ms without one before a fighter drops the watcher */

#pragma pack(push, 1)
typedef struct SpHead { uint32_t magic; uint8_t type, from; uint16_t len; uint32_t session, offset; } SpHead;
typedef struct SpBeacon { uint8_t version, seat, opp, done; int32_t turn, decisions; uint32_t total; } SpBeacon;
typedef struct SpWatchMsg { uint8_t version, on, pad[2]; uint16_t name[SP_NAME]; } SpWatchMsg;
#pragma pack(pop)
typedef struct SpMsgData { uint32_t size, pad; void *data; } SpMsgData;

typedef uint8_t (*SpSendFn)(void *hub, uint32_t kind, const void *data, uint32_t size, int32_t slot);
typedef uint8_t (*SpPopFn)(void *hub, int32_t kind, int32_t slot, SpMsgData *out, void *alloc);
typedef uint8_t (*SpSlotFn)(void *hub_or_sock, int32_t slot);
typedef void *(*SpAllocFn)(void);
typedef void (*SpObjFn)(uint8_t *obj);
typedef uint8_t *(*SpTaskCreateFn)(void *tmp, void *node, const char *name, void *setup, void **result);
typedef void (*SpVecDtorFn)(void *p, size_t size, size_t count, void *dtor);
typedef void (*SpCmFlagFn)(void *cm, uint8_t on);
typedef uint8_t (*SpBoolFn)(void);

static SpSendFn sp_send;
static SpPopFn sp_pop;
static SpSlotFn sp_disc, sp_handshaked;
static SpAllocFn sp_alloc;
static SpObjFn sp_pump_orig, sp_state8_orig, sp_setup_ctor, sp_setup_opts;
static SpTaskCreateFn sp_task_create;
static SpVecDtorFn sp_vec_dtor;
static SpCmFlagFn sp_cm_broadcast;
static SpBoolFn sp_fade_done;
static int sp_hooked;
static uint64_t sp_frame_no;

/* a fighter: who gets its stream */
typedef struct SpSub { int active, slot; size_t sent; } SpSub;
static SpSub sp_subs[SP_SUBS];
static uint32_t sp_sub_session;

/* a waiting member: the streams it hears */
typedef struct SpStream {
    int used, from, opp, seat, done, turn, decisions, subscribed, saved;
    uint32_t session, total;
    uint8_t *buf;
    size_t len, cap;
    uint64_t last_beacon, last_rx, last_want;
} SpStream;
static SpStream sp_st[SP_STREAMS];
static int sp_watch_idx = -1;                   /* the stream being watched */
static uint8_t *sp_watch_rf;                    /* the room it was started in */
static uint8_t *sp_st_rf;                       /* the room the streams were heard in */
static int sp_stopping, sp_gone_said;           /* latches: room error stop; "the fighter left" said */
static int sp_test_two_rooms;                   /* self test: both players' rooms in one process */
static SpObjFn sp_room_update_orig;
static volatile int sp_watch;                   /* 0 no, 1 fading out, 2 watching */
static volatile LONG sp_watch_req = -1;
static uint8_t *volatile sp_rf;                 /* the room screen (menu::RoomFight) */
static volatile ULONGLONG sp_rf_tick;
static volatile int sp_rf_idle;                 /* state 8, settled, my seat 0 */
typedef struct SpRow { int idx, ready; char text[96]; } SpRow;
static SpRow sp_rows[SP_ROWS];

/* v10.6.20: a fighter's watchers; a watcher's last announcement */
typedef struct SpWatcher { int used, slot; ULONGLONG last; char name[SP_NAME + 1]; } SpWatcher;
static SpWatcher sp_wl[RM_SLOTS];               /* v10.6.106: up to 16 (was 6) */
static uint32_t sp_wl_session;                  /* the fight (my stream) they were counted for */
static volatile ULONGLONG sp_wl_tick;           /* last pump while I fight in this room: the label may show */
static volatile int sp_wl_open;                 /* the name list is open */
static int sp_told_slot[2] = {-1, -1};          /* the fighters told "I watch" */
static ULONGLONG sp_told_tick;
static int sp_nrows;
static int sp_switch_to = -1;                   /* VIEW: the stream the restarted watch fight plays */
static uint8_t sp_setup_buf[0x680];

/* ---- sending -------------------------------------------------------------------------------------- */

static int sp_my_slot(uint8_t *rf) { int32_t s = *(int32_t *)(rf + 0x278); return s >= 0 && s < rm_slots() ? s : -1; }

static int sp_tx(uint8_t *rf, uint8_t *hub, int slot, uint8_t type, uint32_t session, uint32_t offset, const void *data, size_t len)
{
    uint8_t buf[sizeof(SpHead) + SP_CHUNK];
    SpHead *h = (SpHead *)buf;
    void *sock = *(void **)(hub + 0x80);
    int me = sp_my_slot(rf);
    if (len > SP_CHUNK || slot < 0 || slot >= rm_slots() || slot == me || me < 0 || !sock) return 0;
    if (sp_disc(hub, slot) || !sp_handshaked(sock, slot)) return 0;
    h->magic = SP_MAGIC; h->type = type; h->from = (uint8_t)me; h->len = (uint16_t)len;
    h->session = session; h->offset = offset;
    if (len) memcpy(h + 1, data, len);
    return sp_send(hub, 0, buf, (uint32_t)(sizeof *h + len), slot) != 0;
}

/* a fighter: beacons to the waiting members, one chunk per subscriber per frame */
static void sp_broadcast(uint8_t *rf, uint8_t *hub)
{
    int i;
    if (!rp_mem_len || !rp_mem_session || rp_mem_hub != hub) return;
    if (sp_sub_session != rp_mem_session) { memset(sp_subs, 0, sizeof sp_subs); sp_sub_session = rp_mem_session; }
    if (sp_frame_no % 90 == 0 && (!rp_mem_done || GetTickCount64() - rp_mem_tick < 120000)) {
        SpBeacon b;
        int32_t n = *(int32_t *)(rf + 0x28C);
        uint8_t *e = *(uint8_t **)(rf + 0x298), *g = game();
        b.version = 1;
        b.seat = (uint8_t)*(int32_t *)(rf + 0x2AC);
        b.opp = (uint8_t)rp_mem_opp;
        b.done = (uint8_t)rp_mem_done;
        b.turn = g && !rp_mem_done ? TURN_NO(g) : -1;
        b.decisions = rp_mem_decisions;
        b.total = (uint32_t)rp_mem_len;
        for (i = 0; e && i < n && i < RM_SLOTS; i++) {
            int32_t slot = *(int32_t *)(e + i * 0x18 + 4), seat = *(int32_t *)(e + i * 0x18 + 8);
            if (seat == 0 && slot != rp_mem_opp) sp_tx(rf, hub, slot, SP_BEACON, rp_mem_session, (uint32_t)rp_mem_len, &b, sizeof b);
        }
    }
    for (i = 0; i < SP_SUBS; i++) {
        SpSub *u = &sp_subs[i];
        size_t k;
        if (!u->active) continue;
        if (sp_disc(hub, u->slot)) { u->active = 0; continue; }
        if (u->sent >= rp_mem_len) continue;
        k = rp_mem_len - u->sent;
        if (k > SP_CHUNK) k = SP_CHUNK;
        if (sp_tx(rf, hub, u->slot, SP_DATA, rp_mem_session, (uint32_t)u->sent, rp_mem + u->sent, k)) u->sent += k;
    }
}

static void sp_on_want(const SpHead *h)
{
    int i, freei = -1;
    if (!rp_mem_len || (h->session != rp_mem_session && h->session != 0)) return;
    if (sp_sub_session != rp_mem_session) { memset(sp_subs, 0, sizeof sp_subs); sp_sub_session = rp_mem_session; }
    for (i = 0; i < SP_SUBS; i++) {
        if (sp_subs[i].active && sp_subs[i].slot == h->from) break;
        if (!sp_subs[i].active && freei < 0) freei = i;
    }
    if (i == SP_SUBS) { if (freei < 0) return; i = freei; }
    sp_subs[i].active = 1;
    sp_subs[i].slot = h->from;
    sp_subs[i].sent = h->offset < rp_mem_len ? h->offset : rp_mem_len;
}

/* ---- who watches (v10.6.20) --------------------------------------------------------------------------- */

static void sp_name_text(const uint16_t *w, int n, char *out, size_t len)    /* ASCII, others '?' (the overlay font) */
{
    int i;
    size_t o = 0;
    for (i = 0; i < n && w[i] && o + 1 < len; i++) out[o++] = w[i] >= 0x20 && w[i] < 0x7F ? (char)w[i] : '?';
    out[o] = 0;
}

/* a room member's name by hub slot: the game's network client *(0x140bfd240) (SteamNetworkClient, child of the
   room task, NULL outside rooms) keeps the member table at +0x30f + slot * 0x117 (v10.6.106 bigrooms.c: moved,
   rm_member): +4 char[0x40] UTF-8 name (the save's player name, as the room list shows it), +0x4c present */
static int sp_member_name(uint8_t *rf, int slot, uint16_t *out)
{
    const uint8_t *e = rm_member(*(uint8_t *const *)RVA(0x140bfd240), slot);
    wchar_t w[0x41];
    int n, i;
    (void)rf;
    if (!e || !e[0x4C] || !e[4]) return 0;
    n = MultiByteToWideChar(CP_UTF8, 0, (const char *)e + 4, (int)strnlen((const char *)e + 4, 0x40), w, 0x40);
    if (n <= 0) return 0;
    for (i = 0; i < SP_NAME; i++) out[i] = i < n ? (uint16_t)w[i] : 0;
    return 1;
}
static int (*sp_name_source)(uint8_t *rf, int slot, uint16_t *out) = sp_member_name;   /* tests swap it */
static int sp_pair(int i);

/* my name as the fighters will see it */
static void sp_my_name(uint8_t *rf, uint16_t out[SP_NAME])
{
    int me = sp_my_slot(rf);
    memset(out, 0, SP_NAME * sizeof out[0]);
    if (sp_name_source && me >= 0 && sp_name_source(rf, me, out) && out[0]) return;
    memset(out, 0, SP_NAME * sizeof out[0]);
    if (rp_mem_len >= sizeof(RpHeader) && ((const uint16_t *)(((const RpHeader *)rp_mem)->flat[0] + 0x264))[0]) {
        memcpy(out, ((const RpHeader *)rp_mem)->flat[0] + 0x264, SP_NAME * sizeof out[0]);   /* my last fight's record */
        return;
    }
    {
        char t[16];
        int i;
        _snprintf_s(t, sizeof t, _TRUNCATE, "Player %d", me + 1);
        for (i = 0; t[i] && i < SP_NAME; i++) out[i] = (uint16_t)t[i];
    }
}

/* a watcher: tell both fighters of the watched fight (on = 0: I stopped) */
static void sp_send_watch(uint8_t *rf, uint8_t *hub, int on)
{
    SpWatchMsg w;
    int k;
    memset(&w, 0, sizeof w);
    w.version = 1;
    w.on = (uint8_t)on;
    if (on) {
        const SpStream *s;
        int j;
        if (sp_watch_idx < 0 || sp_watch_idx >= SP_STREAMS) return;
        s = &sp_st[sp_watch_idx];
        j = sp_pair(sp_watch_idx);
        sp_my_name(rf, w.name);
        sp_told_slot[0] = s->from;
        sp_told_slot[1] = s->opp >= 0 && s->opp <= 5 && s->opp != s->from ? s->opp : -1;
        sp_tx(rf, hub, s->from, SP_WATCH, s->session, 0, &w, sizeof w);
        if (sp_told_slot[1] >= 0) sp_tx(rf, hub, sp_told_slot[1], SP_WATCH, j >= 0 ? sp_st[j].session : 0, 0, &w, sizeof w);
        sp_told_tick = GetTickCount64();
        return;
    }
    for (k = 0; k < 2; k++) if (sp_told_slot[k] >= 0) sp_tx(rf, hub, sp_told_slot[k], SP_WATCH, 0, 0, &w, sizeof w);
    sp_told_slot[0] = sp_told_slot[1] = -1;
}

/* a fighter: the list belongs to the fight I am in now (its stream) */
static int sp_fighting(void) { return rp_mem_len && rp_mem_session && !rp_mem_done; }

static void sp_on_watch(uint8_t *hub, const SpHead *h, const SpWatchMsg *w)
{
    int i, freei = -1;
    if (!sp_fighting() || rp_mem_hub != hub || (h->session != rp_mem_session && h->session != 0)) return;
    if (sp_wl_session != rp_mem_session) { memset(sp_wl, 0, sizeof sp_wl); sp_wl_session = rp_mem_session; sp_wl_open = 0; }
    rp_lock_on();
    for (i = 0; i < RM_SLOTS; i++) {
        if (sp_wl[i].used && sp_wl[i].slot == h->from) break;
        if (!sp_wl[i].used && freei < 0) freei = i;
    }
    if (!w->on) { if (i < RM_SLOTS) sp_wl[i].used = 0; rp_lock_off(); return; }
    if (i == RM_SLOTS) i = freei;
    if (i >= 0) {
        sp_wl[i].used = 1;
        sp_wl[i].slot = h->from;
        sp_wl[i].last = GetTickCount64();
        {
            uint16_t nm[SP_NAME];
            memset(nm, 0, sizeof nm);
            if (sp_name_source && sp_name_source(sp_rf, h->from, nm) && nm[0]) sp_name_text(nm, SP_NAME, sp_wl[i].name, sizeof sp_wl[i].name);
            else sp_name_text(w->name, SP_NAME, sp_wl[i].name, sizeof sp_wl[i].name);   /* the name it sent */
        }
        if (!sp_wl[i].name[0]) _snprintf_s(sp_wl[i].name, sizeof sp_wl[i].name, _TRUNCATE, "Player %d", h->from + 1);
    }
    rp_lock_off();
}

/* every pump: a watcher announces itself, a fighter drops stale watchers */
static void sp_watch_tick(uint8_t *rf, uint8_t *hub)
{
    ULONGLONG now = GetTickCount64();
    int i;
    if (sp_watch == 2 && sp_watch_idx >= 0 && rf == sp_watch_rf && (sp_told_slot[0] < 0 || now - sp_told_tick >= SP_WATCH_EVERY))
        sp_send_watch(rf, hub, 1);
    if (!sp_fighting()) { if (sp_wl_session) { rp_lock_on(); memset(sp_wl, 0, sizeof sp_wl); sp_wl_session = 0; rp_lock_off(); } return; }
    if (rp_mem_hub != hub) return;              /* not the room my fight runs in */
    sp_wl_tick = now;
    rp_lock_on();
    if (sp_wl_session != rp_mem_session) { memset(sp_wl, 0, sizeof sp_wl); sp_wl_session = rp_mem_session; sp_wl_open = 0; }
    for (i = 0; i < RM_SLOTS; i++)
        if (sp_wl[i].used && (now - sp_wl[i].last > SP_WATCH_TTL || sp_disc(hub, sp_wl[i].slot))) sp_wl[i].used = 0;
    rp_lock_off();
}

/* ---- receiving (a waiting member) ------------------------------------------------------------------- */

static int sp_ready(const SpStream *s)          /* the header and the FLOW event are here: watchable */
{
    const RpEvHead *e;
    if (s->len < sizeof(RpHeader) + sizeof(RpEvHead) + 64) return 0;
    e = (const RpEvHead *)(s->buf + sizeof(RpHeader));
    return e->type == RP_EV_FLOW && memcmp(s->buf, "VGRP", 4) == 0;
}

static int sp_has_end(const SpStream *s);
static SpStream *sp_find(int from, uint32_t session, int create)
{
    int i, freei = -1, samei = -1;
    for (i = 0; i < SP_STREAMS; i++) {
        SpStream *s = &sp_st[i];
        if (s->used && s->from == from && s->session == session) return s;
        if (s->used && s->from == from && i != sp_watch_idx) samei = i;
        if (!s->used && freei < 0) freei = i;
    }
    if (!create) return NULL;
    i = samei >= 0 ? samei : freei;             /* a fighter's new fight replaces its old one (unless watched) */
    if (i < 0) return NULL;
    free(sp_st[i].buf);
    memset(&sp_st[i], 0, sizeof sp_st[i]);
    sp_st[i].used = 1;
    sp_st[i].from = from;
    sp_st[i].session = session;
    sp_st[i].last_beacon = sp_st[i].last_rx = sp_frame_no;
    return &sp_st[i];
}

static void sp_want(uint8_t *rf, uint8_t *hub, SpStream *s)
{
    if (sp_tx(rf, hub, s->from, SP_WANT, s->session, (uint32_t)s->len, NULL, 0)) {
        s->subscribed = 1;
        s->last_want = sp_frame_no;
    }
}

static void sp_on_beacon(uint8_t *rf, uint8_t *hub, const SpHead *h, const SpBeacon *b)
{
    SpStream *s;
    if (*(int32_t *)(rf + 0x2AC) != 0) return;  /* only waiting members watch */
    if (sp_watch && sp_watch_idx >= 0 && sp_st[sp_watch_idx].from == h->from && sp_st[sp_watch_idx].session != h->session &&
        !sp_has_end(&sp_st[sp_watch_idx]) && !sp_gone_said) {
        sp_gone_said = 1;
        rp_set_status("The fighter has started another fight: this one stops here. Press STOP.");
    }
    s = sp_find(h->from, h->session, 1);
    if (!s) return;
    s->opp = b->opp; s->seat = b->seat; s->done = b->done; s->turn = b->turn; s->decisions = b->decisions;
    s->total = b->total;
    s->last_beacon = sp_frame_no;
    if (!s->subscribed) sp_want(rf, hub, s);
}

static void sp_on_data(uint8_t *rf, uint8_t *hub, const SpHead *h, const uint8_t *data)
{
    SpStream *s = sp_find(h->from, h->session, 0);
    size_t skip, add;
    if (!s) {
        if (*(int32_t *)(rf + 0x2AC) != 0 || !(s = sp_find(h->from, h->session, 1))) return;
        s->subscribed = 1;
    }
    s->last_rx = sp_frame_no;
    if (h->offset > s->len) {                   /* a gap: ask again from the first missing byte */
        if (sp_frame_no > s->last_want + 60) sp_want(rf, hub, s);
        return;
    }
    if (h->offset + (size_t)h->len <= s->len) return;   /* already have it */
    skip = s->len - h->offset;
    add = h->len - skip;
    if (s->len + add > RP_MAX_FILE) return;
    if (s->len + add > s->cap) {
        size_t nc = s->cap * 2 > s->len + add + 8192 ? s->cap * 2 : s->len + add + 8192;
        uint8_t *m = (uint8_t *)realloc(s->buf, nc);
        if (!m) return;
        s->buf = m;
        s->cap = nc;
    }
    memcpy(s->buf + s->len, data + skip, add);
    s->len += add;
    if (s->len > s->total) s->total = (uint32_t)s->len;
    if (sp_watch && sp_watch_idx == (int)(s - sp_st)) rp_live_append(data + skip, add);
}

static void sp_clear_streams(void)
{
    int i;
    for (i = 0; i < SP_STREAMS; i++) {
        if (sp_watch && i == sp_watch_idx) continue;
        free(sp_st[i].buf);
        memset(&sp_st[i], 0, sizeof sp_st[i]);
    }
    rp_lock_on();
    sp_nrows = 0;
    rp_lock_off();
}

/* v10.6.71 (sealed.c): other message families on the room hub, a per-pump callback, and the state-8 input hold */
static void (*sp_ext_msg)(uint8_t *rf, uint8_t *hub, const uint8_t *p, uint32_t n);
static void (*sp_ext_frame)(uint8_t *rf, uint8_t *hub, int connected);
static int (*sp_ext_room)(uint8_t *rf, int idle);      /* 1 = skip the game's state-8 handler (a modal is open) */
/* v10.6.97 roomset.c: room settings after the room is made ('VGRS' messages, per pump, the state-8 frame) */
#define RS_MAGIC 0x53524756u                            /* 'VGRS' */
static void rs_on_msg(uint8_t *rf, uint8_t *hub, const uint8_t *p, uint32_t n);
static void rs_frame(uint8_t *rf, uint8_t *hub);
static int rs_room(uint8_t *rf, int idle);

static void sp_on_msg(uint8_t *rf, uint8_t *hub, const uint8_t *p, uint32_t n)
{
    const SpHead *h = (const SpHead *)p;
    if (n >= 4 && *(const uint32_t *)p == RS_MAGIC) { rs_on_msg(rf, hub, p, n); return; }   /* v10.6.97 roomset.c */
    if (n >= 4 && *(const uint32_t *)p != SP_MAGIC) {  /* v10.6.71: another family ('VGSL' = sealed.c) */
        if (sp_ext_msg) sp_ext_msg(rf, hub, p, n);
        return;
    }
    if (n < sizeof *h || h->magic != SP_MAGIC || sizeof *h + h->len > n || h->from >= rm_slots()) return;
    if (h->type == SP_BEACON && h->len >= sizeof(SpBeacon)) sp_on_beacon(rf, hub, h, (const SpBeacon *)(h + 1));
    else if (h->type == SP_WANT) sp_on_want(h);
    else if (h->type == SP_DATA) sp_on_data(rf, hub, h, (const uint8_t *)(h + 1));
    else if (h->type == SP_WATCH && h->len >= sizeof(SpWatchMsg)) sp_on_watch(hub, h, (const SpWatchMsg *)(h + 1));
}

static void sp_save(SpStream *s)                 /* a finished stream becomes a replay file */
{
    const char *dir = rp_folder();
    char path[MAX_PATH], stamp[32];
    struct tm lt;
    __time64_t t;
    FILE *f = NULL;
    int i;
    s->saved = 1;
    if (!dir || !rp_make_folder(dir) || s->len < sizeof(RpHeader)) return;
    t = ((const RpHeader *)s->buf)->started;
    if (_localtime64_s(&lt, &t) != 0) memset(&lt, 0, sizeof lt);
    _snprintf_s(stamp, sizeof stamp, _TRUNCATE, "%04d%02d%02d-%02d%02d%02d", lt.tm_year + 1900, lt.tm_mon + 1, lt.tm_mday,
                lt.tm_hour, lt.tm_min, lt.tm_sec);
    for (i = 0; i < 20; i++) {
        if (i) _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s%s_Watched-%d.vgr", dir, stamp, i + 1);
        else _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s%s_Watched.vgr", dir, stamp);
        if (GetFileAttributesA(path) == INVALID_FILE_ATTRIBUTES) break;
    }
    if (fopen_s(&f, path, "wb") != 0 || !f) return;
    fwrite(s->buf, 1, s->len, f);
    fclose(f);
    elog("spectate: saved %s (%zu bytes)", path, s->len);
}

static int sp_has_end(const SpStream *s)        /* the last event is END */
{
    size_t pos = sizeof(RpHeader);
    int end = 0;
    while (pos + sizeof(RpEvHead) <= s->len) {
        const RpEvHead *e = (const RpEvHead *)(s->buf + pos);
        if (pos + sizeof *e + e->size > s->len) break;
        end = e->type == RP_EV_END;
        pos += sizeof *e + e->size;
    }
    return end;
}

static const RpHeader *sp_hdr(const SpStream *s)
{
    return s->used && s->len >= sizeof(RpHeader) && memcmp(s->buf, "VGRP", 4) == 0 ? (const RpHeader *)s->buf : NULL;
}

/* the other fighter's stream of the same fight: each records itself as slot 0, so the two name each other as
   the opponent and their headers hold the same two players crosswise (RNG seeds and decks) */
static int sp_pair(int i)
{
    const RpHeader *a, *b;
    int j;
    if (i < 0 || i >= SP_STREAMS || !(a = sp_hdr(&sp_st[i]))) return -1;
    for (j = 0; j < SP_STREAMS; j++) {
        if (j == i || !(b = sp_hdr(&sp_st[j]))) continue;
        if (sp_st[j].from != sp_st[i].opp || sp_st[j].opp != sp_st[i].from) continue;
        if (memcmp(a->rng[0], b->rng[1], sizeof a->rng[0]) || memcmp(a->rng[1], b->rng[0], sizeof a->rng[1])) continue;
        if (memcmp(a->flat[0] + 0x10, b->flat[1] + 0x10, 0x118) || memcmp(a->flat[1] + 0x10, b->flat[0] + 0x10, 0x118)) continue;
        return j;
    }
    return -1;
}

static void sp_rows_update(void)
{
    SpRow rows[SP_ROWS];
    int i, j, n = 0, listed[SP_STREAMS];
    memset(rows, 0, sizeof rows);
    memset(listed, 0, sizeof listed);
    for (i = 0; i < SP_STREAMS && n < SP_ROWS; i++) {
        SpStream *s = &sp_st[i];
        char a[32] = "...", b[32] = "...", where[16] = "";
        int pick = i;
        if (!s->used || !s->subscribed || listed[i]) continue;
        j = sp_pair(i);                         /* one row per fight: the lower seat's side first */
        if (j >= 0) {
            listed[j] = 1;
            if (sp_st[j].subscribed && (sp_st[j].seat < s->seat || !sp_ready(s)) && sp_ready(&sp_st[j])) pick = j;
        }
        s = &sp_st[pick];
        if (sp_hdr(s)) {
            rp_name_of(((const RpHeader *)s->buf)->flat[0], 0, a, sizeof a);
            rp_name_of(((const RpHeader *)s->buf)->flat[1], 1, b, sizeof b);
        }
        if (s->seat > 0) _snprintf_s(where, sizeof where, _TRUNCATE, "Table %d:  ", (s->seat + 1) / 2);
        rows[n].idx = pick;
        rows[n].ready = sp_ready(s);
        if (!rows[n].ready) _snprintf_s(rows[n].text, sizeof rows[n].text, _TRUNCATE, "%s%s vs %s   starting...", where, a, b);
        else if (s->done) _snprintf_s(rows[n].text, sizeof rows[n].text, _TRUNCATE, "%s%s vs %s   finished", where, a, b);
        else _snprintf_s(rows[n].text, sizeof rows[n].text, _TRUNCATE, "%s%s vs %s   turn %d", where, a, b, s->turn > 0 ? s->turn : 1);
        if (ph_private && rows[n].ready && !s->done)   /* v10.6.61 */
            strncat_s(rows[n].text, sizeof rows[n].text, "   hands hidden", _TRUNCATE);
        n++;
    }
    rp_lock_on();
    memcpy(sp_rows, rows, sizeof rows);
    sp_nrows = n;
    rp_lock_off();
}

/* subscriptions that stalled ask again; finished streams are saved; old ones go */
static void sp_receiver_tick(uint8_t *rf, uint8_t *hub)
{
    int i;
    if (sp_watch == 2 && sp_watch_idx >= 0 && !sp_gone_said && sp_disc(hub, sp_st[sp_watch_idx].from) &&
        !sp_has_end(&sp_st[sp_watch_idx])) {
        sp_gone_said = 1;
        rp_set_status("The fighter left the room: the fight stops here. Press STOP.");
    }
    for (i = 0; i < SP_STREAMS; i++) {
        SpStream *s = &sp_st[i];
        if (!s->used) continue;
        if (s->subscribed && (s->len < s->total || !s->done) && sp_frame_no > s->last_rx + 180 && sp_frame_no > s->last_want + 180)
            sp_want(rf, hub, s);
        if (s->subscribed && s->done && !s->saved && s->len >= s->total && sp_has_end(s)) sp_save(s);
        if (i != sp_watch_idx && sp_frame_no > s->last_beacon + 36000 && sp_frame_no > s->last_rx + 36000) {
            free(s->buf);
            memset(s, 0, sizeof *s);
        }
    }
    if (sp_frame_no % 15 == 0) sp_rows_update();
    {
        int j = sp_watch == 2 && sp_watch_idx >= 0 && sp_switch_to < 0 ? sp_pair(sp_watch_idx) : -1;
        rp_sp_can_view = j >= 0 && sp_ready(&sp_st[j]);
    }
}

/* after the hub pump of the room this client is in (game thread, once per frame) */
static void sp_frame(uint8_t *rf, uint8_t *hub)
{
    SpMsgData m;
    void *a;
    int guard = 0;
    sp_frame_no++;
    if (!sp_test_two_rooms && (rf != sp_st_rf || *(int32_t *)(rf + 0x118) < 8)) { sp_clear_streams(); sp_st_rf = rf; }   /* another room */
    if (sp_watch == 1 && (rf != sp_watch_rf || *(int32_t *)(rf + 0x118) != 8 || (rf[0x124] && *(int32_t *)(rf + 0x11C) != 8))) {
        elog("spectate: the room moved on during the fade-out: watch dropped");
        sp_watch = 0; sp_watch_idx = -1; sp_watch_rf = NULL;
        sp_switch_to = -1; rp_sp_can_view = 0;
        rp_reset("watch dropped");
    }
    if (!*(void **)(hub + 0x80)) { sp_clear_streams(); return; }   /* no socket */
    a = sp_alloc();
    while (guard++ < 64 && sp_pop(hub, 0, -1, &m, a)) {
        if (!m.data) continue;
        GUARDED("spectate message", sp_on_msg(rf, hub, (const uint8_t *)m.data, m.size));
        ((void (*)(void *, void *, int))(*(void ***)a)[6])(a, m.data, 0);
    }
    if (sp_ext_frame) GUARDED("sealed room", sp_ext_frame(rf, hub, *(int32_t *)(hub + 0x488) == 1));
    GUARDED("room settings", rs_frame(rf, hub));      /* v10.6.97 roomset.c */
    if (*(int32_t *)(hub + 0x488) != 1) return; /* not connected */
    sp_broadcast(rf, hub);
    sp_receiver_tick(rf, hub);
    sp_watch_tick(rf, hub);
    if (sp_frame_no % 30 == 0) GUARDED("private hands", ph_refresh());   /* v10.6.61: the room's Private Hands setting */
}

static void sp_pump_hook(uint8_t *hub)
{
    uint8_t *rf = sp_rf;
    sp_pump_orig(hub);
    GUARDED("net watch", ng_pump_watch(hub));      /* v10.6.15 netguard.c: link state / resend log */
    if (rf && hub == rf + 0x2F0 && *(void **)rf == (void *)RVA(0x1407c25d0)) GUARDED("spectate", sp_frame(rf, hub));
}

/* ---- watching (menu::RoomFight state 8) --------------------------------------------------------------- */

static int sp_room_ok(uint8_t *rf)              /* nothing else going on in the room */
{
    return *(int32_t *)(rf + 0x210) == 3 && !rf[0xED4] && !rf[0xED5] && *(int32_t *)(rf + 0x778) != 3 &&
           !rp_task_alive(rf + 0xB80) && !rp_task_alive(rf + 0x5CC8) && !rp_task_alive(rf + 0x5CE0) && !rp_task_alive(rf + 0x5CF8);
}

/* a loaded stream this game can play: this exe, the two records on different sides, the fight begun */
static int sp_playable(const RpReplay *r)
{
    int32_t s0 = *(const int32_t *)r->h.flat[0], s1 = *(const int32_t *)r->h.flat[1];
    return r->first_flow && r->h.exe_stamp == EXE_TIMESTAMP && s0 != s1 && (uint32_t)s0 <= 1 && (uint32_t)s1 <= 1;
}

/* the chosen stream as the replay to play: rp is a live copy that grows with the stream */
static int sp_start(int idx)
{
    SpStream *s;
    char why[160];
    if (idx < 0 || idx >= SP_STREAMS) return 0;
    sp_switch_to = -1;
    rp_sp_can_view = 0;
    s = &sp_st[idx];
    if (!s->used || !sp_ready(s)) return 0;
    rp_reset("live watch");
    if (!rp_load_mem(s->buf, s->len, &rp, why, sizeof why) || !rp.first_flow) {
        char msg[200];
        _snprintf_s(msg, sizeof msg, _TRUNCATE, "Cannot watch: %s.", why);
        rp_set_status(msg);
        rp_free(&rp);
        return 0;
    }
    if (!sp_playable(&rp)) {
        rp_set_status("Cannot watch this fight.");
        rp_free(&rp);
        return 0;
    }
    rp_live = 1;
    rp_menu = NULL;
    rp_cur = rp_done = 0;
    memset(rp_turn_first, 0xFF, sizeof rp_turn_first);
    sp_watch_idx = idx;
    sp_stopping = sp_gone_said = 0;
    GUARDED("private hands", ph_refresh());    /* v10.6.61 */
    if (!rp.has_end) {
        rp_seek_start(NULL, 3, 0, 1, 1);        /* catch up at 16x to the newest decision, then play */
        rp_rewinding = 1;
        rp_set_status(ph_private ? "Catching up... (Private Hands: hand cards are hidden)" : "Catching up...");
    } else {
        rp_set_status(ph_private ? "Private Hands: hand cards are hidden." : "");   /* already over: from the start */
    }
    elog("spectate: watching stream %08x from slot %d (%zu bytes, %d decisions so far)", s->session, s->from, s->len, rp.decisions);
    return 1;
}

/* VIEW (game thread, from replay.c's commands): the watch fight ends and is built again from the other
   fighter's stream (sp_room_frame), then it seeks to the same decision: both streams hold the same
   decisions in the same order, only the slots are the other way round */
static int sp_switch_view(uint8_t *g)
{
    int j, kind, target = 0, play = !rp_paused;
    if (sp_watch != 2 || sp_watch_idx < 0 || rp_mode != RP_PLAYING || !rp_live || sp_switch_to >= 0) return 0;
    j = sp_pair(sp_watch_idx);
    if (j < 0 || !sp_ready(&sp_st[j])) { rp_set_status("The other fighter's view is not here yet."); return 0; }
    if (rp_done >= rp.decisions) kind = 3;       /* at the live edge: stay there */
    else { kind = 1; target = rp_done; }        /* checked against the other stream when it is loaded */
    sp_switch_to = j;
    rp_restart(g, kind, target, 1, play, "Switching view...");
    if (rp_mode != RP_RESTARTING) { sp_switch_to = -1; return 0; }
    rp_sp_can_view = 0;
    elog("spectate: view -> stream %08x from slot %d (seek kind %d to %d)", sp_st[j].session, sp_st[j].from, kind, target);
    return 1;
}

/* the restarted watch fight is gone: the other stream becomes the replay (the same turn starts) */
static void sp_apply_switch(void)
{
    RpReplay nr;
    char why[160];
    int j = sp_switch_to;
    sp_switch_to = -1;
    if (j < 0 || j >= SP_STREAMS || !sp_st[j].used) return;
    if (!rp_load_mem(sp_st[j].buf, sp_st[j].len, &nr, why, sizeof why) || !sp_playable(&nr)) {
        rp_free(&nr);
        rp_set_status("Cannot switch the view: the other side's stream is not usable.");
        return;
    }
    rp_free(&rp);
    rp = nr;
    sp_watch_idx = j;
    sp_gone_said = 0;
    if (rp_rs_kind == 1 && rp_rs_target > rp.decisions) {  /* that side is not this far yet */
        if (rp.has_end) rp_rs_target = rp.decisions;
        else { rp_rs_kind = 3; rp_rs_target = 0; }
    }
    if (rp_rs_kind == 3 && rp.has_end) { rp_rs_kind = 1; rp_rs_target = rp.decisions; }   /* over meanwhile */
}

static int sp_launch(uint8_t *rf)
{
    uint8_t *setup = sp_setup_buf, tmp[0x100], *f;
    void *result = NULL, **impl;
    memset(tmp, 0, sizeof tmp);
    sp_setup_ctor(setup);
    rp_fill_setup(setup);
    sp_setup_opts(setup);
    rp_mode = RP_LAUNCHING;                     /* replay.c's fight_setup hook plays it */
    f = sp_task_create(tmp, *(void **)(rf + 0xE8), "Fight", setup, &result);
    impl = *(void ***)(setup + 0x510);
    if (impl) ((void (*)(void *, int))(*(void ***)impl)[4])(impl, (uint8_t *)impl != setup + 0x4D8);
    sp_vec_dtor(setup, 0x268, 2, (void *)RVA(0x1400357e0));
    if (!f) return 0;
    memcpy(rf + 0xB80, f + 0xA8, 8);            /* where the room keeps its own fight: it draws nothing now */
    memcpy(rf + 0xB88, f + 0xB0, 16);
    return 1;
}

static void sp_end_watch(uint8_t *rf)
{
    GUARDED("spectate stop watching", sp_send_watch(rf, rf + 0x2F0, 0));
    memset(rf + 0xB80, 0, 0x18);
    sp_watch = 0;
    sp_watch_idx = -1;
    sp_watch_rf = NULL;
    sp_stopping = sp_gone_said = 0;
    sp_switch_to = -1;
    rp_sp_can_view = 0;
    rp_reset("back in the room");
    if (rf[0xED4]) { sp_cm_broadcast(rf + 0x1E8, 1); *(int32_t *)(rf + 0x11C) = 0x1C; }   /* a deferred room error */
    else *(int32_t *)(rf + 0x11C) = 8;          /* state 8 again: it fades back in by itself */
    rf[0x124] = 1;
}

/* 1 = run the game's state-8 handler this frame */
static int sp_room_frame(uint8_t *rf)
{
    LONG req;
    sp_rf = rf;
    sp_rf_tick = GetTickCount64();
    if (sp_watch && rf != sp_watch_rf) {        /* left over from another room */
        sp_watch = 0; sp_watch_idx = -1; sp_watch_rf = NULL;
        sp_switch_to = -1; rp_sp_can_view = 0;
        rp_reset("watch from another room");
    }
    sp_rf_idle = sp_watch == 0 && !rf[0x124] && *(int32_t *)(rf + 0x128) > 0 && *(int32_t *)(rf + 0x2AC) == 0 && sp_room_ok(rf);
    if (sp_watch == 0) {
        int rs_skip = 0;                        /* v10.6.97 roomset.c: its fade / window holds the room first */
        GUARDED("room settings", rs_skip = rs_room(rf, sp_rf_idle));
        if (rs_skip) return 0;
        req = InterlockedExchange(&sp_watch_req, -1);
        if (req >= 0 && sp_rf_idle && rp_mode == RP_OFF && sp_start((int)req)) {
            rp_fade_out(1);
            sp_watch = 1;
            sp_watch_rf = rf;
            sp_rf_idle = 0;
            return 0;
        }
        if (sp_ext_room) {                      /* v10.6.71 sealed.c: its picker / prompt holds the room's input */
            int skip = 0;
            GUARDED("sealed room", skip = sp_ext_room(rf, sp_rf_idle));
            if (skip) return 0;
        }
        return 1;
    }
    if (sp_watch == 1) {                        /* the screen goes dark; the handler would fade it back in */
        if (!sp_fade_done()) return 0;
        if (!sp_launch(rf)) { elog("spectate: the watch fight could not be created"); sp_end_watch(rf); return 0; }
        sp_watch = 2;
        return 0;
    }
    if (rp_mode == RP_PLAYING && game()) {
        rp_tick(game());
        if ((rf[0xED4] || *(int32_t *)(rf + 0x778) == 3) && !sp_stopping) {
            sp_stopping = 1;
            rp_stop = 1;
            rp_set_status("The room closed: stopping.");
        }
    }
    if (rp_task_alive(rf + 0xB80)) return 0;
    if (rp_mode == RP_RESTARTING) {             /* rewind (or VIEW: the other stream), in place */
        memset(rf + 0xB80, 0, 0x18);
        if (sp_switch_to >= 0) sp_apply_switch();
        rp_rearm_state();
        if (!sp_launch(rf)) sp_end_watch(rf);
        return 0;
    }
    sp_end_watch(rf);
    return 0;
}

static void sp_room_update_hook(uint8_t *rf)
{
    uint8_t *app = rp_loop_app;
    if (sp_watch && rp_loop_k > 1 && app && *(int32_t *)(app + 0x15C) > 0) return;   /* the frame's extra steps */
    if (!of_net_step()) return;                 /* v10.6.48: an online fight at 90, the room at 60 a second (onlinefps.c) */
    sp_room_update_orig(rf);
    GUARDED("room sounds", rj_room_frame(rf));   /* v10.6.75 roomsound.c: someone joined the room / sat down at my table */
    GUARDED("room tables", rm_room_frame(rf));   /* v10.6.106 bigrooms.c: tables 4-8 scroll into view */
}

static void sp_state8_hook(uint8_t *rf)
{
    int run = 1;
    GUARDED("spectate room", run = sp_room_frame(rf));
    if (run) sp_state8_orig(rf);
}

/* ---- rooms of 2-6 players (v10.6.15) --------------------------------------------------------------------
 * Every network structure of a room has 6 member slots (game server, client, sockets, the hub's per-peer
 * queues, the negotiator, the owner's table broadcast) and the room screen has 3 table rows; the capacity
 * flows unclamped from the creation window to the Steam lobby, the server and the joiners, and tables =
 * capacity / 2. Only the creation window's Capacity popup stops at 4: menu::RoomCreateWin's row popup
 * 0x140219c80, row-1 case 0x14021a215 builds 3 hard-coded items "2" "3" "4" in a list made for 4 (3 + cancel).
 * Mid hook there: the item list grows to 5 numbers + cancel (0x1401f28e0, as the other rows do), the
 * window's MBBString vector +0x87d0 to 5 (0x1401f81f0 / 0x1401f8120), each item made exactly like the game's
 * own ("%d" 0x1407bf8dc -> 0x140c59910 by 0x14003fe60, 0x1403a43f0 -> 0x140c5a110, set 0x1402b9e80, text
 * 0x1402b9e50), r14 = initial cursor (capacity - 2), then the game's tail at 0x14021a4ce adds Cancel and opens
 * the popup. The choice is stored as index + 2 (0x14021a5e9) = 2..6. A fault in here puts the list back and
 * runs the game's own 2-3-4 code.
 * v10.6.106 (bigrooms.c, rooms of up to 16): with the big rooms on the popup lists 2 3 4 5 6 8 12 16 (a WindowSelect
 * popup grows with its items: kept short), and rc_popup_tail (called from clanfmt.c's popup result hook
 * 0x14021a5fc, item = rbx, -1 = cancelled) stores the number picked instead of index + 2; without that hook the
 * list is 2..9 (index + 2 is right). */
static const int g_rc_big[] = {2, 3, 4, 5, 6, 8, 12, 16};
static const int g_rc_cont[] = {2, 3, 4, 5, 6, 7, 8, 9};
static int g_rc_tail_on;                        /* clanfmt.c's popup result hook is in (rc_popup_tail runs) */
static uint8_t *g_rc_win;                       /* the creation window whose Capacity popup is open */
static const int *rc_values(int *n)
{
    if (!g_rm_on) { *n = 5; return g_rc_cont; }
    *n = 8;
    return g_rc_tail_on ? g_rc_big : g_rc_cont;
}
typedef void (*RcListFn)(void *list, int n);
typedef int (*RcPrintFn)(char *dst, const char *fmt, ...);
typedef void (*RcConvFn)(void *dst, int size, const char *src, int z);
typedef void (*RcSetFn)(void *str, void *text);
typedef void *(*RcTextFn)(void *str);
static RcListFn rc_list_realloc, rc_vec_reserve, rc_vec_resize;
static RcPrintFn rc_print;
static RcConvFn rc_conv;
static RcSetFn rc_set;
static RcTextFn rc_text;
static uint8_t *rc_buf, *rc_wbuf;               /* the game's scratch buffers 0x140c59910 / 0x140c5a110 */
static const char *rc_fmt;                      /* "%d" 0x1407bf8dc */
static int rc_hooked;

static void rc_popup_cb(Regs *r)
{
    uint8_t *win = (uint8_t *)r->r15, *list = (uint8_t *)r->rbp - 0x79;
    int32_t *count = (int32_t *)(list + 0xC), entry = *count, cap = 0, i, nv, cur = 0;
    const int *v = rc_values(&nv);
    if (entry < 0 || entry > 4) return;         /* not the fresh list the game expects here: its own code */
    __try {
        cap = *(int32_t *)(win + 0x8758);
        rc_list_realloc(list, entry + nv + 1);  /* the numbers and Cancel */
        rc_vec_reserve(win + 0x87D0, nv);
        rc_vec_resize(win + 0x87D0, nv);
        for (i = 0; i < nv; i++) {
            uint8_t *str = *(uint8_t **)(win + 0x87E8) + i * 0x30, *it;
            void *text;
            if (v[i] <= cap) cur = i;           /* the cursor on the room's number (or the one below it) */
            rc_print((char *)rc_buf, rc_fmt, v[i]);
            rc_conv(rc_wbuf, 0x800, (const char *)rc_buf, 0);
            rc_set(str, rc_wbuf);
            text = rc_text(str);
            it = *(uint8_t **)(list + 0x18) + (size_t)*count * 16;
            memset(it, 0, 16);
            *(void **)(it + 8) = text;
            it[0] = 1;
            (*count)++;
        }
        r->r14 = (uint32_t)cur;
        r->resume = (uint64_t)RVA(0x14021a4ce);
        g_rc_win = win;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        *count = entry;
        r->resume = 0;
        elog("rooms: fault in the capacity popup: the game's own 2-4 list");
    }
}

/* v10.6.106: the Capacity popup's result (room_popup_result_tail 0x14021a5fc via clanfmt.c): the number itself */
static void rc_popup_tail(Regs *r)
{
    uint8_t *win = (uint8_t *)r->r15;
    int it = (int32_t)r->rbx, nv;
    const int *v;
    if (!win || win != g_rc_win) return;
    g_rc_win = NULL;
    v = rc_values(&nv);
    if (it >= 0 && it < nv) *(int32_t *)(win + 0x8758) = v[it];
}

static void install_rooms(void)
{
    static const uint8_t site[] = {0x45, 0x8B, 0xB7, 0x58, 0x87, 0x00, 0x00, 0x41, 0x83, 0xEE, 0x02, 0x48, 0x63, 0x45, 0x93};
    rc_list_realloc = (RcListFn)RVA(0x1401f28e0);
    rc_vec_reserve = (RcListFn)RVA(0x1401f81f0);
    rc_vec_resize = (RcListFn)RVA(0x1401f8120);
    rc_print = (RcPrintFn)RVA(0x14003fe60);
    rc_conv = (RcConvFn)RVA(0x1403a43f0);
    rc_set = (RcSetFn)RVA(0x1402b9e80);
    rc_text = (RcTextFn)RVA(0x1402b9e50);
    rc_buf = RVA(0x140c59910);
    rc_wbuf = RVA(0x140c5a110);
    rc_fmt = (const char *)RVA(0x1407bf8dc);
    if (strcmp(rc_fmt, "%d") != 0) { elog("rooms: the capacity format is not where expected: not hooked"); return; }
    rc_hooked = mid_hook("room capacity", RVA(0x14021a215), site, sizeof site, rc_popup_cb);
}

/* ---- room seats (v10.6.22) ------------------------------------------------------------------------------
 * Taking a seat: room_neg_set_my_seat 0x140203f00 (the room's RoomNegotiator) writes my record's seat (+0x6c)
 * at once and sends code 5 to the owner; the owner applies it and broadcasts every record every 60 ticks
 * (0x1402047d0, type 3); a member applies each record with 0x140204c90, its own too (record slot +4 == my slot
 * +0x38: +0x68 type, +0x6c seat, +0x70 / +0x71). A broadcast the owner sent before my request reached it still
 * has my old seat: applied, it took me off the table at once, and the room's states then stood me up for good
 * (the table handshake fails -> seat 0, e.g. 0x140225108). Now, after I change my seat, my own record from a
 * broadcast is only applied once it shows that seat, or after RS_HOLD_MS (then the owner's word wins, e.g. when
 * it moved me because the seat was taken). */
#define RS_HOLD_MS 3000
typedef void (*RsSeatFn)(uint8_t *rn, int32_t seat);
typedef uint8_t (*RsApplyFn)(uint8_t *rn, const uint8_t *rec);
static RsSeatFn rs_seat_orig;
static RsApplyFn rs_apply_orig;
static uint8_t *rs_rn;                          /* the negotiator I took (or left) a seat in */
static int32_t rs_seat;
static ULONGLONG rs_tick;                       /* when; 0 = nothing pending */
static int rs_held;                             /* older records held back for this seat change */

static void rs_seat_hook(uint8_t *rn, int32_t seat)
{
    rs_rn = rn; rs_seat = seat; rs_tick = GetTickCount64(); rs_held = 0;
    rs_seat_orig(rn, seat);
}

static int rs_hold(uint8_t *rn, const uint8_t *rec)   /* 1 = do not apply this record now */
{
    if (rn != rs_rn || !rs_tick || *(const int32_t *)rec == 0 || *(const int32_t *)(rec + 4) != *(const int32_t *)(rn + 0x38)) return 0;
    if (*(const int32_t *)(rec + 8) == rs_seat) { rs_tick = 0; return 0; }   /* the owner agrees */
    if (GetTickCount64() - rs_tick >= RS_HOLD_MS) {
        elog("room: the owner still has me at seat %d, not %d: its word wins", *(const int32_t *)(rec + 8), rs_seat);
        rs_tick = 0;
        return 0;
    }
    if (!rs_held++) elog("room: an older table broadcast has me at seat %d: kept my seat %d", *(const int32_t *)(rec + 8), rs_seat);
    return 1;
}

static uint8_t rs_apply_hook(uint8_t *rn, const uint8_t *rec)
{
    int hold = 0;
    __try { hold = rs_hold(rn, rec); } __except (EXCEPTION_EXECUTE_HANDLER) { hold = 0; }
    return hold ? 0 : rs_apply_orig(rn, rec);
}

static void install_room_seats(void)
{
    static const uint8_t seat[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x40, 0x89, 0x51, 0x6C, 0x48, 0x8B, 0xD9, 0x85, 0xD2};
    static const uint8_t apply[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7C, 0x24, 0x18};
    static const uint8_t own[] = {0x4C, 0x63, 0x59, 0x4C, 0x44, 0x39, 0x51, 0x38, 0x75};   /* 0x140204cae: movsxd r11,[rcx+0x4c]; cmp [rcx+0x38],r10d; jne */
    if (memcmp(RVA(0x140203f00), seat, sizeof seat) || memcmp(RVA(0x140204c90), apply, sizeof apply) ||
        memcmp(RVA(0x140204cae), own, sizeof own)) {
        elog("room seats: unexpected bytes, NOT installed (seats behave as before)");
        return;
    }
    rs_apply_orig = (RsApplyFn)hook("room seat records", RVA(0x140204c90), apply, sizeof apply, (void *)rs_apply_hook);
    if (rs_apply_orig) rs_seat_orig = (RsSeatFn)hook("room seat change", RVA(0x140203f00), seat, sizeof seat, (void *)rs_seat_hook);
}

/* ---- the LIVE FIGHTS panel (drawn by replay.c's overlay) ------------------------------------------------ */

static int sp_panel_visible(void)
{
    return sp_hooked && rp_overlay && sp_rf && GetTickCount64() - sp_rf_tick < 250 && sp_rf_idle && sp_nrows > 0 && !sp_watch;
}

static void sp_panel_draw(float mx, float my)
{
    SpRow rows[SP_ROWS];
    int i, n;
    float x0 = 1300, x1 = 1904, y0 = 18, y;
    rp_lock_on();
    memcpy(rows, sp_rows, sizeof rows);
    n = sp_nrows;
    rp_lock_off();
    rp_box(x0, y0, x1, y0 + 56 + n * 62, DF_RGBA(26, 30, 42, 235), DF_RGBA(10, 12, 18, 235), 1.4f, DF_RGBA(130, 136, 152, 255));
    df_rect(x0 + 2, y0 + 2, x1 - 2, y0 + 48, DF_RGBA(20, 120, 50, 235), DF_RGBA(8, 60, 24, 235));
    df_text(x0 + 20, y0 + 6, 36, "LIVE FIGHTS", DF_RGBA(255, 255, 255, 255), 0);
    for (i = 0; i < n; i++) {
        y = y0 + 56 + i * 62;
        df_text(x0 + 20, y + 10, 30, rows[i].text, rows[i].ready ? DF_RGBA(235, 238, 245, 255) : DF_RGBA(150, 152, 160, 255), 0);
        rp_button(RP_HIT_LIVE + i, x1 - 170, y + 4, x1 - 14, y + 54, "WATCH", 32, rows[i].ready, 1, mx, my);
    }
}

static void sp_panel_click(int row)
{
    int idx = -1;
    rp_lock_on();
    if (row >= 0 && row < sp_nrows && sp_rows[row].ready) idx = sp_rows[row].idx;
    rp_lock_off();
    if (idx >= 0) InterlockedExchange(&sp_watch_req, idx);
}

/* v10.6.20 a fighter's "Spectating (X)" label under the opponent's avatar (slot 1 = top / far side) */
/* fight::FightStatusUI (FightUI +0x1b8) draws the opponent (side 1) top right: avatar ring 1704..1920 x 0..240,
   thinking panel 1718..1921 x 231..303 (room fights), Final Rush / Burst badge 1802..1970 x 272..359; the field
   under them is free: the label's right edge at x 1914, top y 364, the list opens downward (fight.gtx / fight.txb
   parts, checked on a real frame) */
#define SP_WL_X1  1914.0f
#define SP_WL_Y0  364.0f
typedef uint8_t *(*SpUiChildFn)(uint8_t *ui);
static RpUiGetFn sp_fight_ui_get;               /* 0x1400cab80 */
static SpUiChildFn sp_status_ui_of;             /* 0x1401ad570: FightUI -> FightStatusUI* (+0x1b8) or NULL */
static int sp_hud_shown(uint8_t *g)             /* the game's own fight HUD is up (not hidden for a cut-in) */
{
    uint8_t *ui, *st;
    if (*(uint8_t *)(g + 0x33C4)) return 0;     /* fight_hud_hide 0x14016e660 sets it, show 0x14016e760 clears it */
    if (!sp_fight_ui_get || !sp_status_ui_of) return 1;
    ui = sp_fight_ui_get();
    st = ui ? sp_status_ui_of(ui) : NULL;
    return !st || *(int32_t *)(st + 0x148) != 0;   /* StatusUI draws nothing while +0x148 == 0 */
}
static int sp_wl_count(void)
{
    int i, n = 0;
    for (i = 0; i < RM_SLOTS; i++) n += sp_wl[i].used != 0;
    return n;
}

static int sp_wl_visible(void)
{
    uint8_t *g;
    if (!sp_hooked || !rp_overlay || GetTickCount64() - sp_wl_tick > 500 || !sp_fighting()) return 0;
    g = game();
    return g && *(int32_t *)(g + 0x6A0) != 8 && sp_wl_count() > 0 && sp_hud_shown(g);
}

static void sp_wl_draw(float mx, float my)
{
    char names[RM_SLOTS][SP_NAME + 1], label[48];
    int i, n = 0, open;
    float w, x0, y0 = SP_WL_Y0, x1 = SP_WL_X1, y1, lx0;
    rp_lock_on();
    for (i = 0; i < RM_SLOTS; i++) if (sp_wl[i].used) strcpy_s(names[n++], sizeof names[0], sp_wl[i].name);
    rp_lock_off();
    open = sp_wl_open;
    _snprintf_s(label, sizeof label, _TRUNCATE, "Spectating (%d)  %s", n, open ? "^" : "v");
    w = df_text_w(label, 24) + 28;
    x0 = x1 - w;
    y1 = y0 + 34;
    rp_rect[RP_HIT_WATCHERS][0] = x0; rp_rect[RP_HIT_WATCHERS][1] = y0;
    rp_rect[RP_HIT_WATCHERS][2] = x1; rp_rect[RP_HIT_WATCHERS][3] = y1;
    {
        int hot = rp_in(rp_rect[RP_HIT_WATCHERS], mx, my);
        rp_box(x0, y0, x1, y1, hot ? DF_RGBA(52, 56, 68, 235) : DF_RGBA(26, 30, 42, 220), DF_RGBA(10, 12, 18, 220), 1.2f,
               hot ? DF_RGBA(214, 218, 228, 255) : DF_RGBA(110, 116, 132, 255));
    }
    df_text(x0 + 14, y0 + 4, 24, label, DF_RGBA(235, 238, 245, 255), 0);
    if (!open || !n) return;
    for (i = 0, w = 0; i < n; i++) { float t = df_text_w(names[i], 24); if (t > w) w = t; }
    if (w < x1 - x0 - 28) w = x1 - x0 - 28;
    lx0 = x1 - w - 28;                          /* right-aligned under the label */
    rp_box(lx0, y1 + 4, x1, y1 + 12 + n * 30, DF_RGBA(26, 30, 42, 225), DF_RGBA(10, 12, 18, 225), 1.2f, DF_RGBA(110, 116, 132, 255));
    for (i = 0; i < n; i++) df_text(lx0 + 14, y1 + 8 + i * 30, 24, names[i], DF_RGBA(220, 224, 234, 255), 0);
}

/* the overlay hooks: the room's LIVE FIGHTS panel, or a fighter's watcher label */
static int sp_overlay_visible(void) { return sp_panel_visible() || sp_wl_visible(); }
static void sp_overlay_draw(float mx, float my)
{
    if (sp_panel_visible()) sp_panel_draw(mx, my);
    else if (sp_wl_visible()) sp_wl_draw(mx, my);
}
static void sp_overlay_click(int row)
{
    if (row == -1) { sp_wl_open = !sp_wl_open; return; }
    sp_panel_click(row);
}

/* ReplayPreview(which 4): sample rows for the picture */
static void sp_preview_rows(int on)
{
    static int hooked_was;
    if (on) {
        memset(sp_rows, 0, sizeof sp_rows);
        sp_rows[0].ready = 1; strcpy_s(sp_rows[0].text, sizeof sp_rows[0].text, "Kai vs Aichi   turn 4");
        sp_rows[1].ready = 0; strcpy_s(sp_rows[1].text, sizeof sp_rows[1].text, "Ren vs Misaki   starting...");
        sp_nrows = 2;
        sp_rf = (uint8_t *)1; sp_rf_tick = GetTickCount64(); sp_rf_idle = 1;
        hooked_was = sp_hooked; sp_hooked = 1;
        rp_sp_visible = sp_overlay_visible; rp_sp_draw = sp_overlay_draw;
    } else {
        sp_nrows = 0; sp_rf = NULL; sp_rf_idle = 0; sp_hooked = hooked_was;
        if (!sp_hooked) { rp_sp_visible = NULL; rp_sp_draw = NULL; }
    }
}

/* ---- install ---------------------------------------------------------------------------------------- */

static void install_spectate(void)
{
    static const uint8_t pump_bytes[] = {0x40, 0x55, 0x53, 0x48, 0x8B, 0xEC, 0x48, 0x83, 0xEC, 0x58, 0x48, 0x8B, 0xD9,
                                         0x48, 0x8B, 0x89, 0x80, 0x00, 0x00, 0x00};
    static const uint8_t state8_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t update_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56};
    sp_send = (SpSendFn)RVA(0x1402b60b0);
    sp_pop = (SpPopFn)RVA(0x1402b5cd0);
    sp_disc = (SpSlotFn)RVA(0x1402b6000);
    sp_handshaked = (SpSlotFn)RVA(0x1402b7870);
    sp_alloc = (SpAllocFn)RVA(0x1403a41f0);
    sp_setup_ctor = (SpObjFn)RVA(0x140212cf0);
    sp_setup_opts = (SpObjFn)RVA(0x1403589a0);
    sp_task_create = (SpTaskCreateFn)RVA(0x1401c24f0);
    sp_vec_dtor = (SpVecDtorFn)RVA(0x1405fc76c);
    sp_cm_broadcast = (SpCmFlagFn)RVA(0x140060fa0);
    sp_fade_done = (SpBoolFn)RVA(0x140288870);
    sp_fight_ui_get = (RpUiGetFn)RVA(0x1400cab80);
    sp_status_ui_of = (SpUiChildFn)RVA(0x1401ad570);
    if (!rp_hooked) { elog("spectate: needs the replay hooks, NOT installed"); return; }
    if (memcmp(RVA(0x1402b6140), pump_bytes, sizeof pump_bytes) != 0 || memcmp(RVA(0x140223f90), state8_bytes, sizeof state8_bytes) != 0 ||
        memcmp(RVA(0x140221580), update_bytes, sizeof update_bytes) != 0) {
        elog("spectate: unexpected bytes at a hook site, NOT installed");
        return;
    }
    sp_state8_orig = (SpObjFn)hook("spectate room state 8", RVA(0x140223f90), state8_bytes, sizeof state8_bytes, (void *)sp_state8_hook);
    if (sp_state8_orig) sp_room_update_orig = (SpObjFn)hook("spectate room update", RVA(0x140221580), update_bytes, sizeof update_bytes, (void *)sp_room_update_hook);
    if (sp_room_update_orig) sp_pump_orig = (SpObjFn)hook("spectate hub pump", RVA(0x1402b6140), pump_bytes, sizeof pump_bytes, (void *)sp_pump_hook);
    sp_hooked = sp_state8_orig && sp_room_update_orig && sp_pump_orig;
    install_rooms();
    install_room_seats();
    if (sp_hooked) { rp_sp_visible = sp_overlay_visible; rp_sp_draw = sp_overlay_draw; rp_sp_click = sp_overlay_click; rp_sp_switch = sp_switch_view; }
    elog("spectate: %s", sp_hooked ? "installed" : "INCOMPLETE");
    if (sp_hooked) install_privhands();         /* v10.6.61: room setting Private Hands (privhands.c) */
}

/* ---- self test: two rooms talking through fake hubs ------------------------------------------------------ */

typedef struct TSpMsg { int to; uint32_t n; uint8_t b[1024]; } TSpMsg;
static TSpMsg t_sp_q[512];
static int t_sp_qn, t_sp_drop_nth, t_sp_data_count;
static uint8_t *t_sp_hubA, *t_sp_hubB;
static int t_sp_slotA = 1, t_sp_slotB = 3;
static int t_sp_alive, t_sp_fade, t_sp_created;
static uint8_t t_sp_fight[0x200];

static uint8_t t_sp_send(void *hub, uint32_t kind, const void *data, uint32_t size, int32_t slot)
{
    const SpHead *h = (const SpHead *)data;
    (void)hub;
    if (kind != 0 || size > 990 || t_sp_qn >= 512) return 0;
    if (h->type == SP_DATA && ++t_sp_data_count == t_sp_drop_nth) return 1;   /* "sent", but lost */
    t_sp_q[t_sp_qn].to = slot;
    t_sp_q[t_sp_qn].n = size;
    memcpy(t_sp_q[t_sp_qn].b, data, size);
    t_sp_qn++;
    return 1;
}
static void t_sp_free(void *a, void *p, int z) { (void)a; (void)z; free(p); }
static void *t_sp_alloc_vtbl[8] = {NULL, NULL, NULL, NULL, NULL, NULL, (void *)t_sp_free, NULL};
static void *t_sp_allocator = t_sp_alloc_vtbl;
static void *t_sp_alloc(void) { return &t_sp_allocator; }
static uint8_t t_sp_pop(void *hub, int32_t kind, int32_t slot, SpMsgData *out, void *alloc)
{
    int me = hub == t_sp_hubA ? t_sp_slotA : t_sp_slotB, i;
    (void)kind; (void)slot; (void)alloc;
    for (i = 0; i < t_sp_qn; i++) {
        if (t_sp_q[i].to != me) continue;
        out->size = t_sp_q[i].n;
        out->data = malloc(t_sp_q[i].n);
        if (out->data) memcpy(out->data, t_sp_q[i].b, t_sp_q[i].n);
        memmove(&t_sp_q[i], &t_sp_q[i + 1], (t_sp_qn - i - 1) * sizeof t_sp_q[0]);
        t_sp_qn--;
        return 1;
    }
    return 0;
}
static uint8_t t_sp_disc(void *hub, int32_t slot) { (void)hub; return slot < 0 || slot >= rm_slots(); }
static void t_rs_seat(uint8_t *rn, int32_t seat) { *(int32_t *)(rn + 0x6C) = seat; }
static uint8_t t_rs_apply(uint8_t *rn, const uint8_t *rec)
{
    if (*(const int32_t *)(rec + 4) == *(const int32_t *)(rn + 0x38)) *(int32_t *)(rn + 0x6C) = *(const int32_t *)(rec + 8);
    return 0;
}
static int t_sp_name(uint8_t *rf, int slot, uint16_t *out)
{
    static const char n[] = "Watcher";
    int i;
    (void)rf;
    if (slot == 4) return 0;                    /* not in the member table: the name it sent is used */
    for (i = 0; n[i]; i++) out[i] = (uint16_t)n[i];
    return 1;
}
static uint8_t t_sp_hs(void *sock, int32_t slot) { (void)sock; (void)slot; return 1; }
static uint8_t t_sp_fade_done(void) { return 1; }
static uint8_t t_sp_task_alive(void *h) { (void)h; return (uint8_t)t_sp_alive; }
static void t_sp_noop(uint8_t *p) { (void)p; }
static int t_sp_updates;
static void t_sp_count_update(uint8_t *p) { (void)p; t_sp_updates++; }
static void t_sp_vec_dtor(void *p, size_t a, size_t b, void *c) { (void)p; (void)a; (void)b; (void)c; }
static void t_sp_cm(void *cm, uint8_t on) { (void)cm; (void)on; }
static uint8_t *t_sp_task_create(void *tmp, void *node, const char *name, void *setup, void **result)
{
    (void)tmp; (void)node; (void)name; (void)result;
    t_sp_created++;
    *(int32_t *)((uint8_t *)setup + 0x4D0) == 8 ? (void)0 : (void)(t_sp_created += 100);
    memset(t_sp_fight, 0, sizeof t_sp_fight);
    *(uint64_t *)(t_sp_fight + 0xA8) = 0xF1F1;
    return t_sp_fight;
}

static uint8_t *t_sp_room(int my_slot, int my_seat, const int32_t *others, int nothers)
{
    uint8_t *rf = (uint8_t *)calloc(1, 0x6200), *e = (uint8_t *)calloc(6, 0x18);
    int i;
    if (!rf || !e) { free(rf); free(e); return NULL; }
    *(void **)rf = (void *)RVA(0x1407c25d0);
    *(int32_t *)(rf + 0x278) = my_slot;
    *(int32_t *)(rf + 0x2AC) = my_seat;
    *(int32_t *)(rf + 0x28C) = nothers;
    *(uint8_t **)(rf + 0x298) = e;
    for (i = 0; i < nothers; i++) { *(int32_t *)(e + i * 0x18 + 4) = others[2 * i]; *(int32_t *)(e + i * 0x18 + 8) = others[2 * i + 1]; }
    *(void **)(rf + 0x2F0 + 0x80) = (void *)rf;   /* "a socket" */
    *(int32_t *)(rf + 0x2F0 + 0x488) = 1;          /* connected (= rf + 0x778) */
    *(int32_t *)(rf + 0x210) = 3;                  /* in the room */
    *(int32_t *)(rf + 0x118) = 8;
    *(int32_t *)(rf + 0x128) = 5;
    return rf;
}

static uint8_t *t_rc_items;
static int t_rc_cap, t_rc_fault;
static void t_rc_list_realloc(void *list, int n)          /* item list {alloc, +0xc count, +0x10 cap, +0x18 data} */
{
    uint8_t *l = (uint8_t *)list, *m = (uint8_t *)calloc((size_t)n, 16);
    int32_t c = *(int32_t *)(l + 0xC);
    if (!m) return;
    if (t_rc_items) memcpy(m, t_rc_items, (size_t)(c < n ? c : n) * 16);
    free(t_rc_items);
    t_rc_items = m; t_rc_cap = n;
    *(uint8_t **)(l + 0x18) = m; *(int32_t *)(l + 0x10) = n;
    if (c > n) *(int32_t *)(l + 0xC) = n;
}
static void t_rc_vec(void *vec, int n)                    /* MBBString vector: data at +0x18, 0x30 each */
{
    uint8_t **d = (uint8_t **)((uint8_t *)vec + 0x18);
    if (!*d) *d = (uint8_t *)calloc((size_t)n, 0x30);
}
static int t_rc_print(char *dst, const char *fmt, ...)
{
    va_list ap;
    int n;
    if (t_rc_fault) RaiseException(0xE0000001, 0, 0, NULL);
    va_start(ap, fmt);
    n = vsprintf_s(dst, 64, fmt, ap);
    va_end(ap);
    return n;
}
static void t_rc_conv(void *dst, int size, const char *src, int z) { (void)size; (void)z; strcpy_s((char *)dst, 64, src); }
static void t_rc_set(void *str, void *text) { strcpy_s((char *)str, 0x30, (const char *)text); }
static void *t_rc_text(void *str) { return str; }

static void self_test_spectate(void)
{
    SpSendFn s0 = sp_send; SpPopFn p0 = sp_pop; SpSlotFn d0 = sp_disc, h0 = sp_handshaked; SpAllocFn a0 = sp_alloc;
    /* v10.6.71: sealed.c's room hooks stay out of these fake rooms */
    void (*xm0)(uint8_t *, uint8_t *, const uint8_t *, uint32_t) = sp_ext_msg;
    void (*xf0)(uint8_t *, uint8_t *, int) = sp_ext_frame;
    int (*xr0)(uint8_t *, int) = sp_ext_room;
    SpObjFn c0 = sp_setup_ctor, o0 = sp_setup_opts; SpTaskCreateFn t0 = sp_task_create; SpVecDtorFn v0 = sp_vec_dtor;
    SpCmFlagFn m0 = sp_cm_broadcast; SpBoolFn f0 = sp_fade_done; RpAliveFn ta0 = rp_task_alive; RpFromFlatFn ff0 = rp_from_flat;
    RpFadeFn fd0 = rp_fade_out;
    int32_t othersA[] = {2, 2, 3, 0}, othersB[] = {1, 1, 2, 2};
    uint8_t *rfA, *rfB, *hdr;
    int i, ok;
    sp_ext_msg = NULL; sp_ext_frame = NULL; sp_ext_room = NULL;
    elog("spectate self test");
    CHECK(sp_hooked && RVA(0x1402b6140)[0] == 0xFF && RVA(0x140223f90)[0] == 0xFF && RVA(0x140221580)[0] == 0xFF,
          "spectate: hub pump, room update and room state 8 hooked");
    CHECK(sizeof(SpHead) == 16 && sizeof(SpHead) + SP_CHUNK <= 960 && sizeof(SpBeacon) == 16, "spectate: message sizes within the hub's 990 bytes");
    {   /* v10.6.22: a seat I take is not undone by an owner broadcast sent before my request */
        RsSeatFn so = rs_seat_orig; RsApplyFn ao = rs_apply_orig;
        uint8_t rn[0x100], rec[16];
        CHECK(rs_apply_orig && rs_seat_orig && RVA(0x140204c90)[0] == 0xFF && RVA(0x140203f00)[0] == 0xFF,
              "room seats: seat change and record apply hooked");
        rs_seat_orig = t_rs_seat; rs_apply_orig = t_rs_apply;
        memset(rn, 0, sizeof rn); *(int32_t *)(rn + 0x38) = 3;
        rs_seat_hook(rn, 1);
        memset(rec, 0, sizeof rec); *(int32_t *)rec = 3; *(int32_t *)(rec + 4) = 3; *(int32_t *)(rec + 8) = 0;
        rs_apply_hook(rn, rec);
        CHECK(*(int32_t *)(rn + 0x6C) == 1, "room seats: an older broadcast (my seat 0) does not take me off the table");
        *(int32_t *)(rec + 4) = 2; *(int32_t *)(rec + 8) = 0;
        rs_apply_hook(rn, rec);
        CHECK(*(int32_t *)(rn + 0x6C) == 1 && rs_tick, "room seats: other members' records pass");
        *(int32_t *)(rec + 4) = 3; *(int32_t *)(rec + 8) = 1;
        rs_apply_hook(rn, rec);
        CHECK(*(int32_t *)(rn + 0x6C) == 1 && !rs_tick, "room seats: the owner's record with my seat ends the wait");
        *(int32_t *)(rec + 8) = 0;
        rs_apply_hook(rn, rec);
        CHECK(*(int32_t *)(rn + 0x6C) == 0, "room seats: afterwards the owner decides again (stood up by it)");
        rs_seat_hook(rn, 2);
        rs_tick -= RS_HOLD_MS + 500;
        *(int32_t *)(rec + 8) = 4;
        rs_apply_hook(rn, rec);
        CHECK(*(int32_t *)(rn + 0x6C) == 4 && !rs_tick, "room seats: after 3 s the owner's word wins (seat taken -> moved)");
        rs_seat_orig = so; rs_apply_orig = ao; rs_rn = NULL; rs_tick = 0;
    }
    rfA = t_sp_room(t_sp_slotA, 1, othersA, 2);     /* fighter: seat 1, opponent slot 2 (seat 2), waiting member slot 3 */
    rfB = t_sp_room(t_sp_slotB, 0, othersB, 2);     /* waiting member: seat 0 */
    hdr = (uint8_t *)calloc(1, sizeof(RpHeader));
    if (!rfA || !rfB || !hdr) { CHECK(0, "spectate: scratch memory"); free(rfA); free(rfB); free(hdr); return; }
    t_sp_hubA = rfA + 0x2F0; t_sp_hubB = rfB + 0x2F0;
    sp_test_two_rooms = 1;
    sp_send = t_sp_send; sp_pop = t_sp_pop; sp_disc = t_sp_disc; sp_handshaked = t_sp_hs; sp_alloc = t_sp_alloc;
    t_sp_qn = 0; t_sp_drop_nth = 2; t_sp_data_count = 0;
    memset(sp_st, 0, sizeof sp_st); memset(sp_subs, 0, sizeof sp_subs); sp_watch = 0; sp_watch_idx = -1;
    /* the fighter's recording so far: header (two Net-able records, sides 0/1), FLOW, 40 decisions */
    {
        RpHeader *h = (RpHeader *)hdr;
        RpEvHead e;
        uint8_t flow[64], dec[RP_DEC_FIXED + 16];
        memcpy(h->magic, "VGRP", 4); h->version = RP_VERSION; h->header_size = sizeof *h; h->exe_stamp = EXE_TIMESTAMP;
        h->kind = 2; h->online = 1;
        *(int32_t *)h->flat[0] = 0; *(int32_t *)h->flat[1] = 1;
        h->flat[0][0x264] = 'A'; h->flat[1][0x264] = 'B';
        rp_mem_len = 0;
        rp_mem_add(h, sizeof *h);
        e.type = RP_EV_FLOW; e.size = sizeof flow; memset(flow, 0, sizeof flow);
        rp_mem_add(&e, sizeof e); rp_mem_add(flow, sizeof flow);
        for (i = 0; i < 40; i++) {
            memset(dec, 0, sizeof dec);
            ((RpDecision *)dec)->slot = (uint16_t)(i & 1); ((RpDecision *)dec)->req_kind = 6; ((RpDecision *)dec)->gv_len = 16;
            dec[RP_DEC_FIXED] = 'G'; dec[RP_DEC_FIXED + 1] = 'V'; dec[RP_DEC_FIXED + 0xA] = 6; dec[RP_DEC_FIXED + 7] = 1;
            e.type = RP_EV_DECISION; e.size = sizeof dec;
            rp_mem_add(&e, sizeof e); rp_mem_add(dec, sizeof dec);
        }
        rp_mem_session = 0xABCD1234; rp_mem_hub = t_sp_hubA; rp_mem_opp = 2; rp_mem_done = 0; rp_mem_decisions = 40;
    }
    sp_frame_no = 89;                               /* the next frame beacons */
    for (i = 0; i < 40; i++) { sp_frame(rfA, t_sp_hubA); sp_frame(rfB, t_sp_hubB); }
    ok = sp_st[0].used && sp_st[0].from == t_sp_slotA && sp_st[0].session == 0xABCD1234 && sp_st[0].subscribed;
    CHECK(ok, "spectate: the waiting member hears the fighter's beacon and subscribes");
    CHECK(sp_subs[0].active && sp_subs[0].slot == t_sp_slotB, "spectate: the fighter streams to it");
    for (i = 0; i < 400 && (sp_st[0].len < rp_mem_len); i++) { sp_frame(rfA, t_sp_hubA); sp_frame(rfB, t_sp_hubB); }
    CHECK(sp_st[0].len == rp_mem_len && memcmp(sp_st[0].buf, rp_mem, rp_mem_len) == 0,
          "spectate: the whole stream arrives byte for byte (a lost chunk is asked for again)");
    sp_rows_update();
    CHECK(sp_nrows == 1 && sp_rows[0].ready && strstr(sp_rows[0].text, "A vs B"), "spectate: LIVE FIGHTS lists it, ready to watch");
    {   /* the beacon goes only to waiting members: not to the opponent (slot 2) */
        int to_opp = 0;
        t_sp_qn = 0; sp_frame_no = (sp_frame_no / 90 + 1) * 90 - 1;   /* the next frame beacons */
        sp_frame(rfA, t_sp_hubA);
        for (i = 0; i < t_sp_qn; i++) if (t_sp_q[i].to == 2) to_opp++;
        CHECK(to_opp == 0 && t_sp_qn >= 1, "spectate: beacons skip the opponent");
        t_sp_qn = 0;
    }
    /* watching: state 8 -> fade -> fight -> back */
    sp_setup_ctor = t_sp_noop; sp_setup_opts = t_sp_noop; sp_task_create = t_sp_task_create; sp_vec_dtor = t_sp_vec_dtor;
    sp_cm_broadcast = t_sp_cm; sp_fade_done = t_sp_fade_done; rp_task_alive = t_sp_task_alive; rp_from_flat = t_rp_from_flat;
    rp_fade_out = t_rp_fade;
    rp_reset("self test");
    t_sp_alive = 0; t_sp_created = 0; t_rp_fade_kind = 0;
    InterlockedExchange(&sp_watch_req, 0);
    CHECK(sp_room_frame(rfB) == 0 && sp_watch == 1 && t_rp_fade_kind == 1 && rp_live && rp_seek_kind == 3 && rp.n == 41,
          "spectate: WATCH loads the stream so far, catches up, fades out");
    CHECK(sp_room_frame(rfB) == 0 && sp_watch == 2 && t_sp_created == 1 && *(uint64_t *)(rfB + 0xB80) == 0xF1F1 &&
          rp_mode == RP_LAUNCHING, "spectate: faded -> a kind-8 fight under the room, its handle in +0xb80");
    t_sp_alive = 1;
    {   /* new decisions arrive while watching: they reach the playing replay */
        RpEvHead e;
        uint8_t dec[RP_DEC_FIXED + 16];
        size_t before = rp_mem_len;
        memset(dec, 0, sizeof dec);
        ((RpDecision *)dec)->gv_len = 16; dec[RP_DEC_FIXED] = 'G'; dec[RP_DEC_FIXED + 1] = 'V';
        e.type = RP_EV_DECISION; e.size = sizeof dec;
        rp_mem_add(&e, sizeof e); rp_mem_add(dec, sizeof dec);
        for (i = 0; i < 6; i++) { sp_frame(rfA, t_sp_hubA); sp_frame(rfB, t_sp_hubB); }
        CHECK(rp_mem_len > before && sp_st[0].len == rp_mem_len && rp.n == 42 && rp.decisions == 41,
              "spectate: a new decision streams in and the watched replay grows");
    }
    {   /* v10.6.20: the fighter learns who watches */
        int (*ns0)(uint8_t *, int, uint16_t *) = sp_name_source;
        int n0 = 0, to_opp = 0, k;
        sp_name_source = t_sp_name;
        memset(sp_wl, 0, sizeof sp_wl); sp_wl_session = 0; sp_told_slot[0] = sp_told_slot[1] = -1;
        t_sp_qn = 0;
        for (i = 0; i < 3; i++) { sp_frame(rfB, t_sp_hubB); sp_frame(rfA, t_sp_hubA); }
        for (k = 0; k < t_sp_qn; k++) if (t_sp_q[k].to == 2 && ((const SpHead *)t_sp_q[k].b)->type == SP_WATCH) to_opp++;
        for (k = 0; k < RM_SLOTS; k++) if (sp_wl[k].used) { n0++; i = k; }
        CHECK(n0 == 1 && sp_wl[i].slot == t_sp_slotB && strcmp(sp_wl[i].name, "Watcher") == 0 && sp_wl_session == rp_mem_session,
              "spectate watchers: the fighter hears 'I watch' with the watcher's name");
        CHECK(to_opp == 1, "spectate watchers: ... and the opponent (slot 2) is told too");
        sp_frame(rfB, t_sp_hubB); sp_frame(rfA, t_sp_hubA);
        CHECK(sp_wl_count() == 1, "spectate watchers: repeated messages keep one entry");
        sp_overlay_click(-1);
        CHECK(sp_wl_open == 1, "spectate watchers: a click opens the name list");
        sp_overlay_click(-1);
        CHECK(sp_wl_open == 0, "spectate watchers: ... and closes it");
        sp_wl[i].last -= SP_WATCH_TTL + 1000; sp_told_tick = GetTickCount64();   /* the watcher went quiet */
        sp_frame(rfA, t_sp_hubA);
        CHECK(sp_wl_count() == 0, "spectate watchers: a watcher not heard for 6 s is dropped");
        sp_told_slot[0] = -1;
        sp_frame(rfB, t_sp_hubB); sp_frame(rfA, t_sp_hubA);
        CHECK(sp_wl_count() == 1, "spectate watchers: ... and counted again when it speaks");
        sp_send_watch(rfB, t_sp_hubB, 0);
        sp_frame(rfA, t_sp_hubA);
        CHECK(sp_wl_count() == 0 && sp_told_slot[0] == -1, "spectate watchers: 'I stopped' removes it at once");
        {
            SpWatchMsg w;
            uint8_t buf[sizeof(SpHead) + sizeof(SpWatchMsg)];
            SpHead *h = (SpHead *)buf;
            memset(&w, 0, sizeof w); w.version = 1; w.on = 1; w.name[0] = 'Z';
            h->magic = SP_MAGIC; h->type = SP_WATCH; h->from = 4; h->len = sizeof w; h->session = 0x5555; h->offset = 0;
            memcpy(h + 1, &w, sizeof w);
            sp_on_msg(rfA, t_sp_hubA, buf, sizeof buf);
            CHECK(sp_wl_count() == 0, "spectate watchers: a message about another fight is ignored");
            h->session = 0;
            rp_mem_done = 1;
            sp_on_msg(rfA, t_sp_hubA, buf, sizeof buf);
            CHECK(sp_wl_count() == 0, "spectate watchers: ... and none are kept once my fight is over");
            rp_mem_done = 0;
            sp_on_msg(rfA, t_sp_hubA, buf, sizeof buf);
            CHECK(sp_wl_count() == 1 && strcmp(sp_wl[0].name, "Z") == 0, "spectate watchers: session 0 (opponent's stream unknown) counts");
        }
        memset(sp_wl, 0, sizeof sp_wl); sp_wl_session = 0; sp_wl_open = 0; t_sp_qn = 0;
        sp_name_source = ns0;
        {   /* names from the game's member table (network client *(0x140bfd240); v10.6.106: rm_member) */
            uint8_t *cl = (uint8_t *)calloc(1, CL_SIZE);
            uint8_t **pcl = (uint8_t **)RVA(0x140bfd240), *cl0 = *pcl;
            uint16_t nm[SP_NAME];
            char txt[SP_NAME + 1];
            if (cl) {
                uint8_t *e3 = rm_member(cl, 3), *e5 = rm_member(cl, 5), *e12 = rm_member(cl, 12);
                strcpy_s((char *)e3 + 4, 0x40, "Kai"); e3[0x4C] = 1;
                {   /* U+3042 (a Japanese letter) in UTF-8, then X */
                    static const unsigned char jp[] = {0xE3, 0x81, 0x82, 'X', 0};
                    strcpy_s((char *)e5 + 4, 0x40, (const char *)jp); e5[0x4C] = 1;
                }
                *pcl = cl;
                memset(nm, 0, sizeof nm);
                CHECK(sp_member_name(NULL, 3, nm) && nm[0] == 'K' && nm[1] == 'a' && nm[2] == 'i' && !nm[3],
                      "spectate watchers: a member's name comes from the room's member table");
                memset(nm, 0, sizeof nm);
                ok = sp_member_name(NULL, 5, nm);
                sp_name_text(nm, SP_NAME, txt, sizeof txt);
                CHECK(ok && strcmp(txt, "?X") == 0, "spectate watchers: ... UTF-8 decoded, non-ASCII drawn as '?'");
                CHECK(!sp_member_name(NULL, 1, nm) && !sp_member_name(NULL, 6, nm), "spectate watchers: ... none for an empty slot");
                if (e12) { strcpy_s((char *)e12 + 4, 0x40, "Ren"); e12[0x4C] = 1; }
                memset(nm, 0, sizeof nm);
                CHECK(!g_rm_on || (sp_member_name(NULL, 12, nm) && nm[0] == 'R'), "spectate watchers: ... slot 12 of a big room too (v10.6.106)");
                *pcl = NULL;
                CHECK(!sp_member_name(NULL, 3, nm), "spectate watchers: ... nor outside a room (no client)");
                *pcl = cl0;
                free(cl);
            }
        }
    }
    CHECK(sp_room_frame(rfB) == 0 && sp_watch == 2, "spectate: the room waits while the watch fight lives (its handler skipped)");
    rp_mode = RP_RESTARTING;                        /* a rewind: built again in place */
    t_sp_alive = 0;
    CHECK(sp_room_frame(rfB) == 0 && sp_watch == 2 && t_sp_created == 2 && rp_mode == RP_LAUNCHING && rp_cur == 0,
          "spectate: rewinding while watching rebuilds the fight in the room");
    {   /* while the watch runs at 16x the room updates on the frame's first step only */
        uint8_t app[0x200];
        SpObjFn ru = sp_room_update_orig;
        uint8_t *saved_app = rp_loop_app;
        int saved_k = rp_loop_k;
        memset(app, 0, sizeof app);
        rp_loop_app = app; rp_loop_k = 16; t_sp_updates = 0;
        sp_room_update_orig = t_sp_count_update;
        *(int32_t *)(app + 0x15C) = 0; sp_room_update_hook(rfB);
        *(int32_t *)(app + 0x15C) = 5; sp_room_update_hook(rfB);
        CHECK(t_sp_updates == 1, "spectate: at 16x the room updates on the frame's first step only");
        rp_loop_k = 1; *(int32_t *)(app + 0x15C) = 1; sp_room_update_hook(rfB);
        CHECK(t_sp_updates == 2, "spectate: at 1x every step updates the room as before");
        sp_room_update_orig = ru; rp_loop_app = saved_app; rp_loop_k = saved_k;
    }
    rp_mode = RP_DONE;
    CHECK(sp_room_frame(rfB) == 0 && sp_watch == 0 && *(int32_t *)(rfB + 0x11C) == 8 && rfB[0x124] == 1 &&
          *(uint64_t *)(rfB + 0xB80) == 0 && rp_mode == RP_OFF, "spectate: the fight gone -> back to the room (state 8)");
    /* a watch whose room left state 8 during the fade-out is dropped */
    rp_reset("self test");
    rfB[0x124] = 0; *(int32_t *)(rfB + 0x11C) = 0;   /* the menu took the state change */
    InterlockedExchange(&sp_watch_req, 0);
    ok = sp_room_frame(rfB) == 0 && sp_watch == 1;
    *(int32_t *)(rfB + 0x118) = 28;
    sp_frame(rfB, t_sp_hubB);
    CHECK(ok && sp_watch == 0 && rp_mode == RP_OFF && !rp_live && !rp_rewinding, "spectate: the room moved on during the fade-out -> watch dropped");
    *(int32_t *)(rfB + 0x118) = 8;
    /* a finished stream: watched from the start, no catch-up seek */
    {
        RpEvHead e;
        RpEnd en;
        memset(&en, 0, sizeof en);
        e.type = RP_EV_END; e.size = sizeof en;
        rp_mem_add(&e, sizeof e); rp_mem_add(&en, sizeof en);
        for (i = 0; i < 8; i++) { sp_frame(rfA, t_sp_hubA); sp_frame(rfB, t_sp_hubB); }
        InterlockedExchange(&sp_watch_req, 0);
        CHECK(sp_room_frame(rfB) == 0 && sp_watch == 1 && rp.has_end && !rp_seek_kind, "spectate: a finished fight plays from the start (no 16x)");
        sp_watch = 0; sp_watch_idx = -1; sp_watch_rf = NULL;
        rp_reset("self test");
    }
    /* live feed: the end of the data waits (no "stops here"), a live-edge seek ends there */
    {
        uint8_t think[0x380];
        memset(think, 0, sizeof think);
        rp_load_mem(rp_mem, sizeof(RpHeader) + sizeof(RpEvHead) + 64, &rp, (char *)t_sp_fight, 64);
        rp_live = 1; rp_mode = RP_PLAYING; rp_cur = 1; rp_eof = 0;
        rp_seek_start(NULL, 3, 0, 0, 1);
        CHECK(rp_feed(think) == 0 && !rp_seek_kind && !rp_eof, "spectate: at the live edge the replay waits for the fighters");
        rp_reset("self test");
    }
    /* VIEW: both fighters stream their side; one row per fight; switching rebuilds from the other stream */
    {
        RpHeader hx, hy;
        int ix, iy, made, k, ctl = rp_controls;
        uint8_t *fv0 = (uint8_t *)calloc(1, 0x9AA0), *fv1 = (uint8_t *)calloc(1, 0x9AA0), *fs0 = t_rp_fighters[0], *fs1 = t_rp_fighters[1];
        RpFighterOfFn fo = rp_fighter_of;
        uint8_t *gs = g_test_game;
        SpStream *x, *y;
        for (i = 0; i < SP_STREAMS; i++) free(sp_st[i].buf);
        memset(sp_st, 0, sizeof sp_st);
        rp_reset("self test");
        memset(&hx, 0, sizeof hx);
        memcpy(hx.magic, "VGRP", 4); hx.version = RP_VERSION; hx.header_size = sizeof hx; hx.exe_stamp = EXE_TIMESTAMP;
        hx.kind = 2; hx.online = 1;
        *(int32_t *)hx.flat[0] = 0; *(int32_t *)hx.flat[1] = 1;
        hx.flat[0][0x264] = 'A'; hx.flat[1][0x264] = 'B';
        hx.flat[0][0x10] = 7; hx.flat[1][0x10] = 9;             /* the decks */
        hx.rng[0][0] = 111; hx.rng[1][0] = 222;
        hy = hx;                                                 /* the opponent's recording: the same two, crosswise */
        memcpy(hy.flat[0], hx.flat[1], RP_FLAT); memcpy(hy.flat[1], hx.flat[0], RP_FLAT);
        memcpy(hy.rng[0], hx.rng[1], sizeof hy.rng[0]); memcpy(hy.rng[1], hx.rng[0], sizeof hy.rng[1]);
        for (k = 0; k < 2; k++) {
            SpStream *st = sp_find(k ? 2 : 1, k ? 0x2222 : 0x1111, 1);
            RpEvHead e;
            uint8_t flow[64], dec[RP_DEC_FIXED + 16];
            if (!st) break;
            st->subscribed = 1; st->opp = k ? 1 : 2; st->seat = k ? 2 : 1; st->decisions = 10;
            st->cap = 8192; st->buf = (uint8_t *)malloc(st->cap);
            if (!st->buf) break;
            memcpy(st->buf, k ? &hy : &hx, sizeof hx); st->len = sizeof hx;
            e.type = RP_EV_FLOW; e.size = sizeof flow; memset(flow, 0, sizeof flow);
            memcpy(st->buf + st->len, &e, sizeof e); st->len += sizeof e; memcpy(st->buf + st->len, flow, sizeof flow); st->len += sizeof flow;
            for (i = 0; i < 10; i++) {
                memset(dec, 0, sizeof dec);
                ((RpDecision *)dec)->slot = (uint16_t)((i + k) & 1); ((RpDecision *)dec)->req_kind = 6; ((RpDecision *)dec)->gv_len = 16;
                dec[RP_DEC_FIXED] = 'G'; dec[RP_DEC_FIXED + 1] = 'V';
                e.type = RP_EV_DECISION; e.size = sizeof dec;
                memcpy(st->buf + st->len, &e, sizeof e); st->len += sizeof e; memcpy(st->buf + st->len, dec, sizeof dec); st->len += sizeof dec;
            }
            st->total = (uint32_t)st->len;
        }
        x = sp_find(1, 0x1111, 0); y = sp_find(2, 0x2222, 0);
        ix = x ? (int)(x - sp_st) : -1; iy = y ? (int)(y - sp_st) : -1;
        CHECK(x && y && fv0 && fv1 && sp_pair(ix) == iy && sp_pair(iy) == ix, "spectate VIEW: the two fighters' streams of one fight pair up");
        sp_rows_update();
        CHECK(sp_nrows == 1 && sp_rows[0].idx == ix && strstr(sp_rows[0].text, "Table 1:") && strstr(sp_rows[0].text, "A vs B"),
              "spectate VIEW: LIVE FIGHTS shows one row per fight (seat 1's side, table number)");
        if (x && y && fv0 && fv1) {
            ((RpHeader *)y->buf)->rng[0][0] = 333;                /* another fight of the same two fighters */
            CHECK(sp_pair(ix) == -1, "spectate VIEW: other RNG seeds = another fight: no pair");
            ((RpHeader *)y->buf)->rng[0][0] = 222;
            y->opp = 3;
            CHECK(sp_pair(ix) == -1, "spectate VIEW: a fighter whose opponent is someone else: no pair");
            y->opp = 1;
            /* watch x, then VIEW */
            g_test_game = t_rp_game; rp_fighter_of = t_rp_fighter_of; t_rp_fighters[0] = fv0; t_rp_fighters[1] = fv1; rp_controls = 1;
            rfB[0x124] = 0; *(int32_t *)(rfB + 0x118) = 8; *(int32_t *)(rfB + 0x11C) = 8; t_sp_alive = 0;
            sp_watch = 0; sp_watch_idx = -1; sp_watch_rf = NULL;
            InterlockedExchange(&sp_watch_req, ix);
            ok = sp_room_frame(rfB) == 0 && sp_watch == 1;
            made = t_sp_created;
            ok = ok && sp_room_frame(rfB) == 0 && sp_watch == 2 && t_sp_created == made + 1;
            CHECK(ok && sp_watch_idx == ix && rp.h.flat[0][0x264] == 'A', "spectate VIEW: watching seat 1's side");
            rp_mode = RP_PLAYING; rp_seek_kind = 0; rp_rewinding = 0; rp_done = 4; rp_paused = 1; t_sp_alive = 1;
            sp_receiver_tick(rfB, t_sp_hubB);
            CHECK(rp_sp_can_view == 1, "spectate VIEW: the button is on (the other side's stream is here)");
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_do_cmd();
            CHECK(rp_mode == RP_RESTARTING && sp_switch_to == iy && rp_rs_kind == 1 && rp_rs_target == 4 && rp_rs_play == 0 &&
                  !rp_sp_can_view && fv0[0x99E0] == 1 && fv1[0x99E0] == 1,
                  "spectate VIEW: the watch fight ends for a rebuild at the same decision (paused stays paused)");
            t_sp_alive = 0; made = t_sp_created;
            CHECK(sp_room_frame(rfB) == 0 && sp_watch == 2 && sp_watch_idx == iy && t_sp_created == made + 1 && rp_mode == RP_LAUNCHING &&
                  rp_seek_kind == 1 && rp_seek_target == 4 && rp.decisions == 10 && rp.h.flat[0][0x264] == 'B' && rp_live && sp_switch_to < 0,
                  "spectate VIEW: rebuilt from the other fighter's stream, seeking to the same decision");
            CHECK(rp_sp_can_view == 0, "spectate VIEW: not offered again until the new fight plays");
            /* at the live edge: the switch stays live */
            rp_mode = RP_PLAYING; rp_seek_kind = 0; rp_rewinding = 0; rp_done = 10; rp_paused = 0; t_sp_alive = 1;
            fv0[0x99E0] = fv1[0x99E0] = 0;
            sp_receiver_tick(rfB, t_sp_hubB);
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_do_cmd();
            CHECK(rp_mode == RP_RESTARTING && sp_switch_to == ix && rp_rs_kind == 3 && rp_rs_play == 1,
                  "spectate VIEW: at the live edge -> back to the edge, playing");
            t_sp_alive = 0;
            CHECK(sp_room_frame(rfB) == 0 && sp_watch_idx == ix && rp.h.flat[0][0x264] == 'A' && rp_seek_kind == 3,
                  "spectate VIEW: and back to seat 1's side");
            /* no pair: no switch */
            rp_mode = RP_PLAYING; rp_seek_kind = 0; rp_rewinding = 0; t_sp_alive = 1;
            ((RpHeader *)y->buf)->rng[1][0] = 999;
            sp_receiver_tick(rfB, t_sp_hubB);
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_do_cmd();
            CHECK(!rp_sp_can_view && rp_mode == RP_PLAYING && sp_switch_to < 0, "spectate VIEW: without the other side's stream nothing happens");
            ((RpHeader *)y->buf)->rng[1][0] = 111;
            /* the other side is behind: a seek past its end waits at its live edge instead */
            rp_mode = RP_PLAYING; rp_seek_kind = 0; rp_rewinding = 0; rp_done = 4; rp.decisions = 12; t_sp_alive = 1;
            sp_receiver_tick(rfB, t_sp_hubB);
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_do_cmd();
            rp_rs_target = 11;                                     /* as if it had been further on */
            t_sp_alive = 0;
            CHECK(sp_room_frame(rfB) == 0 && sp_watch_idx == iy && rp_seek_kind == 3 && rp.decisions == 10,
                  "spectate VIEW: the other side is not that far yet -> its live edge");
            /* a malformed other stream is refused, the current side is rebuilt */
            rp_mode = RP_PLAYING; rp_seek_kind = 0; rp_rewinding = 0; rp_done = 4; t_sp_alive = 1;
            sp_receiver_tick(rfB, t_sp_hubB);
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_do_cmd();
            ((RpHeader *)x->buf)->exe_stamp ^= 1;
            t_sp_alive = 0;
            CHECK(sp_room_frame(rfB) == 0 && sp_watch == 2 && sp_watch_idx == iy && rp.h.flat[0][0x264] == 'B' && sp_switch_to < 0,
                  "spectate VIEW: an unusable other stream is refused (this side rebuilt)");
            ((RpHeader *)x->buf)->exe_stamp ^= 1;
            /* a pending VIEW is forgotten when the watch is dropped */
            sp_switch_to = ix; rp_sp_can_view = 1;
            sp_watch_rf = rfA;                                    /* "a watch from another room" */
            sp_room_frame(rfB);
            CHECK(sp_switch_to < 0 && !rp_sp_can_view && sp_watch == 0, "spectate VIEW: a watch from another room drops a pending switch");
            sp_switch_to = ix;
            InterlockedExchange(&sp_watch_req, ix); rfB[0x124] = 0; *(int32_t *)(rfB + 0x11C) = 8;
            sp_room_frame(rfB);
            CHECK(sp_switch_to < 0, "spectate VIEW: a new WATCH starts with no switch pending");
            rp_mode = RP_DONE; t_sp_alive = 0;
            sp_room_frame(rfB); sp_room_frame(rfB);
            CHECK(sp_watch == 0 && rp_mode == RP_OFF && !rp_sp_can_view, "spectate VIEW: the watch fight gone -> back in the room");
        }
        g_test_game = gs; rp_fighter_of = fo; t_rp_fighters[0] = fs0; t_rp_fighters[1] = fs1; rp_controls = ctl;
        free(fv0); free(fv1);
        rp_reset("self test");
    }
    /* rooms of 2-6: the Capacity popup */
    {
        RcListFn lr = rc_list_realloc, vr = rc_vec_reserve, vz = rc_vec_resize; RcPrintFn pr = rc_print; RcConvFn cv = rc_conv;
        RcSetFn st = rc_set; RcTextFn tx = rc_text; uint8_t *b1 = rc_buf, *b2 = rc_wbuf; const char *fm = rc_fmt;
        uint8_t *win = (uint8_t *)calloc(1, 0x8800), frame[0x100], tb1[64], tb2[64];
        Regs rg;
        CHECK(rc_hooked && RVA(0x14021a215)[0] == 0xFF, "rooms: the Capacity popup is hooked");
        CHECK(rc_fmt && strcmp(rc_fmt, "%d") == 0, "rooms: the game's \"%d\" is where expected");
        rc_list_realloc = t_rc_list_realloc; rc_vec_reserve = t_rc_vec; rc_vec_resize = t_rc_vec; rc_print = t_rc_print;
        rc_conv = t_rc_conv; rc_set = t_rc_set; rc_text = t_rc_text; rc_buf = tb1; rc_wbuf = tb2;
        rc_fmt = "%d";
        if (win) {
            memset(frame, 0, sizeof frame); memset(&rg, 0, sizeof rg);
            rg.r15 = (uint64_t)win; rg.rbp = (uint64_t)(frame + 0x80);
            *(int32_t *)(win + 0x8758) = 4;
            t_rc_items = NULL; t_rc_cap = 0;
            *(uint8_t **)(frame + 0x80 - 0x79 + 0x18) = NULL;
            rc_popup_cb(&rg);
            {   /* v10.6.106: 2 3 4 5 6 8 12 16 with the big rooms (and clanfmt.c's result hook), 2..6 without */
                static const char *want_big[] = {"2", "3", "4", "5", "6", "8", "12", "16"};
                uint8_t *items = *(uint8_t **)(frame + 0x80 - 0x79 + 0x18);
                int n = *(int32_t *)(frame + 0x80 - 0x79 + 0xC), nv, ok2;
                const int *v = rc_values(&nv);
                ok2 = items && n == nv && t_rc_cap == nv + 1;
                for (i = 0; ok2 && i < nv; i++) {
                    const char *t = *(const char **)(items + i * 16 + 8);
                    char want[8];
                    sprintf_s(want, sizeof want, "%d", v[i]);
                    ok2 = items[i * 16] == 1 && t && strcmp(t, want) == 0;
                }
                CHECK(ok2, "rooms: the popup lists the capacities (room left for Cancel)");
                CHECK(!g_rm_on || (nv == 8 && v == g_rc_big && strcmp(*(const char **)(items + 7 * 16 + 8), want_big[7]) == 0),
                      "rooms: ... 2 3 4 5 6 8 12 16 with rooms of 16");
            }
            CHECK(rg.r14 == 2 && rg.resume == (uint64_t)RVA(0x14021a4ce), "rooms: the cursor starts on the current capacity, the game adds Cancel");
            *(int32_t *)(win + 0x8758) = 6; *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 0; rg.resume = 0;
            rc_popup_cb(&rg);
            CHECK(rg.r14 == 4, "rooms: capacity 6 -> the 6");
            if (g_rm_on && g_rc_tail_on) {
                *(int32_t *)(win + 0x8758) = 12; *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 0;
                rc_popup_cb(&rg);
                CHECK(rg.r14 == 6, "rooms: capacity 12 -> the 12");
                *(int32_t *)(win + 0x8758) = 10; *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 0;
                rc_popup_cb(&rg);
                CHECK(rg.r14 == 5, "rooms: capacity 10 (not listed) -> the 8 below it");
                *(int32_t *)(win + 0x8758) = 40; *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 0;
                rc_popup_cb(&rg);
                CHECK(rg.r14 == 7, "rooms: a capacity above 16 never points past the list");
                {   /* the result: the game stored index + 2, the tail stores the number */
                    Regs tr;
                    memset(&tr, 0, sizeof tr);
                    tr.r15 = (uint64_t)win; tr.rbx = 6;
                    *(int32_t *)(win + 0x8758) = 8;                     /* the game's index + 2 */
                    rc_popup_tail(&tr);
                    CHECK(*(int32_t *)(win + 0x8758) == 12 && !g_rc_win, "rooms: picking the 7th item makes a room of 12");
                    *(int32_t *)(win + 0x8758) = 12;
                    tr.rbx = 7; rc_popup_tail(&tr);
                    CHECK(*(int32_t *)(win + 0x8758) == 12, "rooms: ... only right after its own popup");
                    g_rc_win = win; tr.rbx = (uint64_t)(int64_t)-1; rc_popup_tail(&tr);
                    CHECK(*(int32_t *)(win + 0x8758) == 12 && !g_rc_win, "rooms: ... Cancel keeps the room's number");
                }
            } else {
                *(int32_t *)(win + 0x8758) = 9; *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 0;
                rc_popup_cb(&rg);
                CHECK(rg.r14 == 4 || rg.r14 == 7, "rooms: a capacity above the list never points past it");
            }
            g_rc_win = NULL;
            t_rc_fault = 1; *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 0; rg.resume = 0x1234;
            rc_popup_cb(&rg);
            CHECK(rg.resume == 0 && *(int32_t *)(frame + 0x80 - 0x79 + 0xC) == 0, "rooms: a fault -> list as it was, the game's own code runs");
            t_rc_fault = 0;
            *(int32_t *)(frame + 0x80 - 0x79 + 0xC) = 7; rg.resume = 0x1234;
            rc_popup_cb(&rg);
            CHECK(rg.resume == 0x1234 && *(int32_t *)(frame + 0x80 - 0x79 + 0xC) == 7, "rooms: an unexpected list is left to the game");
            free(*(uint8_t **)(win + 0x87E8));
            free(t_rc_items);
        }
        free(win);
        rc_list_realloc = lr; rc_vec_reserve = vr; rc_vec_resize = vz; rc_print = pr; rc_conv = cv; rc_set = st; rc_text = tx;
        rc_buf = b1; rc_wbuf = b2; rc_fmt = fm;
    }
    sp_send = s0; sp_pop = p0; sp_disc = d0; sp_handshaked = h0; sp_alloc = a0; sp_setup_ctor = c0; sp_setup_opts = o0;
    sp_ext_msg = xm0; sp_ext_frame = xf0; sp_ext_room = xr0;
    sp_task_create = t0; sp_vec_dtor = v0; sp_cm_broadcast = m0; sp_fade_done = f0; rp_task_alive = ta0; rp_from_flat = ff0;
    rp_fade_out = fd0;
    for (i = 0; i < SP_STREAMS; i++) free(sp_st[i].buf);
    memset(sp_st, 0, sizeof sp_st); memset(sp_subs, 0, sizeof sp_subs);
    sp_watch = 0; sp_watch_idx = -1; sp_rf = NULL; sp_rf_idle = 0; sp_nrows = 0; sp_frame_no = 0; sp_sub_session = 0;
    sp_watch_rf = NULL; sp_st_rf = NULL; sp_stopping = sp_gone_said = 0; sp_test_two_rooms = 0;
    InterlockedExchange(&sp_watch_req, -1);
    rp_mem_len = 0; rp_mem_session = 0; rp_mem_hub = NULL; rp_mem_opp = -1; rp_mem_done = rp_mem_decisions = 0;
    free(*(uint8_t **)(rfA + 0x298)); free(*(uint8_t **)(rfB + 0x298));
    free(rfA); free(rfB); free(hdr);
    self_test_privhands();                      /* v10.6.61 */
}

#include "privhands.c"    /* v10.6.61: room setting Private Hands (uses the watch state above) */
