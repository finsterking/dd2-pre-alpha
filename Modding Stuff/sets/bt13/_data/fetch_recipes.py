"""Official 2014 deck recipes that use BT13 cards -> recipes.json (page, title, cards [(code, name, count)]).

Pages found 2026-11-02 by scanning https://en.cf-vanguard.com/deckrecipe/detail/TL2014_<CC>_<1|2> for BT13 numbers (the site
numbers some BT03 / BT06 cards differently from the game, so decks are matched by NAME later).

python -E -X utf8 fetch_recipes.py
"""
import json
import re
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "Mozilla/5.0 (dd2-mod-research; personal)"}
PAGES = ["TL2014_DE_2", "TL2014_SG_1", "TL2014_SG_2", "TL2014_AU_2", "TL2014_ID_1", "TL2014_ID_2", "TL2014_EU_1", "TL2014_MY_2",
         "WC2014_PR", "WC2014_UK", "WC2014_EU", "WC2014_MX"]


def get(url):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read().decode("utf-8", "replace")
    time.sleep(1)
    return data


def main():
    out = {}
    for page in PAGES:
        html = get(f"https://en.cf-vanguard.com/deckrecipe/detail/{page}")
        parts = re.split(r'<h4 class="style-h4 large">', html)[1:]
        for part in parts:
            title = re.sub(r"<[^>]+>", "", part.split("</h4>")[0]).strip()
            cards = re.findall(r'cardno=([A-Z0-9]+/[A-Z0-9]+)EN" title="([^"]+)">.*?<span class="num">(\d+)</span>', part, re.S)
            cards = [(c, n.replace("&quot;", '"').replace("&#039;", "'").replace("&amp;", "&"), int(k)) for c, n, k in cards]
            out[f"{page}: {title}"] = cards
            print(page, "|", title, "|", sum(k for _, _, k in cards), "cards, sets", sorted({c.split("/")[0] for c, _, _ in cards}))
    (HERE / "recipes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
