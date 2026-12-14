"""Refuse a build where an ability schedules (action 65, "at the end of that turn ...") or grants (action 88) an
ability row the card does not have. The game crashes on the next event when that happens (2026-10-29 17:26:
Pineapple Law copied BT09/046#0 without its hidden row #1 -> fault 0x140313ab9 at the opponent's ride phase).

python -E check_refs.py            (quick_fix.py runs it after build_mods.py)
"""
import struct
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402

ROW = 7144
OWN_ROW_ACTIONS = {65: "schedules", 88: "grants", 25: "schedules at the end of the battle", 18: "gives this card (CONT row)"}


def check_selection_modes(fields, label):
    """Select number mode 2 means "choose a circle and call it": only for a call (action 4, 29). A plain "up to N" is mode
    1 with chooser 256 (BT01/013#1), the rest of looked-at cards mode 5 (BT05/031#0). Reports 2026-10-30: Raging Form was
    called instead of ridden, Ionela asked for a circle before putting a card into the soul, Luquier "Reverse" with mode 1
    sent the called card to the deck."""
    bad = 0
    for st in range(fields.get("steps", 0)):
        for sel in range(fields.get(f"steps[{st}].selects_count", 0)):
            mode = fields.get(f"steps[{st}].selects[{sel}].number", 0) & 0xFFFF
            target = 0x1B0000 + sel * 0x10000
            acts = [fields.get(f"steps[{st}].effects[{e}].action") for e in range(fields.get(f"steps[{st}].effects_count", 0))
                    if fields.get(f"steps[{st}].effects[{e}].target") == target]
            if mode == 2 and not {4, 29} & set(acts):
                print(f"{label}: step {st} select {sel} asks for a circle, but its effects are actions {acts}")
                bad += 1
            if mode not in (2, 0x14, 0x1f, 0x22) and {4, 29} & set(acts):   # 0x1f = exe call (request kind 0x10; different names)  # 0x22 = call with a sum-of-grades cap (D-BT13/011#1)   # 176 of 177 real calls use mode 2, BT07/004#0 mode 0x14
                print(f"{label}: step {st} select {sel} calls a card without choosing a circle (mode {mode:#x})")
                bad += 1
            # after a call the chosen card is a new unit: power it up through 0x1f0000 right after the call (D-BT01/024#0,
            # 63 real rows). 0x6b0000 is every unit this ability called this turn: in a repeatable ability each new call
            # powered the earlier ones again (Luquier "Reverse", user 2026-11-03)
            if {4, 29} & set(acts) and {1, 3, 88} & set(acts):
                print(f"{label}: step {st} select {sel} powers up the card it called through the old target (use 0x1f0000)")
                bad += 1
    for st in range(fields.get("steps", 0)):
        n = fields.get(f"steps[{st}].effects_count", 0)
        for e in range(n):
            act, target = fields.get(f"steps[{st}].effects[{e}].action"), fields.get(f"steps[{st}].effects[{e}].target")
            # card-fixer 2026-12-02: effect 0 may use the previous step's call (retail D-BT05/003 #1: call, then a conditional step)
            last_prev = fields.get(f"steps[{st - 1}].effects[{fields.get(f'steps[{st - 1}].effects_count', 0) - 1}].action") if st else None
            if act in (1, 3, 88) and target == 0x1F0000 and (e == 0 and last_prev not in (4, 29, 136, 299) or e > 0 and fields.get(f"steps[{st}].effects[{e - 1}].action") not in (4, 29, 136, 299)
                                                    and fields.get(f"steps[{st}].effects[{e - 1}].target") != 0x1F0000):   # 136 / 299 call to GC; a 2nd effect on the called units
                print(f"{label}: step {st} effect {e} powers 0x1f0000 but the effect before it is not a call")
                bad += 1
            if act in (1, 3, 88) and target == 0x6B0000 and fields.get("kind") == 3 and not fields.get("flags", 0) & 1:
                print(f"{label}: step {st} effect {e}: 0x6b0000 in a repeatable ACT powers every unit it called this turn")
                bad += 1
    return bad


def main():
    bad = 0
    for mod in ("vintage_g_tb02",):
        d = GAME / "Modding Stuff" / "source" / "mods" / mod
        d = d if d.exists() else GAME / "Modding Stuff" / "output" / "test_mods" / mod   # vgsim-only builds
        data = (d / "compiled" / "ability_rows.bin").read_bytes()
        rows = defaultdict(dict)
        for k in range(0, len(data), ROW):
            f = abilities.decode(data[k:k + ROW])
            rows[f["card_id"]][f.get("index", 0)] = f
            bad += check_selection_modes(f, f"{mod}: card {f['card_id']} ability #{f.get('index', 0)}")
        for cid, card in rows.items():
            for idx, f in card.items():
                for key, value in f.items():
                    if key.endswith(".action") and value in OWN_ROW_ACTIONS:
                        target = f.get(key[:-len("action")] + "amount", 0)
                        if target not in card:
                            print(f"{mod}: card {cid} ability #{idx} {OWN_ROW_ACTIONS[value]} row #{target}, "
                                  "which the card does not have (add it to hand_encodings.HIDDEN)")
                            bad += 1
    if bad:
        raise SystemExit(f"{bad} broken ability row(s): not installed")
    print("ability references OK")


if __name__ == "__main__":
    main()
