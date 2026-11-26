"""Official Q&A (rulings) of our cards, from the Japanese site (2026-11-12, after Danielle: five official answers sat unread).

    python -E -X utf8 -m vgsim.rulings fetch [SET ...]   download the Q&A of every card (JSON endpoint, name checked) -> references/rulings_jp/<set>.json
    python -E -X utf8 -m vgsim.rulings report [SET ...]  every Q&A with whether a test mentions it ("Q483" in vgsim/tests/*.py) -> TODO list

A ruling becomes a test: put the Q number (e.g. Q483 BT13/009) in the test's docstring and `report` marks it covered.
The endpoint: https://cf-vanguard.com/manage/card-list-user/detail?expansion=N&cardno=BT13%2F009&defer_nav=1 returns JSON with "faqs"
(N is ignored). Our code and the JP number agree only for some sets, so a card is kept only when the JP name equals our name_jp; when the number gives another card (or 404) the card is looked up by its Japanese name (list?keyword=) and the JP number found that way is used.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from . import carddb as cdb

OUT = cdb.HERE.parents[1] / "references" / "rulings_jp"
URL = "https://cf-vanguard.com/manage/card-list-user/detail?expansion=1&cardno={}&defer_nav=1"
LIST = "https://cf-vanguard.com/manage/card-list-user/list?keyword={}"
SETS = ("BT10", "BT11", "BT12", "BT13", "BT14", "BT15", "BT16", "BT17", "EB06", "EB07", "EB08", "EB09", "EB10", "EB11", "EB12",
        "FC02", "TD10", "TD11", "TD12", "TD13", "TD14", "TD16", "TD17")


def get(code):
    req = urllib.request.Request(URL.format(urllib.parse.quote(code, safe="")), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def by_name(jp_name):
    """The JP site's own number for a card, found by its Japanese name (the English sets merge several JP sets, so BT16/001 here is not BT16/001 there)."""
    req = urllib.request.Request(LIST.format(urllib.parse.quote(jp_name)), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.loads(r.read().decode("utf-8")).get("items", [])
    return next((i["card_number"] for i in items if norm(i.get("card_name")) == norm(jp_name)), None)


def norm(s):
    return re.sub(r"[\s　]+", "", s or "")


def fetch(sets):
    OUT.mkdir(parents=True, exist_ok=True)
    cards = [c for c in cdb.load_db()["cards"].values() if c.code.split("/")[0] in sets and re.fullmatch(r"[A-Z0-9-]+/\d{3}[BW]?", c.code)]
    by_set = {}
    for c in sorted(cards, key=lambda c: c.code):
        try:
            d = get(c.code)
            if norm((d.get("card") or {}).get("card_name")) != norm(c.jp_name):
                raise LookupError("a different card under that number")
        except Exception:                                    # noqa: BLE001 - 404 or another card there: look the card up by name
            try:
                no = by_name(c.jp_name)
                d = get(no) if no else None
            except Exception as e:                           # noqa: BLE001
                print(f"  {c.code}: {e}")
                continue
            if not d:
                continue
            time.sleep(0.25)
        by_set.setdefault(c.code.split("/")[0], {})[c.code] = [{"q_id": f["qa_id"], "q": f["question"], "a": f["answer"],
                                                                "date": f["update_time"]} for f in d.get("faqs", [])]
        time.sleep(0.25)
    for s, rows in by_set.items():
        (OUT / f"{s}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{s}: {len(rows)} cards, {sum(len(v) for v in rows.values())} Q&A")


def report(sets):
    tests = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in (Path(__file__).parent / "tests").glob("*.py"))
    rf = OUT / "reviewed.txt"                                # "Q469 no game effect": read, nothing to test (a comment in a test must not count as coverage)
    reviewed = {m.group(1) for m in re.finditer(r"^Q(\d+)\b", rf.read_text(encoding="utf-8"), re.M)} if rf.exists() else set()
    todo, done, rev = {}, set(), set()
    for s in sets:
        f = OUT / f"{s}.json"
        if not f.exists():
            print(f"{s}: NO FILE (not fetched, or every card dropped by the name check)")
            continue
        for code, qas in json.loads(f.read_text(encoding="utf-8")).items():
            for q in qas:
                i = str(q["q_id"])
                if re.search(rf"Q{i}\b", tests):
                    done.add(i)
                elif i in reviewed:
                    rev.add(i)
                else:
                    todo.setdefault(i, [q["q"][:90], []])[1].append(code)
    for i, (text, codes) in sorted(todo.items(), key=lambda t: int(t[0])):
        print(f"Q{i} [{','.join(codes)}]: {text}")
    print(f"{len(done)} Q&A covered by a test, {len(rev)} reviewed (no test needed), {len(todo)} to read")


if __name__ == "__main__":
    cmd, sets = (sys.argv[1] if len(sys.argv) > 1 else "report"), (sys.argv[2:] or SETS)
    (fetch if cmd == "fetch" else report)(sets)
