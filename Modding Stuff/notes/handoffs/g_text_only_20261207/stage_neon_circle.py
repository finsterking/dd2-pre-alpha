"""2026-12-07 user (0.1.20 on vt125): Neon Gyze's trigger [Power] dropped, nothing bound. Second cause (besides the 1976 key, gc1.c):
its bind row #4 sat on circle 22, which gunits.c opens only for the NON-turn player while a G guard is possible (gunit_first_face_down),
so on its owner's turn (drive checks) the row could never trigger. No circle = any zone (retail BT01/073#0 has none); 1976 reaches
only the Neon Gyze itself (subj_this_card) and is fired only while it is in the G zone."""
import json
from pathlib import Path

f = next((Path(__file__).resolve().parents[3] / "sets").glob("g_bt14_*/cards/cray_elemental/G-BT14_001_neon_gyze.json"))
d = json.loads(f.read_text(encoding="utf8"))
ab = d["abilities"][4]
assert ab["set"]["triggers[0].event"] == 1976 and ab["set"]["circle"] == 22, ab["set"]
ab["set"]["circle_count"] = 0
ab["set"]["circle"] = 0
ab["_note"] = ("Neon Gyze #1's replacement: on gc1.c event 1976 (fired to this card only while it is in the G zone) choose up to one "
               "Zeroth Dragon (race 128) of your G zone and bind it face up (49). No circle: circle 22 (face down in the G zone) opens "
               "only for the non-turn player during a G guard (gunits.c), so on your own turn the row never triggered (user game "
               "2026-12-07)")
ab["_close"] = "exact (checked by the tools, not seen in game)"
f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
print("ok", f.name)
