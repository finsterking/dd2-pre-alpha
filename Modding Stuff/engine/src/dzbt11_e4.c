/* ---- v10.6.30 candidate, DZ-BT11 worker E4: XoverDress / soul / ride / boost ----------------------------------------
 * #included by vgdd2_engine.c after opplook.c. Numbers reserved for this worker: events 570-579, conditions 1130-1139,
 * actions 510-519, statuses 514-515, dynamic 162-163, history 250-259, filter types 122-125, zone low 0xF8 (0xF6 / 0xF7: namesel.c v10.6.95),
 * select places 42-45. USED: condition 1130, actions 510 / 511 / 512, statuses 514 / 515, filter type 122. Every other
 * number of the range keeps the game's default (conditions 1131-1139 false, actions 513-519 go to the game's
 * dispatcher, filters 123-125 to the game's pair builder, the events / places / zone lows / numbers / history types
 * are never produced). Statuses 514/515 are outside eAdditionalKind 0..237 like 494-507 (every kind switch of the
 * game takes its default; status records keep the kind as an int32, no table is indexed by it).
 *
 * Hooks (NEW, nobody else hooks these): mid hooks 0x14032c8fd / 0x14032ca4a in FightActAppendCard state 2
 * (sub_14032c570, "dress follows the outer"), mid hook 0x1400f3222 in FightActReturnDeck state 1 (sub_1400f3050), and
 * a function-start detour of per_x_amount 0x1402f6780; v10.6.31: mid hook 0x1400dc8a3 in FightMainPhase state 11 (the
 * XoverDress material list right before FightActAbilityXOverDress is made). Everything else is a one-line dispatch from existing hooks:
 * ride check (ride_hook), effect dispatcher (eff_hook), action -> status (status_of_effect), conditions (cond_hook),
 * numbers (resolve_hook), query zone check (zonematch_hook), query pair builder (pairbuild_hook), query criteria
 * (criteval_hook) and the AUTO trigger gate (trig_gate_hook). Every site is memcmp-checked at install; on a mismatch
 * that piece stays off and one log line says so.
 *
 * ---- originalDress (RE of the exe, 2026-10-31) ------------------------------------------------------------------
 * An originalDress card has card flag 0x4000 (card +0x5C) and is linked both ways with its outerDress (card +0x3C
 * count / +0x48 FightCard pointers; link 0x140114c30, unlink one 0x1401155d0, unlink all 0x140115600); it lies in the
 * outer's RC circle list (its zone +0x20 is that RC position). originalDress of X = X's links with flag 0x4000 that
 * link back (0x140116a10 -> 0x140134910). FightActAbilityXOverDress (vtable 0x1406fafb0, update 0x1400c57b0, made by
 * FightMainPhase state 11 from the think's command kind 0x19: card, circle, material list) removes the hand card,
 * appends it, then FightActAppendDressOwner (0x14032d200) flags + links every material (and re-links the materials'
 * own originalDress) and fires event 153 ("placed on RC by XoverDress"). The XoverDress material CHOICE itself is
 * made by the think (the human UI's picker and the CPU planner 0x140147e60) before any of this.
 * Moving a card (CR 6.7.5): FightActRemoveCard state 1 (0x140337250) takes the card and its linked originalDress out of
 * their zones; FightActAppendCard state 2 (0x14032c570) is where the originalDress follow: for each moved card r15
 * (record list act+0x140, destinations act+0x180 = u32 {u16 owner, u16 ePosition}), for each of its originalDress rbx
 * not in the list: move_apply_flags(act, fighter, rbx, r14 = the outer's destination) puts it into that zone at once
 * (zone change reset 0x140168ad0: every status except kinds 15/35/94/95 is dropped, version +1; then zone_insert),
 * and, unless the destination is a circle (0x140126390: ePosition 1-7), it joins the list with the destination [r14],
 * loses flag 0x4000 and is unlinked; afterwards the outer itself gets move_apply_flags (its statuses are still there
 * during its originalDress loop). Every Put* act (drop, soul, bind zone, hand, deck) goes RemoveCard -> AppendCard.
 * FightActReturnDeck state 1 (0x1400f3050) instead collects the originalDress itself (unlinks them and adds them to its
 * own list, for the deck-order prompt) before its RemoveCard / AppendCard. FightActBind state 4 (0x1400e3a40) and
 * ReturnDeck state 7 (0x1400f1ee0) only hold D-PR/506's fixed variant (player status 0x73 + bound/returned by the
 * opponent's effect: outer to drop, "Trickstar" originalDress to hand, the rest to drop).
 *
 *   action 510 -> status 514  "originalDress go to the drop instead": the status's amount (= the effect amount) is a
 *              bit set: 1 = when this unit leaves (RC) to a zone other than the drop (Judgment Blades Equip, Ars Vairina
 *              DZ-BT11/001 #3: CONT {RC}, target 0x210000), 2 = when this unit is put into the deck or the bind zone
 *              (Trickstar & Suendi DZ-BT11/003 #3: CONT without circle, target 0x680000 = this card's outerDress, like
 *              Kalmodak D-BT13/061 #0). Hook A (0x14032c8fd, the outer's originalDress loop is about to start): when the
 *              outer r15 has an active 514 whose bits apply to its destination (bit 1: not the drop, VC / GC
 *              included; bit 2: deck 8 / bind 14; another RC 2-6 never: the unit stays on the field), r14 is
 *              pointed at a {owner, drop 11} destination for the whole loop, so the game itself puts every
 *              originalDress into the drop (zone insert, list entry, flag, unlink); v10.6.146: a destination of the
 *              OTHER player (imprisoned: {opponent, 24}) too, with the loop's fighter [rbp+0x77] swapped to the
 *              outer's player's (before, such a move was left to the game and they followed into the Prison); hook B
 *              (0x14032ca4a, right after the loop) puts r14 (and the fighter) back before the outer's own move. Hook C (0x1400f3222,
 *              ReturnDeck state 1, the outer's originalDress list is about to be fetched): for such an outer (bits 1 or 2
 *              both apply to the deck) the fetch is skipped (stolen bytes emulated, list left empty), so its originalDress
 *              stay linked, are taken out by RemoveCard and reach hooks A/B in AppendCard. Bound by D-PR/506's variant:
 *              the outer goes to the drop, so 514 does not apply (it never reaches the bind zone).
 *   action 511 -> status 515  "this card cannot leave the soul by a card's ability" (Solitary Hero, Isami Ao DZ-BT09/EX25
 *              #1: CONT {Soul}, target 0x230000, with its "Bravern" vanguard condition). Every card query of the game
 *              tests each card with query_zone_match 0x14011bee0 (selects, effect targets, cost candidates
 *              cost_req_candidates 0x1402dcd80 and the request queries the cost / select UI evaluates, and also
 *              counts): a card in the soul (ePosition 10) with an active 515 does not match, EXCEPT while the game is
 *              counting: inside a condition (cond_hook, game kinds < 1000), a dynamic number 99-129 (resolve_hook) or
 *              a "for each" amount (per_x_amount 0x1402f6780, detoured). So it cannot be Soul Blasted, chosen from the
 *              soul or taken by "all cards in your soul" effects, yet "your soul has N cards / a card with 'Isami Ao'"
 *              still sees it. Rule moves (no query) are untouched. Not covered: hard-coded abilities that count the
 *              soul with their own query_count (none in the Bravern deck), select counts with the soul multiplier.
 *   action 512  "until end of turn, the AUTO abilities of the targets do not activate" (Ars Vairina #2: the cards it puts
 *              as originalDress; statuses do not survive the move, see the zone change reset above). The targets'
 *              FightCards are recorded with the turn (TURN_NO g+0x33DC) in a DLL table (128 entries; a lower turn
 *              number than seen before = a new fight: table cleared); the AUTO trigger gate 0x14011a3f0 (trig_gate_hook,
 *              only caller trigger_check_ability 0x140313a80) refuses such a card for the rest of that turn, wherever
 *              it is. No status, no act (the dispatcher returns NULL like action 440).
 *   condition 1130  this card is an originalDress (live card flag 0x4000 and at least one link): Suendi #2's {AUTO}
 *              (no circle, event 111 "your unit is attacked", as D-PR/629 #1 from the bind zone) only from there.
 *   filter 122  value 1 = the card has "Boost", 0 = it does not (selects, conditions, effect targets: query pairs ->
 *              criterion 122). Read the way the game's boost check 0x140117bb0 reads it, without its "cannot boost"
 *              parts (statuses 0x21 / 0x32, flags): a granted "Boost" (status 13, action 19) -> yes; else lost "Boost"
 *              (status 0xEA action 420, 0xAC) -> no; else the printed skill (master +0x3E via 0x140277490) == 1.
 *              Bandmaster of Blooming Dreams, Lianorn Traumend DZ-BT11/013 #2 "{STAND} all of your back row units with
 *              Boost".
 *   ride check (no spec value)  card 9051 "Beyond Bang Brave!! Bang Brave Big Bravern" (DZ-BT09/EX01) can be ridden
 *              only while an ability of card 9054 "Brother-in-Arms, Superbia (Deathdrives)" resolves (the
 *              own_ride_only rule of Minerva 8810 with "allowed ability card" = 9054; no printings of either exist).
 *
 * v10.6.31: 514 bit 4 = Trickstar & Suendi DZ-BT11/003 #1 ("When you would choose originalDress for XoverDress, you
 * may choose this unit as one 'Trickstar' and one <Prayer Dragon> for a total of two cards"; CONT {RC}, target
 * 0x210000, action 510 amount 4: the game's own CONT machinery keeps the status only while that row applies).
 * How the game picks XoverDress materials (RE 2026-10-31): the main phase command (request 7) is taken apart by the
 * choice think's state machine (sub_1401483e0 state 7 -> sub_140146ff0): for the keyword-12 row it asks one request
 * of kind 0x28 PER SELECT of step 0 (sub_140147a50: spec +0x268 the ability, +0x270 the card record, +0xe08 step,
 * +0xe0c select index = think +0xe74), built by request_build 0x1401277e0 case 0x28 through the row's own
 * table_select_setup (vf36): candidates = that select's query (part +0x338 / +0x340), part type 0x2e. The cards
 * chosen for each select are appended to the command's material list (think +0xf00 -> [0]) WITHOUT a check against
 * the earlier selects (vanilla never needed one: "Trickstar" D-SD01/009 is race 72 only; every XoverDress row of the
 * game and of the mod is one "Trickstar" select (filter 1 = id 9) + one <Prayer Dragon> select (filter 7 = 90)).
 * The finished command (kind 0x19: card, circle, list) reaches FightMainPhase (state 5 0x1400dbfc0 copies the list
 * to +0xa70; +0x1a0 = the card) and state 11 hands +0xa70 to FightActAbilityXOverDress (0x1400c6240 -> act +0x140),
 * whose AppendDressOwner links every listed record. So Suendi (also "Trickstar" by its #0, race2 <Prayer Dragon>)
 * can already be chosen in BOTH selects (human UI, CPU, network peer alike), and was then linked twice.
 * Hook D (mid, 0x1400dc8a3 = state 11 right before the act is made, rsi = FightMainPhase): every card listed more
 * than once is kept once. Counting one card as two materials is legal only for a card with an active 514 bit 4, on
 * RC, listed exactly twice, for a row with a "Trickstar" select and a <Prayer Dragon> select (the row found on the
 * XoverDress card by card_ability_at 0x1401156b0: FightTableAbility (vtable 0x140802630), keyword obj+0x60 == 12,
 * step 0 selects obj+0x37c count, entries obj+0x380 + 0x78 i, selector pairs +0x48..+0x5c); any other repeat is
 * logged as not allowed and still listed once (never linked twice). The CPU may or may not pick Suendi twice (the
 * option is "you may"); nothing else changes for it. The same dedupe runs on every client (network / replays: the
 * command carries the list as chosen). Not changed: whether the game OFFERS XoverDress when only Suendi is there
 * (if its availability test counts per select, it does; untested).
 *
 * v10.6.69: order cards (Bavsargra's Arms) as originalDress. Ars Vairina #2 puts ALL cards from the drop as originalDress;
 * an order card in that state has the main type originalDress (CR 2.9.3.4 / 2.9.4.1), so it stays with its outerDress.
 * The game had two Arms rules in the way (RE 2026-11-08; Arms = order type 2, sub-kind 7 "Equip", armed = linked to the
 * vanguard with the same +0x3C/+0x48 links as originalDress and put in the VC circle; FightActAbilityEquipment vtable
 * 0x140804cb0, update 0x1400c1f40: state 0 can-arm 0x140314f20 (Deity Arms keyword 4/3 row vf 0xa8), 2 link + AppendCard
 * to VC, 4 events 99 / 18 / 383, 5 Deity Arms rule over the vanguard's linked Arms 0x140134d40 -> older same side to drop):
 *  - FightActAppendCard state 2 unlinks an Arms card moved anywhere but the VC (0x14032cadd..0x14032cb03), AFTER
 *    FightActAppendDressOwner linked it: Ars Vairina's new Arms originalDress were left in the RC unlinked; block 3 right
 *    after clears flag 0x4000 only while links remain, so the flag stuck to the card in every later zone.
 *  - rule check state 7 0x1400d7290 (CR 13.11.3 "a face up order card on a circle goes to the drop") keeps only an Arms
 *    card armed to a vanguard on VC (0x1401180c0): the unlinked Arms (and any order put as originalDress) went to the drop.
 *  - a card with the stale flag that was armed later (Bavsargra Aksayya #1 from the drop, or played after a trip to the
 *    hand) was unlinked from the vanguard by block 3 (flag + link, destination VC is no RC): "when armed" fired in state
 *    4, then 13.11.3 dropped it. Rule check state 10 0x1400d6610 (Arms on the VC only: relink, same name, unarmed) and the
 *    ride act 0x14033bc90 only look at the VC circle.
 * Hook E (mid, 0x14032cadd, 20 bytes, always resumes at 0x14032cb03): the game's Arms unlink re-done; an Arms card that is
 * an originalDress on that RC (x4_rc_outer: flag 0x4000, linked both ways to a non-originalDress card of the same player
 * in the same circle) keeps its link, every other unlinked Arms card also loses flag 0x4000. Hook F (mid, 0x1400d73e1,
 * 14 bytes, always resumes): rule 13.11.3 also keeps an order card for which x4_rc_outer finds an outerDress.
 *
 * v10.6.32: "choose up to one X and up to one Y" (select number mode 0x11, e.g. Vairina Jheva D-BT06/001 #0 "up to one 'Trickstar' and up to one <Prayer Dragon> unit from your drop", one select,
 * filters 1 = 9 OR 7 = 90, number 0x20011). select_kind_setup 0x140311a50 case 0x11 sets request +4 = 0x10 and
 * +0x291; the select setup 0x14030f7b0 then stores each filter pair of the selector as {u16 type, u16 join, i32 value}
 * at request +0x30C (count +0x308, at most 3) and appends each pair's matches to the candidates. The only rule that
 * makes it "one per filter" is in cost_card_choosable_in 0x140166180 (0x1401663db): a candidate is refused when it
 * matches (record_filter_pairs 0x1400b1e20 on card_ref_init records) a filter that an already chosen card (selection
 * +0x3C / +0x48) matches. A card matching two filters therefore blocked both: Trickstar & Suendi (named "Trickstar"
 * by its #0, a CONT the CONT update applies to every card of the fighter that passes its circles, the drop included,
 * and race2 <Prayer Dragon>) chosen first blocked every <Prayer Dragon>, a <Prayer Dragon> chosen first blocked it.
 * The right rule: a card may fill any ONE filter it matches; the choice is allowed if the chosen cards plus the
 * candidate can be given distinct filters. dzbt11_e4_choosable (called from E5's existing detour of 0x140166180,
 * right after the game's answer) does that for every card: when the game said no, the request has +0x291 and every
 * involved card matches at least one of the pairs, it looks for such an assignment (at most 3 filters, backtracking);
 * if one exists it asks the game again with +0x291 cleared for that call (all its other rules still apply) and
 * restores the flag. When no card matches two filters, an assignment exists exactly when the game's rule allows, so
 * nothing changes there; a "yes" of the game is never turned into "no". The CPU and the human UI both use this test. */
#define X4_ACT_DRESS_DROP   510
#define X4_ACT_SOUL_LOCK    511
#define X4_ACT_NO_AUTO      512
#define X4_K_DRESS_DROP     514
#define X4_K_SOUL_LOCK      515
#define X4_COND_DRESS       1130
#define X4_FILTER_BOOST     122
#define X4_DROP_LEAVE       1        /* 514 amount bit: leaving to a zone other than the drop */
#define X4_DROP_DECK_BIND   2        /* 514 amount bit: put into the deck or the bind zone */
#define X4_DRESS_TWO        4        /* 514 amount bit (v10.6.31): may count as one "Trickstar" + one <Prayer Dragon> */
#define X4_KW_XOVERDRESS    12       /* ability header keyword of the [XoverDress] row */
#define X4_TRICKSTAR_ID     9        /* filter 1 value of the "Trickstar" select */
#define X4_RACE_PRAYER      90       /* filter 7 value of the <Prayer Dragon> select */
#define X4_DRESS_FLAG       0x4000   /* card +0x5C: is an originalDress */
#define X4_POS_DECK         8
#define X4_POS_SOUL         10
#define X4_POS_DROP         11
#define X4_POS_BIND         14
#define X4_ST_BOOST         13       /* gets "Boost" (action 19) */
#define X4_ST_LOSE_BOOST    0xEA     /* loses "Boost" and cannot get it (action 420) */
#define X4_ST_LOSE_BOOST2   0xAC     /* hard-coded "loses Boost" */
#define X4_NO_AUTO_MAX      128

typedef int32_t (*X4SkillFn)(void *id_field);
typedef int32_t (*X4PerXFn)(void *a, void *b, void *c, void *d, void *e, void *f);
static X4SkillFn x4_skill;                 /* 0x140277490(&card id): printed skill (1 = Boost) */
static X4PerXFn x4_perx_orig;
typedef uint64_t (*X4ContApplyFn)(void *act);
static X4ContApplyFn x4_cont_orig;         /* cont_apply 0x140327460 (v10.6.54) */
static int g_x4_dress_ok, g_x4_deck_ok, g_x4_perx_ok, g_x4_boost_ok, g_x4_cont_ok;
static int g_x4_count_depth;               /* > 0 while the game counts (soul-locked cards still count) */
static int g_x4_lock_seen;                 /* a status 515 was ever built (fast path for the zone check) */
static uint8_t *g_x4_swap_outer;           /* hook A: the outer whose originalDress go to the drop */
static uint64_t g_x4_saved_r14;
static uint32_t g_x4_drop_dest;
static uint64_t *g_x4_fighter_slot;        /* v10.6.146 hook A: [rbp+0x77] (the loop's fighter) while it is swapped */
static int g_x4_fighter_ok;                /* v10.6.146: [rbp+0x77] is the loop's fighter (install byte check) */
static uint64_t g_x4_saved_fighter;
static uint64_t g_x4_deck_resume;
static struct { void *card; int32_t turn; } g_x4_no_auto[X4_NO_AUTO_MAX];
static int32_t g_x4_no_auto_turn = -1;

static void x4_fight_reset(void)               /* v10.6.39: a new fight starts (engine_fight_reset) */
{
    memset(g_x4_no_auto, 0, sizeof g_x4_no_auto);
    g_x4_no_auto_turn = -1;
    g_x4_count_depth = 0;                       /* v10.6.40: a fault inside the counted call skipped its decrement */
}
static long g_x4_logs;
typedef void *(*X4AbilityAtFn)(void *card, int32_t index, uint8_t flag);
static X4AbilityAtFn x4_ability_at;         /* card_ability_at 0x1401156b0 */
static uint8_t *g_x4_table_vtbl;            /* fight::FightTableAbility vtable 0x140802630 */
static int g_x4_xod_ok;
typedef uint8_t (*X4ChooseFn)(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel);
typedef uint8_t (*X4RecPairFn)(uint8_t *rec, int16_t type, int32_t value);
static X4ChooseFn x4_choose_game;           /* the game's cost_card_choosable_in (E5's trampoline) */
static X4RecPairFn x4_recpair;              /* record_filter_pairs 0x1400b1e20 (through the engine's hook) */
static RecInitFn x4_rec_init;               /* card_ref_init 0x140119920 */
static int g_x4_mode11_ok;
static long g_x4_mode11_logs;
/* v10.6.69: order cards (Arms) as originalDress, hooks E / F */
typedef void (*X4FlagSetFn)(void *card, uint32_t flags, uint8_t on);
typedef void (*X4UnlinkAllFn)(void *card);
typedef uint8_t (*X4ArmedFn)(void *card);
static X4FlagSetFn x4_flag_set;             /* card_flag_set 0x1401198c0 (card, flags, on) */
static X4UnlinkAllFn x4_unlink_all;         /* 0x140115600: unlink a card from every card linked to it */
static X4ArmedFn x4_armed;                  /* 0x1401180c0: an Arms card armed to a vanguard on VC */
static int g_x4_arms_ok, g_x4_order_ok;
static uint64_t g_x4_arms_resume, g_x4_order_keep, g_x4_order_drop;
static long g_x4_arms_logs, g_x4_order_logs;

/* ---- statuses ---------------------------------------------------------------------------------------------- */
static int32_t dzbt11_e4_status_kind(int16_t action)
{
    if (action == X4_ACT_DRESS_DROP) return X4_K_DRESS_DROP;
    if (action == X4_ACT_SOUL_LOCK) { g_x4_lock_seen = 1; return X4_K_SOUL_LOCK; }
    return 0;
}

static int x4_active_status(uint8_t *card, int32_t kind, uint32_t *bits)
{
    uint8_t *e = *(uint8_t **)(card + 0x68 + 0x18);
    int i, n = *(int32_t *)(card + 0x68 + 0xC), found = 0;
    if (bits) *bits = 0;
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind) {
            found = 1;
            if (bits) *bits |= (uint32_t)*(int32_t *)(e + 0x20);
        }
    return found;
}

/* bits of the active 514 statuses of a card (0 = none) */
static uint32_t x4_dress_bits(uint8_t *card)
{
    uint32_t b = 0;
    if (!card) return 0;
    x4_active_status(card, X4_K_DRESS_DROP, &b);
    return b & (X4_DROP_LEAVE | X4_DROP_DECK_BIND);
}

/* do this outer's originalDress go to the drop instead of following it to `zone` (an ePosition)? */
static int x4_dress_to_drop(uint8_t *outer, uint16_t zone)
{
    uint32_t b;
    if (!outer || (zone >= 2 && zone <= 6)) return 0;          /* to another RC: it stays on the field, they stay with it */
    b = x4_dress_bits(outer);
    return ((b & X4_DROP_LEAVE) && zone != X4_POS_DROP) ||
           ((b & X4_DROP_DECK_BIND) && (zone == X4_POS_DECK || zone == X4_POS_BIND));
}

static void x4_log_dress(const char *how, uint8_t *outer, uint16_t zone)
{
    if (g_x4_logs++ < 60)
        elog("originalDress of card %u go to the drop instead of ePosition %u (%s, status 514 bits %u)", FC_ID(outer),
             zone, how, x4_dress_bits(outer));
}

/* hook A, FightActAppendCard state 2 at 0x14032c8fd (r15 = the moved card, r14 = its destination u32 {owner, zone}),
 * just before its originalDress are fetched: point r14 at a drop destination for the whole loop.
 * The loop puts each originalDress with zone_insert(fighter [rbp+0x77], ...) (move_apply_flags 0x14032c120), and that
 * fighter is the DESTINATION owner's (0x1400c8770(act, [r14] owner) at 0x14032c859). v10.6.146: when the outer goes to
 * a zone of the other player (imprisoned: FightActImprison state 3 0x1400ea230 appends it to {opponent, 24}), the
 * fighter is swapped to the outer's own for the loop too (hook B puts it back before 0x14032ca50 reads it for the
 * outer's own move), so the originalDress reach the outer's player's drop, not the Prison (Ars Vairina #3: imprisoned
 * is "other than the drop"). Before v10.6.146 such a destination was left to the game: they followed into the Prison. */
static void x4_dress_loop_cb(Regs *r)
{
    if (!g_x4_dress_ok) return;                    /* both hooks or none */
    GUARDED("originalDress to the drop (loop)", {
        uint8_t *outer = (uint8_t *)r->r15;
        uint32_t dest = r->r14 ? *(uint32_t *)r->r14 : 0;
        uint16_t me = outer ? FC_PLAYER(outer) : 0, to = (uint16_t)dest;
        g_x4_swap_outer = NULL;
        g_x4_fighter_slot = NULL;
        if (outer && r->r14 && me <= 1 && to <= 1 && x4_dress_to_drop(outer, (uint16_t)(dest >> 16))) {
            uint8_t *g = game();
            uint64_t mine = 0;
            if (to != me && g_x4_fighter_ok && r->rbp && g) mine = (uint64_t)fighter_of(g + (me + 0x1C) * 0x38);
            if (to == me || mine) {
                g_x4_drop_dest = (uint32_t)me | ((uint32_t)X4_POS_DROP << 16);
                g_x4_saved_r14 = r->r14;
                g_x4_swap_outer = outer;
                r->r14 = (uint64_t)&g_x4_drop_dest;
                if (mine) {                        /* the other player's zone: the loop inserts with our fighter */
                    g_x4_fighter_slot = (uint64_t *)(r->rbp + 0x77);
                    g_x4_saved_fighter = *g_x4_fighter_slot;
                    *g_x4_fighter_slot = mine;
                }
                x4_log_dress(mine ? "moved to the other player's zone" : "moved", outer, (uint16_t)(dest >> 16));
            } else if (g_x4_logs++ < 60)
                elog("originalDress of card %u: no fighter for player %u, they follow it to player %u ePosition %u",
                     FC_ID(outer), me, to, dest >> 16);
        }
    })
}

/* hook B at 0x14032ca4a (after the loop, before the moved card's own move): the outer's destination back, and the
 * loop's fighter (v10.6.146; the stolen bytes read [rbp+0x77] right after this callback) */
static void x4_dress_after_cb(Regs *r)
{
    if (g_x4_swap_outer && g_x4_swap_outer == (uint8_t *)r->r15 && r->r14 == (uint64_t)&g_x4_drop_dest)
        r->r14 = g_x4_saved_r14;
    if (g_x4_fighter_slot && g_x4_fighter_slot == (uint64_t *)(r->rbp + 0x77))
        *g_x4_fighter_slot = g_x4_saved_fighter;
    g_x4_swap_outer = NULL;
    g_x4_fighter_slot = NULL;
}

/* hook C, FightActReturnDeck state 1 at 0x1400f3222 (rbx = the card to return, its originalDress list about to be
 * fetched): for an outer whose originalDress go to the drop, skip the fetch so they stay linked (AppendCard sends them) */
static void x4_deck_dress_cb(Regs *r)
{
    GUARDED("originalDress to the drop (deck)", {
        uint8_t *outer = (uint8_t *)r->rbx;
        if (outer && g_x4_deck_resume && x4_dress_to_drop(outer, X4_POS_DECK)) {
            uint8_t *bp = (uint8_t *)r->rbp;
            *(uint64_t *)(bp - 0x51) = r->rdi;        /* mov [rbp-0x51], rdi   */
            *(uint32_t *)(bp - 0x59) = (uint32_t)r->r14;   /* mov [rbp-0x59], r14d  */
            r->rdx = (uint64_t)(bp - 0x69);           /* lea rdx, [rbp-0x69]   */
            r->rcx = (uint64_t)outer;                 /* mov rcx, rbx          */
            r->resume = g_x4_deck_resume;             /* after the call: the list stays empty */
            x4_log_dress("returned to the deck", outer, X4_POS_DECK);
        }
    })
}

/* ---- v10.6.69: order cards (Arms) as originalDress (hooks E / F) ------------------------------------------------ */
/* The outerDress of `card` when card is an originalDress on a rear-guard circle: card flag 0x4000, on RC 2-6, linked
 * both ways to a card of the same player in the same circle that is not an originalDress itself. NULL otherwise. */
static uint8_t *x4_rc_outer(uint8_t *card)
{
    int i, j, n, m;
    uint8_t **l, **l2;
    if (!card || !(FC_FLAGS(card) & X4_DRESS_FLAG) || CARD_ZONE(card) < 2 || CARD_ZONE(card) > 6) return NULL;
    n = FC_LINKS_N(card); l = (uint8_t **)FC_LINKS(card);
    if (!l || n <= 0 || n > 0x400) return NULL;
    for (i = 0; i < n; i++) {
        uint8_t *o = l[i];
        if (!o || o == card || (FC_FLAGS(o) & X4_DRESS_FLAG) || CARD_ZONE(o) != CARD_ZONE(card) || FC_PLAYER(o) != FC_PLAYER(card))
            continue;
        m = FC_LINKS_N(o); l2 = (uint8_t **)FC_LINKS(o);
        if (!l2 || m <= 0 || m > 0x400) continue;
        for (j = 0; j < m; j++) if (l2[j] == card) return o;
    }
    return NULL;
}

/* hook E, FightActAppendCard state 2 at 0x14032cadd (after the moved card r15 reached its destination r14): the game's
 * "an Arms card moved anywhere but the VC loses all its links" (record [rbp+7] +0x324 == 2 order, +0x32C == 7 Arms,
 * destination ePosition != 1 -> unlink_all(r15)) is done here instead, resuming after it at 0x14032cb03:
 *  - an Arms card that is an originalDress on that RC keeps its link to its outerDress. Judgment Blades Equip, Ars
 *    Vairina DZ-BT11/001 #2 puts all cards from the drop as originalDress: FightActAppendDressOwner links them first,
 *    then this move unlinked Bavsargra's Arms again, and rule check 13.11.3 (hook F) dropped them;
 *  - every other Arms card it unlinks also loses card flag 0x4000 (block 3 only clears it while links remain). Such a
 *    stale flag made the next arming of that card fail: Equipment state 2 links it to the vanguard, AppendCard block 3
 *    takes it for an originalDress leaving its RC (flag + links, destination not an RC) and unlinks it, its "when this
 *    card is armed" still fires in state 4, then 13.11.3 drops it as an order card on a circle that is not armed. */
static void x4_arms_unlink_cb(Regs *r)
{
    uint8_t *rec = *(uint8_t **)(r->rbp + 7);           /* mov rbx, [rbp+7]: the moved card's record */
    r->rbx = (uint64_t)rec;
    r->resume = g_x4_arms_resume;                       /* the game's own check + unlink call are skipped */
    GUARDED("Arms originalDress links (DZ-BT11 E4)", {
        uint8_t *card = (uint8_t *)r->r15, *outer;
        uint16_t pos = r->r14 ? *(uint16_t *)((uint8_t *)r->r14 + 2) : 0;
        if (rec && card && *(int32_t *)(rec + 0x324) == 2 && *(int32_t *)(rec + 0x32C) == 7 && pos != 1) {
            outer = pos >= 2 && pos <= 6 ? x4_rc_outer(card) : NULL;
            if (outer) {
                if (g_x4_arms_logs++ < 40)
                    elog("Arms card %u stays an originalDress of card %u (ePosition %u)", FC_ID(card), FC_ID(outer), pos);
            } else {
                if (FC_FLAGS(card) & X4_DRESS_FLAG) x4_flag_set(card, X4_DRESS_FLAG, 0);
                x4_unlink_all(card);
            }
        }
    })
}

/* hook F, rule check state 7 0x1400d7290 (CR 13.11.3 "a face up order card on a circle goes to the drop"; rbx = a record
 * of an order card in a circle) at 0x1400d73e1: the game keeps only an Arms card armed to a vanguard on VC
 * (0x1401180c0). An order card that is an originalDress has the main type originalDress (CR 2.9.3.4, 2.9.4.1), so
 * 13.11.3 does not apply to it: it stays too. Resumes at the game's keep (0x1400d7426) / drop (0x1400d73f1) branch. */
static void x4_order_rule_cb(Regs *r)
{
    uint8_t *rec = (uint8_t *)r->rbx;
    uint8_t *card = rec ? *(uint8_t **)(rec + 0xD0) : NULL;
    int keep = 0;
    r->rcx = (uint64_t)card;
    GUARDED("order originalDress rule (DZ-BT11 E4)", {
        keep = card && x4_armed(card);
        if (!keep && x4_rc_outer(card)) {
            keep = 1;
            if (g_x4_order_logs++ < 40) elog("order card %u stays: it is an originalDress of card %u", FC_ID(card), FC_ID(x4_rc_outer(card)));
        }
    })
    r->rax = (r->rax & ~(uint64_t)0xFF) | (uint64_t)(keep ? 1 : 0);
    r->resume = keep ? g_x4_order_keep : g_x4_order_drop;
}

/* ---- v10.6.31: Trickstar & Suendi #1, XoverDress material list (hook D) ----------------------------------------- */
/* does this table ability row (FightTableAbility object) ask for one "Trickstar" and <Prayer Dragon>? */
static int x4_row_is_trick_prayer(uint8_t *obj)
{
    int i, j, n, t = 0, pd = 0;
    if (!obj || *(uint8_t **)obj != g_x4_table_vtbl || *(int32_t *)(obj + 0x60) != X4_KW_XOVERDRESS) return 0;
    n = *(int32_t *)(obj + 0x37C);
    if (n < 0 || n > 3) return 0;
    for (i = 0; i < n; i++) {
        uint8_t *sel = obj + 0x380 + (size_t)i * 0x78 + 0x40;   /* selector: +4 filters, +8 pairs */
        int nf = *(int32_t *)(sel + 4);
        if (nf < 0 || nf > 3) nf = 3;
        for (j = 0; j < nf; j++) {
            int32_t f = *(int32_t *)(sel + 8 + j * 8), v = *(int32_t *)(sel + 0xC + j * 8);
            if (f == 1 && v == X4_TRICKSTAR_ID) t = 1;
            if (f == 7 && v == X4_RACE_PRAYER) pd = 1;
        }
    }
    return t && pd;
}

/* the [XoverDress] row of this card (its abilities card +0x9c / card_ability_at) asks for "Trickstar" + <Prayer Dragon> */
static int x4_xod_trick_prayer(uint8_t *card)
{
    int i, n;
    if (!card || !x4_ability_at) return 0;
    n = *(int32_t *)(card + 0x9C);
    if (n <= 0 || n > 16) return 0;
    for (i = 0; i < n; i++) {
        uint8_t *obj = (uint8_t *)x4_ability_at(card, i, 0);
        if (obj && *(uint8_t **)obj == g_x4_table_vtbl && *(int32_t *)(obj + 0x60) == X4_KW_XOVERDRESS)
            return x4_row_is_trick_prayer(obj);
    }
    return 0;
}

static int x4_counts_as_two(uint8_t *c)
{
    uint32_t b = 0;
    if (!c || CARD_ZONE(c) < 2 || CARD_ZONE(c) > 6 || (FC_FLAGS(c) & X4_DRESS_FLAG)) return 0;   /* a unit on RC */
    x4_active_status(c, X4_K_DRESS_DROP, &b);
    return (b & X4_DRESS_TWO) != 0;
}

/* keep every card of the pointer list (+0xC count, +0x18 data) once; returns how many entries were dropped, *allowed =
 * every repeat was a legal "counts as two" (Suendi #1) */
static int x4_dedupe_materials(uint8_t *xod_card, uint8_t *list, int *allowed)
{
    int i, j, k, n, dropped = 0, ok = 1, req = -1;
    void **d;
    if (allowed) *allowed = 1;
    if (!list) return 0;
    n = *(int32_t *)(list + 0xC);
    d = *(void ***)(list + 0x18);
    if (!d || n <= 1 || n > 0xB8) return 0;
    for (i = 0; i < n; i++) {
        int times = 1;
        if (!d[i]) continue;
        for (j = i + 1; j < n; j++) if (d[j] == d[i]) times++;
        if (times == 1) continue;
        if (req < 0) req = x4_xod_trick_prayer(xod_card);
        if (!(times == 2 && req == 1 && x4_counts_as_two((uint8_t *)d[i]))) ok = 0;
        if (g_x4_logs++ < 60)
            elog("XoverDress of card %u: card %u chosen %d times -> listed once (%s)", xod_card ? FC_ID(xod_card) : 0,
                 FC_ID(d[i]), times, times == 2 && req == 1 && x4_counts_as_two((uint8_t *)d[i]) ?
                 "counts as one \"Trickstar\" + one <Prayer Dragon>, status 514 bit 4" : "NOT allowed: it counts once");
        for (j = i + 1, k = i + 1; j < n; j++) {      /* drop the later copies, keep the order */
            if (d[j] == d[i]) { dropped++; continue; }
            d[k++] = d[j];
        }
        for (j = k; j < n; j++) d[j] = NULL;
        n = k;
    }
    *(int32_t *)(list + 0xC) = n;
    if (allowed) *allowed = ok;
    return dropped;
}

/* hook D, FightMainPhase state 11 at 0x1400dc8a3 (lea r8,[rsi+0xa70]: the material list goes to the new
 * FightActAbilityXOverDress): rsi = the main phase, +0x1a0 the XoverDress card, +0xa70 the material list */
static void x4_xod_list_cb(Regs *r)
{
    if (!g_x4_xod_ok) return;
    GUARDED("XoverDress material list", {
        uint8_t *mp = (uint8_t *)r->rsi;
        int allowed;
        if (mp) x4_dedupe_materials(*(uint8_t **)(mp + 0x1A0), mp + 0xA70, &allowed);
    })
}

/* ---- v10.6.32: "up to one X and up to one Y" (mode 0x11) as an assignment --------------------------------------- */
/* can cards 0..n-1 (m[i] = bit set of the filters card i matches) get distinct filters? */
static int x4_assign(const uint32_t *m, int n, uint32_t used)
{
    int j;
    if (n <= 0) return 1;
    for (j = 0; j < 3; j++)
        if ((m[0] >> j & 1) && !(used >> j & 1) && x4_assign(m + 1, n - 1, used | 1u << j)) return 1;
    return 0;
}

/* 1 = the chosen cards plus `card` can each take a different filter of the request's per-filter pairs; 0 = no (or the
 * layout is not the one expected: keep the game's answer) */
static int x4_mode11_assignable(void *card, uint8_t *req, uint8_t *sel)
{
    uint8_t rec[0xBA0];
    uint32_t m[4];
    int nf = *(int32_t *)(req + 0x308), n = *(int32_t *)(sel + 0x3C), i, j;
    void **d = *(void ***)(sel + 0x48);
    if (nf <= 0 || nf > 3 || n < 0 || n + 1 > nf || (n > 0 && !d)) return 0;
    for (i = 0; i <= n; i++) {
        void *c = i < n ? d[i] : card;
        if (!c) return 0;
        x4_rec_init(rec, c);
        m[i] = 0;
        for (j = 0; j < nf; j++) {
            uint8_t *pr = req + 0x30C + j * 8;
            if (x4_recpair(rec, *(int16_t *)pr, *(int32_t *)(pr + 4))) m[i] |= 1u << j;
        }
        if (!m[i]) return 0;                       /* a card that matches no pair: the game's rule decides */
    }
    return x4_assign(m, n + 1, 0);
}

/* called from E5's cost_card_choosable_in detour with the game's answer r */
static uint8_t dzbt11_e4_choosable(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel,
                                   uint8_t r)
{
    int again = 0;
    if (r || !g_x4_mode11_ok || !x4_choose_game || !card || !req || !sel) return r;
    GUARDED("mode 0x11 assignment", again = req[0x291] && x4_mode11_assignable(card, req, sel));
    if (again) {
        uint8_t f = req[0x291];
        req[0x291] = 0;                            /* the game's other rules still apply */
        r = x4_choose_game(card, grade, a3, zone, req, sel);
        req[0x291] = f;
        if (g_x4_mode11_logs++ < 40)
            elog("one per filter: card %u can take a free filter (%d chosen) -> %s", FC_ID(card), *(int32_t *)(sel + 0x3C),
                 r ? "choosable" : "still refused by another rule");
    }
    return r;
}

/* ---- soul lock (status 515) ---------------------------------------------------------------------------------- */
#ifdef VG_DIAG_SOUL   /* debug-only: log every check of an Isami Ao in the soul with its callers (2026-11-05) */
static long g_x4d_n;
static void x4d_soul(uint8_t *card)
{
    uint32_t id;
    if (!card || g_x4d_n > 40000) return;
    __try {
        id = FC_ID(card);
        if ((id == 9075 || id == 9406) && CARD_ZONE(card) == X4_POS_SOUL) {
            void *bt[10];
            char s[400];
            int i, n, k = 0;
            uint8_t *g = game();
            n = RtlCaptureStackBackTrace(2, 10, bt, NULL);
            for (i = 0; i < n && k < 360; i++) {
                uintptr_t a = (uintptr_t)bt[i];
                uintptr_t base = (uintptr_t)g_base;
                if (a >= base && a < base + 0x10000000)
                    k += sprintf_s(s + k, sizeof s - k, " %llx", (unsigned long long)(a - base + 0x140000000ull));
                else
                    k += sprintf_s(s + k, sizeof s - k, " dll");
            }
            g_x4d_n++;
            elog("diag515 #%ld card %u turn %d phase %d depth %d seen %d active %d:%s", g_x4d_n, id,
                 g ? TURN_NO(g) : -1, g ? PHASE(g) : -1, g_x4_count_depth, g_x4_lock_seen,
                 x4_active_status(card, X4_K_SOUL_LOCK, NULL), s);
        }
    } __except (EXCEPTION_EXECUTE_HANDLER) { }
}
#endif

static int dzbt11_e4_soul_locked(uint8_t *card)
{
    int r = 0;
#ifdef VG_DIAG_SOUL
    x4d_soul(card);
#endif
    if (!g_x4_lock_seen || g_x4_count_depth > 0 || !card) return 0;
    GUARDED("soul lock (status 515)", r = CARD_ZONE(card) == X4_POS_SOUL && x4_active_status(card, X4_K_SOUL_LOCK, NULL));
    if (r && g_x4_logs++ < 60) elog("status 515: card %u in the soul is not available to this query", FC_ID(card));
    return r;
}

static uint8_t dzbt11_e4_counted_cond(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel,
                                      uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t r;
    g_x4_count_depth++;
    r = cond_orig(ctx, a2, a3, a4, kind, sel, subj, count, cmp);
    g_x4_count_depth--;
    return r;
}

static int dzbt11_e4_counted_number(void *ctx, int value, void *a3, void *a4)
{
    int r;
    g_x4_count_depth++;
    r = resolve_orig(ctx, value, a3, a4);
    g_x4_count_depth--;
    return r;
}

static int32_t x4_perx_hook(void *a, void *b, void *c, void *d, void *e, void *f)
{
    int32_t r;
    g_x4_count_depth++;
    r = x4_perx_orig(a, b, c, d, e, f);
    g_x4_count_depth--;
    r = dzbt12_e5_perx(a, b, c, r);   /* DZ-BT12 E5: action 680, a noted card's CONT [Power] increase +N */
    return r;
}

/* v10.6.54: CONT abilities are applied outside the lock. cont_apply 0x140327460 (FightActAbilityUpdateContAbility,
 * every pass) finds each CONT's targets with table_effect_targets -> query_zone_match; Isami Ao's own CONT targets
 * "this card" in the soul, so the lock hid the card from its own CONT: the status dropped, the next pass found the
 * card again and rebuilt it, and so on (seen in a replay 2026-11-05: active 0 at the Prison's SB1 cost query, the
 * opponent paid it with Isami Ao). Applying a CONT moves no card, so the whole pass runs in the counting scope. */
static uint64_t x4_cont_hook(void *act)
{
    uint64_t r = 0;
    g_x4_count_depth++;
    __try {
        r = x4_cont_orig(act);
    } __finally {
        g_x4_count_depth--;
    }
    return r;
}

/* ---- action 512: AUTO abilities do not activate this turn ------------------------------------------------------ */
static void x4_no_auto_new_fight(int32_t turn)
{
    if (turn < g_x4_no_auto_turn) memset(g_x4_no_auto, 0, sizeof g_x4_no_auto);   /* a later fight starts at turn 1 again */
    g_x4_no_auto_turn = turn;
}

static int x4_no_auto_add(void *card, int32_t turn)
{
    int i, free_i = -1;
    for (i = 0; i < X4_NO_AUTO_MAX; i++) {
        if (g_x4_no_auto[i].card == card && g_x4_no_auto[i].turn == turn) return 1;
        if (free_i < 0 && (!g_x4_no_auto[i].card || g_x4_no_auto[i].turn != turn)) free_i = i;
    }
    if (free_i < 0) return 0;
    g_x4_no_auto[free_i].card = card;
    g_x4_no_auto[free_i].turn = turn;
    return 1;
}

static int dzbt11_e4_effect(int16_t action, uint8_t *targets)
{
    if (action != X4_ACT_NO_AUTO) return 0;
    GUARDED("action 512", {
        uint8_t *g = game();
        int i, n = targets ? *(int32_t *)(targets + 0xC) : 0, added = 0;
        void **d = targets ? *(void ***)(targets + 0x18) : NULL;
        if (g && d && n > 0 && n <= 0x400) {
            x4_no_auto_new_fight(TURN_NO(g));
            for (i = 0; i < n; i++) if (d[i]) added += x4_no_auto_add(d[i], TURN_NO(g));
        }
        if (g_x4_logs++ < 60) elog("action 512: the AUTO abilities of %d card(s) do not activate until end of turn %d",
                                   added, g ? TURN_NO(g) : -1);
    })
    return 1;
}

static int dzbt11_e4_auto_blocked(uint8_t *rec)
{
    int r = 0;
    GUARDED("action 512 (trigger gate)", {
        uint8_t *g = game();
        void *card = rec ? LIVE(rec) : NULL;
        int i;
        if (g && card) {
            x4_no_auto_new_fight(TURN_NO(g));
            for (i = 0; i < X4_NO_AUTO_MAX && !r; i++)
                if (g_x4_no_auto[i].card == card && g_x4_no_auto[i].turn == TURN_NO(g)) r = 1;
        }
    })
    return r;
}

/* ---- condition 1130 ------------------------------------------------------------------------------------------- */
static uint8_t dzbt11_e4_condition(void *ctx, uint16_t kind)
{
    uint8_t r = 0;
    GUARDED("condition 1130-1139", {
        uint8_t *c = ctx ? (uint8_t *)LIVE((uint8_t *)ctx) : NULL;
        if (kind == X4_COND_DRESS) r = c && (FC_FLAGS(c) & X4_DRESS_FLAG) && FC_LINKS_N(c) > 0;
    })
    return r;
}

/* ---- filter 122: has "Boost" ---------------------------------------------------------------------------------- */
static int x4_has_boost(uint8_t *card)
{
    if (!card || !g_x4_boost_ok) return 0;
    if (status_has(card + 0x68, X4_ST_BOOST, NULL, 1)) return 1;
    if (status_has(card + 0x68, X4_ST_LOSE_BOOST, NULL, 1) || status_has(card + 0x68, X4_ST_LOSE_BOOST2, NULL, 1)) return 0;
    return x4_skill(card + 0x18) == 1;
}

static int dzbt11_e4_pair(uint8_t *pair, void *query)
{
    if (!pair || *(int16_t *)pair != X4_FILTER_BOOST) return 0;
    add_criterion(query, X4_FILTER_BOOST, 0, *(int32_t *)(pair + 4), *(int16_t *)(pair + 2), 0);
    return 1;
}

static uint8_t dzbt11_e4_crit(uint8_t *card, int32_t *crit)
{
    uint8_t r = 0;
    GUARDED("filter 122 (query)", r = (uint8_t)(x4_has_boost(card) == (crit[2] ? 1 : 0)));
    return r;
}

/* ---- ride check: only by the ability of a given card ---------------------------------------------------------- */
static const struct { uint32_t card, by; } x4_ride_by[] = {
    {9051, 9054},     /* Beyond Bang Brave!! Bang Brave Big Bravern <- Brother-in-Arms, Superbia (Deathdrives) */
};

static uint8_t dzbt11_e4_ride(void *card, uint8_t r)
{
    size_t i;
    if (!r || !card) return r;
    for (i = 0; i < sizeof x4_ride_by / sizeof x4_ride_by[0]; i++)
        if (FC_ID(card) == x4_ride_by[i].card) {
            void *src = current_source();
            if (!src || FC_ID(src) != x4_ride_by[i].by) return 0;
        }
    return r;
}

/* ---- install -------------------------------------------------------------------------------------------------- */
static void install_dzbt11_e4(void)
{
    /* mov [rbp-0x21],rbx; mov [rbp-0x29],edi; lea rdx,[rbp-0x39]; mov rcx,r15   (then call 0x140116a10) */
    static const uint8_t loop_bytes[] = {0x48, 0x89, 0x5d, 0xdf, 0x89, 0x7d, 0xd7, 0x48, 0x8d, 0x55, 0xc7, 0x49, 0x8b, 0xcf};
    static const uint8_t loop_call[] = {0xe8, 0x00, 0xa1, 0xde, 0xff};                    /* call 0x140116a10 */
    /* mov r9,r14; mov r8,r15; mov r12,[rbp+0x77]; mov rdx,r12; mov rcx,rsi   (then call move_apply_flags) */
    static const uint8_t after_bytes[] = {0x4d, 0x8b, 0xce, 0x4d, 0x8b, 0xc7, 0x4c, 0x8b, 0x65, 0x77, 0x49, 0x8b, 0xd4,
                                          0x48, 0x8b, 0xce};
    static const uint8_t after_call[] = {0xe8, 0xc1, 0xf6, 0xff, 0xff};                   /* call 0x14032c120 */
    /* the dress loop's own uses of r14: movzx ecx,word [r14+2] (0x14032c928), mov r9,r14 (0x14032c971),
     * mov eax,[r14] (0x14032ca20) */
    static const uint8_t use1[] = {0x41, 0x0f, 0xb7, 0x4e, 0x02};
    static const uint8_t use2[] = {0x4d, 0x8b, 0xce, 0x4c, 0x8b, 0xc3};
    static const uint8_t use3[] = {0x41, 0x8b, 0x06, 0x89, 0x02};
    /* ReturnDeck state 1: mov [rbp-0x51],rdi; mov [rbp-0x59],r14d; lea rdx,[rbp-0x69]; mov rcx,rbx (then call 0x140116a10) */
    static const uint8_t deck_bytes[] = {0x48, 0x89, 0x7d, 0xaf, 0x44, 0x89, 0x75, 0xa7, 0x48, 0x8d, 0x55, 0x97, 0x48, 0x8b,
                                         0xcb};
    static const uint8_t deck_call[] = {0xe8, 0xda, 0x37, 0x02, 0x00, 0x41, 0x8b, 0xd4};  /* call 0x140116a10; mov edx,r12d */
    /* per_x_amount: mov [rsp+8],rbx; mov [rsp+0x18],r8; push rbp rsi rdi r12 */
    static const uint8_t perx_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x4c, 0x89, 0x44, 0x24, 0x18, 0x55, 0x56, 0x57, 0x41,
                                         0x54};
    /* skill getter 0x140277490: mov [rsp+8],rbx; push rdi; sub rsp,0x20; mov ebx,[rcx] ... movzx eax,byte [rcx+0x3e] */
    static const uint8_t skill_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x57, 0x48, 0x83, 0xec, 0x20, 0x8b, 0x19};
    static const uint8_t skill_read[] = {0x0f, 0xb6, 0x41, 0x3e};
    /* the game's boost check reads status 13 the same way: lea rcx,[rbx+0x68]; xor r8d,r8d; mov edx,0xd; call status_has */
    static const uint8_t boost13[] = {0x48, 0x8d, 0x4b, 0x68, 0x45, 0x33, 0xc0, 0xba, 0x0d, 0x00, 0x00, 0x00};

    g_x4_dress_ok = memcmp(RVA(0x14032c90b), loop_call, sizeof loop_call) == 0 &&
                    memcmp(RVA(0x14032ca5a), after_call, sizeof after_call) == 0 &&
                    memcmp(RVA(0x14032c928), use1, sizeof use1) == 0 && memcmp(RVA(0x14032c971), use2, sizeof use2) == 0 &&
                    memcmp(RVA(0x14032ca20), use3, sizeof use3) == 0;
    {   /* v10.6.146: movzx edx,word [r14]; mov rcx,rsi; call 0x1400c8770; mov [rbp+0x77],rax (the destination owner's
         * fighter) and the loop's mov rdx,[rbp+0x77] (move_apply_flags' fighter, 0x14032c977) */
        static const uint8_t fighter_set[] = {0x41, 0x0f, 0xb7, 0x16, 0x48, 0x8b, 0xce, 0xe8, 0x12, 0xbf, 0xd9, 0xff, 0x48,
                                              0x89, 0x45, 0x77};
        static const uint8_t fighter_use[] = {0x48, 0x8b, 0x55, 0x77};
        g_x4_fighter_ok = memcmp(RVA(0x14032c852), fighter_set, sizeof fighter_set) == 0 &&
                          memcmp(RVA(0x14032c977), fighter_use, sizeof fighter_use) == 0;
    }
    if (g_x4_dress_ok) {
        g_x4_dress_ok = mid_hook("originalDress loop (DZ-BT11 E4)", RVA(0x14032c8fd), loop_bytes, sizeof loop_bytes,
                                 x4_dress_loop_cb);
        if (g_x4_dress_ok && !mid_hook("originalDress loop end (DZ-BT11 E4)", RVA(0x14032ca4a), after_bytes,
                                       sizeof after_bytes, x4_dress_after_cb)) {
            /* A without B would leave the outer's destination swapped: A is installed, so make it do nothing */
            g_x4_dress_ok = 0;
        }
    }
    if (memcmp(RVA(0x1400f3231), deck_call, sizeof deck_call) == 0 &&
        mid_hook("return deck originalDress (DZ-BT11 E4)", RVA(0x1400f3222), deck_bytes, sizeof deck_bytes, x4_deck_dress_cb)) {
        g_x4_deck_ok = 1;
        g_x4_deck_resume = (uint64_t)RVA(0x1400f3236);
    }
    x4_perx_orig = (X4PerXFn)hook("per-x amounts (DZ-BT11 E4)", RVA(0x1402f6780), perx_bytes, sizeof perx_bytes,
                                  (void *)x4_perx_hook);
    g_x4_perx_ok = x4_perx_orig != NULL;
    {   /* cont_apply: mov [rsp+8],rcx; push rbp rbx rsi rdi r12 r13 r14 r15 (17 bytes; then lea rbp / __chkstk) */
        static const uint8_t cont_bytes[] = {0x48, 0x89, 0x4c, 0x24, 0x08, 0x55, 0x53, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55,
                                             0x41, 0x56, 0x41, 0x57};
        x4_cont_orig = (X4ContApplyFn)hook("CONT apply (DZ-BT11 E4 soul lock)", RVA(0x140327460), cont_bytes,
                                           sizeof cont_bytes, (void *)x4_cont_hook);
        g_x4_cont_ok = x4_cont_orig != NULL;
    }
    x4_skill = (X4SkillFn)RVA(0x140277490);
    g_x4_boost_ok = memcmp(RVA(0x140277490), skill_bytes, sizeof skill_bytes) == 0 &&
                    memcmp(RVA(0x1402774d5), skill_read, sizeof skill_read) == 0 &&
                    memcmp(RVA(0x140117cd0), boost13, sizeof boost13) == 0 &&
                    status_has == (StatusHasFn)RVA(0x140112a30);
    if (!g_x4_dress_ok) elog("DZ-BT11 E4: AppendCard layout differs, status 514 (originalDress to the drop) is off");
    else if (!g_x4_fighter_ok) elog("DZ-BT11 E4: AppendCard fighter layout differs, status 514 leaves moves into the other player's zones (imprison) to the game");
    if (!g_x4_deck_ok) elog("DZ-BT11 E4: ReturnDeck layout differs, status 514 does not see returns to the deck");
    if (!g_x4_perx_ok) elog("DZ-BT11 E4: per_x_amount not hooked, 'for each card in your soul' amounts skip soul-locked cards");
    if (!g_x4_cont_ok) elog("DZ-BT11 E4: cont_apply not hooked, the soul lock (status 515) flickers and can be paid around");
    if (!g_x4_boost_ok) elog("DZ-BT11 E4: boost layout differs, filter 122 (has Boost) matches nothing");
    {   /* v10.6.31 hook D: FightMainPhase state 11, lea r8,[rsi+0xa70]; xor r9d,r9d; movzx edx,r12w; mov rcx,rbx */
        static const uint8_t xod_bytes[] = {0x4c, 0x8d, 0x86, 0x70, 0x0a, 0x00, 0x00, 0x45, 0x33, 0xc9, 0x41, 0x0f, 0xb7,
                                            0xd4, 0x48, 0x8b, 0xcb};
        static const uint8_t xod_call[] = {0xe8, 0x87, 0x99, 0xfe, 0xff,                 /* call 0x1400c6240 (ctor) */
                                           0x90, 0x48, 0x8d, 0x05, 0xef, 0xe6, 0x61, 0x00};   /* nop; lea rax, vtable XOverDress */
        static const uint8_t card_bytes[] = {0x48, 0x8b, 0x96, 0xa0, 0x01, 0x00, 0x00};  /* 0x1400dc892 mov rdx,[rsi+0x1a0] */
        static const uint8_t fill_bytes[] = {0x48, 0x8d, 0x8b, 0x70, 0x0a, 0x00, 0x00};  /* 0x1400dc133 lea rcx,[rbx+0xa70] */
        static const uint8_t at_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x57, 0x48, 0x83,
                                           0xec, 0x20, 0x48, 0x8b, 0x81, 0xa8, 0x00, 0x00, 0x00};   /* card_ability_at: +0xa8 */
        static const uint8_t vt_bytes[] = {0x48, 0x8d, 0x41, 0x48, 0xc3};               /* 0x1400afdf0: row = obj+0x48 */
        x4_ability_at = (X4AbilityAtFn)RVA(0x1401156b0);
        g_x4_table_vtbl = RVA(0x140802630);
        if (memcmp(RVA(0x1400dc8b4), xod_call, sizeof xod_call) == 0 && memcmp(RVA(0x1400dc892), card_bytes, sizeof card_bytes) == 0 &&
            memcmp(RVA(0x1400dc133), fill_bytes, sizeof fill_bytes) == 0 && memcmp(RVA(0x1401156b0), at_bytes, sizeof at_bytes) == 0 &&
            memcmp(RVA(0x1400afdf0), vt_bytes, sizeof vt_bytes) == 0 &&
            *(uint64_t *)(g_x4_table_vtbl + 0x130) == (uint64_t)RVA(0x1400b1090))   /* vtable slot 38 = the target builder */
            g_x4_xod_ok = mid_hook("XoverDress material list (DZ-BT11 E4)", RVA(0x1400dc8a3), xod_bytes, sizeof xod_bytes,
                                   x4_xod_list_cb);
        if (!g_x4_xod_ok) elog("DZ-BT11 E4: FightMainPhase layout differs, XoverDress materials are not de-duplicated (Suendi #1 off)");
    }
    {   /* v10.6.32: the game's "one per filter" rule in cost_card_choosable_in and the pairs it reads */
        static const uint8_t flag_bytes[] = {0x41, 0x38, 0xb7, 0x91, 0x02, 0x00, 0x00};   /* cmp [r15+0x291], sil */
        static const uint8_t cnt_bytes[] = {0x41, 0x8b, 0x97, 0x08, 0x03, 0x00, 0x00};    /* mov edx, [r15+0x308] */
        static const uint8_t seln_bytes[] = {0x41, 0x8b, 0x40, 0x3c};                     /* mov eax, [r8+0x3c] */
        static const uint8_t seld_bytes[] = {0x49, 0x8b, 0x40, 0x48};                     /* mov rax, [r8+0x48] */
        static const uint8_t pairs_bytes[] = {0x4d, 0x8d, 0xb7, 0x0c, 0x03, 0x00, 0x00};  /* lea r14, [r15+0x30c] */
        static const uint8_t pair_bytes[] = {0x41, 0x8b, 0x5e, 0x04, 0x41, 0x0f, 0xb7, 0x3e};   /* value +4, type word */
        static const uint8_t rfp_call[] = {0xe8, 0xa8, 0xb9, 0xf4, 0xff};                 /* call record_filter_pairs */
        static const uint8_t store_bytes[] = {0x48, 0x89, 0x84, 0xce, 0x0c, 0x03, 0x00, 0x00};   /* setup: [rsi+rcx*8+0x30c] */
        x4_recpair = (X4RecPairFn)RVA(0x1400b1e20);
        x4_rec_init = (RecInitFn)RVA(0x140119920);
        x4_choose_game = (X4ChooseFn)e5_choosable_orig;   /* NULL if E5 could not hook 0x140166180: then this stays off */
        g_x4_mode11_ok = x4_choose_game && memcmp(RVA(0x1401663db), flag_bytes, sizeof flag_bytes) == 0 &&
                         memcmp(RVA(0x1401663e8), cnt_bytes, sizeof cnt_bytes) == 0 &&
                         memcmp(RVA(0x140166401), seln_bytes, sizeof seln_bytes) == 0 &&
                         memcmp(RVA(0x14016641c), seld_bytes, sizeof seld_bytes) == 0 &&
                         memcmp(RVA(0x14016643f), pairs_bytes, sizeof pairs_bytes) == 0 &&
                         memcmp(RVA(0x14016644f), pair_bytes, sizeof pair_bytes) == 0 &&
                         memcmp(RVA(0x140166473), rfp_call, sizeof rfp_call) == 0 &&
                         memcmp(RVA(0x14030fc12), store_bytes, sizeof store_bytes) == 0;
        if (!g_x4_mode11_ok) elog("DZ-BT11 E4: 'one per filter' layout differs or E5's choosable hook is missing: mode 0x11 stays the game's");
    }
    {   /* v10.6.69 hooks E / F: order cards (Arms) as originalDress */
        /* AppendCard state 2: mov rbx,[rbp+7]; cmp dword [rbx+0x324],2; jne +0x19; cmp dword [rbx+0x32c],7 */
        static const uint8_t arms_bytes[] = {0x48, 0x8b, 0x5d, 0x07, 0x83, 0xbb, 0x24, 0x03, 0x00, 0x00, 0x02, 0x75, 0x19,
                                             0x83, 0xbb, 0x2c, 0x03, 0x00, 0x00, 0x07};
        /* jne +0x10; cmp word [r14+2],1; je +8; mov rcx,r15; call 0x140115600 (then 0x14032cb03) */
        static const uint8_t arms_rest[] = {0x75, 0x10, 0x66, 0x41, 0x83, 0x7e, 0x02, 0x01, 0x74, 0x08, 0x49, 0x8b, 0xcf,
                                            0xe8, 0xfd, 0x8a, 0xde, 0xff};
        /* rule check state 7: cmp dword [rbx+0x324],2; jne 0x1400d7426 */
        static const uint8_t order_head[] = {0x83, 0xbb, 0x24, 0x03, 0x00, 0x00, 0x02, 0x75, 0x45};
        /* mov rcx,[rbx+0xd0]; call 0x1401180c0; test al,al */
        static const uint8_t order_bytes[] = {0x48, 0x8b, 0x8b, 0xd0, 0x00, 0x00, 0x00, 0xe8, 0xd3, 0x0c, 0x04, 0x00, 0x84,
                                              0xc0};
        /* jne 0x1400d7426; movsxd rcx,[r14+0x14c] */
        static const uint8_t order_rest[] = {0x75, 0x35, 0x49, 0x63, 0x8e, 0x4c, 0x01, 0x00, 0x00};
        x4_flag_set = (X4FlagSetFn)RVA(0x1401198c0);
        x4_unlink_all = (X4UnlinkAllFn)RVA(0x140115600);
        x4_armed = (X4ArmedFn)RVA(0x1401180c0);
        g_x4_arms_resume = (uint64_t)RVA(0x14032cb03);
        g_x4_order_keep = (uint64_t)RVA(0x1400d7426);
        g_x4_order_drop = (uint64_t)RVA(0x1400d73f1);
        if (memcmp(RVA(0x14032caf1), arms_rest, sizeof arms_rest) == 0)
            g_x4_arms_ok = mid_hook("Arms originalDress links (DZ-BT11 E4)", RVA(0x14032cadd), arms_bytes, sizeof arms_bytes,
                                    x4_arms_unlink_cb);
        if (memcmp(RVA(0x1400d73d8), order_head, sizeof order_head) == 0 &&
            memcmp(RVA(0x1400d73ef), order_rest, sizeof order_rest) == 0)
            g_x4_order_ok = mid_hook("order originalDress rule (DZ-BT11 E4)", RVA(0x1400d73e1), order_bytes, sizeof order_bytes,
                                     x4_order_rule_cb);
        if (!g_x4_arms_ok) elog("DZ-BT11 E4: AppendCard Arms unlink differs, Arms cannot stay originalDress (hook E off)");
        if (!g_x4_order_ok) elog("DZ-BT11 E4: rule check 13.11.3 differs, order cards as originalDress go to the drop (hook F off)");
    }
}

/* ---- self test ------------------------------------------------------------------------------------------------ */
static int x4t_status_calls;
static uint8_t x4t_status_has(void *list, int32_t kind, void *card, uint8_t filtered)
{   /* the same walk the game does (active entry of that kind), on the fake lists */
    uint8_t *e = *(uint8_t **)((uint8_t *)list + 0x18);
    int i, n = *(int32_t *)((uint8_t *)list + 0xC);
    (void)card; (void)filtered;
    x4t_status_calls++;
    for (i = 0; i < n; i++, e += STATUS_SIZE) if (e[0x38] && *(int32_t *)(e + 0x1C) == kind) return 1;
    return 0;
}
static int32_t x4t_skill_value;
static int32_t x4t_skill(void *id_field) { (void)id_field; return x4t_skill_value; }
static int x4t_depth_seen;
static uint8_t x4t_cond(void *ctx, void *a2, void *a3, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count,
                        uint16_t cmp)
{ (void)ctx; (void)a2; (void)a3; (void)a4; (void)sel; (void)subj; (void)count; (void)cmp; x4t_depth_seen = g_x4_count_depth; return (uint8_t)(kind == 5); }
static int x4t_resolve(void *ctx, int value, void *a3, void *a4) { (void)ctx; (void)a3; (void)a4; x4t_depth_seen = g_x4_count_depth; return value + 1; }
static int32_t x4t_perx(void *a, void *b, void *c, void *d, void *e, void *f)
{ (void)a; (void)b; (void)c; (void)d; (void)e; (void)f; x4t_depth_seen = g_x4_count_depth; return 7000; }
static uint8_t *x4t_cont_card;
static int x4t_cont_match;
static uint64_t x4t_cont(void *act)       /* a CONT pass that looks for its own soul-locked card */
{ (void)act; x4t_depth_seen = g_x4_count_depth; x4t_cont_match = zonematch_hook(NULL, x4t_cont_card, 9, -1); return 0x515; }
static int x4t_zm_calls;
static uint8_t x4t_zonematch(void *q, uint8_t *card, int32_t zone, int32_t sub) { (void)q; (void)card; (void)zone; (void)sub; x4t_zm_calls++; return 1; }
static int32_t x4t_crit[3]; static int x4t_crit_join;
static void x4t_add_crit(void *q, int32_t kind, int32_t sub, int32_t value, int32_t join, uint8_t flag)
{ (void)q; (void)sub; (void)flag; x4t_crit[0] = kind; x4t_crit[2] = value; x4t_crit_join = join; }
static void x4t_pair_orig(uint8_t *pair, void *query) { (void)pair; (void)query; x4t_crit[0] = -1; }
static uint8_t x4t_crit_orig(void *q, uint8_t *card, int32_t *crit) { (void)q; (void)card; (void)crit; return 2; }
static uint8_t x4t_gate(uint8_t *rec) { (void)rec; return 1; }
static uint8_t x4t_ride(void *card, void *vg, uint8_t by_effect) { (void)card; (void)vg; (void)by_effect; return 1; }
static void *x4t_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1; }
static void *x4t_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }

static uint8_t *x4t_abilities[4];
static int x4t_ability_n;
static void *x4t_ability_at(void *card, int32_t index, uint8_t flag)
{ (void)card; (void)flag; return index >= 0 && index < x4t_ability_n ? x4t_abilities[index] : NULL; }
/* a fake FightTableAbility object: vtable, keyword (+0x60), step-0 selects with their first filter pair */
static void x4t_row(uint8_t *obj, int32_t keyword, int nsel, const int32_t *pairs)
{
    int i;
    memset(obj, 0, 0x600);
    *(uint8_t **)obj = g_x4_table_vtbl;
    *(int32_t *)(obj + 0x60) = keyword;
    *(int32_t *)(obj + 0x37C) = nsel;
    for (i = 0; i < nsel; i++) {
        uint8_t *sel = obj + 0x380 + i * 0x78 + 0x40;
        *(int32_t *)sel = 0x30001;
        *(int32_t *)(sel + 4) = 1;
        *(int32_t *)(sel + 8) = pairs[i * 2];
        *(int32_t *)(sel + 0xC) = pairs[i * 2 + 1];
    }
}

/* v10.6.69 stubs (hooks E / F) */
static int x4t_unlinks, x4t_flag_clears, x4t_armed_value;
static void x4t_flag_set(void *card, uint32_t flags, uint8_t on)
{
    if (on) FC_FLAGS(card) |= flags; else { FC_FLAGS(card) &= ~flags; x4t_flag_clears++; }
}
static void x4t_unlink_all(void *card) { (void)card; x4t_unlinks++; }
static uint8_t x4t_armed(void *card) { (void)card; return (uint8_t)x4t_armed_value; }

/* mode 0x11 stubs: a fake record = {card pointer}; the fake card's +0x18 id decides which filters it matches */
static void *x4t_rec_init(uint8_t *dst, void *live) { memset(dst, 0, 16); *(void **)dst = live; return dst; }
static uint8_t x4t_fighters[2][0x10];       /* v10.6.146: fake fighters of players 0 / 1 */
static void *x4t_fighter_of(void *slot)
{
    ptrdiff_t i = ((uint8_t *)slot - g_test_game) / 0x38 - 0x1C;
    return (i == 0 || i == 1) ? x4t_fighters[i] : NULL;
}
static void *x4t_no_fighter(void *slot) { (void)slot; return NULL; }
static uint8_t x4t_recpair(uint8_t *rec, int16_t type, int32_t value)
{
    uint32_t id = FC_ID(*(void **)rec);
    if (type == 1 && value == X4_TRICKSTAR_ID) return id == 9 || id == 11503;       /* "Trickstar": the real one, Suendi */
    if (type == 7 && value == X4_RACE_PRAYER) return id == 11503 || id == 4618 || id == 3155 || id == 777;   /* <Prayer Dragon> */
    if (type == 7 && value == 72) return id == 9 || id == 11503;
    return 0;
}
static int x4t_game_calls;
static uint8_t x4t_choose(void *card, uint64_t grade, uint64_t a3, uint64_t zone, uint8_t *req, uint8_t *sel)
{   /* the game's rule: refuse a candidate sharing a filter with a chosen card while +0x291 is set */
    uint8_t rc[0x10], rs[0x10];
    int i, j, n = *(int32_t *)(sel + 0x3C), nf = *(int32_t *)(req + 0x308);
    void **d = *(void ***)(sel + 0x48);
    (void)grade; (void)a3; (void)zone;
    x4t_game_calls++;
    for (i = 0; i < n; i++) if (d[i] == card) return 0;
    if (FC_ID(card) == 777) return 0;                                               /* another rule says no */
    if (!req[0x291]) return 1;
    x4t_rec_init(rc, card);
    for (i = 0; i < n; i++) {
        x4t_rec_init(rs, d[i]);
        for (j = 0; j < nf; j++) {
            uint8_t *pr = req + 0x30C + j * 8;
            if (x4t_recpair(rs, *(int16_t *)pr, *(int32_t *)(pr + 4)) && x4t_recpair(rc, *(int16_t *)pr, *(int32_t *)(pr + 4)))
                return 0;
        }
    }
    return 1;
}

static void x4t_status(uint8_t *e, int32_t kind, int32_t amount, uint8_t active)
{
    memset(e, 0, STATUS_SIZE);
    *(int32_t *)(e + 0x1C) = kind;
    *(int32_t *)(e + 0x20) = amount;
    e[0x38] = active;
}
static void x4t_card(uint8_t *c, uint32_t id, uint16_t player, uint16_t zone, uint8_t *statuses, int n)
{
    memset(c, 0, 0x100);
    *(uint32_t *)(c + 0x18) = id;
    *(uint16_t *)(c + 0xC) = player;
    *(uint16_t *)(c + 0x20) = zone;
    *(int32_t *)(c + 0x74) = n;
    *(uint8_t **)(c + 0x80) = statuses;
}

static void self_test_dzbt11_e4(void)
{
    static uint8_t g[0x4000], outer[0x100], dress[0x100], isami[0x100], other[0x100], unit[0x100], st_o[3 * STATUS_SIZE],
        st_i[2 * STATUS_SIZE], st_u[3 * STATUS_SIZE], rec[REC_SIZE], frame[0x200], eff[0x90], targets[0x20];
    static void *tlist[4];
    uint32_t dest;
    Regs r;
    StatusHasFn sh0 = status_has; X4SkillFn sk0 = x4_skill; CondFn c0 = cond_orig; ResolveFn rs0 = resolve_orig;
    X4PerXFn px0 = x4_perx_orig; ZoneMatchFn zm0 = zonematch_orig; AddCritFn ac0 = add_criterion;
    X4ContApplyFn ca0 = x4_cont_orig;
    PairBuildFn pb0 = pairbuild_orig; CritEvalFn ce0 = criteval_orig; RecGateFn gt0 = trig_gate_orig; RideFn rd0 = ride_orig;
    EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    int boost0 = g_x4_boost_ok, seen0 = g_x4_lock_seen;

    /* ---- install: every site matched on the mapped image ---- */
    CHECK(g_x4_dress_ok && RVA(0x14032c8fd)[0] == 0xFF && RVA(0x14032ca4a)[0] == 0xFF,
          "E4/11: AppendCard originalDress loop hooked at 0x14032c8fd and 0x14032ca4a (bytes matched)");
    CHECK(g_x4_fighter_ok, "E4/11 (v10.6.146): AppendCard's loop fighter is [rbp+0x77] (set 0x14032c85e, used 0x14032c977)");
    CHECK(g_x4_deck_ok && RVA(0x1400f3222)[0] == 0xFF && g_x4_deck_resume == (uint64_t)RVA(0x1400f3236),
          "E4/11: ReturnDeck originalDress fetch hooked at 0x1400f3222, resume after its call");
    CHECK(g_x4_perx_ok && RVA(0x1402f6780)[0] == 0xFF, "E4/11: per_x_amount 0x1402f6780 hooked (prologue matched)");
    CHECK(g_x4_cont_ok && RVA(0x140327460)[0] == 0xFF, "E4/11: cont_apply 0x140327460 hooked (prologue matched, v10.6.54)");
    CHECK(g_x4_boost_ok, "E4/11: skill getter 0x140277490 and the boost check's status 13 read match");

    /* ---- actions -> statuses, action 512, unused actions ---- */
    memset(eff, 0, sizeof eff);
    eff_orig = x4t_eff_orig; status_apply = x4t_status_apply;
    *(int16_t *)(eff + 0x68) = 510;
    CHECK(status_of_effect(eff) == X4_K_DRESS_DROP && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 510 -> status 514 (CONT) / the generic status case (AUTO)");
    *(int16_t *)(eff + 0x68) = 511;
    g_x4_lock_seen = 0;
    CHECK(status_of_effect(eff) == X4_K_SOUL_LOCK && g_x4_lock_seen == 1 && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2,
          "action 511 -> status 515, and the soul lock's fast path switches on");
    *(int16_t *)(eff + 0x68) = 513;
    CHECK(status_of_effect(eff) == -1 && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1,
          "action 513 (reserved, unused): no status, the game's dispatcher");
    *(int16_t *)(eff + 0x68) = 519;
    CHECK(status_of_effect(eff) == -1 && eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)1,
          "action 519 (reserved, unused): no status, the game's dispatcher");

    /* action 512 + the AUTO trigger gate */
    g_test_game = g;
    memset(g_x4_no_auto, 0, sizeof g_x4_no_auto); g_x4_no_auto_turn = -1;
    TURN_NO(g) = 5;
    memset(targets, 0, sizeof targets);
    tlist[0] = dress; tlist[1] = other;
    *(int32_t *)(targets + 0xC) = 2; *(void ***)(targets + 0x18) = tlist;
    *(int16_t *)(eff + 0x68) = 512;
    CHECK(status_of_effect(eff) == -1 && eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL) == NULL,
          "action 512: no status, no act (NULL like action 440)");
    trig_gate_orig = x4t_gate;
    memset(rec, 0, sizeof rec);
    LIVE(rec) = dress;
    CHECK(trig_gate_hook(rec) == 0, "action 512: the recorded card's AUTOs do not trigger this turn");
    LIVE(rec) = other;
    CHECK(trig_gate_hook(rec) == 0, "action 512: every target recorded");
    LIVE(rec) = unit;
    CHECK(trig_gate_hook(rec) == 1, "action 512: other cards trigger normally");
    TURN_NO(g) = 6; LIVE(rec) = dress;
    CHECK(trig_gate_hook(rec) == 1, "action 512: until end of turn only (turn 6)");
    TURN_NO(g) = 5;
    CHECK(trig_gate_hook(rec) == 1, "action 512: a lower turn number = a new fight, the table was cleared");
    *(int32_t *)(targets + 0xC) = 1;
    eff_hook(NULL, 0, 0, NULL, NULL, eff, targets, NULL);
    CHECK(trig_gate_hook(rec) == 0, "action 512 again in the new fight's turn 5");
    trig_gate_orig = gt0;
    eff_orig = e0; status_apply = sa0;

    /* ---- status 514: which destinations send the originalDress to the drop ---- */
    x4t_card(outer, 11501, 1, 3, st_o, 1);
    x4t_status(st_o, X4_K_DRESS_DROP, X4_DROP_LEAVE, 1);
    CHECK(x4_dress_to_drop(outer, X4_POS_DECK) && x4_dress_to_drop(outer, 9) && x4_dress_to_drop(outer, X4_POS_SOUL) &&
          x4_dress_to_drop(outer, X4_POS_BIND) && !x4_dress_to_drop(outer, X4_POS_DROP),
          "514 bit 1 (Ars Vairina #3): deck / hand / soul / bind -> drop, drop stays drop");
    CHECK(!x4_dress_to_drop(outer, 4) && !x4_dress_to_drop(outer, 2) && !x4_dress_to_drop(outer, 6),
          "514: a move to another RC keeps the originalDress with the unit");
    CHECK(x4_dress_to_drop(outer, 7) && x4_dress_to_drop(outer, 1), "514 bit 1: put on GC / VC (leaves the RC, not the drop) -> drop");
    x4t_status(st_o, X4_K_DRESS_DROP, X4_DROP_DECK_BIND, 1);
    CHECK(x4_dress_to_drop(outer, X4_POS_DECK) && x4_dress_to_drop(outer, X4_POS_BIND) && !x4_dress_to_drop(outer, 9) &&
          !x4_dress_to_drop(outer, X4_POS_SOUL) && !x4_dress_to_drop(outer, X4_POS_DROP),
          "514 bit 2 (Suendi #3): only deck / bind -> drop");
    st_o[0x38] = 0;
    CHECK(!x4_dress_to_drop(outer, X4_POS_DECK), "514 inactive (CONT not applying): the originalDress follow the unit");
    x4t_status(st_o, 1, 5000, 1);
    CHECK(!x4_dress_to_drop(outer, X4_POS_DECK), "no 514: the originalDress follow the unit");
    x4t_status(st_o, X4_K_DRESS_DROP, X4_DROP_LEAVE, 1);

    /* hooks A / B on a fake AppendCard frame: r15 = the moved unit, r14 = its destination */
    memset(&r, 0, sizeof r);
    dest = 1u | ((uint32_t)9 << 16);                  /* player 1's hand */
    r.r15 = (uint64_t)outer; r.r14 = (uint64_t)&dest;
    x4_dress_loop_cb(&r);
    CHECK(r.r14 == (uint64_t)&g_x4_drop_dest && g_x4_drop_dest == (1u | (11u << 16)) && r.resume == 0,
          "hook A: returned to hand -> the originalDress loop runs with {player 1, drop} as destination");
    x4_dress_after_cb(&r);
    CHECK(r.r14 == (uint64_t)&dest && g_x4_swap_outer == NULL, "hook B: the unit's own destination is back for its move");
    {   /* v10.6.146: a zone of the OTHER player (imprisoned = {opponent, 24}): the loop's fighter is swapped too */
        FighterFn fo0 = fighter_of;
        uint64_t *slot = (uint64_t *)(frame + 0x100 + 0x77);
        fighter_of = x4t_fighter_of;
        memset(frame, 0, sizeof frame);
        r.rbp = (uint64_t)(frame + 0x100);
        *slot = (uint64_t)x4t_fighters[0];            /* the game's choice: the destination owner's fighter */
        dest = 0u | ((uint32_t)24 << 16);
        x4_dress_loop_cb(&r);
        CHECK(r.r14 == (uint64_t)&g_x4_drop_dest && g_x4_drop_dest == (1u | (11u << 16)) &&
              *slot == (uint64_t)x4t_fighters[1] && r.resume == 0,
              "hook A (v10.6.146): imprisoned (player 0's zone 24) -> {player 1, drop}, the loop inserts with player 1's fighter");
        x4_dress_after_cb(&r);
        CHECK(r.r14 == (uint64_t)&dest && *slot == (uint64_t)x4t_fighters[0] && g_x4_fighter_slot == NULL,
              "hook B (v10.6.146): the Prison destination and player 0's fighter are back for the unit's own move");
        dest = 0u | ((uint32_t)10 << 16);             /* the other player's soul */
        x4_dress_loop_cb(&r);
        CHECK(r.r14 == (uint64_t)&g_x4_drop_dest && *slot == (uint64_t)x4t_fighters[1],
              "hook A (v10.6.146): any zone of the other player -> our drop with our fighter");
        x4_dress_after_cb(&r);
        CHECK(r.r14 == (uint64_t)&dest && *slot == (uint64_t)x4t_fighters[0], "hook B: both put back");
        dest = 1u | ((uint32_t)9 << 16);              /* own hand: the fighter is already ours, never touched */
        *slot = 0x5151;
        x4_dress_loop_cb(&r);
        CHECK(r.r14 == (uint64_t)&g_x4_drop_dest && *slot == 0x5151 && g_x4_fighter_slot == NULL,
              "hook A: an own zone keeps the game's fighter");
        x4_dress_after_cb(&r);
        CHECK(r.r14 == (uint64_t)&dest && *slot == 0x5151, "hook B: an own zone, nothing else written");
        *slot = (uint64_t)x4t_fighters[0];
        dest = 0u | ((uint32_t)24 << 16);
        x4t_status(st_o, X4_K_DRESS_DROP, X4_DROP_DECK_BIND, 1);
        x4_dress_loop_cb(&r);
        x4_dress_after_cb(&r);
        CHECK(r.r14 == (uint64_t)&dest && *slot == (uint64_t)x4t_fighters[0],
              "514 bit 2 only (Suendi #3): imprisoned is not the deck / bind zone -> left to the game");
        x4t_status(st_o, X4_K_DRESS_DROP, X4_DROP_LEAVE, 1);
        fighter_of = x4t_no_fighter;
        x4_dress_loop_cb(&r);
        x4_dress_after_cb(&r);
        CHECK(r.r14 == (uint64_t)&dest && *slot == (uint64_t)x4t_fighters[0], "hook A: no fighter for our player -> left to the game");
        fighter_of = x4t_fighter_of;
        r.rbp = 0;
        x4_dress_loop_cb(&r);
        x4_dress_after_cb(&r);
        CHECK(r.r14 == (uint64_t)&dest, "hook A: no frame pointer -> the other player's zone is left to the game");
        fighter_of = fo0;
    }
    dest = 1u | ((uint32_t)11 << 16);
    x4_dress_loop_cb(&r);
    CHECK(r.r14 == (uint64_t)&dest, "hook A: retired to the drop -> nothing changes");
    x4_dress_after_cb(&r);
    CHECK(r.r14 == (uint64_t)&dest, "hook B: nothing to put back");
    r.r15 = (uint64_t)unit; x4t_card(unit, 1, 0, 3, NULL, 0); dest = 9u << 16;
    x4_dress_loop_cb(&r);
    x4_dress_after_cb(&r);
    CHECK(r.r14 == (uint64_t)&dest, "hooks A/B: a unit without 514 is untouched");

    /* hook C on a fake ReturnDeck frame */
    memset(&r, 0, sizeof r); memset(frame, 0, sizeof frame);
    r.rbx = (uint64_t)outer; r.rbp = (uint64_t)(frame + 0x100); r.rdi = 0x1234; r.r14 = 0xB8;
    x4_deck_dress_cb(&r);
    CHECK(r.resume == g_x4_deck_resume && *(uint64_t *)(frame + 0x100 - 0x51) == 0x1234 &&
          *(uint32_t *)(frame + 0x100 - 0x59) == 0xB8 && r.rdx == (uint64_t)(frame + 0x100 - 0x69) && r.rcx == (uint64_t)outer,
          "hook C: returned to the deck -> stolen bytes emulated, the originalDress fetch skipped (they stay linked)");
    memset(&r, 0, sizeof r);
    r.rbx = (uint64_t)unit; r.rbp = (uint64_t)(frame + 0x100);
    x4_deck_dress_cb(&r);
    CHECK(r.resume == 0, "hook C: a unit without 514 -> the game fetches its originalDress");

    /* ---- status 515: the soul lock and the counting scopes ---- */
    x4t_card(isami, 9075, 0, X4_POS_SOUL, st_i, 1);
    x4t_status(st_i, X4_K_SOUL_LOCK, 0, 1);
    x4t_card(other, 9060, 0, X4_POS_SOUL, NULL, 0);
    zonematch_orig = x4t_zonematch; cond_orig = x4t_cond; resolve_orig = x4t_resolve; x4_perx_orig = x4t_perx;
    g_x4_lock_seen = 1; g_x4_count_depth = 0; x4t_zm_calls = 0;
    CHECK(zonematch_hook(NULL, isami, 9, -1) == 0 && x4t_zm_calls == 0, "515: a soul-locked card in the soul does not match a query");
    CHECK(zonematch_hook(NULL, other, 9, -1) == 1, "515: other soul cards match");
    *(uint16_t *)(isami + 0x20) = 11;
    CHECK(zonematch_hook(NULL, isami, 6, -1) == 1, "515: outside the soul the status does nothing");
    *(uint16_t *)(isami + 0x20) = X4_POS_SOUL;
    st_i[0x38] = 0;
    CHECK(zonematch_hook(NULL, isami, 9, -1) == 1, "515 inactive (no Bravern vanguard): it matches");
    st_i[0x38] = 1;
    g_x4_lock_seen = 0;
    CHECK(zonematch_hook(NULL, isami, 9, -1) == 1, "515: off until a 515 status was built (fast path)");
    g_x4_lock_seen = 1;
    CHECK(cond_hook(isami, NULL, NULL, NULL, 5, NULL, NULL, 0, 0) == 1 && x4t_depth_seen == 1 && g_x4_count_depth == 0,
          "515: conditions run in the counting scope (the soul still counts it)");
    CHECK(resolve_hook(isami, 100, NULL, NULL) == 101 && x4t_depth_seen == 1 && g_x4_count_depth == 0,
          "515: dynamic numbers 99-129 run in the counting scope");
    CHECK(resolve_hook(isami, 7, NULL, NULL) == 8 && x4t_depth_seen == 0, "515: plain amounts are not a scope");
    CHECK(x4_perx_hook(NULL, NULL, NULL, NULL, NULL, NULL) == 7000 && x4t_depth_seen == 1 && g_x4_count_depth == 0,
          "515: 'for each' amounts (per_x_amount) run in the counting scope");
    x4_cont_orig = x4t_cont; x4t_cont_card = isami; x4t_cont_match = 0;
    CHECK(x4_cont_hook(NULL) == 0x515 && x4t_depth_seen == 1 && x4t_cont_match == 1 && g_x4_count_depth == 0,
          "515: a CONT pass finds its own soul-locked card (no flicker, v10.6.54)");
    CHECK(zonematch_hook(NULL, isami, 9, -1) == 0, "515: after the CONT pass the card is locked again");
    g_x4_count_depth = 1;
    CHECK(zonematch_hook(NULL, isami, 9, -1) == 1, "515: inside a count the soul-locked card matches");
    g_x4_count_depth = 0;
    zonematch_orig = zm0; cond_orig = c0; resolve_orig = rs0; x4_perx_orig = px0; g_x4_lock_seen = seen0;
    x4_cont_orig = ca0;

    /* ---- condition 1130 ---- */
    memset(rec, 0, sizeof rec);
    x4t_card(dress, 11503, 0, 3, NULL, 0);
    LIVE(rec) = dress;
    CHECK(cond_hook(rec, NULL, NULL, NULL, X4_COND_DRESS, NULL, NULL, 0, 0) == 0, "1130: a unit (no flag 0x4000) is not an originalDress");
    FC_FLAGS(dress) = X4_DRESS_FLAG;
    CHECK(cond_hook(rec, NULL, NULL, NULL, X4_COND_DRESS, NULL, NULL, 0, 0) == 0, "1130: flag without a link -> no");
    FC_LINKS_N(dress) = 1; FC_LINKS(dress) = (uint8_t **)tlist; tlist[0] = outer;
    CHECK(cond_hook(rec, NULL, NULL, NULL, X4_COND_DRESS, NULL, NULL, 0, 0) == 1, "1130: flag 0x4000 + linked outer -> it is an originalDress");
    CHECK(cond_hook(rec, NULL, NULL, NULL, 1131, NULL, NULL, 0, 0) == 0 && cond_hook(rec, NULL, NULL, NULL, 1139, NULL, NULL, 0, 0) == 0,
          "conditions 1131 / 1139 (reserved, unused) -> false");
    LIVE(rec) = NULL;
    CHECK(cond_hook(rec, NULL, NULL, NULL, X4_COND_DRESS, NULL, NULL, 0, 0) == 0, "1130: no live card -> no");

    /* ---- filter 122 ---- */
    {
        uint8_t pair[8];
        int32_t crit[3] = {X4_FILTER_BOOST, 0, 1};
        add_criterion = x4t_add_crit; pairbuild_orig = x4t_pair_orig; criteval_orig = x4t_crit_orig;
        status_has = x4t_status_has; x4_skill = x4t_skill; g_x4_boost_ok = 1;
        memset(pair, 0, sizeof pair);
        *(int16_t *)pair = X4_FILTER_BOOST; *(int16_t *)(pair + 2) = 0; *(int32_t *)(pair + 4) = 1;
        pairbuild_hook(pair, NULL);
        CHECK(x4t_crit[0] == X4_FILTER_BOOST && x4t_crit[2] == 1 && x4t_crit_join == 0, "filter 122: the pair becomes criterion 122 (value, join kept)");
        *(int16_t *)pair = 123;
        pairbuild_hook(pair, NULL);
        CHECK(x4t_crit[0] == -1, "filter 123 (reserved, unused): the game's pair builder");
        x4t_card(unit, 10601, 0, 5, st_u, 0);
        x4t_skill_value = 1;
        CHECK(criteval_hook(NULL, unit, crit) == 1, "filter 122: printed Boost (skill 1) -> has Boost");
        x4t_skill_value = 3;
        CHECK(criteval_hook(NULL, unit, crit) == 0, "filter 122: printed Twin Drive (skill 3), no grant -> no Boost");
        x4t_status(st_u, X4_ST_BOOST, 0, 1); *(int32_t *)(unit + 0x74) = 1;
        CHECK(criteval_hook(NULL, unit, crit) == 1, "filter 122: granted Boost (status 13, Lianorn #1) -> has Boost");
        x4t_skill_value = 1;
        x4t_status(st_u, X4_ST_LOSE_BOOST, 0, 1);
        CHECK(criteval_hook(NULL, unit, crit) == 0, "filter 122: lost Boost (status 0xEA) -> no Boost");
        x4t_status(st_u + STATUS_SIZE, X4_ST_BOOST, 0, 1); *(int32_t *)(unit + 0x74) = 2;
        CHECK(criteval_hook(NULL, unit, crit) == 1, "filter 122: granted again over a loss -> Boost (the game's order)");
        x4t_status(st_u, 0x32, 0, 1); x4t_status(st_u + STATUS_SIZE, 0x21, 0, 1); *(int32_t *)(unit + 0x74) = 2;
        CHECK(criteval_hook(NULL, unit, crit) == 1, "filter 122: 'cannot boost' (0x32 / 0x21) still HAS Boost");
        crit[2] = 0;
        CHECK(criteval_hook(NULL, unit, crit) == 0, "filter 122 value 0: units without Boost");
        crit[0] = 100; crit[2] = 1;
        CHECK(criteval_hook(NULL, unit, crit) != 2, "filter 100 still handled by the engine");
        crit[0] = 124;
        CHECK(criteval_hook(NULL, unit, crit) == 2, "criterion 124 (reserved, unused): the game's evaluator");
        g_x4_boost_ok = 0; crit[0] = X4_FILTER_BOOST; crit[2] = 1;
        CHECK(criteval_hook(NULL, unit, crit) == 0, "filter 122 with the layout check failed: matches nothing");
        add_criterion = ac0; pairbuild_orig = pb0; criteval_orig = ce0; status_has = sh0; x4_skill = sk0; g_x4_boost_ok = boost0;
    }

    /* ---- ride: 9051 only by the ability of 9054 ---- */
    ride_orig = x4t_ride;
    x4t_card(unit, 9051, 0, 9, NULL, 0); x4t_card(other, 9054, 0, 1, NULL, 0); x4t_card(dress, 9052, 0, 1, NULL, 0);
    memset(g, 0, sizeof g);
    LIVE(EFFECT_SRC(g)) = NULL;
    CHECK(ride_hook(unit, NULL, 0) == 0, "EX01 9051: no ride by the rules (ride phase / from hand)");
    LIVE(EFFECT_SRC(g)) = dress;
    CHECK(ride_hook(unit, NULL, 1) == 0, "EX01 9051: no ride by another card's ability (World Savior, Bravern)");
    LIVE(EFFECT_SRC(g)) = other;
    CHECK(ride_hook(unit, NULL, 1) == 1, "EX01 9051: rides while Brother-in-Arms, Superbia's (9054) ability resolves");
    *(uint32_t *)(unit + 0x18) = 0x80000000u | 9051;
    CHECK(ride_hook(unit, NULL, 1) == 1, "EX01 9051: id flag bit 31 ignored");
    LIVE(EFFECT_SRC(g)) = NULL;
    CHECK(ride_hook(dress, NULL, 0) == 1, "other cards ride normally");
    x4t_card(unit, 8810, 0, 9, NULL, 0);
    CHECK(ride_hook(unit, NULL, 0) == 0, "Minerva's own-ride rule unchanged");
    ride_orig = rd0;
    g_test_game = NULL;
    memset(g_x4_no_auto, 0, sizeof g_x4_no_auto); g_x4_no_auto_turn = -1;

    /* ---- v10.6.31: Trickstar & Suendi #1, the XoverDress material list (hook D) ---- */
    {
        static uint8_t xod[0x100], sue[0x100], tri[0x100], pd[0x100], st_s[2 * STATUS_SIZE], row[0x600], row2[0x600],
            other_row[0x600], mp[0xB00], lst[0x20];
        static void *data[8];
        static const int32_t tp[] = {1, X4_TRICKSTAR_ID, 7, X4_RACE_PRAYER};
        static const int32_t tt[] = {1, X4_TRICKSTAR_ID, 7, 72};          /* "Trickstar" + <Talisman> (no such card) */
        X4AbilityAtFn at0 = x4_ability_at;
        int allowed, dropped;
        Regs rr;
        CHECK(g_x4_xod_ok && RVA(0x1400dc8a3)[0] == 0xFF && x4_ability_at == (X4AbilityAtFn)RVA(0x1401156b0),
              "E4/11 v10.6.31: FightMainPhase state 11 material list hooked at 0x1400dc8a3 (bytes, ctor call, card_ability_at matched)");
        x4_ability_at = x4t_ability_at;
        x4t_card(xod, 11501, 0, 9, NULL, 0); *(int32_t *)(xod + 0x9C) = 2;
        x4t_row(other_row, 0, 0, NULL); x4t_row(row, X4_KW_XOVERDRESS, 2, tp);
        x4t_abilities[0] = other_row; x4t_abilities[1] = row; x4t_ability_n = 2;
        x4t_card(sue, 11503, 0, 3, st_s, 1); x4t_status(st_s, X4_K_DRESS_DROP, X4_DROP_DECK_BIND | X4_DRESS_TWO, 1);
        x4t_card(tri, 9, 0, 4, NULL, 0); x4t_card(pd, 4618, 0, 5, NULL, 0);
        CHECK(x4_xod_trick_prayer(xod) == 1, "Suendi #1: the [XoverDress] row (keyword 12) asks for 'Trickstar' + <Prayer Dragon>");
        memset(lst, 0, sizeof lst); *(void ***)(lst + 0x18) = data;
#define X4T_LIST(n_, a_, b_, c_, d_) do { data[0] = (a_); data[1] = (b_); data[2] = (c_); data[3] = (d_); data[4] = NULL; \
        *(int32_t *)(lst + 0xC) = (n_); } while (0)
        X4T_LIST(2, sue, sue, NULL, NULL);
        dropped = x4_dedupe_materials(xod, lst, &allowed);
        CHECK(dropped == 1 && allowed && *(int32_t *)(lst + 0xC) == 1 && data[0] == sue && data[1] == NULL,
              "Suendi #1: chosen as the 'Trickstar' and as the <Prayer Dragon> -> listed (linked) once, allowed");
        X4T_LIST(4, sue, pd, sue, tri);
        dropped = x4_dedupe_materials(xod, lst, &allowed);
        CHECK(dropped == 1 && allowed && *(int32_t *)(lst + 0xC) == 3 && data[0] == sue && data[1] == pd && data[2] == tri &&
              data[3] == NULL, "Suendi #1: Suendi + other <Prayer Dragon> (Ars Vairina 'one or more') -> Suendi once, order kept");
        X4T_LIST(2, tri, pd, NULL, NULL);
        dropped = x4_dedupe_materials(xod, lst, &allowed);
        CHECK(dropped == 0 && allowed && *(int32_t *)(lst + 0xC) == 2 && data[0] == tri && data[1] == pd,
              "materials without a repeat: unchanged (other cards and XoverDress as before)");
        st_s[0x38] = 0;
        X4T_LIST(2, sue, sue, NULL, NULL);
        dropped = x4_dedupe_materials(xod, lst, &allowed);
        CHECK(dropped == 1 && !allowed && *(int32_t *)(lst + 0xC) == 1, "Suendi #1 row not applying (status 514 inactive): NOT allowed, still listed once");
        st_s[0x38] = 1; x4t_status(st_s, X4_K_DRESS_DROP, X4_DROP_DECK_BIND, 1);
        X4T_LIST(2, sue, sue, NULL, NULL);
        x4_dedupe_materials(xod, lst, &allowed);
        CHECK(!allowed && *(int32_t *)(lst + 0xC) == 1, "514 without bit 4 (only #3's bit 2): not counted as two, listed once");
        x4t_status(st_s, X4_K_DRESS_DROP, X4_DROP_DECK_BIND | X4_DRESS_TWO, 1);
        X4T_LIST(3, sue, sue, sue, NULL);
        dropped = x4_dedupe_materials(xod, lst, &allowed);
        CHECK(dropped == 2 && !allowed && *(int32_t *)(lst + 0xC) == 1, "Suendi three times: NOT allowed (a total of two), listed once");
        X4T_LIST(2, tri, tri, NULL, NULL);
        x4_dedupe_materials(xod, lst, &allowed);
        CHECK(!allowed && *(int32_t *)(lst + 0xC) == 1, "another card (no 514 bit 4) twice: NOT allowed, listed once");
        *(uint16_t *)(sue + 0x20) = 9;
        X4T_LIST(2, sue, sue, NULL, NULL);
        x4_dedupe_materials(xod, lst, &allowed);
        CHECK(!allowed && *(int32_t *)(lst + 0xC) == 1, "Suendi not on RC: not counted as two");
        *(uint16_t *)(sue + 0x20) = 3;
        x4t_row(row2, X4_KW_XOVERDRESS, 2, tt); x4t_abilities[1] = row2;
        CHECK(x4_xod_trick_prayer(xod) == 0, "a 'Trickstar' + <Talisman> row is not a 'Trickstar' + <Prayer Dragon> requirement");
        X4T_LIST(2, sue, sue, NULL, NULL);
        x4_dedupe_materials(xod, lst, &allowed);
        CHECK(!allowed && *(int32_t *)(lst + 0xC) == 1, "Suendi twice for another requirement: NOT allowed, listed once");
        x4t_ability_n = 1;
        CHECK(x4_xod_trick_prayer(xod) == 0, "no [XoverDress] table row found: not a 'Trickstar' + <Prayer Dragon> requirement");
        x4t_abilities[1] = row; x4t_ability_n = 2;
        /* through the hook callback on a fake FightMainPhase (+0x1a0 card, +0xa70 list) */
        memset(mp, 0, sizeof mp);
        *(uint8_t **)(mp + 0x1A0) = xod;
        *(void ***)(mp + 0xA70 + 0x18) = data;
        data[0] = pd; data[1] = sue; data[2] = sue; *(int32_t *)(mp + 0xA70 + 0xC) = 3;
        memset(&rr, 0, sizeof rr); rr.rsi = (uint64_t)mp;
        x4_xod_list_cb(&rr);
        CHECK(*(int32_t *)(mp + 0xA70 + 0xC) == 2 && data[0] == pd && data[1] == sue && data[2] == NULL && rr.resume == 0,
              "hook D: the main phase's material list de-duplicated in place, the game's code then runs as usual");
        rr.rsi = 0;
        x4_xod_list_cb(&rr);
        CHECK(rr.resume == 0, "hook D: no main phase -> nothing");
#undef X4T_LIST
        x4_ability_at = at0;
    }

    /* ---- v10.6.32: "up to one 'Trickstar' and up to one <Prayer Dragon>" (mode 0x11) as an assignment ---- */
    {
        static uint8_t req[0x400], sel[0x60], sue[0x100], sue2[0x100], tri[0x100], pd[0x100], pd2[0x100], no[0x100], bad[0x100];
        static void *chosen[4];
        X4ChooseFn cg0 = x4_choose_game; X4RecPairFn rp0 = x4_recpair; RecInitFn ri0 = x4_rec_init;
        int ok0 = g_x4_mode11_ok;
        CHECK(g_x4_mode11_ok && x4_choose_game == (X4ChooseFn)e5_choosable_orig && x4_recpair == (X4RecPairFn)RVA(0x1400b1e20),
              "E4/11 v10.6.32: the game's one-per-filter rule (0x1401663db, pairs +0x308/+0x30c, selection +0x3c/+0x48) matched, E5's choosable trampoline used");
        x4_choose_game = x4t_choose; x4_recpair = x4t_recpair; x4_rec_init = (RecInitFn)x4t_rec_init; g_x4_mode11_ok = 1;
        x4t_card(sue, 11503, 0, 11, NULL, 0); x4t_card(sue2, 11503, 0, 11, NULL, 0); x4t_card(tri, 9, 0, 11, NULL, 0);
        x4t_card(pd, 4618, 0, 11, NULL, 0); x4t_card(pd2, 3155, 0, 11, NULL, 0); x4t_card(no, 1234, 0, 11, NULL, 0);
        x4t_card(bad, 777, 0, 11, NULL, 0);
        memset(req, 0, sizeof req); memset(sel, 0, sizeof sel);
        req[0x291] = 1; *(int32_t *)(req + 0x308) = 2;                          /* Jheva: 1 = 9 (join 2), 7 = 90 */
        *(int16_t *)(req + 0x30C) = 1; *(int16_t *)(req + 0x30E) = 2; *(int32_t *)(req + 0x310) = X4_TRICKSTAR_ID;
        *(int16_t *)(req + 0x314) = 7; *(int32_t *)(req + 0x318) = X4_RACE_PRAYER;
        *(void ***)(sel + 0x48) = chosen;
#define X4T_CHOOSE(card_) dzbt11_e4_choosable((card_), 0, 0, 0, req, sel, x4t_choose((card_), 0, 0, 0, req, sel))
        *(int32_t *)(sel + 0x3C) = 0;
        CHECK(X4T_CHOOSE(sue) == 1, "mode 0x11: nothing chosen -> Suendi choosable (as the game)");
        chosen[0] = sue; *(int32_t *)(sel + 0x3C) = 1;
        CHECK(x4t_choose(pd, 0, 0, 0, req, sel) == 0 && X4T_CHOOSE(pd) == 1,
              "mode 0x11: Suendi chosen -> another <Prayer Dragon> choosable (Suendi takes the 'Trickstar' filter; the game refused)");
        CHECK(X4T_CHOOSE(tri) == 1, "mode 0x11: Suendi chosen -> the real 'Trickstar' choosable (Suendi takes <Prayer Dragon>)");
        chosen[0] = pd;
        CHECK(x4t_choose(sue, 0, 0, 0, req, sel) == 0 && X4T_CHOOSE(sue) == 1,
              "mode 0x11: a <Prayer Dragon> chosen -> Suendi choosable as the 'Trickstar'");
        CHECK(X4T_CHOOSE(pd2) == 0, "mode 0x11: a <Prayer Dragon> chosen -> a second plain <Prayer Dragon> refused (as the game)");
        chosen[0] = tri;
        CHECK(X4T_CHOOSE(pd) == 1 && X4T_CHOOSE(tri) == 0, "mode 0x11: 'Trickstar' chosen -> <Prayer Dragon> yes, the same card again no");
        chosen[0] = sue; chosen[1] = pd; *(int32_t *)(sel + 0x3C) = 2;
        CHECK(X4T_CHOOSE(tri) == 0 && X4T_CHOOSE(sue2) == 0, "mode 0x11: two chosen for two filters -> nothing more");
        chosen[0] = sue; *(int32_t *)(sel + 0x3C) = 1;
        CHECK(X4T_CHOOSE(sue2) == 1, "mode 0x11: two copies of Suendi -> one 'Trickstar', one <Prayer Dragon>");
        CHECK(X4T_CHOOSE(no) == x4t_choose(no, 0, 0, 0, req, sel), "mode 0x11: a card that matches no filter -> the game's answer");
        x4t_card(bad, 777, 0, 11, NULL, 0); *(int32_t *)(bad + 0x18) = 777;
        x4t_game_calls = 0;
        CHECK(X4T_CHOOSE(bad) == 0 && x4t_game_calls == 2, "mode 0x11: another rule of the game still refuses (asked again with +0x291 cleared)");
        CHECK(req[0x291] == 1, "mode 0x11: +0x291 restored after asking again");
        req[0x291] = 0;
        x4t_game_calls = 0;
        CHECK(dzbt11_e4_choosable(pd2, 0, 0, 0, req, sel, 0) == 0 && x4t_game_calls == 0,
              "not a 'one per filter' request: a refusal is left alone (the game not asked again)");
        req[0x291] = 1;
        CHECK(dzbt11_e4_choosable(pd2, 0, 0, 0, req, sel, 1) == 1, "a 'yes' of the game is never changed");
        g_x4_mode11_ok = 0;
        CHECK(dzbt11_e4_choosable(pd, 0, 0, 0, req, sel, 0) == 0, "layout check failed: the game's answer");
        g_x4_mode11_ok = 1;
        /* XoverDress selects are separate requests (mode 1): untouched */
        req[0x291] = 0; chosen[0] = sue; *(int32_t *)(sel + 0x3C) = 1;
        CHECK(dzbt11_e4_choosable(sue, 0, 0, 0, req, sel, 0) == 0, "other select modes: unchanged");
#undef X4T_CHOOSE
        x4_choose_game = cg0; x4_recpair = rp0; x4_rec_init = ri0; g_x4_mode11_ok = ok0;
    }
    {   /* ---- v10.6.69 hooks E / F: order cards (Arms) as originalDress ---- */
        static uint8_t ars[0x100], arm[0x100], arm2[0x100], vg[0x100], frm[0x40], arec[REC_SIZE];
        static uint8_t *ars_l[4], *arm_l[4], *vg_l[4];
        X4FlagSetFn fs0 = x4_flag_set; X4UnlinkAllFn ua0 = x4_unlink_all; X4ArmedFn ar0 = x4_armed;
        uint64_t er0 = g_x4_arms_resume, ok0 = g_x4_order_keep, dr0 = g_x4_order_drop;
        uint32_t adest;
        CHECK(g_x4_arms_ok && RVA(0x14032cadd)[0] == 0xFF && g_x4_arms_resume == (uint64_t)RVA(0x14032cb03),
              "E4/11: AppendCard Arms unlink hooked at 0x14032cadd (bytes matched), resume 0x14032cb03 (v10.6.69)");
        CHECK(g_x4_order_ok && RVA(0x1400d73e1)[0] == 0xFF && g_x4_order_keep == (uint64_t)RVA(0x1400d7426) &&
              g_x4_order_drop == (uint64_t)RVA(0x1400d73f1),
              "E4/11: rule check 13.11.3 hooked at 0x1400d73e1 (bytes matched), keep 0x1400d7426 / drop 0x1400d73f1 (v10.6.69)");
        x4_flag_set = x4t_flag_set; x4_unlink_all = x4t_unlink_all; x4_armed = x4t_armed;
        g_x4_arms_resume = 0xE0; g_x4_order_keep = 0xF0; g_x4_order_drop = 0xF1;
        /* Ars Vairina on RC 3 with Bavsargra's Arms 8247 as its originalDress (linked both ways) */
        x4t_card(ars, 11501, 0, 3, NULL, 0);
        x4t_card(arm, 8247, 0, 3, NULL, 0);
        FC_FLAGS(arm) = X4_DRESS_FLAG;
        ars_l[0] = arm; FC_LINKS_N(ars) = 1; FC_LINKS(ars) = ars_l;
        arm_l[0] = ars; FC_LINKS_N(arm) = 1; FC_LINKS(arm) = arm_l;
        CHECK(x4_rc_outer(arm) == ars, "x4_rc_outer: Arms flagged 0x4000, linked both ways to Ars Vairina in its RC -> Ars");
        CHECK(x4_rc_outer(ars) == NULL, "x4_rc_outer: the outerDress itself is no originalDress");
        FC_LINKS_N(ars) = 0;
        CHECK(x4_rc_outer(arm) == NULL, "x4_rc_outer: a one-way link is no originalDress");
        FC_LINKS_N(ars) = 1; CARD_ZONE(ars) = 4;
        CHECK(x4_rc_outer(arm) == NULL, "x4_rc_outer: the outer in another circle -> no");
        CARD_ZONE(ars) = 3; FC_FLAGS(arm) = 0;
        CHECK(x4_rc_outer(arm) == NULL, "x4_rc_outer: no flag 0x4000 -> no");
        FC_FLAGS(arm) = X4_DRESS_FLAG; CARD_ZONE(arm) = 1; CARD_ZONE(ars) = 1;
        CHECK(x4_rc_outer(arm) == NULL, "x4_rc_outer: on the VC -> no (originalDress are on RC only)");
        CARD_ZONE(arm) = 3; CARD_ZONE(ars) = 3;

        /* hook E on a fake AppendCard frame: [rbp+7] = record, r15 = moved card, r14 = destination */
        memset(arec, 0, sizeof arec);
        *(int32_t *)(arec + 0x324) = 2; *(int32_t *)(arec + 0x32C) = 7;
        *(uint8_t **)(frm + 7) = arec;
        memset(&r, 0, sizeof r);
        r.rbp = (uint64_t)frm; r.r15 = (uint64_t)arm; r.r14 = (uint64_t)&adest;
        adest = 0u | ((uint32_t)3 << 16);
        x4t_unlinks = 0; x4t_flag_clears = 0;
        x4_arms_unlink_cb(&r);
        CHECK(r.rbx == (uint64_t)arec && r.resume == 0xE0 && x4t_unlinks == 0 && FC_FLAGS(arm) == X4_DRESS_FLAG,
              "hook E: Arms put as originalDress on Ars Vairina's RC keeps its link and flag (rbx = record, resume after the unlink)");
        adest = 0u | ((uint32_t)X4_POS_DROP << 16); CARD_ZONE(arm) = X4_POS_DROP;
        r.resume = 0; x4_arms_unlink_cb(&r);
        CHECK(r.resume == 0xE0 && x4t_unlinks == 1 && x4t_flag_clears == 1 && !(FC_FLAGS(arm) & X4_DRESS_FLAG),
              "hook E: an Arms card moved to the drop is unlinked and loses flag 0x4000 (no stale originalDress flag)");
        FC_FLAGS(arm) = X4_DRESS_FLAG; FC_LINKS_N(arm) = 0; CARD_ZONE(arm) = 3;
        adest = 0u | ((uint32_t)3 << 16); x4t_unlinks = 0; x4t_flag_clears = 0;
        x4_arms_unlink_cb(&r);
        CHECK(x4t_unlinks == 1 && x4t_flag_clears == 1, "hook E: an Arms card on RC without an outerDress is unlinked as before, flag cleared");
        FC_FLAGS(arm) = X4_DRESS_FLAG; FC_LINKS_N(arm) = 1;
        adest = 0u | ((uint32_t)1 << 16); x4t_unlinks = 0; x4t_flag_clears = 0;
        x4_arms_unlink_cb(&r);
        CHECK(x4t_unlinks == 0 && x4t_flag_clears == 0, "hook E: armed to the VC (ePosition 1): no unlink, as the game");
        adest = 0u | ((uint32_t)X4_POS_DROP << 16);
        *(int32_t *)(arec + 0x32C) = 1;
        x4_arms_unlink_cb(&r);
        CHECK(x4t_unlinks == 0 && x4t_flag_clears == 0, "hook E: a normal order card: not the Arms rule, untouched");
        *(int32_t *)(arec + 0x324) = 1; *(int32_t *)(arec + 0x32C) = 7;
        x4_arms_unlink_cb(&r);
        CHECK(x4t_unlinks == 0 && r.resume == 0xE0, "hook E: a unit: untouched");
        *(int32_t *)(arec + 0x324) = 2;
        g_x4_arms_logs = 40;

        /* hook F on a fake rule-check frame: rbx = record of an order card in a circle */
        CARD_ZONE(arm) = 3;
        memset(arec, 0, sizeof arec); LIVE(arec) = arm;
        memset(&r, 0, sizeof r); r.rbx = (uint64_t)arec; r.rax = 0x1234;
        x4t_armed_value = 0;
        x4_order_rule_cb(&r);
        CHECK(r.resume == 0xF0 && r.rcx == (uint64_t)arm && (r.rax & 0xFF) == 1,
              "hook F: an order card that is Ars Vairina's originalDress stays (13.11.3 does not apply)");
        x4t_card(arm2, 8222, 0, 3, NULL, 0);
        LIVE(arec) = arm2; r.resume = 0;
        x4_order_rule_cb(&r);
        CHECK(r.resume == 0xF1 && (r.rax & 0xFF) == 0, "hook F: a loose order card on a circle goes to the drop (as the game)");
        x4t_card(vg, 8200, 0, 1, NULL, 0);
        vg_l[0] = arm2; FC_LINKS_N(vg) = 1; FC_LINKS(vg) = vg_l;
        x4t_armed_value = 1; r.resume = 0;
        x4_order_rule_cb(&r);
        CHECK(r.resume == 0xF0, "hook F: an Arms card armed to the vanguard stays (the game's own test)");
        x4t_armed_value = 0;
        LIVE(arec) = NULL; r.resume = 0;
        x4_order_rule_cb(&r);
        CHECK(r.resume == 0xF1, "hook F: no live card -> the drop branch");
        g_x4_order_logs = 40;
        x4_flag_set = fs0; x4_unlink_all = ua0; x4_armed = ar0;
        g_x4_arms_resume = er0; g_x4_order_keep = ok0; g_x4_order_drop = dr0;
    }
}
