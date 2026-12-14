"""Card and deck data for vgsim, read from the game (never written).

Sources, in the order the mod loader stacks them:
  - retail card master + English names/text: cpu_deck_check.load_pool() (archive via donor_modtool)
  - mod cards that are on: modloader/cache/runtime/card_registry.bin (same 172-byte master rows)
  - ability rows (7144 B, layout in donor_modtool/abilities.py): every retail
    table/fight/card_ability/{standard,vintage}/*.tbb, then the donor's retail additions /
    replacements, then the mods' runtime/ability_rows.bin. A later row with the same
    (card id, ability index) replaces the earlier one.
  - decks: deck_recipe_{standard,vintage}.tbb from modloader/cache/overrides (the live tables,
    with Updated_Fighters' recipes), else mods/shared/resources.

Everything is cached in cache/carddb.pkl; `python -m vgsim build-db` (or a missing cache) rebuilds it.
Card fields come from the master row (offsets per vgdd2-data-formats + cpu_deck_check.row_card).

Mods that are built but not installed (BT16, 2026-11-07: checked in vgsim before it goes into the game):
VGSIM_EXTRA_MODS=vintage_bt16[,other] stacks each mods/<id>/compiled/card_rows.bin + ability_rows.bin, its data/cards.json
names, data/abilities.json texts and mod.json name parts on top of the live cache, in its own cache file
cache/carddb_<ids>.pkl (the plain cache is never touched).
"""
from __future__ import annotations

import json
import os
import pickle
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]                       # Modding Stuff
GAME = WORK.parent                           # I:\Dear Days 2 Modded
TEST_MODS = WORK / "output" / "test_mods"    # mods built for vgsim only (2026-11-13): outside mods/, so no install picks them up
# 2026-12-02 cut-over (migration lead "flip now"): the ModLoader folders mods/ + modloader/ moved into Modding Stuff
MODS_ROOT = WORK / "source" / "mods"          # was GAME / "mods" (same shape)
LOADER_CACHE = WORK / "source" / "loader_cache_frozen"   # was GAME / "modloader" / "cache" (frozen copy)
ENGINE_SRC = WORK / "engine" / "src"          # was mods/shared/native/donor_bt10_111 (our engine source)
LOADER_REF = WORK / "engine" / "loader_ref"   # was modloader/native (dd2_modloader.cpp, card_text_markup.h, ...)
EXTRA_MODS = tuple(m.strip() for m in os.environ.get("VGSIM_EXTRA_MODS", "").replace(";", ",").split(",") if m.strip())
# VGSIM_POOL=super: the DD2 Super mod's own card pool (its archive only, no mods; ids are ITS ids), own cache file
POOL = os.environ.get("VGSIM_POOL", "").strip().lower()
SUPER_GAME = Path(os.environ.get("VGSIM_SUPER_GAME", r"F:\DD2 Super mod"))
# VGSIM_POOL=author (2026-11-18, author-way step 4): the author's package + our tester pack AS INSTALLED in his game folder,
# read from its archive like the Super pool (his ids). shortcut: a spec fix shows only after a reinstall; upgrade = overlay
# check_addon_build.py's one-card output (mod format, _extra_mod_cards) on top
AUTHOR_GAME = Path(os.environ.get("VGSIM_AUTHOR_GAME", r"I:\Dear Days 2 Author"))
PREFER_TEST = tuple(m.strip() for m in os.environ.get("VGSIM_PREFER_TEST_MODS", "").replace(";", ",").split(",") if m.strip())
_EXTRA_KEY = "_".join(EXTRA_MODS) + ("_T_" + "_".join(PREFER_TEST) if PREFER_TEST and EXTRA_MODS else "")
if len(_EXTRA_KEY) > 120:                    # 2026-11-17: 16 G overlay mods passed the Windows path limit
    import hashlib
    _EXTRA_KEY = f"{len(EXTRA_MODS)}mods_" + hashlib.sha1(_EXTRA_KEY.encode()).hexdigest()[:16]
CACHE = HERE / "cache" / ("carddb_super.pkl" if POOL == "super" else "carddb_author.pkl" if POOL == "author" else
                          "carddb_" + _EXTRA_KEY + ".pkl" if EXTRA_MODS else "carddb.pkl")
RUNTIME = LOADER_CACHE / "runtime"
RUNS = HERE / "runs" / "author" if POOL == "author" else HERE / "runs"   # run outputs: author mode never overwrites ours
def mod_dir(m):
    """mods/<m>, or output/test_mods/<m> for a mod built for vgsim only (not installed, kept out of mods/);
    VGSIM_PREFER_TEST_MODS=<m>[,..] (2026-11-22, checker-4) takes output/test_mods/<m> even when mods/<m> is installed"""
    if (m in PREFER_TEST or POOL == "author") and (TEST_MODS / m).exists():   # author pool: the built sets live in test_mods
        return TEST_MODS / m
    p = MODS_ROOT / m
    return p if p.exists() or not (TEST_MODS / m).exists() else TEST_MODS / m


def mod_dirs():
    """every installed-style mod folder, plus the test-only ones named in VGSIM_EXTRA_MODS"""
    out = sorted(p for p in MODS_ROOT.iterdir() if p.is_dir())
    out = [TEST_MODS / p.name if p.name in PREFER_TEST and (TEST_MODS / p.name).exists() else p for p in out]
    return out + [TEST_MODS / m for m in EXTRA_MODS if not (MODS_ROOT / m).exists() and (TEST_MODS / m).exists()]


test_part_jp = {}                             # test mods (output/test_mods): part id -> their mod.json Japanese spelling
mod_jp_names = {}                             # overlay mods (VGSIM_EXTRA_MODS): card id -> Japanese name, for has_name_part
RECIPE_DIRS = (LOADER_CACHE / "overrides" / "table" / "common" / "deck_recipe",
               MODS_ROOT / "shared" / "resources" / "table" / "common" / "deck_recipe")
ROW = 7144
CACHE_VERSION = 14

STANDARD, VINTAGE = 1, 2
REG_NAME = {STANDARD: "standard", VINTAGE: "vintage"}
# card types (master +0x3C)
T_UNIT, T_TRIGGER, T_ORDER, T_BLITZ, T_SET_ORDER, T_BASE_ORDER, T_G = 1, 2, 4, 7, 8, 16, 22
# master type -> (base type, unit kind, sub kind, order category): the exe's 40-row table 0x1406ad960, read by
# 0x140048bf0 (+4) / 0x140048cf0 (+8) / 0x140048d50 (+0xC, orders only) and copied to the live card +0 / +4 / +8 by
# 0x140119600. Unit kind 1 unit, 2 order (filter 10, card_unit_kind_is); an order's sub kind is its order kind (filter 5
# = criterion 11: 1 normal, 2 blitz, 3 set) and its category is filter 6 (criterion 0xC): 1 Prison, 2 World, 3 ?,
# 4 Gem, 5 Song, 6 Meteorite, 7 Arms, 8 Fox Art, 9 Research, 10 Base, 11 Magazine, 12 Cannonball, 13 Cursed Play,
# 14 Product, 15 Maelstrom, 16 Calamity, 17 Strategy, 18 Smithy, 19 Arena, 20 Ultimate Skill, 21 Codex, 22 Tiding,
# 23 Sound System, 24 Lunarite, 25 Blessing (names from the cards' texts).
TYPE_TABLE = {
    0: (0, 0, 0, 0), 1: (1, 1, 1, 0), 2: (2, 1, 2, 0), 3: (3, 1, 3, 0), 4: (4, 2, 1, 0), 5: (4, 2, 1, 4),
    6: (4, 2, 1, 7), 7: (7, 2, 2, 0), 8: (8, 2, 3, 0), 9: (8, 2, 3, 1), 10: (8, 2, 3, 2), 11: (8, 2, 3, 5),
    12: (8, 2, 3, 6), 13: (8, 2, 3, 3), 14: (7, 2, 2, 8), 15: (8, 2, 3, 9), 16: (8, 2, 3, 10), 17: (4, 2, 1, 11),
    18: (7, 2, 2, 13), 19: (8, 2, 3, 12), 20: (4, 2, 1, 13), 21: (8, 2, 3, 14), 22: (22, 1, 4, 0), 23: (23, 4, 0, 0),
    24: (4, 2, 1, 8), 25: (8, 2, 3, 15), 26: (4, 2, 1, 16), 27: (8, 2, 3, 17), 28: (28, 0, 0, 0), 29: (29, 6, 0, 0),
    30: (7, 2, 2, 16), 31: (31, 2, 3, 0), 32: (8, 2, 3, 18), 33: (8, 2, 3, 19), 34: (4, 2, 1, 20), 35: (4, 2, 1, 21),
    36: (8, 2, 3, 22), 37: (8, 2, 3, 23), 38: (4, 2, 1, 24), 39: (4, 2, 1, 25),
}
ORDER_CATEGORY = {t: r[3] for t, r in TYPE_TABLE.items() if r[1] == 2 and r[3]}
ORDER_TYPES = tuple(t for t, r in TYPE_TABLE.items() if r[1] == 2)
# skill icon (+0x3E)
SK_BOOST, SK_INTERCEPT, SK_TWIN, SK_TRIPLE = 1, 2, 3, 4
# trigger type (+0x42); over = trigger power >= 100,000,000 (cpu_deck_check)
TR_CRIT, TR_DRAW, TR_FRONT, TR_HEAL, TR_OVER, TR_STAND = 1, 2, 3, 4, 5, 6
TRIGGER_NAMES = {TR_CRIT: "critical", TR_DRAW: "draw", TR_FRONT: "front", TR_HEAL: "heal", TR_OVER: "over",
                 TR_STAND: "stand"}
OVER_POWER = 100_000_000


@dataclass
class Ability:
    """One decoded ability row (only the fields vgsim reads; raw bytes kept for milestone 2)."""
    index: int
    kind: int                     # 1 CONT 2 AUTO 3 ACT 4 order 5 trigger 0 hidden helper 8 stride
    circles: tuple
    keyword: int
    active_kind: int
    active_value: int
    flags: int
    events: tuple                 # trigger events (full u32: high half = grade compare)
    steps: list                   # [{conditions: [(kind, zone, count, compare)],
                                  #   costs: [(type, amount, filter, filter_value)],
                                  #   selects: [(zone, number)], effects: [(action, target, amount, duration)]}]
    source: str                   # retail / donor-add / donor-replace / mod / hardcoded
    raw: bytes = field(repr=False, default=b"")
    hard: object = field(repr=False, default=None, compare=False)   # hardcoded.py: run(g, frame) instead of rows
    hdr: dict = field(repr=False, default_factory=dict)     # every named header field (donor abilities.HEADER)
    trig: list = field(repr=False, default_factory=list)    # [{join card scope index event grade filters ...}]
    st: list = field(repr=False, default_factory=list)      # steps with every named entry field:
    #                               [{"conditions": [{field: value}], "costs": [...], "selects": [...], "effects": [...]}]


@dataclass
class Card:
    id: int
    code: str
    name: str
    reg: int
    nation: int
    clan: int
    type: int
    grade: int
    skill: int
    persona: int
    trigger: int
    trigger_power: int
    power: int
    shield: int
    para_kinds: tuple
    limit: int
    text: str
    mod: bool
    abilities: list = field(default_factory=list)
    jp_name: str = ""
    m6c: int = 0                  # master +0x6C (condition 99 -> 0x1402777d0: the byte is not 0)
    races: tuple = ()             # master +0x30 / +0x34 / +0x38: up to three races (filter 7, criterion 7 -> 0x140049270)

    @property
    def category(self):
        """Order category (filter 6 = criterion 0xC: the live card +8 of an order, from TYPE_TABLE)."""
        return ORDER_CATEGORY.get(self.type, 0)

    @property
    def order_kind(self):
        """Order kind (filter 5 = criterion 11, the live card +4): 1 normal, 2 blitz, 3 set; 0 for a non-order."""
        r = TYPE_TABLE.get(self.type)
        return r[2] if r and r[1] == 2 else 0

    @property
    def is_trigger(self):
        return self.type == T_TRIGGER

    @property
    def trigger_kind(self):
        if self.type != T_TRIGGER and not (self.type == 4 and self.trigger):   # a normal order with a trigger icon
            return 0                                     # checks as a trigger in the game
        return TR_OVER if self.trigger_power >= OVER_POWER else self.trigger

    @property
    def is_order(self):
        return self.type in ORDER_TYPES

    @property
    def is_unit(self):
        return self.type in (T_UNIT, T_TRIGGER)

    @property
    def drive(self):
        return {SK_TWIN: 2, SK_TRIPLE: 3}.get(self.skill, 1)

    @property
    def sentinel(self):
        return any(a.keyword == 1 for a in self.abilities)      # the "{CONT}:Sentinel" keyword row

    def short(self):
        return f"{self.name} [{self.code} G{self.grade}]"


def _decode_ability(row, source, ab):
    g = lambda p: ab.get(row, p)
    ntrig = max(0, min(3, g("triggers[0].join")))
    events = tuple(struct.unpack_from("<I", row, ab.field_offset(f"triggers[{t}].event"))[0] for t in range(max(ntrig, 1))
                   if struct.unpack_from("<I", row, ab.field_offset(f"triggers[{t}].event"))[0])
    circles = []
    for off in (0x10, 0x14):
        lo, hi = struct.unpack_from("<HH", row, off)
        circles += [c for c in (lo, hi) if c]
    steps = []
    for k in range(min(5, max(0, g("steps")))):
        s = {"conditions": [], "costs": [], "selects": [], "effects": []}
        for i in range(min(3, max(0, g(f"steps[{k}].conditions_count")))):
            p = f"steps[{k}].conditions[{i}]."
            s["conditions"].append((g(p + "kind"), g(p + "zone"), g(p + "count"), g(p + "count_compare")))
        for i in range(min(3, max(0, g(f"steps[{k}].costs_count")))):
            p = f"steps[{k}].costs[{i}]."
            v = g(p + "cost") & 0xFFFFFFFF
            s["costs"].append((v & 0xFFFF, v >> 16, g(p + "filter"), g(p + "filter_value")))
        for i in range(min(3, max(0, g(f"steps[{k}].selects_count")))):
            p = f"steps[{k}].selects[{i}]."
            s["selects"].append((g(p + "zone"), g(p + "number")))
        for i in range(min(3, max(0, g(f"steps[{k}].effects_count")))):
            p = f"steps[{k}].effects[{i}]."
            s["effects"].append((g(p + "action"), g(p + "target"), g(p + "amount"), g(p + "duration")))
        steps.append(s)
    hdr = {f: g(f) for f in ab.HEADER}
    first, size, n, fields = ab.HEADER_ARRAYS["triggers"]
    trig = [{f: struct.unpack_from("<i", row, first + t * size + off)[0] for f, off in fields.items()}
            for t in range(max(ntrig, 1)) if struct.unpack_from("<I", row, first + t * size + fields["event"])[0]]
    st = []
    for k in range(len(steps)):
        d = {}
        for name, (first, size, n, fields) in ab.ARRAYS.items():
            cnt = min(n, max(0, g(f"steps[{k}].{name}_count")))
            base = ab.step_base(k) + first
            d[name] = [{f: struct.unpack_from("<i", row, base + i * size + off)[0] for f, off in fields.items()
                        if off + 4 <= size} for i in range(cnt)]
        st.append(d)
    return Ability(index=g("index"), kind=g("kind"), circles=tuple(circles), keyword=g("keyword") & 0xFFFF,
                   active_kind=g("active_kind"), active_value=g("active_value"), flags=g("flags"), events=events,
                   steps=steps, source=source, raw=bytes(row), hdr=hdr, trig=trig, st=st)


def _ability_rows(arc, modtool):
    rows = {}
    for _path, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            r = bytes(r)
            rows[struct.unpack_from("<II", r, 0)] = (r, "retail")
    for name, src in (("donor_v30_retail_additions.bin", "donor-add"),
                      ("donor_v30_retail_replacements.bin", "donor-replace"),
                      ("ability_rows.bin", "mod")):
        p = RUNTIME / name
        if not p.exists():
            continue
        b = p.read_bytes()
        for k in range(0, len(b) - ROW + 1, ROW):
            r = b[k:k + ROW]
            rows[struct.unpack_from("<II", r, 0)] = (r, src)
    for m in EXTRA_MODS:
        b = (mod_dir(m) / "compiled" / "ability_rows.bin").read_bytes()
        for k in range(0, len(b) - ROW + 1, ROW):
            r = b[k:k + ROW]
            rows[struct.unpack_from("<II", r, 0)] = (r, "mod")
    return rows


def _extra_mod_cards(cdc):
    """(raw master rows, cpu_deck_check cards, {part id: English}) of the EXTRA_MODS."""
    raw, pool, parts = {}, {}, {}
    for m in EXTRA_MODS:
        d = mod_dir(m)
        b = (d / "compiled" / "card_rows.bin").read_bytes()
        names = {c["card_id"]: c for c in json.loads((d / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
        texts = {a["card_id"]: a for a in json.loads((d / "data" / "abilities.json").read_text(encoding="utf-8-sig"))}
        for k in range(0, len(b) - 171, 172):
            r = b[k:k + 172]
            c = cdc.row_card(r, mod="mod")
            c.name = names.get(c.id, {}).get("text", {}).get("en", {}).get("name") or c.code
            mod_jp_names[c.id] = names.get(c.id, {}).get("text", {}).get("jp", {}).get("name") or ""
            c.text = " ".join((texts.get(c.id) or {}).get("printed_text") or [])
            c.set = cdc.MOD_ORDER.get(c.code.split("/")[0], 250)
            raw[c.id], pool[c.id] = r, c
        for pid, v in json.loads((d / "mod.json").read_text(encoding="utf-8-sig")).get("name_parts", {}).items():
            parts[int(pid)] = v["en"]
            if d.parent == TEST_MODS and v.get("jp"):          # a test mod's own part (2026-11-14, user: test sets stay
                test_part_jp[int(pid)] = v["jp"]               # private): spellings never in the shared name_part_mod_jp.h
    return raw, pool, parts


def _row_extra(r):
    """Fields cpu_deck_check.row_card does not read."""
    return dict(skill=r[0x3E], persona=r[0x3F], power=struct.unpack_from("<i", r, 0x48)[0],
                shield=struct.unpack_from("<i", r, 0x4C)[0], para_kinds=tuple(r[0x5C:0x64]),
                m6c=r[0x6C] if len(r) > 0x6C else 0,
                races=tuple(v for v in struct.unpack_from("<3I", r, 0x30) if v))   # filter 7 (0x140049270)


def build_super_db(game=SUPER_GAME, pool="super"):
    """The Super mod's pool (VGSIM_POOL=super): master rows, English / Japanese names and texts, name parts, ability rows
    and CPU deck recipes, all from its data.lpkg. Nothing of ours is stacked on top."""
    sys.path[:0] = [str(WORK / "tools" / "re"), str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
    import tempfile
    import abilities as ab
    import cpu_deck_check as cdc
    import modtool
    import tbb
    modtool.set_home(tempfile.mkdtemp(prefix="vgsim_super_"), str(game))
    arc = modtool.Archive(modtool.APP_DIR)
    text = {lang: tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES[lang]))) for lang in ("en", "jp")}
    cards = {}
    for r in modtool.master_rows(arc):
        r = bytes(r)
        c = cdc.row_card(r)
        en = text["en"].sections[0].get(c.id) if isinstance(text["en"].sections[0], tbb.Mtbl) else None
        body = [ab.plain(s.get(c.id)) for s in text["en"].sections[4:] if isinstance(s, tbb.Mtbl) and s.get(c.id)]
        cards[c.id] = Card(id=c.id, code=c.code, name=ab.plain(en) if en else c.code, reg=c.reg, nation=c.nation,
                           clan=c.clan, type=c.type, grade=c.grade, trigger=c.trigger, trigger_power=c.tpower,
                           limit=c.limit, text=" ".join(body), mod=False, **_row_extra(r))
        jp = text["jp"].sections[0].get(c.id) if isinstance(text["jp"].sections[0], tbb.Mtbl) else None
        if jp:
            cards[c.id].jp_name = ab.plain(jp)
    parts = {}
    for lang in ("en", "jp"):
        sec = text[lang].sections[12]
        for k, txt in enumerate(sec.strings):
            if txt:
                parts.setdefault(sec.first + k, {})[lang] = ab.plain(txt)
    rows = {}
    for _path, e in modtool.ability_tables(arc):
        for r in modtool.load_table(arc, e).sections[0].rows:
            r = bytes(r)
            rows[struct.unpack_from("<II", r, 0)] = r
    for (cid, _idx), r in sorted(rows.items()):
        if cid in cards:
            cards[cid].abilities.append(_decode_ability(r, pool, ab))
    recipes = {}
    for reg in (STANDARD, VINTAGE):
        t = tbb.Tbb(arc.read(arc.by_path(modtool.RECIPE_PATH.format(REG_NAME[reg]))))
        recipes[reg] = {}
        for k, r in enumerate(t.sections[0].rows):
            h = struct.unpack_from("<18H", r, 0)
            recipes[reg][h[0]] = {"header": h, "cards": [struct.unpack_from("<HH", x, 0) for x in t.sections[k + 1].rows],
                                  "source": pool}
    choice_rows = set()                       # fight_ability_select.tbb: an option select (number mode 4) prompts only when
    for r in tbb.Tbb(arc.read(arc.by_path(modtool.CHOICE_TABLE))).sections[0].rows:   # a row names (card or reprint,
        r = bytes(r)                          # ability, step); else no option (vf37 0x1400b0820 -> choice_row_lookup)
        ids = struct.unpack_from("<4I", r, 0)
        ab_no, step = struct.unpack_from("<HH", r, 0x10)
        choice_rows |= {(c, ab_no, step) for c in ids if c}
    db = {"version": CACHE_VERSION, "cards": cards, "recipes": recipes, "name_parts": parts, "pool": pool,
          "choice_rows": choice_rows}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "wb") as f:
        pickle.dump(db, f, protocol=pickle.HIGHEST_PROTOCOL)
    return db


def build_db():
    if POOL == "super":
        return build_super_db()
    if POOL == "author":
        return build_super_db(AUTHOR_GAME, "author")
    sys.path[:0] = [str(WORK / "tools" / "re"), str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
    import abilities as ab
    import cpu_deck_check as cdc
    import modtool
    import tbb
    pool = cdc.load_pool()            # sets modtool home to a temp dir, opens the game archive read-only
    arc = modtool.Archive(modtool.APP_DIR)
    raw = {struct.unpack_from("<I", bytes(r), 0)[0]: bytes(r) for r in modtool.master_rows(arc)}
    b = (RUNTIME / "card_registry.bin").read_bytes()
    _ver, count, stride, ntexts = struct.unpack_from("<4I", b, 4)
    cur = 52
    for _ in range(count):
        r = b[cur:cur + stride]
        raw[struct.unpack_from("<I", r, 0)[0]] = r
        cur += stride
        for _t in range(ntexts):
            size = struct.unpack_from("<I", b, cur)[0]
            cur += 4
            if size != 0xFFFFFFFF:
                cur += size
    extra_raw, extra_pool, extra_parts = _extra_mod_cards(cdc)
    raw.update(extra_raw)
    pool.update(extra_pool)
    cards = {}
    for cid, c in pool.items():
        r = raw.get(cid)
        if r is None:
            continue
        x = _row_extra(r)
        cards[cid] = Card(id=cid, code=c.code, name=c.name, reg=c.reg, nation=c.nation, clan=c.clan, type=c.type,
                          grade=c.grade, trigger=c.trigger, trigger_power=c.tpower, limit=c.limit, text=c.text,
                          mod=bool(c.mod), **x)
    # name parts ('"X" in its card name' filters, card_text column 12): the game matches the Japanese part against
    # Japanese names; vgsim matches the English part against English names and falls back to Japanese (mods' parts
    # 204+ are English only, runtime/name_parts.tsv)
    parts = {}
    for lang in ("en", "jp"):
        t = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES[lang])))
        sec = t.sections[12]
        for k, txt in enumerate(sec.strings):
            if txt:
                parts.setdefault(sec.first + k, {})[lang] = ab.plain(txt)
        if lang == "jp":
            names = t.sections[0]
            for cid, c in cards.items():
                txt = names.get(cid) if isinstance(names, tbb.Mtbl) else None
                if txt:
                    c.jp_name = ab.plain(txt)
    for pid, txt in donor_name_parts().items():            # 184-203: published by the loader (kDonorNameFragments)
        parts.setdefault(pid, {})["en"] = txt
    custom, english = loader_name_parts()
    for pid, txt in custom.items():                        # 0x7F00+: the loader's kCustomNameFragments (DZ-BT09)
        parts.setdefault(pid, {})["en"] = txt
    for pid, txt in english.items():                       # retail parts: the English needle the loader tries on
        parts.setdefault(pid, {})["mod_en"] = txt          # additive cards (retail_fragment_english)
    tsv = RUNTIME / "name_parts.tsv"
    if tsv.exists():
        for line in tsv.read_text(encoding="utf-8-sig").splitlines():
            pid, _, txt = line.partition("	")
            if pid.strip().isdigit() and txt.strip():
                parts.setdefault(int(pid), {})["en"] = txt.strip()
    for pid, txt in extra_parts.items():
        parts.setdefault(pid, {})["en"] = txt
    mod_jp = mod_part_japanese()                           # engine name_part_mod_jp.h: English needle -> Japanese spellings
    test_jp = mod_part_japanese(TEST_MODS / "_test_name_part_mod_jp.h")   # the test sets' private copy (same format)
    for pid, p_ in parts.items():
        if p_.get("en") in mod_jp:
            p_["mod_jp"] = mod_jp[p_["en"]]
        elif pid in test_part_jp:                           # test parts: the private header, else the mod.json spelling
            p_["mod_jp"] = test_jp.get(p_.get("en")) or [test_part_jp[pid]]
    for pid, (jp, _en, _who) in addon_part_text().items():   # the add-on's ONE text per part (its installer, last set wins)
        if pid >= 204 and jp:
            parts.setdefault(pid, {})["addon_jp"] = jp
    for cj in sorted(MODS_ROOT.glob("*/data/cards.json")):      # installed mods: the Japanese names of their cards
        if cj.parent.parent.name in AUTHORS_MODS:
            continue                                          # (their cards match on the English name: see AUTHORS_MODS)
        for c_ in json.loads(cj.read_text(encoding="utf-8-sig")):
            mod_jp_names.setdefault(c_.get("card_id"), (c_.get("text") or {}).get("jp", {}).get("name") or "")
    for cid, jp in mod_jp_names.items():
        if cid in cards and jp:
            cards[cid].jp_name = jp
    for (cid, _idx), (r, src) in sorted(_ability_rows(arc, modtool).items()):
        if cid in cards:
            cards[cid].abilities.append(_decode_ability(r, src, ab))
    recipes = {}
    for reg in (STANDARD, VINTAGE):
        for d in RECIPE_DIRS:
            p = d / f"deck_recipe_{REG_NAME[reg]}.tbb"
            if p.exists():
                recipes[reg] = {rid: {"header": v["header"], "cards": v["cards"], "source": str(p)}
                                for rid, v in cdc.recipes(p).items()}
                break
    db = {"version": CACHE_VERSION, "cards": cards, "recipes": recipes, "name_parts": parts}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "wb") as f:
        pickle.dump(db, f, protocol=pickle.HIGHEST_PROTOCOL)
    return db


_DB = None


DONOR_PARTS = {184: "Nebula Knight", 185: "Skyruler", 186: "Daikaiser", 187: "Sybilt", 188: "Heartluru",
               189: "Corleanis", 190: "Sperod", 191: "Serius", 192: "Jewel Knight", 193: "Liberator",
               194: "Eradicator", 195: "Blastina", 196: "Venatiol", 197: "One Who Arrived at Paradise",
               198: "Nannaclir", 199: "Juicy-Fruity", 200: "Baphormedes", 201: "Demonic Jewel Dragon",
               202: "Noblesserose", 203: "Paradise"}


def donor_name_parts():
    """Name parts 184-203: the loader publishes them from dd2_modloader.cpp kDonorNameFragments (the table is read
    from the loader source when it is there, else this copy of it, 2026-11-04)."""
    src = LOADER_REF / "dd2_modloader.cpp"
    if src.exists():
        import re
        text = src.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"kDonorNameFragments\[\]\s*=\s*\{(.*?)\};", text, re.S)
        if m:
            found = {int(k): v for k, v in re.findall(r'\{\s*(\d+)\s*,\s*u"([^"]*)"\s*\}', m.group(1))}
            if found:
                return found
    return dict(DONOR_PARTS)


def loader_name_parts():
    """({key: needle} of kCustomNameFragments, {retail key: English needle} of kRetailFragmentEnglish +
    retail_fragment_english_all.h): how the loader lets "X" in its card name match an additive card, whose name the
    game only has in English (dd2_modloader.cpp, the name-fragment target filter repair)."""
    import re
    pat = r'\{\s*(0x[0-9A-Fa-f]+|\d+)\s*,\s*u"([^"]*)"\s*\}'
    src = LOADER_REF / "dd2_modloader.cpp"
    custom, english = {}, {}
    if src.exists():
        text = src.read_text(encoding="utf-8", errors="replace")
        for name, out in (("kCustomNameFragments", custom), ("kRetailFragmentEnglish", english)):
            m = re.search(name + r"\[\]\s*=\s*\{(.*?)\n\};", text, re.S)
            if m:
                out.update({int(k, 0): v for k, v in re.findall(pat, m.group(1))})
    hdr = LOADER_REF / "retail_fragment_english_all.h"
    if hdr.exists():
        for k, v in re.findall(pat, hdr.read_text(encoding="utf-8", errors="replace")):
            english.setdefault(int(k, 0), v)
    return custom, english


def nations_with_cards(db, reg=STANDARD):
    """The nations a new deck of `reg` could pick: every nation >= 1 with cards. PRIVATE collab nation selector
    framework (2026-11-14, notes/sets/collab_nation_selector_20261114.md): the retail page lists 1-6 only; the planned
    page (N2, not built) lists these."""
    return sorted({c.nation for c in db["cards"].values() if c.reg == reg and c.nation >= 1})


CLAN_CRAY_ELEMENTAL = 1
ALL_CLANS = frozenset(range(2, 32))


def one_clan_clans(card):
    """engine clanfmt.c cf_card_mask: the clans a card may be in for Vintage One Clan decks. CR 2.2.4: a <<Cray Elemental>>
    (own clan 1) belongs to every clan (2026-11-20 tester report: they were missing from One Clan builders).
    shortcut: the "also belongs to <<X>>" text, Blaster Dark and Reverse exceptions of cf_card_mask are not mirrored; add
    them if vgsim ever checks real One Clan decks with those cards."""
    if card.clan == CLAN_CRAY_ELEMENTAL:
        return ALL_CLANS
    return frozenset({card.clan}) if 2 <= card.clan < 32 else frozenset()


def one_clan_of(cards):
    """engine clanfmt.c cf_cards_clan: the lowest clan every card may be in; 0 = not a One Clan deck."""
    allowed = ALL_CLANS
    for c in cards:
        allowed = allowed & one_clan_clans(c)
    return min(allowed) if cards and allowed else 0


def cache_sources():
    """Every file a plain / overlay cache is built from: the loader runtime (the installed rows, card registry, name
    parts), each installed mod's data/cards.json (Japanese names), and each VGSIM_EXTRA_MODS overlay's compiled rows +
    texts (mods/<m> or output/test_mods/<m>)."""
    out = [RUNTIME / n for n in ("ability_rows.bin", "card_registry.bin", "name_parts.tsv",
                                 "donor_v30_retail_additions.bin", "donor_v30_retail_replacements.bin")]
    out += sorted(MODS_ROOT.glob("*/data/cards.json"))
    for m in EXTRA_MODS:
        d = mod_dir(m)
        out += [d / "compiled" / "ability_rows.bin", d / "compiled" / "card_rows.bin",
                d / "data" / "cards.json", d / "data" / "abilities.json"]
    return out


def load_db(rebuild=False):
    global _DB
    from . import bt16_mirror                   # BT16's engine numbers (delete / Legion events; installed since 2026-11-08)
    bt16_mirror.install()
    if _DB is not None and not rebuild:
        return _DB
    # a cache older than anything it was built from is stale: 2026-11-13 a G-EB01 overlay rebuild went unseen by tests;
    # 2026-11-22 (gfix-checker-4) the plain cache was from 11-18 while the loader runtime / installed mods had changed
    stale = CACHE.exists() and POOL not in ("super", "author") and any(
        p.exists() and p.stat().st_mtime > CACHE.stat().st_mtime for p in cache_sources())
    rt = RUNTIME / "ability_rows.bin"                   # 2026-11-22: the base pool is the LOADER RUNTIME; a mod rebuilt in
    if POOL not in ("super", "author") and rt.exists():   # mods/ after the last loader run is not in it (EB10 0.1.3 Darling)
        newer = [p.parts[-3] for p in MODS_ROOT.glob("*/compiled/ability_rows.bin") if p.stat().st_mtime > rt.stat().st_mtime]
        if newer:
            print(f"vgsim WARNING: loader runtime {rt} is older than mods/{', '.join(sorted(newer))}: the plain pool has their OLD "
                  f"rows (re-run the loader / quick_install, or VGSIM_EXTRA_MODS={','.join(sorted(newer))})", file=sys.stderr)
    if POOL == "author" and CACHE.exists():             # his game reinstalled since the cache was built
        stale = any(p.stat().st_mtime > CACHE.stat().st_mtime for p in (AUTHOR_GAME / "app").glob("data.lpkg*"))
    if not rebuild and CACHE.exists() and not stale:
        with open(CACHE, "rb") as f:
            db = pickle.load(f)
        if db.get("version") == CACHE_VERSION and (POOL not in ("super", "author") or "choice_rows" in db):   # (2026-12-01)
            _DB = _author_overlay(db)
            return _DB
    _DB = _author_overlay(build_db())
    return _DB


def _part_remap():
    """the add-on's name-part moves (make_tester_addon.PART_REMAP: ours -> the numbers it ships, author first)"""
    sys.path[:0] = [str(WORK / "tools" / "addon"), str(WORK / "tools")]
    import make_tester_addon
    return dict(make_tester_addon.PART_REMAP)


def _race_remap():
    """the add-on's G race moves (make_tester_addon.RACE_REMAP, 1.8.42: ours 127-133 -> 129-135 after his 127 / 128)"""
    _part_remap()                                   # same import path
    import make_tester_addon
    return dict(getattr(make_tester_addon, "RACE_REMAP", {}))


def _spec_choices():
    """{card id: {(ability, step)}} of every set spec's "choices" (the add-on installs fight_ability_select rows only from them)"""
    out = {}
    for p in (WORK / "sets").glob("*/cards/**/*.json"):
        try:
            spec = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError):
            continue
        if isinstance(spec, dict) and spec.get("id") and spec.get("choices"):
            out[int(spec["id"])] = {(int(c.get("ability", 0)), int(c.get("step", 0))) for c in spec["choices"]}
    return out


def _author_overlay(db):
    """VGSIM_POOL=author + VGSIM_EXTRA_MODS (2026-12-01, commander: fixes go green on the BUILT sets before an install): the
    output/test_mods/<m> builds replace their cards' master rows, names, texts and ability rows in the author pool AS THE ADD-ON
    WOULD SHIP THEM: name-part filter values (type 2 / 15 / 33, any join half) through make_tester_addon.PART_REMAP, the mod's
    name parts under the shipped numbers (installed texts win), choice rows from the set specs' "choices".
    shortcut: the add-on's Legion heart row and badge shifts are not applied (no rule effect / text only)."""
    if POOL != "author" or not EXTRA_MODS:
        return db
    sys.path[:0] = [str(WORK / "tools" / "re"), str(WORK / "tools"), str(WORK / "tools" / "donor_modtool")]
    import abilities as ab
    import cpu_deck_check as cdc
    remap, rremap = _part_remap(), _race_remap()
    db = dict(db, cards=dict(db["cards"]), name_parts=dict(db["name_parts"]), choice_rows=set(db.get("choice_rows") or ()))
    raw, pool, parts = _extra_mod_cards(cdc)
    rows = {}
    for m in EXTRA_MODS:
        b = (mod_dir(m) / "compiled" / "ability_rows.bin").read_bytes()
        for k in range(0, len(b) - ROW + 1, ROW):
            r = b[k:k + ROW]
            rows.setdefault(struct.unpack_from("<I", r, 0)[0], []).append(r)
    choices = _spec_choices()
    name_types = (2, 15, 33)

    def fix(d):
        for k in list(d):
            if "filter" in k and not k.endswith(("_value", "filters")) and k + "_value" in d:
                m = remap if d[k] & 0xFFFF in name_types else rremap if d[k] & 0xFFFF == 7 else {}   # 7 = race filter
                d[k + "_value"] = m.get(d[k + "_value"], d[k + "_value"])
    for cid, c in pool.items():
        old = db["cards"].get(cid)
        card = Card(id=cid, code=c.code, name=c.name, reg=c.reg, nation=c.nation, clan=c.clan, type=c.type, grade=c.grade,
                    trigger=c.trigger, trigger_power=c.tpower, limit=c.limit, text=c.text, mod=False, **_row_extra(raw[cid]))
        card.jp_name = mod_jp_names.get(cid) or (old.jp_name if old else "")
        card.races = tuple(rremap.get(v, v) for v in card.races)
        for r in sorted(rows.get(cid, []), key=lambda r: struct.unpack_from("<I", r, 4)[0]):
            a = _decode_ability(r, "test_mod", ab)
            for t in a.trig:
                fix(t)
            for st_ in a.st:
                for lst in st_.values():
                    for e in lst:
                        fix(e)
            a.steps = [dict(s_, costs=[(t_, n_, f_, remap.get(v_, v_) if f_ & 0xFFFF in name_types
                                        else rremap.get(v_, v_) if f_ & 0xFFFF == 7 else v_)
                                       for t_, n_, f_, v_ in s_["costs"]]) for s_ in a.steps]
            card.abilities.append(a)
        db["cards"][cid] = card
        db["choice_rows"] = {x for x in db["choice_rows"] if x[0] != cid} | {(cid, a_, s_) for a_, s_ in choices.get(cid, ())}
    for pid, en in parts.items():
        q = remap.get(pid, pid)
        if q not in db["name_parts"]:
            db["name_parts"][q] = {"en": en, **({"jp": test_part_jp[pid]} if pid in test_part_jp else {})}
    print(f"vgsim: author pool + test mods {', '.join(EXTRA_MODS)} ({len(pool)} cards as the add-on ships them)", file=sys.stderr)
    return db


# our loader's recipe id -> the author install's id with the same card list (2026-11-18, DZ-BT12.1.5 + tester pack
# 1.8.12; card ids are the same in both). Not mapped: RP fighters' decks (left out of the pack), standard 700 (two matches)
AUTHOR_RECIPES = {(VINTAGE, o): a for o, a in ((284, 171), (285, 168), (286, 167), (287, 166), (225, 166), (226, 167), (227, 168), (288, 165), (289, 164),
                  (291, 271), (691, 271), (297, 162), (298, 161), (299, 163), (701, 270), (704, 292), (705, 173))}


@dataclass
class Deck:
    """A fight-ready deck: main deck card ids (50), ride deck ids (standard; G1, G2, G3 after the starter), starter."""
    recipe: int
    reg: int
    name: str
    starter: int
    main: list
    ride: list
    ai_file: int
    problems: list


def load_deck(recipe_id, reg, db=None):
    db = db or load_db()
    if POOL == "author" and recipe_id not in db["recipes"][reg]:    # our recipe numbers in tests -> his (same card list)
        recipe_id = AUTHOR_RECIPES.get((reg, recipe_id), recipe_id)
    r = db["recipes"][reg][recipe_id]
    h = r["header"]
    cards = db["cards"]
    main, problems = [], []
    for cid, n in r["cards"]:
        if cid not in cards:
            problems.append(f"unknown card id {cid}")
            continue
        main += [cid] * n
    starter = h[9]
    ride = []
    if reg == STANDARD:
        ride = [c for c in h[10:13] if c]
        ride.sort(key=lambda c: cards[c].grade if c in cards else 9)
    elif starter in main:
        main.remove(starter)          # vintage: the first vanguard comes out of the 50
    else:
        problems.append(f"starter {starter} not in the deck list")
    for c in [starter] + ride:
        if c not in cards:
            problems.append(f"unknown ride card id {c}")
    key = cards.get(h[3])
    name = f"{recipe_id} {key.name if key else '?'} ({REG_NAME[reg]})"
    return Deck(recipe=recipe_id, reg=reg, name=name, starter=starter, main=main, ride=ride, ai_file=h[14],
                problems=problems)


def addon_part_text():
    """{part: (jp, en, who)} as the tester add-on installs it: mod_pipeline/check_name_parts.addon_part_text (one rule for both)."""
    sys.path.insert(0, str(WORK / "tools" / "mod_pipeline"))
    from check_name_parts import addon_part_text as f
    return f()[0]


def mod_part_japanese(h=None):
    """{English needle: [Japanese text]} of the engine's name_part_mod_jp.h (name_parts_en.c tries every entry)."""
    import re
    h = h or ENGINE_SRC / "name_part_mod_jp.h"
    if not h.exists():
        return {}
    un = lambda s: re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s).replace('\\"', '"')   # noqa: E731
    out = {}
    for a, b in re.findall(r'\{L"((?:[^"\\]|\\.)*)", L"((?:[^"\\]|\\.)*)"\}', h.read_text(encoding="utf-8")):
        out.setdefault(un(a), []).append(un(b))
    return out


_ACCIDENTS = None


def by_accident(needle, name):
    """Engine 10.6.134 (name_parts_en.c part_by_accident): the English name holds the part's text only inside the texts
    name_part_not.h lists for it ("Stark" in "Starker Wind"), so it is no match."""
    global _ACCIDENTS
    if _ACCIDENTS is None:
        import re
        hs = (ENGINE_SRC / "name_part_not.h",
              TEST_MODS / "_test_name_part_not.h")                       # + the test sets' private lines
        _ACCIDENTS = [m for h in hs if h.exists() for m in re.findall(r'\{L"([^"]+)", L"([^"]+)"\}', h.read_text(encoding="utf-8"))]
    hit = False
    for part, text in _ACCIDENTS:
        if part == needle and text in name:
            name, hit = name.replace(text, "\x01" * len(text)), True
    return hit and needle not in name


# The donor author's sets. User test in the game, 2026-11-10: Nannaclir (DZ-BT10/013) with three "One Who Arrived at
# Paradise" rear-guards turned Stray Garden on, although those cards carry Japanese names and part 197 is not in
# name_part_mod_jp.h. So for these sets, and for the loader's own English parts 184-203, the game matches the English
# name; the Japanese-name rule below stays for our other mods (the testers' report it came from).
AUTHORS_MODS = {"dzbt09", "dzbt10", "dzbt11", "dzlbt02"}


def has_name_part(card, part, parts, accidents=True):
    """'"X" in its card name' (filter 2). Retail cards: the game compares the Japanese part with the Japanese name
    (English only where a part has no Japanese text). Mod cards have only an English name in the game, so the loader
    tries its own needle: the mods' parts (184+) and, for a retail part, the English text it lists for that key; a
    retail part without one never matches a mod card."""
    p = parts.get(part)
    if not p:
        return False
    if "|" in (p.get("en") or ""):   # engine 10.6.147 nameany.c (donor DZ-LBT02.3.1, Fern): "A|B|C" = contains any of them
        ens, jps = p["en"].split("|"), (p.get("jp") or "").split("|")
        jps = jps if len(jps) == len(ens) else [""] * len(ens)
        return any(has_name_part(card, part, {part: {"en": e, "jp": j}}, accidents=False)   # the engine looks the WHOLE needle up
                   for e, j in zip(ens, jps) if e)                                   # in name_part_not.h: no entry
    if card.mod:
        jp_name = getattr(card, "jp_name", "") or ""
        en_ = (p.get("mod_en") or p.get("en")) if part < 184 else p.get("en")
        if accidents and en_ and by_accident(en_, card.name):
            return False
        if 184 <= part <= 203 and p.get("en") and p["en"] in card.name:   # the loader's donor parts: English needles
            return True                                                    # (see AUTHORS_MODS)
        if jp_name and jp_name != card.name:
            # A mod card with a Japanese name (2026-11-10, testers: Deletor / Seeker / Bluish Flame never matched): the game's
            # compare reads that Japanese name, so the English needle of a mod part only matches through the engine's table
            # name_part_mod_jp.h (English needle -> Japanese text); a part that is not in it matches nothing.
            if part < 184:                                 # a retail part: the Japanese text in the Japanese name (author's
                en = p.get("mod_en") or p.get("en")        # installer) AND, in this game's ModLoader (English names), its
                return bool(p.get("jp") and p["jp"] in jp_name) and                     bool(en and en in card.name or any(s in card.name for s in p.get("mod_jp", ())))   # English text / a spelling
            # ... and this game's ModLoader registers only the English name (user 2026-11-10: "Raizer" never matched
            # "Phoenixraizer"), where the needle or one of the table's spellings must be in it, case sensitive. Both
            # installs (author's installer = Japanese names, ModLoader = English) must say yes.
            # 2026-11-11: the add-on has no engine table; its installer writes ONE Japanese text per part, the last set's
            # (1.6.3: EB10 / FC02 wrote 406 = デリーター over BT16's 根絶者, so no Deletor matched there while vgsim said yes).
            spellings = p.get("mod_jp", ())
            addon = (p["addon_jp"] in jp_name) if p.get("addon_jp") else any(jp in jp_name for jp in spellings)
            return addon and                 (bool(p.get("en")) and p["en"] in card.name or any(s in card.name for s in spellings))
        needle = p.get("mod_en") if part < 184 else p.get("en")
        return bool(needle and needle in card.name)
    if p.get("jp") and card.jp_name:
        return p["jp"] in card.jp_name
    return bool(p.get("en") and p["en"] in card.name)
