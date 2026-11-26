"""DingDongDB records for BT13 (and the trial decks around it) -> dingdongdb.json (tools/fetch_dingdongdb.py), plus what the game and our mods already hold of them.

python -E -X utf8 fetch.py
"""
import collections
import json
import subprocess
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import modtool  # noqa: E402

OUT = HERE / "dingdongdb.json"
SETS = ("BT13", "TD13", "TD14")

subprocess.run([sys.executable, "-E", "-X", "utf8", str(TOOLS / "fetch_dingdongdb.py"), str(OUT), *SETS], check=True)
data = json.loads(OUT.read_text(encoding="utf-8"))
print(len(data), "codes")
recs = [next((r for r in v if r.get("id") == k), v[0]) for k, v in data.items()]
for s in SETS:
    x = [r for r in recs if r.get("set") == s or r["id"].startswith(s + "/")]
    print(s, len(x), collections.Counter(r.get("rar") for r in x).most_common(12), collections.Counter(r.get("clan") for r in x).most_common(8),
          collections.Counter(r.get("type") for r in x), 'with text', sum(bool(r.get("txt")) for r in x), 'JP text', sum(bool(r.get("txtJa")) for r in x), x[0].get("setName"))
modtool.set_home(tempfile.mkdtemp(prefix="bt13_"), str(GAME))
arc = modtool.Archive(modtool.APP_DIR)
codes = collections.Counter(modtool.card_code_of(bytes(r)).split("/")[0] for r in modtool.master_rows(arc))
print('retail has', {s: codes.get(s, 0) for s in SETS}, 'vintage-looking sets', sorted(k for k in codes if k[:2] in ('BT', 'EB', 'TD', 'MB'))[:50])
print('example', json.dumps(recs[0], ensure_ascii=False)[:600])
