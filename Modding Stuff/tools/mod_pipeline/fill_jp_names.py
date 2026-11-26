"""Japanese names for mod cards whose spec "name_jp" is still the English name (2026-11-10).

'"X" in its card name' checks need the card's Japanese name (check_name_parts.py). DingDongDB's English record often has none;
this takes it from another DingDongDB record of the same card, else from the Cardfight wiki card page ("|kanji = "), and
writes name_jp / reading_jp into the spec. Names found on the wiki are kept in sets/_jp_names.json so a re-run asks nothing.

python -E -X utf8 fill_jp_names.py [--dry-run]
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
SETS = WORK / "sets"
CACHE = SETS / "_jp_names.json"
UA = {"User-Agent": "dd2-mod-research (personal, 1 req/s)"}
API = "https://cardfight.fandom.com/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&redirects=1&format=json&titles="


def ddb_names():
    out = {}
    for p in SETS.glob("*/_data/dingdongdb*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for recs in d.values():
            for r in recs if isinstance(recs, list) else ():
                if r.get("n") and r.get("nj") and r["nj"] != r["n"]:
                    out.setdefault(r["n"], r["nj"])
    return out


def wiki_names(names):
    out = {}
    for i in range(0, len(names), 40):
        batch = names[i:i + 40]
        url = API + urllib.parse.quote("|".join(batch))
        data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
        q = data.get("query", {})
        back = {}                                   # the title a page answers to -> the name we asked for
        for key in ("normalized", "redirects"):
            for r in q.get(key, []):
                back[r["to"]] = back.get(r["from"], r["from"])
        for page in q.get("pages", {}).values():
            text = ((page.get("revisions") or [{}])[0].get("slots", {}).get("main", {}) or {}).get("*", "")
            m = re.search(r"\|\s*kanji\s*=\s*([^\n|]+)", text)
            if m and m.group(1).strip():
                out[back.get(page["title"], page["title"])] = m.group(1).strip()
        time.sleep(1)
    return out


def main():
    dry = "--dry-run" in sys.argv
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    known = {**ddb_names(), **cache}
    todo = []
    for path in sorted(SETS.glob("*/cards/*/*.json")):
        s = json.loads(path.read_text(encoding="utf-8"))
        if s.get("name") and s.get("name_jp") == s["name"]:
            todo.append((path, s))
    ask = sorted({s["name"] for _p, s in todo if s["name"] not in known})
    if ask:
        found = wiki_names(ask)
        cache.update(found)
        known.update(found)
        if not dry:
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    done, left = 0, []
    for path, s in todo:
        jp = known.get(s["name"])
        if not jp:
            left.append(f"{s['code']} {s['name']}")
            continue
        if s.get("reading_jp") == s["name"]:
            s["reading_jp"] = jp
        s["name_jp"] = jp
        done += 1
        if not dry:
            path.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{done} specs get a Japanese name{' (dry run)' if dry else ''}; {len(left)} still without one")
    for x in left:
        print("  " + x)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
