/* ---- kaleb_clan.c (ours, add-on only, Kaleb's Customs 2026-12-10): the Tetsugai clan (28) -------------------------
 * Kaleb's GS-TD01 cards (private DLC on the tester pack, notes/sets/kaleb_customs_plan_20261210.md) are printed with their
 * official clan (Gold Paladin 6 / Kagero 8 / Dark Irregulars 17 / Nova Grappler 13: nation, emblems, the card filter and
 * One Clan stay on clans the game knows) and are ALSO <<Tetsugai>>, clan 28 (eClanKind Max = 26, 27 = our Touken Ranbu,
 * clan masks end at 31).
 * The game builds a card's clans in card_clan_list 0x140126490(card, list): the printed clan, plus the sum of its
 * "is also a <<clan>>" statuses (kind 209) as a 2nd entry. Clan filters (record_filter_pairs case 16), the select checks
 * (0x140116700) and the same-clan qualifier (0x14011e8a7) all read it, for a card in any zone.
 * Hook: after the game's list, a TD01 card (ids 27901-27920) with one entry gets 28 as its 2nd entry, the slot a 209
 * status uses (the game writes it for any card, so every caller's list has room for 2).
 * shortcut: a TD01 card that also has a 209 status keeps the game's list (no Tetsugai while it lasts); upgrade if a deck
 * mixes Kaleb's cards with "is also a <<clan>>" givers.
 * Inert without Kaleb's cards (his DLC off or not installed). vgsim: engine.py extra_clans (KALEB_CLAN_MARK).
 *
 * Filter 931 "the card's printed clan is not V" (next to gc1.c's 930 NOT race V): Kaleb's "with a different clan than this
 * unit" with V = that card's own printed clan, so no source card is needed (005 Kagero 8, 010 Nova Grappler 13, 017 Dark
 * Irregulars 17). The printed clan = master +0x2C through card_clan_of 0x140276a80 (the first entry of card_clan_list), so
 * Tetsugai and "is also" clans never count; a clanless card (0) passes any V != 0. Trigger / history filters (recpair),
 * select / condition / 918 selectors (pairbuild -> criteval), as 909 / 930. vgsim: interp.filter_ok 931 (KALEB_931_MARK). */
#define KALEB_TETSUGAI 28
#define KALEB_TD01_LO 27901u
#define KALEB_TD01_HI 27920u

typedef uint8_t (*KcClanListFn)(void *card, void *list);
static KcClanListFn kc_clan_list_orig;

static int kaleb_is_tetsugai(uint32_t id)
{
    id &= 0x7FFFFFFFu;
    return id >= KALEB_TD01_LO && id <= KALEB_TD01_HI;
}

/* list +0xC = count (int32), +0x18 = entries (int32 *) */
static void kc_add_tetsugai(uint32_t id, int32_t *count, int32_t *data)
{
    if (kaleb_is_tetsugai(id) && count && data && *count == 1 && data[0] != KALEB_TETSUGAI)
        data[(*count)++] = KALEB_TETSUGAI;
}

static uint8_t kc_clan_list_hook(void *card, void *list)
{
    uint8_t r = kc_clan_list_orig(card, list);
    GUARDED("kaleb tetsugai clan",
            if (r && card && list)
                kc_add_tetsugai(*(const uint32_t *)((uint8_t *)card + 0x18), (int32_t *)((uint8_t *)list + 0xC),
                                *(int32_t **)((uint8_t *)list + 0x18)));
    return r;
}

#define KALEB_FILTER_NOT_CLAN 931
typedef int32_t (*KcClanOfFn)(const void *id_ref);
static KcClanOfFn kc_clan_of;                       /* card_clan_of 0x140276a80 (self test: a fake) */

static uint8_t kaleb_not_clan(void *card, int32_t value)
{
    uint8_t r = 0;
    GUARDED("kaleb filter 931", if (card && kc_clan_of) r = (uint8_t)(kc_clan_of((uint8_t *)card + 0x18) != value));
    return r;
}

/* Forerunner for <<Tetsugai>> (user 2026-12-10 in game: Ino rode the starter Sora 004, no call): the ride code fires event
 * 330 only when card_clan_of(new VG) == card_clan_of(old VG [act+0x278]) (0x14033B0C0-0x14033B0E8, printed clans only).
 * Mid hook at 0x14033B0C0, right where the author's exfmt.c Forerunner hook (0x14033B0AD) resumes: the same two lookups,
 * and two TD01 cards (both <<Tetsugai>>) also count as the same clan. Always resumes (the stolen calls never run):
 * 0x14033B0EA = fire 330, 0x14033B117 = skip. vgsim: engine.py (KALEB_FORERUNNER_MARK). */
static int g_kaleb_fore_ok;

static int kaleb_fore_same(const uint8_t *new_card, const uint8_t *old_card)
{
    uint32_t a = *(const uint32_t *)(new_card + 0x18), b = *(const uint32_t *)(old_card + 0x18);
    return kc_clan_of(new_card + 0x18) == kc_clan_of(old_card + 0x18) || (kaleb_is_tetsugai(a) && kaleb_is_tetsugai(b));
}

static void kaleb_fore_cb(Regs *r)
{
    int go = 0;
    GUARDED("kaleb forerunner", {
        const uint8_t *nc = *(const uint8_t *const *)r->r15, *oc = *(const uint8_t *const *)((const uint8_t *)r->rdi + 0x278);
        r->rbx = (uint32_t)kc_clan_of(nc + 0x18);        /* as the skipped code leaves ebx / eax */
        r->rax = (uint32_t)kc_clan_of(oc + 0x18);
        go = kaleb_fore_same(nc, oc);
    });
    r->resume = (uint64_t)RVA(go ? 0x14033b0ea : 0x14033b117);
}

/* Number 2794 (GS-TD01/001 #0 "+2000 for each of your <<Tetsugai>> units with one or more different clans from each other"):
 * 2000 x the number of different PRINTED clans among your <<Tetsugai>> units (VC + RC = positions 1-6, unit_at as
 * markers.c reads them). Player = ctx + 4 (as kaleb_points.c). vgsim: interp number 2794 (KALEB_SOUL_MARK). */
typedef uint8_t *(*KcUnitAtFn)(uint16_t player, uint16_t pos);
static KcUnitAtFn kc_unit_at;                       /* unit_at (install); the self test swaps in a fake */

static int kaleb_tetsugai_clans(uint16_t player)
{
    int32_t seen[6];
    int n = 0, k;
    uint16_t pos;
    for (pos = 1; kc_unit_at && pos <= 6; pos++) {
        uint8_t *rec = kc_unit_at(player, pos), *live = rec ? (uint8_t *)LIVE(rec) : NULL;
        int32_t c;
        if (!live || !kaleb_is_tetsugai(FC_ID(live))) continue;
        c = kc_clan_of(live + 0x18);
        for (k = 0; k < n && seen[k] != c; k++) {}
        if (k == n) seen[n++] = c;
    }
    return n;
}

static int kaleb_clan_number(void *ctx)
{
    int n = 0;
    GUARDED("kaleb number 2794", n = ctx ? 2000 * kaleb_tetsugai_clans((uint16_t)(*(uint16_t *)((uint8_t *)ctx + 4) & 1)) : 0);
    return n;
}

/* Filter 932 (GS-TD02/003 #0 "choose one of your opponent's rear-guards with the lowest [Power]"): the card's power is <= the
 * power of every unit on its owner's RCs (positions 2-6; ties pass). card_power as gbt01.c's 903. Recpair / pairbuild ->
 * criteval paths as 931. vgsim: interp.filter_ok 932 (KALEB_LOWEST_MARK). */
#define KALEB_FILTER_LOWEST 932

static uint8_t kaleb_lowest(void *card)
{
    uint8_t r = 0;
    GUARDED("kaleb filter 932", {
        if (card && card_power && kc_unit_at) {
            int32_t mine = card_power(card);
            uint16_t pos, p = (uint16_t)(FC_PLAYER(card) & 1);
            r = 1;
            for (pos = 2; pos <= 6; pos++) {
                uint8_t *rec = kc_unit_at(p, pos), *live = rec ? (uint8_t *)LIVE(rec) : NULL;
                if (live && live != card && card_power(live) < mine) r = 0;
            }
        }
    });
    return r;
}

/* GS-TD01/017 #1 "If you put two cards with one or more different clans than each other [into your soul], draw": a soul log
 * per player. Action 2793 (the row's first step) clears it; event 427 (a card is put into your soul by an effect, any phase:
 * put_soul_events fires it right after 281 (0x1403359B8) through fire_event_source, so fire_src_hook calls kaleb_soul_event; 281 is main
 * phase only) adds the card's clans (printed
 * clan + Tetsugai for a TD01 card); condition 2793 = `count` or more logged cards whose clans are not all the same.
 * vgsim: engine.py kaleb_soul / interp 2793 (KALEB_SOUL_MARK). */
static int32_t ks_soul[2][8];
static int ks_soul_n[2];

static void kaleb_soul_reset(uint16_t player) { ks_soul_n[player & 1] = 0; }

static void kaleb_soul_event(uint8_t *rec)
{
    uint8_t *live = rec ? (uint8_t *)LIVE(rec) : NULL;
    uint16_t p;
    if (!live || !kc_clan_of) return;
    p = (uint16_t)(FC_PLAYER(live) & 1);
    if (ks_soul_n[p] < 8)
        ks_soul[p][ks_soul_n[p]++] = kc_clan_of(live + 0x18) | (kaleb_is_tetsugai(FC_ID(live)) ? 0x100 : 0);
}

static uint8_t kaleb_soul_condition(void *ctx, int count, uint16_t cmp)
{
    uint8_t r = 0;
    (void)cmp;
    GUARDED("kaleb condition 2793", {
        uint16_t p = (uint16_t)(ctx ? *(uint16_t *)((uint8_t *)ctx + 4) & 1 : 0);
        int i, n = ks_soul_n[p], diff = 0;
        for (i = 1; i < n; i++)
            if (ks_soul[p][i] != ks_soul[p][0]) diff = 1;
        r = (uint8_t)(ctx && n >= count && diff);
    });
    return r;
}

/* Condition 2794 (GS-TD01/020 "if you have three or more units with one or more different clans from each other"): `count`
 * or more of your units (VC + RC, positions 1-6) whose clans differ from each other = distinct keys, key = the printed clan
 * + Tetsugai for a TD01 card (the soul log's key: Sora (Gold Paladin + Tetsugai) and a retail Gold Paladin differ). vgsim:
 * interp condition 2794 (KALEB_GORDER_MARK). */
static int kaleb_unit_clans(uint16_t player)
{
    int32_t seen[6];
    int n = 0, k;
    uint16_t pos;
    for (pos = 1; kc_unit_at && kc_clan_of && pos <= 6; pos++) {
        uint8_t *rec = kc_unit_at(player, pos), *live = rec ? (uint8_t *)LIVE(rec) : NULL;
        int32_t c;
        if (!live) continue;
        c = kc_clan_of(live + 0x18) | (kaleb_is_tetsugai(FC_ID(live)) ? 0x100 : 0);
        for (k = 0; k < n && seen[k] != c; k++) {}
        if (k == n) seen[n++] = c;
    }
    return n;
}

static uint8_t kaleb_clans_condition(void *ctx, int count, uint16_t cmp)
{
    uint8_t r = 0;
    (void)cmp;
    GUARDED("kaleb condition 2794", r = (uint8_t)(ctx && kaleb_unit_clans((uint16_t)(*(uint16_t *)((uint8_t *)ctx + 4) & 1)) >= count));
    return r;
}

/* ---- G Orders (piece G, 2026-12-11): GS-TD01/020 Evocation Of Memories 27920, GS-TD02/020 Counter Sweep 27940 ----------
 * Kaleb: a G Order starts face down in the G zone (counts toward the 16: type 22, so the deck builder and the G zone take it;
 * it has no Stride / G guardian row, so neither list offers it), is released when both fighters' vanguards are grade 3 or
 * greater, one G Order a turn, and it is NOT a unit: face up it does not count for Generation Break.
 * Rows: TD01/020 #1 = CONT circle 24 (face down in the G zone) -> action 363 gives your vanguard hidden ACT #2 (as our G-BT06/103
 * / G-BT04/035 give ACTs to other units); TD02/020 #1 = AUTO circle 24 on event 476 (the G zone hears it, event_core_walk).
 * 2026-12-12 Kaleb's report ("G Orders should go to drop after use"): action 2796 below; each G Order row's last effect.
 * shortcut: "when a G Order would be put into your deck, it is put into your G zone face up instead" is not built: no card of
 * the two decks puts a drop card into the deck (with its home cleared it would go to the deck). Upgrade if a deck card ever does.
 *   condition 2795  a G Order is released for this player: both vanguards grade 3 or greater (card_grade, as dl_fire_for_mate)
 *                   and no G Order played by this player this turn.
 *   action 2795     this player played a G Order this turn (each G Order row's first effect).
 *   GB              gc1_gb_hook: extra -= kaleb_gorder_gb (the game's count 0x140169670 takes every face-up kind-4 card of the
 *                   G zone), whatever turned them face up (also 017 / 018's unfiltered G zone flip cost).
 * vgsim: engine.py KALEB_GORDER / kaleb_gorder_* (KALEB_GORDER_MARK).
 * 2026-12-12 Kaleb report (Counter Sweep listed in the G GUARDIAN pick): gunits.c took every G zone card without a Stride row
 * for a G guardian; kaleb_files makes its offer (gb_available), pick (gp_candidates) and voice line skip kaleb_is_gorder. */
static int kaleb_is_gorder(uint32_t id) { id &= 0x7FFFFFFFu; return id == 27920u || id == 27940u; }

typedef uint8_t *(*KgZoneListFn)(void *fighter, int zone);
typedef uint8_t (*KgFaceUpFn)(void *card);
static KgZoneListFn kg_zone_list;                   /* 0x140133b60 (gc1_regarded_gunits' zone list); the self test fakes it */
static KgFaceUpFn kg_face_up;                       /* 0x1401184f0 */

static int kaleb_gorder_gb(void *fighter)
{
    uint8_t *list;
    void **cards;
    int i, n, k = 0;
    if (!fighter || !kg_zone_list || !kg_face_up || !(list = kg_zone_list(fighter, 0x12))) return 0;
    n = *(int32_t *)(list + 0xC);
    cards = *(void ***)(list + 0x18);
    for (i = 0; cards && i < n && i < 64; i++)
        if (cards[i] && kaleb_is_gorder(FC_ID(cards[i])) && kg_face_up(cards[i])) k++;
    return k;
}

/* ---- action 2796 (2026-12-12): put the targets into the drop zone, a played G Order too --------------------------------------
 * The game's action 20 (effect_put_drop 0x1402fd660) is zone-generic (a G zone card goes to FightActPutDrop), but a card goes to
 * its HOME (live +0x24, ePosition 0x12 for G deck cards) instead of the drop in three places: FightActPutDrop state 2
 * (0x140334480: home & 0xFFEF == 0 -> drop 0xB), card_valid_in_zone 0x1401181e0 (a kind-4 card off VC / RC / GC is valid only
 * at home) and the UpdateContAbility sweep 0x140327f20 (FightActAppendReturn). So 2796 first clears the home of the player's
 * FACE-UP G Orders in the G zone (the one just played: its cost turned it face up), then runs the game's action 20 on a copy
 * of the entry (as gc1.c's 946 runs 207). A home-less card is valid anywhere: one still face up in the G zone stays there.
 * Exe research 2026-12-12 (scratchpad exe_research). shortcut: also unhomes a G Order another cost turned face up (017 / 018's
 * unfiltered G zone flip); harmless unless it is later put into the deck (no card of the two decks does). */
#define KG_HOME(live)  (*(uint16_t *)((uint8_t *)(live) + 0x24))
#define KG_EFF_SIZE    0x8C                          /* = geb01.c GEB_EFF_SIZE */
static uint8_t kg_effs[4][KG_EFF_SIZE];
static int kg_eff_next;

static int kaleb_gorder_unhome(void *fighter)
{
    uint8_t *list;
    void **cards;
    int i, n, k = 0;
    if (!fighter || !kg_zone_list || !kg_face_up || !(list = kg_zone_list(fighter, 0x12))) return 0;
    n = *(int32_t *)(list + 0xC);
    cards = *(void ***)(list + 0x18);
    for (i = 0; cards && i < n && i < 64; i++)
        if (cards[i] && kaleb_is_gorder(FC_ID(cards[i])) && kg_face_up(cards[i]) && KG_HOME(cards[i]) == 0x12) {
            KG_HOME(cards[i]) = 0;
            k++;
        }
    return k;
}

static void *kaleb_gorder_drop_effect(void *x, uint16_t a, uint16_t b, void *c, void *row, uint8_t *eff, uint8_t *targets, void *addl)
{
    void *act = NULL;
    GUARDED("kaleb action 2796", {
        uint8_t *g = game();
        if (eff_orig && g && fighter_of) {
            uint8_t *copy = kg_effs[kg_eff_next++ % 4];
            int n = kaleb_gorder_unhome(fighter_of(g + ((a & 1) + 0x1C) * 0x38));
            memcpy(copy, eff, KG_EFF_SIZE);
            *(int16_t *)(copy + 0x68) = 20;
            act = eff_orig(x, a, b, c, row, copy, targets, addl);
            elog("kaleb action 2796: player %u, %d G Order(s) unhomed, the game's action 20 -> act %p", a & 1, n, act);
        }
    })
    return act;
}

static int (*kg_vg3_fn)(uint16_t player);           /* NULL = the game's vanguard; the self test swaps in a fake */
static uint8_t *kg_game;
static int32_t kg_turn[2] = {-1, -1}, kg_last;

static int kg_vg3(uint16_t player)
{
    uint8_t *vr, *v;
    if (kg_vg3_fn) return kg_vg3_fn(player);
    vr = vanguard_record(player);
    v = vr ? (uint8_t *)LIVE(vr) : NULL;
    return v && card_grade && grade_value && card_grade(v) >= grade_value(3);
}

/* shortcut: reset when the FightMgr changes or the turn number goes back (as kaleb_points.c's kp_fresh) */
static void kg_fresh(void)
{
    uint8_t *g = game();
    int32_t t = turn_no();
    if (g != kg_game || t < kg_last) { kg_turn[0] = kg_turn[1] = -1; kg_game = g; }
    kg_last = t;
}

static uint8_t kaleb_gorder_condition(void *ctx)
{
    uint8_t r = 0;
    GUARDED("kaleb condition 2795", {
        uint16_t p = (uint16_t)(ctx ? *(uint16_t *)((uint8_t *)ctx + 4) & 1 : 0);
        kg_fresh();
        r = (uint8_t)(ctx && kg_turn[p] != turn_no() && kg_vg3(0) && kg_vg3(1));
    });
    return r;
}

static void kaleb_gorder_mark(uint16_t player)
{
    kg_fresh();
    kg_turn[player & 1] = turn_no();
    elog("kaleb: player %u played a G Order (turn %d)", player & 1, turn_no());
}

static int kg_t_vg3_yes(uint16_t player) { (void)player; return 1; }
static int kg_t_vg3_opp_g2(uint16_t player) { return player == 0; }
static uint8_t kg_t_gz_live[3][0x60], kg_t_gz_list[0x20];
static void *kg_t_gz_cards[3];
static uint8_t *kg_t_zone_list(void *f, int zone) { (void)f; return zone == 0x12 ? kg_t_gz_list : NULL; }
static uint8_t kg_t_face_up(void *card) { return (uint8_t)(card != kg_t_gz_cards[2]); }   /* the 3rd card is face down */

static int32_t kc_fake_clan_of(const void *id_ref)
{
    uint32_t id = *(const uint32_t *)id_ref & 0x7FFFFFFFu;
    return id == 27905 ? 8 : id == 27910 || id == 27908 ? 13 : id == 1 ? 0 : 6;
}

static uint8_t *kc_fake_recs[7];                     /* self test: player 0's units by position (1 = VC, 2-6 = RC) */
static int32_t kc_fake_power(void *card)          /* self test: 27910 / 27904 5000, 27908 7000, 2000 9000, 27905 11000 */
{
    uint32_t id = FC_ID(card);
    return id == 27910 || id == 27904 ? 5000 : id == 27908 ? 7000 : id == 2000 ? 9000 : 11000;
}

static uint8_t *kc_fake_unit_at(uint16_t player, uint16_t pos) { return player == 0 && pos <= 6 ? kc_fake_recs[pos] : NULL; }

static void self_test_kaleb_clan(void)
{
    int32_t data[2] = {6, 0}, n = 1;
    kc_add_tetsugai(27901, &n, data);
    CHECK(n == 2 && data[0] == 6 && data[1] == 28, "kaleb: a TD01 card is also Tetsugai (28)");
    data[0] = 8; data[1] = 0; n = 1;
    kc_add_tetsugai(27921, &n, data);
    CHECK(n == 1 && data[1] == 0, "kaleb: a TD02 card (27921) stays one clan");
    data[0] = 6; data[1] = 15; n = 2;
    kc_add_tetsugai(27905, &n, data);
    CHECK(n == 2 && data[1] == 15, "kaleb: a TD01 card with a 209 status keeps the game's list");
    data[0] = 17; data[1] = 0; n = 1;
    kc_add_tetsugai(0x80000000u | 27920u, &n, data);
    CHECK(n == 2 && data[1] == 28 && !kaleb_is_tetsugai(27900) && !kaleb_is_tetsugai(27921),
          "kaleb: the id's top bit is ignored, 27901-27920 only");
    {
        KcClanOfFn real = kc_clan_of;
        uint8_t card[0x20] = {0};
        kc_clan_of = kc_fake_clan_of;
        *(uint32_t *)(card + 0x18) = 27905;               /* Tetsuga Royal Arms, Kagero */
        CHECK(kaleb_not_clan(card, 8) == 0 && kaleb_not_clan(card, 13) == 1, "kaleb: filter 931 NOT printed clan V");
        *(uint32_t *)(card + 0x18) = 1;                   /* a clanless card */
        CHECK(kaleb_not_clan(card, 8) == 1 && kaleb_not_clan(card, 0) == 0 && kaleb_not_clan(NULL, 8) == 0,
              "kaleb: 931 - a clanless card is not Kagero; no card -> 0");
        {
            uint8_t nc[0x20] = {0}, oc[0x20] = {0}, act[0x280] = {0};
            uint8_t *slot = nc;
            Regs rg;
            memset(&rg, 0, sizeof rg);
            rg.r15 = (uint64_t)&slot; rg.rdi = (uint64_t)act;
            *(uint8_t **)(act + 0x278) = oc;
            *(uint32_t *)(nc + 0x18) = 27910; *(uint32_t *)(oc + 0x18) = 27904;   /* Ino (Nova Grappler) rides Sora (Gold Paladin) */
            kaleb_fore_cb(&rg);
            CHECK(rg.resume == (uint64_t)RVA(0x14033b0ea) && rg.rbx == 13 && rg.rax == 6,
                  "kaleb: Forerunner - a Tetsugai rides a Tetsugai of another printed clan: event 330");
            *(uint32_t *)(oc + 0x18) = 2000;                                      /* a retail Gold Paladin */
            kaleb_fore_cb(&rg);
            CHECK(rg.resume == (uint64_t)RVA(0x14033b117), "kaleb: Forerunner - Ino rides a retail Gold Paladin: no 330");
            *(uint32_t *)(nc + 0x18) = 2001;                                      /* retail Gold Paladin rides Sora */
            *(uint32_t *)(oc + 0x18) = 27904;
            kaleb_fore_cb(&rg);
            CHECK(rg.resume == (uint64_t)RVA(0x14033b0ea), "kaleb: Forerunner - the same printed clan as before");
            CHECK(g_kaleb_fore_ok, "kaleb: Forerunner hook installed at 0x14033B0C0");
        }
        {   /* number 2794 + the soul log (condition / action 2793) */
            static uint8_t cards[6][0x60], recs[6][0xE0];
            static const uint32_t ids[6] = {27901, 27910, 27908, 27904, 2000, 27905};   /* GP, Nova, Nova, GP, retail GP, Kagero */
            KcUnitAtFn real_at = kc_unit_at;
            uint8_t ctx[8] = {0};
            int i;
            for (i = 0; i < 6; i++) {
                memset(cards[i], 0, sizeof cards[i]);
                *(uint32_t *)(cards[i] + 0x18) = ids[i];
                *(void **)(recs[i] + 0xD0) = cards[i];
                kc_fake_recs[i + 1] = recs[i];
            }
            kc_unit_at = kc_fake_unit_at;
            CHECK(kaleb_clan_number(ctx) == 6000, "kaleb: number 2794 - Tetsugai units of GP / Nova / Kagero (+ a retail GP) = 3 clans x 2000");
            {
                PowerFn p0 = card_power;
                card_power = kc_fake_power;
                CHECK(kaleb_lowest(cards[1]) == 1 && kaleb_lowest(cards[3]) == 1 && kaleb_lowest(cards[2]) == 0 &&
                      kaleb_lowest(cards[5]) == 0 && kaleb_lowest(NULL) == 0,
                      "kaleb: filter 932 - the lowest power among its owner's rear-guards (ties pass)");
                card_power = p0;
            }
            kc_unit_at = real_at;
            kaleb_soul_reset(0);
            kaleb_soul_event(recs[1]); kaleb_soul_event(recs[2]);               /* Nova + Nova */
            CHECK(!kaleb_soul_condition(ctx, 2, 1), "kaleb: condition 2793 - two cards of one clan: no");
            kaleb_soul_reset(0);
            kaleb_soul_event(recs[0]); kaleb_soul_event(recs[1]);               /* Gold Paladin + Nova Grappler */
            CHECK(kaleb_soul_condition(ctx, 2, 1) && !kaleb_soul_condition(ctx, 3, 1),
                  "kaleb: condition 2793 - two cards of different clans: yes (and not three)");
            kaleb_soul_reset(0);
            kaleb_soul_event(recs[0]); kaleb_soul_event(recs[4]);               /* Sora (GP + Tetsugai) + a retail GP */
            CHECK(kaleb_soul_condition(ctx, 2, 1), "kaleb: condition 2793 - Tetsugai counts as a different clan");
            kaleb_soul_reset(0);
            CHECK(!kaleb_soul_condition(ctx, 2, 1), "kaleb: action 2793 clears the soul log");
            kc_unit_at = kc_fake_unit_at;   /* units: Sora GP, Ino Nova, Nova, Sora GP, retail GP, Kagero = GP+T, Nova+T, GP, Kagero+T */
            CHECK(kaleb_clans_condition(ctx, 4, 1) && !kaleb_clans_condition(ctx, 5, 1) && !kaleb_clans_condition(NULL, 1, 1),
                  "kaleb: condition 2794 - units with different clans (a retail Gold Paladin differs from a Tetsugai one)");
            kc_unit_at = real_at;
        }
        {   /* G Orders: condition / action 2795 (release + one a turn), the GB count */
            uint8_t ctx[8] = {0};
            int (*v0)(uint16_t) = kg_vg3_fn;
            KgZoneListFn z0 = kg_zone_list; KgFaceUpFn u0 = kg_face_up;
            static uint8_t fighter[8];
            int i;
            kg_game = NULL; kg_fresh(); kg_turn[0] = kg_turn[1] = -1;
            kg_vg3_fn = kg_t_vg3_opp_g2;
            CHECK(!kaleb_gorder_condition(ctx), "kaleb: condition 2795 - not released while the opponent's vanguard is grade 2");
            kg_vg3_fn = kg_t_vg3_yes;
            CHECK(kaleb_gorder_condition(ctx), "kaleb: condition 2795 - both vanguards grade 3: released");
            kaleb_gorder_mark(0);
            *(uint16_t *)(ctx + 4) = 1;
            CHECK(kaleb_gorder_condition(ctx), "kaleb: action 2795 - player 0's G Order leaves player 1 free");
            *(uint16_t *)(ctx + 4) = 0;
            CHECK(!kaleb_gorder_condition(ctx), "kaleb: action 2795 - one G Order a turn");
            kg_turn[0] = turn_no() - 1;
            CHECK(kaleb_gorder_condition(ctx), "kaleb: condition 2795 - a G Order played last turn does not count");
            kg_vg3_fn = v0;
            kg_turn[0] = kg_turn[1] = -1;
            for (i = 0; i < 3; i++) { memset(kg_t_gz_live[i], 0, sizeof kg_t_gz_live[i]); kg_t_gz_cards[i] = kg_t_gz_live[i]; }
            *(uint32_t *)(kg_t_gz_live[0] + 0x18) = 27940u;                       /* face up G Order: does not count */
            *(uint32_t *)(kg_t_gz_live[1] + 0x18) = 27917u;                       /* face up G unit (Stride): counts */
            *(uint32_t *)(kg_t_gz_live[2] + 0x18) = 0x80000000u | 27920u;         /* face down G Order */
            *(int32_t *)(kg_t_gz_list + 0xC) = 3; *(void ***)(kg_t_gz_list + 0x18) = kg_t_gz_cards;
            kg_zone_list = kg_t_zone_list; kg_face_up = kg_t_face_up;
            CHECK(kaleb_gorder_gb(fighter) == 1 && kaleb_gorder_gb(NULL) == 0,
                  "kaleb: a face-up G Order does not count for Generation Break (gc1_gb_hook extra -= 1)");
            CHECK(kaleb_is_gorder(27920u) && kaleb_is_gorder(27940u | 0x80000000u) && !kaleb_is_gorder(27919u) &&
                  !kaleb_is_gorder(27939u), "kaleb: G Orders are not G guardians (gunits.c skips 27920 / 27940, keeps 27919 / 27939)");
            for (i = 0; i < 3; i++) KG_HOME(kg_t_gz_live[i]) = 0x12;
            CHECK(kaleb_gorder_unhome(fighter) == 1 && KG_HOME(kg_t_gz_live[0]) == 0 && KG_HOME(kg_t_gz_live[1]) == 0x12 &&
                  KG_HOME(kg_t_gz_live[2]) == 0x12 && kaleb_gorder_unhome(NULL) == 0,
                  "kaleb: action 2796 unhomes only the face-up G Order (then the game's action 20 keeps it in the drop)");
            kg_zone_list = z0; kg_face_up = u0;
        }
        kc_clan_of = real;
    }
}

static void install_kaleb_clan(void)
{
    static const uint8_t list_bytes[] = {0x48, 0x89, 0x5c, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10,
                                         0x48, 0x89, 0x7c, 0x24, 0x18};   /* mov [rsp+8],rbx / [rsp+0x10],rsi / [rsp+0x18],rdi */
    static const uint8_t fore_bytes[] = {0x49, 0x8b, 0x0f, 0xe8, 0x78, 0xb4, 0xdd, 0xff,    /* mov rcx,[r15]; call card_id_ref */
                                         0x48, 0x8b, 0xc8, 0xe8, 0xb0, 0xb9, 0xf3, 0xff};   /* mov rcx,rax; call card_clan_of */
    kc_clan_of = (KcClanOfFn)RVA(0x140276a80);
    kc_unit_at = unit_at;
    kg_zone_list = (KgZoneListFn)RVA(0x140133b60);
    kg_face_up = (KgFaceUpFn)RVA(0x1401184f0);
    kc_clan_list_orig = (KcClanListFn)hook("kaleb tetsugai clan", RVA(0x140126490), list_bytes, sizeof list_bytes,
                                           (void *)kc_clan_list_hook);
    g_kaleb_fore_ok = mid_hook("kaleb: Forerunner same clan (Tetsugai)", RVA(0x14033b0c0), fore_bytes, sizeof fore_bytes,
                               kaleb_fore_cb);
}
