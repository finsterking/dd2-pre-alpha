/* ---- v10.6.7 candidate, DZ-BT10 worker E4: "by the ability of your grade 3+ vanguard with X" and
 * "this unit gets the trigger effects that your vanguard gets" ---------------------------------------
 * #included after display.c. Numbers reserved for this worker: conditions 1025-1032, actions 458-461,
 * events 493-497, statuses 504-507, dynamic 142-144, history 213-215, filter types 106-109.
 * Used: conditions 1025/1026, action 458, status 504. One new hook (status sum 0x1401128a0).
 *
 * Conditions 1025 / 1026 (step conditions: they read the subject block; subject = history record type,
 * subject_value = the game's query flags 0x1FF: 1 by your card, 2 by your opponent's, 4 the source was your
 * vanguard, 8 by a card's ability, ...). The selector's filter pairs (filters 0-3, e.g. filter 2 = name part,
 * filter 18 = grade >= N) go into the query's SOURCE-card block (+0x20 count, +0x24 pairs), which the game's
 * record matcher 0x140150910 tests with record_filter_pairs 0x1400b1e20 on the record's source copy (+8):
 * a snapshot of the card whose ability did it, taken when it happened (history_write 0x1400c54c0 passes
 * EFFECT_SRC, the resolving ability's card record; filter 18 reads that copy's grade +0x2C, filter 2 its
 * name list +0x330, flag 4 its circle via 0x14011a380). Condition 1000 puts the same pairs into the
 * AFFECTED-card block (+0x3C) instead.
 *   1025  "this turn" history like condition 1000 / the game's kind 169 (0x1402ea23e: type 7, flags 0xD),
 *         count / count_compare as for 1000 (0 = one or more)
 *   1026  the same test on THIS AUTO's trigger records (condition argument 4 = the FightWaitAbility's
 *         +0xBD0 list, +0xC count / +0x18 pointers to 0xBD8 records), like the game's kind 289 (0x1402e5c05:
 *         type 5, flags 0xD = "this unit was placed by your vanguard's ability"). For event 2 ("placed on RC")
 *         the game adds to that list one record of type 5 with flag "by an ability" and the effect source as
 *         its source copy whenever the placement happened during an ability (0x140319a80 case 2 ->
 *         0x1400b1ad0), from any zone, hand included. Matches >= count (0 = one).
 * Both false without a fight, a history or a trigger list (CONT / entry-level use: no trigger list).
 *
 * Action 458 / status 504: "this unit gets the trigger effects that your vanguard gets" (DZ-BT10/016's
 * Plant token). A trigger effect is a status whose source type +0x18 is 3: every trigger act builds its
 * records with sub_140111ff0(.., end 4, source 3, kind, amount): critical 0x140328a70 (kind 2 +1 and kind 1),
 * draw 0x140328f50, heal 0x140329c30, stand 0x1400c2550 (kind 1; its "cannot drive check" kind 0x8C only for
 * a rear-guard), front 0x140329430 (kind 1 to every front-row unit, the vanguard too), over 0x14032a1e0
 * (kind 1, +100000000); status_build 0x1400b0df0 maps ability kind 5 (over triggers' table "additional
 * effects") to source 3 too (0x1402f6480), and the game's own "trigger effects pass to the new vanguard"
 * (action 403 / status 227, 0x14033b810) copies exactly the +0x18 == 3 records. On a vanguard these are only
 * power (kind 1) and critical (kind 2): no trigger effect in the card tables gives a vanguard anything else
 * (kind-5 rows: power/critical, abilities only to rear-guards or the player).
 * Action 458 makes status 504 on its targets (a CONT through status_of_effect, or an AUTO/ACT through the
 * generic status case like 430/445). The hook on the game's status sum 0x1401128a0(list, kind, positive)
 * (used by the power getter 0x1401173e0 and the critical getter 0x1401167d0, so by battles, records
 * (record_fill +0x20/+0x28), filters, the AI and the card views) adds, for kind 1 / 2 and each active 504 entry
 * whose card (+8) owns that list, the active +0x18 == 3 entries of that kind on its owner's vanguard
 * (vanguard_record: the leader of a D-Legion), each through status_value 0x140112140 (negative ones skipped
 * when the caller asks for positive values only, as the game does). Live, like a CONT: trigger effects the
 * vanguard got before the status appeared count, it follows a new vanguard, and it stops with the CONT. */
#define K_TRIG_MIRROR      504
#define ACT_TRIG_MIRROR    458
#define SRC_TRIGGER        3       /* status +0x18: source type of a trigger effect (sub_1402f6480(5)) */

typedef int32_t (*StatusSumFn)(uint8_t *list, int32_t kind, uint8_t positive);
static StatusSumFn status_sum_orig;
static StatusValueFn e4_value;      /* status_value 0x140112140 (through the D-Legion status value hook) */
static long e4_cond_logs, e4_mirror_logs;

static int32_t e4_status_kind(int16_t action)
{
    return action == ACT_TRIG_MIRROR ? K_TRIG_MIRROR : 0;
}

static int e4_compare(int n, int count, uint16_t cmp)
{
    switch (cmp) {
    case 2: return n <= count;
    case 3: return n > count;
    case 4: return n < count;
    case 5: return n == count;
    case 6: return n != count;
    default: return n >= count;
    }
}

/* the 0x58-byte history query of conditions 1025/1026 */
static void e4_build_query(uint8_t *q, uint16_t player, uint8_t *sel, uint8_t *subj)
{
    uint32_t nf = sel ? *(uint32_t *)(sel + 4) : 0;
    if (nf > 3) nf = 3;
    memset(q, 0, 0x58);
    *(uint16_t *)(q + 0x00) = player;
    *(uint16_t *)(q + 0x02) = (uint16_t)*(uint32_t *)(subj + 0);       /* record type */
    *(uint32_t *)(q + 0x10) = *(uint32_t *)(subj + 4) & 0x1FF;           /* flags */
    *(uint32_t *)(q + 0x20) = nf;                                        /* source-card filter block */
    if (nf) memcpy(q + 0x24, sel + 8, nf * 8);
}

static uint8_t e4_condition(void *ctx, void *a4, uint16_t kind, uint8_t *sel, uint8_t *subj, int count, uint16_t cmp)
{
    uint8_t r = 0;
    int n = -1;
    GUARDED("condition 1025-1032", {
        uint8_t *g = game(), q[0x58];
        uint16_t me = OWNER((uint8_t *)ctx);
        if (g && subj && (kind == 1025 || kind == 1026)) {
            e4_build_query(q, me, sel, subj);
            if (kind == 1025) {
                r = hist_query(g + 0x6b0, me, q, count > 0 ? count : 1, cmp ? cmp : 1);
            } else if (a4) {
                int i, m = *(int32_t *)((uint8_t *)a4 + 0xC);
                uint8_t **recs = *(uint8_t ***)((uint8_t *)a4 + 0x18);
                n = 0;
                for (i = 0; recs && i < m && i < 0x40; i++)
                    if (recs[i] && rec_match(recs[i], q)) n++;
                r = (uint8_t)e4_compare(n, count > 0 ? count : 1, cmp);
            }
        }
    })
    if (e4_cond_logs++ < 50)
        elog("condition %u: type %u flags %#x source filters %u%s -> %u", kind, subj ? *(uint32_t *)subj : 0,
             subj ? *(uint32_t *)(subj + 4) : 0, sel ? *(uint32_t *)(sel + 4) : 0,
             kind == 1026 ? (a4 ? " (trigger records)" : " (no trigger records)") : "", r);
    return r;
}

/* Sum of the active trigger effects (+0x18 == 3) of `kind` on a card, as the game's sum would add them. */
static int32_t e4_trigger_sum(uint8_t *card, int32_t kind, uint8_t positive)
{
    uint8_t *e = *(uint8_t **)(card + 0x68 + 0x18);
    int i, n = *(int32_t *)(card + 0x68 + 0xC);
    int32_t s = 0;
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE)
        if (e[0x38] && *(int32_t *)(e + 0x1C) == kind && *(int32_t *)(e + 0x18) == SRC_TRIGGER) {
            int32_t v = e4_value(e);
            if (!positive || v >= 0) s += v;
        }
    return s;
}

static void e4_log_mirror(uint8_t *card, int32_t kind, int32_t add)
{
    static struct { void *card; int32_t kind, add; } seen[16];
    static int next;
    int i;
    for (i = 0; i < 16; i++)
        if (seen[i].card == card && seen[i].kind == kind) {
            if (seen[i].add == add) return;
            seen[i].add = add;
            break;
        }
    if (i == 16) { seen[next].card = card; seen[next].kind = kind; seen[next].add = add; next = (next + 1) % 16; }
    if (e4_mirror_logs++ < 100)
        elog("status 504: card %u gets %+d %s from its vanguard's trigger effects", FC_ID(card), add,
             kind == 1 ? "power" : "critical");
}

static int32_t e4_mirror(uint8_t *list, int32_t kind, uint8_t positive)
{
    uint8_t *e = *(uint8_t **)(list + 0x18);
    int i, n = *(int32_t *)(list + 0xC);
    int32_t add = 0;
    if (!e || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++, e += STATUS_SIZE) {
        uint8_t *card, *vrec, *vc;
        if (*(int32_t *)(e + 0x1C) != K_TRIG_MIRROR || !e[0x38]) continue;
        card = *(uint8_t **)(e + 8);
        if (!card || card + 0x68 != list) continue;           /* only on that card's own status list */
        vrec = vanguard_record(FC_PLAYER(card));
        vc = vrec ? (uint8_t *)LIVE(vrec) : NULL;
        if (!vc || vc == card) continue;
        add += e4_trigger_sum(vc, kind, positive);
        if (add) e4_log_mirror(card, kind, add);
    }
    return add;
}

static int32_t status_sum_hook(uint8_t *list, int32_t kind, uint8_t positive)
{
    int32_t r = status_sum_orig(list, kind, positive), add = 0;
    if ((kind == 1 || kind == 2) && list) {
        GUARDED("status sum (status 504)", add = e4_mirror(list, kind, positive));
    }
    return r + add;
}

static void install_dzbt10_e4(void)
{
    static const uint8_t sum_bytes[] = {0x4C, 0x8B, 0xDC, 0x45, 0x88, 0x43, 0x18, 0x89, 0x54, 0x24, 0x10,
                                        0x53, 0x55, 0x56};   /* mov r11,rsp; mov [r11+18h],r8b; mov [rsp+10h],edx; push rbx rbp rsi */
    e4_value = (StatusValueFn)RVA(0x140112140);
    status_sum_orig = (StatusSumFn)hook("status sum", RVA(0x1401128a0), sum_bytes, sizeof sum_bytes, (void *)status_sum_hook);
    if (!status_sum_orig) elog("status 504 (action 458): status sum not hooked, trigger effects are not shared");
}

/* ---- self test: conditions 1025/1026 against the game's own record matcher; status 504 against the game's own
 * status sum (both run from the mapped exe image; only the fight object, fighters and history are fakes) ---- */
static uint8_t *t4_vc_rec;
static uint8_t t4_q[0x58];
static int t4_hq_n, t4_hq_cmp, t4_hq_calls;
static uint16_t t4_hq_player;
static uint8_t t4_hq_result;
static uint8_t t4_hist_query(void *h, uint16_t p, void *q, int n, int c)
{
    (void)h; t4_hq_calls++; t4_hq_player = p; memcpy(t4_q, q, sizeof t4_q); t4_hq_n = n; t4_hq_cmp = c;
    return t4_hq_result;
}
static void *t4_fighter(void *slot) { return slot; }
static void *t4_eff_orig(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *tg, void *ad)
{ (void)x; (void)a; (void)b; (void)c; (void)row; (void)eff; (void)tg; (void)ad; return (void *)1; }
static void *t4_status_apply(void *x, uint16_t a, void *tg, void *rec) { (void)x; (void)a; (void)tg; (void)rec; return (void *)2; }
static uint8_t *t4_vanguard(void *f) { (void)f; return t4_vc_rec; }

/* history record (0xBD8): +0 type, +8 source copy (+0xC owner, +0x2C grade, +0xD8 live), +0xBC8 flags */
static void t4_record(uint8_t *rec, uint16_t type, uint16_t src_owner, int32_t src_grade, void *src_live, uint32_t flags)
{
    memset(rec, 0, 0xBD8);
    *(uint16_t *)rec = type;
    *(uint16_t *)(rec + 8 + 4) = src_owner;
    *(int32_t *)(rec + 8 + 0x2C) = src_grade;
    *(void **)(rec + 8 + 0xD0) = src_live;
    *(uint32_t *)(rec + 0xBC8) = flags;
}

static void t4_status(uint8_t *e, void *card, int32_t kind, int32_t src, int32_t amount, uint8_t active)
{
    memset(e, 0, STATUS_SIZE);
    *(void **)(e + 8) = card;
    *(int32_t *)(e + 0x18) = src;
    *(int32_t *)(e + 0x1C) = kind;
    *(int32_t *)(e + 0x20) = amount;
    e[0x38] = active;
}

static void self_test_dzbt10_e4(void)
{
    static uint8_t g[0x4000], ctx[REC_SIZE], vrec[REC_SIZE], tok[0x100], vc[0x100], other[0x100],
        tst[4 * STATUS_SIZE], vst[6 * STATUS_SIZE], ost[STATUS_SIZE], hrec[3][0xBD8], sel[0x30], subj[8];
    static uint8_t *ptrs[3];
    uint8_t list[0x20];
    HistQuery hq0 = hist_query; FighterFn fo0 = fighter_of; VcFn vo0 = vanguard_of;
    EffFn e0 = eff_orig; StatusApplyFn sa0 = status_apply;
    StatusSumFn sum = (StatusSumFn)RVA(0x1401128a0);
    uint8_t eff[0x90];

    CHECK(status_sum_orig && RVA(0x1401128a0)[0] == 0xFF && e4_value == (StatusValueFn)RVA(0x140112140),
          "E4: status sum 0x1401128a0 hooked (prologue bytes matched)");

    /* action 458 -> status 504, CONT (status_of_effect) and AUTO/ACT (generic status case) */
    memset(eff, 0, sizeof eff);
    *(int16_t *)(eff + 0x68) = ACT_TRIG_MIRROR;
    eff_orig = t4_eff_orig; status_apply = t4_status_apply;
    CHECK(status_of_effect(eff) == K_TRIG_MIRROR, "status of action 458 = 504 (gets your vanguard's trigger effects)");
    CHECK(eff_hook(NULL, 0, 0, NULL, NULL, eff, NULL, NULL) == (void *)2, "action 458 goes to the generic status case");
    *(int16_t *)(eff + 0x68) = 459;
    CHECK(status_of_effect(eff) == -1, "status of action 459 (unused) = none");
    eff_orig = e0; status_apply = sa0;

    /* ---- 1025: the query, built for the game's history query ---- */
    hist_query = t4_hist_query;
    g_test_game = g;
    memset(ctx, 0, sizeof ctx);
    OWNER(ctx) = 1;
    memset(sel, 0, sizeof sel);
    *(uint32_t *)(sel + 4) = 2;                                 /* filters 2: name part 38, grade >= 3 */
    *(uint32_t *)(sel + 8) = 2;  *(int32_t *)(sel + 0xC) = 38;
    *(uint32_t *)(sel + 0x10) = 18; *(int32_t *)(sel + 0x14) = 3;
    *(uint32_t *)subj = 7; *(uint32_t *)(subj + 4) = 0x1000000D;
    t4_hq_result = 1; t4_hq_calls = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1025, sel, subj, 0, 0) == 1 && t4_hq_calls == 1,
          "1025 through the condition hook asks the history once");
    CHECK(t4_hq_player == 1 && *(uint16_t *)t4_q == 1 && *(uint16_t *)(t4_q + 2) == 7 && *(uint32_t *)(t4_q + 0x10) == 0xD &&
          t4_hq_n == 1 && t4_hq_cmp == 1, "1025: player, type 7, flags 0xD (only 0x1FF), one or more (like kind 169)");
    CHECK(*(uint32_t *)(t4_q + 0x20) == 2 && *(uint16_t *)(t4_q + 0x24) == 2 && *(int32_t *)(t4_q + 0x28) == 38 &&
          *(uint16_t *)(t4_q + 0x2C) == 18 && *(int32_t *)(t4_q + 0x30) == 3 && *(uint32_t *)(t4_q + 0x3C) == 0 &&
          *(uint64_t *)(t4_q + 8) == 0 && *(uint64_t *)(t4_q + 0x18) == 0,
          "1025: the selector's pairs fill the SOURCE-card block (+0x20), the affected block stays empty");
    t4_hq_result = 0;
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1025, sel, subj, 2, 5) == 0 && t4_hq_n == 2 && t4_hq_cmp == 5,
          "1025: count / compare passed on; the history's answer is the result");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1025, sel, NULL, 0, 0) == 0, "1025 without a subject block (cond_kind use): false");
    *(uint32_t *)(sel + 4) = 7;
    cond_hook(ctx, NULL, NULL, NULL, 1025, sel, subj, 0, 0);
    CHECK(*(uint32_t *)(t4_q + 0x20) == 3, "1025: at most three source pairs");
    *(uint32_t *)(sel + 4) = 2;

    /* the game's matcher 0x140150910 on the query built above: type, flag 1 (by your card), flag 8 (by an
     * ability), source pair grade >= 3 on the source COPY (flags 4 / name pairs need the live game: not here) */
    *(uint32_t *)(sel + 4) = 1;
    *(uint32_t *)(sel + 8) = 18; *(int32_t *)(sel + 0xC) = 3;
    *(uint32_t *)subj = 5; *(uint32_t *)(subj + 4) = 9;
    e4_build_query(t4_q, 1, sel, subj);
    t4_record(hrec[0], 5, 1, 3, tok, 1);
    t4_record(hrec[1], 5, 1, 2, tok, 1);
    t4_record(hrec[2], 5, 0, 3, tok, 1);
    CHECK(((RecMatchFn)RVA(0x140150910))(hrec[0], t4_q) == 1, "game matcher: your grade 3 source, by an ability -> match");
    CHECK(((RecMatchFn)RVA(0x140150910))(hrec[1], t4_q) == 0, "game matcher: the source copy was grade 2 -> no (filter 18 on the copy)");
    CHECK(((RecMatchFn)RVA(0x140150910))(hrec[2], t4_q) == 0, "game matcher: your opponent's card -> no (flag 1)");
    *(uint32_t *)(hrec[0] + 0xBC8) = 0;
    CHECK(((RecMatchFn)RVA(0x140150910))(hrec[0], t4_q) == 0, "game matcher: not by an ability -> no (flag 8)");
    *(uint32_t *)(hrec[0] + 0xBC8) = 1; *(uint16_t *)hrec[0] = 61;
    CHECK(((RecMatchFn)RVA(0x140150910))(hrec[0], t4_q) == 0, "game matcher: another record type -> no");
    *(uint16_t *)hrec[0] = 5;

    /* ---- 1026: this AUTO's trigger records (list +0xC count, +0x18 pointers), through the game's matcher ---- */
    memset(list, 0, sizeof list);
    ptrs[0] = hrec[1]; ptrs[1] = NULL; ptrs[2] = hrec[0];
    *(int32_t *)(list + 0xC) = 3; *(uint8_t ***)(list + 0x18) = ptrs;
    CHECK(cond_hook(ctx, NULL, NULL, list, 1026, sel, subj, 0, 0) == 1, "1026: one matching trigger record (grade 3 source) -> true");
    CHECK(cond_hook(ctx, NULL, NULL, list, 1026, sel, subj, 2, 1) == 0, "1026: two or more -> false (only one matches)");
    ptrs[2] = hrec[2];
    CHECK(cond_hook(ctx, NULL, NULL, list, 1026, sel, subj, 0, 0) == 0, "1026: grade 2 / opponent's sources only -> false");
    CHECK(cond_hook(ctx, NULL, NULL, NULL, 1026, sel, subj, 0, 0) == 0, "1026 without trigger records (CONT, cond_kind) -> false");
    CHECK(cond_hook(ctx, NULL, NULL, list, 1027, sel, subj, 0, 0) == 0, "condition 1027 (reserved, unused) -> false");
    g_test_game = NULL;
    ptrs[2] = hrec[0];
    CHECK(cond_hook(ctx, NULL, NULL, list, 1026, sel, subj, 0, 0) == 0, "1026 outside a fight -> false");
    hist_query = hq0;

    /* ---- status 504 through the game's own sum ---- */
    g_test_game = g;
    fighter_of = t4_fighter; vanguard_of = t4_vanguard;
    memset(tok, 0, sizeof tok); memset(vc, 0, sizeof vc); memset(other, 0, sizeof other);
    *(uint16_t *)(tok + 0xC) = 0; *(uint32_t *)(tok + 0x18) = 2890;     /* Plant token of player 0 */
    memset(vrec, 0, sizeof vrec); LIVE(vrec) = vc; t4_vc_rec = vrec;
    *(int32_t *)(tok + 0x74) = 3; *(uint8_t **)(tok + 0x80) = tst;      /* status list +0x68: +0xC count, +0x18 entries */
    t4_status(tst, tok, 1, SRC_TRIGGER, 10000, 1);                       /* its own front trigger +10000 */
    t4_status(tst + STATUS_SIZE, tok, 1, 6, 5000, 1);                    /* a CONT +5000 */
    t4_status(tst + 2 * STATUS_SIZE, tok, K_TRIG_MIRROR, 6, 0, 1);       /* the granted CONT's status 504 */
    *(int32_t *)(vc + 0x74) = 6; *(uint8_t **)(vc + 0x80) = vst;
    t4_status(vst, vc, 1, SRC_TRIGGER, 10000, 1);                        /* front trigger on the vanguard */
    t4_status(vst + STATUS_SIZE, vc, 2, SRC_TRIGGER, 1, 1);              /* critical trigger: critical +1 */
    t4_status(vst + 2 * STATUS_SIZE, vc, 1, SRC_TRIGGER, 100000000, 1);  /* over trigger */
    t4_status(vst + 3 * STATUS_SIZE, vc, 1, 5, 5000, 1);                 /* an AUTO's +5000: not a trigger effect */
    t4_status(vst + 4 * STATUS_SIZE, vc, 1, SRC_TRIGGER, 7000, 0);       /* inactive */
    t4_status(vst + 5 * STATUS_SIZE, vc, 1, SRC_TRIGGER, -3000, 1);      /* a negative one */
    CHECK(sum(vc + 0x68, 1, 0) == 100012000 && sum(vc + 0x68, 2, 0) == 1,
          "game sum on the vanguard unchanged (no status 504 there)");
    CHECK(sum(tok + 0x68, 1, 0) == 15000 + 100007000, "status 504: the token adds the vanguard's trigger power (front + over - 3000), not its AUTO +5000");
    CHECK(sum(tok + 0x68, 1, 1) == 15000 + 100010000, "status 504: positive-only sums skip the negative trigger effect, as the game");
    CHECK(sum(tok + 0x68, 2, 0) == 1, "status 504: the token gets the vanguard's critical trigger effect");
    CHECK(sum(tok + 0x68, 5, 0) == 0 && sum(tok + 0x68, 3, 0) == 0, "status 504: other kinds (shield, boost) untouched");
    tst[2 * STATUS_SIZE + 0x38] = 0;
    CHECK(sum(tok + 0x68, 1, 0) == 15000 && sum(tok + 0x68, 2, 0) == 0, "status 504 inactive (CONT not applying): nothing added");
    tst[2 * STATUS_SIZE + 0x38] = 1;
    *(void **)(tst + 2 * STATUS_SIZE + 8) = other;
    CHECK(sum(tok + 0x68, 1, 0) == 15000, "status 504 naming another card (not this list's owner): nothing added");
    *(void **)(tst + 2 * STATUS_SIZE + 8) = tok;
    t4_vc_rec = NULL;
    CHECK(sum(tok + 0x68, 1, 0) == 15000, "no vanguard: nothing added");
    LIVE(vrec) = tok; t4_vc_rec = vrec;
    CHECK(sum(tok + 0x68, 1, 0) == 15000, "the card itself as the vanguard: nothing added");
    LIVE(vrec) = vc;
    *(int32_t *)(vc + 0x74) = 0;
    CHECK(sum(tok + 0x68, 1, 0) == 15000, "vanguard without statuses: nothing added");
    *(int32_t *)(vc + 0x74) = 6;
    *(int32_t *)(other + 0x74) = 1; *(uint8_t **)(other + 0x80) = ost;
    t4_status(ost, other, 1, SRC_TRIGGER, 10000, 1);
    CHECK(sum(other + 0x68, 1, 0) == 10000, "a unit without status 504 keeps only its own trigger effects");
    CHECK(sum(tok + 0x68, 1, 0) == 100022000, "the token again (status 504 back): 15000 + 100007000");
    g_test_game = NULL;
    CHECK(sum(tok + 0x68, 1, 0) == 15000, "outside a fight: nothing added");
    fighter_of = fo0; vanguard_of = vo0;
}
