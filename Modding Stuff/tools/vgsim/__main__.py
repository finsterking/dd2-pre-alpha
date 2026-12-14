"""vgsim command line. Run from Modding Stuff/tools:

  python -E -X utf8 -m vgsim build-db                          re-read the game's cards, abilities and decks
  python -E -X utf8 -m vgsim decks vintage                     list the CPU deck recipes of a regulation
  python -E -X utf8 -m vgsim fight vintage 290 291 -n 1000     N fights (greedy vs greedy by default)
        [--p1 greedy|random|look|look:W/R|lua|lua:NNNN] [--p2 ...] [--seed 1] [--log-games 3] [--out DIR] [--check] [--view N]
        lua = the game's own CPU AI of the deck's recipe (fight_ai_NNNN.bla in real Lua, lua_ai.py)
        look = the look-ahead player (lookahead.py: plays each candidate move out a few times on copies)
  python -E -X utf8 -m vgsim view <run folder> --game N        write view_000N.html for fight N of a run
  python -E -X utf8 -m vgsim train --decks cpu --p1 lua --p2 look -n 20 --coach 5   AI training runs (train.py)
  python -E -X utf8 -m vgsim coverage                          ability-code coverage of the milestone decks
  python -E -X utf8 -m unittest discover -s vgsim/tests -t .   rules tests
"""
from __future__ import annotations

import argparse
import sys
import time

def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv and argv[0] == "g-scan":
        from . import g_set_audit
        return g_set_audit.main(argv[1:])
    from . import carddb as cdb
    ap = argparse.ArgumentParser(prog="vgsim")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build-db")
    gs = sub.add_parser("g-scan", help="scan every built G set for inert abilities and engine gaps")
    gs.add_argument("--out")
    gs.add_argument("--gate", action="store_true")
    d = sub.add_parser("decks")
    d.add_argument("reg", choices=["standard", "vintage"])
    f = sub.add_parser("fight")
    f.add_argument("reg", choices=["standard", "vintage"])
    f.add_argument("a", type=int)
    f.add_argument("b", type=int)
    f.add_argument("-n", "--games", type=int, default=100)
    f.add_argument("--p1", default="greedy")
    f.add_argument("--p2", default="greedy")
    f.add_argument("--seed", type=int, default=1)
    f.add_argument("--log-games", type=int, default=3)
    f.add_argument("--out")
    f.add_argument("--check", action="store_true", help="validate the whole state after every move (slow)")
    f.add_argument("--view", type=int, default=0, help="write view_NNNN.html (fight viewer) for the first N fights")
    v = sub.add_parser("view")
    v.add_argument("folder")
    v.add_argument("--game", type=int, default=1)
    c = sub.add_parser("coverage")
    c.add_argument("--out", help="markdown file (default: print)")
    c.add_argument("--all", action="store_true", help="every CPU recipe instead of the milestone decks")
    k = sub.add_parser("codes", help="where an ability code is used, with the printed text (codebook.py)")
    k.add_argument("dim", nargs="?", help="event condition cost action 'zone high' 'zone low' filter 'select mode' ...")
    k.add_argument("code", nargs="?")
    k.add_argument("--todo", choices=["vintage", "standard", "mods", "all"], help="unknown codes by use count")
    k.add_argument("--limit", type=int, default=0)
    k.add_argument("--reg", help="v / s: only cards of that regulation")
    k.add_argument("--width", type=int, default=300)
    h = sub.add_parser("hunt", help="card-effect bug hunt over every deck (hunt.py)")
    h.add_argument("-n", "--games", type=int, default=1000)
    h.add_argument("-j", "--jobs", type=int, default=8)
    h.add_argument("--reg", choices=["standard", "vintage"])
    h.add_argument("--only", help="regex on deck ids")
    h.add_argument("--seed", type=int, default=7)
    h.add_argument("--plan", action="store_true", help="list the decks and the cards no deck can hold")
    h.add_argument("--no-games", action="store_true", help="leave out decks/from_games")
    h.add_argument("--no-check", action="store_true", help="do not validate the state after every move")
    h.add_argument("--mine", action="store_true",
                   help="only the player's own vintage decks from the DD2 deck library (read only) -> runs/hunt_mine")
    tc = sub.add_parser("textcheck", help="every mod ability row against its printed text (textcheck.py)")
    tc.add_argument("--out")
    br = sub.add_parser("bugreport", help="write notes/card_bug_report_<date>.md (bugreport.py)")
    br.add_argument("--date", default=time.strftime("%Y%m%d"))
    br.add_argument("--no-views", action="store_true")
    br.add_argument("--reg", choices=["vintage", "standard", "all"], default="vintage")
    br.add_argument("--mine", action="store_true", help="only the player's own vintage decks (hunt --mine results)")
    sc = sub.add_parser("scenario", help="every ability forced on a board that meets its conditions, outcome vs text")
    sc.add_argument("--only", help="regex on card codes")
    sc.add_argument("--all", action="store_true", help="every vintage mod card (default: the cards in your own decks)")
    sc.add_argument("--negative", action="store_true",
                    help="the negative checks instead: each condition broken, the effect must NOT happen")
    bd = sub.add_parser("board", help="play a board file (the author's scenario format, tools/scenario) (board.py)")
    bd.add_argument("file")
    bd.add_argument("--games", type=int, default=1)
    bd.add_argument("--seed", type=int, default=1)
    bd.add_argument("--p1", default="greedy")
    bd.add_argument("--p2", default="greedy")
    bd.add_argument("--turns", type=int, default=3, help="stop after this turn number")
    bd.add_argument("--log", type=int, default=80, help="log lines of game 1 to print (0 = none)")
    au = sub.add_parser("audit", help="mirror audit: codes the vintage mod rows use and where vgsim's meaning comes from")
    au.add_argument("--out")
    iv = sub.add_parser("inventory", help="every code any loaded ability row uses and whether vgsim mirrors it (inventory.py)")
    iv.add_argument("--out")
    hv = sub.add_parser("huntview", help="fight viewer of a hunt fight, or the first fight where an ability resolves")
    hv.add_argument("--ability", help="cid#idx: play hunt-seeded fights of a deck holding it until it resolves")
    hv.add_argument("--cancelled", action="store_true", help="... and is cancelled (its condition did not hold)")
    hv.add_argument("--eager", help="the AI always uses this ability (cid#idx)")
    hv.add_argument("--deck", help="a hunt deck id (with --game)")
    hv.add_argument("--game", type=int, default=0)
    hv.add_argument("--seed", type=int, default=7)
    hv.add_argument("--limit", type=int, default=300)
    hv.add_argument("--out", default=str(cdb.RUNS / "views"))
    eg = sub.add_parser("eager", help="replay never-fired abilities with an AI that always uses them")
    eg.add_argument("-n", "--games", type=int, default=50)
    eg.add_argument("-j", "--jobs", type=int, default=8)
    fo = sub.add_parser("force", help="resolve every mod ability once in a set-up board (force.py)")
    fo.add_argument("--only", help="regex on card codes")
    tr = sub.add_parser("train", help="AI training: many fights in parallel, recorder + coach (train.py)")
    tr.add_argument("--pairs", choices=["mirror", "cross"], default="mirror")
    tr.add_argument("--decks", default="cpu", help="cpu / mine / comma list of recipe ids or mine_<id>")
    tr.add_argument("--vs", help="cross: the P2 decks (default: --decks)")
    tr.add_argument("--per", type=int, default=0, help="cross: this many P2 decks per P1 deck (sampled)")
    tr.add_argument("--p1", default="lua")
    tr.add_argument("--p2", default="look")
    tr.add_argument("-n", "--games", type=int, default=20)
    tr.add_argument("-j", "--jobs", type=int, default=8)
    tr.add_argument("--seed", type=int, default=1)
    tr.add_argument("--coach", type=int, default=0, help="coach the first N fights of each pair")
    tr.add_argument("--coach-side", choices=["p1", "p2", "both"], default="p1")
    tr.add_argument("--coach-rollouts", type=int, default=4)
    tr.add_argument("--gap", type=float, default=1.0)
    tr.add_argument("--out")
    shp = sub.add_parser("shapes", help="mod rows whose field shapes no retail row uses (shapes.py)")
    shp.add_argument("--set", nargs="*", help="card number prefixes, e.g. BT16 TD16")
    shp.add_argument("--cards-json", help="a mod's data/cards.json: lint its cards")
    shp.add_argument("-v", "--verbose", action="store_true")
    shp.add_argument("--strict", action="store_true", help="exit 1 on unseen shapes")
    gl = sub.add_parser("gamelog", help="digest of the game's engine log: our paid costs and what followed (gamelog.py)")
    gl.add_argument("log", nargs="?")
    au2 = sub.add_parser("autoplay", help="the game tests itself: plan / read engine autoplay runs (autoplay.py)")
    au2.add_argument("what", choices=["plan", "report", "drive", "run", "diff"])
    au2.add_argument("decks", nargs="*", help="plan: library deck names, id:N or patterns ('BT16 *')")
    au2.add_argument("-n", type=int, default=5)
    au2.add_argument("--mirror", action="store_true")
    au2.add_argument("--auto", action="store_true", help="start by itself on the CPU FIGHT screen")
    au2.add_argument("--quit", action="store_true", help="close the game when done")
    au2.add_argument("--turns", type=int, default=60)
    au2.add_argument("--minutes", type=int, default=10)
    au2.add_argument("--ai", type=int, default=99)
    au2.add_argument("--off", action="store_true", help="plan: remove vgdd2_autoplay.txt")
    au2.add_argument("--headless", action="store_true", help="plan: fights straight from the title screen, window hidden (10.6.114)")
    au2.add_argument("--tsv")
    orc = sub.add_parser("oracle", help="run single exe functions in an emulator: what the game really does (oracle.py)")
    orc.add_argument("what", choices=["zonelows", "trace", "selects", "triggers", "trigfilters", "conditions", "gaugerule"]); orc.add_argument("--mod")
    orc.add_argument("func", nargs="?")
    orc.add_argument("--low", type=lambda v: int(v, 0), nargs="*")
    orc.add_argument("--rcx", default="0"); orc.add_argument("--rdx", default="0")
    orc.add_argument("--r8", default="0"); orc.add_argument("--r9", default="0")
    ds = sub.add_parser("describe", help="row back to text: what each mod row does vs what its text says (describe.py)")
    ds.add_argument("--mod"); ds.add_argument("--card")
    vi = sub.add_parser("visual", help="faces present in each mod package + card-text markup check (visual.py)")
    vi.add_argument("--mod", nargs="*")
    args = ap.parse_args(argv)
    reg = {"standard": cdb.STANDARD, "vintage": cdb.VINTAGE}.get(getattr(args, "reg", None))
    if args.cmd == "build-db":
        db = cdb.load_db(rebuild=True)
        print(f"{len(db['cards'])} cards, " + ", ".join(f"{len(v)} {cdb.REG_NAME[k]} recipes"
                                                         for k, v in db["recipes"].items()) + f" -> {cdb.CACHE}")
    elif args.cmd == "decks":
        db = cdb.load_db()
        for rid in sorted(db["recipes"][reg]):
            dk = cdb.load_deck(rid, reg, db)
            print(f"{rid:4} {dk.name}  starter {db['cards'][dk.starter].name if dk.starter in db['cards'] else '?'}"
                  + (f"  PROBLEMS: {'; '.join(dk.problems)}" if dk.problems else ""))
    elif args.cmd == "fight":
        from .runner import run
        rows, errors, _ = run(reg, args.a, args.b, args.games, args.p1, args.p2, args.seed, args.log_games,
                              args.out, args.check, view=args.view)
        return 1 if errors else 0
    elif args.cmd == "shapes":
        from .shapes import main as shapes_main
        return shapes_main(args)
    elif args.cmd == "visual":
        from .visual import main as visual_main
        return visual_main(args)
    elif args.cmd == "describe":
        from .describe import main as describe_main
        return describe_main(args)
    elif args.cmd == "oracle":
        from .oracle import main as oracle_main
        return oracle_main(args)
    elif args.cmd == "autoplay":
        from .autoplay import main as autoplay_main
        return autoplay_main(args)
    elif args.cmd == "gamelog":
        from .gamelog import main as gamelog_main
        return gamelog_main(args)
    elif args.cmd == "view":
        from .runner import view_game
        print(f"-> {view_game(args.folder, args.game)}")
    elif args.cmd == "textcheck":
        from .textcheck import main as tc_main
        tc_main(args)
    elif args.cmd == "bugreport":
        from .bugreport import main as br_main
        br_main(args)
    elif args.cmd == "scenario":
        from .scenario import main as scenario_main
        scenario_main(args)
    elif args.cmd == "board":
        from .board import main as board_main
        board_main(args)
    elif args.cmd == "audit":
        from .audit import main as audit_main
        audit_main(args)
    elif args.cmd == "inventory":
        from .inventory import write
        out, s = write(args.out)
        for key in ("rows all", "rows std CPU", "rows vin CPU"):
            print(f"{key}: {s[key][0]} / {s[key][1]} rows covered")
        print("->", out)
    elif args.cmd == "huntview":
        from .bugreport import huntview_main
        huntview_main(args)
    elif args.cmd == "eager":
        from .hunt import eager_main
        eager_main(args)
    elif args.cmd == "force":
        from .force import main as force_main
        force_main(args)
    elif args.cmd == "hunt":
        from .hunt import main as hunt_main
        hunt_main(args)
    elif args.cmd == "codes":
        from .codebook import main as codes_main
        codes_main(args)
    elif args.cmd == "train":
        from .train import main as train_main
        train_main(args)
    elif args.cmd == "coverage":
        from .coverage import report
        text = report(which="all" if args.all else "milestone")
        if args.out:
            open(args.out, "w", encoding="utf-8").write(text)
            print(f"-> {args.out}")
        else:
            print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
