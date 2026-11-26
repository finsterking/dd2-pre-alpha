"""The DD2 Super mod's deck lists as a vgsim training pool, in OUR card ids (2026-11-13; the user has the OK to use them).

Only lists whose every card we have are kept: each card by code (parallels as their base number) when the name matches,
else by name in the same format. Vintage lists that mix in Standard cards (its "Premium" rules) are dropped. The pool grows
as we add sets: rerun `build` after each set (needs vgsim/cache/carddb_super.pkl: `VGSIM_POOL=super python -m vgsim build-db`).

    python -E -X utf8 -m vgsim.super_decks build      -> data/super_decks.json + a count per format
    train / learn deck names: sd:<their deck id> (one list); --decks / --vs super, super-std, super-vin (the whole pool)
Pool decks play AI 0099 (our shared fallback CPU AI) with `--p1 lua`. That AI only has table rows for its own CPU decks'
cards, so deck_fix() adds rows for the rest before every think, valued by our card analyser (card_tags.py; `--p1 lua+old` =
the older grade-only make_ai_table.rows_for values), the way the Super mod's AF_DeckFix does with its own values.
"""
import json
import pickle
import re
import sys
from collections import Counter
from pathlib import Path

from . import carddb as cdb

POOL = cdb.HERE / "data" / "super_decks.json"
SUPER_CACHE = cdb.HERE / "cache" / "carddb_super.pkl"
AI_FILE = 99
_FOLD = re.compile(r"[\s　・·,，=＝\-‐–—'’\"“”!！?？]+")


def fold(name):
    return _FOLD.sub("", name or "").casefold()


def base(code):
    """'D-BT10/EX16S' stays, 'DZ-BT02/EX16_R' -> 'DZ-BT02/EX16', 'G-BT08/001 SGR' -> 'G-BT08/001'."""
    prefix, _, number = code.upper().split(" ")[0].partition("/")
    return f"{prefix}/{number.split('_')[0]}"


def matcher(ours, sup):
    by_code = {c.code.upper(): c for c in ours.values()}
    by_name = {}
    for c in sorted(ours.values(), key=lambda c: c.id):
        by_name.setdefault((fold(c.name), c.reg), c)

    def match(sid):
        s = sup.get(sid)
        if s is None:
            return None
        c = by_code.get(s.code.upper()) or by_code.get(base(s.code))
        if c is not None and fold(c.name) == fold(s.name):
            return c
        return by_name.get((fold(s.name), s.reg))
    return match


def counts(field):
    out = []
    for part in field.split(","):
        if "*" in part:
            cid, n = part.split("*")
            out.append((int(cid), int(n)))
    return out


def build():
    if not SUPER_CACHE.exists():
        sys.exit("no Super card cache: run  VGSIM_POOL=super python -E -X utf8 -m vgsim build-db  first")
    ours = cdb.load_db()["cards"]
    sup = pickle.load(open(SUPER_CACHE, "rb"))["cards"]
    match = matcher(ours, sup)
    pool, why = {}, Counter()
    for ln in (cdb.SUPER_GAME / "VGDD2Mod_decks.tsv").read_text(encoding="utf-8").splitlines():
        f = ln.split("\t")
        if ln.startswith("#") or len(f) < 9:
            continue
        reg, ride = int(f[1]), [int(x) for x in f[7].split(",") if x]
        main, g = counts(f[8]), counts(f[9]) if len(f) > 9 and f[9] else []
        ids = ride + [c for c, _ in main] + [c for c, _ in g]
        got = {i: match(i) for i in set(ids)}
        if any(v is None for v in got.values()):
            why["missing cards"] += 1
            continue
        if reg == cdb.VINTAGE and any(got[i].reg == cdb.STANDARD for i in ids):
            why["vintage with Standard cards"] += 1
            continue
        cards = [got[c].id for c, n in main for _ in range(n)]
        if reg == cdb.STANDARD:
            starter, rd = got[ride[0]].id, [got[c].id for c in ride[1:4]]
        else:
            starter, rd = got[ride[0]].id, []
            if starter in cards and len(cards) == 50:
                cards.remove(starter)        # the first vanguard comes out of the 50 (as cdb.load_deck)
        if len(cards) != (50 if reg == cdb.STANDARD else 49):
            why[f"main deck {len(cards)} cards"] += 1
            continue
        pool[f[0]] = {"reg": reg, "name": f[6], "source": f[10] if len(f) > 10 else "", "starter": starter,
                      "ride": rd, "main": cards}
    POOL.write_text(json.dumps(pool, ensure_ascii=False, indent=0), encoding="utf-8")
    n = Counter(v["reg"] for v in pool.values())
    print(f"{len(pool)} decks -> {POOL} (Standard {n[cdb.STANDARD]}, Vintage {n[cdb.VINTAGE]}); not kept: {dict(why)}")


_POOL = None


def pool():
    global _POOL
    if _POOL is None:
        if not POOL.exists():
            sys.exit(f"no deck pool: run  python -E -X utf8 -m vgsim.super_decks build")
        _POOL = json.loads(POOL.read_text(encoding="utf-8"))
        have = cdb.load_db()["cards"]                     # cards can leave the cache (a mod turned off): skip those decks
        _POOL = {k: v for k, v in _POOL.items() if all(c in have for c in v["main"] + v["ride"] + [v["starter"]])}
    return _POOL


def ids(reg=None):
    return ["sd:" + k for k, v in pool().items() if reg is None or v["reg"] == reg]


# deck_fix mixes: part -> (DeckCardTbl row / ComPrioList row, index); both lists are sorted by card id
MIX = {"g3call": [("prio", 1)], "call": [("prio", 1)], "ride": [("prio", 0)], "guard": [("row", 4)],
       "hand": [("prio", 7), ("prio", 2)], "prio": [("row", 3)]}


def deck_fix(dk, old=False):
    """Lua run after the AI files: DeckCardTbl / ComPrioList / UniquePrioList rows for the deck's cards the AI lacks.
    Values from card_tags.values (2026-11-13); old=True (player spec lua+old) = make_ai_table.rows_for as before;
    old="g3call,ride,..." (spec lua+mix=g3call,ride) = the old rows with only those parts taken from card_tags (MIX)."""
    cards = cdb.load_db()["cards"]
    ids = sorted(set(dk.main + dk.ride + [dk.starter]))
    from . import card_tags
    new = card_tags.values([cards[i] for i in ids])
    if old and old != "srows":
        sys.path.insert(0, str(cdb.WORK / "tools" / "mod_pipeline"))
        import make_ai_table
        rows = make_ai_table.rows_for([{"card_id": i, "card_number": cards[i].code, "grade": cards[i].grade,
                                        "shield": cards[i].shield, "trigger_power": cards[i].trigger_power} for i in ids])
        if isinstance(old, str):                 # one change at a time, to measure which part carries the gain
            parts = set(old.split(","))
            assert parts <= MIX.keys(), parts - MIX.keys()
            for n, ((row, prio), (nrow, nprio)) in enumerate(zip(rows, new)):
                row, prio = list(row), list(prio)
                for p in parts:
                    for tbl, k in MIX[p]:
                        if p != "g3call" or cards[row[0]].grade >= 3:
                            (row if tbl == "row" else prio)[k] = (nrow if tbl == "row" else nprio)[k]
                rows[n] = (tuple(row), tuple(prio))
    else:
        rows = new
    if old == "srows":                           # spec lua+srows: the Super DLL's own numbers (super_ai.table_rows),
        from . import super_ai                   # ours for a card it has no row for
        theirs = super_ai.table_rows(dk)
        rows = [theirs.get(r[0][0], r) for r in new]
    # vgsim reruns the AI files before every think and the three tables do not always come back together, so each run
    # first drops our rows (af) and trims the lists to DeckCardTbl's length; the AI's last row is the default row for
    # cards it does not know (GetEnum), so it is taken off and put back after ours (as the Super mod's AF_DeckFix does).
    lua = ["function __vgsim_deckfix()",
           "local T, C, U = DeckCardTbl, ComPrioList, UniquePrioList",
           "if type(T) ~= 'table' or type(C) ~= 'table' then return end",
           "if type(U) ~= 'table' then U = nil end",
           "local keep = {}",
           "for i = 1, #T do local d = T[i]; if d and not d.af then keep[#keep + 1] = {d, C[i], U and U[i]} end end",
           "for k in pairs(T) do T[k] = nil end; for k in pairs(C) do C[k] = nil end",
           "if U then for k in pairs(U) do U[k] = nil end end",
           "local last = table.remove(keep)",
           "local at, ulen = {}, 1",
           "for i = 1, #keep do at[keep[i][1].id] = true; local u = keep[i][3]; if type(u) == 'table' and #u > ulen then ulen = #u end end",
           "local function put(e) local n = #T + 1; T[n], C[n] = e[1], e[2]; if U then U[n] = e[3] end end",
           "for i = 1, #keep do put(keep[i]) end",
           "local function add(d, c)",
           "  if at[d.id] then return end",
           "  at[d.id] = true; d.af = true",
           "  local r = {}; for j = 1, ulen do r[j] = 0 end",
           "  put({d, c, r})",
           "end"]
    for row, prio in rows:
        cid, no, grade, pr, guard, s0, s1, s2, common, name = row
        lua.append(f"add({{id={cid}, no={json.dumps(no)}, grade={grade}, prio={pr}, guardPrio={guard}, Skl0_prio={s0}, "
                   f"Skl1_prio={s1}, Skl2_prio={s2}, Commonflag={common}, name={json.dumps(name)}}}, "
                   f"{{{', '.join(str(v) for v in prio)}}})")
    lua.append("if last then put(last) end")
    lua += ["end",                                   # the AI rebuilds its tables (TableSetInit) inside some thinks: redo it after
            "if TableSetInit and TableSetInit ~= __vgsim_deckfix_w then",     # (a reload puts the AI's own one back)
            "  local o = TableSetInit",
            "  __vgsim_deckfix_w = function(...) local r = o(...); pcall(__vgsim_deckfix); return r end",
            "  TableSetInit = __vgsim_deckfix_w",
            "end",
            "__vgsim_deckfix()"]
    return "\n".join(lua)


def deck(spec):
    v = pool()[spec[3:]]
    return cdb.Deck(recipe=0, reg=v["reg"], name=f"{spec} {v['name']}", starter=v["starter"], main=list(v["main"]),
                    ride=list(v["ride"]), ai_file=AI_FILE, problems=[])


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    else:
        print(__doc__)
