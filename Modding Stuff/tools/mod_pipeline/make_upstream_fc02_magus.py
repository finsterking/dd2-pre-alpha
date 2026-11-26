"""Follow-up PR to #16 (vintage FC02, merged in his DZ-BT12.3.0): Pentagonal Magus PR/0080EN into his FC02 pack. The user
moved it from our vintage PR pack into FC02 on 2026-11-23, after make_upstream_fc02.py had left it out; it is missing on his
side only. Worktree authors_repo/wt-fc02-magus, branch fc02-pentagonal-magus (cut from his origin/main 75800334). Nothing pushed.

Id 27025 = our promo block (outside his ranges). Our rows are 'super:2672#n' refs (DD2 Super mod), which his installer cannot
read: each becomes a retail `from` + `set` like make_upstream_mt01.py does. Engine: declare.c (1050-1052 / 520), LB4 and name
part 261 "Magus" are his already.
Proof: his build_ability on the retail archive == our vintage_pr build's rows (output/test_mods/vintage_pr).

python -E -X utf8 make_upstream_fc02_magus.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
UP = WORK / "authors_repo" / "wt-fc02-magus"
SET = WORK / "sets" / "pr_vintage_promos"
BUILT = WORK / "output" / "test_mods" / "vintage_pr"
CODE, CID = "PR/0080EN", 27025
SOURCE = "fan contribution FC02 follow-up (Tristen with Claude, vintage_pr {ver} / tester pack 1.8.21, 2026-11-24)"
sys.path.insert(0, str(UP))
import abilities  # noqa: E402,F401  (his, first: the add-on's imports would find our donor copies otherwise)
import modtool  # noqa: E402  (his, from the worktree)
assert Path(modtool.__file__).resolve().parent == UP.resolve(), modtool.__file__
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_tester_addon as ta  # noqa: E402
import addon_install  # noqa: E402
sys.path.insert(0, str(HERE))
import make_upstream_mt01 as mt  # noqa: E402  (its super: -> retail from + set conversion; uses the modtool imported above)
assert mt.modtool is modtool
PRISTINE = WORK.parent / "app"                   # retail app/ (his installer builds from pristine files too)


def git(*args):
    return subprocess.run(["git", "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def write_json(path, data, indent=2):
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=indent)
        out.write("\n")


def his_ids():
    out = {}
    for f in (UP / "cards").glob("**/*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and isinstance(d.get("id"), int):
            out[d["id"]] = f
    return out


def card(arc):
    path = next(SET.glob("cards/*/PR_0080EN_*.json"))
    by_code = {s["code"]: s for s in (json.loads(p.read_text(encoding="utf-8")) for p in SET.glob("cards/*/*.json"))}
    spec = by_code[CODE]
    assert spec["id"] == CID, spec["id"]
    clash = his_ids().get(CID)
    if clash:
        raise SystemExit(f"id {CID} is his already: {clash}")
    conv = ta.convert(spec, by_code)
    for ch in conv.get("choices") or []:
        ch.pop("label_ids", None)
    real_find = modtool.find_ability
    addon_install.super_rows_patch(modtool, str(SET / "_data" / "super_rows.json"))
    super_find, modtool.find_ability = modtool.find_ability, real_find
    mt.convert_super(conv, arc, mt.candidates(arc), real_find, super_find)
    if ta.abilities_without_from(conv) or any(str(a["from"]).startswith("super:") for a in conv["abilities"]):
        raise SystemExit(f"{CODE}: an ability his installer cannot build")
    printed = UP / "art" / "fc02" / "printed"
    for key in ("art", "art_jp"):
        if spec.get(key):
            src = (path.parent / spec[key]).resolve()
            shutil.copyfile(src, printed / src.name)
            conv[key] = f"../../art/fc02/printed/{src.name}"
    info = json.loads((BUILT / "mod.json").read_text(encoding="utf-8-sig"))
    conv["_source"] = SOURCE.format(ver=info["version"])
    write_json(UP / "cards" / "fc02_pr" / path.name, conv)
    return conv


def pack():
    p = UP / "packs" / "packs.json"
    raw = p.read_text(encoding="utf-8")
    data = json.loads(raw)
    fc02 = next(k for k in data["packs"] if k["code"] == "FC02")
    if CODE not in fc02["cards"]:
        fc02["cards"].append(CODE)
    write_json(p, data, indent=1 if "\n \"" in raw[:200] else 2)


def package_summary():
    p = UP / "package" / "make_package.py"
    raw = p.read_bytes().decode("utf-8")
    old = "promo cards (PR/0086EN to PR/0219EN)"
    if raw.count(old) != 1:
        raise SystemExit(f"make_package.py changed: {old!r} found {raw.count(old)}x")
    p.write_bytes(raw.replace(old, "promo cards (PR/0080EN to PR/0219EN)").encode("utf-8"))


def registry():
    d = UP / "cards" / "fc02" / "_data"
    r = json.loads((d / "registry.json").read_text(encoding="utf-8"))
    r["cards"] = 91
    r["ids_also"] = [CID]
    r["ids_also_about"] = "PR/0080EN Pentagonal Magus keeps our promo-block id (follow-up PR, 2026-11-24)"
    write_json(d / "registry.json", r)
    cov = (SET / "_data" / "coverage.md").read_text(encoding="utf-8").split("\n## ")
    section = next(s for s in cov if s.startswith(CODE + " "))
    c = d / "coverage_fc02.md"
    raw = c.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"           # his file is CRLF: keep it
    t = raw.replace("\r\n", "\n")
    if f"## {CODE} " not in t:
        t = t.rstrip("\n") + "\n\n## " + section.rstrip("\n") + "\n"
        c.write_bytes(t.replace("\n", nl).encode("utf-8"))


def proof(arc, conv):
    rb = (BUILT / "compiled" / "ability_rows.bin").read_bytes()
    mine = [rb[k:k + 7144] for k in range(0, len(rb), 7144) if int.from_bytes(rb[k:k + 4], "little") == CID]
    assert len(mine) == len(conv["abilities"]), (len(mine), len(conv["abilities"]))
    bad = [i for i, a in enumerate(conv["abilities"]) if bytes(modtool.build_ability(arc, a, CID, i)[0]) != bytes(mine[i])]
    print(f"proof: {len(mine) - len(bad)} of {len(mine)} rows byte-identical to vintage_pr, differ {bad}")
    return not bad


def main():
    if git("status", "--porcelain"):
        raise SystemExit("the worktree has uncommitted changes")
    arc = modtool.Archive(str(PRISTINE))
    conv = card(arc)
    pack()
    package_summary()
    registry()
    ok = proof(arc, conv)
    print(f"{CODE} id {CID} on {git('branch', '--show-current')}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
