"""ONE copy of our CPU AI, in the author's layout (user 2026-11-21, memory feedback-tristen-ai-folder: "what u update our ai it
should go in to theat tristen's ai folder as well to keep it all orginzed"; feedback-our-ai-vs-his: his AI and ours, no FAN AI).

Writes Modding Stuff/packs/cpus/tristen_ai/ = the author's data/packs/cpus/tristen_ai layout (text Lua his cpus.py builds:
{{GAME_SCRIPT:logic:N}} / {{LOGGING}} / {{AI_NUMBER}} placeholders), one <name>_logic.lua per own AI (own_ai.DECKS: 6000 +
recipe), the card table fan_var.lua (our fight_ai_var_0099) and Ren's ren_var.lua, from the SAME sources the game files are
built from (ai_debug.WRAPPER + ai_training.patch_block; Chrono: retail 0098 + its block), with the texts make_upstream_cpus.py /
make_upstream_fan_cpus.py wrote for the PRs. Plus packs/cpus/tristen_ai_index.json:
  - per AI: file, recipe, character, base AI, the sha256 of the compiled file it was checked against (own_cpu_ai's
    fight_ai_6NNN.bla = what the add-on ships), and its state against the AUTHOR's copy of the same file name:
    "same" (code equal, comments aside) / "ours differs" (= PR candidate; the author's copy stays the one HIS CPU runs) /
    "ours only".
Check (no game): his cpus.script_bytes builds every text with our number (logging on and off); string.dump stripped must equal
the compiled file. Any mismatch = exit 1, nothing written to the index (the text and the game file have drifted).
addon_fighters.export_cpu refuses to ship an own AI whose file is not the one this index checked, and mirrors the folder
into the add-on (data/addon/cpu/tristen_ai) so testers and PRs see the same text.

python -E -X utf8 make_tristen_ai.py [--author <package or repo folder with packs/cpus or data/packs/cpus>]
Run it after own_ai.py build (or any plan.json / make_ai_table.py change), before an add-on build.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS / "re"), str(TOOLS / "re" / "pylibs")]
import own_ai  # noqa: E402
import make_upstream_cpus as muc  # noqa: E402
import make_upstream_fan_cpus as mufc  # noqa: E402

OUT = WORK / "packs" / "cpus" / "tristen_ai"
INDEX = WORK / "packs" / "cpus" / "tristen_ai_index.json"
AUTHOR_REPO = WORK / "authors_repo" / "VGDD2-Fan-Mod"                       # his cpus.py (script_bytes)
DEFAULT_AUTHOR = Path(r"I:\Dear Days 2 Author Package\Tester Pack\Install - DZ-BT12.2.3 + Tester Pack 1.8.17")
# recipe -> (file stem, who): the author's names where he ships the file (chrono / ren / kai_691 / misaki_* / reverse_kai_290)
NAMES = {247: ("chrono", "Chrono Shindou"), 170: ("ren", "Ren Suzugamori"), 691: ("kai_691", "Toshiki Kai"),
         173: ("misaki_173", "Misaki Tokura"), 292: ("misaki_292", "Misaki Tokura"), 296: ("misaki_296", "Misaki Tokura"),
         290: ("reverse_kai_290", "Reverse Kai"), 291: ("reverse_kai_291", "Reverse Kai"),
         248: ("matt_248", "Matt"), 249: ("harvey_249", "Harvey"), 293: ("harvey_293", "Harvey"),
         294: ("tristen_294", "Tristen"), 295: ("hao_295", "Hao"),
         720: ("leon_720", "Leon Soryu"), 721: ("leon_721", "Leon Soryu"), 722: ("leon_722", "Leon Soryu"),
         297: ("tristen_297", "Tristen"),
         **{r: (f"{w.lower()}_{r}", w) for w, rs in (("Tristen", range(723, 726)), ("Matt", range(726, 730)),
                                                    ("Hao", range(730, 734))) for r in rs},   # 1.8.41 deck trainer
         # 2026-12-13 vintage NPCs: the user's real decks as extra CPU FIGHT decks (story NPCs 742-755) + new CPU decks
         **{r: (f"{w.lower()}_{r}", w) for r, w in ((742, "Yuki"), (743, "Rasen"), (744, "Gosetsu"), (745, "Kanji"),
            (746, "Tatsuki"), (747, "Masaru"), (748, "Mika"), (749, "Doshi"), (750, "Kana"), (751, "Yui"), (752, "Haru"),
            (753, "Otowa"), (754, "Gaku"), (755, "Roh"))},
         734: ("kenji_734", "Kenji Mitsusada"), 735: ("kamui_735", "Kamui Katsuragi"), 736: ("katsumi_736", "Katsumi Morikawa"),
         737: ("rekka_737", "Rekka Tatsunagi"), 738: ("ibuki_738", "Kouji Ibuki"), 739: ("aichi_739", "Aichi Sendou"),
         740: ("aichi_740", "Aichi Sendou"), 741: ("misaki_741", "Misaki Tokura")}
VAR = "fan_var.lua"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def texts():
    """{file name: text}, {recipe: (logic file, var file or None for the game's own var)}"""
    import ai_training
    plan = ai_training.plan()
    pr = muc.sources()                                   # chrono_logic.lua / ren_logic.lua / ren_var.lua as in the 11-12 PR
    out = {"ren_var.lua": pr["ren_var.lua"]}
    var = muc.SHARED_VAR.read_bytes()
    out[VAR] = ("-- Card table for the generic AI 0099 with rows for the cards of Tristen's CPU decks: the game's fight_ai_var_0099\n"
                "-- rows + one row per added card, as compiled Lua 5.3 (his make_ai_table.py, Misaki / Kai / Reverse Kai decks too).\n"
                'assert(load("' + "".join(f"\\{b:03d}" for b in var) + '", "=fight_ai_var_{{AI_NUMBER}}", "b"))()\n')
    files = {}
    missing = sorted(set(own_ai.DECKS) - set(NAMES))
    if missing:
        raise SystemExit(f"own_ai.DECKS has recipes without a tristen_ai name here: {missing} (add them to NAMES)")
    for recipe, (_reg, base) in sorted(own_ai.DECKS.items()):
        stem, who = NAMES[recipe]
        name = f"{stem}_logic.lua"
        if recipe == 247:
            out[name] = pr["chrono_logic.lua"]
            files[recipe] = (name, None)                 # Chrono: the game's own var 0098
        elif recipe == 170:
            out[name] = pr["ren_logic.lua"]
            files[recipe] = (name, "ren_var.lua")
        else:
            assert base == 99, (recipe, base)
            out[name] = mufc.logic_text(who, recipe, plan)
            files[recipe] = (name, VAR)
    return out, files


def built_by_author_tool(files):
    """His cpus.script_bytes over OUR folder: {"6NNN:true"/"6NNN:false": logic bytes, "6NNN:var": var bytes}."""
    asks = []
    for recipe, (logic, var) in files.items():
        n = own_ai.number(recipe)
        base = own_ai.DECKS[recipe][1]
        asks.append({"number": n, "logic": f"tristen_ai/{logic}",
                     "var": f"tristen_ai/{var}" if var else {"copy": base}, "params": {"LOGGING": "false"}})
    code = (
        "import json, sys\n"
        f"sys.path.insert(0, {str(AUTHOR_REPO)!r})\n"
        "import cpus\nfrom lpkg import Archive\n"
        f"arc = Archive({str(GAME / 'app')!r})\n"
        f"spec = {{'_file': 'tristen_ai', '_dir': {str(OUT.parent)!r}}}\n"
        f"asks = json.loads({json.dumps(json.dumps(asks))})\n"
        "out = {}\n"
        "for a in asks:\n"
        "    out[str(a['number']) + ':var'] = cpus.script_bytes(arc, spec, a, 'var', arc).decode('latin-1')\n"
        "    for m in ('true', 'false'):\n"
        "        out[str(a['number']) + ':' + m] = cpus.script_bytes(arc, spec, dict(a, params={'LOGGING': m}), 'logic', arc).decode('latin-1')\n"
        "print(json.dumps(out))\n")
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", "-c", code], capture_output=True, text=True, cwd=AUTHOR_REPO)
    if r.returncode:
        raise SystemExit("his cpus.script_bytes refused our tristen_ai files:\n" + r.stderr[-3000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def code_only(text):
    """Comment lines and blank lines out (the author's copies differ from ours in comments only, 2.2.3 review)."""
    return "\n".join(ln.rstrip() for ln in text.splitlines() if ln.strip() and not ln.lstrip().startswith("--"))


def main():
    author = Path(sys.argv[sys.argv.index("--author") + 1]) if "--author" in sys.argv else DEFAULT_AUTHOR
    their_dir = next((p for p in (author / "data" / "packs" / "cpus" / "tristen_ai", author / "packs" / "cpus" / "tristen_ai") if p.is_dir()), None)
    out, files = texts()
    for name, text in out.items():
        write(OUT / name, text)
    stale = [p.name for p in OUT.glob("*.lua") if p.name not in out]
    for name in stale:
        (OUT / name).unlink()
    built = built_by_author_tool(files)
    import lupa.lua53 as lua53

    def stripped(chunk, mode):
        rt = lua53.LuaRuntime(encoding=None)
        rt.globals()[b"src"] = chunk
        return rt.execute(b"return string.dump(assert(load(src, '=x', '" + mode + b"')), true)")

    def body(text):          # without the header comment: a stripped dump still holds each function's line numbers
        lines = text.encode("latin-1").split(b"\n")
        return b"\n".join(lines[next(k for k, line in enumerate(lines) if not line.startswith(b"--")):])

    index, bad = {"about": __doc__.split("\n\n")[0], "author_copy": str(their_dir) if their_dir else None, "ai": {}}, []
    for recipe, (logic, var) in sorted(files.items()):
        n = own_ai.number(recipe)
        src_dir = own_ai.OUT     # 2026-12-02: the own_cpu_ai source itself (quick_install copied it into the loader cache, now gone)
        game_file = src_dir / f"fight_ai_{n:04d}.bla"
        game_var = src_dir / f"fight_ai_var_{n:04d}.bla"
        if not game_file.exists():
            bad.append(f"AI {n}: {game_file} missing (own_ai.py build first)")
            continue
        mine = stripped(game_file.read_bytes(), b"b")
        modes = [m for m in ("true", "false") if stripped(body(built[f"{n}:{m}"]), b"t") == mine]
        var_bytes = built[f"{n}:var"].encode("latin-1")
        if var is None:                                  # the game's own var file, copied by his installer
            var_ok = game_var.read_bytes() == var_bytes
        else:                                            # fan_var.lua / ren_var.lua wrap our fight_ai_var_0099 bytes
            var_ok = stripped(var_bytes, b"t") is not None and game_var.read_bytes() == muc.SHARED_VAR.read_bytes()
        state = "ours only"
        if their_dir and (their_dir / logic).exists():
            state = "same" if code_only((their_dir / logic).read_text(encoding="utf-8")) == code_only(out[logic]) else \
                "ours differs (PR candidate; his CPU runs his copy)"
        stem, who = NAMES[recipe]
        index["ai"][str(n)] = {"recipe": recipe, "who": who, "regulation": own_ai.DECKS[recipe][0], "base": own_ai.DECKS[recipe][1],
                               "logic": f"tristen_ai/{logic}", "var": f"tristen_ai/{var}" if var else f"game var {own_ai.DECKS[recipe][1]:04d}",
                               "logging": modes, "game_file_sha256": hashlib.sha256(game_file.read_bytes()).hexdigest(),
                               "game_var_sha256": hashlib.sha256(game_var.read_bytes()).hexdigest(), "author": state}
        print(f"AI {n} {who:15s} recipe {recipe}: {logic:24s} = compiled file (logging {modes or 'NO MATCH'}), "
              f"card table {'ok' if var_ok else 'DIFFERS'}; author's copy: {state}")
        if not modes:
            bad.append(f"AI {n}: the text does not compile to {game_file.name}")
        if not var_ok:
            bad.append(f"AI {n}: card table differs from {game_var.name}")
    if their_dir:
        theirs_only = sorted(p.name for p in their_dir.glob("*.lua") if p.name not in out)
        index["author_only_files"] = theirs_only
        index["card_tables"] = {}
        for name in ("ren_var.lua", VAR):
            if (their_dir / name).exists():
                same = code_only((their_dir / name).read_text(encoding="utf-8")) == code_only(out[name])
                index["card_tables"][name] = "same" if same else "ours differs (PR candidate: our table has rows his lacks)"
                print(f"card table {name}: author's copy {index['card_tables'][name]}")
        if theirs_only:
            print("in the author's tristen_ai only:", ", ".join(theirs_only))
    if bad:
        print("DRIFT / PROBLEMS:\n  " + "\n  ".join(bad))
        sys.exit(1)
    write(INDEX, json.dumps(index, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(out)} files in {OUT}, index {INDEX}" + (f"; removed stale {stale}" if stale else ""))


if __name__ == "__main__":
    main()
