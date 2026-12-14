"""Updated_Fighters mod: second VERSIONS of CPU fighters with overhauled decks and AI (user, 2026-11-06: "make me a mod that
updates all their very hard decks with new ai and decks but if that mod is turned off it returns to normal"; after the first
pass of small swaps: "i wanted them all overhauled", "Taiji's Eva deck needs to stay eva", and "try it with yuki for standard,
her now and her with the new deck and ai changes").

A version is another row of the fighter on the CPU FIGHT list (engine cpuversion.c, v10.6.79): F7 or the VERSION button switches
between the original and the updated version. Each entry of mods/updated_fighters/data/versions.json gives
  - the deck (main 50 + ride deck), checked with tools/re/cpu_deck_check.check (50 cards, 16 triggers, heal / over limits, copy
    limits incl. the ride deck, one nation, regulation); a new recipe id (`recipe`) in the standard table;
  - its own AI number (`ai`, 5000+): fight_ai_NNNN.bla + fight_ai_var_NNNN.bla made from the fighter's retail AI (`ai_base`). The
    retail rules name cards by eCardName = table rows, so the base table keeps its rows; each new card gets a row copied from
    the card it plays like (`alias`) or a same-grade row of the same kind. The AI is wrapped (as ai_debug.py wraps AI 99):
      alias  - Call / CallPosition / MainPhaseUseCardSelect / AbilityCallPosition / Attacker hooks see the aliased card's row
               (e.g. Esmeree placed and called like Ffernbael), ability hooks never (their skills differ);
      gates  - an ability is only used when the condition holds (counter_min = counter blasts left);
      default- a NEW card's call / choice that the retail rules leave at weight 0 (take nothing) gets a score by grade.
    The mod loader serves these files; the engine tells the AI loader they exist (cpu_versions.tsv "ai" lines).
Each entry of `links` makes different CHARACTERS versions of one list entry (user: "2 kai the dd2 one and reverse"; Kai 49 /
Reverse Kai 61 on the vintage list, 2026-11-06): each member's row gets the decks in `slots`, in place if the character has a row
on that list, else appended; a slot is the character's own recipe or {recipe, copy} (another fighter's recipe under this one).
Output: data/recipes.json + data/achievement_rows.json + data/cpu_versions.tsv (read by preset_data.updated_* when the mod is
on), decks/*.txt, resources/lua/fight_ai/*.bla, mod.json resource_overrides, output/reports/updated_fighters.xlsx.
Off = none of it: the game's own CPU list, decks and AI.

python -E -X utf8 make_updated_fighters.py          then quick_install.py --changed updated_fighters (game closed)
"""
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS / "re"), str(TOOLS / "re" / "pylibs")]
import cpu_deck_check as cdc  # noqa: E402
import make_ai_table as ai  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402
import openpyxl  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
import lupa.lua53 as lua53  # noqa: E402

MOD = GAME / "Modding Stuff" / "source" / "mods" / "updated_fighters"
VERSIONS = MOD / "data" / "versions.json"
RECIPES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe" / "deck_recipe_standard.tbb"
VINTAGE = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe" / "deck_recipe_vintage.tbb"
XLSX = WORK / "output" / "reports" / "updated_fighters.xlsx"
NATIONS = {1: "Dragon Empire", 2: "Dark States", 3: "Brandt Gate", 4: "Keter Sanctuary", 5: "Stoicheia", 6: "Lyrical Monasterio"}
SLOTS = {"very_hard": 0, "hard": 1, "normal": 2, "easy": 3}     # CPU list deck columns 7..10
ALIAS_HOOKS = ("Call_Special","CallPosition_Special", "MainPhaseUseCardSelect_Special", "AbilityCallPosition_Special",
               "Attacker_Special")

STUBS = r"""
Enum = function(...) local t = {} for i, n in ipairs({...}) do t[n] = i end return t end
eWentSelect_First = 0
CreatePrisonInDeckCardList = function(t) return t end
Print_FnkBox_Start = function() end
Print_FnkBox_End = function() end
"""

WRAPPER = r'''
local retail, err = load(RETAIL, "=fight_ai_retail", "b")
if not retail then return end
retail()
-- Updated_Fighters (make_updated_fighters.py): this AI started as the fighter's retail AI, whose rules know its retail cards by
-- their table rows (eCardName). ALIAS: a new card is handed to the placement / call / attack rules as the retail card it plays
-- like. GATES: abilities used only when a condition holds. DEFAULT: when an ability of a NEW card (or one offering a NEW card)
-- leaves every offered card at weight 0 ("take nothing"), the cards get a score by grade (3: 12, 2: 9, 1: 6, other 0: 3,
-- trigger 1, sentinel 0); a choice that is not one of this deck's cards (the opponent's unit) takes its strongest front unit.
local function mine()
  return LuaCard.GetSide(eLuaCard_AbilityPlayer) ~= eSide_Rival
end
local function target_id(targetEnum, targetIdx)
  local ok, id = pcall(LuaCardList.GetCardId, targetIdx, 0)
  if ok and id then return id end
  return DeckCardTbl[targetEnum] and DeckCardTbl[targetEnum].id
end
-- the retail hook runs under pcall: an error on a card it never saw must not stop the CPU's decision
local function protected(original, ...)
  if not original then return {n = 0} end
  local r = table.pack(pcall(original, ...))
  if r[1] then return table.pack(table.unpack(r, 2, r.n)) end
  return {n = 0}
end
for _, name in ipairs(ALIAS_HOOKS) do
  local original = _G[name]
  if type(original) == "function" then
    _G[name] = function(enum, ...)
      return original(ALIAS[enum] or enum, ...)
    end
  end
end
local function gate_ok(id, ability)
  local rule = GATES[id] and GATES[id][ability]
  if not rule then return true end
  local fine, answer = pcall(function()
    if rule.counter_min and Fight.GetCounterNum() < rule.counter_min then return false end
    return true
  end)
  return not fine or answer
end
for _, name in ipairs({"AutoAbility_Special", "StartupAbility_Special"}) do
  local original = _G[name]
  if type(original) == "function" then
    _G[name] = function(cardEnum, cardIdx, abilityIdx, ...)
      local fine, id = pcall(AbilityList.GetCardId, cardIdx)
      if fine and not gate_ok(id, abilityIdx) then
        pcall(AbilityList.SetWeightAbility, cardIdx, 0)
        return false
      end
      return original(cardEnum, cardIdx, abilityIdx, ...)
    end
  end
end
local call_original = AbilityCallCard_Special
AbilityCallCard_Special = function(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  local result = protected(call_original, cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  pcall(function()
    if LuaCardList.GetWeight(targetIdx) ~= 0 or not mine() then return end
    local source = LuaCard.GetCardId(eLuaCard_AbilityPlayer)
    local id = target_id(targetEnum, targetIdx)
    if (NEW[source] or NEW[id]) and (DEFAULT[id] or 0) > 0 then LuaCardList.SetWeight(targetIdx, DEFAULT[id]) end
  end)
  return table.unpack(result, 1, result.n)
end
local target_original = AbilityTarget_Special
AbilityTarget_Special = function(cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  local result = protected(target_original, cardEnum, abilityIdx, targetEnum, targetIdx, ...)
  pcall(function()
    if LuaCardList.GetWeight(targetIdx) ~= 0 or not mine() then return end
    if not NEW[LuaCard.GetCardId(eLuaCard_AbilityPlayer)] then return end
    local score = DEFAULT[target_id(targetEnum, targetIdx)]
    if not score then
      local pos = LuaCardList.GetCurrentPosition(targetIdx)
      score = (Util.IsFrontCircle(pos) and 50 or 1) + math.min(LuaCardList.GetPower(targetIdx) // 1000, 40)
    end
    if score > 0 then LuaCardList.SetWeight(targetIdx, score) end
  end)
  return table.unpack(result, 1, result.n)
end
'''


def lua_table(values: dict) -> str:
    def v(x):
        if isinstance(x, dict):
            return "{" + ", ".join(f"[{k}] = {v(y)}" if isinstance(k, int) else f"{k} = {v(y)}" for k, y in x.items()) + "}"
        if isinstance(x, bool):
            return "true" if x else "false"
        if isinstance(x, str):
            return '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
        if isinstance(x, (list, tuple)):
            return "{" + ", ".join(f'"{y}"' if isinstance(y, str) else str(y) for y in x) + "}"
        return str(x)
    return "{" + ", ".join(f"[{k}] = {v(x)}" for k, x in sorted(values.items())) + "}"


def owners() -> dict:
    out = {}
    for p in (GAME / "Modding Stuff" / "source" / "mods").glob("*/data/cards.json"):
        if (p.parents[1] / "compiled" / "card_rows.bin").exists():
            for c in json.loads(p.read_text(encoding="utf-8-sig")):
                out[c["card_id"]] = p.parents[1].name
    return out


def table_rows(blob: bytes) -> list:
    rt = lua53.LuaRuntime(unpack_returned_tuples=True)
    rt.globals()["blob"] = blob
    rows = rt.execute(STUBS + r"""
assert(load(blob, "var", "b"))()
TableSetInit()
local out = {}
for i = 1, #DeckCardTbl do
  local d, c, u = DeckCardTbl[i], {}, {}
  for j = 1, #ComPrioList[i] do c[j] = ComPrioList[i][j] end
  for j = 1, #UniquePrioList[i] do u[j] = UniquePrioList[i][j] end
  out[i] = {id = d.id, no = d.no, grade = d.grade, prio = d.prio, guardPrio = d.guardPrio, Skl0_prio = d.Skl0_prio,
            Skl1_prio = d.Skl1_prio, Skl2_prio = d.Skl2_prio, Commonflag = d.Commonflag or 0, com = c, unique = u,
            ncom = #ComPrioList, nuni = #UniquePrioList, wcom = #ComPrioList[i], wuni = #UniquePrioList[i]}
end
return out
""")
    out = []
    for i in range(1, len(rows) + 1):
        r = rows[i]
        out.append({k: r[k] for k in ("id", "no", "grade", "prio", "guardPrio", "Skl0_prio", "Skl1_prio", "Skl2_prio",
                                      "Commonflag", "ncom", "nuni", "wcom", "wuni")} |
                   {"com": [r["com"][j] for j in range(1, r["wcom"] + 1)], "unique": [r["unique"][j] for j in range(1, r["wuni"] + 1)]})
    return out


def role(card) -> tuple:
    if card.type == 2:
        return ("trigger", card.trigger)
    if card.type == 1 and re.search(r"\bSentinel\b", card.text):
        return ("sentinel",)
    return ("unit" if card.type == 1 else "other",)


def default_score(card) -> int:
    kind = role(card)[0]
    if kind == "sentinel":
        return 0
    if kind == "trigger":
        return 1
    return {0: 3, 1: 6, 2: 9, 3: 12}.get(card.grade, 13)


def template(new, like, rows, pool):
    """The retail row a new card copies: the card it is aliased to / replaces (same grade), else the middle same-grade row of
    the same kind, else any same-grade row."""
    by_id = {r["id"]: r for r in rows}
    if like is not None and like.id in by_id and like.grade == new.grade:
        return by_id[like.id], like.code
    same = [r for r in rows if r["grade"] == new.grade and r["id"] in pool and role(pool[r["id"]]) == role(new)]
    same = same or [r for r in rows if r["grade"] == new.grade and r["id"] in pool and role(pool[r["id"]])[0] == role(new)[0]]
    same = same or [r for r in rows if r["grade"] == new.grade]
    if not same:
        return None, None
    same.sort(key=lambda r: r["prio"])
    pick = same[len(same) // 2]
    return pick, pick["no"]


def achievement_row(chara, regulation, recipe, slot, base_rows):
    """A copy of the fighter's own row (unlock conditions, rank) with only this version's deck in `slot` (0 = Very Hard)."""
    base = next((r for r in base_rows if struct.unpack_from("<2H", r) == (chara, regulation)), None)
    f = list(struct.unpack("<12H", base[:24])) if base else [chara, regulation] + [0] * 10
    f[7:11] = [0, 0, 0, 0]
    f[7 + slot] = recipe
    return f


def link_members(link, group, table, taken, own, pool, out_recipes, rows_out, tsv, sheet, problems):
    """One `links` entry: every member's CPU list row (deck columns from `slots`) and its "v" line; copied recipes get the
    member's character in the owner fields (4 and 8 = character, 15 = character << 8 | deck number, 16 = DLC << 8 | character)."""
    reg = link["regulation"]
    for m in link["members"]:
        chara, decks, made = m["chara"], [0, 0, 0, 0], 0
        needs = set(m.get("needs", []))
        for slot, spec in m["slots"].items():
            rid = spec if isinstance(spec, int) else spec["recipe"]
            src = table.get(spec if isinstance(spec, int) else spec["copy"])
            if src is None:
                problems.append(f"{m['fighter']}: no recipe {spec} on this regulation's table")
                continue
            if isinstance(spec, int) and src["header"][4] != chara:
                problems.append(f"{m['fighter']}: recipe {rid} belongs to character {src['header'][4]} (use {{recipe, copy}})")
                continue
            if not isinstance(spec, int):
                if rid in taken or str(rid) in out_recipes:
                    problems.append(f"{m['fighter']}: recipe {rid} is taken")
                    continue
                made += 1
                header = list(src["header"])
                header[0], header[4], header[8], header[15] = rid, chara, chara, chara << 8 | made
                header[16] = header[16] & 0xFF00 | chara
                out_recipes[str(rid)] = {"fighter": m["fighter"], "regulation": reg, "header": header,
                                         "cards": [list(c) for c in src["cards"]],
                                         "needs": sorted(needs | {own[c] for c, _ in src["cards"] if c in own})}
                text = [f"# {m['fighter']} ({m['label']} on the {link['name']} entry), recipe {rid} ({slot.replace('_', ' ')}) = recipe "
                        f"{spec['copy']} under character {chara}, AI {header[14]:04d}", f"# Source: {link['source']}"]
                for c, n in sorted(src["cards"], key=lambda x: (pool[x[0]].type == 2, -pool[x[0]].grade, pool[x[0]].name)):
                    text.append(f"{n} {pool[c].code}  # G{pool[c].grade} {pool[c].name}")
                safe = re.sub(r"[^A-Za-z0-9]+", "_", m["fighter"]).strip("_")
                (MOD / "decks" / f"{rid:03d}_{safe}_{m['label'].lower().replace(' ', '_')}.txt").write_text("\n".join(text) + "\n",
                                                                                                         encoding="utf-8")
            resolved = {"cards_resolved": [(pool[c], n) for c, n in src["cards"]], "unknown": []}
            probs, total, trig = cdc.check(resolved, reg)
            if probs:
                problems.append(f"{m['fighter']} recipe {rid}: " + "; ".join(probs))
            decks[SLOTS[slot]] = rid
            needs |= {own[c] for c, _ in src["cards"] if c in own}
            key = pool[src["header"][3]]
            home = Counter(pool[c].nation for c, n in src["cards"] if pool[c].type != 2).most_common(1)[0][0]
            sheet.append(({"fighter": m["fighter"], "label": m["label"], "recipe": rid, "ai": src["header"][14],
                           "source": link["source"], "plan": f"{slot.replace('_', ' ')} deck of the {link['name']} entry"
                                                             + ("" if isinstance(spec, int) else f" (copy of recipe {spec['copy']})")},
                          NATIONS.get(home, home), key.name, total,
                          ", ".join(f"{x} {k}" for k, x in sorted(trig.items())), sorted(needs),
                          [(pool[c], n, n) for c, n in src["cards"]], [], [], []))
        if not any(decks):
            continue
        # own_row: the character's row on this list is changed in place (none: appended), preset_data.updated_achievement_table
        rows_out.append({"own_row": True, "regulation": reg, "fields": [chara, reg, 0, 0, 0, 0, 0, *decks, 0], "needs": sorted(needs)})
        tsv.append(f"v\t{group}\t{reg}\t{chara}\t{next(x for x in decks if x)}\t{m['label']}")
        print(f"{link['name']}: {m['fighter']} ({chara}) as {m['label']}, decks VH/H/N/E {decks}, needs {sorted(needs) or '-'}")


FAN_AI = WORK / "references" / "donor_dzbt12_2_1" / "data" / "packs" / "cpus" / "ai"   # the author's fan AI (DZ-BT12.2.1; 1.7 before 2026-11-21)
AUTHOR_SRC = FAN_AI.parents[3] / "source"
PY313 = WORK / "output" / "addon" / "exe_venv" / "Scripts" / "python.exe"   # the add-on's Python (his installer's 3.13)
_TABLES = {}


def author_tables() -> dict:
    """{{DECKBOOK}} / {{COMBOS}} / {{STUDY_GUARD}} / {{LEARNED}} / {{LEARNED_GUARD}} as their cpus.script_bytes makes them
    (DZ-BT12.1.4 brain.lua), by their own modules learn / deckbook / combos (in his source/ since DZ-BT12.1.7; before that
    .pyc from his install.exe in output/addon/author_pyc) under the add-on's Python 3.13."""
    if not _TABLES:
        import subprocess
        code = ("import json, sys; sys.path[:0] = sys.argv[1:2]; import learn, deckbook, combos; ai = sys.argv[2]; "
                "lj = ai + '/learned.json'; print(json.dumps({'DECKBOOK': deckbook.lua_table(ai + '/deckbook.json'), "
                "'COMBOS': combos.lua_table(lj), 'STUDY_GUARD': learn.study_guard_table(lj), "
                "'LEARNED': learn.lua_table(learn.load(lj)), 'LEARNED_GUARD': learn.guard_table(lj)}))")
        out = subprocess.run([str(PY313), "-E", "-X", "utf8", "-c", code, str(AUTHOR_SRC), str(FAN_AI)],
                             capture_output=True, text=True, encoding="utf-8", check=True)
        _TABLES.update(json.loads(out.stdout))
    return _TABLES


def deck_tables(pool, cards, ride) -> dict:
    """{{DROP_USE}} / {{DROP_CALL}} / {{DROP_COUNTED}} / {{DROP_NAMED}} / {{SOUL_USE}} / {{MY_DECK}} / {{GC_SHIELD}} (2.2.1) of one deck (DZ-BT12.1.7
    brain), by HIS deckread / rankmeta / deckbook on our pool (author_deck_tables.py; cards = [(id, copies)], ride = ids; the
    ride deck counts in the deck as in his spec_decks)."""
    import subprocess
    import tempfile
    deck = {}
    for cid, n in list(cards) + [(r, 1) for r in ride if r]:
        deck[cid] = deck.get(cid, 0) + n
    info = {cid: [pool[cid].code, pool[cid].name, pool[cid].grade, pool[cid].row.hex(), pool[cid].paras]
            for cid in deck if cid in pool}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({"cards": info, "deck": deck, "ride": [r for r in ride if r], "book": str(FAN_AI / "deckbook.json")}, f)
    try:
        out = subprocess.run([str(PY313), "-E", "-X", "utf8", str(HERE / "author_deck_tables.py"), str(AUTHOR_SRC), f.name],
                             capture_output=True, text=True, encoding="utf-8", check=True)
    finally:
        Path(f.name).unlink()
    return json.loads(out.stdout)
OWN_AI = GAME / "Modding Stuff" / "source" / "mods" / "own_cpu_ai" / "resources" / "lua" / "fight_ai"
LIVE_ACH = "table/achievement/achievement.tbb"     # in the play install's archive (cdc.play_read)


def same_character(pool) -> str:
    """The author's cpus.same_character_table on our card names: grade 3+ units that are forms of one character (the first
    word after the last comma, quoted nicknames dropped, 4+ letters), only names two different cards share."""
    names, ids = {}, {}
    for c in pool.values():
        if c.grade < 3 or "," not in (c.name or ""):
            continue
        words = re.sub(r'"[^"]*"', " ", c.name.split(",")[-1]).split()
        if words and len(words[0]) >= 4:
            names.setdefault(words[0].lower(), set()).add(c.name)
            ids.setdefault(words[0].lower(), []).append(c.id)
    groups = sorted(k for k, v in names.items() if len(v) >= 2)
    return "{" + ", ".join(f"[{cid}] = {n + 1}" for n, k in enumerate(groups) for cid in sorted(set(ids[k]))) + "}"


def fan_brain(number: int, base: int, same: str, logic: bytes, extra: dict = None) -> bytes:
    """The author's fan AI (brain.lua + its {{INCLUDE:}} modules, as cpus.script_bytes builds AI 9100) on top of our deck's own
    AI `base` (6000 + recipe, embedded as {{GAME_SCRIPT:logic:N}}), without the learned table and plan, as their Fenelle test."""
    seen = set()

    def expand(body, folder):
        def include(m):
            p = folder / m.group(1).strip()
            if p in seen:
                return f"-- ({m.group(1)} already included)\n"
            seen.add(p)
            return f"-- ==== {m.group(1)} ====\n" + expand(p.read_text(encoding="utf-8"), p.parent)
        return re.sub(r"\{\{INCLUDE:([^}]+)\}\}", include, body)
    text = expand((FAN_AI / "brain.lua").read_text(encoding="utf-8"), FAN_AI)
    # our own AIs (ai_patches) wrap the CURRENT global functions; on the game's rerun before every decision those are the fan
    # AI's last layer, so wrappers piled up (their offline test: the ride decision ran 7 times after 4 runs). Hide that layer.
    anchor = '  local chunk = assert(load(BASE, "=fight_ai_{{BASE}}", "b"))\n'
    if text.count(anchor) != 1:
        raise SystemExit("brain.lua changed: the base script loader anchor is not there once")
    text = text.replace(anchor, anchor + (
        "  for k, f in pairs(_G) do   -- (Tristen's build) our base AIs wrap the current globals: not the fan AI's last layer\n"
        "    if FanBrain_Ours and type(k) == 'string' and k:sub(1, 15) == 'FightLuaUpdate_' and FanBrain_Ours[f] then _G[k] = nil end\n"
        "  end\n"))
    tables = author_tables()             # DZ-BT12.1.4: deck book, combos and players' guard pricing for every fan AI script;
    params = {"AI_NUMBER": number, "BASE": base, "HAND": -1, "HAND_NAME": "random", "WENT": 0, "WENT_NAME": "first",
              "LEVEL": 4, "PERSONALITY": "balanced", "PLAN_KEEP": "{}", "PLAN_DISCARD": "{}", "LEARNED": "{}",
              "LEARNED_GUARD": "{1, 1, 1, 1, 1, 1}", "SAME_CHARACTER": same,
              "DECKBOOK": tables["DECKBOOK"], "COMBOS": tables["COMBOS"], "STUDY_GUARD": tables["STUDY_GUARD"],
              "DECK_KEY": "{}",          # their cpus.deck_key_table fallback ("plays without the reading"): deckread not run here
              "MY_DECK": 0, "DROP_USE": "{}", "DROP_CALL": "{}", "DROP_COUNTED": "{}", "DROP_NAMED": "{}",   # DZ-BT12.1.7:
              "SOUL_USE": "{}",          # his fallbacks; deck_tables() fills them per deck (extra)
              "GC_SHIELD": "{}",         # DZ-BT12.2.1: guardian-circle shields (his fallback = printed shields); deck_tables() fills it
              **(extra or {})}
    for k, v in params.items():
        text = text.replace("{{" + k + "}}", str(v))
    text = text.replace(f"{{{{GAME_SCRIPT:logic:{base}}}}}", '"' + "".join(f"\\{b:03d}" for b in logic) + '"')
    left = re.findall(r"\{\{[A-Z][A-Z0-9_:]*\}\}", text)          # placeholders are CAPITALS (Lua has {{...}} tables)
    if left:
        raise SystemExit(f"fan AI {number}: no value for {sorted(set(left))}")
    rt = lua53.LuaRuntime(encoding=None)                           # compiles as text, and its base loads as bytecode
    rt.globals()[b"src"], rt.globals()[b"base"] = text.encode("utf-8"), logic
    rt.execute(b"assert(load(src, '=fan_ai', 't')); assert(load(base, '=base', 'b'))")
    return text.encode("utf-8")


def fan_ai_versions(entries, table_of, taken, own, pool, out_recipes, rows_out, tsv, resources, lua_dir, group, problems):
    """`fan_ai`: a FAN AI version of a fan fighter = a copy of the fighter's CPU list row whose decks are copies of its decks
    (recipe ids from `recipes`) on the author's fan AI, AI number 9000 + the copy's recipe id (never ending in 3)."""
    if not entries:                   # user 2026-11-21: no FAN AI versions any more (versions.json fan_ai is empty)
        return group
    live = [struct.unpack("<12H", bytes(r)[:24]) for r in tbb.Tbb(cdc.play_read(LIVE_ACH)).sections[1].rows]
    same = same_character(pool)
    for e in entries:
        group += 1
        reg, chara = e["regulation"], e["chara"]
        row = next((list(f) for f in live if f[:2] == (chara, reg)), None)
        if row is None:
            problems.append(f"{e['fighter']}: no CPU list row ({chara}, {reg})")
            continue
        needs = set(e["needs"])
        for k in range(7, 11):
            if not row[k]:
                continue
            src, rid = table_of(reg).get(row[k]), e["recipes"].get(str(row[k]))
            if src is None or rid is None or rid in taken or str(rid) in out_recipes or (9000 + rid) % 10 == 3:
                problems.append(f"{e['fighter']}: deck {row[k]} -> {rid} (no source / no copy id / taken / AI ending in 3)")
                continue
            number, base = 9000 + rid, int(json.loads((GAME / "Modding Stuff" / "source" / "mods" / "own_cpu_ai" / "data" / "own_ai.json")
                                                       .read_text(encoding="utf-8-sig"))["recipes"][str(row[k])])
            header = list(src["header"])
            header[0], header[14] = rid, number
            deck_needs = {own[c] for c, _ in src["cards"] if c in own}
            out_recipes[str(rid)] = {"fighter": e["fighter"], "regulation": reg, "header": header,
                                     "cards": [list(c) for c in src["cards"]], "needs": sorted(needs | deck_needs)}
            needs |= deck_needs
            for name, blob in ((f"fight_ai_{number:04d}.bla",
                                fan_brain(number, base, same, (OWN_AI / f"fight_ai_{base:04d}.bla").read_bytes(),
                                          deck_tables(pool, src["cards"], src["header"][9:13]))),
                               (f"fight_ai_var_{number:04d}.bla", (OWN_AI / f"fight_ai_var_{base:04d}.bla").read_bytes())):
                (lua_dir / name).write_bytes(blob)
                resources[f"lua/fight_ai/{name}"] = f"resources/lua/fight_ai/{name}"
            tsv.append(f"ai\t{number}")
            print(f"{e['fighter']}: recipe {rid} = {row[k]} on fan AI {number} (base {base})")
            row[k] = rid
        rows_out.append({"recipe": next(x for x in row[7:11] if x), "regulation": reg, "fields": row, "needs": sorted(needs)})
        tsv.append(f"v\t{group}\t{reg}\t{chara}\t@\tORIGINAL")
        tsv.append(f"v\t{group}\t{reg}\t{chara}\t{next(x for x in row[7:11] if x)}\t{e['label']}")
    return group


def author_cpus(entries, arc, std, vin, taken, own, pool, card, out_recipes, rows_out, tsv, resources, lua_dir, problems):
    """`author_cpus`: a CPU of the author's own (their data/packs/cpus/*.json, "row": "new"), as their cpus.py builds it: the
    recipe header from the character's own first CPU deck (looks), their deck, their AI script (brain.lua over a game AI),
    a NEW list row (not a version). Standard only (all theirs are, 2026-11-12)."""
    same = same_character(pool)
    for e in entries:
        spec = json.loads((WORK / e["spec"]).read_text(encoding="utf-8"))
        d, a = spec["decks"][0], spec["ai_scripts"][0]
        chara, rid, number = spec["character"], d["id"], d["ai_script"]
        if spec["regulation"] != "standard" or spec.get("row") != "new" or len(spec["decks"]) != 1 or a["number"] != number:
            problems.append(f"{e['spec']}: only one-deck standard 'new' rows on their own AI are handled")
            continue
        if rid in taken or str(rid) in out_recipes:
            problems.append(f"{e['spec']}: recipe {rid} is taken")
            continue
        mine = [h["header"] for t in (std, vin) for _r, h in sorted(t.items()) if h["header"][15] >> 8 == chara]   # (looks only)
        # retail-style first (AI number = character * 100 + n); a fan fighter's CPU decks run our AIs (Misaki 57: 6292, Minerva)
        tpl = next((h for h in mine if h[14] // 100 == chara), mine[0] if mine else None)
        if tpl is None:      # his cpus.py for a fighter with no deck (Shigi 91, DZ-BT12.1.7): DEFAULT_COSMETICS, field 16 = its [0]
            tpl = [0] * 4 + [1, 1, 88, 42, 1] + [0] * 7 + [1, 0]
        cards = [(card(c).id, n) for c, n in d["cards"]]
        ride, cover = [card(c).id for c in d["ride"]], card(d["cover"]).id
        header = [rid, pool[cover].nation, 0, cover, *tpl[4:9], *ride, 0, number, chara << 8, tpl[16], 0]
        needs = sorted({own[c] for c in [c for c, _ in cards] + ride + [cover] if c in own})
        out_recipes[str(rid)] = {"fighter": d.get("name", spec["character"]), "regulation": 1, "header": header,
                                 "cards": [list(c) for c in cards], "needs": needs}
        if spec.get("unlock") != "always":                           # their cpus.row_updates: "always" = unlock fields 0
            problems.append(f"{e['spec']}: unlock {spec.get('unlock')!r} not handled (only \"always\")")
            continue
        rows_out.append({"recipe": rid, "regulation": 1, "fields": [chara, 1, 0, 0, 0, 0, 0, rid, 0, 0, 0, 0], "needs": needs})
        base = a["params"]["BASE"]
        extra = {k: v for k, v in a["params"].items() if k != "BASE"}
        extra.update(deck_tables(pool, cards, ride))                 # DZ-BT12.1.7: drop / soul / own-deck tables
        if a.get("learned", True):                                   # their cpus.script_bytes: "learned" defaults to on
            extra.update({k: author_tables()[k] for k in ("LEARNED", "LEARNED_GUARD")})
        plan = a.get("plan", {})
        ids = {c: card(c).id for c in plan.get("keep", []) + plan.get("discard", [])}
        for key, name in (("keep", "PLAN_KEEP"), ("discard", "PLAN_DISCARD")):
            extra[name] = "{" + ", ".join(f"[{ids[c]}] = true" for c in plan.get(key, [])) + "}"
        logic = arc.read(arc.by_path(f"lua/fight_ai/fight_ai_{base:04d}.bla"))
        var = arc.read(arc.by_path(f"lua/fight_ai/fight_ai_var_{a['var']['copy']:04d}.bla"))
        for name, blob in ((f"fight_ai_{number:04d}.bla", fan_brain(number, base, same, logic, extra)),
                           (f"fight_ai_var_{number:04d}.bla", var)):
            (lua_dir / name).write_bytes(blob)
            resources[f"lua/fight_ai/{name}"] = f"resources/lua/fight_ai/{name}"
        tsv.append(f"ai	{number}")
        print(f"{d.get('name')}: character {chara}, recipe {rid}, AI {number} = their fan AI over game AI {base:04d}, needs {needs}")


def main():
    data_in = json.loads(VERSIONS.read_text(encoding="utf-8"))
    versions = data_in["versions"]
    pool = cdc.load_pool(play=True)            # sets the modtool home; retail sets 1-84 + the mods that are on
    arc = modtool.Archive(modtool.APP_DIR)
    own = owners()
    std, vin = cdc.recipes(RECIPES), cdc.recipes(VINTAGE)
    ach = tbb.Tbb(arc.read(arc.by_path("table/achievement/achievement.tbb")))     # retail rows: unlock data to copy
    by_code = {}
    for c in pool.values():
        by_code.setdefault(c.code, []).append(c)

    def card(code):
        if code not in by_code:
            raise SystemExit(f"unknown card {code}")
        return sorted(by_code[code], key=lambda c: c.mod is not None)[0]

    taken_recipes = set(std) | set(vin)
    out_recipes, rows_out, tsv, resources, sheet, problems = {}, [], [], {}, [], []
    lua_dir = MOD / "resources" / "lua" / "fight_ai"
    lua_dir.mkdir(parents=True, exist_ok=True)
    (MOD / "decks").mkdir(exist_ok=True)
    for old in list((MOD / "decks").glob("*.txt")) + list(lua_dir.glob("*.bla")):
        old.unlink()
    group = 0
    for v in versions:
        group += 1
        rid, number, reg = v["recipe"], v["ai"], v["regulation"]
        if rid in taken_recipes:
            raise SystemExit(f"{v['fighter']}: recipe {rid} is taken in the shared tables")
        base = (std if reg == 1 else vin)[v["base_recipe"]]
        cards = [(card(c).id, n) for c, n in v["deck"]]
        ride = [card(c).id for c in v["ride"]]
        key = card(v["key"]).id
        resolved = {"cards_resolved": [(pool[c], n) for c, n in cards], "unknown": []}
        probs, total, trig = cdc.check(resolved, reg)
        names = Counter()
        for c, n in cards:
            names[pool[c].name] += n
        for c in ride:
            names[pool[c].name] += 1
        limit = {pool[c].name: pool[c].limit or 4 for c in [c for c, _ in cards] + ride}
        probs += [f"{n}x {nm} with the ride deck (max {limit[nm]})" for nm, n in names.items() if n > limit[nm]]
        home = Counter(pool[c].nation for c, n in cards if pool[c].nation and pool[c].type != 2).most_common(1)[0][0]
        probs += [f"ride deck card of another nation: {pool[c].code}" for c in ride if pool[c].nation not in (home, 0)]
        probs += [f"not of this regulation: {pool[c].code}" for c in ride + [key] if pool[c].reg != reg]
        if probs:
            problems.append(f"{v['fighter']}: " + "; ".join(probs))
            continue
        needs = sorted({own[c] for c in [c for c, _ in cards] + ride + [key] if c in own})
        header = list(base["header"])
        header[0], header[3], header[9:13], header[14] = rid, key, ride, number
        out_recipes[str(rid)] = {"fighter": v["fighter"], "regulation": reg, "header": header, "cards": cards, "needs": needs}
        rows_out.append({"recipe": rid, "regulation": reg, "fields": achievement_row(v["chara"], reg, rid, v.get("slot", 0),
                                                                                    ach.sections[1].rows), "needs": needs})
        # "@": the first deck of the fighter's own row on the CPU list the preset uses (preset_data.updated_versions_tsv)
        tsv.append(f"v\t{group}\t{reg}\t{v['chara']}\t@\tORIGINAL")
        tsv.append(f"v\t{group}\t{reg}\t{v['chara']}\t{rid}\t{v['label']}")
        tsv.append(f"ai\t{number}")

        # the AI: the fighter's retail AI + rows for the new cards + the wrapper
        var_retail = arc.read(arc.by_path(f"lua/fight_ai/fight_ai_var_{v['ai_base']:04d}.bla"))
        logic_retail = arc.read(arc.by_path(f"lua/fight_ai/fight_ai_{v['ai_base']:04d}.bla"))
        rows = table_rows(var_retail)
        known = {r["id"]: i + 1 for i, r in enumerate(rows)}                      # card id -> its row (eCardName value)
        alias = {card(a).id: card(b).id for a, b in v.get("alias", {}).items()}
        # a new ride deck card copies the old ride card of its slot (those rows hold the ride values)
        ride_like = {new: old for new, old in zip(ride, base["header"][9:13]) if new != old}
        new_ids = [c for c in dict.fromkeys([c for c, _ in cards] + ride + [key]) if c not in known]
        added, made = [], []
        for cid in new_ids:
            new = pool[cid]
            like = pool.get(alias.get(cid, ride_like.get(cid)))
            t, from_code = template(new, like, rows, pool)
            if t is None:
                (row, com), = ai.rows_for([{"card_id": cid, "card_number": new.code, "grade": new.grade,
                                            "shield": 0 if role(new)[0] == "sentinel" else 5000, "trigger_power": new.tpower}])
                added.append((row, tuple(com)[:rows[0]["wcom"]] + (0,) * max(0, rows[0]["wcom"] - len(com)),
                              (0,) * rows[0]["wuni"]))
                made.append(f"{new.code} default")
                continue
            # the WHOLE rows: their widths follow the retail table (Yuki's UniquePrioList holds 4 values, read by name)
            added.append(((cid, new.code, new.grade, t["prio"], t["guardPrio"], t["Skl0_prio"], t["Skl1_prio"], t["Skl2_prio"],
                           t["Commonflag"], f"Card{cid}"), tuple(t["com"]), tuple(t["unique"])))
            made.append(f"{new.code} like {from_code}")
        var_new = ai.build(var_retail, added)
        check = table_rows(var_new)
        if len(check) != len(rows) + len(added) or [r["id"] for r in check[len(rows):]] != new_ids or \
                check[0]["ncom"] != len(check) or check[0]["nuni"] != len(check) or \
                any(r["wcom"] != rows[0]["wcom"] or r["wuni"] != rows[0]["wuni"] for r in check):
            raise SystemExit(f"{v['fighter']}: AI table {number} did not come out right (row count, ids or row widths)")
        enum_of = {r["id"]: i + 1 for i, r in enumerate(check)}
        alias_enum = {enum_of[a]: enum_of[b] for a, b in alias.items() if a in enum_of and b in enum_of}
        gates = {}
        for gte in v.get("gates", []):
            for k in gte["abilities"]:
                gates.setdefault(card(gte["card"]).id, {})[k] = {"counter_min": gte.get("counter_min", 0)}
        default = {c: default_score(pool[c]) for c in dict.fromkeys([c for c, _ in cards] + ride)}
        literal = "".join(f"\\{b:03d}" for b in logic_retail)            # a decimal escape swallows up to 3 digits, so always 3
        source = (f'local RETAIL = "{literal}"\nlocal NEW = {lua_table({c: True for c in new_ids})}\n'
                  f'local DEFAULT = {lua_table(default)}\nlocal ALIAS = {lua_table(alias_enum)}\n'
                  f'local GATES = {lua_table(gates)}\nlocal ALIAS_HOOKS = {lua_table(dict(enumerate(ALIAS_HOOKS, 1)))}\n' + WRAPPER)
        rt = lua53.LuaRuntime(encoding=None)
        rt.globals()[b"src"] = source.encode()
        logic_new = rt.execute(b"local f = assert(load(src, '=updated_fighters', 't')); return string.dump(f)")
        for name, blob in ((f"fight_ai_var_{number:04d}.bla", var_new), (f"fight_ai_{number:04d}.bla", logic_new)):
            (lua_dir / name).write_bytes(blob)
            resources[f"lua/fight_ai/{name}"] = f"resources/lua/fight_ai/{name}"

        nation = NATIONS.get(home, home)
        text = [f"# {v['fighter']}, {v['label']} version (recipe {rid}, Very Hard slot), {nation}: {pool[key].name} [{pool[key].code}]",
                f"# Source: {v['source']}", f"# Plan: {v['plan']}",
                f"# AI {number:04d} = the fighter's retail AI {v['ai_base']:04d} + {len(new_ids)} new cards: " + ", ".join(made),
                "# Aliases: " + (", ".join(f"{pool[a].name} plays like {pool[b].name}" for a, b in alias.items()) or "none"),
                "# Gates: " + ("; ".join(g["why"] for g in v.get("gates", [])) or "none"),
                "# Needs the card mods: " + (", ".join(needs) or "none (retail cards only)")]
        for c, n in sorted(cards, key=lambda x: (pool[x[0]].type == 2, -pool[x[0]].grade, pool[x[0]].name)):
            kind = f" {cdc.TRIGGER.get(pool[c].trigger, 'trigger')}" if pool[c].type == 2 else ""
            text.append(f"{n} {pool[c].code}  # G{pool[c].grade}{kind} {pool[c].name}")
        for g, c in enumerate(ride):
            text.append(f"0 {pool[c].code}  # ride deck G{g} {pool[c].name}")
        safe = re.sub(r"[^A-Za-z0-9]+", "_", v["fighter"]).strip("_")
        (MOD / "decks" / f"{rid:03d}_{safe}_{v['label'].lower()}.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
        old_cards = dict(base["cards"])
        sheet.append((v, nation, pool[key].name, total, ", ".join(f"{x} {k}" for k, x in sorted(trig.items())), needs,
                      [(pool[c], n, old_cards.get(c, 0)) for c, n in cards], [pool[c] for c in ride], made,
                      [(pool[c], n) for c, n in base["cards"] if c not in dict(cards)]))
        print(f"{v['fighter']}: recipe {rid} ({total} cards, {sum(1 for c, _ in cards if c not in old_cards)} cards not in the "
              f"original), AI {number:04d} = {v['ai_base']:04d} + {len(new_ids)} rows, needs {needs or '-'}")

    for link in data_in.get("links", []):
        group += 1
        link_members(link, group, std if link["regulation"] == 1 else vin, taken_recipes, own, pool, out_recipes, rows_out,
                     tsv, sheet, problems)
    group = fan_ai_versions(data_in.get("fan_ai", []), lambda reg: std if reg == 1 else vin, taken_recipes, own, pool,
                            out_recipes, rows_out, tsv, resources, lua_dir, group, problems)
    author_cpus(data_in.get("author_cpus", []), arc, std, vin, taken_recipes, own, pool, card, out_recipes, rows_out, tsv,
                resources, lua_dir, problems)

    if problems:
        raise SystemExit("versions refused (nothing written):\n  " + "\n  ".join(problems))
    data = MOD / "data"
    (data / "recipes.json").write_text(json.dumps({"about": "make_updated_fighters.py: new recipe rows (18 header fields, cards "
                                                   "[id, count]); preset_data.updated_recipe_tables adds those whose needs are on",
                                                   "recipes": out_recipes}, indent=1) + "\n", encoding="utf-8")
    (data / "achievement_rows.json").write_text(json.dumps({"about": "rows appended to the CPU list (achievement.tbb section 1) "
                                                            "when the mod and the needed card mods are on", "rows": rows_out},
                                                           indent=1) + "\n", encoding="utf-8")
    (data / "cpu_versions.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    info = json.loads((MOD / "mod.json").read_text(encoding="utf-8-sig"))
    info["resource_overrides"] = dict(sorted(resources.items()))
    info["content_counts"]["cpu_decks"] = len(out_recipes)
    info["description"] = ("Second versions of CPU fighters with overhauled decks and their own AI, and linked fighters (Kai / Reverse "
                           "Kai): F7, L1 / R1 or the VERSION button on the CPU FIGHT list switches versions. Off = the game's list, "
                           "decks and AI.")
    (MOD / "mod.json").write_text(json.dumps(info, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    write_xlsx(sheet)
    print(f"{len(out_recipes)} versions, {len(resources)} AI files -> {MOD}; {XLSX}")


def write_xlsx(sheet):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Versions"
    ws.append(["Fighter", "Version", "Recipe", "AI", "Nation", "Key card", "Cards", "Triggers", "Needs mods", "Source", "Plan"])
    for v, nation, key, total, trig, needs, cards, ride, made, gone in sheet:
        ws.append([v["fighter"], v["label"], v["recipe"], v["ai"], nation, key, total, trig, ", ".join(needs), v["source"], v["plan"]])
    wd = wb.create_sheet("Decks")
    wd.append(["Fighter", "Version", "Grade", "Count", "Card", "Code", "In the original deck"])
    for v, nation, key, total, trig, needs, cards, ride, made, gone in sheet:
        for c, n, before in sorted(cards, key=lambda x: (x[0].type == 2, -x[0].grade, x[0].name)):
            wd.append([v["fighter"], v["label"], c.grade, n, c.name, c.code, before or "NEW"])
        for g, c in enumerate(ride):
            wd.append([v["fighter"], v["label"], c.grade, f"ride G{g}", c.name, c.code, None])
        for c, n in gone:
            wd.append([v["fighter"], "(original only)", c.grade, n, c.name, c.code, "left out"])
    for s in (ws, wd):
        for cell in s[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="44546A")
        s.freeze_panes = "A2"
        for col in s.columns:
            s.column_dimensions[col[0].column_letter].width = min(70, max(len(str(c.value or "")) for c in col) + 2)
    for row in ws.iter_rows(min_row=2):
        for c in row[9:11]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    XLSX.parent.mkdir(exist_ok=True)
    wb.save(XLSX)


if __name__ == "__main__":
    main()
