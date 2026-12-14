"""Which cards does a new donor package change? Rebuilds every card mod (mods/<id> with data/cards.json) from the
package's specs (same cards, same order, no art) into a scratch folder and compares card rows, ability rows and
shared choice updates with the installed mods. Prints the changed card codes per mod; builds nothing in mods/.

python -E compare_donor_package.py PACKAGE_DIR [--mods dzbt09,dzbt10]
"""
import argparse
import _winapi
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
MODS = GAME / "Modding Stuff" / "source" / "mods"
CARD_ROW, ABILITY_ROW = 172, 7144


def rows(path: Path, size: int) -> list[bytes]:
    data = path.read_bytes() if path.exists() else b""
    return [data[k:k + size] for k in range(0, len(data), size)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("package", type=Path)
    p.add_argument("--mods")
    p.add_argument("--all-specs", action="store_true", help="build the rest of the package too: for mods whose cards copy other fan sets' abilities")
    p.add_argument("--scratch", type=Path, default=GAME / "Modding Stuff" / "output" / "compare_donor_package")
    args = p.parse_args()
    data = args.package / "data"
    by_code = {c["code"]: data / c["spec"] for c in json.loads((data / "package.json").read_text(encoding="utf-8"))["cards"]}
    wanted = args.mods.split(",") if args.mods else None
    for mod in sorted(MODS.iterdir()):
        cards_json = mod / "data" / "cards.json"
        if not cards_json.exists() or (wanted and mod.name not in wanted):
            continue
        info = json.loads((mod / "mod.json").read_text(encoding="utf-8-sig"))
        cards = json.loads(cards_json.read_text(encoding="utf-8-sig"))
        specs = [by_code.get(c["card_number"]) for c in cards]
        missing = [c["card_number"] for c, s in zip(cards, specs) if s is None]
        if missing:
            print(f"{mod.name}: {len(missing)} cards not in the package: {missing[:5]}")
            continue
        out = args.scratch / mod.name
        rest = []
        if args.all_specs:  # the whole package first, in package order, as one folder argument (command line limit);
            folder = args.scratch / f"rest_{mod.name}"  # cards are matched by code below, not by position
            shutil.rmtree(folder, ignore_errors=True)
            folder.mkdir(parents=True)
            for n, s in enumerate(by_code.values()):
                shutil.copyfile(s, folder / f"{n:05d}_{s.name}")
            _winapi.CreateJunction(str(data / "cards" / "art"), str(folder / "art"))  # specs name pictures as art/...
            rest, specs = [str(folder)], []
        cmd = [sys.executable, "-E", str(HERE / "make_mod.py"), *[str(x.relative_to(data)) for x in specs], *rest, "--id", mod.name,
               "--name", info.get("name", mod.name), "--set", info.get("set", mod.name),
               "--priority", str(info.get("priority", 100)), "--out", str(out), "--no-art", "--quiet"]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=data)  # relative specs: the Windows command line limit
        if r.returncode:
            print(f"{mod.name}: build failed\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
            continue
        old_c, new_c = rows(mod / "compiled" / "card_rows.bin", CARD_ROW), rows(out / "compiled" / "card_rows.bin", CARD_ROW)
        built = json.loads((out / "data" / "cards.json").read_text(encoding="utf-8-sig"))
        new_by_code = {c["card_number"]: r for c, r in zip(built, new_c)}
        changed = [c["card_number"] for c, a in zip(cards, old_c) if new_by_code.get(c["card_number"]) != a]
        old_a, new_a = rows(mod / "compiled" / "ability_rows.bin", ABILITY_ROW), rows(out / "compiled" / "ability_rows.bin", ABILITY_ROW)
        ids = {c["card_id"]: c["card_number"] for c in cards}

        def by_card(rs):
            d = {}
            for r in rs:
                d.setdefault(int.from_bytes(r[:4], "little"), []).append(r)
            return d
        oa, na = by_card(old_a), by_card(new_a)
        ab_changed = sorted(ids[k] for k in ids if oa.get(k) != na.get(k))
        old_j = json.loads((mod / "data" / "abilities.json").read_text(encoding="utf-8-sig"))
        new_j = json.loads((out / "data" / "abilities.json").read_text(encoding="utf-8-sig"))
        text_changed = "-" if args.all_specs else len([1 for a, b in zip(old_j, new_j) if a != b]) + abs(len(old_j) - len(new_j))
        print(f"{mod.name}: cards {len(old_c)}->{len(new_c)}, card rows changed {len(changed)} {changed[:12]}; "
              f"ability rows {len(old_a)}->{len(new_a)}, cards with changed abilities {len(ab_changed)} {ab_changed[:12]}; "
              f"abilities.json entries changed {text_changed}")


if __name__ == "__main__":
    main()
