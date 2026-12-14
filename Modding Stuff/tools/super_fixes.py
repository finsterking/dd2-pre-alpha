"""DD2 Super mod changelogs (FIX4..FIX54, FIX20.5, P22AC, P22DB) -> one row per bullet + a fix-by-fix comparison with ours.

Read-only on F:\\DD2 Super mod and the patch READMEs. Writes only:
  F:\\DD2 Super Mod Data\\changelog\\fixes.tsv, rulings.tsv, README.md
  F:\\DD2 Super Mod Data\\00_comparison\\fixes_vs_ours.tsv, fixes_vs_ours.md
(features_vs_ours.md is hand-written, not made here.)

Run (pickles are small, but keep the house cap):
  C:/Python314/python.exe -X utf8 tools/capped.py --mb 6144 -- C:/Python314/python.exe -E -X utf8 tools/super_fixes.py

Matching, strongest first:
  super_id = our spec row says "from": "super:<their id>#<n>" and their bullet names that id#n (ids are stable inside
             their mod, so this is row-exact even though our card ids differ);
  code     = a card code in the bullet is in our set specs / the author pool (carddb_author.pkl) / our install pool;
  name     = no code: an English card name of our pools appears in the bullet (longest match, >= 10 letters).
Numbers: only retail-range numbers are compared with ours (event <= 466, cond <= 363, action <= 422, header keyword);
their op / cond / timing numbers above that, EXF, who, zone, mode, cost are THEIR numbering and are only listed.
"""
import bisect
import csv
import json
import pickle
import re
import sys
from collections import defaultdict
from pathlib import Path

MS = Path(r"I:\Dear Days 2 Modded\Modding Stuff")
sys.path.insert(0, str(MS / "tools"))           # pickles hold vgsim.carddb classes
DATA = Path(r"F:\DD2 Super Mod Data")
READMES = [("P22DB_patch_20261123", DATA / "changelog" / "P22DB_patch_20261123" / "README.txt"),
           ("FIX56_patch_20261203", DATA / "changelog" / "FIX56_patch_20261203" / "README.txt"),   # cumulative FIX24..FIX56 (replaces FIX54's)
           ("FIX64_patch_20261206", DATA / "changelog" / "FIX64_patch_20261206" / "README.txt")]   # FIX57..FIX64 only
OUT_LOG = DATA / "changelog"
OUT_CMP = DATA / "00_comparison"
POOLS = {"author": MS / "tools" / "vgsim" / "cache" / "carddb_author.pkl",
         "install": MS / "tools" / "vgsim" / "cache" / "carddb.pkl"}
ENGINE_DIRS = {"ours": MS / "engine" / "src",                      # our dinput8 engine (author code + ours)
               "ours-G-test": MS / "bench_genginee" / "engine_g",  # G pieces behind DD2_G_TEST (gc1.c keyword gate ...)
               "author-13.3.5": Path(r"I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.3.5\source\engine")}   # newest author engine (DZ-BT13.3.5, 12-07)
EXTRA_SRC = [MS / "tools" / "addon" / "make_addon_engine.py"]       # kw_gate hunk over the author's ms3_kw_active
NATIVE_MAX = {"timing": 466, "cond": 363, "op": 422}              # tools/vgsim/data/exe_events / exe_conditions / exe_actions

PATCH_RE = re.compile(r"^(FIX\d+(?:\.\d+)?|P22AC|P22DB):\s*(.*)$")
CODE_RE = re.compile(r"(?<![\w/])([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*)/([A-Za-z]*\d+[A-Za-z]*)\b")
NUM_RE = re.compile(r"\b(op|cond|timing|keyword|EXF|who|zone|mode|cost|status|type|ext_filter|ePosition|purpose)"
                    r"(?:\s*==)?\s*:?\s*(\d+)((?:\s*(?:->|/|,|\.\.)\s*(?:(?:op|cond|timing|zone|who|type)\s*:?\s*)?\d+)*)")
ADDR_RE = re.compile(r"\b0x14[0-9A-Fa-f]{7}\b|VGDD2\.exe\+0x[0-9A-Fa-f]+|\b0x3[0-9A-Fa-f]{5}\b")
SRC_RE = re.compile(r"\b[A-Za-z0-9_]+\.(?:inc\.c|c|h|lua|py|tbb)\b")
SID_RE = re.compile(r"((?:\b\d{4,5}(?:\.\.\d{4,5})?\b[\s,/&]*(?:and\s+)?)+)#(\d+)((?:\s*/\s*#\d+)*)")


def norm_addr(a):
    a = a.strip()
    if a.lower().startswith("vgdd2.exe+"):
        return 0x140000000 + int(a.split("+")[1], 16)
    v = int(a, 16)
    return v if v >= 0x140000000 else 0x140000000 + v


# ---------------------------------------------------------------- parse the READMEs

def parse_readme(tag, path, text=None):
    """-> (rows, rulings). A row = one leaf bullet; group headers ('- X:' with '*' children) prefix their leaves,
    deeper '-' bullets (FIX19 Valkerion) fold into the leaf above."""
    items, rulings, patch, title, mode = [], [], None, "", "fix"
    for raw in (text if text is not None else path.read_text(encoding="utf-8")).splitlines():
        line = raw.rstrip()
        s = line.strip()
        if s.startswith("NOT CHANGED"):
            mode = "ruling"
            continue
        if s.startswith(("WHO NEEDS IT", "HOW TO APPLY", "WHAT IT CHANGES")):
            mode = "stop"
            continue
        if mode == "stop" or not s or set(s) <= {"="}:
            continue
        if mode == "ruling":
            if s.startswith("- "):
                rulings.append({"source": tag, "text": s[2:]})
            elif rulings:
                rulings[-1]["text"] += " " + s
            continue
        m = PATCH_RE.match(line)
        if m:
            patch, title = m.group(1), m.group(2).rstrip(":").strip()
            continue
        if patch is None:
            continue
        ind = len(line) - len(line.lstrip())
        if s[:2] in ("- ", "* "):
            items.append({"patch": patch, "title": title, "indent": ind, "mark": s[0], "text": s[2:].strip()})
        elif items:
            items[-1]["text"] += " " + s
    rows, header, last = [], None, None
    for i, it in enumerate(items):
        nxt = items[i + 1] if i + 1 < len(items) else None
        if it["mark"] == "-" and nxt and nxt["patch"] == it["patch"] and nxt["indent"] > it["indent"] and nxt["mark"] == "*":
            header = it                                   # group header
            continue
        if it["mark"] == "-" and last and last["patch"] == it["patch"] and it["indent"] > last["indent"]:
            last["text"] += " | " + it["text"]           # sub-sub bullet
            continue
        if it["mark"] == "-" or (header and header["patch"] != it["patch"]):
            header = None if it["mark"] == "-" else header
        grp = header["text"].rstrip(":") if (header and it["mark"] == "*" and header["patch"] == it["patch"]) else ""
        last = {"source": tag, "patch": it["patch"], "patch_title": it["title"], "group": grp, "text": it["text"],
                "indent": it["indent"]}
        rows.append(last)
    seen = set()                                      # FIX56's README prints the FIX55 block twice
    rows = [r for r in rows if (k := (r["patch"], r["group"], r["text"])) not in seen and not seen.add(k)]
    n = defaultdict(int)
    for r in rows:
        n[r["patch"]] += 1
        r["id"] = f'{r["patch"]}-{n[r["patch"]]}'        # '-' because FIX20.5 is itself a patch name
    return rows, rulings


def extract(r):
    t = (r["group"] + " :: " if r["group"] else "") + r["text"]
    plain = t.replace("`", "")
    codes = []
    for a, b in CODE_RE.findall(plain):
        if not re.search(r"[A-Z]", a) or a in ("CR", "Q", "JP", "EN"):
            continue
        c = f"{a}/{b}"
        if c not in codes:
            codes.append(c)
    sids = []
    for ids, n0, more in SID_RE.findall(CODE_RE.sub(" ", plain)):     # card codes out first (V-PR/0426 is not an id)
        abil = [int(n0)] + [int(x) for x in re.findall(r"#(\d+)", more)]
        for tok in re.findall(r"\d{4,5}(?:\.\.\d{4,5})?", ids):
            if ".." in tok:
                a, b = map(int, tok.split(".."))
                rng = range(a, b + 1) if 0 < b - a < 60 else (a, b)
            else:
                rng = (int(tok),)
            for x in rng:
                for k in abil:
                    if (x, k) not in sids:
                        sids.append((x, k))
    native, theirs = [], []
    for word, n0, chain in NUM_RE.findall(plain):
        nums = [int(n0)] + [int(x) for x in re.findall(r"\d+", chain)]
        for v in nums:
            tag = f"{word} {v}"
            mx = NATIVE_MAX.get(word)
            is_native = (mx is not None and v <= mx) or (word == "keyword" and v <= 63) or \
                        (word == "type" and v <= 34 and re.search(r"type:?\s*\d+\s*\((?:grade|power|`?Friend)", plain) is not None)
            (native if is_native else theirs).append(tag)
    addrs = sorted({norm_addr(a) for a in ADDR_RE.findall(plain)})
    srcs = sorted(set(SRC_RE.findall(plain)))
    r.update(codes=codes, sids=sids, native=sorted(set(native), key=native.index),
             theirs=sorted(set(theirs), key=theirs.index), addrs=addrs, srcs=srcs, era=era_of(codes, plain),
             kind=kind_of(r, r["text"].replace("`", "")))   # leaf only: a group title ('... Crash Fix') is not every leaf's kind


def era_of(codes, text):
    eras = []
    for c in codes:
        p = c.split("/")[0]
        e = ("G" if p.startswith("G-") else "V" if p.startswith(("V-", "VGT-V")) else
             "D/Standard" if p.startswith(("D-", "DZ-")) else "vintage")
        if e not in eras:
            eras.append(e)
    for pat, e in ((r"\bStandard\b", "D/Standard"), (r"V-Series|V-Era|V-Premium", "V"), (r"G-Era|G-era|G unit|Stride", "G"),
                   (r"Vintage|Premium|Clan Fight", "vintage")):
        if not codes and re.search(pat, text) and e not in eras:
            eras.append(e)
    return eras


def kind_of(r, t):
    k = []
    if re.search(r"crash|0xC0000|access violation|stack-overflow|soft-?lock|infinite (?:Ride )?loop|freez", t, re.I):
        k.append("crash")
    if r["patch"] in ("P22AC", "P22DB", "FIX20.5") or re.search(r"^New products|New regional|join the roster|new nation", t):
        k.append("new content")
    if re.search(r"\bCPU\b|\bAI\b|\.lua\b", t):
        k.append("AI")
    if re.search(r"\bUI\b|popup|visual|3D|badge|camera|cursor|English (?:text|names)|prompt text|card art|cut-in|"
                 r"Deck Editor|Edit Deck|Main Menu|highlight|inspection|text box|mouse|gamepad|portrait", t, re.I):
        k.append("UI")
    if not k or (k == ["AI"] and re.search(r"fixed|now (?:properly )?(?:trigger|work|activate)", t)) or \
            (k == ["UI"] and re.search(r"\b(?:op|cond|timing) \d", t)):
        k.insert(0 if "crash" not in k else 1, "rules bug")
    return "+".join(k)


# ---------------------------------------------------------------- our side

def load_specs():
    by_code, by_sid, names = defaultdict(list), defaultdict(list), {}
    for p in (MS / "sets").glob("*/cards/**/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        code, st = d.get("code"), p.relative_to(MS / "sets").parts[0]
        if not isinstance(code, str):
            continue
        by_code[code.upper()].append(st)
        if d.get("name"):
            names.setdefault(d["name"], set()).add(code)
        for i, ab in enumerate(d.get("abilities") or []):
            m = re.match(r"super:(\d+)#(\d+)", str(ab.get("from", ""))) if isinstance(ab, dict) else None
            if m:
                edited = sorted({k.split(".")[-1].split("[")[0] for k in (ab.get("set") or {})})
                by_sid[(int(m.group(1)), int(m.group(2)))].append(
                    {"set": st, "code": code, "abil": i, "edited": edited, "note": str(ab.get("_note", ""))[:200],
                     "path": str(p)})
    return by_code, by_sid, names


def load_pool(path):
    db = pickle.load(open(path, "rb"))
    return {c.id: c for c in db["cards"].values()}


def engine_index():
    """every 0x14xxxxxxx in our / the author's engine C files (+ make_addon_engine.py): sorted [(addr, where)]"""
    idx = []
    files = [(lbl, f) for lbl, d in ENGINE_DIRS.items() if d.exists() for f in sorted(d.glob("*.[ch]"))]
    files += [("ours-addon", f) for f in EXTRA_SRC if f.exists()]
    for lbl, f in files:
        for ln, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for a in re.findall(r"0x14[0-9a-fA-F]{7}\b", line):
                idx.append((int(a, 16), f"{lbl}:{f.name}:{ln}"))
    idx.sort()
    return idx


def engine_hits(idx, addr, near=0x100):
    keys = [a for a, _ in idx]
    exact = [w for a, w in idx[bisect.bisect_left(keys, addr):bisect.bisect_right(keys, addr)]]
    lo, hi = bisect.bisect_left(keys, addr - near), bisect.bisect_right(keys, addr + near)
    nearby = sorted({(abs(a - addr), a, w) for a, w in idx[lo:hi] if a != addr})
    return exact, [(a, w) for _, a, w in nearby]


def dedupe_where(ws, n=3):
    """one hit per file label (ours / ours-G-test / author), first n"""
    seen, out = set(), []
    for w in ws:
        k = w.rsplit(":", 1)[0]
        if k not in seen:
            seen.add(k)
            out.append(w)
    return out[:n]


# ---------------------------------------------------------------- row scans for native shapes (FIX -> our rows)

def scans(pool, ours_codes):
    """Retail-number shapes their fixes corrected, looked for in our pool (author pool = what our players run)."""
    out = defaultdict(list)

    def add(key, c, a, why=""):
        out[key].append(f'{c.code}#{a.index}{"*" if c.code.upper() in ours_codes else ""}{(" " + why) if why else ""}')

    for c in sorted(pool.values(), key=lambda c: c.code):
        txt = c.text or ""
        for a in c.abilities:
            evs = [e & 0xFFFF for e in (a.events or ())]
            st = a.st or []
            conds = [(si, cd) for si, s in enumerate(st) for cd in s.get("conditions", [])]
            acts = [(si, ef.get("action")) for si, s in enumerate(st) for ef in s.get("effects", [])]
            kinds = {cd.get("kind") for _, cd in conds}
            # FIX41: cond 19 (in hand this turn?) is cleared by an op 12 shuffle earlier in the ability -> use 160
            shuf = [si for si, ac in acts if ac == 12]
            if shuf and any(cd.get("kind") == 19 and si > min(shuf) for si, cd in conds):   # a step's conditions run before its effects
                add("FIX41:cond19_after_shuffle", c, a, "retail" if a.source == "retail" else "")
            # FIX53: cond 250 = "your VANGUARD has not hit this turn" used for "this unit's attack does not hit"
            if 250 in kinds and re.search(r"this unit's attack does not hit|attack (?:of this unit )?does not hit", txt, re.I):
                add("FIX53:cond250_for_this_unit", c, a)
            # FIX30: cond 139 is RC-only in the exe; on a VC-header ability it never passes
            circ = a.hdr.get("circle", 0) if a.hdr else 0
            if 139 in kinds and (circ & 0xFFFF == 1 or circ >> 16 == 1):
                add("FIX30:cond139_on_VC", c, a)
            # FIX49: event 144 (retired, any cause) on a 'retired ... by your card's ability' text -> 199
            if 144 in evs and re.search(r"retired[^.]{0,40}by (?:the )?(?:ability|effect) of your card|retired from \S+ by your card's ability",
                                        txt, re.I):
                add("FIX49:event144_for_by_ability", c, a)
            # FIX38: event 21 = end of the battle this unit BOOSTED (fired on the booster); "was boosted" = 107 (attacker)
            if 21 in evs and re.search(r"battle (?:that|in which) this unit was boosted", txt, re.I):
                add("FIX38:event21_for_was_boosted", c, a)
            if 21 in evs and re.search(r"When this unit boosts", txt) and not re.search(r"battle (?:that )?this unit boosted", txt):
                add("FIX20:event21_for_when_boosts", c, a)
            if 107 in evs and re.search(r"battle (?:that|in which) this unit boosted", txt, re.I) and \
                    not re.search(r"this unit was boosted", txt, re.I):
                add("FIX38:event107_for_boosted", c, a)
            # FIX51 / FIX52: filter 23 (grade !=) where the text says 'grade N or less'
            filt = []
            for s in st:
                for part in ("conditions", "selects", "costs"):
                    for e in s.get(part, []):
                        for fk in ("filter", "filter2", "filter3"):
                            if e.get(fk):
                                filt.append((e[fk], e.get(fk + "_value")))
            if any(f == 23 for f, _ in filt) and re.search(r"grade \d or less", txt, re.I) and \
                    not re.search(r"other than grade|not grade", txt, re.I):
                add("FIX51:filter23_for_or_less", c, a)
            # FIX52: cond 10 / 43 / 49 without a subject (their 'missing subject' sweep) - semantics to verify
            for _, cd in conds:
                if cd.get("kind") in (10, 43, 49) and not cd.get("subject") and not cd.get("zone"):
                    add("FIX52:cond10_43_49_no_subject", c, a, f'cond {cd.get("kind")}')
                    break
            # FIX19: GB3 header coded as keyword 17
            if a.keyword == 17 and re.search(r"\{GB:3\}|\[GB3\]|Generation Break 3", txt):
                add("FIX19:GB3_as_keyword17", c, a)
            # FIX28 / FIX30: header keyword 22 (Ritual), 35 (Dangerous Skill), 45 (Melody): exe gate kills > 34
            if a.keyword in (35,):
                add("FIX30:keyword35_closed_in_ours", c, a)
            if a.keyword == 22 and not a.active_value:
                add("FIX28:keyword22_empty_param", c, a)
            # FIX29: exposure to the GC-placement event 428 (their bug was a 2nd raise in their own code)
            if 428 in evs:
                add("FIX29:event428_users", c, a)
            # FIX45: cond 208 ('if CB was paid') they found broken
            if 208 in kinds:
                add("FIX45:cond208_users", c, a)
    return out


SCAN_FOR = {"FIX20": ["FIX20:event21_for_when_boosts"], "FIX41": ["FIX41:cond19_after_shuffle"], "FIX53": ["FIX53:cond250_for_this_unit"],
            "FIX30": ["FIX30:cond139_on_VC", "FIX30:keyword35_closed_in_ours"],
            "FIX49": ["FIX49:event144_for_by_ability"], "FIX38": ["FIX38:event21_for_was_boosted", "FIX38:event107_for_boosted"],
            "FIX51": ["FIX51:filter23_for_or_less"], "FIX52": ["FIX52:cond10_43_49_no_subject"],
            "FIX19": ["FIX19:GB3_as_keyword17"], "FIX28": ["FIX28:keyword22_empty_param"],
            "FIX29": ["FIX29:event428_users"], "FIX45": ["FIX45:cond208_users"]}
SCAN_ROW_HINT = {"FIX20:event21_for_when_boosts": r"Merry Block Dragon \(G-BT14/049","FIX41:cond19_after_shuffle": r"cond 19", "FIX53:cond250_for_this_unit": r"cond 250",
                 "FIX30:cond139_on_VC": r"cond 139", "FIX30:keyword35_closed_in_ours": r"keyword == 35",
                 "FIX49:event144_for_by_ability": r"timing 199", "FIX38:event21_for_was_boosted": r"21 -> 107",
                 "FIX38:event107_for_boosted": r"21 -> 107", "FIX51:filter23_for_or_less": r"type: 23",
                 "FIX52:cond10_43_49_no_subject": r"cond (?:10|43|49)", "FIX19:GB3_as_keyword17": r"keyword 17",
                 "FIX28:keyword22_empty_param": r"keyword 22", "FIX29:event428_users": r"timing 428",
                 "FIX45:cond208_users": r"cond 208"}

# hand-checked verdicts (2026-12-03, evidence read in our files / pool rows); keys = row id. Recheck when a set is rebuilt.
SB = "same bug likely in ours - check"
AF = "we already fixed / handle it"
TP = "technique worth porting"
NA = "not applicable (we lack the cards)"
CURATED = {
    "FIX38-4": (SB, "G-BT14/048#1 (g_bt14, super 17567#1) still on event 21; 21 = fired on the BOOSTER, 107 = on the boosted "
                    "attacker (vgsim engine.py _close_events 5496/5498, close_step_events 0x1400d067b / 0x1400d07cf); text says "
                    "'the battle that this unit was boosted' -> 107. Our spec _note even reads '(21)'"),
    "FIX53-1": (SB, "G-BT12/007#1 + G-BT12/S05#1 (g_bt12, super 16809#1, imported as is) use cond 250 = 'your VANGUARD has not "
                    "hit this turn' (memory vgdd2-engine-conditions: 250 = NOT history 10). Their fix is their own cond 376. "
                    "Retail has no RC 'this unit's attack did not hit' event (305 = VC attacker only; 255 has no fire site in "
                    "exe_fire_sites.json); candidate: the engine's event 667 'the attack of your unit did not hit' "
                    "(collab_qq.c, vgsim engine.py:5465) - remedy still open"),
    "FIX53-2": (SB, "G-BT12/077#1 Dokukakuji (super 16878#1, only a trigger filter remapped) has the same cond 250"),
    "FIX52-3": (SB, "PR/0343#0 Koralia (pr06_vintage_promos, super 26055#0 as is): select filter 1 value 16402 = BT08/003 "
                    "Arboros Dragon, Sephirot in our pool; the text wants 16404 = BT08/005 Blue Storm Dragon, Maelstrom"),
    "FIX28-1": (SB, "G-BT14/007#2 + S02#2 Dragabyss (g_bt14) are CONT rows with header keyword 22 and parameter 0; the exe "
                    "keyword test 0x140319200 (CheckKeyword) gets 22 unchanged in both our gates (add-on: make_addon_engine.py "
                    "KW_OPEN (50-99, 146-255); G test: gc1.c gc1_kw_map), so the row is probably never active. Our other Ritual "
                    "rows (g_td10, e.g. G-TD10/001#2) carry no kw-22 header and gate with kind-7 step conditions: same fix here"),
    "FIX20-5": (SB, "G-BT14/049#1 Merry Block (g_bt14, super 17568#1) is on event 21 = END of the battle this unit boosted; "
                    "text 'When this unit boosts' -> its +2000 per <Zodiac Time Beast> comes after the battle (their fix: "
                    "trigger when it boosts). Same family as FIX38-4 Metal Party"),
    "FIX41-5": ("low: probably their own artifact",
                "row scan FIX41:cond19_after_shuffle: 34 author-pool rows (14 in our sets) test cond 19 (result list "
                "AppendHand, sub_1402df470 type 0) in a step after an action 12 shuffle - but 20 RETAIL rows have the same "
                "shape (install pool: D-BT09/029, DZ-BT04/044 ..., D-PR/243), so 'the shuffle clears it' is most likely their "
                "own op 12 code. vgsim never clears the result list (interp.py:144). Verify only if a retail searcher is seen "
                "failing; vgsim names result type 0x1C (their cond 160) 'Reveal', not 'put into hand'"),
    "FIX44-1": (TP, "same softlock class as ours: tools/addon/patch_legion_heart_pick_auto_20261122.py (Stride onto a Legion: "
                    "the heart select could not be answered) is a stopgap rule pick, 'upgrade = our own overlay'. Their fix: "
                    "request[0x2AA] = 1 (forcePopupList) in select state 23 0x14015BC90 = the game's own clickable list"),
    "FIX11-1": (TP, "vanilla PC bug: a mouse click in the simultaneous-AUTO popup closes it without storing the picked index, "
                    "so the game resolves its default order. Affects every mouse player of ours; nothing in our engine. Their "
                    "DLL tag 'popup confirm mouse auto select' (features/_dll/strings.txt 0x30dfe8) is the place to read"),
    "FIX27-1": (AF, "our sheet writers fix the +0x2C colour offset when they grow a GTSH (donor_modtool/atlas.py COLOUR, "
                    "mod_pipeline/make_cpu_plate.py:166); our engine reads sheets, never extends them at run time"),
    "FIX27-2": (AF, "see FIX27-1; vgdd2_engine.c:3510 only reads Gtsf_Load's sheet layout (sprite bound)"),
    "FIX25-1": (AF, "cardfilter.c sprite bound (2026-12-01, memory sprite-bound-guard): draw 0x1403B7630 / size 0x1403B81E0 / "
                    "parts 0x1403B82D0 / part 0x1403B82B0 bounded + logged"),
    "FIX29-1": (AF, "not in ours: our only hook on the intercept call 0x140332B82 (author lbt02_e2.c:265) adds event 611 "
                    "'intercept in this column'; nothing re-raises 6 / 428. 10 pool rows use event 428 (5 ours)"),
    "FIX29-2": (AF, "see FIX29-1"),
    "FIX35-4": (AF, "the class (fight state kept because the FightMgr heap pointer is reused) is covered by engine_fight_reset "
                    "(vgdd2_engine.c:4842, called by replay.c at every fight setup) incl. bf_fight_reset (buddyfight.c)"),
    "FIX20-4": (AF, "trigger filters are ANDed by the exe (memory trigger-filters-anded): our rule = two trigger records, "
                    "vgsim oracle trigfilters flags NAMES2 on triggers. Their engine OR-join is the alternative"),
    "FIX23-4": (AF, "see FIX20-4 (trigger-filters-anded); a runtime OR-join like theirs would let the data stay one record"),
    "FIX13-3": (AF, "our G-TCB02/002#1 uses the author's action 701 (status 596), which never touches GC calls "
                    "(authors_repo/wt-coral/engine/bang_e1.c:33 'GC calls are FightActCallGuardian ... not affected')"),
    "FIX13-4": (NA, "PR/0480 Arc Saver Dragon is text-only in our pr06 set (no rows)"),
    "FIX20-10": (AF, "G-BT14/027 / G-CB07/020 (and siblings) use our event 1963 'discarded for a G guardian's call cost' "
                     "(super 17057#0 re-wired); their fix restores the same AUTO in their engine"),
    "FIX42-1": (TP, "G-CB07/015 + S11 Attractive Glow, Sandy are text-only in our g_cb07 ([CONT](Hand): may be discarded as a "
                    "[Heal] for a G guardian's cost). Their hook: SearchCondition::MatchTerm 0x14011CB70 + p9_filter_entry "
                    "0x1400B1E20 while a G guardian cost is evaluated"),
    "FIX44-4": (AF, "self-paralyze action 146: our rows already moved off duration 5 (G-TCB02/058#0 step 2 duration 4, "
                    "G-BT07/098#0 duration overridden); check the expiry in game once"),
    "FIX18-4": ("check our row against the same ruling",
                "our vintage Legion (legion.c header): effects 442 (record the Legion) run before 441 (attach the mate), so "
                "0 mates still uses it while that vanguard stays (cond 1007); D-Legion leaders are the author's"),
    "FIX41-2": ("check: exe limit we may hit",
                "exe action matrices FighterThinkContext +0x62B0 / +0x8C60 hold 184 cards per fighter; a card index >= 184 "
                "is skipped by the [ACT] collectors and the writes corrupt memory (crash after the reward screen). Our engine "
                "knows the 184 list size (declare.c:71); check our worst case (50 + 16 G + ride deck + tokens / markers / tickets)"),
    "FIX47-6": ("check: exe limit we may hit",
                "FightActAbilityUpdateContAbility 0x1400C10C0 keeps abilities / pending in 184-entry arrays; our G boards "
                "add hidden kind-0 rows and grants, so long G fights could pass 184 CONT entries. Also: ContDirtyFlag "
                "FightMgr+0x6B8 on zone entry/exit"),
    "FIX36-4": ("check our row against the same ruling",
                "vanilla multi-Dominate path: 0x14014FB24 zeroes FightMgr[0x2D40] before 0x14014FB76 asks CanAttack for the "
                "next dominated attacker. Our G-BT14/010#1 Rinne (g_bt14) does one 290/291 Dominate attack per activation; "
                "test a 2nd Dominate in one turn"),
    "FIX30-7": ("check our row against the same ruling",
                "their CheckKeyword accepts keyword 35 / 45; our kw gate opens 45 (author) + 50-99 / 146-255 (KW_OPEN, "
                "make_addon_engine.py:699) but not 35. No row of our pool has header keyword 35 today (scan); keep 35 in "
                "mind if [Dangerous Skill] cards (DZ-SS04) ever come"),
    "FIX38-7": ("check: imported row, we edited it",
                "G-CB06/002#1, G-EB03/010 / S06, G-CB06/023 ... are their imports but we rewrote the lock/put steps; their "
                "fix (put as locked onto an OCCUPIED RC, overloading) is engine-side: check our put-locked rows on a full board"),
    "FIX43-1": ("check our row against the same ruling",
                "G-BT12/063#1 VanGenbeze (super 16865#1 as is) = hidden 'counts as 2' row (action 68); their change is the "
                "'Retire this as <N> cards?' prompt text in their own engine (UI only)"),
    "FIX45-5": ("check our row against the same ruling",
                "only Charon's cond 208 use was wrong (no CB in its cost); the scan just lists cond 208 users (4 ours: "
                "D-BT11/EX11-13, DZ-BT05/EX01, all after a CB-type cost)"),
    "FIX28-3": (NA, "Dragwizard, Uscias PR/0576 (Ritual 3 = keyword 22 param 3) is not in our pool; the keyword-22 scan belongs "
                    "to FIX28-1"),
    "FIX46-2": ("we touch the same exe spot - compare",
                "our G test engine hooks the same GetEffectiveCostGradeKind 0x140317000 (gc1.c install_gc1_cost_pieces, "
                "Stride cost grades). Their bug: a stale FightMgr+0x1440 store_owner left by an earlier ability made "
                "IsVanguard(store_owner) fail; check our hook does not trust that field"),
    "FIX37-1": (AF, "vgsim already fires 147 only when the boosted unit is on VC (engine.py:4704-4706), as the exe does"),
    "FIX50-1": ("check our row against the same ruling",
                "G-CB06/012#0 (g_cb06, super 16980#0): event 231 'this card unlocked during your turn' with the conditions "
                "dropped -> also fires for unlocks the text excludes (not by your vanguard's effect)"),
    "FIX31-7": ("author's card - check / pass upstream",
                "exe 6th-damage gate 0x14031C600 / 0x140132640 stops a damage-check AUTO resolving on the 6th damage "
                "(Continue, DZ-BT17/010 Rezael Vita #4, D-PR/1058 #2, DZ-BT09/EX08 #1); our engine has no hook near it"),
}
TOP = [
    ("FIX38-4 Pulsar, Metal Party Dragon (G-BT14/048#1)", "our row still on event 21; must be 107 (vgsim engine.py:5496/5498). One-number data fix in g_bt14"),
    ("FIX20-5 Pulsar, Merry Block Dragon (G-BT14/049#1)", "our row is on event 21 (end of the battle it boosted) for 'When this unit boosts': the +2000s come after the battle. Same scan also hits G-BT13/096#3 and G-BT13/097#2 (check: may be their Charge end-of-battle part)"),
    ("FIX53-1/-2 Sigma (G-BT12/007#1, S05#1) + Dokukakuji (G-BT12/077#1)", "imported as is with cond 250 = 'your vanguard has not hit this turn'; the text is 'this unit's attack did not hit'"),
    ("FIX52-3 Koralia (PR/0343#0)", "searches card id 16402 = Arboros Dragon, Sephirot; text = Blue Storm Dragon, Maelstrom (16404). One-number fix in pr06_vintage_promos"),
    ("FIX28-1 Dragabyss Ritual X (G-BT14/007#2, S02#2)", "header keyword 22 with parameter 0 goes to the exe keyword test unchanged (add-on KW_OPEN and gc1.c gc1_kw_map); our g_td10 Ritual rows use step conditions instead; probably never active"),
    ("FIX44-1 Stride over 2 Legion hearts (forcePopupList)", "replaces our stopgap rule pick (patch_legion_heart_pick_auto_20261122.py) with the game's own clickable list: request[0x2AA] = 1 in select state 23 0x14015BC90"),
    ("FIX11-1 mouse click in the simultaneous-AUTO popup", "vanilla PC bug every mouse player of ours has (the chosen order is ignored); their DLL tag 'popup confirm mouse auto select'"),
    ("FIX42-1 [CONT](Hand) Heal fodder for G guardian costs", "would make our text-only G-CB07/015 / S11 Sandy work; hook SearchCondition::MatchTerm 0x14011CB70 during G guardian cost checks"),
    ("FIX41-2 / FIX47-6 184 caps (cards per fighter, CONT entries)", "exe crash class (memory corruption after the reward screen / CONT not refreshed); check our G worst case before testers hit it"),
    ("FIX36-4 2nd Dominate attack in one turn", "vanilla 0x14014FB24 zeroes FightMgr[0x2D40]; our Rinne / Zanki / Mujinlord Dominate rows (g_bt14, g_bt11) could stop after one"),
    ("FIX46-2 GetEffectiveCostGradeKind 0x140317000 stale owner", "our G test engine hooks the same function (gc1.c install_gc1_cost_pieces, Stride cost grades); their bug was a stale FightMgr+0x1440 store_owner from an earlier ability - check our hook does not trust it"),
    ("FIX31-7 6th-damage gate 0x14031C600", "damage-check AUTOs (Over trigger 'Continue', Rezael Vita) do not resolve on the 6th damage; author's cards: pass upstream with the address"),
    ("FIX38-3 / FIX41-3 Zanki G-BT14/011#0 + Dominate queue priority 0x1400D4E6A", "our Zanki row is their import (edited); their Dominate attack waits behind PopNextAuto - check ours resolves before other AUTOs (Drachma is text-only with us)"),
    ("FIX50-1 Globule Dober (G-CB06/012#0)", "ours is looser, not broken: event 231 'unlocked during your turn' with the conditions dropped, so it also fires on unlocks by rear-guards / your end phase that the text excludes; their fix records the unlock source at unlock time"),
    ("FIX26-1 / FIX39-2 / FIX54-1 crash-guard techniques (review task, not a finding)", "stale cost-payment pointers across frames, ungrant handle removal before turn-end cleanup (crash 0x140313AB9), trampoline stub collisions: review our gunits.c grant/ungrant and rm_near_stub users for the same patterns"),
]


# ---------------------------------------------------------------- main

def _selftest():
    """parser checks on a tiny README (groups, sub-sub fold, continuation, ids, codes, addresses)"""
    t = chr(10).join(["FIX1:", "- Card A (G-BT14/048 `17567` `#1`): timing 21 -> 107", "  more text",
                   "FIX2: Title:", "  - Group:", "    * Leaf one (`16809/16912` `#0/#1`, `0x14031C600`)", "      - sub",
                   "    * Leaf two", "  - Plain (V-PR/0426 22876#0, VGDD2.exe+0x3B8648)",
                   "NOT CHANGED (official rules):", "- A ruling", "WHO NEEDS IT", "- ignored"])
    rows, ru = parse_readme("t", None, t)
    assert [r["id"] for r in rows] == ["FIX1-1", "FIX2-1", "FIX2-2", "FIX2-3"], [r["id"] for r in rows]
    assert rows[0]["text"].endswith("more text") and rows[1]["group"] == "Group" and rows[1]["text"].endswith("| sub")
    assert rows[3]["group"] == "" and len(ru) == 1
    for r in rows:
        extract(r)
    assert rows[0]["codes"] == ["G-BT14/048"] and rows[0]["sids"] == [(17567, 1)] and "timing 21" in rows[0]["native"]
    assert set(rows[1]["sids"]) == {(16809, 0), (16809, 1), (16912, 0), (16912, 1)} and rows[1]["addrs"] == [0x14031C600]
    assert rows[3]["sids"] == [(22876, 0)] and rows[3]["addrs"] == [0x1403B8648] and "rules bug" in rows[0]["kind"]


def main():
    _selftest()
    rows, rulings = [], []
    for tag, p in READMES:
        r, ru = parse_readme(tag, p)
        rows += r
        rulings += ru
    for r in rows:
        extract(r)
    by_code, by_sid, spec_names = load_specs()
    pools = {k: load_pool(v) for k, v in POOLS.items() if v.exists()}
    pool_codes = {k: {c.code.upper() for c in v.values()} for k, v in pools.items()}
    ours_codes = set(by_code)
    names = defaultdict(set)                          # English name -> codes (pools + specs)
    for v in pools.values():
        for c in v.values():
            if c.name and len(re.sub(r"[^A-Za-z]", "", c.name)) >= 10:
                names[c.name].add(c.code)
    for n, cs in spec_names.items():
        if len(re.sub(r"[^A-Za-z]", "", n)) >= 10:
            names[n] |= cs
    first = defaultdict(list)
    for n in names:
        first[n.split()[0].lower()].append(n)
    idx = engine_index()
    sc = scans(pools.get("author", {}), ours_codes)

    for r in rows:
        t = r["group"] + " :: " + r["text"]
        words = set(re.findall(r"[\w'\"\-]+,?", t.lower()))
        hit_names = [n for w in words for n in first.get(w, ()) if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", t)]
        hit_names = [n for n in set(hit_names) if not any(n != m and n in m for m in hit_names)]
        r["names"] = sorted(hit_names)
        # super-id join
        imp = []
        for sid in r["sids"]:
            for s in by_sid.get(sid, ()):
                imp.append(f'{s["set"]}:{s["code"]}#{s["abil"]}(super {sid[0]}#{sid[1]})' + (f' edited:{",".join(s["edited"])}' if s["edited"] else ""))
        r["import_hits"] = imp
        r["import_unedited"] = [x for x in imp if " edited:" not in x]
        # codes / names -> ours
        cand = [(c, "code") for c in r["codes"]] + [(c, "name") for n in r["names"] for c in sorted(names[n])]
        ours, author, install, lack = [], [], [], []
        for c, how in cand:
            u = c.upper()
            if u in by_code:
                ours.append(f'{c}@{"/".join(sorted(set(by_code[u])))}' + ("" if how == "code" else "~name"))
            elif u in pool_codes.get("author", ()):
                author.append(c + ("" if how == "code" else "~name"))
            elif u in pool_codes.get("install", ()):
                install.append(c + ("" if how == "code" else "~name"))
            elif how == "code":
                lack.append(c)
        r["ours"], r["author"], r["install"], r["lack"] = (sorted(set(x))[:40] for x in (ours, author, install, lack))
        r["match_kind"] = ("super_id" if imp else "code" if any(c.upper() in ours_codes | pool_codes.get("author", set())
                           for c in r["codes"]) else "name" if (ours or author or install) else "none")
        # exe addresses
        eh = []
        for a in r["addrs"]:
            ex, nb = engine_hits(idx, a)
            if ex:
                eh.append(f"0x{a:x} exact " + "; ".join(dedupe_where(ex)))
            elif nb:
                eh.append(f"0x{a:x} near " + "; ".join(f"0x{b:x} {w}" for b, w in nb[:2]))
            else:
                eh.append(f"0x{a:x} none")
        r["engine"] = eh
        # scans tied to this patch (only on the bullet that names the shape)
        r["scan"] = []
        for key in SCAN_FOR.get(r["patch"], ()):
            if re.search(SCAN_ROW_HINT[key], t) and sc.get(key):
                lst = sc[key]
                mine = [x for x in lst if "*" in x.split()[0]]
                r["scan"].append(f"{key}: {len(lst)} rows ({len(mine)} in our sets) e.g. " + ", ".join((mine or lst)[:6]))
        verdict(r)

    # their cards whose rows changed after our import (another job's whats_new tsv, read-only) x our super-imported rows
    changed, wn = {}, OUT_CMP / "whats_new_since_20261113.tsv"
    if wn.exists():
        with open(wn, encoding="utf-8") as f:
            for d in csv.DictReader(f, delimiter="\t"):
                if d.get("status") == "rows_changed" and str(d.get("super_id", "")).isdigit():
                    changed[int(d["super_id"])] = d["code"]
    named = {sid[0] for r in rows for sid in r["sids"]} | {c.upper() for r in rows for c in r["codes"]}
    drift = defaultdict(set)
    for (sid, _), lst in by_sid.items():
        if sid in changed:
            for s in lst:
                drift[(s["set"], s["code"])].add(sid)
    drift_rows = sorted((st, code, sorted(ids), any(i in named for i in ids) or code.upper() in named)
                        for (st, code), ids in drift.items())

    write_log(rows, rulings)
    write_cmp(rows, sc, pools, drift_rows)
    for p in sorted({r["patch"] for r in rows}, key=lambda p: (p[:3], float(re.sub(r"[^\d.]", "", p) or 0))):
        print(p, sum(r["patch"] == p for r in rows))
    print("rows", len(rows), "rulings", len(rulings), "import-join rows", sum(bool(r["import_hits"]) for r in rows),
          "unedited", sum(bool(r["import_unedited"]) for r in rows))


def verdict(r):
    if r["id"] in CURATED:
        r["verdict"], r["evidence"] = CURATED[r["id"]]
        return
    k, ev = r["kind"], []
    if r["import_unedited"]:
        v = "same bug likely in ours - check (our row is their pre-fix import)"
        ev.append(f'{len(r["import_unedited"])} imported row(s) not edited by us')
    elif r["scan"]:
        v = "same bug likely in ours - check (row scan)"
    elif r["import_hits"]:
        v = "check: imported row, we edited it"
    elif "new content" in k:
        v = "content: we have some of it" if r["ours"] else "not applicable (new content we lack)"
    elif any(" exact " in e for e in r["engine"]):
        v = "we touch the same exe spot - compare"
    elif r["ours"] and all(x.endswith("~name") for x in r["ours"]):
        v = "name match only - verify"
    elif r["ours"]:
        v = "check our row against the same ruling"
    elif r["author"] or r["install"]:
        v = "author's card - check / pass upstream"
    elif r["addrs"] or "crash" in k:
        v = "technique worth porting?"
    else:
        v = "not applicable (we lack the cards)"
    r["verdict"], r["evidence"] = v, "; ".join(ev)


def score(r):
    s = 6 * min(len(r["import_unedited"]), 5) + 2 * min(len(r["import_hits"]), 5) + (8 if r["scan"] else 0)
    s += 3 * sum(" exact " in e for e in r["engine"]) + (4 if "crash" in r["kind"] else 0)
    s += 2 * min(len(r["ours"]), 3) + min(len(r["author"]) + len(r["install"]), 3)
    if r["id"] in CURATED:
        s += 25
    if r["verdict"].startswith(("not applicable", "content", AF)):   # done or not ours: bottom of a usefulness ranking
        s -= 30
    elif r["verdict"].startswith("name match only"):
        s -= 5
    return s


def short(t, n=220):
    t = re.sub(r"\s+", " ", t.replace("`", "").replace("|", "/"))      # '|' would split a markdown table cell
    return t if len(t) <= n else t[:n - 3] + "..."


def write_log(rows, rulings):
    cols = ["id", "source", "patch", "group", "era", "kind", "codes", "super_ids", "mechanic", "native_numbers",
            "their_numbers", "exe_addresses", "their_source", "text"]
    with open(OUT_LOG / "fixes.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow([r["id"], r["source"], r["patch"], short(r["group"], 120), ",".join(r["era"]), r["kind"],
                        " ".join(r["codes"]), " ".join(f"{a}#{b}" for a, b in r["sids"]), short(r["text"].split(":")[0], 140),
                        "; ".join(r["native"]), "; ".join(r["theirs"]), " ".join(f"0x{a:X}" for a in r["addrs"]),
                        " ".join(r["srcs"]), re.sub(r"\s+", " ", r["text"])])
    with open(OUT_LOG / "rulings.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["source", "codes", "text"])
        seen = set()
        for ru in rulings:
            if ru["text"] in seen:
                continue
            seen.add(ru["text"])
            w.writerow([ru["source"], " ".join(f"{a}/{b}" for a, b in CODE_RE.findall(ru["text"])), ru["text"]])
    per = defaultdict(lambda: defaultdict(int))
    for r in rows:
        per[r["patch"]]["rows"] += 1
        for k in r["kind"].split("+"):
            per[r["patch"]][k] += 1
    order = sorted(per, key=lambda p: (p.startswith("P"), float(re.sub(r"[^\d.]", "", p) or 0)))
    md = ["# Super mod changelog as a table", "",
          "Made by `Modding Stuff/tools/super_fixes.py` from the two patch READMEs in this folder (kept untouched):",
          "`P22DB_patch_20261123/README.txt` (FIX4..FIX23, FIX20.5, P22AC, P22DB) and `FIX54_patch_20261202/README.txt` (FIX24..FIX54).",
          "", f"- `fixes.tsv`: {len(rows)} rows, one per leaf bullet (group headers from FIX12 on prefix their bullets in `group`).",
          f"- `rulings.tsv`: {len({r['text'] for r in rulings})} 'NOT CHANGED (official rules)' rulings (same three in both READMEs) - good vgsim test cases.",
          "- Comparison with our mod: `../00_comparison/fixes_vs_ours.md` / `.tsv`.", "",
          "## Columns", "",
          "| column | meaning |", "| --- | --- |",
          "| id | patch.bullet number (FIX38.4) |", "| era | from the card codes (G-, V-, D-/DZ- = Standard, other = vintage), else from the text |",
          "| kind | crash / rules bug / AI / UI / new content (several joined by +) |",
          "| codes | card codes named in the bullet (parallels as written) |",
          "| super_ids | THEIR card id # ability index (`17567#1`); only ids written next to a #n |",
          "| native_numbers | retail-range numbers: timing <= 466, cond <= 363, op <= 422, header keyword, filter type |",
          "| their_numbers | their own op / cond / timing numbers above retail, EXF, who, zone, mode, cost: not comparable with ours |",
          "| exe_addresses | retail VGDD2.exe addresses (VGDD2.exe+0x.. and short forms normalised to 0x14..) |",
          "| their_source | their engine / AI files named |", "",
          "## Rows per patch", "", "| patch | rows | crash | rules bug | AI | UI | new content |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for p in order:
        d = per[p]
        md.append(f'| {p} | {d["rows"]} | {d["crash"]} | {d["rules bug"]} | {d["AI"]} | {d["UI"]} | {d["new content"]} |')
    md += ["", "Rerun: `C:/Python314/python.exe -X utf8 tools/capped.py --mb 6144 -- C:/Python314/python.exe -E -X utf8 tools/super_fixes.py` "
           "(from `I:\\Dear Days 2 Modded\\Modding Stuff`). Add a new patch README to `READMES` in the script."]
    (OUT_LOG / "README.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def write_cmp(rows, sc, pools, drift_rows=()):
    cols = ["rank", "id", "patch", "era", "kind", "verdict", "evidence", "match_kind", "summary", "codes", "super_ids",
            "our_imported_rows", "ours_specs", "author_pool", "install_pool_only", "lacking", "native_numbers", "their_numbers",
            "exe_vs_our_engine", "row_scan"]
    ranked = sorted(rows, key=lambda r: -score(r))
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    with open(OUT_CMP / "fixes_vs_ours.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for r in ranked:
            w.writerow([r["rank"], r["id"], r["patch"], ",".join(r["era"]), r["kind"], r["verdict"], r["evidence"],
                        r["match_kind"], short(r["text"], 300), " ".join(r["codes"]), " ".join(f"{a}#{b}" for a, b in r["sids"]),
                        " | ".join(r["import_hits"]), " ".join(r["ours"]), " ".join(r["author"]), " ".join(r["install"]),
                        " ".join(r["lack"]), "; ".join(r["native"]), "; ".join(r["theirs"]), " | ".join(r["engine"]),
                        " | ".join(r["scan"])])
    vc = defaultdict(int)
    for r in rows:
        vc[r["verdict"]] += 1
    md = ["# Super mod fixes (FIX4..FIX54, P22AC, P22DB) vs ours", "",
          f"Made 2026-12-03 by `Modding Stuff/tools/super_fixes.py` (rerunnable); {len(rows)} fix rows from "
          "`changelog/fixes.tsv`. 'Ours' = the author pool (`carddb_author.pkl`, what our players run: author package + our sets) "
          "+ our set specs; cards matched by code (or by their Super id where our spec row says `from: super:<id>#<n>`), never by our id.",
          "Engine side: retail addresses grepped in `engine/src` (ours), `bench_genginee/engine_g` (G test pieces), "
          "`authors_repo/wt-coral/engine` (author DZ-BT13.3.0) and `tools/addon/make_addon_engine.py`; exact or within 0x100.",
          "Their op / cond / timing numbers above retail (op 1283, cond 1123, timing 679 ...) are their own numbering: listed, never compared.", ""]
    if TOP:
        md += ["## Check / port first", "", "| # | item | why (evidence) |", "| ---: | --- | --- |"]
        for i, (k, why) in enumerate(TOP, 1):
            md.append(f"| {i} | {k} | {why} |")
        md.append("")
    md += ["## Verdicts", "", "| verdict | rows |", "| --- | ---: |"] + \
          [f"| {v} | {n} |" for v, n in sorted(vc.items(), key=lambda x: -x[1])] + [""]
    md += ["## Our rows that carry a pre-fix Super import (row-exact join)", "",
           "Our spec row was imported from their row before their fix; `edited:` = the fields we overrode. Check whether the field they fixed is among them (curated verdicts in the tsv say which are confirmed).", "",
           "| fix | our row (set:code#ability, their id) | what they changed |", "| --- | --- | --- |"]
    for r in sorted((r for r in rows if r["import_hits"]), key=lambda r: r["rank"]):
        md.append(f'| {r["id"]} | {"<br>".join(r["import_hits"][:8])}{" ..." if len(r["import_hits"]) > 8 else ""} | {short(r["text"], 260)} |')
    md += ["", "## Row scans: the shape they fixed, looked for in our pool", "",
           "`*` = the card is in one of our set specs; others are the author's cards (pass upstream).", "",
           "| scan | rows | examples |", "| --- | ---: | --- |"]
    for k, lst in sorted(sc.items()):
        mine = [x for x in lst if "*" in x.split()[0]]
        md.append(f"| {k} | {len(lst)} ({len(mine)} ours) | {', '.join((mine + [x for x in lst if x not in mine])[:12])} |")
    md += ["", "## Our super-imported cards whose Super rows changed after our import", "",
           f"{len(drift_rows)} of our spec cards were imported from a Super card that `whats_new_since_20261113.tsv` (P22DB archive vs "
           "11-13) lists as rows_changed; " + str(sum(d[3] for d in drift_rows)) + " of them are named in a FIX bullet above. Not every "
           "change is a fix to our row (we may have rewritten it), but each is worth one diff of their new row against ours.", "",
           "| set | card | their id | named in a FIX bullet |", "| --- | --- | --- | --- |"]
    md += [f"| {st} | {code} | {', '.join(map(str, ids))} | {'yes' if nm else ''} |" for st, code, ids, nm in drift_rows]
    md += ["", "## All fixes, ranked", "", "| rank | id | era | kind | verdict | summary | ours / author | exe vs our engine |",
           "| ---: | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(rows, key=lambda r: r["rank"]):
        own = " ".join(r["ours"][:4] + r["author"][:3])
        md.append(f'| {r["rank"]} | {r["id"]} | {",".join(r["era"])} | {r["kind"]} | {r["verdict"]} | {short(r["text"], 160)} | '
                  f'{short(own, 120)} | {short(" / ".join(r["engine"]), 160)} |')
    (OUT_CMP / "fixes_vs_ours.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
