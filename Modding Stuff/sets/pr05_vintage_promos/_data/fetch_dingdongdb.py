"""Fetch the vintage promo records (2026-11-21, promos our decks need that the game lacks) from DingDongDB card pages
(not /api/, 1 request/s). Same page parser as sets/dzss13/_data/fetch_dingdongdb.py. -> dingdongdb.json {code: [records]}

python -E fetch_dingdongdb.py
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "dzss13" / "_data"))
from fetch_dingdongdb import records  # noqa: E402

OUT = HERE / "dingdongdb.json"
# JP numbers as the decks write them (the game keeps JP numbers plain); PR/0080EN = Pentagonal Magus (JP PR/0143 is taken
# in the game by FC02's Rising Star, Trois, an EN number): EN-only codes keep the EN, as FC02's new promos do
CODES = ["PR/0191", "PR/0192", "PR/0194", "PR/0195B", "PR/0195W", "PR/0199", "PR/0200", "PR/0201", "PR/0202", "PR/0204", "PR/0207",
         "PR/0208", "PR/0210", "PR/0211", "PR/0212", "PR/0214", "PR/0215", "PR/0248", "PR/0250", "PR/0251", "PR/0252",
         "PR/0253", "PR/0255", "PR/0256", "PR/0257", "PR/0261", "MBD3/001", "MBD3/006", "MB/022"]


JP_OF = {}   # the JP printing's page (JP number) for an EN-coded card: its records are added


def main():
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for code in CODES:
        if data.get(code) and (code not in JP_OF or any(r.get("lang") == "jp" for r in data[code])):
            continue
        url = "https://dingdongdb.me/vanguard/cards/" + urllib.parse.quote(JP_OF.get(code, code), safe="")
        req = urllib.request.Request(url, headers={"User-Agent": "dd2-mod-research (personal, 1 req/s)"})
        try:
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
            data[code] = [*(data.get(code) or []), *records(html)] if code in JP_OF else records(html)
        except Exception as e:     # a rerun retries it
            print(code, "ERROR", e)
            data[code] = []
        print(code, len(data[code]), [(r["id"], r["n"]) for r in data[code]][:4])
        time.sleep(1)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
