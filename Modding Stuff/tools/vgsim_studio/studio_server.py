"""vgsim Studio backend: a small local web server (127.0.0.1 only) that the Studio window (vgsim_studio.pyw) shows.

    python -E -X utf8 studio_server.py [--port 8791]     the server alone (open http://127.0.0.1:8791 in a browser)

API: POST /api/<method> with a JSON object, answers JSON. Files: GET /files?path=<absolute path> for the report and run
folders only. Every job (a matchup, a card check, any vgsim command) gets its own folder in Modding Stuff/vgsim_reports/
with meta.json, report.md (what a person or Claude reads) and result.json (the data the window draws). INBOX.md there lists
them newest first; "Send to Claude" marks one and adds it to FOR_CLAUDE.md, which Claude reads (see README.md).
"""
from __future__ import annotations

import collections
import html
import json
import mimetypes
import os
import re
import struct
import subprocess
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
WORK = TOOLS.parent                                   # Modding Stuff
GAME = WORK.parent                                    # I:\Dear Days 2 Modded
REPORTS = WORK / "vgsim_reports"
UI = HERE / "ui"
sys.path.insert(0, str(TOOLS))


def newest_engine():
    """N of the newest engine source (10.6.N), the one vgsim should play (built engines can be ahead of the installed DLL)."""
    try:
        src = (GAME / "Modding Stuff" / "engine" / "src" / "vgdd2_engine.c").read_text(encoding="utf-8", errors="replace")
        return re.search(r'#define ENGINE_VERSION "10\.6\.(\d+)"', src).group(1)
    except (OSError, AttributeError):
        return ""


# 2026-11-20: Studio plays the G test sets (output/test_mods, never installed) with the DD2_G_TEST engine pieces on the
# newest engine, as run_set / the checker do. Set before vgsim is imported; every job subprocess inherits it.
# An env value set outside Studio wins (VGSIM_EXTRA_MODS="" = installed mods only).
# Order = English release order, as the set checkers stack them (a later mod's row wins); a test mod not listed goes last.
G_RELEASE_ORDER = ("td01_td03 bt01 eb01 td04 bt02 td05 ld01 fc01 bt03 cb01 bt04 cmb01 cb02 td06 td07 bt05 fc02 tcb01 bt06 td08 "
                   "sd01 sd02 ld02 fc03 bt07 cb03 tcb02 bt08 cb04 td09 bt09 td10").split()


def g_overlay_mods():
    built = {p.name for p in (WORK / "output" / "test_mods").glob("vintage_*") if (p / "compiled" / "ability_rows.bin").exists()}
    if not built:
        return []
    order = [m for m in ("vintage_g_" + s for s in G_RELEASE_ORDER) if m in built or (GAME / "Modding Stuff" / "source" / "mods" / m).exists()]
    return order + sorted(built - set(order))


os.environ.setdefault("VGSIM_EXTRA_MODS", ",".join(g_overlay_mods()))
os.environ.setdefault("VGSIM_G_TEST", "1")
if newest_engine():
    os.environ.setdefault("VGSIM_ENGINE", newest_engine())

from vgsim import carddb as cdb  # noqa: E402

ALLOWED = [REPORTS, TOOLS / "vgsim" / "runs", WORK / "output", WORK / "notes"]
NO_WINDOW = 0x08000000
KIND_NAMES = {1: "CONT", 2: "AUTO", 3: "ACT", 4: "order", 0: "hidden"}


def python_exe():
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe" and (exe.parent / "python.exe").exists():
        return str(exe.parent / "python.exe")
    return str(exe)


def stamp():
    return time.strftime("%Y%m%d_%H%M%S")


def under(path, roots):
    try:
        p = Path(path).resolve()
    except OSError:
        return False
    return any(p == r.resolve() or r.resolve() in p.parents for r in roots)


# ---------------------------------------------------------------------- markdown (what vgsim and the worker write)
def md_inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\w)", r"<i>\1</i>", s)

    def link(m):
        text, url = m.group(1), m.group(2)
        if not re.match(r"[a-z]+:", url):
            return f'<a href="#" data-file="{html.escape(url, quote=True)}">{text}</a>'
        return f'<a href="{html.escape(url, quote=True)}" target="_blank">{text}</a>'
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)


def md_to_html(text):
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            out.append("<pre>" + html.escape("\n".join(buf)) + "</pre>")
            i += 1
            continue
        m = re.match(r"(#{1,4})\s+(.*)", ln)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{md_inline(m.group(2))}</h{n}>")
            i += 1
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            body = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c or "--") for c in r)]
            if body:
                h = "".join(f"<th>{md_inline(c)}</th>" for c in body[0])
                b = "".join("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in r) + "</tr>" for r in body[1:])
                out.append(f'<div class="tablewrap"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>')
            continue
        if re.match(r"\s*([-*]|\d+\.)\s+", ln):
            ordered = bool(re.match(r"\s*\d+\.", ln))
            items = []
            while i < len(lines) and re.match(r"\s*([-*]|\d+\.)\s+", lines[i]):
                item = re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and not re.match(r"\s*([-*]|\d+\.)\s+", lines[i]):
                    item += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{md_inline(item)}</li>")
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        if not ln.strip():
            i += 1
            continue
        para = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,4}\s|\||```|\s*([-*]|\d+\.)\s)", lines[i]):
            para.append(lines[i])
            i += 1
        out.append("<p>" + md_inline(" ".join(para)) + "</p>")
    return "\n".join(out)


# ---------------------------------------------------------------------- the card data (loaded once, in the background)
class Data:
    def __init__(self):
        self.db = None
        self.lock = threading.Lock()
        self.error = None
        self._decks = None
        self._art = None
        self._texts = {}
        self._mods = None

    def load(self, rebuild=False):
        with self.lock:
            try:
                self.db = cdb.load_db(rebuild=rebuild) if rebuild else cdb.load_db()
                self._decks = None
                self.error = None
            except Exception as ex:                    # noqa: BLE001 - shown in the window
                self.error = f"{type(ex).__name__}: {ex}"
        return self.db

    def need(self):
        return self.db or self.load()

    def texts(self, card):
        if card.id not in self._texts:
            from vgsim import codebook as cb
            try:
                self._texts[card.id] = cb.ability_texts(card)
            except Exception:                          # noqa: BLE001
                self._texts[card.id] = {}
        return self._texts[card.id]

    def mods(self):
        if self._mods is None:
            try:
                from vgsim.bugreport import mod_of_cards
                self._mods = mod_of_cards()
            except Exception:                          # noqa: BLE001
                self._mods = {}
        return self._mods

    def art(self, cid):
        if self._art is None:
            from vgsim.art import Art
            self._art = Art(self.need())
        try:
            return self._art.data_uri(int(cid))
        except Exception:                              # noqa: BLE001
            return ""

    def face_of(self, deck):
        cards = self.need()["cards"]
        counts = collections.Counter(deck.main)
        best = None
        for cid, n in counts.most_common():
            c = cards.get(cid)
            if c and c.type == cdb.T_UNIT and c.grade >= 3 and (best is None or c.grade > cards[best].grade):
                best = cid
        return best or deck.starter

    def decks(self):
        if self._decks is not None:
            return self._decks
        from vgsim import decklists
        db = self.need()
        cards = db["cards"]
        out = {"mine": [], "cpu": [], "lists": []}

        def entry(src, key, deck, extra):
            st = cards.get(deck.starter)
            return {"source": src, "key": key, "name": deck.name, "reg": deck.reg,
                    "regName": cdb.REG_NAME.get(deck.reg, str(deck.reg)), "size": len(deck.main) + (1 if deck.reg == cdb.VINTAGE else 0),
                    "starter": st.name if st else "?", "face": self.face_of(deck), "problems": deck.problems, **extra}
        for reg in (cdb.VINTAGE,):            # standard library decks need a ride deck vgsim does not build yet
            try:
                for did, deck in decklists.library_decks(db, reg=reg):
                    out["mine"].append(entry("mine", did, deck, {"ref": {"source": "mine", "id": did, "reg": reg}}))
            except Exception as ex:                    # noqa: BLE001
                out.setdefault("errors", []).append(f"deck library: {ex}")
        for reg in sorted(db["recipes"]):
            for rid in sorted(db["recipes"][reg]):
                deck = cdb.load_deck(rid, reg, db)
                out["cpu"].append(entry("cpu", f"recipe_{cdb.REG_NAME[reg]}_{rid}", deck,
                                        {"ref": {"source": "cpu", "id": rid, "reg": reg}, "recipe": rid, "ai": deck.ai_file}))
        for path, reg in decklists.all_lists(include_games=True):
            try:
                deck = decklists.load(path, db, reg)
            except Exception:                          # noqa: BLE001
                continue
            rel = path.relative_to(decklists.DECKS).as_posix()
            out["lists"].append(entry("list", "list_" + rel, deck,
                                      {"ref": {"source": "list", "path": str(path), "reg": deck.reg}, "path": rel}))
        # G test decks: the printed trial / legend decks (sets/<set>/decks, as vgsim_fights plays them) and the decks the
        # set hunts generate so every G card is in a deck (hunt.generate, same ids as output/vgsim/<set>_vgsim/hunt)
        out["gtest"] = []
        for path in sorted((cdb.WORK / "sets").glob("g_*/decks/*.txt")):
            try:
                deck = decklists.load(path, db, None)
            except Exception:                          # noqa: BLE001
                continue
            rel = path.relative_to(cdb.WORK / "sets").as_posix()
            out["gtest"].append(entry("list", "set_" + rel, deck,
                                      {"ref": {"source": "list", "path": str(path), "reg": deck.reg}, "path": rel}))
        try:
            from vgsim import hunt
            for did, deck, _cover in hunt.generate(db)[0]:
                if did.startswith("gen_vintage_g_"):
                    out["gtest"].append(entry("gen", did, deck, {"ref": {"source": "gen", "id": did, "reg": deck.reg}}))
        except Exception as ex:                        # noqa: BLE001
            out.setdefault("errors", []).append(f"generated G decks: {ex}")
        self._decks = out
        return out


DATA = Data()


# ---------------------------------------------------------------------- jobs and reports
COMMANDS = [
    {"cmd": "build-db", "title": "Rebuild the card database", "args": [],
     "help": "Re-reads every card, ability row and CPU deck from the game and the mods that are on. Run it after a mod "
             "is rebuilt or installed, so vgsim plays the cards the game now has."},
    {"cmd": "decks", "title": "List CPU decks", "args": [{"name": "reg", "type": "choice", "choices": ["vintage", "standard"], "default": "vintage"}],
     "help": "Every CPU deck recipe of a regulation, with its first vanguard and any problem."},
    {"cmd": "fight", "title": "Fight two CPU decks", "args": [
        {"name": "reg", "type": "choice", "choices": ["vintage", "standard"], "default": "vintage"},
        {"name": "a", "type": "int", "label": "deck A recipe", "default": 290},
        {"name": "b", "type": "int", "label": "deck B recipe", "default": 291},
        {"flag": "-n", "name": "games", "type": "int", "default": 100},
        {"flag": "--p1", "name": "p1", "type": "text", "default": "greedy", "help": "greedy, random, lua or lua:NNNN"},
        {"flag": "--p2", "name": "p2", "type": "text", "default": "greedy"},
        {"flag": "--seed", "name": "seed", "type": "int", "default": 1},
        {"flag": "--view", "name": "view", "type": "int", "default": 3, "help": "viewer pages for the first N fights"},
        {"flag": "--check", "name": "check", "type": "bool", "default": False}],
     "help": "The original command: N fights between two CPU recipes. The Matchups page does the same for ANY two decks."},
    {"cmd": "scenario", "title": "Scenario test", "args": [
        {"flag": "--only", "name": "only", "type": "text", "default": "", "help": "regex on card codes, e.g. ^BT15/"},
        {"flag": "--all", "name": "all", "type": "bool", "default": False, "help": "every vintage mod card, not only your decks'"}],
     "help": "Every ability forced on a board that meets its conditions, and what happened compared with the printed text."},
    {"cmd": "hunt", "title": "Card hunt (classic)", "args": [
        {"flag": "-n", "name": "games", "type": "int", "default": 200},
        {"flag": "-j", "name": "jobs", "type": "int", "default": 8},
        {"flag": "--mine", "name": "mine", "type": "bool", "default": True},
        {"flag": "--only", "name": "only", "type": "text", "default": "", "help": "regex on deck ids"},
        {"flag": "--reg", "name": "reg", "type": "choice", "choices": ["", "vintage", "standard"], "default": "vintage"}],
     "help": "Thousands of checked fights, watching every ability. Writes to vgsim's own runs folder and reuses results "
             "already there; the Card Check page runs a fresh hunt into the report instead."},
    {"cmd": "bugreport", "title": "Write the card bug report", "args": [
        {"flag": "--mine", "name": "mine", "type": "bool", "default": True},
        {"flag": "--no-views", "name": "no_views", "type": "bool", "default": False}],
     "help": "notes/card_bug_report_<date>.md from the last hunt, eager and forced passes."},
    {"cmd": "audit", "title": "Mirror audit", "args": [],
     "help": "Every code the vintage mod rows use and where vgsim's meaning of it comes from (the game's code, one of "
             "our engine hooks, or unverified)."},
    {"cmd": "textcheck", "title": "Text check", "args": [],
     "help": "Every mod ability row compared with its printed text (costs, amounts, 1/Turn ...)."},
    {"cmd": "force", "title": "Forced pass", "args": [{"flag": "--only", "name": "only", "type": "text", "default": ""}],
     "help": "Resolves every mod ability once on a set-up board."},
    {"cmd": "eager", "title": "Eager pass", "args": [{"flag": "-n", "name": "games", "type": "int", "default": 50}],
     "help": "Replays the abilities the simple AI never used, with an AI that always uses them."},
    {"cmd": "huntview", "title": "Watch an ability fire", "args": [
        {"flag": "--ability", "name": "ability", "type": "text", "default": "", "help": "card id#ability, e.g. 17607#0"},
        {"flag": "--cancelled", "name": "cancelled", "type": "bool", "default": False}],
     "help": "Plays hunt fights of a deck holding the ability until it resolves, then writes that fight's viewer page."},
    {"cmd": "codes", "title": "Where a code is used", "args": [
        {"name": "dim", "type": "text", "default": "zone low", "help": "event, condition, cost, action, 'zone high', 'zone low', filter ..."},
        {"name": "code", "type": "text", "default": "0x93"},
        {"flag": "--width", "name": "width", "type": "int", "default": 220}],
     "help": "Every card row that uses an ability code, with its printed text."},
    {"cmd": "coverage", "title": "Code coverage", "args": [{"flag": "--all", "name": "all", "type": "bool", "default": True}],
     "help": "Which ability codes vgsim implements, by use."},
    {"cmd": "describe", "title": "Rows in plain words", "args": [
        {"flag": "--mod", "name": "mod", "type": "text", "default": "", "help": "a mod folder, e.g. vintage_bt17"},
        {"flag": "--card", "name": "card", "type": "text", "default": "", "help": "a card number, e.g. BT17/017"}],
     "help": "What each ability row does, written out from the codes, next to the printed text. The quickest way to "
             "see that a card's data says less (or more) than its text."},
    {"cmd": "visual", "title": "Faces and text markup", "args": [
        {"flag": "--mod", "name": "mod", "type": "list", "default": "", "help": "mod folders, space separated"}],
     "help": "Checks every mod card's face picture and the icon markup in its text."},
    {"cmd": "shapes", "title": "Row shape lint", "args": [
        {"flag": "--set", "name": "set", "type": "list", "default": "", "help": "card number prefixes, e.g. BT16 TD16"},
        {"flag": "-v", "name": "verbose", "type": "bool", "default": False}],
     "help": "Flags rows whose shape (select, target, cost pattern) no card of the retail game uses."},
    {"cmd": "oracle", "title": "Exe checks", "args": [
        {"name": "what", "type": "choice", "choices": ["selects", "triggers", "trigfilters", "conditions"], "default": "selects"},
        {"flag": "--mod", "name": "mod", "type": "text", "default": "", "help": "one mod folder (default: every mod)"}],
     "help": "Runs the game's own code (from the exe file, the game is not started) over every mod row and lists the "
             "rows that say more than the game reads."},
    {"cmd": "inventory", "title": "Code inventory", "args": [],
     "help": "Every code any loaded ability row uses, and whether vgsim mirrors it."},
    {"cmd": "train", "title": "AI training run", "args": [
        {"flag": "--pairs", "name": "pairs", "type": "choice", "choices": ["mirror", "cross"], "default": "mirror"},
        {"flag": "--decks", "name": "decks", "type": "text", "default": "cpu", "help": "cpu, mine, or recipe ids / mine_<id>, comma separated"},
        {"flag": "--p1", "name": "p1", "type": "text", "default": "", "help": "greedy, random, lua, look ..."},
        {"flag": "--p2", "name": "p2", "type": "text", "default": ""},
        {"flag": "-n", "name": "games", "type": "int", "default": 20},
        {"flag": "-j", "name": "jobs", "type": "int", "default": 8}],
     "help": "Plays two AIs against each other over many decks and reports who wins where."},
    {"cmd": "learn", "module": "vgsim.learn", "title": "AI learning (plays, notes mistakes, keeps what wins)", "args": [
        {"flag": "--deck", "name": "deck", "type": "text", "default": "296", "help": "CPU recipe, or s<id> for standard"},
        {"flag": "--games", "name": "games", "type": "int", "default": 20, "help": "games to play and review"},
        {"flag": "--batch", "name": "batch", "type": "int", "default": 10, "help": "games per round"},
        {"flag": "-n", "name": "n", "type": "int", "default": 200, "help": "paired fights per test"},
        {"flag": "--min-seen", "name": "min_seen", "type": "int", "default": 2},
        {"flag": "--per-round", "name": "per_round", "type": "int", "default": 4},
        {"flag": "--report", "name": "report", "type": "bool", "default": False, "help": "only rewrite the notebook"}],
     "help": "The CPU AI plays game after game; after each one the coach lists what it did wrong into the deck's notebook "
             "(runs/learn/<deck>/notebook.md). A mistake seen in enough games becomes a change, tested on paired fights; "
             "winners go into ai_patches/plan.json. Never installs into the game."},
    {"cmd": "never", "module": "vgsim.never", "title": "Abilities never completed", "args": [
        {"flag": "--date", "name": "date", "type": "text", "default": "", "help": "e.g. 20261110 (default: today)"}],
     "help": "Every mod ability row no hunt fight ever completed (notes/never_completed_<date>.md)."},
    {"cmd": "check_own_ai", "module": "vgsim.check_own_ai", "title": "Check the own CPU AI files", "args": [
        {"name": "n", "type": "int", "default": 20, "label": "fights per deck"}],
     "help": "Each own AI file (6000 + recipe) plays fight for fight like the shared one it came from."},
    {"cmd": "gamelog", "title": "Read a game log", "args": [
        {"name": "log", "type": "text", "default": "", "help": "path of an engine log (empty: mods/fighters/native/vgdd2_engine.log)"}],
     "help": "After a fight in the real game: every cost one of our abilities paid, and the engine lines that followed it."},
    {"cmd": "tests", "title": "Run vgsim's tests", "args": [], "help": "The rules tests (python -m unittest)."},
]


class Jobs:
    def __init__(self):
        self.jobs = {}
        self.lock = threading.Lock()

    def _new(self, kind, title, spec):
        jid = f"{stamp()}_{kind}"
        while jid in self.jobs or (REPORTS / jid).exists():
            time.sleep(1.01)
            jid = f"{stamp()}_{kind}"
        d = REPORTS / jid
        d.mkdir(parents=True)
        spec = {**spec, "vgsim_mode": {"engine": engine_version(), "extra_mods": os.environ.get("VGSIM_EXTRA_MODS", "")}}
        (d / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        job = {"id": jid, "kind": kind, "title": title, "dir": str(d), "status": "running", "started": time.time(),
               "ended": None, "progress": [0, 0, ""], "lines": collections.deque(maxlen=600), "summary": "",
               "proc": None, "files": []}
        with self.lock:
            self.jobs[jid] = job
        self._meta(job)
        return job

    def _meta(self, job):
        meta = {k: v for k, v in job.items() if k not in ("proc", "lines")}
        old = self.meta_of(job["id"])
        for keep in ("sent", "note", "read"):
            if keep in old:
                meta[keep] = old[keep]
        Path(job["dir"], "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    @staticmethod
    def meta_of(jid):
        p = REPORTS / jid / "meta.json"
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def start(self, kind, title, spec, argv, cwd=TOOLS, console=False):
        job = self._new(kind, title, spec)
        job["console"] = console
        job["argv"] = argv
        try:
            proc = subprocess.Popen(argv, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, bufsize=1,
                                    text=True, encoding="utf-8", errors="replace")
        except OSError as ex:
            job["status"] = "failed"
            job["summary"] = f"could not start: {ex}"
            job["ended"] = time.time()
            self._meta(job)
            return job
        job["proc"] = proc
        threading.Thread(target=self._read, args=(job,), daemon=True).start()
        return job

    def _read(self, job):
        proc = job["proc"]
        for line in proc.stdout:
            line = line.rstrip("\n")
            if line.startswith("PROGRESS "):
                parts = line.split(" ", 3)
                try:
                    job["progress"] = [int(parts[1]), int(parts[2]), parts[3] if len(parts) > 3 else ""]
                except ValueError:
                    pass
                continue
            job["lines"].append(line)
            if line.startswith("DONE "):
                job["summary"] = line[5:]
            m = re.search(r"(?:-> |VIEW )(\S.*\.(?:html|md|json))\s*$", line)
            if m:
                job["files"].append(m.group(1).strip())
        rc = proc.wait()
        job["ended"] = time.time()
        if job["status"] == "cancelled":
            pass
        elif rc == 0:
            job["status"] = "done"
        else:
            job["status"] = "failed"
            if not job["summary"]:
                job["summary"] = next((ln for ln in reversed(job["lines"]) if ln.strip()), f"exit code {rc}")
        d = Path(job["dir"])
        if job.get("console") or not (d / "report.md").exists():
            out = "\n".join(job["lines"])
            argv = job.get("argv", [])
            shown = "vgsim " + " ".join(argv[argv.index("-m") + 2:]) if "-m" in argv and argv[argv.index("-m") + 1] == "vgsim"                 else " ".join(Path(a).name if i < 2 else a for i, a in enumerate(argv[3:]))
            md = [f"# {job['title']}", "", f"- command: `{shown}`",
                  f"- {job['status']}, {job['ended'] - job['started']:.0f} s", ""]
            md += [f"- output file: [{Path(f).name}]({f})" for f in job["files"]]
            md += ["", "```", out[-60000:], "```"]
            (d / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        if not job["summary"]:
            job["summary"] = next((ln for ln in reversed(job["lines"]) if ln.strip() and not ln.startswith("  ")), "")[:200]
        self._meta(job)
        write_inbox()

    def cancel(self, jid):
        job = self.jobs.get(jid)
        if job and job["proc"] and job["status"] == "running":
            job["status"] = "cancelled"
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(job["proc"].pid)], capture_output=True,
                           creationflags=NO_WINDOW)
            return True
        return False

    def view(self, jid):
        job = self.jobs.get(jid)
        if not job:
            meta = self.meta_of(jid)
            return {**meta, "lines": [], "live": False}
        return {k: (list(v)[-200:] if k == "lines" else v) for k, v in job.items() if k != "proc"} | {"live": True}

    def running(self):
        return [self.view(j)["id"] for j, job in self.jobs.items() if job["status"] == "running"]

    def stop_all(self):
        for jid in list(self.jobs):
            self.cancel(jid)


JOBS = Jobs()


def report_list():
    REPORTS.mkdir(parents=True, exist_ok=True)
    out = []
    for d in sorted(REPORTS.iterdir(), reverse=True):
        if not d.is_dir():
            continue
        meta = Jobs.meta_of(d.name)
        if not meta:
            continue
        live = JOBS.jobs.get(d.name)
        if live:
            meta.update({"status": live["status"], "progress": live["progress"], "summary": live["summary"]})
        item = {k: meta.get(k) for k in ("id", "kind", "title", "status", "started", "ended", "summary", "sent",
                                         "note", "progress")}
        reply = d / "claude_reply.md"
        item["answered"] = reply.stat().st_mtime if reply.exists() else None
        out.append(item)
    return out


def write_inbox():
    rows = report_list()[:60]
    lines = ["# vgsim Studio reports", "",
             "Newest first. Every folder holds report.md (read this), result.json (data), spec.json (settings). "
             "Reports the player sent to Claude are listed in FOR_CLAUDE.md too.", "",
             "| When | Kind | Title | Result | Status |", "|---|---|---|---|---|"]
    for r in rows:
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(r["started"] or 0))
        st = r["status"] + (" - ANSWERED" if r.get("answered") else " - SENT TO CLAUDE" if r.get("sent") else "")
        title = (r["title"] or "").replace("|", "/")
        summ = (r["summary"] or "").replace("|", "/")[:140]
        lines.append(f"| {when} | {r['kind']} | [{title}]({r['id']}/report.md) | {summ} | {st} |")
    (REPORTS / "INBOX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------- the API
def engine_version():
    """the engine vgsim plays (VGSIM_ENGINE, else the installed DLL) + whether the G test pieces are on"""
    from vgsim import game_features as gf
    v = gf.installed_engine() or "?"
    return v + (" + G test pieces" if os.environ.get("VGSIM_G_TEST") == "1" else "")


def test_mods_list():
    """the vgsim-only mods Studio loads (output/test_mods, named in VGSIM_EXTRA_MODS)"""
    out = []
    for m in cdb.EXTRA_MODS:
        try:
            j = json.loads((cdb.TEST_MODS / m / "mod.json").read_text(encoding="utf-8"))
            n = len(json.loads((cdb.TEST_MODS / m / "data" / "cards.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
        out.append({"id": m, "name": (j.get("name") or m) + " (vgsim test build)", "version": j.get("version"), "cards": n})
    return out


def mods_list():
    out = []
    for mj in sorted((GAME / "Modding Stuff" / "source" / "mods").glob("*/mod.json")):
        try:
            m = json.loads(mj.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        cc = m.get("content_counts") if isinstance(m, dict) else None   # (some mod.json files hold a list here)
        if isinstance(cc, dict) and cc.get("cards"):
            out.append({"id": m.get("id"), "name": m.get("name"), "version": m.get("version"), "cards": cc.get("cards")})
    return out


class Api:
    def ping(self):
        return {"ok": True}

    def status(self):
        db = DATA.need()
        cache = Path(getattr(cdb, "CACHE", ""))
        reps = report_list()
        return {"engine": engine_version(), "cards": len(db["cards"]) if db else 0,
                "recipes": {cdb.REG_NAME[k]: len(v) for k, v in db["recipes"].items()} if db else {},
                "dbBuilt": cache.stat().st_mtime if cache and cache.exists() else None, "dbError": DATA.error,
                "mods": mods_list() + test_mods_list(), "reports": len(reps), "running": JOBS.running(),
                "latest": reps[:6], "commands": COMMANDS, "reportsDir": str(REPORTS)}

    def decks(self):
        return DATA.decks()

    def deck_cards(self, ref):
        sys.path.insert(0, str(HERE))
        import studio_worker as w
        db = DATA.need()
        deck = w.deck_from_ref(ref, db)
        cards = db["cards"]
        counts = collections.Counter(deck.main)
        if deck.reg == cdb.VINTAGE:
            counts[deck.starter] += 1
        rows = []
        for cid, n in counts.items():
            c = cards.get(cid)
            rows.append({"id": cid, "n": n, "code": c.code if c else "?", "name": c.name if c else str(cid),
                         "grade": c.grade if c else 0, "type": c.type if c else 0,
                         "trigger": c.trigger_kind if c else 0, "starter": cid == deck.starter})
        rows.sort(key=lambda r: (-r["grade"], r["name"]))
        return {"name": deck.name, "cards": rows, "problems": deck.problems}

    def art(self, id):
        return {"id": id, "uri": DATA.art(id)}

    def search_cards(self, q, limit=80):
        db = DATA.need()
        mods = DATA.mods()
        q = (q or "").strip().lower()
        out = []
        if not q:
            return out
        for c in db["cards"].values():
            if q in c.code.lower() or q in c.name.lower():
                out.append({"id": c.id, "code": c.code, "name": c.name, "grade": c.grade,
                            "reg": cdb.REG_NAME.get(c.reg, ""), "mod": mods.get(c.id, "retail"), "abilities": len(c.abilities)})
        out.sort(key=lambda r: (r["code"] != q.upper(), not r["name"].lower().startswith(q), r["code"]))
        return out[:limit]

    def card(self, id):
        db = DATA.need()
        c = db["cards"][int(id)]
        texts = DATA.texts(c)
        mods = DATA.mods()
        scen = latest_result("scenario")
        hunt = latest_result("hunt")
        abil = []
        for a in c.abilities:
            ent = {"index": a.index, "kind": KIND_NAMES.get(a.kind, str(a.kind)), "text": texts.get(a.index, ""),
                   "events": [e & 0xFFFF for e in (a.events or [])], "steps": len(a.steps)}
            key = f"{c.id}#{a.index}"
            if scen:
                ent["scenario"] = next((r for r in scen.get("abilities", []) if r.get("key") == key), None)
            if hunt:
                ent["hunt"] = next((r for r in hunt.get("abilities", []) if r.get("card") == c.id and r.get("ability") == a.index), None)
            abil.append(ent)
        return {"id": c.id, "code": c.code, "name": c.name, "grade": c.grade, "power": c.power, "shield": c.shield,
                "reg": cdb.REG_NAME.get(c.reg, ""), "mod": mods.get(c.id, "retail"), "text": c.text, "abilities": abil,
                "nation": getattr(c, "nation", 0), "clan": getattr(c, "clan", 0)}

    # ---- jobs
    def run_matchup(self, a, b, p1="greedy", p2="greedy", n=100, seed=1, check=False):
        spec = {"a": a["ref"], "b": b["ref"], "p1": p1, "p2": p2, "n": int(n), "seed": int(seed), "check": bool(check),
                "aName": a.get("name"), "bName": b.get("name")}
        title = f"{a.get('name')} vs {b.get('name')}"
        job = JOBS._new("matchup", title, spec)
        return self._worker(job, ["matchup", job["dir"]])

    def watch_fight(self, report, fight):
        d = REPORTS / report
        spec = json.loads((d / "spec.json").read_text(encoding="utf-8"))
        view = d / f"view_{int(fight):04d}.html"
        if view.exists():
            return {"ready": True, "path": str(view)}
        argv = [python_exe(), "-E", "-X", "utf8", str(HERE / "studio_worker.py"), "watch", str(d), str(int(fight))]
        r = subprocess.run(argv, cwd=str(TOOLS), capture_output=True, text=True, encoding="utf-8", errors="replace",
                           creationflags=NO_WINDOW)
        if view.exists():
            return {"ready": True, "path": str(view)}
        return {"ready": False, "error": (r.stdout + r.stderr)[-1500:], "spec": spec}

    def run_hunt(self, decks, n=200, scope="mine", fast=False, jobs=8, title=None):
        spec = {"decks": decks, "n": int(n), "scope": scope, "fast": bool(fast), "jobs": int(jobs)}
        job = JOBS._new("hunt", title or f"Card hunt: {len(decks) or 'all'} deck(s), {n} fights each", spec)
        return self._worker(job, ["hunt", job["dir"]])

    def run_scenario(self, only="", scope="mine", title=None):
        spec = {"only": only, "scope": scope}
        job = JOBS._new("scenario", title or ("Scenario test" + (f": {only}" if only else "")), spec)
        return self._worker(job, ["scenario", job["dir"]])

    def run_negative(self, only="", scope="mine", title=None):
        spec = {"only": only, "scope": scope}
        job = JOBS._new("negative", title or ("Must-not-fire checks" + (f": {only}" if only else "")), spec)
        return self._worker(job, ["negative", job["dir"]])

    def _worker(self, job, args):
        argv = [python_exe(), "-E", "-X", "utf8", str(HERE / "studio_worker.py")] + args
        try:
            proc = subprocess.Popen(argv, cwd=str(TOOLS), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, bufsize=1, text=True,
                                    encoding="utf-8", errors="replace")
        except OSError as ex:
            job.update(status="failed", summary=str(ex), ended=time.time())
            JOBS._meta(job)
            return JOBS.view(job["id"])
        job["proc"], job["argv"] = proc, argv
        threading.Thread(target=JOBS._read, args=(job,), daemon=True).start()
        return JOBS.view(job["id"])

    def run_command(self, cmd, values=None):
        spec = next((c for c in COMMANDS if c["cmd"] == cmd), None)
        if not spec:
            raise ValueError(f"unknown command {cmd}")
        values = values or {}
        if cmd == "tests":
            argv = [python_exe(), "-E", "-X", "utf8", "-m", "unittest", "discover", "-s", "vgsim/tests", "-t", "."]
        else:
            argv = [python_exe(), "-E", "-X", "utf8", "-m"] + ([spec["module"]] if spec.get("module") else ["vgsim", cmd])
            for a in spec["args"]:
                v = values.get(a["name"], a.get("default"))
                if a["type"] == "bool":
                    if v:
                        argv.append(a["flag"])
                    continue
                if v in (None, ""):
                    continue
                vals = str(v).split() if a["type"] == "list" else [str(v)]   # list: several values after one flag
                argv += ([a["flag"]] if a.get("flag") else []) + vals
        job = JOBS.start("command", f"vgsim {cmd}: {spec['title']}", {"cmd": cmd, "values": values}, argv, console=True)
        if cmd == "build-db":
            threading.Thread(target=lambda: (job["proc"] and job["proc"].wait(), DATA.load()), daemon=True).start()
        return JOBS.view(job["id"])

    def job(self, id):
        return JOBS.view(id)

    def learn_notebooks(self):
        """Every deck's learning notebook (vgsim.learn): games, wins, what it kept, the last round."""
        out = []
        for p in sorted((TOOLS / "vgsim" / "runs" / "learn").glob("*/notebook.json")):
            try:
                b = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            last = b["rounds"][-1] if b.get("rounds") else {}
            out.append({"deck": b["deck"], "name": b.get("name", ""), "ai": b.get("ai"), "games": b["games"],
                        "wins": b["wins"], "learned": [" ".join(map(str, c)) for c in b.get("learned", [])],
                        "tested": len(b.get("tested", {})), "mistakes": len(b.get("mistakes", {})),
                        "rounds": [[r["games"], r["wins"]] for r in b.get("rounds", [])],
                        "last": last.get("at", ""), "md": str(p.with_name("notebook.md"))})
        return out

    def cancel(self, id):
        return {"cancelled": JOBS.cancel(id)}

    # ---- reports
    def reports(self):
        return report_list()

    def report(self, id):
        d = REPORTS / id
        meta = Jobs.meta_of(id)
        md = (d / "report.md").read_text(encoding="utf-8") if (d / "report.md").exists() else ""
        res = None
        if (d / "result.json").exists():
            try:
                res = json.loads((d / "result.json").read_text(encoding="utf-8"))
            except ValueError:
                res = None
        files = [str(p) for p in sorted(d.glob("*.html"))]
        reply = d / "claude_reply.md"
        rep = None
        if reply.exists():
            rep = {"html": md_to_html(reply.read_text(encoding="utf-8", errors="replace")), "time": reply.stat().st_mtime}
        return {"meta": meta, "markdown": md, "html": md_to_html(md), "result": res, "files": files, "dir": str(d),
                "reply": rep}

    def send_to_claude(self, id, note=""):
        d = REPORTS / id
        meta = Jobs.meta_of(id)
        meta["sent"] = time.time()
        meta["note"] = note
        (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        fc = REPORTS / "FOR_CLAUDE.md"
        head = "" if fc.exists() else ("# Reports sent to Claude from vgsim Studio\n\nNewest last. Claude: read each "
                                       "report.md and act on the player's note; then write your answer to "
                                       "claude_reply.md in that report's folder (Studio shows it on the report and "
                                       "marks it answered).\n\n")
        entry = (f"## {time.strftime('%Y-%m-%d %H:%M')} - {meta.get('title')}\n\n- report: {d / 'report.md'}\n"
                 f"- answer to: {d / 'claude_reply.md'}\n"
                 f"- data: {d / 'result.json'}\n- result: {meta.get('summary') or ''}\n"
                 + (f"- player's note: {note}\n" if note else "") + "\n")
        with open(fc, "a", encoding="utf-8") as f:
            f.write(head + entry)
        write_inbox()
        clip = (f"Please read my vgsim Studio report: {d / 'report.md'}" + (f"\nMy note: {note}" if note else ""))
        return {"clipboard": clip, "queue": str(fc)}

    def ask_claude(self, title, body, card=None):
        """A question for Claude as its own report (kind "question"), sent at once."""
        job = JOBS._new("question", title, {"card": card})
        d = Path(job["dir"])
        (d / "report.md").write_text(f"# {title}\n\n{body}\n", encoding="utf-8")
        job.update(status="done", ended=time.time(), summary=body.strip().splitlines()[0][:160] if body.strip() else "")
        JOBS._meta(job)
        return self.send_to_claude(job["id"], note=body.strip()[:500])

    def open_folder(self, path):
        p = Path(path)
        if not under(p, ALLOWED + [GAME / "Modding Stuff"]):
            raise ValueError("not a project path")
        subprocess.Popen(["explorer", "/select,", str(p)] if p.is_file() else ["explorer", str(p)])
        return {"ok": True}

    def read_md(self, path):
        p = Path(path)
        if not under(p, ALLOWED) or p.suffix.lower() != ".md" or not p.is_file():
            raise ValueError("not a report markdown file")
        return {"html": md_to_html(p.read_text(encoding="utf-8", errors="replace")), "name": p.name, "path": str(p)}

    def file_url(self, path):
        return {"url": "/files?path=" + path}


def latest_result(kind):
    for r in report_list():
        if r["kind"] == kind and r["status"] == "done":
            p = REPORTS / r["id"] / "result.json"
            if p.exists():
                try:
                    return json.loads(p.read_text(encoding="utf-8"))
                except ValueError:
                    return None
    return None


API = Api()


class Handler(BaseHTTPRequestHandler):
    server_version = "vgsimStudio/1"

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            page = (UI / "index.html").read_text(encoding="utf-8")
            for name in ("app.css", "app.js"):          # a new URL whenever the file changes: no stale cache
                page = page.replace(f"/ui/{name}", f"/ui/{name}?v={int((UI / name).stat().st_mtime)}")
            return self._send(200, page, "text/html; charset=utf-8")
        if u.path.startswith("/ui/"):
            p = (UI / u.path[4:]).resolve()
            if UI.resolve() in p.parents and p.is_file():
                return self._file(p)
        if u.path == "/files":
            path = parse_qs(u.query).get("path", [""])[0]
            if path and under(path, ALLOWED) and Path(path).is_file():
                return self._file(Path(path))
            return self._send(404, "not found", "text/plain")
        return self._send(404, "not found", "text/plain")

    def _file(self, p):
        ctype = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        return self._send(200, Path(p).read_bytes(), ctype)

    def do_POST(self):
        u = urlparse(self.path)
        if not u.path.startswith("/api/"):
            return self._send(404, "{}")
        name = u.path[5:]
        fn = getattr(API, name, None)
        if fn is None or name.startswith("_"):
            return self._send(404, json.dumps({"error": f"no method {name}"}))
        try:
            n = int(self.headers.get("Content-Length") or 0)
            args = json.loads(self.rfile.read(n) or b"{}") if n else {}
            res = fn(**args)
            return self._send(200, json.dumps({"ok": True, "data": res}, ensure_ascii=False, default=str))
        except Exception as ex:                        # noqa: BLE001 - shown in the window
            return self._send(200, json.dumps({"ok": False, "error": f"{type(ex).__name__}: {ex}",
                                               "trace": traceback.format_exc()[-2000:]}))


def serve(port=0):
    REPORTS.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=DATA.load, daemon=True).start()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8791
    s = serve(port)
    print(f"vgsim Studio server on http://127.0.0.1:{s.server_address[1]}", flush=True)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        JOBS.stop_all()
