/* ---- v10.6.124 scenario: a CPU fight that starts from a board written in a file (#included after selfplay.c) ----
 *
 * User (2026-11-15): "Can we make a dev tool to set up a CPU game at the state that we want so it's easier to test
 * certain card interactions". Until now a card report had to be reproduced by playing a fight until the right cards
 * happened to be in the right places. With this module the fight starts with the board already laid out: both
 * vanguards, rear-guards, hands, soul, drop, damage (face up / down), bind zone, order zone, ride deck, G zone, energy
 * and the top cards of each deck, for you and for the CPU.
 *
 * Use (a development tool: nothing happens without the file AND F6)
 *   modding/scenario.py turns a readable scenario (modding/scenarios/*.txt: card codes or names) into
 *   vgdd2_scenario.ini next to VGDD2.exe. On the CPU FIGHT screen F6 arms it (a line at the top says so; F6 again:
 *   off). Every CPU fight started while it is armed (pick the opponent, its deck, your deck as usual) then:
 *     - gets the scenario's missing cards put into the two decks (replacing other main-deck cards), so any card can
 *       be named whatever decks are picked; tokens (codes .../T01) come from the token pool instead;
 *     - is played at Difficulty 2 (no 2 starting damage, normal triggers) and is not recorded (a replay would not
 *       know the scenario);
 *     - after rock-paper-scissors, the scenario's player goes first (`turn`);
 *     - the opening (first hand, mulligan, stand up) runs as usual, then at the start of the first turn every card is
 *       moved where the file says, the rest of each deck is shuffled and the named deck cards are put on top.
 *   So the scenario's player starts turn 1 with exactly the written board: stand phase, no draw (turn 1 of the
 *   player going first), ride phase, main phase... The ini is read again at each fight start: edit, then just start
 *   another CPU fight (it stays armed until F6 or the game closes).
 *
 * ini lines (written by scenario.py; ';' and '#' start comments)
 *   name = text            shown in the line at the top
 *   turn = 0 | 1           the seat whose turn the scenario starts on (0 = you, 1 = the CPU); it goes first
 *   energy0 = N, energy1 = N   energy (DZ Energy Generator) of each seat, -1 = as the game made it
 *   keepride0 = 1, keepride1 = 1   1 = ride-deck cards the file does not name stay in the ride deck (else: the deck)
 *   card = seat zone flags id[|id...]   one card; zone = ePosition (1 VC, 2 RC back centre, 3 front left, 4 front
 *                          right, 5 back left, 6 back right, 8 deck (file order = top first), 9 hand, 10 soul, 11 drop,
 *                          12 damage, 14 bind, 16 ride deck, 17 order zone, 18 G zone); flags 1 face down, 2 rest,
 *                          4 token, 8 face up (G zone), 16 locked (rear-guard circles: face down, standing, card flag
 *                          0x400, as FightActPutLock 0x1400ee210 leaves it: AppendCard flags 0x8027, bit 15 =
 *                          0x140119750 "or [card+0x5C], 0x400"); ids = acceptable printings, the first one is put into the deck
 *                          when none of them is there; id 0 = any card from the top of the shuffled rest of the deck
 *   Every card a file does not name goes to the deck, except: the vanguard when the file names none for that seat,
 *   unnamed ride-deck cards (keepride), the G zone, tokens (back to the token pool), crest / fighter / markers.
 *
 * How (RE 2026-11-15, re/names.txt)
 *  - launch: replay.c's CPU builder hook (rp_launch_cb): FightParam records +0 / +0x268 -> flat form
 *    (player_record_to_flat 0x140358a10 via selfplay.c's sf_to_flat), deck record at flat +0x10: main u32[60] +0,
 *    ride u32[10] +0xF0, extra u32[30] +0x15C (bit 31 = per-copy flag, masked); missing ids replace unnamed main-deck
 *    cards from the end; back with player_record_from_flat 0x140358490.
 *  - fight_setup (replay.c rp_setup_hook): option byte 9 = 2 during the call, no recording; fight_difficulty answers 2
 *    while a scenario fight is set up or runs (selfplay.c sf_difficulty). v10.6.126: fight_setup checks each deck
 *    (deck_is_valid 0x140284DD0 from 0x14016E8F1: 50 cards, 16 triggers, heal <= 4, 4 copies ...) and FAILS the whole
 *    setup on a bad one (first in-game try 2026-11-15: the swapped-in cards had replaced triggers -> "the fight could
 *    not be set up"): clanfmt.c's detour of that check asks sc_check_info, which passes it during this setup only.
 *  - first player: FightActPhaseJanken (vf38 0x1400dff00 -> 0x1400dfd80) writes g+0x6A8 (first player), g+0x33D8
 *    (turn player), g+0x33DC = 1 when the winner has chosen; FightStartPhase (vf38 0x1400e1310) state 3 calls
 *    0x1400e1030 every frame (FirstHand acts made on its frame 0): detour, on frame 0 both are set to `turn`.
 *  - layout: FightStandPhase update 0x1400de9c0 case 0 (0x1400dea39) tail-jumps to the phase start 0x1400de540 (its
 *    body only on the state's frame 0, act +0x120; then act_set_state 1). Mid hook there: the first stand phase of
 *    `turn`'s seat lays the board out first; while the card animations still run (anim_busy 0x14034aa60) it resumes
 *    at the function's epilogue 0x1400defc1 instead (state 0 again next frame; frame counter reset before the phase
 *    start runs), at most SC_WAIT_MS.
 *  - moves: zone_remove 0x1401365f0 (f, card, 1) + zone_insert 0x1401323c0 (f, card, zone, front, 1), as the setup's
 *    handicap does (no events, no animations); deck shuffle 0x1401370d0 (f, 0, 8) (the fighter's own random numbers);
 *    card +0x5C bit 0 standing, bit 1 face up (hand / deck / ride deck cards copy the flags the game gave that zone's
 *    cards); energy = token cards 6351 moved zone 21 <-> 26 (energy count = zone 26 count, fighter +0x88C).
 *  - views (FightAnimCard, one per card): card_view 0x1400f8ee0 (find or create; find only = 0x140349f50 for the
 *    deck / ride deck / G zone / energy), then as zone_views_refresh 0x14034af80 does: uncover 0x140341f80, zone
 *    0x140342a90, index 0x140342a80 (0x1403560f0), flags 0x140342a70; then snap to that place 0x140342b60 (view +0x144
 *    owner, +0x146 zone, +0x630 index -> 0x140346660 position).
 *  - the fan AI's notebook (aibridge.c) is cleared afterwards: what it saw of the opening is gone.
 * Not covered: overDress / XoverDress / Arms links, D-Legion pairs, markers, persona ride or other "this turn" records,
 * statuses (the scenario starts at a turn start), the turn number (1), the CPU's mulligan choice (overwritten).
 */

#define SC_INI          "vgdd2_scenario.ini"
#define SC_MAX_CARDS    256
#define SC_MAX_ALTS     8
#define SC_ENERGY_ID    6351u            /* DZ-BT01/T01 Energy (an energy charge moves these zone 21 -> 26) */
#define SC_ENERGY_MAX   10
#define SC_WAIT_MS      6000             /* longest wait for the card animations before the board is laid out */
#define SC_STAND_SITE   0x1400dea39ull   /* FightStandPhase update, case 0: before the jump to the phase start */
#define SC_STAND_EXIT   0x1400defc1ull   /* the same function's epilogue (mov rbx,[rsp+0x60]; add rsp,0x20; pops; ret) */
#define SC_CARD_STRIDE  0xE8
#define SC_NONE         (-2147483647L - 1)   /* sc_num: no number there */
#define SC_LOWER(ch)    ((char)((ch) >= 'A' && (ch) <= 'Z' ? (ch) + 32 : (ch)))

enum { SCF_DOWN = 1, SCF_REST = 2, SCF_TOKEN = 4, SCF_UP = 8, SCF_LOCK = 16 };
#define SC_LOCKED 0x400u                 /* card +0x5C: a locked card (Link Joker); counted by zone low 0x65 (query +0x633) */
enum { SC_IDLE, SC_LAUNCHING, SC_WAITING, SC_DONE };

typedef struct ScCard { uint8_t seat, zone, flags, nalt; uint32_t alt[SC_MAX_ALTS]; } ScCard;
typedef struct ScCfg {
    char name[96];
    int turn;                            /* the seat whose turn the scenario starts on (it goes first) */
    int energy[2];                       /* -1 = as the game made it */
    int keepride[2];
    int n, bad;                          /* cards; lines that could not be read */
    ScCard card[SC_MAX_CARDS];
} ScCfg;

typedef void (*ScRemoveFn)(uint8_t *f, void *card, uint8_t flag);
typedef void (*ScInsertFn)(uint8_t *f, void *card, int32_t zone, uint8_t front, uint8_t flag);
typedef uint64_t (*ScShuffleFn)(uint8_t *f, uint64_t a2, uint64_t zone);
typedef uint8_t *(*ScViewFn)(uint8_t *card);
typedef uint8_t *(*ScFindViewFn)(void *mgr, uint8_t *card);
typedef void *(*ScAnimMgrFn)(void);
typedef uint8_t (*ScBusyFn)(void *mgr, uint8_t acts);
typedef void (*ScViewSetFn)(uint8_t *view, uint32_t v);
typedef void (*ScViewFn1)(uint8_t *view);
typedef int32_t (*ScIndexFn)(uint8_t *card);
typedef uint64_t (*ScActFn)(uint8_t *act);
typedef uint8_t *(*ScFighterFn)(uint8_t *g, int seat);
typedef uint8_t (*ScValidFn)(uint8_t *card, uint16_t zone, uint8_t flag);

static ScCfg sc_cfg;
static volatile LONG sc_armed;
static int sc_state = SC_IDLE;
static int sc_in_setup;                  /* between sc_setup_begin (ours) and sc_setup_end: the deck check passes */
static int sc_hooked;                    /* first-player detour + stand phase mid hook in place */
static char sc_msg[220];                 /* the line at the top for a few seconds */
static ULONGLONG sc_msg_tick;
static int sc_msg_bad;
static ULONGLONG sc_wait_t0;
static int sc_missing, sc_added[2], sc_moved;
static char sc_dir[MAX_PATH];            /* self test: where the ini is */

static ScRemoveFn sc_zone_remove;        /* 0x1401365f0 */
static ScInsertFn sc_zone_insert;        /* 0x1401323c0 */
static ScShuffleFn sc_shuffle;           /* 0x1401370d0 */
static ScViewFn sc_card_view;            /* 0x1400f8ee0 */
static ScFindViewFn sc_find_view;        /* 0x140349f50 */
static ScAnimMgrFn sc_anim_mgr;          /* 0x1400c51e0 */
static ScBusyFn sc_busy;                 /* 0x14034aa60 */
static ScViewSetFn sc_view_cover, sc_view_zone, sc_view_index, sc_view_flags;   /* 0x140341f80 / 0x140342a90 / a80 / a70 */
static ScViewFn1 sc_view_snap;           /* 0x140342b60 */
static ScIndexFn sc_disp_index;          /* 0x1403560f0 */
static ScValidFn sc_valid;               /* 0x1401181e0 card_valid_in_zone (tokens: circles only) */
static ScActFn sc_first_orig;            /* 0x1400e1030 */
static ScFighterFn sc_fighter = rp_fighter;

#define SC_ZLIST(f, z)   ((f) + 0x470 + (size_t)(z) * 0x28)
#define SC_ZCOUNT(f, z)  (*(int32_t *)(SC_ZLIST(f, z) + 0xC))
#define SC_ZCARD(f, z, i) ((*(uint8_t ***)(SC_ZLIST(f, z) + 0x18))[i])
#define SC_FLAGS(c)      (*(uint32_t *)((uint8_t *)(c) + 0x5C))
#define SC_RETURN(c)     (*(uint16_t *)((uint8_t *)(c) + 0x24))

static void sc_path(char *out, size_t n, const char *name)
{
    if (sc_dir[0]) _snprintf_s(out, n, _TRUNCATE, "%s%s", sc_dir, name);
    else ai_path(out, n, name);
}

static void sc_say(int bad, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    _vsnprintf_s(sc_msg, sizeof sc_msg, _TRUNCATE, fmt, ap);
    va_end(ap);
    sc_msg_tick = GetTickCount64();
    sc_msg_bad = bad;
    elog("scenario: %s", sc_msg);
}

/* ---- settings ------------------------------------------------------------------------------------------------- */

static int sc_zone_ok(int z) { return (z >= 1 && z <= 6) || (z >= 8 && z <= 12) || z == 14 || (z >= 16 && z <= 18); }

static const char *sc_num(const char *p, long *out)
{
    long v = 0;
    int neg = 0, any = 0;
    while (*p == ' ' || *p == '\t') p++;
    if (*p == '-') { neg = 1; p++; }
    while (*p >= '0' && *p <= '9') { if (v < 100000000) v = v * 10 + (*p - '0'); p++; any = 1; }
    *out = any ? (neg ? -v : v) : SC_NONE;
    return p;
}

/* one "card = seat zone flags id|id" value; 0 = not a card line */
static int sc_parse_card(const char *p, ScCard *c)
{
    long seat, zone, flags, id;
    memset(c, 0, sizeof *c);
    p = sc_num(p, &seat); p = sc_num(p, &zone); p = sc_num(p, &flags);
    if (seat < 0 || seat > 1 || !sc_zone_ok((int)zone) || flags < 0 || flags > 31) return 0;
    c->seat = (uint8_t)seat; c->zone = (uint8_t)zone; c->flags = (uint8_t)flags;
    for (;;) {
        p = sc_num(p, &id);
        if (id == SC_NONE || id < 0 || id > 0x7FFFFFFF) break;
        if (c->nalt < SC_MAX_ALTS) c->alt[c->nalt++] = (uint32_t)id;
        while (*p == ' ' || *p == '\t') p++;
        if (*p != '|') break;
        p++;
    }
    if (!c->nalt) return 0;
    if (c->alt[0] == 0) c->nalt = 1;                 /* any card from the deck */
    if ((c->zone >= 1 && c->zone <= 6) && c->alt[0] == 0) return 0;   /* a circle needs a named card */
    if ((c->flags & SCF_LOCK) && !(c->zone >= 2 && c->zone <= 6)) return 0;   /* only rear-guards are locked */
    return 1;
}

static void sc_parse(const char *text, ScCfg *c)
{
    const char *p = text;
    memset(c, 0, sizeof *c);
    c->energy[0] = c->energy[1] = -1;
    c->keepride[0] = c->keepride[1] = 1;
    while (*p) {
        char key[24];
        size_t k = 0;
        long v;
        while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++;
        if (!*p) break;
        if (*p == ';' || *p == '#' || *p == '[') { while (*p && *p != '\n') p++; continue; }
        while (*p && *p != '=' && *p != '\n' && *p != ' ' && *p != '\t' && k + 1 < sizeof key) key[k++] = SC_LOWER(*p), p++;
        key[k] = 0;
        while (*p == ' ' || *p == '\t') p++;
        if (*p != '=') { c->bad++; while (*p && *p != '\n') p++; continue; }
        p++;
        while (*p == ' ' || *p == '\t') p++;
        if (strcmp(key, "name") == 0) {
            size_t m = 0;
            while (*p && *p != '\n' && *p != '\r' && m + 1 < sizeof c->name) c->name[m++] = (*p >= 32 && *p < 127) ? *p : '?', p++;
            while (m > 0 && (c->name[m - 1] == ' ' || c->name[m - 1] == '\t')) m--;
            c->name[m] = 0;
        } else if (strcmp(key, "card") == 0) {
            ScCard one;
            if (c->n < SC_MAX_CARDS && sc_parse_card(p, &one)) c->card[c->n++] = one;
            else c->bad++;
        } else {
            sc_num(p, &v);
            if (strcmp(key, "turn") == 0 && (v == 0 || v == 1)) c->turn = (int)v;
            else if (strcmp(key, "energy0") == 0 && v >= -1) c->energy[0] = v > SC_ENERGY_MAX ? SC_ENERGY_MAX : (int)v;
            else if (strcmp(key, "energy1") == 0 && v >= -1) c->energy[1] = v > SC_ENERGY_MAX ? SC_ENERGY_MAX : (int)v;
            else if (strcmp(key, "keepride0") == 0 && v != SC_NONE) c->keepride[0] = v != 0;
            else if (strcmp(key, "keepride1") == 0 && v != SC_NONE) c->keepride[1] = v != 0;
            else c->bad++;
        }
        while (*p && *p != '\n') p++;
    }
    if (!c->name[0]) strcpy_s(c->name, sizeof c->name, "(no name)");
}

/* 1 = the file is there and has at least one card */
static int sc_read_ini(ScCfg *c)
{
    static char buf[65536];
    char path[MAX_PATH];
    FILE *f = NULL;
    size_t n;
    sc_path(path, sizeof path, SC_INI);
    if (!path[0] || fopen_s(&f, path, "rb") != 0 || !f) return 0;
    n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    sc_parse(buf, c);
    return c->n > 0;
}

static int sc_in_fight(void) { return sc_state != SC_IDLE; }   /* selfplay.c sf_difficulty: Difficulty 2 */

/* ---- launch: the cards a scenario names go into the decks -------------------------------------------------------- */

static uint32_t *sc_deck_slot(uint8_t *deck, int i)   /* i 0-59 main, 60-69 ride, 70-99 extra */
{
    if (i < 60) return (uint32_t *)(deck + (size_t)i * 4);
    if (i < 70) return (uint32_t *)(deck + 0xF0 + (size_t)(i - 60) * 4);
    return (uint32_t *)(deck + 0x15C + (size_t)(i - 70) * 4);
}

static int sc_alt_has(const ScCard *e, uint32_t id)
{
    int a;
    if (!id) return 0;
    for (a = 0; a < e->nalt; a++) if (e->alt[a] == id) return 1;
    return 0;
}

/* the deck record of one seat (flat +0x10): every named card that is not in it replaces an unnamed main-deck card */
static int sc_deck_fix(uint8_t *deck, int seat)
{
    uint8_t claimed[100], need[SC_MAX_CARDS];
    int i, e, added = 0;
    uint32_t fv = *(uint32_t *)(deck + 0x1AC);      /* a Vintage deck's first vanguard slot: kept */
    memset(claimed, 0, sizeof claimed);
    memset(need, 0, sizeof need);
    for (e = 0; e < sc_cfg.n; e++) {                 /* pass 1: what is there already */
        const ScCard *c = &sc_cfg.card[e];
        if (c->seat != seat || (c->flags & SCF_TOKEN) || c->alt[0] == 0) continue;
        for (i = 0; i < 100; i++)
            if (!claimed[i] && sc_alt_has(c, *sc_deck_slot(deck, i) & 0x7FFFFFFFu)) { claimed[i] = 1; break; }
        if (i == 100) need[e] = 1;
    }
    for (e = 0; e < sc_cfg.n; e++) {                 /* pass 2: the rest replace unnamed main-deck cards, last first */
        if (!need[e]) continue;
        for (i = 59; i >= 0; i--) {
            uint32_t *s = sc_deck_slot(deck, i);
            if (claimed[i] || !(*s & 0x7FFFFFFFu) || (uint32_t)i == fv) continue;
            elog("scenario: seat %d deck: %u in for %u (main slot %d)", seat, sc_cfg.card[e].alt[0], *s & 0x7FFFFFFFu, i);
            *s = sc_cfg.card[e].alt[0];
            claimed[i] = 1;
            added++;
            break;
        }
        if (i < 0) elog("scenario: seat %d deck: no room for %u (every main-deck card is named)", seat, sc_cfg.card[e].alt[0]);
    }
    return added;
}

static void sc_off(const char *why)
{
    if (sc_armed) elog("scenario: off (%s)", why);
    InterlockedExchange(&sc_armed, 0);
}

static int sc_arm(void)
{
    ScCfg c;
    if (!sc_hooked) { sc_say(1, "SCENARIO is not available (its hooks are not installed: see vgdd2_engine.log)"); return 1; }
    if (!sc_read_ini(&c)) { sc_say(1, "SCENARIO: no " SC_INI " with cards next to VGDD2.exe (modding: python -E scenario.py set FILE)"); return 1; }
    sc_cfg = c;
    InterlockedExchange(&sc_armed, 1);
    elog("scenario: armed \"%s\" (%d cards, %d bad lines, turn %d)", c.name, c.n, c.bad, c.turn);
    return 1;
}

/* replay.c's launch hook: the CPU builder's FightParam, just before fight::Fight copies it */
static void sc_swap_setup(uint8_t *m, uint8_t *s)
{
    ScCfg c;
    int k;
    (void)m;
    if (!sc_armed || rp_mode != RP_OFF || sf_state != SF_OFF) return;
    if (*(int32_t *)(s + 0x4D0) != 0 || *(int32_t *)(s + 0x204) != 0 || *(int32_t *)(s + 0x268 + 0x204) != 1) {
        elog("scenario: not a plain CPU fight (kind %d, players %d / %d): left alone", *(int32_t *)(s + 0x4D0),
             *(int32_t *)(s + 0x204), *(int32_t *)(s + 0x268 + 0x204));
        return;
    }
    if (!sc_read_ini(&c)) { sc_say(1, "SCENARIO: " SC_INI " is gone or has no cards: a plain CPU fight"); return; }
    sc_cfg = c;
    sc_added[0] = sc_added[1] = 0;
    for (k = 0; k < 2 && sf_to_flat && rp_from_flat; k++) {
        uint8_t flat[RP_FLAT];
        memset(flat, 0, sizeof flat);
        sf_to_flat(s + k * 0x268, flat);
        sc_added[k] = sc_deck_fix(flat + 0x10, k);
        if (sc_added[k]) rp_from_flat(s + k * 0x268, flat);
    }
    if (!sf_to_flat || !rp_from_flat) elog("scenario: decks cannot be changed (record helpers missing): only cards already in them");
    *(uint8_t *)(s + 0x56C) = 0;                    /* no clock */
    sc_state = SC_LAUNCHING;
    sc_wait_t0 = 0;
    sc_missing = 0;
    elog("scenario: \"%s\" launching (%d + %d cards put into the decks, %d bad lines, seat %d goes first)",
         c.name, sc_added[0], sc_added[1], c.bad, c.turn);
}

/* replay.c's fight_setup hook, before the game's code: 1 = this fight is a scenario fight */
static int sc_setup_begin(uint8_t *param, int playing)
{
    if (sc_state == SC_LAUNCHING && !playing && rp_mode == RP_OFF && *(int32_t *)(param + 0x4D0) == 0) { sc_in_setup = 1; return 1; }
    sc_state = SC_IDLE;                             /* any other fight: a scenario never carries over */
    sc_in_setup = 0;
    return 0;
}

static void sc_setup_end(uint8_t *g, int ok)
{
    (void)g;
    sc_in_setup = 0;
    sc_state = ok ? SC_WAITING : SC_IDLE;
    sc_wait_t0 = 0;
    if (!ok) elog("scenario: the fight could not be set up");
}

/* v10.6.126, clanfmt.c's deck check detour (deck_is_valid 0x140284DD0): the check fight_setup makes (return
   0x14016E8F6) passes while a scenario fight is set up - its decks had cards swapped in, so 16 triggers / 4 copies /
   heal <= 4 may no longer hold, and a failed check ends the whole setup. -1 = not ours (the game's answer stands). */
static int sc_check_info(const void *ret, uint8_t ok)
{
    if (!sc_in_setup || ret != (const void *)RVA(0x14016e8f6)) return -1;
    if (!ok) elog("scenario: a deck breaks the deck rules after the swaps (triggers / copies): allowed in this fight");
    return 1;
}

/* ---- the fight: who goes first ------------------------------------------------------------------------------------ */

static uint64_t sc_first_hook(uint8_t *act)
{
    if (sc_state == SC_WAITING && act && *(int32_t *)(act + 0x120) == 0) {
        uint8_t *g = game();
        if (g) {
            elog("scenario: rock-paper-scissors said seat %d goes first; seat %d does", *(uint16_t *)(g + 0x6A8), sc_cfg.turn);
            *(uint16_t *)(g + 0x6A8) = (uint16_t)sc_cfg.turn;
            *(uint16_t *)(g + 0x33D8) = (uint16_t)sc_cfg.turn;
        }
    }
    return sc_first_orig(act);
}

/* ---- the fight: the board ----------------------------------------------------------------------------------------- */

/* where a named card is taken from, lower first; -1 = never (out of game, crest, token pool, fighter, energy,
   markers, gauge) */
static int sc_rank(int zone, const ScCard *e)
{
    if (e->flags & SCF_TOKEN) return zone == 21 ? 0 : (zone >= 1 && zone <= 6) ? 1 : -1;
    if (zone == e->zone) return 0;
    switch (zone) {
    case 8: return 1;
    case 9: return 2;
    case 16: return 3;
    case 1: case 2: case 3: case 4: case 5: case 6: return 4;
    case 7: case 10: case 11: case 12: case 13: case 14: case 17: case 20: case 23: case 24: case 25: return 5;
    case 18: return 6;
    default: return -1;
    }
}

static void sc_move(uint8_t *f, uint8_t *c, int zone, int front)
{
    sc_zone_remove(f, c, 1);
    sc_zone_insert(f, c, zone, (uint8_t)front, 1);
    sc_moved++;
}

/* bits 0 standing / 1 face up / 0x400 locked; every moved card is unlocked unless the file locks it */
static void sc_set_face(uint8_t *c, uint32_t bits) { SC_FLAGS(c) = (SC_FLAGS(c) & ~(3u | SC_LOCKED)) | (bits & (3u | SC_LOCKED)); }

/* the flags a card gets in a zone: bit 0 standing, bit 1 face up; sample[] = what the game gave hand / deck / ride */
static uint32_t sc_face_for(int zone, int flags, const int32_t *sample)
{
    switch (zone) {
    case 8: return sample[0] >= 0 ? (uint32_t)sample[0] : 0;
    case 9: return sample[1] >= 0 ? (uint32_t)sample[1] : 0;
    case 16: return sample[2] >= 0 ? (uint32_t)sample[2] : 0;
    case 18: return (flags & SCF_UP) ? 3 : 1;
    case 12: case 14: return (flags & SCF_DOWN) ? 1 : 3;
    default:
        if (zone >= 2 && zone <= 6 && (flags & SCF_LOCK)) return SC_LOCKED | 1;   /* face down, standing, locked */
        if (zone >= 1 && zone <= 6) return (flags & SCF_REST) ? 2 : 3;
        return 3;
    }
}

static int sc_view_zone_creates(int zone) { return zone != 8 && zone != 16 && zone != 18 && zone != 21 && zone != 26; }

/* every view of a seat's cards back in step with its zone and index, then put at that place */
static void sc_views(uint8_t *f)
{
    void *mgr = sc_anim_mgr ? sc_anim_mgr() : NULL;
    int z, i;
    if (!mgr) return;
    for (z = 1; z <= 26; z++) {
        int n = SC_ZCOUNT(f, z);
        if (z == 15 || z == 19 || z == 22 || n <= 0 || n > 400) continue;
        for (i = 0; i < n; i++) {
            uint8_t *c = SC_ZCARD(f, z, i), *v;
            if (!c) continue;
            v = sc_view_zone_creates(z) ? sc_card_view(c) : sc_find_view(mgr, c);
            if (!v) continue;
            sc_view_cover(v, 0);
            sc_view_zone(v, (uint32_t)z);
            sc_view_index(v, (uint32_t)sc_disp_index(c));
            sc_view_flags(v, SC_FLAGS(c));
            sc_view_snap(v);
        }
    }
}

static int sc_lay_out(uint8_t *f, int seat)
{
    uint8_t *arr = *(uint8_t **)(f + 0x460), *pick[SC_MAX_CARDS], *taken;
    int n = *(int32_t *)(f + 0x454), e, i, z, missing = 0, have_vc = 0, energy;
    int32_t sample[3] = {-1, -1, -1};
    static const int sample_zone[3] = {8, 9, 16};
    if (!arr || n <= 0 || n > 400) return 0;
    taken = (uint8_t *)calloc((size_t)n, 1);
    if (!taken) return 0;
    for (i = 0; i < 3; i++)                          /* face / stand bits the game gives deck, hand, ride-deck cards */
        if (SC_ZCOUNT(f, sample_zone[i]) > 0 && SC_ZCARD(f, sample_zone[i], 0))
            sample[i] = (int32_t)(SC_FLAGS(SC_ZCARD(f, sample_zone[i], 0)) & 3u);

    /* 1. an instance for every named card */
    for (e = 0; e < sc_cfg.n; e++) {
        const ScCard *c = &sc_cfg.card[e];
        int best = -1, best_rank = 99;
        pick[e] = NULL;
        if (c->seat != seat || c->alt[0] == 0) continue;
        if (c->zone == 1) have_vc = 1;
        for (i = 0; i < n; i++) {
            uint8_t *x = arr + (size_t)i * SC_CARD_STRIDE;
            int r;
            if (taken[i] || !sc_alt_has(c, FC_ID(x))) continue;
            r = sc_rank(CARD_ZONE(x), c);
            if (r >= 0 && r < best_rank) { best = i; best_rank = r; }
        }
        if (best < 0) {
            missing++;
            elog("scenario: seat %d: no card %u for zone %d", seat, c->alt[0], c->zone);
            continue;
        }
        taken[best] = 1;
        pick[e] = arr + (size_t)best * SC_CARD_STRIDE;
    }
    /* 2. every other card back to the deck (tokens to the token pool) */
    for (i = 0; i < n; i++) {
        uint8_t *x = arr + (size_t)i * SC_CARD_STRIDE;
        z = CARD_ZONE(x);
        if (taken[i]) continue;
        if (z == 1 && !have_vc) continue;            /* no vanguard named: the game's stays (all of its circle) */
        if (z == 16 && sc_cfg.keepride[seat]) continue;
        if ((z >= 1 && z <= 7) || (z >= 9 && z <= 14) || z == 16 || z == 17 || z == 20 || (z >= 23 && z <= 25)) {
            if (sc_valid && !sc_valid(x, 8, 0)) {   /* a token: home, as the game's moves do (move_apply_flags) */
                if (SC_RETURN(x)) sc_move(f, x, SC_RETURN(x), 0);
            }
            else { sc_move(f, x, 8, 0); sc_set_face(x, sc_face_for(8, 0, sample)); }
        }
    }
    /* 3. named cards outside the deck */
    for (e = 0; e < sc_cfg.n; e++) {
        const ScCard *c = &sc_cfg.card[e];
        if (!pick[e] || c->zone == 8) continue;
        sc_move(f, pick[e], c->zone, 0);
        sc_set_face(pick[e], sc_face_for(c->zone, c->flags, sample));
    }
    /* 4. the rest of the deck shuffled; "any card" entries from its top (named deck cards left alone) */
    if (sc_shuffle && SC_ZCOUNT(f, 8) > 1) sc_shuffle(f, 0, 8);
    for (e = 0; e < sc_cfg.n; e++) {
        const ScCard *c = &sc_cfg.card[e];
        int k, got = 0;
        if (c->seat != seat || c->alt[0] != 0) continue;
        for (k = 0; k < SC_ZCOUNT(f, 8); k++) {
            uint8_t *x = SC_ZCARD(f, 8, k);
            int idx = (int)((x - arr) / SC_CARD_STRIDE);
            if (idx >= 0 && idx < n && taken[idx]) continue;
            if (idx >= 0 && idx < n) taken[idx] = 1;
            if (c->zone != 8) { sc_move(f, x, c->zone, 0); sc_set_face(x, sc_face_for(c->zone, c->flags, sample)); }
            got = 1;
            break;
        }
        if (!got) { missing++; elog("scenario: seat %d: the deck ran out for an \"any card\" in zone %d", seat, c->zone); }
    }
    /* 5. named deck cards on top, the first one named on the very top */
    for (e = sc_cfg.n - 1; e >= 0; e--) {
        const ScCard *c = &sc_cfg.card[e];
        if (!pick[e] || c->zone != 8) continue;
        sc_move(f, pick[e], 8, 1);
        sc_set_face(pick[e], sc_face_for(8, 0, sample));
    }
    /* 6. energy: token cards 6351 between the token pool and the energy zone */
    energy = sc_cfg.energy[seat];
    if (energy >= 0) {
        for (i = 0; i < n && SC_ZCOUNT(f, 26) < energy; i++) {
            uint8_t *x = arr + (size_t)i * SC_CARD_STRIDE;
            if (FC_ID(x) == SC_ENERGY_ID && CARD_ZONE(x) == 21) sc_move(f, x, 26, 0);
        }
        for (i = n - 1; i >= 0 && SC_ZCOUNT(f, 26) > energy; i--) {
            uint8_t *x = arr + (size_t)i * SC_CARD_STRIDE;
            if (CARD_ZONE(x) == 26 && FC_ID(x) == SC_ENERGY_ID) sc_move(f, x, 21, 0);
        }
        if (SC_ZCOUNT(f, 26) != energy) elog("scenario: seat %d: energy %d of %d (not enough energy cards in the token pool)", seat, SC_ZCOUNT(f, 26), energy);
    }
    free(taken);
    elog("scenario: seat %d laid out: VC %d, RC %d %d %d %d %d, hand %d, soul %d, drop %d, damage %d, bind %d, order %d, deck %d, "
         "ride deck %d, energy %d%s", seat, SC_ZCOUNT(f, 1), SC_ZCOUNT(f, 3), SC_ZCOUNT(f, 2), SC_ZCOUNT(f, 4), SC_ZCOUNT(f, 5),
         SC_ZCOUNT(f, 6), SC_ZCOUNT(f, 9), SC_ZCOUNT(f, 10), SC_ZCOUNT(f, 11), SC_ZCOUNT(f, 12), SC_ZCOUNT(f, 14), SC_ZCOUNT(f, 17),
         SC_ZCOUNT(f, 8), SC_ZCOUNT(f, 16), SC_ZCOUNT(f, 26), missing ? " (some cards not found)" : "");
    return missing;
}

static void sc_apply(uint8_t *g)
{
    int k;
    sc_missing = 0;
    sc_moved = 0;
    for (k = 0; k < 2; k++) {
        uint8_t *f = sc_fighter(g, k);
        if (f) sc_missing += sc_lay_out(f, k);
        else { sc_missing++; elog("scenario: seat %d has no fighter", k); }
    }
    for (k = 0; k < 2; k++) {
        uint8_t *f = sc_fighter(g, k);
        if (f) GUARDED("scenario views", sc_views(f));
    }
    ai_notes_reset();                                /* aibridge.c: the opening is forgotten */
    if (sc_missing) sc_say(1, "SCENARIO \"%s\": %d card(s) could not be placed (vgdd2_engine.log says which)", sc_cfg.name, sc_missing);
    else sc_say(0, "SCENARIO \"%s\" laid out (%d cards moved)", sc_cfg.name, sc_moved);
}

/* FightStandPhase update, case 0, just before it jumps to the phase start */
static void sc_stand_cb(Regs *r)
{
    uint8_t *act = (uint8_t *)r->rsi, *g;
    void *mgr;
    ULONGLONG now;
    if (sc_state != SC_WAITING || !act) return;
    g = game();
    if (!g || TURN_PLAYER(g) != (uint16_t)sc_cfg.turn) return;   /* the other seat's turn 1: wait for ours */
    now = GetTickCount64();
    mgr = sc_anim_mgr ? sc_anim_mgr() : NULL;
    if (mgr && sc_busy && sc_busy(mgr, 1) && (!sc_wait_t0 || now - sc_wait_t0 < SC_WAIT_MS)) {
        if (!sc_wait_t0) sc_wait_t0 = now;
        r->resume = (uint64_t)RVA(SC_STAND_EXIT);    /* this state again next frame */
        return;
    }
    if (sc_wait_t0) elog("scenario: waited %llu ms for the card animations", now - sc_wait_t0);
    *(int32_t *)(act + 0x120) = 0;                  /* the phase start does its work on the state's frame 0 only */
    sc_state = SC_DONE;
    GUARDED("scenario lay out", sc_apply(g));
}

/* ---- the line at the top, F6 ------------------------------------------------------------------------------------- */

static int sc_visible(void)
{
    ULONGLONG now = GetTickCount64();
    if (!rp_overlay) return 0;
    if (sc_msg[0] && now - sc_msg_tick < 7000) return 1;
    return sc_armed && rp_cpu_menu && now - rp_cpu_tick < 250 && !rp_panel;
}

static void sc_draw(void)
{
    char buf[260];
    float w, y0 = 52, y1 = 92;
    ULONGLONG now = GetTickCount64();
    int bad = 0;
    if (sc_msg[0] && now - sc_msg_tick < 7000) { strcpy_s(buf, sizeof buf, sc_msg); bad = sc_msg_bad; }
    else _snprintf_s(buf, sizeof buf, _TRUNCATE, "SCENARIO armed: \"%s\" - %s first. Start a CPU fight.  (F6: off)", sc_cfg.name,
                     sc_cfg.turn ? "the CPU goes" : "you go");
    w = df_text_w(buf, 24);
    rp_box(960 - w / 2 - 18, y0, 960 + w / 2 + 18, y1, DF_RGBA(26, 30, 42, 230), DF_RGBA(10, 12, 18, 230), 1.4f, DF_RGBA(130, 136, 152, 255));
    df_text(960, y0 + 8, 24, buf, bad ? DF_RGBA(255, 120, 100, 255) : DF_RGBA(120, 220, 255, 255), 2);
}

/* WM_KEYDOWN in the game's window (replay.c rp_on_message); 1 = the key is ours */
static int sc_on_key(WPARAM wp, LPARAM lp)
{
    if (wp != VK_F6 || (lp & (1 << 30))) return 0;
    if (rp_mode != RP_OFF || !rp_menu_visible() || !rp_cpu_idle || rp_panel) return 0;   /* only on the CPU FIGHT screen */
    if (sc_armed) { sc_off("F6"); sc_say(0, "SCENARIO off"); return 1; }
    return sc_arm();
}

/* ---- install ------------------------------------------------------------------------------------------------------ */

static const uint8_t sc_first_bytes[] = {0x40, 0x55, 0x41, 0x55, 0x48, 0x83, 0xEC, 0x48, 0x83, 0xB9, 0x20, 0x01, 0x00, 0x00, 0x00};
static const uint8_t sc_stand_bytes[] = {0x48, 0x8B, 0xCE, 0x48, 0x8B, 0x5C, 0x24, 0x60, 0x48, 0x83, 0xC4, 0x20, 0x41, 0x5F};

static int sc_exit_ok(void)
{
    static const uint8_t exit_bytes[] = {0x48, 0x8B, 0x5C, 0x24, 0x60, 0x48, 0x83, 0xC4, 0x20, 0x41, 0x5F, 0x41, 0x5E, 0x5F, 0x5E,
                                         0x5D, 0xC3};
    static const uint8_t after_site[] = {0x41, 0x5E, 0x5F, 0x5E, 0x5D, 0xE9};   /* the rest of the site's own epilogue */
    return memcmp(RVA(SC_STAND_EXIT), exit_bytes, sizeof exit_bytes) == 0 && memcmp(RVA(SC_STAND_SITE + 14), after_site, sizeof after_site) == 0;
}

static void install_scenario(void)
{
    if (!rp_hooked || !rp_controls) { elog("scenario: NOT installed (replay.c's hooks are missing)"); return; }
    if (!sc_exit_ok()) { elog("scenario: NOT installed (the stand phase epilogue is not as expected)"); return; }
    sc_zone_remove = (ScRemoveFn)RVA(0x1401365f0);
    sc_zone_insert = (ScInsertFn)RVA(0x1401323c0);
    sc_shuffle = (ScShuffleFn)RVA(0x1401370d0);
    sc_card_view = (ScViewFn)RVA(0x1400f8ee0);
    sc_find_view = (ScFindViewFn)RVA(0x140349f50);
    sc_anim_mgr = (ScAnimMgrFn)RVA(0x1400c51e0);
    sc_busy = (ScBusyFn)RVA(0x14034aa60);
    sc_view_cover = (ScViewSetFn)RVA(0x140341f80);
    sc_view_zone = (ScViewSetFn)RVA(0x140342a90);
    sc_view_index = (ScViewSetFn)RVA(0x140342a80);
    sc_view_flags = (ScViewSetFn)RVA(0x140342a70);
    sc_view_snap = (ScViewFn1)RVA(0x140342b60);
    sc_disp_index = (ScIndexFn)RVA(0x1403560f0);
    sc_valid = (ScValidFn)RVA(0x1401181e0);
    sc_first_orig = (ScActFn)hook("scenario first player", RVA(0x1400e1030), sc_first_bytes, sizeof sc_first_bytes, (void *)sc_first_hook);
    if (!sc_first_orig) { elog("scenario: NOT installed (first player site)"); return; }
    if (!mid_hook("scenario stand phase", RVA(SC_STAND_SITE), sc_stand_bytes, sizeof sc_stand_bytes, sc_stand_cb)) {
        elog("scenario: stand phase site differs: installed without the board layout (useless): off");
        return;
    }
    sc_hooked = 1;
    elog("scenario: installed (F6 on the CPU FIGHT screen, only with " SC_INI ")");
}

/* ---- self test ---------------------------------------------------------------------------------------------------- */

#define T_SC_CARDS 70
static uint8_t *t_sc_f[2], *t_sc_arr[2], *t_sc_list[2][36][T_SC_CARDS];
static int t_sc_views, t_sc_snaps, t_sc_busy, t_sc_shuffles;
static uint8_t t_sc_view[0x700];

static void t_sc_remove(uint8_t *f, void *card, uint8_t flag)
{
    uint8_t *c = (uint8_t *)card;
    int z = CARD_ZONE(c), n, i;
    (void)flag;
    if (z <= 0 || z > 35) return;
    n = SC_ZCOUNT(f, z);
    for (i = 0; i < n; i++)
        if (SC_ZCARD(f, z, i) == c) {
            memmove(&SC_ZCARD(f, z, i), &SC_ZCARD(f, z, i + 1), (size_t)(n - i - 1) * sizeof(uint8_t *));
            SC_ZCOUNT(f, z) = n - 1;
            break;
        }
    *(uint16_t *)(c + 0x22) = (uint16_t)z;
    CARD_ZONE(c) = 0;
}
static void t_sc_insert(uint8_t *f, void *card, int32_t zone, uint8_t front, uint8_t flag)
{
    uint8_t *c = (uint8_t *)card;
    int n = SC_ZCOUNT(f, zone);
    (void)flag;
    if (n >= T_SC_CARDS) return;
    if (front) { memmove(&SC_ZCARD(f, zone, 1), &SC_ZCARD(f, zone, 0), (size_t)n * sizeof(uint8_t *)); SC_ZCARD(f, zone, 0) = c; }
    else SC_ZCARD(f, zone, n) = c;
    SC_ZCOUNT(f, zone) = n + 1;
    CARD_ZONE(c) = (uint16_t)zone;
}
static uint64_t t_sc_shuffle(uint8_t *f, uint64_t a2, uint64_t zone)    /* reverses the list: predictable */
{
    int n = SC_ZCOUNT(f, (int)zone), i;
    (void)a2;
    t_sc_shuffles++;
    for (i = 0; i < n / 2; i++) { uint8_t *t = SC_ZCARD(f, (int)zone, i); SC_ZCARD(f, (int)zone, i) = SC_ZCARD(f, (int)zone, n - 1 - i); SC_ZCARD(f, (int)zone, n - 1 - i) = t; }
    return 0;
}
static uint8_t *t_sc_card_view(uint8_t *card) { (void)card; t_sc_views++; return t_sc_view; }
static uint8_t *t_sc_find_view(void *mgr, uint8_t *card) { (void)mgr; (void)card; return NULL; }
static void *t_sc_anim_mgr(void) { return t_sc_view; }
static uint8_t t_sc_busy_fn(void *mgr, uint8_t acts) { (void)mgr; (void)acts; return (uint8_t)(t_sc_busy > 0 ? t_sc_busy-- : 0); }
static void t_sc_view_set(uint8_t *view, uint32_t v) { (void)view; (void)v; }
static void t_sc_snap(uint8_t *view) { (void)view; t_sc_snaps++; }
static int32_t t_sc_index(uint8_t *card) { (void)card; return 0; }
static uint8_t *t_sc_fighter(uint8_t *g, int seat) { (void)g; return seat >= 0 && seat < 2 ? t_sc_f[seat] : NULL; }
static uint64_t t_sc_first(uint8_t *act) { (void)act; return 7; }
static uint8_t t_sc_valid(uint8_t *card, uint16_t zone, uint8_t flag) { (void)flag; return !(SC_RETURN(card) == 21 && zone == 8); }

/* a fighter with `n` cards: ids from ids[], zones from zones[] (id 0 = 1000 + i, zone 0 = deck) */
static void t_sc_make(int k, int n, const uint32_t *ids, const uint16_t *zones)
{
    int i, z;
    memset(t_sc_f[k], 0, 0x1000);
    memset(t_sc_arr[k], 0, (size_t)T_SC_CARDS * SC_CARD_STRIDE);
    *(int32_t *)(t_sc_f[k] + 0x454) = n;
    *(uint8_t **)(t_sc_f[k] + 0x460) = t_sc_arr[k];
    for (z = 0; z < 36; z++) *(uint8_t ***)(SC_ZLIST(t_sc_f[k], z) + 0x18) = t_sc_list[k][z];
    for (i = 0; i < n; i++) {
        uint8_t *c = t_sc_arr[k] + (size_t)i * SC_CARD_STRIDE;
        uint16_t zone = zones && zones[i] ? zones[i] : 8;
        *(uint32_t *)(c + 0x18) = ids && ids[i] ? ids[i] : 1000u + (uint32_t)i;
        *(uint16_t *)(c + 0x24) = zone == 21 ? 21 : zone == 16 ? 16 : 8;
        SC_FLAGS(c) = zone == 9 ? 2u : zone == 8 ? 0u : 3u;
        CARD_ZONE(c) = 0;
        t_sc_insert(t_sc_f[k], c, zone, 0, 1);
    }
}

static int t_sc_has(int k, int zone, uint32_t id)
{
    int i;
    for (i = 0; i < SC_ZCOUNT(t_sc_f[k], zone); i++) if (FC_ID(SC_ZCARD(t_sc_f[k], zone, i)) == id) return 1;
    return 0;
}

static void self_test_scenario(void)
{
    ScCfg c, keep = sc_cfg;
    ScRemoveFn r0 = sc_zone_remove; ScInsertFn i0 = sc_zone_insert; ScShuffleFn s0 = sc_shuffle; ScViewFn v0 = sc_card_view;
    ScFindViewFn fv0 = sc_find_view; ScAnimMgrFn am0 = sc_anim_mgr; ScBusyFn b0 = sc_busy; ScViewSetFn vc0 = sc_view_cover,
    vz0 = sc_view_zone, vi0 = sc_view_index, vf0 = sc_view_flags; ScViewFn1 sn0 = sc_view_snap; ScIndexFn di0 = sc_disp_index;
    ScActFn fo0 = sc_first_orig; ScFighterFn fg0 = sc_fighter; ScValidFn va0 = sc_valid;
    SfToFlatFn tf0 = sf_to_flat; RpFromFlatFn ff0 = rp_from_flat;
    uint8_t *g0 = g_test_game, *g = t_rp_game, *param = NULL, act[0x200], deck[0x250];
    char path[MAX_PATH];
    FILE *f = NULL;
    Regs regs;
    int k, i, state0 = sc_state, armed0 = sc_armed, hooked0 = sc_hooked;
    uint32_t ids0[T_SC_CARDS];
    uint16_t zones0[T_SC_CARDS];
    elog("scenario self test");
    CHECK(sc_hooked && RVA(0x1400e1030)[0] == 0xFF && RVA(SC_STAND_SITE)[0] == 0xFF && sc_exit_ok(),
          "scenario: first player detour + stand phase mid hook installed, epilogue as expected");

    /* settings */
    sc_parse("; comment\r\nname = Alcasal soul test  \nturn = 1\nenergy0 = 3\nenergy1 = 99\nkeepride1 = 0\n"
             "card = 0 1 0 17005\ncard = 0 10 0 17060|17061\ncard = 1 12 1 500\ncard = 0 8 0 0\ncard = 1 3 2 0\n"
             "card = 2 1 0 5\ncard = 0 7 0 5\ncard = 0 1 16 5\nbogus = 1\nnoequals\n", &c);
    CHECK(strcmp(c.name, "Alcasal soul test") == 0 && c.turn == 1 && c.energy[0] == 3 && c.energy[1] == SC_ENERGY_MAX &&
          c.keepride[0] == 1 && c.keepride[1] == 0, "scenario: ini name / turn / energy (capped at 10) / keepride");
    CHECK(c.n == 4 && c.card[0].zone == 1 && c.card[0].alt[0] == 17005 && c.card[1].nalt == 2 && c.card[1].alt[1] == 17061 &&
          c.card[2].seat == 1 && c.card[2].flags == SCF_DOWN && c.card[3].alt[0] == 0 && c.bad == 6,
          "scenario: card lines (alternatives, flags, any-card); refused: any-card on a circle, seat 2, guardian circle, a locked vanguard, unknown keys");

    /* deck records: missing cards replace unnamed main-deck cards from the end; present ones are kept */
    memset(deck, 0, sizeof deck);
    for (i = 0; i < 50; i++) *sc_deck_slot(deck, i) = 100u + (uint32_t)i;
    *sc_deck_slot(deck, 7) = 500u | 0x80000000u;    /* a flagged copy of a named card */
    *sc_deck_slot(deck, 60) = 900u;                  /* ride deck */
    *(uint32_t *)(deck + 0x1AC) = 49;                /* (a Vintage first vanguard slot) */
    memset(&sc_cfg, 0, sizeof sc_cfg);
    sc_cfg.n = 5;
    sc_cfg.card[0].seat = 0; sc_cfg.card[0].zone = 1; sc_cfg.card[0].nalt = 1; sc_cfg.card[0].alt[0] = 900;   /* in the ride deck */
    sc_cfg.card[1].seat = 0; sc_cfg.card[1].zone = 9; sc_cfg.card[1].nalt = 2; sc_cfg.card[1].alt[0] = 777; sc_cfg.card[1].alt[1] = 500;
    sc_cfg.card[2].seat = 0; sc_cfg.card[2].zone = 9; sc_cfg.card[2].nalt = 1; sc_cfg.card[2].alt[0] = 148;   /* slot 48: kept, not replaced */
    sc_cfg.card[3].seat = 0; sc_cfg.card[3].zone = 11; sc_cfg.card[3].nalt = 1; sc_cfg.card[3].alt[0] = 4242;
    sc_cfg.card[4].seat = 0; sc_cfg.card[4].zone = 3; sc_cfg.card[4].nalt = 1; sc_cfg.card[4].flags = SCF_TOKEN; sc_cfg.card[4].alt[0] = 6000;
    CHECK(sc_deck_fix(deck, 0) == 1 && *sc_deck_slot(deck, 47) == 4242 && *sc_deck_slot(deck, 48) == 148 && *sc_deck_slot(deck, 49) == 149 &&
          (*sc_deck_slot(deck, 7) & 0x7FFFFFFFu) == 500 && *sc_deck_slot(deck, 60) == 900,
          "scenario: deck fix: 1 missing card in for the last unnamed main card (named / first-vanguard slots and tokens skipped)");

    /* launch + setup with a scratch ini */
    GetTempPathA(MAX_PATH, sc_dir);
    strcat_s(sc_dir, MAX_PATH, "vgdd2_scenario_selftest\\");
    CreateDirectoryA(sc_dir, NULL);
    sc_path(path, sizeof path, SC_INI);
    DeleteFileA(path);
    param = (uint8_t *)calloc(1, 0x678);
    for (k = 0; k < 2; k++) { t_sc_f[k] = (uint8_t *)calloc(1, 0x1000); t_sc_arr[k] = (uint8_t *)calloc(T_SC_CARDS, SC_CARD_STRIDE); }
    if (!param || !t_sc_f[0] || !t_sc_f[1] || !t_sc_arr[0] || !t_sc_arr[1]) { CHECK(0, "scenario: scratch memory"); goto done; }
    sc_hooked = 1;
    sc_off("self test");
    sc_msg[0] = 0;
    CHECK(sc_arm() == 1 && !sc_armed && strstr(sc_msg, "no " SC_INI) != NULL, "scenario: without the file F6 arms nothing (and says why)");
    if (fopen_s(&f, path, "wb") == 0 && f) {
        fputs("name = test\nturn = 0\nenergy0 = 2\n"
              "card = 0 1 0 17005\n"             /* VC: from the ride deck */
              "card = 0 3 2 17010\n"             /* RC front left, rested */
              "card = 0 10 0 17020\ncard = 0 10 0 17021\n"   /* soul */
              "card = 0 9 0 17030\ncard = 0 9 0 0\n"        /* hand: one named + one any */
              "card = 0 12 1 17040\ncard = 0 12 0 17041\n"  /* damage: face down + face up */
              "card = 0 8 0 17050\ncard = 0 8 0 17051\n"    /* deck top: 17050 then 17051 */
              "card = 0 4 4 6100\n"              /* a token from the token pool */
              "card = 1 1 0 2001\ncard = 1 11 0 2002\ncard = 1 9 0 9999\n"   /* CPU: VC, drop, a card nowhere */
              "card = 1 5 16 2005\n", f);       /* CPU: a locked rear-guard */
        fclose(f);
    }
    CHECK(sc_arm() == 1 && sc_armed && sc_cfg.n == 15, "scenario: armed from the ini");
    sf_to_flat = NULL; rp_from_flat = NULL;          /* the deck records were checked above; here only the flow */
    memset(param, 0, 0x678);
    *(int32_t *)(param + 0x268 + 0x204) = 1;
    *(uint8_t *)(param + 0x56C) = 1;
    sc_swap_setup(NULL, param);
    CHECK(sc_state == SC_LAUNCHING && param[0x56C] == 0 && sc_in_fight(), "scenario: launch: a plain CPU fight becomes a scenario fight, no clock");
    CHECK(sc_setup_begin(param, 1) == 0 && sc_state == SC_IDLE, "scenario: a replay set up instead is left alone (and drops it)");
    sc_swap_setup(NULL, param);
    CHECK(sc_setup_begin(param, 0) == 1, "scenario: its fight setup is recognised");
    CHECK(sc_check_info(RVA(0x14016e8f6), 0) == 1 && sc_check_info(RVA(0x14016e8f6), 1) == 1 &&
          sc_check_info(RVA(0x14028c6ee), 0) == -1 && RVA(0x14016e8f1)[0] == 0xE8,
          "scenario: during its setup fight_setup's deck check passes (swapped decks); other deck checks are the game's");
    sc_setup_end(g, 1);
    CHECK(sc_check_info(RVA(0x14016e8f6), 0) == -1, "scenario: after the setup the deck check is the game's again");
    CHECK(sc_state == SC_WAITING, "scenario: set up, waiting for the first turn");

    /* first player */
    memset(g, 0, sizeof t_rp_game);
    g_test_game = g;
    *(uint16_t *)(g + 0x6A8) = 1; *(uint16_t *)(g + 0x33D8) = 1;
    sc_first_orig = t_sc_first;
    memset(act, 0, sizeof act);
    *(int32_t *)(act + 0x120) = 3;
    CHECK(sc_first_hook(act) == 7 && *(uint16_t *)(g + 0x6A8) == 1, "scenario: first player: only on the state's first frame");
    *(int32_t *)(act + 0x120) = 0;
    CHECK(sc_first_hook(act) == 7 && *(uint16_t *)(g + 0x6A8) == 0 && *(uint16_t *)(g + 0x33D8) == 0,
          "scenario: first player and turn player set to the scenario's seat before the first hands");

    /* boards: seat 0 = 60 cards (ride deck 4 incl. 17005 on VC? no: first vanguard 17000 on VC), seat 1 = 50 */
    for (i = 0; i < T_SC_CARDS; i++) { ids0[i] = 0; zones0[i] = 0; }
    ids0[0] = 17000; zones0[0] = 1;                  /* the first vanguard */
    ids0[1] = 17005; zones0[1] = 16; ids0[2] = 17006; zones0[2] = 16; ids0[3] = 17007; zones0[3] = 16;
    ids0[4] = 17010; ids0[5] = 17020; ids0[6] = 17021; ids0[7] = 17030; zones0[7] = 9; ids0[8] = 17040; ids0[9] = 17041;
    ids0[10] = 17050; ids0[11] = 17051;
    for (i = 12; i < 17; i++) zones0[i] = 9;        /* the rest of the opening hand */
    ids0[55] = 6100; zones0[55] = 21; ids0[56] = SC_ENERGY_ID; zones0[56] = 21; ids0[57] = SC_ENERGY_ID; zones0[57] = 21;
    ids0[58] = SC_ENERGY_ID; zones0[58] = 21; ids0[59] = 7777; zones0[59] = 22;   /* fighter card: never moved */
    t_sc_make(0, 60, ids0, zones0);
    for (i = 0; i < T_SC_CARDS; i++) { ids0[i] = 0; zones0[i] = 0; }
    ids0[0] = 2000; zones0[0] = 1; ids0[1] = 2001; ids0[2] = 2002; zones0[2] = 9; ids0[3] = 2003; zones0[3] = 16;
    ids0[4] = 6200; zones0[4] = 3;                  /* a token left on a rear-guard circle */
    ids0[5] = 2005;
    t_sc_make(1, 50, ids0, zones0);
    SC_RETURN(t_sc_arr[1] + 4 * SC_CARD_STRIDE) = 21;
    sc_zone_remove = t_sc_remove; sc_zone_insert = t_sc_insert; sc_shuffle = t_sc_shuffle; sc_card_view = t_sc_card_view;
    sc_find_view = t_sc_find_view; sc_anim_mgr = t_sc_anim_mgr; sc_busy = t_sc_busy_fn; sc_view_cover = sc_view_zone =
    sc_view_index = sc_view_flags = t_sc_view_set; sc_view_snap = t_sc_snap; sc_disp_index = t_sc_index; sc_fighter = t_sc_fighter;
    sc_valid = t_sc_valid;

    /* the stand phase: the other seat's turn waits; busy animations make it come back next frame */
    memset(&regs, 0, sizeof regs);
    regs.rsi = (uint64_t)act;
    *(uint16_t *)(g + 0x33D8) = 1;
    sc_stand_cb(&regs);
    CHECK(sc_state == SC_WAITING && regs.resume == 0 && SC_ZCOUNT(t_sc_f[0], 9) == 6, "scenario: the CPU's turn 1 is left alone");
    *(uint16_t *)(g + 0x33D8) = 0;
    t_sc_busy = 1;
    sc_stand_cb(&regs);
    CHECK(sc_state == SC_WAITING && regs.resume == (uint64_t)RVA(SC_STAND_EXIT), "scenario: card animations still running: state 0 again next frame");
    regs.resume = 0;
    *(int32_t *)(act + 0x120) = 1;
    t_sc_views = t_sc_snaps = t_sc_shuffles = 0;
    sc_stand_cb(&regs);
    CHECK(sc_state == SC_DONE && regs.resume == 0 && *(int32_t *)(act + 0x120) == 0, "scenario: laid out, then the phase start runs on a fresh frame 0");
    CHECK(SC_ZCOUNT(t_sc_f[0], 1) == 1 && FC_ID(SC_ZCARD(t_sc_f[0], 1, 0)) == 17005 && t_sc_has(0, 8, 17000) &&
          SC_ZCOUNT(t_sc_f[0], 16) == 2 && t_sc_has(0, 16, 17006),
          "scenario: VC from the ride deck; the first vanguard to the deck; the other ride-deck cards stay (keepride)");
    CHECK(SC_ZCOUNT(t_sc_f[0], 3) == 1 && (SC_FLAGS(SC_ZCARD(t_sc_f[0], 3, 0)) & 3u) == 2 && SC_ZCOUNT(t_sc_f[0], 4) == 1 &&
          FC_ID(SC_ZCARD(t_sc_f[0], 4, 0)) == 6100 && (SC_FLAGS(SC_ZCARD(t_sc_f[0], 4, 0)) & 3u) == 3,
          "scenario: rear-guard rested + face up; the token from the token pool, standing");
    CHECK(SC_ZCOUNT(t_sc_f[0], 10) == 2 && t_sc_has(0, 10, 17020) && t_sc_has(0, 10, 17021), "scenario: soul");
    CHECK(SC_ZCOUNT(t_sc_f[0], 9) == 2 && t_sc_has(0, 9, 17030) && (SC_FLAGS(SC_ZCARD(t_sc_f[0], 9, 0)) & 3u) == 2,
          "scenario: hand = the named card + one card off the deck, with the flags the game gave hand cards");
    CHECK(SC_ZCOUNT(t_sc_f[0], 12) == 2 && FC_ID(SC_ZCARD(t_sc_f[0], 12, 0)) == 17040 && (SC_FLAGS(SC_ZCARD(t_sc_f[0], 12, 0)) & 2u) == 0 &&
          (SC_FLAGS(SC_ZCARD(t_sc_f[0], 12, 1)) & 2u) == 2, "scenario: damage face down / face up");
    CHECK(FC_ID(SC_ZCARD(t_sc_f[0], 8, 0)) == 17050 && FC_ID(SC_ZCARD(t_sc_f[0], 8, 1)) == 17051 && t_sc_shuffles >= 1 &&
          SC_ZCOUNT(t_sc_f[0], 8) == 60 - 1 - 2 - 1 - 1 - 2 - 2 - 2 - 2 - 1 - 1,
          "scenario: deck shuffled, the named deck cards on top in order, everything else in the deck");
    CHECK(SC_ZCOUNT(t_sc_f[0], 26) == 2 && SC_ZCOUNT(t_sc_f[0], 21) == 1 && SC_ZCOUNT(t_sc_f[0], 22) == 1,
          "scenario: energy 2 from the token pool's energy cards; the fighter card untouched");
    CHECK(SC_ZCOUNT(t_sc_f[1], 1) == 1 && FC_ID(SC_ZCARD(t_sc_f[1], 1, 0)) == 2001 && t_sc_has(1, 11, 2002) &&
          SC_ZCOUNT(t_sc_f[1], 9) == 0 && SC_ZCOUNT(t_sc_f[1], 16) == 1 && sc_missing == 1 && sc_msg_bad,
          "scenario: CPU board; a card it does not have is reported (the line at the top in red)");
    CHECK(SC_ZCOUNT(t_sc_f[1], 3) == 0 && SC_ZCOUNT(t_sc_f[1], 21) == 1 && t_sc_has(1, 21, 6200) && !t_sc_has(1, 8, 6200),
          "scenario: an unnamed token on a circle goes back to the token pool, not the deck");
    CHECK(SC_ZCOUNT(t_sc_f[1], 5) == 1 && FC_ID(SC_ZCARD(t_sc_f[1], 5, 0)) == 2005 &&
          (SC_FLAGS(SC_ZCARD(t_sc_f[1], 5, 0)) & (3u | SC_LOCKED)) == (SC_LOCKED | 1),
          "scenario: a locked rear-guard: face down, standing, flag 0x400");
    CHECK(t_sc_views > 10 && t_sc_snaps == t_sc_views, "scenario: every visible card's view resynced and put in place");
    sc_stand_cb(&regs);
    CHECK(sc_state == SC_DONE && t_sc_snaps == t_sc_views, "scenario: only once per fight");
    CHECK(sc_setup_begin(param, 0) == 0 && sc_state == SC_IDLE && !sc_in_fight(), "scenario: the next fight without a launch is a plain one");

done:
    if (path[0]) DeleteFileA(path);
    sc_dir[0] = 0;
    free(param);
    for (k = 0; k < 2; k++) { free(t_sc_f[k]); free(t_sc_arr[k]); t_sc_f[k] = t_sc_arr[k] = NULL; }
    sc_zone_remove = r0; sc_zone_insert = i0; sc_shuffle = s0; sc_card_view = v0; sc_find_view = fv0; sc_anim_mgr = am0; sc_busy = b0;
    sc_view_cover = vc0; sc_view_zone = vz0; sc_view_index = vi0; sc_view_flags = vf0; sc_view_snap = sn0; sc_disp_index = di0;
    sc_first_orig = fo0; sc_fighter = fg0; sc_valid = va0; sf_to_flat = tf0; rp_from_flat = ff0;
    g_test_game = g0;
    sc_cfg = keep;
    sc_state = state0;
    sc_hooked = hooked0;
    InterlockedExchange(&sc_armed, armed0);
    sc_msg[0] = 0;
}
