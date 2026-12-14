"""card-fixer 2026-12-01 (user bug 7, vgsim-lead's exe verdict): an option select (select number low half 4, "choose one of the
following") shows its options only from an installed fight_ability_select row (table_choice_options vf37 0x1400b0820 ->
choice_row_lookup 0x140153ec0); the author's installer writes rows only from a card spec's "choices" (make_tester_addon.py), and
our Super-imported rows have no donor rows to copy. No row = no option = neither kind-18 branch runs (Magellanic Stream / Tara:
the CC1 / SC1 never came). This adds the missing "choices" to the card files of every BUILT vintage_g_* option select.

Labels come from each option's branch (kind-18 condition / effect cond on option N) in the built row: 39 / 41 top / bottom of the
deck, 6 or 128 on face-down damage = Counter Charge, 7 = Soul Charge, 5 draw, 10 hand, 22 soul, 28 return to hand; numbered
mills / binds by their target_number. The few odd shapes are in SPECIAL.

    python -E -X utf8 g_era_add_choices_20261201.py            dry run (prints every label)
    python -E -X utf8 g_era_add_choices_20261201.py --apply    writes the card files (backup in output/backups)
"""
import glob
import json
import shutil
import sys
import time
from pathlib import Path

WB = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WB / "tools" / "donor_modtool")]
import abilities as A  # noqa: E402

TOP = {"en": "Put it on the top of the deck.", "jp": "山札の上に置く"}
BOTTOM = {"en": "Put it on the bottom of the deck.", "jp": "山札の下に置く"}
CC1 = {"en": "Counter Charge 1.", "jp": "カウンターチャージ１"}
SC1 = {"en": "Soul Charge 1.", "jp": "ソウルチャージ１"}
DRAW = {"en": "Draw a card.", "jp": "１枚引く"}
HAND = {"en": "Put it into your hand.", "jp": "手札に加える"}
SOUL = {"en": "Put it into your soul.", "jp": "ソウルに置く"}
RETURN = {"en": "Return it to your hand.", "jp": "手札に戻す"}
BY_ACTION = {39: TOP, 41: BOTTOM, 6: CC1, 128: CC1, 7: SC1, 5: DRAW, 10: HAND, 22: SOUL, 28: RETURN}
JPN = "０１２３４"


def mill(n):
    return {"en": f"Put {n} card{'s' if n != 1 else ''} into the drop zone." if n else "Put no cards into the drop zone.",
            "jp": f"{JPN[n]}枚ドロップゾーンに置く" if n else "ドロップゾーンに置かない"}


def fbind(n):
    return {"en": f"Bind {n} card{'s' if n != 1 else ''} face down." if n else "Do not bind.",
            "jp": f"{JPN[n]}枚裏でバインドする" if n else "バインドしない"}


SPECIAL = {   # (code, ability, step) -> options, for shapes the action table cannot name
    ("G-BT12/003", 1, 0): [SC1, {"en": "Do not Soul Charge.", "jp": "ソウルチャージしない"}],   # "you may {SC:1}" (one branch)
    ("G-BT12/S01", 1, 0): [SC1, {"en": "Do not Soul Charge.", "jp": "ソウルチャージしない"}],
    ("G-BT12/036", 0, 0): [fbind(0), fbind(1), fbind(2)],                 # bind up to two face down
    ("G-CHB03/006", 2, 0): [mill(0), mill(1), mill(2), mill(3)],          # up to three into the drop zone
    ("G-CHB03/S04", 2, 0): [mill(0), mill(1), mill(2), mill(3)],
    ("G-CHB03/023", 1, 0): [mill(0), mill(1), mill(2), {"en": "Put 3 or 4 cards into the drop zone.", "jp": "３枚か４枚ドロップゾーンに置く"}],
    ("G-CHB03/023", 1, 2): [mill(3), mill(4)],                            # the 3-or-4 split (step 2 option select)
}


def branches(f, st):
    """{option: [actions]} of the kind-18 branches after select step st"""
    out = {}
    for k in range(st, 5):
        for c in range(3):
            if f.get(f"steps[{k}].conditions[{c}].kind", 0) & 0xFFFF == 18:
                opt = f.get(f"steps[{k}].conditions[{c}].count", 0)
                out.setdefault(opt, []).extend(f.get(f"steps[{k}].effects[{e}].action") for e in range(3)
                                               if f.get(f"steps[{k}].effects[{e}].action"))
        for e in range(3):
            if f.get(f"steps[{k}].effects[{e}].cond_kind", 0) & 0xFFFF == 18:
                out.setdefault(f.get(f"steps[{k}].effects[{e}].cond_count", 0), []).append(f.get(f"steps[{k}].effects[{e}].action"))
    return out


def main(apply):
    specs = {}
    for p in glob.glob(str(WB / "sets" / "*" / "cards" / "**" / "*.json"), recursive=True):
        try:
            d = json.loads(Path(p).read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and "id" in d:
            specs[d["id"]] = (Path(p), d)
    todo = {}   # path -> [choice]
    bad = []
    for rb in sorted((WB / "output" / "test_mods").glob("vintage_g_*/compiled/ability_rows.bin")):
        data = rb.read_bytes()
        for at in range(0, len(data), A.ROW_SIZE):
            f = A.decode(data[at:at + A.ROW_SIZE])
            cid, idx = f["card_id"], f.get("index", 0)
            for key, v in f.items():
                if not (key.endswith(".number") and ".selects[" in key and (v & 0xFFFF) == 4):
                    continue
                st = int(key.split("steps[")[1].split("]")[0])
                if cid not in specs:
                    bad.append(f"{cid} #{idx} s{st}: no card file")
                    continue
                path, d = specs[cid]
                if any(c.get("ability") == idx and c.get("step") == st for c in d.get("choices") or []):
                    continue
                opts = SPECIAL.get((d["code"], idx, st))
                if opts is None:
                    br = branches(f, st)
                    if sorted(br) != list(range(len(br))) or len(br) < 2:
                        bad.append(f"{d['code']} #{idx} s{st}: branches {br} (add to SPECIAL)")
                        continue
                    opts = []
                    for o in range(len(br)):
                        lab = next((BY_ACTION[a] for a in br[o] if a in BY_ACTION), None)
                        if lab is None:
                            break
                        opts.append(lab)
                    if len(opts) != len(br):
                        bad.append(f"{d['code']} #{idx} s{st}: branches {br} (no label for an action; add to SPECIAL)")
                        continue
                todo.setdefault(path, []).append({"ability": idx, "step": st, "options": opts})
                print(d["code"], f"#{idx} s{st}:", " / ".join(o["en"] for o in opts))
    for b in bad:
        print("SKIP", b)
    if bad:
        raise SystemExit(f"{len(bad)} select(s) without a label: fix SPECIAL first")
    print(len(todo), "card file(s),", sum(map(len, todo.values())), "choice row(s)")
    if not apply:
        print("dry run (--apply to write)")
        return
    bk = WB / "output" / "backups" / f"card_fixer_choices_{time.strftime('%Y%m%d_%H%M%S')}"
    bk.mkdir(parents=True, exist_ok=True)
    for path, chs in todo.items():
        raw = path.read_bytes()
        shutil.copy2(path, bk / path.name)
        d = json.loads(raw.decode("utf-8"))
        d["choices"] = list(d.get("choices") or []) + chs
        nl = "\r\n" if b"\r\n" in raw else "\n"
        with open(path, "w", encoding="utf-8", newline=nl) as fh:
            fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print("applied; backups in", bk)


if __name__ == "__main__":
    main("--apply" in sys.argv)
