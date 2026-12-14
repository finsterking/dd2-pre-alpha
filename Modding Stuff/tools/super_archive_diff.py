"""Full entry inventory of the DD2 Super mod archive (F:\\DD2 Super mod\\app\\data.lpkg*), named where a name can be found,
and compared with retail and with our play install. READ-ONLY on every game folder; writes only OUT (default
F:\\DD2 Super Mod Data\\archive).

References
  retail = I:\\Dear Days 2 Modded\\app      (53 packs, no .53: the untouched retail archive)
  play   = I:\\Dear Days 2 Author\\app      (retail + the author's package + our tester pack, what our players run)
  Packs 0..52 are byte-identical in all three installs, so an entry at the same (pack, offset, size) there is "same"
  without a read; everything else is compared by decompressed size, then by sha1 of the decompressed bytes.

Names, best first: the P22DB patch manifest (F:\\DD2 Super mod\\manifest.json), the FIX54 manifest, then generated
candidates (path strings + format templates out of VGDD2.exe and the dinput8.dlls, card codes of all three cardinfo
tables x the face / illustration paths, lua/fight_ai/*, the lua/common list of fight_ai_comfiles.tbb, ability / rate
tables per set, sound names of snddata_win.tbb, templates generalised from every name found). An entry whose h2 (the
basename hash) matches a known basename but whose folder is unknown is kept as "basename" (path ?/<name>).

Out: entries.tsv, by_folder.md, new_vs_retail.tsv, new_vs_play.tsv, README.md, _cache/ (heads + hashes, so a rerun
reads almost nothing). Run (about 45 min the first time, mostly hashing equal-size texture pairs; under a minute after):
  cd "I:\\Dear Days 2 Modded\\Modding Stuff\\tools" && C:/Python314/python.exe -X utf8 capped.py --mb 3072 -- C:/Python314/python.exe -E -X utf8 super_archive_diff.py
"""
import argparse
import collections
import hashlib
import json
import re
import struct
import sys
import time
import zlib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS / "donor_modtool")]
import lpkg   # noqa: E402
import tbb    # noqa: E402

SUPER = Path(r"F:\DD2 Super mod")
RETAIL = Path(r"I:\Dear Days 2 Modded")
PLAY = Path(r"I:\Dear Days 2 Author")
P22DB_MANIFEST = SUPER / "manifest.json"
FIX54_MANIFEST = Path(r"F:\DD2 Super Mod Data\changelog\FIX54_patch_20261202\manifest.json")
FIX54_BIN = Path(r"F:\VGDD2Mod_FIX54_patch_20261202_8f40b103\VGDD2Mod_FIX54_patch\patch.bin")
OUT = Path(r"F:\DD2 Super Mod Data\archive")
LANGS = ("", "language/en/", "language/zhch/", "language/zhtw/")
MASTER = "table/common/cardinfo/cardinfo_new.tbb"
SHARED_PACKS = 53            # packs 0..52 are the same files in every install


def h32(b):
    # the exe's CRC walk (seed = length, no final xor) == zlib.crc32 with both inversions undone
    return zlib.crc32(b, len(b) ^ 0xFFFFFFFF) ^ 0xFFFFFFFF


def path_hash(path):
    b = lpkg.normalize(path).encode("utf-8", "replace")
    base = b.rsplit(b"/", 1)[-1]
    if b"." in base:
        base = base[:base.rfind(b".")]
    return h32(b), h32(base)


assert path_hash("lua/fight_ai/fight_ai_0099.bla") == lpkg.path_hash("lua/fight_ai/fight_ai_0099.bla")


def installed_label():
    """label of the last patch applied in the install (its manifest.json in the game folder), e.g. 'FIX56'"""
    try:
        return json.load(open(P22DB_MANIFEST, encoding="utf-8")).get("label") or "unknown"
    except (OSError, ValueError):
        return "unknown"


# ---------------------------------------------------------------- FIX54 blobs (only over a P22DB install)
def fix54_blobs():
    """{path: bytes} of the 21 FIX54 tables, sha256-checked against the manifest. Empty if the patch is gone or the
    install is past P22DB (FIX55+ contain FIX54: an overlay would put old tables back)."""
    if installed_label() != "P22DB" or not (FIX54_MANIFEST.exists() and FIX54_BIN.exists()):
        return {}
    out = {}
    with open(FIX54_BIN, "rb") as f:
        for e in json.load(open(FIX54_MANIFEST, encoding="utf-8"))["entries"]:
            f.seek(e["offset"])
            data = f.read(e["size"])
            if hashlib.sha256(data).hexdigest() != e["sha256"]:
                raise SystemExit(f"FIX54 blob {e['name']} fails its sha256")
            out[e["name"]] = lpkg.lcd1_unpack(data)
    return out


def read_path(arc, path, fix=None):
    """a file of the Super archive, the FIX54 copy when there is one"""
    if fix and path in fix:
        return fix[path]
    e = arc.by_path(path)
    return arc.read(e) if e else None


def master_codes(data):
    return {struct.unpack_from("<I", r, 0)[0]: bytes(r[4:24]).split(b"\0")[0].decode("latin1")
            for r in tbb.Tbb(data).sections[0].rows}


# ---------------------------------------------------------------- heads + hashes (cached)
class Cache:
    def __init__(self, folder):
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.heads = self._load("heads.tsv", lambda p: (int(p[0]), p[1]))
        self.hashes = self._load("hashes.tsv", lambda p: p[0])
        self.dirty = False

    def _load(self, name, conv):
        d = {}
        p = self.folder / name
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                parts = line.split("\t")
                d[tuple(parts[:4])] = conv(parts[4:])
        return d

    def save(self):
        if not self.dirty:
            return
        with open(self.folder / "heads.tsv", "w", encoding="utf-8") as f:
            for k, (raw, kind) in self.heads.items():
                f.write("\t".join(k) + f"\t{raw}\t{kind}\n")
        with open(self.folder / "hashes.tsv", "w", encoding="utf-8") as f:
            for k, h in self.hashes.items():
                f.write("\t".join(k) + f"\t{h}\n")
        self.dirty = False


MAGIC = {b"2NBF": "texture (2NBF .tpc)", b"RIFF": "wav", b"TBB1": "table (TBB1 .tbb/.mbb)", b"COMP": "bundle (COMP .cmp)",
         b"\x1bLua": "lua bytecode", b"GTSF": "sprite sheet (GTSF .gtx)", b"DDS ": "dds", b"OggS": "ogg", b"CRID": "movie (usm)",
         b"\x89PNG": "png", b"MTBL": "table (MTBL)", b"TBL1": "table (TBL1)"}


def sniff(head):
    for m, k in MAGIC.items():
        if head.startswith(m):
            return k
    if head[:1] in (b"{", b"["):
        return "json/text"
    return "other " + head[:4].hex()


def heads(cache, tag, arc, entries, label):
    """(raw size, kind) of every entry, read in pack/offset order; LCD1 entries are partly inflated"""
    todo = [e for e in entries if (tag, str(e.pack), str(e.offset), str(e.size)) not in cache.heads]
    todo.sort(key=lambda e: (e.pack, e.offset))
    t = time.time()
    for i, e in enumerate(todo):
        h = arc.read_head(e, 512)
        if h[:4] == b"LCD1":
            raw = struct.unpack_from("<I", h, 4)[0]
            try:
                body = zlib.decompressobj().decompress(h[8:], 16)
            except zlib.error:
                body = b""
        else:
            raw, body = e.size, h[:16]
        cache.heads[(tag, str(e.pack), str(e.offset), str(e.size))] = (raw, sniff(body))
        cache.dirty = True
        if i and i % 20000 == 0:
            print(f"  {label} heads {i}/{len(todo)} ({time.time() - t:.0f}s)", flush=True)
            cache.save()
    cache.save()


def content_hash(cache, tag, arc, e):
    k = (tag, str(e.pack), str(e.offset), str(e.size))
    if k not in cache.hashes:
        cache.hashes[k] = hashlib.sha1(arc.read(e)).hexdigest()
        cache.dirty = True
    return cache.hashes[k]


def compare(cache, s_arc, e, tag, x_arc, x):
    """same / changed / new of a Super entry against its counterpart x in another install"""
    if x is None:
        return "new"
    if x.pack < SHARED_PACKS and e.pack < SHARED_PACKS and (x.pack, x.offset, x.size) == (e.pack, e.offset, e.size):
        return "same"
    rs = cache.heads[("super", str(e.pack), str(e.offset), str(e.size))][0]
    rx = cache.heads[(tag, str(x.pack), str(x.offset), str(x.size))][0]
    if rs != rx:
        return "changed"
    return "same" if content_hash(cache, "super", s_arc, e) == content_hash(cache, tag, x_arc, x) else "changed"


# ---------------------------------------------------------------- candidate names
PATH_RE = re.compile(rb"[A-Za-z0-9_%./\-]{5,200}")


def binary_strings(path):
    """path-like strings and format templates out of an exe / dll (ASCII and UTF-16LE)"""
    data = path.read_bytes()
    out = set()
    for m in PATH_RE.finditer(data):
        s = m.group().decode("ascii").lstrip("-/").strip(".")
        if "/" in s:
            out.add(s)
    for m in re.finditer(rb"(?:[A-Za-z0-9_%./\-]\x00){5,200}", data):
        s = m.group().decode("utf-16le").lstrip("-/")
        if "/" in s:
            out.add(s)
    return out


INT_RE = re.compile(r"%(0?\d*)(d|u|i)")


def expand_template(t, tokens, cap=400000):
    """expand %d / %0Nd / %s placeholders (ints over their width's range, %s over tokens); None when too big"""
    parts = re.split(r"(%0?\d*[dui]|%s)", t)
    slots = parts[1::2]
    if not slots or any(s not in ("%s",) and not INT_RE.fullmatch(s) for s in slots):
        return []
    ranges = []
    for s in slots:
        if s == "%s":
            ranges.append(tokens)
        else:
            w = INT_RE.fullmatch(s).group(1)
            width = int(w) if w and w != "0" else 3
            ranges.append([f"%{w}d" % n if w else str(n) for n in range(min(10 ** width, 10000))])
    total = 1
    for r in ranges:
        total *= len(r)
    out = []
    if total <= cap:
        import itertools
        for combo in itertools.product(*ranges):
            out.append("".join(p + (combo[i] if i < len(combo) else "") for i, p in enumerate(parts[0::2])))
    # same value in every int slot (ch_%02d/%02d.gtx), any total size
    if all(s != "%s" for s in slots) and len(slots) > 1:
        for n in range(1000):
            vals = [(f"%{INT_RE.fullmatch(s).group(1)}d" % n) for s in slots]
            out.append("".join(p + (vals[i] if i < len(vals) else "") for i, p in enumerate(parts[0::2])))
    return out


def generalise(name):
    """known name -> template with its digit runs as %0Nd (one or two runs only)"""
    runs = re.findall(r"\d+", name)
    if not runs or len(runs) > 2:
        return None
    return re.sub(r"\d+", lambda m: f"%0{len(m.group())}d", name.replace("%", ""))


class Namer:
    def __init__(self, keys):
        self.keys = keys                        # {(h1, h2)} still unnamed
        self.h2s = {k[1] for k in keys}
        self.names = {}                         # (h1, h2) -> (path, source)
        self.tried = 0

    def offer(self, paths, source):
        hit = 0
        for p in paths:
            self.tried += 1
            k = path_hash(p)
            if k in self.keys and k not in self.names:
                self.names[k] = (lpkg.normalize(p), source)
                hit += 1
        return hit

    def offer_lang(self, paths, source):
        return self.offer((pre + p for p in paths for pre in LANGS), source)


def sound_names(data):
    """basenames of snddata_win.tbb section 2 (76-byte rows: u16 id, u8, u8, char name[64], ...)"""
    out = set()
    try:
        t = tbb.Tbb(data)
    except ValueError:
        return out
    for s in t.sections:
        rows = getattr(s, "rows", None) or []
        for r in rows:
            r = bytes(r)
            if len(r) >= 68:
                n = r[4:68].split(b"\0")[0]
                if n and re.fullmatch(rb"[A-Za-z0-9_\-]+", n):
                    out.add(n.decode())
    return out


# ---------------------------------------------------------------- main
def area(path):
    if path is None:
        return "(unnamed)"
    p = path
    if p.startswith("language/"):
        p = p.split("/", 2)[2] if p.count("/") >= 2 else p
    if p.startswith("table/"):
        return "tables"
    if p.startswith("comres/"):
        return "comres bundles (packed tables / textures)"
    if p.startswith("lua/"):
        return "lua (CPU AI)"
    if p.startswith("sound/vo/"):
        return "sound: voices"
    if p.startswith("sound/"):
        return "sound: music / effects"
    if p.startswith("ui/card/"):
        return "ui: card faces"
    if p.startswith("ui/cardillust/"):
        return "ui: card illustrations"
    if p.startswith(("ui/character/", "ui/adv/", "ui/vs/")):
        return "ui: characters / story art"
    if p.startswith("ui/supply/"):
        return "ui: supply (packs, sleeves, playmats, decks)"
    if p.startswith("ui/"):
        return "ui: other"
    if p.startswith(("model", "chara", "obj", "effect")):
        return "models / effects"
    if p.startswith(("movie", "mov")):
        return "movies"
    return p.split("/", 1)[0] + "/"


def mb(n):
    return f"{n / 1e6:,.1f} MB"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    S = lpkg.Archive(str(SUPER / "app"))
    R = lpkg.Archive(str(RETAIL / "app"))
    A = lpkg.Archive(str(PLAY / "app"))
    if R.npacks != SHARED_PACKS:
        raise SystemExit(f"retail reference has {R.npacks} packs, expected {SHARED_PACKS}")
    r_by = {e.key(): e for e in R.entries}
    a_by = {e.key(): e for e in A.entries}
    print(f"entries: super {len(S.entries)}, retail {len(R.entries)}, play {len(A.entries)}", flush=True)
    cache = Cache(out / "_cache")

    # 1. heads (kind + inflated size) of every Super entry, and of the counterparts that need a content check
    heads(cache, "super", S, S.entries, "super")
    heads(cache, "retail", R, [r_by[e.key()] for e in S.entries if e.key() in r_by and (e.pack >= SHARED_PACKS or r_by[e.key()].pack >= SHARED_PACKS)], "retail")
    heads(cache, "play", A, [a_by[e.key()] for e in S.entries if e.key() in a_by and (e.pack >= SHARED_PACKS or a_by[e.key()].pack >= SHARED_PACKS)], "play")

    # 2. status
    status = {}
    for i, e in enumerate(S.entries):
        status[e.key()] = (compare(cache, S, e, "retail", R, r_by.get(e.key())), compare(cache, S, e, "play", A, a_by.get(e.key())))
        if i % 20000 == 0:
            cache.save()
    cache.save()
    print(f"status done ({time.time() - t0:.0f}s)", flush=True)

    # 3. names
    fix = fix54_blobs()
    namer = Namer({e.key() for e in S.entries})
    for mpath, src in ((P22DB_MANIFEST, "P22DB manifest"), (FIX54_MANIFEST, "FIX54 manifest")):
        if mpath.exists():
            namer.offer((x["name"] for x in json.load(open(mpath, encoding="utf-8"))["entries"] if x.get("name")), src)
    print(f"  manifests: {len(namer.names)} named", flush=True)

    strings = set()
    for b in (SUPER / "VGDD2.exe", SUPER / "dinput8.dll", RETAIL / "VGDD2.exe", PLAY / "dinput8.dll"):
        if b.exists():
            strings |= binary_strings(b)
    literal = {s for s in strings if "%" not in s}
    templates = {s for s in strings if "%" in s}

    codes = set()
    for arc, data in ((S, read_path(S, MASTER, fix)), (R, R.read(R.by_path(MASTER))), (A, A.read(A.by_path(MASTER)))):
        codes |= set(master_codes(data).values())
    sets = sorted({c.split("/")[0] for c in codes if "/" in c})
    set_tokens = sorted(set(sets) | {s.lower() for s in sets} | {s.lower().replace("-", "_") for s in sets})
    print(f"  {len(codes)} card codes, {len(sets)} sets, {len(literal)} literal strings, {len(templates)} templates", flush=True)

    namer.offer_lang(literal, "exe/dll string")
    namer.offer_lang((s + ext for s in literal if "." not in s.rsplit("/", 1)[-1] for ext in (".bla", ".tbb", ".mbb", ".tpc", ".gtx", ".cmp", ".wav", ".json")), "exe/dll string + ext")
    cards = []
    for c in codes:
        if "/" not in c:
            continue
        st, num = c.split("/", 1)
        n = f"{st}_{num}"
        cards += [f"ui/card/{st}/{size}/{n}.tpc" for size in (128, 256, 512, 1024)] + [f"ui/cardillust/{st}/1024/{n}_ILLUST.tpc"]
    namer.offer_lang(cards, "card code x face path")
    namer.offer((f"lua/fight_ai/{k}_{n:04d}.bla" for n in range(10000) for k in ("fight_ai", "fight_ai_var")), "lua/fight_ai pattern")
    comfiles = read_path(S, "table/fight/fight_ai_comfiles.tbb", fix) or b""
    lua_common = {m.decode() for m in re.findall(rb"lua/[a-z0-9_/]+", comfiles)}
    namer.offer((p + ".bla" for p in lua_common), "fight_ai_comfiles.tbb")
    tables = []
    for st in sets:
        for reg in ("standard", "vintage"):
            tables.append(f"table/fight/card_ability/{reg}/card_ability_{st.lower().replace('-', '_')}.tbb")
        low = st.lower()
        tables += [f"table/shop/pack/rate/{low}/rate_{low.replace('-', '_')}.tbb", f"table/shop/pack/rate/{low}/rate_{low}.tbb"]
        for kind in ("list_pack_language/{}_ListPack", "select_pack_language/{}_SelectPack", "logo_pack_language/{}_LogoPack"):
            tables.append("ui/supply/card_pack_language/" + kind.format(st) + ".tpc")
        tables.append(f"ui/supply/trial_deck_language/{st}_deck.tpc")
    namer.offer_lang(tables, "set code x table / pack path")
    for t in sorted(templates):
        tt = t if not t.startswith("%s") else t[2:]
        namer.offer_lang(expand_template(tt, set_tokens), "exe/dll format string")
    print(f"  generated pass: {len(namer.names)} named ({namer.tried:,} tried, {time.time() - t0:.0f}s)", flush=True)

    # templates generalised from every name found so far, twice (new names give new templates)
    seen_t = set()
    for rnd in range(2):
        gen = {generalise(p) for p, _ in namer.names.values()} - {None} - seen_t
        seen_t |= gen
        for t in gen:
            namer.offer(expand_template(t, set_tokens, cap=20000), "template from known names")
        print(f"  template round {rnd + 1}: {len(namer.names)} named ({len(gen)} templates)", flush=True)

    # basename (h2) matches: known folder x known extension, else keep the basename only
    stems = {}
    snd = read_path(S, "table/common/sound/snddata_win.tbb", fix)
    stem_src = {p.rsplit("/", 1)[-1].rsplit(".", 1)[0] for p, _ in namer.names.values()}
    stem_src |= sound_names(snd) if snd else set()
    stem_src |= {s.rsplit("/", 1)[-1].rsplit(".", 1)[0] for s in literal}
    stem_src |= {c.replace("/", "_") for c in codes} | {c.replace("/", "_") + "_ILLUST" for c in codes}
    s_by = {e.key(): e for e in S.entries}
    for k in namer.keys - set(namer.names):     # a .tpc keeps its texture's file name at +16 (DZ-SS04-1_deck.dds)
        e = s_by[k]
        if cache.heads[("super", str(e.pack), str(e.offset), str(e.size))][1].startswith("texture"):
            h = S.read_head(e, 600)
            if h[:4] == b"LCD1":
                h = zlib.decompressobj().decompress(h[8:], 200)
            n = h[16:144].split(b"\0")[0].decode("latin1")
            if n:
                stem_src.add(n.rsplit(".", 1)[0])
    for s in stem_src:
        b = lpkg.normalize(s).encode("utf-8", "replace")
        stems.setdefault(h32(b), s)
    dirs = {p.rsplit("/", 1)[0] for p, _ in namer.names.values() if "/" in p}
    exts = {"." + p.rsplit(".", 1)[1] for p, _ in namer.names.values() if "." in p.rsplit("/", 1)[-1]}
    basename_only = {}
    for k in [k for k in namer.keys if k not in namer.names and k[1] in stems]:
        s = stems[k[1]]
        if not namer.offer((f"{d}/{s}{x}" for d in dirs for x in exts), "basename + known folder"):
            basename_only[k] = s
    basename_only = {k: v for k, v in basename_only.items() if k not in namer.names}   # a later offer may have named it
    print(f"  basename pass: {len(namer.names)} named, {len(basename_only)} basename only ({time.time() - t0:.0f}s)", flush=True)

    # 4. write
    rows = []
    for e in S.entries:
        k = e.key()
        raw, kind = cache.heads[("super", str(e.pack), str(e.offset), str(e.size))]
        name, src = namer.names.get(k, (None, None))
        conf = "full" if name else ("basename" if k in basename_only else "none")
        shown = name or (f"?/{basename_only[k]}" if k in basename_only else "")
        rows.append((k, name, shown, src or "", conf, kind, e.pack, e.size, raw, *status[k]))
    rows.sort(key=lambda r: (r[2] == "", r[2], r[0]))
    with open(out / "entries.tsv", "w", encoding="utf-8") as f:
        f.write("h1\th2\tpath\tname_confidence\tname_source\tkind\tpkg\tstored_size\tsize\tvs_retail\tvs_play\n")
        for k, name, shown, src, conf, kind, pkg, size, raw, vr, vp in rows:
            f.write(f"{k[0]:08x}\t{k[1]:08x}\t{shown}\t{conf}\t{src}\t{kind}\t{pkg}\t{size}\t{raw}\t{vr}\t{vp}\n")
    for col, fname, label in ((9, "new_vs_retail.tsv", "retail"), (10, "new_vs_play.tsv", "play (author package + our tester pack)")):
        with open(out / fname, "w", encoding="utf-8") as f:
            f.write(f"# every NAMED Super entry that is new or changed vs {label}\nstatus\tpath\tkind\tsize\n")
            for r in rows:
                if r[1] and r[col] != "same":
                    f.write(f"{r[col]}\t{r[1]}\t{r[5]}\t{r[8]}\n")

    # by_folder.md
    agg = collections.defaultdict(lambda: collections.Counter())
    unnamed_kind = collections.defaultdict(collections.Counter)
    top = collections.defaultdict(collections.Counter)
    for k, name, shown, src, conf, kind, pkg, size, raw, vr, vp in rows:
        a = area(name)
        for key in (a, "TOTAL"):
            c = agg[key]
            c["n"] += 1
            c["bytes"] += raw
            c["r_" + vr] += 1
            c["p_" + vp] += 1
        if not name:
            unnamed_kind[kind]["n"] += 1
            unnamed_kind[kind]["bytes"] += raw
            unnamed_kind[kind]["r_" + vr] += 1
        else:
            parts = name.split("/")
            t = "/".join(parts[:3] if parts[0] == "language" else parts[:2]) if len(parts) > 2 else parts[0]
            top[t]["n"] += 1
            top[t]["bytes"] += raw
            top[t]["r_new"] += vr == "new"
            top[t]["r_changed"] += vr == "changed"
            top[t]["p_new"] += vp == "new"
            top[t]["p_changed"] += vp == "changed"
    s_keys = {e.key() for e in S.entries}
    play_missing = sum(1 for k in a_by if k not in s_keys)
    named = sum(1 for r in rows if r[4] == "full")
    based = sum(1 for r in rows if r[4] == "basename")
    L = ["# DD2 Super mod archive by folder", "",
         f"Built {time.strftime('%Y-%m-%d %H:%M')} by tools/super_archive_diff.py from F:\\DD2 Super mod\\app (installed state = "
         f"{installed_label()}). Sizes are unpacked sizes.", "",
         f"Entries {len(rows):,}: named {named:,}, basename only {based:,}, unnamed {len(rows) - named - based:,}. "
         f"Retail has {len(R.entries):,} entries (all also in Super); our play install has {len(A.entries):,} "
         f"({play_missing:,} of them are not in Super).", "",
         "## By area", "", "| area | entries | size | new vs retail | changed vs retail | same as retail | new vs play | changed vs play | same as play |",
         "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for a, c in sorted(agg.items(), key=lambda x: (x[0] == "TOTAL", -x[1]["bytes"])):
        L.append(f"| {a} | {c['n']:,} | {mb(c['bytes'])} | {c['r_new']:,} | {c['r_changed']:,} | {c['r_same']:,} | {c['p_new']:,} | {c['p_changed']:,} | {c['p_same']:,} |")
    L += ["", "## Unnamed entries by content (sniffed magic)", "", "| kind | entries | size | new vs retail |", "| --- | ---: | ---: | ---: |"]
    for kd, c in sorted(unnamed_kind.items(), key=lambda x: -x[1]["n"]):
        L.append(f"| {kd} | {c['n']:,} | {mb(c['bytes'])} | {c['r_new']:,} |")
    L += ["", "## Named entries by folder (two levels; language/xx/ kept)", "",
          "| folder | entries | size | new vs retail | changed vs retail | new vs play | changed vs play |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for t, c in sorted(top.items()):
        L.append(f"| {t} | {c['n']:,} | {mb(c['bytes'])} | {c['r_new']:,} | {c['r_changed']:,} | {c['p_new']:,} | {c['p_changed']:,} |")
    (out / "by_folder.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    src_count = collections.Counter(r[3] for r in rows if r[4] == "full")
    st = collections.Counter((r[9], r[10]) for r in rows)
    R_ = ["# DD2 Super mod: archive inventory", "",
          "What is in F:\\DD2 Super mod\\app\\data.lpkg (the index) + data.lpkg.0..53 (the packs), entry by entry, with a name where one",
          "could be found and a status against two references:", "",
          "- **retail** = I:\\Dear Days 2 Modded\\app (53 packs, no .53: the untouched game archive)",
          "- **play** = I:\\Dear Days 2 Author\\app (retail + the author's package + our tester pack = what our players run)", "",
          "Packs 0..52 are byte-identical in all three installs; all mod data sits in pack 53. An entry is `same` when it is the same",
          "file (same place in a shared pack, or the same sha1 of its unpacked bytes), `changed` when the path exists on both sides with",
          "other content, `new` when the reference has no such path. A recompressed but identical file counts as same.", "",
          f"Installed state = **{installed_label()}** patch (label of manifest.json in the game folder).", "",
          "## Files", "",
          "| file | what |", "| --- | --- |",
          "| entries.tsv | every entry: h1, h2, path, name_confidence (full / basename / none), name_source, kind, pkg, stored_size, size (unpacked), vs_retail, vs_play |",
          "| by_folder.md | counts and sizes per area and per folder, unnamed entries by sniffed content |",
          "| new_vs_retail.tsv | every NAMED entry new or changed vs retail |",
          "| new_vs_play.tsv | every NAMED entry new or changed vs our play install (= what Super has that our players do not, or has differently) |",
          "| _cache/ | heads.tsv (unpacked size + kind per entry) and hashes.tsv (sha1 of compared entries): makes a rerun fast; delete to force a full reread |", "",
          "## Counts", "",
          f"- entries: {len(rows):,} (retail {len(R.entries):,}, play {len(A.entries):,}; play entries missing from Super: {play_missing:,})",
          f"- named: {named:,} full path, {based:,} basename only (path `?/<basename>`), {len(rows) - named - based:,} unnamed",
          "- name sources: " + ", ".join(f"{k} {v:,}" for k, v in src_count.most_common()),
          "- status (vs retail, vs play): " + ", ".join(f"{a}/{b} {v:,}" for (a, b), v in st.most_common()), "",
          "Names: h1 = hash of the full lower-case path, h2 = hash of the basename without extension (lpkg.path_hash; the CRC walk equals",
          "zlib.crc32 with the inversions undone). Unnamed entries are retail or mod files whose path appears in no list we have;",
          "their `kind` column still says what they are (texture, wav, table, lua...). Add a name source in super_archive_diff.py",
          "(Namer.offer) and rerun to name more.", "",
          "## Unnamed entries that are not retail", "",
          "new_vs_*.tsv list named entries only; these are the rest (h1 h2 kind vs_retail vs_play):", ""] + [
          f"- {r[0][0]:08x} {r[0][1]:08x} {r[5]} {r[9]} {r[10]}" for r in rows if not r[1] and r[9] != "same"] + ["",
          "## Rerun", "",
          "```", 'cd "I:\\Dear Days 2 Modded\\Modding Stuff\\tools"',
          "C:/Python314/python.exe -X utf8 capped.py --mb 3072 -- C:/Python314/python.exe -E -X utf8 super_archive_diff.py", "```",
          "Read-only on F:\\DD2 Super mod, the patch folders and both I: installs. First run streams every pack-53 head and hashes",
          "the size-equal pairs; later runs reuse _cache/."]
    (out / "README.md").write_text("\n".join(R_) + "\n", encoding="utf-8")
    print(f"done in {time.time() - t0:.0f}s: {named} named, {based} basename, {len(rows) - named - based} unnamed", flush=True)


if __name__ == "__main__":
    main()
