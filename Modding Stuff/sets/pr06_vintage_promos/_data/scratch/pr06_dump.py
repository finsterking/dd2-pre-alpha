import json,sys
from pathlib import Path
T=Path(r"I:/Dear Days 2 Modded/Modding Stuff/tools"); sys.path[:0]=[str(T),str(T/"donor_modtool")]
import abilities
rows=json.load(open(r"I:/Dear Days 2 Modded/Modding Stuff/sets/pr06_vintage_promos/_data/super_rows.json",encoding="utf8"))
for k in sys.argv[1:]:
    f=abilities.decode(bytes.fromhex(rows[k]) if isinstance(rows[k],str) else bytes(rows[k]))
    print("==",k); print({a:(hex(b) if isinstance(b,int) and b>4096 else b) for a,b in f.items() if b not in (0,None,"")})
