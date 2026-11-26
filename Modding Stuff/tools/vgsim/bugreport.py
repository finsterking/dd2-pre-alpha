"""The card bug report: hunt results (runs/hunt/*.json) + the static text check + the sets' coverage notes ->
Modding Stuff/notes/card_bug_report_<date>.md (+ a folder of fight viewers, one per finding that a fight shows).

    python -E -X utf8 -m vgsim bugreport [--date 20261106] [--views]
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

from . import carddb as cdb
from . import codebook as cb
from . import interp as ip
from . import textcheck

HUNT = cdb.RUNS / "hunt"   # = hunt.OUT (VGSIM_POOL=author: his install)
NOTES = cdb.WORK / "notes"
OURS = {"customs", "dzbt09", "dzbt10", "dzbt12", "vintage_bt10", "vintage_bt11", "vintage_bt12", "vintage_bt13",
        "vintage_bt14", "vintage_bt15", "vintage_eb06_eb09", "vintage_eb07_eb08_td12", "vintage_td10_td11"}
AUTHOR = {"dzbt11", "pr"}          # rows that came with the author's (donor) package
NATION = {v: k for k, v in textcheck.NATIONS.items()}
CLAN = {v: k for k, v in textcheck.CLANS.items()}
GAP_REASONS = ("NOT IMPLEMENTED",)
# hunt flags that say a card behaved unlike its text (or the game will drop a part of it): never hidden behind "0"
BEHAVIOUR = re.compile(r"^(INVARIANT|1/Turn printed|once per battle printed|Counter Blast \d+ paid|Soul Blast \d+ paid)"
                       r"|^NOT IMPLEMENTED: delayed row .*(lost in game|not run \(as the game\))")


def behaviour_flags(cc):
    """[(flag, times)] of one ability's hunt counters that the report must show (BEHAVIOUR)."""
    return sorted(((x, n) for x, n in cc.items() if BEHAVIOUR.search(x)), key=lambda x: -x[1])


def load_hunt(folder=HUNT, reg=None):
    """Merge every deck's probe: {key 'cid#idx': Counter}, {key: Counter of reasons}, samples, crashes, deck info.
    reg: only that regulation's decks."""
    c = collections.defaultdict(collections.Counter)
    why = collections.defaultdict(collections.Counter)
    samples = collections.defaultdict(list)
    crashes, decks, played = [], {}, collections.Counter()
    for f in sorted(Path(folder).glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        if reg is not None and r.get("reg") != reg:
            continue
        if "probe" not in r:
            crashes.append({"deck": r.get("deck"), "error": r.get("fatal")})
            continue
        decks[r["deck"]] = {"name": r.get("name"), "reg": r.get("reg"), "n": r.get("n"), "seed": r.get("seed")}
        for k, v in r["probe"]["c"].items():
            c[k].update(v)
        for k, v in r["probe"]["why"].items():
            why[k].update(v)
        for k, v in r["probe"]["samples"].items():
            s = samples[k]
            for x in v:
                if len(s) < 3:
                    s.append([r["deck"]] + list(x))
        for x in r.get("crashes", []):
            crashes.append(dict(x, deck=r["deck"]))
        for cid in r.get("cards", []):
            played[cid] += r.get("n", 0)
    return c, why, samples, crashes, decks, played


def coverage_notes():
    """{(card code, ability index): (status, note)} from Modding Stuff/sets/*/_data/coverage.md."""
    out = {}
    for f in (cdb.WORK / "sets").glob("*/_data/coverage.md"):
        code = None
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"## (\S+) ", line)
            if m:
                code = m.group(1)
                continue
            m = re.match(r"- \[([^\]]+)\] #(\d+) (.*?)(?:  -- (.*))?$", line)
            if m and code:
                out[(code, int(m.group(2)))] = (m.group(1), (m.group(4) or "").strip())
    return out


def mod_of_cards():
    _texts, mods = textcheck.mod_texts()
    return mods


def nation_name(c):
    if c.reg == cdb.VINTAGE:
        return f"{NATION.get(c.nation, c.nation)} / {CLAN.get(c.clan, c.clan)}"
    return NATION.get(c.nation, str(c.nation))


def analyse(db=None):
    """[(category, finding dict)] and the context the report prints."""
    db = db or cdb.load_db()
    cards = db["cards"]
    c, why, samples, crashes, decks, played = load_hunt()
    mods = mod_of_cards()
    cov = coverage_notes()
    findings = []
    texts = {}

    def text_of(card, idx):
        if card.id not in texts:
            texts[card.id] = cb.ability_texts(card)
        return texts[card.id].get(idx, "")

    def base(card, a, kind, what, detail, how_often="", sample=None, cat=None):
        st, note = cov.get((card.code, a.index), ("", ""))
        mod = mods.get(card.id, "retail")
        if cat is None:
            cat = "ours" if mod in OURS else ("author" if mod in AUTHOR else "retail")
        return {"cat": cat, "mod": mod, "card": card.id, "code": card.code, "name": card.name,
                "nation": nation_name(card), "ability": a.index, "kind": kind, "what": what, "detail": detail,
                "often": how_often, "text": text_of(card, a.index), "status": st, "note": note,
                "sample": sample}

    # ---- crashes
    for x in crashes:
        k = x.get("last_ability")
        card = cards.get(int(k.split("#")[0])) if k else None
        a = next((ab for ab in card.abilities if ab.index == int(k.split("#")[1])), None) if card else None
        item = {"cat": "crash", "deck": x.get("deck"), "error": x.get("error"), "where": x.get("where"),
                "game": x.get("game"), "seed": x.get("seed"), "first": x.get("first"), "turn": x.get("turn")}
        if card and a:
            item.update(base(card, a, "crash", "the fight stopped", x.get("error"), "",
                             [x.get("deck"), x.get("game"), x.get("seed"), x.get("first"), x.get("turn")], "crash"))
        findings.append(item)
    # ---- per ability of every mod card that a deck played
    for cid, mod in mods.items():
        card = cards.get(cid)
        if card is None or not played.get(cid):
            continue
        for a in card.abilities:
            k = f"{cid}#{a.index}"
            cc, ww = c.get(k, collections.Counter()), why.get(k, collections.Counter())
            gaps = {x: n for x, n in cc.items() if x.startswith("NOT IMPLEMENTED")}
            if gaps:
                findings.append(base(card, a, "gap", "the simulator does not know a code of this row",
                                     ", ".join(f"{g} x{n}" for g, n in gaps.items()), "", None, "gap"))
            flags = {"1/Turn printed": "once", "Counter Blast": "cb", "Soul Blast": "sb", "cost paid, every": "empty",
                     "resolved 4+": "often", "INVARIANT": "inv"}      # INVARIANT: hunt.quiet_checks / turn-limit draws
            for flag in [x for x in cc if x.startswith(tuple(flags))]:
                key = flags[next(p for p in flags if flag.startswith(p))]
                smp = (samples.get(f"{k}#{key}") or [None])[0]
                findings.append(base(card, a, "behaviour", flag, "", f"{cc[flag]} times in {played[cid]} fights", smp))
            if a.kind == 0:
                continue                                           # hidden rows: judged with the row that gives them
            fired = cc.get("started", 0) + cc.get("cont applied", 0)
            if fired == 0 and not gaps:
                reasons = ww.most_common(4)
                if a.kind == 1:
                    det = (f"its condition never held ({cc.get('cont condition false', 0)} checks)"
                           if cc.get("cont condition false") else "never on a circle where it works")
                elif a.kind == 3:
                    det = ("never offered: " + ", ".join(f"{r} x{n}" for r, n in reasons)) if reasons else \
                        "never in a zone where it can be used"
                else:
                    det = ("its event happened but: " + ", ".join(f"{r} x{n}" for r, n in reasons)) if reasons else \
                        "its event never happened in these fights" + (
                            "" if all((e & 0xFFFF) in ip.EVENTS for e in a.events) else
                            f" (event {[e & 0xFFFF for e in a.events]} is not one vgsim fires: simulator gap)")
                cat = "gap" if "not one vgsim fires" in det else None
                findings.append(base(card, a, "never", "never fired", det, f"in {played[cid]} fights", None, cat))
            elif cc.get("started") and cc.get("cancelled (condition false)") == cc.get("started") and a.kind in (2, 3):
                findings.append(base(card, a, "never", "triggered but never resolved",
                                     f"step-0 condition false every time ({cc['started']}x)", f"in {played[cid]} fights"))
    # ---- static text check
    tfind, tbase = textcheck.run(db)
    for f in tfind:
        card = cards[f["card"]]
        a = next(x for x in card.abilities if x.index == f["ability"])
        reg = cdb.REG_NAME[card.reg]
        rate = tbase.get(card.reg, {}).get(f["rule"], 0)
        item = base(card, a, "text", f"text vs row: {f['rule']}", f["message"],
                    f"retail rows with this warning: {rate:.1%}" + (", inherited from " + str(f["source"]) if f["inherited"] else ""))
        item["inherited"] = f["inherited"]
        item["rate"] = rate
        if f["inherited"]:
            item["cat"] = "retail" if item["cat"] != "author" else "author"
        findings.append(item)
    return findings, {"decks": decks, "played": played, "crashes": crashes}


# ---------------------------------------------------------------------- replays of sample fights
_DECKS = None


def decks_by_id(db):
    global _DECKS
    if _DECKS is None:
        from .decklists import library_decks
        from .hunt import all_decks
        _DECKS = {did: deck for did, deck, _c in all_decks(db, True)}
        _DECKS.update(library_decks(db))
    return _DECKS


def replay(db, deck_id, game_no, seed, first, trace=False):
    """The hunt's fight again (same seeds: same moves), with the log (and the viewer trace)."""
    from .engine import Game
    from .players import GreedyPlayer
    deck = decks_by_id(db)[deck_id]
    g = Game(db, deck, deck, seed=seed, first=first, log=True, trace=trace)
    agents = [GreedyPlayer(seed * 2 + 1), GreedyPlayer(seed * 2 + 2)]
    try:
        while not g.over:
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
    except Exception as ex:                               # noqa: BLE001 - the crash is the finding
        g.log(f"CRASH: {type(ex).__name__}: {ex}")
    return g, deck


def log_around(g, card, idx, n=10):
    """Log lines around the first resolution of card #idx."""
    lines = g.log_lines or []
    tag = f"{card.name} #{idx}"
    for k, line in enumerate(lines):
        if tag in line or f"{card.name}#{idx}" in line:
            return lines[max(0, k - 2):k + n]
    return []


# ---------------------------------------------------------------------- the report
EAGER = cdb.RUNS / "eager.json"
FORCE = cdb.RUNS / "force.json"
KIND = {0: "hidden", 1: "CONT", 2: "AUTO", 3: "ACT"}
MOD_TITLE = {"customs": "Customs (D-IB01, TD08/TD09 reprints)", "dzbt09": "DZ-BT09", "dzbt10": "DZ-BT10",
             "dzbt11": "DZ-BT11 (author's)", "dzbt12": "DZ-BT12", "pr": "PR promos (author's)",
             "vintage_bt10": "BT10 + TD08/TD09", "vintage_bt11": "BT11", "vintage_bt12": "BT12",
             "vintage_bt13": "BT13 + TD13", "vintage_bt14": "BT14", "vintage_bt15": "BT15 + TD14",
             "vintage_eb06_eb09": "EB06 + EB09", "vintage_eb07_eb08_td12": "EB07 + EB08 + TD12",
             "vintage_td10_td11": "TD10 + TD11"}


def _md(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else {}


def write_view(db, deck_id, seed, first, out_dir, slug, eager=None):
    """One fight viewer (same seeds as the hunt / eager pass: the same moves) -> out_dir/<slug>.html."""
    from .art import Art
    from .engine import Game
    from .players import GreedyPlayer
    from .viewer import write_viewer
    deck = decks_by_id(db)[deck_id]
    g = Game(db, deck, deck, seed=seed, first=first, log=True, trace=True)
    if eager:
        from .hunt import _eager_player
        player = _eager_player()
        t = tuple(int(x) for x in eager.split("#"))
        agents = [player(seed * 2 + 1, t), player(seed * 2 + 2, t)]
    else:
        agents = [GreedyPlayer(seed * 2 + 1), GreedyPlayer(seed * 2 + 2)]
    try:
        while not g.over:
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
    except Exception as ex:                               # noqa: BLE001 - the crash is the finding
        g.log(f"CRASH: {type(ex).__name__}: {ex}")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    html = write_viewer(g, deck, deck, out_dir, 1, art=Art(db))
    dest = out_dir / f"{slug}.html"
    if dest.exists():
        dest.unlink()
    html.rename(dest)
    tr = out_dir / "trace_0001.json"
    if tr.exists():
        tr.unlink()
    return dest


def verdicts(db, c, why, played, eager, force, cov):
    """{(cid, idx): (status, detail)} for every ability of every mod card: fired / works when the AI uses it / works
    when forced / never: why."""
    out = {}
    for cid, _mod in mod_of_cards().items():
        card = db["cards"].get(cid)
        if card is None:
            continue
        for a in card.abilities:
            k = f"{cid}#{a.index}"
            cc, ww = c.get(k, {}), why.get(k, {})
            st, _note = cov.get((card.code, a.index), ("", ""))
            n = cc.get("started", 0) + cc.get("cont applied", 0)
            gaps = [x for x in cc if x.startswith("NOT IMPLEMENTED")]
            if not played.get(cid):
                out[(cid, a.index)] = ("not played", "no deck held this card")
                continue
            reasons = ", ".join(f"{r} x{v}" for r, v in sorted(ww.items(), key=lambda x: -x[1])[:3])
            cancelled = cc.get("cancelled (condition false)", 0)
            if n and cc.get("started") and cancelled >= cc["started"]:
                res = ("cancelled", f"triggered {cc['started']}x, its condition never held when it resolved"
                       + (f"; simulator gap: {', '.join(gaps)}" if gaps else ""))
            elif n:
                det = (f"started {cc['started']}x, completed {cc.get('completed', 0)}" if cc.get("started")
                       else f"applied {cc['cont applied']}x")
                if cancelled:
                    det += f", cancelled {cancelled}x (its condition did not hold)"
                res = ("fired", det + (f"; simulator gap: {', '.join(gaps)}" if gaps else ""))
            else:
                e = eager.get(k, {})
                ec = e.get("c", {})
                f = force.get(k, {})
                if ec.get("started"):
                    res = ("eager", f"the greedy AI never used it ({cc.get('offered', 0)} offers, "
                                    f"{cc.get('triggered', 0)} triggers); with an AI that uses it: started "
                                    f"{ec['started']}x, completed {ec.get('completed', 0)} in {e['n']} fights")
                elif f.get("result", "").startswith(("resolved", "applied")):
                    res = ("forced", f"never in the fights ({reasons or ('its condition never held in these decks' if a.kind == 1 else 'its event never happened in these decks')}); "
                                     f"forced on a set-up board: {f['result']}")
                elif gaps:
                    res = ("gap", ", ".join(gaps))
                else:
                    why_txt = reasons or ("its event never happened in these decks" if a.kind == 2 else
                                          "its condition never held" if cc.get("cont condition false") else
                                          "never in a zone where it works")
                    res = ("never", why_txt + (f"; forced: {f.get('result')}" if f else ""))
            if st:
                res = (res[0], res[1] + f" [{st}]")
            out[(cid, a.index)] = res
    return out


def render(date="20261106", views=True, reg=cdb.VINTAGE):
    """notes/card_bug_report_<date>.md (+ <folder>/coverage_<mod>.md and the viewers) from the hunt, the eager pass,
    the forced pass and the hand-checked findings in <folder>/findings.json."""
    from .hunt import generate
    db = cdb.load_db()
    cards = db["cards"]
    folder = NOTES / f"card_bug_report_{date}"
    folder.mkdir(parents=True, exist_ok=True)
    found = _load(folder / "findings.json")
    c, why, _samples, crashes, decks, played = load_hunt(reg=reg)
    eager, force, cov = _load(EAGER), _load(FORCE), coverage_notes()
    mods = {cid: m for cid, m in mod_of_cards().items() if cid in cards and (reg is None or cards[cid].reg == reg)}
    v = {k: x for k, x in verdicts(db, c, why, played, eager, force, cov).items() if k[0] in mods}
    _gen, unc = generate(db)
    unc = {cid: x for cid, x in unc.items() if cid in mods or (cid in cards and cards[cid].reg == reg)}
    for fd in found.get("findings", []):
        vw = fd.get("view")
        if views and vw and not (folder / f"{fd['id']}.html").exists():
            write_view(db, vw["deck"], vw["seed"], vw["first"], folder, fd["id"], vw.get("eager"))
    L = [f"# Card bug report, {date[:4]}-{date[4:6]}-{date[6:]}", ""]
    L += found.get("intro", [])
    # counts per mod
    L += ["", "## Summary", "",
          "| Set (mod) | Cards | Abilities | Fired in the fights | Worked once the AI used it | Worked when forced "
          "| Triggered, condition never held | Never fired | Not played | Card-data findings | Inferred "
          "| Behaviour flags (unread) |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    per = collections.defaultdict(collections.Counter)
    for (cid, idx), (st, _d) in v.items():
        a = next(x for x in cards[cid].abilities if x.index == idx)
        if a.kind == 0:
            continue
        per[mods[cid]][st] += 1
        per[mods[cid]]["abilities"] += 1
    flagged = {}                     # (cid, idx) -> behaviour flags, hidden rows included (they count with their card)
    for k, cc in c.items():
        cid, idx = (int(x) for x in k.split("#"))
        if cid in mods and behaviour_flags(cc):
            flagged[(cid, idx)] = behaviour_flags(cc)
    nflag = collections.Counter(mods[cid] for cid, _i in flagged)
    fcount = collections.Counter((f["mod"], f.get("confidence", "confirmed")) for f in found.get("findings", [])
                                 if f.get("cat") in ("ours", "author"))
    for mod in sorted(per, key=lambda m: (m.startswith("vintage"), m)):
        p = per[mod]
        n_cards = sum(1 for cid, m in mods.items() if m == mod and cid in cards)
        L.append(f"| {MOD_TITLE.get(mod, mod)} | {n_cards} | {p['abilities']} | {p['fired']} | {p['eager']} | "
                 f"{p['forced']} | {p['cancelled']} | {p['never'] + p['gap']} | {p['not played']} | "
                 f"{fcount[(mod, 'confirmed')]} | {fcount[(mod, 'inferred')]} | {nflag[mod]} |")
    L += [""] + found.get("summary_notes", [])
    L += ["", f"## Behaviour flags from the hunt ({len(flagged)} abilities)", "",
          "What happened in the fights unlike the printed text (1/Turn twice, CB/SB above the printed cost, once per "
          "battle twice, more cards moved than printed, INVARIANT state checks) or a delayed part the game drops. "
          "Each is a lead to read, not a verdict; `Card-data findings` above counts only hand-checked findings.", ""]
    if flagged:
        L += ["| Set | Code | Card | # | Flag | Times |", "|---|---|---|---:|---|---:|"]
        for (cid, idx), fl in sorted(flagged.items(), key=lambda x: (mods[x[0][0]], cards[x[0][0]].code, x[0][1])):
            for x, n in fl:
                L.append(f"| {MOD_TITLE.get(mods[cid], mods[cid])} | {cards[cid].code} | {_md(cards[cid].name)} | {idx} "
                         f"| {_md(x)} | {n} |")
    else:
        L.append("None in these fights.")
    top = [f for f in found.get("findings", []) if f.get("top")]
    if top:
        L += ["", "### Fix these first", ""]
        for i, f in enumerate(sorted(top, key=lambda f: f["top"]), 1):
            L.append(f"{i}. **{f['code']} {f['name']}** ({f['nation']}): {f['what']}"
                     + (" **(inferred)**" if f.get("confidence") == "inferred" else "") + (
                f" ([fight]({folder.name}/{f['id']}.html))" if f.get("view") else ""))
    sections = [("ours", "Our card data (mods/<id>, specs in Modding Stuff/sets/<set>/cards)"),
                ("author", "The author's data (DZ-BT11, PR) and the loader"),
                ("retail", "Copied from retail rows (the retail game does the same)")]
    for cat, title in sections:
        items = [f for f in found.get("findings", []) if f.get("cat") == cat]
        if not items:
            continue
        L += ["", f"## {title}", ""]
        by_mod = collections.defaultdict(list)
        for f in items:
            by_mod[f["mod"]].append(f)
        for mod in sorted(by_mod):
            L += [f"### {MOD_TITLE.get(mod, mod)}", "",
                  "| Code | Card | Nation / clan | What is wrong | How often | Printed text vs what happened | Row / step "
                  "| Suggested fix | Evidence |", "|---|---|---|---|---|---|---|---|---|"]
            for f in by_mod[mod]:
                ev = f.get("evidence", "")
                if f.get("view") and (folder / f"{f['id']}.html").exists():
                    ev += f" [fight viewer]({folder.name}/{f['id']}.html)"
                if f.get("viewer_command"):
                    ev += f" Viewer: `{f['viewer_command']}`"
                conf = " **(inferred)**" if f.get("confidence") == "inferred" else ""
                L.append(f"| {_md(f['code'])} | {_md(f['name'])} | {_md(f['nation'])} | {_md(f['what'])}{conf} | "
                         f"{_md(f.get('often'))} | {_md(f.get('printed_vs'))} | {_md(f.get('row'))} | "
                         f"{_md(f.get('fix'))} | {_md(ev)} |")
            L.append("")
    # simulator gaps
    L += ["", "## Simulator gaps (not card bugs)", ""] + found.get("gaps", [])
    gap_codes = collections.Counter()
    gap_mods = collections.defaultdict(set)
    for k, cc in c.items():
        cid = int(k.split("#")[0])
        if cid not in mods:
            continue
        for x, n in cc.items():
            if x.startswith("NOT IMPLEMENTED"):
                code = x[len("NOT IMPLEMENTED: "):]
                gap_codes[code] += n
                gap_mods[code].add(MOD_TITLE.get(mods[cid], mods[cid]))
    if gap_codes:
        L += ["", f"Codes vgsim does not know, met while our cards resolved ({len(gap_codes)} codes; the abilities "
                  "that use them are marked `gap` in the per-set files):", "",
              "| Code | Times met | Sets |", "|---|---:|---|"]
        for code, n in gap_codes.most_common(40):
            L.append(f"| {code} | {n} | {', '.join(sorted(gap_mods[code]))} |")
        if len(gap_codes) > 40:
            L.append(f"| ... {len(gap_codes) - 40} more | | |")
    L += ["", "## Crashes and broken game states", ""]
    if crashes:
        for x in crashes[:30]:
            L.append(f"- {x.get('deck')}: {x.get('error')} (fight {x.get('game')}, turn {x.get('turn')}, last ability "
                     f"{x.get('last_ability')})")
    else:
        L.append(f"None in {sum(d['n'] or 0 for d in decks.values())} fights (the game state is checked after every "
                 "move).")
    L += ["", "## Cards no deck could hold", ""]
    if unc:
        L += [f"{len(unc)} cards: vgsim cannot build a legal deck around these card types yet, so they were not tested.",
              "", "| Set | Code | Card | Why |", "|---|---|---|---|"]
    else:
        L.append("None: every playable card of these sets could be put in a legal deck.")
    for cid, (mod, why_) in sorted(unc.items(), key=lambda x: (x[1][0], x[0])):
        cd = cards.get(cid)
        L.append(f"| {MOD_TITLE.get(mod, mod)} | {cd.code if cd else cid} | {_md(cd.name if cd else '')} | {_md(why_)} |")
    L += ["", "## Every ability of every card", "",
          "One file per set: each ability, whether it fired in the fights, and if not, why (gate never met in these "
          "decks / never offered / the AI never chose it), with the eager and forced results.", ""]
    for mod in sorted(per, key=lambda m: (m.startswith("vintage"), m)):
        name = f"coverage_{mod}.md"
        L.append(f"- [{MOD_TITLE.get(mod, mod)}]({folder.name}/{name})")
        C = [f"# {MOD_TITLE.get(mod, mod)}: every ability", "",
             "`fired` = started / applied in the hunt fights; `cancelled` = it triggered, but its condition never held "
             "when it resolved; `eager` = the greedy AI never chose it, an AI that always "
             "uses it did; `forced` = never in the fights, resolved on a set-up board; `never` = did not fire, with "
             "the reasons the engine gave; `gap` = needs a code vgsim does not know; [STATUS] = the set's own "
             "coverage note. Hidden rows (abilities another row gives) are left out; they count with their giver.", "",
             "| Code | Card | # | Kind | Fights | Result | Detail |", "|---|---|---:|---|---:|---|---|"]
        for cid in sorted((x for x, m in mods.items() if m == mod and x in cards), key=lambda x: cards[x].code):
            cd = cards[cid]
            for a in cd.abilities:
                if a.kind == 0 or (cid, a.index) not in v:
                    continue
                st, det = v[(cid, a.index)]
                C.append(f"| {cd.code} | {_md(cd.name)} | {a.index} | {KIND.get(a.kind, a.kind)} | "
                         f"{played.get(cid, 0)} | {st} | {_md(det)} |")
        (folder / name).write_text("\n".join(C) + "\n", encoding="utf-8")
    L += ["", "## How this was made", ""] + found.get("method", [])
    out = NOTES / f"card_bug_report_{date}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    return out


def find_view(db, key, cancelled=False, eager=False, limit=300, out_dir=None, seed=7):
    """The first hunt-seeded fight (of a deck that holds the card) in which ability `key` ('cid#idx') resolves
    (cancelled=True: resolves and is cancelled) -> its fight viewer. eager: the AI always uses that ability."""
    from .engine import Game
    from .hunt import Probe, _eager_player, all_decks
    from .players import GreedyPlayer
    cid, idx = (int(x) for x in key.split("#"))
    E = _eager_player() if eager else None
    for did, deck, _c in all_decks(db, True):
        if cid not in set(deck.main) | set(deck.ride) | {deck.starter}:
            continue
        for k in range(limit):
            s = seed * 100003 + k
            probe = Probe(db)
            hit = []
            orig = probe.finished

            def fin(g, f, _o=orig, hit=hit):
                if (f.cid, f.ab.index) == (cid, idx) and (not cancelled or f.ctx.get("cancelled")):
                    hit.append(g.turn)
                return _o(g, f)
            probe.finished = fin
            g = Game(db, deck, deck, seed=s, first=k % 2, log=False)
            g.probe = probe
            agents = [E(s * 2 + 1, (cid, idx)), E(s * 2 + 2, (cid, idx))] if eager else \
                [GreedyPlayer(s * 2 + 1), GreedyPlayer(s * 2 + 2)]
            try:
                while not g.over and not hit:
                    g.apply(agents[g.decider].choose(g, g.legal_moves()))
            except Exception:                             # noqa: BLE001 - the viewer shows it
                pass
            if hit:
                slug = f"view_{cid}_{idx}"
                html = write_view(db, did, s, k % 2, out_dir or (cdb.RUNS / "views"), slug,
                                  key if eager else None)
                return html, did, k, hit[0]
    return None, None, None, None


# ---------------------------------------------------------------------- abilities with no real row
PLACEHOLDER_ROW = "D-BT05/039#1"                         # the keyword-0 row the specs copy when nothing is encoded
HOOKED_BY_ID = {"EB09/001": "eb09.c", "EB09/S01": "eb09.c"}   # placeholder row, but an engine hook keyed on the card
                                                               # id does the printed effect


def no_row_abilities(db=None):
    """[(card code, ability index, printed text, why)] for every mod-card ability that does nothing in the game as
    printed: its INSTALLED row has no steps (a placeholder like D-BT05/039#1 with keyword 0, or a text row), unless one of
    our engine hooks does it by card id (HOOKED_BY_ID). The spec says whether a real row is already waiting to be built.
    Reminder text in brackets is marked as such (nothing to do)."""
    db = db or cdb.load_db()
    spec = {}
    for p in sorted((cdb.WORK / "sets").glob("*/cards/**/*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for i, a in enumerate(d.get("abilities") or []):
            if isinstance(a, dict):
                spec[(d.get("code"), i)] = a
    out = []
    for cid, _mod in mod_of_cards().items():
        card = db["cards"].get(cid)
        if card is None or card.code in HOOKED_BY_ID:
            continue
        texts = cb.ability_texts(card)
        for a in card.abilities:
            text = texts.get(a.index, "")
            if a.kind == 0 or not text:
                continue
            if any(st.get(k) for st in a.st for k in ("conditions", "costs", "selects", "effects")) or a.trig:
                continue                                    # a real row
            if a.keyword or re.search(r"in (a|your) deck", text) or (a.kind == 1 and not text.startswith(("{", "("))):
                continue                                    # keyword abilities (Sentinel = keyword 1) and deck-building
                                                            # lines: the game does them without steps, as on retail
            sp = spec.get((card.code, a.index), {})
            close = str(sp.get("_close", ""))
            text = sp.get("text") or text                   # the spec's text for this row index (the printed list
            if text.startswith("("):                        # can be offset by reminder-text rows)
                why = "reminder text, no ability"
            elif "NOT ENCODED" in close:
                why = "not encoded (text only): " + close.split(":", 1)[-1].strip()[:120]
            else:
                why = "the installed row is a placeholder (no steps): the printed ability never happens"
            src = sp.get("from")
            if src and src != PLACEHOLDER_ROW and not sp.get("_placeholder"):
                why += f"; the spec now has a real row (from {src}), not built / installed yet"
            out.append((card.code, a.index, text, why))
    return sorted(out)


# "If you did" conditions read what an EARLIER step of the same ability did: VGDD2.exe's per-ability result list
# (game+0x6b0+0x2540, written by the acts through 0x1400c7480, read by 0x1402df470) for 45/33 (FightActCall /
# CallGuardian, type 3), 28/134 (FightActReturnDeck, 0x24), 58 (FightActCounterBlast, 7), 59 (FightActRetreat, 8),
# 159 (a card chosen, 0x1a) and 210 (FightActDiscard, 2); retail's own pairings for 102 / 284 / kind 5 on 0x37xxxx.
# A row with none of the producing actions (or costs) before the condition can never pass it (or always passes the
# negated ones): DZ-BT03/037#1-style 45 after a non-call (BT15/014 Dragonic Burnout before 0.1.13).
RESULT_PRODUCERS = {
    45: ("this ability called a card", {4, 29, 136}, set()),
    33: ("this ability did not call a card", {4, 29, 136}, set()),
    28: ("this ability put a card into the deck", {39, 41, 42, 105}, {10, 11, 20}),
    134: ("this ability did not put a card into the deck", {39, 41, 42, 105}, {10, 11, 20}),
    58: ("this ability did not Counter Blast", set(), {1}),
    59: ("this ability retired a unit", {15}, {7, 19, 29}),
    210: ("nobody discarded for this ability", {27}, {3}),
    102: ("you rode by this ability", {132}, set()),
    284: ("(retail: after Soul Blast + power)", {1}, {2}),
    "5@0x37": ("a card the step before moved (zone 0x37)", {41}, set()),
}
NEGATED = {33, 134, 58, 210}
PLACED_FROM = {"deck": {210, 234, 256}, "hand": {19, 309}, "soul": {140, 395}, "drop": {81}}


def row_checks(db=None):
    """[(card code, ability index, printed text, why)] for mod rows whose own shape cannot do what is printed:
    an "if you did" condition with no earlier step that does that thing, and a "placed on {RC} from your deck / hand /
    soul / drop" trigger on an event that fires from anywhere (BT15/003 Alfred #0 on event 64)."""
    from . import scenario as sc
    db = db or cdb.load_db()
    out = []
    for cid in sorted(mod_of_cards()):
        card = db["cards"].get(cid)
        if card is None:
            continue
        for a in card.abilities:
            text = sc.card_text(card, a) or ""
            for k, st in enumerate(a.st):
                for c in st.get("conditions", []):
                    kind = c.get("kind")
                    key = "5@0x37" if kind in (5, 7) and c.get("zone", 0) >> 16 == 0x37 else kind
                    if key not in RESULT_PRODUCERS:
                        continue
                    what, acts, costs = RESULT_PRODUCERS[key]
                    if key == 159:
                        ok = any(s.get("selects") or s.get("costs") for s in a.st[:k])
                    else:
                        ok = any(e["action"] in acts for s in a.st[:k] for e in s.get("effects", [])) or \
                            any((x.get("cost", 0) & 0xFFFF) in costs for s in a.st[:k] for x in s.get("costs", []))
                    if ok:
                        continue
                    did = sorted({e["action"] for s in a.st[:k] for e in s.get("effects", [])})
                    out.append((card.code, a.index, text,
                                f"step {k} condition {kind} = \"{what}\", but no earlier step does that (earlier "
                                f"actions: {did or 'none'}): it is "
                                + ("ALWAYS true" if key in NEGATED else "NEVER true") + ", so step "
                                f"{k} {'always' if key in NEGATED else 'never'} runs"))
            own = re.sub(r'"\{(AUTO|ACT|CONT)\}.*?(?:[.)]"\.?|"\.)', " ", text)   # without the abilities it gives
            hdr = re.match(r"\{(AUTO|ACT|CONT)\}(\{\{[^:(]*?\}\})?(?:/Soul)?\s*(\{LB:(\d)\})?", own)
            if hdr and hdr.group(4) and a.kind in (1, 2, 3):
                n = int(hdr.group(4))
                gated = (a.keyword == 26 and a.active_value == n) or any(
                    x.get("kind") == 7 and x.get("zone", 0) >> 16 == 7 for x in (a.st[0].get("conditions", []) if a.st else []))
                if not gated:
                    out.append((card.code, a.index, text, f"printed {{LB:{n}}}, but the row has no Limit Break {n} gate "
                                f"(keyword {a.keyword}, value {a.active_value}): it works with less damage"))
            once = re.search(r"\{1/TURN\}|cannot be used for the rest of th(?:at|is) turn", own, re.I)
            if once and a.kind in (2, 3) and not a.flags & 1 and own.startswith(("{AUTO}", "{ACT}")):
                out.append((card.code, a.index, text, "printed once per turn ({1/Turn} / 'cannot be used for the rest of "
                            "that turn'), but the row has no 1/Turn flag (flags & 1): it can be used again"))
            tag = hdr.group(2) if hdr else None
            if tag in ("{{VC}}", "{{RC}}") and a.circles and a.kind in (1, 2, 3):
                want = 1 if tag == "{{VC}}" else 2
                wrong = 2 if want == 1 else 1
                if wrong in a.circles and want not in a.circles:
                    out.append((card.code, a.index, text, f"printed {tag}, but the row works on circle {a.circles} "
                                "(the other one)"))
            if a.kind == 2:
                m = re.search(r"When ([^,:]{0,90}?) (?:is|are) placed on \{RC\} from (?:your |his or her |the )?"
                              r"(deck|hand|soul|drop)", text)
                if m and not set(a.events) & PLACED_FROM[m.group(2)] and \
                        any(e in (2, 64, 120) for e in a.events):
                    out.append((card.code, a.index, text,
                                f"printed \"placed on {{RC}} from your {m.group(2)}\", but event {a.events} fires for "
                                f"every RC placement (hand calls too); the from-{m.group(2)} events are "
                                f"{sorted(PLACED_FROM[m.group(2)])}"))
    return out


# ---------------------------------------------------------------------- the report on the player's own decks
def render_mine(date="20261106", views=True):
    """notes/card_bug_report_<date>.md for the player's own vintage decks only (hunt --mine): the mod cards in those
    decks, the hand-checked findings in <folder>/findings_mine.json, a section per deck, coverage per set."""
    from .decklists import library_decks
    from .hunt import MINE
    db = cdb.load_db()
    cards = db["cards"]
    folder = NOTES / f"card_bug_report_{date}"
    folder.mkdir(parents=True, exist_ok=True)
    found = _load(folder / "findings_mine.json")
    c, why, _samples, crashes, decks, played = load_hunt(MINE)
    eager = _load(cdb.RUNS / "eager_mine.json")
    force, cov = _load(FORCE), coverage_notes()
    lib = dict(library_decks(db))
    held = collections.defaultdict(set)                  # card id -> deck ids
    for did, d in lib.items():
        for cid in set(d.main) | {d.starter}:
            held[cid].add(did)
    mods = {cid: m for cid, m in mod_of_cards().items() if cid in held and cid in cards}
    v = {k: x for k, x in verdicts(db, c, why, played, eager, force, cov).items() if k[0] in mods}
    fights = sum(d["n"] or 0 for d in decks.values())
    L = [f"# Card bug report, {date[:4]}-{date[4:6]}-{date[6:]}: your vintage decks", ""]
    # first: abilities that do nothing in the game because they have no real row (the hunt only sees rows that exist)
    by_code = {cd.code: cd for cd in cards.values()}
    nr = no_row_abilities(db)
    vin = [x for x in nr if by_code.get(x[0]) is not None and by_code[x[0]].reg == cdb.VINTAGE]
    std = [x for x in nr if by_code.get(x[0]) is not None and by_code[x[0]].reg != cdb.VINTAGE]
    real = [x for x in vin if not x[3].startswith("reminder")]
    L += ["## Abilities that do nothing in the game (no real row)", "",
          f"The hunt only watches rows that exist, so these never show up in fights. **{len(real)} vintage abilities "
          "do nothing as printed** (a placeholder row copied from D-BT05/039#1 with keyword 0 counts, even if that row "
          f"fires). Plus {len(vin) - len(real)} reminder-text rows (nothing to do) and {len(std)} standard abilities "
          "(DZ-BT12 and others, for the standard report later).", ""]
    if real:
        L += ["| Code | Card | Nation / clan | # | In your decks | Printed text | Why |", "|---|---|---|---:|---|---|---|"]
    for code, i, text, why_ in sorted(real, key=lambda x: (not any(by_code[x[0]].id in held_set
                                                                   for held_set in [set(held)]), x[0])):
        cd = by_code[code]
        dk = ", ".join(sorted(lib[d].name for d in held.get(cd.id, ()))) or "-"
        L.append(f"| {code} | {_md(cd.name)} | {_md(nation_name(cd))} | {i} | {_md(dk)} | {_md(text[:160])} | {_md(why_)} |")
    if len(vin) > len(real):
        L.append("")
        L.append("Reminder-text rows (no ability, nothing to fix): " + ", ".join(
            f"{c} #{i}" for c, i, _t, w in vin if w.startswith("reminder")) + ".")
    # then: rows whose own shape cannot do what is printed (the fights play them exactly as the game would, wrong too)
    rc = row_checks(db)
    rv = [x for x in rc if by_code[x[0]].reg == cdb.VINTAGE]
    rs = [x for x in rc if by_code[x[0]].reg != cdb.VINTAGE]
    L += ["", "## Rows that cannot work as printed (shape check)", "",
          "The fights play a row exactly as the game does, so a row that is wrong in the same way in both never looks "
          "broken there. This check reads each mod row against its printed text: an \"if you did\" condition needs an "
          "earlier step that does that thing (VGDD2.exe's per-ability result list, retail's pairings), and \"placed on "
          f"{{RC}} from your deck / hand / soul / drop\" needs an event that only fires from there. **{len(rv)} vintage "
          f"rows** fail it" + (f" (plus {len(rs)} standard: " + ", ".join(f"{c} #{i}" for c, i, _t, _w in rs) + ")"
                               if rs else "") + ".", ""]
    if rv:
        L += ["| Code | Card | Nation / clan | # | In your decks | Printed text | Why |", "|---|---|---|---:|---|---|---|"]
        for code, i, text, why_ in rv:
            cd = by_code[code]
            dk = ", ".join(sorted(lib[d].name for d in held.get(cd.id, ()))) or "-"
            L.append(f"| {code} | {_md(cd.name)} | {_md(nation_name(cd))} | {i} | {_md(dk)} | {_md(text[:160])} "
                     f"| {_md(why_)} |")
    L += [""]
    L += found.get("intro", [])
    L += ["", "## Summary", "",
          "| Set (mod) | Cards in your decks | Abilities | Fired in the fights | Worked once the AI used it "
          "| Worked when forced | Triggered, condition never held | Never fired | Findings | Inferred |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    per = collections.defaultdict(collections.Counter)
    for (cid, idx), (st, _d) in v.items():
        a = next(x for x in cards[cid].abilities if x.index == idx)
        if a.kind == 0:
            continue
        per[mods[cid]][st] += 1
        per[mods[cid]]["abilities"] += 1
    fcount = collections.Counter((f["mod"], f.get("confidence", "confirmed")) for f in found.get("findings", [])
                                 if f.get("cat") in ("ours", "author"))
    for mod in sorted(per):
        p = per[mod]
        n_cards = sum(1 for cid, m in mods.items() if m == mod)
        L.append(f"| {MOD_TITLE.get(mod, mod)} | {n_cards} | {p['abilities']} | {p['fired']} | {p['eager']} | "
                 f"{p['forced']} | {p['cancelled']} | {p['never'] + p['gap'] + p['not played']} | "
                 f"{fcount[(mod, 'confirmed')]} | {fcount[(mod, 'inferred')]} |")
    L += [""] + found.get("summary_notes", [])
    top = [f for f in found.get("findings", []) if f.get("top")]
    if top:
        L += ["", "### Fix these first", ""]
        for i, f in enumerate(sorted(top, key=lambda f: f["top"]), 1):
            L.append(f"{i}. **{f['code']} {f['name']}** ({f['nation']}): {f['what']}"
                     + (" **(inferred)**" if f.get("confidence") == "inferred" else ""))
    for cat, title in (("ours", "Our card data (mods/<id>, specs in Modding Stuff/sets/<set>/cards)"),
                       ("author", "The author's data"), ("retail", "Copied from retail rows")):
        items = [f for f in found.get("findings", []) if f.get("cat") == cat]
        L += ["", f"## {title}", ""]
        if not items:
            L.append("None in your decks.")
            continue
        L += ["| Code | Card | Nation / clan | Your decks | What is wrong | How often | Printed text vs what happened "
              "| Row / step | Suggested fix | Evidence |", "|---|---|---|---|---|---|---|---|---|---|"]
        for f in items:
            ev = f.get("evidence", "")
            if (folder / f"{f['id']}.html").exists():
                ev += f" [viewer]({folder.name}/{f['id']}.html)"
            if f.get("viewer_command"):
                ev += f" Viewer: `{f['viewer_command']}`"
            conf = " **(inferred)**" if f.get("confidence") == "inferred" else ""
            L.append(f"| {_md(f['code'])} | {_md(f['name'])} | {_md(f['nation'])} | {_md(f.get('decks'))} | "
                     f"{_md(f['what'])}{conf} | {_md(f.get('often'))} | {_md(f.get('printed_vs'))} | "
                     f"{_md(f.get('row'))} | {_md(f.get('fix'))} | {_md(ev)} |")
    # per deck
    L += ["", "## Your decks", "",
          "| Library id | Deck | Fights | Crashes | Our cards in it | Their abilities: fired / AI never used / forced only / never "
          "| Findings |", "|---:|---|---:|---:|---:|---|---|"]
    by_deck = collections.Counter(x.get("deck") for x in crashes)
    for did, d in sorted(lib.items(), key=lambda x: int(x[0].split("_")[1])):
        info = decks.get(did, {})
        ours = [cid for cid in set(d.main) | {d.starter} if cid in mods]
        st = collections.Counter(v[(cid, a.index)][0] for cid in ours for a in cards[cid].abilities
                                 if a.kind and (cid, a.index) in v)
        fnd = [f.get("deck_cards", {}).get(did, f["code"]) for f in found.get("findings", [])
               if did in f.get("deck_ids", [])]
        L.append(f"| {did.split('_')[1]} | {_md(d.name)} | {info.get('n', 0)} | {by_deck.get(did, 0)} | {len(ours)} | "
                 f"{st['fired']} / {st['eager']} / {st['forced']} / {st['never'] + st['cancelled'] + st['gap']} | "
                 f"{_md(', '.join(fnd)) or '-'} |")
    # simulator gaps
    L += ["", "## Simulator gaps (not card bugs)", ""] + found.get("gaps", [])
    gap_codes = collections.Counter()
    for k, cc in c.items():
        if int(k.split("#")[0]) in mods:
            for x, n in cc.items():
                if x.startswith("NOT IMPLEMENTED"):
                    gap_codes[f"{x[len('NOT IMPLEMENTED: '):]} ({cards[int(k.split('#')[0])].code})"] += n
    L += ["", "Codes vgsim does not know, met while your mod cards resolved: "
          + (", ".join(f"{k} x{n}" for k, n in gap_codes.most_common()) or "none") + "."]
    L += ["", "## Crashes and broken game states", ""]
    L.append(f"None in {fights} fights (the game state is checked after every move)." if not crashes else
             "\n".join(f"- {x.get('deck')}: {x.get('error')} (fight {x.get('game')}, turn {x.get('turn')})"
                       for x in crashes[:30]))
    L += ["", "## Every ability of every card in your decks", "",
          "One file per set, only the cards in your decks: each ability, whether it fired in the fights, and if not, "
          "why (gate never met in these decks / never offered / the AI never chose it), with the eager and forced "
          "results.", ""]
    for old in folder.glob("coverage_*.md"):
        old.unlink()
    for mod in sorted(per):
        name = f"coverage_{mod}.md"
        L.append(f"- [{MOD_TITLE.get(mod, mod)}]({folder.name}/{name})")
        C = [f"# {MOD_TITLE.get(mod, mod)}: every ability of the cards in your decks", "",
             "`fired` = started / applied in the fights; `cancelled` = it triggered, but its condition never held when "
             "it resolved; `eager` = the greedy AI never chose it, an AI that always uses it did; `forced` = never in "
             "the fights, resolved on a set-up board; `never` = did not fire, with the reasons the engine gave; `gap` = "
             "needs a code vgsim does not know; [STATUS] = the set's own coverage note. Hidden rows (abilities another "
             "row gives) are left out; they count with their giver.", "",
             "| Code | Card | # | Kind | Your decks | Fights | Result | Detail |", "|---|---|---:|---|---|---:|---|---|"]
        for cid in sorted((x for x, m in mods.items() if m == mod), key=lambda x: cards[x].code):
            cd = cards[cid]
            dk = ", ".join(sorted(lib[d].name for d in held[cid]))
            for a in cd.abilities:
                if a.kind == 0 or (cid, a.index) not in v:
                    continue
                st, det = v[(cid, a.index)]
                C.append(f"| {cd.code} | {_md(cd.name)} | {a.index} | {KIND.get(a.kind, a.kind)} | {_md(dk)} | "
                         f"{played.get(cid, 0)} | {st} | {_md(det)} |")
        (folder / name).write_text("\n".join(C) + "\n", encoding="utf-8")
    L += ["", "## How this was made", ""] + found.get("method", [])
    out = NOTES / f"card_bug_report_{date}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    return out


def main(args):
    if args.mine:
        print(f"-> {render_mine(args.date, not args.no_views)}")
        return
    reg = {"vintage": cdb.VINTAGE, "standard": cdb.STANDARD, "all": None}[args.reg]
    print(f"-> {render(args.date, not args.no_views, reg)}")


def huntview_main(args):
    db = cdb.load_db()
    if args.deck:
        s = args.seed * 100003 + args.game
        print(f"-> {write_view(db, args.deck, s, args.game % 2, args.out, f'view_{args.deck}_{args.game}', args.eager)}")
        return
    html, did, k, turn = find_view(db, args.ability, args.cancelled, bool(args.eager), args.limit, args.out)
    print(f"-> {html} ({did}, fight {k}, turn {turn})" if html else "not seen in the fights tried")
