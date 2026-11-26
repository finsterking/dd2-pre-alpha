"""Our CPU decks of Misaki Tokura (57), Toshiki Kai (49) and Reverse Kai (61) into the author's repo, in THEIR CPU format
(packs/cpus/*.json), next to the page-set fighters of the same branch (user 2026-11-15: "ship kai/reverse kai and misaki
easy/normal cant do hard missing cards": Misaki's HARD deck 296 Yggdrasil needs EB12 cards their repo does not have).

Decks = our recipes from the live tables, in the slots our CPU list row has them (achievement fields 7-10 = deck slots 0-3):
  Misaki 57   normal 292 Minerva, easy 173 Tsukuyomi       Kai 49   easy 691 (their id 271: CPU deck ids stay 200-299)
  Reverse Kai 61   normal 290
AI = our own trained AI of each deck (own_ai.py 6NNN: the ai_debug.py rules wrapper around retail 0099 + that deck's training
block) as TEXT Lua, exactly as make_upstream_cpus.py did for Ren; card table = our current fight_ai_var_0099 (fan_var.lua).
AI numbers 9000 + our recipe: 9173 ends in 3 like our 6173, so easy Misaki never gets drive / damage triggers, as in our game.
Checks (no game): their cpus.check_spec + cpus.script_bytes build every script; with our numbers the logic equals our installed
fight_ai_6NNN (string.dump stripped); every card code is a game card or a card of their repo.

python -E -X utf8 make_upstream_fan_cpus.py REPO_DIR       (a checkout of the branch, e.g. authors_repo/wt-fighters)
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_upstream_cpus as muc  # noqa: E402

AI_DIR = muc.AI_DIR
VAR = "fan_var.lua"
# key, name, character, slot of each deck: (slot, our recipe, their id)
CPUS = [("misaki", "Misaki Tokura", 57, [(2, 292, 292), (3, 173, 173)]),
        ("kai", "Toshiki Kai", 49, [(3, 691, 271)]),
        ("reverse_kai", "Reverse Kai", 61, [(2, 290, 290)])]
SLOT_NAMES = ("first", "Hard", "Normal", "Easy")    # deck slots = achievement fields 7-10 (Ren: slot 1, Hard)


def logic_text(who, ours, plan):
    import ai_debug
    import ai_training
    return ("-- " + who + "'s CPU deck (his recipe " + str(ours) + "): the game's generic AI 0099 inside Tristen's rules wrapper with his\n"
            "-- trained changes (measured in his rules simulator). Fan contribution by Tristen.\n"
            "local LOGGING = {{LOGGING}}\nlocal RETAIL = {{GAME_SCRIPT:logic:99}}\n" + ai_debug.WRAPPER + ai_training.patch_block(6000 + ours, plan))


def build(repo: Path):
    sys.path[:0] = [str(HERE), str(muc.TOOLS), str(muc.TOOLS / "donor_modtool"), str(muc.TOOLS / "re"), str(muc.TOOLS / "re" / "pylibs")]
    import ai_training
    import cpu_deck_check as cdc
    import make_updated_fighters as muf
    plan = ai_training.plan()
    vintage = cdc.recipes(muc.GAME / "modloader" / "cache" / "overrides" / muf.VINTAGE.relative_to(muf.VINTAGE.parents[3]))   # the live tables (691 is not in mod shared)
    pool = cdc.load_pool()
    cpus = repo / "packs" / "cpus"
    var = muc.SHARED_VAR.read_bytes()
    muc.write(cpus / AI_DIR / VAR, "-- Card table for the generic AI 0099 with rows for the cards of Tristen's CPU decks: the game's fight_ai_var_0099\n"
              "-- rows + one row per added card, as compiled Lua 5.3 (his make_ai_table.py, Misaki / Kai / Reverse Kai decks too).\n"
              'assert(load("' + "".join(f"\\{b:03d}" for b in var) + '", "=fight_ai_var_{{AI_NUMBER}}", "b"))()\n')
    for key, who, chara, decks in CPUS:
        slots, scripts = [None] * 4, []
        for slot, ours, rid in decks:
            h = vintage[ours]["header"]
            name = f"{key}_{ours}_logic.lua"
            muc.write(cpus / AI_DIR / name, logic_text(who, ours, plan))
            slots[slot] = {"id": rid, "ai_script": 9000 + ours, "cover": pool[h[3]].code, "first_vanguard": pool[h[9]].code,
                           "cards": [[pool[c].code, n] for c, n in vintage[ours]["cards"]]}
            scripts.append({"number": 9000 + ours, "logic": f"{AI_DIR}/{name}", "var": f"{AI_DIR}/{VAR}", "params": {"LOGGING": "false"}})
        while slots and slots[-1] is None:
            slots.pop()
        what = ", ".join(f"his recipe {o} in the {SLOT_NAMES[s]} slot (AI {9000 + o})" for s, o, _ in decks)
        spec = {"_note": f"{who} as a CPU FIGHT opponent (vintage), fan contribution by Tristen (GitHub PR, 2026-11-15): {what}, "
                         f"each played by the game's AI 0099 with his trained changes (packs/cpus/{AI_DIR}/).",
                "character": chara, "regulation": "vintage", "row": "new", "unlock": "always", "decks": slots, "ai_scripts": scripts}
        muc.write(cpus / f"{key}.json", json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
    return [key for key, *_ in CPUS]


def check(repo: Path, keys):
    """Their cpus.py builds every script; our installed AI files and their repo's cards are the reference."""
    code = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(repo)!r})\n"
        "import modtool, cpus\nfrom lpkg import Archive\n"
        f"arc = Archive({str(muc.GAME / 'app')!r})\n"
        "out = {'retail': sorted(modtool.code_ids(arc)), 'decks': {}}\n"
        f"for s in cpus.load_cpus():\n    if s['_file'][:-5] not in {keys!r}:\n        continue\n"
        "    cpus.check_spec(s)\n"
        "    out['decks'][s['_file']] = [d for d in s['decks'] if d]\n"
        "    for a in s['ai_scripts']:\n"
        "        out[str(a['number']) + ':var'] = cpus.script_bytes(arc, s, a, 'var', arc).decode('latin-1')\n"
        "        for m in ('true', 'false'):\n"
        "            b = dict(a, number=a['number'] - 3000, params={'LOGGING': m})\n"
        "            out[str(a['number']) + ':' + m] = cpus.script_bytes(arc, s, b, 'logic', arc).decode('latin-1')\n"
        "print(json.dumps(out))\n")
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", "-c", code], capture_output=True, text=True, cwd=repo)
    if r.returncode:
        raise SystemExit("their cpus.py refused the specs:\n" + r.stderr[-3000:])
    built = json.loads(r.stdout.strip().splitlines()[-1])
    import lupa.lua53 as lua53

    def stripped(chunk, mode):
        rt = lua53.LuaRuntime(encoding=None)
        rt.globals()[b"src"] = chunk
        return rt.execute(b"return string.dump(assert(load(src, '=x', '" + mode + b"')), true)")

    def body(text):          # without the header comment: a stripped dump still holds each function's line numbers
        lines = text.encode("latin-1").split(b"\n")
        return b"\n".join(lines[next(k for k, line in enumerate(lines) if not line.startswith(b"--")):])
    theirs = {}
    for p in (repo / "cards").glob("*/*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        if "code" in d:
            theirs[d["code"]] = d["id"]
    ok = True
    for key, who, chara, decks in CPUS:
        for slot, ours, rid in decks:
            mine = stripped((muc.OWN / f"fight_ai_{6000 + ours:04d}.bla").read_bytes(), b"b")
            same = [m for m in ("true", "false") if stripped(body(built[f"{9000 + ours}:{m}"]), b"t") == mine]
            var_same = stripped(built[f"{9000 + ours}:var"].encode("latin-1"), b"t") is not None and \
                (muc.OWN / f"fight_ai_var_{6000 + ours:04d}.bla").read_bytes() == muc.SHARED_VAR.read_bytes()
            deck = next(d for d in built["decks"][f"{key}.json"] if d["id"] == rid)
            codes = [c for c, _ in deck["cards"]] + [deck["first_vanguard"], deck["cover"]]
            missing = sorted({c for c in codes if c not in built["retail"] and c not in theirs})
            print(f"{who} {SLOT_NAMES[slot]}: deck {rid} = our {ours}, {sum(n for _, n in deck['cards'])} cards, not in the game or their "
                  f"repo: {missing or 'none'}; AI {9000 + ours} = our fight_ai_{6000 + ours:04d} (logging {same or 'NO MATCH'}), "
                  f"card table = ours: {var_same}")
            ok = ok and bool(same) and not missing and var_same
    return ok


if __name__ == "__main__":
    repo = Path(sys.argv[1]).resolve()
    sys.exit(0 if check(repo, build(repo)) else 1)
