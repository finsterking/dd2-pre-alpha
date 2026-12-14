/* ---- DZ-BT12 worker E1 (for v10.6.114): gauges of ONE card, the Arma gauge ([Arma Arms]) -------------------------
 * #included by vgdd2_engine.c after nameany.c. Numbers of E1: events 700-709, conditions 1300-1309, actions 640-649,
 * statuses 565-569, dynamic 215-218, history 310-313, filters 190-193, select places 64-65, cost places 89-90, zone low
 * 0xE8, event high 0x112. USED: actions 640 641, event 700, filter 190, zone low 0xE8. Everything else is reserved and
 * keeps the game's default: actions 642-649 go to the game's effect dispatcher (no case = nothing), events 701-709
 * never match, filters 191-193 go to the game's pair builder (adds nothing above type 34) and never reach the
 * criterion hook; no condition / status / number / history / place / event-high code exists here, so those values
 * reach the game unchanged (unknown condition = false, ...).
 *
 * Built on the game's own gauge system (no new act, no new hook): FightActPutGauge (vtable 0x1407138d8; ctor
 * 0x1400ecd60(act, player, link-to card, card list, gauge kind, flags): +0x1C8 link-to, +0x1D0 kind, base ctor
 * 0x1400c6240 keeps the flags at +0x198). State 0 0x1400ed730: drops cards whose owner differs from the link-to card's
 * (CR 7.40.2.1), kind 3 needs player status 0xC1 / kind 4 status 0xC9 (only those two), relinks cards already in the
 * gauge zone; state 1: FightActRemoveCard; state 2 0x1400ed3b0: card +0x58 = kind, card flag +0x5C bit 9 (0x200 =
 * eCardFlag_Gauge, 0x1401196f0), FightActAppendCard to (owner, ePosition 35 gauge) face down when flags bit 3 (0x8),
 * then card_link(card, link-to) 0x140114c30 (both cards' link lists +0x3C count / +0x48 array); state 4 = finish
 * 0x1400ecf60: kind 4 fires 392/393, kind 3 writes history 0x59, a card that came from an RC fires the game's 445
 * (fire_event(owner, 445, record) at 0x1400ed2a2) and history 0x61, kind 1 fires 447. The rule action 13.9.1 (gauge of
 * a card that left the circles / order zone, or is locked -> drop) is the game's rule check state 12 0x1400d5df0
 * (every gauge-zone card with a link that is locked or not on a circle / in the order zone goes to the drop), for
 * every gauge kind. Gauge kinds ("name information", CR 4.15.4): 1 plant, 2 undercover, 3 AutoMOD, 4 regress; every
 * reader of card +0x58 in the exe tests one of those (query zones 20/21/23/24 in query_zone_match 0x14011bee0, plant
 * cost 0x1402dd524, regress conditions 0x1402efb46 / 0x1402f1ba6, the unit badge switch 0x140344e83, the Lua AI's
 * counts 0x140175c96 / 0x140177676) or takes any kind (card_gauges 0x1401350e0 with kind 0: zone list UI, unit badge
 * count; query zone 0x12). So kind 0 = a gauge with NO name information (CR 4.15.4.2) and kind 5 = the Arma gauge
 * (name "Arma"; read by no game code): both behave exactly like the named gauges everywhere else.
 * The game's real "put as gauge" actions all name a kind: 314 (undercover, 0x1402fdd40: link-to = THIS card, the targets
 * face down, kind 2, flags 0x288), 348 AutoMOD, 366 regress, 409 / 222 + 223 plant (223 moves ALL of the player's
 * gauge-zone cards onto the target unit: no real action puts ONE given card as a given unit's gauge).
 *
 *   action 641 "put the targets face down as THIS CARD's gauge" with gauge name `amount` (0 = none): the game's action 314
 *              (its handler 0x1402fdd40 called as the effect dispatcher calls it: ctx, player, live card of the
 *              ability's card record, the targets), then the act's kind +0x1D0 = amount. DZ-BT12/086 Breeding
 *              Mandragora #1 ("put the top two cards of your deck face down as this card's gauge": target 0x190001
 *              target_number 2, as DZ-BT04/087 puts the top card with 348).
 *   action 640 "put THIS CARD face up as the first target's gauge" with gauge name `amount` (5 = Arma): the same handler
 *              with link-to = the first target (a unit on VC / RC of the same owner, e.g. 0x2E0000 "that unit") and the
 *              card list = [this card] (the live card of the ability's card record, still the same instance (+0x60 ==
 *              record +0xC) and on a circle), then kind = amount and flags 0x280 (face up, by an ability: the flags of
 *              the game's plant gauge put on a unit, action 223). Notes the card for event 700. DZ-BT12/026
 *              Venesgalza #1 [Arma Arms] ("you may put this unit face up as that unit's Arma gauge").
 *   event 700  "this card is put in the gauge zone by the [Arma Arms] ability": fired right after the put-gauge
 *              finish (NEW detour of 0x1400ecf60, FightActPutGauge state 4) of the act action 640 made (act pointer
 *              noted with the card, same turn), when the card is now in the gauge zone (live position 35, flag
 *              0x200): fire_event(owner, 700, a FRESH record of the card) (rec_init, as DZ-BT11 E2's 550). Until
 *              v10.6.118 it piggybacked on the game's 445 from that finish, which never fired for it: the finish
 *              refreshes its card records (0x14016b570) EXCEPT for a card that left the field (version and position
 *              changed and 0x14011a190 = previous on VC/RC/GC, now off), so the record still said "on RC, came from
 *              hand" and 445's is_rc_position(record +0x12) was false (and the record was not at position 35 either;
 *              tester replay 20261114-232041_CPU.vgr, v10.6.117 log: action 640 ran, no 445 for the card).
 *              Dispatcher: the game's subject_this_card (as its 392 "this card is put as your regress gauge") AND
 *              the event card is in the gauge zone. DZ-BT12/026 #2 (no circle, like DZ-BT05/051 #1).
 *   filter 190 value 1: "gauge-linked with THIS CARD": the card and the query's reference card (q+0x650 = the live card
 *              of the ability's card record, set by build_card_query 0x1400b9740 -> 0x14011b9c0 for selects,
 *              conditions and effect targets) are linked (card +0x3C / +0x48) and one of the two is a gauge card
 *              (flag 0x200) = "the unit with this card as gauge" (target zone 0x290001 + filter 190 = 1) / "this card's
 *              gauge"; value 0 = not. Query pairs only (criterion 190; record pairs have no reference card).
 *              DZ-BT12/026 #2.
 *   zone low 0xE8 "this card's gauge" (any gauge name): the query's zones become the game's query zone 0x12 = the cards
 *              in the gauge zone (query_zone_physical 0x14011ef60 case 18 -> ePosition 0x23) that are linked to the
 *              query's reference card (query_zone_match case 18 0x14011c38a: one of the card's links == q+0x650),
 *              whatever the zone high says (spec: 0xF000E8). No game zone high reaches query zone 0x12; the game's
 *              "your X gauge" zones (0x7E AutoMOD, 0x83 regress, 0x91 plant, engine 0xF0 undercover) are kind tests.
 *              DZ-BT12/086 #2 ("choose a card from this card's gauge").
 *
 * One hook of its own since v10.6.118 (the put-gauge finish detour for event 700; its dispatch from disp_hook); the
 * actions run from eff_hook, filter 190 from pairbuild_hook / criteval_hook, zone low 0xE8 from zonehigh_hook (one
 * marked line each). The game code the values rely on is memcmp-checked at install (g_d12_put_ok: 0x1402fdd40 and the
 * act layout; g_d12_ev_ok: the finish's prologue + its state-4 call; g_d12_zone_ok: query zone 0x12; g_d12_link_ok: link
 * list + gauge flag); off + logged on a mismatch
 * (640 / 641 then do nothing, 700 is not fired, 0xE8 / 190 match nothing). Everything runs under GUARDED. */

#define D12_ACT_PUT_SELF        640      /* put THIS card face up as the target's gauge (kind = amount) */
#define D12_ACT_PUT_TARGETS     641      /* put the targets face down as THIS card's gauge (kind = amount) */
#define D12_ACT_LAST            649
#define D12_EV_ARMA_PUT         700
#define D12_EV_LAST             709
#define D12_FILTER_GAUGE_LINK   190
#define D12_ZONE_THIS_GAUGE     0xE8
#define D12_QZONE_LINKED_GAUGE  0x12     /* the game's query zone: gauge cards linked to the query's reference card */
#define D12_POS_GAUGE           35       /* ePosition_Gauge */
#define D12_GAUGE_FLAG          0x200u   /* card +0x5C bit 9 (eCardFlag_Gauge) */
#define D12_KIND_ARMA           5
#define D12_PUT_FLAGS_FACE_UP   0x280u   /* by an ability + 0x200, no face-down bit (the game's action 223) */
#define D12_PUT_FACE_DOWN       0x8u
#define D12_NOTES               4
#define D12_ACT_KIND(a)         (*(int32_t *)((uint8_t *)(a) + 0x1D0))
#define D12_ACT_LINK(a)         (*(void **)((uint8_t *)(a) + 0x1C8))
#define D12_CARD_KIND(c)        (*(int32_t *)((uint8_t *)(c) + 0x58))

typedef void *(*D12PutGaugeFn)(void *ctx, uint16_t player, void *link_to, void *cards);
typedef void (*D12FinishFn)(uint8_t *act);

static D12PutGaugeFn d12_put_gauge;      /* the game's action 314 handler 0x1402fdd40 */
static D12FinishFn d12_finish_orig;      /* put_gauge_finish 0x1400ecf60 (detoured, v10.6.118) */
static int g_d12_put_ok, g_d12_ev_ok, g_d12_zone_ok, g_d12_link_ok, g_d12_logs;
static struct { void *card; int32_t turn; uint16_t player; uint8_t *act; } g_d12_note[D12_NOTES];

static void d12_log(const char *fmt, ...)
{
    char buf[256];
    va_list ap;
    if (g_d12_logs >= 200) return;
    g_d12_logs++;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    elog("DZ-BT12 E1: %s", buf);
}

static int d12_on_circle(void *card) { uint16_t z = card ? CARD_ZONE(card) : 0; return z >= 1 && z <= 6; }

static void d12_fight_reset(void) { memset(g_d12_note, 0, sizeof g_d12_note); g_d12_logs = 0; }   /* engine_fight_reset */

static void d12_note(void *card, uint16_t player, uint8_t *act)
{
    int i, slot = 0;
    int32_t turn = turn_no();
    for (i = 0; i < D12_NOTES; i++) {
        if (g_d12_note[i].card == card || !g_d12_note[i].card || g_d12_note[i].turn != turn) { slot = i; break; }
        if (i == D12_NOTES - 1) slot = 0;
    }
    g_d12_note[slot].card = card; g_d12_note[slot].turn = turn; g_d12_note[slot].player = player;
    g_d12_note[slot].act = act;
}

/* the card action 640 noted with this put-gauge act this turn (the note is used up), or NULL */
static void *d12_take_act(uint8_t *act)
{
    int i;
    int32_t turn = turn_no();
    for (i = 0; act && i < D12_NOTES; i++)
        if (g_d12_note[i].card && g_d12_note[i].act == act && g_d12_note[i].turn == turn) {
            void *card = g_d12_note[i].card;
            g_d12_note[i].card = NULL; g_d12_note[i].act = NULL;
            return card;
        }
    return NULL;
}

/* ---- actions 640 / 641 (from eff_hook; c = the ability's card record, its +0xD0 = "this card", as case 314 reads) -- */
static int dzbt12_e1_effect(int16_t action, void *x, uint16_t player, void *c, uint8_t *eff, uint8_t *targets, void **ret)
{
    uint8_t *me, *act = NULL;
    int32_t kind;
    CardList *tl = (CardList *)targets;
    if (action != D12_ACT_PUT_SELF && action != D12_ACT_PUT_TARGETS) return 0;   /* 642-649: the game's dispatcher */
    *ret = NULL;
    if (!eff || !c) return 1;
    kind = *(int32_t *)(eff + 0x6C);                      /* the effect's amount = the gauge name */
    me = (uint8_t *)LIVE((uint8_t *)c);
    if (!g_d12_put_ok || !d12_put_gauge) {
        d12_log("action %d: OFF (layout check failed), nothing put", action);
        return 1;
    }
    if (kind < 0 || kind > 15) kind = 0;
    if (action == D12_ACT_PUT_TARGETS) {
        if (!me || !tl || tl->count <= 0 || !tl->data) return 1;
        act = (uint8_t *)d12_put_gauge(x, player, me, targets);
        if (act) D12_ACT_KIND(act) = kind;
        d12_log("action 641: %d card(s) face down as card %u's gauge (name %d): act %p", tl->count, FC_ID(me), kind,
                (void *)act);
    } else {
        uint8_t *unit = (tl && tl->count > 0 && tl->data) ? (uint8_t *)tl->data[0] : NULL;
        CardList one;
        void *cards[1];
        if (!me || !unit || unit == me) { d12_log("action 640: no card or no unit, nothing put"); return 1; }
        if (FC_VERSION(me) != *(uint32_t *)((uint8_t *)c + 0xC) || !d12_on_circle(me)) {
            d12_log("action 640: card %u moved since (this unit is gone), nothing put", FC_ID(me));
            return 1;
        }
        if (!d12_on_circle(unit) || FC_PLAYER(unit) != FC_PLAYER(me)) {
            d12_log("action 640: unit %u not a unit of the same player, nothing put", FC_ID(unit));
            return 1;
        }
        memcpy(&one, tl, sizeof one);                     /* keep the game list's allocator */
        cards[0] = me;
        one.count = 1; one.cap = 1; one.data = cards;
        act = (uint8_t *)d12_put_gauge(x, player, unit, &one);
        if (act) {
            D12_ACT_KIND(act) = kind;
            ACT_FLAGS(act) = (ACT_FLAGS(act) & ~D12_PUT_FACE_DOWN) | D12_PUT_FLAGS_FACE_UP;
            d12_note(me, FC_PLAYER(me), act);
        }
        d12_log("action 640: card %u face up as unit %u's gauge (name %d): act %p", FC_ID(me), FC_ID(unit), kind,
                (void *)act);
    }
    *ret = act;
    return 1;
}

/* ---- event 700 ------------------------------------------------------------------------------------------------- */
/* After the put-gauge finish of an act action 640 made: the card, if it is now in the gauge zone, fires 700 to its
   owner with a fresh record of it (the finish's own records are stale for a card that left the field). */
static void d12_fire_700(uint8_t *card)
{
    uint8_t fresh[0xBA0];
    if (CARD_ZONE(card) != D12_POS_GAUGE || !(FC_FLAGS(card) & D12_GAUGE_FLAG)) {
        d12_log("event 700: card %u is not in the gauge zone after the put (position %u, flags %#x): not fired",
                FC_ID(card), CARD_ZONE(card), FC_FLAGS(card));
        return;
    }
    memset(fresh, 0, sizeof fresh);
    rec_init(fresh, card);
    d12_log("event 700: card %u put as an Arma gauge (name %d) by [Arma Arms], player %u (record position %u)",
            FC_ID(card), D12_CARD_KIND(card), OWNER(fresh), POS(fresh));
    fire_event(OWNER(fresh), D12_EV_ARMA_PUT, fresh);
}

/* detour of put_gauge_finish 0x1400ecf60 (FightActPutGauge state 4, rcx = the act) */
static void d12_finish_hook(uint8_t *act)
{
    void *card = NULL;
    if (g_d12_ev_ok) GUARDED("DZ-BT12 E1 put-gauge finish (note)", card = d12_take_act(act));
    d12_finish_orig(act);
    if (card) GUARDED("DZ-BT12 E1 event 700", d12_fire_700((uint8_t *)card));
}

/* From disp_hook for events 700-709 (trig = &trigger.card: +0xC event word, +0x14 filters). */
static uint8_t dzbt12_e1_dispatch(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    uint8_t r = 0;
    if (ev != D12_EV_ARMA_PUT || !self || !trig || !extra || !g_d12_ev_ok) return 0;   /* 701-709: never */
    GUARDED("DZ-BT12 E1 event 700", {
        uint8_t *live = (uint8_t *)LIVE(extra), *me = (uint8_t *)LIVE(self);
        int gauge = live && POS(extra) == D12_POS_GAUGE && (FC_FLAGS(live) & D12_GAUGE_FLAG);
        uint8_t subj = gauge ? subj_this_card(self, trig, extra, list) : 0;
        r = (uint8_t)(gauge && subj);
        if (me == live || r)                              /* v10.6.117 diagnostics: the card itself was asked */
            d12_log("event 700 check: card %u (record position %u, version %u / live %u) vs event card %u (position %u, "
                    "version %u / live %u): gauge %d, this card %u -> %u", me ? FC_ID(me) : 0, POS(self),
                    *(uint32_t *)(self + 0xC), me ? FC_VERSION(me) : 0, live ? FC_ID(live) : 0, POS(extra),
                    *(uint32_t *)(extra + 0xC), live ? FC_VERSION(live) : 0, gauge, subj, r);
    })
    return r;
}

/* ---- filter 190 ------------------------------------------------------------------------------------------------ */
static int d12_gauge_linked(uint8_t *card, uint8_t *ref)
{
    int i, n;
    uint8_t **l;
    if (!g_d12_link_ok || !card || !ref || card == ref) return 0;
    if (!((FC_FLAGS(card) | FC_FLAGS(ref)) & D12_GAUGE_FLAG)) return 0;     /* one of the two is a gauge card */
    n = FC_LINKS_N(card);
    l = FC_LINKS(card);
    if (n > 64) n = 64;
    for (i = 0; l && i < n; i++)
        if (l[i] == ref) return 1;
    return 0;
}

/* From criteval_hook for criterion 190 (query + 0x650 = the reference card = the ability's card). */
static uint8_t dzbt12_e1_crit(void *query, uint8_t *card, int32_t *crit)
{
    uint8_t r = 0;
    if (!crit || !query) return 0;
    GUARDED("DZ-BT12 E1 filter 190", {
        int linked = d12_gauge_linked(card, *(uint8_t **)((uint8_t *)query + 0x650));
        r = (uint8_t)(g_d12_link_ok && (crit[2] ? linked : !linked));
    })
    return r;
}

/* ---- zone low 0xE8 --------------------------------------------------------------------------------------------- */
/* From zonehigh_hook: 1 = handled (the zone high is not resolved by the game). */
static int dzbt12_e1_zone_low(uint8_t *sel, uint8_t *q)
{
    if (!sel || !q || *(uint16_t *)sel != D12_ZONE_THIS_GAUGE) return 0;
    if (!g_d12_zone_ok) { q[0x5FC] = 1; return 1; }     /* match nothing */
    cq_zone(q, D12_QZONE_LINKED_GAUGE, -1);
    return 1;
}

/* ---- install: layout checks only ------------------------------------------------------------------------------- */
static void install_dzbt12_e1(void)
{
    /* action 314's handler: mov [rsp+0x20],rbx; push rbp; push r14; push r15; sub rsp,0x40; mov rbp,r9; mov r14,r8;
       movzx r15d,dx; mov rbx,rcx; test r8,r8; j.. */
    static const uint8_t put_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x55, 0x41, 0x56, 0x41, 0x57, 0x48, 0x83, 0xec, 0x40,
                                        0x49, 0x8b, 0xe9, 0x4d, 0x8b, 0xf0, 0x44, 0x0f, 0xb7, 0xfa, 0x48, 0x8b, 0xd9, 0x4d,
                                        0x85, 0xc0, 0x0f};                                         /* 0x1402fdd40 */
    /* its ctor call: flags 0x288, cards = r9, link-to = r8 (r14), kind 2, player r15w, call 0x1400ecd60 */
    static const uint8_t ctor_bytes[] = {0xc7, 0x44, 0x24, 0x28, 0x88, 0x02, 0x00, 0x00, 0x4c, 0x8b, 0xcd, 0x4d, 0x8b, 0xc6,
                                         0xc7, 0x44, 0x24, 0x20, 0x02, 0x00, 0x00, 0x00, 0x41, 0x0f, 0xb7, 0xd7, 0x48, 0x8b,
                                         0xc8, 0xe8, 0xca, 0xee, 0xde, 0xff};                      /* 0x1402fde74 */
    /* PutGauge ctor: mov [r14+0x1c8],rbx (link-to); mov eax,[rsp+0x60]; mov [r14+0x1d0],eax (kind) */
    static const uint8_t fields_bytes[] = {0x49, 0x89, 0x9e, 0xc8, 0x01, 0x00, 0x00, 0x8b, 0x44, 0x24, 0x60, 0x41, 0x89,
                                           0x86, 0xd0, 0x01, 0x00, 0x00};                          /* 0x1400ecdb7 */
    static const uint8_t flags_bytes[] = {0x44, 0x89, 0xbe, 0x98, 0x01, 0x00, 0x00};                /* 0x1400c636a +0x198 */
    /* state 2: mov r8b,1; mov edx,[rdi+0x1d0]; mov rcx,r15; call 0x1401196f0 (card kind + gauge flag) */
    static const uint8_t kind_bytes[] = {0x41, 0xb0, 0x01, 0x8b, 0x97, 0xd0, 0x01, 0x00, 0x00, 0x49, 0x8b, 0xcf, 0xe8, 0x1b,
                                         0xc2, 0x02, 0x00};                                         /* 0x1400ed4c4 */
    /* state 2: mov r14d,[rdi+0x198]; shr r14d,3; and r14d,1; shl r14d,4 (face down = flags bit 3) */
    static const uint8_t down_bytes[] = {0x44, 0x8b, 0xb7, 0x98, 0x01, 0x00, 0x00, 0x41, 0xc1, 0xee, 0x03, 0x41, 0x83, 0xe6,
                                         0x01, 0x41, 0xc1, 0xe6, 0x04};                             /* 0x1400ed54a */
    static const uint8_t k3_bytes[] = {0x83, 0xbf, 0xd0, 0x01, 0x00, 0x00, 0x03};                   /* 0x1400ed7f7 */
    static const uint8_t k4_bytes[] = {0x83, 0xbf, 0xd0, 0x01, 0x00, 0x00, 0x04};                   /* 0x1400ed834 */
    /* put_gauge_finish prologue: mov [rsp+20h],rbx; push rbp; push rsi; push rdi; push r12; push r13; push r14; push r15
       (16 bytes, position independent), its only caller = the act's state 4 (0x1400edd9d call) */
    static const uint8_t fin_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x20, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56,
                                        0x41, 0x57};                                               /* 0x1400ecf60 */
    /* query_zone_match case 18: mov edx,[rdi+0x3c]; ...; mov rax,[rdi+0x48]; movsxd rcx,ebx; cmp [rax+rcx*8],rsi */
    static const uint8_t z18_bytes[] = {0x8b, 0x57, 0x3c, 0x0f, 0x1f, 0x00, 0x3b, 0xda, 0x0f, 0x84, 0x49, 0x01, 0x00, 0x00,
                                        0x48, 0x8b, 0x47, 0x48, 0x48, 0x63, 0xcb, 0x48, 0x39, 0x34, 0xc8};   /* 0x14011c38a */
    static const uint8_t ref_bytes[] = {0x49, 0x8b, 0xb6, 0x50, 0x06, 0x00, 0x00};                  /* 0x14011bf38 rsi = q+0x650 */
    static const uint8_t t18_bytes[] = {0x8a, 0xc3, 0x11, 0x00};                                    /* 0x14011c52c table [17] */
    static const uint8_t p18_bytes[] = {0xb0, 0xf7, 0x11, 0x00};                                    /* 0x14011f884 table [17] */
    static const uint8_t pgauge_bytes[] = {0x49, 0x63, 0x48, 0x0c, 0x8d, 0x41, 0x01, 0x41, 0x89, 0x40, 0x0c, 0x49, 0x8b,
                                           0x40, 0x18, 0x66, 0xc7, 0x04, 0x48, 0x23, 0x00};         /* 0x14011f7b0 -> 0x23 */
    /* 0x14011b9c0: movzx r9d,[rdx+0x10]; mov rax,[rdx+0xd0]; mov r8d,[rdx+0xc]; mov [rcx+0x650],rax (q ref = live card) */
    static const uint8_t qref_bytes[] = {0x44, 0x0f, 0xb7, 0x4a, 0x10, 0x48, 0x8b, 0x82, 0xd0, 0x00, 0x00, 0x00, 0x44, 0x8b,
                                         0x42, 0x0c, 0x48, 0x89, 0x81, 0x50, 0x06, 0x00, 0x00};     /* 0x14011b9c0 */
    static const uint8_t flag_bytes[] = {0x8b, 0x41, 0x5c, 0xc1, 0xe8, 0x09, 0x24, 0x01, 0xc3};      /* 0x140118520 */
    static const uint8_t link_bytes[] = {0x4c, 0x8b, 0xc9, 0x48, 0x63, 0x49, 0x3c, 0x41, 0x3b, 0x49, 0x40, 0x74, 0x0f, 0x8d,
                                         0x41, 0x01, 0x41, 0x89, 0x41, 0x3c, 0x49, 0x8b, 0x41, 0x48}; /* 0x140114c30 */
    static const uint8_t c314_bytes[] = {0x4c, 0x8b, 0x8d, 0xb0, 0x11, 0x00, 0x00, 0x4c, 0x8b, 0x86, 0xd0, 0x00, 0x00, 0x00,
                                         0x48, 0x8b, 0xcb, 0xe8, 0xaa, 0x7c, 0x00, 0x00};           /* 0x1402f6080 case 314 */
    g_d12_put_ok = memcmp(RVA(0x1402fdd40), put_bytes, sizeof put_bytes) == 0 &&
                   memcmp(RVA(0x1402fde74), ctor_bytes, sizeof ctor_bytes) == 0 &&
                   memcmp(RVA(0x1400ecdb7), fields_bytes, sizeof fields_bytes) == 0 &&
                   memcmp(RVA(0x1400c636a), flags_bytes, sizeof flags_bytes) == 0 &&
                   memcmp(RVA(0x1400ed4c4), kind_bytes, sizeof kind_bytes) == 0 &&
                   memcmp(RVA(0x1400ed54a), down_bytes, sizeof down_bytes) == 0 &&
                   memcmp(RVA(0x1400ed7f7), k3_bytes, sizeof k3_bytes) == 0 &&
                   memcmp(RVA(0x1400ed834), k4_bytes, sizeof k4_bytes) == 0 &&
                   memcmp(RVA(0x1402f6080), c314_bytes, sizeof c314_bytes) == 0;
    d12_put_gauge = g_d12_put_ok ? (D12PutGaugeFn)RVA(0x1402fdd40) : NULL;
    g_d12_ev_ok = 0;
    if (g_d12_put_ok && *(uint8_t *)RVA(0x1400edd9d) == 0xE8 &&
        RVA(0x1400edd9d) + 5 + *(int32_t *)RVA(0x1400edd9e) == RVA(0x1400ecf60) &&
        *(void **)(RVA(0x1407138d8) + 38 * 8) == (void *)RVA(0x1400edb10)) {
        d12_finish_orig = (D12FinishFn)hook("put-gauge finish (DZ-BT12 E1 event 700)", RVA(0x1400ecf60), fin_bytes,
                                            sizeof fin_bytes, (void *)d12_finish_hook);
        g_d12_ev_ok = d12_finish_orig != NULL;
    }
    g_d12_zone_ok = memcmp(RVA(0x14011c38a), z18_bytes, sizeof z18_bytes) == 0 &&
                    memcmp(RVA(0x14011bf38), ref_bytes, sizeof ref_bytes) == 0 &&
                    memcmp(RVA(0x14011c52c), t18_bytes, sizeof t18_bytes) == 0 &&
                    memcmp(RVA(0x14011f884), p18_bytes, sizeof p18_bytes) == 0 &&
                    memcmp(RVA(0x14011f7b0), pgauge_bytes, sizeof pgauge_bytes) == 0 &&
                    memcmp(RVA(0x14011b9c0), qref_bytes, sizeof qref_bytes) == 0;
    g_d12_link_ok = memcmp(RVA(0x140118520), flag_bytes, sizeof flag_bytes) == 0 &&
                    memcmp(RVA(0x140114c30), link_bytes, sizeof link_bytes) == 0 &&
                    memcmp(RVA(0x14011b9c0), qref_bytes, sizeof qref_bytes) == 0;
    elog("DZ-BT12 E1: actions 640/641 (put as gauge) %s, event 700 (Arma gauge put) %s, zone low 0xE8 (this card's "
         "gauge) %s, filter 190 (gauge-linked with this card) %s",
         g_d12_put_ok ? "on" : "OFF (FightActPutGauge / action 314 code differs: nothing put)",
         g_d12_ev_ok ? "on" : "OFF (put-gauge finish differs: never fired)",
         g_d12_zone_ok ? "on" : "OFF (query zone 0x12 differs: matches nothing)",
         g_d12_link_ok ? "on" : "OFF (card links / gauge flag differ: matches nothing)");
}

/* ---- self test ------------------------------------------------------------------------------------------------- */
static uint8_t t_d12_act[0x200];
static int t_d12_put_n, t_d12_zone, t_d12_zone_n, t_d12_crit[3], t_d12_join, t_d12_pb_n, t_d12_subj_r = 1;
static uint16_t t_d12_put_player;
static void *t_d12_put_ctx, *t_d12_put_link, *t_d12_put_card0;
static int32_t t_d12_put_count;

static void *t_d12_put(void *ctx, uint16_t player, void *link_to, void *cards)
{
    CardList *l = (CardList *)cards;
    t_d12_put_n++; t_d12_put_ctx = ctx; t_d12_put_player = player; t_d12_put_link = link_to;
    t_d12_put_count = l ? l->count : -1; t_d12_put_card0 = (l && l->count > 0) ? l->data[0] : NULL;
    memset(t_d12_act, 0, sizeof t_d12_act);
    D12_ACT_LINK(t_d12_act) = link_to; D12_ACT_KIND(t_d12_act) = 2; ACT_FLAGS(t_d12_act) = 0x288;   /* as 0x1402fdd40 */
    return t_d12_act;
}
static int t_d12_fin_n, t_d12_fin_move, t_d12_fire_n;
static uint8_t *t_d12_fin_act, *t_d12_fin_card;
static uint16_t t_d12_fire_ev, t_d12_fire_player, t_d12_fire_pos;
static void *t_d12_fire_live;
static void t_d12_finish(uint8_t *act)
{
    t_d12_fin_n++; t_d12_fin_act = act;
    if (t_d12_fin_move && t_d12_fin_card) { CARD_ZONE(t_d12_fin_card) = D12_POS_GAUGE; FC_FLAGS(t_d12_fin_card) |= D12_GAUGE_FLAG; }
}
static void t_d12_fire(uint16_t player, uint16_t ev, uint8_t *card)
{
    t_d12_fire_n++; t_d12_fire_ev = ev; t_d12_fire_player = player;
    t_d12_fire_live = card ? LIVE(card) : NULL; t_d12_fire_pos = card ? POS(card) : 0;
}
static void *t_d12_recinit(uint8_t *dst, void *live)
{
    LIVE(dst) = live; OWNER(dst) = FC_PLAYER(live); POS(dst) = CARD_ZONE(live);
    *(uint32_t *)(dst + 0xC) = FC_VERSION(live);
    return dst;
}
static uint8_t t_d12_subj(uint8_t *self, uint8_t *trig, uint8_t *extra, void *list)
{
    (void)trig; (void)list;
    return (uint8_t)(t_d12_subj_r && extra && LIVE(extra) == LIVE(self));
}
static void t_d12_cq_zone(void *q, int zone, int sub) { (void)q; (void)sub; t_d12_zone = zone; t_d12_zone_n++; }
static void t_d12_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{
    (void)q; (void)sub; (void)flag; t_d12_crit[0] = kind; t_d12_crit[2] = value; t_d12_join = join;
}
static void t_d12_pb_orig(uint8_t *pair, void *query) { (void)pair; (void)query; t_d12_pb_n++; }
static uint8_t t_d12_ce_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 2; }
static uint64_t t_d12_zh_orig(uint16_t player, void *ctx, void *a3, uint8_t *sel, uint8_t *q)
{
    (void)player; (void)ctx; (void)a3; (void)sel; (void)q; t_d12_zone = -7; return 0;
}
static uint8_t t_d12_disp_orig(uint8_t *self, uint8_t *trig, uint16_t ev, uint8_t *extra, void *list)
{
    (void)self; (void)trig; (void)ev; (void)extra; (void)list; return 0x55;
}
static void *t_d12_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{
    (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1;
}

static void self_test_dzbt12_e1(void)
{
    static uint8_t g[0x4000], me[0x100], unit[0x100], gauge1[0x100], gauge2[0x100], other[0x100];
    static uint8_t rec[REC_SIZE], ev_rec[REC_SIZE], self_rec[REC_SIZE], eff[0x100], trig[0x40], q[0x660], sel[0x30];
    static void *links_me[4], *links_unit[4], *links_g1[4], *links_g2[4], *tdata[2];
    D12PutGaugeFn pg0 = d12_put_gauge; FireCoreFn fc0 = firecore_orig; SubjFn sj0 = subj_this_card; CQZone cz0 = cq_zone;
    FireFn fe0 = fire_event; RecInitFn ri0 = rec_init; D12FinishFn fo0 = d12_finish_orig;
    AddCritFn ac0 = add_criterion; PairBuildFn pb0 = pairbuild_orig; CritEvalFn ce0 = criteval_orig;
    ZoneHighFn zh0 = zonehigh_orig; DispFn dp0 = disp_orig; EffFn ef0 = eff_orig;
    int pok = g_d12_put_ok, eok = g_d12_ev_ok, zok = g_d12_zone_ok, lok = g_d12_link_ok, logs = g_d12_logs;
    CardList tl;
    void *ret;
    uint8_t pair[8];
    int32_t crit[3];
    elog("self test: DZ-BT12 E1 (actions 640/641, event 700, filter 190, zone low 0xE8)");
    CHECK(g_d12_put_ok && d12_put_gauge == (D12PutGaugeFn)RVA(0x1402fdd40),
          "DZ-BT12 E1: action 314's handler 0x1402fdd40 (FightActPutGauge: link-to +0x1C8, kind +0x1D0, flags +0x198, "
          "state 2 kind / face-down use, kinds 3 / 4 the only state-0 tests) as checked (actions 640/641 on)");
    CHECK(g_d12_ev_ok && RVA(0x1400ecf60)[0] == 0xFF && d12_finish_orig,
          "DZ-BT12 E1 (v10.6.118): put_gauge_finish 0x1400ecf60 detoured (state-4 call + vtable checked; event 700 on)");
    CHECK(g_d12_zone_ok, "DZ-BT12 E1: query zone 0x12 = gauge zone (0x23) cards linked to q+0x650 (zone low 0xE8 on)");
    CHECK(g_d12_link_ok, "DZ-BT12 E1: card links +0x3C/+0x48 (card_link) and gauge flag +0x5C bit 9 (filter 190 on)");

    memset(g, 0, sizeof g); g_test_game = g; TURN_NO(g) = 3;
    memset(me, 0, sizeof me); memset(unit, 0, sizeof unit); memset(gauge1, 0, sizeof gauge1);
    memset(gauge2, 0, sizeof gauge2); memset(other, 0, sizeof other);
    *(uint32_t *)(me + 0x18) = 18226; *(uint32_t *)(unit + 0x18) = 18247; *(uint32_t *)(other + 0x18) = 18286;
    *(uint32_t *)(gauge1 + 0x18) = 18201; *(uint32_t *)(gauge2 + 0x18) = 18202;
    CARD_ZONE(me) = 5; CARD_ZONE(unit) = 3; FC_PLAYER(me) = 0; FC_PLAYER(unit) = 0; FC_VERSION(me) = 9;
    memset(rec, 0, sizeof rec); LIVE(rec) = me; *(uint32_t *)(rec + 0xC) = 9;
    memset(eff, 0, sizeof eff);
    memset(&tl, 0, sizeof tl); tdata[0] = unit; tl.data = tdata; tl.count = 1; tl.cap = 2;
    d12_put_gauge = t_d12_put; eff_orig = t_d12_eff_orig; g_d12_put_ok = g_d12_ev_ok = g_d12_zone_ok = g_d12_link_ok = 1;
    d12_fight_reset();

    /* ---- action 640: this card face up as the target unit's gauge, kind = amount ---- */
    *(int16_t *)(eff + 0x68) = D12_ACT_PUT_SELF; *(int32_t *)(eff + 0x6C) = D12_KIND_ARMA;
    t_d12_put_n = 0; ret = (void *)1;
    CHECK(dzbt12_e1_effect(640, (void *)0x77, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && ret == t_d12_act &&
          t_d12_put_n == 1 && t_d12_put_ctx == (void *)0x77 && t_d12_put_player == 0 && t_d12_put_link == unit &&
          t_d12_put_count == 1 && t_d12_put_card0 == me,
          "640: the game's put-gauge (action 314's handler) with link-to = the target unit and cards = [this card]");
    CHECK(D12_ACT_KIND(t_d12_act) == D12_KIND_ARMA && ACT_FLAGS(t_d12_act) == D12_PUT_FLAGS_FACE_UP,
          "640: the act becomes gauge name 5 (Arma), flags 0x280 (face up, like the game's plant gauge on a unit)");
    CHECK(tl.count == 1 && tl.data == tdata, "640: the effect's own target list is left as it was");
    t_d12_put_n = 0;
    CHECK(eff_hook((void *)0x77, 0, 0, rec, NULL, eff, (uint8_t *)&tl, NULL) == t_d12_act && t_d12_put_n == 1,
          "640 through the effect dispatcher hook (returns the put-gauge act)");
    FC_VERSION(me) = 10; t_d12_put_n = 0;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && ret == NULL && t_d12_put_n == 0,
          "640: this unit moved since the trigger (other instance): nothing put");
    FC_VERSION(me) = 9; CARD_ZONE(me) = 11;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && t_d12_put_n == 0,
          "640: this card not on a circle (drop): nothing put");
    CARD_ZONE(me) = 5; CARD_ZONE(unit) = 9;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && t_d12_put_n == 0,
          "640: 'that unit' left the circles: nothing put");
    CARD_ZONE(unit) = 3; FC_PLAYER(unit) = 1;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && t_d12_put_n == 0,
          "640: an opponent's unit: nothing put (CR 7.40.2.1)");
    FC_PLAYER(unit) = 0; tl.count = 0;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && t_d12_put_n == 0,
          "640: no target: nothing put");
    tl.count = 1; tdata[0] = me;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && t_d12_put_n == 0,
          "640: the target is this card itself: nothing put");
    tdata[0] = unit; g_d12_put_ok = 0;
    CHECK(dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && ret == NULL && t_d12_put_n == 0,
          "640: OFF when the layout check failed (handled, nothing put)");
    g_d12_put_ok = 1;

    /* ---- action 641: the targets face down as this card's gauge, kind = amount ---- */
    CARD_ZONE(other) = 17; FC_PLAYER(other) = 0; LIVE(rec) = other; tdata[0] = gauge1; tdata[1] = gauge2; tl.count = 2;
    *(int16_t *)(eff + 0x68) = D12_ACT_PUT_TARGETS; *(int32_t *)(eff + 0x6C) = 0; t_d12_put_n = 0;
    CHECK(dzbt12_e1_effect(641, (void *)0x78, 1, rec, eff, (uint8_t *)&tl, &ret) == 1 && ret == t_d12_act &&
          t_d12_put_link == other && t_d12_put_count == 2 && t_d12_put_card0 == gauge1 && t_d12_put_player == 1,
          "641: the game's put-gauge with link-to = this card and the targets (as action 314)");
    CHECK(D12_ACT_KIND(t_d12_act) == 0 && ACT_FLAGS(t_d12_act) == 0x288,
          "641: gauge name 0 (none), face down kept (flags 0x288)");
    *(int32_t *)(eff + 0x6C) = 3; t_d12_put_n = 0;
    CHECK(eff_hook((void *)0x78, 1, 0, rec, NULL, eff, (uint8_t *)&tl, NULL) == t_d12_act && t_d12_put_n == 1 &&
          D12_ACT_KIND(t_d12_act) == 3, "641 through the effect dispatcher hook, amount 3 = AutoMOD name");
    tl.count = 0; t_d12_put_n = 0;
    CHECK(dzbt12_e1_effect(641, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 1 && ret == NULL && t_d12_put_n == 0,
          "641: no targets: nothing put");
    tl.count = 2;
    CHECK(dzbt12_e1_effect(642, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 0 &&
          dzbt12_e1_effect(649, NULL, 0, rec, eff, (uint8_t *)&tl, &ret) == 0,
          "actions 642 / 649 (reserved, unused): the game's dispatcher");
    *(int16_t *)(eff + 0x68) = 642; t_d12_put_n = 0;
    CHECK(eff_hook(NULL, 0, 0, rec, NULL, eff, (uint8_t *)&tl, NULL) == (void *)1 && t_d12_put_n == 0,
          "action 642 through the effect dispatcher hook reaches the game's dispatcher (test stub)");
    LIVE(rec) = me;

    /* ---- event 700: after the put-gauge finish of the act 640 made, the card now an Arma gauge ---- */
    subj_this_card = t_d12_subj; disp_orig = t_d12_disp_orig;
    fire_event = t_d12_fire; rec_init = t_d12_recinit; d12_finish_orig = t_d12_finish;
    d12_fight_reset();
    *(int16_t *)(eff + 0x68) = D12_ACT_PUT_SELF; *(int32_t *)(eff + 0x6C) = D12_KIND_ARMA; tdata[0] = unit; tl.count = 1;
    CARD_ZONE(me) = 5; FC_FLAGS(me) = 0; FC_VERSION(me) = 9;
    dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret);              /* notes "me" with t_d12_act */
    CHECK(ret == t_d12_act && g_d12_note[0].card == me && g_d12_note[0].act == t_d12_act,
          "640 notes this card with the put-gauge act it made");
    t_d12_fin_card = me; t_d12_fin_move = 1; t_d12_fin_n = 0; t_d12_fire_n = 0;
    d12_finish_hook(t_d12_act);
    CHECK(t_d12_fin_n == 1 && t_d12_fin_act == t_d12_act && t_d12_fire_n == 1 && t_d12_fire_ev == 700 &&
          t_d12_fire_player == 0 && t_d12_fire_live == me && t_d12_fire_pos == D12_POS_GAUGE,
          "700 after the game's finish of that act: fired to the owner with a FRESH record (position 35, this card)");
    t_d12_fire_n = 0;
    d12_finish_hook(t_d12_act);
    CHECK(t_d12_fin_n == 2 && t_d12_fire_n == 0, "700 only once per put (the note is used up); the finish still runs");
    CARD_ZONE(me) = 5; FC_FLAGS(me) = 0;
    dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret);
    d12_finish_hook(other);
    CHECK(t_d12_fin_n == 3 && t_d12_fin_act == other && t_d12_fire_n == 0,
          "700: another put-gauge act (the game's own) finishes as usual and fires nothing");
    t_d12_fin_move = 0; CARD_ZONE(me) = 5; FC_FLAGS(me) = 0; t_d12_fire_n = 0;
    d12_finish_hook(t_d12_act);
    CHECK(t_d12_fin_n == 4 && t_d12_fire_n == 0 && !g_d12_note[0].card,
          "700: not when the card did not reach the gauge zone (the note ends)");
    t_d12_fin_move = 1; CARD_ZONE(me) = 5; FC_FLAGS(me) = 0;
    dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret);
    TURN_NO(g) = 4; t_d12_fire_n = 0;
    d12_finish_hook(t_d12_act);
    CHECK(t_d12_fire_n == 0, "700: a note of an earlier turn does not count");
    TURN_NO(g) = 3; CARD_ZONE(me) = 5; FC_FLAGS(me) = 0;
    dzbt12_e1_effect(640, NULL, 0, rec, eff, (uint8_t *)&tl, &ret);
    g_d12_ev_ok = 0; t_d12_fin_n = 0; t_d12_fire_n = 0;
    d12_finish_hook(t_d12_act);
    CHECK(t_d12_fin_n == 1 && t_d12_fire_n == 0, "700: off when the finish detour check failed (the finish runs)");
    g_d12_ev_ok = 1; d12_fight_reset();
    memset(ev_rec, 0, sizeof ev_rec); LIVE(ev_rec) = me; OWNER(ev_rec) = 0; POS(ev_rec) = D12_POS_GAUGE; PREV_POS(ev_rec) = 5;
    FC_FLAGS(me) = D12_GAUGE_FLAG; D12_CARD_KIND(me) = D12_KIND_ARMA; CARD_ZONE(me) = D12_POS_GAUGE;
    /* dispatch */
    memset(self_rec, 0, sizeof self_rec); LIVE(self_rec) = me; memset(trig, 0, sizeof trig); *(uint16_t *)(trig + 0xC) = 700;
    CHECK(dzbt12_e1_dispatch(self_rec, trig, 700, ev_rec, NULL) == 1 && disp_hook(self_rec, trig, 700, ev_rec, NULL) == 1,
          "700: this card, in the gauge zone (also through the dispatcher hook)");
    LIVE(ev_rec) = gauge1;
    CHECK(dzbt12_e1_dispatch(self_rec, trig, 700, ev_rec, NULL) == 0, "700: another card does not match (this card)");
    LIVE(ev_rec) = me; POS(ev_rec) = 3;
    CHECK(dzbt12_e1_dispatch(self_rec, trig, 700, ev_rec, NULL) == 0, "700: the event card must be in the gauge zone");
    POS(ev_rec) = D12_POS_GAUGE; t_d12_subj_r = 0;
    CHECK(dzbt12_e1_dispatch(self_rec, trig, 700, ev_rec, NULL) == 0, "700: the game's subject_this_card must match");
    t_d12_subj_r = 1;
    CHECK(dzbt12_e1_dispatch(self_rec, trig, 701, ev_rec, NULL) == 0 && disp_hook(self_rec, trig, 709, ev_rec, NULL) == 0,
          "events 701 / 709 (reserved, unused) never match");

    /* ---- filter 190 ---- */
    add_criterion = t_d12_add_crit; pairbuild_orig = t_d12_pb_orig; criteval_orig = t_d12_ce_orig;
    memset(pair, 0, sizeof pair);
    *(int16_t *)pair = D12_FILTER_GAUGE_LINK; *(int16_t *)(pair + 2) = 1; *(int32_t *)(pair + 4) = 1;
    t_d12_crit[0] = -1; t_d12_pb_n = 0;
    pairbuild_hook(pair, NULL);
    CHECK(t_d12_crit[0] == 190 && t_d12_crit[2] == 1 && t_d12_join == 1 && t_d12_pb_n == 0,
          "filter 190: the pair becomes criterion 190 (value, join word kept), through the pair builder hook");
    *(int16_t *)pair = 191; t_d12_crit[0] = -1;
    pairbuild_hook(pair, NULL);
    CHECK(t_d12_crit[0] == -1 && t_d12_pb_n == 1, "filter 191 (reserved, unused): the game's pair builder");
    *(int16_t *)pair = 193;
    pairbuild_hook(pair, NULL);
    CHECK(t_d12_crit[0] == -1 && t_d12_pb_n == 2, "filter 193 (reserved, unused): the game's pair builder");
    /* Venesgalza (me) is Lielua's (unit) gauge: linked both ways (card_link), me has the gauge flag */
    links_me[0] = unit; FC_LINKS(me) = (uint8_t **)links_me; FC_LINKS_N(me) = 1;
    links_unit[0] = gauge2; links_unit[1] = me; FC_LINKS(unit) = (uint8_t **)links_unit; FC_LINKS_N(unit) = 2;
    FC_FLAGS(me) = D12_GAUGE_FLAG; FC_FLAGS(unit) = 0; FC_FLAGS(gauge2) = D12_GAUGE_FLAG;
    memset(q, 0, sizeof q); *(uint8_t **)(q + 0x650) = me;            /* the ability's card = this card */
    crit[0] = 190; crit[1] = 0; crit[2] = 1;
    CHECK(criteval_hook(q, unit, crit) == 1, "filter 190 value 1: the unit with this card as gauge matches");
    CHECK(criteval_hook(q, other, crit) == 0, "filter 190 value 1: another unit (no link) does not");
    CHECK(criteval_hook(q, me, crit) == 0, "filter 190 value 1: this card itself does not");
    crit[2] = 0;
    CHECK(criteval_hook(q, unit, crit) == 0 && criteval_hook(q, other, crit) == 1, "filter 190 value 0: the opposite");
    crit[2] = 1; FC_FLAGS(me) = 0;
    CHECK(criteval_hook(q, unit, crit) == 0, "filter 190: a link without a gauge card (e.g. an attached card) does not count");
    FC_FLAGS(me) = D12_GAUGE_FLAG;
    /* this card's gauge (086): the order card (other) with gauge cards linked to it */
    links_g1[0] = other; FC_LINKS(gauge1) = (uint8_t **)links_g1; FC_LINKS_N(gauge1) = 1; FC_FLAGS(gauge1) = D12_GAUGE_FLAG;
    links_g2[0] = unit; FC_LINKS(gauge2) = (uint8_t **)links_g2; FC_LINKS_N(gauge2) = 1;
    *(uint8_t **)(q + 0x650) = other;
    CHECK(criteval_hook(q, gauge1, crit) == 1 && criteval_hook(q, gauge2, crit) == 0,
          "filter 190 value 1: this card's gauge card matches, another card's gauge does not");
    g_d12_link_ok = 0;
    CHECK(criteval_hook(q, gauge1, crit) == 0, "filter 190: off when the link check failed (matches nothing)");
    crit[2] = 0;
    CHECK(criteval_hook(q, gauge2, crit) == 0, "filter 190 value 0: off -> matches nothing either");
    g_d12_link_ok = 1; crit[0] = 191;
    CHECK(criteval_hook(q, gauge1, crit) == 2, "criterion 191 (reserved): the game's evaluator");

    /* ---- zone low 0xE8 ---- */
    cq_zone = t_d12_cq_zone; zonehigh_orig = t_d12_zh_orig;
    memset(sel, 0, sizeof sel); *(uint16_t *)sel = 0xE8; *(uint16_t *)(sel + 2) = 0xF0;
    memset(q, 0, sizeof q); t_d12_zone = 0; t_d12_zone_n = 0;
    zonehigh_hook(0, NULL, NULL, sel, q);
    CHECK(t_d12_zone == D12_QZONE_LINKED_GAUGE && t_d12_zone_n == 1 && q[0x5FC] == 0,
          "zone low 0xE8 (+ high 0xF0): only the game's query zone 0x12 (this card's gauge), through the zone hook");
    *(uint16_t *)(sel + 2) = 0x91; t_d12_zone = 0; t_d12_zone_n = 0;
    zonehigh_hook(0, NULL, NULL, sel, q);
    CHECK(t_d12_zone == D12_QZONE_LINKED_GAUGE && t_d12_zone_n == 1, "zone low 0xE8: whatever the zone high says");
    g_d12_zone_ok = 0; t_d12_zone = 0; t_d12_zone_n = 0;
    zonehigh_hook(0, NULL, NULL, sel, q);
    CHECK(t_d12_zone_n == 0 && q[0x5FC] == 1, "zone low 0xE8: off when the query-zone check failed (matches nothing)");
    g_d12_zone_ok = 1; q[0x5FC] = 0; *(uint16_t *)sel = 1; *(uint16_t *)(sel + 2) = 3; t_d12_zone = 0;
    zonehigh_hook(0, NULL, NULL, sel, q);
    CHECK(t_d12_zone == -7, "other zone lows: the game's zone resolver as before");
    CHECK(dzbt12_e1_zone_low(sel, NULL) == 0 && dzbt12_e1_zone_low(NULL, q) == 0, "zone low: no selector / query -> no");

    d12_put_gauge = pg0; firecore_orig = fc0; subj_this_card = sj0; cq_zone = cz0; add_criterion = ac0;
    fire_event = fe0; rec_init = ri0; d12_finish_orig = fo0;
    pairbuild_orig = pb0; criteval_orig = ce0; zonehigh_orig = zh0; disp_orig = dp0; eff_orig = ef0;
    d12_fight_reset();
    g_d12_put_ok = pok; g_d12_ev_ok = eok; g_d12_zone_ok = zok; g_d12_link_ok = lok; g_d12_logs = logs;
    g_test_game = NULL;
}
