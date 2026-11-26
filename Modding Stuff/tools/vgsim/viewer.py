"""Fight viewer: one self-contained offline HTML page per fight (no server, no internet, art-free).

The engine records a trace when started with trace=True: one step per log line, each with the state after it
(Game.snapshot), the ability it belongs to and the cards it names, plus every decision (Game.moves). This module
embeds that trace, and the cards' names / numbers / text, into vgsim/viewer.html (the page template next to this
file) and writes view_NNNN.html + trace_NNNN.json next to the fight logs.

    python -E -X utf8 -m vgsim view <run folder> --game N      replay fight N of a run and write its viewer
    python -E -X utf8 -m vgsim fight ... --view N              write viewers for the first N fights of a run

Colours in the page (legend at the bottom): green = an ability resolved (AUTO / ACT / order), red = something the
interpreter does not implement (a stub), orange = a cost not paid / an optional ability declined, blue = attacks and
guards, yellow = drive / damage checks and triggers, grey = rides, calls and the rest.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import hardcoded

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "viewer.html"


def fight_data(g, deck0, deck1, game_no=0, art=None):
    """Everything the page needs, as plain JSON-able data. `art` = an art.Art (face thumbnails per card id) or None."""
    cards = {}
    for uid, cid in g.uid_cid.items():
        c = g.db.get(cid)
        if c is None:
            continue
        cards[uid] = {"id": cid, "n": c.name, "c": c.code, "g": c.grade, "p": c.power, "s": c.shield, "t": c.type,
                      "k": c.clan, "tr": c.trigger_kind, "tp": c.trigger_power, "x": c.text, "sk": c.skill,
                      "ab": [[a.index, a.kind] for a in c.abilities] + [[a.index, a.kind] for a in hardcoded.for_card(c)]}
    return {"meta": {"decks": [deck0.name, deck1.name], "first": g.first, "winner": g.winner,
                     "reason": g.end_reason, "seed": g.seed, "turns": g.turn, "game": game_no,
                     "reg": "vintage" if g.reg == 2 else "standard"},
            "cards": cards, "steps": g.trace or [], "moves": _jsonable(g.moves or []),
            "art": art.for_cards(g.uid_cid.values()) if art is not None else {}}


def _jsonable(x):
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    return x


def render(data):
    html = TEMPLATE.read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return html.replace("__DATA__", blob)


def write_viewer(g, deck0, deck1, out_dir, game_no, art=None):
    """Writes view_NNNN.html (with the face thumbnails when `art` is given) and trace_NNNN.json (without them)."""
    out_dir = Path(out_dir)
    data = fight_data(g, deck0, deck1, game_no, art)
    html = out_dir / f"view_{game_no:04d}.html"
    html.write_text(render(data), encoding="utf-8")
    trace = {k: v for k, v in data.items() if k != "art"}
    (out_dir / f"trace_{game_no:04d}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=0),
                                                       encoding="utf-8")
    return html


def tuplize(m):
    """A move read back from JSON (lists) -> the tuple the engine compares against legal_moves()."""
    if isinstance(m, list):
        return tuple(tuplize(v) for v in m)
    return m


def replay(db, deck0, deck1, meta, moves, trace=True):
    """Play the recorded decisions again from the same seed; returns the finished Game."""
    from .engine import Game
    g = Game(db, deck0, deck1, seed=meta["seed"], first=meta["first"], log=True, trace=trace)
    for mv in moves:
        m = tuplize(mv["m"])
        legal = g.legal_moves()
        if m not in legal:
            raise ValueError(f"recorded move {m!r} is not legal at step {len(g.trace)} ({g.pending})")
        g.apply(m)
    return g
