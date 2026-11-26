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
CODES = ["PR/0154", "PR/0155", "PR/0156", "PR/0157", "PR/0193", "PR/0196", "PR/0209", "PR/0235", "PR/0254", "PR/0269",
         "PR/0299", "PR/0300", "PR/0301", "PR/0302", "PR/0312", "PR/0316", "PR/0318", "PR/0319", "PR/0321", "PR/0326",
         "PR/0327", "PR/0337", "KAD1/001", "KAD2/001", "PR/0080EN"]


JP_OF = {"PR/0080EN": "PR/0143"}   # the JP printing's page (JP number) for an EN-coded card: its records are added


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
