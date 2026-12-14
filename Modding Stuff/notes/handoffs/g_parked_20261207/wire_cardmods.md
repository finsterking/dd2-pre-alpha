# F5 cardmods: wire lines for the integrator (2026-12-07 night)

Engine file: `output/engines/engine_g_test/gx_cardmods.c` (actions 1988-1993, statuses 633-637; conditions 1280-1284 and status
638-639 NOT used). It has **no hook of its own**: every piece is a plain function called from an existing detour. Nine insertions,
each "after this exact line" (every anchor is unique today). Two are outside vgdd2_engine.c because the detour lives there:
`dzbt10_e4.c` (status sum 0x1401128a0) and `bt17.c` (Limit Break 0x140169a10). All insertions sit inside `DD2_G_TEST` code
(the dzbt10_e4.c one brings its own `#ifdef`).

Checked: a private copy of engine_g_test with exactly these lines (scratchpad `f5/apply_wire.py`) compiles with the full flags
(`/DDD2_G_TEST /DDD2_GFIX /DGC1_KW_GATE /DGC1_P3 /DGC1_P7 /DGU_ULTIMATE /DGC1_913_IS /DGC1_GZ_COUNTS /DGU_STRIDE_EFFECT`) and with the
testers' flags (`/DDD2_G_TEST /DGC1_913_IS`): 0 errors, 35 warnings each = the same 35 as the unwired source (none in
gx_cardmods.c or the wired lines). The DLL was not linked and `build\selftest.exe` was NOT run (coordinator: no builds).

Self-test marker strings (first CHECK of each piece; vgsim `gx_cardmods.py` gates on them):
- `1988 race: a live 633 (race 2) passes criterion 7 value 2 (G-FC04/017 Droll Kimberly)`
- `1989 Tenrei: a 634 card passes a name part its opponent's vanguard has (G-BT11/037)`
- `1990 Sandy: a 635 hand card passes criterion 13 value 4 (Heal, G-CB07/015)`
- `1991 Sapphire: a live 637 on the player card -> LB5 as LB4 (G-CB07/019)`
- `1992 Valeos: a live 636 -> power / boost / attach sums 0, guard kept (G-BT13/013)`
- `1993 Gastille: event 2 re-fired for each target (G-BT14/024)`

Add-on port (tools/addon, integrator): the same nine insertions into the add-on engine assembly + gx_cardmods.c in its file list.
With them in the shipped source, `text_row_gate` gives 0 findings on the 14 cards (checked with VGSIM_ENGINE_SRC = the wired copy);
against today's shipped source (no gx_cardmods.c) it reports `number-dead` x11 / `cont-inert` x3, as expected for an unshipped piece.
No DOMAINS entry: no piece guards a row field (1988 passes the row amount through as the race; the others read no amount).

vgsim: `lane.py bench push gxcardmods` (4 files: gx_cardmods.py new, one-line hooks in interp.py filter_ok / effect / ACTIONS,
engine.py _apply_cont_body / power / _gates_ok; tests/test_gx_cardmods_20261207.py new).

Rows: `notes/handoffs/g_parked_20261207/rows_cardmods.py` (already written to the 14 card JSONs; `--check` = 0 differ). For
hand_encodings: `sync_hand.py G-FC04/017#1 G-BT11/037#0 G-BT14/024#1 G-BT14/S12#1 G-BT14/012#1 G-BT14/S07#1 G-CB07/006#1
G-CB07/S05#1 G-CB07/019#2 G-CB07/015#0 G-CB07/S11#0 G-EB03/035#0 G-BT13/013#1 G-BT13/S09#1` (it also takes the placeholder
hidden rows of Garnet #3 / Gastille #2). sync_hand does not copy `choices`: Balaam 012 / S07 carry a `choices` entry (ability 1,
step 1, two labels) in the card JSON; apply_hand leaves it there.

## The lines
### vgdd2_engine.c: after
```c
static uint8_t gc1_lb5_as_4(void *fighter);                            /* v10.6.158 gc1.c: read by bt17.c's LB hook */
```
add
```c
static int32_t gx_cardmods_status_of(int16_t action);                  /* gx_cardmods.c F5: actions 1988-1992 -> statuses 633-637 */
static int gx_cardmods_effect(int16_t action, uint8_t *targets);       /* gx_cardmods.c F5: 1993 placed on RC again (eff_hook) */
static int gx_cardmods_crit(void *query, uint8_t *card, int32_t *crit);   /* gx_cardmods.c F5: criteria 2/5/6/7/13 (criteval_hook) */
static int gx_cardmods_power_locked(const uint8_t *list, int32_t kind);   /* gx_cardmods.c F5: 1992 lock (dzbt10_e4.c status_sum_hook) */
static uint8_t gx_cardmods_lb54(void *fighter);                        /* gx_cardmods.c F5: 1991 LB5 as LB4 (bt17.c's LB hook) */
static void install_gx_cardmods(void);                                 /* gx_cardmods.c F5 */
static void self_test_gx_cardmods(void);                               /* gx_cardmods.c F5 */
```

### vgdd2_engine.c: after
```c
#include "gc1.c"          /* v10.6.158: G C1 conditions 1071-1073 (rested counts), test build only */
```
add
```c
#include "gx_cardmods.c"  /* F5 2026-12-07: parked G rows, actions 1988-1993 / statuses 633-637 (test build only) */
```

### vgdd2_engine.c: after
```c
    if (action == 1977) { GUARDED("Heritage additional turn (1977)", gc1_heritage_effect()); return NULL; }   /* gc1.c g-text-only: G-BT14/005 */
```
add
```c
    if (gx_cardmods_status_of(action) > 0) return status_apply(x, a, targets, addl);   /* gx_cardmods.c F5: 1988-1992 = statuses 633-637 */
    if (gx_cardmods_effect(action, targets)) return NULL;                            /* gx_cardmods.c F5: 1993 placed on RC again (Gastille) */
```

### vgdd2_engine.c: after
```c
    if (a == 1974) return 625;   /* gc1.c g-text-only 2026-12-07: cannot be locked (4) / put into soul (5), the Super's 935 */
```
add
```c
    if (gx_cardmods_status_of(a) > 0) return gx_cardmods_status_of(a);   /* gx_cardmods.c F5: 1988-1992 -> 633-637 (CONT 1989 / 1990) */
```

### vgdd2_engine.c: after
```c
    if (crit && crit[0] == 914) return gc1_rescued_filter(card, crit[2]);   /* gc1.c G-BT07: put into the drop by a Rescue row this turn */
```
add
```c
    if (crit && (crit[0] == 2 || crit[0] == 5 || crit[0] == 6 || crit[0] == 7 || crit[0] == 13)) {   /* gx_cardmods.c F5: race 633 / Tenrei 634 / Heal 635 */
        int gx = gx_cardmods_crit(query, card, crit);
        if (gx >= 0) return (uint8_t)gx;
    }
```

### dzbt10_e4.c: after
```c
    int32_t r = status_sum_orig(list, kind, positive), add = 0;
```
add
```c
#ifdef DD2_G_TEST   /* gx_cardmods.c F5 (G test only): status 636 (action 1992, G-BT13/013 Valeos) -> power / boost / attach sum 0 */
    if (gx_cardmods_power_locked(list, kind)) return 0;
#endif
```

### bt17.c: after
```c
    if (!r && n == 5) GUARDED("LB5 as LB4 (gc1.c 916)", r = (uint8_t)(*(int32_t *)(l + 0xC) >= 4 && gc1_lb5_as_4(fighter)));
```
add
```c
    if (!r && n == 5) GUARDED("LB5 as LB4 this turn (gx_cardmods 1991)", r = (uint8_t)(*(int32_t *)(l + 0xC) >= 4 && gx_cardmods_lb54(fighter)));   /* F5: G-CB07/019 */
```

### vgdd2_engine.c: after
```c
    install_gc1();           /* gc1.c 2026-11-19: action 946 Unstride redirect + Generation Break count (G-BT06/104) */
```
add
```c
    install_gx_cardmods();   /* gx_cardmods.c F5 2026-12-07: parked G rows (no hook of its own) */
```

### vgdd2_engine.c: after
```c
    self_test_gc1();           /* v10.6.158, gc1.c */
```
add
```c
    self_test_gx_cardmods();   /* gx_cardmods.c F5 2026-12-07 */
```

