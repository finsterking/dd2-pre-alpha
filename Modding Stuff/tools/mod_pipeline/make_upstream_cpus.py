"""Our CPU opponents Chrono Shindou (47, standard) and Ren Suzugamori (50, vintage) into the author's repo clone, in THEIR CPU
format (packs/cpus/*.json, read by their cpus.py / installer), on branch cpu-chrono-ren off origin/main. User 2026-11-12: "and
can also add our chrono and ren" (not the role-play fighters).

Decks = our recipes 247 / 170 (codes from the live tables). AI = our own trained AI of each deck (own_ai.py: 6247 / 6170) as
TEXT Lua their installer builds: the retail script comes in through their {{GAME_SCRIPT:logic:N}} placeholder,
  chrono_logic.lua  ai_training.compile_wrapper's source (retail 0098 + the training block), var = the game's 0098
  ren_logic.lua     ai_debug.wrapped's source (rules wrapper around retail 0099 + the training block), logging off
  ren_var.lua       our card table fight_ai_var_0099 (make_ai_table.py output, compiled Lua) inside a text loader
Checks (no game): their cpus.check_spec + cpus.script_bytes build every script; built with our numbers / logging, the logic
chunks equal our installed fight_ai_6247 / 6170 (string.dump stripped); the var loader defines the same tables as our file;
every card code is a game card or a card of their repo. Nothing is pushed.

python -E -X utf8 make_upstream_cpus.py
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
UP = WORK / "authors_repo" / "VGDD2-Fan-Mod"
BRANCH = "cpu-chrono-ren"
OWN = GAME / "Modding Stuff" / "source" / "mods" / "own_cpu_ai" / "resources" / "lua" / "fight_ai"
SHARED_VAR = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "lua" / "fight_ai" / "fight_ai_var_0099.bla"
AI_DIR = "tristen_ai"
# name, character, regulation, row, our recipe, their deck id, their AI number, base game AI
CPUS = [("chrono", "Chrono Shindou", 47, "standard", "game", 247, 247, 9247, 98),
        ("ren", "Ren Suzugamori", 50, "vintage", "new", 170, 270, 9170, 99)]


def git(*args):
    return subprocess.run(["git", "-C", str(UP), *args], capture_output=True, text=True, check=True).stdout.strip()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out:
        out.write(text)


def sources():
    """{file name: text} of the three AI files (our build's own Lua sources, the retail chunk as their placeholder)."""
    sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS / "re" / "pylibs")]
    import ai_debug
    import ai_training
    plan = ai_training.plan()
    head = ("-- {who}'s CPU deck: the game's AI {base:04d} with Tristen's trained changes (measured in his rules simulator; the game's\n"
            "-- own script is loaded first, then the changes wrap its decision functions). Fan contribution by Tristen.\n")
    chrono = (head.format(who="Chrono Shindou", base=98) +
              "local RETAIL = {{GAME_SCRIPT:logic:98}}\n"
              'local retail = assert(load(RETAIL, "=fight_ai_{{AI_NUMBER}}", "b"))\n'
              "retail()\n" + ai_training.patch_block(6247, plan))
    ren = (head.format(who="Ren Suzugamori", base=99) +
           "-- The rules wrapper also answers the decisions the generic script 0099 has no function for (vintage stand trigger).\n"
           "local LOGGING = {{LOGGING}}\nlocal RETAIL = {{GAME_SCRIPT:logic:99}}\n" + ai_debug.WRAPPER + ai_training.patch_block(6170, plan))
    var = ("-- Card table for the generic AI 0099 with rows for the cards of Tristen's CPU decks (Ren's Revengers among them): the\n"
           "-- game's fight_ai_var_0099 rows + one row per added card, as compiled Lua 5.3 (the table is built as bytecode by his\n"
           "-- make_ai_table.py, so it comes as a chunk in a string). Fan contribution by Tristen.\n"
           'assert(load("' + "".join(f"\\{b:03d}" for b in SHARED_VAR.read_bytes()) + '", "=fight_ai_var_{{AI_NUMBER}}", "b"))()\n')
    return {"chrono_logic.lua": chrono, "ren_logic.lua": ren, "ren_var.lua": var}


def specs():
    sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS / "re"), str(TOOLS / "re" / "pylibs")]
    import cpu_deck_check as cdc
    import make_updated_fighters as muf
    tables = {"standard": cdc.recipes(muf.RECIPES), "vintage": cdc.recipes(muf.VINTAGE)}
    pool = cdc.load_pool(play=True)
    out = {}
    for key, who, chara, reg, row, ours, rid, ai, base in CPUS:
        r = tables[reg][ours]
        h = r["header"]
        deck = {"id": rid, "ai_script": ai, "cover": pool[h[3]].code}
        if reg == "standard":
            deck["ride"] = [pool[c].code for c in h[9:13]]
        else:
            deck["first_vanguard"] = pool[h[9]].code
        deck["cards"] = [[pool[c].code, n] for c, n in r["cards"]]
        script = {"number": ai, "logic": f"{AI_DIR}/{key}_logic.lua",
                  "var": {"copy": base} if key == "chrono" else f"{AI_DIR}/{key}_var.lua"}
        if key == "ren":
            script["params"] = {"LOGGING": "false"}
        out[key] = {
            "_note": f"{who} as a CPU FIGHT opponent ({reg}), fan contribution by Tristen (GitHub PR, 2026-11-12): his CPU deck "
                     f"(his recipe {ours}) in the Hard slot, played by the game's AI {base:04d} with his trained changes (AI script "
                     f"{ai}, packs/cpus/{AI_DIR}/).",
            "character": chara, "regulation": reg, "row": row, "unlock": "always", "decks": [None, deck], "ai_scripts": [script]}
    return out


def check(text_of, spec_of):
    """Their own cpus.py builds every script; our installed files and their repo's cards are the reference."""
    code = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(UP)!r})\n"
        "import modtool, cpus\nfrom lpkg import Archive\n"
        f"arc = Archive({str(GAME / 'app')!r})\n"
        "ids = modtool.code_ids(arc)\nout = {'retail': sorted(ids)}\n"
        "for s in cpus.load_cpus():\n"
        "    if s['_file'] not in ('chrono.json', 'ren.json'):\n        continue\n"
        "    cpus.check_spec(s)\n"
        "    for a in s['ai_scripts']:\n"
        "        for kind in ('logic', 'var'):\n"
        "            out[s['_file'] + ':' + kind] = cpus.script_bytes(arc, s, a, kind, arc).decode('latin-1')\n"
        "            if kind == 'logic':\n"
        "                b = dict(a, number=6000 + {'chrono.json': 247, 'ren.json': 170}[s['_file']], params={'LOGGING': 'true'})\n"
        "                out[s['_file'] + ':ours_on'] = cpus.script_bytes(arc, s, b, kind, arc).decode('latin-1')\n"
        "                b = dict(b, params={'LOGGING': 'false'})\n"
        "                out[s['_file'] + ':ours_off'] = cpus.script_bytes(arc, s, b, kind, arc).decode('latin-1')\n"
        "print(json.dumps(out))\n")
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", "-c", code], capture_output=True, text=True, cwd=UP)
    if r.returncode:
        raise SystemExit("their cpus.py refused the specs:\n" + r.stderr[-3000:])
    built = json.loads(r.stdout.strip().splitlines()[-1])
    import lupa.lua53 as lua53
    import make_updated_fighters as muf

    def stripped(chunk, mode):
        rt = lua53.LuaRuntime(encoding=None)
        rt.globals()[b"src"] = chunk
        return rt.execute(b"return string.dump(assert(load(src, '=x', '" + mode + b"')), true)")
    ok = True
    for key, who, chara, reg, row, ours, rid, ai, base in CPUS:
        mine = stripped((OWN / f"fight_ai_{6000 + ours:04d}.bla").read_bytes(), b"b")
        def body(text):          # without the header comment: a stripped dump still holds each function's line numbers
            lines = text.encode("latin-1").split(b"\n")
            return b"\n".join(lines[next(k for k, line in enumerate(lines) if not line.startswith(b"--")):])
        same = [m for m in ("on", "off") if stripped(body(built[f"{key}.json:ours_{m}"]), b"t") == mine]
        stripped(built[f"{key}.json:logic"].encode("latin-1"), b"t")                 # the PR's own text compiles
        print(f"{who}: their cpus.py builds AI {ai}; with our number it equals our installed fight_ai_{6000 + ours:04d} "
              f"(logging {same or 'NO MATCH'})")
        ok = ok and bool(same)
        theirs = {}
        for p in (UP / "cards").glob("*/*.json"):
            d = json.loads(p.read_text(encoding="utf-8"))
            if "code" in d:
                theirs[d["code"]] = d["id"]
        deck = spec_of[key]["decks"][1]
        codes = [c for c, _ in deck["cards"]] + deck.get("ride", []) + [deck.get("first_vanguard"), deck["cover"]]
        missing = sorted({c for c in codes if c and c not in built["retail"] and c not in theirs})
        print(f"  deck {rid}: {sum(n for _, n in deck['cards'])} cards, codes not in the game or their repo: {missing or 'none'}")
        ok = ok and not missing
    # the var loader defines the same tables as our compiled file
    def tables(chunk, mode):
        rt = lua53.LuaRuntime(encoding=None)
        rt.execute(muf.STUBS.encode())
        rt.globals()[b"src"] = chunk
        rt.execute(b"assert(load(src, '=var', '" + mode + b"'))()")          # the file defines TableSetInit, the game calls it
        return rt.execute(b"TableSetInit() local ids = 0 for i = 1, #DeckCardTbl do ids = ids + DeckCardTbl[i].id end "
                          b"return ids, #DeckCardTbl, #ComPrioList, #UniquePrioList")
    a, b = tables(built["ren.json:var"].encode("latin-1"), b"t"), tables(SHARED_VAR.read_bytes(), b"b")
    print(f"  Ren's card table through the text loader: {a[1]} rows, same table sizes as our file: {tuple(a) == tuple(b)}")
    return ok and tuple(a) == tuple(b)


def main():
    git("fetch", "origin")
    if git("branch", "--show-current") != BRANCH:
        if git("status", "--porcelain"):
            raise SystemExit("the clone has uncommitted changes")
        git("checkout", BRANCH) if git("branch", "--list", BRANCH) else git("checkout", "-b", BRANCH, "origin/main")
    text_of, spec_of = sources(), specs()
    for name, text in text_of.items():
        write(UP / "packs" / "cpus" / AI_DIR / name, text)
    for key, spec in spec_of.items():
        write(UP / "packs" / "cpus" / f"{key}.json", json.dumps(spec, ensure_ascii=False, indent=1) + "\n")
    readme = UP / "packs" / "cpus" / "README.md"
    text = readme.read_text(encoding="utf-8")
    anchor = "\n## Working on the fan AI (packs/cpus/ai/)"
    note = ("- `chrono.json`, `ren.json` (in the package; fan contribution by Tristen, 2026-11-12): Chrono Shindou (47) on the Standard\n"
            "  list and Ren Suzugamori (50) on the Vintage list, one deck each in the Hard slot (recipes 247 / 270). They are played by\n"
            "  the GAME's scripts with his trained changes, not by the fan AI: AI 9247 = script 0098 + changes, AI 9170 = the generic\n"
            "  script 0099 inside his rules wrapper (it also answers the vintage stand trigger) + changes, with his card table\n"
            "  (`tristen_ai/ren_var.lua`: compiled Lua in a text loader, the table is built as bytecode). `tristen_ai/*.lua` are text\n"
            "  scripts with `{{GAME_SCRIPT:logic:N}}`; they do not use `Fan.*`.\n")
    if note not in text:
        if text.count(anchor) != 1:
            raise SystemExit("their packs/cpus/README.md changed: the fan AI section heading")
        write(readme, text.replace(anchor, note + anchor))
    sys.exit(0 if check(text_of, spec_of) else 1)


if __name__ == "__main__":
    main()
