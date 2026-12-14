/* ---- ours 2026-12-03 (tester add-on by Tristen): custom SUB sleeves (csleevesub.c) --------------------------------------
 * #included from vgdd2_engine.c right after csleeve.c (the author's since DZ-BT13.3.0 = our PR 20). Uses its pictures
 * (g_cs, cs_count, cs_base, cs_index), its picture path / texture / owned / name hooks, its cs_sw_do, cs_calls, and
 * egalt.c's picks file (EgPick.ss, " ss=" added by make_addon_engine.py), list switches (eg_sw_route -> css_sw for list 2),
 * eg_record and eg_near_hook.
 *
 * CHANGE ACCESSORIES > Sub Sleeves = list 2. The game shows it for Standard decks only; 2026-12-04 a vintage deck gets the tab
 * too (css_vs below: its G zone card backs read the same +0x148 in fights, gunits.c G zone). The deck record's sub sleeve is
 * +0x148 (getter 0x140190530 = a folded `mov eax,[rcx+0x148]; ret`, setter 0x1402d04b0).
 * Also here (2026-12-04): picks follow a deck the game saves with a new +0x1F0 stamp (css_carry: egalt's picks file keys).
 * The custom_sleeves\*.png pictures are the last entries of list 2 too, with the SAME fake ids as in Main Sleeves: one
 * picture = one id = one texture in the supply cache (keyed (bank, id)), so nothing clashes. The pick is egalt's " ss=<file>"
 * (Main Sleeves stays " sl=<file>"), never the deck record: the save and the online deck message keep the real sleeve.
 *   - list 2: count (case 1-2 shared, supply kind 4) + build (case 1-2 shared) = csleeve.c's cs_sw_do; select (case 2
 *     0x1401c9a02) stores ss and skips the game's setter; grid / detail case 2 jump into case 1's bank-4 code; owned
 *     0x1401c8f50 is the shared case 1-2 body csleeve.c hooks; the preview name is the shared ui_text(0x90, 4, id) call.
 *   - the +0x148 reads answered with the pick: preview 0x1401cb68a, SETTING UP strip 0x1401ccbd1 (drawn for Standard
 *     decks only), check mark 0x1401cd43e; fights: card backs 0x14033ee26 (card model setup 0x14033ebc0, zones 0x10 ride
 *     deck / 0x12 G zone), only for MY fighter (thinker type +0x10C = 0 User), like csleeve.c's main sleeve.
 *   - NOT touched: 0x1400f9a92 / 0x140107e61 / 0x1401082d4 (fight UI cut-in objects, not deck records: the getter is a
 *     folded +0x148 read), deck_accessory_pick 0x1401c99b9 / 0x1401c9a23 (the Main / Sub swap), deckinfo 0x140285c7c and
 *     0x14025740a / 0x140257549 (room / fight-setting screens), the sleeve name text 0x14037b95c. */

#define CSS_GETTER      0x140190530ull     /* deck record -> sub sleeve (+0x148) */

static int g_css_on, g_css_fight_on;
static int g_css_fight_logs[2];

/* the custom picture this deck shows as its sub sleeve, -1 none */
static int css_pick_of(const uint8_t *rec)
{
    char key[28];
    const EgPick *p;
    int i;
    if (!rec || cs_count() <= 0) return -1;
    eg_deck_key(rec, key);
    if ((p = eg_pick(key, 0)) == NULL || !p->ss[0]) return -1;
    for (i = 0; i < g_cs_n; i++)
        if (strcmp(g_cs[i].u8, p->ss) == 0) return i;
    return -1;
}

static void css_set_pick(const uint8_t *rec, int k)   /* k -1 = back to the deck's real sub sleeve */
{
    char key[28];
    EgPick *p;
    eg_deck_key(rec, key);
    if ((p = eg_pick(key, k >= 0)) == NULL) return;
    if (k < 0 && !p->ss[0]) return;
    snprintf(p->ss, sizeof p->ss, "%s", k >= 0 ? g_cs[k].u8 : "");
    eg_picks_save();
    elog("csleeve: deck %s sub sleeve -> %s", key, k >= 0 ? g_cs[k].u8 : "its real sub sleeve");
}

static int32_t css_screen(const uint8_t *rec)
{
    int32_t id = *(const int32_t *)(rec + 0x148);
    int k = css_pick_of(rec);
    return k >= 0 ? cs_base() + k : id;
}

/* in a fight, only for my fighter (rec = fighter + 0x118; fighter +0x10C thinker type 0 = User, +0x108 side) */
static int32_t css_fight(const uint8_t *rec)
{
    int32_t id = *(const int32_t *)(rec + 0x148), type = *(const int32_t *)(rec - 0x118 + 0x10C);
    int k = type == 0 ? css_pick_of(rec) : -1, side = *(const int32_t *)(rec - 0x118 + 0x108) & 1;
    if (g_css_fight_logs[side] < 3) {
        char key[28];
        g_css_fight_logs[side]++;
        eg_deck_key(rec, key);
        elog("csleeve: fight ride deck / G zone back, side %d (thinker %d), deck %s: sub sleeve %d -> %d%s", side, type, key, id,
             k >= 0 ? cs_base() + k : id, k >= 0 ? " (custom)" : "");
    }
    return k >= 0 ? cs_base() + k : id;
}

/* ---- CHANGE ACCESSORIES list 2 (egalt's switch hooks route v == 2 here) ----------------------------------------------------- */
static int css_sw_do(Regs *r, int sw)
{
    const uint8_t *obj;
    int k;
    if (cs_count() <= 0) return 0;                 /* no pictures: the game's list (and no table read: egalt's self test) */
    switch (sw) {
    case EG_SW_COUNT:     /* the game's count / build cases are shared by lists 1 and 2 */
    case EG_SW_BUILD:
        return cs_sw_do(r, sw);
    case EG_SW_SELECT:    /* rdi screen, r14 = row * 3 */
        obj = (const uint8_t *)r->rdi;
        if (cs_base() <= 0) return 0;
        k = cs_index(eg_record(obj, 2, (int64_t)r->r14));
        css_set_pick(obj + EG_DECK, k);
        if (k < 0) return 0;                       /* a real sleeve: the game sets it (and the custom pick is gone) */
        r->resume = (uint64_t)RVA(CS_SELECT_DONE);
        return 1;
    default:              /* grid / detail / preview / frame: the game's case 2 (the fake id draws through the cache) */
        return 0;
    }
}

static int css_sw(Regs *r, int sw)
{
    int done = 0;
    if (!g_css_on) return 0;
    GUARDED("csleeve sub list", done = css_sw_do(r, sw));
    return done;
}

/* the 4 sub sleeve reads: eax = the answer, then past the call */
static const uint64_t css_get_va[4] = {0x1401cb68aull, 0x1401ccbd1ull, 0x1401cd43eull, 0x14033ee26ull};
static void css_get_do(Regs *r, int i)
{
    const uint8_t *rec = (const uint8_t *)r->rcx;
    int32_t id = *(const int32_t *)(rec + 0x148);  /* the game reads it the same way */
    GUARDED("csleeve sub sleeve read", id = i < 3 ? css_screen(rec) : css_fight(rec));
    r->rax = (uint32_t)id;
    r->resume = (uint64_t)RVA(css_get_va[i] + 5);
}
#define CSS_GET_CB(n) static void css_get_cb##n(Regs *r) { css_get_do(r, n); }
CSS_GET_CB(0) CSS_GET_CB(1) CSS_GET_CB(2) CSS_GET_CB(3)
static const MidCb css_get_cb[4] = {css_get_cb0, css_get_cb1, css_get_cb2, css_get_cb3};

/* ---- picks follow a saved deck (user 2026-12-04: "they apply the new tokens and energy gens and there not applaying") -------
 * egalt's picks (Energy Generator, tokens, sl=, ss=) are keyed by the deck record's +0x1F0 stamp, and the game rewrites that
 * stamp with the save time (0x1402d04d0) when CHANGE ACCESSORIES closes with a real change (a sleeve, playmat ...) and on every
 * deck editor save: the picks stayed under the old key and the fight (the new stamp's key) found none. Testers' log
 * 2026-12-01: picks at 14:16 on deck ...0E0010002500, the deck re-saved 16:41:21, offline CPU fight 16:41:37 with no "made as
 * printing" line. At the three in-place stores (deck_slot_store(slots, slot, record) 0x1402cfcf0, slot record = slots + slot *
 * 0x258) the slot still holds the old record: its pick is COPIED to the new key (a deck-list copy keeps the stamp, so two decks
 * can share an entry: moving it would strip the other). Table full: the old entry is renamed instead. Picks orphaned before
 * this fix stay under their old key (pick once more).  0x1401c9c74 CHANGE ACCESSORIES closes, 0x14036c92a / 0x14036c97d
 * the deck editor saves. shortcut: a NEW deck the editor stores over a slot that held a deck with picks gets that deck's picks
 * (the game puts new decks in a free slot); upgrade if that shows up. */
#define CSS_STORE_FN    0x1402cfcf0ull
typedef uint8_t (*CssStoreFn)(void *slots, int32_t slot, const void *rec);
static CssStoreFn css_store_fn;     /* the self test swaps it */
static const uint64_t css_store_va[3] = {0x1401c9c74ull, 0x14036c92aull, 0x14036c97dull};
static int g_css_carry_on, g_css_carry_logs;

static void css_carry(const uint8_t *old, const uint8_t *rec)
{
    char ko[28], kn[28];
    EgPick *p, *q;
    eg_deck_key(old, ko);
    eg_deck_key(rec, kn);
    if (strcmp(ko, kn) == 0 || (p = eg_pick(ko, 0)) == NULL) return;
    if ((q = eg_pick(kn, 1)) == NULL) snprintf(p->key, sizeof p->key, "%s", kn);   /* table full: rename */
    else { memcpy(q, p, sizeof *q); snprintf(q->key, sizeof q->key, "%s", kn); }
    eg_picks_save();
    if (g_css_carry_logs++ < 20)
        elog("csleeve: deck saved with a new stamp, art picks %s -> %s (Energy Generator %u, %d token pick(s)%s%s)%s", ko, kn,
             p->eg & 0x7FFFFFFFu, p->nt, p->sl[0] ? ", sleeve " : "", p->sl, q ? "" : " (table full: moved)");
}

static void css_store_do(Regs *r, int i)
{
    uint8_t *slots = (uint8_t *)r->rcx;
    int32_t slot = (int32_t)r->rdx;
    const uint8_t *rec = (const uint8_t *)r->r8;
    if (slots && rec && slot >= 0 && slot < 0x10000) GUARDED("csleeve picks follow a saved deck", css_carry(slots + (size_t)slot * 0x258, rec));
    r->rax = css_store_fn(slots, slot, rec);
    r->resume = (uint64_t)RVA(css_store_va[i] + 5);
}
#define CSS_STORE_CB(n) static void css_store_cb##n(Regs *r) { css_store_do(r, n); }
CSS_STORE_CB(0) CSS_STORE_CB(1) CSS_STORE_CB(2)
static const MidCb css_store_cb[3] = {css_store_cb0, css_store_cb1, css_store_cb2};

/* ---- a Sub Sleeves tab for vintage decks (user 2026-12-04 via the commander: "they dont have the gzone yet so can we set it up
 * for when they do") -----------------------------------------------------------------------------------------------------------
 * The game gives a Premium / vintage deck (screen +0x4380 = 2) 7 tabs, tab k -> list k + (k >= 2): list 2 (Sub Sleeves) is
 * skipped, no ride deck. With our G pieces a vintage G deck has a G zone whose card backs read the same +0x148, and the fight
 * read 0x14033ee26 above answers it for any deck. So tab k = list k for every deck: the 9 inline copies of the mapping
 * (cmp dword [reg+0x4380],2 -> never equal), the label's (cmp [r13+0x4304],2 = the record's regulation), egalt's tab count /
 * eg_list_of and skins.c's Fighter list (g_acc_vsub, make_addon_engine.py hunks). Picks work like Standard: one of the game's
 * sub sleeves goes into record +0x148 through the game's own setter, a custom picture into ss=. Without a G zone nothing reads
 * it. Needs egalt's tab count (g_eg_tabs_on): the game's 7-tab count would hide list 7 (Fighter). The SETTING UP strip still
 * draws its sub sleeve slot for Standard decks only (0x1401ccb6f). */
typedef struct CssVs { uint64_t va; size_t len; uint8_t b[8]; } CssVs;
static const CssVs css_vs[10] = {
    {0x1401c82e5ull, 7, {0x83, 0xBB, 0x80, 0x43, 0x00, 0x00, 0x02}},     /* tab input (sub_1401c8150) */
    {0x1401c8d5dull, 7, {0x83, 0xB9, 0x80, 0x43, 0x00, 0x00, 0x02}},     /* the list of the tab (8 callers) */
    {0x1401c9622ull, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},     /* deck_accessory_pick x 7 */
    {0x1401c986bull, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},
    {0x1401c98b5ull, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},
    {0x1401c992full, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},
    {0x1401c995aull, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},
    {0x1401c9b67ull, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},
    {0x1401c9baaull, 7, {0x83, 0xBF, 0x80, 0x43, 0x00, 0x00, 0x02}},
    {0x1401cd81aull, 8, {0x41, 0x83, 0xBD, 0x04, 0x43, 0x00, 0x00, 0x02}}};   /* the tab label (sub_1401cd550) */
#define CSS_VS_NEVER    0x7F

static int install_vintage_sub_tab(void)
{
    uint8_t v = CSS_VS_NEVER;
    int i, ok = 1;
    if (!g_eg_tabs_on) return 0;
    for (i = 0; i < 10; i++) if (memcmp(RVA(css_vs[i].va), css_vs[i].b, css_vs[i].len) != 0) return 0;
    for (i = 0; i < 10; i++) ok &= eg_write(css_vs[i].va + css_vs[i].len - 1, &v, 1) != 0;
    g_acc_vsub = 1;   /* the patched compares never match: egalt / skins.c read tab k as list k too */
    return ok;
}

static void install_csleeve_sub(void)
{
    int i, s;
    css_store_fn = (CssStoreFn)RVA(CSS_STORE_FN);    /* picks follow a saved deck: Energy Generator / tokens too, pictures or not */
    /* DZ-BT13.3.3: his egalt.c (10.6.308, our PR 22) hooks the same 3 stores and copies the whole EgPick (ss= too): ours steps aside */
    for (s = !g_eg_carry_on, i = 0; s && i < 3; i++) s = cs_calls(css_store_va[i], CSS_STORE_FN);
    for (i = 0; s && i < 3; i++) s = eg_near_hook("csleeve picks follow a saved deck", css_store_va[i], RVA(css_store_va[i]), 5, css_store_cb[i]);
    g_css_carry_on = s;
    i = install_vintage_sub_tab();
    elog("csleeve: art picks follow a saved deck %s; vintage decks' Sub Sleeves tab %s", g_css_carry_on ? "on" : g_eg_carry_on ? "by egalt.c" : "OFF",
         i ? "on (tab k = list k for every deck)" : g_acc_vsub ? "OFF (a write failed: mixed)" : "OFF (the game's code is not as expected)");
    if (!g_cs_tex_on) { elog("csleeve: custom SUB sleeves OFF (csleeve.c pictures are off)"); return; }
    if (g_cs_screen_on) {        /* list 2 needs csleeve.c's owned + name hooks (shared with list 1) */
        for (s = 1, i = 0; s && i < 3; i++) s = cs_calls(css_get_va[i], CSS_GETTER);
        for (i = 0; s && i < 3; i++) s = eg_near_hook("csleeve sub screen read", css_get_va[i], RVA(css_get_va[i]), 5, css_get_cb[i]);
        g_css_on = s;
    }
    s = cs_calls(css_get_va[3], CSS_GETTER) && eg_near_hook("csleeve sub fight read", css_get_va[3], RVA(css_get_va[3]), 5, css_get_cb[3]);
    g_css_fight_on = s;
    elog("csleeve: custom SUB sleeves: CHANGE ACCESSORIES Sub Sleeves entries %s, fights %s", g_css_on ? "on" : "OFF",
         g_css_fight_on ? "on (ride deck / G zone backs, my fighter only)" : "OFF");
}

/* ---- self test (csleeve.c's fake pictures, picks and screen layout) ------------------------------------------------------------- */
static uint8_t *t_css_slots;
static const void *t_css_rec;
static int32_t t_css_slot;
static int t_css_calls;
static uint8_t t_css_store(void *slots, int32_t slot, const void *rec)
{
    t_css_slots = (uint8_t *)slots; t_css_slot = slot; t_css_rec = rec; t_css_calls++;
    return 1;
}

static void self_test_csleeve_carry(void)
{
    uint8_t *slots = (uint8_t *)calloc(2, 0x258), *rec = (uint8_t *)calloc(1, 0x258);
    CssStoreFn s0 = css_store_fn;
    const EgPick *p;
    char ka[28], kb[28], kc[28];
    Regs r;
    int i, all = 1;
    elog("self test: art picks follow a saved deck, vintage Sub Sleeves tab (csleevesub.c)");
    CHECK((g_css_carry_on || g_eg_carry_on) && RVA(css_store_va[0])[0] == 0xE9 && RVA(css_store_va[1])[0] == 0xE9 && RVA(css_store_va[2])[0] == 0xE9,
          "csleeve carry: the 3 deck stores hooked (CHANGE ACCESSORIES closes, deck editor saves x 2; ours or egalt.c's)");
    if (slots && rec) {
        g_eg_nosave = 1; g_eg_loaded = 1; g_eg_npicks = 0;
        memset(g_eg_picks, 0, sizeof g_eg_picks);   /* earlier tests' entries: the table-full case scans all of it */
        css_store_fn = t_css_store;
        slots[0x258 + 0x1F0] = 0xEA; slots[0x258 + 0x1F1] = 0x07; slots[0x258 + 0x1F6] = 0x10;    /* slot 1: stamp A */
        memcpy(rec, slots + 0x258, 0x258);
        rec[0x1F6] = 0x11;                                                                          /* saved as stamp B */
        eg_deck_key(slots + 0x258, ka); eg_deck_key(rec, kb);
        {
            EgPick *a = eg_pick(ka, 1);
            a->eg = 13807; a->nt = 1; a->tb[0] = 2890; a->tp[0] = 10622;
            strcpy_s(a->sl, sizeof a->sl, "Blue.png"); strcpy_s(a->ss, sizeof a->ss, "Red.png");
        }
        memset(&r, 0, sizeof r);
        r.rcx = (uint64_t)slots; r.rdx = 1; r.r8 = (uint64_t)rec;
        css_store_do(&r, 1);
        p = eg_pick(kb, 0);
        CHECK(p && p->eg == 13807 && p->nt == 1 && p->tb[0] == 2890 && p->tp[0] == 10622 && strcmp(p->sl, "Blue.png") == 0 &&
              strcmp(p->ss, "Red.png") == 0 && eg_pick(ka, 0) != NULL && g_eg_npicks == 2,
              "csleeve carry: saved with a new stamp: Energy Generator, token, sleeve, sub sleeve picks copied to the new key, old key kept");
        CHECK(t_css_calls == 1 && t_css_slots == slots && t_css_slot == 1 && t_css_rec == rec && r.rax == 1 &&
              r.resume == (uint64_t)RVA(css_store_va[1] + 5), "csleeve carry: the game's store still runs (same arguments), past the call");
        r.r8 = (uint64_t)(slots + 0x258);
        css_store_do(&r, 0);
        CHECK(g_eg_npicks == 2 && t_css_calls == 2, "csleeve carry: same stamp -> no new entry");
        r.rdx = 0; r.r8 = (uint64_t)rec;
        css_store_do(&r, 2);
        CHECK(g_eg_npicks == 2, "csleeve carry: the slot's deck had no picks -> no new entry");
        memcpy(slots, rec, 0x258);   /* table full: the entry is renamed instead */
        rec[0x1F6] = 0x12;
        eg_deck_key(rec, kc);
        g_eg_npicks = EG_DECKS;
        css_store_do(&r, 2);
        p = eg_pick(kc, 0);
        CHECK(p == &g_eg_picks[1] && p->eg == 13807 && eg_pick(kb, 0) == NULL, "csleeve carry: table full -> the old entry takes the new key");
        memset(&g_eg_picks[0], 0, 2 * sizeof g_eg_picks[0]);
        g_eg_npicks = 0; g_eg_loaded = 0; g_eg_nosave = 0;
    }
    css_store_fn = s0;
    free(slots);
    free(rec);

    for (i = 0; i < 10; i++) all &= RVA(css_vs[i].va)[css_vs[i].len - 1] == CSS_VS_NEVER;
    CHECK(g_acc_vsub && all, "vintage Sub Sleeves tab: the 10 tab -> list compares patched (vintage = Standard)");
    {
        int kind[2], v0 = g_acc_vsub, n = 0;
        int32_t fr[3] = {60, 59, 60};
        uint8_t *o = (uint8_t *)calloc(1, EG_NEW_SIZE);
        if (o) {
            g_acc_vsub = 1;
            CHECK(eg_layout(2, 0, 0, kind) == 8 && eg_layout(1, 0, 0, kind) == 8 && eg_layout(2, 0, 1, kind) == 9 && kind[0] == EG_K_TOK,
                  "vintage Sub Sleeves tab: a vintage deck has 8 tabs like Standard (+ Tokens = 9)");
            *(int32_t *)(o + EG_FMT) = 2; *(int32_t *)(o + EG_KIND) = 2;
            CHECK(eg_list_of(o) == 2, "vintage Sub Sleeves tab: vintage tab 2 = Sub Sleeves (list 2)");
            *(int32_t *)(o + EG_KIND) = 8;
            CHECK(eg_list_of(o) == 8, "vintage Sub Sleeves tab: vintage + tokens: tab 8 = list 8 (the Tokens items, not list 9's)");
            *(int32_t *)(o + EG_KIND) = 7;
            *(int32_t *)(o + g_acc_list_base + 7 * 0x28 + 0xC) = 1;
            *(int32_t **)(o + g_acc_list_base + 7 * 0x28 + 0x18) = fr;
            CHECK(sk_acc_records(o, &n) == fr && n == 1, "vintage Sub Sleeves tab: vintage tab 7 = Fighter (skins.c outfits)");
            g_acc_vsub = 0;
            *(int32_t *)(o + EG_KIND) = 2;
            CHECK(eg_list_of(o) == 3 && eg_layout(2, 0, 0, kind) == 7, "vintage Sub Sleeves tab: off -> the game's 7 tabs, tab 2 = list 3");
            g_acc_vsub = v0;
            free(o);
        }
    }
}

static void self_test_csleeve_sub(void)
{
    uint8_t *fighter, *obj;
    int32_t recs[6] = {5, 0, 0, 344, 0, 0};
    CsCountFn c0 = cs_count_fn;
    int n0 = g_cs_n, b0 = g_cs_base, on0 = g_cs_screen_on, son0 = g_css_on;
    Regs r;
    self_test_csleeve_carry();
    fighter = (uint8_t *)calloc(1, 0x400);
    obj = (uint8_t *)calloc(1, EG_NEW_SIZE);
    elog("self test: custom sub sleeves (csleevesub.c)");
    CHECK(g_css_on && g_css_fight_on, "csleeve sub: installed (Sub Sleeves entries, fights)");
    CHECK(RVA(css_get_va[0])[0] == 0xE9 && RVA(css_get_va[1])[0] == 0xE9 && RVA(css_get_va[2])[0] == 0xE9 && RVA(css_get_va[3])[0] == 0xE9,
          "csleeve sub: the 4 sub sleeve reads hooked (preview, SETTING UP, check mark, fight card backs)");
    if (fighter && obj) {
        cs_count_fn = t_cs_count;
        g_cs_base = 0;
        g_cs_n = 2;
        memset(g_cs, 0, 2 * sizeof g_cs[0]);
        wcscpy_s(g_cs[0].name, 64, L"Blue.png"); wcscpy_s(g_cs[0].title, 64, L"Blue"); strcpy_s(g_cs[0].u8, 64, "Blue.png");
        wcscpy_s(g_cs[1].name, 64, L"My Red.png"); wcscpy_s(g_cs[1].title, 64, L"My Red"); strcpy_s(g_cs[1].u8, 64, "My|Red.png");
        g_eg_nosave = 1; g_eg_loaded = 1; g_eg_npicks = 0;
        obj[EG_DECK + 0x1F0] = 0x20; obj[EG_DECK + 0x1F1] = 0x27;
        *(int32_t *)(obj + EG_DECK + 0x144) = 88;
        *(int32_t *)(obj + EG_DECK + 0x148) = 42;
        *(int32_t **)(obj + g_acc_list_base + 2 * 0x28 + 0x18) = recs;   /* list 2's records */
        *(int32_t **)(obj + g_acc_list_base + 1 * 0x28 + 0x18) = recs;   /* list 1's (for the main pick below) */
        CHECK(css_screen(obj + EG_DECK) == 42, "csleeve sub: no pick -> the deck's real sub sleeve 42");
        memset(&r, 0, sizeof r);
        g_cs_screen_on = 1; g_css_on = 1;
        r.rdi = (uint64_t)obj; r.r14 = 3;
        CHECK(css_sw(&r, EG_SW_SELECT) == 1 && r.resume == (uint64_t)RVA(CS_SELECT_DONE) && css_screen(obj + EG_DECK) == 344 &&
              *(int32_t *)(obj + EG_DECK + 0x148) == 42 && cs_main_screen(obj + EG_DECK) == 88,
              "csleeve sub: picking 'My Red' in Sub Sleeves keeps record +0x148 = 42, shows 344; the main sleeve stays 88");
        r.resume = 0; r.r14 = 0;    /* list 1: picking 'Blue' (343) as the main sleeve leaves the sub pick alone */
        recs[0] = 343;
        CHECK(cs_sw(&r, EG_SW_SELECT) == 1 && cs_main_screen(obj + EG_DECK) == 343 && css_screen(obj + EG_DECK) == 344,
              "csleeve sub: main pick (sl=) and sub pick (ss=) are independent");
        recs[0] = 5;
        {
            char out[512];
            size_t n = eg_picks_format(out, sizeof out);
            CHECK(n > 0 && strstr(out, " sl=Blue.png ss=My|Red.png\n") != NULL, "csleeve sub: written as sl=Blue.png ss=My|Red.png");
            g_eg_npicks = 0;
            eg_picks_parse(strstr(out, "\n") + 1);
            CHECK(g_eg_npicks == 1 && strcmp(g_eg_picks[0].ss, "My|Red.png") == 0 && strcmp(g_eg_picks[0].sl, "Blue.png") == 0 &&
                  css_pick_of(obj + EG_DECK) == 1 && cs_pick_of(obj + EG_DECK) == 0, "csleeve sub: ... and both read back");
        }
        memcpy(fighter + 0x118, obj + EG_DECK, 0x200);   /* fight: my fighter shows it, a CPU / the online opponent does not */
        *(int32_t *)(fighter + 0x10C) = 0;
        CHECK(css_fight(fighter + 0x118) == 344, "csleeve sub: fight card backs, my fighter -> 344");
        *(int32_t *)(fighter + 0x10C) = 2;
        CHECK(css_fight(fighter + 0x118) == 42, "csleeve sub: fight card backs, the online opponent with the same key -> 42");
        *(int32_t *)(fighter + 0x10C) = 1;
        CHECK(css_fight(fighter + 0x118) == 42, "csleeve sub: fight card backs, a CPU -> 42");
        memset(&r, 0, sizeof r);
        r.rcx = (uint64_t)(obj + EG_DECK);
        css_get_do(&r, 2);
        CHECK(r.rax == 344 && r.resume == (uint64_t)RVA(css_get_va[2] + 5), "csleeve sub: check mark read answers the pick, past the call");
        memset(&r, 0, sizeof r);
        r.rdi = (uint64_t)obj; r.r14 = 0;   /* a real sleeve (5): the game sets it (and swaps), the sub pick goes */
        CHECK(css_sw(&r, EG_SW_SELECT) == 0 && r.resume == 0 && css_screen(obj + EG_DECK) == 42 && cs_main_screen(obj + EG_DECK) == 343,
              "csleeve sub: picking a real sub sleeve drops only the sub pick");
        r.rdx = 2; r.r8 = 0;
        CHECK(css_sw(&r, EG_SW_COUNT) == 1 && r.r8 == 345 && r.resume == (uint64_t)RVA(eg_sw[EG_SW_COUNT].dflt), "csleeve sub: Sub Sleeves count 343 + 2");
        r.rdi = 344; r.rbx = 0;
        CHECK(css_sw(&r, EG_SW_BUILD) == 1 && r.rbx == 0x7FFF0001u, "csleeve sub: build: ours sort last");
        r.resume = 0;
        CHECK(css_sw(&r, EG_SW_FRAME) == 0 && r.resume == 0, "csleeve sub: check mark frame: the game's case 2");
        g_css_on = 0;
        CHECK(css_sw(&r, EG_SW_COUNT) == 0, "csleeve sub: off -> the game's list 2");
        g_eg_npicks = 0; g_eg_loaded = 0; g_eg_nosave = 0;
    }
    free(fighter);
    free(obj);
    cs_count_fn = c0; g_cs_n = n0; g_cs_base = b0; g_cs_screen_on = on0; g_css_on = son0;
}
