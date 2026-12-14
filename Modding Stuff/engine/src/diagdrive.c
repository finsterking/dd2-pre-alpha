/* ---- drive diagnostics (only in a build with /DVG_DIAG_DRIVE; the normal engine does not have it) ----------
 * 2026-11-02, Daicrawler D-PR/1441: "the drive of all of your vanguards becomes 1" (action 188) did not reach
 * Daikaiser after Daiyusha's restand in a D-Legion. Logs, to vgdd2_engine.log, for playing a tester's replay:
 *   - every drive effect (actions whose status kind is 6, e.g. 23 drive +/-N, 188 becomes N) and stand (17):
 *     the ability's card, each target, its drive now and the amount the game computed for it;
 *   - every appended drive status (card, amount, drive after);
 *   - each drive step count (state 2): attacker, its drive, checks done, its drive statuses, its D-Legion partner;
 *   - event 60 "stood by a card's ability" from the three fire functions.
 * Build: cl ... /DVG_DIAG_DRIVE into a separate folder (never over engine/dinput8.dll: the game DLL's hash is part of
 * the online fingerprint), copy it into the game, play the replay, then copy the normal DLL back.
 * Result 2026-11-02 (tester replay 20261101-155456_CPU.vgr): Daicrawler worked (Daikaiser 0 -> 1, one drive check). */
#ifdef VG_DIAG_DRIVE
typedef int32_t (*DgDriveFn)(void *card);
typedef void *(*DgAttackerFn)(void *hist, uint8_t one);
typedef int32_t (*DgDoneFn)(void *hist);
static int g_dg_lines;
#define DG_MAX_LINES 6000
#define DG_LOG(...) do { if (g_dg_lines++ < DG_MAX_LINES) elog(__VA_ARGS__); } while (0)

static int32_t dg_card_drive(void *card) { return card ? ((DgDriveFn)RVA(0x140116af0))(card) : -99; }
static uint32_t dg_id(void *card) { return card ? FC_ID(card) : 0; }

static void dg_where(char *buf, size_t n)
{
    uint8_t *g = game();
    _snprintf_s(buf, n, _TRUNCATE, "turn %d phase %d step %d", g ? *(int32_t *)(g + 0x33DC) : -1,
                g ? *(int32_t *)(g + 0x33E0) : -1, g ? *(int32_t *)(g + 0x33EC) : -1);
}

static void dg_statuses(const char *who, uint8_t *card)
{
    int i, n;
    uint8_t *e;
    if (!card) return;
    n = FC_STATUS_N(card);
    e = FC_STATUS(card);
    for (i = 0; e && i < n && i < 200; i++, e += STATUS_SIZE)
        if (*(int32_t *)(e + 0x1C) == 6)
            DG_LOG("drive diag:   %s %u drive status: amount %d, active %u, source %u, end %d", who, dg_id(card),
                   *(int32_t *)(e + 0x20), e[0x38], dg_id(*(void **)e), *(int32_t *)(e + 0x14));
}

static void dg_effect(void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    int16_t a = eff ? *(int16_t *)(eff + 0x68) : 0;
    int i, n, kind;
    void **d;
    uint8_t *recs;
    char w[64];
    if (!eff) return;
    kind = (a >= 0 && a <= 0x1A6) ? ((int32_t *)RVA(0x140802920))[a] : -1;
    if (a != 17 && kind != 6) return;
    dg_where(w, sizeof w);
    n = targets ? *(int32_t *)(targets + 0xC) : 0;
    d = targets ? *(void ***)(targets + 0x18) : NULL;
    recs = addl ? *(uint8_t **)((uint8_t *)addl + 0x18) : NULL;
    (void)row;   /* the dispatcher's 5th argument is not the ability row: the effect entry's owner key names the card */
    DG_LOG("drive diag: effect of card %u ability %d: action %d amount %d target 0x%x, %d target(s) (%s)",
           *(uint32_t *)eff, *(int32_t *)(eff + 4), a, *(int32_t *)(eff + 0x6C),
           *(uint32_t *)(eff + 0x40), n, w);
    for (i = 0; d && i < n && i < 16; i++)
        DG_LOG("drive diag:   target %u: drive now %d, flags 0x%x, record amount %d (kind %d)", dg_id(d[i]),
               dg_card_drive(d[i]), d[i] ? FC_FLAGS(d[i]) : 0, (kind == 6 && recs) ? *(int32_t *)(recs + i * STATUS_SIZE + 0x20) : 0,
               (kind == 6 && recs) ? *(int32_t *)(recs + i * STATUS_SIZE + 0x1C) : -1);
}

static void dg_append(uint8_t *act)
{
    int i, n = *(int32_t *)(act + 0x1B4), any = 0;
    uint8_t *recs = *(uint8_t **)(act + 0x1C0), *card = *(uint8_t **)(act + 0x1A0);
    for (i = 0; recs && i < n && i < 64; i++)
        if (*(int32_t *)(recs + i * STATUS_SIZE + 0x1C) == 6) {
            any = 1;
            DG_LOG("drive diag: appended drive status to card %u: amount %d, source %u", dg_id(card),
                   *(int32_t *)(recs + i * STATUS_SIZE + 0x20), dg_id(*(void **)(recs + i * STATUS_SIZE)));
        }
    if (any) DG_LOG("drive diag:   card %u drive is now %d", dg_id(card), dg_card_drive(card));
}

static void dg_drive(uint8_t *o)
{
    int st = o[0x11C] ? *(int32_t *)(o + 0x114) : *(int32_t *)(o + 0x110);
    uint8_t *g = game(), *att, *p;
    char w[64];
    if (st != 2 || !g) return;
    att = (uint8_t *)((DgAttackerFn)RVA(0x14014df00))(g + 0x6B0 + 0x60, 1);
    dg_where(w, sizeof w);
    DG_LOG("drive diag: DRIVE STEP: attacker %u drive %d, checks done %d (%s)", dg_id(att), dg_card_drive(att),
           ((DgDoneFn)RVA(0x14014e250))(g + 0x6B0 + 0x60), w);
    dg_statuses("attacker", att);
    p = att ? dl_partner(att) : NULL;
    if (p) {
        DG_LOG("drive diag:   D-Legion partner %u drive %d", dg_id(p), dg_card_drive(p));
        dg_statuses("partner", p);
    }
}

static void dg_fire(const char *how, uint16_t player, uint16_t ev, uint8_t *card, int is_rec)
{
    char w[64];
    if (ev != 60) return;
    dg_where(w, sizeof w);
    DG_LOG("drive diag: event 60 (%s) for player %u, card %u (%s)", how, player, card ? dg_id(is_rec ? LIVE(card) : card) : 0, w);
}
#endif
