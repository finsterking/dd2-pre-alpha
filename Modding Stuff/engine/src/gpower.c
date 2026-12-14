/* ---- v10.6.158: G-EB01 "when this unit's [Power] is increased due to an effect from one of your cards" (gpower.c, ours; G-EB01
 * 012 Grandsub / 024 / 028, installed from engine v10.6.198 with G-EB01) -------------------------------------
 * #included from vgdd2_engine.c after tleap.c (uses fire_event, rec_init, card_owner, STATUS_SIZE, GUARDED, CHECK, elog).
 *
 *   event 912  this unit got a power status (kind 1, value > 0) from a card of its owner: from the status-append hook, AFTER
 *              the game applied the act (0x14032ae00: card act+0x1A0, records +0x1B4 count / +0x1C0, STATUS_SIZE each; record
 *              +0x08 source card, +0x1C kind, +0x20 value: status_build 0x1400b0df0), once per act. Effects only: CONT power is
 *              not a status-append act. Trigger effects count (their source is your trigger unit). Dispatch: "this card"
 *              (subj_this_card, as event 483). */

#define GPOWER_EVENT 912
#define GPOWER_KIND_POWER 1

static int g_gpower_logs;

/* 1 when the act's records raise its card's power from a card of the same player */
static int gpower_hit(uint8_t *act)
{
    uint8_t *card, *recs;
    int i, n;
    if (!act) return 0;
    card = *(uint8_t **)(act + 0x1A0);
    n = *(int32_t *)(act + 0x1B4);
    recs = *(uint8_t **)(act + 0x1C0);
    if (!card || !recs || n <= 0 || n > 0x400) return 0;
    for (i = 0; i < n; i++) {
        uint8_t *e = recs + (size_t)i * STATUS_SIZE, *src = *(uint8_t **)(e + 0x08);
        if (*(int32_t *)(e + 0x1C) == GPOWER_KIND_POWER && *(int32_t *)(e + 0x20) > 0 && src &&
            FC_PLAYER(src) == FC_PLAYER(card))
            return 1;
    }
    return 0;
}

/* From the status-append hook, after append_exec_orig */
static void gpower_status_appended(uint8_t *act)
{
    uint8_t rec[0xBA0], *card;
    if (!gpower_hit(act)) return;
    card = *(uint8_t **)(act + 0x1A0);
    rec_init(rec, card);
    if (g_gpower_logs++ < 30) elog("event 912: card %u's power increased by its owner's card", FC_ID(card));
    fire_event(card_owner(card), GPOWER_EVENT, rec);
}

static void gpower_fight_reset(void)
{
    g_gpower_logs = 0;
#ifdef DD2_G_TEST   /* G-era test pieces: never in an installed engine without the user's ok (2026-11-14) */
    g_oe_soul_drop_turn[0] = g_oe_soul_drop_turn[1] = -1; gc1_fight_reset();   /* + gc1.c 1075 / 916 */
#endif
}

/* ---- self test -------------------------------------------------------------------------------------------- */
static void self_test_gpower(void)
{
    static uint8_t act[0x200], recs[STATUS_SIZE * 2], mine[0x200], theirs[0x200], unit[0x200];
    elog("self test: event 912 (gpower.c)");
    memset(act, 0, sizeof act); memset(recs, 0, sizeof recs);
    memset(mine, 0, sizeof mine); memset(theirs, 0, sizeof theirs); memset(unit, 0, sizeof unit);
    *(uint16_t *)(unit + 0xC) = 0; *(uint16_t *)(mine + 0xC) = 0; *(uint16_t *)(theirs + 0xC) = 1;
    *(uint8_t **)(act + 0x1A0) = unit; *(int32_t *)(act + 0x1B4) = 1; *(uint8_t **)(act + 0x1C0) = recs;
    *(uint8_t **)(recs + 0x08) = mine; *(int32_t *)(recs + 0x1C) = GPOWER_KIND_POWER; *(int32_t *)(recs + 0x20) = 5000;
    CHECK(gpower_hit(act), "912: +5000 power from your card");
    *(uint8_t **)(recs + 0x08) = theirs;
    CHECK(!gpower_hit(act), "912: not from the opponent's card");
    *(uint8_t **)(recs + 0x08) = mine; *(int32_t *)(recs + 0x20) = -5000;
    CHECK(!gpower_hit(act), "912: not a decrease");
    *(int32_t *)(recs + 0x20) = 5000; *(int32_t *)(recs + 0x1C) = 2;
    CHECK(!gpower_hit(act), "912: not a critical status");
    *(int32_t *)(recs + STATUS_SIZE + 0x1C) = GPOWER_KIND_POWER; *(int32_t *)(recs + STATUS_SIZE + 0x20) = 2000;
    *(uint8_t **)(recs + STATUS_SIZE + 0x08) = mine; *(int32_t *)(act + 0x1B4) = 2;
    CHECK(gpower_hit(act), "912: a power record after another kind");
    CHECK(!gpower_hit(NULL), "912: no act");
}
