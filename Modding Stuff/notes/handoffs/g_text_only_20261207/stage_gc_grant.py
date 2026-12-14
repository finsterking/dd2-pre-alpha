"""2026-12-07 night (pack session: gate 4 stopped 1.8.51-T on 10 gc-grant findings, clause by the Bellog session local_2a4c4fdd).
A row on the GC that gives a row (88 / 25 / 65) to ANOTHER unit: in game the grant dies once the guardian leaves the GC (replay
165938 Kundalini G-FC03/047; vgsim Engine.grant_alive), and guardians leave at the retire stage. Retail never grants from the GC
to another unit (all GC grants target the guardian itself, DZ-BT06/048). Owner review per row:
- G-FC04/029 #1 Ellise: the given row fires "when an attack does not hit" (event 304) = the damage step, while Ellise is still on
  the GC -> it works: reviewed baseline.
- whole effect = the dead grant -> house text row + park (G-FC04/036 Gundreed precedent): G-BT06/014 #2, G-BT10/036 #2,
  G-FC04/047 #1, and G-FC03/047 #1 Kundalini (its +5000 is the reward for the dead drawback: free otherwise).
- working parts + a dead grant -> the 88 effect becomes an empty effect (action 0), INEXACT label, park key for the missing part:
  G-BT03/077 #0, G-BT06/018 #2 + S10 #2, G-BT10/014 #1, G-FC03/034 #1.
In game nothing changes (the grants never fired), except Kundalini no longer gives a free +5000.
"""
import json
from pathlib import Path

MS = Path(__file__).resolve().parents[3]
SETS = MS / "sets"
WHY = ("a G guardian's / guardian's action-88 grant to another unit dies once the guardian leaves the GC (replay 165938 Kundalini "
       "G-FC03/047; vgsim Engine.grant_alive) and guardians leave at the retire stage; retail never grants from the GC to another "
       "unit (all GC grants target the guardian itself, DZ-BT06/048)")
TEXT_ROW = {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True}


def spec(code):
    num = code.split("/")[1]
    f = next(SETS.glob(f"g_*/cards/*/{code.replace('/', '_')}_*.json"), None) or next(
        p for p in SETS.glob("g_*/cards/*/*.json") if json.loads(p.read_text(encoding="utf8")).get("code") == code)
    assert num in f.name, f
    return f, json.loads(f.read_text(encoding="utf8"))


def save(f, d):
    f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("ok", f.name)


park = MS / "notes" / "sets" / "g_parked_abilities.json"
pk = json.loads(park.read_text(encoding="utf8"))
STAMP = "technical (2026-12-07 night gc-grant review, G Super-rows session local_4e459603): "

# whole effect = the dead grant -> text row + park
for code, idx, what in (("G-BT06/014", 2, "the rear-guard's guard-step AUTO (later battles)"),
                        ("G-BT10/036", 2, "the other guardians' 'retired from GC -> deck bottom' (CONT grant)"),
                        ("G-FC04/047", 1, "the guardians' 'retired from GC -> draw'"),
                        ("G-FC03/047", 1, "the rear-guard's end-of-turn retire + CC1 (and so its +5000 reward)")):
    f, d = spec(code)
    ab = d["abilities"][idx]
    old_from = ab.get("from")
    d["abilities"][idx] = {**TEXT_ROW, "_note": f"text only (2026-12-07 night gc-grant review): it was {old_from}; its effect gives "
                           f"{what} with action 88 from the GC: {WHY}", "_close": "INEXACT: text only (a GC -> other unit grant "
                           "cannot fire in game; parked)", "text": ab.get("text", ""), "text_jp": ab.get("text_jp", ""),
                           "_hand": True}
    save(f, d)
    pk[f"{code}#{idx}"] = STAMP + f"text only. Its effect is {what}, given with action 88 from the GC: {WHY}. Needs an engine piece " \
                                  "that keeps a GC guardian's grant alive after it leaves the GC; then restore the Super row " + str(old_from)

# working parts + a dead grant: the 88 becomes an empty effect
for code, idx, path, what in (("G-BT03/077", 0, "steps[0].effects[1]", "the called Crows' 'retired from GC -> deck bottom'"),
                              ("G-BT06/018", 2, "steps[2].effects[0]", "the called unit's 'end of turn -> soul'"),
                              ("G-BT06/S10", 2, "steps[2].effects[0]", "the called unit's 'end of turn -> soul'"),
                              ("G-BT10/014", 1, "steps[0].effects[1]", "the two rear-guards' 'retired -> hand'"),
                              ("G-FC03/034", 1, "steps[1].effects[1]", "the called guardian's 'retired from GC -> deck bottom'")):
    f, d = spec(code)
    ab = d["abilities"][idx]
    s = ab.setdefault("set", {})
    for k in ("action", "target", "amount", "duration", "cond_kind", "cond_count"):
        s[f"{path}.{k}"] = 0
    ab["_note"] = (ab.get("_note", "") + f" | 2026-12-07 night gc-grant review: {path} (88 = {what}) emptied (action 0): {WHY}").strip(" |")
    ab["_close"] = f"INEXACT: {what} is not built (a GC -> other unit grant cannot fire in game; parked); the rest exact"
    save(f, d)
    pk[f"{code}#{idx}"] = STAMP + f"part missing: {what} (action 88 from the GC, emptied): {WHY}. Needs an engine piece that keeps " \
                                  "a GC guardian's grant alive after it leaves the GC"
park.write_bytes((json.dumps(pk, ensure_ascii=False, indent=1) + "\n").replace("\n", "\r\n").encode("utf8"))
print("ok park file")

base_f = MS / "tools" / "vgsim" / "data" / "text_row_gate_baseline.json"
base = json.loads(base_f.read_text(encoding="utf8"))
base["gc-grant G-FC04/029 #1"] = ("G Super-rows session 2026-12-07 (owner review): live. The given row is 'when an attack does not "
                                  "hit, you may move this unit to RC' (event 304, GC circle) on the guardian Ellise called; it "
                                  "fires in the damage step, while Ellise (the giver) is still on the GC, so the grant is alive")
base_f.write_text(json.dumps(base, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
print("ok baseline")
