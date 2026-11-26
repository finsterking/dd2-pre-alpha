"""SP / LR faces fetch_images.py misses: the English LR file is BT17_LnnEN.jpg (DingDongDB lists the Japanese image name), the
Japanese SP / LR face is the JP record of the same card with that rarity; no JP print -> the English face is copied.

python -E -X utf8 fetch_sp_faces.py
"""
import json
import re
import shutil
from pathlib import Path

import fetch_images as fi

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
for code_en, recs in sorted(data.items()):
    m = re.fullmatch(r"BT17/([SL])(\d+)EN", code_en)
    if not m:
        continue
    base = code_en[:-2].replace("/", "_")
    en, jp = fi.ART / f"{base}_en.png", fi.ART / f"{base}_jp.png"
    log = [base]
    if not en.exists():
        log.append("en " + fi.save(f"https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/bt17/{base}EN.jpg", en))
    if not jp.exists():
        rar = "LR" if m.group(1) == "L" else "SP"
        r = next((r for r in recs if r.get("lang") == "jp" and r.get("rar") == rar and r.get("img")), None)
        res = fi.save(f"https://cf-vanguard.com/wordpress/wp-content/images/cardlist/{r.get('dir')}/{r['img']}.png", jp) if r else "no JP print"
        if not jp.exists() and en.exists():
            shutil.copyfile(en, jp)
            res += " -> English face copied"
        log.append("jp " + res)
    if len(log) > 1:
        print(" | ".join(log))
