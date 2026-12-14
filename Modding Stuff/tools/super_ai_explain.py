"""Index the DD2 Super mod CPU AI Lua (cut out of their dinput8.dll) for the lua_explained write-up.

Read-only on the inputs. Writes into F:/DD2 Super Mod Data/cpu_ai/lua_explained/ only:
  _index/functions_raw.tsv  every function: name, start, end, chunk, def-line comment, tags, API calls, switches, counters
  _index/chunks.tsv         top-level blocks (the layers)
  _index/tags_raw.tsv       every tag read as `<var>.<tag>` with the number of functions using it
  _index/apis.tsv           engine API calls (Fight.*, PosCardList.* ...) with function counts

    C:/Python314/python.exe -E -X utf8 "I:/Dear Days 2 Modded/Modding Stuff/tools/super_ai_explain.py"
    C:/Python314/python.exe -E -X utf8 ".../super_ai_explain.py" --test     # self-check of the block parser
"""
import collections, csv, json, os, re, sys

SRC = r"F:/DD2 Super Mod Data/features/cpu_ai_lua"
FILES = ["dll_0037af00.lua", "dll_00400f20.lua"]
OUT = r"F:/DD2 Super Mod Data/cpu_ai/lua_explained/_index"

# Every tag name the DLL prelude can print (super_dll_tags_20261115.md + super_tags.py), plus the 14 positional fields.
TAGS = set("""ty tr sh pw ab pf nk pk gs tf ca ba ox du mt rf gb gc gn gp gw ga gz gq gr so gf ru cr cl trp dv ra dr zr vs cpid
mu sx sr uc sb sc ts tp lk lr lg ul uf up pr mr mk bz bc dd cd tw ak rq vk kn cp ck cw ow ot xc xu xp qp qk qg qr qn qn2 x5 cs
rd rv rk rr dz hc hx rp ax ay pa pb bn at st zs vr bk sw cv sp vg vx vb oq og bw vh vv sa an bp pm""".split())

TOKEN = re.compile(r"""
   (?P<lcom>--\[(?P<leq>=*)\[.*?\](?P=leq)\])
 | (?P<com>--[^\n]*)
 | (?P<lstr>\[(?P<seq>=*)\[.*?\](?P=seq)\])
 | (?P<str>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')
 | (?P<name>[A-Za-z_][A-Za-z_0-9]*)
 | (?P<nl>\n)
 | (?P<ws>[ \t\r]+)
 | (?P<other>.)
""", re.S | re.X)

OPEN = {"function", "if", "do", "repeat"}   # while/for open through their `do`


def tokens(text):
    line = 1
    for m in TOKEN.finditer(text):
        kind = m.lastgroup if m.lastgroup not in ("leq", "seq") else None
        for g in ("lcom", "com", "lstr", "str", "name", "nl", "ws", "other"):
            if m.group(g) is not None:
                kind = g
                break
        tok = m.group(0)
        yield kind, tok, line
        line += tok.count("\n")


def parse(text):
    """Return (functions, chunks). functions: dicts with name/start/end/depth; chunks: top-level do..end blocks."""
    stack, funcs, chunks = [], [], []
    prev = []          # last few significant tokens, to name a function
    for kind, tok, line in tokens(text):
        if kind in ("com", "lcom", "nl", "ws"):
            continue
        if kind == "name" and tok in OPEN:
            entry = {"kw": tok, "start": line}
            if tok == "function":
                entry["name"] = name_from(prev)
                entry["fdepth"] = sum(1 for s in stack if s["kw"] == "function")
            if tok == "do" and not stack:
                entry["chunk"] = True
            stack.append(entry)
        elif kind == "name" and tok in ("end", "until"):
            if not stack:
                raise SyntaxError("unbalanced %s at line %d" % (tok, line))
            e = stack.pop()
            e["end"] = line
            if e["kw"] == "function":
                funcs.append(e)
            if e.get("chunk"):
                chunks.append((e["start"], line))
        if kind != "nl":
            prev = (prev + [tok])[-8:]
    if stack:
        raise SyntaxError("unclosed blocks: %r" % stack[:3])
    funcs.sort(key=lambda f: f["start"])
    return funcs, chunks


def name_from(prev):
    """Name a function from the tokens before `function`."""
    p = prev
    if p and p[-1] == "local":
        return "?"
    # `local function X` / `function X.y:z` handled after the keyword; here: `X = function`, `X.y = function`, `[k] = function`
    if len(p) >= 2 and p[-1] == "=":
        j = len(p) - 2
        parts = [p[j]]
        while j >= 2 and p[j - 1] in (".", ":"):
            parts.insert(0, p[j - 1]); parts.insert(0, p[j - 2]); j -= 2
        n = "".join(parts)
        if n == "]":
            return "[anon field]"
        return n
    if p and p[-1] in ("(", ","):
        return "(anon arg)"
    return "(anon)"


def fix_names(funcs, lines):
    """`local function X(` and `function A.b(` put the name after the keyword: read it from the source line."""
    for f in funcs:
        src = lines[f["start"] - 1]
        m = re.search(r"\bfunction\s+([A-Za-z_][\w.:]*)\s*\(", src)
        if m and f["name"] in ("?", "(anon)"):
            f["name"] = m.group(1)
        elif f["name"] == "?":
            f["name"] = "(local anon)"
        c = src.find("--")
        f["comment"] = src[c + 2:].strip() if c >= 0 and not in_string(src, c) else ""


def in_string(s, pos):
    q = None
    for i, ch in enumerate(s[:pos]):
        if q:
            if ch == "\\":
                continue
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
    return q is not None


NOT_ROW = set("""L AGL AG_Sw AG_SW AGK P PM SB DS REAR RC CTX PR DR DO DW G2 T3 string table math F R C LG SW OLD Ability AbilityList
Fight RFight LuaCard LuaCardList PosCardList RPosCardList Util Command IndexList PosList Card OPC OPK V O S T M N W H HF HM VC VH VW
os io coroutine utf8 debug AG_ZR_Original AGA""".split())
POS_NAMES = {1: "id", 2: "name/code", 3: "grade", 4: "prio", 5: "guardPrio", 6: "ComPrio1", 7: "ComPrio2", 8: "ComPrio3",
             9: "ComPrio4", 10: "ComPrio5", 11: "ComPrio6", 12: "ComPrio7", 13: "ComPrio8", 14: "unit flag"}
ROW_VARS = set("a b u v o x w e m s c d g t q r2 src row r1 u2 vg va va2 tg ab a2 b2 aa ra".split())


def body_facts(body):
    code = re.sub(r"--[^\n]*", "", body)
    code = re.sub(r"\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'", lambda m: m.group(0) if len(m.group(0)) < 24 else '""', code)
    tags, tagvars = set(), collections.defaultdict(collections.Counter)
    for m in re.finditer(r"(\b[A-Za-z_]\w*|[\]\)])\.([a-z][a-z0-9]{1,3})\b", code):
        var, t = m.group(1), m.group(2)
        if t in TAGS and var not in NOT_ROW and not code[max(0, m.start() - 1):m.start()] == ".":
            tags.add(t); tagvars[t][var] += 1
    pos = set()
    for m in re.finditer(r"\b([A-Za-z_]\w*)\[(1[0-4]|[1-9])\]", code):
        if m.group(1) in ROW_VARS:
            pos.add(int(m.group(2)))
    if re.search(r"\[\s*5\s*\+\s*j\s*\]", code):
        pos.update(range(6, 14))
    apis = sorted(set(re.findall(r"\b(R?(?:Fight|PosCardList|LuaCard|Card|RFight|RPosCardList|Com|AbilityList|Select)\w*\.\w+)", code)))
    sw = sorted(set(re.findall(r"AG_Sw\w*\.(\w+)", code)) | set(re.findall(r"\b(?:agSw|sw)\(\s*['\"](\w+)['\"]", code)))
    cnt = sorted(set(re.findall(r"\b(?:agCount2?|count2?|cnt)\(\s*['\"]([\w.:]+)['\"]", code)))
    upd = sorted(set(re.findall(r"\b(FightLuaUpdate_\w+)", code)))
    keys = sorted(set(re.findall(r"(?:stdL|agStdL|isOpen)\(\s*['\"](\w+)['\"]", code)))
    return sorted(tags), tagvars, sorted(pos), apis, sw, cnt, upd, keys


HOOK_RES = [
    ("agReg", re.compile(r"(?:\bagReg|\bAGL\.reg|\bL2?\.reg)\(\s*'(\w+)'")),
    ("pm.after", re.compile(r"\b(?:PM|P)\.after\(\s*'(\w+)',\s*'([\w.]+)'")),
    ("pm.wrapR", re.compile(r"\b(?:PM|P)\.wrapR\(\s*'(\w+)',\s*'([\w.]+)'")),
    ("pm.defHook", re.compile(r"\b(?:PM|P)\.defHook\(\s*'(\w+)',\s*'([\w.]+)'")),
    ("agHook(call)", re.compile(r"\bagHook\(\s*'(\w+)'")),
    ("wrap1", re.compile(r"\bwrap1\(\s*'(\w+)'")),
    ("shieldWrap", re.compile(r"\bagShieldWrap\(\s*'(\w+)',\s*'(\w+)'")),
]


def own_lines(f, funcs):
    """Lines of f that belong to f itself (nested functions' lines removed, a one-line nested function keeps its line)."""
    keep = set(range(f["start"], f["end"] + 1))
    for g in funcs:
        if g is not f and f["start"] <= g["start"] and g["end"] <= f["end"] and (g["start"], g["end"]) != (f["start"], f["end"]):
            if g["end"] > g["start"]:
                keep -= set(range(g["start"] + 1, g["end"]))
                if g["start"] != f["start"]:
                    keep.discard(g["start"])
                if g["end"] != f["end"]:
                    keep.discard(g["end"])
    return sorted(keep)


def name_wrappers(funcs, lines):
    for f in funcs:
        if f["name"] in ("(anon arg)", "(anon)"):
            src = lines[f["start"] - 1]
            for kind, rx in HOOK_RES[:4]:
                m = rx.search(src)
                if m:
                    f["name"] = "wrap:" + m.group(1) + ("" if kind == "agReg" else "[" + m.group(2) + "]")
                    break
    seen = collections.Counter()
    for f in sorted(funcs, key=lambda f: (f["start"], f["fdepth"])):   # inner proxy of `function(o) return function(...)` sits on the same line
        if f["name"].startswith("wrap:"):
            key = (f["name"], f["start"])
            seen[key] += 1
            if seen[key] > 1:
                f["name"] += "(proxy)"


def hooks_of(fn, lines, funcs):
    out = []
    for i, src in enumerate(lines, 1):
        code = src.split("--")[0] if "--" in src and not in_string(src, src.find("--")) else src
        for kind, rx in HOOK_RES:
            for m in rx.finditer(code):
                hook = m.group(1)
                grp = m.group(2) if m.lastindex and m.lastindex >= 2 else ""
                if kind == "shieldWrap":
                    hook, grp = m.group(1) + "." + m.group(2), ""
                outer = [g for g in funcs if g["start"] == i]
                endl = max([g["end"] for g in outer] + [i])
                text = "\n".join(lines[i - 1:endl])
                hs = []
                for h in re.findall(r"(?:\bagTry|\bL\.try)\(\s*(\w+)|\bagAfter\(\s*(\w+)", text):
                    h = h[0] or h[1]
                    if h not in hs:
                        hs.append(h)
                if not hs and kind.startswith("pm."):
                    mm = re.search(r"'[\w.]+',\s*([A-Za-z_]\w*)\s*\)", code)
                    hs = [mm.group(1)] if mm else ["(inline)"]
                out.append([fn, i, kind, hook, grp, " ".join(hs) or "(inline)", src.strip()[:140]])
    return out


def build():
    os.makedirs(OUT, exist_ok=True)
    rows, tagfn, tagv, posfn, apifn, chunkrows, hookrows = [], collections.defaultdict(set), collections.defaultdict(collections.Counter), collections.defaultdict(set), collections.Counter(), [], []
    for fn in FILES:
        text = open(os.path.join(SRC, fn), encoding="utf-8", errors="replace").read()
        lines = text.split("\n")
        funcs, chunks = parse(text)
        fix_names(funcs, lines)
        name_wrappers(funcs, lines)
        hookrows += hooks_of(fn, lines, funcs)
        for i, (s, e) in enumerate(chunks):
            chunkrows.append((fn, i + 1, s, e, lines[s].strip()[:100]))
        for f in funcs:
            ch = next((i + 1 for i, (s, e) in enumerate(chunks) if s <= f["start"] <= e), 0)
            body = "\n".join(lines[k - 1] for k in own_lines(f, funcs))
            tags, tv, pos, apis, sw, cnt, upd, keys = body_facts(body)
            key = (fn, f["name"], f["start"])
            for t in tags:
                tagfn[t].add(key); tagv[t].update(tv[t])
            for p_ in pos:
                posfn[p_].add(key)
            for a in apis:
                apifn[a] += 1
            kind = ("wrapper" if f["name"].startswith("wrap:") else "anonymous" if f["name"].startswith("(") else "named")
            rows.append([fn, f["name"], f["start"], f["end"], f["fdepth"], ch, kind, f["comment"][:160],
                         " ".join(tags), " ".join(map(str, pos)), " ".join(apis), " ".join(sw), " ".join(cnt), " ".join(upd), " ".join(keys)])
    with open(os.path.join(OUT, "functions_raw.tsv"), "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "name", "start", "end", "nest", "chunk", "kind", "comment", "tags", "positional", "apis", "switches", "counters", "fightlua", "stdL_keys"])
        w.writerows(rows)
    with open(os.path.join(OUT, "chunks.tsv"), "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "chunk", "start", "end", "first_line"])
        w.writerows(chunkrows)
    with open(os.path.join(OUT, "hooks.tsv"), "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "line", "kind", "hook", "pm_group", "handlers", "source"])
        w.writerows(hookrows)
    with open(os.path.join(OUT, "tags_raw.tsv"), "w", encoding="utf-8") as h:
        h.write("tag\tfunctions\tvars\tfirst_uses\n")
        for t in sorted(tagfn, key=lambda t: -len(tagfn[t])):
            firsts = ", ".join("%s@%d" % (n, s) for _, n, s in sorted(tagfn[t], key=lambda k: k[2])[:8])
            vs = " ".join("%s:%d" % kv for kv in tagv[t].most_common(4))
            h.write("%s\t%d\t%s\t%s\n" % (t, len(tagfn[t]), vs, firsts))
        for p_ in sorted(posfn):
            firsts = ", ".join("%s@%d" % (n, s) for _, n, s in sorted(posfn[p_], key=lambda k: k[2])[:8])
            h.write("[%d] %s\t%d\t-\t%s\n" % (p_, POS_NAMES[p_], len(posfn[p_]), firsts))
    with open(os.path.join(OUT, "apis.tsv"), "w", encoding="utf-8") as h:
        h.write("api\tfunctions\n")
        for a, n in apifn.most_common():
            h.write("%s\t%d\n" % (a, n))
    kinds = collections.Counter(r[6] for r in rows)
    print("functions %d (named %d, hook wrappers %d, other anonymous %d; top-level %d), hooks %d, chunks %d, tags %d -> %s" % (
        len(rows), kinds["named"], kinds["wrapper"], kinds["anonymous"], sum(1 for r in rows if r[4] == 0),
        len(hookrows), len(chunkrows), len(tagfn), OUT))


def selftest():
    src = "do\nlocal function a(x)\n if x then return 1 end\n for i=1,2 do end\n repeat until true\nend\nB.c = function() end\nend\nlocal s = 'end' -- end\n"
    funcs, chunks = parse(src)
    fix_names(funcs, src.split("\n"))
    assert [(f["name"], f["start"], f["end"]) for f in funcs] == [("a", 2, 6), ("B.c", 7, 7)], funcs
    assert chunks == [(1, 8)], chunks
    print("selftest OK")



# ---------------------------------------------------------------- merge: functions.tsv, decisions/, tags.md, annotated/
ROOT = os.path.dirname(OUT)
SEG = os.path.join(OUT, "segments")
DECISIONS = ["mulligan", "ride", "main_phase", "call_position", "attack", "guard", "trigger", "cost", "target", "ability_use",
             "g_zone", "legion", "gift_marker", "orders", "lock", "dominate", "archetype", "rows", "premium_framework", "deckfix",
             "end_turn", "infra"]
HOOK_DECISION = {
    "RidePhase_Special": "ride", "Common_RidePhase_Vintage": "ride", "Common_RidePhase_Standard": "ride", "RideCost_Special": "ride",
    "FightLuaUpdate_RideRemove": "ride", "Common_ChangeCard_Standard": "mulligan", "Common_ChangeCard_Vintage": "mulligan",
    "MainPhaseUseCardSelect_Special": "main_phase", "CallList_Special": "main_phase", "Move_Special": "main_phase",
    "PlayOrder_Special": "orders", "FightLuaUpdate_Call_Position": "call_position", "FightLuaUpdate_AbilityCall_Position": "call_position",
    "FightLuaUpdate_OverDressPosition": "call_position", "FightLuaUpdate_XOverDressPosition": "call_position",
    "FightLuaUpdate_AbilityCircleSelect": "call_position", "FightLuaUpdate_Attacker": "attack", "FightLuaUpdate_Target": "attack",
    "IsUseBooster_Special": "attack", "AtkAddPowerCheck": "attack", "FightLuaUpdate_Guard": "guard",
    "FightLuaUpdate_MultiGuard_Guardian": "guard", "SentinelInHand": "guard", "VgGuardProb": "guard", "RearGuardProb": "guard",
    "GuardianCall_Special": "guard", "Common_GuardStep": "guard", "GetAttackerPower_Guard": "guard", "GetAddPower_Guard": "guard",
    "FightLuaUpdate_Power": "trigger", "Common_CriticalTrigger": "trigger", "Common_PowerUp": "trigger",
    "Common_PowerUp_DamageCheck": "trigger", "FightLuaUpdate_StandTrigger": "trigger", "AbilityCost_Special": "cost",
    "CostSelect_Special": "cost", "FightLuaUpdate_Cost": "cost", "AbilityTarget_Special": "target", "FightLuaUpdate_AbilityTarget": "target",
    "AbilityCallCard_Special": "target", "FightLuaUpdate_AbilityCall_Card": "target", "AbilitySelect_Special": "target",
    "Ability_SelectCard_Rival": "target", "AutoAbility_Special": "ability_use", "StartupAbility_Special": "ability_use",
    "FightLuaUpdate_AutoAbility": "ability_use", "FightLuaUpdate_GAssistAppend": "g_zone", "FightLuaUpdate_GAssistRemove": "g_zone",
    "FightLuaUpdate_GAssistPlaying": "g_zone", "FightLuaUpdate_Stride": "g_zone", "GetKillPrio": "rows",
}
# annotated/ split: (source file, first line, last line, output name, layer description)
SPLIT = [
    ("dll_0037af00.lua", 1, 907, "01_core_helpers_rows.lua", "aigood.lua core part 1: prelude fix, AGA lookup, gates, shields, plan, Music, lock, positions, agRows"),
    ("dll_0037af00.lua", 908, 1810, "02_core_decisions_hooks.lua", "aigood.lua core part 2: ride, main, cost, mulligan, targets, ACT/AUTO, kill prio, hook registration, AG_Apply"),
    ("dll_0037af00.lua", 1811, 2913, "03_aigood2_plan_attack.lua", "AG2 (aigood2.lua) part 1: deck profile, turn plan, attack order/target/boost, optional abilities"),
    ("dll_0037af00.lua", 2914, 3963, "04_aigood2_picks_guardprob.lua", "AG2 part 2: pay/effect picks, W22 calls and triggers, battle call positions, guard probabilities"),
    ("dll_0037af00.lua", 3964, 5115, "05_aigood3_orders_blitz.lua", "AG3 (aigood3.lua): set/blitz/trigger orders, Sentinel orders, Prison, Inazuma"),
    ("dll_0037af00.lua", 5116, 5753, "06_aigood3m_aigood4_cards.lua", "AG3M + AG4: card-specific rules (TB02, Fantome, Masques ...) and Persona menus"),
    ("dll_0037af00.lua", 5754, 7058, "07_backrow_small_card_layers.lua", "AGBK back-row layer + small card layers (AGL752/784/835, AGUB, AGPC, AGUP, AGCS, AGVC, AGL1405/1498/1537)"),
    ("dll_0037af00.lua", 7059, 7570, "08_guard_layer_gd_ky.lua", "AGGD guard layer (guardian trim, attacker cap, hand floor, picks) + AGKY"),
    ("dll_0037af00.lua", 7571, 8367, "09_fx9_archetypes.lua", "FX9 archetype rules (Standard D/V-era decks)"),
    ("dll_0037af00.lua", 8368, 9250, "10_premium_framework.lua", "PM5: the Premium framework (switch groups, pm facts parser, veto/setW, after/wrapR)"),
    ("dll_0037af00.lua", 9251, 9799, "11_premium_ride_mulligan_main_abil.lua", "Premium bodies: ride, mulligan, G assist, ride-keep, main, ability gates"),
    ("dll_0037af00.lua", 9800, 10262, "12_premium_guard_stand.lua", "Premium bodies: guard, GetGuardInfo port, Protect gift, stand trigger"),
    ("dll_0037af00.lua", 10263, 10815, "13_premium_g_zone.lua", "Premium bodies: G guardian, Stride, G costs"),
    ("dll_0037af00.lua", 10816, 11100, "14_dominate.lua", "AG_DomBody: the Dominate layer (also installed with the gate closed)"),
    ("dll_00400f20.lua", 1, 393, "15_accel_deckfix.lua", "dll_00400f20.lua: accel circles, AF_DeckFix, the gate, AI-table rows for unknown cards, id map, fallbacks"),
]
MARK = "--| "


def read_tsv(path):
    with open(path, encoding="utf-8") as h:
        return list(csv.DictReader(h, delimiter="\t", quoting=csv.QUOTE_NONE))


def layer_of(fn, line):
    for f, a, b, name, desc in SPLIT:
        if f == fn and a <= line <= b:
            return name[3:-4]
    return "?"


def seg_files(kind):
    return sorted(f for f in os.listdir(SEG) if re.match(r"seg\d\d_%s" % kind, f))


def merge_functions():
    raw = read_tsv(os.path.join(OUT, "functions_raw.tsv"))
    seg = {}
    for f in seg_files("functions"):
        for r in read_tsv(os.path.join(SEG, f)):
            seg[(r["file"], int(r["start"]), r["name"])] = r
            seg.setdefault((r["file"], int(r["start"]), None), r)
    out, miss = [], 0
    for r in raw:
        k = (r["file"], int(r["start"]), r["name"])
        s = seg.get(k) or seg.get((r["file"], int(r["start"]), None))
        if s is None:
            miss += 1
        gates = " ".join(x for x in (("stdL:" + r["stdL_keys"].replace(" ", ",")) if r["stdL_keys"] else "",
                                     ("sw:" + r["switches"].replace(" ", ",")) if r["switches"] else "") if x)
        out.append([r["name"], r["file"], r["start"], r["end"], layer_of(r["file"], int(r["start"])), r["kind"],
                    s["decision"] if s else "?", s["vintage"] if s else "?", (s["purpose"] if s else r["comment"]).replace("\t", " "),
                    r["tags"], gates])
    with open(os.path.join(ROOT, "functions.tsv"), "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writerow(["name", "file", "start", "end", "layer", "kind", "decision", "vintage", "purpose", "tags_read", "gates"])
        w.writerows(out)
    return out, miss


def rule_sections():
    """{decision: [(segment number, text)]} from segNN_rules.md `## <key>` sections, in segment order."""
    res, extra = collections.defaultdict(list), collections.defaultdict(list)
    for f in seg_files("rules"):
        n = f[3:5]
        cur, buf = None, []
        for line in open(os.path.join(SEG, f), encoding="utf-8").read().split("\n") + ["## <end>"]:
            m = re.match(r"^## (.+?)\s*$", line)
            if m:
                if cur is not None and "\n".join(buf).strip():
                    (res if cur in DECISIONS else extra)[cur].append((n, "\n".join(buf).strip()))
                cur, buf = m.group(1).strip().lower(), []
            elif cur is not None:
                buf.append(line)
    return res, extra


def write_decisions(funcs):
    os.makedirs(os.path.join(ROOT, "decisions"), exist_ok=True)
    secs, extra = rule_sections()
    hooks = read_tsv(os.path.join(OUT, "hooks.tsv"))
    def vint_at(fn, name, line):
        """vintage value of the handler `name` nearest above the hook line (names repeat across layers); inline = the wrapper."""
        if name == "(inline)":
            c = [f for f in funcs if f[1] == fn and int(f[2]) == line and f[5] == "wrapper"]
        else:
            c = [f for f in funcs if f[1] == fn and f[0] == name and int(f[2]) <= line]
        c.sort(key=lambda f: int(f[2]))
        return c[-1][7] if c else "see rules"
    byname = collections.defaultdict(list)
    for f in funcs:
        byname[(f[1], f[0])].append(f)
    made = []
    for d in DECISIONS:
        if d in ("infra",) and not secs.get(d):
            continue
        hk = []
        for h in hooks:
            dd = "dominate" if (h["file"] == "dll_0037af00.lua" and int(h["line"]) >= 10816) else HOOK_DECISION.get(h["hook"])
            if h["kind"] == "shieldWrap":
                dd = "guard"
            if dd == d and h["kind"] != "agHook(call)":
                v = ",".join(dict.fromkeys(vint_at(h["file"], x, int(h["line"])) for x in h["handlers"].split())) or "-"
                hk.append("| %s | %s | `%s` | %s | %s | %s |" % (h["line"], layer_of(h["file"], int(h["line"])), h["hook"],
                          (h["pm_group"] or h["kind"]), " ".join("`%s`" % x for x in h["handlers"].split()), v))
        if not hk and not secs.get(d):
            continue
        intro_p = os.path.join(OUT, "intros", d + ".md")
        intro = open(intro_p, encoding="utf-8").read().strip() if os.path.exists(intro_p) else ""
        L = ["# Decision: %s" % d, "", intro, ""]
        if hk:
            L += ["## Where it hooks in (registration order = run order; the last handler's weights win)", "",
                  "| line | layer | retail function wrapped | kind / PM group | handler(s) | vintage |", "|---|---|---|---|---|---|"] + hk + [""]
        L += ["## Rules, layer by layer (source order)", "",
              "Each rule: `IF ... THEN ...`, then `where` (function@lines), the gate (AG_Sw switch / agStdL key / Premium group), "
              "`vintage` (yes = runs on the vintage rule kind; no = Standard only; prem = vintage with their Premium switch, on by default as shipped; "
              "ai99 = only for the generic AI 99, never for a CPU with its own AI file) and the tags read.", ""]
        for n, text in secs.get(d, []):
            L += ["### From segment %s (%s)" % (n, SEG_DESC.get(n, "")), "", text, ""]
        path = os.path.join(ROOT, "decisions", d + ".md")
        open(path, "w", encoding="utf-8", newline="\n").write("\n".join(L).rstrip() + "\n")
        made.append(d)
    # Unclear + tags-seen collections
    un = ["# What could not be deciphered", "", "Collected from the segment readers' notes (line numbers are dll_0037af00.lua unless the file is named).", ""]
    ts = []
    for n, text in extra.get("unclear", []):
        un += ["## Segment %s (%s)" % (n, SEG_DESC.get(n, "")), "", text, ""]
    for n, text in extra.get("tags seen", []):
        ts += ["### Segment %s (%s)" % (n, SEG_DESC.get(n, "")), "", text, ""]
    open(os.path.join(ROOT, "unclear.md"), "w", encoding="utf-8", newline="\n").write("\n".join(un).rstrip() + "\n")
    return made, ts


SEG_DESC = {"01": "lines 1-907, core part 1", "02": "lines 908-1810, core part 2", "03": "lines 1811-2913, AG2 part 1",
            "04": "lines 2914-3963, AG2 part 2", "05": "lines 3964-5753, AG3 / AG3M / AG4", "06": "lines 5754-7570, back-row + card layers + AGGD + AGKY",
            "07": "lines 7571-9250, FX9 + Premium framework", "08": "lines 9251-11100 + dll_00400f20.lua, Premium bodies + Dominate + deck fix"}

TAG_SRC = {}
for _t in "mu sx sr uc sb sc ts tp lk lr lg ul uf up pr mr mk bz bc dd cd tw ak rq vk kn".split(): TAG_SRC[_t] = "static T1"
for _t in "cp ck cw ow ot xc xu xp qp qk qg qr qn qn2 x5 cs".split(): TAG_SRC[_t] = "static T2"
for _t in "rd rv rk rr dz hc hx rp".split(): TAG_SRC[_t] = "static T3"
for _t in "ax ay pa pb bn at st zs vr bk sw cv sp vg vx vb oq og bw vh vv sa an bp pm".split(): TAG_SRC[_t] = "static blob"
TAG_SRC["cpid"] = "static cpid table"
for _t in "ty tr ru cr cl trp ra sh pw".split(): TAG_SRC[_t] = "dynamic: card struct"   # struct offsets named in super_dll_tags_20261115.md (sh / pw plausible)
for _t in "mt rf dr".split(): TAG_SRC[_t] = "dynamic: text analyser"
for _t in "ab pf nk pk gs tf ca ba ox du gb gc gn gp gw ga gz gq gr so gf dv zr vs".split(): TAG_SRC[_t] = "dynamic (struct or analyser, unconfirmed)"


def write_tags(ts):
    raw = read_tsv(os.path.join(OUT, "tags_raw.tsv"))
    st = json.load(open(STATIC_TAGS, encoding="utf-8")) if os.path.exists(STATIC_TAGS) else {}
    cards = collections.Counter(t for v in st.values() for t in v.get("tags", {}))
    meaning_p = os.path.join(OUT, "intros", "tag_meanings.tsv")
    meaning = {r["tag"]: r["meaning"] for r in read_tsv(meaning_p)} if os.path.exists(meaning_p) else {}
    intro_p = os.path.join(OUT, "intros", "tags.md")
    L = [open(intro_p, encoding="utf-8").read().strip() if os.path.exists(intro_p) else "# Card tags", "",
         "| tag | source | functions reading it | cards carrying it (static) | meaning (as their Lua uses it) | first readers |", "|---|---|---|---|---|---|"]
    seen = set()
    for r in raw:
        t = r["tag"]
        if t.startswith("["):
            continue
        seen.add(t)
        L.append("| `%s` | %s | %s | %s | %s | %s |" % (t, TAG_SRC.get(t, "?"), r["functions"], cards.get(t, "-") if TAG_SRC.get(t, "").startswith("static") else "-",
                 meaning.get(t, ""), r["first_uses"].replace("|", "/")))
    for t in sorted(set(TAG_SRC) - seen):
        L.append("| `%s` | %s | 0 | %s | %s | (never read by the Lua) |" % (t, TAG_SRC[t], cards.get(t, "-") if TAG_SRC[t].startswith("static") else "-", meaning.get(t, "")))
    L += ["", "## Positional fields (`a[n]`)", "", "| field | meaning | functions reading it (approx.) | first readers |", "|---|---|---|---|"]
    for r in raw:
        if r["tag"].startswith("["):
            n, nm = r["tag"].split(" ", 1)
            L.append("| `a%s` | %s | %s | %s |" % (n, nm, r["functions"], r["first_uses"]))
    L += ["", "## Evidence: what each segment reader saw", ""] + ts
    open(os.path.join(ROOT, "tags.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L).rstrip() + "\n")


STATIC_TAGS = r"F:/DD2 Super Mod Data/cpu_ai/card_tags/super_tags.json"


def comments():
    """{(file, line): [comment, ...]} from segNN_comments*.tsv."""
    C = collections.defaultdict(list)
    for f in sorted(os.listdir(SEG)):
        if not re.match(r"seg\d\d_comments.*\.tsv$", f):
            continue
        src = "dll_00400f20.lua" if "00400f20" in f else "dll_0037af00.lua"
        for line in open(os.path.join(SEG, f), encoding="utf-8").read().split("\n")[1:]:
            if not line.strip() or "\t" not in line:
                continue
            ln, txt = line.split("\t", 1)
            txt = txt.strip()
            if txt.startswith("--"):
                txt = txt.lstrip("-").strip()
            C[(src, int(ln))].append(txt.replace("\t", " "))
    return C


def annotate(funcs):
    d = os.path.join(ROOT, "annotated")
    os.makedirs(d, exist_ok=True)
    C = comments()
    purpose = {(f[1], int(f[2])): f for f in funcs}
    src = {fn: open(os.path.join(SRC, fn), "rb").read().decode("utf-8").split("\n") for fn in FILES}
    n_add = 0
    for fn, a, b, name, desc in SPLIT:
        lines = src[fn]
        out = [MARK + "=" * 100, MARK + "annotated/%s = %s lines %d-%d" % (name, fn, a, b), MARK + desc,
               MARK + "Code lines are unchanged; every line starting with '--| ' was added (super_ai_explain.py --verify strips them).",
               MARK + "=" * 100]
        for i in range(a, b + 1):
            cm = C.get((fn, i), [])
            if not cm and (fn, i) in purpose and purpose[(fn, i)][5] == "named":
                f = purpose[(fn, i)]
                cm = ["[%s] %s: %s" % (f[6], f[0], f[8])]
            out += [MARK + c for c in cm]
            out.append(lines[i - 1])
        if fn == FILES[0] and b == len(src[fn]) - 1 or fn == FILES[1] and b == len(src[fn]) - 1:
            out.append(lines[-1])   # trailing "" after the last newline
        n_add += sum(1 for x in out if x.startswith(MARK))
        open(os.path.join(d, name), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    return n_add


def verify():
    d = os.path.join(ROOT, "annotated")
    ok = True
    for fn in FILES:
        parts = []
        for f, a, b, name, desc in SPLIT:
            if f == fn:
                txt = open(os.path.join(d, name), encoding="utf-8", newline="").read()
                parts.append("\n".join(x for x in txt.split("\n") if not x.startswith(MARK)))
        joined = "\n".join(parts)
        orig = open(os.path.join(SRC, fn), "rb").read().decode("utf-8")
        same = joined == orig
        ok &= same
        print("verify %s: %s (%d bytes)" % (fn, "IDENTICAL" if same else "DIFFERENT", len(orig)))
    return ok


def merge():
    funcs, miss = merge_functions()
    made, ts = write_decisions(funcs)
    write_tags(ts)
    n = annotate(funcs)
    ok = verify()
    kinds = collections.Counter(f[5] for f in funcs)
    print("functions.tsv %d rows (named %d, wrappers %d, anonymous %d; %d without a segment row); decisions: %s; %d comment lines added; verify %s"
          % (len(funcs), kinds["named"], kinds["wrapper"], kinds["anonymous"], miss, " ".join(made), n, "OK" if ok else "FAILED"))


if __name__ == "__main__":
    if "--test" in sys.argv: selftest()
    elif "--merge" in sys.argv: merge()
    elif "--verify" in sys.argv: sys.exit(0 if verify() else 1)
    else: build()
