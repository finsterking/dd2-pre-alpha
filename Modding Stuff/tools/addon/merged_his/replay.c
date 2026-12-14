/* ---- v10.5 fight recording and replay playback (#included by vgdd2_engine.c after markers.c) ----
 *
 * Fights are lockstep (that is how online play works): the two flat player records (decks, RNG seeds)
 * plus every fighter decision, in order, rebuild the whole fight. So every CPU / online fight (fight kinds
 * 0 CPU, 1 Ranked, 2 Free / Room / Local, 9 D Skill; v10.6.99 also story 3-5, see rp_kind_recorded) is written to
 * %USERPROFILE%\Saved Games\VGDD2\Replays\<date>-<time>_<mode>.vgr, and the CPU FIGHT screen gets a
 * REPLAYS button (or F8) that plays one back as fight kind 8 (Replay: the game's own unused kind, which
 * skips rewards, saves, stats, unlocks and the fight history).
 *
 * Recording (all hooks only read the game, except set_lost, which does what it did)
 *  - fight_setup 0x14016e8b0 (FightMgr *g, FightParam *p) -> bool: after success the header: exe stamp,
 *    the exe's lobby tag (= card data version), kind g+0x6a0, regulation +0x6a4, start damage +0x33d0,
 *    time limit +0x33d4, timer +0x33cc, online (0x14016fe90: hub connected), the save's option byte 9
 *    (0x1402d11d0()+9: 0/1 give slot 1 two damage offline instead of the start damage), each slot's D Skill
 *    as it is in effect (kinds 3/5/8/9 only; online only if 0x14028cdf0 allows it), both flat records
 *    g+0x2d54 + slot*0x338, both fighters' FightRand (fighter+0xa10: +8 seed, +0xc stream A, +0x1c stream B)
 *    and a hash of their cards. The DLL's own per-fight state (D-Legion records) is reset before every
 *    setup, so a fight and its replay start alike.
 *  - flow start 0x14016f0e0 (g): event FLOW = both fighters' streams A+B after the stage / BGM picks (their
 *    draw counts depend on the fight kind and the save).
 *  - think_deliver 0x14014a8c0 (think): every decision of every thinker (User, AI, Net) is delivered here
 *    exactly once. Event DECISION = slot think+0x280, request kind +0x278, the command +0x128 in the game's
 *    "GV" network form (0x140149b80, 0x20c bytes, trimmed to its entries), the deciding fighter's streams
 *    A+B (the human select UI can advance stream A while choosing: select mode 41 preselect) and a check
 *    hash (its cards' ids and zones, turn player, phase, turn).
 *  - set_lost 0x140136720 (fighter): replaced (fighter+0x99e0 = 1, as before). A loss outside
 *    think_deliver and outside the rules (judge 0x1400d7f26, five janken ties 0x1400e017a) = menu
 *    surrender, opponent resign, sync timeout or disconnect -> event LOSS.
 *  - Fight state 4 (mid hook 0x1402d4c9c, rbx = fight::Fight, esi = 1 slot 0 lost / 2 slot 1 lost /
 *    0 neither or both): event END (with end reason g+0x33ce, turn), file closed.
 *
 * Playback
 *  - menu::CpuFight update 0x1401eb7d0: REPLAYS button while the screen idles (state +0x118 == 0); the
 *    panel lists the files (overlay drawn through deckfilter.c's renderer: df_ext_*). The menu's own
 *    update is skipped while the panel is open, and afterwards until the keys / mouse are released, so
 *    keys meant for the panel do not reach it. WATCH: chosen CPU +0x4ca0 made a valid index (the builder
 *    reads its list entry), variant +0x254bc 0..3, fade-out 0x140288890(1), state 8 -> 9 builds a CPU fight.
 *  - mid hook 0x1401ecbb6 in the CPU builder 0x1401ec410 (rsi = menu, rbp+0x400 = FightParam, just before
 *    fight::Fight copies it): both records from the file (0x140358490 from flat), type 2 (Net thinkers),
 *    D Skill as it was in effect; kind 8, regulation, start damage, time limit, no timer, no hub.
 *  - fight_setup: option byte 9 forced to the recording's handicap during the call; afterwards both
 *    fighters' RNG and card hashes compared with the header (a mismatch stops the replay at once).
 *  - flow start: both fighters' streams A+B set from the FLOW event.
 *  - net poll 0x14014a880 (think) -> bool, replaced: outside a replay exactly the game's code (call the
 *    std::function at think+0x2c0, true without one). In a replay: the next DECISION when it belongs to
 *    this thinker's slot (recorded order; the two mulligans run at the same time), its request kind must
 *    equal think+0x278 (else Net state 1 would wait forever: the replay stops), check hash compared
 *    (a difference is reported once), command rebuilt (0x140149ff0), the fighter's streams A+B restored.
 *    LOSS sets that fighter's lost flag; STOP sets both (a draw); then FightSequence ends the fight.
 *    Without a User thinker nobody can be asked anything, so the viewer only watches.
 *
 * Controls (v10.6.12): the bar has restart, previous turn, pause / play, next decision, next turn, speed, STOP
 * (keys P, N, [ / ], R, F). Replays recorded with other card data play with a warning.
 *  - pause / speed: mid hook in the game loop 0x1403c86b2 (rdi = app, app+0x158 = logic steps due this frame,
 *    already clamped): 0 while paused (the game keeps drawing the frozen fight), at most 2 x speed while faster.
 *    UI commands are carried out there too (the game thread, every frame, also while paused).
 *  - seeking forward (next decision / next turn) runs at 16x with cut-ins, effects and voice off (FightMgr
 *    +0x259 / +0x25a / +0x25b, set at flow start from the options) until the target decision is asked for or
 *    the target turn's first decision is, then pauses there or plays on. v10.6.17: inside the running fight
 *    (rp_mode RP_PLAYING: from the flow start to the fight-end hook) a seek frame runs up to RP_TURBO_MAX steps, ended after RP_TURBO_MS by the step hook
 *    0x1403c87c1 (rp_step_cb), or at once when the seek is over; the bar shows how far it has come.
 *  - rewinding = the same replay again from the start, then a seek: both fighters lose (Net polls are not
 *    answered meanwhile), the result screen (FightResultMgr update 0x14018bb60: state +0x110, next +0x114,
 *    flag +0x11c) goes straight to state 7 (deletes itself), and when menu::CpuFight in state 11 sees the
 *    fight task (+0x49b8, task_alive 0x1400c03c0) gone, the DLL calls the CPU builder 0x1401ec410 again; the
 *    launch hook swaps the records in as before, so no menu reload, VS screen or save happens in between.
 *  - the first decision of every turn (TURN_NO g+0x33dc) is noted while playing, for "previous turn".
 */
#include <time.h>

#define RP_FLAT        0x338                    /* flat player record = the online kind-2 message */
#define RP_GV          0x20C                    /* a FighterCommand in the game's "GV" network form */
#define RP_VERSION     1
#define RP_MAX_EVENTS  60000
#define RP_MAX_FILE    (16u << 20)
#define RP_ROWS        8
#define RP_MAX_LIST    400
#define RP_SEEK_SPEED  16                        /* logic steps per frame while seeking (at least) */
#define RP_TURBO_MAX   1000                      /* v10.6.17: a seek in the running fight: up to this many steps a */
#define RP_TURBO_MS    150                       /* frame, stopped after RP_TURBO_MS ms (step loop hook 0x1403c87c1); */
                                                 /* v10.6.20: 150 (was 30), 2/3 of it while watching live (the room
                                                    still gets ~8 drawn frames a second) */
#define RP_SPEED_MAX   99                        /* v10.6.90: the speed button's last step: a recorded replay plays */
                                                 /* in turbo frames (effects off), as a seek does, until paused */
#define RP_WARP        8                         /* v10.6.20: anim acts run up to this many times a step in a seek */
#define RP_MAX_TURNS   200

enum { RP_EV_FLOW = 1, RP_EV_DECISION = 2, RP_EV_LOSS = 3, RP_EV_END = 4,
       RP_EV_BOARD = 5 };                       /* v10.6.364 study.c: the live board, packed, after END (file only) */
enum { RP_OFF, RP_ARMED, RP_LAUNCHING, RP_PLAYING, RP_DONE, RP_RESTARTING };
enum { RP_CMD_NONE, RP_CMD_PAUSE, RP_CMD_STEP, RP_CMD_BACK, RP_CMD_FWD, RP_CMD_RESTART, RP_CMD_SPEED, RP_CMD_STOP, RP_CMD_VIEW };
#define RP_LIVE_ROWS 8                          /* rows of the room's LIVE FIGHTS panel (spectate.c); v10.6.106: 8 tables */

#pragma pack(push, 1)
typedef struct RpHeader {
    char magic[4];                              /* "VGRP" */
    uint32_t version, header_size, exe_stamp;
    char engine[8];                             /* ENGINE_VERSION */
    char tag[12];                               /* the exe's lobby tag = card data version (dd2fan.NN) */
    int64_t started;                            /* _time64 */
    int32_t kind, regulation, start_damage, time_limit;
    uint8_t timer, online, option9, handicap;
    int32_t dskill[2];                          /* D Skill in effect per slot (0 = none) */
    uint32_t rng[2][9];                         /* FightRand +8 seed, +0xc stream A, +0x1c stream B */
    uint32_t cards[2];                          /* rp_cards_hash per slot after setup */
    uint8_t options[0x40];                      /* FightParam +0x528.. display options (kept, not applied) */
    uint8_t flat[2][RP_FLAT];                   /* g+0x2d54: slot 0 = the player who recorded */
} RpHeader;
typedef struct RpEvHead { uint16_t type, size; } RpEvHead;
typedef struct RpDecision {
    uint16_t slot, side;
    int32_t req_kind;
    uint32_t rng[8];                            /* the deciding fighter's streams A + B at delivery */
    uint32_t check;                             /* rp_check of the deciding fighter at delivery */
    uint16_t gv_len;
    uint8_t gv[RP_GV];                          /* written trimmed to gv_len */
} RpDecision;
typedef struct RpLoss { uint16_t slot, reason; uint32_t site; } RpLoss;
typedef struct RpEnd { int32_t outcome; uint16_t reason; uint8_t lost[2]; int32_t turns; } RpEnd;
#pragma pack(pop)
#define RP_DEC_FIXED ((uint16_t)offsetof(RpDecision, gv))

typedef uint8_t (*RpSetupFn)(uint8_t *g, uint8_t *param);
typedef void (*RpGameFn)(uint8_t *g);
typedef void (*RpThinkFn)(uint8_t *think);
typedef void (*RpMenuFn)(uint8_t *menu);
typedef void (*RpGvFn)(void *cmd, void *buf);
typedef uint8_t *(*RpThinkFighterFn)(uint8_t *think);
typedef void *(*RpFighterOfFn)(void *handle);
typedef void (*RpFromFlatFn)(void *record, const void *flat);
typedef uint8_t (*RpGameBoolFn)(uint8_t *g);
typedef uint8_t (*RpIdFn)(int32_t id);
typedef void (*RpFadeFn)(int32_t kind);
typedef uint8_t *(*RpOptionsFn)(void);
typedef uint8_t (*RpCallFn)(void *impl, void **think, void **cmd);   /* std::function _Do_call */

static RpSetupFn rp_setup_orig;
static RpGameFn rp_flow_orig;
static RpThinkFn rp_deliver_orig;
static RpMenuFn rp_menu_orig;
static RpGvFn rp_gv_write, rp_gv_read;
static RpThinkFighterFn rp_think_fighter;
static RpFighterOfFn rp_fighter_of;
static RpFromFlatFn rp_from_flat;
static RpGameBoolFn rp_online;
static RpIdFn rp_dskill_ok;
static RpFadeFn rp_fade_out;
static RpOptionsFn rp_options;
static int rp_hooked, rp_overlay;               /* recording + playback hooks; picker drawn */

/* recording */
static FILE *rp_out;
static char rp_out_path[MAX_PATH];              /* v10.6.49: the file being (or last) recorded, for ranked.c */
static void (*rp_ext_setup)(uint8_t *g, int kind);   /* v10.6.49: ranked.c, after a fight was set up (not replays) */
static void (*rp_ext_end)(uint8_t *g, int outcome);  /* v10.6.49: ranked.c, fight state 4 (2 won, 1 lost, 0 draw) */
static int (*rp_preview_ext_visible)(void);          /* v10.6.49: ReplayPreview which >= 10 draws ranked.c's overlay */
static void (*rp_preview_ext_ui)(void);
static int rp_out_events;
static volatile LONG rp_in_deliver;
static char rp_dir[MAX_PATH], g_rp_test_dir[MAX_PATH];

/* playback */
typedef struct RpReplay {
    RpHeader h;
    uint8_t *buf;                               /* the whole file */
    size_t size;
    uint32_t *off;                              /* event offsets in buf */
    int n, decisions, has_end, first_flow;
    size_t cap, parsed;                         /* live: buf capacity, bytes parsed into events */
    int off_cap;
    RpEnd end;
    char path[MAX_PATH];
    int mirrored;                               /* v10.6.108: seats swapped by VIEW (rp_mirror_swap) */
} RpReplay;
static RpReplay rp;
static volatile int rp_mode;
static int rp_cur, rp_done;                     /* next event, decisions handed out */
static uint8_t *rp_menu;                        /* the CPU FIGHT menu that launched it */
static volatile int rp_stop, rp_eof, rp_stuck, rp_mismatch, rp_bad_setup, rp_end_applied;
static volatile int rp_loose;                   /* v10.6.131 study run: decks and seeds as recorded, the rest of the cards not */
/* v10.6.324: crest / token printings of the recording (rp_art_search). egalt.c makes a deck's Energy Generator and
   tokens as the printing picked on CHANGE ACCESSORIES (offline fights; key = the deck record's +0x1F0 stamp, which the
   recording's flat record carries). A replay builds the fight with the WATCHER's picks of today, so the card hash
   differed whenever they were not the recorder's picks of then (an online recording, made with the base ids, of one's
   own deck with a pick; a pick changed since; since 10.6.309 picks also outlive a re-saved deck): "This replay does not
   match the cards in your game: stopped." = a draw at once. Such a card (uid 54+, outside the decks) is now hashed as
   the printing that gives the recorded hash; the game's card is left as made (same ability rows, egalt.c). */
#define RP_DECK_UIDS   54                       /* uids 0-49 main deck, 50-53 ride deck */
#define RP_ART_MAX     8                        /* cards (by id) per seat that may be another printing */
#define RP_ART_PMAX    24                       /* printings tried per card (egalt.c EG_PMAX) */
#define RP_ART_TRIES   200000                   /* hash tries per seat at most */
static struct { uint8_t *f; int n; uint32_t from[RP_ART_MAX], to[RP_ART_MAX]; } rp_art[2];
static int eg_printings(uint32_t base, uint32_t *out, int max);   /* egalt.c: the card's printings (same name), itself first */
typedef int (*RpPrintingsFn)(uint32_t base, uint32_t *out, int max);
static RpPrintingsFn rp_art_printings = eg_printings;             /* the self test swaps it */
static CRITICAL_SECTION rp_lock;
static int rp_lock_ready;
static char rp_status[160];

/* controls (pause / speed / seek / rewind) */
typedef void (*RpMenuLaunchFn)(uint8_t *menu);
typedef uint8_t (*RpAliveFn)(void *handle);
static RpMenuLaunchFn rp_cpu_launch;
static RpAliveFn rp_task_alive;
static void (*rp_result_orig)(uint8_t *mgr);
static int rp_controls;                         /* loop + result hooks installed */
static volatile LONG rp_cmd;                    /* RP_CMD_* asked by the window, done in the game loop */
static volatile int rp_paused, rp_speed = 1;
static volatile int rp_seek_kind;               /* 0 none, 1 until decision rp_seek_target is asked, 2 until turn rp_seek_turn */
static volatile int rp_seek_target, rp_seek_turn, rp_seek_fast, rp_seek_play;   /* 16x + effects off; play on after */
static int rp_rs_kind, rp_rs_target, rp_rs_fast, rp_rs_play;   /* the seek to run after a restart */
static volatile int rp_rewinding;               /* a restart (or its seek) is under way: the bar says so */
static volatile int rp_turbo;                   /* this frame's steps run against the time budget */
static LONGLONG rp_turbo_t0, rp_turbo_budget;   /* QPC at the frame's loop hook; RP_TURBO_MS in QPC ticks */
static LONGLONG rp_seek_clock;                  /* QPC when the seek (or the restart before it) began; 0 none */
static int rp_seek_frames, rp_seek_steps;       /* turbo frames and steps of this seek, for the log */
static int rp_seek_trig;                        /* trigger checks whose drawn-frame waits were skipped (v10.6.17) */
static int rp_seek_warp;                        /* extra anim act updates in this seek (v10.6.20) */
static volatile int rp_skip_result;             /* the result screen of a restarted fight closes at once */
static uint8_t rp_saved_fx[3];                  /* FightMgr +0x259 cut-ins, +0x25a effects, +0x25b voice */
static int rp_fx_off;
static int rp_turn_first[RP_MAX_TURNS];         /* first decision of each turn, -1 = not seen yet */
static int rp_tag_warn;                         /* recorded with other card data */
static volatile int rp_live;                    /* rp grows while it plays (spectate.c): the end of the data waits */
static volatile int lw_watch;                   /* v10.6.348 livewatch.c: rp is a live Ranked fight (Private Hands on) */
static int rp_parse_more(RpReplay *r);
static int rp_live_append(const uint8_t *p, size_t n)
{
    if (!rp_live || !n) return 0;
    if (rp.size + n > RP_MAX_FILE) return 0;
    if (rp.size + n > rp.cap) {
        size_t nc = rp.cap * 2 > rp.size + n + 4096 ? rp.cap * 2 : rp.size + n + 4096;
        uint8_t *m = (uint8_t *)realloc(rp.buf, nc);
        if (!m) return 0;
        rp.buf = m;
        rp.cap = nc;
    }
    memcpy(rp.buf + rp.size, p, n);
    rp.size += n;
    return rp_parse_more(&rp);
}
/* every recording is also kept in memory: spectate.c streams it to the room (rp_mem_hub = its hub) */
static uint8_t *rp_mem;
static size_t rp_mem_len, rp_mem_cap;
static uint32_t rp_mem_session;
static void *rp_mem_hub;
static int32_t rp_mem_opp = -1;
static int rp_mem_done, rp_mem_decisions;
static ULONGLONG rp_mem_tick;
static void rp_mem_add(const void *p, size_t n)
{
    if (!n || rp_mem_len + n > RP_MAX_FILE) return;
    if (rp_mem_len + n > rp_mem_cap) {
        size_t nc = rp_mem_cap * 2 > rp_mem_len + n + 8192 ? rp_mem_cap * 2 : rp_mem_len + n + 8192;
        uint8_t *m = (uint8_t *)realloc(rp_mem, nc);
        if (!m) return;
        rp_mem = m;
        rp_mem_cap = nc;
    }
    memcpy(rp_mem + rp_mem_len, p, n);
    rp_mem_len += n;
}
/* the room's LIVE panel (spectate.c) shares this overlay */
static int (*rp_sp_visible)(void);
static void (*rp_sp_draw)(float mx, float my);
static void (*rp_sp_click)(int row);
static int (*rp_sp_switch)(uint8_t *g);         /* VIEW: watch the other fighter's side (game thread) */
/* v10.6.79: the result screen's HIDE RESULTS button (resulthide.c) shares this overlay and the result hook */
static int (*rp_rh_frame)(uint8_t *mgr);        /* game thread, before the result update; 1 = skip it this frame */
static void (*rp_rh_reset)(void);
/* v10.6.334: the diversity bonus box on the WIN screen (season.c), before rp_rh_frame; 1 = skip the update this frame */
static int (*rp_db_frame)(uint8_t *mgr);
static uint8_t *rp_result_cur;                  /* game thread: the FightResultMgr whose update is running (ranked.c's setter) */
static int (*rp_rh_visible)(void);
static void (*rp_rh_draw)(float mx, float my);
static void (*rp_rh_click)(void);
static int (*rp_rh_browsing)(void);             /* results hidden + the field cursor ours: the browse guards apply */
/* v10.6.88 selfplay.c (included last): CPU against CPU batches ride on this file's hooks */
static void sf_swap_setup(uint8_t *m, uint8_t *s);
static int sf_setup_begin(uint8_t *param);
static void sf_setup_end(uint8_t *g, int ok);
static void sf_flow(uint8_t *g);
static void sf_decision(uint8_t *think);
static void sf_fight_end(uint8_t *g, int outcome);
static void ff_act_after(uint8_t *a, const void *vt);   /* fastfwd.c */
static int ff_step_after(void);                          /* fastfwd.c */
static void ff_fight_end(void);                          /* fastfwd.c */
static void ff_loop_begin(uint8_t *loop);                /* fastfwd.c (v10.6.306) */
static void ff_frame_end(uint8_t *loop, int again);
static void ff_vol_frame(int k);                /* v10.6.307 (fastfwd.c): the sound is quieter while fast-forwarding */      /* fastfwd.c (v10.6.306) */
static void ff_fast_step(uint8_t *loop);        /* v10.6.365 (fastfwd.c): a fast frame is shown without vsync; rebuild frames unpaced */
static int ff_n_sync, ff_n_rebuild;             /* v10.6.365 (fastfwd.c): counts for the seek line */
static LONGLONG rp_seek_built;                  /* v10.6.365: QPC when a restart's new fight was set up (0 = none yet) */
static LONGLONG rp_qpc(void);
static int (*ff_lost_fn)(void);                          /* fastfwd.c: self test stand-in for "has a fighter lost" */
static void sf_menu_frame(uint8_t *m, int state, int changing);
static int sf_active(void);
static int sf_loop_k(void);
static int sf_turbo_ok(void);
static int sf_visible(void);
static void sf_draw(void);
static int sf_on_key(WPARAM wp, LPARAM lp);
static int sf_recording(void);
static void sf_off(const char *why);
/* v10.6.124 scenario.c (included after selfplay.c): a CPU fight that starts from a board written in a file */
static void sc_swap_setup(uint8_t *m, uint8_t *s);
static int sc_setup_begin(uint8_t *param, int playing);
static void sc_setup_end(uint8_t *g, int ok);
static int sc_in_fight(void);
static int sc_visible(void);
static void sc_draw(void);
static int sc_on_key(WPARAM wp, LPARAM lp);
/* v10.6.93 fightlog.c (included after selfplay.c): a .vgx text file next to every recording */
static void fl_begin(const char *vgr);
static void fl_close(void);
static void fl_decision(uint8_t *think);
/* v10.6.130 study.c (included after fightlog.c): fights between people played back, the board at every decision */
static void st_decision(uint8_t *g, uint8_t *think, const RpDecision *d);
static void st_flow(uint8_t *g);
static void st_fight_end(uint8_t *g, int outcome);
static void st_menu_frame(uint8_t *m, int state, int changing);
static int st_visible(void);
static void st_draw(void);
static int st_on_key(WPARAM wp, LPARAM lp);
static int st_on(void);
/* v10.6.364 study.c: live boards (the board lines written during a shared fight, packed into its recording) */
static void lb_begin(const char *vgr, const RpHeader *h);
static void lb_decision(uint8_t *think, const RpDecision *d);
static void lb_end(FILE *rec, uint8_t *g, int32_t outcome);
static void lb_abort(void);
/* v10.6.310 cpushare.c (included after ranked.c): a person's fights against the fan CPU fighters are shared on Steam */
static void cs_fight_setup(uint8_t *g, int kind, int special);
static void cs_decision(uint8_t *think);
static void cs_fight_end(uint8_t *g, int outcome);
static int st_active(void);
static int st_refuse_answer(const RpDecision *d);
static volatile int rp_sp_can_view;             /* the other fighter's stream is here */
static volatile int rp_view_pending;            /* v10.6.108: VIEW in a recorded replay: the restarted fight is mirrored */
static int rp_ooo[16], rp_ooo_n;                /* v10.6.108: decisions handed out ahead of rp_cur (mirrored replays) */
static unsigned rp_poll_n, rp_poll_last[2];     /* v10.6.108: net polls in this fight, each seat's latest one */
#define RP_AHEAD_POLLS 4                        /* the other seat silent this many polls = it is not being asked */
typedef void *(*RpDeckTopFn)(uint8_t *f);                                       /* 0x140134690 */
typedef void (*RpZoneRemoveFn)(uint8_t *f, void *card, uint8_t flag);           /* 0x1401365f0 */
typedef void (*RpZoneInsertFn)(uint8_t *f, void *card, int32_t zone, uint8_t front, uint8_t flag);   /* 0x1401323c0 */
typedef void (*RpFaceDownFn)(void *card);                                       /* 0x1401196d0 */
static RpDeckTopFn rp_deck_top;                 /* v10.6.108: fight_setup's handicap calls (NULL: not checked) */
static RpZoneRemoveFn rp_zone_remove;
static RpZoneInsertFn rp_zone_insert;
static RpFaceDownFn rp_face_down;
static int rp_name_of(const uint8_t *flat, int slot, char *out, size_t len);
typedef uint8_t (*RpHasIdFn)(void *card_data, uint32_t id);
static RpHasIdFn rp_has_id;                     /* card_data_has_id 0x140049140 (bit 31 = a flag, ignored) */
static int rp_card_ok(uint32_t id)
{
    void *cd = *(void **)RVA(0x140bfd220);      /* g_card_data; not loaded (self test): can't tell */
    return !cd || !rp_has_id || rp_has_id(cd, id);
}

/* picker */
typedef struct RpEntry {
    char path[MAX_PATH]; char line1[96], line2[128], result[16]; int ok, outcome;
    /* v10.6.105: what the Fighter Log replay screen shows (logscreen.c); read = the file parsed */
    int read, kind, turns, decisions, end_reason;
    int64_t started;
    uint8_t fighter[2], nation[2], cpu[2];
    wchar_t name[2][15];                        /* flat +0x264, 14 letters */
    char note[112];                             /* why it can't play / plays with a warning, else "" */
} RpEntry;
/* v10.6.105 logscreen.c (included later): the list shown as the game's Fighter Log screen */
static int lr_native(void);
static int lr_busy(void);
static int lr_on_message(UINT msg, WPARAM wp, LPARAM lp);      /* +vt94: his v10.6.267 Open Folder button */
static int lr_cpu_frame(uint8_t *m);
static int lr_cpu_hidden(const uint8_t *m);
static RpEntry *rp_list;
static int rp_list_n;
static volatile int rp_panel, rp_hold;
static volatile int rp_sel, rp_page;
static volatile LONG rp_watch_req = -1;
static uint8_t *volatile rp_cpu_menu;
static volatile ULONGLONG rp_cpu_tick;
static volatile int rp_cpu_idle;
enum { RP_HIT_OPEN, RP_HIT_STOP, RP_HIT_PREV, RP_HIT_NEXT, RP_HIT_WATCH, RP_HIT_CLOSE, RP_HIT_RESTART, RP_HIT_BACK, RP_HIT_PLAY,
       RP_HIT_STEP, RP_HIT_FWD, RP_HIT_SPEED, RP_HIT_VIEW, RP_HIT_WATCHERS,
       RP_HIT_VERSION,                           /* v10.6.79: CPU opponent versions (cpuversion.c) */
       RP_HIT_LIVE, RP_HIT_ROW = RP_HIT_LIVE + RP_LIVE_ROWS,
       RP_HIT_RESULT = RP_HIT_ROW + RP_ROWS, RP_HIT_HIDE, RP_HITS };
static float rp_rect[RP_HITS][4];
static int rp_press = -1;
static volatile LONG rp_bar_hidden;             /* v10.6.274: the playback bar folded into its small tab (kept until opened) */
static volatile int rp_bar_drawn;               /* v10.6.274: the last draw was the open bar (0 = the tab / not drawn yet) */
static float rp_fake_mx = -1, rp_fake_my = -1;  /* preview: the mouse */
static int rp_fake_mouse;

static volatile DWORD rp_lock_tid;              /* v10.6.40: the thread holding rp_lock, and how deep */
static int rp_lock_depth;
static void rp_lock_on(void)
{
    if (!rp_lock_ready) { InitializeCriticalSection(&rp_lock); rp_lock_ready = 1; }
    EnterCriticalSection(&rp_lock);
    rp_lock_tid = GetCurrentThreadId();
    rp_lock_depth++;
}
static void rp_lock_off(void)
{
    if (--rp_lock_depth <= 0) { rp_lock_depth = 0; rp_lock_tid = 0; }
    LeaveCriticalSection(&rp_lock);
}
/* v10.6.40: a fault between rp_lock_on and rp_lock_off is caught by an outer GUARDED (the overlay draw in the
   Present hook) and skips the unlock; the next rp_lock_on on another thread would then wait forever. The Present
   hook calls this after its guarded block. */
static void rp_lock_release_mine(void)
{
    int n = 0;
    while (rp_lock_ready && rp_lock_tid == GetCurrentThreadId() && rp_lock_depth > 0 && n < 8) { rp_lock_off(); n++; }
    if (n) elog("replay: overlay lock released after a fault (%d)", n);
}

static void rp_set_status(const char *s)
{
    rp_lock_on();
    strncpy_s(rp_status, sizeof rp_status, s ? s : "", _TRUNCATE);
    rp_lock_off();
    if (s && *s) elog("replay: %s", s);
}

/* ---- hashes and fight data ---------------------------------------------------------------------- */

static uint32_t rp_fnv(uint32_t h, uint32_t v)
{
    int i;
    for (i = 0; i < 4; i++) { h ^= (v >> (8 * i)) & 0xFF; h *= 16777619u; }
    return h;
}

static uint8_t *rp_fighter(uint8_t *g, int slot)
{
    return g ? (uint8_t *)rp_fighter_of(g + 0x620 + slot * 0x38) : NULL;
}

/* every card of a fighter (array fighter+0x460, count +0x454, 0xe8 each): id and zone, array order.
   v10.6.324: in a replay a crest / token card of a seat with an rp_art entry is hashed as the recorded printing */
static uint32_t rp_cards_hash(uint8_t *f)
{
    uint32_t h = 2166136261u;
    uint8_t *arr;
    int i, n, k, na = 0;
    const uint32_t *from = NULL, *to = NULL;
    if (!f) return 0;
    n = *(int32_t *)(f + 0x454);
    arr = *(uint8_t **)(f + 0x460);
    if (n < 0 || n > 400 || (n && !arr)) return 0;
    if (rp_mode != RP_OFF)
        for (k = 0; k < 2; k++)
            if (rp_art[k].n && rp_art[k].f == f) { na = rp_art[k].n; from = rp_art[k].from; to = rp_art[k].to; }
    for (i = 0; i < n; i++) {
        uint8_t *c = arr + (size_t)i * 0xE8;
        uint32_t id = FC_ID(c);
        if (na && i >= RP_DECK_UIDS)
            for (k = 0; k < na; k++)
                if (from[k] == id) { id = to[k]; break; }
        h = rp_fnv(h, id);
        h = rp_fnv(h, CARD_ZONE(c));
    }
    return rp_fnv(h, (uint32_t)n);
}

/* v10.6.324: the seat's cards gave another hash than the recording's. Each card outside the decks (uid 54+) whose id
   has other printings (egalt.c makes crests / tokens as the picked one) may have been another of them: every
   combination is tried (each id one variable: a deck has one pick per card) until the recorded hash comes out; it is
   kept in rp_art[seat] (rp_cards_hash then uses it for the setup check and every decision's check). 1 = found. */
static int rp_art_search(uint8_t *f, uint32_t want, int seat)
{
    uint32_t vars[RP_ART_MAX], cand[RP_ART_MAX][RP_ART_PMAX], pre = 2166136261u, h;
    int nc[RP_ART_MAX], idx[RP_ART_MAX], nv = 0, n, i, v, w, first = -1;
    long tries = 0, combos = 1;
    uint8_t *arr;
    if (seat < 0 || seat > 1) return 0;
    rp_art[seat].f = NULL;
    rp_art[seat].n = 0;
    if (!f || !rp_art_printings) return 0;
    n = *(int32_t *)(f + 0x454);
    arr = *(uint8_t **)(f + 0x460);
    if (n <= RP_DECK_UIDS || n > 400 || !arr) return 0;
    for (i = RP_DECK_UIDS; i < n && nv < RP_ART_MAX; i++) {
        uint32_t id = FC_ID(arr + (size_t)i * 0xE8);
        int k;
        for (v = 0; v < nv && vars[v] != id; v++) ;
        if (v < nv || !id) continue;
        k = rp_art_printings(id, cand[nv], RP_ART_PMAX);
        if (k < 2 || k > RP_ART_PMAX || (cand[nv][0] & 0x7FFFFFFFu) != id) continue;
        for (w = 1; w < k; w++) cand[nv][w] &= 0x7FFFFFFFu;      /* card ids carry no foil bit (FC_ID) */
        if (first < 0) first = i;
        vars[nv] = id; nc[nv] = k; idx[nv] = 0; nv++;
        if (combos <= RP_ART_TRIES) combos *= k;
    }
    if (!nv) return 0;
    for (i = 0; i < first; i++) {
        uint8_t *c = arr + (size_t)i * 0xE8;
        pre = rp_fnv(pre, FC_ID(c));
        pre = rp_fnv(pre, CARD_ZONE(c));
    }
    for (;;) {
        for (v = 0; v < nv && ++idx[v] == nc[v]; v++) idx[v] = 0;   /* the next combination (all-first = as made) */
        if (v == nv || ++tries > RP_ART_TRIES) break;
        h = pre;
        for (i = first; i < n; i++) {
            uint8_t *c = arr + (size_t)i * 0xE8;
            uint32_t id = FC_ID(c);
            for (w = 0; w < nv; w++)
                if (vars[w] == id) { id = cand[w][idx[w]]; break; }
            h = rp_fnv(h, id);
            h = rp_fnv(h, CARD_ZONE(c));
        }
        if (rp_fnv(h, (uint32_t)n) != want) continue;
        for (v = 0; v < nv; v++)
            if (idx[v]) {
                rp_art[seat].from[rp_art[seat].n] = vars[v];
                rp_art[seat].to[rp_art[seat].n] = cand[v][idx[v]];
                elog("replay: seat %d: card %u was made as printing %u when recorded (Energy Generator / token art pick)",
                     seat, vars[v], cand[v][idx[v]]);
                rp_art[seat].n++;
            }
        rp_art[seat].f = f;
        return 1;
    }
    elog("replay: seat %d: no printing of its %d crest / token cards gives the recorded cards (%ld of %ld tried)",
         seat, nv, tries > RP_ART_TRIES ? (long)RP_ART_TRIES : tries, combos);
    return 0;
}

static uint32_t rp_check_x(uint8_t *g, uint8_t *f, uint32_t tp_xor)
{
    uint32_t h = rp_cards_hash(f);
    if (g) {
        h = rp_fnv(h, TURN_PLAYER(g) ^ tp_xor);
        h = rp_fnv(h, (uint32_t)PHASE(g));
        h = rp_fnv(h, (uint32_t)TURN_NO(g));
    }
    return h;
}
static uint32_t rp_check(uint8_t *g, uint8_t *f) { return rp_check_x(g, f, 0); }

static uint16_t rp_gv_len(const uint8_t *gv)
{
    unsigned n;
    if (gv[0] != 'G' || gv[1] != 'V') return RP_GV;
    n = 0xC + 4u * ((unsigned)gv[5] + gv[6] + gv[7] + gv[8]);
    return (uint16_t)(n > RP_GV ? RP_GV : n);
}

static void rp_tag(char *out)                   /* 12 bytes: the lobby tag string in the exe */
{
    const char *s = (const char *)RVA(0x1406ac948);
    int i;
    for (i = 0; i < 11 && s[i] >= 0x20 && s[i] < 0x7F; i++) out[i] = s[i];
    memset(out + i, 0, 12 - i);
}

static int rp_dskill_active(int kind, int online, int32_t id)   /* 0x1401216e0's test */
{
    if (!id || !(kind == 3 || kind == 5 || kind == 8 || kind == 9)) return 0;
    return !online || rp_dskill_ok(id);
}

/* engine state that lives across fights: start every fight (and its replay) from the same state */
static void rp_reset_engine_state(void)
{
    memset(g_dl_used, 0, sizeof g_dl_used);
    memset(g_dl_mate, 0, sizeof g_dl_mate);
    g_dl_act = g_dl_pending = g_cur_attach = NULL;
    g_dl_show = g_dl_place_due = 0;
    g_dl_pending_turn = 0;
    g_mk_pending = NULL;                        /* markers.c: a Bomb event still waiting */
    g_mk_pending_ev = 0;
    engine_fight_reset();                       /* v10.6.39: the card modules' per-fight notes (vgdd2_engine.c) */
}

/* ---- files -------------------------------------------------------------------------------------- */

static const char *rp_folder(void)
{
    if (g_rp_test_dir[0]) return g_rp_test_dir;
    if (!rp_dir[0]) {
        char prof[MAX_PATH];
        DWORD n = GetEnvironmentVariableA("USERPROFILE", prof, MAX_PATH);
        if (!n || n >= MAX_PATH - 64) return NULL;
        _snprintf_s(rp_dir, MAX_PATH, _TRUNCATE, "%s\\Saved Games\\VGDD2\\Replays\\", prof);
    }
    return rp_dir;
}

static int rp_make_folder(const char *dir)
{
    char p[MAX_PATH];
    size_t i;
    DWORD a;
    strncpy_s(p, MAX_PATH, dir, _TRUNCATE);
    for (i = 3; p[i]; i++) {
        if (p[i] != '\\') continue;
        p[i] = 0;
        CreateDirectoryA(p, NULL);
        p[i] = '\\';
    }
    a = GetFileAttributesA(dir);
    return a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY);
}

/* the fight kinds that are recorded and can be played back (a self-play fight is kind 8 and asks selfplay.c).
   v10.6.99: story fights (0x140395e20 builds them): 3 most of them, 4 chapter 0 scenarios 0x1f / 0x2e (the story picks
   the trigger checks: rp_rig_ask_hook), 5 chapter 0 scenario 0x31 (no BGM switch, nothing else). Kind 6 = the lesson
   fights before story flag 0x7cf (fixed deck 0x12, tutorial rules through 0x140158c20 not mapped) and 7 = tutorial stay out. */
static int rp_kind_recorded(int kind)
{
    return kind == 0 || kind == 1 || kind == 2 || kind == 3 || kind == 4 || kind == 5 || kind == 9;
}

static const char *rp_mode_name(int kind)
{
    switch (kind) {
    case 0: return "CPU";
    case 1: return "Ranked";
    case 2: return "Free";
    case 3: case 4: case 5: return "Story";     /* v10.6.99 */
    case 8: return "Auto";                      /* v10.6.88: a self-play fight (selfplay.c) */
    case 9: return "DSkill";
    }
    return "Fight";
}

static void rp_write(uint16_t type, const void *p, uint16_t size)
{
    RpEvHead e;
    if (!rp_out) return;
    e.type = type; e.size = size;
    if (fwrite(&e, sizeof e, 1, rp_out) != 1 || (size && fwrite(p, size, 1, rp_out) != 1)) {
        elog("replay: write failed, recording stopped");
        fclose(rp_out);
        rp_out = NULL;
        return;
    }
    fflush(rp_out);
    rp_out_events++;
    rp_mem_add(&e, sizeof e);
    rp_mem_add(p, size);
    if (type == RP_EV_DECISION) rp_mem_decisions++;
    if (type == RP_EV_END) { rp_mem_done = 1; rp_mem_tick = GetTickCount64(); }
}

static void rp_record_close(const char *why)
{
    lb_abort();                                 /* v10.6.364: a board not finished by lb_end is dropped */
    if (!rp_out) return;
    fclose(rp_out);
    rp_out = NULL;
    fl_close();
    elog("replay: recording closed (%s, %d events)", why, rp_out_events);
}

static void rp_record_begin(uint8_t *g, uint8_t *param, uint8_t option9)
{
    RpHeader *h;
    const char *dir = rp_folder();
    char stamp[32], path[MAX_PATH];
    struct tm lt;
    __time64_t now = _time64(NULL);
    int k, i;
    if (!dir || !rp_make_folder(dir)) { elog("replay: no folder for recordings"); return; }
    h = (RpHeader *)calloc(1, sizeof *h);
    if (!h) return;
    memcpy(h->magic, "VGRP", 4);
    h->version = RP_VERSION;
    h->header_size = sizeof *h;
    h->exe_stamp = EXE_TIMESTAMP;
    strncpy_s(h->engine, sizeof h->engine, ENGINE_VERSION, _TRUNCATE);
    rp_tag(h->tag);
    h->started = now;
    h->kind = *(int32_t *)(g + 0x6A0);
    h->regulation = *(int32_t *)(g + 0x6A4);
    h->start_damage = *(int32_t *)(g + 0x33D0);
    h->time_limit = *(int32_t *)(g + 0x33D4);
    h->timer = *(uint8_t *)(g + 0x33CC);
    h->online = rp_online(g) ? 1 : 0;
    h->option9 = option9;
    h->handicap = !h->online && h->kind != 4 && h->kind != 6 && h->kind != 7 && option9 <= 1;
    if (param) memcpy(h->options, param + 0x528, sizeof h->options);
    h->options[sizeof h->options - 1] = vr_replay_mark();   /* ours v10.6.144 vintrules.c: NEW Vintage rules */
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        memcpy(h->flat[k], g + 0x2D54 + k * RP_FLAT, RP_FLAT);
        h->dskill[k] = rp_dskill_active(h->kind, h->online, *(int32_t *)(h->flat[k] + 0x2B4)) ? *(int32_t *)(h->flat[k] + 0x2B4) : 0;
        if (f) { memcpy(h->rng[k], f + 0xA18, sizeof h->rng[k]); h->cards[k] = rp_cards_hash(f); }
    }
    if (_localtime64_s(&lt, &now) != 0) memset(&lt, 0, sizeof lt);
    _snprintf_s(stamp, sizeof stamp, _TRUNCATE, "%04d%02d%02d-%02d%02d%02d", lt.tm_year + 1900, lt.tm_mon + 1, lt.tm_mday,
              lt.tm_hour, lt.tm_min, lt.tm_sec);
    for (i = 0; i < 20; i++) {
        if (i) _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s%s_%s-%d.vgr", dir, stamp, rp_mode_name(h->kind), i + 1);
        else _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s%s_%s.vgr", dir, stamp, rp_mode_name(h->kind));
        if (GetFileAttributesA(path) == INVALID_FILE_ATTRIBUTES) break;
    }
    if (fopen_s(&rp_out, path, "wb") != 0 || !rp_out) { rp_out = NULL; elog("replay: cannot create %s", path); free(h); return; }
    strcpy_s(rp_out_path, MAX_PATH, path);
    rp_out_events = 0;
    if (fwrite(h, sizeof *h, 1, rp_out) != 1) { fclose(rp_out); rp_out = NULL; free(h); return; }
    fflush(rp_out);
    GUARDED("fight log begin", fl_begin(path));  /* v10.6.93 */
    GUARDED("live board begin", lb_begin(path, h));   /* v10.6.364 */
    rp_mem_len = 0;                             /* the stream spectators get (spectate.c) */
    rp_mem_add(h, sizeof *h);
    rp_mem_session = (uint32_t)(GetTickCount64() * 2654435761u) ^ (uint32_t)now ^ (uint32_t)(uintptr_t)g;
    if (!rp_mem_session) rp_mem_session = 1;
    rp_mem_hub = h->online ? *(void **)(g + 0x2D48) : NULL;
    rp_mem_opp = h->online ? *(int32_t *)(g + 0x2D50) : -1;
    rp_mem_done = rp_mem_decisions = 0;
    elog("replay: recording %s (kind %d, %s, regulation %d, start damage %d, handicap %d, D Skill %d/%d)",
         path, h->kind, h->online ? "online" : "offline", h->regulation, h->start_damage, h->handicap, h->dskill[0], h->dskill[1]);
    free(h);
}

static void rp_record_flow(uint8_t *g)
{
    uint32_t rng[2][8];
    int k;
    memset(rng, 0, sizeof rng);
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (f) memcpy(rng[k], f + 0xA1C, sizeof rng[k]);
    }
    rp_write(RP_EV_FLOW, rng, sizeof rng);
}

static uint8_t rp_gv_big[0x1000 + 0x40];        /* v10.6.40: the serializer has no bound (four byte counts) */

static void rp_record_decision(uint8_t *think)
{
    RpDecision d;
    uint8_t *f;
    unsigned n;
    if (rp_out_events >= RP_MAX_EVENTS) { rp_record_close("too many events"); return; }
    memset(&d, 0, sizeof d);
    f = rp_think_fighter(think);
    d.slot = *(uint16_t *)(think + 0x280);
    d.side = f ? (uint16_t)*(int32_t *)(f + 0x108) : 0xFFFF;
    d.req_kind = *(int32_t *)(think + 0x278);
    if (f) memcpy(d.rng, f + 0xA1C, sizeof d.rng);
    d.check = rp_check(game(), f);
    rp_gv_big[0] = 0;
    rp_gv_write(think + 0x128, rp_gv_big);      /* into a big buffer: the record's 0x20C overflowed past 128 entries */
    n = rp_gv_big[0] == 'G' && rp_gv_big[1] == 'V'
            ? 0xC + 4u * ((unsigned)rp_gv_big[5] + rp_gv_big[6] + rp_gv_big[7] + rp_gv_big[8]) : RP_GV;
    if (n > RP_GV) { rp_record_close("a decision too big to record"); return; }
    memcpy(d.gv, rp_gv_big, n);
    d.gv_len = rp_gv_len(d.gv);
    rp_write(RP_EV_DECISION, &d, (uint16_t)(RP_DEC_FIXED + d.gv_len));
    if (rp_out) GUARDED("live board decision", lb_decision(think, &d));   /* v10.6.364 */
}

/* return addresses of set_lost calls the rules make by themselves (a replay repeats them) */
static int rp_loss_external(uint64_t va)
{
    return va != 0x1400d7f26ull && va != 0x1400e017aull;
}

static void rp_record_loss(uint8_t *fighter, uint64_t va)
{
    uint8_t *g = game();
    RpLoss l;
    int k;
    if (!rp_loss_external(va)) return;
    l.slot = 0xFFFF;
    for (k = 0; k < 2; k++) if (rp_fighter(g, k) == fighter) l.slot = (uint16_t)k;
    l.reason = g ? *(uint16_t *)(g + 0x33CE) : 0;
    l.site = (uint32_t)(va - 0x140000000ull);
    rp_write(RP_EV_LOSS, &l, sizeof l);
    elog("replay: slot %d lost outside a decision (from %#llx)", (int)(int16_t)l.slot, va);
}

static void rp_record_end(uint8_t *g, int32_t outcome)
{
    RpEnd e;
    int k;
    memset(&e, 0, sizeof e);
    e.outcome = outcome;
    if (g) {
        e.reason = *(uint16_t *)(g + 0x33CE);
        e.turns = TURN_NO(g);
        for (k = 0; k < 2; k++) {
            uint8_t *f = rp_fighter(g, k);
            e.lost[k] = f ? f[0x99E0] : 0;
        }
    }
    rp_write(RP_EV_END, &e, sizeof e);
    if (rp_out) GUARDED("live board end", lb_end(rp_out, g, outcome));   /* v10.6.364: after END, the file only */
    rp_record_close("fight over");
}

/* ---- reading a file ------------------------------------------------------------------------------ */

static void rp_free(RpReplay *r)
{
    free(r->buf);
    free(r->off);
    memset(r, 0, sizeof *r);
}

static const RpEvHead *rp_ev(const RpReplay *r, int i) { return (const RpEvHead *)(r->buf + r->off[i]); }

/* events in buf[parsed..size): complete ones only (a live stream or a file cut short ends mid-event) */
static int rp_parse_more(RpReplay *r)
{
    size_t pos = r->parsed;
    while (pos + sizeof(RpEvHead) <= r->size) {
        const RpEvHead *e = (const RpEvHead *)(r->buf + pos);
        if (pos + sizeof *e + e->size > r->size) break;
        if (r->n == r->off_cap) {
            int nc = r->off_cap ? r->off_cap * 2 : 256;
            uint32_t *m = (uint32_t *)realloc(r->off, nc * sizeof *m);
            if (!m) return 0;
            r->off = m;
            r->off_cap = nc;
        }
        r->off[r->n++] = (uint32_t)pos;
        if (e->type == RP_EV_DECISION && e->size >= RP_DEC_FIXED) r->decisions++;
        if (e->type == RP_EV_END && e->size >= sizeof(RpEnd)) { r->has_end = 1; memcpy(&r->end, e + 1, sizeof r->end); }
        pos += sizeof *e + e->size;
    }
    r->parsed = pos;
    r->first_flow = r->n > 0 && rp_ev(r, 0)->type == RP_EV_FLOW && rp_ev(r, 0)->size >= 64;
    return 1;
}

static int rp_parse(RpReplay *r, uint8_t *buf, size_t size, char *why, size_t whylen)
{
    r->buf = buf;
    r->size = r->cap = size;
    if (size < sizeof(RpHeader)) { strcpy_s(why, whylen, "not a replay file"); return 0; }
    memcpy(&r->h, buf, sizeof r->h);
    if (memcmp(r->h.magic, "VGRP", 4) != 0) { strcpy_s(why, whylen, "not a replay file"); return 0; }
    if (r->h.version != RP_VERSION || r->h.header_size != sizeof(RpHeader)) {
        strcpy_s(why, whylen, "made by another version of the replay recorder");
        return 0;
    }
    r->parsed = sizeof(RpHeader);
    r->n = r->off_cap = 0;
    r->off = NULL;
    if (!rp_parse_more(r)) { strcpy_s(why, whylen, "out of memory"); return 0; }
    return 1;
}

/* v10.6.108 VIEW in a recorded replay: the same fight with the seats the other way round, as the other player's
   own recording would hold it. A seat is the order of the FightSetup's records (g+0x620 + seat * 0x38; seat 0 is
   drawn at the bottom and is the side whose hand shows): header records, RNG seeds, card hashes, D Skill, a
   DECISION's or LOSS's slot, END's outcome (1 seat 0 lost / 2 seat 1 lost) and lost flags, FLOW's two RNG halves.
   A record's +0 is its side, which stays with the player: GV owner bytes (g+0x690 + side * 8), card owners and the
   turn player are sides, so the commands and check hashes keep their bytes. An online guest records itself on
   seat 0 with side 1 (20261114-001258_Free.vgr: flat[0] +0 = 1, its own rides are owner 1), and such recordings
   play (live VIEW loads them). Swapping twice gives the file back. */
static void rp_mirror_end(RpEnd *e)
{
    uint8_t t = e->lost[0];
    e->lost[0] = e->lost[1];
    e->lost[1] = t;
    if (e->outcome == 1 || e->outcome == 2) e->outcome = 3 - e->outcome;
}

static void rp_mirror_swap(RpReplay *r)
{
    uint8_t tf[RP_FLAT];
    uint32_t tr[9], tc;
    int32_t td;
    int i;
    memcpy(tf, r->h.flat[0], RP_FLAT); memcpy(r->h.flat[0], r->h.flat[1], RP_FLAT); memcpy(r->h.flat[1], tf, RP_FLAT);
    memcpy(tr, r->h.rng[0], sizeof tr); memcpy(r->h.rng[0], r->h.rng[1], sizeof tr); memcpy(r->h.rng[1], tr, sizeof tr);
    tc = r->h.cards[0]; r->h.cards[0] = r->h.cards[1]; r->h.cards[1] = tc;
    td = r->h.dskill[0]; r->h.dskill[0] = r->h.dskill[1]; r->h.dskill[1] = td;
    for (i = 0; i < r->n; i++) {
        RpEvHead *e = (RpEvHead *)(r->buf + r->off[i]);
        uint8_t *p = (uint8_t *)(e + 1);
        if (e->type == RP_EV_DECISION && e->size >= RP_DEC_FIXED) {
            RpDecision *d = (RpDecision *)p;
            if (d->slot < 2) d->slot ^= 1;
        } else if (e->type == RP_EV_FLOW && e->size >= 64) {
            uint8_t t[32];
            memcpy(t, p, 32); memcpy(p, p + 32, 32); memcpy(p + 32, t, 32);
        } else if (e->type == RP_EV_LOSS && e->size >= sizeof(RpLoss)) {
            RpLoss *l = (RpLoss *)p;
            if (l->slot < 2) l->slot ^= 1;
        } else if (e->type == RP_EV_END && e->size >= sizeof(RpEnd)) {
            rp_mirror_end((RpEnd *)p);
        }
    }
    if (r->has_end) rp_mirror_end(&r->end);
    r->mirrored = !r->mirrored;
}

/* a replay from memory (a live stream so far): the bytes are copied */
static int rp_load_mem(const uint8_t *p, size_t n, RpReplay *r, char *why, size_t whylen)
{
    uint8_t *buf;
    memset(r, 0, sizeof *r);
    if (n < sizeof(RpHeader) || n > RP_MAX_FILE) { strcpy_s(why, whylen, "the fight has not started yet"); return 0; }
    buf = (uint8_t *)malloc(n);
    if (!buf) { strcpy_s(why, whylen, "out of memory"); return 0; }
    memcpy(buf, p, n);
    strcpy_s(r->path, MAX_PATH, "live");
    if (!rp_parse(r, buf, n, why, whylen)) { rp_free(r); return 0; }
    return 1;
}

static int rp_load(const char *path, RpReplay *r, char *why, size_t whylen)
{
    FILE *f = NULL;
    uint8_t *buf;
    long size;
    memset(r, 0, sizeof *r);
    if (fopen_s(&f, path, "rb") != 0 || !f) { strcpy_s(why, whylen, "cannot open the file"); return 0; }
    fseek(f, 0, SEEK_END);
    size = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (size <= 0 || (unsigned long)size > RP_MAX_FILE) { fclose(f); strcpy_s(why, whylen, "not a replay file"); return 0; }
    buf = (uint8_t *)malloc((size_t)size);
    if (!buf || fread(buf, 1, (size_t)size, f) != (size_t)size) { fclose(f); free(buf); strcpy_s(why, whylen, "cannot read the file"); return 0; }
    fclose(f);
    strncpy_s(r->path, MAX_PATH, path, _TRUNCATE);
    if (!rp_parse(r, buf, (size_t)size, why, whylen)) { rp_free(r); return 0; }
    return 1;
}

/* can this game play it? 0 no, 1 yes, 2 yes but recorded with other card data (why says which) */
static int rp_playable(const RpReplay *r, char *why, size_t whylen)
{
    char tag[12];
    int32_t s0 = *(const int32_t *)r->h.flat[0], s1 = *(const int32_t *)r->h.flat[1];
    rp_tag(tag);
    if (r->h.exe_stamp != EXE_TIMESTAMP) { strcpy_s(why, whylen, "recorded with another version of the game"); return 0; }
    if (!(rp_kind_recorded(r->h.kind) || r->h.kind == 8) || s0 == s1 ||
        (uint32_t)s0 > 1 || (uint32_t)s1 > 1) { strcpy_s(why, whylen, "not a fight this recorder can play"); return 0; }
    if (!r->first_flow || r->decisions == 0) { strcpy_s(why, whylen, "the recording stopped before the fight began"); return 0; }
    {   /* flat record +0x10 = deck: main deck, two more card zones, ride deck = 70 card ids (0 = empty) */
        int k, i;
        for (k = 0; k < 2; k++)
            for (i = 0; i < 0x118 / 4; i++) {
                uint32_t id = *(const uint32_t *)(r->h.flat[k] + 0x10 + i * 4);
                if (id && !rp_card_ok(id)) {
                    _snprintf_s(why, whylen, _TRUNCATE, "it has a card this game does not have (id %u)", id & 0x7FFFFFFFu);
                    return 0;
                }
            }
    }
    if (strncmp(r->h.tag, tag, 12) != 0) {             /* new cards are harmless; changed ones show as a warning */
        _snprintf_s(why, whylen, _TRUNCATE, "recorded with card data %.11s (you have %.11s): may differ", r->h.tag, tag);
        return 2;
    }
    return 1;
}

/* ---- playback ------------------------------------------------------------------------------------ */

static void rp_reset(const char *why)
{
    if (rp_mode != RP_OFF) elog("replay: playback off (%s)", why);
    rp_mode = RP_OFF;
    rp_menu = NULL;
    memset(rp_art, 0, sizeof rp_art);           /* v10.6.324 */
    rp_stop = rp_eof = rp_stuck = rp_mismatch = rp_bad_setup = rp_end_applied = 0;
    rp_paused = rp_seek_kind = rp_rewinding = rp_skip_result = rp_fx_off = rp_tag_warn = rp_live = lw_watch = 0;
    rp_turbo = 0;
    rp_seek_clock = 0;
    rp_speed = 1;
    rp_view_pending = rp_ooo_n = 0;             /* v10.6.108 */
    InterlockedExchange(&rp_cmd, RP_CMD_NONE);
    rp_free(&rp);
}

/* end the fight now: both fighters lost = a draw (the game's own end path, like a surrender) */
static void rp_end_fight(uint8_t *g, const char *why)
{
    int k;
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (f) f[0x99E0] = 1;
    }
    if (g) *(uint16_t *)(g + 0x33CE) = 15;      /* Draw */
    rp_stop = 0;
    rp_set_status(why);
}

/* v10.6.102: a replay file to watch on the next idle CPU FIGHT frame, by path (logscreen.c: the rank history's
   Select; game thread only) */
static char rp_watch_file[MAX_PATH];
static volatile LONG rp_watch_file_req;
/* v10.6.348 livewatch.c: CPU FIGHT plays a live Ranked fight's stream (logscreen.c asks, lw_launch builds it); VIEW swaps
   the stream in when the restarted watch fight is built again (rp_rearm) */
static volatile LONG rp_watch_live_req;
static void (*rp_lw_launch)(uint8_t *m);
static void (*rp_lw_rearm)(void);

/* the menu screen asked to watch `path` (game thread) */
static void rp_launch_file(uint8_t *m, const char *path)
{
    char why[160];
    int32_t n, *chosen, hi, *variant;
    if (!path || !path[0]) return;
    rp_reset("new replay");
    sf_off("a replay was started");
    if (!rp_load(path, &rp, why, sizeof why) || !(rp_tag_warn = rp_playable(&rp, why, sizeof why))) {
        char msg[200];
        _snprintf_s(msg, sizeof msg, _TRUNCATE, "Cannot play this replay: %s.", why);
        rp_set_status(msg);
        rp_free(&rp);
        return;
    }
    n = *(int32_t *)(m + 0x24F24);
    if (n <= 0) { rp_set_status("Cannot start a replay: the CPU list is empty."); rp_free(&rp); return; }
    chosen = (int32_t *)(m + 0x4CA0);
    hi = *(int32_t *)(m + 0x4C9C);
    if (*chosen < 0 || *chosen >= n) *chosen = (hi >= 0 && hi < n) ? hi : 0;
    if (rc_is_random(m, *chosen)) *chosen = rc_first_real(m);     /* v10.6.290: never the RANDOM entry (no deck) */
    variant = (int32_t *)(m + 0x254BC);
    if (*variant < 0 || *variant > 3) *variant = 0;
    rp_menu = m;
    rp_cur = rp_done = 0;
    rp_stop = rp_eof = rp_stuck = rp_mismatch = rp_bad_setup = rp_end_applied = 0;
    rp_mode = RP_ARMED;
    rp_fade_out(1);
    *(int32_t *)(m + 0x11C) = 8;                /* wait for the fade, then state 9 builds the fight */
    *(uint8_t *)(m + 0x124) = 1;
    memset(rp_turn_first, 0xFF, sizeof rp_turn_first);
    if (rp_tag_warn == 2) {
        char msg[200];
        _snprintf_s(msg, sizeof msg, _TRUNCATE, "Note: %s.", why);
        rp_set_status(msg);
        rp_tag_warn = 1;
    } else {
        rp_tag_warn = 0;
        rp_set_status("");
    }
    elog("replay: watching %s (%d decisions)", path, rp.decisions);
}

/* the menu screen asked to watch list entry `idx` (game thread) */
static void rp_launch(uint8_t *m, LONG idx)
{
    char path[MAX_PATH] = "";
    rp_lock_on();
    if (idx >= 0 && idx < rp_list_n && rp_list[idx].ok) strncpy_s(path, MAX_PATH, rp_list[idx].path, _TRUNCATE);
    rp_lock_off();
    if (path[0]) rp_launch_file(m, path);
}

/* a FightSetup for the loaded replay: both records Net, kind 8, no hub, no clock */
static void rp_fill_setup(uint8_t *s)
{
    int k;
    for (k = 0; k < 2; k++) {
        uint8_t w[RP_FLAT];
        memcpy(w, rp.h.flat[k], RP_FLAT);
        *(int32_t *)(w + 0x4) = 2;              /* Net thinker: decisions come from the file */
        *(int32_t *)(w + 0x2B4) = rp.h.dskill[k];
        rp_from_flat(s + k * 0x268, w);
    }
    *(int32_t *)(s + 0x4D0) = 8;                /* Replay */
    *(int32_t *)(s + 0x524) = rp.h.regulation;
    *(uint8_t *)(s + 0x56C) = 0;                /* no clock */
    *(int32_t *)(s + 0x670) = rp.mirrored && rp.h.handicap ? 0 : rp.h.start_damage;   /* v10.6.108: see rp_mirror_handicap */
    *(int32_t *)(s + 0x674) = rp.h.time_limit > 0 ? rp.h.time_limit : 300;
    *(uint64_t *)(s + 0x518) = 0;               /* no hub */
    *(int32_t *)(s + 0x520) = 0;
    if (*(void **)(s + 0x510)) elog("replay: the fight setup has a command callback (unexpected)");
}

/* CPU builder, just before fight::Fight copies its FightParam (rbp+0x400) */
static void rp_swap_setup(uint8_t *m, uint8_t *s)
{
    if (ap_swap(m, s)) return;                  /* v10.6.113 autoplay.c: a CPU-vs-CPU test fight */
    if (rp_mode != RP_ARMED || m != rp_menu) return;
    rp_fill_setup(s);
    rp_mode = RP_LAUNCHING;
    elog("replay: CPU fight setup replaced (kind 8, regulation %d, start damage %d)", rp.h.regulation, rp.h.start_damage);
}

static void rp_launch_cb(Regs *r)
{
    GUARDED("replay launch", rp_swap_setup((uint8_t *)r->rsi, (uint8_t *)(r->rbp + 0x400)));
    GUARDED("selfplay launch", sf_swap_setup((uint8_t *)r->rsi, (uint8_t *)(r->rbp + 0x400)));   /* v10.6.88 */
    GUARDED("scenario launch", sc_swap_setup((uint8_t *)r->rsi, (uint8_t *)(r->rbp + 0x400)));   /* v10.6.124 */
}

/* v10.6.131: every deck card of `f` (list index = the uid answers use: 0-49 main deck, 50-53 ride deck) is the card
   the recording's flat record lists there */
static int rp_decks_match(uint8_t *f, const uint8_t *flat)
{
    const uint8_t *arr;
    int i, n;
    if (!f) return 0;
    n = *(int32_t *)(f + 0x454);
    arr = *(uint8_t **)(f + 0x460);
    if (!arr || n < 50 || n > 400) return 0;
    for (i = 0; i < 54 && i < n; i++) {
        uint32_t want = *(const uint32_t *)(flat + 0x10 + 4 * (i < 50 ? i : i + 10)) & 0x7FFFFFFFu;
        if (i >= 50 && want == 0) continue;
        if (FC_ID(arr + (size_t)i * 0xE8) != want) return 0;
    }
    return 1;
}

static void rp_verify_setup(uint8_t *g)
{
    int k, bad = 0, seeds = 1, decks = 1;
    rp_loose = 0;
    memset(rp_art, 0, sizeof rp_art);
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (!f || memcmp(f + 0xA18, rp.h.rng[k], sizeof rp.h.rng[k]) != 0) seeds = 0;
        /* v10.6.324: crests / tokens of other art picks than the recorder's are no difference */
        if (!f || (rp_cards_hash(f) != rp.h.cards[k] && !rp_art_search(f, rp.h.cards[k], k))) bad = 1;
        if (!rp_decks_match(f, rp.h.flat[k])) decks = 0;
    }
    if (!seeds) bad = 1;
    rp_mode = RP_PLAYING;
    rp_cur = 0;
    if (rp_rewinding && rp_seek_clock && !rp_seek_built) rp_seek_built = rp_qpc();   /* v10.6.365: for the seek line */
    if (bad && st_active() && seeds && decks) {   /* v10.6.131: only the cards outside the decks differ (token pool of
                                                    older card data): a study run plays on, study.py checks every answer */
        rp_loose = 1;
        elog("replay: the cards outside the decks differ from the recording (other card data): played on for the study run");
    } else if (bad) {
        if (st_active()) elog("replay: setup differs (seeds %s, decks %s)", seeds ? "as recorded" : "DIFFER", decks ? "as recorded" : "DIFFER");
        rp_mismatch = rp_bad_setup = 1;
        rp_stop = 1;
        rp_set_status("This replay does not match the cards in your game: stopped.");
    }
}

/* v10.6.108: fight_setup's Difficulty 0/1 handicap (option byte 9 at 0 / 1, 0x14016ef7c) is its last step: the top
   2 deck cards of SEAT 1 (fighter_of(g+0x658), 0x14016ef8d) go face down into the damage zone (0x14016efb0: deck top
   0x140134690, zone_remove 0x1401365f0(f, card, 1), zone_insert 0x1401323c0(f, card, 0xc, 0, 1), card_set_face_down
   0x1401196d0), and start damage is skipped. A mirrored replay has that CPU on seat 0: the setup runs without the
   handicap (byte 9 = 2, start damage 0, which the handicap path never applied) and the same calls are made for seat
   0 afterwards; the card hashes compared next say whether it came out as recorded. */
static uint64_t rp_call_to(uint64_t va)        /* the target of the e8 call at va, 0 = no call there */
{
    const uint8_t *p = RVA(va);
    return p[0] == 0xE8 ? va + 5 + (uint64_t)(int64_t)*(const int32_t *)(p + 1) : 0;
}

static int rp_handicap_site_ok(void)            /* the handicap loop as rp_mirror_handicap repeats it */
{
    static const uint8_t seat1[] = {0x48, 0x8D, 0x8F, 0x58, 0x06, 0x00, 0x00};      /* lea rcx, [rdi+0x658] */
    static const uint8_t zone[] = {0x41, 0xB8, 0x0C, 0x00, 0x00, 0x00, 0xC6, 0x44, 0x24, 0x20, 0x01, 0x45, 0x33, 0xC9};
    return memcmp(RVA(0x14016ef8d), seat1, sizeof seat1) == 0 && memcmp(RVA(0x14016efc9), zone, sizeof zone) == 0 &&
           RVA(0x14016efbb)[0] == 0x41 && RVA(0x14016efbd)[0] == 0x01 &&                  /* mov r8b, 1 */
           rp_call_to(0x14016efb3) == 0x140134690 && rp_call_to(0x14016efc4) == 0x1401365f0 &&
           rp_call_to(0x14016efdd) == 0x1401323c0 && rp_call_to(0x14016efe5) == 0x1401196d0;
}

static void rp_mirror_handicap(uint8_t *g)
{
    uint8_t *f = rp_fighter(g, 0);
    int i;
    if (!f || !rp_deck_top || !rp_zone_remove || !rp_zone_insert || !rp_face_down) return;
    for (i = 0; i < 2; i++) {
        void *c = rp_deck_top(f);
        if (!c) break;
        rp_zone_remove(f, c, 1);
        rp_zone_insert(f, c, 0xC, 0, 1);
        rp_face_down(c);
    }
    elog("replay: mirrored view: the CPU handicap's 2 damage put on seat 0");
}

static uint8_t rp_setup_hook(uint8_t *g, uint8_t *param)
{
    uint8_t r, *opt = NULL, opt9 = 2, saved = 0;
    int kind = -1, playing = 0, sf = 0, sc = 0;
    __try {
        rp_record_close("next fight");
        rp_reset_engine_state();
        kind = *(int32_t *)(param + 0x4D0);
        opt = rp_options();
        if (opt) opt9 = opt[9];
        playing = rp_mode == RP_LAUNCHING && kind == 8;
        if (playing && opt) { saved = 1; opt[9] = rp.h.handicap && !rp.mirrored ? 0 : 2; }
        sf = !playing && sf_setup_begin(param);                   /* v10.6.88: a self-play fight (selfplay.c) */
        if (sf && opt) { saved = 1; opt[9] = 2; }                /* nobody starts with 2 damage */
        sc = sc_setup_begin(param, playing);                     /* v10.6.124: a scenario fight (scenario.c) */
        if (sc && opt) { saved = 1; opt[9] = 2; }
        sl_fight_setup_begin(param);           /* v10.6.71 sealed.c: Sneak Preview rules on / off (before the deck checks) */
        ex_fight_setup_begin(param);           /* v10.6.77 exfmt.c: a fight with an Extreme deck runs Standard rules */
        if (!playing && rp_mode != RP_OFF) rp_reset("another fight started");   /* a launch that never came */
        else if (!playing && (rp_seek_kind || rp_live || rp_rewinding || rp_paused)) {
            /* v10.6.40: a live watch can set these while rp_mode is still OFF (spectate.c sp_start, during the fade
               before sp_launch); if the room went away then, every later fight ran its frames at 16x steps with the
               replay keys taken. A plain fight never has them. */
            elog("replay: leftover seek/live state cleared at fight setup (seek %d, live %d, rewinding %d, paused %d)",
                 rp_seek_kind, rp_live, rp_rewinding, rp_paused);
            rp_seek_kind = rp_seek_fast = rp_live = rp_rewinding = rp_paused = lw_watch = 0;
            InterlockedExchange(&rp_cmd, RP_CMD_NONE);
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay: fault before fight setup"); }
    r = rp_setup_orig(g, param);
    if (saved) opt[9] = opt9;
    __try {
        if (r) vr_fight_setup_end(g, playing);   /* ours v10.6.144 vintrules.c: OLD / NEW Vintage rules for this fight */
        if (playing) {
            rp_fx_off = 0;                      /* a new FightMgr: the old one's saved options are gone with it */
            if (r && rp.mirrored && rp.h.handicap) rp_mirror_handicap(g);   /* v10.6.108 */
            if (r) rp_verify_setup(g);
            else { rp_mode = RP_DONE; rp_set_status("The replay fight could not be set up."); }
        } else if (r && rp_mode == RP_OFF && !sc && (rp_kind_recorded(kind) || (kind == 8 && ap_fighting()) || (sf && sf_recording()))) {   /* v10.6.124: no scenario recordings */
            if (ap_fighting()) rp_fx_off = 0;   /* v10.6.113: a new FightMgr for the autoplay fight */
            rp_record_begin(g, param, sf ? 2 : opt9);
        }
        if (sf) sf_setup_end(g, r);
        if (sc) sc_setup_end(g, r);
        ac_fight_setup_end(g, r);              /* +vt94: their v10.6.181 accel.c */
        if (r && !playing && rp_ext_setup) rp_ext_setup(g, kind);
        cs_fight_setup(r ? g : NULL, kind, sf || sc || playing);   /* v10.6.310: after the recording was opened (its name) */
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay: fault after fight setup"); }
    return r;
}

/* cut-ins, effects and voice off while seeking fast (FightMgr +0x259.. = the in-fight options) */
static void rp_fx(uint8_t *g, int off)
{
    if (!g) return;
    if (off && !rp_fx_off) { memcpy(rp_saved_fx, g + 0x259, sizeof rp_saved_fx); memset(g + 0x259, 0, sizeof rp_saved_fx); rp_fx_off = 1; }
    else if (!off && rp_fx_off) { memcpy(g + 0x259, rp_saved_fx, sizeof rp_saved_fx); rp_fx_off = 0; }
}

static LONGLONG rp_qpc(void) { LARGE_INTEGER t; QueryPerformanceCounter(&t); return t.QuadPart; }

static int rp_seek_sync0, rp_seek_rb0;          /* v10.6.365: ff_n_sync / ff_n_rebuild when the clock started */
static void rp_seek_clock_start(void)
{
    rp_seek_clock = rp_qpc();
    rp_seek_frames = rp_seek_steps = rp_seek_trig = rp_seek_warp = 0;
    rp_seek_built = 0; rp_seek_sync0 = ff_n_sync; rp_seek_rb0 = ff_n_rebuild;
}

static void rp_seek_start(uint8_t *g, int kind, int target, int fast, int play)
{
    if (!rp_rewinding || !rp_seek_clock) rp_seek_clock_start();   /* after a restart: timed from the restart */
    rp_seek_target = kind == 1 ? target : 0;
    rp_seek_turn = kind == 2 ? target : 0;
    rp_seek_fast = fast;
    rp_seek_play = play;
    rp_seek_kind = kind;
    rp_paused = 0;
    if (fast) rp_fx(g, 1);
}

static int rp_seek_reached(uint8_t *g)
{
    if (rp_seek_kind == 1) return rp_done >= rp_seek_target;
    if (rp_seek_kind == 2) return g && TURN_NO(g) >= rp_seek_turn;
    if (rp_seek_kind == 3) return 0;           /* to the live edge: ends where the data does */
    return 1;
}

static void rp_seek_end(uint8_t *g)
{
    if (rp_seek_clock && rp_seek_fast) {
        LARGE_INTEGER f;
        QueryPerformanceFrequency(&f);
        elog("replay: seek done in %.1f s at decision %d (%d fast frames, %d steps, %d a frame, %d trigger checks, %d extra act updates)",
             (double)(rp_qpc() - rp_seek_clock) / (double)f.QuadPart, rp_done, rp_seek_frames, rp_seek_steps,
             rp_seek_frames ? rp_seek_steps / rp_seek_frames : 0, rp_seek_trig, rp_seek_warp);
        elog("replay: ... of it %.2f s rebuilding the fight, %.2f s playing it again; %d frames shown without vsync, "   /* v10.6.365 */
             "%d rebuild frames without waiting",
             rp_seek_built ? (double)(rp_seek_built - rp_seek_clock) / (double)f.QuadPart : 0.0,
             (double)(rp_qpc() - (rp_seek_built ? rp_seek_built : rp_seek_clock)) / (double)f.QuadPart,
             ff_n_sync - rp_seek_sync0, ff_n_rebuild - rp_seek_rb0);
    }
    rp_seek_clock = 0;
    rp_seek_kind = 0;
    rp_rewinding = 0;
    rp_fx(g, 0);
    rp_paused = !rp_seek_play;
    if (!rp_stuck && !rp_mismatch) rp_set_status(rp_paused ? "Paused. Arrow keys / mouse: look at the cards." : "");
}

/* the same replay from the start (game thread): both fighters lose, the result screen is skipped, the CPU
   FIGHT menu (state 11) builds the fight again (rp_menu_frame), then the seek in rp_rs_* runs */
static void rp_restart(uint8_t *g, int kind, int target, int fast, int play, const char *msg)
{
    int k;
    if (rp_mode != RP_PLAYING || !g || !rp_controls) return;
    rp_rs_kind = kind; rp_rs_target = target; rp_rs_fast = fast; rp_rs_play = play;
    rp_seek_kind = 0;
    rp_seek_clock_start();
    rp_paused = 0;
    rp_fx(g, 0);
    rp_skip_result = 1;
    rp_rewinding = 1;
    rp_mode = RP_RESTARTING;
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (f) f[0x99E0] = 1;
    }
    *(uint16_t *)(g + 0x33CE) = 15;
    rp_set_status(msg);
    elog("replay: restart (seek kind %d to %d)", kind, target);
}

/* menu::CpuFight state 11 saw the restarted fight's task gone: build it again */
static void rp_rearm_state(void)                /* a restart's new fight starts from here (any launcher) */
{
    rp_cur = rp_done = 0;
    rp_stop = rp_eof = rp_stuck = rp_end_applied = rp_mismatch = rp_bad_setup = 0;
    rp_skip_result = 0;
    rp_ooo_n = 0;
    rp_poll_n = rp_poll_last[0] = rp_poll_last[1] = 0;
    if (rp_view_pending) {                      /* v10.6.108: VIEW: the new fight is built with the seats swapped */
        rp_view_pending = 0;
        if (!rp_live) {
            char a[32] = "", msg[96];
            rp_mirror_swap(&rp);
            rp_name_of(rp.h.flat[0], 0, a, sizeof a);
            _snprintf_s(msg, sizeof msg, _TRUNCATE, "Switching view: %s...", a[0] ? a : "the other side");
            rp_set_status(msg);
            elog("replay: view switched (%s seat 0 now, %s)", a, rp.mirrored ? "mirrored" : "as recorded");
        }
    }
    rp_mode = RP_ARMED;
    if (rp_rs_kind) rp_seek_start(NULL, rp_rs_kind, rp_rs_target, rp_rs_fast, rp_rs_play);
    else rp_rewinding = 0;
}

static void rp_rearm(uint8_t *m)
{
    if (rp_lw_rearm) GUARDED("live watch view", rp_lw_rearm());   /* v10.6.348: VIEW in a live Ranked watch */
    rp_rearm_state();
    rp_cpu_launch(m);                           /* the launch hook swaps the records in (mode -> LAUNCHING) */
    if (rp_mode == RP_ARMED) { elog("replay: restart did not reach the launch hook"); rp_reset("restart failed"); }
}

static void rp_flow(uint8_t *g)
{
    if (rp_mode == RP_PLAYING) {
        const RpEvHead *e;
        int k;
        if (rp_cur >= rp.n) return;
        e = rp_ev(&rp, rp_cur);
        if (e->type != RP_EV_FLOW) return;
        for (k = 0; k < 2; k++) {
            uint8_t *f = rp_fighter(g, k);
            if (f) memcpy(f + 0xA1C, (const uint8_t *)(e + 1) + k * 32, 32);
        }
        rp_cur++;
        if (rp_seek_kind && rp_seek_fast) rp_fx(g, 1);   /* a restarted fight's options are set by now */
    } else if (rp_out) {
        rp_record_flow(g);
    }
}

/* ---- browsing the field in replays and live watches (v10.6.16) -------------------------------------------
 * fight::FightUserCtrl (g+0x1b0, getter 0x1400c0300) is made in every fight, but its update 0x14015c320 does
 * nothing while +0x5958 == 0, and only FightActPhaseFirstHand switches it on (0x1400df147), for a User
 * thinker. A replay has two Net thinkers, so the spectator's cursor never moved: the camera never followed
 * it, the card detail panel stayed empty, the hand never rose. At the replay fight's flow start it is
 * switched on the way FirstHand does it (+0x5958 = 1, cursor_set 0x14015a1d0(+0x5908, slot 0, zone 9 = hand,
 * index 0)); the game clears it at the fight's end (0x1402d4d24). Requests reach the controller only from
 * FighterThinkUser, so with no request it stays in browse (select_act_update state 1) and no prompt opens.
 * Guards, only in a kind-8 fight (made by replays and live watches only):
 *   select_act_update 0x1401609b0 (detour): afterwards its next state (+0x114) and "after state 9" (+0x5964)
 *     may only be 0 / 1 browse / 2 zone list / 5 option menu (v10.6.58) / 9 return: no card menu, choice,
 *     check window, commit or reset;
 *   cost_ui_card_click 0x140162400 (mid hook at its start): returns 0 (it writes slot 0's selection data);
 *   commit 0x14015c4a0 (mid hook at its start): back to browse instead (the zone list jumps there);
 *   decide 0x140162150 (mid hook at its start): returns 0 (it can run selection code on slot 0's data);
 *   option menu allowed 0x140166060 (replaced): v10.6.16-57 no (the zone list popup has its own Concede menu
 *     that calls fighter_set_lost directly); v10.6.58 yes while the replay plays and no seek or restart runs,
 *     with Final Turn and Concede switched off where the menu opens (below); elsewhere exactly the game's code.
 * Early returns go through the game's `ret` at 0x1401660a0.
 * v10.6.58 (user: "spectate cannot look at originalDresses"):
 *   a rear-guard's own list (its originalDress, other cards in its circle) is offered by user_ctrl_zone_button
 *     0x14015e0e0 only when the bottom fighter's thinker IsUser (vf36, call at 0x14015e52f; the only IsUser test
 *     in the field UI): in kind 8 a mid hook at 0x14015e4f5 skips that test (resume 0x14015e53d, the code after
 *     it), so the list opens view-only like the drop or the soul. The key guide (0x140151c90) never tested it.
 *   option menu: FightOptionMenuUI items 0 Final Turn, 1 cut-ins, 2 VFX, 3 voice, 4 vibration, 5 confirmation
 *     window, 6 Concede; each item's byte is FightMgr +0x258 + item (on/off for 1-5, "can be chosen" for 0 and
 *     6: input 0x1401b7310 buzzes at 0 / ignores 6). option_menu_open 0x14016a7b0 (both the browse menu and the
 *     zone-list popup's menu) sets +0x258 / +0x25e; a mid hook just before it opens the menu (0x14016a86b) sets
 *     both to 0 in kind 8, so the menu can never return 1 (Final Turn) or 2 (Concede).
 * v10.6.17: the field cursor (+0x5908) has its own "on" byte (+0x5908 +0x10). While it is 0, cursor_update
 * 0x14015a2a0 ignores the keys and browse (0x14015f850, test at 0x14015f8fc) skips everything but the key
 * guide: v10.6.16 showed only the "Detail" prompt. The game sets it only when it opens a request for the
 * human (0x14015bc45; clears it at the fight's end 0x1402d4a1e and, in tutorials, at reset 0x14015bad3), so
 * it is set with +0x5958 and kept on each frame while the replay plays (rp_mode RP_PLAYING: from the flow start
 * to the fight-end hook; FightActPhaseFirstHand 0x1400e12cc sets it to "is a thinker User" = 0 right after
 * the start). Not g_game state: g_game is fight::FightMgr; the states 0 stage .. 3 flow .. 4 result
 * (0x1402d4770, +0x118 state / +0x11c next) belong to the fight::Fight task, another object (v10.6.17's first
 * build read g_game+0x11c, always 0: the cursor showed at the start, then went off for good). */
#define RV_CURSOR_ON (0x5908 + 0x10)
typedef uint8_t *(*RvGetFn)(void);
typedef void (*RvCursorSetFn)(void *cursor, uint16_t slot, uint16_t zone, int32_t index);
typedef uint8_t (*RvObjBoolFn)(uint8_t *obj);
typedef uint8_t (*RvPtrBoolFn)(void *p);
static RvGetFn rv_ctrl_get;
static RvCursorSetFn rv_cursor_set;
static RvObjBoolFn rv_sau_orig;
static RvPtrBoolFn rv_online_check;             /* 0x140158d00(g + 0x528) */
static int rv_hooked;
static int rv_menu_ok;                          /* v10.6.58: Final Turn / Concede switch-off hook in place */

static int rv_kind8(void) { uint8_t *g = game(); return g && *(int32_t *)(g + 0x6A0) == 8; }
static int rv_result_browse(void) { return rp_rh_browsing && rp_rh_browsing(); }   /* v10.6.79 resulthide.c */
static int rv_view_only(void) { return rv_kind8() || rv_result_browse(); }       /* the guards below apply */
static int rv_state_ok(int32_t s) { return s == 0 || s == 1 || s == 2 || s == 9 || (s == 5 && rv_menu_ok); }

static int ph_hide_now(void);                   /* v10.6.61 privhands.c (included by spectate.c) */
static void ph_refresh(void);
static void install_privhands(void);
static void self_test_privhands(void);
static volatile int ph_private;

static void rv_activate(uint8_t *g)
{
    uint8_t *c;
    if (!rv_hooked || !g || *(int32_t *)(g + 0x6A0) != 8) return;
    c = rv_ctrl_get();
    if (!c || c[0x5958]) return;
    c[0x5958] = 1;
    rv_cursor_set(c + 0x5908, 0, ph_hide_now() ? 1 : 9, 0);   /* v10.6.61: Private Hands -> start on the VC, not a row of sleeves */
    c[RV_CURSOR_ON] = 1;
}

static uint8_t rv_sau_hook(uint8_t *c)
{
    uint8_t r;
    __try {                                     /* v10.6.17: the cursor on while the fight runs (see RV_CURSOR_ON) */
        uint8_t *g = game();
        if (g && *(int32_t *)(g + 0x6A0) == 8 && rp_mode == RP_PLAYING) c[RV_CURSOR_ON] = 1;
        else if (rv_result_browse()) c[RV_CURSOR_ON] = 1;        /* v10.6.79: looking at the board with the results hidden */
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay browse: fault switching the cursor on"); }
    r = rv_sau_orig(c);
    __try {
        if (rv_view_only()) {
            if (!rv_state_ok(*(int32_t *)(c + 0x114)) || !rv_state_ok(*(int32_t *)(c + 0x110))) {
                *(int32_t *)(c + 0x114) = 1;
                c[0x11C] = 1;
                r = 0;                          /* no second round this frame: a state asked for every round cannot spin */
            }
            if (*(int32_t *)(c + 0x5964) != -1 && !rv_state_ok(*(int32_t *)(c + 0x5964))) *(int32_t *)(c + 0x5964) = -1;
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay browse: fault in the state guard"); }
    return r;
}

static void rv_click_cb(Regs *r)
{
    if (rv_view_only()) { r->rax = 0; r->resume = (uint64_t)RVA(0x1401660a0); }
}

/* 0x140162150 ui_decide(ui, slot, zone, request r9, sel [5], [6], u8 flag [7]): decide button / key, also from the
   zone list. v10.6.17: a view-only list (FightCardSelectUI +0x5cf4 == 2, set by 0x14019fe80 at 0x1401a0040: the
   zone lists a spectator opens, user_ctrl_zone_list takes that opener when request +0x3cc is 0) CLOSES
   through here with the flag set (card_select_ui_input 0x1401a7908, decide and back buttons): with it the game
   only plays the decide sound and returns 1 (0x140162267 -> 0x140162338), writing nothing, unless the request is
   kind 0xa (its block comes first). That call is let through; everything else returns 0 as before (v10.6.16
   blocked it too: a spectator's drop / soul / damage list could not be closed). */
static int rv_decide_closes(const Regs *r)
{
    const uint8_t *req = (const uint8_t *)r->r9;
    return *(const uint8_t *)(r->rsp + 0x38) != 0 && req && *(const int32_t *)(req + 4) != 0xA;
}

static void rv_decide_cb(Regs *r)
{
    int pass = 0;
    if (!rv_view_only()) return;
    __try { pass = rv_decide_closes(r); } __except (EXCEPTION_EXECUTE_HANDLER) { pass = 0; }
    if (!pass) { r->rax = 0; r->resume = (uint64_t)RVA(0x1401660a0); }
}

static void rv_commit_cb(Regs *r)
{
    uint8_t *c = (uint8_t *)r->rcx;
    if (!rv_view_only() || !c) return;
    *(int32_t *)(c + 0x114) = 1;
    c[0x11C] = 1;
    r->resume = (uint64_t)RVA(0x1401660a0);
}

static uint8_t rv_option_allowed(void)          /* replaces 0x140166060 */
{
    uint8_t *g = game();
    if (!g || rv_result_browse()) return 0;     /* v10.6.79: no menu (Final Turn / Concede) after the fight */
    if (*(int32_t *)(g + 0x6A0) == 8)           /* v10.6.58: the display toggles only (rv_menu_open_cb); not while a seek */
        return (uint8_t)(rv_menu_ok && rp_mode == RP_PLAYING && !rp_seek_kind && !rp_rewinding && !rp_fx_off &&   /* has the toggles off */
                         *(int32_t *)(g + 0x33E0) != 0);
    if (rv_online_check(g + 0x528)) return 0;
    return *(int32_t *)(g + 0x33E0) != 0;
}

/* v10.6.58: option_menu_open 0x14016a7b0, just before it opens the menu (0x14016a86b): in a replay / live watch
   Final Turn (+0x258) and Concede (+0x25e) can't be chosen; the toggles +0x259..+0x25d stay as they are */
static void rv_menu_open_cb(Regs *r)
{
    uint8_t *g = game();
    (void)r;
    if (g && (*(int32_t *)(g + 0x6A0) == 8 || rv_result_browse())) { g[0x258] = 0; g[0x25E] = 0; }
}

/* v10.6.58: user_ctrl_zone_button 0x14015e0e0, rear-guard case, before the bottom fighter's IsUser test
   (0x14015e4f5): in a replay / live watch go on as if it said yes (0x14015e53d), so a unit's originalDress list opens */
static void rv_rc_list_cb(Regs *r)
{
    if (rv_view_only()) r->resume = (uint64_t)RVA(0x14015e53d);
}

static void install_rv(void)
{
    static const uint8_t sau[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x40, 0x48, 0x8B, 0xD9, 0x48, 0x81, 0xC1, 0x90, 0x59, 0x00, 0x00};
    static const uint8_t click[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x20};
    static const uint8_t commit[] = {0x48, 0x89, 0x5C, 0x24, 0x20, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56};
    static const uint8_t opt[] = {0x48, 0x83, 0xEC, 0x28, 0x48, 0x8B, 0x15, 0x85, 0x73, 0xA9, 0x00, 0x33, 0xC9, 0x48, 0x85, 0xD2};
    static const uint8_t decide[] = {0x40, 0x56, 0x48, 0x83, 0xEC, 0x20, 0x41, 0x0F, 0xB7, 0xC0, 0x49, 0x8B, 0xF1, 0x4C, 0x8B, 0x44, 0x24, 0x58};
    int ok;
    rv_ctrl_get = (RvGetFn)RVA(0x1400c0300);
    rv_cursor_set = (RvCursorSetFn)RVA(0x14015a1d0);
    rv_online_check = (RvPtrBoolFn)RVA(0x140158d00);
    if (RVA(0x1401660a0)[0] != 0xC3 || memcmp(RVA(0x1401609b0), sau, sizeof sau) || memcmp(RVA(0x140162400), click, sizeof click) ||
        memcmp(RVA(0x14015c4a0), commit, sizeof commit) || memcmp(RVA(0x140166060), opt, sizeof opt) ||
        memcmp(RVA(0x140162150), decide, sizeof decide)) {
        elog("replay browse: unexpected bytes: NOT installed (replays stay view-only)");
        return;
    }
    rv_sau_orig = (RvObjBoolFn)hook("replay browse states", RVA(0x1401609b0), sau, sizeof sau, (void *)rv_sau_hook);
    ok = rv_sau_orig != NULL;
    ok = ok && mid_hook("replay browse card click", RVA(0x140162400), click, sizeof click, rv_click_cb);
    ok = ok && mid_hook("replay browse commit", RVA(0x14015c4a0), commit, sizeof commit, rv_commit_cb);
    ok = ok && mid_hook("replay browse decide", RVA(0x140162150), decide, sizeof decide, rv_decide_cb);
    ok = ok && hook("replay browse option menu", RVA(0x140166060), opt, sizeof opt, (void *)rv_option_allowed) != NULL;
    rv_hooked = ok;
    if (!ok) { elog("replay browse: a guard did not install: browsing stays off"); return; }
    {   /* v10.6.58: rear-guard lists (originalDress) and the option menu's display toggles */
        static const uint8_t rc[] = {0x49, 0x8B, 0x85, 0x40, 0x01, 0x00, 0x00,       /* mov rax, [r13+0x140]           */
                                     0x48, 0x0F, 0xBF, 0x88, 0x40, 0x04, 0x00, 0x00}; /* movsx rcx, word [rax+0x440]    */
        static const uint8_t is_user[] = {0xFF, 0x90, 0x20, 0x01, 0x00, 0x00, 0x84, 0xC0};      /* call [rax+0x120]; test al,al */
        static const uint8_t after[] = {0x49, 0x8D, 0x8D, 0x08, 0x59, 0x00, 0x00, 0xE8};        /* lea rcx, [r13+0x5908]; call  */
        static const uint8_t mo[] = {0x48, 0x8B, 0x07, 0x48, 0x8B, 0xCF, 0xFF, 0x90, 0x30, 0x01, 0x00, 0x00,   /* vf38 open      */
                                     0x48, 0x8B, 0x5C, 0x24, 0x30};                                          /* mov rbx,[rsp+0x30] */
        static const uint8_t mo_ft[] = {0xC6, 0x82, 0x58, 0x02, 0x00, 0x00, 0x00};              /* mov byte [rdx+0x258], 0 */
        static const uint8_t mo_cc[] = {0xC6, 0x82, 0x5E, 0x02, 0x00, 0x00, 0x01};              /* mov byte [rdx+0x25e], 1 */
        if (memcmp(RVA(0x14015e52f), is_user, sizeof is_user) || memcmp(RVA(0x14015e53d), after, sizeof after) ||
            !mid_hook("replay browse rear-guard list", RVA(0x14015e4f5), rc, sizeof rc, rv_rc_list_cb))
            elog("replay browse: rear-guard lists (originalDress) stay closed in replays");
        if (memcmp(RVA(0x14016a7d4), mo_ft, sizeof mo_ft) || memcmp(RVA(0x14016a7e2), mo_cc, sizeof mo_cc) ||
            !mid_hook("replay browse option menu open", RVA(0x14016a86b), mo, sizeof mo, rv_menu_open_cb))
            elog("replay browse: no option menu in replays");
        else rv_menu_ok = 1;
    }
}

static void rp_flow_hook(uint8_t *g)
{
    GUARDED("replay flow start", rp_flow(g));
    GUARDED("selfplay flow start", sf_flow(g));
    GUARDED("study flow start", st_flow(g));    /* v10.6.130 */
    rp_flow_orig(g);
    if (rp_mode == RP_PLAYING) GUARDED("replay browse", rv_activate(g));
    if (ap_fighting()) GUARDED("autoplay effects off", rp_fx(g, 1));   /* v10.6.113: turbo without cut-ins / voice */
}

static void rp_deliver_hook(uint8_t *think)
{
    if (rp_out) {
        GUARDED("replay record", rp_record_decision(think));
        if (rp_out) GUARDED("fight log decision", fl_decision(think));   /* v10.6.93: the state it was made in */
    }
    GUARDED("selfplay decision", sf_decision(think));
    GUARDED("cpu share decision", cs_decision(think));         /* v10.6.310: counts, and who went first */
    ap_decided();                               /* v10.6.113 autoplay.c */
    fw_deliver(think);                          /* v10.6.40 freeze recorder (freezewatch.c) */
    InterlockedIncrement(&rp_in_deliver);
    rp_deliver_orig(think);
    InterlockedDecrement(&rp_in_deliver);
}

/* full replacement of 0x140136720 */
static void rp_set_lost(uint8_t *fighter)
{
    uint64_t va = (uint64_t)((uint8_t *)_ReturnAddress() - g_base) + 0x140000000ull;
    fighter[0x99E0] = 1;
    if (rp_out && !rp_in_deliver) GUARDED("replay loss", rp_record_loss(fighter, va));
}

static void rp_apply_loss(uint8_t *g, const RpLoss *l)
{
    uint8_t *f = l->slot < 2 ? rp_fighter(g, l->slot) : NULL;
    if (f) f[0x99E0] = 1;
    if (g && rp.has_end) *(uint16_t *)(g + 0x33CE) = rp.end.reason;
    elog("replay: slot %d loses as recorded (outside a decision)", (int)(int16_t)l->slot);
}

/* every recorded decision is out and the fight still asks for one: it ended outside the rules (a
   disconnect, which a replay has no hub for) or differs; finish it as recorded */
static void rp_apply_end(uint8_t *g)
{
    int k, any = rp.end.lost[0] || rp.end.lost[1];
    if (rp_end_applied) return;
    rp_end_applied = 1;
    for (k = 0; k < 2; k++) {
        uint8_t *f = rp_fighter(g, k);
        if (f && (any ? rp.end.lost[k] : (rp.end.outcome == 0 || rp.end.outcome == k + 1))) f[0x99E0] = 1;
    }
    if (g) *(uint16_t *)(g + 0x33CE) = rp.end.reason;
    elog("replay: end applied as recorded (outcome %d, reason %u)", rp.end.outcome, rp.end.reason);
}

/* v10.6.363 (2026-12-13: many replays stuck at the last 2 decisions): a decision recorded with request kind 0
   answers no request. Seen only at a fight's end (1,165 of them in the Replays / CpuFights / Study folders):
   - command 0x1f = Concede chosen while the game asked that player nothing: the game puts the command in the
     player's thinker and delivers it, twice; think_deliver 0x14014a8c0 itself makes that fighter lose (set_lost call
     0x14014a9b4, reason 14), inside the deliver, so no LOSS was written (rp_set_lost skips losses in a deliver);
   - command 0x20 (one entry: 1 seat 0 lost, 2 seat 1, 0 both) = an online fight's disconnect ending; END follows.
   A replay hands a decision only to an open request of the same kind (rp_feed) and the game never opens kind 0, so
   playback waited for ever (the other seat was being asked), stopped "out of sync (asked N, recorded 0)", or played
   on to a damage loss 2 decisions short. Now a kind-0 decision is taken where it stands, request or not: 0x1f = that
   seat loses as recorded (what think_deliver does), anything else is passed over; when END comes next it is applied
   at once (the recorded fight ended there). 1 = event rp_cur was one (it is taken). */
#define RP_CMD_CONCEDE 0x1F
static int rp_kind0(uint8_t *g)
{
    const RpEvHead *e;
    const RpDecision *d;
    if (rp_cur >= rp.n) return 0;
    e = rp_ev(&rp, rp_cur);
    d = (const RpDecision *)(e + 1);
    if (e->type != RP_EV_DECISION || e->size < RP_DEC_FIXED || d->req_kind != 0) return 0;
    if (d->gv_len > 4 && RP_DEC_FIXED + (unsigned)d->gv_len <= e->size && d->gv[4] == RP_CMD_CONCEDE && d->slot < 2) {
        uint8_t *f = rp_fighter(g, d->slot);
        if (f && !f[0x99E0]) elog("replay: seat %u concedes as recorded (decision %d, asked nothing)", (unsigned)d->slot, rp_done + 1);
        if (f) f[0x99E0] = 1;
        if (g) *(uint16_t *)(g + 0x33CE) = rp.has_end ? rp.end.reason : 14;
    } else {
        elog("replay: decision %d (request kind 0, command %#x) answers no request: passed over",
             rp_done + 1, d->gv_len > 4 ? (unsigned)d->gv[4] : 0u);
    }
    rp_cur++;
    rp_done++;
    if (rp_cur < rp.n && rp_ev(&rp, rp_cur)->type == RP_EV_END) {
        if (rp_seek_kind == 3) rp_seek_end(g);
        if (!rp_eof) { rp_eof = 1; rp_set_status("End of the recording."); }
        rp_apply_end(g);
    }
    return 1;
}

/* every frame of the fight (from the CPU FIGHT menu's update, which runs while it waits): STOP and losses
   that came from outside a decision (resign, sync timeout) need no open request */
static void rp_tick(uint8_t *g)
{
    const RpEvHead *e;
    if (rp_stop) {
        rp_end_fight(g, rp_bad_setup ? "This replay does not match the cards in your game: stopped." : "Replay stopped.");
        return;
    }
    if (rp_cur >= rp.n || rp_paused) return;    /* paused: a recorded loss waits too (the fight still runs) */
    if (rp_kind0(g)) return;                    /* v10.6.363: a concede made while nothing was asked */
    e = rp_ev(&rp, rp_cur);
    if (e->type == RP_EV_LOSS && e->size >= sizeof(RpLoss)) {
        rp_apply_loss(g, (const RpLoss *)(e + 1));
        rp_cur++;
    }
}

/* a recorded command is safe for the game's deserializer 0x140149ff0, which checks no capacities:
   "GV", at most 128 entries inside the record, D (cap 3) <= 3, A/B {sub-list <= 3, side 0/1/0xFF, card index
   < that fighter's cards}, E {side 0/1}, and the request kind the Net thinker will compare */
/* v10.6.145: a recording made with Krysrain Cadenza DZ-BT11/016 before v10.6.145 holds FOUR option picks (D) where
   the game's command has room for three (its "perform all"; user report 2026-11-17, 20261117-000842_Story.vgr was
   called damaged at that decision). rp_gv_ok lets D = RP_D_OLD through and rp_feed hands over the first three: that
   ability performs all four options whatever was picked (condition kind 115), so the fight goes on as recorded. */
#define RP_D_CAP   3
#define RP_D_OLD   4

/* drops option picks past RP_D_CAP from a command already checked by rp_gv_ok (B entries move up); count dropped */
static int rp_gv_trim_d(uint8_t *gv)
{
    unsigned nA = gv[5], nE = gv[6], nD = gv[7], nB = gv[8], drop;
    uint8_t *d;
    if (nD <= RP_D_CAP) return 0;
    drop = nD - RP_D_CAP;
    d = gv + 0xC + 4 * (nA + nE + RP_D_CAP);
    memmove(d, d + 4 * drop, 4 * nB);
    memset(d + 4 * nB, 0, 4 * drop);
    gv[7] = RP_D_CAP;
    return (int)drop;
}

static int rp_gv_ok(uint8_t *g, const uint8_t *gv, unsigned len, int32_t req_kind)
{
    unsigned nA, nE, nD, nB, n, i;
    const uint8_t *q = gv + 0xC;
    if (len < 0xC || len > RP_GV || gv[0] != 'G' || gv[1] != 'V') return 0;
    nA = gv[5]; nE = gv[6]; nD = gv[7]; nB = gv[8];
    n = nA + nE + nD + nB;
    if (n > 128 || 0xC + 4 * n > len || nD > RP_D_OLD || gv[0xA] != (uint8_t)req_kind) return 0;
    for (i = 0; i < n; i++, q += 4) {
        if (i < nA || i >= nA + nE + nD) {               /* A and B */
            uint8_t *f;
            if (q[0] > 3) return 0;
            if (q[1] == 0xFF) continue;
            if (q[1] > 1 || !g) return 0;
            f = (uint8_t *)rp_fighter_of(*(void **)(g + 0x690 + q[1] * 8));
            if (!f || q[2] >= *(int32_t *)(f + 0x454)) return 0;
        } else if (i < nA + nE && q[0] > 1) {            /* E */
            return 0;
        }
    }
    return 1;
}

/* v10.6.108: event i was handed out ahead (rp_ahead); `take` forgets it (rp_cur has reached it) */
static int rp_ooo_has(int i, int take)
{
    int k;
    for (k = 0; k < rp_ooo_n; k++)
        if (rp_ooo[k] == i) {
            if (take) rp_ooo[k] = rp_ooo[--rp_ooo_n];
            return 1;
        }
    return 0;
}

/* v10.6.108: a mirrored replay plays the recorded order of a game that had the seats the other way round. Where the
   game asks the seats one after the other in seat order, that order is now reversed: the recorded next decision
   belongs to the seat that is not being asked, and the fight would wait for it forever. When the other seat has
   not polled for RP_AHEAD_POLLS polls (no open request) and this seat's next recorded decision comes after nothing
   but the other seat's decisions and is for this very request kind, it is handed out ahead; the skipped ones stay
   where they are. -1 = wait as usual. */
static int rp_ahead(uint8_t *think, uint16_t slot)
{
    int j, lim;
    if (!rp.mirrored || slot > 1 || rp_ooo_n >= (int)(sizeof rp_ooo / sizeof rp_ooo[0])) return -1;
    if (rp_poll_n - rp_poll_last[slot ^ 1] <= RP_AHEAD_POLLS) return -1;   /* the other seat is being asked */
    lim = rp_cur + 64 < rp.n ? rp_cur + 64 : rp.n;
    for (j = rp_cur + 1; j < lim; j++) {
        const RpEvHead *e = rp_ev(&rp, j);
        const RpDecision *d = (const RpDecision *)(e + 1);
        if (rp_ooo_has(j, 0)) continue;
        if (e->type != RP_EV_DECISION || e->size < RP_DEC_FIXED) return -1;   /* never past a loss or the end */
        if (d->slot == (slot ^ 1)) continue;
        return d->slot == slot && d->req_kind == *(int32_t *)(think + 0x278) ? j : -1;
    }
    return -1;
}

/* the next decision for a Net thinker (playback); 1 = think+0x128 holds it */
static uint8_t rp_feed(uint8_t *think)
{
    uint8_t *g = game(), *f;
    uint16_t slot = *(uint16_t *)(think + 0x280);
    const RpEvHead *e = NULL;
    const RpDecision *d;
    uint8_t gv[RP_GV];
    int ahead = -1;
    if (slot < 2) rp_poll_last[slot] = ++rp_poll_n;   /* v10.6.108: which seats are being asked (rp_ahead) */
    if (rp_stop) { rp_end_fight(g, rp_bad_setup ? "This replay does not match the cards in your game: stopped." : "Replay stopped."); return 0; }
    if (rp_paused) return 0;                    /* a seek that ended this frame: the rest of the frame waits */
    while (rp_cur < rp.n) {
        if (rp_ooo_n && rp_ooo_has(rp_cur, 1)) { rp_cur++; continue; }   /* v10.6.108: handed out ahead */
        if (rp_kind0(g)) return 0;              /* v10.6.363: answers no request (a concede): taken, not handed out */
        e = rp_ev(&rp, rp_cur);
        if (e->type == RP_EV_DECISION && e->size >= RP_DEC_FIXED) break;
        if (e->type == RP_EV_LOSS && e->size >= sizeof(RpLoss)) {
            rp_apply_loss(g, (const RpLoss *)(e + 1));
            rp_cur++;
            return 0;
        }
        if (e->type == RP_EV_END) {
            if (rp_seek_kind == 3) rp_seek_end(g);
            if (!rp_eof) { rp_eof = 1; rp_set_status("End of the recording."); }
            rp_apply_end(g);
            return 0;
        }
        rp_cur++;                               /* FLOW handled at flow start; unknown types skipped */
    }
    if (rp_cur >= rp.n) {
        if (rp_seek_kind) rp_seek_end(g);
        if (rp_live) return 0;                  /* the fighters have not decided yet */
        if (!rp_eof) { rp_eof = 1; rp_set_status("The recording stops here (the game was closed during that fight): press STOP."); }
        return 0;
    }
    if (rp_seek_kind && rp_seek_reached(g)) {  /* the decision asked for now is where the seek stops */
        rp_seek_end(g);
        if (rp_paused) return 0;
    }
    d = (const RpDecision *)(e + 1);
    if (d->slot != slot) {                      /* the other fighter decides first */
        if ((ahead = rp_ahead(think, slot)) < 0) return 0;
        e = rp_ev(&rp, ahead);                  /* v10.6.108: unless it is not being asked (mirrored replay) */
        d = (const RpDecision *)(e + 1);
    }
    if (d->req_kind != *(int32_t *)(think + 0x278)) {
        if (!rp_stuck) {
            char msg[160];
            _snprintf_s(msg, sizeof msg, _TRUNCATE, "Replay out of sync at decision %d (asked %d, recorded %d): press STOP.",
                      rp_done + 1, *(int32_t *)(think + 0x278), d->req_kind);
            rp_stuck = 1;
            rp_set_status(msg);
        }
        return 0;
    }
    if (!rp_gv_ok(g, d->gv, RP_DEC_FIXED + (unsigned)d->gv_len <= e->size ? d->gv_len : 0, d->req_kind)) {
        if (!rp_stuck) {
            char msg[160];
            _snprintf_s(msg, sizeof msg, _TRUNCATE, "Replay file damaged at decision %d: press STOP.", rp_done + 1);
            rp_stuck = 1;
            rp_set_status(msg);
        }
        return 0;
    }
    f = rp_think_fighter(think);
    /* v10.6.108: the turn player is a side (unchanged by the mirror); should it be a seat after all, the mirror's
       value is the other one */
    if (rp_check(g, f) != d->check && !(rp.mirrored && rp_check_x(g, f, 1) == d->check) && !rp_mismatch && !rp_loose) {
        char msg[160];
        rp_mismatch = 1;
        _snprintf_s(msg, sizeof msg, _TRUNCATE, "Warning: the fight differs from the recording at decision %d.", rp_done + 1);
        rp_set_status(msg);
    }
    /* v10.6.132: a study run on other card data (rp_loose) checked only the deck cards; an answer that names another
       card (tokens, crests: uid 64+; 54-63 = energy, the same everywhere) may mean a different card here (2026-11-16 one hung the
       game in an act loop): the study run stops that replay instead of handing the answer over */
    if (rp_loose && st_refuse_answer(d)) return 0;
    memset(gv, 0, sizeof gv);
    memcpy(gv, d->gv, d->gv_len);
    if (rp_gv_trim_d(gv))                       /* v10.6.145: an old Krysrain Cadenza "all" answer (4 picks) */
        elog("replay: decision %d holds %u option picks, the game keeps %d: the rest left out (Krysrain Cadenza before v10.6.145)",
             rp_done + 1, (unsigned)d->gv[7], RP_D_CAP);
    rp_gv_read(think + 0x128, gv);
    *(int32_t *)(think + 0x134) = *(int32_t *)(think + 0x278);   /* Net state 1 compares the full value */
    if (f) memcpy(f + 0xA1C, d->rng, sizeof d->rng);
    if (g && TURN_NO(g) >= 0 && TURN_NO(g) < RP_MAX_TURNS && rp_turn_first[TURN_NO(g)] < 0) rp_turn_first[TURN_NO(g)] = rp_done;
    if (st_on()) GUARDED("study decision", st_decision(g, think, d));   /* v10.6.130: the board this answer was given on */
    if (ahead >= 0) {
        rp_ooo[rp_ooo_n++] = ahead;
        elog("replay: mirrored view: seat %u's decision (event %d) handed out before seat %u's", slot, ahead, slot ^ 1);
    } else {
        rp_cur++;
        while (rp_ooo_n && rp_cur < rp.n && rp_ooo_has(rp_cur, 1)) rp_cur++;   /* v10.6.108: so a loss after it shows */
    }
    rp_done++;
    return 1;
}

/* full replacement of 0x14014a880 (FighterThinkNet::Process state 0 polls it while a request is open) */
static uint8_t rp_net_poll(uint8_t *think)
{
    uint8_t r = 0;
    if (rp_mode == RP_OFF) {                    /* the game's own code */
        void **impl = *(void ***)(think + 0x2C0);
        void *t = think, *c = think + 0x128;
        if (!impl) return 1;
        return ((RpCallFn)(*(void ***)impl)[2])(impl, &t, &c);
    }
    if (rp_mode != RP_PLAYING) return 0;        /* a replay fight ending for a restart: nobody decides */
    GUARDED("replay feed", r = rp_feed(think));
    return r;
}

/* v10.6.94: the game's trigger handicap 0x140136050 (fighter) -> bool. An AI player's trigger checks are rigged at
   Difficulty 0, or on an AI script number that ends in 3 (the EASY decks): when the card about to be checked is a
   trigger, 0x14014a2c0 asks the thinker request 30 and the answer (command 0x21 + a card) swaps it away. The test
   reads the fighter's thinker type (+0x10C == 1 AI; +0x110 = the script number), and both fighters of a replay are
   Net: request 30 was never made, the trigger was checked, and the recorded answer stayed next in the file, so
   nothing after it was ever handed out (EASY replays hung at the CPU's first swapped check). In a replay the answer
   comes from the recording: that slot was an AI, at recorded Difficulty 0 or on such a script. */
typedef uint8_t (*RpHandicapFn)(uint8_t *);
static RpHandicapFn rp_handicap_orig;

static uint8_t rp_handicap_hook(uint8_t *f)
{
    uint8_t *g = game();
    if (rp_mode != RP_OFF && g && f && *(int32_t *)(g + 0x6A0) == 8) {
        int slot = f == rp_fighter(g, 0) ? 0 : f == rp_fighter(g, 1) ? 1 : -1;
        const uint8_t *fl;
        if (slot < 0) return 0;
        fl = rp.h.flat[slot];                   /* v10.6.108: by seat (a mirrored replay has the CPU's record, side 1, on seat 0) */
        if (rp.h.online || *(const int32_t *)(fl + 4) != 1) return 0;          /* not an AI when it was recorded */
        return rp.h.option9 == 0 || *(const int32_t *)(fl + 8) % 10 == 3;
    }
    return rp_handicap_orig(f);
}

/* v10.6.99: 0x14014a2c0 (think, card, mode 1/2/3) -> bool = "ask request 30 before this trigger check" (callers:
   trigger_check_update, first_hand_update, 0x140331a70, 0x14033d2e0). Offline it tests the fight kind first: in kind 4
   (story chapter 0 scenarios 0x1f / 0x2e) the story picks the checked card for BOTH players, so the request is asked
   whenever there is a card without flag bit 6 (card +0x5C, 0x1401189d0), and the answer (0x1401425d0) is an ordinary
   command naming a deck card, which the recording holds. A replay runs as kind 8 and took the other path (the EASY
   handicap above), so the recorded answers were never asked for: in a replay of a kind-4 recording the kind-4 test
   runs instead. Online (fight_is_online) the game says no in every kind; a replay never has a hub. */
typedef uint8_t (*RpRigAskFn)(uint8_t *think, uint8_t *card, int32_t mode);
static RpRigAskFn rp_rig_ask_orig;

static uint8_t rp_rig_ask_hook(uint8_t *think, uint8_t *card, int32_t mode)
{
    uint8_t *g = game();
    if (rp_mode != RP_OFF && rp.h.kind == 4 && !rp.h.online && g && *(int32_t *)(g + 0x6A0) == 8)
        return (uint8_t)(card && !((*(uint32_t *)(card + 0x5C) >> 6) & 1));
    return rp_rig_ask_orig(think, card, mode);
}

static void rp_fight_end_cb(Regs *r)
{
    __try {
        uint8_t *g = game();
        if (rp_out) rp_record_end(g, (int32_t)r->rsi);
        if (rp_ext_end) rp_ext_end(g, (int32_t)r->rsi);
        cs_fight_end(g, (int32_t)r->rsi);       /* v10.6.310 (cpushare.c): the result row, after the recording is closed */
        ap_fight_end(g, (int32_t)r->rsi);       /* v10.6.113 autoplay.c: the results line */
        sf_fight_end(g, (int32_t)r->rsi);       /* v10.6.88: after the recording is closed (its file name goes in the line) */
        st_fight_end(g, (int32_t)r->rsi);       /* v10.6.130: the study run's next replay */
        ff_fight_end();                         /* v10.6.90 (fastfwd.c): what the turbo frames cut, one line */
        if (rp_mode == RP_PLAYING || rp_mode == RP_LAUNCHING) {
            if (rp_seek_kind) { rp_seek_kind = 0; rp_rewinding = 0; }
            rp_fx(g, 0);                        /* v10.6.90: also after a replay that ended at speed MAX */
            rp_paused = 0;
            rp_mode = RP_DONE;
            elog("replay: fight over after %d of %d decisions", rp_done, rp.decisions);
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay: fault at fight end"); }
}

/* ---- controls: carried out in the game loop (every frame, also while paused) ------------------------- */

static void rp_turn_text(char *out, size_t len, const char *what, int turn)
{
    _snprintf_s(out, len, _TRUNCATE, "%s turn %d...", what, turn);
}

static void rp_do_cmd(void)
{
    LONG c = InterlockedExchange(&rp_cmd, RP_CMD_NONE);
    uint8_t *g = game();
    char msg[64];
    if (c == RP_CMD_NONE) return;
    if (c == RP_CMD_SPEED) {                    /* v10.6.90: 1x 2x 4x 8x, then MAX for a recording (not a live watch) */
        int max0 = rp_speed == RP_SPEED_MAX;
        rp_speed = rp_speed < 8 ? rp_speed * 2 : rp_speed == 8 && !rp_live && rp_turbo_budget ? RP_SPEED_MAX : 1;
        if (max0 && !rp_seek_kind && !rp_rewinding) rp_fx(g, 0);   /* leaving MAX: the options come back (a seek keeps them off) */
        return;
    }
    if (rp_mode != RP_PLAYING || !g) return;
    switch (c) {
    case RP_CMD_STOP:
        rp_seek_kind = 0; rp_rewinding = 0; rp_fx(g, 0);
        rp_paused = 0;
        rp_stop = 1;
        rp_set_status("Stopping...");
        break;
    case RP_CMD_PAUSE:
        if (rp_seek_kind) break;
        rp_paused = !rp_paused;
        if (!rp_stuck && !rp_mismatch) rp_set_status(rp_paused ? "Paused. Arrow keys / mouse: look at the cards." : "");
        break;
    case RP_CMD_STEP:                           /* play to the next decision, then pause */
        if (!rp_seek_kind) { rp_seek_start(g, 1, rp_done + 1, 0, 0); if (!rp_stuck && !rp_mismatch) rp_set_status(""); }
        break;
    case RP_CMD_FWD: {                          /* fast to the next turn's first decision */
        int t = TURN_NO(g) + 1;
        if (rp_seek_kind) break;
        rp_seek_start(g, 2, t, 1, !rp_paused);
        rp_rewinding = 1;
        rp_turn_text(msg, sizeof msg, "Forward to", t);
        rp_set_status(msg);
        break;
    }
    case RP_CMD_BACK: {                         /* again from the start, fast to this turn's (or the last turn's) start */
        int t = TURN_NO(g), dtarget = -1, tt;
        if (rp_seek_kind) break;
        if (t >= 0 && t < RP_MAX_TURNS) dtarget = rp_turn_first[t];
        if (dtarget < 0 || rp_done - dtarget <= 1) {          /* just started this turn: the one before */
            dtarget = 0;
            for (tt = (t < RP_MAX_TURNS ? t : RP_MAX_TURNS) - 1; tt >= 0; tt--)
                if (rp_turn_first[tt] >= 0) { dtarget = rp_turn_first[tt]; t = tt; break; }
        }
        rp_turn_text(msg, sizeof msg, "Back to", t < 0 ? 0 : t);
        rp_restart(g, 1, dtarget, 1, !rp_paused, msg);
        break;
    }
    case RP_CMD_RESTART:
        rp_restart(g, 0, 0, 0, 1, "Restarting...");
        break;
    case RP_CMD_VIEW:                           /* the same fight from the other fighter's side */
        if (rp_seek_kind || rp_rewinding) break;
        if (rp_live) {                          /* live: the other fighter's stream */
            if (rp_sp_switch) rp_sp_switch(g);
            break;
        }
        if (rp.h.handicap && !rp_deck_top) {    /* v10.6.108: recorded: the seats swapped (rp_mirror_swap) */
            rp_set_status("This replay cannot switch view (CPU handicap setup not found in this game version).");
            break;
        }
        rp_restart(g, rp_done ? 1 : 0, rp_done, 1, !rp_paused, "Switching view...");
        if (rp_mode == RP_RESTARTING) rp_view_pending = 1;
        break;
    }
}

/* mid hook 0x1403c86b2 in the game loop: rdi = app, app+0x158 = logic steps this frame (already clamped) */
static uint8_t *volatile rp_loop_app;           /* the game loop's app: +0x15c = index of the logic step running */
static volatile int rp_loop_k = 1;              /* this frame's step multiplier (spectate.c keeps the room at 1x) */
static volatile uint32_t rp_steps_done;         /* v10.6.48: logic steps run (rp_step_cb), for onlinefps.c's throttle */
static int rp_step_hooked;                      /* rp_step_cb is installed */
/* a fast seek inside the running replay fight (RP_PLAYING = from the flow start to the fight-end hook; not while
   an old fight ends or a new one loads: those keep 16x, in case something there counts frames as time) */
/* v10.6.90: speed MAX: a recorded replay that is playing (not paused, not at its end, no seek of its own) */
static int rp_max_on(void)
{
    return rp_mode == RP_PLAYING && rp_speed == RP_SPEED_MAX && !rp_paused && !rp_live && !rp_eof && !rp_stop &&
           !rp_seek_kind && !rp_rewinding;
}

static int rp_turbo_ok(void)
{
    uint8_t *g;
    if (ap_fighting()) { g = game(); return g && *(int32_t *)(g + 0x6A0) == 8; }   /* v10.6.113 autoplay: always turbo */
    if (sf_turbo_ok()) return 1;                /* v10.6.88: a self-play fight at speed = fast */
    if (rp_mode != RP_PLAYING) return 0;
    if (!(rp_seek_kind && rp_seek_fast) && !rp_max_on()) return 0;
    g = game();
    return g && *(int32_t *)(g + 0x6A0) == 8;
}

/* v10.6.22 online at 60 ticks. The game's logic runs updateTargetFps ticks a second (app+0x16c; the package sets
   120) and its network code counts ticks: the room's owner table broadcast every 60, the table handshake
   (RoomTblNegotiator 0x140205580) resends every 60, gives up after 3 x 60 / 180, other 90 / 300-tick timeouts,
   the hub's resend timers. At 120 all of them ran out in half the time and players were bounced off a table
   right after sitting down. While this game is online (the room's network client *(0x140bfd240) exists, or the
   fight is online-connected 0x14016fe90) the update rate is held at 60 and put back afterwards; the draw rate
   (120) is untouched (it repeats frames). Offline stays as set.
   v10.6.48: an online fight itself runs at the chosen rate, at most 90 (onlinefps.c of_online_rate), while
   onlinefps.c keeps the network tasks at 60 updates a second (of_active) and FightActSync's limit at 90 s (v10.6.139; 40 s before). */
static float rp_fps_saved;                      /* the configured update rate while it is held at 60; 0 = not held */
static int rp_is_online(void)
{
    uint8_t *g = game();
    if (*(uint8_t *const *)RVA(0x140bfd240)) return 1;
    return g && rp_online && rp_online(g);
}

/* v10.6.324: a replay of an online fight is set up (or plays): both games made every crest / token with its base id */
static int rp_replay_of_online(void)
{
    return rp_mode != RP_OFF && rp.h.online;
}

/* egalt.c: crest / token cards are made with their base ids, not the deck's art picks (online fights; replays of them) */
static int rp_eg_base_ids(void)
{
    return rp_replay_of_online() || rp_is_online();
}

static void rp_online_ticks(uint8_t *app)
{
    float *fps = (float *)(app + 0x16C);
    if (g_logic_want != 0.0f) {                 /* v10.6.45: the Refresh Rate option asked for a logic rate (fpsoption.c) */
        float want;
        if (g_logic_cfg == 0.0f) g_logic_cfg = rp_fps_saved != 0.0f ? rp_fps_saved : *fps;   /* scene_setting's */
        want = g_logic_want > 0.0f ? g_logic_want : g_logic_cfg;
        if (rp_fps_saved != 0.0f) rp_fps_saved = want;   /* online: held at 60, this rate afterwards */
        else if (*fps != want) {
            *fps = want;
            elog("refresh option: the game's logic runs at %.0f ticks", want);
        }
        g_logic_want = 0.0f;
    }
    if (rp_is_online()) {
        float cfg = rp_fps_saved != 0.0f ? rp_fps_saved : *fps;
        if (cfg > 61.0f || rp_fps_saved != 0.0f) {
            float want = of_online_rate(cfg);   /* v10.6.48: up to 90 in an online fight, else 60 */
            if (rp_fps_saved == 0.0f) rp_fps_saved = cfg;
            if (*fps != want) {
                *fps = want;
                elog("replay: online: the game's logic runs at %.0f ticks (it is set to %.0f)%s", want, cfg,
                     want > 61.0f ? ": online fight, the network tasks stay at 60 a second" : "");
            }
        }
        of_active = *fps > 61.0f;
    } else {
        if (rp_fps_saved != 0.0f) {
            *fps = rp_fps_saved;
            elog("replay: offline again: logic back at %.0f ticks", rp_fps_saved);
            rp_fps_saved = 0.0f;
        }
        of_active = 0;
    }
    of_sync_limit(*fps);
}

static int t_rp_not_lost(void) { return 0; }

static void dr_frame(void);                     /* v10.6.271 discordrp.c: Discord Rich Presence, once a second */
static void nt_frame(void);                     /* v10.6.311 nettime.c: an online fight's frame times and sync waits */
static void ft_frame(void);                     /* v10.6.312 ftmusic.c: CHANGE ACCESSORIES song preview starts / ends */
static void lw_frame(void);                     /* v10.6.348 livewatch.c: live Ranked fights listed / streamed / watched */

static void rp_loop_cb(Regs *r)
{
    int32_t *steps;
    bl_frame_watchdog();   /* +vt94: their v10.6.163 battlelog.c (the pad's input lock never outlives the panel) */
    GUARDED("pad", pn_frame());                 /* +vt94: his v10.6.244 padnav.c: the engine's panels read the pad (once a frame) */
    GUARDED("discord", dr_frame());             /* v10.6.271 discordrp.c: reads the screens, never changes them */
    GUARDED("final turn music", ft_frame());    /* v10.6.312 ftmusic.c: the preview song while the cursor rests on one */
    GUARDED("live watch", lw_frame());          /* v10.6.348 livewatch.c: Ranked fights' listing lobby + stream, live watches */
    int k = 1;
    rp_loop_app = (uint8_t *)r->rdi;
    ff_loop_begin((uint8_t *)r->rdi);           /* v10.6.306 (fastfwd.c): a turbo frame's "do not wait" flag is taken back */
    fw_frame((uint8_t *)r->rdi);                /* v10.6.40 freeze recorder: a frame went by (freezewatch.c) */
    GUARDED("stuck slides", sm_frame());        /* +vt94: their v10.6.189 stuckmotion.c */
    GUARDED("online ticks", rp_online_ticks((uint8_t *)r->rdi));
    GUARDED("net timing", nt_frame());          /* v10.6.311 nettime.c: measures only (after the logic rate is set) */
    GUARDED("room fast", rf_frame());           /* v10.6.351 roomfast.c: rooms read the network before the frame's logic */
    rp_loop_k = 1;
    rp_turbo = 0;
    if (rp_mode == RP_OFF && rp_cmd == RP_CMD_NONE && !ap_fighting() && !sf_active()) { GUARDED("fast forward volume", ff_vol_frame(1)); return; }   /* DZ-BT13.3.2: his v10.6.307 volume hook + our autoplay check */
    __try {
        steps = (int32_t *)((uint8_t *)r->rdi + 0x158);
        rp_do_cmd();
        if (ap_fighting() && game()) { ap_tick(game()); k = RP_SEEK_SPEED; }   /* v10.6.113 autoplay.c */
        else if (sf_active()) k = sf_loop_k();       /* v10.6.88: a self-play batch (stop, stall and turn-limit checks too) */
        else if (rp_mode == RP_RESTARTING) k = rp_rs_fast ? RP_SEEK_SPEED : 1;
        else if (rp_seek_kind && rp_mode != RP_DONE) k = rp_seek_fast ? RP_SEEK_SPEED : 1;
        else if (rp_mode == RP_PLAYING && game()) {
            k = rp_paused ? 1 : rp_speed;       /* paused: rp_feed holds the next decision; the fight keeps running
                                                   so the field can be browsed (and a live room keeps its network) */
            if (rp_speed == RP_SPEED_MAX) {     /* v10.6.90: MAX = turbo frames with cut-ins / effects / voice off */
                int on = rp_max_on();
                if (rp_live) rp_speed = 8;      /* a live watch has no MAX (its catch-up is a seek of its own) */
                k = on ? RP_SEEK_SPEED : 1;
                rp_fx(game(), on);
            }
        }
        if (k > 1 && *steps > 0) *steps = (*steps > 2 ? 2 : *steps) * k;
        if (k > 1 && *steps > 0 && rp_turbo_budget && rp_turbo_ok()) {
            *steps = RP_TURBO_MAX;              /* rp_step_cb ends the frame's steps after RP_TURBO_MS */
            k = RP_TURBO_MAX;
            rp_turbo_t0 = rp_qpc();
            rp_seek_frames++;
            rp_turbo = 1;
        }
        rp_loop_k = k;
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay: fault in the game loop hook"); }
    GUARDED("fast forward volume", ff_vol_frame(rp_loop_k));   /* v10.6.307 */
}

/* ---- seek waits that do not follow logic steps (v10.6.17) ----------------------------------------------------
 * fight::FightTriggerUI (FightUI +0x200, getter 0x1401ad810; update 0x1401c0ae0 switches on state - 1) ends every
 * drive / damage check with two waits on DRAWN frames (the lgx system *(0x14d326488): +0x1dc submitted,
 * +0x1e0 presented; getters 0x1403dd6e0 / 0x1403dd750): state 10 (0x1401c0e8b) sets +0x218 = submitted + 10
 * and waits until presented > +0x218; states 11 / 12 release the fighter's CommonCharaRes resource
 * (0x14006ba80: it is freed once presented > submitted + 10) and wait until it is gone (0x140067b80) -> state 2.
 * More steps per frame cannot shorten that, and a turbo frame (30 ms of steps + the draw) made each check take
 * ~1 s. While a seek runs in the fight, after each step: state 10 -> +0x218 = INT_MIN (passes next step), state
 * 11 / 12 (entry done: release issued) -> state 2 (the manager still frees it later; asked for again first, it is
 * simply kept: 0x140067bd0 re-marks it). The trigger itself (power, crit, heal, draw...) is decided by the logic
 * acts (FightActPhaseTriggerCheck state 7), never by this UI; the act only waits for UI states 7 and 2.
 * Voice lines: voice_wait_busy 0x14016c350 (14 callers, also trigger UI states 6/7) waits while a voice plays;
 * it is replaced by an exact copy that answers "not busy" during such a seek. */
typedef uint8_t *(*RpUiGetFn)(void);
typedef uint8_t *(*RpUiChildFn)(uint8_t *ui);
typedef int (*RpIntFn)(int a);
typedef uint8_t (*RpBool3Fn)(int a, int b, int c);
typedef int (*RpCountFn)(void);
typedef uint8_t (*RpFlagFn)(uint8_t *g);
#define RP_FRAME_PAST (-2147483647 - 1)          /* a presented-frame target that has always passed */
static RpUiGetFn rp_fight_ui_get;               /* 0x1400cab80 */
static RpUiChildFn rp_trigger_ui_of;            /* 0x1401ad810 */
static int rp_trig_hooked;                      /* trigger UI layout checked: the skip may run */
static RpFlagFn rp_vw_flag;                     /* 0x14016ff10: FightMgr +0x2d48 != 0 */
static RpIntFn rp_vw_input;                     /* 0x14028d180 */
static RpBool3Fn rp_vw_other;                   /* 0x1403bc6c0 */
static RpCountFn rp_vw_count;                   /* 0x140077780: voices playing */
static RpUiGetFn rp_phase_ui;                   /* 0x1400cced0: FightUI +0x338 PhaseChangeUI* or NULL */
static int rp_phase_hooked;                     /* phase banner layout checked */

/* v10.6.20: every fight::FightAnimAct* (38 classes) shares update vf28 0x1400f6bb0 (runs vf37 while +0x25a,
   kills its node +0xe8 when done and +0x259). Logic waits on anim_busy 0x14034aa60 (a live blocking act or an
   unsettled card), so most steps of a decision are acts counting their own frames. During a seek each act is
   updated up to RP_WARP times a step: the same calls vanilla makes on the next steps (finished acts without
   auto-kill are updated every step anyway; deletes wait for drawn frames, so memory stays valid); it stops
   when the act or its node is marked dead (+0xca / +0xcb, node +0xca). Not RideVanguard, StrideVanguard and
   PersonaRide: they call the BGM picker 0x140123f90, which can draw the rules RNG (stream A, 0x140124328), and
   must keep their timing against the logic. */
static void (*rp_act_orig)(uint8_t *a);
static void rp_act_hook(uint8_t *a)
{
    int i;
    rp_act_orig(a);
    if (!rp_turbo) return;
    __try {
        const void *vt = *(void *const *)a;
        if (vt == RVA(0x14073f9b8) || vt == RVA(0x140743678) || vt == RVA(0x1407222c8)) return;
        for (i = 1; i < RP_WARP; i++) {
            uint8_t *own = *(uint8_t **)(a + 0xE8);
            if (a[0xCA] || a[0xCB] || (own && own[0xCA])) break;
            ff_act_after(a, vt);                /* v10.6.90 (fastfwd.c): effect lifetimes and card slides end now */
            rp_act_orig(a);
            rp_seek_warp++;
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { elog("replay: fault in the anim act warp"); }
}

static void rp_trigger_skip(void)
{
    uint8_t *ui, *t;
    if (rp_phase_hooked) {                      /* v10.6.20: the phase banner (30 updates each phase) ends at once */
        uint8_t *pc = rp_phase_ui();
        if (pc && !pc[0x16C] && *(int32_t *)(pc + 0x170) > 0) *(int32_t *)(pc + 0x170) = 0;
    }
    if (!rp_trig_hooked) return;
    ui = rp_fight_ui_get();
    t = ui ? rp_trigger_ui_of(ui) : NULL;
    if (!t || t[0x11C]) return;                 /* a state change is pending: its entry code has not run yet */
    switch (*(int32_t *)(t + 0x110)) {
    case 6:                                     /* v10.6.20: its 30-update count and the 10 after the voice: the */
        if (*(int32_t *)(t + 0x188) < 30) *(int32_t *)(t + 0x188) = 30;   /* skip button's own path (+0x19d) */
        t[0x19D] = 1;
        break;
    case 7:                                     /* 80-update countdown; its events (frames 15 / 18 / 20) have run */
        if (*(int32_t *)(t + 0x120) >= 20 && *(int32_t *)(t + 0x180) > 1) *(int32_t *)(t + 0x180) = 1;
        break;
    case 9:                                     /* waits for update 40 (tests == 40, so never past it) */
        if (*(int32_t *)(t + 0x120) < 39) *(int32_t *)(t + 0x120) = 39;
        break;
    case 10:
        if (*(int32_t *)(t + 0x218) != RP_FRAME_PAST) { *(int32_t *)(t + 0x218) = RP_FRAME_PAST; rp_seek_trig++; }
        break;
    case 11: case 12:
        *(int32_t *)(t + 0x114) = 2; t[0x11C] = 1;
        break;
    }
}

/* replaces 0x14016c350 (voice_wait_busy); the same code, plus: never busy during a seek in the fight */
static uint8_t rp_voice_busy(void)
{
    uint8_t *g = *(uint8_t **)RVA(0x140bfd3f0);
    int n;
    if (rp_turbo_ok()) return 0;
    if (!rp_vw_flag(g)) {
        if (rp_vw_input(0x1000) != 0) return 0;
        if (rp_vw_other(0, 0, 0)) return 0;
    }
    n = rp_vw_count();
    if (n == 0) { *(int32_t *)RVA(0x140ab67d0) = -1; *(int16_t *)RVA(0x140ab67cc) = 2; }
    return n != 0;
}

/* mid hook 0x1403c87c1 in the game loop, after each logic step (rdi = app, +0x15c = the step that just ran,
   +0x158 = the frame's step count, read again by the loop's `cmp` right after): a turbo frame stops once
   RP_TURBO_MS have passed (never before RP_SEEK_SPEED steps), or at once when the seek is over (reached its
   target, the fight ended), so it never runs past the target */
static void rp_step_cb(Regs *r)
{
    uint8_t *app = (uint8_t *)r->rdi;
    int32_t i;
    rp_steps_done++;
    if (rp_loop_k >= RP_SEEK_SPEED) GUARDED("fast frame", ff_fast_step(app));   /* v10.6.365 (fastfwd.c) */
    if (!rp_turbo) return;
    __try {
        i = *(int32_t *)(app + 0x15C);
        rp_seek_steps++;
        /* v10.6.306: every end of a turbo frame's steps goes through ff_frame_end (fastfwd.c): the late update the
           last steps left out runs before the game draws, and when turbo frames follow the next one starts at once */
        if (!rp_turbo_ok()) { rp_turbo = 0; *(int32_t *)(app + 0x158) = i + 1; ff_frame_end(app, 0); return; }
        rp_trigger_skip();
        if (ff_step_after()) {                  /* v10.6.90 (fastfwd.c): more waits that steps cannot shorten; 1 = a loading
            rp_turbo = 0;                       /* object holds every update: end the frame's steps, let the game draw */
            *(int32_t *)(app + 0x158) = i + 1;
            ff_frame_end(app, 1);
            return;
        }
        if (i + 1 < RP_SEEK_SPEED) return;
        if (rp_qpc() - rp_turbo_t0 >= (rp_live ? rp_turbo_budget / 3 * 2 : rp_turbo_budget)) {
            rp_turbo = 0;
            *(int32_t *)(app + 0x158) = i + 1;
            ff_frame_end(app, 1);
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { rp_turbo = 0; elog("replay: fault in the step hook"); }
}

static const uint8_t rp_vw_bytes[] = {          /* voice_wait_busy 0x14016c350, all 101 bytes */
    0x48, 0x83, 0xEC, 0x28, 0x48, 0x8B, 0x0D, 0x95, 0x10, 0xA9, 0x00, 0xE8, 0xB0, 0x3B, 0x00, 0x00,
    0x84, 0xC0, 0x75, 0x25, 0xB9, 0x00, 0x10, 0x00, 0x00, 0xE8, 0x12, 0x0E, 0x12, 0x00,
    0x85, 0xC0, 0x75, 0x10, 0x45, 0x33, 0xC0, 0x33, 0xD2, 0x33, 0xC9, 0xE8, 0x42, 0x03, 0x25, 0x00,
    0x84, 0xC0, 0x74, 0x07, 0x32, 0xC0, 0x48, 0x83, 0xC4, 0x28, 0xC3,
    0xE8, 0xF2, 0xB3, 0xF0, 0xFF, 0x85, 0xC0, 0x0F, 0x95, 0xC1, 0x85, 0xC0, 0x75, 0x16,
    0xB8, 0x02, 0x00, 0x00, 0x00, 0xC7, 0x05, 0x2A, 0xA4, 0x94, 0x00, 0xFF, 0xFF, 0xFF, 0xFF,
    0x66, 0x89, 0x05, 0x1F, 0xA4, 0x94, 0x00, 0x0F, 0xB6, 0xC1, 0x48, 0x83, 0xC4, 0x28, 0xC3};
static int rp_vw_hooked;

static void install_seek_waits(void)
{
    static const uint8_t st10[] = {0x85, 0xD2, 0x75, 0x0E, 0xE8};                  /* 0x1401c0e8b: test edx,edx; jne; call */
    static const uint8_t st10b[] = {0x83, 0xC0, 0x0A, 0x89, 0x87, 0x18, 0x02, 0x00, 0x00, 0xE8};   /* add eax,10; mov [rdi+0x218],eax; call */
    static const uint8_t st10c[] = {0x39, 0x87, 0x18, 0x02, 0x00, 0x00, 0x0F, 0x8D};   /* 0x1401c0ea2: cmp [rdi+0x218],eax; jge */
    static const uint8_t to2[] = {0xBA, 0x02, 0x00, 0x00, 0x00};                      /* 0x1401c0f8d: mov edx, 2 */
    static const uint8_t disp[] = {0xFF, 0x81, 0x84, 0x01, 0x00, 0x00, 0x8B, 0x81, 0x10, 0x01, 0x00, 0x00, 0xFF, 0xC8, 0x83, 0xF8, 0x0B};
    static const uint8_t getter[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xF9,
                                     0x48, 0x8B, 0x89, 0x00, 0x02, 0x00, 0x00};      /* 0x1401ad810: ... mov rcx,[rcx+0x200] */
    rp_fight_ui_get = (RpUiGetFn)RVA(0x1400cab80);
    rp_trigger_ui_of = (RpUiChildFn)RVA(0x1401ad810);
    rp_vw_flag = (RpFlagFn)RVA(0x14016ff10);
    rp_vw_input = (RpIntFn)RVA(0x14028d180);
    rp_vw_other = (RpBool3Fn)RVA(0x1403bc6c0);
    rp_vw_count = (RpCountFn)RVA(0x140077780);
    rp_phase_ui = (RpUiGetFn)RVA(0x1400cced0);
    {   /* v10.6.20: trigger UI states 6 / 7 / 9 and the phase banner, checked byte for byte */
        static const uint8_t pdone[] = {0x83, 0xB9, 0x70, 0x01, 0x00, 0x00, 0x00, 0x0F, 0x9E, 0xC0, 0xC3};
        static const uint8_t pset[] = {0xC7, 0x87, 0x70, 0x01, 0x00, 0x00, 0x1E, 0x00, 0x00, 0x00};
        static const uint8_t pget[] = {0x40, 0x57, 0x48, 0x83, 0xEC, 0x20, 0xE8};
        static const uint8_t t9[] = {0x83, 0xFA, 0x28, 0x0F, 0x85};
        static const uint8_t t6[] = {0x8B, 0x81, 0x88, 0x01, 0x00, 0x00, 0x83, 0xF8, 0x1E};
        static const uint8_t t6b[] = {0x40, 0x38, 0xAF, 0x9D, 0x01, 0x00, 0x00};
        static const uint8_t t7[] = {0x8B, 0x8F, 0x80, 0x01, 0x00, 0x00};
        static const uint8_t t7b[] = {0x8B, 0x87, 0x20, 0x01, 0x00, 0x00};
        static const uint8_t act[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20};
        rp_phase_hooked = memcmp(RVA(0x140191260), pdone, sizeof pdone) == 0 && memcmp(RVA(0x1401918de), pset, sizeof pset) == 0 &&
                          memcmp(RVA(0x1400cced0), pget, sizeof pget) == 0;
        if (!rp_phase_hooked) elog("replay: phase banner layout not as expected: seeks wait for it as before");
        if (rp_trig_hooked && !(memcmp(RVA(0x1401c0e60), t9, sizeof t9) == 0 && memcmp(RVA(0x1401c0ca1), t6, sizeof t6) == 0 &&
                                memcmp(RVA(0x1401c0d41), t6b, sizeof t6b) == 0 && memcmp(RVA(0x1401c1796), t7, sizeof t7) == 0 &&
                                memcmp(RVA(0x1401c12e0), t7b, sizeof t7b) == 0)) {
            rp_trig_hooked = 0;
            elog("replay: trigger check timers not as expected: seeks wait for it as before");
        }
        if (memcmp(RVA(0x1400f6bb0), act, sizeof act) == 0)
            rp_act_orig = (void (*)(uint8_t *))hook("replay seek anim acts", RVA(0x1400f6bb0), act, sizeof act, (void *)rp_act_hook);
        if (!rp_act_orig) elog("replay: anim act warp NOT installed: seeks run acts once a step as before");
    }
    if (memcmp(RVA(0x1401c0e8b), st10, sizeof st10) == 0 && memcmp(RVA(0x1401c0e94), st10b, sizeof st10b) == 0 &&
        memcmp(RVA(0x1401c0ea2), st10c, sizeof st10c) == 0 && memcmp(RVA(0x1401c0f8d), to2, sizeof to2) == 0 &&
        memcmp(RVA(0x1401c0b31), disp, sizeof disp) == 0 && memcmp(RVA(0x1401ad810), getter, sizeof getter) == 0)
        rp_trig_hooked = 1;
    else elog("replay: trigger check layout not as expected: seeks wait for it as before");
    if (memcmp(RVA(0x14016c350), rp_vw_bytes, sizeof rp_vw_bytes) == 0 &&
        hook("replay seek voice wait", RVA(0x14016c350), rp_vw_bytes, 16, (void *)rp_voice_busy))
        rp_vw_hooked = 1;
    else elog("replay: voice wait NOT replaced: seeks wait for voice lines as before");
}

/* fight::FightResultMgr update: a restarted replay fight's result screen goes straight to state 7 */
static void rp_result_hook(uint8_t *mgr)
{
    int skip = 0;
    if (rp_skip_result) {
        *(int32_t *)(mgr + 0x114) = 7; *(uint8_t *)(mgr + 0x11C) = 1;
        if (rp_rh_reset) rp_rh_reset();
    } else {
        if (rp_db_frame) GUARDED("diversity bonus box", skip = rp_db_frame(mgr));      /* v10.6.334 */
        if (!skip && rp_rh_frame) GUARDED("result screen hide", skip = rp_rh_frame(mgr));   /* v10.6.79: results hidden */
    }
    if (!skip) {
        rp_result_cur = mgr;                    /* v10.6.334: the RP setter runs inside this update */
        rp_result_orig(mgr);
        rp_result_cur = NULL;
    }
}

/* ---- the picker (CPU FIGHT screen) ------------------------------------------------------------------ */

static int rp_name_of(const uint8_t *flat, int slot, char *out, size_t len)
{
    const wchar_t *w = (const wchar_t *)(flat + 0x264);
    size_t i, o = 0;
    int ascii = 1;
    for (i = 0; i < 14 && w[i] && o + 1 < len; i++) {
        wchar_t c = w[i];
        if (c >= 0x20 && c < 0x7F) out[o++] = (char)c;
        else { out[o++] = '?'; ascii = 0; }
    }
    out[o] = 0;
    if (!o) strcpy_s(out, len, *(const int32_t *)(flat + 4) == 1 ? "CPU" : slot == 0 ? "You" : "Opponent");
    return ascii;
}

static const char *rp_kind_label(int kind)
{
    switch (kind) {
    case 0: return "CPU FIGHT";
    case 1: return "RANKED";
    case 2: return "FREE / ROOM";
    case 3: case 4: case 5: return "STORY";     /* v10.6.99 */
    case 8: return "AUTO FIGHT";
    case 9: return "D SKILL";
    }
    return "FIGHT";
}

/* v10.6.105: what the list needs from each recording, kept by file name + size + last write (user 2026-11-14:
   "accessing the replay from the menu goes to the cpu fight screen and freezes for a bit": 473 recordings, every
   open read and parsed the newest 400). A file whose size or time changed is read again; the cache is filled in the
   background when the game starts (rp_prefetch_start), so the list opens with only a folder listing. */
typedef struct RpSum {
    char name[96];
    uint64_t size, time;
    int read;                                   /* 0 = could not be read (why) */
    char why[96];
    RpHeader h;
    int first_flow, decisions, has_end;
    RpEnd end;
} RpSum;
static RpSum *rp_sums;
static int rp_sums_n, rp_sums_cap;
static SRWLOCK rp_sums_lock = SRWLOCK_INIT;
static volatile LONG rp_sums_reads, rp_sums_hits;

/* the summary of `path`; size / time from the folder listing (both 0 = look them up) */
static void rp_sum_get(const char *path, uint64_t size, uint64_t time, RpSum *out)
{
    const char *base = strrchr(path, '\\');
    RpReplay r;
    int i, found = 0;
    base = base ? base + 1 : path;
    if (!size && !time) {
        WIN32_FILE_ATTRIBUTE_DATA a;
        if (GetFileAttributesExA(path, GetFileExInfoStandard, &a)) {
            size = ((uint64_t)a.nFileSizeHigh << 32) | a.nFileSizeLow;
            time = ((uint64_t)a.ftLastWriteTime.dwHighDateTime << 32) | a.ftLastWriteTime.dwLowDateTime;
        }
    }
    AcquireSRWLockShared(&rp_sums_lock);
    for (i = 0; i < rp_sums_n; i++)
        if (rp_sums[i].size == size && rp_sums[i].time == time && !_stricmp(rp_sums[i].name, base)) {
            *out = rp_sums[i];
            found = 1;
            break;
        }
    ReleaseSRWLockShared(&rp_sums_lock);
    if (found) { InterlockedIncrement(&rp_sums_hits); return; }
    memset(out, 0, sizeof *out);
    strncpy_s(out->name, sizeof out->name, base, _TRUNCATE);
    out->size = size;
    out->time = time;
    if (rp_load(path, &r, out->why, sizeof out->why)) {
        out->read = 1;
        out->h = r.h;
        out->first_flow = r.first_flow;
        out->decisions = r.decisions;
        out->has_end = r.has_end;
        out->end = r.end;
        rp_free(&r);
    }
    InterlockedIncrement(&rp_sums_reads);
    if (!size && !time) return;                 /* not listed: not kept */
    AcquireSRWLockExclusive(&rp_sums_lock);
    for (i = 0; i < rp_sums_n; i++) if (!_stricmp(rp_sums[i].name, base)) break;
    if (i == rp_sums_n && rp_sums_n == rp_sums_cap) {
        int nc = rp_sums_cap ? rp_sums_cap * 2 : 256;
        RpSum *m = (RpSum *)realloc(rp_sums, (size_t)nc * sizeof *m);
        if (m) { rp_sums = m; rp_sums_cap = nc; }
    }
    if (i < rp_sums_n) rp_sums[i] = *out;
    else if (rp_sums_n < rp_sums_cap) rp_sums[rp_sums_n++] = *out;
    ReleaseSRWLockExclusive(&rp_sums_lock);
}

static void rp_entry_from(RpEntry *en, const char *path, uint64_t size, uint64_t ftime)
{
    RpReplay r;
    RpSum *sum = (RpSum *)malloc(sizeof *sum);
    char why[160], a[32], b[32];
    struct tm lt;
    memset(en, 0, sizeof *en);
    strncpy_s(en->path, MAX_PATH, path, _TRUNCATE);
    en->outcome = -1;
    if (!sum) { strcpy_s(en->line1, sizeof en->line1, "out of memory"); return; }
    rp_sum_get(path, size, ftime, sum);
    if (!sum->read) {
        const char *base = strrchr(path, '\\');
        _snprintf_s(en->line1, sizeof en->line1, _TRUNCATE, "%s", base ? base + 1 : path);
        _snprintf_s(en->line2, sizeof en->line2, _TRUNCATE, "Cannot read: %s", sum->why);
        free(sum);
        return;
    }
    memset(&r, 0, sizeof r);                    /* what rp_playable and the lines below read */
    r.h = sum->h;
    r.first_flow = sum->first_flow;
    r.decisions = sum->decisions;
    r.has_end = sum->has_end;
    r.end = sum->end;
    free(sum);
    {
        __time64_t t = r.h.started;
        int k;
        if (_localtime64_s(&lt, &t) != 0) memset(&lt, 0, sizeof lt);
        en->read = 1;
        en->kind = r.h.kind;
        en->started = r.h.started;
        en->decisions = r.decisions;
        en->turns = r.has_end ? r.end.turns : 0;
        en->end_reason = r.has_end ? r.end.reason : -1;
        for (k = 0; k < 2; k++) {
            const uint8_t *f = r.h.flat[k], *deck = f + 0x10;
            int32_t fi = *(const int32_t *)(deck + 0x1EC), na = *(const int32_t *)(deck + 0x150);
            en->fighter[k] = (uint8_t)(fi > 0 && fi < 256 ? fi : 0);
            en->nation[k] = (uint8_t)(na > 0 && na < 256 ? na : 0);
            en->cpu[k] = *(const int32_t *)(f + 4) == 1;
            memcpy(en->name[k], f + 0x264, 14 * sizeof(wchar_t));
            en->name[k][14] = 0;
        }
    }
    _snprintf_s(en->line1, sizeof en->line1, _TRUNCATE, "%04d-%02d-%02d  %02d:%02d   %s", lt.tm_year + 1900, lt.tm_mon + 1,
              lt.tm_mday, lt.tm_hour, lt.tm_min, rp_kind_label(r.h.kind));
    if (r.has_end) {
        en->outcome = r.end.outcome;
        strcpy_s(en->result, sizeof en->result, r.end.outcome == 2 ? "WIN" : r.end.outcome == 1 ? "LOSE" : "DRAW");
    } else {
        strcpy_s(en->result, sizeof en->result, "UNFINISHED");
    }
    en->ok = rp_playable(&r, why, sizeof why);
    if (en->ok != 1) _snprintf_s(en->note, sizeof en->note, _TRUNCATE, "%s%s", en->ok ? "" : "can't play: ", why);
    if (en->ok == 2) {
        rp_name_of(r.h.flat[0], 0, a, sizeof a);
        rp_name_of(r.h.flat[1], 1, b, sizeof b);
        _snprintf_s(en->line2, sizeof en->line2, _TRUNCATE, "%s vs %s  -  %s", a, b, why);
        rp_free(&r);
        return;
    }
    rp_name_of(r.h.flat[0], 0, a, sizeof a);
    rp_name_of(r.h.flat[1], 1, b, sizeof b);
    if (!en->ok) _snprintf_s(en->line2, sizeof en->line2, _TRUNCATE, "%s vs %s  -  can't play: %s", a, b, why);
    else if (r.has_end) _snprintf_s(en->line2, sizeof en->line2, _TRUNCATE, "%s vs %s  -  %d turns, %d decisions", a, b, r.end.turns, r.decisions);
    else _snprintf_s(en->line2, sizeof en->line2, _TRUNCATE, "%s vs %s  -  %d decisions", a, b, r.decisions);
    rp_free(&r);
}

static void rp_entry_of(RpEntry *en, const char *path) { rp_entry_from(en, path, 0, 0); }

typedef struct RpFound { char *name; uint64_t size, time; int64_t key; } RpFound;
static int rp_cmp_desc(const void *a, const void *b)
{
    const RpFound *x = (const RpFound *)a, *y = (const RpFound *)b;
    if (x->key != y->key) return x->key > y->key ? -1 : 1;
    return -strcmp(x->name, y->name);
}

/* v10.6.109: when a recording was made (Unix seconds), for "newest first": its header's start when the summary is
   known, else the date its name starts with (yyyymmdd-hhmmss), else the file's last write. Sorting by name put every
   downloaded shared_<id>_Ranked.vgr above all others (user screenshot 2026-11-14: 11/07 at the top). */
static int64_t rp_found_key(const char *name, uint64_t size, uint64_t ftime)
{
    int i, ok = 1;
    AcquireSRWLockShared(&rp_sums_lock);
    for (i = 0; i < rp_sums_n; i++)
        if (rp_sums[i].read && rp_sums[i].size == size && rp_sums[i].time == ftime && !_stricmp(rp_sums[i].name, name)) {
            int64_t t = rp_sums[i].h.started;
            ReleaseSRWLockShared(&rp_sums_lock);
            return t;
        }
    ReleaseSRWLockShared(&rp_sums_lock);
    for (i = 0; i < 15; i++) if (i == 8 ? name[i] != '-' : (name[i] < '0' || name[i] > '9')) { ok = 0; break; }
    if (ok) {
        struct tm t;
        __time64_t v;
        memset(&t, 0, sizeof t);
        t.tm_year = (name[0] - '0') * 1000 + (name[1] - '0') * 100 + (name[2] - '0') * 10 + (name[3] - '0') - 1900;
        t.tm_mon = (name[4] - '0') * 10 + (name[5] - '0') - 1;
        t.tm_mday = (name[6] - '0') * 10 + (name[7] - '0');
        t.tm_hour = (name[9] - '0') * 10 + (name[10] - '0');
        t.tm_min = (name[11] - '0') * 10 + (name[12] - '0');
        t.tm_sec = (name[13] - '0') * 10 + (name[14] - '0');
        t.tm_isdst = -1;
        v = _mktime64(&t);
        if (v > 0) return (int64_t)v;
    }
    return ftime > 116444736000000000ull ? (int64_t)((ftime - 116444736000000000ull) / 10000000ull) : 0;
}

/* the folder's recordings, newest first (rp_found_key); free with rp_found_free */
static int rp_list_files(const char *dir, RpFound **out)
{
    char pat[MAX_PATH];
    WIN32_FIND_DATAA fd;
    HANDLE h;
    RpFound *names = NULL;
    int n = 0, cap = 0;
    *out = NULL;
    _snprintf_s(pat, MAX_PATH, _TRUNCATE, "%s*.vgr", dir);
    h = FindFirstFileA(pat, &fd);
    if (h != INVALID_HANDLE_VALUE) {
        do {
            if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
            if (n == cap) {
                RpFound *m = (RpFound *)realloc(names, (cap = cap ? cap * 2 : 64) * sizeof *m);
                if (!m) break;
                names = m;
            }
            names[n].name = _strdup(fd.cFileName);
            names[n].size = ((uint64_t)fd.nFileSizeHigh << 32) | fd.nFileSizeLow;
            names[n].time = ((uint64_t)fd.ftLastWriteTime.dwHighDateTime << 32) | fd.ftLastWriteTime.dwLowDateTime;
            if (names[n].name) { names[n].key = rp_found_key(names[n].name, names[n].size, names[n].time); n++; }
        } while (n < 20000 && FindNextFileA(h, &fd));
        FindClose(h);
    }
    if (n) qsort(names, n, sizeof *names, rp_cmp_desc);
    *out = names;
    return n;
}

static void rp_found_free(RpFound *f, int n)
{
    int i;
    for (i = 0; i < n; i++) free(f[i].name);
    free(f);
}

/* v10.6.105: fill the summary cache in the background (game start), newest first, as far as the list goes */
static DWORD WINAPI rp_prefetch_thread(LPVOID unused)
{
    const char *dir = rp_dir[0] ? rp_dir : NULL;
    RpFound *f = NULL;
    ULONGLONG t0 = GetTickCount64();
    int n, i, k = 0;
    (void)unused;
    if (!dir) return 0;
    SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_BELOW_NORMAL);
    n = rp_list_files(dir, &f);
    for (i = 0; i < n && k < RP_MAX_LIST; i++) {
        char path[MAX_PATH];
        RpSum *sum = (RpSum *)malloc(sizeof *sum);
        if (!sum) break;
        if (strlen(dir) + strlen(f[i].name) < MAX_PATH) {
            _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s%s", dir, f[i].name);
            rp_sum_get(path, f[i].size, f[i].time, sum);
            k++;
        }
        free(sum);
    }
    rp_found_free(f, n);
    elog("replay list: %d of %d recording(s) read in the background in %llu ms", k, n, (unsigned long long)(GetTickCount64() - t0));
    return 0;
}

static void rp_prefetch_start(void)
{
    HANDLE t;
    if (!rp_folder() || g_rp_test_dir[0]) return;  /* rp_dir set here, on the game's thread */
    t = CreateThread(NULL, 0, rp_prefetch_thread, NULL, 0, NULL);
    if (t) CloseHandle(t);
}

static void rp_scan(void)
{
    const char *dir = rp_folder();
    RpFound *names = NULL;
    int n, i, j = 0, keep;
    RpEntry *list;
    ULONGLONG t0 = GetTickCount64();
    LONG reads0 = rp_sums_reads;
    if (!dir) return;
    n = rp_list_files(dir, &names);
    keep = n < RP_MAX_LIST ? n : RP_MAX_LIST;
    list = keep ? (RpEntry *)calloc(keep, sizeof *list) : NULL;
    for (i = 0, j = 0; i < n && j < keep && list; i++) {
        char path[MAX_PATH];
        if (strlen(dir) + strlen(names[i].name) >= MAX_PATH) continue;
        _snprintf_s(path, MAX_PATH, _TRUNCATE, "%s%s", dir, names[i].name);
        rp_entry_from(&list[j++], path, names[i].size, names[i].time);
    }
    rp_found_free(names, n);
    elog("replay list: %d recording(s) in %llu ms (%ld read from disk)", j, (unsigned long long)(GetTickCount64() - t0),
         (long)(rp_sums_reads - reads0));
    rp_lock_on();
    free(rp_list);
    rp_list = list;
    rp_list_n = list ? j : 0;
    rp_lock_off();
}

static int rp_menu_visible(void)
{
    return rp_overlay && rp_cpu_menu && GetTickCount64() - rp_cpu_tick < 250 && (rp_cpu_idle || rp_panel);
}
static int rp_bar_visible(void) { return rp_overlay && ((rp_mode == RP_PLAYING && game() != NULL) || rp_rewinding); }
static int rp_visible(void)
{
    return rp_menu_visible() || rp_bar_visible() || (rp_sp_visible && rp_sp_visible()) || (rp_rh_visible && rp_rh_visible()) ||
           sf_visible() || sc_visible() || st_visible();
}

static void rp_open(void)
{
    rp_scan();
    rp_sel = 0;
    rp_page = 0;
    rp_set_status("");
    rp_panel = 1;
}

static void rp_close(void)
{
    rp_panel = 0;
    rp_hold = 1;                                /* keep the menu paused until every key is up */
}

static void rp_move(int d)
{
    int n = rp_list_n, s = rp_sel + d;
    if (n <= 0) return;
    if (s < 0) s = 0;
    if (s >= n) s = n - 1;
    rp_sel = s;
    rp_page = s / RP_ROWS;
}

static void rp_turn_page(int d)
{
    int pages = rp_list_n > 0 ? (rp_list_n + RP_ROWS - 1) / RP_ROWS : 1, p = (rp_page + d + pages) % pages;
    rp_page = p;
    rp_sel = p * RP_ROWS;
}

static void rp_watch(void)
{
    int ok;
    rp_lock_on();
    ok = rp_sel >= 0 && rp_sel < rp_list_n && rp_list[rp_sel].ok;
    rp_lock_off();
    if (!ok) { rp_set_status("This replay can't be played (see its second line)."); return; }
    InterlockedExchange(&rp_watch_req, rp_sel);
    rp_close();
}

/* v10.6.274: the playback bar folds into a small tab at the top right, so it hides less of the field: its fold
   button / the tab (click), U on the keyboard, pad key 4 (rp_pad_bar). The bar's keys keep working while folded */
static void rp_bar_toggle(void)
{
    LONG h = !rp_bar_hidden;
    InterlockedExchange(&rp_bar_hidden, h);
    elog("replay bar: %s", h ? "folded into its tab" : "open");
}

static int rp_hide_key(WPARAM wp, LPARAM lp)    /* 1 = U, taken (auto-repeat swallowed) */
{
    if (wp != 'U') return 0;
    if (!(lp & (1 << 30))) rp_bar_toggle();
    return 1;
}

static void rp_click(int hit)
{
    if (hit == RP_HIT_OPEN) { if (rp_menu_visible() && !rp_panel) rp_open(); }
    else if (hit == RP_HIT_VERSION) { if (rp_menu_visible() && !rp_panel) cv_request(); }
    else if (hit == RP_HIT_HIDE) rp_bar_toggle();
    else if (hit == RP_HIT_CLOSE) rp_close();
    else if (hit == RP_HIT_PREV) rp_turn_page(-1);
    else if (hit == RP_HIT_NEXT) rp_turn_page(1);
    else if (hit == RP_HIT_WATCH) rp_watch();
    else if (hit == RP_HIT_STOP) InterlockedExchange(&rp_cmd, RP_CMD_STOP);
    else if (hit == RP_HIT_PLAY) InterlockedExchange(&rp_cmd, RP_CMD_PAUSE);
    else if (hit == RP_HIT_STEP) InterlockedExchange(&rp_cmd, RP_CMD_STEP);
    else if (hit == RP_HIT_BACK) InterlockedExchange(&rp_cmd, RP_CMD_BACK);
    else if (hit == RP_HIT_FWD) InterlockedExchange(&rp_cmd, RP_CMD_FWD);
    else if (hit == RP_HIT_RESTART) InterlockedExchange(&rp_cmd, RP_CMD_RESTART);
    else if (hit == RP_HIT_SPEED) InterlockedExchange(&rp_cmd, RP_CMD_SPEED);
    else if (hit == RP_HIT_VIEW) InterlockedExchange(&rp_cmd, RP_CMD_VIEW);
    else if (hit == RP_HIT_WATCHERS) { if (rp_sp_click) rp_sp_click(-1); }    /* v10.6.20: a fighter's watcher list */
    else if (hit == RP_HIT_RESULT) { if (rp_rh_click) rp_rh_click(); }        /* v10.6.79: HIDE / SHOW RESULTS */
    else if (hit >= RP_HIT_LIVE && hit < RP_HIT_LIVE + RP_LIVE_ROWS) { if (rp_sp_click) rp_sp_click(hit - RP_HIT_LIVE); }
    else if (hit >= RP_HIT_ROW && hit < RP_HIT_ROW + RP_ROWS) {
        int i = rp_page * RP_ROWS + (hit - RP_HIT_ROW);
        if (i < rp_list_n) { if (i == rp_sel) rp_watch(); else rp_sel = i; }
    }
}

static int rp_in(const float *r, float x, float y) { return r[2] > r[0] && x >= r[0] && x <= r[2] && y >= r[1] && y <= r[3]; }

static int rp_hit(float x, float y)
{
    int i;
    for (i = 0; i < RP_HITS; i++) if (rp_in(rp_rect[i], x, y)) return i;
    return -1;
}

static int rp_mouse(float *x, float *y)
{
    if (rp_fake_mouse) { *x = rp_fake_mx; *y = rp_fake_my; return 1; }
    return df_mouse(x, y);
}

static int rp_on_message(UINT msg, WPARAM wp, LPARAM lp)     /* 1 = swallow */
{
    float x, y;
    int hit, sw;
    if (rp_panel && !rp_menu_visible()) rp_panel = 0;          /* the CPU FIGHT screen went away */
    if (msg == WM_KEYDOWN && wp == VK_F9 && GetForegroundWindow() == df_hwnd && st_on_key(wp, lp)) return 1;   /* v10.6.130: Ctrl+F9 */
    if (msg == WM_KEYDOWN && (wp == VK_F9 || wp == 'F') && GetForegroundWindow() == df_hwnd && sf_on_key(wp, lp)) return 1;   /* v10.6.88 */
    if (msg == WM_KEYDOWN && wp == VK_F6 && GetForegroundWindow() == df_hwnd && sc_on_key(wp, lp)) return 1;   /* v10.6.124 */
    if (bl_on_message(msg, wp, lp)) return 1;   /* +vt94: their v10.6.158 battlelog.c: the BATTLE LOG panel */
    if (nb_on_message(msg, wp, lp)) return 1;   /* +vt94: their v10.6.175 nationbar.c: the nation row's scroll bar */
    if (lr_busy() && !rp_bar_visible()) {                       /* v10.6.105: the game's Fighter Log has the keys */
        rp_press = -1;
        return lr_on_message(msg, wp, lp);                      /* +vt94: his v10.6.267 Open Folder button */
    }
    if (!rp_visible()) { rp_press = -1; return 0; }
    switch (msg) {
    case WM_INPUT: {
        RAWINPUT ri;
        UINT sz = sizeof ri;
        USHORT f;
        if (GetRawInputData((HRAWINPUT)lp, RID_INPUT, &ri, &sz, sizeof(RAWINPUTHEADER)) == (UINT)-1) return 0;
        if (ri.header.dwType != RIM_TYPEMOUSE) return 0;
        f = ri.data.mouse.usButtonFlags;
        if (rp_panel && (f & RI_MOUSE_WHEEL)) { rp_move((short)ri.data.mouse.usButtonData > 0 ? -1 : 1); return 1; }
        if (!(f & (RI_MOUSE_LEFT_BUTTON_DOWN | RI_MOUSE_LEFT_BUTTON_UP)))
            return rp_panel && (f & (RI_MOUSE_RIGHT_BUTTON_DOWN | RI_MOUSE_RIGHT_BUTTON_UP | RI_MOUSE_MIDDLE_BUTTON_DOWN | RI_MOUSE_MIDDLE_BUTTON_UP));
        hit = rp_mouse(&x, &y) ? rp_hit(x, y) : -1;
        if (f & RI_MOUSE_LEFT_BUTTON_DOWN) { rp_press = hit; return rp_panel || hit >= 0; }
        sw = rp_panel || rp_press >= 0;
        if (rp_press >= 0 && hit == rp_press) rp_click(hit);
        rp_press = -1;
        return sw;
    }
    case WM_LBUTTONDOWN: case WM_LBUTTONUP: case WM_LBUTTONDBLCLK:
    case WM_RBUTTONDOWN: case WM_RBUTTONUP: case WM_MOUSEWHEEL:
        return rp_panel || (msg != WM_MOUSEWHEEL && rp_mouse(&x, &y) && rp_hit(x, y) >= 0);
    case WM_KEYDOWN:
        if (GetForegroundWindow() != df_hwnd) return 0;
        if (wp == VK_F7 && !rp_panel && rp_menu_visible()) {        /* v10.6.79: switch the CPU opponent's version */
            if (!(lp & (1 << 30))) cv_request();
            return 1;
        }
        if (wp == VK_F8) {
            if (!(lp & (1 << 30))) { if (rp_panel) rp_close(); else if (rp_menu_visible()) rp_open(); }
            return rp_panel || rp_menu_visible();
        }
        if (!rp_panel) {
            LONG c = RP_CMD_NONE;
            if (!rp_bar_visible()) return 0;
            /* v10.6.20: while watching live, R / Ctrl+R do nothing (a restart replays the fight from its start and
               catches up again; the bar's restart button stays) and are kept from the game; the bar's letter keys
               ignore Ctrl / Alt combinations */
            if (wp == 'R' && rp_live) return 1;
            if (GetKeyState(VK_CONTROL) < 0 || GetKeyState(VK_MENU) < 0) return 0;
            if (rp_hide_key(wp, lp)) return 1;  /* v10.6.274: U folds / opens the bar (U is free in the game's key map) */
            switch (wp) {
            case 'P': c = RP_CMD_PAUSE; break;
            case 'N': c = RP_CMD_STEP; break;
            case VK_OEM_4: case VK_OEM_COMMA: c = RP_CMD_BACK; break;      /* [ or , */
            case VK_OEM_6: case VK_OEM_PERIOD: c = RP_CMD_FWD; break;      /* ] or . */
            case 'R': c = RP_CMD_RESTART; break;
            case 'F': c = RP_CMD_SPEED; break;
            case 'V': c = RP_CMD_VIEW; break;  /* v10.6.108: recorded replays too */
            }
            if (c == RP_CMD_NONE || !rp_controls) return 0;
            if (!(lp & (1 << 30))) InterlockedExchange(&rp_cmd, c);   /* auto-repeat: swallowed, not repeated */
            return 1;
        }
        switch (wp) {
        case VK_UP: rp_move(-1); break;
        case VK_DOWN: rp_move(1); break;
        case VK_LEFT: case VK_PRIOR: rp_turn_page(-1); break;
        case VK_RIGHT: case VK_NEXT: rp_turn_page(1); break;
        case VK_RETURN: case VK_SPACE: if (!(lp & (1 << 30))) rp_watch(); break;
        case VK_ESCAPE: case VK_BACK: rp_close(); break;
        }
        return 1;
    case WM_KEYUP: case WM_CHAR:
        return rp_panel;
    }
    return 0;
}

static int rp_keys_down(void)
{
    static const int keys[] = {VK_RETURN, VK_ESCAPE, VK_SPACE, VK_BACK, VK_UP, VK_DOWN, VK_LEFT, VK_RIGHT,
                               VK_PRIOR, VK_NEXT, VK_F8, VK_LBUTTON, VK_RBUTTON};
    int i;
    for (i = 0; i < (int)(sizeof keys / sizeof keys[0]); i++)
        if (GetAsyncKeyState(keys[i]) & 0x8000) return 1;
    return pn_any_held();                           /* +vt94: his v10.6.244: a pad button too (padnav.c) */
}

/* +vt94: his v10.6.244 the pad (padnav.c, every frame). The playback bar: key 4 (the game's Confirm, unused while a replay plays)
   gives it the pad pointer: left / right over its buttons, Decide presses, Cancel or key 4 hands the pad back to the
   field. CPU FIGHT: RT = REPLAYS (F8). The old overlay list (no Fighter Log screen): like its keys.
   v10.6.274: key 4 on a folded bar opens it (and gives it the pointer); its fold button folds it and hands the pad
   back to the field, as does a fold by mouse / U while the bar has the pointer */
static int rp_padbar;                           /* the bar has the pad pointer */
static int rp_pad_bar(void)
{
    static const int ids[] = {RP_HIT_RESTART, RP_HIT_BACK, RP_HIT_PLAY, RP_HIT_STEP, RP_HIT_FWD, RP_HIT_SPEED, RP_HIT_VIEW,
                              RP_HIT_STOP, RP_HIT_HIDE};
    PnItem it[9];
    int n = 0, i, hit;
    if (!pn_live) { if (rp_padbar) { rp_padbar = 0; pn_ptr_off(); } return 0; }
    if (rp_padbar && rp_bar_hidden) { rp_padbar = 0; pn_ptr_off(); }   /* folded by the mouse / U */
    if (!rp_padbar) {
        if (bl_pad_focus() || !pn_free() || !pn_tap(PN_K4)) return 0;
        rp_padbar = 1;
        pn_ptr_off();
        if (rp_bar_hidden) rp_bar_toggle();     /* open it */
    }
    pn_focus(PN_O_RP);
    if (pn_tap(PN_K4 | PN_CANCEL)) { rp_padbar = 0; pn_ptr_off(); return 1; }
    if (!rp_bar_drawn) return 1;                /* just opened: the pointer starts once its buttons are drawn */
    for (i = 0; i < (int)(sizeof ids / sizeof ids[0]); i++) pn_item(it, &n, ids[i], rp_rect[ids[i]]);
    hit = pn_ptr_step(it, n, RP_HIT_PLAY);
    if (hit >= 0) rp_click(hit);
    if (rp_bar_hidden) { rp_padbar = 0; pn_ptr_off(); }   /* its fold button: the pad goes back to the field */
    return 1;
}

static int rp_pad(void)
{
    if (rp_bar_visible()) return rp_pad_bar();
    if (rp_padbar) { rp_padbar = 0; pn_ptr_off(); }
    if (!rp_menu_visible() || lr_busy()) return 0;
    if (rp_panel) {
        if (lr_native()) return 0;              /* the Fighter Log screen has the list (and the pad) */
        pn_focus(PN_O_RP);
        if (pn_dir(PN_UP)) rp_move(-1);
        if (pn_dir(PN_DOWN)) rp_move(1);
        if (pn_dir(PN_LEFT | PN_L1)) rp_turn_page(-1);
        if (pn_dir(PN_RIGHT | PN_R1)) rp_turn_page(1);
        if (pn_tap(PN_DECIDE)) rp_watch();
        else if (pn_tap(PN_CANCEL)) rp_close();
        return 1;
    }
    if (!lr_cpu_hidden(rp_cpu_menu) && pn_menu_free() && pn_tap(PN_RT)) rp_open();
    return 0;
}

/* menu::CpuFight update; 1 = skip the menu's own update this frame */
static int rp_menu_frame(uint8_t *m)
{
    int state = *(int32_t *)(m + 0x118), changing = *(uint8_t *)(m + 0x124);
    LONG req;
    if (!rp_panel && !rp_hold && rp_mode == RP_OFF && cv_menu_frame(m)) return 1;   /* v10.6.79: a version switch asked for a rebuild */
    GUARDED("autoplay menu", ap_menu_frame(m));   /* v10.6.113 autoplay.c: start / next fight / done */
    rp_cpu_menu = m;
    rp_cpu_tick = GetTickCount64();
    rp_cpu_idle = *(uint8_t *)(m + 0x108) && state == 0 && !changing && *(int32_t *)(m + 0x128) > 0 && !game();
    if (rp_mode == RP_PLAYING && m == rp_menu && game()) rp_tick(game());
    if (rp_mode == RP_RESTARTING && m == rp_menu && state == 11 && !changing && !rp_task_alive(m + 0x49B8)) rp_rearm(m);
    if (rp_mode != RP_OFF && m == rp_menu && state == 0 && !changing) rp_reset("back on the CPU FIGHT screen");
    sf_menu_frame(m, state, changing);          /* v10.6.88: the next fight of a self-play batch */
    st_menu_frame(m, state, changing);          /* v10.6.130: the next replay of a study run */
    rc_menu_frame(m);                           /* v10.6.290: the RANDOM entry's roulette */
    if (lr_cpu_frame(m)) return 1;              /* v10.6.105: the list as the game's Fighter Log screen */
    req = InterlockedExchange(&rp_watch_req, -1);
    if (req >= 0 && rp_cpu_idle) { rp_launch(m, req); return 0; }   /* the menu must take state 8 now */
    if (rp_watch_file_req && rp_cpu_idle) {                         /* v10.6.102: a file (the rank history) */
        InterlockedExchange(&rp_watch_file_req, 0);
        rp_launch_file(m, rp_watch_file);
        return 0;
    }
    if (rp_watch_live_req && rp_cpu_idle) {                         /* v10.6.348: a live Ranked fight (livewatch.c) */
        InterlockedExchange(&rp_watch_live_req, 0);
        if (rp_lw_launch) rp_lw_launch(m);
        return 0;
    }
    if (rp_panel) return 1;
    if (rp_hold) {
        if (rp_keys_down()) return 1;
        rp_hold = 0;
    }
    return 0;
}

static void rp_menu_hook(uint8_t *m)
{
    int pause = 0;
    GUARDED("replay menu", pause = rp_menu_frame(m));
    if (!pause) rp_menu_orig(m);
}

/* ---- drawing (reference 1920 x 1080, through deckfilter.c's overlay) ------------------------------- */

static void rp_box(float x0, float y0, float x1, float y1, uint32_t top, uint32_t bot, float w, uint32_t edge)
{
    float xy[8];
    xy[0] = x0; xy[1] = y0; xy[2] = x1; xy[3] = y0; xy[4] = x1; xy[5] = y1; xy[6] = x0; xy[7] = y1;
    df_rect(x0, y0, x1, y1, top, bot);
    if (w > 0) df_outline(xy, 4, w, edge);
}

static int rp_button(int id, float x0, float y0, float x1, float y1, const char *label, float th, int enabled,
                     int red, float mx, float my)
{
    int hot;
    rp_rect[id][0] = x0; rp_rect[id][1] = y0; rp_rect[id][2] = x1; rp_rect[id][3] = y1;
    hot = enabled && rp_in(rp_rect[id], mx, my);
    if (!enabled) rp_box(x0, y0, x1, y1, DF_RGBA(40, 42, 50, 230), DF_RGBA(24, 25, 30, 230), 1.2f, DF_RGBA(80, 84, 96, 255));
    else if (red) rp_box(x0, y0, x1, y1, hot ? DF_RGBA(236, 56, 56, 250) : DF_RGBA(200, 30, 36, 245),
                         hot ? DF_RGBA(150, 20, 24, 250) : DF_RGBA(112, 12, 16, 245), hot ? 2.0f : 1.4f,
                         hot ? DF_RGBA(255, 220, 220, 255) : DF_RGBA(255, 90, 90, 255));
    else rp_box(x0, y0, x1, y1, hot ? DF_RGBA(70, 76, 92, 245) : DF_RGBA(46, 50, 62, 240),
                hot ? DF_RGBA(30, 33, 42, 245) : DF_RGBA(18, 20, 26, 240), hot ? 2.0f : 1.4f,
                hot ? DF_RGBA(235, 238, 245, 255) : DF_RGBA(130, 136, 152, 255));
    df_text((x0 + x1) / 2, (y0 + y1) / 2 - th / 2, th, label, enabled ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(120, 124, 136, 255), 2);
    if (!enabled) memset(rp_rect[id], 0, sizeof rp_rect[id]);   /* drawn, but not a click target */
    return hot;
}

/* v10.6.82: cpubutton.c draws REPLAYS inside the CPU FIGHT screen with the game's own art and leaves its box here
   every frame it draws; this overlay button only stands in when it drew nothing in the last 250 ms */
static volatile ULONGLONG rp_native_tick;
static float rp_native_rect[4];

static void rp_draw_open_button(float mx, float my)
{
    char label[64];
    int native = rp_native_tick && GetTickCount64() - rp_native_tick < 250;
    if (native) memcpy(rp_rect[RP_HIT_OPEN], rp_native_rect, sizeof rp_native_rect);
    else rp_button(RP_HIT_OPEN, 1660, 20, 1900, 72, "REPLAYS  (F8)", 34, 1, 0, mx, my);
    /* v10.6.80: the fighter under the cursor has versions. Left of REPLAYS in the top bar (10.6.79 drew it under REPLAYS,
       over the game's STANDARD / VINTAGE label: user screenshot 2026-11-06) */
    if (cv_button_label(label, sizeof label))
        rp_button(RP_HIT_VERSION, native ? 890.0f : 1110.0f, 20, native ? 1424.0f : 1644.0f, 72, label, 30, 1, 0, mx, my);
}

static void rp_status_copy(char *out, size_t len)
{
    rp_lock_on();
    strcpy_s(out, len, rp_status);
    rp_lock_off();
}

/* v10.6.17: "Catching up..." / "Switching view..." / "Going back..." + how far the fast seek has come (decisions
   replayed of the target, or of what the live stream holds so far) */
static int rp_seek_percent(void)
{
    int tot, p;
    if (!rp_seek_kind || !rp_seek_fast || rp_mode != RP_PLAYING) return -1;
    tot = rp_seek_kind == 1 ? rp_seek_target : rp_seek_kind == 3 ? rp.decisions : 0;
    if (tot <= 0) return -1;
    p = (int)((long long)rp_done * 100 / tot);
    return p < 0 ? 0 : p > 99 ? 99 : p;
}

static void rp_status_progress(char *status, size_t len)
{
    size_t n = strlen(status);
    int p = rp_seek_percent();
    if (p < 0 || n < 3 || strcmp(status + n - 3, "...") != 0) return;
    _snprintf_s(status + n, len - n, _TRUNCATE, " %d%%", p);
}

static void rp_draw_panel(float mx, float my)
{
    char buf[200], status[160];
    int i, n, pages, page, sel;
    float x0 = 330, x1 = 1590, y0 = 110, y1 = 970;
    df_rect(0, 0, 1920, 1080, DF_RGBA(0, 0, 0, 170), DF_RGBA(0, 0, 0, 170));
    rp_box(x0, y0, x1, y1, DF_RGBA(26, 30, 42, 248), DF_RGBA(10, 12, 18, 248), 2.0f, DF_RGBA(150, 156, 172, 255));
    df_rect(x0 + 2, y0 + 2, x1 - 2, y0 + 78, DF_RGBA(150, 24, 30, 235), DF_RGBA(70, 8, 12, 235));
    df_text(x0 + 32, y0 + 10, 58, "REPLAYS", DF_RGBA(255, 255, 255, 255), 0);
    rp_lock_on();
    n = rp_list_n;
    pages = n > 0 ? (n + RP_ROWS - 1) / RP_ROWS : 1;
    page = rp_page < pages ? rp_page : pages - 1;
    sel = rp_sel;
    _snprintf_s(buf, sizeof buf, _TRUNCATE, n == 1 ? "1 recorded fight" : "%d recorded fights", n);
    df_text(x1 - 32, y0 + 24, 34, buf, DF_RGBA(235, 210, 210, 255), 1);
    if (n == 0) {
        df_text((x0 + x1) / 2, 420, 38, "No replays yet.", DF_RGBA(235, 238, 245, 255), 2);
        df_text((x0 + x1) / 2, 474, 30, "CPU and online fights you play from now on are recorded automatically.",
                DF_RGBA(170, 176, 190, 255), 2);
    }
    for (i = 0; i < RP_ROWS; i++) {
        int k = page * RP_ROWS + i, hot, on;
        float ry0 = y0 + 96 + i * 78, ry1 = ry0 + 70;
        const RpEntry *e;
        memset(rp_rect[RP_HIT_ROW + i], 0, sizeof rp_rect[0]);
        if (k >= n) continue;
        e = &rp_list[k];
        rp_rect[RP_HIT_ROW + i][0] = x0 + 24; rp_rect[RP_HIT_ROW + i][1] = ry0;
        rp_rect[RP_HIT_ROW + i][2] = x1 - 24; rp_rect[RP_HIT_ROW + i][3] = ry1;
        hot = rp_in(rp_rect[RP_HIT_ROW + i], mx, my);
        on = k == sel;
        rp_box(x0 + 24, ry0, x1 - 24, ry1,
               on ? DF_RGBA(96, 18, 24, 240) : hot ? DF_RGBA(52, 56, 68, 240) : DF_RGBA(32, 35, 44, 235),
               on ? DF_RGBA(28, 6, 9, 240) : DF_RGBA(12, 13, 18, 235), on ? 2.0f : 1.2f,
               on ? DF_RGBA(255, 52, 52, 255) : hot ? DF_RGBA(214, 218, 228, 255) : DF_RGBA(72, 78, 94, 255));
        df_text(x0 + 44, ry0 + 4, 34, e->line1, e->ok ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(150, 152, 160, 255), 0);
        df_text(x0 + 44, ry0 + 38, 26, e->line2, e->ok == 1 ? DF_RGBA(176, 182, 198, 255) : DF_RGBA(236, 168, 70, 255), 0);
        if (e->result[0])
            df_text(x1 - 44, ry0 + 10, 40, e->result,
                    e->outcome == 2 ? DF_RGBA(255, 214, 72, 255) : e->outcome == 1 ? DF_RGBA(120, 170, 255, 255)
                                    : DF_RGBA(200, 204, 214, 255), 1);
    }
    {
        int ok = sel >= 0 && sel < n && rp_list[sel].ok;
        rp_lock_off();
        rp_status_copy(status, sizeof status);
        if (status[0]) df_text(x0 + 32, y1 - 128, 28, status, DF_RGBA(255, 214, 90, 255), 0);
        memset(rp_rect[RP_HIT_PREV], 0, sizeof rp_rect[0]);
        memset(rp_rect[RP_HIT_NEXT], 0, sizeof rp_rect[0]);
        if (pages > 1) {
            rp_button(RP_HIT_PREV, x0 + 32, y1 - 86, x0 + 92, y1 - 30, "<", 40, 1, 0, mx, my);
            _snprintf_s(buf, sizeof buf, _TRUNCATE, "%d / %d", page + 1, pages);
            df_text(x0 + 160, y1 - 80, 38, buf, DF_RGBA(255, 255, 255, 255), 2);
            rp_button(RP_HIT_NEXT, x0 + 228, y1 - 86, x0 + 288, y1 - 30, ">", 40, 1, 0, mx, my);
        }
        df_text(x0 + 320, y1 - 72, 26, "Up/Down: choose   Enter: watch   Esc: close", DF_RGBA(140, 146, 162, 255), 0);
        rp_button(RP_HIT_WATCH, x1 - 420, y1 - 88, x1 - 220, y1 - 28, "WATCH", 38, ok, 1, mx, my);
        rp_button(RP_HIT_CLOSE, x1 - 200, y1 - 88, x1 - 32, y1 - 28, "CLOSE", 38, 1, 0, mx, my);
    }
}

/* a control button with a drawn icon: 0 restart, 1 back, 2 play, 3 pause, 4 step, 5 forward */
static void rp_icon(int icon, float cx, float cy, uint32_t c)
{
    float xy[8];
#define RP_TRI(dir, x, y, h) do { xy[0] = (x); xy[1] = (y) - (h); xy[2] = (x); xy[3] = (y) + (h); xy[4] = (x) + (dir) * (h) * 1.2f; xy[5] = (y); \
                                  df_poly(xy, 3, c, c, 0, 1); } while (0)
    switch (icon) {
    case 0: df_rect(cx - 13, cy - 12, cx - 9, cy + 12, c, c); RP_TRI(-1, cx + 12, cy, 12); break;
    case 1: RP_TRI(-1, cx, cy, 11); RP_TRI(-1, cx + 14, cy, 11); break;
    case 2: RP_TRI(1, cx - 8, cy, 13); break;
    case 3: df_rect(cx - 10, cy - 12, cx - 3, cy + 12, c, c); df_rect(cx + 3, cy - 12, cx + 10, cy + 12, c, c); break;
    case 4: RP_TRI(1, cx - 12, cy, 12); df_rect(cx + 9, cy - 12, cx + 13, cy + 12, c, c); break;
    case 5: RP_TRI(1, cx - 14, cy, 11); RP_TRI(1, cx, cy, 11); break;
    case 6: case 7: {                           /* v10.6.274: chevron up = fold the bar, down = open it (two arms) */
        float s = icon == 6 ? 1.0f : -1.0f;
        xy[0] = cx - 12; xy[1] = cy + 3 * s; xy[2] = cx; xy[3] = cy - 9 * s; xy[4] = cx; xy[5] = cy - 3 * s;
        xy[6] = cx - 12; xy[7] = cy + 9 * s;
        df_poly(xy, 4, c, c, 0, 1);
        xy[0] = cx + 12; xy[6] = cx + 12;
        df_poly(xy, 4, c, c, 0, 1);
        break;
    }
    }
#undef RP_TRI
}

static void rp_icon_button(int id, float x0, float y0, float x1, float y1, int icon, int enabled, float mx, float my)
{
    rp_button(id, x0, y0, x1, y1, "", 30, enabled, 0, mx, my);
    rp_icon(icon, (x0 + x1) / 2, (y0 + y1) / 2, enabled ? DF_RGBA(255, 255, 255, 255) : DF_RGBA(110, 114, 126, 255));
}

/* the status line ("End of the recording.", "Catching up... 40%", warnings) right-aligned at x1 under the bar / tab */
static void rp_draw_status(float x1, float y)
{
    char status[160];
    rp_status_copy(status, sizeof status);
    rp_status_progress(status, sizeof status);
    if (status[0]) {
        float w = df_text_w(status, 26);
        df_rect(x1 - w - 24, y, x1, y + 34, DF_RGBA(10, 12, 18, 220), DF_RGBA(10, 12, 18, 220));
        df_text(x1 - 12, y + 2, 26, status, DF_RGBA(255, 214, 90, 255), 1);
    }
}

/* v10.6.274: the folded bar = a small tab in the bar's top-right corner: REPLAY / LIVE, PAUSED, the pad's key 4
   glyph (pad in use), an open chevron. The whole tab is the button (RP_HIT_HIDE) that opens the bar again */
static void rp_draw_tab(float mx, float my)
{
    const char *label = rp_live ? "LIVE" : "REPLAY";
    int paused = rp_paused && rp_mode == RP_PLAYING && game() != NULL;
    float x1 = 1904, y0 = 14, y1 = 58, cy = (y0 + y1) / 2, lw = df_text_w(label, 28), pw, gw, x0, x;
    PnHint h[1];
    h[0].key = PN_G_K4;
    h[0].label = "";
    pw = paused ? df_text_w("PAUSED", 22) + 14 : 0;
    gw = pn_ov_hints_w(20, h, 1);
    x0 = x1 - (22 + lw + pw + (gw > 0 ? gw + 6 : 0) + 46);
    rp_button(RP_HIT_HIDE, x0, y0, x1, y1, "", 26, 1, 0, mx, my);
    df_rect(x0 + 2, y0 + 2, x0 + 8, y1 - 2, DF_RGBA(220, 36, 40, 255), DF_RGBA(140, 16, 20, 255));
    x = x0 + 20;
    df_text(x, cy - 14, 28, label, rp_live ? DF_RGBA(90, 255, 120, 255) : DF_RGBA(255, 90, 90, 255), 0);
    x += lw;
    if (paused) { df_text(x + 14, cy - 11, 22, "PAUSED", DF_RGBA(255, 214, 90, 255), 0); x += pw; }
    if (gw > 0) pn_ov_hints(x + 12, cy - 10, 20, h, 1, DF_RGBA(210, 214, 226, 255), 0);
    rp_icon(7, x1 - 24, cy, DF_RGBA(255, 255, 255, 255));
    rp_draw_status(x1, y1 + 6);
}

static void rp_draw_bar(float mx, float my)
{
    char buf[96];
    uint8_t *g = game();
    int playing = rp_mode == RP_PLAYING && g, busy = rp_seek_kind || rp_rewinding || !playing, ctl = rp_controls && playing;
    float x1 = 1904, y0 = 14, y1 = 86, bw = 62, gap = 6, x0, x, vw = !rp_live || rp_sp_switch ? 112.0f : 0.0f;   /* v10.6.108 */
    float hb = 46;                              /* v10.6.274: the fold button at the right end */
    if (rp_bar_hidden) { rp_bar_drawn = 0; rp_draw_tab(mx, my); return; }
    rp_bar_drawn = 1;
    x0 = x1 - 250 - 6 * (bw + gap) - 112 - (vw ? vw + gap : 0) - (hb + gap);
    rp_box(x0, y0, x1, y1, DF_RGBA(26, 30, 42, 225), DF_RGBA(10, 12, 18, 225), 1.4f, DF_RGBA(130, 136, 152, 255));
    df_rect(x0 + 2, y0 + 2, x0 + 10, y1 - 2, DF_RGBA(220, 36, 40, 255), DF_RGBA(140, 16, 20, 255));
    df_text(x0 + 24, y0 + 4, 32, rp_live ? "LIVE" : "REPLAY", rp_live ? DF_RGBA(90, 255, 120, 255) : DF_RGBA(255, 90, 90, 255), 0);
    if (rp_rewinding && !playing) _snprintf_s(buf, sizeof buf, _TRUNCATE, "loading...");
    else _snprintf_s(buf, sizeof buf, _TRUNCATE, "Turn %d   %d / %d", g ? TURN_NO(g) : 0, rp_done, rp.decisions);
    df_text(x0 + 24, y0 + 38, 26, buf, DF_RGBA(210, 214, 226, 255), 0);
    if (rp_paused && playing) df_text(x0 + 150, y0 + 6, 26, "PAUSED", DF_RGBA(255, 214, 90, 255), 0);
    x = x0 + 250;
    rp_icon_button(RP_HIT_RESTART, x, y0 + 8, x + bw, y1 - 8, 0, ctl && !busy, mx, my); x += bw + gap;
    rp_icon_button(RP_HIT_BACK, x, y0 + 8, x + bw, y1 - 8, 1, ctl && !busy, mx, my); x += bw + gap;
    rp_icon_button(RP_HIT_PLAY, x, y0 + 8, x + bw, y1 - 8, rp_paused ? 2 : 3, ctl && !busy, mx, my); x += bw + gap;
    rp_icon_button(RP_HIT_STEP, x, y0 + 8, x + bw, y1 - 8, 4, ctl && !busy && rp_paused, mx, my); x += bw + gap;
    rp_icon_button(RP_HIT_FWD, x, y0 + 8, x + bw, y1 - 8, 5, ctl && !busy, mx, my); x += bw + gap;
    if (rp_speed == RP_SPEED_MAX) strcpy_s(buf, sizeof buf, "MAX");
    else _snprintf_s(buf, sizeof buf, _TRUNCATE, "%dx", (int)rp_speed);
    rp_button(RP_HIT_SPEED, x, y0 + 8, x + bw, y1 - 8, buf, 30, rp_controls != 0, 0, mx, my); x += bw + gap;
    if (vw) { rp_button(RP_HIT_VIEW, x, y0 + 8, x + vw, y1 - 8, "VIEW", 30, ctl && !busy && (!rp_live || rp_sp_can_view), 0, mx, my); x += vw + gap; }
    rp_button(RP_HIT_STOP, x, y0 + 8, x1 - 10 - hb - gap, y1 - 8, "STOP", 32, playing, 1, mx, my);
    rp_icon_button(RP_HIT_HIDE, x1 - 10 - hb, y0 + 8, x1 - 10, y1 - 8, 6, 1, mx, my);
    {   /* +vt94: his v10.6.244: with a pad in use, the button that hands the bar the pad (padnav.c, rp_pad_bar) */
        PnHint h[1];
        float hw;
        h[0].key = rp_padbar ? PN_G_CANCEL : PN_G_K4;
        h[0].label = rp_padbar ? "back to the field" : "replay controls";
        hw = pn_ov_hints_w(24, h, 1);
        if (hw > 0) {
            df_rect(x0, y1 + 6, x0 + hw + 24, y1 + 40, DF_RGBA(10, 12, 18, 220), DF_RGBA(10, 12, 18, 220));
            pn_ov_hints(x0 + 12, y1 + 11, 24, h, 1, DF_RGBA(210, 214, 226, 255), 0);
        }
    }
    rp_draw_status(x1, y1 + 6);
}

static void rp_ui(void)
{
    float mx = -1000, my = -1000;
    memset(rp_rect, 0, sizeof rp_rect);
    if (!rp_mouse(&mx, &my)) mx = my = -1000;
    if (rp_bar_visible()) rp_draw_bar(mx, my);
    else if (rp_menu_visible()) {
        if (rp_panel) { if (!lr_native()) rp_draw_panel(mx, my); }   /* v10.6.105: the Fighter Log screen shows it */
        else if (!lr_busy() && !lr_cpu_hidden(rp_cpu_menu)) rp_draw_open_button(mx, my);
    } else if (rp_sp_visible && rp_sp_visible()) rp_sp_draw(mx, my);
    if (rp_rh_visible && rp_rh_visible()) rp_rh_draw(mx, my);   /* v10.6.79: on the result screen (also in replays) */
    if (sf_visible()) sf_draw();                /* v10.6.88: the self-play line at the top */
    if (sc_visible()) sc_draw();                /* v10.6.124: the scenario line under it */
    if (st_visible()) st_draw();                /* v10.6.130: the study run's line at the top */
}

/* ---- install --------------------------------------------------------------------------------------- */

static void install_replay(void)
{
    static const uint8_t setup_bytes[] = {0x48, 0x89, 0x54, 0x24, 0x10, 0x48, 0x89, 0x4C, 0x24, 0x08, 0x55, 0x53, 0x56, 0x57};
    static const uint8_t flow_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x6C, 0x24, 0x20, 0x56, 0x57, 0x41, 0x56};
    static const uint8_t deliver_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57, 0x48, 0x83, 0xEC, 0x20};
    static const uint8_t poll_bytes[] = {0x48, 0x83, 0xEC, 0x28, 0x4C, 0x8B, 0x89, 0xC0, 0x02, 0x00, 0x00, 0x4D, 0x85, 0xC9};
    static const uint8_t lost_bytes[] = {0xC6, 0x81, 0xE0, 0x99, 0x00, 0x00, 0x01, 0xC3, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC, 0xCC};
    static const uint8_t end_bytes[] = {0x4C, 0x8B, 0xAB, 0xF8, 0x07, 0x00, 0x00, 0x48, 0x8D, 0x93, 0x80, 0x01, 0x00, 0x00};
    static const uint8_t menu_bytes[] = {0x48, 0x8B, 0xC4, 0x55, 0x53, 0x48, 0x8D, 0xA8, 0x48, 0xFA, 0xFF, 0xFF, 0x48, 0x81,
                                         0xEC, 0xA8, 0x06, 0x00, 0x00};
    static const uint8_t launch_bytes[] = {0x4C, 0x8D, 0x86, 0x40, 0x4F, 0x02, 0x00, 0x48, 0x8D, 0x95, 0x00, 0x04, 0x00, 0x00};
    int ok;
    if (!rp_lock_ready) { InitializeCriticalSection(&rp_lock); rp_lock_ready = 1; }
    rp_gv_write = (RpGvFn)RVA(0x140149b80);
    rp_gv_read = (RpGvFn)RVA(0x140149ff0);
    rp_think_fighter = (RpThinkFighterFn)RVA(0x14014a810);
    rp_fighter_of = (RpFighterOfFn)RVA(0x1400549b0);
    rp_from_flat = (RpFromFlatFn)RVA(0x140358490);
    rp_online = (RpGameBoolFn)RVA(0x14016fe90);
    rp_dskill_ok = (RpIdFn)RVA(0x14028cdf0);
    rp_fade_out = (RpFadeFn)RVA(0x140288890);
    rp_options = (RpOptionsFn)RVA(0x1402d11d0);
    rp_cpu_launch = (RpMenuLaunchFn)RVA(0x1401ec410);
    rp_has_id = (RpHasIdFn)RVA(0x140049140);
    rp_task_alive = (RpAliveFn)RVA(0x1400c03c0);
    if (rp_handicap_site_ok()) {                /* v10.6.108: the handicap's calls, for mirrored replays */
        rp_deck_top = (RpDeckTopFn)RVA(0x140134690);
        rp_zone_remove = (RpZoneRemoveFn)RVA(0x1401365f0);
        rp_zone_insert = (RpZoneInsertFn)RVA(0x1401323c0);
        rp_face_down = (RpFaceDownFn)RVA(0x1401196d0);
    } else {
        elog("replay: fight_setup's handicap code differs: VIEW stays off in replays against a Difficulty 0/1 CPU");
    }
    /* all or nothing: recording needs setup / flow / deliver / lost / end, playback also poll / menu / launch */
    if (memcmp(RVA(0x14016e8b0), setup_bytes, sizeof setup_bytes) != 0 ||
        memcmp(RVA(0x14016f0e0), flow_bytes, sizeof flow_bytes) != 0 ||
        memcmp(RVA(0x14014a8c0), deliver_bytes, sizeof deliver_bytes) != 0 ||
        memcmp(RVA(0x14014a880), poll_bytes, sizeof poll_bytes) != 0 ||
        memcmp(RVA(0x140136720), lost_bytes, sizeof lost_bytes) != 0 ||
        memcmp(RVA(0x1402d4c9c), end_bytes, sizeof end_bytes) != 0 ||
        memcmp(RVA(0x1401eb7d0), menu_bytes, sizeof menu_bytes) != 0 ||
        memcmp(RVA(0x1401ecbb6), launch_bytes, sizeof launch_bytes) != 0) {
        elog("replay: unexpected bytes at a hook site, NOT installed");
        return;
    }
    ok = hook("replay net poll", RVA(0x14014a880), poll_bytes, sizeof poll_bytes, (void *)rp_net_poll) != NULL;
    ok = ok && hook("replay set lost", RVA(0x140136720), lost_bytes, sizeof lost_bytes, (void *)rp_set_lost) != NULL;
    if (ok) rp_deliver_orig = (RpThinkFn)hook("replay deliver", RVA(0x14014a8c0), deliver_bytes, sizeof deliver_bytes, (void *)rp_deliver_hook);
    if (rp_deliver_orig) rp_flow_orig = (RpGameFn)hook("replay flow start", RVA(0x14016f0e0), flow_bytes, sizeof flow_bytes, (void *)rp_flow_hook);
    ok = rp_deliver_orig && rp_flow_orig &&
         mid_hook("replay fight end", RVA(0x1402d4c9c), end_bytes, sizeof end_bytes, rp_fight_end_cb) &&
         mid_hook("replay launch", RVA(0x1401ecbb6), launch_bytes, sizeof launch_bytes, rp_launch_cb);
    if (ok) rp_setup_orig = (RpSetupFn)hook("replay fight setup", RVA(0x14016e8b0), setup_bytes, sizeof setup_bytes, (void *)rp_setup_hook);
    if (rp_setup_orig) rp_menu_orig = (RpMenuFn)hook("replay CPU FIGHT menu", RVA(0x1401eb7d0), menu_bytes, sizeof menu_bytes, (void *)rp_menu_hook);
    rp_hooked = rp_setup_orig && rp_menu_orig;
    if (rp_hooked) {                             /* v10.6.12 controls: without them replays still play, with no buttons */
        static const uint8_t loop_bytes[] = {0x88, 0x87, 0x64, 0x01, 0x00, 0x00, 0x48, 0x8D, 0x9F, 0xB8, 0x00, 0x00, 0x00,
                                             0x48, 0x89, 0x5C, 0x24, 0x60};
        static const uint8_t result_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x6C, 0x24, 0x18, 0x56, 0x57, 0x41, 0x54};
        if (memcmp(RVA(0x1403c86b2), loop_bytes, sizeof loop_bytes) == 0 && memcmp(RVA(0x14018bb60), result_bytes, sizeof result_bytes) == 0) {
            rp_result_orig = (void (*)(uint8_t *))hook("replay result screen", RVA(0x14018bb60), result_bytes, sizeof result_bytes, (void *)rp_result_hook);
            rp_controls = rp_result_orig && mid_hook("replay game loop", RVA(0x1403c86b2), loop_bytes, sizeof loop_bytes, rp_loop_cb);
        }
        if (!rp_controls) elog("replay: pause / rewind controls NOT installed (unexpected bytes)");
    }
    if (rp_controls) {                          /* v10.6.17: faster seeks; without it they stay at 16x */
        static const uint8_t step_bytes[] = {0xFF, 0x87, 0x5C, 0x01, 0x00, 0x00, 0x8B, 0x87, 0x5C, 0x01, 0x00, 0x00,
                                             0x3B, 0x87, 0x58, 0x01, 0x00, 0x00};
        LARGE_INTEGER f;
        rp_step_hooked = mid_hook("replay game loop step", RVA(0x1403c87c1), step_bytes, sizeof step_bytes, rp_step_cb);
        if (rp_step_hooked && QueryPerformanceFrequency(&f))
            rp_turbo_budget = f.QuadPart * RP_TURBO_MS / 1000;
        if (rp_turbo_budget) install_seek_waits();
    }
    if (rp_hooked) {                             /* v10.6.94: EASY decks' rigged trigger checks in replays */
        static const uint8_t handicap_bytes[] = {0x40, 0x53, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x81, 0x0C, 0x01, 0x00, 0x00,
                                                 0x48, 0x8B, 0xD9};
        rp_handicap_orig = (RpHandicapFn)hook("replay trigger handicap", RVA(0x140136050), handicap_bytes, sizeof handicap_bytes,
                                              (void *)rp_handicap_hook);
        if (!rp_handicap_orig) elog("replay: recordings against EASY decks will NOT play (trigger handicap hook missing)");
    }
    if (rp_hooked) {                             /* v10.6.99: story kind 4's trigger checks in replays */
        static const uint8_t rig_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x57,
                                            0x48, 0x83, 0xEC, 0x20};
        rp_rig_ask_orig = (RpRigAskFn)hook("replay story trigger checks", RVA(0x14014a2c0), rig_bytes, sizeof rig_bytes,
                                           (void *)rp_rig_ask_hook);
        if (!rp_rig_ask_orig) elog("replay: recordings of story chapter 0 scenarios 0x1f / 0x2e will NOT play (hook missing)");
    }
    if (rp_hooked) install_rv();
    if (rp_hooked && df_hooked) {
        df_ext_visible = rp_visible;
        df_ext_ui = rp_ui;
        df_ext_message = rp_on_message;
        rp_overlay = 1;
        pn_add("replays", 40, rp_pad);                 /* +vt94: his v10.6.244 padnav.c */
    }
    elog("replay: %s%s", rp_hooked ? "recording and playback installed" : "INCOMPLETE",
         rp_hooked && !rp_overlay ? " (no overlay: the deck filter's renderer is missing, no REPLAYS button)" : "");
}

/* ---- preview (development): the picker / bar over a 1920 x 1080 BMP with a WARP device --------------- */

static void sp_preview_rows(int on);            /* spectate.c */
__declspec(noinline) int ReplayPreview(const char *bg_bmp, const char *out_bmp, int which, int mouse_x, int mouse_y, HMODULE game)
{
    HMODULE d3d = LoadLibraryA("d3d11.dll");
    D3D11CreateDeviceFn create = d3d ? (D3D11CreateDeviceFn)GetProcAddress(d3d, "D3D11CreateDevice") : NULL;
    ID3D11Device *dev = NULL;
    ID3D11DeviceContext *ctx = NULL;
    ID3D11Texture2D *rt = NULL, *stg = NULL;
    ID3D11RenderTargetView *rtv = NULL;
    D3D11_TEXTURE2D_DESC td;
    D3D11_MAPPED_SUBRESOURCE m;
    const int W = 1920, H = 1080;
    uint8_t *px = (uint8_t *)calloc((size_t)W * H, 4);
    int y, ok = 0, i, ctl_was;
    LONG hidden_was;
    FILE *f = NULL;
    static const char *const l1[] = {"2026-10-26  21:40   CPU FIGHT", "2026-10-26  20:12   FREE / ROOM",
                                     "2026-10-25  23:58   RANKED", "2026-10-25  23:31   CPU FIGHT"};
    static const char *const l2[] = {"You vs CPU  -  7 turns, 148 decisions", "You vs Opponent  -  9 turns, 231 decisions",
                                     "You vs Opponent  -  can't play: recorded with card data dd2fan.21 (you have dd2fan.22)",
                                     "You vs CPU  -  5 turns, 96 decisions"};
    static const char *const res[] = {"WIN", "LOSE", "WIN", "UNFINISHED"};
    static const int outc[] = {2, 1, 2, -1};
    if (game) g_base = (uint8_t *)game;
    if (!create || !px) return 1;
    if (bg_bmp && fopen_s(&f, bg_bmp, "rb") == 0 && f) {
        uint8_t hdr[54];
        if (fread(hdr, 1, 54, f) == 54 && *(int32_t *)(hdr + 18) == W && *(int32_t *)(hdr + 22) == H && hdr[28] == 24) {
            fseek(f, *(int32_t *)(hdr + 10), SEEK_SET);
            for (y = H - 1; y >= 0; y--) {
                uint8_t row[1920 * 3];
                int x;
                if (fread(row, 1, sizeof row, f) != sizeof row) break;
                for (x = 0; x < W; x++) {
                    uint8_t *d = px + ((size_t)y * W + x) * 4;
                    d[0] = row[x * 3 + 2]; d[1] = row[x * 3 + 1]; d[2] = row[x * 3]; d[3] = 255;
                }
            }
        }
        fclose(f);
        f = NULL;
    }
    if (FAILED(create(NULL, D3D_DRIVER_TYPE_WARP, NULL, 0, NULL, 0, D3D11_SDK_VERSION, &dev, NULL, &ctx))) return 2;
    memset(&td, 0, sizeof td);
    td.Width = W; td.Height = H; td.MipLevels = 1; td.ArraySize = 1; td.Format = DXGI_FORMAT_R8G8B8A8_UNORM;
    td.SampleDesc.Count = 1; td.Usage = D3D11_USAGE_DEFAULT; td.BindFlags = D3D11_BIND_RENDER_TARGET;
    {
        D3D11_SUBRESOURCE_DATA sd;
        sd.pSysMem = px; sd.SysMemPitch = W * 4; sd.SysMemSlicePitch = 0;
        dev->lpVtbl->CreateTexture2D(dev, &td, &sd, &rt);
    }
    dev->lpVtbl->CreateRenderTargetView(dev, (ID3D11Resource *)rt, NULL, &rtv);
    /* fake state for the picture */
    rp_lock_on();
    free(rp_list);
    rp_list_n = which == 3 ? 0 : 11;
    rp_list = (RpEntry *)calloc(11, sizeof *rp_list);
    for (i = 0; rp_list && i < 11; i++) {
        strcpy_s(rp_list[i].line1, sizeof rp_list[i].line1, l1[i % 4]);
        strcpy_s(rp_list[i].line2, sizeof rp_list[i].line2, l2[i % 4]);
        strcpy_s(rp_list[i].result, sizeof rp_list[i].result, res[i % 4]);
        rp_list[i].outcome = outc[i % 4];
        rp_list[i].ok = (i % 4) != 2;
    }
    rp_lock_off();
    rp_overlay = 1;
    rp_cpu_menu = which == 4 ? NULL : (uint8_t *)1;
    if (which == 4) sp_preview_rows(1);
    rp_cpu_tick = GetTickCount64();
    rp_cpu_idle = 1;
    rp_panel = which == 1 || which == 3;
    rp_sel = 1;
    rp_page = 0;
    rp_fake_mouse = 1; rp_fake_mx = (float)mouse_x; rp_fake_my = (float)mouse_y;
    ctl_was = rp_controls;
    hidden_was = rp_bar_hidden;
    rp_bar_hidden = which == 5;                 /* v10.6.274: 5 = the bar folded into its tab */
    if (which == 2 || which == 5) {
        static uint8_t fake_game[0x3448];
        g_test_game = fake_game; rp_mode = RP_PLAYING; rp.decisions = 148; rp_done = 37; rp_controls = 1; rp_paused = 1;
        *(int32_t *)(fake_game + 0x33DC) = 3;
    }
    rp_set_status(which == 2 || which == 5 ? "Warning: the fight differs from the recording at decision 38." : "");
    if (df_gpu_init(dev)) {
        df_draw_deck = 0;
        if (which >= 10 && rp_preview_ext_ui) { df_ext_visible = rp_preview_ext_visible; df_ext_ui = rp_preview_ext_ui; }
        else { df_ext_visible = rp_visible; df_ext_ui = rp_ui; }
        df_render(rtv, (float)W, (float)H);
        df_draw_deck = 1;
        td.Usage = D3D11_USAGE_STAGING; td.BindFlags = 0; td.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
        dev->lpVtbl->CreateTexture2D(dev, &td, NULL, &stg);
        ctx->lpVtbl->CopyResource(ctx, (ID3D11Resource *)stg, (ID3D11Resource *)rt);
        if (SUCCEEDED(ctx->lpVtbl->Map(ctx, (ID3D11Resource *)stg, 0, D3D11_MAP_READ, 0, &m)) &&
            fopen_s(&f, out_bmp, "wb") == 0 && f) {
            uint8_t hdr[54];
            memset(hdr, 0, sizeof hdr);
            hdr[0] = 'B'; hdr[1] = 'M'; *(int32_t *)(hdr + 2) = 54 + W * H * 3; *(int32_t *)(hdr + 10) = 54;
            *(int32_t *)(hdr + 14) = 40; *(int32_t *)(hdr + 18) = W; *(int32_t *)(hdr + 22) = H;
            *(int16_t *)(hdr + 26) = 1; *(int16_t *)(hdr + 28) = 24;
            fwrite(hdr, 1, 54, f);
            for (y = H - 1; y >= 0; y--) {
                const uint8_t *s = (const uint8_t *)m.pData + (size_t)y * m.RowPitch;
                uint8_t row[1920 * 3];
                int x;
                for (x = 0; x < W; x++) { row[x * 3] = s[x * 4 + 2]; row[x * 3 + 1] = s[x * 4 + 1]; row[x * 3 + 2] = s[x * 4]; }
                fwrite(row, 1, sizeof row, f);
            }
            fclose(f);
            ctx->lpVtbl->Unmap(ctx, (ID3D11Resource *)stg, 0);
            ok = 1;
        }
    }
    df_release_gpu();
    DF_REL(stg); DF_REL(rtv); DF_REL(rt); DF_REL(ctx); DF_REL(dev);
    free(px);
    g_test_game = NULL; rp_mode = RP_OFF; rp_panel = 0; rp_fake_mouse = 0; rp_cpu_menu = NULL; rp_overlay = 0; rp_paused = 0;
    rp_controls = ctl_was;
    rp_bar_hidden = hidden_was;
    if (which == 4) sp_preview_rows(0);
    memset(&rp, 0, sizeof rp);
    return ok ? 0 : 3;
}

/* ---- self test -------------------------------------------------------------------------------------- */

static uint8_t *t_rp_fighters[2];
static uint8_t t_rp_game[0x3448];
static int t_rp_gv_reads, t_rp_fade_kind, t_rp_flat_calls, t_rp_setup_ret;
static uint8_t t_rp_gv_last[RP_GV], t_rp_opts[16], t_rp_opt9_seen;
static uint8_t t_rp_flat_seen[2][RP_FLAT];
static int t_rp_call_ret;
static void *t_rp_call_think, *t_rp_call_cmd;

static void *t_rp_fighter_of(void *handle)
{
    size_t k = ((uint8_t *)handle - (t_rp_game + 0x620)) / 0x38;
    return k < 2 ? t_rp_fighters[k] : NULL;
}
static int t_rp_handicap_calls;
static uint8_t t_rp_handicap(uint8_t *f) { (void)f; t_rp_handicap_calls++; return 7; }
static int t_rp_rig_calls;
static uint8_t t_rp_rig_ask(uint8_t *t, uint8_t *c, int32_t m) { (void)t; (void)c; (void)m; t_rp_rig_calls++; return 7; }
static uint8_t *t_rp_think_fighter(uint8_t *think) { uint16_t s = *(uint16_t *)(think + 0x280); return s < 2 ? t_rp_fighters[s] : NULL; }
static void t_rp_gv_write(void *cmd, void *buf)           /* fake serializer: GV + flags + kind + 1 D entry */
{
    uint8_t *o = (uint8_t *)buf;
    memset(o, 0, RP_GV);
    o[0] = 'G'; o[1] = 'V'; o[4] = ((uint8_t *)cmd)[0x10]; o[7] = 1; o[0xA] = ((uint8_t *)cmd)[0xC];
    *(uint32_t *)(o + 0xC) = *(uint32_t *)((uint8_t *)cmd + 0x40);
}
static void t_rp_gv_read(void *cmd, void *buf) { (void)cmd; memcpy(t_rp_gv_last, buf, RP_GV); t_rp_gv_reads++; }
static void t_rp_from_flat(void *rec, const void *flat)
{
    (void)rec;
    memcpy(t_rp_flat_seen[t_rp_flat_calls & 1], flat, RP_FLAT);
    t_rp_flat_calls++;
}
static uint8_t t_rp_online(uint8_t *g) { (void)g; return 0; }
/* v10.6.324: card 1054 has the printings 7001 and 7002 (7002 foil in the list), every other card none */
static int t_rp_printings(uint32_t base, uint32_t *out, int max)
{
    if (max < 3) return 0;
    out[0] = base;
    if (base != 1054) return 1;
    out[1] = 7001; out[2] = 0x80000000u | 7002;
    return 3;
}
static uint8_t t_rp_dskill_ok(int32_t id) { return id != 0x10; }
static void t_rp_fade(int32_t kind) { t_rp_fade_kind = kind; }
static uint8_t *t_rp_options(void) { return t_rp_opts; }
static uint8_t t_rp_setup(uint8_t *g, uint8_t *param) { (void)g; (void)param; t_rp_opt9_seen = t_rp_opts[9]; return (uint8_t)t_rp_setup_ret; }
static uint8_t t_rp_impl_call(void *impl, void **think, void **cmd)
{
    (void)impl;
    t_rp_call_think = *think;
    t_rp_call_cmd = *cmd;
    return (uint8_t)t_rp_call_ret;
}
static void *t_rp_impl_vtbl[6] = {NULL, NULL, (void *)t_rp_impl_call, NULL, NULL, NULL};
static int t_rp_alive, t_rp_launches, t_rp_results;
static Regs t_rp_launch_regs;
static uint8_t t_rp_task_alive(void *handle) { (void)handle; return (uint8_t)t_rp_alive; }
static uint32_t t_rp_missing_id;
static uint8_t t_rp_has_id(void *cd, uint32_t id) { (void)cd; return (id & 0x7FFFFFFFu) != t_rp_missing_id; }
static void t_rp_cpu_launch(uint8_t *menu) { (void)menu; t_rp_launches++; rp_launch_cb(&t_rp_launch_regs); }
static void t_rp_result_orig(uint8_t *mgr) { (void)mgr; t_rp_results++; }

static int t_rp_hc_calls;                       /* v10.6.108: the handicap calls of a mirrored replay's setup */
static uint8_t *t_rp_hc_fighter, t_rp_hc_card[0x100];
static void *t_rp_deck_top(uint8_t *f) { t_rp_hc_fighter = f; t_rp_hc_calls++; return t_rp_hc_card; }
static void t_rp_zone_remove(uint8_t *f, void *c, uint8_t flag)
{
    t_rp_hc_calls += f == t_rp_hc_fighter && c == t_rp_hc_card && flag == 1 ? 1 : 100;
}
static void t_rp_zone_insert(uint8_t *f, void *c, int32_t zone, uint8_t front, uint8_t flag)
{
    t_rp_hc_calls += f == t_rp_hc_fighter && c == t_rp_hc_card && zone == 0xC && !front && flag == 1 ? 1 : 100;
}
static void t_rp_face_down(void *c) { t_rp_hc_calls += c == t_rp_hc_card ? 1 : 100; }

static void t_rp_fake_fighter(uint8_t *f, int side, uint32_t seed, uint8_t *cards, int ncards)
{
    int i;
    memset(f, 0, 0x9AA0);
    *(int32_t *)(f + 0x108) = side;
    *(uint32_t *)(f + 0xA18) = seed;
    for (i = 0; i < 8; i++) *(uint32_t *)(f + 0xA1C + 4 * i) = seed * 31 + i;
    *(int32_t *)(f + 0x454) = ncards;
    *(uint8_t **)(f + 0x460) = cards;
    for (i = 0; i < ncards; i++) {
        *(uint32_t *)(cards + i * 0xE8 + 0x18) = 1000 + i + side * 100;
        *(uint16_t *)(cards + i * 0xE8 + 0x20) = (uint16_t)(i % 5);
    }
}

static uint8_t t_rp_ui[0x400], t_rp_tui[0x400], t_rp_pc[0x200], t_rp_act_obj[0x300], t_rp_act_node[0x100];
static int t_rp_vw_count, t_rp_vw_flag, t_rp_vw_input, t_rp_vw_other, t_rp_act_calls, t_rp_act_kill_at;
static uint8_t *t_rp_phase_get(void) { return t_rp_pc; }
static void t_rp_act(uint8_t *a)
{
    (void)a;
    if (++t_rp_act_calls == t_rp_act_kill_at) t_rp_act_node[0xCA] = 1;
}
static uint8_t *t_rp_ui_get(void) { return t_rp_ui; }
static uint8_t *t_rp_tui_of(uint8_t *ui) { return ui == t_rp_ui ? t_rp_tui : NULL; }
static uint8_t t_rp_vw_flag_fn(uint8_t *g) { (void)g; return (uint8_t)t_rp_vw_flag; }
static int t_rp_vw_input_fn(int a) { return a == 0x1000 ? t_rp_vw_input : 0; }
static uint8_t t_rp_vw_other_fn(int a, int b, int c) { return (uint8_t)(!a && !b && !c && t_rp_vw_other); }
static int t_rp_vw_count_fn(void) { return t_rp_vw_count; }

static uint8_t t_rv_ctrl[0xF150];
static int t_rv_cursor_calls, t_rv_online, t_rv_next;
static uint8_t *t_rv_get(void) { return t_rv_ctrl; }
static void t_rv_cursor(void *cursor, uint16_t slot, uint16_t zone, int32_t index)
{
    t_rv_cursor_calls++;
    *(uint16_t *)cursor = slot; *(uint16_t *)((uint8_t *)cursor + 4) = zone; *(int32_t *)((uint8_t *)cursor + 8) = index;
}
static uint8_t t_rv_sau(uint8_t *c) { *(int32_t *)(c + 0x114) = t_rv_next; c[0x11C] = 1; return 1; }
static uint8_t t_rv_online_fn(void *p) { (void)p; return (uint8_t)t_rv_online; }

static void self_test_rv(void)
{
    RvGetFn gg = rv_ctrl_get; RvCursorSetFn cs = rv_cursor_set; RvObjBoolFn so = rv_sau_orig; RvPtrBoolFn oc = rv_online_check;
    uint8_t *gs = g_test_game, *g = t_rp_game;
    int hk = rv_hooked;
    Regs rg;
    CHECK(rv_hooked && RVA(0x1401609b0)[0] == 0xFF && RVA(0x140162400)[0] == 0xFF && RVA(0x14015c4a0)[0] == 0xFF &&
          RVA(0x140166060)[0] == 0xFF && RVA(0x1401660a0)[0] == 0xC3, "replay browse: state guard, card click, commit, option menu hooked");
    rv_ctrl_get = t_rv_get; rv_cursor_set = t_rv_cursor; rv_sau_orig = t_rv_sau; rv_online_check = t_rv_online_fn; rv_hooked = 1;
    g_test_game = g;
    memset(t_rv_ctrl, 0, sizeof t_rv_ctrl); t_rv_cursor_calls = 0;
    *(int32_t *)(g + 0x6A0) = 2;
    rv_activate(g);
    CHECK(!t_rv_ctrl[0x5958] && !t_rv_cursor_calls, "replay browse: a normal fight is left alone");
    *(int32_t *)(g + 0x6A0) = 8;
    rv_activate(g);
    CHECK(t_rv_ctrl[0x5958] == 1 && t_rv_cursor_calls == 1 && *(uint16_t *)(t_rv_ctrl + 0x5908) == 0 &&
          *(uint16_t *)(t_rv_ctrl + 0x5908 + 4) == 9, "replay browse: a replay fight's controller is switched on, cursor on the bottom hand");
    CHECK(t_rv_ctrl[RV_CURSOR_ON] == 1, "replay browse: the cursor itself is switched on (keys, mouse, camera, card detail)");
    {
        static const uint8_t upd[] = {0x80, 0x79, 0x10, 0x00};          /* cursor_update: cmp byte [rcx+0x10], 0 */
        static const uint8_t get[] = {0x0F, 0xB6, 0x41, 0x10, 0xC3};    /* 0x140083710: movzx eax, byte [rcx+0x10] */
        CHECK(memcmp(RVA(0x14015a2a6), upd, sizeof upd) == 0 && memcmp(RVA(0x140083710), get, sizeof get) == 0 &&
              RVA(0x14015f8fc)[0] == 0xE8 && RVA(0x14015f8fc) + 5 + *(int32_t *)(RVA(0x14015f8fc) + 1) == RVA(0x140083710),
              "replay browse: the game reads the cursor's on byte where expected (cursor update, browse)");
    }
    rv_activate(g);
    CHECK(t_rv_cursor_calls == 1, "replay browse: switched on once (the cursor is not reset again)");
    t_rv_next = 1; *(int32_t *)(t_rv_ctrl + 0x110) = 1; *(int32_t *)(t_rv_ctrl + 0x5964) = -1;
    {
        int m0 = rp_mode;
        memset(g + 0x110, 0, 0x20);                 /* g_game (FightMgr) has no fight state: never looked at */
        t_rv_ctrl[RV_CURSOR_ON] = 0; rp_mode = RP_PLAYING;
        rv_sau_hook(t_rv_ctrl);
        CHECK(t_rv_ctrl[RV_CURSOR_ON] == 1, "replay browse: the cursor is kept on while the replay plays (the first hand turns it off)");
        t_rv_ctrl[RV_CURSOR_ON] = 0; rp_mode = RP_DONE;
        rv_sau_hook(t_rv_ctrl);
        CHECK(t_rv_ctrl[RV_CURSOR_ON] == 0, "replay browse: ... but not after the fight (the game turns it off there)");
        *(int32_t *)(g + 0x6A0) = 2; rp_mode = RP_PLAYING;
        rv_sau_hook(t_rv_ctrl);
        CHECK(t_rv_ctrl[RV_CURSOR_ON] == 0, "replay browse: ... and never in a normal fight");
        *(int32_t *)(g + 0x6A0) = 8; rp_mode = m0;
    }
    t_rv_next = 3; *(int32_t *)(t_rv_ctrl + 0x110) = 1; *(int32_t *)(t_rv_ctrl + 0x5964) = -1;
    CHECK(rv_sau_hook(t_rv_ctrl) == 0 && *(int32_t *)(t_rv_ctrl + 0x114) == 1,
          "replay browse: the card menu state never comes (back to browse, next frame)");
    {
        int mo = rv_menu_ok;
        CHECK(mo, "replay browse v10.6.58: the option menu's Final Turn / Concede switch-off hook is installed");
        rv_menu_ok = 0; t_rv_next = 5; *(int32_t *)(t_rv_ctrl + 0x110) = 1;
        CHECK(rv_sau_hook(t_rv_ctrl) == 0 && *(int32_t *)(t_rv_ctrl + 0x114) == 1,
              "replay browse: without that hook the option menu state never comes");
        rv_menu_ok = 1; t_rv_next = 5; *(int32_t *)(t_rv_ctrl + 0x110) = 1;
        CHECK(rv_sau_hook(t_rv_ctrl) == 1 && *(int32_t *)(t_rv_ctrl + 0x114) == 5,
              "replay browse v10.6.58: the option menu state is let through (display toggles)");
        rv_menu_ok = mo;
    }
    t_rv_next = 2;
    CHECK(rv_sau_hook(t_rv_ctrl) == 1 && *(int32_t *)(t_rv_ctrl + 0x114) == 2, "replay browse: zone lists (drop, soul, damage...) open");
    t_rv_next = 10; rv_sau_hook(t_rv_ctrl);
    CHECK(*(int32_t *)(t_rv_ctrl + 0x114) == 1, "replay browse: no commit");
    t_rv_next = 9; *(int32_t *)(t_rv_ctrl + 0x5964) = 3; rv_sau_hook(t_rv_ctrl);
    CHECK(*(int32_t *)(t_rv_ctrl + 0x114) == 9 && *(int32_t *)(t_rv_ctrl + 0x5964) == -1, "replay browse: 'after return go to the card menu' is dropped");
    t_rv_next = 9; *(int32_t *)(t_rv_ctrl + 0x5964) = 5; rv_sau_hook(t_rv_ctrl);
    CHECK(*(int32_t *)(t_rv_ctrl + 0x114) == 9 && *(int32_t *)(t_rv_ctrl + 0x5964) == (rv_menu_ok ? 5 : -1),
          "replay browse v10.6.58: 'after return go to the option menu' is kept");
    *(int32_t *)(g + 0x6A0) = 2; t_rv_next = 5; *(int32_t *)(t_rv_ctrl + 0x5964) = 5; rv_sau_hook(t_rv_ctrl);
    CHECK(*(int32_t *)(t_rv_ctrl + 0x114) == 5 && *(int32_t *)(t_rv_ctrl + 0x5964) == 5, "replay browse: normal fights keep every state");
    memset(&rg, 0, sizeof rg); rg.rax = 7;
    rv_click_cb(&rg);
    CHECK(rg.resume == 0 && rg.rax == 7, "replay browse: card clicks work as before in normal fights");
    *(int32_t *)(g + 0x6A0) = 8;
    rv_click_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x1401660a0) && rg.rax == 0, "replay browse: a card click does nothing in a replay");
    {
        uint64_t stk[8];
        uint8_t req[0x300];
        static const uint8_t flag_test[] = {0x80, 0x7C, 0x24, 0x60, 0x00, 0x0F, 0x85};   /* cmp byte [rsp+0x60], 0; jne */
        memset(stk, 0, sizeof stk); memset(req, 0, sizeof req);
        memset(&rg, 0, sizeof rg); rg.rax = 1; rg.rsp = (uint64_t)stk; rg.r9 = (uint64_t)req;
        rv_decide_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x1401660a0) && rg.rax == 0 && RVA(0x140162150)[0] == 0xFF, "replay browse: decide does nothing in a replay");
        CHECK(memcmp(RVA(0x140162267), flag_test, sizeof flag_test) == 0, "replay browse: ui_decide tests its 7th argument at 0x140162267");
        ((uint8_t *)stk)[0x38] = 1;
        memset(&rg, 0, sizeof rg); rg.rax = 1; rg.rsp = (uint64_t)stk; rg.r9 = (uint64_t)req;
        rv_decide_cb(&rg);
        CHECK(rg.resume == 0 && rg.rax == 1, "replay browse: a view-only zone list can be closed (decide with the view flag runs)");
        *(int32_t *)(req + 4) = 0xA;
        memset(&rg, 0, sizeof rg); rg.rsp = (uint64_t)stk; rg.r9 = (uint64_t)req;
        rv_decide_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x1401660a0), "replay browse: ... but not with a kind-0xa request (its own block runs first)");
        memset(&rg, 0, sizeof rg); rg.rsp = (uint64_t)stk; rg.r9 = 0;
        rv_decide_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x1401660a0), "replay browse: ... nor with no request");
    }
    memset(&rg, 0, sizeof rg); rg.rcx = (uint64_t)t_rv_ctrl; *(int32_t *)(t_rv_ctrl + 0x114) = 3; t_rv_ctrl[0x11C] = 0;
    rv_commit_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x1401660a0) && *(int32_t *)(t_rv_ctrl + 0x114) == 1 && t_rv_ctrl[0x11C] == 1,
          "replay browse: commit goes back to browsing");
    {   /* v10.6.58: option menu in a replay = display toggles only; rear-guard lists */
        int m0 = rp_mode, sk = rp_seek_kind, rw = rp_rewinding, fx = rp_fx_off, mo = rv_menu_ok;
        static const uint8_t opened[] = {0xFF, 0x25, 0x00, 0x00, 0x00, 0x00};
        rp_mode = RP_PLAYING; rp_seek_kind = rp_rewinding = rp_fx_off = 0; rv_menu_ok = 1;
        *(int32_t *)(g + 0x33E0) = 3; t_rv_online = 1;
        CHECK(rv_option_allowed() == 1, "replay browse v10.6.58: the option menu opens in a replay (the lesson check is not asked)");
        *(int32_t *)(g + 0x33E0) = 0;
        CHECK(rv_option_allowed() == 0, "replay browse: ... not at +0x33e0 == 0 (as the game)");
        *(int32_t *)(g + 0x33E0) = 3; rp_seek_kind = 2;
        CHECK(rv_option_allowed() == 0, "replay browse: ... not during a seek (cut-ins / VFX / voice are held off then)");
        rp_seek_kind = 0; rp_rewinding = 1;
        CHECK(rv_option_allowed() == 0, "replay browse: ... nor during a restart");
        rp_rewinding = 0; rp_fx_off = 1;
        CHECK(rv_option_allowed() == 0, "replay browse: ... nor while the toggles are held off");
        rp_fx_off = 0; rp_mode = RP_DONE;
        CHECK(rv_option_allowed() == 0, "replay browse: ... nor after the fight");
        rp_mode = RP_PLAYING; rv_menu_ok = 0;
        CHECK(rv_option_allowed() == 0, "replay browse: ... nor without the Final Turn / Concede switch-off hook");
        rv_menu_ok = 1; t_rv_online = 0;
        memset(g + 0x258, 1, 7);
        memset(&rg, 0, sizeof rg); rv_menu_open_cb(&rg);
        CHECK(g[0x258] == 0 && g[0x25E] == 0 && g[0x259] == 1 && g[0x25A] == 1 && g[0x25B] == 1 && g[0x25C] == 1 && g[0x25D] == 1 &&
              rg.resume == 0, "replay browse v10.6.58: the menu opens with Final Turn and Concede off, the 5 toggles untouched");
        *(int32_t *)(g + 0x6A0) = 2; memset(g + 0x258, 1, 7); rv_menu_open_cb(&rg);
        CHECK(g[0x258] == 1 && g[0x25E] == 1, "replay browse: ... and as the game opens it in a normal fight");
        memset(&rg, 0, sizeof rg); rv_rc_list_cb(&rg);
        CHECK(rg.resume == 0, "replay browse: rear-guard lists ask IsUser as before in a normal fight");
        *(int32_t *)(g + 0x6A0) = 8; rv_rc_list_cb(&rg);
        CHECK(rg.resume == (uint64_t)RVA(0x14015e53d), "replay browse v10.6.58: a rear-guard's list (originalDress) skips the IsUser test in a replay");
        CHECK(memcmp(RVA(0x14015e4f5), opened, sizeof opened) == 0 && memcmp(RVA(0x14016a86b), opened, sizeof opened) == 0,
              "replay browse v10.6.58: rear-guard list and option menu open hooks are installed");
        CHECK(memcmp(RVA(0x1401b7489), "\x80\xB8\x5E\x02\x00\x00\x00", 7) == 0 && memcmp(RVA(0x1401b7450), "\x44\x38\x88\x58\x02\x00\x00", 7) == 0,
              "replay browse: the option menu's input tests +0x25e (Concede) and +0x258 (Final Turn) where expected");
        memset(g + 0x258, 0, 7); *(int32_t *)(g + 0x33E0) = 0;
        rp_mode = m0; rp_seek_kind = sk; rp_rewinding = rw; rp_fx_off = fx; rv_menu_ok = mo;
    }
    *(int32_t *)(g + 0x6A0) = 2; *(int32_t *)(g + 0x33E0) = 1; t_rv_online = 0;
    CHECK(rv_option_allowed() == 1, "replay browse: option menu as before in a normal fight");
    t_rv_online = 1;
    CHECK(rv_option_allowed() == 0, "replay browse: ... and as before refused when the game's check says so");
    t_rv_online = 0; *(int32_t *)(g + 0x33E0) = 0;
    CHECK(rv_option_allowed() == 0, "replay browse: ... and as before refused at +0x33e0 == 0");
    rv_ctrl_get = gg; rv_cursor_set = cs; rv_sau_orig = so; rv_online_check = oc; rv_hooked = hk;
    *(int32_t *)(g + 0x6A0) = 0; *(int32_t *)(g + 0x33E0) = 3;
    g_test_game = gs;
}

/* v10.6.274: the playback bar folds into its tab and opens again: click, U, pad key 4 (through padnav.c's frame) */
static int t_rpb_ret = -9;
static int t_rpb_handler(void) { t_rpb_ret = rp_pad_bar(); return t_rpb_ret; }
static void t_rpb_frame(uint32_t held) { pn_t_held = held; pn_frame(); }

static void self_test_replay_bar(void)
{
    static const float tab[4] = {1700, 14, 1904, 58}, play[4] = {1300, 22, 1362, 78}, fold[4] = {1848, 22, 1894, 78};
    uint8_t lock = 0, *gs = g_test_game;
    int mode0 = rp_mode, ov0 = rp_overlay, nh0 = pn_nh;
    uint32_t prev0 = pn_prev;
    char h0[sizeof pn_h];
    memcpy(h0, pn_h, sizeof pn_h);
    g_test_game = t_rp_game; rp_mode = RP_PLAYING; rp_overlay = 1; rp_bar_hidden = 0; rp_padbar = 0;
    CHECK(rp_bar_visible(), "replay bar: shown while a replay plays (test set-up)");
    rp_click(RP_HIT_HIDE);
    CHECK(rp_bar_hidden == 1, "replay bar: its fold button folds it into the small tab");
    rp_click(RP_HIT_HIDE);
    CHECK(rp_bar_hidden == 0, "replay bar: a click on the tab opens it again");
    CHECK(rp_hide_key('U', 0) && rp_bar_hidden == 1, "replay bar: U folds it");
    CHECK(rp_hide_key('U', 1 << 30) && rp_bar_hidden == 1, "replay bar: U held down (auto-repeat) is swallowed, no flicker");
    CHECK(rp_hide_key('U', 0) && rp_bar_hidden == 0, "replay bar: U opens it again");
    CHECK(!rp_hide_key('P', 0) && rp_bar_hidden == 0, "replay bar: the other keys are left to the bar's own keys");
    CHECK(RP_HIT_HIDE > RP_HIT_RESULT && RP_HIT_HIDE < RP_HITS, "replay bar: the fold button's id after the older ones");

    /* the pad: key 4 opens the folded bar + takes the pad, the pointer starts once the open bar is drawn, the fold
       button folds it and gives the pad back; a fold by the mouse / U also gives it back */
    pn_t_on = 1; pn_t_lock = &lock; pn_t_dev = 0; pn_prev = 0; pn_owners = 0; pn_lock_own = 0;
    pn_hold_frames = 0; pn_hold_until = 0; pn_ptr_off();
    pn_nh = 0;
    pn_add("t replay bar", 1, t_rpb_handler);
    rp_bar_hidden = 1; rp_bar_drawn = 0;
    memset(rp_rect, 0, sizeof rp_rect);
    memcpy(rp_rect[RP_HIT_HIDE], tab, sizeof tab);
    t_rpb_frame(0);
    t_rpb_frame(PN_K4);
    CHECK(t_rpb_ret == 0 && rp_bar_hidden == 1, "replay bar: pad key 4 pressed (not released yet): nothing");
    t_rpb_frame(0);
    CHECK(t_rpb_ret == 1 && rp_padbar && rp_bar_hidden == 0, "replay bar: pad key 4 opens the folded bar and gives it the pad");
    CHECK(pn_ptr_id < 0, "replay bar: ... the pointer waits for the open bar's buttons (not on the tab's box)");
    rp_bar_drawn = 1;
    memcpy(rp_rect[RP_HIT_PLAY], play, sizeof play);
    memcpy(rp_rect[RP_HIT_HIDE], fold, sizeof fold);
    t_rpb_frame(0);
    CHECK(pn_ptr_id == RP_HIT_PLAY, "replay bar: ... then starts on play / pause");
    t_rpb_frame(PN_RIGHT);
    CHECK(pn_ptr_id == RP_HIT_HIDE, "replay bar: right reaches the fold button at the end");
    t_rpb_frame(PN_DECIDE);
    t_rpb_frame(0);
    CHECK(rp_bar_hidden == 1 && !rp_padbar && pn_ptr_id < 0, "replay bar: Decide on it folds the bar, the pad goes back to the field");
    rp_bar_drawn = 0;
    memset(rp_rect, 0, sizeof rp_rect);
    memcpy(rp_rect[RP_HIT_HIDE], tab, sizeof tab);
    t_rpb_frame(PN_K4);
    t_rpb_frame(0);
    CHECK(rp_padbar && rp_bar_hidden == 0, "replay bar: key 4 opens it again");
    rp_bar_toggle();                            /* U / a click on the fold button while the bar has the pad */
    t_rpb_frame(0);
    CHECK(!rp_padbar && t_rpb_ret == 0 && pn_ptr_id < 0, "replay bar: folded by U / the mouse: the pad goes back to the field too");

    pn_t_on = 0; pn_t_lock = NULL; pn_t_dev = -1; pn_t_held = 0; pn_prev = prev0; pn_live = 0;
    pn_lock_own = 0; pn_hold_frames = 0; pn_hold_until = 0; pn_owners = 0; pn_ptr_off();
    pn_nh = nh0;
    memcpy(pn_h, h0, sizeof pn_h);
    rp_padbar = 0; rp_bar_hidden = 0; rp_bar_drawn = 0;
    memset(rp_rect, 0, sizeof rp_rect);
    g_test_game = gs; rp_mode = mode0; rp_overlay = ov0;
}

/* v10.6.363: a recording that ends with a concede made while nothing was asked (two request-kind-0 decisions,
   command 0x1f, then END) or with a watch's disconnect ending (kind 0, command 0x20); the playback reaches the end */
static size_t t_rp_k0_ev(uint8_t *buf, size_t pos, uint32_t *off, int *n, uint16_t type, const void *pay, uint16_t size)
{
    RpEvHead h;
    h.type = type; h.size = size;
    off[(*n)++] = (uint32_t)pos;
    memcpy(buf + pos, &h, sizeof h);
    memcpy(buf + pos + sizeof h, pay, size);
    return pos + sizeof h + size;
}

static size_t t_rp_k0_dec(uint8_t *buf, size_t pos, uint32_t *off, int *n, uint16_t slot, int32_t kind, uint8_t cmd)
{
    RpDecision d;
    memset(&d, 0, sizeof d);
    d.slot = d.side = slot;
    d.req_kind = kind;
    d.gv_len = 0xC;
    d.gv[0] = 'G'; d.gv[1] = 'V'; d.gv[4] = cmd; d.gv[0xA] = (uint8_t)kind;
    return t_rp_k0_ev(buf, pos, off, n, RP_EV_DECISION, &d, (uint16_t)(RP_DEC_FIXED + d.gv_len));
}

/* events: a kind-7 decision of seat 0 (end of the main phase), then `k0` kind-0 decisions of seat `who` with
   command `cmd`, then END (outcome, reason, lost flags) */
static void t_rp_k0_load(uint8_t *buf, uint32_t *off, uint16_t who, int k0, uint8_t cmd, int32_t outcome, uint16_t reason, int l0, int l1)
{
    RpEnd e;
    size_t pos = 0;
    int n = 0, k;
    pos = t_rp_k0_dec(buf, pos, off, &n, 0, 7, 0x1E);
    for (k = 0; k < k0; k++) pos = t_rp_k0_dec(buf, pos, off, &n, who, 0, cmd);
    memset(&e, 0, sizeof e);
    e.outcome = outcome; e.reason = reason; e.lost[0] = (uint8_t)l0; e.lost[1] = (uint8_t)l1; e.turns = 3;
    pos = t_rp_k0_ev(buf, pos, off, &n, RP_EV_END, &e, sizeof e);
    memset(&rp, 0, sizeof rp);
    rp.buf = buf; rp.size = pos; rp.off = off; rp.n = n; rp.decisions = 1 + k0;
    rp.has_end = 1; rp.end = e;
    rp_cur = rp_done = 0;
    rp_eof = rp_stuck = rp_end_applied = rp_stop = 0;
    rp_mismatch = 1;                            /* the fake fighters' check hashes are not the point here */
    t_rp_fighters[0][0x99E0] = 0; t_rp_fighters[1][0x99E0] = 0;
    *(uint16_t *)(t_rp_game + 0x33CE) = 0;
}

static void t_rp_kind0(uint8_t *think0, uint8_t *think1)
{
    static uint8_t buf[1024];
    static uint32_t off[8];
    RpReplay keep = rp;
    int cur0 = rp_cur, done0 = rp_done, mode0 = rp_mode, eof0 = rp_eof, stuck0 = rp_stuck, mism0 = rp_mismatch, end0 = rp_end_applied;
    int p0 = rp_paused, seek0 = rp_seek_kind;
    int32_t k0 = *(int32_t *)(think0 + 0x278), k1 = *(int32_t *)(think1 + 0x278);
    rp_mode = RP_PLAYING; rp_paused = 0; rp_seek_kind = 0;

    /* concede while the other seat is asked: before 363 seat 1 waited for ever behind seat 0's kind-0 decision */
    t_rp_k0_load(buf, off, 0, 2, 0x1F, 1, 14, 1, 0);
    *(int32_t *)(think0 + 0x278) = 7; *(int32_t *)(think1 + 0x278) = 9;
    CHECK(rp_net_poll(think0) == 1 && rp_done == 1, "replay concede (363): the decision before the concede is handed out");
    CHECK(rp_net_poll(think1) == 0 && t_rp_fighters[0][0x99E0] == 1 && !t_rp_fighters[1][0x99E0] && rp_done == 2 &&
          *(uint16_t *)(t_rp_game + 0x33CE) == 14 && !rp_stuck && !rp_end_applied,
          "replay concede (363): seat 1 asked, seat 0's kind-0 concede taken: seat 0 loses with the recorded reason");
    CHECK(rp_net_poll(think1) == 0 && rp_done == 3 && rp_done == rp.decisions && rp_eof && rp_end_applied &&
          t_rp_fighters[0][0x99E0] == 1 && !t_rp_fighters[1][0x99E0] && !rp_stuck,
          "replay concede (363): the second kind-0 decision taken, END applied as recorded: N of N decisions");

    /* concede while the same seat is asked something else: before 363 "out of sync (asked 16, recorded 0)" */
    t_rp_k0_load(buf, off, 0, 2, 0x1F, 1, 14, 1, 0);
    rp_cur = 1; rp_done = 1;
    *(int32_t *)(think0 + 0x278) = 16;
    CHECK(rp_net_poll(think0) == 0 && !rp_stuck && t_rp_fighters[0][0x99E0] == 1 && rp_done == 2,
          "replay concede (363): seat 0 asked kind 16, its kind-0 concede ends it instead of 'out of sync'");

    /* no request open at all: the menu tick takes it; paused waits; one event a frame */
    t_rp_k0_load(buf, off, 0, 2, 0x1F, 1, 14, 1, 0);
    rp_cur = 1; rp_done = 1; rp_paused = 1;
    rp_tick(t_rp_game);
    CHECK(!t_rp_fighters[0][0x99E0] && rp_cur == 1, "replay concede (363): paused, the concede waits");
    rp_paused = 0;
    rp_tick(t_rp_game);
    CHECK(t_rp_fighters[0][0x99E0] == 1 && rp_cur == 2 && !rp_end_applied, "replay concede (363): the menu tick takes the concede, no request needed");
    rp_tick(t_rp_game);
    CHECK(rp_cur == 3 && rp_done == 3 && rp_end_applied && rp_eof, "replay concede (363): the next tick takes the second one, END applied");

    /* a concede by seat 1 (an opponent's, in a Ranked recording) */
    t_rp_k0_load(buf, off, 1, 2, 0x1F, 2, 14, 0, 1);
    rp_cur = 1; rp_done = 1;
    rp_tick(t_rp_game);
    CHECK(t_rp_fighters[1][0x99E0] == 1 && !t_rp_fighters[0][0x99E0], "replay concede (363): seat 1's kind-0 concede ends seat 1");

    /* a watch's disconnect ending (kind 0, command 0x20): passed over, END applied at once */
    t_rp_k0_load(buf, off, 0, 1, 0x20, 2, 5, 0, 1);
    rp_cur = 1; rp_done = 1;
    rp_tick(t_rp_game);
    CHECK(!t_rp_fighters[0][0x99E0] && t_rp_fighters[1][0x99E0] == 1 && *(uint16_t *)(t_rp_game + 0x33CE) == 5 &&
          rp_end_applied && rp_done == 2 && rp_cur == 2,
          "replay concede (363): a kind-0 command 0x20 is passed over and the recorded disconnect ending applied");

    /* a kind-0 decision is never handed out to a request, and ordinary decisions are untouched */
    t_rp_k0_load(buf, off, 0, 1, 0x1F, 1, 14, 1, 0);
    *(int32_t *)(think0 + 0x278) = 7;
    rp_tick(t_rp_game);
    CHECK(rp_cur == 0 && !t_rp_fighters[0][0x99E0], "replay concede (363): the tick leaves an ordinary decision for its request");

    rp = keep;
    rp_cur = cur0; rp_done = done0; rp_mode = mode0; rp_eof = eof0; rp_stuck = stuck0; rp_mismatch = mism0; rp_end_applied = end0;
    rp_paused = p0; rp_seek_kind = seek0;
    *(int32_t *)(think0 + 0x278) = k0; *(int32_t *)(think1 + 0x278) = k1;
}

static void self_test_replay(void)
{
    char dir[MAX_PATH], pat[MAX_PATH], why[160];
    uint8_t *cards0, *cards1, *think0, *think1, *menu, *param;
    RpGvFn gw = rp_gv_write, gr = rp_gv_read;
    RpThinkFighterFn tf = rp_think_fighter;
    RpFighterOfFn fo = rp_fighter_of;
    RpFromFlatFn ff = rp_from_flat;
    RpGameBoolFn on = rp_online;
    RpIdFn dk = rp_dskill_ok;
    RpFadeFn fd = rp_fade_out;
    RpOptionsFn op = rp_options;
    RpSetupFn so = rp_setup_orig;
    RpGameFn fl = rp_flow_orig;
    RpThinkFn dl = rp_deliver_orig;
    Regs regs;
    WIN32_FIND_DATAA fdata;
    HANDLE h;
    int k, files = 0;
    elog("replay self test");
    CHECK(rp_hooked, "replay: hooks installed (setup, flow, deliver, net poll, set lost, end, menu, launch)");
    CHECK(rp_overlay, "replay: REPLAYS overlay shares the deck filter renderer");
    CHECK(RVA(0x14016e8b0)[0] == 0xFF && RVA(0x14016f0e0)[0] == 0xFF && RVA(0x14014a8c0)[0] == 0xFF &&
          RVA(0x14014a880)[0] == 0xFF && RVA(0x140136720)[0] == 0xFF && RVA(0x1402d4c9c)[0] == 0xFF &&
          RVA(0x1401eb7d0)[0] == 0xFF && RVA(0x1401ecbb6)[0] == 0xFF, "replay: 8 sites patched");
    CHECK(rp_handicap_orig && RVA(0x140136050)[0] == 0xFF && rp_rig_ask_orig && RVA(0x14014a2c0)[0] == 0xFF,
          "replay: trigger handicap (v10.6.94) and story trigger check (v10.6.99) sites patched");
    CHECK(sizeof(RpHeader) == 4 + 12 + 8 + 12 + 8 + 16 + 4 + 8 + 72 + 8 + 64 + 2 * RP_FLAT && RP_DEC_FIXED == 46 &&
          sizeof(RpLoss) == 8 && sizeof(RpEnd) == 12, "replay: file layout sizes");

    /* scratch folder, fake fight */
    GetTempPathA(MAX_PATH, dir);
    strcat_s(dir, MAX_PATH, "vgdd2_replay_selftest\\");
    rp_make_folder(dir);
    _snprintf_s(pat, MAX_PATH, _TRUNCATE, "%s*.vgr", dir);
    h = FindFirstFileA(pat, &fdata);
    if (h != INVALID_HANDLE_VALUE) {
        do { char p[MAX_PATH]; _snprintf_s(p, MAX_PATH, _TRUNCATE, "%s%s", dir, fdata.cFileName); DeleteFileA(p); } while (FindNextFileA(h, &fdata));
        FindClose(h);
    }
    strcpy_s(g_rp_test_dir, MAX_PATH, dir);
    cards0 = (uint8_t *)calloc(60, 0xE8); cards1 = (uint8_t *)calloc(60, 0xE8);
    t_rp_fighters[0] = (uint8_t *)malloc(0x9AA0); t_rp_fighters[1] = (uint8_t *)malloc(0x9AA0);
    think0 = (uint8_t *)calloc(1, 0x380); think1 = (uint8_t *)calloc(1, 0x380);
    menu = (uint8_t *)calloc(1, 0x25720); param = (uint8_t *)calloc(1, 0x678);
    if (!cards0 || !cards1 || !t_rp_fighters[0] || !t_rp_fighters[1] || !think0 || !think1 || !menu || !param) {
        CHECK(0, "replay: scratch memory");
        free(cards0); free(cards1); free(t_rp_fighters[0]); free(t_rp_fighters[1]); free(think0); free(think1); free(menu); free(param);
        t_rp_fighters[0] = t_rp_fighters[1] = NULL;
        g_rp_test_dir[0] = 0;
        return;
    }
    t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);
    t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
    memset(t_rp_game, 0, sizeof t_rp_game);
    g_test_game = t_rp_game;
    *(int32_t *)(t_rp_game + 0x6A0) = 0;  *(int32_t *)(t_rp_game + 0x6A4) = 2;
    *(int32_t *)(t_rp_game + 0x33D0) = 0; *(int32_t *)(t_rp_game + 0x33D4) = 300;
    *(int32_t *)(t_rp_game + 0x33DC) = 1; *(int32_t *)(t_rp_game + 0x33E0) = 3;
    for (k = 0; k < 2; k++) {
        uint8_t *fl0 = t_rp_game + 0x2D54 + k * RP_FLAT;
        *(int32_t *)fl0 = k;                      /* side */
        *(int32_t *)(fl0 + 4) = k;                /* User / AI */
        *(int32_t *)(fl0 + 0x2B4) = k ? 0 : 7;    /* a D Skill on slot 0 (kind 0: not in effect) */
        fl0[0x10] = (uint8_t)(0x40 + k);
    }
    *(uint16_t *)(think0 + 0x280) = 0; *(uint16_t *)(think1 + 0x280) = 1;
    for (k = 0; k < 2; k++) *(void **)(t_rp_game + 0x690 + k * 8) = t_rp_game + 0x620 + k * 0x38;   /* side -> slot handle */
    rp_gv_write = t_rp_gv_write; rp_gv_read = t_rp_gv_read; rp_think_fighter = t_rp_think_fighter;
    rp_fighter_of = t_rp_fighter_of; rp_from_flat = t_rp_from_flat; rp_online = t_rp_online;
    rp_dskill_ok = t_rp_dskill_ok; rp_fade_out = t_rp_fade; rp_options = t_rp_options; rp_setup_orig = t_rp_setup;
    rp_flow_orig = NULL; rp_deliver_orig = NULL;
    rp_reset("self test");

    /* record: setup (kind 0, option 9 = EASY), flow, 3 decisions, a surrender outside a decision, end */
    t_rp_opts[9] = 1; t_rp_setup_ret = 1;
    g_dl_used[0].turn = 5; g_dl_pending = (void *)0x1; g_mk_pending = (uint8_t *)0x1;
    CHECK(rp_setup_hook(t_rp_game, param) == 1 && rp_out != NULL, "replay: a CPU fight starts a recording");
    CHECK(g_dl_used[0].turn == 0 && g_dl_pending == NULL && g_mk_pending == NULL, "replay: fight setup resets the D-Legion records and a pending Bomb event");
    rp_flow(t_rp_game);
    *(int32_t *)(think0 + 0x278) = 3; *(int32_t *)(think0 + 0x128 + 0xC) = 3; *(uint32_t *)(think0 + 0x128 + 0x40) = 0xAA;
    rp_record_decision(think0);
    *(int32_t *)(think1 + 0x278) = 3; *(int32_t *)(think1 + 0x128 + 0xC) = 3; *(uint32_t *)(think1 + 0x128 + 0x40) = 0xBB;
    *(uint32_t *)(t_rp_fighters[1] + 0xA1C) = 0xDEAD;          /* stream A moved (e.g. by the select UI) */
    rp_record_decision(think1);
    *(uint16_t *)(cards0 + 0x20) = 9;                          /* a card moved */
    *(int32_t *)(think0 + 0x278) = 6; *(int32_t *)(think0 + 0x128 + 0xC) = 6; *(uint32_t *)(think0 + 0x128 + 0x40) = 0xCC;
    rp_record_decision(think0);
    rp_in_deliver = 1; rp_set_lost(t_rp_fighters[0]); rp_in_deliver = 0;
    CHECK(t_rp_fighters[0][0x99E0] == 1, "replay: set_lost replacement sets the lost flag");
    rp_record_loss(t_rp_fighters[0], 0x1400d7f26ull);         /* the judge: replays by itself */
    *(uint16_t *)(t_rp_game + 0x33CE) = 14;
    rp_record_loss(t_rp_fighters[0], 0x1401a7518ull);         /* menu surrender: recorded */
    *(int32_t *)(t_rp_game + 0x33DC) = 4;
    regs.rsi = 1;
    rp_fight_end_cb(&regs);
    CHECK(rp_out == NULL, "replay: fight end closes the file");
    CHECK(rp_loss_external(0x1401a7518ull) && rp_loss_external(0x140171c11ull) && !rp_loss_external(0x1400d7f26ull) &&
          !rp_loss_external(0x1400e017aull), "replay: loss sites (surrender / resign recorded, judge / janken not)");

    /* the file: found by the scan, parsed back */
    rp_scan();
    CHECK(rp_list_n == 1 && strstr(rp_list[0].path, "_CPU.vgr") && strstr(rp_list[0].line1, "CPU FIGHT") &&
          strcmp(rp_list[0].result, "LOSE") == 0 && strstr(rp_list[0].line2, "You vs CPU") &&
          strstr(rp_list[0].line2, "4 turns, 3 decisions") && rp_list[0].ok,
          "replay: the scan lists it (CPU FIGHT, LOSE, You vs CPU, 4 turns, 3 decisions, playable)");
    {
        RpReplay r;
        int ok = rp_load(rp_list_n ? rp_list[0].path : "", &r, why, sizeof why);
        const RpDecision *d1 = ok && r.n > 2 ? (const RpDecision *)(rp_ev(&r, 2) + 1) : NULL;
        CHECK(ok && r.n == 6 && r.first_flow && r.decisions == 3 && r.has_end && r.end.outcome == 1 && r.end.reason == 14 &&
              r.end.turns == 4 && r.end.lost[0] == 1, "replay: events FLOW, 3 DECISION, LOSS, END read back");
        CHECK(ok && r.h.kind == 0 && r.h.regulation == 2 && r.h.handicap == 1 && r.h.option9 == 1 && r.h.dskill[0] == 0 &&
              r.h.rng[1][0] == 222 && r.h.flat[1][0x10] == 0x41 && r.h.cards[0] != 0, "replay: header (kind, handicap, D Skill off in kind 0, RNG, records)");
        CHECK(d1 && d1->slot == 1 && d1->req_kind == 3 && d1->rng[0] == 0xDEAD && d1->gv_len == 0x10 && d1->gv[0xA] == 3 &&
              *(const uint32_t *)(d1->gv + 0xC) == 0xBB, "replay: decision 2 (slot, kind, RNG, trimmed GV)");
        CHECK(ok && rp_ev(&r, 4)->type == RP_EV_LOSS && ((const RpLoss *)(rp_ev(&r, 4) + 1))->slot == 0 &&
              ((const RpLoss *)(rp_ev(&r, 4) + 1))->site == 0x01a7518u, "replay: the surrender recorded as LOSS of slot 0");
        if (ok) rp_free(&r);
    }

    /* other card data (lobby tag) or another exe: not playable */
    {
        RpReplay r;
        int ok = rp_list_n > 0 && rp_load(rp_list[0].path, &r, why, sizeof why);
        if (ok) {
            strcpy_s(r.h.tag, sizeof r.h.tag, "dd2fan.00");
            ok = rp_playable(&r, why, sizeof why) == 2 && strstr(why, "card data dd2fan.00") != NULL;
            rp_tag(r.h.tag);
            r.h.exe_stamp ^= 1;
            ok = ok && !rp_playable(&r, why, sizeof why);
            rp_free(&r);
        }
        CHECK(ok, "replay: other card data -> plays with a warning; another game version -> can't play");
        if (rp_list_n > 0 && rp_load(rp_list[0].path, &r, why, sizeof why)) {
            void *saved_cd = *(void **)RVA(0x140bfd220);
            RpHasIdFn hi = rp_has_id;
            DWORD old;
            *(uint32_t *)(r.h.flat[1] + 0x10 + 4 * 3) = 0x80000000u | 4242;   /* a flagged id in the main deck */
            rp_has_id = t_rp_has_id;
            VirtualProtect(RVA(0x140bfd220), 8, PAGE_READWRITE, &old);
            *(void **)RVA(0x140bfd220) = (void *)0x1;                       /* "card data loaded" */
            t_rp_missing_id = 4242;
            ok = !rp_playable(&r, why, sizeof why) && strstr(why, "does not have (id 4242)") != NULL;
            t_rp_missing_id = 7;
            ok = ok && rp_playable(&r, why, sizeof why) == 1;
            *(void **)RVA(0x140bfd220) = saved_cd;
            rp_has_id = hi;
            rp_free(&r);
            CHECK(ok, "replay: a deck card this game does not have -> can't play");
        }
    }
    /* playback: launch from a fake CPU FIGHT menu */
    *(int32_t *)(menu + 0x24F24) = 3; *(int32_t *)(menu + 0x4CA0) = -1; *(int32_t *)(menu + 0x4C9C) = -1;
    *(int32_t *)(menu + 0x254BC) = 7; *(uint8_t *)(menu + 0x108) = 1; *(int32_t *)(menu + 0x128) = 5;
    g_test_game = NULL;                                       /* menu idle: no fight running */
    InterlockedExchange(&rp_watch_req, 0);
    CHECK(rp_menu_frame(menu) == 0 && rp_mode == RP_ARMED && t_rp_fade_kind == 1 && *(int32_t *)(menu + 0x11C) == 8 &&
          *(uint8_t *)(menu + 0x124) == 1, "replay: WATCH arms it, fades out, asks the menu for state 8");
    CHECK(*(int32_t *)(menu + 0x4CA0) == 0 && *(int32_t *)(menu + 0x254BC) == 0, "replay: CPU index / variant made valid");
    g_test_game = t_rp_game;
    memset(&regs, 0, sizeof regs);
    regs.rsi = (uint64_t)menu; regs.rbp = (uint64_t)(param - 0x400);
    *(int32_t *)(param + 0x4D0) = 0; *(uint64_t *)(param + 0x518) = 0x1234;
    t_rp_flat_calls = 0;
    rp_launch_cb(&regs);
    CHECK(rp_mode == RP_LAUNCHING && *(int32_t *)(param + 0x4D0) == 8 && *(uint64_t *)(param + 0x518) == 0 &&
          *(int32_t *)(param + 0x524) == 2 && t_rp_flat_calls == 2 && *(int32_t *)(t_rp_flat_seen[0] + 4) == 2 &&
          *(int32_t *)(t_rp_flat_seen[1] + 4) == 2 && *(int32_t *)(t_rp_flat_seen[0] + 0x2B4) == 0 && t_rp_flat_seen[1][0x10] == 0x41,
          "replay: CPU setup replaced (kind 8, no hub, both records Net, D Skill as in effect)");
    /* setup: the handicap option forced for the call, then the fighters checked */
    t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);
    t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
    t_rp_opts[9] = 2; t_rp_opt9_seen = 0xFF;
    *(int32_t *)(param + 0x4D0) = 8;
    *(int32_t *)(t_rp_game + 0x33DC) = 1; *(uint16_t *)(t_rp_game + 0x33CE) = 0;   /* the fight starts again */
    CHECK(rp_setup_hook(t_rp_game, param) == 1 && t_rp_opt9_seen == 0 && t_rp_opts[9] == 2 && rp_mode == RP_PLAYING &&
          !rp_mismatch && rp_out == NULL, "replay: setup forces the recorded handicap, matches, plays, records nothing");
    {   /* v10.6.94: the trigger handicap answers from the recording while a replay fight (kind 8) runs */
        RpHandicapFn ho = rp_handicap_orig;
        int32_t kind0 = *(int32_t *)(t_rp_game + 0x6A0), ty = *(int32_t *)(rp.h.flat[1] + 4), ai = *(int32_t *)(rp.h.flat[1] + 8);
        int32_t s0 = *(int32_t *)rp.h.flat[0], s1 = *(int32_t *)rp.h.flat[1];
        uint8_t o9 = rp.h.option9, stray[8] = {0};
        rp_handicap_orig = t_rp_handicap; t_rp_handicap_calls = 0;
        *(int32_t *)rp.h.flat[0] = 0; *(int32_t *)rp.h.flat[1] = 1;
        *(int32_t *)(t_rp_game + 0x6A0) = 8;
        *(int32_t *)(rp.h.flat[1] + 4) = 1; *(int32_t *)(rp.h.flat[1] + 8) = 203; rp.h.option9 = 2;
        CHECK(rp_handicap_hook(t_rp_fighters[1]) == 1 && rp_handicap_hook(t_rp_fighters[0]) == 0 && t_rp_handicap_calls == 0,
              "replay: an EASY deck's AI (script ending in 3) keeps its rigged trigger checks, the player has none");
        *(int32_t *)(rp.h.flat[1] + 8) = 1610;
        CHECK(rp_handicap_hook(t_rp_fighters[1]) == 0, "replay: another script at Difficulty 2 is not rigged");
        rp.h.option9 = 0;
        CHECK(rp_handicap_hook(t_rp_fighters[1]) == 1 && rp_handicap_hook(t_rp_fighters[0]) == 0,
              "replay: recorded Difficulty 0 rigs every AI's trigger checks");
        *(int32_t *)(rp.h.flat[1] + 4) = 2;
        CHECK(rp_handicap_hook(t_rp_fighters[1]) == 0 && rp_handicap_hook(stray) == 0 && t_rp_handicap_calls == 0,
              "replay: a recorded Net player or an unknown fighter is never rigged");
        *(int32_t *)(t_rp_game + 0x6A0) = 0;
        CHECK(rp_handicap_hook(t_rp_fighters[1]) == 7 && t_rp_handicap_calls == 1, "replay: outside a replay fight the game's own test runs");
        *(int32_t *)(t_rp_game + 0x6A0) = kind0; *(int32_t *)(rp.h.flat[1] + 4) = ty; *(int32_t *)(rp.h.flat[1] + 8) = ai;
        *(int32_t *)rp.h.flat[0] = s0; *(int32_t *)rp.h.flat[1] = s1;
        rp.h.option9 = o9; rp_handicap_orig = ho;
    }
    {   /* v10.6.99: a replay of a story kind-4 recording asks before trigger checks as kind 4 did */
        RpRigAskFn ro = rp_rig_ask_orig;
        int32_t kind0 = *(int32_t *)(t_rp_game + 0x6A0), rk = rp.h.kind;
        uint8_t onl = rp.h.online, card[0x60];
        memset(card, 0, sizeof card);
        rp_rig_ask_orig = t_rp_rig_ask; t_rp_rig_calls = 0;
        *(int32_t *)(t_rp_game + 0x6A0) = 8; rp.h.kind = 4; rp.h.online = 0;
        CHECK(rp_mode != RP_OFF && rp_rig_ask_hook(think0, card, 1) == 1 && rp_rig_ask_hook(think1, card, 3) == 1 &&
              t_rp_rig_calls == 0, "replay story: a kind-4 recording asks before every trigger check, for both players");
        *(uint32_t *)(card + 0x5C) = 1u << 6;
        CHECK(rp_rig_ask_hook(think0, card, 2) == 0 && rp_rig_ask_hook(think0, NULL, 2) == 0 && t_rp_rig_calls == 0,
              "replay story: ... not for a card with flag bit 6, nor without a card");
        rp.h.kind = 3;
        CHECK(rp_rig_ask_hook(think0, card, 1) == 7 && t_rp_rig_calls == 1, "replay story: other recordings run the game's own test");
        rp.h.kind = 4; rp.h.online = 1;
        CHECK(rp_rig_ask_hook(think0, card, 1) == 7 && t_rp_rig_calls == 2, "replay story: an online recording runs the game's own test");
        rp.h.online = 0; *(int32_t *)(t_rp_game + 0x6A0) = 4;
        CHECK(rp_rig_ask_hook(think0, card, 1) == 7 && t_rp_rig_calls == 3, "replay story: the story fight itself runs the game's own test");
        *(int32_t *)(t_rp_game + 0x6A0) = kind0; rp.h.kind = rk; rp.h.online = onl; rp_rig_ask_orig = ro;
    }
    rp_flow(t_rp_game);
    CHECK(rp_cur == 1, "replay: FLOW applied at flow start");
    /* feed: recorded order, kinds, RNG restore */
    *(int32_t *)(think0 + 0x278) = 3; *(int32_t *)(think1 + 0x278) = 3;
    *(uint32_t *)(t_rp_fighters[1] + 0xA1C) = 0;
    t_rp_gv_reads = 0;
    CHECK(rp_net_poll(think1) == 0 && t_rp_gv_reads == 0, "replay: slot 1 waits while slot 0's decision is next");
    CHECK(rp_net_poll(think0) == 1 && t_rp_gv_reads == 1 && *(uint32_t *)(t_rp_gv_last + 0xC) == 0xAA && rp_done == 1,
          "replay: slot 0 gets its decision");
    CHECK(rp_turn_first[1] == 0 && rp_turn_first[0] == -1, "replay: the first decision of turn 1 noted");
    rp_seek_start(t_rp_game, 1, 1, 0, 0);       /* step: stop when decision 2 is asked for */
    CHECK(rp_net_poll(think1) == 0 && rp_paused && !rp_seek_kind && t_rp_gv_reads == 1,
          "replay: a step stops (paused) when the next decision is asked for, before handing it out");
    CHECK(rp_net_poll(think1) == 0 && t_rp_gv_reads == 1, "replay: still paused later in the same frame -> nothing handed out");
    rp_paused = 0;
    CHECK(rp_net_poll(think1) == 1 && *(uint32_t *)(t_rp_gv_last + 0xC) == 0xBB && *(uint32_t *)(t_rp_fighters[1] + 0xA1C) == 0xDEAD,
          "replay: slot 1 gets its decision, its RNG restored");
    CHECK(!rp_mismatch, "replay: no difference reported while the fight matches");
    *(int32_t *)(think0 + 0x278) = 5;
    CHECK(rp_net_poll(think0) == 0 && rp_stuck, "replay: a different request kind stops feeding (out of sync)");
    *(int32_t *)(think0 + 0x278) = 6; rp_stuck = 0;
    CHECK(rp_net_poll(think0) == 1 && rp_mismatch, "replay: decision 3 handed out; the moved card is reported once");
    t_rp_fighters[0][0x99E0] = 0;
    *(int32_t *)(menu + 0x118) = 11; *(uint8_t *)(menu + 0x124) = 0;    /* the menu waits for the fight */
    rp_menu_frame(menu);
    CHECK(t_rp_fighters[0][0x99E0] == 1 && *(uint16_t *)(t_rp_game + 0x33CE) == 14 && rp_cur == 5,
          "replay: the recorded surrender ends slot 0 (menu tick, no request needed) with the recorded reason");
    t_rp_fighters[0][0x99E0] = 0; t_rp_fighters[1][0x99E0] = 0; *(uint16_t *)(t_rp_game + 0x33CE) = 0;
    CHECK(rp_net_poll(think1) == 0 && rp_eof && t_rp_fighters[0][0x99E0] == 1 && !t_rp_fighters[1][0x99E0] &&
          *(uint16_t *)(t_rp_game + 0x33CE) == 14, "replay: a request after the last decision ends the fight as recorded");
    rp_stop = 1; t_rp_fighters[0][0x99E0] = 0; t_rp_fighters[1][0x99E0] = 0;
    CHECK(rp_net_poll(think1) == 0 && t_rp_fighters[0][0x99E0] == 1 && t_rp_fighters[1][0x99E0] == 1 &&
          *(uint16_t *)(t_rp_game + 0x33CE) == 15 && !rp_stop, "replay: STOP = both lost, a draw");
    rp_stop = 1; t_rp_fighters[0][0x99E0] = 0; t_rp_fighters[1][0x99E0] = 0;
    rp_menu_frame(menu);
    CHECK(t_rp_fighters[0][0x99E0] == 1 && t_rp_fighters[1][0x99E0] == 1 && !rp_stop,
          "replay: STOP also works with no request open (menu tick)");
    t_rp_kind0(think0, think1);                 /* v10.6.363 */
    regs.rsi = 0;
    rp_fight_end_cb(&regs);
    CHECK(rp_mode == RP_DONE && rp_out == NULL, "replay: fight end during a replay writes nothing");
    *(int32_t *)(menu + 0x118) = 0; *(uint8_t *)(menu + 0x124) = 0;
    rp_menu_frame(menu);
    CHECK(rp_mode == RP_OFF, "replay: back on the CPU FIGHT screen = off");
    {   /* v10.6.324: a crest / token made as another printing than when it was recorded (art picks) is no difference */
        RpPrintingsFn pf = rp_art_printings;
        uint32_t want;
        uint8_t online0 = rp.h.online;
        int ok;
        rp_art_printings = t_rp_printings;
        t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);
        t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
        InterlockedExchange(&rp_watch_req, 0);
        g_test_game = NULL; rp_menu_frame(menu); g_test_game = t_rp_game;
        regs.rsi = (uint64_t)menu; regs.rbp = (uint64_t)(param - 0x400);
        rp_launch_cb(&regs);
        memset(rp_art, 0, sizeof rp_art);
        *(uint32_t *)(cards0 + 54 * 0xE8 + 0x18) = 7002;       /* the recorder's pick (uid 54: outside the decks) */
        want = rp_cards_hash(t_rp_fighters[0]);
        *(uint32_t *)(cards0 + 54 * 0xE8 + 0x18) = 1054;       /* made today as the base printing */
        rp.h.cards[0] = want;
        CHECK(rp_mode == RP_LAUNCHING && rp_setup_hook(t_rp_game, param) == 1 && rp_mode == RP_PLAYING && !rp_bad_setup &&
              !rp_stop && !rp_mismatch && rp_art[0].n == 1 && rp_art[0].from[0] == 1054 && rp_art[0].to[0] == 7002 &&
              rp_art[1].n == 0 && rp_cards_hash(t_rp_fighters[0]) == want,
              "replay: a crest / token of another printing than recorded (art pick) is found; the replay plays on");
        rp.h.online = 1;
        ok = rp_replay_of_online() && rp_eg_base_ids();
        rp.h.online = 0;
        ok = ok && !rp_replay_of_online();
        CHECK(ok, "replay: a replay of an online fight makes crests / tokens with their base ids (egalt.c), of an offline one not");
        rp_reset("self test");
        rp.h.online = 1;
        CHECK(!rp_replay_of_online() && rp_art[0].n == 0 && rp_cards_hash(t_rp_fighters[0]) != want,
              "replay: outside a replay neither (and the printings found are forgotten)");
        /* a card hash that no printing explains still stops */
        *(uint8_t *)(menu + 0x124) = 0;
        InterlockedExchange(&rp_watch_req, 0);
        g_test_game = NULL; rp_menu_frame(menu); g_test_game = t_rp_game;
        rp_launch_cb(&regs);
        rp.h.cards[0] = want ^ 0x5A5A5A5Au;
        CHECK(rp_mode == RP_LAUNCHING && rp_setup_hook(t_rp_game, param) == 1 && rp_bad_setup && rp_stop && rp_art[0].n == 0,
              "replay: cards no printing explains -> stopped as before");
        rp_reset("self test");
        rp.h.online = online0;
        rp_art_printings = pf;
        *(uint8_t *)(menu + 0x124) = 0;
    }
    /* a mismatching setup stops at once */
    InterlockedExchange(&rp_watch_req, 0);
    g_test_game = NULL; rp_menu_frame(menu); g_test_game = t_rp_game;
    regs.rsi = (uint64_t)menu; regs.rbp = (uint64_t)(param - 0x400);
    rp_launch_cb(&regs);
    *(uint32_t *)(t_rp_fighters[1] + 0xA18) = 999;
    CHECK(rp_mode == RP_LAUNCHING && rp_setup_hook(t_rp_game, param) == 1 && rp_bad_setup && rp_stop,
          "replay: other RNG / cards after setup -> stopped at the first request");
    rp_reset("self test");
    /* outside a replay the net poll is the game's own code */
    *(void **)(think0 + 0x2C0) = NULL;
    CHECK(rp_net_poll(think0) == 1, "replay: no callback -> ready (as the game)");
    {
        void *impl[1];
        impl[0] = t_rp_impl_vtbl;
        *(void **)(think0 + 0x2C0) = impl;
        t_rp_call_ret = 0;
        CHECK(rp_net_poll(think0) == 0 && t_rp_call_think == think0 && t_rp_call_cmd == think0 + 0x128,
              "replay: callback called with (&think, &command), its answer returned");
        t_rp_call_ret = 1;
        CHECK(rp_net_poll(think0) == 1, "replay: callback true -> true");
    }
    /* controls: the game loop's step count, commands, rewind, result skip */
    {
        uint8_t app[0x200];
        Regs lr;
        RpMenuLaunchFn cl = rp_cpu_launch;
        RpAliveFn ta = rp_task_alive;
        void (*ro)(uint8_t *) = rp_result_orig;
        uint8_t mgr[0x200];
        int ctl = rp_controls;
        memset(&lr, 0, sizeof lr);
        memset(app, 0, sizeof app);
        lr.rdi = (uint64_t)app;
        rp_cpu_launch = t_rp_cpu_launch; rp_task_alive = t_rp_task_alive; rp_result_orig = t_rp_result_orig;
        rp_controls = 1;
        {   /* v10.6.22: online at 60 ticks */
            uint8_t **pcl = (uint8_t **)RVA(0x140bfd240), *cl0 = *pcl, fake_cl[16];
            float *fps = (float *)(app + 0x16C);
            *fps = 120.0f; *pcl = NULL; rp_fps_saved = 0.0f; g_test_game = NULL;
            rp_online_ticks(app);
            CHECK(*fps == 120.0f && rp_fps_saved == 0.0f, "online ticks: offline keeps the configured 120");
            *pcl = fake_cl;
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && rp_fps_saved == 120.0f, "online ticks: in an online room the logic runs at 60");
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && rp_fps_saved == 120.0f, "online ticks: ... and stays there");
            *pcl = NULL;
            rp_online_ticks(app);
            CHECK(*fps == 120.0f && rp_fps_saved == 0.0f, "online ticks: back offline -> 120 again");
            *fps = 60.0f; *pcl = fake_cl;
            rp_online_ticks(app);
            CHECK(*fps == 60.0f && rp_fps_saved == 0.0f, "online ticks: a game set to 60 is left alone");
            *pcl = cl0; *fps = 0.0f; rp_fps_saved = 0.0f;
        }
        /* step counts */
        rp_reset("self test");
        g_test_game = t_rp_game;
        *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == 1, "replay controls: no replay -> the game's own step count");
        rp_mode = RP_PLAYING; rp_paused = 1; rp_speed = 4; *(int32_t *)(app + 0x158) = 3; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == 3, "replay controls: paused -> the fight runs on at 1x (decisions held, the field can be browsed)");
        rp_paused = 0; rp_speed = 4; *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == 4, "replay controls: 4x -> 4 steps a frame");
        *(int32_t *)(app + 0x158) = 5; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == 8, "replay controls: a slow frame's catch-up is capped (2 x speed)");
        rp_seek_kind = 1; rp_seek_fast = 1; *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == RP_SEEK_SPEED, "replay controls: seeking -> 16 steps a frame");
        {   /* v10.6.17 turbo seek: in the running replay fight, steps until RP_TURBO_MS are used */
            LONGLONG b = rp_turbo_budget;
            ff_lost_fn = t_rp_not_lost;             /* v10.6.92: the fake fighters' lost flags are not this test's subject */
            int32_t kind0 = *(int32_t *)(t_rp_game + 0x6A0);
            int done0 = rp_done, tg0 = rp_seek_target;
            char st[64];
            Regs sr;
            memset(&sr, 0, sizeof sr); sr.rdi = (uint64_t)app;
            CHECK(b > 0 && RVA(0x1403c87c1)[0] == 0xFF, "replay seek: the game loop's step hook is installed");
            *(int32_t *)(t_rp_game + 0x6A0) = 8; memset(t_rp_game + 0x110, 0, 0x20);   /* no fight state on g_game */
            *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            CHECK(*(int32_t *)(app + 0x158) == RP_TURBO_MAX && rp_turbo && rp_loop_k > 1,
                  "replay seek: in the running fight a frame may run up to RP_TURBO_MAX steps");
            rp_turbo_budget = (LONGLONG)1 << 60;
            *(int32_t *)(app + 0x15C) = 30; rp_step_cb(&sr);
            CHECK(*(int32_t *)(app + 0x158) == RP_TURBO_MAX && rp_turbo, "replay seek: ... it goes on while there is time left");
            rp_turbo_budget = 1;
            *(int32_t *)(app + 0x15C) = 5; rp_step_cb(&sr);
            CHECK(*(int32_t *)(app + 0x158) == RP_TURBO_MAX && rp_turbo, "replay seek: ... never fewer than 16 steps a frame");
            *(int32_t *)(app + 0x15C) = 40; rp_step_cb(&sr);
            CHECK(*(int32_t *)(app + 0x158) == 41 && !rp_turbo, "replay seek: ... the frame's steps end when its time is up");
            rp_turbo_budget = (LONGLONG)1 << 60;
            *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            rp_seek_kind = 0;
            *(int32_t *)(app + 0x15C) = 2; rp_step_cb(&sr);
            CHECK(*(int32_t *)(app + 0x158) == 3 && !rp_turbo, "replay seek: ... and at once when the seek is over (never past the target)");
            rp_seek_kind = 1; rp_mode = RP_LAUNCHING;
            *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            CHECK(*(int32_t *)(app + 0x158) == RP_SEEK_SPEED && !rp_turbo, "replay seek: outside the running fight (loading) it stays at 16x");
            rp_mode = RP_PLAYING;
            *(int32_t *)(app + 0x158) = 7; *(int32_t *)(app + 0x15C) = 30; rp_step_cb(&sr);
            CHECK(*(int32_t *)(app + 0x158) == 7, "replay seek: the step hook leaves other frames alone");
            rp_seek_target = 40; rp_done = 10;
            strcpy_s(st, sizeof st, "Switching view..."); rp_status_progress(st, sizeof st);
            CHECK(strcmp(st, "Switching view... 25%") == 0, "replay seek: the bar shows how far the seek has come");
            strcpy_s(st, sizeof st, "End of the recording."); rp_status_progress(st, sizeof st);
            CHECK(strcmp(st, "End of the recording.") == 0, "replay seek: ... only on a '...' message");
            rp_seek_fast = 0; strcpy_s(st, sizeof st, "Catching up..."); rp_status_progress(st, sizeof st);
            CHECK(strcmp(st, "Catching up...") == 0, "replay seek: ... only while seeking fast");
            rp_seek_fast = 1;
            {   /* trigger checks: the drawn-frame waits are skipped during a seek */
                RpUiGetFn ug = rp_fight_ui_get; RpUiChildFn tu = rp_trigger_ui_of;
                RpFlagFn vf = rp_vw_flag; RpIntFn vi = rp_vw_input; RpBool3Fn vo = rp_vw_other; RpCountFn vc = rp_vw_count;
                int th = rp_trig_hooked, tr0 = rp_seek_trig;
                int32_t sv_d0 = *(int32_t *)RVA(0x140ab67d0);
                int16_t sv_cc = *(int16_t *)RVA(0x140ab67cc);
                CHECK(rp_trig_hooked && rp_vw_hooked && RVA(0x14016c350)[0] == 0xFF,
                      "replay seek: trigger check layout checked, voice wait replaced");
                rp_fight_ui_get = t_rp_ui_get; rp_trigger_ui_of = t_rp_tui_of; rp_trig_hooked = 1;
                memset(t_rp_tui, 0, sizeof t_rp_tui);
                *(int32_t *)(t_rp_tui + 0x110) = 10; *(int32_t *)(t_rp_tui + 0x218) = 1234;
                rp_turbo_budget = (LONGLONG)1 << 60; *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
                *(int32_t *)(app + 0x15C) = 3; rp_step_cb(&sr);
                CHECK(*(int32_t *)(t_rp_tui + 0x218) == RP_FRAME_PAST && rp_seek_trig == tr0 + 1 && rp_turbo,
                      "replay seek: trigger check: its 10-drawn-frame wait (state 10) passes at once");
                *(int32_t *)(t_rp_tui + 0x110) = 11;
                rp_step_cb(&sr);
                CHECK(*(int32_t *)(t_rp_tui + 0x114) == 2 && t_rp_tui[0x11C] == 1,
                      "replay seek: trigger check: the wait for its resource to unload (state 11/12) is skipped -> idle");
                *(int32_t *)(t_rp_tui + 0x110) = 12; *(int32_t *)(t_rp_tui + 0x114) = 0;
                rp_step_cb(&sr);
                CHECK(*(int32_t *)(t_rp_tui + 0x114) == 0, "replay seek: trigger check: ... not while a state change is pending");
                t_rp_tui[0x11C] = 0; *(int32_t *)(t_rp_tui + 0x110) = 7;
                rp_step_cb(&sr);
                CHECK(*(int32_t *)(t_rp_tui + 0x114) == 0 && !t_rp_tui[0x11C], "replay seek: trigger check: its shown states are left alone");
                *(int32_t *)(t_rp_tui + 0x110) = 10; *(int32_t *)(t_rp_tui + 0x218) = 1234; rp_turbo = 0;
                rp_step_cb(&sr);
                CHECK(*(int32_t *)(t_rp_tui + 0x218) == 1234, "replay seek: trigger check: untouched outside a seek");
                {   /* v10.6.20: trigger timers, phase banner, anim acts ticked up to RP_WARP times a step */
                    RpUiGetFn pu = rp_phase_ui; int ph = rp_phase_hooked;
                    void (*ao)(uint8_t *) = rp_act_orig;
                    memset(t_rp_tui, 0, sizeof t_rp_tui);
                    *(int32_t *)(t_rp_tui + 0x110) = 6; *(int32_t *)(t_rp_tui + 0x188) = 5;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_tui + 0x188) == 30 && t_rp_tui[0x19D] == 1, "replay seek: trigger check: its 30-update wait and voice tail skipped (state 6)");
                    *(int32_t *)(t_rp_tui + 0x110) = 7; *(int32_t *)(t_rp_tui + 0x120) = 10; *(int32_t *)(t_rp_tui + 0x180) = 60;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_tui + 0x180) == 60, "replay seek: trigger check: state 7 runs its first 20 updates (its events)");
                    *(int32_t *)(t_rp_tui + 0x120) = 20;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_tui + 0x180) == 1, "replay seek: trigger check: ... then its countdown ends");
                    *(int32_t *)(t_rp_tui + 0x110) = 9; *(int32_t *)(t_rp_tui + 0x120) = 3;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_tui + 0x120) == 39, "replay seek: trigger check: state 9 jumps to update 39 (it tests == 40)");
                    *(int32_t *)(t_rp_tui + 0x120) = 40;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_tui + 0x120) == 40, "replay seek: trigger check: ... never moved back");
                    rp_phase_ui = t_rp_phase_get; rp_phase_hooked = 1;
                    memset(t_rp_pc, 0, sizeof t_rp_pc); *(int32_t *)(t_rp_pc + 0x170) = 25;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_pc + 0x170) == 0, "replay seek: the phase banner's 30 updates end at once");
                    *(int32_t *)(t_rp_pc + 0x170) = 25; t_rp_pc[0x16C] = 1;
                    rp_trigger_skip();
                    CHECK(*(int32_t *)(t_rp_pc + 0x170) == 25, "replay seek: ... not while +0x16c is set");
                    rp_phase_ui = pu; rp_phase_hooked = ph;
                    CHECK(rp_act_orig && RVA(0x1400f6bb0)[0] == 0xFF, "replay seek: the anim acts' update is hooked");
                    rp_act_orig = t_rp_act;
                    memset(t_rp_act_obj, 0, sizeof t_rp_act_obj); memset(t_rp_act_node, 0, sizeof t_rp_act_node);
                    *(void **)t_rp_act_obj = (void *)0x1234; *(uint8_t **)(t_rp_act_obj + 0xE8) = t_rp_act_node;
                    rp_turbo = 1; t_rp_act_calls = 0; t_rp_act_kill_at = 0;
                    rp_act_hook(t_rp_act_obj);
                    CHECK(t_rp_act_calls == RP_WARP, "replay seek: an anim act runs RP_WARP times a step");
                    t_rp_act_calls = 0; t_rp_act_kill_at = 3;
                    rp_act_hook(t_rp_act_obj);
                    CHECK(t_rp_act_calls == 3, "replay seek: ... and stops once its node is killed");
                    t_rp_act_node[0xCA] = 0; t_rp_act_calls = 0; t_rp_act_kill_at = 0;
                    *(void **)t_rp_act_obj = (void *)RVA(0x14073f9b8);
                    rp_act_hook(t_rp_act_obj);
                    CHECK(t_rp_act_calls == 1, "replay seek: ... but RideVanguard keeps its pace (it may draw the rules RNG)");
                    *(void **)t_rp_act_obj = (void *)0x1234; rp_turbo = 0; t_rp_act_calls = 0;
                    rp_act_hook(t_rp_act_obj);
                    CHECK(t_rp_act_calls == 1, "replay seek: ... and every act once a step outside a seek");
                    rp_act_orig = ao;
                }
                rp_vw_flag = t_rp_vw_flag_fn; rp_vw_input = t_rp_vw_input_fn; rp_vw_other = t_rp_vw_other_fn; rp_vw_count = t_rp_vw_count_fn;
                t_rp_vw_flag = 0; t_rp_vw_input = 0; t_rp_vw_other = 0; t_rp_vw_count = 2;
                CHECK(rp_voice_busy() == 0, "replay seek: voice lines are not waited for during a seek");
                rp_mode = RP_DONE;
                CHECK(rp_voice_busy() == 1, "replay seek: voice wait as the game's: a voice playing -> busy");
                t_rp_vw_input = 1;
                CHECK(rp_voice_busy() == 0, "replay seek: voice wait as the game's: the skip button -> not busy");
                t_rp_vw_input = 0; t_rp_vw_other = 1;
                CHECK(rp_voice_busy() == 0, "replay seek: voice wait as the game's: 0x1403bc6c0 -> not busy");
                t_rp_vw_flag = 1;
                CHECK(rp_voice_busy() == 1, "replay seek: voice wait as the game's: FightMgr +0x2d48 set -> only the voice counts");
                t_rp_vw_count = 0;
                CHECK(rp_voice_busy() == 0 && *(int32_t *)RVA(0x140ab67d0) == -1 && *(int16_t *)RVA(0x140ab67cc) == 2,
                      "replay seek: voice wait as the game's: no voice -> not busy, globals reset");
                *(int32_t *)RVA(0x140ab67d0) = sv_d0; *(int16_t *)RVA(0x140ab67cc) = sv_cc;
                rp_mode = RP_PLAYING;
                rp_fight_ui_get = ug; rp_trigger_ui_of = tu; rp_trig_hooked = th;
                rp_vw_flag = vf; rp_vw_input = vi; rp_vw_other = vo; rp_vw_count = vc;
            }
            rp_turbo_budget = b; rp_turbo = 0; rp_done = done0; rp_seek_target = tg0;
            ff_lost_fn = NULL;
            *(int32_t *)(t_rp_game + 0x6A0) = kind0;
        }
        rp_seek_kind = 0; rp_speed = 1;
        /* commands */
        InterlockedExchange(&rp_cmd, RP_CMD_PAUSE); rp_loop_cb(&lr);
        CHECK(rp_paused == 1 && rp_cmd == RP_CMD_NONE, "replay controls: P pauses");
        InterlockedExchange(&rp_cmd, RP_CMD_SPEED); rp_loop_cb(&lr);
        InterlockedExchange(&rp_cmd, RP_CMD_SPEED); rp_loop_cb(&lr);
        k = rp_speed;
        InterlockedExchange(&rp_cmd, RP_CMD_SPEED); rp_loop_cb(&lr);
        CHECK(k == 4 && rp_speed == 8, "replay controls: speed 1x -> 2x -> 4x -> 8x");
        {   /* v10.6.90: MAX after 8x for a recording; a live watch goes back to 1x */
            int live0 = rp_live, paused0 = rp_paused, eof0 = rp_eof, kind0 = *(int32_t *)(t_rp_game + 0x6A0);
            uint8_t fx0[3];
            memcpy(fx0, t_rp_game + 0x259, 3);
            rp_live = 1;
            InterlockedExchange(&rp_cmd, RP_CMD_SPEED); rp_loop_cb(&lr);
            CHECK(rp_speed == 1, "replay controls: a live watch: 8x -> 1x (no MAX)");
            rp_live = 0; rp_speed = 8; rp_paused = 0; rp_eof = 0;
            *(int32_t *)(t_rp_game + 0x6A0) = 8; memset(t_rp_game + 0x259, 1, 3);
            InterlockedExchange(&rp_cmd, RP_CMD_SPEED); *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            CHECK(rp_speed == RP_SPEED_MAX && rp_max_on() && rp_turbo && *(int32_t *)(app + 0x158) == RP_TURBO_MAX &&
                  rp_fx_off && t_rp_game[0x259] == 0, "replay controls: a recording: 8x -> MAX = turbo frames, cut-ins / effects / voice off");
            rp_paused = 1; *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            CHECK(!rp_turbo && *(int32_t *)(app + 0x158) == 1 && !rp_fx_off && t_rp_game[0x259] == 1,
                  "replay controls: MAX paused: one step a frame, the options are back");
            rp_paused = 0;
            InterlockedExchange(&rp_cmd, RP_CMD_SPEED); *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            CHECK(rp_speed == 1 && !rp_turbo && *(int32_t *)(app + 0x158) == 1, "replay controls: MAX -> 1x");
            rp_speed = RP_SPEED_MAX; *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            InterlockedExchange(&rp_cmd, RP_CMD_SPEED); *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
            CHECK(rp_speed == 1 && !rp_fx_off && t_rp_game[0x259] == 1 && *(int32_t *)(app + 0x158) == 1,
                  "replay controls: MAX -> 1x while it plays: cut-ins / effects / voice are back at once");
            rp_live = live0; rp_paused = paused0; rp_eof = eof0;
            *(int32_t *)(t_rp_game + 0x6A0) = kind0; memcpy(t_rp_game + 0x259, fx0, 3);
        }
        InterlockedExchange(&rp_cmd, RP_CMD_STOP); rp_loop_cb(&lr);
        CHECK(rp_stop && !rp_paused, "replay controls: STOP while paused runs the logic again to end the fight");
        rp_reset("self test");

        /* a whole rewind: watch, decide once, back -> restart -> rebuilt -> fast seek -> stops at the target */
        InterlockedExchange(&rp_watch_req, 0);
        *(int32_t *)(menu + 0x118) = 0; *(uint8_t *)(menu + 0x124) = 0;
        g_test_game = NULL; rp_menu_frame(menu); g_test_game = t_rp_game;
        memset(&t_rp_launch_regs, 0, sizeof t_rp_launch_regs);
        t_rp_launch_regs.rsi = (uint64_t)menu; t_rp_launch_regs.rbp = (uint64_t)(param - 0x400);
        rp_launch_cb(&t_rp_launch_regs);
        t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);
        t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
        *(int32_t *)(param + 0x4D0) = 8;
        *(int32_t *)(t_rp_game + 0x33DC) = 1;
        rp_setup_hook(t_rp_game, param);
        rp_flow(t_rp_game);
        *(int32_t *)(think0 + 0x278) = 3; *(int32_t *)(think1 + 0x278) = 3;
        CHECK(rp_mode == RP_PLAYING && rp_net_poll(think0) == 1 && rp_done == 1, "replay rewind: playing, one decision out");
        *(int32_t *)(menu + 0x118) = 11; *(uint8_t *)(menu + 0x124) = 0;
        InterlockedExchange(&rp_cmd, RP_CMD_BACK); rp_loop_cb(&lr);
        CHECK(rp_mode == RP_RESTARTING && rp_skip_result && rp_rs_kind == 1 && rp_rs_target == 0 && rp_rs_fast &&
              t_rp_fighters[0][0x99E0] == 1 && t_rp_fighters[1][0x99E0] == 1, "replay rewind: BACK ends the fight for a restart");
        *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == RP_SEEK_SPEED && rp_net_poll(think1) == 0,
              "replay rewind: the ending runs fast and nobody is handed a decision");
        memset(mgr, 0, sizeof mgr);
        rp_result_hook(mgr);
        CHECK(*(int32_t *)(mgr + 0x114) == 7 && mgr[0x11C] == 1 && t_rp_results == 1, "replay rewind: the result screen closes at once");
        t_rp_alive = 1; t_rp_launches = 0; rp_menu_frame(menu);
        CHECK(rp_mode == RP_RESTARTING && t_rp_launches == 0, "replay rewind: waits while the old fight is still there");
        t_rp_alive = 0; rp_menu_frame(menu);
        CHECK(t_rp_launches == 1 && rp_mode == RP_LAUNCHING && rp_cur == 0 && rp_done == 0 && rp_seek_kind == 1 &&
              rp_seek_target == 0 && rp_seek_fast && !rp_skip_result, "replay rewind: menu state 11 builds the fight again");
        *(int32_t *)(app + 0x158) = 1; rp_loop_cb(&lr);
        CHECK(*(int32_t *)(app + 0x158) == RP_SEEK_SPEED, "replay rewind: loading runs fast too");
        t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);
        t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
        rp_setup_hook(t_rp_game, param);
        t_rp_game[0x259] = t_rp_game[0x25A] = t_rp_game[0x25B] = 1;
        rp_flow(t_rp_game);
        CHECK(rp_mode == RP_PLAYING && rp_fx_off && t_rp_game[0x259] == 0 && t_rp_game[0x25A] == 0 && t_rp_game[0x25B] == 0,
              "replay rewind: cut-ins, effects and voice off while seeking");
        CHECK(rp_net_poll(think0) == 1 && rp_done == 1 && !rp_seek_kind && !rp_paused && !rp_rewinding && t_rp_game[0x259] == 1,
              "replay rewind: target reached -> options back, plays on (it was playing)");
        InterlockedExchange(&rp_cmd, RP_CMD_FWD); rp_loop_cb(&lr);
        CHECK(rp_seek_kind == 2 && rp_seek_turn == 2 && rp_seek_fast, "replay controls: next turn = fast seek to turn 2");
        CHECK(rp_net_poll(think1) == 1 && rp_seek_kind == 2, "replay controls: still turn 1 -> keeps going");
        *(int32_t *)(t_rp_game + 0x33DC) = 2; *(int32_t *)(think0 + 0x278) = 6;
        CHECK(rp_net_poll(think0) == 1 && !rp_seek_kind && rp_turn_first[2] == 2, "replay controls: turn 2 reached, its start noted");
        rp_reset("self test");
        {   /* v10.6.108: VIEW in a recorded replay = the fight rebuilt with the seats swapped, back at the same decision */
            RpDeckTopFn dt = rp_deck_top; RpZoneRemoveFn zr = rp_zone_remove; RpZoneInsertFn zi = rp_zone_insert; RpFaceDownFn fdn = rp_face_down;
            char st[160];
            int waits = 0;
            CHECK(dt && zr && zi && fdn && rp_handicap_site_ok(),
                  "replay VIEW: fight_setup's handicap calls found (seat 1, deck top, remove, damage zone face down)");
            rp_deck_top = t_rp_deck_top; rp_zone_remove = t_rp_zone_remove; rp_zone_insert = t_rp_zone_insert; rp_face_down = t_rp_face_down;
            t_rp_hc_calls = 0; t_rp_hc_fighter = NULL;
            *(int32_t *)(t_rp_game + 0x33DC) = 1; *(int32_t *)(t_rp_game + 0x33E0) = 3; *(uint16_t *)(t_rp_game + 0x33D8) = 0;
            InterlockedExchange(&rp_watch_req, 0);
            *(int32_t *)(menu + 0x118) = 0; *(uint8_t *)(menu + 0x124) = 0;
            g_test_game = NULL; rp_menu_frame(menu); g_test_game = t_rp_game;
            {   /* the swap itself, on two fresh copies of the file */
                RpReplay r, r2;
                int ok = rp.path[0] && rp_load(rp.path, &r, why, sizeof why);
                if (ok && !rp_load(rp.path, &r2, why, sizeof why)) { rp_free(&r); ok = 0; }
                if (ok) {
                    const RpDecision *d1, *d2;
                    rp_mirror_swap(&r);
                    d1 = (const RpDecision *)(rp_ev(&r, 1) + 1); d2 = (const RpDecision *)(rp_ev(&r, 2) + 1);
                    ok = r.mirrored && r.h.flat[0][0x10] == 0x41 && r.h.flat[1][0x10] == 0x40 && *(int32_t *)r.h.flat[0] == 1 &&
                         r.h.rng[0][0] == 222 && r.h.rng[1][0] == 111 && r.h.cards[0] == r2.h.cards[1] && r.h.cards[1] == r2.h.cards[0] &&
                         r.h.dskill[0] == r2.h.dskill[1] && d1->slot == 1 && d2->slot == 0 &&
                         memcmp(d1->gv, ((const RpDecision *)(rp_ev(&r2, 1) + 1))->gv, d1->gv_len) == 0 &&
                         d1->check == ((const RpDecision *)(rp_ev(&r2, 1) + 1))->check &&
                         memcmp((const uint8_t *)(rp_ev(&r, 0) + 1), (const uint8_t *)(rp_ev(&r2, 0) + 1) + 32, 32) == 0 &&
                         ((const RpLoss *)(rp_ev(&r, 4) + 1))->slot == 1 && ((const RpEnd *)(rp_ev(&r, 5) + 1))->outcome == 2 &&
                         r.end.outcome == 2 && r.end.lost[1] == 1 && !r.end.lost[0] && r.end.reason == r2.end.reason;
                    rp_mirror_swap(&r);
                    ok = ok && !r.mirrored && memcmp(&r.h, &r2.h, sizeof r.h) == 0 && r.size == r2.size &&
                         memcmp(r.buf, r2.buf, r.size) == 0 && memcmp(&r.end, &r2.end, sizeof r.end) == 0;
                    rp_free(&r); rp_free(&r2);
                }
                CHECK(ok, "replay VIEW: the mirror swaps records (sides kept), RNG, card hashes, D Skill, slots, FLOW halves, loss, end; "
                          "commands and check hashes untouched; twice = the file back");
            }
            rp.h.start_damage = 3;
            t_rp_flat_calls = 0;
            rp_launch_cb(&t_rp_launch_regs);
            CHECK(*(int32_t *)(param + 0x670) == 3 && t_rp_flat_seen[0][0x10] == 0x40, "replay VIEW: launched as recorded first (start damage kept)");
            rp.h.start_damage = 0;
            t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);
            t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
            *(int32_t *)(param + 0x4D0) = 8;
            t_rp_opt9_seen = 0xFF;
            rp_setup_hook(t_rp_game, param);
            rp_flow(t_rp_game);
            *(int32_t *)(think0 + 0x278) = 3; *(int32_t *)(think1 + 0x278) = 3;
            CHECK(rp_mode == RP_PLAYING && !rp.mirrored && t_rp_opt9_seen == 0 && t_rp_hc_calls == 0 && rp_net_poll(think0) == 1 && rp_done == 1,
                  "replay VIEW: playing as recorded (handicap by the game's setup), one decision out");
            *(int32_t *)(menu + 0x118) = 11; *(uint8_t *)(menu + 0x124) = 0;
            rp_deck_top = NULL;
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_loop_cb(&lr);
            rp_status_copy(st, sizeof st);
            CHECK(rp_mode == RP_PLAYING && !rp_view_pending && strstr(st, "cannot switch view") != NULL,
                  "replay VIEW: refused for a handicapped recording when the handicap calls were not found");
            rp_deck_top = t_rp_deck_top;
            rp_paused = 1;
            InterlockedExchange(&rp_cmd, RP_CMD_VIEW); rp_loop_cb(&lr);
            CHECK(rp_mode == RP_RESTARTING && rp_view_pending && rp_rs_kind == 1 && rp_rs_target == 1 && rp_rs_fast && !rp_rs_play &&
                  !rp.mirrored && t_rp_fighters[0][0x99E0] == 1 && t_rp_fighters[1][0x99E0] == 1,
                  "replay VIEW: V / the button ends the fight for a rebuild at the same decision (paused stays paused)");
            memset(mgr, 0, sizeof mgr); rp_result_hook(mgr);
            t_rp_alive = 0; t_rp_launches = 0; t_rp_flat_calls = 0; rp_menu_frame(menu);
            rp_status_copy(st, sizeof st);
            CHECK(t_rp_launches == 1 && rp_mode == RP_LAUNCHING && rp.mirrored && !rp_view_pending && rp_seek_kind == 1 &&
                  rp_seek_target == 1 && strstr(st, "Switching view: CPU...") != NULL,
                  "replay VIEW: rebuilt mirrored, seeking to that decision, the bar names the player now at the bottom");
            CHECK(t_rp_flat_seen[0][0x10] == 0x41 && t_rp_flat_seen[1][0x10] == 0x40 && *(int32_t *)t_rp_flat_seen[0] == 1 &&
                  *(int32_t *)t_rp_flat_seen[1] == 0 && *(int32_t *)(t_rp_flat_seen[0] + 4) == 2 && *(int32_t *)(param + 0x670) == 0,
                  "replay VIEW: seat 0 gets the other player's record (its side kept, Net), no start damage");
            t_rp_fake_fighter(t_rp_fighters[0], 1, 222, cards1, 52);   /* seat 0: the CPU's record now */
            t_rp_fake_fighter(t_rp_fighters[1], 0, 111, cards0, 55);
            t_rp_opt9_seen = 0xFF; t_rp_hc_calls = 0;
            rp_setup_hook(t_rp_game, param);
            CHECK(rp_mode == RP_PLAYING && !rp_bad_setup && !rp_mismatch && t_rp_opt9_seen == 2 && t_rp_hc_calls == 8 &&
                  t_rp_hc_fighter == t_rp_fighters[0],
                  "replay VIEW: set up without the handicap, its 2 damage then put on seat 0; RNG + cards match the swapped records");
            {
                RpHandicapFn ho = rp_handicap_orig;
                uint8_t o9 = rp.h.option9;
                int32_t kind0 = *(int32_t *)(t_rp_game + 0x6A0);
                rp_handicap_orig = t_rp_handicap; *(int32_t *)(t_rp_game + 0x6A0) = 8; rp.h.option9 = 0;
                CHECK(rp_handicap_hook(t_rp_fighters[0]) == 1 && rp_handicap_hook(t_rp_fighters[1]) == 0,
                      "replay VIEW: the trigger handicap follows the CPU to seat 0");
                rp.h.option9 = o9; rp_handicap_orig = ho; *(int32_t *)(t_rp_game + 0x6A0) = kind0;
            }
            memset(t_rp_fighters[0] + 0xA1C, 0, 32); memset(t_rp_fighters[1] + 0xA1C, 0, 32);
            rp_flow(t_rp_game);
            CHECK(*(uint32_t *)(t_rp_fighters[0] + 0xA1C) == 222 * 31 && *(uint32_t *)(t_rp_fighters[1] + 0xA1C) == 111 * 31,
                  "replay VIEW: FLOW gives each seat its own player's RNG streams");
            t_rp_gv_reads = 0;
            CHECK(rp_net_poll(think0) == 0 && t_rp_gv_reads == 0, "replay VIEW: seat 0 waits while the first decision (now seat 1's) is next");
            CHECK(rp_net_poll(think1) == 1 && *(uint32_t *)(t_rp_gv_last + 0xC) == 0xAA && rp_done == 1 && !rp_mismatch,
                  "replay VIEW: seat 1 (the player who recorded) gets it, its check hash matches");
            CHECK(rp_net_poll(think0) == 0 && rp_paused && !rp_seek_kind, "replay VIEW: the seek stops at the same decision, paused as before");
            rp_paused = 0;
            *(int32_t *)(think1 + 0x278) = 5;
            for (k = 0; k < 3 * RP_AHEAD_POLLS; k++) rp_net_poll(think1);
            CHECK(rp_done == 1 && rp_ooo_n == 0 && !rp_stuck, "replay VIEW: never handed out ahead for another request kind (no out-of-sync stop)");
            *(int32_t *)(think1 + 0x278) = 6;
            *(uint16_t *)(cards0 + 0x20) = 9;                          /* the card moved before decision 3, as recorded */
            rp_poll_last[0] = rp_poll_n;                               /* seat 0 was just asked */
            while (waits < 3 * RP_AHEAD_POLLS && rp_net_poll(think1) == 0) waits++;
            CHECK(waits == RP_AHEAD_POLLS && *(uint32_t *)(t_rp_gv_last + 0xC) == 0xCC && rp_done == 2 && rp_cur == 2 &&
                  rp_ooo_n == 1 && !rp_mismatch && !rp_stuck,
                  "replay VIEW: seat 0 silent for RP_AHEAD_POLLS polls -> seat 1's next decision (same kind) handed out ahead");
            CHECK(rp_net_poll(think1) == 0 && rp_done == 2 && rp_ooo_n == 1, "replay VIEW: ... not twice, and never past a recorded loss");
            CHECK(rp_net_poll(think0) == 1 && *(uint32_t *)(t_rp_gv_last + 0xC) == 0xBB && rp_done == 3 && rp_cur == 4 && rp_ooo_n == 0 &&
                  !rp_mismatch, "replay VIEW: then seat 0 gets the one before it; the cursor moves past both to the loss");
            t_rp_fighters[0][0x99E0] = 0; t_rp_fighters[1][0x99E0] = 0;
            rp_menu_frame(menu);
            CHECK(t_rp_fighters[1][0x99E0] == 1 && !t_rp_fighters[0][0x99E0] && rp_cur == 5,
                  "replay VIEW: the recorded surrender ends seat 1 (the player who surrendered)");
            t_rp_fighters[0][0x99E0] = 0; t_rp_fighters[1][0x99E0] = 0;
            CHECK(rp_net_poll(think0) == 0 && rp_eof && t_rp_fighters[1][0x99E0] == 1 && !t_rp_fighters[0][0x99E0],
                  "replay VIEW: the end applies to the same player too");
            *(uint16_t *)(cards0 + 0x20) = 0;
            rp_reset("self test");
            CHECK(!rp.mirrored && !rp_view_pending && rp_ooo_n == 0, "replay VIEW: a new replay starts as recorded");
            rp_deck_top = dt; rp_zone_remove = zr; rp_zone_insert = zi; rp_face_down = fdn;
            *(int32_t *)(think1 + 0x278) = 3;
            t_rp_fake_fighter(t_rp_fighters[0], 0, 111, cards0, 55);   /* the seats as the tests below expect them */
            t_rp_fake_fighter(t_rp_fighters[1], 1, 222, cards1, 52);
        }
        rp_cpu_launch = cl; rp_task_alive = ta; rp_result_orig = ro; rp_controls = ctl;
        *(int32_t *)(t_rp_game + 0x33DC) = 1;
    }
    /* command validation before the game's deserializer */
    {
        uint8_t gv[RP_GV];
        int ok;
        memset(gv, 0, sizeof gv);
        gv[0] = 'G'; gv[1] = 'V'; gv[0xA] = 6; gv[5] = 1; gv[7] = 1;   /* one A card, one D value */
        gv[0xC] = 0; gv[0xD] = 1; gv[0xE] = 51;                         /* sub-list 0, side 1, card 51 of 52 */
        ok = rp_gv_ok(t_rp_game, gv, 0x14, 6);
        ok = ok && !rp_gv_ok(t_rp_game, gv, 0x14, 7);                   /* request kind differs */
        ok = ok && !rp_gv_ok(t_rp_game, gv, 0x10, 6);                   /* entries past the record */
        gv[0xE] = 52; ok = ok && !rp_gv_ok(t_rp_game, gv, 0x14, 6);     /* no such card */
        gv[0xE] = 0; gv[0xD] = 2; ok = ok && !rp_gv_ok(t_rp_game, gv, 0x14, 6);   /* no side 2 */
        gv[0xD] = 0xFF; ok = ok && rp_gv_ok(t_rp_game, gv, 0x14, 6);    /* no card is allowed */
        gv[0xC] = 4; ok = ok && !rp_gv_ok(t_rp_game, gv, 0x14, 6);      /* sub-list 4 */
        gv[0xC] = 0; gv[7] = 5; ok = ok && !rp_gv_ok(t_rp_game, gv, 0x24, 6);     /* D holds 3 (4 = old Cadenza, trimmed) */
        gv[7] = 1; gv[6] = 200; ok = ok && !rp_gv_ok(t_rp_game, gv, RP_GV, 6);   /* more than 128 entries */
        gv[6] = 0; gv[1] = 'X'; ok = ok && !rp_gv_ok(t_rp_game, gv, 0x14, 6);    /* not GV */
        CHECK(ok, "replay: damaged commands are refused before the game's deserializer");
    }
    /* v10.6.145: tester recording 20261117-000842_Story.vgr decision 210, Krysrain Cadenza's ACT "perform all":
       A5 (the chosen units) + D4 (options 0-3); plus one B entry after D to check the move */
    {
        static const uint8_t rec210[] = {0x47, 0x56, 0x00, 0x00, 0x0F, 0x05, 0x00, 0x04, 0x01, 0x00, 0x0F, 0x00,
            0x00, 0x00, 0x0D, 0x00, 0x00, 0x00, 0x11, 0x00, 0x00, 0x00, 0x0F, 0x00, 0x00, 0x00, 0x1B, 0x00, 0x00, 0x00, 0x03, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x00, 0x03, 0x00, 0x00, 0x00,
            0x00, 0x01, 0x07, 0x00};
        uint8_t gv[RP_GV];
        memset(gv, 0, sizeof gv);
        memcpy(gv, rec210, sizeof rec210);
        CHECK(rp_gv_ok(t_rp_game, gv, sizeof rec210, 15), "v10.6.145 replay: an old Krysrain Cadenza answer with 4 option picks is accepted");
        CHECK(rp_gv_trim_d(gv) == 1 && gv[7] == 3 && gv[5] == 5 && gv[8] == 1 &&
              *(uint32_t *)(gv + 0xC + 4 * 5) == 0 && *(uint32_t *)(gv + 0xC + 4 * 7) == 2 &&
              gv[0xC + 4 * 8] == 0 && gv[0xC + 4 * 8 + 1] == 1 && gv[0xC + 4 * 8 + 2] == 7 && *(uint32_t *)(gv + 0xC + 4 * 9) == 0 &&
              rp_gv_ok(t_rp_game, gv, sizeof rec210 - 4, 15),
              "v10.6.145 replay: ... and handed over with options 0-2 (the B entry moves up, the 4th pick zeroed out)");
        CHECK(rp_gv_trim_d(gv) == 0 && gv[7] == 3, "v10.6.145 replay: three picks or fewer stay as they are");
    }
    /* online + D Skill rule */
    CHECK(rp_dskill_active(9, 0, 0x10) && !rp_dskill_active(9, 1, 0x10) && rp_dskill_active(9, 1, 5) &&
          !rp_dskill_active(0, 0, 5) && !rp_dskill_active(9, 0, 0), "replay: D Skill in effect (kinds 3/5/8/9, online filter)");

    /* v10.6.99: story fights 3-5 are recorded and playable, the lesson (6) and the tutorial (7) are not */
    {
        int32_t pk = *(int32_t *)(param + 0x4D0), gk = *(int32_t *)(t_rp_game + 0x6A0), sr = t_rp_setup_ret;
        uint8_t o9 = t_rp_opts[9];
        RpReplay r;
        RpEntry en;
        int ok;
        CHECK(rp_kind_recorded(3) && rp_kind_recorded(4) && rp_kind_recorded(5) && !rp_kind_recorded(6) &&
              !rp_kind_recorded(7) && !rp_kind_recorded(8) && rp_kind_recorded(0) && rp_kind_recorded(9),
              "replay story: kinds 0-5 and 9 recorded, 6 / 7 / 8 not");
        CHECK(strcmp(rp_mode_name(3), "Story") == 0 && strcmp(rp_mode_name(5), "Story") == 0 &&
              strcmp(rp_kind_label(4), "STORY") == 0, "replay story: file name Story, list label STORY");
        rp_reset("self test");
        t_rp_setup_ret = 1; t_rp_opts[9] = 0;     /* Difficulty 0: kind 4 still has no handicap (fight_difficulty) */
        *(int32_t *)(param + 0x4D0) = 4; *(int32_t *)(t_rp_game + 0x6A0) = 4;
        *(int32_t *)(t_rp_game + 0x33DC) = 1; *(uint16_t *)(t_rp_game + 0x33CE) = 0;
        ok = rp_setup_hook(t_rp_game, param) == 1 && rp_out != NULL && strstr(rp_out_path, "_Story.vgr") != NULL;
        CHECK(ok, "replay story: a kind-4 story fight starts a recording named _Story");
        if (ok) {
            char path[MAX_PATH];
            strcpy_s(path, MAX_PATH, rp_out_path);
            rp_flow(t_rp_game);
            *(int32_t *)(think1 + 0x278) = 30; *(int32_t *)(think1 + 0x128 + 0xC) = 30; *(uint32_t *)(think1 + 0x128 + 0x40) = 0x21;
            rp_record_decision(think1);
            rp_record_close("self test");
            ok = rp_load(path, &r, why, sizeof why);
            CHECK(ok && r.h.kind == 4 && r.h.handicap == 0 && r.h.option9 == 0 && r.h.dskill[0] == 0 && r.decisions == 1 &&
                  ((const RpDecision *)(rp_ev(&r, 1) + 1))->req_kind == 30 && rp_playable(&r, why, sizeof why) != 0,
                  "replay story: header kind 4, no handicap, no D Skill, its request-30 answer recorded, playable");
            if (ok) rp_free(&r);
            rp_entry_of(&en, path);
            CHECK(strstr(en.line1, "STORY") != NULL && en.ok, "replay story: the REPLAYS list shows it as STORY, playable");
        }
        *(int32_t *)(param + 0x4D0) = 6; *(int32_t *)(t_rp_game + 0x6A0) = 6;
        CHECK(rp_setup_hook(t_rp_game, param) == 1 && rp_out == NULL, "replay story: a lesson fight (kind 6) records nothing");
        *(int32_t *)(param + 0x4D0) = pk; *(int32_t *)(t_rp_game + 0x6A0) = gk;
        t_rp_setup_ret = sr; t_rp_opts[9] = o9;
        rp_reset("self test");
    }

    self_test_replay_bar();                     /* v10.6.274 */

    /* clean up */
    _snprintf_s(pat, MAX_PATH, _TRUNCATE, "%s*.vgr", dir);
    h = FindFirstFileA(pat, &fdata);
    if (h != INVALID_HANDLE_VALUE) {
        do { char p[MAX_PATH]; _snprintf_s(p, MAX_PATH, _TRUNCATE, "%s%s", dir, fdata.cFileName); if (DeleteFileA(p)) files++; } while (FindNextFileA(h, &fdata));
        FindClose(h);
    }
    RemoveDirectoryA(dir);
    elog("  (removed %d test file%s)", files, files == 1 ? "" : "s");
    g_rp_test_dir[0] = 0;
    rp_lock_on(); free(rp_list); rp_list = NULL; rp_list_n = 0; rp_lock_off();
    rp_cpu_menu = NULL; rp_cpu_idle = 0; rp_cpu_tick = 0; rp_panel = 0; rp_hold = 0;
    InterlockedExchange(&rp_watch_req, -1);
    rp_cur = rp_done = 0; rp_out_events = 0; rp_end_applied = 0;
    rp_gv_write = gw; rp_gv_read = gr; rp_think_fighter = tf; rp_fighter_of = fo; rp_from_flat = ff; rp_online = on;
    rp_dskill_ok = dk; rp_fade_out = fd; rp_options = op; rp_setup_orig = so; rp_flow_orig = fl; rp_deliver_orig = dl;
    rp_reset("self test");
    rp_set_status("");
    self_test_rv();
    g_test_game = NULL;
    free(cards0); free(cards1); free(t_rp_fighters[0]); free(t_rp_fighters[1]); free(think0); free(think1); free(menu); free(param);
    t_rp_fighters[0] = t_rp_fighters[1] = NULL;
}
