/* exfmt.c (v10.6.77): the EXTREME format - Standard and Vintage cards in one deck, no nation or clan restriction,
 * no ride deck.
 * User 2026-11-10: "Extreme is basically premium (meaning mix vintage and standard cards) but with no nation and clan
 * restriction", then "Remove ride deck from extreme format". #included by vgdd2_engine.c after sealed.c. Plugs into
 * clanfmt.c's create popup / editor / owned-card list / editor save / deck check / room popup hooks, sealed.c's token
 * rows and editor problem list, and replay.c's fight_setup detour.
 *
 * ---- an Extreme deck ---------------------------------------------------------------------------------------------
 * A Vintage deck record (regulation +0x1D4 == 2: 50 cards, a first vanguard slot +0x1AC, no ride deck; G deck) that may
 * hold any Vintage card and any Standard card of any nation. The game's deck check 0x140284DD0 / its info fill
 * 0x140285290 never look at a card's own regulation or nation (only the editor's card list keeps them apart), so to the
 * game it is a legal Vintage deck. One rule is added: at most 1 over trigger (Vintage decks have no over limit; the
 * Standard one): the deck check refuses more, and the editor's problem list says "Over trigger is limited up to 1.".
 * The editor's save marks it (+0x1FC = EX_MAGIC | EX_CODE_VAL and codes {0xE77E, 0xE701} in the 30-code tail, like One
 * Clan and Sneak Preview); only the editor and the deck list's EXTREME tab read the mark. Everything else goes by the
 * cards: a Vintage record with a Standard card is an Extreme deck (ex_*_extreme); a plain Vintage deck is a legal
 * Extreme deck too. (A Standard record with Vintage cards or several nations - the first v10.6.77 build's Extreme decks -
 * is no legal deck anywhere online: ex_*_std_mixed.)
 *
 * ---- making one ------------------------------------------------------------------------------------------------
 * DeckMenu popup: "{Vin} Create New (Extreme)" right after the game's Vintage Create New -> the game's own Vintage
 * Create New (editor at once) -> editor init (empty slot picked within EX_NEW_MS) -> Extreme editor: the owned-card list
 * 0x14035C760(list, regulation, nation) is run for Vintage (every Vintage card), then for Standard with each nation 1-6,
 * merged (entries {id, owned}, 2 per card) and put in the game's order (its own qsort comparator 0x14035CAE0). The save
 * sets the nation from the first vanguard's clan (0 for a Standard card: then the card's own nation).
 *
 * ---- fights: Standard rules ---------------------------------------------------------------------------------------
 * A fight with an Extreme deck in it runs at regulation 1: replay.c's fight_setup detour calls ex_fight_setup_begin,
 * which sets FightSetup +0x524 = 1 (copied to g+0x6A4 by fight_setup) - the same on both peers and in replays (it goes
 * by the records). RE of the 28 g+0x6A4 readers (2026-11-10): the Standard paths are the newer rules (guard at any grade
 * + Blitz orders 0x14012B41A, triggers never gated by clan 0x140132681, no G Assist 0x1400D974E, Janken winner picks
 * 0x14014851D); the rest are icons, the AI's rule kind, statistics, D Skill bans. Each deck is set up by its own record
 * (fighter_zone_setup 0x140136DA0, first vanguard 0x1401387D0): a Vintage record has no ride deck and its first vanguard
 * comes from its slot. Fight logic never reads a card's regulation, so per card:
 *   - Forerunner (event 330 "a unit of the same clan rides this unit") fires only in Vintage fights (0x14033B0B7):
 *     mid hook 0x14033B0AD also fires it in a Standard fight when the ridden vanguard is a Vintage card.
 *   - clan filters (history records 0x1400B2091, selector criterion 6 0x14011C5C1): Standard fights want EVERY clan of
 *     the card to be the one asked for, Vintage fights ANY: a Vintage card takes the Vintage path.
 *   - trigger check icons (TriggerUI 0x1401C07DC / 0x1401C08AA, live card +0x170): Vintage icons for a Vintage trigger.
 *   - tokens: a Vintage record gets none (zone setup creates them for Standard records only, 0x140136F8D): an Extreme
 *     deck gets them (mid hook there): sealed.c's list (v10.6.115: the tokens its cards name + its nations' rows, each
 *     once, deck + tokens <= 184).
 *   - the CPU: Lua Fight.GetRuleKind (0x140174D84) answers the CPU deck's own regulation in such a fight, so a Vintage
 *     CPU deck keeps its Vintage logic (ride from hand, Vintage kill priorities).
 * Trigger power stays the printed one (master +0x44: Vintage triggers +5000), as in the official Premium format.
 *
 * ---- where an Extreme deck can be used -------------------------------------------------------------------------------
 * DECK BUILD, CPU fights, story, EXTREME rooms: yes. Free Fight, Rank Fight, D Skill fights and every other room: no
 * ("Cannot Use" in the deck list and the selected-deck check). Every deck picker is a DeckMenu (mode 4) from
 * deckmenu_ctor 0x1402059C0 and its caller tells which (entry mid hook: return address); the selected-deck check
 * selected_deck_usable 0x14028C3F0 (its deck check returns at 0x14028C6EE) the same way.
 *
 * ---- EXTREME rooms -------------------------------------------------------------------------------------------------
 * Fight Regulation 6th item EXTREME = VINTAGE (index 1: the room's deck list shows Vintage-record decks), Replay Watch
 * Permission flag on (off = One Clan), and the host's lobby key "dd2fan_extreme" = "1". The host writes it next to the
 * game's lobby keys (net_server_update, host only: mid hook at 0x14003F0D3 right after its lobby_set_data call). The
 * choice is the create window's (g_ex_pick in clanfmt.c, reset by room_create_defaults: mid hook 0x140218AC6). Engines
 * without this file see a VINTAGE room.
 */

#define EX_MAGIC        0xE77E0000u
#define EX_CODE_TAG     0xE77E              /* in the record's 30 codes, followed by ... */
#define EX_CODE_VAL     0xE701              /* ... this (never 0x1D) */
#define EX_NEW_MS       300000              /* "Create New (Extreme)" counts for an editor opening this soon after */
#define EX_LOBBY_KEY    "dd2fan_extreme"
#define EX_DM_MAX       8
#define EX_NATIONS      0x7Eu               /* Standard nations 1-6 as bits */
#define EX_MAX_OVER     1

enum { EX_CTX_NONE, EX_CTX_DSKILL, EX_CTX_FREE, EX_CTX_RANK, EX_CTX_ROOM, EX_CTX_READY };
static const char *const g_ex_ctx_names[] = {"other", "D Skill", "Free Fight", "Rank Fight", "Room", "CPU fight"};

typedef int (__cdecl *ExCmpFn)(const void *, const void *);
typedef uint8_t (*ExSetLobbyFn)(void *mm, uint64_t lobby, const char *key, const char *value);
typedef void (*ExZoneFn)(void *fighter, const void *deck);                 /* 0x1401373C0 */
typedef uint32_t (*ExTokenFn)(void *fighter, const void *deck, uint8_t create);   /* fight_token_rows 0x140137900 */

static int g_ex_deck_ok, g_ex_pick_ok, g_ex_fore_ok, g_ex_clan_ok, g_ex_icon_ok, g_ex_tok_ok, g_ex_ai_ok;
static ExCmpFn ex_cmp;                      /* the owned list's comparator 0x14035CAE0 (self test: its own) */
static ExSetLobbyFn ex_set_lobby;
static void *(*ex_mm)(void);                /* self test: a fake ISteamMatchmaking */
static ExZoneFn ex_zone_cards;
static ExTokenFn ex_token_rows;

/* ---- cards and decks --------------------------------------------------------------------------------------------- */

static const uint8_t *ex_master(uint32_t id)
{
    void *data = *(void **)RVA(0x140bfd220);
    uint8_t *info;
    id &= 0x7FFFFFFFu;
    if (!id || !data || !card_known(data, id) || !(info = card_info(data, id))) return NULL;
    return *(const uint8_t **)(info + 0x10);
}

static int ex_card_reg(uint32_t id)
{
    const uint8_t *m = ex_master(id);
    return m ? *(const int32_t *)(m + 0x18) & 0xFFFF : 0;
}

/* a live fight card (its id at +0x18) is a Vintage card */
static int ex_vintage_card(const uint8_t *card)
{
    int v = 0;
    if (card) GUARDED("extreme: card", v = ex_card_reg(*(const uint32_t *)(card + 0x18)) == 2);
    return v;
}

typedef struct ExScan { uint32_t common; int vintage, standard; } ExScan;

static void ex_scan_id(ExScan *s, uint32_t id)
{
    const uint8_t *m = ex_master(id);
    uint32_t b = 0;
    int k;
    if (!m) return;
    if ((*(const int32_t *)(m + 0x18) & 0xFFFF) == 2) { s->vintage = 1; return; }
    s->standard = 1;
    for (k = 0; k < 3; k++) {
        int n = *(const int32_t *)(m + 0x1C + 4 * k);
        if (n >= 1 && n <= 6) b |= 1u << n;
    }
    if (b) s->common &= b;                  /* nationless cards go with any nation */
}

/* the cards of a deck record (save format): main 60, ride 10, G 20, Vintage first vanguard slot 10 */
static void ex_scan_rec(ExScan *s, const uint8_t *rec)
{
    int i;
    for (i = 0; i < 60; i++) ex_scan_id(s, *(const uint32_t *)(rec + 4 * i));
    for (i = 0; i < 10; i++) ex_scan_id(s, *(const uint32_t *)(rec + 0xF0 + 4 * i));
    for (i = 0; i < 20; i++) ex_scan_id(s, *(const uint32_t *)(rec + 0x15C + 4 * i));
    for (i = 0; i < 10; i++) ex_scan_id(s, *(const uint32_t *)(rec + 0x1AC + 4 * i));
}

/* the cards of a deck info (the deck check's argument: lists main +0x00, ride +0x28, G +0x50, first vanguard +0x78,
   each {+0xC count, +0x18 ids}) */
static void ex_scan_info(ExScan *s, const uint8_t *info)
{
    static const int lists[4] = {0x00, 0x28, 0x50, 0x78};
    int l, i;
    for (l = 0; l < 4; l++) {
        int n = *(const int32_t *)(info + lists[l] + 0xC);
        const uint32_t *a = *(const uint32_t *const *)(info + lists[l] + 0x18);
        if (!a || n <= 0 || n > 64) continue;
        for (i = 0; i < n; i++) ex_scan_id(s, a[i]);
    }
}

/* an Extreme deck: a Vintage record holding a Standard card */
static int ex_rec_extreme(const uint8_t *rec)
{
    ExScan s = {EX_NATIONS, 0, 0};
    if (!rec || *(const int32_t *)(rec + 0x1D4) != 2) return 0;
    ex_scan_rec(&s, rec);
    return s.standard;
}

static int ex_info_extreme(const uint8_t *info)
{
    ExScan s = {EX_NATIONS, 0, 0};
    if (!info || *(const int32_t *)(info + 0x178) != 2) return 0;
    ex_scan_info(&s, info);
    return s.standard;
}

/* a Standard record no format allows online: a Vintage card, or no nation shared by its cards (Sneak Preview aside) */
static int ex_rec_std_mixed(const uint8_t *rec)
{
    ExScan s = {EX_NATIONS, 0, 0};
    if (!rec || *(const int32_t *)(rec + 0x1D4) != 1 || sl_deck_pool(rec) || sl_deck_shape(rec)) return 0;
    ex_scan_rec(&s, rec);
    return s.vintage || !s.common;
}

static int ex_info_std_mixed(const uint8_t *info)
{
    ExScan s = {EX_NATIONS, 0, 0};
    if (!info || *(const int32_t *)(info + 0x178) != 1 || sl_shape(info, NULL)) return 0;
    ex_scan_info(&s, info);
    return s.vintage || !s.common;
}

/* sealed.c's token rows: a deck whose tokens come from its cards' nations */
static int ex_rec_mixed(const uint8_t *rec)
{
    return ex_rec_extreme(rec) || ex_rec_std_mixed(rec);
}

static int ex_rec_marked(const uint8_t *rec)
{
    const uint16_t *codes;
    int k;
    if (!rec || *(const int32_t *)(rec + 0x1D4) != 2) return 0;
    if (*(const uint32_t *)(rec + 0x1FC) == (EX_MAGIC | EX_CODE_VAL)) return 1;
    codes = (const uint16_t *)(rec + 0x210);
    for (k = 1; k < 29; k++)                /* a code-6 removal (0x1402D0530) compacts the codes */
        if (codes[k] == EX_CODE_TAG && codes[k + 1] == EX_CODE_VAL) return 1;
    return 0;
}

/* the EXTREME tab / editor: made as an Extreme deck, or holding a Standard card */
static int ex_deck_extreme(const uint8_t *rec)
{
    return ex_rec_marked(rec) || ex_rec_extreme(rec);
}

/* ---- the create popup ----------------------------------------------------------------------------------------- */

static int g_ex_ins = -1, g_ex_vin;         /* our item, the game's Vintage Create New (its own list index) */
static uint8_t *g_ex_pop_dm;
static int g_ex_new;                        /* "Create New (Extreme)" was picked ... */
static ULONGLONG g_ex_new_at;               /* ... at */
static wchar_t g_ex_create_text[96];

/* clanfmt.c's popup hook, after One Clan / Sneak Preview: our item right after the game's Vintage Create New */
static void ex_add_create(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi, *list = (uint8_t *)r->rsp + 0x20;
    int32_t *count = (int32_t *)(list + 0xC);
    int n = *count, i, vin = -1, filter;
    g_ex_pop_dm = NULL;
    g_ex_ins = -1;
    if (!g_ex_deck_ok || !dm || n < 2 || n > 8 || g_cf_pop == CF_POP_NATION || g_cf_pop == CF_POP_CLAN) return;
    __try {
        const wchar_t *vtext = cf_text(0x8A, 5, 1);
        uint8_t *items;
        filter = *(const int32_t *)(dm + CF_DM_FILTER);
        if (filter == 1 || !vtext) return;      /* a Standard list: no Vintage deck to make */
        for (i = 0; i < n && vin < 0; i++)
            if (cf_item_text(list, i) == vtext) vin = i;
        if (vin < 0) return;                    /* not the empty-cell popup */
        g_ex_new = 0;                           /* a fresh choice */
        swprintf_s(g_ex_create_text, 96, L"%ls (Extreme)", vtext);
        cf_list_realloc(list, n + 1);
        items = *(uint8_t **)(list + 0x18);
        memmove(items + (size_t)(vin + 2) * 16, items + (size_t)(vin + 1) * 16, (size_t)(n - vin - 1) * 16);
        cf_item_set(list, vin + 1, g_ex_create_text);
        *count = n + 1;
        if ((int32_t)r->rax > vin) r->rax = (uint32_t)((int32_t)r->rax + 1);
        g_ex_pop_dm = dm;
        g_ex_ins = vin + 1;
        g_ex_vin = filter == 2 ? 0 : 1;         /* the game's own index (nothing goes in before it) */
    } __except (EXCEPTION_EXECUTE_HANDLER) {
        g_ex_pop_dm = NULL;
        g_ex_ins = -1;
        elog("extreme: fault while adding the create item");
    }
}

/* the popup's result (eax = 5 + item), before the other modules: 1 = ours (the game's Vintage Create New follows) */
static int ex_popup_result(Regs *r)
{
    uint8_t *dm = (uint8_t *)r->rdi;
    int code = (int32_t)r->rax, it = code - 5, ins = g_ex_ins;
    if (!dm || dm != g_ex_pop_dm || ins < 0) return 0;
    g_ex_pop_dm = NULL;
    g_ex_ins = -1;
    if (it == ins) {
        g_ex_new = 1;
        g_ex_new_at = GetTickCount64();
        g_cf_pop = CF_POP_GAME;                 /* nothing of One Clan's or Sneak Preview's was picked */
        g_sl_pop = SL_POP_NONE;
        r->rax = (uint32_t)(5 + g_ex_vin);
        elog("extreme: Create New (Extreme): the game's Vintage Create New (editor with every card)");
        return 1;
    }
    if (it > ins && it < 100) r->rax = (uint32_t)(code - 1);
    return 0;
}

/* ---- the editor: every Vintage and Standard card --------------------------------------------------------------- */

static uint8_t *g_ex_edit;                  /* the deck editor working on an Extreme deck */
static int g_ex_build;                      /* the next owned-card list is the full one */
static uint8_t *g_ex_buf;                   /* merge buffer, 8-byte entries */
static int g_ex_buf_cap;

static void ex_editor_init(uint8_t *ed)
{
    int fresh = g_ex_new && GetTickCount64() - g_ex_new_at < EX_NEW_MS, ex = 0;
    g_ex_edit = NULL;
    g_ex_build = 0;
    if (!ed || !g_ex_deck_ok || ed == g_sl_edit || (g_cf_edit && ed == g_cf_edit)) return;
    GUARDED("extreme: editor", {
        int slot = *(const int32_t *)(ed + CF_ED_SLOT), reg = *(const int32_t *)(ed + CF_ED_REG);
        if (reg == 2 && slot >= 0 && slot < DF_SLOTS) {
            const uint8_t *rec = df_live() + (size_t)slot * DF_REC;
            if (ex_deck_extreme(rec)) ex = 1;
            else if (fresh && !df_used(rec)) { ex = 1; g_ex_new = 0; }
        }
    });
    if (!ex) return;
    g_ex_edit = ed;
    g_ex_build = 1;
    elog("extreme: the deck editor lists every Vintage and Standard card (no ride deck)");
}

static void ex_editor_rebuild(uint8_t *ed)
{
    if (ed && ed == g_ex_edit) g_ex_build = 1;
}

static int ex_entry_cmp(const void *a, const void *b)
{
    uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
    return x < y ? -1 : x > y;
}

/* append the list's entries to the merge buffer */
static int ex_take(const uint8_t *list, int have)
{
    int n = *(const int32_t *)(list + 0x14);
    const uint8_t *a = *(const uint8_t *const *)(list + 0x20);
    if (!a || n <= 0) return have;
    if (have + n > g_ex_buf_cap) {
        int cap = (have + n) * 2;
        uint8_t *nb = (uint8_t *)realloc(g_ex_buf, (size_t)cap * 8);
        if (!nb) return have;
        g_ex_buf = nb;
        g_ex_buf_cap = cap;
    }
    memcpy(g_ex_buf + (size_t)have * 8, a, (size_t)n * 8);
    return have + n;
}

/* the owned-card list of an Extreme editor (clanfmt.c's detour, after the game's own run: every Vintage card): the
   Standard cards of every nation added; 1 = done */
static int ex_owned(uint8_t *list, int reg, int nation)
{
    int build = g_ex_build, n, i, k, cap, nat;
    uint8_t *a;
    (void)nation;
    g_ex_build = 0;
    if (!build || reg != 2 || !cf_owned_orig) return 0;
    n = ex_take(list, 0);
    for (nat = 1; nat <= 6; nat++) { cf_owned_orig(list, 1, nat); n = ex_take(list, n); }
    if (!g_ex_buf || n <= 0) return 0;
    qsort(g_ex_buf, (size_t)n, 8, ex_entry_cmp);
    for (i = 1, k = 1; i < n; i++)              /* one entry per id (the per-copy flag makes a different id) */
        if (*(const uint32_t *)(g_ex_buf + (size_t)i * 8) != *(const uint32_t *)(g_ex_buf + (size_t)(k - 1) * 8)) {
            if (k != i) memcpy(g_ex_buf + (size_t)k * 8, g_ex_buf + (size_t)i * 8, 8);
            k++;
        }
    a = *(uint8_t **)(list + 0x20);
    cap = *(const int32_t *)(list + 0x18);
    if (!a || cap <= 0) return 0;
    if (k > cap) k = cap;
    memcpy(a, g_ex_buf, (size_t)k * 8);
    *(int32_t *)(list + 0x14) = k;
    qsort(a, (size_t)k, 8, ex_cmp ? ex_cmp : ex_entry_cmp);
    elog("extreme: card list %d entries (Vintage, and Standard of every nation)", k);
    return 1;
}

/* the editor's save: the mark; a Standard first vanguard gives no Vintage nation (0): its own nation then */
static void ex_stamp(const uint8_t *ed, uint8_t *rec)
{
    if (!ed || ed != g_ex_edit || !rec || *(const int32_t *)(rec + 0x1D4) != 2) return;
    *(uint32_t *)(rec + 0x1FC) = EX_MAGIC | EX_CODE_VAL;
    *(uint16_t *)(rec + 0x210 + 2 * 28) = EX_CODE_TAG;                /* survives the deck list (recipe_to_record) */
    *(uint16_t *)(rec + 0x210 + 2 * 29) = EX_CODE_VAL;
    if (*(const int32_t *)(rec + 0x150) == 0) {
        const uint8_t *m = ex_master(*(const uint32_t *)(rec + 0x1AC));
        if (m) *(int32_t *)(rec + 0x150) = *(const int32_t *)(m + 0x1C);
    }
}

/* sealed.c's problem-list detour, for an Extreme editor: the game's list + "Over trigger is limited up to 1." (13) */
static int ex_is_editor(const uint8_t *ed) { return ed && ed == g_ex_edit; }
static uint16_t ex_codes(uint8_t *ed, int16_t c)
{
    uint16_t r = sl_codes_orig(ed, c);
    if (c <= 13 && r > 13 && *(const int32_t *)(ed + SL_ED_S_OVER) > EX_MAX_OVER) return 13;
    return r;
}

/* ---- where Extreme decks can be used ----------------------------------------------------------------------------- */

static struct { uint8_t *dm; int ctx; } g_ex_dm[EX_DM_MAX];
static int g_ex_dm_next;
static int g_ex_sel_ctx;                    /* selected_deck_usable's caller (set at its entry) */

static void ex_dm_set(uint8_t *dm, int ctx)
{
    int i;
    for (i = 0; i < EX_DM_MAX; i++)
        if (g_ex_dm[i].dm == dm) { g_ex_dm[i].ctx = ctx; return; }
    if (ctx == EX_CTX_NONE) return;
    for (i = 0; i < EX_DM_MAX; i++)
        if (!g_ex_dm[i].dm) break;
    if (i == EX_DM_MAX) { i = g_ex_dm_next; g_ex_dm_next = (g_ex_dm_next + 1) % EX_DM_MAX; }
    g_ex_dm[i].dm = dm;
    g_ex_dm[i].ctx = ctx;
}

static int ex_dm_ctx(const uint8_t *dm)
{
    int i;
    for (i = 0; i < EX_DM_MAX; i++)
        if (dm && g_ex_dm[i].dm == dm) return g_ex_dm[i].ctx;
    return EX_CTX_NONE;
}

static void ex_menu_closed(uint8_t *dm)
{
    int i;
    for (i = 0; i < EX_DM_MAX; i++)
        if (g_ex_dm[i].dm == dm) g_ex_dm[i].dm = NULL;
    if (dm == g_ex_pop_dm) { g_ex_pop_dm = NULL; g_ex_ins = -1; }
}

/* deckmenu_ctor 0x1402059C0 entry (rcx = the DeckMenu, [rsp] = its caller): which deck picker this is */
static void ex_dm_ctor_cb(Regs *r)
{
    uint64_t ret = *(const uint64_t *)r->rsp;
    int ctx = ret == (uint64_t)RVA(0x1402095a3) ? EX_CTX_DSKILL :
              ret == (uint64_t)RVA(0x14020dd75) ? EX_CTX_FREE :
              ret == (uint64_t)RVA(0x1402169b3) ? EX_CTX_RANK :
              ret == (uint64_t)RVA(0x140223a5f) ? EX_CTX_ROOM :
              ret == (uint64_t)RVA(0x14037ef85) ? EX_CTX_READY : EX_CTX_NONE;
    ex_dm_set((uint8_t *)r->rcx, ctx);
}

/* selected_deck_usable 0x14028C3F0 entry: who checks the selected deck */
static void ex_sel_cb(Regs *r)
{
    uint64_t ret = *(const uint64_t *)r->rsp;
    g_ex_sel_ctx = ret == (uint64_t)RVA(0x140206f20) || ret == (uint64_t)RVA(0x14020967c) ? EX_CTX_DSKILL :
                   ret == (uint64_t)RVA(0x14020b6fd) || ret == (uint64_t)RVA(0x14020bb2f) ||
                   ret == (uint64_t)RVA(0x14020de56) ? EX_CTX_FREE :
                   ret == (uint64_t)RVA(0x140213c02) || ret == (uint64_t)RVA(0x140216a8c) ? EX_CTX_RANK :
                   ret == (uint64_t)RVA(0x14021c42a) || ret == (uint64_t)RVA(0x140224025) ||
                   ret == (uint64_t)RVA(0x1402241a7) ? EX_CTX_ROOM :
                   ret == (uint64_t)RVA(0x1401f1314) ? EX_CTX_READY : EX_CTX_NONE;
}

/* the room is an EXTREME room: VINTAGE, replay flag on (off = One Clan), the host's key */
static int ex_room_extreme(void)
{
    const char *v = cf_lobby(EX_LOBBY_KEY);
    return v && strcmp(v, "1") == 0 && cf_room_regulation() == 1 && !cf_room_flag_off();
}

/* clanfmt.c's deck check detour, for a deck the game found valid: 0 = refused, -1 = the game's answer stands */
static int ex_check_info(const uint8_t *info, const void *ret)
{
    static int logs;
    int ctx, ext, bad, std;
    if (!g_ex_pick_ok || !info) return -1;
    ext = ex_info_extreme(info);
    if (ext && *(const int32_t *)(info + 0xD0) > EX_MAX_OVER && ret != (const void *)RVA(0x14016e8f6)) {
        if (logs++ < 8) elog("extreme: an Extreme deck with %d over triggers (at most %d)", *(const int32_t *)(info + 0xD0), EX_MAX_OVER);
        return 0;                               /* fight setup keeps the game's answer: never break a fight */
    }
    if (ret == (const void *)RVA(0x14028c6ee)) ctx = g_ex_sel_ctx;             /* the selected deck */
    else if (g_cf_row_list) ctx = ex_dm_ctx(g_cf_row_list - CF_DM_LIST);     /* a deck list row */
    else return -1;
    if (ctx == EX_CTX_NONE || ctx == EX_CTX_READY) return -1;
    std = !ext && ex_info_std_mixed(info);
    bad = std || (ext && (ctx != EX_CTX_ROOM || !ex_room_extreme()));
    if (!bad) return -1;
    if (logs++ < 8) elog("extreme: %s cannot be used here (%s)", std ? "a mixed Standard deck" : "an Extreme deck",
                         g_ex_ctx_names[ctx]);
    return 0;
}

/* ---- EXTREME rooms: the create window and the host's key ------------------------------------------------------------ */

/* room_create_defaults 0x140218AC6 (rcx = RoomCreateWin): a new create window starts as STANDARD */
static void ex_defaults_cb(Regs *r)
{
    (void)r;
    g_ex_pick = 0;
}

static uint64_t g_ex_key_lobby;
static int g_ex_key_val = -1;

static void ex_write_key(void)
{
    const uint8_t *cl = *(uint8_t *const *)RVA(0x140bfd240);
    void *(*mm_fn)(void) = ex_mm ? ex_mm : ph_mm;
    uint64_t lobby;
    void *mm;
    int want = g_ex_room_hold >= 0 ? g_ex_room_hold : g_ex_pick ? 1 : 0;   /* v10.6.97: held while the room settings window is open */
    if (!ph_steam_tried && !ex_mm) (void)ph_lobby_key("room_regulation");   /* finds the Steam API */
    if (!cl || !mm_fn || !ex_set_lobby) return;
    lobby = *(const uint64_t *)(cl + 0x138);
    if (!lobby || (lobby == g_ex_key_lobby && want == g_ex_key_val)) return;
    g_ex_key_lobby = lobby;
    g_ex_key_val = want;
    if (!(mm = mm_fn())) return;
    if (ex_set_lobby(mm, lobby, EX_LOBBY_KEY, want ? "1" : "0"))
        elog("extreme: this room is %s (lobby key %s = %d)", want ? "EXTREME" : "not EXTREME", EX_LOBBY_KEY, want);
    else
        elog("extreme: the lobby key could not be written (not the owner?)");
}

/* net_server_update right after lobby_set_data (rdi = server, host only). Replaces `cmp dword [rdi+0x350], 4; jne
   0x14003F305; cmp byte [rdi+0x398], 0` (the `je 0x14003F305` after it is the game's) */
static void ex_server_cb(Regs *r)
{
    const uint8_t *srv = (const uint8_t *)r->rdi;
    if (*(const int32_t *)(srv + 0x350) != 4 || srv[0x398] == 0) r->resume = (uint64_t)RVA(0x14003f305);
    else r->resume = (uint64_t)RVA(0x14003f0ed);
    GUARDED("extreme: room key", ex_write_key());
    GUARDED("vintage rules: room key", vr_write_key());   /* ours v10.6.144 vintrules.c */
}

/* ---- fights ----------------------------------------------------------------------------------------------------------- */

static int g_ex_fight;                      /* this fight has an Extreme deck: Standard rules */
static int g_ex_ai_kind;                    /* the CPU deck's regulation in that fight (0 = no CPU) */
static int g_ex_fights;

/* replay.c rp_setup_hook, right before the game's fight_setup(g, setup): a record (setup +0 / +0x268, recipe at the
   start: save format up to +0x200, +0x204 player type 1 = AI) with an Extreme deck -> Standard rules */
static void ex_fight_setup_begin(uint8_t *setup)
{
    int e0 = 0, e1 = 0, i;
    g_ex_fight = 0;
    g_ex_ai_kind = 0;
    if (!setup || !g_ex_deck_ok) return;
    GUARDED("extreme: fight setup", {
        e0 = ex_rec_extreme(setup);
        e1 = ex_rec_extreme(setup + 0x268);
        if (e0 || e1) {
            int was = *(const int32_t *)(setup + 0x524);
            g_ex_fight = 1;
            g_ex_fights++;
            *(int32_t *)(setup + 0x524) = 1;
            for (i = 0; i < 2; i++)
                if (*(const int32_t *)(setup + 0x268 * i + 0x204) == 1)
                    g_ex_ai_kind = *(const int32_t *)(setup + 0x268 * i + 0x1D4);
            elog("extreme: Extreme fight (kind %d, decks %d/%d): Standard rules (regulation %d -> 1)%s",
                 *(const int32_t *)(setup + 0x4D0), e0, e1, was,
                 g_ex_ai_kind == 2 ? ", the CPU keeps its Vintage logic" : "");
        }
    });
}

static int ex_fight_reg(void)
{
    const uint8_t *g = *(const uint8_t *const *)RVA(0x140bfd3f0);
    return g ? *(const int32_t *)(g + 0x6A4) : 0;
}

/* 0x14033B0AD (ride events, rdi = FightActRide, r15 = the new vanguard): replaces `mov rax, [g_game]; mov r12, rsi;
   cmp dword [rax+0x6a4], 2; jne 0x14033B117` - the Forerunner block also for a Vintage vanguard ridden in a Standard fight */
static void ex_forerunner_cb(Regs *r)
{
    int reg = ex_fight_reg(), go = reg == 2;
    r->r12 = r->rsi;
    r->rax = (uint64_t)*(const uint8_t *const *)RVA(0x140bfd3f0);
    if (!go && reg == 1) GUARDED("extreme: forerunner", {
        const uint8_t *old = *(const uint8_t *const *)((const uint8_t *)r->rdi + 0x278);
        go = ex_vintage_card(old);
    });
    r->resume = (uint64_t)RVA(go ? 0x14033b0c0 : 0x14033b117);
}

/* 0x1400B2091 (history record filter case 16, clan): replaces `mov rax, [g_game]; mov rsi, [rsi+0xd0]; cmp dword
   [rax+0x6a4], 1; jne 0x1400B21DA` - a Vintage card takes the Vintage ("any clan") path */
static void ex_clan_record_cb(Regs *r)
{
    int reg = ex_fight_reg();
    r->rax = (uint64_t)*(const uint8_t *const *)RVA(0x140bfd3f0);
    r->rsi = *(const uint64_t *)((const uint8_t *)r->rsi + 0xD0);
    r->resume = (uint64_t)RVA(reg != 1 || ex_vintage_card((const uint8_t *)r->rsi) ? 0x1400b21da : 0x1400b20ac);
}

/* 0x14011C5C1 (selector criterion 6, clan; r15 = the card): replaces `mov rax, [g_game]; cmp dword [rax+0x6a4], 1;
   jne 0x14011C714` */
static void ex_clan_query_cb(Regs *r)
{
    int reg = ex_fight_reg();
    r->rax = (uint64_t)*(const uint8_t *const *)RVA(0x140bfd3f0);
    r->resume = (uint64_t)RVA(reg != 1 || ex_vintage_card((const uint8_t *)r->r15) ? 0x14011c714 : 0x14011c5d5);
}

/* the trigger check icons (rbx = TriggerUI, +0x170 the trigger card): replace `mov rax, [g_game]; cmp dword
   [rax+0x6a4], 2; jne std` - Vintage icons in a Vintage fight or for a Vintage card */
static void ex_icon(Regs *r, uintptr_t vin, uintptr_t std)
{
    int reg = ex_fight_reg(), v = reg == 2;
    r->rax = (uint64_t)*(const uint8_t *const *)RVA(0x140bfd3f0);
    if (!v && reg == 1 && r->rbx) GUARDED("extreme: trigger icon",
        v = ex_vintage_card(*(const uint8_t *const *)((const uint8_t *)r->rbx + 0x170)));
    r->resume = (uint64_t)RVA(v ? vin : std);
}
static void ex_icon1_cb(Regs *r) { ex_icon(r, 0x1401c07ec, 0x1401c081c); }
static void ex_icon2_cb(Regs *r) { ex_icon(r, 0x1401c08ba, 0x1401c08ea); }

/* fighter_zone_setup 0x140136F8D (rsi = fighter, rbp = deck record, eax = its regulation): replaces `cmp eax, 2; jne
   0x140136F9D; mov rdx, rbp; mov rcx, rsi; call 0x1401373C0` - and an Extreme deck's tokens are made, as a Standard
   record's are (fight_token_rows(fighter, deck, 1); they were counted into the card pool before) */
static void ex_token_cb(Regs *r)
{
    void *f = (void *)r->rsi;
    const uint8_t *d = (const uint8_t *)r->rbp;
    int ext = 0;
    r->resume = (uint64_t)RVA(0x140136f9d);
    if ((uint32_t)r->rax != 2) return;
    ex_zone_cards(f, d);
    GUARDED("extreme: tokens", ext = ex_rec_extreme(d));
    if (ext) {
        uint32_t n = ex_token_rows(f, d, 1);
        elog("extreme: tokens for an Extreme deck (%u)", n);
    }
}

/* Lua Fight.GetRuleKind 0x140174D84: replaces `mov rax, [g_game]; movsxd rdx, dword [rax+0x6a4]` - in an Extreme fight
   the CPU deck's own regulation */
static void ex_rule_kind_cb(Regs *r)
{
    const uint8_t *g = *(const uint8_t *const *)RVA(0x140bfd3f0);
    int kind = g ? *(const int32_t *)(g + 0x6A4) : 1;
    if (g_ex_fight && g_ex_ai_kind) kind = g_ex_ai_kind;
    r->rax = (uint64_t)g;
    r->rdx = (uint64_t)(int64_t)kind;
    r->resume = (uint64_t)RVA(0x140174d92);
}

/* ---- install ------------------------------------------------------------------------------------------------------ */

static void install_extreme(void)
{
    static const uint8_t ctor_b[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x6C, 0x24, 0x18, 0x48, 0x89, 0x74, 0x24,
                                     0x20, 0x48, 0x89, 0x4C, 0x24, 0x08};
    static const uint8_t sel_b[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7C, 0x24,
                                    0x18};
    static const uint8_t defaults_b[] = {0xC6, 0x81, 0x50, 0x87, 0x00, 0x00, 0x00, 0x33, 0xFF, 0x89, 0xB9, 0x54, 0x87,
                                         0x00, 0x00};
    static const uint8_t server_b[] = {0x83, 0xBF, 0x50, 0x03, 0x00, 0x00, 0x04, 0x0F, 0x85, 0x25, 0x02, 0x00, 0x00, 0x80,
                                       0xBF, 0x98, 0x03, 0x00, 0x00, 0x00};
    static const uint8_t server_next[] = {0x0F, 0x84, 0x18, 0x02, 0x00, 0x00};   /* 0x14003F0E7 je 0x14003F305 */
    static const uint8_t fore_b[] = {0x48, 0x8B, 0x05, 0x3C, 0x23, 0x8C, 0x00, 0x4C, 0x8B, 0xE6, 0x83, 0xB8, 0xA4, 0x06,
                                     0x00, 0x00, 0x02, 0x75, 0x57};
    static const uint8_t rec_b[] = {0x48, 0x8B, 0x05, 0x58, 0xB3, 0xB4, 0x00, 0x48, 0x8B, 0xB6, 0xD0, 0x00, 0x00, 0x00,
                                    0x83, 0xB8, 0xA4, 0x06, 0x00, 0x00, 0x01, 0x0F, 0x85, 0x2E, 0x01, 0x00, 0x00};
    static const uint8_t query_b[] = {0x48, 0x8B, 0x05, 0x28, 0x0E, 0xAE, 0x00, 0x83, 0xB8, 0xA4, 0x06, 0x00, 0x00, 0x01,
                                      0x0F, 0x85, 0x3F, 0x01, 0x00, 0x00};
    static const uint8_t icon1_b[] = {0x48, 0x8B, 0x05, 0x0D, 0xCC, 0xA3, 0x00, 0x83, 0xB8, 0xA4, 0x06, 0x00, 0x00, 0x02,
                                      0x75, 0x30};
    static const uint8_t icon2_b[] = {0x48, 0x8B, 0x05, 0x3F, 0xCB, 0xA3, 0x00, 0x83, 0xB8, 0xA4, 0x06, 0x00, 0x00, 0x02,
                                      0x75, 0x30};
    static const uint8_t tok_b[] = {0x83, 0xF8, 0x02, 0x75, 0x0B, 0x48, 0x8B, 0xD5, 0x48, 0x8B, 0xCE, 0xE8, 0x23, 0x04,
                                    0x00, 0x00};
    static const uint8_t kind_b[] = {0x48, 0x8B, 0x05, 0x65, 0x86, 0xA8, 0x00, 0x48, 0x63, 0x90, 0xA4, 0x06, 0x00, 0x00};
    HMODULE steam = GetModuleHandleA("steam_api64.dll");
    ex_cmp = (ExCmpFn)RVA(0x14035cae0);
    ex_zone_cards = (ExZoneFn)RVA(0x1401373c0);
    ex_token_rows = (ExTokenFn)RVA(0x140137900);
    if (steam) ex_set_lobby = (ExSetLobbyFn)GetProcAddress(steam, "SteamAPI_ISteamMatchmaking_SetLobbyData");

    /* fights first: an Extreme deck must never reach a fight without its tokens / rules */
    g_ex_tok_ok = mid_hook("extreme: tokens of an Extreme deck", RVA(0x140136f8d), tok_b, sizeof tok_b, ex_token_cb);
    g_ex_ai_ok = mid_hook("extreme: CPU rule kind", RVA(0x140174d84), kind_b, sizeof kind_b, ex_rule_kind_cb);
    g_ex_fore_ok = mid_hook("extreme: Forerunner of a Vintage vanguard", RVA(0x14033b0ad), fore_b, sizeof fore_b, ex_forerunner_cb);
    g_ex_clan_ok = mid_hook("extreme: clan filter (records)", RVA(0x1400b2091), rec_b, sizeof rec_b, ex_clan_record_cb) &&
                   mid_hook("extreme: clan filter (selectors)", RVA(0x14011c5c1), query_b, sizeof query_b, ex_clan_query_cb);
    g_ex_icon_ok = mid_hook("extreme: trigger icon", RVA(0x1401c07dc), icon1_b, sizeof icon1_b, ex_icon1_cb) &&
                   mid_hook("extreme: trigger icon 2", RVA(0x1401c08aa), icon2_b, sizeof icon2_b, ex_icon2_cb);
    /* decks: clanfmt.c's create popup / editor / owned list / save hooks (and the fights' tokens) */
    g_ex_deck_ok = g_cf_deck_ok && g_ex_tok_ok;
    /* where they can be used: clanfmt.c's deck check + who made the deck list / checks the selected deck */
    if (g_ex_deck_ok && g_cf_pick_ok && memcmp(RVA(0x1402059c0), ctor_b, sizeof ctor_b) == 0 &&
        memcmp(RVA(0x14028c3f0), sel_b, sizeof sel_b) == 0)
        g_ex_pick_ok = mid_hook("extreme: deck list maker", RVA(0x1402059c0), ctor_b, sizeof ctor_b, ex_dm_ctor_cb) &&
                       mid_hook("extreme: selected deck check", RVA(0x14028c3f0), sel_b, sizeof sel_b, ex_sel_cb);
    /* rooms: the EXTREME item needs the host's key and the pickers' check */
    if (g_cf_room_ok && g_ex_pick_ok && memcmp(RVA(0x140218ac6), defaults_b, sizeof defaults_b) == 0 &&
        memcmp(RVA(0x14003f0d3), server_b, sizeof server_b) == 0 && memcmp(RVA(0x14003f0e7), server_next, sizeof server_next) == 0)
        g_ex_room_ok = mid_hook("extreme: create window defaults", RVA(0x140218ac6), defaults_b, sizeof defaults_b, ex_defaults_cb) &&
                       mid_hook("extreme: host lobby key", RVA(0x14003f0d3), server_b, sizeof server_b, ex_server_cb);
    elog("extreme: decks %s, where they can be used %s, rooms %s (lobby key %s), fights: tokens %s, CPU rule kind %s, "
         "Forerunner %s, clans %s, icons %s; over-trigger text %s",
         g_ex_deck_ok ? "on" : "OFF", g_ex_pick_ok ? "on" : "OFF", g_ex_room_ok ? "on" : "OFF",
         ex_set_lobby ? "writable" : "NOT writable", g_ex_tok_ok ? "on" : "OFF", g_ex_ai_ok ? "on" : "OFF",
         g_ex_fore_ok ? "on" : "OFF", g_ex_clan_ok ? "on" : "OFF", g_ex_icon_ok ? "on" : "OFF",
         g_sl_session_ok ? "on" : "OFF (the deck check still refuses)");
}

/* ---- self test -------------------------------------------------------------------------------------------------- */

/* fake cards: 7001 Standard nation 1, 7002 Standard nation 2, 7003 Standard nationless, 7004 Standard nations 1 + 2,
   7101 Vintage (United Sanctuary 11, Royal Paladin), 7102 Vintage (Dragon Empire 1, Kagero) */
static const uint32_t g_t_ex_ids[] = {7001, 7002, 7003, 7004, 7101, 7102};
static uint8_t t_ex_master[6][0x60];
static uint8_t t_ex_info[6][0xA0];
static int t_ex_slot(uint32_t id)
{
    int i;
    for (i = 0; i < 6; i++)
        if (g_t_ex_ids[i] == id) return i;
    return -1;
}
static uint8_t t_ex_known(void *data, uint32_t id) { (void)data; return t_ex_slot(id) >= 0; }
static uint8_t *t_ex_info_of(void *data, uint32_t id)
{
    int s = t_ex_slot(id);
    uint8_t *m;
    (void)data;
    if (s < 0) return NULL;
    m = t_ex_master[s];
    memset(m, 0, sizeof t_ex_master[s]);
    *(uint32_t *)m = id;
    *(int32_t *)(m + 0x18) = 0x350000 | (id >= 7100 ? 2 : 1);
    *(int32_t *)(m + 0x1C) = id == 7001 || id == 7004 || id == 7102 ? 1 : id == 7002 ? 2 : id == 7101 ? 11 : 0;
    *(int32_t *)(m + 0x20) = id == 7004 ? 2 : 0;
    *(int32_t *)(m + 0x2C) = id == 7101 ? 2 : id == 7102 ? 8 : 0;
    memset(t_ex_info[s], 0, sizeof t_ex_info[s]);
    *(uint8_t **)(t_ex_info[s] + 0x10) = m;
    return t_ex_info[s];
}

/* the game's owned list for (regulation, nation) over the fake cards: {id, 2} and {id | flag, 1} per card */
static uint8_t t_ex_arr[64 * 8];
static int t_ex_orig_calls;
static void t_ex_owned_orig(uint8_t *list, int reg, int nation)
{
    int i, n = 0;
    t_ex_orig_calls++;
    *(uint8_t **)(list + 0x20) = t_ex_arr;
    *(int32_t *)(list + 0x18) = 64;
    for (i = 0; i < 6; i++) {
        const uint8_t *ms = *(const uint8_t *const *)(t_ex_info_of(NULL, g_t_ex_ids[i]) + 0x10);
        int creg = *(const int32_t *)(ms + 0x18) & 0xFFFF, n0 = *(const int32_t *)(ms + 0x1C), n1 = *(const int32_t *)(ms + 0x20);
        if (creg != reg) continue;
        if (reg == 1 && n0 != 0 && n0 != nation && n1 != nation) continue;
        *(uint32_t *)(t_ex_arr + n * 8) = g_t_ex_ids[i]; *(uint32_t *)(t_ex_arr + n * 8 + 4) = 2; n++;
        *(uint32_t *)(t_ex_arr + n * 8) = g_t_ex_ids[i] | 0x80000000u; *(uint32_t *)(t_ex_arr + n * 8 + 4) = 1; n++;
    }
    *(int32_t *)(list + 0x14) = n;
}

static const char *t_ex_key, *t_ex_reg, *t_ex_flag;
static const char *t_ex_lobby(const char *key)
{
    if (strcmp(key, EX_LOBBY_KEY) == 0) return t_ex_key;
    if (strcmp(key, "room_regulation") == 0) return t_ex_reg;
    if (strcmp(key, "room_watchingreplay") == 0) return t_ex_flag;
    return NULL;
}

static int t_ex_sets;
static char t_ex_set_val[8];
static uint8_t t_ex_set_lobby(void *mm, uint64_t lobby, const char *key, const char *value)
{
    (void)mm;
    if (lobby == 0x1234 && strcmp(key, EX_LOBBY_KEY) == 0) { t_ex_sets++; strcpy_s(t_ex_set_val, sizeof t_ex_set_val, value); }
    return 1;
}
static void *t_ex_mm(void) { return (void *)t_ex_arr; }

static int t_ex_zone_calls, t_ex_tok_calls;
static void t_ex_zone(void *f, const void *d) { (void)f; (void)d; t_ex_zone_calls++; }
static uint32_t t_ex_tok(void *f, const void *d, uint8_t create) { (void)f; (void)d; if (create) t_ex_tok_calls++; return 7; }
static uint16_t t_ex_codes_orig(uint8_t *ed, int16_t c) { (void)ed; return c <= 8 ? 8 : 0x1D; }

static void t_ex_deck(uint8_t *rec, int reg, const uint32_t *ids, int n)
{
    int i;
    memset(rec, 0, DF_REC);
    *(int32_t *)(rec + 0x1D4) = reg;
    for (i = 0; i < n && i < 60; i++) *(uint32_t *)(rec + 4 * i) = ids[i];
}

static void self_test_extreme(void)
{
    CardKnownFn k0 = card_known; CardInfoFn i0 = card_info;
    CfListFn lr0 = cf_list_realloc; CfTextFn tx0 = cf_text; CfOwnedFn ow0 = cf_owned_orig;
    const char *(*lob0)(const char *) = cf_lobby_test;
    ExCmpFn cmp0 = ex_cmp; ExSetLobbyFn set0 = ex_set_lobby; ExZoneFn zone0 = ex_zone_cards; ExTokenFn tok0 = ex_token_rows;
    SlCodesFn codes0 = sl_codes_orig;
    uint8_t *data0 = *(uint8_t **)RVA(0x140bfd220), *game0 = *(uint8_t **)RVA(0x140bfd3f0);
    uint8_t *client0 = *(uint8_t **)RVA(0x140bfd240), *decks0 = g_df_test_decks, *sl_edit0 = g_sl_edit, *cf_edit0 = g_cf_edit;
    static uint8_t fake_data[8], frame[0x100], items[8 * 16], decks[DF_SLOTS * DF_REC], rec[DF_REC];
    static uint8_t game[0x700], act[0x300], card_v[0x40], card_s[0x40], ui[0x200], srv[0x400], client[0x140];
    static uint8_t setup[0x678];
    uint8_t *dm = (uint8_t *)calloc(1, 0x15400), *ed = (uint8_t *)calloc(1, 0xD400);
    uint8_t info[0x180], owned[0x30];
    uint64_t retv[2];
    uint32_t ids[8], main_ids[8], fv_ids[2];
    Regs rg;
    int ok, i;

    CHECK(g_ex_deck_ok && g_ex_pick_ok && g_ex_room_ok && RVA(0x1402059c0)[0] == 0xFF && RVA(0x14028c3f0)[0] == 0xFF &&
          RVA(0x140218ac6)[0] == 0xFF && RVA(0x14003f0d3)[0] == 0xFF,
          "v10.6.77 extreme: decks, deck list maker, selected deck check, create window, host key hooked");
    CHECK(g_ex_fore_ok && g_ex_clan_ok && g_ex_icon_ok && g_ex_tok_ok && g_ex_ai_ok && RVA(0x14033b0ad)[0] == 0xFF &&
          RVA(0x1400b2091)[0] == 0xFF && RVA(0x14011c5c1)[0] == 0xFF && RVA(0x1401c07dc)[0] == 0xFF &&
          RVA(0x1401c08aa)[0] == 0xFF && RVA(0x140136f8d)[0] == 0xFF && RVA(0x140174d84)[0] == 0xFF,
          "v10.6.77 extreme: tokens, CPU rule kind, Forerunner, clan filters, trigger icons hooked");
    if (!dm || !ed) { free(dm); free(ed); return; }

    card_known = t_ex_known; card_info = t_ex_info_of;
    *(uint8_t **)RVA(0x140bfd220) = fake_data;
    cf_list_realloc = t_cf_list_realloc; cf_text = t_cf_text; cf_owned_orig = t_ex_owned_orig;
    ex_cmp = ex_entry_cmp;
    g_sl_edit = NULL; g_cf_edit = NULL;
    memset(decks, 0, sizeof decks);
    g_df_test_decks = decks;

    /* which decks are Extreme */
    ids[0] = 7101; ids[1] = 7102; ids[2] = 7001 | 0x80000000u;
    t_ex_deck(rec, 2, ids, 3);
    CHECK(ex_rec_extreme(rec) && ex_deck_extreme(rec), "v10.6.77 extreme: a Vintage deck with a Standard card is Extreme");
    t_ex_deck(rec, 2, ids, 2);
    CHECK(!ex_rec_extreme(rec) && !ex_deck_extreme(rec), "v10.6.77 extreme: a plain Vintage deck is not");
    t_ex_deck(rec, 2, ids, 0); *(uint32_t *)(rec + 0x1AC) = 7003;
    CHECK(ex_rec_extreme(rec), "v10.6.77 extreme: the first vanguard slot counts");
    t_ex_deck(rec, 1, ids, 3);
    CHECK(!ex_rec_extreme(rec) && ex_rec_std_mixed(rec) && ex_rec_mixed(rec),
          "v10.6.77 extreme: a Standard record with Vintage cards is no Extreme deck (no ride deck now), just mixed");
    ids[0] = 7001; ids[1] = 7003; ids[2] = 7004;
    t_ex_deck(rec, 1, ids, 3);
    CHECK(!ex_rec_std_mixed(rec), "v10.6.77 extreme: one nation + nationless + a two-nation card is a plain Standard deck");
    ids[3] = 7002; t_ex_deck(rec, 1, ids, 4);
    CHECK(ex_rec_std_mixed(rec), "v10.6.77 extreme: two nations in a Standard record = mixed");
    ids[0] = 7101; t_ex_deck(rec, 2, ids, 1);
    ex_stamp(NULL, rec);
    CHECK(!ex_deck_extreme(rec), "v10.6.77 extreme: no mark without the Extreme editor");
    g_ex_edit = ed;
    *(uint32_t *)(rec + 0x1AC) = 7001;
    ex_stamp(ed, rec);
    CHECK(ex_rec_marked(rec) && *(int32_t *)(rec + 0x150) == 1, "v10.6.77 extreme: the save marks it; a Standard first vanguard gives the nation");
    *(uint32_t *)(rec + 0x1FC) = 0; *(uint32_t *)(rec + 0x1AC) = 0;
    ((uint16_t *)(rec + 0x210))[27] = EX_CODE_TAG; ((uint16_t *)(rec + 0x210))[28] = EX_CODE_VAL; ((uint16_t *)(rec + 0x210))[29] = 0;
    CHECK(ex_deck_extreme(rec), "v10.6.77 extreme: the code tail keeps the mark, also moved by a compaction");
    g_ex_edit = NULL;

    /* the deck info form */
    memset(info, 0, sizeof info);
    main_ids[0] = 7101; main_ids[1] = 7102; fv_ids[0] = 7002;
    *(int32_t *)(info + 0x178) = 2;
    *(int32_t *)(info + 0x0C) = 2; *(const uint32_t **)(info + 0x18) = main_ids;
    *(int32_t *)(info + 0x84) = 1; *(const uint32_t **)(info + 0x90) = fv_ids;
    *(int32_t *)(info + 0xA8) = 50;
    CHECK(ex_info_extreme(info) && !ex_info_std_mixed(info), "v10.6.77 extreme: deck info with a Standard first vanguard = Extreme");
    *(int32_t *)(info + 0x84) = 0;
    CHECK(!ex_info_extreme(info), "v10.6.77 extreme: a Vintage-only deck info is not");
    *(int32_t *)(info + 0x84) = 1;

    /* the create popup */
    memset(dm, 0, 0x15400);
    memset(&rg, 0, sizeof rg);
    t_cf_popup(frame, items, 0);                /* S Create New, V Create New, Load a Recipe, Cancel */
    rg.rdi = (uint64_t)dm; rg.rsp = (uint64_t)frame; rg.rax = 2;
    g_cf_pop = CF_POP_GAME;
    ex_add_create(&rg);
    {
        uint8_t *list = frame + 0x20;
        ok = *(int32_t *)(list + 0xC) == 5 && cf_item_text(list, 1) == t_cf_text(0x8A, 5, 1) &&
             wcscmp(cf_item_text(list, 2), L"V Create New (Extreme)") == 0 && cf_item_text(list, 3) == t_cf_text(0x8A, 5, 2);
    }
    CHECK(ok && g_ex_ins == 2 && g_ex_vin == 1 && rg.rax == 3, "v10.6.77 extreme: Create New (Extreme) right after Vintage Create New");
    rg.rax = 8;                                 /* Load a Recipe */
    CHECK(!ex_popup_result(&rg) && rg.rax == 7 && g_ex_new == 0, "v10.6.77 extreme: later items are shifted back for the others");
    g_ex_pop_dm = dm; g_ex_ins = 2; rg.rax = 7;
    CHECK(ex_popup_result(&rg) && rg.rax == 6 && g_ex_new == 1, "v10.6.77 extreme: ours -> the game's Vintage Create New");
    *(int32_t *)(dm + CF_DM_FILTER) = 2;
    t_cf_popup(frame, items, 2);
    ex_add_create(&rg);
    CHECK(g_ex_ins == 1 && g_ex_vin == 0, "v10.6.77 extreme: a Vintage-only list: after its first item");
    *(int32_t *)(dm + CF_DM_FILTER) = 1;
    t_cf_popup(frame, items, 1);
    ex_add_create(&rg);
    CHECK(g_ex_ins == -1 && *(int32_t *)(frame + 0x20 + 0xC) == 3, "v10.6.77 extreme: a Standard-only list gets no item");
    *(int32_t *)(dm + CF_DM_FILTER) = 0;

    /* the editor and its card list */
    memset(ed, 0, 0xD400);
    *(int32_t *)(ed + CF_ED_SLOT) = 5; *(int32_t *)(ed + CF_ED_REG) = 2;
    g_ex_new = 1; g_ex_new_at = GetTickCount64();
    ex_editor_init(ed);
    CHECK(g_ex_edit == ed && g_ex_build == 1 && g_ex_new == 0, "v10.6.77 extreme: a new deck right after the pick -> Extreme editor");
    memset(owned, 0, sizeof owned);
    t_ex_orig_calls = 0;
    t_ex_owned_orig(owned, 2, 0);               /* what the game made: every Vintage card */
    ok = ex_owned(owned, 2, 0);
    {
        int want[12] = {0}, n = *(int32_t *)(owned + 0x14), k;
        const uint8_t *a = *(const uint8_t *const *)(owned + 0x20);
        for (k = 0; k < n; k++)
            for (i = 0; i < 6; i++) {
                uint32_t id = *(const uint32_t *)(a + 8 * k);
                if ((id & 0x7FFFFFFFu) == g_t_ex_ids[i]) want[i * 2 + (id >> 31)]++;
            }
        for (i = 0; i < 12 && want[i] == 1; i++) {}
        ok = ok && n == 12 && i == 12 && t_ex_orig_calls == 1 + 6 && g_ex_build == 0;
    }
    CHECK(ok, "v10.6.77 extreme: the card list = Vintage + Standard of every nation, once each (per-copy flag too)");
    CHECK(!ex_owned(owned, 2, 0), "v10.6.77 extreme: only the build asked for");
    ex_editor_rebuild(ed);
    CHECK(g_ex_build == 1, "v10.6.77 extreme: the rebuild after the deck view keeps it");
    g_ex_build = 0;
    ids[0] = 7101; ids[1] = 7002;
    t_ex_deck(decks + 6 * DF_REC, 2, ids, 2);
    *(int32_t *)(ed + CF_ED_SLOT) = 6;
    ex_editor_init(ed);
    CHECK(g_ex_edit == ed, "v10.6.77 extreme: editing a Vintage deck with a Standard card -> Extreme editor");
    t_ex_deck(decks + 7 * DF_REC, 2, ids, 1);
    *(int32_t *)(ed + CF_ED_SLOT) = 7;
    ex_editor_init(ed);
    CHECK(g_ex_edit == NULL && g_ex_build == 0, "v10.6.77 extreme: a plain Vintage deck keeps the game's editor");
    *(int32_t *)(ed + CF_ED_SLOT) = 5; *(int32_t *)(ed + CF_ED_REG) = 1; g_ex_new = 1; g_ex_new_at = GetTickCount64();
    ex_editor_init(ed);
    CHECK(g_ex_edit == NULL, "v10.6.77 extreme: a Standard editor never becomes Extreme (no ride deck)");
    *(int32_t *)(ed + CF_ED_REG) = 2; g_ex_new_at = GetTickCount64() - EX_NEW_MS - 1;
    ex_editor_init(ed);
    CHECK(g_ex_edit == NULL, "v10.6.77 extreme: an old pick does not make a later new deck Extreme");
    g_ex_new = 0;
    g_ex_edit = ed;
    sl_codes_orig = t_ex_codes_orig;
    *(int32_t *)(ed + SL_ED_S_OVER) = 2;
    ok = ex_codes(ed, 0) == 8 && ex_codes(ed, 9) == 13;
    *(int32_t *)(ed + SL_ED_S_OVER) = 1;
    CHECK(ok && ex_codes(ed, 9) == 0x1D && ex_is_editor(ed), "v10.6.77 extreme: the editor's problem list adds 'Over trigger is limited up to 1.'");
    sl_codes_orig = codes0;
    g_ex_edit = NULL;

    /* where Extreme decks can be used */
    cf_lobby_test = t_ex_lobby;
    memset(&rg, 0, sizeof rg);
    retv[0] = (uint64_t)RVA(0x14020dd75); rg.rsp = (uint64_t)retv; rg.rcx = (uint64_t)dm;
    ex_dm_ctor_cb(&rg);
    CHECK(ex_dm_ctx(dm) == EX_CTX_FREE, "v10.6.77 extreme: Free Fight's deck list is noted");
    g_cf_row_list = dm + CF_DM_LIST;
    CHECK(ex_check_info(info, (const void *)0x1234) == 0, "v10.6.77 extreme: an Extreme deck cannot be used in Free Fight");
    *(int32_t *)(info + 0x84) = 0;
    CHECK(ex_check_info(info, (const void *)0x1234) == -1, "v10.6.77 extreme: a plain Vintage deck can");
    *(int32_t *)(info + 0x84) = 1;
    retv[0] = (uint64_t)RVA(0x14037ef85);
    ex_dm_ctor_cb(&rg);
    CHECK(ex_check_info(info, (const void *)0x1234) == -1, "v10.6.77 extreme: CPU fights take Extreme decks");
    *(int32_t *)(info + 0xD0) = 2;
    CHECK(ex_check_info(info, (const void *)0x1234) == 0 && ex_check_info(info, (const void *)RVA(0x14016e8f6)) == -1,
          "v10.6.77 extreme: 2 over triggers: refused everywhere but at fight setup");
    *(int32_t *)(info + 0xD0) = 1;
    retv[0] = (uint64_t)RVA(0x140223a5f);
    ex_dm_ctor_cb(&rg);
    t_ex_key = "1"; t_ex_reg = "1"; t_ex_flag = "true";
    CHECK(ex_room_extreme() && ex_check_info(info, (const void *)0x1234) == -1, "v10.6.77 extreme: an EXTREME room takes them");
    t_ex_key = NULL;
    CHECK(!ex_room_extreme() && ex_check_info(info, (const void *)0x1234) == 0, "v10.6.77 extreme: a VINTAGE room does not");
    t_ex_key = "1"; t_ex_flag = "false";
    CHECK(!ex_room_extreme(), "v10.6.77 extreme: the key on a One Clan room means nothing");
    t_ex_flag = "true"; t_ex_reg = "0";
    CHECK(!ex_room_extreme(), "v10.6.77 extreme: nor on STANDARD");
    t_ex_reg = "1";
    {   /* a mixed Standard deck (the first build's Extreme decks) in an EXTREME room's list: no */
        uint8_t sinfo[0x180];
        uint32_t sids[2] = {7001, 7101};
        memset(sinfo, 0, sizeof sinfo);
        *(int32_t *)(sinfo + 0x178) = 1; *(int32_t *)(sinfo + 0xA8) = 50;
        *(int32_t *)(sinfo + 0x0C) = 2; *(const uint32_t **)(sinfo + 0x18) = sids;
        CHECK(ex_check_info(sinfo, (const void *)0x1234) == 0, "v10.6.77 extreme: a Standard deck with Vintage cards is refused online");
    }
    ex_menu_closed(dm);
    CHECK(ex_dm_ctx(dm) == EX_CTX_NONE && ex_check_info(info, (const void *)0x1234) == -1,
          "v10.6.77 extreme: forgotten when the list closes (DECK BUILD's list is never noted)");
    g_cf_row_list = NULL;
    retv[0] = (uint64_t)RVA(0x140216a8c);
    ex_sel_cb(&rg);
    CHECK(g_ex_sel_ctx == EX_CTX_RANK && ex_check_info(info, (const void *)RVA(0x14028c6ee)) == 0,
          "v10.6.77 extreme: Rank Fight refuses a selected Extreme deck");
    retv[0] = (uint64_t)RVA(0x1401f1314);
    ex_sel_cb(&rg);
    CHECK(ex_check_info(info, (const void *)RVA(0x14028c6ee)) == -1, "v10.6.77 extreme: CPU FIGHT takes it");
    retv[0] = (uint64_t)RVA(0x140224025);
    ex_sel_cb(&rg);
    t_ex_key = NULL;
    CHECK(ex_check_info(info, (const void *)RVA(0x14028c6ee)) == 0, "v10.6.77 extreme: sitting down in a VINTAGE room refuses it");
    t_ex_key = "1";
    CHECK(ex_check_info(info, (const void *)RVA(0x14028c6ee)) == -1, "v10.6.77 extreme: in an EXTREME room it can sit");

    /* rooms: the create window and the host's key */
    {
        uint8_t *win = (uint8_t *)calloc(1, 0x8800);
        if (win) {
            memset(&rg, 0, sizeof rg);
            memset(frame, 0, sizeof frame);
            rg.r15 = (uint64_t)win; rg.rbp = (uint64_t)(frame + 0x80);
            g_cf_reg_win = win; *(int32_t *)(win + CF_RW_REG) = 5; win[CF_RW_FLAG] = 0; rg.rbx = 5;
            cf_room_tail_cb(&rg);
            CHECK(*(int32_t *)(win + CF_RW_REG) == 1 && win[CF_RW_FLAG] == 1 && g_ex_pick == 1,
                  "v10.6.77 extreme: EXTREME is stored as VINTAGE + flag on, the window remembers it");
            rg.r14 = 2; rg.r10 = 0x1234;
            cf_room_create_value(&rg);
            CHECK(rg.r10 == (uint64_t)g_ex_room_text, "v10.6.77 extreme: the create window shows EXTREME");
            cf_room_reg_cb(&rg);
            CHECK(rg.r14 == 5 && *(int32_t *)(frame + 0x80 - 0x79 + 0xC) == 6, "v10.6.77 extreme: the room popup's cursor on EXTREME");
            win[CF_RW_FLAG] = 0; rg.r10 = 0x1234; rg.r14 = 2;
            cf_room_create_value(&rg);
            CHECK(rg.r10 == (uint64_t)g_cf_room_text, "v10.6.77 extreme: VINTAGE + flag off is still One Clan");
            g_cf_reg_win = win; *(int32_t *)(win + CF_RW_REG) = 1; win[CF_RW_FLAG] = 1; rg.rbx = 1;
            cf_room_tail_cb(&rg);
            CHECK(g_ex_pick == 0, "v10.6.77 extreme: picking VINTAGE drops it");
            g_ex_pick = 1;
            ex_defaults_cb(&rg);
            CHECK(g_ex_pick == 0, "v10.6.77 extreme: a new create window starts as STANDARD");
            free(win);
        }
    }
    {
        uint8_t ri[0x8640];
        memset(ri, 0, sizeof ri);
        memset(&rg, 0, sizeof rg); rg.rsi = (uint64_t)ri;
        *(int32_t *)(ri + CF_RI_REG) = 1; ri[CF_RI_FLAG] = 1;
        cf_info_reg_cb(&rg);
        ok = rg.rax == (uint64_t)g_ex_room_text && rg.resume == (uint64_t)RVA(0x1402270d0);
        t_ex_key = NULL; memset(&rg, 0, sizeof rg); rg.rsi = (uint64_t)ri;
        cf_info_reg_cb(&rg);
        CHECK(ok && rg.resume == 0, "v10.6.77 extreme: Room Info names an EXTREME room, a VINTAGE room keeps its text");
        t_ex_key = "1";
    }
    memset(srv, 0, sizeof srv);
    memset(&rg, 0, sizeof rg);
    rg.rdi = (uint64_t)srv;
    *(int32_t *)(srv + 0x350) = 4; srv[0x398] = 1;
    *(uint8_t **)RVA(0x140bfd240) = client; memset(client, 0, sizeof client); *(uint64_t *)(client + 0x138) = 0x1234;
    ex_mm = t_ex_mm; ex_set_lobby = t_ex_set_lobby; t_ex_sets = 0; g_ex_key_lobby = 0; g_ex_key_val = -1;
    g_ex_pick = 1;
    ex_server_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x14003f0ed) && t_ex_sets == 1 && strcmp(t_ex_set_val, "1") == 0,
          "v10.6.77 extreme: the host writes the EXTREME key (the game's code goes on)");
    ex_server_cb(&rg);
    CHECK(t_ex_sets == 1, "v10.6.77 extreme: once, not every frame");
    g_ex_pick = 0;
    *(int32_t *)(srv + 0x350) = 3;
    ex_server_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x14003f305) && t_ex_sets == 2 && strcmp(t_ex_set_val, "0") == 0,
          "v10.6.77 extreme: a plain room says 0; the game's state test still decides the jump");
    *(int32_t *)(srv + 0x350) = 4; srv[0x398] = 0;
    ex_server_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x14003f305), "v10.6.77 extreme: and its second test");
    ex_mm = NULL; ex_set_lobby = set0;

    /* fights: setup */
    memset(setup, 0, sizeof setup);
    ids[0] = 7101; ids[1] = 7001;
    t_ex_deck(setup, 2, ids, 2);                /* the player's Extreme deck (record 0x200 + player fields) */
    memset(setup + 0x268, 0, 0x268);
    *(int32_t *)(setup + 0x268 + 0x1D4) = 2; *(uint32_t *)(setup + 0x268) = 7102;   /* a Vintage CPU deck */
    *(int32_t *)(setup + 0x268 + 0x204) = 1;
    *(int32_t *)(setup + 0x524) = 2;
    ex_fight_setup_begin(setup);
    CHECK(g_ex_fight && *(int32_t *)(setup + 0x524) == 1 && g_ex_ai_kind == 2,
          "v10.6.77 extreme: a fight with an Extreme deck runs Standard rules; the Vintage CPU noted");
    *(uint32_t *)(setup + 4) = 0;
    *(int32_t *)(setup + 0x524) = 2;
    ex_fight_setup_begin(setup);
    CHECK(!g_ex_fight && *(int32_t *)(setup + 0x524) == 2, "v10.6.77 extreme: two plain Vintage decks keep Vintage rules");

    /* fights: per card */
    memset(game, 0, sizeof game); memset(act, 0, sizeof act); memset(card_v, 0, sizeof card_v); memset(card_s, 0, sizeof card_s);
    *(uint8_t **)RVA(0x140bfd3f0) = game;
    *(uint32_t *)(card_v + 0x18) = 7101; *(uint32_t *)(card_s + 0x18) = 7001 | 0x80000000u;
    memset(&rg, 0, sizeof rg);
    *(int32_t *)(game + 0x6A4) = 1;
    g_ex_fight = 1; g_ex_ai_kind = 2;
    ex_rule_kind_cb(&rg);
    ok = rg.rdx == 2 && rg.resume == (uint64_t)RVA(0x140174d92) && rg.rax == (uint64_t)game;
    g_ex_fight = 0;
    ex_rule_kind_cb(&rg);
    CHECK(ok && rg.rdx == 1, "v10.6.77 extreme: the CPU's rule kind = its deck's in an Extreme fight, the fight's otherwise");
    memset(&rg, 0, sizeof rg);
    rg.rdi = (uint64_t)act; rg.rsi = 0x5555;
    *(uint8_t **)(act + 0x278) = card_v;
    ex_forerunner_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x14033b0c0) && rg.r12 == 0x5555 && rg.rax == (uint64_t)game,
          "v10.6.77 extreme: Forerunner checked when a Vintage vanguard is ridden in a Standard fight");
    *(uint8_t **)(act + 0x278) = card_s;
    ex_forerunner_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x14033b117), "v10.6.77 extreme: not for a Standard vanguard (as before)");
    *(int32_t *)(game + 0x6A4) = 2;
    ex_forerunner_cb(&rg);
    CHECK(rg.resume == (uint64_t)RVA(0x14033b0c0), "v10.6.77 extreme: Vintage fights as before");
    {
        uint8_t hist[0xE0];
        memset(hist, 0, sizeof hist);
        *(uint8_t **)(hist + 0xD0) = card_v;
        memset(&rg, 0, sizeof rg); rg.rsi = (uint64_t)hist;
        *(int32_t *)(game + 0x6A4) = 1;
        ex_clan_record_cb(&rg);
        ok = rg.resume == (uint64_t)RVA(0x1400b21da) && rg.rsi == (uint64_t)card_v;
        *(uint8_t **)(hist + 0xD0) = card_s; rg.rsi = (uint64_t)hist;
        ex_clan_record_cb(&rg);
        ok = ok && rg.resume == (uint64_t)RVA(0x1400b20ac);
        *(int32_t *)(game + 0x6A4) = 2; rg.rsi = (uint64_t)hist;
        ex_clan_record_cb(&rg);
        CHECK(ok && rg.resume == (uint64_t)RVA(0x1400b21da), "v10.6.77 extreme: record clan filter: Vintage card -> any clan, Standard -> every clan");
    }
    memset(&rg, 0, sizeof rg);
    *(int32_t *)(game + 0x6A4) = 1;
    rg.r15 = (uint64_t)card_v;
    ex_clan_query_cb(&rg);
    ok = rg.resume == (uint64_t)RVA(0x14011c714);
    rg.r15 = (uint64_t)card_s;
    ex_clan_query_cb(&rg);
    CHECK(ok && rg.resume == (uint64_t)RVA(0x14011c5d5), "v10.6.77 extreme: selector clan filter the same");
    memset(ui, 0, sizeof ui);
    *(uint8_t **)(ui + 0x170) = card_v;
    memset(&rg, 0, sizeof rg); rg.rbx = (uint64_t)ui;
    ex_icon1_cb(&rg);
    ok = rg.resume == (uint64_t)RVA(0x1401c07ec);
    *(uint8_t **)(ui + 0x170) = card_s;
    ex_icon2_cb(&rg);
    ok = ok && rg.resume == (uint64_t)RVA(0x1401c08ea);
    *(int32_t *)(game + 0x6A4) = 2;
    ex_icon2_cb(&rg);
    CHECK(ok && rg.resume == (uint64_t)RVA(0x1401c08ba), "v10.6.77 extreme: trigger icons by the card in a Standard fight");
    ex_zone_cards = t_ex_zone; ex_token_rows = t_ex_tok; t_ex_zone_calls = t_ex_tok_calls = 0;
    memset(&rg, 0, sizeof rg);
    rg.rsi = (uint64_t)game; rg.rbp = (uint64_t)setup; rg.rax = 2;
    *(uint32_t *)(setup + 4) = 7001;            /* the Extreme deck again */
    ex_token_cb(&rg);
    ok = t_ex_zone_calls == 1 && t_ex_tok_calls == 1 && rg.resume == (uint64_t)RVA(0x140136f9d);
    rg.rbp = (uint64_t)(setup + 0x268);
    ex_token_cb(&rg);
    ok = ok && t_ex_zone_calls == 2 && t_ex_tok_calls == 1;
    rg.rax = 3;
    ex_token_cb(&rg);
    CHECK(ok && t_ex_zone_calls == 2 && rg.resume == (uint64_t)RVA(0x140136f9d),
          "v10.6.77 extreme: an Extreme (Vintage record) deck gets its tokens, a plain Vintage deck none (as before)");
    ex_zone_cards = zone0; ex_token_rows = tok0;

    /* put everything back */
    card_known = k0; card_info = i0;
    *(uint8_t **)RVA(0x140bfd220) = data0;
    *(uint8_t **)RVA(0x140bfd3f0) = game0;
    *(uint8_t **)RVA(0x140bfd240) = client0;
    cf_list_realloc = lr0; cf_text = tx0; cf_owned_orig = ow0; cf_lobby_test = lob0;
    ex_cmp = cmp0;
    g_df_test_decks = decks0; g_sl_edit = sl_edit0; g_cf_edit = cf_edit0;
    g_ex_edit = NULL; g_ex_build = 0; g_ex_new = 0; g_ex_pick = 0; g_ex_pop_dm = NULL; g_ex_ins = -1;
    g_ex_key_lobby = 0; g_ex_key_val = -1; g_ex_sel_ctx = EX_CTX_NONE; g_ex_fight = 0; g_ex_ai_kind = 0;
    memset(g_ex_dm, 0, sizeof g_ex_dm);
    for (i = 0; i < t_cf_nmem; i++) { free(t_cf_mem[i]); t_cf_mem[i] = NULL; }
    t_cf_nmem = 0;
    free(dm); free(ed);
}
