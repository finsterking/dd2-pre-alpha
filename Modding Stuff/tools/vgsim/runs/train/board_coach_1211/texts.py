import json, glob, sys
want = json.load(open(r"I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\runs\train\board_coach_1211\survey.json", encoding="utf-8"))
codes = {}
for r in want:
    if r["hook"] == "Cost" or r["ex"].startswith("gzone") or r["ex"].startswith("damage"): continue
    codes.setdefault(r["code"], []).append((r["ab"], r["deck"], r["n"], r["ex"][:150], r["cid"]))
found = {}
def walk(x):
    if isinstance(x, dict):
        i = str(x.get("id", ""))
        for c in codes:
            if i.startswith(c) and c not in found and x.get("txt"):
                found[c] = x["txt"]
        for v in x.values(): walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
for f in glob.glob(r"I:\Dear Days 2 Modded\Modding Stuff\sets\*\_data\dingdongdb.json"):
    walk(json.load(open(f, encoding="utf-8")))
    if len(found) == len(codes): break
for c, rs in codes.items():
    print("=====", c, rs)
    print(found.get(c, "?? no text"))
