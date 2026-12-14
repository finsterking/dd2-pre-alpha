"""2026-12-07 (G Super-rows session, after the pack session's 'install done'): The Purge drive, High Flame free Stride, Heritage.
Run from anywhere: C:/Python314/python.exe -X utf8 stage_heritage_purge.py

- G-BT13/003 The Purge #2 (user: GB3 drive wrong): its CONT is drive -3 + action 918 stat 23 (drive per opponent damage). The engine's
  918-in-a-CONT handled stats 1-3 only (status_of_effect + gc1_per_zone_perx), so drive -3 stood alone = drive 0. Engine fix: stat 23.
- G-BT13/073 High Flame #1 (user: retired it, the Stride was not free): action 312 -> status 168 kept the Super row's filter
  (replace 2 / value 2 = name part Overlord); the exe asks status 168 with NO card (0x140112a30(.., 0xA8, NULL, 1) at 0x1402df2ea,
  0x140322d75, 0x1401465f3), so a filtered status never matches. Data fix: no filter (INEXACT: the next Stride of ANY G unit is free).
- G-BT14/005 Chronovisor Heritage #1 (user: "Yes, build Heritage") + hidden #2: gc1.c action 1977 / condition 1097.
"""
import json
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
SETS, GT, ADDON = MS / "sets", MS / "output" / "engines" / "engine_g_test", MS / "tools" / "addon"


def edit(p, old, new, count=1):
    raw = p.read_bytes()
    crlf = b"\r\n" in raw
    s = raw.decode("utf8").replace("\r\n", "\n")
    assert s.count(old) == count, (p.name, old[:80], s.count(old))
    s = s.replace(old, new)
    if crlf:
        s = s.replace("\n", "\r\n")
    p.write_bytes(s.encode("utf8"))
    print("ok", p.name, "|", old[:60].replace("\n", " "))


def card(rel):
    f = next(SETS.glob(rel))
    return f, json.loads(f.read_text(encoding="utf8"))


def save(f, d):
    f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("ok", f.name)


# ---------------------------------------------------------------- data
# High Flame (user report) + the same-pattern siblings the sweep found (built rows with 312 + a filter); G-EB03/019 Gaoield #1 (a
# CONT "this card may Stride free", filter = its own name) is left: clearing it would free every G unit -> exact engine piece later
for rel, idx, src, name in (("g_bt13_*/cards/kagero/G-BT13_073_doom_bringer_high_flame.json", 1, "super:17115#1", "Overlord"),
                            ("g_bt09_*/cards/spike_brothers/G-BT09_037_dudley_jetter.json", 0, "super:14776#0", "Dudley"),
                            ("g_chb01_*/cards/neo_nectar/G-CHB01_040_amaryllis_musketeer_tatiana.json", 0, "super:14929#0", "Musketeer")):
    f, d = card(rel)
    ab = d["abilities"][idx]
    assert ab["from"] == src, (rel, ab["from"])
    ab["set"] = {**ab.get("set", {}), "steps[0].effects[0].replace": 0, "steps[0].effects[0].replace_value": 0}
    ab["_note"] = (f"Super mod row {d['code']}#{idx}: RC AUTO at the beginning of your ride phase (9), cost retire this unit, action 312 "
                   "= player status 168 CanNextStrideWithoutPayingCost until end of turn. 2026-12-07 user (G-BT13/073 High Flame): "
                   f"retired it, the Stride still cost: the Super's filter ('{name}' G unit) stayed on the status and the exe asks status "
                   "168 with no card (0x140112a30(.., 0xA8, NULL, 1)), so it never matched -> filter cleared = retail D-SS10/001 #0's "
                   "effect (312 on 0x260001, duration 1, no filter: 'the next time you Stride')")
    ab["_close"] = f"INEXACT (shortcut): the next Stride of ANY G unit is free this turn, not only a '{name}' one (the exe cannot test the G unit's name)"
    save(f, d)

HERITAGE_1 = {"from": "BT01/073#0",
    "set": {"circle_count": 1, "circle": 23, "triggers[0].event": 1955, "steps": 3,
            "steps[0].conditions_count": 1, "steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002",
            "steps[0].conditions[0].filters": 2, "steps[0].conditions[0].filter": 7, "steps[0].conditions[0].filter_value": 127,
            "steps[0].conditions[0].filter2": 3, "steps[0].conditions[0].filter2_value": 26405,
            "steps[0].conditions[0].count": 4, "steps[0].conditions[0].count_compare": 1,
            "steps[0].selects_count": 1, "steps[0].selects[0].number": "0x10020", "steps[0].effects_count": 0,
            "steps[1].conditions_count": 1, "steps[1].conditions[0].kind": 18, "steps[1].conditions[0].count": 0,
            "steps[1].selects_count": 1, "steps[1].selects[0].zone": "0x470002", "steps[1].selects[0].filters": 2,
            "steps[1].selects[0].filter": 7, "steps[1].selects[0].filter_value": 127, "steps[1].selects[0].filter2": 3,
            "steps[1].selects[0].filter2_value": 26405, "steps[1].selects[0].number": "0x40001",
            "steps[1].effects_count": 1, "steps[1].effects[0].target": "0x1b0000", "steps[1].effects[0].action": 1957,
            "steps[2].conditions_count": 2, "steps[2].conditions[0].kind": 18, "steps[2].conditions[0].count": 0,
            "steps[2].conditions[1].kind": 7, "steps[2].conditions[1].zone": "0x1b0000",
            "steps[2].conditions[1].count": 4, "steps[2].conditions[1].count_compare": 1,
            "steps[2].effects_count": 1, "steps[2].effects[0].target": "0x230000", "steps[2].effects[0].action": 1977},
    "_note": "2026-12-07 (user: 'Yes, build Heritage'; the Super's 1052 + cost 1033): G zone AUTO (circle 23) on event 1955 (this card "
             "into the G zone from VC). Step 0: four other face-up Zodiac Time Beasts (race 127, filter 3 = not named Chronovisor "
             "Heritage) or the ability ends; 'you may' (select 0x10020, retail DZ-SS03/002 #0 shape). Steps 1 / 2 need option 0 (yes, "
             "condition 18). Step 1: choose four, 1957 turns them face down. Step 2: four were chosen -> gc1.c 1977 = additional turn (910's push) with its ride phase skipped (the queued turn's +0x33F1) + "
             "this card noted for hidden row #2",
    "_close": "INEXACT (shortcut): the cost is paid as an effect ('you may' + choose + turn face down); other face-up copies of "
              "Chronovisor Heritage cannot be chosen for it (filter 3 = by name). Checked by the tools, not seen in game",
    "_hand": True}
HERITAGE_2 = {"from": "BT01/073#0",
    "set": {"circle_count": 1, "circle": 23, "triggers[0].event": 58, "steps[0].conditions_count": 1,
            "steps[0].conditions[0].kind": 1097, "steps[0].effects[0].target": "0x230000", "steps[0].effects[0].action": 1968},
    "_note": "Heritage #1's delayed part: at the beginning of your main phase (58; event_core_walk walks the G zone) of the additional "
             "turn 1977 queued for THIS card (condition 1097), gunits.c 1968 Strides this card on your VC (FightActStride, no cost)",
    "_close": "exact (checked by the tools, not seen in game)", "text": "", "text_jp": "", "_hidden": True, "_hand": True}
f, d = card("g_bt14_*/cards/gear_chronicle/G-BT14_005_chronovisor_heritage.json")
ab = d["abilities"]
assert len(ab) == 2 and ab[1].get("_fallback"), [a.get("from") for a in ab]
ab[1] = {**HERITAGE_1, "text": ab[1]["text"], "text_jp": ab[1].get("text_jp", "")}
ab.append(HERITAGE_2)
save(f, d)
edit(SETS / "g_bt14_divine_dragon_apocrypha" / "_data" / "hand_encodings.py",
     "                                                         \"steps[0].conditions[0].count\": 2, \"steps[0].conditions[0].count_compare\": 1}}\n",
     "                                                         \"steps[0].conditions[0].count\": 2, \"steps[0].conditions[0].count_compare\": 1}}\n"
     "# g-text-only 2026-12-07 (user: 'Yes, build Heritage'): G-BT14/005 Chronovisor Heritage #1 + hidden #2 = gc1.c 1977 / 1097 + 1968\n"
     "# (rows as written to cards/gear_chronicle/G-BT14_005_chronovisor_heritage.json by notes/handoffs/g_text_only_20261207/"
     "stage_heritage_purge.py)\n"
     "HAND.setdefault(\"G-BT14/005\", {})[1] = " + repr({k: v for k, v in HERITAGE_1.items() if k != "_hand"}) + "\n"
     "HIDDEN[\"G-BT14/005\"] = [" + repr({k: v for k, v in HERITAGE_2.items() if k not in ("_hand", "_hidden", "text", "text_jp")}) + "]\n")

park = MS / "notes" / "sets" / "g_parked_abilities.json"
pk = json.loads(park.read_text(encoding="utf8"))
assert "G-BT14/005#1" in pk, "Heritage #1 is no longer parked?"
del pk["G-BT14/005#1"]
park.write_bytes((json.dumps(pk, ensure_ascii=False, indent=1) + "\n").replace("\n", "\r\n").encode("utf8"))   # its own format
print("ok unparked G-BT14/005#1")

# ---------------------------------------------------------------- engine (engine_g_test; compile check: H:\claude\cc_check.bat)
gc1, eng = GT / "gc1.c", GT / "vgdd2_engine.c"
edit(gc1, "static int32_t g_gc1_ride_vc_turn[2];                          /* condition 1081 (G-BT06/104, defined below) */\n",
     "static int32_t g_gc1_ride_vc_turn[2];                          /* condition 1081 (G-BT06/104, defined below) */\n"
     "#define GC1_COND_HERITAGE 1097                                  /* g-text-only 2026-12-07: G-BT14/005 Heritage (defined with 1977) */\n"
     "static uint8_t gc1_heritage_cond(void *ctx);\n"
     "static void gc1_heritage_reset(void);\n")
edit(gc1, "        } else if (kind == 1081) {                    /* G-BT06/104: no unit placed on the opponent's VC in the ride phase */\n",
     "        } else if (kind == GC1_COND_HERITAGE) {      /* g-text-only: this card's additional turn from action 1977 (Heritage) */\n"
     "            r = gc1_heritage_cond(ctx);\n"
     "        } else if (kind == 1081) {                    /* G-BT06/104: no unit placed on the opponent's VC in the ride phase */\n")
edit(gc1, "    gc1_success_reset();\n    gc1_cost_pieces_reset();\n",
     "    gc1_success_reset();\n    gc1_cost_pieces_reset();\n    gc1_heritage_reset();   /* g-text-only 2026-12-07: 1977 / 1097 */\n")
# The Purge: 918 in a CONT for stat 23 (drive) too
edit(gc1, " * by dzbt11_e4.c x4_perx_hook): here = (cards the effect's own condition selector finds / per) x amount2, per = amount bits\n",
     " * by dzbt11_e4.c x4_perx_hook): here = (cards the effect's own condition selector finds / per) x amount2, per = amount bits\n"
     " * (2026-12-07 user, G-BT13/003 The Purge drive 0 at GB3: stat 23 = drive too; its CONT is drive -3 + 918 drive per card)\n")
edit(gc1, "        if (stat >= 1 && stat <= 3 && player <= 1)   /* g-gaps P6: no cond zone -> the number in cond_count, as the effect path */\n",
     "        if (((stat >= 1 && stat <= 3) || stat == 23) && player <= 1)   /* g-gaps P6: no cond zone -> the number in cond_count, as the effect path */\n")
edit(gc1, "        CHECK(status_of_effect(eff) == ((int32_t *)RVA(0x140802920))[3], \"918 CONT: critical -> the status kind of action 3\");\n    }\n",
     "        CHECK(status_of_effect(eff) == ((int32_t *)RVA(0x140802920))[3], \"918 CONT: critical -> the status kind of action 3\");\n"
     "        *(int32_t *)(eff + 0x6C) = 23; *(int32_t *)(eff + 0x70) = 1; t_gc1_zc_n = 3;\n"
     "        CHECK(status_of_effect(eff) == ((int32_t *)RVA(0x140802920))[23] && gc1_per_zone_perx(rec, NULL, eff, 23) == 3,\n"
     "              \"918 CONT: drive (stat 23) = 3 cards x 1, G-BT13/003 The Purge\");\n"
     "    }\n")
edit(gc1, "static void self_test_gc1_p2_table(void);   /* 2026-12-07: P2 offer row from the ability table */\n",
     "static void self_test_gc1_p2_table(void);   /* 2026-12-07: P2 offer row from the ability table */\n"
     "static void self_test_gc1_heritage(void);   /* g-text-only 2026-12-07: 1977 / 1097 (Heritage) */\n")
edit(gc1, "    self_test_gc1_p2_table();      /* user game 2026-12-07: P2 offer from the ability table */\n",
     "    self_test_gc1_p2_table();      /* user game 2026-12-07: P2 offer from the ability table */\n"
     "    self_test_gc1_heritage();      /* g-text-only: 1977 additional turn without its ride phase, 1097 */\n")
HERITAGE_C = r'''
/* ---- g-text-only 2026-12-07: action 1977 / condition 1097, G-BT14/005 Chronovisor Heritage #1 (the Super's 1052) -------------
 * "you get an additional turn. Skip the ride phase of that additional turn, and at the beginning of the main phase, [Stride] this
 * card on your (VC)."
 *   action 1977     extraturn.c's 910 push (retail Liael=Odium 0x140090f50 appends a TURN_DATA node at the queue tail: list game
 *                   +0x3400, tail +0x3428, count +0x3414, skipped when full) and byte 1 of the new node's flags dword (+0x28) set.
 *                   The turn change pops the head node and copies that dword to game +0x33F0 (0x1400da1e2 mov ebp,[rax+0x28] ->
 *                   0x1400da27f), so game +0x33F1 = 1 on that turn; after the draw phase 0x1400d8ecc sets phase 4 (main) instead
 *                   of 3 (ride) when +0x33F1 is set: the game's own SkipRidePhase flag (the retail hardcoded ability 0x1400911b0
 *                   sets it for the current turn). The push writes 1 (byte 0 = additional turn); nothing else writes +0x33F1.
 *                   Notes (player, this card, that turn's number = TURN_NO + nodes queued before + 1: FIFO, one pop per turn).
 *   condition 1097  the ability's card is the one 1977 noted for its player, on that turn, in that player's turn. Heritage's hidden
 *                   row #2: circle 23, event 58 (event_core_walk walks the G zone), then gunits.c 1968 Strides this card.
 * The Super set +0x33F1 after StartTurn instead (their p12r_after_turn_store); ours rides in the queued record. */
#define GC1_ACT_HERITAGE 1977
#define GC1_TQ_COUNT(g)  (*(int32_t *)((g) + 0x3414))
#define GC1_TQ_TAIL(g)   (*(uint8_t **)((g) + 0x3428))
#define GC1_TQ_SKIP_RIDE 0x100u                        /* node flags byte 1 -> game +0x33F1 SkipRidePhase */
static struct { void *card; int32_t turn; } g_gc1_heritage[2];
typedef int (*Gc1ExtraTurnFn)(uint16_t player);
static Gc1ExtraTurnFn gc1_extra_turn_fn;               /* the self test sets it; NULL = extraturn.c's 910 push */

static void gc1_heritage_reset(void) { memset(g_gc1_heritage, 0, sizeof g_gc1_heritage); }

static void gc1_heritage_effect(void)
{
    uint8_t *g = game(), *src = (uint8_t *)gc1_src_live(), *node = NULL;
    uint16_t p;
    int32_t before;
    if (!g || !src || !card_owner) return;
    p = (uint16_t)(card_owner(src) & 1);
    before = GC1_TQ_COUNT(g);
    if (!(gc1_extra_turn_fn ? gc1_extra_turn_fn : extra_turn_effect)(p) || GC1_TQ_COUNT(g) != before + 1 || !(node = GC1_TQ_TAIL(g))) {
        elog("g-text-only 1977: card %u: no additional turn was queued (queue full?)", FC_ID(src));
        return;
    }
    *(uint32_t *)(node + 0x28) |= GC1_TQ_SKIP_RIDE;
    g_gc1_heritage[p].card = src;
    g_gc1_heritage[p].turn = TURN_NO(g) + before + 1;
    elog("g-text-only 1977: player %u gets an additional turn (turn %d) without its ride phase; card %u strides at its main phase",
         p, g_gc1_heritage[p].turn, FC_ID(src));
}

static uint8_t gc1_heritage_cond(void *ctx)
{
    uint8_t *g = game();
    uint16_t p = ctx ? OWNER((uint8_t *)ctx) : 2;
    return (uint8_t)(g && p <= 1 && g_gc1_heritage[p].card && g_gc1_heritage[p].card == (void *)LIVE((uint8_t *)ctx)
                     && g_gc1_heritage[p].turn == TURN_NO(g) && TURN_PLAYER(g) == p);
}

static uint8_t *t_her_g, t_her_card[0x100], t_her_node[0x30];
static int t_her_push(uint16_t player)
{
    (void)player;
    memset(t_her_node, 0, sizeof t_her_node);
    *(uint32_t *)(t_her_node + 0x28) = 1;                /* what the retail push writes */
    GC1_TQ_TAIL(t_her_g) = t_her_node; GC1_TQ_COUNT(t_her_g)++;
    return 1;
}
static int t_her_full(uint16_t player) { (void)player; return 1; }   /* the push skipped (queue full): count unchanged */
static void *t_her_src(void) { return t_her_card; }
static uint16_t t_her_owner(void *c) { (void)c; return 1; }

static void self_test_gc1_heritage(void)
{
    static uint8_t g[0x3440], rec[REC_SIZE], other[0x100];
    uint8_t *tg = g_test_game;
    OwnerFn ow0 = card_owner;
    elog("self test: action 1977 / condition 1097 additional turn without its ride phase (gc1.c g-text-only, G-BT14/005 Heritage)");
    memset(g, 0, sizeof g); memset(rec, 0, sizeof rec);
    g_test_game = g; t_her_g = g; card_owner = t_her_owner; gc1_src_live_fn = t_her_src; gc1_extra_turn_fn = t_her_push;
    gc1_heritage_reset();
    TURN_NO(g) = 6; TURN_PLAYER(g) = 1; GC1_TQ_COUNT(g) = 1;   /* one additional turn already queued (Mystery-flare) */
    gc1_heritage_effect();
    CHECK(GC1_TQ_COUNT(g) == 2 && *(uint32_t *)(t_her_node + 0x28) == 0x101 && g_gc1_heritage[1].card == t_her_card
          && g_gc1_heritage[1].turn == 8, "1977: the queued turn skips its ride phase (+0x29 = 1), condition 1097 on that turn only");
    OWNER(rec) = 1; LIVE(rec) = t_her_card;
    TURN_NO(g) = 7;
    CHECK(gc1_condition(rec, GC1_COND_HERITAGE, 0, 0) == 0, "1097: the turn queued before it (Mystery-flare's) -> false");
    TURN_NO(g) = 8;
    CHECK(gc1_condition(rec, GC1_COND_HERITAGE, 0, 0) == 1, "1097: the additional turn, this card -> true");
    CHECK(cond_hook(rec, NULL, NULL, NULL, GC1_COND_HERITAGE, NULL, NULL, 0, 0) == 1, "1097: routed by the condition hook");
    LIVE(rec) = other;
    CHECK(gc1_condition(rec, GC1_COND_HERITAGE, 0, 0) == 0, "1097: another card (a second Heritage) -> false");
    LIVE(rec) = t_her_card; TURN_PLAYER(g) = 0;
    CHECK(gc1_condition(rec, GC1_COND_HERITAGE, 0, 0) == 0, "1097: the other player's turn -> false");
    TURN_PLAYER(g) = 1; TURN_NO(g) = 10;
    CHECK(gc1_condition(rec, GC1_COND_HERITAGE, 0, 0) == 0, "1097: a later turn -> false");
    gc1_extra_turn_fn = t_her_full; gc1_heritage_reset(); TURN_NO(g) = 6; *(uint32_t *)(t_her_node + 0x28) = 1;
    gc1_heritage_effect();
    CHECK(GC1_TQ_COUNT(g) == 2 && !g_gc1_heritage[1].card && *(uint32_t *)(t_her_node + 0x28) == 1,
          "1977: queue full (no node added) -> nothing noted, no flag written");
    gc1_heritage_reset();
    g_test_game = tg; card_owner = ow0; gc1_src_live_fn = NULL; gc1_extra_turn_fn = NULL;
}
'''
edit(gc1, "    gc1_p2_mgr_fn = NULL;\n}\n\n/* ---- G guardian package (g-engine-2 2026-11-27, FC04/025-072)",
     "    gc1_p2_mgr_fn = NULL;\n}\n" + HERITAGE_C + "\n/* ---- G guardian package (g-engine-2 2026-11-27, FC04/025-072)")
edit(eng, "static void gc1_trig_all_note(void);                                   /* gc1.c 1975 trigger effects to all units (Ultima), eff_hook */\n",
     "static void gc1_trig_all_note(void);                                   /* gc1.c 1975 trigger effects to all units (Ultima), eff_hook */\n"
     "static void gc1_heritage_effect(void);                                 /* gc1.c 1977 additional turn without its ride phase (Heritage), eff_hook */\n")
edit(eng, "    if (action == 1975) { GUARDED(\"trigger effects to all (1975)\", gc1_trig_all_note()); return NULL; }   /* gc1.c g-text-only: Ultima */\n",
     "    if (action == 1975) { GUARDED(\"trigger effects to all (1975)\", gc1_trig_all_note()); return NULL; }   /* gc1.c g-text-only: Ultima */\n"
     "    if (action == 1977) { GUARDED(\"Heritage additional turn (1977)\", gc1_heritage_effect()); return NULL; }   /* gc1.c g-text-only: G-BT14/005 */\n")
edit(eng, "|| kind == 1094 || kind == 1095) return gc1_condition(ctx, kind, count, cmp);",
     "|| kind == 1094 || kind == 1095 || kind == 1097) return gc1_condition(ctx, kind, count, cmp);")
edit(eng, "        return (st >= 1 && st <= 3) ? ((int32_t *)RVA(0x140802920))[st] : -1;\n",
     "        return ((st >= 1 && st <= 3) || st == 23) ? ((int32_t *)RVA(0x140802920))[st] : -1;   /* 23 drive: G-BT13/003 (2026-12-07) */\n")

# ---------------------------------------------------------------- add-on pieces (the pack session's engine build reads these)
gp = ADDON / "addon_gpieces.py"
edit(gp, "                                                1094, 1095)}", "                                                1094, 1095, 1097)}")
edit(gp, r'''"        return (st >= 1 && st <= 3) ? ((int32_t *)RVA(0x140802920))[st] : -1;\n"''',
     r'''"        return ((st >= 1 && st <= 3) || st == 23) ? ((int32_t *)RVA(0x140802920))[st] : -1;   /* 23 drive: G-BT13/003 */\n"''')
edit(gp, r'''"    if (action == 1975) { GUARDED(\"trigger effects to all (1975)\", gc1_trig_all_note()); return NULL; }   /* +{V}: gc1.c g-text-only: Ultima, trigger statuses copied to all units (status-list append detour) */\n"),''',
     r'''"    if (action == 1975) { GUARDED(\"trigger effects to all (1975)\", gc1_trig_all_note()); return NULL; }   /* +{V}: gc1.c g-text-only: Ultima, trigger statuses copied to all units (status-list append detour) */\n"
       "    if (action == 1977) { GUARDED(\"Heritage additional turn (1977)\", gc1_heritage_effect()); return NULL; }   /* +{V}: gc1.c g-text-only: G-BT14/005 Heritage, additional turn without its ride phase */\n"),''')
edit(gp, '"G-TD15/008 #0 (kind 4), G-CHB03/035 #3, 037 #3 (kind 5); 1975 G-BT14/002 / SR01 #1 (Ultima); number 972 G-BT14/008 / S03 #2 (Luard)",',
     '"G-TD15/008 #0 (kind 4), G-CHB03/035 #3, 037 #3 (kind 5); 1975 G-BT14/002 / SR01 #1 (Ultima); number 972 G-BT14/008 / S03 #2 (Luard); "\n'
     '     "1977 / 1097 G-BT14/005 #1 / #2 (Heritage)",')
print("all staged edits applied")
