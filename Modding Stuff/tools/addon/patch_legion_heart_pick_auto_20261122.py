"""2026-11-22 (user screenshot: after Stride onto a Legion, "Select the target of the effect. Remain 1" and nothing can be chosen):
the hidden Legion heart row (g_grants.LEGION_HEART_ROW, event 186, select zone 0x360000 -> action 948) asks the game's select UI
for a heart, and hearts under a G unit are not selectable there (the Hearts view only shows them). Stopgap: AUTO rows of a
heart that is a D-Legion leader or mate do not work (vf15 = 0), so the row never triggers and gu_lg_hearts' rule pick stays
(higher original power, tie = leader; the CPU already uses it). shortcut: no player choice of the heart; upgrade = our own
two-button overlay feeding action 948."""
import sys
from pathlib import Path

OLD = """    if (kind != 1 && kind != 3) return 0;
    card = gu_ab_card(ab, 0);
    return card && (FC_FLAGS(card) & GU_HEART_FLAG);
}"""
NEW = """    if (kind != 1 && kind != 3 && kind != 2) return 0;
    card = gu_ab_card(ab, 0);
    if (!card || !(FC_FLAGS(card) & GU_HEART_FLAG)) return 0;
    /* 2026-11-22: AUTO rows only for a Legion pair's heart (the hidden heart-pick row could not be answered: rule pick stays) */
    return kind != 2 || dl_mate_of(card) || dl_is_mate(card);
}"""
for p in map(Path, sys.argv[1:]):
    c = p.read_text(encoding="utf-8")
    if "the hidden heart-pick row could not be answered" in c:
        print(p, "already"); continue
    if c.count(OLD) != 1: raise SystemExit(f"{p}: anchor found {c.count(OLD)}x")
    c = c.replace(OLD, NEW).replace('== 1 ? "CONT" : "ACT"', '== 1 ? "CONT" : *(int32_t *)((uint8_t *)ability + 0x50) == 2 ? "AUTO" : "ACT"')
    p.write_text(c, encoding="utf-8", newline="\n"); print(p, "patched")
