/* ---- DZ-BT12 worker E2 (for v10.6.114): calls / rides / placement ---------------------------------------------------
 * #included by vgdd2_engine.c after the last card module. Numbers of this worker: events 710-719, conditions 1310-1319,
 * actions 650-659, statuses 570-574, dynamic numbers 219-222, history types 314-317, filter types 194-197, select place
 * 66, cost place 91, zone low 0xE9, event high half 0x113.
 * USED: actions 650 and 651, history type 314. Everything else of the range keeps the game's default: nothing fires
 * events 710-719 and no dispatcher knows them (they never match), conditions 1310-1319 are not dispatched (the game's
 * default branch: false, self-tested), actions 652-659 go on to the game's effect dispatcher (nothing), history types
 * 315-317 are never written, and no status / dynamic number / filter / place / zone low / event high half of the
 * range is read anywhere. No status is used (actions 650 / 651 make no status: status_of_effect gives -1).
 *
 *   action 650  "When you would call to a (RC) with a unit by this ability, you may put the unit on that (RC) into soul
 *               instead of drop" (DZ-BT12/005 Eternal Idea Alcasal #1). Put it in the call step BEFORE the call (target
 *               0x210000 so the effect runs): it notes {player, the ability's card, the resolving ability (effect
 *               context game+0x1430 +0), the ability's handle (ability object +8), turn}. A call onto an occupied RC
 *               retires the old unit (CR 6.2.3.6 / the game: call act state 5 call_replace_events 0x140330640 ->
 *               0x140167df0 builds a FightActRetreat (player = the calling player) for the cards under the called
 *               ones). The retire act's state 0 helper 0x140339400 asks the game's two retire-REPLACEMENT entries of
 *               table 0x140bcd4c8 ({check(player, effect source record, card), apply(player, source, card list,
 *               act flags) -> act, flag}): entry 0 = status 73 (D-LBT01/118 Face-Off and Overcome, action 153, "you
 *               may put that card into your soul instead of drop" -> FightActUnique_D_LBT01_118), entry 1 = status
 *               194 (DZ-BT04/010 Alden, action 350, "return it to hand instead" -> FightActUnique_DZ_BT04_010). The
 *               cards an entry's apply act moves away leave the retire list (0x140339800), the rest is retired.
 *               DATA PATCH (no code hook): entry 1's two pointers (0x140bcd4e0 / 0x140bcd4e8, only read by
 *               0x140339400) now point at z12_rep_check / z12_rep_apply, which call Alden's own check / apply
 *               first / for everything that is not ours. Ours = the retire act's player is the noted player, the
 *               effect source's live card is the noted card, the resolving ability is the noted one (same turn) and
 *               the card is that player's unit on an RC (2-6): nothing else retires while this ability resolves
 *               (its cost is [CB1]), so these are exactly the units its call replaces. Apply = the game's Face-Off
 *               apply 0x140338640 (FightActUnique_D_LBT01_118 on those cards: a yes/no "use this ability?" think
 *               request (kind 0xF) per card, yes -> FightActPutSoul of that card; no -> it stays and is retired),
 *               with the act's player set back to the calling player (Face-Off's apply passes the other player)
 *               and the act noted. Three NEW mid hooks inside that act make it ours when noted: 0x1400c5100 (state
 *               0, its even-grade filter 0x1401254c0(grade, 0, 7) passes every card), 0x1400c4bed (state 1: no
 *               status 73 on the player -> still ask) and 0x1400c4c8d (state 1: the asked ability = the noted
 *               handle, i.e. 005 #1 itself, instead of the status 73 entry's +0x48). Face-Off's own acts run the
 *               game's code unchanged (a noted act is matched by pointer, turn and its first card).
 *               v10.6.116 (tester replay 20261114-224418_CPU.vgr: "may put the unit into soul instead of drop" never
 *               went off; decisions 156/157 and 248/249 = the two questions answered 0x1e = cancel with no window):
 *               the question is a think request kind 0xF, whose local handler (request switch 0x1401483e0 case 15 ->
 *               0x140141950) sends it to the yes/no window (state 8 -> UI kind 0x1a -> 0x1401298c0: select kind 0x1d
 *               with the text fight_common_msg 'Put "<unit>" into your soul?') ONLY when the asked ability's card is
 *               D-LBT01/118 itself (id 0x6B5 at 0x140141991, then status 73). Any other card goes to the ability's
 *               own selects (vf60 = select count of step +0xE70 = 0 for 005 #1's step 0) -> answer kind 0x1E, which the
 *               Face-Off act reads as "no". Two NEW mid hooks: 0x140141987 (state 0) sends exactly the request our
 *               Face-Off act just made (thinker, 005 #1's ability object at +0xE68, turn) to state 8, and 0x140129a22
 *               (the UI 0x1a builder's 0x6B5 test) gives that window the 1717 text. Yes = answer kind 0xF [0] ->
 *               FightActPutSoul, No = 0x1E -> the drop. Local thinkers only (User / AI / Tutorial); Net thinkers get
 *               the answer, replays play the recorded one.
 *   action 651  "When you would ride by this effect, the riding unit is placed with all of the [Power] increases and
 *               [Critical] increases of the trigger effects this unit got this turn" (DZ-BT12/014 Deeplands,
 *               Reguregnus #1). Put it in the ride step BEFORE the ride action (target 0x210000): it notes {player,
 *               the ability's card = the vanguard that will be rode upon, the resolving ability, turn}. The game's
 *               own carry-over (action 403 / status 227 on the player card, DZ-BT07/123 #3) lasts until end of turn
 *               and is read by FightActRide state 4 (0x14033b810, its only caller 0x14033c04d): status 227 present
 *               -> the old vanguard's statuses with source type 3 (trigger effects: only power kind 1 and critical
 *               kind 2 on a vanguard, see dzbt10_e4.c) and status-47 abilities from card type 0x11 (Strategy grants)
 *               are copied once per 227 instance (count 0x1401124b0) onto the new vanguard (FightActAppendAdditional).
 *               Two NEW mid hooks there: 0x14033b84a (the 227 test) also passes when the ride act (by an ability,
 *               act flags 0x80) is the noted player's, rides over the noted unit (act +0x1A8 = the old vanguard's
 *               record, its live card at +0x278) while the noted ability resolves, and the note is used up there;
 *               0x14033ba37 (the multiplier) adds 1 for that ride and, when no real 227 is there, keeps only the
 *               source-type-3 copies (no Strategy grants: 014's text names power and critical only). So exactly the
 *               ride of this effect carries them; a later ride or placement on VC that turn (015 #0) does not.
 *   history 314 "this card was placed on (VC) from the drop" (DZ-BT12/015 Deeplands, Reguregnus Athanasios #1, "if
 *               this unit was placed from drop this turn"): the game's type 39 EntryVanguard record (one affected
 *               card = the new vanguard, written by the ride act ride_act_history 0x14033ade3 and the stride act,
 *               the owner's turn list, after the card is on VC) is copied as 314 into the same turn list when that
 *               card is on VC (+0x10 = 1) and its previous position (+0x12 = live +0x22, record_fill 0x14011a56c,
 *               the very field the game tests for its own EntryVanguardFromDeck type 42, 0x14033ad68) is the drop
 *               (11). Read it with condition 1004 subject 314 (THIS card has a record of that type this turn, the
 *               game's kind-139 per-card test: instance compared, so a card that left VC and came back does not
 *               keep it). One dispatch line in the history append hook (as DZ-LBT02 E1's 270).
 *   (DZ-BT12/015 #0 "put that unit on (VC) as [Rest]": no engine change. The end-of-turn helper rides the called
 *               rear-guard with the game's ride-as-{REST} act (action 167, effect 0x1403001a0 -> FightActRide flags
 *               0x282). Checked: FightActRide state 0 (0x14033b350) copies the current vanguard, its legality tests
 *               (0x140133230 / ride_check 0x1401151e0) look only at statuses (no zone test, CR 6.3.3.1 is not coded),
 *               state 1 removes the riding card from wherever it is (FightActRemoveCard 0x1403374d0, generic), state
 *               3 appends it to VC (FightActAppendCard), the old vanguard goes to the soul. So it works from an RC.)
 * Every patched site and the game code the values rely on are byte-checked at install; a mismatch logs one line and
 * leaves that part as the game has it (650 / 651 then do nothing, 314 is not written). Everything runs under GUARDED.
 * Notes are per fight (z12_fight_reset from engine_fight_reset) and keyed by turn. */

#define Z12_ACT_SOUL_REPLACE   650     /* 005 #1: replaced units may go to the soul instead of the drop */
#define Z12_ACT_CARRY_TRIGGERS 651     /* 014 #1: this ride carries the trigger power / critical increases */
#define Z12_HIST_VC_FROM_DROP  314     /* 015 #1: this card was placed on VC from the drop (copy of type 39) */
#define Z12_T_ENTRY_VANGUARD   39      /* eFightTurnDataKind_EntryVanguard */
#define Z12_POS_VC             1
#define Z12_POS_DROP           11
#define Z12_K_CARRY            0xE3    /* status 227 = action 403 "trigger effects pass to the riding unit" */
#define Z12_SRC_TRIGGER        3       /* status +0x18: source type of a trigger effect */
#define Z12_ACT_BY_ABILITY     0x80    /* FightAct +0x198 bit 7 */
#define Z12_FO_MAX             8
#define Z12_HREC_SIZE          0xBD8
#define Z12_FACE_OFF_ID        0x6B5   /* D-LBT01/118 Face-Off and Overcome (1717) */

typedef uint8_t (*Z12RepCheckFn)(uint16_t player, uint8_t *src, uint8_t *card);
typedef void *(*Z12RepApplyFn)(uint16_t player, uint8_t *src, uint8_t *list, uint32_t flags);
typedef uint8_t (*Z12CmpFn)(int32_t a, int32_t b, int32_t mode);                  /* 0x1401254c0 (case 7 = even) */
typedef void *(*Z12StatusesFn)(void *fighter);                                    /* 0x140133870 player card +0x68 */
typedef uint8_t (*Z12HasFn)(void *list, int32_t kind, void *card, uint8_t filtered);   /* 0x140112a30 */
typedef int32_t (*Z12CountFn)(void *list, int32_t kind, void *card, uint8_t filtered); /* 0x1401124b0 */
typedef void *(*Z12RegFn)(void);                                                  /* 0x1400abd40 ability registry */
typedef uint8_t (*Z12AbilityFn)(void *reg, uint64_t handle, uint8_t flag, void **out);  /* 0x1402f3330 handle -> object */

static int g_z12_hist_ok, g_z12_rep_ok, g_z12_fo_ok, g_z12_carry_ok, g_z12_ask_ok, g_z12_logs;
static Z12RepCheckFn z12_alden_check;          /* 0x1403381e0 (status 194) */
static Z12RepApplyFn z12_alden_apply;          /* 0x140338830 */
static Z12RepApplyFn z12_fo_apply;             /* 0x140338640 (Face-Off: FightActUnique_D_LBT01_118) */
static Z12CmpFn z12_even;
static Z12StatusesFn z12_statuses;
static Z12HasFn z12_has;
static Z12CountFn z12_count;
static Z12RegFn z12_registry;
static Z12AbilityFn z12_ability_of;

static struct { int on; int32_t turn; uint16_t player; void *card, *ability; uint64_t handle; } g_z12_rep;
static struct { uint8_t *act; uint64_t handle; int32_t turn; void *card0; void *ability; } g_z12_fo[Z12_FO_MAX];
static int g_z12_fo_next;
/* the question our Face-Off act just asked: stage 1 = think request made, 2 = sent to the yes/no window */
static struct { uint8_t *think; void *ability; int32_t turn; int stage; } g_z12_ask;
static struct { int on; int32_t turn; uint16_t player; void *card, *ability; uint8_t *act; int real; } g_z12_carry;

static void z12_log(const char *fmt, ...)
{
    char buf[256];
    va_list ap;
    if (g_z12_logs >= 200) return;
    g_z12_logs++;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    elog("%s", buf);
}

static void z12_fight_reset(void)                 /* engine_fight_reset */
{
    memset(&g_z12_rep, 0, sizeof g_z12_rep);
    memset(g_z12_fo, 0, sizeof g_z12_fo);
    memset(&g_z12_carry, 0, sizeof g_z12_carry);
    memset(&g_z12_ask, 0, sizeof g_z12_ask);
    g_z12_fo_next = 0;
    g_z12_logs = 0;
}

/* ---- actions 650 / 651 (eff_hook) ----------------------------------------------------------------------------- */
static int dzbt12_e2_effect(int16_t action, uint16_t player, uint8_t *targets)
{
    uint8_t *g, *src;
    void *card, *ab;
    if (action != Z12_ACT_SOUL_REPLACE && action != Z12_ACT_CARRY_TRIGGERS) return 0;   /* 652-659: the game's */
    g = game();
    if (!g) return 1;
    src = EFFECT_SRC(g);
    card = LIVE(src);
    if (!card && targets && *(int32_t *)(targets + 0xC) > 0 && *(void ***)(targets + 0x18))
        card = (*(void ***)(targets + 0x18))[0];
    ab = *(void **)EFFECT_CTX(g);
    if (!card || !ab) return 1;
    if (action == Z12_ACT_SOUL_REPLACE) {
        uint64_t handle = *(uint64_t *)((uint8_t *)ab + 8);   /* the ability object's handle (status_build +0x48) */
        void *reg, *obj = NULL;
        if (!g_z12_rep_ok) return 1;
        memset(&g_z12_rep, 0, sizeof g_z12_rep);
        memset(g_z12_fo, 0, sizeof g_z12_fo);
        reg = z12_registry();                               /* the prompt resolves the handle the same way */
        if (!reg || !z12_ability_of(reg, handle, 0, &obj) || obj != ab) {
            z12_log("DZ-BT12 E2: action 650: the resolving ability's handle %#llx does not resolve to it: replaced units go "
                    "to the drop", (unsigned long long)handle);
            return 1;
        }
        g_z12_rep.player = player; g_z12_rep.card = card; g_z12_rep.ability = ab; g_z12_rep.handle = handle;
        g_z12_rep.turn = TURN_NO(g); g_z12_rep.on = 1;
        z12_log("DZ-BT12 E2: action 650: player %u card %u: units replaced by this ability's calls may go to the soul",
                player, FC_ID(card));
    } else {
        if (!g_z12_carry_ok) return 1;
        memset(&g_z12_carry, 0, sizeof g_z12_carry);
        g_z12_carry.player = player; g_z12_carry.card = card; g_z12_carry.ability = ab;
        g_z12_carry.turn = TURN_NO(g); g_z12_carry.on = 1;
        z12_log("DZ-BT12 E2: action 651: player %u card %u: the ride by this effect carries its trigger effects",
                player, FC_ID(card));
    }
    return 1;
}

/* ---- 650: the retire-replacement entry (data patch) ------------------------------------------------------------ */
static int z12_rep_source_is_ours(uint16_t player, uint8_t *src)
{
    uint8_t *g = game();
    if (!g_z12_rep.on || !g || !src) return 0;
    if (TURN_NO(g) != g_z12_rep.turn) { g_z12_rep.on = 0; return 0; }
    return player == g_z12_rep.player && LIVE(src) == g_z12_rep.card && *(void **)EFFECT_CTX(g) == g_z12_rep.ability;
}

static int z12_rep_card_is_ours(uint16_t player, uint8_t *src, uint8_t *card)
{
    return card && z12_rep_source_is_ours(player, src) && OWNER(card) == player && POS(card) >= 2 && POS(card) <= 6 &&
           LIVE(card) != NULL;
}

static uint8_t z12_rep_check(uint16_t player, uint8_t *src, uint8_t *card)
{
    uint8_t r = 0;
    int ours = 0;
    r = z12_alden_check(player, src, card);                 /* the game's own entry first (Alden, status 194) */
    if (r) return r;
    GUARDED("DZ-BT12 E2 soul replacement (check)", ours = z12_rep_card_is_ours(player, src, card));
    return (uint8_t)(ours != 0);
}

static void *z12_rep_apply(uint16_t player, uint8_t *src, uint8_t *list, uint32_t flags)
{
    void *act = NULL;
    int ours = 0;
    GUARDED("DZ-BT12 E2 soul replacement (apply)", ours = z12_rep_source_is_ours(player, src));
    if (!ours) return z12_alden_apply(player, src, list, flags);
    act = z12_fo_apply(player, src, list, flags);
    GUARDED("DZ-BT12 E2 soul replacement (note the act)", {
        uint8_t *a = (uint8_t *)act;
        if (a) {
            int i = g_z12_fo_next++ % Z12_FO_MAX;
            ACT_PLAYER(a) = player;                         /* Face-Off's apply passes the other player */
            g_z12_fo[i].act = a; g_z12_fo[i].handle = g_z12_rep.handle; g_z12_fo[i].turn = g_z12_rep.turn;
            g_z12_fo[i].ability = g_z12_rep.ability;
            g_z12_fo[i].card0 = ACT_COUNT(a) > 0 && ACT_CARDS(a) ? LIVE(ACT_CARDS(a)) : NULL;
            z12_log("DZ-BT12 E2: action 650: player %u may put %d replaced unit(s) into the soul", player, ACT_COUNT(a));
        }
    })
    return act;
}

/* a noted FightActUnique_D_LBT01_118 of ours (pointer, turn and its first card all still match) */
static int z12_fo_find_index(uint8_t *act)
{
    uint8_t *g = game();
    int i;
    if (!act || !g) return -1;
    for (i = 0; i < Z12_FO_MAX; i++)
        if (g_z12_fo[i].act == act && g_z12_fo[i].turn == TURN_NO(g) && ACT_COUNT(act) > 0 && ACT_CARDS(act) &&
            LIVE(ACT_CARDS(act)) == g_z12_fo[i].card0)
            return i;
    return -1;
}

/* mid hook 0x1400c5100 (state 0): "mov r8d,7; mov ecx,[rbp+2Ch]; call even(grade); lea r14,[rbx+1ACh]; test al,al;
   je skip" -> ours: every card passes */
static void z12_fo_filter_cb(Regs *r)
{
    int ours = 0;
    uint8_t ok = 0;
    r->r14 = r->rbx + 0x1AC;
    GUARDED("DZ-BT12 E2 soul replacement (state 0)", ours = z12_fo_find_index((uint8_t *)r->rbx) >= 0);
    if (ours) ok = 1;
    else GUARDED("DZ-BT12 E2 Face-Off grade test", ok = z12_even(*(int32_t *)(r->rbp + 0x2C), 0, 7));
    r->r8 = 7;
    r->rax = (r->rax & ~0xFFull) | ok;
    r->resume = (uint64_t)RVA(ok ? 0x1400c5119 : 0x1400c5146);
}

/* mid hook 0x1400c4bed (state 1): "xor esi,esi; mov ecx,[rsp+2Ch]; test ecx,ecx; je no_prompt" -> ours: ask anyway */
static void z12_fo_count_cb(Regs *r)
{
    int32_t n = *(int32_t *)(r->rsp + 0x2C);
    int ours = 0;
    r->rsi = 0;
    r->rcx = (uint64_t)(uint32_t)n;
    if (!n) GUARDED("DZ-BT12 E2 soul replacement (state 1)", ours = z12_fo_find_index((uint8_t *)r->rdi) >= 0);
    r->resume = (uint64_t)RVA((n || ours) ? 0x1400c4bfb : 0x1400c4d72);
}

/* mid hook 0x1400c4c8d (state 1): rdx = the last status 73 entry's +0x48 (ability handle) -> ours: the noted handle */
static void z12_fo_handle_cb(Regs *r)
{
    int i = -1;
    GUARDED("DZ-BT12 E2 soul replacement (prompt)", i = z12_fo_find_index((uint8_t *)r->rdi));
    if (i < 0) return;                                      /* the game's stolen bytes run */
    r->rdx = g_z12_fo[i].handle;
    r->resume = (uint64_t)RVA(0x1400c4ca4);
    g_z12_ask.think = (uint8_t *)r->r15;                    /* the act's thinker (0x1400c8810), asked next */
    g_z12_ask.ability = g_z12_fo[i].ability;
    g_z12_ask.turn = g_z12_fo[i].turn;
    g_z12_ask.stage = 1;
}

/* ---- 650: the question on the yes/no window (think request kind 0xF) -------------------------------------------- */
static int z12_ask_is(void *ability, int stage)
{
    uint8_t *g = game();
    return g && ability && g_z12_ask.stage == stage && ability == g_z12_ask.ability && g_z12_ask.turn == TURN_NO(g);
}

/* mid hook 0x140141987 (kind-0xF handler 0x140141950, state 0): "mov eax,[rdi+2D0h]; btr eax,1Fh; cmp eax,6B5h;
   jne own_selects" -> our Face-Off act's question: the yes/no window (0x1401419bf, state 8) like D-LBT01/118's */
static void z12_ask_state0_cb(Regs *r)
{
    uint8_t *think = (uint8_t *)r->rdi;
    uint32_t id = *(uint32_t *)(think + 0x2D0) & 0x7FFFFFFFu;
    int ours = 0;
    r->rax = id;
    GUARDED("DZ-BT12 E2 soul replacement (question)", {
        if (think == g_z12_ask.think && g_z12_ask.stage == 1) {
            ours = z12_ask_is(*(void **)(think + 0xE68), 1);
            if (ours) {
                g_z12_ask.stage = 2;
                z12_log("DZ-BT12 E2: action 650: the question for card %u goes to the yes/no window", id);
            } else {
                g_z12_ask.stage = 0;
                z12_log("DZ-BT12 E2: action 650: the thinker's next question (card %u) is not 005 #1's: left alone", id);
            }
        }
    })
    r->resume = (uint64_t)RVA(ours ? 0x1401419bf : id == Z12_FACE_OFF_ID ? 0x140141998 : 0x1401419d5);
}

/* mid hook 0x140129a22 (UI 0x1a builder 0x1401298c0, r14 = the request, +0x268 = the asked ability): "mov rcx,rax;
   call card_id (0x1402768c0: mov eax,[rcx]; btr eax,1Fh); cmp eax,6B5h; jne no_text" -> ours: the 1717 text
   'Put "<last card of the request>" into your soul?' */
static void z12_ask_msg_cb(Regs *r)
{
    uint32_t id = r->rax ? (*(uint32_t *)r->rax & 0x7FFFFFFFu) : 0;
    int ours = 0;
    r->rcx = r->rax;
    r->rax = id;
    if (id != Z12_FACE_OFF_ID)
        GUARDED("DZ-BT12 E2 soul replacement (window text)", ours = z12_ask_is(*(void **)((uint8_t *)r->r14 + 0x268), 2));
    r->resume = (uint64_t)RVA((id == Z12_FACE_OFF_ID || ours) ? 0x140129a31 : 0x140129a72);
}

/* ---- 651: FightActRide state 4 ---------------------------------------------------------------------------------- */
static int z12_carry_match(uint8_t *act)
{
    uint8_t *g = game();
    if (!g_z12_carry.on || !act || !g) return 0;
    if (TURN_NO(g) != g_z12_carry.turn) { g_z12_carry.on = 0; return 0; }
    return ACT_PLAYER(act) == g_z12_carry.player && (ACT_FLAGS(act) & Z12_ACT_BY_ABILITY) &&
           *(void **)(act + 0x278) == g_z12_carry.card && *(void **)EFFECT_CTX(g) == g_z12_carry.ability;
}

/* mid hook 0x14033b84a: "call player_card_statuses(fighter); has(list, 0xE3, 0, 1); test al,al; je no_carry" */
static void z12_ride_test_cb(Regs *r)
{
    uint8_t *act = (uint8_t *)r->r12;
    uint8_t real = 0;
    int ours = 0;
    GUARDED("DZ-BT12 E2 ride carry (status 227)", {
        void *list = z12_statuses((void *)r->rcx);
        real = list ? z12_has(list, Z12_K_CARRY, NULL, 1) : 0;
    })
    GUARDED("DZ-BT12 E2 ride carry (note)", {
        ours = z12_carry_match(act);
        if (ours) {
            g_z12_carry.on = 0;                             /* used up by this ride */
            g_z12_carry.act = act; g_z12_carry.real = real;
            z12_log("DZ-BT12 E2: action 651: the ride over card %u carries its trigger effects (real 227: %u)",
                    FC_ID(g_z12_carry.card), real);
        } else if (g_z12_carry.act == act) g_z12_carry.act = NULL;
    })
    r->rax = (r->rax & ~0xFFull) | (uint8_t)(real || ours);
    r->resume = (uint64_t)RVA((real || ours) ? 0x14033b86a : 0x14033bc3d);
}

/* mid hook 0x14033ba37: "cmp [rsp+3Ch],r13d; je none; ... ebx = count(list, 0xE3, 0, 1)" */
static void z12_ride_count_cb(Regs *r)
{
    uint8_t *act = (uint8_t *)r->r12;
    int32_t *pn = (int32_t *)(r->rsp + 0x3C), n = 0;
    int ours = 0;
    GUARDED("DZ-BT12 E2 ride carry (copies)", {
        ours = act && g_z12_carry.act == act;
        if (ours && !g_z12_carry.real) {                    /* only the trigger effects (source type 3) */
            uint8_t *d = *(uint8_t **)(r->rsp + 0x48);
            int i, k = 0, cnt = *pn;
            for (i = 0; d && i < cnt && i < 0xB8; i++)
                if (*(int32_t *)(d + (size_t)i * STATUS_SIZE + 0x18) == Z12_SRC_TRIGGER) {
                    if (k != i) memmove(d + (size_t)k * STATUS_SIZE, d + (size_t)i * STATUS_SIZE, STATUS_SIZE);
                    k++;
                }
            if (d && cnt <= 0xB8) *pn = k;
        }
    })
    if (*pn == (int32_t)(uint32_t)r->r13) {
        if (ours) g_z12_carry.act = NULL;
        r->resume = (uint64_t)RVA(0x14033bc33);
        return;
    }
    GUARDED("DZ-BT12 E2 ride carry (count)", {
        void *list = z12_statuses((void *)r->r15);
        n = list ? z12_count(list, Z12_K_CARRY, NULL, 1) : 0;
    })
    if (ours) {
        n += 1;
        g_z12_carry.act = NULL;
        z12_log("DZ-BT12 E2: action 651: %d trigger effect status(es) pass to the riding unit (x%d)", *pn, n);
    }
    r->rbx = (uint64_t)(uint32_t)n;
    r->resume = (uint64_t)RVA(0x14033ba5f);
}

/* ---- history 314 (hist_append_hook) ----------------------------------------------------------------------------- */
static void dzbt12_e2_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *h, *c;
    uint16_t player;
    if (!g_z12_hist_ok || !g || !list || !rec) return;
    h = g + 0x6B0;
    if (list == h + 0x10) player = 0;                       /* the turn lists */
    else if (list == h + 0x38) player = 1;
    else return;
    if (HREC_TYPE(rec) != Z12_T_ENTRY_VANGUARD) return;     /* 314 itself never comes here (reappend) */
    if (HREC_COUNT(rec) < 1 || !(c = HREC_CARDS(rec)) || OWNER(c) != player || !LIVE(c)) return;
    if (POS(c) != Z12_POS_VC || PREV_POS(c) != Z12_POS_DROP) return;
    if (hist_no_room(list, rec)) return;
    reappend(list, rec, Z12_HIST_VC_FROM_DROP);
    z12_log("DZ-BT12 E2: history 314: card %u of player %u placed on VC from the drop", FC_ID(LIVE(c)), player);
}

/* ---- install ---------------------------------------------------------------------------------------------------- */
static int z12_rel_to(uintptr_t site, uint8_t op, uintptr_t target)   /* call (E8) / jmp (E9) rel32 at site -> target */
{
    uint8_t *p = RVA(site);
    return p[0] == op && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static int z12_lea_to(uintptr_t site, uintptr_t target)               /* lea r64,[rip+disp32] (7 bytes) -> target */
{
    uint8_t *p = RVA(site);
    return (p[0] == 0x48 || p[0] == 0x4C) && p[1] == 0x8D && (p[2] & 0xC7) == 0x05 && p + 7 + *(int32_t *)(p + 3) == RVA(target);
}

static void install_dzbt12_e2(void)
{
    /* history 314: the ride act's type-39 write (as lbt02_e1.c) and record_fill's previous position */
    static const uint8_t ride_39[] = {0x41, 0xB8, 0x27, 0x00, 0x00, 0x00, 0x89, 0x74, 0x24, 0x20, 0x4C, 0x8B, 0xCB, 0x0F,
                                      0xB7, 0xD0, 0x48, 0x8B, 0xCF};                   /* 0x14033add0 */
    static const uint8_t prev_get[] = {0x0F, 0xB7, 0x41, 0x22, 0xC3};                  /* 0x140117490 */
    static const uint8_t prev_put[] = {0x33, 0xF6, 0x66, 0x41, 0x89, 0x47, 0x12};      /* 0x14011a571 */
    static const uint8_t from_deck[] = {0x66, 0x83, 0xF8, 0x08};                       /* 0x14033ad6d cmp ax,8 */
    /* 650: the retire act's replacement loop (0x140339400) and the two entries */
    static const uint8_t loop_n[] = {0x83, 0xFE, 0x02};                                /* 0x14033968d cmp esi,2 */
    static const uint8_t chk_call[] = {0x4C, 0x8B, 0xC6, 0x49, 0x8B, 0xD4, 0x41, 0x0F, 0xB7, 0xCD, 0xFF, 0xD0};   /* 0x140339550 */
    static const uint8_t app_call[] = {0x44, 0x8B, 0x8F, 0x98, 0x01, 0x00, 0x00, 0x4C, 0x8D, 0x44, 0x24, 0x20, 0x49, 0x8B,
                                       0xD4, 0x41, 0x0F, 0xB7, 0xCD, 0xFF, 0xD0};      /* 0x1403395b5 */
    static const uint8_t fo_apply[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24,
                                       0x18, 0x57, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xEC, 0x30};   /* 0x140338640 */
    /* the Face-Off act (vtable 0x140825a48, slot 38 0x1400c5010, state 1 = 0x1400c4b30) */
    static const uint8_t fo_filter[] = {0x41, 0xB8, 0x07, 0x00, 0x00, 0x00, 0x8B, 0x4D, 0x2C, 0xE8, 0xB2, 0x03, 0x06, 0x00,
                                        0x4C, 0x8D, 0xB3, 0xAC, 0x01, 0x00, 0x00, 0x84, 0xC0, 0x74, 0x2D};   /* 0x1400c5100 */
    static const uint8_t fo_count[] = {0x33, 0xF6, 0x8B, 0x4C, 0x24, 0x2C, 0x85, 0xC9, 0x0F, 0x84, 0x77, 0x01, 0x00, 0x00};   /* 0x1400c4bed */
    static const uint8_t fo_kind[] = {0xBA, 0x49, 0x00, 0x00, 0x00};                   /* 0x1400c4be0 mov edx,0x49 */
    static const uint8_t fo_handle[] = {0x8D, 0x41, 0xFF, 0x48, 0x63, 0xD0, 0x4C, 0x69, 0xC2, 0xB8, 0x02, 0x00, 0x00, 0x48,
                                        0x8B, 0x44, 0x24, 0x38, 0x49, 0x8B, 0x54, 0x00, 0x48};   /* 0x1400c4c8d */
    static const uint8_t fo_state1[] = {0x48, 0x8B, 0xCB, 0x48, 0x8B, 0x5C, 0x24, 0x48, 0x48, 0x83, 0xC4, 0x20, 0x5F, 0xE9};   /* 0x1400c50b4 */
    /* v10.6.116: the kind-0xF handler 0x140141950 state 0 and the UI 0x1a builder 0x1401298c0 (yes/no window text) */
    static const uint8_t ask_s0[] = {0x8B, 0x87, 0xD0, 0x02, 0x00, 0x00, 0x0F, 0xBA, 0xF0, 0x1F, 0x3D, 0xB5, 0x06, 0x00, 0x00,
                                     0x75, 0x3D};                                       /* 0x140141987 */
    static const uint8_t ask_s0_win[] = {0x48, 0x8D, 0x8F, 0x78, 0x0E, 0x00, 0x00};     /* 0x1401419bf lea rcx,[rdi+0E78h] */
    static const uint8_t ask_s0_st[] = {0x48, 0x8B, 0xCF};                              /* 0x140141998 mov rcx,rdi */
    static const uint8_t ask_s0_own[] = {0x48, 0x8B, 0x8F, 0x68, 0x0E, 0x00, 0x00};     /* 0x1401419d5 mov rcx,[rdi+0E68h] */
    static const uint8_t ask_ui[] = {0xC7, 0x44, 0x24, 0x60, 0x1A, 0x00, 0x00, 0x00};   /* 0x1401446ab UI kind 0x1a */
    static const uint8_t ask_msg[] = {0x48, 0x8B, 0xC8, 0xE8, 0x96, 0xCE, 0x14, 0x00, 0x3D, 0xB5, 0x06, 0x00, 0x00, 0x75, 0x41};   /* 0x140129a22 */
    static const uint8_t ask_msg_yes[] = {0x48, 0x85, 0xDB, 0x74, 0x3C};                /* 0x140129a31 test rbx,rbx; je */
    static const uint8_t ask_msg_no[] = {0x49, 0x8B, 0x8E, 0x68, 0x02, 0x00, 0x00};     /* 0x140129a72 mov rcx,[r14+268h] */
    static const uint8_t card_id_fn[] = {0x8B, 0x01, 0x0F, 0xBA, 0xF0, 0x1F, 0xC3};     /* 0x1402768c0 */
    /* 651: FightActRide state 4 */
    static const uint8_t ride_test[] = {0xE8, 0x21, 0x80, 0xDF, 0xFF, 0x41, 0xB1, 0x01, 0x45, 0x33, 0xC0, 0xBA, 0xE3, 0x00,
                                        0x00, 0x00, 0x48, 0x8B, 0xC8, 0xE8, 0xCE, 0x71, 0xDD, 0xFF, 0x84, 0xC0, 0x0F, 0x84,
                                        0xD3, 0x03, 0x00, 0x00};                       /* 0x14033b84a */
    static const uint8_t ride_count[] = {0x44, 0x39, 0x6C, 0x24, 0x3C, 0x0F, 0x84, 0xF1, 0x01, 0x00, 0x00, 0x49, 0x8B, 0xCF,
                                         0xE8, 0x26, 0x7E, 0xDF, 0xFF, 0x41, 0xB1, 0x01, 0x45, 0x33, 0xC0, 0xBA, 0xE3, 0x00,
                                         0x00, 0x00, 0x48, 0x8B, 0xC8, 0xE8, 0x53, 0x6A, 0xDD, 0xFF, 0x8B, 0xD8};   /* 0x14033ba37 */
    static const uint8_t ride_pre[] = {0x4C, 0x8B, 0xF8, 0x48, 0x8B, 0xC8};             /* 0x14033b844 mov r15,rax; mov rcx,rax */
    static const uint8_t ride_old[] = {0x49, 0x83, 0xBC, 0x24, 0x78, 0x02, 0x00, 0x00, 0x00};   /* 0x14033b86a cmp [r12+278h],0 */
    static const uint8_t ride_src3[] = {0x83, 0xFE, 0x03};                             /* 0x14033b8e4 cmp esi,3 */
    static const uint8_t old_vg[] = {0x48, 0x8D, 0x8B, 0xA8, 0x01, 0x00, 0x00};        /* 0x14033b387 lea rcx,[rbx+1A8h] */
    static const uint8_t ride_flags[] = {0x44, 0x8D, 0x3C, 0x5D, 0x80, 0x02, 0x00, 0x00};   /* 0x14030023a lea r15d,[rbx*2+280h] */
    void **slot_check = (void **)RVA(0x140bcd4e0), **slot_apply = (void **)RVA(0x140bcd4e8);
    DWORD old;
    int fo_vt;

    z12_alden_check = (Z12RepCheckFn)RVA(0x1403381e0);
    z12_alden_apply = (Z12RepApplyFn)RVA(0x140338830);
    z12_fo_apply = (Z12RepApplyFn)RVA(0x140338640);
    z12_even = (Z12CmpFn)RVA(0x1401254c0);
    z12_statuses = (Z12StatusesFn)RVA(0x140133870);
    z12_has = (Z12HasFn)RVA(0x140112a30);
    z12_count = (Z12CountFn)RVA(0x1401124b0);
    z12_registry = (Z12RegFn)RVA(0x1400abd40);
    z12_ability_of = (Z12AbilityFn)RVA(0x1402f3330);

    g_z12_hist_ok = hist_append_orig != NULL &&
        memcmp(RVA(0x14033add0), ride_39, sizeof ride_39) == 0 && z12_rel_to(0x14033ade3, 0xE8, 0x1400f4f30) &&
        z12_rel_to(0x14033c17a, 0xE8, 0x14033acc0) && memcmp(RVA(0x140117490), prev_get, sizeof prev_get) == 0 &&
        z12_rel_to(0x14011a56c, 0xE8, 0x140117490) && memcmp(RVA(0x14011a571), prev_put, sizeof prev_put) == 0 &&
        z12_rel_to(0x140119943, 0xE8, 0x14011a470) && z12_rel_to(0x14033ad68, 0xE8, 0x140117490) &&
        memcmp(RVA(0x14033ad6d), from_deck, sizeof from_deck) == 0;
    if (!g_z12_hist_ok) elog("DZ-BT12 E2: ride history layout differs (or no history hook): history 314 is not written");

    /* the Face-Off act: three mid hooks (made ours only for acts noted by action 650) */
    fo_vt = *(void **)(RVA(0x140825a48) + 38 * 8) == (void *)RVA(0x1400c5010) && z12_lea_to(0x1403386c2, 0x140825a48);
    g_z12_fo_ok = fo_vt && memcmp(RVA(0x140338640), fo_apply, sizeof fo_apply) == 0 &&
        z12_rel_to(0x1401156d8, 0xE8, 0x1400abd40) && z12_rel_to(0x1401156ec, 0xE8, 0x1402f3330) &&
        memcmp(RVA(0x1400c50b4), fo_state1, sizeof fo_state1) == 0 && RVA(0x1400c50b4 + 14) + 4 + *(int32_t *)RVA(0x1400c50b4 + 14) == RVA(0x1400c4b30) &&
        memcmp(RVA(0x1400c4be0), fo_kind, sizeof fo_kind) == 0 && z12_rel_to(0x1400c4be8, 0xE8, 0x140112340) &&
        z12_rel_to(0x1400c4cb2, 0xE8, 0x1402f3330) && z12_rel_to(0x1400c4cbf, 0xE8, 0x14014a430) &&
        memcmp(RVA(0x1400c4c8d), fo_handle, sizeof fo_handle) == 0 && z12_rel_to(0x1400c5109, 0xE8, 0x1401254c0) &&
        memcmp(RVA(0x1400c5100), fo_filter, sizeof fo_filter) == 0 && memcmp(RVA(0x1400c4bed), fo_count, sizeof fo_count) == 0;
    if (g_z12_fo_ok)
        g_z12_fo_ok = mid_hook("Face-Off act state 0 grade test (DZ-BT12 E2 action 650)", RVA(0x1400c5100), fo_filter,
                               sizeof fo_filter, z12_fo_filter_cb) &&
                      mid_hook("Face-Off act state 1 status count (DZ-BT12 E2 action 650)", RVA(0x1400c4bed), fo_count,
                               sizeof fo_count, z12_fo_count_cb) &&
                      mid_hook("Face-Off act state 1 asked ability (DZ-BT12 E2 action 650)", RVA(0x1400c4c8d), fo_handle,
                               sizeof fo_handle, z12_fo_handle_cb);

    /* the question's yes/no window (v10.6.116): kind-0xF handler state 0 (jump table entry 0 at 0x140141cac, case 15
       call 0x1401488d0, state 8 = entry 8 -> 0x140141b3e -> 0x140144620 with UI kind 0x1a) and the UI 0x1a builder */
    g_z12_ask_ok = g_z12_fo_ok && memcmp(RVA(0x140141987), ask_s0, sizeof ask_s0) == 0 &&
        memcmp(RVA(0x1401419bf), ask_s0_win, sizeof ask_s0_win) == 0 && memcmp(RVA(0x140141998), ask_s0_st, sizeof ask_s0_st) == 0 &&
        memcmp(RVA(0x1401419d5), ask_s0_own, sizeof ask_s0_own) == 0 &&
        *(int32_t *)RVA(0x140141cac) == 0x141987 && *(int32_t *)RVA(0x140141cac + 8 * 4) == 0x141b3e &&
        z12_rel_to(0x1401488d0, 0xE8, 0x140141950) && z12_rel_to(0x140141b41, 0xE8, 0x140144620) &&
        memcmp(RVA(0x1401446ab), ask_ui, sizeof ask_ui) == 0 && z12_rel_to(0x140127fda, 0xE8, 0x1401298c0) &&
        memcmp(RVA(0x140129a22), ask_msg, sizeof ask_msg) == 0 && z12_rel_to(0x140129a25, 0xE8, 0x1402768c0) &&
        memcmp(RVA(0x1402768c0), card_id_fn, sizeof card_id_fn) == 0 &&
        memcmp(RVA(0x140129a31), ask_msg_yes, sizeof ask_msg_yes) == 0 && memcmp(RVA(0x140129a72), ask_msg_no, sizeof ask_msg_no) == 0;
    if (g_z12_ask_ok)
        g_z12_ask_ok = mid_hook("kind-0xF question state 0 (DZ-BT12 E2 action 650 yes/no window)", RVA(0x140141987), ask_s0,
                                sizeof ask_s0, z12_ask_state0_cb) &&
                       mid_hook("yes/no window text (DZ-BT12 E2 action 650)", RVA(0x140129a22), ask_msg, sizeof ask_msg,
                                z12_ask_msg_cb);
    if (!g_z12_ask_ok)
        elog("DZ-BT12 E2: action 650: the question's yes/no window hooks are OFF (unexpected bytes): the question answers "
             "\"no\" by itself (replaced units go to the drop)");

    /* the retire act's replacement entry 1 (Alden) -> ours, only with the Face-Off act hooks in place */
    g_z12_rep_ok = g_z12_fo_ok && z12_lea_to(0x14033941c, 0x140bcd4c8) && memcmp(RVA(0x14033968d), loop_n, sizeof loop_n) == 0 &&
        memcmp(RVA(0x140339550), chk_call, sizeof chk_call) == 0 && memcmp(RVA(0x1403395b5), app_call, sizeof app_call) == 0 &&
        *(void **)RVA(0x140bcd4c8) == (void *)RVA(0x140338130) && *(void **)RVA(0x140bcd4d0) == (void *)RVA(0x140338640) &&
        *slot_check == (void *)RVA(0x1403381e0) && *slot_apply == (void *)RVA(0x140338830) &&
        *(uint64_t *)RVA(0x140bcd4f0) == 0;
    if (g_z12_rep_ok && VirtualProtect(slot_check, 16, PAGE_READWRITE, &old)) {
        *slot_check = (void *)z12_rep_check;
        *slot_apply = (void *)z12_rep_apply;
        VirtualProtect(slot_check, 16, old, &old);
    } else g_z12_rep_ok = 0;
    elog("DZ-BT12 E2: action 650 (replaced unit into soul, retire replacement entry 0x140bcd4e0 + Face-Off act hooks) %s, "
         "yes/no window %s", g_z12_rep_ok ? "on" : "OFF (unexpected bytes)", g_z12_ask_ok ? "on" : "OFF");

    /* FightActRide state 4: the 227 test and its multiplier */
    g_z12_carry_ok = z12_rel_to(0x14033c04d, 0xE8, 0x14033b810) && memcmp(RVA(0x14033b844), ride_pre, sizeof ride_pre) == 0 &&
        memcmp(RVA(0x14033b86a), ride_old, sizeof ride_old) == 0 && memcmp(RVA(0x14033b8e4), ride_src3, sizeof ride_src3) == 0 &&
        memcmp(RVA(0x14033b387), old_vg, sizeof old_vg) == 0 && memcmp(RVA(0x14030023a), ride_flags, sizeof ride_flags) == 0 &&
        memcmp(RVA(0x14033b84a), ride_test, sizeof ride_test) == 0 && memcmp(RVA(0x14033ba37), ride_count, sizeof ride_count) == 0;
    if (g_z12_carry_ok)
        g_z12_carry_ok = mid_hook("ride act state 4 multiplier (DZ-BT12 E2 action 651)", RVA(0x14033ba37), ride_count,
                                  sizeof ride_count, z12_ride_count_cb) &&
                         mid_hook("ride act state 4 status 227 test (DZ-BT12 E2 action 651)", RVA(0x14033b84a), ride_test,
                                  sizeof ride_test, z12_ride_test_cb);
    elog("DZ-BT12 E2: action 651 (ride carries the trigger effects) %s, history 314 %s",
         g_z12_carry_ok ? "on" : "OFF (unexpected bytes)", g_z12_hist_ok ? "on" : "OFF");
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int t_z12_ac_n, t_z12_aa_n, t_z12_fo_n, t_z12_even_n, t_z12_app_n, t_z12_used;
static uint8_t t_z12_ac_r, t_z12_has_r;
static int32_t t_z12_count_r;
static uint16_t t_z12_app_type, t_z12_fo_player;
static uint8_t *t_z12_app_list, t_z12_store[4][Z12_HREC_SIZE], t_z12_fo_act[0x300], t_z12_aa_act[0x300];
static void *t_z12_has_list;
static uint8_t t_z12_alden_check(uint16_t p, uint8_t *s, uint8_t *c) { (void)p; (void)s; (void)c; t_z12_ac_n++; return t_z12_ac_r; }
static void *t_z12_alden_apply(uint16_t p, uint8_t *s, uint8_t *l, uint32_t f) { (void)p; (void)s; (void)l; (void)f; t_z12_aa_n++; return t_z12_aa_act; }
static void *t_z12_fo_apply_fn(uint16_t p, uint8_t *s, uint8_t *l, uint32_t f)
{
    (void)s; (void)f;
    t_z12_fo_n++;
    ACT_PLAYER(t_z12_fo_act) = (uint16_t)(p == 1 ? 0 : 1);            /* as the game's: the other player */
    ACT_COUNT(t_z12_fo_act) = *(int32_t *)(l + 0xC);
    ACT_CARDS(t_z12_fo_act) = *(uint8_t **)(l + 0x18);
    t_z12_fo_player = ACT_PLAYER(t_z12_fo_act);
    return t_z12_fo_act;
}
static uint8_t t_z12_even(int32_t a, int32_t b, int32_t m) { (void)b; (void)m; t_z12_even_n++; return (uint8_t)((a & 1) == 0); }
static void *t_z12_statuses(void *f) { return f ? (uint8_t *)f + 0x68 : NULL; }
static uint8_t t_z12_reg[8];
static void *t_z12_ab_obj;
static void *t_z12_registry(void) { return t_z12_reg; }
static uint8_t t_z12_ability_of(void *reg, uint64_t h, uint8_t f, void **out)
{
    (void)f;
    *out = (reg == t_z12_reg && h == 0x1234005Bull) ? t_z12_ab_obj : NULL;
    return (uint8_t)(*out != NULL);
}
static uint8_t t_z12_has(void *l, int32_t k, void *c, uint8_t f) { (void)c; (void)f; t_z12_has_list = l; return (uint8_t)(k == Z12_K_CARRY && t_z12_has_r); }
static int32_t t_z12_count(void *l, int32_t k, void *c, uint8_t f) { (void)l; (void)c; (void)f; return k == Z12_K_CARRY ? t_z12_count_r : -1; }
static void *t_z12_append(uint8_t *list, uint8_t *rec)
{
    int n = *(int32_t *)(list + 0xC);
    uint8_t **recs = *(uint8_t ***)(list + 0x18);
    t_z12_app_n++; t_z12_app_type = HREC_TYPE(rec); t_z12_app_list = list;
    if (recs && n >= 0 && n < 4 && t_z12_used < 4) {
        memcpy(t_z12_store[t_z12_used], rec, Z12_HREC_SIZE);
        recs[n] = t_z12_store[t_z12_used++];
        *(int32_t *)(list + 0xC) = n + 1;
    }
    return NULL;
}

static void self_test_dzbt12_e2(void)
{
    static uint8_t g[0x4000], rec[Z12_HREC_SIZE], card[REC_SIZE], src[REC_SIZE], ctx[REC_SIZE], entry[0x40], eff[0xE0],
        tlist[0x20], list[0x20], recs2[2 * REC_SIZE], live_alc[0x100], live_unit[0x100], live_unit2[0x100], live_reg[0x100],
        ability[0x20], ability2[0x20], ride[0x300], fighter[0x100], stack[0x80], stbuf[4 * STATUS_SIZE];
    static uint8_t *ptrs0[4], *ptrs1[4];
    static void *tptr[2];
    Z12RepCheckFn ac0 = z12_alden_check; Z12RepApplyFn aa0 = z12_alden_apply, fo0 = z12_fo_apply; Z12CmpFn ev0 = z12_even;
    Z12StatusesFn st0 = z12_statuses; Z12HasFn hs0 = z12_has; Z12CountFn ct0 = z12_count; HistAppendFn ha0 = hist_append_orig;
    Z12RegFn rg0 = z12_registry; Z12AbilityFn ao0 = z12_ability_of;
    int ok_h = g_z12_hist_ok, ok_r = g_z12_rep_ok, ok_f = g_z12_fo_ok, ok_c = g_z12_carry_ok, synth0 = g_hist_synth;
    int k, all0;
    uint8_t *h = g + 0x6B0;
    Regs r;

    elog("self test: DZ-BT12 E2 (actions 650 / 651, history 314)");
    CHECK(g_z12_hist_ok, "DZ-BT12 E2: the ride act's type-39 write, record_fill's previous position (+0x12 = live +0x22) and "
          "the game's own from-deck test (0x14033ad68) match");
    CHECK(g_z12_fo_ok && RVA(0x1400c5100)[0] == 0xFF && RVA(0x1400c4bed)[0] == 0xFF && RVA(0x1400c4c8d)[0] == 0xFF,
          "DZ-BT12 E2: the Face-Off act (FightActUnique_D_LBT01_118) code matches, mid hooks 0x1400c5100 / 0x1400c4bed / "
          "0x1400c4c8d installed");
    CHECK(g_z12_ask_ok && RVA(0x140141987)[0] == 0xFF && RVA(0x140129a22)[0] == 0xFF,
          "DZ-BT12 E2 (v10.6.116): the kind-0xF handler's state 0 (0x140141987, 1717-only yes/no window) and the UI 0x1a "
          "builder's text test (0x140129a22) match, mid hooks installed");
    CHECK(g_z12_rep_ok && *(void **)RVA(0x140bcd4e0) == (void *)z12_rep_check && *(void **)RVA(0x140bcd4e8) == (void *)z12_rep_apply &&
          *(void **)RVA(0x140bcd4c8) == (void *)RVA(0x140338130) && z12_alden_check == (Z12RepCheckFn)RVA(0x1403381e0),
          "DZ-BT12 E2: retire replacement entry 1 (0x140bcd4e0 / 0x140bcd4e8) points at ours, entry 0 (Face-Off) untouched, "
          "Alden's own check / apply kept for the fallback");
    CHECK(g_z12_carry_ok && RVA(0x14033b84a)[0] == 0xFF && RVA(0x14033ba37)[0] == 0xFF,
          "DZ-BT12 E2: FightActRide state 4 code matches, mid hooks 0x14033b84a (227 test) / 0x14033ba37 (multiplier) installed");
    memset(ctx, 0, sizeof ctx); memset(entry, 0, sizeof entry);
    LIVE(ctx) = live_alc;
    for (all0 = 1, k = 1310; k <= 1319; k++)
        if (((CondFn)RVA(0x1402e3410))(ctx, NULL, NULL, NULL, (uint16_t)k, entry, NULL, 0, 0)) all0 = 0;
    CHECK(all0, "conditions 1310-1319 (DZ-BT12 E2 range, unused) take the game's default branch: false");

    /* ---- history 314 ---- */
    memset(g, 0, sizeof g); memset(rec, 0, sizeof rec); memset(card, 0, sizeof card);
    memset(ptrs0, 0, sizeof ptrs0); memset(ptrs1, 0, sizeof ptrs1);
    *(int32_t *)(h + 0x10 + 0x10) = 256; *(uint8_t ***)(h + 0x10 + 0x18) = ptrs0;
    *(int32_t *)(h + 0x38 + 0x10) = 256; *(uint8_t ***)(h + 0x38 + 0x18) = ptrs1;
    HREC_TYPE(rec) = Z12_T_ENTRY_VANGUARD; HREC_COUNT(rec) = 1; HREC_CARDS(rec) = card;
    LIVE(card) = live_reg; OWNER(card) = 0; POS(card) = Z12_POS_VC; PREV_POS(card) = 9;   /* ridden from hand */
    hist_append_orig = t_z12_append; g_test_game = g; g_z12_hist_ok = 1; t_z12_used = 0;
    g_hist_synth = 1; t_z12_app_n = 0;
    dzbt12_e2_history(h + 0x10, rec);
    PREV_POS(card) = 8; dzbt12_e2_history(h + 0x10, rec);
    PREV_POS(card) = 10; dzbt12_e2_history(h + 0x10, rec);
    CHECK(t_z12_app_n == 0, "314: a vanguard placed from hand / deck / soul is not copied");
    g_hist_synth = 0; PREV_POS(card) = Z12_POS_DROP;
    hist_append_hook(h + 0x10, rec);
    CHECK(t_z12_app_n == 2 && t_z12_app_type == Z12_HIST_VC_FROM_DROP && t_z12_app_list == h + 0x10 &&
          HREC_TYPE(rec) == Z12_T_ENTRY_VANGUARD && *(int32_t *)(h + 0x10 + 0xC) == 2 && g_hist_synth == 0 &&
          HREC_TYPE(ptrs0[0]) == Z12_T_ENTRY_VANGUARD && HREC_TYPE(ptrs0[1]) == Z12_HIST_VC_FROM_DROP &&
          PREV_POS(HREC_CARDS(ptrs0[1])) == Z12_POS_DROP,
          "hist_append_hook: Athanasios ridden from the drop (type 39, previous position 11) is appended, then copied as 314 "
          "into the same turn list (type restored)");
    {
        uint8_t q[0x58];
        memset(q, 0, sizeof q);
        *(uint16_t *)q = 0; *(uint16_t *)(q + 2) = Z12_HIST_VC_FROM_DROP;
        CHECK(rec_match(ptrs0[1], q) == 1, "314 is found by the game's history_record_match (type 314, no flags): condition "
              "1004 subject 314");
    }
    g_hist_synth = 1; t_z12_app_n = 0;
    OWNER(card) = 1; dzbt12_e2_history(h + 0x10, rec);
    CHECK(t_z12_app_n == 0, "314: the other player's card in player 0's list is not copied");
    dzbt12_e2_history(h + 0x38, rec);
    CHECK(t_z12_app_n == 1 && t_z12_app_list == h + 0x38, "314: player 1's vanguard from the drop -> player 1's turn list");
    OWNER(card) = 0; t_z12_app_n = 0;
    POS(card) = 3; dzbt12_e2_history(h + 0x10, rec);        /* a type-39 record of a card no longer on VC */
    POS(card) = Z12_POS_VC;
    HREC_TYPE(rec) = 50; dzbt12_e2_history(h + 0x10, rec);   /* EntryRearguard: not ours */
    HREC_TYPE(rec) = 270; dzbt12_e2_history(h + 0x10, rec);
    HREC_TYPE(rec) = Z12_T_ENTRY_VANGUARD;
    dzbt12_e2_history(h + 0x2540, rec); dzbt12_e2_history(h + 0xD28, rec);
    HREC_COUNT(rec) = 0; dzbt12_e2_history(h + 0x10, rec); HREC_COUNT(rec) = 1;
    *(int32_t *)(h + 0x10 + 0xC) = 256 - HIST_HEADROOM + 1; dzbt12_e2_history(h + 0x10, rec); *(int32_t *)(h + 0x10 + 0xC) = 2;
    g_z12_hist_ok = 0; dzbt12_e2_history(h + 0x10, rec); g_z12_hist_ok = 1;
    CHECK(t_z12_app_n == 0, "314: not for a card off VC, other record types (50, 270), other lists, no affected card, a nearly "
          "full list, or a failed install check");
    g_hist_synth = synth0; hist_append_orig = ha0;

    /* ---- action 650 ---- */
    memset(eff, 0, sizeof eff); memset(src, 0, sizeof src); memset(ability, 0, sizeof ability); memset(ability2, 0, sizeof ability2);
    memset(t_z12_fo_act, 0, sizeof t_z12_fo_act); memset(t_z12_aa_act, 0, sizeof t_z12_aa_act);
    memset(recs2, 0, sizeof recs2); memset(list, 0, sizeof list); memset(tlist, 0, sizeof tlist);
    z12_fight_reset();
    z12_alden_check = t_z12_alden_check; z12_alden_apply = t_z12_alden_apply; z12_fo_apply = t_z12_fo_apply_fn;
    z12_even = t_z12_even; z12_registry = t_z12_registry; z12_ability_of = t_z12_ability_of; g_z12_rep_ok = 1;
    TURN_NO(g) = 4;
    *(uint64_t *)(ability + 8) = 0x1234005Bull;              /* handle of 005 #1 */
    *(void **)EFFECT_CTX(g) = ability; LIVE(EFFECT_SRC(g)) = live_alc; OWNER(EFFECT_SRC(g)) = 0;
    *(uint32_t *)(live_alc + 0x18) = 18205; *(uint32_t *)(live_unit + 0x18) = 18249; *(uint32_t *)(live_reg + 0x18) = 18214;
    tptr[0] = live_alc; *(int32_t *)(tlist + 0xC) = 1; *(void ***)(tlist + 0x18) = tptr;
    *(int16_t *)(eff + 0x68) = Z12_ACT_SOUL_REPLACE;
    t_z12_ab_obj = ability2;                                 /* the handle resolves to another ability object */
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tlist, NULL) == NULL && !g_z12_rep.on,
          "action 650: a handle that does not resolve back to the resolving ability -> not noted (the old drop behaviour)");
    t_z12_ab_obj = ability;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tlist, NULL) == NULL && g_z12_rep.on && g_z12_rep.player == 0 &&
          g_z12_rep.card == live_alc && g_z12_rep.ability == ability && g_z12_rep.handle == 0x1234005Bull && g_z12_rep.turn == 4,
          "action 650 through eff_hook: no act; noted player 0, Alcasal, the resolving ability, its handle, turn 4");
    *(int16_t *)(eff + 0x68) = 652;
    CHECK(dzbt12_e2_effect(652, 0, tlist) == 0 && dzbt12_e2_effect(659, 0, tlist) == 0,
          "actions 652-659 (reserved) are not handled here: they go on to the game's dispatcher");
    LIVE(src) = live_alc; OWNER(src) = 0;
    LIVE(recs2) = live_unit; OWNER(recs2) = 0; POS(recs2) = 4;          /* the unit under the called card, front right RC */
    LIVE(recs2 + REC_SIZE) = live_unit2; OWNER(recs2 + REC_SIZE) = 0; POS(recs2 + REC_SIZE) = 6;
    t_z12_ac_r = 0; t_z12_ac_n = 0;
    CHECK(z12_rep_check(0, src, recs2) == 1 && z12_rep_check(0, src, recs2 + REC_SIZE) == 1 && t_z12_ac_n == 2,
          "650 check: Alden's own check runs first (false); the units on 005's call circles are ours");
    POS(recs2) = 7;  k = z12_rep_check(0, src, recs2);  POS(recs2) = 4;
    OWNER(recs2) = 1; k |= z12_rep_check(0, src, recs2) << 1; OWNER(recs2) = 0;
    k |= z12_rep_check(1, src, recs2) << 2;
    LIVE(src) = live_reg; k |= z12_rep_check(0, src, recs2) << 3; LIVE(src) = live_alc;
    *(void **)EFFECT_CTX(g) = ability2; k |= z12_rep_check(0, src, recs2) << 4; *(void **)EFFECT_CTX(g) = ability;
    k |= z12_rep_check(0, NULL, recs2) << 5;
    CHECK(k == 0, "650 check: not for a card off the RCs, another player's card or retire act, another source card, another "
          "resolving ability, or no ability resolving");
    t_z12_ac_r = 1;
    CHECK(z12_rep_check(1, src, recs2) == 1, "650 check: Alden's own result is kept when it says yes");
    t_z12_ac_r = 0;
    *(int32_t *)(list + 0xC) = 2; *(uint8_t **)(list + 0x18) = recs2;
    t_z12_fo_n = t_z12_aa_n = 0;
    CHECK(z12_rep_apply(0, src, list, 0x80) == t_z12_fo_act && t_z12_fo_n == 1 && t_z12_aa_n == 0 && t_z12_fo_player == 1 &&
          ACT_PLAYER(t_z12_fo_act) == 0 && g_z12_fo[0].act == t_z12_fo_act && g_z12_fo[0].handle == 0x1234005Bull &&
          g_z12_fo[0].card0 == live_unit && z12_fo_find_index(t_z12_fo_act) == 0,
          "650 apply: ours -> the game's Face-Off act on those cards, its player set back to the caller (0), noted with 005 "
          "#1's handle");
    LIVE(src) = live_reg;
    CHECK(z12_rep_apply(0, src, list, 0x80) == t_z12_aa_act && t_z12_aa_n == 1 && t_z12_fo_n == 1,
          "650 apply: another source (Alden's batch) -> Alden's own apply");
    LIVE(src) = live_alc;

    /* the Face-Off act's three spots */
    memset(&r, 0, sizeof r); memset(card, 0, sizeof card); memset(stack, 0, sizeof stack);
    *(int32_t *)(card + 0x2C) = 3;                           /* an odd grade */
    r.rbx = (uint64_t)t_z12_fo_act; r.rbp = (uint64_t)card; r.rax = 0xABCDEF00ull; t_z12_even_n = 0;
    z12_fo_filter_cb(&r);
    CHECK((r.rax & 0xFF) == 1 && r.resume == (uint64_t)RVA(0x1400c5119) && r.r14 == (uint64_t)t_z12_fo_act + 0x1AC &&
          t_z12_even_n == 0, "Face-Off act state 0, ours: a grade 3 unit is offered too (the even test is skipped)");
    memset(&r, 0, sizeof r); r.rbx = (uint64_t)t_z12_aa_act; r.rbp = (uint64_t)card;
    z12_fo_filter_cb(&r);
    CHECK((r.rax & 0xFF) == 0 && r.resume == (uint64_t)RVA(0x1400c5146) && t_z12_even_n == 1,
          "Face-Off act state 0, a real Face-Off act: the game's even-grade test (grade 3 -> skipped)");
    *(int32_t *)(card + 0x2C) = 2; memset(&r, 0, sizeof r); r.rbx = (uint64_t)t_z12_aa_act; r.rbp = (uint64_t)card;
    z12_fo_filter_cb(&r);
    CHECK((r.rax & 0xFF) == 1 && r.resume == (uint64_t)RVA(0x1400c5119), "... grade 2 -> offered");
    memset(&r, 0, sizeof r); r.rdi = (uint64_t)t_z12_fo_act; r.rsp = (uint64_t)stack; r.rsi = 5;
    z12_fo_count_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1400c4bfb) && r.rsi == 0 && r.rcx == 0,
          "Face-Off act state 1, ours: no status 73 on the player -> the question is still asked");
    memset(&r, 0, sizeof r); r.rdi = (uint64_t)t_z12_aa_act; r.rsp = (uint64_t)stack;
    z12_fo_count_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1400c4d72), "... a real Face-Off act without a status 73: the game's skip");
    *(int32_t *)(stack + 0x2C) = 1; memset(&r, 0, sizeof r); r.rdi = (uint64_t)t_z12_aa_act; r.rsp = (uint64_t)stack;
    z12_fo_count_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x1400c4bfb) && r.rcx == 1, "... with a status 73: asked, ecx = the count");
    memset(&r, 0, sizeof r); r.rdi = (uint64_t)t_z12_fo_act; r.rdx = 7;
    z12_fo_handle_cb(&r);
    CHECK(r.rdx == 0x1234005Bull && r.resume == (uint64_t)RVA(0x1400c4ca4),
          "Face-Off act state 1, ours: the asked ability is 005 #1 (its handle), the status-73 lookup is skipped");
    memset(&r, 0, sizeof r); r.rdi = (uint64_t)t_z12_aa_act; r.rdx = 7;
    z12_fo_handle_cb(&r);
    CHECK(r.rdx == 7 && r.resume == 0, "... a real Face-Off act: the game's own bytes run (status 73 entry's handle)");
    ACT_CARDS(t_z12_fo_act) = recs2 + REC_SIZE;
    k = z12_fo_find_index(t_z12_fo_act);
    ACT_CARDS(t_z12_fo_act) = recs2;
    TURN_NO(g) = 5; k = k * 10 + z12_fo_find_index(t_z12_fo_act);
    CHECK(k == -11 && z12_rep_check(0, src, recs2) == 0 && !g_z12_rep.on,
          "650: another act at the same address (other first card) or the next turn is not ours; the note ends with the turn");
    TURN_NO(g) = 4;

    /* v10.6.116: the question goes to the yes/no window with the 1717 text */
    {
        static uint8_t think[0x1000], think2[0x1000], req[0x300], cdata[8];
        memset(think, 0, sizeof think); memset(think2, 0, sizeof think2); memset(req, 0, sizeof req);
        memset(&g_z12_ask, 0, sizeof g_z12_ask);
        memset(&r, 0, sizeof r); r.rdi = (uint64_t)t_z12_fo_act; r.rdx = 7; r.r15 = (uint64_t)think;
        z12_fo_handle_cb(&r);
        CHECK(g_z12_fo[0].ability == ability && g_z12_ask.think == think && g_z12_ask.ability == ability &&
              g_z12_ask.turn == 4 && g_z12_ask.stage == 1,
              "650 question: our Face-Off act's ask notes its thinker (r15), 005 #1's ability object and the turn");
        memset(&r, 0, sizeof r); r.r15 = (uint64_t)think2; r.rdi = (uint64_t)t_z12_aa_act;
        z12_fo_handle_cb(&r);
        CHECK(g_z12_ask.think == think && g_z12_ask.stage == 1, "... a real Face-Off act's ask does not touch the note");
        *(uint32_t *)(think + 0x2D0) = 0x80000000u | 18541; *(void **)(think + 0xE68) = ability;
        memset(&r, 0, sizeof r); r.rdi = (uint64_t)think;
        z12_ask_state0_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x1401419bf) && r.rax == 18541 && g_z12_ask.stage == 2,
              "kind-0xF state 0: the noted question (Alcasal SECV01, flag bit masked) goes to the yes/no window (state 8)");
        memset(&r, 0, sizeof r); r.rdi = (uint64_t)think;
        z12_ask_state0_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x1401419d5) && g_z12_ask.stage == 2,
              "... the same thinker's next kind-0xF request (005 #1's own selects) goes to the game's own path");
        *(uint32_t *)(think2 + 0x2D0) = Z12_FACE_OFF_ID;
        memset(&r, 0, sizeof r); r.rdi = (uint64_t)think2;
        z12_ask_state0_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x140141998) && r.rax == Z12_FACE_OFF_ID,
              "... D-LBT01/118's own question: the game's status-73 test (0x140141998)");
        *(uint32_t *)(think2 + 0x2D0) = 18249;
        memset(&r, 0, sizeof r); r.rdi = (uint64_t)think2;
        z12_ask_state0_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x1401419d5), "... any other card on another thinker: the game's own selects");
        /* the window text */
        *(uint32_t *)cdata = 0x80000000u | 18541; *(void **)(req + 0x268) = ability;
        memset(&r, 0, sizeof r); r.r14 = (uint64_t)req; r.rax = (uint64_t)cdata;
        z12_ask_msg_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x140129a31) && r.rax == 18541 && r.rcx == (uint64_t)cdata,
              "UI 0x1a builder: our window gets the 1717 text 'Put \"<unit>\" into your soul?' (0x140129a31)");
        *(void **)(req + 0x268) = ability2;
        memset(&r, 0, sizeof r); r.r14 = (uint64_t)req; r.rax = (uint64_t)cdata;
        z12_ask_msg_cb(&r);
        k = r.resume == (uint64_t)RVA(0x140129a72);
        *(uint32_t *)cdata = Z12_FACE_OFF_ID;
        memset(&r, 0, sizeof r); r.r14 = (uint64_t)req; r.rax = (uint64_t)cdata;
        z12_ask_msg_cb(&r);
        k = k * 2 + (r.resume == (uint64_t)RVA(0x140129a31));
        *(uint32_t *)cdata = 18541; *(void **)(req + 0x268) = ability; TURN_NO(g) = 5;
        memset(&r, 0, sizeof r); r.r14 = (uint64_t)req; r.rax = (uint64_t)cdata;
        z12_ask_msg_cb(&r);
        k = k * 2 + (r.resume == (uint64_t)RVA(0x140129a72));
        TURN_NO(g) = 4; g_z12_ask.stage = 1;
        memset(&r, 0, sizeof r); r.r14 = (uint64_t)req; r.rax = (uint64_t)cdata;
        z12_ask_msg_cb(&r);
        k = k * 2 + (r.resume == (uint64_t)RVA(0x140129a72));
        CHECK(k == 15, "... another ability's window or the next turn: no text from us; 1717's own window keeps its text; "
              "not before the question went to the window");
        *(void **)(think + 0xE68) = ability2;
        memset(&r, 0, sizeof r); r.rdi = (uint64_t)think;
        z12_ask_state0_cb(&r);
        CHECK(r.resume == (uint64_t)RVA(0x1401419d5) && g_z12_ask.stage == 0,
              "kind-0xF state 0: a question of another ability on the noted thinker is left alone and ends the note");
        g_z12_ask.stage = 1;
        z12_fight_reset();
        CHECK(!g_z12_ask.think && !g_z12_ask.stage, "z12_fight_reset clears the question note");
        z12_fight_reset();
    }

    /* ---- action 651 ---- */
    memset(ride, 0, sizeof ride); memset(fighter, 0, sizeof fighter); memset(stack, 0, sizeof stack); memset(stbuf, 0, sizeof stbuf);
    z12_statuses = t_z12_statuses; z12_has = t_z12_has; z12_count = t_z12_count; g_z12_carry_ok = 1;
    LIVE(EFFECT_SRC(g)) = live_reg; *(void **)EFFECT_CTX(g) = ability2;
    tptr[0] = live_reg;
    *(int16_t *)(eff + 0x68) = Z12_ACT_CARRY_TRIGGERS;
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, tlist, NULL) == NULL && g_z12_carry.on && g_z12_carry.card == live_reg &&
          g_z12_carry.ability == ability2 && g_z12_carry.turn == 4 && g_z12_carry.player == 0,
          "action 651 through eff_hook: no act; noted player 0, Reguregnus (the vanguard to be rode upon), the ability, turn 4");
    ACT_PLAYER(ride) = 0; ACT_FLAGS(ride) = 0x280; *(void **)(ride + 0x278) = live_reg;
    k = z12_carry_match(ride);
    ACT_FLAGS(ride) = 0x0; k = k * 2 + z12_carry_match(ride); ACT_FLAGS(ride) = 0x280;
    ACT_PLAYER(ride) = 1; k = k * 2 + z12_carry_match(ride); ACT_PLAYER(ride) = 0;
    *(void **)(ride + 0x278) = live_alc; k = k * 2 + z12_carry_match(ride); *(void **)(ride + 0x278) = live_reg;
    *(void **)EFFECT_CTX(g) = ability; k = k * 2 + z12_carry_match(ride); *(void **)EFFECT_CTX(g) = ability2;
    CHECK(k == 16, "651 match: the ride act by an ability over the noted unit while the noted ability resolves; not a ride by "
          "the rules, the other player's, over another vanguard, or during another ability");
    /* the 227 test: no real status, ours */
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.rcx = (uint64_t)fighter; r.rax = 0x5500;
    t_z12_has_r = 0;
    z12_ride_test_cb(&r);
    CHECK((r.rax & 0xFF) == 1 && r.resume == (uint64_t)RVA(0x14033b86a) && t_z12_has_list == fighter + 0x68 &&
          !g_z12_carry.on && g_z12_carry.act == ride && g_z12_carry.real == 0,
          "ride act state 4: no status 227, but the ride of this effect -> carry; the note is used up");
    /* copies: two trigger effects + one Strategy-granted ability (status 47) */
    *(int32_t *)(stbuf + 0x18) = 3; *(int32_t *)(stbuf + 0x1C) = 1; *(int32_t *)(stbuf + 0x20) = 10000;
    *(int32_t *)(stbuf + STATUS_SIZE + 0x18) = 1; *(int32_t *)(stbuf + STATUS_SIZE + 0x1C) = 0x2F;
    *(int32_t *)(stbuf + 2 * STATUS_SIZE + 0x18) = 3; *(int32_t *)(stbuf + 2 * STATUS_SIZE + 0x1C) = 2;
    *(int32_t *)(stack + 0x3C) = 3; *(uint8_t **)(stack + 0x48) = stbuf;
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.r15 = (uint64_t)fighter; r.rsp = (uint64_t)stack; r.r13 = 0;
    t_z12_count_r = 0;
    z12_ride_count_cb(&r);
    CHECK(*(int32_t *)(stack + 0x3C) == 2 && *(int32_t *)(stbuf + 0x1C) == 1 && *(int32_t *)(stbuf + STATUS_SIZE + 0x1C) == 2 &&
          *(int32_t *)(stbuf + STATUS_SIZE + 0x18) == 3 && r.rbx == 1 && r.resume == (uint64_t)RVA(0x14033ba5f) &&
          !g_z12_carry.act,
          "ride act state 4 multiplier: the power and critical trigger effects pass once; the Strategy grant does not");
    /* a real 227 too (Obliteration Strategy): game copies untouched, +1 */
    g_z12_carry.on = 1; g_z12_carry.turn = 4;
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.rcx = (uint64_t)fighter; t_z12_has_r = 1;
    z12_ride_test_cb(&r);
    *(int32_t *)(stack + 0x3C) = 3;
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.r15 = (uint64_t)fighter; r.rsp = (uint64_t)stack; t_z12_count_r = 1;
    z12_ride_count_cb(&r);
    CHECK(*(int32_t *)(stack + 0x3C) == 3 && r.rbx == 2, "with a real status 227 as well: the game's copies are kept, x(1 + 1)");
    /* a later ride the same turn (no note): the game's own test only */
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.rcx = (uint64_t)fighter; t_z12_has_r = 0;
    z12_ride_test_cb(&r);
    CHECK((r.rax & 0xFF) == 0 && r.resume == (uint64_t)RVA(0x14033bc3d) && !g_z12_carry.act,
          "a later ride that turn (015 #0's end-of-turn ride) carries nothing: the note was used up");
    *(int32_t *)(stack + 0x3C) = 0;
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.r15 = (uint64_t)fighter; r.rsp = (uint64_t)stack; t_z12_count_r = 1;
    z12_ride_count_cb(&r);
    CHECK(r.resume == (uint64_t)RVA(0x14033bc33), "an empty copy list: the game's own exit");
    *(int32_t *)(stack + 0x3C) = 2;
    memset(&r, 0, sizeof r); r.r12 = (uint64_t)ride; r.r15 = (uint64_t)fighter; r.rsp = (uint64_t)stack; t_z12_count_r = 1;
    z12_ride_count_cb(&r);
    CHECK(r.rbx == 1 && r.resume == (uint64_t)RVA(0x14033ba5f), "a real status 227 alone (no note): the game's count");
    g_z12_carry.on = 1; g_z12_carry.turn = 3;
    CHECK(z12_carry_match(ride) == 0 && !g_z12_carry.on, "651: a note of another turn is dropped");
    z12_fight_reset();
    CHECK(!g_z12_rep.on && !g_z12_carry.on && !g_z12_fo[0].act, "z12_fight_reset clears every note");

    g_test_game = NULL;
    z12_alden_check = ac0; z12_alden_apply = aa0; z12_fo_apply = fo0; z12_even = ev0;
    z12_statuses = st0; z12_has = hs0; z12_count = ct0; z12_registry = rg0; z12_ability_of = ao0;
    g_z12_hist_ok = ok_h; g_z12_rep_ok = ok_r; g_z12_fo_ok = ok_f; g_z12_carry_ok = ok_c;
}
