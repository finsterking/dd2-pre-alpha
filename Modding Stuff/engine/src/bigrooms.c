/* ---- v10.6.106 rooms of up to 16 players (#included by vgdd2_engine.c before spectate.c) ----------------------
 *
 * User (2026-11-14): "currently the room limit is 6 (we increased it from 4) ... I still want to do it if it's
 * possible." Up to v10.6.105 a room held 2-6 members because every network structure of a room has 6 member slots.
 * This module gives all of them RM_SLOTS (16) slots, so a room holds up to 16 members at up to 8 tables. Research
 * 2026-11-14 (session "Room limit increase"): modding/re/bigrooms_sites.py (the byte patches, generated into
 * bigrooms_sites.h with the old bytes checked against the exe), names.txt block "Rooms of up to 16 players".
 *
 * What has 6 slots in the game, and what this does about it (everything goes in, or nothing: g_rm_on):
 *  - SteamNetworkClient (0xc50, singleton 0x140bfd240): member records +0x30f, SteamIDs +0x999, per-sender receive
 *    queues +0xa38 -> moved to a tail (object 0x2340: CL_MEM / CL_IDS / CL_Q); every instruction that addressed them
 *    patched; ctor 0x140039ba0 / deleting dtor 0x14003a4c0 wrapped to build / destroy the 16 tail queues; the
 *    departed-slot list reserve 6 -> 16. P2P auth set (client +0xa20, 6 players + an int at +0x30): grown to 16
 *    pointers + the int at +0x80 (AU_SIZE); its init / clear / get / add functions replaced (rm_auth_*).
 *  - SteamNetworkServer (0xa88, 0x140bfd250): connections +0x1c0, pending +0x280, member infos +0x3f8 -> tail
 *    (0x2010; the conn tables at 0x55 << 5 / 0x65 << 5 because the game addresses them as (slot + k) << 5 with an
 *    8-bit k); ctor 0x14003d8d0 wrapped to clear the tail.
 *  - The member list (type 4, 0x6c4 bytes = 6 slots, built on net_server_update's stack, read by
 *    net_client_apply_members 0x14003cc60) is now this engine's own message on both ends, sized by the room:
 *    {u32 4, u16 RM_MAGIC, u8 n, u8 0, u8 present[n], n x 0x117 records, n x u64 SteamIDs} (rm_build_members,
 *    rm_apply_members; mid hooks 0x14003f129 server, 0x14003b980 client; the client's size check 0x14003b96c lets
 *    any size through to the engine).
 *  - SocketBase's peer table (6 x 0x34 from +0x0c, disp8 everywhere) grows in place to 16; SocketSteam's own fields
 *    behind it (+0x148..+0x160) move by SK_D, object 0x160 -> SK_SIZE; the game's copier of those fields
 *    0x14039d480 is shared with another class, so its 12 SocketSteam callers call rm_sock_copy (near stub).
 *  - The room hub (class Msger, 0x4a0, always inside another object) has 6 per-peer queues at +0x48: queues 6..15
 *    live in a side table keyed by the hub (rm_hub_*): created by its ctor (mid hook 0x1402b541f), freed by its dtor
 *    (0x1402b568f), used by hub_pop (0x1402b5cec), hub_pump (0x1402b629e) and the drain 0x1402b5af0; the
 *    disconnect-all 0x1402b5d80 replaced.
 *  - menu::RoomNegotiator: its entry (0x18) / invite (8) vectors reserved for 6 and filled without growing ->
 *    reserved for 16; the owner's table broadcast (kind 6 type 3: 6 fixed 16-byte records on the stack) built by
 *    rm_neg_send (0x140204a54) with every entry and read by rm_neg_recv (0x1402043b5) with any record count.
 *  - menu::RoomFight: the table status list and cell panel (3) -> 8; the table list is a real ScrollList (3 rows
 *    visible) that scrolls by itself but whose drawing ignores the scroll: rm_room_frame moves the layout part
 *    0x1ff (the first table's y, fightmenu sheet, also used for the selected table's buttons) up by the rows
 *    scrolled, the draw skips tables out of view (0x14021ce9d) and keeps the game's stencil numbers 0x75..0x77
 *    (0x14021d0e6); TABLE digits 0x62 + t exist for 1..9.
 *  - The creation window's Capacity popup (spectate.c rc_popup_cb) offers 2, 3, 4, 5, 6, 8, 12, 16 (a WindowSelect
 *    popup grows with its items; 6 rows were tested in game).
 * Engine modules that walk the room's members use rm_slots() / rm_member() / rm_member_id() (the old 6-slot layout
 * when this is off).
 * Everyone in a room needs this engine (the member list and table broadcast are new messages; other packages
 * never meet anyway: lobby tag).
 */
#include "bigrooms_sites.h"

#define RM_MAGIC        0x4D52u                 /* "RM" in the member list */
#define RM_TABLES       (RM_SLOTS / 2)
#define RM_VIEW         3                       /* tables the room screen shows at once */
#define RM_HUBS         8                       /* hubs alive at once (room + fight menus: 1-2 in practice) */
#define RM_NEG_MIN      0x68                    /* the game's receive copies 0x68 bytes of a table broadcast */

static int g_rm_on;                             /* every patch and hook in */
static int g_rm_sites_ok, g_rm_hooks_ok;

/* ---- accessors for the other modules ---- */
static int rm_slots(void) { return g_rm_on ? RM_SLOTS : 6; }
static uint8_t *rm_member(uint8_t *cl, int slot)
{
    if (!cl || slot < 0 || slot >= rm_slots()) return NULL;
    return cl + (g_rm_on ? CL_MEM : 0x30F) + (size_t)slot * RM_REC;
}
static uint64_t rm_member_id(const uint8_t *cl, int slot)
{
    uint64_t id;
    if (!cl || slot < 0 || slot >= rm_slots()) return 0;
    memcpy(&id, cl + (g_rm_on ? CL_IDS : 0x999) + (size_t)slot * 8, 8);
    return id;
}

/* ---- game functions ---- */
typedef uint32_t (*RmFramesFn)(void);
typedef uint8_t (*RmIdValidFn)(const uint64_t *id);
typedef void *(*RmAllocFn)(size_t size, uint32_t align, uint32_t flags, void *ctx);
typedef void (*RmFreeFn)(void *p, size_t size);
typedef void (*RmObjFn)(void *p);
typedef int (*RmPlStateFn)(void *p);
typedef void *(*RmPlCtorFn)(void *mem, uint64_t id, int32_t k);
typedef void *(*RmCtxInitFn)(void *ctx);
typedef uint64_t *(*RmGetIdFn)(void *self, uint64_t *out);
typedef int (*RmSendFn)(void *iface, uint32_t conn, const void *data, uint32_t size, int flags, int64_t *out);
typedef uint8_t (*RmApplyRecFn)(uint8_t *neg, const uint8_t *rec);
typedef void (*RmHubSendFn)(void *hub, int kind, const void *data, uint32_t size, int32_t slot);
typedef int32_t (*RmSockIdxFn)(void *sock, int32_t slot);
typedef void (*RmSockRemoveFn)(void *sock, int32_t slot);
typedef void *(*RmQInitFn)(void *q, int n, void *heap, void *ctx);
typedef void *(*RmCtorFn)(void *self);
typedef void *(*RmDtorFn)(void *self, uint32_t flags);
typedef void (*RmDrainFn)(uint8_t *hub, int32_t i);
typedef void (*RmSetupFn)(uint8_t *rf);
typedef void *(*RmGetFn)(void *a);
typedef void *(*RmGetIFn)(void *a, int i);

static RmFramesFn rm_frames;
static RmIdValidFn rm_id_valid;
static RmAllocFn rm_alloc;
static RmFreeFn rm_free;
static RmObjFn rm_pl_dtor, rm_pl_begin, rm_q_make, rm_q_unmake;
static RmPlStateFn rm_pl_state;
static RmPlCtorFn rm_pl_ctor;
static RmApplyRecFn rm_apply_rec;
static RmHubSendFn rm_hub_send;
static RmSockIdxFn rm_sock_idx;
static RmSockRemoveFn rm_sock_remove;
static RmQInitFn rm_q_init;
static RmGetFn rm_sheet_owner;
static RmGetIFn rm_sheet_of, rm_list_of;
static RmCtorFn rm_cl_ctor_orig, rm_sv_ctor_orig;
static RmDtorFn rm_cl_dtor_orig;
static RmDrainFn rm_drain_orig;
static RmSetupFn rm_setup_orig;

/* my SteamID (SteamUser()->GetSteamID(), as the game asks it: SteamInternal_ContextInit(0x140aa6010)) */
static uint64_t rm_my_id(void)
{
    uint64_t id = 0;
    __try {
        RmCtxInitFn ci = *(RmCtxInitFn *)RVA(0x1406aade0);
        void **ctx = ci ? (void **)ci(RVA(0x140aa6010)) : NULL;
        void *user = ctx ? *ctx : NULL;
        if (user) ((RmGetIdFn)(*(void ***)user)[2])(user, &id);
    } __except (EXCEPTION_EXECUTE_HANDLER) { id = 0; }
    return id;
}

/* ---- P2P auth set (client +0xa20): 16 SteamP2PAuthPlayer* (0x860 each), the game's int after them ---- */
typedef struct { uint8_t *pl[RM_SLOTS]; int32_t k, pad; } RmAuth;

static RmAuth *rm_auth_init(RmAuth *a) { memset(a, 0, AU_SIZE); return a; }                 /* 0x14003fec0 */
static void rm_auth_drop(RmAuth *a, int slot)                                               /* as 0x140040180 */
{
    if (a->pl[slot]) { rm_pl_dtor(a->pl[slot]); rm_free(a->pl[slot], 0x860); a->pl[slot] = NULL; }
}
static void rm_auth_clear(RmAuth *a)                                                        /* 0x14003fee0 */
{
    int i;
    for (i = 0; i < RM_SLOTS; i++) rm_auth_drop(a, i);
}
static uint8_t *rm_auth_make(RmAuth *a, int slot, uint64_t id)
{
    uint8_t ctx[16];
    void *mem;
    if (a->pl[slot]) return a->pl[slot];
    mem = rm_alloc(0x860, 0x10, 0, ctx);
    a->pl[slot] = mem ? (uint8_t *)rm_pl_ctor(mem, id, a->k) : NULL;
    return a->pl[slot];
}
static void rm_auth_get(RmAuth *a, int32_t slot, uint64_t id, uint8_t begin)               /* 0x140040090 */
{
    uint8_t *p;
    if ((uint32_t)slot >= RM_SLOTS) return;
    p = rm_auth_make(a, slot, id);
    if (begin && p && rm_pl_state(p) < 3) rm_pl_begin(p);
}
static void rm_auth_add(RmAuth *a, int32_t slot, uint64_t id)                              /* 0x1400401d0 */
{
    if ((uint32_t)slot >= RM_SLOTS) return;
    rm_auth_make(a, slot, id);
}
/* 0x140040250 `mov [rcx+0x30], edx` (the connection handle, from 0x14003b290 when the link to the server is made):
   +0x30 is player 7's pointer in the 16-slot set (v10.6.106 crashed there: the host's net_client_update checked
   slot 6 -> 0x140040420 -> IsValid(handle + 0x20)) */
static void rm_auth_set_k(RmAuth *a, int32_t k) { a->k = k; }

/* ---- client / server objects ---- */
static void *rm_cl_ctor(uint8_t *cl)
{
    int i;
    uint8_t *r = (uint8_t *)rm_cl_ctor_orig(cl);
    memset(cl + CL_OLD, 0, CL_Q - CL_OLD);      /* members, ids (CSteamID zero = none) */
    for (i = 0; i < RM_SLOTS; i++) rm_q_make(cl + CL_Q + (size_t)i * 0x50);
    return r;
}
static void *rm_cl_dtor(uint8_t *cl, uint32_t flags)
{
    int i;
    for (i = RM_SLOTS - 1; i >= 0; i--) rm_q_unmake(cl + CL_Q + (size_t)i * 0x50);
    return rm_cl_dtor_orig(cl, flags);
}
static void *rm_sv_ctor(uint8_t *sv)
{
    uint8_t *r = (uint8_t *)rm_sv_ctor_orig(sv);
    memset(sv + SV_OLD, 0, SV_SIZE - SV_OLD);
    return r;
}

/* ---- the member list ---- */
static uint32_t rm_members_size(int n) { return 8u + (uint32_t)n + (uint32_t)n * RM_REC + (uint32_t)n * 8u; }

/* server: what net_server_update sends every ~17 frames (to the connected slots below its slot count).
   v10.6.141 (2026-11-16 first 6-player test: "players can't join a 3rd table sometimes", the tables flipping between
   old and new states, waiting members' messages to the fighters unanswered for up to 69 s): a member only takes hub
   messages from a sender its member list knows (net_client_receive 503 looks the sender's SteamID up in CL_IDS), and
   the game sends the list UNRELIABLY; v10.6.106-140 always sent all 16 slots (4.6 KB, ~4 fragments) where the game
   sent 1.7 KB, so busy links (the fighters') could go a long time without a whole list = without the new member.
   Now the list stops at the highest connected slot (the client clears the slots after it), and a list that differs
   from the last one sent reliably goes out reliably (at most every RM_REL_MS); unchanged copies (unreliable, as the
   game's) only every RM_COPY_MS instead of ~3.6 times a second: the host relays every fight's messages too, and the
   user felt fights slow down with more than 4 people (16-slot lists: ~100 KB/s of host upload with 6 members). The
   client keeps no timer on the list (+0xa30 "last message" is written by any message, read nowhere). */
#define RM_REL_MS  500
#define RM_COPY_MS 2000
static uint8_t g_rm_msg[8 + RM_SLOTS + RM_SLOTS * RM_REC + RM_SLOTS * 8];
static uint32_t rm_build_members(const uint8_t *sv, uint8_t *m)
{
    int cap = *(const int32_t *)(sv + 0x3A0), n = 1, i;
    if (cap > RM_SLOTS) cap = RM_SLOTS;
    for (i = 0; i < cap; i++) if (sv[SV_CONN + (size_t)i * 0x20]) n = i + 1;   /* up to the highest connected slot */
    memset(m, 0, rm_members_size(n));
    *(uint32_t *)m = 4;
    *(uint16_t *)(m + 4) = RM_MAGIC;
    m[6] = (uint8_t)n;
    for (i = 0; i < n; i++) {
        const uint8_t *c = sv + SV_CONN + (size_t)i * 0x20;
        uint8_t *rec = m + 8 + n + (size_t)i * RM_REC;
        m[8 + i] = c[0];
        memcpy(rec, sv + SV_INFO + (size_t)i * RM_REC, RM_REC);
        rec[0x4C] = 1;                          /* as the game: every record says present, the flags say who is */
        memcpy(m + 8 + n + (size_t)n * RM_REC + (size_t)i * 8, c + 1, 8);
    }
    return rm_members_size(n);
}
static uint32_t rm_hash(const uint8_t *p, uint32_t n)
{
    uint32_t h = 2166136261u;
    while (n--) h = (h ^ *p++) * 16777619u;
    return h;
}
/* 8 (reliable) when this list differs from the last one sent reliably and RM_REL_MS have passed, else 0 */
static const uint8_t *g_rm_rel_sv;
static uint32_t g_rm_rel_hash;
static uint64_t g_rm_rel_tick, g_rm_copy_tick;
static uint32_t g_rm_host_mask;                 /* connected slots the host's log last named */
/* 8 = send reliably (changed), 0 = an unreliable copy is due, -1 = nothing to send this time */
static int rm_members_flags(const uint8_t *sv, uint32_t h, uint64_t now)
{
    if (sv != g_rm_rel_sv) { g_rm_rel_sv = sv; g_rm_rel_hash = 0; g_rm_rel_tick = 0; g_rm_copy_tick = 0; g_rm_host_mask = 0; }
    if (h != g_rm_rel_hash && (!g_rm_rel_tick || now - g_rm_rel_tick >= RM_REL_MS)) {
        g_rm_rel_hash = h;
        g_rm_rel_tick = g_rm_copy_tick = now ? now : 1;
        return 8;
    }
    if (h == g_rm_rel_hash && g_rm_copy_tick && now - g_rm_copy_tick < RM_COPY_MS) return -1;
    if (h != g_rm_rel_hash) return -1;          /* a change waits for its reliable send (RM_REL_MS) */
    g_rm_copy_tick = now ? now : 1;
    return 0;
}
static int g_rm_sent, g_rm_sent_rel;
static void rm_server_update_cb(Regs *r)
{
    uint8_t *sv = (uint8_t *)r->rdi;
    uint32_t size, mask = 0;
    int i, n, lim, flags;
    r->resume = (uint64_t)RVA(0x14003f305);
    __try {
        *(uint64_t *)(sv + 0x1B0) = rm_frames();
        size = rm_build_members(sv, g_rm_msg);
        n = g_rm_msg[6];
        lim = *(const int32_t *)(sv + 0x190);
        flags = rm_members_flags(sv, rm_hash(g_rm_msg, size), GetTickCount64());
        if (flags < 0) return;                  /* unchanged and a copy went out lately */
        for (i = 0; i < n; i++) if (g_rm_msg[8 + i]) mask |= 1u << i;
        if (mask != g_rm_host_mask) {
            char line[96];
            int k, o = 0;
            for (k = 0; k < RM_SLOTS && o < (int)sizeof line - 4; k++)
                if (mask >> k & 1) o += sprintf_s(line + o, sizeof line - o, " %d", k);
            line[o] = 0;
            elog("rooms: host: connected slots%s (member list %u bytes, sent reliably on each change)", o ? line : " none", size);
            g_rm_host_mask = mask;
        }
        for (i = 0; i < n; i++) {
            const uint8_t *c = sv + SV_CONN + (size_t)i * 0x20;
            void *iface = *(void **)(sv + 0x1A0);
            int64_t num = 0;
            if (!c[0] || i >= lim || !iface) continue;
            ((RmSendFn)(*(void ***)iface)[0x58 / 8])(iface, *(const uint32_t *)(c + 0x18), g_rm_msg, size, flags, &num);
            g_rm_sent++;
            if (flags) g_rm_sent_rel++;
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        elog("rooms: fault while sending the member list");
    }
}

/* client: a member list from the server (net_client_receive, type 4) */
static int rm_apply_members(uint8_t *cl, const uint8_t *m, uint32_t size)
{
    int n, slots, cnt, s, me;
    const uint8_t *present, *recs, *ids;
    RmAuth *auth;
    if (size < 8 || *(const uint32_t *)m != 4 || *(const uint16_t *)(m + 4) != RM_MAGIC) return 0;
    n = m[6];
    if (n < 1 || n > RM_SLOTS || size != rm_members_size(n)) return 0;
    present = m + 8;
    recs = present + n;
    ids = recs + (size_t)n * RM_REC;
    slots = *(const int32_t *)(cl + 0x190);
    cnt = slots < RM_SLOTS ? slots : RM_SLOTS;  /* v10.6.141: every slot; past the list's n = nobody there */
    auth = *(RmAuth **)(cl + 0xA20);
    if (auth) {                                 /* as net_client_apply_members: P2P auth of the others */
        uint64_t my = rm_my_id(), id, *cur;
        if (cl[0x188]) {
            for (s = 1; s < cnt; s++) {
                id = 0;
                if (s < n) memcpy(&id, ids + (size_t)s * 8, 8);
                cur = (uint64_t *)(cl + CL_IDS + (size_t)s * 8);
                if (id == my || id == *cur) continue;
                if (rm_id_valid(cur)) rm_auth_drop(auth, s);
                if (rm_id_valid(&id)) rm_auth_add(auth, s, id);
            }
        } else if (cnt > 0) {
            memcpy(&id, ids, 8);
            cur = (uint64_t *)(cl + CL_IDS);
            if (id != my && id != *cur) {
                if (rm_id_valid(cur)) rm_auth_drop(auth, 0);
                if (rm_id_valid(&id)) rm_auth_get(auth, 0, id, 1);
            }
        }
    }
    me = *(const int32_t *)(cl + 0x1F4);
    for (s = 0; s < cnt; s++) {
        uint8_t *mem = cl + CL_MEM + (size_t)s * RM_REC;
        const uint8_t *rec = recs + (size_t)s * RM_REC;
        if (s >= n) { memset(cl + CL_IDS + (size_t)s * 8, 0, 8); mem[0x4C] = 0; continue; }
        memcpy(cl + CL_IDS + (size_t)s * 8, ids + (size_t)s * 8, 8);
        if (!present[s]) { mem[0x4C] = 0; continue; }
        if (strnlen((const char *)mem + 4, 0x40) && !strnlen((const char *)rec + 4, 0x40)) continue;   /* keep the name */
        memcpy(mem, rec, RM_REC);
        mem[0x4C] = 1;
        mem[0x4D] = (uint8_t)(s == me);
    }
    return 1;
}
static int g_rm_applied, g_rm_refused;
/* v10.6.141 diagnostics: who the member list says is here (log on change), and gaps between lists */
static const uint8_t *g_rm_cl_seen;
static uint32_t g_rm_cl_mask;
static uint64_t g_rm_list_tick;                 /* last member list taken (0 = none in this room yet) */
static int g_rm_list_gap;                       /* a gap was logged */
static uint32_t rm_present_mask(const uint8_t *cl)
{
    uint32_t m = 0;
    int s, slots = *(const int32_t *)(cl + 0x190);
    if (slots > RM_SLOTS) slots = RM_SLOTS;
    for (s = 0; s < slots; s++) if (cl[CL_MEM + (size_t)s * RM_REC + 0x4C]) m |= 1u << s;
    return m;
}
static void rm_note_members(const uint8_t *cl)
{
    uint32_t m = rm_present_mask(cl), ch;
    uint64_t now = GetTickCount64();
    int s;
    if (g_rm_list_gap) elog("rooms: member list back after %.1f s", (now - g_rm_list_tick) / 1000.0);
    g_rm_list_gap = 0;
    g_rm_list_tick = now;
    if (cl != g_rm_cl_seen) { g_rm_cl_seen = cl; g_rm_cl_mask = 0; }
    ch = m ^ g_rm_cl_mask;
    for (s = 0; s < RM_SLOTS && ch; s++) {
        const uint8_t *mem = cl + CL_MEM + (size_t)s * RM_REC;
        if (!(ch >> s & 1)) continue;
        if (m >> s & 1) elog("rooms: slot %d is here (%.40s)%s", s, mem[4] ? (const char *)mem + 4 : "no name yet",
                             s == *(const int32_t *)(cl + 0x1F4) ? ", me" : "");
        else elog("rooms: slot %d left", s);
    }
    g_rm_cl_mask = m;
}
static void rm_client_receive_cb(Regs *r)
{
    uint8_t *cl = (uint8_t *)r->rsi;
    if (*(const int32_t *)(cl + 0x140) != 4) { r->resume = (uint64_t)RVA(0x14003bc5a); return; }
    r->resume = (uint64_t)RVA(0x14003bc50);
    __try {
        if (rm_apply_members(cl, (const uint8_t *)r->r14, (uint32_t)r->rbx)) { g_rm_applied++; rm_note_members(cl); }
        else if (g_rm_refused++ < 5) elog("rooms: member list refused (%u bytes, not this engine's or not this room's)", (uint32_t)r->rbx);
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        elog("rooms: fault while reading the member list");
    }
}

/* ---- SocketSteam fields behind the grown peer table ---- */
static uint8_t *rm_sock_copy(const uint8_t *sock, uint8_t *out) { memcpy(out, sock + 0x148 + SK_D, 0x18); return out; }

/* ---- hub (Msger) per-peer queues 6..15 ---- */
typedef struct { uint8_t *hub; void *q[RM_SLOTS - 6]; } RmHubSide;
static RmHubSide g_rm_hub[RM_HUBS];
static int g_rm_hub_lost;

static RmHubSide *rm_hub_side(const uint8_t *hub)
{
    int i;
    for (i = 0; i < RM_HUBS; i++) if (g_rm_hub[i].hub == hub) return &g_rm_hub[i];
    return NULL;
}
static void *rm_hub_queue(uint8_t *hub, int32_t idx)
{
    RmHubSide *s;
    if (idx < 6) return *(void **)(hub + 0x48 + (int64_t)idx * 8);     /* -1 = +0x40 as the game */
    s = idx < RM_SLOTS ? rm_hub_side(hub) : NULL;
    return s ? s->q[idx - 6] : NULL;
}
/* hub ctor, after its 6 per-peer queues (rbx = hub) */
static void rm_hub_ctor_cb(Regs *r)
{
    uint8_t *hub = (uint8_t *)r->rbx, ctx[16];
    RmHubSide *s = rm_hub_side(hub);
    int i;
    if (!s) s = rm_hub_side(NULL);
    if (!s) { if (g_rm_hub_lost++ < 3) elog("rooms: more than %d hubs at once: queues 7-16 missing", RM_HUBS); return; }
    memset(s, 0, sizeof *s);
    s->hub = hub;
    for (i = 0; i < RM_SLOTS - 6; i++) {
        void *q = rm_alloc(0x50, 0x10, 0, ctx);
        s->q[i] = q ? rm_q_init(q, 0x20, *(void **)(hub + 0x78), ctx) : NULL;
    }
}
/* hub dtor, where it deletes per-peer queue 0 (rbx = hub, rdi = 0): delete it and ours */
static void rm_hub_dtor_cb(Regs *r)
{
    uint8_t *hub = (uint8_t *)r->rbx;
    void *q = *(void **)(hub + 0x48);
    RmHubSide *s = rm_hub_side(hub);
    int i;
    r->resume = (uint64_t)RVA(0x1402b56a2);
    if (q) ((RmDtorFn)(*(void ***)q)[0])(q, 1);
    if (!s) return;
    for (i = 0; i < RM_SLOTS - 6; i++)
        if (s->q[i]) ((RmDtorFn)(*(void ***)s->q[i])[0])(s->q[i], 1);
    memset(s, 0, sizeof *s);
}
/* hub_pop kind 6: the queue of the sender's peer entry */
static void rm_hub_pop_cb(Regs *r)
{
    uint8_t *hub = (uint8_t *)r->rdi;
    int32_t idx = rm_sock_idx((void *)r->rcx, (int32_t)r->r8);
    void *q = rm_hub_queue(hub, idx);
    r->rax = (uint32_t)idx;
    r->rdx = (uint64_t)(int64_t)idx;
    r->rcx = (uint64_t)(q ? q : *(void **)(hub + 0x48));     /* a lost side queue: peer 0's (never NULL) */
    r->resume = (uint64_t)RVA(0x1402b5d06);
}
/* hub_pump: a kind-6 message from slot [rbp+0x28] into its peer's queue */
static void rm_hub_pump_cb(Regs *r)
{
    uint8_t *hub = (uint8_t *)r->rbx;
    int32_t slot = *(const int32_t *)(r->rbp + 0x28), idx;
    void *q;
    r->rdx = (uint32_t)slot;
    idx = rm_sock_idx(*(void **)(hub + 0x80), slot);
    q = rm_hub_queue(hub, idx);
    r->rax = (uint32_t)idx;
    r->rcx = (uint64_t)(q ? q : *(void **)(hub + 0x48));
    r->resume = (uint64_t)RVA(0x1402b62b5);
}
/* drain peer queue i: ours through a stand-in hub that holds just that queue and the heap */
static void rm_drain(uint8_t *hub, int32_t i)
{
    uint8_t fake[0x90];
    void *q;
    if (i < 6) { rm_drain_orig(hub, i); return; }
    q = rm_hub_queue(hub, i);
    if (!q) return;
    memset(fake, 0, sizeof fake);
    *(void **)(fake + 0x48) = q;
    *(void **)(fake + 0x78) = *(void **)(hub + 0x78);
    rm_drain_orig(fake, 0);
}
/* 0x1402b5d80: drop every peer, then the hub is disconnected (+0x488 = 2) */
static void rm_hub_disconnect_all(uint8_t *hub)
{
    int s;
    for (s = 0; s < RM_SLOTS; s++) {
        void *sock = *(void **)(hub + 0x80);
        if (!sock) break;
        rm_sock_remove(sock, s);
    }
    *(int32_t *)(hub + 0x488) = 2;
}

/* ---- RoomNegotiator: the owner's table broadcast ---- */
static uint8_t g_rm_neg[8 + 16 * RM_SLOTS];
static uint32_t rm_neg_build(const uint8_t *neg, uint8_t *m)
{
    int count = *(const int32_t *)(neg + 0x4C), recs, i;
    const uint8_t *e = *(uint8_t *const *)(neg + 0x58);
    uint32_t size;
    if (count < 0 || !e) count = 0;
    if (count > RM_SLOTS - 1) count = RM_SLOTS - 1;
    recs = 1 + count;
    size = 8u + 16u * (uint32_t)recs;
    if (size < RM_NEG_MIN) size = RM_NEG_MIN;
    memset(m, 0, size);
    for (i = 0; 8 + 16 * i < (int)size; i++) *(int32_t *)(m + 8 + 16 * i + 4) = -1;   /* unused: type 0, slot -1 */
    *(int32_t *)m = 3;
    *(int32_t *)(m + 4) = *(const int32_t *)(neg + 0x38);
    *(int32_t *)(m + 8) = 3;                    /* my record: {3, slot, seat, +0x70, +0x71, owner, 0} */
    *(int32_t *)(m + 12) = *(const int32_t *)(neg + 0x38);
    *(int32_t *)(m + 16) = *(const int32_t *)(neg + 0x6C);
    m[20] = neg[0x70];
    m[21] = neg[0x71];
    m[22] = neg[0x28];
    m[23] = 0;
    for (i = 0; i < count; i++) memcpy(m + 24 + 16 * i, e + (size_t)i * 0x18, 16);
    return size;
}
static int g_rm_neg_sent;
static void rm_neg_send_cb(Regs *r)
{
    uint8_t *neg = (uint8_t *)r->rbx;
    uint32_t size;
    int count, i;
    const uint8_t *e;
    r->resume = (uint64_t)RVA(0x140204c55);
    *(int32_t *)(neg + 0x68) = 3;
    __try {
        size = rm_neg_build(neg, g_rm_neg);
        count = *(const int32_t *)(neg + 0x4C);
        e = *(uint8_t *const *)(neg + 0x58);
        for (i = 0; e && i < count; i++) {
            rm_hub_send(*(void **)(neg + 0x30), 6, g_rm_neg, size, *(const int32_t *)(e + (size_t)i * 0x18 + 4));
            g_rm_neg_sent++;
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        elog("rooms: fault while sending the table broadcast");
    }
}
static int rm_neg_apply(uint8_t *neg, const uint8_t *m, uint32_t size)
{
    int n, i;
    if (size < 8 + 16) return 0;
    n = (int)((size - 8) / 16);
    if (n > RM_SLOTS) n = RM_SLOTS;
    for (i = 0; i < n; i++) {
        __declspec(align(16)) uint8_t rec[16];
        memcpy(rec, m + 8 + 16 * i, 16);
        rm_apply_rec(neg, rec);
    }
    return n;
}
static void rm_neg_recv_cb(Regs *r)
{
    const uint8_t *m = *(const uint8_t *const *)(r->rsp + 0x48);
    uint32_t size = *(const uint32_t *)(r->rsp + 0x40);
    r->resume = (uint64_t)RVA(0x1402043dd);
    __try {
        if (m) rm_neg_apply((uint8_t *)r->rbx, m, size);
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        elog("rooms: fault while reading a table broadcast");
    }
}

/* ---- room screen: more than 3 tables ---- */
static uint8_t *g_rm_part_sheet;                /* the fightmenu sheet whose part 0x1ff we moved */
static int16_t g_rm_part_y0, g_rm_part_set;     /* its own y, what we wrote last */
static int g_rm_part_moved;
static int32_t g_rm_top;                        /* first table shown */
static int32_t g_rm_tables;                     /* tables of the room drawn last */

static uint8_t *rm_tables_sheet(void)
{
    void *owner = *(void **)RVA(0x140d10e20);
    owner = owner ? rm_sheet_owner(owner) : NULL;
    return owner ? (uint8_t *)rm_sheet_of(owner, 2) : NULL;
}
static uint8_t *rm_part(uint8_t *sheet, int id)
{
    uint8_t *parts = sheet ? *(uint8_t **)(sheet + 0x28) : NULL;
    return parts ? parts + (size_t)id * 0x34 : NULL;
}
static void rm_part_restore(void)
{
    uint8_t *p;
    if (!g_rm_part_moved) return;
    __try {
        p = rm_part(g_rm_part_sheet, 0x1FF);
        if (p && *(int16_t *)(p + 0xA) == g_rm_part_set) *(int16_t *)(p + 0xA) = g_rm_part_y0;
    } __except (EXCEPTION_EXECUTE_HANDLER) {}
    g_rm_part_moved = 0;
}
/* the first table to show for the list's scroll (px), 0..tables-3 */
static int32_t rm_top_for(float scroll, int h, int tables)
{
    int32_t top;
    if (tables <= RM_VIEW || h <= 0 || !(scroll == scroll) || scroll <= 0.0f) return 0;
    top = (int32_t)((scroll + (float)h * 0.5f) / (float)h);
    if (top > tables - RM_VIEW) top = tables - RM_VIEW;
    return top < 0 ? 0 : top;
}
/* every room update (spectate.c's RoomFight update hook, after the game's) */
static void rm_room_frame(uint8_t *rf)
{
    uint8_t *list, *sheet, *py, *ph;
    int tables, h;
    if (!g_rm_on || !rf) return;
    if (*(const int32_t *)(rf + 0x118) >= 28) { rm_part_restore(); g_rm_top = 0; g_rm_tables = 0; g_rm_list_tick = 0; return; }
    {   /* v10.6.141: no member list from the host for a while (members we may not know about) */
        const uint8_t *cl = *(uint8_t *const *)RVA(0x140bfd240);
        uint64_t now = GetTickCount64();
        if (cl && g_rm_list_tick && !g_rm_list_gap && now - g_rm_list_tick > 3000) {
            g_rm_list_gap = 1;
            elog("rooms: no member list from the host for 3 s (new members' messages are dropped until one comes)");
        }
    }
    __try {
        list = (uint8_t *)rm_list_of(rf + 0x5A00, 0);
        tables = list ? *(const int32_t *)(list + 8) : 0;
        g_rm_tables = tables;
        sheet = rm_tables_sheet();
        py = rm_part(sheet, 0x1FF);
        ph = rm_part(sheet, 0x206);
        if (!py || !ph) { g_rm_top = 0; return; }
        if (!g_rm_part_moved || sheet != g_rm_part_sheet || *(int16_t *)(py + 0xA) != g_rm_part_set) {
            g_rm_part_sheet = sheet;            /* a sheet we never moved (or loaded again) */
            g_rm_part_y0 = *(int16_t *)(py + 0xA);
            g_rm_part_moved = 0;
        }
        h = *(const uint16_t *)(ph + 0xE);
        g_rm_top = tables > RM_VIEW ? rm_top_for(*(const float *)(list + 0x64), h, tables) : 0;
        if (tables <= RM_VIEW) { rm_part_restore(); return; }
        g_rm_part_set = (int16_t)(g_rm_part_y0 - g_rm_top * h);
        *(int16_t *)(py + 0xA) = g_rm_part_set;
        g_rm_part_moved = 1;
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        g_rm_top = 0;
    }
}
/* room_tables_setup builds the table list from part 0x1ff: give it the part's own y */
static void rm_tables_setup(uint8_t *rf)
{
    rm_part_restore();
    g_rm_top = 0;
    rm_setup_orig(rf);
}
/* room_tables_draw, each table (r12d = t): tables out of view are skipped; else the 13 bytes the hook took */
static void rm_table_draw_cb(Regs *r)
{
    int32_t t = (int32_t)r->r12;
    if (g_rm_tables > RM_VIEW && (t < g_rm_top || t >= g_rm_top + RM_VIEW)) {
        r->resume = (uint64_t)RVA(0x14021df4a);
        return;
    }
    r->rcx = 1;                                 /* mov ecx, 1 */
    r->rdi &= ~(uint64_t)0xFF;                  /* xor dil, dil */
    *(uint32_t *)(r->rbp - 0x80) = (uint32_t)r->rdi;   /* mov [rbp-0x80], edi */
    r->resume = (uint64_t)RVA((uint32_t)r->rsi ? 0x14021cef1 : 0x14021ceac);   /* test esi, esi ; jne */
}
/* the table's stencil number: 0x75 + its row on screen (0x75..0x77 as the game) */
static void rm_table_stencil_cb(Regs *r)
{
    int32_t t = *(const int32_t *)(r->rsp + 0x60), row = t;
    if (g_rm_tables > RM_VIEW) row = t - g_rm_top;
    if (row < 0 || row >= RM_TABLES) row = 0;
    r->rax = (uint32_t)t;                       /* mov eax, [rsp+0x60] */
    r->rsi = (uint32_t)(row + 0x75);            /* lea esi, [rax+0x75] */
    *(uint32_t *)(r->rsp + 0x64) = (uint32_t)r->rsi;
    r->rdi = (uint64_t)RVA(0x1407c0118);        /* lea rdi, [rip+...] */
    *(uint64_t *)(r->rsp + 0x70) = r->rdi;
    r->resume = (uint64_t)RVA(0x14021d0fd);
}

/* 0x14004bd80 cell panel "play cell idx" (17 callers): after sitting down at table t the room's state 8 plays cell t
   of its SIDE MENU panel rf+0x4d58, which has 2 cells (0x14021ac97): t >= 2 read past the cells (table 3 in the
   game's 6-rooms, harmless there; table 7 crashed, 2026-11-14). Same work, nothing for a cell that is not there. */
typedef void (*RmAnimPlayFn)(void *a, int x, uint8_t on);
typedef void (*RmAnimPlay2Fn)(void *a, int x, uint8_t on, int y);
static RmAnimPlayFn rm_anim_a;
static RmAnimPlay2Fn rm_anim_b;
static int g_rm_panel_said;
static void rm_panel_play(uint8_t *panel, int32_t idx)
{
    uint8_t *cells = *(uint8_t **)(panel + 0x3F0), *a;
    if (idx < 0 || idx >= *(const int32_t *)(panel + 0x3E4) || !cells) {
        if (g_rm_panel_said++ < 3) elog("rooms: cell %d of a %d-cell panel not played (the room plays the table's number on its side menu)",
                                        idx, *(const int32_t *)(panel + 0x3E4));
        return;
    }
    a = cells + (size_t)idx * 0x28;
    rm_anim_a(a, 0, 1);
    rm_anim_b(a, 0, 1, 0);
}

/* ---- install ---- */
static int rm_write(uint8_t *at, const void *src, size_t n)
{
    DWORD old;
    if (!VirtualProtect(at, n, PAGE_EXECUTE_READWRITE, &old)) return 0;
    memcpy(at, src, n);
    VirtualProtect(at, n, old, &old);
    FlushInstructionCache(GetCurrentProcess(), at, n);
    return 1;
}
/* overwrite a game function's start with a jump to ours (the rest is never run) */
static int rm_replace(const char *name, uint8_t *site, const uint8_t *expect, size_t len, void *target)
{
    uint8_t j[14] = {0xFF, 0x25, 0, 0, 0, 0};
    if (len < 14 || memcmp(site, expect, len) != 0) { elog("rooms: %s: unexpected bytes, NOT replaced", name); return 0; }
    *(uint64_t *)(j + 6) = (uint64_t)target;
    return rm_write(site, j, sizeof j);
}
/* a 14-byte jump to `target` within +-2 GB of the exe (for rel32 calls) */
static uint8_t *rm_near_stub(void *target)
{
    SYSTEM_INFO si;
    uintptr_t gran, a;
    uint8_t *p = NULL;
    GetSystemInfo(&si);
    gran = si.dwAllocationGranularity;
    for (a = ((uintptr_t)g_base & ~(gran - 1)) - gran; a > (uintptr_t)g_base - 0x70000000u && !p; a -= gran)
        p = (uint8_t *)VirtualAlloc((void *)a, 64, MEM_RESERVE | MEM_COMMIT, PAGE_EXECUTE_READWRITE);
    if (!p) return NULL;
    p[0] = 0xFF; p[1] = 0x25; memset(p + 2, 0, 4);
    *(uint64_t *)(p + 6) = (uint64_t)target;
    return p;
}

static void install_bigrooms(void)
{
    static const uint8_t ctor_b[] = {0x48, 0x89, 0x4C, 0x24, 0x08, 0x53, 0x56, 0x57, 0x48, 0x83, 0xEC, 0x30, 0x48, 0x8B, 0xF9};
    static const uint8_t dtor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0xFA, 0x48, 0x8B, 0xD9};
    static const uint8_t drain_b[] = {0x40, 0x55, 0x41, 0x56, 0x48, 0x83, 0xEC, 0x38, 0x48, 0x63, 0xC2, 0x4C, 0x8B, 0xF1,
                                      0x48, 0x8B, 0x6C, 0xC1, 0x48};
    static const uint8_t setup_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7C, 0x24, 0x18};
    static const uint8_t crecv_b[] = {0x83, 0xBE, 0x40, 0x01, 0x00, 0x00, 0x04, 0x0F, 0x85, 0xCD, 0x02, 0x00, 0x00, 0x49, 0x8B, 0xD6};
    static const uint8_t supd_b[] = {0x48, 0x89, 0x9C, 0x24, 0x28, 0x07, 0x00, 0x00, 0x4C, 0x89, 0xB4, 0x24, 0x00, 0x07, 0x00, 0x00};
    static const uint8_t hctor_b[] = {0x40, 0x88, 0xBB, 0x90, 0x04, 0x00, 0x00, 0x40, 0x88, 0xBB, 0x99, 0x04, 0x00, 0x00};
    static const uint8_t hdtor_b[] = {0x48, 0x8B, 0x4B, 0x48, 0x48, 0x85, 0xC9, 0x74, 0x0A, 0x48, 0x8B, 0x01, 0xBA, 0x01, 0x00,
                                      0x00, 0x00};
    static const uint8_t hpop_b[] = {0x41, 0x8B, 0xD0, 0xE8, 0x1C, 0x1A, 0x00, 0x00, 0x48, 0x63, 0xD0, 0x48, 0x8B, 0x4C, 0xD7,
                                     0x48, 0xEB, 0x08};
    static const uint8_t hpump_b[] = {0x8B, 0x55, 0x28, 0x48, 0x8B, 0x8B, 0x80, 0x00, 0x00, 0x00, 0xE8, 0x63, 0x14, 0x00, 0x00,
                                      0x48, 0x63, 0xC8, 0x48, 0x8B, 0x4C, 0xCB, 0x48};
    static const uint8_t nsend_b[] = {0x0F, 0x57, 0xC0, 0xC7, 0x43, 0x68, 0x03, 0x00, 0x00, 0x00, 0x0F, 0x11, 0x45, 0xFF};
    static const uint8_t nrecv_b[] = {0x48, 0x8D, 0x7D, 0xBF, 0xBE, 0x06, 0x00, 0x00, 0x00, 0x66, 0x90, 0x0F, 0x10, 0x07};
    static const uint8_t tdraw_b[] = {0xB9, 0x01, 0x00, 0x00, 0x00, 0x40, 0x32, 0xFF, 0x89, 0x7D, 0x80, 0x85, 0xF6, 0x75, 0x45};
    static const uint8_t tsten_b[] = {0x8B, 0x44, 0x24, 0x60, 0x8D, 0x70, 0x75, 0x89, 0x74, 0x24, 0x64, 0x48, 0x8D, 0x3D, 0x20,
                                      0x30, 0x5A, 0x00, 0x48, 0x89, 0x7C, 0x24, 0x70};
    static const uint8_t ainit_b[] = {0x0F, 0x57, 0xC0, 0xC7, 0x41, 0x30, 0x00, 0x00, 0x00, 0x00, 0x0F, 0x11, 0x01, 0x48};
    static const uint8_t aclear_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC};
    static const uint8_t aget_b[] = {0x83, 0xFA, 0x05, 0x0F, 0x87, 0x99, 0x00, 0x00, 0x00, 0x48, 0x89, 0x5C, 0x24, 0x08};
    static const uint8_t aadd_b[] = {0x83, 0xFA, 0x05, 0x77, 0x74, 0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24};
    static const uint8_t ak_b[] = {0x89, 0x51, 0x30, 0xC3, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC};
    static const uint8_t play_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x63, 0xC2, 0x41, 0xB0, 0x01, 0x48, 0x8D};
    static const uint8_t hdisc_b[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xD9, 0x48, 0x8B, 0x89, 0x80, 0x00};
    size_t i, nsites = sizeof g_rm_sites / sizeof g_rm_sites[0], ncalls = sizeof g_rm_copier_calls / sizeof g_rm_copier_calls[0];
    uint8_t *stub;
    int ok;

    rm_frames = (RmFramesFn)RVA(0x1403dd6e0);
    rm_id_valid = (RmIdValidFn)RVA(0x14003b640);
    rm_alloc = (RmAllocFn)RVA(0x1403a4a80);
    rm_free = (RmFreeFn)RVA(0x1405fc660);
    rm_pl_dtor = (RmObjFn)RVA(0x140040350);
    rm_pl_begin = (RmObjFn)RVA(0x1400407a0);
    rm_pl_state = (RmPlStateFn)RVA(0x1400404d0);
    rm_pl_ctor = (RmPlCtorFn)RVA(0x140040270);
    rm_q_make = (RmObjFn)RVA(0x14003a2b0);
    rm_q_unmake = (RmObjFn)RVA(0x14003a1f0);
    rm_apply_rec = (RmApplyRecFn)RVA(0x140204c90);
    rm_hub_send = (RmHubSendFn)RVA(0x1402b60b0);
    rm_sock_idx = (RmSockIdxFn)RVA(0x1402b7710);
    rm_sock_remove = (RmSockRemoveFn)RVA(0x1402b74b0);
    rm_q_init = (RmQInitFn)RVA(0x1402b5040);
    rm_sheet_owner = (RmGetFn)RVA(0x140380f50);
    rm_sheet_of = (RmGetIFn)RVA(0x14035c690);
    rm_list_of = (RmGetIFn)RVA(0x140073930);
    rm_anim_a = (RmAnimPlayFn)RVA(0x1402bc540);
    rm_anim_b = (RmAnimPlay2Fn)RVA(0x1402bc5b0);

    /* everything checked before anything changes: a half-moved table would corrupt memory */
    ok = 1;
    for (i = 0; i < nsites; i++) {
        const RmSite *s = &g_rm_sites[i];
        if (memcmp(RVA(s->va), s->old, s->len) != 0) { elog("rooms: unexpected bytes at %p (%s)", (void *)RVA(s->va), s->what); ok = 0; }
    }
    for (i = 0; i < ncalls; i++) {
        uint8_t *c = RVA(g_rm_copier_calls[i]);
        if (c[0] != 0xE8 || c + 5 + *(int32_t *)(c + 1) != RVA(0x14039d480)) { elog("rooms: copier call %p moved", (void *)c); ok = 0; }
    }
#define RM_SAME(va, b) (memcmp(RVA(va), b, sizeof b) == 0)
    ok = ok && RM_SAME(0x140039ba0, ctor_b) && RM_SAME(0x14003d8d0, ctor_b) && RM_SAME(0x14003a4c0, dtor_b) &&
         RM_SAME(0x1402b5af0, drain_b) && RM_SAME(0x14021f0d0, setup_b) && RM_SAME(0x14003b980, crecv_b) &&
         RM_SAME(0x14003f129, supd_b) && RM_SAME(0x1402b541f, hctor_b) && RM_SAME(0x1402b568f, hdtor_b) &&
         RM_SAME(0x1402b5cec, hpop_b) && RM_SAME(0x1402b629e, hpump_b) && RM_SAME(0x140204a54, nsend_b) &&
         RM_SAME(0x1402043b5, nrecv_b) && RM_SAME(0x14021ce9d, tdraw_b) && RM_SAME(0x14021d0e6, tsten_b) &&
         RM_SAME(0x14003fec0, ainit_b) && RM_SAME(0x14003fee0, aclear_b) && RM_SAME(0x140040090, aget_b) &&
         RM_SAME(0x1400401d0, aadd_b) && RM_SAME(0x140040250, ak_b) && RM_SAME(0x1402b5d80, hdisc_b) &&
         RM_SAME(0x14004bd80, play_b);
#undef RM_SAME
    stub = ok ? rm_near_stub((void *)rm_sock_copy) : NULL;
    if (!ok || !stub) {
        elog("rooms: %s: rooms stay at 2-6 players", ok ? "no memory near the game for a call stub" : "the game's code is not as expected");
        return;
    }
    /* the hooks first (each one checks its bytes again), the plain patches after */
    rm_cl_ctor_orig = (RmCtorFn)hook("rooms: client ctor", RVA(0x140039ba0), ctor_b, sizeof ctor_b, (void *)rm_cl_ctor);
    rm_sv_ctor_orig = (RmCtorFn)hook("rooms: server ctor", RVA(0x14003d8d0), ctor_b, sizeof ctor_b, (void *)rm_sv_ctor);
    rm_cl_dtor_orig = (RmDtorFn)hook("rooms: client dtor", RVA(0x14003a4c0), dtor_b, sizeof dtor_b, (void *)rm_cl_dtor);
    rm_drain_orig = (RmDrainFn)hook("rooms: hub drain", RVA(0x1402b5af0), drain_b, sizeof drain_b, (void *)rm_drain);
    rm_setup_orig = (RmSetupFn)hook("rooms: tables setup", RVA(0x14021f0d0), setup_b, sizeof setup_b, (void *)rm_tables_setup);
    ok = rm_cl_ctor_orig && rm_sv_ctor_orig && rm_cl_dtor_orig && rm_drain_orig && rm_setup_orig &&
         mid_hook("rooms: client member list", RVA(0x14003b980), crecv_b, sizeof crecv_b, rm_client_receive_cb) &&
         mid_hook("rooms: server member list", RVA(0x14003f129), supd_b, sizeof supd_b, rm_server_update_cb) &&
         mid_hook("rooms: hub ctor", RVA(0x1402b541f), hctor_b, sizeof hctor_b, rm_hub_ctor_cb) &&
         mid_hook("rooms: hub dtor", RVA(0x1402b568f), hdtor_b, sizeof hdtor_b, rm_hub_dtor_cb) &&
         mid_hook("rooms: hub pop", RVA(0x1402b5cec), hpop_b, sizeof hpop_b, rm_hub_pop_cb) &&
         mid_hook("rooms: hub pump", RVA(0x1402b629e), hpump_b, sizeof hpump_b, rm_hub_pump_cb) &&
         mid_hook("rooms: table broadcast send", RVA(0x140204a54), nsend_b, sizeof nsend_b, rm_neg_send_cb) &&
         mid_hook("rooms: table broadcast read", RVA(0x1402043b5), nrecv_b, sizeof nrecv_b, rm_neg_recv_cb) &&
         mid_hook("rooms: table draw", RVA(0x14021ce9d), tdraw_b, sizeof tdraw_b, rm_table_draw_cb) &&
         mid_hook("rooms: table stencil", RVA(0x14021d0e6), tsten_b, sizeof tsten_b, rm_table_stencil_cb) &&
         rm_replace("auth set init", RVA(0x14003fec0), ainit_b, sizeof ainit_b, (void *)rm_auth_init) &&
         rm_replace("auth set clear", RVA(0x14003fee0), aclear_b, sizeof aclear_b, (void *)rm_auth_clear) &&
         rm_replace("auth set get", RVA(0x140040090), aget_b, sizeof aget_b, (void *)rm_auth_get) &&
         rm_replace("auth set add", RVA(0x1400401d0), aadd_b, sizeof aadd_b, (void *)rm_auth_add) &&
         rm_replace("auth set connection", RVA(0x140040250), ak_b, sizeof ak_b, (void *)rm_auth_set_k) &&
         rm_replace("cell panel play", RVA(0x14004bd80), play_b, sizeof play_b, (void *)rm_panel_play) &&
         rm_replace("hub disconnect all", RVA(0x1402b5d80), hdisc_b, sizeof hdisc_b, (void *)rm_hub_disconnect_all);
    g_rm_hooks_ok = ok;
    if (!ok) {   /* cannot happen after the checks above; the game would run on half-moved tables */
        elog("rooms: a hook failed after every byte checked out: the room code is in an unknown state");
        return;
    }
    for (i = 0; i < nsites; i++) {
        const RmSite *s = &g_rm_sites[i];
        if (!rm_write(RVA(s->va), s->neu, s->len)) { elog("rooms: cannot write %s", s->what); ok = 0; }
    }
    for (i = 0; i < ncalls; i++) {
        uint8_t *c = RVA(g_rm_copier_calls[i]);
        int32_t rel = (int32_t)(stub - (c + 5));
        if (!rm_write(c + 1, &rel, 4)) ok = 0;
    }
    g_rm_sites_ok = ok;
    g_rm_on = ok;
    elog("rooms: %s (%u byte patches, %u calls, client %#x / server %#x / socket %#x bytes)", ok ? "up to 16 players, 8 tables" : "PATCHING FAILED",
         (unsigned)nsites, (unsigned)ncalls, CL_SIZE, SV_SIZE, SK_SIZE);
}

/* ---- self test ---- */
static int t_rm_recs, t_rm_sends;
static uint8_t t_rm_last[16];
static uint8_t t_rm_apply_rec(uint8_t *neg, const uint8_t *rec) { (void)neg; memcpy(t_rm_last, rec, 16); t_rm_recs++; return 1; }
static uint8_t t_rm_valid(const uint64_t *id) { return *id != 0; }

static void self_test_bigrooms(void)
{
    size_t i, nsites = sizeof g_rm_sites / sizeof g_rm_sites[0];
    int patched = 1;
    elog("rooms self test");
    CHECK(g_rm_on && g_rm_hooks_ok && g_rm_sites_ok, "rooms: every patch and hook in");
    if (!g_rm_on) return;
    for (i = 0; i < nsites; i++)
        if (memcmp(RVA(g_rm_sites[i].va), g_rm_sites[i].neu, g_rm_sites[i].len) != 0) patched = 0;
    CHECK(patched, "rooms: all byte patches written");
    CHECK(*(uint32_t *)(RVA(0x14039d2c8) + 1) == CL_SIZE && *(uint32_t *)(RVA(0x140039ad8) + 1) == SV_SIZE &&
          *(uint32_t *)(RVA(0x140066023) + 1) == SK_SIZE, "rooms: client / server / socket allocated bigger");
    CHECK(RVA(0x14003b96c)[0] == 0xEB && RVA(0x14003a6c4)[2] == RM_SLOTS && RVA(0x1402b7734)[3] == RM_SLOTS &&
          RVA(0x14020376e)[2] == RM_SLOTS && RVA(0x14021f2b6)[1] == RM_TABLES, "rooms: limits 16 / 8 tables in client, socket, negotiator, room screen");
    {
        uint8_t *c = RVA(0x140063370);
        uint8_t *to = c + 5 + *(int32_t *)(c + 1);
        CHECK(to[0] == 0xFF && to[1] == 0x25 && *(uint64_t *)(to + 6) == (uint64_t)rm_sock_copy,
              "rooms: SocketSteam field copies go to the engine (near stub)");
    }
    CHECK(rm_slots() == RM_SLOTS && rm_member(NULL, 0) == NULL, "rooms: accessors");
    {   /* v10.6.112: the host's "every link is up" check (leaf 0x14003e6d0, what RoomTask's connect state waits for)
           reads the moved connection table (v10.6.106-111 read the old one: never ready, stuck on "connecting") */
        uint8_t *sv = (uint8_t *)calloc(1, SV_SIZE);
        typedef uint8_t (*ReadyFn)(uint8_t *sv);
        if (sv) {
            ReadyFn ready = (ReadyFn)RVA(0x14003e6d0);
            *(int32_t *)(sv + 0x190) = 4;
            *(uint32_t *)(sv + SV_CONN + 0x18) = 0x1234;            /* the host's own link, slot 0 */
            CHECK(!ready(sv), "rooms: a link not up yet -> not ready");
            sv[SV_CONN] = 1;
            CHECK(ready(sv), "rooms: the host's link up in the moved table -> ready (the 'connecting' fix)");
            *(uint32_t *)(sv + SV_CONN + 3 * 0x20 + 0x18) = 0x99;   /* a member's link still coming */
            CHECK(!ready(sv), "rooms: ... and waits for every link that has a handle");
            free(sv);
        }
        CHECK(RVA(0x1402b6328)[2] == RM_SLOTS && RVA(0x1402b6462)[2] == RM_SLOTS && RVA(0x14003e75f)[3] == (SV_CONN >> 5),
              "rooms: hub pump loops over 16 peer entries, the kick uses the moved table");
    }
    {   /* v10.6.113: sitting down at table 7 played cell 6 of the side menu's 2-cell panel (crash) */
        uint8_t panel[0x420];
        int said0 = g_rm_panel_said;
        memset(panel, 0, sizeof panel);
        *(int32_t *)(panel + 0x3E4) = 2;
        *(uint8_t **)(panel + 0x3F0) = panel + 0x10;               /* never touched for a cell past the end */
        ((void (*)(uint8_t *, int32_t))RVA(0x14004bd80))(panel, 6);
        ((void (*)(uint8_t *, int32_t))RVA(0x14004bd80))(panel, -1);
        CHECK(RVA(0x14004bd80)[0] == 0xFF && g_rm_panel_said == said0 + 2,
              "rooms: a cell past a panel's end is not played (table 7 on the side menu's 2-cell panel)");
    }
    {   /* layout: the generator's numbers fit the objects */
        CHECK(CL_MEM >= 0xC50 && CL_IDS == CL_MEM + RM_SLOTS * RM_REC && CL_Q % 16 == 0 && CL_Q + RM_SLOTS * 0x50 == CL_SIZE &&
              SV_CONN % 0x20 == 0 && SV_CONN >= SV_OLD && SV_PEND == SV_CONN + RM_SLOTS * 0x20 && (SV_PEND >> 5) <= 0x7F &&
              SV_INFO + RM_SLOTS * RM_REC == SV_SIZE && SK_D % 8 == 0 && 0x0C + RM_SLOTS * 0x34 <= 0x148 + SK_D,
              "rooms: moved tables fit and keep the game's addressing");
    }
    {   /* member list: server builds, client reads */
        uint8_t *sv = (uint8_t *)calloc(1, SV_SIZE), *cl = (uint8_t *)calloc(1, CL_SIZE), *m = (uint8_t *)calloc(1, sizeof g_rm_msg);
        uint32_t size;
        int s;
        if (sv && cl && m) {
            *(int32_t *)(sv + 0x3A0) = 10;
            for (s = 0; s < 10; s++) {
                uint8_t *info = sv + SV_INFO + (size_t)s * RM_REC;
                uint64_t id = 0x0110000100000000ull + 100 + s;
                *(int32_t *)info = s;
                sprintf_s((char *)info + 4, 0x40, "P%d", s);
                sv[SV_CONN + s * 0x20] = (uint8_t)(s != 7);        /* slot 7 not connected */
                memcpy(sv + SV_CONN + s * 0x20 + 1, &id, 8);
            }
            size = rm_build_members(sv, m);
            CHECK(size == rm_members_size(10) && m[6] == 10 && m[8 + 7] == 0 && m[8 + 9] == 1, "rooms: member list of a 10-slot room (sized by the room)");
            *(int32_t *)(cl + 0x140) = 4;
            *(int32_t *)(cl + 0x190) = 10;
            *(int32_t *)(cl + 0x1F4) = 9;
            strcpy_s((char *)cl + CL_MEM + 3 * RM_REC + 4, 0x40, "Old");
            m[8 + 10 + 3 * RM_REC + 4] = 0;                          /* slot 3 arrives without a name: kept */
            CHECK(rm_apply_members(cl, m, size) == 1, "rooms: the client takes it");
            CHECK(cl[CL_MEM + 9 * RM_REC + 0x4C] == 1 && cl[CL_MEM + 9 * RM_REC + 0x4D] == 1 &&
                  !strcmp((char *)cl + CL_MEM + 9 * RM_REC + 4, "P9"), "rooms: slot 9 (past the old 6) present, me, named");
            CHECK(cl[CL_MEM + 7 * RM_REC + 0x4C] == 0 && rm_member_id(cl, 8) == 0x0110000100000000ull + 108,
                  "rooms: slot 7 absent, slot 8's SteamID");
            CHECK(!strcmp((char *)cl + CL_MEM + 3 * RM_REC + 4, "Old"), "rooms: an empty name keeps the member's old one");
            CHECK(rm_apply_members(cl, m, size - 1) == 0 && rm_apply_members(cl, m, 0x6C4) == 0, "rooms: wrong sizes (the game's old 0x6c4 list) refused");
            *(int32_t *)(cl + 0x190) = 4;
            memset(cl + CL_MEM, 0, RM_SLOTS * RM_REC);
            CHECK(rm_apply_members(cl, m, size) == 1 && cl[CL_MEM + 3 * RM_REC + 0x4C] == 1 && cl[CL_MEM + 4 * RM_REC + 0x4C] == 0,
                  "rooms: a client with 4 slots reads only 4");
            {   /* v10.6.141: the list stops at the highest connected slot; the client clears the slots after it */
                const uint8_t *rsv0 = g_rm_rel_sv;
                uint32_t rh0 = g_rm_rel_hash, hm0 = g_rm_host_mask;
                uint64_t rt0 = g_rm_rel_tick;
                memset(sv + SV_CONN, 0, RM_SLOTS * 0x20);
                *(int32_t *)(sv + 0x3A0) = 16;
                sv[SV_CONN + 0 * 0x20] = 1; sv[SV_CONN + 1 * 0x20] = 1; sv[SV_CONN + 4 * 0x20] = 1;
                size = rm_build_members(sv, m);
                CHECK(m[6] == 5 && size == rm_members_size(5) && size < 0x6C4, "rooms: a 16-room with slots 0 1 4 sends 5 slots (smaller than the game's 6-slot list)");
                *(int32_t *)(cl + 0x190) = 16;
                cl[CL_MEM + 9 * RM_REC + 0x4C] = 1;
                *(uint64_t *)(cl + CL_IDS + 9 * 8) = 0x0110000100000999ull;
                CHECK(rm_apply_members(cl, m, size) == 1 && cl[CL_MEM + 9 * RM_REC + 0x4C] == 0 && rm_member_id(cl, 9) == 0 &&
                      cl[CL_MEM + 4 * RM_REC + 0x4C] == 1 && cl[CL_MEM + 2 * RM_REC + 0x4C] == 0,
                      "rooms: ... and a member past the list is gone on the client (present off, SteamID cleared)");
                CHECK(rm_members_flags(sv, 111, 10000) == 8, "rooms: a new member list goes out reliably");
                CHECK(rm_members_flags(sv, 111, 10300) == -1 && rm_members_flags(sv, 111, 11900) == -1 && rm_members_flags(sv, 111, 12000) == 0 &&
                      rm_members_flags(sv, 111, 12500) == -1, "rooms: ... unchanged: an unreliable copy every 2 s (the game: ~3.6 a second)");
                CHECK(rm_members_flags(sv, 222, 12600) == 8 && rm_members_flags(sv, 333, 12800) == -1 && rm_members_flags(sv, 333, 13100) == 8,
                      "rooms: ... each change reliably, at most every 500 ms (the change waits, it is not lost)");
                CHECK(rm_members_flags(cl, 333, 13200) == 8, "rooms: ... a new host object starts over");
                g_rm_rel_sv = rsv0; g_rm_rel_hash = rh0; g_rm_rel_tick = rt0; g_rm_host_mask = hm0; g_rm_copy_tick = 0;
            }
        }
        free(sv); free(cl); free(m);
    }
    {   /* table broadcast */
        uint8_t neg[0xA8], e[15 * 0x18], m[sizeof g_rm_neg];
        RmApplyRecFn ar0 = rm_apply_rec;
        uint32_t size;
        int k;
        memset(neg, 0, sizeof neg);
        for (k = 0; k < 11; k++) { *(int32_t *)(e + k * 0x18) = 3; *(int32_t *)(e + k * 0x18 + 4) = k + 1; *(int32_t *)(e + k * 0x18 + 8) = k + 2; }
        *(int32_t *)(neg + 0x38) = 0;
        *(int32_t *)(neg + 0x6C) = 1;
        neg[0x28] = 1;
        *(int32_t *)(neg + 0x4C) = 11;
        *(uint8_t **)(neg + 0x58) = e;
        size = rm_neg_build(neg, m);
        CHECK(size == 8 + 16 * 12 && *(int32_t *)(m + 8 + 16 * 11 + 4) == 11 && *(int32_t *)(m + 8 + 16 * 11 + 8) == 12 && m[22] == 1,
              "rooms: table broadcast with the owner + 11 members (the game's had room for 5)");
        *(int32_t *)(neg + 0x4C) = 1;
        size = rm_neg_build(neg, m);
        CHECK(size == RM_NEG_MIN && *(int32_t *)(m + 8 + 16 * 2) == 0 && *(int32_t *)(m + 8 + 16 * 2 + 4) == -1,
              "rooms: a small room's broadcast keeps the game's 0x68 bytes (unused records type 0, slot -1)");
        *(int32_t *)(neg + 0x4C) = 11;
        size = rm_neg_build(neg, m);
        rm_apply_rec = t_rm_apply_rec;
        t_rm_recs = 0;
        CHECK(rm_neg_apply(neg, m, size) == 12 && t_rm_recs == 12 && *(int32_t *)(t_rm_last + 4) == 11, "rooms: every record read back");
        rm_apply_rec = ar0;
    }
    {   /* auth set */
        RmAuth a;
        CHECK(sizeof a == AU_SIZE && rm_auth_init(&a) == &a && !a.pl[RM_SLOTS - 1] && !a.k, "rooms: auth set of 16");
        ((void (*)(RmAuth *, int32_t))RVA(0x140040250))(&a, 0x1234);   /* the game's setter, now ours */
        CHECK(a.k == 0x1234 && !a.pl[6], "rooms: the game's connection handle goes to the set's int, not player 7 (v10.6.106 crash)");
        CHECK(RVA(0x14003fec0)[0] == 0xFF && RVA(0x14003fee0)[0] == 0xFF && RVA(0x140040090)[0] == 0xFF &&
              RVA(0x1400401d0)[0] == 0xFF && RVA(0x140040250)[0] == 0xFF, "rooms: every function that knows the set's old layout is ours");
    }
    {   /* room screen */
        Regs rg;
        uint8_t frame[0x200];
        CHECK(rm_top_for(0.0f, 260, 8) == 0 && rm_top_for(260.0f, 260, 8) == 1 && rm_top_for(140.0f, 260, 8) == 1 &&
              rm_top_for(100.0f, 260, 8) == 0 && rm_top_for(9999.0f, 260, 8) == 5 && rm_top_for(520.0f, 260, 3) == 0,
              "rooms: first table shown follows the list's scroll");
        memset(&rg, 0, sizeof rg);
        memset(frame, 0, sizeof frame);
        g_rm_tables = 8; g_rm_top = 2;
        rg.r12 = 1; rg.rbp = (uint64_t)(frame + 0x100); rg.rsi = 0; rg.rdi = 0x1234;
        rm_table_draw_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x14021df4a), "rooms: a table above the view is skipped");
        rg.r12 = 3; rg.resume = 0;
        rm_table_draw_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x14021ceac) && rg.rcx == 1 && (rg.rdi & 0xFF) == 0 && *(uint32_t *)(frame + 0x80) == 0x1200,
              "rooms: a table in view runs the game's own first instructions");
        rg.r12 = 5; rg.resume = 0;
        rm_table_draw_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x14021df4a), "rooms: a table below the view is skipped");
        rg.rsp = (uint64_t)frame;
        *(int32_t *)(frame + 0x60) = 4;
        rm_table_stencil_cb(&rg);
        CHECK(rg.rsi == 0x77 && rg.rax == 4 && *(uint32_t *)(frame + 0x64) == 0x77 && rg.resume == (uint64_t)RVA(0x14021d0fd),
              "rooms: stencil numbers stay 0x75..0x77 (the row on screen)");
        g_rm_tables = 0; g_rm_top = 0;
    }
    (void)t_rm_valid; (void)t_rm_sends;
}
