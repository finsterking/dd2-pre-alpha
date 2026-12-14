"""English names for the deck library's Japanese-only cards -> decks/from_games/_names.json (name, code, clan, source). extract_all_decks.py reads it.

Order: our mods' card data, DingDongDB records already fetched, then the Cardfight wiki: search by the Japanese name, and accept a page only if its kanji, kana or jpname
field equals that name. One request a second; re-running keeps what it has, so it can stop and resume. Names no source confirms stay Japanese, listed as unmatched.

python -E -X utf8 lookup_card_names.py
"""
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
GAME = WORK.parent
LIB = WORK / "decks" / "from_games"
CACHE = WORK / "decks" / "from_games_names.json"
WIKI = "https://cardfight.fandom.com/api.php"
AGENT = "VGDD2-deck-notes/1.0 (personal card name lookup, 1 request per second)"
RUBY = re.compile(r"\{\{Ruby\|([^|}]*)\|[^}]*\}\}")
CODE = re.compile(r"\b((?:[A-Z]+-)?[A-Z]+\d*/[A-Z]*\d{2,4})\b")


def norm(s):
    return re.sub(r"[\s　・]", "", unicodedata.normalize("NFKC", s or ""))


def wanted():
    names = set()
    for p in LIB.rglob("*.txt"):
        for line in p.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\d+ (?:3DS|EX) \S+\s+# (.*)", line)
            if m and m[1] != "?":
                names.add(m[1].strip())
    return sorted(names)


def local_sources():
    known = {}
    for f in (GAME / "Modding Stuff" / "source" / "mods").glob("*/data/cards.json"):
        for c in json.loads(f.read_text(encoding="utf-8-sig")):
            t = c.get("text") or {}
            en, jp = (t.get("en") or {}).get("name"), (t.get("jp") or {}).get("name")
            if en and jp:
                known.setdefault(norm(jp), {"name": en, "code": c["card_number"], "clan": None, "source": f"mod {f.parents[1].name}"})
    for f in (WORK / "sets").glob("*/_data/dingdongdb.json"):
        for code, printings in json.loads(f.read_text(encoding="utf-8")).items():
            for p in printings:
                if p.get("n") and p.get("nj"):
                    known.setdefault(norm(p["nj"]), {"name": p["n"], "code": code.removesuffix("EN"), "clan": p.get("clan"), "source": "DingDongDB"})
    return known


def get(params):
    url = WIKI + "?" + urllib.parse.urlencode({**params, "format": "json"})
    time.sleep(1)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for attempt in range(3):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == 2:
                raise
            print("retry", e, flush=True)
            time.sleep(10)


def field(text, name):
    m = re.search(rf"^\|\s*{name}\s*=\s*(.*)$", text, re.M)
    return m[1].strip() if m else ""


def wiki_lookup(jp):
    want = norm(jp)
    hits = get({"action": "query", "list": "search", "srsearch": jp, "srlimit": 4}).get("query", {}).get("search", [])
    hits.sort(key=lambda h: "(" in h["title"])       # the plain page before (V Series) / (ZERO) ones
    for hit in hits:
        if hit["title"].startswith(("Card Gallery", "Card Errata", "Category", "Template")) or ":" in hit["title"]:
            continue
        page = get({"action": "parse", "page": hit["title"], "prop": "wikitext"})
        text = page.get("parse", {}).get("wikitext", {}).get("*", "")
        fields = [field(text, "kanji"), field(text, "kana"), RUBY.sub(r"\1", field(text, "jpname"))]
        if want in [norm(x) for x in fields]:
            clan = re.sub(r"[\[\]]", "", field(text, "clan")).split("|")[-1].strip() or re.sub(r"[\[\]]", "", field(text, "nation")).strip()
            codes = CODE.findall(text)
            return {"name": field(text, "name") or re.sub(r"\s*\(.*\)$", "", hit["title"]), "code": codes[0] if codes else "", "clan": clan or None, "source": "Cardfight wiki"}
    return None


def main():
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    names = wanted()
    known = local_sources()
    for jp in names:
        if not cache.get(jp) and norm(jp) in known:
            cache[jp] = known[norm(jp)]
    todo = [jp for jp in names if jp not in cache]
    print(len(names), "names,", len(names) - len(todo), "known,", len(todo), "to look up", flush=True)
    for k, jp in enumerate(todo):
        try:
            cache[jp] = wiki_lookup(jp)
        except Exception as e:
            print("stopped on", jp, repr(e)[:120], flush=True)
            break
        if k % 25 == 0:
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")
            print(k, "of", len(todo), "matched so far", sum(1 for v in cache.values() if v), flush=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")
    print("done:", sum(1 for v in cache.values() if v), "matched,", sum(1 for v in cache.values() if not v), "unmatched", flush=True)


if __name__ == "__main__":
    main()
