"""The engine's `Fan` table for the CPU AI's Lua state (engine aibridge.c v10.6.84+, authors_repo/VGDD2-Fan-Mod/engine), over a
vgsim fight. The game gives every AI Lua state `Fan`; only the fan AI brains (fight_ai_9NNN) use it, and without it their
`PLANNERS_OK` is false and every decision falls back to the embedded game script - so vgsim measured those AIs as their
base script until 2026-11-15.

  Version()          ENGINE_VERSION (the brain gates features on >= 10.6.85 / .87 / .88 / .93)
  Log(...)           kept in player.fan_log (last 200 lines), not written
  Get(key) / Set(key, value)   strings per fight and AI player (512 keys, 1 MB, keys < 256 bytes; nil deletes)
  Card(id)           vgdd2_ai_cards.txt in the game folder (aicards.py format 1), same table layout as fan_card
  Self()             {auto = false, trial = false, slot, ai, fight = 1, decisions}
  Random(n)          1..n from the player's own generator (the DLL's is clock seeded: reproducible here)
  CanUse(side, zone, index, ability [, costs [, step]])   vgsim's own checks of vf19 / vf2 + vf29 (INFERRED mapping:
                     zone, lost ability, gates, 1/Turn, then step conditions [+ step-0 costs])
  Notes()            the notebook: what this player has seen of each card (C notebook: public zones, own cards, cards
                     watched moving; a hidden card leaving a hidden zone makes the notes there unsure). Not modelled:
                     effect reveals / looks (FightActReveal / FightActLook records) and deck positions (pos = -1).
"""
from __future__ import annotations


from . import carddb as cdb

ENGINE_VERSION = "10.6.177"
CARDS_FILE = cdb.GAME / "vgdd2_ai_cards.txt"
MEM_KEYS, MEM_BYTES = 512, 1 << 20
HIDDEN = ("deck", "hand", "ride_deck", "looked")
HOW = {1: "public", 2: "revealed", 3: "looked", 4: "moved", 5: "own"}
FROM_MARK = {"hand": 9, "deck": 8, "looked": 20}   # aibridge.c AI_HAND / AI_DECK / AI_LOOK

_CARDS = None


def _num_text(v):
    """A Lua number as lua_tolstring shows it (5 -> "5", 5.0 -> "5.0")."""
    if isinstance(v, float):
        if v.is_integer() and abs(v) < 1e16:
            return f"{v:.1f}"
        return f"{v:.14g}"
    return str(v)


def cards():
    """{id: (16 C fields, [A lines])} or {} when the file is missing / not format 1 (Fan.Card then answers nil)."""
    global _CARDS
    if _CARDS is None:
        _CARDS = {}
        try:
            lines = CARDS_FILE.read_text(encoding="latin1").splitlines()
        except OSError:
            return _CARDS
        cur = None
        head = None
        for ln in lines:
            if not ln or ln[0] not in "VCA":
                continue
            nums = [int(x) for x in ln[1:].split()]
            if ln[0] == "V":
                head = nums
            elif ln[0] == "C" and len(nums) == 16:
                cur = (nums, [])
                _CARDS[nums[0]] = cur
            elif ln[0] == "A" and cur is not None:
                cur[1].append(nums)
        if not head or head[0] != 1 or len(_CARDS) != head[1]:
            _CARDS = {}
    return _CARDS


def _entries(a, p, cnt, names):
    out = []
    for _ in range(max(0, min(cnt, 3))):
        e = {}
        for nm in names:
            e[nm] = a[p] if p < len(a) else 0
            p += 1
        out.append(e)
    return out, p


def _ability(a):
    """One A line as fan_card's table (aibridge.c ai_push_ability)."""
    v = [a[i] if i < len(a) else 0 for i in range(11)]
    p = 11
    d = {"index": v[0], "kind": v[1], "keyword": v[7], "flags": v[8], "once": bool(v[8] & 1),
         "optional": bool(v[8] & 0x10000), "active_kind": v[9], "active_value": v[10],
         "circles": [v[3 + i] for i in range(min(max(v[2], 0), 4))]}
    n = a[p] if p < len(a) else 0
    p += 1
    d["triggers"], p = _entries(a, p, n, ("event", "scope", "filter", "filter_value"))
    nsteps = a[p] if p < len(a) else 0
    p += 1
    steps = []
    for _ in range(max(0, min(nsteps, 5))):
        st = {}
        for key, names in (("conditions", ("kind", "zone", "count", "compare")), ("costs", ("type", "amount", "zone")),
                           ("selects", ("zone", "count", "mode", "chooser")),
                           ("effects", ("action", "amount", "amount2", "target", "duration"))):
            n = a[p] if p < len(a) else 0
            p += 1
            st[key], p = _entries(a, p, n, names)
        steps.append(st)
    d["steps"] = steps
    return d


def card_dict(cid):
    c = cards().get(cid)
    if c is None:
        return None
    names = ("id", "grade", "power", "shield", "trigger", "sentinel", "persona", "type", "nation", "clan", "regulation",
             "race", "race2", "deck_limit", None, "hardcoded")
    d = {nm: (bool(v) if k == 15 else v) for k, (nm, v) in enumerate(zip(names, c[0])) if nm}
    d["abilities"] = [_ability(a) for a in c[1]]
    return d


def to_lua(L, x):
    """Python dict / list / scalar -> Lua value (lists 1-based)."""
    if isinstance(x, dict):
        t = L.table()
        for k, v in x.items():
            t[k] = to_lua(L, v)
        return t
    if isinstance(x, list):
        t = L.table()
        for k, v in enumerate(x, 1):
            t[k] = to_lua(L, v)
        return t
    return x


class Notebook:
    """What each player could have seen of each card (aibridge.c notebook), kept on the Game."""

    def __init__(self, g):
        self.g = g
        self.notes = ({}, {})                   # [observer] uid -> dict(id, side, zone, pos, sure, how, turn)
        self.last = {}                          # uid -> (zone, owner) at the last scan (moves that skip _move)
        self.marks = ({}, {})                   # [observer] uid -> dict(kind, from, turn) (aibridge.c deck marks)
        orig = g._move

        def _move(uid, zone, pos=None):
            ins = g.inst.get(uid)
            before = (ins.zone, ins.pos, self.visible_all(ins)) if ins is not None else None
            r = orig(uid, zone, pos)
            if before is not None:
                self._mark_move(uid, ins, zone, before)
            if before is not None and uid in g.inst:
                self.moved(g.inst[uid], before)
            return r
        g._move = _move

        orig_shuffle = g.shuffle

        def _shuffle(i):
            r = orig_shuffle(i)
            if i in (0, 1):
                for o in (0, 1):
                    for u in [u for u in self.marks[o] if u not in g.inst or g.inst[u].owner == i]:
                        del self.marks[o][u]
            return r
        g.shuffle = _shuffle

        orig_ret = g.return_looked

        def _return_looked(i):
            returned = list(g.p[i].looked) if i in (0, 1) else []
            r = orig_ret(i)
            if self.live() and i in (0, 1):
                o = 1 - i
                for u in returned:
                    ins = g.inst.get(u)
                    if ins is not None and ins.owner == i and ins.zone == "deck":
                        if not self.visible(o, ins) and self.marks[o].get(u, {}).get("kind") != "hand":
                            self.marks[o][u] = {"kind": "looked", "from": FROM_MARK["deck"], "turn": g.turn}
            return r
        g.return_looked = _return_looked

    def live(self):
        return self.g.turn >= 1                # aibridge.c: nothing before turn 1 (setup, opening hands, mulligans)

    def visible(self, o, ins, zone=None, pos=None):
        zone = ins.zone if zone is None else zone
        pos = ins.pos if pos is None else pos
        if zone is None:
            return False
        if ins.owner == o:
            return zone != "deck"              # own deck: only cards looked at (not modelled)
        if zone in HIDDEN:
            return False
        if (zone == "circle" and pos == "VC" or zone == "bind") and ins.face_down:
            return False
        return True

    def visible_all(self, ins):
        return tuple(self.visible(o, ins) for o in (0, 1))

    def put(self, o, ins, how):
        self.notes[o][ins.uid] = {"id": ins.cid, "side": ins.owner, "zone": self.epos(ins), "pos": -1, "sure": True,
                                  "how": how, "turn": self.g.turn}

    @staticmethod
    def epos(ins):
        from .lua_ai import CIRC_POS, ZONE_POS
        return CIRC_POS.get(ins.pos, 0) if ins.zone == "circle" else ZONE_POS.get(ins.zone, 0)

    def smear(self, o, side, zone_pos):
        for n in self.notes[o].values():
            if n["side"] == side and n["zone"] == zone_pos:
                n["sure"] = False

    def moved(self, ins, before):
        if not self.live():
            return
        pzone, ppos, pvis = before
        from .lua_ai import CIRC_POS, ZONE_POS
        ppos_e = CIRC_POS.get(ppos, 0) if pzone == "circle" else ZONE_POS.get(pzone, 0)
        for o in (0, 1):
            if self.visible(o, ins):
                self.put(o, ins, 5 if ins.owner == o else 1)
            elif pvis[o]:
                self.put(o, ins, 4)                                        # watched it go there
            elif pzone is not None:
                self.smear(o, ins.owner, ppos_e)                           # some hidden card left that zone
        self.last[ins.uid] = (ins.zone, ins.owner)

    def scan(self, o):
        """The backstop at each Notes: what `o` sees now; hidden moves that skipped _move (draws) smear."""
        if not self.live():
            return
        for uid, ins in self.g.inst.items():
            if ins.zone is None:
                continue
            prev = self.last.get(uid)
            if prev is not None and prev[0] != ins.zone and not self.visible(o, ins):
                n = self.notes[o].get(uid)
                if n is not None and n["zone"] != self.epos(ins):
                    from .lua_ai import ZONE_POS
                    self.smear(o, ins.owner, ZONE_POS.get(prev[0], 0))
            self.last[uid] = (ins.zone, ins.owner)
            if self.visible(o, ins):
                n = self.notes[o].get(uid)
                if not (n and n["id"] == ins.cid and n["zone"] == self.epos(ins) and n["sure"]):
                    self.put(o, ins, 5 if ins.owner == o else 1)

    def _mark_move(self, uid, ins, req_zone, before):
        """Mirror aibridge.c v10.6.300 deck marks: owner puts an unknown card onto top or bottom of own deck."""
        if not self.live():
            return
        pre_zone, _ppos, pvis = before
        for o in (0, 1):
            self.marks[o].pop(uid, None)
        if uid not in self.g.inst or ins.zone != "deck" or pre_zone not in FROM_MARK:
            return
        side = ins.owner
        if side not in (0, 1):
            return
        o = 1 - side
        if self.visible(o, ins) or pvis[o]:
            return
        front = req_zone != "deck_bottom"
        kind = "bottom" if not front else ("hand" if pre_zone == "hand" else "kept")
        self.marks[o][uid] = {"kind": kind, "from": FROM_MARK[pre_zone], "turn": self.g.turn}

    def deck_marks(self, observer, rel_side=1):
        """Deck marks `observer` holds on `rel_side`'s deck (0 = self, 1 = opp), top first (pos 0 = top)."""
        if observer not in (0, 1) or rel_side != 1:
            return []
        owner = 1 - observer
        deck = self.g.p[owner].deck
        idx_of = {u: len(deck) - 1 - idx for idx, u in enumerate(deck)}
        out = []
        for u, m in list(self.marks[observer].items()):
            ins = self.g.inst.get(u)
            if ins is None or ins.owner != owner or ins.zone != "deck" or u not in idx_of:
                del self.marks[observer][u]
                continue
            out.append({"pos": idx_of[u], "how": m["kind"], "from": m["from"], "turn": m["turn"]})
        out.sort(key=lambda x: x["pos"])
        return out

    def listing(self, o):
        self.scan(o)
        g = self.g
        return [{"owner": g.inst[u].owner if u in g.inst else n["side"], "uid": u, "id": n["id"], "side": n["side"],
                 "zone": n["zone"], "pos": n["pos"], "sure": n["sure"], "how": HOW.get(n["how"], "?"), "turn": n["turn"]}
                for u, n in sorted(self.notes[o].items())]


def notebook(g):
    nb = getattr(g, "_fan_notebook", None)
    if nb is None:
        nb = g._fan_notebook = Notebook(g)
    return nb


def fan_table(player):
    """The `Fan` functions for one LuaAIPlayer (player.g / player.me / player.host set)."""
    L = player.L
    mem = player.fan_mem
    card_cache = {}

    def get(key=None, *a):
        if not isinstance(key, (str, int, float)) or isinstance(key, bool):
            return None
        return mem.get(_num_text(key) if not isinstance(key, str) else key)

    def set_(key=None, val=None, *a):
        if not isinstance(key, (str, int, float)) or isinstance(key, bool):
            return False
        k = _num_text(key) if not isinstance(key, str) else key
        if len(k.encode()) >= 256:
            return False
        if val is None:
            mem.pop(k, None)
            return True
        if isinstance(val, bool) or not isinstance(val, (str, int, float)):
            return False
        v = _num_text(val) if not isinstance(val, str) else val
        size = sum(len(x.encode()) + len(y.encode()) for x, y in mem.items() if x != k) + len(k.encode()) + len(v.encode())
        if size > MEM_BYTES or (k not in mem and len(mem) >= MEM_KEYS):
            return False
        mem[k] = v
        return True

    def card(cid=None, *a):
        if not isinstance(cid, (int, float)) or isinstance(cid, bool) or cid != int(cid):
            return None
        cid = int(cid)
        if cid not in card_cache:
            d = card_dict(cid)
            card_cache[cid] = None if d is None else d
        d = card_cache[cid]
        return None if d is None else to_lua(L, d)                 # a fresh table per call, as fan_card

    def self_(*a):
        return to_lua(L, {"auto": False, "trial": False, "slot": player.me, "ai": player.ai_no, "fight": 1,
                          "decisions": player.fan_decisions})

    def random_(n=None, *a):
        if not isinstance(n, (int, float)) or isinstance(n, bool) or n != int(n) or not 1 <= n <= 0x7FFFFFFF:
            return None
        return player.rng.randint(1, int(n))

    def log(*a):
        player.fan_log.append(" ".join("nil" if x is None else str(x) for x in a))
        del player.fan_log[:-200]

    def can_use(side=None, zone=None, index=None, ability=None, costs=True, step=0, *a):
        return player.host.fan_can_use(side, zone, index, ability, costs, step)

    def notes(*a):
        return to_lua(L, notebook(player.g).listing(player.me))

    def deck_marks(rel=1, *a):
        if isinstance(rel, bool) or not isinstance(rel, (int, float)) or rel != int(rel):
            return to_lua(L, [])
        rel_i = int(rel)
        if rel_i not in (0, 1):
            return to_lua(L, [])
        return to_lua(L, notebook(player.g).deck_marks(player.me, rel_i))

    return {"Version": lambda *a: ENGINE_VERSION, "Log": log, "Get": get, "Set": set_, "Card": card, "Self": self_,
            "Notes": notes, "DeckMarks": deck_marks, "CanUse": can_use, "Random": random_}
