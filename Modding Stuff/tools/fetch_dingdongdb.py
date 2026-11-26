"""Fetch DingDongDB card records for whole sets (card pages only, never /api/; 1 request/s).

The sitemap /sitemap/cfv-cards.xml lists every card code; each page /vanguard/cards/<code> embeds one JSON record per
printing in the Next.js self.__next_f payload (id, n EN name, nj JP name, lang, rar, img, set, setName, type, g, pow,
crit, skills, nation, clan, race, reg, txt, txtJa, ill, twin, ng, pg, ck, lk).

python -E fetch_dingdongdb.py OUT.json SET [SET ...]      e.g. ... bt11.json BT11 TD10 TD11
Already fetched codes in OUT.json are kept (rerun to resume).
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "dd2-mod-research (personal, 1 req/s)"}


def get(url: str) -> str:
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")


def records(html: str) -> list[dict]:
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    text = "".join(json.loads(f'"{c}"') for c in chunks)
    out, seen = [], set()
    for m in re.finditer(r'\{"id":', text):
        depth, i = 0, m.start()
        for j in range(i, len(text)):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        rec = json.loads(text[i:j + 1])
                    except ValueError:
                        break
                    if "n" in rec and rec["id"] not in seen:     # vanilla records have no "txt"
                        seen.add(rec["id"])
                        out.append(rec)
                    break
    return out


def main():
    out, sets = Path(sys.argv[1]), sys.argv[2:]
    data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    sitemap = get("https://dingdongdb.me/sitemap/cfv-cards.xml")
    codes = sorted({urllib.parse.unquote(c) for c in re.findall(r"/vanguard/cards/([^<]+)</loc>", sitemap)})
    todo = [c for c in codes if c.split("/")[0] in sets and re.search(r"EN(-[A-Z])?$", c) and c not in data]   # EB10/001EN-B / -W: two prints
    print(f"{len(todo)} pages to fetch for {sets}")
    for k, code in enumerate(todo, 1):
        try:
            data[code] = records(get("https://dingdongdb.me/vanguard/cards/" + urllib.parse.quote(code, safe="")))
        except Exception as e:                      # keep going; a rerun retries what is missing
            print(code, "ERROR", e)
        if k % 20 == 0:
            out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
            print(k, code)
        time.sleep(1)
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(data)} codes in {out}")


if __name__ == "__main__":
    main()
