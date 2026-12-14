"""CPU AI of the DD2 Super mod, out of its archive, readable and compared with retail and with our play install.
READ-ONLY on F:\\DD2 Super mod, the patch folders and both I: installs; writes only OUT (F:\\DD2 Super Mod Data\\cpu_ai),
never its card_tags\\ folder (another job owns it) and never cpu_ai\\README.md (hand-written).

  lua_archive/  every Lua file of their archive: bla/ raw, dis/ full listing (every function), tables/ the data tables of
                each fight_ai_var file run in Lua 5.3 (lupa) with card codes + names; index.tsv + README.md with
                same / changed / new vs retail and vs play, and a per-function diff summary for changed files
  cpu_decks/    every deck recipe (standard + vintage): one .txt per recipe, cpu_decks.tsv, who uses it (CPU list), AI file
  deck_pool/    VGDD2Mod_decks.tsv split by format and source, codes + names, buildable with our play pool (match by code)

Card data = the installed archive (label of the last applied patch); over a P22DB install the FIX54 patch.bin tables are
laid on top (sha256-checked). Card ids differ between the mods: every
comparison is by card code. Needs ../archive/entries.tsv from super_archive_diff.py for Lua found by content (optional).
  cd "I:\\Dear Days 2 Modded\\Modding Stuff\\tools" && C:/Python314/python.exe -X utf8 capped.py --mb 3072 -- C:/Python314/python.exe -E -X utf8 super_extract_ai.py
"""
import collections
import hashlib
import re
import shutil
import struct
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool"), str(TOOLS / "re")]
import lpkg              # noqa: E402
import tbb               # noqa: E402
import luadump           # noqa: E402
import luadis            # noqa: E402
import super_archive_diff as sad   # noqa: E402

OUT = Path(r"F:\DD2 Super Mod Data\cpu_ai")
DECKS_TSV = sad.SUPER / "VGDD2Mod_decks.tsv"
REGS = {1: "standard", 2: "vintage"}
RECIPE = "table/common/deck_recipe/deck_recipe_{}.tbb"
ACHIEVEMENT = "table/achievement/achievement.tbb"
COMMON_EN = "language/en/table/common/common.mbb"
TEXT_EN = "language/en/table/common/card/card_text.mbb"
LEVELS = ("very hard", "hard", "normal", "easy")      # achievement sec 1 slots [7..10], hardest first
LABEL = f"{sad.installed_label()} data"
CLANS = {2: "Royal Paladin", 3: "Oracle Think Tank", 4: "Angel Feather", 5: "Shadow Paladin", 6: "Gold Paladin", 7: "Genesis",
         8: "Kagero", 9: "Nubatama", 10: "Tachikaze", 11: "Murakumo", 12: "Narukami", 13: "Nova Grappler", 14: "Dimension Police",
         15: "Link Joker", 16: "Spike Brothers", 17: "Dark Irregulars", 18: "Pale Moon", 19: "Gear Chronicle", 20: "Granblue",
         21: "Bermuda Triangle", 22: "Aqua Force", 23: "Megacolony", 24: "Great Nature", 25: "Neo Nectar"}


def safe(s):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", s).strip(" .")[:80]


def plain(t):
    return re.sub(r"[\ue000-\uf8ff]", "", t or "").replace("\n", " ").strip()


# ---------------------------------------------------------------- cards
class Pool:
    """id -> (code, name, grade, clan, nation, type) of one archive; code -> ids"""
    def __init__(self, master, text=None):
        names = {}
        if text:
            sec = tbb.Tbb(text).sections[0]
            if isinstance(sec, tbb.Mtbl):
                names = {sec.first + i: s for i, s in enumerate(sec.strings) if s}
        self.cards = {}
        for r in tbb.Tbb(master).sections[0].rows:
            r = bytes(r)
            cid = struct.unpack_from("<I", r, 0)[0]
            code = r[4:24].split(b"\0")[0].decode("latin1")
            self.cards[cid] = (code, plain(names.get(cid, "")), r[0x3D], struct.unpack_from("<I", r, 0x2C)[0],
                               struct.unpack_from("<I", r, 0x1C)[0], r[0x3C],
                               struct.unpack_from("<I", r, 0x18)[0] & 0xFFFF)
        self.by_code = collections.defaultdict(list)
        for cid, c in self.cards.items():
            self.by_code[c[0]].append(cid)

    def code(self, cid):
        c = self.cards.get(cid)
        return c[0] if c else f"?id{cid}"

    def name(self, cid):
        c = self.cards.get(cid)
        return c[1] if c else ""


def pool_of(arc, fix=None):
    return Pool(sad.read_path(arc, sad.MASTER, fix), sad.read_path(arc, TEXT_EN, fix))


# ---------------------------------------------------------------- Lua
def fn_sig(f):
    h = hashlib.sha1(repr((f["code"], f["k"])).encode())
    for p in f["protos"]:
        h.update(fn_sig(p).encode())
    return h.hexdigest()[:16]


def functions(f):
    """{global function name: (signature, instruction count)} of a chunk (main counts as 'main')"""
    out = {"main": (hashlib.sha1(repr((f["code"], f["k"])).encode()).hexdigest()[:16], len(f["code"]))}
    for n, idx in luadis.global_names(f).items():
        if idx < len(f["protos"]):
            p = f["protos"][idx]
            out[n] = (fn_sig(p), len(p["code"]))
    return out


def listing(f):
    out = []

    def walk(fn, name):
        out.append(f"--- {name} lines {fn['line']}-{fn['last']} params {fn['params']} ({len(fn['code'])} instructions)")
        out.extend(f"{i:5} {luadis.fmt(fn, ins)}" for i, ins in enumerate(fn["code"]))
        gn = {idx: n for n, idx in luadis.global_names(fn).items()}
        for i, p in enumerate(fn["protos"]):
            walk(p, gn.get(i, f"{name}/closure#{i}"))
    walk(f, "main")
    return "\n".join(out) + "\n"


def diff_summary(new, old):
    fa, fb = functions(new), functions(old)
    added = sorted(set(fa) - set(fb))
    removed = sorted(set(fb) - set(fa))
    changed = sorted(n for n in set(fa) & set(fb) if fa[n][0] != fb[n][0])
    sa, sb = set(luadump.strings(new)), set(luadump.strings(old))
    news = sorted(s for s in sa - sb if len(s) < 60)
    parts = []
    if added:
        parts.append(f"+{len(added)} functions: " + ", ".join(added[:25]) + (" ..." if len(added) > 25 else ""))
    if removed:
        parts.append(f"-{len(removed)} functions: " + ", ".join(removed[:25]) + (" ..." if len(removed) > 25 else ""))
    if changed:
        parts.append(f"{len(changed)} changed: " + ", ".join(f"{n} ({fb[n][1]}->{fa[n][1]})" for n in changed[:25]) + (" ..." if len(changed) > 25 else ""))
    if news:
        parts.append(f"{len(news)} new strings: " + ", ".join(repr(s) for s in news[:20]) + (" ..." if len(news) > 20 else ""))
    return "; ".join(parts) or "bytecode differs, same functions and strings (constants / line info)"


LUA_STUB = r"""
Enum = function(...) local t = {} for i, n in ipairs({...}) do t[n] = i end return t end
eWentSelect_First = 0
CreatePrisonInDeckCardList = function(t) return t end
Print_FnkBox_Start = function() end
Print_FnkBox_End = function() end
LuaCardList = {SetWeight = function() end, GetWeight = function() return 0 end}
"""
LUA_SER = r"""
local function ser(v, depth)
  if type(v) ~= 'table' then return tostring(v) end
  if depth > 3 then return '{...}' end
  local keys = {}
  for k in pairs(v) do keys[#keys + 1] = k end
  table.sort(keys, function(a, b)
    if type(a) == type(b) and (type(a) == 'number' or type(a) == 'string') then return a < b end
    return type(a) < type(b) end)
  local parts = {}
  local n = #v
  for _, k in ipairs(keys) do
    if type(k) == 'number' and k >= 1 and k <= n and math.type(k) == 'integer' then parts[#parts + 1] = ser(v[k], depth + 1)
    else parts[#parts + 1] = tostring(k) .. '=' .. ser(v[k], depth + 1) end
  end
  return '{' .. table.concat(parts, ', ') .. '}'
end
return ser
"""


def var_tables(data, common_chunks, pool):
    """run a fight_ai_var chunk (after the lua/common files, for their enums) and return readable text of its tables"""
    import lupa.lua53 as L53
    L = L53.LuaRuntime(unpack_returned_tuples=True)
    L.execute(LUA_STUB)
    for cname, cdata in common_chunks:
        try:
            L.globals()["__c"] = cdata
            L.execute("local f = load(__c, 'common', 'b'); if f then pcall(f) end")
        except Exception:
            pass
    L.execute(LUA_STUB + "PrisonCardTbl = PrisonCardTbl or {}")   # the common files replace the stubs with game-only code
    before = set(L.eval("(function() local t = {} for k in pairs(_G) do t[#t + 1] = k end return t end)()").values())
    L.globals()["__c"] = data
    ok = L.execute("local f, e = load(__c, 'var', 'b'); if not f then return e end; local ok, e2 = pcall(f); if not ok then return e2 end;"
                   " if TableSetInit then local ok3, e3 = pcall(TableSetInit); if not ok3 then return e3 end end; return 'ok'")
    lines = [f"# data tables of this chunk run in Lua 5.3 (lupa) after the lua/common files; status: {ok}", ""]
    g = L.globals()
    ser = L.execute(LUA_SER)
    inv = {}
    for enum in ("eComPrioName", "eUniquePrioName", "eCardName", "eValueName"):
        e = g[enum]
        if e is not None and L.eval("type")(e) == "table":
            inv[enum] = {int(v): str(k) for k, v in e.items() if isinstance(v, (int, float))}
    dct = g["DeckCardTbl"]
    if dct is not None:
        cards = inv.get("eCardName", {})
        lines.append(f"## DeckCardTbl ({len(dct)} rows): row, card name enum, id -> code / name, fields")
        for i in range(1, len(dct) + 1):
            row = dct[i]
            if row is None:
                continue
            cid = row["id"]
            try:
                cid_i = int(cid)
            except (TypeError, ValueError):
                cid_i = None
            fields = ser(row, 0)
            lines.append(f"{i:4} {cards.get(i, ''):22} {pool.code(cid_i) if cid_i else '':16} {pool.name(cid_i) if cid_i else '':40} {fields}")
        lines.append("")
    for tname, enum in (("ComPrioList", "eComPrioName"), ("UniquePrioList", "eUniquePrioName")):
        t = g[tname]
        if t is None:
            continue
        cols = inv.get(enum, {})
        head = ", ".join(cols[k] for k in sorted(cols)) if cols else "(column names not defined in this chunk / common files)"
        lines.append(f"## {tname} ({len(t)} rows; columns {head})")
        for i in range(1, len(t) + 1):
            lines.append(f"{i:4} {ser(t[i], 0)}")
        lines.append("")
    after = set(L.eval("(function() local t = {} for k in pairs(_G) do t[#t + 1] = k end return t end)()").values())
    rest = sorted(str(k) for k in after - before if str(k) not in ("DeckCardTbl", "ComPrioList", "UniquePrioList", "__c"))
    for k in rest:
        v = g[k]
        if L.eval("type")(v) == "function":
            continue
        lines.append(f"## {k}\n{ser(v, 0)}\n")
    return "\n".join(lines) + "\n"


def lua_paths(S, entries_tsv):
    """{(h1, h2): path or None} of every Lua chunk in the Super archive"""
    found = {}
    for n in range(10000):
        for kind in ("fight_ai", "fight_ai_var"):
            p = f"lua/fight_ai/{kind}_{n:04d}.bla"
            e = S.by_path(p)
            if e:
                found[e.key()] = p
    com = S.read(S.by_path("table/fight/fight_ai_comfiles.tbb"))
    for m in re.findall(rb"lua/[a-z0-9_/]+", com):
        e = S.by_path(m.decode() + ".bla")
        if e:
            found[e.key()] = m.decode() + ".bla"
    if entries_tsv.exists():
        for line in entries_tsv.read_text(encoding="utf-8").splitlines()[1:]:
            p = line.split("\t")
            if p[5] == "lua bytecode":
                k = (int(p[0], 16), int(p[1], 16))
                found.setdefault(k, p[2] if p[3] == "full" else None)
    return found


def do_lua(S, R, A, pool, out):
    lo = out / "lua_archive"
    for sub in ("bla", "dis", "tables"):
        (lo / sub).mkdir(parents=True, exist_ok=True)
    s_by = {e.key(): e for e in S.entries}
    r_by = {e.key(): e for e in R.entries}
    a_by = {e.key(): e for e in A.entries}
    paths = lua_paths(S, out.parent / "archive" / "entries.tsv")
    com = S.read(S.by_path("table/fight/fight_ai_comfiles.tbb"))
    common = [(m.decode(), S.read(S.by_path(m.decode() + ".bla"))) for m in re.findall(rb"lua/[a-z0-9_/]+", com) if S.by_path(m.decode() + ".bla")]
    rows = []
    for k, p in sorted(paths.items(), key=lambda x: (x[1] is None, x[1] or "", x[0])):
        data = S.read(s_by[k])
        stem = Path(p).stem if p else f"unnamed_{k[0]:08x}_{k[1]:08x}"
        folder = "common_" if p and p.startswith("lua/common/") else ""
        stem = folder + stem
        (lo / "bla" / f"{stem}.bla").write_bytes(data)
        try:
            f = luadump.load_bytes(data)
            (lo / "dis" / f"{stem}.txt").write_text(f"-- {p or '(unnamed)'}  {len(data)} bytes, Super archive ({LABEL})\n" + listing(f), encoding="utf-8")
        except Exception as ex:  # noqa: BLE001
            f = None
            (lo / "dis" / f"{stem}.txt").write_text(f"-- parse failed: {ex}\n", encoding="utf-8")
        st = {}
        for tag, by, arc in (("retail", r_by, R), ("play", a_by, A)):
            x = by.get(k)
            if x is None:
                st[tag] = ("new", "")
                continue
            old = arc.read(x)
            if old == data:
                st[tag] = ("same", "")
            else:
                try:
                    st[tag] = ("changed", diff_summary(f, luadump.load_bytes(old)) if f else "unparsed")
                except Exception as ex:  # noqa: BLE001
                    st[tag] = ("changed", f"diff failed: {ex}")
        if "var" in stem and f:
            try:
                (lo / "tables" / f"{stem}.txt").write_text(var_tables(data, common, pool), encoding="utf-8")
            except Exception as ex:  # noqa: BLE001
                (lo / "tables" / f"{stem}.txt").write_text(f"lupa run failed: {ex}\n", encoding="utf-8")
        fns = functions(f) if f else {}
        rows.append((p or f"(unnamed {k[0]:08x} {k[1]:08x})", stem, len(data), len(fns) - 1 if fns else 0, st["retail"], st["play"]))
    # AI files our play install has and Super lacks (our own AI numbers)
    play_only = []
    for n in range(10000):
        for kind in ("fight_ai", "fight_ai_var"):
            p = f"lua/fight_ai/{kind}_{n:04d}.bla"
            e = A.by_path(p)
            if e and e.key() not in s_by:
                play_only.append(p)
    with open(lo / "index.tsv", "w", encoding="utf-8") as fh:
        fh.write("path\tfile\tbytes\tfunctions\tvs_retail\tvs_play\tdiff_vs_retail\tdiff_vs_play\n")
        for p, stem, n, nf, (sr, dr), (sp, dp) in rows:
            fh.write(f"{p}\t{stem}\t{n}\t{nf}\t{sr}\t{sp}\t{dr}\t{dp}\n")
    c_r = collections.Counter(r[4][0] for r in rows)
    c_p = collections.Counter(r[5][0] for r in rows)
    L = ["# Lua in the DD2 Super mod archive", "",
         f"Every Lua 5.3 chunk of F:\\DD2 Super mod\\app ({LABEL}), found by name (lua/fight_ai/fight_ai[_var]_NNNN.bla, the",
         "lua/common list of table/fight/fight_ai_comfiles.tbb) and by content (`\\x1bLua` in ../../archive/entries.tsv).", "",
         "- bla/ = the raw files (common_*.bla = lua/common/*), dis/ = full listings (every function, nested closures; luadis.fmt),",
         "  tables/ = each fight_ai_var file run in Lua 5.3 (lupa, after the lua/common files) with its DeckCardTbl / ComPrioList /",
         "  UniquePrioList printed, card ids resolved to THEIR codes + names.",
         "- index.tsv = one row per file with vs_retail / vs_play status and a per-function diff summary.",
         "- retail = I:\\Dear Days 2 Modded\\app, play = I:\\Dear Days 2 Author\\app (author package + our tester pack).", "",
         f"{len(rows)} files. vs retail: " + ", ".join(f"{k} {v}" for k, v in c_r.most_common()) +
         ". vs play: " + ", ".join(f"{k} {v}" for k, v in c_p.most_common()) + ".", "",
         "Their main CPU AI does NOT live here: it is Lua compiled into their dinput8.dll (../../features/cpu_ai_lua/), layered over",
         "these game files at run time.", "",
         "## Changed or new vs retail", "", "| file | vs retail | vs play | what changed vs retail |", "| --- | --- | --- | --- |"]
    for p, stem, n, nf, (sr, dr), (sp, dp) in rows:
        if sr != "same":
            L.append(f"| {p} | {sr} | {sp} | {dr.replace('|', '/')} |")
    L += ["", f"## AI files only in our play install ({len(play_only)})", "",
          "Our own CPU AI numbers (own AI 6NNN, F7 versions 5NNN, trained retail overrides live in the play install as well):", "",
          ", ".join(Path(p).stem for p in play_only) or "(none)"]
    (lo / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"lua: {len(rows)} files, vs retail {dict(c_r)}, vs play {dict(c_p)}, play-only {len(play_only)}", flush=True)
    return rows, play_only


# ---------------------------------------------------------------- recipes
def recipes(arc):
    """{reg: {recipe id: (header tuple, [(card id, count)])}}"""
    out = {}
    for reg, name in REGS.items():
        e = arc.by_path(RECIPE.format(name))
        out[reg] = {}
        if not e:
            continue
        t = tbb.Tbb(arc.read(e))
        for k, r in enumerate(t.sections[0].rows):
            h = struct.unpack_from("<18H", bytes(r), 0)
            cards = [struct.unpack_from("<HH", bytes(x), 0) for x in t.sections[k + 1].rows] if k + 1 < len(t.sections) else []
            out[reg][h[0]] = (h, cards)
    return out


def cpu_list(arc):
    """{(reg, recipe id): [(character, level)]} from achievement.tbb section 1 (12 u16: chara, regulation, .., [7..10] recipes)"""
    e = arc.by_path(ACHIEVEMENT)
    out = collections.defaultdict(list)
    if not e:
        return out
    for r in tbb.Tbb(arc.read(e)).sections[1].rows:
        v = struct.unpack_from(f"<{len(bytes(r)) // 2}H", bytes(r), 0)
        if len(v) < 11:
            continue
        for slot in range(4):
            if v[7 + slot]:
                out[(v[1], v[7 + slot])].append((v[0], LEVELS[slot]))
    return out


def signature(pool, h, cards):
    c = collections.Counter()
    for cid, n in cards:
        c[pool.code(cid)] += n
    for cid in h[9:13]:
        if cid:
            c["ride:" + pool.code(cid)] += 1
    return tuple(sorted(c.items()))


def do_decks(S, R, A, pools, chara, chara_p, ai_status, out):
    od = out / "cpu_decks"
    if od.exists():
        shutil.rmtree(od)
    for reg in REGS.values():
        (od / reg).mkdir(parents=True, exist_ok=True)
    rs, rr, ra = recipes(S), recipes(R), recipes(A)
    users, users_r, users_a = cpu_list(S), cpu_list(R), cpu_list(A)
    ps, pr, pa = pools
    sig_r = {(reg, signature(pr, *v)): rid for reg in rr for rid, v in rr[reg].items()}
    sig_a = {(reg, signature(pa, *v)): rid for reg in ra for rid, v in ra[reg].items()}
    tsv = ["regulation\trecipe\tcharacter\tcharacter_name\tcpu_list\tvanguard\tvanguard_name\tai_file\tai_vs_retail\tcards\tvs_retail\tvs_play\tbuildable_play\tfile"]
    counts = collections.Counter()
    for reg, rmap in rs.items():
        for rid, (h, cards) in sorted(rmap.items()):
            sig = signature(ps, h, cards)

            def status(ref, sigs, tag):
                if rid in ref.get(reg, {}):
                    hh, cc = ref[reg][rid]
                    if signature(pools[1] if tag == "retail" else pools[2], hh, cc) == sig:
                        return f"same as {tag} {rid}"
                    other = sigs.get((reg, sig))
                    return f"changed (same cards as {tag} {other})" if other else "changed"
                other = sigs.get((reg, sig))
                return f"new id (same cards as {tag} {other})" if other else "new"
            vr, vp = status(rr, sig_r, "retail"), status(ra, sig_a, "play")
            used = users.get((reg, rid), [])
            ch = used[0][0] if used else h[4]          # the CPU list's character (header field 4 is off by one for their fan fighters)
            cname = chara.get(ch, "") if used else "not on CPU list"

            g3 = h[3] or (h[12] if len(h) > 12 else 0)
            van = ps.code(g3) if g3 else ""
            vname = ps.name(g3) if g3 else ""
            ai = h[14]
            ai_file = f"fight_ai_{ai:04d}" if ai else "fight_ai_0099 (field 0 = fallback)"
            ai_st = ai_status.get(f"lua/fight_ai/fight_ai_{ai:04d}.bla" if ai else "lua/fight_ai/fight_ai_0099.bla", "missing (falls back to 0099)")
            used_s = "; ".join(f"{chara.get(c, c)} ({lv})" for c, lv in used) or "not on the CPU list (shop / trial / Yuki deck)"
            counts["on_cpu_list" if used else "off_list"] += 1
            counts["new_vs_retail" if vr.startswith("new") else "changed_vs_retail" if vr.startswith("changed") else "same_vs_retail"] += 1
            counts["new_vs_play" if vp.startswith("new") else "changed_vs_play" if vp.startswith("changed") else "same_vs_play"] += 1
            fname = f"{rid:04d} - {safe(cname or ('character ' + str(ch)))} - {safe(vname or van or 'deck')}.txt"
            n = sum(c for _, c in cards)
            missing = sorted({ps.code(x) for x, _ in cards} | {ps.code(x) for x in h[9:13] if x}) 
            missing = [c for c in missing if c not in pa.by_code]
            counts["buildable_play" if not missing else "not_buildable_play"] += 1
            lines = [f"recipe {rid} ({REGS[reg]})   {LABEL}", f"character {ch} {chara.get(ch, '')} (header field 4 = {h[4]})", f"CPU list: {used_s}",
                     f"AI file: {ai_file}  [{ai_st}]", f"vanguard shown: {van} {vname}",
                     f"vs retail: {vr}", f"vs play (author package + our tester pack): {vp}",
                     "buildable with our play pool (by code): " + ("yes" if not missing else "no, missing " + " ".join(missing)),
                     "header u16 x18: " + " ".join(str(x) for x in h), ""]
            ride = [x for x in h[9:13] if x]
            if ride:
                lines.append("ride (header 9..12):")
                lines += [f"  G{i}  {ps.code(x):18} {ps.name(x)}" for i, x in enumerate(h[9:13]) if x]
                lines.append("")
            main = [(cid, c) for cid, c in cards if ps.cards.get(cid, (0, 0, 0))[2] < 4]
            gz = [(cid, c) for cid, c in cards if ps.cards.get(cid, (0, 0, 0))[2] >= 4]
            for title, part in ((f"main deck ({sum(c for _, c in main)})", main), (f"G zone ({sum(c for _, c in gz)})", gz)):
                if not part:
                    continue
                lines.append(title + ":   count  code  grade  name")
                for cid, c in sorted(part, key=lambda x: (-ps.cards.get(x[0], (0, 0, 0))[2], ps.code(x[0]))):
                    g = ps.cards.get(cid, ("", "", "?"))[2]
                    lines.append(f"  {c}x  {ps.code(cid):18} G{g}  {ps.name(cid)}")
                lines.append("")
            (od / REGS[reg] / fname).write_text("\n".join(lines), encoding="utf-8")
            tsv.append(f"{REGS[reg]}\t{rid}\t{ch}\t{cname}\t{used_s}\t{van}\t{vname}\t{ai_file}\t{ai_st}\t{n}\t{vr}\t{vp}\t{'yes' if not missing else 'no: ' + ' '.join(missing)}\t{REGS[reg]}/{fname}")
    (od / "cpu_decks.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    # characters on their CPU list vs retail / play
    lst = collections.defaultdict(set)
    for name, u in (("super", users), ("retail", users_r), ("play", users_a)):
        for (reg, rid), us in u.items():
            for c, lv in us:
                lst[name].add((reg, c, lv, rid))
    total = sum(len(v) for v in rs.values())
    L = ["# CPU decks of the DD2 Super mod", "",
         f"Every deck recipe of table/common/deck_recipe/deck_recipe_{{standard,vintage}}.tbb in their archive ({LABEL}): {total} recipes",
         f"({len(rs[1])} standard, {len(rs[2])} vintage). One file per recipe in standard/ and vintage/: `<recipe> - <character> - <vanguard>.txt`",
         "(recipes have no names in the game data; the vanguard is header field 3, the card shown on the CPU plate).", "",
         "- CPU list = table/achievement/achievement.tbb section 1: per character and regulation four deck slots, hardest first",
         "  (very hard / hard / normal / easy). A recipe not on it is a shop trial deck, a story deck, or unused.",
         "- AI file = recipe header field 14 (0 = the generic fight_ai_0099). The status in brackets is that Lua file's status vs retail.",
         "  Their DLL Lua AI runs on top of these files for every CPU deck (../../features/cpu_ai_lua/).",
         "- vs retail / vs play: same id + same cards (by card CODE, ride included) = same; `new id (same cards as ...)` finds the",
         "  identical list under another id.", "",
         "Counts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), "",
         f"CPU list rows (character, level, recipe): Super {len(lst['super'])}, retail {len(lst['retail'])}, play {len(lst['play'])}.",
         f"In Super but not retail: {len(lst['super'] - lst['retail'])}; in Super but not in play: {len(lst['super'] - lst['play'])};"
         f" in play but not in Super: {len(lst['play'] - lst['super'])}.", "",
         "## Super CPU list", "", "| regulation | character | level | recipe | in retail | in play |", "| --- | --- | --- | ---: | --- | --- |"]
    for reg, c, lv, rid in sorted(lst["super"]):
        L.append(f"| {REGS.get(reg, reg)} | {c} {chara.get(c, '')} | {lv} | {rid} | {'yes' if (reg, c, lv, rid) in lst['retail'] else 'no'} | {'yes' if (reg, c, lv, rid) in lst['play'] else 'no'} |")
    L += ["", "## On our play list but not on theirs", ""]
    for reg, c, lv, rid in sorted(lst["play"] - lst["super"]):
        L.append(f"- {REGS.get(reg, reg)} {c} {chara_p.get(c, '')} {lv}: recipe {rid}")
    (od / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"decks: {total} recipes, {dict(counts)}", flush=True)
    return counts, total


# ---------------------------------------------------------------- deck pool
def source_of(deck_id):
    p = deck_id.split("-")
    s = p[0]
    if len(p) > 2 and not re.search(r"\d", p[1]):
        s += "-" + p[1]
    return s


def parse_cards(s):
    c = collections.Counter()
    for part in filter(None, s.split(",")):
        if "*" in part:
            cid, n = part.split("*")
            c[int(cid)] += int(n)
        else:
            c[int(part)] += 1
    return c


def do_pool(ps, pa, out):
    op = out / "deck_pool"
    if op.exists():
        shutil.rmtree(op)
    TIERS = {"0": "top", "1": "official", "2": "player/DeckLog", "3": "game", "4": "composed", "5": "composed (5)"}
    FMT = {"1": "Standard", "2": "Vintage"}
    groups = collections.defaultdict(list)
    tsv = ["deck_id\tformat\ttier\tflags\tnation\tname\tsource_group\tcards\tbuildable_play\tbuildable_by_name\tmissing_codes\tsource"]
    our_names = {(c[1].lower(), c[2], c[6]) for c in pa.cards.values() if c[1]}   # same name + grade + regulation
    ok = collections.Counter()
    ok_name = collections.Counter()
    tot = collections.Counter()
    miss_codes = collections.Counter()
    for line in DECKS_TSV.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        f = line.split("\t")
        f += [""] * (11 - len(f))
        did, fmt, tier, flags, nation, key, name, ride, main, g, src = f[:11]
        ride_ids = [int(x) for x in ride.split(",") if x.strip().isdigit()]
        mc, gc = parse_cards(main), parse_cards(g)
        codes = {ps.code(x) for x in list(mc) + list(gc) + ride_ids}
        missing = sorted(c for c in codes if c not in pa.by_code)
        for c in missing:
            miss_codes[c] += 1
        fm = FMT.get(fmt, fmt)
        tot[fm] += 1
        ok[fm] += not missing
        by_name = all(ps.by_code.get(c) and (ps.name(ps.by_code[c][0]).lower(), ps.cards[ps.by_code[c][0]][2], ps.cards[ps.by_code[c][0]][6]) in our_names
                      for c in missing)   # reprint / parallel codes; an id unknown to their own pool (?idN) never counts
        ok_name[fm] += by_name
        grp = source_of(did)
        groups[(fm, grp)].append((did, tier, flags, nation, name, ride_ids, mc, gc, src, missing))
        tsv.append(f"{did}\t{fm}\t{TIERS.get(tier, tier)}\t{flags}\t{nation}\t{name}\t{grp}\t{sum(mc.values()) + sum(gc.values())}\t"
                   f"{'yes' if not missing else 'no'}\t{'yes' if by_name else 'no'}\t{' '.join(missing)}\t{src}")
    for (fm, grp), decks in groups.items():
        d = op / fm
        d.mkdir(parents=True, exist_ok=True)
        L = [f"# {fm} decks, source group '{grp}' ({len(decks)} lists) from F:\\DD2 Super mod\\VGDD2Mod_decks.tsv; card ids are theirs, shown as code + name ({LABEL})", ""]
        for did, tier, flags, nation, name, ride_ids, mc, gc, src, missing in decks:
            L.append(f"== {did}  {name}  (tier {TIERS.get(tier, tier)}, nation {nation}, flags {flags})")
            if src:
                L.append(f"   source: {src}")
            L.append(f"   buildable with our play pool: {'yes' if not missing else 'NO, missing ' + ' '.join(missing)}")
            if ride_ids:
                L.append("   ride: " + " / ".join(f"{ps.code(x)} {ps.name(x)}" for x in ride_ids))
            for title, cc in (("main", mc), ("G", gc)):
                if cc:
                    L.append(f"   {title} ({sum(cc.values())}):")
                    for cid, n in sorted(cc.items(), key=lambda x: (-ps.cards.get(x[0], (0, 0, 0))[2], ps.code(x[0]))):
                        L.append(f"     {n}x {ps.code(cid):18} G{ps.cards.get(cid, ('', '', '?'))[2]}  {ps.name(cid)}")
            L.append("")
        (d / f"{safe(grp)}.txt").write_text("\n".join(L), encoding="utf-8")
    (op / "deck_pool.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    R = ["# Their deck pool (VGDD2Mod_decks.tsv)", "",
         f"{sum(tot.values())} lists ({', '.join(f'{k} {v}' for k, v in tot.items())}; the file header still says 6324: stale).",
         "Their DLL draws CPU / Yuki random decks from it (../../features/cpu_fight/YukiDeck.md). Split here by format and source",
         "group (the deck id prefix: jp-rcp = official JP recipes, dl / dl-en = DeckLog, prem-* = Premium (vintage) lists, gb* / cms /",
         "cmp = composed by their bots, game = game decks, vr = vintage records, p13..p19-officialjp = official vintage era lists ...).", "",
         "Buildable = every card code of the list (main + G + ride) exists in our play install (I:\\Dear Days 2 Author: author",
         "package + our tester pack), matched by CODE (their ids differ from ours).", "",
         "Buildable by name = the missing codes are reprints / parallels of cards we have under another code (same English name).", "",
         "| format | lists | buildable by code | buildable by code or same name |", "| --- | ---: | ---: | ---: |"]
    for k in tot:
        R.append(f"| {k} | {tot[k]} | {ok[k]} ({100 * ok[k] / max(1, tot[k]):.0f} %) | {ok_name[k]} ({100 * ok_name[k] / max(1, tot[k]):.0f} %) |")
    R += ["", "Most-missing card codes (lists blocked by each):", ""]
    R += [f"- {c} {ps.name(ps.by_code[c][0]) if ps.by_code.get(c) else ''}: {n}" for c, n in miss_codes.most_common(40)]
    R += ["", "Files: deck_pool.tsv (one row per list, buildable + missing codes), Standard/ and Vintage/<source group>.txt (readable lists).",
          "tools/vgsim/data/super_decks.json holds 3,752 of these lists already mapped to our ids (2026-11-13)."]
    (op / "README.md").write_text("\n".join(R) + "\n", encoding="utf-8")
    print(f"pool: {dict(tot)} buildable {dict(ok)} by name {dict(ok_name)}", flush=True)
    return tot, ok


def main():
    out = OUT
    out.mkdir(parents=True, exist_ok=True)
    S = lpkg.Archive(str(sad.SUPER / "app"))
    R = lpkg.Archive(str(sad.RETAIL / "app"))
    A = lpkg.Archive(str(sad.PLAY / "app"))
    fix = sad.fix54_blobs()
    if not fix:
        print(f"installed tables ({LABEL})", flush=True)
    ps = pool_of(S, fix)
    pr = pool_of(R)
    pa = pool_of(A)
    print(f"pools: super {len(ps.cards)}, retail {len(pr.cards)}, play {len(pa.cards)}", flush=True)
    sec = tbb.Tbb(sad.read_path(S, COMMON_EN, fix)).sections[1]
    chara = {sec.first + i: s for i, s in enumerate(sec.strings) if s}
    sec = tbb.Tbb(A.read(A.by_path(COMMON_EN))).sections[1]
    chara_p = {sec.first + i: s for i, s in enumerate(sec.strings) if s}      # OUR names: the numbers differ from theirs
    (out / "cpu_decks").mkdir(parents=True, exist_ok=True)
    clash = [f"{n}: theirs {chara.get(n, '-')} / ours {chara_p.get(n, '-')}" for n in sorted(set(chara) | set(chara_p))
             if chara.get(n) != chara_p.get(n)]
    rows, play_only = do_lua(S, R, A, ps, out)
    ai_status = {r[0]: r[4][0] for r in rows}
    do_decks(S, R, A, (ps, pr, pa), chara, chara_p, ai_status, out)
    with open(out / "cpu_decks" / "README.md", "a", encoding="utf-8") as f:
        f.write(f"\n## Character numbers that differ (common.mbb section 1, theirs vs our play install)\n\n"
                "The Super CPU list's `in play` column compares by number, so a fighter we have under another number shows `no`.\n\n"
                + "\n".join("- " + x for x in clash) + "\n")
    do_pool(ps, pa, out)


if __name__ == "__main__":
    main()
