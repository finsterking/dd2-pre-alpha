"""Check the Updated_Fighters versions' AI files (make_updated_fighters.py) in real Lua 5.3 (lupa), against the retail AI each
one starts from:
  1. the wrapped fight_ai_NNNN.bla loads and defines every global function of the retail file;
  2. fight_ai_var_NNNN.bla: DeckCardTbl / ComPrioList / UniquePrioList of equal length, the retail rows (eCardName) unchanged,
     a row for every card of the version's deck and ride deck;
  3. alias: the placement / call / attack hooks hand an aliased card's row on as the card it plays like (read from the wrapper);
  4. gates: a gated ability is refused (weight 0) below its counter blast minimum;
  5. defaults: a NEW card's call left at weight 0 gets the deck default; the rival's ability is never touched.
python -E -X utf8 check_updated_fighters_ai.py
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "donor_modtool"), str(HERE / "pylibs")]
import modtool  # noqa: E402
import lupa.lua53 as L53  # noqa: E402

MOD = GAME / "Modding Stuff" / "source" / "mods" / "updated_fighters"
FAKE = r"""
Enum = function(...) local t = {} for i, n in ipairs({...}) do t[n] = i end return t end
eWentSelect_First = 0
CreatePrisonInDeckCardList = function(t) return t end
Print_FnkBox_Start = function() end
Print_FnkBox_End = function() end
weights, ability_weights = {}, {}
eSide_Self, eSide_Rival, eLuaCard_AbilityPlayer = 0, 1, 7
S = {side = 0, source = 0, target = 0, counter = 0, ability_card = 0}
LuaCardList = {SetWeight = function(i, w) weights[i] = w end, GetWeight = function(i) return weights[i] or 0 end,
               GetCardId = function(i) return S.target end, GetCurrentPosition = function() return 1 end,
               GetPower = function() return 13000 end}
LuaCard = {GetSide = function() return S.side end, GetCardId = function() return S.source end}
AbilityList = {GetCardId = function() return S.ability_card end, SetWeightAbility = function(i, w) ability_weights[i] = w end}
Fight = {GetCounterNum = function() return S.counter end}
Util = {IsFrontCircle = function() return true end}
"""


def run(var_blob, logic_blob):
    L = L53.LuaRuntime(unpack_returned_tuples=True)
    L.globals()["var_blob"], L.globals()["logic_blob"] = var_blob, logic_blob
    L.execute(FAKE)
    L.execute("assert(load(var_blob, 'var', 'b'))() TableSetInit() assert(load(logic_blob, 'logic', 'b'))()")
    return L


def functions(L):
    return set(L.execute("local t = {} for k, v in pairs(_G) do if type(v) == 'function' then t[#t+1] = k end end "
                         "return table.concat(t, ' ')").split())


def rows(L):
    return L.execute(r"""local out = {}
for i = 1, #DeckCardTbl do
  local d, c, u = DeckCardTbl[i], {}, {}
  for j = 1, #ComPrioList[i] do c[#c+1] = tostring(ComPrioList[i][j]) end
  for j = 1, #UniquePrioList[i] do u[#u+1] = tostring(UniquePrioList[i][j]) end
  out[#out+1] = table.concat({d.id, d.no, d.grade, d.prio, d.guardPrio, tostring(d.Commonflag)}, ',') .. '|' .. table.concat(c, ',') .. '|' .. table.concat(u, ',')
end
return #DeckCardTbl .. ' ' .. #ComPrioList .. ' ' .. #UniquePrioList .. '\n' .. table.concat(out, '\n')""").split("\n")


def upvalue(L, fn, name):
    return L.execute(f"""local f = {fn}
for i = 1, 60 do local n, v = debug.getupvalue(f, i) if not n then break end if n == '{name}' then return v end end""")


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="ufcheck_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    versions = {v["recipe"]: v for v in json.loads((MOD / "data" / "versions.json").read_text(encoding="utf-8"))["versions"]}
    recipes = json.loads((MOD / "data" / "recipes.json").read_text(encoding="utf-8"))["recipes"]
    bad = shared = 0
    for rid, deck in recipes.items():
        v = versions.get(int(rid))
        if v is None:                    # a linked fighter's copied recipe: it keeps its AI (e.g. 99), not one of ours
            print(f"{deck['fighter']}: recipe {rid} plays with AI {deck['header'][14]:04d} (not an Updated_Fighters AI), skipped")
            shared += 1
            continue
        n, base = v["ai"], v["ai_base"]
        retail = [arc.read(arc.by_path(f"lua/fight_ai/fight_ai_var_{base:04d}.bla")), arc.read(arc.by_path(f"lua/fight_ai/fight_ai_{base:04d}.bla"))]
        new = [(MOD / "resources" / f"lua/fight_ai/fight_ai_var_{n:04d}.bla").read_bytes(),
               (MOD / "resources" / f"lua/fight_ai/fight_ai_{n:04d}.bla").read_bytes()]
        R, N = run(*retail), run(*new)
        notes = []
        lost = functions(R) - functions(N)
        if lost:
            notes.append("functions lost: " + ", ".join(sorted(lost)))
        rt, nt = rows(R), rows(N)
        if len(set(nt[0].split())) != 1:
            notes.append("table lengths " + nt[0])
        if nt[1:len(rt)] != rt[1:]:
            notes.append("retail rows changed")
        # every row as wide as the retail ones: Yuki's call rule read a missing UniquePrioList value (nil) and she stopped calling
        widths = {(len(r.split("|")[1].split(",")), len(r.split("|")[2].split(","))) for r in nt[1:]}
        if len(widths) != 1:
            notes.append(f"row widths differ (ComPrioList, UniquePrioList): {sorted(widths)}")
        enum = {int(r.split(",")[0]): i for i, r in enumerate(nt[1:], 1)}
        need = {c for c, _ in deck["cards"]} | set(deck["header"][9:13])
        if need - set(enum):
            notes.append(f"no row for {sorted(need - set(enum))}")
        # alias, read back from the wrapped placement hook
        alias = upvalue(N, "Call_Special", "ALIAS")
        got = {k: alias[k] for k in alias} if alias is not None else {}
        want = {}
        for a, b in v.get("alias", {}).items():
            ida = next(c for c, _ in deck["cards"] if c in enum and N.execute(f"return DeckCardTbl[{enum[c]}].no") == a)
            idb = next(i for i, r in enumerate(nt[1:], 1) if r.split(",")[1] == b)
            want[enum[ida]] = idb
        if got != want:
            notes.append(f"alias {got} (want {want})")
        # gates
        gate_note = []
        for g in v.get("gates", []):
            cid = next(int(r.split(",")[0]) for r in nt[1:] if r.split(",")[1] == g["card"])
            for k in g["abilities"]:
                N.execute(f"ability_weights = {{}} S.ability_card = {cid} S.counter = {g['counter_min'] - 1}")
                refused = N.execute(f"return AutoAbility_Special(1, 3, {k}) == false and ability_weights[3] == 0")
                if not refused:
                    notes.append(f"gate {g['card']} ability {k} not refused at CB {g['counter_min'] - 1}")
                gate_note.append(f"{g['card']}#{k}")
        # defaults: the last new row's card calls itself
        last = int(nt[-1].split(",")[0])
        N.execute(f"weights = {{}} S.side, S.source, S.target = 0, {last}, {last} pcall(AbilityCallCard_Special, 1, 0, {len(nt) - 1}, 5)")
        w_new = N.execute("return weights[5] or 0")
        N.execute(f"weights = {{}} S.side, S.source, S.target = 1, {last}, {last} pcall(AbilityCallCard_Special, 1, 0, {len(nt) - 1}, 5)")
        w_rival = N.execute("return weights[5] or 0")
        if w_rival != 0:
            notes.append(f"rival's call touched ({w_rival})")
        print(f"{v['fighter']} {v['label']}: AI {n:04d} from {base:04d}, {len(rt) - 1}+{len(nt) - len(rt)} rows, alias {len(got)}, "
              f"gates {', '.join(gate_note) or '-'}, new card call -> {w_new}" + ("  PROBLEM: " + "; ".join(notes) if notes else "  ok"))
        bad += bool(notes)
    print(f"{len(recipes) - shared - bad} of {len(recipes) - shared} ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
