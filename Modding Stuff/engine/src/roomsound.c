/* ---- v10.6.75 room join sounds (#included by vgdd2_engine.c after spectate.c) -------------------------
 *
 * User (2026-11-09): "Can we add a sound effect when someone joins a room and table you're in?"
 *
 * menu::RoomFight's update (detour sp_room_update_hook, spectate.c; the room's own 60 updates a second) calls
 * rj_room_frame after the game's update. Two of the game's own sound effects, played through its SE player
 * 0x140077370 (id, restart, volume, bank), so the in-game sound effect volume applies; ids from
 * table/common/sound/snddata_win.tbb (section 2, column 0):
 *  - someone new is in the room: SE_COM_HELLO 0x100003F (the chime of the fight-ready screen CommonFightReady).
 *    Members = the room's network client *(0x140bfd240) (the host has one too), table +0x30F + slot * 0x117,
 *    +0x4C present (the member list net_client_apply_members 0x14003cc60 copies from the server).
 *  - someone sits down across from me at my table: SE_COM_START 0x100004B. My seat = rf+0x2AC (seats 2t+1 and
 *    2t+2 face each other, seat 0 = not at a table); the member in the other seat = the room negotiator's record
 *    with that seat (records rf+0x298, count rf+0x28C, 0x18 each: +4 slot, +8 seat), as room_opponent_slot
 *    0x14021e6b0 finds it, and only while that member is present (a record can outlive its member).
 * No sound (the change is taken in silently): until RJ_SETTLE_MS after the room screen (state +0x118 == 8) first
 * shows (the member list of a room I just joined fills in), while a fight of this room runs (+0xB80: my own fight
 * or a live watch), while leaving (state >= 28), while my slot is unknown. A member counts as new only after
 * being away RJ_AWAY_MS (member list blips); the same member gets the same sound at most every RJ_REPEAT_MS.
 * Sitting down myself where someone already sits is no sound; neither is someone at another table.
 */

#define RJ_SE_ROOM      0x100003F               /* common/SE_COM_HELLO.wav, 2.1 s */
#define RJ_SE_TABLE     0x100004B               /* common/SE_COM_START.wav, 2.3 s */
#define RJ_SETTLE_MS    2500
#define RJ_AWAY_MS      2000
#define RJ_REPEAT_MS    5000

typedef int (*RjSeFn)(int id, int restart, float volume, int bank);
static RjSeFn rj_se;                            /* the game's SE player 0x140077370 (tests swap it) */
static uint64_t (*rj_now)(void);                /* GetTickCount64 (tests swap it) */
static int rj_hooked;
static uint8_t *rj_rf;                          /* the room watched */
static const uint8_t *rj_cl;                    /* its network client */
static uint64_t rj_since;                       /* the room screen's first idle frame, 0 = not yet */
static uint64_t rj_seen[RM_SLOTS];              /* last time each slot was present (0 = never in this room) */
static uint64_t rj_room_at[RM_SLOTS], rj_table_at[RM_SLOTS];   /* last sound for each member (v10.6.106: 16 slots) */
static unsigned rj_mask;                        /* other members present last frame */
static int32_t rj_seat, rj_partner;             /* my seat and the member across last frame */
static int rj_sounds;                           /* sounds played (log + tests) */

static uint64_t rj_tick(void) { return GetTickCount64(); }

/* the other members present (bit per hub slot) */
static unsigned rj_members(const uint8_t *cl, int me)
{
    unsigned m = 0;
    int s;
    for (s = 0; s < rm_slots(); s++)
        if (s != me && rm_member((uint8_t *)cl, s)[0x4C]) m |= 1u << s;
    return m;
}

/* the member in the seat across from mine, -1 = none (or I am not at a table) */
static int32_t rj_across(const uint8_t *rf, int me, unsigned members)
{
    int32_t seat = *(const int32_t *)(rf + 0x2AC), n = *(const int32_t *)(rf + 0x28C), other, i;
    const uint8_t *e = *(const uint8_t *const *)(rf + 0x298);
    if (seat <= 0 || seat > 2 * RM_TABLES || !e) return -1;
    other = (seat & 1) ? seat + 1 : seat - 1;
    if (n > RM_SLOTS) n = RM_SLOTS;
    for (i = 0; i < n; i++) {
        int32_t slot = *(const int32_t *)(e + i * 0x18 + 4);
        if (*(const int32_t *)(e + i * 0x18 + 8) != other || slot == me || slot < 0 || slot >= rm_slots()) continue;
        if (members >> slot & 1) return slot;
    }
    return -1;
}

static const char *rj_name(const uint8_t *cl, int slot)
{
    const char *n = (const char *)rm_member((uint8_t *)cl, slot) + 4;
    return n[0] ? n : "?";
}

static void rj_play(int id, const char *what, const uint8_t *cl, int slot)
{
    int h = -1;
    char name[0x41];
    rj_sounds++;
    strncpy_s(name, sizeof name, rj_name(cl, slot), _TRUNCATE);
    GUARDED("room sound", h = rj_se(id, 1, 1.0f, 0));
    elog("room: %s %s (slot %d): sound 0x%X%s", name, what, slot, id, h < 0 ? " (sound is off)" : "");
}

static void rj_reset(uint8_t *rf, const uint8_t *cl)
{
    rj_rf = rf; rj_cl = cl; rj_since = 0; rj_mask = 0; rj_seat = -1; rj_partner = -1;
    memset(rj_seen, 0, sizeof rj_seen);
    memset(rj_room_at, 0, sizeof rj_room_at);
    memset(rj_table_at, 0, sizeof rj_table_at);
}

/* once per room update (game thread), after the game's own update */
static void rj_room_frame(uint8_t *rf)
{
    const uint8_t *cl;
    uint64_t now;
    int32_t state, seat, across;
    unsigned members, fresh;
    int me, quiet, s, room_slot = -1;
    if (!rj_hooked || !rf || *(void **)rf != (void *)RVA(0x1407c25d0)) return;   /* menu::RoomFight still */
    cl = *(const uint8_t *const *)RVA(0x140bfd240);
    if (!cl) { rj_rf = NULL; rj_cl = NULL; return; }
    now = rj_now();
    if (rf != rj_rf || cl != rj_cl) rj_reset(rf, cl);   /* another room */
    state = *(const int32_t *)(rf + 0x118);
    me = sp_my_slot(rf);
    members = rj_members(cl, me);
    seat = *(const int32_t *)(rf + 0x2AC);
    across = rj_across(rf, me, members);
    if (!rj_since && state == 8) rj_since = now;
    quiet = !rj_since || now - rj_since < RJ_SETTLE_MS || state >= 28 || me < 0 || rp_task_alive(rf + 0xB80);
    fresh = members & ~rj_mask;
    for (s = 0; s < rm_slots(); s++) {
        if (!(fresh >> s & 1) || quiet) continue;
        if (rj_seen[s] && now - rj_seen[s] < RJ_AWAY_MS) continue;      /* a blip in the member list */
        if (rj_room_at[s] && now - rj_room_at[s] < RJ_REPEAT_MS) continue;
        rj_room_at[s] = now;
        if (room_slot < 0) room_slot = s;
    }
    for (s = 0; s < rm_slots(); s++) if (members >> s & 1) rj_seen[s] = now;
    if (!quiet && seat > 0 && seat == rj_seat && across >= 0 && across != rj_partner &&
        (!rj_table_at[across] || now - rj_table_at[across] >= RJ_REPEAT_MS)) {
        rj_table_at[across] = now;
        rj_play(RJ_SE_TABLE, "sat down at my table", cl, across);
    } else if (room_slot >= 0) {
        rj_play(RJ_SE_ROOM, "joined the room", cl, room_slot);
    }
    rj_mask = members;
    rj_seat = seat;
    rj_partner = across;
}

static void install_room_sounds(void)
{
    static const uint8_t se_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18,
                                       0x57, 0x41, 0x56, 0x41, 0x57};
    rj_se = (RjSeFn)RVA(0x140077370);
    rj_now = rj_tick;
    rj_reset(NULL, NULL);
    if (!sp_hooked) { elog("room sounds: need the spectate room hook, NOT installed"); return; }
    if (memcmp(RVA(0x140077370), se_bytes, sizeof se_bytes) != 0) { elog("room sounds: the sound player is not where expected, NOT installed"); return; }
    rj_hooked = 1;
    elog("room sounds: installed (someone joins the room 0x%X, sits down at my table 0x%X)", RJ_SE_ROOM, RJ_SE_TABLE);
}

/* ---- self test ---------------------------------------------------------------------------------------- */

static uint64_t t_rj_clock;
static int t_rj_ids[16], t_rj_n, t_rj_fight;
static uint64_t t_rj_now(void) { return t_rj_clock; }
static int t_rj_se(int id, int restart, float volume, int bank)
{
    if (t_rj_n < 16 && restart == 1 && volume == 1.0f && bank == 0) t_rj_ids[t_rj_n] = id;
    else if (t_rj_n < 16) t_rj_ids[t_rj_n] = -1;
    t_rj_n++;
    return 7;
}
static uint8_t t_rj_alive(void *h) { (void)h; return (uint8_t)t_rj_fight; }

static void t_rj_member(uint8_t *cl, int slot, int on, const char *name)
{
    uint8_t *e = rm_member(cl, slot);
    e[0x4C] = (uint8_t)on;
    if (name) strcpy_s((char *)e + 4, 0x40, name);
}
static void t_rj_seat(uint8_t *rf, int i, int slot, int seat)
{
    uint8_t *e = *(uint8_t **)(rf + 0x298);
    *(int32_t *)(e + i * 0x18 + 4) = slot;
    *(int32_t *)(e + i * 0x18 + 8) = seat;
    if (*(int32_t *)(rf + 0x28C) <= i) *(int32_t *)(rf + 0x28C) = i + 1;
}
static void t_rj_run(uint8_t *rf, int ms)       /* frames of 1/60 s for ms milliseconds */
{
    int i;
    for (i = 0; i < ms / 16; i++) { t_rj_clock += 16; rj_room_frame(rf); }
}

static void self_test_room_sounds(void)
{
    RjSeFn se0 = rj_se;
    uint64_t (*now0)(void) = rj_now;
    RpAliveFn alive0 = rp_task_alive;
    uint8_t **pcl = (uint8_t **)RVA(0x140bfd240), *cl0 = *pcl;
    uint8_t *cl = (uint8_t *)calloc(1, CL_SIZE);
    uint8_t *rf = (uint8_t *)calloc(1, 0x6200), *e = (uint8_t *)calloc(RM_SLOTS, 0x18);
    int n;
    elog("room sounds self test");
    CHECK(rj_hooked && rj_se == (RjSeFn)RVA(0x140077370), "room sounds: installed on the game's sound player 0x140077370");
    if (!cl || !rf || !e || !rj_hooked) { free(cl); free(rf); free(e); return; }
    rj_se = t_rj_se; rj_now = t_rj_now; rp_task_alive = t_rj_alive;
    t_rj_clock = 1000000; t_rj_n = 0; t_rj_fight = 0;
    *(void **)rf = (void *)RVA(0x1407c25d0);
    *(int32_t *)(rf + 0x278) = 1;               /* me: slot 1, not seated */
    *(uint8_t **)(rf + 0x298) = e;
    *(int32_t *)(rf + 0x118) = 5;               /* still connecting */
    t_rj_member(cl, 0, 1, "Host");              /* already in the room */
    t_rj_member(cl, 1, 1, "Me");
    *pcl = cl;
    rj_reset(NULL, NULL);
    t_rj_run(rf, 500);
    t_rj_member(cl, 2, 1, "Kai");               /* the member list fills in while I join */
    *(int32_t *)(rf + 0x118) = 8;
    t_rj_run(rf, 1000);
    t_rj_member(cl, 3, 1, "Ren");               /* still settling */
    t_rj_run(rf, 2000);
    CHECK(t_rj_n == 0, "room sounds: members already there (or arriving while the room opens) make no sound");

    t_rj_member(cl, 4, 1, "Aichi");
    t_rj_run(rf, 100);
    CHECK(t_rj_n == 1 && t_rj_ids[0] == RJ_SE_ROOM, "room sounds: a new member -> SE_COM_HELLO once (restart 1, volume 1, bank 0)");
    t_rj_run(rf, 3000);
    CHECK(t_rj_n == 1, "room sounds: no repeat while the member stays");

    t_rj_member(cl, 4, 0, NULL);                /* a blip in the member list */
    t_rj_run(rf, 300);
    t_rj_member(cl, 4, 1, NULL);
    t_rj_run(rf, 300);
    CHECK(t_rj_n == 1, "room sounds: a member missing for 0.3 s and back is no new arrival");

    t_rj_member(cl, 4, 0, NULL);                /* leaves and comes back */
    t_rj_run(rf, 3000);
    t_rj_member(cl, 4, 1, NULL);
    t_rj_run(rf, 100);
    CHECK(t_rj_n == 2 && t_rj_ids[1] == RJ_SE_ROOM, "room sounds: the member back after 3 s away -> sound again");

    t_rj_member(cl, 4, 0, NULL);                /* Aichi leaves; later Aichi and Sophie arrive in the same frame */
    t_rj_run(rf, 6000);
    t_rj_member(cl, 4, 1, NULL);
    t_rj_member(cl, 5, 1, "Sophie");
    t_rj_run(rf, 100);
    n = t_rj_n;
    CHECK(n == 3 && t_rj_ids[2] == RJ_SE_ROOM, "room sounds: two arrivals in the same frame -> one sound");

    /* tables: me at seat 1 (table 1), Kai (slot 2) comes to seat 2 */
    t_rj_seat(rf, 0, 0, 0); t_rj_seat(rf, 1, 2, 0); t_rj_seat(rf, 2, 3, 0);
    *(int32_t *)(rf + 0x2AC) = 1;
    t_rj_seat(rf, 3, 1, 1);                     /* the owner's record of me */
    t_rj_run(rf, 500);
    CHECK(t_rj_n == n, "room sounds: sitting down at an empty table is no sound");
    t_rj_seat(rf, 2, 3, 3);                     /* Ren sits at table 2 */
    t_rj_run(rf, 500);
    CHECK(t_rj_n == n, "room sounds: someone at another table is no sound");
    t_rj_seat(rf, 1, 2, 2);                     /* Kai sits across from me */
    t_rj_run(rf, 100);
    CHECK(t_rj_n == n + 1 && t_rj_ids[n] == RJ_SE_TABLE, "room sounds: someone sits across from me -> SE_COM_START");
    t_rj_run(rf, 2000);
    CHECK(t_rj_n == n + 1, "room sounds: no repeat while they stay seated");
    t_rj_seat(rf, 1, 2, 0);                     /* Kai stands up and sits again at once */
    t_rj_run(rf, 300);
    t_rj_seat(rf, 1, 2, 2);
    t_rj_run(rf, 300);
    CHECK(t_rj_n == n + 1, "room sounds: the same member again within 5 s is no new sound");
    t_rj_seat(rf, 1, 2, 0);
    t_rj_member(cl, 2, 0, NULL);                /* Kai leaves the room; his old record still says seat 2 */
    t_rj_seat(rf, 1, 2, 2);
    t_rj_run(rf, 6000);
    CHECK(t_rj_n == n + 1 && rj_across(rf, 1, rj_members(cl, 1)) == -1, "room sounds: a record of a member who left is nobody");

    /* I sit down where someone already sits: no sound */
    t_rj_seat(rf, 1, 2, 0);
    *(int32_t *)(rf + 0x2AC) = 0;
    t_rj_run(rf, 500);
    *(int32_t *)(rf + 0x2AC) = 4;               /* across from Ren (seat 3) */
    t_rj_run(rf, 500);
    CHECK(t_rj_n == n + 1, "room sounds: sitting down myself across from someone is no sound");

    /* during a fight of this room nothing sounds, and nothing late afterwards */
    *(int32_t *)(rf + 0x2AC) = 1;
    t_rj_run(rf, 500);
    t_rj_fight = 1;
    t_rj_member(cl, 2, 1, NULL);
    t_rj_seat(rf, 1, 2, 2);
    t_rj_run(rf, 1000);
    t_rj_fight = 0;
    t_rj_run(rf, 1000);
    CHECK(t_rj_n == n + 1, "room sounds: arrivals during a fight (or a watch) are taken in silently");

    /* leaving the room (state 28) is quiet; another room starts over */
    *(int32_t *)(rf + 0x118) = 28;
    t_rj_member(cl, 0, 0, NULL);
    t_rj_run(rf, 3000);
    t_rj_member(cl, 0, 1, NULL);
    t_rj_run(rf, 100);
    CHECK(t_rj_n == n + 1, "room sounds: nothing while the room is closing");
    *pcl = NULL;
    t_rj_run(rf, 100);
    CHECK(rj_rf == NULL && t_rj_n == n + 1, "room sounds: out of the room = forgotten");

    *pcl = cl0;
    rj_se = se0; rj_now = now0; rp_task_alive = alive0;
    rj_reset(NULL, NULL);
    rj_sounds = 0;
    free(cl); free(rf); free(e);
}
