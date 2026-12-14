"""2026-12-07 G scan (vgsim.row_reach status-wrong-holder, also the G hunt's 2,570 skipped 'cont action 147'): G-BT10/083 Robust
Stealth Rogue, Terukage #1 gives its same-column rear-guards hidden row #3 = "{CONT}{RC}: Resist". Row #3 (the Super's 15745#3,
imported as is) applies action 147 = status 70 CannotGCallTriggerUnit (a PLAYER status) to "this unit": nothing reads it there,
so the rear-guards never get Resist in game. Resist = action 14 on 0x210000 (status 8 CannotChoice; retail D-BT01/020 #0,
notes/sets/g_keywords_basics.md).

RUN ONLY AFTER the pack session's "install done" (sets/ and test_mods are frozen for vt127 / 1.8.51-T):
    C:/Python314/python.exe -X utf8 stage_teruka_resist.py          (row + g_bt10 build, 6 GB cap)
"""
import json
import re
import subprocess
from pathlib import Path

MS = Path(__file__).resolve().parents[3]          # Modding Stuff
PY = r"C:\Python314\python.exe"
f = next((MS / "sets").glob("g_bt10_*/cards/*/G-BT10_083_*.json"))
d = json.loads(f.read_text(encoding="utf8"))
ab = d["abilities"][3]
assert ab["from"] == "super:15745#3", ab["from"]
ab["set"] = {**ab.get("set", {}), "steps[0].effects[0].action": 14}
ab["_note"] = ("Super mod hidden row G-BT10/083#3 (granted by #1, action 18): '{CONT}{RC}: Resist' = action 14 on this unit (status 8 "
               "CannotChoice, retail D-BT01/020 #0). 2026-12-07 G scan: their action 147 (status 70 CannotGCallTriggerUnit, a player "
               "status) did nothing on a unit")
ab["_close"] = "exact (checked by the tools: vgsim row_reach + test_c2_keywords Resist; not seen in game)"
f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
print("ok", d["code"], "#3 action 147 -> 14")
set_dir = f.parents[2]
v = json.loads((MS / "output" / "test_mods" / "vintage_g_bt10" / "mod.json").read_text(encoding="utf8"))["version"]
a, b, c = (int(x) for x in re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v).groups())
ver = f"{a}.{b}.{c + 1}"
print(f"=== {set_dir.name} {ver}", flush=True)
raise SystemExit(subprocess.run([PY, "-E", "-X", "utf8", str(MS / "tools" / "capped.py"), "--mb", "6144", "--", PY, "-E", "-X",
                                 "utf8", str(set_dir / "_data" / "build_mods.py"), ver]).returncode)
