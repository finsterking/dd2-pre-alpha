/* ---- DZ-LBT02 worker E1 (for v10.6.67): "this battle phase" history records ---------------------------------------
 * #included by vgdd2_engine.c after bt12_e1.c. Numbers reserved for this worker: events 600-609, conditions 1160-1169,
 * actions 540-549, statuses 520-525, dynamic 170-174, history types 270-274, filter types 150-154, select places
 * 50-51, cost places 70-71. USED: history types 270 and 271 only. Every other number keeps the game's default: nothing
 * fires events 600-609 (they never match), conditions 1160-1169 take the game's default branch (false, self-tested),
 * the actions / statuses / dynamic numbers / filters / places of the range are not touched (the game's code treats
 * them as unknown), history types 272-274 are never written.
 * Cards: DZ-LBT02/002 Costume Idol, Alk #1 / #2 ("if this unit was (not) placed this battle phase": 270, read by the
 * DZ-BT11 E1 conditions 1103 / 1102), 015 Breath Melting to White, Reirin #1 ("if ... your unit did not [Stand] this
 * battle phase": 271, read by condition 1001).
 *
 * Why: history records carry no phase or time, and the game keeps no "battle phase" record for a vanguard placement
 * or a stand (it has type 54 BattlePhaseEntryRearguard / 86 BattlePhaseCallFromSoul for rear-guards only; type 13
 * SelfUnitStand, read by the game's kind 138, covers the whole turn). The phase [game+0x33e0] is 5 from the end of
 * the main phase (FightMainPhase slot 36 0x1400dba00 writes 5) until the battle phase ends (FightBattlePhase slot 36
 * 0x1400cd090 writes 6), close steps included, so a record written while it is 5 belongs to this turn's battle phase
 * (the turn lists only hold this turn's records).
 *
 * NO HOOK. One dispatch line in the history append hook (hist_append_hook in vgdd2_engine.c, next to synth_history),
 * same mechanism as the synthetic types 200-204: reappend() = the same record with another type into the same turn
 * list (hist+0x10 / +0x38), kept HIST_HEADROOM short of full like every engine record:
 *   270  "this card was placed on VC during a battle phase": a type 39 EntryVanguard record appended to a turn list
 *        while the phase is 5. Its writers are the two acts that place a card on VC (the only callers of
 *        vanguard_placed_events 0x140315b80): the ride act FightActRide (vf38 0x14033be60 -> 0x14033acc0: type 41
 *        RidePhaseEntryVanguard first if the phase is 3, then 0x1400f4f30(act, card_owner, 0x27, new vanguard
 *        [act+0xd40], act flags) at 0x14033ade3; every ride: ride phase, ride deck, by an ability incl. "ride it as
 *        [Stand]" action 132) and the stride act FightActStride (vf38 0x1400f5550, 0x1400f5a42). 0x1400f4f30 ->
 *        0x1400c52e0 -> 0x1400c8480 -> 0x14014f380: ONE affected card = the new vanguard (card_ref_init), source =
 *        the resolving ability's card, the act's flags, appended to the card owner's turn list only.
 *        Read with condition 1102 (DZ-BT11 E1: THIS card's latest record of type `subject`, found by the live card)
 *        subject 270, subject_value 0 = "this unit was placed this battle phase"; 1103 = "was not" (true without one).
 *   271  "your unit was stood during a battle phase": a type 13 SelfUnitStand record appended to a turn list while the
 *        phase is 5. Writer: FightActStand (vtable 0x1406e1368; stand_act_update 0x14033e630 jumps to 0x14033db90 for
 *        the per-card events) writes for each stood record 12 / 13 / 47 (/ 82) with 0x1400c52e0(act, record owner,
 *        type, source, the record, ability, act flags): 13 at 0x14033e03b. A unit placed or ridden "as [Stand]" is not
 *        stood (CR 7.2.1: to stand changes a card's orientation; a placement only gives the new card its state, 4.3.2.3):
 *        the move / ride acts set that state themselves (move_apply_flags 0x14032c120), no FightActStand, no type 13.
 *        Read with condition 1001 (engine "this turn" history, negated) subject 271, subject_value 0, count 0 = "your
 *        unit did not [Stand] this battle phase" (1000 = it did).
 *   Only a record whose (first) affected card belongs to the list's player is copied (both writers write the owner's
 *   list; the test keeps "your" right should that ever differ).
 * The game code the records rely on is memcmp-checked at install (g_le1_ok): both type-39 writes, their writer chain,
 * the type-13 write in the stand act and its only path, the turn-list layout and the two phase setters. On a mismatch
 * nothing is written (Alk #2 then never applies and #1 always does; Reirin always may stand) and one line is logged.
 * No per-fight notes (the records live in the game's own turn lists, cleared by the game). */

#define LE1_HIST_VC_BATTLE      270     /* this card was placed on VC during a battle phase (copy of type 39) */
#define LE1_HIST_STAND_BATTLE   271     /* your unit was stood during a battle phase (copy of type 13) */
#define LE1_HIST_LAST           274     /* 272-274 reserved, never written */
#define LE1_T_SELF_UNIT_STAND   13      /* eFightTurnDataKind_SelfUnitStand */
#define LE1_T_ENTRY_VANGUARD    39      /* eFightTurnDataKind_EntryVanguard */
#define LE1_PHASE_BATTLE        5
#define LE1_HREC_SIZE           0xBD8

static int g_le1_ok, g_le1_logs;

/* From hist_append_hook, after the game appended `rec` to `list` (g_hist_synth > 0 there). */
static void lbt02_e1_history(uint8_t *list, uint8_t *rec)
{
    uint8_t *g = game(), *h, *c;
    uint16_t t, nt, player;
    if (!g_le1_ok || !g || !list || !rec) return;
    h = g + 0x6B0;
    if (list == h + 0x10) player = 0;                       /* the turn lists (0x14014f380: hist + 0x10 + 0x28 * p) */
    else if (list == h + 0x38) player = 1;
    else return;
    if (PHASE(g) != LE1_PHASE_BATTLE) return;
    t = HREC_TYPE(rec);
    if (t == LE1_T_ENTRY_VANGUARD) nt = LE1_HIST_VC_BATTLE;
    else if (t == LE1_T_SELF_UNIT_STAND) nt = LE1_HIST_STAND_BATTLE;
    else return;                                            /* 270 / 271 themselves never come here (reappend) */
    if (HREC_COUNT(rec) < 1 || !(c = HREC_CARDS(rec)) || OWNER(c) != player || !LIVE(c)) return;
    if (hist_no_room(list, rec)) return;                    /* held back HIST_HEADROOM short of full (logged there) */
    reappend(list, rec, nt);
    if (g_le1_logs++ < 40)
        elog("DZ-LBT02 E1: history %u (type %u in the battle phase): card %u of player %u", nt, t, FC_ID(LIVE(c)), player);
}

/* ---- install ---------------------------------------------------------------------------------------------- */
static int le1_rel_to(uintptr_t site, uint8_t op, uintptr_t target)   /* call (E8) / jmp (E9) rel32 at site -> target */
{
    uint8_t *p = RVA(site);
    return p[0] == op && p + 5 + *(int32_t *)(p + 1) == RVA(target);
}

static void install_lbt02_e1(void)
{
    /* FightActRide 0x14033acc0: the RidePhaseEntryVanguard phase test, then type 0x27 for the new vanguard */
    static const uint8_t ride_phase[] = {0x48, 0x8B, 0x0D, 0xE8, 0x26, 0x8C, 0x00, 0x83, 0xB9, 0xE0, 0x33, 0x00, 0x00,
                                         0x03};                                        /* 0x14033ad01 cmp [g+0x33e0],3 */
    static const uint8_t ride_39[] = {0x41, 0xB8, 0x27, 0x00, 0x00, 0x00, 0x89, 0x74, 0x24, 0x20, 0x4C, 0x8B, 0xCB, 0x0F,
                                      0xB7, 0xD0, 0x48, 0x8B, 0xCF};                   /* 0x14033add0 r8d=0x27, r9=card */
    /* FightActStride vf38 0x1400f5550: the same */
    static const uint8_t stride_phase[] = {0x48, 0x8B, 0x0D, 0x29, 0x7A, 0xB0, 0x00, 0x83, 0xB9, 0xE0, 0x33, 0x00, 0x00,
                                           0x03};                                      /* 0x1400f59c0 */
    static const uint8_t stride_39[] = {0x41, 0xB8, 0x27, 0x00, 0x00, 0x00, 0x89, 0x7C, 0x24, 0x20, 0x4C, 0x8B, 0xCB, 0x0F,
                                        0xB7, 0xD0, 0x49, 0x8B, 0xCE};                 /* 0x1400f5a2f */
    /* 0x1400f4f30: card_ref_init(local, card) is the record's one affected card */
    static const uint8_t writer_card[] = {0x48, 0x8D, 0x44, 0x24, 0x40, 0x48, 0x89, 0x5C, 0x24, 0x28, 0x49, 0x8B, 0xCE,
                                          0x48, 0x89, 0x44, 0x24, 0x20};               /* 0x1400f4fe7 */
    /* 0x1400c8480: the type at record +0; 0x14014f380: the list of `player` = hist + 0x10 + 0x28 * player */
    static const uint8_t build_type[] = {0x66, 0x89, 0x5C, 0x24, 0x20};                /* 0x1400c84d4 mov [rsp+20h],bx */
    static const uint8_t list_of[] = {0x48, 0x0F, 0xBF, 0xC2, 0x48, 0x8B, 0xD6, 0x48, 0x8D, 0x0C, 0x85, 0x02, 0x00, 0x00,
                                      0x00, 0x48, 0x03, 0xC8, 0x49, 0x8D, 0x0C, 0xC8}; /* 0x14014f3ca */
    /* FightActStand per-card events 0x14033db90: rdi = the record's owner, then type 13 with that record */
    static const uint8_t stand_owner[] = {0x49, 0x63, 0xC4, 0x48, 0x69, 0xD8, 0x98, 0x0B, 0x00, 0x00, 0x48, 0x03, 0x9E,
                                          0x58, 0x01, 0x00, 0x00, 0x0F, 0xB7, 0x7B, 0x04}; /* 0x14033dc3f */
    static const uint8_t stand_13[] = {0x41, 0xB8, 0x0D, 0x00, 0x00, 0x00, 0x44, 0x89, 0x7C, 0x24, 0x30, 0x4C, 0x8B, 0xCD,
                                       0x48, 0x89, 0x4C, 0x24, 0x28, 0x0F, 0xB7, 0xD7, 0x48, 0x8B, 0xCE, 0x48, 0x89, 0x5C,
                                       0x24, 0x20};                                    /* 0x14033e01d */
    /* the phase: FightMainPhase slot 36 writes 5 (battle), FightBattlePhase slot 36 writes 6 (end) */
    static const uint8_t to_battle[] = {0x48, 0x8B, 0x05, 0xE9, 0x19, 0xB2, 0x00, 0xC7, 0x80, 0xE0, 0x33, 0x00, 0x00, 0x05,
                                        0x00, 0x00, 0x00};                             /* 0x1400dba00 */
    static const uint8_t to_end[] = {0x48, 0x8B, 0x05, 0x59, 0x03, 0xB3, 0x00, 0xC7, 0x80, 0xE0, 0x33, 0x00, 0x00, 0x06,
                                     0x00, 0x00, 0x00};                                /* 0x1400cd090 */
    g_le1_ok = hist_append_orig != NULL &&
        memcmp(RVA(0x14033ad01), ride_phase, sizeof ride_phase) == 0 && memcmp(RVA(0x14033add0), ride_39, sizeof ride_39) == 0 &&
        le1_rel_to(0x14033acfc, 0xE8, 0x140315b80) && le1_rel_to(0x14033ade3, 0xE8, 0x1400f4f30) &&
        le1_rel_to(0x14033c17a, 0xE8, 0x14033acc0) &&
        memcmp(RVA(0x1400f59c0), stride_phase, sizeof stride_phase) == 0 &&
        memcmp(RVA(0x1400f5a2f), stride_39, sizeof stride_39) == 0 &&
        le1_rel_to(0x1400f59bb, 0xE8, 0x140315b80) && le1_rel_to(0x1400f5a42, 0xE8, 0x1400f4f30) &&
        memcmp(RVA(0x1400f4fe7), writer_card, sizeof writer_card) == 0 && le1_rel_to(0x1400f4ff9, 0xE8, 0x1400c52e0) &&
        le1_rel_to(0x1400c541c, 0xE8, 0x1400c8480) && memcmp(RVA(0x1400c84d4), build_type, sizeof build_type) == 0 &&
        le1_rel_to(0x1400c8543, 0xE8, 0x14014f380) && memcmp(RVA(0x14014f3ca), list_of, sizeof list_of) == 0 &&
        le1_rel_to(0x14014f3e5, 0xE9, 0x140150670) &&
        memcmp(RVA(0x14033dc3f), stand_owner, sizeof stand_owner) == 0 &&
        memcmp(RVA(0x14033e01d), stand_13, sizeof stand_13) == 0 && le1_rel_to(0x14033e03b, 0xE8, 0x1400c52e0) &&
        le1_rel_to(0x14033e6ce, 0xE9, 0x14033db90) &&
        memcmp(RVA(0x1400dba00), to_battle, sizeof to_battle) == 0 && memcmp(RVA(0x1400cd090), to_end, sizeof to_end) == 0;
    if (!g_le1_ok)
        elog("DZ-LBT02 E1: unexpected bytes in the ride / stride / stand history writes or the phase setters (or no "
             "history hook): history 270 / 271 are not written");
}

/* ---- self test ------------------------------------------------------------------------------------------- */
static int t_le1_app_n, t_le1_hq_n, t_le1_used;
static uint16_t t_le1_app_type;
static uint8_t *t_le1_app_list, t_le1_q[0x58], t_le1_store[8][LE1_HREC_SIZE];
static void *t_le1_append(uint8_t *list, uint8_t *rec)      /* history_append: copy into the fake turn list */
{
    int n = *(int32_t *)(list + 0xC);
    uint8_t **recs = *(uint8_t ***)(list + 0x18);
    t_le1_app_n++; t_le1_app_type = HREC_TYPE(rec); t_le1_app_list = list;
    if (recs && n >= 0 && n < 8 && t_le1_used < 8) {
        memcpy(t_le1_store[t_le1_used], rec, LE1_HREC_SIZE);
        recs[n] = t_le1_store[t_le1_used++];
        *(int32_t *)(list + 0xC) = n + 1;
    }
    return NULL;
}
static uint8_t t_le1_hq(void *h, uint16_t p, void *q, int n, int c)   /* history_query: the real record match per record */
{
    uint8_t *list = (uint8_t *)h + 0x10 + 0x28 * p, **recs = *(uint8_t ***)(list + 0x18);
    int i, k = *(int32_t *)(list + 0xC), found = 0;
    (void)c;
    t_le1_hq_n++; memcpy(t_le1_q, q, sizeof t_le1_q);
    for (i = 0; recs && i < k && i < 8; i++)
        if (HREC_TYPE(recs[i]) == *(uint16_t *)((uint8_t *)q + 2) && rec_match(recs[i], (uint8_t *)q)) found++;
    return (uint8_t)(found > 0 && found >= n);
}

static void self_test_lbt02_e1(void)
{
    static uint8_t g[0x4000], rec[LE1_HREC_SIZE], card[REC_SIZE], live_alk[0x100], live_old[0x100], ctx[REC_SIZE],
        subj[8], sel[0x30], entry[0x40];
    static uint8_t *ptrs0[8], *ptrs1[8];
    static const uint16_t others[] = {12, 40, 41, 42, 47, 49, 54, 82, 220, 270, 271};
    HistAppendFn ha0 = hist_append_orig; HistQuery hq0 = hist_query;
    int ok0 = g_le1_ok, synth0 = g_hist_synth, k, all0, nothing;
    uint8_t *h = g + 0x6B0;

    CHECK(g_le1_ok, "E1 (DZ-LBT02): the ride / stride type-39 writes (0x14033ade3 / 0x1400f5a42 -> 0x1400f4f30 -> one "
          "affected card), the stand act's type-13 write (0x14033e03b), the turn-list layout and the phase setters match");
    CHECK(rec_match == (RecMatchFn)RVA(0x140150910) && g_e11_cond_ok,
          "E1 (DZ-LBT02): the game's history_record_match and the DZ-BT11 E1 conditions 1102 / 1103 are live");
    memset(ctx, 0, sizeof ctx); memset(entry, 0, sizeof entry);
    LIVE(ctx) = live_alk;
    for (all0 = 1, k = 1160; k <= 1169; k++)
        if (((CondFn)RVA(0x1402e3410))(ctx, NULL, NULL, NULL, (uint16_t)k, entry, NULL, 0, 0)) all0 = 0;
    CHECK(all0, "conditions 1160-1169 (reserved, DZ-LBT02 E1) take the game's default branch: false");

    memset(g, 0, sizeof g); memset(rec, 0, sizeof rec); memset(card, 0, sizeof card); memset(sel, 0, sizeof sel);
    memset(live_alk, 0, sizeof live_alk); memset(live_old, 0, sizeof live_old);
    memset(ptrs0, 0, sizeof ptrs0); memset(ptrs1, 0, sizeof ptrs1);
    *(uint32_t *)(live_alk + 0x18) = 17002; *(uint32_t *)(live_old + 0x18) = 17002;
    *(int32_t *)(h + 0x10 + 0x10) = 256; *(uint8_t ***)(h + 0x10 + 0x18) = ptrs0;   /* turn lists: cap, record pointers */
    *(int32_t *)(h + 0x38 + 0x10) = 256; *(uint8_t ***)(h + 0x38 + 0x18) = ptrs1;
    HREC_TYPE(rec) = LE1_T_ENTRY_VANGUARD; HREC_COUNT(rec) = 1; HREC_CARDS(rec) = card;
    *(uint32_t *)(rec + 0xBC8) = 1;                          /* the act's flags: by a card's ability (query flag 8) */
    LIVE(card) = live_alk; OWNER(card) = 0; POS(card) = 1;
    OWNER(ctx) = 0; LIVE(ctx) = live_alk;
    *(uint32_t *)subj = LE1_HIST_VC_BATTLE; *(uint32_t *)(subj + 4) = 0;
    hist_append_orig = t_le1_append; hist_query = t_le1_hq; g_test_game = g; g_le1_ok = 1; t_le1_used = 0;

    /* Alk ridden in the ride phase / by a main-phase ability: no 270 */
    g_hist_synth = 1; t_le1_app_n = 0;
    PHASE(g) = 3; lbt02_e1_history(h + 0x10, rec);
    PHASE(g) = 4; lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 0 && HREC_TYPE(rec) == LE1_T_ENTRY_VANGUARD,
          "270: a type-39 record (vanguard placed) in the ride phase or the main phase is not copied");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1103, sel, subj, 0, 0) == 1,
          "Alk placed in the ride / main phase: #2 (1102 subject 270) false, #1 (1103 subject 270) true");

    /* through hist_append_hook (the dispatch line): the game's record + the 270 copy */
    g_hist_synth = 0; t_le1_app_n = 0; PHASE(g) = 5;
    hist_append_hook(h + 0x10, rec);
    CHECK(t_le1_app_n == 2 && t_le1_app_type == LE1_HIST_VC_BATTLE && t_le1_app_list == h + 0x10 &&
          HREC_TYPE(rec) == LE1_T_ENTRY_VANGUARD && *(int32_t *)(h + 0x10 + 0xC) == 2 && g_hist_synth == 0 &&
          HREC_TYPE(ptrs0[0]) == LE1_T_ENTRY_VANGUARD && HREC_TYPE(ptrs0[1]) == LE1_HIST_VC_BATTLE,
          "hist_append_hook: a type-39 record in the battle phase is appended, then copied as 270 into the same turn "
          "list (type restored)");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1103, sel, subj, 0, 0) == 0,
          "Alk ridden in the battle phase: 1102 subject 270 true (the real history_record_match on the copy), 1103 false");
    *(uint32_t *)(subj + 4) = 8;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 1, "270 keeps the record's flags (8 = by a card's ability)");
    *(uint32_t *)(rec + 0xBC8) = 0;
    *(uint32_t *)(subj + 4) = 0;
    LIVE(ctx) = live_old;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1102, sel, subj, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1103, sel, subj, 0, 0) == 1,
          "the unit ridden before (another card, no 270 of its own): #1 true, #2 false");
    LIVE(ctx) = live_alk;

    /* not copied: the other player's card, other lists, other types, a full list, off, no game */
    g_hist_synth = 1; t_le1_app_n = 0;
    OWNER(card) = 1; lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 0, "a record of the other player's card in player 0's list is not copied");
    lbt02_e1_history(h + 0x38, rec);
    CHECK(t_le1_app_n == 1 && t_le1_app_list == h + 0x38 && t_le1_app_type == LE1_HIST_VC_BATTLE,
          "player 1's vanguard placed in the battle phase -> 270 in player 1's turn list");
    OWNER(card) = 0; t_le1_app_n = 0;
    lbt02_e1_history(h + 0x2540, rec); lbt02_e1_history(h + 0xD28, rec); lbt02_e1_history(h + 0x60, rec);
    CHECK(t_le1_app_n == 0, "the ability store / store B / other lists are left alone");
    for (nothing = 1, k = 0; k < (int)(sizeof others / sizeof others[0]); k++) {
        HREC_TYPE(rec) = others[k]; t_le1_app_n = 0;
        lbt02_e1_history(h + 0x10, rec);
        if (t_le1_app_n) nothing = 0;
    }
    CHECK(nothing, "other record types (12 / 47 stands, 40 / 41 / 42 / 49 rides, 54, 82, engine 220 / 270 / 271) are not copied");
    HREC_TYPE(rec) = LE1_T_ENTRY_VANGUARD; HREC_COUNT(rec) = 0; t_le1_app_n = 0;
    lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 0, "a record without an affected card is not copied");
    HREC_COUNT(rec) = 1;

    /* Reirin: your unit stood (type 13) */
    HREC_TYPE(rec) = LE1_T_SELF_UNIT_STAND; LIVE(card) = live_old; POS(card) = 4;
    *(uint32_t *)subj = LE1_HIST_STAND_BATTLE; *(uint32_t *)(subj + 4) = 0;
    PHASE(g) = 4; t_le1_app_n = 0; t_le1_hq_n = 0;
    lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 0, "271: a stand in the main phase is not copied");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1001, sel, subj, 0, 0) == 1 && cond_hook(ctx, NULL, NULL, NULL, 1000, sel, subj, 0, 0) == 0 &&
          t_le1_hq_n == 2 && *(uint16_t *)t_le1_q == 0 && *(uint16_t *)(t_le1_q + 2) == LE1_HIST_STAND_BATTLE &&
          *(uint32_t *)(t_le1_q + 0x10) == 0 && *(uint32_t *)(t_le1_q + 0x3C) == 0,
          "Reirin, a unit stood only in the main phase: 1001 subject 271 true (she may stand), 1000 false; query = your "
          "list, type 271, flags 0, no filters");
    PHASE(g) = 5;
    lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 1 && t_le1_app_type == LE1_HIST_STAND_BATTLE && t_le1_app_list == h + 0x10 &&
          HREC_TYPE(rec) == LE1_T_SELF_UNIT_STAND, "271: your unit stood in the battle phase -> copied into your turn list");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1001, sel, subj, 0, 0) == 0 && cond_hook(ctx, NULL, NULL, NULL, 1000, sel, subj, 0, 0) == 1,
          "Reirin after a stand this battle phase: 1001 false (no stand), 1000 true");
    OWNER(ctx) = 1;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1001, sel, subj, 0, 0) == 1, "the other player's units' stands do not count for you");
    OWNER(ctx) = 0;

    /* room, off, no game */
    *(int32_t *)(h + 0x10 + 0xC) = 256 - HIST_HEADROOM + 1; t_le1_app_n = 0;
    lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 0, "a nearly full turn list keeps its room (HIST_HEADROOM, as every engine record)");
    *(int32_t *)(h + 0x10 + 0xC) = 3;
    g_le1_ok = 0; lbt02_e1_history(h + 0x10, rec);
    g_le1_ok = 1; g_test_game = NULL; lbt02_e1_history(h + 0x10, rec);
    CHECK(t_le1_app_n == 0, "install check failed or no fight: nothing written");

    g_test_game = NULL; hist_append_orig = ha0; hist_query = hq0; g_le1_ok = ok0; g_hist_synth = synth0;
}
