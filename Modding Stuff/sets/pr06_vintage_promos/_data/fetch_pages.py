"""PR06 step 1 (2026-11-24): the user's "G" promo rows (notes/sets/promo_list_user_20261124.tsv) -> the DingDongDB page of each
name (via the Super mod's code; the page holds every printing of the card) -> ddb_pages.json {name: {"super": code, "recs": [...]}}.
Names we already have / list only (LIST_ONLY) are skipped. 1 request/s, reruns skip names already fetched.

python -E -X utf8 fetch_pages.py
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2]
sys.path.insert(0, str(HERE.parents[1] / "dzss13" / "_data"))
from fetch_dingdongdb import records  # noqa: E402

OUT = HERE / "ddb_pages.json"
SRC = json.loads((WORK / "notes/sets/promo_gap_20261124_sources.json").read_text(encoding="utf-8"))
# already ours (sets/pr_vintage_promos, retail PR/0021, booster G-TCB02/048): listed in the notes, not rebuilt
LIST_ONLY = {"Sanctuary Guard Guarantee": "PR/0269", "Knight of Solemnity, Balberith": "PR/0299",
             "Stealth Fiend, Nyudo Cloud": "PR/0300", "Dimensional Robo Operator, Yuka": "PR/0301",
             "Blast Monk of the Thundering Foot": "PR/0302", "Fiercebau": "PR/0312", "Lizard Soldier, Bellog": "PR/0316",
             "Stealth Fiend, Lake Diver": "G-TCB02/048", "Dark Metal Chameleon": "PR/0318", "Flying Librarian": "PR/0319",
             "Magical Yell, Nina": "PR/0321", "Brillian Blister": "PR/0326", "Waving Deletor, Greidhol": "PR/0337",
             "Dragon Undead, Skull Dragon": "PR/0021"}
# names with no Super data: their DingDongDB page code, found by hand (open question when None)
HAND_PAGE = {"Leizbau": "MB/062", "Knight of Corruption, Keabar": "MB/083", "Knight of Heavy Strike, Dibatere": "PR/0588",
             "Pirate King of the Roseate Twilight, Nightros": "PR/0686", "Imbrian Dragon": "PR/0703", "Chouchou, Parral": "PR/0704",
             # DingDongDB's official EN name is "Demon Stealth Beast of Reckless Hunger, Mousu" (PR/0751, = D-PV01/084)
             "Demon Stealth Beast of Tyranny, Mousu": "PR/0751",
             # Super's PR/0320 has no DingDongDB page: the card's records from its booster page (G-TB01/001)
             "Mikazuki Munechika (Grade 2)": "G-TB01/001"}


def names():
    return [k for k, v in SRC.items() if v["cat"].startswith("G") and k not in LIST_ONLY]


def super_code(v):
    sup = v["super"]
    for pref in ("PR - Vintage", "MB"):
        hit = [s for s in sup if s[3].startswith(pref)]
        if hit:
            return hit[0][0]
    return sup[0][0] if sup else None


def main():
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for name in names():
        code = HAND_PAGE.get(name) or super_code(SRC[name])
        if name in data and data[name]["recs"] or not code:
            if not code:
                print("NO CODE", name)
            continue
        url = "https://dingdongdb.me/vanguard/cards/" + urllib.parse.quote(code, safe="")
        req = urllib.request.Request(url, headers={"User-Agent": "dd2-mod-research (personal, 1 req/s)"})
        try:
            recs = records(urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))
        except Exception as e:     # a rerun retries it
            print(code, "ERROR", e)
            recs = []
        data[name] = {"super": code, "recs": recs}
        print(code, name, [r["id"] for r in recs])
        OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        time.sleep(1)


if __name__ == "__main__":
    main()
