/* ---- v10.6.126 (first built as v10.6.27-35, a test): G units in vintage -------------------------------------------------------------
 * #included from vgdd2_engine.c after sealed.c (uses deckfilter.c's overlay and sealed.c's sl_master).
 *
 * Deck builder. Adding a card (0x140361790) asks 0x140366870(menu, card id) whether the card is a G unit of a ride deck
 * combination that is in the deck: deck_menu.tbb (table 0x8a) section 0xe = the combinations' ride deck cards, 0xf = their
 * G units. Yes: added (0x14035d300). No: the popup "This G unit can only be used when your ride deck matches the combination
 * below". Vintage decks have no ride deck and the fan G units are in no combination, so the check says yes for them.
 *
 * Stride. The Stride step (FightStrideStep 0x1400de080) asks 0x140166c10(fighter): 0x1401332f0, both vanguards grade 3+, and a
 * face-down card with a kind 8 row in zone 0x12. 0x1401332f0 needs status 0x65 and not 0xa7 on the fighter (eAdditionalKind_CanStride
 * and _CannotStride going by the enum names: not proven), and a card of the G list (+0x74c, +0x758) that is not face up. Nothing grants
 * 0x65 in vintage (retail G units come with a ride deck), so in a vintage fight the status is not asked for. The G zone itself is
 * filled in every format (0x140136da0 -> 0x140137760).
 *
 * G deck tab. The vintage deck editor (menu::DeckCustom, format +0xd2a8 == 2) already has the G section: cursor tab 2, its grid, focus (0x140369cd0), add (section
 * +0xd2a0 == 2) and remove (0x14035e300), none of them format checked. The standard screen only locks it until a ride deck combination is in: 0x1403624d1 sets
 * +0xd2a4 and enables cursor tab 2 (0x140073d60), and the tab cycle 0x140368170 takes 0 -> 1 -> 2 -> 0 only for format 1. So in vintage the flag and the cursor tab are
 * set on the first update, the format test of the cycle is removed (a jne; format 1 runs as before). The other readers of the
 * flag (0x1401cf999, 0x14036836c, 0x140368ae3) are display. The first vanguard keeps tab 0. */

#define GUNIT_ALLOWED_SITE  0x140366870
#define GUNIT_STRIDE_SITE   0x1401332f0
#define GUNIT_EDITOR_SITE   0x140360c50    /* menu::DeckCustom vf28 (update) */
#define GUNIT_STATUS_CANNOT 0xa7
#define GB_X0 1690.0f              /* G GUARD button in a fight */
#define GB_X1 1900.0f
#define GB_Y0 440.0f
#define GB_Y1 540.0f

typedef uint8_t (*GUnitAllowedFn)(void *menu, uint32_t card);
typedef uint8_t (*GUnitStrideFn)(uint8_t *fighter);
typedef uint8_t (*GUnitStatusFn)(void *list, int kind, int a3, uint8_t a4);
typedef uint8_t (*GUnitCardFn)(void *card);
typedef uint64_t (*GUnitEditorFn)(uint8_t *menu, uint64_t a2, uint64_t a3, uint64_t a4);
typedef void (*GUnitRemoveFn)(void *list, int entry);
typedef void (*GUnitRefreshFn)(void *menu);
typedef void (*GUnitTabFn)(void *cursor, int tab, int count, uint8_t a4);

static GUnitAllowedFn gunit_allowed_game;
static GUnitStrideFn gunit_stride_game;
static GUnitEditorFn gunit_editor_game;
static int gunit_stride_logged;

static volatile ULONGLONG gb_tick;
static int gb_press;
static int (*gu_prev_visible)(void);
static void (*gu_prev_ui)(void);
static int (*gu_prev_message)(UINT msg, WPARAM wp, LPARAM lp);

/* Is this the first face-down copy of its card in its fighter's G list? 0x1400c87d0(_, side) gives a fighter (the same call the close step
 * uses); +0x74c / +0x758 = its G list, as 0x1401332f0 reads it. A card in neither list passes. */
static volatile int gu_gguard_open;       /* set while a G guard the player asked for is being offered */

static uint8_t gunit_first_face_down(void *card)
{
    int side, i;
    if (!gu_gguard_open) return 0;
    for (side = 0; side < 2; side++) {
        uint8_t *fighter = ((uint8_t *(*)(void *, int16_t))RVA(0x1400c87d0))(NULL, (int16_t)side);
        void *first = NULL;
        int mine = 0, n;
        void **list;
        if (!fighter) continue;
        n = *(int32_t *)(fighter + 0x74c);
        list = *(void ***)(fighter + 0x758);
        for (i = 0; i < n; i++) {
            if (list[i] == card) mine = 1;
            if (!first && *(uint32_t *)((uint8_t *)list[i] + 0x18) == *(uint32_t *)((uint8_t *)card + 0x18) &&   /* live card +0x18 = id */ !((uint8_t (*)(void *))RVA(0x1401184f0))(list[i]))
                first = list[i];
        }
        if (mine) return first == card;
    }
    return 1;
}

/* Stride list: the select screen (request 0x16 of FightStrideStep state 3) lists the G zone with no look at a card's rows, and picking a card with
 * no Stride row (kind 8, 0x140115710) ends the step with nothing done (0x1400dde3e). So while state 3 runs, cards without that row (G guardians) are
 * off the zone list (fighter +0x740: +0xc count, +0x18 array); any other state puts the list back as it was. */
static void *gu_hid_step, *gu_hid_fighter, *gu_hid_saved[64];
static int gu_hid_total, gu_hid_shown;

static void gunit_stride_list_hide(void *step)
{
    uint8_t *fighter;
    void **list;
    int n, i, shown = 0;
    if (gu_hid_step) return;
    fighter = ((uint8_t *(*)(void *))RVA(0x1400c87a0))(step);
    if (!fighter) return;
    n = *(int32_t *)(fighter + 0x74c);
    list = *(void ***)(fighter + 0x758);
    if (n <= 0 || n > 64) return;
    memcpy(gu_hid_saved, list, n * sizeof(void *));
    for (i = 0; i < n; i++)
        if (((void *(*)(void *, int, void *))RVA(0x140115710))(gu_hid_saved[i], 8, NULL))
            list[shown++] = gu_hid_saved[i];
    if (shown == n || shown == 0) {          /* nothing to hide, or no choice left: leave the zone alone */
        memcpy(list, gu_hid_saved, n * sizeof(void *));
        return;
    }
    *(int32_t *)(fighter + 0x74c) = shown;
    gu_hid_step = step; gu_hid_fighter = fighter; gu_hid_total = n; gu_hid_shown = shown;
}

static void gunit_stride_list_restore(void *step)
{
    if (!gu_hid_step) return;
    if (step == gu_hid_step) {               /* else a later fight on a new step object: the old fighter is gone */
        uint8_t *fighter = ((uint8_t *(*)(void *))RVA(0x1400c87a0))(step);
        if (fighter == gu_hid_fighter && *(int32_t *)(fighter + 0x74c) == gu_hid_shown) {
            memcpy(*(void ***)(fighter + 0x758), gu_hid_saved, gu_hid_total * sizeof(void *));
            *(int32_t *)(fighter + 0x74c) = gu_hid_total;
        }
    }
    gu_hid_step = NULL;
}

typedef uint64_t (*GUnitStepFn)(uint8_t *step, uint64_t a2, uint64_t a3, uint64_t a4);
static GUnitStepFn gunit_step_game;

/* G guard on request. FightBtlGuardStep vf38 0x1400d42b0: state 1 fires event 311 (0x137, start of guard step), 2 resolves what fired, 3 banner,
 * 4 guard select (request 9, 0x1400d40d0), 5 = no guard chosen. A G guardian's row needs circle 22, closed unless gu_gguard_open, so nothing is
 * offered by itself. G pressed during state 4 arms it; when the player then ends with no guard (state 5), 311 is fired again and the step goes back
 * to state 2, then the select opens again. Off online (both sides must run the same) and in replays. */
static GUnitStepFn gunit_guard_game;
static volatile int gu_gguard_armed;
static int gu_gguard_key;

static uint8_t *gb_fighter(int side)
{
    uint8_t *game = *(uint8_t **)RVA(0x140bfd3f0);
    return game ? ((uint8_t *(*)(void *))RVA(0x1400549b0))(game + (side + 0x1c) * 0x38) : NULL;
}

/* may this fighter call a G guardian now? The offer's own conditions, without the heal in hand (its cost) */
static int gb_available(int side)
{
    uint8_t *me = gb_fighter(side), *opp = gb_fighter(side != 1), *a, *b;
    void **list;
    int i, n, up = 0, down = 0;
    if (!me || !opp) return 0;
    a = ((uint8_t *(*)(void *))RVA(0x140135ed0))(me);
    b = ((uint8_t *(*)(void *))RVA(0x140135ed0))(opp);
    if (!a || !b || *(int32_t *)(a + 0x2c) < 3 || *(int32_t *)(b + 0x2c) < 3) return 0;
    n = *(int32_t *)(me + 0x74c);
    list = *(void ***)(me + 0x758);
    for (i = 0; i < n; i++) {
        if (((uint8_t (*)(void *))RVA(0x1401184f0))(list[i])) up++;
        else if (!((void *(*)(void *, int, void *))RVA(0x140115710))(list[i], 8, NULL)) down++;
    }
    return down > 0 && up <= 3;
}

static int gu_key_g(void)
{
    DWORD pid = 0;
    if (!(GetAsyncKeyState('G') & 0x8000)) return 0;
    GetWindowThreadProcessId(GetForegroundWindow(), &pid);
    return pid == GetCurrentProcessId();
}

static uint64_t gunit_guard_hook(uint8_t *step, uint64_t a2, uint64_t a3, uint64_t a4)
{
    int restart = 0;
    GUARDED("G guard request", {
        int state = step[0x11c] ? *(int32_t *)(step + 0x114) : *(int32_t *)(step + 0x110);
        int key = gu_key_g();
        if (state == 3) gu_gguard_open = 0;
        if (state == 1) gu_gguard_armed = 0;
        if (state == 4 && !rp_is_online() && *(int32_t *)(*(uint8_t **)RVA(0x140bfd3f0) + 0x6A0) != 8 &&
            gb_available(*(int16_t *)(step + 0x194))) {
            gb_tick = GetTickCount64();
            if (key && !gu_gguard_key) gu_gguard_armed = !gu_gguard_armed;
        }
        gu_gguard_key = key;
        if (state == 5 && gu_gguard_armed) {
            gu_gguard_armed = 0;
            gu_gguard_open = 1;
            fire_empty(*(uint16_t *)(step + 0x194), 311);
            *(int32_t *)(step + 0x114) = 2;      /* resolve it, then the select again */
            step[0x11c] = 1;
            restart = 1;
        }
    });
    if (restart) return 0;
    return gunit_guard_game(step, a2, a3, a4);
}

static uint64_t gunit_step_hook(uint8_t *step, uint64_t a2, uint64_t a3, uint64_t a4)
{
    GUARDED("Stride list", {
        int state = step[0x11c] ? *(int32_t *)(step + 0x114) : *(int32_t *)(step + 0x110);   /* a pending state starts this tick */
        if (state == 3) gunit_stride_list_hide(step);
        else gunit_stride_list_restore(step);
    });
    return gunit_step_game(step, a2, a3, a4);
}

/* a G unit (master type 22) of the vintage regulation (master +0x18 == 2): no retail card is one, so this is every fan G unit */
static int gunit_free_of_ride_deck(uint32_t card)
{
    const uint8_t *m = sl_master(card);   /* masks the id: the game also compares id + 0x80000000 */
    return m && m[SL_M_TYPE] == 22 && m[0x18] == 2;
}

static uint8_t gunit_allowed_hook(void *menu, uint32_t card)
{
    if (gunit_free_of_ride_deck(card)) return 1;
    return gunit_allowed_game(menu, card);
}

/* v10.6.150: 0x140277770(&card id) "the card is a G unit" (card_data_has_id + card_data_info: master +0x3c == 0x16), fully
 * replaced (82 bytes, its prologue has a RIP-relative load so it cannot be a trampoline hook). The deck editor's add
 * (0x140361790) asks it again on its refuse path (return 0x1403618c4): yes -> the "ride deck combination" popup, no -> the
 * plain refuse beep. Our vintage G units always pass the combination check (gunit_allowed_hook), so a refuse there is the copy
 * limit (or another rule): answer no for them at that one site, so a 5th copy beeps like any other card (user 2026-11-13). */
#define GUNIT_IS_G_SITE     0x140277770
#define GUNIT_REFUSE_RET    0x1403618c4
static uint8_t gunit_is_g_hook(uint32_t *id_ptr)
{
    uint32_t id;
    void *data = *(void **)RVA(0x140bfd220);                          /* g_card_data */
    uint8_t *info;
    if (!id_ptr || !data) return 0;
    id = *id_ptr & 0x7FFFFFFFu;
    if (!((uint8_t (*)(void *, uint32_t))RVA(0x140049140))(data, id)) return 0;   /* card_data_has_id */
    info = ((uint8_t *(*)(void *, uint32_t))RVA(0x140049fd0))(data, id);       /* card_data_info */
    if (!info || (*(uint8_t **)(info + 0x10))[0x3C] != 0x16) return 0;
    if ((uintptr_t)_ReturnAddress() == (uintptr_t)RVA(GUNIT_REFUSE_RET) && gunit_free_of_ride_deck(id)) return 0;
    return 1;
}

/* v10.6.150: recipe -> deck record 0x1402879a0(record, recipe header, card list {+0xC count, +0x18 {u16 id, u16 copies}}):
 * the main deck skips G units (0x140277770), and only a STANDARD recipe (first vanguard's regulation 1) gets its G deck
 * (0x1402cfe90(record, slot, id) = record +0x15C + 4 * slot, 16 slots). A vintage recipe kept none, so a bought G-TD deck
 * (and a CPU vintage deck) had an empty G deck (user 2026-11-13). After the game's fill, a vintage record (+0x1D4 == 2) gets
 * the recipe's G units the same way, after any slots already used. */
#define GUNIT_RECIPE_SITE   0x1402879a0
#define GUNIT_REC_G_SLOTS   0x15C
#define GUNIT_REC_REG       0x1D4
typedef uint64_t (*GUnitRecipeFn)(uint8_t *record, void *hdr, uint8_t *list);
static GUnitRecipeFn gunit_recipe_game;
static int gunit_recipe_logs;

static void gunit_recipe_g_deck(uint8_t *record, uint8_t *list)
{
    int i, k, slot = 0, n = *(int32_t *)(list + 0xC), added = 0;
    uint8_t *e = *(uint8_t **)(list + 0x18);
    uint32_t *slots = (uint32_t *)(record + GUNIT_REC_G_SLOTS);
    if (*(int32_t *)(record + GUNIT_REC_REG) != 2 || !e) return;
    while (slot < 16 && slots[slot]) slot++;
    for (i = 0; i < n && slot < 16; i++, e += 4) {
        uint32_t id = *(uint16_t *)e;
        int copies = *(uint16_t *)(e + 2);
        if (!gunit_is_g_hook(&id)) continue;
        for (k = 0; k < copies && slot < 16; k++) {
            ((void (*)(void *, int, uint32_t))RVA(0x1402cfe90))(record, slot++, id);
            added++;
        }
    }
    if (added && gunit_recipe_logs++ < 20) elog("G deck: %d G unit(s) from a vintage recipe into the deck record", added);
}

static uint64_t gunit_recipe_hook(uint8_t *record, void *hdr, uint8_t *list)
{
    uint64_t r = gunit_recipe_game(record, hdr, list);
    if (record && list) GUARDED("G deck from a vintage recipe", gunit_recipe_g_deck(record, list));
    return r;
}

/* 0x1401332f0 without its status 0x65 test, in a vintage fight */
static uint8_t gunit_stride_hook(uint8_t *fighter)
{
    uint8_t *game = *(uint8_t **)RVA(0x140bfd3f0);
    uint8_t *status;
    int i, n;
    if (!game || *(int32_t *)(game + 0x6A4) != 2) return gunit_stride_game(fighter);
    status = *(uint8_t **)(fighter + 0x9A18) + 0x68;
    if (((GUnitStatusFn)RVA(0x140112a30))(status, GUNIT_STATUS_CANNOT, 0, 1)) return 0;
    n = *(int32_t *)(fighter + 0x74C);
    for (i = 0; i < n; i++) {
        void *card = (*(void ***)(fighter + 0x758))[i];
        if (!((GUnitCardFn)RVA(0x1401184f0))(card)) {
            if (!gunit_stride_logged) {
                gunit_stride_logged = 1;
                elog("v10.6.126 G units: vintage fight, Stride allowed (%d card(s) in the G list)", n);
            }
            return 1;
        }
    }
    return 0;
}

static uint64_t gunit_editor_hook(uint8_t *menu, uint64_t a2, uint64_t a3, uint64_t a4)
{
    if (*(int32_t *)(menu + 0xD2A8) == 2 && !menu[0xD2A4]) {
        int n = *(int32_t *)(menu + 0xC14C);
        menu[0xD2A4] = 1;
        ((void (*)(void *, uint8_t, int))RVA(0x140073d60))(menu + 0xD0E8, 1, 2);
        ((GUnitTabFn)RVA(0x140073490))(menu + 0xD0E8, 2, n, 0);
        elog("G deck tab: unlocked in the vintage editor (%d entries)", n);
    }
    return gunit_editor_game(menu, a2, a3, a4);
}

static int gb_visible_now(void) { return GetTickCount64() - gb_tick < 300; }
static int gb_on_button(float x, float y) { return x >= GB_X0 && x <= GB_X1 && y >= GB_Y0 && y <= GB_Y1; }

/* The G guard icon: a gold shield with a G, the guard circle's mark. */
static void gb_icon(float cx, float cy, float r, uint32_t top, uint32_t bot, uint32_t ink)
{
    float outer[12] = {cx - r, cy - r * 0.86f, cx, cy - r * 1.04f, cx + r, cy - r * 0.86f, cx + r * 0.92f, cy + r * 0.28f, cx, cy + r * 1.08f, cx - r * 0.92f, cy + r * 0.28f};
    float inner[12];
    int i;
    for (i = 0; i < 12; i += 2) { inner[i] = cx + (outer[i] - cx) * 0.8f; inner[i + 1] = cy + (outer[i + 1] - cy) * 0.8f; }
    df_poly(outer, 6, top, bot, cy - r * 1.04f, cy + r * 1.08f);
    df_poly(inner, 6, DF_RGBA(24, 26, 40, 255), DF_RGBA(8, 9, 16, 255), cy - r, cy + r);
    df_text(cx, cy - r * 0.62f, r * 1.25f, "G", ink, 2);
}

static void gb_ui(void)
{
    float mx, my;
    int on = gu_gguard_armed, hover = df_mouse(&mx, &my) && gb_on_button(mx, my);
    uint32_t edge = on ? DF_RGBA(120, 255, 150, 255) : hover ? DF_RGBA(255, 226, 140, 255) : DF_RGBA(214, 170, 74, 255);
    df_rect(GB_X0, GB_Y0, GB_X1, GB_Y1, edge, edge);
    df_rect(GB_X0 + 2, GB_Y0 + 2, GB_X1 - 2, GB_Y1 - 2,
            on ? DF_RGBA(20, 76, 42, 240) : hover ? DF_RGBA(58, 48, 26, 240) : DF_RGBA(28, 28, 40, 240), DF_RGBA(8, 9, 16, 240));
    gb_icon(GB_X0 + 48, (GB_Y0 + GB_Y1) / 2, 32, on ? DF_RGBA(170, 255, 190, 255) : DF_RGBA(255, 222, 130, 255),
            on ? DF_RGBA(50, 170, 90, 255) : DF_RGBA(170, 112, 30, 255), on ? DF_RGBA(150, 255, 175, 255) : DF_RGBA(255, 222, 130, 255));
    df_text(GB_X0 + 90, GB_Y0 + 18, 28, "G GUARD", DF_RGBA(255, 255, 255, 255), 0);
    df_text(GB_X0 + 90, GB_Y0 + 54, 19, on ? "End with no guard" : "Click, then no guard", on ? DF_RGBA(170, 255, 190, 255) : DF_RGBA(200, 204, 216, 255), 0);
}

static int gu_ext_visible(void) { return gb_visible_now() || (gu_prev_visible && gu_prev_visible()); }

static void gu_ext_ui(void)
{
    if (gu_prev_ui && gu_prev_visible && gu_prev_visible()) gu_prev_ui();
    if (gb_visible_now()) gb_ui();
}

static int gu_on_message(UINT msg, WPARAM wp, LPARAM lp)
{
    float x, y;
    if (gu_prev_message && gu_prev_message(msg, wp, lp)) return 1;
    if (!gb_visible_now()) { gb_press = 0; return 0; }
    if (msg == WM_INPUT) {
        RAWINPUT ri;
        UINT sz = sizeof ri;
        USHORT f;
        int in_fight;
        if (GetRawInputData((HRAWINPUT)lp, RID_INPUT, &ri, &sz, sizeof(RAWINPUTHEADER)) == (UINT)-1) return 0;
        if (ri.header.dwType != RIM_TYPEMOUSE) return 0;
        f = ri.data.mouse.usButtonFlags;
        if (!(f & (RI_MOUSE_LEFT_BUTTON_DOWN | RI_MOUSE_LEFT_BUTTON_UP)) || !df_mouse(&x, &y)) return 0;
        in_fight = gb_on_button(x, y);
        if (f & RI_MOUSE_LEFT_BUTTON_DOWN) {
            gb_press = in_fight;
            return in_fight;
        }
        if (gb_press) {
            if (in_fight) gu_gguard_armed = !gu_gguard_armed;
            gb_press = 0;
            return 1;
        }
        return 0;
    }
    if (msg == WM_LBUTTONDOWN || msg == WM_LBUTTONUP || msg == WM_LBUTTONDBLCLK)
        return df_mouse(&x, &y) && gb_on_button(x, y);
    return 0;
}

/* ---- Stride onto a vanguard in Legion (2026-11-19, user bug report; CR 1.48.1 10.27.4 / 10.27.5) ------------------------
 * FightActStride state 4 (0x1400f5020) makes the hearts: a list holding only the old vanguard (act +0x278), each card face
 * up, stood, card flag 0x8000 (heart) and card_link'ed to the G unit (act +0x1A0); with ONE card it sets the G unit's heart
 * pointer (card +0xE4 = the heart's +0x1C, setter 0x140119680), which is all the G unit's power (0x1401163a0) and names
 * (card_extra_names) read. With two or more it would send think request 0x17, which the think switch 0x1401483e0 has no
 * case for, so the exe can never ask which heart. A D-Legion leader's mate therefore stayed an attached "vanguard" under
 * the G unit (dl_active_mate) and gave the G unit nothing.
 * Here (mid hook at 0x1400f51cf, right after the one-heart setter, before the state change; 17 bytes, all position
 * independent): when the old vanguard is a D-Legion leader with its mate attached, the mate becomes a heart the exe's way
 * (face up, stand, flag 0x8000, card_link to the G unit, view refresh) and the heart pointer is set to the CHOSEN heart.
 * The mate keeps its D-Legion mark and its link to the leader. FightActUnstride (0x1400f5bb0) already walks every card
 * linked to the G unit: it unlinks it, clears flag 0x8000 and the heart pointer, so at end of turn the leader is the
 * vanguard again with its mate attached = in Legion, and nothing fires 483 / 908 (only dl_mate_placed does). While the mate
 * is a heart, dl_active_mate is false for it (flag 0x8000): it is not one of "your vanguards" (CR 10.27.4).
 * shortcut: the heart is picked by rule for both players, no prompt (the exe has none): the higher original power
 * (0x1401163a0), a tie = the leader. A real choice needs new fight UI or a native select row: ask the user first. */
#define GU_LG_SITE      0x1400f51cf
#define GU_HEART_FLAG   0x8000
typedef void (*GuSetHeartFn)(void *gunit, void *heart);
typedef int32_t (*GuPowerFn)(void *card);
typedef void (*GuCardFn)(void *card);
typedef void (*GuFlagFn)(void *card, uint32_t flag, uint8_t on);
typedef void (*GuLinkFn)(void *a, void *b);
static GuSetHeartFn gu_set_heart;
static GuPowerFn gu_orig_power;
static GuCardFn gu_face_up, gu_stand;
static GuFlagFn gu_flag_set;
static GuLinkFn gu_link;
static int gu_lg_hooked, gu_lg_logs;
static struct { void *gunit, *leader, *mate; } g_gu_lg[2];   /* the last Stride onto Legion per player (for the return log) */
static ActFn gu_unstride_orig;

/* the heart the G unit takes its name and power from: the mate only when its original power is higher */
static void *gu_lg_pick(void *leader, void *mate)
{
    return gu_orig_power(mate) > gu_orig_power(leader) ? mate : leader;
}

/* after the exe made `leader` the only heart of `gunit` */
static void gu_lg_hearts(uint8_t *gunit, uint8_t *leader)
{
    uint8_t *mate = leader ? dl_mate_of(leader) : NULL;
    void *pick;
    if (!gunit || !mate || (FC_FLAGS(mate) & GU_HEART_FLAG)) return;
    gu_face_up(mate);
    gu_stand(mate);
    gu_flag_set(mate, GU_HEART_FLAG, 1);
    gu_link(gunit, mate);
    pick = gu_lg_pick(leader, mate);
    gu_set_heart(gunit, pick);
    {
        int p = card_owner ? card_owner(leader) & 1 : 0;
        g_gu_lg[p].gunit = gunit; g_gu_lg[p].leader = leader; g_gu_lg[p].mate = mate;
    }
    if (gu_lg_logs++ < 20)
        elog("Stride onto Legion: leader %u (power %d) and mate %u (power %d) are hearts, %u gives the G unit %u its name and power "
             "(rule: higher original power, tie = leader)", FC_ID(leader), gu_orig_power(leader), FC_ID(mate), gu_orig_power(mate),
             FC_ID(pick), FC_ID(gunit));
}

/* 2026-12-05 card-fixer (Super mod fix list): Stride over a DELETED vanguard. The delete (BT16, the author's delete.c: 203
 * ChangeBasePower 0 + 197 + 300 until the end of its owner's turn, then 905's note) stays on the card when it becomes the heart,
 * and the G unit's power = its printed value + card_original_power(heart) (0x1401163a0 -> 0x1401165f0), which reads the heart's
 * status 0x67 = 0: a flat 15000, no heart name. CR 6.5.2.2.2: a heart is no unit, so the delete ends: the statuses of the delete's
 * ability leave the heart's list (0x140112d30(list, source ability): the game's per-card remove by source, through its remove
 * handler 0x140113220), delete.c's note is forgotten and the card turns face up. */
typedef void (*GuStatusDropFn)(void *list, void *ability);
static GuStatusDropFn gu_status_drop;                    /* the self test sets it; NULL = the game's 0x140112d30 */
static int gu_del_logs;

static int gu_delete_heart(uint8_t *heart)
{
    uint8_t *list, *ents, *ab = NULL;
    int32_t i, n, k;
    if (!heart || !delete_noted(heart)) return 0;
    list = heart + 0x68;
    n = *(int32_t *)(list + 0xC);
    ents = *(uint8_t **)(list + 0x18);
    for (i = 0; ents && i < n && i < 0x400 && !ab; i++)
        if (*(int32_t *)(ents + (size_t)i * STATUS_SIZE + 0x1C) == 0x67) ab = *(uint8_t **)(ents + (size_t)i * STATUS_SIZE + 0x48);
    if (ab) (gu_status_drop ? gu_status_drop : (GuStatusDropFn)RVA(0x140112d30))(list, ab);
    for (k = 0; k < DEL_MAX; k++)
        if (g_del[k].card == heart) g_del[k].card = NULL;
    delete_face(heart, 1);
    if (gu_del_logs++ < 20)
        elog("delete: deleted vanguard %u became a heart: the delete ends (its statuses %s)", FC_ID(heart), ab ? "removed" : "not found");
    return 1;
}

static void gu_lg_cb(Regs *r)
{
    GUARDED("Stride onto Legion", {
        uint8_t *act = (uint8_t *)r->rdi;
        if (act && *(int32_t *)((uint8_t *)r->rbp - 0x1C) == 1)   /* the exe's list: the old vanguard only */
            gu_lg_hearts(*(uint8_t **)(act + 0x1A0), *(uint8_t **)(act + 0x278));
    })
    GUARDED("Stride over a deleted vanguard", {
        uint8_t *act = (uint8_t *)r->rdi;
        if (act && *(int32_t *)((uint8_t *)r->rbp - 0x1C) == 1) gu_delete_heart(*(uint8_t **)(act + 0x278));
    })
}

/* FightActUnstride state (0x1400f5bb0, rcx = act, act +0x270 = the G unit going back): after the game's own state 0 (unlink
 * every heart, clear 0x8000) log what the Legion pair looks like, so a fight log shows the end-of-turn return (2026-11-19:
 * the user's engine log had no line for it). Log only: nothing is changed. */
static uint64_t gu_unstride_hook(uint8_t *act)
{
    int first = act && *(int32_t *)(act + 0x120) == 0;
    void *gunit = act ? *(void **)(act + 0x270) : NULL;
    uint64_t r = gu_unstride_orig(act);
    if (first && gunit)
        GUARDED("Stride onto Legion return log", {
            int p;
            for (p = 0; p < 2; p++)
                if (g_gu_lg[p].gunit == gunit && g_gu_lg[p].leader && g_gu_lg[p].mate) {
                    uint8_t *l = (uint8_t *)g_gu_lg[p].leader, *m = (uint8_t *)g_gu_lg[p].mate;
                    elog("Stride onto Legion return: G unit %u back; leader %u zone %d flags %08x; mate %u zone %d attached %d heart %d "
                         "still the leader's mate %d", FC_ID(gunit), FC_ID(l), (int)CARD_ZONE(l), FC_FLAGS(l), FC_ID(m), (int)CARD_ZONE(m),
                         (FC_FLAGS(m) & ATTACHED_FLAG) != 0, (FC_FLAGS(m) & GU_HEART_FLAG) != 0, dl_mate_of(l) == m);
                    memset(&g_gu_lg[p], 0, sizeof g_gu_lg[p]);
                }
        })
    return r;
}

/* action 948 (2026-11-19, user: "You pick it"): "your G unit's heart is the chosen card" (CR 10.27.5.1). The choice is a native
 * select in a hidden AUTO row every Legion leader gets at build time (tools/mod_pipeline/g_grants.py legion_heart_row, from
 * donor_build.build_specs): event 186 "when your G unit strides" (a heart hears its VC rows, as retail Chronojet
 * DZ-BT06/FFR17#1), 2+ grade-3-or-less cards on the VC circle (zone 0x360000: the leader and its heart mate), choose one ->
 * 948 on it. The game's own select UI, CPU think, network command and replay carry the pick. 948 makes that card the heart
 * pointer of its owner's vanguard (the G unit) when it is one of that G unit's hearts (flag 0x8000). A CPU player
 * (thinker vtable FighterThinkAI) keeps the rule pick of gu_lg_hearts (higher original power, tie = leader). */
#define GU_ACT_HEART 1948
#define GU_VT_THINK_AI 0x140763a88
typedef void *(*GuThinkFn)(void *slot);
static int (*gu_is_ai_fn)(uint16_t player);                   /* the self test sets it */
static int gu_is_ai(uint16_t player)
{
    uint8_t *g = game();
    void *t;
    if (gu_is_ai_fn) return gu_is_ai_fn(player);
    if (!g || player > 1) return 0;
    t = ((GuThinkFn)RVA(0x1400c6f40))(g + (player + 0x1C) * 0x38 + 0x18);   /* act_think's lookup (0x1400c8840) */
    return t && *(void **)t == (void *)RVA(GU_VT_THINK_AI);
}
static uint8_t *(*gu_vg_live_fn)(uint16_t player);
static uint8_t *gu_vg_live(uint16_t player)
{
    uint8_t *rec;
    if (gu_vg_live_fn) return gu_vg_live_fn(player);
    rec = vanguard_record(player);
    return rec ? (uint8_t *)LIVE(rec) : NULL;
}

static void gu_heart_effect(uint8_t *targets)
{
    GUARDED("action 948 (heart pick)", {
        int n = targets ? *(int32_t *)(targets + 0xC) : 0;
        uint8_t **d = targets ? *(uint8_t ***)(targets + 0x18) : NULL;
        uint8_t *card = (d && n >= 1) ? d[0] : NULL;
        uint16_t p = card && card_owner ? (uint16_t)(card_owner(card) & 1) : 2;
        uint8_t *gunit = p <= 1 ? gu_vg_live(p) : NULL;
        if (!card || !gunit || !(FC_FLAGS(card) & GU_HEART_FLAG)) {
            if (gu_lg_logs++ < 20) elog("Stride onto Legion: action 948 chose no heart card (nothing changed)");
        } else if (gu_is_ai(p)) {
            if (gu_lg_logs++ < 20) elog("Stride onto Legion: player %u is the CPU, the rule pick stays", p);
        } else {
            gu_set_heart(gunit, card);
            if (gu_lg_logs++ < 20) elog("Stride onto Legion: player %u picked heart %u for the G unit %u (action 948)", p, FC_ID(card), FC_ID(gunit));
        }
    })
}

/* ---- a heart's CONT / ACT rows do not work (2026-11-20 tester report: G-TD02/002 Altmile #0 "{CONT}{VC} GB2: your front row
 * units get +5000 during your turn" gave +5000 from under a G unit, "Given to Card" Altmile) --------------------------------
 * CR 6.5.2.2.2-6.5.2.2.3: a heart is no unit and keeps only its power and card name; 11.9.6.1.5: AUTO abilities that trigger
 * on it becoming a heart. The exe's "does this ability work where its card is" test is FightTableAbility vf15 (cont_zone_check
 * 0x1400b03f0, called only through the vtable: cont_collect 0x140326ff7 for CONT, ability_can_activate 0x1400ac715 for ACT /
 * AUTO, + 0x140313e21 / 0x140314ee7): each header circle through circle_check 0x140312ca0, where {VC} = record_in_zone(zone 1),
 * which every card of the VC circle passes, the hearts under a G unit too. Here the vtable slot is wrapped: a CONT (kind 1) or
 * ACT (kind 3) row (ability +0x50 = row +8, the kind getter 0x1400afde0) whose card (0x1400abb50(ability, 0), as vf15 itself
 * asks) has flag 0x8000 works in no zone, circle-less rows too. AUTO rows keep the exe's answer, so a heart still hears event
 * 186 (the hidden Legion heart row of action 948, Chronojet DZ-BT06/FFR17#1).
 * shortcut: hard-coded fight::FightAbility_* classes have their own vf15 and are not gated; wrap theirs if a retail heart card
 * with a hard-coded CONT / ACT ever applies under a G unit. */
#define GU_VF15_SLOT    0x1408026a8ull      /* vtbl_FightTableAbility 0x140802630 + 15 * 8 */
#define GU_VF15_FN      0x1400b03f0ull
typedef uint8_t (*GuZoneFn)(void *ability);
typedef uint8_t *(*GuAbCardFn)(void *ability, int32_t index);
static GuZoneFn gu_zone_orig;
static GuAbCardFn gu_ab_card;
static int gu_zone_ok, gu_zone_logs;

/* the hidden Legion heart-pick row (g_grants.legion_heart_row): action 1948 in step 0 effect 0. FightTableAbility (0x1C30 B,
 * ability_row_lookup 0x1402f43e8) holds its 7144-byte row at +0x48; step 0 at row +0xE0, effects from +0x3C4, action +0x68 */
#define GU_AB_ACTION0   (0x48 + 0xE0 + 0x3C4 + 0x68)
static int gu_heart_pick_row(const uint8_t *ab) { return *(const int16_t *)(ab + GU_AB_ACTION0) == GU_ACT_HEART; }
static int gu_hp_hooked;   /* the card-list hook below; without it the row stays off (the select would softlock again) */

static int gu_heart_row_off(uint8_t *ab)
{
    int32_t kind = *(int32_t *)(ab + 0x50);
    uint8_t *card;
    if (kind != 1 && kind != 3 && kind != 2) return 0;
    card = gu_ab_card(ab, 0);
    if (!card || !(FC_FLAGS(card) & GU_HEART_FLAG)) return 0;
    if (kind != 2) return 1;
    if (!dl_mate_of(card) && !dl_is_mate(card)) return 0;   /* another heart's AUTO: the exe's answer */
    /* a Legion pair heart's AUTO rows stay off (2026-11-22 stopgap), except the hidden heart-pick row for a human player
     * (2026-12-04, user "yes do that fix"): its select now opens the game's card list (gu_hp_list_cb). A CPU keeps the rule pick. */
    return !gu_heart_pick_row(ab) || !gu_hp_hooked || gu_is_ai((uint16_t)(card_owner ? card_owner(card) & 1 : 0));
}

static uint8_t gu_zone_hook(void *ability)
{
    uint8_t r = gu_zone_orig(ability);
    if (r && ability) {
        GUARDED("heart rows (vf15)", {
            if (gu_heart_row_off((uint8_t *)ability)) {
                r = 0;
                if (gu_zone_logs++ < 20)
                    elog("heart: card %u's %s row %d does not work under a G unit (CR 6.5.2.2.3)",
                         FC_ID(gu_ab_card(ability, 0)), *(int32_t *)((uint8_t *)ability + 0x50) == 1 ? "CONT" : *(int32_t *)((uint8_t *)ability + 0x50) == 2 ? "AUTO" : "ACT",
                         *(int32_t *)((uint8_t *)ability + 0x48 + 4));
            }
        })
    }
    return r;
}

static void install_gu_heart_rows(void)
{
    void **slot = (void **)RVA(GU_VF15_SLOT);
    DWORD old;
    gu_ab_card = (GuAbCardFn)RVA(0x1400abb50);
    if (*slot == (void *)RVA(GU_VF15_FN) && VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &old)) {
        gu_zone_orig = (GuZoneFn)RVA(GU_VF15_FN);
        *slot = (void *)gu_zone_hook;
        VirtualProtect(slot, sizeof *slot, old, &old);
        gu_zone_ok = 1;
    }
    elog("2026-11-20 heart rows: a heart's CONT / ACT rows work in no zone %s", gu_zone_ok ? "on" : "OFF (vtable differs)");
}

/* ---- the heart pick opens the game's card list (2026-12-04, port of the Super mod's FIX44-1, our own hook) ------------------
 * 2026-11-22 softlock: the hidden heart-pick row's select ("Select the target of the effect. Remain 1") offered the two hearts
 * on the board, and a heart under a G unit cannot be clicked there. user_ctrl_open_request 0x14015bbc0 (only FighterThinkUser
 * calls it, so never the CPU) copies the request to ctrl +0x148 (r14) and at 0x14015bc90 asks request +0x2AA: set = the popup
 * card list (ctrl +0x3CC = 1), else board clicks unless a candidate sits off the board. When every candidate (request +0x338
 * count + 8-byte cards from +0x340; empty -> the list at +0x4ED0, the game's own order) is a heart, +0x2AA is set first. The
 * hook takes the cmp and the two stack saves after it (18 bytes, nothing RIP-relative), which run unchanged after the callback. */
#define GU_HP_SITE      0x14015bc90ull
static int gu_hp_logs;

static int gu_hp_all_hearts(const uint8_t *req)
{
    const uint8_t *list = req + 0x338;
    int n = *(const int32_t *)list, i;
    if (n <= 0) { list = req + 0x4ED0; n = *(const int32_t *)list; }
    if (n <= 0 || n > 64) return 0;
    for (i = 0; i < n; i++) {
        const uint8_t *c = *(uint8_t *const *)(list + 8 + (size_t)i * 8);
        if (!c || !(FC_FLAGS(c) & GU_HEART_FLAG)) return 0;
    }
    return n;
}

static void gu_hp_list_cb(Regs *r)
{
    GUARDED("heart pick list", {
        uint8_t *req = (uint8_t *)r->r14;
        int n = req && !req[0x2AA] ? gu_hp_all_hearts(req) : 0;
        if (n) {
            req[0x2AA] = 1;
            if (gu_hp_logs++ < 20) elog("Stride onto Legion: the heart select (%d hearts) opens the card list", n);
        }
    })
}

static void install_gu_heart_list(void)
{
    static const uint8_t b[] = {0x41, 0x80, 0xBE, 0xAA, 0x02, 0x00, 0x00, 0x00,     /* cmp byte [r14+0x2aa], 0 */
                                0x48, 0x89, 0x6C, 0x24, 0x50,                       /* mov [rsp+0x50], rbp */
                                0x4C, 0x89, 0x64, 0x24, 0x60};                      /* mov [rsp+0x60], r12 */
    gu_hp_hooked = mid_hook("Stride onto Legion heart pick list", RVA(GU_HP_SITE), b, sizeof b, gu_hp_list_cb);
    elog("2026-12-04 Stride onto Legion: the player picks the heart from the card list %s", gu_hp_hooked ? "on" : "OFF (rule pick only)");
}

static uint8_t t_gu_zone_yes(void *a) { (void)a; return 1; }
static uint8_t t_gu_zone_no(void *a) { (void)a; return 0; }
static uint8_t *t_gu_ab_card_v;
static uint8_t *t_gu_ab_card(void *a, int32_t i) { (void)a; (void)i; return t_gu_ab_card_v; }

static void self_test_gu_heart_rows(void)
{
    static uint8_t ab[0x80], card[0x100];
    GuZoneFn z0 = gu_zone_orig; GuAbCardFn c0 = gu_ab_card;
    elog("self test: heart rows (gunits.c)");
    CHECK(gu_zone_ok, "heart rows: FightTableAbility vf15 (0x1400b03f0) wrapped");
    gu_zone_orig = t_gu_zone_yes; gu_ab_card = t_gu_ab_card; t_gu_ab_card_v = card;
    memset(ab, 0, sizeof ab); memset(card, 0, sizeof card);
    FC_FLAGS(card) = GU_HEART_FLAG;
    *(int32_t *)(ab + 0x50) = 1;
    CHECK(gu_zone_hook(ab) == 0, "heart rows: a heart's CONT works in no zone");
    *(int32_t *)(ab + 0x50) = 3;
    CHECK(gu_zone_hook(ab) == 0, "heart rows: a heart's ACT works in no zone");
    *(int32_t *)(ab + 0x50) = 2;
    CHECK(gu_zone_hook(ab) == 1, "heart rows: a heart's AUTO keeps the exe's answer (event 186 heart row, Chronojet)");
    *(int32_t *)(ab + 0x50) = 1; FC_FLAGS(card) = 0;
    CHECK(gu_zone_hook(ab) == 1, "heart rows: the CONT of a card that is no heart works");
    gu_zone_orig = t_gu_zone_no; FC_FLAGS(card) = GU_HEART_FLAG;
    CHECK(gu_zone_hook(ab) == 0, "heart rows: out of its zone stays out");
    gu_zone_orig = t_gu_zone_yes; t_gu_ab_card_v = NULL;
    CHECK(gu_zone_hook(ab) == 1, "heart rows: an ability with no card keeps the exe's answer");
    gu_zone_orig = z0; gu_ab_card = c0;
}

static void install_gu_legion(void)
{
    static const uint8_t us_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x74, 0x24, 0x10, 0x48, 0x89, 0x7C, 0x24, 0x18};
    static const uint8_t bytes[] = {0x48, 0x8B, 0x07, 0xBA, 0x05, 0x00, 0x00, 0x00, 0x48, 0x8B, 0xCF, 0xFF, 0x90, 0x28, 0x01, 0x00, 0x00};
    gu_set_heart = (GuSetHeartFn)RVA(0x140119680);
    gu_orig_power = (GuPowerFn)RVA(0x1401163a0);
    gu_face_up = (GuCardFn)RVA(0x1401196e0);
    gu_stand = (GuCardFn)RVA(0x1401197f0);
    gu_flag_set = (GuFlagFn)RVA(0x1401198c0);
    gu_link = (GuLinkFn)RVA(0x140114c30);
    gu_lg_hooked = mid_hook("Stride onto Legion (both hearts)", RVA(GU_LG_SITE), bytes, sizeof bytes, gu_lg_cb);
    if (gu_lg_hooked)
        gu_unstride_orig = (ActFn)hook("Unstride (Stride onto Legion return log)", RVA(0x1400f5bb0), us_bytes, sizeof us_bytes,
                                       (void *)gu_unstride_hook);
    elog("2026-11-19 Stride onto Legion: leader + mate are hearts %s", gu_lg_hooked ? "on" : "OFF");
}

static void *t_gu_heart;
static int t_gu_links, t_gu_flags;
static void t_gu_set_heart(void *g, void *h) { (void)g; t_gu_heart = h; }
static int32_t t_gu_power(void *c) { return *(int32_t *)((uint8_t *)c + 0x90); }
static void t_gu_card(void *c) { (void)c; }
static void t_gu_flag(void *c, uint32_t f, uint8_t on) { if (on) FC_FLAGS(c) |= f; else FC_FLAGS(c) &= ~f; t_gu_flags++; }
static void t_gu_link(void *a, void *b) { (void)a; (void)b; t_gu_links++; }
static uint16_t t_gu_owner(void *c) { (void)c; return 1; }
static uint8_t *t_gu_vg;
static int t_gu_ai_v;
static uint8_t *t_gu_vg_live(uint16_t p) { (void)p; return t_gu_vg; }
static int t_gu_ai(uint16_t p) { (void)p; return t_gu_ai_v; }

static void *t_gu_dropped;
static void t_gu_status_drop(void *list, void *ability) { (void)list; t_gu_dropped = ability; }

static void self_test_gu_legion(void)
{
    static uint8_t leader[0x100], mate[0x100], gunit[0x100], st[STATUS_SIZE];
    static uint8_t *links[1];
    GuSetHeartFn sh0 = gu_set_heart; GuPowerFn p0 = gu_orig_power; GuCardFn f0 = gu_face_up, s0 = gu_stand;
    GuFlagFn fl0 = gu_flag_set; GuLinkFn l0 = gu_link;
    OwnerFn ow0 = card_owner;
    elog("self test: Stride onto Legion (gunits.c)");
    card_owner = t_gu_owner;
    gu_set_heart = t_gu_set_heart; gu_orig_power = t_gu_power; gu_face_up = t_gu_card; gu_stand = t_gu_card;
    gu_flag_set = t_gu_flag; gu_link = t_gu_link;
    memset(leader, 0, sizeof leader); memset(mate, 0, sizeof mate); memset(gunit, 0, sizeof gunit); memset(st, 0, sizeof st);
    t_gu_heart = NULL; t_gu_links = 0;
    gu_lg_hearts(gunit, leader);
    CHECK(t_gu_links == 0 && t_gu_heart == NULL, "Legion stride: no mate -> the exe's one heart stays");
    *(void **)st = mate; *(int32_t *)(st + 0x1C) = 141; *(int32_t *)(st + 0x14) = DL_END;
    FC_STATUS_N(leader) = 1; FC_STATUS(leader) = st;
    FC_FLAGS(mate) = ATTACHED_FLAG; links[0] = leader; FC_LINKS_N(mate) = 1; FC_LINKS(mate) = links;
    CHECK(dl_active_mate(mate) == 1, "Legion stride: before, the mate is one of your vanguards");
    *(int32_t *)(leader + 0x90) = 11000; *(int32_t *)(mate + 0x90) = 9000;
    gu_lg_hearts(gunit, leader);
    CHECK(t_gu_links == 1 && t_gu_heart == leader && (FC_FLAGS(mate) & GU_HEART_FLAG), "Legion stride: the mate is linked as a heart, the stronger leader is picked");
    CHECK(dl_active_mate(mate) == 0 && dl_mate_of(leader) == mate, "Legion stride: a heart mate is no vanguard, still the leader's mate");
    gu_lg_hearts(gunit, leader);
    CHECK(t_gu_links == 1, "Legion stride: a mate that is already a heart is not linked twice");
    FC_FLAGS(mate) &= ~GU_HEART_FLAG;      /* unstride: the exe clears 0x8000 -> Legion again */
    CHECK(dl_active_mate(mate) == 1, "Legion stride: after unstride the mate is a vanguard in Legion again");
    *(int32_t *)(mate + 0x90) = 13000; t_gu_heart = NULL;
    gu_lg_hearts(gunit, leader);
    CHECK(t_gu_heart == mate, "Legion stride: a stronger mate gives the G unit its name and power");
    FC_FLAGS(mate) &= ~GU_HEART_FLAG; *(int32_t *)(mate + 0x90) = 11000;
    gu_lg_hearts(gunit, leader);
    CHECK(t_gu_heart == leader, "Legion stride: a tie -> the leader");
    CHECK(g_gu_lg[1].leader == leader && g_gu_lg[1].mate == mate && g_gu_lg[1].gunit == gunit, "Legion stride: the pair is noted for the return log");
    {   /* 948: the player's pick; the CPU keeps the rule pick; a card that is no heart changes nothing */
        static uint8_t list[0x20];
        static uint8_t *one[1];
        t_gu_vg = gunit; gu_vg_live_fn = t_gu_vg_live; gu_is_ai_fn = t_gu_ai;
        FC_FLAGS(mate) |= GU_HEART_FLAG; t_gu_heart = leader;
        one[0] = mate; *(int32_t *)(list + 0xC) = 1; *(uint8_t ***)(list + 0x18) = one;
        t_gu_ai_v = 0;
        gu_heart_effect(list);
        CHECK(t_gu_heart == mate, "948: the human player's chosen heart (the mate) gives the G unit its name and power");
        t_gu_heart = leader; t_gu_ai_v = 1;
        gu_heart_effect(list);
        CHECK(t_gu_heart == leader, "948: a CPU player keeps the rule pick");
        t_gu_ai_v = 0; FC_FLAGS(mate) &= ~GU_HEART_FLAG;
        gu_heart_effect(list);
        CHECK(t_gu_heart == leader, "948: a card that is no heart changes nothing");
        *(int32_t *)(list + 0xC) = 0;
        gu_heart_effect(list);
        CHECK(t_gu_heart == leader, "948: nothing chosen changes nothing");
        gu_vg_live_fn = NULL; gu_is_ai_fn = NULL;
    }
    {   /* 2026-12-05: Stride over a deleted vanguard: the delete's statuses leave the heart, the note goes, face up */
        static uint8_t heart[0x200], other[0x200], ents[STATUS_SIZE * 2], ab_del[8], ab_other[8];
        memset(heart, 0, sizeof heart); memset(other, 0, sizeof other); memset(ents, 0, sizeof ents);
        *(int32_t *)(heart + 0x68 + 0xC) = 2; *(uint8_t **)(heart + 0x68 + 0x18) = ents;
        *(int32_t *)(ents + 0x1C) = 1; *(uint8_t **)(ents + 0x48) = ab_other;
        *(int32_t *)(ents + STATUS_SIZE + 0x1C) = 0x67; *(uint8_t **)(ents + STATUS_SIZE + 0x48) = ab_del;
        delete_fight_reset(); g_del[0].card = heart; g_del[0].owner = 0; g_del[0].until = 99;
        t_gu_dropped = NULL; gu_status_drop = t_gu_status_drop;
        CHECK(gu_delete_heart(heart) == 1 && t_gu_dropped == ab_del && !delete_noted(heart) && (FC_FLAGS(heart) & DEL_FACE_UP),
              "delete: a deleted vanguard that becomes a heart loses the delete (its ability's statuses, the note; face up)");
        t_gu_dropped = NULL;
        CHECK(gu_delete_heart(other) == 0 && t_gu_dropped == NULL, "delete: a heart that was not deleted is left alone");
        gu_status_drop = NULL; delete_fight_reset();
    }
    memset(g_gu_lg, 0, sizeof g_gu_lg);
    gu_set_heart = sh0; gu_orig_power = p0; gu_face_up = f0; gu_stand = s0; gu_flag_set = fl0; gu_link = l0; card_owner = ow0;
}

/* 2026-11-22 (user: Stride onto a Legion froze the game; tools/addon/patch_legion_stride_loop_20261122.py): the exe's attached-card
 * rule check sub_1400d5290 lists every card with the attached flag whose link is not a same-owner vanguard for unattaching. A Legion
 * mate that is a heart of the G unit is linked to its leader, a heart now, so it was listed every frame and unattach_hook kept it:
 * an endless loop. At 0x1400d54da (rbx = the card record, +0xD0 = live card) such a mate goes to the next link (0x1400d54f5). */
static int gu_lg_check_logs;
static int gu_lg_check_skip(uint8_t *card)
{
    return card && (FC_FLAGS(card) & GU_HEART_FLAG) && dl_is_mate(card);
}
static void gu_lg_check_cb(Regs *r)
{
    GUARDED("Stride onto Legion rule check", {
        uint8_t *card = r->rbx ? *(uint8_t **)(r->rbx + 0xD0) : NULL;
        if (gu_lg_check_skip(card)) {
            r->resume = (uint64_t)RVA(0x1400d54f5);
            if (gu_lg_check_logs++ < 3) elog("Stride onto Legion: heart mate %u stays (attached-card rule check skipped)", FC_ID(card));
        }
    })
}

static void install_gunits(void)
{
    static const uint8_t allowed_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x48, 0x89, 0x6C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18};
    static const uint8_t stride_bytes[] = {0x40, 0x55, 0x48, 0x83, 0xEC, 0x20, 0x48, 0x8B, 0xE9, 0x41, 0xB1, 0x01, 0x48, 0x8B, 0x89, 0x18, 0x9A, 0x00, 0x00};
    static const uint8_t step_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x18, 0x48, 0x89, 0x6C, 0x24, 0x20, 0x56, 0x57, 0x41, 0x54, 0x41, 0x56};
    static const uint8_t guard_bytes[] = {0x40, 0x53, 0x55, 0x48, 0x81, 0xEC, 0xC8, 0x0B, 0x00, 0x00, 0x33, 0xED, 0x48, 0x8B, 0xD9};
    static const uint8_t editor_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18, 0x48, 0x89, 0x7C, 0x24, 0x20};
    {   /* v10.6.150: full replacement of the "is a G unit" check (see gunit_is_g_hook); the trampoline is never called */
        static const uint8_t is_g_bytes[] = {0x48, 0x89, 0x5C, 0x24, 0x08, 0x57, 0x48, 0x83, 0xEC, 0x20, 0x8B, 0x19, 0x48, 0x8B, 0x3D,
                                             0x9D, 0x5A, 0x98, 0x00};
        if (!hook("G unit check (editor refuse popup)", RVA(GUNIT_IS_G_SITE), is_g_bytes, sizeof is_g_bytes, (void *)gunit_is_g_hook))
            elog("G unit check: not replaced, a 5th copy of a vintage G unit shows the ride deck popup");
    }
    {   /* v10.6.150: vintage recipes keep their G units (see gunit_recipe_hook) */
        static const uint8_t recipe_bytes[] = {0x48, 0x89, 0x54, 0x24, 0x10, 0x53, 0x55, 0x56, 0x57, 0x41, 0x54, 0x41, 0x55, 0x41, 0x56,
                                               0x41, 0x57};
        gunit_recipe_game = (GUnitRecipeFn)hook("G deck from a vintage recipe", RVA(GUNIT_RECIPE_SITE), recipe_bytes,
                                                sizeof recipe_bytes, (void *)gunit_recipe_hook);
    }
    gunit_allowed_game = (GUnitAllowedFn)hook("G unit ride deck check", RVA(GUNIT_ALLOWED_SITE), allowed_bytes, sizeof allowed_bytes, gunit_allowed_hook);
    gunit_stride_game = (GUnitStrideFn)hook("G unit Stride check", RVA(GUNIT_STRIDE_SITE), stride_bytes, sizeof stride_bytes, gunit_stride_hook);
    {   /* 2026-11-22: a Legion heart mate is not unattached by the rule check (gu_lg_check_cb) */
        static const uint8_t lc_bytes[] = {0x48, 0x8B, 0x93, 0xD0, 0x00, 0x00, 0x00, 0x8B, 0x45, 0xAB, 0xFF, 0xC0, 0x89, 0x45, 0xAB};
        mid_hook("Stride onto Legion: heart mate rule check", RVA(0x1400d54da), lc_bytes, sizeof lc_bytes, gu_lg_check_cb);
    }
    gunit_step_game = (GUnitStepFn)hook("G unit Stride list", RVA(0x1400de080), step_bytes, sizeof step_bytes, gunit_step_hook);
    gunit_guard_game = (GUnitStepFn)hook("G guard request", RVA(0x1400d42b0), guard_bytes, sizeof guard_bytes, gunit_guard_hook);
    {
        static const uint8_t want[] = {0x75, 0x23};     /* the cycle's "format 1 only" */
        uint8_t *site = (uint8_t *)RVA(0x140368177);
        DWORD old;
        if (memcmp(site, want, sizeof want) == 0 && VirtualProtect(site, sizeof want, PAGE_EXECUTE_READWRITE, &old)) {
            site[0] = site[1] = 0x90;
            VirtualProtect(site, sizeof want, old, &old);
        } else elog("G deck tab: tab cycle not as expected, NOT changed");
    }
    gunit_editor_game = (GUnitEditorFn)hook("G unit deck editor", RVA(GUNIT_EDITOR_SITE), editor_bytes, sizeof editor_bytes, gunit_editor_hook);
    if (gunit_editor_game && df_hooked) {
        gu_prev_visible = df_ext_visible;
        gu_prev_ui = df_ext_ui;
        gu_prev_message = df_ext_message;
        df_ext_visible = gu_ext_visible;
        df_ext_ui = gu_ext_ui;
        df_ext_message = gu_on_message;
    }
    install_gu_legion();
    install_gu_heart_rows();
    install_gu_heart_list();
    elog("v10.6.126 G units: deck check %s, Stride %s, panel %s", gunit_allowed_game ? "on" : "OFF", gunit_stride_game ? "on" : "OFF",
         gunit_editor_game && df_hooked ? "on" : "OFF");
}

/* the player's heart pick (row 1948 back for a human, CPU keeps the rule pick) + the card list hook */
static void self_test_gu_heart_list(void)
{
    static uint8_t ab[0x600], leader[0x100], mate[0x100], st[STATUS_SIZE], req[0x4F00];
    static uint8_t *links[1];
    GuZoneFn z0 = gu_zone_orig; GuAbCardFn c0 = gu_ab_card;
    OwnerFn ow0 = card_owner;
    int h0 = gu_hp_hooked;
    Regs r;
    elog("self test: Stride onto Legion heart pick list (gunits.c)");
    CHECK(gu_hp_hooked && RVA(GU_HP_SITE)[0] == 0xFF, "heart pick: user_ctrl_open_request 0x14015bc90 hooked (card list)");
    gu_zone_orig = t_gu_zone_yes; gu_ab_card = t_gu_ab_card; t_gu_ab_card_v = leader;
    card_owner = t_gu_owner; gu_is_ai_fn = t_gu_ai; gu_hp_hooked = 1;
    memset(ab, 0, sizeof ab); memset(leader, 0, sizeof leader); memset(mate, 0, sizeof mate); memset(st, 0, sizeof st);
    *(void **)st = mate; *(int32_t *)(st + 0x1C) = 141; *(int32_t *)(st + 0x14) = DL_END;   /* leader + mate = a Legion pair */
    FC_STATUS_N(leader) = 1; FC_STATUS(leader) = st;
    links[0] = leader; FC_LINKS_N(mate) = 1; FC_LINKS(mate) = links;
    FC_FLAGS(leader) = GU_HEART_FLAG; FC_FLAGS(mate) = ATTACHED_FLAG | GU_HEART_FLAG;
    *(int32_t *)(ab + 0x50) = 2;
    *(int16_t *)(ab + GU_AB_ACTION0) = GU_ACT_HEART;
    t_gu_ai_v = 0;
    CHECK(dl_mate_of(leader) == mate && gu_zone_hook(ab) == 1, "heart pick: the human player's hidden heart-pick row (1948) works under the G unit");
    t_gu_ai_v = 1;
    CHECK(gu_zone_hook(ab) == 0, "heart pick: the CPU's heart-pick row stays off (rule pick)");
    t_gu_ai_v = 0; gu_hp_hooked = 0;
    CHECK(gu_zone_hook(ab) == 0, "heart pick: without the card list hook the row stays off (no softlock)");
    gu_hp_hooked = 1;
    *(int16_t *)(ab + GU_AB_ACTION0) = 5;
    CHECK(gu_zone_hook(ab) == 0, "heart pick: a Legion heart's other AUTO rows stay off");
    *(int32_t *)(ab + 0x50) = 1;
    CHECK(gu_zone_hook(ab) == 0, "heart pick: a Legion heart's CONT still works in no zone");

    memset(req, 0, sizeof req); memset(&r, 0, sizeof r);
    r.r14 = (uint64_t)req;
    *(int32_t *)(req + 0x338) = 2; *(uint8_t **)(req + 0x340) = leader; *(uint8_t **)(req + 0x348) = mate;
    gu_hp_list_cb(&r);
    CHECK(req[0x2AA] == 1, "heart pick: a select over two hearts opens the card list (request +0x2AA)");
    req[0x2AA] = 0; FC_FLAGS(mate) = ATTACHED_FLAG;
    gu_hp_list_cb(&r);
    CHECK(req[0x2AA] == 0, "heart pick: a select with a card that is no heart keeps the game's choice");
    FC_FLAGS(mate) = ATTACHED_FLAG | GU_HEART_FLAG;
    *(int32_t *)(req + 0x338) = 0; *(int32_t *)(req + 0x4ED0) = 2;
    *(uint8_t **)(req + 0x4ED8) = mate; *(uint8_t **)(req + 0x4EE0) = leader;
    gu_hp_list_cb(&r);
    CHECK(req[0x2AA] == 1, "heart pick: the game's second candidate list (+0x4ED0) counts too");
    req[0x2AA] = 0; *(int32_t *)(req + 0x4ED0) = 0;
    gu_hp_list_cb(&r);
    CHECK(req[0x2AA] == 0, "heart pick: no candidates -> nothing changed");
    gu_zone_orig = z0; gu_ab_card = c0; card_owner = ow0; gu_is_ai_fn = NULL; gu_hp_hooked = h0;
}

static void self_test_gunits(void)
{
    {   /* 2026-11-22 Legion stride loop: only a heart flag on a non-mate is not skipped */
        static uint8_t c[0x200];
        memset(c, 0, sizeof c);
        FC_FLAGS(c) = GU_HEART_FLAG;
        CHECK(!gu_lg_check_skip(c) && !gu_lg_check_skip(NULL), "Legion stride loop: a heart that is no D-Legion mate is still checked");
    }
    CHECK(!gunit_free_of_ride_deck(0) && !gunit_free_of_ride_deck(0x7FFFFFFF), "G units: unknown cards keep the ride deck check");
    CHECK(gb_on_button(GB_X1 - 1, GB_Y1 - 1) && !gb_on_button(GB_X0 - 1, GB_Y0), "G units: G GUARD button");
    self_test_gu_legion();
    self_test_gu_heart_rows();
    self_test_gu_heart_list();
}
