"""Fetch the VINTAGE-PR04 promo records (2026-11-24, codes.py) from DingDongDB card pages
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
sys.path[:0] = [str(HERE.parents[1] / "dzss13" / "_data"), str(HERE)]
from fetch_dingdongdb import records  # noqa: E402

OUT = HERE / "dingdongdb.json"
# JP numbers as the decks write them (the game keeps JP numbers plain); PR/0080EN = Pentagonal Magus (JP PR/0143 is taken
# in the game by FC02's Rising Star, Trois, an EN number): EN-only codes keep the EN, as FC02's new promos do
from codes import CODES, PAGE  # noqa: E402


def main():
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for code in CODES:
        if data.get(code) and True:
            continue
        url = "https://dingdongdb.me/vanguard/cards/" + urllib.parse.quote(PAGE[code], safe="")
        req = urllib.request.Request(url, headers={"User-Agent": "dd2-mod-research (personal, 1 req/s)"})
        try:
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
            data[code] = records(html)
        except Exception as e:     # a rerun retries it
            print(code, "ERROR", e)
            data[code] = []
        print(code, len(data[code]), [(r["id"], r["n"]) for r in data[code]][:4])
        time.sleep(1)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
